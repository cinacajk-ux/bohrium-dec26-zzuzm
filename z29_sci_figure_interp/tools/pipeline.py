#!/usr/bin/env python3
"""Rule-engine pipeline for z29_sci_figure_interp (challenge-f35e4ca5)."""
import argparse
import csv
import json
import pathlib
import re
from typing import Any

import numpy as np
from PIL import Image

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif", ".webp"}
TABLE_EXTS = {".csv", ".tsv"}
TEXT_EXTS = {".md", ".txt"}
VALID_TIERS = {"图中直接可读", "合理推断", "无法确定"}


def _inspect_image(img_path: pathlib.Path) -> dict[str, Any]:
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        dpi = im.info.get("dpi")
        arr = np.asarray(rgb, dtype=np.uint8)

    # Detect non-white foreground mask
    non_white = np.any(arr < 240, axis=2)
    ys, xs = np.where(non_white)
    if len(xs) > 0 and len(ys) > 0:
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    else:
        bbox = [0, 0, w, h]

    # Detect dark axis line candidates (rows/cols with high dark pixel density)
    dark = np.all(arr < 90, axis=2)
    row_density = dark.mean(axis=1)
    col_density = dark.mean(axis=0)
    h_axes = [int(r) for r in np.where(row_density > 0.35)[0][:6]]
    v_axes = [int(c) for c in np.where(col_density > 0.35)[0][:6]]

    # Estimate distinct chromatic curve clusters (exclude near-gray/black/white)
    mx = arr.max(axis=2).astype(np.int16)
    mn = arr.min(axis=2).astype(np.int16)
    chroma = mx - mn
    sat_pixels = arr[chroma > 45]
    hue_bins = set()
    if len(sat_pixels) > 0:
        step = max(1, len(sat_pixels) // 2000)
        for r, g, b in sat_pixels[::step]:
            hue_bins.add((int(r) // 64, int(g) // 64, int(b) // 64))

    return {
        "file": img_path.name,
        "width": w,
        "height": h,
        "aspect_ratio": round(w / max(1, h), 3),
        "dpi": list(dpi) if isinstance(dpi, tuple) else dpi,
        "ink_bbox": bbox,
        "horizontal_axis_candidates_y": h_axes,
        "vertical_axis_candidates_x": v_axes,
        "chromatic_cluster_count": len(hue_bins),
    }


def _parse_delimited_table(tbl_path: pathlib.Path) -> dict[str, Any]:
    delim = "\t" if tbl_path.suffix.lower() == ".tsv" else ","
    with tbl_path.open("r", encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.reader(fh, delimiter=delim)
        rows = [r for r in reader if any(c.strip() for c in r)]
    headers = rows[0] if rows else []
    data_rows = rows[1:] if len(rows) > 1 else []
    units = {}
    for h in headers:
        m = re.search(r"\(([^)]+)\)", h)
        if m:
            units[h] = m.group(1)
    pm_cells = sum(1 for r in data_rows for c in r if "±" in c or "+/-" in c)
    sig_cells = sum(1 for r in data_rows for c in r if "*" in c or "p<" in c.lower() or "p =" in c.lower())
    return {
        "file": tbl_path.name,
        "headers": headers,
        "row_count": len(data_rows),
        "detected_units": units,
        "error_bar_cells": pm_cells,
        "significance_cells": sig_cells,
        "preview_rows": data_rows[:5],
    }


def _find_missing_figure_gaps(text_blobs: list[str], present_images: list[str]) -> list[dict[str, str]]:
    present_nums = set()
    for name in present_images:
        for m in re.finditer(r"(?:fig|figure|sfig)[_\-\s]*([sS]?\d+)", name, re.I):
            present_nums.add(m.group(1).lower())
    gaps = []
    seen = set()
    for blob in text_blobs:
        for m in re.finditer(r"(?:Fig\.?|Figure)\s*([S]?\d+[a-z]?)", blob, re.I):
            fig_id = m.group(1)
            base_num = re.sub(r"[a-z]+$", "", fig_id, flags=re.I).lower()
            if present_images and base_num not in present_nums and fig_id.lower() not in seen:
                seen.add(fig_id.lower())
                gaps.append({
                    "figure_ref": f"Fig. {fig_id}",
                    "status": "无法确定",
                    "reason": "Caption/text references figure without a corresponding image file in input_dir.",
                })
    return gaps


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    images = [p for p in files if p.suffix.lower() in IMAGE_EXTS]
    tables = [p for p in files if p.suffix.lower() in TABLE_EXTS]
    texts = [p for p in files if p.suffix.lower() in TEXT_EXTS]
    jsons = [p for p in files if p.suffix.lower() == ".json"]
    return {
        "input_dir": str(input_dir),
        "image_files": [p.name for p in images],
        "table_files": [p.name for p in tables],
        "text_files": [p.name for p in texts],
        "json_files": [p.name for p in jsons],
        "total_files": len(files),
    }


def run_analysis(input_dir: pathlib.Path) -> dict[str, Any]:
    inv = scan_dir(input_dir)
    case_json = input_dir / "case.json"
    case_data = json.loads(case_json.read_text(encoding="utf-8")) if case_json.is_file() else {}
    case_id = case_data.get("case_id", "unknown")

    img_reports = []
    for p in sorted(input_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS:
            img_reports.append(_inspect_image(p))

    tbl_reports = []
    for p in sorted(input_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in TABLE_EXTS:
            tbl_reports.append(_parse_delimited_table(p))

    text_blobs = []
    for p in sorted(input_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in TEXT_EXTS:
            text_blobs.append(p.read_text(encoding="utf-8", errors="replace"))
    if case_data:
        text_blobs.append(json.dumps(case_data, ensure_ascii=False))

    gaps = _find_missing_figure_gaps(text_blobs, inv["image_files"])
    return {
        "case_id": case_id,
        "status": "ok",
        "evidence_tiers_allowed": sorted(VALID_TIERS),
        "image_inspections": img_reports,
        "table_inspections": tbl_reports,
        "missing_visual_gaps": gaps,
        "uncertainties": [g["reason"] for g in gaps],
    }


def verify_result(case_json: pathlib.Path, result_json: pathlib.Path) -> dict[str, Any]:
    case_data = json.loads(case_json.read_text(encoding="utf-8")) if case_json.is_file() else {}
    res_data = json.loads(result_json.read_text(encoding="utf-8"))
    errors = []
    if not res_data.get("case_id"):
        errors.append("Missing case_id")
    if not res_data.get("status"):
        errors.append("Missing status")
    req = case_data.get("output_contract", {}).get("required_fields", [])
    for k in req:
        if k not in res_data:
            errors.append(f"Missing contract field: {k}")
    for claim in res_data.get("claims", []):
        tier = claim.get("evidence_tier")
        if tier and tier not in VALID_TIERS:
            errors.append(f"Invalid evidence_tier: {tier}")
    return {"passed": len(errors) == 0, "errors": errors, "case_id": res_data.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="z29 scientific figure interpretation pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="Inventory images, tables, and text files")
    p_scan.add_argument("--input-dir", required=True)
    p_scan.add_argument("--out", required=True)

    p_run = sub.add_parser("run", help="Inspect figures, parse tables, and detect missing visual gaps")
    p_run.add_argument("--input-dir", required=True)
    p_run.add_argument("--out", required=True)

    p_ver = sub.add_parser("verify", help="Verify output result.json against case contract")
    p_ver.add_argument("--case-json", required=True)
    p_ver.add_argument("--result-json", required=True)
    p_ver.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "scan":
        out_obj = scan_dir(pathlib.Path(args.input_dir))
    elif args.cmd == "run":
        out_obj = run_analysis(pathlib.Path(args.input_dir))
    else:
        out_obj = verify_result(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    out_p = pathlib.Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(out_obj, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
