#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded sofa cushion, total innocence.

Draws one editorial cartoon with Pillow shapes only (no assets, no network)
and writes it to /output/entry.png (1024x1024, well under 1 MiB).
Rendered at 2x and downscaled so the ink lines stay smooth.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W = H = 1024               # final size
INK = (58, 38, 28)         # warm brown-black outline
WALL = (246, 231, 199)
WALL_SHADE = (238, 217, 178)
FLOOR = (190, 132, 84)
FLOOR_LINE = (164, 108, 64)
RUG = (176, 74, 62)
RUG_RING = (222, 164, 110)
SOFA = (38, 116, 118)      # deep teal
SOFA_DARK = (27, 88, 92)
SOFA_LIGHT = (58, 142, 142)
CUSHION = (224, 122, 74)   # burnt orange side cushions
CUSHION_DARK = (196, 98, 56)
FLUFF = (255, 253, 248)
FLUFF_SHADE = (226, 232, 238)
GOLD = (232, 168, 76)      # golden retriever coat
GOLD_DARK = (199, 128, 48)
GOLD_DEEP = (170, 102, 36)
CREAM = (252, 230, 188)
NOSE = (46, 32, 30)
PINK = (238, 150, 140)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(points):
    return [(sc(x), sc(y)) for x, y in points]


def ellipse(d, x0, y0, x1, y1, fill, outline=INK, width=5):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=sc(width) if outline else 1)


def rrect(d, x0, y0, x1, y1, r, fill, outline=INK, width=5):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=sc(width) if outline else 1)


def poly(d, points, fill, outline=INK, width=5):
    d.polygon(pts(points), fill=fill)
    if outline:
        d.line(pts(points + [points[0]]), fill=outline,
               width=sc(width), joint="curve")


def line(d, points, fill=INK, width=5):
    d.line(pts(points), fill=fill, width=sc(width), joint="curve")


def arc(d, x0, y0, x1, y1, a0, a1, fill=INK, width=5):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=sc(width))


def fluff_ball(d, cx, cy, r, rng, outline=True):
    """One cloud-like puff of cushion stuffing: overlapping lobes, soft shade."""
    lobes = 7
    for i in range(lobes):
        ang = 2 * math.pi * i / lobes + rng.uniform(-0.25, 0.25)
        lx = cx + math.cos(ang) * r * 0.52
        ly = cy + math.sin(ang) * r * 0.42
        lr = r * rng.uniform(0.42, 0.58)
        ellipse(d, lx - lr, ly - lr * 0.85, lx + lr, ly + lr * 0.85,
                FLUFF, outline=INK if outline else None, width=4)
    ellipse(d, cx - r * 0.62, cy - r * 0.55, cx + r * 0.62, cy + r * 0.55,
            FLUFF, outline=None)
    # a couple of inner curls so it reads as stuffing, not snow
    for _ in range(2):
        ox = rng.uniform(-0.35, 0.35) * r
        oy = rng.uniform(-0.25, 0.25) * r
        arc(d, cx + ox - r * 0.22, cy + oy - r * 0.16,
            cx + ox + r * 0.22, cy + oy + r * 0.16,
            rng.uniform(0, 120), rng.uniform(180, 320),
            fill=FLUFF_SHADE, width=4)


def burst_star(d, cx, cy, r, fill=(250, 196, 74)):
    """Little editorial 'pop' starburst behind a flying puff."""
    points = []
    for i in range(16):
        ang = math.pi * i / 8
        rad = r if i % 2 == 0 else r * 0.45
        points.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    poly(d, points, fill, outline=INK, width=3)


def draw_room(d, rng):
    # wall with a soft vignette band and wainscot line
    d.rectangle(box(0, 0, W, 800), fill=WALL)
    d.rectangle(box(0, 0, W, 90), fill=WALL_SHADE)
    line(d, [(0, 792), (W, 792)], fill=(206, 178, 132), width=6)
    # floor boards
    d.rectangle(box(0, 800, W, H), fill=FLOOR)
    for y in (845, 895, 950):
        line(d, [(0, y), (W, y)], fill=FLOOR_LINE, width=4)
    for x in (140, 420, 700, 920):
        line(d, [(x, 800), (x - 60, H)], fill=FLOOR_LINE, width=3)
    # rug under the sofa, already collecting fluff
    ellipse(d, 60, 812, 964, 992, RUG, width=6)
    ellipse(d, 110, 832, 914, 972, None, outline=RUG_RING, width=7)
    ellipse(d, 175, 852, 849, 952, None, outline=RUG_RING, width=5)
    # a picture frame knocked crooked by the blast (collateral damage)
    frame = Image.new("RGBA", (sc(210), sc(260)), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    rrect(fd, 4, 4, 206, 256, 8, (250, 244, 224), width=6)
    rrect(fd, 22, 22, 188, 238, 4, (150, 196, 205), width=4)
    ellipse(fd, 60, 70, 150, 160, GOLD, width=5)          # ancestor portrait
    ellipse(fd, 42, 78, 78, 168, GOLD_DEEP, width=4)
    ellipse(fd, 132, 78, 168, 168, GOLD_DEEP, width=4)
    ellipse(fd, 88, 118, 122, 148, CREAM, width=4)
    ellipse(fd, 97, 122, 113, 136, NOSE, outline=None)
    ellipse(fd, 78, 96, 90, 108, NOSE, outline=None)
    ellipse(fd, 120, 96, 132, 108, NOSE, outline=None)
    frame = frame.rotate(11, resample=Image.BICUBIC, expand=True)
    return frame


def draw_sofa(d, rng):
    # backrest
    rrect(d, 96, 372, 928, 700, 64, SOFA, width=7)
    rrect(d, 126, 398, 898, 676, 48, SOFA_LIGHT, outline=None)
    # back cushions: two survivors, centre one burst open
    rrect(d, 150, 420, 372, 640, 36, SOFA, width=6)
    rrect(d, 652, 420, 874, 640, 36, SOFA, width=6)
    for cx in (261, 763):  # button tufts on the intact cushions
        for cy in (485, 565):
            ellipse(d, cx - 13, cy - 13, cx + 13, cy + 13,
                    SOFA_DARK, width=4)
    # the exploded centre back cushion: torn shell behind the dog
    poly(d, [(386, 640), (392, 452), (452, 500), (512, 428), (572, 500),
             (632, 452), (638, 640)], SOFA_DARK, width=6)
    # seat base
    rrect(d, 120, 640, 904, 806, 40, SOFA, width=7)
    rrect(d, 120, 640, 904, 692, 34, SOFA_LIGHT, outline=None)
    # intact seat cushions left and right, centre one gone to fluff
    rrect(d, 168, 618, 388, 716, 30, CUSHION, width=6)
    rrect(d, 636, 618, 856, 716, 30, CUSHION, width=6)
    for x0 in (168, 636):  # dotted pattern on the survivors
        for i in range(4):
            for j in range(2):
                cx = x0 + 42 + i * 52
                cy = 648 + j * 40
                ellipse(d, cx - 7, cy - 7, cx + 7, cy + 7,
                        CUSHION_DARK, outline=None)
    # arms, big and round
    rrect(d, 52, 478, 216, 796, 70, SOFA, width=7)
    rrect(d, 808, 478, 972, 796, 70, SOFA, width=7)
    ellipse(d, 66, 486, 202, 590, SOFA_LIGHT, width=5)
    ellipse(d, 822, 486, 958, 590, SOFA_LIGHT, width=5)
    # stubby wooden legs
    for x in (150, 838):
        poly(d, [(x, 800), (x + 36, 800), (x + 28, 852), (x + 8, 852)],
             (122, 76, 44), width=5)
    # torn fabric flaps peeling off the burst centre seat cushion
    poly(d, [(398, 700), (452, 618), (478, 676), (440, 724), (404, 730)],
         SOFA_DARK, width=5)
    poly(d, [(626, 700), (572, 618), (546, 676), (584, 724), (620, 730)],
         SOFA_DARK, width=5)
    poly(d, [(452, 736), (512, 676), (572, 736), (512, 762)],
         CUSHION_DARK, width=5)
    # ripped seam stitching, dashed, along the tear
    for i in range(7):
        x = 420 + i * 30
        y = 712 - abs(i - 3) * 9
        line(d, [(x, y), (x + 15, y - 6)], fill=(250, 240, 210), width=5)


def draw_dog(d, rng):
    """The accused: planted squarely in the crater, radiating innocence."""
    cx = 512
    # tail curled round the side: one thick outlined stroke along a curve
    tail_pts = []
    for i in range(13):
        t = i / 12
        tail_pts.append((648 + 148 * t,
                         694 - 72 * math.sin(t * math.pi * 0.82)))
    line(d, tail_pts, fill=INK, width=76)
    line(d, tail_pts, fill=GOLD, width=62)
    ellipse(d, 758, 604, 832, 670, GOLD, width=6)  # feathery tip
    # haunches spread wide, sitting like he owns the crater (he does)
    ellipse(d, 352, 596, 512, 770, GOLD, width=7)
    ellipse(d, 512, 596, 672, 770, GOLD, width=7)
    ellipse(d, 386, 660, 486, 756, GOLD_DARK, outline=None)
    ellipse(d, 538, 660, 638, 756, GOLD_DARK, outline=None)
    # hind paws poking out sideways, toes splayed
    for px, flip in ((356, -1), (668, 1)):
        ellipse(d, px - 58, 724, px + 58, 782, GOLD, width=6)
        for t in (-30, 0, 30):
            line(d, [(px + t, 736), (px + t + flip * 4, 764)],
                 fill=GOLD_DEEP, width=4)
    # chest and torso, upright and proud
    poly(d, [(420, 740), (428, 470), (468, 404), (556, 404),
             (596, 470), (604, 740)], GOLD, width=7)
    poly(d, [(462, 740), (470, 500), (492, 440), (532, 440),
             (554, 500), (562, 740)], CREAM, outline=None)
    for i in range(3):  # chest feathering
        y = 540 + i * 52
        arc(d, 478, y, 546, y + 56, 20, 160, fill=GOLD_DARK, width=4)
    # front legs ramrod straight, paws planted in the fluff
    for lx in (446, 578):
        rrect(d, lx - 34, 556, lx + 34, 752, 30, GOLD, width=6)
        ellipse(d, lx - 46, 724, lx + 46, 780, GOLD, width=6)
        for t in (-22, 0, 22):
            line(d, [(lx + t, 738), (lx + t, 766)], fill=GOLD_DEEP, width=4)
    # ears: long, floppy, darker gold, framing the face
    poly(d, [(424, 232), (360, 278), (352, 408), (388, 466),
             (440, 446), (448, 316)], GOLD_DEEP, width=6)
    poly(d, [(600, 232), (664, 278), (672, 408), (636, 466),
             (584, 446), (576, 316)], GOLD_DEEP, width=6)
    for side in (-1, 1):  # ear feather strokes, kept inside the ear
        for i in range(3):
            x = cx + side * (112 + i * 13)
            line(d, [(x, 322 + i * 30), (x + side * 10, 378 + i * 26)],
                 fill=(140, 84, 30), width=4)
    # head: big, round, unbothered
    ellipse(d, 388, 196, 636, 452, GOLD, width=7)
    ellipse(d, 430, 216, 594, 300, (244, 190, 104), outline=None)
    # muzzle
    ellipse(d, 436, 338, 588, 452, CREAM, width=6)
    ellipse(d, 474, 330, 550, 384, NOSE, width=5)
    ellipse(d, 492, 340, 520, 356, (120, 96, 92), outline=None)
    line(d, [(512, 384), (512, 406)], width=5)
    # the smug little denial smile, one corner lifted in a smirk
    arc(d, 468, 390, 556, 440, 32, 148, width=6)
    # cheeks, faintly pink with virtue
    ellipse(d, 404, 352, 462, 398, PINK, outline=None)
    ellipse(d, 562, 352, 620, 398, PINK, outline=None)
    # eyes: half-lidded, gazing serenely off to the side. Who, me?
    for ex in (462, 562):
        ellipse(d, ex - 30, 288, ex + 30, 344, (255, 252, 244), width=5)
        ellipse(d, ex + 2, 300, ex + 30, 334, NOSE, outline=None)
        ellipse(d, ex + 14, 304, ex + 24, 316, (255, 255, 255), outline=None)
        # heavy calm eyelid across the top third
        poly(d, [(ex - 32, 306), (ex + 32, 300), (ex + 30, 284),
                 (ex - 30, 284)], GOLD, outline=None)
        line(d, [(ex - 32, 306), (ex + 32, 300)], width=6)
    # brows raised in wounded innocence
    arc(d, 424, 244, 502, 292, 195, 335, width=7)
    arc(d, 522, 244, 600, 292, 205, 345, width=7)
    # one incriminating puff of stuffing perched on his head like a hat
    fluff_ball(d, 512, 196, 46, rng)
    # and a smaller one stuck to his ear. He has not noticed. Allegedly.
    fluff_ball(d, 640, 330, 30, rng)
    # a tilted halo, because he is an angel and this is all a misunderstanding
    halo = Image.new("RGBA", (sc(300), sc(110)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse(box(28, 26, 272, 84), outline=(240, 178, 44), width=sc(13))
    hd.ellipse(box(28, 26, 272, 84), outline=(255, 222, 120), width=sc(5))
    halo = halo.rotate(9, resample=Image.BICUBIC, expand=True)
    return halo


def draw_fluff_field(d, rng):
    """Stuffing everywhere: crater mound, airborne puffs, drifts on the rug."""
    # the crater mound he is enthroned on (behind and beside him)
    for cx, cy, r in ((384, 664, 80), (640, 664, 80), (330, 606, 62),
                      (694, 606, 62), (404, 744, 62), (620, 744, 62)):
        fluff_ball(d, cx, cy, r, rng)
    for i in range(5):  # burst seam stitching across the front rim
        x = 452 + i * 30
        line(d, [(x, 770), (x + 16, 762)], fill=(250, 240, 210), width=5)
    # airborne puffs with pop-stars, still settling from the explosion
    for cx, cy, r in ((238, 300, 44), (788, 272, 52), (150, 448, 36),
                      (876, 430, 40), (330, 168, 34), (706, 150, 38),
                      (512, 96, 30), (96, 640, 34), (928, 620, 36)):
        burst_star(d, cx, cy, r * 1.55)
        fluff_ball(d, cx, cy, r, rng)
    # loose single feathers of stuffing drifting down
    for _ in range(46):
        x = rng.uniform(50, 974)
        y = rng.uniform(60, 760)
        if 360 < x < 664 and 180 < y < 780:
            continue  # keep the dog himself clear of stray dots
        r = rng.uniform(7, 16)
        ellipse(d, x - r, y - r * 0.7, x + r, y + r * 0.7,
                FLUFF, width=3)
    # drifts piled on the rug and floor
    for cx, cy, r in ((196, 856, 58), (828, 856, 58), (330, 906, 46),
                      (700, 908, 48), (512, 878, 40), (110, 928, 38),
                      (918, 930, 40)):
        fluff_ball(d, cx, cy, r, rng)
    # a trail of paw prints in the fluff leading away from the sofa.
    # The trail, mysteriously, is his size.
    for i, (px, py) in enumerate(((430, 838), (478, 872), (540, 850),
                                  (592, 884))):
        ellipse(d, px - 20, py - 14, px + 20, py + 16,
                (250, 244, 230), width=3)
        for t in (-16, 0, 16):
            ellipse(d, px + t - 7, py - 30, px + t + 7, py - 14,
                    (250, 244, 230), width=3)


def caption(d):
    # cream caption band along the bottom, like a newspaper cartoon
    d.rectangle(box(0, 928, W, H), fill=(250, 243, 226))
    line(d, [(0, 928), (W, 928)], fill=INK, width=5)
    text = "\u201cIt was already like that.\u201d"
    font = None
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
                 "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"):
        if os.path.exists(path):
            font = ImageFont.truetype(path, sc(58))
            break
    if font is None:
        try:
            font = ImageFont.load_default(size=sc(58))
        except TypeError:
            font = ImageFont.load_default()
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    x = (sc(W) - tw) / 2 - bbox[0]
    y = sc(948) - bbox[1]
    d.text((x + sc(3), y + sc(3)), text, font=font, fill=(206, 178, 132))
    d.text((x, y), text, font=font, fill=(52, 34, 24))


def main():
    rng = random.Random(20261215)
    img = Image.new("RGB", (sc(W), sc(H)), WALL)
    d = ImageDraw.Draw(img, "RGBA")
    frame = draw_room(d, rng)
    img.paste(frame, (sc(96), sc(66)), frame)
    d = ImageDraw.Draw(img, "RGBA")
    draw_sofa(d, rng)
    # back half of the crater, then the dog enthroned in it
    for cx, cy, r in ((512, 640, 120), (408, 600, 80), (616, 600, 80)):
        fluff_ball(d, cx, cy, r, rng)
    halo = draw_dog(d, rng)
    img.paste(halo, (sc(362), sc(74)), halo)
    d = ImageDraw.Draw(img, "RGBA")
    draw_fluff_field(d, rng)
    caption(d)
    img = img.resize((W, H), Image.LANCZOS)
    out = "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out, "PNG", optimize=True)
    except OSError:
        img.save("entry.png", "PNG", optimize=True)


if __name__ == "__main__":
    main()
