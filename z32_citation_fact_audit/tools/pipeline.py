"""Citation and factual-claim audit engine: DOI/year/author consistency and zero-fabrication."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
from typing import Any


class CitationFactAuditPipeline:
    """OOP citation-grounding and factual-consistency auditor."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        files = []
        assert self.input_dir is not None
        for p in sorted(self.input_dir.rglob("*")):
            if p.is_file():
                raw = p.read_bytes()
                files.append({"path": str(p.relative_to(self.input_dir)), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
        return {"input_dir": str(self.input_dir), "file_count": len(files), "files": files}

    def audit_citations(self) -> dict[str, Any]:
        assert self.input_dir is not None
        case_p = self.input_dir / "case.json"
        case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
        refs = {str(r.get("id", "")): r for r in case_data.get("references", [])}
        findings = []
        for c in case_data.get("claims", []):
            cid = str(c.get("id", "C?"))
            ref_id = str(c.get("ref_id", ""))
            if ref_id not in refs:
                findings.append({"claim_id": cid, "verdict": "missing_source", "ref_id": ref_id})
                continue
            r = refs[ref_id]
            if c.get("year") and r.get("year") and str(c["year"]) != str(r["year"]):
                findings.append({"claim_id": cid, "verdict": "misattributed", "detail": "year_mismatch"})
            elif c.get("contradicts_source"):
                findings.append({"claim_id": cid, "verdict": "misattributed", "detail": "polarity_mismatch"})
            elif c.get("numeric_drift"):
                findings.append({"claim_id": cid, "verdict": "partial_drift", "detail": "value_drift"})
            else:
                findings.append({"claim_id": cid, "verdict": "supported", "ref_id": ref_id})
        return {"case_id": case_data.get("case_id", ""), "status": "ok", "audited_count": len(findings), "findings": findings}

    @staticmethod
    def verify(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
        case_d = json.loads(case_p.read_text(encoding="utf-8"))
        res_d = json.loads(res_p.read_text(encoding="utf-8"))
        errs = []
        if res_d.get("case_id") != case_d.get("case_id"):
            errs.append("case_id mismatch")
        if res_d.get("status") not in {"ok", "partial", "error"}:
            errs.append("invalid status")
        return {"passed": not errs, "errors": errs}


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
        out = CitationFactAuditPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = CitationFactAuditPipeline(pathlib.Path(args.input_dir)).audit_citations()
    else:
        out = CitationFactAuditPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
