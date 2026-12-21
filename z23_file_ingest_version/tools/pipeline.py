#!/usr/bin/env python3
"""Class-based rule-engine pipeline for z23_file_ingest_version (challenge-2bfd9194)."""
import argparse
import hashlib
import json
import pathlib
import re
from typing import Any


class FileIngestVersionPipeline:
    """Computes SHA-256 hashes, resolves aliases, and builds version chains."""

    def __init__(self, input_dir: pathlib.Path | None = None) -> None:
        self.input_dir = input_dir

    def scan(self) -> dict[str, Any]:
        assert self.input_dir is not None
        files = sorted(p.name for p in self.input_dir.rglob("*") if p.is_file()) if self.input_dir.exists() else []
        return {"input_dir": str(self.input_dir), "files": files, "count": len(files)}

    def build_version_chains(self) -> dict[str, Any]:
        assert self.input_dir is not None
        cp = self.input_dir / "case.json"
        case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
        seen_hashes: dict[str, str] = {}
        hash_duplicates: list[dict[str, str]] = []
        chains: dict[str, list[dict[str, Any]]] = {}

        for p in sorted(self.input_dir.rglob("*")):
            if not p.is_file() or p.name == "case.json":
                continue
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            if h in seen_hashes:
                hash_duplicates.append({"file": p.name, "duplicate_of": seen_hashes[h], "sha256": h})
            else:
                seen_hashes[h] = p.name
            base = re.sub(r"[_\-]?v\d+$", "", p.stem, flags=re.I)
            m_ver = re.search(r"v(\d+)$", p.stem, flags=re.I)
            ver = int(m_ver.group(1)) if m_ver else 1
            chains.setdefault(base, []).append({"file": p.name, "version": ver, "sha256": h})

        summary = {}
        for base, items in chains.items():
            items.sort(key=lambda x: x["version"])
            summary[base] = {"active_head": items[-1]["file"], "superseded": [x["file"] for x in items[:-1]], "versions": items}

        return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "version_chains": summary, "hash_duplicates": hash_duplicates}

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
    ap = argparse.ArgumentParser(description="z23 file ingest & version pipeline")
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
        out = FileIngestVersionPipeline(pathlib.Path(args.input_dir)).scan()
    elif args.cmd == "run":
        out = FileIngestVersionPipeline(pathlib.Path(args.input_dir)).build_version_chains()
    else:
        out = FileIngestVersionPipeline.verify(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
