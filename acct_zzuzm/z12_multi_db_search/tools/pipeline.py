#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z12_multi_db_search (challenge-5c918ff0)."""
import argparse
import json
import pathlib
import re
from typing import Any


class MultiDbSearchPipeline:
    """Normalizes Crossref/EuropePMC records, deduplicates by DOI/title, and tracks provenance."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    @staticmethod
    def norm_title(title: str) -> str:
        return re.sub(r"[^a-z0-9]+", "", str(title).lower())

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def merge_sources(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        records = case_obj.get("records", [])
        merged: dict[str, dict[str, Any]] = {}
        dup_count = 0
        source_counts: dict[str, int] = {}

        for rec in records:
            src = str(rec.get("source", "unknown"))
            source_counts[src] = source_counts.get(src, 0) + 1
            doi = str(rec.get("doi", "")).strip().lower()
            key = f"doi:{doi}" if doi else f"title:{self.norm_title(rec.get('title', ''))}"
            if key in merged:
                dup_count += 1
                if src not in merged[key]["source_provenance"]:
                    merged[key]["source_provenance"].append(src)
            else:
                merged[key] = {
                    "dedup_key": key,
                    "doi": doi or None,
                    "title": rec.get("title", ""),
                    "year": rec.get("year"),
                    "source_provenance": [src],
                }

        return {
            "case_id": case_obj.get("case_id", "unknown"),
            "status": "ok",
            "raw_count": len(records),
            "unique_count": len(merged),
            "dedup_count": dup_count,
            "source_counts": source_counts,
            "merged_records": list(merged.values()),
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
    ap = argparse.ArgumentParser(description="z12 multi-database search pipeline")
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
        out = MultiDbSearchPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = MultiDbSearchPipeline(pathlib.Path(args.input_dir)).merge_sources()
    else:
        out = MultiDbSearchPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
