"""Sets, characters and props for "The Last Bus" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of The Umbrella Girl, The
Paper Planes, The First Date, The Lost Ring and The Snow Heart (it reuses
their renderer, faces and hands).  New here:

  people   Sam (25, the narrator: messy brown fringe, round glasses, a green
           hoodie, headphones round his neck), Ellie (24: a copper bob with a
           blunt fringe and a little gold star clip, a mustard raincoat, a
           burgundy knitted scarf, always a book) and the night driver (60s:
           white beard, navy uniform jumper and tie), from the waist up (front
           and back) and full length (standing, walking, jumping)
  bus      render_bus()   the inside of the night bus in perspective (a real
                          little 3D projection): rows of blue moquette seats,
                          yellow poles with red stop buttons, the strip
                          lights, the windows with the night city streaming
                          past (out of focus), rain and fog on the glass, the
                          passengers' reflections; looking back down the
                          aisle from the front ('rear') or forward from
                          behind Sam ('fwd': the driver, the windscreen, the
                          NEXT STOP sign)
           render_window() a close-up of her foggy window: the city's lights
                          out of focus behind the glass, raindrops, the stars
                          she draws with one finger
  street   render_street() the bus outside at night in the rain (side view):
                          the library stop, her stop on Willow Lane (the
                          streetlight), a new city; wet-road reflections
  room     render_room()  his flat the night before the move (boxes, the desk
                          lamp, crumpled tries) and hers (fairy lights, books)
  inserts  notes (his on torn notebook paper, hers on cream card with a star),
           his hands with the folded note, her hand pressing it into his,
           the timetable, the job offer on his phone, the calendar, the
           driver's eyes in the mirror

Units: people are drawn in "figure units" around the face centre (face about
130 tall, standing feet at +1030); the bus is modelled in centimetres.
"""
import math
import os
import sys

import cv2
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in ("umbrella-girl", "paper-planes", "first-date", "lost-ring", "snow-heart"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_cafe as CF  # noqa: E402
import toon_chars as C  # noqa: E402
import toon_date as D  # noqa: E402
import toon_planes as PP  # noqa: E402
import toon_ring as RG  # noqa: E402
import toon_snow as S  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_io, ease_out, ellipse, fill, hash01, lerp, lin,  # noqa: E402
                      mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
HIS_FONT = CF.HIS          # Caveat
HER_FONT = CF.HERS         # Indie Flower

# ================================================================= people
SAM = dict(C.BOY, skin="#eec6a6", skin_sh="#cf9f82", skin_dk="#b0826a", blush="#e39a8c",
           hair="#4a3326", hair_hi="#7c5a44", hair_sh="#2a1b13", brow="#33241a", lash="#1d1410",
           iris_top="#2a1d14", iris_bot="#6d4b30", lips="#b97a6c", mouth="#4a2622",
           hood="#3f6b5a", hood_hi="#5a887a", hood_sh="#2b4c40", string="#e9e4d8",
           jeans="#2c3b55", jeans_sh="#1e2a3e", shoes="#e6e1d6", shoes_sh="#b8b2a6",
           glasses="#3a2a20", phones="#2a2d33", phones_hi="#5a5e68")
ELLIE = dict(C.MAYA, skin="#f6d2bb", skin_sh="#dfab92", skin_dk="#c28a72", blush="#f0908c",
             hair="#9a4424", hair_hi="#d0773f", hair_sh="#5e2412", brow="#7a3a20", lash="#2a140c",
             iris_top="#2f4a2e", iris_bot="#77a05e", lips="#d06c6a", mouth="#5a2a26",
             coat="#dfa52f", coat_sh="#b27c1a", coat_hi="#f3c95a", toggle="#6b4a2a",
             scarf="#8f2f3f", scarf_sh="#6a1f2c",
             skirt="#2f3d5c", skirt_sh="#223047", tights="#2b2530", boots="#5a3424", boots_sh="#3d2218",
             book="#b8423a", book_sh="#8a2e28", book_pg="#f4ecd8")
DRIVER = dict(C.BOY, skin="#e5b996", skin_sh="#c3936f", skin_dk="#a6785a", blush="#dd8a7a",
              hair="#d6d1c9", hair_hi="#f4f1ec", hair_sh="#9b958c", brow="#c9c2b8", lash="#3a302b",
              iris_top="#2a3440", iris_bot="#6f8090", lips="#b0766a", mouth="#4a2622",
              beard="#dcd7cf", beard_sh="#aaa39a",
              uni="#2a3a5c", uni_sh="#1c2840", uni_hi="#3c5080", shirt="#dfe6ee", tie="#a83a3a",
              badge="#e0b84a", jeans="#232a3a", jeans_sh="#171c28", shoes="#1a1a1e", shoes_sh="#0e0e10")
PALS = {"sam": SAM, "ellie": ELLIE, "driver": DRIVER}
# the books she reads through the months (cover, spine shade, title)
BOOKS = [("#b8423a", "#8a2e28", "THE LONG WAY"), ("#2f6f8f", "#1f4f68", "NIGHT TRAINS"),
         ("#4f7a3a", "#365628", "SMALL THINGS"), ("#6a3f8a", "#4a2a63", "STARLIGHT"),
         ("#c9832a", "#9a611a", "HOW TO SAY HELLO")]


def pal(who, over=None):
    P = dict(PALS[who])
    if over:
        P.update(over)
    return P


# ----------------------------------------------------------------- hair
def _sam_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    pts = [(-52 + dx, -30), (-60 + dx, 0), (-56, 34), (-44, 44), (44, 44), (56, 34), (60 + dx, 0),
           (52 + dx, -34), (0 + dx, -86)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts]), fill(P["hair_sh"]))


def _sam_hair_front(cv, c, s, P, st):
    """a soft, messy fringe that falls over his glasses a little"""
    t = st.get("t", 0.0)
    turn = st.get("turn", 0.0)
    dx = turn * 13
    sw = wobble(t, 0.3, 1.2, 4.0)
    cap = [(-55 + dx * 0.4, 6), (-59 + dx * 0.5, -30), (-42 + dx * 0.8, -70), (-4 + dx, -86), (34 + dx, -76),
           (57 + dx * 0.5, -38), (56 + dx * 0.3, 2)]
    tips = [(50, -8, 10), (40, -16, 16), (30, -6, 22), (18, -14, 18), (8, -2, 24), (-4, -12, 20), (-16, 0, 24),
            (-28, -12, 16), (-38, -4, 12), (-48, -14, 6)]
    fr = list(cap)
    for x, y, L in tips:
        fr.append((x + dx + sw * 0.3, y + L * 0.22))
        fr.append((x - 5 + dx, y - 14))
    hs = lin(_P(c, s, 0, -86), _P(c, s, 0, 20), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.45, 1])
    hp = fill(P["hair"], shader=hs)
    cv.drawPath(spline([_P(c, s, x, y) for x, y in fr], tension=0.35), hp)
    # a couple of tufts sticking up (he never quite combs it)
    for bx, by, ang, L in ((-12, -82, -24, 13), (12, -85, 16, 15), (30, -77, 40, 11)):
        tp = skia.Path()
        a = math.radians(ang)
        tp.moveTo(*_P(c, s, bx - 8 + dx, by + 6))
        tp.quadTo(*_P(c, s, bx + dx + math.sin(a) * L * 0.4, by - L * 0.7),
                  *_P(c, s, bx + dx + math.sin(a) * L + sw * 0.4, by - math.cos(a) * L))
        tp.quadTo(*_P(c, s, bx + dx + 4, by - L * 0.3), *_P(c, s, bx + 8 + dx, by + 6))
        tp.close()
        cv.drawPath(tp, hp)
    for x0, y0, x1, y1 in ((-34, -66, -18, -24), (-6, -78, 2, -20), (20, -72, 28, -24), (40, -56, 46, -16)):
        p = skia.Path()
        p.moveTo(*_P(c, s, x0 + dx, y0))
        p.quadTo(*_P(c, s, (x0 + x1) / 2 + dx + 4, (y0 + y1) / 2), *_P(c, s, x1 + dx, y1))
        cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.5))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -40 + dx, -62))
    sh.quadTo(*_P(c, s, -4 + dx, -80), *_P(c, s, 30 + dx, -66))
    cv.drawPath(sh, stroke(P["hair_hi"], 4 * s, a=0.4, blur=1.5 * s))


def _ellie_hair_back(cv, c, s, P, st):
    t = st.get("t", 0.0)
    dx = st.get("turn", 0.0) * 8
    sw = wobble(t, 0.35, 1.0, 3.0) + st.get("wind", 0.0) * 5
    pts = [(-52 + dx, -46), (-66 + dx, -10), (-70, 30), (-68 + sw * 0.3, 62), (-56 + sw * 0.4, 82), (-26, 76),
           (26, 76), (56 + sw * 0.4, 82), (68 + sw * 0.3, 62), (70, 30), (66 + dx, -10), (52 + dx, -46), (dx, -88)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts]),
                fill(P["hair"], shader=lin(_P(c, s, 0, -88), _P(c, s, 0, 82), [P["hair"], P["hair_sh"]])))


def star_path(cx, cy, r, rot=0.0, inner=0.45):
    p = skia.Path()
    for i in range(10):
        a = math.radians(rot - 90 + 36 * i)
        rr = r if i % 2 == 0 else r * inner
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        if i == 0:
            p.moveTo(x, y)
        else:
            p.lineTo(x, y)
    p.close()
    return p


def _ellie_hair_front(cv, c, s, P, st):
    """a copper bob with a blunt fringe; a little gold star clip"""
    t = st.get("t", 0.0)
    turn = st.get("turn", 0.0)
    dx = turn * 13
    sw = wobble(t, 0.35, 1.0, 2.0) + st.get("wind", 0.0) * 4
    hs = lin(_P(c, s, 0, -88), _P(c, s, 0, 70), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.35, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-57 + dx * 0.4, 2), (-60 + dx * 0.5, -40), (-40 + dx * 0.8, -76), (dx, -90), (40 + dx * 0.9, -76),
           (60 + dx * 0.5, -40), (57 + dx * 0.3, 2), (50 + dx * 0.6, -20), (32 + dx, -25), (12 + dx, -22),
           (-8 + dx, -26), (-28 + dx, -22), (-48 + dx * 0.6, -20)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    for k in range(8):     # the fringe's strands
        xx = -44 + 12.5 * k + dx
        ln = skia.Path()
        ln.moveTo(*_P(c, s, xx * 0.7, -70))
        ln.quadTo(*_P(c, s, xx + 2, -50), *_P(c, s, xx + 1, -26))
        cv.drawPath(ln, stroke(P["hair_sh"], 1.0 * s, a=0.45))
    for sd in (-1, 1):     # the sides of the bob, curling in under the jaw
        far = 1 - 0.35 * max(0.0, sd * turn)
        ox = dx * (0.45 if sd * turn <= 0 else 0.3)
        lock = [(sd * 50 * far + ox, -34), (sd * 59 * far + ox, 6), (sd * 63 * far + ox + sw * 0.4, 46),
                (sd * 58 * far + ox + sw * 0.5, 74), (sd * 44 * far + ox + sw * 0.4, 72),
                (sd * 47 * far + ox, 40), (sd * 46 * far + ox, 4), (sd * 44 * far + ox, -28)]
        cv.drawPath(spline([_P(c, s, x, y) for x, y in lock], tension=0.5), hp)
        wv = skia.Path()
        wv.moveTo(*_P(c, s, sd * 52 * far + ox, -10))
        wv.quadTo(*_P(c, s, sd * 58 * far + ox, 30), *_P(c, s, sd * 52 * far + ox + sw * 0.4, 68))
        cv.drawPath(wv, stroke(P["hair_sh"], 1.0 * s, a=0.5))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -40 + dx, -64))
    sh.quadTo(*_P(c, s, -2 + dx, -82), *_P(c, s, 36 + dx, -66))
    cv.drawPath(sh, stroke(P["hair_hi"], 5 * s, a=0.5, blur=1.5 * s))
    # the star clip
    sx, sy = _P(c, s, -38 + dx * 0.7, -46)
    cv.drawPath(star_path(sx, sy, 9 * s, rot=-12), fill("#f2c84a"))
    cv.drawPath(star_path(sx, sy, 9 * s, rot=-12), stroke("#b88a1e", 1.0 * s))
    cv.drawCircle(sx - 2 * s, sy - 2 * s, 1.6 * s, fill("#fffbe0", 0.9))


def _driver_hair(cv, c, s, P, st):
    PP._hair_m(cv, c, s, P, st, 1.0)


def _beard(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 13
    k = lambda x: x + dx * (1 - (x / 56.0) ** 2) * 0.9  # noqa: E731
    outer = [(-54, -2), (-56, 36), (-40, 78), (0, 96), (40, 78), (56, 36), (54, -2)]
    inner = [(46, 6), (40, 32), (22, 58), (0, 62), (-22, 58), (-40, 32), (-46, 6)]
    pts = [(k(x), y) for x, y in outer + inner]
    path = skia.Path()
    path.moveTo(*_P(c, s, *pts[0]))
    for p in pts[1:7]:
        path.lineTo(*_P(c, s, *p))
    for p in pts[7:]:
        path.lineTo(*_P(c, s, *p))
    path.close()
    sm = skia.Path()
    sm.addPath(path)
    bp = fill(P["beard"], shader=lin(_P(c, s, 0, 0), _P(c, s, 0, 96), [P["beard"], P["beard_sh"]]))
    pe = skia.CornerPathEffect.Make(14 * s)
    bp.setPathEffect(pe)
    cv.drawPath(path, bp)
    for i in range(14):
        a = math.radians(200 + 140 * i / 13)
        x0, y0 = k(44 * math.cos(a) * -1), 30 + 50 * abs(math.sin(a))
        cv.drawLine(*_P(c, s, x0, y0), *_P(c, s, x0 * 1.04, y0 + 9), stroke(P["beard_sh"], 1.2 * s, a=0.5))
    # the moustache, over the top lip
    ms = skia.Path()
    ms.moveTo(*_P(c, s, k(-24), 46))
    ms.quadTo(*_P(c, s, k(-12), 32), *_P(c, s, k(0), 36))
    ms.quadTo(*_P(c, s, k(12), 32), *_P(c, s, k(24), 46))
    ms.quadTo(*_P(c, s, k(10), 40), *_P(c, s, k(0), 42))
    ms.quadTo(*_P(c, s, k(-10), 40), *_P(c, s, k(-24), 46))
    ms.close()
    cv.drawPath(ms, fill(P["beard"]))
    cv.drawPath(ms, stroke(P["beard_sh"], 1.2 * s, a=0.6))


# ----------------------------------------------------------------- clothes
def _headphones(cv, c, s, P, dx, by):
    for sd in (-1, 1):
        x, y = _P(c, s, sd * 50 + dx, 108 + by)
        with Xf(cv, x, y, rot=sd * 24):
            cv.drawPath(rrect(-15 * s, -20 * s, 30 * s, 40 * s, 12 * s), fill(P["phones"]))
            cv.drawPath(rrect(-11 * s, -16 * s, 22 * s, 32 * s, 9 * s), stroke(P["phones_hi"], 2 * s))
    band = skia.Path()
    band.moveTo(*_P(c, s, -48 + dx, 96 + by))
    band.quadTo(*_P(c, s, dx, 132 + by), *_P(c, s, 48 + dx, 96 + by))
    cv.drawPath(band, stroke(P["phones"], 6 * s))


def _raincoat(cv, c, s, P, dx, by, bot=440):
    pts = [(-30 + dx, 86 + by), (-86 + dx, 104 + by), (-122 + dx, 160), (-128 + dx, bot), (128 + dx, bot),
           (122 + dx, 160), (86 + dx, 104 + by), (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts])
    cv.drawPath(body, fill(P["coat"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                 [P["coat_hi"], P["coat"], P["coat_sh"]])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    cv.drawLine(*_P(c, s, 4 + dx, 140), *_P(c, s, 8 + dx, bot), stroke(P["coat_sh"], 3 * s))
    for k in range(3):        # toggles and their loops
        x, y = _P(c, s, 22 + dx, 200 + 70 * k)
        with Xf(cv, x, y, rot=-8):
            cv.drawPath(rrect(-14 * s, -5 * s, 28 * s, 10 * s, 5 * s), fill(P["toggle"]))
        cv.drawLine(*_P(c, s, -6 + dx, 200 + 70 * k), *_P(c, s, 10 + dx, 200 + 70 * k), stroke(P["toggle"], 2 * s))
    for sd in (-1, 1):        # pocket flaps
        cv.drawPath(rrect(*_P(c, s, sd * 70 - 30 + dx, 360), 60 * s, 14 * s, 4 * s), fill(P["coat_sh"]))
        f = skia.Path()
        f.moveTo(*_P(c, s, sd * 100 + dx, 170))
        f.quadTo(*_P(c, s, sd * 92 + dx, 270), *_P(c, s, sd * 104 + dx, 380))
        cv.drawPath(f, stroke(P["coat_sh"], 2 * s, a=0.45))
    cv.restore()
    for sd in (-1, 1):        # the big collar
        cl = poly([_P(c, s, sd * 28 + dx, 92 + by), _P(c, s, sd * 94 + dx, 112 + by), _P(c, s, sd * 74 + dx, 196),
                   _P(c, s, sd * 12 + dx, 150)])
        cv.drawPath(cl, fill(P["coat_hi"]))
        cv.drawPath(cl, stroke(P["coat_sh"], 2 * s, a=0.8))
    # the knitted scarf round her neck, one end hanging
    sc = skia.Path()
    sc.moveTo(*_P(c, s, -56 + dx, 94 + by))
    sc.quadTo(*_P(c, s, dx, 140 + by), *_P(c, s, 56 + dx, 94 + by))
    cv.drawPath(sc, stroke(P["scarf"], 34 * s))
    for k in range(9):
        x = -48 + 12 * k
        cv.drawLine(*_P(c, s, x + dx, 92 + by + 0.012 * (48 - abs(x)) ** 2 * 0.0),
                    *_P(c, s, x + dx, 122 + by - abs(x) * 0.25 + 18), stroke(P["scarf_sh"], 1.6 * s, a=0.6))
    cv.drawPath(rrect(*_P(c, s, -44 + dx, 112), 30 * s, 120 * s, 8 * s), fill(P["scarf"]))
    for k in range(4):
        cv.drawLine(*_P(c, s, -42 + dx, 130 + 26 * k), *_P(c, s, -16 + dx, 130 + 26 * k), stroke(P["scarf_sh"], 2 * s))
    for k in range(5):        # fringe
        cv.drawLine(*_P(c, s, -40 + 6 * k + dx, 232), *_P(c, s, -40 + 6 * k + dx, 246), stroke(P["scarf"], 3 * s))


def _uniform(cv, c, s, P, dx, by, bot=440):
    pts = [(-30 + dx, 86 + by), (-92 + dx, 106 + by), (-132 + dx, 160), (-138 + dx, bot), (138 + dx, bot),
           (132 + dx, 160), (92 + dx, 106 + by), (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts])
    cv.drawPath(body, fill(P["uni"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["uni_hi"], P["uni"], P["uni_sh"]])))
    V = poly([_P(c, s, -36 + dx, 90 + by), _P(c, s, 36 + dx, 90 + by), _P(c, s, dx, 200)])
    cv.drawPath(V, fill(P["shirt"]))
    for sd in (-1, 1):
        cp = poly([_P(c, s, dx, 102 + by), _P(c, s, sd * 32 + dx, 88 + by), _P(c, s, sd * 36 + dx, 116 + by),
                   _P(c, s, sd * 8 + dx, 124 + by)])
        cv.drawPath(cp, fill(P["shirt"]))
        cv.drawPath(cp, stroke(shade(P["shirt"], 0.8), 1.4 * s))
        cv.drawPath(rrect(*_P(c, s, sd * 100 - 22 + dx, 108 + by), 44 * s, 12 * s, 4 * s), fill(P["uni_sh"]))
    tie = poly([_P(c, s, -7 + dx, 116 + by), _P(c, s, 7 + dx, 116 + by), _P(c, s, 10 + dx, 196), _P(c, s, dx, 210),
                _P(c, s, -10 + dx, 196)])
    cv.drawPath(tie, fill(P["tie"]))
    cv.drawPath(ellipse(*_P(c, s, 62 + dx, 200), 12 * s, 14 * s), fill(P["badge"]))
    cv.drawPath(rrect(*_P(c, s, -86 + dx, 190), 46 * s, 14 * s, 3 * s), fill("#e9ecef", 0.85))   # name tag


# ----------------------------------------------------------------- arms
def _sleeves(P, who):
    if who == "sam":
        return P["hood"], P["hood_sh"], P["hood_sh"]
    if who == "ellie":
        return P["coat"], P["coat_sh"], P["coat_sh"]
    return P["uni"], P["uni_sh"], P["uni_sh"]


def folded_note(cv, x, y, s, rot=0.0, col="#f6f3ea", label=None, ink="#22314f", font=None):
    """a note folded in four, (x, y) its centre, s px per unit (about 120 x 84)"""
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(rrect(-60 * s + 4 * s, -42 * s + 6 * s, 120 * s, 84 * s, 3 * s), fill("#000", 0.3, blur=6 * s))
        cv.drawPath(rrect(-60 * s, -42 * s, 120 * s, 84 * s, 3 * s), fill(col))
        cv.drawLine(-60 * s, 0, 60 * s, 0, stroke(shade(col, 0.82), 1.6 * s))
        cv.drawPath(poly([(-60 * s, -42 * s), (-46 * s, -42 * s), (-60 * s, -30 * s)]), fill(shade(col, 0.88)))
        if label:
            CF.handwriting(cv, [label], 0, -12 * s, font or HIS_FONT, 22 * s, ink, align="center", seed=4)


def book(cv, x, y, s, rot=0.0, cover="#b8423a", spine="#8a2e28", title=None, upside=False, open_k=1.0):
    """an open paperback seen from the cover side, (x, y) its centre; s px per
    unit (about 150 x 200)"""
    with Xf(cv, x, y, rot=rot + (180 if upside else 0)):
        w, h = 150 * s, 200 * s
        cv.drawPath(rrect(-w / 2 + 6 * s, -h / 2 + 8 * s, w, h, 4 * s), fill("#000", 0.3, blur=8 * s))
        # the page block peeking out at the top edge (it's open toward the reader)
        cv.drawPath(rrect(-w / 2 + 4 * s, -h / 2 - 6 * s * open_k, w - 8 * s, 10 * s, 2 * s), fill("#f2ead6"))
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 4 * s), fill(cover, shader=lin((-w / 2, 0), (w / 2, 0),
                                                                            [spine, cover, shade(cover, 1.08)],
                                                                            [0, 0.12, 1])))
        cv.drawLine(-w / 2 + 14 * s, -h / 2, -w / 2 + 14 * s, h / 2, stroke(shade(spine, 0.8), 2 * s))
        cv.drawPath(rrect(-w / 2 + 26 * s, -h / 2 + 26 * s, w - 46 * s, 66 * s, 3 * s), fill("#f6efe0", 0.92))
        if title and s > 0.35:
            words = title.split()
            lines = [" ".join(words[:2]), " ".join(words[2:])] if len(words) > 2 else [title]
            for i, ln in enumerate(lines):
                PP._text(cv, ln, 10 * s, -h / 2 + 52 * s + i * 24 * s, SANS_B, 17 * s, shade(cover, 0.7))
        else:
            for i in range(2):
                cv.drawLine(-w / 2 + 40 * s, -h / 2 + 46 * s + i * 22 * s, w / 2 - 34 * s, -h / 2 + 46 * s + i * 22 * s,
                            stroke(shade(cover, 0.7), 7 * s))
        cv.drawPath(star_path(10 * s, 40 * s, 16 * s), fill("#f6efe0", 0.85))


def _arms(cv, c, s, P, st, who, dx, by):
    arms = st.get("arms", "none")
    if arms == "none":
        return
    k = clamp(st.get("k", 1.0))
    t = st.get("t", 0.0)
    sl, sl_sh, cuff = _sleeves(P, who)
    sw = 1.0 if who == "ellie" else 1.12
    L = (-100 * sw + dx, 150 + by)
    R = (100 * sw + dx, 150 + by)
    arm = PP._arm
    shake = st.get("shake", 0.0)
    jx = shake * 3.0 * math.sin(t * 41.0)
    jy = shake * 2.4 * math.sin(t * 33.0 + 1.0)
    if arms == "lap":
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 132 + dx, 330), (sd * 60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=sd * -160,
                open_k=0.2, flip=sd > 0)
        return
    if arms in ("note", "note_hold"):
        # both hands holding the folded note in front of the chest
        hy = lerp(430, 300, ease_out(k))
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 150 + dx, 340), (sd * 50 + dx + jx, hy + jy), P, sl, sl_sh, cuff,
                hand_rot=sd * -70, open_k=0.15, flip=sd > 0)
        nx, ny = _P(c, s, dx + jx, hy - 40 + jy)
        folded_note(cv, nx, ny, s * 0.9, rot=-4 + 2 * shake * math.sin(t * 23),
                    col=st.get("note_col", "#f6f3ea"))
        for sd in (-1, 1):   # thumbs over the note
            cv.drawPath(ellipse(*_P(c, s, sd * 44 + dx + jx, hy - 46 + jy), 9 * s, 13 * s), fill(P["skin"]))
        return
    if arms == "read":
        # holding an unfolded page up in front of him (we see the back of it)
        hy = lerp(430, 250, ease_out(k))
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 160 + dx, 330), (sd * 92 + dx + jx, hy + jy), P, sl, sl_sh, cuff,
                hand_rot=sd * -20, open_k=0.2, flip=sd > 0)
        px, py = _P(c, s, dx + jx, hy - 70 + jy)
        with Xf(cv, px, py, rot=2):
            cv.drawPath(rrect(-90 * s, -110 * s, 180 * s, 220 * s, 3 * s), fill(st.get("note_col", "#f7ead2")))
            for i in range(5):   # the ink showing through
                cv.drawLine(-60 * s, -60 * s + 26 * i * s, 60 * s - 30 * (i % 2) * s, -60 * s + 26 * i * s,
                            stroke("#9a7f8a", 3 * s, a=0.25))
            cv.drawLine(-90 * s, 0, 90 * s, 0, stroke("#000", 1.2 * s, a=0.12))
        return
    if arms == "book":
        u = ease_out(k)
        hy = lerp(420, 300, u)
        bk = st.get("book", BOOKS[0])
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 150 + dx, 360), (sd * 84 + dx, hy + 20), P, sl, sl_sh, cuff,
                hand_rot=sd * -40, open_k=0.25, flip=sd > 0)
        bx, by2 = _P(c, s, dx * 0.8, hy - 40)
        page = st.get("page", 0.0)
        book(cv, bx, by2, s * 1.0, rot=-3 + 2 * math.sin(t * 0.7), cover=bk[0], spine=bk[1], title=bk[2],
             upside=st.get("upside", False))
        if page > 0:    # turning a page: a white flash of paper at the top edge
            cv.drawPath(ellipse(bx, by2 - 100 * s, 50 * s * math.sin(math.pi * clamp(page)), 6 * s), fill("#ffffff", 0.9))
        for sd in (-1, 1):
            cv.drawPath(ellipse(*_P(c, s, sd * 72 + dx * 0.8, hy - 10), 10 * s, 14 * s), fill(P["skin"]))
        return
    if arms == "draw":
        # reaching out to the window at screen-left (side=-1) or right with one finger
        sd = st.get("side", -1)
        u = ease_io(k)
        other = R if sd < 0 else L
        arm(cv, c, s, other, (-sd * 132 + dx, 330), (-sd * 60 + dx, 450), P, sl, sl_sh, cuff,
            hand_rot=sd * 160, open_k=0.2, flip=sd < 0)
        shp = L if sd < 0 else R
        tip = st.get("tip", (sd * 230, 60))
        tx = lerp(sd * 80, tip[0], u) + dx
        ty = lerp(300, tip[1], u)
        el = (sd * 170 + dx, lerp(320, 200, u))
        a, b = _P(c, s, *shp), _P(c, s, *el)
        hd = _P(c, s, tx - sd * 60, ty + 30)
        S._sleeve_arm(cv, a, b, hd, sl, sl_sh, w=44, s=s, cuff=cuff)
        ang = math.degrees(math.atan2(tx - (tx - sd * 60), -(ty - (ty + 30))))
        S.point_hand(cv, *_P(c, s, tx, ty), s * 0.95, ang, P, press=st.get("press", 0.0))
        return
    if arms == "wave":
        u = ease_out(k)
        wv = math.sin(t * 9.0) * 14 * u
        other = L
        arm(cv, c, s, other, (-132 + dx, 330), (-60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
        arm(cv, c, s, R, (lerp(140, 190, u) + dx, lerp(330, 170, u)), (lerp(60, 170, u) + dx, lerp(450, 40, u)),
            P, sl, sl_sh, cuff, hand_rot=lerp(-160, 10 + wv, u), open_k=lerp(0.2, 0.95, u), flip=True)
        return
    if arms == "give":
        # one hand held out toward the camera with the folded note
        u = ease_out(k)
        arm(cv, c, s, L, (-132 + dx, 330), (-60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
        hd = (lerp(60, 30, u) + dx, lerp(450, 300, u))
        arm(cv, c, s, R, (150 + dx, 320), hd, P, sl, sl_sh, cuff, hand_rot=lerp(-160, -30, u), open_k=0.3, flip=True)
        nx, ny = _P(c, s, hd[0] - 10, hd[1] - 56)
        folded_note(cv, nx, ny, s * lerp(0.8, 1.15, u), rot=-10, col="#f7ead2", label="row 5" if u > 0.6 else None,
                    ink="#7a2f45", font=HER_FONT)
        cv.drawPath(ellipse(*_P(c, s, hd[0] - 30, hd[1] - 40), 11 * s, 15 * s), fill(P["skin"]))
        return
    if arms == "pole":
        # one hand up on a pole at his side (side = which side the pole is)
        sd = st.get("side", 1)
        u = ease_out(k)
        other = L if sd > 0 else R
        arm(cv, c, s, other, (-sd * 132 + dx, 330), (-sd * 60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=sd * 160,
            open_k=0.2, flip=sd < 0)
        shp = R if sd > 0 else L
        hx = st.get("pole_x", sd * 170)
        arm(cv, c, s, shp, (sd * 160 + dx, lerp(330, 150, u)), (hx, lerp(420, st.get("pole_y", 20), u)), P, sl, sl_sh,
            cuff, hand_rot=lerp(sd * -160, 0, u), open_k=0.0, flip=sd > 0)
        return
    if arms == "write":
        # forearms on the desk, a pen in the right hand
        for sd, shp in ((-1, L), (1, R)):
            mv = math.sin(t * 7.0) * 6 * st.get("writing", 1.0) if sd > 0 else 0.0
            arm(cv, c, s, shp, (sd * 150 + dx, 330), (sd * 50 + dx + mv, 420), P, sl, sl_sh, cuff,
                hand_rot=sd * -80, open_k=0.1, flip=sd > 0)
        px, py = _P(c, s, 50 + dx + math.sin(t * 7.0) * 6 * st.get("writing", 1.0), 380)
        cv.drawLine(px, py, px + 30 * s, py - 70 * s, stroke("#1a2a4a", 7 * s))
        return
    if arms == "phone":
        hy = lerp(430, 300, ease_out(k))
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 150 + dx, 340), (sd * 44 + dx, hy), P, sl, sl_sh, cuff, hand_rot=sd * -60,
                open_k=0.15, flip=sd > 0)
        S.phone(cv, *_P(c, s, dx, hy - 70), s * 0.55, rot=-4, glow=1.0)
        return
    if arms == "hug":     # an arm round someone at his side (side = where they are)
        sd = st.get("side", -1)
        arm(cv, c, s, L if sd < 0 else R, (sd * 200 + dx, 200), (sd * 300 + dx, 120), P, sl, sl_sh, cuff,
            hand_rot=sd * 60, open_k=0.5, flip=sd > 0)
        return


# ----------------------------------------------------------------- the bust (front)
def bust(cv, x, y, s, st):
    """Sam, Ellie or the driver from the waist up, face centre at (x, y), s px
    per unit.  st: who, arms (see _arms), k, plus the face keys of toon_chars
    (turn, look, lookv, smile, mouth, brow, brow_up, tear, blush, blink,
    eyes_closed), tilt (deg), wink (-1|1: one eye shut), bot (torso length),
    sil (0..1 silhouette), pal_over"""
    who = st.get("who", "sam")
    P = pal(who, st.get("pal_over"))
    female = who == "ellie"
    t = st.get("t", 0.0)
    c = (x, y + st.get("bounce", 0.0))
    st = dict(st)
    st.setdefault("blink", blink_curve(t + {"sam": 0.0, "ellie": 1.7, "driver": 0.9}[who],
                                       {"sam": 0.7, "ellie": 2.9, "driver": 1.6}[who]))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    bot = st.get("bot", 440)
    if who == "ellie":
        _ellie_hair_back(cv, c, s, P, st)
    elif who == "sam":
        _sam_hair_back(cv, c, s, P, st)
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
    if who == "sam":
        RG._hoodie(cv, c, s, P, dx, by, female=False)
        _headphones(cv, c, s, P, dx, by)
    elif who == "ellie":
        _raincoat(cv, c, s, P, dx, by, bot=bot)
    else:
        _uniform(cv, c, s, P, dx, by, bot=bot)
    tilt = st.get("tilt", 0.0)
    pv = _P(c, s, dx * 0.5, 60)
    with Xf(cv, *pv, rot=tilt):
        cv.translate(-pv[0], -pv[1])
        if who == "driver":
            for sd in (-1, 1):   # ears
                if sd * turn < 0.35:
                    cv.drawPath(ellipse(*_P(c, s, sd * 52 + dx * 0.2, 6), 9 * s, 16 * s), fill(P["skin_sh"]))
        C.head(cv, c, s, P, st, female=female)
        if who == "driver":
            S._lines(cv, c, s, P, st, 0.9, False)
            _beard(cv, c, s, P, st)
            _driver_hair(cv, c, s, P, st)
        elif who == "sam":
            _sam_hair_front(cv, c, s, P, st)
            S._glasses(cv, c, s, st, col=P["glasses"], big=True)
        else:
            _ellie_hair_front(cv, c, s, P, st)
        wk = st.get("wink", 0)
        if wk:
            ex = wk * 21.5 + turn * 13
            cv.drawPath(ellipse(*_P(c, s, ex, 6), 14 * s, 10 * s), fill(P["skin"]))
            ln = skia.Path()
            ln.moveTo(*_P(c, s, ex - 11, 5))
            ln.quadTo(*_P(c, s, ex, 11), *_P(c, s, ex + 11, 4))
            cv.drawPath(ln, stroke(P["lash"], 2.4 * s))
        if st.get("tear", 0.0) > 0.4:
            D._tear_track(cv, c, s, st)
    _arms(cv, c, s, P, st, who, dx, by)


# ----------------------------------------------------------------- the bust (back)
def back_bust(cv, x, y, s, st):
    """the same people from behind: shoulders and the back of the head.
    st: who, peek (-1..1: the head turning a little to one side), arms
    ('none' | 'wave' | 'pole'), k, side"""
    who = st.get("who", "sam")
    P = pal(who, st.get("pal_over"))
    t = st.get("t", 0.0)
    c = (x, y)
    peek = st.get("peek", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    if who == "sam":
        col, col_hi, col_sh = P["hood"], P["hood_hi"], P["hood_sh"]
    elif who == "ellie":
        col, col_hi, col_sh = P["coat"], P["coat_hi"], P["coat_sh"]
    else:
        col, col_hi, col_sh = P["uni"], P["uni_hi"], P["uni_sh"]
    sw = 1.0 if who == "ellie" else 1.12
    pts = [(-30, 86 + by), (-88 * sw, 104 + by), (-124 * sw, 160 + by), (-128 * sw, 440), (128 * sw, 440),
           (124 * sw, 160 + by), (88 * sw, 104 + by), (30, 86 + by)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 90), _P(c, s, 0, 440), [col_hi, col, col_sh])))
    cv.drawLine(*_P(c, s, 0, 150), *_P(c, s, 0, 440), stroke(col_sh, 2 * s, a=0.4))
    arms = st.get("arms", "none")
    k = ease_out(clamp(st.get("k", 1.0)))
    if arms in ("wave", "pole"):
        sd = st.get("side", 1)
        a = _P(c, s, sd * 104, 150 + by)
        if arms == "wave":
            wv = math.sin(t * 9.0) * 16 * k
            hx, hy = lerp(sd * 130, sd * 190 + wv, k), lerp(400, 30, k)
        else:
            hx, hy = st.get("pole_x", sd * 170), lerp(400, st.get("pole_y", 20), k)
        e = (lerp(sd * 136, sd * 200, k), lerp(300, 170, k))
        p = skia.Path()
        p.moveTo(*a)
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, hx, hy))
        cv.drawPath(p, stroke(col_sh, 52 * s))
        cv.drawPath(p, stroke(col, 44 * s))
        hx2, hy2 = _P(c, s, hx, hy - 20)
        if arms == "wave":
            PP.hand(cv, hx2, hy2 + 20 * s, s * 0.95, sd * 8 + wv * 0.5, P, open_k=0.95, flip=sd < 0)
        else:
            cv.drawPath(ellipse(hx2, hy2, 22 * s, 26 * s), fill(P["skin_sh"]))
    # collar / hood
    if who == "sam":
        hood = spline([_P(c, s, px, py) for px, py in [(-72, 96 + by), (0, 82 + by), (72, 96 + by), (62, 196 + by),
                                                      (0, 226 + by), (-62, 196 + by)]])
        cv.drawPath(hood, fill(col_sh))
        cv.drawPath(hood, stroke(shade(col_sh, 0.85), 2 * s))
        band = skia.Path()
        band.moveTo(*_P(c, s, -50, 100 + by))
        band.quadTo(*_P(c, s, 0, 80 + by), *_P(c, s, 50, 100 + by))
        cv.drawPath(band, stroke(P["phones"], 7 * s))
    elif who == "ellie":
        sc = skia.Path()
        sc.moveTo(*_P(c, s, -60, 98 + by))
        sc.quadTo(*_P(c, s, 0, 76 + by), *_P(c, s, 60, 98 + by))
        cv.drawPath(sc, stroke(P["scarf"], 36 * s))
        for kx in range(9):
            xx = -48 + 12 * kx
            cv.drawLine(*_P(c, s, xx, 84 + by), *_P(c, s, xx, 110 + by), stroke(P["scarf_sh"], 1.6 * s, a=0.6))
    else:
        cv.drawPath(rrect(*_P(c, s, -40, 80 + by), 80 * s, 26 * s, 8 * s), fill(P["shirt"]))
    # the neck and the back of the head
    cv.drawPath(rrect(*_P(c, s, -18 + peek * 6, 30), 36 * s, 60 * s, 14 * s), fill(P["skin_sh"]))
    hx = peek * 8
    for sd in (-1, 1):   # ears
        if sd * peek > -0.5:
            cv.drawPath(ellipse(*_P(c, s, sd * 54 + hx * 0.4, 4), 9 * s, 16 * s), fill(P["skin_sh"]))
    if who == "ellie":
        sw2 = wobble(t, 0.35, 1.0, 3.0)
        hair = [(-58 + hx, -40), (-68 + hx, 0), (-70, 40), (-64 + sw2 * 0.3, 74), (0, 84), (64 + sw2 * 0.3, 74),
                (70, 40), (68 + hx, 0), (58 + hx, -40), (hx, -92)]
        hp = spline([_P(c, s, px, py) for px, py in hair])
        cv.drawPath(hp, fill(P["hair"], shader=lin(_P(c, s, 0, -92), _P(c, s, 0, 84), [P["hair_hi"], P["hair"],
                                                                                      P["hair_sh"]])))
        for kx in range(10):
            xx = -54 + 12 * kx
            ln = skia.Path()
            ln.moveTo(*_P(c, s, xx * 0.5 + hx, -84))
            ln.quadTo(*_P(c, s, xx * 1.1 + hx, 0), *_P(c, s, xx * 1.05, 76))
            cv.drawPath(ln, stroke(P["hair_sh"], 1.2 * s, a=0.45))
        sx, sy = _P(c, s, 40 + hx, -44)
        cv.drawPath(star_path(sx, sy, 9 * s, rot=10), fill("#f2c84a"))
    elif who == "sam":
        hair = [(-56 + hx, -36), (-60 + hx, 0), (-50, 38), (0, 46), (50, 38), (60 + hx, 0), (56 + hx, -36), (hx, -90)]
        hp = spline([_P(c, s, px, py) for px, py in hair])
        cv.drawPath(hp, fill(P["hair"], shader=lin(_P(c, s, 0, -90), _P(c, s, 0, 46), [P["hair_hi"], P["hair"],
                                                                                      P["hair_sh"]])))
        for bx, byy, ang, L in ((-12, -84, -24, 12), (12, -87, 16, 14), (30, -79, 40, 10)):
            a = math.radians(ang)
            tp = skia.Path()
            tp.moveTo(*_P(c, s, bx - 8 + hx, byy + 6))
            tp.quadTo(*_P(c, s, bx + hx + math.sin(a) * L * 0.4, byy - L * 0.7),
                      *_P(c, s, bx + hx + math.sin(a) * L, byy - math.cos(a) * L))
            tp.quadTo(*_P(c, s, bx + hx + 4, byy - L * 0.3), *_P(c, s, bx + 8 + hx, byy + 6))
            tp.close()
            cv.drawPath(tp, fill(P["hair"]))
        for kx in range(7):
            xx = -40 + 13 * kx
            cv.drawLine(*_P(c, s, xx + hx, 6), *_P(c, s, xx + hx * 0.5, 40), stroke(P["hair_sh"], 1.5 * s, a=0.5))
        for sd in (-1, 1):     # the glasses' arms over his ears
            cv.drawLine(*_P(c, s, sd * 50 + hx * 0.4, -2), *_P(c, s, sd * 58 + hx * 0.4, 14), stroke(P["glasses"], 3 * s))
    else:
        cv.drawPath(ellipse(*_P(c, s, hx, -18), 56 * s, 70 * s), fill(P["skin"], shader=lin(
            _P(c, s, 0, -88), _P(c, s, 0, 40), [P["skin"], P["skin_sh"]])))
        ring = spline([_P(c, s, px, py) for px, py in [(-58 + hx, -20), (-50 + hx, 30), (0, 46), (50 + hx, 30),
                                                        (58 + hx, -20), (40 + hx, -8), (0, 10), (-40 + hx, -8)]])
        cv.drawPath(ring, fill(P["hair"]))


# ----------------------------------------------------------------- full length
def _legs(cv, c, s, P, who, pose, ph=0.0, k=0.0):
    """pose: 'stand' | 'walk' (ph: step phase) | 'jump' (k: 0 take-off .. 1
    landed) | 'step' (one foot up on a step)"""
    female = who == "ellie"
    lw = 62 if female else 74
    leg_c, leg_sh = (P["tights"], shade(P["tights"], 0.8)) if female else (P["jeans"], P["jeans_sh"])
    shoe, shoe_sh = (P["boots"], P["boots_sh"]) if female else (P["shoes"], P["shoes_sh"])
    for j, sd in enumerate((-1, 1)):
        hip = (sd * 40, 430)
        if pose == "walk":
            a = math.sin(2 * math.pi * ph + (0 if sd < 0 else math.pi))
            foot = (sd * 30 + a * 110, 1030 - max(0.0, -math.cos(2 * math.pi * ph + (0 if sd < 0 else math.pi))) * 40)
            knee = ((hip[0] + foot[0]) / 2 + 16, 730)
        elif pose == "jump":
            u = math.sin(math.pi * clamp(k))
            foot = (sd * lerp(36, 90, u) + (40 if sd > 0 else -10) * u, lerp(1030, 880, u))
            knee = (sd * lerp(40, 110, u), lerp(730, 640, u))
        elif pose == "step":
            foot = (sd * 34 + (60 if sd > 0 else 0), 1030 - (90 if sd > 0 else 0))
            knee = ((hip[0] + foot[0]) / 2 + (20 if sd > 0 else 0), 720 - (40 if sd > 0 else 0))
        else:
            foot = (sd * 38, 1030)
            knee = (sd * 40, 730)
        p = skia.Path()
        p.moveTo(*_P(c, s, *hip))
        p.lineTo(*_P(c, s, *knee))
        p.lineTo(*_P(c, s, *foot))
        cv.drawPath(p, stroke(leg_sh, (lw + 8) * s))
        cv.drawPath(p, stroke(leg_c, lw * s))
        if female:   # boots to the knee
            bp = skia.Path()
            bp.moveTo(*_P(c, s, knee[0] * 0.3 + foot[0] * 0.7, knee[1] * 0.45 + foot[1] * 0.55))
            bp.lineTo(*_P(c, s, *foot))
            cv.drawPath(bp, stroke(shoe, (lw + 6) * s))
        cv.drawPath(ellipse(*_P(c, s, foot[0] + 14, foot[1] + 14), 46 * s, 22 * s), fill(shoe))
        cv.drawPath(ellipse(*_P(c, s, foot[0] + 14, foot[1] + 24), 46 * s, 10 * s), fill(shoe_sh))
    if female:     # the skirt under the coat
        sk = poly([_P(c, s, -110, 400), _P(c, s, 110, 400), _P(c, s, 130, 620), _P(c, s, -130, 620)])
        cv.drawPath(sk, fill(P["skirt"], shader=lin(_P(c, s, 0, 400), _P(c, s, 0, 620), [P["skirt"], P["skirt_sh"]])))


def figure(cv, x, y, s, st):
    """full length: legs plus the bust (front or back); face centre at (x, y)
    st: as bust/back_bust plus view ('front'|'back'), pose, ph, jk"""
    who = st.get("who", "sam")
    P = pal(who, st.get("pal_over"))
    pose = st.get("pose", "stand")
    c = (x, y)
    bob = 0.0
    if pose == "walk":
        bob = -abs(math.sin(2 * math.pi * st.get("ph", 0.0))) * 10
    c = (x, y + bob * s)
    _legs(cv, c, s, P, who, pose, st.get("ph", 0.0), st.get("jk", 0.0))
    if who == "ellie":   # her coat is long: draw its skirt over the legs
        cv.drawPath(poly([_P(c, s, -128, 420), _P(c, s, 128, 420), _P(c, s, 140, 560), _P(c, s, -140, 560)]),
                    fill(P["coat_sh"]))
        cv.drawPath(poly([_P(c, s, -126, 420), _P(c, s, 126, 420), _P(c, s, 136, 550), _P(c, s, -136, 550)]),
                    fill(P["coat"], shader=lin(_P(c, s, 0, 420), _P(c, s, 0, 560), [P["coat"], P["coat_sh"]])))
    if st.get("suitcase"):
        sx, sy = _P(c, s, 190, 700)
        cv.drawPath(rrect(sx - 70 * s, sy, 140 * s, 300 * s, 16 * s), fill("#3f6f8f"))
        cv.drawPath(rrect(sx - 70 * s, sy, 140 * s, 300 * s, 16 * s), stroke("#2a4a60", 3 * s))
        cv.drawLine(sx, sy, sx, sy - 160 * s, stroke("#2a2d33", 8 * s))
        cv.drawCircle(sx - 50 * s, sy + 306 * s, 12 * s, fill("#111"))
        cv.drawCircle(sx + 50 * s, sy + 306 * s, 12 * s, fill("#111"))
    if st.get("view", "front") == "back":
        back_bust(cv, x, c[1], s, st)
    else:
        bust(cv, x, c[1], s, st)


# ================================================================= the bus, inside
# the bus in centimetres: x across (+ = the kerb side, with the doors), y up
# (negative; the floor is 0), z along the bus from the windscreen (0) back
BW = 122.0            # half the inside width
CEIL = -214.0
SILL = -98.0
WTOP = -190.0
SEAT_TOP = -104.0
CUSH = -46.0
ROWD = 84.0
UNIT = 0.16           # cm per figure unit
SEAT_X = {"win": 94.0, "aisle": 52.0}
BENCH_Z = (150.0, 300.0)     # the side-facing benches by the front door
FIRST_ROW = 3                # rows 1-2 are the benches; forward-facing seats start at row 3
LAST_ROW = 11
REAR = 330 + ROWD * (LAST_ROW - FIRST_ROW) + 110
DRIVER_AT = (-74.0, -124.0, 92.0)
POLES = [(1, 300.0), (-1, 300.0), (1, 330 + ROWD * 1.5), (-1, 330 + ROWD * 3.5), (1, 330 + ROWD * 5.5),
         (-1, 330 + ROWD * 6.5)]

BUS_COL = {
    "night": dict(seat="#2a4282", seat_hi="#3c5aa6", seat_sh="#1b2b5c", pat=("#f0c040", "#e0583e", "#56b4e0", "#8fd06a"),
                  wall="#aab8b6", wall_sh="#7f8c8a", panel="#a3aaa6", floor="#3a3f4a", floor_hi="#4e5462",
                  pole="#f2c22a", pole_sh="#b88c12", light="#fff6dc", trim="#5f6874", amb=(0.9, 0.93, 1.0),
                  outside=("#060b1e", "#141d3c")),  # noqa: E501
    "new": dict(seat="#8c2f3c", seat_hi="#ac4452", seat_sh="#5c1d27", pat=("#f0c040", "#f4e2c8", "#56b4e0", "#f08a50"),
                wall="#cfc8ba", wall_sh="#a39b8d", panel="#c4bcae", floor="#4a4440", floor_hi="#5e5752",
                pole="#e8e2d6", pole_sh="#a8a092", light="#fff1d2", trim="#6a6058", amb=(1.0, 0.97, 0.93),
                outside=("#0a0a1a", "#22183a")),
}


def row_z(r):
    """the z of a forward-facing row's seat (cushion middle)"""
    return 330 + ROWD * (r - FIRST_ROW)


def seat_at(row, side=1, seat="win"):
    """where a seated passenger's face centre is: (x, y, z)"""
    return (side * SEAT_X[seat], -122.0, row_z(row) + 8)


class View:
    """a pinhole camera inside the bus at (x, y, z), looking toward the rear
    (d = +1) or the front (d = -1); F = focal length in px"""

    def __init__(self, x=-10.0, y=-140.0, z=120.0, d=1, F=700.0, hz=960.0):
        self.x, self.y, self.z, self.d, self.F, self.hz = x, y, z, d, F, hz

    def depth(self, z):
        return (z - self.z) * self.d

    def P(self, x, y, z):
        Z = max(self.depth(z), 1.0)
        return (540 - self.d * (x - self.x) * self.F / Z, self.hz + (y - self.y) * self.F / Z)

    def s(self, z):
        return self.F * UNIT / max(self.depth(z), 1.0)

    def path(self, pts, close=True):
        p = skia.Path()
        for i, q in enumerate(pts):
            x, y = self.P(*q)
            if i == 0:
                p.moveTo(x, y)
            else:
                p.lineTo(x, y)
        if close:
            p.close()
        return p


def _bilerp(q, u, v):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = q
    ax, ay = lerp(x0, x1, u), lerp(y0, y1, u)
    bx, by = lerp(x3, x2, u), lerp(y3, y2, u)
    return lerp(ax, bx, v), lerp(ay, by, v)


def _moquette(cv, q, B, seed, sc):
    """the bus-seat pattern: little coloured squiggles over a quad (screen pts)"""
    for i in range(14):
        u, v = hash01(seed, i, 1), hash01(seed, i, 2)
        x, y = _bilerp(q, u, v)
        col = B["pat"][i % len(B["pat"])]
        L = (5 + 6 * hash01(seed, i, 3)) * sc
        a = math.tau * hash01(seed, i, 4)
        p = skia.Path()
        p.moveTo(x - math.cos(a) * L, y - math.sin(a) * L)
        p.quadTo(x + math.sin(a) * L * 0.8, y - math.cos(a) * L * 0.8, x + math.cos(a) * L, y + math.sin(a) * L)
        cv.drawPath(p, stroke(col, max(0.6, 2.2 * sc), a=0.75))


def _seat_pair(cv, V, B, row, side, part):
    """one double seat.  part: 'back' (the backrest) | 'cush' (the cushion)"""
    z = row_z(row)
    x0, x1 = side * 30.0, side * 121.0
    sc = V.F / max(V.depth(z), 1.0) * 0.12
    if part == "cush":
        zf, zb = z - 24, z + 30
        top = [(x0, CUSH, zf), (x1, CUSH, zf), (x1, CUSH, zb), (x0, CUSH, zb)]
        cv.drawPath(V.path(top), fill(B["seat_hi"]))
        front = [(x0, CUSH, zf), (x1, CUSH, zf), (x1, CUSH + 13, zf), (x0, CUSH + 13, zf)]
        cv.drawPath(V.path(front), fill(B["seat"]))
        q = [V.P(*p) for p in top]
        _moquette(cv, q, B, row * 7 + side, sc)
        # the dark under the seat and its leg
        und = [(x0, CUSH + 13, zf + 4), (x1, CUSH + 13, zf + 4), (x1, 0, zf + 10), (x0, 0, zf + 10)]
        cv.drawPath(V.path(und), fill("#14171d", 0.85))
        lx = side * 60
        cv.drawLine(*V.P(lx, CUSH + 13, zf + 8), *V.P(lx, 0, zf + 8), stroke("#8a9098", max(1.0, 4 * sc)))
        return
    zb = z + 32
    if V.d > 0:
        face = [(x0, CUSH, zb), (x1, CUSH, zb), (x1, SEAT_TOP, zb), (x0, SEAT_TOP, zb)]
        pth = V.path(face)
        pf = fill(B["seat"], shader=lin(V.P(0, SEAT_TOP, zb), V.P(0, CUSH, zb), [B["seat_hi"], B["seat"], B["seat_sh"]]))
        pf.setPathEffect(skia.CornerPathEffect.Make(10 * sc))
        cv.drawPath(pth, pf)
        q = [V.P(*p) for p in face]
        cv.save()
        cv.clipPath(pth, doAntiAlias=True)
        _moquette(cv, q, B, row * 13 + side * 5, sc)
        cv.drawLine(*V.P(x0, SEAT_TOP + 3, zb), *V.P(x1, SEAT_TOP + 3, zb), stroke("#ffffff", max(1.0, 4 * sc), a=0.18))
        cv.restore()
        po = stroke(B["seat_sh"], max(1.0, 1.6 * sc))
        po.setPathEffect(skia.CornerPathEffect.Make(10 * sc))
        cv.drawPath(pth, po)
        cv.drawLine(*V.P(side * 75, CUSH, zb), *V.P(side * 75, SEAT_TOP + 4, zb), stroke(B["seat_sh"], max(1.0, 3 * sc)))
        topf = [(x0, SEAT_TOP, zb), (x1, SEAT_TOP, zb), (x1, SEAT_TOP, zb + 7), (x0, SEAT_TOP, zb + 7)]
        cv.drawPath(V.path(topf), fill(B["seat_sh"]))
    else:
        # from behind: the back of the backrest and its chrome grab rail
        zb2 = zb + 7
        face = [(x0, CUSH + 20, zb2), (x1, CUSH + 20, zb2), (x1, SEAT_TOP, zb2), (x0, SEAT_TOP, zb2)]
        pth = V.path(face)
        pf = fill(B["seat"], shader=lin(V.P(0, SEAT_TOP, zb2), V.P(0, CUSH, zb2), [B["seat_hi"], B["seat"],
                                                                                   B["seat_sh"]]))
        pf.setPathEffect(skia.CornerPathEffect.Make(10 * sc))
        cv.drawPath(pth, pf)
        q = [V.P(*p) for p in face]
        cv.save()
        cv.clipPath(pth, doAntiAlias=True)
        _moquette(cv, q, B, row * 17 + side * 3, sc)
        cv.restore()
        topf = [(x0, SEAT_TOP, zb), (x1, SEAT_TOP, zb), (x1, SEAT_TOP, zb2), (x0, SEAT_TOP, zb2)]
        cv.drawPath(V.path(topf), fill(B["seat_hi"]))
        und = [(x0, CUSH + 20, zb2), (x1, CUSH + 20, zb2), (x1, 0, zb2), (x0, 0, zb2)]
        cv.drawPath(V.path(und), fill("#1a1d24", 0.6))


def _bench(cv, V, B, side):
    """the side-facing bench along the wall by the door"""
    z0, z1 = BENCH_Z
    xw, xi = side * BW, side * 80.0
    top = [(xw, CUSH, z0), (xi, CUSH, z0), (xi, CUSH, z1), (xw, CUSH, z1)]
    cv.drawPath(V.path(top), fill(B["seat_hi"]))
    front = [(xi, CUSH, z0), (xi, CUSH + 14, z0), (xi, CUSH + 14, z1), (xi, CUSH, z1)]
    cv.drawPath(V.path(front), fill(B["seat"]))
    back = [(xw, CUSH, z0), (xw, SEAT_TOP + 8, z0), (xw, SEAT_TOP + 8, z1), (xw, CUSH, z1)]
    cv.drawPath(V.path(back), fill(B["seat"]))
    sc = V.F / max(V.depth((z0 + z1) / 2), 1.0) * 0.12
    _moquette(cv, [V.P(*p) for p in back], B, 900 + side, sc)
    cv.drawPath(V.path([(xi, CUSH + 14, z0), (xi, 0, z0 + 6), (xi, 0, z1 - 6), (xi, CUSH + 14, z1)]),
                fill("#14171d", 0.8))


def _pole(cv, V, B, side, z, button=True):
    x = side * 30.0
    a, b = V.P(x, 0, z), V.P(x, CEIL, z)
    w = V.F / max(V.depth(z), 1.0) * 3.6
    cv.drawLine(*a, *b, stroke(B["pole_sh"], w * 1.25))
    cv.drawLine(*a, *b, stroke(B["pole"], w))
    cv.drawLine(a[0] - w * 0.2, a[1], b[0] - w * 0.2, b[1], stroke("#ffffff", w * 0.25, a=0.5))
    if button:
        bx, by = V.P(x, -118, z)
        cv.drawPath(rrect(bx - w * 1.1, by - w * 1.5, w * 2.2, w * 3.0, w * 0.5), fill("#d02a2a"))
        cv.drawCircle(bx, by, w * 0.6, fill("#ff6a5a"))


def _people_item(V, p, t):
    """a drawable for one person inside the bus: p has who, at=(x, y, z) of the
    face centre, plus the bust/figure keys; full=True draws the whole figure"""
    x, y, z = p["at"]

    def draw(cv):
        px, py = V.P(x, y, z)
        s = V.s(z) * p.get("scale", 1.0)
        st = dict(p, t=t)
        if V.d < 0 and not p.get("facing"):
            st["view"] = "back"
        if p.get("full"):
            figure(cv, px, py, s, st)
        elif st.get("view") == "back":
            back_bust(cv, px, py, s, st)
        else:
            bust(cv, px, py, s, st)
    return (V.depth(z), draw)


def _outside_lights(cv, V, t, B, speed=1100.0, seed=0, weather="clear"):
    """the night city streaming past, in the same perspective (drawn to its
    own layer, which is blurred: it's out of focus through the glass)"""
    L = 7000.0
    kinds = [("lamp", "#ffb24a", 34, -640), ("win", "#ffd690", 55, -260), ("win", "#fff0c8", 40, -420),
             ("neon", "#ff5aa8", 30, -230), ("neon", "#4ae0e8", 26, -280), ("car", "#ff4a3a", 12, -60),
             ("high", "#ffe2a0", 20, -1200), ("high", "#cfe0ff", 18, -1700), ("lamp", "#ffc56a", 30, -640)]
    for i in range(150):
        sd = 1 if hash01(seed, i, 1) < 0.5 else -1
        kind, col, size, yy = kinds[int(hash01(seed, i, 2) * len(kinds))]
        X = sd * (BW + 200 + 3200 * hash01(seed, i, 3) ** 1.6)
        if kind == "high":
            X = sd * (BW + 1800 + 3000 * hash01(seed, i, 3))
        Y = yy - 120 * hash01(seed, i, 4)
        z0 = L * hash01(seed, i, 5)
        z = (z0 + speed * t) % L - 3000
        if V.depth(z) < 40:
            continue
        x1, y1 = V.P(X, Y, z)
        x0, y0 = V.P(X, Y, z - speed * 0.05)
        r = size * V.F / V.depth(z)
        if r < 0.5 or x1 < -400 or x1 > W + 400 or y1 < -400 or y1 > H + 400:
            continue
        tw = 0.75 + 0.25 * math.sin(t * 3 + i)
        cv.drawLine(x0, y0, x1, y1, stroke(col, r * 1.6, a=0.75 * tw))
        cv.drawCircle(x1, y1, r * 2.4, fill(col, 0.25 * tw))
    # the road ahead (seen through the windscreen) and the lane dashes coming at us
    if V.d < 0:
        road = [(-900, 40, -6000), (900, 40, -6000), (900, 40, -60), (-900, 40, -60)]
        cv.drawPath(V.path(road), fill("#10131c"))
        for k in range(16):
            zz = -((k * 420 - speed * t) % 6000) - 60
            if V.depth(zz) < 80:
                continue
            for lx in (-180, 180):
                cv.drawPath(V.path([(lx - 6, 40, zz), (lx + 6, 40, zz), (lx + 6, 40, zz - 180),
                                    (lx - 6, 40, zz - 180)]), fill("#e8e0c8", 0.8))
        # a traffic light ahead, and the glow of the city beyond
        tx, ty = V.P(260, -520, -3800)
        cv.drawCircle(tx, ty, 18, fill(st_traffic(t), 0.95))
        cv.drawCircle(tx, ty, 60, fill(st_traffic(t), 0.25))
        cv.drawRect(skia.Rect.MakeLTRB(0, V.hz - 120, W, V.hz + 40), fill("#3a2a5a", 0.25, blur=40))
    if weather == "snow":
        for i in range(140):
            x = (W * hash01(seed, i, 21) + t * 90 * (0.5 + hash01(seed, i, 22))) % W
            y = (H * hash01(seed, i, 23) + t * 160) % H
            cv.drawCircle(x, y, 2 + 3 * hash01(seed, i, 24), fill("#ffffff", 0.7))


def st_traffic(t):
    return "#3aff8a" if (t % 9.0) < 5.5 else "#ff3a2a"


def _window_glass(cv, V, side, t, st, B):
    """rain and fog on one side's windows (drawn on the inside layer)"""
    z0, z1 = (BENCH_Z[0] - 40, REAR - 50)
    rain = st.get("rain", 0.6)
    fog = st.get("fog", {})
    if rain > 0:
        for i in range(int(260 * rain)):
            z = lerp(z0, z1, hash01(side, i, 31))
            y = lerp(SILL - 2, WTOP + 2, hash01(side, i, 32))
            if V.depth(z) < 40:
                continue
            x, yy = V.P(side * BW, y, z)
            r = V.F / V.depth(z) * (0.5 + 0.9 * hash01(side, i, 33))
            if r < 0.4:
                continue
            cv.drawCircle(x, yy, r * 1.3, fill("#cfdcf0", 0.28))
            cv.drawCircle(x - r * 0.4, yy - r * 0.4, r * 0.5, fill("#ffffff", 0.55))
    for (fz0, fz1, amt) in fog.get(side, []):
        pane = [(side * BW, SILL - 3, fz0), (side * BW, SILL - 3, fz1), (side * BW, WTOP + 3, fz1),
                (side * BW, WTOP + 3, fz0)]
        cv.drawPath(V.path(pane), fill("#d8e0ea", 0.42 * amt))
    for star in st.get("stars", []):
        # (side, y, z, size cm, k): a little star drawn through the fog
        sd, y, z, sz, k = star
        if sd != side or k <= 0:
            continue
        pts = []
        for j in range(10):
            a = math.radians(-90 + 36 * j)
            rr = sz if j % 2 == 0 else sz * 0.45
            pts.append((side * BW, y + rr * math.sin(a), z + rr * math.cos(a)))
        n = max(2, int(round(10 * k)) + 1)
        p = V.path(pts[:n] if k < 1 else pts, close=k >= 1)
        w = V.F / max(V.depth(z), 1) * 1.6
        cv.drawPath(p, stroke("#1a2440", w * 1.8, a=0.55))
        cv.drawPath(p, stroke("#ffffff", w * 0.5, a=0.35))


def _shell(cv, V, B, t, st):
    """floor, ceiling, walls, windows, the far end"""
    d = V.d
    zn = V.z + d * 22
    zf = REAR if d > 0 else 0.0
    # floor
    cv.drawPath(V.path([(-BW, 0, zn), (BW, 0, zn), (BW, 0, zf), (-BW, 0, zf)]), fill(B["floor"]))
    for sd in (-1, 1):
        cv.drawPath(V.path([(sd * 28, 0, zn), (sd * 31, 0, zn), (sd * 31, 0, zf), (sd * 28, 0, zf)]),
                    fill("#c9a83a", 0.55))
    for i in range(40):
        z = lerp(min(zn, zf), max(zn, zf), hash01(i, 71))
        x = lerp(-BW, BW, hash01(i, 72))
        if V.depth(z) < 30:
            continue
        cv.drawCircle(*V.P(x, 0, z), V.F / V.depth(z) * 1.2, fill(B["floor_hi"], 0.6))
    # ceiling and the two strip lights
    cv.drawPath(V.path([(-BW, CEIL, zn), (BW, CEIL, zn), (BW, CEIL, zf), (-BW, CEIL, zf)]), fill(B["panel"]))
    for sd in (-1, 1):
        pts = [(sd * 55, CEIL + 1, zn), (sd * 63, CEIL + 1, zn), (sd * 63, CEIL + 1, zf), (sd * 55, CEIL + 1, zf)]
        cv.drawPath(V.path([(sd * 45, CEIL + 1, zn), (sd * 73, CEIL + 1, zn), (sd * 73, CEIL + 1, zf),
                            (sd * 45, CEIL + 1, zf)]), fill(B["light"], 0.25, blur=8))
        cv.drawPath(V.path(pts), fill(B["light"]))
    for sd in (-1, 1):
        x = sd * BW
        # lower wall, window band, upper panel with ad cards
        cv.drawPath(V.path([(x, 0, zn), (x, SILL, zn), (x, SILL, zf), (x, 0, zf)]),
                    fill(B["wall"], shader=lin(V.P(x, 0, (zn + zf) / 2), V.P(x, SILL, (zn + zf) / 2),
                                               [B["wall_sh"], B["wall"]])))
        cv.drawPath(V.path([(x, WTOP, zn), (x, CEIL, zn), (x, CEIL, zf), (x, WTOP, zf)]), fill(B["panel"]))
        cv.drawPath(V.path([(sd * (BW - 4), SILL, zn), (x, SILL, zn), (x, SILL, zf), (sd * (BW - 4), SILL, zf)]),
                    fill(B["trim"]))
        k = 0
        z = 230.0
        while z < REAR - 60:
            if V.depth(z) > 30 and V.depth(z + 90) > 30:
                card = [(x, WTOP - 4, z), (x, CEIL + 4, z), (x, CEIL + 4, z + 90), (x, WTOP - 4, z + 90)]
                cols = ["#e86a4a", "#4a8ad8", "#f0c040", "#5ab07a", "#d85a9a"]
                cv.drawPath(V.path(card), fill(cols[(k + (sd > 0)) % 5], 0.9))
                inner = [(x, WTOP - 9, z + 6), (x, CEIL + 9, z + 6), (x, CEIL + 9, z + 46), (x, WTOP - 9, z + 46)]
                cv.drawPath(V.path(inner), fill("#ffffff", 0.55))
            z += 170
            k += 1
        # window pillars and the frame lines
        z = BENCH_Z[0] - 40
        while z < REAR:
            if V.depth(z) > 25:
                cv.drawPath(V.path([(x, SILL, z - 6), (x, WTOP, z - 6), (x, WTOP, z + 6), (x, SILL, z + 6)]),
                            fill(B["trim"]))
            z += 168
        for yy in (SILL - 2, WTOP + 2):
            cv.drawLine(*V.P(x, yy, max(zn, 1) if d > 0 else zn), *V.P(x, yy, zf), stroke("#20242c", 3))
        if d < 0 and sd > 0:
            # the front doors (glass, folding) opposite the driver
            for j, (a, b) in enumerate(((30, 85), (85, 140))):
                cv.drawPath(V.path([(x, 0, a), (x, -205, a), (x, -205, b), (x, 0, b)]), stroke("#2a2f38", 5))
                cv.drawLine(*V.P(x, -100, a + 4), *V.P(x, -100, b - 4), stroke("#c9ced6", 4))
    # the far end
    if d > 0:
        cv.drawPath(V.path([(-BW, 0, REAR), (BW, 0, REAR), (BW, SILL + 10, REAR), (-BW, SILL + 10, REAR)]),
                    fill(B["wall_sh"]))
        cv.drawPath(V.path([(-BW, WTOP + 20, REAR), (BW, WTOP + 20, REAR), (BW, CEIL, REAR), (-BW, CEIL, REAR)]),
                    fill(B["panel"]))
        # the long back seat
        zb = REAR - 40
        cv.drawPath(V.path([(-BW, CUSH + 20, zb), (BW, CUSH + 20, zb), (BW, SEAT_TOP - 4, REAR - 4),
                            (-BW, SEAT_TOP - 4, REAR - 4)]), fill(B["seat"]))
        cv.drawPath(V.path([(-BW, CUSH + 20, zb), (BW, CUSH + 20, zb), (BW, CUSH + 30, zb - 40),
                            (-BW, CUSH + 30, zb - 40)]), fill(B["seat_hi"]))
    else:
        _front(cv, V, B, t, st)


def _front(cv, V, B, t, st):
    """looking forward: the dashboard, the driver's cab, the NEXT STOP sign"""
    # the wall above the windscreen and the sign
    cv.drawPath(V.path([(-BW, CEIL, 4), (BW, CEIL, 4), (BW, -196, 4), (-BW, -196, 4)]), fill("#2a2e36"))
    sx0, sy0 = V.P(-62, -211, 5)
    sx1, sy1 = V.P(62, -199, 5)
    cv.drawPath(rrect(sx0, sy0, sx1 - sx0, sy1 - sy0, 3), fill("#0a0b0e"))
    req = st.get("stop_req", 0.0)
    txt = "STOP REQUESTED" if req > 0.5 else st.get("next_stop", "NEXT STOP: WILLOW LANE")
    col = "#ff3a2a" if req > 0.5 else "#ffb02a"
    f = skia.Font(skia.Typeface.MakeFromFile(MONO_B), max(4.0, (sy1 - sy0) * 0.78))
    tw = f.measureText(txt)
    sc = min(1.0, (sx1 - sx0) * 0.92 / max(tw, 1))
    with Xf(cv, (sx0 + sx1) / 2, (sy0 + sy1) / 2 + (sy1 - sy0) * 0.28, s=sc):
        cv.drawString(txt, -tw / 2, 0, f, fill(col))
        cv.drawString(txt, -tw / 2, 0, f, fill(col, 0.5, blur=3))
    # the dashboard below the windscreen
    cv.drawPath(V.path([(-BW, 0, 4), (BW, 0, 4), (BW, -88, 4), (-BW, -88, 4)]), fill("#1c1f26"))
    cv.drawPath(V.path([(-BW, -88, 4), (BW, -88, 4), (BW, -92, 40), (-BW, -92, 40)]), fill("#2a2e36"))
    for i in range(5):     # little dashboard lights
        x = -110 + 9 * i
        cv.drawCircle(*V.P(x, -94, 36), 3, fill(("#4aff8a", "#ffb02a", "#4ab0ff", "#4aff8a", "#ff4a3a")[i], 0.9))
    # pillars either side of the windscreen
    for sd in (-1, 1):
        cv.drawPath(V.path([(sd * BW, 0, 4), (sd * (BW - 14), 0, 4), (sd * (BW - 14), CEIL, 4), (sd * BW, CEIL, 4)]),
                    fill("#2a2e36"))
    # the interior mirror
    mx, my = V.P(-20, -186, 8)
    ms = V.F / max(V.depth(8), 1)
    cv.drawPath(rrect(mx - 22 * ms, my - 6 * ms, 44 * ms, 12 * ms, 3 * ms), fill("#20242c"))
    cv.drawPath(rrect(mx - 20 * ms, my - 4.5 * ms, 40 * ms, 9 * ms, 2 * ms), fill("#6a7488"))


def _cab(cv, V, B, t, st):
    """the driver's seat, wheel and the screen behind him (as drawables)"""
    items = []
    dx, dy, dz = DRIVER_AT
    drv = st.get("driver", {})

    def seat(cv):
        cv.drawPath(V.path([(dx - 32, -50, dz + 26), (dx + 32, -50, dz + 26), (dx + 30, -98, dz + 30),
                            (dx - 30, -98, dz + 30)]), fill("#22262e"))

    def wheel(cv):
        cx, cy = V.P(dx, -98, dz - 46)
        r = V.F / max(V.depth(dz - 46), 1) * 24
        cv.drawPath(ellipse(cx, cy, r, r * 0.45), stroke("#15171c", r * 0.16))

    def screen(cv):
        cv.drawPath(V.path([(-BW + 2, -40, dz + 52), (-34, -40, dz + 52), (-34, -192, dz + 52),
                            (-BW + 2, -192, dz + 52)]), fill("#cfe0ee", 0.16))
        cv.drawPath(V.path([(-34, -40, dz + 52), (-34, -192, dz + 52)], close=False), stroke("#4a525e", 4))
    person = dict(dict(who="driver", at=(dx, dy, dz)), **drv)
    if V.d < 0:
        items += [(V.depth(dz - 46), wheel), (V.depth(dz + 2), _people_item(V, person, t)[1]),
                  (V.depth(dz + 28), seat), (V.depth(dz + 52), screen)]
    return items


def render_bus(R, st, t):
    """inside the night bus.  st: view (a View, or None for the default
    rear-facing one), cam (a 2D WD.Camera over the drawing), bus ('night' |
    'new'), people [dicts: who, at=(x, y, z) face centre (see seat_at), plus
    bust/figure keys (full=True: full length; facing=True: a front view even
    looking forward)], rain, fog {side: [(z0, z1, amount)]}, stars [(side, y,
    z, size, k)], speed (cm/s), stop_req, next_stop, driver (bust keys),
    weather ('clear'|'snow'), focus (z, blur): everything beyond z blurred,
    sweep (passing-streetlight light, 0..1), seat_cut {row: top y}"""
    t = st.get("tw", t)
    from toon import blur_rgba, lit, over_premul
    import toon_world as WD
    B = BUS_COL[st.get("bus", "night")]
    V = st.get("view") or View()
    sway = st.get("sway", 1.0)
    V = View(V.x + sway * 1.2 * math.sin(t * 1.1), V.y + sway * 0.5 * math.sin(t * 6.3), V.z, V.d, V.F, V.hz)
    cam = st.get("cam") or WD.Camera()
    cam = WD.Camera(cam.cx, cam.cy, cam.zoom, rot=cam.rot + sway * 0.35 * math.sin(t * 0.9))
    # 1. outside, out of focus
    s0 = new_surface()
    c0 = s0.getCanvas()
    top, bot = B["outside"]
    c0.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [top, bot])))
    with cam.layer(c0, 1.0):
        _outside_lights(c0, V, t, B, speed=st.get("speed", 1100.0), seed=st.get("seed", 0),
                        weather=st.get("weather", "clear"))
    out = cv2.GaussianBlur(to_bgr_float(s0), (0, 0), st.get("out_blur", 9.0))
    # 2. the inside: the shell, then everything else back to front
    focus = st.get("focus")
    layers = [new_surface(), new_surface()]
    for L in layers:
        L.getCanvas().clear(skia.Color4f(0, 0, 0, 0))
    items = []
    seat_cut = st.get("seat_cut", {})
    for r in range(FIRST_ROW, LAST_ROW + 1):
        for sd in (-1, 1):
            if r in seat_cut and sd == seat_cut[r][0]:
                continue
            for part, dz in (("back", 32), ("cush", -24)):
                zz = row_z(r) + dz
                if V.depth(zz) > 18 and V.depth(row_z(r) - 30) > 5:
                    items.append((V.depth(zz), (lambda c, r=r, sd=sd, part=part: _seat_pair(c, V, B, r, sd, part))))
    for sd in (-1, 1):
        zm = (BENCH_Z[0] + BENCH_Z[1]) / 2
        if V.depth(BENCH_Z[0]) > 18:
            items.append((V.depth(zm) + 40, (lambda c, sd=sd: _bench(c, V, B, sd))))
    for sd, z in POLES:
        if V.depth(z) > 12:
            items.append((V.depth(z), (lambda c, sd=sd, z=z: _pole(c, V, B, sd, z))))
    for p in st.get("people", []):
        if V.depth(p["at"][2]) > 10:
            items.append(_people_item(V, p, t))
    items += _cab(None, V, B, t, st) if V.d < 0 else []
    items.sort(key=lambda it: -it[0])
    amb = st.get("amb", B["amb"])
    for li, L in enumerate(layers):
        if li == 1 and focus is None:
            break
        cv = L.getCanvas()
        with cam.layer(cv, 1.0), lit(cv, amb, "#fff0d0", st.get("key_k", 0.12), (540, 300), 1400):
            if li == 0:
                _shell(cv, V, B, t, st)
                for sd in (-1, 1):
                    _window_glass(cv, V, sd, t, st, B)
            for depth, fn in items:
                far = focus is None or depth > focus[0]
                if far == (li == 0):
                    fn(cv)
    inside_bg = to_bgra_float(layers[0])
    if focus is not None and focus[1] > 0.5:
        inside_bg = blur_rgba(inside_bg, focus[1])
        out = cv2.GaussianBlur(out, (0, 0), focus[1] * 0.6)
    img = over_premul(out, inside_bg)
    if focus is not None:
        img = over_premul(img, to_bgra_float(layers[1]))
    # passing streetlights: a warm wash that slides through the bus
    sw = st.get("sweep", 1.0)
    if sw > 0:
        ph = (t * st.get("speed", 1100.0) / 1500.0) % 1.0
        xs = lerp(-500, W + 500, ph) if V.d > 0 else lerp(W + 500, -500, ph)
        g = np.zeros((H, W, 1), np.float32)
        xx = np.arange(W, dtype=np.float32)[None, :, None]
        g = np.exp(-((xx - xs) / 380.0) ** 2) * 0.13 * sw
        img = img + g * np.array([0.55, 0.8, 1.0], np.float32)
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= her window, close
def star_partial(cx, cy, r, k, rot=0.0, wob=0.0, seed=0):
    """the outline of a star drawn by a finger, k = 0..1 of the way round;
    returns (path, tip)"""
    pts = []
    for j in range(11):
        a = math.radians(rot - 90 + 36 * (j % 10))
        rr = (r if j % 2 == 0 else r * 0.45) * (1 + wob * (hash01(seed, j % 10) - 0.5))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    k = clamp(k)
    n = k * 10
    p = skia.Path()
    p.moveTo(*pts[0])
    tip = pts[0]
    for j in range(1, 11):
        if j <= n:
            p.lineTo(*pts[j])
            tip = pts[j]
        else:
            f = n - (j - 1)
            if f > 0:
                tip = (lerp(pts[j - 1][0], pts[j][0], f), lerp(pts[j - 1][1], pts[j][1], f))
                p.lineTo(*tip)
            break
    return p, tip


def two_figures(cx, cy, sz, k):
    """two little stick people holding hands (her last-night doodle); returns
    (path, tip) drawn up to k"""
    segs = []
    for sd in (-1, 1):
        hx = cx + sd * sz * 0.55
        segs.append(("circle", hx, cy - sz * 0.75, sz * 0.22))
        segs.append(("line", hx, cy - sz * 0.5, hx, cy + sz * 0.25))
        segs.append(("line", hx, cy + sz * 0.25, hx - sz * 0.22, cy + sz * 0.8))
        segs.append(("line", hx, cy + sz * 0.25, hx + sz * 0.22, cy + sz * 0.8))
        segs.append(("line", hx, cy - sz * 0.25, hx - sd * sz * 0.55 + sd * 0.02 * sz, cy - sz * 0.05))
        segs.append(("line", hx, cy - sz * 0.25, hx + sd * sz * 0.35, cy - sz * 0.0))
    # a tiny heart above them
    n = len(segs) + 1
    p = skia.Path()
    tip = (cx, cy)
    for i, sgm in enumerate(segs):
        f = clamp(k * n - i)
        if f <= 0:
            break
        if sgm[0] == "circle":
            _, x, y, r = sgm
            p.addArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), -90, 360 * f)
            a = math.radians(-90 + 360 * f)
            tip = (x + r * math.cos(a), y + r * math.sin(a))
        else:
            _, x0, y0, x1, y1 = sgm
            p.moveTo(x0, y0)
            tip = (lerp(x0, x1, f), lerp(y0, y1, f))
            p.lineTo(*tip)
    f = clamp(k * n - len(segs))
    if f > 0:
        hp = S.heart_partial(cx, cy - sz * 1.35, sz * 0.5, sz * 0.45, f)
        if isinstance(hp, tuple):
            p.addPath(hp[0])
            tip = hp[1]
        else:
            p.addPath(hp)
    return p, tip


def render_window(R, st, t):
    """her window, close: the city's lights out of focus beyond the glass,
    raindrops, fog, and what she draws in it.  st: marks [dict(kind='star'|
    'two', x, y, size, k, rot)], hand (index of the mark being drawn, or None),
    fog (0..1), rain (0..1), speed (1 = the bus moving), sill (show the
    window's bottom edge), cam, sky (top, bottom), tint"""
    t = st.get("tw", t)
    from toon import over_premul
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    speed = st.get("speed", 1.0)
    s0 = new_surface()
    c0 = s0.getCanvas()
    top, bot = st.get("sky", ("#070c22", "#1d2550"))
    c0.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [top, bot])))
    cols = ["#ffb24a", "#ffd690", "#fff0c8", "#ff5aa8", "#4ae0e8", "#ff4a3a", "#ffe2a0", "#9ac8ff"]
    with cam.layer(c0, 0.5):
        for layer, (v, n, r0, ys) in enumerate([(70, 40, 10, (300, 1300)), (260, 30, 22, (500, 1500)),
                                                 (900, 14, 40, (700, 1700))]):
            for i in range(n):
                x = (W * 2 * hash01(layer, i, 1) - v * t * speed) % (W + 800) - 400
                y = lerp(*ys, hash01(layer, i, 2))
                r = r0 * (0.6 + 0.8 * hash01(layer, i, 3))
                col = cols[int(hash01(layer, i, 4) * len(cols))]
                tw = 0.75 + 0.25 * math.sin(t * 2.0 + i)
                c0.drawCircle(x, y, r * 2.2, fill(col, 0.22 * tw))
                c0.drawCircle(x, y, r, fill(col, 0.7 * tw))
    out = cv2.GaussianBlur(to_bgr_float(s0), (0, 0), st.get("out_blur", 14.0))
    # the glass: fog, the marks cut through it, raindrops
    s1 = new_surface()
    c1 = s1.getCanvas()
    c1.clear(skia.Color4f(0, 0, 0, 0))
    fog = st.get("fog", 1.0)
    tips = []
    with cam.layer(c1, 1.0):
        if fog > 0:
            c1.drawRect(skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), fill("#c9d3e0", 0.5 * fog))
            for i in range(60):
                c1.drawCircle(W * hash01(i, 51) * 1.4 - 200, H * hash01(i, 52) * 1.2 - 100, 60 + 120 * hash01(i, 53),
                              fill("#e8eef6" if i % 2 else "#a9b6c8", 0.12 * fog, blur=40))
            clr = skia.Paint(AntiAlias=True)
            clr.setStyle(skia.Paint.kStroke_Style)
            clr.setStrokeCap(skia.Paint.kRound_Cap)
            clr.setStrokeJoin(skia.Paint.kRound_Join)
            clr.setBlendMode(skia.BlendMode.kDstOut)
            for m in st.get("marks", []):
                if m["k"] <= 0:
                    continue
                if m.get("kind", "star") == "star":
                    p, tip = star_partial(m["x"], m["y"], m["size"], m["k"], rot=m.get("rot", 0.0), wob=0.12,
                                          seed=int(m["x"]))
                else:
                    p, tip = two_figures(m["x"], m["y"], m["size"], m["k"])
                tips.append(tip)
                clr.setStrokeWidth(m.get("w", 22))
                c1.drawPath(p, clr)
                c1.drawPath(p, stroke("#ffffff", m.get("w", 22) * 0.18, a=0.25 * fog))
        rain = st.get("rain", 0.8)
        for i in range(int(140 * rain)):
            x = (W + 200) * hash01(i, 61) - 100
            y = (H + 200) * hash01(i, 62) - 100
            r = 4 + 10 * hash01(i, 63) ** 2
            c1.drawCircle(x, y, r, fill("#0a0f1e", 0.18))
            c1.drawCircle(x, y, r * 0.8, fill("#dfe8f6", 0.22))
            c1.drawCircle(x - r * 0.35, y - r * 0.35, r * 0.3, fill("#ffffff", 0.7))
        for i in range(int(6 * rain)):        # a few drops running along the glass
            y0 = (H * hash01(i, 71) + t * 160 * (0.6 + hash01(i, 72))) % (H + 200) - 100
            x0 = W * hash01(i, 73) - (t * 90 * speed) % 200
            c1.drawLine(x0 + 30, y0 - 50, x0, y0, stroke("#dfe8f6", 3, a=0.3))
            c1.drawCircle(x0, y0, 7, fill("#dfe8f6", 0.5))
        if st.get("sill", False):
            c1.drawRect(skia.Rect.MakeLTRB(-600, 1640, W + 600, 1700), fill("#20242c"))
            c1.drawRect(skia.Rect.MakeLTRB(-600, 1700, W + 600, H + 600), fill("#8c9997"))
    img = over_premul(out, to_bgra_float(s1))
    # her hand drawing (sharp, in front of the glass)
    hi = st.get("hand")
    if hi is not None and hi < len(tips):
        s2 = new_surface()
        c2 = s2.getCanvas()
        c2.clear(skia.Color4f(0, 0, 0, 0))
        P = pal("ellie")
        with cam.layer(c2, 1.0):
            tx, ty = tips[hi]
            hs = st.get("hand_s", 1.6)
            a = (tx - 330 * hs, ty + 700 * hs)
            b = (tx - 150 * hs, ty + 330 * hs)
            d = (tx - 22 * hs, ty + 120 * hs)
            S._sleeve_arm(c2, a, b, d, P["coat"], P["coat_sh"], w=62, s=hs, cuff=P["coat_sh"])
            ang = math.degrees(math.atan2(tx - d[0], -(ty - d[1])))
            S.point_hand(c2, tx, ty, hs, ang, P, press=0.5)
        img = over_premul(img, to_bgra_float(s2))
    tint = st.get("tint")
    if tint is not None:
        img = img * np.array(tint, np.float32)
    return PP.finish(img, st)


# ================================================================= outside: the street at night
STREET_Y = 1230        # the far kerb
ROAD_Y = 1560          # the near kerb
WALK_Y = 1720          # where people on the near pavement stand (feet)
BUS_Y = 1528           # where the bus's wheels touch the road
PERSON_S = 0.2         # a person on the near pavement


def _sky(cv, top="#060b1e", bot="#24204a", glow="#5a3a6a"):
    cv.drawRect(skia.Rect.MakeLTRB(-2000, -2000, W + 2000, 1300), fill("#000", shader=lin((0, -400), (0, 1250),
                                                                                       [top, bot, glow], [0, 0.7, 1])))


def _skyline(cv, seed, y0=1180, col="#0d1228", lit="#ffcf86", dens=0.35):
    x = -1400
    i = 0
    while x < W + 1400:
        w = 110 + 160 * hash01(seed, i, 1)
        h = 220 + 640 * hash01(seed, i, 2) ** 1.4
        cv.drawRect(skia.Rect.MakeLTRB(x, y0 - h, x + w + 2, y0), fill(col))
        for r in range(int(h / 34)):
            for c in range(int(w / 26)):
                if hash01(seed, i, r, c) < dens:
                    cv.drawRect(skia.Rect.MakeXYWH(x + 8 + 26 * c, y0 - h + 14 + 34 * r, 12, 16),
                                fill(lit, 0.35 + 0.4 * hash01(seed, i, r, c, 9)))
        x += w + 6
        i += 1


def _library(cv, t):
    """the public library across the road: stone, columns, tall lit windows"""
    x0, x1, yb = -260, 1340, STREET_Y - 6
    stone, stone_sh = "#8a8478", "#5e594f"
    cv.drawRect(skia.Rect.MakeLTRB(x0, yb - 640, x1, yb), fill(stone, shader=lin((0, yb - 640), (0, yb),
                                                                              [shade(stone, 1.1), stone_sh])))
    # pediment and frieze
    cv.drawPath(poly([(x0 + 40, yb - 640), (x1 - 40, yb - 640), ((x0 + x1) / 2, yb - 800)]), fill(shade(stone, 1.05)))
    cv.drawPath(poly([(x0 + 40, yb - 640), (x1 - 40, yb - 640), ((x0 + x1) / 2, yb - 800)]), stroke(stone_sh, 6))
    cv.drawRect(skia.Rect.MakeLTRB(x0, yb - 640, x1, yb - 560), fill(shade(stone, 0.92)))
    PP._text(cv, "PUBLIC  LIBRARY", (x0 + x1) / 2, yb - 584, SERIF_B, 46, "#2e2a24", spacing=6)
    # tall warm windows between columns
    for k in range(7):
        cx = x0 + 150 + k * 210
        cv.drawPath(rrect(cx - 52, yb - 500, 104, 300, 50), fill("#ffcf7e"))
        cv.drawPath(rrect(cx - 52, yb - 500, 104, 300, 50), fill("#fff0c0", 0.5, blur=26))
        cv.drawLine(cx, yb - 500, cx, yb - 200, stroke("#7a5a3a", 5))
        cv.drawLine(cx - 52, yb - 330, cx + 52, yb - 330, stroke("#7a5a3a", 5))
        for j in range(3):     # bookshelves glimpsed inside
            cv.drawRect(skia.Rect.MakeLTRB(cx - 46, yb - 300 + 30 * j, cx + 46, yb - 290 + 30 * j), fill("#9a5a3a", 0.5))
    for k in range(8):         # columns
        cx = x0 + 45 + k * 210
        cv.drawRect(skia.Rect.MakeLTRB(cx - 26, yb - 560, cx + 26, yb - 90), fill(shade(stone, 1.12)))
        cv.drawRect(skia.Rect.MakeLTRB(cx - 26, yb - 560, cx - 14, yb - 90), fill(stone_sh, 0.5))
        cv.drawRect(skia.Rect.MakeLTRB(cx - 34, yb - 570, cx + 34, yb - 552), fill(stone_sh))
    for j in range(4):         # the steps
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 20 * j, yb - 90 + 22 * j, x1 + 20 * j, yb - 68 + 22 * j),
                    fill(shade(stone, 1.0 - 0.06 * j)))
    for cx in (x0 + 150, x1 - 150):   # globe lamps
        cv.drawLine(cx, yb - 90, cx, yb - 260, stroke("#2a2a2e", 8))
        cv.drawCircle(cx, yb - 280, 26, fill("#fff2c8"))
        cv.drawCircle(cx, yb - 280, 80, fill("#ffd990", 0.35, blur=30))


def _houses(cv, t, seed=0):
    """Willow Lane: little houses, porch lights, a tree"""
    roofs = ["#3a2f3a", "#2f3640", "#40332c"]
    walls = ["#5a6a8a", "#6a5a5a", "#4f6a66"]
    x = -500
    for i in range(6):
        w = 420 + 80 * hash01(seed, i, 1)
        yb = STREET_Y - 30
        cv.drawRect(skia.Rect.MakeLTRB(x, yb - 360, x + w, yb), fill(walls[i % 3]))
        cv.drawPath(poly([(x - 30, yb - 360), (x + w + 30, yb - 360), (x + w / 2, yb - 560)]), fill(roofs[i % 3]))
        for j in range(2):
            wx = x + 70 + j * (w - 220)
            lit_ = hash01(seed, i, j) < 0.6
            cv.drawRect(skia.Rect.MakeXYWH(wx, yb - 300, 90, 110), fill("#ffcf86" if lit_ else "#1a2238"))
            if lit_:
                cv.drawRect(skia.Rect.MakeXYWH(wx, yb - 300, 90, 110), fill("#fff0c0", 0.4, blur=20))
            cv.drawLine(wx + 45, yb - 300, wx + 45, yb - 190, stroke("#2a2a2e", 4))
        dx = x + w / 2 - 40
        cv.drawRect(skia.Rect.MakeXYWH(dx, yb - 160, 80, 160), fill("#2a1f1a"))
        cv.drawCircle(dx + 100, yb - 150, 10, fill("#ffe2a0"))
        cv.drawCircle(dx + 100, yb - 150, 50, fill("#ffd990", 0.3, blur=20))
        x += w + 60
    for k in range(int((W + 1400) / 60)):   # a picket fence
        fx = -600 + 60 * k
        cv.drawRect(skia.Rect.MakeLTRB(fx, STREET_Y - 80, fx + 26, STREET_Y - 6), fill("#c9c3b8", 0.55))
    for tx in (120, 860):                    # trees
        cv.drawLine(tx, STREET_Y - 6, tx, STREET_Y - 300, stroke("#2a2220", 22))
        for j in range(5):
            cv.drawCircle(tx - 90 + 45 * j, STREET_Y - 380 - 60 * math.sin(j * 1.3), 110, fill("#1e3328", 0.95))


def _city2(cv, t, seed=3):
    """the new city: brick flats, a corner café, a different glow"""
    x = -600
    for i in range(7):
        w = 360 + 120 * hash01(seed, i, 1)
        h = 640 + 420 * hash01(seed, i, 2)
        yb = STREET_Y - 6
        col = ["#6a3a32", "#5a4a5a", "#7a4a3a", "#4a4a5a"][i % 4]
        cv.drawRect(skia.Rect.MakeLTRB(x, yb - h, x + w, yb), fill(col))
        for r in range(int((h - 160) / 90)):
            for c in range(int(w / 90)):
                lit_ = hash01(seed, i, r, c) < 0.45
                cv.drawRect(skia.Rect.MakeXYWH(x + 24 + 90 * c, yb - h + 50 + 90 * r, 48, 60),
                            fill("#ffcf86" if lit_ else "#20263a", 0.95))
        x += w + 10
    # the café on the corner
    cv.drawRect(skia.Rect.MakeLTRB(420, STREET_Y - 260, 1000, STREET_Y - 6), fill("#ffd9a0"))
    cv.drawRect(skia.Rect.MakeLTRB(420, STREET_Y - 260, 1000, STREET_Y - 6), fill("#fff0c8", 0.4, blur=30))
    cv.drawRect(skia.Rect.MakeLTRB(400, STREET_Y - 300, 1020, STREET_Y - 250), fill("#2f5a4a"))
    PP._text(cv, "CORNER CAFE", 710, STREET_Y - 262, SANS_B, 34, "#f6efe0", spacing=4)
    PP._text(cv, "OPEN", 900, STREET_Y - 150, SANS_B, 40, "#ff5aa8")
    cv.drawRect(skia.Rect.MakeLTRB(860, STREET_Y - 196, 940, STREET_Y - 140), fill("#ff5aa8", 0.25, blur=16))


def _shops(cv, t, seed=5):
    """a street of shops with their lights and signs (the bus going by)"""
    x = -1200
    signs = [("PIZZA", "#ff6a3a"), ("LAUNDRY", "#4ae0e8"), ("24/7", "#ff5aa8"), ("BOOKS", "#ffd24a"),
             ("NOODLES", "#ff4a5a"), ("FLOWERS", "#8aff7a")]
    for i in range(9):
        w = 420 + 100 * hash01(seed, i, 1)
        h = 520 + 380 * hash01(seed, i, 2)
        yb = STREET_Y - 6
        cv.drawRect(skia.Rect.MakeLTRB(x, yb - h, x + w, yb), fill(["#2a2f40", "#33303a", "#2a3a3a"][i % 3]))
        cv.drawRect(skia.Rect.MakeLTRB(x + 30, yb - 220, x + w - 30, yb - 10), fill("#ffd9a0", 0.85))
        name, col = signs[i % len(signs)]
        PP._text(cv, name, x + w / 2, yb - 250, SANS_B, 40, col)
        cv.drawRect(skia.Rect.MakeLTRB(x + 40, yb - 300, x + w - 40, yb - 230), fill(col, 0.2, blur=20))
        for r in range(int((h - 300) / 90)):
            for c in range(int(w / 100)):
                if hash01(seed, i, r, c) < 0.4:
                    cv.drawRect(skia.Rect.MakeXYWH(x + 30 + 100 * c, yb - h + 40 + 90 * r, 50, 56), fill("#ffcf86", 0.8))
        x += w + 20


def bus_side(cv, x, y, s, st, t):
    """the night bus from the side (doors toward us), driving to the right.
    (x, y): the front bumper at road level.  st: door (0..1), speed (px/s, for
    the wheels), inside [dicts: who, dx (px back from the front), plus bust
    keys], lights, route"""
    L, Hh = 1120 * s, 330 * s
    x0, y0 = x - L, y - 40 * s - Hh
    body_col, body_sh, band = "#1f3f7c", "#142a56", "#f2c22a"
    # the body
    body = skia.Path()
    body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x, y - 30 * s), 30 * s, 30 * s))
    cv.drawPath(body, fill(body_col, shader=lin((0, y0), (0, y - 30 * s), [shade(body_col, 1.2), body_col, body_sh])))
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 4 * s, y - 120 * s, x - 4 * s, y - 106 * s), fill(band))
    # windows, lit from inside, with the people we can see
    win_t, win_b = y0 + 36 * s, y0 + 168 * s
    panes = []
    px = x - 290 * s
    while px - 150 * s > x0 + 40 * s:
        panes.append((px - 150 * s, px))
        px -= 166 * s
    inner = skia.Path()
    for a, b in panes:
        inner.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(a, win_t, b, win_b), 8 * s, 8 * s))
    door = clamp(st.get("door", 0.0))
    dx0, dx1 = x - 250 * s, x - 120 * s
    inner.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(dx0, y0 + 30 * s, dx1, y - 34 * s), 6 * s, 6 * s))
    inner.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 104 * s, y0 + 30 * s, x - 14 * s, y - 150 * s),
                                         14 * s, 14 * s))
    cv.save()
    cv.clipPath(inner, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x, y), fill("#ffe9b8", shader=lin((0, win_t), (0, y - 34 * s),
                                                                          ["#fff2d0", "#ffd99a", "#c9a46a"])))
    for k in range(9):       # seat backs and the poles inside
        sx = x - 330 * s - k * 92 * s
        cv.drawPath(rrect(sx, win_b - 50 * s, 60 * s, 70 * s, 12 * s), fill("#2a4282"))
        if k % 3 == 1:
            cv.drawRect(skia.Rect.MakeLTRB(sx - 40 * s, y0, sx - 34 * s, y), fill("#f2c22a"))
    for p in st.get("inside", []):
        bx = x - p["dx"] * s
        q = dict(p, t=t)
        if q.get("full"):
            figure(cv, bx, p.get("y", win_t + 70 * s), s * p.get("s", 0.16), q)
        else:
            bust(cv, bx, p.get("y", win_t + 70 * s), s * p.get("s", 0.16), q)
    # the driver in the cab
    bust(cv, x - 70 * s, y0 + 92 * s, s * 0.15, dict(who="driver", t=t, turn=st.get("drv_turn", 0.6),
                                                     smile=st.get("drv_smile", 0.3)))
    cv.restore()
    cv.drawPath(inner, fill("#ffffff", 0.06))
    for a, b in panes:
        cv.drawLine(a + 20 * s, win_t + 10 * s, a + 70 * s, win_t + 10 * s, stroke("#ffffff", 3 * s, a=0.3))
    # the door: two glass leaves folding open
    for j, (a, b) in enumerate(((dx0, (dx0 + dx1) / 2), ((dx0 + dx1) / 2, dx1))):
        w0 = b - a
        w1 = w0 * (1 - 0.8 * door)
        aa = a if j == 0 else b - w1
        cv.drawRect(skia.Rect.MakeLTRB(aa, y0 + 30 * s, aa + w1, y - 34 * s), fill("#d8e6f0", 0.25 * (1 - door) + 0.1))
        cv.drawRect(skia.Rect.MakeLTRB(aa, y0 + 30 * s, aa + w1, y - 34 * s), stroke("#20242c", 5 * s))
    if door > 0.05:          # light spilling out of the open door onto the wet ground
        cv.drawPath(poly([(dx0, y - 34 * s), (dx1, y - 34 * s), (dx1 + 120 * s, y + 160 * s),
                          (dx0 - 120 * s, y + 160 * s)]), fill("#ffd99a", 0.22 * door, blur=20 * s))
        cv.drawRect(skia.Rect.MakeLTRB(dx0, y - 50 * s, dx1, y - 34 * s), fill("#f2c22a", door))
    # the destination sign over the door
    cv.drawPath(rrect(x - 300 * s, y0 + 6 * s, 270 * s, 26 * s, 4 * s), fill("#0a0b0e"))
    f = skia.Font(skia.Typeface.MakeFromFile(MONO_B), 18 * s)
    txt = st.get("route", "N7  WILLOW LANE")
    tw = f.measureText(txt)
    cv.drawString(txt, x - 165 * s - tw / 2, y0 + 25 * s, f, fill("#ffb02a"))
    cv.drawString(txt, x - 165 * s - tw / 2, y0 + 25 * s, f, fill("#ffb02a", 0.5, blur=3 * s))
    # wheel arches, the skirt
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 10 * s, y - 52 * s, x - 10 * s, y - 34 * s), fill(body_sh))
    for wx in (x - 330 * s, x - 900 * s):
        cv.drawCircle(wx, y - 52 * s, 76 * s, fill("#0c111e"))
    # wheels
    spin = (st.get("travel", 0.0) / (52 * s)) if s > 0 else 0.0
    for wx in (x - 330 * s, x - 900 * s):
        cv.drawCircle(wx, y - 52 * s, 62 * s, fill("#0b0c10"))
        cv.drawCircle(wx, y - 52 * s, 52 * s, fill("#1a1c22"))
        cv.drawCircle(wx, y - 52 * s, 28 * s, fill("#8a9098"))
        for k in range(5):
            a = spin + k * math.tau / 5
            cv.drawLine(wx, y - 52 * s, wx + math.cos(a) * 24 * s, y - 52 * s + math.sin(a) * 24 * s,
                        stroke("#3a3e46", 4 * s))
    # head and tail lights
    cv.drawPath(rrect(x - 16 * s, y - 110 * s, 14 * s, 34 * s, 5 * s), fill("#fff8e0"))
    cv.drawCircle(x, y - 94 * s, 70 * s, fill("#fff2c8", 0.4, blur=24 * s))
    if st.get("beam", 1.0) > 0:
        cv.drawPath(poly([(x, y - 104 * s), (x + 900 * s, y - 40 * s), (x + 900 * s, y + 60 * s), (x, y - 82 * s)]),
                    fill("#fff2c8", 0.12 * st.get("beam", 1.0), blur=30 * s))
    cv.drawPath(rrect(x0 + 2 * s, y - 120 * s, 12 * s, 40 * s, 4 * s), fill("#ff3a2a"))
    cv.drawCircle(x0, y - 100 * s, 60 * s, fill("#ff3a2a", 0.35, blur=24 * s))


def streetlight(cv, x, y, h, on=1.0, t=0.0, cone=1.0, d=-1):
    """a tall streetlight, (x, y) the foot; the head hangs over to the left
    (d=-1) or the right (d=1)"""
    cv.drawLine(x, y, x, y - h, stroke("#1c1f26", 16))
    arm = skia.Path()
    arm.moveTo(x, y - h)
    arm.quadTo(x, y - h - 60, x + d * 110, y - h - 50)
    cv.drawPath(arm, stroke("#1c1f26", 10))
    hx, hy = x + d * 120, y - h - 44
    cv.drawPath(rrect(hx - 50, hy - 12, 100, 26, 10), fill("#1c1f26"))
    if on > 0:
        cv.drawPath(ellipse(hx, hy + 14, 42, 8), fill("#fff2c8", on))
        cv.drawCircle(hx, hy + 14, 120, fill("#ffd98a", 0.3 * on, blur=50))
        if cone > 0:
            cv.drawPath(poly([(hx - 40, hy + 14), (hx + 40, hy + 14), (hx + 300, y + 30), (hx - 300, y + 30)]),
                        fill("#ffd98a", 0.16 * on * cone, blur=30))
            cv.drawPath(ellipse(hx, y + 20, 300, 50), fill("#ffe2a0", 0.26 * on * cone, blur=30))
            for i in range(70):    # rain lit up in the cone
                u = hash01(i, 81)
                yy = (y - h + 40 + ((hash01(i, 82) * h + t * 900) % h))
                spread = (yy - hy) / max(1, (y - hy)) * 280
                xx = hx + (u - 0.5) * 2 * spread
                cv.drawLine(xx, yy, xx - 6, yy + 34, stroke("#fff4d8", 2.2, a=0.55 * on * cone))
    return (hx, hy)


def bus_stop_sign(cv, x, y, h=430, label="N7"):
    cv.drawLine(x, y, x, y - h, stroke("#2a2d33", 10))
    cv.drawCircle(x, y - h, 46, fill("#d8382e"))
    cv.drawCircle(x, y - h, 38, fill("#f4efe6"))
    PP._text(cv, "BUS", x, y - h - 2, SANS_B, 22, "#d8382e")
    PP._text(cv, "STOP", x, y - h + 20, SANS_B, 16, "#1a1a1a")
    cv.drawPath(rrect(x - 40, y - h + 70, 80, 110, 6), fill("#f4efe6"))
    PP._text(cv, label, x, y - h + 120, SANS_B, 34, "#1f3f7c")
    PP._text(cv, "11:40", x, y - h + 160, MONO_B, 18, "#d8382e")


def shelter(cv, x, y):
    """a bus shelter (x = its left end)"""
    cv.drawRect(skia.Rect.MakeLTRB(x, y - 380, x + 420, y - 360), fill("#2a2d33"))
    for k in range(3):
        cv.drawLine(x + 10 + 200 * k, y, x + 10 + 200 * k, y - 360, stroke("#2a2d33", 8))
    cv.drawRect(skia.Rect.MakeLTRB(x + 10, y - 360, x + 410, y - 40), fill("#cfe0ee", 0.12))
    cv.drawRect(skia.Rect.MakeLTRB(x + 300, y - 330, x + 400, y - 120), fill("#fff2d8"))
    cv.drawRect(skia.Rect.MakeLTRB(x + 300, y - 330, x + 400, y - 120), fill("#fff2d8", 0.5, blur=20))
    PP._text(cv, "READ", x + 350, y - 270, SANS_B, 22, "#b8423a")
    PP._text(cv, "MORE", x + 350, y - 244, SANS_B, 22, "#b8423a")
    cv.drawRect(skia.Rect.MakeLTRB(x + 40, y - 120, x + 260, y - 100), fill("#3a3e46"))


def _rain(cv, t, amount, seed=0):
    for i in range(int(260 * amount)):
        x = (W + 400) * hash01(seed, i, 1) - 200
        y = (hash01(seed, i, 2) * (H + 300) + t * (1600 + 600 * hash01(seed, i, 3))) % (H + 300) - 150
        L = 30 + 40 * hash01(seed, i, 4)
        x2 = x - 0.18 * L
        cv.drawLine(x, y, x2, y + L, stroke("#c9d6ea", 1.6 + 1.2 * hash01(seed, i, 5), a=0.28))


def _splashes(cv, t, y0, y1, amount, seed=0):
    for i in range(int(50 * amount)):
        ph = (t * 1.7 + hash01(seed, i, 1)) % 1.0
        x = (W + 400) * hash01(seed, i, 2) - 200
        y = lerp(y0, y1, hash01(seed, i, 3))
        r = 6 + 22 * ph
        cv.drawPath(ellipse(x, y, r, r * 0.3), stroke("#dfe8f6", 1.6, a=0.45 * (1 - ph)))


def render_street(R, st, t):
    """outside at night, in the rain.  st: place ('library'|'willow'|'city2'|
    'road'), bus (None or dict: x (front bumper), door, inside, speed, travel,
    route), people [figure dicts with x, feet (y), s], light (streetlight x or
    None), stop ('sign'|'shelter'|None), rain, cam, front [fn(cv, t)] drawn
    last (in the near layer)"""
    t = st.get("tw", t)
    from toon import blur_rgba, lit, over_premul
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    place = st.get("place", "library")
    rain = st.get("rain", 1.0)
    # 1. behind the road: sky, skyline, the buildings across the road
    s1 = new_surface()
    c1 = s1.getCanvas()
    c1.clear(rgb("#000"))
    sky = {"city2": ("#0a0a1e", "#2a1d44", "#7a3a5a")}.get(place, ("#060b1e", "#1c2248", "#4a3460"))
    with cam.layer(c1, 0.2):
        _sky(c1, *sky)
    with cam.layer(c1, 0.4):
        _skyline(c1, {"library": 1, "willow": 2, "city2": 7, "road": 4}.get(place, 1), y0=STREET_Y - 120,
                 dens=0.3 if place != "willow" else 0.15)
    amb = (0.78, 0.82, 0.95)
    with cam.layer(c1, 0.8), lit(c1, amb):
        if place == "library":
            _library(c1, t)
        elif place == "willow":
            _houses(c1, t)
        elif place == "city2":
            _city2(c1, t)
        else:
            _shops(c1, t)
        c1.drawRect(skia.Rect.MakeLTRB(-2000, STREET_Y - 6, W + 2000, STREET_Y + 40), fill("#4a4e58"))
        c1.drawRect(skia.Rect.MakeLTRB(-2000, STREET_Y + 34, W + 2000, STREET_Y + 46), fill("#6a6e78"))
    bg = to_bgr_float(s1)
    bg = dof_simple(bg, st.get("bg_blur", 2.0))
    # 2. the road (wet: it mirrors what's beyond it)
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.0):
        c2.drawRect(skia.Rect.MakeLTRB(-2000, STREET_Y + 46, W + 2000, ROAD_Y), fill("#151820"))
        for k in range(-20, 30):
            xx = k * 240 - (st.get("road_scroll", 0.0) % 240)
            c2.drawRect(skia.Rect.MakeLTRB(xx, 1386, xx + 130, 1396), fill("#d8d0b8", 0.55))
    road = to_bgra_float(s2)
    y_line = cam.to_screen(1.0, 0, STREET_Y + 46)[1]
    refl = _flip_about(bg, y_line)
    refl = cv2.GaussianBlur(refl, (0, 0), sigmaX=4, sigmaY=16)
    road[..., :3] = road[..., :3] + refl * 0.45 * road[..., 3:4]
    img = over_premul(bg, road)
    # 3. the bus, with its own reflection on the wet road and pavement
    bus = st.get("bus")
    if bus is not None:
        s3 = new_surface()
        c3 = s3.getCanvas()
        c3.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(c3, 1.0), lit(c3, (0.92, 0.92, 1.0)):
            bus_side(c3, bus["x"], BUS_Y, bus.get("s", 1.0), bus, t)
        bl = to_bgra_float(s3)
        yb = cam.to_screen(1.0, 0, BUS_Y)[1]
        rb = _flip_about(bl, yb)
        rb = cv2.GaussianBlur(rb, (0, 0), sigmaX=5, sigmaY=14)
        mask = (np.arange(H, dtype=np.float32)[:, None, None] > yb).astype(np.float32)
        img = img + rb[..., :3] * 0.35 * mask
        img = over_premul(img, bl)
    # 4. the near pavement, the stop, the streetlight, the people, the rain
    s4 = new_surface()
    c4 = s4.getCanvas()
    c4.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c4, 1.0):
        c4.drawRect(skia.Rect.MakeLTRB(-2000, ROAD_Y, W + 2000, ROAD_Y + 22), fill("#8a8e98"))
        c4.drawRect(skia.Rect.MakeLTRB(-2000, ROAD_Y + 22, W + 2000, 3000), fill("#3a3e48", 0.88))
        for k in range(-10, 20):
            c4.drawLine(k * 210, ROAD_Y + 22, k * 210 - 160, 3000, stroke("#2a2d36", 3, a=0.6))
        _splashes(c4, t, ROAD_Y + 40, 1900, rain)
    with cam.layer(c4, 1.0), lit(c4, (0.86, 0.88, 1.0), "#ffd98a", 0.35 if st.get("light") else 0.0,
                                 cam.to_screen(1.0, st.get("light", 540) - 120, 900), 700):
        stop = st.get("stop")
        if stop == "shelter":
            shelter(c4, st.get("stop_x", 40), WALK_Y)
        elif stop == "sign":
            bus_stop_sign(c4, st.get("stop_x", 860), WALK_Y)
        for p in st.get("people", []):
            figure(c4, p["x"], p["feet"] - 1030 * p.get("s", PERSON_S), p.get("s", PERSON_S), dict(p, t=t))
    with cam.layer(c4, 1.0):
        if st.get("light") is not None:
            streetlight(c4, st["light"], WALK_Y + 20, st.get("light_h", 820), on=1.0, t=t, cone=st.get("cone", 1.0),
                        d=st.get("light_dir", -1))
        for fn in st.get("front", []):
            fn(c4, t)
    near = to_bgra_float(s4)
    yw = cam.to_screen(1.0, 0, WALK_Y)[1]
    rn = _flip_about(near, yw)
    rn = cv2.GaussianBlur(rn, (0, 0), sigmaX=3, sigmaY=10)
    maskw = (np.arange(H, dtype=np.float32)[:, None, None] > yw).astype(np.float32)
    img = over_premul(img, near)
    img = img + rn[..., :3] * 0.25 * maskw
    s5 = new_surface()
    c5 = s5.getCanvas()
    c5.clear(skia.Color4f(0, 0, 0, 0))
    _rain(c5, t, rain)
    img = over_premul(img, to_bgra_float(s5))
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


def dof_simple(img, sigma):
    if sigma < 0.6:
        return img
    return cv2.GaussianBlur(img, (0, 0), sigma)


def _flip_about(img, y_line):
    """mirror an image about the horizontal line y = y_line (screen px)"""
    yy = np.arange(H, dtype=np.float32)
    src = np.clip(2 * y_line - yy, 0, H - 1).astype(np.int32)
    out = img[src]
    out = out * (yy > y_line)[:, None, None]
    return out


# ================================================================= his room (and hers)
def paper_ball(cv, x, y, r, seed=0, col="#f2efe6"):
    pts = []
    n = 9
    for i in range(n):
        a = math.tau * i / n + hash01(seed, i) * 0.4
        rr = r * (0.75 + 0.35 * hash01(seed, i, 2))
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    cv.drawPath(poly(pts), fill(col, shader=lin((x - r, y - r), (x + r, y + r), [col, shade(col, 0.78)])))
    for i in range(5):
        a = math.tau * hash01(seed, i, 3)
        b = a + 1.6 + hash01(seed, i, 4)
        rr = r * 0.6
        cv.drawLine(x + rr * math.cos(a) * 0.3, y + rr * math.sin(a) * 0.3, x + rr * math.cos(b), y + rr * math.sin(b),
                    stroke(shade(col, 0.7), max(1.0, r * 0.06), a=0.6))
    cv.drawLine(x - r * 0.3, y - r * 0.1, x + r * 0.2, y + r * 0.25, stroke("#22314f", max(1.0, r * 0.05), a=0.3))


def box(cv, x, y, w, h, label=None, seed=0):
    """a cardboard moving box, (x, y) its bottom-left corner"""
    col = ["#c49a64", "#b98e58", "#caa26c"][seed % 3]
    cv.drawRect(skia.Rect.MakeLTRB(x, y - h, x + w, y), fill(col, shader=lin((x, 0), (x + w, 0),
                                                                          [shade(col, 1.06), col, shade(col, 0.86)])))
    cv.drawRect(skia.Rect.MakeLTRB(x, y - h, x + w, y), stroke(shade(col, 0.7), 2))
    cv.drawRect(skia.Rect.MakeLTRB(x + w / 2 - 14, y - h, x + w / 2 + 14, y - h + 0.45 * h), fill("#d9c9a0", 0.6))
    cv.drawLine(x, y - h + 10, x + w, y - h + 10, stroke(shade(col, 0.75), 2, a=0.6))
    if label:
        CF.handwriting(cv, [label], x + w / 2, y - h * 0.38, HIS_FONT, min(44, w * 0.18), "#1a1a1a", align="center",
                       seed=seed)


def desk_lamp(cv, x, y, on=1.0, col="#2f5a4a"):
    cv.drawPath(ellipse(x, y, 60, 14), fill(col))
    arm = skia.Path()
    arm.moveTo(x, y)
    arm.lineTo(x - 40, y - 220)
    arm.lineTo(x - 180, y - 300)
    cv.drawPath(arm, stroke(col, 12))
    with Xf(cv, x - 190, y - 300, rot=-30):
        cv.drawPath(poly([(-50, 40), (50, 40), (24, -30), (-24, -30)]), fill(col))
        if on > 0:
            cv.drawPath(ellipse(0, 40, 48, 12), fill("#fff4d0", on))
    if on > 0:
        cv.drawCircle(x - 220, y - 40, 420, fill("#ffd990", 0.16 * on, blur=120))


def fairy_lights(cv, x0, x1, y, sag, t, n=16):
    p = skia.Path()
    p.moveTo(x0, y)
    p.quadTo((x0 + x1) / 2, y + 2 * sag, x1, y)
    cv.drawPath(p, stroke("#2a2420", 2.5))
    for i in range(n):
        u = (i + 0.5) / n
        xx = lerp(x0, x1, u)
        yy = y + 4 * sag * u * (1 - u) + 10
        tw = 0.75 + 0.25 * math.sin(t * 2.2 + i * 1.3)
        cv.drawCircle(xx, yy, 7, fill("#ffe2a0", tw))
        cv.drawCircle(xx, yy, 26, fill("#ffcf70", 0.3 * tw, blur=10))


def _room_window(cv, rect, t, seed=0):
    x0, y0, x1, y1 = rect
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#000", shader=lin((0, y0), (0, y1), ["#0a1028", "#262a52"])))
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    for i in range(60):
        x = lerp(x0, x1, hash01(seed, i, 1))
        y = lerp(y0 + 0.3 * (y1 - y0), y1, hash01(seed, i, 2))
        col = ["#ffcf86", "#ffe9b0", "#9ac8ff", "#ff7a9a"][i % 4]
        cv.drawCircle(x, y, 6 + 10 * hash01(seed, i, 3), fill(col, 0.5, blur=6))
    for i in range(40):
        x = lerp(x0, x1, hash01(seed, i, 11))
        y = (lerp(y0, y1, hash01(seed, i, 12)) + t * 40 * hash01(seed, i, 13)) % (y1 - y0) + y0
        cv.drawCircle(x, y, 3 + 4 * hash01(seed, i, 14), fill("#dfe8f6", 0.35))
    cv.restore()
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), stroke("#e8e2d6", 18))
    cv.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke("#e8e2d6", 12))


def render_room(R, st, t):
    """his flat the night before he moves (room='his'), or hers ('hers').
    st: person (bust dict or None), balls (how many crumpled tries), lamp
    (0..1), sheet (the note on the desk: dict(lines, progress) or None), cam,
    empty (the boxes all gone)"""
    t = st.get("tw", t)
    from toon import lit, over_premul
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    room = st.get("room", "his")
    lamp = st.get("lamp", 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    wall = "#3d4a66" if room == "his" else "#6a4658"
    amb = (0.62, 0.66, 0.82) if lamp > 0.3 else (0.45, 0.5, 0.7)
    with cam.layer(cv, 0.9), lit(cv, amb, "#ffd990", 0.55 * lamp, cam.to_screen(0.9, 820, 900), 900):
        cv.drawRect(skia.Rect.MakeLTRB(-1200, -1200, W + 1200, 1500), fill(wall))
        for k in range(30):
            cv.drawLine(-1200 + 80 * k, -1200, -1200 + 80 * k, 1500, stroke(shade(wall, 0.92), 3, a=0.5))
        _room_window(cv, (250, 240, 830, 860), t, seed=1 if room == "his" else 2)
        cv.drawRect(skia.Rect.MakeLTRB(-1200, 1500, W + 1200, 2600), fill("#4a3a30" if room == "his" else "#5a4434"))
        if room == "his":
            if not st.get("empty"):
                for i, (bx, by, bw, bh, lb) in enumerate([(-120, 1500, 300, 240, "BOOKS"), (-90, 1260, 260, 200, "KITCHEN"),
                                                          (-60, 1060, 230, 180, "SAM - MISC"),
                                                          (860, 1500, 320, 260, "RECORDS"), (890, 1240, 280, 200, "FRAGILE!")]):
                    box(cv, bx, by, bw, bh, lb, seed=i)
            else:
                box(cv, 880, 1500, 280, 230, "LAST BOX", seed=4)
            # a corkboard with one thing left on it: a bus ticket
            cv.drawRect(skia.Rect.MakeLTRB(860, 300, 1060, 520), fill("#a87a4a"))
            cv.drawRect(skia.Rect.MakeLTRB(860, 300, 1060, 520), stroke("#6a4a2a", 8))
            with Xf(cv, 960, 410, rot=-8):
                cv.drawRect(skia.Rect.MakeLTRB(-60, -30, 60, 30), fill("#f4efe6"))
                PP._text(cv, "N7", 0, -2, SANS_B, 22, "#1f3f7c")
                PP._text(cv, "23:40", 0, 22, MONO_B, 16, "#d8382e")
                cv.drawCircle(0, -24, 5, fill("#d8382e"))
        else:
            fairy_lights(cv, 120, 960, 180, 40, t)
            # a bookshelf crammed with books, a plant
            cv.drawRect(skia.Rect.MakeLTRB(-260, 300, 200, 1500), fill("#6a4a32"))
            for r in range(5):
                y = 340 + 230 * r
                x = -240
                i = 0
                while x < 180:
                    bw = 22 + 18 * hash01(r, i, 1)
                    bh = 150 + 50 * hash01(r, i, 2)
                    col = ["#b8423a", "#2f6f8f", "#4f7a3a", "#6a3f8a", "#c9832a", "#e8d8b8"][int(hash01(r, i, 3) * 6)]
                    cv.drawRect(skia.Rect.MakeLTRB(x, y + 200 - bh, x + bw, y + 200), fill(col))
                    x += bw + 3
                    i += 1
                cv.drawRect(skia.Rect.MakeLTRB(-260, y + 200, 200, y + 220), fill("#4a3222"))
            cv.drawPath(rrect(880, 1300, 120, 200, 16), fill("#c96a4a"))
            for j in range(7):
                with Xf(cv, 940, 1300, rot=-60 + 20 * j):
                    cv.drawPath(ellipse(0, -110, 26, 110), fill("#3f7a4a"))
    bg = to_bgr_float(s1)
    bg = cv2.GaussianBlur(bg, (0, 0), st.get("bg_blur", 3.0))
    # the desk, the person, the papers (sharp)
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.0), lit(c2, amb, "#ffd990", 0.6 * lamp, cam.to_screen(1.0, 840, 1000), 800):
        p = st.get("person")
        if p:
            bust(c2, p.get("x", 540), p.get("y", 930), p.get("s", 1.0), dict(p, t=t))
        dcol = "#6a4a32" if room == "his" else "#e8dcc8"
        c2.drawRect(skia.Rect.MakeLTRB(-200, 1330, W + 200, 1400), fill(shade(dcol, 1.12)))
        c2.drawRect(skia.Rect.MakeLTRB(-200, 1400, W + 200, 2200), fill(shade(dcol, 0.8)))
        desk_lamp(c2, 900, 1350, on=lamp, col="#2f5a4a" if room == "his" else "#d86a8a")
        sh = st.get("sheet")
        if sh is not None:
            with Xf(c2, 520, 1365, rot=-2):
                c2.drawPath(poly([(-150, -20), (150, -20), (170, 30), (-170, 30)]), fill("#f6f3ea"))
                for i in range(4):
                    c2.drawLine(-120 + 8 * i, -10 + 10 * i, 100 - 20 * (i % 2), -10 + 10 * i, stroke("#22314f", 2, a=0.5))
        n = st.get("balls", 0)
        spots = [(180, 1360, 34), (260, 1372, 30), (760, 1366, 32), (100, 1600, 40), (300, 1700, 44), (720, 1660, 42),
                 (880, 1760, 46), (40, 1800, 50), (520, 1820, 48), (980, 1620, 40), (640, 1360, 28), (420, 1650, 44)]
        for i in range(min(n, len(spots))):
            x, y, r = spots[i]
            dropk = clamp((st.get("ball_t", {}).get(i, -1) if st.get("ball_t") else 1.0))
            paper_ball(c2, x, y - (1 - ease_out(dropk)) * 600, r, seed=i + (0 if room == "his" else 50),
                       col="#f2efe6" if room == "his" else "#f7ead2")
    img = over_premul(bg, to_bgra_float(s2))
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= inserts
HIS_LINES = ["Hi. I'm the guy", "two rows back.", "I've wanted to say", "hello for seven months.",
             "I'm moving tomorrow.", "Coffee before I go?"]
HER_LINES = ["Hi. I'm the girl", "in the third row.", "I've wanted to say", "hello for seven months.",
             "I heard you're moving.", "Coffee before you go?"]


def note_page(cv, x, y, sc, who="his", progress=1e9, rot=-2.0, hl=None, unfold=1.0, sign=True, alpha=1.0):
    """a whole note, unfolded: his on torn notebook paper, hers on cream card
    with a star.  hl: {line index: 0..1} yellow highlighter swipes"""
    lines = HIS_LINES if who == "his" else HER_LINES
    font = HIS_FONT if who == "his" else HER_FONT
    ink = "#1d2c52" if who == "his" else "#7a2f45"
    paper = "#f7f5ee" if who == "his" else "#f6e9cf"
    w, h = 700, 940
    ex = lerp(0.5, 1.0, ease_out(clamp(unfold)))
    ey = lerp(0.5, 1.0, ease_out(clamp(unfold * 1.4 - 0.4)))
    with Xf(cv, x, y, rot=rot, s=sc):
        cv.save()
        cv.scale(ex, ey)
        cv.drawRect(skia.Rect.MakeLTRB(-w / 2 + 16, -h / 2 + 22, w / 2 + 16, h / 2 + 22), fill("#000", 0.35 * alpha, blur=18))
        if who == "his":
            edge = [(-w / 2 + 6 * (hash01(i, 5) - 0.5) * 2, -h / 2 + h * i / 40) for i in range(41)]
            pts = [(w / 2, -h / 2), (w / 2, h / 2)] + edge[::-1]
            cv.drawPath(poly(pts), fill(paper, alpha))
            for k in range(17):
                yy = -h / 2 + 130 + k * 48
                cv.drawLine(-w / 2, yy, w / 2, yy, stroke("#9ab3d8", 2, a=0.7 * alpha))
            cv.drawLine(-w / 2 + 80, -h / 2, -w / 2 + 80, h / 2, stroke("#e29a9a", 2.4, a=0.8 * alpha))
            for k in range(10):
                cv.drawCircle(-w / 2 + 30, -h / 2 + 60 + k * 90, 9, fill("#d8d4ca", alpha))
        else:
            cv.drawPath(rrect(-w / 2, -h / 2, w, h, 10), fill(paper, alpha))
            cv.drawPath(star_path(w / 2 - 80, -h / 2 + 80, 34, rot=8), stroke(ink, 4, a=0.8 * alpha))
            cv.drawPath(star_path(w / 2 - 140, -h / 2 + 140, 16, rot=-10), stroke(ink, 3, a=0.7 * alpha))
        # the folds
        cv.drawLine(0, -h / 2, 0, h / 2, stroke("#000", 3, a=0.12 * alpha))
        cv.drawLine(-w / 2, 0, w / 2, 0, stroke("#000", 3, a=0.12 * alpha))
        cv.drawLine(3, -h / 2, 3, h / 2, stroke("#ffffff", 2, a=0.5 * alpha))
        cv.restore()
        if unfold > 0.85:
            a = clamp((unfold - 0.85) / 0.15) * alpha
            y0 = -h / 2 + 170
            lh = 96
            if hl:
                f = CF.font(font, 64)
                for i, kk in hl.items():
                    if kk <= 0:
                        continue
                    tw = f.measureText(lines[i])
                    cv.drawRect(skia.Rect.MakeLTRB(-tw / 2 - 12, y0 + i * lh - 52, -tw / 2 - 12 + (tw + 24) * clamp(kk),
                                                   y0 + i * lh + 14), fill("#ffe23a", 0.55 * a))
            CF.handwriting(cv, lines, 0, y0, font, 64, ink, progress=progress, line_h=lh, seed=3 if who == "his" else 7,
                           align="center", alpha=a)
            nch = sum(len(s) for s in lines)
            if sign and progress >= nch:
                sg = "- Sam (row 5)" if who == "his" else "- Ellie (row 3)"
                CF.handwriting(cv, [sg], 90, y0 + len(lines) * lh + 60, font, 60, ink, seed=9, align="center", alpha=a)
                if who == "hers":
                    cv.drawPath(star_path(270, y0 + len(lines) * lh + 40, 22, rot=5), fill(ink, 0.8 * a))


def note_page_item(**kw):
    def fn(cv, t):
        note_page(cv, **kw)
    return fn


def note_writing_item(x, y, sc, progress, t, rot=-2.0):
    """his note being written: the page and the pen moving along the text"""
    def fn(cv, t_):
        note_page(cv, x, y, sc, "his", progress=progress, rot=rot, sign=progress > 200)
        # the pen tip follows the last revealed character (approximately)
        lines = HIS_LINES
        left = progress
        li = 0
        while li < len(lines) - 1 and left > len(lines[li]):
            left -= len(lines[li])
            li += 1
        f = CF.font(HIS_FONT, 64)
        tw = f.measureText(lines[li])
        frac = clamp(left / max(1, len(lines[li])))
        px = -tw / 2 + tw * frac
        py = -470 + 170 + li * 96
        P = SAM

        def capsule(x0, y0, x1, y1, w):
            cv.drawLine(x0, y0, x1, y1, stroke(P["skin_dk"], w + 6))
            cv.drawLine(x0, y0, x1, y1, stroke(P["skin"], w))

        with Xf(cv, x, y, rot=rot, s=sc):
            # pen-tip space: the pen leans up and to the right from the tip;
            # the right hand pinches it, its back and the sleeve trail off to
            # the lower right
            with Xf(cv, px + 6, py - 6 + 3 * math.sin(t_ * 20)):
                cv.drawPath(ellipse(150, 30, 120, 80), fill("#000", 0.16, blur=22))
                with Xf(cv, 175, 35, rot=26):
                    cv.drawPath(rrect(30, -74, 520, 148, 62), fill(P["hood"]))
                    cv.drawPath(rrect(30, -74, 56, 148, 26), fill(P["hood_sh"]))
                # the curled fingers under the hand, then its back
                for (fx, fy) in ((52, -2), (78, 18), (108, 34)):
                    cv.drawPath(ellipse(fx, fy, 24, 18), fill(P["skin_dk"]))
                    cv.drawPath(ellipse(fx, fy - 1, 21, 15), fill(P["skin_sh"]))
                with Xf(cv, 118, -42, rot=32):
                    cv.drawPath(ellipse(0, 0, 80, 54), fill(P["skin_dk"]))
                    cv.drawPath(ellipse(0, 0, 77, 51), fill(P["skin"]))
                    cv.drawPath(ellipse(14, 18, 58, 26), fill(P["skin_sh"], 0.35, blur=8))
                # the thumb, on the far side of the pen
                capsule(96, -112, 16, -66, 30)
                # the pen
                with Xf(cv, 0, 0, rot=28):
                    cv.drawPath(rrect(-9, -300, 18, 300, 7), fill("#1a2a4a"))
                    cv.drawPath(rrect(-9, -300, 6, 300, 3), fill("#4a5a7a", 0.8))
                    cv.drawPath(poly([(-9, 0), (9, 0), (0, 26)]), fill("#c9c3b6"))
                    cv.drawPath(rrect(-10, -230, 20, 40, 5), fill("#2a3a5a"))
                # the index finger on top of it
                capsule(98, -88, 26, -44, 32)
                cv.drawPath(ellipse(30, -47, 9, 7), fill("#f6dccc", 0.9))
                for (kx, ky) in ((96, -86), (112, -60), (126, -36)):
                    cv.drawCircle(kx, ky, 6, fill(P["skin_sh"], 0.6, blur=2))
    return fn


def hands_note_item(x=540, y=1080, shake=0.6, label="third row, window seat"):
    """his hands holding the folded note, shaking a little"""
    def fn(cv, t):
        jx = shake * 5 * math.sin(t * 37)
        jy = shake * 4 * math.sin(t * 29 + 1)
        P = SAM
        w, h = 560, 380
        PP.note_hands(cv, x + jx, y + jy, w, h, P, 0.0, rot=-3, sleeve=P["hood"], sleeve_sh=P["hood_sh"], layer="back",
                      s=1.0)
        with Xf(cv, x + jx, y + jy, rot=-3):
            cv.drawRect(skia.Rect.MakeLTRB(-w / 2 + 14, -h / 2 + 20, w / 2 + 14, h / 2 + 20), fill("#000", 0.3, blur=16))
            cv.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), fill("#f7f5ee"))
            for k in range(7):
                cv.drawLine(-w / 2, -h / 2 + 50 + 48 * k, w / 2, -h / 2 + 50 + 48 * k, stroke("#9ab3d8", 2, a=0.5))
            cv.drawLine(-w / 2, 0, w / 2, 0, stroke("#000", 3, a=0.15))
            cv.drawPath(poly([(w / 2 - 70, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + 70)]), fill("#e6e2d6"))
            CF.handwriting(cv, ["for the girl in the", label], 0, -60, HIS_FONT, 58, "#1d2c52", seed=2, align="center")
            cv.drawPath(star_path(200, 110, 22, rot=4), stroke("#1d2c52", 3.5))
        PP.note_hands(cv, x + jx, y + jy, w, h, P, 0.0, rot=-3, sleeve=P["hood"], sleeve_sh=P["hood_sh"], layer="front",
                      s=1.0)
    return fn


def give_item(k):
    """her hand pressing the folded note into his open palm: k 0..1"""
    def fn(cv, t):
        ps, pe = SAM, ELLIE
        u = ease_io(clamp(k / 0.55))
        rel = ease_io(clamp((k - 0.62) / 0.38))
        # his open palm from below
        PP.big_hand(cv, 520, 1500, 1.25, -8, ps, view="palm", side=1, sleeve=ps["hood"], sleeve_sh=ps["hood_sh"],
                    curl=0.15 + 0.35 * rel, thumb=0.2 + 0.4 * rel)
        # the note
        ny = lerp(620, 1080, u)
        folded_note(cv, lerp(560, 520, u), ny, 2.6, rot=lerp(-20, -6, u), col="#f7ead2", label="row 5", ink="#7a2f45",
                    font=HER_FONT)
        # her hand from above, letting go and sliding away
        hx = lerp(600, 560, u) + 260 * rel
        hy = lerp(360, 820, u) - 260 * rel
        PP.big_hand(cv, hx, hy, 1.1, 172, pe, view="back", side=-1, sleeve=pe["coat"], sleeve_sh=pe["coat_sh"],
                    curl=0.35 - 0.2 * rel, thumb=0.6)
    return fn


def led_item(req=0.0, push=0.0, next_stop=("NEXT STOP:", "WILLOW LANE")):
    """the dot-matrix NEXT STOP sign, close up, and the red STOP button on the
    pole below it.  req: 0 -> 1 flips the sign to STOP REQUESTED"""
    def fn(cv, t):
        on = req > 0.5
        col = "#ff3a2a" if on else "#ffb02a"
        lines = ("STOP", "REQUESTED") if on else next_stop
        # the ceiling panel the sign hangs from
        cv.drawRect(skia.Rect.MakeLTRB(-400, -400, 1480, 560), fill("#30343c"))
        cv.drawRect(skia.Rect.MakeLTRB(-400, 520, 1480, 560), fill("#1c1f25"))
        cv.drawPath(rrect(70, 560, 940, 400, 30), fill("#000", 0.5, blur=30))
        cv.drawPath(rrect(60, 540, 960, 400, 30), fill("#1a1c21"))
        cv.drawPath(rrect(92, 572, 896, 336, 14), fill("#050506"))
        # the dot-matrix lettering
        cv.save()
        cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(92, 572, 896, 336), 14, 14))
        if on:
            fl = 0.6 + 0.4 * (1.0 if (t * 4.0) % 1.0 < 0.6 else 0.0)
        else:
            fl = 1.0
        for i, ln in enumerate(lines):
            f = skia.Font(skia.Typeface.MakeFromFile(MONO_B), 120)
            tw = f.measureText(ln)
            sc = min(1.0, 840 / max(tw, 1))
            with Xf(cv, 540, 712 + 140 * i, s=sc):
                cv.drawString(ln, -tw / 2, 0, f, fill(col, 0.55 * fl, blur=14))
                cv.drawString(ln, -tw / 2, 0, f, fill(col, fl))
        # the grid between the LEDs
        p = skia.Paint(Color=skia.Color4f(0.02, 0.02, 0.024, 1.0), StrokeWidth=4.0, Style=skia.Paint.kStroke_Style)
        for xx in range(92, 990, 11):
            cv.drawLine(xx, 572, xx, 908, p)
        for yy in range(572, 910, 11):
            cv.drawLine(92, yy, 990, yy, p)
        cv.restore()
        cv.drawPath(rrect(92, 572, 896, 336, 14), stroke("#3a3e46", 4))
        # the yellow pole and the red button
        cv.drawRect(skia.Rect.MakeLTRB(720, 940, 800, 2200), fill("#e8b820"))
        cv.drawRect(skia.Rect.MakeLTRB(720, 940, 742, 2200), fill("#fff0a0", 0.5))
        cv.drawRect(skia.Rect.MakeLTRB(780, 940, 800, 2200), fill("#9a7410", 0.6))
        bx, by = 760, 1560
        cv.drawPath(rrect(bx - 96, by - 120, 192, 240, 40), fill("#c8202a"))
        cv.drawPath(rrect(bx - 96, by - 120, 192, 40, 20), fill("#ff6a6a", 0.4))
        pr = 1.0 - 0.12 * push
        glow = 0.9 if on else 0.0
        if glow:
            cv.drawCircle(bx, by, 120, fill("#ff4a3a", 0.45, blur=50))
        cv.drawCircle(bx, by, 62 * pr, fill("#7a0e14"))
        cv.drawCircle(bx, by - 4 * pr, 54 * pr, fill("#ff5a4a" if on else "#e8343a"))
        cv.drawCircle(bx - 16, by - 20, 16 * pr, fill("#ffffff", 0.35))
        PP._text(cv, "STOP", bx, by + 98, SANS_B, 30, "#ffffff")
        if push > 0.01:
            # her finger pressing it (mustard sleeve from the left)
            P = ELLIE
            hx = bx - 40 + 30 * (1 - push)
            hy = by + 8
            with Xf(cv, hx, hy, rot=-8):
                cv.drawPath(rrect(-760, -70, 600, 150, 60), fill(P["coat"]))
                cv.drawPath(rrect(-230, -70, 60, 150, 30), fill(P["coat_sh"]))
                cv.drawPath(ellipse(-110, 10, 80, 58), fill(P["skin"]))
                cv.drawPath(rrect(-60, -12, 80, 30, 15), fill(P["skin"]))
                cv.drawPath(ellipse(-110, 34, 60, 26), fill(P["skin_sh"], 0.4, blur=8))
    return fn


def timetable_item():
    def fn(cv, t):
        cv.drawPath(rrect(170, 520, 740, 940, 24), fill("#f4efe6"))
        cv.drawPath(rrect(170, 520, 740, 160, 24), fill("#1f3f7c"))
        cv.drawRect(skia.Rect.MakeLTRB(170, 600, 910, 680), fill("#1f3f7c"))
        PP._text(cv, "N7", 300, 640, SANS_B, 90, "#f2c22a")
        PP._text(cv, "WILLOW LANE", 640, 630, SANS_B, 44, "#ffffff")
        PP._text(cv, "night service", 640, 664, SANS, 26, "#cfe0ff")
        times = ["9:40 PM", "10:10 PM", "10:40 PM", "11:10 PM"]
        for i, tm in enumerate(times):
            PP._text(cv, tm, 540, 780 + 96 * i, MONO_B, 56, "#3a3e46")
        y = 780 + 96 * 4 + 40
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        cv.drawPath(rrect(210, y - 70, 660, 100, 14), fill("#ffe23a", 0.75 + 0.2 * pulse))
        PP._text(cv, "11:40 PM", 400, y, MONO_B, 64, "#d8382e")
        PP._text(cv, "LAST BUS", 720, y - 4, SANS_B, 40, "#1a1a1a")
    return fn


def phone_item(k=1.0):
    """the job offer on his phone"""
    def screen(cv, w, h):
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, w, h), fill("#f4f6fa"))
        f1 = skia.Font(skia.Typeface.MakeFromFile(SANS_B), 11)
        f2 = skia.Font(skia.Typeface.MakeFromFile(SANS), 9)
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, w, 34), fill("#2f6fd8"))
        cv.drawString("Inbox", 10, 23, f1, fill("#ffffff"))
        cv.drawString("Offer - Welcome aboard!", 10, 56, f1, fill("#1a1a1a"))
        cv.drawString("Hi Sam, we're thrilled to", 10, 76, f2, fill("#3a3e46"))
        cv.drawString("offer you the position.", 10, 89, f2, fill("#3a3e46"))
        cv.drawPath(rrect(8, 104, w - 16, 70, 8), fill("#e6eefc"))
        cv.drawString("Start date: Monday", 16, 124, f1, fill("#1a1a1a"))
        cv.drawString("Location: CHICAGO", 16, 142, f1, fill("#d8382e"))
        cv.drawString("(relocation included)", 16, 160, f2, fill("#3a3e46"))
        cv.drawPath(rrect(20, 196, w - 40, 30, 15), fill("#2f6fd8"))
        cv.drawString("Accept", w / 2 - 18, 216, f1, fill("#ffffff"))
        if k > 0.6:
            cv.drawString("Accepted", w / 2 - 24, 246, f1, fill("#2a9a4a"))

    def fn(cv, t):
        cv.drawCircle(540, 960, 520, fill("#9ac8ff", 0.12, blur=120))
        S.phone(cv, 540, 980, 3.2, rot=-4, screen=screen)
    return fn


def calendar_item(k=1.0):
    def fn(cv, t):
        cv.drawPath(rrect(150, 380, 780, 1080, 16), fill("#f6f3ea"))
        cv.drawRect(skia.Rect.MakeLTRB(150, 380, 930, 540), fill("#c9402a"))
        PP._text(cv, "NOVEMBER", 540, 480, SANS_B, 72, "#ffffff", spacing=6)
        f = skia.Font(skia.Typeface.MakeFromFile(SANS_B), 40)
        for d in range(30):
            c, r = (d + 4) % 7, (d + 4) // 7
            x, y = 200 + c * 104, 640 + r * 150
            cv.drawString(str(d + 1), x, y, f, fill("#3a3e46" if d + 1 != 15 else "#c9402a"))
            if d + 1 < 14:
                cv.drawLine(x - 6, y - 36, x + 50, y + 6, stroke("#7a7e86", 4, a=0.7))
                cv.drawLine(x + 50, y - 36, x - 6, y + 6, stroke("#7a7e86", 4, a=0.7))
            if d + 1 == 15:
                circ = skia.Path()
                circ.addOval(skia.Rect.MakeLTRB(x - 34, y - 80, x + 80, y + 30))
                pm = skia.PathMeasure(circ, False)
                seg = skia.Path()
                pm.getSegment(0, pm.getLength() * clamp(k), seg, True)
                cv.drawPath(seg, stroke("#d8382e", 9))
                if k > 0.8:
                    CF.handwriting(cv, ["MOVING DAY"], x + 20, y + 80, HIS_FONT, 50, "#d8382e", align="center", seed=1)
    return fn


def mirror_item(expr="smile", t0=0.0):
    """the driver's eyes in the interior mirror"""
    def fn(cv, t):
        cv.drawRect(skia.Rect.MakeLTRB(-200, 300, W + 200, 520), fill("#15181e"))
        cv.drawLine(540, 300, 540, 700, stroke("#20242c", 26))
        mx0, my0, mx1, my1 = 60, 700, 1020, 1180
        cv.drawPath(rrect(mx0 - 20, my0 - 20, mx1 - mx0 + 40, my1 - my0 + 40, 60), fill("#1a1d24"))
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(mx0, my0, mx1, my1), 46, 46)
        cv.save()
        cv.clipRRect(r, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeLTRB(mx0, my0, mx1, my1), fill("#000", shader=lin((0, my0), (0, my1),
                                                                                 ["#c9cfd6", "#3a4256"])))
        for i in range(8):
            cv.drawCircle(mx0 + 120 * i, my0 + 60, 40, fill("#fff6de", 0.5, blur=20))
        u = t - t0
        st = dict(who="driver", t=t, smile=0.0, look=-0.15, lookv=0.1)
        if expr == "smile":
            st.update(smile=0.9, eyes_closed=0.0, look=0.1)
        elif expr == "raise":
            st.update(brow_up=1.0, brow=-0.2, look=0.0, lookv=0.2)
        elif expr == "wink":
            st.update(smile=0.8, wink=1 if 0.35 < u < 0.95 else 0, look=0.0)
        bust(cv, 560, 1010, 6.0, st)
        cv.restore()
        cv.drawPath(rrect(mx0, my0, mx1 - mx0, my1 - my0, 46), fill("#ffffff", 0.08))
        cv.drawLine(mx0 + 80, my0 + 40, mx0 + 300, my0 + 40, stroke("#ffffff", 8, a=0.25))
    return fn
