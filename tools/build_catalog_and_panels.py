"""Builds Graffiti/CarPanels.json (all 90 vanilla Railroader cars)
and Graffiti/Catalog.json (metadata for all 100 graffiti overlays)."""
import json
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "..", "Graffiti")
IMG_DIR = os.path.join(MOD, "Images")
GEOM_PATH = "/home/jamesp/.gemini/antigravity/brain/5ebce31c-b606-4a44-af0d-68a4ead7ddfd/scratch/car_geom.json"

# Exact verified boxcar wall dimensions from Rio Grande Liveries + UnityPy mesh scans
BOXCAR_OVERRIDES = {
    "rr/xm-1937-aar-40ft":    (1.48,  0.98, 4.02, -6.10, 6.10, 1.05),
    "rr/xm-boxcar01":         (1.37,  0.92, 4.10, -7.75, 7.75, 1.35),
    "rr/xm-boxcar02":         (1.48,  1.00, 3.82, -6.20, 6.20, 1.05),
    "rr/xm-boxcar03":         (1.39,  0.92, 3.65, -6.10, 6.10, 1.05),
    "rr/xm-boxcar04":         (1.544, 0.90, 3.96, -6.05, 6.05, 1.05),
    "rr/xm-boxcar05":         (1.386, 1.04, 3.45, -5.45, 5.45, 0.95),
    "rr/xm-sou-class-su-36ft":(1.42,  0.80, 3.62, -5.55, 5.55, 0.95),
}

# Verified gondola overrides (including gb-gondola02 whose prefab root had a scene offset)
GONDOLA_OVERRIDES = {
    "rr/gb-gondola1":  (1.345, 0.92, 2.18, -7.85, 7.85),
    "rr/gb-gondola02": (1.557, 0.96, 2.34, -5.95, 5.95),
    "rr/gb-gondola3":  (1.32,  0.92, 2.08, -5.15, 5.15),
    "rr/gb-gondola04": (1.215, 0.92, 2.10, -9.85, 9.85),
    "rr/gb-gondola05": (1.50,  0.92, 2.22, -7.05, 7.05),
    "rr/gs-gondola06": (1.328, 1.02, 2.48, -5.35, 5.35),
}

HOPPER_OVERRIDES = {
    "rr/hm-hopper02":    (1.461, 1.65, 3.28, -4.85, 4.85, 0.55),
    "rr/hma-hopper-u18": (1.625, 1.60, 3.30, -3.20, 3.20, 0.60),
    "rr/hmr-hopper03":   (1.406, 1.55, 3.52, -4.90, 4.90, 0.70),
    "rr/ht-hopper01":    (1.487, 1.62, 3.32, -6.05, 6.05, 0.55),
}

TANK_OVERRIDES = {
    "rr/tm-tankcar01":   (0.95, 1.55, 2.85, -3.95, 3.95, 0.95),
    "rr/tm-tankcar02":   (1.02, 1.48, 2.72, -4.35, 4.35, 0.95),
    "rr/tm-utccicc104":  (1.05, 1.48, 2.78, -4.25, 4.25, 0.95),
}

CABOOSE_OVERRIDES = {
    "rr/ne-caboose01": (1.42,  1.05, 2.05, -3.55, 3.55),
    "rr/ne-caboose02": (1.481, 1.02, 2.00, -3.85, 3.85),
    "rr/ne-caboose03": (1.483, 1.02, 1.85, -4.05, 4.05),
    "rr/ne-usra-wood": (1.41,  0.98, 1.92, -3.55, 3.55),
}

DIESEL_OVERRIDES = {
    "rr/ld-f7a": (1.52, 1.38, 3.05, -6.20, 3.20, 0.45, False),
    "rr/ld-f7b": (1.52, 1.38, 3.05, -6.20, 6.20, 0.45, True),
    "rr/ld-gp9": (0.93, 2.02, 3.45, -5.80, 1.15, 0.40, False),
    "rr/ld-sd7": (0.92, 2.02, 3.40, -6.20, 1.75, 0.40, False),
    "rr/ld-sw1": (1.05, 1.78, 2.90, -1.15, 3.85, 0.40, False),
}

FLAT_OVERRIDES = {
    "rr/fb-flatcar04":     (1.395, 0.85, 1.24, -5.40, 5.40),
    "rr/fb-pulpwood-1953": (1.351, 0.84, 1.22, -5.20, 5.20),
    "rr/fl-skeleton01":    (0.362, 0.82, 1.12, -3.20, 3.20),
    "rr/fm-flatcar01":     (1.352, 0.82, 1.18, -6.90, 6.90),
    "rr/fm-flatcar02":     (1.360, 0.56, 1.02, -5.70, 5.70),
    "rr/fm-flatcar03":     (1.333, 0.84, 1.18, -4.85, 4.85),
}

PASSENGER_OVERRIDES = {
    "rr/cbs-baggage01":                      (1.519, 1.02, 3.02, -8.35,  8.35),
    "rr/pb-osgbrad-lightweight-steel-1915":  (1.555, 1.08, 2.06, -10.40, 10.40),
    "rr/pb-pullman-heavyweight-early":       (1.544, 1.08, 2.04, -10.10, 10.10),
    "rr/pbo-pullman-heavyweight-early":      (1.544, 1.08, 2.04, -9.40,  10.10),
    "rr/pb-pullman-lw-wood-19xx":            (1.540, 1.10, 2.06, -8.80,  8.80),
    "rr/mwx-pullman-lw-wood-19xx":           (1.540, 1.10, 2.06, -8.80,  8.80),
    "rr/mwx-lirr-ktc":                       (1.467, 1.02, 3.25, -5.60,  5.60),
}


def build_panels():
    with open(GEOM_PATH) as f:
        raw = json.load(f)

    panels = {}
    for ident, info in sorted(raw.items()):
        ct = info["carType"]
        g = info["geom"]
        if ident in BOXCAR_OVERRIDES:
            x, y0, y1, z0, z1, dh = BOXCAR_OVERRIDES[ident]
            panels[ident] = {
                "carType": ct, "x": x, "yMin": y0, "yMax": y1, "zMin": z0, "zMax": z1,
                "depth": 0.55, "doorHalf": dh, "symmetric": True, "angleFade": 55,
            }
        elif ident in GONDOLA_OVERRIDES:
            x, y0, y1, z0, z1 = GONDOLA_OVERRIDES[ident]
            panels[ident] = {
                "carType": ct, "x": x, "yMin": y0, "yMax": y1, "zMin": z0, "zMax": z1,
                "depth": 0.45, "doorHalf": 0.0, "symmetric": True, "angleFade": 55,
            }
        elif ident in HOPPER_OVERRIDES:
            x, y0, y1, z0, z1, dep = HOPPER_OVERRIDES[ident]
            panels[ident] = {
                "carType": ct, "x": x, "yMin": y0, "yMax": y1, "zMin": z0, "zMax": z1,
                "depth": dep, "doorHalf": 0.0, "symmetric": True, "angleFade": 65,
            }
        elif ident in TANK_OVERRIDES:
            x, y0, y1, z0, z1, dep = TANK_OVERRIDES[ident]
            panels[ident] = {
                "carType": ct, "x": x, "yMin": y0, "yMax": y1, "zMin": z0, "zMax": z1,
                "depth": dep, "doorHalf": 0.0, "symmetric": True, "angleFade": 80,
            }
        elif ident in CABOOSE_OVERRIDES:
            x, y0, y1, z0, z1 = CABOOSE_OVERRIDES[ident]
            panels[ident] = {
                "carType": ct, "x": x, "yMin": y0, "yMax": y1, "zMin": z0, "zMax": z1,
                "depth": 0.40, "doorHalf": 0.0, "symmetric": True, "angleFade": 55,
            }
        elif ident in DIESEL_OVERRIDES:
            x, y0, y1, z0, z1, dep, sym = DIESEL_OVERRIDES[ident]
            panels[ident] = {
                "carType": ct, "x": x, "yMin": y0, "yMax": y1, "zMin": z0, "zMax": z1,
                "depth": dep, "doorHalf": 0.0, "symmetric": sym, "angleFade": 60,
            }
        elif ident in FLAT_OVERRIDES:
            x, y0, y1, z0, z1 = FLAT_OVERRIDES[ident]
            panels[ident] = {
                "carType": ct, "x": x, "yMin": y0, "yMax": y1, "zMin": z0, "zMax": z1,
                "depth": 0.35, "doorHalf": 0.0, "symmetric": True, "angleFade": 55,
            }
        elif ident in PASSENGER_OVERRIDES:
            x, y0, y1, z0, z1 = PASSENGER_OVERRIDES[ident]
            panels[ident] = {
                "carType": ct, "x": x, "yMin": y0, "yMax": y1, "zMin": z0, "zMax": z1,
                "depth": 0.40, "doorHalf": 0.0, "symmetric": True, "angleFade": 55,
            }
        elif ct == "LT" and g:
            # Steam locomotive tender: big flat steel tank sides!
            x = g["decalX"] or g["sideX"]
            side_decs = [d for d in g["decals"] if d["pos"][0] > 1.0 and d["size"][0] >= 1.5]
            cy = side_decs[0]["pos"][1] if side_decs else (g["yMin"] + g["yMax"]) * 0.5
            y0 = round(max(1.15, cy - 0.62), 3)
            y1 = round(min(g["yMax"] - 0.25, cy + 0.78), 3)
            if y1 - y0 < 0.75:
                y1 = round(y0 + 0.95, 3)
            z0 = round(g["zMin"] + 0.35, 3)
            z1 = round(g["zMax"] - 0.35, 3)
            panels[ident] = {
                "carType": ct, "x": round(x, 3), "yMin": y0, "yMax": y1, "zMin": z0, "zMax": z1,
                "depth": 0.45, "doorHalf": 0.0, "symmetric": True, "angleFade": 55,
            }
        elif ct == "LS" and g:
            # Steam locomotive: cab side panel right where the cab number decal sits!
            cab_decs = [d for d in g["decals"] if d["pos"][0] > 1.1]
            if cab_decs:
                # Pick the widest / most rearward side decal (the cab!)
                cab = sorted(cab_decs, key=lambda d: d["pos"][2])[0]
                cx, cy, cz = cab["pos"]
                w = max(1.45, min(2.2, cab["size"][0] * 1.25))
                panels[ident] = {
                    "carType": ct, "x": round(cx, 3),
                    "yMin": round(cy - 0.52, 3), "yMax": round(cy + 0.38, 3),
                    "zMin": round(cz - w * 0.5, 3), "zMax": round(cz + w * 0.5, 3),
                    "depth": 0.35, "doorHalf": 0.0, "symmetric": False, "angleFade": 55,
                }
            else:
                x = g["decalX"] or g["sideX"]
                z_cab = round(g["zMin"] + 1.1, 3)
                panels[ident] = {
                    "carType": ct, "x": round(x, 3),
                    "yMin": 1.85, "yMax": 2.75,
                    "zMin": round(z_cab - 0.85, 3), "zMax": round(z_cab + 0.85, 3),
                    "depth": 0.35, "doorHalf": 0.0, "symmetric": False, "angleFade": 55,
                }

    out_path = os.path.join(MOD, "CarPanels.json")
    with open(out_path, "w") as f:
        json.dump(panels, f, indent=2)
    print(f"Wrote {len(panels)} car panel definitions to {out_path}")


# Complete human-readable metadata for curated & AI-masterpiece overlays (167) + Real-World Freight Wave (192) + Mega Pack (591) + Scribbles (250) = 1,200!
CATALOG_META = [
    # Real-World Freight Wave AI Masterpiece End-to-Ends (High Weight = 42!)
    ("e2e_snook_hoot_owl",     "SNOOK • Great Horned Owl • HOOT",  "End-to-Ends", "end2end", 42),
    ("e2e_possum_burner",      "Screaming Possum • POSSUM Burner", "End-to-Ends", "end2end", 42),
    ("e2e_clank_wolf",         "CLANK & Grey Timber Wolf Mural",   "End-to-Ends", "end2end", 42),
    ("e2e_gumbo_hobo_cat",     "1930s Hobo Cat • GUMBO Freight",   "End-to-Ends", "end2end", 42),
    ("e2e_kodiak_grizzly",     "Roaring Grizzly • KODIAK Burner",  "End-to-Ends", "end2end", 42),
    ("e2e_sorry_late_boss",    "SORRY I'M LATE BOSS (Crossing)",   "End-to-Ends", "end2end", 42),
    # Full-Car-Length Ground-Reach End-to-Ends (Curated + AI)
    ("e2e_chimp_mural",        "Wise Chimp & Chrome Tags Mural",   "End-to-Ends", "end2end", 32),
    ("e2e_catrina_hopper",     "La Catrina Sugar-Skull Hopper",    "End-to-Ends", "end2end", 32),
    ("e2e_writer_kraz",        "KRAZ & Spray Writer Character",    "End-to-Ends", "end2end", 30),
    ("e2e_reckon_brick",       "RECKON Brick Wall & Bulldog",      "End-to-Ends", "end2end", 24),
    ("e2e_roam_drift",         "ROAM & DRIFT Alley Cats Clouds",   "End-to-Ends", "end2end", 24),
    ("e2e_chop_dek",           "CHOP • DEK Polka Bubble Splash",   "End-to-Ends", "end2end", 24),
    ("e2e_miles_tracks",       "MILES • TRACKS Purple Hopper",     "End-to-Ends", "end2end", 24),
    ("e2e_brutal_iron",        "BRUTAL • Skull • IRON Chrome",     "End-to-Ends", "end2end", 24),
    ("e2e_razor_reaper",       "REAPER Razor Metal (Black/Red)",   "End-to-Ends", "end2end", 22),
    ("e2e_razor_vandal",       "VANDAL Razor Metal (Black/Cyan)",  "End-to-Ends", "end2end", 22),
    ("e2e_razor_outlaw",       "OUTLAW Razor Metal (Gold/Red)",    "End-to-Ends", "end2end", 22),
    ("e2e_razor_demon",        "DEMON Razor Metal (Black/Lime)",   "End-to-Ends", "end2end", 22),
    ("e2e_crown_sorrow",       "Kaze & Sorrow Crowned Skull",      "End-to-Ends", "end2end", 24),
    ("e2e_crown_vendetta",     "Iron & Vendetta Crowned Skull",    "End-to-Ends", "end2end", 22),
    ("e2e_crown_nomercy",      "Ghost & No Mercy Ice Flames",      "End-to-Ends", "end2end", 22),
    ("e2e_crown_forever",      "Outlaw & Forever Neon Flames",     "End-to-Ends", "end2end", 22),
    ("e2e_sugar_cobalt",       "Sugar Skull & Cobalt Wildstyle",   "End-to-Ends", "end2end", 24),
    ("e2e_sugar_crimson",      "Sugar Skull & Flame Wildstyle",    "End-to-Ends", "end2end", 22),
    ("e2e_hopper_razor_white", "PHANTOM • Skull • BONES (White)",  "End-to-Ends", "end2end", 24),
    ("e2e_subway_lime_splatter","KRAZ Lime Splatter & Spray Rat",  "End-to-Ends", "end2end", 22),
    ("e2e_slab_ironhorse",     "THE IRON HORSE Flame Slab",        "End-to-Ends", "end2end", 20),
    ("e2e_slab_ramblers",      "THE RAMBLERS Flame Slab",          "End-to-Ends", "end2end", 20),
    ("e2e_slab_freightkings",  "FREIGHT KINGS Crimson Slab",       "End-to-Ends", "end2end", 20),
    ("e2e_slab_midnight",      "MIDNIGHT LINE Ice Slab",           "End-to-Ends", "end2end", 20),
    ("e2e_apex_skull_skid",    "APEX • Bandana Skull • SKID",      "End-to-Ends", "end2end", 18),
    ("e2e_blaze_shark_iron",   "BLAZE • Shark Jaw • IRON Brick",   "End-to-Ends", "end2end", 18),
    ("e2e_drifter_cat_kilo",   "DRIFTER • Alley Cat • KILO",       "End-to-Ends", "end2end", 18),
    ("e2e_haze_eyes_ghost",    "HAZE • Watchful Eyes • GHOST",     "End-to-Ends", "end2end", 18),
    ("e2e_freight_rat_rust",   "FREIGHT • Spray Rat • RUST Brick", "End-to-Ends", "end2end", 18),
    ("e2e_chrome_bomb_1",      "BUNK • Gas Mask • VAMP Chrome",    "End-to-Ends", "end2end", 16),
    ("e2e_chrome_bomb_2",      "SKID • Cyber Skull • FLUX Blue",   "End-to-Ends", "end2end", 16),
    ("e2e_bubble_crew_1",      "MOTH • JINX • FAZE Bubble Crew",   "End-to-Ends", "end2end", 16),
    ("e2e_bubble_crew_2",      "ZEST • Slime Monster • ROAM",      "End-to-Ends", "end2end", 16),
    ("e2e_bubble_crew_3",      "SLAP • Alien UFO • CORK",          "End-to-Ends", "end2end", 16),
    ("e2e_apex_kobra_brick",   "APEX • Yard Crow • KOBRA Brick",   "End-to-Ends", "end2end", 15),
    ("e2e_vortex_ufo_sonic",   "VORTEX • UFO • SONIC Cosmic",      "End-to-Ends", "end2end", 15),
    ("e2e_nyx_ghost_phantom",  "NYX • Ghost Brakeman • GHOST",     "End-to-Ends", "end2end", 15),
    ("e2e_diesel_bot_iron",    "DIESEL • Tin Robot • IRON Gold",   "End-to-Ends", "end2end", 15),
    ("e2e_rebel_coyote_rust",  "REBEL • Coyote • RUST Desert",     "End-to-Ends", "end2end", 15),
    ("e2e_roller_steel_heavy", "STEEL • HEAVY Giant Roller E2E",   "End-to-Ends", "end2end", 16),
    ("e2e_roller_nomad_yards", "NOMAD • YARDS Blockbuster E2E",    "End-to-Ends", "end2end", 16),
    ("e2e_roller_tracks_cargo","TRACKS • CARGO Roller E2E",        "End-to-Ends", "end2end", 16),
    ("e2e_roller_west_boxcar", "WESTBOUND • BOXCAR • Kilroy E2E",  "End-to-Ends", "end2end", 16),
    ("e2e_hollow_yard_run",    "DUSK • RAIL Hollow Outlines E2E",  "End-to-Ends", "end2end", 16),
    ("e2e_moniker_wall_50s",   "1950s Hobo Moniker Wall (Full)",   "End-to-Ends", "end2end", 18),
    ("e2e_moniker_wall_60s",   "1960s Hobo Chalk Lineup (Full)",   "End-to-Ends", "end2end", 16),
    ("e2e_yard_tags_full",     "Bombed Yard Tag Wall (Full)",      "End-to-Ends", "end2end", 16),
    ("e2e_buffed_yard_car",    "Buffed & Re-Tagged Boxcar (Full)", "End-to-Ends", "end2end", 18),
    ("e2e_hazard_chrome_loco", "Biohazard • GRIT • Loco Stencil",  "End-to-Ends", "end2end", 15),

    # Wildstyle & Burners (15)
    ("ws_apex",    "APEX (Orange/Lime Burner)",     "Wildstyle", "primary", 10),
    ("ws_blaze",   "BLAZE (Flame Wildstyle)",       "Wildstyle", "primary", 10),
    ("ws_drifter", "DRIFTER (Sunset Wildstyle)",    "Wildstyle", "primary", 10),
    ("ws_freight", "FREIGHT (Crown Wildstyle)",     "Wildstyle", "primary", 10),
    ("ws_ghost",   "GHOST (Spectral Wildstyle)",    "Wildstyle", "primary", 10),
    ("ws_haze",    "HAZE (Icy Wildstyle)",          "Wildstyle", "primary", 10),
    ("ws_iron",    "IRON (Riveted Chrome)",         "Wildstyle", "primary", 10),
    ("ws_kilo",    "KILO (Indigo/Pink Wildstyle)",  "Wildstyle", "primary", 10),
    ("ws_rust",    "RUST (Copper/Teal Wildstyle)",  "Wildstyle", "primary", 10),
    ("ws_vortex",  "VORTEX (Acid Wildstyle)",       "Wildstyle", "primary", 8),
    ("ws_nyx",     "NYX (Cosmic Violet)",           "Wildstyle", "primary", 8),
    ("ws_kobra",   "KOBRA (Venom Green)",           "Wildstyle", "primary", 8),
    ("ws_diesel",  "DIESEL (Hazard Yellow)",        "Wildstyle", "primary", 8),
    ("ws_sonic",   "SONIC (Electric Blue)",         "Wildstyle", "primary", 8),
    ("ws_rebel",   "REBEL (Crimson/Gold)",          "Wildstyle", "primary", 8),

    # Throw-Ups & Chrome Throwies (14)
    ("th_chrome_skid", "SKID (Chrome/Red Throwie)",    "Throw-Ups", "primary", 10),
    ("th_chrome_bunk", "BUNK (Chrome/Blue Throwie)",   "Throw-Ups", "primary", 10),
    ("th_chrome_vamp", "VAMP (Chrome/Crimson)",        "Throw-Ups", "primary", 9),
    ("th_chrome_grit", "GRIT (Chrome/Orange)",         "Throw-Ups", "primary", 9),
    ("th_chrome_flux", "FLUX (Chrome/Purple)",         "Throw-Ups", "primary", 9),
    ("th_bubble_moth", "MOTH (White/Pink Bubble)",     "Throw-Ups", "primary", 9),
    ("th_bubble_jinx", "JINX (Yellow/Red Bubble)",     "Throw-Ups", "primary", 9),
    ("th_bubble_faze", "FAZE (Sky Blue Bubble)",       "Throw-Ups", "primary", 9),
    ("th_bubble_zest", "ZEST (Lime Green Bubble)",     "Throw-Ups", "primary", 9),
    ("th_bubble_roam", "ROAM (Coral/Cream Bubble)",    "Throw-Ups", "primary", 9),
    ("th_bubble_slap", "SLAP (Purple/Yellow Bubble)",  "Throw-Ups", "primary", 9),
    ("th_bubble_cork", "CORK (Sunset Striped Bubble)", "Throw-Ups", "primary", 9),
    ("th_hollow_dusk", "DUSK (White Hollow Outline)",  "Throw-Ups", "both",    9),
    ("th_hollow_rail", "RAIL (Red Hollow Outline)",    "Throw-Ups", "both",    9),

    # Wholecars — Full-Height Sill-to-Eave Murals!
    ("wc_man_in_black",     "MAN IN BLACK Outlaw Country Tribute","Wholecars", "wholecar", 44),
    ("wc_ace_of_spades",    "ACE OF SPADES Rock Outlaw Tribute",  "Wholecars", "wholecar", 44),
    ("wc_ozzy_tribute",     "OZZY Rock Legend Gondola Tribute",   "Wholecars", "wholecar", 42),
    ("wc_rage_dragon",      "RAGE & Roaring Dragon (Wholecar)",   "Wholecars", "wholecar", 24),
    ("wc_ich_phantom",      "PHANTOM Towering Skull Wholecar",  "Wholecars", "wholecar", 22),
    ("wc_ich_colossus",     "COLOSSUS Towering Skull Wholecar", "Wholecars", "wholecar", 20),
    ("wc_ich_specter",      "SPECTER Towering Skull Wholecar",  "Wholecars", "wholecar", 20),
    ("wc_ich_goliath",      "GOLIATH Gold Skull Wholecar",      "Wholecars", "wholecar", 20),
    ("wc_inferno_wholecar", "BLAZE • Skull • IRON (Wholecar)",  "Wholecars", "wholecar", 14),
    ("wc_arctic_wholecar",  "HAZE • Shark • KILO (Wholecar)",   "Wholecars", "wholecar", 14),
    ("wc_phantom_wholecar", "GHOST • Brakeman • DRIFTER",       "Wholecars", "wholecar", 14),
    ("wc_freight_kings_ai", "FREIGHT • Rat • APEX (Wholecar)",  "Wholecars", "wholecar", 14),
    ("wc_midnight",         "MIDNIGHT (Skyline Wholecar)",      "Wholecars", "wholecar", 9),
    ("wc_desert_outlaw",    "OUTLAW (Desert Sunset)",           "Wholecars", "wholecar", 9),
    ("wc_toxic_hazard",     "HAZARD (Biohazard Ooze)",          "Wholecars", "wholecar", 9),
    ("wc_boneyard",         "BONEYARD (Graveyard Fog)",         "Wholecars", "wholecar", 9),
    ("wc_thunder",          "THUNDER (Lightning Storm)",        "Wholecars", "wholecar", 9),
    ("wc_kings",            "KINGS (Royal Red/Gold)",           "Wholecars", "wholecar", 9),
    ("wc_coastal_drift",    "DRIFT (Ocean Wave)",               "Wholecars", "wholecar", 9),
    ("wc_neon_savage",      "SAVAGE (Tiger Jungle)",            "Wholecars", "wholecar", 9),
    ("wc_iron_horse",       "IRON HORSE (Brass & Gears)",       "Wholecars", "wholecar", 9),
    ("wc_cosmos",           "COSMOS (Space & Planets)",         "Wholecars", "wholecar", 9),

    # Rollers & Blockbusters (12)
    ("rl_steel",     "STEEL (White Roller)",            "Rollers", "primary", 10),
    ("rl_heavy",     "HEAVY (Silver/Red Roller)",       "Rollers", "primary", 9),
    ("rl_nomad",     "NOMAD (Hazard Yellow Roller)",    "Rollers", "primary", 9),
    ("rl_yards",     "YARDS (Brick Red Roller)",        "Rollers", "primary", 9),
    ("rl_tracks",    "TRACKS (Sky Blue Roller)",        "Rollers", "primary", 9),
    ("rl_cargo",     "CARGO (Black/White Roller)",      "Rollers", "primary", 9),
    ("rl_bound",     "BOUND (Cream/Orange Roller)",     "Rollers", "primary", 9),
    ("rl_smoke",     "SMOKE (Grey/Orange Roller)",      "Rollers", "primary", 9),
    ("rl_loco",      "LOCO (Acid Lime Roller)",         "Rollers", "primary", 9),
    ("rl_westbound", "WESTBOUND (Long White Roller)",   "Rollers", "wholecar", 8),
    ("rl_ironworks", "IRONWORKS (Long Cream Roller)",   "Rollers", "wholecar", 8),
    ("rl_boxcar",    "BOXCAR (Coral/White Roller)",     "Rollers", "primary", 9),

    # Characters, Skulls & Cartoons (14)
    ("ch_skull_bandana",   "Outlaw Bandana Skull",       "Characters", "both", 8),
    ("ch_watchful_eyes",   "Watchful Bloodshot Eyes",    "Characters", "both", 8),
    ("ch_slime_monster",   "Three-Eyed Slime Monster",   "Characters", "both", 8),
    ("ch_alien_ufo",       "Alien & Flying Saucer",      "Characters", "both", 8),
    ("ch_shark_jaw",       "Shark Jaw Nose Art",         "Characters", "primary", 8),
    ("ch_ghost_conductor", "Ghost Lantern Brakeman",     "Characters", "both", 8),
    ("ch_yard_crow",       "Freight Yard Raven",         "Characters", "both", 8),
    ("ch_spray_rat",       "Crowned Spray Rat",          "Characters", "both", 8),
    ("ch_gas_mask",        "Gas Mask Writer",            "Characters", "both", 8),
    ("ch_cyber_skull",     "Neon Cyber Skull",           "Characters", "both", 7),
    ("ch_alley_cat",       "Wild Alley Cat",             "Characters", "both", 8),
    ("ch_coyote_sun",      "Howling Coyote Sunburst",    "Characters", "both", 8),
    ("ch_tin_robot",       "Retro Tin Robot",            "Characters", "both", 7),
    ("ch_kilroy",          "Kilroy Was Here (Chalk)",    "Characters", "both", 10),

    # Hobo Monikers & Chalk Streaks (13)
    ("mk_coal_dust",     "Coal Dust Kid '54 (Chalk)",     "Monikers", "accent", 12),
    ("mk_tex_rambler",   "Tex Rambler '49 (Cowboy)",      "Monikers", "accent", 10),
    ("mk_palm_pete",     "Palm Tree Pete '58",            "Monikers", "accent", 10),
    ("mk_iron_king",     "King of Iron Road '71",         "Monikers", "accent", 10),
    ("mk_boxcar_mutt",   "Boxcar Mutt '62",               "Monikers", "accent", 9),
    ("mk_highball_hank", "Highball Hank '51 (Lantern)",   "Monikers", "accent", 10),
    ("mk_iron_mule",     "Iron Mule '56 (Yellow Chalk)",  "Monikers", "accent", 9),
    ("mk_night_owl",     "Night Owl '64",                 "Monikers", "accent", 9),
    ("mk_hobo_code",     "Hobo Chalk Code Symbols",       "Monikers", "accent", 10),
    ("mk_moonshine_joe", "Moonshine Joe '47 (Moon)",      "Monikers", "accent", 9),
    ("mk_stray_cat",     "Stray Cat '68 (Blue Streak)",   "Monikers", "accent", 9),
    ("mk_ramblin_solo",  "Ramblin' Solo '59 (Tracks)",    "Monikers", "accent", 9),
    ("mk_yard_phantom",  "Yard Phantom '53 (Ghost)",      "Monikers", "accent", 9),

    # Handstyle Tags, Slogans & Yard Collages (14)
    ("tg_stay_free",       "STAY FREE (White Tag)",        "Tags & Slogans", "both", 9),
    ("tg_rust_sleeps",     "RUST NEVER SLEEPS (Red Mop)",  "Tags & Slogans", "both", 9),
    ("tg_bound_glory",     "BOUND FOR GLORY (Cream Tag)",  "Tags & Slogans", "both", 9),
    ("tg_ghost_train",     "GHOST TRAIN (Neon Scrawl)",    "Tags & Slogans", "both", 8),
    ("tg_no_yardmasters",  "NO GODS NO YARDMASTERS",       "Tags & Slogans", "both", 9),
    ("tg_rolling_thunder", "ROLLING THUNDER (Yellow Tag)", "Tags & Slogans", "both", 8),
    ("tg_born_ramble",     "BORN TO RAMBLE (Chalk)",       "Tags & Slogans", "accent", 9),
    ("tg_highball",        "HIGHBALL!! (Mop Tag)",         "Tags & Slogans", "both", 9),
    ("tg_milepost_zero",   "MILEPOST ZERO (Gold Tag)",     "Tags & Slogans", "both", 8),
    ("tg_ride_rails",      "RIDE THE RAILS (Cyan Tag)",    "Tags & Slogans", "both", 8),
    ("tg_end_of_line",     "END OF THE LINE (Orange Mop)", "Tags & Slogans", "both", 8),
    ("tg_nowhere_express", "NOWHERE EXPRESS (Violet Tag)", "Tags & Slogans", "both", 8),
    ("tg_yard_collage_1",  "Yard Tag Collage #1 (Multi)",  "Tags & Slogans", "primary", 10),
    ("tg_yard_collage_2",  "Yard Tag Collage #2 (Multi)",  "Tags & Slogans", "primary", 10),

    # Stencils & Railroad Buff Patches (8)
    ("st_buff_primer_grey", "Grey Buff Patch + Re-Tag",    "Stencils & Buffs", "primary", 10),
    ("st_buff_oxide_red",   "Oxide Red Buff + Re-Tag",     "Stencils & Buffs", "primary", 9),
    ("st_buff_stamp_out",   "Black Stamp-Out + Re-Tag",    "Stencils & Buffs", "primary", 9),
    ("st_biohazard",        "Biohazard Spray Stencil",     "Stencils & Buffs", "accent", 8),
    ("st_steam_loco",       "Steam Loco Spray Stencil",    "Stencils & Buffs", "accent", 9),
    ("st_peace_sign",       "Peace Sign Spray Stencil",    "Stencils & Buffs", "accent", 8),
    ("st_skull_stencil",    "Skull Spray Stencil",         "Stencils & Buffs", "accent", 9),
    ("st_handprint",        "Red Handprint Stencil",       "Stencils & Buffs", "accent", 8),
]


def build_catalog():
    entries = []
    missing = []
    seen = set()

    def add_entry(fid, name, cat, role, weight):
        if fid in seen:
            return
        p = os.path.join(IMG_DIR, fid + ".png")
        if not os.path.exists(p):
            missing.append(fid)
            return
        seen.add(fid)
        with Image.open(p) as im:
            w, h = im.size
        entries.append({
            "id": fid,
            "file": fid + ".png",
            "name": name,
            "category": cat,
            "role": role,
            "weight": weight,
            "aspect": round(w / max(h, 1), 3),
        })

    for fid, name, cat, role, weight in CATALOG_META:
        add_entry(fid, name, cat, role, weight)

    # Put the new Real-World Freight Wave right after the AI headliners so players see them first!
    for extra_file in ("real_freight_meta.json", "mega_meta.json", "scribbles_meta.json"):
        ep = os.path.join(HERE, extra_file)
        if os.path.exists(ep):
            with open(ep) as f:
                for m in json.load(f):
                    add_entry(m["id"], m["name"], m["category"], m["role"], m["weight"])

    out_path = os.path.join(MOD, "Catalog.json")
    with open(out_path, "w") as f:
        json.dump(entries, f, separators=(",", ":"))
    counts = {}
    for e in entries:
        counts[e["category"]] = counts.get(e["category"], 0) + 1
    print(f"Wrote {len(entries)} graffiti entries to {out_path} (missing: {missing})")
    for k, v in sorted(counts.items()):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    build_panels()
    build_catalog()
