#!/usr/bin/env python3
"""Rule-engine pipeline for z36_discussion_hedge_prevent (challenge-b54a152b)."""
import argparse
import json
import pathlib
import re
from typing import Any

DEFECT_PAT = re.compile(r"(?:存在[^。.]*缺陷|major defect|serious flaw|limitation of this study is)", re.I)
TABLE_PAT = re.compile(r"^\s*\|.+\|\s*$", re.M)
META_HDR_PAT = re.compile(r"(?:来源核对|自评表|Source Mapping|Self-Evaluation)", re.I)


def _count_tokens(text: str) -> int:
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    eng = len(re.findall(r"[A-Za-z0-9_'-]+", text))
    return cjk + eng


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "count": len(files)}


def run_blueprint(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "input.json"
    if not case_p.is_file():
        case_p = input_dir / "case.json"
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    outline = case_obj.get("outline", [])
    triage = {"CONFIRMED_FACT": [], "VERIFIED_LIMITATION": [], "UNVERIFIED_QUERY": [], "FUTURE_DIRECTION": []}
    for item in outline:
        st = str(item.get("source_status", "")).lower()
        txt = str(item.get("text", ""))
        if "unverified" in st or "待核" in st or "question" in st:
            triage["UNVERIFIED_QUERY"].append(txt)
        elif "limit" in st or "限制" in st:
            triage["VERIFIED_LIMITATION"].append(txt)
        elif "future" in st or "建议" in st:
            triage["FUTURE_DIRECTION"].append(txt)
        else:
            triage["CONFIRMED_FACT"].append(txt)
    budget = case_obj.get("word_budget", {"min": 0, "max": 10000})
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "triage": triage, "word_budget": budget}


def check_draft(bp_p: pathlib.Path, draft_p: pathlib.Path) -> dict[str, Any]:
    bp = json.loads(bp_p.read_text(encoding="utf-8"))
    txt = draft_p.read_text(encoding="utf-8", errors="replace")
    wc = _count_tokens(txt)
    b_min = bp.get("word_budget", {}).get("min", 0)
    b_max = bp.get("word_budget", {}).get("max", 10000)
    within = b_min <= wc <= b_max
    leaked_tables = TABLE_PAT.findall(txt)
    leaked_hdrs = META_HDR_PAT.findall(txt)
    unconfirmed_as_defect = []
    if bp.get("triage", {}).get("UNVERIFIED_QUERY") and DEFECT_PAT.search(txt):
        unconfirmed_as_defect.append("Draft converts unverified query into stated defect.")
    passed = within and not leaked_tables and not leaked_hdrs and not unconfirmed_as_defect
    return {
        "passed": passed,
        "word_count": wc,
        "within_budget": within,
        "leaked_tables": leaked_tables,
        "leaked_headers": leaked_hdrs,
        "unconfirmed_as_defect": unconfirmed_as_defect,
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


FORBIDDEN_HEDGES = ("可能受未知混杂因素影响", "存在诸多局限", "may be confounded by unknown factors")

def main() -> int:
    ap = argparse.ArgumentParser(description="z36 discussion hedge prevent pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--input-dir", required=True)
        sp.add_argument("--out", required=True)
    sp_c = sub.add_parser("check-draft")
    sp_c.add_argument("--blueprint", required=True)
    sp_c.add_argument("--draft", required=True)
    sp_c.add_argument("--out", required=True)
    sp_v = sub.add_parser("verify")
    sp_v.add_argument("--case-json", required=True)
    sp_v.add_argument("--result-json", required=True)
    sp_v.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "scan":
        out = scan_dir(pathlib.Path(args.input_dir))
    elif args.cmd == "run":
        out = run_blueprint(pathlib.Path(args.input_dir))
    elif args.cmd == "check-draft":
        out = check_draft(pathlib.Path(args.blueprint), pathlib.Path(args.draft))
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
