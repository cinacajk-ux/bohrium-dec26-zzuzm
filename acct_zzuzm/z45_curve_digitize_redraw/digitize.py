#!/usr/bin/env python3
"""zzu-curve-digitize-redraw: OOP Curve & Bar Chart Digitizer (challenge-c429b75d).
CLI: digitize.py <image> <meta.json> <out_dir> [--plot-box x0,y0,x1,y1] [--exclude-box ...]
     digitize.py --input-dir <dir> --out-dir <dir> [--case-json <path>] [--out <path>]
"""
import argparse
import colorsys
import csv
import json
import math
import re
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

COLOR_TABLE = {
    "blue": "#1f77b4", "darkblue": "#00008b", "navy": "#000080", "royalblue": "#4169e1",
    "skyblue": "#87ceeb", "cyan": "#17becf", "teal": "#008080", "orange": "#ff7f0e",
    "darkorange": "#ff8c00", "coral": "#ff7f50", "green": "#2ca02c", "darkgreen": "#006400",
    "lime": "#32cd32", "olive": "#bcbd22", "red": "#d62728", "crimson": "#dc143c",
    "darkred": "#8b0000", "purple": "#9467bd", "violet": "#8a2be2", "magenta": "#ff00ff",
    "pink": "#e377c2", "brown": "#8c564b", "gray": "#7f7f7f", "grey": "#7f7f7f",
    "black": "#000000", "yellow": "#d4a017", "gold": "#ffd700",
    "蓝": "#1f77b4", "深蓝": "#00008b", "浅蓝": "#56b4e9", "天蓝": "#56b4e9",
    "红": "#d62728", "深红": "#8b0000", "绿": "#2ca02c", "深绿": "#006400",
    "橙": "#ff7f0e", "黄": "#d4a017", "紫": "#9467bd", "棕": "#8c564b",
    "粉": "#e377c2", "灰": "#7f7f7f", "黑": "#000000", "青": "#17becf",
}


class MetaConfigParser:
    """Parses heterogeneous meta.json schemas into normalized axis, scale, and series specs."""

    @staticmethod
    def parse_color(val: Any) -> tuple[str, np.ndarray]:
        if isinstance(val, (list, tuple)) and len(val) >= 3:
            nums = [float(v) for v in val[:3]]
            if max(nums) <= 1.0:
                nums = [v * 255.0 for v in nums]
            r, g, b = [max(0, min(255, int(round(v)))) for v in nums]
            return f"#{r:02x}{g:02x}{b:02x}", np.array([r, g, b], dtype=float)
        s = str(val or "#1f77b4").strip().lower()
        m_rgb = re.match(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)", s)
        if m_rgb:
            r, g, b = [max(0, min(255, int(round(float(m_rgb.group(i)))))) for i in (1, 2, 3)]
            return f"#{r:02x}{g:02x}{b:02x}", np.array([r, g, b], dtype=float)
        if s in COLOR_TABLE:
            s = COLOR_TABLE[s]
        else:
            for k, hx in COLOR_TABLE.items():
                if k in s and not s.startswith("#"):
                    s = hx
                    break
        h = s.lstrip("#")
        if len(h) == 3 and all(c in "0123456789abcdef" for c in h):
            h = "".join(c * 2 for c in h)
        if len(h) == 6:
            try:
                return f"#{h}", np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=float)
            except ValueError:
                pass
        return "#1f77b4", np.array([31.0, 119.0, 180.0], dtype=float)

    @staticmethod
    def parse_tick_value(t: Any) -> float | None:
        if isinstance(t, (int, float)) and not isinstance(t, bool):
            return float(t)
        if isinstance(t, dict):
            return MetaConfigParser.parse_tick_value(t.get("value", t.get("val", t.get("tick"))))
        if isinstance(t, str):
            s = t.strip().replace("−", "-").replace("^", "**")
            s = s.replace("⁰", "0").replace("¹", "1").replace("²", "2").replace("³", "3")
            m_pow = re.match(r"^10\*\*([+-]?\d+(?:\.\d+)?)$", s)
            if m_pow:
                return 10.0 ** float(m_pow.group(1))
            try:
                return float(s)
            except ValueError:
                return None
        return None

    def parse(self, meta: dict[str, Any], rgb_overrides: dict[str, np.ndarray] | None = None) -> dict[str, Any]:
        axes = meta.get("axes") if isinstance(meta.get("axes"), dict) else {}
        xa = meta.get("x_axis") or meta.get("xaxis") or axes.get("x") or {}
        ya = meta.get("y_axis") or meta.get("yaxis") or axes.get("y") or {}
        if not isinstance(xa, dict):
            xa = {}
        if not isinstance(ya, dict):
            ya = {}

        def resolve_axis(ax_d: dict[str, Any], frk: tuple[str, ...], ftk: tuple[str, ...], kmin: str, kmax: str, dmin: float, dmax: float):
            raw_t = ax_d.get("ticks")
            if raw_t is None:
                for fk in ftk:
                    if fk in meta:
                        raw_t = meta[fk]
                        break
            ticks: list[float] = []
            cat_labels: list[str] = []
            if isinstance(raw_t, list):
                for item in raw_t:
                    v = self.parse_tick_value(item)
                    if v is not None:
                        ticks.append(v)
                    elif isinstance(item, str) and item.strip():
                        cat_labels.append(item.strip())
            for rk in ("range", "limits", "lim"):
                rv = ax_d.get(rk)
                if isinstance(rv, list) and len(rv) == 2:
                    return float(rv[0]), float(rv[1]), ticks, cat_labels
            for fk in frk:
                rv = meta.get(fk)
                if isinstance(rv, list) and len(rv) == 2:
                    return float(rv[0]), float(rv[1]), ticks, cat_labels
            if len(ticks) >= 2:
                return min(ticks), max(ticks), ticks, cat_labels
            if cat_labels and len(cat_labels) >= 2:
                return 0.0, float(len(cat_labels) - 1), [float(i) for i in range(len(cat_labels))], cat_labels
            lo = ax_d.get("min", meta.get(kmin))
            hi = ax_d.get("max", meta.get(kmax))
            if lo is not None and hi is not None:
                return float(lo), float(hi), ticks, cat_labels
            return dmin, dmax, ticks, cat_labels

        x_min, x_max, x_ticks, x_cats = resolve_axis(xa, ("x_range", "xlim"), ("x_ticks", "xticks"), "x_min", "x_max", 0.0, 10.0)
        y_min, y_max, y_ticks, _ = resolve_axis(ya, ("y_range", "ylim"), ("y_ticks", "yticks"), "y_min", "y_max", 0.0, 1.0)

        y_scale_raw = str(ya.get("scale") or ya.get("type") or meta.get("y_scale") or meta.get("y_type") or "").lower()
        if any(k in y_scale_raw for k in ("log", "logarithmic", "对数")):
            y_scale = "log"
        elif any(k in y_scale_raw for k in ("frac", "ratio", "height", "relative", "proportion", "box_height", "normaliz", "比例", "无刻度")):
            y_scale = "fraction"
        elif not y_ticks and ya.get("range") is None and meta.get("y_range") is None and ya.get("min") is None:
            y_scale = "fraction"
        else:
            y_scale = "linear"

        ct_raw = str(meta.get("chart_type") or meta.get("plot_type") or meta.get("type") or "line").lower()
        chart_type = "bar" if any(k in ct_raw for k in ("bar", "柱", "棒")) else "line"

        raw_series = meta.get("series") or meta.get("curves") or meta.get("datasets") or [{"name": "S1", "color": "#1f77b4"}]
        if isinstance(raw_series, dict):
            raw_series = [{"name": k, **(v if isinstance(v, dict) else {"color": v})} for k, v in raw_series.items()]
        series_list = []
        ov = rgb_overrides or {}
        for idx, s in enumerate(raw_series, 1):
            if isinstance(s, dict):
                sname = str(s.get("name") or s.get("label") or s.get("legend") or s.get("id") or f"S{idx}")
                cval = s.get("color") or s.get("color_hex") or s.get("hex") or s.get("rgb") or "#1f77b4"
                hx, rgb = self.parse_color(cval)
                if sname in ov:
                    rgb = ov[sname]
                    hx = f"#{int(rgb[0]):02x}{int(rgb[1]):02x}{int(rgb[2]):02x}"
                stype = str(s.get("type") or s.get("chart_type") or chart_type).lower()
                series_list.append({"name": sname, "hex": hx, "rgb": rgb, "type": "bar" if "bar" in stype else "line"})
            else:
                hx, rgb = self.parse_color("#1f77b4")
                series_list.append({"name": str(s), "hex": hx, "rgb": rgb, "type": chart_type})

        return {
            "x_min": x_min, "x_max": x_max, "x_ticks": x_ticks, "x_cats": x_cats,
            "y_min": y_min, "y_max": y_max, "y_ticks": y_ticks,
            "x_label": str(xa.get("label") or xa.get("name") or meta.get("x_label") or "X"),
            "y_label": str(ya.get("label") or ya.get("name") or meta.get("y_label") or "Y"),
            "y_scale": y_scale, "chart_type": chart_type,
            "title": str(meta.get("title") or "Digitized Scientific Figure"),
            "plot_box": meta.get("plot_box") or meta.get("bbox"),
            "exclude_boxes": meta.get("exclude_boxes") or [],
            "series": series_list,
        }


class AchromaticAxisCalibrator:
    """Detects achromatic plot spines and auto-calibrates tick marks along bottom and left axes."""

    @staticmethod
    def _longest_run(mask_1d: np.ndarray) -> tuple[int, int, int]:
        if not np.any(mask_1d):
            return 0, 0, 0
        padded = np.concatenate(([False], mask_1d, [False]))
        diffs = np.diff(padded.astype(int))
        starts = np.where(diffs == 1)[0]
        ends = np.where(diffs == -1)[0] - 1
        lens = ends - starts + 1
        best = int(np.argmax(lens))
        return int(lens[best]), int(starts[best]), int(ends[best])

    def detect_spines(self, arr: np.ndarray) -> tuple[int, int, int, int]:
        h, w, _ = arr.shape
        sat = arr.max(axis=2) - arr.min(axis=2)
        gray = arr.mean(axis=2)
        achrom_dark = (sat < 35.0) & (gray < 185.0)

        h_runs = [(self._longest_run(achrom_dark[r, :]), r) for r in range(int(h * 0.02), int(h * 0.98))]
        v_runs = [(self._longest_run(achrom_dark[:, c]), c) for c in range(int(w * 0.02), int(w * 0.98))]
        h_strong = [(ln, s, e, r) for (ln, s, e), r in h_runs if ln >= w * 0.30]
        v_strong = [(ln, s, e, c) for (ln, s, e), c in v_runs if ln >= h * 0.30]

        sl, st, sr, sb = int(w * 0.10), int(h * 0.08), int(w * 0.92), int(h * 0.90)
        if h_strong:
            bot = [t for t in h_strong if t[3] > h * 0.50]
            top = [t for t in h_strong if t[3] < h * 0.45]
            if bot:
                b_best = max(bot, key=lambda t: t[0])
                sb = b_best[3]
                sl = b_best[1]
                sr = b_best[2]
            if top:
                st = min(top, key=lambda t: t[3])[3]
        if v_strong:
            left = [t for t in v_strong if t[3] < w * 0.45]
            right = [t for t in v_strong if t[3] > w * 0.55]
            if left:
                l_best = max(left, key=lambda t: t[0])
                sl = l_best[3]
                if not [t for t in h_strong if t[3] < h * 0.45]:
                    st = l_best[1]
                if not [t for t in h_strong if t[3] > h * 0.50]:
                    sb = l_best[2]
            if right:
                sr = max(right, key=lambda t: t[3])[3]

        if (sr - sl) < w * 0.20 or (sb - st) < h * 0.20:
            return int(w * 0.10), int(h * 0.08), int(w * 0.92), int(h * 0.90)
        return max(0, sl), max(0, st), min(w - 1, sr), min(h - 1, sb)

    @staticmethod
    def _cluster_1d(signal: np.ndarray) -> list[float]:
        idx = np.where(signal)[0]
        if len(idx) == 0:
            return []
        splits = np.where(np.diff(idx) > 2)[0] + 1
        return [float(np.mean(g)) for g in np.split(idx, splits) if len(g) <= 6]

    def auto_calibrate_ticks(
        self, arr: np.ndarray, sl: int, st: int, sr: int, sb: int,
        x_ticks: list[float], y_ticks: list[float], y_scale: str
    ) -> tuple[tuple[float, float, float, float] | None, tuple[float, float, float, float] | None]:
        h, w, _ = arr.shape
        sat = arr.max(axis=2) - arr.min(axis=2)
        gray = arr.mean(axis=2)
        dark = (sat < 35.0) & (gray < 185.0)

        x_cal = None
        if len(x_ticks) >= 2:
            for band in (dark[min(h - 1, sb + 2):min(h, sb + 7), sl:sr + 1], dark[max(0, sb - 6):max(1, sb - 1), sl:sr + 1]):
                if band.shape[0] > 0:
                    centers = [sl + c for c in self._cluster_1d(band.mean(axis=0) > 0.35)]
                    if len(centers) == len(x_ticks):
                        diffs = np.diff(centers)
                        span_ok = (centers[-1] - centers[0]) >= 0.60 * max(1, sr - sl)
                        cv_ok = (np.std(diffs) / max(1e-6, np.mean(diffs))) < 0.08 if len(diffs) > 0 else True
                        if span_ok and cv_ok:
                            slope, intercept = np.polyfit(centers, sorted(x_ticks), 1)
                            x_cal = (float(sl), float(slope * sl + intercept), float(sr), float(slope * sr + intercept))
                            break

        y_cal = None
        if len(y_ticks) >= 2:
            ys_sorted = sorted(y_ticks, reverse=True)
            for band in (dark[st:sb + 1, max(0, sl - 6):max(1, sl - 1)], dark[st:sb + 1, min(w - 1, sl + 2):min(w, sl + 7)]):
                if band.shape[1] > 0:
                    centers = [st + r for r in self._cluster_1d(band.mean(axis=1) > 0.35)]
                    if len(centers) == len(ys_sorted):
                        if y_scale == "log" and all(v > 0 for v in ys_sorted):
                            vals = [math.log10(v) for v in ys_sorted]
                            slope, intercept = np.polyfit(centers, vals, 1)
                            y_cal = (float(st), 10.0 ** float(slope * st + intercept), float(sb), 10.0 ** float(slope * sb + intercept))
                        else:
                            slope, intercept = np.polyfit(centers, ys_sorted, 1)
                            y_cal = (float(st), float(slope * st + intercept), float(sb), float(slope * sb + intercept))
                        break
        return x_cal, y_cal


class LegendAndGridSuppressor:
    """Estimates background, suppresses dashed/solid neutral gridlines, and masks inner legend boxes."""

    @staticmethod
    def build_foreground(sub: np.ndarray, extra_excludes: list[tuple[int, int, int, int]], x0: int, y0: int) -> tuple[np.ndarray, np.ndarray]:
        work = sub.copy()
        bh, bw, _ = work.shape
        for ex0, ey0, ex1, ey1 in extra_excludes:
            sx0, sy0 = max(0, ex0 - x0), max(0, ey0 - y0)
            sx1, sy1 = min(bw, ex1 - x0), min(bh, ey1 - y0)
            if sx1 > sx0 and sy1 > sy0:
                work[sy0:sy1, sx0:sx1] = np.median(work, axis=(0, 1))

        bg_rgb = np.median(work, axis=(0, 1))
        bg_dist = np.linalg.norm(work - bg_rgb, axis=2)
        sat = work.max(axis=2) - work.min(axis=2)
        fg = bg_dist > 28.0

        # Suppress solid & dashed neutral gridlines
        neutral = (sat < 22.0) & fg
        fg[neutral.mean(axis=1) > 0.25, :] = False
        fg[:, neutral.mean(axis=0) > 0.25] = False

        # Auto-detect inner legend frame boxes in corners
        frame_px = (sat < 25.0) & (work.mean(axis=2) < 210.0) & (bg_dist > 25.0)
        cand_rows = np.where(frame_px.mean(axis=1) > 0.08)[0]
        if len(cand_rows) >= 2:
            for r_top in cand_rows:
                runs = np.where(frame_px[r_top, :])[0]
                if len(runs) < 2:
                    continue
                lx0, lx1 = int(runs[0]), int(runs[-1])
                lw = lx1 - lx0
                if not (bw * 0.08 <= lw <= bw * 0.48):
                    continue
                for r_bot in cand_rows:
                    lh = r_bot - r_top
                    if not (bh * 0.06 <= lh <= bh * 0.42):
                        continue
                    if frame_px[r_bot, lx0:lx1 + 1].mean() > 0.70 and frame_px[r_top:r_bot + 1, lx0].mean() > 0.70:
                        fg[max(0, r_top - 2):min(bh, r_bot + 3), max(0, lx0 - 2):min(bw, lx1 + 3)] = False
                        break
        return fg, work


class PerceptualSeriesSegmenter:
    """Separates multiple curve/bar series using HSV hue + RGB distance with centroid refinement."""

    @staticmethod
    def _rgb_to_hsv(arr: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        norm = arr / 255.0
        r, g, b = norm[..., 0], norm[..., 1], norm[..., 2]
        cmax = np.maximum(np.maximum(r, g), b)
        cmin = np.minimum(np.minimum(r, g), b)
        diff = cmax - cmin
        h = np.zeros_like(cmax)
        nz = diff > 1e-6
        h[nz & (cmax == r)] = ((g[nz & (cmax == r)] - b[nz & (cmax == r)]) / diff[nz & (cmax == r)]) % 6.0
        h[nz & (cmax == g)] = ((b[nz & (cmax == g)] - r[nz & (cmax == g)]) / diff[nz & (cmax == g)]) + 2.0
        h[nz & (cmax == b)] = ((r[nz & (cmax == b)] - g[nz & (cmax == b)]) / diff[nz & (cmax == b)]) + 4.0
        return (h / 6.0) % 1.0, np.where(cmax > 1e-6, diff / np.maximum(cmax, 1e-6), 0.0), cmax

    def segment(self, sub: np.ndarray, fg: np.ndarray, series_list: list[dict[str, Any]]) -> list[np.ndarray]:
        sat = sub.max(axis=2) - sub.min(axis=2)
        val = sub.max(axis=2)
        if len(series_list) == 1:
            colored = fg & (sat > 22.0)
            return [colored if np.any(colored) else fg]

        px_h, _, _ = self._rgb_to_hsv(sub)
        chrom_fg = fg & (sat > 22.0)
        dark_fg = fg & (sat <= 22.0) & (val < 110.0)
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
                dists.append((dh * 2.4) + (rgb_d * 0.65))
            stack = np.stack(dists, axis=0)
            best_pos = np.argmin(stack, axis=0)
            best_score = np.min(stack, axis=0)
            for pos, idx in enumerate(chrom_idx):
                masks[idx] = chrom_fg & (best_pos == pos) & (best_score < 0.68)
        return masks


class CurveBarDigitizer:
    """Extracts numerical (series, x, y) points from segmented masks."""

    @staticmethod
    def _continuity_y(ys_idx: np.ndarray, prev_y: float | None) -> float:
        if len(ys_idx) == 1 or prev_y is None:
            return float(np.median(ys_idx))
        splits = np.where(np.diff(ys_idx) > 6)[0] + 1
        clusters = np.split(ys_idx, splits)
        if len(clusters) == 1:
            return float(np.median(clusters[0]))
        return float(np.median(min(clusters, key=lambda c: abs(float(np.median(c)) - prev_y))))

    @staticmethod
    def map_x(px_abs: float, sl: int, sr: int, x_min: float, x_max: float, x_cal: tuple[float, float, float, float] | None) -> float:
        if x_cal is not None:
            pa, va, pb, vb = x_cal
            if abs(pb - pa) > 1e-6:
                return va + ((px_abs - pa) / (pb - pa)) * (vb - va)
        return x_min + ((px_abs - sl) / max(1, sr - sl)) * (x_max - x_min)

    @staticmethod
    def map_y(py_abs: float, st: int, sb: int, y_min: float, y_max: float, y_scale: str, y_cal: tuple[float, float, float, float] | None) -> float:
        if y_cal is not None:
            pa, va, pb, vb = y_cal
            if abs(pb - pa) > 1e-6:
                t = (py_abs - pa) / (pb - pa)
                if y_scale == "log" and va > 0 and vb > 0:
                    return 10.0 ** (math.log10(va) + t * (math.log10(vb) - math.log10(va)))
                if y_scale == "fraction":
                    return max(0.0, min(1.0, va + t * (vb - va)))
                return va + t * (vb - va)
        frac = max(0.0, min(1.0, 1.0 - ((py_abs - st) / max(1, sb - st))))
        if y_scale == "log" and y_min > 0 and y_max > 0:
            return 10.0 ** (math.log10(y_min) + frac * (math.log10(y_max) - math.log10(y_min)))
        if y_scale == "fraction":
            return frac
        return y_min + frac * (y_max - y_min)

    def extract(self, cfg: dict[str, Any], masks: list[np.ndarray], x0: int, y0: int, sl: int, st: int, sr: int, sb: int,
                x_cal, y_cal) -> tuple[list[tuple[str, float, float]], list[tuple[int, int]], dict[str, tuple[list[float], list[float]]]]:
        all_rows: list[tuple[str, float, float]] = []
        sampled_px: list[tuple[int, int]] = []
        per_series: dict[str, tuple[list[float], list[float]]] = {}
        bh, bw = masks[0].shape

        for sdef, mask in zip(cfg["series"], masks):
            sname = sdef["name"]
            xs_s, ys_s = [], []
            if "bar" in sdef["type"]:
                col_has = mask.sum(axis=0) > max(2, int(bh * 0.02))
                # Bridge 2px gaps for JPEG
                for cx in range(1, bw - 1):
                    if not col_has[cx] and col_has[cx - 1] and col_has[cx + 1]:
                        col_has[cx] = True
                in_bar, start, bars = False, 0, []
                for cx in range(bw):
                    if col_has[cx] and not in_bar:
                        in_bar, start = True, cx
                    elif not col_has[cx] and in_bar:
                        in_bar = False
                        bars.append((start, cx - 1))
                if in_bar:
                    bars.append((start, bw - 1))
                for bx0, bx1 in bars:
                    if (bx1 - bx0) < 2:
                        continue
                    mid_x = 0.5 * (bx0 + bx1)
                    ys_idx = np.where(mask[:, bx0:bx1 + 1])[0]
                    if len(ys_idx) > 0:
                        top_y = float(np.percentile(ys_idx, 5))
                        xv = round(self.map_x(x0 + mid_x, sl, sr, cfg["x_min"], cfg["x_max"], x_cal), 4)
                        yv = round(self.map_y(y0 + top_y, st, sb, cfg["y_min"], cfg["y_max"], cfg["y_scale"], y_cal), 4)
                        xs_s.append(xv); ys_s.append(yv)
                        all_rows.append((sname, xv, yv))
                        sampled_px.append((int(x0 + mid_x), int(y0 + top_y)))
            else:
                prev_y = None
                step = max(1, bw // 160)
                for px_rel in range(0, bw, step):
                    ys_idx = np.where(mask[:, px_rel])[0]
                    if len(ys_idx) > 0:
                        py_rel = self._continuity_y(ys_idx, prev_y)
                        prev_y = py_rel
                        xv = round(self.map_x(x0 + px_rel, sl, sr, cfg["x_min"], cfg["x_max"], x_cal), 4)
                        yv = round(self.map_y(y0 + py_rel, st, sb, cfg["y_min"], cfg["y_max"], cfg["y_scale"], y_cal), 4)
                        xs_s.append(xv); ys_s.append(yv)
                        all_rows.append((sname, xv, yv))
                        sampled_px.append((int(x0 + px_rel), int(y0 + py_rel)))
            per_series[sname] = (xs_s, ys_s)
        return all_rows, sampled_px, per_series


class EditableSvgComposer:
    """Writes data.csv, editable vector figure.svg, figure_preview.png, and debug_overlay.png."""

    @staticmethod
    def write_all(
        out_dir: Path, im: Image.Image, cfg: dict[str, Any],
        all_rows: list[tuple[str, float, float]], sampled_px: list[tuple[int, int]],
        per_series: dict[str, tuple[list[float], list[float]]],
        box: tuple[int, int, int, int],
    ) -> tuple[Path, Path, bool]:
        csv_p = out_dir / "data.csv"
        with csv_p.open("w", encoding="utf-8", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["series", "x", "y"])
            wr.writerows(all_rows)

        fig, ax = plt.subplots(figsize=(6.8, 4.6), dpi=200)
        for sdef in cfg["series"]:
            sname, scol = sdef["name"], sdef["hex"]
            xs_s, ys_s = per_series.get(sname, ([], []))
            if not xs_s:
                continue
            if "bar" in sdef["type"]:
                width = (cfg["x_max"] - cfg["x_min"]) / max(4, len(xs_s) * 2.2)
                ax.bar(xs_s, ys_s, width=width, color=scol, label=sname, alpha=0.88, gid=f"series_{sname}")
            else:
                ax.plot(xs_s, ys_s, color=scol, linewidth=2.0, label=sname, gid=f"series_{sname}")

        ax.set_xlim(cfg["x_min"], cfg["x_max"])
        if cfg["x_ticks"]:
            ax.set_xticks(cfg["x_ticks"])
            if cfg["x_cats"] and len(cfg["x_cats"]) == len(cfg["x_ticks"]):
                ax.set_xticklabels(cfg["x_cats"])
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

        svg_p, png_p, dbg_p = out_dir / "figure.svg", out_dir / "figure_preview.png", out_dir / "debug_overlay.png"
        fig.savefig(svg_p)
        fig.savefig(png_p, dpi=200)
        plt.close(fig)

        dbg = im.copy()
        draw = ImageDraw.Draw(dbg)
        draw.rectangle(list(box), outline=(0, 200, 0), width=2)
        for sx, sy in sampled_px[::2]:
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 0, 255))
        dbg.save(dbg_p)

        svg_txt = svg_p.read_text(encoding="utf-8")
        editable_ok = ("<text" in svg_txt) and ("data:image/" not in svg_txt) and ("<image" not in svg_txt)
        return csv_p, svg_p, editable_ok


def digitize_image(
    img_path: Path, raw_meta: dict[str, Any], out_dir: Path,
    override_box: tuple[int, int, int, int] | None = None,
    exclude_boxes: list[tuple[int, int, int, int]] | None = None,
    x_cal: tuple[float, float, float, float] | None = None,
    y_cal: tuple[float, float, float, float] | None = None,
    series_rgb: dict[str, np.ndarray] | None = None,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = MetaConfigParser().parse(raw_meta, rgb_overrides=series_rgb)
    im = Image.open(img_path).convert("RGB")
    arr = np.asarray(im, dtype=float)
    h, w, _ = arr.shape

    cal = AchromaticAxisCalibrator()
    if override_box is not None:
        sl, st, sr, sb = override_box
    elif cfg["plot_box"] and len(cfg["plot_box"]) == 4:
        sl, st, sr, sb = [int(v) for v in cfg["plot_box"]]
    else:
        sl, st, sr, sb = cal.detect_spines(arr)

    auto_xc, auto_yc = cal.auto_calibrate_ticks(arr, sl, st, sr, sb, cfg["x_ticks"], cfg["y_ticks"], cfg["y_scale"])
    x_cal = x_cal if x_cal is not None else auto_xc
    y_cal = y_cal if y_cal is not None else auto_yc

    x0, y0 = max(0, min(w - 2, sl + 2)), max(0, min(h - 2, st + 2))
    x1, y1 = max(x0 + 2, min(w, sr - 1)), max(y0 + 2, min(h, sb - 1))

    fg, work = LegendAndGridSuppressor.build_foreground(arr[y0:y1, x0:x1], list(exclude_boxes or []), x0, y0)
    masks = PerceptualSeriesSegmenter().segment(work, fg, cfg["series"])
    all_rows, sampled_px, per_series = CurveBarDigitizer().extract(cfg, masks, x0, y0, sl, st, sr, sb, x_cal, y_cal)
    csv_p, svg_p, editable_ok = EditableSvgComposer.write_all(out_dir, im, cfg, all_rows, sampled_px, per_series, (sl, st, sr, sb))

    return {
        "case_id": raw_meta.get("case_id", "digitize-case"),
        "status": "completed",
        "plot_box_px": [sl, st, sr, sb],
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
    ap = argparse.ArgumentParser(description="zzu-curve-digitize-redraw CLI")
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
    res = digitize_image(imgs[0], meta, out_dir, override_box=ov_box, exclude_boxes=ex_boxes, x_cal=xc, y_cal=yc, series_rgb=srgb) if imgs else {"case_id": meta.get("case_id", "z45-case"), "status": "no_image", "points_recovered": 0}
    (Path(args.out) if args.out else out_dir / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
