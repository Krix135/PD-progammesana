"""Sets, characters and props for "The Last Train on New Year's Eve" (2D,
vector, fully procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands, legs, the office rig of The Secret Santa,
the train of The Umbrella Girl and the night bus of The Last Bus).  New here:

  people    Lena (27, the narrator), straight from a party: dark wavy hair to
            the shoulders with a gold clip, a long black coat, a gold sequin top,
            gold hoops.  Theo (28): messy sandy hair, round glasses, a forest
            green duffle coat with toggles, a mustard and navy striped scarf, a
            paper bag of clementines.
  platform  render_platform(): Platform 4, an elevated outdoor platform at
            night (or on a summer day): the city skyline across the tracks,
            fireworks, the canopy, the station clock, the amber departure board,
            the bench, the stairs down from the footbridge, the vending machine,
            the last train, snow.
  close     render_close(): the reverse angle onto the bench (the platform
            behind them out of focus); the fireworks light their faces.
  street    render_street(): the bus stop under the railway arches, the two
            night buses (north and south).
  buswin    render_buswin(): her, through the window of the southbound bus.
  inserts   close-ups through render_table() of The Secret Santa: her dead
            phone, the bag of clementines, peeling one, the clock face, the
            calendar, the fruit crate, the handshake.
  fireworks burst(), show() and fw_light(): rockets, peonies, willows, rings,
            crackle, with the light they throw on the scene.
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
            "rival", "red-thread", "library-book", "time-capsule", "wrong-number", "secret-santa", "blinking-lights"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_santa as SS  # noqa: E402
from toon_santa import K, B, TC, C, D, N, PP, R, S, WN  # noqa: E402,F401
import toon_station as ST  # noqa: E402
from toon_gfx import (ADD, W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01,  # noqa
                      lerp, lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke,
                      to_bgr_float, to_bgra_float, wobble)

_P = SS._P
_mk, _sp, _hair_fill, _body = SS._mk, SS._sp, SS._hair_fill, SS._body
text = SS.text
F_XBOLD, F_BOLD = SS.F_XBOLD, SS.F_BOLD
CAVEAT, MONO = SS.CAVEAT, SS.MONO
HAND = SS.HAND_OWEN
UI, UI_B = SS.UI, SS.UI_B
GOLD, GOLD_SH, GOLD_HI = SS.GOLD, SS.GOLD_SH, SS.GOLD_HI
ORANGE, ORANGE_HI, ORANGE_SH = "#f58a1f", "#ffb850", "#c8620e"
AMBER = "#ffb02e"
snowfall = SS.snowfall

# ================================================================= people
LENA = _mk(C.MAYA, skin="#f4d6c2", skin_sh="#ddb29c", skin_dk="#c08e76", blush="#f0948c",
           hair="#2a1d1a", hair_hi="#5e463e", hair_sh="#120b0a", brow="#24160f", lash="#140a08",
           iris_top="#2a1a10", iris_bot="#7a5434", lips="#c24a56", mouth="#5a1e28",
           top="#22222a", top_sh="#131318", top_hi="#383844", sleeve="#22222a", sleeve_sh="#131318",
           pants="#1c1c22", pants_sh="#101014", shoes="#2a1e18", shoes_sh="#170f0b")
THEO = _mk(C.BOY, skin="#f2cdb4", skin_sh="#d8a88e", skin_dk="#ba8a70", blush="#ee8a80",
           hair="#9a7448", hair_hi="#c8a070", hair_sh="#5e4224", brow="#6e5030", lash="#3a2814",
           iris_top="#24382e", iris_bot="#5e8a6a", lips="#c07468", mouth="#4a2024",
           top="#2f5246", top_sh="#1e3830", top_hi="#44705e", sleeve="#2f5246", sleeve_sh="#1e3830",
           scarf="#e0a82e", scarf_sh="#b07e18", scarf2="#22305a",
           pants="#3a3a44", pants_sh="#26262e", shoes="#5a3a24", shoes_sh="#3a2414")

SS.CAST.update({
    "lena": dict(P=LENA, female=True, sw=1.0),
    "theo": dict(P=THEO, female=False, sw=1.06),
})
# summer: a white T-shirt and denim jacket for her
SS.OUTFITS[("lena", "summer")] = dict(top="#6a8ab8", top_sh="#4a6890", top_hi="#8aaad4", sleeve="#6a8ab8",
                                      sleeve_sh="#4a6890", pants="#3a4a6a", pants_sh="#2a3650",
                                      shoes="#f2f2ee", shoes_sh="#c8c8c4")


def fy_scale(fy):
    """a person's scale on the platform, by where their feet are (pseudo perspective)"""
    return 0.52 * (fy - 1000.0) / 900.0


# ----------------------------------------------------------------- hair
def _lena_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    sw = math.sin(st.get("t", 0.0) * 1.3) * 2.0
    pts = [(-60 + dx, -40), (-74 + dx, 30), (-86 + sw, 110), (-80 + sw, 160), (-50, 176), (0, 168), (50, 176),
           (80 + sw, 160), (86 + sw, 110), (74 + dx, 30), (60 + dx, -40), (dx, -104)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4),
                fill(P["hair_sh"], shader=lin(_P(c, s, 0, -90), _P(c, s, 0, 170), [P["hair"], P["hair_sh"]])))


def _lena_front(cv, c, s, P, st):
    """dark waves to the shoulders, a deep side parting, a gold clip, gold hoops"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    sw = wobble(t, 0.4, 2.4, 1.4)
    for sd in (-1, 1):              # gold hoops (under the hair)
        if sd * turn > 0.55:
            continue
        hx = sd * 54 * (1 - 0.25 * max(0.0, sd * turn)) + dx * 0.25
        sway = 2 * math.sin(t * 2.2 + sd)
        cv.drawPath(ellipse(*_P(c, s, hx + sway, 44), 9 * s, 13 * s), stroke(GOLD, 3 * s))
        cv.drawCircle(*_P(c, s, hx + sway - 3, 36), 1.6 * s, fill("#fff6c8", 0.9))
    hs = lin(_P(c, s, 0, -100), _P(c, s, 0, 0), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.45, 1])
    hp = fill(P["hair"], shader=hs)
    part = 24 + dx                  # a deep side parting (her left, our right)
    cap = [(-60 + dx * 0.4, -2), (-68 + dx * 0.5, -46), (-46 + dx * 0.8, -90), (part - 10, -104), (50 + dx * 0.9, -90),
           (66 + dx * 0.5, -46), (58 + dx * 0.3, -4), (52 + dx * 0.5, -32), (40 + dx, -54), (part + 6, -66),
           (part - 30, -60), (-30 + dx, -40), (-50 + dx * 0.5, -20)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    # the big swept side fringe, from the parting across her forehead
    fr = skia.Path()
    fr.moveTo(*_P(c, s, part, -102))
    fr.cubicTo(*_P(c, s, part - 50, -100), *_P(c, s, -66 + dx, -70), *_P(c, s, -62 + dx * 0.5, -8))
    fr.cubicTo(*_P(c, s, -50 + dx, -34), *_P(c, s, -24 + dx, -50), *_P(c, s, part - 4, -62))
    fr.close()
    cv.drawPath(fr, hp)
    for k in range(4):
        p = skia.Path()
        p.moveTo(*_P(c, s, part - 4 - 6 * k, -98))
        p.quadTo(*_P(c, s, part - 46 - 6 * k, -86 + 4 * k), *_P(c, s, -52 + dx + 4 * k, -30 + 6 * k))
        cv.drawPath(p, stroke(P["hair_sh"], 1.2 * s, a=0.45))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -34 + dx, -80))
    sh.quadTo(*_P(c, s, part - 20, -98), *_P(c, s, 40 + dx, -82))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.45, blur=1.5 * s))
    # the gold clip above her right ear (our right, the parting side)
    with Xf(cv, *_P(c, s, 46 + dx * 0.7, -70), rot=-30):
        cv.drawPath(rrect(-16 * s, -4 * s, 32 * s, 8 * s, 4 * s), fill(GOLD))
        cv.drawPath(rrect(-14 * s, -3 * s, 14 * s, 3 * s, 1.5 * s), fill(GOLD_HI, 0.9))
    for sd in (-1, 1):              # the waves to her shoulders
        far = 1 - 0.4 * max(0.0, sd * turn)
        K._wave_lock(cv, c, s, P, sd * 54 * far + dx * 0.5, sd, -30, 150, sw * 0.6, w=22)
        K._wave_lock(cv, c, s, P, sd * 62 * far + dx * 0.4, sd, -10, 128, sw * 0.4, w=15, hi_a=0.25)
    if st.get("snow", 0.0) > 0:     # flakes caught in her hair
        for i in range(10):
            x = -56 + 112 * hash01(i, 281) + dx
            y = -104 + 60 * hash01(i, 282)
            cv.drawCircle(*_P(c, s, x, y), (2 + 2 * hash01(i, 283)) * s, fill("#ffffff", 0.9 * st["snow"]))


def _theo_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-60 + dx, -30), (-64 + dx, 10), (-56, 24), (0, 28), (56, 24), (64 + dx, 10), (60 + dx, -30),
                   (dx, -112)], fill(P["hair_sh"]))


def _theo_tufts(cv, c, s, P, dx, hp):
    tufts = [(-58, -46, -150), (-44, -82, -130), (-20, -104, -100), (6, -112, -80), (30, -104, -60),
             (50, -84, -40), (60, -54, -20), (-8, -96, -120), (18, -98, -70)]
    for i, (x, y, ang) in enumerate(tufts):
        a = math.radians(ang)
        L = 13 + 6 * hash01(i, 291)
        tip = (x + dx + math.cos(a) * L, y + math.sin(a) * L)
        p = skia.Path()
        p.moveTo(*_P(c, s, x + dx - 14, y + 12))
        p.quadTo(*_P(c, s, x + dx - 10, y - 8), *_P(c, s, *tip))
        p.quadTo(*_P(c, s, x + dx + 12, y - 6), *_P(c, s, x + dx + 16, y + 12))
        p.close()
        cv.drawPath(p, hp)


def _theo_front(cv, c, s, P, st):
    """messy sandy hair pushed up and sideways, round glasses, cold pink cheeks"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hp = _hair_fill(c, s, P, -120, 10)
    for sd in (-1, 1):              # the sides
        if sd * turn > 0.6:
            continue
        _sp(cv, c, s, [(sd * 52 + dx * 0.4, -50), (sd * 62 + dx * 0.4, -30), (sd * 60 + dx * 0.4, -2),
                       (sd * 54 + dx * 0.4, 10), (sd * 50 + dx * 0.4, -24)], hp)
    cap = [(-58 + dx * 0.4, -22), (-64 + dx * 0.5, -62), (-42 + dx * 0.8, -100), (dx, -112), (44 + dx * 0.9, -100),
           (64 + dx * 0.5, -62), (58 + dx * 0.3, -22), (40 + dx * 0.5, -52), (10 + dx, -64), (-20 + dx, -58),
           (-46 + dx * 0.5, -46)]
    _sp(cv, c, s, cap, hp, 0.45)
    _theo_tufts(cv, c, s, P, dx, hp)
    # a loose lock falling over his forehead
    lk = skia.Path()
    lk.moveTo(*_P(c, s, -6 + dx, -70))
    lk.cubicTo(*_P(c, s, -26 + dx, -56), *_P(c, s, -30 + dx, -40), *_P(c, s, -22 + dx, -28))
    lk.cubicTo(*_P(c, s, -18 + dx, -42), *_P(c, s, -10 + dx, -54), *_P(c, s, 8 + dx, -66))
    lk.close()
    cv.drawPath(lk, hp)
    for i in range(18):
        x = -50 + 100 * hash01(i, 295) + dx
        y = -104 + 50 * hash01(i, 296)
        cv.drawLine(*_P(c, s, x, y), *_P(c, s, x + 5, y + 10), stroke(P["hair_hi"], 1.4 * s, a=0.45))
    S._glasses(cv, c, s, st, col="#3a2a20", big=True)
    if st.get("cold", 1.0) > 0:     # pink nose and cheeks
        cv.drawPath(ellipse(*_P(c, s, dx * 1.2, 26), 9 * s, 7 * s), fill("#f08a84", 0.35 * st.get("cold", 1.0)))
    if st.get("snow", 0.0) > 0:
        for i in range(12):
            x = -56 + 112 * hash01(i, 297) + dx
            y = -118 + 60 * hash01(i, 298)
            cv.drawCircle(*_P(c, s, x, y), (2 + 2.5 * hash01(i, 299)) * s, fill("#ffffff", 0.9 * st["snow"]))


SS.HAIR.update({"lena": (_lena_back, _lena_front), "theo": (_theo_back, _theo_front)})


# ----------------------------------------------------------------- bodies
def sequins(cv, c, s, poly_pts, t, base=GOLD, n=60, seed=0, a=1.0):
    """a sequinned panel: gold, with points of light that wink"""
    path = poly([_P(c, s, *q) for q in poly_pts])
    xs = [q[0] for q in poly_pts]
    ys = [q[1] for q in poly_pts]
    cv.drawPath(path, fill(base, a, shader=lin(_P(c, s, 0, min(ys)), _P(c, s, 0, max(ys)),
                                                [GOLD_HI, base, GOLD_SH])))
    cv.save()
    cv.clipPath(path, doAntiAlias=True)
    for i in range(n):
        x = min(xs) + (max(xs) - min(xs)) * hash01(seed, i, 1)
        y = min(ys) + (max(ys) - min(ys)) * hash01(seed, i, 2)
        cv.drawCircle(*_P(c, s, x, y), 3.2 * s, fill(GOLD_SH, 0.5 * a))
        tw = max(0.0, math.sin(t * (2 + 3 * hash01(seed, i, 3)) + 7 * hash01(seed, i, 4)))
        if tw > 0.75:
            cv.drawCircle(*_P(c, s, x, y), 2.4 * s, fill("#fffbe0", a * (tw - 0.75) * 4))
            cv.drawCircle(*_P(c, s, x, y), 9 * s, fill("#fff2b0", 0.35 * a * (tw - 0.75) * 4, blur=4 * s))
    cv.restore()


def _torso_lena(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    t = st.get("t", 0.0)
    if st.get("outfit") == "summer":
        _body(cv, c, s, P, dx, by, bot, sw * 1.04)
        cv.drawPath(poly([_P(c, s, -40 + dx, 92 + by), _P(c, s, 40 + dx, 92 + by), _P(c, s, 30 + dx, bot),
                          _P(c, s, -30 + dx, bot)]), fill("#f6f4ee"))
        for sd in (-1, 1):
            cv.drawPath(poly([_P(c, s, sd * 40 + dx, 92 + by), _P(c, s, sd * 80 + dx, 110), _P(c, s, sd * 46 + dx, 220),
                              _P(c, s, sd * 32 + dx, bot)]), fill(P["top_hi"]))
            cv.drawLine(*_P(c, s, sd * 40 + dx, 94 + by), *_P(c, s, sd * 32 + dx, bot), stroke(P["top_sh"], 2.4 * s))
        return
    _body(cv, c, s, P, dx, by, bot, sw * 1.08)
    # the gold sequin top in the open front of the coat
    sequins(cv, c, s, [(-44 + dx, 96 + by), (44 + dx, 96 + by), (34 + dx, bot), (-34 + dx, bot)], t, seed=3)
    cv.drawPath(ellipse(*_P(c, s, dx, 100 + by), 40 * s, 16 * s), fill(P["skin_sh"]))
    # a thin gold chain
    ch = skia.Path()
    ch.moveTo(*_P(c, s, -30 + dx, 96 + by))
    ch.quadTo(*_P(c, s, dx, 140 + by), *_P(c, s, 30 + dx, 96 + by))
    cv.drawPath(ch, stroke(GOLD_HI, 1.8 * s))
    cv.drawCircle(*_P(c, s, dx, 128 + by), 4 * s, fill(GOLD_HI))
    for sd in (-1, 1):              # the wide lapels of the long black coat
        cv.drawPath(poly([_P(c, s, sd * 40 + dx, 90 + by), _P(c, s, sd * 100 + dx, 112), _P(c, s, sd * 80 + dx, 176),
                          _P(c, s, sd * 92 + dx, 190), _P(c, s, sd * 36 + dx, bot)]), fill(P["top_hi"]))
        cv.drawLine(*_P(c, s, sd * 40 + dx, 92 + by), *_P(c, s, sd * 36 + dx, bot), stroke(P["top_sh"], 3 * s))
    for r in range(2):
        cv.drawCircle(*_P(c, s, 62 + dx, 330 + 60 * r), 7 * s, fill("#0c0c10"))
    if st.get("snow", 0.0) > 0:
        _snow_shoulders(cv, c, s, dx, sw, st["snow"], 201)


def _snow_shoulders(cv, c, s, dx, sw, k, seed):
    for i in range(18):
        sd = -1 if i % 2 else 1
        x = sd * (60 + 66 * hash01(i, seed)) * sw + dx
        y = 124 + 26 * hash01(i, seed + 1) + (abs(x) - 60) * 0.15
        cv.drawCircle(*_P(c, s, x, y), (2.2 + 2.4 * hash01(i, seed + 2)) * s, fill("#ffffff", 0.9 * k))


def toggle(cv, c, s, x, y, rot=0.0):
    with Xf(cv, *_P(c, s, x, y), rot=rot):
        cv.drawPath(rrect(-16 * s, -5 * s, 32 * s, 10 * s, 5 * s), fill("#c89a5a"))
        cv.drawPath(rrect(-14 * s, -4 * s, 14 * s, 3 * s, 1.5 * s), fill("#e8c48a", 0.8))
    cv.drawLine(*_P(c, s, x - 30, y), *_P(c, s, x - 14, y), stroke("#2a2018", 2.2 * s))


def _torso_theo(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    _body(cv, c, s, P, dx, by, bot, sw * 1.08)
    # the hood lying on his shoulders
    cv.drawPath(spline([_P(c, s, -110 * sw + dx, 116 + by), _P(c, s, -40 + dx, 78 + by), _P(c, s, 40 + dx, 78 + by),
                        _P(c, s, 110 * sw + dx, 116 + by), _P(c, s, 0 + dx, 150 + by)], tension=0.4),
                fill(P["top_sh"]))
    cv.drawPath(poly([_P(c, s, -28 + dx, 100 + by), _P(c, s, 28 + dx, 100 + by), _P(c, s, 18 + dx, 230),
                      _P(c, s, -18 + dx, 230)]), fill("#c8c0b0"))      # an oatmeal jumper under it
    cv.drawLine(*_P(c, s, 12 + dx, 110), *_P(c, s, 6 + dx, bot), stroke(P["top_sh"], 3 * s))
    for r in range(4):                # the toggles
        toggle(cv, c, s, 26 + dx, 230 + 56 * r, rot=-8)
    for sd in (-1, 1):                # patch pockets
        cv.drawPath(rrect(*_P(c, s, sd * 80 - 34 + dx, 330), 68 * s, 70 * s, 8 * s), stroke(P["top_sh"], 2.6 * s))
    # the striped scarf, wrapped twice, one end down his front
    sc, sc2, sc_sh = P["scarf"], P["scarf2"], P["scarf_sh"]
    end_ = poly([_P(c, s, -44 + dx, 100), _P(c, s, -8 + dx, 104), _P(c, s, -16 + dx, 300), _P(c, s, -54 + dx, 296)])
    cv.drawPath(end_, fill(sc))
    cv.save()
    cv.clipPath(end_, doAntiAlias=True)
    for k in range(9):
        y = 120 + 26 * k
        cv.drawPath(poly([_P(c, s, -70 + dx, y), _P(c, s, 10 + dx, y), _P(c, s, 10 + dx, y + 10),
                          _P(c, s, -70 + dx, y + 10)]), fill(sc2))
    cv.restore()
    for k in range(5):
        cv.drawLine(*_P(c, s, -52 + 8 * k + dx, 296), *_P(c, s, -53 + 8 * k + dx, 316), stroke(sc, 3 * s))
    band = rrect(*_P(c, s, -66 + dx, 58 + by), 132 * s, 58 * s, 26 * s)
    cv.drawPath(band, fill(sc))
    cv.save()
    cv.clipPath(band, doAntiAlias=True)
    for k in range(-6, 8):
        x = -66 + 22 * k + dx
        cv.drawPath(poly([_P(c, s, x, 58 + by), _P(c, s, x + 10, 58 + by), _P(c, s, x + 20, 116 + by),
                          _P(c, s, x + 10, 116 + by)]), fill(sc2))
    cv.restore()
    cv.drawPath(rrect(*_P(c, s, -60 + dx, 64 + by), 120 * s, 14 * s, 7 * s), fill(shade(sc, 1.15), 0.4))
    if st.get("snow", 0.0) > 0:
        _snow_shoulders(cv, c, s, dx, sw, st["snow"], 211)


SS.TORSO.update({"lena": _torso_lena, "theo": _torso_theo})


# ----------------------------------------------------------------- from behind
_orig_back = SS._back


def _back(cv, c, cb, hs, bsc, P, st, who):
    if who not in ("lena", "theo"):
        return _orig_back(cv, c, cb, hs, bsc, P, st, who)
    t = st.get("t", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    bot = st.get("bot", 440)
    col, col_sh = P["top"], P["top_sh"]
    sw = SS.CAST[who]["sw"] * 1.08
    lean = st.get("lean", 0.0)        # leaning toward the other one (+ = to screen right)
    body = K._torso_shape(cb, bsc, 0, by, bot, sw=sw)
    cv.drawPath(body, fill(col, shader=lin(_P(cb, bsc, 0, 90), _P(cb, bsc, 0, bot), [shade(col, 1.15), col_sh])))
    if who == "theo":                 # the duffle's hood
        cv.drawPath(spline([_P(cb, bsc, -90, 96), _P(cb, bsc, 0, 80), _P(cb, bsc, 90, 96), _P(cb, bsc, 70, 220),
                            _P(cb, bsc, 0, 250), _P(cb, bsc, -70, 220)], tension=0.4), fill(P["top_sh"]))
        cv.drawPath(spline([_P(cb, bsc, -60, 110), _P(cb, bsc, 0, 100), _P(cb, bsc, 60, 110), _P(cb, bsc, 40, 200),
                            _P(cb, bsc, 0, 220), _P(cb, bsc, -40, 200)], tension=0.4), fill(shade(col_sh, 0.8)))
    arm_pose = st.get("back_arms", "down")
    for q in (-1, 1):
        a_ = skia.Path()
        a_.moveTo(*_P(cb, bsc, q * 100 * sw, 150 + by))
        if arm_pose == "around" and q == st.get("around_side", 1):     # an arm round the other one
            a_.lineTo(*_P(cb, bsc, q * 200, 190))
            a_.lineTo(*_P(cb, bsc, q * 300, 200))
            hx, hy = q * 320, 200
        elif arm_pose == "up" and q == st.get("up_side", 1):           # pointing up at the sky
            a_.lineTo(*_P(cb, bsc, q * 180, 40))
            a_.lineTo(*_P(cb, bsc, q * 230, -120))
            hx, hy = q * 236, -140
        else:
            a_.lineTo(*_P(cb, bsc, q * 140 * sw, 300))
            a_.lineTo(*_P(cb, bsc, q * 120, 420))
            hx, hy = q * 120, 440
        cv.drawPath(a_, stroke(shade(col, 0.8), 52 * bsc))
        cv.drawPath(a_, stroke(col, 44 * bsc))
        cv.drawPath(ellipse(*_P(cb, bsc, hx, hy), 22 * bsc, 26 * bsc), fill(P["skin_sh"]))
    cv.drawPath(rrect(*_P(c, hs, -18, 30), 36 * hs, 60 * hs, 14 * hs), fill(P["skin_sh"]))
    if who == "theo":                 # the scarf round his neck
        cv.drawPath(rrect(*_P(c, hs, -66, 58), 132 * hs, 52 * hs, 24 * hs), fill(P["scarf"]))
        for k in range(6):
            cv.drawLine(*_P(c, hs, -56 + 22 * k, 60), *_P(c, hs, -46 + 22 * k, 108), stroke(P["scarf2"], 9 * hs))
    with Xf(cv, *_P(c, hs, 0, 40), rot=lean * 8):
        cv.translate(-_P(c, hs, 0, 40)[0], -_P(c, hs, 0, 40)[1])
        hp = _hair_fill(c, hs, P, -110, 120)
        if who == "lena":
            sw_ = math.sin(t * 1.3) * 2.5
            hair = [(-64, -40), (-74, 20), (-86 + sw_, 100), (-78 + sw_, 160), (-46, 180), (0, 172), (46, 180),
                    (78 + sw_, 160), (86 + sw_, 100), (74, 20), (64, -40), (44, -96), (0, -112), (-44, -96)]
            cv.drawPath(spline([_P(c, hs, px, py) for px, py in hair], tension=0.4), hp)
            for i in range(8):
                x0 = -64 + 18 * i
                p = skia.Path()
                p.moveTo(*_P(c, hs, x0 * 0.6, -90))
                for j in range(1, 5):
                    p.lineTo(*_P(c, hs, x0 * (0.6 + 0.1 * j) + 5 * math.sin(j * 1.7 + i), -90 + 64 * j))
                cv.drawPath(p, stroke(P["hair_sh"], 2.0 * hs, a=0.45))
            with Xf(cv, *_P(c, hs, 40, -70), rot=-30):
                cv.drawPath(rrect(-16 * hs, -4 * hs, 32 * hs, 8 * hs, 4 * hs), fill(GOLD))
            for sd in (-1, 1):
                cv.drawPath(ellipse(*_P(c, hs, sd * 58, 44), 8 * hs, 12 * hs), stroke(GOLD, 3 * hs))
        else:
            hair = [(-62, -30), (-66, 10), (-58, 30), (0, 36), (58, 30), (66, 10), (62, -30), (44, -96), (0, -112),
                    (-44, -96)]
            cv.drawPath(spline([_P(c, hs, px, py) for px, py in hair], tension=0.4), hp)
            _theo_tufts(cv, c, hs, P, 0, hp)
            for sd in (-1, 1):        # the arms of his glasses over his ears
                cv.drawPath(ellipse(*_P(c, hs, sd * 58, 6), 9 * hs, 15 * hs), fill(P["skin_sh"]))
                cv.drawLine(*_P(c, hs, sd * 60, -2), *_P(c, hs, sd * 54, 12), stroke("#3a2a20", 3 * hs))
        cv.drawPath(ellipse(*_P(c, hs, -18, -70), 28 * hs, 11 * hs), fill(P["hair_hi"], 0.3, blur=4 * hs))
    return {"head": c, "hs": hs}


SS._back = _back


# ================================================================= props
def clementine(cv, x, y, r, rot=0.0, a=1.0, leaf=True, seed=0, shadow=True):
    """a clementine, centre (x, y), radius r px"""
    with Xf(cv, x, y, rot=rot):
        if shadow:
            cv.drawPath(ellipse(r * 0.12, r * 0.9, r * 0.9, r * 0.2), fill("#000", 0.25 * a, blur=r * 0.15))
        cv.drawPath(ellipse(0, 0, r, r * 0.9), fill(ORANGE, a, shader=rad((-r * 0.35, -r * 0.35), r * 1.4,
                                                                          [ORANGE_HI, ORANGE, ORANGE_SH], [0, 0.5, 1])))
        for i in range(12):
            cv.drawCircle((hash01(seed, i, 1) - 0.5) * 1.4 * r, (hash01(seed, i, 2) - 0.5) * 1.2 * r,
                          max(0.6, r * 0.03), fill(ORANGE_SH, 0.45 * a))
        cv.drawPath(ellipse(-r * 0.34, -r * 0.38, r * 0.24, r * 0.14), fill("#ffffff", 0.35 * a, blur=r * 0.05))
        if leaf:
            cv.drawCircle(0, -r * 0.86, r * 0.1, fill("#5a7a2a", a))
            with Xf(cv, r * 0.22, -r * 0.98, rot=36):
                cv.drawPath(ellipse(0, 0, r * 0.36, r * 0.14), fill("#4f8a3a", a))
                cv.drawLine(-r * 0.3, 0, r * 0.3, 0, stroke("#3a6a2a", max(0.8, r * 0.03), a=a))


def clem_segments(cv, x, y, r, n=9, gone=0, a=1.0, rot=0.0):
    """a peeled clementine seen from above: segments, white pith lines"""
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(ellipse(r * 0.1, r * 0.2, r * 1.02, r * 0.96), fill("#000", 0.2 * a, blur=r * 0.12))
        for i in range(n - gone):
            a0 = 360.0 * i / n
            p = skia.Path()
            p.moveTo(0, 0)
            p.arcTo(skia.Rect.MakeLTRB(-r, -r * 0.94, r, r * 0.94), a0 + 2, 360.0 / n - 4, False)
            p.close()
            cv.drawPath(p, fill("#f7a43a", a, shader=rad((0, 0), r, ["#ffd08a", "#f7a43a", "#e8801a"], [0, 0.6, 1])))
            cv.drawPath(p, stroke("#fff2dc", max(0.8, r * 0.04), a=0.8 * a))
        cv.drawCircle(0, 0, r * 0.12, fill("#fff2dc", 0.9 * a))


def peel_spiral(cv, x, y, r, k=1.0, a=1.0, rot=0.0):
    """the peel coming off in one long spiral"""
    with Xf(cv, x, y, rot=rot):
        n = int(40 * k)
        pts_o, pts_i = [], []
        for i in range(n + 1):
            u = i / 40.0
            ang = u * 4.2 * math.pi
            rr = r * (0.3 + 0.9 * u)
            px, py = math.cos(ang) * rr, math.sin(ang) * rr * 0.5 + u * r * 1.6
            w = r * 0.18
            pts_o.append((px, py - w))
            pts_i.append((px, py + w))
        if n < 2:
            return
        p = skia.Path()
        p.moveTo(*pts_o[0])
        for q in pts_o[1:]:
            p.lineTo(*q)
        for q in reversed(pts_i):
            p.lineTo(*q)
        p.close()
        cv.drawPath(p, fill(ORANGE, a))
        cv.drawPath(p, stroke(ORANGE_SH, max(0.8, r * 0.03), a=0.7 * a))


def paper_bag(cv, x, y, s, n=7, a=1.0, open_k=1.0, t=0.0, seed=0):
    """a brown paper bag of clementines, (x, y) = the bottom centre, s px per unit (bag ~ 300 x 380 units)"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(ellipse(10, 4, 170, 22), fill("#000", 0.25 * a, blur=10))
        # the fruit peeking over the rim
        for i in range(n):
            u = (i + 0.5) / n
            cx = -120 + 240 * u + 10 * (hash01(seed, i) - 0.5)
            cy = -360 - 40 * math.sin(math.pi * u) * open_k - 20 * hash01(seed, i, 2)
            clementine(cv, cx, cy, 52, rot=40 * (hash01(seed, i, 3) - 0.5), a=a, leaf=hash01(seed, i, 4) < 0.5,
                       seed=seed + i, shadow=False)
        body = poly([(-150, -380), (150, -380), (162, 0), (-162, 0)])
        cv.drawPath(body, fill("#c89a62", a, shader=lin((-160, 0), (160, 0), ["#b48450", "#d8aa70", "#a87842"],
                                                         [0, 0.45, 1])))
        for k in range(3):
            cv.drawLine(-140 + 140 * k, -376, -150 + 150 * k, -4, stroke("#9a6e3e", 2.5, a=0.5 * a))
        # the crumpled, folded-down rim
        rim = poly([(-154, -380), (-100, -398), (-40, -384), (10, -400), (70, -386), (154, -396), (152, -336),
                    (-152, -340)])
        cv.drawPath(rim, fill("#d8b07a", a))
        cv.drawPath(rim, stroke("#9a6e3e", 2.5, a=0.6 * a))
        # a printed label
        cv.drawPath(rrect(-90, -250, 180, 110, 10), stroke("#7a4a22", 5, a=0.7 * a))
        text(cv, "FRESH", 0, -208, F_XBOLD, 34, "#7a4a22", a=0.8 * a)
        text(cv, "FRUIT", 0, -168, F_XBOLD, 34, "#7a4a22", a=0.8 * a)


def phone(cv, x, y, s, rot=0.0, a=1.0, state="dead", t=0.0, glow=1.0):
    """her phone, (x, y) its centre, s px per unit (phone 160 x 320 units).
    state: 'dead' (black, a red empty battery that blinks), 'off'"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-84, -164, 168, 328, 26), fill("#000", 0.35 * a, blur=10))
        cv.drawPath(rrect(-82, -162, 164, 324, 26), fill("#e8c8d0", a))       # a blush pink case
        cv.drawPath(rrect(-76, -156, 152, 312, 22), fill("#08090c", a))
        cv.drawPath(rrect(-22, -148, 44, 12, 6), fill("#000", a))
        if state == "dead":
            on = 0.5 + 0.5 * math.cos(t * 2 * math.pi * 0.9)
            bx, by_ = 0, -10
            cv.drawPath(rrect(bx - 48, by_ - 22, 90, 44, 8), stroke("#f2f2f2", 4, a=0.8 * a * glow))
            cv.drawPath(rrect(bx + 44, by_ - 10, 8, 20, 3), fill("#f2f2f2", 0.8 * a * glow))
            cv.drawPath(rrect(bx - 42, by_ - 16, 12, 32, 3), fill("#ff3b30", a * glow * (0.35 + 0.65 * on)))
            cv.drawCircle(bx - 36, by_, 40, fill("#ff3b30", 0.25 * a * glow * on, blur=16))
            text(cv, "0%", 0, 60, UI_B, 34, "#ff3b30", a=a * glow * (0.5 + 0.5 * on))
        cv.drawPath(poly([(-76, -156), (-10, -156), (-76, 20)]), fill("#ffffff", 0.06 * a))


def station_clock(cv, x, y, r, hms, a=1.0, glow=0.0, snow=0.0, two_faced=True):
    """the platform clock on its bracket: white face, black ticks, red second hand"""
    h, m, sec = hms
    cv.drawCircle(x, y + r * 0.1, r * 1.12, fill("#000", 0.45 * a, blur=r * 0.15))
    if two_faced:   # its depth: the drum seen a little from below
        cv.drawPath(ellipse(x, y + r * 0.06, r * 1.1, r * 1.1), fill("#14161a", a))
    cv.drawCircle(x, y, r * 1.1, fill("#1c1f24", a))
    cv.drawCircle(x, y, r * 1.04, fill("#5a6068", a))
    face = "#f6f3ea"
    if glow > 0:
        cv.drawCircle(x, y, r * 1.6, fill("#fff4d8", 0.18 * glow * a, blur=r * 0.3))
    cv.drawCircle(x, y, r, fill(face, a, shader=rad((x - r * 0.3, y - r * 0.3), r * 1.6, [face, shade(face, 0.84)])))
    for i in range(60):
        an = math.radians(i * 6 - 90)
        big = i % 5 == 0
        r0 = r * (0.76 if big else 0.87)
        cv.drawLine(x + math.cos(an) * r0, y + math.sin(an) * r0, x + math.cos(an) * r * 0.94, y + math.sin(an) * r * 0.94,
                    stroke("#15171b", r * (0.065 if big else 0.02), a=a, cap="butt"))

    def hand(ang, L, w, col, tail=0.0):
        an = math.radians(ang - 90)
        cv.drawLine(x - math.cos(an) * tail, y - math.sin(an) * tail, x + math.cos(an) * L, y + math.sin(an) * L,
                    stroke(col, w, a=a, cap="butt"))
    hand((h % 12 + m / 60.0) * 30, r * 0.5, r * 0.09, "#15171b", r * 0.12)
    hand((m + sec / 60.0) * 6, r * 0.8, r * 0.065, "#15171b", r * 0.14)
    sa = math.radians(sec * 6 - 90)
    hand(sec * 6, r * 0.62, r * 0.024, "#d0241f", r * 0.22)
    cv.drawCircle(x + math.cos(sa) * r * 0.62, y + math.sin(sa) * r * 0.62, r * 0.075, fill("#d0241f", a))
    cv.drawCircle(x, y, r * 0.055, fill("#d0241f", a))
    cv.drawPath(ellipse(x - r * 0.35, y - r * 0.45, r * 0.5, r * 0.24), fill("#ffffff", 0.2 * a, blur=r * 0.05))
    if snow > 0:     # a little snow on the top of the drum
        cv.drawPath(ellipse(x, y - r * 1.08, r * 0.7, r * 0.09), fill("#f2f6fc", snow * a))


def clock_time(t, start, base=(23, 41, 0), rate=1.0):
    """(h, m, s) for the station clock: base at time `start`, running at `rate` s/s"""
    tot = base[0] * 3600 + base[1] * 60 + base[2] + max(0.0, (t - start)) * rate
    tick = math.floor(tot) + ease_out(clamp((tot % 1.0) / 0.12))   # the second hand jumps, then rests
    tot = tick
    h = int(tot // 3600) % 24
    m = int((tot % 3600) // 60)
    s = tot % 60
    return (h, m, s)


def led_board(cv, x, y, rows, t, w=680, title="PLATFORM 4", a=1.0, blink=True):
    """the amber dot-matrix departure board.  rows: [(time, dest, status)];
    a status of 'DEPARTED' blinks"""
    h = 96 + 74 * len(rows)
    cv.drawPath(rrect(x - 6, y - 6, w + 12, h + 12, 14), fill("#000", 0.4 * a, blur=10))
    cv.drawPath(rrect(x, y, w, h, 12), fill("#101216", a))
    cv.drawPath(rrect(x + 10, y + 10, w - 20, h - 20, 8), fill("#140e05", a))
    fs = skia.Font(skia.Typeface.MakeFromFile(MONO), 26)
    f = skia.Font(skia.Typeface.MakeFromFile(MONO), 40)
    cv.drawString(title, x + 30, y + 56, fs, fill(AMBER, 0.7 * a))
    tw = fs.measureText("NEW YEAR'S EVE")
    cv.drawString("NEW YEAR'S EVE", x + w - 30 - tw, y + 56, fs, fill(AMBER, 0.45 * a))
    for i, row in enumerate(rows):
        tm, dest, status = row
        yy = y + 124 + i * 74
        col = AMBER
        cv.drawString(tm, x + 30, yy, f, fill(col, a))
        cv.drawString(dest, x + 190, yy, f, fill(col, a))
        on = not (blink and status in ("DEPARTED",) and math.sin(t * 2 * math.pi * 1.2) < -0.2)
        if status and on:
            sw_ = fs.measureText(status)
            cv.drawString(status, x + w - 30 - sw_, yy, fs, fill("#ff6a3a" if status == "DEPARTED" else col, a))
    for gy in range(int(h / 6)):       # the dot-matrix grain
        cv.drawLine(x + 12, y + 12 + 6 * gy, x + w - 12, y + 12 + 6 * gy, stroke("#000", 1.5, a=0.35 * a))
    cv.drawPath(rrect(x + 16, y + 16, w - 32, h - 32, 8), fill(AMBER, 0.06 * a, blur=12))
    cv.drawCircle(x + w / 2, y + h / 2, w * 0.6, fill(AMBER, 0.05 * a, blur=60))


def sign4(cv, x, y, sz=200, a=1.0, snow=0.0):
    """the hanging platform sign: a big white 4 on blue"""
    cv.drawPath(rrect(x, y, sz, sz, sz * 0.08), fill("#1d4f9a", a))
    cv.drawPath(rrect(x + sz * 0.04, y + sz * 0.04, sz * 0.92, sz * 0.92, sz * 0.06), stroke("#ffffff", sz * 0.025, a=a))
    text(cv, "4", x + sz / 2, y + sz * 0.78, F_XBOLD, sz * 0.74, "#ffffff", a=a)
    if snow > 0:
        cv.drawPath(rrect(x - 4, y - 8, sz + 8, 14, 7), fill("#f2f6fc", snow * a))


def vending(cv, x, fy, s, t, a=1.0):
    """a drinks machine, (x, fy) the bottom centre: a glowing front"""
    w, h = 600 * s, 1250 * s
    x0, y0 = x - w / 2, fy - h
    cv.drawPath(ellipse(x, fy, w * 0.7, 30 * s), fill("#000", 0.3 * a, blur=20 * s))
    cv.drawCircle(x, fy - h * 0.55, w * 1.2, fill("#cfe6ff", 0.12 * a, blur=w * 0.4))
    cv.drawPath(rrect(x0, y0, w, h, 20 * s), fill("#c8282e", a))
    cv.drawPath(rrect(x0 + 30 * s, y0 + 40 * s, w * 0.66, h * 0.62, 12 * s), fill("#e8f2ff", a))
    for r in range(5):
        for q in range(4):
            cx = x0 + 70 * s + q * 92 * s
            cy = y0 + 110 * s + r * 140 * s
            col = ["#e8402a", "#2a7ae8", "#f2c22a", "#3ab86a", "#f28a2a"][(r + q) % 5]
            cv.drawPath(rrect(cx - 26 * s, cy - 50 * s, 52 * s, 96 * s, 14 * s), fill(col, a))
            cv.drawPath(rrect(cx - 20 * s, cy - 44 * s, 12 * s, 80 * s, 6 * s), fill("#ffffff", 0.35 * a))
        cv.drawLine(x0 + 36 * s, y0 + 170 * s + r * 140 * s, x0 + 30 * s + w * 0.66, y0 + 170 * s + r * 140 * s,
                    stroke("#9aa8bc", 4 * s, a=a))
    cv.drawPath(rrect(x0 + w * 0.74, y0 + 120 * s, w * 0.18, h * 0.3, 8 * s), fill("#1a1c22", a))
    cv.drawPath(rrect(x0 + 40 * s, y0 + h * 0.74, w - 80 * s, h * 0.14, 10 * s), fill("#16181c", a))
    cv.drawPath(rrect(x0, y0, w, h, 20 * s), stroke("#7a1418", 6 * s, a=a))


def bench_back_view(cv, x, fy, s, part="back", snow=0.0, a=1.0):
    """the platform bench from behind (it faces the tracks).  part 'seat' (under
    the people) or 'back' (the backrest over their lower backs)"""
    hw = 620 * s
    seat = fy - 340 * s
    iron = "#20262c"
    if part == "seat":
        cv.drawPath(ellipse(x, fy + 6 * s, hw * 1.1, 30 * s), fill("#000", 0.25 * a, blur=16 * s))
        cv.drawRect(skia.Rect.MakeLTRB(x - hw, seat - 30 * s, x + hw, seat + 12 * s), fill("#3a4450", a))
        for sd in (-1, 1):
            cv.drawLine(x + sd * hw * 0.9, seat, x + sd * hw * 0.86, fy, stroke(iron, 26 * s, a=a))
        return
    # the perforated steel backrest
    y0, y1 = seat - 270 * s, seat - 40 * s
    back = rrect(x - hw, y0, 2 * hw, y1 - y0, 30 * s)
    cv.drawPath(back, fill("#4a5866", a, shader=lin((0, y0), (0, y1), ["#5e6e7e", "#3a4652"])))
    cv.save()
    cv.clipPath(back, doAntiAlias=True)
    for r in range(int((y1 - y0) / (36 * s))):
        for q in range(int(2 * hw / (36 * s)) + 1):
            cv.drawCircle(x - hw + 18 * s + q * 36 * s + (18 * s if r % 2 else 0), y0 + 20 * s + r * 36 * s, 7 * s,
                          fill("#1a2026", 0.6 * a))
    cv.restore()
    cv.drawPath(rrect(x - hw - 10 * s, y0 - 10 * s, 2 * hw + 20 * s, 26 * s, 13 * s), fill("#6a7a8a", a))
    if snow > 0:
        cv.drawPath(rrect(x - hw - 10 * s, y0 - 22 * s, 2 * hw + 20 * s, 22 * s, 11 * s), fill("#f2f6fc", snow * a))
    for sd in (-1, 1):
        cv.drawLine(x + sd * hw * 0.92, y0, x + sd * hw * 0.92, seat + 10 * s, stroke(iron, 22 * s, a=a))


def bench_front(cv, x, seat_y, s, part="back", snow=0.0, a=1.0):
    """the bench from the front (the reverse angle): part 'back' (behind the
    people) or 'seat' (the seat edge over their laps); seat_y = the seat line"""
    hw = 700 * s
    iron = "#20262c"
    if part == "back":
        y0, y1 = seat_y - 430 * s, seat_y - 20 * s
        back = rrect(x - hw, y0, 2 * hw, y1 - y0, 30 * s)
        cv.drawPath(back, fill("#4a5866", a, shader=lin((0, y0), (0, y1), ["#62728a", "#3a4652"])))
        cv.save()
        cv.clipPath(back, doAntiAlias=True)
        for r in range(int((y1 - y0) / (40 * s))):
            for q in range(int(2 * hw / (40 * s)) + 1):
                cv.drawCircle(x - hw + 20 * s + q * 40 * s + (20 * s if r % 2 else 0), y0 + 22 * s + r * 40 * s, 8 * s,
                              fill("#1a2026", 0.55 * a))
        cv.restore()
        cv.drawPath(rrect(x - hw - 10 * s, y0 - 12 * s, 2 * hw + 20 * s, 28 * s, 14 * s), fill("#7a8a9a", a))
        if snow > 0:
            cv.drawPath(rrect(x - hw - 10 * s, y0 - 24 * s, 2 * hw + 20 * s, 22 * s, 11 * s), fill("#f2f6fc", snow * a))
        return
    cv.drawPath(rrect(x - hw - 20 * s, seat_y - 10 * s, 2 * hw + 40 * s, 60 * s, 18 * s), fill("#5a6a7a", a))
    cv.drawPath(rrect(x - hw - 20 * s, seat_y - 10 * s, 2 * hw + 40 * s, 16 * s, 8 * s), fill("#8a9aaa", a))
    if snow > 0:
        for sd in (-1, 1):
            cv.drawPath(rrect(x + sd * (hw - 80 * s) - 90 * s, seat_y - 22 * s, 180 * s, 18 * s, 9 * s),
                        fill("#f2f6fc", snow * a))
    for sd in (-1, 1):
        cv.drawLine(x + sd * hw * 0.9, seat_y + 40 * s, x + sd * hw * 0.88, seat_y + 600 * s, stroke(iron, 30 * s, a=a))


def breath(cv, x, y, t, s=1.0, d=1, period=3.2, ph=0.0, a=1.0):
    """a puff of frosty breath from a mouth at (x, y), drifting toward d"""
    u = ((t + ph) % period) / period
    if u > 0.55:
        return
    k = u / 0.55
    for i in range(3):
        kk = clamp(k * 1.3 - i * 0.15)
        if kk <= 0:
            continue
        cx = x + d * (20 + 120 * kk) * s
        cy = y + (10 - 40 * kk) * s + 6 * i * s
        cv.drawCircle(cx, cy, (14 + 40 * kk) * s, fill("#eef4ff", 0.28 * a * (1 - kk) * (1 - 0.3 * i), blur=14 * s))


# ================================================================= arms
MY_POSES = ("bag", "bag_side", "clem_offer", "clem", "peel", "phone", "reach", "run", "cheer", "pockets", "eat")
_orig_arms = SS._arms


def _arms(cv, c, s, P, st, who, dx, by, out):
    arms = st.get("arms", "side")
    if arms not in MY_POSES:
        return _orig_arms(cv, c, s, P, st, who, dx, by, out)
    k = ease_out(clamp(st.get("k", 1.0)))
    t = st.get("t", 0.0)
    spec = SS.CAST[who]
    sw = spec["sw"]
    age = spec.get("age", 0.0)
    sl, sl_sh = P["sleeve"], P["sleeve_sh"]
    L = (-100 * sw + dx, 150 + by)
    Rr = (100 * sw + dx, 150 + by)

    def hand_at(hd, rot, flip=False, open_k=0.3):
        PP.hand(cv, *_P(c, s, *hd), s * 0.95, rot, P, age=age, open_k=open_k, flip=flip)

    def sleeve(a, e, h):
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, *h))
        cv.drawPath(p, stroke(sl_sh, 54 * s, cap="round"))
        cv.drawPath(p, stroke(sl, 46 * s, cap="round"))

    def left_down():
        sleeve(L, (-142 * sw + dx, 300), (-132 + dx, 420))
        hand_at((-132 + dx, 430), -172, open_k=0.3)

    def right_down():
        sleeve(Rr, (142 * sw + dx, 300), (132 + dx, 420))
        hand_at((132 + dx, 430), 172, flip=True, open_k=0.3)

    if arms == "bag":                  # the paper bag at his chest, both arms round it
        bb = lerp(560, 520, k)
        sleeve(L, (-150 * sw + dx, 340), (-120 + dx, bb - 120))
        sleeve(Rr, (150 * sw + dx, 340), (120 + dx, bb - 140))
        paper_bag(cv, *_P(c, s, dx + 4, bb), s * 0.62, n=st.get("n_clem", 7), seed=st.get("bag_seed", 0))
        hand_at((-124 + dx, bb - 110), 110, open_k=0.6)
        hand_at((124 + dx, bb - 130), -110, flip=True, open_k=0.6)
        return
    if arms == "bag_side":             # the bag hanging from his left hand (screen left), right arm free
        sw_ = st.get("swing", 0.0) * math.sin(2 * math.pi * st.get("ph", 0.0))
        hd = (-150 + dx + 20 * sw_, 430)
        sleeve(L, (-150 * sw + dx, 300), hd)
        paper_bag(cv, *_P(c, s, hd[0] - 10, hd[1] + 260), s * 0.5, n=6, seed=st.get("bag_seed", 0))
        hand_at(hd, -170, open_k=0.25)
        if st.get("free") == "wave":
            u = k
            hw = (lerp(132, 190, u) + dx + 14 * math.sin(t * 9) * u, lerp(430, 40, u))
            sleeve(Rr, (lerp(142, 200, u) * sw + dx, lerp(300, 220, u)), hw)
            hand_at(hw, lerp(172, 10, u) + 8 * math.sin(t * 9) * u, flip=True, open_k=0.95)
        elif st.get("free") == "shy":
            hd2 = (lerp(130, 74, k) + dx, lerp(430, -70, k) + 5 * math.sin(t * 9) * k)
            sleeve(Rr, (lerp(150, 190, k) * sw + dx, lerp(330, 180, k)), (hd2[0] + 26, hd2[1] + 40))
            hand_at(hd2, lerp(170, -40, k), flip=True, open_k=0.3)
        else:
            right_down()
        return
    if arms == "clem_offer":           # holding one clementine out to her (screen left by default)
        d = st.get("offer_dir", -1)
        off = ease_io(clamp(st.get("offer", 1.0)))
        if d < 0:
            right_down()
        else:
            left_down()
        shp = L if d < 0 else Rr
        hd = (d * lerp(130, 210, off) + dx, lerp(430, 260, off))
        sleeve(shp, (d * lerp(150, 210, off) * sw + dx, lerp(330, 300, off)), hd)
        clementine(cv, *_P(c, s, hd[0] + d * 30, hd[1] - 70), 46 * s, rot=-10, seed=5)
        hand_at(hd, d * -lerp(170, 30, off), flip=d > 0, open_k=0.85)
        return
    if arms == "clem":                 # a clementine in her right hand (screen left) at her chest
        right_down()
        hd = (lerp(-130, -60, k) + dx, lerp(430, 300, k))
        sleeve(L, (-150 * sw + dx, 340), hd)
        if st.get("peeled"):
            clem_segments(cv, *_P(c, s, hd[0] + 20, hd[1] - 50), 40 * s, gone=st.get("gone", 2))
        else:
            clementine(cv, *_P(c, s, hd[0] + 20, hd[1] - 54), 42 * s, seed=8)
        hand_at(hd, 70, open_k=0.7)
        return
    if arms == "eat":                  # a segment to the mouth
        left_down()
        u = 0.5 + 0.5 * math.sin(t * 2.4)
        hd = (lerp(80, 30, u) + dx, lerp(240, 120, u))
        sleeve(Rr, (150 * sw + dx, 340), hd)
        cv.drawPath(ellipse(*_P(c, s, hd[0] - 18, hd[1] - 46), 14 * s, 9 * s), fill("#f7a43a"))
        hand_at(hd, -30, flip=True, open_k=0.15)
        return
    if arms == "peel":                 # both hands at the chest, peeling
        cy = lerp(430, 300, k)
        wig = 4 * math.sin(t * 7)
        sleeve(L, (-150 * sw + dx, 340), (-60 + dx, cy + 10))
        sleeve(Rr, (150 * sw + dx, 340), (64 + dx + wig, cy - 10))
        pk = st.get("peel_k", 0.5)
        clementine(cv, *_P(c, s, -14 + dx, cy - 40), 44 * s, seed=9, leaf=False, shadow=False)
        peel_spiral(cv, *_P(c, s, 30 + dx + wig, cy - 30), 22 * s, k=pk, rot=-20)
        hand_at((-62 + dx, cy + 4), 70, open_k=0.6)
        hand_at((64 + dx + wig, cy - 14), -60, flip=True, open_k=0.2)
        return
    if arms == "phone":                # her phone at her chest, screen toward her
        left_down() if st.get("one_hand") else None
        py = lerp(430, 290, k)
        if not st.get("one_hand"):
            sleeve(L, (-150 * sw + dx, 340), (-50 + dx, py + 30))
            hand_at((-50 + dx, py + 26), 60, open_k=0.4)
        sleeve(Rr, (150 * sw + dx, 340), (50 + dx, py + 40))
        with Xf(cv, *_P(c, s, dx, py - 20), s=s * 0.5):
            cv.drawPath(rrect(-82, -162, 164, 324, 26), fill("#e8c8d0"))
            cv.drawPath(rrect(-82, -162, 164, 30, 14), fill("#f6dde4"))
        if st.get("screen_glow", 0.0) > 0:
            cv.drawCircle(*_P(c, s, dx, py - 140), 120 * s, fill("#ff3b30", 0.2 * st["screen_glow"], blur=30 * s))
        hand_at((54 + dx, py + 34), -60, flip=True, open_k=0.4)
        return
    if arms == "reach":                # a hand held out to the side, to shake (reach_dir +1 = screen right)
        d = st.get("reach_dir", 1)
        if d > 0:
            left_down()
        else:
            right_down()
        shp = Rr if d > 0 else L
        hd = (d * lerp(130, st.get("reach", 250), k) + dx, lerp(430, 330, k))
        sleeve(shp, (d * lerp(150, 200, k) * sw + dx, lerp(330, 330, k)), hd)
        hand_at(hd, d * lerp(172, 100, k), flip=d > 0, open_k=0.55)
        out["reach_hand"] = _P(c, s, *hd)
        return
    if arms == "run":                  # arms pumping
        ph = st.get("ph", 0.0)
        for sd, shp in ((-1, L), (1, Rr)):
            a = math.sin(2 * math.pi * ph + (0 if sd < 0 else math.pi))
            el = (sd * 150 * sw + dx + 30 * a, 300 + 20 * a)
            hd = (sd * 100 + dx + 60 * a, 260 - 60 * a)
            sleeve(shp, el, hd)
            hand_at(hd, sd * (120 - 40 * a), flip=sd > 0, open_k=0.15)
        return
    if arms == "cheer":                # both arms up
        for sd, shp in ((-1, L), (1, Rr)):
            jig = 10 * math.sin(t * 8 + sd)
            hd = (sd * lerp(130, 200, k) + dx, lerp(430, -120, k) + jig)
            sleeve(shp, (sd * lerp(150, 200, k) * sw + dx, lerp(330, 80, k)), hd)
            hand_at(hd, sd * lerp(172, 14, k), flip=sd > 0, open_k=0.9)
        return
    if arms == "pockets":              # hands in the coat pockets
        for sd, shp in ((-1, L), (1, Rr)):
            sleeve(shp, (sd * 146 * sw + dx, 300), (sd * 96 + dx, 380))
            cv.drawPath(ellipse(*_P(c, s, sd * 94 + dx, 384), 30 * s, 12 * s), fill(P["top_sh"]))
        return


SS._arms = _arms


def person(cv, x, y, s, st):
    return SS.person(cv, x, y, s, st)


# ================================================================= fireworks
FW_COLS = [("#ff4a6a", "#ffb0c0"), ("#ffd24a", "#fff2b0"), ("#4ad8ff", "#c0f4ff"), ("#b46aff", "#e8c8ff"),
           ("#6aff8a", "#d0ffd8"), ("#ffffff", "#ffe8b0"), ("#ff8a2a", "#ffd0a0")]
FW_LIFE = {"peony": 2.2, "willow": 3.4, "ring": 2.0, "crackle": 2.4, "palm": 2.8}


def burst(cv, b, t, a=1.0, scale=1.0):
    """one firework: the rocket going up, then the shell bursting.  b: t0 (burst
    time), x, y, r, col, col2, kind, n, seed"""
    u = t - b["t0"]
    x, y, r = b["x"], b["y"], b["r"] * scale
    col, col2 = b["col"], b["col2"]
    seed = b.get("seed", 0)
    kind = b.get("kind", "peony")
    life = FW_LIFE.get(kind, 2.2)
    if -0.8 < u < 0:                   # the rocket and its sparks
        q = 1 + u / 0.8
        ry = y + 900 * (1 - ease_out(q))
        rx = x + 30 * (1 - q) * (hash01(seed, 9) - 0.5)
        for i in range(8):
            v = clamp(q - i * 0.025)
            yy = y + 900 * (1 - ease_out(v))
            cv.drawCircle(rx, yy, 4.5 - 0.4 * i, fill("#ffe0a0", a * (1 - i / 8) * 0.9, blend=ADD))
        cv.drawCircle(rx, ry, 18, fill("#ffd890", 0.35 * a, blur=8, blend=ADD))
        return
    if u < 0 or u > life:
        return
    fade = (1 - u / life) ** 1.4
    if u < 0.35:                       # the flash
        f = 1 - u / 0.35
        cv.drawCircle(x, y, r * 0.7, fill(col2, 0.28 * f * a, blur=r * 0.3, blend=ADD))
        cv.drawCircle(x, y, r * 0.12, fill("#ffffff", 0.7 * f * a, blur=r * 0.05, blend=ADD))
    cv.drawCircle(x, y + 40 * u * u, r * 1.15, fill(col, 0.06 * fade * a, blur=r * 0.5, blend=ADD))
    n = b.get("n", 64)
    grav = {"willow": 170.0, "palm": 120.0}.get(kind, 80.0) * scale
    drag = {"willow": 2.2, "ring": 3.6}.get(kind, 3.0)
    tail = {"willow": 0.55, "palm": 0.35}.get(kind, 0.14)

    def pos(th, v, uu):
        d = r * v * (1 - math.exp(-drag * uu))
        return x + math.cos(th) * d, y + math.sin(th) * d * 0.92 + grav * uu * uu

    for i in range(n):
        th = 2 * math.pi * i / n + 0.2 * (hash01(seed, i, 1) - 0.5)
        v = 1.0 if kind == "ring" else 0.6 + 0.45 * hash01(seed, i, 2)
        if kind == "palm" and i % 6:
            continue
        cc = mix(col, col2, clamp(u / life * 1.6))
        if kind == "crackle" and u > 0.9:
            if hash01(seed, i, int(u * 14)) < 0.5:
                continue
            cc = "#fff6e0"
        al = a * fade * (0.7 + 0.3 * hash01(seed, i, 3))
        p0 = pos(th, v, max(0.0, u - tail))
        p1 = pos(th, v, u)
        w = (5.5 if kind in ("willow", "palm") else 4.2) * scale
        cv.drawLine(*p0, *p1, stroke(cc, w, a=al * 0.85, blend=ADD))
        cv.drawCircle(*p1, w * 0.95, fill("#ffffff", al * 0.9, blend=ADD))
        if kind == "willow":
            for j in range(3):           # glitter falling off the willow's arms
                pj = pos(th, v, max(0.0, u - 0.1 - 0.15 * j))
                cv.drawCircle(pj[0], pj[1] + 30 * j, 2.2 * scale, fill(col2, al * 0.6, blend=ADD))
    if kind == "ring":                 # a second, inner ring of another colour
        for i in range(n // 2):
            th = 2 * math.pi * i / (n // 2)
            p1 = pos(th, 0.55, u)
            cv.drawCircle(*p1, 4 * scale, fill(col2, a * fade, blend=ADD))


def show(t0, t1, seed=0, rate=2.0, xr=(-200, 1300), yr=(180, 620), rr=(220, 380), kinds=None, first=None):
    """a list of bursts between t0 and t1, about `rate` per second"""
    kinds = kinds or ["peony", "peony", "willow", "ring", "crackle", "palm"]
    out = []
    t = t0
    i = 0
    if first:
        out.append(first)
    while t < t1:
        ci = int(hash01(seed, i, 1) * len(FW_COLS))
        col, col2 = FW_COLS[ci]
        out.append(dict(t0=t, x=lerp(xr[0], xr[1], hash01(seed, i, 2)), y=lerp(yr[0], yr[1], hash01(seed, i, 3)),
                        r=lerp(rr[0], rr[1], hash01(seed, i, 4)), col=col, col2=col2,
                        kind=kinds[int(hash01(seed, i, 5) * len(kinds))], n=56 + int(24 * hash01(seed, i, 6)),
                        seed=seed * 100 + i))
        t += (0.3 + 0.9 * hash01(seed, i, 7)) / rate
        i += 1
    return out


def big_finale(t0, seed=7, x=540, y=420):
    """the midnight volley: a dozen shells at once over the whole skyline"""
    out = []
    for i in range(12):
        col, col2 = FW_COLS[i % len(FW_COLS)]
        out.append(dict(t0=t0 + 0.06 * i + 0.2 * hash01(seed, i), x=x + (i - 5.5) * 150 + 60 * hash01(seed, i, 2),
                        y=y - 120 + 300 * hash01(seed, i, 3), r=260 + 160 * hash01(seed, i, 4), col=col, col2=col2,
                        kind=["peony", "willow", "ring", "crackle"][i % 4], n=70, seed=seed * 100 + i))
    return out


def fw_light(bursts, t):
    """how much light the fireworks throw, and its colour: (k 0..1+, hex)"""
    tot = 0.0
    rr = gg = bb = 0.0
    for b in bursts:
        u = t - b["t0"]
        life = FW_LIFE.get(b.get("kind", "peony"), 2.2)
        if u < 0 or u > life:
            continue
        k = 0.25 * (1 - u / life) ** 1.5 + (0.9 * (1 - u / 0.4) if u < 0.4 else 0.0)
        k *= b["r"] / 300.0
        c = _t(b["col"])
        rr += c[0] / 255.0 * k
        gg += c[1] / 255.0 * k
        bb += c[2] / 255.0 * k
        tot += k
    if tot <= 1e-4:
        return 0.0, "#ffffff"
    col = "#%02x%02x%02x" % (int(255 * clamp(rr / tot)), int(255 * clamp(gg / tot)), int(255 * clamp(bb / tot)))
    return min(1.6, tot), col


def fireworks(cv, bursts, t, a=1.0, scale=1.0):
    for b in bursts:
        burst(cv, b, t, a=a, scale=scale)


# ================================================================= sky and city
PAL = {
    "night": dict(sky=["#03050f", "#0a1030", "#1c1a48", "#3a2450"], glow="#ff9a6a", stars=1.0,
                  sky_far="#0d1230", sky_near="#070a1c", win=0.32, win_col=("#ffd88a", "#ffe9c0", "#9ac8ff"),
                  floor0="#3a3f4a", floor1="#262a32", snow=1.0, amb=(0.72, 0.76, 0.95), lamp=1.0,
                  canopy="#0e1216", col="#24302e", col_hi="#3e4e4a", edge="#a8a49a", yellow="#e0b53a",
                  haze="#2a2a4a"),
    "summer": dict(sky=["#5aa0e8", "#8ac0f0", "#c8e0f6", "#f4e8d0"], glow="#fff2d0", stars=0.0,
                   sky_far="#a8bcd8", sky_near="#7e94b4", win=0.0, win_col=("#ffffff",), floor0="#a8a49c",
                   floor1="#8a8680", snow=0.0, amb=(1.0, 1.0, 1.0), lamp=0.0, canopy="#3a4048", col="#3a4a48",
                   col_hi="#5e706c", edge="#d8d4ca", yellow="#f2c640", haze="#e8f0f8"),
}


def sky(cv, P, t, flash=0.0, flash_col="#ffffff"):
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#000", shader=lin((0, 0), (0, H * 0.75), P["sky"])))
    if P["stars"] > 0:
        for i in range(110):
            tw = 0.6 + 0.4 * math.sin(t * (1 + hash01(i, 5)) + i)
            cv.drawCircle(W * hash01(i, 151), 1150 * hash01(i, 152), 0.9 + 1.4 * hash01(i, 153),
                          fill("#ffffff", (0.25 + 0.5 * hash01(i, 154)) * tw * P["stars"]))
    if flash > 0:
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill(flash_col, min(0.16, 0.1 * flash), blend=ADD,
                                                         shader=lin((0, 0), (0, H), [(*_t(flash_col), 0.6),
                                                                                     (*_t(flash_col), 0.0)])))


def _t(c):
    from toon_gfx import hex2t
    return tuple(int(v) for v in hex2t(c)[:3])


def skyline_far(cv, P, t, y0=1180):
    """the city across the river: towers, a mast with a red light"""
    for i in range(22):
        x = -1700 + 190 * i
        h = 260 + 420 * hash01(i, 401) ** 1.6
        wdt = 150 + 60 * hash01(i, 402)
        cv.drawRect(skia.Rect.MakeLTRB(x, y0 - h, x + wdt, y0 + 400), fill(P["sky_far"]))
        if hash01(i, 403) < 0.3:       # a stepped top
            cv.drawRect(skia.Rect.MakeLTRB(x + 30, y0 - h - 60, x + wdt - 30, y0 - h), fill(P["sky_far"]))
        if P["win"] > 0:
            for r in range(int(h / 34)):
                for q in range(int(wdt / 30)):
                    hv = hash01(i, r, q, 404)
                    if hv < P["win"]:
                        cv.drawRect(skia.Rect.MakeXYWH(x + 10 + 30 * q, y0 - h + 16 + 34 * r, 14, 18),
                                    fill(P["win_col"][int(hv * 97) % len(P["win_col"])], 0.5))
    # the TV mast
    mx = 760
    cv.drawPath(poly([(mx - 50, y0), (mx - 14, y0 - 900), (mx + 14, y0 - 900), (mx + 50, y0)]), fill(P["sky_far"]))
    cv.drawPath(ellipse(mx, y0 - 760, 70, 34), fill(P["sky_far"]))
    cv.drawLine(mx, y0 - 900, mx, y0 - 1080, stroke(P["sky_far"], 8))
    if P["win"] > 0:
        for k in range(8):
            cv.drawCircle(mx - 56 + 16 * k, y0 - 762, 4, fill("#ffe9c0", 0.7))
        on = 0.5 + 0.5 * math.sin(t * 3)
        cv.drawCircle(mx, y0 - 1084, 7, fill("#ff3a2a", 0.6 + 0.4 * on))
        cv.drawCircle(mx, y0 - 1084, 30, fill("#ff3a2a", 0.3 * on, blur=10))


def skyline_near(cv, P, t, y0=1260):
    for i in range(16):
        x = -1900 + 300 * i + 60 * hash01(i, 411)
        h = 140 + 300 * hash01(i, 412)
        wdt = 220 + 100 * hash01(i, 413)
        cv.drawRect(skia.Rect.MakeLTRB(x, y0 - h, x + wdt, y0 + 400), fill(P["sky_near"]))
        if P["snow"] > 0:
            cv.drawRect(skia.Rect.MakeLTRB(x - 4, y0 - h - 8, x + wdt + 4, y0 - h + 4), fill("#c8d4ec", 0.5))
        if hash01(i, 414) < 0.4:       # a water tank on the roof
            cv.drawRect(skia.Rect.MakeLTRB(x + 40, y0 - h - 70, x + 100, y0 - h), fill(P["sky_near"]))
            cv.drawPath(poly([(x + 34, y0 - h - 70), (x + 70, y0 - h - 100), (x + 106, y0 - h - 70)]),
                        fill(P["sky_near"]))
        if P["win"] > 0:
            for r in range(int(h / 46)):
                for q in range(int(wdt / 44)):
                    hv = hash01(i, r, q, 415)
                    if hv < P["win"] * 0.9:
                        cv.drawRect(skia.Rect.MakeXYWH(x + 14 + 44 * q, y0 - h + 20 + 46 * r, 22, 26),
                                    fill(P["win_col"][int(hv * 89) % len(P["win_col"])], 0.65))
    cv.drawRect(skia.Rect.MakeLTRB(-3000, y0 - 30, 4000, y0 + 400), fill(P["sky_near"]))


def haze(cv, P, k, col):
    """firework smoke hanging over the city, lit by the bursts"""
    for i in range(7):
        x = -300 + 260 * i + 80 * hash01(i, 421)
        y = 520 + 260 * hash01(i, 422)
        cv.drawPath(ellipse(x, y, 260 + 120 * hash01(i, 423), 90), fill(mix(P["haze"], col, 0.5), 0.25 * k, blur=50))


# ================================================================= the platform (world units, depth 1)
EDGE = 1440.0            # the platform's far edge (train side)
CANOPY_Y = -240.0        # the leading edge of our canopy
COLS_X = (-1980.0, -560.0, 1640.0, 3200.0)
COL_FY = 1760.0          # where the columns stand
CLOCK = (540.0, 330.0, 104.0)
BOARD = (-560.0, 150.0)
SIGN = (1180.0, 140.0, 190.0)
BENCH = (540.0, 1880.0)
VEND = (2280.0, 1720.0)
STAIR_TOP = (-3360.0, 300.0)
STAIR_BOT = (-2120.0, 1720.0)
N_STEPS = 16
D_FAR, D_NEAR, D_TRAIN = 0.22, 0.42, 0.78

TRAIN_PAL = dict(ST.PAL_ST["night"], stripe="#e0662a", body="#b8bec6", body_hi="#e2e6ea", body_sh="#76808a")


def stair_y(x):
    """the floor height on the stairs at x (feet line)"""
    (x0, y0), (x1, y1) = STAIR_TOP, STAIR_BOT
    if x <= x0:
        return y0
    if x >= x1:
        return y1
    u = (x - x0) / (x1 - x0)
    n = N_STEPS
    step = math.floor(u * n)
    return y0 + (y1 - y0) * min(1.0, (step + 1) / n)


def draw_stairs(cv, P, t):
    (x0, y0), (x1, y1) = STAIR_TOP, STAIR_BOT
    n = N_STEPS
    run, rise = (x1 - x0) / n, (y1 - y0) / n
    # the footbridge deck at the top, and the dark well under the stairs
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 2400, y0 - 260, x0 + 40, y0 + 10), fill("#2a3038"))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 2400, y0 + 10, x0 + 40, y0 + 60), fill("#1a1e24"))
    under = poly([(x0, y0 + 60), (x1, y1), (x1, y1 + 30), (x0 - 200, y1 + 30), (x0 - 200, y0 + 60)])
    cv.drawPath(under, fill("#2a313c" if P["snow"] else "#7a8290"))
    cv.save()
    cv.clipPath(under, doAntiAlias=True)
    for j in range(30):                # tiles on the wall under the stairs
        cv.drawLine(x0 - 200, y0 + 60 + 50 * j, x1, y0 + 60 + 50 * j, stroke("#000", 2, a=0.2))
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 120, y1 - 520, x0 + 520, y1 - 230), fill("#c8343c"))
    text(cv, "EXIT", x0 + 320, y1 - 340, F_XBOLD, 90, "#ffffff")
    cv.restore()
    # the steps (sawtooth, seen from the side) with snowy treads
    pts = [(x0, y0)]
    for i in range(n):
        pts.append((x0 + run * i, y0 + rise * (i + 1)))
        pts.append((x0 + run * (i + 1), y0 + rise * (i + 1)))
    side = poly(pts + [(x1, y1 + 60), (x0, y0 + 120)])
    cv.drawPath(side, fill("#5a6470" if P["snow"] else "#a8b0ba"))
    for i in range(n):
        tx, ty = x0 + run * i, y0 + rise * (i + 1)
        cv.drawRect(skia.Rect.MakeLTRB(tx, ty, tx + run, ty + 10), fill(P["edge"]))
        cv.drawRect(skia.Rect.MakeLTRB(tx + run - 14, ty, tx + run, ty + 8), fill(P["yellow"]))
        if P["snow"] > 0:
            cv.drawRect(skia.Rect.MakeLTRB(tx + 6, ty - 6, tx + run * 0.6, ty + 2), fill("#eef3fa", 0.8))
    # the glass balustrade and the steel handrail along the slope
    off = 280
    bal = poly([(x0, y0 - off), (x1, y1 - off), (x1, y1 + 60), (x0, y0 + 120)])
    cv.drawPath(bal, fill("#9ac0d8", 0.12))
    for k in range(9):
        u = k / 8
        px, py = lerp(x0, x1, u), lerp(y0, y1, u)
        cv.drawLine(px, py - off, px, py + 40, stroke("#2a3038", 10))
    cv.drawLine(x0 - 300, y0 - off, x1 + 60, y1 - off, stroke("#8a96a2", 16))
    cv.drawLine(x0 - 300, y0 - off - 6, x1 + 60, y1 - off - 6, stroke("#c8d2dc", 4, a=0.7))
    if P["snow"] > 0:
        cv.drawLine(x0 - 300, y0 - off - 12, x1 + 60, y1 - off - 12, stroke("#eef3fa", 6, a=0.8))
    # the sign at the top
    cv.drawPath(rrect(x0 - 260, y0 - 560, 420, 110, 12), fill("#1d4f9a"))
    text(cv, "PLATFORM 4", x0 - 50, y0 - 492, F_XBOLD, 54, "#ffffff")


def draw_far_side(cv, P, t):
    """across the tracks: the viaduct's far parapet, the catenary, the rails"""
    cv.drawRect(skia.Rect.MakeLTRB(-5000, 1190, 7000, 1262), fill("#2e343c" if P["snow"] else "#8a8e94"))
    cv.drawRect(skia.Rect.MakeLTRB(-5000, 1184, 7000, 1196), fill("#eef3fa" if P["snow"] else "#a8acb2", 0.8))
    for k in range(-6, 12):           # catenary masts and the wires
        mx = k * 1100 + 200
        cv.drawRect(skia.Rect.MakeLTRB(mx - 12, 380, mx + 12, 1262), fill("#1e242a" if P["snow"] else "#4a5058"))
        cv.drawLine(mx, 420, mx + 260, 420, stroke("#1e242a" if P["snow"] else "#4a5058", 9))
    for wy, ww in ((430, 3), (470, 2)):
        cv.drawLine(-5000, wy, 7000, wy, stroke("#0a0c10" if P["snow"] else "#3a3e44", ww))
    cv.drawRect(skia.Rect.MakeLTRB(-5000, 1262, 7000, 1460), fill("#16181c" if P["snow"] else "#5a5650"))
    for k in range(-80, 140):          # sleepers
        x = k * 60
        cv.drawRect(skia.Rect.MakeLTRB(x, 1300, x + 30, 1420), fill("#2a2620" if P["snow"] else "#6a5a48", 0.9))
    for ry in (1320, 1396):
        cv.drawRect(skia.Rect.MakeLTRB(-5000, ry, 7000, ry + 12), fill("#6a7078"))
        cv.drawRect(skia.Rect.MakeLTRB(-5000, ry, 7000, ry + 3), fill("#d8dee6", 0.7))
    if P["snow"] > 0:
        for i in range(260):
            x = -4000 + 10000 * hash01(i, 431)
            y = 1270 + 180 * hash01(i, 432)
            cv.drawPath(ellipse(x, y, 20 + 30 * hash01(i, 433), 5), fill("#e8eef8", 0.55))


def draw_floor(cv, P, t, fw_k=0.0, fw_col="#ffffff"):
    cv.drawRect(skia.Rect.MakeLTRB(-5000, EDGE, 7000, EDGE + 26), fill(P["edge"]))
    cv.drawRect(skia.Rect.MakeLTRB(-5000, EDGE + 30, 7000, EDGE + 62), fill(P["yellow"]))
    for k in range(-200, 300):
        cv.drawCircle(k * 24, EDGE + 46, 4, fill(shade(P["yellow"], 0.8)))
    cv.drawRect(skia.Rect.MakeLTRB(-5000, EDGE + 62, 7000, 4000), fill("#000", shader=lin(
        (0, EDGE + 62), (0, 2600), [P["floor1"], P["floor0"]])))
    for k in range(-30, 40):           # paving joints
        cv.drawLine(k * 260, EDGE + 62, k * 380 - 2000 * 0.0, 4000, stroke("#000", 2, a=0.18))
    for j in range(8):
        y = EDGE + 120 + j * j * 26
        cv.drawLine(-5000, y, 7000, y, stroke("#000", 2, a=0.15))
    if P["snow"] > 0:                  # a dusting of snow, thicker away from the canopy edge
        cv.drawRect(skia.Rect.MakeLTRB(-5000, EDGE + 62, 7000, 4000), fill("#e6ecf6", 0.28 * P["snow"]))
        for i in range(160):
            x = -4000 + 10000 * hash01(i, 441)
            y = EDGE + 80 + 1500 * hash01(i, 442) ** 1.4
            cv.drawPath(ellipse(x, y, 60 + 120 * hash01(i, 443), 10 + 14 * hash01(i, 444)),
                        fill("#f2f6fc", 0.12 + 0.16 * hash01(i, 445), blur=8))
    for lx in (-1300, 540, 2400):      # pools of lamp light
        cv.drawPath(ellipse(lx, 1800, 700, 160), fill("#ffd08a", 0.14 * P["lamp"], blur=60, blend=ADD))
    if fw_k > 0:                       # the fireworks' colour on the snow
        cv.drawRect(skia.Rect.MakeLTRB(-5000, EDGE + 62, 7000, 4000), fill(fw_col, 0.12 * fw_k, blend=ADD,
                                                                            shader=lin((0, EDGE), (0, 2600), [
                                                                                (*_t(fw_col), 0.8),
                                                                                (*_t(fw_col), 0.1)])))


def draw_column(cv, P, x):
    cv.drawRect(skia.Rect.MakeLTRB(x - 30, CANOPY_Y - 400, x + 30, COL_FY), fill(P["col"]))
    cv.drawRect(skia.Rect.MakeLTRB(x - 30, CANOPY_Y - 400, x - 18, COL_FY), fill(P["col_hi"]))
    cv.drawRect(skia.Rect.MakeLTRB(x - 44, COL_FY - 30, x + 44, COL_FY), fill(shade(P["col"], 0.8)))
    cv.drawPath(ellipse(x + 10, COL_FY, 70, 10), fill("#000", 0.3, blur=6))
    cv.drawRect(skia.Rect.MakeLTRB(x - 36, 900, x + 36, 1060), fill("#e8e2d0", 0.0))


def draw_canopy(cv, P, t):
    cv.drawRect(skia.Rect.MakeLTRB(-6000, -3000, 8000, CANOPY_Y), fill(P["canopy"]))
    cv.drawRect(skia.Rect.MakeLTRB(-6000, CANOPY_Y - 60, 8000, CANOPY_Y), fill(shade(P["canopy"], 1.8)))
    cv.drawRect(skia.Rect.MakeLTRB(-6000, CANOPY_Y - 6, 8000, CANOPY_Y), fill("#ffffff", 0.15))
    if P["snow"] > 0:
        cv.drawRect(skia.Rect.MakeLTRB(-6000, CANOPY_Y - 80, 8000, CANOPY_Y - 60), fill("#eef3fa", 0.9))
        for k in range(-60, 80):       # icicles
            x = k * 90 + 30 * hash01(k, 451)
            L = 20 + 50 * hash01(k, 452)
            cv.drawPath(poly([(x - 6, CANOPY_Y), (x + 6, CANOPY_Y), (x, CANOPY_Y + L)]), fill("#dfe8f6", 0.7))
    for lx in (-1300, 540, 2400):
        cv.drawPath(rrect(lx - 200, CANOPY_Y + 10, 400, 30, 10), fill("#1a1d22"))
        cv.drawPath(rrect(lx - 186, CANOPY_Y + 28, 372, 14, 7), fill(mix("#ffd08a", "#ffffff", 0.5), max(0.3, P["lamp"])))
        if P["lamp"] > 0:
            cv.drawCircle(lx, CANOPY_Y + 40, 300, fill("#ffd08a", 0.25 * P["lamp"], blend=ADD,
                                                       shader=rad((lx, CANOPY_Y + 40), 300,
                                                                  [(255, 208, 138, 0.8), (255, 208, 138, 0.0)])))
            cv.drawPath(poly([(lx - 190, CANOPY_Y + 40), (lx + 190, CANOPY_Y + 40), (lx + 640, 1900),
                              (lx - 640, 1900)]), fill("#ffd08a", 0.045 * P["lamp"], blur=30, blend=ADD))


def draw_bin(cv, x, fy, s):
    w, h = 220 * s, 420 * s
    cv.drawPath(ellipse(x, fy, w * 0.7, 16 * s), fill("#000", 0.3, blur=10 * s))
    cv.drawPath(rrect(x - w / 2, fy - h, w, h, 20 * s), fill("#2a3a4a"))
    cv.drawPath(rrect(x - w / 2 - 10 * s, fy - h - 20 * s, w + 20 * s, 40 * s, 14 * s), fill("#3a4a5a"))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2 + 20 * s, fy - h * 0.6, x + w / 2 - 20 * s, fy - h * 0.5), fill("#e0b53a"))


def render_platform(Rr, st, t):
    """Platform 4, looking across the tracks at the city.  st: cam, tod
    ('night' | 'summer'), clock (h, m, s), board [(time, dest, status)],
    train (dict for toon_station.draw_train: x, cars, door, speed, lit, ...),
    fw (list of bursts), people [dicts: who, x, fy (feet), s, back, bench
    (sitting on the bench, from behind), stairs, plus person keys], snow, fg,
    blur_bg"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import blur_rgba, over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    P = PAL[st.get("tod", "night")]
    bursts = st.get("fw", ())
    fw_k, fw_col = fw_light(bursts, t)
    # 1. the sky, fireworks, the city
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    sky(cv, P, t, fw_k, fw_col)
    if P["glow"] and st.get("tod", "night") == "night":
        cv.drawRect(skia.Rect.MakeLTRB(0, 700, W, 1500), fill(P["glow"], 0.16, blur=80, shader=lin(
            (0, 1500), (0, 700), [(*_t(P["glow"]), 0.6), (*_t(P["glow"]), 0.0)])))
    with cam.layer(cv, D_FAR):
        if bursts:
            haze(cv, P, min(1.0, fw_k + 0.3), fw_col)
            fireworks(cv, bursts, t)
        skyline_far(cv, P, t)
    with cam.layer(cv, D_NEAR):
        skyline_near(cv, P, t)
    if st.get("tod") == "summer":      # the sun's haze
        cv.drawCircle(900, 300, 500, fill("#fff6d8", 0.35, blur=160))
    with cam.layer(cv, D_TRAIN):
        draw_far_side(cv, P, t)
    bg = to_bgr_float(s1)
    if st.get("blur_bg", 0) > 0.3:
        bg = cv2.GaussianBlur(bg, (0, 0), st["blur_bg"])
    # 2. the train
    tr = st.get("train")
    if tr:
        s2 = new_surface()
        c2 = s2.getCanvas()
        c2.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(c2, D_TRAIN):
            ST.draw_train(c2, TRAIN_PAL, t, dict(dict(dest="23:40 HARBOUR", people=0.25), **tr))
            ST.train_glow(c2, TRAIN_PAL, t, dict(dict(people=0.25), **tr))
        lay = to_bgra_float(s2)
        sp = abs(tr.get("speed", 0.0)) * cam.zoom ** cam.q(D_TRAIN)
        if sp > 2:
            kk = int(min(sp, 500)) | 1
            lay = cv2.blur(lay, (kk, 1))
        bg = over_premul(bg, lay)
    # 3. the platform, its furniture
    s3 = new_surface()
    cv = s3.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    snow = st.get("snow", P["snow"])
    with cam.layer(cv, 1.0):
        draw_floor(cv, P, t, fw_k, fw_col)
        draw_stairs(cv, P, t)
        for x in COLS_X:
            draw_column(cv, P, x)
        vending(cv, VEND[0], VEND[1], fy_scale(VEND[1]) * 0.98, t)
        draw_bin(cv, -160, 1700, fy_scale(1700))
        draw_canopy(cv, P, t)
        # the board and the clock hang from the canopy
        bx, by_ = BOARD
        for rx in (bx + 90, bx + 590):  # noqa
            cv.drawLine(rx, CANOPY_Y, rx, by_, stroke("#1a1d22", 8))
        led_board(cv, bx, by_, st.get("board", [("23:40", "HARBOUR", "DEPARTED")]), t)
        cx_, cy_, cr = CLOCK
        cv.drawRect(skia.Rect.MakeLTRB(cx_ - 8, CANOPY_Y, cx_ + 8, cy_ - cr), fill("#1a1d22"))
        station_clock(cv, cx_, cy_, cr, st.get("clock", (23, 41, 0)), glow=P["lamp"], snow=snow)
        sx, sy, sz = SIGN
        for rx in (sx + 40, sx + sz - 40):
            cv.drawLine(rx, CANOPY_Y, rx, sy, stroke("#1a1d22", 6))
        sign4(cv, sx, sy, sz, snow=snow)
    if tr and tr.get("lit", 1.0) > 0:  # train light on the platform floor
        with cam.layer(cv, 1.0):
            cv.drawRect(skia.Rect.MakeLTRB(-5000, EDGE + 60, 7000, EDGE + 500), fill("#ffd79a", 0.12, blur=40,
                                                                                    blend=ADD))
    plat = to_bgra_float(s3)
    img = over_premul(bg, plat)

    # 4. people (lit by the lamps and the fireworks)
    def draw(c2):
        with cam.layer(c2, 1.0):
            ppl = sorted(st.get("people", ()), key=lambda q: q.get("fy", 1800))
            bench_people = [p for p in ppl if p.get("bench")]
            drawn_bench = False
            for p in ppl:
                if p.get("bench"):
                    if drawn_bench:
                        continue
                    drawn_bench = True
                    bx_, bfy = st.get("bench_at", BENCH)
                    bs = fy_scale(bfy)
                    bench_back_view(c2, bx_, bfy, bs, "seat", snow=snow)
                    for q in bench_people:
                        qq = dict(q, t=t + q.get("t_off", 0.0), view="back", bot=440)
                        s_ = q.get("s", bs)
                        person(c2, q["x"], bfy - 790 * s_ - q.get("rise", 0.0), s_, qq)
                    bench_back_view(c2, bx_, bfy, bs, "back", snow=snow)
                    continue
                q = dict(p, t=t + p.get("t_off", 0.0))
                fy = p.get("fy", 1800)
                s_ = p.get("s", fy_scale(fy))
                if p.get("stairs"):
                    fy = stair_y(p["x"])
                    s_ = p.get("s", fy_scale(STAIR_BOT[1]) * 1.05)
                q.setdefault("legs", True)
                if p.get("back"):
                    q["view"] = "back"
                y = fy - 1030 * s_ - p.get("rise", 0.0)
                person(c2, p["x"], y, s_, q)
            for fn in st.get("fg", ()):
                fn(c2, t)
    key = fw_col if fw_k > 0.05 else "#ffd08a"
    key_k = max(0.25 * P["lamp"], min(0.75, 0.5 * fw_k))
    img = over_premul(img, R._people_layer(draw, P["amb"], key_k, key_at=cam.to_screen(1.0, 540, -200), key=key))
    # 5. snow in front
    if snow > 0:
        s5 = new_surface()
        c5 = s5.getCanvas()
        c5.clear(skia.Color4f(0, 0, 0, 0))
        snowfall(c5, (0, 0, W, H), t, n=110, seed=11, a=0.75 * snow, size=1.0, wind=0.25)
        snowfall(c5, (0, 0, W, H), t * 1.6, n=26, seed=12, a=0.55 * snow, size=2.6, wind=0.35)
        img = over_premul(img, to_bgra_float(s5))
    return R._finish(img, st, t, cam)


# ================================================================= the reverse angle: the bench, facing us
SEAT_FACE = 760.0        # a seated face (world y, depth 1)
SEAT_S = 1.1
SEAT_LINE = SEAT_FACE + 470 * SEAT_S
CLOSE_FLOOR = SEAT_FACE + 820 * SEAT_S


def close_bg(cv, P, t, year=1):
    """behind the bench (depth 0.5): the back of the platform, out of focus --
    the canopy lamps, the stairs, the drinks machine, the board's amber glow"""
    cv.drawRect(skia.Rect.MakeLTRB(-3000, -3000, 4000, 4000), fill("#0a0e1c"))
    cv.drawRect(skia.Rect.MakeLTRB(-3000, -3000, 4000, 300), fill("#05070c"))       # the canopy
    cv.drawRect(skia.Rect.MakeLTRB(-3000, 300, 4000, 1300), fill("#141a2c"))        # the back fence, the city
    for i in range(40):
        x = -1500 + 4000 * hash01(i, 501)
        y = 420 + 700 * hash01(i, 502)
        cv.drawRect(skia.Rect.MakeXYWH(x, y, 40, 50), fill(["#ffd88a", "#9ac8ff", "#ffe9c0"][i % 3], 0.4))
    cv.drawRect(skia.Rect.MakeLTRB(-3000, 1300, 4000, 4000), fill("#6a7488", shader=lin((0, 1300), (0, 2400), [
        "#4a5468", "#9aa6ba"])))                                                     # the snowy floor
    for x in (-700, 1700):
        cv.drawRect(skia.Rect.MakeLTRB(x - 40, 300, x + 40, 1400), fill("#1e2a2a"))
    vending(cv, 1400, 1380, 0.75, t)
    cv.drawRect(skia.Rect.MakeLTRB(-1300, 120, -560, 380), fill("#140e05"))
    cv.drawRect(skia.Rect.MakeLTRB(-1260, 160, -600, 340), fill(AMBER, 0.55))
    for lx in (-900, 540, 2000):
        cv.drawPath(rrect(lx - 220, 260, 440, 36, 12), fill("#fff0d0"))


def render_close(Rr, st, t):
    """the reverse angle onto the bench: the platform behind them out of focus,
    the fireworks (behind us) lighting their faces.  st: cam, people [dicts:
    who, x, y (face; default SEAT_FACE), s, plus person keys; seated (default)
    or stand (fy)], fw (bursts; their light only), snow, year, bg_blur"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    P = PAL["night"]
    bursts = st.get("fw", ())
    fw_k, fw_col = fw_light(bursts, t)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.5):
        close_bg(cv, P, t, st.get("year", 1))
    bg = to_bgr_float(s1)
    bg = cv2.GaussianBlur(bg, (0, 0), st.get("bg_blur", 16))
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    for i in range(16):                # lamp bokeh
        x = W * hash01(i, 511) + 30 * math.sin(t * 0.2 + i)
        y = 900 * hash01(i, 512)
        r = 26 + 60 * hash01(i, 513)
        c2.drawCircle(x, y, r, fill(["#ffd08a", "#ffe9c0", "#ff9a6a", "#9ac8ff"][i % 4], 0.22, blur=r * 0.2))
    if fw_k > 0:                       # the fireworks' light washing over the back too
        c2.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill(fw_col, 0.12 * fw_k))
    snow = st.get("snow", 1.0)
    if snow > 0:
        snowfall(c2, (0, 0, W, H), t, n=60, seed=21, a=0.4 * snow, size=1.6)
    bg = over_premul(bg, to_bgra_float(s2))

    def draw(c3):
        with cam.layer(c3, 1.0):
            bx = st.get("bench_x", 540)
            seated = [p for p in st.get("people", ()) if not p.get("stand")]
            if st.get("bench", True):
                bench_front(c3, bx, SEAT_LINE, SEAT_S * 0.9, "back", snow=snow)
                bench_front(c3, bx, SEAT_LINE, SEAT_S * 0.9, "seat", snow=snow)
            for p in sorted(seated, key=lambda q: q.get("z", 0)):
                q = dict(p, t=t + p.get("t_off", 0.0))
                q.setdefault("legs", True)
                q.setdefault("pose", "sit")
                q.setdefault("bot", 440)
                person(c3, p["x"], p.get("y", SEAT_FACE), p.get("s", SEAT_S), q)
                if st.get("breath", True) and q.get("mouth", 0.0) > 0.1 or p.get("puff"):
                    s_ = p.get("s", SEAT_S)
                    breath(c3, p["x"] + 20 * s_ * (1 + p.get("turn", 0.0)), p.get("y", SEAT_FACE) + 46 * s_, t, s_,
                           d=1 if p.get("turn", 0.0) >= 0 else -1, ph=p.get("t_off", 0.0) + 7 * hash01(len(p["who"])))
            for p in [p for p in st.get("people", ()) if p.get("stand")]:
                q = dict(p, t=t + p.get("t_off", 0.0))
                q.setdefault("legs", True)
                s_ = p.get("s", SEAT_S)
                person(c3, p["x"], p.get("y", p.get("fy", CLOSE_FLOOR + 200) - 1030 * s_), s_, q)
            for fn in st.get("fg", ()):
                fn(c3, t)
    key = fw_col if fw_k > 0.05 else "#ffd08a"
    key_k = max(0.22, min(0.85, 0.6 * fw_k))
    img = over_premul(bg, R._people_layer(draw, P["amb"], key_k, key_at=cam.to_screen(1.0, 540, -400), key=key))
    if snow > 0:
        s5 = new_surface()
        c5 = s5.getCanvas()
        c5.clear(skia.Color4f(0, 0, 0, 0))
        snowfall(c5, (0, 0, W, H), t * 1.4, n=30, seed=22, a=0.6 * snow, size=2.4, wind=0.3)
        img = over_premul(img, to_bgra_float(s5))
    return R._finish(img, st, t, cam)


# ================================================================= the street under the railway
ROAD_TOP = 1330.0        # far kerb
ROAD_BOT = 1640.0        # near kerb
BUS_Y = 1560.0           # the buses' wheels
WALK_FY = 1800.0         # people on the near pavement


def viaduct(cv, t, P):
    """the railway on brick arches across the street; the platform canopy on top"""
    cv.drawRect(skia.Rect.MakeLTRB(-3000, 260, 4000, 1330), fill("#3a2a2a", shader=lin((0, 260), (0, 1330),
                                                                                    ["#4a3430", "#2a1e1e"])))
    for j in range(40):
        y = 280 + 26 * j
        cv.drawLine(-3000, y, 4000, y, stroke("#1a1010", 2, a=0.35))
    for k in range(-4, 7):            # the arches
        ax = k * 520 + 60
        arch = skia.Path()
        arch.moveTo(ax - 200, 1330)
        arch.lineTo(ax - 200, 760)
        arch.arcTo(skia.Rect.MakeLTRB(ax - 200, 560, ax + 200, 960), 180, 180, False)
        arch.lineTo(ax + 200, 1330)
        arch.close()
        lit_ = hash01(k, 521) < 0.45
        cv.drawPath(arch, fill("#0c0a10" if not lit_ else "#3a2410"))
        if lit_:                       # a shop inside the arch, still open
            cv.drawPath(arch, fill("#ffb86a", 0.35, blur=40))
            cv.drawRect(skia.Rect.MakeLTRB(ax - 150, 900, ax + 150, 960), fill("#1a1010"))
            text(cv, ["KEBAB", "24H", "FLOWERS", "CAFE"][k % 4], ax, 945, F_XBOLD, 44,
                 ["#ff5a5a", "#5ad8ff", "#ffd24a", "#8aff9a"][k % 4])
        cv.drawPath(arch, stroke("#5a4038", 14))
    cv.drawRect(skia.Rect.MakeLTRB(-3000, 220, 4000, 300), fill("#2a2e36"))
    cv.drawRect(skia.Rect.MakeLTRB(-3000, 212, 4000, 224), fill("#eef3fa", 0.8 * P["snow"]))
    text(cv, "CENTRAL  ·  PLATFORM 4", 540, 280, F_XBOLD, 44, "#dfe6f2", a=0.7)
    for k in range(-4, 8):            # the canopy's columns on top
        cv.drawRect(skia.Rect.MakeLTRB(k * 600 - 10, 0, k * 600 + 10, 220), fill("#1a1e24"))
    cv.drawRect(skia.Rect.MakeLTRB(-3000, -40, 4000, 20), fill("#1a1e24"))


def bus(cv, x, s, st, t, dirx=1):
    """a night bus at the road line, front bumper at x, driving toward dirx;
    st: route, door, travel, passengers [dicts: who, pane, plus person keys]"""
    y = BUS_Y
    route = st.get("route", "N12  NORTH")
    q = dict(st, route="" if dirx < 0 else route, inside=[])
    cv.save()
    if dirx < 0:
        cv.translate(2 * x, 0)
        cv.scale(-1, 1)
    B.bus_side(cv, x, y, s, q, t)
    # snow on the roof
    L, Hh = 1120 * s, 330 * s
    x0, y0 = x - L, y - 40 * s - Hh
    if st.get("snow", 1.0) > 0:
        cv.drawPath(rrect(x0 + 20 * s, y0 - 8 * s, L - 40 * s, 14 * s, 7 * s), fill("#f2f6fc", 0.9))
    # passengers in the panes
    win_t, win_b = y0 + 36 * s, y0 + 168 * s
    panes = []
    px = x - 290 * s
    while px - 150 * s > x0 + 40 * s:
        panes.append((px - 150 * s, px))
        px -= 166 * s
    for p in st.get("passengers", ()):
        a_, b_ = panes[p.get("pane", 1)]
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(a_, win_t, b_, win_b), doAntiAlias=True)
        pq = dict(p, t=t)
        if dirx < 0:                  # un-mirror the person
            cx_ = (a_ + b_) / 2
            cv.translate(2 * cx_, 0)
            cv.scale(-1, 1)
        ps = p.get("s", 0.26 * s)
        person(cv, (a_ + b_) / 2 + p.get("dx", 0) * s, win_t + 62 * s, ps, dict(pq, bot=440))
        cv.drawRect(skia.Rect.MakeLTRB(a_, win_t, b_, win_b), fill("#ffffff", 0.06))
        cv.restore()
    cv.restore()
    if dirx < 0 and route:            # the destination sign, the right way round
        f = skia.Font(skia.Typeface.MakeFromFile(B.MONO_B), 18 * s)
        tw = f.measureText(route)
        cx_ = x + 165 * s
        cv.drawString(route, cx_ - tw / 2, y0 + 25 * s, f, fill("#ffb02a"))
        cv.drawString(route, cx_ - tw / 2, y0 + 25 * s, f, fill("#ffb02a", 0.5, blur=3 * s))


def stop_sign(cv, x, fy, s=1.0):
    h = 820 * s
    cv.drawLine(x, fy, x, fy - h, stroke("#2a2d33", 18 * s))
    cv.drawCircle(x, fy - h, 80 * s, fill("#d8382e"))
    cv.drawCircle(x, fy - h, 66 * s, fill("#f4efe6"))
    text(cv, "BUS", x, fy - h - 2 * s, F_XBOLD, 40 * s, "#d8382e")
    text(cv, "STOP", x, fy - h + 34 * s, F_XBOLD, 28 * s, "#1a1a1a")
    cv.drawPath(rrect(x - 90 * s, fy - h + 110 * s, 180 * s, 230 * s, 10 * s), fill("#f4efe6"))
    text(cv, "N12", x - 40 * s, fy - h + 180 * s, F_XBOLD, 46 * s, "#1f3f7c")
    text(cv, "S9", x + 46 * s, fy - h + 180 * s, F_XBOLD, 46 * s, "#c8343c")
    text(cv, "NIGHT", x, fy - h + 240 * s, F_XBOLD, 30 * s, "#1a1a1a")
    text(cv, "BUSES", x, fy - h + 280 * s, F_XBOLD, 30 * s, "#1a1a1a")
    cv.drawPath(rrect(x - 90 * s, fy - h + 100 * s, 180 * s, 20 * s, 8 * s), fill("#f2f6fc", 0.9))


def lamp_post(cv, x, fy, h=1100, on=1.0):
    cv.drawLine(x, fy, x, fy - h, stroke("#1c1f26", 18))
    cv.drawPath(rrect(x - 40, fy - h - 70, 80, 90, 16), fill("#1c1f26"))
    cv.drawPath(rrect(x - 30, fy - h - 56, 60, 60, 10), fill("#ffe2a0", on))
    cv.drawCircle(x, fy - h - 26, 220, fill("#ffd98a", 0.3 * on, blur=70))
    cv.drawPath(poly([(x - 30, fy - h), (x + 30, fy - h), (x + 360, fy + 40), (x - 360, fy + 40)]),
                fill("#ffd98a", 0.08 * on, blur=30))


def render_street(Rr, st, t):
    """the bus stop under the railway arches at night, in the snow.  st: cam,
    buses [dicts: x, s, dirx, route, door, travel, passengers], people [dicts:
    who, x, fy, s, + person keys], stop_x, lamp_x, snow, fw"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    P = PAL["night"]
    bursts = st.get("fw", ())
    fw_k, fw_col = fw_light(bursts, t)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    sky(cv, P, t, fw_k, fw_col)
    with cam.layer(cv, 0.2):
        if bursts:
            fireworks(cv, bursts, t, scale=0.8)
        skyline_far(cv, P, t, y0=700)
    with cam.layer(cv, 0.6):
        viaduct(cv, t, P)
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(-4000, ROAD_TOP - 60, 5000, ROAD_TOP), fill("#8a909c"))
        cv.drawRect(skia.Rect.MakeLTRB(-4000, ROAD_TOP - 64, 5000, ROAD_TOP - 54), fill("#eef3fa", 0.8))
        cv.drawRect(skia.Rect.MakeLTRB(-4000, ROAD_TOP, 5000, ROAD_BOT), fill("#2a2e38"))
        cv.drawRect(skia.Rect.MakeLTRB(-4000, ROAD_TOP, 5000, ROAD_BOT), fill("#c8d2e4", 0.25))
        for k in range(2):
            for sd in (-1, 1):
                yy = ROAD_TOP + 90 + 160 * k + sd * 30
                cv.drawLine(-4000, yy, 5000, yy, stroke("#1a1e26", 18, a=0.6))
    bg = to_bgr_float(s1)
    bg = cv2.GaussianBlur(bg, (0, 0), st.get("bg_blur", 1.2))
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.0):
        for b in st.get("buses", ()):
            bus(c2, b["x"], b.get("s", 2.1), b, t, b.get("dirx", 1))
    lay = to_bgra_float(s2)
    img = over_premul(bg, lay)
    s3 = new_surface()
    c3 = s3.getCanvas()
    c3.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c3, 1.0):
        c3.drawRect(skia.Rect.MakeLTRB(-4000, ROAD_BOT, 5000, ROAD_BOT + 26), fill("#9aa0ac"))
        c3.drawRect(skia.Rect.MakeLTRB(-4000, ROAD_BOT + 26, 5000, 4000), fill("#4a505e", shader=lin(
            (0, ROAD_BOT), (0, 2400), ["#5a6070", "#7a8294"])))
        c3.drawRect(skia.Rect.MakeLTRB(-4000, ROAD_BOT + 26, 5000, 4000), fill("#eef3fa", 0.35))
        if st.get("lamp_x") is not None:
            lamp_post(c3, st["lamp_x"], WALK_FY - 60)
        if st.get("stop_x") is not None:
            stop_sign(c3, st["stop_x"], WALK_FY - 40)
    img = over_premul(img, to_bgra_float(s3))

    def draw(c4):
        with cam.layer(c4, 1.0):
            for p in sorted(st.get("people", ()), key=lambda q: q.get("fy", WALK_FY)):
                q = dict(p, t=t + p.get("t_off", 0.0))
                q.setdefault("legs", True)
                s_ = p.get("s", 0.62)
                if p.get("back"):
                    q["view"] = "back"
                person(c4, p["x"], p.get("fy", WALK_FY) - 1030 * s_, s_, q)
    img = over_premul(img, R._people_layer(draw, P["amb"], 0.35, key_at=cam.to_screen(1.0, st.get("lamp_x", 900),
                                                                                       600), key="#ffd98a"))
    if st.get("snow", 1.0) > 0:
        s5 = new_surface()
        c5 = s5.getCanvas()
        c5.clear(skia.Color4f(0, 0, 0, 0))
        snowfall(c5, (0, 0, W, H), t, n=110, seed=31, a=0.75, size=1.1)
        snowfall(c5, (0, 0, W, H), t * 1.5, n=24, seed=32, a=0.55, size=2.6)
        img = over_premul(img, to_bgra_float(s5))
    return R._finish(img, st, t, cam)


# ================================================================= her, through the bus window
def render_buswin(Rr, st, t):
    """the southbound bus from outside, one window filling the frame: her by
    the glass, the night sliding past in the reflections.  st: cam, lena
    (person dict), speed (how fast the reflections slide), fog, snow"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    wx0, wy0, wx1, wy1 = 80.0, 520.0, 1000.0, 1360.0
    win = rrect(wx0, wy0, wx1 - wx0, wy1 - wy0, 40)
    with cam.layer(cv, 1.0):
        # the bus's side
        cv.drawRect(skia.Rect.MakeLTRB(-2000, -2000, 3000, 4000), fill("#1f3f7c", shader=lin(
            (0, 0), (0, H), ["#2a52a0", "#1f3f7c", "#142a56"])))
        cv.drawRect(skia.Rect.MakeLTRB(-2000, wy1 + 120, 3000, wy1 + 170), fill("#f2c22a"))
        cv.drawRect(skia.Rect.MakeLTRB(-2000, wy0 - 200, 3000, wy0 - 186), fill("#ffffff", 0.15))
        cv.drawPath(rrect(wx0 - 20, wy0 - 20, wx1 - wx0 + 40, wy1 - wy0 + 40, 52), fill("#0c1430"))
        # inside: warm light, the seat, the far windows with the city sliding by
        cv.save()
        cv.clipPath(win, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), fill("#ffd99a", shader=lin(
            (0, wy0), (0, wy1), ["#fff0d0", "#ffd99a", "#c9a46a"])))
        sp = st.get("speed", 1.0)
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0 + 40, wx1, wy0 + 330), fill("#1a2040"))
        for i in range(24):            # streetlights passing on the far side
            x = wx1 - ((t * 600 * sp + 260 * i) % 1400)
            cv.drawCircle(x, wy0 + 120 + 120 * hash01(i, 531), 30 + 30 * hash01(i, 532),
                          fill(["#ffd08a", "#ff9a6a", "#9ac8ff"][i % 3], 0.5, blur=16))
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0 + 330, wx1, wy0 + 350), fill("#c8a46a"))
        cv.restore()
    bg = to_bgr_float(s1)

    def draw(c2):
        with cam.layer(c2, 1.0):
            c2.save()
            c2.clipPath(win, doAntiAlias=True)
            # the seat back behind her
            c2.drawPath(rrect(300, 860, 480, 700, 60), fill("#2a4282"))
            c2.drawPath(rrect(320, 880, 440, 60, 30), fill("#3a5aa2"))
            q = dict(st.get("lena", {}), t=t)
            q.setdefault("who", "lena")
            person(c2, q.get("x", 540), q.get("y", 900), q.get("s", 1.35), q)
            c2.restore()
    img = over_premul(bg, R._people_layer(draw, (1.0, 0.95, 0.88), 0.35, key_at=(540, 300), key="#ffe2b0"))
    # the glass: reflections of the street sliding across, fog, snow, drops
    s3 = new_surface()
    c3 = s3.getCanvas()
    c3.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c3, 1.0):
        c3.save()
        c3.clipPath(win, doAntiAlias=True)
        sp = st.get("speed", 1.0)
        for i in range(6):
            x = wx1 + 400 - ((t * 700 * sp + 520 * i) % 2200)
            c3.drawPath(poly([(x, wy0), (x + 120, wy0), (x - 140, wy1), (x - 260, wy1)]),
                        fill("#ffffff", 0.07 + 0.05 * hash01(i, 541), blur=10))
        for i in range(10):
            x = wx1 + 200 - ((t * 800 * sp + 300 * i) % 1800)
            c3.drawCircle(x, wy0 + 600 + 300 * hash01(i, 542), 50, fill("#ffd08a", 0.14, blur=24))
        fog = st.get("fog", 0.6)
        for cx_, cy_ in ((wx0, wy1), (wx1, wy1), (wx0, wy0)):
            c3.drawCircle(cx_, cy_, 300, fill("#e8eef8", 0.25 * fog, blur=90))
        c3.drawRect(skia.Rect.MakeLTRB(wx0, wy1 - 200, wx1, wy1), fill("#e8eef8", 0.12 * fog, blur=40))
        for i in range(30):            # melting flakes on the glass
            x = wx0 + (wx1 - wx0) * hash01(i, 543)
            y = wy0 + (wy1 - wy0) * hash01(i, 544)
            c3.drawCircle(x, y, 3 + 4 * hash01(i, 545), fill("#ffffff", 0.35))
        c3.restore()
        c3.drawPath(win, stroke("#0a0e1c", 14))
    img = over_premul(img, to_bgra_float(s3))
    if st.get("snow", 1.0) > 0:
        s5 = new_surface()
        c5 = s5.getCanvas()
        c5.clear(skia.Color4f(0, 0, 0, 0))
        snowfall(c5, (0, 0, W, H), t * 2.2, n=60, seed=41, a=0.7, size=1.6, wind=-2.5)
        img = over_premul(img, to_bgra_float(s5))
    return R._finish(img, st, t, cam)


# ================================================================= the close-up inserts (items for render_table)
SS.BOKEH["station"] = (["#060a18", "#0e1630"], ["#ffd08a", "#ffb02e", "#9ac8ff", "#ff6a5a", "#ffffff"])
SS.BOKEH["fw"] = (["#080a1c", "#140e2a"], ["#ff4a6a", "#ffd24a", "#4ad8ff", "#b46aff", "#6aff8a"])
SS.BOKEH["shop"] = (["#f2e6cc", "#e8d4b0"], ["#ffffff", "#ffe9b0", "#ffd08a", "#c8e8a0"])
SS.BOKEH["home"] = (["#2a2030", "#3a2a30"], ["#ffcf86", "#ffe9b0", "#ff9a7a", "#ff6a5a"])
render_table = SS.render_table

MONTHS = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER",
          "NOVEMBER", "DECEMBER"]
MONTH_COL = ["#4a7ac8", "#c8406a", "#4aa86a", "#6ab84a", "#e8a23a", "#f2c22a", "#f28a2a", "#e8602a", "#c8702a",
             "#a8402a", "#6a5a8a", "#c8343c"]


def _cal_page(cv, x, y, w, h, m, a=1.0, circle31=False):
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y, x + w / 2, y + h), fill("#fbf8f0", a))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y, x + w / 2, y + h * 0.3), fill(MONTH_COL[m], a))
    text(cv, MONTHS[m], x, y + h * 0.2, F_XBOLD, w * 0.12, "#ffffff", a=a)
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m]
    gx0, gy0 = x - w * 0.42, y + h * 0.38
    cw, ch = w * 0.84 / 7, h * 0.56 / 5
    first = [4, 0, 0, 3, 5, 1, 3, 6, 2, 4, 0, 2][m]
    for d in range(days):
        i = d + first
        col, row = i % 7, i // 7
        if row > 4:
            row, col = 4, col
        cx_, cy_ = gx0 + cw * (col + 0.5), gy0 + ch * (row + 0.7)
        text(cv, str(d + 1), cx_, cy_, F_BOLD, w * 0.045, "#3a3a44", a=a)
        if circle31 and d == 30:
            cv.drawPath(ellipse(cx_, cy_ - w * 0.016, w * 0.05, w * 0.04), stroke("#d0241f", w * 0.008, a=a))


def calendar(cv, x, y, w, k, a=1.0):
    """a wall calendar flipping its months: k = 0 (January) .. 11 (December).
    Fractional k shows the page lifting away."""
    h = w * 1.25
    m = int(clamp(k, 0, 11))
    u = k - m
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2 - 6, y - 6, x + w / 2 + 6, y + h + 10), fill("#000", 0.25 * a, blur=10))
    _cal_page(cv, x, y, w, h, min(11, m + (1 if u > 0.001 else 0)), a, circle31=m >= 11 or (m == 10 and u > 0.5))
    if u > 0.001 and m < 11:          # the page flipping up and away
        sy = math.cos(u * math.pi)
        with Xf(cv, x, y):
            cv.save()
            cv.scale(1, sy if abs(sy) > 0.02 else 0.02)
            if sy > 0:
                _cal_page(cv, 0, 0, w, h, m, a)
            else:                      # past the top: its back, going up over the rings
                cv.drawRect(skia.Rect.MakeLTRB(-w / 2, 0, w / 2, h), fill("#e8e2d4", a))
                cv.drawRect(skia.Rect.MakeLTRB(-w / 2, 0, w / 2, h), fill("#000", 0.15 * a))
            cv.restore()
    else:
        pass
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y - 18, x + w / 2, y + 8), fill("#2a2a30", a))
    for i in range(9):
        cv.drawCircle(x - w / 2 + w * (i + 0.5) / 9, y - 6, 7, fill("#c8c8cc", a))


def ticket(cv, x, y, s, rot=0.0, a=1.0):
    """her old ticket stub: CENTRAL to HARBOUR, 31 DEC, 23:40"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-200, -100, 400, 200, 12), fill("#f4ecd6", a))
        cv.drawRect(skia.Rect.MakeLTRB(-200, -100, 200, -50), fill("#e0662a", a))
        text(cv, "CITY RAIL · SINGLE", 0, -64, F_XBOLD, 26, "#ffffff", a=a)
        text(cv, "CENTRAL  →  HARBOUR", -180, -6, F_BOLD, 28, "#2a2a30", a=a, align="left")
        text(cv, "31 DEC  23:40  PLATFORM 4", -180, 40, MONO, 22, "#2a2a30", a=a, align="left")
        for k in range(8):
            cv.drawCircle(-200 + 50 * k + 25, 100, 8, fill("#d8d0bc", a))


def crate(cv, x, y, s, t=0.0, taken=0, a=1.0):
    """a market crate of clementines with a price card"""
    with Xf(cv, x, y, s=s):
        cv.drawRect(skia.Rect.MakeLTRB(-520, -120, 520, 380), fill("#a8743e", a))
        for r in range(6):
            for q in range(9):
                if r == 0 and q == 4 and taken:
                    continue
                cx_ = -460 + 115 * q + (57 if r % 2 else 0)
                cy_ = -160 + 70 * r
                if cx_ > 470:
                    continue
                clementine(cv, cx_, cy_, 66, rot=50 * (hash01(r, q) - 0.5), a=a, leaf=hash01(r, q, 3) < 0.3,
                           seed=r * 10 + q, shadow=False)
        cv.drawRect(skia.Rect.MakeLTRB(-540, 200, 540, 400), fill("#c8945a", a))
        for k in range(3):
            cv.drawLine(-540, 240 + 60 * k, 540, 240 + 60 * k, stroke("#8a5a2a", 4, a=0.5 * a))
        with Xf(cv, 330, 120, rot=6):
            cv.drawPath(rrect(-150, -90, 300, 180, 10), fill("#1a1a1a", a))
            text(cv, "CLEMENTINES", 0, -30, F_XBOLD, 36, "#ffffff", a=a)
            text(cv, "SWEET · SEEDLESS", 0, 20, F_BOLD, 26, "#ffd24a", a=a)
            text(cv, "£2", 0, 72, F_XBOLD, 44, "#ffffff", a=a)
