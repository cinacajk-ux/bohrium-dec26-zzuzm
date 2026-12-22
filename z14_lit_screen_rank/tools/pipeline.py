"""Two-stage literature screening and weighted composite ranking engine."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
from typing import Any


class LitScreenRankPipeline:
    """OOP 2-stage literature screener and composite ranker."""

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

    def run_screen_rank(self) -> dict[str, Any]:
        assert self.input_dir is not None
        case_p = self.input_dir / "case.json"
        case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
        docs = case_data.get("documents", [])
        weights = case_data.get("weights", {"relevance": 0.5, "recency": 0.3, "evidence": 0.2})
        included, excluded = [], []
        for d in docs:
            did = str(d.get("id", "UNKNOWN"))
            if d.get("exclude_reason") or d.get("retracted"):
                excluded.append({"id": did, "reason": d.get("exclude_reason") or "retracted"})
                continue
            rel = float(d.get("relevance", 0.5))
            rec = float(d.get("recency", 0.5))
            ev = float(d.get("evidence_tier", 0.5))
            score = round(
                weights.get("relevance", 0.5) * rel
                + weights.get("recency", 0.3) * rec
                + weights.get("evidence", 0.2) * ev,
                4,
            )
            included.append({"id": did, "composite_score": score, "year": d.get("year", 0)})
        included.sort(key=lambda x: (-x["composite_score"], -int(x["year"]), x["id"]))
        return {
            "case_id": case_data.get("case_id", ""),
            "status": "ok",
            "included_count": len(included),
            "excluded_count": len(excluded),
            "ranked": included,
            "excluded": excluded,
        }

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
        out = LitScreenRankPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = LitScreenRankPipeline(pathlib.Path(args.input_dir)).run_screen_rank()
    else:
        out = LitScreenRankPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
