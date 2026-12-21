#!/usr/bin/env python3
"""Rule-engine pipeline for z38_ai_context_judge (ai-53cb5f80)."""
import argparse
import json
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
CID_RE = re.compile(r"\b([A-Z]\d+-\d+)\b")
VALID_VERDICTS = {"应修改", "应保留"}


def _is_yellow_run(r_elem: ET.Element) -> bool:
    rpr = r_elem.find(f"{W_NS}rPr")
    if rpr is None:
        return False
    hl = rpr.find(f"{W_NS}highlight")
    if hl is not None and str(hl.attrib.get(f"{W_NS}val", "")).lower() == "yellow":
        return True
    shd = rpr.find(f"{W_NS}shd")
    if shd is not None and str(shd.attrib.get(f"{W_NS}fill", "")).upper() in {"FFFF00", "YELLOW"}:
        return True
    return False


def extract_docx_candidates(docx_p: pathlib.Path) -> list[dict[str, Any]]:
    cands = []
    with zipfile.ZipFile(docx_p, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            return cands
        root = ET.fromstring(zf.read("word/document.xml"))
    for idx, p in enumerate(root.iter(f"{W_NS}p"), start=1):
        full_txt = "".join(t.text or "" for t in p.iter(f"{W_NS}t")).strip()
        if not full_txt:
            continue
        hl_parts = []
        for r in p.findall(f"{W_NS}r"):
            if _is_yellow_run(r):
                rt = "".join(t.text or "" for t in r.iter(f"{W_NS}t")).strip()
                if rt:
                    hl_parts.append(rt)
        ids = CID_RE.findall(full_txt)
        if hl_parts or ids:
            cid = ids[0] if ids else f"AUTO-{idx}"
            cands.append({
                "candidate_id": cid,
                "paragraph_index": idx,
                "highlighted_span": " ".join(hl_parts) if hl_parts else full_txt,
                "paragraph_text": full_txt,
            })
    return cands


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "count": len(files)}


def run_extract(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    cands = []
    for p in sorted(input_dir.rglob("*.docx")):
        cands.extend(extract_docx_candidates(p))
    if not cands and case_obj.get("candidates"):
        cands = case_obj["candidates"]
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "candidate_count": len(cands), "candidates": cands}


def validate_judgments(cand_p: pathlib.Path, judg_p: pathlib.Path) -> dict[str, Any]:
    c_obj = json.loads(cand_p.read_text(encoding="utf-8"))
    j_obj = json.loads(judg_p.read_text(encoding="utf-8"))
    expected_ids = [c["candidate_id"] for c in c_obj.get("candidates", [])]
    items = j_obj.get("judgments", j_obj.get("result", []))
    if isinstance(items, dict):
        items = items.get("judgments", [])
    got_ids = [it.get("candidate_id") for it in items]
    errs = []
    if set(expected_ids) != set(got_ids) or len(expected_ids) != len(got_ids):
        errs.append(f"Candidate ID mismatch: expected={expected_ids}, got={got_ids}")
    for it in items:
        v = it.get("verdict")
        if v not in VALID_VERDICTS:
            errs.append(f"Non-binary verdict for {it.get('candidate_id')}: {v}")
        if not it.get("traceable_evidence"):
            errs.append(f"Missing traceable_evidence for {it.get('candidate_id')}")
    if j_obj.get("rewritten_manuscript"):
        errs.append("Forbidden rewritten_manuscript present")
    return {"passed": len(errs) == 0, "errors": errs, "checked_count": len(items)}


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
    ap = argparse.ArgumentParser(description="z38 AI context judgment pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--input-dir", required=True)
        sp.add_argument("--out", required=True)
    sp_vj = sub.add_parser("validate-judgments")
    sp_vj.add_argument("--candidates", required=True)
    sp_vj.add_argument("--judgments", required=True)
    sp_vj.add_argument("--out", required=True)
    sp_v = sub.add_parser("verify")
    sp_v.add_argument("--case-json", required=True)
    sp_v.add_argument("--result-json", required=True)
    sp_v.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "scan":
        out = scan_dir(pathlib.Path(args.input_dir))
    elif args.cmd == "run":
        out = run_extract(pathlib.Path(args.input_dir))
    elif args.cmd == "validate-judgments":
        out = validate_judgments(pathlib.Path(args.candidates), pathlib.Path(args.judgments))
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
