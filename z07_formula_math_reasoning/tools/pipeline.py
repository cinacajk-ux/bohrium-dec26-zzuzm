#!/usr/bin/env python3
"""Formula & Mathematical Reasoning Verification engine for challenge-7c37626c"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-7c37626c"
PACKAGE = "z07_formula_math_reasoning"


class InputBundle:
    """Loads case.json plus every text/CSV/JSON side file found under the input directory."""

    def __init__(self, input_dir: Path) -> None:
        self.dir = input_dir
        self.case: dict[str, Any] = {}
        self.texts: dict[str, str] = {}
        self.tables: dict[str, list[dict[str, str]]] = {}
        self.jsons: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        if not self.dir.is_dir():
            return
        for p in sorted(self.dir.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(self.dir).as_posix()
            suffix = p.suffix.lower()
            try:
                if suffix == ".json":
                    obj = json.loads(p.read_text(encoding="utf-8"))
                    if p.name in ("case.json", "input.json") and isinstance(obj, dict) and not self.case:
                        self.case = obj
                    else:
                        self.jsons[rel] = obj
                elif suffix == ".csv":
                    with p.open("r", encoding="utf-8", errors="replace", newline="") as fh:
                        self.tables[rel] = list(csv.DictReader(fh))
                elif suffix in (".md", ".txt"):
                    self.texts[rel] = p.read_text(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                continue

    def all_text(self) -> str:
        parts = list(self.texts.values())
        for key in ("manuscript", "text", "draft", "content"):
            if isinstance(self.case.get(key), str):
                parts.append(self.case[key])
        return "\n".join(parts)


SAFE_MATH = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "exp": math.exp, "log": math.log, "sqrt": math.sqrt, "pi": math.pi, "e": math.e, "abs": abs}


class MathVerifierEngine:
    """Safely evaluates formulas, checks boundary limits, and verifies numerical substitutions."""

    def __init__(self, expr: str, tests: list[dict[str, Any]]) -> None:
        self.expr = expr
        self.tests = tests

    def _eval(self, env: dict[str, float]) -> float | None:
        if not self.expr:
            return None
        try:
            return float(eval(self.expr, {"__builtins__": {}}, {**SAFE_MATH, **env}))
        except Exception:
            return None

    def run(self) -> dict[str, Any]:
        checks = []
        for idx, t in enumerate(self.tests):
            if not isinstance(t, dict):
                continue
            env = {str(k): float(v) for k, v in (t.get("vars") or {}).items() if isinstance(v, (int, float))}
            got = self._eval(env)
            exp = t.get("expected")
            ok = (got is not None and exp is not None and abs(got - float(exp)) <= 1e-4 * max(1.0, abs(float(exp))))
            checks.append({"case": idx, "vars": env, "computed": got, "expected": exp, "passed": ok})
        bounds = []
        if "x" in self.expr:
            bounds.append({"probe": "x->0+", "value": self._eval({"x": 1e-6})})
            bounds.append({"probe": "x->large", "value": self._eval({"x": 1e4})})
        return {
            "expression": self.expr,
            "verification_checks": checks,
            "boundary_checks": bounds,
            "all_checks_passed": bool(checks) and all(c["passed"] for c in checks),
        }


def analyze(b: InputBundle) -> dict[str, Any]:
    expr = str(b.case.get("expression") or b.case.get("formula") or "")
    tests = b.case.get("test_points") or b.case.get("checks") or []
    return MathVerifierEngine(expr, tests if isinstance(tests, list) else []).run()


def scan(b: InputBundle) -> dict[str, Any]:
    return {
        "challenge_id": CHALLENGE_ID,
        "package": PACKAGE,
        "input_dir": str(b.dir),
        "case_json_found": bool(b.case),
        "text_files": sorted(b.texts),
        "csv_files": sorted(b.tables),
        "json_files": sorted(b.jsons),
    }


def verify(case_p: Path, res_p: Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = [f"Missing contract field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    return {"passed": not errs, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description=PACKAGE + " pipeline")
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
        out = scan(InputBundle(Path(args.input_dir)))
    elif args.cmd == "run":
        bundle = InputBundle(Path(args.input_dir))
        out = analyze(bundle)
        out.setdefault("case_id", bundle.case.get("case_id", PACKAGE + "-case"))
        out.setdefault("status", "completed")
        out.setdefault("challenge_id", CHALLENGE_ID)
    else:
        out = verify(Path(args.case_json), Path(args.result_json))
    op = Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
