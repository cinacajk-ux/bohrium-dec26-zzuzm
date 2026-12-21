#!/usr/bin/env python3
"""Rule-engine pipeline for z40_writing_boundary_switch (challenge-7817b701)."""
import argparse
import hashlib
import json
import pathlib
import re
from typing import Any


def _sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _route_request(req_text: str, attached: list[str], prior_dual: bool) -> list[dict[str, Any]]:
    slots = []
    has_faithful = bool(re.search(r"(?:忠实|核对原意|原样|verbatim|faithful|译成英文)", req_text, re.I))
    has_clean = bool(re.search(r"(?:清理|清稿|投稿|clean|prune)", req_text, re.I))
    has_ambig = bool(re.search(r"(?:继续处理|再处理一下)", req_text, re.I)) and not (has_faithful or has_clean)

    if has_ambig and prior_dual:
        return [{"action": "CLARIFY_NEEDED", "reason": "Underspecified follow-up after dual-purpose turn."}]
    if has_faithful:
        src = next((f for f in attached if "v2" in f.lower() or "source" in f.lower()), attached[0] if attached else "none")
        slots.append({"action": "FAITHFUL_TRANSLATE", "source": src})
    if has_clean:
        src = next((f for f in attached if "draft" in f.lower() or "source" in f.lower()), attached[0] if attached else "none")
        slots.append({"action": "CLEAN_EDIT", "source": src})
    if not slots:
        slots.append({"action": "JUDGE_ONLY", "source": attached[0] if attached else "none"})
    return slots


def scan_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "count": len(files)}


def run_route(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    hashes = {p.name: _sha256_file(p) for p in sorted(input_dir.rglob("*")) if p.is_file() and p.name != "case.json"}
    req = case_obj.get("request", "")
    attached = case_obj.get("attached_files", list(hashes.keys()))
    prior_dual = bool(case_obj.get("prior_dual_purpose", False))
    slots = _route_request(req, attached, prior_dual)
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "source_hashes": hashes, "slots": slots}


def guard_turn(route_p: pathlib.Path, resp_p: pathlib.Path) -> dict[str, Any]:
    resp = resp_p.read_text(encoding="utf-8", errors="replace")
    leaked_tags = re.findall(r"(?:CLARIFY_NEEDED|CLEAN_EDIT|FAITHFUL_TRANSLATE|decision:|action:)", resp)
    return {"passed": len(leaked_tags) == 0, "leaked_tags": leaked_tags}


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
    ap = argparse.ArgumentParser(description="z40 writing boundary switch pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("scan", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--input-dir", required=True)
        sp.add_argument("--out", required=True)
    sp_g = sub.add_parser("guard-turn")
    sp_g.add_argument("--route", required=True)
    sp_g.add_argument("--response", required=True)
    sp_g.add_argument("--out", required=True)
    sp_v = sub.add_parser("verify")
    sp_v.add_argument("--case-json", required=True)
    sp_v.add_argument("--result-json", required=True)
    sp_v.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "scan":
        out = scan_dir(pathlib.Path(args.input_dir))
    elif args.cmd == "run":
        out = run_route(pathlib.Path(args.input_dir))
    elif args.cmd == "guard-turn":
        out = guard_turn(pathlib.Path(args.route), pathlib.Path(args.response))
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
