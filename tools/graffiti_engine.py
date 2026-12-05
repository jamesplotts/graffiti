"""High-craft procedural graffiti & railcar folk-art rendering engine.

All rendering happens at 2x supersampling with custom-authored graffiti letterforms
(inflated bubble throwies, angular wildstyle bars, tall compressed house-paint rollers,
wild calligraphic handstyle tags), realistic spray-paint mist/splatter/drips, Markal
wax-chalk oil-stick grain, dry-roller stipple, chrome horizon reflections, and 3D block
extrusions.
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

# ---------------------------------------------------------------------------
# Color & Gradient Helpers
# ---------------------------------------------------------------------------

def lerp_color(c1, c2, t):
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))


def make_vertical_gradient(w, h, stops):
    """stops: list of (pos 0..1, (r,g,b)). Returns RGB numpy array (h, w, 3) uint8."""
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)
    out = np.zeros((h, 3), dtype=np.float32)
    stops = sorted(stops, key=lambda s: s[0])
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        m = (ys >= p0) & (ys <= p1)
        if not np.any(m):
            continue
        t = (ys[m] - p0) / max(p1 - p0, 1e-6)
        for ch in range(3):
            out[m, ch] = c0[ch] + (c1[ch] - c0[ch]) * t
    out[ys < stops[0][0]] = stops[0][1]
    out[ys > stops[-1][0]] = stops[-1][1]
    img = np.broadcast_to(out[:, None, :], (h, w, 3)).copy()
    return np.clip(img, 0, 255).astype(np.uint8)


def make_chrome_gradient(w, h, tint=(210, 225, 240), warm=(145, 130, 120), rng=None):
    """Classic metallic freight-chrome horizon reflection gradient with subtle spray grain."""
    stops = [
        (0.00, (245, 250, 255)),
        (0.28, tint),
        (0.46, (255, 255, 255)),
        (0.51, (48, 54, 66)),
        (0.57, (85, 92, 106)),
        (0.76, warm),
        (0.92, (215, 220, 228)),
        (1.00, (125, 132, 145)),
    ]
    arr = make_vertical_gradient(w, h, stops).astype(np.float32)
    # Slight wavy horizon wobble so it feels spray-painted rather than Photoshop-linear
    xs = np.linspace(0, 6.28 * 2.5, w, dtype=np.float32)
    shift = (np.sin(xs) * (h * 0.025) + np.cos(xs * 2.3) * (h * 0.012)).astype(np.int32)
    for x in range(w):
        arr[:, x, :] = np.roll(arr[:, x, :], shift[x], axis=0)
    if rng is not None:
        noise = rng.normal(0, 8.0, (h, w, 1)).astype(np.float32)
        arr = np.clip(arr + noise, 0, 255)
    return arr.astype(np.uint8)


def apply_fill_pattern(rgb_arr, pattern, rng, accent=(255, 255, 255)):
    """Overlay authentic graffiti fill textures: bubbles, cracks, stripes, stars, halftone, speckle."""
    h, w, _ = rgb_arr.shape
    im = Image.fromarray(rgb_arr, "RGB").convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    ac = (*accent[:3], 150)
    if pattern == "bubbles":
        for _ in range(max(18, w // 45)):
            r = int(rng.integers(max(8, h // 26), max(16, h // 10)))
            cx, cy = int(rng.integers(0, w)), int(rng.integers(0, h))
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*accent[:3], 185), width=max(2, h // 120))
            dr.ellipse([cx - r // 2, cy - r // 2, cx - r // 5, cy - r // 5], fill=(255, 255, 255, 175))
    elif pattern == "stripes":
        step = max(24, h // 10)
        for x in range(-h, w + h, step):
            dr.line([(x, 0), (x + h // 2, h)], fill=(*accent[:3], 95), width=max(4, step // 4))
    elif pattern == "cracks":
        for _ in range(max(12, w // 70)):
            x, y = int(rng.integers(0, w)), int(rng.integers(0, h))
            pts = [(x, y)]
            for _ in range(int(rng.integers(4, 9))):
                x += int(rng.integers(-h // 10, h // 10))
                y += int(rng.integers(-h // 10, h // 10))
                pts.append((x, y))
            dr.line(pts, fill=(15, 15, 20, 170), width=max(2, h // 150))
            dr.line([(px + 2, py + 2) for px, py in pts], fill=(255, 255, 255, 110), width=max(1, h // 220))
    elif pattern == "stars":
        for _ in range(max(22, w // 38)):
            cx, cy = int(rng.integers(0, w)), int(rng.integers(0, h))
            r = int(rng.integers(max(5, h // 45), max(12, h // 18)))
            draw_sparkle(dr, cx, cy, r, (*accent[:3], 220))
    elif pattern == "hazard":
        step = max(36, h // 6)
        for x in range(-h, w + h, step):
            dr.polygon([(x, 0), (x + step // 2, 0), (x - h // 2 + step // 2, h), (x - h // 2, h)], fill=(20, 20, 24, 150))
    elif pattern == "speckle":
        n = max(500, (w * h) // 450)
        xs = rng.integers(0, w, n)
        ys = rng.integers(0, h, n)
        arr = np.asarray(im).copy()
        for k in range(3):
            arr[ys, xs, k] = np.clip(arr[ys, xs, k] * 0.4 + accent[k] * 0.6, 0, 255)
        return arr[:, :, :3]
    im = Image.alpha_composite(im, ov)
    return np.asarray(im.convert("RGB"))


# ---------------------------------------------------------------------------
# Spray, Drip, Sparkle, Chalk & Roller Effects
# ---------------------------------------------------------------------------

def draw_sparkle(dr, cx, cy, r, color=(255, 255, 255, 255)):
    """Sharp 4-point graffiti shine star."""
    inner = max(2, r * 0.2)
    pts = [
        (cx, cy - r), (cx + inner, cy - inner),
        (cx + r, cy), (cx + inner, cy + inner),
        (cx, cy + r), (cx - inner, cy + inner),
        (cx - r, cy), (cx - inner, cy - inner),
    ]
    dr.polygon(pts, fill=color)


def add_paint_drips(rgba: Image.Image, color, rng, count=14, min_len=24, max_len=110, width=5, source_mask=None):
    """Add authentic gravity spray-paint drips hanging from painted lower edges."""
    w, h = rgba.size
    if source_mask is None:
        alpha = np.asarray(rgba)[:, :, 3]
    else:
        alpha = source_mask
    # Find lower edges of opaque paint
    opaque = alpha > 160
    lower_edges = opaque[:-1, :] & (~opaque[1:, :])
    ys, xs = np.where(lower_edges)
    if len(xs) == 0:
        return rgba
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    col = (*color[:3], color[3] if len(color) > 3 else 235)
    idxs = rng.choice(len(xs), size=min(count, len(xs)), replace=False)
    for idx in idxs:
        x = int(xs[idx])
        y = int(ys[idx])
        if y > h - 18:
            continue
        length = int(rng.integers(min_len, max_len))
        length = min(length, h - y - 6)
        if length < 10:
            continue
        w0 = max(2, int(width * rng.uniform(0.7, 1.35)))
        # Slight wiggle down + teardrop bulb at bottom
        cx = x
        for step in range(0, length, 4):
            t = step / max(length, 1)
            r = max(1.2, w0 * (0.55 - 0.25 * t))
            if step > length - w0 * 2.2:
                r = w0 * 0.62
            cx += rng.uniform(-0.35, 0.35)
            dr.ellipse([cx - r, y + step - r, cx + r, y + step + r], fill=col)
    return Image.alpha_composite(rgba, ov)


def add_spray_splatter(rgba: Image.Image, color, rng, center_mask=None, count=140, spread=28):
    """Add fine spray-can overspray dots & splatters around the piece."""
    w, h = rgba.size
    alpha = np.asarray(rgba)[:, :, 3] if center_mask is None else center_mask
    ys, xs = np.where(alpha > 140)
    if len(xs) == 0:
        return rgba
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    idxs = rng.integers(0, len(xs), size=count)
    for idx in idxs:
        x = int(xs[idx] + rng.normal(0, spread))
        y = int(ys[idx] + rng.normal(0, spread))
        if 2 <= x < w - 2 and 2 <= y < h - 2:
            r = rng.choice([1, 1, 2, 2, 3, 4])
            a = int(rng.integers(90, 225))
            dr.ellipse([x - r, y - r, x + r, y + r], fill=(*color[:3], a))
    return Image.alpha_composite(rgba, ov)


def draw_chalk_stroke(arr_rgba, p0, p1, width, color, rng, pressure=1.0):
    """Authentic Markal wax-chalk / oil-stick stroke with fibrous gritty texture."""
    h, w, _ = arr_rgba.shape
    x0, y0 = p0
    x1, y1 = p1
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist * 1.4))
    ts = np.linspace(0.0, 1.0, steps)
    # Multi-bristle oil stick texture
    bristles = max(5, int(width * 1.3))
    dx = (x1 - x0) / max(dist, 1e-5)
    dy = (y1 - y0) / max(dist, 1e-5)
    nx, ny = -dy, dx
    for b in range(bristles):
        off = rng.uniform(-width * 0.5, width * 0.5)
        bristle_strength = rng.uniform(0.45, 1.0) * pressure
        phase = rng.uniform(0, 6.28)
        freq = rng.uniform(0.18, 0.45)
        for t in ts:
            # Skip-gaps simulate steel/wood surface tooth under chalk
            tooth = 0.5 + 0.5 * math.sin(t * dist * freq + phase)
            if rng.random() > (0.35 + 0.65 * tooth) * bristle_strength:
                continue
            jx = rng.normal(0, width * 0.08)
            jy = rng.normal(0, width * 0.08)
            px = int(round(x0 + (x1 - x0) * t + nx * off + jx))
            py = int(round(y0 + (y1 - y0) * t + ny * off + jy))
            r = max(1, int(round(width * 0.16)))
            y_lo, y_hi = max(0, py - r), min(h, py + r + 1)
            x_lo, x_hi = max(0, px - r), min(w, px + r + 1)
            if y_lo >= y_hi or x_lo >= x_hi:
                continue
            a = int(min(255, rng.integers(140, 250) * bristle_strength))
            patch = arr_rgba[y_lo:y_hi, x_lo:x_hi]
            # Alpha blend over existing
            old_a = patch[:, :, 3].astype(np.float32) / 255.0
            new_a = a / 255.0
            out_a = new_a + old_a * (1.0 - new_a)
            for c in range(3):
                patch[:, :, c] = np.clip(
                    (color[c] * new_a + patch[:, :, c] * old_a * (1.0 - new_a)) / np.maximum(out_a, 1e-5),
                    0, 255,
                ).astype(np.uint8)
            patch[:, :, 3] = np.clip(out_a * 255.0, 0, 255).astype(np.uint8)


def draw_chalk_polyline(arr_rgba, pts, width, color, rng, closed=False, pressure=1.0):
    if closed and len(pts) > 2:
        pts = list(pts) + [pts[0]]
    for i in range(len(pts) - 1):
        draw_chalk_stroke(arr_rgba, pts[i], pts[i + 1], width, color, rng, pressure=pressure)


def draw_chalk_ellipse(arr_rgba, cx, cy, rx, ry, width, color, rng, steps=28, a0=0.0, a1=2 * math.pi, pressure=1.0):
    pts = []
    for i in range(steps + 1):
        ang = a0 + (a1 - a0) * i / steps
        pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
    draw_chalk_polyline(arr_rgba, pts, width, color, rng, closed=False, pressure=pressure)


def eval_bezier(p0, p1, p2, p3, n=18):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1.0 - t
        x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def draw_flare_stroke(dr, pts, w_start, w_end, color, rng=None, jitter=0.0):
    """Variable-width spray-can / mop calligraphic stroke with flared tips."""
    if len(pts) < 2:
        return
    # Interpolate densely
    dense = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        d = max(1, int(math.hypot(x1 - x0, y1 - y0) / 2.5))
        for k in range(d):
            t = k / d
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    dense.append(pts[-1])
    n = max(1, len(dense) - 1)
    for i, (x, y) in enumerate(dense):
        t = i / n
        # Flare slightly wider at start/end like a real fat-cap flick
        flare = 1.0 + 0.25 * math.exp(-((t - 0.05) * 8) ** 2) - 0.35 * (t ** 3)
        r = max(1.5, 0.5 * (w_start + (w_end - w_start) * t) * flare)
        if rng is not None and jitter > 0:
            x += rng.normal(0, jitter)
            y += rng.normal(0, jitter)
        dr.ellipse([x - r, y - r, x + r, y + r], fill=color)


# ---------------------------------------------------------------------------
# Morphological & Layer Compositing Engine (Outlines, 3D Extrusions, Forcefields)
# ---------------------------------------------------------------------------

def dilate_mask(mask_img: Image.Image, radius: int) -> Image.Image:
    """Smooth circular dilation via iterative MaxFilter / blur threshold for clean thick outlines."""
    if radius <= 0:
        return mask_img
    # Gaussian blur + crisp sigmoid gives super smooth rounded corners (no boxy MaxFilter artifacts!)
    blurred = mask_img.filter(ImageFilter.GaussianBlur(radius * 0.72))
    arr = np.asarray(blurred, dtype=np.float32) / 255.0
    # Soft crisp edge around 0.14
    out = np.clip((arr - 0.08) / 0.14, 0.0, 1.0)
    return Image.fromarray((out * 255.0 + 0.5).astype(np.uint8), "L")


def extrude_mask_3d(mask_img: Image.Image, dx: int, dy: int, steps: int = 24) -> Image.Image:
    """Solid 3D block extrusion of a letter mask along (dx, dy)."""
    w, h = mask_img.size
    acc = np.zeros((h, w), dtype=np.uint8)
    base = np.asarray(mask_img)
    for i in range(1, steps + 1):
        ox = int(round(dx * i / steps))
        oy = int(round(dy * i / steps))
        src_x0 = max(0, -ox)
        src_y0 = max(0, -oy)
        dst_x0 = max(0, ox)
        dst_y0 = max(0, oy)
        cw = w - abs(ox)
        ch = h - abs(oy)
        if cw > 0 and ch > 0:
            np.maximum(
                acc[dst_y0 : dst_y0 + ch, dst_x0 : dst_x0 + cw],
                base[src_y0 : src_y0 + ch, src_x0 : src_x0 + cw],
                out=acc[dst_y0 : dst_y0 + ch, dst_x0 : dst_x0 + cw],
            )
    return Image.fromarray(acc, "L")


def colorize_mask(mask_img: Image.Image, color_or_rgb) -> Image.Image:
    w, h = mask_img.size
    if isinstance(color_or_rgb, np.ndarray):
        rgb = Image.fromarray(color_or_rgb, "RGB")
    else:
        rgb = Image.new("RGB", (w, h), color_or_rgb[:3])
    rgba = rgb.convert("RGBA")
    rgba.putalpha(mask_img)
    return rgba


def trim_and_save(img: Image.Image, dst: str, max_w: int = 1024, max_h: int = 512, pad: int = 16):
    arr = np.asarray(img)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 10)
    if len(xs) > 0:
        x0, x1 = max(0, int(xs.min()) - pad), min(img.width, int(xs.max()) + pad + 1)
        y0, y1 = max(0, int(ys.min()) - pad), min(img.height, int(ys.max()) + pad + 1)
        img = img.crop((x0, y0, x1, y1))
    bordered = Image.new("RGBA", (img.width + 16, img.height + 16), (0, 0, 0, 0))
    bordered.paste(img, (8, 8))
    scale = min(1.0, max_w / bordered.width, max_h / bordered.height)
    if scale < 1.0:
        nw = max(16, int(round(bordered.width * scale)))
        nh = max(16, int(round(bordered.height * scale)))
        bordered = bordered.resize((nw, nh), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    bordered.save(dst, "PNG", optimize=True)
    return bordered.size


# ---------------------------------------------------------------------------
# Custom Graffiti Stroke Definitions for A-Z, 0-9 (Normalized 0..1 x 0..1)
# ---------------------------------------------------------------------------
# Each glyph is a list of polylines (strokes) in normalized [0..1] box, designed
# with bold, punchy graffiti proportions — used by Bubble, Wildstyle, Roller,
# Chalk, and Handstyle renderers!

GLYPH_STROKES = {
    "A": [[(0.08, 0.96), (0.50, 0.04), (0.92, 0.96)], [(0.24, 0.64), (0.76, 0.64)]],
    "B": [[(0.14, 0.06), (0.14, 0.94)], [(0.14, 0.06), (0.68, 0.06), (0.86, 0.22), (0.82, 0.42), (0.58, 0.50), (0.14, 0.50)], [(0.14, 0.50), (0.72, 0.50), (0.90, 0.68), (0.86, 0.88), (0.66, 0.94), (0.14, 0.94)]],
    "C": [[(0.88, 0.22), (0.68, 0.06), (0.34, 0.06), (0.12, 0.28), (0.12, 0.72), (0.34, 0.94), (0.68, 0.94), (0.88, 0.78)]],
    "D": [[(0.14, 0.06), (0.14, 0.94)], [(0.14, 0.06), (0.58, 0.06), (0.86, 0.28), (0.88, 0.50), (0.86, 0.72), (0.58, 0.94), (0.14, 0.94)]],
    "E": [[(0.86, 0.06), (0.16, 0.06), (0.16, 0.94), (0.86, 0.94)], [(0.16, 0.50), (0.74, 0.50)]],
    "F": [[(0.88, 0.06), (0.16, 0.06), (0.16, 0.94)], [(0.16, 0.50), (0.74, 0.50)]],
    "G": [[(0.88, 0.22), (0.68, 0.06), (0.32, 0.06), (0.12, 0.28), (0.12, 0.72), (0.32, 0.94), (0.72, 0.94), (0.88, 0.78), (0.88, 0.52), (0.52, 0.52)]],
    "H": [[(0.14, 0.06), (0.14, 0.94)], [(0.86, 0.06), (0.86, 0.94)], [(0.14, 0.50), (0.86, 0.50)]],
    "I": [[(0.22, 0.06), (0.78, 0.06)], [(0.50, 0.06), (0.50, 0.94)], [(0.22, 0.94), (0.78, 0.94)]],
    "J": [[(0.24, 0.06), (0.84, 0.06)], [(0.68, 0.06), (0.68, 0.74), (0.52, 0.94), (0.26, 0.94), (0.12, 0.76)]],
    "K": [[(0.14, 0.06), (0.14, 0.94)], [(0.86, 0.06), (0.18, 0.52), (0.88, 0.94)]],
    "L": [[(0.16, 0.06), (0.16, 0.94), (0.88, 0.94)]],
    "M": [[(0.08, 0.94), (0.12, 0.06), (0.50, 0.58), (0.88, 0.06), (0.92, 0.94)]],
    "N": [[(0.12, 0.94), (0.14, 0.06), (0.86, 0.94), (0.88, 0.06)]],
    "O": [[(0.50, 0.06), (0.82, 0.18), (0.90, 0.50), (0.82, 0.82), (0.50, 0.94), (0.18, 0.82), (0.10, 0.50), (0.18, 0.18), (0.50, 0.06)]],
    "P": [[(0.14, 0.94), (0.14, 0.06), (0.66, 0.06), (0.88, 0.22), (0.88, 0.42), (0.66, 0.56), (0.14, 0.56)]],
    "Q": [[(0.50, 0.06), (0.82, 0.18), (0.90, 0.50), (0.82, 0.82), (0.50, 0.94), (0.18, 0.82), (0.10, 0.50), (0.18, 0.18), (0.50, 0.06)], [(0.58, 0.68), (0.94, 0.98)]],
    "R": [[(0.14, 0.94), (0.14, 0.06), (0.68, 0.06), (0.88, 0.22), (0.86, 0.42), (0.64, 0.54), (0.14, 0.54)], [(0.52, 0.54), (0.90, 0.94)]],
    "S": [[(0.86, 0.20), (0.66, 0.06), (0.30, 0.06), (0.12, 0.22), (0.16, 0.42), (0.50, 0.50), (0.84, 0.58), (0.88, 0.78), (0.70, 0.94), (0.30, 0.94), (0.12, 0.80)]],
    "T": [[(0.08, 0.06), (0.92, 0.06)], [(0.50, 0.06), (0.50, 0.94)]],
    "U": [[(0.14, 0.06), (0.14, 0.72), (0.32, 0.94), (0.68, 0.94), (0.86, 0.72), (0.86, 0.06)]],
    "V": [[(0.08, 0.06), (0.50, 0.94), (0.92, 0.06)]],
    "W": [[(0.06, 0.06), (0.24, 0.94), (0.50, 0.38), (0.76, 0.94), (0.94, 0.06)]],
    "X": [[(0.10, 0.06), (0.90, 0.94)], [(0.90, 0.06), (0.10, 0.94)]],
    "Y": [[(0.08, 0.06), (0.50, 0.50), (0.92, 0.06)], [(0.50, 0.50), (0.50, 0.94)]],
    "Z": [[(0.10, 0.06), (0.90, 0.06), (0.10, 0.94), (0.90, 0.94)]],
    "0": [[(0.50, 0.06), (0.82, 0.22), (0.86, 0.50), (0.82, 0.78), (0.50, 0.94), (0.18, 0.78), (0.14, 0.50), (0.18, 0.22), (0.50, 0.06)], [(0.26, 0.76), (0.74, 0.24)]],
    "1": [[(0.28, 0.24), (0.54, 0.06), (0.54, 0.94)], [(0.24, 0.94), (0.82, 0.94)]],
    "2": [[(0.16, 0.26), (0.36, 0.06), (0.70, 0.06), (0.86, 0.24), (0.82, 0.44), (0.14, 0.94), (0.88, 0.94)]],
    "3": [[(0.16, 0.16), (0.40, 0.06), (0.74, 0.08), (0.86, 0.26), (0.74, 0.46), (0.44, 0.50), (0.78, 0.56), (0.88, 0.76), (0.72, 0.94), (0.34, 0.94), (0.14, 0.82)]],
    "4": [[(0.70, 0.94), (0.70, 0.06), (0.12, 0.64), (0.92, 0.64)]],
    "5": [[(0.84, 0.06), (0.20, 0.06), (0.16, 0.46), (0.64, 0.42), (0.88, 0.58), (0.86, 0.80), (0.64, 0.94), (0.26, 0.94), (0.12, 0.80)]],
    "6": [[(0.76, 0.10), (0.42, 0.06), (0.16, 0.30), (0.14, 0.72), (0.36, 0.94), (0.72, 0.94), (0.88, 0.74), (0.82, 0.52), (0.54, 0.46), (0.16, 0.54)]],
    "7": [[(0.12, 0.06), (0.88, 0.06), (0.36, 0.94)]],
    "8": [[(0.50, 0.48), (0.20, 0.36), (0.20, 0.16), (0.50, 0.06), (0.80, 0.16), (0.80, 0.36), (0.50, 0.48), (0.86, 0.62), (0.86, 0.84), (0.50, 0.94), (0.14, 0.84), (0.14, 0.62), (0.50, 0.48)]],
    "9": [[(0.84, 0.44), (0.50, 0.52), (0.18, 0.42), (0.16, 0.20), (0.44, 0.06), (0.76, 0.12), (0.86, 0.34), (0.82, 0.72), (0.54, 0.94), (0.22, 0.90)]],
    "!": [[(0.50, 0.06), (0.50, 0.68)], [(0.50, 0.86), (0.50, 0.94)]],
    "-": [[(0.18, 0.50), (0.82, 0.50)]],
    "'": [[(0.55, 0.06), (0.42, 0.28)]],
    ".": [[(0.46, 0.86), (0.54, 0.94)]],
    "&": [[(0.84, 0.90), (0.20, 0.30), (0.32, 0.08), (0.62, 0.10), (0.64, 0.30), (0.14, 0.66), (0.22, 0.90), (0.56, 0.92), (0.88, 0.56)]],
}

# Iconic graffiti throw-up slit/dot counters (inside puffed bubble letters)
BUBBLE_SLITS = {
    "A": [((0.46, 0.36), (0.52, 0.50))],
    "B": [((0.44, 0.28), (0.56, 0.32)), ((0.44, 0.70), (0.58, 0.74))],
    "D": [((0.44, 0.40), (0.46, 0.60))],
    "O": [((0.48, 0.38), (0.50, 0.62))],
    "P": [((0.46, 0.28), (0.56, 0.32))],
    "Q": [((0.48, 0.38), (0.50, 0.60))],
    "R": [((0.46, 0.28), (0.56, 0.32))],
    "G": [((0.52, 0.44), (0.64, 0.44))],
    "S": [((0.42, 0.32), (0.54, 0.32)), ((0.44, 0.68), (0.56, 0.68))],
}


def draw_thick_stroke(dr, pts, radius, fill=255):
    """Draw a rounded thick stroke along polyline pts."""
    if len(pts) == 1:
        x, y = pts[0]
        dr.ellipse([x - radius, y - radius, x + radius, y + radius], fill=fill)
        return
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dr.line([(x0, y0), (x1, y1)], fill=fill, width=int(round(radius * 2)))
        dr.ellipse([x0 - radius, y0 - radius, x0 + radius, y0 + radius], fill=fill)
    x1, y1 = pts[-1]
    dr.ellipse([x1 - radius, y1 - radius, x1 + radius, y1 + radius], fill=fill)


# ---------------------------------------------------------------------------
# 1. AUTHENTIC BUBBLE THROW-UP / CHROME THROWIE RENDERER
# ---------------------------------------------------------------------------

def render_throwup(
    word,
    fill_mode="chrome",  # 'chrome', 'gradient', 'solid', 'hollow'
    fill_stops=None,
    outline_color=(15, 15, 18),
    shadow_color=(190, 25, 35),
    aura_color=None,
    pattern=None,
    drips=True,
    seed=42,
):
    rng = np.random.default_rng(seed)
    n = len(word)
    # Supersampled canvas
    cell_w = 240
    step_x = int(cell_w * 0.74)  # tight authentic throw-up overlap!
    W = max(1100, step_x * n + 340)
    H = 680
    base_y = 140
    let_h = 380

    # Render each letter on its own layer so overlapping letters keep crisp black outlines between them!
    letter_masks = []
    letter_inner_lines = []
    start_x = (W - (step_x * (n - 1) + cell_w)) // 2

    for idx, ch in enumerate(word.upper()):
        if ch == " ":
            continue
        strokes = GLYPH_STROKES.get(ch, [])
        # Slight playful bounce & lean per letter
        tilt = rng.uniform(-0.12, 0.12)
        dy_b = rng.uniform(-18, 18)
        scale_y = rng.uniform(0.94, 1.07)
        cx0 = start_x + idx * step_x
        cy0 = base_y + dy_b

        m = Image.new("L", (W, H), 0)
        dm = ImageDraw.Draw(m)
        # Puff radius is HUGE — that's what makes real freight bubble throwies look puffy & round!
        puff_r = int(let_h * (0.145 if fill_mode != "hollow" else 0.135))

        def xform(pt):
            u, v = pt
            # Squash top/bottom slightly and inflate hips
            x = cx0 + u * cell_w + (0.5 - v) * let_h * tilt
            y = cy0 + v * let_h * scale_y
            return (x, y)

        for st in strokes:
            pts = [xform(p) for p in st]
            draw_thick_stroke(dm, pts, puff_r, 255)

        # Smooth & inflate the bubble silhouette slightly
        m = m.filter(ImageFilter.GaussianBlur(7))
        m_arr = np.asarray(m)
        m = Image.fromarray(np.where(m_arr > 88, 255, 0).astype(np.uint8), "L")
        # Light anti-alias
        m = m.filter(ImageFilter.GaussianBlur(1.2))
        letter_masks.append((ch, m, xform))

    if not letter_masks:
        return Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Combined union mask
    union = np.zeros((H, W), dtype=np.uint8)
    for _, m, _ in letter_masks:
        np.maximum(union, np.asarray(m), out=union)
    union_img = Image.fromarray(union, "L")

    # Build fill texture
    if fill_mode == "chrome":
        fill_rgb = make_chrome_gradient(W, H, rng=rng)
    elif fill_mode == "gradient" and fill_stops:
        fill_rgb = make_vertical_gradient(W, H, fill_stops)
    elif fill_mode == "solid" and fill_stops:
        c = fill_stops[0][1]
        fill_rgb = np.full((H, W, 3), c, dtype=np.uint8)
    else:
        fill_rgb = np.full((H, W, 3), (240, 240, 240), dtype=np.uint8)

    if pattern and fill_mode != "hollow":
        fill_rgb = apply_fill_pattern(fill_rgb, pattern, rng)

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    if fill_mode == "hollow":
        # Authentic outline-only spray-painted hollow throw-up!
        # Subtle shadow outline behind
        if shadow_color is not None:
            sh = ImageChops.offset(union_img, 14, 14)
            sh_ring = ImageChops.subtract(dilate_mask(sh, 10), sh)
            canvas = Image.alpha_composite(canvas, colorize_mask(sh_ring, shadow_color))
        # Draw each letter's ring outline cleanly
        for ch, m, xform in letter_masks:
            outer = dilate_mask(m, 11)
            ring = ImageChops.subtract(outer, m)
            # Add spray grit to ring
            r_arr = np.asarray(ring, dtype=np.float32)
            noise = rng.normal(1.0, 0.14, r_arr.shape)
            ring = Image.fromarray(np.clip(r_arr * noise, 0, 255).astype(np.uint8), "L")
            canvas = Image.alpha_composite(canvas, colorize_mask(ring, outline_color))
            # Draw bubble slit/line details
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            for s0, s1 in BUBBLE_SLITS.get(ch, []):
                draw_thick_stroke(dr, [xform(s0), xform(s1)], 6, (*outline_color[:3], 240))
            canvas = Image.alpha_composite(canvas, ov)
        if drips:
            canvas = add_paint_drips(canvas, outline_color, rng, count=14, min_len=25, max_len=105, width=5)
        canvas = add_spray_splatter(canvas, outline_color, rng, count=110, spread=22)
        return canvas

    # Outer forcefield aura (soft spray glow)
    if aura_color is not None:
        aura_m = dilate_mask(union_img, 26)
        aura_soft = aura_m.filter(ImageFilter.GaussianBlur(9))
        canvas = Image.alpha_composite(canvas, colorize_mask(aura_soft, aura_color))

    # Extruded 3D drop shadow behind whole word
    if shadow_color is not None:
        ext = extrude_mask_3d(dilate_mask(union_img, 9), 28, 30, steps=20)
        ext_outline = dilate_mask(ext, 8)
        canvas = Image.alpha_composite(canvas, colorize_mask(ext_outline, outline_color))
        canvas = Image.alpha_composite(canvas, colorize_mask(ext, shadow_color))

    # Composite each letter left-to-right (or right-to-left) with its own bold black outline & glossy shine!
    for ch, m, xform in letter_masks:
        out_m = dilate_mask(m, 11)
        canvas = Image.alpha_composite(canvas, colorize_mask(out_m, outline_color))
        canvas = Image.alpha_composite(canvas, colorize_mask(m, fill_rgb))
        # Inner bubble slits & glossy white highlight arcs
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        for s0, s1 in BUBBLE_SLITS.get(ch, []):
            draw_thick_stroke(dr, [xform(s0), xform(s1)], 7, (*outline_color[:3], 255))
        # Glossy white curved highlight near upper-left of each bubble
        p_hi0 = xform((0.22, 0.16))
        p_hi1 = xform((0.36, 0.11))
        draw_thick_stroke(dr, [p_hi0, p_hi1], 5, (255, 255, 255, 215))
        p_dot = xform((0.18, 0.25))
        dr.ellipse([p_dot[0] - 5, p_dot[1] - 5, p_dot[0] + 5, p_dot[1] + 5], fill=(255, 255, 255, 215))
        canvas = Image.alpha_composite(canvas, ov)

    # Sparkle glints on chrome & glossy pieces
    if fill_mode in ("chrome", "gradient"):
        sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(sp)
        for _, m, xform in letter_masks:
            if rng.random() < 0.7:
                px, py = xform((rng.uniform(0.2, 0.75), rng.uniform(0.12, 0.32)))
                draw_sparkle(dr, px, py, rng.integers(14, 28), (255, 255, 255, 245))
        canvas = Image.alpha_composite(canvas, sp)

    if drips:
        drip_col = aura_color if aura_color is not None else outline_color
        canvas = add_paint_drips(canvas, drip_col, rng, count=16, min_len=24, max_len=115, width=5)
    if aura_color is not None:
        canvas = add_spray_splatter(canvas, aura_color, rng, count=120, spread=28)
    else:
        canvas = add_spray_splatter(canvas, outline_color, rng, count=80, spread=20)
    return canvas


# ---------------------------------------------------------------------------
# 2. GIANT HOUSE-PAINT ROLLER / BLOCKBUSTER RENDERER
# ---------------------------------------------------------------------------

def render_roller(
    word,
    fill_color=(242, 240, 232),
    outline_color=(20, 20, 24),
    shadow_color=None,
    stretched=False,
    seed=101,
):
    """Tall gritty house-paint roller block letters with genuine roller stipple & dry edges."""
    rng = np.random.default_rng(seed)
    n = len(word)
    cell_w = 185 if not stretched else 160
    step_x = int(cell_w * 1.06)
    W = max(1200, step_x * n + 200)
    H = 660 if not stretched else 520
    let_h = int(H * 0.72)
    base_y = int(H * 0.13)
    start_x = (W - (step_x * (n - 1) + cell_w)) // 2

    m = Image.new("L", (W, H), 0)
    dm = ImageDraw.Draw(m)
    stroke_w = max(24, int(cell_w * 0.23))

    for idx, ch in enumerate(word.upper()):
        if ch == " ":
            continue
        strokes = GLYPH_STROKES.get(ch, [])
        cx0 = start_x + idx * step_x + rng.uniform(-6, 6)
        cy0 = base_y + rng.uniform(-8, 8)
        tilt = rng.uniform(-0.04, 0.04)
        for st in strokes:
            pts = [(cx0 + u * cell_w + (0.5 - v) * let_h * tilt, cy0 + v * let_h) for u, v in st]
            # Blocky square-cap roller passes
            for i in range(len(pts) - 1):
                x0, y0 = pts[i]
                x1, y1 = pts[i + 1]
                dm.line([(x0, y0), (x1, y1)], fill=255, width=stroke_w)
                r = stroke_w // 2
                dm.rectangle([x0 - r, y0 - r, x0 + r, y0 + r], fill=255)
            x1, y1 = pts[-1]
            r = stroke_w // 2
            dm.rectangle([x1 - r, y1 - r, x1 + r, y1 + r], fill=255)

    # Create authentic house-paint roller stipple & dry-edge alpha texture
    m_arr = np.asarray(m, dtype=np.float32) / 255.0
    # Coarse + fine roller nap noise
    coarse = Image.fromarray(rng.integers(140, 255, (H // 6, W // 6), dtype=np.uint8), "L").resize((W, H), Image.Resampling.BILINEAR)
    fine = rng.normal(1.0, 0.16, (H, W)).astype(np.float32)
    # Vertical roller streaks
    v_streak = np.repeat(rng.uniform(0.82, 1.08, (1, W // 4)).astype(np.float32), 4, axis=1)
    v_streak = np.pad(v_streak, ((0, 0), (0, max(0, W - v_streak.shape[1]))), mode="edge")[:, :W]
    nap = (np.asarray(coarse, dtype=np.float32) / 255.0) * fine * v_streak
    # Soften edges slightly so roller edges look dry-brushed, not vector-crisp
    edge_soft = np.asarray(m.filter(ImageFilter.GaussianBlur(3.0)), dtype=np.float32) / 255.0
    roller_alpha = np.clip((edge_soft * 1.15 - (1.0 - nap) * 0.42), 0.0, 1.0)
    roller_alpha = np.where(m_arr > 0.05, roller_alpha, 0.0)
    roller_mask = Image.fromarray((roller_alpha * 255.0).astype(np.uint8), "L")

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # Heavy roller shadow/outline
    if shadow_color is not None:
        ext = extrude_mask_3d(m, 22, 20, steps=14)
        canvas = Image.alpha_composite(canvas, colorize_mask(ext, shadow_color))
    if outline_color is not None:
        out_m = dilate_mask(m, 11)
        out_arr = np.asarray(out_m, dtype=np.float32) / 255.0
        out_arr = np.clip(out_arr * (0.78 + 0.28 * nap), 0.0, 1.0)
        canvas = Image.alpha_composite(canvas, colorize_mask(Image.fromarray((out_arr * 255).astype(np.uint8), "L"), outline_color))

    # Paint fill with slight color variation across roller passes
    fill_arr = np.full((H, W, 3), fill_color, dtype=np.float32)
    fill_arr = np.clip(fill_arr * (0.92 + 0.12 * nap[:, :, None]), 0, 255).astype(np.uint8)
    canvas = Image.alpha_composite(canvas, colorize_mask(roller_mask, fill_arr))

    # Gravity house-paint runs!
    canvas = add_paint_drips(canvas, fill_color, rng, count=22, min_len=30, max_len=145, width=6, source_mask=np.asarray(m))
    return canvas


# ---------------------------------------------------------------------------
# 3. HAND-CRAFTED WILDSTYLE / ANGULAR PIECE RENDERER
# ---------------------------------------------------------------------------

def draw_arrow_head(dr, tip, angle, size, fill=255):
    ca, sa = math.cos(angle), math.sin(angle)
    px, py = -sa, ca
    p1 = (tip[0] - ca * size + px * size * 0.62, tip[1] - sa * size + py * size * 0.62)
    p2 = (tip[0] - ca * size * 0.65, tip[1] - sa * size * 0.65)
    p3 = (tip[0] - ca * size - px * size * 0.62, tip[1] - sa * size - py * size * 0.62)
    dr.polygon([tip, p1, p2, p3], fill=fill)


def draw_crown(dr, cx, cy, w, h, fill=255):
    pts = [
        (cx - w * 0.42, cy + h * 0.5),
        (cx - w * 0.52, cy - h * 0.4),
        (cx - w * 0.22, cy + h * 0.05),
        (cx, cy - h * 0.55),
        (cx + w * 0.22, cy + h * 0.05),
        (cx + w * 0.52, cy - h * 0.4),
        (cx + w * 0.42, cy + h * 0.5),
    ]
    dr.polygon(pts, fill=fill)


def render_wildstyle(
    word,
    fill_stops,
    shadow_color=(35, 18, 85),
    outline_color=(12, 12, 16),
    aura_color=(90, 255, 60),
    highlight_color=(255, 255, 255),
    pattern="cracks",
    add_crown=True,
    seed=77,
):
    """Sharp angular interlocking wildstyle piece with arrows, bevels, 3D extrusion, crown & forcefield."""
    rng = np.random.default_rng(seed)
    n = len(word)
    cell_w = 230
    step_x = int(cell_w * 0.80)
    W = max(1250, step_x * n + 400)
    H = 720
    let_h = 370
    base_y = 175
    start_x = (W - (step_x * (n - 1) + cell_w)) // 2

    letter_masks = []
    for idx, ch in enumerate(word.upper()):
        if ch == " ":
            continue
        strokes = GLYPH_STROKES.get(ch, [])
        m = Image.new("L", (W, H), 0)
        dm = ImageDraw.Draw(m)
        cx0 = start_x + idx * step_x
        cy0 = base_y + rng.uniform(-22, 22)
        slant = rng.uniform(-0.24, -0.08) if idx % 2 == 0 else rng.uniform(0.05, 0.20)
        bar_w = int(let_h * 0.145)

        def xform(pt):
            u, v = pt
            return (cx0 + u * cell_w + (0.5 - v) * let_h * slant, cy0 + v * let_h)

        for st in strokes:
            pts = [xform(p) for p in st]
            # Sharp bevelled polygonal bars (tapered wildstyle bars!)
            for i in range(len(pts) - 1):
                x0, y0 = pts[i]
                x1, y1 = pts[i + 1]
                ang = math.atan2(y1 - y0, x1 - x0)
                nx, ny = -math.sin(ang), math.cos(ang)
                w0 = bar_w * rng.uniform(0.45, 0.65)
                w1 = bar_w * rng.uniform(0.45, 0.65)
                poly = [
                    (x0 + nx * w0, y0 + ny * w0),
                    (x1 + nx * w1, y1 + ny * w1),
                    (x1 - nx * w1, y1 - ny * w1),
                    (x0 - nx * w0, y0 - ny * w0),
                ]
                dm.polygon(poly, fill=255)
                # Sharp corner serifs
                dm.polygon([
                    (x0 - math.cos(ang) * 14, y0 - math.sin(ang) * 14),
                    (x0 + nx * w0, y0 + ny * w0),
                    (x0 - nx * w0, y0 - ny * w0),
                ], fill=255)
        letter_masks.append((ch, m, xform))

    # Add sweeping wildstyle arrows left, right, and top/bottom
    arrow_m = Image.new("L", (W, H), 0)
    da = ImageDraw.Draw(arrow_m)
    left_x = start_x + 15
    right_x = start_x + (n - 1) * step_x + cell_w - 15
    mid_y = base_y + let_h * 0.50
    # Left barbed arrow
    da.line([(left_x + 40, mid_y), (left_x - 110, mid_y - 10)], fill=255, width=26)
    draw_arrow_head(da, (left_x - 135, mid_y - 12), math.pi + 0.08, 68, 255)
    # Right barbed arrow
    da.line([(right_x - 40, mid_y), (right_x + 110, mid_y + 10)], fill=255, width=26)
    draw_arrow_head(da, (right_x + 135, mid_y + 12), 0.08, 68, 255)
    # Upper sweeping arrow
    da.line([(W * 0.30, base_y - 20), (W * 0.68, base_y - 42)], fill=255, width=20)
    draw_arrow_head(da, (W * 0.72, base_y - 46), -0.08, 52, 255)
    if add_crown:
        draw_crown(da, W * 0.50, base_y - 65, 130, 82, 255)

    union = np.asarray(arrow_m).copy()
    for _, m, _ in letter_masks:
        np.maximum(union, np.asarray(m), out=union)
    union_img = Image.fromarray(union, "L")

    fill_rgb = make_vertical_gradient(W, H, fill_stops)
    if pattern:
        fill_rgb = apply_fill_pattern(fill_rgb, pattern, rng, accent=highlight_color)

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # Forcefield aura
    if aura_color is not None:
        aura_m = dilate_mask(union_img, 24).filter(ImageFilter.GaussianBlur(6))
        canvas = Image.alpha_composite(canvas, colorize_mask(aura_m, aura_color))

    # Deep 3D block shadow
    ext = extrude_mask_3d(dilate_mask(union_img, 7), 34, 38, steps=26)
    canvas = Image.alpha_composite(canvas, colorize_mask(dilate_mask(ext, 8), outline_color))
    canvas = Image.alpha_composite(canvas, colorize_mask(ext, shadow_color))

    # Arrows layer
    canvas = Image.alpha_composite(canvas, colorize_mask(dilate_mask(arrow_m, 9), outline_color))
    canvas = Image.alpha_composite(canvas, colorize_mask(arrow_m, fill_rgb))

    # Letters layer (each with crisp outline & internal bevel highlight)
    for ch, m, xform in letter_masks:
        canvas = Image.alpha_composite(canvas, colorize_mask(dilate_mask(m, 9), outline_color))
        canvas = Image.alpha_composite(canvas, colorize_mask(m, fill_rgb))
        # Inner upper-left bevel highlight
        inner = ImageChops.subtract(m, ImageChops.offset(m, 8, 9))
        inner = ImageChops.multiply(inner, m)
        canvas = Image.alpha_composite(canvas, colorize_mask(inner, highlight_color))

    # Sparkles & drips
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(sp)
    for _, _, xform in letter_masks:
        if rng.random() < 0.75:
            px, py = xform((rng.uniform(0.15, 0.8), rng.uniform(0.08, 0.35)))
            draw_sparkle(dr, px, py, rng.integers(14, 30), (255, 255, 255, 250))
    canvas = Image.alpha_composite(canvas, sp)
    canvas = add_paint_drips(canvas, aura_color or outline_color, rng, count=18, min_len=24, max_len=115, width=5)
    if aura_color:
        canvas = add_spray_splatter(canvas, aura_color, rng, count=130, spread=28)
    return canvas


# ---------------------------------------------------------------------------
# 4. HANDSTYLE TAG & SLOGAN RENDERER
# ---------------------------------------------------------------------------

def render_handstyle_lines(
    lines,
    color=(245, 245, 242),
    shadow_color=(15, 15, 18),
    accent_color=None,
    style="spray",  # 'spray', 'chalk', 'mop'
    add_underline=True,
    add_crown=False,
    add_halo=False,
    add_quotes=False,
    seed=303,
):
    """Expressive wild calligraphic freight-yard handstyle tags & slogans."""
    rng = np.random.default_rng(seed)
    max_len = max(len(line) for line in lines)
    let_w = 88 if style != "chalk" else 74
    let_h = 155 if style != "chalk" else 118
    step_x = int(let_w * (0.76 if style == "spray" else 0.84))
    line_h = int(let_h * 1.28)
    W = max(920, step_x * max_len + 260)
    H = max(380, line_h * len(lines) + 220)

    if style == "chalk":
        arr = np.zeros((H, W, 4), dtype=np.uint8)
        for li, line in enumerate(lines):
            lw = step_x * len(line)
            sx = (W - lw) // 2
            sy = 75 + li * line_h
            for ci, ch in enumerate(line.upper()):
                if ch == " ":
                    continue
                strokes = GLYPH_STROKES.get(ch, [])
                cx = sx + ci * step_x + rng.uniform(-4, 4)
                cy = sy + rng.uniform(-5, 5)
                slant = rng.uniform(-0.14, -0.05)
                for st in strokes:
                    pts = [(cx + u * let_w + (0.5 - v) * let_h * slant, cy + v * let_h) for u, v in st]
                    draw_chalk_polyline(arr, pts, width=9, color=color, rng=rng)
        if add_underline:
            y_u = 75 + len(lines) * line_h - 10
            draw_chalk_polyline(arr, [(W * 0.14, y_u + 14), (W * 0.50, y_u - 4), (W * 0.84, y_u + 8)], width=8, color=color, rng=rng)
            # Arrowhead at right
            draw_chalk_polyline(arr, [(W * 0.80, y_u - 12), (W * 0.86, y_u + 8), (W * 0.79, y_u + 24)], width=8, color=color, rng=rng)
        return Image.fromarray(arr, "RGBA")

    # Spray / mop calligraphic tag
    tag_m = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(tag_m)
    sw = 18 if style == "mop" else 13
    for li, line in enumerate(lines):
        lw = step_x * len(line)
        sx = (W - lw) // 2
        sy = 95 + li * line_h
        for ci, ch in enumerate(line.upper()):
            if ch == " ":
                continue
            strokes = GLYPH_STROKES.get(ch, [])
            cx = sx + ci * step_x + rng.uniform(-5, 5)
            cy = sy + rng.uniform(-10, 10)
            slant = rng.uniform(-0.32, -0.18)
            for st in strokes:
                pts = [
                    (
                        cx + u * let_w + (0.5 - v) * let_h * slant + rng.uniform(-4, 4),
                        cy + v * let_h + rng.uniform(-4, 4),
                    )
                    for u, v in st
                ]
                draw_flare_stroke(dr, pts, sw * 1.15, sw * 0.75, (*color[:3], 250), rng=rng, jitter=0.9)

    if add_underline:
        y_u = 95 + len(lines) * line_h - 12
        ucol = accent_color or color
        pts = eval_bezier((W * 0.12, y_u + 18), (W * 0.38, y_u - 18), (W * 0.65, y_u + 26), (W * 0.88, y_u - 4), 24)
        draw_flare_stroke(dr, pts, sw * 1.1, sw * 0.6, (*ucol[:3], 245), rng=rng, jitter=0.8)
        draw_arrow_head(dr, (W * 0.90, y_u - 6), -0.12, 34, (*ucol[:3], 245))
    if add_crown:
        ccol = accent_color or color
        pts = [(W * 0.44, 72), (W * 0.42, 28), (W * 0.47, 52), (W * 0.50, 18), (W * 0.53, 52), (W * 0.58, 28), (W * 0.56, 72), (W * 0.44, 72)]
        draw_flare_stroke(dr, pts, 10, 8, (*ccol[:3], 245), rng=rng)
    if add_halo:
        hcol = accent_color or color
        pts = [(W * 0.50 + 68 * math.cos(a), 48 + 18 * math.sin(a)) for a in np.linspace(0, 6.4, 28)]
        draw_flare_stroke(dr, pts, 9, 7, (*hcol[:3], 240), rng=rng)
    if add_quotes:
        qcol = accent_color or color
        for qx in (W * 0.11, W * 0.14):
            draw_flare_stroke(dr, [(qx, 95), (qx - 12, 138)], 11, 6, (*qcol[:3], 240))
        for qx in (W * 0.86, W * 0.89):
            draw_flare_stroke(dr, [(qx, 95), (qx - 12, 138)], 11, 6, (*qcol[:3], 240))

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if shadow_color is not None:
        sh_a = tag_m.split()[3]
        sh_a = ImageChops.offset(dilate_mask(sh_a, 4), 6, 6)
        canvas = Image.alpha_composite(canvas, colorize_mask(sh_a, shadow_color))
    canvas = Image.alpha_composite(canvas, tag_m)
    # Soft spray overspray halo + heavy drips!
    a_blur = tag_m.split()[3].filter(ImageFilter.GaussianBlur(7))
    a_arr = (np.asarray(a_blur, dtype=np.float32) * 0.35).astype(np.uint8)
    canvas = Image.alpha_composite(colorize_mask(Image.fromarray(a_arr, "L"), color), canvas)
    canvas = add_paint_drips(canvas, color, rng, count=22 if style == "mop" else 14, min_len=25, max_len=125, width=6 if style == "mop" else 4)
    canvas = add_spray_splatter(canvas, color, rng, count=120, spread=22)
    return canvas
