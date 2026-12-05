"""Generates:
  - 12 Classic Oil-Stick Chalk Hobo Monikers (joining AI mk_coal_dust = 13 total!)
  - 14 Handstyle Spray Tags, Rail Slogans & Multi-Tag Yard Collages
  - 8 Stencils & Authentic Railroad 'Buff' Primer Patches (composited over real graffiti!)
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graffiti_engine as ge

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Graffiti", "Images")


def draw_chalk_text_block(arr, lines, x0, y0, let_w, let_h, color, rng):
    step_x = int(let_w * 0.86)
    line_h = int(let_h * 1.28)
    for li, line in enumerate(lines):
        for ci, ch in enumerate(line.upper()):
            if ch == " ":
                continue
            strokes = ge.GLYPH_STROKES.get(ch, [])
            cx = x0 + ci * step_x + rng.uniform(-2, 2)
            cy = y0 + li * line_h + rng.uniform(-2, 2)
            for st in strokes:
                pts = [(cx + u * let_w, cy + v * let_h) for u, v in st]
                ge.draw_chalk_polyline(arr, pts, width=6, color=color, rng=rng)


def draw_chalk_arrow(arr, x0, y0, length, direction, color, rng):
    # direction: 'E', 'W', 'N', 'S'
    if direction == "E":
        ge.draw_chalk_polyline(arr, [(x0, y0), (x0 + length, y0)], 6, color, rng)
        ge.draw_chalk_polyline(arr, [(x0 + length - 18, y0 - 14), (x0 + length, y0), (x0 + length - 18, y0 + 14)], 6, color, rng)
    elif direction == "W":
        ge.draw_chalk_polyline(arr, [(x0 + length, y0), (x0, y0)], 6, color, rng)
        ge.draw_chalk_polyline(arr, [(x0 + 18, y0 - 14), (x0, y0), (x0 + 18, y0 + 14)], 6, color, rng)
    elif direction == "N":
        ge.draw_chalk_polyline(arr, [(x0, y0 + length), (x0, y0)], 6, color, rng)
        ge.draw_chalk_polyline(arr, [(x0 - 14, y0 + 18), (x0, y0), (x0 + 14, y0 + 18)], 6, color, rng)
    else:
        ge.draw_chalk_polyline(arr, [(x0, y0), (x0, y0 + length)], 6, color, rng)
        ge.draw_chalk_polyline(arr, [(x0 - 14, y0 + length - 18), (x0, y0 + length), (x0 + 14, y0 + length - 18)], 6, color, rng)


def generate_monikers():
    WHITE = (246, 245, 238)
    YELLOW = (252, 236, 138)
    BLUE = (178, 224, 248)
    count = 0

    # 1. TEX RAMBLER (Bozo Texino homage: wide infinity-brim cowboy hat + crooked smoke)
    rng = np.random.default_rng(701)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    # Infinity-loop cowboy hat brim
    brim = ge.eval_bezier((60, 210), (140, 145), (360, 175), (435, 190), 22) + ge.eval_bezier((435, 190), (350, 240), (145, 255), (60, 210), 22)
    ge.draw_chalk_polyline(arr, brim, 8, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(165, 185), (195, 85), (255, 108), (315, 85), (345, 185)], 8, WHITE, rng)
    # Face profile
    prof = [(195, 230), (185, 315), (215, 385), (275, 420), (335, 395), (355, 355), (392, 330), (350, 295), (360, 245)]
    ge.draw_chalk_polyline(arr, prof, 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 312, 278, 10, 12, 7, WHITE, rng)
    # Crooked cigarette + smoke puffs
    ge.draw_chalk_polyline(arr, [(352, 355), (432, 378)], 7, WHITE, rng)
    for sx, sy, sr in [(448, 340, 14), (465, 295, 20), (455, 240, 26)]:
        ge.draw_chalk_ellipse(arr, sx, sy, sr, sr * 0.78, 6, WHITE, rng)
    draw_chalk_text_block(arr, ["TEX", "RAMBLER", "'49"], 510, 155, 42, 62, WHITE, rng)
    draw_chalk_arrow(arr, 520, 430, 130, "W", WHITE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_tex_rambler.png"), 640, 440)
    count += 1

    # 2. PALM TREE PETE (Herby homage: leaning palm tree on island + smiling sun)
    rng = np.random.default_rng(702)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    # Island mound
    ge.draw_chalk_ellipse(arr, 245, 465, 155, 48, 8, WHITE, rng, a0=math.pi, a1=2 * math.pi)
    # Curved palm trunk
    trunk = ge.eval_bezier((235, 430), (205, 320), (245, 220), (285, 160), 20)
    ge.draw_chalk_polyline(arr, trunk, 10, WHITE, rng)
    # Palm fronds
    for ang in (-2.5, -1.7, -0.8, 0.0, 0.7):
        tip = (285 + 125 * math.cos(ang), 160 + 95 * math.sin(ang))
        ctrl = (285 + 65 * math.cos(ang - 0.35), 160 + 45 * math.sin(ang - 0.35) - 35)
        ge.draw_chalk_polyline(arr, ge.eval_bezier((285, 160), ctrl, ctrl, tip, 14), 7, WHITE, rng)
    # Smiling sun
    ge.draw_chalk_ellipse(arr, 125, 135, 44, 44, 7, YELLOW, rng)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        ge.draw_chalk_polyline(arr, [(125 + 54 * math.cos(rad), 135 + 54 * math.sin(rad)), (125 + 78 * math.cos(rad), 135 + 78 * math.sin(rad))], 6, YELLOW, rng)
    draw_chalk_text_block(arr, ["PALM TREE", "PETE", "'58"], 465, 145, 38, 56, WHITE, rng)
    draw_chalk_arrow(arr, 680, 360, 110, "S", WHITE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_palm_pete.png"), 640, 440)
    count += 1

    # 3. KING OF THE IRON ROAD (Colossus of Roads homage: stark squinting Stetson profile)
    rng = np.random.default_rng(703)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    # Minimalist Stetson hat
    ge.draw_chalk_polyline(arr, [(90, 215), (425, 200)], 9, YELLOW, rng)
    ge.draw_chalk_polyline(arr, [(145, 212), (175, 102), (245, 115), (325, 96), (365, 204)], 8, YELLOW, rng)
    # Minimalist angular cowboy jaw & squinting eye
    ge.draw_chalk_polyline(arr, [(185, 215), (178, 355), (255, 435), (345, 390), (355, 330), (382, 298), (348, 265), (352, 208)], 8, YELLOW, rng)
    ge.draw_chalk_polyline(arr, [(280, 265), (332, 268)], 7, YELLOW, rng)
    ge.draw_chalk_polyline(arr, [(295, 350), (348, 345)], 7, YELLOW, rng)
    draw_chalk_text_block(arr, ["KING OF", "IRON ROAD", "'71"], 470, 145, 38, 56, YELLOW, rng)
    draw_chalk_arrow(arr, 480, 420, 145, "E", YELLOW, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_iron_king.png"), 640, 440)
    count += 1

    # 4. BOXCAR MUTT (Scruffy hound dog in bandana)
    rng = np.random.default_rng(704)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    ge.draw_chalk_ellipse(arr, 245, 265, 92, 82, 8, WHITE, rng)
    # Floppy ears
    ge.draw_chalk_ellipse(arr, 155, 285, 35, 85, 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 335, 285, 35, 85, 8, WHITE, rng)
    # Snout & nose
    ge.draw_chalk_ellipse(arr, 245, 310, 42, 28, 7, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 245, 295, 16, 12, 9, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 212, 245, 11, 13, 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 278, 245, 11, 13, 8, WHITE, rng)
    # Bandana triangle under chin
    ge.draw_chalk_polyline(arr, [(165, 365), (325, 365), (245, 455), (165, 365)], 8, WHITE, rng)
    draw_chalk_text_block(arr, ["BOXCAR", "MUTT", "'62"], 445, 155, 42, 60, WHITE, rng)
    draw_chalk_arrow(arr, 745, 210, 120, "N", WHITE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_boxcar_mutt.png"), 640, 440)
    count += 1

    # 5. HIGHBALL HANK (Stick-figure brakeman swinging lantern)
    rng = np.random.default_rng(705)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    # Head & cap
    ge.draw_chalk_ellipse(arr, 225, 165, 44, 44, 8, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(175, 138), (295, 132)], 8, WHITE, rng)
    # Body & limbs
    ge.draw_chalk_polyline(arr, [(225, 210), (225, 365)], 9, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(225, 365), (165, 485)], 9, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(225, 365), (285, 485)], 9, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(225, 255), (150, 315)], 8, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(225, 255), (345, 215)], 8, WHITE, rng)
    # Swinging glowing lantern
    ge.draw_chalk_polyline(arr, [(335, 218), (375, 218), (375, 285), (335, 285), (335, 218)], 7, YELLOW, rng)
    for ang in range(0, 360, 60):
        rad = math.radians(ang)
        ge.draw_chalk_polyline(arr, [(355 + 32 * math.cos(rad), 252 + 32 * math.sin(rad)), (355 + 52 * math.cos(rad), 252 + 52 * math.sin(rad))], 5, YELLOW, rng)
    draw_chalk_text_block(arr, ["HIGHBALL", "HANK", "'51"], 450, 155, 38, 56, WHITE, rng)
    draw_chalk_arrow(arr, 465, 425, 140, "E", WHITE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_highball_hank.png"), 640, 440)
    count += 1

    # 6. IRON MULE (Folk-art mule head & horseshoe)
    rng = np.random.default_rng(706)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    # Long mule ears
    ge.draw_chalk_polyline(arr, [(205, 215), (145, 78), (242, 185)], 8, YELLOW, rng)
    ge.draw_chalk_polyline(arr, [(275, 195), (320, 72), (315, 205)], 8, YELLOW, rng)
    # Mule head
    ge.draw_chalk_polyline(arr, [(195, 215), (165, 355), (205, 435), (275, 435), (325, 345), (315, 205)], 8, YELLOW, rng)
    ge.draw_chalk_ellipse(arr, 232, 265, 12, 14, 7, YELLOW, rng)
    ge.draw_chalk_ellipse(arr, 215, 388, 10, 8, 7, YELLOW, rng)
    ge.draw_chalk_ellipse(arr, 262, 388, 10, 8, 7, YELLOW, rng)
    # Lucky horseshoe beside text
    ge.draw_chalk_ellipse(arr, 795, 395, 48, 56, 9, YELLOW, rng, a0=-0.4, a1=math.pi + 0.4)
    draw_chalk_text_block(arr, ["IRON", "MULE", "'56"], 435, 155, 42, 60, YELLOW, rng)
    draw_chalk_arrow(arr, 445, 415, 145, "W", YELLOW, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_iron_mule.png"), 640, 440)
    count += 1

    # 7. NIGHT OWL (Wide-eyed barn owl on railroad tie)
    rng = np.random.default_rng(707)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    ge.draw_chalk_ellipse(arr, 245, 295, 95, 130, 8, WHITE, rng)
    # Ear tufts
    ge.draw_chalk_polyline(arr, [(165, 195), (148, 130), (205, 175)], 8, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(325, 195), (342, 130), (285, 175)], 8, WHITE, rng)
    # Giant round eyes & beak
    ge.draw_chalk_ellipse(arr, 208, 245, 34, 34, 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 282, 245, 34, 34, 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 208, 245, 10, 10, 9, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 282, 245, 10, 10, 9, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(232, 275), (245, 312), (258, 275), (232, 275)], 7, WHITE, rng)
    # Tie branch
    ge.draw_chalk_polyline(arr, [(115, 435), (385, 435)], 9, WHITE, rng)
    draw_chalk_text_block(arr, ["NIGHT", "OWL", "'64"], 450, 155, 42, 60, WHITE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_night_owl.png"), 640, 440)
    count += 1

    # 8. AUTHENTIC AMERICAN HOBO CHALK CODE SIGNS!
    rng = np.random.default_rng(708)
    arr = np.zeros((620, 980, 4), dtype=np.uint8)
    # Safe camp (crossed lines + circle)
    ge.draw_chalk_polyline(arr, [(115, 115), (215, 185)], 8, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(215, 115), (115, 185)], 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 165, 150, 32, 32, 7, WHITE, rng)
    draw_chalk_text_block(arr, ["SAFE CAMP"], 245, 125, 28, 42, WHITE, rng)
    # Kind woman (cat symbol)
    ge.draw_chalk_ellipse(arr, 165, 305, 38, 32, 7, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(135, 280), (145, 245), (162, 274)], 7, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(195, 280), (185, 245), (168, 274)], 7, WHITE, rng)
    draw_chalk_text_block(arr, ["KIND LADY"], 245, 282, 28, 42, WHITE, rng)
    # Railroad Bull Beware (triangle with X)
    ge.draw_chalk_polyline(arr, [(115, 490), (165, 405), (215, 490), (115, 490)], 8, YELLOW, rng)
    ge.draw_chalk_polyline(arr, [(145, 475), (185, 435)], 6, YELLOW, rng)
    ge.draw_chalk_polyline(arr, [(185, 475), (145, 435)], 6, YELLOW, rng)
    draw_chalk_text_block(arr, ["RAIL BULL"], 245, 438, 28, 42, YELLOW, rng)
    # Right side: Water + This Way
    for wy in (165, 195, 225):
        pts = [(620 + k * 24, wy + (10 if k % 2 == 0 else -10)) for k in range(7)]
        ge.draw_chalk_polyline(arr, pts, 7, BLUE, rng)
    draw_chalk_text_block(arr, ["GOOD WATER"], 610, 255, 26, 38, BLUE, rng)
    draw_chalk_arrow(arr, 630, 410, 175, "E", WHITE, rng)
    draw_chalk_text_block(arr, ["THIS WAY"], 620, 445, 26, 38, WHITE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_hobo_code.png"), 680, 460)
    count += 1

    # 9. MOONSHINE JOE (Crescent moon face smoking pipe)
    rng = np.random.default_rng(709)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    # Crescent outer & inner arcs
    ge.draw_chalk_ellipse(arr, 265, 290, 155, 165, 9, WHITE, rng, a0=0.45, a1=2 * math.pi - 0.45)
    ge.draw_chalk_ellipse(arr, 325, 290, 115, 130, 8, WHITE, rng, a0=0.75, a1=2 * math.pi - 0.75)
    # Moon nose & eye & pipe
    ge.draw_chalk_ellipse(arr, 225, 235, 12, 12, 7, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(240, 335), (345, 355), (365, 322), (382, 330), (368, 372), (338, 368)], 7, WHITE, rng)
    for sx, sy in [(385, 275), (410, 235)]:
        ge.draw_chalk_ellipse(arr, sx, sy, 14, 12, 6, WHITE, rng)
    draw_chalk_text_block(arr, ["MOONSHINE", "JOE", "'47"], 455, 155, 36, 54, WHITE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_moonshine_joe.png"), 640, 440)
    count += 1

    # 10. STRAY CAT (Minimalist pale-blue streak cat on suitcase)
    rng = np.random.default_rng(710)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    # Suitcase
    ge.draw_chalk_polyline(arr, [(115, 365), (355, 365), (355, 485), (115, 485), (115, 365)], 8, BLUE, rng)
    ge.draw_chalk_polyline(arr, [(195, 365), (195, 338), (275, 338), (275, 365)], 7, BLUE, rng)
    # Cat sitting atop
    ge.draw_chalk_ellipse(arr, 235, 290, 58, 72, 8, BLUE, rng)
    ge.draw_chalk_ellipse(arr, 235, 188, 46, 42, 8, BLUE, rng)
    ge.draw_chalk_polyline(arr, [(195, 165), (198, 118), (228, 150)], 7, BLUE, rng)
    ge.draw_chalk_polyline(arr, [(275, 165), (272, 118), (242, 150)], 7, BLUE, rng)
    ge.draw_chalk_polyline(arr, ge.eval_bezier((290, 345), (370, 325), (375, 225), (335, 205), 18), 7, BLUE, rng)
    draw_chalk_text_block(arr, ["STRAY", "CAT", "'68"], 445, 155, 42, 60, BLUE, rng)
    draw_chalk_arrow(arr, 455, 420, 145, "E", BLUE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_stray_cat.png"), 640, 440)
    count += 1

    # 11. RAMBLIN' SOLO (Bindle on stick + tracks to horizon)
    rng = np.random.default_rng(711)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    # Converging railroad tracks
    ge.draw_chalk_polyline(arr, [(85, 475), (245, 240)], 8, WHITE, rng)
    ge.draw_chalk_polyline(arr, [(415, 475), (255, 240)], 8, WHITE, rng)
    for k in range(6):
        t = k / 5.5
        y = 465 - t * 205
        xl = 95 + t * 145
        xr = 405 - t * 145
        ge.draw_chalk_polyline(arr, [(xl, y), (xr, y)], 6, WHITE, rng)
    # Rising sun behind tracks
    ge.draw_chalk_ellipse(arr, 250, 240, 72, 68, 7, YELLOW, rng, a0=math.pi, a1=2 * math.pi)
    draw_chalk_text_block(arr, ["RAMBLIN'", "SOLO", "'59"], 465, 155, 38, 56, WHITE, rng)
    draw_chalk_arrow(arr, 475, 420, 140, "W", WHITE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_ramblin_solo.png"), 640, 440)
    count += 1

    # 12. YARD PHANTOM (Friendly chalk bedsheet ghost on rail wheel)
    rng = np.random.default_rng(712)
    arr = np.zeros((580, 920, 4), dtype=np.uint8)
    # Ghost outline
    ge.draw_chalk_polyline(arr, [(165, 355), (175, 185), (245, 125), (315, 185), (325, 355), (295, 325), (265, 360), (235, 325), (200, 360), (165, 355)], 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 218, 222, 12, 16, 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 272, 222, 12, 16, 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 245, 272, 16, 22, 7, WHITE, rng)
    # Rail wheel under ghost
    ge.draw_chalk_ellipse(arr, 245, 435, 58, 58, 8, WHITE, rng)
    ge.draw_chalk_ellipse(arr, 245, 435, 18, 18, 7, WHITE, rng)
    draw_chalk_text_block(arr, ["YARD", "PHANTOM", "'53"], 430, 155, 38, 56, WHITE, rng)
    draw_chalk_arrow(arr, 765, 215, 120, "N", WHITE, rng)
    ge.trim_and_save(Image.fromarray(arr, "RGBA"), os.path.join(OUT, "mk_yard_phantom.png"), 640, 440)
    count += 1

    print(f"Generated {count} classic chalk hobo monikers.")


def generate_tags_and_slogans():
    specs = [
        ("tg_stay_free", ["STAY FREE"], (246, 246, 242), (16, 16, 20), (255, 215, 40), "spray", True, False, True, False, 801),
        ("tg_rust_sleeps", ["RUST NEVER", "SLEEPS"], (232, 42, 46), (14, 14, 18), (246, 246, 242), "mop", True, False, False, False, 802),
        ("tg_bound_glory", ["BOUND FOR", "GLORY"], (248, 238, 202), (18, 16, 16), (255, 165, 35), "spray", True, True, False, False, 803),
        ("tg_ghost_train", ["GHOST TRAIN"], (152, 255, 145), (14, 18, 14), (245, 255, 240), "mop", True, False, False, True, 804),
        ("tg_no_yardmasters", ["NO GODS", "NO YARDMASTERS"], (248, 248, 245), (185, 22, 28), (235, 35, 38), "spray", True, False, False, False, 805),
        ("tg_rolling_thunder", ["ROLLING", "THUNDER"], (255, 228, 38), (16, 16, 22), (75, 220, 255), "spray", True, False, False, True, 806),
        ("tg_born_ramble", ["BORN TO", "RAMBLE"], (244, 242, 235), None, None, "chalk", True, False, False, False, 807),
        ("tg_highball", ["HIGHBALL!!"], (248, 248, 245), (16, 16, 20), (255, 78, 36), "mop", True, True, False, False, 808),
        ("tg_milepost_zero", ["MILEPOST ZERO", "DOWN THE LINE"], (250, 220, 95), (16, 14, 18), (250, 220, 95), "spray", True, False, True, False, 809),
        ("tg_ride_rails", ["RIDE THE", "RAILS"], (85, 228, 255), (14, 18, 28), (255, 245, 220), "spray", True, False, False, True, 810),
        ("tg_end_of_line", ["END OF", "THE LINE"], (245, 92, 42), (16, 14, 16), (255, 232, 65), "mop", True, False, False, False, 811),
        ("tg_nowhere_express", ["NOWHERE", "EXPRESS"], (235, 155, 255), (18, 12, 26), (95, 245, 255), "spray", True, True, False, False, 812),
    ]
    for fid, lines, col, sh, acc, st, ul, cr, ha, qu, seed in specs:
        im = ge.render_handstyle_lines(lines, color=col, shadow_color=sh, accent_color=acc, style=st, add_underline=ul, add_crown=cr, add_halo=ha, add_quotes=qu, seed=seed)
        ge.trim_and_save(im, os.path.join(OUT, fid + ".png"), 880, 420)

    # 13 & 14: AUTHENTIC MULTI-WRITER YARD TAG COLLAGES (overlapping tags from 5 different yards!)
    for idx, (fid, words_colors, seed) in enumerate([
        ("tg_yard_collage_1", [
            ("KRAZ", (245, 245, 240), (16, 16, 20), "mop", 60, 40, 0.72),
            ("SLICK '74", (255, 224, 38), (18, 16, 14), "spray", 420, 85, 0.65),
            ("VEX", (232, 38, 42), (16, 14, 16), "mop", 190, 230, 0.78),
            ("RAMBLER", (240, 238, 228), None, "chalk", 610, 260, 0.62),
            ("ZERO", (82, 225, 255), (14, 18, 24), "spray", 840, 90, 0.68),
        ], 813),
        ("tg_yard_collage_2", [
            ("SMOKE", (215, 220, 228), (16, 16, 20), "mop", 45, 90, 0.74),
            ("DRIFT", (255, 85, 185), (18, 14, 22), "spray", 390, 40, 0.68),
            ("LOCO 99", (155, 255, 65), (14, 18, 14), "spray", 680, 195, 0.70),
            ("FREIGHT", (250, 130, 32), (16, 14, 14), "mop", 160, 255, 0.72),
            ("W -> '67", (252, 238, 145), None, "chalk", 890, 320, 0.58),
        ], 814),
    ]):
        collage = Image.new("RGBA", (1450, 620), (0, 0, 0, 0))
        for i, (w, c, sh, st, ox, oy, sc) in enumerate(words_colors):
            t = ge.render_handstyle_lines([w], color=c, shadow_color=sh, style=st, add_underline=(i % 2 == 0), add_crown=(i == 0), seed=seed + i * 17)
            nw, nh = int(t.width * sc), int(t.height * sc)
            t = t.resize((nw, nh), Image.Resampling.LANCZOS)
            collage.alpha_composite(t, (min(ox, 1450 - nw), min(oy, 620 - nh)))
        ge.trim_and_save(collage, os.path.join(OUT, fid + ".png"), 1024, 460)

    print("Generated 14 handstyle tags, rail slogans & yard tag collages.")


def generate_stencils_and_buffs():
    # --- 1 & 2: AUTHENTIC RAILROAD "BUFF" PRIMER PATCHES OVER REAL GRAFFITI! ---
    buff_specs = [
        ("st_buff_primer_grey", "ws_apex.png", (128, 132, 136), "STILL HERE", (245, 245, 240), 901),
        ("st_buff_oxide_red", "ws_kilo.png", (118, 52, 42), "CANT BUFF US", (255, 232, 58), 902),
        ("st_buff_stamp_out", "ws_blaze.png", (38, 40, 44), "RE-TAGGED", (95, 245, 255), 903),
    ]
    for fid, under_png, patch_col, over_text, over_col, seed in buff_specs:
        rng = np.random.default_rng(seed)
        W, H = 1200, 560
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        upath = os.path.join(OUT, under_png)
        if os.path.exists(upath):
            u = Image.open(upath).convert("RGBA")
            sc = min((W * 0.90) / u.width, (H * 0.88) / u.height)
            u = u.resize((int(u.width * sc), int(u.height * sc)), Image.Resampling.LANCZOS)
            # Slightly weathered older graffiti underneath
            u_arr = np.asarray(u, dtype=np.float32)
            u_arr[:, :, 3] *= 0.86
            canvas.alpha_composite(Image.fromarray(u_arr.astype(np.uint8), "RGBA"), ((W - u.width) // 2, (H - u.height) // 2))
        # Sloppy rolled-on railroad primer/buff rectangle covering the middle 65%
        pm = Image.new("L", (W, H), 0)
        dp = ImageDraw.Draw(pm)
        px0, py0, px1, py1 = int(W * 0.16), int(H * 0.19), int(W * 0.84), int(H * 0.82)
        dp.rectangle([px0, py0, px1, py1], fill=255)
        # Rough roller overhangs on edges
        for _ in range(36):
            rx = int(rng.integers(px0 - 20, px1 + 20))
            ry = int(rng.choice([py0, py1]) + rng.integers(-18, 18))
            dp.rectangle([rx - 32, ry - 14, rx + 32, ry + 14], fill=255)
        pm = pm.filter(ImageFilter.GaussianBlur(2.5))
        pm_arr = np.asarray(pm, dtype=np.float32) / 255.0
        nap = rng.uniform(0.85, 1.0, pm_arr.shape).astype(np.float32)
        p_rgb = np.full((H, W, 3), patch_col, dtype=np.float32) * (0.90 + 0.14 * nap[:, :, None])
        patch_rgba = Image.fromarray(np.clip(p_rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        patch_rgba.putalpha(Image.fromarray((np.clip(pm_arr * 0.92 * nap, 0, 1) * 255).astype(np.uint8), "L"))
        canvas = Image.alpha_composite(canvas, patch_rgba)
        # Fresh dripping tag painted right back over the buff patch!
        tag = ge.render_handstyle_lines([over_text], color=over_col, shadow_color=(16, 16, 20), style="mop", add_underline=True, seed=seed + 50)
        sc = min((W * 0.62) / tag.width, (H * 0.50) / tag.height)
        tag = tag.resize((int(tag.width * sc), int(tag.height * sc)), Image.Resampling.LANCZOS)
        canvas.alpha_composite(tag, ((W - tag.width) // 2, (H - tag.height) // 2))
        ge.trim_and_save(canvas, os.path.join(OUT, fid + ".png"), 1024, 480)

    # --- 4-8: SPRAY STENCILS WITH OVERSPRAY MIST ---
    def make_stencil(fid, draw_fn, color, bg_mist, seed, w=800, h=640):
        rng = np.random.default_rng(seed)
        m = Image.new("L", (w, h), 0)
        dr = ImageDraw.Draw(m)
        draw_fn(dr, w, h)
        # Add realistic spray stencil grain + mist halo
        m_arr = np.asarray(m, dtype=np.float32) / 255.0
        grain = rng.uniform(0.76, 1.05, m_arr.shape).astype(np.float32)
        m_clean = Image.fromarray((np.clip(m_arr * grain, 0, 1) * 255).astype(np.uint8), "L")
        mist = m.filter(ImageFilter.GaussianBlur(14))
        mist_arr = (np.asarray(mist, dtype=np.float32) * 0.42).astype(np.uint8)
        out = ge.colorize_mask(Image.fromarray(mist_arr, "L"), bg_mist)
        out = Image.alpha_composite(out, ge.colorize_mask(m_clean, color))
        out = ge.add_paint_drips(out, color, rng, count=8, min_len=20, max_len=85, width=4, source_mask=np.asarray(m))
        out = ge.add_spray_splatter(out, color, rng, center_mask=np.asarray(m), count=130, spread=28)
        ge.trim_and_save(out, os.path.join(OUT, fid + ".png"), 720, 560)

    # 4. Stencil Biohazard / "HOT FREIGHT"
    def draw_bio(dr, w, h):
        cx, cy = w // 2, h // 2 - 45
        for ang in (90, 210, 330):
            rad = math.radians(ang)
            ox, oy = cx + 78 * math.cos(rad), cy - 78 * math.sin(rad)
            dr.ellipse([ox - 88, oy - 88, ox + 88, oy + 88], fill=255)
            ix, iy = cx + 104 * math.cos(rad), cy - 104 * math.sin(rad)
            dr.ellipse([ix - 64, iy - 64, ix + 64, iy + 64], fill=0)
        dr.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], fill=0)
        dr.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=255)
        dr.ellipse([cx - 65, cy - 65, cx + 65, cy + 65], outline=255, width=14)
    make_stencil("st_biohazard", draw_bio, (255, 224, 32), (18, 18, 22), 904)

    # 5. Stencil Steam Locomotive Silhouette
    def draw_loco(dr, w, h):
        # Boiler, cab, smokestack, cowcatcher, drivers
        dr.rectangle([170, 240, 580, 395], fill=255)
        dr.rectangle([575, 175, 705, 420], fill=255)
        dr.rectangle([600, 215, 675, 295], fill=0)  # cab window cutout
        dr.polygon([(205, 240), (190, 120), (265, 120), (250, 240)], fill=255)  # stack
        dr.ellipse([330, 195, 415, 265], fill=255)  # dome
        dr.polygon([(170, 365), (90, 445), (170, 445)], fill=255)  # cowcatcher
        for wx in (260, 370, 480):
            dr.ellipse([wx - 48, 385, wx + 48, 481], fill=255)
            dr.ellipse([wx - 22, 411, wx + 22, 455], fill=0)
        # Smoke plume puffs
        for sx, sy, sr in [(280, 105, 42), (370, 88, 52), (475, 82, 58), (585, 85, 50)]:
            dr.ellipse([sx - sr, sy - sr * 0.7, sx + sr, sy + sr * 0.7], fill=255)
    make_stencil("st_steam_loco", draw_loco, (245, 245, 238), (20, 20, 24), 905)

    # 6. Stencil Peace Sign & Starburst
    def draw_peace(dr, w, h):
        cx, cy, r = w // 2, h // 2, 215
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=32)
        dr.line([(cx, cy - r + 15), (cx, cy + r - 15)], fill=255, width=30)
        dr.line([(cx, cy), (cx - int(r * 0.68), cy + int(r * 0.68))], fill=255, width=30)
        dr.line([(cx, cy), (cx + int(r * 0.68), cy + int(r * 0.68))], fill=255, width=30)
        # Stencil bridge gaps
        dr.rectangle([cx - 18, cy - r - 5, cx + 18, cy - r + 42], fill=0)
        dr.rectangle([cx - 18, cy + r - 42, cx + 18, cy + r + 5], fill=0)
    make_stencil("st_peace_sign", draw_peace, (250, 246, 236), (225, 42, 56), 906)

    # 7. Stencil Skull & Crossed Wrenches
    def draw_skull_st(dr, w, h):
        cx, cy = w // 2, h // 2 - 20
        dr.ellipse([cx - 145, cy - 155, cx + 145, cy + 125], fill=255)
        dr.rectangle([cx - 90, cy + 65, cx + 90, cy + 195], fill=255)
        dr.ellipse([cx - 95, cy - 45, cx - 22, cy + 32], fill=0)
        dr.ellipse([cx + 22, cy - 45, cx + 95, cy + 32], fill=0)
        dr.polygon([(cx, cy + 32), (cx - 24, cy + 82), (cx + 24, cy + 82)], fill=0)
        for tx in range(cx - 60, cx + 65, 30):
            dr.rectangle([tx - 6, cy + 125, tx + 6, cy + 195], fill=0)
    make_stencil("st_skull_stencil", draw_skull_st, (246, 244, 236), (18, 18, 22), 907)

    # 8. Stencil Open Handprint
    def draw_hand(dr, w, h):
        cx, cy = w // 2, h // 2 + 55
        dr.rounded_rectangle([cx - 115, cy - 85, cx + 115, cy + 145], radius=65, fill=255)
        # Four fingers
        for fx, top in [(-88, -255), (-30, -295), (30, -285), (88, -235)]:
            dr.rounded_rectangle([cx + fx - 24, cy + top, cx + fx + 24, cy - 45], radius=22, fill=255)
        # Thumb
        dr.polygon([(cx - 100, cy + 45), (cx - 210, cy - 65), (cx - 170, cy - 105), (cx - 75, cy - 15)], fill=255)
    make_stencil("st_handprint", draw_hand, (232, 42, 42), (245, 245, 240), 908)

    print("Generated 8 stencils & railroad buff patches.")


if __name__ == "__main__":
    generate_monikers()
    generate_tags_and_slogans()
    generate_stencils_and_buffs()
