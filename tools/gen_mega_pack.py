"""Generates 591 unique high-craft freight graffiti overlays across all 9 main categories
to bring Graffiti v0.2.0 to EXACTLY 1,000 total overlays (155 v0.1.1 + 4 AI murals +
250 Yard Scribbles + 591 Mega Pack = 1,000!).

Uses ProcessPoolExecutor across CPU cores and PNG8+Alpha FASTOCTREE quantization so all
1,000 overlays stay crisp, fast to load, and compact on disk.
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
META_PATH = os.path.join(HERE, "mega_meta.json")
SHEET_PATH = "/home/jamesp/.gemini/antigravity/brain/5ebce31c-b606-4a44-af0d-68a4ead7ddfd/scratch/mega_sheet.png"

FONT_FRAKTUR = "/usr/share/fonts/truetype/lyx/eufm10.ttf"
FONT_CHANCERY = "/usr/share/fonts/truetype/uralic/chanui__.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_OSWALD = "/home/jamesp/railroadermods/riogrande/tools/fonts/Oswald[wght].ttf"

# 24 curated high-contrast freight graffiti palettes:
# (label, fill_stops, shadow, outline, aura, accent)
PALETTES = [
    ("Inferno",      [(0.0, (255, 242, 70)), (0.5, (255, 118, 22)), (1.0, (198, 22, 24))], (42, 12, 16), (12, 12, 16), (255, 198, 42), (255, 242, 110)),
    ("Arctic",       [(0.0, (242, 252, 255)), (0.45, (72, 218, 255)), (1.0, (24, 68, 192))], (14, 24, 72), (10, 14, 24), (110, 245, 255), (235, 252, 255)),
    ("Venom",        [(0.0, (215, 255, 65)), (0.5, (68, 218, 52)), (1.0, (18, 108, 46))], (22, 14, 58), (10, 14, 14), (165, 255, 58), (242, 255, 118)),
    ("Neon Pink",    [(0.0, (255, 185, 242)), (0.5, (248, 48, 162)), (1.0, (118, 18, 142))], (28, 12, 62), (12, 10, 18), (62, 242, 255), (255, 224, 72)),
    ("Sunset",       [(0.0, (255, 218, 82)), (0.48, (252, 92, 122)), (1.0, (92, 28, 152))], (24, 14, 52), (12, 12, 18), (255, 155, 52), (255, 232, 125)),
    ("Electric",     [(0.0, (145, 248, 255)), (0.45, (42, 132, 255)), (1.0, (82, 24, 198))], (18, 12, 58), (10, 12, 20), (255, 224, 48), (185, 248, 255)),
    ("Crimson Gold", [(0.0, (255, 224, 72)), (0.35, (232, 38, 42)), (1.0, (112, 14, 24))], (24, 14, 18), (12, 12, 14), (255, 202, 48), (255, 238, 118)),
    ("Cosmic",       [(0.0, (228, 165, 255)), (0.5, (128, 46, 228)), (1.0, (32, 24, 118))], (14, 12, 38), (10, 10, 16), (255, 82, 188), (132, 242, 255)),
    ("Copper Teal",  [(0.0, (252, 188, 102)), (0.5, (212, 96, 44)), (1.0, (118, 42, 24))], (18, 68, 76), (12, 16, 18), (48, 212, 198), (255, 218, 142)),
    ("Hazard",       [(0.0, (255, 245, 92)), (0.55, (248, 198, 22)), (1.0, (218, 118, 14))], (28, 24, 18), (12, 12, 14), (242, 52, 42), (255, 250, 165)),
    ("Mint Violet",  [(0.0, (185, 255, 224)), (0.5, (46, 218, 178)), (1.0, (22, 118, 132))], (68, 22, 118), (12, 14, 18), (195, 98, 255), (235, 255, 242)),
    ("Steel Red",    [(0.0, (248, 250, 255)), (0.48, (175, 186, 202)), (1.0, (82, 92, 108))], (172, 22, 28), (12, 14, 18), (242, 52, 52), (255, 255, 255)),
    ("Cyber Lime",   [(0.0, (242, 255, 135)), (0.5, (142, 242, 38)), (1.0, (28, 138, 92))], (14, 24, 48), (10, 14, 16), (48, 232, 255), (255, 255, 155)),
    ("Coral Wave",   [(0.0, (255, 212, 168)), (0.5, (252, 96, 78)), (1.0, (182, 32, 62))], (18, 42, 82), (12, 12, 16), (62, 202, 248), (255, 228, 188)),
    ("Royal Gold",   [(0.0, (255, 248, 165)), (0.45, (245, 192, 42)), (1.0, (158, 98, 18))], (98, 16, 48), (14, 12, 14), (218, 42, 82), (255, 252, 205)),
    ("Cobalt Ice",   [(0.0, (238, 248, 255)), (0.45, (52, 148, 248)), (1.0, (18, 42, 148))], (92, 22, 128), (10, 12, 18), (242, 92, 182), (225, 248, 255)),
    ("Lava",         [(0.0, (255, 168, 48)), (0.45, (228, 42, 24)), (1.0, (78, 14, 18))], (18, 14, 16), (10, 10, 12), (255, 125, 28), (255, 224, 92)),
    ("Orchid",       [(0.0, (252, 212, 255)), (0.5, (198, 72, 232)), (1.0, (88, 22, 148))], (22, 18, 52), (12, 10, 18), (255, 212, 62), (255, 235, 255)),
    ("Emerald",      [(0.0, (165, 255, 198)), (0.5, (28, 192, 118)), (1.0, (12, 82, 68))], (18, 28, 42), (10, 14, 14), (255, 208, 48), (212, 255, 228)),
    ("Desert",       [(0.0, (255, 232, 155)), (0.5, (238, 142, 58)), (1.0, (148, 52, 32))], (48, 22, 42), (14, 12, 14), (62, 198, 212), (255, 242, 188)),
    ("Bone Blood",   [(0.0, (248, 244, 232)), (0.6, (212, 202, 184)), (1.0, (145, 132, 118))], (168, 18, 24), (12, 12, 14), (218, 28, 36), (255, 250, 240)),
    ("Neon Cyan",    [(0.0, (222, 255, 255)), (0.48, (32, 232, 242)), (1.0, (18, 112, 168))], (168, 22, 112), (10, 14, 18), (255, 68, 178), (242, 255, 255)),
    ("Tangerine",    [(0.0, (255, 242, 125)), (0.5, (255, 132, 28)), (1.0, (212, 52, 18))], (22, 42, 98), (12, 12, 16), (62, 168, 255), (255, 248, 175)),
    ("Graphite",     [(0.0, (232, 238, 245)), (0.5, (128, 138, 152)), (1.0, (48, 54, 64))], (235, 182, 28), (10, 12, 16), (252, 212, 48), (255, 255, 255)),
]

WRITER_WORDS = [
    "KAZE", "VEX", "ROOK", "JOLT", "SNAG", "CRUX", "RIFT", "KILO", "ZION", "MACE",
    "BYTE", "CROW", "DUKE", "ECHO", "FANG", "GLOW", "HEX", "ICON", "JADE", "KNOT",
    "LYNX", "MARS", "NOVA", "ONYX", "PYRO", "QUAD", "RAZE", "SHIV", "TUSK", "URGE",
    "VOLT", "WARP", "XENO", "YETI", "ZERO", "ACID", "BOLT", "CLAW", "DART", "EDGE",
    "FURY", "GRIM", "HALO", "JAZZ", "KING", "LAVA", "MIST", "NEON", "OMEN", "PIKE",
    "RAGE", "SCAR", "TIDE", "VICE", "WOLF", "ZEAL", "AXEL", "BANE", "COIL", "DRAG",
    "FLUX", "GALE", "HYPE", "JINX", "KINK", "LURK", "MOJO", "NERO", "OPUS", "PUNK",
    "RECK", "SLAG", "TORQ", "VAMP", "WASP", "YANK", "ZING", "BLITZ", "CRASH", "DRIFT",
    "EMBER", "FROST", "GRIND", "HAVOC", "JETTY", "KNIFE", "LUNAR", "METRO", "NITRO", "ORBIT",
    "PRISM", "QUAKE", "ROGUE", "SPARK", "TOXIC", "ULTRA", "VIPER", "WRECK", "YIELD", "ZEBRA",
    "BARON", "COBRA", "DEMON", "FLARE", "GHOST", "HYDRA", "IRONX", "JOKER", "KARMA", "LASER",
    "MAGMA", "NOMAD", "OUTLAW", "PULSE", "REBEL", "SHARK", "TIGER", "URBAN", "VENOM", "WATCH",
]

ROLLER_WORDS = [
    "FREIGHT", "HOPPER", "GONDOLA", "TANKER", "SWITCH", "SIDING", "MAINLINE", "BALLAST",
    "IRON", "COAL", "TIMBER", "GRAIN", "SLAG", "COKE", "DIESEL", "STEAM", "CABOOSE",
    "EXPRESS", "LOCAL", "YARD", "DEPOT", "BRIDGE", "TUNNEL", "SUMMIT", "CANYON",
    "RIVER", "VALLEY", "DESERT", "PRAIRIE", "MOUNTAIN", "COAST", "HARBOR", "UNION",
    "PACIFIC", "CENTRAL", "NORTHERN", "SOUTHERN", "WESTERN", "EASTERN", "FRONTIER",
    "OUTLAW", "DRIFTER", "RAMBLER", "BANDIT", "PHANTOM", "REAPER", "VANDAL", "BRUTAL",
    "SAVAGE", "ROGUE", "REBEL", "CHAOS", "THUNDER", "SHADOW", "MIDNIGHT", "HIGHBALL",
    "RAILROAD", "BOXCAR",
]

RAZOR_WORDS = [
    "SLASHER", "BRAWLER", "SHREDDER", "RIPPER", "CRUSHER", "SCARRED", "WICKED", "SAVAGE",
    "HAVOC", "MAYHEM", "ANARCHY", "RECKLESS", "ROTTEN", "BRUTAL", "DREAD", "FURY",
    "WRATH", "TORCH", "BLIGHT", "CURSED", "HEXED", "SPECTER", "PHANTOM", "VENOM",
    "WARLOCK", "BANSHEE", "VULTURE", "JACKAL", "PANTHER", "VIPER", "SCORPION", "DRAGON",
    "INFERNO", "TEMPEST", "ECLIPSE",
]

SLAB_BANNERS = [
    "IRON HORSES", "YARD KINGS", "RUST BELT", "BOXCAR BANDITS", "STEEL DRIFTERS",
    "COAL TRAIN", "FREIGHT GHOSTS", "NIGHT OWLS", "HIGHBALL CREW", "WESTBOUND",
    "RAIL RUNNERS", "BLACK DIAMOND", "SMOKESTACK", "IRON OUTLAWS", "TRACKSIDE",
    "DEADHEADS", "SWITCHYARD", "MAINLINE", "MIDNIGHT RUN", "DARK HORSE",
    "CHROME CREW", "LONE WOLVES", "GHOST LINE", "ROLLING STEEL", "HEAVY METAL",
    "REDLINE CREW", "LAST FREIGHT", "YARD DOGS", "OLD IRON", "FREIGHT KINGS",
]

ICHABOD_WORDS = [
    "TITAN", "KRAKEN", "BEHEMOTH", "LEVIATHAN", "VIKING", "SPARTAN", "RONIN", "SHOGUN",
    "MONOLITH", "OBELISK", "FORTRESS", "CITADEL", "BASTION", "VANGUARD", "SENTINEL", "WARDEN",
    "OVERLORD", "WARLORD", "TYRANT", "EMPEROR", "MONARCH", "SOVEREIGN", "REVENANT", "WRAITH",
    "DRIFTER",
]

MONIKER_SPECS = [
    ("BOZO TEXINO '48", "WESTBOUND", "hat"), ("COLOSSUS OF ROADS '72", "CHICAGO", "hat"),
    ("HERBY '55", "KC YARDS", "hat"), ("SMOKY JOE '49", "DENVER", "hat"),
    ("FREIGHT TRAIN FRED '61", "OMAHA", "loco"), ("COAL CAR CHARLIE '53", "PITTSBURGH", "loco"),
    ("STEAMBOAT BILL '50", "MEMPHIS", "loco"), ("IRON HORSE IKE '64", "ST LOUIS", "loco"),
    ("HIGHBALL HARRY '58", "CHEYENNE", "lantern"), ("RED LANTERN LOU '52", "BUFFALO", "lantern"),
    ("MIDNIGHT MIKE '67", "DETROIT", "lantern"), ("SWITCHMAN SAM '47", "EL PASO", "lantern"),
    ("ALLEY CAT AL '69", "OAKLAND", "cat"), ("BOXCAR BENNY '56", "PORTLAND", "cat"),
    ("TOMCAT TONY '74", "SEATTLE", "cat"), ("STRAY DOG DAN '63", "TUCSON", "cat"),
    ("NIGHT OWL NED '60", "DULUTH", "owl"), ("BARN OWL BOB '66", "SPOKANE", "owl"),
    ("HOOT OWL HANK '59", "BILLINGS", "owl"), ("WISEGUY WALT '71", "MINNEAPOLIS", "owl"),
    ("JAVA JACK '51", "NEW ORLEANS", "mug"), ("TIN CUP TED '57", "ATLANTA", "mug"),
    ("CAMPFIRE CARL '65", "FLAGSTAFF", "mug"), ("HOT COFFEE PETE '54", "KNOXVILLE", "mug"),
    ("BINDLE BOB '46", "SACRAMENTO", "bindle"), ("RAMBLIN RICK '62", "ALBUQUERQUE", "bindle"),
    ("DRIFTING DAVE '70", "SALT LAKE", "bindle"), ("LONESOME LOU '58", "RENO", "bindle"),
    ("HOBO KING HAL '68", "LOS ANGELES", "hobo_safe"), ("SAFE YARD SID '55", "FRESNO", "hobo_safe"),
    ("OPEN DOOR OTIS '61", "DALLAS", "hobo_safe"), ("KIND TOWN KEN '53", "HOUSTON", "hobo_safe"),
    ("RIVER RAT RAY '64", "CINCINNATI", "hobo_water"), ("CREEK SIDE CAL '59", "LOUISVILLE", "hobo_water"),
    ("MISSISSIPPI MAC '52", "VICKSBURG", "hobo_water"), ("RIO GRANDE ROY '73", "PUEBLO", "hobo_water"),
    ("DUSTY DAN '50", "AMARILLO", "hat"), ("RUSTY RAY '75", "CLEVELAND", "lantern"),
    ("COPPERHEAD KID '77", "BUTTE", "bindle"), ("GRAVEYARD GUS '79", "SCRANTON", "owl"),
    ("BLACKTOP BILL '76", "BALTIMORE", "loco"), ("SUNDOWN SLIM '66", "PHOENIX", "hat"),
    ("BOXCAR BETTY '78", "SAN ANTONIO", "cat"), ("SILVER DOLLAR '81", "LAS VEGAS", "mug"),
    ("RAILROAD RON '80", "TOPEKA", "loco"), ("FLATCAR FRANK '82", "WICHITA", "lantern"),
    ("WHISTLE STOP '84", "ASHEVILLE", "hobo_safe"),
]

TAG_SLOGANS = [
    ("ALL CITY FREIGHTS", "White"), ("STAY UP OR SHUT UP", "Crimson"), ("STEEL NEVER RUSTS", "Cyan"),
    ("NO BRAKES NO MERCY", "Orange"), ("KINGS OF THE YARD", "Gold"), ("NIGHT SHIFT CREW", "Lime"),
    ("ROLLING THROUGH", "Yellow"), ("IRON ROAD FOREVER", "White"), ("FROM COAST TO COAST", "Sky"),
    ("PAINT THE WORLD", "Pink"), ("GRAVEYARD SHIFT", "Silver"), ("CATCHING OUT WEST", "Coral"),
    ("FREIGHT YARD PHANTOMS", "Cyan"), ("BOXCAR SYMPHONY", "Yellow"), ("TRACKSIDE LEGENDS", "Gold"),
    ("MIDNIGHT EXPRESS", "White"), ("NO YARD TOO FAR", "Orange"), ("CHROME AND RUST", "Silver"),
    ("BORN ON THE RAILS", "Crimson"), ("OUTLAWS OF STEEL", "Lime"), ("FOREVER ROLLING", "Pink"),
]

STENCIL_KINDS = [
    ("skull_bones", "Skull & Bones Stencil"), ("winged_wheel", "Winged Wheel Stencil"),
    ("toxic", "Biohazard Trefoil Stencil"), ("star_circle", "Circled Star Stencil"),
    ("crown5", "Royal Crown Stencil"), ("lightning", "High Voltage Stencil"),
    ("compass", "Freight Compass Stencil"), ("bat", "Night Bat Stencil"),
]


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


def make_scenic_bg(w, h, theme_idx, pal, rng):
    """Rich scenic wholecar backdrop (skyline, lightning, space, stripes, flames, gears, wave, grid)."""
    stops = pal[1]
    grad = ge.make_vertical_gradient(w, h, stops)
    im = Image.fromarray(grad, "RGB").convert("RGBA")
    dr = ImageDraw.Draw(im)
    t = theme_idx % 10

    if t == 0:  # City skyline silhouette
        x = 0
        while x < w:
            bw = int(rng.integers(55, 130))
            bh = int(rng.integers(int(h * 0.28), int(h * 0.72)))
            dr.rectangle([x, h - bh, x + bw - 4, h], fill=(16, 18, 28, 235), outline=(*pal[4], 160), width=3)
            for wy in range(h - bh + 18, h - 18, 28):
                for wx in range(x + 12, x + bw - 18, 22):
                    if rng.random() < 0.55:
                        dr.rectangle([wx, wy, wx + 10, wy + 14], fill=(255, 232, 115, 220))
            x += bw
    elif t == 1:  # Jagged lightning storm
        for _ in range(7):
            lx = int(rng.integers(80, w - 80))
            pts = [(lx, 0)]
            y = 0
            while y < h:
                y += int(rng.integers(45, 95))
                lx += int(rng.integers(-65, 65))
                pts.append((lx, min(h, y)))
            dr.line(pts, fill=(*pal[4], 200), width=16)
            dr.line(pts, fill=(255, 255, 255, 250), width=6)
    elif t == 2:  # Cosmic planets & stars
        for _ in range(120):
            sx, sy = int(rng.integers(0, w)), int(rng.integers(0, h))
            sr = int(rng.integers(2, 6))
            dr.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 255, 220))
        for _ in range(3):
            px, py = int(rng.integers(150, w - 150)), int(rng.integers(80, h - 100))
            pr = int(rng.integers(50, 105))
            dr.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(*pal[5], 225), outline=(14, 14, 20, 240), width=6)
            dr.arc([px - int(pr * 1.6), py - pr // 3, px + int(pr * 1.6), py + pr // 3], 0, 360, fill=(255, 255, 255, 190), width=7)
    elif t == 3:  # Diagonal hazard / tiger stripes
        for sx in range(-h, w + h, 90):
            pts = [(sx, h), (sx + 42, h), (sx + 42 + int(h * 0.45), 0), (sx + int(h * 0.45), 0)]
            dr.polygon(pts, fill=(18, 18, 22, 170))
    elif t == 4:  # Checkerboard ska
        sq = 64
        for r in range(0, h, sq):
            for c in range(0, w, sq):
                if ((r // sq) + (c // sq)) % 2 == 0:
                    dr.rectangle([c, r, c + sq, r + sq], fill=(16, 16, 20, 130))
    elif t == 5:  # Blazing flame wall
        fl = wt.make_flame_backdrop(w, h, pal[5], pal[4], pal[2], rng, base_h_frac=0.75)
        im.alpha_composite(fl)
    elif t == 6:  # Synthwave retro horizon grid
        hy = int(h * 0.48)
        dr.ellipse([w // 2 - 140, hy - 140, w // 2 + 140, hy + 140], fill=(*pal[5], 235))
        dr.rectangle([0, hy, w, h], fill=(18, 12, 42, 235))
        for k in range(1, 9):
            yy = hy + int((h - hy) * (k / 8.0) ** 1.5)
            dr.line([(0, yy), (w, yy)], fill=(*pal[4], 210), width=4)
        for gx in range(-w, w * 2, 130):
            dr.line([(w // 2, hy), (gx, h)], fill=(*pal[4], 180), width=3)
    elif t == 7:  # Industrial cogs & rivets
        for cx, cy, r in [(220, h // 2, 130), (w - 240, h // 2 + 20, 145), (w // 2, h // 2 - 20, 110)]:
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(24, 24, 28, 210), width=28)
            for a in range(0, 360, 30):
                rad = math.radians(a)
                dr.line([(cx + (r - 12) * math.cos(rad), cy + (r - 12) * math.sin(rad)),
                         (cx + (r + 24) * math.cos(rad), cy + (r + 24) * math.sin(rad))], fill=(24, 24, 28, 220), width=18)
    elif t == 8:  # Bubbly toxic ooze / splash
        for _ in range(55):
            bx, by = int(rng.integers(20, w - 20)), int(rng.integers(20, h - 20))
            br = int(rng.integers(18, 68))
            dr.ellipse([bx - br, by - br, bx + br, by + br], fill=(*pal[4], 165), outline=(14, 14, 18, 210), width=5)
            dr.ellipse([bx - br // 2, by - br // 2, bx - br // 5, by - br // 5], fill=(255, 255, 255, 190))
    else:  # Mountain range silhouette
        pts = [(0, h)]
        for mx in range(0, w + 120, 140):
            pts.append((mx, int(h * rng.uniform(0.22, 0.58))))
        pts.append((w, h))
        dr.polygon(pts, fill=(*pal[2], 225), outline=(14, 14, 20, 230))

    # Organic spray-painted edge mask (flush bottom!)
    m = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(m)
    md.rounded_rectangle([18, 16, w - 18, h], radius=42, fill=255)
    for x in range(30, w - 30, 65):
        r = int(rng.integers(24, 52))
        md.ellipse([x - r, 12 - r // 2, x + r, 24 + r], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(4))
    arr = np.asarray(im).copy()
    arr[:, :, 3] = np.minimum(arr[:, :, 3], np.asarray(m))
    return Image.fromarray(arr, "RGBA")


def build_razor_e2e(word, pal_idx, rng):
    """SLAYER-style razor-chiseled angular metal/gothic end-to-end."""
    W, H = 1600, 440
    # Contrast combos: black-on-white, crimson-on-white, gold-on-black, bone-on-crimson, cyan-on-black
    combos = [
        ((18, 18, 22), (248, 248, 244), (225, 28, 36)),
        ((18, 18, 22), (242, 246, 250), (42, 218, 248)),
        ((245, 202, 42), (18, 18, 22), (218, 28, 36)),
        ((232, 32, 38), (248, 244, 236), (18, 18, 22)),
        ((148, 248, 52), (18, 18, 22), (245, 245, 242)),
        ((244, 242, 235), (18, 18, 22), (232, 42, 42)),
        ((48, 225, 248), (18, 18, 24), (248, 62, 168)),
    ]
    fg, halo, trim = combos[pal_idx % len(combos)]
    font_p = FONT_FRAKTUR if pal_idx % 3 == 0 else (FONT_SERIF if pal_idx % 3 == 1 else FONT_OSWALD)
    if not os.path.exists(font_p):
        font_p = FONT_SANS
    mask = wt.render_font_mask(word, font_p, 260, W, H - 30, stretch_x=1.22, slant=(-0.18 if pal_idx % 2 == 0 else 0.16))
    # Shift flush to bottom
    m_full = Image.new("L", (W, H), 0)
    m_full.paste(mask, (0, 26))
    # Build sharp 3D extrusion + thick contrasting halo + inner cut
    ext = ge.extrude_mask_3d(m_full, 18, 18, steps=16)
    outer_halo = ge.dilate_mask(ImageChops.lighter(m_full, ext), 22)
    outer_trim = ge.dilate_mask(outer_halo, 7)

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(ge.colorize_mask(outer_trim, trim))
    canvas.alpha_composite(ge.colorize_mask(outer_halo, halo))
    canvas.alpha_composite(ge.colorize_mask(ext, trim))
    canvas.alpha_composite(ge.colorize_mask(m_full, fg))
    canvas = ge.add_paint_drips(canvas, trim, rng, count=14, min_len=24, max_len=78, width=5)
    canvas = ge.add_spray_splatter(canvas, halo, rng, center_mask=np.asarray(outer_halo), count=140, spread=28)
    return canvas


def build_ichabod_wholecar(word, pal_idx, rng):
    """ICHABOD-style towering sill-to-eave architectural blockbuster wholecar + skull/crown left medallion."""
    W, H = 1600, 520
    pal = PALETTES[pal_idx % len(PALETTES)]
    bg_combos = [
        ((244, 242, 234), (24, 58, 118), (38, 128, 72)),
        ((248, 224, 62),  (28, 28, 36),  (212, 36, 36)),
        ((222, 234, 245), (92, 24, 128), (42, 168, 212)),
        ((246, 238, 220), (148, 28, 28), (42, 46, 56)),
        ((198, 245, 225), (22, 48, 72),  (168, 42, 98)),
    ]
    fill_c, shad_c, aura_c = bg_combos[pal_idx % len(bg_combos)]
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Tall monolithic letter strip occupying right 78% of car height from sill to eave!
    roller = ge.render_roller(word, fill_color=fill_c, outline_color=(14, 14, 18), shadow_color=shad_c, stretched=True, seed=int(rng.integers(1, 999999)))
    roller = roller.resize((int(W * 0.80), H - 14), Image.Resampling.LANCZOS)
    # Green/rust/spray aura behind wholecar
    aura_m = ge.dilate_mask(roller.split()[3], 24)
    aura = ge.colorize_mask(aura_m, aura_c)
    canvas.alpha_composite(aura, (int(W * 0.19), 6))
    canvas.alpha_composite(roller, (int(W * 0.19), 10))

    # Iconic skull or crowned skull medallion perched on the left sill!
    skull = wt.draw_detailed_skull(340, 380, base_col=fill_c, shade_col=(145, 152, 168), crowned=(pal_idx % 2 == 0), sugar=(pal_idx % 5 == 0), crown_col=pal[5], rng=rng)
    skull.thumbnail((310, 440), Image.Resampling.LANCZOS)
    canvas.alpha_composite(skull, (26, H - skull.height - 6))
    canvas = ge.add_paint_drips(canvas, shad_c, rng, count=16, min_len=35, max_len=110, width=6)
    return canvas


def build_crowned_flame_e2e(w1, w2, pal_idx, rng):
    """KAZE/SORROW-style blazing flames + centerpiece skull + twin Gothic Fraktur scrolls."""
    W, H = 1600, 460
    pal = PALETTES[pal_idx % len(PALETTES)]
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fl = wt.make_flame_backdrop(W, H, pal[5], pal[1][1][1], pal[1][2][1], rng, base_h_frac=0.66)
    canvas.alpha_composite(fl)

    # Left & Right Gothic Fraktur tattoo scrolls
    s1 = wt.draw_tattoo_scroll(w1, 610, 270, (246, 238, 222), (16, 16, 20), pal[4], rng)
    s2 = wt.draw_tattoo_scroll(w2, 610, 270, (246, 238, 222), (16, 16, 20), pal[4], rng)
    canvas.alpha_composite(s1, (22, H - s1.height - 10))
    canvas.alpha_composite(s2, (W - s2.width - 22, H - s2.height - 10))

    # Giant crowned or sugar skull centerpiece!
    skull = wt.draw_detailed_skull(420, 430, base_col=(246, 242, 232), shade_col=(155, 162, 174), crowned=(pal_idx % 2 == 0), sugar=(pal_idx % 2 == 1), crown_col=pal[5], rng=rng)
    skull.thumbnail((400, 430), Image.Resampling.LANCZOS)
    canvas.alpha_composite(skull, ((W - skull.width) // 2, H - skull.height - 4))
    return canvas


def build_slab_banner_e2e(banner, pal_idx, rng):
    """Heavy Slab-Serif / Poster Banner end-to-end with flame tops and 3D block shadows."""
    W, H = 1600, 420
    pal = PALETTES[pal_idx % len(PALETTES)]
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if pal_idx % 2 == 0:
        fl = wt.make_flame_backdrop(W, H, pal[5], pal[4], pal[2], rng, base_h_frac=0.58)
        canvas.alpha_composite(fl)
    else:
        br = e2e.make_brick_backdrop(W, H, (215, 218, 224), (112, 118, 128), (24, 26, 30), rng)
        canvas.alpha_composite(br)

    font_p = FONT_SERIF if pal_idx % 2 == 0 else FONT_OSWALD
    if not os.path.exists(font_p):
        font_p = FONT_SANS
    fsize = 215 if len(banner) <= 10 else 172
    mask = wt.render_font_mask(banner, font_p, fsize, W - 40, H - 55, stretch_x=1.08, slant=0.0)
    m_full = Image.new("L", (W, H), 0)
    m_full.paste(mask, (20, H - mask.height - 12))
    ext = ge.extrude_mask_3d(m_full, 16, 16, steps=14)
    out_m = ge.dilate_mask(ImageChops.lighter(m_full, ext), 14)

    grad = ge.make_vertical_gradient(W, H, pal[1])
    canvas.alpha_composite(ge.colorize_mask(out_m, (248, 248, 244) if pal_idx % 3 == 0 else (14, 14, 18)))
    canvas.alpha_composite(ge.colorize_mask(ext, pal[2]))
    canvas.alpha_composite(ge.colorize_mask(m_full, grad))
    canvas = ge.add_paint_drips(canvas, pal[1][1][1], rng, count=12, min_len=20, max_len=65, width=5)
    return canvas


def build_crew_e2e(w1, w2, pal_idx, idx, rng):
    """Multi-piece full-car ground-reach collaboration: backdrop + left burner + centerpiece + right burner!"""
    W, H = 1600, 420
    pal1 = PALETTES[pal_idx % len(PALETTES)]
    pal2 = PALETTES[(pal_idx + 7) % len(PALETTES)]
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 4 distinct backdrop engines
    bg_type = idx % 4
    if bg_type == 0:
        b_cols = [((210, 214, 222), (118, 124, 134)), ((212, 126, 98), (118, 52, 42)), ((178, 198, 218), (82, 102, 128)), ((222, 202, 152), (128, 106, 68))]
        bl, bd = b_cols[(idx // 4) % len(b_cols)]
        bg = e2e.make_brick_backdrop(W, H, bl, bd, (20, 22, 26), rng)
    elif bg_type == 1:
        bg = e2e.make_cloud_backdrop(W, H, pal1[4], pal2[2], (14, 14, 18), rng, reach_frac=0.82)
    elif bg_type == 2:
        bg = e2e.make_splash_backdrop(W, H, pal1[4], pal2[5], rng)
    else:
        bg = wt.make_flame_backdrop(W, H, pal1[5], pal1[1][1][1], pal2[2], rng, base_h_frac=0.68)
    canvas.alpha_composite(bg)

    # Left piece (Wildstyle, Chrome Throwie, or Bubble Throwie)
    s1 = int(rng.integers(1, 999999))
    if idx % 3 == 0:
        p1 = ge.render_wildstyle(w1, pal1[1], shadow_color=pal1[2], outline_color=pal1[3], aura_color=None, pattern=["cracks", "bubbles", "stripes", "stars"][idx % 4], add_crown=(idx % 2 == 0), seed=s1)
    elif idx % 3 == 1:
        p1 = ge.render_throwup(w1, fill_mode="chrome", shadow_color=pal1[2], outline_color=(14, 14, 18), pattern="speckle", drips=True, seed=s1)
    else:
        p1 = ge.render_throwup(w1, fill_mode="gradient", fill_stops=pal1[1], shadow_color=pal1[2], outline_color=(14, 14, 18), pattern="bubbles", drips=True, seed=s1)

    # Right piece
    s2 = int(rng.integers(1, 999999))
    if idx % 2 == 0:
        p2 = ge.render_wildstyle(w2, pal2[1], shadow_color=pal2[2], outline_color=pal2[3], aura_color=None, pattern=["stripes", "stars", "cracks", "bubbles"][idx % 4], add_crown=(idx % 3 == 0), seed=s2)
    else:
        p2 = ge.render_throwup(w2, fill_mode="gradient", fill_stops=pal2[1], shadow_color=pal2[2], outline_color=(14, 14, 18), pattern="stripes", drips=True, seed=s2)

    # Centerpiece character / emblem!
    emb_kinds = ["skull_bones", "crown5", "eight_ball", "winged_wheel", "devil_horns", "all_seeing_eye", "bat", "spray_can", "alien", "bomb", "spade", "diamond"]
    if idx % 5 == 0:
        mid = wt.draw_detailed_skull(340, 360, base_col=(246, 242, 232), shade_col=(155, 162, 175), crowned=(idx % 10 == 0), sugar=(idx % 10 != 0), crown_col=pal1[5], rng=rng)
    else:
        mid = gs.draw_emblem(emb_kinds[idx % len(emb_kinds)], pal1[5], (14, 14, 18), pal2[4], rng)

    e2e.paste_fit(canvas, p1, 0.23, H - 6, 680, 355, rotate_deg=float(rng.uniform(-3, 3)))
    e2e.paste_fit(canvas, p2, 0.77, H - 6, 680, 355, rotate_deg=float(rng.uniform(-3, 3)))
    e2e.paste_fit(canvas, mid, 0.50, H - 4, 340, 380, rotate_deg=float(rng.uniform(-5, 5)))
    return canvas


def build_buff_patch(idx, rng):
    """Authentic railroad buff-out primer patch with faint painted-over piece + fresh re-tag on top!"""
    W, H = 960, 420
    buff_cols = [
        ("Primer Grey", (128, 134, 142)), ("Oxide Red", (132, 54, 46)), ("Charcoal Black", (34, 36, 40)),
        ("Boxcar Rust", (142, 72, 48)), ("Rail Blue", (52, 82, 118)), ("Mustard Primer", (176, 148, 76)),
        ("Shop Green", (62, 98, 72)), ("Cream Patch", (212, 204, 184)), ("Slate Grey", (88, 94, 102)),
        ("Weathered Tan", (168, 142, 108)),
    ]
    bname, bcol = buff_cols[idx % len(buff_cols)]
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Faint old graffiti peeking out from behind edges
    w_old = WRITER_WORDS[(idx * 7 + 3) % len(WRITER_WORDS)]
    pal = PALETTES[(idx * 3 + 2) % len(PALETTES)]
    old = ge.render_throwup(w_old, fill_mode="gradient", fill_stops=pal[1], shadow_color=pal[2], seed=5000 + idx)
    old.thumbnail((880, 360), Image.Resampling.LANCZOS)
    canvas.alpha_composite(old, ((W - old.width) // 2, (H - old.height) // 2))

    # Irregular roller-painted buff rectangle covering 85% of the old piece!
    bm = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(bm)
    x0, y0, x1, y1 = 95 + int(rng.integers(-20, 20)), 52 + int(rng.integers(-15, 15)), W - 95 + int(rng.integers(-20, 20)), H - 48 + int(rng.integers(-15, 15))
    bd.rectangle([x0, y0, x1, y1], fill=235)
    # Uneven roller strokes on edges
    for rx in range(x0, x1, 45):
        bd.rectangle([rx, y0 - int(rng.integers(0, 22)), rx + 38, y1 + int(rng.integers(0, 22))], fill=int(rng.integers(210, 248)))
    arr_b = np.asarray(bm, dtype=np.float32)
    noise = rng.normal(0, 14, arr_b.shape)
    arr_b = np.clip(np.where(arr_b > 20, arr_b + noise, 0), 0, 255).astype(np.uint8)
    buff_img = ge.colorize_mask(Image.fromarray(arr_b, "L"), bcol)
    canvas.alpha_composite(buff_img)

    # Fresh defiant re-tag sprayed right over the buff patch!
    w_new = WRITER_WORDS[(idx * 11 + 19) % len(WRITER_WORDS)]
    retag_col = (246, 246, 242) if sum(bcol) < 420 else (20, 20, 24)
    retag = gs.render_crew_tag([w_new, "WAS HERE" if idx % 2 == 0 else "STILL UP"], retag_col, (228, 32, 36) if sum(bcol) < 420 else (246, 246, 242), rng, idx, use_font=0)
    retag.thumbnail((640, 280), Image.Resampling.LANCZOS)
    canvas.alpha_composite(retag, ((W - retag.width) // 2, (H - retag.height) // 2))
    return canvas, f"{bname} Buff + {w_new} Re-Tag"


def run_job(job):
    """Worker entry point for multiprocessing."""
    kind, fid, name, cat, role, weight, params = job
    seed = params["seed"]
    rng = np.random.default_rng(seed)
    path = os.path.join(OUT_DIR, fid + ".png")

    if kind == "wildstyle":
        pal = PALETTES[params["pal"]]
        im = ge.render_wildstyle(
            params["word"], pal[1],
            shadow_color=pal[2], outline_color=pal[3],
            aura_color=pal[4] if params["aura"] else None,
            highlight_color=(255, 255, 255),
            pattern=params["pat"], add_crown=params["crown"], seed=seed
        )
        w, h = save_quantized(im, path, 1024, 460, flush_bottom=False)
    elif kind == "throwup":
        pal = PALETTES[params["pal"]]
        im = ge.render_throwup(
            params["word"], fill_mode=params["mode"],
            fill_stops=pal[1] if params["mode"] == "gradient" else None,
            outline_color=pal[5] if params["mode"] == "hollow" else (14, 14, 18),
            shadow_color=pal[2], aura_color=pal[4] if params["aura"] else None,
            pattern=params["pat"], drips=True, seed=seed
        )
        w, h = save_quantized(im, path, 1024, 460, flush_bottom=False)
    elif kind == "roller":
        im = ge.render_roller(
            params["word"], fill_color=params["fill"],
            outline_color=params["out"], shadow_color=params["shad"],
            stretched=params["stretched"], seed=seed
        )
        w, h = save_quantized(im, path, 1280, 440, flush_bottom=False)
    elif kind == "character":
        pal = PALETTES[params["pal"]]
        if params["ckind"] == "skull":
            im = wt.draw_detailed_skull(560, 560, base_col=pal[5] if params["alt"] else (246, 242, 232),
                                        shade_col=(148, 155, 168), crowned=params["crown"], sugar=params["sugar"], crown_col=pal[4], rng=rng)
        else:
            im = gs.draw_emblem(params["ckind"], pal[1][1][1], (14, 14, 18), pal[5], rng)
        # Add vibrant spray aura & drips so character pops boldly on any railcar!
        aura_m = ge.dilate_mask(im.split()[3], 22).filter(ImageFilter.GaussianBlur(8))
        out = Image.new("RGBA", (im.width + 64, im.height + 64), (0, 0, 0, 0))
        out.alpha_composite(ge.colorize_mask(aura_m, pal[4]), (32, 32))
        out.alpha_composite(im, (32, 32))
        out = ge.add_paint_drips(out, pal[1][1][1], rng, count=8, min_len=24, max_len=85, width=6)
        w, h = save_quantized(out, path, 680, 560, flush_bottom=False)
    elif kind == "moniker":
        im = gs.draw_chalk_micro(params["line1"] + "\n" + params["line2"], params["icon"], params["col"], rng)
        w, h = save_quantized(im, path, 720, 440, flush_bottom=False)
    elif kind == "tag":
        if params["collage"]:
            W, H = 980, 440
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for k in range(5):
                ww = WRITER_WORDS[(seed + k * 13) % len(WRITER_WORDS)]
                _, fg, out_c = gs.INK_COLORS[(seed + k * 3) % len(gs.INK_COLORS)]
                sub = gs.render_crew_tag([ww], fg, out_c, rng, k + seed, use_font=(k % 4))
                sub.thumbnail((420, 210), Image.Resampling.LANCZOS)
                px = int(rng.integers(10, max(12, W - sub.width - 10)))
                py = int(rng.integers(10, max(12, H - sub.height - 10)))
                im.alpha_composite(sub, (px, py))
        else:
            words = params["slogan"].split(" ")
            mid = len(words) // 2
            lines = [" ".join(words[:mid]), " ".join(words[mid:])] if len(words) >= 3 else [params["slogan"]]
            im = ge.render_handstyle_lines(
                lines, color=params["fg"], shadow_color=(14, 14, 18),
                accent_color=params["acc"], style="mop" if seed % 2 == 0 else "spray",
                add_underline=True, add_crown=(seed % 3 == 0), add_halo=(seed % 3 == 1),
                add_quotes=(seed % 3 == 2), seed=seed
            )
        w, h = save_quantized(im, path, 920, 400, flush_bottom=False)
    elif kind == "stencil":
        if params["buff"]:
            im, _ = build_buff_patch(params["bidx"], rng)
            w, h = save_quantized(im, path, 940, 420, flush_bottom=False)
        else:
            # High-contrast 1-color spray stencil with overspray mist
            base = gs.draw_emblem(params["skind"], params["fg"], params["fg"], params["fg"], rng)
            arr = np.asarray(base).copy()
            # Punch stencil bridges (horizontal spray cut lines)
            for by in range(arr.shape[0] // 4, arr.shape[0], arr.shape[0] // 4):
                arr[by - 2 : by + 2, :, 3] = 0
            im = Image.fromarray(arr, "RGBA")
            im = ge.add_spray_splatter(im, params["fg"], rng, center_mask=arr[:, :, 3], count=110, spread=28)
            w, h = save_quantized(im, path, 560, 460, flush_bottom=False)
    elif kind == "wholecar":
        if params["ichabod"]:
            im = build_ichabod_wholecar(params["word"], params["pal"], rng)
        else:
            pal = PALETTES[params["pal"]]
            pal2 = PALETTES[(params["pal"] + 9) % len(PALETTES)]
            W, H = 1600, 520
            im = make_scenic_bg(W, H, params["theme"], pal, rng)
            fg = ge.render_wildstyle(params["word"], pal2[1], shadow_color=(14, 14, 18), outline_color=(12, 12, 16), aura_color=pal[5], pattern=["bubbles", "stars", "cracks", "stripes"][params["theme"] % 4], add_crown=(params["theme"] % 2 == 0), seed=seed)
            e2e.paste_fit(im, fg, 0.50, H - 22, 1440, 410, rotate_deg=float(rng.uniform(-2, 2)))
            im = ge.add_paint_drips(im, pal2[1][1][1], rng, count=14, min_len=28, max_len=88, width=5)
        w, h = save_quantized(im, path, 1600, 520, flush_bottom=True)
    elif kind == "e2e":
        sub = params["sub"]
        if sub == "crew":
            im = build_crew_e2e(params["w1"], params["w2"], params["pal"], params["i"], rng)
        elif sub == "razor":
            im = build_razor_e2e(params["word"], params["pal"], rng)
        elif sub == "crown_flame":
            im = build_crowned_flame_e2e(params["w1"], params["w2"], params["pal"], rng)
        else:
            im = build_slab_banner_e2e(params["banner"], params["pal"], rng)
        w, h = save_quantized(im, path, 1600, 440, flush_bottom=True)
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
    # 1. Wildstyle (85)
    pats = ["cracks", "bubbles", "stripes", "stars", "speckle", None]
    for i in range(85):
        word = WRITER_WORDS[i % len(WRITER_WORDS)]
        pal = PALETTES[i % len(PALETTES)]
        fid = f"ws_m{i+1:03d}"
        jobs.append(("wildstyle", fid, f"{word} ({pal[0]} Wildstyle)", "Wildstyle", "primary", 9,
                     {"word": word, "pal": i % len(PALETTES), "pat": pats[i % len(pats)], "aura": i % 3 != 0, "crown": i % 2 == 0, "seed": 10000 + i}))

    # 2. Throw-Ups (86: 36 Chrome, 34 Bubble Gradient, 16 Hollow)
    for i in range(86):
        word = WRITER_WORDS[(i + 25) % len(WRITER_WORDS)]
        pal = PALETTES[(i * 3) % len(PALETTES)]
        fid = f"th_m{i+1:03d}"
        if i < 36:
            mode, label, role = "chrome", f"{word} (Chrome/{pal[0]} Throwie)", "primary"
        elif i < 70:
            mode, label, role = "gradient", f"{word} ({pal[0]} Bubble Throwie)", "primary"
        else:
            mode, label, role = "hollow", f"{word} ({pal[0]} Hollow Dusty)", "both"
        jobs.append(("throwup", fid, label, "Throw-Ups", role, 9,
                     {"word": word, "mode": mode, "pal": (i * 3) % len(PALETTES), "pat": pats[i % len(pats)], "aura": i % 4 == 0, "seed": 20000 + i}))

    # 3. Rollers (58)
    roller_cols = [
        ("White/Black", (244, 242, 236), (16, 16, 20), (34, 36, 44)),
        ("Silver/Red", (214, 222, 232), (16, 16, 20), (178, 26, 32)),
        ("Yellow/Black", (250, 212, 42), (16, 16, 20), (24, 24, 28)),
        ("Sky/Navy", (92, 192, 248), (14, 18, 28), (22, 44, 112)),
        ("Red/White", (222, 42, 42), (246, 246, 242), (20, 16, 18)),
        ("Lime/Black", (152, 238, 52), (16, 18, 16), (26, 42, 24)),
        ("Orange/Black", (248, 128, 32), (16, 16, 18), (32, 24, 22)),
        ("Cream/Rust", (242, 232, 206), (22, 18, 16), (142, 48, 34)),
        ("Black/White", (22, 24, 28), (244, 244, 240), (85, 88, 96)),
        ("Pink/Navy", (248, 88, 168), (18, 14, 24), (36, 18, 78)),
    ]
    for i in range(58):
        word = ROLLER_WORDS[i % len(ROLLER_WORDS)]
        cname, fc, oc, sc = roller_cols[i % len(roller_cols)]
        fid = f"rl_m{i+1:03d}"
        is_long = len(word) >= 8
        jobs.append(("roller", fid, f"{word} ({cname} Roller)", "Rollers", "wholecar" if is_long else "primary", 9,
                     {"word": word, "fill": fc, "out": oc, "shad": sc, "stretched": is_long, "seed": 30000 + i}))

    # 4. Characters (46)
    char_defs = [
        ("skull", "Outlaw Anatomical Skull", False, False), ("skull", "Crowned King Skull", True, False),
        ("skull", "Sugar Skull Catrina", False, True), ("skull", "Crowned Sugar Skull", True, True),
        ("skull_bones", "Jolly Roger Skull & Bones", False, False), ("eight_ball", "Flaming 8-Ball Mascot", False, False),
        ("devil_horns", "Grinning Yard Devil", False, False), ("all_seeing_eye", "All-Seeing Eye Pyramid", False, False),
        ("winged_wheel", "Winged Railroad Wheel", False, False), ("spray_can", "Spraying Aerosol Mascot", False, False),
        ("bat", "Midnight Freight Bat", False, False), ("ghost", "Rail Yard Phantom", False, False),
        ("alien", "Cosmic Yard Alien", False, False), ("bomb", "Lit Cartoon Bomb", False, False),
        ("spade", "Ace of Spades Emblem", False, False), ("broken_heart", "Dripping Broken Heart", False, False),
        ("crown5", "Five-Point Freight Crown", False, False), ("dice", "Lucky Seven Yard Dice", False, False),
        ("compass", "Railroad Compass Star", False, False), ("trident", "Yard Trident Crest", False, False),
        ("anchor", "Iron Harbor Anchor", False, False), ("horseshoe", "Lucky Iron Horseshoe", False, False),
        ("moon_stars", "Midnight Crescent Moon", False, False),
    ]
    for i in range(46):
        ckind, ctitle, crown, sugar = char_defs[i % len(char_defs)]
        pal = PALETTES[(i * 5 + 2) % len(PALETTES)]
        fid = f"ch_m{i+1:03d}"
        jobs.append(("character", fid, f"{ctitle} ({pal[0]})", "Characters", "both", 8,
                     {"ckind": ckind, "pal": (i * 5 + 2) % len(PALETTES), "crown": crown, "sugar": sugar, "alt": i >= 23, "seed": 40000 + i}))

    # 5. Monikers (47)
    for i in range(47):
        l1, l2, icon = MONIKER_SPECS[i % len(MONIKER_SPECS)]
        cname, col = gs.CHALK_COLORS[i % len(gs.CHALK_COLORS)]
        fid = f"mk_m{i+1:03d}"
        jobs.append(("moniker", fid, f"{l1} • {l2} ({cname})", "Monikers", "accent", 10,
                     {"line1": l1, "line2": l2, "icon": icon, "col": col, "seed": 50000 + i}))

    # 6. Tags & Slogans (31: 21 Slogans + 10 Multi-Writer Collages)
    col_map = {n: fg for n, fg, _ in gs.INK_COLORS}
    for i in range(21):
        sl, cname = TAG_SLOGANS[i]
        fid = f"tg_m{i+1:03d}"
        jobs.append(("tag", fid, f"{sl} ({cname} Tag)", "Tags & Slogans", "both", 8,
                     {"collage": False, "slogan": sl, "fg": col_map[cname], "acc": PALETTES[i % len(PALETTES)][5], "seed": 60000 + i}))
    for i in range(10):
        fid = f"tg_m{22+i:03d}"
        jobs.append(("tag", fid, f"Yard Tag Collage #{i+3} (Multi)", "Tags & Slogans", "primary", 9,
                     {"collage": True, "seed": 61000 + i}))

    # 7. Stencils & Buffs (18: 10 Buffs + 8 Stencils)
    buff_names = ["Primer Grey", "Oxide Red", "Charcoal Black", "Boxcar Rust", "Rail Blue",
                  "Mustard Primer", "Shop Green", "Cream Patch", "Slate Grey", "Weathered Tan"]
    for i in range(10):
        w_new = WRITER_WORDS[(i * 11 + 19) % len(WRITER_WORDS)]
        fid = f"st_m{i+1:03d}"
        jobs.append(("stencil", fid, f"{buff_names[i]} Buff + {w_new} Re-Tag", "Stencils & Buffs", "primary", 9,
                     {"buff": True, "bidx": i, "seed": 70000 + i}))
    for i in range(8):
        sk, sname = STENCIL_KINDS[i]
        cname, fg, _ = gs.INK_COLORS[(i * 2) % len(gs.INK_COLORS)]
        fid = f"st_m{11+i:03d}"
        jobs.append(("stencil", fid, f"{sname} ({cname})", "Stencils & Buffs", "accent", 8,
                     {"buff": False, "skind": sk, "fg": fg, "seed": 71000 + i}))

    # 8. Wholecars (60: 25 ICHABOD Towering + 35 Scenic Theme Wholecars)
    theme_names = ["Skyline", "Lightning", "Cosmos", "Tiger", "Checker", "Inferno", "Synthwave", "Iron Gears", "Toxic Ooze", "Mountain"]
    for i in range(25):
        word = ICHABOD_WORDS[i % len(ICHABOD_WORDS)]
        pal = PALETTES[i % len(PALETTES)]
        fid = f"wc_m{i+1:03d}"
        jobs.append(("wholecar", fid, f"{word} Towering Skull Wholecar", "Wholecars", "wholecar", 12,
                     {"ichabod": True, "word": word, "pal": i % len(PALETTES), "seed": 80000 + i}))
    for i in range(35):
        word = WRITER_WORDS[(i * 3 + 5) % len(WRITER_WORDS)]
        tname = theme_names[i % len(theme_names)]
        pal = PALETTES[(i * 2 + 1) % len(PALETTES)]
        fid = f"wc_m{26+i:03d}"
        jobs.append(("wholecar", fid, f"{word} ({tname} Wholecar)", "Wholecars", "wholecar", 11,
                     {"ichabod": False, "word": word, "theme": i, "pal": (i * 2 + 1) % len(PALETTES), "seed": 81000 + i}))

    # 9. End-to-Ends (160: 65 Multi-Piece Crew + 35 Razor Metal + 30 Crowned Skull Flames + 30 Slab Banners)
    bg_labels = ["Brick", "Clouds", "Splash", "Flames"]
    for i in range(65):
        w1 = WRITER_WORDS[(i * 2) % len(WRITER_WORDS)]
        w2 = WRITER_WORDS[(i * 2 + 37) % len(WRITER_WORDS)]
        pal = PALETTES[i % len(PALETTES)]
        fid = f"e2e_m{i+1:03d}"
        jobs.append(("e2e", fid, f"{w1} • {w2} {bg_labels[i%4]} E2E ({pal[0]})", "End-to-Ends", "end2end", 15,
                     {"sub": "crew", "w1": w1, "w2": w2, "pal": i % len(PALETTES), "i": i, "seed": 90000 + i}))
    for i in range(35):
        word = RAZOR_WORDS[i % len(RAZOR_WORDS)]
        pal = PALETTES[(i * 3) % len(PALETTES)]
        fid = f"e2e_m{66+i:03d}"
        jobs.append(("e2e", fid, f"{word} Razor Metal E2E", "End-to-Ends", "end2end", 15,
                     {"sub": "razor", "word": word, "pal": i, "seed": 91000 + i}))
    for i in range(30):
        w1 = WRITER_WORDS[(i * 3 + 10) % len(WRITER_WORDS)]
        w2 = WRITER_WORDS[(i * 3 + 61) % len(WRITER_WORDS)]
        pal = PALETTES[(i * 2) % len(PALETTES)]
        fid = f"e2e_m{101+i:03d}"
        jobs.append(("e2e", fid, f"{w1} & {w2} Skull Flame E2E ({pal[0]})", "End-to-Ends", "end2end", 15,
                     {"sub": "crown_flame", "w1": w1, "w2": w2, "pal": (i * 2) % len(PALETTES), "seed": 92000 + i}))
    for i in range(30):
        banner = SLAB_BANNERS[i % len(SLAB_BANNERS)]
        pal = PALETTES[(i * 4 + 3) % len(PALETTES)]
        fid = f"e2e_m{131+i:03d}"
        jobs.append(("e2e", fid, f"{banner} Slab Banner E2E ({pal[0]})", "End-to-Ends", "end2end", 14,
                     {"sub": "slab", "banner": banner, "pal": (i * 4 + 3) % len(PALETTES), "seed": 93000 + i}))

    assert len(jobs) == 591, f"Expected 591 jobs, got {len(jobs)}"
    return jobs


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    jobs = build_jobs()
    workers = min(8, os.cpu_count() or 4)
    print(f"Rendering {len(jobs)} mega-pack overlays across {workers} workers...")

    meta = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for done_i, res in enumerate(ex.map(run_job, jobs, chunksize=4), 1):
            meta.append(res)
            if done_i % 100 == 0 or done_i == len(jobs):
                print(f"  Progress: {done_i}/{len(jobs)}")

    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    # Visual contact sheet of diverse samples across all 9 categories
    sample_ids = [
        "e2e_m001", "e2e_m002", "e2e_m066", "e2e_m101", "e2e_m131",
        "wc_m001", "wc_m026", "wc_m031", "ws_m001", "ws_m012",
        "th_m001", "th_m040", "rl_m001", "ch_m002", "mk_m001",
        "st_m001",
    ]
    cols, rows = 4, 4
    cw, ch = 360, 150
    sheet = Image.new("RGB", (cols * cw, rows * ch), (42, 44, 48))
    for i, fid in enumerate(sample_ids):
        r, c = divmod(i, cols)
        tile = Image.open(os.path.join(OUT_DIR, fid + ".png")).convert("RGBA")
        tile.thumbnail((cw - 16, ch - 16), Image.Resampling.LANCZOS)
        sheet.paste(tile, (c * cw + (cw - tile.width) // 2, r * ch + (ch - tile.height) // 2), tile)
    os.makedirs(os.path.dirname(SHEET_PATH), exist_ok=True)
    sheet.save(SHEET_PATH)

    total_mb = sum(os.path.getsize(os.path.join(OUT_DIR, m["id"] + ".png")) for m in meta) / (1024 * 1024)
    print(f"Done! {len(meta)} overlays generated ({total_mb:.1f} MB total). Sheet: {SHEET_PATH}")


if __name__ == "__main__":
    main()
