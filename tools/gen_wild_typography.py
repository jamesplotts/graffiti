"""Generates 20 wild-typography & centerpiece freight mural overlays directly inspired
by legendary railcar styles:
  1. ICHABOD-style towering sill-to-eave architectural blockbuster wholecars + skull (4)
  2. SLAYER-style razor-chiseled angular metal/gothic black-on-white end-to-ends (4)
  3. KAZE/SORROW-style blazing flames + giant crowned skull + Blackletter tattoo scrolls (4)
  4. Day-of-the-Dead Sugar Skull & Razor-White Slashing Wildstyle Hopper tributes (4)
  5. Heavy Slab-Serif Poster + Flame-Top end-to-ends (4)
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graffiti_engine as ge
import gen_end_to_ends as e2e

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Graffiti", "Images")

FONT_FRAKTUR = "/usr/share/fonts/truetype/lyx/eufm10.ttf"
FONT_CHANCERY = "/usr/share/fonts/truetype/uralic/chanui__.ttf"
FONT_SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def draw_detailed_skull(w, h, base_col=(244, 240, 232), shade_col=(165, 168, 178), eye_col=(14, 14, 18), sugar=False, crowned=False, crown_col=(248, 198, 42), rng=None):
    """High-detail shaded anatomical/graffiti skull (plain, crowned, or Day-of-the-Dead sugar skull)."""
    if rng is None:
        rng = np.random.default_rng(1)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx = w // 2
    cy = int(h * (0.56 if crowned else 0.48))
    rx = int(w * 0.29)
    ry = int(h * (0.28 if crowned else 0.34))

    # Cranium + cheekbones + jaw
    dr.ellipse([cx - rx, cy - ry, cx + rx, cy + int(ry * 0.72)], fill=(*base_col, 255), outline=(14, 14, 18, 255), width=12)
    cheek_poly = [
        (cx - int(rx * 0.96), cy + int(ry * 0.10)),
        (cx - int(rx * 1.02), cy + int(ry * 0.56)),
        (cx - int(rx * 0.66), cy + int(ry * 0.85)),
        (cx - int(rx * 0.58), cy + int(ry * 1.32)),
        (cx, cy + int(ry * 1.44)),
        (cx + int(rx * 0.58), cy + int(ry * 1.32)),
        (cx + int(rx * 0.66), cy + int(ry * 0.85)),
        (cx + int(rx * 1.02), cy + int(ry * 0.56)),
        (cx + int(rx * 0.96), cy + int(ry * 0.10)),
    ]
    dr.polygon(cheek_poly, fill=(*base_col, 255))
    dr.line(cheek_poly, fill=(14, 14, 18, 255), width=11, joint="curve")

    # Anatomical shading under temples, cheekbones & brow ridge
    dr.arc([cx - rx + 14, cy - ry + 14, cx + rx - 14, cy + int(ry * 0.65)], 190, 350, fill=(255, 255, 255, 180), width=14)
    dr.polygon([(cx - int(rx * 0.92), cy + int(ry * 0.22)), (cx - int(rx * 0.62), cy + int(ry * 0.55)), (cx - int(rx * 0.82), cy + int(ry * 0.72))], fill=(*shade_col, 195))
    dr.polygon([(cx + int(rx * 0.92), cy + int(ry * 0.22)), (cx + int(rx * 0.62), cy + int(ry * 0.55)), (cx + int(rx * 0.82), cy + int(ry * 0.72))], fill=(*shade_col, 195))

    # Deep sculpted eye sockets
    for sgn in (-1, 1):
        ex = cx + sgn * int(rx * 0.42)
        ey = cy + int(ry * 0.16)
        erx, ery = int(rx * 0.30), int(ry * 0.28)
        if sugar:
            # Scalloped marigold petals around sugar skull eyes
            for a in range(0, 360, 30):
                rad = math.radians(a)
                px, py = ex + int((erx + 12) * math.cos(rad)), ey + int((ery + 12) * math.sin(rad))
                dr.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(242, 62, 145, 255), outline=(14, 14, 18, 255), width=3)
        dr.ellipse([ex - erx, ey - ery, ex + erx, ey + ery], fill=(*eye_col, 255), outline=(14, 14, 18, 255), width=8)
        if sugar:
            dr.ellipse([ex - erx // 2, ey - ery // 2, ex + erx // 2, ey + ery // 2], outline=(65, 235, 245, 255), width=6)
            ge.draw_sparkle(dr, ex, ey, erx // 2, (255, 224, 52, 245))

    # Nasal cavity (inverted heart/spade)
    ny = cy + int(ry * 0.58)
    dr.polygon([(cx, ny - int(ry * 0.22)), (cx - int(rx * 0.18), ny + int(ry * 0.16)), (cx, ny + int(ry * 0.06)), (cx + int(rx * 0.18), ny + int(ry * 0.16))], fill=(14, 14, 18, 255))

    # Grinning anatomical teeth row
    ty0 = cy + int(ry * 0.90)
    ty1 = cy + int(ry * 1.30)
    dr.rounded_rectangle([cx - int(rx * 0.52), ty0, cx + int(rx * 0.52), ty1], radius=16, fill=(248, 244, 232, 255), outline=(14, 14, 18, 255), width=9)
    dr.line([(cx - int(rx * 0.52), (ty0 + ty1) // 2), (cx + int(rx * 0.52), (ty0 + ty1) // 2)], fill=(14, 14, 18, 255), width=7)
    for k in range(-3, 4):
        tx = cx + int(k * rx * 0.145)
        dr.line([(tx, ty0 + 4), (tx, ty1 - 4)], fill=(14, 14, 18, 255), width=6)

    # Sugar skull forehead filigree & chin heart
    if sugar:
        # Forehead spiderweb/sunburst + marigold flowers around head
        ge.draw_sparkle(dr, cx, cy - int(ry * 0.45), int(rx * 0.24), (242, 42, 128, 245))
        dr.ellipse([cx - 14, cy - int(ry * 0.45) - 14, cx + 14, cy - int(ry * 0.45) + 14], fill=(255, 218, 42, 255))
        for fx, fy, fc in [
            (cx - int(rx * 0.95), cy - int(ry * 0.65), (245, 58, 138)),
            (cx + int(rx * 0.95), cy - int(ry * 0.65), (255, 168, 24)),
            (cx - int(rx * 0.42), cy - int(ry * 0.95), (255, 198, 32)),
            (cx + int(rx * 0.42), cy - int(ry * 0.95), (232, 38, 92)),
        ]:
            for a in range(0, 360, 45):
                rad = math.radians(a)
                dr.ellipse([fx + 26 * math.cos(rad) - 22, fy + 26 * math.sin(rad) - 22, fx + 26 * math.cos(rad) + 22, fy + 26 * math.sin(rad) + 22], fill=(*fc, 255), outline=(14, 14, 18, 255), width=4)
            dr.ellipse([fx - 18, fy - 18, fx + 18, fy + 18], fill=(255, 232, 65, 255), outline=(14, 14, 18, 255), width=4)

    # Jeweled leopard-trim gold crown (KAZE/SORROW style!)
    if crowned:
        c_bot = cy - int(ry * 0.48)
        c_top = int(h * 0.04)
        cw = int(rx * 1.15)
        pts = [
            (cx - cw, c_bot),
            (cx - int(cw * 1.12), c_top + 45),
            (cx - int(cw * 0.58), c_bot - 55),
            (cx - int(cw * 0.32), c_top + 10),
            (cx, c_bot - 65),
            (cx + int(cw * 0.32), c_top + 10),
            (cx + int(cw * 0.58), c_bot - 55),
            (cx + int(cw * 1.12), c_top + 45),
            (cx + cw, c_bot),
        ]
        dr.polygon(pts, fill=(*crown_col, 255))
        dr.line(pts + [pts[0]], fill=(14, 14, 18, 255), width=11, joint="curve")
        # Leopard-spotted fur trim band at crown base!
        dr.rounded_rectangle([cx - cw - 8, c_bot - 36, cx + cw + 8, c_bot + 16], radius=14, fill=(242, 224, 186, 255), outline=(14, 14, 18, 255), width=9)
        for lx in range(cx - cw + 14, cx + cw - 14, 28):
            ly = c_bot - 10 + int(rng.integers(-10, 10))
            dr.ellipse([lx - 7, ly - 6, lx + 7, ly + 6], fill=(42, 26, 18, 235))
        # Crown tip turquoise jewels
        for jx, jy in [(cx - int(cw * 1.12), c_top + 45), (cx - int(cw * 0.32), c_top + 10), (cx + int(cw * 0.32), c_top + 10), (cx + int(cw * 1.12), c_top + 45)]:
            dr.ellipse([jx - 16, jy - 16, jx + 16, jy + 16], fill=(52, 225, 215, 255), outline=(14, 14, 18, 255), width=6)

    # Spray grain & forehead cracks
    dr.line([(cx + 12, cy - ry + 10), (cx + 28, cy - int(ry * 0.55)), (cx + 8, cy - int(ry * 0.35))], fill=(14, 14, 18, 230), width=6)
    return im


def make_flame_backdrop(w, h, top_col, mid_col, bot_col, rng, base_h_frac=0.58):
    """Blazing jagged spray-painted flames running end-to-end flush with the bottom sill (like Photo 7!)."""
    m = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(m)
    base_y = int(h * (1.0 - base_h_frac))
    pts = [(0, h), (0, base_y + 30)]
    x = 0
    while x < w:
        step = int(rng.integers(55, 115))
        peak_h = int(rng.integers(55, 165))
        lean = int(rng.integers(-35, 35))
        pts.append((x + step // 3 + lean, max(28, base_y - peak_h)))
        pts.append((x + step, base_y + int(rng.integers(0, 48))))
        x += step
    pts.append((w, h))
    dr.polygon(pts, fill=255)
    soft = m.filter(ImageFilter.GaussianBlur(4))
    arr = np.asarray(soft, dtype=np.float32) / 255.0
    arr = np.clip((arr - 0.18) * 1.8, 0.0, 1.0)
    mask = Image.fromarray((arr * 255.0).astype(np.uint8), "L")
    grad = ge.make_vertical_gradient(w, h, [(0.0, top_col), (0.55, mid_col), (1.0, bot_col)])
    bg = ge.colorize_mask(mask, grad)
    bg = ge.add_spray_splatter(bg, top_col, rng, center_mask=np.asarray(m), count=220, spread=32)
    return bg


def render_font_mask(text, font_path, size, w, h, stretch_x=1.0, slant=0.0):
    """Render bold TrueType font into a clean mask with optional horizontal stretch & italic slant."""
    font = ImageFont.truetype(font_path, size)
    tmp = Image.new("L", (w * 2, h), 0)
    dr = ImageDraw.Draw(tmp)
    bbox = dr.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    dr.text((w - tw // 2 - bbox[0], (h - th) // 2 - bbox[1]), text, font=font, fill=255)
    # Crop tight
    arr = np.asarray(tmp)
    ys, xs = np.where(arr > 20)
    if len(xs) == 0:
        return Image.new("L", (w, h), 0)
    crop = tmp.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    nw = min(int(w * 0.94), int(crop.width * stretch_x))
    nh = min(int(h * 0.88), crop.height)
    crop = crop.resize((max(16, nw), max(16, nh)), Image.Resampling.LANCZOS)
    out = Image.new("L", (w, h), 0)
    out.paste(crop, ((w - nw) // 2, (h - nh) // 2))
    if abs(slant) > 0.01:
        out = out.transform((w, h), Image.Transform.AFFINE, (1, slant, -slant * h * 0.5, 0, 1, 0), Image.Resampling.BICUBIC)
    return out


# ---------------------------------------------------------------------------
# 1. ICHABOD-STYLE TOWERING ARCHITECTURAL BLOCKBUSTER WHOLECARS (4)
# ---------------------------------------------------------------------------

def build_ichabod_wholecars():
    W, H = 2048, 680
    specs = [
        ("wc_ich_phantom",  "PHANTOM",  (242, 244, 240), (34, 62, 118), (48, 152, 76),  2101),
        ("wc_ich_colossus", "COLOSSUS", (246, 242, 224), (24, 26, 36),  (198, 42, 36),  2102),
        ("wc_ich_specter",  "SPECTER",  (228, 236, 246), (52, 22, 86),  (58, 198, 225), 2103),
        ("wc_ich_goliath",  "GOLIATH",  (248, 222, 72),  (28, 32, 42),  (215, 72, 28),  2104),
    ]
    made = []
    for fid, word, fill_c, block3d_c, aura_c, seed in specs:
        rng = np.random.default_rng(seed)
        # Tall architectural condensed slab-block letters filling almost the ENTIRE car height & width!
        m = Image.new("L", (W, H), 0)
        dm = ImageDraw.Draw(m)
        n = len(word)
        left_margin = 240  # Room for the iconic tall skull-topped "I" pillar on far left!
        usable_w = W - left_margin - 48
        step_x = usable_w / n
        cell_w = step_x * 0.88
        stroke_w = int(min(74, cell_w * 0.34))
        top_y, bot_y = 32, H - 16
        let_h = bot_y - top_y

        # Left pillar topped by a detailed skull (classic ICHABOD tribute!)
        dm.rectangle([58, 230, 192, H - 12], fill=255)
        dm.rectangle([28, H - 72, 224, H - 12], fill=255)

        for idx, ch in enumerate(word):
            strokes = ge.GLYPH_STROKES.get(ch, [])
            cx0 = left_margin + idx * step_x
            for st in strokes:
                pts = [(cx0 + u * cell_w, top_y + v * let_h) for u, v in st]
                for i in range(len(pts) - 1):
                    x0, y0 = pts[i]
                    x1, y1 = pts[i + 1]
                    dm.line([(x0, y0), (x1, y1)], fill=255, width=stroke_w)
                    r = stroke_w // 2
                    dm.rectangle([x0 - r, y0 - r, x0 + r, y0 + r], fill=255)
                x1, y1 = pts[-1]
                r = stroke_w // 2
                dm.rectangle([x1 - r, y1 - r, x1 + r, y1 + r], fill=255)

        # Build weathered painted wholecar layers: outer green/color wash -> deep 3D -> black outline -> weathered white fill!
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        aura = ge.dilate_mask(m, 34).filter(ImageFilter.GaussianBlur(10))
        aura_arr = (np.asarray(aura, dtype=np.float32) * 0.78).astype(np.uint8)
        canvas = Image.alpha_composite(canvas, ge.colorize_mask(Image.fromarray(aura_arr, "L"), aura_c))

        # Massive architectural 3D block shadow
        ext = ge.extrude_mask_3d(m, 34, 24, steps=22)
        canvas = Image.alpha_composite(canvas, ge.colorize_mask(ge.dilate_mask(ext, 10), (14, 14, 18)))
        canvas = Image.alpha_composite(canvas, ge.colorize_mask(ext, block3d_c))
        canvas = Image.alpha_composite(canvas, ge.colorize_mask(ge.dilate_mask(m, 10), (14, 14, 18)))

        # Gritty weathered roller-painted white fill with vertical rain/rust streaks!
        fill_arr = np.full((H, W, 3), fill_c, dtype=np.float32)
        streak = np.repeat(rng.uniform(0.84, 1.04, (1, W // 4)).astype(np.float32), 4, axis=1)[:, :W]
        noise = rng.normal(0, 9.0, (H, W, 1)).astype(np.float32)
        fill_arr = np.clip(fill_arr * streak[:, :, None] + noise, 0, 255).astype(np.uint8)
        canvas = Image.alpha_composite(canvas, ge.colorize_mask(m, fill_arr))

        # Detailed shaded skull perched atop the far-left pillar!
        skull = draw_detailed_skull(280, 280, base_col=fill_c, shade_col=(130, 138, 148), rng=rng)
        canvas.alpha_composite(skull, (0, 10))
        canvas = ge.add_paint_drips(canvas, block3d_c, rng, count=26, min_len=24, max_len=110, width=5, source_mask=np.asarray(m))
        made.append((fid, e2e.save_flush_e2e(canvas, fid, max_w=2048, max_h=680)))
    print(f"Generated {len(made)} ICHABOD-style towering wholecars.")


# ---------------------------------------------------------------------------
# 2. SLAYER-STYLE RAZOR-CHISELED METAL / ANGULAR BLACK-ON-WHITE END-TO-ENDS (4)
# ---------------------------------------------------------------------------

def build_razor_metal_e2es():
    W, H = 2048, 500
    specs = [
        ("e2e_razor_reaper", "REAPER", (18, 18, 22), (246, 246, 242), (212, 26, 36), 2201),
        ("e2e_razor_vandal", "VANDAL", (16, 18, 24), (246, 246, 242), (52, 215, 248), 2202),
        ("e2e_razor_outlaw", "OUTLAW", (18, 16, 20), (248, 232, 62),  (215, 32, 36), 2203),
        ("e2e_razor_demon",  "DEMON",  (16, 16, 20), (246, 246, 242), (118, 245, 52), 2204),
    ]
    made = []
    for fid, word, fill_c, white_c, trim_c, seed in specs:
        rng = np.random.default_rng(seed)
        n = len(word)
        step_x = int((W - 220) / n)
        cell_w = int(step_x * 0.96)
        let_h = int(H * 0.72)
        base_y = int(H * 0.16)
        start_x = (W - (step_x * (n - 1) + cell_w)) // 2

        letter_masks = []
        for idx, ch in enumerate(word):
            strokes = ge.GLYPH_STROKES.get(ch, [])
            m = Image.new("L", (W, H), 0)
            dm = ImageDraw.Draw(m)
            cx0 = start_x + idx * step_x
            cy0 = base_y + int(rng.uniform(-16, 16))
            slant = rng.uniform(-0.22, -0.06) if idx % 2 == 0 else rng.uniform(0.02, 0.16)
            bar_w = int(let_h * 0.19)

            def xf(pt):
                u, v = pt
                return (cx0 + u * cell_w + (0.5 - v) * let_h * slant, cy0 + v * let_h)

            for st in strokes:
                pts = [xf(p) for p in st]
                for i in range(len(pts) - 1):
                    x0, y0 = pts[i]
                    x1, y1 = pts[i + 1]
                    ang = math.atan2(y1 - y0, x1 - x0)
                    nx, ny = -math.sin(ang), math.cos(ang)
                    w0, w1 = bar_w * 0.56, bar_w * 0.48
                    dm.polygon([
                        (x0 + nx * w0, y0 + ny * w0),
                        (x1 + nx * w1, y1 + ny * w1),
                        (x1 - nx * w1, y1 - ny * w1),
                        (x0 - nx * w0, y0 - ny * w0),
                    ], fill=255)
                    # Razor-sharp gothic chisel spikes at every vertex!
                    dm.polygon([
                        (x0 - math.cos(ang) * 34, y0 - math.sin(ang) * 34),
                        (x0 + nx * w0, y0 + ny * w0),
                        (x0 - nx * w0, y0 - ny * w0),
                    ], fill=255)
                    dm.polygon([
                        (x1 + math.cos(ang) * 34, y1 + math.sin(ang) * 34),
                        (x1 + nx * w1, y1 + ny * w1),
                        (x1 - nx * w1, y1 - ny * w1),
                    ], fill=255)
            letter_masks.append(m)

        union = np.zeros((H, W), dtype=np.uint8)
        for m in letter_masks:
            np.maximum(union, np.asarray(m), out=union)
        u_img = Image.fromarray(union, "L")

        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        # Jagged outer red/accent razor shadow (exact SLAYER photo signature!)
        ext = ge.extrude_mask_3d(ge.dilate_mask(u_img, 18), 18, 28, steps=18)
        canvas = Image.alpha_composite(canvas, ge.colorize_mask(ge.dilate_mask(ext, 8), trim_c))
        canvas = Image.alpha_composite(canvas, ge.colorize_mask(ext, white_c))

        # Thick glowing spray-white surround flush down to bottom sill
        white_shell = ge.dilate_mask(u_img, 20)
        canvas = Image.alpha_composite(canvas, ge.colorize_mask(white_shell, white_c))

        # Individual razor-black letters with crisp white separation lines between overlapping letters!
        for m in letter_masks:
            canvas = Image.alpha_composite(canvas, ge.colorize_mask(ge.dilate_mask(m, 9), white_c))
            # Subtle charcoal spray-mist gradient inside black letters
            grad = ge.make_vertical_gradient(W, H, [(0.0, fill_c), (0.65, (32, 34, 40)), (1.0, fill_c)])
            canvas = Image.alpha_composite(canvas, ge.colorize_mask(m, grad))

        # Spray grit & bottom trim drips
        canvas = ge.add_paint_drips(canvas, trim_c, rng, count=18, min_len=20, max_len=85, width=5, source_mask=union)
        canvas = ge.add_spray_splatter(canvas, white_c, rng, center_mask=union, count=150, spread=28)
        made.append((fid, e2e.save_flush_e2e(canvas, fid, max_w=2048, max_h=500)))
    print(f"Generated {len(made)} SLAYER-style razor-chiseled end-to-ends.")


# ---------------------------------------------------------------------------
# 3. KAZE/SORROW-STYLE CROWNED SKULL + BLACKLETTER TATTOO SCROLLS OVER FLAMES (4)
# ---------------------------------------------------------------------------

def draw_tattoo_scroll(text, w, h, scroll_col, text_col, accent_col, rng):
    """Curled parchment tattoo banner with authentic Fraktur/Blackletter gothic lettering."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Wavy ribbon polygon
    pts_top, pts_bot = [], []
    for i in range(25):
        t = i / 24.0
        x = int(45 + t * (w - 90))
        wave = math.sin(t * math.pi * 1.6) * 24
        pts_top.append((x, int(44 + wave)))
        pts_bot.append((x, int(h - 44 + wave)))
    ribbon = pts_top + list(reversed(pts_bot))
    dr.polygon(ribbon, fill=(*scroll_col, 255))
    dr.line(ribbon + [ribbon[0]], fill=(16, 14, 18, 255), width=11, joint="curve")
    # Curled scroll tail ends
    dr.polygon([(8, h // 2 - 42), (62, h // 2 - 22), (62, h // 2 + 52), (8, h // 2 + 32), (28, h // 2 - 4)], fill=(*accent_col, 255), outline=(16, 14, 18, 255))
    dr.polygon([(w - 8, h // 2 - 42), (w - 62, h // 2 - 22), (w - 62, h // 2 + 52), (w - 8, h // 2 + 32), (w - 28, h // 2 - 4)], fill=(*accent_col, 255), outline=(16, 14, 18, 255))

    # Fraktur / Blackletter calligraphy text!
    txt_m = render_font_mask(text, FONT_FRAKTUR, int(h * 0.56), w, h, stretch_x=1.15)
    txt_out = ge.dilate_mask(txt_m, 6)
    im = Image.alpha_composite(im, ge.colorize_mask(txt_out, (16, 14, 18)))
    im = Image.alpha_composite(im, ge.colorize_mask(txt_m, text_col))
    return im


def build_crowned_skull_flames():
    W, H = 2048, 580
    specs = [
        ("e2e_crown_sorrow",   "Kaze",     "Sorrow",   (168, 248, 42), (98, 212, 32),  (42, 142, 28), (222, 42, 68),  (252, 202, 42), 2301),
        ("e2e_crown_vendetta", "Iron",     "Vendetta", (255, 224, 48), (248, 108, 22), (178, 24, 24), (242, 236, 224),(255, 198, 38), 2302),
        ("e2e_crown_nomercy",  "Ghost",    "No Mercy", (95, 248, 255), (32, 165, 238), (24, 52, 142), (235, 240, 248),(255, 212, 48), 2303),
        ("e2e_crown_forever",  "Outlaw",   "Forever",  (255, 88, 195), (168, 34, 218), (68, 16, 118), (245, 78, 58),  (252, 208, 48), 2304),
    ]
    made = []
    for fid, left_w, right_w, f0, f1, f2, skull_c, crown_c, seed in specs:
        rng = np.random.default_rng(seed)
        c = make_flame_backdrop(W, H, f0, f1, f2, rng, base_h_frac=0.58)
        # Flanking dark smoke/cloud billows behind scrolls
        dr = ImageDraw.Draw(c)
        for sx in (520, 1528):
            dr.ellipse([sx - 340, H - 300, sx + 340, H + 40], fill=(34, 38, 46, 210))
        # Left & Right Gothic Blackletter tattoo scroll banners!
        s_left = draw_tattoo_scroll(left_w, 720, 250, (242, 230, 205), (195, 28, 38), (182, 168, 142), rng)
        s_right = draw_tattoo_scroll(right_w, 760, 250, (242, 230, 205), (42, 32, 92), (182, 168, 142), rng)
        c.alpha_composite(s_left, (48, H - 275))
        c.alpha_composite(s_right, (W - 808, H - 275))
        # GIANT crowned skull rising all the way to the top edge in the center (exact Photo 7 silhouette!)
        skull = draw_detailed_skull(580, 560, base_col=skull_c, shade_col=(118, 28, 44), crowned=True, crown_col=crown_c, rng=rng)
        c.alpha_composite(skull, (W // 2 - 290, 12))
        made.append((fid, e2e.save_flush_e2e(c, fid, max_w=2048, max_h=580)))
    print(f"Generated {len(made)} crowned-skull + gothic scroll flame end-to-ends.")


# ---------------------------------------------------------------------------
# 4. DAY-OF-THE-DEAD SUGAR SKULL & RAZOR-WHITE HOPPER TRIBUTES (4)
# ---------------------------------------------------------------------------

def build_hopper_tributes():
    W, H = 2048, 520
    made = []

    # 1 & 2: Day-of-the-Dead Sugar Skull centerpiece + wildstyle flanks (Photo 5!)
    for fid, lp, rp, col1, col2, seed in [
        ("e2e_sugar_cobalt",  "ws_haze",   "ws_sonic",   (248, 92, 155), (255, 168, 32), 2401),
        ("e2e_sugar_crimson", "ws_blaze",  "ws_drifter", (255, 198, 42), (218, 38, 122), 2402),
    ]:
        rng = np.random.default_rng(seed)
        c = e2e.make_splash_backdrop(W, H, col1, col2, rng)
        # Soft glowing aura behind centerpiece
        e2e.paste_fit(c, e2e.load_piece(lp), 0.23, H - 8, W * 0.44, H * 0.78)
        e2e.paste_fit(c, e2e.load_piece(rp), 0.77, H - 8, W * 0.44, H * 0.78)
        # Ornate Day-of-the-Dead Sugar Skull rising tall in center!
        sk = draw_detailed_skull(480, 490, base_col=(246, 244, 240), shade_col=(168, 164, 178), sugar=True, rng=rng)
        c.alpha_composite(sk, (W // 2 - 240, H - 492))
        made.append((fid, e2e.save_flush_e2e(c, fid, max_w=2048, max_h=520)))

    # 3: CN Hopper Razor-White Wildstyle + Monochrome Anatomical Skull + Crimson Outline (Photo 8!)
    rng = np.random.default_rng(2403)
    c = e2e.make_splash_backdrop(W, H, (38, 132, 215), (18, 48, 92), rng)
    w_left = ge.render_wildstyle("PHANTOM", [(0.0, (252, 252, 250)), (0.6, (232, 236, 242)), (1.0, (195, 202, 212))], (18, 18, 22), (14, 14, 18), (212, 24, 34), (255, 255, 255), "cracks", False, 2403)
    w_right = ge.render_wildstyle("BONES", [(0.0, (252, 252, 250)), (0.6, (232, 236, 242)), (1.0, (195, 202, 212))], (18, 18, 22), (14, 14, 18), (212, 24, 34), (255, 255, 255), "cracks", False, 2404)
    e2e.paste_fit(c, w_left, 0.28, H - 6, W * 0.54, H * 0.86)
    e2e.paste_fit(c, w_right, 0.78, H - 6, W * 0.42, H * 0.82)
    sk = draw_detailed_skull(390, 420, base_col=(244, 244, 240), shade_col=(110, 114, 124), rng=rng)
    c.alpha_composite(sk, (int(W * 0.58) - 195, H - 428))
    made.append(("e2e_hopper_razor_white", e2e.save_flush_e2e(c, "e2e_hopper_razor_white", max_w=2048, max_h=520)))

    # 4: Subway Neon Lime/Yellow Splatter Wildstyle + Sky Blue Splash (Photo 4!)
    rng = np.random.default_rng(2405)
    c = e2e.make_cloud_backdrop(W, H, (56, 178, 245), (28, 92, 198), (18, 28, 62), rng, reach_frac=0.80)
    w1 = ge.render_wildstyle("KRAZ", [(0.0, (158, 242, 62)), (0.5, (252, 240, 82)), (1.0, (255, 195, 112))], (24, 20, 28), (14, 14, 18), (242, 42, 128), (255, 255, 255), "bubbles", False, 2405)
    e2e.paste_fit(c, w1, 0.31, H - 6, W * 0.58, H * 0.88)
    e2e.paste_fit(c, e2e.load_piece("ch_spray_rat"), 0.74, H - 6, W * 0.30, H * 0.90)
    e2e.paste_fit(c, e2e.load_piece("tg_highball"), 0.90, H - 24, W * 0.20, H * 0.45)
    made.append(("e2e_subway_lime_splatter", e2e.save_flush_e2e(c, "e2e_subway_lime_splatter", max_w=2048, max_h=520)))

    print(f"Generated {len(made)} Day-of-the-Dead & hopper tribute end-to-ends.")


# ---------------------------------------------------------------------------
# 5. HEAVY SLAB-SERIF POSTER + FLAME-TOP END-TO-ENDS (4, inspired by Photo 1!)
# ---------------------------------------------------------------------------

def build_slab_serif_e2es():
    W, H = 2048, 480
    specs = [
        ("e2e_slab_ironhorse",    "THE IRON HORSE",   (22, 20, 28), (246, 246, 242), (255, 178, 32), (232, 62, 24), "ch_ghost_conductor", 2501),
        ("e2e_slab_ramblers",     "THE RAMBLERS",     (22, 20, 26), (246, 246, 242), (255, 212, 38), (218, 42, 32), "ch_skull_bandana",   2502),
        ("e2e_slab_freightkings", "FREIGHT KINGS",    (195, 24, 34),(248, 244, 232), (255, 224, 48), (245, 95, 24), "ch_spray_rat",       2503),
        ("e2e_slab_midnight",     "MIDNIGHT LINE",    (20, 28, 56), (246, 248, 252), (82, 232, 255), (32, 92, 228), "ch_yard_crow",       2504),
    ]
    made = []
    for fid, phrase, fill_c, out_c, f_top, f_bot, char_id, seed in specs:
        rng = np.random.default_rng(seed)
        c = make_flame_backdrop(W, H, f_top, f_bot, out_c, rng, base_h_frac=0.72)
        # Render huge bold heavy serif lettering across right 78% of the car!
        txt_w = int(W * 0.78)
        txt_h = int(H * 0.74)
        tm = render_font_mask(phrase, FONT_SERIF_BOLD, 210, txt_w, txt_h, stretch_x=1.08)
        t_layer = Image.new("RGBA", (txt_w, txt_h), (0, 0, 0, 0))
        t_layer = Image.alpha_composite(t_layer, ge.colorize_mask(ge.dilate_mask(tm, 16), out_c))
        t_layer = Image.alpha_composite(t_layer, ge.colorize_mask(ge.dilate_mask(tm, 6), (14, 14, 18)))
        # Subtle weathered roller grain inside letters
        t_layer = Image.alpha_composite(t_layer, ge.colorize_mask(tm, fill_c))
        c.alpha_composite(t_layer, (W - txt_w - 18, H - txt_h - 6))
        # Character on far left flank (like Photo 1!)
        e2e.paste_fit(c, e2e.load_piece(char_id), 0.12, H - 4, W * 0.24, H * 0.94)
        made.append((fid, e2e.save_flush_e2e(c, fid, max_w=2048, max_h=480)))
    print(f"Generated {len(made)} heavy slab-serif flame-top end-to-ends.")


if __name__ == "__main__":
    build_ichabod_wholecars()
    build_razor_metal_e2es()
    build_crowned_skull_flames()
    build_hopper_tributes()
    build_slab_serif_e2es()
