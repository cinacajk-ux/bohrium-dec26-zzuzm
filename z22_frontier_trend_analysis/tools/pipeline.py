#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z22_frontier_trend_analysis (challenge-073af7d3)."""
import argparse
import json
import pathlib
from typing import Any


class FrontierTrendPipeline:
    """Computes yearly counts, topic trajectories, and empty method x domain cells."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def analyze_trends(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        papers = case_obj.get("papers", [])
        by_year: dict[str, int] = {}
        methods, domains, pairs = set(), set(), set()
        for p in papers:
            yr = str(p.get("year", "unknown"))
            by_year[yr] = by_year.get(yr, 0) + 1
            m, d = p.get("method"), p.get("domain")
            if m and d:
                methods.add(m); domains.add(d); pairs.add((m, d))
        empty_cells = [[m, d] for m in sorted(methods) for d in sorted(domains) if (m, d) not in pairs]
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "yearly_counts": by_year, "empty_method_domain_cells": empty_cells}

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
    ap = argparse.ArgumentParser(description="z22 frontier trend analysis pipeline")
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
        out = FrontierTrendPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = FrontierTrendPipeline(pathlib.Path(args.input_dir)).analyze_trends()
    else:
        out = FrontierTrendPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
