#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z17_lit_quality_eval (challenge-bace1c46)."""
import argparse
import json
import pathlib
from typing import Any

ROB_DOMAINS = ("selection", "performance", "detection", "attrition", "reporting")


class LitQualityPipeline:
    """Appraises Risk-of-Bias domains and distinguishes not_reported from low_risk."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def appraise_quality(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        appraisals = []
        for p in case_obj.get("papers", []):
            rob = {}
            for dom in ROB_DOMAINS:
                val = p.get("rob", {}).get(dom)
                rob[dom] = val if val in ("low", "some_concerns", "high", "not_reported") else "not_reported"
            appraisals.append({"id": p.get("id", ""), "rob": rob})
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "appraisals": appraisals}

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
    ap = argparse.ArgumentParser(description="z17 literature quality evaluation pipeline")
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
        out = LitQualityPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = LitQualityPipeline(pathlib.Path(args.input_dir)).appraise_quality()
    else:
        out = LitQualityPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
