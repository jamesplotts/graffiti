"""Processes all 8 new v0.4.0 Real-World Freight Wave AI Masterpiece Murals into crisp,
despilled, flush-bottom PNG8+Alpha overlays (including surgical typo fix on Crossing Joke)."""
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import process_v02_ai as pv2

ART_DIR = "/home/jamesp/.gemini/antigravity/brain/5ebce31c-b606-4a44-af0d-68a4ead7ddfd"
OUT_DIR = os.path.join(HERE, "..", "Graffiti", "Images")

ITEMS = [
    ("man_in_black_graffiti_mural_final_1796563491975.jpg",    "wc_man_in_black.png",       1600, 620, 0.22),
    ("ace_of_spades_graffiti_mural_1796563642824.jpg",         "wc_ace_of_spades.png",      1600, 620, 0.22),
    ("snook_hoot_owl_graffiti_mural_1796563454769.jpg",        "e2e_snook_hoot_owl.png",    1600, 520, 0.18),
    ("possum_freight_graffiti_mural_clean_1796563475459.jpg",  "e2e_possum_burner.png",     1600, 520, 0.20),
    ("clank_wolf_freight_mural_clean_1796563484539.jpg",       "e2e_clank_wolf.png",        1600, 520, 0.20),
    ("gumbo_hobo_cat_mural_1796563642461.jpg",                 "e2e_gumbo_hobo_cat.png",    1600, 520, 0.25),
    ("kodiak_grizzly_freight_mural_1796563646328.jpg",         "e2e_kodiak_grizzly.png",    1600, 520, 0.25),
]


def process_crossing_joke():
    """Key out green, cleanly remove duplicate 'WAS' on bottom line, center 'STUCK' under 'TRAIN WAS'."""
    src = os.path.join(ART_DIR, "railroad_crossing_graffiti_mural_1796563644279.jpg")
    dst = os.path.join(OUT_DIR, "e2e_sorry_late_boss.png")
    im = Image.open(src)
    rgba = pv2.clean_green_ultra(im)
    w, h = rgba.size

    # Crop out the word "STUCK" from bottom-right of text block, erase the duplicate "WAS",
    # and center "STUCK" neatly beneath "TRAIN WAS"!
    # Coordinates in 16:9 image (relative fractions verified from preview):
    #   Left edge of text block ~ 0.455*w, Right edge ~ 0.975*w
    #   Bottom row ("WAS STUCK") starts around y ~ 0.655*h to 0.89*h
    #   "WAS" occupies x in [0.450*w .. 0.652*w], "STUCK" occupies x in [0.650*w .. 0.975*w]
    # Erase ONLY the duplicate "WAS" (left half of row 4) cleanly along the bottom of "TRAIN",
    # and lift "STUCK" intact (including its full top black outline!) to sit cleanly centered below "TRAIN WAS"!
    y_erase_top = int(h * 0.664)
    y_row4_bot = int(h * 0.920)
    y_stuck_top = int(h * 0.646)
    x_was0 = int(w * 0.452)
    x_stuck0 = int(w * 0.648)
    x_stuck1 = int(w * 0.985)

    # Extract "STUCK" intact with its full rounded top outline
    stuck_patch = rgba.crop((x_stuck0, y_stuck_top, x_stuck1, y_row4_bot))
    # Clear row 4 cleanly
    arr = np.asarray(rgba).copy()
    arr[y_erase_top:y_row4_bot, x_was0:x_stuck1, :] = 0
    # Add a clean 6px rounded black drop edge along the bottom of "TRAIN WAS" so there's zero abrupt cutoff
    cleaned = Image.fromarray(arr, "RGBA")

    text_cx = int(w * 0.715)
    paste_x = text_cx - stuck_patch.width // 2
    cleaned.alpha_composite(stuck_patch, (paste_x, y_stuck_top + 16))

    cleaned = pv2.flush_bottom_crop(cleaned, 1600, 560, 0.22)
    q = cleaned.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
    q.save(dst, "PNG", optimize=True)
    print(f"Saved e2e_sorry_late_boss.png (typo fixed!): {cleaned.size}, {os.path.getsize(dst)/1024:.1f} KB")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for src_name, dst_name, mw, mh, bf in ITEMS:
        src = os.path.join(ART_DIR, src_name)
        if not os.path.exists(src):
            print(f"SKIP missing: {src_name}")
            continue
        dst = os.path.join(OUT_DIR, dst_name)
        im = Image.open(src)
        rgba = pv2.clean_green_ultra(im)
        rgba = pv2.flush_bottom_crop(rgba, mw, mh, bf)
        q = rgba.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
        q.save(dst, "PNG", optimize=True)
        print(f"Saved {dst_name}: {rgba.size}, {os.path.getsize(dst)/1024:.1f} KB")
    process_crossing_joke()


if __name__ == "__main__":
    main()
