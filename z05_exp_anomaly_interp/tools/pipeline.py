#!/usr/bin/env python3
"""Experimental Anomaly Interpretation engine for challenge-8354c69a"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-8354c69a"
PACKAGE = "z05_exp_anomaly_interp"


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


ATTRIBUTION = ("instrument_drift", "contamination_or_prep", "entry_or_unit_error", "genuine_physical_mechanism")


class AnomalyInterpreter:
    """Z-score, modified Z-score (MAD) and IQR consensus detection with sensitivity analysis."""

    def __init__(self, series: dict[str, list[float]]) -> None:
        self.series = series

    @staticmethod
    def _flags(vals: list[float]) -> dict[int, list[str]]:
        flagged: dict[int, list[str]] = {}
        n = len(vals)
        if n < 4:
            return flagged
        mean, sd = statistics.fmean(vals), statistics.pstdev(vals)
        med = statistics.median(vals)
        mad = statistics.median([abs(v - med) for v in vals])
        srt = sorted(vals)
        q1, q3 = srt[n // 4], srt[(3 * n) // 4]
        iqr = q3 - q1
        for i, v in enumerate(vals):
            hit = []
            if sd > 0 and abs(v - mean) / sd > (2.5 if n < 10 else 3.0):
                hit.append("zscore")
            if mad > 0 and abs(0.6745 * (v - med) / mad) > 3.5:
                hit.append("modified_z")
            if iqr > 0 and (v < q1 - 1.5 * iqr or v > q3 + 1.5 * iqr):
                hit.append("iqr")
            if hit:
                flagged[i] = hit
        return flagged

    @staticmethod
    def _attribute(vals: list[float], idx: int, run_len: int) -> str:
        med = statistics.median(vals) or 1.0
        ratio = abs(vals[idx] / med) if med else 0
        if ratio >= 8 or (0 < ratio <= 0.125):
            return "entry_or_unit_error"
        if run_len >= 3:
            return "genuine_physical_mechanism"
        k = len(vals)
        if k >= 6 and idx >= k - 2 or idx <= 1:
            return "instrument_drift"
        return "contamination_or_prep"

    @staticmethod
    def _summary(vals: list[float]) -> dict[str, float]:
        return {"n": len(vals), "mean": round(statistics.fmean(vals), 4), "median": round(statistics.median(vals), 4),
                "sd": round(statistics.pstdev(vals), 4)} if vals else {"n": 0}

    def run(self) -> dict[str, Any]:
        report, total = {}, 0
        for name, vals in self.series.items():
            flagged = self._flags(vals)
            consensus = sorted(i for i, h in flagged.items() if len(h) >= 2 or "modified_z" in h)
            runs, anomalies = 0, []
            for i in consensus:
                runs = runs + 1 if (i - 1) in consensus else 1
                anomalies.append({"index": i, "value": vals[i], "methods": flagged[i],
                                  "attribution_hypothesis": self._attribute(vals, i, runs), "evidence_required": True})
            kept = [v for i, v in enumerate(vals) if i not in consensus]
            report[name] = {"anomalies": anomalies, "with_outliers": self._summary(vals), "without_outliers": self._summary(kept),
                            "raw_observations_preserved": len(vals)}
            total += len(anomalies)
        return {"anomaly_report": report, "total_anomalies": total, "attribution_buckets": list(ATTRIBUTION),
                "note": "Attributions are hypotheses; raw observations are never deleted."}


def _collect_series(b: InputBundle) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {}
    case = b.case
    if isinstance(case.get("series"), dict):
        for k, v in case["series"].items():
            out[str(k)] = [float(x) for x in v if isinstance(x, (int, float))]
    if isinstance(case.get("values"), list):
        out["values"] = [float(x) for x in case["values"] if isinstance(x, (int, float))]
    for rel, rows in b.tables.items():
        for col in (rows[0].keys() if rows else []):
            nums = []
            for r in rows:
                try:
                    nums.append(float(r[col]))
                except (TypeError, ValueError):
                    pass
            if len(nums) >= max(4, len(rows) // 2):
                out[f"{rel}:{col}"] = nums
    return out


def analyze(b: InputBundle) -> dict[str, Any]:
    series = _collect_series(b)
    res = AnomalyInterpreter(series).run()
    res["coverage"] = {"series_analysed": sorted(series), "csv_files": sorted(b.tables)}
    return res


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
