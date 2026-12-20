#!/usr/bin/env python3
"""zzu-zm Rule-Engine Pipeline for z37_bilingual_terminology (challenge-4ca18f1d).

Domain: materials characterization and electrochemistry (36-term seed library, sources M001-M010).

Sub-commands
  scan    inventory the input directory (cases, libraries, source-cards)
  run     C01 audit | C02 offline build | C03 maintenance (auto-detected, or --case c01|c02|c03)
  verify  contract check of result.json
The pipeline is offline by design: it never claims to have searched the network.
"""
import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any

RES = Path(__file__).resolve().parent.parent / "resources"
TERM_LINE = re.compile(r"^\s*[-*]\s*(?P<en>[^|]+?)\s*\|\s*(?P<zh>[^|]+?)\s*\|\s*\"?(?P<quote>[^|\"]*)\"?\s*\|\s*(?P<loc>.+?)\s*$")


def load_json(p: Path, default: Any = None) -> Any:
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else default
    except json.JSONDecodeError:
        return default


def norm(s: str) -> str:
    return re.sub(r"[\s\-_]+", " ", (s or "").strip().lower())


def find(in_dir: Path, name: str) -> Path | None:
    for cand in (in_dir / name, in_dir / "cases" / "C01" / name, in_dir / "cases" / "C02" / name, in_dir / "cases" / "C03" / name, RES / name):
        if cand.is_file():
            return cand
    return None


def parse_source_cards(card_dirs: list[Path]) -> list[dict[str, Any]]:
    """Read source-cards/*.md; every bullet `- EN | ZH | "quote" | locator` is a bilingual candidate."""
    cands: list[dict[str, Any]] = []
    for d in card_dirs:
        if not d.is_dir():
            continue
        for md in sorted(d.glob("*.md")):
            sid = md.stem
            for line in md.read_text(encoding="utf-8").splitlines():
                m = TERM_LINE.match(line)
                if m and m.group("en").lower() not in ("english", "en"):
                    cands.append({"en": m.group("en").strip(), "zh": m.group("zh").strip(), "quote": m.group("quote").strip(),
                                  "locator": m.group("loc").strip(), "source_id": sid})
    return cands


def audit_library(library: list[dict[str, Any]], evidence: list[dict[str, Any]], source_ids: set[str]) -> dict[str, Any]:
    """C01: duplicate merge, unlinked evidence -> pending."""
    ev_by = {}
    for e in evidence or []:
        ev_by.setdefault(str(e.get("term_id")), []).append(e)
    kept: list[dict[str, Any]] = []
    pending: list[dict[str, Any]] = []
    issues: list[dict[str, Any]] = []
    changes: list[dict[str, Any]] = []
    by_en: dict[str, str] = {}
    by_zh: dict[str, str] = {}
    for i, item in enumerate(library, 1):
        tid = str(item.get("id") or f"T{i:03d}")
        en, zh = str(item.get("en", "")).strip(), str(item.get("zh", "")).strip()
        sid = str(item.get("source_id", "")).strip()
        linked = bool(ev_by.get(tid)) and (not source_ids or sid in source_ids or any(str(e.get("source_id")) in source_ids for e in ev_by[tid]))
        rec = dict(item, id=tid, en=en, zh=zh)
        dup_of = by_en.get(norm(en)) or by_zh.get(norm(zh))
        if dup_of:
            issues.append({"term_id": tid, "issue": "duplicate_form", "merged_into": dup_of})
            changes.append({"request_id": f"C01-DUP-{tid}", "action": "merge", "term_id": tid, "merged_into": dup_of,
                            "before": rec, "after": {"status": "merged"}, "rationale": "same normalized EN or ZH form as an earlier entry"})
            continue
        if not (en and zh) or not linked:
            rec["status"] = "pending_verification"
            rec["reason"] = "missing bilingual pair" if not (en and zh) else "no verifiable source evidence (old note without academic source)"
            pending.append(rec)
            issues.append({"term_id": tid, "issue": "unlinked_or_incomplete", "detail": rec["reason"]})
            continue
        rec["status"] = "confirmed_in_source"
        kept.append(rec)
        by_en[norm(en)] = tid
        by_zh[norm(zh)] = tid
    return {"library": kept, "pending": pending, "issues": issues, "changes": changes}


def build_from_cards(brief: dict[str, Any], cands: list[dict[str, Any]], source_ids: set[str]) -> dict[str, Any]:
    """C02: offline build; topics from brief are matched against source-card candidates."""
    topics = brief.get("topics") or brief.get("concepts") or []
    wanted = [str(t.get("en", t) if isinstance(t, dict) else t) for t in topics]
    lib, ev, pending = [], [], []
    used = set()
    for t in wanted:
        hit = next((c for c in cands if norm(c["en"]) == norm(t) or norm(t) in norm(c["en"])), None)
        if hit:
            tid = f"N{len(lib) + 1:03d}"
            lib.append({"id": tid, "en": hit["en"], "zh": hit["zh"], "source_id": hit["source_id"], "status": "confirmed_in_source",
                        "usage_boundary": brief.get("scope", "as defined in the cited source card")})
            ev.append({"term_id": tid, "source_id": hit["source_id"], "quote": hit["quote"], "locator": hit["locator"]})
            used.add(hit["source_id"])
        else:
            pending.append({"id": f"P{len(pending) + 1:03d}", "en": t, "zh": "", "status": "pending_verification",
                            "reason": "no matching evidence in the provided source cards", "required_evidence": "verbatim quote + locator"})
    return {"library": lib, "evidence": ev, "pending": pending}


def apply_change_requests(library: list[dict[str, Any]], requests: list[dict[str, Any]], cands: list[dict[str, Any]]) -> dict[str, Any]:
    """C03: stable IDs, merges, updates, additions and missing-fulltext deferrals; nothing is silently deleted."""
    snapshot = json.loads(json.dumps(library))
    by_id = {str(e["id"]): e for e in library}
    changes, pending = [], []
    for k, r in enumerate(requests, 1):
        rid = str(r.get("request_id") or r.get("id") or f"CR{k:02d}")
        act = str(r.get("action", "update")).lower()
        tid = str(r.get("term_id", ""))
        why = r.get("rationale") or r.get("reason") or ""
        if r.get("missing_fulltext") or act == "defer":
            pending.append({"id": tid or rid, "en": r.get("en", by_id.get(tid, {}).get("en", "")), "zh": r.get("zh", by_id.get(tid, {}).get("zh", "")),
                            "status": "pending_verification", "reason": "full text not available offline; cannot confirm"})
            changes.append({"request_id": rid, "action": "defer_to_pending", "term_id": tid or rid, "before": by_id.get(tid), "after": None, "rationale": why or "missing full text"})
        elif act == "merge" and tid in by_id and str(r.get("merged_into")) in by_id:
            before = dict(by_id[tid])
            by_id[tid]["status"] = "merged"
            by_id[tid]["merged_into"] = str(r["merged_into"])
            changes.append({"request_id": rid, "action": "merge", "term_id": tid, "merged_into": str(r["merged_into"]), "before": before, "after": dict(by_id[tid]), "rationale": why})
        elif act in ("add", "new"):
            hit = next((c for c in cands if norm(c["en"]) == norm(r.get("en", ""))), None)
            if hit:
                nid = f"T{len(by_id) + 1:03d}"
                new = {"id": nid, "en": hit["en"], "zh": hit["zh"], "source_id": hit["source_id"], "status": "confirmed_in_source"}
                by_id[nid] = new
                library.append(new)
                changes.append({"request_id": rid, "action": "add", "term_id": nid, "before": None, "after": new, "rationale": why or "supported by source card"})
            else:
                pending.append({"id": rid, "en": r.get("en", ""), "zh": r.get("zh", ""), "status": "pending_verification", "reason": "no source-card evidence for the proposed term"})
                changes.append({"request_id": rid, "action": "defer_to_pending", "term_id": rid, "before": None, "after": None, "rationale": "proposed term lacks evidence"})
        elif tid in by_id:
            before = dict(by_id[tid])
            for f in ("en", "zh", "definition", "usage_boundary"):
                if r.get(f):
                    by_id[tid][f] = str(r[f]).strip()
            changes.append({"request_id": rid, "action": act, "term_id": tid, "before": before, "after": dict(by_id[tid]), "rationale": why})
    return {"snapshot": snapshot, "library": list(by_id.values()), "pending": pending, "changes": changes, "stable_ids": all(str(s["id"]) in by_id for s in snapshot)}


def write_outputs(out_dir: Path, data: dict[str, Any]) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name, key in (("library.json", "library"), ("pending-verification.json", "pending"), ("changes.json", "changes"), ("evidence.json", "evidence"), ("audit_issues.json", "issues")):
        if key in data:
            (out_dir / name).write_text(json.dumps(data[key], ensure_ascii=False, indent=2), encoding="utf-8")
            written.append(name)
    with (out_dir / "termbase.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "en", "zh", "source_id", "status"])
        w.writeheader()
        for e in data.get("library", []):
            w.writerow({k: e.get(k, "") for k in ("id", "en", "zh", "source_id", "status")})
    written.append("termbase.csv")
    return written


def cmd_run(in_dir: Path, out: Path, force: str | None) -> dict[str, Any]:
    case_p = find(in_dir, "case.json")
    case = load_json(case_p, {}) if case_p else {}
    lib_p, ev_p, src_p = find(in_dir, "existing-library.json"), find(in_dir, "existing-evidence.json"), find(in_dir, "sources.json")
    library = load_json(lib_p, []) if lib_p else []
    evidence = load_json(ev_p, []) if ev_p else []
    sources = load_json(src_p, []) if src_p else []
    sids = {str(s.get("source_id") or s.get("id")) for s in sources if isinstance(s, dict)}
    cards = parse_source_cards([in_dir / "source-cards", in_dir / "cases" / "C02" / "source-cards", in_dir / "cases" / "C03" / "source-cards", RES / "source-cards"])
    brief_p, req_p = find(in_dir, "brief.json"), find(in_dir, "change-requests.json")
    mode = force or ("c03" if req_p else "c02" if brief_p else "c01")
    result: dict[str, Any] = {"case_id": case.get("case_id", "z37-case"), "challenge_id": "challenge-4ca18f1d", "status": "completed",
                              "case_mode": mode, "offline_only": True, "domain": "materials characterization and electrochemistry"}
    if mode == "c02":
        data = build_from_cards(load_json(brief_p, {}), cards, sids)
        result["scope_note"] = "built offline from provided brief and source-cards; no network search was performed"
    elif mode == "c03":
        data = apply_change_requests(library, load_json(req_p, []), cards)
        result["stable_ids"] = data["stable_ids"]
    else:
        data = audit_library(library, evidence, sids)
    result.update({"entries_count": len(data.get("library", [])), "pending_verification_count": len(data.get("pending", [])), "changes_count": len(data.get("changes", []))})
    result["files"] = write_outputs(out.parent, data)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def cmd_verify(case_json: Path, result_json: Path) -> dict[str, Any]:
    if not result_json.is_file():
        return {"passed": False, "errors": [f"missing {result_json}"]}
    res = json.loads(result_json.read_text(encoding="utf-8"))
    errs = []
    if case_json.is_file():
        c = json.loads(case_json.read_text(encoding="utf-8"))
        errs += [f"missing required field: {k}" for k in (c.get("output_contract") or {}).get("required_fields", []) if k not in res]
        if c.get("case_id") and res.get("case_id") != c["case_id"]:
            errs.append("case_id mismatch")
    if res.get("case_mode") == "c02" and not res.get("offline_only"):
        errs.append("C02 must declare offline_only")
    return {"passed": not errs, "errors": errs}


def main() -> int:
    ap = argparse.ArgumentParser(description="zzu-zm pipeline for z37 bilingual terminology (C01/C02/C03)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("scan"); s1.add_argument("--input-dir", default="/input"); s1.add_argument("--out", default="/app/work/scan.json")
    s2 = sub.add_parser("run"); s2.add_argument("--input-dir", default="/input"); s2.add_argument("--case", default=None, choices=["c01", "c02", "c03"]); s2.add_argument("--out", default="/app/output/result.json")
    s3 = sub.add_parser("verify"); s3.add_argument("--case-json", default="/input/case.json"); s3.add_argument("--result-json", default="/app/output/result.json"); s3.add_argument("--out", default="/app/work/verify.json")
    a = ap.parse_args()
    outp = Path(a.out)
    if a.cmd == "scan":
        d = Path(a.input_dir)
        res = {"challenge_id": "challenge-4ca18f1d", "files": sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file())[:120] if d.is_dir() else []}
    elif a.cmd == "run":
        res = cmd_run(Path(a.input_dir), outp, a.case)
    else:
        res = cmd_verify(Path(a.case_json), Path(a.result_json))
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "cmd": a.cmd}))
    return 0 if (a.cmd != "verify" or res.get("passed")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
