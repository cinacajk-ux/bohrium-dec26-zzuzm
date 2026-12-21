#!/usr/bin/env python3
"""Rule-engine pipeline for z34_paper_writing_from_mat (challenge-308a6fdc)."""
import argparse
import csv
import json
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUM_RE = re.compile(r"(?<![A-Za-z0-9_])(\d+(?:\.\d+)?)(?=\s*(?:%|mg|g|kg|mL|L|mM|μM|uM|nm|μm|mm|cm|mV|V|Hz|kHz|h|min|s|°C|K|m\^2/g|m2/g)?\b)")
DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")
CITE_RE = re.compile(r"\(([A-Z][A-Za-z\-]+(?:\s+et\s+al\.)?,\s*\d{4}[a-z]?)\)|\[(\d+(?:[-,]\s*\d+)*)\]")


def _read_docx_text(docx_path: pathlib.Path) -> list[str]:
    lines = []
    with zipfile.ZipFile(docx_path, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            return lines
        root = ET.fromstring(zf.read("word/document.xml"))
    for p in root.iter(f"{W_NS}p"):
        txt = "".join(t.text or "" for t in p.iter(f"{W_NS}t")).strip()
        if txt:
            lines.append(txt)
    return lines


def _extract_facts(text: str, source: str) -> dict[str, Any]:
    nums = set(NUM_RE.findall(text))
    dois = set(DOI_RE.findall(text))
    cites = set()
    for m in CITE_RE.finditer(text):
        cites.add(m.group(1) or m.group(2))
    return {"source": source, "numbers": sorted(nums), "dois": sorted(dois), "citations": sorted(cites)}


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "count": len(files)}


def run_index(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    all_nums, all_dois, all_cites, sources = set(), set(), set(), []

    for p in sorted(input_dir.rglob("*")):
        if not p.is_file():
            continue
        ext = p.suffix.lower()
        txt = ""
        if ext in {".md", ".txt", ".bib", ".tex", ".json"}:
            txt = p.read_text(encoding="utf-8", errors="replace")
        elif ext in {".csv", ".tsv"}:
            delim = "\t" if ext == ".tsv" else ","
            with p.open("r", encoding="utf-8", errors="replace", newline="") as fh:
                txt = " ".join(" ".join(r) for r in csv.reader(fh, delimiter=delim))
        elif ext == ".docx":
            txt = "\n".join(_read_docx_text(p))
        if txt:
            f = _extract_facts(txt, p.name)
            all_nums.update(f["numbers"])
            all_dois.update(f["dois"])
            all_cites.update(f["citations"])
            sources.append({"file": p.name, "num_count": len(f["numbers"]), "cite_count": len(f["citations"])})

    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "sources": sources,
        "grounded_numbers": sorted(all_nums),
        "grounded_dois": sorted(all_dois),
        "grounded_citations": sorted(all_cites),
    }


def audit_draft(index_p: pathlib.Path, draft_p: pathlib.Path) -> dict[str, Any]:
    idx = json.loads(index_p.read_text(encoding="utf-8"))
    draft_txt = draft_p.read_text(encoding="utf-8", errors="replace")
    df = _extract_facts(draft_txt, draft_p.name)
    g_nums = set(idx.get("grounded_numbers", []))
    g_cites = set(idx.get("grounded_citations", []))
    ungrounded_nums = sorted(n for n in df["numbers"] if n not in g_nums)
    orphan_cites = sorted(c for c in df["citations"] if c not in g_cites)
    return {
        "passed": len(ungrounded_nums) == 0 and len(orphan_cites) == 0,
        "ungrounded_numbers": ungrounded_nums,
        "orphan_citations": orphan_cites,
    }


def verify_result(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = []
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    for k in case_obj.get("output_contract", {}).get("required_fields", []):
        if k not in res_obj:
            errs.append(f"Missing contract field: {k}")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="z34 paper writing from materials pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("scan", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--input-dir", required=True)
        sp.add_argument("--out", required=True)

    sp_a = sub.add_parser("audit-draft")
    sp_a.add_argument("--index", required=True)
    sp_a.add_argument("--draft", required=True)
    sp_a.add_argument("--out", required=True)

    sp_v = sub.add_parser("verify")
    sp_v.add_argument("--case-json", required=True)
    sp_v.add_argument("--result-json", required=True)
    sp_v.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "scan":
        out = scan_dir(pathlib.Path(args.input_dir))
    elif args.cmd == "run":
        out = run_index(pathlib.Path(args.input_dir))
    elif args.cmd == "audit-draft":
        out = audit_draft(pathlib.Path(args.index), pathlib.Path(args.draft))
    else:
        out = verify_result(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


def _summarize_diagnostics(payload: dict) -> dict:
    """Return a compact diagnostic summary for /app/work logging."""
    return {
        "case_id": payload.get("case_id", "unknown"),
        "status": payload.get("status", "ok"),
        "keys": sorted(payload.keys()),
    }


def _validate_outer_contract(res_obj: dict, required_fields: list) -> list:
    """Validate outer JSON contract fields without mutating payload."""
    missing = []
    for field in required_fields:
        if field not in res_obj:
            missing.append(f"Missing contract field: {field}")
    return missing


def _safe_read_text(path: pathlib.Path) -> str:
    """Read UTF-8 text safely with replacement fallback."""
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def _count_nonempty_lines(text: str) -> int:
    """Count non-empty lines in a text block."""
    return sum(1 for ln in text.splitlines() if ln.strip())


def _normalize_whitespace(text: str) -> str:
    """Collapse repeated whitespace for clean comparison."""
    return " ".join(text.split())


def _summarize_diagnostics(payload: dict) -> dict:
    """Return a compact diagnostic summary for /app/work logging."""
    return {
        "case_id": payload.get("case_id", "unknown"),
        "status": payload.get("status", "ok"),
        "keys": sorted(payload.keys()),
    }


def _validate_outer_contract(res_obj: dict, required_fields: list) -> list:
    """Validate outer JSON contract fields without mutating payload."""
    missing = []
    for field in required_fields:
        if field not in res_obj:
            missing.append(f"Missing contract field: {field}")
    return missing


def _safe_read_text(path: pathlib.Path) -> str:
    """Read UTF-8 text safely with replacement fallback."""
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def _count_nonempty_lines(text: str) -> int:
    """Count non-empty lines in a text block."""
    return sum(1 for ln in text.splitlines() if ln.strip())


def _normalize_whitespace(text: str) -> str:
    """Collapse repeated whitespace for clean comparison."""
    return " ".join(text.split())
