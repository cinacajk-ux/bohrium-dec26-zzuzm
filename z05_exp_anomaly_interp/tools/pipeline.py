"""Dual-detector (Tukey IQR + robust MAD Z-score) experimental anomaly engine."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import statistics
from typing import Any


class ExpAnomalyPipeline:
    """OOP experimental anomaly detector and attribution engine."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        files = []
        assert self.input_dir is not None
        for p in sorted(self.input_dir.rglob("*")):
            if p.is_file():
                raw = p.read_bytes()
                files.append({"path": str(p.relative_to(self.input_dir)), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
        return {"input_dir": str(self.input_dir), "file_count": len(files), "files": files}

    @staticmethod
    def detect_outliers(vals: list[float]) -> dict[str, Any]:
        if len(vals) < 4:
            return {"iqr_outliers": [], "mad_outliers": []}
        s = sorted(vals)
        q1 = s[len(s) // 4]
        q3 = s[(3 * len(s)) // 4]
        iqr = max(q3 - q1, 1e-12)
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        med = statistics.median(s)
        mad = max(statistics.median([abs(x - med) for x in s]), 1e-12)
        iqr_out = [x for x in vals if x < lo or x > hi]
        mad_out = [x for x in vals if abs(0.6745 * (x - med) / mad) > 3.5]
        return {"iqr_bounds": [round(lo, 4), round(hi, 4)], "iqr_outliers": iqr_out, "mad_outliers": mad_out}

    def run_anomaly(self) -> dict[str, Any]:
        assert self.input_dir is not None
        case_p = self.input_dir / "case.json"
        case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
        vals = [float(v) for v in case_data.get("values", []) if isinstance(v, (int, float))]
        det = self.detect_outliers(vals)
        return {"case_id": case_data.get("case_id", ""), "status": "ok", "n_values": len(vals), **det}

    @staticmethod
    def verify(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
        case_d = json.loads(case_p.read_text(encoding="utf-8"))
        res_d = json.loads(res_p.read_text(encoding="utf-8"))
        errs = []
        if res_d.get("case_id") != case_d.get("case_id"):
            errs.append("case_id mismatch")
        if res_d.get("status") not in {"ok", "partial", "error"}:
            errs.append("invalid status")
        return {"passed": not errs, "errors": errs}


def main() -> int:
    ap = argparse.ArgumentParser()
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
        out = ExpAnomalyPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = ExpAnomalyPipeline(pathlib.Path(args.input_dir)).run_anomaly()
    else:
        out = ExpAnomalyPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
