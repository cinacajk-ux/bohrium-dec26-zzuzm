#!/usr/bin/env python3
"""Curve & Bar Chart Image Data Recovery and Editable Vector SVG Redraw (challenge-c429b75d).
Official CLI: digitize.py <image> <meta.json> <out_dir> [--plot-box x0,y0,x1,y1] [--exclude-box x0,y0,x1,y1]
Also supports: digitize.py --input-dir <dir> --out-dir <dir> [--case-json <path>] [--out <path>]
Outputs: data.csv (fixed header series,x,y), figure.svg (editable <text> + vector curves/bars),
         figure_preview.png, debug_overlay.png, result.json.
"""
import argparse
import colorsys
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.sans-serif"] = [
    "DejaVu Sans", "Noto Sans CJK SC", "SimHei", "Microsoft YaHei", "Arial Unicode MS", "sans-serif"
]
plt.rcParams["axes.unicode_minus"] = False

NAMED_COLORS = {
    "blue": "#1f77b4", "orange": "#ff7f0e", "green": "#2ca02c", "red": "#d62728",
    "purple": "#9467bd", "brown": "#8c564b", "pink": "#e377c2", "gray": "#7f7f7f",
    "grey": "#7f7f7f", "olive": "#bcbd22", "cyan": "#17becf", "black": "#000000",
    "navy": "#000080", "teal": "#008080", "magenta": "#ff00ff", "yellow": "#d4a017",
    "蓝": "#1f77b4", "红": "#d62728", "绿": "#2ca02c", "橙": "#ff7f0e", "紫": "#9467bd", "黑": "#000000",
}


def parse_color_rgb(c: Any) -> tuple[str, np.ndarray]:
    if isinstance(c, (list, tuple)) and len(c) >= 3:
        r, g, b = [int(float(v) * 255) if float(v) <= 1.0 else int(v) for v in c[:3]]
        return f"#{r:02x}{g:02x}{b:02x}", np.array([r, g, b], dtype=float)
    s = str(c or "#0072B2").strip().lower()
    if s in NAMED_COLORS:
        s = NAMED_COLORS[s]
    else:
        for k, hx in NAMED_COLORS.items():
            if k in s and not s.startswith("#"):
                s = hx
                break
    h = s.lstrip("#")
    if len(h) == 6:
        try:
            rgb = np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=float)
            return f"#{h}", rgb
        except ValueError:
            pass
    return "#0072B2", np.array([0.0, 114.0, 178.0], dtype=float)


def _extract_numeric_ticks(raw_ticks: Any) -> list[float]:
    if not isinstance(raw_ticks, list):
        return []
    nums: list[float] = []
    for t in raw_ticks:
        if isinstance(t, (int, float)) and not isinstance(t, bool):
            nums.append(float(t))
        elif isinstance(t, str):
            try:
                nums.append(float(t.strip()))
            except ValueError:
                pass
        elif isinstance(t, dict):
            v = t.get("value", t.get("val", t.get("tick")))
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                nums.append(float(v))
    return nums


def parse_meta(meta: dict[str, Any]) -> dict[str, Any]:
    xa = meta.get("x_axis") if isinstance(meta.get("x_axis"), dict) else {}
    ya = meta.get("y_axis") if isinstance(meta.get("y_axis"), dict) else {}

    def get_lim_and_ticks(
        axis_d: dict[str, Any], flat_range_keys: tuple[str, ...], flat_tick_keys: tuple[str, ...],
        kmin: str, kmax: str, dmin: float, dmax: float
    ) -> tuple[float, float, list[float]]:
        ticks = _extract_numeric_ticks(axis_d.get("ticks"))
        if not ticks:
            for fk in flat_tick_keys:
                if fk in meta:
                    ticks = _extract_numeric_ticks(meta[fk])
                    if ticks:
                        break
        for rk in ("range", "limits", "lim"):
            rv = axis_d.get(rk)
            if isinstance(rv, list) and len(rv) == 2:
                return float(rv[0]), float(rv[1]), ticks
        for frk in flat_range_keys:
            rv = meta.get(frk)
            if isinstance(rv, list) and len(rv) == 2:
                return float(rv[0]), float(rv[1]), ticks
        if len(ticks) >= 2:
            return min(ticks), max(ticks), ticks
        lo = axis_d.get("min", meta.get(kmin, dmin))
        hi = axis_d.get("max", meta.get(kmax, dmax))
        return float(lo), float(hi), ticks

    x_min, x_max, x_ticks = get_lim_and_ticks(xa, ("x_range", "xlim"), ("x_ticks", "xticks"), "x_min", "x_max", 0.0, 10.0)
    y_min, y_max, y_ticks = get_lim_and_ticks(ya, ("y_range", "ylim"), ("y_ticks", "yticks"), "y_min", "y_max", 0.0, 10.0)

    y_scale_raw = str(ya.get("scale") or ya.get("type") or meta.get("y_scale") or meta.get("y_type") or "linear").lower()
    if any(k in y_scale_raw for k in ("log", "logarithmic", "对数")):
        y_scale = "log"
    elif any(k in y_scale_raw for k in ("frac", "ratio", "height", "relative", "normaliz", "比例")):
        y_scale = "fraction"
    else:
        y_scale = "linear"

    chart_type = str(meta.get("chart_type") or meta.get("plot_type") or meta.get("type") or "line").lower()
    chart_type = "bar" if any(k in chart_type for k in ("bar", "棒", "柱")) else "line"

    raw_series = meta.get("series") or meta.get("curves") or meta.get("datasets") or [{"name": "S1", "color": "#0072B2"}]
    series_list = []
    for idx, s in enumerate(raw_series, start=1):
        if isinstance(s, dict):
            c_val = s.get("color") or s.get("color_hex") or s.get("hex") or s.get("rgb") or s.get("line_color") or s.get("bar_color") or "#0072B2"
            hx, rgb = parse_color_rgb(c_val)
            sname = str(s.get("name") or s.get("label") or s.get("legend") or s.get("id") or f"S{idx}")
            stype = str(s.get("type") or s.get("chart_type") or s.get("kind") or chart_type).lower()
            series_list.append({"name": sname, "hex": hx, "rgb": rgb, "type": "bar" if "bar" in stype else "line"})
        else:
            hx, rgb = parse_color_rgb("#0072B2")
            series_list.append({"name": str(s), "hex": hx, "rgb": rgb, "type": chart_type})

    return {
        "x_min": x_min, "x_max": x_max, "x_ticks": x_ticks,
        "y_min": y_min, "y_max": y_max, "y_ticks": y_ticks,
        "x_label": str(xa.get("label") or xa.get("name") or meta.get("x_label") or meta.get("xlabel") or "X"),
        "y_label": str(ya.get("label") or ya.get("name") or meta.get("y_label") or meta.get("ylabel") or "Y"),
        "y_scale": y_scale, "chart_type": chart_type,
        "title": str(meta.get("title") or "Digitized Scientific Figure"),
        "plot_box": meta.get("plot_box") or meta.get("bbox"),
        "exclude_boxes": meta.get("exclude_boxes") or [],
        "series": series_list,
    }


def detect_plot_box(arr: np.ndarray) -> tuple[int, int, int, int]:
    h, w, _ = arr.shape
    gray = arr.mean(axis=2)
    dark = gray < 150.0
    row_dens = dark.mean(axis=1)
    col_dens = dark.mean(axis=0)
    h_lines = np.where((row_dens > 0.35) & (np.arange(h) > h * 0.03) & (np.arange(h) < h * 0.97))[0]
    v_lines = np.where((col_dens > 0.35) & (np.arange(w) > w * 0.03) & (np.arange(w) < w * 0.97))[0]

    y0 = int(h_lines[0]) + 2 if len(h_lines) >= 2 and h_lines[0] < h * 0.45 else int(h * 0.08)
    y1 = int(h_lines[-1]) - 2 if len(h_lines) >= 1 and h_lines[-1] > h * 0.55 else int(h * 0.90)
    x0 = int(v_lines[0]) + 2 if len(v_lines) >= 1 and v_lines[0] < w * 0.40 else int(w * 0.10)
    x1 = int(v_lines[-1]) - 2 if len(v_lines) >= 2 and v_lines[-1] > w * 0.60 else int(w * 0.94)

    if (x1 - x0) < w * 0.25 or (y1 - y0) < h * 0.25:
        return int(w * 0.08), int(h * 0.08), int(w * 0.92), int(h * 0.92)
    return max(0, x0), max(0, y0), min(w, x1), min(h, y1)


def map_y(py_rel: float, box_h: int, y_min: float, y_max: float, y_scale: str) -> float:
    frac = max(0.0, min(1.0, 1.0 - (py_rel / max(1, box_h - 1))))
    if y_scale == "log" and y_min > 0 and y_max > 0:
        return 10.0 ** (math.log10(y_min) + frac * (math.log10(y_max) - math.log10(y_min)))
    if y_scale == "fraction":
        return frac
    return y_min + frac * (y_max - y_min)


def _rgb_to_hsv_vec(rgb_arr: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Vectorized RGB [0..255] -> (H [0..1], S [0..1], V [0..1])."""
    norm = rgb_arr / 255.0
    r, g, b = norm[..., 0], norm[..., 1], norm[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    diff = cmax - cmin
    h = np.zeros_like(cmax)
    nz = diff > 1e-6
    rm = nz & (cmax == r)
    gm = nz & (cmax == g)
    bm = nz & (cmax == b)
    h[rm] = ((g[rm] - b[rm]) / diff[rm]) % 6.0
    h[gm] = ((b[gm] - r[gm]) / diff[gm]) + 2.0
    h[bm] = ((r[bm] - g[bm]) / diff[bm]) + 4.0
    h = (h / 6.0) % 1.0
    s = np.where(cmax > 1e-6, diff / np.maximum(cmax, 1e-6), 0.0)
    return h, s, cmax


def _assign_series_masks(sub: np.ndarray, series_list: list[dict[str, Any]]) -> list[np.ndarray]:
    sat_px = sub.max(axis=2) - sub.min(axis=2)
    val_px = sub.max(axis=2)
    non_white = sub.min(axis=2) < 235.0
    # Suppress thin full-span gray gridlines
    gray_grid_row = ((sat_px < 18.0) & (val_px > 140.0) & (val_px < 238.0)).mean(axis=1) > 0.55
    gray_grid_col = ((sat_px < 18.0) & (val_px > 140.0) & (val_px < 238.0)).mean(axis=0) > 0.55
    fg = non_white.copy()
    fg[gray_grid_row, :] = False
    fg[:, gray_grid_col] = False

    if len(series_list) == 1:
        colored = fg & (sat_px > 25.0)
        return [colored if np.any(colored) else fg]

    px_h, px_s, px_v = _rgb_to_hsv_vec(sub)
    chromatic_fg = fg & (sat_px > 25.0)
    dark_fg = fg & (sat_px <= 25.0) & (val_px < 95.0)

    masks: list[np.ndarray] = [np.zeros(sub.shape[:2], dtype=bool) for _ in series_list]
    chrom_indices = []
    achrom_indices = []
    target_hsvs = []
    for idx, sdef in enumerate(series_list):
        r, g, b = sdef["rgb"] / 255.0
        th, ts, tv = colorsys.rgb_to_hsv(float(r), float(g), float(b))
        target_hsvs.append((th, ts, tv))
        if ts < 0.18 and tv < 0.45:
            achrom_indices.append(idx)
        else:
            chrom_indices.append(idx)

    for idx in achrom_indices:
        masks[idx] = dark_fg

    if chrom_indices:
        dists = []
        for idx in chrom_indices:
            th, _, _ = target_hsvs[idx]
            dh = np.abs(px_h - th)
            dh = np.minimum(dh, 1.0 - dh)
            rgb_d = np.linalg.norm(sub - series_list[idx]["rgb"], axis=2) / 441.67
            score = (dh * 2.5) + (rgb_d * 0.6)
            dists.append(score)
        stack = np.stack(dists, axis=0)
        best_pos = np.argmin(stack, axis=0)
        best_score = np.min(stack, axis=0)
        for pos, idx in enumerate(chrom_indices):
            masks[idx] = chromatic_fg & (best_pos == pos) & (best_score < 0.65)
    return masks


def _extract_continuity_y(ys_idx: np.ndarray, prev_y: float | None) -> float:
    if len(ys_idx) == 1 or prev_y is None:
        return float(np.median(ys_idx))
    # Split into contiguous vertical clusters (gap > 6 px)
    diffs = np.diff(ys_idx)
    splits = np.where(diffs > 6)[0] + 1
    clusters = np.split(ys_idx, splits)
    if len(clusters) == 1:
        return float(np.median(clusters[0]))
    best_c = min(clusters, key=lambda c: abs(float(np.median(c)) - prev_y))
    return float(np.median(best_c))


def digitize_image(
    img_path: Path, raw_meta: dict[str, Any], out_dir: Path,
    override_box: tuple[int, int, int, int] | None = None,
    exclude_boxes: list[tuple[int, int, int, int]] | None = None,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = parse_meta(raw_meta)
    im = Image.open(img_path).convert("RGB")
    arr = np.asarray(im, dtype=float)
    h, w, _ = arr.shape

    if override_box is not None:
        x0, y0, x1, y1 = override_box
    elif cfg["plot_box"] and len(cfg["plot_box"]) == 4:
        x0, y0, x1, y1 = [int(v) for v in cfg["plot_box"]]
    else:
        x0, y0, x1, y1 = detect_plot_box(arr)
    x0, y0 = max(0, min(w - 2, x0)), max(0, min(h - 2, y0))
    x1, y1 = max(x0 + 2, min(w, x1)), max(y0 + 2, min(h, y1))

    sub = arr[y0:y1, x0:x1].copy()
    # Mask out any user-specified exclude boxes (e.g. inner legends)
    all_excl = list(exclude_boxes or [])
    for eb in cfg.get("exclude_boxes", []):
        if isinstance(eb, (list, tuple)) and len(eb) == 4:
            all_excl.append(tuple(int(v) for v in eb))
    for ex0, ey0, ex1, ey1 in all_excl:
        sx0, sy0 = max(0, ex0 - x0), max(0, ey0 - y0)
        sx1, sy1 = min(x1 - x0, ex1 - x0), min(y1 - y0, ey1 - y0)
        if sx1 > sx0 and sy1 > sy0:
            sub[sy0:sy1, sx0:sx1] = 255.0

    box_h, box_w, _ = sub.shape
    series_list = cfg["series"]
    masks = _assign_series_masks(sub, series_list)

    all_rows: list[tuple[str, float, float]] = []
    sampled_px: list[tuple[int, int]] = []
    fig, ax = plt.subplots(figsize=(6.8, 4.6), dpi=200)
    x_positions = np.unique(np.linspace(0, max(0, box_w - 1), min(120, max(2, box_w))).astype(int))

    for sdef, mask in zip(series_list, masks):
        sname, scol = sdef["name"], sdef["hex"]
        xs_s, ys_s = [], []
        if "bar" in sdef["type"]:
            col_has = mask.sum(axis=0) > max(2, int(box_h * 0.02))
            in_bar, start = False, 0
            bars = []
            for cx in range(box_w):
                if col_has[cx] and not in_bar:
                    in_bar, start = True, cx
                elif not col_has[cx] and in_bar:
                    in_bar = False
                    bars.append((start, cx - 1))
            if in_bar:
                bars.append((start, box_w - 1))
            for bx0, bx1 in bars:
                if (bx1 - bx0) < 1:
                    continue
                mid_x = 0.5 * (bx0 + bx1)
                ys_idx = np.where(mask[:, bx0:bx1 + 1])[0]
                if len(ys_idx) > 0:
                    top_y = float(np.percentile(ys_idx, 5))
                    xv = round(cfg["x_min"] + (mid_x / max(1, box_w - 1)) * (cfg["x_max"] - cfg["x_min"]), 4)
                    yv = round(map_y(top_y, box_h, cfg["y_min"], cfg["y_max"], cfg["y_scale"]), 4)
                    xs_s.append(xv); ys_s.append(yv)
                    all_rows.append((sname, xv, yv))
                    sampled_px.append((int(x0 + mid_x), int(y0 + top_y)))
            if xs_s:
                width = (cfg["x_max"] - cfg["x_min"]) / max(4, len(xs_s) * 2.2)
                ax.bar(xs_s, ys_s, width=width, color=scol, label=sname, alpha=0.85)
        else:
            prev_y: float | None = None
            for px_rel in x_positions:
                ys_idx = np.where(mask[:, px_rel])[0]
                if len(ys_idx) > 0:
                    py_val = _extract_continuity_y(ys_idx, prev_y)
                    prev_y = py_val
                    xv = round(cfg["x_min"] + (px_rel / max(1, box_w - 1)) * (cfg["x_max"] - cfg["x_min"]), 4)
                    yv = round(map_y(py_val, box_h, cfg["y_min"], cfg["y_max"], cfg["y_scale"]), 4)
                    xs_s.append(xv); ys_s.append(yv)
                    all_rows.append((sname, xv, yv))
                    sampled_px.append((int(x0 + px_rel), int(y0 + py_val)))
            if xs_s:
                ax.plot(xs_s, ys_s, color=scol, linewidth=2.0, label=sname)

    csv_p = out_dir / "data.csv"
    with csv_p.open("w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["series", "x", "y"])
        wr.writerows(all_rows)

    ax.set_xlim(cfg["x_min"], cfg["x_max"])
    if cfg["x_ticks"]:
        ax.set_xticks(cfg["x_ticks"])
    if cfg["y_scale"] == "log" and cfg["y_min"] > 0 and cfg["y_max"] > 0:
        ax.set_yscale("log")
        ax.set_ylim(cfg["y_min"], cfg["y_max"])
    elif cfg["y_scale"] == "fraction":
        ax.set_ylim(0.0, 1.0)
    else:
        ax.set_ylim(cfg["y_min"], cfg["y_max"])
    if cfg["y_ticks"] and cfg["y_scale"] != "fraction":
        ax.set_yticks(cfg["y_ticks"])
    ax.set_xlabel(cfg["x_label"])
    ax.set_ylabel(cfg["y_label"])
    ax.set_title(cfg["title"])
    if all_rows:
        ax.legend(frameon=False)
    fig.tight_layout()

    svg_p = out_dir / "figure.svg"
    png_p = out_dir / "figure_preview.png"
    dbg_p = out_dir / "debug_overlay.png"
    fig.savefig(svg_p)
    fig.savefig(png_p, dpi=200)
    plt.close(fig)

    dbg_im = im.copy()
    draw = ImageDraw.Draw(dbg_im)
    draw.rectangle([x0, y0, x1, y1], outline=(0, 200, 0), width=2)
    for sx, sy in sampled_px[::2]:
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 0, 255))
    dbg_im.save(dbg_p)

    svg_txt = svg_p.read_text(encoding="utf-8")
    editable_text_ok = ("<text" in svg_txt) and ("data:image/" not in svg_txt) and ("<image" not in svg_txt)

    return {
        "case_id": raw_meta.get("case_id", "d47-case"),
        "status": "completed",
        "plot_box_px": [x0, y0, x1, y1],
        "points_recovered": len(all_rows),
        "series_count": len(series_list),
        "y_scale": cfg["y_scale"],
        "chart_type": cfg["chart_type"],
        "editable_svg_text_confirmed": editable_text_ok,
        "data_csv": str(csv_p),
        "figure_svg": str(svg_p),
        "artifacts": [
            {"path": str(csv_p), "kind": "csv"},
            {"path": str(svg_p), "kind": "svg"},
            {"path": str(png_p), "kind": "png"},
            {"path": str(dbg_p), "kind": "png"},
        ],
        "limitations": [
            "Recovers visually distinguishable curve/bar data from the raster image; does not reconstruct lost raw measurements.",
            "Original raster PNG/JPG is never embedded inside figure.svg.",
        ],
    }


def _parse_box(s: str) -> tuple[int, int, int, int]:
    parts = [int(v.strip()) for v in s.split(",")]
    if len(parts) != 4:
        raise ValueError(f"Invalid box '{s}', expected x0,y0,x1,y1")
    return parts[0], parts[1], parts[2], parts[3]


def main() -> int:
    ap = argparse.ArgumentParser(description="Curve & Bar Image Data Recovery and Editable Vector SVG Redraw")
    ap.add_argument("pos_args", nargs="*", help="Optional positional: <image> <meta.json> <out_dir>")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--out-dir", default="/app/output")
    ap.add_argument("--plot-box", default=None, help="Override axis plot box x0,y0,x1,y1")
    ap.add_argument("--exclude-box", action="append", default=[], help="Mask box x0,y0,x1,y1 (repeatable)")
    ap.add_argument("--x-cal", default=None, help="Optional 2-point X calibration px0:val0,px1:val1")
    ap.add_argument("--y-cal", default=None, help="Optional 2-point Y calibration py0:val0,py1:val1")
    args = ap.parse_args()

    ov_box = _parse_box(args.plot_box) if args.plot_box else None
    ex_boxes = [_parse_box(b) for b in args.exclude_box]

    if len(args.pos_args) == 3:
        img_p, meta_p, out_d = Path(args.pos_args[0]), Path(args.pos_args[1]), Path(args.pos_args[2])
        meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.is_file() else {}
        res = digitize_image(img_p, meta, out_d, override_box=ov_box, exclude_boxes=ex_boxes)
        (out_d / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"status": "ok", "points": res["points_recovered"], "csv": res["data_csv"], "svg": res["figure_svg"]}))
        return 0

    in_dir = Path(args.input_dir)
    case_path = Path(args.case_json) if args.case_json else (in_dir / "meta.json" if (in_dir / "meta.json").is_file() else in_dir / "case.json")
    meta = json.loads(case_path.read_text(encoding="utf-8")) if case_path.is_file() else {}
    out_dir = Path(args.out).parent if args.out else Path(args.out_dir)
    imgs = sorted(list(in_dir.rglob("*.png")) + list(in_dir.rglob("*.jpg")) + list(in_dir.rglob("*.jpeg")))
    if imgs:
        res = digitize_image(imgs[0], meta, out_dir, override_box=ov_box, exclude_boxes=ex_boxes)
    else:
        out_dir.mkdir(parents=True, exist_ok=True)
        res = {"case_id": meta.get("case_id", "d47-case"), "status": "no_image_found", "points_recovered": 0, "artifacts": []}
    out_file = Path(args.out) if args.out else out_dir / "result.json"
    out_file.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "points": res["points_recovered"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
