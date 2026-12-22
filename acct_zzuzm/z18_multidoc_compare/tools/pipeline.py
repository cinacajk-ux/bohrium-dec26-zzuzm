#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z18_multidoc_compare (challenge-95061011)."""
import argparse
import json
import pathlib
from typing import Any

AXES = ("task", "metric", "units", "material", "pollutant", "budget")


class MultiDocComparePipeline:
    """Tests 6-axis comparability across corpus documents before quantitative synthesis."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def compare_docs(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "comparison-workorder.json"
        if not cp.is_file():
            cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        docs = case_obj.get("documents", [])
        mismatch_axes = []
        if len(docs) >= 2:
            for ax in AXES:
                vals = {str(d.get(ax, "")).strip() for d in docs if d.get(ax) is not None}
                if len(vals) > 1:
                    mismatch_axes.append(ax)
        matrix = [{"doc_id": d.get("id", f"D{i}"), "axes": {ax: d.get(ax) for ax in AXES}} for i, d in enumerate(docs, start=1)]
        return {
            "case_id": case_obj.get("case_id", "unknown"),
            "status": "ok",
            "document_count": len(docs),
            "comparable": len(mismatch_axes) == 0 and len(docs) >= 2,
            "mismatch_axes": mismatch_axes,
            "matrix": matrix,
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
    ap = argparse.ArgumentParser(description="z18 multi-document comparison pipeline")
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
        out = MultiDocComparePipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = MultiDocComparePipeline(pathlib.Path(args.input_dir)).compare_docs()
    else:
        out = MultiDocComparePipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
