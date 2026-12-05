"""Processes the 4 new v0.2.0 AI masterpiece murals (Ozzy Tribute, Chimp Mural,
Writer KRAZ Mural, Catrina Hopper Mural) into clean flush-bottom RGBA PNGs."""
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import process_graffiti as pg

ART_DIR = "/home/jamesp/.gemini/antigravity/brain/5ebce31c-b606-4a44-af0d-68a4ead7ddfd"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Graffiti", "Images")

ITEMS = [
    ("ozzy_mural_chroma_final_1796496089615.jpg",             "wc_ozzy_tribute.png",     1600, 620, 0.25),
    ("freight_chimp_mural_final_1796496083144.jpg",           "e2e_chimp_mural.png",     1600, 520, 0.30),
    ("kraz_graffiti_mural_final_1796496090453.jpg",           "e2e_writer_kraz.png",     1600, 520, 0.15),
    ("catrina_hopper_graffiti_mural_final_1796496081446.jpg", "e2e_catrina_hopper.png",  1600, 500, 0.35),
]


def clean_green_ultra(img: Image.Image) -> Image.Image:
    rgba = pg.key_chroma(img, "green")
    arr = np.asarray(rgba, dtype=np.float32) / 255.0
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]

    # Remove any interior pure green holes & semi-transparent olive fringe
    green_dom = g - np.maximum(r, b)
    a = np.where((green_dom > 0.14) & (g > 0.30), 0.0, a)

    # Identify 3-px outer edge band near transparent pixels for aggressive olive/green despill
    is_tr = a < 0.15
    near = is_tr.copy()
    for _ in range(4):
        n2 = near.copy()
        n2[1:, :] |= near[:-1, :]
        n2[:-1, :] |= near[1:, :]
        n2[:, 1:] |= near[:, :-1]
        n2[:, :-1] |= near[:, 1:]
        near = n2

    # On edge pixels where green bled into red/orange/dark outlines, clamp G cleanly
    edge_olive = near & (a > 0.0) & (g > np.maximum(r, b) * 0.72) & (g > 0.18)
    # Only target olive/greenish fringe (not bright yellow/orange where r > 0.85 and g < r)
    not_bright_yellow = ~((r > 0.78) & (g < r * 0.92))
    despill = edge_olive & not_bright_yellow
    g = np.where(despill, np.minimum(g, np.maximum(r, b) * 0.55), g)
    # Soften alpha on remaining greenish fringe pixels
    a = np.where(near & (green_dom > 0.04), a * np.clip(1.0 - (green_dom - 0.04) * 10.0, 0.0, 1.0), a)
    a = np.where(a < 0.06, 0.0, a)

    out = np.dstack([np.clip(r, 0, 1), np.clip(g, 0, 1), np.clip(b, 0, 1), np.clip(a, 0, 1)])
    return Image.fromarray((out * 255.0 + 0.5).astype(np.uint8), "RGBA")


def flush_bottom_crop(rgba: Image.Image, max_w: int, max_h: int, baseline_frac: float) -> Image.Image:
    arr = np.asarray(rgba)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 20)
    if len(xs) == 0:
        return rgba
    x0 = max(0, int(xs.min()) - 8)
    x1 = min(rgba.width, int(xs.max()) + 9)
    y0 = max(0, int(ys.min()) - 8)

    # Find the solid flat bottom baseline (the lowest row with substantial artwork width)
    row_counts = (alpha > 40).sum(axis=1)
    min_row_w = int((x1 - x0) * baseline_frac)
    solid_rows = np.where(row_counts >= min_row_w)[0]
    y1 = int(solid_rows[-1]) + 1 if len(solid_rows) > 0 else int(ys.max()) + 1

    cropped = rgba.crop((x0, y0, x1, y1))
    # 8px transparent side/top border so Clamp never bleeds; 2px bottom so it sits dead flush on car sill!
    out = Image.new("RGBA", (cropped.width + 16, cropped.height + 10), (0, 0, 0, 0))
    out.paste(cropped, (8, 8))

    scale = min(1.0, max_w / out.width, max_h / out.height)
    if scale < 1.0:
        nw = max(16, int(round(out.width * scale)))
        nh = max(16, int(round(out.height * scale)))
        out = out.resize((nw, nh), Image.Resampling.LANCZOS)
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for src_name, dst_name, mw, mh, bf in ITEMS:
        src = os.path.join(ART_DIR, src_name)
        dst = os.path.join(OUT_DIR, dst_name)
        im = Image.open(src)
        rgba = clean_green_ultra(im)
        rgba = flush_bottom_crop(rgba, mw, mh, bf)
        rgba.save(dst, "PNG", optimize=True)
        print(f"Saved {dst_name}: {rgba.size}, {os.path.getsize(dst)/1024:.1f} KB")


if __name__ == "__main__":
    main()
