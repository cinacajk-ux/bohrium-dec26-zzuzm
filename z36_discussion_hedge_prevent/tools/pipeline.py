#!/usr/bin/env python3
"""zzu-zm Rule-Engine & Single-Entry Pipeline for z36_discussion_hedge_prevent (challenge-b54a152b)."""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

import yaml

def _read_docx_paragraphs(p: Path) -> list[str]:
    import zipfile, xml.etree.ElementTree as ET
    out = []
    with zipfile.ZipFile(p) as zf:
        if "word/document.xml" in zf.namelist():
            root = ET.fromstring(zf.read("word/document.xml"))
            for para in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
                txt = "".join(t.text or "" for t in para.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")).strip()
                if txt:
                    out.append(txt)
    return out

RULES_PATH = Path(__file__).resolve().parent.parent / "config" / "rules.yaml"


def load_rules() -> dict[str, Any]:
    if RULES_PATH.is_file():
        return yaml.safe_load(RULES_PATH.read_text(encoding="utf-8")) or {}
    return {"challenge_id": "challenge-b54a152b", "output_mode": "work_draft", "domain_kind": "discussion"}


def scan_workspace(in_dir: Path) -> dict[str, Any]:
    files = []
    if in_dir.is_dir():
        for f in sorted(in_dir.rglob("*")):
            if f.is_file():
                files.append({"rel": f.relative_to(in_dir).as_posix(), "ext": f.suffix.lower(), "bytes": f.stat().st_size})
    case_json = in_dir / "case.json"
    case_data = json.loads(case_json.read_text(encoding="utf-8")) if case_json.is_file() else {}
    return {
        "challenge_id": "challenge-b54a152b",
        "output_mode": "work_draft",
        "file_count": len(files),
        "files": files[:40],
        "required_fields": list((case_data.get("output_contract") or {}).get("required_fields", [])),
        "case_id": case_data.get("case_id", "z36_discussion_hedge_prevent-case"),
    }


def _clean_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    seen, cleaned, dupes, missing_cells = set(), [], 0, 0
    for r in rows:
        key = json.dumps(r, sort_keys=True, ensure_ascii=False)
        if key in seen:
            dupes += 1
            continue
        seen.add(key)
        row_out = {}
        for k, v in r.items():
            if v in (None, "", "NA", "N/A", "null", -999):
                missing_cells += 1
                row_out[k] = None
            else:
                row_out[k] = v
        cleaned.append(row_out)
    return {"rows_in": len(rows), "rows_out": len(cleaned), "duplicates_removed": dupes, "missing_cells": missing_cells, "cleaned_rows": cleaned}


def _stat_summary(vals: list[float]) -> dict[str, Any]:
    if not vals:
        return {"n": 0, "status": "insufficient_evidence"}
    mean_v = statistics.mean(vals)
    med_v = statistics.median(vals)
    sd_v = statistics.stdev(vals) if len(vals) > 1 else 0.0
    iqr_vals = sorted(vals)
    q1 = iqr_vals[len(iqr_vals) // 4]
    q3 = iqr_vals[(3 * len(iqr_vals)) // 4]
    anomalies = [v for v in vals if abs(v - mean_v) > 2.5 * sd_v] if sd_v > 0 else []
    return {"n": len(vals), "mean": round(mean_v, 4), "median": round(med_v, 4), "sd": round(sd_v, 4), "iqr": round(q3 - q1, 4), "anomalies": anomalies}


def run_domain(in_dir: Path, out_path: Path, case_json: Path | None = None) -> dict[str, Any]:
    rules = load_rules()
    cpath = case_json if case_json else (in_dir / "case.json")
    case_data = json.loads(cpath.read_text(encoding="utf-8")) if cpath.is_file() else {}
    manifest = scan_workspace(in_dir)

    csv_files = sorted(in_dir.rglob("*.csv")) if in_dir.is_dir() else []
    csv_rows: list[dict[str, Any]] = []
    if csv_files:
        with csv_files[0].open("r", encoding="utf-8", errors="replace") as f:
            csv_rows = list(csv.DictReader(f))

    raw_rows = case_data.get("rows") or case_data.get("records") or csv_rows
    num_vals: list[float] = []
    for x in (case_data.get("values") or []):
        try:
            num_vals.append(float(x))
        except (TypeError, ValueError):
            pass

    domain_result: dict[str, Any] = {
        "case_id": case_data.get("case_id", manifest["case_id"]),
        "challenge_id": "challenge-b54a152b",
        "package": "z36_discussion_hedge_prevent",
        "output_mode": "work_draft",
        "domain_kind": "discussion",
        "status": "completed",
        "rules_applied": rules.get("domain_rules", []),
        "input_summary": {"file_count": manifest["file_count"], "required_fields": manifest["required_fields"]},
    }

    if "discussion" in ("data_clean", "dedup", "standardize") and raw_rows:
        domain_result["cleaning_report"] = _clean_rows(raw_rows)
    elif "discussion" in ("stat_test", "anomaly", "method_rev") and num_vals:
        domain_result["statistics"] = _stat_summary(num_vals)
    elif "discussion" in ("qa", "prisma", "synth", "compare", "cite_audit", "arg_audit", "compliance"):
        docs = case_data.get("documents") or case_data.get("claims") or case_data.get("studies") or []
        domain_result["records_audited"] = len(docs)
        domain_result["traceability_enforced"] = True
    elif "work_draft" == "work_draft":
        domain_result["work_diagnostics"] = {
            "note": "Diagnostic checklist generated in /app/work; final deliverable must be authored directly in /app/output/.",
            "guardrails": rules.get("anti_over_edit_guardrails", []),
        }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(domain_result, ensure_ascii=False, indent=2), encoding="utf-8")
    return domain_result


def verify_output(case_json: Path, result_json: Path) -> dict[str, Any]:
    if not result_json.is_file():
        return {"passed": False, "errors": [f"Missing result: {result_json}"]}
    res = json.loads(result_json.read_text(encoding="utf-8"))
    errors = []
    if case_json.is_file():
        cdata = json.loads(case_json.read_text(encoding="utf-8"))
        req = (cdata.get("output_contract") or {}).get("required_fields", [])
        for k in req:
            if k not in res:
                errors.append(f"Missing required_field: {k}")
        if cdata.get("case_id") and res.get("case_id") != cdata.get("case_id"):
            errors.append("case_id mismatch")
    return {"passed": len(errors) == 0, "errors": errors}


def main() -> int:
    ap = argparse.ArgumentParser(description="zzu-zm Rule-Engine Pipeline (z36_discussion_hedge_prevent)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Inventory /input files and contract")
    p_scan.add_argument("--input-dir", default="/input")
    p_scan.add_argument("--out", default="/app/work/scan_manifest.json")

    p_run = sub.add_parser("run", help="Execute domain pipeline")
    p_run.add_argument("--input-dir", default="/input")
    p_run.add_argument("--case-json", default=None)
    p_run.add_argument("--out", default="/app/work/tool_output.json" if "work_draft" == "work_draft" else "/app/output/result.json")

    p_ver = sub.add_parser("verify", help="Verify output_contract compliance")
    p_ver.add_argument("--case-json", default="/input/case.json")
    p_ver.add_argument("--result-json", default="/app/output/result.json")
    p_ver.add_argument("--out", default="/app/work/verify_report.json")

    args = ap.parse_args()
    if args.cmd == "scan":
        res = scan_workspace(Path(args.input_dir))
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"status": "ok", "files": res["file_count"]}))
        return 0
    if args.cmd == "run":
        res = run_domain(Path(args.input_dir), Path(args.out), Path(args.case_json) if args.case_json else None)
        print(json.dumps({"status": "ok", "package": "z36_discussion_hedge_prevent"}))
        return 0
    rep = verify_output(Path(args.case_json), Path(args.result_json))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(rep))
    return 0 if rep["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
