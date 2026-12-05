"""Generates Throw-Ups (Chrome, Bubble, Hollow), Giant Rollers/Blockbusters, and Wildstyle pieces."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graffiti_engine as ge

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Graffiti", "Images")


def main():
    specs = []

    # --- 14 THROW-UPS & CHROME THROWIES ---
    throwups = [
        ("th_chrome_skid", "SKID", "chrome", None, (12, 12, 15), (200, 24, 34), None, None, 101),
        ("th_chrome_bunk", "BUNK", "chrome", None, (10, 12, 18), (28, 82, 210), (70, 220, 255), None, 102),
        ("th_chrome_vamp", "VAMP", "chrome", None, (185, 16, 26), (14, 14, 18), (255, 50, 70), None, 103),
        ("th_chrome_grit", "GRIT", "chrome", None, (18, 16, 14), (240, 145, 20), (255, 225, 40), "speckle", 104),
        ("th_chrome_flux", "FLUX", "chrome", None, (14, 14, 18), (115, 25, 200), (80, 255, 95), None, 105),
        ("th_bubble_moth", "MOTH", "gradient", [(0.0, (255, 255, 255)), (0.6, (238, 242, 248)), (1.0, (195, 205, 220))], (14, 14, 18), (245, 42, 148), (255, 110, 190), None, 106),
        ("th_bubble_jinx", "JINX", "gradient", [(0.0, (255, 245, 70)), (0.55, (255, 205, 20)), (1.0, (245, 130, 15))], (14, 14, 18), (210, 24, 28), None, "bubbles", 107),
        ("th_bubble_faze", "FAZE", "gradient", [(0.0, (130, 235, 255)), (0.5, (42, 165, 245)), (1.0, (24, 72, 185))], (14, 14, 22), (250, 115, 20), (255, 190, 45), None, 108),
        ("th_bubble_zest", "ZEST", "gradient", [(0.0, (195, 255, 75)), (0.5, (90, 235, 40)), (1.0, (25, 155, 38))], (14, 16, 14), (255, 105, 18), (255, 240, 60), "bubbles", 109),
        ("th_bubble_roam", "ROAM", "gradient", [(0.0, (255, 235, 210)), (0.45, (255, 105, 75)), (1.0, (205, 32, 36))], (16, 14, 16), (35, 38, 52), (255, 220, 90), None, 110),
        ("th_bubble_slap", "SLAP", "gradient", [(0.0, (230, 130, 255)), (0.5, (150, 45, 235)), (1.0, (78, 18, 150))], (255, 235, 45), (18, 14, 28), None, "stars", 111),
        ("th_bubble_cork", "CORK", "gradient", [(0.0, (255, 165, 60)), (0.5, (235, 65, 45)), (1.0, (145, 22, 55))], (14, 12, 16), (32, 195, 210), (255, 230, 80), "stripes", 112),
        ("th_hollow_dusk", "DUSK", "hollow", None, (245, 246, 242), (18, 18, 22), None, None, 113),
        ("th_hollow_rail", "RAIL", "hollow", None, (235, 40, 42), (245, 245, 240), None, None, 114),
    ]
    for fid, word, mode, stops, outc, shc, aura, pat, seed in throwups:
        im = ge.render_throwup(word, fill_mode=mode, fill_stops=stops, outline_color=outc, shadow_color=shc, aura_color=aura, pattern=pat, seed=seed)
        sz = ge.trim_and_save(im, os.path.join(OUT, fid + ".png"), 1024, 512)
        specs.append((fid, sz))

    # --- 12 GIANT HOUSE-PAINT ROLLERS & BLOCKBUSTERS ---
    rollers = [
        ("rl_steel", "STEEL", (244, 242, 236), (18, 18, 22), (35, 35, 42), False, 201),
        ("rl_heavy", "HEAVY", (198, 204, 212), (16, 16, 20), (145, 28, 28), False, 202),
        ("rl_nomad", "NOMAD", (248, 212, 34), (18, 18, 20), (28, 28, 32), False, 203),
        ("rl_yards", "YARDS", (205, 44, 38), (244, 242, 235), (20, 16, 18), False, 204),
        ("rl_tracks", "TRACKS", (96, 188, 242), (16, 28, 62), (240, 242, 245), False, 205),
        ("rl_cargo", "CARGO", (22, 22, 26), (244, 244, 238), (195, 52, 36), False, 206),
        ("rl_bound", "BOUND", (245, 236, 208), (218, 86, 24), (24, 20, 18), False, 207),
        ("rl_smoke", "SMOKE", (155, 160, 168), (245, 112, 22), (18, 18, 22), False, 208),
        ("rl_loco", "LOCO", (182, 242, 54), (16, 18, 16), (22, 24, 22), False, 209),
        ("rl_westbound", "WESTBOUND", (245, 243, 236), (18, 18, 22), None, True, 210),
        ("rl_ironworks", "IRONWORKS", (232, 212, 162), (24, 20, 18), (165, 42, 28), True, 211),
        ("rl_boxcar", "BOXCAR", (240, 82, 52), (245, 245, 240), (22, 18, 20), False, 212),
    ]
    for fid, word, fc, oc, sc, stretch, seed in rollers:
        im = ge.render_roller(word, fill_color=fc, outline_color=oc, shadow_color=sc, stretched=stretch, seed=seed)
        sz = ge.trim_and_save(im, os.path.join(OUT, fid + ".png"), 1024, 480)
        specs.append((fid, sz))

    # --- 6 HAND-CRAFTED WILDSTYLE BONUS PIECES (joining the 9 AI wildstyles = 15!) ---
    wildstyles = [
        ("ws_vortex", "VORTEX", [(0.0, (195, 255, 60)), (0.5, (72, 232, 42)), (1.0, (245, 220, 35))], (22, 34, 115), (12, 12, 16), (255, 125, 24), (255, 255, 220), "cracks", True, 301),
        ("ws_nyx", "NYX", [(0.0, (255, 85, 215)), (0.5, (148, 42, 235)), (1.0, (52, 22, 138))], (38, 225, 245), (12, 10, 20), (255, 240, 75), (255, 255, 255), "stars", True, 302),
        ("ws_kobra", "KOBRA", [(0.0, (215, 255, 70)), (0.45, (42, 212, 85)), (1.0, (18, 115, 58))], (240, 185, 32), (10, 14, 12), (255, 65, 42), (240, 255, 195), "stripes", False, 303),
        ("ws_diesel", "DIESEL", [(0.0, (255, 228, 45)), (0.5, (245, 178, 24)), (1.0, (165, 172, 182))], (195, 26, 32), (14, 14, 18), (65, 220, 255), (255, 252, 220), "hazard", False, 304),
        ("ws_sonic", "SONIC", [(0.0, (145, 245, 255)), (0.45, (38, 155, 255)), (1.0, (24, 52, 188))], (250, 95, 22), (12, 14, 22), (255, 235, 55), (255, 255, 255), "bubbles", True, 305),
        ("ws_rebel", "REBEL", [(0.0, (255, 70, 52)), (0.5, (238, 178, 32)), (1.0, (255, 242, 195))], (28, 30, 42), (12, 12, 16), (65, 240, 220), (255, 255, 255), "cracks", True, 306),
    ]
    for fid, word, stops, shc, outc, aura, hic, pat, crown, seed in wildstyles:
        im = ge.render_wildstyle(word, fill_stops=stops, shadow_color=shc, outline_color=outc, aura_color=aura, highlight_color=hic, pattern=pat, add_crown=crown, seed=seed)
        sz = ge.trim_and_save(im, os.path.join(OUT, fid + ".png"), 1024, 512)
        specs.append((fid, sz))

    print(f"Generated {len(specs)} throw-ups, rollers, and wildstyle pieces.")


if __name__ == "__main__":
    main()
