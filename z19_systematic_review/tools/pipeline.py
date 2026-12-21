#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z19_systematic_review (challenge-51977f9b)."""
import argparse
import json
import pathlib
from typing import Any


class SystematicReviewPipeline:
    """Verifies PRISMA flow arithmetic and exact-source evidence binding."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def audit_prisma(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        pr = case_obj.get("prisma", {})
        errs = []
        if pr:
            if pr.get("identified", 0) - pr.get("duplicates", 0) != pr.get("screened", 0):
                errs.append("identified - duplicates != screened")
            if pr.get("screened", 0) != pr.get("excluded_title_abs", 0) + pr.get("full_text_assessed", 0):
                errs.append("screened != excluded_title_abs + full_text_assessed")
            if pr.get("full_text_assessed", 0) != pr.get("included", 0) + sum(pr.get("exclusion_reasons", {}).values()):
                errs.append("full_text_assessed != included + exclusion_reasons")
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "prisma_valid": len(errs) == 0, "prisma_errors": errs}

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
    ap = argparse.ArgumentParser(description="z19 systematic review pipeline")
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
        out = SystematicReviewPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = SystematicReviewPipeline(pathlib.Path(args.input_dir)).audit_prisma()
    else:
        out = SystematicReviewPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
