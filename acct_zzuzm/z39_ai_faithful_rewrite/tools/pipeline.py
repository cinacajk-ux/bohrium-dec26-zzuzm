#!/usr/bin/env python3
"""Rule-engine pipeline for z39_ai_faithful_rewrite (ai-e194e609)."""
import argparse
import json
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
EID_RE = re.compile(r"\b(E0[1-9])\b")
NUM_RE = re.compile(r"(?<![A-Za-z0-9_])\d+(?:\.\d+)?%?")
CITE_RE = re.compile(r"\(([A-Z][A-Za-z\-]+(?:\s+et\s+al\.)?,\s*\d{4}[a-z]?)\)|\[(\d+)\]")
PLANNED_RE = re.compile(r"(?:拟验证|拟开展|计划|待验证|proposed|planned|will be tested)", re.I)
DONE_RE = re.compile(r"(?:已验证|已完成|证实了|demonstrated|confirmed|completed)", re.I)


def extract_targets(docx_p: pathlib.Path) -> list[dict[str, Any]]:
    targets = []
    with zipfile.ZipFile(docx_p, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            return targets
        root = ET.fromstring(zf.read("word/document.xml"))
    for p in root.iter(f"{W_NS}p"):
        txt = "".join(t.text or "" for t in p.iter(f"{W_NS}t")).strip()
        m = EID_RE.search(txt)
        if m:
            cites = [c.group(1) or c.group(2) for c in CITE_RE.finditer(txt)]
            targets.append({
                "target_id": m.group(1),
                "text": txt,
                "locked_numbers": sorted(set(NUM_RE.findall(txt))),
                "locked_citations": sorted(set(cites)),
                "is_planned": bool(PLANNED_RE.search(txt)),
            })
    return targets


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "count": len(files)}


def run_ledger(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    targets = []
    for dp in sorted(input_dir.rglob("*.docx")):
        targets.extend(extract_targets(dp))
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "targets": targets}


def audit_rewrite(ledger_p: pathlib.Path, rew_p: pathlib.Path) -> dict[str, Any]:
    led = json.loads(ledger_p.read_text(encoding="utf-8"))
    rew = json.loads(rew_p.read_text(encoding="utf-8"))
    by_id = {t["target_id"]: t for t in led.get("targets", [])}
    rew_map = {r["target_id"]: r.get("rewritten_text", "") for r in rew.get("rewrites", [])}
    dropped_nums, dropped_cites, inflations = [], [], []
    for tid, orig in by_id.items():
        rt = rew_map.get(tid, "")
        r_nums = set(NUM_RE.findall(rt))
        for n in orig["locked_numbers"]:
            if n not in r_nums:
                dropped_nums.append({"target_id": tid, "number": n})
        for c in orig["locked_citations"]:
            if c not in rt:
                dropped_cites.append({"target_id": tid, "citation": c})
        if orig["is_planned"] and DONE_RE.search(rt) and not PLANNED_RE.search(rt):
            inflations.append({"target_id": tid, "reason": "Planned status inflated to completed"})
    passed = not dropped_nums and not dropped_cites and not inflations
    return {"passed": passed, "dropped_numbers": dropped_nums, "dropped_citations": dropped_cites, "status_inflations": inflations}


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
    ap = argparse.ArgumentParser(description="z39 faithful rewrite pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--input-dir", required=True)
        sp.add_argument("--out", required=True)
    sp_a = sub.add_parser("audit-rewrite")
    sp_a.add_argument("--ledger", required=True)
    sp_a.add_argument("--rewrites", required=True)
    sp_a.add_argument("--out", required=True)
    sp_v = sub.add_parser("verify")
    sp_v.add_argument("--case-json", required=True)
    sp_v.add_argument("--result-json", required=True)
    sp_v.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "scan":
        out = scan_dir(pathlib.Path(args.input_dir))
    elif args.cmd == "run":
        out = run_ledger(pathlib.Path(args.input_dir))
    elif args.cmd == "audit-rewrite":
        out = audit_rewrite(pathlib.Path(args.ledger), pathlib.Path(args.rewrites))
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
