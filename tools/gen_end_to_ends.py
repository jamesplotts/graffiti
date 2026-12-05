"""Builds 25 ultra-wide (2048px, ~4:1-4.8:1) flush-bottom, ground-reach end-to-end
freight graffiti overlays and 4 AI-powered full-height wholecar murals.

Modeled directly on real North American freight car end-to-ends:
  - Straight flush bottom edge (sits dead-flush on the railcar bottom sill!)
  - Organic irregular top silhouette (stepped cinderblock brick wall, billowing
    puffy spray clouds, splashing forcefield wave, or weathered primer buff band)
  - 2-3 huge overlapping pieces, characters, and yard tags spanning 100% of the car length!
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graffiti_engine as ge

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Graffiti", "Images")


def load_piece(name):
    return Image.open(os.path.join(OUT, name + ".png")).convert("RGBA")


def make_cloud_backdrop(w, h, top_col, bot_col, outline_col, rng, reach_frac=0.78):
    """Puffy spray-painted cloud band flush to the bottom sill (like GTW SUE/CHEKO & ARMN DEK)."""
    m = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(m)
    base_top = int(h * (1.0 - reach_frac))
    dr.rectangle([0, base_top + 70, w, h], fill=255)
    # Overlapping spray puffs across the entire top edge
    x = 0
    while x <= w + 60:
        rx = int(rng.integers(58, 135))
        ry = int(rng.integers(48, 105))
        cy = base_top + int(rng.integers(25, 105))
        dr.ellipse([x - rx, cy - ry, x + rx, cy + ry], fill=255)
        x += int(rng.integers(45, 95))
    # Subtle side taper near far left/right top corners
    dr.rectangle([0, h - int(h * 0.48), w, h], fill=255)

    soft = m.filter(ImageFilter.GaussianBlur(7))
    arr = np.asarray(soft, dtype=np.float32) / 255.0
    noise = rng.normal(0, 0.14, arr.shape).astype(np.float32)
    arr = np.clip((arr - 0.22) * 2.1 + noise * (arr * (1.0 - arr) * 3.5), 0.0, 1.0)
    mask = Image.fromarray((arr * 255.0).astype(np.uint8), "L")

    grad = ge.make_vertical_gradient(w, h, [(0.0, top_col), (0.65, top_col), (1.0, bot_col)])
    bg = ge.colorize_mask(mask, grad)

    if outline_col is not None:
        outer = ge.dilate_mask(m, 9).filter(ImageFilter.GaussianBlur(2))
        ring = Image.fromarray(np.clip(np.asarray(outer, dtype=np.int16) - np.asarray(m, dtype=np.int16), 0, 255).astype(np.uint8), "L")
        bg = Image.alpha_composite(ge.colorize_mask(ring, outline_col), bg)

    # Spray splatter dots above the cloud line
    bg = ge.add_spray_splatter(bg, top_col, rng, center_mask=np.asarray(m), count=220, spread=34)
    return bg


def make_brick_backdrop(w, h, brick_light, brick_dark, mortar_col, rng):
    """Stepped hand-painted cinderblock brick wall flush to bottom sill (like Railbox SNAFU!)."""
    bg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(bg)
    bh = 44
    bw = 104
    rows = h // bh + 1
    # Uneven stepped roofline across columns (steps up and down realistically like a painted wall!)
    cols = w // bw + 3
    heights = []
    cur_h = int(rows * 0.65)
    for c in range(cols):
        cur_h = int(np.clip(cur_h + int(rng.integers(-1, 2)), max(3, int(rows * 0.45)), rows - 1))
        heights.append(cur_h)

    for r in range(rows):
        y1 = h - r * bh
        y0 = y1 - bh
        offset = (bw // 2) if (r % 2 == 1) else 0
        for c in range(-1, cols):
            col_idx = min(max(c, 0), cols - 1)
            if r >= heights[col_idx]:
                continue
            x0 = c * bw + offset
            x1 = x0 + bw
            t = float(rng.uniform(0.0, 1.0))
            fill = ge.lerp_color(brick_dark, brick_light, t)
            # Thick black painted outline around bricks
            dr.rectangle([x0, y0, x1, y1], fill=(*fill, 255), outline=(*mortar_col, 255), width=6)
            # Subtle top highlight on each cinderblock
            hi = ge.lerp_color(fill, (255, 255, 255), 0.35)
            dr.line([(x0 + 8, y0 + 8), (x1 - 10, y0 + 8)], fill=(*hi, 195), width=5)

    # Spray grit texture over bricks
    arr = np.asarray(bg, dtype=np.float32)
    noise = rng.normal(0, 11.0, (h, w, 1)).astype(np.float32)
    arr[:, :, :3] = np.clip(arr[:, :, :3] + noise, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def make_splash_backdrop(w, h, col1, col2, rng):
    """Energetic dripping splash/wave band flush to the bottom sill (like ARMN red splash / CN purple wave)."""
    m = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(m)
    pts = [(0, h)]
    steps = 36
    for i in range(steps + 1):
        x = int(w * i / steps)
        wave = math.sin(i * 0.62 + rng.uniform(-0.2, 0.2)) * 45 + math.cos(i * 1.35) * 28
        y = int(h * 0.26 + wave + rng.uniform(-22, 22))
        pts.append((x, max(28, min(h - 140, y))))
    pts.append((w, h))
    dr.polygon(pts, fill=255)
    # Add wild spray burst blobs along wave crest
    for _ in range(55):
        cx = int(rng.integers(40, w - 40))
        cy = int(rng.integers(38, int(h * 0.48)))
        r = int(rng.integers(24, 68))
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    soft = m.filter(ImageFilter.GaussianBlur(8))
    arr = np.asarray(soft, dtype=np.float32) / 255.0
    arr = np.clip((arr - 0.20) * 1.95, 0.0, 1.0)
    mask = Image.fromarray((arr * 255.0).astype(np.uint8), "L")
    grad = ge.make_vertical_gradient(w, h, [(0.0, col1), (0.55, col1), (1.0, col2)])
    bg = ge.colorize_mask(mask, grad)
    bg = ge.add_spray_splatter(bg, col1, rng, center_mask=np.asarray(m), count=260, spread=38)
    return bg


def paste_fit(canvas, piece, x_center_frac, y_bottom_px, max_w_px, max_h_px, rotate_deg=0.0):
    im = piece
    if abs(rotate_deg) > 0.1:
        im = im.rotate(rotate_deg, resample=Image.Resampling.BICUBIC, expand=True)
    sc = min(max_w_px / max(1, im.width), max_h_px / max(1, im.height))
    nw, nh = max(8, int(round(im.width * sc))), max(8, int(round(im.height * sc)))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = int(round(canvas.width * x_center_frac - nw * 0.5))
    x0 = max(6, min(canvas.width - nw - 6, x0))
    y0 = max(6, int(round(y_bottom_px - nh)))
    canvas.alpha_composite(im, (x0, y0))


def save_flush_e2e(canvas, fid, max_w=2048, max_h=540):
    """Trim top/side slack while keeping the bottom edge DEAD FLUSH for sill-hugging decals."""
    arr = np.asarray(canvas)
    a = arr[:, :, 3]
    ys, xs = np.where(a > 12)
    if len(xs) > 0:
        x0 = max(0, int(xs.min()) - 4)
        x1 = min(canvas.width, int(xs.max()) + 5)
        y0 = max(0, int(ys.min()) - 8)
        y1 = canvas.height  # Keep exact flush bottom!
        canvas = canvas.crop((x0, y0, x1, y1))
    bordered = Image.new("RGBA", (canvas.width + 8, canvas.height + 6), (0, 0, 0, 0))
    bordered.paste(canvas, (4, 6))
    sc = min(1.0, max_w / bordered.width, max_h / bordered.height)
    if sc < 1.0:
        bordered = bordered.resize((int(bordered.width * sc), int(bordered.height * sc)), Image.Resampling.LANCZOS)
    dst = os.path.join(OUT, fid + ".png")
    bordered.save(dst, "PNG", optimize=True)
    return bordered.size


def build_end_to_ends():
    W, H = 2048, 500
    made = []

    # 1-14: MASSIVE COLLABORATIVE END-TO-END STRIPS (Left Burner + Center Character + Right Burner/Throwie!)
    trios = [
        ("e2e_apex_skull_skid",    "cloud",  ((255, 118, 24), (212, 32, 24), (255, 228, 45)), "ws_apex",    "ch_skull_bandana",   "th_chrome_skid",  "tg_highball",       1001),
        ("e2e_blaze_shark_iron",   "brick",  ((188, 192, 198), (118, 122, 128), (18, 18, 22)), "ws_blaze",   "ch_shark_jaw",       "ws_iron",         "tg_rust_sleeps",    1002),
        ("e2e_drifter_cat_kilo",   "cloud",  ((82, 215, 255), (28, 86, 198), (24, 18, 48)),    "ws_drifter", "ch_alley_cat",       "ws_kilo",         "tg_stay_free",      1003),
        ("e2e_haze_eyes_ghost",    "splash", ((92, 245, 72), (24, 138, 62)),                   "ws_haze",    "ch_watchful_eyes",   "ws_ghost",        "tg_ghost_train",    1004),
        ("e2e_freight_rat_rust",   "brick",  ((212, 206, 194), (138, 130, 118), (18, 16, 18)), "ws_freight", "ch_spray_rat",       "ws_rust",         "tg_bound_glory",    1005),
        ("e2e_chrome_bomb_1",      "splash", ((222, 28, 38), (135, 14, 24)),                   "th_chrome_bunk", "ch_gas_mask",      "th_chrome_vamp",  "tg_yard_collage_1", 1006),
        ("e2e_chrome_bomb_2",      "cloud",  ((56, 152, 248), (18, 42, 128), (248, 248, 245)), "th_chrome_skid", "ch_cyber_skull",   "th_chrome_flux",  "tg_yard_collage_2", 1007),
        ("e2e_bubble_crew_1",      "cloud",  ((255, 62, 168), (168, 22, 122), (255, 232, 42)), "th_bubble_moth", "th_bubble_jinx",   "th_bubble_faze",  None,                1008),
        ("e2e_bubble_crew_2",      "splash", ((132, 34, 228), (58, 16, 122)),                  "th_bubble_zest", "ch_slime_monster", "th_bubble_roam",  "tg_no_yardmasters", 1009),
        ("e2e_bubble_crew_3",      "cloud",  ((62, 235, 225), (18, 125, 168), (16, 18, 26)),   "th_bubble_slap", "ch_alien_ufo",     "th_bubble_cork",  "tg_nowhere_express",1010),
        ("e2e_apex_kobra_brick",   "brick",  ((196, 200, 206), (124, 128, 136), (16, 16, 20)), "ws_apex",    "ch_yard_crow",       "ws_kobra",        "tg_milepost_zero",  1011),
        ("e2e_vortex_ufo_sonic",   "splash", ((42, 34, 148), (18, 16, 72)),                    "ws_vortex",  "ch_alien_ufo",       "ws_sonic",        "tg_rolling_thunder",1012),
        ("e2e_nyx_ghost_phantom",  "cloud",  ((165, 58, 245), (62, 18, 128), (112, 255, 122)), "ws_nyx",     "ch_ghost_conductor", "ws_ghost",        "tg_ghost_train",    1013),
        ("e2e_diesel_bot_iron",    "brick",  ((238, 198, 38), (185, 128, 20), (18, 18, 22)),   "ws_diesel",  "ch_tin_robot",       "ws_iron",         "tg_end_of_line",    1014),
        ("e2e_rebel_coyote_rust",  "cloud",  ((228, 56, 38), (138, 24, 28), (255, 212, 48)),   "ws_rebel",   "ch_coyote_sun",      "ws_rust",         "tg_ride_rails",     1015),
    ]

    for fid, bg_kind, bg_cols, left_p, mid_p, right_p, tag_p, seed in trios:
        rng = np.random.default_rng(seed)
        if bg_kind == "cloud":
            c = make_cloud_backdrop(W, H, bg_cols[0], bg_cols[1], bg_cols[2], rng, reach_frac=0.80)
        elif bg_kind == "brick":
            c = make_brick_backdrop(W, H, bg_cols[0], bg_cols[1], bg_cols[2], rng)
        else:
            c = make_splash_backdrop(W, H, bg_cols[0], bg_cols[1], rng)

        # Left piece (spans ~42% width, flush down near sill)
        paste_fit(c, load_piece(left_p), 0.22, H - 8, W * 0.44, H * 0.84, rotate_deg=float(rng.uniform(-2.0, 2.0)))
        # Right piece (spans ~42% width, flush down near sill)
        paste_fit(c, load_piece(right_p), 0.78, H - 8, W * 0.44, H * 0.84, rotate_deg=float(rng.uniform(-2.0, 2.0)))
        # Center character / third piece overlapping seamlessly across the middle!
        paste_fit(c, load_piece(mid_p), 0.50, H - 6, W * 0.28, H * 0.88, rotate_deg=float(rng.uniform(-3.0, 3.0)))
        # Optional side yard tag tucked in corner
        if tag_p:
            paste_fit(c, load_piece(tag_p), 0.08 if (seed % 2 == 0) else 0.92, H - 24, W * 0.20, H * 0.34)
        made.append((fid, save_flush_e2e(c, fid)))

    # 16-19: GIANT END-TO-END HOUSE-PAINT ROLLER STRIPS (Massive coupler-to-coupler blockbusters!)
    roller_pairs = [
        ("e2e_roller_steel_heavy", "rl_steel",     "rl_heavy",     "tg_yard_collage_1", (26, 28, 34), (16, 16, 20), 1020),
        ("e2e_roller_nomad_yards", "rl_nomad",     "rl_yards",     "tg_stay_free",      (32, 30, 28), (18, 16, 16), 1021),
        ("e2e_roller_tracks_cargo","rl_tracks",    "rl_cargo",     "tg_highball",       (18, 42, 86), (12, 22, 48), 1022),
        ("e2e_roller_west_boxcar", "rl_westbound", "rl_boxcar",    "ch_kilroy",         (72, 28, 24), (36, 14, 14), 1023),
    ]
    for fid, r1, r2, acc, c1, c2, seed in roller_pairs:
        rng = np.random.default_rng(seed)
        c = make_splash_backdrop(W, H, c1, c2, rng)
        paste_fit(c, load_piece(r1), 0.27, H - 8, W * 0.50, H * 0.88)
        paste_fit(c, load_piece(r2), 0.74, H - 8, W * 0.48, H * 0.88)
        paste_fit(c, load_piece(acc), 0.50, H - 18, W * 0.24, H * 0.42)
        made.append((fid, save_flush_e2e(c, fid)))

    # 20: HOLLOW THROW-UPS & TAGS FULL-SIDE RUN (Transparent backdrop — car paint shows right through!)
    rng = np.random.default_rng(1024)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_fit(c, load_piece("th_hollow_dusk"), 0.24, H - 10, W * 0.44, H * 0.86)
    paste_fit(c, load_piece("tg_yard_collage_1"), 0.52, H - 35, W * 0.32, H * 0.65)
    paste_fit(c, load_piece("th_hollow_rail"), 0.77, H - 10, W * 0.44, H * 0.86)
    made.append(("e2e_hollow_yard_run", save_flush_e2e(c, "e2e_hollow_yard_run")))

    # 21-22: CLASSIC 1950s / 1960s FULL-SIDE HOBO MONIKER & CHALK GALLERIES!
    # (No opaque backdrop — pure oil-stick chalk drawings scattered organically across the whole car!)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_fit(c, load_piece("mk_coal_dust"),     0.14, H - 30, W * 0.24, H * 0.68)
    paste_fit(c, load_piece("mk_tex_rambler"),   0.36, H - 65, W * 0.22, H * 0.62)
    paste_fit(c, load_piece("ch_kilroy"),        0.54, H - 20, W * 0.20, H * 0.56)
    paste_fit(c, load_piece("mk_highball_hank"), 0.72, H - 55, W * 0.22, H * 0.62)
    paste_fit(c, load_piece("mk_hobo_code"),     0.89, H - 25, W * 0.21, H * 0.64)
    made.append(("e2e_moniker_wall_50s", save_flush_e2e(c, "e2e_moniker_wall_50s")))

    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_fit(c, load_piece("mk_palm_pete"),     0.12, H - 45, W * 0.21, H * 0.62)
    paste_fit(c, load_piece("mk_iron_king"),     0.31, H - 20, W * 0.22, H * 0.65)
    paste_fit(c, load_piece("mk_boxcar_mutt"),   0.50, H - 70, W * 0.20, H * 0.58)
    paste_fit(c, load_piece("mk_night_owl"),     0.68, H - 25, W * 0.20, H * 0.62)
    paste_fit(c, load_piece("mk_ramblin_solo"),  0.87, H - 50, W * 0.22, H * 0.64)
    made.append(("e2e_moniker_wall_60s", save_flush_e2e(c, "e2e_moniker_wall_60s")))

    # 23: HEAVILY BOMBED FULL-SIDE YARD TAG WALL (Pure overlapping spray tags & slogans across entire car!)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_fit(c, load_piece("tg_yard_collage_1"), 0.20, H - 15, W * 0.36, H * 0.76)
    paste_fit(c, load_piece("tg_stay_free"),      0.44, H - 140, W * 0.28, H * 0.50, rotate_deg=-4)
    paste_fit(c, load_piece("tg_no_yardmasters"), 0.52, H - 15, W * 0.30, H * 0.54, rotate_deg=2)
    paste_fit(c, load_piece("tg_yard_collage_2"), 0.80, H - 18, W * 0.36, H * 0.76)
    paste_fit(c, load_piece("st_skull_stencil"),  0.93, H - 165, W * 0.14, H * 0.45)
    made.append(("e2e_yard_tags_full", save_flush_e2e(c, "e2e_yard_tags_full")))

    # 24: AUTHENTIC BUFFED-OVER END-TO-END (Railroad primer buff strips over APEX + KILO + BLAZE with fresh tags!)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_fit(c, load_piece("st_buff_primer_grey"), 0.22, H - 12, W * 0.42, H * 0.86)
    paste_fit(c, load_piece("st_buff_oxide_red"),   0.54, H - 16, W * 0.40, H * 0.84)
    paste_fit(c, load_piece("st_buff_stamp_out"),   0.82, H - 12, W * 0.38, H * 0.84)
    paste_fit(c, load_piece("mk_coal_dust"),        0.10, H - 40, W * 0.18, H * 0.48)
    made.append(("e2e_buffed_yard_car", save_flush_e2e(c, "e2e_buffed_yard_car")))

    # 25: INDUSTRIAL STENCIL & CHROME FREIGHT STRIP
    rng = np.random.default_rng(1028)
    c = make_cloud_backdrop(W, H, (242, 202, 34), (195, 118, 18), (18, 18, 22), rng, reach_frac=0.76)
    paste_fit(c, load_piece("st_biohazard"),    0.12, H - 20, W * 0.20, H * 0.72)
    paste_fit(c, load_piece("th_chrome_grit"),  0.46, H - 12, W * 0.46, H * 0.86)
    paste_fit(c, load_piece("st_steam_loco"),   0.83, H - 18, W * 0.28, H * 0.74)
    made.append(("e2e_hazard_chrome_loco", save_flush_e2e(c, "e2e_hazard_chrome_loco")))

    # --- 4 NEW AI-POWERED FULL-HEIGHT WHOLECAR PRODUCTIONS (joining wc_rage_dragon & 10 wholecars = 15!) ---
    WH_W, WH_H = 2048, 680
    ai_wholecars = [
        ("wc_inferno_wholecar",  ((128, 18, 22), (242, 88, 24), (24, 14, 18)), "ws_blaze",   "ch_skull_bandana",   "ws_iron",    (255, 115, 24), 1101),
        ("wc_arctic_wholecar",   ((18, 42, 108), (48, 178, 238), (14, 24, 62)), "ws_haze",   "ch_shark_jaw",       "ws_kilo",    (95, 235, 255), 1102),
        ("wc_phantom_wholecar",  ((22, 14, 48), (78, 26, 128), (18, 48, 38)),  "ws_ghost",   "ch_ghost_conductor", "ws_drifter", (112, 255, 118), 1103),
        ("wc_freight_kings_ai",  ((158, 24, 34), (232, 168, 32), (32, 18, 22)), "ws_freight", "ch_spray_rat",      "ws_apex",    (255, 212, 42), 1104),
    ]
    for fid, (c0, c1, c2), lp, mp, rp, drip_c, seed in ai_wholecars:
        rng = np.random.default_rng(seed)
        # Full-height ragged mural backdrop (flush bottom, ragged top near eave!)
        bg = make_cloud_backdrop(WH_W, WH_H, c0, c2, None, rng, reach_frac=0.92)
        grad = ge.make_vertical_gradient(WH_W, WH_H, [(0.0, c0), (0.52, c1), (1.0, c2)])
        a = bg.split()[3]
        bg = ge.colorize_mask(a, grad)
        paste_fit(bg, load_piece(lp), 0.25, WH_H - 18, WH_W * 0.48, WH_H * 0.84)
        paste_fit(bg, load_piece(rp), 0.76, WH_H - 18, WH_W * 0.46, WH_H * 0.84)
        paste_fit(bg, load_piece(mp), 0.51, WH_H - 12, WH_W * 0.30, WH_H * 0.88)
        bg = ge.add_paint_drips(bg, drip_c, rng, count=24, min_len=25, max_len=95, width=6, source_mask=np.asarray(a))
        made.append((fid, save_flush_e2e(bg, fid, max_w=2048, max_h=680)))

    print(f"Generated {len(made)} full-car-length end-to-ends & AI wholecars!")


if __name__ == "__main__":
    build_end_to_ends()
