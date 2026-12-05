"""Generates 250 authentic small yard scribbles, fictional crew tags, street emblems,
hobo chalk micro-monikers, dates, area codes, and mini slogans (sc_001.png .. sc_250.png).

Inspired by the small unrelated corner tags (like 'BAMC DB' & 'CYFI' in the upper-left corner
of classic freight murals) and classic rail yard street symbols.
All crew names and emblems are 100% fictional / classic street & rail iconography.
"""
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graffiti_engine as ge

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "Graffiti", "Images")
META_PATH = os.path.join(HERE, "scribbles_meta.json")
SHEET_PATH = "/home/jamesp/.gemini/antigravity/brain/5ebce31c-b606-4a44-af0d-68a4ead7ddfd/scratch/scribbles_sheet.png"

FONT_FRAKTUR = "/usr/share/fonts/truetype/lyx/eufm10.ttf"
FONT_CHANCERY = "/usr/share/fonts/truetype/uralic/chanui__.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_OSWALD = "/home/jamesp/railroadermods/riogrande/tools/fonts/Oswald[wght].ttf"

# Crisp high-visibility spray/mop/chalk colors for dark & light railcars
INK_COLORS = [
    ("White",   (246, 246, 244), (16, 16, 20)),
    ("Crimson", (228, 36, 36),   (16, 12, 14)),
    ("Orange",  (252, 132, 24),  (20, 14, 12)),
    ("Yellow",  (252, 224, 42),  (18, 16, 14)),
    ("Cyan",    (42, 224, 248),  (14, 18, 24)),
    ("Lime",    (148, 242, 48),  (16, 20, 14)),
    ("Pink",    (248, 68, 168),  (18, 12, 20)),
    ("Silver",  (214, 222, 232), (16, 18, 24)),
    ("Black",   (20, 20, 24),    (238, 238, 232)),
    ("Gold",    (242, 188, 38),  (22, 16, 12)),
    ("Sky",     (78, 178, 252),  (16, 18, 28)),
    ("Coral",   (248, 92, 74),   (18, 14, 14)),
]

CHALK_COLORS = [
    ("White Chalk",  (242, 240, 232)),
    ("Yellow Chalk", (248, 224, 112)),
    ("Blue Chalk",   (152, 212, 245)),
    ("Orange Chalk", (245, 162, 92)),
    ("Pink Chalk",   (242, 172, 188)),
]


def quantize_png8(rgba: Image.Image) -> Image.Image:
    return rgba.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)


def trim_and_save(im: Image.Image, path: str, max_w: int = 380, max_h: int = 240):
    arr = np.asarray(im)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 14)
    if len(xs) == 0:
        out = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    else:
        x0 = max(0, int(xs.min()) - 10)
        x1 = min(im.width, int(xs.max()) + 11)
        y0 = max(0, int(ys.min()) - 10)
        y1 = min(im.height, int(ys.max()) + 11)
        cropped = im.crop((x0, y0, x1, y1))
        out = Image.new("RGBA", (cropped.width + 12, cropped.height + 12), (0, 0, 0, 0))
        out.paste(cropped, (6, 6))
        scale = min(1.0, max_w / out.width, max_h / out.height)
        if scale < 1.0:
            out = out.resize((max(16, int(round(out.width * scale))), max(16, int(round(out.height * scale)))), Image.Resampling.LANCZOS)
    q = quantize_png8(out)
    q.save(path, "PNG", optimize=True)
    return out.size


def rough_line(dr, pts, color, width, rng, jitter=2.5, chalk=False):
    """Draw a slightly hand-jittered marker/spray/chalk polyline."""
    if len(pts) < 2:
        return
    out = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / (9 if chalk else 16)))
        for s in range(steps):
            t = s / steps
            jx = float(rng.normal(0, jitter))
            jy = float(rng.normal(0, jitter))
            out.append((x0 + (x1 - x0) * t + jx, y0 + (y1 - y0) * t + jy))
    out.append(pts[-1])
    if chalk:
        for i in range(len(out) - 1):
            a = int(rng.integers(150, 245))
            w = max(2, int(width + rng.integers(-2, 2)))
            dr.line([out[i], out[i + 1]], fill=(*color[:3], a), width=w)
            if rng.random() < 0.45:
                dx, dy = float(rng.normal(0, width * 0.45)), float(rng.normal(0, width * 0.45))
                dr.ellipse([out[i][0] + dx - 2, out[i][1] + dy - 2, out[i][0] + dx + 2, out[i][1] + dy + 2], fill=(*color[:3], int(a * 0.6)))
    else:
        dr.line(out, fill=(*color[:3], 255), width=width, joint="curve")
        for x, y in out[::2]:
            r = width * 0.46
            dr.ellipse([x - r, y - r, x + r, y + r], fill=(*color[:3], 255))


def add_drips(dr, xs, y_base, color, rng, count=4, max_len=65):
    for _ in range(count):
        x = float(rng.choice(xs)) + float(rng.normal(0, 8))
        ln = float(rng.integers(16, max_len))
        w = int(rng.integers(3, 7))
        dr.line([(x, y_base), (x + float(rng.normal(0, 1.5)), y_base + ln)], fill=(*color[:3], 235), width=w)
        dr.ellipse([x - w * 0.7, y_base + ln - w * 0.7, x + w * 0.7, y_base + ln + w * 0.7], fill=(*color[:3], 245))


def add_tag_flourish(dr, x0, y0, x1, y1, color, stroke, rng, style_idx):
    """Adds classic handstyle underlines, arrows, halos, quotes, stars, or cross-bars."""
    cx = (x0 + x1) * 0.5
    if style_idx % 5 == 0:
        # Swooping underline with arrowhead
        pts = [(x0 - 15, y1 + 14), (cx, y1 + 26), (x1 + 24, y1 + 6)]
        rough_line(dr, pts, color, max(5, stroke - 2), rng, 2.0)
        ax, ay = x1 + 24, y1 + 6
        dr.polygon([(ax + 18, ay - 4), (ax - 12, ay - 16), (ax - 6, ay + 12)], fill=(*color[:3], 255))
    elif style_idx % 5 == 1:
        # Halo above + quotation marks on sides
        dr.ellipse([cx - 48, y0 - 34, cx + 48, y0 - 8], outline=(*color[:3], 245), width=max(5, stroke - 3))
        for sx in (x0 - 22, x1 + 12):
            dr.line([(sx, y0 + 8), (sx - 8, y0 + 28)], fill=(*color[:3], 245), width=6)
            dr.line([(sx + 12, y0 + 8), (sx + 4, y0 + 28)], fill=(*color[:3], 245), width=6)
    elif style_idx % 5 == 2:
        # Horizontal strike-bar through tag (like 'CYFI' in Ozzy photo!) + double underline
        my = (y0 + y1) * 0.52
        rough_line(dr, [(x0 - 20, my), (x1 + 20, my - 4)], color, max(5, stroke - 3), rng, 1.5)
        rough_line(dr, [(x0, y1 + 14), (x1, y1 + 10)], color, max(4, stroke - 4), rng, 1.5)
    elif style_idx % 5 == 3:
        # Mini 3-point crown on top + 2 dots
        cy = y0 - 12
        pts = [(cx - 38, cy), (cx - 46, cy - 34), (cx - 18, cy - 14), (cx, cy - 42), (cx + 18, cy - 14), (cx + 46, cy - 34), (cx + 38, cy)]
        rough_line(dr, pts, color, max(5, stroke - 3), rng, 1.5)
        dr.line([(cx - 38, cy), (cx + 38, cy)], fill=(*color[:3], 255), width=max(5, stroke - 3))
    else:
        # Spray asterisk / sparkle + tail whip
        rough_line(dr, [(x0 - 10, y1 + 12), (x1 + 16, y1 + 20), (x1 - 22, y1 + 36)], color, max(5, stroke - 3), rng, 2.0)
        sx, sy = x1 + 18, y0 + 8
        for a in range(0, 180, 45):
            r = math.radians(a)
            dr.line([(sx - 16 * math.cos(r), sy - 16 * math.sin(r)), (sx + 16 * math.cos(r), sy + 16 * math.sin(r))], fill=(*color[:3], 245), width=5)


def render_crew_tag(lines, fg, outline, rng, style_idx, use_font=None):
    """Renders crisp stacked or single-line handstyle crew initials (e.g. BAMC/DB, CYFI, KTS)."""
    W, H = 720, 440
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    if use_font is None:
        # Use graffiti_engine's authentic handstyle stroke letters OR bold display fonts for huge variety!
        mode = style_idx % 4
    else:
        mode = use_font

    if mode == 0:
        # Sloppy fat-cap / mop handstyle using ge.GLYPHS + jagged skew
        y_cursor = 75 if len(lines) == 2 else 115
        lh = 135 if len(lines) == 2 else 185
        all_xs = []
        bbox = [W, H, 0, 0]
        for li, text in enumerate(lines):
            tw = len(text) * (96 if len(lines) == 2 else 118)
            x0 = max(55, (W - tw) // 2 + int(rng.integers(-18, 18)))
            cw = min(115, (W - 120) // max(1, len(text)))
            stroke_w = int(rng.integers(14, 21))
            # Optional dark drop shadow / outline pass so white/yellow pops on light cars & red pops on dark cars!
            for pass_i in range(2):
                col = outline if pass_i == 0 else fg
                sw = stroke_w + 10 if pass_i == 0 else stroke_w
                dx = 5 if pass_i == 0 else 0
                dy = 5 if pass_i == 0 else 0
                for ci, ch in enumerate(text):
                    if ch == " ":
                        continue
                    strokes = ge.GLYPH_STROKES.get(ch.upper(), [])
                    cx0 = x0 + ci * int(cw * 0.92) + dx
                    cy0 = y_cursor + li * (lh + 14) + dy
                    all_xs.append(cx0 + cw * 0.5)
                    bbox[0] = min(bbox[0], cx0)
                    bbox[1] = min(bbox[1], cy0)
                    bbox[2] = max(bbox[2], cx0 + cw)
                    bbox[3] = max(bbox[3], cy0 + lh)
                    for st in strokes:
                        pts = []
                        for u, v in st:
                            skew = (0.5 - v) * 18.0 * (-1 if style_idx % 2 == 0 else 1)
                            pts.append((cx0 + u * cw * 0.84 + skew, cy0 + v * lh))
                        rough_line(dr, pts, col, sw, rng, jitter=2.2 if pass_i == 1 else 1.5)
        if style_idx % 3 != 0 and all_xs:
            add_drips(dr, all_xs, bbox[3] - 6, fg, rng, count=int(rng.integers(2, 6)), max_len=55)
        add_tag_flourish(dr, bbox[0], bbox[1], bbox[2], bbox[3], fg, 10, rng, style_idx)
    else:
        # Bold Chiseled / Fraktur / Chancery / Street Marker typography with spray halo & drips
        font_path = [FONT_FRAKTUR, FONT_CHANCERY, FONT_OSWALD, FONT_SERIF][mode % 4]
        if not os.path.exists(font_path):
            font_path = FONT_SANS
        fsize = 138 if len(lines) == 1 else 108
        if max(len(l) for l in lines) >= 7:
            fsize = int(fsize * 0.72)
        elif max(len(l) for l in lines) >= 5:
            fsize = int(fsize * 0.84)
        font = ImageFont.truetype(font_path, fsize)

        # Measure & draw stacked lines centered
        y_start = 95 if len(lines) == 2 else 125
        bbox = [W, H, 0, 0]
        xs = []
        for li, text in enumerate(lines):
            bb = dr.textbbox((0, 0), text, font=font)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            tx = (W - tw) // 2 + int(rng.integers(-16, 16))
            ty = y_start + li * (th + 22)
            bbox[0] = min(bbox[0], tx)
            bbox[1] = min(bbox[1], ty)
            bbox[2] = max(bbox[2], tx + tw)
            bbox[3] = max(bbox[3], ty + th)
            xs.extend([tx + tw * 0.2, tx + tw * 0.5, tx + tw * 0.8])
            # Thick outline + spray drop shadow
            dr.text((tx + 6, ty + 6), text, font=font, fill=(*outline[:3], 220), stroke_width=8, stroke_fill=(*outline[:3], 235))
            dr.text((tx, ty), text, font=font, fill=(*fg[:3], 255), stroke_width=4, stroke_fill=(*outline[:3], 255))

        if style_idx % 2 == 0 and xs:
            add_drips(dr, xs, bbox[3] - 4, fg, rng, count=int(rng.integers(2, 6)), max_len=58)
        add_tag_flourish(dr, bbox[0], bbox[1], bbox[2], bbox[3], fg, 9, rng, style_idx)

        # Slight hand-sprayed tilt & overspray mist
        im = im.rotate(float(rng.uniform(-8, 8)), resample=Image.Resampling.BICUBIC, expand=False)

    # Subtle spray mist / texture
    arr = np.asarray(im)
    im = ge.add_spray_splatter(im, fg, rng, center_mask=arr[:, :, 3], count=45, spread=18)
    return im


def draw_emblem(kind: str, fg, outline, accent, rng):
    """Draws 1 of 30+ authentic street/rail/crew emblems (crowns, stars, tridents, skulls,
    dice, 8-ball, spiderweb, lightning, all-seeing eye, winged wheel, spray can, etc.)."""
    W, H = 560, 440
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx, cy = W // 2, H // 2
    ow = 12
    fw = 8

    def poly_out(pts, fill=fg, out=outline, width=ow):
        if fill is not None:
            dr.polygon(pts, fill=(*fill[:3], 255))
        dr.line(pts + [pts[0]], fill=(*out[:3], 255), width=width, joint="curve")

    if kind == "crown3":
        pts = [(cx - 150, cy + 80), (cx - 175, cy - 85), (cx - 65, cy + 5), (cx, cy - 125),
               (cx + 65, cy + 5), (cx + 175, cy - 85), (cx + 150, cy + 80)]
        poly_out(pts, fill=fg)
        dr.rounded_rectangle([cx - 155, cy + 68, cx + 155, cy + 108], radius=14, fill=(*accent[:3], 255), outline=(*outline[:3], 255), width=ow)
        for jx, jy in [(cx - 175, cy - 85), (cx, cy - 125), (cx + 175, cy - 85)]:
            dr.ellipse([jx - 18, jy - 18, jx + 18, jy + 18], fill=(*accent[:3], 255), outline=(*outline[:3], 255), width=7)
    elif kind == "crown5":
        pts = [(cx - 170, cy + 85), (cx - 195, cy - 65), (cx - 115, cy + 15), (cx - 75, cy - 105),
               (cx - 28, cy + 5), (cx, cy - 135), (cx + 28, cy + 5), (cx + 75, cy - 105),
               (cx + 115, cy + 15), (cx + 195, cy - 65), (cx + 170, cy + 85)]
        poly_out(pts, fill=fg)
        for jx, jy in [(cx - 75, cy - 105), (cx, cy - 135), (cx + 75, cy - 105)]:
            dr.ellipse([jx - 14, jy - 14, jx + 14, jy + 14], fill=(*accent[:3], 255), outline=(*outline[:3], 255), width=6)
    elif kind == "star5":
        pts = []
        for i in range(10):
            r = 148 if i % 2 == 0 else 62
            a = math.radians(-90 + i * 36)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        poly_out(pts, fill=fg)
        dr.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(*accent[:3], 255), outline=(*outline[:3], 255), width=6)
    elif kind == "star_circle":
        dr.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], outline=(*outline[:3], 255), width=24)
        dr.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], outline=(*fg[:3], 255), width=14)
        pts = []
        for i in range(10):
            r = 136 if i % 2 == 0 else 54
            a = math.radians(-90 + i * 36)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        poly_out(pts, fill=fg, width=9)
    elif kind == "trident":
        # Stylized street pitchfork / trident emblem (fictional yard crew mark)
        for col, w in [(outline, 28), (fg, 16)]:
            rough_line(dr, [(cx, cy + 150), (cx, cy - 125)], col, w, rng, 1.5)
            rough_line(dr, [(cx - 105, cy - 105), (cx - 105, cy - 10), (cx, cy + 22), (cx + 105, cy - 10), (cx + 105, cy - 105)], col, w, rng, 1.5)
        for tx, ty in [(cx - 105, cy - 125), (cx, cy - 150), (cx + 105, cy - 125)]:
            poly_out([(tx, ty - 24), (tx - 24, ty + 24), (tx + 24, ty + 24)], fill=accent, width=7)
    elif kind == "skull_bones":
        # Crossbones behind
        for s in (-1, 1):
            p0, p1 = (cx - 140 * s, cy + 115), (cx + 140 * s, cy - 65)
            dr.line([p0, p1], fill=(*outline[:3], 255), width=34)
            dr.line([p0, p1], fill=(*fg[:3], 255), width=20)
            for ex, ey in (p0, p1):
                dr.ellipse([ex - 20, ey - 20, ex + 20, ey + 20], fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=7)
        # Mini skull
        dr.ellipse([cx - 86, cy - 110, cx + 86, cy + 45], fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=11)
        dr.rounded_rectangle([cx - 52, cy + 20, cx + 52, cy + 88], radius=18, fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=10)
        for s in (-1, 1):
            dr.ellipse([cx + s * 34 - 24, cy - 42, cx + s * 34 + 24, cy + 8], fill=(*outline[:3], 255))
        dr.polygon([(cx, cy + 2), (cx - 12, cy + 24), (cx + 12, cy + 24)], fill=(*outline[:3], 255))
        for k in (-28, -9, 10, 29):
            dr.line([(cx + k, cy + 45), (cx + k, cy + 84)], fill=(*outline[:3], 255), width=6)
    elif kind == "eight_ball":
        # Flaming 8-ball
        flames = [(cx - 130, cy + 40), (cx - 170, cy - 40), (cx - 110, cy - 25), (cx - 135, cy - 135),
                  (cx - 50, cy - 70), (cx, cy - 175), (cx + 55, cy - 75), (cx + 135, cy - 135),
                  (cx + 110, cy - 20), (cx + 170, cy - 35), (cx + 125, cy + 50)]
        poly_out(flames, fill=accent, width=9)
        dr.ellipse([cx - 115, cy - 80, cx + 115, cy + 150], fill=(22, 22, 26, 255), outline=(240, 240, 240, 255), width=8)
        dr.ellipse([cx - 52, cy - 20, cx + 52, cy + 84], fill=(246, 246, 244, 255))
        f = ImageFont.truetype(FONT_SANS, 82)
        dr.text((cx - 26, cy - 16), "8", font=f, fill=(20, 20, 24, 255))
    elif kind == "dice":
        for ox, oy, ang, pips in [(-78, 12, -14, 5), (76, -12, 16, 2)]:
            box = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
            bd = ImageDraw.Draw(box)
            bd.rounded_rectangle([32, 32, 188, 188], radius=24, fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=12)
            coords = [(72, 72), (148, 148), (110, 110), (148, 72), (72, 148)][:pips]
            for px, py in coords:
                bd.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(*accent[:3], 255), outline=(*outline[:3], 255), width=4)
            rot = box.rotate(ang, resample=Image.Resampling.BICUBIC, expand=True)
            im.alpha_composite(rot, (cx + ox - rot.width // 2, cy + oy - rot.height // 2))
    elif kind == "spiderweb":
        ox, oy = 70, 55
        spokes = 7
        for i in range(spokes):
            a = math.radians(i * (90 / (spokes - 1)))
            x1, y1 = ox + 360 * math.cos(a), oy + 320 * math.sin(a)
            dr.line([(ox, oy), (x1, y1)], fill=(*outline[:3], 240), width=14)
            dr.line([(ox, oy), (x1, y1)], fill=(*fg[:3], 255), width=7)
        for rad in (75, 145, 220, 295):
            pts = []
            for i in range(spokes):
                a = math.radians(i * (90 / (spokes - 1)))
                pts.append((ox + rad * math.cos(a), oy + rad * 0.9 * math.sin(a)))
                if i < spokes - 1:
                    am = math.radians((i + 0.5) * (90 / (spokes - 1)))
                    pts.append((ox + rad * 0.84 * math.cos(am), oy + rad * 0.76 * math.sin(am)))
            dr.line(pts, fill=(*outline[:3], 235), width=13)
            dr.line(pts, fill=(*fg[:3], 255), width=6)
    elif kind == "all_seeing_eye":
        tri = [(cx, cy - 145), (cx - 170, cy + 125), (cx + 170, cy + 125)]
        poly_out(tri, fill=fg, width=12)
        dr.pieslice([cx - 95, cy - 45, cx + 95, cy + 95], 200, 340, fill=(248, 248, 244, 255), outline=(*outline[:3], 255), width=9)
        dr.ellipse([cx - 88, cy - 15, cx + 88, cy + 68], fill=(248, 248, 244, 255), outline=(*outline[:3], 255), width=9)
        dr.ellipse([cx - 32, cy - 5, cx + 32, cy + 59], fill=(*accent[:3], 255), outline=(*outline[:3], 255), width=7)
        dr.ellipse([cx - 13, cy + 14, cx + 13, cy + 40], fill=(16, 16, 20, 255))
        for a in range(-150, -25, 25):
            r = math.radians(a)
            dr.line([(cx + 120 * math.cos(r), cy - 30 + 115 * math.sin(r)), (cx + 175 * math.cos(r), cy - 30 + 165 * math.sin(r))], fill=(*accent[:3], 245), width=8)
    elif kind == "lightning":
        pts = [(cx + 25, cy - 165), (cx - 85, cy + 15), (cx - 10, cy + 15), (cx - 55, cy + 165),
               (cx + 95, cy - 25), (cx + 18, cy - 25)]
        poly_out(pts, fill=fg, width=12)
    elif kind == "circle_a":
        dr.ellipse([cx - 135, cy - 135, cx + 135, cy + 135], outline=(*outline[:3], 255), width=26)
        dr.ellipse([cx - 135, cy - 135, cx + 135, cy + 135], outline=(*fg[:3], 255), width=15)
        for col, w in [(outline, 28), (fg, 16)]:
            rough_line(dr, [(cx - 105, cy + 140), (cx, cy - 158), (cx + 105, cy + 140)], col, w, rng, 2.0)
            rough_line(dr, [(cx - 135, cy + 28), (cx + 145, cy - 12)], col, w, rng, 2.0)
    elif kind == "broken_heart":
        left_h = [(cx - 6, cy + 135), (cx - 155, cy - 10), (cx - 145, cy - 105), (cx - 65, cy - 130), (cx - 6, cy - 68), (cx - 26, cy - 12), (cx + 8, cy + 32), (cx - 18, cy + 82)]
        right_h = [(cx + 12, cy + 135), (cx + 162, cy - 10), (cx + 152, cy - 105), (cx + 72, cy - 130), (cx + 12, cy - 68), (cx - 8, cy - 12), (cx + 26, cy + 32), (cx, cy + 82)]
        poly_out(left_h, fill=fg, width=10)
        poly_out(right_h, fill=fg, width=10)
        add_drips(dr, [cx - 80, cx, cx + 80], cy + 90, fg, rng, count=4, max_len=55)
    elif kind == "spade":
        pts = [(cx, cy - 145), (cx - 125, cy + 15), (cx - 105, cy + 82), (cx - 25, cy + 68), (cx - 48, cy + 142),
               (cx + 48, cy + 142), (cx + 25, cy + 68), (cx + 105, cy + 82), (cx + 125, cy + 15)]
        poly_out(pts, fill=fg, width=11)
        f = ImageFont.truetype(FONT_SERIF, 72)
        dr.text((cx - 24, cy - 42), "A", font=f, fill=(*accent[:3], 255))
    elif kind == "spray_can":
        dr.rounded_rectangle([cx - 68, cy - 60, cx + 68, cy + 145], radius=16, fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=11)
        dr.pieslice([cx - 68, cy - 115, cx + 68, cy - 5], 180, 360, fill=(215, 222, 232, 255), outline=(*outline[:3], 255), width=10)
        dr.rectangle([cx - 18, cy - 145, cx + 18, cy - 110], fill=(246, 246, 244, 255), outline=(*outline[:3], 255), width=7)
        dr.rectangle([cx - 62, cy - 5, cx + 62, cy + 72], fill=(*accent[:3], 255), outline=(*outline[:3], 255), width=7)
        # Spray burst lines
        for a in (-35, -18, 0, 18, 35):
            r = math.radians(a)
            dr.line([(cx + 30, cy - 128), (cx + 30 + 95 * math.cos(r), cy - 128 + 95 * math.sin(r))], fill=(*accent[:3], 245), width=7)
    elif kind == "winged_wheel":
        # Classic railroad winged wheel!
        for s in (-1, 1):
            for k in range(3):
                pts = [(cx + s * 62, cy - 35 + k * 28), (cx + s * (215 - k * 24), cy - 75 + k * 34),
                       (cx + s * (185 - k * 24), cy - 35 + k * 34), (cx + s * 62, cy - 10 + k * 26)]
                poly_out(pts, fill=accent, width=7)
        dr.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=12)
        dr.ellipse([cx - 56, cy - 56, cx + 56, cy + 56], fill=(0, 0, 0, 0), outline=(*outline[:3], 255), width=9)
        for a in range(0, 180, 45):
            r = math.radians(a)
            dr.line([(cx - 56 * math.cos(r), cy - 56 * math.sin(r)), (cx + 56 * math.cos(r), cy + 56 * math.sin(r))], fill=(*outline[:3], 255), width=8)
        dr.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(*accent[:3], 255), outline=(*outline[:3], 255), width=6)
    elif kind == "diamond":
        pts = [(cx - 115, cy - 75), (cx + 115, cy - 75), (cx + 165, cy - 5), (cx, cy + 145), (cx - 165, cy - 5)]
        poly_out(pts, fill=fg, width=11)
        dr.line([(cx - 165, cy - 5), (cx + 165, cy - 5)], fill=(*outline[:3], 255), width=8)
        dr.line([(cx - 58, cy - 75), (cx - 48, cy - 5), (cx, cy + 145), (cx + 48, cy - 5), (cx + 58, cy - 75)], fill=(*outline[:3], 255), width=8)
    elif kind == "peace":
        dr.ellipse([cx - 135, cy - 135, cx + 135, cy + 135], outline=(*outline[:3], 255), width=26)
        dr.ellipse([cx - 135, cy - 135, cx + 135, cy + 135], outline=(*fg[:3], 255), width=15)
        for col, w in [(outline, 24), (fg, 14)]:
            dr.line([(cx, cy - 135), (cx, cy + 135)], fill=(*col[:3], 255), width=w)
            dr.line([(cx, cy), (cx - 95, cy + 95)], fill=(*col[:3], 255), width=w)
            dr.line([(cx, cy), (cx + 95, cy + 95)], fill=(*col[:3], 255), width=w)
    elif kind == "devil_horns":
        # Grinning little devil emblem with horns & pointed tail
        dr.polygon([(cx - 85, cy - 55), (cx - 140, cy - 150), (cx - 35, cy - 95)], fill=(*accent[:3], 255), outline=(*outline[:3], 255))
        dr.polygon([(cx + 85, cy - 55), (cx + 140, cy - 150), (cx + 35, cy - 95)], fill=(*accent[:3], 255), outline=(*outline[:3], 255))
        dr.ellipse([cx - 102, cy - 95, cx + 102, cy + 105], fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=11)
        dr.polygon([(cx - 65, cy - 28), (cx - 18, cy - 8), (cx - 58, cy + 10)], fill=(*accent[:3], 255), outline=(*outline[:3], 255))
        dr.polygon([(cx + 65, cy - 28), (cx + 18, cy - 8), (cx + 58, cy + 10)], fill=(*accent[:3], 255), outline=(*outline[:3], 255))
        dr.arc([cx - 65, cy + 8, cx + 65, cy + 80], 15, 165, fill=(*outline[:3], 255), width=12)
    elif kind == "moon_stars":
        dr.ellipse([cx - 120, cy - 125, cx + 120, cy + 115], fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=10)
        # Cut crescent using temp mask
        cut = Image.new("L", (W, H), 255)
        cd = ImageDraw.Draw(cut)
        cd.ellipse([cx - 55, cy - 145, cx + 155, cy + 75], fill=0)
        arr = np.asarray(im).copy()
        arr[:, :, 3] = np.minimum(arr[:, :, 3], np.asarray(cut))
        im = Image.fromarray(arr, "RGBA")
        dr = ImageDraw.Draw(im)
        for sx, sy, sr in [(cx + 85, cy - 75, 36), (cx + 125, cy + 25, 24), (cx + 42, cy - 10, 20)]:
            ge.draw_sparkle(dr, sx, sy, sr, (*accent[:3], 255))
    elif kind == "crossed_arrows":
        for s in (-1, 1):
            p0, p1 = (cx - 145 * s, cy + 115), (cx + 145 * s, cy - 115)
            dr.line([p0, p1], fill=(*outline[:3], 255), width=26)
            dr.line([p0, p1], fill=(*fg[:3], 255), width=14)
            # Arrowhead at p1
            ax, ay = p1
            poly_out([(ax + 12 * s, ay - 10), (ax - 44 * s, ay - 8), (ax - 12 * s, ay + 40)], fill=accent, width=7)
            # Fletching at p0
            fx, fy = p0
            dr.line([(fx, fy), (fx + 35 * s, fy + 10)], fill=(*fg[:3], 255), width=10)
            dr.line([(fx, fy), (fx + 8 * s, fy - 36)], fill=(*fg[:3], 255), width=10)
    elif kind == "compass":
        for rot, r_out, col in [(0, 150, fg), (45, 102, accent)]:
            pts = []
            for i in range(8):
                r = r_out if i % 2 == 0 else r_out * 0.28
                a = math.radians(rot + i * 45)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            poly_out(pts, fill=col, width=8)
        dr.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(*outline[:3], 255))
    elif kind == "bat":
        pts = [(cx, cy - 48), (cx - 22, cy - 78), (cx - 32, cy - 35), (cx - 105, cy - 88), (cx - 210, cy - 42),
               (cx - 155, cy + 52), (cx - 115, cy + 18), (cx - 72, cy + 68), (cx - 35, cy + 32), (cx, cy + 78),
               (cx + 35, cy + 32), (cx + 72, cy + 68), (cx + 115, cy + 18), (cx + 155, cy + 52),
               (cx + 210, cy - 42), (cx + 105, cy - 88), (cx + 32, cy - 35), (cx + 22, cy - 78)]
        poly_out(pts, fill=fg, width=10)
        for s in (-1, 1):
            dr.ellipse([cx + s * 14 - 6, cy - 34, cx + s * 14 + 6, cy - 22], fill=(*accent[:3], 255))
    elif kind == "ghost":
        pts = [(cx - 95, cy + 125), (cx - 95, cy - 35), (cx - 75, cy - 115), (cx, cy - 145),
               (cx + 75, cy - 115), (cx + 95, cy - 35), (cx + 95, cy + 125),
               (cx + 55, cy + 88), (cx + 20, cy + 132), (cx - 18, cy + 88), (cx - 58, cy + 132)]
        poly_out(pts, fill=fg, width=10)
        for s in (-1, 1):
            dr.ellipse([cx + s * 34 - 16, cy - 55, cx + s * 34 + 16, cy - 12], fill=(*outline[:3], 255))
        dr.ellipse([cx - 22, cy + 10, cx + 22, cy + 56], fill=(*outline[:3], 255))
    elif kind == "alien":
        pts = [(cx, cy - 145), (cx - 110, cy - 85), (cx - 118, cy + 10), (cx - 48, cy + 125),
               (cx, cy + 148), (cx + 48, cy + 125), (cx + 118, cy + 10), (cx + 110, cy - 85)]
        poly_out(pts, fill=fg, width=11)
        for s in (-1, 1):
            ep = [(cx + s * 22, cy + 15), (cx + s * 86, cy - 38), (cx + s * 72, cy + 28)]
            dr.polygon(ep, fill=(*outline[:3], 255))
            dr.ellipse([cx + s * 56 - 10, cy - 18, cx + s * 56 + 10, cy + 2], fill=(246, 246, 244, 210))
    elif kind == "anchor":
        for col, w in [(outline, 28), (fg, 16)]:
            dr.ellipse([cx - 32, cy - 145, cx + 32, cy - 81], outline=(*col[:3], 255), width=w - 6)
            dr.line([(cx, cy - 85), (cx, cy + 130)], fill=(*col[:3], 255), width=w)
            dr.line([(cx - 88, cy - 42), (cx + 88, cy - 42)], fill=(*col[:3], 255), width=w - 2)
            dr.arc([cx - 125, cy - 30, cx + 125, cy + 132], 15, 165, fill=(*col[:3], 255), width=w)
        for s in (-1, 1):
            poly_out([(cx + s * 135, cy + 25), (cx + s * 95, cy + 48), (cx + s * 125, cy + 82)], fill=accent, width=6)
    elif kind == "horseshoe":
        dr.arc([cx - 125, cy - 125, cx + 125, cy + 135], 345, 195, fill=(*outline[:3], 255), width=42)
        dr.arc([cx - 125, cy - 125, cx + 125, cy + 135], 345, 195, fill=(*fg[:3], 255), width=26)
        for a in (20, 60, 120, 160):
            r = math.radians(a)
            px, py = cx + 104 * math.cos(r), cy + 5 + 108 * math.sin(r)
            dr.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(*outline[:3], 255))
    elif kind == "toxic":
        for base_a in (90, 210, 330):
            dr.pieslice([cx - 142, cy - 142, cx + 142, cy + 142], base_a - 32, base_a + 32, fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=9)
        dr.ellipse([cx - 42, cy - 42, cx + 42, cy + 42], fill=(*outline[:3], 255))
        dr.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(*accent[:3], 255))
    elif kind == "bomb":
        dr.ellipse([cx - 102, cy - 68, cx + 102, cy + 136], fill=(24, 24, 28, 255), outline=(*outline[:3], 255), width=8)
        dr.rectangle([cx - 28, cy - 95, cx + 28, cy - 62], fill=(*fg[:3], 255), outline=(*outline[:3], 255), width=8)
        rough_line(dr, [(cx, cy - 95), (cx + 25, cy - 135), (cx + 75, cy - 145)], (232, 212, 165), 11, rng, 2.0)
        ge.draw_sparkle(dr, cx + 82, cy - 148, 42, (*accent[:3], 255))
        dr.arc([cx - 72, cy - 42, cx + 20, cy + 48], 195, 265, fill=(245, 245, 245, 210), width=12)
    else:  # "barbed_wire"
        for col, w in [(outline, 18), (fg, 9)]:
            rough_line(dr, [(35, cy - 10), (W - 35, cy + 8)], col, w, rng, 2.5)
            rough_line(dr, [(35, cy + 12), (W - 35, cy - 12)], col, w, rng, 2.5)
        for bx in (140, 280, 420):
            for col, w in [(outline, 16), (accent, 8)]:
                dr.line([(bx - 26, cy - 48), (bx + 26, cy + 48)], fill=(*col[:3], 255), width=w)
                dr.line([(bx + 26, cy - 48), (bx - 26, cy + 48)], fill=(*col[:3], 255), width=w)

    im = im.rotate(float(rng.uniform(-9, 9)), resample=Image.Resampling.BICUBIC, expand=False)
    arr = np.asarray(im)
    im = ge.add_spray_splatter(im, fg, rng, center_mask=arr[:, :, 3], count=40, spread=18)
    return im


def draw_chalk_micro(title: str, icon: str, col, rng):
    """Authentic oil-stick / Markal wax-chalk micro-moniker or hobo rail sign."""
    W, H = 640, 380
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx, cy = 145, 185

    if icon == "hat":
        rough_line(dr, [(cx - 95, cy + 20), (cx + 95, cy + 15)], col, 10, rng, 2.5, chalk=True)
        rough_line(dr, [(cx - 58, cy + 18), (cx - 42, cy - 58), (cx, cy - 35), (cx + 42, cy - 58), (cx + 58, cy + 15)], col, 9, rng, 2.5, chalk=True)
    elif icon == "lantern":
        rough_line(dr, [(cx - 32, cy - 68), (cx + 32, cy - 68), (cx + 42, cy + 45), (cx - 42, cy + 45), (cx - 32, cy - 68)], col, 8, rng, 2.0, chalk=True)
        rough_line(dr, [(cx - 45, cy - 68), (cx, cy - 108), (cx + 45, cy - 68)], col, 8, rng, 2.0, chalk=True)
        rough_line(dr, [(cx, cy - 32), (cx, cy + 18)], col, 9, rng, 1.5, chalk=True)
    elif icon == "loco":
        rough_line(dr, [(cx - 80, cy + 25), (cx + 85, cy + 25), (cx + 85, cy - 32), (cx + 25, cy - 32), (cx + 25, cy - 68), (cx - 35, cy - 68), (cx - 35, cy - 28), (cx - 80, cy - 28), (cx - 80, cy + 25)], col, 8, rng, 2.0, chalk=True)
        rough_line(dr, [(cx - 65, cy - 28), (cx - 72, cy - 78), (cx - 48, cy - 78), (cx - 55, cy - 28)], col, 7, rng, 1.8, chalk=True)
        for wx in (cx - 52, cx - 8, cx + 42):
            dr.ellipse([wx - 20, cy + 18, wx + 20, cy + 58], outline=(*col[:3], 220), width=7)
    elif icon == "cat":
        dr.ellipse([cx - 58, cy - 48, cx + 58, cy + 58], outline=(*col[:3], 225), width=8)
        rough_line(dr, [(cx - 48, cy - 32), (cx - 56, cy - 92), (cx - 12, cy - 48)], col, 8, rng, 2.0, chalk=True)
        rough_line(dr, [(cx + 48, cy - 32), (cx + 56, cy - 92), (cx + 12, cy - 48)], col, 8, rng, 2.0, chalk=True)
        for s in (-1, 1):
            dr.ellipse([cx + s * 22 - 8, cy - 12, cx + s * 22 + 8, cy + 4], fill=(*col[:3], 235))
            rough_line(dr, [(cx + s * 42, cy + 14), (cx + s * 92, cy + 6)], col, 6, rng, 1.5, chalk=True)
            rough_line(dr, [(cx + s * 42, cy + 24), (cx + s * 90, cy + 32)], col, 6, rng, 1.5, chalk=True)
    elif icon == "hobo_safe":
        # Classic hobo code: crossed circles / triangle with hands / cat sign
        dr.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], outline=(*col[:3], 230), width=8)
        rough_line(dr, [(cx - 75, cy), (cx + 75, cy)], col, 8, rng, 2.0, chalk=True)
        rough_line(dr, [(cx, cy - 75), (cx, cy + 75)], col, 8, rng, 2.0, chalk=True)
    elif icon == "hobo_water":
        for dy in (-35, 0, 35):
            pts = [(cx - 78 + k * 26, cy + dy + (14 if k % 2 == 0 else -14)) for k in range(7)]
            rough_line(dr, pts, col, 8, rng, 1.8, chalk=True)
    elif icon == "mug":
        rough_line(dr, [(cx - 48, cy - 45), (cx - 48, cy + 52), (cx + 38, cy + 52), (cx + 38, cy - 45), (cx - 48, cy - 45)], col, 8, rng, 2.0, chalk=True)
        dr.arc([cx + 18, cy - 28, cx + 74, cy + 32], 270, 90, fill=(*col[:3], 225), width=8)
        for sx in (-20, 4, 24):
            rough_line(dr, [(cx + sx, cy - 58), (cx + sx - 8, cy - 82), (cx + sx + 6, cy - 105)], col, 6, rng, 1.8, chalk=True)
    elif icon == "owl":
        dr.ellipse([cx - 56, cy - 62, cx + 56, cy + 68], outline=(*col[:3], 230), width=8)
        for s in (-1, 1):
            dr.ellipse([cx + s * 24 - 20, cy - 35, cx + s * 24 + 20, cy + 5], outline=(*col[:3], 235), width=7)
            dr.ellipse([cx + s * 24 - 6, cy - 21, cx + s * 24 + 6, cy - 9], fill=(*col[:3], 240))
        rough_line(dr, [(cx - 12, cy + 10), (cx, cy + 32), (cx + 12, cy + 10)], col, 7, rng, 1.5, chalk=True)
    else:  # "bindle"
        rough_line(dr, [(cx - 88, cy + 48), (cx + 88, cy - 68)], col, 9, rng, 2.0, chalk=True)
        dr.ellipse([cx + 28, cy - 46, cx + 92, cy + 22], outline=(*col[:3], 230), width=8)

    # Chalk hand-written label to the right
    f = ImageFont.truetype(FONT_CHANCERY if os.path.exists(FONT_CHANCERY) else FONT_SANS, 62)
    lines = title.split("\n")
    y0 = 115 if len(lines) == 2 else 148
    for li, ln in enumerate(lines):
        dr.text((255, y0 + li * 74), ln, font=f, fill=(*col[:3], 235))
    rough_line(dr, [(255, y0 + len(lines) * 74 + 6), (595, y0 + len(lines) * 74 - 4)], col, 6, rng, 2.5, chalk=True)
    im = im.rotate(float(rng.uniform(-6, 6)), resample=Image.Resampling.BICUBIC, expand=False)
    return im


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rng = np.random.default_rng(20260201)
    meta = []
    idx = 0
    sheet_samples = []

    def emit(im, name):
        nonlocal idx
        idx += 1
        fid = f"sc_{idx:03d}"
        path = os.path.join(OUT_DIR, fid + ".png")
        w, h = trim_and_save(im, path)
        meta.append({
            "id": fid,
            "name": name,
            "category": "Scribbles",
            "role": "scribble",
            "weight": 10,
            "aspect": round(w / max(h, 1), 3),
        })
        if idx <= 30 or idx % 8 == 0:
            sheet_samples.append((fid, path))

    # 1. Iconic Ozzy-car corner tributes + 73 fictional crew initial tags (75 total)
    crew_tags = [
        (["BAMC", "DB"], "Crimson", 0),   # Direct tribute to upper-left of user's Ozzy gondola!
        (["CYFI"],       "Orange",  2),   # Direct tribute to upper-left of user's Ozzy gondola!
        (["KTS", "CRW"], "White",   0), (["FR8", "KNG"], "Yellow",  1), (["YRD", "DOG"], "Cyan",    2),
        (["RKC"],        "Crimson", 3), (["VEX", "94"],  "Lime",    4), (["DRK", "SD"],  "White",   0),
        (["SKR"],        "Pink",    1), (["JNX", "XL"],  "Orange",  2), (["LCO"],        "Silver",  3),
        (["MOW", "78"],  "Yellow",  4), (["XTR"],        "Cyan",    0), (["BTL", "CR"],  "Crimson", 1),
        (["RAW"],        "White",   2), (["ZED", "04"],  "Gold",    3), (["F8L"],        "Coral",   4),
        (["KRS", "NY"],  "Sky",     0), (["TMX"],        "Lime",    1), (["AOK", "LA"],  "Orange",  2),
        (["RNR", "82"],  "White",   3), (["BKR"],        "Crimson", 4), (["DTR", "MI"],  "Yellow",  0),
        (["VLT"],        "Cyan",    1), (["WST", "BD"],  "Silver",  2), (["EST", "SD"],  "Pink",    3),
        (["NTH", "LN"],  "White",   4), (["STH", "MN"],  "Gold",    0), (["CRW", "07"],  "Crimson", 1),
        (["BLK", "DM"],  "Black",   2), (["SLK"],        "Cyan",    3), (["HVK", "99"],  "Orange",  4),
        (["MTH"],        "White",   0), (["RTR", "68"],  "Yellow",  1), (["VND"],        "Lime",    2),
        (["GRT", "86"],  "Silver",  3), (["SWT"],        "Pink",    4), (["KNG", "77"],  "Gold",    0),
        (["BNK"],        "Crimson", 1), (["FLX", "02"],  "Sky",     2), (["ZST"],        "Lime",    3),
        (["CRK", "91"],  "Orange",  4), (["DSK"],        "White",   0), (["RLR", "54"],  "Yellow",  1),
        (["SHK"],        "Cyan",    2), (["PHN", "89"],  "Coral",   3), (["GHO"],        "White",   4),
        (["HZR", "13"],  "Lime",    0), (["KBR"],        "Crimson", 1), (["DZN", "97"],  "Gold",    2),
        (["VTX"],        "Sky",     3), (["SNK", "44"],  "Orange",  4), (["RBL"],        "Crimson", 0),
        (["CHM", "76"],  "Silver",  1), (["KRZ"],        "Yellow",  2), (["OZK", "84"],  "Pink",    3),
        (["BRK"],        "White",   4), (["TRK", "09"],  "Cyan",    0), (["SPK"],        "Coral",   1),
        (["MXR", "33"],  "Lime",    2), (["PRX"],        "Gold",    3), (["QWK", "21"],  "Orange",  4),
        (["JGR"],        "Crimson", 0), (["WLF", "95"],  "White",   1), (["HND"],        "Yellow",  2),
        (["BMB", "05"],  "Pink",    3), (["STN"],        "Silver",  4), (["LNR", "79"],  "Sky",     0),
        (["MTR"],        "Orange",  1), (["CYN", "66"],  "Cyan",    2), (["VPR"],        "Lime",    3),
        (["DRG", "81"],  "Crimson", 4), (["TGR"],        "Gold",    0), (["RVR", "92"],  "White",   1),
        (["NRX", "FR8"], "Yellow",  2),
    ]
    col_map = {n: (fg, out) for n, fg, out in INK_COLORS}
    for ci, (lines, cname, st) in enumerate(crew_tags):
        fg, out = col_map[cname]
        im = render_crew_tag(lines, fg, out, rng, st, use_font=(0 if ci < 2 else None))
        label = " ".join(lines)
        emit(im, f"{label} ({cname} Crew Tag)")

    # 2. Street & Freight Crew Emblems / Symbols (65 total)
    emblem_specs = [
        ("crown3", "3-Point Street Crown"), ("crown5", "5-Point King Crown"), ("star5", "5-Point Street Star"),
        ("star_circle", "Circled Crew Star"), ("trident", "Yard Trident Emblem"), ("skull_bones", "Skull & Crossbones"),
        ("eight_ball", "Flaming 8-Ball"), ("dice", "Rolling Yard Dice"), ("spiderweb", "Corner Spiderweb"),
        ("all_seeing_eye", "All-Seeing Pyramid"), ("lightning", "High-Voltage Bolt"), ("circle_a", "Outlaw Circle-A"),
        ("broken_heart", "Dripping Broken Heart"), ("spade", "Ace of Spades"), ("spray_can", "Spraying Aerosol Can"),
        ("winged_wheel", "Winged Rail Wheel"), ("diamond", "Street Diamond"), ("peace", "Dripping Peace Sign"),
        ("devil_horns", "Yard Devil Grin"), ("moon_stars", "Crescent Moon & Stars"), ("crossed_arrows", "Crossed Crew Arrows"),
        ("compass", "Freight Compass Star"), ("bat", "Night Bat Silhouette"), ("ghost", "Railroad Ghost"),
        ("alien", "Yard Alien Head"), ("anchor", "Harbor Freight Anchor"), ("horseshoe", "Lucky Iron Horseshoe"),
        ("toxic", "Hazard Trefoil"), ("bomb", "Lit Cartoon Bomb"), ("barbed_wire", "Barbed Wire Cut"),
    ]
    for ei in range(65):
        kind, title = emblem_specs[ei % len(emblem_specs)]
        cname, fg, out = INK_COLORS[(ei * 3 + 1) % len(INK_COLORS)]
        _, acc, _ = INK_COLORS[(ei * 5 + 4) % len(INK_COLORS)]
        im = draw_emblem(kind, fg, out, acc, rng)
        emit(im, f"{title} ({cname})")

    # 3. Rail Yard Dates, Area Codes & Milepost Scribbles (35 total)
    yard_codes = [
        "'54", "'68", "'76", "'79", "'82", "'84", "'89", "'91", "'94", "'97", "'99",
        "02", "04", "07", "13", "23", "42", "77", "95",
        "212", "213", "312", "313", "404", "415", "504", "505", "617", "702", "713", "718", "720",
        "MP 42", "YRD 4", "TRK 9",
    ]
    for yi, code in enumerate(yard_codes):
        cname, fg, out = INK_COLORS[(yi * 2 + 0) % len(INK_COLORS)]
        im = render_crew_tag([code], fg, out, rng, yi + 1, use_font=(1 + yi % 3))
        emit(im, f"{code} ({cname} Stamp)")

    # 4. Oil-Stick / Chalk Micro-Monikers & Hobo Rail Signs (35 total)
    chalk_specs = [
        ("KILROY\nWAS HERE", "hat"), ("TEX\n'58", "hat"), ("DUSTY\n'62", "hat"), ("RED\n'51", "hat"),
        ("HANK\n'54", "lantern"), ("NIGHT\nSHIFT", "lantern"), ("YARD\nLIGHT", "lantern"), ("SOLO\n'66", "lantern"),
        ("STEAM\nKING", "loco"), ("IRON\nROAD", "loco"), ("4-8-4\nBOUND", "loco"), ("FAST\nFR8", "loco"),
        ("STRAY\nCAT '68", "cat"), ("ALLEY\nTOM", "cat"), ("BLACK\nCAT '73", "cat"), ("LUCKY\nPAW", "cat"),
        ("SAFE\nCAMP", "hobo_safe"), ("KIND\nTOWN", "hobo_safe"), ("GOOD\nYARD", "hobo_safe"), ("OPEN\nDOOR", "hobo_safe"),
        ("GOOD\nWATER", "hobo_water"), ("RIVER\nBEND", "hobo_water"), ("CREEK\nSIDE", "hobo_water"), ("RAIN\nLINE", "hobo_water"),
        ("HOT\nJAVA", "mug"), ("BLACK\nCOFFEE", "mug"), ("MORNING\nRUN", "mug"), ("TIN\nCUP '59", "mug"),
        ("NIGHT\nOWL '64", "owl"), ("HOOT\n'71", "owl"), ("DARK\nWOODS", "owl"), ("WISE\nEYES", "owl"),
        ("RAMBLIN'\nJOE", "bindle"), ("WEST\nBOUND", "bindle"), ("DRIFTER\n'57", "bindle"),
    ]
    for ci, (txt, icon) in enumerate(chalk_specs):
        cname, col = CHALK_COLORS[ci % len(CHALK_COLORS)]
        im = draw_chalk_micro(txt, icon, col, rng)
        clean_t = txt.replace("\n", " ")
        emit(im, f"{clean_t} ({cname})")

    # 5. Mini One-Line Yard Slogans & Handstyles (40 total)
    slogans = [
        "STAY UP", "ALL CITY", "YARD KINGS", "NO RULES", "LONE WOLF", "EAST SIDE", "WEST BOUND", "ROLL DEEP",
        "DEAD END", "IRON CREW", "FR8 LIFE", "NIGHT RUN", "NO FEAR", "BORN FREE", "RUST BELT", "STEEL CITY",
        "BOXCAR KID", "HIGHBALL", "RUN WILD", "LAST TRAIN", "STEEL HORSE", "COAL DUST", "YARD DOG", "GHOST LINE",
        "DARK HORSE", "RED LINE", "BLUE LINE", "OUTLAW", "BANDIT", "NOMAD", "DRIFTER", "RAMBLER",
        "PHANTOM", "REAPER", "VANDAL", "ROGUE", "REBEL", "CHAOS", "FURY", "BLITZ",
    ]
    for si, word in enumerate(slogans):
        cname, fg, out = INK_COLORS[(si * 5 + 2) % len(INK_COLORS)]
        parts = word.split(" ") if len(word) > 7 and " " in word else [word]
        im = render_crew_tag(parts, fg, out, rng, si, use_font=(si % 4))
        emit(im, f"{word} ({cname} Scribble)")

    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    # Build a 6x5 visual contact sheet on dark charcoal railcar background for inspection!
    cols, rows = 6, 5
    cw, ch = 220, 145
    sheet = Image.new("RGB", (cols * cw, rows * ch), (38, 42, 48))
    for i, (fid, p) in enumerate(sheet_samples[: cols * rows]):
        r, c = divmod(i, cols)
        tile = Image.open(p).convert("RGBA")
        tile.thumbnail((cw - 16, ch - 16), Image.Resampling.LANCZOS)
        px = c * cw + (cw - tile.width) // 2
        py = r * ch + (ch - tile.height) // 2
        sheet.paste(tile, (px, py), tile)
    os.makedirs(os.path.dirname(SHEET_PATH), exist_ok=True)
    sheet.save(SHEET_PATH)
    total_kb = sum(os.path.getsize(os.path.join(OUT_DIR, m["id"] + ".png")) for m in meta) / 1024
    print(f"Generated {len(meta)} yard scribbles! Total disk size: {total_kb:.1f} KB ({total_kb/len(meta):.1f} KB avg)")
    print(f"Saved contact sheet to {SHEET_PATH}")


if __name__ == "__main__":
    main()
