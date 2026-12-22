#!/usr/bin/env python3
"""Literature Screening and Ranking engine for challenge-2dd1f64c"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-2dd1f64c"
PACKAGE = "z14_lit_screen_rank"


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


DESIGN_WEIGHT = {"rct": 1.0, "randomized": 1.0, "cohort": 0.7, "case-control": 0.6, "cross-sectional": 0.45, "case report": 0.2, "review": 0.3}


class ScreeningRanker:
    """Applies explicit inclusion/exclusion criteria, then ranks with a transparent weighted score."""

    WEIGHTS = {"relevance": 0.4, "rigor": 0.3, "sample": 0.15, "recency": 0.15}

    def __init__(self, candidates: list[dict[str, Any]], criteria: dict[str, Any]) -> None:
        self.candidates = candidates
        self.criteria = criteria

    def _pico_hits(self, text: str) -> dict[str, bool]:
        pico = self.criteria.get("pico") or {}
        return {k: bool(v) and bool(re.search(re.escape(str(v)), text, re.I)) for k, v in pico.items()}

    def evaluate(self, cand: dict[str, Any]) -> dict[str, Any]:
        text = " ".join(str(cand.get(k, "")) for k in ("title", "abstract", "design"))
        reasons = []
        ymin = self.criteria.get("year_min")
        if ymin and cand.get("year") and int(cand["year"]) < int(ymin):
            reasons.append(f"year<{ymin}")
        for term in self.criteria.get("exclude", []) or []:
            if re.search(re.escape(str(term)), text, re.I):
                reasons.append(f"excluded_term:{term}")
        allowed = [d.lower() for d in self.criteria.get("allowed_designs", [])]
        if allowed and str(cand.get("design", "")).lower() not in allowed:
            reasons.append("design_not_allowed")
        hits = self._pico_hits(text)
        for term in self.criteria.get("include", []) or []:
            if not re.search(re.escape(str(term)), text, re.I):
                reasons.append(f"missing_include_term:{term}")
        coverage = (sum(hits.values()) / len(hits)) if hits else (0.5 if not reasons else 0.2)
        design = DESIGN_WEIGHT.get(str(cand.get("design", "")).lower(), 0.4)
        n = float(cand.get("n") or 0)
        sample = min(1.0, math.log10(n + 1) / 3.5) if n else 0.2
        year = int(cand.get("year") or 2000)
        recency = max(0.0, min(1.0, (year - 2010) / 16))
        w = self.WEIGHTS
        score = round(w["relevance"] * coverage + w["rigor"] * design + w["sample"] * sample + w["recency"] * recency, 4)
        return {"id": cand.get("id"), "score": score, "pico_coverage": coverage, "exclusion_reasons": reasons,
                "decision": "exclude" if reasons else "include", "justification": {"pico_hits": hits, "design": cand.get("design")}}

    def run(self) -> dict[str, Any]:
        evals = [self.evaluate(c) for c in self.candidates]
        included = sorted([e for e in evals if e["decision"] == "include"], key=lambda e: -e["score"])
        excluded = [e for e in evals if e["decision"] == "exclude"]
        borderline = [e for e in excluded if len(e["exclusion_reasons"]) == 1 and e["pico_coverage"] >= 0.5]
        tally: dict[str, int] = {}
        for e in excluded:
            for r in e["exclusion_reasons"]:
                key = r.split(":")[0]
                tally[key] = tally.get(key, 0) + 1
        return {"ranked_shortlist": included, "excluded": excluded, "borderline_review_pool": borderline,
                "prisma_exclusion_tally": tally, "weights": self.WEIGHTS,
                "counts": {"screened": len(evals), "included": len(included), "excluded": len(excluded)}}


def analyze(b: InputBundle) -> dict[str, Any]:
    cands = b.case.get("candidates") or b.case.get("records") or b.case.get("documents") or []
    cands = [c for c in cands if isinstance(c, dict)]
    return ScreeningRanker(cands, b.case.get("criteria") or {}).run()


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
