#!/usr/bin/env python3
"""Frontier Trend Analysis engine for challenge-073af7d3"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-073af7d3"
PACKAGE = "z22_frontier_trend_analysis"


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


class TrendAnalyzer:
    """Computes annual volume profile, smoothed keyword burst ratios, CAGR, and inflection points."""

    def __init__(self, records: list[dict[str, Any]], split_year: int | None = None) -> None:
        self.records = records
        self.split_year = split_year

    def run(self) -> dict[str, Any]:
        years: dict[int, int] = {}
        for r in self.records:
            y = r.get("year")
            if isinstance(y, int) or (isinstance(y, str) and y.isdigit()):
                yi = int(y)
                years[yi] = years.get(yi, 0) + 1
        sorted_y = sorted(years)
        if not sorted_y:
            return {"annual_volume": {}, "topic_trends": [], "inflection_year": None, "cagr": None,
                    "scope_note": "Finite local corpus only; no global extrapolation."}
        mid = self.split_year or (sorted_y[len(sorted_y) // 2])
        early_tot = sum(v for y, v in years.items() if y < mid)
        late_tot = sum(v for y, v in years.items() if y >= mid)
        kw_early: dict[str, int] = {}
        kw_late: dict[str, int] = {}
        for r in self.records:
            y = int(r.get("year") or mid)
            kws = r.get("keywords") or re.findall(r"[a-zA-Z]{4,}", str(r.get("title", "")).lower())
            target = kw_early if y < mid else kw_late
            for kw in set(str(k).lower() for k in kws):
                target[kw] = target.get(kw, 0) + 1

        trends = []
        for kw in sorted(set(kw_early) | set(kw_late)):
            e_cnt, l_cnt = kw_early.get(kw, 0), kw_late.get(kw, 0)
            burst = round((l_cnt + 0.5) / (e_cnt + 0.5), 3)
            label = "emerging" if burst >= 1.5 else ("declining_or_saturated" if burst <= 0.67 else "steady")
            trends.append({"keyword": kw, "early_count": e_cnt, "late_count": l_cnt, "burst_ratio": burst, "trend_class": label})
        trends.sort(key=lambda x: -x["burst_ratio"])

        span = max(1, sorted_y[-1] - sorted_y[0])
        cagr = round(((years[sorted_y[-1]] / max(1, years[sorted_y[0]])) ** (1.0 / span)) - 1.0, 4) if len(sorted_y) >= 2 else 0.0
        infl = max(sorted_y[1:], key=lambda y: years[y] - years.get(y - 1, 0)) if len(sorted_y) >= 2 else sorted_y[0]
        return {
            "annual_volume": {str(y): years[y] for y in sorted_y},
            "balance_check": {"split_year": mid, "early_total": early_tot, "late_total": late_tot},
            "cagr": cagr,
            "inflection_year": infl,
            "topic_trends": trends[:30],
            "scope_note": "Computed strictly from provided local corpus; no global funding/publication extrapolation.",
        }


def analyze(b: InputBundle) -> dict[str, Any]:
    recs = b.case.get("records") or b.case.get("documents") or b.case.get("papers") or []
    recs = [r for r in recs if isinstance(r, dict)]
    return TrendAnalyzer(recs, b.case.get("split_year")).run()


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
