#!/usr/bin/env python3
"""zzu-zm Rule-Engine Pipeline for z43_local_edit_version_guard (challenge-0000dcf9).

Sub-commands:
  scan          inventory /input and raster versions
  run           compile keep-zone / edit-zone edit prompts per round into /app/work
  verify        validate result.json against the output_contract
  diff-versions pixel-diff two raster versions against declared edit boxes
"""
import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

DEFAULT_OUTSIDE_PCT = 2.5
DEFAULT_INSIDE_PCT = 0.5
PIXEL_DELTA = 24  # per-channel absolute delta counted as a changed pixel
# Thresholds match config/rules.yaml:
#   outside > 2.5% -> global drift failure; inside < 0.5% -> edit not applied.


def _load_rgb(p: Path) -> np.ndarray:
    with Image.open(p) as im:
        return np.asarray(im.convert("RGB"), dtype=np.int16)


def compare_raster_versions(prev_path: Path, curr_path: Path, edit_boxes: list[tuple[int, int, int, int]],
                            threshold_outside_pct: float = DEFAULT_OUTSIDE_PCT,
                            threshold_inside_pct: float = DEFAULT_INSIDE_PCT) -> dict[str, Any]:
    """Exact pixel-diff inside versus outside the edit boxes (x0, y0, x1, y1)."""
    a, b = _load_rgb(prev_path), _load_rgb(curr_path)
    rep: dict[str, Any] = {"prev": str(prev_path), "curr": str(curr_path)}
    if a.shape != b.shape:
        rep.update({"size_changed": True, "prev_shape": list(a.shape), "curr_shape": list(b.shape),
                    "drift_detected": True, "edit_applied": True,
                    "reason": "image dimensions changed between versions"})
        return rep
    changed = (np.abs(a - b).max(axis=2) > PIXEL_DELTA)
    mask = np.zeros(changed.shape, dtype=bool)
    for x0, y0, x1, y1 in edit_boxes:
        mask[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
    inside_total, outside_total = int(mask.sum()), int((~mask).sum())
    inside_changed = int((changed & mask).sum())
    outside_changed = int((changed & ~mask).sum())
    outside_pct = 100.0 * outside_changed / max(1, outside_total)
    inside_pct = 100.0 * inside_changed / max(1, inside_total) if inside_total else 0.0
    mean_abs_outside = float(np.abs(a - b).mean(axis=2)[~mask].mean()) if outside_total else 0.0
    rep.update({
        "size_changed": False,
        "outside_changed_pct": round(outside_pct, 4),
        "inside_changed_pct": round(inside_pct, 4),
        "mean_abs_diff_outside": round(mean_abs_outside, 4),
        "drift_detected": outside_pct > threshold_outside_pct,
        "edit_applied": inside_pct >= threshold_inside_pct if inside_total else bool(changed.any()),
    })
    return rep


def build_version_ledger(version_paths: list[Path], boxes_per_round: list[list[tuple[int, int, int, int]]]) -> dict[str, Any]:
    """Sequential v1 -> v2 -> v3 ledger; every round is diffed against its predecessor only."""
    rounds = []
    for k in range(1, len(version_paths)):
        boxes = boxes_per_round[k - 1] if k - 1 < len(boxes_per_round) else []
        r = compare_raster_versions(version_paths[k - 1], version_paths[k], boxes)
        r["round"] = k
        rounds.append(r)
    return {"versions": [str(p) for p in version_paths], "rounds": rounds,
            "chain_ok": all((not r["drift_detected"]) and r["edit_applied"] for r in rounds)}


def compile_round_prompts(case: dict[str, Any], work_dir: Path) -> list[str]:
    rounds = case.get("rounds") or case.get("edits") or []
    prompts = []
    for i, r in enumerate(rounds, 1):
        target = r.get("target") or r.get("instruction") or r if isinstance(r, str) else r.get("change", "")
        keep = r.get("keep") if isinstance(r, dict) else None
        text = (
            f"Round {i}: edit version v{i - 1} into v{i}.\n"
            f"Change ONLY: {target}\n"
            "Keep every other icon, colour, font, arrow, border, legend, axis and the background strictly identical.\n"
            + (f"Locked elements: {keep}\n" if keep else "")
            + "Do not regenerate the figure from scratch and do not undo edits made in earlier rounds."
        )
        prompts.append(text)
    work_dir.mkdir(parents=True, exist_ok=True)
    (work_dir / "round_prompts.json").write_text(json.dumps(prompts, ensure_ascii=False, indent=2), encoding="utf-8")
    return prompts


def _parse_boxes(raw: list[str]) -> list[tuple[int, int, int, int]]:
    return [tuple(int(v) for v in s.split(",")) for s in raw]  # type: ignore[misc]


def cmd_run(in_dir: Path, out: Path, case_json: Path | None) -> dict[str, Any]:
    cp = case_json if case_json else in_dir / "case.json"
    case = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    prompts = compile_round_prompts(case, out.parent)
    imgs = sorted(list(in_dir.rglob("*.png")) + list(in_dir.rglob("*.jpg")))
    rep = {
        "case_id": case.get("case_id", "z43-case"),
        "challenge_id": "challenge-0000dcf9",
        "status": "completed",
        "output_mode": "work_draft",
        "round_count": len(prompts),
        "input_images": [p.name for p in imgs],
        "note": "Each round must start from the previous verified version; run diff-versions after every edit.",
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
    ap = argparse.ArgumentParser(description="zzu-zm pipeline for z43 local edit version guard")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("scan"); s1.add_argument("--input-dir", default="/input"); s1.add_argument("--out", default="/app/work/scan.json")
    s2 = sub.add_parser("run"); s2.add_argument("--input-dir", default="/input"); s2.add_argument("--case-json", default=None); s2.add_argument("--out", default="/app/work/tool_output.json")
    s3 = sub.add_parser("verify"); s3.add_argument("--case-json", default="/input/case.json"); s3.add_argument("--result-json", default="/app/output/result.json"); s3.add_argument("--out", default="/app/work/verify.json")
    s4 = sub.add_parser("diff-versions")
    s4.add_argument("--prev", required=True); s4.add_argument("--curr", required=True)
    s4.add_argument("--edit-box", action="append", default=[], help="x0,y0,x1,y1 (repeatable)")
    s4.add_argument("--out", default="/app/work/diff_report.json")
    a = ap.parse_args()

    outp = Path(a.out)
    if a.cmd == "scan":
        d = Path(a.input_dir)
        res = {"challenge_id": "challenge-0000dcf9", "files": sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()) if d.is_dir() else []}
    elif a.cmd == "run":
        res = cmd_run(Path(a.input_dir), outp, Path(a.case_json) if a.case_json else None)
    elif a.cmd == "verify":
        res = cmd_verify(Path(a.case_json), Path(a.result_json))
    else:
        res = compare_raster_versions(Path(a.prev), Path(a.curr), _parse_boxes(a.edit_box))
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "cmd": a.cmd}))
    return 0 if (a.cmd != "verify" or res.get("passed")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
