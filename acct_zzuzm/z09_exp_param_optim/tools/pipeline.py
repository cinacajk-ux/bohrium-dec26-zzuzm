#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z09_exp_param_optim (challenge-ec02b694)."""
import argparse
import json
import pathlib
from typing import Any


class OptimPipeline:
    """Validates 3 versioned candidate plans against finite domains and cost/hour contracts."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def evaluate_plans(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        domains = case_obj.get("parameter_domains", {})
        contract = case_obj.get("contract", {})
        max_budget = float(contract.get("max_budget", 1e9))
        max_hours = float(contract.get("max_hours", 1e9))
        evaluated = []
        for plan in case_obj.get("candidate_plans", []):
            domain_errs = []
            for k, v in plan.get("params", {}).items():
                if k in domains:
                    dom = domains[k]
                    if isinstance(dom, list) and v not in dom:
                        domain_errs.append(f"{k}={v} not in {dom}")
                    elif isinstance(dom, dict) and (v < dom.get("min", -1e18) or v > dom.get("max", 1e18)):
                        domain_errs.append(f"{k}={v} outside [{dom.get('min')}, {dom.get('max')}]")
            runs = int(plan.get("runs", 1))
            cost = float(plan.get("cost_per_run", 0.0)) * runs
            hours = float(plan.get("hours_per_run", 0.0)) * runs
            feasible = len(domain_errs) == 0 and cost <= max_budget and hours <= max_hours
            evaluated.append({
                "version": plan.get("version", "v?"),
                "feasible": feasible,
                "domain_errors": domain_errs,
                "total_cost": round(cost, 2),
                "total_hours": round(hours, 2),
            })
        ranked = sorted(evaluated, key=lambda x: (not x["feasible"], x["total_cost"], x["total_hours"]))
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "ranked_plans": ranked}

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
    ap = argparse.ArgumentParser(description="z09 bounded parameter optimization pipeline")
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
        out = OptimPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = OptimPipeline(pathlib.Path(args.input_dir)).evaluate_plans()
    else:
        out = OptimPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
