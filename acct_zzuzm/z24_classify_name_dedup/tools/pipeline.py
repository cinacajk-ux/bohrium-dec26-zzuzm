#!/usr/bin/env python3
"""Scientific File Classification, Naming & Dedup engine for challenge-666fefb0"""
import argparse
import csv
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

CHALLENGE_ID = "challenge-666fefb0"
PACKAGE = "z24_classify_name_dedup"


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


import hashlib

CAT_EXT = {
    ".pdf": "paper", ".tex": "manuscript", ".docx": "manuscript", ".doc": "manuscript",
    ".csv": "dataset", ".tsv": "dataset", ".xlsx": "dataset", ".parquet": "dataset",
    ".py": "code", ".r": "code", ".m": "code", ".sh": "code",
    ".png": "figure", ".jpg": "figure", ".svg": "figure", ".eps": "figure",
    ".pptx": "slide", ".ppt": "slide", ".md": "note", ".txt": "note",
    ".bib": "bibliography", ".ris": "bibliography", ".json": "config_or_data", ".yaml": "config_or_data",
}


class FileOrganizerEngine:
    """Classifies files into 9 categories, resolves naming collisions, and separates exact vs near duplicates."""

    def __init__(self, root: Path) -> None:
        self.root = root

    @staticmethod
    def _slug(stem: str) -> str:
        s = re.sub(r"[^a-z0-9]+", "_", stem.lower()).strip("_")
        return s[:40] or "item"

    def run(self) -> dict[str, Any]:
        files = sorted(p for p in self.root.rglob("*") if p.is_file() and p.name not in ("case.json", "input.json")) if self.root.is_dir() else []
        by_hash: dict[str, list[dict[str, Any]]] = {}
        seen_names: dict[str, int] = {}
        workorder, collisions, text_tokens = [], [], []

        for fp in files:
            raw = fp.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            cat = CAT_EXT.get(fp.suffix.lower(), "config_or_data")
            base = f"{cat}_{self._slug(fp.stem)}{fp.suffix.lower()}"
            cnt = seen_names.get(base, 0) + 1
            seen_names[base] = cnt
            canon = base if cnt == 1 else f"{cat}_{self._slug(fp.stem)}_dup{cnt}{fp.suffix.lower()}"
            if cnt > 1:
                collisions.append({"original": fp.name, "resolved": canon})
            rec = {"rel_path": fp.relative_to(self.root).as_posix(), "category": cat, "canonical_name": canon, "sha256": sha, "bytes": len(raw)}
            workorder.append(rec)
            by_hash.setdefault(sha, []).append(rec)
            if fp.suffix.lower() in (".md", ".txt", ".csv", ".json"):
                toks = set(re.findall(r"[a-z0-9]{3,}", raw.decode("utf-8", errors="replace").lower()))
                text_tokens.append((rec["rel_path"], sha, toks))

        exact_dups = [{"sha256": h, "files": [x["rel_path"] for x in grp]} for h, grp in by_hash.items() if len(grp) > 1]
        near_dups = []
        for i in range(len(text_tokens)):
            for j in range(i + 1, len(text_tokens)):
                p1, h1, t1 = text_tokens[i]
                p2, h2, t2 = text_tokens[j]
                if h1 != h2 and t1 and t2:
                    jac = len(t1 & t2) / len(t1 | t2)
                    if jac >= 0.60:
                        near_dups.append({"file_a": p1, "file_b": p2, "jaccard": round(jac, 3), "action": "manual_review_never_autodelete"})

        return {
            "workorder": workorder,
            "exact_duplicates": exact_dups,
            "near_duplicate_candidates": near_dups,
            "naming_collisions_resolved": collisions,
            "counts": {"total_files": len(workorder), "exact_dup_groups": len(exact_dups), "near_dup_pairs": len(near_dups)},
        }


def analyze(b: InputBundle) -> dict[str, Any]:
    return FileOrganizerEngine(b.dir).run()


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
