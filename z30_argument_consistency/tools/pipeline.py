#!/usr/bin/env python3
"""Argument Consistency Audit engine for challenge-16d4414d"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-16d4414d"
PACKAGE = "z30_argument_consistency"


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


SECTION_RE = re.compile(r"^\s{0,3}(?:#{1,3}\s*)?(abstract|introduction|methods?|materials and methods|results?|discussion|conclusions?)\b[:\s]*$", re.I | re.M)
N_RE = re.compile(r"\bn\s*=\s*(\d+)|(\d+)\s+(?:patients|participants|samples|subjects|mice|rats|cases)", re.I)
METRIC_RE = re.compile(r"\b(accuracy|sensitivity|specificity|auc|f1|precision|recall|survival rate|response rate)\b\s*(?:of|was|were|=|:|reached|improved to)?\s*(\d+(?:\.\d+)?)\s*(%?)", re.I)
CAUSAL_RE = re.compile(r"\b(?:proves?|causes?|caused|leads? to|demonstrates? causality|results? in)\b|证明了因果|导致", re.I)
CORR_RE = re.compile(r"\b(?:correlat\w+|associat\w+|observational|cross-sectional|retrospective)\b|相关|观察性", re.I)
NARROW_RE = re.compile(r"single[- ]cent(?:er|re)|single institution|one hospital|healthy volunteers|college students|in vitro|\bmice\b|\bmale only\b", re.I)
BROAD_RE = re.compile(r"\ball patients\b|universal(?:ly)?|generali[sz]e\w* to (?:all|the general)|any population|in humans|所有患者|普遍适用", re.I)


class ArgumentAuditor:
    """Cross-section consistency auditor; returns zero findings for internally consistent drafts."""

    def __init__(self, sections: dict[str, str]) -> None:
        self.sections = sections
        self.findings: list[dict[str, Any]] = []

    @staticmethod
    def split(text: str) -> dict[str, str]:
        marks = [(m.start(), m.end(), m.group(1).lower()) for m in SECTION_RE.finditer(text)]
        out: dict[str, str] = {}
        for i, (_s, e, name) in enumerate(marks):
            end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
            key = "methods" if name.startswith(("method", "materials")) else "results" if name.startswith("result") else "conclusion" if name.startswith("conclusion") else name
            out[key] = out.get(key, "") + text[e:end]
        return out

    def _add(self, kind: str, severity: str, detail: str, anchors: list[str]) -> None:
        self.findings.append({"type": kind, "severity": severity, "detail": detail, "anchors": anchors})

    def check_sample_sizes(self) -> dict[str, int]:
        primary: dict[str, int] = {}
        for name, txt in self.sections.items():
            vals = [int(a or b) for a, b in N_RE.findall(txt)]
            if vals:
                primary[name] = max(vals)
        distinct = set(primary.values())
        if len(distinct) > 1 and not any(re.search(r"of whom|subgroup|excluded|dropped out|analy[sz]ed", self.sections.get(s, ""), re.I) for s in primary):
            self._add("n_mismatch", "major", f"Sample size differs across sections: {primary}", sorted(primary))
        return primary

    def check_metrics(self) -> None:
        seen: dict[str, dict[str, float]] = {}
        for name, txt in self.sections.items():
            for metric, val, _pct in METRIC_RE.findall(txt):
                seen.setdefault(metric.lower(), {})[name] = float(val)
        for metric, per in seen.items():
            if len(per) > 1 and max(per.values()) - min(per.values()) > 0.5:
                self._add("metric_conflict", "major", f"{metric} reported inconsistently: {per}", sorted(per))

    def check_causal_language(self) -> None:
        for name, txt in self.sections.items():
            if name in ("results", "discussion", "conclusion", "abstract") and CORR_RE.search(self.sections.get("methods", "") + txt) and CAUSAL_RE.search(txt):
                self._add("logic_jump", "major", "Observational/correlational design paired with causal wording", [name])

    def check_scope(self) -> None:
        narrow = NARROW_RE.search(self.sections.get("methods", ""))
        for name in ("abstract", "discussion", "conclusion"):
            if narrow and BROAD_RE.search(self.sections.get(name, "")):
                self._add("scope_overreach", "minor", f"Methods limit scope ('{narrow.group(0)}') but {name} generalises broadly", [name, "methods"])

    def run(self) -> dict[str, Any]:
        primary = self.check_sample_sizes()
        self.check_metrics()
        self.check_causal_language()
        self.check_scope()
        return {"finding_count": len(self.findings), "findings": self.findings, "numerical_anchors": {"primary_n": primary},
                "sections_found": sorted(self.sections)}


def analyze(b: InputBundle) -> dict[str, Any]:
    secs = b.case.get("sections")
    if isinstance(secs, dict):
        sections = {str(k).lower(): str(v) for k, v in secs.items()}
    else:
        sections = ArgumentAuditor.split(b.all_text())
        if not sections and b.all_text().strip():
            sections = {"body": b.all_text()}
    return ArgumentAuditor(sections).run()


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
