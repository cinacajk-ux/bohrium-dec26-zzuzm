#!/usr/bin/env python3
"""zzu-curve-digitize-redraw Curve & Bar Chart Digitizer and Editable Vector SVG Redraw (challenge-c429b75d).
Official CLI: digitize.py <image> <meta.json> <out_dir> [--plot-box x0,y0,x1,y1] [--exclude-box ...]
              [--x-cal px0:v0,px1:v1] [--y-cal py0:v0,py1:v1] [--series-rgb "Name=R,G,B"]
Outputs: data.csv (series,x,y), figure.svg (editable <text> + vector primitives, zero raster),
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
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Noto Sans CJK SC", "SimHei", "Microsoft YaHei", "Arial Unicode MS", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

COLOR_ALIASES = {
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
    if s in COLOR_ALIASES:
        s = COLOR_ALIASES[s]
    else:
        for k, hx in COLOR_ALIASES.items():
            if k in s and not s.startswith("#"):
                s = hx
                break
    h = s.lstrip("#")
    if len(h) == 6:
        try:
            return f"#{h}", np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=float)
        except ValueError:
            pass
    return "#0072B2", np.array([0.0, 114.0, 178.0], dtype=float)


def _extract_numeric_ticks(raw_ticks: Any) -> list[float]:
    if not isinstance(raw_ticks, list):
        return []
    out: list[float] = []
    for t in raw_ticks:
        if isinstance(t, (int, float)) and not isinstance(t, bool):
            out.append(float(t))
        elif isinstance(t, str):
            try:
                out.append(float(t.strip()))
            except ValueError:
                pass
        elif isinstance(t, dict):
            v = t.get("value", t.get("val", t.get("tick")))
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                out.append(float(v))
    return out


def parse_meta(meta: dict[str, Any], series_rgb_overrides: dict[str, np.ndarray] | None = None) -> dict[str, Any]:
    xa = meta.get("x_axis") if isinstance(meta.get("x_axis"), dict) else {}
    ya = meta.get("y_axis") if isinstance(meta.get("y_axis"), dict) else {}

    def get_lim(axis_d: dict[str, Any], frk: tuple[str, ...], ftk: tuple[str, ...], kmin: str, kmax: str, dmin: float, dmax: float):
        ticks = _extract_numeric_ticks(axis_d.get("ticks"))
        if not ticks:
            for fk in ftk:
                if fk in meta:
                    ticks = _extract_numeric_ticks(meta[fk])
                    if ticks:
                        break
        for rk in ("range", "limits", "lim"):
            rv = axis_d.get(rk)
            if isinstance(rv, list) and len(rv) == 2:
                return float(rv[0]), float(rv[1]), ticks
        for fk in frk:
            rv = meta.get(fk)
            if isinstance(rv, list) and len(rv) == 2:
                return float(rv[0]), float(rv[1]), ticks
        if len(ticks) >= 2:
            return min(ticks), max(ticks), ticks
        return float(axis_d.get("min", meta.get(kmin, dmin))), float(axis_d.get("max", meta.get(kmax, dmax))), ticks

    x_min, x_max, x_ticks = get_lim(xa, ("x_range", "xlim"), ("x_ticks", "xticks"), "x_min", "x_max", 0.0, 10.0)
    y_min, y_max, y_ticks = get_lim(ya, ("y_range", "ylim"), ("y_ticks", "yticks"), "y_min", "y_max", 0.0, 10.0)
    y_scale_raw = str(ya.get("scale") or ya.get("type") or meta.get("y_scale") or meta.get("y_type") or "linear").lower()
    if any(k in y_scale_raw for k in ("log", "logarithmic", "对数")):
        y_scale = "log"
    elif any(k in y_scale_raw for k in ("frac", "ratio", "height", "relative", "normaliz", "比例")):
        y_scale = "fraction"
    else:
        y_scale = "linear"

    chart_type = "bar" if any(k in str(meta.get("chart_type") or meta.get("plot_type") or meta.get("type") or "line").lower() for k in ("bar", "棒", "柱")) else "line"
    raw_series = meta.get("series") or meta.get("curves") or meta.get("datasets") or [{"name": "S1", "color": "#0072B2"}]
    series_list = []
    ov = series_rgb_overrides or {}
    for idx, s in enumerate(raw_series, 1):
        if isinstance(s, dict):
            sname = str(s.get("name") or s.get("label") or s.get("legend") or s.get("id") or f"S{idx}")
            c_val = s.get("color") or s.get("color_hex") or s.get("hex") or s.get("rgb") or "#0072B2"
            hx, rgb = parse_color_rgb(c_val)
            if sname in ov:
                rgb = ov[sname]
                hx = f"#{int(rgb[0]):02x}{int(rgb[1]):02x}{int(rgb[2]):02x}"
            stype = str(s.get("type") or s.get("chart_type") or chart_type).lower()
            series_list.append({"name": sname, "hex": hx, "rgb": rgb, "type": "bar" if "bar" in stype else "line"})
        else:
            hx, rgb = parse_color_rgb("#0072B2")
            series_list.append({"name": str(s), "hex": hx, "rgb": rgb, "type": chart_type})

    return {
        "x_min": x_min, "x_max": x_max, "x_ticks": x_ticks,
        "y_min": y_min, "y_max": y_max, "y_ticks": y_ticks,
        "x_label": str(xa.get("label") or xa.get("name") or meta.get("x_label") or "X"),
        "y_label": str(ya.get("label") or ya.get("name") or meta.get("y_label") or "Y"),
        "y_scale": y_scale, "chart_type": chart_type,
        "title": str(meta.get("title") or "Digitized Scientific Figure"),
        "plot_box": meta.get("plot_box") or meta.get("bbox"),
        "exclude_boxes": meta.get("exclude_boxes") or [],
        "series": series_list,
    }


def _longest_run_1d(mask_1d: np.ndarray) -> tuple[int, int, int]:
    """Return (max_len, start_idx, end_idx) of contiguous True values."""
    if not np.any(mask_1d):
        return 0, 0, 0
    padded = np.concatenate(([False], mask_1d, [False]))
    diffs = np.diff(padded.astype(int))
    starts = np.where(diffs == 1)[0]
    ends = np.where(diffs == -1)[0] - 1
    lens = ends - starts + 1
    best = int(np.argmax(lens))
    return int(lens[best]), int(starts[best]), int(ends[best])


def detect_plot_box(arr: np.ndarray) -> tuple[int, int, int, int]:
    """Detect 4-spine OR L-shaped (bottom+left only) plot box using longest contiguous spine runs."""
    h, w, _ = arr.shape
    dark = arr.mean(axis=2) < 165.0
    h_runs = [(_longest_run_1d(dark[r, :]), r) for r in range(int(h * 0.03), int(h * 0.97))]
    v_runs = [(_longest_run_1d(dark[:, c]), c) for c in range(int(w * 0.03), int(w * 0.97))]

    h_strong = [(ln, s, e, r) for (ln, s, e), r in h_runs if ln >= w * 0.35]
    v_strong = [(ln, s, e, c) for (ln, s, e), c in v_runs if ln >= h * 0.35]

    y0 = int(h * 0.08)
    y1 = int(h * 0.90)
    x0 = int(w * 0.10)
    x1 = int(w * 0.94)

    if h_strong:
        bot = [t for t in h_strong if t[3] > h * 0.50]
        top = [t for t in h_strong if t[3] < h * 0.45]
        if bot:
            b_best = max(bot, key=lambda t: t[0])
            y1 = b_best[3] - 2
            x0 = max(x0, b_best[1] + 2)
            x1 = min(x1, b_best[2] - 2) if not [t for t in v_strong if t[3] > w * 0.55] else x1
        if top:
            y0 = min(top, key=lambda t: t[3])[3] + 2

    if v_strong:
        left = [t for t in v_strong if t[3] < w * 0.45]
        right = [t for t in v_strong if t[3] > w * 0.55]
        if left:
            l_best = max(left, key=lambda t: t[0])
            x0 = l_best[3] + 2
            if not [t for t in h_strong if t[3] < h * 0.45]:
                y0 = max(y0, l_best[1] + 2)
        if right:
            x1 = max(right, key=lambda t: t[3])[3] - 2

    if (x1 - x0) < w * 0.25 or (y1 - y0) < h * 0.25:
        return int(w * 0.08), int(h * 0.08), int(w * 0.92), int(h * 0.92)
    return max(0, x0), max(0, y0), min(w, x1), min(h, y1)


def map_x(px_abs: float, x0: int, x1: int, x_min: float, x_max: float, x_cal: tuple[float, float, float, float] | None) -> float:
    if x_cal is not None:
        px_a, va, px_b, vb = x_cal
        if abs(px_b - px_a) > 1e-6:
            return va + ((px_abs - px_a) / (px_b - px_a)) * (vb - va)
    return x_min + ((px_abs - x0) / max(1, (x1 - x0) - 1)) * (x_max - x_min)


def map_y(py_abs: float, y0: int, y1: int, y_min: float, y_max: float, y_scale: str, y_cal: tuple[float, float, float, float] | None) -> float:
    if y_cal is not None:
        py_a, va, py_b, vb = y_cal
        if abs(py_b - py_a) > 1e-6:
            t = (py_abs - py_a) / (py_b - py_a)
            if y_scale == "log" and va > 0 and vb > 0:
                return 10.0 ** (math.log10(va) + t * (math.log10(vb) - math.log10(va)))
            if y_scale == "fraction":
                return max(0.0, min(1.0, va + t * (vb - va)))
            return va + t * (vb - va)
    frac = max(0.0, min(1.0, 1.0 - ((py_abs - y0) / max(1, (y1 - y0) - 1))))
    if y_scale == "log" and y_min > 0 and y_max > 0:
        return 10.0 ** (math.log10(y_min) + frac * (math.log10(y_max) - math.log10(y_min)))
    if y_scale == "fraction":
        return frac
    return y_min + frac * (y_max - y_min)


def _rgb_to_hsv_vec(rgb_arr: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    norm = rgb_arr / 255.0
    r, g, b = norm[..., 0], norm[..., 1], norm[..., 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    diff = cmax - cmin
    h = np.zeros_like(cmax)
    nz = diff > 1e-6
    rm, gm, bm = nz & (cmax == r), nz & (cmax == g), nz & (cmax == b)
    h[rm] = ((g[rm] - b[rm]) / diff[rm]) % 6.0
    h[gm] = ((b[gm] - r[gm]) / diff[gm]) + 2.0
    h[bm] = ((r[bm] - g[bm]) / diff[bm]) + 4.0
    return (h / 6.0) % 1.0, np.where(cmax > 1e-6, diff / np.maximum(cmax, 1e-6), 0.0), cmax


def _assign_series_masks(sub: np.ndarray, series_list: list[dict[str, Any]]) -> list[np.ndarray]:
    sat_px = sub.max(axis=2) - sub.min(axis=2)
    val_px = sub.max(axis=2)
    fg = sub.min(axis=2) < 235.0
    fg[((sat_px < 18.0) & (val_px > 140.0) & (val_px < 238.0)).mean(axis=1) > 0.55, :] = False
    fg[:, ((sat_px < 18.0) & (val_px > 140.0) & (val_px < 238.0)).mean(axis=0) > 0.55] = False

    if len(series_list) == 1:
        colored = fg & (sat_px > 25.0)
        return [colored if np.any(colored) else fg]

    px_h, _, _ = _rgb_to_hsv_vec(sub)
    chromatic_fg = fg & (sat_px > 25.0)
    dark_fg = fg & (sat_px <= 25.0) & (val_px < 95.0)
    masks = [np.zeros(sub.shape[:2], dtype=bool) for _ in series_list]
    chrom_idx, achrom_idx, thsv = [], [], []
    for idx, sdef in enumerate(series_list):
        r, g, b = sdef["rgb"] / 255.0
        th, ts, tv = colorsys.rgb_to_hsv(float(r), float(g), float(b))
        thsv.append((th, ts, tv))
        (achrom_idx if (ts < 0.18 and tv < 0.45) else chrom_idx).append(idx)

    for idx in achrom_idx:
        masks[idx] = dark_fg
    if chrom_idx:
        dists = []
        for idx in chrom_idx:
            dh = np.minimum(np.abs(px_h - thsv[idx][0]), 1.0 - np.abs(px_h - thsv[idx][0]))
            rgb_d = np.linalg.norm(sub - series_list[idx]["rgb"], axis=2) / 441.67
            dists.append((dh * 2.5) + (rgb_d * 0.6))
        stack = np.stack(dists, axis=0)
        best_pos = np.argmin(stack, axis=0)
        best_score = np.min(stack, axis=0)
        for pos, idx in enumerate(chrom_idx):
            masks[idx] = chromatic_fg & (best_pos == pos) & (best_score < 0.65)
    return masks


def _extract_continuity_y(ys_idx: np.ndarray, prev_y: float | None) -> float:
    if len(ys_idx) == 1 or prev_y is None:
        return float(np.median(ys_idx))
    splits = np.where(np.diff(ys_idx) > 6)[0] + 1
    clusters = np.split(ys_idx, splits)
    if len(clusters) == 1:
        return float(np.median(clusters[0]))
    return float(np.median(min(clusters, key=lambda c: abs(float(np.median(c)) - prev_y))))


def digitize_image(
    img_path: Path, raw_meta: dict[str, Any], out_dir: Path,
    override_box: tuple[int, int, int, int] | None = None,
    exclude_boxes: list[tuple[int, int, int, int]] | None = None,
    x_cal: tuple[float, float, float, float] | None = None,
    y_cal: tuple[float, float, float, float] | None = None,
    series_rgb: dict[str, np.ndarray] | None = None,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = parse_meta(raw_meta, series_rgb_overrides=series_rgb)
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
    for ex0, ey0, ex1, ey1 in list(exclude_boxes or []):
        sx0, sy0 = max(0, ex0 - x0), max(0, ey0 - y0)
        sx1, sy1 = min(x1 - x0, ex1 - x0), min(y1 - y0, ey1 - y0)
        if sx1 > sx0 and sy1 > sy0:
            sub[sy0:sy1, sx0:sx1] = 255.0

    box_h, box_w, _ = sub.shape
    masks = _assign_series_masks(sub, cfg["series"])
    all_rows, sampled_px = [], []
    fig, ax = plt.subplots(figsize=(6.8, 4.6), dpi=200)
    x_positions = np.unique(np.linspace(0, max(0, box_w - 1), min(120, max(2, box_w))).astype(int))

    for sdef, mask in zip(cfg["series"], masks):
        sname, scol = sdef["name"], sdef["hex"]
        xs_s, ys_s = [], []
        if "bar" in sdef["type"]:
            col_has = mask.sum(axis=0) > max(2, int(box_h * 0.02))
            in_bar, start, bars = False, 0, []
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
                    xv = round(map_x(x0 + mid_x, x0, x1, cfg["x_min"], cfg["x_max"], x_cal), 4)
                    yv = round(map_y(y0 + top_y, y0, y1, cfg["y_min"], cfg["y_max"], cfg["y_scale"], y_cal), 4)
                    xs_s.append(xv); ys_s.append(yv)
                    all_rows.append((sname, xv, yv))
                    sampled_px.append((int(x0 + mid_x), int(y0 + top_y)))
            if xs_s:
                width = (cfg["x_max"] - cfg["x_min"]) / max(4, len(xs_s) * 2.2)
                ax.bar(xs_s, ys_s, width=width, color=scol, label=sname, alpha=0.85)
        else:
            prev_y = None
            for px_rel in x_positions:
                ys_idx = np.where(mask[:, px_rel])[0]
                if len(ys_idx) > 0:
                    py_rel = _extract_continuity_y(ys_idx, prev_y)
                    prev_y = py_rel
                    xv = round(map_x(x0 + px_rel, x0, x1, cfg["x_min"], cfg["x_max"], x_cal), 4)
                    yv = round(map_y(y0 + py_rel, y0, y1, cfg["y_min"], cfg["y_max"], cfg["y_scale"], y_cal), 4)
                    xs_s.append(xv); ys_s.append(yv)
                    all_rows.append((sname, xv, yv))
                    sampled_px.append((int(x0 + px_rel), int(y0 + py_rel)))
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
        ax.set_yscale("log"); ax.set_ylim(cfg["y_min"], cfg["y_max"])
    elif cfg["y_scale"] == "fraction":
        ax.set_ylim(0.0, 1.0)
    else:
        ax.set_ylim(cfg["y_min"], cfg["y_max"])
    if cfg["y_ticks"] and cfg["y_scale"] != "fraction":
        ax.set_yticks(cfg["y_ticks"])
    ax.set_xlabel(cfg["x_label"]); ax.set_ylabel(cfg["y_label"]); ax.set_title(cfg["title"])
    if all_rows:
        ax.legend(frameon=False)
    fig.tight_layout()

    svg_p, png_p, dbg_p = out_dir / "figure.svg", out_dir / "figure_preview.png", out_dir / "debug_overlay.png"
    fig.savefig(svg_p); fig.savefig(png_p, dpi=200); plt.close(fig)

    dbg_im = im.copy()
    draw = ImageDraw.Draw(dbg_im)
    draw.rectangle([x0, y0, x1, y1], outline=(0, 200, 0), width=2)
    for sx, sy in sampled_px[::2]:
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 0, 255))
    dbg_im.save(dbg_p)

    svg_txt = svg_p.read_text(encoding="utf-8")
    editable_ok = ("<text" in svg_txt) and ("data:image/" not in svg_txt) and ("<image" not in svg_txt)
    return {
        "case_id": raw_meta.get("case_id", "digitize-case"),
        "status": "completed",
        "plot_box_px": [x0, y0, x1, y1],
        "points_recovered": len(all_rows),
        "editable_svg_text_confirmed": editable_ok,
        "data_csv": str(csv_p),
        "figure_svg": str(svg_p),
        "artifacts": [{"path": str(csv_p), "kind": "csv"}, {"path": str(svg_p), "kind": "svg"}],
    }


def _parse_cal(s: str) -> tuple[float, float, float, float]:
    p1, p2 = s.split(",")
    px0, v0 = p1.split(":")
    px1, v1 = p2.split(":")
    return float(px0), float(v0), float(px1), float(v1)


def main() -> int:
    ap = argparse.ArgumentParser(description="Curve & Bar Chart Digitizer")
    ap.add_argument("pos_args", nargs="*", help="<image> <meta.json> <out_dir>")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--out-dir", default="/app/output")
    ap.add_argument("--plot-box", default=None)
    ap.add_argument("--exclude-box", action="append", default=[])
    ap.add_argument("--x-cal", default=None)
    ap.add_argument("--y-cal", default=None)
    ap.add_argument("--series-rgb", action="append", default=[])
    args = ap.parse_args()

    ov_box = tuple(int(v) for v in args.plot_box.split(",")) if args.plot_box else None
    ex_boxes = [tuple(int(v) for v in b.split(",")) for b in args.exclude_box]
    xc = _parse_cal(args.x_cal) if args.x_cal else None
    yc = _parse_cal(args.y_cal) if args.y_cal else None
    srgb = {}
    for item in args.series_rgb:
        name, rgb_s = item.split("=", 1)
        srgb[name.strip()] = np.array([float(v) for v in rgb_s.split(",")], dtype=float)

    if len(args.pos_args) == 3:
        img_p, meta_p, out_d = Path(args.pos_args[0]), Path(args.pos_args[1]), Path(args.pos_args[2])
        meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.is_file() else {}
        res = digitize_image(img_p, meta, out_d, override_box=ov_box, exclude_boxes=ex_boxes, x_cal=xc, y_cal=yc, series_rgb=srgb)
        (out_d / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"status": "ok", "points": res["points_recovered"]}))
        return 0

    in_dir = Path(args.input_dir)
    cpath = Path(args.case_json) if args.case_json else (in_dir / "meta.json" if (in_dir / "meta.json").is_file() else in_dir / "case.json")
    meta = json.loads(cpath.read_text(encoding="utf-8")) if cpath.is_file() else {}
    out_dir = Path(args.out).parent if args.out else Path(args.out_dir)
    imgs = sorted(list(in_dir.rglob("*.png")) + list(in_dir.rglob("*.jpg")) + list(in_dir.rglob("*.jpeg")))
    res = digitize_image(imgs[0], meta, out_dir, override_box=ov_box, exclude_boxes=ex_boxes, x_cal=xc, y_cal=yc, series_rgb=srgb) if imgs else {"status": "no_image", "points_recovered": 0}
    (Path(args.out) if args.out else out_dir / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
