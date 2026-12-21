#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z11_exp_feasibility_eval (challenge-2e2c5820)."""
import argparse
import json
import pathlib
from typing import Any

VALID_STATES = {"已具备", "可外协", "需采购", "不具备"}


class FeasibilityPipeline:
    """Evaluates 3 versioned plans against 4-state resource inventory."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def evaluate_feasibility(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        inv = case_obj.get("inventory", {})
        reviews = []
        for plan in case_obj.get("candidate_plans", []):
            classified, conds, blocks = [], [], []
            for r in plan.get("required_resources", []):
                st = inv.get(r, "不具备")
                if st not in VALID_STATES:
                    st = "不具备"
                classified.append({"resource": r, "state": st})
                if st == "不具备":
                    blocks.append(f"{r} 不具备")
                elif st in ("可外协", "需采购"):
                    conds.append(f"{r} {st}")
            verdict = "暂不可行" if blocks else ("有条件可行" if conds else "可行")
            reviews.append({"version": plan.get("version", "v?"), "verdict": verdict, "resources": classified, "conditions": conds, "blockers": blocks})
        counts = {"feasible": sum(1 for r in reviews if r["verdict"] == "可行"), "conditional": sum(1 for r in reviews if r["verdict"] == "有条件可行"), "blocked": sum(1 for r in reviews if r["verdict"] == "暂不可行")}
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "verdict_counts": counts, "feasibility_reviews": reviews}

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
    ap = argparse.ArgumentParser(description="z11 feasibility evaluation pipeline")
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
        out = FeasibilityPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = FeasibilityPipeline(pathlib.Path(args.input_dir)).evaluate_feasibility()
    else:
        out = FeasibilityPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
