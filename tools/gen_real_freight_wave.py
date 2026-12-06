"""Generates 192 raw, gritty, weathered North American freight-train graffiti overlays
inspired by real rail-yard benching culture (zero cliché gamer words, zero clip-art!).

Combined with the 8 new AI realism/pop-culture murals, this adds a 200-piece
'Real-World Freight Wave' on top of the 1,000 existing overlays (1,200 total!)
with elevated spawn weights so cars naturally showcase authentic freight art.
"""
import concurrent.futures
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import graffiti_engine as ge
import gen_end_to_ends as e2e
import gen_wild_typography as wt
import gen_scribbles as gs

OUT_DIR = os.path.join(HERE, "..", "Graffiti", "Images")
META_PATH = os.path.join(HERE, "real_freight_meta.json")
SHEET_PATH = "/home/jamesp/.gemini/antigravity/brain/5ebce31c-b606-4a44-af0d-68a4ead7ddfd/scratch/real_freight_sheet.png"

FONT_OSWALD = "/home/jamesp/railroadermods/riogrande/tools/fonts/Oswald[wght].ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_CHANCERY = "/usr/share/fonts/truetype/uralic/chanui__.ttf"
FONT_FRAKTUR = "/usr/share/fonts/truetype/lyx/eufm10.ttf"

# Authentic non-cliché North American freight writer handles (oddball nouns, phonetic slang, grit!)
REAL_HANDLES = [
    "SNOOK", "GUMBO", "POSSUM", "CLANK", "SARDINE", "MUDGE", "PICKLE", "CATFISH",
    "BOLOGNA", "PLANK", "GRAVY", "WAFFLE", "GROUT", "SPORK", "MARMOT", "MULCH",
    "PIGEON", "CROAK", "TROUT", "SCRUB", "KREBS", "DUSTY", "BURLY", "CRUMB",
    "SKIMP", "DROOP", "GRUMP", "SLOSH", "SNORT", "BRUNT", "SWAMP", "PERCH",
    "PUDGE", "BLIMP", "FLINT", "SHUCK", "DREG", "MUCK", "SILT", "SOGGY",
    "CLUMP", "STUMP", "FRUMP", "CRANK", "GUNK", "SPLAT", "SNOUT", "STOOP",
    "FLUNK", "SKUNK", "PLUNK", "CHUCK", "MOOSE", "GOOSE", "TOAST", "PASTE",
    "ROOST", "SLOPE", "TRIPE", "SNIPE", "BRINE", "GRIME", "SWINE", "KLINE",
    "PRUNE", "SCONE", "TROLL", "KNOLL", "SPOOL", "DROOL", "MULE", "SPUD",
    "THUD", "CRUD", "LUMP", "BUMP", "THUMP", "SLUMP", "CLAMP", "CRAMP",
    "SCAMP", "STAMP", "BLOAT", "STOKE", "BROKE", "SOAK", "CHALK", "CAULK",
    "KLUNK", "PLOP", "SLOP", "CHOP", "FLOP", "SNOOP", "SCOOP", "GRUB",
    "STUB", "CHUB", "SNUB", "SHRUB", "CRIB", "KNOT", "BLOT", "PLOT",
    "TROT", "BRAT", "PEANUT", "NOODLE", "DONUT", "PRETZEL", "MUSTARD", "BISCUIT",
    "CORNDOG", "CHEESE", "BACON", "PANCAKE", "COFFEE", "BEANS", "RACCOON", "BADGER",
    "WEASEL", "GOPHER", "BEAVER", "WALRUS", "PELICAN", "SEAGULL", "ROOSTER", "DONKEY",
    "BISON", "BOBCAT", "FROG", "TOAD", "SLUG", "SNAIL", "ROACH", "BEETLE",
    "CRICKET", "MANTIS", "WORM", "TACO", "SPAM", "CHILI", "STEW", "ONION",
    "TURNIP", "RADISH", "MOSS", "BARK", "LOAM", "SHALE", "SLAG", "SOOT",
]

# Real Rust-Oleum / Krylon flat matte freight paint combos:
# (label, fill_top, fill_bot, outline, shadow, keyline)
MATTE_FREIGHT_PALETTES = [
    ("Flat Chrome/Black",   (218, 224, 230), (168, 174, 182), (16, 16, 18), (34, 36, 40),   (236, 238, 240)),
    ("Bone/Oxide",          (236, 230, 214), (206, 198, 180), (18, 16, 16), (124, 42, 34),  (242, 238, 226)),
    ("Flat Black/Chrome",   (26, 26, 30),    (16, 16, 20),    (220, 224, 230), (74, 78, 86),(235, 238, 242)),
    ("Faded Yellow/Navy",   (232, 198, 72),  (198, 156, 48),  (16, 18, 24), (24, 42, 78),   (242, 234, 192)),
    ("Powder Blue/Rust",    (152, 196, 224), (108, 152, 186), (18, 20, 24), (138, 54, 38),  (234, 242, 246)),
    ("Sage/Charcoal",       (156, 188, 146), (114, 144, 108), (18, 20, 18), (38, 42, 38),   (228, 236, 218)),
    ("Terracotta/Cream",    (204, 96, 68),   (156, 62, 44),   (18, 16, 16), (42, 34, 32),   (238, 228, 204)),
    ("Weathered Teal/Black",(86, 168, 164),  (54, 118, 122),  (16, 18, 20), (26, 30, 34),   (218, 238, 232)),
    ("Sun Coral/Navy",      (226, 128, 108), (186, 86, 72),   (18, 18, 24), (28, 38, 68),   (242, 226, 214)),
    ("Primer Grey/Red",     (176, 180, 184), (134, 138, 144), (18, 18, 20), (158, 34, 34),  (236, 236, 234)),
    ("Mustard/Burgundy",    (214, 168, 58),  (178, 128, 36),  (18, 16, 16), (102, 24, 34),  (240, 226, 180)),
    ("Mint/Plum",           (166, 218, 194), (116, 174, 152), (18, 16, 22), (76, 34, 78),   (232, 244, 236)),
    ("Chalk White/Blue",    (240, 238, 232), (214, 212, 206), (22, 46, 98), (18, 28, 56),   (245, 244, 240)),
    ("Dusty Peach/Olive",   (232, 178, 136), (196, 134, 96),  (20, 20, 18), (64, 72, 44),   (244, 230, 212)),
    ("Brick Red/Silver",    (178, 46, 42),   (126, 28, 28),   (16, 16, 18), (192, 198, 206),(236, 236, 234)),
    ("Slate/Ochre",         (106, 124, 146), (68, 82, 102),   (16, 18, 22), (188, 134, 42), (226, 232, 238)),
]

CROSSING_SLOGANS = [
    ("SORRY I'M LATE BOSS", "TRAIN WAS STUCK"),
    ("IF YOU CAN READ THIS", "YOU'RE LATE FOR WORK"),
    ("STUCK AT THIS CROSSING", "SINCE '98"),
    ("WISH YOU WERE HERE!", "(GREETINGS FROM SIDING 4)"),
    ("STILL WAITING?", "AT LEAST IT'S MOVING"),
    ("WE HAVEN'T MOVED", "IN FOUR HOURS"),
    ("NOWHERE TO BE", "TAKING THE SCENIC ROUTE"),
    ("HELLO FROM CHICAGO", "(3 WEEKS AGO)"),
    ("HAVING A GREAT TIME", "WEATHER IS LOUD"),
    ("HONK IF YOU'RE LATE", "I'M NOT STOPPING"),
    ("LOOK AWAY BEFORE", "IT SPEEDS UP"),
    ("THIS SIDE UP", "(TOO LATE)"),
    ("DO NOT HUMP", "(TOO LATE)"),
    ("EMPTY INSIDE", "JUST LIKE ME"),
    ("FREE RENT • GREAT VIEW", "NO HEAT • NO BATHROOM"),
    ("WILL WORK FOR COFFEE", "STOP AT NEXT YARD"),
    ("MY OTHER CAR", "IS A BOXCAR"),
    ("NO SCHEDULE", "NO PROBLEM"),
    ("PASSING THROUGH", "DON'T BLINK"),
    ("CARGO: 100%", "PURE MYSTERY"),
    ("SEND COFFEE", "TO TRACK 9"),
    ("OUT OF OFFICE", "RIDING WEST"),
    ("NICE TRAFFIC JAM", "YOU GOT THERE"),
    ("WHO NEEDS A TICKET?", "FREIGHT LIFE"),
]

REAL_MONIKERS = [
    ("WESTBOUND RAIN", "KC -> CHI 10/98", "cup"),
    ("STILL ROLLIN'", "BOISE '02", "boxcar"),
    ("NO SLEEP TILL OMAHA", "9/04", "crow"),
    ("LONE PINE", "PORTLAND -> SLC", "pine"),
    ("BENT NAIL", "DETROIT '99", "nail"),
    ("SLEEPY DOG", "DENVER '01", "dog"),
    ("SAD CATFISH", "MEMPHIS '97", "fish"),
    ("TIRED MOON", "RENO '03", "moon"),
    ("OLD COFFEE", "DULUTH '96", "cup"),
    ("RUSTY BUCKET", "PITTSBURGH '00", "boxcar"),
    ("MUDDY BOOTS", "ST LOUIS '05", "hat"),
    ("EMPTY POCKETS", "SPOKANE '98", "crow"),
    ("LONG HAUL", "EL PASO '01", "pine"),
    ("COLD HANDS", "MINNEAPOLIS '99", "cup"),
    ("HALF ASLEEP", "OMAHA -> LA", "moon"),
    ("STRAY HOUND", "TUCSON '04", "dog"),
    ("RIVER BEND", "CINCY '97", "fish"),
    ("YARD GHOST", "BUFFALO '02", "boxcar"),
    ("GREY SKY", "SEATTLE '00", "crow"),
    ("SLOW FREIGHT", "TOPEKA '95", "nail"),
    ("LAST CALL", "NEW ORLEANS '03", "hat"),
    ("MIDWEST DRIFT", "DES MOINES '01", "pine"),
]

RAW_SCRIBBLES = [
    "SNOOK", "GUMBO", "MUDGE", "PLANK", "CLANK", "PICKLE", "SPUD", "GRUB",
    "SPLAT", "GROUT", "CROAK", "TROUT", "PIGEON", "BOLOGNA", "WAFFLE", "DONUT",
    "POSSUM", "RACCOON", "SWAMP", "SLAG", "KREBS", "CRUMB", "GRUMP", "STUMP",
    "SKUNK", "MOOSE", "TOAST", "BRINE", "SPOOL", "CHOP",
    "LAYUP '99", "BENCHED", "HI MOM", "NO BUFF", "TRACK 12", "BOISE '02",
    "OMAHA '04", "NEED COFFEE", "LATE AGAIN", "STILL HERE",
]


def apply_freight_weathering(im: Image.Image, rng, intensity: float = 1.0) -> Image.Image:
    """Adds authentic North American freight-car weathering:
    1) Subtle fine aerosol grain & dusty overspray texture
    2) Vertical rain-streak & grime alpha erosion (years of cross-country travel)
    3) Faint periodic boxcar-rib wear streaks
    """
    arr = np.asarray(im, dtype=np.float32)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]
    if alpha.max() < 10:
        return im

    # 1. Aerosol speckle noise in RGB + slight sun-fading desaturation
    grain = rng.normal(0.0, 7.5 * intensity, (h, w, 1)).astype(np.float32)
    arr[:, :, :3] = np.clip(arr[:, :, :3] + grain, 0, 255)
    # Gentle matte desaturation (12-18%) so colors feel like real outdoor spray paint, not digital neon
    lum = (arr[:, :, 0] * 0.299 + arr[:, :, 1] * 0.587 + arr[:, :, 2] * 0.114)[:, :, None]
    desat = float(rng.uniform(0.08, 0.20)) * intensity
    arr[:, :, :3] = arr[:, :, :3] * (1.0 - desat) + lum * desat

    # 2. Vertical rain-wash streaks & uneven spray coverage in alpha
    col_noise = rng.normal(0.0, 1.0, (1, w)).astype(np.float32)
    # Smooth horizontally slightly for realistic rain streak widths (2-6 px)
    kernel = np.array([0.15, 0.22, 0.26, 0.22, 0.15], dtype=np.float32)
    streaks = np.convolve(col_noise[0], kernel, mode="same")[None, :]
    # Vertical rib scuffs (periodic subtle dips every ~140-220 px)
    rib_period = float(rng.uniform(135.0, 220.0))
    rib_phase = float(rng.uniform(0.0, rib_period))
    xs = np.arange(w, dtype=np.float32)
    rib_mask = (np.abs(((xs + rib_phase) % rib_period) - rib_period * 0.5) < 5.0).astype(np.float32)[None, :]

    # Bottom splash/road-grime erosion (subtle dust near very bottom)
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    wear = 1.0 - np.clip(streaks * 0.14 * intensity, 0.0, 0.28) - rib_mask * (0.14 * intensity) - (ys ** 5) * (0.12 * intensity)
    # Fine spray pinhole texture inside filled areas
    pinholes = rng.uniform(0.92, 1.04, (h, w)).astype(np.float32)
    arr[:, :, 3] = np.clip(alpha * wear * pinholes, 0, 255)

    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def save_quantized(im: Image.Image, path: str, max_w: int, max_h: int, flush_bottom: bool = False):
    arr = np.asarray(im)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 14)
    if len(xs) == 0:
        out = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    else:
        x0 = max(0, int(xs.min()) - 8)
        x1 = min(im.width, int(xs.max()) + 9)
        y0 = max(0, int(ys.min()) - 8)
        y1 = min(im.height, int(ys.max()) + 1 if flush_bottom else int(ys.max()) + 9)
        cropped = im.crop((x0, y0, x1, y1))
        bot_pad = 2 if flush_bottom else 8
        out = Image.new("RGBA", (cropped.width + 16, cropped.height + 8 + bot_pad), (0, 0, 0, 0))
        out.paste(cropped, (8, 8))
        scale = min(1.0, max_w / out.width, max_h / out.height)
        if scale < 1.0:
            out = out.resize((max(16, int(round(out.width * scale))), max(16, int(round(out.height * scale)))), Image.Resampling.LANCZOS)
    q = out.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
    q.save(path, "PNG", optimize=True)
    return out.size


def render_straight_letter(word: str, pal, rng, W=1100, H=430, style_var=0):
    """Authentic North American freight straight-letter: bold, structured, legible,
    flat matte Rust-Oleum fills, chunky 3D shadow, keyline, dusty spray texture & sags!"""
    _, f_top, f_bot, out_c, shad_c, key_c = pal
    font_paths = [FONT_OSWALD, FONT_SANS, FONT_SERIF]
    fp = font_paths[style_var % len(font_paths)]
    if not os.path.exists(fp):
        fp = FONT_SANS

    # Draw individual letters with slight real-hand bounce, lean, overlap & uneven baseline!
    base_size = int(min(300, max(175, (W - 140) / max(3.2, len(word) * 0.56))))
    font = ImageFont.truetype(fp, base_size)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)

    # Measure letters & place tightly overlapping like real straight-letters
    widths = []
    for ch in word:
        bb = md.textbbox((0, 0), ch, font=font)
        widths.append((bb[2] - bb[0], bb[3] - bb[1], bb[0], bb[1]))
    step_scale = 0.88 if style_var % 2 == 0 else 0.94
    total_w = int(sum(w[0] for w in widths) * step_scale)
    x = (W - total_w) // 2
    base_y = int(H * 0.50)

    for ci, ch in enumerate(word):
        cw, ch_h, bx0, by0 = widths[ci]
        glyph = Image.new("L", (cw + 80, ch_h + 80), 0)
        gd = ImageDraw.Draw(glyph)
        gd.text((40 - bx0, 40 - by0), ch, font=font, fill=255)
        # Subtle hand-painted lean & bounce per letter (organic, not sterile computer text!)
        ang = float(rng.uniform(-7.0, 7.0)) + (-5.0 if style_var % 3 == 0 else 4.0 if style_var % 3 == 1 else 0.0)
        glyph = glyph.rotate(ang, resample=Image.Resampling.BICUBIC, expand=True)
        # Slight horizontal stretch for bold freight proportions
        if style_var % 2 == 0:
            glyph = glyph.resize((int(glyph.width * 1.12), glyph.height), Image.Resampling.LANCZOS)
        jitter_y = int(rng.uniform(-16, 16))
        gx = int(x - (glyph.width - cw) * 0.35)
        gy = int(base_y - glyph.height * 0.5 + jitter_y)
        mask.paste(ImageChops.lighter(mask.crop((gx, gy, gx + glyph.width, gy + glyph.height)) if (0 <= gx and 0 <= gy and gx + glyph.width <= W and gy + glyph.height <= H) else glyph, glyph)
                   if (0 <= gx and 0 <= gy and gx + glyph.width <= W and gy + glyph.height <= H) else glyph,
                   (gx, gy), glyph)
        x += int(cw * step_scale)

    # Slightly fatten letter bars so straight letters feel chunky & spray-painted
    fill_m = ge.dilate_mask(mask, 7 if style_var % 2 == 0 else 5)
    # Chunky 3D drop shadow
    dx = int(rng.choice([-24, -18, 18, 24]))
    dy = int(rng.integers(16, 26))
    shad_m = ge.extrude_mask_3d(fill_m, dx, dy, steps=18)
    out_m = ge.dilate_mask(ImageChops.lighter(fill_m, shad_m), 11)
    key_m = ge.dilate_mask(out_m, 7)

    # Matte two-tone or dusty chrome fill
    if style_var % 4 == 0:
        fill_rgb = ge.make_chrome_gradient(W, H, tint=f_top, warm=f_bot, rng=rng)
    else:
        fill_rgb = ge.make_vertical_gradient(W, H, [(0.0, f_top), (0.58, f_top), (1.0, f_bot)])
        # Add subtle dusty spray band across middle
        if style_var % 3 == 1:
            fill_rgb = ge.apply_fill_pattern(fill_rgb, "speckle", rng, accent=key_c)

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if style_var % 3 != 2:
        canvas.alpha_composite(ge.colorize_mask(key_m, key_c))
    canvas.alpha_composite(ge.colorize_mask(out_m, out_c))
    canvas.alpha_composite(ge.colorize_mask(shad_m, shad_c))
    canvas.alpha_composite(ge.colorize_mask(fill_m, fill_rgb))

    # Crisp thin white spray shine bars along top-left edges of letters
    hi_shift = ImageChops.offset(fill_m, -5, -5)
    hi_edge = ImageChops.subtract(fill_m, hi_shift)
    hi_arr = np.asarray(hi_edge, dtype=np.float32) * 0.55
    canvas.alpha_composite(ge.colorize_mask(Image.fromarray(hi_arr.astype(np.uint8), "L"), (248, 248, 244)))

    # Realistic paint drips & overspray
    canvas = ge.add_paint_drips(canvas, f_bot if style_var % 2 == 0 else out_c, rng, count=int(rng.integers(7, 15)), min_len=18, max_len=74, width=5)
    canvas = ge.add_spray_splatter(canvas, key_c, rng, center_mask=np.asarray(out_m), count=80, spread=22)
    return apply_freight_weathering(canvas, rng, intensity=float(rng.uniform(0.75, 1.25)))


def render_multiwriter_e2e(w_main, w_old, w_tag, pal1, pal2, idx, rng):
    """Authentic multi-writer North American boxcar End-to-End:
    Older weathered chrome/hollow throwie underneath + bold raw straight-letter +
    overlapping second writer piece + dusty yard drips & vertical rain wear!"""
    W, H = 1600, 440
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Optional subtle dusty spray-mist ground band (NO clip-art bricks or flames!)
    if idx % 3 == 0:
        band = Image.new("L", (W, H), 0)
        bd = ImageDraw.Draw(band)
        top_y = int(H * rng.uniform(0.22, 0.36))
        pts = [(0, H), (0, top_y)]
        for bx in range(60, W, 90):
            pts.append((bx, top_y + int(rng.integers(-35, 45))))
        pts.extend([(W, top_y), (W, H)])
        bd.polygon(pts, fill=195)
        band = band.filter(ImageFilter.GaussianBlur(14))
        mist_col = pal2[4] if idx % 2 == 0 else (28, 30, 34)
        canvas.alpha_composite(ge.colorize_mask(band, mist_col))

    # Layer 1: Older weathered throw-up or dusty hollow on left/right (faded 60-78% opacity!)
    if idx % 2 == 0:
        old_p = ge.render_throwup(w_old, fill_mode="chrome", outline_color=(16, 16, 18), shadow_color=pal2[4], drips=True, seed=70000 + idx)
    else:
        old_p = ge.render_throwup(w_old, fill_mode="hollow", outline_color=(232, 232, 226), shadow_color=(16, 16, 18), drips=True, seed=70500 + idx)
    old_p = apply_freight_weathering(old_p, rng, intensity=1.45)
    # Fade older piece slightly like it's been rolling for 6 years
    oa = np.asarray(old_p).copy()
    oa[:, :, 3] = (oa[:, :, 3].astype(np.float32) * float(rng.uniform(0.62, 0.80))).astype(np.uint8)
    old_p = Image.fromarray(oa, "RGBA")

    # Layer 2: Bold primary raw straight-letter OR chunky matte freight burner
    if idx % 3 == 1:
        main_p = ge.render_roller(w_main, fill_color=pal1[1], outline_color=pal1[3], shadow_color=pal1[4], stretched=False, seed=71000 + idx)
        main_p = apply_freight_weathering(main_p, rng, intensity=1.0)
    else:
        main_p = render_straight_letter(w_main, pal1, rng, W=1050, H=410, style_var=idx)

    # Layer 3: Third overlapping writer throwie or raw scrawled crew tag!
    tag_p = gs.render_crew_tag([w_tag, f"'{rng.integers(94, 99)}" if idx % 2 == 0 else f"0{rng.integers(1, 9)}"],
                               pal1[5], (16, 16, 18), rng, idx, use_font=0)

    # Arrange organically across the full car length, flush to bottom sill!
    if idx % 2 == 0:
        e2e.paste_fit(canvas, old_p,  0.22, H - 4, 720, 355, rotate_deg=float(rng.uniform(-3, 3)))
        e2e.paste_fit(canvas, main_p, 0.64, H - 4, 1020, 395, rotate_deg=float(rng.uniform(-2, 2)))
        e2e.paste_fit(canvas, tag_p,  0.91, H - 30, 260, 195, rotate_deg=float(rng.uniform(-8, 8)))
    else:
        e2e.paste_fit(canvas, old_p,  0.79, H - 4, 680, 350, rotate_deg=float(rng.uniform(-3, 3)))
        e2e.paste_fit(canvas, main_p, 0.35, H - 4, 1040, 395, rotate_deg=float(rng.uniform(-2, 2)))
        e2e.paste_fit(canvas, tag_p,  0.09, H - 35, 250, 190, rotate_deg=float(rng.uniform(-8, 8)))

    return apply_freight_weathering(canvas, rng, intensity=0.65)


def render_crossing_slogan(line1: str, line2: str, idx: int, rng):
    """Renders funny/deadpan real railroad-crossing jokes in raw boxcar stencil,
    sloppy spray-can block letters, or weathered industrial paint-stick!"""
    W, H = 1280, 380
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    style = idx % 3
    pal_choices = [
        ((244, 242, 234), (16, 16, 18)),   # White on black shadow
        ((244, 206, 52),  (16, 16, 18)),   # Crossing yellow on black
        ((232, 62, 46),   (244, 242, 234)),# Rust red with white halo
        ((198, 224, 242), (16, 20, 28)),   # Pale freight blue
        ((20, 20, 22),    (238, 234, 222)),# Black on bone white
    ]
    fg, bg = pal_choices[idx % len(pal_choices)]

    if style == 0:
        # Gritty spray-painted freight-car block slogan with heavy drips & raw uneven outline
        fp = FONT_OSWALD if os.path.exists(FONT_OSWALD) else FONT_SANS
        f1 = ImageFont.truetype(fp, 118 if len(line1) <= 18 else 96)
        f2 = ImageFont.truetype(fp, 92 if len(line2) <= 20 else 76)
        b1 = dr.textbbox((0, 0), line1, font=f1)
        b2 = dr.textbbox((0, 0), line2, font=f2)
        x1 = (W - (b1[2] - b1[0])) // 2
        x2 = (W - (b2[2] - b2[0])) // 2
        y1 = 55
        y2 = y1 + (b1[3] - b1[1]) + 28
        for dx, dy in [(6, 6), (-2, -2)]:
            dr.text((x1 + dx, y1 + dy), line1, font=f1, fill=(*bg, 235), stroke_width=8, stroke_fill=(*bg, 240))
            dr.text((x2 + dx, y2 + dy), line2, font=f2, fill=(*bg, 235), stroke_width=7, stroke_fill=(*bg, 240))
        dr.text((x1, y1), line1, font=f1, fill=(*fg, 255), stroke_width=3, stroke_fill=(*bg, 255))
        dr.text((x2, y2), line2, font=f2, fill=(*fg, 255), stroke_width=3, stroke_fill=(*bg, 255))
        im = ge.add_paint_drips(im, fg, rng, count=8, min_len=16, max_len=64, width=4)
    elif style == 1:
        # Faux-official weathered railroad placard / crossing warning box!
        dr.rounded_rectangle([54, 40, W - 54, H - 40], radius=16, fill=(*bg, 228), outline=(*fg, 245), width=12)
        dr.rounded_rectangle([72, 58, W - 72, H - 58], radius=10, outline=(*fg, 210), width=4)
        fp = FONT_SANS
        f1 = ImageFont.truetype(fp, 86 if len(line1) <= 18 else 68)
        f2 = ImageFont.truetype(fp, 66 if len(line2) <= 22 else 54)
        b1 = dr.textbbox((0, 0), line1, font=f1)
        b2 = dr.textbbox((0, 0), line2, font=f2)
        dr.text(((W - (b1[2] - b1[0])) // 2, 92), line1, font=f1, fill=(*fg, 255))
        dr.text(((W - (b2[2] - b2[0])) // 2, 206), line2, font=f2, fill=(*fg, 235))
    else:
        # Loose raw hand-scrawled aerosol / chalk message across the side of the boxcar
        fp = FONT_CHANCERY if os.path.exists(FONT_CHANCERY) else FONT_SANS
        f1 = ImageFont.truetype(fp, 96 if len(line1) <= 18 else 78)
        f2 = ImageFont.truetype(fp, 78 if len(line2) <= 22 else 62)
        b1 = dr.textbbox((0, 0), line1, font=f1)
        b2 = dr.textbbox((0, 0), line2, font=f2)
        x1 = (W - (b1[2] - b1[0])) // 2
        x2 = (W - (b2[2] - b2[0])) // 2
        dr.text((x1 + 5, 70 + 5), line1, font=f1, fill=(*bg, 210), stroke_width=6, stroke_fill=(*bg, 220))
        dr.text((x2 + 5, 195 + 5), line2, font=f2, fill=(*bg, 210), stroke_width=5, stroke_fill=(*bg, 220))
        dr.text((x1, 70), line1, font=f1, fill=(*fg, 250))
        dr.text((x2, 195), line2, font=f2, fill=(*fg, 240))
        gs.rough_line(dr, [(x2 - 20, 292), (x2 + (b2[2] - b2[0]) + 25, 286)], fg, 6, rng, 2.5, chalk=True)

    im = im.rotate(float(rng.uniform(-2.5, 2.5)), resample=Image.Resampling.BICUBIC, expand=False)
    arr = np.asarray(im)
    im = ge.add_spray_splatter(im, fg, rng, center_mask=arr[:, :, 3], count=55, spread=18)
    return apply_freight_weathering(im, rng, intensity=1.1)


def render_authentic_moniker(title: str, route: str, icon: str, idx: int, rng):
    """Minimalist continuous-line Markal grease-pencil moniker (raw, thin, authentic!)."""
    W, H = 720, 380
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cols = [(238, 236, 226), (242, 218, 108), (156, 208, 238), (236, 152, 92), (232, 168, 178)]
    col = cols[idx % len(cols)]
    cx, cy = 148, 185

    if icon == "cup":
        gs.rough_line(dr, [(cx - 42, cy - 38), (cx - 38, cy + 48), (cx + 34, cy + 48), (cx + 38, cy - 38), (cx - 42, cy - 38)], col, 6, rng, 2.2, chalk=True)
        gs.rough_line(dr, [(cx + 36, cy - 22), (cx + 62, cy - 12), (cx + 58, cy + 24), (cx + 34, cy + 28)], col, 6, rng, 1.8, chalk=True)
        for sx in (-16, 4, 22):
            gs.rough_line(dr, [(cx + sx, cy - 52), (cx + sx - 8, cy - 78), (cx + sx + 8, cy - 104)], col, 4, rng, 1.8, chalk=True)
    elif icon == "boxcar":
        gs.rough_line(dr, [(cx - 92, cy + 32), (cx + 92, cy + 32), (cx + 92, cy - 42), (cx - 92, cy - 42), (cx - 92, cy + 32)], col, 6, rng, 2.2, chalk=True)
        gs.rough_line(dr, [(cx - 24, cy - 42), (cx - 24, cy + 32), (cx + 24, cy + 32), (cx + 24, cy - 42)], col, 5, rng, 1.8, chalk=True)
        for wx in (cx - 64, cx - 44, cx + 44, cx + 64):
            dr.ellipse([wx - 11, cy + 32, wx + 11, cy + 54], outline=(*col, 220), width=5)
        gs.rough_line(dr, [(cx - 108, cy + 56), (cx + 108, cy + 56)], col, 5, rng, 2.0, chalk=True)
    elif icon == "crow":
        gs.rough_line(dr, [(cx - 72, cy + 26), (cx - 28, cy - 18), (cx + 18, cy - 32), (cx + 56, cy - 58), (cx + 84, cy - 46), (cx + 52, cy - 32), (cx + 34, cy + 12), (cx - 12, cy + 30), (cx - 72, cy + 26)], col, 6, rng, 2.0, chalk=True)
        gs.rough_line(dr, [(cx - 4, cy + 28), (cx - 12, cy + 66)], col, 5, rng, 1.5, chalk=True)
        gs.rough_line(dr, [(cx + 16, cy + 24), (cx + 14, cy + 64)], col, 5, rng, 1.5, chalk=True)
        dr.ellipse([cx + 42, cy - 52, cx + 52, cy - 42], fill=(*col, 235))
    elif icon == "pine":
        gs.rough_line(dr, [(cx, cy - 88), (cx - 52, cy - 18), (cx - 20, cy - 18), (cx - 68, cy + 44), (cx + 68, cy + 44), (cx + 20, cy - 18), (cx + 52, cy - 18), (cx, cy - 88)], col, 6, rng, 2.2, chalk=True)
        gs.rough_line(dr, [(cx, cy + 44), (cx, cy + 76)], col, 7, rng, 1.5, chalk=True)
    elif icon == "fish":
        gs.rough_line(dr, [(cx - 76, cy), (cx - 28, cy - 42), (cx + 36, cy - 28), (cx + 82, cy + 4), (cx + 36, cy + 32), (cx - 28, cy + 40), (cx - 76, cy)], col, 6, rng, 2.2, chalk=True)
        gs.rough_line(dr, [(cx + 76, cy), (cx + 104, cy - 32), (cx + 100, cy + 34), (cx + 76, cy)], col, 5, rng, 2.0, chalk=True)
        dr.ellipse([cx - 50, cy - 14, cx - 38, cy - 2], outline=(*col, 230), width=4)
        gs.rough_line(dr, [(cx - 66, cy + 16), (cx - 48, cy + 12)], col, 4, rng, 1.2, chalk=True)
    elif icon == "dog":
        gs.rough_line(dr, [(cx - 54, cy - 22), (cx - 68, cy + 28), (cx - 44, cy + 22), (cx - 38, cy - 28), (cx + 28, cy - 34), (cx + 62, cy - 4), (cx + 54, cy + 34), (cx - 28, cy + 36)], col, 6, rng, 2.0, chalk=True)
        dr.ellipse([cx + 42, cy - 8, cx + 56, cy + 4], fill=(*col, 235))
        dr.ellipse([cx - 10, cy - 14, cx + 2, cy - 2], fill=(*col, 235))
    elif icon == "moon":
        dr.arc([cx - 62, cy - 68, cx + 62, cy + 68], 40, 320, fill=(*col, 230), width=7)
        gs.rough_line(dr, [(cx + 38, cy - 44), (cx + 6, cy - 14), (cx + 28, cy + 8), (cx + 8, cy + 22), (cx + 38, cy + 44)], col, 6, rng, 1.8, chalk=True)
        dr.ellipse([cx - 18, cy - 18, cx - 6, cy - 6], fill=(*col, 235))
    elif icon == "nail":
        gs.rough_line(dr, [(cx - 72, cy - 42), (cx - 46, cy - 68)], col, 9, rng, 1.8, chalk=True)
        gs.rough_line(dr, [(cx - 58, cy - 54), (cx + 2, cy + 4), (cx + 12, cy + 46), (cx + 72, cy + 56)], col, 7, rng, 2.2, chalk=True)
    else:  # hat
        gs.rough_line(dr, [(cx - 86, cy + 16), (cx + 86, cy + 12)], col, 7, rng, 2.2, chalk=True)
        gs.rough_line(dr, [(cx - 48, cy + 14), (cx - 36, cy - 52), (cx, cy - 32), (cx + 36, cy - 52), (cx + 48, cy + 12)], col, 6, rng, 2.2, chalk=True)

    f1 = ImageFont.truetype(FONT_CHANCERY if os.path.exists(FONT_CHANCERY) else FONT_SANS, 48)
    f2 = ImageFont.truetype(FONT_CHANCERY if os.path.exists(FONT_CHANCERY) else FONT_SANS, 38)
    dr.text((262, 118), title, font=f1, fill=(*col, 235))
    dr.text((266, 186), route, font=f2, fill=(*col, 205))
    gs.rough_line(dr, [(262, 240), (640, 234)], col, 5, rng, 2.2, chalk=True)
    im = im.rotate(float(rng.uniform(-5, 5)), resample=Image.Resampling.BICUBIC, expand=False)
    return apply_freight_weathering(im, rng, intensity=1.15)


def run_job(job):
    kind, fid, name, cat, role, weight, params = job
    seed = params["seed"]
    rng = np.random.default_rng(seed)
    path = os.path.join(OUT_DIR, fid + ".png")

    if kind == "e2e_multi":
        pal1 = MATTE_FREIGHT_PALETTES[params["p1"]]
        pal2 = MATTE_FREIGHT_PALETTES[params["p2"]]
        im = render_multiwriter_e2e(params["w1"], params["w2"], params["wt"], pal1, pal2, params["idx"], rng)
        w, h = save_quantized(im, path, 1600, 440, flush_bottom=True)
    elif kind == "straight":
        pal = MATTE_FREIGHT_PALETTES[params["pal"]]
        im = render_straight_letter(params["word"], pal, rng, W=1180, H=430, style_var=params["idx"])
        w, h = save_quantized(im, path, 1180, 430, flush_bottom=False)
    elif kind == "throwie":
        pal = MATTE_FREIGHT_PALETTES[params["pal"]]
        mode = params["mode"]
        im = ge.render_throwup(
            params["word"], fill_mode=mode,
            fill_stops=[(0.0, pal[1]), (1.0, pal[2])] if mode == "gradient" else None,
            outline_color=pal[5] if mode == "hollow" else pal[3],
            shadow_color=pal[4], aura_color=None, pattern="speckle" if mode != "hollow" else None,
            drips=True, seed=seed
        )
        im = apply_freight_weathering(im, rng, intensity=float(rng.uniform(0.9, 1.4)))
        w, h = save_quantized(im, path, 1024, 440, flush_bottom=False)
    elif kind == "slogan":
        im = render_crossing_slogan(params["l1"], params["l2"], params["idx"], rng)
        w, h = save_quantized(im, path, 1240, 380, flush_bottom=False)
    elif kind == "moniker":
        im = render_authentic_moniker(params["t"], params["r"], params["icon"], params["idx"], rng)
        w, h = save_quantized(im, path, 720, 380, flush_bottom=False)
    elif kind == "scribble":
        raw_cols = [
            ((242, 240, 232), (18, 18, 20)),
            ((22, 22, 24),    (234, 232, 224)),
            ((214, 220, 228), (18, 18, 20)),
            ((196, 48, 42),   (16, 14, 14)),
            ((232, 194, 58),  (18, 16, 14)),
            ((138, 188, 222), (16, 18, 24)),
        ]
        fg, out_c = raw_cols[params["idx"] % len(raw_cols)]
        lines = params["text"].split(" ") if len(params["text"]) > 7 and " " in params["text"] else [params["text"]]
        im = gs.render_crew_tag(lines, fg, out_c, rng, params["idx"], use_font=(0 if params["idx"] % 2 == 0 else 2))
        im = apply_freight_weathering(im, rng, intensity=0.95)
        w, h = save_quantized(im, path, 380, 240, flush_bottom=False)
    else:
        raise ValueError(kind)

    return {
        "id": fid,
        "name": name,
        "category": cat,
        "role": role,
        "weight": weight,
        "aspect": round(w / max(h, 1), 3),
    }


def build_jobs():
    jobs = []
    n_h = len(REAL_HANDLES)
    n_p = len(MATTE_FREIGHT_PALETTES)

    # 1. 52 Raw Multi-Writer Boxcar End-to-Ends (High Weight = 36!)
    for i in range(52):
        w1 = REAL_HANDLES[i % n_h]
        w2 = REAL_HANDLES[(i * 3 + 17) % n_h]
        wt_tag = REAL_HANDLES[(i * 5 + 41) % n_h][:4]
        p1 = i % n_p
        p2 = (i + 5) % n_p
        fid = f"rf_e2e_{i+1:03d}"
        jobs.append(("e2e_multi", fid, f"{w1} • {w2} Yard Multi-Layer ({MATTE_FREIGHT_PALETTES[p1][0]})",
                     "End-to-Ends", "end2end", 36,
                     {"w1": w1, "w2": w2, "wt": wt_tag, "p1": p1, "p2": p2, "idx": i, "seed": 200000 + i}))

    # 2. 24 Raw Heavy Freight Straight-Letters (High Weight = 32!)
    for i in range(24):
        w = REAL_HANDLES[(52 + i) % n_h]
        p = (i * 3 + 1) % n_p
        fid = f"rf_str_{i+1:03d}"
        jobs.append(("straight", fid, f"{w} Straight-Letter ({MATTE_FREIGHT_PALETTES[p][0]})",
                     "Rollers" if i % 3 == 0 else "Wildstyle", "primary", 32,
                     {"word": w, "pal": p, "idx": i, "seed": 210000 + i}))

    # 3. 30 Gritty Yard Chrome / Matte / Dusty Hollow Backjump Throw-Ups (High Weight = 32!)
    for i in range(30):
        w = REAL_HANDLES[(76 + i) % n_h]
        p = (i * 2) % n_p
        if i < 14:
            mode, tag = "chrome", "Raw Chrome Backjump"
        elif i < 22:
            mode, tag = "gradient", f"{MATTE_FREIGHT_PALETTES[p][0]} Matte Throwie"
        else:
            mode, tag = "hollow", "Dusty Hollow Backjump"
        fid = f"rf_th_{i+1:03d}"
        jobs.append(("throwie", fid, f"{w} ({tag})", "Throw-Ups", "both" if mode == "hollow" else "primary", 32,
                     {"word": w, "pal": p, "mode": mode, "seed": 220000 + i}))

    # 4. 24 Crossing Jokes & Deadpan Boxcar Slogans (High Weight = 34!)
    for i, (l1, l2) in enumerate(CROSSING_SLOGANS):
        fid = f"rf_sl_{i+1:03d}"
        jobs.append(("slogan", fid, f"{l1} — {l2}", "Tags & Slogans", "both", 34,
                     {"l1": l1, "l2": l2, "idx": i, "seed": 230000 + i}))

    # 5. 22 Authentic Markal Grease-Pencil Monikers (High Weight = 34!)
    for i, (t, r, icon) in enumerate(REAL_MONIKERS):
        fid = f"rf_mk_{i+1:03d}"
        jobs.append(("moniker", fid, f"{t} ({r} Streak)", "Monikers", "accent", 34,
                     {"t": t, "r": r, "icon": icon, "idx": i, "seed": 240000 + i}))

    # 6. 40 Raw Gritty Yard Scribbles & Backjump Corner Tags (High Weight = 28!)
    for i, text in enumerate(RAW_SCRIBBLES):
        fid = f"rf_sc_{i+1:03d}"
        jobs.append(("scribble", fid, f"{text} (Raw Yard Tag)", "Scribbles", "scribble", 28,
                     {"text": text, "idx": i, "seed": 250000 + i}))

    assert len(jobs) == 192, f"Expected 192 jobs, got {len(jobs)}"
    return jobs


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    jobs = build_jobs()
    workers = min(8, os.cpu_count() or 4)
    print(f"Rendering {len(jobs)} Real-World Freight Wave overlays across {workers} workers...")
    meta = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for done_i, res in enumerate(ex.map(run_job, jobs, chunksize=4), 1):
            meta.append(res)
            if done_i % 50 == 0 or done_i == len(jobs):
                print(f"  Progress: {done_i}/{len(jobs)}")

    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    # Visual contact sheet of diverse real-freight samples!
    samples = [
        "rf_e2e_001", "rf_e2e_002", "rf_e2e_003", "rf_e2e_004",
        "rf_str_001", "rf_str_002", "rf_th_001",  "rf_th_023",
        "rf_sl_001",  "rf_sl_002",  "rf_sl_003",  "rf_sl_014",
        "rf_mk_001",  "rf_mk_002",  "rf_sc_001",  "rf_sc_031",
    ]
    cols, rows = 4, 4
    cw, ch = 360, 145
    sheet = Image.new("RGB", (cols * cw, rows * ch), (48, 38, 34))  # Classic boxcar-red background!
    for i, fid in enumerate(samples):
        r, c = divmod(i, cols)
        tile = Image.open(os.path.join(OUT_DIR, fid + ".png")).convert("RGBA")
        tile.thumbnail((cw - 16, ch - 16), Image.Resampling.LANCZOS)
        sheet.paste(tile, (c * cw + (cw - tile.width) // 2, r * ch + (ch - tile.height) // 2), tile)
    os.makedirs(os.path.dirname(SHEET_PATH), exist_ok=True)
    sheet.save(SHEET_PATH)

    total_mb = sum(os.path.getsize(os.path.join(OUT_DIR, m["id"] + ".png")) for m in meta) / (1024 * 1024)
    print(f"Done! {len(meta)} real-freight overlays generated ({total_mb:.1f} MB). Sheet: {SHEET_PATH}")


if __name__ == "__main__":
    main()
