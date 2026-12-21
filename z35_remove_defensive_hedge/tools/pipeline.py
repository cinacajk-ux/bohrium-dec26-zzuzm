#!/usr/bin/env python3
"""Rule-engine pipeline for z35_remove_defensive_hedge (challenge-44dab433)."""
import argparse
import json
import pathlib
import re
from typing import Any

STRAWMAN_RE = re.compile(r"(?:所有情况|普遍适用|all contexts|every scenario|universally)", re.I)
CONFOUNDER_RE = re.compile(r"(?:未测量的|潜在干扰|unmeasured|unknown confounder|extraneous factor)", re.I)
EMPTY_CAVEAT_RE = re.compile(r"(?:继续存疑|极度谨慎|尚不明确|extreme caution|remain[s]? uncertain|must be interpreted with caution)", re.I)
DESIGN_BOUND_RE = re.compile(r"(?:非随机|观察性|单中心|样本量|non-randomized|observational|single-center|cross-sectional)", re.I)
NULL_RESULT_RE = re.compile(r"(?:阴性结果|无显著差异|未见显著|no significant difference|null finding|did not differ)", re.I)
NUM_RE = re.compile(r"(?<![A-Za-z0-9_])\d+(?:\.\d+)?%?")


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？.!?])\s*", text.strip())
    return [p.strip() for p in parts if p.strip()]


def _classify_sentence(sent: str, record_text: str, locked_spans: list[str]) -> dict[str, Any]:
    for sp in locked_spans:
        if sp and sp in sent:
            return {"sentence": sent, "label": "LOCKED_SPAN", "action": "keep_verbatim"}
    if DESIGN_BOUND_RE.search(sent):
        return {"sentence": sent, "label": "PROTECTED_DESIGN_BOUND", "action": "keep_intact"}
    if NULL_RESULT_RE.search(sent):
        return {"sentence": sent, "label": "PROTECTED_NULL_RESULT", "action": "keep_intact"}
    if STRAWMAN_RE.search(sent):
        return {"sentence": sent, "label": "REDUNDANT_STRAWMAN", "action": "prune_or_tighten"}
    if CONFOUNDER_RE.search(sent) and not any(w in record_text for w in ("confounder", "干扰")):
        return {"sentence": sent, "label": "UNFOUNDED_CONFOUNDER", "action": "remove_ungrounded"}
    if EMPTY_CAVEAT_RE.search(sent):
        return {"sentence": sent, "label": "EMPTY_CAVEAT_STACK", "action": "prune_empty_caveat"}
    return {"sentence": sent, "label": "NORMAL_PROSE", "action": "keep_or_polish"}


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "count": len(files)}


def run_plan(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    draft = case_obj.get("draft", "")
    record = case_obj.get("research_record", "")
    locked = case_obj.get("locked_spans", [])

    for p in sorted(input_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in {".txt", ".md"}:
            txt = p.read_text(encoding="utf-8", errors="replace")
            if "draft" in p.name.lower() and not draft:
                draft = txt
            elif "record" in p.name.lower() or "material" in p.name.lower():
                record += "\n" + txt

    sents = _split_sentences(draft)
    classified = [_classify_sentence(s, record, locked) for s in sents]
    src_nums = sorted(set(NUM_RE.findall(draft)))
    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "sentence_count": len(classified),
        "classifications": classified,
        "locked_spans": locked,
        "source_numbers": src_nums,
    }


def diff_audit(plan_p: pathlib.Path, revised_p: pathlib.Path) -> dict[str, Any]:
    plan = json.loads(plan_p.read_text(encoding="utf-8"))
    rev_txt = revised_p.read_text(encoding="utf-8", errors="replace")
    locked_violations = [sp for sp in plan.get("locked_spans", []) if sp and sp not in rev_txt]
    rev_nums = set(NUM_RE.findall(rev_txt))
    dropped_nums = [n for n in plan.get("source_numbers", []) if n not in rev_nums]
    return {
        "passed": len(locked_violations) == 0 and len(dropped_nums) == 0,
        "locked_violations": locked_violations,
        "dropped_numbers": dropped_nums,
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
    ap = argparse.ArgumentParser(description="z35 remove defensive hedge pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--input-dir", required=True)
        sp.add_argument("--out", required=True)
    sp_d = sub.add_parser("diff-audit")
    sp_d.add_argument("--plan", required=True)
    sp_d.add_argument("--revised", required=True)
    sp_d.add_argument("--out", required=True)
    sp_v = sub.add_parser("verify")
    sp_v.add_argument("--case-json", required=True)
    sp_v.add_argument("--result-json", required=True)
    sp_v.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "scan":
        out = scan_dir(pathlib.Path(args.input_dir))
    elif args.cmd == "run":
        out = run_plan(pathlib.Path(args.input_dir))
    elif args.cmd == "diff-audit":
        out = diff_audit(pathlib.Path(args.plan), pathlib.Path(args.revised))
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
