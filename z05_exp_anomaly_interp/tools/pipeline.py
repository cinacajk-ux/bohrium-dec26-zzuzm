#!/usr/bin/env python3
"""Rule-engine pipeline for z05_exp_anomaly_interp (challenge-8354c69a)."""
import argparse
import csv
import json
import math
import pathlib
import statistics
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

S_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _read_xlsx_sheets(xlsx_p: pathlib.Path) -> dict[str, list[list[str]]]:
    sheets: dict[str, list[list[str]]] = {}
    with zipfile.ZipFile(xlsx_p, "r") as zf:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            sr = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in sr.iter(f"{S_NS}si"):
                shared.append("".join(t.text or "" for t in si.iter(f"{S_NS}t")))
        sheet_files = sorted([n for n in zf.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")])
        for sf in sheet_files:
            root = ET.fromstring(zf.read(sf))
            rows: list[list[str]] = []
            for row_el in root.iter(f"{S_NS}row"):
                r_vals: list[str] = []
                for c_el in row_el.findall(f"{S_NS}c"):
                    t_attr = c_el.attrib.get("t", "")
                    v_el = c_el.find(f"{S_NS}v")
                    val = v_el.text if v_el is not None and v_el.text is not None else ""
                    if t_attr == "s" and val.isdigit() and int(val) < len(shared):
                        val = shared[int(val)]
                    r_vals.append(val)
                if any(x != "" for x in r_vals):
                    rows.append(r_vals)
            sheets[pathlib.Path(sf).name] = rows
    return sheets


def _detect_mad_outliers(values: list[float], source_tag: str) -> list[dict[str, Any]]:
    if len(values) < 4:
        return []
    med = statistics.median(values)
    abs_devs = [abs(v - med) for v in values]
    mad = statistics.median(abs_devs)
    anomalies = []
    for idx, v in enumerate(values, start=1):
        if mad > 0:
            mz = 0.6745 * (v - med) / mad
            is_out = abs(mz) > 3.5
        else:
            mz = 0.0 if v == med else 99.0
            is_out = v != med
        if is_out:
            anomalies.append({
                "source": source_tag,
                "index": idx,
                "value": v,
                "median": med,
                "modified_z": round(mz, 3),
                "epistemic_tier": "observed_data_anomaly",
            })
    return anomalies


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "count": len(files)}


def run_anomaly_scan(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    anomalies: list[dict[str, Any]] = []
    sheets_parsed = 0

    for xp in sorted(input_dir.rglob("*.xlsx")):
        sh_map = _read_xlsx_sheets(xp)
        sheets_parsed += len(sh_map)
        for sname, rows in sh_map.items():
            nums = []
            for r in rows:
                for cell in r:
                    try:
                        nums.append(float(cell))
                    except ValueError:
                        pass
            anomalies.extend(_detect_mad_outliers(nums, f"{xp.name}:{sname}"))

    for cp_csv in sorted(input_dir.rglob("*.csv")):
        nums = []
        with cp_csv.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            for row in csv.reader(fh):
                for cell in row:
                    try:
                        nums.append(float(cell))
                    except ValueError:
                        pass
        anomalies.extend(_detect_mad_outliers(nums, cp_csv.name))

    if case_obj.get("values"):
        nums = [float(x) for x in case_obj["values"] if isinstance(x, (int, float))]
        anomalies.extend(_detect_mad_outliers(nums, "case.json:values"))

    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "xlsx_sheets_parsed": sheets_parsed,
        "anomaly_count": len(anomalies),
        "anomalies": anomalies,
        "uncertainties": ["Root cause requires benchtop verification (unconfirmed_needs_wet_check)."] if anomalies else [],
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
    ap = argparse.ArgumentParser(description="z05 experimental anomaly interpretation pipeline")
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
        out = run_anomaly_scan(pathlib.Path(args.input_dir))
    else:
        out = verify_result(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
