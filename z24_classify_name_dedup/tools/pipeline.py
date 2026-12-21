#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z24_classify_name_dedup (challenge-666fefb0)."""
import argparse
import json
import pathlib
import re
from typing import Any


class ClassifyDedupPipeline:
    """Generates canonical filenames and deduplicates normalized aliases."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def classify_and_dedup(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        seen: dict[str, str] = {}
        kept, dups = [], []
        for doc in case_obj.get("documents", []):
            yr = str(doc.get("year", "0000"))
            auth = re.sub(r"[^A-Za-z0-9]+", "", str(doc.get("author", "Anon")))
            slug = re.sub(r"[^A-Za-z0-9]+", "_", str(doc.get("title", "doc"))).strip("_")[:24]
            canon = f"{yr}_{auth}_{slug}.pdf"
            norm_k = re.sub(r"[^a-z0-9]+", "", str(doc.get("title", "")).lower())
            if norm_k in seen:
                dups.append({"id": doc.get("id"), "duplicate_of": seen[norm_k]})
            else:
                seen[norm_k] = doc.get("id", canon)
                kept.append({"id": doc.get("id"), "canonical_name": canon, "category": doc.get("category", "general")})
        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "kept": kept, "duplicates": dups}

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
    ap = argparse.ArgumentParser(description="z24 classify & dedup pipeline")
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
        out = ClassifyDedupPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = ClassifyDedupPipeline(pathlib.Path(args.input_dir)).classify_and_dedup()
    else:
        out = ClassifyDedupPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
