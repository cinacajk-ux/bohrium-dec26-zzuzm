#!/usr/bin/env python3
"""zzu-zm Pipeline Wrapper for z45_curve_digitize_redraw (challenge-c429b75d)."""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

PKG_ROOT = Path(__file__).resolve().parent.parent
DIGITIZE_PY = PKG_ROOT / "digitize.py"


def scan_workspace(in_dir: Path) -> dict[str, Any]:
    files = []
    if in_dir.is_dir():
        for f in sorted(in_dir.rglob("*")):
            if f.is_file():
                files.append({"rel": f.relative_to(in_dir).as_posix(), "ext": f.suffix.lower(), "bytes": f.stat().st_size})
    case_json = in_dir / "case.json"
    case_data = json.loads(case_json.read_text(encoding="utf-8")) if case_json.is_file() else {}
    return {
        "challenge_id": "challenge-c429b75d",
        "file_count": len(files),
        "images": [f["rel"] for f in files if f["ext"] in (".png", ".jpg", ".jpeg")],
        "case_id": case_data.get("case_id", "z45-case"),
    }


def run_pipeline(in_dir: Path, out_path: Path, case_json: Path | None = None) -> dict[str, Any]:
    out_dir = out_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(DIGITIZE_PY), "--input-dir", str(in_dir), "--out", str(out_path)]
    if case_json is not None:
        cmd.extend(["--case-json", str(case_json)])
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        res = {"case_id": "z45-case", "status": "error", "stderr": proc.stderr}
        out_path.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        return res
    return json.loads(out_path.read_text(encoding="utf-8")) if out_path.is_file() else {"status": "completed"}


def verify_deliverables(case_p: Path, res_p: Path) -> dict[str, Any]:
    errors: list[str] = []
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8")) if res_p.is_file() else {}

    if not res_obj.get("status"):
        errors.append("Missing status in result.json")
    for req in case_obj.get("output_contract", {}).get("required_fields", []):
        if req not in res_obj:
            errors.append(f"Missing required field: {req}")

    out_dir = res_p.parent
    csv_p = out_dir / "data.csv"
    if csv_p.is_file():
        with csv_p.open("r", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        if not rows or rows[0] != ["series", "x", "y"]:
            errors.append("data.csv header must be series,x,y")
        elif len(rows) < 2:
            errors.append("data.csv has no data rows")
    svg_p = out_dir / "figure.svg"
    if svg_p.is_file():
        stxt = svg_p.read_text(encoding="utf-8", errors="replace")
        if "<text" not in stxt:
            errors.append("figure.svg missing editable <text> elements")
        if "data:image/" in stxt or "<image" in stxt:
            errors.append("figure.svg contains embedded raster image")

    return {"passed": len(errors) == 0, "errors": errors, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="z45_curve_digitize_redraw pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--input-dir", required=True)
        sp.add_argument("--out", required=True)
        sp.add_argument("--case-json", default=None)
    sp_v = sub.add_parser("verify")
    sp_v.add_argument("--case-json", required=True)
    sp_v.add_argument("--result-json", required=True)
    sp_v.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.cmd == "scan":
        out = scan_workspace(Path(args.input_dir))
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    elif args.cmd == "run":
        run_pipeline(Path(args.input_dir), Path(args.out), Path(args.case_json) if args.case_json else None)
    else:
        out = verify_deliverables(Path(args.case_json), Path(args.result_json))
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
