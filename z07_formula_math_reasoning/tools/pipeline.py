#!/usr/bin/env python3
"""Rule-engine pipeline for z07_formula_math_reasoning (challenge-7c37626c)."""
import argparse
import ast
import json
import operator
import pathlib
from typing import Any

SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}


def _dim_add(a: list[int], b: list[int]) -> list[int]:
    return [x + y for x, y in zip(a, b)]


def _dim_sub(a: list[int], b: list[int]) -> list[int]:
    return [x - y for x, y in zip(a, b)]


def _eval_dim(node: ast.AST, dims: dict[str, list[int]]) -> list[int]:
    if isinstance(node, ast.Expression):
        return _eval_dim(node.body, dims)
    if isinstance(node, ast.Name):
        if node.id not in dims:
            raise KeyError(f"Undefined symbol: {node.id}")
        return list(dims[node.id])
    if isinstance(node, ast.Constant):
        return [0, 0, 0, 0, 0]
    if isinstance(node, ast.BinOp):
        lv = _eval_dim(node.left, dims)
        rv = _eval_dim(node.right, dims)
        if isinstance(node.op, ast.Mult):
            return _dim_add(lv, rv)
        if isinstance(node.op, ast.Div):
            return _dim_sub(lv, rv)
        if isinstance(node.op, (ast.Add, ast.Sub)):
            if lv != rv:
                raise ValueError(f"Dimension mismatch in +/-: {lv} vs {rv}")
            return lv
        if isinstance(node.op, ast.Pow) and isinstance(node.right, ast.Constant):
            p = int(node.right.value)
            return [x * p for x in lv]
    raise ValueError(f"Unsupported AST node: {type(node).__name__}")


def check_equation_dim(lhs: str, rhs: str, dims: dict[str, list[int]]) -> dict[str, Any]:
    try:
        ld = _eval_dim(ast.parse(lhs, mode="eval"), dims)
        rd = _eval_dim(ast.parse(rhs, mode="eval"), dims)
        return {"lhs": lhs, "rhs": rhs, "lhs_dim": ld, "rhs_dim": rd, "homogeneous": ld == rd, "error": None}
    except Exception as exc:
        return {"lhs": lhs, "rhs": rhs, "homogeneous": False, "error": str(exc)}


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "count": len(files)}


def run_formula_audit(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    dims = case_obj.get("dimensions", {})
    eqs = case_obj.get("equations", [])
    results = [check_equation_dim(eq["lhs"], eq["rhs"], dims) for eq in eqs if "lhs" in eq and "rhs" in eq]
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "equation_checks": results}


def verify_result(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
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
    ap = argparse.ArgumentParser(description="z07 formula & math reasoning pipeline")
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
        out = scan_dir(pathlib.Path(args.input_dir))
    elif args.cmd == "run":
        out = run_formula_audit(pathlib.Path(args.input_dir))
    else:
        out = verify_result(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
