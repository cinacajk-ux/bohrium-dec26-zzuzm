#!/usr/bin/env python3
"""zzu-zm Rule-Engine Pipeline for z44_fig_text_bilingual_fix (challenge-f2630d48).

Sub-commands:
  scan    inventory /input
  run     audit replacement rows (display width, wrapping, symbols, language lock) and
          compile the text-edit prompt into /app/work
  verify  validate result.json against output_contract
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

WRAP_RATIO = 1.45
WRAP_LEN = 28
# Display-width thresholds:
#   CJK glyph = 2.0 cells, Latin/digit = 1.0 cell.
#   expansion_ratio > 1.45 or len > 28 -> wrap_recommended = True.
SYMBOL_PATTERN = re.compile(r"[μµ°±×÷≤≥≈≠∆αβγδλσπΩ→←↑↓‰²³⁺⁻₀₁₂₃₄₅₆₇₈₉]|\^\{?[-+0-9]+\}?|_\{?[0-9A-Za-z]+\}?")
CJK_PATTERN = re.compile(r"[\u3400-\u9fff\uff00-\uffef\u3000-\u303f]")


def display_width(text: str) -> float:
    """CJK / full-width glyphs count 2.0 cells, Latin and digits count 1.0."""
    w = 0.0
    for ch in text:
        if unicodedata.combining(ch):
            continue
        w += 2.0 if (CJK_PATTERN.match(ch) or unicodedata.east_asian_width(ch) in ("W", "F")) else 1.0
    return w


def detect_language(text: str) -> str:
    """Classify text script into 'zh', 'en', or 'bilingual'."""
    has_cjk = bool(CJK_PATTERN.search(text))
    has_latin = bool(re.search(r"[A-Za-z]{2,}", text))
    if has_cjk and has_latin:
        return "bilingual"
    return "zh" if has_cjk else "en"


def audit_bilingual_replacements(rows: list[dict[str, Any]], target_lang: str) -> dict[str, Any]:
    """Audit each replacement row for display-width expansion, wrapping, scientific symbols, and language lock.
    rows: [{"original": "...", "target": "..."}]; target_lang in zh | en | bilingual."""
    table = []
    issues: list[str] = []
    for i, r in enumerate(rows, 1):
        orig = str(r.get("original", r.get("from", "")))
        tgt = str(r.get("target", r.get("to", "")))
        w_o, w_t = display_width(orig), display_width(tgt)
        ratio = round(w_t / max(1.0, w_o), 3)
        wrap = ratio > WRAP_RATIO or len(tgt) > WRAP_LEN
        lang = detect_language(tgt)
        syms_o = sorted(set(SYMBOL_PATTERN.findall(orig)))
        syms_t = sorted(set(SYMBOL_PATTERN.findall(tgt)))
        lost = [s for s in syms_o if s not in syms_t]
        lang_ok = (target_lang == "bilingual" and lang == "bilingual") or lang == target_lang
        if lost:
            issues.append(f"row {i}: scientific symbols lost: {lost}")
        if not lang_ok:
            issues.append(f"row {i}: target text language '{lang}' violates requested '{target_lang}'")
        table.append({
            "row": i, "original": orig, "target": tgt,
            "width_original": w_o, "width_target": w_t, "expansion_ratio": ratio,
            "wrap_recommended": wrap, "detected_language": lang, "language_ok": lang_ok,
            "symbols_original": syms_o, "symbols_target": syms_t, "symbols_lost": lost,
        })
    return {"target_lang": target_lang, "rows": table, "issues": issues,
            "wrap_count": sum(1 for t in table if t["wrap_recommended"]), "ok": not issues}


def compile_text_edit_prompt(audit: dict[str, Any], work_dir: Path) -> str:
    lines = []
    for t in audit["rows"]:
        wrap = " (wrap onto two lines, keep baseline aligned)" if t["wrap_recommended"] else ""
        lines.append(f'{t["row"]}. replace "{t["original"]}" -> "{t["target"]}"{wrap}')
    lang_rule = {"zh": "Chinese only", "en": "English only", "bilingual": "Chinese and English together"}[audit["target_lang"]]
    prompt = (
        f"Edit ONLY the text labels of this scientific figure. Output language: {lang_rule}. Do not create other language versions.\n"
        + "\n".join(lines)
        + "\nKeep all shapes, colours, arrows, axes and the background texture unchanged.\n"
        "Render CJK strokes crisply with a sans-serif font; never garble, clip or overlap glyphs; preserve units and symbols exactly."
    )
    work_dir.mkdir(parents=True, exist_ok=True)
    (work_dir / "text_edit_prompt.txt").write_text(prompt, encoding="utf-8")
    (work_dir / "label_audit_table.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(work_dir / "text_edit_prompt.txt")


def _rows_from_case(case: dict[str, Any]) -> list[dict[str, Any]]:
    raw = case.get("replacements") or case.get("text_replacements") or case.get("labels") or []
    if isinstance(raw, dict):
        return [{"original": k, "target": v} for k, v in raw.items()]
    return [r for r in raw if isinstance(r, dict)]


def cmd_run(in_dir: Path, out: Path, case_json: Path | None) -> dict[str, Any]:
    cp = case_json if case_json else in_dir / "case.json"
    case = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    lang = str(case.get("target_language") or case.get("language") or "bilingual").lower()
    lang = {"chinese": "zh", "english": "en", "cn": "zh"}.get(lang, lang)
    if lang not in ("zh", "en", "bilingual"):
        lang = "bilingual"
    audit = audit_bilingual_replacements(_rows_from_case(case), lang)
    prompt_path = compile_text_edit_prompt(audit, out.parent)
    rep = {
        "case_id": case.get("case_id", "z44-case"),
        "challenge_id": "challenge-f2630d48",
        "status": "completed",
        "output_mode": "work_draft",
        "label_audit": audit,
        "prompt_path": prompt_path,
        "note": "Final edited raster must be produced by the image-editing model, then visually checked label by label.",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    return rep


def cmd_verify(case_json: Path, result_json: Path) -> dict[str, Any]:
    if not result_json.is_file():
        return {"passed": False, "errors": [f"missing {result_json}"]}
    res = json.loads(result_json.read_text(encoding="utf-8"))
    errors = []
    if case_json.is_file():
        c = json.loads(case_json.read_text(encoding="utf-8"))
        for k in (c.get("output_contract") or {}).get("required_fields", []):
            if k not in res:
                errors.append(f"missing required field: {k}")
        if c.get("case_id") and res.get("case_id") != c["case_id"]:
            errors.append("case_id mismatch")
    return {"passed": not errors, "errors": errors}


def main() -> int:
    ap = argparse.ArgumentParser(description="zzu-zm pipeline for z44 bilingual figure text fix")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("scan"); s1.add_argument("--input-dir", default="/input"); s1.add_argument("--out", default="/app/work/scan.json")
    s2 = sub.add_parser("run"); s2.add_argument("--input-dir", default="/input"); s2.add_argument("--case-json", default=None); s2.add_argument("--out", default="/app/work/tool_output.json")
    s3 = sub.add_parser("verify"); s3.add_argument("--case-json", default="/input/case.json"); s3.add_argument("--result-json", default="/app/output/result.json"); s3.add_argument("--out", default="/app/work/verify.json")
    a = ap.parse_args()
    outp = Path(a.out)
    if a.cmd == "scan":
        d = Path(a.input_dir)
        res = {"challenge_id": "challenge-f2630d48", "files": sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()) if d.is_dir() else []}
    elif a.cmd == "run":
        res = cmd_run(Path(a.input_dir), outp, Path(a.case_json) if a.case_json else None)
    else:
        res = cmd_verify(Path(a.case_json), Path(a.result_json))
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "cmd": a.cmd}))
    return 0 if (a.cmd != "verify" or res.get("passed")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
