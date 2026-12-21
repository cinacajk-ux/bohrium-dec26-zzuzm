#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z41_series_style_unify (challenge-c6011c12)."""
import argparse
import json
import pathlib
from typing import Any

import numpy as np
from PIL import Image


class SeriesStylePipeline:
    """Audits PNG figure series for aspect-ratio consistency and background luminance drift."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def audit_series(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        imgs = sorted(p for p in self.input_dir.rglob("*.png"))
        stats = []
        for ip in imgs:
            with Image.open(ip) as im:
                rgb = im.convert("RGB")
                w, h = rgb.size
                arr = np.asarray(rgb, dtype=np.float32)
                bg_lum = float(arr.mean())
                stats.append({"file": ip.name, "aspect": round(w / max(1, h), 3), "mean_luminance": round(bg_lum, 2)})
        aspect_mismatch = len({s["aspect"] for s in stats}) > 1
        bg_drift = (max(s["mean_luminance"] for s in stats) - min(s["mean_luminance"] for s in stats) > 40.0) if len(stats) >= 2 else False
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "figure_stats": stats, "aspect_mismatch": aspect_mismatch, "background_drift": bg_drift}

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
    ap = argparse.ArgumentParser(description="z41 series style unification pipeline")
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
        out = SeriesStylePipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = SeriesStylePipeline(pathlib.Path(args.input_dir)).audit_series()
    else:
        out = SeriesStylePipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
