#!/usr/bin/env python3
"""Methods and Statistics Review engine for challenge-9e7302fd"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-9e7302fd"
PACKAGE = "z31_method_stat_review"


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


P_RE = re.compile(r"\bp\s*[<=>≤]\s*0?\.\d+", re.I)
EFFECT_RE = re.compile(r"cohen|hedges|effect size|odds ratio|hazard ratio|\bOR\b|\bHR\b|confidence interval|95\s*%\s*CI|\bCI\b|eta\s*squared|η", re.I)


class MethodStatReviewer:
    """Rule checks for design, sample size, assumptions, effect sizes, multiplicity and leakage."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.items: list[dict[str, Any]] = []

    def _flag(self, code: str, severity: str, evidence: str, fix: str) -> None:
        self.items.append({"code": code, "severity": severity, "evidence": evidence, "fix": fix})

    def design(self) -> None:
        t = self.text
        if re.search(r"\b(treatment|intervention|group[s]?|arm[s]?)\b", t, re.I):
            if not re.search(r"random", t, re.I):
                self._flag("NO_RANDOMIZATION", "major", "Groups compared but no randomization described", "State the allocation sequence and concealment method")
            if not re.search(r"blind|mask", t, re.I):
                self._flag("NO_BLINDING", "minor", "No blinding of assessors or participants mentioned", "Describe blinding or justify why it is impossible")
            if not re.search(r"control|placebo|comparator|reference", t, re.I):
                self._flag("NO_CONTROL", "major", "No control or comparator group", "Add a control arm or justify a single-arm design")

    def sample_size(self) -> None:
        if not re.search(r"power analysis|sample size (?:calculation|justification|was determined)|power of 0?\.8", self.text, re.I):
            self._flag("NO_SAMPLE_SIZE_JUSTIFICATION", "major", "No power analysis or sample-size rationale", "Report alpha, power, expected effect and resulting n")

    def assumptions(self) -> None:
        if re.search(r"t-test|anova|linear regression|pearson", self.text, re.I) and not re.search(r"normal|shapiro|levene|homogeneity|variance|residual", self.text, re.I):
            self._flag("UNCHECKED_ASSUMPTIONS", "major", "Parametric test used without normality/variance checks", "Report Shapiro-Wilk/Levene or switch to a rank-based test")

    def bare_p_values(self) -> None:
        for m in P_RE.finditer(self.text):
            window = self.text[max(0, m.start() - 160): m.end() + 160]
            if not EFFECT_RE.search(window):
                self._flag("BARE_P_VALUE", "major", window.strip().replace("\n", " ")[:120], "Add an effect size with a 95% confidence interval next to each p-value")
                break

    def multiplicity(self) -> None:
        if len(P_RE.findall(self.text)) >= 3 and not re.search(r"bonferroni|benjamini|holm|false discovery|\bFDR\b|tukey", self.text, re.I):
            self._flag("NO_MULTIPLICITY_CORRECTION", "major", f"{len(P_RE.findall(self.text))} p-values reported without correction", "Apply Bonferroni/Holm or Benjamini-Hochberg FDR and report adjusted p")

    def leakage(self) -> None:
        if re.search(r"feature selection|normali[sz]ation|imputation", self.text, re.I) and re.search(r"entire dataset|whole dataset|before (?:the )?split", self.text, re.I):
            self._flag("DATA_LEAKAGE", "major", "Preprocessing fitted on the full dataset before the train/test split", "Fit preprocessing inside each training fold only")

    def run(self) -> dict[str, Any]:
        for step in (self.design, self.sample_size, self.assumptions, self.bare_p_values, self.multiplicity, self.leakage):
            step()
        major = sum(1 for i in self.items if i["severity"] == "major")
        return {"review_items": self.items, "major_count": major, "minor_count": len(self.items) - major,
                "overall_recommendation": "major_revision" if major >= 2 else "minor_revision" if self.items else "accept_as_is"}


def analyze(b: InputBundle) -> dict[str, Any]:
    return MethodStatReviewer(b.all_text()).run()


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
