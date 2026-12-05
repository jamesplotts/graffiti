"""Processes raw generated graffiti images into clean, true-alpha transparent RGBA PNGs
for Graffiti overlays.

Supports three keying modes:
  - 'black':  Luminance-to-alpha for white/cream/pale-yellow chalk monikers & light handstyles
              generated on pure #000000 black background. Zero edge halos, authentic chalk grain!
  - 'magenta': Chroma-key removal of #FF00FF flat magenta background with border flood-fill,
               soft edge matting, and green/magenta despill.
  - 'green':   Chroma-key removal of #00FF00 flat green background with border flood-fill,
               soft edge matting, and green despill.
"""
import collections
import os
import sys
import numpy as np
from PIL import Image


def flood_exterior(mask: np.ndarray) -> np.ndarray:
    """Flood-fill True pixels in mask starting from all 4 image edges.
    Protects interior pixels of similar color that are completely enclosed by opaque outlines.
    """
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=bool)
    q = collections.deque()
    for x in range(w):
        if mask[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if mask[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if mask[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if mask[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))
    while q:
        y, x = q.popleft()
        if y > 0 and mask[y - 1, x] and not visited[y - 1, x]:
            visited[y - 1, x] = True
            q.append((y - 1, x))
        if y + 1 < h and mask[y + 1, x] and not visited[y + 1, x]:
            visited[y + 1, x] = True
            q.append((y + 1, x))
        if x > 0 and mask[y, x - 1] and not visited[y, x - 1]:
            visited[y, x - 1] = True
            q.append((y, x - 1))
        if x + 1 < w and mask[y, x + 1] and not visited[y, x + 1]:
            visited[y, x + 1] = True
            q.append((y, x + 1))
    return visited


def key_black(img: Image.Image, boost: float = 1.15) -> Image.Image:
    """Extract chalk/white/light paint strokes from a pure black background."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
    # Estimate subtle JPEG black floor from border corners
    border = np.concatenate([arr[0, :], arr[-1, :], arr[:, 0], arr[:, -1]], axis=0)
    floor = float(np.percentile(border.max(axis=1), 95))
    floor = min(max(floor, 0.03), 0.12)

    lum = arr.max(axis=2)
    alpha = np.clip((lum - floor) / (1.0 - floor) * boost, 0.0, 1.0)
    # Soft gamma so crisp chalk stays solid while faint dust feathers naturally
    alpha = np.where(alpha < 0.03, 0.0, alpha)

    # Un-premultiply RGB against black so chalk stays bright even at partial alpha
    denom = np.maximum(lum[:, :, None], 1e-4)
    rgb = np.where(alpha[:, :, None] > 0.02, np.clip(arr / denom * np.minimum(1.0, lum[:, :, None] * 1.35 + 0.55), 0.0, 1.0), 0.0)
    out = np.dstack([rgb, alpha])
    return Image.fromarray((out * 255.0 + 0.5).astype(np.uint8), "RGBA")


def key_chroma(img: Image.Image, mode: str) -> Image.Image:
    """Extract colorful spray-paint artwork from a solid magenta (#FF00FF) or green (#00FF00) background."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Sample exact background color from image borders (handles slight JPEG color drift)
    border = np.concatenate([arr[0, :], arr[-1, :], arr[:, 0], arr[:, -1]], axis=0)
    bg = np.median(border, axis=0)

    if mode == "magenta":
        # Chroma dominance of magenta (high R & B, low G)
        chroma_score = np.minimum(r, b) - g
        dist = np.sqrt((r - bg[0]) ** 2 + (g - bg[1]) ** 2 + (b - bg[2]) ** 2)
        bg_candidate = (dist < 0.38) | (chroma_score > 0.32)
    elif mode == "green":
        chroma_score = g - np.maximum(r, b)
        dist = np.sqrt((r - bg[0]) ** 2 + (g - bg[1]) ** 2 + (b - bg[2]) ** 2)
        bg_candidate = (dist < 0.38) | (chroma_score > 0.25)
    elif mode == "blue":
        chroma_score = b - np.maximum(r, g)
        dist = np.sqrt((r - bg[0]) ** 2 + (g - bg[1]) ** 2 + (b - bg[2]) ** 2)
        bg_candidate = (dist < 0.38) | (chroma_score > 0.28)
    else:
        raise ValueError(f"Unknown chroma mode: {mode}")

    # Also allow interior holes of pure chroma (e.g. inside the loop of 'P', 'A', 'O', 'R')!
    pure_bg = dist < 0.24
    exterior = flood_exterior(bg_candidate)
    # Any pixel connected to border OR clearly pure background color is keyed
    is_bg = exterior | pure_bg

    # Soft ramp on the fringe of bg_candidate
    # Distance 0.14 -> alpha 0, Distance 0.42 -> alpha 1
    soft_alpha = np.clip((dist - 0.16) / 0.24, 0.0, 1.0)
    alpha = np.where(is_bg, np.where(dist < 0.18, 0.0, soft_alpha * 0.6), 1.0)

    # Dilate 1-2px edge awareness for despill so anti-aliased outlines never show magenta/green halos
    edge_fringe = (alpha > 0.0) & ((dist < 0.55) | (chroma_score > 0.10))
    rgb = arr.copy()
    if mode == "magenta":
        # Despill: clamp R and B on fringe pixels where magenta bleeds into black/green outlines
        avg_g = g
        # Un-mix background color from semi-transparent edge pixels
        semi = (alpha > 0.02) & (alpha < 0.99)
        for c in range(3):
            unmixed = (arr[:, :, c] - (1.0 - alpha) * bg[c]) / np.maximum(alpha, 0.05)
            rgb[:, :, c] = np.where(semi, np.clip(unmixed, 0.0, 1.0), rgb[:, :, c])
        # Suppress residual magenta spill near edges
        spill = np.maximum(0.0, np.minimum(rgb[:, :, 0], rgb[:, :, 2]) - rgb[:, :, 1])
        mask_spill = edge_fringe & (spill > 0.05)
        # Only despill where alpha < 0.99 or very close to pure magenta border
        near_bg = np.zeros_like(is_bg)
        near_bg[1:, :] |= is_bg[:-1, :]
        near_bg[:-1, :] |= is_bg[1:, :]
        near_bg[:, 1:] |= is_bg[:, :-1]
        near_bg[:, :-1] |= is_bg[:, 1:]
        near_bg2 = near_bg.copy()
        near_bg2[1:, :] |= near_bg[:-1, :]
        near_bg2[:-1, :] |= near_bg[1:, :]
        near_bg2[:, 1:] |= near_bg[:, :-1]
        near_bg2[:, :-1] |= near_bg[:, 1:]
        despill_mask = near_bg2 & (spill > 0.05)
        rgb[:, :, 0] = np.where(despill_mask, rgb[:, :, 0] - spill * 0.85, rgb[:, :, 0])
        rgb[:, :, 2] = np.where(despill_mask, rgb[:, :, 2] - spill * 0.85, rgb[:, :, 2])
    elif mode == "green":
        semi = (alpha > 0.02) & (alpha < 0.99)
        for c in range(3):
            unmixed = (arr[:, :, c] - (1.0 - alpha) * bg[c]) / np.maximum(alpha, 0.05)
            rgb[:, :, c] = np.where(semi, np.clip(unmixed, 0.0, 1.0), rgb[:, :, c])
        near_bg = np.zeros_like(is_bg)
        near_bg[1:, :] |= is_bg[:-1, :]
        near_bg[:-1, :] |= is_bg[1:, :]
        near_bg[:, 1:] |= is_bg[:, :-1]
        near_bg[:, :-1] |= is_bg[:, 1:]
        near_bg2 = near_bg.copy()
        near_bg2[1:, :] |= near_bg[:-1, :]
        near_bg2[:-1, :] |= near_bg[1:, :]
        near_bg2[:, 1:] |= near_bg[:, :-1]
        near_bg2[:, :-1] |= near_bg[:, 1:]
        spill = np.maximum(0.0, rgb[:, :, 1] - np.maximum(rgb[:, :, 0], rgb[:, :, 2]))
        despill_mask = near_bg2 & (spill > 0.05)
        rgb[:, :, 1] = np.where(despill_mask, rgb[:, :, 1] - spill * 0.9, rgb[:, :, 1])
    elif mode == "blue":
        semi = (alpha > 0.02) & (alpha < 0.99)
        for c in range(3):
            unmixed = (arr[:, :, c] - (1.0 - alpha) * bg[c]) / np.maximum(alpha, 0.05)
            rgb[:, :, c] = np.where(semi, np.clip(unmixed, 0.0, 1.0), rgb[:, :, c])
        near_bg = np.zeros_like(is_bg)
        near_bg[1:, :] |= is_bg[:-1, :]
        near_bg[:-1, :] |= is_bg[1:, :]
        near_bg[:, 1:] |= is_bg[:, :-1]
        near_bg[:, :-1] |= is_bg[:, 1:]
        near_bg2 = near_bg.copy()
        near_bg2[1:, :] |= near_bg[:-1, :]
        near_bg2[:-1, :] |= near_bg[1:, :]
        near_bg2[:, 1:] |= near_bg[:, :-1]
        near_bg2[:, :-1] |= near_bg[:, 1:]
        spill = np.maximum(0.0, rgb[:, :, 2] - np.maximum(rgb[:, :, 0], rgb[:, :, 1]))
        despill_mask = near_bg2 & (spill > 0.05)
        rgb[:, :, 2] = np.where(despill_mask, rgb[:, :, 2] - spill * 0.9, rgb[:, :, 2])

    rgb = np.clip(rgb, 0.0, 1.0)
    alpha = np.where(alpha < 0.04, 0.0, alpha)
    out = np.dstack([rgb, alpha])
    return Image.fromarray((out * 255.0 + 0.5).astype(np.uint8), "RGBA")


def trim_and_resize(img: Image.Image, max_w: int = 1024, max_h: int = 512, pad: int = 12) -> Image.Image:
    """Trim transparent margins, add clean padding so decal clamping never bleeds, and cap size."""
    arr = np.asarray(img)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 12)
    if len(xs) == 0:
        return img
    x0, x1 = max(0, int(xs.min()) - pad), min(img.width, int(xs.max()) + pad + 1)
    y0, y1 = max(0, int(ys.min()) - pad), min(img.height, int(ys.max()) + pad + 1)
    cropped = img.crop((x0, y0, x1, y1))
    # Ensure a clean 6px fully-transparent border so Clamp wrapMode never smears edge pixels!
    bordered = Image.new("RGBA", (cropped.width + 12, cropped.height + 12), (0, 0, 0, 0))
    bordered.paste(cropped, (6, 6))
    scale = min(1.0, max_w / bordered.width, max_h / bordered.height)
    if scale < 1.0:
        nw = max(16, int(round(bordered.width * scale)))
        nh = max(16, int(round(bordered.height * scale)))
        bordered = bordered.resize((nw, nh), Image.Resampling.LANCZOS)
    return bordered


def process_one(src: str, dst: str, mode: str, max_w: int = 1024, max_h: int = 512):
    img = Image.open(src)
    if mode == "black":
        rgba = key_black(img)
    else:
        rgba = key_chroma(img, mode)
    rgba = trim_and_resize(rgba, max_w=max_w, max_h=max_h)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    rgba.save(dst, "PNG", optimize=True)
    return rgba.size


if __name__ == "__main__":
    src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    max_w = int(sys.argv[4]) if len(sys.argv) > 4 else 1024
    max_h = int(sys.argv[5]) if len(sys.argv) > 5 else 512
    sz = process_one(src, dst, mode, max_w, max_h)
    print(f"Processed {os.path.basename(dst)} ({mode}) -> {sz}")
