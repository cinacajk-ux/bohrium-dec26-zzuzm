#!/usr/bin/env python3
"""Rule-engine pipeline for z06_lit_data_standardize (challenge-f4bca185)."""
import argparse
import csv
import json
import pathlib
from typing import Any

FACTORS = {
    "mg/l": 1.0,
    "ug/ml": 1.0,
    "μg/ml": 1.0,
    "ug/l": 0.001,
    "μg/l": 0.001,
    "g/l": 1000.0,
}


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "count": len(files)}


def run_standardize(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    csvs = sorted(input_dir.rglob("*.csv"))
    kept, duplicates_merged, unknown_unit_queue, changelog = [], [], [], []
    seen: dict[tuple[str, str, str], int] = {}

    if csvs:
        with csvs[0].open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            for idx, row in enumerate(csv.DictReader(fh), start=1):
                pid = str(row.get("paper_id", "")).strip()
                cond = str(row.get("condition", "")).strip()
                metric = str(row.get("metric", "")).strip()
                unit = str(row.get("unit", "")).strip().lower()
                raw_val = str(row.get("value", "")).strip()

                if unit not in FACTORS:
                    unknown_unit_queue.append({"row": idx, "paper_id": pid, "raw_value": raw_val, "raw_unit": unit, "rule": "Q1"})
                    changelog.append({"row": idx, "rule": "Q1", "action": "quarantined_unknown_unit"})
                    continue

                key = (pid, cond, metric)
                if key in seen:
                    duplicates_merged.append({"row": idx, "merged_into": seen[key], "key": list(key), "rule": "D1"})
                    changelog.append({"row": idx, "rule": "D1", "action": "merged_true_duplicate"})
                    continue

                seen[key] = idx
                try:
                    std_val = round(float(raw_val) * FACTORS[unit], 6)
                except ValueError:
                    std_val = None
                kept.append({
                    "row": idx, "paper_id": pid, "condition": cond, "metric": metric,
                    "raw_value": raw_val, "raw_unit": unit, "std_value": std_val, "std_unit": "mg/L",
                })
                changelog.append({"row": idx, "rule": "U1", "action": "standardized_unit"})

    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "kept_records": kept,
        "duplicates_merged": duplicates_merged,
        "unknown_unit_queue": unknown_unit_queue,
        "changelog": changelog,
    }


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
    ap = argparse.ArgumentParser(description="z06 literature data standardization pipeline")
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
        out = run_standardize(pathlib.Path(args.input_dir))
    else:
        out = verify_result(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
