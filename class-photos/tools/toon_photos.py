"""Sets, characters and props for "The Class Photos" (2D, vector, fully
procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands, hair and graduation gowns).  New here:

  people    June (the narrator) at every age from 6 to 18, with the haircut of
            each year: crooked home-cut bangs and two missing teeth at six,
            pigtails with red bobbles (7-10), a ponytail and a headband (11-13),
            braces and a terrible choppy cut at fourteen, a bob growing out
            (15-16), long waves (17-18).  Eli: warm brown skin, black curls,
            always something green, a missing tooth at six, round glasses from
            nine to thirteen, a growth spurt at fifteen (he ends up taller than
            her).  Mr. Hale, the school photographer: white hair (grey in the
            early years), a white moustache, glasses, a bow tie, a tweed vest
            and the camera strap round his neck.  The classmates are the same
            kids every year (seeded), growing up with them.
            Children are drawn with a bigger head on a smaller body
            (age_scale), so the same drawing grows up across the film.
  the photo class_photo(): the classic school photo: a mottled backdrop, three
            rows on risers, a letter board in the front row; June always
            somewhere new, Eli always on her left (screen right).  In every
            photo everyone looks at the camera except Eli: he looks at her.
  print     print_card(): the glossy print with a white border (cached as a
            texture for the wall), red pen circles, doodles.
  wall      render_wall(): all the photos pinned on a corkboard.
  shoot     render_shoot(): the camera's view of the class (a viewfinder), the
            flash.
  gym       render_gym(): graduation day in the gym: the class in gowns on the
            risers, Mr. Hale and his camera on its tripod.
  talk      render_talk(): busts in front of a soft background (the gym corner,
            the school steps, the oak outside).
  table     render_table(): a print on the table, close (hands, a pink pen).
"""
import math
import os
import sys

import cv2  # noqa: F401
import numpy as np  # noqa: F401
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in ("umbrella-girl", "paper-planes", "first-date", "lost-ring", "snow-heart", "last-bus", "night-shift",
            "rival", "red-thread", "library-book", "time-capsule", "wrong-number", "secret-santa", "blinking-lights",
            "last-train"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_santa as SS  # noqa: E402
from toon_santa import K, B, TC, C, D, N, PP, R, S, WN  # noqa: E402,F401
import toon_lights as BL  # noqa: E402
from toon_gfx import (ADD, W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01,  # noqa
                      lerp, lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke,
                      to_bgr_float, to_bgra_float, wobble)

_P = SS._P
_mk, _sp, _hair_fill = SS._mk, SS._sp, SS._hair_fill
text = SS.text
F_XBOLD, F_BOLD = SS.F_XBOLD, SS.F_BOLD
CAVEAT, MONO = SS.CAVEAT, SS.MONO
UI, UI_B = SS.UI, SS.UI_B
GOLD, GOLD_SH, GOLD_HI = SS.GOLD, SS.GOLD_SH, SS.GOLD_HI
RED_INK = R.RED_INK
PINK_INK = "#ff4f9a"
GOWN, GOWN_SH, GOWN_HI = R.GOWN, R.GOWN_SH, R.GOWN_HI
GREEN, GREEN_SH, GREEN_HI = "#3f9a5a", "#2a7442", "#5cb874"
KID_HAND = os.path.join(ROOT, "time-capsule", "assets", "fonts", "ComingSoon-Regular.ttf")
TEEN_HAND = os.path.join(ROOT, "time-capsule", "assets", "fonts", "Kalam-Regular.ttf")
AGES = list(range(6, 19))
YEAR0 = 2014                       # the year she was six


# ================================================================= growing up
_AS = [(6, 0.84, 0.52), (8, 0.87, 0.58), (10, 0.9, 0.64), (11, 0.91, 0.67), (13, 0.95, 0.8), (16, 0.99, 0.94),
       (18, 1.0, 1.0), (99, 1.0, 1.0)]


def age_scale(age):
    """(head scale, body scale) for an age: children have a bigger head on a smaller body"""
    for (a0, h0, b0), (a1, h1, b1) in zip(_AS, _AS[1:]):
        if a0 <= age <= a1:
            k = (age - a0) / (a1 - a0)
            return lerp(h0, h1, k), lerp(b0, b1, k)
    return _AS[0][1], _AS[0][2]


# ================================================================= palettes
JUNE = _mk(C.MAYA, skin="#f6d5bf", skin_sh="#e0ae96", skin_dk="#c48e76", blush="#f29a92",
           hair="#5a3420", hair_hi="#90603c", hair_sh="#30180c", brow="#4a2818", lash="#24140c",
           iris_top="#3a4a22", iris_bot="#8a9a4a", lips="#d07a78", mouth="#5a2228",
           bobble="#e0443a", scrunchie="#e0443a", band="#f2c232",
           pants="#3a4a6a", pants_sh="#28344c", shoes="#f0ece4", shoes_sh="#c4beb2", shirt="#f4f2ee")
ELI = _mk(C.BOY, skin="#b27a54", skin_sh="#94603e", skin_dk="#7a4a2e", blush="#c46a58",
          hair="#1c1614", hair_hi="#4a3c36", hair_sh="#0a0606", brow="#1a1010", lash="#0a0606",
          iris_top="#1a100a", iris_bot="#5a3a22", lips="#9a5a4e", mouth="#3a1418",
          pants="#3a3a44", pants_sh="#26262e", shoes="#e8e2d8", shoes_sh="#bab2a4", shirt="#f4f2ee",
          tie_col="#2a7442")
HALE = _mk(BL.GRANDPA, top="#8a6a48", top_sh="#6a4c30", top_hi="#a8865e", sleeve="#e8e0cc", sleeve_sh="#c8bea6",
           shirt="#eee8da", shirt_sh="#cec6b2", vest="#7a5a3a", vest_sh="#5a3e24", bow="#b8323a")

# what June and Eli wear each year: kind, main colour, inner colour, extras
OUT_JUNE = {
    6: dict(kind="pinafore", top="#d8423a", inner="#fbf6ec"),
    7: dict(kind="tee", top="#5a8ad0", stripe="#ffffff"),
    8: dict(kind="crew", top="#f08aa8", motif="heart"),
    9: dict(kind="tee", top="#f6c840", motif="star"),
    10: dict(kind="hoodie", top="#8a5ab8"),
    11: dict(kind="open", top="#5a7ab0", inner="#ffffff"),
    12: dict(kind="crew", top="#2a9a98"),
    13: dict(kind="tee", top="#2a3a6a", stripe="#f4f2ee"),
    14: dict(kind="hoodie", top="#9a9aa2"),
    15: dict(kind="open", top="#d8a23a", inner="#f4f2ee"),
    16: dict(kind="open", top="#4a72a8", inner="#2a2a32"),
    17: dict(kind="crew", top="#efe4cf"),
    18: dict(kind="gown"),
}
OUT_ELI = {
    6: dict(kind="vest", top=GREEN, inner="#ffffff"),
    7: dict(kind="tee", top=GREEN, stripe="#f4f2ee"),
    8: dict(kind="tee", top="#6ab04a", motif="dino"),
    9: dict(kind="hoodie", top=GREEN),
    10: dict(kind="polo", top="#2a8a5a"),
    11: dict(kind="open", top="#3a7a4a", inner="#f4f2ee", plaid=True),
    12: dict(kind="crew", top="#2f6a46"),
    13: dict(kind="hoodie", top="#4a9a5a"),
    14: dict(kind="hoodie", top="#2f7a4a"),
    15: dict(kind="open", top="#4a5a3a", inner=GREEN),
    16: dict(kind="open", top="#3a6a4a", inner="#2a2a32", plaid=True),
    17: dict(kind="crew", top="#2a6a44"),
    18: dict(kind="gown"),
}
KID_TOPS = ["#3f8a5a", "#8a8f99", "#d9a12b", "#6a4a8a", "#2f6f8a", "#b85a3a", "#4a4f5a", "#c8343c", "#e8a2b8",
            "#f2f0ea", "#5a8ad0", "#e07a3a", "#2a3a6a", "#9ac04a"]
KIND_YOUNG = ["tee", "tee", "crew", "vest", "pinafore", "tee", "polo", "hoodie"]
KIND_OLD = ["hoodie", "crew", "open", "tee", "polo", "open", "crew", "hoodie"]


def _shades(col):
    return dict(top=col, top_sh=shade(col, 0.78), top_hi=shade(col, 1.12), sleeve=col, sleeve_sh=shade(col, 0.78))


# ----------------------------------------------------------------- classmates (seeded, the same kids every year)
EX_SKIN = [("#f3cdb2", "#daa588"), ("#d9a27c", "#b9805c"), ("#a8714e", "#87553a"), ("#ecc6a8", "#cf9f80"),
           ("#7e5038", "#623a26"), ("#f0c9a8", "#d3a084"), ("#f6dcc8", "#dfb49c"), ("#c48a62", "#a06a46")]
EX_HAIR = [("#1a1414", "#3c3030", "#0c0808"), ("#d9b26a", "#f0d090", "#a88040"), ("#3a2418", "#6a4a34", "#1e120a"),
           ("#5a3a22", "#8a6040", "#30200e"), ("#101012", "#34343a", "#000000"), ("#8a4a2a", "#b87050", "#52281a"),
           ("#c8a060", "#e8c888", "#987038"), ("#2a1c14", "#54402e", "#140c08")]
GIRL_HAIR = ["braids", "puff", "bob", "pony", "long", "braid1", "pony", "long"]
BOY_HAIR = ["crop", "curls", "mop", "crop", "mop", "curls", "buzz", "crop"]


def extra_spec(seed, age):
    female = seed % 2 == 0
    sk = EX_SKIN[(seed * 3 + 1) % len(EX_SKIN)]
    hr = EX_HAIR[(seed * 5 + 2) % len(EX_HAIR)]
    P = _mk(C.MAYA if female else C.BOY, skin=sk[0], skin_sh=sk[1], skin_dk=shade(sk[1], 0.86),
            blush=mix(sk[0], "#e86a6a", 0.35), hair=hr[0], hair_hi=hr[1], hair_sh=hr[2], brow=shade(hr[0], 0.8),
            lash="#1a1010", iris_top="#24160e", iris_bot=("#6a4a30", "#4a6a8a", "#5a7a3a")[seed % 3],
            lips=mix(sk[1], "#c04a4a", 0.4), mouth="#4a1a1e", shirt="#f4f2ee", tie_col="#3a4a7a",
            bobble=("#e0443a", "#3a7ad0", "#f2c232", "#8a5ab8")[seed % 4],
            scrunchie=("#3a3f4a", "#f0f0f0", "#5a8f5a", "#2f5fae")[seed % 4],
            pants="#3a4a6a", pants_sh="#28344c", shoes="#f0ece4", shoes_sh="#c4beb2")
    style = (GIRL_HAIR if female else BOY_HAIR)[(seed // 2) % 8]
    kinds = KIND_YOUNG if age <= 11 else KIND_OLD
    kind = kinds[int(hash01(seed, age) * len(kinds))]
    if not female and kind == "pinafore":
        kind = "tee"
    col = KID_TOPS[int(hash01(seed + 7, age * 3) * len(KID_TOPS))]
    out = dict(kind=kind, top=col, inner="#f4f2ee")
    if kind == "tee" and hash01(seed, age + 40) < 0.35:
        out["stripe"] = "#f4f2ee" if col != "#f2f0ea" else "#2a3a6a"
    if age >= 18:
        out = dict(kind="gown")
    return P, female, style, out


# ================================================================= hair (face units: face +-50, chin 65)
def _june_short_back(cv, c, s, P, st, low=58):
    dx = st.get("turn", 0.0) * 9
    _sp(cv, c, s, [(-62 + dx, -40), (-70 + dx, 10), (-68 + dx * 0.5, low - 8), (-54, low + 4), (0, low - 4),
                   (54, low + 4), (68 + dx * 0.5, low - 8), (70 + dx, 10), (62 + dx, -40), (dx, -106)],
        fill(P["hair_sh"]))


def _cap(cv, c, s, P, dx, hp, top=-104, w=58):
    cap = [(-55 + dx * 0.4, -8), (-w - 2 + dx * 0.5, -46), (-42 + dx * 0.8, top + 12), (dx, top),
           (42 + dx * 0.9, top + 12), (w + 2 + dx * 0.5, -46), (55 + dx * 0.3, -8), (48 + dx * 0.5, -38),
           (dx, -52), (-48 + dx * 0.5, -38)]
    _sp(cv, c, s, cap, hp, 0.45)


def _june6_front(cv, c, s, P, st):
    """a chin bob she cut the bangs of herself: crooked, one chunk far too short; a yellow star clip"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hp = _hair_fill(c, s, P, -110, 60)
    _cap(cv, c, s, P, dx, hp)
    for sd in (-1, 1):            # the sides, to the chin
        ox = sd * 52 + dx * 0.45
        _sp(cv, c, s, [(ox - sd * 4, -40), (ox + sd * 4, 0), (ox + sd * 2, 40), (ox + sd * 8, 58), (ox + sd * 18, 56),
                       (ox + sd * 16, 20), (ox + sd * 12, -30)], hp, 0.45)
    # the fringe: top along the crown, bottom a crooked zigzag (slanting, with one short notch)
    bot = [(-54, -30), (-44, -24), (-36, -34), (-26, -28), (-16, -44), (-8, -46), (-2, -58), (8, -56), (14, -48),
           (24, -50), (32, -40), (42, -44), (54, -36)]
    pts = [(-56, -40), (-44, -84), (-14, -100), (18, -100), (46, -84), (58, -44)] + bot[::-1]
    path = poly([_P(c, s, x + dx * (1.0 if abs(x) < 40 else 0.6), y) for x, y in pts])
    cv.drawPath(path, hp)
    for x, y in bot[1:-1:2]:      # strand lines into each point
        ln = skia.Path()
        ln.moveTo(*_P(c, s, x * 0.7 + dx, -88))
        ln.quadTo(*_P(c, s, x * 0.9 + dx, -60), *_P(c, s, x + dx, y - 2))
        cv.drawPath(ln, stroke(P["hair_sh"], 1.2 * s, a=0.45))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -30 + dx, -92))
    sh.quadTo(*_P(c, s, dx, -104), *_P(c, s, 30 + dx, -92))
    cv.drawPath(sh, stroke(P["hair_hi"], 5 * s, a=0.5, blur=1.5 * s))
    SS.star(cv, *_P(c, s, 40 + dx * 0.7, -70), 12 * s, "#f6c840", rot=12, edge="#c8962a")


def _pigtails_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    _sp(cv, c, s, [(-58 + dx, -40), (-62 + dx, 6), (-50, 30), (50, 30), (62 + dx, 6), (58 + dx, -40), (dx, -104)],
        fill(P["hair_sh"]))
    age = st.get("age", 8)
    ln = 40 + (age - 7) * 16
    t = st.get("t", 0.0)
    hp = _hair_fill(c, s, P, -60, 80 + ln)
    for sd in (-1, 1):            # two bunches, high at the sides
        sw = math.sin(t * 1.8 + sd) * 3
        rx = sd * 70 + dx * 0.5
        pts = [(rx - sd * 6, -60), (rx + sd * 26, -70), (rx + sd * 46 + sw, -30), (rx + sd * 46 + sw, 10 + ln * 0.5),
               (rx + sd * 34 + sw * 1.4, 10 + ln), (rx + sd * 22 + sw, ln * 0.6), (rx + sd * 8, -10),
               (rx - sd * 4, -40)]
        _sp(cv, c, s, pts, hp, 0.45)
        for k in range(3):
            p = skia.Path()
            p.moveTo(*_P(c, s, rx + sd * (8 + 8 * k), -56))
            p.quadTo(*_P(c, s, rx + sd * (34 + 2 * k) + sw, -10), *_P(c, s, rx + sd * (26 + 4 * k) + sw * 1.3, ln * 0.8))
            cv.drawPath(p, stroke(P["hair_sh"], 1.3 * s, a=0.45))


def _pigtails_front(cv, c, s, P, st):
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hp = _hair_fill(c, s, P, -110, 20)
    _cap(cv, c, s, P, dx, hp, top=-102)
    cv.drawLine(*_P(c, s, dx, -102), *_P(c, s, dx, -76), stroke(P["hair_sh"], 2 * s, a=0.6))   # the parting
    # a neat short fringe, cut by a grown-up this time
    fr = [(-50, -40), (-40, -80), (0, -92), (40, -80), (50, -40), (36, -42), (24, -36), (10, -42), (-4, -38),
          (-18, -44), (-32, -38)]
    _sp(cv, c, s, [(x + dx * (1.0 if abs(x) < 40 else 0.6), y) for x, y in fr], hp, 0.35)
    for sd in (-1, 1):            # the bobbles at the roots
        bx, by_ = _P(c, s, sd * 64 + dx * 0.5, -62)
        cv.drawCircle(bx - sd * 4 * s, by_, 11 * s, fill(P["bobble"]))
        cv.drawCircle(bx + sd * 8 * s, by_ + 4 * s, 11 * s, fill(shade(P["bobble"], 0.85)))
        cv.drawCircle(bx - sd * 6 * s, by_ - 4 * s, 3.4 * s, fill("#ffffff", 0.55))


def _pony_back(cv, c, s, P, st):
    R._iris_hair_back(cv, c, s, P, st)


def _pony_front(cv, c, s, P, st):
    """pulled back into a ponytail, a yellow headband, two loose strands"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    hp = _hair_fill(c, s, P, -110, 10)
    cap = [(-54 + dx * 0.4, -10), (-58 + dx * 0.5, -48), (-40 + dx * 0.8, -88), (dx, -100), (40 + dx * 0.9, -88),
           (58 + dx * 0.5, -48), (54 + dx * 0.3, -10), (46 + dx * 0.5, -44), (24 + dx, -64), (dx, -68),
           (-24 + dx, -64), (-46 + dx * 0.5, -44)]
    _sp(cv, c, s, cap, hp, 0.45)
    for k in range(5):            # combed-back lines
        p = skia.Path()
        p.moveTo(*_P(c, s, -30 + 15 * k + dx, -66))
        p.quadTo(*_P(c, s, -20 + 12 * k + dx * 0.8, -90), *_P(c, s, 20 + 6 * k + dx * 0.5, -98))
        cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.4))
    band = skia.Path()
    band.moveTo(*_P(c, s, -55 + dx * 0.4, -30))
    band.cubicTo(*_P(c, s, -50 + dx * 0.7, -86), *_P(c, s, 50 + dx * 0.9, -86), *_P(c, s, 55 + dx * 0.3, -30))
    cv.drawPath(band, stroke(shade(P["band"], 0.8), 13 * s))
    cv.drawPath(band, stroke(P["band"], 9 * s))
    sw = wobble(t, 0.3, 1.2, 2.0)
    for sd in (-1, 1):
        p = skia.Path()
        p.moveTo(*_P(c, s, sd * 40 + dx, -50))
        p.cubicTo(*_P(c, s, sd * 52 + dx, -20), *_P(c, s, sd * 48 + dx + sw, 10), *_P(c, s, sd * 54 + dx + sw, 34))
        cv.drawPath(p, stroke(P["hair"], 3.6 * s))


def _choppy_back(cv, c, s, P, st):
    _june_short_back(cv, c, s, P, st, low=26)


def _choppy_front(cv, c, s, P, st):
    """fourteen: the worst haircut of her life -- a choppy, lopsided pixie, tufts sticking out"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hp = _hair_fill(c, s, P, -116, 30)
    _cap(cv, c, s, P, dx, hp, top=-108, w=62)
    tufts = [(-64, -20, -84, 4), (-66, -50, -92, -44), (-56, -80, -76, -100), (-30, -100, -40, -130),
             (0, -106, 8, -134), (28, -102, 44, -128), (52, -84, 80, -98), (64, -54, 92, -60), (62, -20, 80, 10),
             (58, 0, 66, 30)]
    for i, (x0, y0, x1, y1) in enumerate(tufts):      # spiky tufts at odd lengths
        ln = 0.7 + 0.6 * hash01(i, 77)
        tip = (x0 + (x1 - x0) * ln, y0 + (y1 - y0) * ln)
        nx, ny = -(y1 - y0), (x1 - x0)
        nl = math.hypot(nx, ny) or 1
        w = 10
        pts = [(x0 + nx / nl * w, y0 + ny / nl * w), tip, (x0 - nx / nl * w, y0 - ny / nl * w)]
        cv.drawPath(poly([_P(c, s, x + dx * 0.7, y) for x, y in pts]), hp)
    # a long chunk over one eye, a short stubby bit over the other
    _sp(cv, c, s, [(-50, -60), (-30, -96), (10, -96), (30, -70), (26, -40), (18, -18), (10, -36), (2, -54),
                   (-14, -60), (-30, -50), (-46, -42)], hp, 0.4)
    _sp(cv, c, s, [(20 + dx, -80), (48 + dx, -80), (54 + dx * 0.6, -52), (44 + dx, -58), (34 + dx, -50),
                   (26 + dx, -60)], hp, 0.3)
    for k in range(4):
        p = skia.Path()
        p.moveTo(*_P(c, s, -20 + 10 * k + dx, -90))
        p.quadTo(*_P(c, s, 6 + 6 * k + dx, -60), *_P(c, s, 10 + 4 * k + dx, -30 + 4 * k))
        cv.drawPath(p, stroke(P["hair_sh"], 1.2 * s, a=0.45))


def _grow_back(cv, c, s, P, st):
    _june_short_back(cv, c, s, P, st, low=92 if st.get("age", 15) >= 16 else 70)


def _grow_front(cv, c, s, P, st):
    """the bob growing out: a side parting, tucked behind her right ear, a hair clip"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    age = st.get("age", 15)
    low = 88 if age >= 16 else 66
    t = st.get("t", 0.0)
    sw = wobble(t, 0.3, 1.0, 2.0)
    hp = _hair_fill(c, s, P, -110, low)
    _cap(cv, c, s, P, dx, hp, top=-104)
    # the long side (screen left), swept over from a parting on the right
    _sp(cv, c, s, [(18 + dx, -100), (-30 + dx, -92), (-56 + dx * 0.6, -60), (-62 + dx * 0.5, -10),
                   (-60 + sw, low - 30), (-50 + sw, low), (-40 + sw, low - 10), (-44, 10), (-40, -30),
                   (-20 + dx, -56), (10 + dx, -72)], hp, 0.45)
    # the tucked side (screen right): short, behind the ear
    _sp(cv, c, s, [(14 + dx, -98), (44 + dx, -84), (58 + dx * 0.5, -46), (56 + dx * 0.3, -6), (50, 8), (46, -24),
                   (36 + dx, -60)], hp, 0.45)
    if turn < 0.4:
        cv.drawPath(ellipse(*_P(c, s, 53 + dx * 0.2, 6), 8 * s, 14 * s), fill(P["skin_sh"]))
    for k in range(5):
        p = skia.Path()
        p.moveTo(*_P(c, s, 14 + dx - 6 * k, -94))
        p.cubicTo(*_P(c, s, -20 + dx - 6 * k, -80), *_P(c, s, -46 - 2 * k, -40), *_P(c, s, -52 + 3 * k + sw, low - 20))
        cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.4))
    cv.drawPath(rrect(*_P(c, s, 30 + dx * 0.8, -80), 22 * s, 7 * s, 3 * s), fill("#f2c232"))


def _waves_back(cv, c, s, P, st):
    C.maya_hair_back(cv, c, s, dict(st, pal=P))


def _waves_front(cv, c, s, P, st):
    C.maya_hair_front(cv, c, s, dict(st, pal=P))


def june_hair(age):
    if age <= 6:
        return _june_short_back, _june6_front
    if age <= 10:
        return _pigtails_back, _pigtails_front
    if age <= 13:
        return _pony_back, _pony_front
    if age == 14:
        return _choppy_back, _choppy_front
    if age <= 16:
        return _grow_back, _grow_front
    return _waves_back, _waves_front


# ----------------------------------------------------------------- Eli's curls
def _eli_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    age = st.get("age", 10)
    top = -112 if age < 14 else (-124 if age == 14 else -120)
    w = 66 if age != 14 else 74
    _sp(cv, c, s, [(-w + dx, -40), (-w - 4 + dx, 4), (-54, 26), (0, 30), (54, 26), (w + 4 + dx, 4), (w + dx, -40),
                   (dx, top)], fill(P["hair_sh"]))


def _eli_front(cv, c, s, P, st):
    """tight black curls; a curly mop at fourteen; a fade with curls on top from fifteen"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    age = st.get("age", 10)
    hp = _hair_fill(c, s, P, -130, 0)
    bob = math.sin(t * 2.1) * 0.6
    if age >= 15:                 # the fade: short sides, curls on top
        side = fill(P["hair_sh"], 0.9)
        _sp(cv, c, s, [(-54 + dx * 0.4, -8), (-58 + dx * 0.5, -50), (-40 + dx * 0.8, -88), (dx, -96),
                       (40 + dx * 0.9, -88), (58 + dx * 0.5, -50), (54 + dx * 0.3, -8), (50 + dx * 0.5, -40),
                       (dx, -60), (-50 + dx * 0.5, -40)], side, 0.45)
        if st.get("cap"):
            return
        _sp(cv, c, s, [(-50 + dx * 0.6, -54), (-46 + dx * 0.8, -96), (dx, -112), (46 + dx * 0.9, -96),
                       (50 + dx * 0.6, -54), (dx, -66)], hp, 0.45)
        top = [(-44, -66), (-28, -72), (-10, -76), (8, -76), (26, -72), (42, -66), (-46, -88), (-26, -96), (-6, -100),
               (14, -100), (34, -94), (48, -84), (-34, -114), (-12, -120), (10, -122), (30, -114), (-20, -134),
               (2, -138), (22, -132)]
        for i, (x, y) in enumerate(top):
            SS._curl(cv, c, s, P, x + dx * 0.9, y + bob * (i % 2), 12.5 + 3 * hash01(i, 5), i + 10, hp)
        return
    big = age == 14
    rc = (9.5 + (age - 6) * 0.45) * (1.3 if big else 1.0)
    w = 60 if not big else 70
    cap = [(-54 + dx * 0.4, -10), (-w + dx * 0.5, -54), (-46 + dx * 0.8, -96), (dx, -108), (46 + dx * 0.9, -96),
           (w + dx * 0.5, -54), (54 + dx * 0.3, -10), (48 + dx * 0.5, -46), (dx, -60), (-48 + dx * 0.5, -46)]
    _sp(cv, c, s, cap, hp, 0.45)
    n = 12
    for i in range(n):            # a ring of curls round the hairline and the crown
        a = math.pi * (0.05 + 0.9 * i / (n - 1))
        x = -math.cos(a) * (w - 2)
        y = -30 - math.sin(a) * (78 if not big else 88)
        SS._curl(cv, c, s, P, x + dx * (0.5 + 0.4 * (1 - abs(x) / w)), y + bob * (i % 2), rc + 2 * hash01(i, 5),
                 i + 10, hp)
    inner = [(-30, -70), (-10, -78), (12, -76), (32, -68), (-18, -94), (4, -100), (24, -92)]
    for i, (x, y) in enumerate(inner):
        SS._curl(cv, c, s, P, x + dx, y + bob * ((i + 1) % 2), rc + 1.5 * hash01(i, 9), i + 30, hp)
    fringe = ((-24, -52), (-4, -56), (18, -50)) if not big else ((-30, -44), (-8, -48), (14, -46), (32, -40))
    for i, (x, y) in enumerate(fringe):
        SS._curl(cv, c, s, P, x + dx * 1.05, y + bob, rc * 0.82 + 1.5 * hash01(i, 13), i + 50, hp)


# ----------------------------------------------------------------- Mr. Hale
def _hale_back(cv, c, s, P, st):
    BL._gpa_back(cv, c, s, P, st)


def _hale_front(cv, c, s, P, st):
    BL._gpa_front(cv, c, s, P, dict(st, headphones=False))


# ----------------------------------------------------------------- classmates' hair (borrowed from the earlier films)
def _ex_hair(style, female):
    if style == "braids":
        return TC._ivy_hair_back, TC._ivy_hair_front
    if style == "puff":
        return SS._puff_back, SS._puff_front
    if style == "bob":
        return SS._bob_back, SS._bob_front
    if style == "pony":
        return R._iris_hair_back, N._mia_hair_front
    if style == "long":
        return _waves_back, _waves_front
    if style == "braid1":
        return SS._braid_back, SS._braid_front
    if style == "curls":
        return SS._curls_back, SS._curls_front
    if style == "mop":
        return TC._theo_hair_back, TC._theo_hair_front
    if style == "buzz":
        return _buzz_back, _buzz_front
    return R._leo_hair_back, R._leo_hair_front


def _buzz_back(cv, c, s, P, st):
    pass


def _buzz_front(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 13
    _sp(cv, c, s, [(-54 + dx * 0.4, -10), (-58 + dx * 0.5, -52), (-40 + dx * 0.8, -90), (dx, -100),
                   (40 + dx * 0.9, -90), (58 + dx * 0.5, -52), (54 + dx * 0.3, -10), (50 + dx * 0.5, -40),
                   (dx, -64), (-50 + dx * 0.5, -40)], fill(P["hair"], 0.92), 0.45)
    for i in range(40):
        x = -48 + 96 * hash01(i, 3)
        y = -92 + 40 * hash01(i, 4)
        cv.drawCircle(*_P(c, s, x + dx, y), 1.1 * s, fill(P["hair_sh"], 0.5))


# ================================================================= clothes (body units: neck at y=86)
def _torso_kid(cv, c, s, P, dx, by, st, sw):
    """one torso for everyone, by P['kind']: tee, crew, vest, pinafore, hoodie,
    open (jacket or cardigan over a top; plaid), polo, gown"""
    kind = P.get("kind", "tee")
    bot = st.get("bot", 440)
    female = st.get("female", True)
    if kind == "gown":
        R._gown_torso(cv, c, s, P, dx, by, st, "iris" if female else "leo")
        return
    if kind == "vest":            # a white shirt, a sweater vest over it
        body = K._torso_shape(c, s, dx, by, bot, sw=sw)
        cv.drawPath(body, fill(P["inner"]))
        vest = K._torso_shape(c, s, dx, by + 6, bot, sw=sw * 0.84)
        cv.drawPath(vest, fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                   [P["top_hi"], P["top"], P["top_sh"]])))
        cv.drawPath(poly([_P(c, s, -40 + dx, 92 + by), _P(c, s, 40 + dx, 92 + by), _P(c, s, dx, 200 + by)]),
                    fill(P["inner"]))
        vb = skia.Path()
        vb.moveTo(*_P(c, s, -42 + dx, 92 + by))
        vb.lineTo(*_P(c, s, dx, 204 + by))
        vb.lineTo(*_P(c, s, 42 + dx, 92 + by))
        cv.drawPath(vb, stroke(P["top_sh"], 9 * s))
        for sd in (-1, 1):
            cv.drawPath(poly([_P(c, s, sd * 2 + dx, 100 + by), _P(c, s, sd * 40 + dx, 86 + by),
                              _P(c, s, sd * 30 + dx, 124 + by)]), fill("#ffffff"))
            cv.drawPath(poly([_P(c, s, sd * 2 + dx, 100 + by), _P(c, s, sd * 40 + dx, 86 + by),
                              _P(c, s, sd * 30 + dx, 124 + by)]), stroke("#d8d4cc", 1.5 * s))
        for k in range(5):            # knit lines
            cv.drawLine(*_P(c, s, -90 + dx, 260 + 34 * k), *_P(c, s, 90 + dx, 260 + 34 * k),
                        stroke(P["top_sh"], 1.4 * s, a=0.35))
        return
    body = K._torso_shape(c, s, dx, by, bot, sw=sw)
    base = P["inner"] if kind == "pinafore" else P["top"]
    base_sh = shade(base, 0.8)
    cv.drawPath(body, fill(base, shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [shade(base, 1.08), base, base_sh])))
    if P.get("stripe") and kind in ("tee", "crew"):
        cv.save()
        cv.clipPath(body, doAntiAlias=True)
        for k in range(12):
            yy = 140 + 36 * k
            cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, -200, yy), *_P(c, s, 200, yy + 14)), fill(P["stripe"], 0.92))
        cv.restore()
    if P.get("plaid"):
        cv.save()
        cv.clipPath(body, doAntiAlias=True)
        for k in range(14):
            xx = -180 + 30 * k
            cv.drawLine(*_P(c, s, xx + dx, 80), *_P(c, s, xx + dx, bot + 10), stroke(shade(base, 0.7), 7 * s, a=0.5))
            yy = 120 + 30 * k
            cv.drawLine(*_P(c, s, -200, yy), *_P(c, s, 200, yy), stroke(shade(base, 0.7), 7 * s, a=0.5))
            cv.drawLine(*_P(c, s, xx + 12 + dx, 80), *_P(c, s, xx + 12 + dx, bot + 10),
                        stroke("#f2e6c8", 1.6 * s, a=0.4))
        cv.restore()
    if kind == "pinafore":            # a red pinafore over a white tee: two straps, two buttons
        bib = spline([_P(c, s, x + dx, y) for x, y in ((-70, 210), (-74, 300), (-110 * sw, bot - 30), (-116 * sw, bot),
                                                        (0, bot + 4), (116 * sw, bot), (110 * sw, bot - 30), (74, 300),
                                                        (70, 210))], tension=0.3)
        cv.drawPath(bib, fill(P["top"], shader=lin(_P(c, s, 0, 200), _P(c, s, 0, bot), [P["top_hi"], P["top"],
                                                                                         P["top_sh"]])))
        for sd in (-1, 1):
            st_ = skia.Path()
            st_.moveTo(*_P(c, s, sd * 54 + dx, 214))
            st_.lineTo(*_P(c, s, sd * 64 + dx, 100 + by))
            cv.drawPath(st_, stroke(P["top"], 22 * s, cap="butt"))
            cv.drawCircle(*_P(c, s, sd * 50 + dx, 226), 7 * s, fill("#f6c840"))
        cv.drawPath(rrect(*_P(c, s, -30 + dx, 280), 60 * s, 44 * s, 8 * s), stroke(P["top_sh"], 3 * s))
        cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 34 * s, 12 * s), fill(P["skin_sh"]))
        return
    if kind == "open":                # a jacket / cardigan open over an inner top
        inner = poly([_P(c, s, -40 + dx, 90 + by), _P(c, s, 40 + dx, 90 + by), _P(c, s, 36 + dx, bot + 4),
                      _P(c, s, -36 + dx, bot + 4)])
        cv.drawPath(inner, fill(P["inner"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [P["inner"],
                                                                                           shade(P["inner"], 0.85)])))
        cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 32 * s, 11 * s), fill(P["skin_sh"]))
        for sd in (-1, 1):
            lp = skia.Path()
            lp.moveTo(*_P(c, s, sd * 40 + dx, 88 + by))
            lp.lineTo(*_P(c, s, sd * 30 + dx, bot + 4))
            cv.drawPath(lp, stroke(P["top_sh"], 6 * s))
            cv.drawPath(poly([_P(c, s, sd * 38 + dx, 90 + by), _P(c, s, sd * 64 + dx, 96 + by),
                              _P(c, s, sd * 44 + dx, 180)]), fill(shade(base, 0.9)))
        return
    if kind == "hoodie":              # the hood bunched behind the neck, strings, the pocket
        cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 70 * s, 24 * s), fill(shade(base, 0.72)))
        cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 36 * s, 12 * s), fill(P["skin_sh"]))
        for sd in (-1, 1):
            cv.drawLine(*_P(c, s, sd * 16 + dx, 104 + by), *_P(c, s, sd * 20 + dx, 200), stroke("#f2f0ea", 4 * s))
            cv.drawCircle(*_P(c, s, sd * 20 + dx, 204), 4 * s, fill("#d8d4cc"))
        pk = skia.Path()
        pk.moveTo(*_P(c, s, -80 + dx, bot - 20))
        pk.lineTo(*_P(c, s, -60 + dx, bot - 110))
        pk.lineTo(*_P(c, s, 60 + dx, bot - 110))
        pk.lineTo(*_P(c, s, 80 + dx, bot - 20))
        cv.drawPath(pk, stroke(base_sh, 3 * s))
        return
    # tee, crew, polo
    if kind == "crew":
        cv.drawPath(ellipse(*_P(c, s, dx, 96 + by), 42 * s, 15 * s), fill(base_sh))
    cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 33 * s, 10.5 * s), fill(P["skin_sh"]))
    if kind == "polo":
        for sd in (-1, 1):
            cv.drawPath(poly([_P(c, s, sd * 4 + dx, 98 + by), _P(c, s, sd * 42 + dx, 86 + by),
                              _P(c, s, sd * 34 + dx, 126 + by)]), fill(shade(base, 1.1)))
        cv.drawLine(*_P(c, s, dx, 100 + by), *_P(c, s, dx, 170), stroke(base_sh, 3 * s))
        for k in range(2):
            cv.drawCircle(*_P(c, s, dx + 6, 124 + 30 * k), 3.6 * s, fill("#f2f0ea"))
    mo = P.get("motif")
    if mo == "heart":
        R.heart(cv, *_P(c, s, dx, 230), 0.32 * s, col="#ffffff")
    elif mo == "star":
        SS.star(cv, *_P(c, s, dx, 230), 30 * s, "#ffffff", rot=0)
    elif mo == "dino":            # a little green dinosaur, printed
        with Xf(cv, *_P(c, s, dx, 234), s=s):
            col = "#2a6a2a"
            cv.drawPath(ellipse(0, 0, 34, 20), fill(col))
            cv.drawPath(spline([(20, -6), (36, -34), (48, -40), (54, -30), (40, -22), (30, 4)], closed=True), fill(col))
            cv.drawPath(poly([(-30, -4), (-62, 10), (-30, 10)]), fill(col))
            for k in range(4):
                cv.drawPath(poly([(-20 + 12 * k, -16), (-14 + 12 * k, -30), (-8 + 12 * k, -16)]), fill("#f6c840"))
            for sd in (-14, 14):
                cv.drawRect(skia.Rect.MakeXYWH(sd - 5, 14, 10, 16), fill(col))
            cv.drawCircle(46, -34, 2.4, fill("#ffffff"))


def _torso_hale(cv, c, s, P, dx, by, st, sw):
    """a shirt, a brown tweed vest, a red bow tie, the camera strap round his neck"""
    bot = st.get("bot", 440)
    body = K._torso_shape(c, s, dx, by, bot, sw=sw)
    cv.drawPath(body, fill(P["shirt"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [P["shirt"], P["shirt_sh"]])))
    vest = spline([_P(c, s, x + dx, y) for x, y in ((-36, 96 + by), (-96 * sw, 120 + by), (-112 * sw, 200),
                                                     (-114 * sw, bot), (114 * sw, bot), (112 * sw, 200),
                                                     (96 * sw, 120 + by), (36, 96 + by), (0, 250))], tension=0.25)
    cv.drawPath(vest, fill(P["vest"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [shade(P["vest"], 1.1),
                                                                                     P["vest"], P["vest_sh"]])))
    cv.save()
    cv.clipPath(vest, doAntiAlias=True)
    for k in range(16):           # tweed flecks
        cv.drawLine(*_P(c, s, -140 + 18 * k + dx, 100), *_P(c, s, -120 + 18 * k + dx, bot),
                    stroke(shade(P["vest"], 1.2), 1.2 * s, a=0.35))
    cv.restore()
    for k in range(4):
        cv.drawCircle(*_P(c, s, dx + 4, 280 + 40 * k), 5 * s, fill("#3a2614"))
    for sd in (-1, 1):            # the collar
        cv.drawPath(poly([_P(c, s, sd * 2 + dx, 104 + by), _P(c, s, sd * 42 + dx, 88 + by),
                          _P(c, s, sd * 30 + dx, 130 + by)]), fill(P["shirt"]))
        cv.drawPath(poly([_P(c, s, sd * 2 + dx, 104 + by), _P(c, s, sd * 42 + dx, 88 + by),
                          _P(c, s, sd * 30 + dx, 130 + by)]), stroke(P["shirt_sh"], 1.4 * s))
    bx, by2 = _P(c, s, dx, 108 + by)  # the bow tie
    for sd in (-1, 1):
        cv.drawPath(poly([(bx, by2), (bx + sd * 26 * s, by2 - 13 * s), (bx + sd * 26 * s, by2 + 13 * s)]),
                    fill(P["bow"]))
    cv.drawPath(rrect(bx - 7 * s, by2 - 8 * s, 14 * s, 16 * s, 4 * s), fill(shade(P["bow"], 0.8)))
    if st.get("strap", True):     # the camera strap
        for sd in (-1, 1):
            p = skia.Path()
            p.moveTo(*_P(c, s, sd * 58 + dx, 92 + by))
            p.cubicTo(*_P(c, s, sd * 74 + dx, 180), *_P(c, s, sd * 60 + dx, 280), *_P(c, s, sd * 40 + dx, 340))
            cv.drawPath(p, stroke("#1e1e22", 12 * s))


# ================================================================= faces: teeth, braces
def _teeth(cv, c, s, P, st, female, kind):
    """drawn over the mouth when it is open: a gap (missing front teeth) or braces"""
    op = st.get("mouth", 0.0)
    if op <= 0.05:
        return
    smile = st.get("smile", 0.0)
    mx = st.get("turn", 0.0) * 13 * 1.15
    y = 44 if female else 45
    w = 7.5 + 2.5 * smile
    lift = 2.2 * smile - 0.4
    m = skia.Path()
    m.moveTo(*_P(c, s, mx - w, y - lift))
    m.quadTo(*_P(c, s, mx, y + 1 + 0.5 * smile), *_P(c, s, mx + w, y - lift))
    m.quadTo(*_P(c, s, mx, y + 1 + 5.5 * op), *_P(c, s, mx - w, y - lift))
    m.close()
    cv.save()
    cv.clipPath(m, doAntiAlias=True)
    ty = y + 1 + 0.5 * smile - 3
    th = 2.4 + 2.2 * op
    cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, mx - w, ty), *_P(c, s, mx + w, ty + th + 2)), fill("#fbf8f2"))
    if kind == "gap2":
        cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, mx - 2.6, ty), *_P(c, s, mx + 2.6, ty + th + 2.4)), fill(P["mouth"]))
    elif kind == "gap1":
        cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, mx + 0.2, ty), *_P(c, s, mx + 2.8, ty + th + 2.4)), fill(P["mouth"]))
    elif kind == "braces":
        yy = ty + th * 0.55 + 1
        cv.drawLine(*_P(c, s, mx - w, yy), *_P(c, s, mx + w, yy), stroke("#9aa4b0", 0.9 * s))
        for k in range(-3, 4):
            cv.drawRect(skia.Rect.MakeXYWH(*_P(c, s, mx + k * 2.4 - 0.7, yy - 0.8), 1.4 * s, 1.6 * s),
                        fill("#c8d0da"))
    for k in range(-3, 4):            # the gaps between teeth
        cv.drawLine(*_P(c, s, mx + k * 2.4 + 1.2, ty + 0.4), *_P(c, s, mx + k * 2.4 + 1.2, ty + th + 1),
                    stroke("#d8d0c8", 0.35 * s))
    cv.restore()


def _grin(cv, c, s, P, st, kind):
    """a big open grin for the close-ups (st grin 0..1): the top teeth, with a
    gap (gap2: two missing front teeth, gap1: one) or braces"""
    g = clamp(st.get("grin", 0.0))
    if g <= 0.02:
        return
    mx = st.get("turn", 0.0) * 13 * 1.15
    w = 10 + 8 * g
    yc = 39 - 1.5 * g
    dep = 6 + 13 * g
    # cover the plain mouth line
    cv.drawPath(ellipse(*_P(c, s, mx, 45), 13 * s, 5 * s), fill(P["skin"]))
    m = skia.Path()
    m.moveTo(*_P(c, s, mx - w, yc))
    m.quadTo(*_P(c, s, mx, yc + 3), *_P(c, s, mx + w, yc))
    m.quadTo(*_P(c, s, mx + w * 0.7, yc + dep * 0.9), *_P(c, s, mx, yc + dep))
    m.quadTo(*_P(c, s, mx - w * 0.7, yc + dep * 0.9), *_P(c, s, mx - w, yc))
    m.close()
    cv.drawPath(m, fill(P["mouth"]))
    cv.save()
    cv.clipPath(m, doAntiAlias=True)
    cv.drawPath(ellipse(*_P(c, s, mx, yc + dep), w * 0.6 * s, dep * 0.45 * s), fill("#e0707a"))
    th = 3.2 + 3.4 * g
    top = yc + 1.0
    cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, mx - w, top - 2), *_P(c, s, mx + w, top + th)), fill("#fbf8f2"))
    tw = 3.6 + 0.8 * g
    for k in range(-4, 5):
        cv.drawLine(*_P(c, s, mx + k * tw, top - 1), *_P(c, s, mx + k * tw, top + th), stroke("#cfc6bc", 0.5 * s))
    if kind == "gap2":
        cv.drawPath(rrect(*_P(c, s, mx - tw, top - 2), 2 * tw * s, (th + 2.5) * s, 1.0 * s), fill(P["mouth"]))
    elif kind == "gap1":
        cv.drawPath(rrect(*_P(c, s, mx, top - 2), tw * s, (th + 2.5) * s, 1.0 * s), fill(P["mouth"]))
    elif kind == "braces":
        yy = top + th * 0.5
        for k in range(-4, 4):
            cv.drawPath(rrect(*_P(c, s, mx + (k + 0.5) * tw - 1.1, yy - 1.1), 2.2 * s, 2.2 * s, 0.5 * s),
                        fill("#b8c2ce"))
        cv.drawLine(*_P(c, s, mx - w, yy), *_P(c, s, mx + w, yy), stroke("#8a96a4", 0.8 * s))
        for k in range(-4, 4):
            cv.drawCircle(*_P(c, s, mx + (k + 0.5) * tw, yy), 0.5 * s, fill("#ffffff", 0.9))
    cv.restore()
    cv.drawPath(m, stroke(shade(P["mouth"], 0.9), 1.2 * s))
    for sd in (-1, 1):            # dimples at the corners
        cv.drawPath(ellipse(*_P(c, s, mx + sd * (w + 2), yc - 1), 1.4 * s, 2.4 * s), fill(P["skin_dk"], 0.35))


# ================================================================= the person
SS.CAST.update({
    "june": dict(P=JUNE, female=True, sw=0.95),
    "eli": dict(P=ELI, female=False, sw=1.04),
    "hale": dict(P=HALE, female=False, sw=1.08, age=0.85),
})
SS.CAST.setdefault("x0", dict(P=JUNE, female=True, sw=0.97))
SS.CAST.setdefault("x1", dict(P=ELI, female=False, sw=1.03))


def spec(st):
    """palette, female, (hair back, hair front), sleeves, the CAST key for the arms"""
    who = st.get("who", "june")
    age = st.get("age", 18)
    if who == "june":
        P = _mk(JUNE, **OUT_JUNE[int(age)])
        female, hair, key = True, june_hair(int(age)), "june"
    elif who == "eli":
        P = _mk(ELI, **OUT_ELI[int(age)])
        female, hair, key = False, (_eli_back, _eli_front), "eli"
    elif who == "hale":
        P = dict(HALE)
        yrs = clamp(st.get("hale_k", 1.0))       # 0: twelve years ago (greyer, younger)
        P.update(hair=mix("#8a8680", HALE["hair"], yrs), hair_sh=mix("#5a5650", HALE["hair_sh"], yrs),
                 brow=mix("#6a645c", HALE["brow"], yrs), tash=mix("#a8a49e", HALE["tash"], yrs),
                 tash_sh=mix("#7a766e", HALE["tash_sh"], yrs))
        P["kind"] = "hale"
        female, hair, key = False, (_hale_back, _hale_front), "hale"
    else:
        seed = st.get("seed", 0)
        P, female, style, out = extra_spec(seed, int(age))
        P = _mk(P, **out)
        hair = _ex_hair(style, female)
        key = "x0" if female else "x1"
    if P.get("kind") == "gown":
        P.update(top=GOWN, top_sh=GOWN_SH, top_hi=GOWN_HI)
        P.update(sleeve=GOWN, sleeve_sh=GOWN_SH)
    elif P.get("kind") != "hale":
        P.update({k: v for k, v in _shades(P["top"]).items() if k not in ("sleeve", "sleeve_sh")})
        P.setdefault("inner", "#f4f2ee")
        sl = P["inner"] if P["kind"] in ("vest", "pinafore") else P["top"]
        P.update(sleeve=sl, sleeve_sh=shade(sl, 0.8))
    if st.get("pal_over"):
        P.update(st["pal_over"])
    return P, female, hair, key


def _arms_more(cv, c, s, P, st, key, dx, by, arms):
    """whisper (a hand cupped at the mouth, toward screen right; side -1 for
    left), beckon (come here), cross (arms folded), camera (both hands up at a
    camera held to the eye)"""
    k = ease_out(clamp(st.get("k", 1.0)))
    t = st.get("t", 0.0)
    spec_ = SS.CAST[key]
    sw = spec_["sw"]
    age = spec_.get("age", 0.0)
    sl, sl_sh = P["sleeve"], P["sleeve_sh"]
    L = (-100 * sw + dx, 150 + by)
    Rr = (100 * sw + dx, 150 + by)

    def sleeve(a, e, h):
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, *h))
        cv.drawPath(p, stroke(sl_sh, 52 * s, cap="round"))
        cv.drawPath(p, stroke(sl, 44 * s, cap="round"))

    def hand_at(hd, rot, flip=False, open_k=0.3):
        PP.hand(cv, *_P(c, s, *hd), s * 0.95, rot, P, age=age, open_k=open_k, flip=flip)

    def down(sd):
        shp = L if sd < 0 else Rr
        PP._arm(cv, c, s, shp, (sd * 142 * sw + dx, 300), (sd * 132 + dx, 430), P, sl, sl_sh, sl_sh,
                hand_rot=sd * 172, open_k=0.3, flip=sd > 0, age=age)

    if arms == "whisper":
        d = st.get("side", 1)
        down(-d)
        hy = st.get("hand_y", -40)          # the hand beside the mouth (head units, roughly)
        hd = (d * lerp(130, 62, k) + dx, lerp(430, hy + 150, k))
        sleeve(Rr if d > 0 else L, (d * lerp(150, 120, k) * sw + dx, lerp(330, 290, k)), hd)
        hand_at(hd, d * lerp(172, -8, k), flip=d > 0, open_k=0.7)
        return
    if arms == "beckon":                     # come here: the right hand up, the fingers curling
        down(-1)
        cur = 0.5 + 0.5 * math.sin(t * 9)
        hd = (lerp(130, 170, k) + dx, lerp(430, 210, k))
        sleeve(Rr, (lerp(150, 200, k) * sw + dx, lerp(330, 330, k)), hd)
        hand_at(hd, lerp(170, -20, k), flip=True, open_k=lerp(0.9, 0.1, cur * k))
        return
    if arms == "cross":                      # arms folded: on purpose
        for sd in (-1, 1):
            shp = L if sd < 0 else Rr
            hd = (-sd * lerp(-130, 70, k) + dx, lerp(430, 300, k))
            sleeve(shp, (sd * 140 * sw + dx, 320), hd)
        cv.drawPath(rrect(*_P(c, s, -110 + dx, 270), 220 * s, 64 * s, 30 * s), fill(sl))
        cv.drawPath(rrect(*_P(c, s, -110 + dx, 270), 220 * s, 64 * s, 30 * s), stroke(sl_sh, 3 * s))
        for sd in (-1, 1):
            cv.drawPath(ellipse(*_P(c, s, sd * 96 + dx, 290), 22 * s, 26 * s), fill(P["skin"]))
        return
    if arms == "camera":                     # both hands on the camera's sides (st cam_hands: x, y body units)
        hx, hy = st.get("cam_hands", (74, 60))
        for sd in (-1, 1):
            shp = L if sd < 0 else Rr
            hd = (sd * hx + dx, hy)
            sleeve(shp, (sd * (hx + 22) * sw + dx, (150 + hy) / 2 + 70), hd)
            hand_at(hd, sd * st.get("cam_rot", -60), flip=sd > 0, open_k=st.get("cam_open", 0.1))
        return


def person(cv, x, y, s, st):
    """June, Eli, Mr. Hale or a classmate (who 'x', seed) from the waist up
    (bot) or with legs, at any age (6..18; a classmate's age is the class's).
    (x, y) the centre of the face, s the adult scale; st: who, age, seed,
    arms (any pose of The Secret Santa's rig), k, the face keys of
    toon_chars (turn, look, lookv, smile, mouth, brow, blush, blink,
    eyes_closed, tilt), cap (a graduation cap), bot, view ('back')"""
    who = st.get("who", "june")
    age = st.get("age", 18)
    P, female, (hb, hf), key = spec(st)
    hs_, bs_ = age_scale(age) if who != "hale" else (1.0, 1.0)
    hs, bsc = s * hs_, s * bs_
    t = st.get("t", 0.0)
    seed = st.get("seed", 0)
    st = dict(st, female=female)
    st.setdefault("blink", blink_curve(t + 3.7 * hash01(seed + len(who), 3), 2.4 + 0.8 * hash01(seed + len(who), 5)))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    out = {}
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    c = (x, y + st.get("bounce", 0.0))
    cb = (x, c[1] + 86 * hs - 86 * bsc)
    sw = SS.CAST[key]["sw"]
    if st.get("view") == "back":
        return TC._back(cv, c, cb, hs, bsc, dict(P, jacket=None), dict(st, age=20), "ivy" if female else "theo")
    if not st.get("cap"):
        hb(cv, c, hs, P, st)
    elif female and ((who == "june" and age >= 17) or who == "x"):
        _waves_back(cv, c, hs, P, st)
    cv.drawPath(rrect(*_P(c, hs, -14 + dx * 0.6, 48), 28 * hs, (cb[1] + 100 * bsc - c[1]) / hs * hs - 48 * hs,
                      12 * hs), fill(P["skin_sh"]))
    if who == "hale":
        _torso_hale(cv, cb, bsc, P, dx, by, st, sw)
    else:
        _torso_kid(cv, cb, bsc, P, dx, by, st, sw)
    if not female:
        for sd in (-1, 1):
            if sd * turn < 0.35:
                cv.drawPath(ellipse(*_P(c, hs, sd * 53 + dx * 0.2, 6), 9 * hs, 16 * hs), fill(P["skin_sh"]))
    tilt = st.get("tilt", 0.0)
    pv = _P(c, hs, dx * 0.5, 60)
    with Xf(cv, *pv, rot=tilt):
        cv.translate(-pv[0], -pv[1])
        C.head(cv, c, hs, P, st, female=female)
        if st.get("grin", 0) > 0:
            _grin(cv, c, hs, P, st, {("june", 6): "gap2", ("eli", 6): "gap1", ("june", 14): "braces"}.get(
                (who, int(age)), ""))
        elif who == "june" and age <= 6:
            _teeth(cv, c, hs, P, st, female, "gap2")
        elif who == "eli" and age <= 6:
            _teeth(cv, c, hs, P, st, female, "gap1")
        elif who == "june" and age == 14:
            _teeth(cv, c, hs, P, st, female, "braces")
        elif st.get("mouth", 0) > 0.3:
            _teeth(cv, c, hs, P, st, female, "")
        if st.get("cap"):
            if who == "june" or (who == "x" and female):
                _waves_front(cv, c, hs, P, st)
            elif who == "eli":
                _eli_front(cv, c, hs, P, st)
            elif who == "x":
                _buzz_front(cv, c, hs, P, st)
            else:
                hf(cv, c, hs, P, st)
            R.cap_on(cv, c, hs, st, tassel_col=st.get("tassel", GOLD))
        else:
            hf(cv, c, hs, P, st)
        if who == "eli" and 9 <= age <= 13:
            S._glasses(cv, c, hs, st, col="#2a2a30")
        if st.get("tear", 0.0) > 0.4:
            K.D._tear_track(cv, c, hs, st)
    arms = st.get("arms", "side")
    if arms in ("whisper", "beckon", "cross", "camera"):
        _arms_more(cv, cb, bsc, P, st, key, dx, by, arms)
    elif arms != "none":
        SS._arms(cv, cb, bsc, P, dict(st, who=key), key, dx, by, out)
    out["head"] = c
    out["hs"] = hs
    out["bsc"] = bsc
    return out


# ================================================================= the class photo (photo units: PW x PH)
PW, PH = 1200.0, 840.0
BACKDROP = {6: "#5a86c8", 7: "#4e9aa8", 8: "#7a7ab8", 9: "#5a86c8", 10: "#5f8aa0", 11: "#4e7ab8", 12: "#4f9a9a",
            13: "#7a6aa8", 14: "#6a7a98", 15: "#4a6a9a", 16: "#5a7aa8", 17: "#3e5a8a", 18: "#6a2a3a"}
# where June stands each year (row 0 back / 1 middle / 2 front, column); Eli is always the next one to
# her left (screen right).  At sixteen she picked the very end of the back row.
JUNE_AT = {6: (1, 1), 7: (2, 0), 8: (0, 4), 9: (1, 3), 10: (2, 3), 11: (0, 1), 12: (1, 2), 13: (2, 4), 14: (0, 3),
           15: (1, 4), 16: (0, 0), 17: (2, 1), 18: (1, 2)}
ROW_N = (7, 6, 6)


def row_x(row, col):
    if row == 0:
        return 150 + 150 * col
    if row == 1:
        return 225 + 150 * col
    return (130, 290, 450, 750, 910, 1070)[col]


def photo_scale(age):
    return 0.75 * lerp(1.25, 1.0, clamp((age - 6) / 12.0))


def row_faces(age):
    """the face y of the three rows (back, middle, front)"""
    s = photo_scale(age)
    hs_, bs_ = age_scale(age)
    front = 850 - s * (86 * hs_ + 354 * bs_)
    gap = 190 * hs_ * s
    return front - 2 * gap, front - gap, front


def layout(age, june_at=None):
    """every kid in the photo: dicts with x, y (face), s and their st; the
    roster is the same kids each year (classmates come and go a little)"""
    age = int(age)
    s = photo_scale(age)
    hs_, _ = age_scale(age)
    ys = row_faces(age)
    jr, jc = june_at or JUNE_AT[age]
    kids = []
    roster = [i for i in range(26) if not (i in (5, 17) and age < 9) and not (i in (11, 22) and age > 13)]
    k = 0
    for row in range(3):
        for col in range(ROW_N[row]):
            x = row_x(row, col)
            jit = (hash01(row * 11 + col, age) - 0.5) * 18 * hs_ * s
            d = dict(x=x, y=ys[row] + jit, s=s, row=row, col=col)
            if (row, col) == (jr, jc):
                d.update(who="june", y=ys[row] - 4 * s)
            elif (row, col) == (jr, jc + 1):
                tall = -12 if age < 14 else (0 if age == 14 else 20)
                d.update(who="eli", y=ys[row] - (4 + tall) * s)
            else:
                d.update(who="x", seed=roster[(k * 7 + age * 3) % len(roster)] if False else roster[k % len(roster)])
                k += 1
            kids.append(d)
    return kids


def kid_at(age, who="eli", june_at=None):
    for d in layout(age, june_at):
        if d["who"] == who:
            return d
    return None


def _kid_st(d, age, t, live, smile_k=1.0):
    who = d["who"]
    seed = d.get("seed", 0)
    h = hash01(seed * 13 + d["col"], age)
    st = dict(who=who, seed=seed, age=age, t=t if live else 1.3 + 5 * h, bot=440)
    st["smile"] = (0.55 + 0.4 * h) * smile_k
    st["mouth"] = 0.25 if h > 0.7 else 0.0
    st["turn"] = (hash01(seed, age + 3) - 0.5) * 0.3
    st["look"] = -st["turn"] * 0.8
    st["tilt"] = (hash01(seed, age + 5) - 0.5) * 8
    if not live:
        st["blink"] = 1.0 if (seed * 5 + age) % 23 == 0 else 0.0        # somebody always blinks
    if who == "june":
        st.update(smile=0.95 * smile_k, mouth=0.35, turn=0.0, look=0.0, tilt=3.0)
        if age <= 6:
            st.update(grin=0.75, mouth=0.0)
        if age == 14:
            st.update(grin=0.55, mouth=0.0)
    if who == "eli":       # the one who never looks at the camera: he looks at her
        st.update(smile=0.75 * smile_k, mouth=0.0, turn=-0.16, look=-1.0, lookv=0.1, tilt=-4.0)
        if age <= 6:
            st.update(grin=0.5)
    if age >= 18:
        st["cap"] = True
        st["tassel"] = GOLD
    return st


def backdrop(cv, age, w=PW, h=PH, seed=0):
    col = BACKDROP.get(int(age), "#5a86c8")
    cv.drawRect(skia.Rect.MakeWH(w, h), fill(col, shader=rad((w * 0.5, h * 0.42), w * 0.75,
                                                               [shade(col, 1.35), col, shade(col, 0.6)], [0, 0.5, 1])))
    for i in range(26):            # the mottled clouds of a studio backdrop
        x = w * hash01(i, seed + 1)
        y = h * hash01(i, seed + 2)
        r = 60 + 140 * hash01(i, seed + 3)
        c2 = shade(col, 1.4) if i % 2 else shade(col, 0.7)
        cv.drawPath(ellipse(x, y, r * 1.4, r), fill(c2, 0.22, blur=r * 0.5))


def letter_board(cv, x, y, s, lines, a=1.0, rot=0.0):
    """a black felt letter board on a little easel with white letters"""
    with Xf(cv, x, y, rot=rot, s=s):
        for sd in (-1, 1):
            cv.drawLine(sd * 50, 40, sd * 80, 150, stroke("#6a4a2a", 10, a=a))
        cv.drawPath(rrect(-130, -76, 260, 152, 10), fill("#8a6038", a))
        cv.drawPath(rrect(-118, -64, 236, 128, 4), fill("#1a1a1e", a))
        for k in range(16):
            cv.drawLine(-116, -60 + 8 * k, 116, -60 + 8 * k, stroke("#2a2a30", 1.2, a=0.8 * a))
        n = len(lines)
        for i, ln in enumerate(lines):
            text(cv, ln, 0, -16 + 44 * (i - (n - 1) / 2) + 16, F_XBOLD, 30 if len(ln) < 12 else 24, "#f4f2ee", a=a)


def board_lines(age):
    yr = YEAR0 + int(age) - 6
    if age >= 18:
        return ["CLASS OF", str(yr)]
    return ["MAPLE HILL", str(yr)]


def class_photo(cv, age, t=0.0, live=False, cull=None, june_at=None, smile_k=1.0, hide=(), extra=None,
                slate=True):
    """the whole school photo in photo units (0..PW, 0..PH).  live: the kids
    move (the camera's view); cull: (x0, y0, x1, y1) skip kids outside it;
    hide: whose not to draw ('june', 'eli'); extra(cv, d, st) can change a kid"""
    age = int(age)
    cv.save()
    cv.clipRect(skia.Rect.MakeWH(PW, PH))
    backdrop(cv, age, seed=age)
    for d in layout(age, june_at):
        if d["who"] in hide:
            continue
        if cull and not (cull[0] - 160 < d["x"] < cull[2] + 160 and cull[1] - 200 < d["y"] < cull[3] + 400):
            continue
        st = _kid_st(d, age, t, live, smile_k)
        if extra:
            st = extra(d, st) or st
        if st is None:
            continue
        person(cv, d["x"], d["y"], d["s"], st)
    if slate:
        letter_board(cv, 600, PH - 120, 0.62 * photo_scale(age) / 0.75 + 0.1, board_lines(age))
    # a soft vignette and a warm print tone
    cv.drawRect(skia.Rect.MakeWH(PW, PH), fill("#000", shader=rad((PW / 2, PH / 2), PW * 0.72,
                                                                  [(0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0.28)],
                                                                  [0, 0.6, 1])))
    cv.restore()


# ----------------------------------------------------------------- the prints (cached textures)
_PRINTS = {}


def print_image(age, key=None, scale=1.0, **kw):
    k = (age, key, scale)
    if k not in _PRINTS:
        surf = skia.Surface(int(PW * scale), int(PH * scale))
        c2 = surf.getCanvas()
        c2.clear(skia.Color4f(0, 0, 0, 1))
        c2.scale(scale, scale)
        class_photo(c2, age, **kw)
        _PRINTS[k] = surf.makeImageSnapshot()
    return _PRINTS[k]


BORDER = 34.0
CAPTION = 70.0


def print_frame(cv, a=1.0, shadow=1.0, caption=None, paper="#fbfaf6"):
    """the white border of a print around (0..PW, 0..PH), in photo units"""
    if shadow > 0:
        cv.drawPath(rrect(-BORDER + 10, -BORDER + 16, PW + 2 * BORDER, PH + BORDER + CAPTION, 6),
                    fill("#000", 0.35 * shadow * a, blur=18))
    cv.drawPath(rrect(-BORDER, -BORDER, PW + 2 * BORDER, PH + BORDER + CAPTION, 6), fill(paper, a))
    if caption:
        text(cv, caption, PW / 2, PH + CAPTION * 0.62, F_BOLD, 30, "#6a6a72", a=a)


def print_card(cv, x, y, w, age, rot=0.0, a=1.0, mode="cache", t=0.0, circle=0.0, circle_who="eli",
               circle_col=RED_INK, overlay=None, shadow=1.0, june_at=None, caption=True, gloss=0.0, circle_w=9.0,
               **kw):
    """a print of the class photo, its photo area centred at (x, y), w px
    wide.  mode 'cache' (a texture: cheap, for small prints) or 'vector' (drawn
    fresh: for close-ups).  circle: progress of the red pen circle round
    circle_who; overlay(cv) draws in photo units on top"""
    sc = w / PW
    with Xf(cv, x, y, rot=rot, s=sc):
        cv.translate(-PW / 2, -PH / 2)
        cap = None
        if caption:
            cap = "MAPLE HILL SCHOOL  ·  %d" % (YEAR0 + int(age) - 6)
        print_frame(cv, a=a, shadow=shadow, caption=cap)
        if mode == "cache" and june_at is None and not kw:
            img = print_image(int(age))
            paint = skia.Paint(AntiAlias=True)
            paint.setAlphaf(a)
            cv.drawImageRect(img, skia.Rect.MakeWH(PW, PH), skia.SamplingOptions(skia.FilterMode.kLinear), paint)
        else:
            if a < 1:
                cv.saveLayerAlpha(skia.Rect.MakeWH(PW, PH), int(255 * a))
            class_photo(cv, age, t=t, june_at=june_at, **kw)
            if a < 1:
                cv.restore()
        if gloss > 0:
            cv.drawRect(skia.Rect.MakeWH(PW, PH), fill("#fff", shader=lin((0, 0), (PW, PH), [
                (1, 1, 1, 0), (1, 1, 1, 0.22 * gloss), (1, 1, 1, 0)], [0.3, 0.5, 0.7])))
        if circle > 0:
            d = kid_at(int(age), circle_who, june_at)
            hs_, _ = age_scale(age)
            r = 70 * hs_ * d["s"]
            R.red_circle(cv, d["x"], d["y"] - 12 * d["s"], r * 1.25, r * 1.45, circle, w=circle_w, col=circle_col,
                         seed=int(age))
        if overlay:
            overlay(cv)


# ----------------------------------------------------------------- the last photo: just the two of them
def outdoor_bg(cv, w, h, t=0.0, blur=0.0, seed=3):
    """the school lawn on graduation day: blue sky, the old oak's leaves, the brick school"""
    cv.drawRect(skia.Rect.MakeWH(w, h), fill("#8ac4ec", shader=lin((0, 0), (0, h), ["#6aa8e0", "#bfe0f4"])))
    cv.drawRect(skia.Rect.MakeLTRB(-10, h * 0.42, w + 10, h), fill("#b8614a"))        # brick school
    for r_ in range(14):
        yy = h * 0.42 + r_ * 26
        off = 0 if r_ % 2 else 40
        for k in range(int(w / 80) + 2):
            cv.drawRect(skia.Rect.MakeXYWH(off + k * 80 - 40, yy + 2, 76, 22), fill("#c8735a", 0.7))
    for k in range(4):                  # tall windows
        x = w * (0.1 + 0.27 * k)
        cv.drawRect(skia.Rect.MakeXYWH(x, h * 0.5, w * 0.12, h * 0.3), fill("#e8e2d4"))
        cv.drawRect(skia.Rect.MakeXYWH(x + 8, h * 0.5 + 8, w * 0.12 - 16, h * 0.3 - 16), fill("#5a7a9a"))
    for i in range(60):                 # the oak's leaves over the top
        x = w * hash01(i, seed)
        y = h * 0.28 * hash01(i, seed + 1) - 20
        r = 50 + 70 * hash01(i, seed + 2)
        col = mix("#3a7a3a", "#7ab04a", hash01(i, seed + 3))
        cv.drawPath(ellipse(x + 6 * math.sin(t * 0.8 + i), y, r, r * 0.8), fill(col, 0.95))
    cv.drawRect(skia.Rect.MakeLTRB(-10, h * 0.88, w + 10, h), fill("#5a9a3a"))
    for i in range(40):                 # sun spots
        x = w * hash01(i, seed + 7)
        y = h * 0.3 * hash01(i, seed + 8)
        cv.drawCircle(x, y, 6 + 10 * hash01(i, seed + 9), fill("#fff6c8", 0.35, blur=6))


def final_photo(cv, t=0.0, live=False, june_k=1.0):
    """the last photo (photo units): June and Eli in their caps and gowns under
    the oak.  For once he looks at the camera -- she is the one looking at him"""
    cv.save()
    cv.clipRect(skia.Rect.MakeWH(PW, PH))
    outdoor_bg(cv, PW, PH, t if live else 1.0)
    tt = t if live else 1.0
    person(cv, 730, 300, 1.55, dict(who="eli", age=18, cap=True, smile=0.95, mouth=0.25, t=tt, turn=-0.08,
                                     look=0.0, tilt=-2, bot=440, arms="side"))
    person(cv, 470, 350, 1.5, dict(who="june", age=18, cap=True, smile=0.95, mouth=0.3, t=tt + 1, turn=0.35 * june_k,
                                    look=1.0 * june_k, lookv=-0.3 * june_k, tilt=8 * june_k, bot=440, arms="side",
                                    blush=0.4))
    cv.drawRect(skia.Rect.MakeWH(PW, PH), fill("#000", shader=rad((PW / 2, PH / 2), PW * 0.72,
                                                                  [(0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0.25)],
                                                                  [0, 0.6, 1])))
    cv.drawRect(skia.Rect.MakeWH(PW, PH), fill("#ffd8a0", 0.08))
    cv.restore()


def final_image():
    k = ("final", None, 1.0)
    if k not in _PRINTS:
        surf = skia.Surface(int(PW), int(PH))
        c2 = surf.getCanvas()
        final_photo(c2)
        _PRINTS[k] = surf.makeImageSnapshot()
    return _PRINTS[k]


def final_card(cv, x, y, w, rot=0.0, a=1.0, mode="cache", t=0.0, heart=0.0, shadow=1.0):
    sc = w / PW
    with Xf(cv, x, y, rot=rot, s=sc):
        cv.translate(-PW / 2, -PH / 2)
        print_frame(cv, a=a, shadow=shadow, caption="JUNE + ELI  ·  2026")
        if mode == "cache":
            paint = skia.Paint(AntiAlias=True)
            paint.setAlphaf(a)
            cv.drawImageRect(final_image(), skia.Rect.MakeWH(PW, PH), skia.SamplingOptions(skia.FilterMode.kLinear),
                             paint)
        else:
            final_photo(cv, t=t, live=True)
        if heart > 0:                   # a red pen heart round the two of them, this time
            heart_doodle(cv, 600, 420, 2.4, heart, col=RED_INK, w=10)


def heart_doodle(cv, x, y, s, k, col=PINK_INK, w=7, a=1.0, seed=0):
    """a hand-drawn heart outline, drawn on with progress k"""
    if k <= 0:
        return
    pts = []
    n = 60
    for i in range(n + 1):
        u = i / n * 2 * math.pi
        hx = 16 * math.sin(u) ** 3
        hy = -(13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u))
        wob = 1 + 0.03 * math.sin(u * 5 + seed)
        pts.append((x + hx * 10 * s * wob, y + hy * 10 * s * wob))
    m = int(len(pts) * clamp(k))
    if m < 2:
        return
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:m]:
        p.lineTo(*q)
    cv.drawPath(p, stroke(col, w, a=a, cap="round"))


# ================================================================= the wall of photos
def wall_slots(final=False):
    """(age, x, y, rot) for each print on the corkboard (world units = the screen at zoom 1)"""
    out = []
    for i, age in enumerate(AGES[:-1]):
        r, c = divmod(i, 3)
        out.append((age, 190 + 350 * c, 330 + 316 * r, (hash01(i, 5) - 0.5) * 6))
    if final:
        out.append((18, 330, 330 + 316 * 4, -2.0))
        out.append(("final", 750, 330 + 316 * 4 + 10, 3.0))
    else:
        out.append((18, 540, 330 + 316 * 4, -1.5))
    return out


SLOT_W = 300.0


def slot_of(age, final=False):
    for a, x, y, rot in wall_slots(final):
        if a == age:
            return x, y, rot
    return 540, 960, 0


def cork(cv, x0=-1600, y0=-1200, x1=2700, y1=3200, seed=0):
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#c49a64"))
    for i in range(1400):
        x = x0 + (x1 - x0) * hash01(i, seed + 1)
        y = y0 + (y1 - y0) * hash01(i, seed + 2)
        r = 2 + 6 * hash01(i, seed + 3)
        cv.drawCircle(x, y, r, fill("#8a6236" if i % 3 else "#e0bc84", 0.35))


def pin(cv, x, y, col="#d8323a", a=1.0, s=1.0):
    cv.drawPath(ellipse(x + 6 * s, y + 8 * s, 14 * s, 6 * s), fill("#000", 0.3 * a, blur=4 * s))
    cv.drawCircle(x, y, 15 * s, fill(col, a, shader=rad((x - 5 * s, y - 5 * s), 18 * s,
                                                        [shade(col, 1.4), col, shade(col, 0.7)])))
    cv.drawCircle(x - 5 * s, y - 5 * s, 4 * s, fill("#ffffff", 0.6 * a))


PIN_COLS = ["#d8323a", "#2a7ad8", "#f2c232", "#3a9a5a", "#e86aa0"]


def render_wall(Rr, st, t):
    """the corkboard with every class photo.  st: cam, circles {age: k},
    final (False | progress of the last print being pinned), dim (0..1: all but
    st hl dimmed), hl (ages), heart (the heart on the last print), fg"""
    t = st.get("tw", t)
    import toon_world as WD
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    circles = st.get("circles", {})
    fin = st.get("final", False)
    hl = st.get("hl", ())
    dim = st.get("dim", 0.0)
    with cam.layer(cv, 1.0):
        cork(cv)
        for i, (age, x, y, rot) in enumerate(wall_slots(fin is not False)):
            if age == "final":
                k = clamp(fin)
                if k <= 0:
                    continue
                yy = y - (1 - ease_out(k)) * 500
                sc = lerp(1.25, 1.0, ease_out(k))
                final_card(cv, x, yy, SLOT_W * sc, rot=rot * k, heart=st.get("heart", 0.0),
                           shadow=lerp(2.0, 1.0, k))
                if k > 0.85:
                    pin(cv, x, yy - SLOT_W * 0.36, "#e86aa0")
                continue
            a = 1.0 - (0.7 * dim if (hl and age not in hl) else 0.0)
            print_card(cv, x, y, SLOT_W, age, rot=rot, circle=circles.get(age, 0.0), circle_w=st.get("circle_w", 24))
            pin(cv, x + 4 * math.sin(i), y - SLOT_W * 0.36, PIN_COLS[i % 5])
            if a < 1:
                with Xf(cv, x, y, rot=rot):
                    cv.drawRect(skia.Rect.MakeLTRB(-SLOT_W * 0.56, -SLOT_W * 0.42, SLOT_W * 0.56, SLOT_W * 0.5),
                                fill("#1a120a", 1 - a))
        for fn in st.get("items", ()):
            fn(cv, t)
    img = to_bgr_float(s1) * (1.0 - st.get("dim_end", 0.0))   # not "darken": toon.py and R read it both ways
    return R._finish(img, st, t, cam)


# ================================================================= the shoot: the camera's view
def render_shoot(Rr, st, t):
    """the class through Mr. Hale's camera.  st: age, cam (cx, cy, zoom: photo
    units at the screen centre, px per unit), ui (viewfinder overlay 0..1),
    live (kids move), june_at, extra(d, st), hide, focus (who the focus box is
    on), scene ('class' | 'final'), flash"""
    t = st.get("tw", t)
    import toon_world as WD
    age = st.get("age", 6)
    cx, cy, z = st.get("pcam", (PW / 2, PH / 2, W / PW))
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#0c0c10"))
    cv.save()
    cv.translate(W / 2, H / 2)
    cv.scale(z, z)
    cv.translate(-cx, -cy)
    vis = (cx - W / 2 / z, cy - H / 2 / z, cx + W / 2 / z, cy + H / 2 / z)
    if st.get("scene") == "final":
        final_photo(cv, t=t, live=True, june_k=st.get("june_k", 1.0))
    else:
        class_photo(cv, age, t=t, live=st.get("live", True), cull=vis, june_at=st.get("june_at"),
                    extra=st.get("extra"), hide=st.get("hide", ()), smile_k=st.get("smile_k", 1.0))
    if st.get("ring", 0) > 0:
        d = kid_at(age, st.get("circle_who", "eli"), st.get("june_at"))
        hs_, _ = age_scale(age)
        r = 70 * hs_ * d["s"]
        R.red_circle(cv, d["x"], d["y"] - 12 * d["s"], r * 1.25, r * 1.45, st["ring"], w=st.get("circle_w", 9),
                     col=RED_INK, seed=age)
    for fn in st.get("photo_fg", ()):
        fn(cv, t)
    cv.restore()
    ui = st.get("ui", 0.0)
    if ui > 0:
        viewfinder(cv, st, t, ui, (cx, cy, z))
    img = to_bgr_float(s1)
    return R._finish(img, st, t, WD.Camera(540, 960, 1.0))


def viewfinder(cv, st, t, a, pc):
    """the camera's screen: a frame, focus brackets on a face, the settings"""
    cx, cy, z = pc
    x0, y0 = W / 2 + (0 - cx) * z, H / 2 + (0 - cy) * z
    x1, y1 = W / 2 + (PW - cx) * z, H / 2 + (PH - cy) * z
    x0, y0, x1, y1 = max(x0, 30), max(y0, 140), min(x1, W - 30), min(y1, H - 140)
    col = "#f4f6f8"
    L_ = 60
    for (px, py, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        cv.drawLine(px, py, px + sx * L_, py, stroke(col, 5, a=a))
        cv.drawLine(px, py, px, py + sy * L_, stroke(col, 5, a=a))
    for k in (1, 2):                  # thirds
        xx = x0 + (x1 - x0) * k / 3
        yy = y0 + (y1 - y0) * k / 3
        cv.drawLine(xx, y0, xx, y1, stroke(col, 1.5, a=0.3 * a))
        cv.drawLine(x0, yy, x1, yy, stroke(col, 1.5, a=0.3 * a))
    f = st.get("focus")
    if f:
        d = kid_at(st.get("age", 6), f, st.get("june_at"))
        fx, fy = W / 2 + (d["x"] - cx) * z, H / 2 + (d["y"] - cy) * z
        r = 80 * d["s"] * z
        lock = clamp((t - st.get("focus_t", -9)) / 0.3)
        r *= lerp(1.6, 1.0, ease_out(lock))
        fc = "#7ae07a" if lock >= 1 else col
        for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            px, py = fx + sx * r, fy + sy * r
            cv.drawLine(px, py, px - sx * r * 0.35, py, stroke(fc, 4, a=a))
            cv.drawLine(px, py, px, py - sy * r * 0.35, stroke(fc, 4, a=a))
    yb = y1 + 70 if y1 + 70 < H - 60 else H - 80
    text(cv, "ISO 200", 150, yb, MONO, 34, col, a=0.85 * a)
    text(cv, "1/125", 400, yb, MONO, 34, col, a=0.85 * a)
    text(cv, "F8", 600, yb, MONO, 34, col, a=0.85 * a)
    cv.drawPath(rrect(780, yb - 30, 90, 40, 6), stroke(col, 3, a=0.85 * a))
    cv.drawRect(skia.Rect.MakeXYWH(786, yb - 24, 60, 28), fill(col, 0.85 * a))
    cv.drawRect(skia.Rect.MakeXYWH(872, yb - 18, 8, 16), fill(col, 0.85 * a))
    blink = 1.0 if (t * 1.5) % 1 < 0.6 else 0.2
    cv.drawCircle(940, yb - 10, 12, fill("#ff3b3b", a * blink))


# ================================================================= backgrounds for the talk scenes
def bg_gym(cv, t=0.0, banner=True, x_off=0.0):
    """the school gym: pale wood wall panels, a bleacher, the banner, the lights"""
    cv.drawRect(skia.Rect.MakeWH(W, H), fill("#d8c49a", shader=lin((0, 0), (0, H), ["#e8d8b0", "#c4a878"])))
    for k in range(-2, 14):           # tall wall panels
        x = k * 120 + (x_off % 120)
        cv.drawLine(x, 0, x, H * 0.62, stroke("#b89a6a", 4, a=0.6))
    cv.drawRect(skia.Rect.MakeLTRB(0, H * 0.62, W, H), fill("#c8945a", shader=lin((0, H * 0.62), (0, H),
                                                                                   ["#d8a468", "#a8743e"])))
    for k in range(8):                # the floor boards and a court line
        y = H * 0.62 + k * k * 9
        cv.drawLine(0, y, W, y, stroke("#9a6a38", 2, a=0.5))
    cv.drawLine(0, H * 0.74, W, H * 0.7, stroke("#c83a3a", 8, a=0.7))
    for k in range(5):                # bleacher rows on the left
        y = H * 0.46 + k * 50
        cv.drawRect(skia.Rect.MakeLTRB(-40 + x_off, y, 360 + k * 30 + x_off, y + 18), fill("#6a7a8a"))
    if banner:
        with Xf(cv, 540 + x_off * 0.6, 300):
            cv.drawPath(rrect(-420, -70, 840, 140, 8), fill("#7a2a3a"))
            cv.drawPath(rrect(-404, -56, 808, 112, 6), stroke(GOLD, 4))
            text(cv, "CONGRATS  CLASS OF 2026", 0, 18, F_XBOLD, 56, "#f6e6b8")
    for k in range(4):                # the hall's lights
        x = 140 + 270 * k + x_off * 0.3
        cv.drawCircle(x, 70, 50, fill("#fff6d8", 0.9, blur=30))
        cv.drawCircle(x, 70, 24, fill("#ffffff"))


def bg_steps(cv, t=0.0, x_off=0.0):
    """outside the school: the brick front, the steps, the oak and a blue sky"""
    outdoor_bg(cv, W, H, t)
    for k in range(5):
        y = H * 0.82 + k * 40
        cv.drawRect(skia.Rect.MakeLTRB(-20, y, W + 20, y + 40), fill(mix("#c8c2b6", "#9a948a", k / 4)))
        cv.drawLine(-20, y, W + 20, y, stroke("#e8e2d6", 3))


def bg_hall(cv, t=0.0, x_off=0.0):
    """a school corridor: a row of lockers"""
    cv.drawRect(skia.Rect.MakeWH(W, H), fill("#e8e4d8"))
    for k in range(-1, 10):
        x = k * 130 + (x_off % 130)
        cv.drawRect(skia.Rect.MakeLTRB(x + 4, 380, x + 126, 1500), fill("#3a6aa8"))
        for j in range(4):
            cv.drawLine(x + 30, 440 + 16 * j, x + 100, 440 + 16 * j, stroke("#22487a", 5))
        cv.drawRect(skia.Rect.MakeLTRB(x + 100, 900, x + 112, 960), fill("#c8ccd4"))
    cv.drawRect(skia.Rect.MakeLTRB(0, 1500, W, H), fill("#b8b0a0"))


def bg_backdrop(cv, t=0.0, x_off=0.0, age=16):
    with Xf(cv, 0, 0, s=max(W / PW, H / PH)):
        backdrop(cv, age, seed=age)


BGS = {"gym": bg_gym, "steps": bg_steps, "hall": bg_hall, "backdrop": bg_backdrop}


def big_camera(cv, x, y, s, a=1.0, flash=0.0, tripod=True, rot=0.0):
    """Mr. Hale's camera on its tripod, the lens toward us, a flash on top"""
    with Xf(cv, x, y, rot=rot, s=s):
        if tripod:
            for sd in (-1, 0, 1):
                cv.drawLine(0, 120, sd * 240, 900, stroke("#2a2a2e", 18, a=a))
            cv.drawRect(skia.Rect.MakeXYWH(-30, 90, 60, 60), fill("#2a2a2e", a))
        cv.drawPath(rrect(-210, -110, 420, 220, 30), fill("#1c1c20", a))
        cv.drawPath(rrect(-210, -110, 420, 60, 24), fill("#2c2c32", a))
        cv.drawPath(rrect(-196, -40, 70, 140, 14), fill("#3a3a40", a))
        for k in range(6):
            cv.drawLine(-190, -26 + 20 * k, -134, -26 + 20 * k, stroke("#26262a", 4, a=a))
        cv.drawCircle(0, 20, 118, fill("#2e2e34", a))
        cv.drawCircle(0, 20, 96, fill("#0e0e12", a))
        cv.drawCircle(0, 20, 70, fill("#1a2a4a", a, shader=rad((-20, 0), 90, ["#4a6a9a", "#1a2a4a", "#06080e"])))
        cv.drawCircle(-24, -6, 18, fill("#ffffff", 0.45 * a))
        cv.drawCircle(18, 40, 7, fill("#ffffff", 0.25 * a))
        cv.drawPath(rrect(-80, -200, 160, 90, 12), fill("#2a2a2e", a))           # the flash unit
        cv.drawPath(rrect(-70, -192, 140, 70, 8), fill(mix("#d8dce4", "#ffffff", flash), a))
        if flash > 0:
            cv.drawCircle(0, -158, 260 + 400 * flash, fill("#ffffff", 0.7 * flash, blur=60))
        cv.drawCircle(150, -80, 16, fill("#c8323a", a))


def render_talk(Rr, st, t):
    """people in front of a soft background.  st: bg ('gym' | 'steps' | 'hall'),
    bg_blur, people [dict: x, y, s, plus person keys], items (fn(cv, t), drawn
    before the people), fg (after), cam"""
    t = st.get("tw", t)
    import toon_world as WD
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    BGS[st.get("bg", "gym")](cv, t, x_off=st.get("bg_x", 0.0))
    img = to_bgr_float(s1)
    bl = st.get("bg_blur", 9.0)
    if bl > 0.5:
        img = cv2.GaussianBlur(img, (0, 0), bl)
    from toon import over_premul
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.0):
        for fn in st.get("items", ()):
            fn(c2, t)
        for p_ in st.get("people", ()):
            q = dict(p_, t=t + p_.get("t_off", 0.0))
            person(c2, q["x"], q["y"], q["s"], q)
        for fn in st.get("fg", ()):
            fn(c2, t)
    img = over_premul(img, to_bgra_float(s2))
    return R._finish(img, st, t, cam)


# ================================================================= the table: a print, close
def wood(cv, x0=-1500, y0=-1500, x1=2600, y1=3400):
    R.wood_bg(cv, col="#b98a58", seed=2) if False else None
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#a8784a"))
    for i in range(120):
        y = y0 + (y1 - y0) * i / 120
        cv.drawLine(x0, y + 6 * math.sin(i * 1.7), x1, y + 6 * math.sin(i * 1.7 + 2),
                    stroke("#8a5a30" if i % 3 else "#c09060", 3 + 4 * hash01(i, 3), a=0.35))


def render_table(Rr, st, t):
    """a print (or a pile of them) on a wooden table.  st: cam, prints [dict:
    age, x, y, w, rot, mode, circle, overlay...], items (fn(cv, t)), fg"""
    t = st.get("tw", t)
    import toon_world as WD
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        wood(cv)
        cv.drawRect(skia.Rect.MakeLTRB(-1500, -1500, 2600, 3400), fill("#ffe2b0", shader=rad(
            (540, 700), 1400, [(1, 0.9, 0.7, 0.18), (0, 0, 0, 0), (0, 0, 0, 0.35)], [0, 0.6, 1])))
        for pr in st.get("prints", ()):
            pr = dict(pr)
            if pr.get("age") == "final":
                final_card(cv, pr["x"], pr["y"], pr["w"], rot=pr.get("rot", 0.0), mode=pr.get("mode", "cache"), t=t,
                           heart=pr.get("heart", 0.0))
                continue
            print_card(cv, pr.pop("x"), pr.pop("y"), pr.pop("w"), pr.pop("age"), t=t, **pr)
        for fn in st.get("items", ()):
            fn(cv, t)
    img = to_bgr_float(s1)
    return R._finish(img, st, t, cam)


# ================================================================= props
def envelope(cv, x, y, s, open_k=0.0, a=1.0, rot=0.0, label="MAPLE HILL SCHOOL\nCLASS PHOTO 2022", part="all"):
    """the photo envelope: kraft paper, the school's label, the flap (open_k).
    part 'back' (the inside and the open flap), 'front' (the pocket), 'all'"""
    with Xf(cv, x, y, rot=rot, s=s):
        w, h = 760, 560
        fl = lerp(1.0, -1.0, ease_io(open_k))
        if part in ("back", "all"):
            cv.drawPath(rrect(-w / 2 + 10, -h / 2 + 16, w, h, 10), fill("#000", 0.35 * a, blur=16))
            cv.drawPath(rrect(-w / 2, -h / 2, w, h, 8), fill("#b8945e", a))
            if fl < 0:
                cv.drawPath(poly([(-w / 2, -h / 2), (w / 2, -h / 2), (0, -h / 2 + 220 * fl)]), fill("#c8a46a", a))
        if part in ("front", "all"):
            cv.drawPath(poly([(-w / 2, -h / 2 + 60), (0, -h / 2 + 200), (w / 2, -h / 2 + 60), (w / 2, h / 2),
                              (-w / 2, h / 2)]), fill("#d8b47a", a))
            cv.drawPath(rrect(-240, -20, 480, 150, 6), fill("#fbf6ea", a))
            for i, ln in enumerate(label.split("\n")):
                text(cv, ln, 0, 30 + 52 * i, F_BOLD, 34, "#3a3a44", a=a)
            cv.drawPath(rrect(-w / 2 + 30, h / 2 - 80, 160, 50, 4), stroke("#a8844a", 3, a=a))
            text(cv, "PROOF", -w / 2 + 110, h / 2 - 44, F_XBOLD, 28, "#a8844a", a=a)
            if fl > 0:
                cv.drawPath(poly([(-w / 2, -h / 2), (w / 2, -h / 2), (0, -h / 2 + 220 * fl)]), fill("#c8a066", a))


def gel_pen(cv, x, y, s, rot=-35.0, col=PINK_INK, a=1.0):
    """a pink gel pen, its tip at (x, y)"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(poly([(0, 0), (-7, -24), (7, -24)]), fill("#c8c8cc", a))
        cv.drawCircle(0, -2, 3, fill(col, a))
        cv.drawPath(rrect(-11, -250, 22, 228, 8), fill("#f4f2f6", a))
        cv.drawPath(rrect(-11, -250, 22, 228, 8), stroke("#c8c4cc", 2, a=a))
        cv.drawPath(rrect(-8, -220, 16, 150, 5), fill(col, 0.6 * a))
        cv.drawPath(rrect(-13, -270, 26, 50, 8), fill(col, a))
        cv.drawLine(14, -262, 14, -150, stroke(col, 5, a=a))


def hand_text(cv, s_, x, y, size, col=PINK_INK, k=1.0, a=1.0, font=None, rot=0.0, align="center"):
    """handwriting that writes itself on (k: share of the letters)"""
    n = max(0, int(round(len(s_) * clamp(k))))
    if n <= 0:
        return
    with Xf(cv, x, y, rot=rot):
        text(cv, s_[:n], 0, 0, font or TEEN_HAND, size, col, a=a, align=align)


def render_grid(Rr, st, t):
    """four class photos side by side, cropped on June and Eli.  st: ages
    (4), zoom, circle (k), labels (k), left (k: the MY LEFT arrows)"""
    t = st.get("tw", t)
    import toon_world as WD
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#14141a"))
    ages = st.get("ages", (7, 8, 9, 10))
    z = st.get("zoom", 1.7)
    gap = 14
    pw, ph = (W - 3 * gap) / 2, (H - 3 * gap) / 2
    for i, age in enumerate(ages):
        r, c = divmod(i, 2)
        x0, y0 = gap + c * (pw + gap), gap + r * (ph + gap)
        pop = ease_out(clamp((t - st.get("t0", 0.0) - 0.12 * i) / 0.25))
        if pop <= 0:
            continue
        j, e = kid_at(age, "june"), kid_at(age, "eli")
        zz = z * lerp(1.15, 1.0, pop)
        cx, cy = (j["x"] + e["x"]) / 2, (j["y"] + e["y"]) / 2 + 110
        cx = min(max(cx, pw / 2 / zz), PW - pw / 2 / zz)
        cy = min(max(cy, ph / 2 / zz), PH - ph / 2 / zz)
        cv.save()
        cv.clipRect(skia.Rect.MakeXYWH(x0, y0, pw, ph))
        cv.translate(x0 + pw / 2, y0 + ph / 2)
        cv.scale(zz, zz)
        cv.translate(-cx, -cy)
        vis = (cx - pw / 2 / zz, cy - ph / 2 / zz, cx + pw / 2 / zz, cy + ph / 2 / zz)
        cv.drawRect(skia.Rect.MakeLTRB(-2000, -2000, 4000, 4000), fill("#fbfaf6"))
        class_photo(cv, age, cull=vis, t=t)
        ck = clamp((t - st.get("circle_t", 1e9) - 0.1 * i) / 0.4)
        if ck > 0:
            hs_, _ = age_scale(age)
            rr = 70 * hs_ * e["s"]
            R.red_circle(cv, e["x"], e["y"] - 12 * e["s"], rr * 1.25, rr * 1.45, ck, w=7, col=RED_INK, seed=age)
        lk = clamp((t - st.get("left_t", 1e9) - 0.08 * i) / 0.3)
        if lk > 0:                     # the arrow from her to him: "my left"
            ax0, ax1 = j["x"] + 20, e["x"] - 20
            ay = j["y"] + 210 * j["s"]
            ax = lerp(ax0, ax1, ease_out(lk))
            cv.drawLine(ax0, ay, ax, ay, stroke("#ffe14a", 7, cap="round"))
            cv.drawPath(poly([(ax + 18, ay), (ax - 6, ay - 14), (ax - 6, ay + 14)]), fill("#ffe14a"))
        cv.restore()
        cv.drawPath(rrect(x0 + 18, y0 + 18, 150, 70, 35), fill("#0a0c18", 0.75 * pop))
        text(cv, "AGE %d" % age, x0 + 93, y0 + 66, F_XBOLD, 34, "#ffe8b0", a=pop)
    img = to_bgr_float(s1)
    return R._finish(img, st, t, WD.Camera(540, 960, 1.0))
