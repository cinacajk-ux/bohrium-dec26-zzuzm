#!/usr/bin/env python3
"""Topic Novelty Evaluation engine for challenge-041f89c5"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-041f89c5"
PACKAGE = "z21_topic_novelty_eval"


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


class NoveltyDecomposer:
    """Decomposes proposal novelty across 4 dimensions and ranks closest local prior works."""

    DIMS = ("problem_novelty", "methodological_novelty", "dataset_setting_novelty", "evaluation_novelty")

    def __init__(self, proposal: dict[str, Any], prior_works: list[dict[str, Any]]) -> None:
        self.proposal = proposal
        self.prior = prior_works

    @staticmethod
    def _terms(obj: dict[str, Any]) -> set[str]:
        txt = " ".join(str(obj.get(k, "")) for k in ("title", "abstract", "problem", "method", "dataset", "evaluation"))
        return set(re.findall(r"[a-zA-Z]{4,}", txt.lower()))

    def run(self) -> dict[str, Any]:
        p_terms = self._terms(self.proposal)
        ranked = []
        for w in self.prior:
            w_terms = self._terms(w)
            shared = sorted(p_terms & w_terms)
            distinct = sorted(p_terms - w_terms)
            jac = round(len(shared) / max(1, len(p_terms | w_terms)), 4)
            ranked.append({
                "prior_id": w.get("id") or w.get("title", "prior"),
                "overlap_jaccard": jac,
                "shared_terms": shared[:15],
                "distinct_proposed_terms": distinct[:15],
            })
        ranked.sort(key=lambda x: -x["overlap_jaccard"])
        dims = {d: ("present" if self.proposal.get(d.replace("_novelty", "")) else "not_explicitly_specified") for d in self.DIMS}
        return {
            "novelty_dimensions": dims,
            "closest_prior_works": ranked[:5],
            "scope_note": "Novelty assessed strictly against provided local corpus; no global novelty claim.",
        }


def analyze(b: InputBundle) -> dict[str, Any]:
    prop = b.case.get("proposal") or b.case
    prior = [w for w in (b.case.get("prior_works") or b.case.get("documents") or []) if isinstance(w, dict)]
    return NoveltyDecomposer(prop if isinstance(prop, dict) else {}, prior).run()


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
