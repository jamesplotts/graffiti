"""Generates 14 expressive hand-crafted railcar graffiti characters, skulls, eyes,
monsters, aliens, sharks, ghosts, crows, rats, robots, and Kilroy Was Here."""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graffiti_engine as ge

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Graffiti", "Images")


def finish_char(im, fid, drip_col, rng, max_w=720, max_h=640, aura=None):
    w, h = im.size
    a = im.split()[3]
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if aura is not None:
        am = ge.dilate_mask(a, 18).filter(ImageFilter.GaussianBlur(10))
        out = Image.alpha_composite(out, ge.colorize_mask(am, aura))
    out = Image.alpha_composite(out, im)
    out = ge.add_paint_drips(out, drip_col, rng, count=14, min_len=24, max_len=110, width=5, source_mask=np.asarray(a))
    out = ge.add_spray_splatter(out, drip_col, rng, center_mask=np.asarray(a), count=110, spread=28)
    return ge.trim_and_save(out, os.path.join(OUT, fid + ".png"), max_w, max_h)


def poly_outline(dr, pts, fill, outline=(12, 12, 16, 255), width=12):
    dr.polygon(pts, fill=fill)
    dr.line(list(pts) + [pts[0]], fill=outline, width=width, joint="curve")


def main():
    done = []

    # 1. OUTLAW SKULL IN RED BANDANA
    rng = np.random.default_rng(601)
    im = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Crossed railroad spikes behind skull
    for sgn in (-1, 1):
        pts = [(450 + sgn * (-310), 170), (450 + sgn * (-265), 140), (450 + sgn * 310, 720), (450 + sgn * 280, 750)]
        poly_outline(dr, pts, (155, 162, 174, 255), width=12)
        # Spike head
        hx, hy = 450 + sgn * (-295), 155
        dr.ellipse([hx - 38, hy - 38, hx + 38, hy + 38], fill=(185, 192, 204, 255), outline=(14, 14, 18, 255), width=12)
    # Cranium
    dr.ellipse([240, 145, 660, 565], fill=(244, 238, 224, 255), outline=(14, 14, 18, 255), width=16)
    # Cheekbones & jaw
    poly_outline(dr, [(255, 430), (645, 430), (605, 635), (450, 685), (295, 635)], (236, 228, 212, 255), width=16)
    # Red outlaw bandana over lower face
    poly_outline(dr, [(235, 445), (450, 415), (665, 445), (645, 650), (450, 765), (255, 650)], (208, 28, 36, 255), width=16)
    # Bandana paisley/lines
    for y in (495, 560, 625):
        dr.line([(295, y), (450, y + 32), (605, y)], fill=(250, 232, 215, 210), width=7)
    # Angry eye sockets with glowing orange pupils
    dr.polygon([(295, 310), (420, 345), (400, 415), (305, 405)], fill=(18, 16, 20, 255))
    dr.polygon([(605, 310), (480, 345), (500, 415), (595, 405)], fill=(18, 16, 20, 255))
    dr.ellipse([340, 355, 382, 395], fill=(255, 130, 24, 255))
    dr.ellipse([518, 355, 560, 395], fill=(255, 130, 24, 255))
    # Skull forehead cracks & highlight
    dr.line([(465, 165), (492, 220), (470, 258)], fill=(16, 16, 20, 255), width=8)
    dr.arc([275, 180, 455, 320], 200, 265, fill=(255, 255, 255, 220), width=14)
    done.append(("ch_skull_bandana", finish_char(im, "ch_skull_bandana", (208, 28, 36), rng, aura=(255, 195, 45))))

    # 2. ALL-SEEING WATCHFUL PSYCHEDELIC EYES
    rng = np.random.default_rng(602)
    im = Image.new("RGBA", (1100, 560), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for cx in (320, 780):
        # Heavy shadow lid
        pts = [(cx - 210, 280), (cx - 115, 145), (cx, 120), (cx + 115, 145), (cx + 210, 280), (cx + 115, 415), (cx, 440), (cx - 115, 415)]
        poly_outline(dr, pts, (248, 244, 232, 255), width=18)
        # Bloodshot veins
        for sx in (-1, 1):
            dr.line([(cx + sx * 195, 280), (cx + sx * 145, 255), (cx + sx * 115, 265)], fill=(215, 32, 42, 210), width=5)
            dr.line([(cx + sx * 180, 310), (cx + sx * 135, 305), (cx + sx * 110, 325)], fill=(215, 32, 42, 195), width=4)
        # Psychedelic iris rings
        dr.ellipse([cx - 108, 172, cx + 108, 388], fill=(32, 215, 195, 255), outline=(14, 14, 18, 255), width=12)
        dr.ellipse([cx - 78, 202, cx + 78, 358], fill=(248, 195, 32, 255), outline=(14, 14, 18, 255), width=8)
        dr.ellipse([cx - 46, 234, cx + 46, 326], fill=(16, 14, 22, 255))
        # Glossy white catchlights
        dr.ellipse([cx - 64, 206, cx - 26, 244], fill=(255, 255, 255, 250))
        dr.ellipse([cx + 24, 304, cx + 44, 324], fill=(255, 255, 255, 210))
        # Heavy menacing eyebrows
        brow = [(cx - 215, 185), (cx, 90), (cx + 215, 165), (cx + 195, 120), (cx, 48), (cx - 205, 130)]
        poly_outline(dr, brow, (28, 24, 38, 255), width=10)
    done.append(("ch_watchful_eyes", finish_char(im, "ch_watchful_eyes", (32, 215, 195), rng, max_w=920, max_h=460, aura=(255, 65, 125))))

    # 3. DRIPPING ACID-GREEN SLIME MONSTER (3-EYED)
    rng = np.random.default_rng(603)
    im = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Blobby slime body with dripping tentacles
    blob = [
        (185, 580), (155, 360), (240, 195), (450, 130), (660, 195), (745, 360), (715, 580),
        (670, 740), (610, 625), (545, 770), (475, 640), (415, 760), (345, 635), (275, 755), (225, 630),
    ]
    poly_outline(dr, blob, (118, 238, 42, 255), width=16)
    # Lighter acid slime highlights
    dr.ellipse([235, 195, 365, 275], fill=(198, 255, 95, 210))
    dr.ellipse([545, 225, 635, 295], fill=(198, 255, 95, 180))
    # Three goofy mismatched eyes
    for ex, ey, er in [(305, 345, 66), (455, 275, 54), (605, 355, 62)]:
        dr.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(255, 250, 210, 255), outline=(14, 14, 18, 255), width=13)
        dr.ellipse([ex - er * 0.35, ey - er * 0.35, ex + er * 0.35, ey + er * 0.35], fill=(215, 28, 125, 255))
        dr.ellipse([ex - er * 0.16, ey - er * 0.16, ex + er * 0.16, ey + er * 0.16], fill=(14, 14, 18, 255))
        dr.ellipse([ex - er * 0.45, ey - er * 0.48, ex - er * 0.15, ey - er * 0.18], fill=(255, 255, 255, 250))
    # Wide toothy grin
    dr.chord([245, 420, 655, 635], 0, 180, fill=(92, 18, 52, 255), outline=(14, 14, 18, 255), width=14)
    # Jagged fangs
    for tx in range(285, 615, 56):
        dr.polygon([(tx, 525), (tx + 24, 575), (tx + 46, 525)], fill=(255, 250, 225, 255), outline=(14, 14, 18, 255))
    # Lolling magenta tongue
    dr.ellipse([395, 575, 515, 695], fill=(242, 65, 138, 255), outline=(14, 14, 18, 255), width=12)
    done.append(("ch_slime_monster", finish_char(im, "ch_slime_monster", (118, 238, 42), rng, aura=(155, 42, 235))))

    # 4. RETRO ALIEN & FLYING SAUCER UFO
    rng = np.random.default_rng(604)
    im = Image.new("RGBA", (950, 820), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Tractor beam cone
    dr.polygon([(475, 385), (210, 760), (740, 760)], fill=(95, 255, 175, 105))
    # UFO Saucer hull
    dr.ellipse([130, 245, 820, 445], fill=(168, 178, 195, 255), outline=(14, 14, 20, 255), width=16)
    dr.ellipse([265, 115, 685, 355], fill=(95, 235, 255, 225), outline=(14, 14, 20, 255), width=14)
    # Classic little green alien peeking inside glass dome
    dr.ellipse([395, 165, 555, 305], fill=(98, 235, 65, 255), outline=(14, 14, 18, 255), width=10)
    dr.ellipse([418, 205, 466, 258], fill=(12, 12, 16, 255))
    dr.ellipse([484, 205, 532, 258], fill=(12, 12, 16, 255))
    dr.ellipse([428, 214, 444, 230], fill=(255, 255, 255, 240))
    dr.ellipse([494, 214, 510, 230], fill=(255, 255, 255, 240))
    # Glowing porthole lights around saucer rim
    for i, lx in enumerate([210, 315, 475, 635, 740]):
        col = (255, 225, 45, 255) if i % 2 == 0 else (255, 55, 125, 255)
        dr.ellipse([lx - 26, 332, lx + 26, 384], fill=col, outline=(14, 14, 18, 255), width=8)
    done.append(("ch_alien_ufo", finish_char(im, "ch_alien_ufo", (95, 235, 255), rng, aura=(155, 45, 245))))

    # 5. FIERCE SHARK JAW NOSE ART (Iconic on freight cars & loco sides!)
    rng = np.random.default_rng(605)
    im = Image.new("RGBA", (1200, 560), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Fierce angry eye above mouth
    dr.polygon([(780, 75), (965, 130), (920, 215), (760, 175)], fill=(255, 255, 255, 255), outline=(14, 14, 18, 255))
    dr.line([(780, 75), (965, 130), (920, 215), (760, 175), (780, 75)], fill=(14, 14, 18, 255), width=14)
    dr.ellipse([835, 118, 912, 195], fill=(242, 188, 24, 255), outline=(14, 14, 18, 255), width=8)
    dr.ellipse([860, 140, 892, 176], fill=(14, 14, 18, 255))
    # Wide snarling crimson mouth
    mouth = [(110, 265), (360, 195), (740, 185), (1080, 295), (860, 475), (420, 495), (160, 395)]
    poly_outline(dr, mouth, (205, 24, 34, 255), width=18)
    # Razor-sharp white upper & lower teeth
    for x in range(185, 960, 88):
        dr.polygon([(x, 222), (x + 42, 345), (x + 84, 215)], fill=(250, 250, 245, 255), outline=(14, 14, 18, 255))
        dr.line([(x, 222), (x + 42, 345), (x + 84, 215)], fill=(14, 14, 18, 255), width=10)
    for x in range(225, 890, 92):
        dr.polygon([(x, 468), (x + 44, 355), (x + 88, 462)], fill=(250, 250, 245, 255), outline=(14, 14, 18, 255))
        dr.line([(x, 468), (x + 44, 355), (x + 88, 462)], fill=(14, 14, 18, 255), width=10)
    done.append(("ch_shark_jaw", finish_char(im, "ch_shark_jaw", (205, 24, 34), rng, max_w=960, max_h=450)))

    # 6. GHOST CONDUCTOR WITH GLOWING GREEN LANTERN
    rng = np.random.default_rng(606)
    im = Image.new("RGBA", (860, 900), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Spectral ghost body
    ghost = [(230, 740), (205, 420), (275, 235), (430, 180), (585, 235), (655, 420), (630, 740), (545, 670), (470, 775), (390, 670), (315, 765)]
    poly_outline(dr, ghost, (218, 248, 245, 240), width=15)
    # Striped railroad engineer cap
    poly_outline(dr, [(265, 245), (315, 115), (545, 115), (595, 245)], (42, 78, 152, 255), width=14)
    for sx in range(320, 540, 36):
        dr.line([(sx, 122), (sx - 18, 240)], fill=(235, 242, 250, 225), width=10)
    poly_outline(dr, [(240, 235), (640, 235), (675, 285), (270, 275)], (22, 34, 62, 255), width=12)
    # Glowing eyes & spooky grin
    dr.ellipse([330, 315, 395, 385], fill=(16, 18, 24, 255))
    dr.ellipse([465, 315, 530, 385], fill=(16, 18, 24, 255))
    dr.ellipse([350, 338, 376, 364], fill=(95, 255, 115, 255))
    dr.ellipse([485, 338, 511, 364], fill=(95, 255, 115, 255))
    dr.arc([350, 405, 510, 495], 10, 170, fill=(16, 18, 24, 255), width=14)
    # Glowing green railroad lantern held out to right
    dr.ellipse([595, 385, 815, 605], fill=(85, 255, 95, 95))
    dr.rectangle([655, 440, 755, 555], fill=(145, 255, 120, 255), outline=(18, 22, 18, 255), width=12)
    dr.rectangle([640, 420, 770, 448], fill=(55, 60, 68, 255), outline=(14, 14, 18, 255), width=10)
    dr.rectangle([640, 550, 770, 578], fill=(55, 60, 68, 255), outline=(14, 14, 18, 255), width=10)
    dr.arc([665, 365, 745, 440], 180, 360, fill=(18, 18, 22, 255), width=10)
    done.append(("ch_ghost_conductor", finish_char(im, "ch_ghost_conductor", (95, 255, 115), rng, aura=(65, 225, 215))))

    # 7. YARD CROW / RAVEN
    rng = np.random.default_rng(607)
    im = Image.new("RGBA", (920, 820), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Bold stylized street-art crow silhouette in glossy midnight blue-black
    body = [(210, 650), (310, 455), (385, 285), (495, 200), (615, 215), (655, 290), (595, 415), (490, 565), (305, 695)]
    poly_outline(dr, body, (26, 32, 54, 255), width=16)
    # Wing feathers with electric cobalt highlights
    wing = [(355, 400), (540, 320), (570, 470), (410, 580), (265, 640)]
    poly_outline(dr, wing, (42, 78, 168, 255), width=12)
    # Sharp golden beak
    poly_outline(dr, [(615, 232), (790, 275), (630, 315)], (248, 192, 34, 255), width=13)
    # Fierce white eye with red iris
    dr.ellipse([525, 235, 585, 295], fill=(255, 255, 255, 255), outline=(12, 12, 16, 255), width=10)
    dr.ellipse([545, 252, 572, 279], fill=(225, 32, 38, 255))
    # Perched bar / rail
    poly_outline(dr, [(180, 680), (740, 680), (725, 735), (195, 735)], (175, 78, 42, 255), width=12)
    done.append(("ch_yard_crow", finish_char(im, "ch_yard_crow", (42, 145, 245), rng, aura=(248, 192, 34))))

    # 8. CROWNED SPRAY RAT HOLDING A RATTLE CAN
    rng = np.random.default_rng(608)
    im = Image.new("RGBA", (920, 860), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Curled tail
    tail = ge.eval_bezier((250, 620), (85, 680), (95, 430), (205, 470), 26)
    ge.draw_flare_stroke(dr, tail, 26, 12, (16, 14, 18, 255))
    ge.draw_flare_stroke(dr, tail, 16, 6, (235, 138, 155, 255))
    # Plump rat body & ears
    dr.ellipse([235, 365, 595, 725], fill=(132, 138, 148, 255), outline=(14, 14, 18, 255), width=16)
    dr.ellipse([335, 185, 465, 315], fill=(142, 148, 158, 255), outline=(14, 14, 18, 255), width=14)
    dr.ellipse([362, 212, 438, 288], fill=(238, 138, 155, 255))
    dr.ellipse([495, 185, 625, 315], fill=(142, 148, 158, 255), outline=(14, 14, 18, 255), width=14)
    dr.ellipse([522, 212, 598, 288], fill=(238, 138, 155, 255))
    # Snout
    poly_outline(dr, [(360, 295), (645, 325), (725, 415), (615, 475), (370, 440)], (152, 158, 168, 255), width=14)
    dr.ellipse([692, 385, 748, 438], fill=(242, 85, 118, 255), outline=(14, 14, 18, 255), width=10)
    # Mischievous eye
    dr.ellipse([515, 320, 575, 380], fill=(255, 245, 90, 255), outline=(14, 14, 18, 255), width=10)
    dr.ellipse([540, 338, 562, 362], fill=(14, 14, 18, 255))
    # Gold crown between ears
    poly_outline(dr, [(415, 225), (400, 125), (455, 175), (485, 105), (515, 175), (565, 125), (550, 225)], (255, 205, 32, 255), width=12)
    # Spray paint can in paw!
    poly_outline(dr, [(610, 505), (710, 505), (710, 725), (610, 725)], (235, 42, 46, 255), width=12)
    poly_outline(dr, [(622, 468), (698, 468), (710, 505), (610, 505)], (215, 220, 228, 255), width=10)
    dr.rectangle([645, 442, 675, 468], fill=(248, 248, 245, 255), outline=(14, 14, 18, 255), width=6)
    # Spray mist puff out of nozzle
    dr.polygon([(678, 452), (835, 385), (835, 520)], fill=(65, 235, 255, 155))
    done.append(("ch_spray_rat", finish_char(im, "ch_spray_rat", (235, 42, 46), rng, aura=(65, 235, 255))))

    # 9. GAS MASK GRAFFITI WRITER
    rng = np.random.default_rng(609)
    im = Image.new("RGBA", (880, 880), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Hoodie silhouette
    poly_outline(dr, [(185, 760), (220, 260), (330, 120), (550, 120), (660, 260), (695, 760)], (46, 48, 58, 255), width=16)
    # Inner face shadow
    dr.ellipse([275, 195, 605, 605], fill=(18, 18, 24, 255))
    # Giant glowing goggle lenses
    dr.ellipse([295, 290, 435, 420], fill=(255, 215, 32, 255), outline=(12, 12, 16, 255), width=14)
    dr.ellipse([445, 290, 585, 420], fill=(255, 215, 32, 255), outline=(12, 12, 16, 255), width=14)
    dr.line([(322, 335), (382, 315)], fill=(255, 255, 255, 235), width=12)
    dr.line([(472, 335), (532, 315)], fill=(255, 255, 255, 235), width=12)
    # Dual-filter respirator snout
    poly_outline(dr, [(365, 435), (515, 435), (535, 615), (345, 615)], (118, 126, 138, 255), width=14)
    dr.ellipse([245, 485, 375, 615], fill=(85, 92, 102, 255), outline=(12, 12, 16, 255), width=14)
    dr.ellipse([505, 485, 635, 615], fill=(85, 92, 102, 255), outline=(12, 12, 16, 255), width=14)
    dr.ellipse([278, 518, 342, 582], fill=(242, 95, 24, 255))
    dr.ellipse([538, 518, 602, 582], fill=(242, 95, 24, 255))
    done.append(("ch_gas_mask", finish_char(im, "ch_gas_mask", (242, 95, 24), rng, aura=(95, 255, 85))))

    # 10. NEON CYBER SKULL WITH CHROME VISOR
    rng = np.random.default_rng(610)
    im = Image.new("RGBA", (880, 880), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse([230, 145, 650, 560], fill=(245, 248, 255, 255), outline=(14, 14, 22, 255), width=16)
    poly_outline(dr, [(285, 490), (595, 490), (565, 705), (315, 705)], (232, 238, 250, 255), width=16)
    # Neon magenta/cyan sleek cyberpunk visor
    poly_outline(dr, [(205, 305), (675, 305), (640, 440), (450, 410), (240, 440)], (255, 35, 168, 255), width=14)
    dr.polygon([(245, 330), (635, 330), (610, 382), (270, 382)], fill=(65, 242, 255, 235))
    # Nose cavity & teeth grill
    dr.polygon([(440, 455), (412, 520), (468, 520)], fill=(18, 16, 26, 255))
    for tx in range(340, 545, 40):
        dr.line([(tx, 565), (tx, 695)], fill=(16, 16, 24, 255), width=10)
    dr.line([(318, 628), (562, 628)], fill=(16, 16, 24, 255), width=10)
    done.append(("ch_cyber_skull", finish_char(im, "ch_cyber_skull", (65, 242, 255), rng, aura=(255, 35, 168))))

    # 11. WILD BLACK ALLEY CAT (ARCHED BACK)
    rng = np.random.default_rng(611)
    im = Image.new("RGBA", (1020, 760), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Arched spiky body
    body = [(210, 650), (245, 360), (380, 195), (540, 195), (660, 325), (710, 650), (615, 650), (585, 445), (345, 445), (305, 650)]
    poly_outline(dr, body, (22, 22, 28, 255), outline=(245, 245, 240, 255), width=10)
    # Head & pointed ears on right
    dr.ellipse([595, 235, 795, 425], fill=(22, 22, 28, 255), outline=(245, 245, 240, 255), width=10)
    poly_outline(dr, [(615, 270), (595, 140), (690, 240)], (22, 22, 28, 255), outline=(245, 245, 240, 255), width=10)
    poly_outline(dr, [(715, 240), (805, 145), (785, 275)], (22, 22, 28, 255), outline=(245, 245, 240, 255), width=10)
    # Wild glowing neon yellow eyes
    dr.polygon([(632, 305), (690, 325), (648, 358)], fill=(255, 232, 35, 255))
    dr.polygon([(762, 305), (706, 325), (748, 358)], fill=(255, 232, 35, 255))
    # Upright lightning tail
    tail = ge.eval_bezier((255, 415), (145, 320), (195, 120), (115, 100), 22)
    ge.draw_flare_stroke(dr, tail, 36, 18, (245, 245, 240, 255))
    ge.draw_flare_stroke(dr, tail, 24, 10, (22, 22, 28, 255))
    done.append(("ch_alley_cat", finish_char(im, "ch_alley_cat", (255, 232, 35), rng, max_w=860, max_h=620, aura=(255, 105, 24))))

    # 12. HOWLING DESERT COYOTE & CRIMSON SUNBURST
    rng = np.random.default_rng(612)
    im = Image.new("RGBA", (920, 860), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Crimson sun disk with stylized gold ring & desert mesa horizon
    dr.ellipse([155, 105, 765, 715], fill=(215, 48, 36, 255), outline=(255, 208, 52, 255), width=18)
    # Stylized howling wolf/coyote profile (head tilted back howling at sky, pointed ears, open jaw, shaggy chest)
    coyote = [
        (235, 710), (275, 585), (320, 485), (365, 385),  # back rising to neck
        (345, 285), (392, 325),                          # back pointed ear
        (415, 235), (448, 298),                          # front pointed ear
        (555, 165), (582, 190),                          # upper howling muzzle
        (518, 272),                                      # open howling mouth corner
        (592, 232), (602, 258), (508, 338),              # lower jaw
        (542, 405), (518, 435), (562, 495),              # shaggy chest tufts
        (542, 555), (615, 655), (660, 710),              # front chest to base
    ]
    poly_outline(dr, coyote, (20, 18, 24, 255), outline=(255, 242, 210, 255), width=10)
    # Little moon & stars
    ge.draw_sparkle(dr, 655, 210, 32, (255, 245, 190, 255))
    ge.draw_sparkle(dr, 255, 245, 24, (255, 245, 190, 255))
    done.append(("ch_coyote_sun", finish_char(im, "ch_coyote_sun", (215, 48, 36), rng, aura=(255, 185, 45))))

    # 13. RETRO TIN ROBOT WITH LANTERN
    rng = np.random.default_rng(613)
    im = Image.new("RGBA", (860, 900), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Antenna
    dr.line([(430, 95), (430, 215)], fill=(18, 18, 22, 255), width=14)
    dr.ellipse([398, 65, 462, 128], fill=(245, 48, 42, 255), outline=(14, 14, 18, 255), width=10)
    # Boxy steel head
    dr.rounded_rectangle([265, 205, 595, 445], radius=24, fill=(142, 178, 198, 255), outline=(14, 14, 18, 255), width=16)
    # Glowing eyes
    dr.ellipse([315, 268, 405, 358], fill=(255, 228, 42, 255), outline=(14, 14, 18, 255), width=12)
    dr.ellipse([455, 268, 545, 358], fill=(255, 228, 42, 255), outline=(14, 14, 18, 255), width=12)
    # Mouth grill
    dr.rectangle([330, 382, 530, 422], fill=(245, 245, 238, 255), outline=(14, 14, 18, 255), width=10)
    for gx in range(365, 515, 34):
        dr.line([(gx, 382), (gx, 422)], fill=(14, 14, 18, 255), width=8)
    # Torso chest with gauge & bolts
    dr.rounded_rectangle([235, 465, 625, 765], radius=24, fill=(188, 196, 206, 255), outline=(14, 14, 18, 255), width=16)
    dr.rectangle([305, 525, 555, 665], fill=(42, 52, 66, 255), outline=(14, 14, 18, 255), width=10)
    dr.ellipse([335, 555, 415, 635], fill=(245, 72, 48, 255), outline=(245, 245, 240, 255), width=6)
    dr.ellipse([445, 555, 525, 635], fill=(75, 235, 125, 255), outline=(245, 245, 240, 255), width=6)
    done.append(("ch_tin_robot", finish_char(im, "ch_tin_robot", (95, 195, 235), rng, aura=(255, 195, 42))))

    # 14. ICONIC 1940s-50s "KILROY WAS HERE" (Chalk/Paint Folk Classic!)
    rng = np.random.default_rng(614)
    arr = np.zeros((620, 980, 4), dtype=np.uint8)
    wcol = (248, 246, 236)
    # Horizontal wall line
    ge.draw_chalk_polyline(arr, [(90, 330), (890, 330)], width=12, color=wcol, rng=rng)
    # Bald head dome peeking over wall
    ge.draw_chalk_ellipse(arr, 490, 330, 125, 120, width=11, color=wcol, rng=rng, a0=math.pi, a1=2 * math.pi)
    # Three little hairs on top
    for hx, dx in [(470, -15), (490, 0), (510, 15)]:
        ge.draw_chalk_polyline(arr, [(hx, 212), (hx + dx, 175)], width=7, color=wcol, rng=rng)
    # Eyes peering over
    ge.draw_chalk_ellipse(arr, 445, 278, 22, 26, width=9, color=wcol, rng=rng)
    ge.draw_chalk_ellipse(arr, 535, 278, 22, 26, width=9, color=wcol, rng=rng)
    ge.draw_chalk_ellipse(arr, 448, 282, 7, 7, width=8, color=wcol, rng=rng)
    ge.draw_chalk_ellipse(arr, 538, 282, 7, 7, width=8, color=wcol, rng=rng)
    # Iconic big drooping nose hanging over the wall!
    nose = ge.eval_bezier((472, 295), (445, 385), (465, 445), (492, 442), 20) + ge.eval_bezier((492, 442), (528, 440), (536, 375), (510, 295), 20)
    ge.draw_chalk_polyline(arr, nose, width=11, color=wcol, rng=rng)
    # Fingers gripping the wall on both sides
    for fx0 in (245, 655):
        for k in range(3):
            ge.draw_chalk_ellipse(arr, fx0 + k * 34, 332, 16, 26, width=9, color=wcol, rng=rng)
    # Hand-chalked text "KILROY WAS HERE" below
    txt = ge.render_handstyle_lines(["KILROY WAS HERE"], color=wcol, shadow_color=None, style="chalk", add_underline=False, seed=614)
    txt = txt.resize((740, int(740 * txt.height / txt.width)), Image.Resampling.LANCZOS)
    kilroy = Image.fromarray(arr, "RGBA")
    kilroy.alpha_composite(txt, (120, 445))
    done.append(("ch_kilroy", ge.trim_and_save(kilroy, os.path.join(OUT, "ch_kilroy.png"), 760, 520)))

    print(f"Generated {len(done)} character overlays.")


if __name__ == "__main__":
    main()
