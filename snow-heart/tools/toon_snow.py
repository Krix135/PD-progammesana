"""Sets, characters and props for "The Snow Heart" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of The Umbrella Girl, The
Paper Planes, The First Date and The Lost Ring (it reuses their renderer,
faces and hands).  New here:

  people   Ruth (58, the narrator: auburn hair going grey, a dusty-rose
           dressing gown, a teal cardigan, a camel coat and bobble hat) and
           Tom (61, her husband: neat grey side parting, brown glasses, a
           brown cardigan over a checked shirt, a navy tartan dressing gown,
           unlaced snow boots), from the waist up in every pose the story
           needs (newspaper, coffee, phone, a manual, an ice scraper, a
           finger drawing on glass), Tom full length (walking out to the car
           at five in the morning, from behind and from the front), and Tom
           at 32, 42 and 52 for the thirty winters
  cars     her red hatchback and his silver estate (profile, snow on the
           roof, frosted glass, the heart on the driver's window), and the
           doors of her old cars (1996 blue, 2006 maroon, 2016 white)
  sets     yard()    from the house, over the snowy front yard to the street:
                     her car (and his), the shovelled path, the street lamp,
                     the houses across the road; night, blue hour, morning
           house()   the reverse: the house from the street (porch light,
                     the bedroom window), for the ending
           glass()   inside the car, looking out through the frosted driver's
                     window while someone outside draws the heart: the frost
                     blurs them, the heart's lines are clear glass
           frost()   outside, a close-up of the heart on the frosted window
           kitchen() the kitchen (two directions: the window and radiator
                     with his gloves drying; the counter and coffee maker)
           lounge()  the sitting room at night: her armchair by the window
           close-ups (the alarm clock, the gift box and the ice scraper,
                     the manual, the porch camera, the phone)
           cam       the porch camera's night footage (grey, fish-eye, noisy,
                     a time stamp), drawn from yard() and processed

Units: figures are drawn in "figure units" around the face centre (face about
130 tall, standing feet at +1050); sets are in world pixels at the default
camera.
"""
import math
import os
import sys

import cv2
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in ("umbrella-girl", "paper-planes", "first-date", "lost-ring"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_chars as C  # noqa: E402
import toon_date as D  # noqa: E402
import toon_planes as PP  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01, lerp, lin,  # noqa: E402
                      mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"

# ================================================================= light
LIGHT = {
    # five in the morning: deep blue, the street lamp and the porch light
    "night": dict(sky_top="#070b1c", sky_bot="#1d2950", amb=(0.42, 0.5, 0.74), key="#ffc77a", key_k=0.5,
                  snow="#7c8fc0", snow_hi="#a9b9e2", snow_sh="#4d5c8a", far="#121a33", far_hi="#24304f",
                  road="#59678f", house="#3a4566", house_sh="#2a3250", win="#ffcf7e", lamp="#ffc06a",
                  fog="#2c3a66", stars=1.0),
    # blue hour, a quarter to seven
    "blue": dict(sky_top="#24356a", sky_bot="#9aa0c8", amb=(0.66, 0.72, 0.9), key="#ffd8a8", key_k=0.25,
                 snow="#b3c0e2", snow_hi="#dbe2f6", snow_sh="#7f8fbd", far="#3a4672", far_hi="#56628e",
                 road="#8d98bf", house="#6d7aa6", house_sh="#4f5b86", win="#ffd99a", lamp="#ffd08a",
                 fog="#8a93bf", stars=0.15),
    # a clear winter morning
    "morning": dict(sky_top="#77a6da", sky_bot="#eae6ec", amb=(1.0, 0.99, 0.98), key="#fff0d8", key_k=0.35,
                    snow="#f3f6fb", snow_hi="#ffffff", snow_sh="#bccbe4", far="#8a9cb8", far_hi="#a9b8cf",
                    road="#d5dbe8", house="#c9b79a", house_sh="#a8977c", win="#5d6c82", lamp="#fff3d8",
                    fog="#e4e8f0", stars=0.0),
    # sunrise, pink on the snow
    "dawn": dict(sky_top="#4c5d97", sky_bot="#f2b7a2", amb=(0.96, 0.86, 0.88), key="#ffc39a", key_k=0.45,
                 snow="#ecd3dc", snow_hi="#fff0ee", snow_sh="#a99bbd", far="#6a6488", far_hi="#8a84a6",
                 road="#c9b8c8", house="#a49099", house_sh="#83707c", win="#ffd59a", lamp="#ffe0b0",
                 fog="#d7b9c2", stars=0.0),
    # grey and snowing
    "snowy": dict(sky_top="#8f99aa", sky_bot="#d4d8de", amb=(0.86, 0.89, 0.94), key="#eef2f6", key_k=0.08,
                  snow="#e6eaf0", snow_hi="#ffffff", snow_sh="#aab4c4", far="#8d96a5", far_hi="#a6aebb",
                  road="#c4cad4", house="#a9a294", house_sh="#8a8477", win="#ffd99a", lamp="#ffe6b8",
                  fog="#cfd4dc", stars=0.0),
}


def light(tod):
    return dict(LIGHT[tod])


# ================================================================= people
RUTH = dict(C.MAYA, skin="#f2cfb8", skin_sh="#d9a990", skin_dk="#ba8670", blush="#ea8f8a",
            hair="#8a5444", hair_hi="#c79d8c", hair_sh="#56302a", brow="#6c4236", lash="#3a231e",
            iris_top="#3e5236", iris_bot="#86a26e", lips="#c47870", mouth="#5a2a26",
            robe="#cf8f9c", robe_sh="#a86b79", robe_hi="#e7adb8",
            cardi="#3f7f86", cardi_sh="#2c5e64", cardi_hi="#5a9aa0",
            coat="#b98a5a", coat_sh="#8f663e", coat_hi="#d3a676", scarf="#efe6d6", scarf_sh="#cdbfa8",
            hat="#c9566a", hat_sh="#9c3f50",
            inner="#f4ece0", inner_sh="#d9ccb8")
TOM = dict(PP.TOM_OLD, skin="#edc4a7", skin_sh="#cf9f85", skin_dk="#b0806a", blush="#e2867c",
           hair="#a29c95", hair_hi="#d8d4ce", hair_sh="#6b655f", brow="#776e66", lash="#3a302b",
           iris_top="#2f3f52", iris_bot="#6f8aa3", lips="#b8786c", mouth="#4a2622",
           cardi="#7d6a55", cardi_sh="#5d4e3e", cardi_hi="#9a8670",
           shirt="#dfe7ef", shirt_sh="#b9c5d2", check="#8aa0bb",
           robe="#2f4166", robe_sh="#202d4a", robe_hi="#465a85", tartan="#8f3b3b", tartan2="#c9b36a",
           pj="#8a96a8", pj_sh="#6a7586", boot="#3b2f28", boot_hi="#5e4b40",
           coat="#4f5d48", coat_sh="#3a4535", coat_hi="#677861")
# Tom through the years (the montage): hair and his winter coats
TOM_AGES = {
    32: dict(hair="#4a2d1b", hair_hi="#7c5236", hair_sh="#2a170c", brow="#3a2416", skin="#efc6a6",
             coat="#3f5f86", coat_sh="#2d4566", coat_hi="#5a7aa3"),
    42: dict(hair="#5a3a26", hair_hi="#8a6648", hair_sh="#36200f", brow="#47301f", skin="#eec5a7",
             coat="#6b3a3a", coat_sh="#4e2828", coat_hi="#8a5050"),
    52: dict(hair="#7d6e62", hair_hi="#aa9c90", hair_sh="#4f4239", brow="#5f5248", skin="#edc4a7",
             coat="#4f5d48", coat_sh="#3a4535", coat_hi="#677861"),
    61: {},
}


def tom_pal(age=61, over=None):
    P = dict(TOM)
    P.update(TOM_AGES.get(age, {}))
    if over:
        P.update(over)
    return P


def ruth_pal(over=None):
    P = dict(RUTH)
    if over:
        P.update(over)
    return P


def _lines(cv, c, s, P, st, amt=0.6, female=True):
    """the lines of a face at sixty: lighter than Rose's or Henry's at eighty"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    sm = st.get("smile", 0.0)
    col = P["skin_dk"]
    a = 0.4 * amt
    for k in range(2):
        ln = skia.Path()
        yy = -30 - k * 9
        ln.moveTo(*_P(c, s, -22 + dx, yy + 2))
        ln.quadTo(*_P(c, s, dx, yy - 3), *_P(c, s, 22 + dx, yy + 2))
        cv.drawPath(ln, stroke(col, 1.0 * s, a=a * (0.7 - 0.25 * k)))
    for sd in (-1, 1):
        ex = sd * 21.5 + dx
        for k in range(2):
            ln = skia.Path()
            ln.moveTo(*_P(c, s, ex + sd * 15, 3 + k * 6))
            ln.lineTo(*_P(c, s, ex + sd * (21 + 2 * sm), 0 + k * 8))
            cv.drawPath(ln, stroke(col, 1.0 * s, a=a * (0.6 + 0.5 * sm)))
        ln = skia.Path()
        ln.moveTo(*_P(c, s, ex - 8, 14))
        ln.quadTo(*_P(c, s, ex, 18), *_P(c, s, ex + 8, 14))
        cv.drawPath(ln, stroke(col, 1.0 * s, a=a * 0.6))
        ln = skia.Path()
        ln.moveTo(*_P(c, s, sd * 11 + dx * 1.2, 29))
        ln.quadTo(*_P(c, s, sd * (19 + 2 * sm) + dx * 1.15, 40), *_P(c, s, sd * (16 + 2 * sm) + dx * 1.15, 50))
        cv.drawPath(ln, stroke(col, 1.1 * s, a=a * (0.7 + 0.4 * sm)))


def _glasses(cv, c, s, st, col="#6a4a32", big=False):
    turn = st.get("turn", 0.0)
    dx = turn * 13
    fog = st.get("fog", 0.0)
    rx, ry = (17.5, 15.0) if big else (15.5, 12.5)
    for sd in (-1, 1):
        nar = 1 - 0.28 * max(0.0, sd * turn)
        ex = sd * 21.5 * (1 - 0.15 * max(0, sd * turn)) + dx
        if fog > 0:     # steamed up: in from the cold
            cv.drawPath(ellipse(*_P(c, s, ex, 7), rx * s * nar, ry * s), fill("#f4f6f8", 0.85 * fog))
        cv.drawPath(ellipse(*_P(c, s, ex, 7), rx * s * nar, ry * s), stroke(col, 2.3 * s))
        cv.drawPath(ellipse(*_P(c, s, ex - 4 * sd, 3), 7 * s * nar, 4 * s), fill("#ffffff", 0.2))
        cv.drawLine(*_P(c, s, ex + sd * rx * nar, 4), *_P(c, s, sd * 50 + dx * 0.3, 0), stroke(col, 1.9 * s))
    br = skia.Path()
    br.moveTo(*_P(c, s, -6 + dx, 5))
    br.quadTo(*_P(c, s, dx, 1), *_P(c, s, 6 + dx, 5))
    cv.drawPath(br, stroke(col, 2.0 * s))


# ----------------------------------------------------------------- hands
def point_hand(cv, x, y, s, rot, P, curl=0.0, press=0.0, glove=None, ring=False):
    """a hand with the index finger out (drawing on glass); (x, y) = the
    fingertip, rot = the direction the finger points (deg, 0 = up)"""
    skin = glove or P["skin"]
    sh = shade(skin, 0.82)
    with Xf(cv, x, y, rot=rot, s=s):
        # the curled fingers and the palm, below the fingertip
        cv.drawPath(ellipse(4, 92, 34, 40), fill(skin))
        for i in range(3):
            cv.drawPath(ellipse(14 + 10 * i - 8, 62 + 6 * i, 12, 15), fill(shade(skin, 1.02)))
            cv.drawPath(ellipse(14 + 10 * i - 8, 62 + 6 * i, 12, 15), stroke(sh, 1.3, a=0.6))
        # the index finger
        cv.drawLine(-6, 66, -2, 9, stroke(sh, 21))
        cv.drawLine(-6, 66, -2, 9, stroke(skin, 19))
        if press > 0:     # the pad flattened against the glass (we see it from the other side)
            cv.drawPath(ellipse(-2, 9, 10.5 + 1.0 * press, 12 + 2 * press), fill(mix(skin, "#ffffff", 0.2 * press)))
            cv.drawPath(ellipse(-2, 9, 10.5 + 1.0 * press, 12 + 2 * press), stroke(sh, 1.2, a=0.5 * press))
        else:
            cv.drawPath(ellipse(-2, 7, 9.5, 10), fill(skin))
        cv.drawLine(-11, 36, -1, 36, stroke(sh, 1.2, a=0.7))
        if glove is None and press <= 0:
            cv.drawPath(ellipse(-1, 10, 4.5, 3.5), fill("#f6e0d6", 0.7))    # the nail
        # thumb tucked along the fingers
        cv.drawLine(-26, 100, -16, 70, stroke(skin, 15))
        cv.drawLine(-26, 100, -16, 70, stroke(sh, 1.0, a=0.5))
        if ring:
            cv.drawLine(-16, 76, 6, 78, stroke("#d9b04a", 4))


def _sleeve_arm(cv, a, b, d, col, col_sh, w=46, s=1.0, cuff=None):
    p = skia.Path()
    p.moveTo(*a)
    p.lineTo(*b)
    p.lineTo(*d)
    cv.drawPath(p, stroke(col_sh, (w + 8) * s, cap="round"))
    cv.drawPath(p, stroke(col, w * s, cap="round"))
    if cuff:
        vx, vy = d[0] - b[0], d[1] - b[1]
        L = math.hypot(vx, vy) + 1e-6
        ux, uy = vx / L, vy / L
        w0 = (d[0] - ux * 6 * s, d[1] - uy * 6 * s)
        cv.drawLine(w0[0] - uy * w * 0.5 * s, w0[1] + ux * w * 0.5 * s, w0[0] + uy * w * 0.5 * s,
                    w0[1] - ux * w * 0.5 * s, stroke(cuff, 10 * s))


# ----------------------------------------------------------------- torsos
def _cloth_cols(P, outfit):
    key = {"robe": "robe", "cardigan": "cardi", "cardi": "cardi", "coat": "coat"}.get(outfit, "cardi")
    return P[key], P[key + "_sh"], P[key + "_hi"]


def _torso(cv, c, s, P, who, outfit, dx, by, bot=440):
    female = who == "ruth"
    sw = 1.0 if female else 1.12
    col, col_sh, col_hi = _cloth_cols(P, outfit)
    pts = [(-28 + dx, 88 + by), (-86 * sw + dx, 106 + by), (-120 * sw + dx, 160), (-128 * sw + dx, bot),
           (128 * sw + dx, bot), (120 * sw + dx, 160), (86 * sw + dx, 106 + by), (28 + dx, 88 + by)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [col_hi, col, col_sh])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    if outfit == "robe":
        # a dressing gown: a deep shawl collar, the wrap and a tie belt
        inner = P.get("pj", P["inner"]) if not female else P["inner"]
        cv.drawPath(poly([_P(c, s, -36 + dx, 88 + by), _P(c, s, 36 + dx, 88 + by), _P(c, s, 6 + dx, 260),
                          _P(c, s, -6 + dx, 260)]), fill(P.get("shirt", inner) if not female else inner))
        if not female:   # tartan: a few stripes across the gown
            for k in range(6):
                yy = 170 + 46 * k
                cv.drawLine(*_P(c, s, -140 + dx, yy), *_P(c, s, 140 + dx, yy), stroke(P["tartan"], 5 * s, a=0.5))
            for k in range(7):
                xx = -120 + 40 * k
                cv.drawLine(*_P(c, s, xx + dx, 150), *_P(c, s, xx + dx, bot), stroke(P["tartan2"], 2.4 * s, a=0.35))
        for sd in (-1, 1):
            sc = skia.Path()
            sc.moveTo(*_P(c, s, sd * 40 + dx, 84 + by))
            sc.cubicTo(*_P(c, s, sd * 70 + dx, 130), *_P(c, s, sd * 44 + dx, 240), *_P(c, s, -sd * 4 + dx, 300))
            sc.lineTo(*_P(c, s, -sd * 10 + dx, 292))
            sc.cubicTo(*_P(c, s, sd * 26 + dx, 230), *_P(c, s, sd * 36 + dx, 140), *_P(c, s, sd * 22 + dx, 96 + by))
            sc.close()
            cv.drawPath(sc, fill(shade(col, 1.12)))
            cv.drawPath(sc, stroke(col_sh, 2 * s, a=0.8))
        cv.drawPath(rrect(*_P(c, s, -130 + dx, 330), 260 * s, 26 * s, 10 * s), fill(col_sh))
        cv.drawPath(ellipse(*_P(c, s, 30 + dx, 343), 18 * s, 14 * s), fill(col_sh))
        for sd in (-1, 1):
            tl = skia.Path()
            tl.moveTo(*_P(c, s, 30 + dx, 350))
            tl.quadTo(*_P(c, s, 30 + sd * 16 + dx, 390), *_P(c, s, 30 + sd * 10 + dx, 430))
            cv.drawPath(tl, stroke(col_sh, 11 * s))
        if female:   # fleece: a soft texture
            for i in range(40):
                cv.drawCircle(*_P(c, s, -110 + 220 * hash01(i, 61) + dx, 150 + 280 * hash01(i, 62)), 3 * s,
                              fill(col_hi, 0.35))
    elif outfit in ("cardigan", "cardi"):
        if female:
            cv.drawPath(poly([_P(c, s, -34 + dx, 92 + by), _P(c, s, 34 + dx, 92 + by), _P(c, s, 10 + dx, 300),
                              _P(c, s, -10 + dx, 300)]), fill(P["inner"]))
            for sd in (-1, 1):
                edge = skia.Path()
                edge.moveTo(*_P(c, s, sd * 34 + dx, 92 + by))
                edge.lineTo(*_P(c, s, sd * 12 + dx, 300))
                cv.drawPath(edge, stroke(col_sh, 7 * s))
            for k in range(3):
                cv.drawCircle(*_P(c, s, 16 + dx + k * 1.5, 180 + k * 46), 4.5 * s, fill("#efe6d4"))
        else:
            # a checked shirt with its collar, the cardigan open over it
            V = poly([_P(c, s, -40 + dx, 90 + by), _P(c, s, 40 + dx, 90 + by), _P(c, s, 14 + dx, bot),
                      _P(c, s, -14 + dx, bot)])
            cv.drawPath(V, fill(P["shirt"]))
            cv.save()
            cv.clipPath(V, doAntiAlias=True)
            for k in range(14):
                cv.drawLine(*_P(c, s, -40 + 7 * k + dx, 80), *_P(c, s, -40 + 7 * k + dx, bot),
                            stroke(P["check"], 1.6 * s, a=0.45))
                cv.drawLine(*_P(c, s, -50 + dx, 96 + 24 * k), *_P(c, s, 50 + dx, 96 + 24 * k),
                            stroke(P["check"], 1.6 * s, a=0.45))
            cv.restore()
            for sd in (-1, 1):
                cp = poly([_P(c, s, dx, 104 + by), _P(c, s, sd * 36 + dx, 86 + by), _P(c, s, sd * 42 + dx, 120 + by),
                           _P(c, s, sd * 8 + dx, 132 + by)])
                cv.drawPath(cp, fill(P["shirt"]))
                cv.drawPath(cp, stroke(P["shirt_sh"], 1.5 * s))
                edge = skia.Path()
                edge.moveTo(*_P(c, s, sd * 44 + dx, 96 + by))
                edge.lineTo(*_P(c, s, sd * 16 + dx, bot))
                cv.drawPath(edge, stroke(col_sh, 8 * s))
            for k in range(4):
                cv.drawCircle(*_P(c, s, 26 + dx, 200 + k * 60), 5 * s, fill("#c9b79a"))
            # a pen in the shirt pocket (practical)
            cv.drawPath(rrect(*_P(c, s, -62 + dx, 166), 34 * s, 40 * s, 3 * s), stroke(P["shirt_sh"], 1.6 * s))
            cv.drawPath(rrect(*_P(c, s, -52 + dx, 146), 7 * s, 34 * s, 3 * s), fill("#2a3f6a"))
            cv.drawPath(rrect(*_P(c, s, -53 + dx, 144), 9 * s, 10 * s, 3 * s), fill("#c9c3b6"))
        for k in range(10):
            xx = -110 + 22 * k
            cv.drawLine(*_P(c, s, xx + dx, 150), *_P(c, s, xx * 1.05 + dx, bot - 10), stroke(col_sh, 1.1 * s, a=0.22))
    elif outfit == "coat":
        # a winter coat: buttoned, a knitted scarf at the neck
        cv.drawLine(*_P(c, s, 6 + dx, 120), *_P(c, s, 10 + dx, bot), stroke(col_sh, 4 * s))
        for k in range(4):
            cv.drawCircle(*_P(c, s, 30 + dx, 170 + k * 70), 7 * s, fill(shade(col_sh, 0.8)))
        for sd in (-1, 1):
            f = skia.Path()
            f.moveTo(*_P(c, s, sd * 96 + dx, 170))
            f.quadTo(*_P(c, s, sd * 86 + dx, 260), *_P(c, s, sd * 100 + dx, 360))
            cv.drawPath(f, stroke(col_sh, 2 * s, a=0.45))
    cv.restore()
    if outfit == "coat":
        sc_col = P.get("scarf", "#d9d2c4")
        sc_sh = P.get("scarf_sh", "#b9b1a2")
        sc = skia.Path()
        sc.moveTo(*_P(c, s, -54 + dx, 84 + by))
        sc.quadTo(*_P(c, s, dx, 128 + by), *_P(c, s, 54 + dx, 84 + by))
        cv.drawPath(sc, stroke(sc_col, 34 * s))
        cv.drawPath(rrect(*_P(c, s, -46 + dx, 100), 30 * s, 150 * s, 8 * s), fill(sc_col))
        for k in range(5):
            cv.drawLine(*_P(c, s, -44 + dx, 114 + 26 * k), *_P(c, s, -18 + dx, 114 + 26 * k), stroke(sc_sh, 2 * s))


def _bobble(cv, c, s, P, st):
    turn = st.get("turn", 0.0)
    dx = turn * 10
    cv.drawPath(ellipse(*_P(c, s, dx, -66), 70 * s, 48 * s), fill(P["hat"]))
    cv.drawPath(rrect(*_P(c, s, -72 + dx, -60), 144 * s, 30 * s, 12 * s), fill(P["hat_sh"]))
    for k in range(9):
        cv.drawLine(*_P(c, s, -62 + 15.5 * k + dx, -58), *_P(c, s, -62 + 15.5 * k + dx, -32),
                    stroke(shade(P["hat_sh"], 0.85), 1.6 * s))
    cv.drawCircle(*_P(c, s, dx, -118), 20 * s, fill("#f2ece2"))


# ----------------------------------------------------------------- the bust
def person(cv, x, y, s, st):
    """Ruth or Tom from the waist up, face centre at (x, y), s px per unit.
    st: who ('ruth'|'tom'), age (Tom: 32, 42, 52, 61), outfit ('robe' |
    'cardigan' | 'coat'), arms (see _arms), k (pose progress), hat, fog
    (glasses steamed up), cold (red cheeks and nose), plus the face keys of
    toon_chars (turn, look, lookv, smile, mouth, brow, brow_up, tear, blush,
    blink, eyes_closed), tilt (deg, the head), sil (0..1: a dark silhouette)."""
    who = st.get("who", "ruth")
    female = who == "ruth"
    age = st.get("age", 61)
    P = st.get("pal_force") or (ruth_pal(st.get("pal_over")) if female else tom_pal(age, st.get("pal_over")))
    t = st.get("t", 0.0)
    c = (x, y)
    st = dict(st)
    st.setdefault("blink", blink_curve(t, 2.3 if female else 0.9))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    if not female:
        st.setdefault("cold", 0.0)
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.9) * 1.4 + st.get("breath", 0.0) * math.sin(t * 5.0) * 3
    outfit = st.get("outfit", "robe")
    arms = st.get("arms", "rest")
    if arms in ("behind_draw",):
        _arms(cv, c, s, P, st, who, dx, by, outfit)
    if female and not st.get("hat"):
        C.maya_hair_back(cv, c, s, st)
    elif female:
        cv.drawPath(ellipse(*_P(c, s, dx, 60), 74 * s, 80 * s), fill(P["hair_sh"]))
    # neck
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
    _torso(cv, c, s, P, who, outfit, dx, by, bot=st.get("bot", 440))
    tilt = st.get("tilt", 0.0)
    with Xf(cv, *_P(c, s, dx * 0.5, 60), rot=tilt):
        cv.translate(-_P(c, s, dx * 0.5, 60)[0], -_P(c, s, dx * 0.5, 60)[1])
        C.head(cv, c, s, P, st, female=female)
        _lines(cv, c, s, P, st, 0.55 if female else 0.85, female)
        if female:
            if st.get("hat"):
                _bobble(cv, c, s, P, st)
                for sd in (-1, 1):     # hair below the hat
                    cv.drawPath(ellipse(*_P(c, s, sd * 56 + dx * 0.4, 0), 18 * s, 46 * s), fill(P["hair"]))
            else:
                C.maya_hair_front(cv, c, s, st)
        else:
            PP._hair_m(cv, c, s, P, st, 0.0)
            if age >= 52:      # a little thinner at the temples
                for sd in (-1, 1):
                    cv.drawPath(ellipse(*_P(c, s, sd * 36 + dx, -70), 10 * s, 12 * s), fill(P["skin"], 0.8, blur=3 * s))
            _glasses(cv, c, s, st, big=age < 40)
        if st.get("tear", 0.0) > 0.4:
            D._tear_track(cv, c, s, st)
        if st.get("drop") is not None:
            k = clamp(st["drop"])
            x2, y2 = _P(c, s, -26 + turn * 13, 14 + 46 * ease_io(k))
            cv.drawPath(ellipse(x2, y2, 3.2 * s, 4.4 * s), fill("#e8f6ff", 0.85 * (1 - 0.6 * k)))
    if arms not in ("behind_draw",):
        _arms(cv, c, s, P, st, who, dx, by, outfit)


# ----------------------------------------------------------------- props held
def mug(cv, x, y, s, col="#c94c4c", steam=0.0, t=0.0, logo=None):
    """a coffee mug, (x, y) = the middle of its rim, s = scale (1 ~ 90 px tall)"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-38, 0, 76, 90, 12), fill(col, shader=lin((-38, 0), (38, 0), [shade(col, 1.15), col,
                                                                                         shade(col, 0.75)])))
        cv.drawPath(ellipse(0, 0, 38, 9), fill(shade(col, 0.7)))
        cv.drawPath(ellipse(0, 2, 33, 6), fill("#3b2419"))
        h = skia.Path()
        h.addOval(skia.Rect.MakeLTRB(28, 18, 62, 66))
        cv.drawPath(h, stroke(shade(col, 0.85), 10))
        if logo:      # a little white heart on the side
            cv.drawPath(heart_path(-4, 46, 26, 26), fill("#ffffff", 0.85))
        if steam > 0:
            for i in range(3):
                p = skia.Path()
                ph = t * 1.3 + i * 2.1
                x0 = -16 + 16 * i
                p.moveTo(x0, -6)
                p.cubicTo(x0 + 12 * math.sin(ph), -40, x0 - 12 * math.sin(ph + 1), -70, x0 + 8 * math.sin(ph + 2), -110)
                cv.drawPath(p, stroke("#ffffff", 7, a=0.22 * steam * (0.6 + 0.4 * math.sin(ph * 1.7)), blur=4))


def newspaper(cv, x, y, s, k=0.0, fold=0.0):
    """a broadsheet held open, (x, y) = the middle of its top edge"""
    with Xf(cv, x, y, s=s):
        w, h = 520, 640
        cv.drawPath(rrect(-w / 2 + 8, 10, w, h, 4), fill("#000", 0.25, blur=12))
        for sd in (-1, 1):
            pg = poly([(0, 0), (sd * w / 2, 14), (sd * w / 2, h + 8), (0, h)])
            cv.drawPath(pg, fill("#eeeae0" if sd < 0 else "#e6e1d5"))
        cv.drawLine(0, 0, 0, h, stroke("#b9b2a2", 2))
        f = skia.Font(skia.Typeface.MakeFromFile(SERIF_B), 44)
        cv.drawString("The Daily", -232, 64, f, fill("#222"))
        cv.drawString("Herald", 24, 64, f, fill("#222"))
        cv.drawLine(-240, 80, 240, 80, stroke("#333", 2))
        f2 = skia.Font(skia.Typeface.MakeFromFile(SANS_B), 24)
        cv.drawString("ICY ROADS", -232, 120, f2, fill("#333"))
        cv.drawString("AHEAD", -232, 148, f2, fill("#333"))
        cv.drawString("SNOW TO", 24, 120, f2, fill("#333"))
        cv.drawString("CONTINUE", 24, 148, f2, fill("#333"))
        for sd in (-1, 1):
            x0 = -236 if sd < 0 else 24
            cv.drawRect(skia.Rect.MakeXYWH(x0, 170, 200, 130), fill("#b9b4a8"))
            for k2 in range(14):
                cv.drawLine(x0, 320 + 20 * k2, x0 + 200 - 30 * hash01(k2, sd), 320 + 20 * k2, stroke("#8a857a", 5, a=0.7))


def manual(cv, x, y, s, rot=0.0):
    """'TOASTER OWNER'S MANUAL', open in his hands"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-190, -10, 380, 270, 6), fill("#000", 0.25, blur=10))
        cv.drawPath(rrect(-200, -20, 400, 270, 6), fill("#e9e6df"))
        cv.drawLine(0, -20, 0, 250, stroke("#b8b2a6", 3))
        f = skia.Font(skia.Typeface.MakeFromFile(SANS_B), 20)
        for sd in (-1, 1):
            x0 = -184 if sd < 0 else 16
            cv.drawString("3.2" if sd < 0 else "3.3", x0, 12, f, fill("#2a5a9a"))
            for k in range(8):
                cv.drawLine(x0, 34 + 24 * k, x0 + 168 - 40 * hash01(k, sd, 4), 34 + 24 * k, stroke("#8a8a8a", 4))
            cv.drawPath(rrect(x0 + 20, 150, 120, 70, 6), stroke("#5a6a7a", 3))     # a diagram
            cv.drawCircle(x0 + 80, 185, 18, stroke("#5a6a7a", 3))
        cv.drawRect(skia.Rect.MakeXYWH(-184, 56, 150, 14), fill("#fff06a", 0.75))     # highlighted


def manual_cover(cv, x, y, s, rot=0.0):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-150, -200, 300, 400, 8), fill("#000", 0.3, blur=10))
        cv.drawPath(rrect(-150, -200, 300, 400, 8), fill("#2a5a9a"))
        cv.drawRect(skia.Rect.MakeXYWH(-150, -120, 300, 150), fill("#f2efe6"))
        f = skia.Font(skia.Typeface.MakeFromFile(SANS_B), 40)
        f2 = skia.Font(skia.Typeface.MakeFromFile(SANS_B), 22)
        cv.drawString("TOASTER", -96, -60, f, fill("#2a5a9a"))
        cv.drawString("OWNER'S MANUAL", -100, -20, f2, fill("#333"))
        cv.drawString("Model T-200 · 148 pages", -120, 10, skia.Font(skia.Typeface.MakeFromFile(SANS), 18),
                      fill("#555"))
        cv.drawPath(rrect(-60, 60, 120, 90, 14), fill("#cfd6de"))
        for k in range(2):
            cv.drawRect(skia.Rect.MakeXYWH(-40 + 46 * k, 50, 30, 14), fill("#3a3a3a"))


def scraper(cv, x, y, s, rot=0.0, col="#2b78c8"):
    """an ice scraper with a foam grip; (x, y) = the grip end"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-14, -10, 28, 160, 12), fill("#2a2a2e"))
        for k in range(6):
            cv.drawLine(-14, 12 + 22 * k, 14, 12 + 22 * k, stroke("#46464c", 2))
        cv.drawPath(rrect(-10, 140, 20, 110, 6), fill(col))
        blade = poly([(-14, 240), (14, 240), (90, 380), (-90, 380)])
        cv.drawPath(blade, fill(col, shader=lin((0, 240), (0, 380), [shade(col, 1.2), col, shade(col, 0.8)])))
        cv.drawLine(-90, 380, 90, 380, stroke(shade(col, 1.45), 6))
        for k in range(4):
            cv.drawLine(-40 + 26 * k, 300, -48 + 32 * k, 370, stroke(shade(col, 0.8), 3, a=0.6))


def phone(cv, x, y, s, rot=0.0, screen=None, glow=1.0):
    """a phone, (x, y) = its centre; screen(cv, w, h) draws the display"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-80, -160, 160, 320, 24), fill("#1b1d22"))
        cv.save()
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-72, -150, 72, 150), 18, 18)
        cv.clipRRect(r, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeLTRB(-72, -150, 72, 150), fill("#0f1420"))
        if screen:
            cv.translate(-72, -150)
            screen(cv, 144, 300)
        cv.restore()
        cv.drawPath(rrect(-80, -160, 160, 320, 24), stroke("#3a3d44", 3))


def binoculars(cv, x, y, s, rot=0.0):
    with Xf(cv, x, y, s=s, rot=rot):
        for sd in (-1, 1):
            cv.drawPath(rrect(sd * 34 - 26, -30, 52, 86, 14), fill("#26282e"))
            cv.drawPath(ellipse(sd * 34, 60, 27, 12), fill("#15161a"))
            cv.drawPath(ellipse(sd * 34, 58, 18, 7), fill("#5a7aa8", 0.8))
        cv.drawPath(rrect(-14, -10, 28, 30, 6), fill("#3a3d44"))


# ----------------------------------------------------------------- arms
def _arms(cv, c, s, P, st, who, dx, by, outfit):
    arms = st.get("arms", "rest")
    k = st.get("k", 0.0)
    t = st.get("t", 0.0)
    female = who == "ruth"
    col, col_sh, _ = _cloth_cols(P, outfit)
    sw = 1.0 if female else 1.12
    L = (-100 * sw + dx, 150 + by)
    R = (100 * sw + dx, 150 + by)
    ring = st.get("ring", True)
    hold = st.get("holding")

    def arm(shp, el, hd, rot=None, open_k=0.5, flip=False, rg=False, holding=None):
        PP._arm(cv, c, s, shp, el, hd, P, col, col_sh, col_sh, 0.4, hand_rot=rot, open_k=open_k, ring=rg,
                flip=flip, holding=holding)

    if arms == "rest":
        return
    if arms == "mug":       # both hands round a mug at the chest
        my = st.get("mug_y", 250)
        arm(L, (-118 + dx, 330), (-40 + dx, my + 50), rot=70, open_k=0.2, rg=ring)
        mug(cv, *_P(c, s, dx, my), 1.3 * s / 0.75 * 0.75, st.get("mug_col", "#c94c4c"), st.get("steam", 1.0), t)
        arm(R, (118 + dx, 330), (44 + dx, my + 50), rot=-70, open_k=0.2, flip=True)
    elif arms == "offer":    # holding a mug out to the camera (her)
        u = smooth(k)
        arm(L, (-120 + dx, 330), (-60 + dx, 380), rot=40, open_k=0.2, rg=ring)
        hx, hy = lerp(60, 90, u) + dx, lerp(300, 200, u)
        mug(cv, *_P(c, s, hx - 10, hy - 40), lerp(1.1, 1.7, u) * s, st.get("mug_col", "#3f6fa8"), 1.0, t)
        arm(R, (130 + dx, 300), (hx + 40, hy + 30), rot=-60, open_k=0.25, flip=True)
    elif arms == "paper":    # a newspaper: k = 0 up (hiding the face), 0.5 his eyes over the top,
        # 1 lowered down out of sight (behind the table's edge)
        py = -140 + 370 * min(k, 0.5) / 0.5 * 0.5 if k <= 0.5 else 45 + 600 * ease_io((k - 0.5) / 0.5)
        if k <= 0.5:
            py = lerp(-140, 45, k / 0.5)
        # arms behind the paper, the hands gripping its side edges
        hy = py + 190
        for sd, shp in ((-1, L), (1, R)):
            arm(shp, (sd * 170 + dx, max(260, hy + 120)), (sd * 196 + dx, hy + 30), rot=sd * -80, open_k=0.15,
                flip=sd > 0, rg=False)
        newspaper(cv, *_P(c, s, dx, py), s * 0.8)
        for sd in (-1, 1):     # fingers curled over the front of the paper
            ex = sd * 208 + dx
            for j in range(4):
                fx0, fy0 = _P(c, s, ex - sd * 26, hy - 34 + j * 20)
                fx1, fy1 = _P(c, s, ex + sd * 8, hy - 34 + j * 20)
                cv.drawLine(fx0, fy0, fx1, fy1, stroke(P["skin_sh"], 19 * s))
                cv.drawLine(fx0, fy0, fx1, fy1, stroke(P["skin"], 15 * s))
    elif arms == "manual":
        my = st.get("book_y", 300)
        manual(cv, *_P(c, s, dx, my), s * 0.75, rot=st.get("book_rot", -4))
        arm(L, (-130 + dx, 330), (-130 + dx, my + 90), rot=60, open_k=0.4, rg=ring)
        arm(R, (130 + dx, 330), (130 + dx, my + 90), rot=-60, open_k=0.4, flip=True)
    elif arms == "scraper":   # holding up the ice scraper, proud
        u = smooth(k)
        arm(L, (-120 + dx, 330), (-60 + dx, 400), rot=40, open_k=0.2, rg=ring)
        hx, hy = 120 + dx, lerp(260, 120, u)
        scraper(cv, *_P(c, s, hx, hy + 30), s * 0.7, rot=180 + lerp(10, 25, u))
        arm(R, (150 + dx, 260), (hx, hy), rot=-20, open_k=0.1, flip=True)
    elif arms == "phone":     # Ruth: the phone in both hands, at the chest
        py = st.get("phone_y", 300)
        arm(L, (-110 + dx, 330), (-36 + dx, py + 70), rot=55, open_k=0.25, rg=ring)
        phone(cv, *_P(c, s, dx, py), s * 0.75, rot=st.get("phone_rot", 0.0), screen=st.get("screen"))
        arm(R, (110 + dx, 330), (36 + dx, py + 70), rot=-55, open_k=0.25, flip=True)
    elif arms == "heart":     # a hand on the heart
        arm(R, (90 + dx, 330), (-10 + dx, 240), rot=-110, open_k=0.6, flip=True)
    elif arms == "chin":
        arm(L, (-104 + dx, 330), (-24 + dx, 130), rot=10, open_k=0.2, rg=ring)
    elif arms == "binoculars":
        u = smooth(k)
        by2 = lerp(260, 10, u)
        binoculars(cv, *_P(c, s, dx, by2), s * 0.9)
        for sd, shp in ((-1, L), (1, R)):
            arm(shp, (sd * 130 + dx, lerp(320, 180, u)), (sd * 40 + dx, by2 + 50), rot=sd * 20, open_k=0.2,
                flip=sd > 0, rg=ring and sd < 0)
    elif arms == "wave":
        wv = math.sin(t * 2 * math.pi * 1.4) * 18
        arm(R, (150 + dx, 120), (128 + dx, -10), rot=wv, open_k=1.0, flip=True)
    elif arms in ("draw", "behind_draw"):
        # reaching towards the camera to draw on the glass: st draw_at = (x, y) of
        # the fingertip in screen pixels, press 0..1
        fx, fy = st.get("draw_at", (c[0], c[1] + 200 * s))
        shp = _P(c, s, *R) if not st.get("left") else _P(c, s, *L)
        el = (lerp(shp[0], fx, 0.45) + 30 * s, lerp(shp[1], fy, 0.5) + 60 * s)
        hs = st.get("hand_s", 2.2) * s
        wrist = (fx + 6 * hs, fy + 96 * hs)
        _sleeve_arm(cv, shp, el, wrist, col, col_sh, w=46 + 30 * st.get("near", 1.0), s=s,
                    cuff=st.get("cuff", col_sh))
        point_hand(cv, fx, fy, hs, st.get("hand_rot", -8), P, press=st.get("press", 1.0),
                   glove=st.get("glove"), ring=False)
    elif arms == "sleep":
        pass


# ================================================================= Tom, full length
def tom_full(cv, x, y, s, st):
    """Tom standing or walking in his dressing gown and unlaced boots, face
    centre at (x, y).  st: view ('front'|'back'), pose ('stand'|'walk'),
    phase, arm ('down'|'draw'|'wave'|'heart'), k (the drawing progress),
    torch (a little torch in his left hand), plus face keys."""
    P = st.get("pal_force") or tom_pal(st.get("age", 61), st.get("pal_over"))
    t = st.get("t", 0.0)
    c = (x, y)
    view = st.get("view", "front")
    pose = st.get("pose", "stand")
    ph = st.get("phase", 0.0)
    bob = abs(math.sin(ph * math.pi)) * 7 if pose == "walk" else 0.0
    col, col_sh, col_hi = P["robe"], P["robe_sh"], P["robe_hi"]
    # legs: pyjama trousers and boots
    for sd in (-1, 1):
        sw_k = math.sin(ph * math.pi + (0 if sd < 0 else math.pi)) if pose == "walk" else 0.0
        lift = max(0.0, sw_k) * 30
        foot_y = 1030 - lift
        leg = poly([_P(c, s, sd * 10, 640 + bob), _P(c, s, sd * 92, 640 + bob), _P(c, s, sd * 70, foot_y - 60),
                    _P(c, s, sd * 22, foot_y - 60)])
        cv.drawPath(leg, fill(P["pj"], shader=lin(_P(c, s, sd * 92, 0), _P(c, s, sd * 10, 0), [P["pj_sh"], P["pj"]])))
        bt = rrect(*_P(c, s, sd * 46 - 36, foot_y - 120), 72 * s, 130 * s, 18 * s)
        cv.drawPath(bt, fill(P["boot"]))
        cv.drawPath(ellipse(*_P(c, s, sd * 46 + (-10 if view == "front" else 0), foot_y + 4), 46 * s, 20 * s),
                    fill(P["boot"]))
        cv.drawPath(rrect(*_P(c, s, sd * 46 - 40, foot_y - 128), 80 * s, 22 * s, 8 * s), fill("#e9e2d4"))  # fleece
        cv.drawPath(ellipse(*_P(c, s, sd * 46, foot_y - 40), 14 * s, 30 * s), fill(P["boot_hi"], 0.5))
    # the gown, down to the knees
    sway = math.sin(ph * math.pi) * 10 if pose == "walk" else 0.0
    pts = [(-30, 86 + bob), (-96, 104 + bob), (-130, 170 + bob), (-136 + sway, 700 + bob), (136 + sway, 700 + bob),
           (130, 170 + bob), (96, 104 + bob), (30, 86 + bob)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 100), _P(c, s, 0, 700), [col_hi, col, col_sh])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for k in range(10):
        yy = 170 + 60 * k
        cv.drawLine(*_P(c, s, -160, yy + bob), *_P(c, s, 160, yy + bob), stroke(P["tartan"], 6 * s, a=0.45))
    for k in range(8):
        xx = -140 + 40 * k
        cv.drawLine(*_P(c, s, xx, 120), *_P(c, s, xx + sway * 0.5, 720), stroke(P["tartan2"], 3 * s, a=0.3))
    if view == "front":
        cv.drawPath(poly([_P(c, s, -34, 88 + bob), _P(c, s, 34, 88 + bob), _P(c, s, 4, 250), _P(c, s, -4, 250)]),
                    fill(P["shirt"]))
        for sd in (-1, 1):
            e = skia.Path()
            e.moveTo(*_P(c, s, sd * 40, 86 + bob))
            e.cubicTo(*_P(c, s, sd * 60, 160), *_P(c, s, sd * 30, 260), *_P(c, s, -sd * 6, 330))
            cv.drawPath(e, stroke(col_hi, 22 * s))
        cv.drawLine(*_P(c, s, -6, 330), *_P(c, s, 20 + sway * 0.4, 700 + bob), stroke(col_sh, 4 * s))
    else:
        cv.drawPath(rrect(*_P(c, s, -40, 80 + bob), 80 * s, 26 * s, 10 * s), fill(col_hi))
    cv.drawPath(rrect(*_P(c, s, -140, 360 + bob), 280 * s, 26 * s, 10 * s), fill(col_sh))
    cv.restore()
    # arms
    arm = st.get("arm", "down")
    swing = math.sin(ph * math.pi) * 24 if pose == "walk" else 0.0
    for sd in (-1, 1):
        sh = _P(c, s, sd * 112, 150 + bob)
        if arm in ("draw", "wave", "heart") and sd > 0:
            continue
        hd = _P(c, s, sd * 140 + sd * 4, 520 + bob - sd * swing)
        el = _P(c, s, sd * 140, 340 + bob - sd * swing * 0.4)
        _sleeve_arm(cv, sh, el, hd, col, col_sh, 50, s)
        cv.drawCircle(hd[0], hd[1] + 26 * s, 24 * s, fill(P["skin_sh"] if view == "back" else P["skin"]))
        if st.get("torch") and sd < 0:
            with Xf(cv, hd[0], hd[1] + 30 * s, rot=-10, s=s):
                cv.drawPath(rrect(-12, -10, 24, 80, 6), fill("#2b2b30"))
    if arm == "draw":
        # the right arm raised to the window, the hand tracing the heart
        k = st.get("k", 0.0)
        hx, hy = heart_point(k, 70, 70)
        sh = _P(c, s, 112, 150 + bob)
        hd = _P(c, s, 90 + hx, 120 + hy)
        el = _P(c, s, 190, 260)
        _sleeve_arm(cv, sh, el, hd, col, col_sh, 50, s)
        cv.drawCircle(*hd, 24 * s, fill(P["skin_sh"]))
    elif arm == "wave":
        wv = math.sin(t * 2 * math.pi * 1.3) * 26
        sh = _P(c, s, 112, 150 + bob)
        el = _P(c, s, 190, 60)
        hd = _P(c, s, 170 + wv, -90)
        _sleeve_arm(cv, sh, el, hd, col, col_sh, 50, s)
        cv.drawCircle(*hd, 26 * s, fill(P["skin"] if view == "front" else P["skin_sh"]))
    elif arm == "heart":
        sh = _P(c, s, 112, 150 + bob)
        el = _P(c, s, 150, 330)
        hd = _P(c, s, -30, 230)
        _sleeve_arm(cv, sh, el, hd, col, col_sh, 50, s)
        cv.drawCircle(*hd, 26 * s, fill(P["skin"]))
    # neck and head
    st2 = dict(st)
    st2["pal"] = P
    st2.setdefault("blink", blink_curve(t, 1.3))
    if view == "front":
        cv.drawPath(rrect(*_P(c, s, -14, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
        C.head(cv, c, s, P, st2, female=False)
        _lines(cv, c, s, P, st2, 0.85, False)
        PP._hair_m(cv, c, s, P, st2, 0.0)
        _glasses(cv, c, s, st2)
    else:
        tilt = st.get("tilt", 0.0)
        with Xf(cv, *_P(c, s, 0, 60), rot=tilt):
            hc = (0, -60 * s)
            cv.drawPath(rrect(-16 * s, 0, 32 * s, 40 * s, 10 * s), fill(P["skin_sh"]))
            for sd in (-1, 1):
                cv.drawPath(ellipse(sd * 52 * s, hc[1] + 2 * s, 10 * s, 17 * s), fill(P["skin_sh"]))
            cv.drawPath(ellipse(0, hc[1], 54 * s, 66 * s), fill(P["skin"]))
            hair = skia.Path()
            hair.moveTo(-52 * s, hc[1] - 6 * s)
            hair.cubicTo(-62 * s, hc[1] + 30 * s, -40 * s, hc[1] + 58 * s, 0, hc[1] + 58 * s)
            hair.cubicTo(40 * s, hc[1] + 58 * s, 62 * s, hc[1] + 30 * s, 52 * s, hc[1] - 6 * s)
            hair.cubicTo(50 * s, hc[1] - 70 * s, -50 * s, hc[1] - 70 * s, -52 * s, hc[1] - 6 * s)
            cv.drawPath(hair, fill(P["hair"], shader=lin((0, hc[1] - 66 * s), (0, hc[1] + 58 * s),
                                                          [P["hair_hi"], P["hair"], P["hair_sh"]])))
            for k in range(8):
                xx = (-40 + 11 * k) * s
                p2 = skia.Path()
                p2.moveTo(xx * 0.7, hc[1] - 40 * s)
                p2.quadTo(xx, hc[1] + 10 * s, xx * 0.85, hc[1] + 52 * s)
                cv.drawPath(p2, stroke(P["hair_sh"], 1.2 * s, a=0.45))
            # the glasses' arms over the ears
            for sd in (-1, 1):
                cv.drawLine(sd * 50 * s, hc[1] - 4 * s, sd * 54 * s, hc[1] + 12 * s, stroke("#6a4a32", 3 * s))


# ================================================================= the heart
def heart_path(cx, cy, w, h):
    """one stroke of a finger: from the dip at the top, round the left lobe,
    down to the point, up round the right lobe, back to the dip"""
    p = skia.Path()
    x, y = cx, cy - h * 0.22
    p.moveTo(x, y)
    p.cubicTo(cx - w * 0.08, cy - h * 0.62, cx - w * 0.62, cy - h * 0.62, cx - w * 0.5, cy - h * 0.08)
    p.cubicTo(cx - w * 0.42, cy + h * 0.25, cx - w * 0.1, cy + h * 0.38, cx, cy + h * 0.55)
    p.cubicTo(cx + w * 0.1, cy + h * 0.38, cx + w * 0.42, cy + h * 0.25, cx + w * 0.5, cy - h * 0.08)
    p.cubicTo(cx + w * 0.62, cy - h * 0.62, cx + w * 0.08, cy - h * 0.62, cx, cy - h * 0.22)
    return p


_HP = {}


def heart_point(k, w, h):
    """a point along the unit heart at progress k (0..1), relative to its centre"""
    key = (w, h)
    if key not in _HP:
        _HP[key] = skia.PathMeasure(heart_path(0, 0, w, h), False)
    pm = _HP[key]
    L = pm.getLength()
    pos, _ = pm.getPosTan(clamp(k) * L)
    return pos.x(), pos.y()


def heart_partial(cx, cy, w, h, k, wob=0.0, seed=0):
    """the first k (0..1) of the stroke, with a slight hand wobble"""
    full = heart_path(cx, cy, w, h)
    if wob > 0:
        pm = skia.PathMeasure(full, False)
        L = pm.getLength()
        n = 120
        p = skia.Path()
        for i in range(n + 1):
            u = i / n * clamp(k)
            pos, tan = pm.getPosTan(u * L)
            off = wob * (math.sin(u * 23 + seed) * 0.6 + math.sin(u * 51 + 2 * seed) * 0.4)
            px, py = pos.x() - tan.y() * off, pos.y() + tan.x() * off
            if i == 0:
                p.moveTo(px, py)
            else:
                p.lineTo(px, py)
        return p
    if k >= 1:
        return full
    pm = skia.PathMeasure(full, False)
    L = pm.getLength()
    p = skia.Path()
    pm.getSegment(0, clamp(k) * L, p, True)
    return p


# ================================================================= frost
_FROST = {}


def frost_tex(seed=0, w=W, h=H, scale=1.0):
    """a frost texture (float32 h x w, 0..1): soft patches, feathery crystal
    fronds and fine sparkle"""
    key = (seed, w, h, scale)
    if key in _FROST:
        return _FROST[key]
    rng = np.random.default_rng(seed)
    base = np.zeros((h, w), np.float32)
    for sz, amp in ((220, 0.5), (90, 0.3), (30, 0.2)):
        n = rng.random((h // sz + 3, w // sz + 3)).astype(np.float32)
        base += amp * cv2.resize(n, (w + 2 * sz, h + 2 * sz), interpolation=cv2.INTER_CUBIC)[sz:sz + h, sz:sz + w]
    base = (base - base.min()) / (base.max() - base.min() + 1e-6)
    # fronds: drawn with skia, branching from the window edges
    sf = new_surface(w, h)
    cv = sf.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 1))

    def frond(x, y, a, L, wdt, depth):
        if depth > 4 or L < 6:
            return
        x2, y2 = x + math.cos(a) * L, y + math.sin(a) * L
        cv.drawLine(x, y, x2, y2, stroke("#ffffff", wdt, a=0.55))
        nb = 5 if depth < 2 else 3
        for i in range(1, nb + 1):
            u = i / (nb + 1)
            bx, by_ = x + math.cos(a) * L * u, y + math.sin(a) * L * u
            for sd in (-1, 1):
                frond(bx, by_, a + sd * (0.9 + 0.3 * rng.random()), L * (0.38 + 0.12 * rng.random()) * (1 - u * 0.5),
                      wdt * 0.6, depth + 1)

    for i in range(int(26 * scale)):
        edge = rng.integers(4)
        if edge == 0:
            x, y, a = rng.random() * w, 0, math.pi / 2
        elif edge == 1:
            x, y, a = rng.random() * w, h, -math.pi / 2
        elif edge == 2:
            x, y, a = 0, rng.random() * h, 0
        else:
            x, y, a = w, rng.random() * h, math.pi
        frond(x, y, a + rng.uniform(-0.6, 0.6), rng.uniform(160, 420) * scale, 3.2, 0)
    for i in range(int(40 * scale)):
        frond(rng.random() * w, rng.random() * h, rng.uniform(0, 2 * math.pi), rng.uniform(40, 120), 2.0, 1)
    fr = to_bgr_float(sf)[..., 0]
    fr = cv2.GaussianBlur(fr, (0, 0), 1.2)
    sparkle = (rng.random((h, w)) > 0.9985).astype(np.float32)
    sparkle = cv2.GaussianBlur(sparkle, (0, 0), 1.0) * 6
    tex = np.clip(0.55 * base + 0.6 * fr + sparkle, 0, 1.6).astype(np.float32)
    _FROST[key] = tex
    return tex


def mask_from(draw_fn, blur=1.2):
    """an alpha mask (h x w float) from skia drawing in white"""
    sf = new_surface()
    cv = sf.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    draw_fn(cv)
    a = to_bgra_float(sf)[..., 3]
    if blur > 0:
        a = cv2.GaussianBlur(a, (0, 0), blur)
    return a


def frosted(outside, tex, region, clear, light_col=(1.0, 1.0, 1.0), amount=1.0, blur=22, glow=0.0,
            lit=None):
    """frosted glass over `outside` (BGR float): inside `region` (mask) the view
    is blurred and whitened by the frost texture, except where `clear` (mask)
    has been wiped by a finger.  The wiped lines get a wet rim."""
    small = cv2.resize(outside, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), blur / 4), (W, H), interpolation=cv2.INTER_LINEAR)
    lc = np.array(light_col, np.float32)[None, None, :]
    lum = cv2.GaussianBlur(cv2.resize(bl.mean(axis=2), (W // 8, H // 8)), (0, 0), 6)
    lum = cv2.resize(lum, (W, H))[..., None]
    if lit is not None:
        lum = lum + lit[..., None]
    a_f = np.clip((0.5 + 0.45 * tex) * amount, 0, 1)[..., None]
    if amount < 1.0:     # thinner frost: less blur too
        bl = cv2.addWeighted(bl, amount, outside, 1 - amount, 0)
    frost_col = lc * (0.32 + 0.9 * lum + glow) * (0.75 + 0.35 * tex[..., None])
    fro = bl * (1 - a_f) + frost_col * a_f
    m = np.clip(clear, 0, 1)[..., None]
    # a wet rim: a darker inner edge and a bright outer bead line
    edge = np.clip(cv2.GaussianBlur(clear, (0, 0), 4.0) - clear * 0.9, 0, 1)[..., None]
    glass = fro * (1 - m) + outside * m
    glass = glass * (1 - 0.35 * edge) + lc * 0.6 * edge * (0.5 + lum)
    r = np.clip(region, 0, 1)[..., None]
    return outside * (1 - r) + glass * r


# ================================================================= cars
CAR_HERS = "#b8322f"      # her red hatchback (now)
CAR_HIS = "#9ea4aa"       # his silver estate (boring, practical)
GLASS_IN = "#1b2130"      # a dark car interior seen through clear glass


def _car_shape(model):
    """profile outline (front to the left, x -500..500, ground y = 0) and
    the side windows, in car units"""
    if model == "wagon":
        body = [(-520, -70), (-526, -150), (-500, -200), (-300, -222), (-150, -372), (380, -382), (470, -370),
                (515, -300), (520, -150), (512, -60), (480, -40), (-480, -40)]
        wins = [[(-262, -236), (-140, -356), (40, -360), (40, -236)],
                [(60, -236), (60, -360), (270, -362), (270, -236)],
                [(290, -236), (290, -362), (440, -360), (480, -300), (480, -236)]]
    elif model == "sedan":
        body = [(-520, -70), (-526, -150), (-500, -200), (-280, -218), (-140, -350), (180, -352), (300, -230),
                (500, -215), (520, -150), (512, -60), (480, -40), (-480, -40)]
        wins = [[(-240, -232), (-128, -336), (20, -338), (20, -232)],
                [(40, -232), (40, -338), (168, -336), (270, -232)]]
    else:   # hatch
        body = [(-500, -70), (-506, -150), (-480, -190), (-250, -215), (-110, -350), (-80, -366), (250, -362),
                (330, -350), (430, -240), (470, -220), (495, -150), (490, -60), (470, -40), (-470, -40)]
        wins = [[(-215, -226), (-100, -338), (60, -340), (60, -226)],
                [(80, -226), (80, -340), (240, -338), (330, -300), (380, -232)]]
    return body, wins


def car(cv, x, y, s, model="hatch", col=CAR_HERS, face=-1, snow=1.0, frost=1.0, heart=0.0, heart_wob=0.0,
        P=None, t=0.0, lights=0.0, glass_col=GLASS_IN, heart_seed=0, wheel_snow=1.0):
    """a car in profile, (x, y) = the middle of its wheels on the ground,
    face -1: front to the left (the driver's side to us).  heart 0..1: how much
    of the heart has been drawn on the driver's (front) window"""
    P = P or light("morning")
    body, wins = _car_shape(model)
    amb = P["amb"]
    with Xf(cv, x, y, s=s, sx=-face):
        # shadow on the snow
        cv.drawPath(ellipse(0, -6, 560, 34), fill("#203050", 0.35, blur=14))
        bp = spline(body, tension=0.15)
        shine = shade(col, 1.25)
        cv.drawPath(bp, fill(col, shader=lin((0, -380), (0, -40), [shine, col, shade(col, 0.7)], [0, 0.45, 1])))
        # the belt line and the sills
        cv.drawLine(-480, -205, 480, -200, stroke(shade(col, 1.18), 5, a=0.8))
        cv.drawLine(-470, -70, 470, -70, stroke(shade(col, 0.6), 6))
        # windows (frost or clear)
        for i, wpts in enumerate(wins):
            wp = poly(wpts)
            cv.drawPath(wp, fill(glass_col))
            cv.save()
            cv.clipPath(wp, doAntiAlias=True)
            cv.drawPath(wp, fill(mix(glass_col, "#ffffff", 0.08)))
            if i == 0:
                # the seat's headrest and the wheel inside, dimly
                cv.drawPath(rrect(-20, -330, 60, 70, 18), fill(shade(glass_col, 1.5)))
                cv.drawCircle(-150, -250, 70, stroke(shade(glass_col, 1.7), 14))
            if frost > 0:
                cv.drawPath(wp, fill(mix("#dfe8f6", P["snow_hi"], 0.5), 0.85 * frost))
                for k in range(14):
                    xa = wpts[0][0] + (wpts[-1][0] - wpts[0][0] + 160) * hash01(k, i, 5) - 40
                    cv.drawLine(xa, -230, xa + 40 * (hash01(k, i, 6) - 0.5), -340, stroke("#ffffff", 2.5,
                                                                                         a=0.5 * frost))
                if i == 0 and heart > 0:
                    cxh = (wpts[0][0] + wpts[2][0]) / 2 + 30
                    hp = heart_partial(cxh, -284, 110, 96, heart, heart_wob, heart_seed)
                    cv.drawPath(hp, stroke(glass_col, 15))
                    cv.drawPath(hp, stroke("#ffffff", 3, a=0.5, blur=1.5))
            cv.restore()
            cv.drawPath(wp, stroke(shade(col, 0.45), 6))
        # door lines and handles, the mirror
        cv.drawLine(70, -226, 70, -60, stroke(shade(col, 0.6), 3))
        cv.drawLine(-230, -215, -240, -60, stroke(shade(col, 0.6), 3))
        cv.drawPath(rrect(-20, -190, 50, 12, 5), fill(shade(col, 0.55)))
        cv.drawPath(rrect(180, -190, 50, 12, 5), fill(shade(col, 0.55)))
        mir = poly([(-250, -232), (-205, -246), (-200, -212), (-246, -214)])
        cv.drawPath(mir, fill(shade(col, 0.85)))
        # lamps
        cv.drawPath(rrect(-505, -175, 40, 34, 10), fill("#fff3d0" if lights > 0 else "#dfe4ea"))
        if lights > 0:
            cv.drawCircle(-505, -158, 120, fill("#fff2c8", 0.25 * lights, blur=40))
        cv.drawPath(rrect(470, -190, 30, 50, 8), fill("#b52020"))
        # wheels
        for wx in (-310, 330):
            cv.drawCircle(wx, -76, 92, fill("#1a1b1f"))
            cv.drawCircle(wx, -76, 54, fill("#8b9097"))
            cv.drawCircle(wx, -76, 54, stroke("#5a5f66", 6))
            for a in range(5):
                aa = math.radians(72 * a)
                cv.drawLine(wx, -76, wx + 46 * math.cos(aa), -76 + 46 * math.sin(aa), stroke("#6a6f76", 8))
            cv.drawCircle(wx, -76, 14, fill("#4a4e55"))
            if wheel_snow > 0:   # snow banked against the tyres
                cv.drawPath(ellipse(wx, -8, 130, 34), fill(P["snow"], wheel_snow))
        # snow on the roof, the bonnet and the tailgate
        if snow > 0:
            top = [p for p in body if p[1] < -330]
            xa, xb = min(p[0] for p in top) - 10, max(p[0] for p in top) + 10
            ry = min(p[1] for p in top)
            cap = skia.Path()
            cap.moveTo(xa, ry + 22)
            cap.cubicTo(xa + 10, ry - 60 * snow, xb - 10, ry - 64 * snow, xb + 6, ry + 26)
            cap.cubicTo(xb - 40, ry + 10, xa + 40, ry + 8, xa, ry + 22)
            cv.drawPath(cap, fill(P["snow"], shader=lin((0, ry - 60), (0, ry + 20), [P["snow_hi"], P["snow"],
                                                                                    P["snow_sh"]])))
            for k in range(5):        # little drips of snow over the edge
                xx = lerp(xa + 40, xb - 40, k / 4) + 20 * hash01(k, 9)
                cv.drawPath(ellipse(xx, ry + 20, 12, 8), fill(P["snow"]))
            hood = skia.Path()
            hood.moveTo(-500, -186)
            hood.cubicTo(-460, -226 - 18 * snow, -300, -238 - 20 * snow, -250, -214)
            hood.lineTo(-250, -210)
            hood.cubicTo(-330, -216, -460, -200, -500, -180)
            cv.drawPath(hood, fill(P["snow"]))
            tail = [p for p in body if p[0] > 400 and p[1] < -200]
            if tail:
                tx, ty = tail[0]
                cv.drawPath(ellipse(tx + 10, ty - 6, 60, 16 * snow + 4), fill(P["snow"]))
        # the light of the scene on the paint
        cv.drawPath(bp, fill("#000000", 0.0))


# ================================================================= scenery
def pine(cv, x, y, h, P, snow=1.0, seed=0):
    """a snowy spruce, (x, y) = the foot of its trunk"""
    w = h * 0.42
    cv.drawRect(skia.Rect.MakeXYWH(x - h * 0.03, y - h * 0.1, h * 0.06, h * 0.1), fill(shade(P["far"], 0.7)))
    tiers = 5
    for i in range(tiers):
        u = i / tiers
        ty = y - h * 0.08 - h * 0.9 * u
        tw = w * (1 - u * 0.8)
        th = h * 0.32
        tri = poly([(x - tw, ty), (x + tw, ty), (x, ty - th)])
        cv.drawPath(tri, fill(P["far_hi"] if i % 2 else P["far"]))
        if snow > 0:
            sn = skia.Path()
            sn.moveTo(x - tw * 0.95, ty - 2)
            sn.quadTo(x - tw * 0.5, ty - th * 0.28, x, ty - th * 0.18)
            sn.quadTo(x + tw * 0.5, ty - th * 0.3, x + tw * 0.95, ty - 2)
            sn.quadTo(x, ty - th * 0.05, x - tw * 0.95, ty - 2)
            cv.drawPath(sn, fill(P["snow"], snow))


def far_house(cv, x, y, w, h, P, roof_col, wall_col, seed=0, lights=0.0, xmas=0.0, t=0.0):
    """a house across the road (gable to us), (x, y) = the middle of its base"""
    rh = h * 0.55
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y - h, x + w / 2, y), fill(wall_col))
    roof = poly([(x - w / 2 - 20, y - h), (x, y - h - rh), (x + w / 2 + 20, y - h)])
    cv.drawPath(roof, fill(roof_col))
    sn = poly([(x - w / 2 - 22, y - h + 4), (x, y - h - rh - 6), (x + w / 2 + 22, y - h + 4), (x + w / 2 - 10, y - h + 4),
               (x, y - h - rh + 30), (x - w / 2 + 10, y - h + 4)])
    cv.drawPath(sn, fill(P["snow"]))
    cv.drawPath(poly([(x - w / 2 - 22, y - h + 4), (x, y - h - rh - 6), (x + w / 2 + 22, y - h + 4)]),
                stroke(P["snow_hi"], 6))
    # windows
    for i in range(2):
        for j in range(2):
            wx = x - w * 0.27 + w * 0.54 * i
            wy = y - h * 0.78 + h * 0.42 * j
            on = lights * (1 if hash01(i, j, seed) > 0.45 else 0)
            col = mix(P["win"] if on else shade(wall_col, 0.55), P["win"], on)
            cv.drawRect(skia.Rect.MakeXYWH(wx - w * 0.09, wy, w * 0.18, h * 0.22), fill(col))
            if on:
                cv.drawCircle(wx, wy + h * 0.1, w * 0.24, fill(P["win"], 0.25 * on, blur=w * 0.08))
            cv.drawLine(wx, wy, wx, wy + h * 0.22, stroke(shade(wall_col, 0.8), 3))
    if xmas > 0:   # a string of coloured bulbs under the eaves
        cols = ["#ff5a5a", "#ffd25a", "#5ad1ff", "#7dff8a"]
        n = 9
        for i in range(n):
            u = i / (n - 1)
            bx = lerp(x - w / 2, x + w / 2, u)
            by = y - h + 10 + 10 * math.sin(u * math.pi * 4)
            tw = 0.6 + 0.4 * math.sin(t * 2.0 + i * 1.7 + seed)
            cv.drawCircle(bx, by, 5, fill(cols[(i + seed) % 4], xmas))
            cv.drawCircle(bx, by, 16, fill(cols[(i + seed) % 4], 0.3 * xmas * tw, blur=8))


def street_lamp(cv, x, y, h, P, on=1.0):
    cv.drawRect(skia.Rect.MakeXYWH(x - 8, y - h, 16, h), fill("#2a2f3a"))
    arm = skia.Path()
    arm.moveTo(x, y - h + 10)
    arm.quadTo(x, y - h - 50, x - 80, y - h - 40)
    cv.drawPath(arm, stroke("#2a2f3a", 12))
    cv.drawPath(poly([(x - 120, y - h - 44), (x - 40, y - h - 44), (x - 56, y - h - 20), (x - 104, y - h - 20)]),
                fill("#2a2f3a"))
    cv.drawPath(ellipse(x - 80, y - h - 18, 26, 8), fill(P["lamp"] if on else "#8a8f99"))
    if on > 0:
        # the cone of light and the pool on the snow
        cone = poly([(x - 106, y - h - 18), (x - 54, y - h - 18), (x + 120, y + 20), (x - 280, y + 20)])
        cv.drawPath(cone, fill(P["lamp"], 0.08 * on, blur=30))
        cv.drawCircle(x - 80, y - h - 18, 90, fill(P["lamp"], 0.35 * on, blur=40))
        cv.drawCircle(x - 80, y - h - 18, 26, fill("#ffffff", 0.8 * on, blur=8))
        cv.drawPath(ellipse(x - 80, y + 10, 260, 50), fill(P["lamp"], 0.28 * on, blur=30))


def fence(cv, x0, x1, y, P, gap=None):
    """a white picket fence with snow on it; gap = (xa, xb) for the gate"""
    col = shade(P["snow"], 0.92)
    x = x0
    while x < x1:
        if gap and gap[0] < x < gap[1]:
            x += 34
            continue
        cv.drawPath(poly([(x - 10, y), (x - 10, y - 90), (x, y - 104), (x + 10, y - 90), (x + 10, y)]),
                    fill(mix(col, "#ffffff", 0.2)))
        cv.drawPath(ellipse(x, y - 98, 12, 7), fill(P["snow_hi"]))
        x += 34
    for yy in (y - 70, y - 28):
        segs = [(x0, x1)] if not gap else [(x0, gap[0]), (gap[1], x1)]
        for a, b in segs:
            cv.drawRect(skia.Rect.MakeLTRB(a, yy - 6, b, yy + 6), fill(shade(col, 0.9)))
            cv.drawRect(skia.Rect.MakeLTRB(a, yy - 10, b, yy - 5), fill(P["snow_hi"], 0.9))


def snow_ground(cv, P, y0, x0=-1600, x1=2800, y1=3200, path=None, seed=0, glow=None):
    """the snow of the yard from y0 down; path: a list of (x, y, half width)
    points of the shovelled path; glow: (x, y, r, col, a) a pool of light"""
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill(P["snow"], shader=lin((0, y0), (0, y0 + 900),
                                                                                [P["snow_sh"], P["snow"],
                                                                                 P["snow_hi"]])))
    # soft drifts
    for i in range(14):
        dx = lerp(x0, x1, hash01(i, 21, seed))
        dy = y0 + 40 + 900 * hash01(i, 22, seed)
        cv.drawPath(ellipse(dx, dy, 240 + 200 * hash01(i, 23), 26 + 20 * hash01(i, 24)),
                    fill(P["snow_hi"], 0.35, blur=12))
        cv.drawPath(ellipse(dx + 40, dy + 30, 220, 18), fill(P["snow_sh"], 0.25, blur=12))
    if glow:
        gx, gy, gr, gc, ga = glow
        cv.drawPath(ellipse(gx, gy, gr, gr * 0.3), fill(gc, ga, blur=gr * 0.2))
    if path:
        pp = skia.Path()
        left = [(px - hw, py) for px, py, hw in path]
        right = [(px + hw, py) for px, py, hw in path][::-1]
        pts = left + right
        pp.moveTo(*pts[0])
        for q in pts[1:]:
            pp.lineTo(*q)
        pp.close()
        cv.drawPath(pp, fill(mix(P["road"], "#2a2a30", 0.35)))
        cv.save()
        cv.clipPath(pp, doAntiAlias=True)
        for i in range(60):   # a dusting of new snow on the paving
            px, py, hw = path[min(len(path) - 1, int(hash01(i, 31, seed) * len(path)))]
            cv.drawCircle(px + (hash01(i, 32, seed) - 0.5) * 2 * hw, py + 30 * (hash01(i, 33) - 0.5), 4,
                          fill(P["snow_hi"], 0.5))
        cv.restore()
        # the shovelled banks along both sides
        for side in (left, [(px + hw, py) for px, py, hw in path]):
            bk = skia.Path()
            bk.moveTo(*side[0])
            for q in side[1:]:
                bk.lineTo(*q)
            cv.drawPath(bk, stroke(P["snow_hi"], 16))


def stars(cv, P, t, rect, n=90, seed=0):
    a = P.get("stars", 0.0)
    if a <= 0:
        return
    x0, y0, x1, y1 = rect
    for i in range(n):
        tw = 0.5 + 0.5 * math.sin(t * (1.2 + hash01(i, 77)) + 6 * hash01(i, 78))
        cv.drawCircle(lerp(x0, x1, hash01(i, 75, seed)), lerp(y0, y1, hash01(i, 76, seed) ** 1.5),
                      1.0 + 1.6 * hash01(i, 79), fill("#ffffff", a * (0.35 + 0.5 * tw)))


# ================================================================= the yard (from the house)
FAR_BASE = 780
LAMP_X, LAMP_Y = 880, 930
FENCE_Y = 1010
TOMCAR = (660, 1190, 0.6)
HERCAR = (430, 1460, 0.86)
YARD_PATH = [(470, 3000, 160), (470, 2100, 130), (450, 1700, 110), (390, 1520, 90), (380, 1480, 80)]
D_SKY, D_FAR, D_ST, D_LAMP, D_FEN, D_TCAR, D_GROUND, D_CAR, D_NEAR = 0.05, 0.35, 0.5, 0.6, 0.7, 0.78, 0.85, 0.9, 1.0


def yard_bg(cv, cam, P, t, st):
    """everything behind her car: sky, the houses across the road, the street,
    the lamp, the fence, his car, the snow"""
    with cam.layer(cv, D_SKY):
        cv.drawRect(skia.Rect.MakeLTRB(-2000, -2000, 3200, FAR_BASE + 400),
                    fill("#000", shader=lin((0, -300), (0, FAR_BASE), [P["sky_top"], P["sky_bot"]])))
        stars(cv, P, t, (-800, -600, 1900, FAR_BASE - 200))
        if st.get("sun"):
            sx, sy, sr = st["sun"]
            cv.drawCircle(sx, sy, sr * 5, fill(P["key"], 0.25, blur=sr * 2))
            cv.drawCircle(sx, sy, sr, fill("#fff6e6"))
    with cam.layer(cv, D_FAR):
        lights = st.get("lights", 1.0 if st.get("tod") in ("night", "blue") else 0.0)
        for i in range(9):
            pine(cv, -700 + 330 * i + 60 * hash01(i, 3), FAR_BASE - 10, 360 + 160 * hash01(i, 4), P, seed=i)
        houses = [(-420, 300, 230, "#6b5450", "#d8c8b0"), (40, 340, 250, "#4e5a6e", "#c6b49a"),
                  (520, 320, 240, "#7a4a44", "#d6d0c4"), (980, 300, 230, "#55605a", "#c9b8a4"),
                  (1420, 340, 250, "#5c4c48", "#cfc2ae")]
        for i, (hx, hw, hh, rc, wc) in enumerate(houses):
            amb = P["amb"]
            wcol = mix(wc, P["house"], 0.55)
            far_house(cv, hx, FAR_BASE, hw, hh, P, mix(rc, P["house_sh"], 0.5), wcol, seed=i, lights=lights,
                      xmas=st.get("xmas", 1.0) * (1 if i % 2 == 0 else 0), t=t)
        cv.drawRect(skia.Rect.MakeLTRB(-2000, FAR_BASE - 4, 3200, FAR_BASE + 20), fill(P["snow_sh"]))
    with cam.layer(cv, D_ST):
        # the street: snowy, two tyre tracks
        cv.drawRect(skia.Rect.MakeLTRB(-2000, FAR_BASE + 10, 3200, FAR_BASE + 130), fill(P["road"]))
        for yy in (FAR_BASE + 50, FAR_BASE + 90):
            cv.drawLine(-2000, yy, 3200, yy + 4, stroke(shade(P["road"], 0.78), 12, a=0.7))
        cv.drawRect(skia.Rect.MakeLTRB(-2000, FAR_BASE + 128, 3200, FAR_BASE + 150), fill(P["snow_hi"]))
    with cam.layer(cv, D_LAMP):
        street_lamp(cv, LAMP_X, LAMP_Y, 640, P, st.get("lamp", 1.0 if st.get("tod") in ("night", "blue") else 0.0))
    with cam.layer(cv, D_FEN):
        cv.drawRect(skia.Rect.MakeLTRB(-2000, FENCE_Y - 60, 3200, FENCE_Y + 400), fill(P["snow"]))
        fence(cv, -900, 2000, FENCE_Y, P, gap=(560, 700))
    with cam.layer(cv, D_GROUND):
        lamp_on = st.get("lamp", 1.0 if st.get("tod") in ("night", "blue") else 0.0)
        snow_ground(cv, P, FENCE_Y + 40, path=YARD_PATH if st.get("path", True) else None,
                    glow=(LAMP_X - 40, FENCE_Y + 140, 420, P["lamp"], 0.3 * lamp_on) if lamp_on else None)
        porch = st.get("porch", 1.0 if st.get("tod") in ("night", "blue") else 0.0)
        if porch:     # the porch light falling on the snow from behind the camera
            cv.drawPath(ellipse(500, 2150, 700, 260), fill(P["win"], 0.22 * porch, blur=80))
    tc = st.get("tomcar", True)
    if tc:
        from toon import lit
        lamp_on = st.get("lamp", 1.0 if st.get("tod") in ("night", "blue") else 0.0)
        with cam.layer(cv, D_TCAR):
            with lit(cv, P["amb"], P["lamp"], 0.5 * lamp_on, cam.to_screen(D_LAMP, LAMP_X - 80, LAMP_Y - 500),
                     900 * cam.zoom):
                x, y, s = TOMCAR
                car(cv, x, y, s, "wagon", CAR_HIS, face=-1, P=P, snow=st.get("car_snow", 1.0), frost=1.0,
                    heart=st.get("his_heart", 0.0), heart_wob=2.5, heart_seed=3, t=t)
                if st.get("tom_far"):
                    tf = st["tom_far"]
                    tom_full(cv, *tf["xy"], tf["s"], dict(tf, t=t))


def render_yard(R, st, t):
    """the front yard from the house.  st: tod, cam, heart (0..1 on her
    window), his_heart, snowfall, tom (a tom_full state at the car, in yard
    world coordinates at depth D_CAR), tom_far (one at his car, D_TCAR),
    herc (False: her car is gone), extra [fn(cv, t)] at D_CAR, fog"""
    t = st.get("tw", t)
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "morning"))
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    yard_bg(cv, cam, P, t, st)
    img = to_bgr_float(s1)
    img = dof(img, st.get("bg_blur", 1.2), bokeh=0.6, thr=0.8)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    lamp_on = st.get("lamp", 1.0 if st.get("tod") in ("night", "blue") else 0.0)
    porch = st.get("porch", 1.0 if st.get("tod") in ("night", "blue") else 0.0)
    kpos = cam.to_screen(D_LAMP, LAMP_X - 80, LAMP_Y - 500) if lamp_on else cam.to_screen(D_CAR, 300, 300)
    with cam.layer(cv, D_CAR), lit(cv, P["amb"], P["lamp"] if lamp_on else P["key"],
                                   (0.55 * lamp_on + 0.25 * porch) if lamp_on else P["key_k"], kpos, 1300 * cam.zoom):
        if st.get("herc", True):
            x, y, s = HERCAR
            car(cv, x, y, s, "hatch", st.get("her_col", CAR_HERS), face=-1, P=P, snow=st.get("car_snow", 1.0),
                frost=st.get("frost", 1.0), heart=st.get("heart", 0.0), t=t, heart_seed=1)
        for fn in st.get("extra", []):
            fn(cv, t)
        if st.get("tom"):
            tm = st["tom"]
            # his shadow on the snow
            fx, fy = tm["xy"][0], tm["xy"][1] + 1030 * tm["s"]
            cv.drawPath(ellipse(fx, fy, 150 * tm["s"], 30 * tm["s"]), fill("#101830", 0.4, blur=10))
            tom_full(cv, *tm["xy"], tm["s"], dict(tm, t=t))
    img = over_premul(img, blur_rgba(to_bgra_float(s2), st.get("fg_blur", 0.0)))
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= through the driver's window
# the glass, seen from the driver's seat (screen px)
GLASS_POLY = [(70, 1500), (70, 430), (190, 330), (760, 318), (1010, 880), (1010, 1500)]
HEART_C = (540, 900)
HEART_WH = (560, 500)


def _glass_region():
    return mask_from(lambda cv: cv.drawPath(poly(GLASS_POLY), fill("#ffffff")), blur=1.0)


_GR = None


def glass_region():
    global _GR
    if _GR is None:
        _GR = _glass_region()
    return _GR


def _outside(cv, st, t, P):
    """what is behind the glass: the sky, lights in the dark, falling snow and
    (optionally) a person close to the window, drawing"""
    from toon import lit
    sky_top, sky_bot = st.get("sky", (P["sky_top"], P["sky_bot"]))
    cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [sky_top, sky_bot, P["snow_sh"]],
                                                                [0, 0.55, 1])))
    # lights beyond: the street lamp, house windows, the porch light
    lights = st.get("bokeh", [(820, 520, 150, P["lamp"], 0.55), (240, 760, 70, P["win"], 0.4),
                              (380, 700, 50, P["win"], 0.35), (900, 980, 90, P["win"], 0.3)])
    for (x, y, r, col, a) in lights:
        cv.drawCircle(x, y, r * 2.2, fill(col, a * 0.35, blur=r))
        cv.drawCircle(x, y, r * 0.6, fill(col, a, blur=r * 0.3))
    # the snowy yard far below the window line
    cv.drawRect(skia.Rect.MakeLTRB(0, 1350, W, H), fill(P["snow_sh"]))
    for (x, y, r, col, a) in st.get("backlight", []):     # a light behind them (the porch lamp)
        cv.drawCircle(x, y, r * 1.6, fill(col, a * 0.45, blur=r * 0.8))
        cv.drawCircle(x, y, r * 0.7, fill(col, a, blur=r * 0.35))
    who = st.get("who")
    if who:
        amb = st.get("who_amb", P["amb"])
        sil = who.get("sil", 0.0)
        if sil > 0:
            amb = tuple(lerp(a, 0.1, sil) for a in amb)
        key_pos = st.get("who_key_at", (880, 420))
        with lit(cv, amb, st.get("who_key", P["lamp"]), st.get("who_key_k", 0.55) * (1 - 0.7 * sil), key_pos, 900):
            person(cv, who["x"], who["y"], who["s"], dict(who, t=t))
        if sil > 0:   # a rim of light round the silhouette (the lamp behind them)
            pass


def _sharp_hand(img, st, who, P, t):
    """the hand pressed against the glass stays sharp through the frost (the
    fingertip touches it); the rest of the hand fades into the blur"""
    from toon import lit, over_premul
    female = who.get("who", "ruth") == "ruth"
    PW = who.get("pal_force") or (ruth_pal(who.get("pal_over")) if female else
                                  tom_pal(who.get("age", 61), who.get("pal_over")))
    col, col_sh, _ = _cloth_cols(PW, who.get("outfit", "robe"))
    fx, fy = who["draw_at"]
    hs = who.get("hand_s", 2.2) * who["s"]
    s4 = new_surface()
    c4 = s4.getCanvas()
    c4.clear(skia.Color4f(0, 0, 0, 0))
    amb = st.get("who_amb", P["amb"])
    sil = who.get("sil", 0.0) * 0.55
    if sil > 0:
        amb = tuple(lerp(a, 0.1, sil) for a in amb)
    with lit(c4, amb, st.get("who_key", P["lamp"]), st.get("who_key_k", 0.55) * (1 - 0.5 * sil),
             st.get("who_key_at", (880, 420)), 900):
        wrist = (fx + 6 * hs, fy + 96 * hs)
        fore = (wrist[0] + 40 * hs, wrist[1] + 120 * hs)
        _sleeve_arm(c4, fore, lerp2(fore, wrist, 0.5), wrist, col, col_sh, w=70, s=who["s"],
                    cuff=who.get("cuff", col_sh))
        point_hand(c4, fx, fy, hs, who.get("hand_rot", -8), PW, press=st.get("press", 1.0),
                   glove=who.get("glove"), ring=False)
    lay = to_bgra_float(s4)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - fx) ** 2 + ((yy - fy) * 0.8) ** 2) / (150 * hs)
    m = np.clip(1.25 - d, 0.0, 1.0) ** 1.4 * st.get("hand_sharp", 0.9)
    lay = lay * m[..., None]
    return over_premul(img, lay)


def lerp2(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def render_glass(R, st, t):
    """inside the car at the driver's window.  st: tod, who (a person() state
    outside, with arms 'draw'), heart (0..1 drawn), heart_c, heart_wh, wob,
    press (the finger on the glass), frost (amount), door (her car's colour,
    for the trim), cam drift (dx, dy, zoom), snowfall, interior light"""
    t = st.get("tw", t)
    from toon import blur_rgba, over_premul
    P = light(st.get("tod", "night"))
    zoom = st.get("zoom", 1.0)
    ddx, ddy = st.get("drift", (0.0, 0.0))
    hc = st.get("heart_c", HEART_C)
    hw, hh = st.get("heart_wh", HEART_WH)
    k = st.get("heart", 0.0)
    wob = st.get("wob", 3.0)
    seed = st.get("hseed", 0)
    # the fingertip follows the stroke
    who = st.get("who")
    if who and who.get("arms") == "draw" and who.get("follow", True):
        pm = skia.PathMeasure(heart_partial(hc[0], hc[1], hw, hh, 1.0, wob, seed), False)
        pos, _ = pm.getPosTan(clamp(k) * pm.getLength())
        who = dict(who, draw_at=(pos.x(), pos.y()))
        st = dict(st, who=who)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    _outside(cv, st, t, P)
    out = to_bgr_float(s1)
    # snow falling outside (sharp, then frosted with the rest)
    if st.get("snowfall", 0) > 0:
        s3 = new_surface()
        c3 = s3.getCanvas()
        c3.clear(skia.Color4f(0, 0, 0, 0))
        PP.draw_snow(c3, t, st["snowfall"], seed=st.get("seed", 4))
        out = over_premul(out, to_bgra_float(s3))
    region = glass_region()

    def clear_fn(cv):
        if k > 0:
            hp = heart_partial(hc[0], hc[1], hw, hh, k, wob, seed)
            cv.drawPath(hp, stroke("#ffffff", st.get("line_w", 50)))
        if who and who.get("arms") == "draw" and st.get("press", 1.0) > 0 and k < 1.0:
            fx, fy = who["draw_at"]
            cv.drawCircle(fx, fy, 30, fill("#ffffff", st.get("press", 1.0)))
        for i in range(st.get("wipes", 0)):
            pass

    clear = mask_from(clear_fn, blur=1.6)
    tex = frost_tex(st.get("frost_seed", 7))
    lc = st.get("frost_col", (1.0, 0.92, 0.82) if st.get("tod") == "night" else (1.0, 1.0, 1.0))
    img = frosted(out, tex, region, clear, light_col=lc, amount=st.get("frost", 1.0), blur=26,
                  glow=st.get("frost_glow", 0.05))
    if who and who.get("arms") == "draw" and st.get("hand_sharp", 0.9) > 0:
        img = _sharp_hand(img, st, who, P, t)
    # drips of melt from the wiped lines
    # the car's inside: door, trim, pillars, roof lining (in front of the glass)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    inner = st.get("inner", "#14171f")
    il = st.get("inner_light", 0.25)
    door = st.get("door", CAR_HERS)
    full = skia.Path()
    full.addRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H + 200))
    full.addPath(poly(GLASS_POLY))
    full.setFillType(skia.PathFillType.kEvenOdd)
    cv.drawPath(full, fill(inner))
    # roof lining
    cv.drawPath(poly([(-200, -200), (W + 200, -200), (W + 200, 300), (760, 300), (190, 312), (-200, 420)]),
                fill(mix(inner, "#9aa0aa", 0.35 * il + 0.1)))
    # the A-pillar (right) and the B-pillar (left)
    cv.drawPath(poly([(760, 300), (850, 300), (W + 200, 840), (W + 200, 1100), (1010, 880)]),
                fill(mix(inner, "#3a3f4a", 0.6)))
    cv.drawPath(rrect(-60, 380, 130, 1200, 30), fill(mix(inner, "#2a2e38", 0.6)))
    # the rubber seal and the door's painted edge on the window line
    cv.drawRect(skia.Rect.MakeLTRB(-200, 1490, W + 200, 1540), fill(mix(door, "#000", 0.55 - 0.3 * il)))
    cv.drawRect(skia.Rect.MakeLTRB(-200, 1500, W + 200, 1512), fill("#05060a"))
    # the door card: armrest, handle, window switch, speaker
    cv.drawRect(skia.Rect.MakeLTRB(-200, 1540, W + 200, H + 200),
                fill(inner, shader=lin((0, 1540), (0, H), [mix(inner, "#4a505c", 0.4 * il + 0.2), inner])))
    cv.drawPath(rrect(80, 1660, 700, 90, 40), fill(mix(inner, "#5a606c", 0.35 * il + 0.15)))
    cv.drawPath(rrect(560, 1600, 170, 44, 20), fill(mix(inner, "#8a909a", 0.5 * il + 0.2)))
    cv.drawPath(rrect(150, 1684, 90, 30, 10), fill("#0a0b0f"))
    for i in range(6):
        cv.drawCircle(860 + 22 * (i % 3), 1820 + 22 * (i // 3), 6, fill("#07080b"))
    cv.drawPath(full, stroke(mix(inner, "#ffffff", 0.06 + 0.1 * il), 4))
    fr = to_bgra_float(s2)
    img = over_premul(img, fr)
    img = D._overlays(img, {k2: v for k2, v in st.items() if k2 in ("rays",)}, t, None)
    return PP.finish(img, st)


# ================================================================= the heart on the window, from outside
FROST_POLY = [(60, 1420), (60, 560), (300, 300), (1020, 290), (1020, 1420)]


def render_frost(R, st, t):
    """a close-up of her driver's window from outside in the morning: the
    frosted glass, the heart wiped in it showing the dark car inside; the
    door's paint below, snow on the roof above.  st: tod, heart (0..1),
    door, cam (zoom, cx, cy), sparkle, hand (a gloved hand reaching in), wob"""
    t = st.get("tw", t)
    from toon import over_premul
    import toon_world as WD
    P = light(st.get("tod", "morning"))
    cam = st.get("cam") or WD.Camera()
    door = st.get("door", CAR_HERS)
    m = cam.matrix(1.0)
    # behind the glass: the car's inside, dark
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb(GLASS_IN))
    cv.concat(m)
    cv.drawRect(skia.Rect.MakeLTRB(-400, -400, W + 400, H + 400),
                fill("#000", shader=lin((0, 200), (0, 1500), ["#2a3346", GLASS_IN, "#0d1018"])))
    cv.drawPath(rrect(560, 500, 300, 900, 120), fill("#262c3a"))         # the seat back
    cv.drawPath(rrect(620, 360, 180, 190, 60), fill("#2b3242"))          # the headrest
    cv.drawCircle(200, 980, 260, stroke("#1e2330", 46))                  # the steering wheel
    cv.drawPath(rrect(-100, 1240, 1300, 400, 30), fill("#141822"))       # the dash
    out = to_bgr_float(s1)
    def region_fn(cv):
        cv.concat(m)
        cv.drawPath(poly(FROST_POLY), fill("#ffffff"))
    region = mask_from(region_fn, blur=1.0)
    hc = st.get("heart_c", (540, 860))
    hw, hh = st.get("heart_wh", (560, 500))
    k = st.get("heart", 1.0)

    def clear_fn(cv):
        cv.concat(m)
        if k > 0:
            cv.drawPath(heart_partial(hc[0], hc[1], hw, hh, k, st.get("wob", 3.0), st.get("hseed", 0)),
                        stroke("#ffffff", 50))

    clear = mask_from(clear_fn, blur=1.6 * cam.zoom)
    tex = frost_tex(st.get("frost_seed", 11))
    if cam.zoom != 1.0 or cam.cx != W / 2 or cam.cy != H / 2:
        tex = cv2.warpAffine(tex, np.float32([[m.getScaleX(), 0, m.getTranslateX()],
                                              [0, m.getScaleY(), m.getTranslateY()]]), (W, H),
                             borderMode=cv2.BORDER_REFLECT)
    sun = st.get("sun_lit", 0.35)
    img = frosted(out, tex, region, clear, light_col=(1.0, 1.0, 1.0), amount=1.0, blur=30, glow=0.45 + sun)
    # sparkle in the frost (sunlight)
    if st.get("sparkle", 1.0) > 0:
        rng = np.random.default_rng(int(t * 6))
        sp = (tex > 1.2).astype(np.float32) * (rng.random(tex.shape) > 0.7)
        sp = cv2.GaussianBlur(sp, (0, 0), 1.5) * 3 * st.get("sparkle", 1.0)
        img = img + (sp * region)[..., None] * np.array([1.0, 1.0, 1.0], np.float32)
    # the door, the roof edge with its snow, the mirror (on top)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    cv.concat(m)
    full = skia.Path()
    full.addRect(skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600))
    full.addPath(poly(FROST_POLY))
    full.setFillType(skia.PathFillType.kEvenOdd)
    cv.drawPath(full, fill(door, shader=lin((0, 200), (0, H), [shade(door, 1.3), door, shade(door, 0.7)])))
    cv.drawPath(poly(FROST_POLY), stroke("#15161a", 26))
    cv.drawPath(poly(FROST_POLY), stroke(shade(door, 0.6), 6))
    # the roof and its snow
    cv.drawRect(skia.Rect.MakeLTRB(-600, -600, W + 600, 250), fill(shade(door, 1.1)))
    snow = skia.Path()
    snow.moveTo(-600, 230)
    for i in range(14):
        x = -600 + 2300 * (i + 1) / 14
        snow.quadTo(x - 80, 120 - 40 * hash01(i, 5), x, 200 + 30 * hash01(i, 6))
    snow.lineTo(W + 600, -600)
    snow.lineTo(-600, -600)
    snow.close()
    cv.drawPath(snow, fill(P["snow"], shader=lin((0, 0), (0, 260), [P["snow_hi"], P["snow"], P["snow_sh"]])))
    # the door handle, low down
    cv.drawPath(rrect(560, 1620, 300, 60, 26), fill(shade(door, 0.55)))
    cv.drawPath(rrect(580, 1630, 260, 20, 10), fill(shade(door, 1.4), 0.6))
    # a highlight running along the door
    cv.drawRect(skia.Rect.MakeLTRB(-600, 1480, W + 600, 1500), fill("#ffffff", 0.25))
    from toon import lit
    fr = to_bgra_float(s2)
    amb = np.array(P["amb"][::-1], np.float32)
    fr[..., :3] *= amb
    img = over_premul(img, fr)
    if st.get("hand"):
        s4 = new_surface()
        c4 = s4.getCanvas()
        c4.clear(skia.Color4f(0, 0, 0, 0))
        c4.concat(m)
        st["hand"](c4, t)
        img = over_premul(img, to_bgra_float(s4))
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= the house (from the street)
HOUSE_GY = 1350


def house(cv, P, t, lights=1.0, porch=1.0, bed=0.0, xmas=1.0, ruth=None, chimney=True):
    """the house, straight on.  bed 0..1: the bedroom window (upstairs left) lit;
    ruth: a person() state drawn in it"""
    gy = HOUSE_GY
    wall = mix("#d9cdb4", P["house"], 0.45)
    wall_sh = shade(wall, 0.8)
    trim = mix("#f4efe6", P["snow"], 0.3)
    # chimney
    if chimney:
        cv.drawRect(skia.Rect.MakeLTRB(760, 520, 850, 760), fill(mix("#8a4a3a", P["house_sh"], 0.4)))
        cv.drawRect(skia.Rect.MakeLTRB(748, 500, 862, 530), fill(P["snow"]))
        for i in range(5):
            u = ((t * 0.25 + i / 5) % 1.0)
            cv.drawCircle(805 + 40 * math.sin(u * 5 + i) + 60 * u, 470 - 320 * u, 26 + 50 * u,
                          fill(P["fog"], 0.35 * (1 - u), blur=14))
    # walls (clapboard)
    cv.drawRect(skia.Rect.MakeLTRB(110, 850, 970, gy), fill(wall))
    for k in range(int((gy - 850) / 26)):
        y = 850 + 26 * k
        cv.drawLine(110, y, 970, y, stroke(wall_sh, 2, a=0.55))
    # roof
    roof = poly([(60, 870), (540, 560), (1020, 870)])
    cv.drawPath(roof, fill(mix("#5a4a4a", P["house_sh"], 0.5)))
    sn = skia.Path()
    sn.moveTo(46, 880)
    sn.lineTo(540, 540)
    sn.lineTo(1034, 880)
    sn.quadTo(1000, 900, 980, 880)
    for i in range(10):
        x = 980 - 92 * (i + 1)
        sn.quadTo(x + 46, 892 + 14 * hash01(i, 4), x, 876)
    sn.lineTo(540, 600)
    sn.close()
    cv.drawPath(sn, fill(P["snow"], shader=lin((0, 540), (0, 900), [P["snow_hi"], P["snow"], P["snow_sh"]])))
    for i in range(9):    # icicles
        x = 120 + 100 * i + 20 * hash01(i, 8)
        L = 20 + 40 * hash01(i, 9)
        cv.drawPath(poly([(x - 6, 882), (x + 6, 882), (x, 882 + L)]), fill(P["snow_hi"], 0.8))
    if xmas > 0:
        cols = ["#ff5a5a", "#ffd25a", "#5ad1ff", "#7dff8a"]
        for i in range(24):
            u = i / 23
            x = lerp(80, 1000, u)
            y = 890 + 8 * math.sin(u * math.pi * 10)
            tw = 0.6 + 0.4 * math.sin(t * 2.2 + i * 1.9)
            cv.drawCircle(x, y, 6, fill(cols[i % 4], xmas))
            cv.drawCircle(x, y, 22, fill(cols[i % 4], 0.35 * xmas * tw, blur=10))

    def window(x0, y0, x1, y1, on, inside=None):
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 16, y0 - 16, x1 + 16, y1 + 16), fill(trim))
        if on > 0:
            cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill(mix("#2a3048", P["win"], on)))
            cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#000", shader=rad(((x0 + x1) / 2, (y0 + y1) / 2),
                                                                                    (x1 - x0), ["#fff2c8", P["win"]]),
                                                                  a=0.6 * on))
            if inside:
                cv.save()
                cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
                inside(cv)
                cv.restore()
        else:
            cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill(mix("#2a3048", P["sky_bot"], 0.3)))
        cv.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke(trim, 10))
        cv.drawLine(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, stroke(trim, 10))
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 26, y1 + 10, x1 + 26, y1 + 34), fill(P["snow"]))
        if on > 0:
            cv.drawCircle((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 1.1, fill(P["win"], 0.18 * on, blur=60))

    def ruth_in(cv):
        if ruth:
            person(cv, ruth["x"], ruth["y"], ruth["s"], dict(ruth, t=t))
            cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill(P["win"], 0.12))

    window(230, 920, 430, 1080, bed, ruth_in if ruth else None)
    window(650, 920, 850, 1080, 0.0)
    window(190, 1150, 450, 1290, lights * 0.8)
    # the door, the porch roof, the light, the camera
    cv.drawRect(skia.Rect.MakeLTRB(590, 1150, 720, gy), fill(trim))
    cv.drawRect(skia.Rect.MakeLTRB(604, 1164, 706, gy), fill("#7a2a2a"))
    for k in range(2):
        cv.drawRect(skia.Rect.MakeLTRB(616, 1180 + 80 * k, 694, 1240 + 80 * k), stroke("#5a1e1e", 3))
    cv.drawCircle(690, 1260, 5, fill("#d9b04a"))
    cv.drawCircle(655, 1210, 30, stroke("#2f6a3a", 14))         # the wreath
    cv.drawCircle(655, 1240, 6, fill("#c0302a"))
    cv.drawPath(poly([(540, 1140), (770, 1140), (750, 1110), (560, 1110)]), fill(mix("#5a4a4a", P["house_sh"], 0.5)))
    cv.drawRect(skia.Rect.MakeLTRB(536, 1098, 774, 1114), fill(P["snow"]))
    for x in (556, 754):
        cv.drawRect(skia.Rect.MakeLTRB(x - 7, 1140, x + 7, gy), fill(trim))
    cv.drawPath(rrect(566, 1176, 16, 28, 5), fill("#2a2a2a"))
    cv.drawCircle(574, 1192, 9, fill(P["win"] if porch else "#8a8a7a"))
    if porch:
        cv.drawCircle(574, 1192, 120, fill(P["win"], 0.3 * porch, blur=50))
    cv.drawPath(rrect(732, 1230, 14, 30, 4), fill("#1a1a1e"))         # the porch camera
    cv.drawCircle(739, 1240, 3, fill("#5ab0ff"))
    # steps
    for k in range(3):
        cv.drawRect(skia.Rect.MakeLTRB(570 - 14 * k, gy + 18 * k, 740 + 14 * k, gy + 18 * (k + 1)), fill(
            P["snow"] if k else shade(P["snow"], 0.92)))
    # bushes
    for i, bx in enumerate((150, 300, 470, 840, 950)):
        cv.drawCircle(bx, gy - 20, 70, fill(mix("#2f4a3a", P["far"], 0.5)))
        cv.drawPath(ellipse(bx, gy - 70, 66, 30), fill(P["snow"]))


def render_house(R, st, t):
    """the house from the street.  st: tod, cam, bed (window lit), ruth
    (a person() state in it, house coordinates), tom (tom_full state, depth
    D_CAR), cars (True), snowfall"""
    t = st.get("tw", t)
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "night"))
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, D_SKY):
        cv.drawRect(skia.Rect.MakeLTRB(-2000, -2000, 3200, 1500),
                    fill("#000", shader=lin((0, -300), (0, 1300), [P["sky_top"], P["sky_bot"]])))
        stars(cv, P, t, (-800, -600, 1900, 700))
    with cam.layer(cv, D_FAR):
        for i in range(8):
            pine(cv, -800 + 360 * i + 80 * hash01(i, 13), 1240, 420 + 200 * hash01(i, 14), P, seed=i)
    with cam.layer(cv, 0.6):
        house(cv, P, t, lights=st.get("lights", 1.0), porch=st.get("porch", 1.0), bed=st.get("bed", 0.0),
              xmas=st.get("xmas", 1.0), ruth=st.get("ruth"))
        for p in st.get("porch_people", []):
            with lit(cv, P["amb"], P["win"], 0.5 * st.get("porch", 1.0), cam.to_screen(0.6, 574, 1192),
                     300 * cam.zoom):
                person(cv, p["x"], p["y"], p["s"], dict(p, t=t))
        if st.get("porch_people"):     # the porch rail in front of them
            trim = mix("#f4efe6", P["snow"], 0.3)
            cv.drawRect(skia.Rect.MakeLTRB(440, 1268, 588, 1280), fill(trim))
            cv.drawRect(skia.Rect.MakeLTRB(440, 1262, 588, 1269), fill(P["snow_hi"]))
            for k in range(8):
                cv.drawRect(skia.Rect.MakeLTRB(446 + 19 * k, 1280, 452 + 19 * k, 1350), fill(trim))
            cv.drawRect(skia.Rect.MakeLTRB(440, 1340, 588, 1350), fill(trim))
    with cam.layer(cv, 0.75):
        snow_ground(cv, P, 1420, path=[(655, 1420, 70), (640, 1800, 110), (600, 2600, 160)])
    img = dof(to_bgr_float(s1), st.get("bg_blur", 1.0), bokeh=0.6, thr=0.8)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, D_CAR), lit(cv, P["amb"], P["win"], 0.4, cam.to_screen(0.6, 574, 1192), 900 * cam.zoom):
        if st.get("cars", True):
            car(cv, 40, 1820, 0.62, "hatch", CAR_HERS, face=1, P=P, heart=0.0, t=t)
            car(cv, 1080, 1760, 0.56, "wagon", CAR_HIS, face=1, P=P, heart=0.0, t=t)
        if st.get("tom"):
            tm = st["tom"]
            fx, fy = tm["xy"][0], tm["xy"][1] + 1030 * tm["s"]
            cv.drawPath(ellipse(fx, fy, 150 * tm["s"], 30 * tm["s"]), fill("#101830", 0.4, blur=10))
            tom_full(cv, *tm["xy"], tm["s"], dict(tm, t=t))
    img = over_premul(img, to_bgra_float(s2))
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= the kitchen
WALL_K = "#efe1c4"


def radiator(cv, x, y, w, h, P=None):
    cv.drawRect(skia.Rect.MakeLTRB(x, y, x + w, y + h), fill("#ecebe6"))
    n = int(w / 34)
    for i in range(n):
        xx = x + 10 + i * (w - 20) / n
        cv.drawPath(rrect(xx, y + 12, (w - 20) / n - 6, h - 24, 8), fill("#f7f6f2"))
        cv.drawLine(xx + 4, y + 16, xx + 4, y + h - 16, stroke("#cfcdc6", 3))
    cv.drawRect(skia.Rect.MakeLTRB(x - 6, y - 12, x + w + 6, y + 4), fill("#dcdad3"))
    cv.drawRect(skia.Rect.MakeLTRB(x, y + h, x + w, y + h + 8), fill("#000", 0.2, blur=4))


def gloves(cv, x, y, s, t=0.0, wet=1.0):
    """his brown leather gloves drying over the radiator, (x, y) = where they hang"""
    with Xf(cv, x, y, s=s):
        for i, (gx, rot) in enumerate(((-70, -8), (60, 10))):
            with Xf(cv, gx, 0, rot=rot):
                g = skia.Path()
                g.moveTo(-40, -30)
                g.lineTo(40, -30)
                g.lineTo(44, 90)
                for f in range(4):
                    fx = 36 - 22 * f
                    g.lineTo(fx, 150 + 10 * (f in (1, 2)))
                    g.quadTo(fx - 9, 166 + 10 * (f in (1, 2)), fx - 18, 150 + 10 * (f in (1, 2)))
                g.lineTo(-48, 84)
                g.close()
                cv.drawPath(g, fill("#6b4428", shader=lin((0, -30), (0, 160), ["#7a5030", "#5a3820"])))
                cv.drawPath(g, stroke("#3e2614", 2))
                if wet > 0:    # dark wet patches, a drip
                    cv.drawPath(ellipse(4, 110, 34, 26), fill("#2e1a0c", 0.45 * wet, blur=8))
                    u = (t * 0.6 + i * 0.5) % 1.0
                    cv.drawPath(ellipse(-4 + 8 * i, 170 + 120 * u ** 2, 4, 6), fill("#cfe6ff", 0.8 * wet * (1 - u)))
                cv.drawRect(skia.Rect.MakeLTRB(-40, -30, 40, -6), fill("#e9e0d0"))     # fleece cuff


def jar(cv, x, y, s, label, col="#f2e6cc"):
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-50, -140, 100, 140, 14), fill("#dfe9ee", 0.55))
        cv.drawPath(rrect(-46, -100, 92, 96, 10), fill(col))
        cv.drawPath(rrect(-54, -160, 108, 28, 8), fill("#b8863e"))
        cv.drawPath(rrect(-40, -80, 80, 24, 4), fill("#1c1c1c"))            # a label-maker label
        f = skia.Font(skia.Typeface.MakeFromFile(MONO_B), 15)
        wdt = f.measureText(label)
        cv.drawString(label, -wdt / 2, -63, f, fill("#ffffff"))


def coffee_maker(cv, x, y, s, t=0.0, full=1.0, steam=1.0):
    """(x, y) = the middle of its base on the counter"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-110, -420, 220, 420, 18), fill("#2a2b30"))
        cv.drawPath(rrect(-100, -410, 200, 80, 12), fill("#3a3b42"))
        cv.drawCircle(70, -60, 8, fill("#ff4a3a"))
        cv.drawCircle(70, -60, 20, fill("#ff4a3a", 0.35, blur=8))
        # the glass jug
        jug = skia.Path()
        jug.moveTo(-80, -240)
        jug.lineTo(60, -240)
        jug.quadTo(90, -120, 70, -30)
        jug.lineTo(-90, -30)
        jug.quadTo(-100, -120, -80, -240)
        cv.drawPath(jug, fill("#cfdbe2", 0.35))
        cv.save()
        cv.clipPath(jug, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeLTRB(-120, lerp(-30, -200, full), 120, 0), fill("#3a2214"))
        cv.restore()
        cv.drawPath(jug, stroke("#e8f0f4", 4, a=0.7))
        cv.drawPath(rrect(60, -200, 50, 120, 20), stroke("#1a1b1f", 14))
        if steam > 0:
            for i in range(3):
                p = skia.Path()
                ph = t * 1.2 + i * 2.0
                x0 = -40 + 30 * i
                p.moveTo(x0, -250)
                p.cubicTo(x0 + 14 * math.sin(ph), -300, x0 - 14 * math.sin(ph + 1), -340, x0 + 10 * math.sin(ph + 2),
                          -390)
                cv.drawPath(p, stroke("#ffffff", 9, a=0.2 * steam, blur=5))


def toaster(cv, x, y, s):
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-130, -170, 260, 170, 40), fill("#c9ccd1", shader=lin((-130, 0), (130, 0),
                                                                                ["#8f949b", "#eef0f3", "#a8adb4"])))
        for k in range(2):
            cv.drawPath(rrect(-90 + 100 * k, -176, 80, 14, 6), fill("#2a2a2e"))
        cv.drawPath(rrect(110, -120, 30, 16, 6), fill("#2a2a2e"))
        cv.drawPath(rrect(-60, -70, 120, 24, 6), fill("#fff3a0"))     # a sticky note
        f = skia.Font(skia.Typeface.MakeFromFile(SANS_B), 16)
        cv.drawString("Setting 3!", -44, -52, f, fill("#2a3f6a"))


def wall_window(cv, rect, P, t, snow_sill=1.0, sky=None, inner=None):
    """a kitchen window: the outside (dark or bright), snow on the outer sill,
    flakes falling past, the frame; inner(cv) draws the view instead"""
    x0, y0, x1, y1 = rect
    r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
    cv.save()
    cv.clipRect(r)
    if inner:
        inner(cv)
    else:
        top, bot = sky or (P["sky_top"], P["sky_bot"])
        cv.drawRect(r, fill("#000", shader=lin((0, y0), (0, y1), [top, bot])))
        for i in range(5):
            pine(cv, x0 + (x1 - x0) * (i + 0.5) / 5, y1 - 40, 220 + 80 * hash01(i, 41), P, seed=i)
        cv.drawRect(skia.Rect.MakeLTRB(x0, y1 - 50, x1, y1), fill(P["snow"]))
        for i in range(30):
            u = (t * 0.12 + hash01(i, 43)) % 1.0
            cv.drawCircle(x0 + (x1 - x0) * hash01(i, 44) + 20 * math.sin(t + i), y0 + (y1 - y0) * u, 3 + 3 * hash01(i, 45),
                          fill("#ffffff", 0.7))
    cv.restore()
    if snow_sill:
        cv.drawPath(ellipse((x0 + x1) / 2, y1 - 6, (x1 - x0) / 2, 18), fill(P["snow_hi"], snow_sill))
    fc = "#f4efe6"
    cv.drawRect(r, stroke(fc, 26))
    cv.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke(fc, 14))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 40, y1 + 6, x1 + 40, y1 + 38), fill(shade(fc, 0.95)))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 40, y1 + 38, x1 + 40, y1 + 50), fill(shade(fc, 0.7)))


def table_top(cv, y, P=None, items=None, t=0.0):
    """the kitchen table, its near edge across the bottom of the frame"""
    cv.drawRect(skia.Rect.MakeLTRB(-400, y, W + 400, H + 400),
                fill("#000", shader=lin((0, y), (0, y + 500), ["#b07a4a", "#8a5a34"])))
    for k in range(6):
        cv.drawLine(-400, y + 30 + 70 * k, W + 400, y + 40 + 70 * k, stroke("#7a4a28", 2, a=0.35))
    cv.drawRect(skia.Rect.MakeLTRB(-400, y - 4, W + 400, y + 6), fill("#c99060"))


def render_kitchen(R, st, t):
    """inside, the kitchen.  st: view ('window': the window, the radiator and
    his gloves, the jar shelf, behind the table | 'counter': the coffee
    maker, the toaster, the cabinets, the door to the hall with his boots),
    tod (outside), cam, people [person() states, kitchen coords, drawn
    before the table], table (y of the table's edge, or None), front
    [fn(cv, t)] drawn after the table (mugs, the phone), clock (h, m),
    bg_blur, lamp (the light over the table, 0..1)"""
    t = st.get("tw", t)
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "blue"))
    cam = st.get("cam") or WD.Camera()
    view = st.get("view", "window")
    inside = st.get("inside", (1.0, 0.95, 0.88) if st.get("tod") in ("night", "blue") else (1.0, 0.99, 0.96))
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.85), lit(cv, inside, "#ffd9a0", st.get("lamp", 0.35), cam.to_screen(0.85, 540, 200), 1500):
        D.wallpaper(cv, -1200, -1400, 2400, 2600, WALL_K, "stripe")
        if view == "window":
            wall_window(cv, (300, 300, 800, 860), P, t)
            # café curtains on the lower half
            for sd in (-1, 1):
                cx0 = 300 if sd < 0 else 550
                cv.drawRect(skia.Rect.MakeLTRB(cx0, 590, cx0 + 250, 860), fill("#c94c4c", 0.85))
                for i in range(6):
                    for j in range(6):
                        if (i + j) % 2 == 0:
                            cv.drawRect(skia.Rect.MakeXYWH(cx0 + 42 * i, 590 + 45 * j, 42, 45), fill("#ffffff", 0.35))
            cv.drawLine(280, 590, 820, 590, stroke("#b8863e", 8))
            radiator(cv, 330, 990, 440, 230)
            gloves(cv, 550, 990, 0.62, t, wet=st.get("wet", 1.0))
            # the shelf of labelled jars
            cv.drawRect(skia.Rect.MakeLTRB(860, 560, 1300, 580), fill("#8a5a34"))
            for i, lb in enumerate(("SUGAR", "FLOUR", "RICE")):
                jar(cv, 920 + 120 * i, 560, 0.8, lb)
            cv.drawRect(skia.Rect.MakeLTRB(-260, 640, 200, 660), fill("#8a5a34"))
            for i, lb in enumerate(("TEA", "COFFEE")):
                jar(cv, -150 + 130 * i, 640, 0.8, lb, col="#d9c2a0" if i else "#e9e0c8")
            hh, mm = st.get("clock", (6, 45))
            D.wall_clock(cv, 120, 300, 90, hh, mm)
        else:
            # upper cabinets, tiles, counter, lower cabinets; the hall door on the right
            cv.drawRect(skia.Rect.MakeLTRB(-400, 120, 900, 560), fill("#a8774a"))
            for i in range(5):
                x = -380 + 260 * i
                cv.drawPath(rrect(x, 140, 240, 400, 8), fill("#b8875a"))
                cv.drawPath(rrect(x + 20, 160, 200, 360, 6), stroke("#8a5a34", 4))
                cv.drawPath(rrect(x + 200, 470, 12, 40, 5), fill("#d9c9a0"))
            for j in range(9):
                for i in range(16):
                    x = -400 + 84 * i + (42 if j % 2 else 0)
                    cv.drawPath(rrect(x, 580 + 46 * j, 80, 42, 4), fill("#f3f1ea"))
            cv.drawRect(skia.Rect.MakeLTRB(-400, 1000, 900, 1050), fill("#5a5f66"))
            cv.drawRect(skia.Rect.MakeLTRB(-400, 1050, 900, 1700), fill("#a8774a"))
            for i in range(5):
                x = -380 + 260 * i
                cv.drawPath(rrect(x, 1080, 240, 560, 8), fill("#b8875a"))
                cv.drawPath(rrect(x + 90, 1110, 60, 12, 5), fill("#d9c9a0"))
            coffee_maker(cv, 560, 1000, 0.9, t, full=st.get("coffee", 1.0), steam=st.get("steam", 1.0))
            toaster(cv, 180, 1000, 0.9)
            cv.drawPath(ellipse(-120, 1000, 120, 26), fill("#d9d0c0"))       # the fruit bowl
            for i in range(4):
                cv.drawCircle(-180 + 40 * i, 970 - 10 * (i % 2), 34, fill(("#e0a43a", "#c9402a", "#8ab04a", "#e0a43a")[i]))
            # the hall doorway: his coat on the hook, his boots on the mat, a puddle
            cv.drawRect(skia.Rect.MakeLTRB(920, 200, 1400, 1800), fill("#4a4036"))
            cv.drawRect(skia.Rect.MakeLTRB(900, 180, 940, 1800), fill("#f4efe6"))
            cv.drawPath(rrect(990, 420, 200, 520, 60), fill(TOM["coat"]))
            cv.drawPath(rrect(1020, 400, 140, 60, 20), fill("#a33a3a"))      # his scarf
            cv.drawRect(skia.Rect.MakeLTRB(940, 1640, 1300, 1700), fill("#7a5a3a"))
            cv.drawPath(ellipse(1100, 1690, 170, 26), fill("#cfe0f0", 0.5 * st.get("wet", 1.0)))
            for i in range(2):
                bx = 1030 + 120 * i
                cv.drawPath(rrect(bx - 40, 1520, 80, 160, 18), fill(TOM["boot"]))
                cv.drawPath(ellipse(bx - 10, 1676, 60, 22), fill(TOM["boot"]))
                cv.drawPath(rrect(bx - 44, 1510, 88, 26, 10), fill("#e9e2d4"))
                cv.drawPath(ellipse(bx, 1530, 40, 12), fill("#ffffff", 0.9 * st.get("wet", 1.0)))  # snow on the cuffs
    img = dof(to_bgr_float(s1), st.get("bg_blur", 6.0), bokeh=0.4, thr=0.9)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, 1.0), lit(cv, inside, "#ffe2b0", 0.3, cam.to_screen(1.0, 540, 0), 1600):
        for p in st.get("people", []):
            person(cv, p["x"], p["y"], p["s"], dict(p, t=t))
        if st.get("table") is not None:
            table_top(cv, st["table"])
        for fn in st.get("front", []):
            fn(cv, t)
    img = over_premul(img, blur_rgba(to_bgra_float(s2), st.get("blur", 0.0)))
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= the sitting room at night
def render_lounge(R, st, t):
    """her armchair by the window.  st: tod ('night' | 'morning'), clock
    (h, m), ruth (a person() state, seated in the chair), blanket (0..1),
    heart (on the car out of the window), cam, lamp (on), tom (a tom_full in
    the yard, seen through the window: yard coords)"""
    t = st.get("tw", t)
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    tod = st.get("tod", "night")
    P = light(tod)
    cam = st.get("cam") or WD.Camera()
    lamp = st.get("lamp", 1.0 if tod == "night" else 0.0)
    inside = (0.62, 0.6, 0.66) if tod == "night" else (1.0, 0.98, 0.97)
    WX0, WY0, WX1, WY1 = 560, 330, 1040, 1150
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))

    def view(c2):
        # the yard through the window (scaled down), with her car and the heart
        c2.translate(WX0 - 20, WY0 - 330)
        c2.scale(0.62, 0.62)
        yst = dict(tod=tod, lights=1.0 if tod == "night" else 0.0, xmas=1.0)
        yard_bg(c2, WD.Camera(), P, t, yst)
        with lit(c2, P["amb"], P["lamp"], 0.5 * (tod == "night"), (WX1, WY0), 900):
            x, y, s = HERCAR
            car(c2, x, y, s, "hatch", CAR_HERS, face=-1, P=P, heart=st.get("heart", 0.0), t=t)
            if st.get("tom"):
                tm = st["tom"]
                tom_full(c2, *tm["xy"], tm["s"], dict(tm, t=t))
        PP.draw_snow(c2, t, st.get("snowfall", 0.6) * (tod == "night"), seed=2)

    with cam.layer(cv, 0.85):
        with lit(cv, inside, "#ffc985", 0.55 * lamp, cam.to_screen(0.85, 140, 1100), 900):
            D.wallpaper(cv, -1200, -1400, 2400, 2600, "#bcc6d8" if tod == "night" else "#d6dbe8", "sprig", seed=3)
            hh, mm = st.get("clock", (2, 0))
            D.wall_clock(cv, 290, 360, 80, hh, mm)
        wall_window(cv, (WX0, WY0, WX1, WY1), P, t, snow_sill=0.0, inner=view)
        with lit(cv, inside, "#ffc985", 0.4 * lamp, cam.to_screen(0.85, 140, 1100), 900):
            for sd in (-1, 1):   # long curtains
                cx = WX0 - 30 if sd < 0 else WX1 + 30
                cv.drawPath(rrect(cx - 70, WY0 - 90, 140, 1500, 30), fill("#6a4a6a"))
                for k in range(4):
                    cv.drawLine(cx - 50 + 33 * k, WY0 - 80, cx - 52 + 34 * k, WY0 + 1400, stroke("#4e3450", 3, a=0.6))
            cv.drawRect(skia.Rect.MakeLTRB(WX0 - 160, WY0 - 104, WX1 + 160, WY0 - 86), fill("#5a3e2a"))
            cv.drawRect(skia.Rect.MakeLTRB(-1200, 1760, 2400, 2600), fill("#6b5444"))
            cv.drawPath(ellipse(420, 1840, 560, 90), fill("#8a4a4a"))           # the rug
    img = dof(to_bgr_float(s1), st.get("bg_blur", 2.0), bokeh=0.6, thr=0.85)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, 1.0), lit(cv, inside, "#ffc985", 0.6 * lamp, cam.to_screen(1.0, 120, 1150), 1000):
        D.armchair(cv, 330, 1800, 0.86, "back", col="#6f8f86")
        r = st.get("ruth")
        if r:
            person(cv, r["x"], r["y"], r["s"], dict(r, t=t))
        bk = st.get("blanket", 0.0)
        if bk > 0:     # a tartan blanket tucked round her (someone put it there)
            bl = skia.Path()
            bl.moveTo(110, 1330)
            bl.cubicTo(220, 1280, 440, 1290, 560, 1340)
            bl.lineTo(600, 1700)
            bl.lineTo(80, 1720)
            bl.close()
            cv.saveLayerAlpha(None, int(255 * bk))
            cv.drawPath(bl, fill("#2f5a3e"))
            cv.save()
            cv.clipPath(bl, doAntiAlias=True)
            for k in range(12):
                cv.drawLine(40 + 50 * k, 1150, 40 + 50 * k, 1750, stroke("#b0383a", 12, a=0.7))
                cv.drawLine(0, 1180 + 50 * k, 700, 1180 + 50 * k, stroke("#b0383a", 12, a=0.7))
                cv.drawLine(20 + 50 * k, 1150, 20 + 50 * k, 1750, stroke("#e0c060", 3, a=0.6))
            cv.restore()
            cv.drawPath(bl, stroke("#1e3a28", 4))
            cv.restore()
        D.armchair(cv, 330, 1800, 0.86, "front", col="#6f8f86")
        ty = D.side_table(cv, 760, 1800, 0.8)
        if lamp > 0 or tod == "night":
            D.table_lamp(cv, 700, ty, 0.8, on=lamp)
        mug(cv, 830, ty - 90, 0.8, "#4a7ab0", steam=0.0, t=t)
        binoculars(cv, 860, ty - 30, 0.7, rot=80)
    img = over_premul(img, to_bgra_float(s2))
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= close-ups
_SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
        "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def seg_digits(cv, text, x, y, h, col, off="#2a0808", glow=1.0):
    """seven-segment digits (and a colon), (x, y) = top left, h = digit height"""
    w = h * 0.55
    th = h * 0.11
    cx = x
    for ch in text:
        if ch == ":":
            for yy in (0.3, 0.7):
                cv.drawCircle(cx + th, y + h * yy, th * 0.7, fill(col))
            cx += th * 3
            continue
        on = _SEG.get(ch, "")
        segs = {"a": ((cx + th, y), (cx + w - th, y)), "b": ((cx + w, y + th), (cx + w, y + h / 2 - th)),
                "c": ((cx + w, y + h / 2 + th), (cx + w, y + h - th)), "d": ((cx + th, y + h), (cx + w - th, y + h)),
                "e": ((cx, y + h / 2 + th), (cx, y + h - th)), "f": ((cx, y + th), (cx, y + h / 2 - th)),
                "g": ((cx + th, y + h / 2), (cx + w - th, y + h / 2))}
        for name, (a, b) in segs.items():
            if name in on:
                cv.drawLine(*a, *b, stroke(col, th * 1.4, a=0.5 * glow, blur=th))
                cv.drawLine(*a, *b, stroke(col, th))
            else:
                cv.drawLine(*a, *b, stroke(off, th, a=0.6))
        cx += w + th * 2.4


def alarm_item(text="6:00", ring=0.0, hand_k=0.0, ampm="AM", glasses=False):
    """the bedside alarm clock, red digits in the dark; ring 0..1 (it shakes
    and flashes); hand_k 0..1 her hand coming down on it"""
    def fn(cv, t):
        # the bedside table top
        cv.drawRect(skia.Rect.MakeLTRB(-400, 1260, W + 400, H + 400),
                    fill("#000", shader=lin((0, 1260), (0, 1700), ["#5a3e2a", "#3a2618"])))
        cv.drawRect(skia.Rect.MakeLTRB(-400, 1250, W + 400, 1266), fill("#7a5a3a"))
        # a glass of water, a book
        cv.drawPath(rrect(820, 980, 110, 290, 14), fill("#cfe0ee", 0.25))
        cv.drawRect(skia.Rect.MakeLTRB(826, 1080, 924, 1262), fill("#9ec4e0", 0.25))
        cv.drawPath(rrect(60, 1180, 300, 80, 6), fill("#3a5a7a"))
        if glasses:     # his glasses, folded
            cv.drawPath(ellipse(180, 1160, 44, 30), stroke("#6a4a32", 6))
            cv.drawPath(ellipse(270, 1160, 44, 30), stroke("#6a4a32", 6))
        sh = math.sin(t * 60) * 8 * ring
        with Xf(cv, 540 + sh, 1100):
            cv.drawPath(rrect(-300, -180, 600, 340, 50), fill("#17181c"))
            cv.drawPath(rrect(-270, -150, 540, 230, 30), fill("#0c0606"))
            fl = 1.0 if ring <= 0 else (0.4 + 0.6 * (math.sin(t * 14) > 0))
            n = len(text.replace(":", ""))
            dw = 150 * 0.55 + 150 * 0.11 * 2.4
            tw = n * dw + 150 * 0.11 * 3
            seg_digits(cv, text, -tw / 2 + 10, -110, 150, "#ff2a1e", glow=fl)
            f = skia.Font(skia.Typeface.MakeFromFile(SANS_B), 30)
            cv.drawString(ampm, 200, 60, f, fill("#ff2a1e", 0.8))
            cv.drawCircle(0, 0, 520, fill("#ff2a1e", 0.08 * fl, blur=120))
        if hand_k > 0:
            u = ease_in(clamp(hand_k))
            PP.big_hand(cv, 600, lerp(-300, 860, u), 1.5, 180, RUTH, side=1, view="back", curl=0.1,
                        sleeve=RUTH["robe"], sleeve_sh=RUTH["robe_sh"])
    return fn


def gift_item(lid=0.0, card=1.0):
    """the anniversary present: a white box with a red ribbon on the kitchen
    table; lid 0..1 lifts off (her hands); inside, an ice scraper"""
    def fn(cv, t):
        cv.drawRect(skia.Rect.MakeLTRB(-400, -400, W + 400, H + 400), fill("#000", shader=lin(
            (0, 0), (0, H), ["#a87346", "#8a5a34"])))
        for k in range(12):
            cv.drawLine(-400, 60 + 170 * k, W + 400, 80 + 170 * k, stroke("#7a4a28", 3, a=0.3))
        # the box
        cv.drawPath(rrect(150, 760, 780, 640, 20), fill("#000", 0.35, blur=30))
        cv.drawPath(rrect(140, 720, 800, 640, 16), fill("#f6f3ee"))
        cv.drawPath(rrect(170, 750, 740, 580, 10), fill("#e9e4dc"))
        # tissue paper
        for i in range(7):
            cv.drawPath(poly([(170 + 110 * i, 760), (240 + 110 * i, 820), (280 + 110 * i, 750)]), fill("#f8c9d4", 0.8))
        # the scraper, lying in it, with a little bow
        scraper(cv, 260, 1040, 1.25, rot=-90)
        cv.drawCircle(400, 1040, 30, fill("#d8323a"))
        for sd in (-1, 1):
            cv.drawPath(ellipse(400 + sd * 50, 1030, 46, 24), fill("#d8323a"))
        # the card
        if card > 0:
            with Xf(cv, 760, 1380, rot=-6):
                cv.drawPath(rrect(-230, -130, 460, 260, 8), fill("#000", 0.3, blur=10))
                cv.drawPath(rrect(-230, -130, 460, 260, 8), fill("#fffaf0"))
                f = skia.Font(skia.Typeface.MakeFromFile(SERIF_I), 46)
                f2 = skia.Font(skia.Typeface.MakeFromFile(SERIF_I), 34)
                cv.drawString("Happy Anniversary.", -200, -50, f, fill("#2c3d78"))
                cv.drawString("It has a brush too.", -200, 10, f2, fill("#2c3d78"))
                cv.drawString("- Tom", 60, 80, f2, fill("#2c3d78"))
        # the lid, lifting off in her hands
        u = ease_io(clamp(lid))
        ly = lerp(720, -200, u)
        lr = lerp(0, -8, u)
        with Xf(cv, 540, ly + 320, rot=lr):
            if u < 0.98:
                cv.drawPath(rrect(-420, -340, 840, 680, 18), fill("#000", 0.3 * (1 - u), blur=30))
                cv.drawPath(rrect(-420, -340, 840, 680, 18), fill("#fbfaf7"))
                cv.drawRect(skia.Rect.MakeLTRB(-50, -340, 50, 340), fill("#d8323a"))
                cv.drawRect(skia.Rect.MakeLTRB(-420, -50, 420, 50), fill("#d8323a"))
                for sd in (-1, 1):
                    cv.drawPath(ellipse(sd * 90, -40, 100, 52), fill("#e0404a"))
                    cv.drawPath(ellipse(sd * 90, -40, 100, 52), stroke("#a8262e", 5))
                cv.drawCircle(0, -30, 46, fill("#c42a34"))
        for sd in (-1, 1):
            PP.big_hand(cv, 540 + sd * 470, ly + 520, 1.25, sd * -30, RUTH, side=-sd, view="back", curl=0.4,
                        sleeve=RUTH["cardi"], sleeve_sh=RUTH["cardi_sh"], ring=sd < 0)
    return fn


def porchcam_item(on=0.0, hand_k=0.0, snowing=True):
    """the camera beside the front door: clapboard, the door frame, the
    camera; on 0..1 its blue ring lights; a hand (their son's) pressing it in"""
    def fn(cv, t):
        cv.drawRect(skia.Rect.MakeLTRB(-400, -400, W + 400, H + 400), fill("#cfc3a8"))
        for k in range(40):
            y = -400 + 60 * k
            cv.drawRect(skia.Rect.MakeLTRB(-400, y, W + 400, y + 6), fill("#a99d84"))
            cv.drawRect(skia.Rect.MakeLTRB(-400, y + 6, W + 400, y + 16), fill("#ddd2b8", 0.6))
        cv.drawRect(skia.Rect.MakeLTRB(820, -400, 1000, H + 400), fill("#f4efe6"))
        cv.drawRect(skia.Rect.MakeLTRB(1000, -400, W + 400, H + 400), fill("#7a2a2a"))
        cv.drawCircle(1140, 760, 200, stroke("#2f6a3a", 60))          # the edge of the wreath
        with Xf(cv, 560, 900):
            cv.drawPath(rrect(-120, -260, 240, 520, 110), fill("#000", 0.3, blur=20))
            cv.drawPath(rrect(-120, -260, 240, 520, 110), fill("#1d1e22"))
            cv.drawCircle(0, -110, 80, fill("#0a0b0e"))
            cv.drawCircle(0, -110, 46, fill("#1a2a3a"))
            cv.drawCircle(-14, -124, 14, fill("#ffffff", 0.5))
            cv.drawCircle(0, 120, 70, stroke("#2a2c32", 10))
            if on > 0:
                cv.drawCircle(0, 120, 70, stroke("#4ab4ff", 12, a=on))
                cv.drawCircle(0, 120, 70, stroke("#4ab4ff", 40, a=0.35 * on, blur=16))
                cv.drawCircle(70, -220, 8, fill("#ff3a3a", on * (0.5 + 0.5 * (math.sin(t * 6) > 0))))
        if hand_k > 0:
            u = ease_out(clamp(hand_k))
            PP.big_hand(cv, lerp(-200, 380, u), lerp(1600, 1180, u), 1.3, 40, dict(PP.TOM, skin="#e8bf9e"),
                        side=1, view="back", curl=0.6, sleeve="#7a8a9a", sleeve_sh="#5a6a7a")
    return fn


def phone_screen_feed(time_txt="05:00", n_alert=1):
    """the porch-camera app on her phone"""
    def fn(cv, w, h):
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, w, h), fill("#10141c"))
        f = skia.Font(skia.Typeface.MakeFromFile(SANS_B), 11)
        f2 = skia.Font(skia.Typeface.MakeFromFile(SANS), 9)
        cv.drawString("Porch Cam", 10, 22, f, fill("#ffffff"))
        for i in range(3):
            y = 36 + 84 * i
            cv.drawPath(rrect(8, y, w - 16, 76, 8), fill("#1c2230"))
            cv.drawRect(skia.Rect.MakeXYWH(14, y + 6, 64, 64), fill("#3a4048"))
            cv.drawCircle(46, y + 38, 10, fill("#6a7480"))
            lab = ["Motion  " + time_txt + " AM", "Motion  11:42 PM", "Motion  6:10 PM"][i]
            cv.drawString(lab, 84, y + 30, f2, fill("#ffffff" if i == 0 else "#8a93a3"))
            if i == 0:
                cv.drawCircle(w - 18, y + 14, 5, fill("#ff4a4a"))
    return fn


def render_closeup(R, st, t):
    """a close-up insert: st items [fn(cv, t)] drawn through cam on a dark or
    coloured ground, plus amb, key, bg, blur, snowfall, vignette"""
    t = st.get("tw", t)
    from toon import blur_rgba, lit, over_premul
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    s = new_surface()
    cv = s.getCanvas()
    top, bot = st.get("bg", ("#1a2030", "#0c0f16"))
    cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [top, bot])))
    with cam.layer(cv, 1.0), lit(cv, st.get("amb", (1.0, 1.0, 1.0)), st.get("key", "#ffe2b0"), st.get("key_k", 0.25),
                                 st.get("key_at", (200, 200)), 1600):
        for item in st.get("items", []):
            item(cv, t)
    img = to_bgr_float(s)
    if st.get("blur", 0) > 0.5:
        img = cv2.GaussianBlur(img, (0, 0), st["blur"])
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= the porch camera's footage
def cam_footage(img, t, stamp="12/03/2026", clock=(5, 0, 0), zoom=None, label="PORCH CAM", pix=0.0):
    """turn a rendered frame into night-vision security footage: grey-green,
    fish-eye, soft, noisy, a time stamp.  zoom = (cx, cy, z): a digital zoom
    (pixelated) into the processed picture"""
    g = img.mean(axis=2)
    g = np.clip((g - 0.04) * 1.9, 0, 1) ** 0.8
    small = cv2.resize(g, (360, 640), interpolation=cv2.INTER_AREA)
    rng = np.random.default_rng(int(t * 30) + 7)
    small = small + rng.normal(0, 0.035, small.shape).astype(np.float32)
    # barrel distortion
    hh, ww = small.shape
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    nx, ny = (xx - ww / 2) / (ww / 2), (yy - hh / 2) / (hh / 2)
    r2 = nx * nx * 0.55 + ny * ny * 0.35
    f = 1 + 0.22 * r2
    mx, my = (nx / f) * ww / 2 + ww / 2, (ny / f) * hh / 2 + hh / 2
    small = cv2.remap(small, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if zoom:
        zx, zy, z = zoom
        cx, cy = zx / W * ww, zy / H * hh
        zw, zh = ww / z, hh / z
        x0 = int(clamp(cx - zw / 2, 0, ww - zw))
        y0 = int(clamp(cy - zh / 2, 0, hh - zh))
        crop = small[y0:y0 + int(zh), x0:x0 + int(zw)]
        small = cv2.resize(crop, (ww, hh), interpolation=cv2.INTER_NEAREST if pix > 0.5 else cv2.INTER_LINEAR)
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    # scanlines and vignette
    big = big * (0.94 + 0.06 * (np.arange(H)[:, None] % 4 < 2))
    vig = 1 - 0.55 * ((np.mgrid[0:H, 0:W][0] / H - 0.5) ** 2 * 2.2 + (np.mgrid[0:H, 0:W][1] / W - 0.5) ** 2 * 2.2)
    big = big * vig
    out = np.stack([big * 0.86, big * 1.0, big * 0.88], axis=2).astype(np.float32)
    # the time stamp and the label
    sf = new_surface()
    cv = sf.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    fnt = skia.Font(skia.Typeface.MakeFromFile(MONO_B), 40)
    h_, m_, s_ = clock
    tot = h_ * 3600 + m_ * 60 + s_ + int(t)
    ts = f"{stamp}  {tot // 3600:02d}:{(tot // 60) % 60:02d}:{tot % 60:02d}"
    cv.drawString(ts, 46, 120, fnt, fill("#000000", 0.6, blur=3))
    cv.drawString(ts, 44, 116, fnt, fill("#ffffff"))
    cv.drawString(label, 44, 176, fnt, fill("#ffffff", 0.85))
    if (t * 1.2) % 1.0 < 0.6:
        cv.drawCircle(W - 150, 104, 14, fill("#ff3030"))
    cv.drawString("REC", W - 126, 118, fnt, fill("#ffffff", 0.9))
    if zoom:
        cv.drawString(f"ZOOM {zoom[2]:.1f}x", 44, H - 90, fnt, fill("#ffffff", 0.85))
    lay = to_bgra_float(sf)
    from toon import over_premul
    return over_premul(out, lay)


def render_cam(R, st, t):
    """the porch camera: render_yard (st yard = its state) through cam_footage"""
    img = render_yard(R, st["yard"], t)
    return cam_footage(img, t - st.get("t0", 0.0), clock=st.get("clock", (5, 0, 0)), zoom=st.get("zoom"),
                       pix=st.get("pix", 0.0))
