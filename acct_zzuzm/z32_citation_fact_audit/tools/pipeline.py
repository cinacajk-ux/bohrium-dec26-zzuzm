#!/usr/bin/env python3
"""Citation and Fact Audit engine for challenge-cbe96f01"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-cbe96f01"
PACKAGE = "z32_citation_fact_audit"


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


NUM_CITE_RE = re.compile(r"\[(\d+(?:\s*[,\-–]\s*\d+)*)\]")
AY_CITE_RE = re.compile(r"\(?([A-Z][A-Za-z\-]+)(?: et al\.?| and [A-Z][A-Za-z\-]+)?,?\s*\(?((?:19|20)\d{2})[a-z]?\)?")
REF_HEAD_RE = re.compile(r"^\s{0,3}(?:#{1,3}\s*)?(?:references|bibliography|参考文献)\s*$", re.I | re.M)


class CitationAuditor:
    """Matches in-text citations to the reference list and flags context distortion."""

    def __init__(self, text: str) -> None:
        m = REF_HEAD_RE.search(text)
        self.body = text[: m.start()] if m else text
        self.refs_raw = text[m.end():] if m else ""
        self.refs: dict[str, str] = {}
        self.ay_refs: list[tuple[str, str, str]] = []
        self._parse_refs()

    def _parse_refs(self) -> None:
        for idx, line in enumerate([l.strip() for l in self.refs_raw.splitlines() if l.strip()], 1):
            mnum = re.match(r"^\[?(\d+)[\].]\s*(.+)$", line)
            if mnum:
                self.refs[mnum.group(1)] = mnum.group(2)
            else:
                my = re.match(r"^\[?([A-Z][A-Za-z\-]+)\]?.*?((?:19|20)\d{2})", line)
                if my:
                    self.ay_refs.append((my.group(1), my.group(2), line))
                    self.refs.setdefault(f"ay{idx}", line)

    @staticmethod
    def _expand(spec: str) -> list[str]:
        out: list[str] = []
        for part in re.split(r"\s*,\s*", spec):
            rng = re.match(r"(\d+)\s*[\-–]\s*(\d+)", part)
            out.extend([str(i) for i in range(int(rng.group(1)), int(rng.group(2)) + 1)] if rng else [part.strip()])
        return out

    def run(self) -> dict[str, Any]:
        cited_num = sorted({n for m in NUM_CITE_RE.finditer(self.body) for n in self._expand(m.group(1))}, key=int)
        orphans = [n for n in cited_num if n not in self.refs]
        uncited = [k for k in self.refs if k.isdigit() and k not in cited_num]
        ay_orphans, mismatches = [], []
        for m in AY_CITE_RE.finditer(self.body):
            author, year = m.group(1), m.group(2)
            same_author = [r for r in self.ay_refs if r[0].lower() == author.lower()]
            if not same_author:
                ay_orphans.append(f"{author} {year}")
            elif all(r[1] != year for r in same_author):
                mismatches.append({"cited": f"{author} {year}", "reference_years": [r[1] for r in same_author]})
        distortions = []
        for sent in re.split(r"(?<=[.!?。])\s+", self.body):
            for m in NUM_CITE_RE.finditer(sent):
                for n in self._expand(m.group(1)):
                    ref = self.refs.get(n, "")
                    if re.search(r"review|survey|meta-analysis", ref, re.I) and re.search(r"proved|demonstrated|conclusively|we found|our experiments", sent, re.I):
                        distortions.append({"ref": n, "type": "secondary_cited_as_primary_evidence", "sentence": sent.strip()[:140]})
                    if re.search(r"no significant|failed to|negative result|did not", ref, re.I) and re.search(r"support|confirm|consistent with", sent, re.I):
                        distortions.append({"ref": n, "type": "negative_result_cited_as_support", "sentence": sent.strip()[:140]})
        return {"orphan_citations": orphans + ay_orphans, "uncited_bibliography": uncited, "author_year_mismatches": mismatches,
                "context_distortions": distortions, "citation_count": len(cited_num), "reference_count": len(self.refs)}


def analyze(b: InputBundle) -> dict[str, Any]:
    return CitationAuditor(b.all_text()).run()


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
