#!/usr/bin/env python3
"""zzu-zm Rule-Engine Pipeline for z42_diagram_arrow_layout (challenge-1233bebf).

Sub-commands:
  scan    inventory /input files, raster image geometry and the declared output_contract
  run     audit the directed-edge topology, compute a layered re-layout, compile the
          image-editing prompt + per-edge checklist into /app/work (never /app/output)
  verify  validate result.json against output_contract and (optionally) the produced raster
"""
import argparse
import json
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

try:
    from PIL import Image
except Exception:  # pragma: no cover - Pillow is present in the evaluation image
    Image = None

MIN_SIDE_PX = 600
RULES_PATH = Path(__file__).resolve().parent.parent / "config" / "rules.yaml"


def inspect_raster_images(in_dir: Path) -> list[dict[str, Any]]:
    """Return width/height/aspect/mode for every raster image under in_dir."""
    out: list[dict[str, Any]] = []
    if Image is None or not in_dir.is_dir():
        return out
    for p in sorted(list(in_dir.rglob("*.png")) + list(in_dir.rglob("*.jpg")) + list(in_dir.rglob("*.jpeg"))):
        try:
            with Image.open(p) as im:
                out.append({
                    "file": p.relative_to(in_dir).as_posix(),
                    "width": im.width,
                    "height": im.height,
                    "aspect": round(im.width / max(1, im.height), 4),
                    "orientation": "portrait" if im.height > im.width else "landscape",
                    "mode": im.mode,
                })
        except Exception as exc:  # corrupted file must not abort the scan
            out.append({"file": p.name, "error": str(exc)})
    return out


def _norm_edges(edges: list[Any]) -> list[tuple[str, str, str]]:
    res = []
    for e in edges:
        if isinstance(e, dict):
            s = str(e.get("from", e.get("source", e.get("src", ""))))
            t = str(e.get("to", e.get("target", e.get("dst", ""))))
            lab = str(e.get("label", e.get("relation", "")))
        elif isinstance(e, (list, tuple)) and len(e) >= 2:
            s, t, lab = str(e[0]), str(e[1]), str(e[2]) if len(e) > 2 else ""
        else:
            continue
        res.append((s, t, lab))
    return res


def audit_directed_graph(nodes: list[Any], edges: list[Any]) -> dict[str, Any]:
    """Topology audit: self loops, duplicates, bidirectional pairs, orphans and BFS layers."""
    ids = []
    for n in nodes:
        ids.append(str(n.get("id", n.get("label", ""))) if isinstance(n, dict) else str(n))
    triples = _norm_edges(edges)
    seen, dup, self_loops = set(), [], []
    for s, t, lab in triples:
        key = (s, t)
        if s == t:
            self_loops.append(s)
        if key in seen:
            dup.append({"from": s, "to": t})
        seen.add(key)
    bidir = sorted({tuple(sorted((s, t))) for (s, t) in seen if (t, s) in seen and s != t})
    touched = {x for s, t, _ in triples for x in (s, t)}
    orphans = [i for i in ids if i not in touched]
    unknown = sorted(x for x in touched if ids and x not in ids)

    indeg: dict[str, int] = defaultdict(int)
    adj: dict[str, list[str]] = defaultdict(list)
    for s, t in seen:
        if s != t:
            adj[s].append(t)
            indeg[t] += 1
    universe = ids or sorted(touched)
    layer: dict[str, int] = {}
    queue = deque([n for n in universe if indeg[n] == 0])
    for n in queue:
        layer[n] = 0
    while queue:
        cur = queue.popleft()
        for nxt in adj[cur]:
            layer[nxt] = max(layer.get(nxt, 0), layer[cur] + 1)
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    cyclic = sorted(n for n in universe if n not in layer)
    layers: dict[int, list[str]] = defaultdict(list)
    for n, lv in layer.items():
        layers[lv].append(n)
    return {
        "node_count": len(ids),
        "edge_count": len(triples),
        "self_loops": self_loops,
        "duplicate_edges": dup,
        "bidirectional_pairs": [list(p) for p in bidir],
        "orphan_nodes": orphans,
        "unknown_endpoints": unknown,
        "nodes_in_cycles": cyclic,
        "layers": {str(k): sorted(v) for k, v in sorted(layers.items())},
        "layer_count": len(layers),
    }


def recommend_orientation(audit: dict[str, Any], requested: str | None) -> str:
    if requested in ("portrait", "landscape"):
        return requested
    return "portrait" if audit["layer_count"] >= 4 else "landscape"


def compile_edit_prompt(nodes: list[Any], edges: list[Any], orientation: str, work_dir: Path) -> dict[str, str]:
    triples = _norm_edges(edges)
    node_lines = [f"- {n.get('label', n.get('id'))}" if isinstance(n, dict) else f"- {n}" for n in nodes]
    checklist = []
    edge_lines = []
    for i, (s, t, lab) in enumerate(triples, 1):
        checklist.append({"edge_id": f"E{i}", "from": s, "to": t, "label": lab, "arrowhead_checked": False, "endpoint_checked": False})
        edge_lines.append(f"[E{i}] {s} -> {t}" + (f" ({lab})" if lab else ""))
    prompt = (
        f"Re-layout the scientific relationship diagram in {orientation} orientation.\n"
        "Keep every node label verbatim (no paraphrase, no dropped nodes):\n" + "\n".join(node_lines) + "\n"
        "Draw exactly these directed arrows, arrowhead at the target end:\n" + "\n".join(edge_lines) + "\n"
        "Negative constraints: do NOT reverse any arrow; do NOT add arrows that are not listed; "
        "do NOT overlap labels or boxes; leave at least 12 px whitespace around text.\n"
        "Output a clean raster image with a white background and legible 12+ pt text."
    )
    work_dir.mkdir(parents=True, exist_ok=True)
    (work_dir / "arrow_edit_prompt.txt").write_text(prompt, encoding="utf-8")
    (work_dir / "edge_checklist.json").write_text(json.dumps(checklist, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"prompt": str(work_dir / "arrow_edit_prompt.txt"), "checklist": str(work_dir / "edge_checklist.json")}


def check_output_image(img_path: Path, target_orientation: str) -> dict[str, Any]:
    """Post-edit gate for the image produced by the image-editing model."""
    rep: dict[str, Any] = {"path": str(img_path), "exists": img_path.is_file(), "ok": False, "problems": []}
    if not img_path.is_file():
        rep["problems"].append("output image missing")
        return rep
    if Image is None:
        rep["problems"].append("Pillow unavailable")
        return rep
    with Image.open(img_path) as im:
        w, h = im.size
    rep.update({"width": w, "height": h})
    if min(w, h) < MIN_SIDE_PX and max(w, h) < MIN_SIDE_PX + 200:
        rep["problems"].append(f"resolution too low ({w}x{h})")
    is_portrait = h > w
    if target_orientation == "portrait" and not is_portrait:
        rep["problems"].append("expected portrait output but image is landscape")
    if target_orientation == "landscape" and is_portrait:
        rep["problems"].append("expected landscape output but image is portrait")
    rep["ok"] = not rep["problems"]
    return rep


def _load_case(in_dir: Path, case_json: Path | None) -> dict[str, Any]:
    p = case_json if case_json else in_dir / "case.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def cmd_run(in_dir: Path, out: Path, case_json: Path | None) -> dict[str, Any]:
    case = _load_case(in_dir, case_json)
    nodes = case.get("nodes") or []
    edges = case.get("edges") or case.get("relations") or []
    audit = audit_directed_graph(nodes, edges)
    orient = recommend_orientation(audit, case.get("target_layout") or case.get("orientation"))
    work_dir = out.parent
    files = compile_edit_prompt(nodes, edges, orient, work_dir)
    report = {
        "case_id": case.get("case_id", "z42-case"),
        "challenge_id": "challenge-1233bebf",
        "status": "completed",
        "output_mode": "work_draft",
        "graph_audit": audit,
        "recommended_orientation": orient,
        "input_images": inspect_raster_images(in_dir),
        "work_files": files,
        "note": "Prompt and checklist staged in /app/work; the final raster must be produced by the image-editing model.",
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def cmd_verify(case_json: Path, result_json: Path, img: Path | None, orient: str) -> dict[str, Any]:
    errors: list[str] = []
    if not result_json.is_file():
        return {"passed": False, "errors": [f"missing {result_json}"]}
    res = json.loads(result_json.read_text(encoding="utf-8"))
    if case_json.is_file():
        cdata = json.loads(case_json.read_text(encoding="utf-8"))
        for k in (cdata.get("output_contract") or {}).get("required_fields", []):
            if k not in res:
                errors.append(f"missing required field: {k}")
        if cdata.get("case_id") and res.get("case_id") != cdata["case_id"]:
            errors.append("case_id mismatch")
    img_report = check_output_image(img, orient) if img else None
    if img_report and not img_report["ok"]:
        errors.extend(img_report["problems"])
    return {"passed": not errors, "errors": errors, "image": img_report}


def main() -> int:
    ap = argparse.ArgumentParser(description="zzu-zm pipeline for z42 diagram arrow correction")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sc = sub.add_parser("scan")
    sc.add_argument("--input-dir", default="/input")
    sc.add_argument("--out", default="/app/work/scan.json")
    rn = sub.add_parser("run")
    rn.add_argument("--input-dir", default="/input")
    rn.add_argument("--case-json", default=None)
    rn.add_argument("--out", default="/app/work/tool_output.json")
    vf = sub.add_parser("verify")
    vf.add_argument("--case-json", default="/input/case.json")
    vf.add_argument("--result-json", default="/app/output/result.json")
    vf.add_argument("--image", default=None)
    vf.add_argument("--orientation", default="portrait")
    vf.add_argument("--out", default="/app/work/verify.json")
    a = ap.parse_args()

    if a.cmd == "scan":
        d = Path(a.input_dir)
        res = {"challenge_id": "challenge-1233bebf", "files": sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()) if d.is_dir() else [], "images": inspect_raster_images(d)}
        outp = Path(a.out)
    elif a.cmd == "run":
        outp = Path(a.out)
        res = cmd_run(Path(a.input_dir), outp, Path(a.case_json) if a.case_json else None)
    else:
        outp = Path(a.out)
        res = cmd_verify(Path(a.case_json), Path(a.result_json), Path(a.image) if a.image else None, a.orientation)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "cmd": a.cmd}))
    return 0 if (a.cmd != "verify" or res.get("passed")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
