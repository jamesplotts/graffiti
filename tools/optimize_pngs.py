"""Quantizes any remaining 32-bit RGBA PNGs in Graffiti/Images/ to crisp 256-color
indexed PNG8+Alpha (FASTOCTREE + Floyd-Steinberg) so all 1,000 overlays pack into ~55 MB
while remaining visually indistinguishable in Railroader's URP decal renderer."""
import concurrent.futures
import os
from PIL import Image

IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Graffiti", "Images")


def opt_one(fname):
    p = os.path.join(IMG_DIR, fname)
    before = os.path.getsize(p)
    with Image.open(p) as im:
        if im.mode == "P":
            return (before, before, False)
        rgba = im.convert("RGBA")
        q = rgba.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
        q.save(p, "PNG", optimize=True)
    after = os.path.getsize(p)
    return (before, after, True)


def main():
    files = sorted(f for f in os.listdir(IMG_DIR) if f.endswith(".png"))
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        results = list(ex.map(opt_one, files))
    tot_b = sum(r[0] for r in results)
    tot_a = sum(r[1] for r in results)
    conv = sum(1 for r in results if r[2])
    print(f"Checked {len(files)} PNGs (quantized {conv} RGBA -> PNG8+Alpha)")
    print(f"Total size: {tot_b/(1024*1024):.1f} MB -> {tot_a/(1024*1024):.1f} MB")


if __name__ == "__main__":
    main()
