#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z08_paper_repro_verify (challenge-da62e8d4)."""
import argparse
import json
import pathlib
import platform
import subprocess
import sys
from typing import Any


class ReproPipeline:
    """Executes candidate scripts and checks tolerance against paper baselines."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def execute_candidates(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        baseline = case_obj.get("baseline_metric")
        abs_tol = float(case_obj.get("abs_tol", 0.01))
        runs = []
        for script in sorted(self.input_dir.glob("*.py")):
            proc = subprocess.run([sys.executable, "-B", str(script)], capture_output=True, text=True, timeout=30)
            obs = None
            if proc.returncode == 0:
                try:
                    obs = json.loads(proc.stdout.strip()).get("metric")
                except Exception:
                    obs = None
            ok = obs is not None and baseline is not None and abs(float(obs) - float(baseline)) <= abs_tol
            runs.append({
                "script": script.name,
                "returncode": proc.returncode,
                "observed_metric": obs,
                "baseline_metric": baseline,
                "abs_tol": abs_tol,
                "within_tolerance": ok,
            })
        return {
            "case_id": case_obj.get("case_id", "unknown"),
            "status": "ok",
            "environment": {"python": platform.python_version(), "system": platform.system()},
            "candidate_runs": runs,
        }

    @staticmethod
    def verify(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
        case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
        res_obj = json.loads(res_p.read_text(encoding="utf-8"))
        errs = []
        if not res_obj.get("case_id"):
            errs.append("Missing case_id")
        if not res_obj.get("status"):
            errs.append("Missing status")
        for k in case_obj.get("output_contract", {}).get("required_fields", []):
            if k not in res_obj:
                errs.append(f"Missing contract field: {k}")
        return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="z08 paper reproducibility pipeline")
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
        out = ReproPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = ReproPipeline(pathlib.Path(args.input_dir)).execute_candidates()
    else:
        out = ReproPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
