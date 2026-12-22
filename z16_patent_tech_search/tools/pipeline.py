"""Patent search, IPC/CPC classification, claim-feature matrix, and FTO risk engine."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
from typing import Any

IPC_RE = re.compile(r"\b([A-H]\d{2}[A-Z]\s*\d+/\d+)\b")
PAT_ID_RE = re.compile(r"\b((?:US|EP|CN|WO|JP|KR)\d{4,}[A-Z]\d?)\b")
VALID_LEGAL = {"granted", "pending", "expired", "withdrawn", "unknown"}


class PatentSearchPipeline:
    """OOP rule-engine for patent family grouping, claim decomposition, and FTO grading."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        files = []
        assert self.input_dir is not None
        for p in sorted(self.input_dir.rglob("*")):
            if p.is_file():
                raw = p.read_bytes()
                files.append({
                    "path": str(p.relative_to(self.input_dir)),
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                })
        return {"input_dir": str(self.input_dir), "file_count": len(files), "files": files}

    @staticmethod
    def parse_ipc_codes(text: str) -> list[str]:
        return sorted({re.sub(r"\s+", "", m.upper()) for m in IPC_RE.findall(text or "")})

    @staticmethod
    def grade_fto(legal_status: str, coverage_ratio: float) -> str:
        st = (legal_status or "unknown").lower()
        if st in {"expired", "withdrawn"}:
            return "clear_expired"
        if st == "granted" and coverage_ratio >= 0.8:
            return "high"
        if coverage_ratio >= 0.5 or st == "pending":
            return "medium"
        return "low"

    def decompose_claims(self, target_features: list[str], pat: dict[str, Any]) -> dict[str, Any]:
        claim_text = " ".join([
            str(pat.get("independent_claim", "")),
            str(pat.get("abstract", "")),
            " ".join(str(x) for x in pat.get("claims", [])),
        ]).lower()
        matrix = []
        covered = 0
        for feat in target_features:
            tokens = [t for t in re.split(r"\W+", feat.lower()) if len(t) >= 3]
            hits = sum(1 for t in tokens if t in claim_text)
            if tokens and hits == len(tokens):
                status = "covered"
                covered += 1
            elif hits > 0:
                status = "partial"
                covered += 0.5
            else:
                status = "missing"
            matrix.append({"feature": feat, "status": status, "matched_tokens": hits, "total_tokens": len(tokens)})
        ratio = covered / max(len(target_features), 1)
        return {"matrix": matrix, "coverage_ratio": round(ratio, 4)}

    def audit_patents(self) -> dict[str, Any]:
        assert self.input_dir is not None
        case_file = self.input_dir / "case.json"
        case_data = json.loads(case_file.read_text(encoding="utf-8")) if case_file.exists() else {}
        target_features = case_data.get("target_features", [])
        patents = case_data.get("patents", [])

        families: dict[str, list[str]] = {}
        records = []
        for pat in patents:
            pid = str(pat.get("patent_id", "UNKNOWN"))
            fam = str(pat.get("family_id") or pat.get("priority_id") or pid)
            families.setdefault(fam, []).append(pid)
            ipc_list = pat.get("ipc_codes") or self.parse_ipc_codes(
                f"{pat.get('title', '')} {pat.get('abstract', '')} {pat.get('ipc', '')}"
            )
            legal = str(pat.get("legal_status", "unknown")).lower()
            if legal not in VALID_LEGAL:
                legal = "unknown"
            decomp = self.decompose_claims(target_features, pat)
            fto = self.grade_fto(legal, decomp["coverage_ratio"])
            records.append({
                "patent_id": pid,
                "family_id": fam,
                "priority_date": pat.get("priority_date", ""),
                "legal_status": legal,
                "ipc_codes": ipc_list,
                "coverage_ratio": decomp["coverage_ratio"],
                "fto_risk": fto,
                "feature_matrix": decomp["matrix"],
            })

        return {
            "case_id": case_data.get("case_id", ""),
            "status": "ok",
            "patent_count": len(records),
            "family_count": len(families),
            "families": families,
            "records": records,
            "high_risk_patents": [r["patent_id"] for r in records if r["fto_risk"] == "high"],
        }

    @staticmethod
    def verify(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
        case_d = json.loads(case_p.read_text(encoding="utf-8"))
        res_d = json.loads(res_p.read_text(encoding="utf-8"))
        errors: list[str] = []
        if res_d.get("case_id") != case_d.get("case_id"):
            errors.append("case_id mismatch")
        if res_d.get("status") not in {"ok", "partial", "error"}:
            errors.append("invalid status")
        pass  # optional keys checked by schema
        return {"passed": not errors, "errors": errors}


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--input-dir", required=True)
        sp.add_argument("--out", required=True)
    sp_v = sub.add_parser("verify")
    sp_v.add_argument("--case-json", required=True)
    sp_v.add_argument("--result-json", required=True)
    sp_v.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.cmd == "scan":
        out = PatentSearchPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = PatentSearchPipeline(pathlib.Path(args.input_dir)).audit_patents()
    else:
        out = PatentSearchPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
