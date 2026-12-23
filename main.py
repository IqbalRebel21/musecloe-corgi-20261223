#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

One original 1024x1024 illustration drawn programmatically with Pillow:
a cheerful corgi in a tiny spacesuit floats beside a round station window
over Earth while weightless ramen escapes its cup.  The comedy: one noodle
strand has looped into a heart on its way to the corgi's mouth, another is
stuck to the outside of the helmet glass, broth bubbles drift like tiny
planets, and the chopsticks are chasing a runaway bundle of noodles.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor, downscaled at the end
W = H = 1024
rng = random.Random(20261223)

# palette -----------------------------------------------------------------
INK = (43, 32, 48)
WALL_TOP = (24, 38, 66)
WALL_BOT = (13, 20, 42)
PANEL = (38, 58, 92)
PANEL_LINE = (58, 84, 122)
METAL = (168, 182, 200)
METAL_D = (104, 120, 144)
SPACE = (7, 12, 34)
EARTH = (42, 116, 208)
EARTH_D = (24, 74, 164)
LAND = (74, 176, 110)
LAND_D = (46, 140, 92)
SAND = (226, 196, 128)
CLOUD = (255, 255, 255)
SUIT = (248, 246, 240)
SUIT_SH = (206, 214, 228)
SUIT_D = (160, 172, 194)
ORANGE = (238, 122, 44)
ORANGE_D = (196, 84, 26)
FUR = (232, 150, 74)
FUR_D = (198, 110, 46)
CREAM = (255, 244, 224)
PINK = (248, 160, 168)
PINK_D = (224, 110, 126)
NOODLE = (250, 206, 110)
NOODLE_D = (226, 168, 66)
BROTH = (244, 164, 64)
CUP_RED = (216, 54, 52)
CUP_RED_D = (168, 34, 40)
WOOD = (146, 92, 50)
WOOD_D = (110, 64, 34)
TEAL = (64, 196, 196)


def sc(v):
    return v * S


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def bez(p0, p1, p2, p3, n=48):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def catmull(seq, closed=False, per=10):
    p = list(seq)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(per):
            t = j / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    out.append(p[0] if closed else p[-1])
    return out


def line(d, seq, fill, width):
    """Thick polyline with round joints and caps."""
    seq = pts(seq)
    w = max(1, int(width * S))
    if len(seq) > 1:
        d.line(seq, fill=fill, width=w, joint="curve")
    r = w / 2
    for x, y in (seq[0], seq[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def blob(d, seq, fill, outline=None, width=0):
    poly = pts(catmull(seq, closed=True))
    d.polygon(poly, fill=fill)
    if outline:
        line(d, catmull(seq, closed=True), outline, width)


def ell(d, cx, cy, rx, ry, fill=None, outline=None, width=1):
    box = [sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)]
    d.ellipse(box, fill=fill, outline=outline,
              width=max(1, int(width * S)) if outline else 1)


def rot_ell(base, cx, cy, rx, ry, angle, fill, outline=None, width=0):
    """Ellipse rotated by angle degrees, composited onto base."""
    pad = int(max(rx, ry) + width + 8)
    layer = Image.new("RGBA", (pad * 2 * S, pad * 2 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ell(d, pad, pad, rx, ry, fill=fill, outline=outline, width=width)
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    base.alpha_composite(layer, (int(sc(cx - pad)), int(sc(cy - pad))))


def arc(d, cx, cy, rx, ry, a0, a1, fill, width):
    d.arc([sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)],
          a0, a1, fill=fill, width=max(1, int(width * S)))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# background: station wall --------------------------------------------------
def background(img):
    gd0 = ImageDraw.Draw(img)
    for y in range(H * S):
        gd0.line([(0, y), (W * S, y)],
                 fill=lerp(WALL_TOP, WALL_BOT, y / (H * S)) + (255,))
    d = ImageDraw.Draw(img, "RGBA")
    # warm pool of light lower-left, cool wash upper-right
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ell(gd, 300, 820, 520, 380, fill=(255, 170, 80, 42))
    ell(gd, 820, 240, 520, 420, fill=(70, 140, 255, 46))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90 * S)))
    d = ImageDraw.Draw(img, "RGBA")
    # wall panels
    for x in (64, 300, 956):
        line(d, [(x, 0), (x, 1024)], PANEL_LINE + (110,), 3)
    for y in (120, 900):
        line(d, [(0, y), (1024, y)], PANEL_LINE + (90,), 3)
    # panel plates with rivets, kept quiet
    for (x0, y0, x1, y1) in [(24, 24, 280, 96)]:
        d.rounded_rectangle([sc(x0), sc(y0), sc(x1), sc(y1)], radius=sc(14),
                            fill=PANEL + (120,), outline=PANEL_LINE + (140,),
                            width=2 * S)
        for rx, ry in [(x0 + 18, y0 + 18), (x1 - 18, y0 + 18),
                       (x0 + 18, y1 - 18), (x1 - 18, y1 - 18)]:
            ell(d, rx, ry, 5, 5, fill=METAL_D + (200,))
    # small status lights on the top plate
    for i, c in enumerate([(255, 120, 90), (255, 210, 90), (110, 240, 170)]):
        ell(d, 60 + i * 34, 60, 8, 8, fill=c + (255,))
        ell(d, 57 + i * 34, 57, 3, 3, fill=(255, 255, 255, 220))
    # handrail along the bottom-left, sells "station interior"
    line(d, [(30, 872), (330, 872)], METAL_D, 13)
    line(d, [(30, 866), (330, 866)], METAL, 5)
    for x in (70, 290):
        line(d, [(x, 872), (x, 916)], METAL_D, 11)


# window + Earth ------------------------------------------------------------
def window_earth(img):
    cx, cy, r = 706, 348, 322
    d = ImageDraw.Draw(img, "RGBA")
    # halo of Earth-light spilling onto the wall
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ell(gd, cx, cy, r + 46, r + 46, fill=(90, 170, 255, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(46 * S)))
    d = ImageDraw.Draw(img, "RGBA")
    # metal frame
    ell(d, cx, cy, r + 30, r + 30, fill=METAL_D)
    ell(d, cx, cy, r + 30, r + 30, outline=INK, width=5)
    ell(d, cx, cy, r + 12, r + 12, fill=METAL)
    arc(d, cx, cy, r + 21, r + 21, 140, 300, (226, 236, 248), 7)
    # space inside, clipped
    scene = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(scene, "RGBA")
    ell(sd, cx, cy, r, r, fill=SPACE)
    for _ in range(150):
        a = rng.uniform(0, math.tau)
        rr = r * math.sqrt(rng.uniform(0, 1))
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        s = rng.uniform(1.2, 3.4)
        tw = rng.choice([150, 200, 255])
        ell(sd, x, y, s, s, fill=(tw, tw, 255, 255))
    # Earth, huge, low in the window so its curve reads at a glance
    ex, ey, er = 756, 452, 292
    ell(sd, ex, ey, er + 14, er + 14, fill=(110, 200, 255, 110))   # atmosphere
    ell(sd, ex, ey, er, er, fill=EARTH)
    # ocean shading toward the limb
    for i in range(9):
        t = i / 9
        arc(sd, ex, ey, er - 6 - i * 13, er - 6 - i * 13, 18, 150,
            EARTH_D + (int(26 + 60 * t),), 15)
    # continents: irregular coasts, a couple of island chains
    blob(sd, [(556, 348), (596, 292), (668, 262), (742, 276), (786, 330),
              (748, 384), (776, 420), (700, 436), (646, 402), (592, 424),
              (552, 392)], LAND)
    blob(sd, [(648, 470), (716, 446), (780, 486), (748, 548), (770, 592),
              (692, 612), (640, 552), (612, 506)], LAND_D)
    blob(sd, [(848, 306), (918, 300), (958, 356), (922, 420), (868, 448),
              (836, 386), (856, 344)], LAND)
    blob(sd, [(690, 330), (748, 312), (784, 348), (730, 380), (684, 362)],
         SAND)
    blob(sd, [(880, 500), (938, 514), (924, 562), (872, 546)], SAND)
    for x, y, ir in [(820, 470, 16), (852, 496, 11), (806, 512, 9),
                     (540, 470, 13), (566, 500, 9)]:
        ell(sd, x, y, ir, ir * 0.75, fill=LAND)
    # polar cap + puffy cloud clusters, near-white so they stay bright
    blob(sd, [(688, 212), (760, 192), (826, 214), (786, 240), (716, 238)],
         CLOUD)
    for (x, y, rx, a) in [(640, 452, 66, -14), (856, 402, 74, -8),
                          (724, 562, 86, -12), (584, 548, 48, -18),
                          (898, 272, 52, -6), (806, 648, 78, -10),
                          (612, 300, 54, -10)]:
        for dx, dy, rr in [(-0.55, 4, 0.42), (0, -4, 0.58), (0.55, 4, 0.42)]:
            rot_ell(scene, x + dx * rx, y + dy, rx * rr, rx * rr * 0.42, a,
                    CLOUD + (238,))
    sd = ImageDraw.Draw(scene, "RGBA")
    # sunlit rim on the upper-left limb
    arc(sd, ex, ey, er - 3, er - 3, 150, 285, (190, 232, 255, 255), 9)
    # glass sheen across the window: one faint diagonal streak
    blob(sd, [(500, 150), (566, 116), (486, 300), (448, 300)],
         (210, 236, 255, 26))
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    ell(md, cx, cy, r, r, fill=255)
    img.paste(scene, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, cx, cy, r, r, outline=INK, width=5)
    # frame bolts
    for i in range(12):
        a = i * math.tau / 12 + 0.13
        x, y = cx + (r + 21) * math.cos(a), cy + (r + 21) * math.sin(a)
        ell(d, x, y, 9, 9, fill=METAL_D, outline=INK, width=2.5)
        ell(d, x - 3, y - 3, 3, 3, fill=(235, 242, 250))


# floating props behind the corgi -------------------------------------------
def tether(img):
    d = ImageDraw.Draw(img, "RGBA")
    cord = (catmull([(196, 640), (120, 560), (150, 452), (84, 386),
                     (104, 292), (52, 238)]))
    line(d, cord, ORANGE_D, 13)
    line(d, cord, ORANGE, 8)
    for t in range(0, len(cord), 9):
        x, y = cord[t]
        ell(d, x, y, 7, 7, fill=CREAM)
    ell(d, 52, 238, 16, 16, fill=METAL, outline=INK, width=3.5)


def broth_bubbles(d, spots):
    for x, y, r in spots:
        ell(d, x, y, r, r, fill=(250, 190, 92, 120),
            outline=(255, 222, 156, 230), width=2.5)
        ell(d, x - r * 0.35, y - r * 0.4, r * 0.28, r * 0.2,
            fill=(255, 255, 240, 235))


# the corgi -----------------------------------------------------------------
def corgi(img):
    d = ImageDraw.Draw(img, "RGBA")

    # backpack peeking behind the left shoulder
    rot_ell(img, 238, 598, 74, 118, 16, SUIT_SH, outline=INK, width=5)
    d = ImageDraw.Draw(img, "RGBA")
    rot_ell(img, 226, 540, 40, 58, 16, TEAL + (255,), outline=INK, width=4)
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, 214, 512, 10, 10, fill=(255, 120, 90), outline=INK, width=2.5)

    # legs: short suit legs bicycling in the air, orange boots
    for (hip, knee, foot, ang) in [
            ((330, 776), (268, 858), (206, 884), 24),
            ((452, 796), (452, 884), (512, 918), -18)]:
        line(d, catmull([hip, knee, foot]), INK, 86)
        line(d, catmull([hip, knee, foot]), SUIT, 72)
        line(d, catmull([hip, knee]), SUIT_SH, 30)
        rot_ell(img, foot[0], foot[1], 62, 34, ang, ORANGE, outline=INK,
                width=5)
        d = ImageDraw.Draw(img, "RGBA")
        rot_ell(img, foot[0] + 34, foot[1] + 14, 26, 11, ang, ORANGE_D)
        rot_ell(img, foot[0] - 18, foot[1] - 14, 30, 10, ang,
                (255, 190, 130, 200))
        d = ImageDraw.Draw(img, "RGBA")

    # tail nub poking out of the suit, wagging
    blob(d, [(238, 716), (178, 692), (164, 640), (214, 622), (252, 664)],
         FUR, outline=INK, width=5)
    blob(d, [(196, 668), (172, 648), (182, 624), (212, 634), (214, 662)],
         CREAM)

    # torso: puffy suit, tilted as if slowly tumbling
    rot_ell(img, 398, 668, 196, 168, -14, SUIT, outline=INK, width=6)
    d = ImageDraw.Draw(img, "RGBA")
    rot_ell(img, 452, 742, 150, 104, -14, SUIT_SH + (150,))
    rot_ell(img, 372, 700, 108, 96, -14, CREAM + (255,), outline=SUIT_D,
            width=3)
    d = ImageDraw.Draw(img, "RGBA")
    # blue Earth-light rim on the window side of the suit
    arc(d, 398, 668, 190, 162, -58, 52, (140, 205, 255, 200), 10)
    # chest control panel, low enough to clear the helmet collar
    panel = [(336, 636), (448, 618), (460, 694), (348, 714)]
    d.polygon(pts(panel), fill=(52, 66, 96), outline=INK, width=4 * S)
    for i, c in enumerate([(255, 110, 90), (255, 205, 80), (110, 235, 170)]):
        ell(d, 368 + i * 34, 652 - i * 6, 11, 11, fill=c, outline=INK,
            width=2.5)
    line(d, [(362, 686), (434, 672)], TEAL, 9)
    # mission patch: paw print on the belly, clear of the arm
    ell(d, 284, 700, 36, 36, fill=CUP_RED, outline=CREAM, width=5)
    ell(d, 284, 711, 14, 12, fill=CREAM)
    for dx, dy in [(-18, -8), (-6, -17), (7, -17), (19, -8)]:
        ell(d, 284 + dx, 700 + dy, 6.5, 8.5, fill=CREAM)
    # belt + zipper
    line(d, catmull([(268, 748), (398, 792), (528, 742)]), ORANGE, 20)

    # left arm paddling up-left
    arm_l = catmull([(272, 614), (196, 560), (150, 470)])
    line(d, arm_l, INK, 80)
    line(d, arm_l, SUIT, 66)
    line(d, catmull([(272, 614), (196, 560)]), SUIT_SH, 26)
    ell(d, 146, 458, 44, 44, fill=ORANGE, outline=INK, width=5)   # glove
    for a in (-0.9, -0.3, 0.35):
        x, y = 146 + 40 * math.sin(a), 458 - 40 * math.cos(a)
        ell(d, x, y, 15, 19, fill=ORANGE, outline=INK, width=4)

    # right arm reaching out with the chopsticks
    arm_r = catmull([(520, 624), (596, 606), (648, 572)])
    line(d, arm_r, INK, 80)
    line(d, arm_r, SUIT, 66)
    arc(d, 596, 606, 44, 40, -70, 60, (140, 205, 255, 160), 8)

    # ---- head inside the helmet ----
    hx, hy = 388, 392
    # ears, tall and proud, tips inside the glass
    for sgn in (-1, 1):
        blob(d, [(hx + sgn * 88, hy - 92), (hx + sgn * 132, hy - 208),
                 (hx + sgn * 178, hy - 182), (hx + sgn * 162, hy - 58),
                 (hx + sgn * 116, hy - 48)], FUR, outline=INK, width=6)
        blob(d, [(hx + sgn * 116, hy - 100), (hx + sgn * 138, hy - 176),
                 (hx + sgn * 160, hy - 156), (hx + sgn * 144, hy - 80)],
             PINK)
    # face
    ell(d, hx, hy, 168, 152, fill=FUR, outline=INK, width=6)
    blob(d, [(hx - 168, hy - 30), (hx - 120, hy + 108), (hx - 30, hy + 148),
             (hx + 90, hy + 140), (hx + 164, hy + 40), (hx + 150, hy - 70),
             (hx + 60, hy - 128), (hx - 70, hy - 132), (hx - 150, hy - 96)],
         FUR)
    # white blaze + muzzle
    blob(d, [(hx - 34, hy - 148), (hx + 40, hy - 146), (hx + 58, hy - 40),
             (hx + 96, hy + 44), (hx + 70, hy + 128), (hx - 16, hy + 148),
             (hx - 92, hy + 116), (hx - 104, hy + 30), (hx - 62, hy - 60)],
         CREAM)
    # cheek fluff
    for sgn in (-1, 1):
        blob(d, [(hx + sgn * 150, hy + 6), (hx + sgn * 186, hy + 52),
                 (hx + sgn * 140, hy + 84), (hx + sgn * 168, hy + 116),
                 (hx + sgn * 104, hy + 118)], FUR)
    # eyes: big, sparkling, both locked onto the escaping noodles
    for sgn in (-1, 1):
        ex = hx + sgn * 78
        ell(d, ex, hy - 34, 34, 42, fill=(255, 255, 255), outline=INK, width=5)
        ell(d, ex + 16, hy - 18, 21, 27, fill=(52, 34, 28))
        ell(d, ex + 9, hy - 32, 8, 10, fill=(255, 255, 255))
        ell(d, ex + 23, hy - 8, 4.5, 5.5, fill=(255, 255, 255))
        # raised, delighted brows
        arc(d, ex, hy - 88, 36, 20, 195, 335, FUR_D, 11)
    # nose + slurping mouth
    blob(d, [(hx - 30, hy + 40), (hx + 34, hy + 40), (hx + 22, hy + 76),
             (hx - 18, hy + 76)], (52, 36, 40))
    ell(d, hx - 10, hy + 50, 10, 6, fill=(255, 255, 255, 200))
    ell(d, hx + 52, hy + 104, 30, 34, fill=(122, 44, 48), outline=INK, width=5)
    ell(d, hx + 52, hy + 122, 20, 15, fill=PINK_D)
    arc(d, hx - 6, hy + 66, 62, 44, 18, 96, INK, 7)
    # blush + freckles
    for sgn in (-1, 1):
        ell(d, hx + sgn * 118, hy + 58, 30, 17, fill=PINK + (170,))
    for dx, dy in [(-58, 62), (-44, 74), (96, 60)]:
        ell(d, hx + dx, hy + dy, 3.5, 3.5, fill=FUR_D)

    # helmet glass over the head
    glass = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass, "RGBA")
    ell(gd, hx, hy - 14, 238, 254, fill=(170, 220, 255, 34))
    blob(gd, [(hx - 200, hy - 130), (hx - 122, hy - 214), (hx - 60, hy - 214),
              (hx - 136, hy - 58), (hx - 190, hy - 44)],
         (255, 255, 255, 60))
    img.alpha_composite(glass)
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, hx, hy - 14, 238, 254, outline=(214, 228, 242), width=13)
    ell(d, hx, hy - 14, 246, 262, outline=INK, width=4)
    arc(d, hx, hy - 14, 238, 254, 118, 196, (255, 255, 255), 9)
    # collar ring where helmet meets suit
    arc(d, hx, hy + 150, 168, 62, 8, 172, METAL, 26)
    arc(d, hx, hy + 150, 168, 62, 8, 172, INK, 4)
    ell(d, hx + 150, hy + 176, 13, 13, fill=ORANGE, outline=INK, width=3)


# ramen cup, chopsticks, escaping noodles -----------------------------------
def cup_and_noodles(img):
    d = ImageDraw.Draw(img, "RGBA")
    cx, top, bot = 724, 676, 916
    # warm glow from the broth
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ell(gd, cx, 760, 300, 260, fill=(255, 176, 84, 66))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60 * S)))
    d = ImageDraw.Draw(img, "RGBA")

    # cup body
    body = [(cx - 142, top), (cx + 142, top), (cx + 104, bot),
            (cx - 104, bot)]
    d.polygon(pts(body), fill=CREAM, outline=INK, width=6 * S)
    band = [(cx - 134, top + 62), (cx + 134, top + 62), (cx + 122, top + 150),
            (cx - 122, top + 150)]
    d.polygon(pts(band), fill=CUP_RED)
    stripe = [(cx - 118, top + 196), (cx + 118, top + 196),
              (cx + 110, top + 222), (cx - 110, top + 222)]
    d.polygon(pts(stripe), fill=ORANGE)
    # shading down the right side
    shade = [(cx + 104, top + 4), (cx + 142, top), (cx + 104, bot),
             (cx + 78, bot)]
    d.polygon(pts(shade), fill=(120, 60, 40, 30))
    line(d, [(cx - 142, top), (cx - 104, bot)], INK, 6)
    line(d, [(cx + 142, top), (cx + 104, bot)], INK, 6)
    line(d, [(cx - 104, bot), (cx + 104, bot)], INK, 6)
    # RAMEN written big across the red band, chunky hand-drawn letters
    word(d, "RAMEN", cx, top + 106, 25, CREAM)
    # little noodle-swirl badge under the word
    arc(d, cx, top + 176, 26, 13, 0, 360, CUP_RED_D, 6)
    arc(d, cx, top + 176, 15, 7, 0, 360, ORANGE_D, 5)

    # broth surface + noodle mound
    ell(d, cx, top, 142, 40, fill=BROTH, outline=INK, width=6)
    ell(d, cx, top - 4, 126, 33, fill=(250, 196, 96))
    for i in range(7):
        x = cx - 96 + i * 32
        arc(d, x, top - 8 + (i % 2) * 10, 24, 12, 180, 360, NOODLE, 9)
        arc(d, x, top - 2 + (i % 2) * 8, 18, 9, 0, 180, NOODLE_D, 6)
    # spring-onion rings + chili flecks on the surface
    for x, y in [(cx - 70, top - 14), (cx + 18, top - 20), (cx + 82, top - 8),
                 (cx - 24, top + 2)]:
        ell(d, x, y, 9, 6, outline=(52, 160, 80), width=4)
    for x, y in [(cx - 40, top - 6), (cx + 52, top - 14), (cx + 96, top + 2)]:
        ell(d, x, y, 6, 4, fill=CUP_RED)


def word(d, text, cx, cy, size, color):
    """Chunky stroke letters, no font file needed."""
    glyphs = {
        "R": [[(0, 1), (0, -1), (0.55, -1), (0.72, -0.55), (0.55, -0.12),
               (0, -0.12)], [(0.34, -0.12), (0.74, 1)]],
        "A": [[(-0.7, 1), (0, -1), (0.7, 1)], [(-0.42, 0.25), (0.42, 0.25)]],
        "M": [[(-0.75, 1), (-0.75, -1), (0, -0.1), (0.75, -1), (0.75, 1)]],
        "E": [[(0.6, -1), (-0.55, -1), (-0.55, 1), (0.6, 1)],
              [(-0.55, 0), (0.42, 0)]],
        "N": [[(-0.65, 1), (-0.65, -1), (0.65, 1), (0.65, -1)]],
    }
    step = size * 1.72
    x0 = cx - step * (len(text) - 1) / 2
    for i, ch in enumerate(text):
        gx = x0 + i * step
        for stroke in glyphs[ch]:
            line(d, [(gx + px * size, cy + py * size) for px, py in stroke],
                 color, size * 0.34)


def noodles(img):
    d = ImageDraw.Draw(img, "RGBA")
    mouth = (440, 496)
    # hero strand: cup -> heart loop -> mouth, the slurp
    heart = (bez((700, 668), (640, 560), (560, 600), (566, 520), 40)
             + bez((566, 520), (570, 452), (648, 446), (640, 506), 40)
             + bez((640, 506), (634, 556), (566, 566), (522, 540), 36)
             + bez((522, 540), (486, 520), (458, 508), mouth, 30))
    for seq, col, w in [(heart, NOODLE_D, 15), (heart, NOODLE, 10)]:
        line(d, seq, col, w)
    # companion strands waving beside it
    for off, phase in [(-26, 0.0), (24, 1.7)]:
        seq = []
        for i in range(61):
            t = i / 60
            x = 688 + off + (mouth[0] + 14 - 688) * t + 46 * math.sin(t * 5.2 + phase) * (1 - t)
            y = 664 + (mouth[1] + 6 - 664) * t - 120 * math.sin(t * math.pi)
            seq.append((x, y))
        line(d, seq, NOODLE_D, 11)
        line(d, seq, NOODLE, 7)
    # runaway bundle pinched between the chopstick tips, strands
    # dangling and wriggling back down toward the cup
    for k in range(6):
        seq = []
        for i in range(41):
            t = i / 40
            x = 826 + (k - 2.5) * 9 + 34 * math.sin(t * 6.5 + k * 1.4) \
                + (700 + k * 16 - 826) * t * t
            y = 538 + 150 * t + 10 * math.sin(t * 9 + k)
            seq.append((x, y))
        line(d, seq, NOODLE_D, 10)
        line(d, seq, NOODLE, 6.5)
    ell(d, 826, 536, 26, 17, fill=NOODLE, outline=NOODLE_D, width=4)
    # one strand stuck to the top of the helmet glass, draped down it
    stuck = catmull([(318, 152), (262, 204), (252, 282), (286, 344)])
    line(d, stuck, NOODLE_D, 13)
    line(d, stuck, NOODLE, 8.5)
    ell(d, 318, 152, 20, 14, fill=BROTH + (200,))
    ell(d, 296, 134, 8, 6, fill=BROTH + (200,))
    ell(d, 340, 136, 6, 5, fill=BROTH + (200,))
    # chopsticks from the glove to the runaway bundle
    glove = (656, 566)
    for tip in [(820, 524), (834, 552)]:
        line(d, [glove, tip], WOOD_D, 15)
        line(d, [glove, tip], WOOD, 10)
        line(d, [(tip[0] - 60, tip[1] + (glove[1] - tip[1]) * 0.28), tip],
             (196, 140, 84), 4)
    ell(d, glove[0], glove[1], 46, 46, fill=ORANGE, outline=INK, width=5)
    for a in (-0.5, 0.15, 0.8):
        x, y = glove[0] + 42 * math.cos(a), glove[1] + 42 * math.sin(a)
        ell(d, x, y, 16, 15, fill=ORANGE, outline=INK, width=4)
    # motion arcs: the slow tumble
    for r in (268, 300):
        arc(d, 392, 560, r, r * 0.9, 96, 168, (170, 210, 255, 130), 6)
    # floating toppings: narutomaki left of the cup, half egg right of it,
    # neither covering the RAMEN word
    ell(d, 536, 788, 38, 38, fill=(255, 250, 244), outline=INK, width=5)
    spiral = []
    for i in range(61):
        t = i / 60
        a = t * math.tau * 2.2
        r = 4 + 24 * t
        spiral.append((536 + r * math.cos(a), 788 + r * math.sin(a)))
    line(d, spiral, PINK_D, 8)
    rot_ell(img, 918, 762, 42, 54, -24, (255, 252, 246), outline=INK, width=5)
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, 918, 762, 23, 27, fill=(250, 176, 52), outline=ORANGE_D, width=3)
    ell(d, 910, 751, 7, 9, fill=(255, 226, 160))
    for x, y in [(896, 676), (606, 886)]:
        ell(d, x, y, 12, 12, outline=(64, 190, 96), width=7)
    broth_bubbles(d, [(548, 588, 14), (902, 452, 16), (940, 560, 11),
                      (500, 706, 10), (676, 428, 12), (772, 596, 10)])
    # sparkles of delight around the face
    for x, y, s in [(172, 292, 15), (214, 520, 11), (902, 858, 13)]:
        line(d, [(x - s, y), (x + s, y)], (255, 236, 170), 6)
        line(d, [(x, y - s), (x, y + s)], (255, 236, 170), 6)
        ell(d, x, y, 5, 5, fill=(255, 250, 220))


def main():
    img = Image.new("RGBA", (W * S, H * S), WALL_BOT + (255,))
    background(img)
    window_earth(img)
    tether(img)
    corgi(img)
    cup_and_noodles(img)
    noodles(img)
    # gentle vignette to seat the scene
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    ell(vd, 512, 500, 560, 560, outline=(4, 6, 18, 92), width=190)
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(80 * S)))
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(dest_dir, exist_ok=True)
        dest = os.path.join(dest_dir, "entry.png")
        out.save(dest, "PNG", optimize=True)
    except OSError:
        out.save("entry.png", "PNG", optimize=True)


if __name__ == "__main__":
    main()
