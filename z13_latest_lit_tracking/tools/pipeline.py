#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z13_latest_lit_tracking (challenge-1e85736f)."""
import argparse
import json
import pathlib
from typing import Any


class LitTrackingPipeline:
    """Computes incremental diff between prior_state and new_batch."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def track_updates(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        prior = {str(r.get("id", r.get("doi", ""))): r for r in case_obj.get("prior_state", [])}
        batch = case_obj.get("new_batch", [])
        new_pubs, updated, dup_seen = [], [], []
        for rec in batch:
            rid = str(rec.get("id", rec.get("doi", "")))
            if rid not in prior:
                new_pubs.append(rec)
            elif prior[rid] != rec:
                updated.append(rec)
            else:
                dup_seen.append(rec)
        return {
            "case_id": case_obj.get("case_id", "unknown"),
            "status": "ok",
            "new_publications": new_pubs,
            "metadata_updated": updated,
            "already_seen_duplicates": dup_seen,
            "counts": {"new": len(new_pubs), "updated": len(updated), "duplicate": len(dup_seen)},
        }

    @staticmethod
    def verify(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
        case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
        res_obj = json.loads(res_p.read_text(encoding="utf-8"))
        errs = [f"Missing contract field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
        if not res_obj.get("case_id"):
            errs.append("Missing case_id")
        if not res_obj.get("status"):
            errs.append("Missing status")
        return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="z13 latest literature tracking pipeline")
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
        out = LitTrackingPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = LitTrackingPipeline(pathlib.Path(args.input_dir)).track_updates()
    else:
        out = LitTrackingPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
