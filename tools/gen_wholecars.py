"""Generates 10 panoramic Wholecar & End-to-End freight train mural productions."""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graffiti_engine as ge

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Graffiti", "Images")


def make_organic_banner_mask(w, h, rng):
    """Creates a spray-painted ragged banner silhouette (NOT a harsh rectangle!) so wholecars
    blend organically onto any railcar livery with cloudy spray mist & drips along edges."""
    m = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(m)
    pad_x, pad_y = int(w * 0.045), int(h * 0.11)
    # Build cloud-like overlapping spray puffs around the inner banner
    dr.rounded_rectangle([pad_x, pad_y, w - pad_x, h - pad_y], radius=48, fill=255)
    for _ in range(95):
        side = rng.integers(0, 4)
        if side == 0:
            cx, cy = rng.uniform(pad_x, w - pad_x), pad_y + rng.normal(0, 18)
        elif side == 1:
            cx, cy = rng.uniform(pad_x, w - pad_x), h - pad_y + rng.normal(0, 18)
        elif side == 2:
            cx, cy = pad_x + rng.normal(0, 22), rng.uniform(pad_y, h - pad_y)
        else:
            cx, cy = w - pad_x + rng.normal(0, 22), rng.uniform(pad_y, h - pad_y)
        rx = rng.uniform(35, 95)
        ry = rng.uniform(25, 62)
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(10))
    arr = np.asarray(m, dtype=np.float32) / 255.0
    # Add fine spray grain along edges
    noise = rng.normal(0, 0.12, arr.shape).astype(np.float32)
    arr = np.clip((arr - 0.25) * 1.9 + noise * (arr * (1.0 - arr) * 4.0), 0.0, 1.0)
    return Image.fromarray((arr * 255.0).astype(np.uint8), "L")


def compose_wholecar(fid, word, bg_fn, letter_fn, drip_color, seed):
    W, H = 1800, 620
    rng = np.random.default_rng(seed)
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bg_fn(bg, rng)
    mask = make_organic_banner_mask(W, H, rng)
    bg.putalpha(mask)

    letters = letter_fn(rng)
    # Scale letters to fit cleanly across the mural
    scale = min((W * 0.84) / letters.width, (H * 0.78) / letters.height)
    nw, nh = int(letters.width * scale), int(letters.height * scale)
    letters = letters.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = (W - nw) // 2
    oy = (H - nh) // 2 + 8

    out = bg.copy()
    out.alpha_composite(letters, (ox, oy))
    out = ge.add_paint_drips(out, drip_color, rng, count=28, min_len=25, max_len=115, width=6, source_mask=np.asarray(mask))
    out = ge.add_spray_splatter(out, drip_color, rng, center_mask=np.asarray(mask), count=180, spread=32)
    return ge.trim_and_save(out, os.path.join(OUT, fid + ".png"), 1280, 480)


def main():
    results = []

    # 1. MIDNIGHT — city skyline + crescent moon + stars
    def bg_midnight(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (14, 18, 56)), (0.55, (38, 32, 108)), (1.0, (98, 42, 132))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        for _ in range(110):
            x, y = int(rng.integers(40, W - 40)), int(rng.integers(40, H * 0.65))
            r = int(rng.integers(1, 4))
            dr.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 210, 230))
        # Crescent moon
        dr.ellipse([160, 75, 290, 205], fill=(255, 240, 155, 255))
        dr.ellipse([195, 65, 315, 190], fill=(22, 24, 72, 255))
        # Skyline silhouette
        x = 60
        while x < W - 60:
            bw = int(rng.integers(55, 130))
            bh = int(rng.integers(140, 310))
            dr.rectangle([x, H - bh, x + bw - 6, H], fill=(12, 14, 28, 255))
            for wy in range(H - bh + 18, H - 30, 26):
                for wx in range(x + 12, x + bw - 22, 22):
                    if rng.random() < 0.45:
                        dr.rectangle([wx, wy, wx + 10, wy + 14], fill=(255, 218, 92, 220))
            x += bw

    results.append(("wc_midnight", compose_wholecar(
        "wc_midnight", "MIDNIGHT", bg_midnight,
        lambda rng: ge.render_throwup("MIDNIGHT", fill_mode="chrome", outline_color=(12, 12, 20), shadow_color=(52, 195, 255), aura_color=(255, 225, 75), seed=401),
        (52, 195, 255), 501)))

    # 2. OUTLAW — desert sunset, mesas & saguaro cacti
    def bg_desert(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (132, 28, 52)), (0.45, (238, 102, 34)), (0.75, (255, 205, 68)), (1.0, (68, 24, 18))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        # Giant desert sun
        dr.ellipse([W // 2 - 210, 70, W // 2 + 210, 490], fill=(255, 242, 130, 215))
        # Distant mesas
        dr.polygon([(0, H), (0, 410), (240, 370), (310, 290), (540, 290), (610, 390), (1180, 385), (1260, 275), (1540, 275), (1640, 395), (W, 400), (W, H)], fill=(52, 18, 24, 255))
        # Saguaro cacti silhouettes
        for cx, ch in [(180, 210), (370, 155), (1440, 195), (1610, 165)]:
            by = H - 70
            dr.rounded_rectangle([cx - 14, by - ch, cx + 14, by], radius=12, fill=(28, 10, 16, 255))
            dr.rounded_rectangle([cx - 52, by - ch * 0.65, cx - 14, by - ch * 0.45], radius=10, fill=(28, 10, 16, 255))
            dr.rounded_rectangle([cx - 52, by - ch * 0.85, cx - 32, by - ch * 0.45], radius=10, fill=(28, 10, 16, 255))
            dr.rounded_rectangle([cx + 14, by - ch * 0.55, cx + 50, by - ch * 0.35], radius=10, fill=(28, 10, 16, 255))
            dr.rounded_rectangle([cx + 30, by - ch * 0.78, cx + 50, by - ch * 0.35], radius=10, fill=(28, 10, 16, 255))

    results.append(("wc_desert_outlaw", compose_wholecar(
        "wc_desert_outlaw", "OUTLAW", bg_desert,
        lambda rng: ge.render_wildstyle("OUTLAW", [(0.0, (255, 250, 220)), (0.45, (255, 195, 45)), (1.0, (215, 45, 24))], (42, 14, 38), (14, 10, 12), (255, 240, 95), (255, 255, 255), "cracks", False, 402),
        (238, 102, 34), 502)))

    # 3. HAZARD — toxic radioactive ooze & industrial hazard stripes
    def bg_hazard(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (24, 36, 22)), (0.5, (42, 88, 28)), (1.0, (18, 24, 18))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        # Top & bottom hazard stripe bands
        for band_y in (68, H - 125):
            dr.rectangle([60, band_y, W - 60, band_y + 52], fill=(248, 212, 24, 255))
            for x in range(40, W, 85):
                dr.polygon([(x, band_y), (x + 42, band_y), (x + 12, band_y + 52), (x - 30, band_y + 52)], fill=(18, 18, 20, 255))
        # Radioactive bubbles
        for _ in range(45):
            cx, cy = int(rng.integers(100, W - 100)), int(rng.integers(130, H - 130))
            r = int(rng.integers(12, 48))
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(145, 255, 45, 110), outline=(195, 255, 90, 210), width=4)

    results.append(("wc_toxic_hazard", compose_wholecar(
        "wc_toxic_hazard", "HAZARD", bg_hazard,
        lambda rng: ge.render_wildstyle("HAZARD", [(0.0, (220, 255, 65)), (0.5, (92, 240, 38)), (1.0, (24, 150, 32))], (18, 18, 20), (10, 12, 10), (255, 232, 35), (245, 255, 210), "bubbles", False, 403),
        (135, 255, 45), 503)))

    # 4. BONE YARD — spooky purple fog, moons & silhouettes
    def bg_boneyard(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (24, 12, 42)), (0.55, (72, 26, 102)), (1.0, (28, 16, 36))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        # Misty puffs
        for _ in range(40):
            cx, cy = int(rng.integers(80, W - 80)), int(rng.integers(240, H - 60))
            rx, ry = int(rng.integers(80, 210)), int(rng.integers(35, 85))
            dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(175, 115, 230, 55))
        # Tombstones / crosses on left & right
        for tx in (180, 290, 1500, 1620):
            dr.rounded_rectangle([tx - 38, H - 220, tx + 38, H - 60], radius=36, fill=(18, 12, 26, 240))

    results.append(("wc_boneyard", compose_wholecar(
        "wc_boneyard", "BONEYARD", bg_boneyard,
        lambda rng: ge.render_wildstyle("BONEYARD", [(0.0, (250, 248, 238)), (0.55, (215, 212, 198)), (1.0, (148, 142, 132))], (14, 10, 20), (10, 8, 14), (115, 255, 95), (255, 255, 255), "cracks", False, 404),
        (165, 90, 235), 504)))

    # 5. THUNDER — storm clouds & jagged electric lightning
    def bg_thunder(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (16, 24, 48)), (0.5, (32, 68, 128)), (1.0, (18, 26, 46))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        # Lightning bolts
        for bx in (240, 620, 1180, 1540):
            pts = [(bx, 60)]
            x, y = bx, 60
            while y < H - 70:
                x += int(rng.integers(-65, 65))
                y += int(rng.integers(55, 110))
                pts.append((x, y))
            dr.line(pts, fill=(95, 225, 255, 175), width=22)
            dr.line(pts, fill=(255, 255, 255, 245), width=8)

    results.append(("wc_thunder", compose_wholecar(
        "wc_thunder", "THUNDER", bg_thunder,
        lambda rng: ge.render_wildstyle("THUNDER", [(0.0, (255, 248, 95)), (0.5, (92, 220, 255)), (1.0, (28, 92, 225))], (14, 18, 42), (10, 12, 18), (255, 245, 70), (255, 255, 255), "stars", False, 405),
        (92, 220, 255), 505)))

    # 6. KINGS — classic NYC subway royal red/gold wholecar with crown & bursts
    def bg_kings(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (135, 16, 28)), (0.5, (198, 32, 38)), (1.0, (82, 12, 22))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        # Sunburst rays from center
        cx, cy = W // 2, H // 2
        for i in range(0, 24, 2):
            a0 = i * math.pi / 12
            a1 = (i + 0.7) * math.pi / 12
            dr.polygon([(cx, cy), (cx + 1200 * math.cos(a0), cy + 1200 * math.sin(a0)), (cx + 1200 * math.cos(a1), cy + 1200 * math.sin(a1))], fill=(255, 195, 42, 70))
        for _ in range(36):
            ge.draw_sparkle(dr, int(rng.integers(100, W - 100)), int(rng.integers(80, H - 80)), int(rng.integers(14, 34)), (255, 235, 110, 210))

    results.append(("wc_kings", compose_wholecar(
        "wc_kings", "KINGS", bg_kings,
        lambda rng: ge.render_wildstyle("KINGS", [(0.0, (255, 248, 165)), (0.45, (255, 198, 38)), (1.0, (205, 115, 18))], (24, 16, 48), (14, 10, 14), (255, 255, 255), (255, 255, 240), "stars", True, 406),
        (255, 198, 38), 506)))

    # 7. DRIFT — stylized teal/cobalt ocean wave & coral sun
    def bg_wave(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (242, 232, 206)), (0.55, (120, 205, 220)), (1.0, (18, 66, 118))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        dr.ellipse([W - 430, 65, W - 160, 335], fill=(235, 68, 52, 235))
        # Rolling wave crests
        for wy, col in [(340, (22, 108, 158, 240)), (415, (14, 62, 112, 255))]:
            pts = [(0, H)]
            for x in range(0, W + 40, 40):
                y = wy + int(34 * math.sin(x * 0.012 + wy))
                pts.append((x, y))
            pts.append((W, H))
            dr.polygon(pts, fill=col)
            # White foam line
            foam = [(x, wy + int(34 * math.sin(x * 0.012 + wy))) for x in range(0, W + 40, 40)]
            dr.line(foam, fill=(245, 250, 255, 235), width=12)

    results.append(("wc_coastal_drift", compose_wholecar(
        "wc_coastal_drift", "DRIFT", bg_wave,
        lambda rng: ge.render_throwup("DRIFT", fill_mode="gradient", fill_stops=[(0.0, (255, 250, 235)), (0.5, (255, 115, 72)), (1.0, (205, 38, 46))], outline_color=(14, 24, 48), shadow_color=(18, 165, 185), aura_color=(245, 250, 255), seed=407),
        (24, 155, 195), 507)))

    # 8. SAVAGE — vibrant tropical neon jungle / tiger stripes
    def bg_jungle(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (18, 108, 58)), (0.5, (42, 178, 72)), (1.0, (16, 62, 34))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        # Bold tiger stripes across backdrop
        for x in range(80, W - 80, 145):
            dr.polygon([(x, 60), (x + 55, 60), (x - 45, H - 60), (x - 85, H - 60)], fill=(14, 26, 18, 130))
        # Tropical starburst splashes
        for _ in range(24):
            cx, cy = int(rng.integers(100, W - 100)), int(rng.integers(90, H - 90))
            r = int(rng.integers(25, 65))
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 155, 28, 95))

    results.append(("wc_neon_savage", compose_wholecar(
        "wc_neon_savage", "SAVAGE", bg_jungle,
        lambda rng: ge.render_wildstyle("SAVAGE", [(0.0, (255, 232, 42)), (0.45, (255, 118, 24)), (1.0, (225, 32, 48))], (18, 22, 18), (12, 12, 14), (175, 255, 65), (255, 255, 230), "stripes", False, 408),
        (255, 138, 24), 508)))

    # 9. IRON HORSE — vintage industrial brass/copper/soot railroad wholecar
    def bg_ironhorse(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (44, 34, 28)), (0.5, (118, 56, 32)), (1.0, (32, 24, 22))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        # Billowing stylized steam puffs & gear wheels
        for gx, gy, gr in [(210, 310, 120), (1590, 310, 120), (420, 190, 72), (1380, 420, 72)]:
            dr.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=(218, 165, 72, 185), width=18)
            dr.ellipse([gx - gr // 3, gy - gr // 3, gx + gr // 3, gy + gr // 3], fill=(218, 165, 72, 185))
            for a in range(0, 360, 30):
                rad = math.radians(a)
                dr.line([(gx + gr * 0.85 * math.cos(rad), gy + gr * 0.85 * math.sin(rad)), (gx + gr * 1.18 * math.cos(rad), gy + gr * 1.18 * math.sin(rad))], fill=(218, 165, 72, 195), width=16)

    results.append(("wc_iron_horse", compose_wholecar(
        "wc_iron_horse", "IRONHORSE", bg_ironhorse,
        lambda rng: ge.render_roller("IRONHORSE", fill_color=(248, 220, 128), outline_color=(22, 16, 14), shadow_color=(175, 42, 24), stretched=True, seed=409),
        (218, 165, 72), 509)))

    # 10. COSMOS — deep space planets, ringed Saturn & shooting stars
    def bg_cosmos(im, rng):
        W, H = im.size
        grad = ge.make_vertical_gradient(W, H, [(0.0, (12, 10, 38)), (0.5, (48, 18, 98)), (1.0, (16, 48, 112))])
        im.paste(Image.fromarray(grad, "RGB").convert("RGBA"), (0, 0))
        dr = ImageDraw.Draw(im)
        for _ in range(160):
            x, y = int(rng.integers(50, W - 50)), int(rng.integers(50, H - 50))
            r = int(rng.integers(1, 4))
            dr.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.integers(140, 255))))
        # Ringed planet left
        dr.ellipse([115, 130, 305, 320], fill=(242, 132, 62, 245))
        dr.arc([65, 195, 355, 265], 0, 360, fill=(255, 232, 135, 235), width=14)
        # Cyan planet right
        dr.ellipse([1480, 170, 1640, 330], fill=(55, 215, 245, 240))
        dr.ellipse([1510, 200, 1555, 245], fill=(175, 248, 255, 160))

    results.append(("wc_cosmos", compose_wholecar(
        "wc_cosmos", "COSMOS", bg_cosmos,
        lambda rng: ge.render_wildstyle("COSMOS", [(0.0, (95, 248, 255)), (0.5, (255, 75, 215)), (1.0, (255, 225, 65))], (18, 12, 46), (10, 10, 18), (95, 248, 255), (255, 255, 255), "stars", False, 410),
        (255, 75, 215), 510)))

    print(f"Generated {len(results)} panoramic wholecar murals.")


if __name__ == "__main__":
    main()
