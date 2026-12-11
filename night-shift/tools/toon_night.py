"""Sets, characters and props for "The Night Shift Notes" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of The Umbrella Girl, The
Paper Planes, The First Date, The Lost Ring, The Snow Heart and The Last Bus
(it reuses their renderer, faces and hands).  New here:

  people   Mia (27, the day nurse, the narrator: dark hair in a messy bun with
           a pen stuck through it, ceil-blue scrubs, a mustard cardigan, a
           little sun pin, a stethoscope) and Theo (29, the night nurse: dark
           curls, navy scrubs over a grey long-sleeve, a moon pin), from the
           waist up (front and back) and full length (standing, walking).
           Theo's face is never seen until the last note.
  lockers  render_lockers()  the staff locker room, front on: a row of grey-
                             blue lockers (117 in the middle, a sun sticker
                             and a moon sticker on its door), the bench, the
                             wall clock, the rota board, the STAFF ONLY door
                             and a high little window that shows the time
                             of day; day / night / dawn light
           render_inside()   the inside of locker 117: her top shelf, his
                             bottom shelf, and whatever was left there today
           render_pov()      looking out of the open locker at her
  ward     render_ward()     the nurses' station by day (sun) or night (moon),
                             and the red light of a code
  outside  render_outside()  the hospital at dawn: the staff entrance, the
                             sunrise, the people going in and out
  home     render_fridge()   their fridge, covered in notes
  inserts  sticky notes (hers yellow, his blue) written in time with the
           voice, the pen hand, the door covered in notes, coffee, the
           clementines with faces, the clock, the rota board, his badge

Units: people are drawn in "figure units" around the face centre (face about
130 tall, standing feet at +1030).
"""
import math
import os
import sys

import cv2
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in ("umbrella-girl", "paper-planes", "first-date", "lost-ring", "snow-heart", "last-bus"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_bus as B  # noqa: E402
import toon_cafe as CF  # noqa: E402
import toon_chars as C  # noqa: E402
import toon_date as D  # noqa: E402
import toon_planes as PP  # noqa: E402
import toon_snow as S  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01, lerp,  # noqa: E402
                      lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P
SANS_B = B.SANS_B
SANS = B.SANS
MONO_B = B.MONO_B
HIS_FONT = CF.HIS          # Caveat: his hand
HER_FONT = CF.HERS         # Indie Flower: hers
star_path = B.star_path

# ================================================================= people
MIA = dict(C.MAYA, skin="#efc4a4", skin_sh="#d59f80", skin_dk="#b78064", blush="#ec8f88",
           hair="#3b2720", hair_hi="#73503f", hair_sh="#1f1410", brow="#2f1e17", lash="#1a100c",
           iris_top="#3a2418", iris_bot="#8c5c36", lips="#cc6c6a", mouth="#55262a",
           scrub="#8fc4e2", scrub_sh="#689fc2", scrub_hi="#b8def2",
           # the cardigan (her sleeves: B._arms reads them as 'coat')
           coat="#efb43a", coat_sh="#c68c1c", coat_hi="#f8d672", cardi="#efb43a",
           pants="#86bcdc", pants_sh="#5f94b8", shoes="#f3f1ec", shoes_sh="#c9c5bc",
           steth="#2b2f36", steth_hi="#5a606a", pen="#2a5fb0")
THEO = dict(C.BOY, skin="#c99068", skin_sh="#a9714d", skin_dk="#8a593b", blush="#c8735f",
            hair="#211813", hair_hi="#4d3c31", hair_sh="#0f0a08", brow="#1c1310", lash="#120c0a",
            iris_top="#22160e", iris_bot="#62402a", lips="#9c5c50", mouth="#3e1e1c",
            scrub="#25395f", scrub_sh="#182846", scrub_hi="#365281",
            # the grey long-sleeve under the scrubs (his sleeves: read as 'uni')
            uni="#8d929b", uni_sh="#6c717a", uni_hi="#a9aeb6",
            pants="#22355a", pants_sh="#162442", shoes="#5d626d", shoes_sh="#3e424a")
PALS = {"mia": MIA, "theo": THEO}


def pal(who, over=None):
    P = dict(PALS[who])
    if over:
        P.update(over)
    return P


def sun_icon(cv, x, y, r, col="#f2b02a", rays=8, a=1.0, face=False):
    for i in range(rays):
        ang = math.tau * i / rays
        cv.drawLine(x + math.cos(ang) * r * 1.3, y + math.sin(ang) * r * 1.3, x + math.cos(ang) * r * 1.75,
                    y + math.sin(ang) * r * 1.75, stroke(col, max(1.0, r * 0.28), a=a))
    cv.drawCircle(x, y, r, fill(col, a))
    if face:
        ink = shade(col, 0.5)
        cv.drawCircle(x - r * 0.35, y - r * 0.15, r * 0.1, fill(ink, a))
        cv.drawCircle(x + r * 0.35, y - r * 0.15, r * 0.1, fill(ink, a))
        m = skia.Path()
        m.moveTo(x - r * 0.38, y + r * 0.22)
        m.quadTo(x, y + r * 0.55, x + r * 0.38, y + r * 0.22)
        cv.drawPath(m, stroke(ink, max(1.0, r * 0.1), a=a))


def moon_path(x, y, r, rot=-20.0):
    """a crescent moon, (x, y) the full disc's centre"""
    a = skia.Path()
    a.addCircle(x, y, r)
    b = skia.Path()
    ang = math.radians(rot)
    b.addCircle(x + math.cos(ang) * r * 0.55, y + math.sin(ang) * r * 0.55, r * 0.86)
    return skia.Op(a, b, skia.PathOp.kDifference_PathOp)


def moon_icon(cv, x, y, r, col="#cfd8ff", a=1.0, rot=-20.0, outline=None):
    cv.drawPath(moon_path(x, y, r, rot), fill(col, a))
    if outline:
        cv.drawPath(moon_path(x, y, r, rot), stroke(outline, max(1.0, r * 0.12), a=a))


# ----------------------------------------------------------------- hair
def _mia_hair_back(cv, c, s, P, st):
    """the bun on top, with a pen stuck through it, and the hair behind the neck"""
    dx = st.get("turn", 0.0) * 9
    t = st.get("t", 0.0)
    pts = [(-54 + dx, -40), (-62 + dx, 0), (-58, 36), (-40, 50), (40, 50), (58, 36), (62 + dx, 0), (54 + dx, -40),
           (dx, -86)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts]), fill(P["hair_sh"]))
    bx, by = _P(c, s, 8 + dx * 0.4, -106)
    # the pen, behind the bun's far side and out the other
    if st.get("pen", True):
        with Xf(cv, bx, by, rot=-32):
            cv.drawPath(rrect(-62 * s, -5 * s, 124 * s, 10 * s, 4 * s), fill(P["pen"]))
            cv.drawPath(rrect(-62 * s, -5 * s, 18 * s, 10 * s, 3 * s), fill("#f2f2f2"))
            cv.drawPath(rrect(36 * s, -6.5 * s, 8 * s, 13 * s, 2 * s), fill("#c9c9c9"))
    bun = fill(P["hair"], shader=rad(_P(c, s, 0 + dx * 0.4, -116), 40 * s, [P["hair_hi"], P["hair"], P["hair_sh"]],
                                     [0, 0.55, 1]))
    cv.drawPath(ellipse(bx, by, 36 * s, 29 * s), bun)
    for k in range(4):     # the twist of the bun
        p = skia.Path()
        a0 = -2.4 + k * 1.4
        p.addArc(skia.Rect.MakeXYWH(bx - (30 - 5 * k) * s, by - (22 - 4 * k) * s, (60 - 10 * k) * s,
                                    (44 - 8 * k) * s), math.degrees(a0), 150)
        cv.drawPath(p, stroke(P["hair_sh"], 1.4 * s, a=0.55))
    # a few loose strands escaping the bun
    for k, (ox, oy, L) in enumerate(((-30, -4, 26), (24, -10, 22), (34, 6, 18))):
        p = skia.Path()
        p.moveTo(bx + ox * s, by + oy * s)
        p.quadTo(bx + (ox * 1.4) * s, by + (oy - L * 0.6) * s,
                 bx + (ox * 1.2 + 6 * math.sin(t * 0.8 + k)) * s, by + (oy - L) * s)
        cv.drawPath(p, stroke(P["hair"], 1.6 * s, a=0.8))
    if st.get("pen", True):
        with Xf(cv, bx, by, rot=-32):
            cv.drawPath(rrect(20 * s, -5 * s, 42 * s, 10 * s, 4 * s), fill(P["pen"]))
            cv.drawPath(poly([(62 * s, -5 * s), (62 * s, 5 * s), (74 * s, 0)]), fill("#e8e2d6"))
            cv.drawPath(rrect(22 * s, -5 * s, 42 * s, 3.5 * s, 2 * s), fill("#ffffff", 0.3))


def _mia_hair_front(cv, c, s, P, st):
    """pulled back: a soft side-swept fringe and two loose strands at the temples"""
    t = st.get("t", 0.0)
    turn = st.get("turn", 0.0)
    dx = turn * 13
    sw = wobble(t, 0.3, 1.6, 2.0)
    hs = lin(_P(c, s, 0, -90), _P(c, s, 0, 10), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.4, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-56 + dx * 0.4, -8), (-60 + dx * 0.5, -40), (-40 + dx * 0.8, -78), (dx, -92), (40 + dx * 0.9, -78),
           (60 + dx * 0.5, -40), (56 + dx * 0.3, -8), (50 + dx * 0.6, -32), (30 + dx, -46), (6 + dx, -40),
           (-18 + dx, -30), (-40 + dx * 0.7, -26)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    # the side-swept fringe falling from the parting, over her left brow
    fr = [(18 + dx, -84), (-10 + dx, -70), (-36 + dx * 0.8, -46), (-50 + dx * 0.6, -18), (-44 + dx * 0.6, -28),
          (-26 + dx, -40), (-2 + dx, -52), (22 + dx, -66)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in fr], tension=0.5), hp)
    for k in range(4):
        p = skia.Path()
        p.moveTo(*_P(c, s, 14 + dx - 6 * k, -80 + 3 * k))
        p.quadTo(*_P(c, s, -16 + dx - 6 * k, -58 + 4 * k), *_P(c, s, -40 + dx * 0.7 - 2 * k, -24 - 2 * k))
        cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.45))
    # the parting and the combed-back lines to the bun
    for k in range(5):
        x0 = 20 + 9 * k
        p = skia.Path()
        p.moveTo(*_P(c, s, x0 + dx, -60 + 4 * k))
        p.quadTo(*_P(c, s, x0 * 0.6 + dx, -84), *_P(c, s, 6 + dx * 0.5, -92))
        cv.drawPath(p, stroke(P["hair_sh"], 1.0 * s, a=0.35))
    # loose strands framing the face
    for sd in (-1, 1):
        far = 1 - 0.35 * max(0.0, sd * turn)
        x0 = sd * 52 * far + dx * 0.5
        p = skia.Path()
        p.moveTo(*_P(c, s, x0, -30))
        p.cubicTo(*_P(c, s, x0 + sd * 6, 0), *_P(c, s, x0 - sd * 4 + sw, 30), *_P(c, s, x0 + sd * 2 + sw * 1.4, 58))
        cv.drawPath(p, stroke(P["hair"], 4.0 * s))
        cv.drawPath(p, stroke(P["hair_hi"], 1.2 * s, a=0.4))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -30 + dx, -70))
    sh.quadTo(*_P(c, s, 6 + dx, -88), *_P(c, s, 38 + dx, -70))
    cv.drawPath(sh, stroke(P["hair_hi"], 5 * s, a=0.45, blur=1.5 * s))


def _curls(cv, c, s, P, pts, r, seed=0):
    for i, (x, y) in enumerate(pts):
        rr = r * (0.8 + 0.4 * hash01(seed, i))
        cx, cy = _P(c, s, x, y)
        cv.drawCircle(cx, cy, rr * s, fill(P["hair"]))
        p = skia.Path()
        p.addArc(skia.Rect.MakeXYWH(cx - rr * 0.6 * s, cy - rr * 0.6 * s, rr * 1.2 * s, rr * 1.2 * s),
                 200 + 90 * hash01(seed, i, 2), 200)
        cv.drawPath(p, stroke(P["hair_hi"], 1.5 * s, a=0.55))


def _theo_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    pts = [(-54 + dx, -30), (-58 + dx, 0), (-50, 30), (50, 30), (58 + dx, 0), (54 + dx, -30), (dx, -92)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts]), fill(P["hair_sh"]))


def _theo_hair_front(cv, c, s, P, st):
    """short at the sides, a soft mop of dark curls on top"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    cap = [(-56 + dx * 0.4, -6), (-60 + dx * 0.5, -38), (-44 + dx * 0.8, -76), (dx, -94), (44 + dx * 0.9, -76),
           (60 + dx * 0.5, -38), (56 + dx * 0.3, -6), (50 + dx * 0.5, -36), (30 + dx, -48), (0 + dx, -50),
           (-30 + dx, -48), (-50 + dx * 0.5, -36)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), fill(P["hair_sh"]))
    pts = []
    for i in range(11):     # the curls along the hairline and over the crown
        a = math.pi * (0.06 + 0.88 * i / 10)
        pts.append((-math.cos(a) * 50 + dx * 0.9, -46 - math.sin(a) * 40 + 4 * hash01(i, 4)))
    for i in range(8):
        a = math.pi * (0.12 + 0.76 * i / 7)
        pts.append((-math.cos(a) * 34 + dx, -70 - math.sin(a) * 24))
    for i in range(4):
        pts.append((-18 + 12 * i + dx, -92 + 4 * hash01(i, 8)))
    # a curl or two falling onto the forehead
    pts += [(-10 + dx, -40), (6 + dx, -36), (18 + dx, -42)]
    _curls(cv, c, s, P, pts, 13, seed=3)
    # stubble along the jaw
    for i in range(60):
        a = math.pi * (0.1 + 0.8 * hash01(i, 1))
        rr = 0.75 + 0.22 * hash01(i, 2)
        x = -math.cos(a) * 46 * rr + dx * 1.1
        y = 30 + math.sin(a) * 34 * rr
        if abs(x - dx) < 12 and y < 50:
            continue
        cv.drawCircle(*_P(c, s, x, y), 0.8 * s, fill(P["hair"], 0.22))


# ----------------------------------------------------------------- clothes
def _steth(cv, c, s, P, dx, by):
    """the stethoscope round her neck"""
    tube = skia.Path()
    tube.moveTo(*_P(c, s, -30 + dx, 236 + by))
    tube.cubicTo(*_P(c, s, -58 + dx, 160 + by), *_P(c, s, -62 + dx, 84 + by), *_P(c, s, dx, 82 + by))
    tube.cubicTo(*_P(c, s, 62 + dx, 84 + by), *_P(c, s, 58 + dx, 150 + by), *_P(c, s, 40 + dx, 200 + by))
    cv.drawPath(tube, stroke(P["steth"], 9 * s))
    cv.drawPath(tube, stroke(P["steth_hi"], 2.5 * s, a=0.6))
    # the chest piece hanging on her left
    x, y = _P(c, s, -30 + dx, 250 + by)
    cv.drawCircle(x, y, 17 * s, fill("#b9bec6"))
    cv.drawCircle(x, y, 12 * s, fill("#dfe3e8"))
    cv.drawCircle(x - 4 * s, y - 4 * s, 4 * s, fill("#ffffff", 0.8))
    # the ear tubes on her right
    for k in (-1, 1):
        cv.drawLine(*_P(c, s, 40 + dx, 200 + by), *_P(c, s, 40 + dx + k * 12, 236 + by), stroke("#aab0b8", 4 * s))


def badge(cv, x, y, s, who="mia", day_sticker=False, rot=0.0):
    """an ID badge on a retractable reel: (x, y) the reel, s px per unit
    (the card is about 60 x 86)"""
    with Xf(cv, x, y, rot=rot):
        cv.drawCircle(0, 0, 13 * s, fill("#2c2f36"))
        cv.drawCircle(0, 0, 9 * s, fill("#f2b02a" if who == "mia" else "#9aa6c8"))
        cv.drawLine(0, 13 * s, 0, 30 * s, stroke("#20232a", 2 * s))
        with Xf(cv, 0, 30 * s):
            cv.drawPath(rrect(-32 * s, 0, 64 * s, 88 * s, 6 * s), fill("#000", 0.25, blur=3 * s))
            cv.drawPath(rrect(-30 * s, 0, 60 * s, 86 * s, 6 * s), fill("#f6f7f9"))
            cv.drawPath(rrect(-30 * s, 0, 60 * s, 18 * s, 6 * s), fill("#2b6cb0"))
            cv.drawRect(skia.Rect.MakeLTRB(-30 * s, 10 * s, 30 * s, 18 * s), fill("#2b6cb0"))
            cv.drawPath(rrect(-20 * s, 24 * s, 40 * s, 34 * s, 3 * s), fill("#c9d3de"))
            cv.drawCircle(0, 36 * s, 8 * s, fill("#8e9aa8"))
            cv.drawPath(ellipse(0, 54 * s, 14 * s, 8 * s), fill("#8e9aa8"))
            cv.drawLine(-20 * s, 66 * s, 20 * s, 66 * s, stroke("#3a3f48", 3 * s))
            cv.drawLine(-14 * s, 74 * s, 14 * s, 74 * s, stroke("#8a909a", 2 * s))
            if day_sticker:
                cv.drawPath(rrect(-30 * s, 60 * s, 60 * s, 22 * s, 3 * s), fill("#ffd23f"))
                sun_icon(cv, -18 * s, 71 * s, 4 * s, col="#e0761c")


def _scrub_top(cv, c, s, P, who, dx, by, bot=440):
    """the scrubs top: a V-neck, a chest pocket with pens.  Mia wears her
    cardigan open over hers; Theo's grey long-sleeve shows at the neck"""
    sw = 1.0 if who == "mia" else 1.12
    pts = [(-30 + dx, 86 + by), (-88 * sw + dx, 104 + by), (-126 * sw + dx, 160), (-130 * sw + dx, bot - 40),
           (-126 * sw + dx, bot), (0 + dx, bot + 4), (126 * sw + dx, bot), (130 * sw + dx, bot - 40),
           (126 * sw + dx, 160), (88 * sw + dx, 104 + by), (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts], tension=0.4)
    cv.drawPath(body, fill(P["scrub"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                  [P["scrub_hi"], P["scrub"], P["scrub_sh"]])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    under = P.get("uni") if who == "theo" else P["skin"]
    V = poly([_P(c, s, -34 + dx, 84 + by), _P(c, s, 34 + dx, 84 + by), _P(c, s, dx, 168 + by)])
    cv.drawPath(V, fill(under))
    if who == "theo":   # the round neck of the long-sleeve, inside the V
        cv.drawPath(poly([_P(c, s, -24 + dx, 84 + by), _P(c, s, 24 + dx, 84 + by), _P(c, s, dx, 104 + by)]),
                    fill(P["skin_sh"]))
    vb = skia.Path()
    vb.moveTo(*_P(c, s, -36 + dx, 84 + by))
    vb.lineTo(*_P(c, s, dx, 172 + by))
    vb.lineTo(*_P(c, s, 36 + dx, 84 + by))
    cv.drawPath(vb, stroke(P["scrub_sh"], 7 * s, cap="butt"))
    # the chest pocket on his/her left (screen right), pens in it
    px, py = 62 + dx, 190
    for k, col in enumerate(("#d23a3a", "#1a1a1a", "#2a5fb0")):
        cv.drawPath(rrect(*_P(c, s, px - 22 + 13 * k, py - 26 - 6 * (k % 2)), 7 * s, 40 * s, 3 * s), fill(col))
    cv.drawPath(rrect(*_P(c, s, px - 30, py), 60 * s, 70 * s, 6 * s), fill(P["scrub_sh"], 0.55))
    cv.drawLine(*_P(c, s, px - 30, py + 2), *_P(c, s, px + 30, py + 2), stroke(P["scrub_hi"], 2 * s, a=0.7))
    cv.drawLine(*_P(c, s, dx, 172 + by), *_P(c, s, dx, bot), stroke(P["scrub_sh"], 1.5 * s, a=0.3))
    cv.restore()
    return sw


def _cardigan(cv, c, s, P, dx, by, bot=440):
    """her mustard cardigan, open over the scrubs"""
    for sd in (-1, 1):
        pts = [(sd * 26 + dx, 86 + by), (sd * 88 + dx, 102 + by), (sd * 130 + dx, 160), (sd * 134 + dx, bot),
               (sd * 64 + dx, bot), (sd * 54 + dx, 300), (sd * 40 + dx, 170 + by)]
        p = spline([_P(c, s, x, y) for x, y in pts], tension=0.35)
        cv.drawPath(p, fill(P["cardi"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                   [P["coat_hi"], P["cardi"], P["coat_sh"]])))
        cv.save()
        cv.clipPath(p, doAntiAlias=True)
        for k in range(9):     # the knit ribs
            x = sd * (70 + 8 * k) + dx
            cv.drawLine(*_P(c, s, x, 120), *_P(c, s, x + sd * 4, bot), stroke(P["coat_sh"], 1.4 * s, a=0.35))
        cv.restore()
        band = skia.Path()     # the button band along the front edge
        band.moveTo(*_P(c, s, sd * 28 + dx, 88 + by))
        band.lineTo(*_P(c, s, sd * 42 + dx, 172 + by))
        band.quadTo(*_P(c, s, sd * 52 + dx, 260), *_P(c, s, sd * 62 + dx, bot))
        cv.drawPath(band, stroke(P["coat_hi"], 9 * s, a=0.8))
        cv.drawPath(band, stroke(P["coat_sh"], 1.4 * s, a=0.6))
        if sd < 0:
            for k in range(3):
                cv.drawCircle(*_P(c, s, sd * 50 + dx, 230 + 70 * k), 5 * s, fill("#8a5a1a"))


def _torso(cv, c, s, P, who, dx, by, st):
    bot = st.get("bot", 440)
    _scrub_top(cv, c, s, P, who, dx, by, bot)
    if who == "mia":
        _cardigan(cv, c, s, P, dx, by, bot)
        if st.get("steth", True):
            _steth(cv, c, s, P, dx, by)
        sx, sy = _P(c, s, -86 + dx, 168)          # the sun pin on the cardigan
        sun_icon(cv, sx, sy, 8 * s, col="#ffcf3a", face=s > 0.6)
        badge(cv, *_P(c, s, 92 + dx, 150 + by), s * 0.9, "mia")
    else:
        sx, sy = _P(c, s, -78 + dx, 160)          # the moon pin
        moon_icon(cv, sx, sy, 10 * s, col="#e8ecff", outline="#8a94b8")
        badge(cv, *_P(c, s, -64 + dx, 200 + by), s * 0.9, "theo", day_sticker=st.get("day_badge", False))
        for sd in (-1, 1):   # the short scrub sleeves over the long-sleeve
            cv.drawPath(ellipse(*_P(c, s, sd * 118 + dx, 150 + by), 34 * s, 46 * s), fill(P["scrub"]))
            cv.drawPath(ellipse(*_P(c, s, sd * 118 + dx, 150 + by), 34 * s, 46 * s), stroke(P["scrub_sh"], 2 * s))


# ----------------------------------------------------------------- props held
def paper_cup(cv, x, y, s, doodle="moon", steam=0.0, t=0.0, rot=0.0, lid=True):
    """a takeaway coffee, (x, y) the middle of the cup, s px per unit (about
    90 wide, 150 tall); doodle: 'moon' | 'sun' | None, drawn in marker"""
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(ellipse(6 * s, 80 * s, 50 * s, 10 * s), fill("#000", 0.25, blur=6 * s))
        body = poly([(-44 * s, -60 * s), (44 * s, -60 * s), (34 * s, 76 * s), (-34 * s, 76 * s)])
        cv.drawPath(body, fill("#f4efe6", shader=lin((-44 * s, 0), (44 * s, 0), ["#d8d1c4", "#f8f4ec", "#cfc7b8"],
                                                    [0, 0.4, 1])))
        sl = poly([(-42 * s, -24 * s), (42 * s, -24 * s), (38 * s, 30 * s), (-38 * s, 30 * s)])
        cv.drawPath(sl, fill("#a8774a"))
        cv.drawPath(sl, stroke("#8a5e38", 1.5 * s))
        ink = "#1f2a4a"
        if doodle == "moon":
            moon_icon(cv, 0, 3 * s, 15 * s, col="#f6f0e0", outline=ink)
            cv.drawPath(star_path(20 * s, -10 * s, 5 * s), fill("#f6f0e0"))
        elif doodle == "sun":
            sun_icon(cv, 0, 3 * s, 11 * s, col="#ffd23f", face=True)
        if lid:
            cv.drawPath(rrect(-50 * s, -76 * s, 100 * s, 18 * s, 8 * s), fill("#ece8e0"))
            cv.drawPath(rrect(-40 * s, -88 * s, 80 * s, 14 * s, 6 * s), fill("#e2ddd2"))
            cv.drawPath(rrect(-50 * s, -76 * s, 100 * s, 18 * s, 8 * s), stroke("#bdb6a8", 1.5 * s))
            cv.drawCircle(18 * s, -82 * s, 4 * s, fill("#5a4a3a"))
        if steam > 0:
            for k in range(3):
                ph = (t * 0.5 + k / 3) % 1.0
                p = skia.Path()
                x0 = (-14 + 14 * k) * s
                p.moveTo(x0, -92 * s - ph * 30 * s)
                for j in range(1, 5):
                    p.lineTo(x0 + 7 * s * math.sin(j * 1.4 + t * 2 + k), -92 * s - ph * 30 * s - j * 16 * s)
                cv.drawPath(p, stroke("#ffffff", 5 * s, a=steam * 0.35 * math.sin(math.pi * ph), blur=3 * s))


def clementine(cv, x, y, s, face="smile", rot=0.0, leaf=True):
    """a clementine with a face drawn on in marker; s px per unit (about 80 across)"""
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(ellipse(5 * s, 38 * s, 38 * s, 8 * s), fill("#000", 0.25, blur=5 * s))
        cv.drawPath(ellipse(0, 0, 42 * s, 38 * s), fill("#f08a1c", shader=rad((-14 * s, -14 * s), 56 * s,
                                                                             ["#ffb34a", "#f08a1c", "#c8650e"],
                                                                             [0, 0.5, 1])))
        for i in range(14):
            cv.drawCircle((hash01(i, 1) - 0.5) * 60 * s, (hash01(i, 2) - 0.5) * 50 * s, 1.2 * s,
                          fill("#c8650e", 0.5))
        cv.drawPath(ellipse(-14 * s, -16 * s, 10 * s, 6 * s), fill("#ffffff", 0.35, blur=2 * s))
        if leaf:
            cv.drawCircle(0, -36 * s, 4 * s, fill("#5a7a2a"))
            with Xf(cv, 8 * s, -42 * s, rot=40):
                cv.drawPath(ellipse(0, 0, 14 * s, 6 * s), fill("#4f8a3a"))
        ink = "#2a1a10"
        w = max(1.2, 2.6 * s)
        if face == "smile":
            for sd in (-1, 1):
                cv.drawCircle(sd * 12 * s, -4 * s, 3.5 * s, fill(ink))
            m = skia.Path()
            m.moveTo(-14 * s, 10 * s)
            m.quadTo(0, 24 * s, 14 * s, 10 * s)
            cv.drawPath(m, stroke(ink, w))
        elif face == "sleepy":
            for sd in (-1, 1):
                m = skia.Path()
                m.moveTo(sd * 12 * s - 7 * s, -4 * s)
                m.quadTo(sd * 12 * s, 2 * s, sd * 12 * s + 7 * s, -4 * s)
                cv.drawPath(m, stroke(ink, w))
            cv.drawCircle(0, 14 * s, 4 * s, stroke(ink, w))
            PP._text(cv, "z", 30 * s, -20 * s, SANS_B, 16 * s, ink)
        elif face == "wow":
            for sd in (-1, 1):
                cv.drawCircle(sd * 12 * s, -6 * s, 4.5 * s, fill(ink))
            cv.drawPath(ellipse(0, 14 * s, 6 * s, 8 * s), stroke(ink, w))
        elif face == "wink":
            cv.drawCircle(-12 * s, -4 * s, 3.5 * s, fill(ink))
            cv.drawLine(6 * s, -4 * s, 18 * s, -4 * s, stroke(ink, w))
            m = skia.Path()
            m.moveTo(-14 * s, 10 * s)
            m.quadTo(0, 22 * s, 14 * s, 8 * s)
            cv.drawPath(m, stroke(ink, w))
        elif face == "heart":
            for sd in (-1, 1):
                hx, hy = sd * 12 * s, -4 * s
                hp = skia.Path()
                hp.moveTo(hx, hy + 5 * s)
                hp.cubicTo(hx - 8 * s, hy - 2 * s, hx - 3 * s, hy - 8 * s, hx, hy - 3 * s)
                hp.cubicTo(hx + 3 * s, hy - 8 * s, hx + 8 * s, hy - 2 * s, hx, hy + 5 * s)
                cv.drawPath(hp, fill("#c8283a"))
            m = skia.Path()
            m.moveTo(-14 * s, 10 * s)
            m.quadTo(0, 24 * s, 14 * s, 10 * s)
            cv.drawPath(m, stroke(ink, w))


def sticky_small(cv, x, y, s, who="his", rot=0.0, lines=None, a=1.0, lift=0.0):
    """a sticky note seen small (about 100 x 100 units): blue for his, yellow
    for hers; lines are scribbled (or written if s is big enough)"""
    col = "#9fd0f5" if who == "his" else "#ffe36a"
    ink = "#1d2c52" if who == "his" else "#8a2f45"
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(rrect(-50 * s + 3 * s, -50 * s + 5 * s, 100 * s, 100 * s, 2 * s),
                    fill("#000", 0.22 * a, blur=4 * s))
        p = skia.Path()
        p.moveTo(-50 * s, -50 * s)
        p.lineTo(50 * s, -50 * s)
        p.lineTo(50 * s, 50 * s - lift * 10 * s)
        p.quadTo(0, 54 * s + lift * 6 * s, -50 * s, 50 * s - lift * 4 * s)
        p.close()
        cv.drawPath(p, fill(col, a))
        cv.drawRect(skia.Rect.MakeLTRB(-50 * s, -50 * s, 50 * s, -34 * s), fill(shade(col, 0.93), a))
        if lines:
            CF.handwriting(cv, lines, 0, -6 * s, HIS_FONT if who == "his" else HER_FONT, 22 * s, ink,
                           align="center", alpha=a, seed=int(x + y) % 97)
        else:
            for k in range(3):
                L = (60 - 18 * hash01(x, y, k)) * s
                cv.drawLine(-L / 2, (-14 + 18 * k) * s, L / 2, (-14 + 18 * k) * s, stroke(ink, 3.2 * s, a=0.6 * a))
        if who == "his":
            moon_icon(cv, 32 * s, 34 * s, 7 * s, col=ink, a=0.8 * a)
        else:
            sun_icon(cv, 32 * s, 34 * s, 5 * s, col="#e0761c", a=0.85 * a)


# ----------------------------------------------------------------- arms
def _sl(P, who):
    if who == "mia":
        return P["cardi"], P["coat_sh"], P["coat_sh"]
    return P["uni"], P["uni_sh"], P["uni_sh"]


def _arms_n(cv, c, s, P, st, who, dx, by, phase="post"):
    """the nurses' own poses; anything else goes to toon_bus's arms.
    phase 'pre' is drawn before the head (a hand behind the neck)"""
    arms = st.get("arms", "none")
    k = ease_out(clamp(st.get("k", 1.0)))
    t = st.get("t", 0.0)
    sl, sl_sh, cuff = _sl(P, who)
    sw = 1.0 if who == "mia" else 1.12
    L = (-100 * sw + dx, 150 + by)
    R = (100 * sw + dx, 150 + by)
    arm = PP._arm
    if arms == "neck":
        if phase == "pre":
            # his right hand (screen left) behind his neck, elbow out
            arm(cv, c, s, L, (lerp(-150, -170, k) + dx, lerp(330, 60, k)), (lerp(-90, -40, k) + dx, lerp(450, 70, k)),
                P, sl, sl_sh, cuff, hand_rot=lerp(160, 40, k), open_k=0.5)
            return
        arm(cv, c, s, R, (132 + dx, 330), (60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=-160, open_k=0.2, flip=True)
        # the elbow over the shoulder, in front
        e = _P(c, s, lerp(-150, -170, k) + dx, lerp(330, 60, k))
        cv.drawCircle(*e, 26 * s, fill(sl))
        return
    if phase == "pre":
        return
    if arms == "coffees":
        hy = lerp(440, 300, k)
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 150 + dx, 340), (sd * 74 + dx, hy + 20), P, sl, sl_sh, cuff,
                hand_rot=sd * -60, open_k=0.15, flip=sd > 0)
        for sd in (-1, 1):
            cx, cy = _P(c, s, sd * 74 + dx, hy - 40)
            paper_cup(cv, cx, cy, s * 0.95, doodle="sun" if sd < 0 else "moon", steam=st.get("steam", 1.0), t=t,
                      rot=sd * 4)
            cv.drawPath(ellipse(*_P(c, s, sd * 74 - sd * 30 + dx, hy - 30), 11 * s, 16 * s), fill(P["skin"]))
            cv.drawPath(ellipse(*_P(c, s, sd * 74 - sd * 30 + dx, hy - 30), 11 * s, 16 * s),
                        stroke(P["skin_sh"], 1.2 * s))
        return
    if arms == "cup":
        arm(cv, c, s, L, (-132 + dx, 330), (-60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
        hy = lerp(440, 290, k)
        arm(cv, c, s, R, (150 + dx, 340), (60 + dx, hy + 20), P, sl, sl_sh, cuff, hand_rot=-60, open_k=0.15, flip=True)
        cx, cy = _P(c, s, 60 + dx, hy - 40)
        paper_cup(cv, cx, cy, s * 0.95, doodle=st.get("doodle", "moon"), steam=st.get("steam", 1.0), t=t, rot=4)
        cv.drawPath(ellipse(*_P(c, s, 30 + dx, hy - 30), 11 * s, 16 * s), fill(P["skin"]))
        return
    if arms in ("mouth", "mouth1"):
        u = ease_io(k)
        both = arms == "mouth"
        for sd, shp in ((-1, L), (1, R)):
            if not both and sd < 0:
                arm(cv, c, s, shp, (-132 + dx, 330), (-60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
                continue
            hx = lerp(sd * 60, sd * 16, u) + dx * 1.1
            hy = lerp(450, 96, u)
            arm(cv, c, s, shp, (sd * lerp(140, 120, u) + dx, lerp(330, 250, u)), (hx, hy), P, sl, sl_sh, cuff,
                hand_rot=lerp(sd * -160, sd * -12, u), open_k=lerp(0.2, 0.7, u), flip=sd > 0)
        return
    if arms == "chest":
        u = ease_io(k)
        col = st.get("note_col", "#9fd0f5")
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 140 + dx, 330), (lerp(sd * 60, sd * 26, u) + dx, lerp(450, 250, u)), P, sl, sl_sh,
                cuff, hand_rot=lerp(sd * -160, sd * -70, u), open_k=0.3, flip=sd > 0)
        if u > 0.3:
            with Xf(cv, *_P(c, s, dx, lerp(400, 222, u)), rot=-6):
                cv.drawPath(rrect(-42 * s, -42 * s, 84 * s, 84 * s, 2 * s), fill(col))
        return
    if arms == "sticky":
        # one hand holding a sticky note up in front of her, reading it (we see its back)
        u = ease_out(k)
        arm(cv, c, s, L, (-132 + dx, 330), (-60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
        hx, hy = lerp(60, 30, u) + dx, lerp(450, 300, u)
        arm(cv, c, s, R, (150 + dx, 330), (hx, hy), P, sl, sl_sh, cuff, hand_rot=lerp(-160, -20, u), open_k=0.2,
            flip=True)
        col = st.get("note_col", "#9fd0f5")
        with Xf(cv, *_P(c, s, hx - 10, hy - 70), rot=-4):
            cv.drawPath(rrect(-48 * s, -48 * s, 96 * s, 96 * s, 2 * s), fill(shade(col, 0.92)))
            cv.drawPath(rrect(-48 * s, -48 * s, 96 * s, 96 * s, 2 * s), stroke(shade(col, 0.8), 1.5 * s))
        cv.drawPath(ellipse(*_P(c, s, hx - 26, hy - 30), 10 * s, 14 * s), fill(P["skin"]))
        return
    if arms == "steth":       # one hand on the stethoscope's chest piece, the other down
        arm(cv, c, s, R, (132 + dx, 330), (60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=-160, open_k=0.2, flip=True)
        arm(cv, c, s, L, (-150 + dx, 360), (-44 + dx, 290), P, sl, sl_sh, cuff, hand_rot=60, open_k=0.25)
        return
    if arms == "side":
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 142 + dx, 300), (sd * 132 + dx, 430), P, sl, sl_sh, cuff, hand_rot=sd * 172,
                open_k=0.3, flip=sd > 0)
        return
    if arms == "facepalm":     # head in her hands (the worst shift)
        u = ease_io(k)
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 120 + dx, lerp(330, 300, u)), (sd * lerp(60, 44, u) + dx, lerp(450, 70, u)), P, sl,
                sl_sh, cuff, hand_rot=lerp(sd * -160, sd * -8, u), open_k=0.75, flip=sd > 0)
        return
    who_b = "ellie" if who == "mia" else "driver"
    B._arms(cv, c, s, P, st, who_b, dx, by)


# ----------------------------------------------------------------- the bust (front)
def bust(cv, x, y, s, st):
    """Mia or Theo from the waist up, face centre at (x, y), s px per unit.
    st: who, arms (see _arms_n), k, the face keys of toon_chars (turn, look,
    lookv, smile, mouth, brow, brow_up, tear, blush, blink, eyes_closed),
    tilt, wink, bot, pal_over, day_badge, steth"""
    who = st.get("who", "mia")
    P = pal(who, st.get("pal_over"))
    female = who == "mia"
    t = st.get("t", 0.0)
    c = (x, y + st.get("bounce", 0.0))
    st = dict(st)
    st.setdefault("blink", blink_curve(t + (1.7 if female else 0.4), 2.9 if female else 1.1))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    if female:
        _mia_hair_back(cv, c, s, P, st)
    else:
        _theo_hair_back(cv, c, s, P, st)
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
    _torso(cv, c, s, P, who, dx, by, st)
    _arms_n(cv, c, s, P, st, who, dx, by, phase="pre")
    tilt = st.get("tilt", 0.0)
    pv = _P(c, s, dx * 0.5, 60)
    with Xf(cv, *pv, rot=tilt):
        cv.translate(-pv[0], -pv[1])
        if not female:
            for sd in (-1, 1):   # ears
                if sd * turn < 0.35:
                    cv.drawPath(ellipse(*_P(c, s, sd * 53 + dx * 0.2, 6), 9 * s, 16 * s), fill(P["skin_sh"]))
        C.head(cv, c, s, P, st, female=female)
        if female:
            _mia_hair_front(cv, c, s, P, st)
        else:
            _theo_hair_front(cv, c, s, P, st)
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
    _arms_n(cv, c, s, P, st, who, dx, by, phase="post")


# ----------------------------------------------------------------- the bust (back)
def back_bust(cv, x, y, s, st):
    """the same two from behind.  st: who, peek (-1..1), arms ('none' | 'side'
    | 'reach' | 'front' | 'wave'), k, side (+1 = screen right), bag"""
    who = st.get("who", "mia")
    P = pal(who, st.get("pal_over"))
    t = st.get("t", 0.0)
    c = (x, y)
    peek = st.get("peek", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    if who == "mia":
        col, col_hi, col_sh = P["cardi"], P["coat_hi"], P["coat_sh"]
        sw = 1.0
    else:
        col, col_hi, col_sh = P["scrub"], P["scrub_hi"], P["scrub_sh"]
        sw = 1.12
    arms = st.get("arms", "side")
    k = ease_out(clamp(st.get("k", 1.0)))
    sd = st.get("side", 1)
    slc, slc_sh = (P["cardi"], P["coat_sh"]) if who == "mia" else (P["uni"], P["uni_sh"])

    def arm_line(a, e, h, w=44):
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, *h))
        cv.drawPath(p, stroke(slc_sh, (w + 8) * s))
        cv.drawPath(p, stroke(slc, w * s))

    # arms that pass in front of the body are drawn first (hidden by it)
    if arms in ("front", "reach"):
        for q in (-1, 1):
            if arms == "reach" and q == sd:
                continue
            arm_line((q * 100 * sw, 150 + by), (q * 150 * sw, 320), (q * 70, 380))
    bot = 500 if who == "mia" else 440      # her cardigan is longer than the scrubs
    pts = [(-30, 86 + by), (-88 * sw, 104 + by), (-124 * sw, 160 + by), (-128 * sw, bot - 40), (-124 * sw, bot),
           (0, bot + 4), (124 * sw, bot), (128 * sw, bot - 40), (124 * sw, 160 + by), (88 * sw, 104 + by),
           (30, 86 + by)]
    body = spline([_P(c, s, px, py) for px, py in pts], tension=0.4)
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [col_hi, col, col_sh])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    if who == "mia":
        for kx in range(14):
            xx = -120 + 18 * kx
            cv.drawLine(*_P(c, s, xx, 120), *_P(c, s, xx, bot), stroke(col_sh, 1.3 * s, a=0.3))
        cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, -130, bot - 26), *_P(c, s, 130, bot + 6)), fill(col_sh, 0.5))
    else:
        for q in (-1, 1):
            cv.drawPath(ellipse(*_P(c, s, q * 118, 150 + by), 34 * s, 46 * s), fill(P["scrub"]))
            cv.drawPath(ellipse(*_P(c, s, q * 118, 150 + by), 34 * s, 46 * s), stroke(P["scrub_sh"], 2 * s))
    cv.drawLine(*_P(c, s, 0, 130), *_P(c, s, 0, 440), stroke(col_sh, 2 * s, a=0.35))
    cv.restore()
    if st.get("bag"):
        strap = skia.Path()
        strap.moveTo(*_P(c, s, -70, 100 + by))
        strap.lineTo(*_P(c, s, 110, 420))
        cv.drawPath(strap, stroke("#5a3a2a", 12 * s))
    if arms == "side":
        for q in (-1, 1):
            arm_line((q * 100 * sw, 150 + by), (q * 140 * sw, 300), (q * 132, 430))
            cv.drawPath(ellipse(*_P(c, s, q * 132, 452), 22 * s, 28 * s), fill(P["skin_sh"]))
    elif arms == "reach":      # one hand up on the locker door in front of her
        arm_line((-sd * 100 * sw, 150 + by), (-sd * 140 * sw, 300), (-sd * 132, 430))
        cv.drawPath(ellipse(*_P(c, s, -sd * 132, 452), 22 * s, 28 * s), fill(P["skin_sh"]))
        hx, hy = st.get("hand", (sd * 190, lerp(400, 120, k)))
        arm_line((sd * 100 * sw, 150 + by), (lerp(sd * 150, sd * 200, k), lerp(320, 220, k)), (hx, hy + 30))
        cv.drawPath(ellipse(*_P(c, s, hx, hy), 24 * s, 30 * s), fill(P["skin"]))
        cv.drawPath(ellipse(*_P(c, s, hx, hy), 24 * s, 30 * s), stroke(P["skin_sh"], 1.5 * s))
    elif arms == "wave":
        wv = math.sin(t * 9.0) * 16 * k
        hx, hy = lerp(sd * 130, sd * 190 + wv, k), lerp(400, 30, k)
        arm_line((-sd * 100 * sw, 150 + by), (-sd * 140 * sw, 300), (-sd * 132, 430))
        arm_line((sd * 100 * sw, 150 + by), (lerp(sd * 136, sd * 200, k), lerp(300, 170, k)), (hx, hy + 20))
        PP.hand(cv, *_P(c, s, hx, hy + 20), s * 0.95, sd * 8 + wv * 0.5, P, open_k=0.95, flip=sd < 0)
    elif arms == "hold":       # holding hands with someone at her side (side = where they are)
        arm_line((-sd * 100 * sw, 150 + by), (-sd * 140 * sw, 300), (-sd * 132, 430))
        cv.drawPath(ellipse(*_P(c, s, -sd * 132, 452), 22 * s, 28 * s), fill(P["skin_sh"]))
        arm_line((sd * 100 * sw, 150 + by), (sd * 150 * sw, 300), (sd * 200, 420))
        cv.drawPath(ellipse(*_P(c, s, sd * 214, 440), 26 * s, 26 * s), fill(P["skin_sh"]))
    # the collar
    if who == "mia":
        cv.drawPath(rrect(*_P(c, s, -46, 82 + by), 92 * s, 24 * s, 10 * s), fill(col_sh))
    else:
        cv.drawPath(rrect(*_P(c, s, -36, 82 + by), 72 * s, 18 * s, 8 * s), fill(P["uni"]))
    # the neck and the back of the head
    cv.drawPath(rrect(*_P(c, s, -18 + peek * 6, 30), 36 * s, 60 * s, 14 * s), fill(P["skin_sh"]))
    hx = peek * 8
    for q in (-1, 1):   # ears
        if q * peek > -0.5:
            cv.drawPath(ellipse(*_P(c, s, q * 54 + hx * 0.4, 4), 9 * s, 16 * s), fill(P["skin_sh"]))
    if who == "mia":
        hair = [(-56 + hx, -36), (-60 + hx, 0), (-52, 30), (-30, 44), (30, 44), (52, 30), (60 + hx, 0), (56 + hx, -36),
                (hx, -92)]
        hp = spline([_P(c, s, px, py) for px, py in hair])
        cv.drawPath(hp, fill(P["hair"], shader=lin(_P(c, s, 0, -92), _P(c, s, 0, 44), [P["hair_hi"], P["hair"],
                                                                                      P["hair_sh"]])))
        for kx in range(9):     # combed up towards the bun
            xx = -48 + 12 * kx
            ln = skia.Path()
            ln.moveTo(*_P(c, s, xx * 1.05 + hx * 0.5, 38))
            ln.quadTo(*_P(c, s, xx * 1.1 + hx, -20), *_P(c, s, xx * 0.3 + hx, -84))
            cv.drawPath(ln, stroke(P["hair_sh"], 1.2 * s, a=0.45))
        bx, by2 = _P(c, s, hx * 0.8, -100)
        with Xf(cv, bx, by2, rot=-32):
            cv.drawPath(rrect(-62 * s, -5 * s, 124 * s, 10 * s, 4 * s), fill(P["pen"]))
        cv.drawPath(ellipse(bx, by2, 38 * s, 31 * s), fill(P["hair"], shader=rad((bx - 8 * s, by2 - 8 * s), 40 * s,
                                                                                 [P["hair_hi"], P["hair"],
                                                                                  P["hair_sh"]])))
        for kk in range(3):
            p = skia.Path()
            p.addArc(skia.Rect.MakeXYWH(bx - (28 - 7 * kk) * s, by2 - (22 - 5 * kk) * s, (56 - 14 * kk) * s,
                                        (44 - 10 * kk) * s), 200 + 50 * kk, 170)
            cv.drawPath(p, stroke(P["hair_sh"], 1.4 * s, a=0.5))
        with Xf(cv, bx, by2, rot=-32):
            cv.drawPath(rrect(24 * s, -5 * s, 38 * s, 10 * s, 4 * s), fill(P["pen"]))
            cv.drawPath(poly([(62 * s, -5 * s), (62 * s, 5 * s), (74 * s, 0)]), fill("#e8e2d6"))
            cv.drawPath(rrect(-62 * s, -5 * s, 18 * s, 10 * s, 3 * s), fill("#f2f2f2"))
    else:
        hair = [(-54 + hx, -30), (-56 + hx, 4), (-46, 30), (0, 38), (46, 30), (56 + hx, 4), (54 + hx, -30), (hx, -94)]
        hp = spline([_P(c, s, px, py) for px, py in hair])
        cv.drawPath(hp, fill(P["hair_sh"]))
        pts = []
        for i in range(12):
            a = math.pi * (0.0 + 1.0 * i / 11)
            pts.append((-math.cos(a) * 50 + hx, -30 - math.sin(a) * 56))
        for i in range(8):
            a = math.pi * (0.1 + 0.8 * i / 7)
            pts.append((-math.cos(a) * 30 + hx, -40 - math.sin(a) * 36))
        pts += [(-20 + hx, -6), (0 + hx, -10), (20 + hx, -6)]
        _curls(cv, c, s, P, pts, 14, seed=5)


# ----------------------------------------------------------------- full length
def _legs_n(cv, c, s, P, pose, ph=0.0, k=0.0):
    """pose: 'stand' | 'walk' (ph: step phase) | 'sit' (on a bench: knees
    toward us) | 'lean' (one foot crossed over the other)"""
    lw = 80
    leg_c, leg_sh = P["pants"], P["pants_sh"]
    shoe, shoe_sh = P["shoes"], P["shoes_sh"]
    for j, sd in enumerate((-1, 1)):
        hip = (sd * 44, 430)
        if pose == "walk":
            a = math.sin(2 * math.pi * ph + (0 if sd < 0 else math.pi))
            foot = (sd * 30 + a * 110, 1030 - max(0.0, -math.cos(2 * math.pi * ph + (0 if sd < 0 else math.pi))) * 40)
            knee = ((hip[0] + foot[0]) / 2 + 16, 730)
        elif pose == "sit":
            knee = (sd * 62, 520)
            foot = (sd * 66, 790)
        elif pose == "lean":
            foot = (sd * 34 if sd < 0 else -60, 1030)
            knee = (sd * 40 if sd < 0 else 10, 730)
        else:
            foot = (sd * 38, 1030)
            knee = (sd * 40, 730)
        p = skia.Path()
        p.moveTo(*_P(c, s, *hip))
        p.lineTo(*_P(c, s, *knee))
        p.lineTo(*_P(c, s, *foot))
        cv.drawPath(p, stroke(leg_sh, (lw + 8) * s, cap="butt"))
        cv.drawPath(p, stroke(leg_c, lw * s, cap="butt"))
        if pose == "sit":    # the thighs coming toward us, the knees
            cv.drawPath(ellipse(*_P(c, s, sd * 58, 556), 44 * s, 18 * s), fill("#000", 0.25, blur=6 * s))
            cv.drawPath(ellipse(*_P(c, s, sd * 58, 490), 54 * s, 62 * s), fill(leg_sh))
            cv.drawPath(ellipse(*_P(c, s, sd * 58, 488), 50 * s, 58 * s), fill(leg_c, shader=rad(
                _P(c, s, sd * 54, 470), 64 * s, [shade(leg_c, 1.12), leg_c, leg_sh], [0, 0.6, 1])))
        # the hem, then the shoe (white trainers for her, grey for him)
        cv.drawLine(*_P(c, s, foot[0] - 40, foot[1] - 30), *_P(c, s, foot[0] + 40, foot[1] - 30),
                    stroke(leg_sh, 10 * s))
        cv.drawPath(ellipse(*_P(c, s, foot[0] + 10, foot[1] + 4), 50 * s, 26 * s), fill(shoe))
        cv.drawPath(ellipse(*_P(c, s, foot[0] + 10, foot[1] + 20), 50 * s, 10 * s), fill(shoe_sh))
        cv.drawLine(*_P(c, s, foot[0] - 16, foot[1] - 6), *_P(c, s, foot[0] + 26, foot[1] - 10),
                    stroke(shoe_sh, 2.4 * s, a=0.8))


def figure(cv, x, y, s, st):
    """full length: legs plus the bust (front or back); face centre at (x, y)
    st: as bust/back_bust plus view ('front'|'back'), pose, ph"""
    who = st.get("who", "mia")
    P = pal(who, st.get("pal_over"))
    pose = st.get("pose", "stand")
    bob = 0.0
    if pose == "walk":
        bob = -abs(math.sin(2 * math.pi * st.get("ph", 0.0))) * 10
    c = (x, y + bob * s)
    if st.get("shadow", True):
        fy = y + (790 if pose == "sit" else 1050) * s
        cv.drawPath(ellipse(x + 20 * s, fy, 150 * s, 26 * s), fill("#000", 0.25, blur=14 * s))
    _legs_n(cv, c, s, P, pose, st.get("ph", 0.0), st.get("k", 0.0))
    if who == "mia" and st.get("view", "front") == "front" and pose != "sit":   # the cardigan's hem
        for sd in (-1, 1):
            hem = poly([_P(c, s, sd * 134, 420), _P(c, s, sd * 62, 420), _P(c, s, sd * 64, 500),
                        _P(c, s, sd * 140, 494)])
            cv.drawPath(hem, fill(P["cardi"], shader=lin(_P(c, s, 0, 420), _P(c, s, 0, 500),
                                                         [P["cardi"], P["coat_sh"]])))
    if st.get("view", "front") == "back":
        back_bust(cv, x, c[1], s, st)
    else:
        bust(cv, x, c[1], s, st)


# ================================================================= the locker room
# world units: a locker is 150 wide and 1000 tall (about 30 x 180 cm)
LW, LH = 150.0, 1000.0
LTOP, LBOT = 470.0, 1480.0 - 10.0     # the lockers' top and bottom (LBOT = LTOP + LH)
LBOT = LTOP + LH
FLOOR_Y = 1520.0          # where the wall meets the floor
FEET_Y = 1570.0           # where people standing at the lockers stand
FIG_S = 0.86              # a person standing at the lockers
DOOR_X = (-330.0, -60.0)  # the STAFF ONLY door


def lx(n):
    """the left edge of locker n"""
    return 465.0 + LW * (n - 117)


LOCKER_COL = ("#8ea3b6", "#a9bccc", "#6c8196")     # face, highlight, shadow
SHELF_TOP, SHELF_BOT, RAIL_Y = 232.0, 700.0, 290.0  # inside 117, from its top


def _tod(tod):
    """ambient light, the window's sky, the tube's brightness for a time of day"""
    return {
        "day": dict(amb=(1.0, 1.0, 1.02), sky=("#8cc8f0", "#d8eefa"), tube=1.0, sun=1.0),
        "morning": dict(amb=(1.02, 0.98, 0.94), sky=("#f6c88a", "#fde6c0"), tube=1.0, sun=1.0),
        "dawn": dict(amb=(0.86, 0.78, 0.82), sky=("#e88a7a", "#f8c890"), tube=0.8, sun=0.6),
        "evening": dict(amb=(0.66, 0.66, 0.8), sky=("#2a2f6a", "#7a5a8a"), tube=0.75, sun=0.0),
        "night": dict(amb=(0.46, 0.52, 0.72), sky=("#0a1030", "#1d2550"), tube=0.6, sun=0.0),
    }[tod]


def wall_clock(cv, x, y, r, h, m, a=1.0):
    cv.drawCircle(x + 6, y + 10, r, fill("#000", 0.25, blur=10))
    cv.drawCircle(x, y, r, fill("#2c3038"))
    cv.drawCircle(x, y, r * 0.9, fill("#fbfbf6"))
    for i in range(60):
        ang = math.tau * i / 60
        L = 0.14 if i % 5 == 0 else 0.06
        w = r * (0.04 if i % 5 == 0 else 0.015)
        cv.drawLine(x + math.sin(ang) * r * 0.82, y - math.cos(ang) * r * 0.82, x + math.sin(ang) * r * (0.82 - L),
                    y - math.cos(ang) * r * (0.82 - L), stroke("#22252c", w))
    hang = math.tau * ((h % 12) + m / 60) / 12
    mang = math.tau * m / 60
    cv.drawLine(x, y, x + math.sin(hang) * r * 0.48, y - math.cos(hang) * r * 0.48, stroke("#1c1f26", r * 0.07))
    cv.drawLine(x, y, x + math.sin(mang) * r * 0.7, y - math.cos(mang) * r * 0.7, stroke("#1c1f26", r * 0.045))
    sang = mang * 60
    cv.drawLine(x - math.sin(sang) * r * 0.15, y + math.cos(sang) * r * 0.15, x + math.sin(sang) * r * 0.76,
                y - math.cos(sang) * r * 0.76, stroke("#d8382e", r * 0.018))
    cv.drawCircle(x, y, r * 0.05, fill("#d8382e"))
    cv.drawPath(ellipse(x - r * 0.3, y - r * 0.45, r * 0.45, r * 0.18), fill("#ffffff", 0.35, blur=r * 0.06))


ROTA_DAYS = ["MIA", "PRIYA", "JO", "SAM", "ALEX"]
ROTA_NIGHTS = ["THEO", "LENA", "OMAR", "KIT"]


def rota_board(cv, x0, y0, w, h, move=0.0, form=False, big=False):
    """the shift rota whiteboard: DAYS on the left, NIGHTS on the right, a
    magnet per nurse.  move 0..1 slides THEO from NIGHTS to the top of DAYS,
    next to MIA.  form: the shift-swap request pinned in the corner"""
    cv.drawRect(skia.Rect.MakeXYWH(x0 + 6, y0 + 10, w, h), fill("#000", 0.2, blur=8))
    cv.drawRect(skia.Rect.MakeXYWH(x0 - 8, y0 - 8, w + 16, h + 16), fill("#b9c0c8"))
    cv.drawRect(skia.Rect.MakeXYWH(x0, y0, w, h), fill("#fbfcfd"))
    u = w / 360.0
    hx = x0 + w / 2
    cv.drawLine(hx, y0 + 20 * u, hx, y0 + h - 14 * u, stroke("#2a3f7a", 2.5 * u))
    cv.drawLine(x0 + 14 * u, y0 + 62 * u, x0 + w - 14 * u, y0 + 62 * u, stroke("#2a3f7a", 2.5 * u))
    PP._text(cv, "DAYS", x0 + w * 0.25 - 10 * u, y0 + 48 * u, SANS_B, 26 * u, "#2a3f7a")
    sun_icon(cv, x0 + w * 0.25 + 50 * u, y0 + 38 * u, 9 * u, col="#f2a81c")
    PP._text(cv, "NIGHTS", x0 + w * 0.75 - 12 * u, y0 + 48 * u, SANS_B, 26 * u, "#2a3f7a")
    moon_icon(cv, x0 + w * 0.75 + 62 * u, y0 + 38 * u, 11 * u, col="#5a6aa8")
    mw, mh = 120 * u, 32 * u
    row = 38 * u

    def mag(cx, cy, name, col):
        cv.drawPath(rrect(cx - mw / 2 + 2 * u, cy - mh / 2 + 4 * u, mw, mh, 6 * u), fill("#000", 0.25, blur=3 * u))
        cv.drawPath(rrect(cx - mw / 2, cy - mh / 2, mw, mh, 6 * u), fill(col))
        PP._text(cv, name, cx, cy + 9 * u, SANS_B, 24 * u, "#ffffff")

    days = list(ROTA_DAYS)
    for i, nm in enumerate(days):
        mag(x0 + w * 0.25, y0 + 90 * u + row * i + (row if (nm != "MIA" and move > 0.5) else 0) * ease_io(
            clamp(move * 2 - 1)), nm, "#e0961c" if nm == "MIA" else "#5a9ad0")
    for i, nm in enumerate(ROTA_NIGHTS[1:]):
        mag(x0 + w * 0.75, y0 + 90 * u + row * (i + 1) - row * ease_io(clamp(move * 2 - 0.4)) * 0.0, nm, "#4a5a9a")
    # THEO: lifted off NIGHTS, across, and down into the slot under MIA
    m = ease_io(clamp(move))
    tx = lerp(x0 + w * 0.75, x0 + w * 0.25, m)
    ty = lerp(y0 + 90 * u, y0 + 90 * u + row, m) - math.sin(math.pi * m) * 40 * u
    if 0 < move < 1:
        cv.drawPath(rrect(tx - mw / 2 - 6 * u, ty - mh / 2 - 6 * u, mw + 12 * u, mh + 12 * u, 9 * u),
                    fill("#ffe37a", 0.6 * math.sin(math.pi * m), blur=6 * u))
    mag(tx, ty, "THEO", "#4a5a9a" if move < 0.5 else "#e0961c")
    if move > 0.98:
        PP._text(cv, "♥", x0 + w * 0.25 + 78 * u, y0 + 120 * u, SANS_B, 24 * u, "#d8384a")
    # the marker in its tray
    cv.drawPath(rrect(x0 + 30 * u, y0 + h + 4 * u, 70 * u, 12 * u, 4 * u), fill("#2a3f7a"))
    if form:
        with Xf(cv, x0 + w - 30 * u, y0 + h - 40 * u, rot=8):
            cv.drawRect(skia.Rect.MakeXYWH(-50 * u, -66 * u, 100 * u, 132 * u), fill("#000", 0.25, blur=4 * u))
            cv.drawRect(skia.Rect.MakeXYWH(-52 * u, -70 * u, 100 * u, 132 * u), fill("#f7f4ea"))
            PP._text(cv, "SHIFT SWAP", -2 * u, -46 * u, SANS_B, 13 * u, "#2a2a2a")
            PP._text(cv, "REQUEST", -2 * u, -30 * u, SANS_B, 13 * u, "#2a2a2a")
            for k in range(5):
                cv.drawLine(-40 * u, (-12 + 14 * k) * u, 36 * u, (-12 + 14 * k) * u, stroke("#9aa0a8", 1.5 * u))
            moon_icon(cv, 26 * u, 44 * u, 9 * u, col="#2a3f7a")
            cv.drawCircle(-2 * u, -64 * u, 6 * u, fill("#d8382e"))


def _door_quad(x0, top, w, h, ang):
    """the four corners of a locker door hinged at x0, swung ang degrees
    toward us (a little perspective: the free edge grows as it comes closer)"""
    a = math.radians(ang)
    fx = x0 + w * math.cos(a)
    grow = 0.085 * h * math.sin(a)
    return [(x0, top), (fx, top - grow), (fx, top + h + grow), (x0, top + h)]


def _quad_matrix(w, h, quad):
    m = skia.Matrix()
    src = [skia.Point(0, 0), skia.Point(w, 0), skia.Point(w, h), skia.Point(0, h)]
    dst = [skia.Point(*q) for q in quad]
    m.setPolyToPoly(src, dst)
    return m


def door_face(cv, w, h, n, special=False, outside=True, notes=0, t=0.0):
    """a locker door in its own rect (0, 0, w, h): outside (vents, number,
    handle, stickers on 117) or inside (a mirror and the notes)"""
    face, hi, sh = LOCKER_COL
    if outside:
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, w, h), fill(face, shader=lin((0, 0), (w, 0), [hi, face, face, sh],
                                                                        [0, 0.15, 0.8, 1])))
        cv.drawRect(skia.Rect.MakeLTRB(3, 3, w - 3, h - 3), stroke(sh, 2, a=0.6))
        for k in range(6):            # the vents
            cv.drawPath(rrect(w * 0.25, 40 + 18 * k, w * 0.5, 7, 3), fill(shade(sh, 0.7)))
            cv.drawLine(w * 0.25, 47 + 18 * k, w * 0.75, 47 + 18 * k, stroke(hi, 1.2, a=0.6))
        for k in range(6):
            cv.drawPath(rrect(w * 0.25, h - 150 + 18 * k, w * 0.5, 7, 3), fill(shade(sh, 0.7)))
        # the number plate
        cv.drawPath(rrect(w * 0.5 - 30, 178, 60, 30, 4), fill("#f2f2ec"))
        cv.drawPath(rrect(w * 0.5 - 30, 178, 60, 30, 4), stroke("#6a6f78", 1.5))
        PP._text(cv, str(n), w * 0.5, 201, SANS_B, 21, "#1e2430")
        # the name card slot
        cv.drawPath(rrect(w * 0.5 - 40, 222, 80, 26, 3), fill(shade(sh, 0.85)))
        cv.drawPath(rrect(w * 0.5 - 36, 225, 72, 20, 2), fill("#f6f6f0" if special or hash01(n, 1) > 0.3 else sh))
        if special:
            sun_icon(cv, w * 0.5 - 18, 235, 5, col="#f2a81c")
            PP._text(cv, "/", w * 0.5, 241, SANS_B, 16, "#5a5f6a")
            moon_icon(cv, w * 0.5 + 18, 235, 7, col="#3a4a8a")
        elif hash01(n, 1) > 0.3:
            cv.drawLine(w * 0.5 - 24, 236, w * 0.5 + 10 + 14 * hash01(n, 2), 236, stroke("#3a3f48", 3))
        # the handle and its lock
        cv.drawPath(rrect(w - 34, 440, 16, 120, 6), fill("#3a4048"))
        cv.drawPath(rrect(w - 31, 446, 6, 108, 3), fill("#7a8290"))
        cv.drawCircle(w - 26, 590, 9, fill("#c8a24a"))
        cv.drawLine(w - 26, 584, w - 26, 596, stroke("#6a5420", 2.5))
        if special:      # her sun sticker and his moon sticker, side by side
            with Xf(cv, w * 0.36, 330, rot=-8):
                cv.drawCircle(0, 0, 26, fill("#fff7d6"))
                sun_icon(cv, 0, 0, 13, col="#f2b02a", face=True)
            with Xf(cv, w * 0.66, 340, rot=10):
                cv.drawCircle(0, 0, 26, fill("#1f2b5a"))
                moon_icon(cv, 2, 0, 16, col="#f6efc8")
                cv.drawPath(star_path(-10, -12, 4), fill("#f6efc8"))
        else:          # the odd bit of personality on the others
            r = hash01(n, 7)
            if r > 0.7:
                cv.drawCircle(w * 0.4, 330, 16, fill(["#e86a6a", "#6ab07a", "#7a8ae0"][n % 3]))
            elif r > 0.5:
                with Xf(cv, w * 0.5, 320, rot=-5):
                    cv.drawRect(skia.Rect.MakeXYWH(-26, -20, 52, 40), fill("#f4f0e4"))
                    cv.drawRect(skia.Rect.MakeXYWH(-22, -16, 44, 26), fill(["#7aa0c8", "#c88a6a", "#8ab07a"][n % 3]))
    else:
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, w, h), fill(shade(face, 0.82)))
        cv.drawRect(skia.Rect.MakeLTRB(10, 10, w - 10, h - 10), stroke(shade(face, 0.7), 3))
        cv.drawPath(rrect(w * 0.18, 60, w * 0.64, 190, 6), fill("#c8d4dc"))      # a little mirror
        cv.drawPath(rrect(w * 0.18, 60, w * 0.64, 190, 6), stroke("#5a6470", 3))
        cv.drawLine(w * 0.3, 90, w * 0.5, 130, stroke("#ffffff", 4, a=0.6))
        for i in range(min(notes, 26)):
            x = w * (0.22 + 0.56 * hash01(i, 11))
            y = 300 + 600 * hash01(i, 12)
            sticky_small(cv, x, y, 0.34, who="his" if i % 2 else "hers", rot=(hash01(i, 13) - 0.5) * 20)


def interior(cv, x0, top, st, t):
    """the inside of locker 117 (x0, top: its top-left corner, world units).
    st: top_items / bot_items (lists of dicts: kind, x (0..150), plus extras),
    glow (a soft light on a shelf), labels"""
    w, h = LW, LH
    cv.drawRect(skia.Rect.MakeXYWH(x0, top, w, h), fill("#4d5c6e", shader=lin((x0, top), (x0, top + h),
                                                                            ["#6a7a8c", "#4a5869", "#36414e"])))
    # the side walls in perspective
    cv.drawPath(poly([(x0, top), (x0 + 16, top + 14), (x0 + 16, top + h - 14), (x0, top + h)]), fill("#3a4552"))
    cv.drawPath(poly([(x0 + w, top), (x0 + w - 16, top + 14), (x0 + w - 16, top + h - 14), (x0 + w, top + h)]),
                fill("#5e6e80"))
    for k in range(5):     # the vent light from the door's slots on the back wall
        cv.drawRect(skia.Rect.MakeXYWH(x0 + 46, top + 44 + 18 * k, 58, 4), fill("#a8b8c8", 0.25))
    gl = st.get("glow", None)
    if gl:
        gy, ga = gl
        cv.drawPath(ellipse(x0 + w / 2, top + gy - 40, 80, 60), fill("#fff1c0", 0.5 * ga, blur=30))

    def shelf(y, label, sun):
        cv.drawPath(poly([(x0 + 16, top + y - 10), (x0 + w - 16, top + y - 10), (x0 + w, top + y + 2),
                          (x0, top + y + 2)]), fill("#9fb0c0"))
        cv.drawRect(skia.Rect.MakeXYWH(x0, top + y + 2, w, 12), fill("#7d8fa2"))
        cv.drawRect(skia.Rect.MakeXYWH(x0, top + y + 14, w, 8), fill("#000", 0.25, blur=4))
        if st.get("labels", True):     # a strip of masking tape on the lip, marker on it
            with Xf(cv, x0 + 46, top + y + 8, rot=-2):
                cv.drawRect(skia.Rect.MakeXYWH(-26, -7, 52, 14), fill("#efe3c4"))
                PP._text(cv, label, -4, 5, SANS_B, 10, "#2a2a2a")
                if sun:
                    sun_icon(cv, 18, -1, 3.2, col="#e0761c")
                else:
                    moon_icon(cv, 18, -1, 4, col="#2a3f7a")

    # the rail and a hook
    cv.drawLine(x0 + 16, top + RAIL_Y, x0 + w - 16, top + RAIL_Y, stroke("#c0c8d0", 4))
    cv.drawLine(x0 + 30, top + RAIL_Y, x0 + 30, top + RAIL_Y + 30, stroke("#c0c8d0", 3))
    if st.get("lanyard", True):
        p = skia.Path()
        p.moveTo(x0 + 30, top + RAIL_Y + 26)
        p.quadTo(x0 + 18, top + RAIL_Y + 160, x0 + 40, top + RAIL_Y + 200)
        cv.drawPath(p, stroke("#3a6ab0", 4))
    shelf(SHELF_TOP, "DAY", True)
    shelf(SHELF_BOT, "NIGHT", False)
    # the floor of the locker: his spare trainers
    cv.drawPath(ellipse(x0 + 52, top + h - 30, 30, 14), fill("#5d626d"))
    cv.drawPath(ellipse(x0 + 96, top + h - 28, 30, 14), fill("#5d626d"))
    for key, y in (("top_items", SHELF_TOP), ("bot_items", SHELF_BOT)):
        for it in st.get(key, []):
            shelf_item(cv, x0 + it.get("x", 75), top + y - 8, it, t)


def shelf_item(cv, x, y, it, t):
    """an object standing on a shelf at (x, y): its foot"""
    kind = it["kind"]
    if kind == "mug":        # her yellow mug with a sun on it
        cv.drawPath(rrect(x - 18, y - 40, 36, 40, 6), fill("#f2c23a"))
        cv.drawPath(ellipse(x + 20, y - 22, 9, 11), stroke("#f2c23a", 5))
        cv.drawPath(ellipse(x, y - 40, 18, 4), fill("#c8981a"))
        sun_icon(cv, x, y - 20, 5, col="#ffffff", a=0.9)
    elif kind == "cream":
        with Xf(cv, x, y - 28, rot=-6):
            cv.drawPath(rrect(-8, -26, 16, 52, 4), fill("#f4f0f2"))
            cv.drawPath(rrect(-8, 14, 16, 12, 3), fill("#e88aa8"))
    elif kind == "thermos":     # his steel bottle
        cv.drawPath(rrect(x - 12, y - 70, 24, 70, 8), fill("#9aa4b0", shader=lin((x - 12, 0), (x + 12, 0),
                                                                              ["#6a7480", "#d0d8e0", "#7a8490"])))
        cv.drawPath(rrect(x - 10, y - 82, 20, 14, 4), fill("#2a3f7a"))
    elif kind == "beanie":
        cv.drawPath(poly([(x - 30, y), (x - 26, y - 22), (x + 26, y - 26), (x + 30, y)]), fill("#2a3a5f"))
        for k in range(8):
            cv.drawLine(x - 26 + 7 * k, y - 2, x - 24 + 7 * k, y - 22, stroke("#1c2846", 1.5))
    elif kind == "sticky":       # a sticky note leaning on something or stuck to the wall
        sticky_small(cv, x, y - it.get("h", 30), it.get("s", 0.36), who=it.get("who", "his"), rot=it.get("rot", -4),
                     lines=it.get("lines"), lift=it.get("lift", 0.2))
    elif kind == "coffee":
        paper_cup(cv, x, y - 38, 0.5, doodle=it.get("doodle", "moon"), steam=it.get("steam", 1.0), t=t)
    elif kind == "clementine":
        clementine(cv, x, y - 16, 0.4, face=it.get("face", "smile"), rot=it.get("rot", 0))
    elif kind == "pudding":
        cv.drawPath(poly([(x - 16, y - 30), (x + 16, y - 30), (x + 12, y), (x - 12, y)]), fill("#f6e2b0"))
        cv.drawRect(skia.Rect.MakeXYWH(x - 17, y - 34, 34, 5), fill("#e8e8ec"))
        PP._text(cv, "PUDDING", x, y - 12, SANS_B, 6, "#8a5a2a")
    elif kind == "granola":
        with Xf(cv, x, y - 8, rot=-3):
            cv.drawPath(rrect(-30, -8, 60, 16, 3), fill("#3a8a5a"))
            PP._text(cv, "OAT BAR", 0, 4, SANS_B, 8, "#ffffff")
    elif kind == "choc":
        with Xf(cv, x, y - 6, rot=4):
            cv.drawPath(rrect(-26, -6, 52, 12, 2), fill("#7a2a2a"))
            cv.drawRect(skia.Rect.MakeXYWH(-26, -6, 18, 12), fill("#d8c8a8"))
    elif kind == "pen":
        with Xf(cv, x, y - 3, rot=-4):
            cv.drawPath(rrect(-26, -3, 52, 6, 3), fill("#2a5fb0"))
            cv.drawPath(poly([(26, -3), (26, 3), (32, 0)]), fill("#e8e2d6"))


def _code_light(img, t, code):
    """the red alarm: the room dims, a red beacon sweeps across from the top"""
    pulse = 0.5 + 0.5 * math.sin(t * 8.0)
    xs = np.arange(W, dtype=np.float32)[None, :] / W
    ys = np.arange(H, dtype=np.float32)[:, None] / H
    sweep = np.exp(-((xs - (0.5 + 0.6 * math.sin(t * 5.0))) ** 2) / 0.05) * np.exp(-ys * 1.2)
    red = np.zeros_like(img)
    red[..., 2] = 1.0
    red[..., 1] = 0.1
    red[..., 0] = 0.12
    k = (0.35 + 0.65 * pulse) * code
    lum = img.mean(axis=2, keepdims=True)
    tinted = lum * red * 1.4
    base = img * (1 - 0.55 * code) + tinted * 0.55 * code
    return base + red * (0.25 * k + 0.45 * code * sweep[..., None])


def render_lockers(R, st, t):
    """the staff locker room, front on.  st: tod ('day'|'morning'|'dawn'|
    'evening'|'night'), cam, people (list of figure dicts with x, feet, s),
    door (0..1: locker 117 open), inside (the interior dict for 117), clock
    ((h, m) or a function of t), rota (0..1), form, code (0..1 red alarm),
    bench_items, dark (0..1), bg_blur"""
    t = st.get("tw", t)
    from toon import lit, over_premul
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    L = _tod(st.get("tod", "day"))
    amb = L["amb"]
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0), lit(cv, amb, "#fff4dc", 0.2 * L["sun"], cam.to_screen(1.0, -200, 300), 900):
        # the wall: pale sage over a darker dado
        cv.drawRect(skia.Rect.MakeLTRB(-1600, -800, 2800, FLOOR_Y), fill("#d3ddd6"))
        cv.drawRect(skia.Rect.MakeLTRB(-1600, 1200, 2800, FLOOR_Y), fill("#aebfb6"))
        cv.drawLine(-1600, 1200, 2800, 1200, stroke("#8fa398", 6))
        # the ceiling and the strip lights
        cv.drawRect(skia.Rect.MakeLTRB(-1600, -800, 2800, 20), fill("#e8ece8"))
        cv.drawLine(-1600, 20, 2800, 20, stroke("#b8c2bc", 4))
        flick = 1.0
        if st.get("tod") == "night":
            flick = 0.75 + 0.25 * (1 if math.sin(t * 23) + math.sin(t * 7.1) > -1.2 else 0)
        for lx0 in (-500, 300, 1100):
            cv.drawPath(rrect(lx0, 26, 420, 26, 6), fill("#c8ccd0"))
            cv.drawPath(rrect(lx0 + 10, 34, 400, 14, 6), fill("#ffffff" if L["tube"] * flick > 0.7 else "#d8dce4"))
        # the high window over the door: the time of day
        wx0, wx1, wy0, wy1 = -310.0, -80.0, 140.0, 360.0
        top, bot = L["sky"]
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), fill(top, shader=lin((0, wy0), (0, wy1), [top, bot])))
        if L["sun"] > 0.5:
            sun_icon(cv, -140, 210, 22, col="#fff2b0", a=0.9)
        elif st.get("tod") in ("night", "evening"):
            moon_icon(cv, -150, 220, 22, col="#f2ecd0")
            for i in range(6):
                cv.drawCircle(wx0 + 20 + 190 * hash01(i, 31), wy0 + 20 + 160 * hash01(i, 32), 2, fill("#ffffff", 0.8))
        else:
            cv.drawCircle(-150, 330, 40, fill("#ffd0a0", 0.9, blur=10))
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), stroke("#e8ece8", 12))
        cv.drawLine((wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1, stroke("#e8ece8", 8))
        # the STAFF ONLY door
        dx0, dx1 = DOOR_X
        cv.drawRect(skia.Rect.MakeLTRB(dx0 - 14, 430, dx1 + 14, FLOOR_Y), fill("#c8d0d4"))
        dk = clamp(st.get("room_door", 0.0))
        cv.drawRect(skia.Rect.MakeLTRB(dx0, 444, dx1, FLOOR_Y), fill("#2a2f38"))      # the corridor beyond
        cv.drawRect(skia.Rect.MakeLTRB(dx0, 444, dx1, FLOOR_Y), fill("#f0f2ea", 0.5 * (amb[0] > 0.8)))
        dw = (dx1 - dx0) * (1 - 0.82 * dk)
        cv.drawRect(skia.Rect.MakeLTRB(dx0, 444, dx0 + dw, FLOOR_Y), fill("#6f8a9e", shader=lin(
            (dx0, 0), (dx0 + dw, 0), ["#7f9aae", "#5f7a8e"])))
        if dk < 0.5:
            cv.drawRect(skia.Rect.MakeLTRB(dx0 + 60 * (1 - dk), 560, dx0 + dw - 60, 700), fill("#2a3440"))
            cv.drawRect(skia.Rect.MakeLTRB(dx0 + 64 * (1 - dk), 564, dx0 + dw - 64, 696), fill("#9ab0c0", 0.5))
            cv.drawPath(rrect(dx0 + dw * 0.5 - 70, 760, 140, 44, 5), fill("#f2f2ee"))
            PP._text(cv, "STAFF ONLY", dx0 + dw * 0.5, 791, SANS_B, 20, "#c8283a")
            cv.drawPath(rrect(dx0 + dw - 40, 960, 24, 70, 6), fill("#3a4048"))
        cv.drawRect(skia.Rect.MakeLTRB(dx0 - 14, 430, dx1 + 14, 444), fill("#b0bac0"))
        # the clock and the rota board over the lockers
        clk = st.get("clock", (7, 20))
        if callable(clk):
            clk = clk(t)
        wall_clock(cv, 300, 280, 86, clk[0], clk[1])
        rota_board(cv, 640, 100, 380, 330, move=st.get("rota", 0.0), form=st.get("form", False))
        # a poster: HAND HYGIENE
        cv.drawRect(skia.Rect.MakeXYWH(1120, 160, 180, 250), fill("#f6f6f0"))
        cv.drawRect(skia.Rect.MakeXYWH(1120, 160, 180, 50), fill("#2b6cb0"))
        PP._text(cv, "WASH", 1210, 196, SANS_B, 26, "#ffffff")
        for k in range(4):
            cv.drawCircle(1160 + 33 * k, 280, 14, fill("#7ab0e0"))
        for k in range(3):
            cv.drawLine(1140, 330 + 20 * k, 1280, 330 + 20 * k, stroke("#8a909a", 4))
        # the lockers
        face, hi, sh = LOCKER_COL
        n0, n1 = 114, 125
        cv.drawRect(skia.Rect.MakeLTRB(lx(n0) - 6, LTOP - 30, lx(n1) + LW + 6, LTOP), fill(shade(face, 1.05)))
        cv.drawPath(poly([(lx(n0) - 6, LTOP - 30), (lx(n1) + LW + 6, LTOP - 30), (lx(n1) + LW - 20, LTOP - 52),
                          (lx(n0) + 20, LTOP - 52)]), fill(shade(face, 1.15)))
        cv.drawRect(skia.Rect.MakeLTRB(lx(n0) - 6, LBOT, lx(n1) + LW + 6, FLOOR_Y), fill("#3a424c"))
        for n in range(n0, n1 + 1):
            x0 = lx(n)
            cv.drawRect(skia.Rect.MakeXYWH(x0, LTOP, LW, LH), fill("#2a3038"))
            if n == 117 and st.get("door", 0.0) > 0.001:
                continue
            with Xf(cv, x0 + 3, LTOP + 3):
                door_face(cv, LW - 6, LH - 6, n, special=(n == 117))
        # 117, open: its inside, then the door swung toward us
        dk117 = clamp(st.get("door", 0.0))
        if dk117 > 0.001:
            x0 = lx(117)
            interior(cv, x0, LTOP, st.get("inside", {}), t)
            ang = 112 * ease_io(dk117)
            q = _door_quad(x0 + 3, LTOP + 3, LW - 6, LH - 6, ang)
            outside = ang < 90
            cv.save()
            cv.concat(_quad_matrix(LW - 6, LH - 6, q))
            door_face(cv, LW - 6, LH - 6, 117, special=True, outside=outside, notes=st.get("door_notes", 0))
            cv.restore()
            if not outside:
                cv.drawPath(poly(q), fill("#000", 0.12))
        # the floor
        cv.drawRect(skia.Rect.MakeLTRB(-1600, FLOOR_Y, 2800, 3200), fill("#a7aeb2", shader=lin(
            (0, FLOOR_Y), (0, 2400), ["#9aa2a6", "#b8bec0"])))
        for i in range(40):
            cv.drawCircle(-800 + 3200 * hash01(i, 41), FLOOR_Y + 40 + 800 * hash01(i, 42), 3, fill("#7a8286", 0.4))
        cv.drawLine(-1600, FLOOR_Y, 2800, FLOOR_Y, stroke("#7a8488", 4))
    bg = to_bgr_float(s1)
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])
    # the people and the bench (in front)
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.0), lit(c2, amb, "#fff4dc", 0.2 * L["sun"], cam.to_screen(1.0, -200, 300), 900):
        def draw_bench():
            by0 = st.get("bench_y", 1700.0)
            c2.drawPath(ellipse(700, by0 + 160, 900, 30), fill("#000", 0.18, blur=20))
            for bx in (120, 700, 1280):
                c2.drawRect(skia.Rect.MakeXYWH(bx - 14, by0 - 20, 28, 190), fill("#5a5f66"))
            c2.drawPath(rrect(-60, by0 - 60, 1500, 44, 8), fill("#b98a5a", shader=lin(
                (0, by0 - 60), (0, by0 - 16), ["#d0a272", "#a0703e"])))
            c2.drawLine(-50, by0 - 48, 1430, by0 - 48, stroke("#e2b884", 3, a=0.6))
            for it in st.get("bench_items", []):
                kind = it["kind"]
                if kind == "coffee":
                    sc = it.get("s", 1.0)
                    paper_cup(c2, it["x"], by0 - 60 - 76 * sc, sc, doodle=it.get("doodle", "moon"),
                              steam=it.get("steam", 1.0), t=t)
                elif kind == "sticky":
                    sticky_small(c2, it["x"], by0 - 40, it.get("s", 0.6), who=it.get("who", "his"),
                                 rot=it.get("rot", 6), lines=it.get("lines"))
                elif kind == "bag":
                    c2.drawPath(rrect(it["x"] - 90, by0 - 200, 180, 140, 20), fill("#7a4a3a"))
                    c2.drawPath(ellipse(it["x"], by0 - 210, 60, 40), stroke("#5a3428", 10))

        if st.get("bench", True) and st.get("bench_behind"):
            draw_bench()
        for p in sorted(st.get("people", []), key=lambda d: d.get("feet", FEET_Y)):
            sc = p.get("s", FIG_S)
            fy = p.get("feet", FEET_Y)
            fy_face = fy - (790 if p.get("pose") == "sit" else 1030) * sc
            figure(c2, p["x"], fy_face, sc, dict(p, t=t))
        if st.get("bench", True) and not st.get("bench_behind"):
            draw_bench()
        for fn in st.get("extra", []):
            fn(c2, t)
    fg = to_bgra_float(s2)
    img = over_premul(bg, fg)
    code = st.get("code", 0.0)
    if code > 0:     # the red alarm light sweeping the room
        img = _code_light(img, t, code)
    if st.get("dark", 0) > 0:
        img = img * (1 - st["dark"])
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= looking out of the locker
def render_pov(R, st, t):
    """from inside locker 117, on her shelf, looking out at her.  st: open
    (0..1, the door swinging away: the light comes in), person (bust dict),
    note (the sticky note on the shelf in front of us: dict(lines) or None),
    tod, cam"""
    t = st.get("tw", t)
    from toon import lit, over_premul
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    L = _tod(st.get("tod", "morning"))
    amb = L["amb"]
    op = ease_io(clamp(st.get("open", 1.0)))
    ox0, ox1, oy0, oy1 = 170.0, 910.0, 150.0, 1480.0      # the opening, on screen at zoom 1
    # the room behind her, soft
    s0 = new_surface()
    c0 = s0.getCanvas()
    c0.clear(rgb("#000"))
    with cam.layer(c0, 0.9), lit(c0, amb):
        c0.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 1500), fill("#dfe6e0"))
        c0.drawRect(skia.Rect.MakeLTRB(-400, 1100, 1500, 1500), fill("#b6c6bc"))
        for lx0 in (-200, 620):
            c0.drawPath(rrect(lx0, 40, 520, 40, 8), fill("#ffffff"))
        c0.drawRect(skia.Rect.MakeLTRB(-100, 420, 360, 1300), fill("#7f9aae"))      # the door opposite
        c0.drawRect(skia.Rect.MakeLTRB(-60, 540, 320, 700), fill("#2a3440"))
        c0.drawRect(skia.Rect.MakeLTRB(620, 300, 1000, 760), fill("#cfe4f4"))       # a window, morning
        c0.drawCircle(820, 520, 160, fill("#fff3c8", 0.7, blur=60))
        c0.drawRect(skia.Rect.MakeLTRB(-400, 1500, 1500, 2400), fill("#a7aeb2"))
    bg = cv2.GaussianBlur(to_bgr_float(s0), (0, 0), 10)
    s1 = new_surface()
    c1 = s1.getCanvas()
    c1.clear(skia.Color4f(0, 0, 0, 0))
    p = st.get("person")
    with cam.layer(c1, 1.0), lit(c1, amb, "#fff1d0", 0.35, cam.to_screen(1.0, 540, 400), 900):
        if p:
            bust(c1, p.get("x", 540), p.get("y", 760), p.get("s", 1.55), dict(p, t=t))
    img = over_premul(bg, to_bgra_float(s1))
    # the locker around us, then the shelf and the note in front
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.12):
        dark = "#1c232c"
        mid = "#36414e"
        c2.drawPath(poly([(-600, -600), (ox0, oy0), (ox0, oy1), (-600, 2600)]), fill(dark, shader=lin(
            (-600, 0), (ox0, 0), ["#0a0d12", mid])))
        c2.drawPath(poly([(1700, -600), (ox1, oy0), (ox1, oy1), (1700, 2600)]), fill(dark, shader=lin(
            (1700, 0), (ox1, 0), ["#0a0d12", "#425060"])))
        c2.drawPath(poly([(-600, -600), (1700, -600), (ox1, oy0), (ox0, oy0)]), fill("#151a21"))
        for k in range(6):       # the vents (from inside: slits of light high up)
            c2.drawRect(skia.Rect.MakeXYWH(ox0 + 260, oy0 - 120 + 22 * k, 220, 6), fill("#c8d8e8", 0.35))
        # the door, seen from inside, swinging out of the way to our right
        dw = (ox1 - ox0) * (1 - op)
        if dw > 1:
            c2.drawRect(skia.Rect.MakeLTRB(ox1 - dw, oy0, ox1, oy1), fill("#2a323c"))
            c2.drawLine(ox1 - dw, oy0, ox1 - dw, oy1, stroke("#fff6d8", 6, a=0.8 * op * (1 - op) * 4, blur=4))
            for k in range(6):
                c2.drawRect(skia.Rect.MakeXYWH(ox1 - dw + dw * 0.3, oy0 + 60 + 22 * k, dw * 0.4, 5),
                            fill("#c8d8e8", 0.5))
        # the shelf we're sitting on: its surface runs toward us
        c2.drawPath(poly([(ox0, oy1), (ox1, oy1), (1500, 2400), (-420, 2400)]), fill("#6a7888", shader=lin(
            (0, oy1), (0, 2400), ["#8a9aac", "#3a4450"])))
        c2.drawLine(ox0, oy1, ox1, oy1, stroke("#b8c6d4", 6))
        nt = st.get("note")
        if nt:
            with Xf(c2, 560, 1760, rot=-4):
                c2.save()
                c2.scale(1.0, 0.55)
                c2.drawPath(rrect(-170, -170 + 14, 340, 340, 4), fill("#000", 0.4, blur=14))
                c2.drawPath(rrect(-170, -170, 340, 340, 4), fill("#9fd0f5"))
                c2.drawRect(skia.Rect.MakeLTRB(-170, -170, 170, -120), fill("#8cc0e8"))
                CF.handwriting(c2, nt.get("lines", ["Look up."]), 0, 20, HIS_FONT, 96, "#1d2c52", align="center",
                               seed=5)
                moon_icon(c2, 120, 120, 20, col="#1d2c52")
                c2.restore()
    over = to_bgra_float(s2)
    over_rgb = over[..., :3]
    # the light coming in only as far as the door has opened
    img = img * (0.15 + 0.85 * op)
    img = over_premul(img, over)
    _ = over_rgb
    if st.get("dark", 0) > 0:
        img = img * (1 - st["dark"])
    return PP.finish(img, st)


# ================================================================= the ward
def render_ward(R, st, t):
    """the nurses' station.  st: tod ('day'|'night'), view ('front': over the
    counter at the nurse | 'behind': at the nurse's back, the window beyond),
    people (bust dicts with x, y, s; back=True for back_bust), code (0..1),
    cam"""
    t = st.get("tw", t)
    from toon import lit, over_premul
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    night = st.get("tod", "day") == "night"
    amb = (0.5, 0.56, 0.78) if night else (1.0, 1.0, 1.0)
    view = st.get("view", "front")
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.9), lit(cv, amb, "#ffd9a0", 0.0 if night else 0.25, cam.to_screen(0.9, 300, 500), 900):
        cv.drawRect(skia.Rect.MakeLTRB(-1200, -800, 2400, 1500), fill("#e6ece8"))
        cv.drawRect(skia.Rect.MakeLTRB(-1200, 1080, 2400, 1500), fill("#b8cfc6"))
        cv.drawLine(-1200, 1080, 2400, 1080, stroke("#94b0a4", 8))
        # the big window
        wx0, wy0, wx1, wy1 = (60, 260, 760, 960) if view == "behind" else (-260, 250, 420, 900)
        if night:
            cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), fill("#0b1232", shader=lin(
                (0, wy0), (0, wy1), ["#060a20", "#1e2858"])))
            for i in range(40):
                cv.drawCircle(wx0 + (wx1 - wx0) * hash01(i, 61), wy0 + (wy1 - wy0) * 0.6 * hash01(i, 62),
                              1.5 + 1.5 * hash01(i, 63), fill("#ffffff", 0.5 + 0.4 * math.sin(t * 2 + i)))
            moon_icon(cv, wx0 + (wx1 - wx0) * 0.7, wy0 + 150, 60, col="#f6efcc")
            cv.drawCircle(wx0 + (wx1 - wx0) * 0.7, wy0 + 150, 120, fill("#f6efcc", 0.12, blur=40))
            for i in range(18):        # the city's windows far off
                bx = wx0 + (wx1 - wx0) * i / 18
                bh = 60 + 140 * hash01(i, 64)
                cv.drawRect(skia.Rect.MakeLTRB(bx, wy1 - bh, bx + (wx1 - wx0) / 18 - 4, wy1), fill("#0a0e22"))
                for j in range(int(bh / 30)):
                    if hash01(i, j, 65) > 0.5:
                        cv.drawRect(skia.Rect.MakeXYWH(bx + 8, wy1 - bh + 12 + 30 * j, 10, 12), fill("#ffcf7a", 0.8))
        else:
            cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), fill("#8cc8f0", shader=lin(
                (0, wy0), (0, wy1), ["#6ab4ea", "#cfeafa"])))
            sun_icon(cv, wx0 + (wx1 - wx0) * 0.3, wy0 + 170, 50, col="#fff2b0")
            cv.drawCircle(wx0 + (wx1 - wx0) * 0.3, wy0 + 170, 160, fill("#fff6d0", 0.35, blur=60))
            for i in range(3):
                cx = wx0 + (wx1 - wx0) * (0.55 + 0.15 * i) + 20 * math.sin(t * 0.2 + i)
                cy = wy0 + 120 + 90 * i
                for j in range(4):
                    cv.drawCircle(cx + 36 * j - 50, cy + 10 * math.sin(j), 34 - 4 * abs(j - 1.5), fill("#ffffff", 0.9))
            for i in range(12):
                bx = wx0 + (wx1 - wx0) * i / 12
                bh = 60 + 120 * hash01(i, 66)
                cv.drawRect(skia.Rect.MakeLTRB(bx, wy1 - bh, bx + (wx1 - wx0) / 12 - 4, wy1), fill("#a8c0d4"))
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), stroke("#f4f6f4", 18))
        cv.drawLine((wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1, stroke("#f4f6f4", 12))
        # the ward sign, the clock, a bay curtain
        sx = 980 if view == "behind" else 760
        cv.drawPath(rrect(sx - 160, 300, 320, 90, 10), fill("#2b6cb0"))
        PP._text(cv, "WARD 4B", sx, 362, SANS_B, 48, "#ffffff")
        wall_clock(cv, sx, 520, 70, *(st.get("clock", (3, 10) if night else (10, 40))))
        if view == "front":
            cv.drawRect(skia.Rect.MakeLTRB(920, 200, 1400, 1080), fill("#8ab8c8"))
            for k in range(8):
                cv.drawLine(930 + 60 * k, 210, 930 + 60 * k, 1070, stroke("#6a98a8", 6, a=0.6))
            cv.drawPath(rrect(1000, 230, 160, 60, 6), fill("#f6f6f0"))
            PP._text(cv, "BED 6", 1080, 272, SANS_B, 30, "#2a3f7a")
    bg = to_bgr_float(s1)
    bg = cv2.GaussianBlur(bg, (0, 0), st.get("bg_blur", 3.0))
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    key = "#9ac8ff" if night else "#fff1d0"
    with cam.layer(c2, 1.0), lit(c2, amb, key, 0.45 if night else 0.2, cam.to_screen(1.0, 560, 1100), 700):
        if view == "behind":
            # the desk: the monitor glowing, a lamp
            c2.drawRect(skia.Rect.MakeLTRB(-200, 1160, 1300, 1260), fill("#d8d0c4"))
            c2.drawRect(skia.Rect.MakeLTRB(-200, 1260, 1300, 2200), fill("#a89c8c"))
            c2.drawPath(rrect(560, 860, 360, 240, 12), fill("#1c1f26"))
            c2.drawPath(rrect(574, 874, 332, 212, 6), fill("#3a6ab0" if night else "#e8f0f8"))
            for k in range(5):
                c2.drawLine(600, 910 + 32 * k, 860 - 50 * (k % 2), 910 + 32 * k, stroke("#cfe0f4", 6, a=0.8))
            c2.drawRect(skia.Rect.MakeLTRB(720, 1100, 760, 1170), fill("#2a2d33"))
            if night:
                c2.drawCircle(740, 980, 300, fill("#6aa0ff", 0.18, blur=80))
                c2.drawPath(poly([(200, 900), (280, 900), (320, 1000), (160, 1000)]), fill("#3a4a6a"))
                c2.drawCircle(240, 1080, 200, fill("#ffd890", 0.25, blur=60))
        for p in st.get("people", []):
            if p.get("back"):
                back_bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0), dict(p, t=t))
            else:
                bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0), dict(p, t=t))
        if view == "front":
            # the counter in front of her
            c2.drawRect(skia.Rect.MakeLTRB(-300, 1300, 1400, 1340), fill("#f0e8dc"))
            c2.drawRect(skia.Rect.MakeLTRB(-300, 1340, 1400, 2400), fill("#7aa0b8", shader=lin(
                (0, 1340), (0, 2000), ["#8ab0c8", "#5a7a90"])))
            for k in range(6):
                c2.drawLine(-300 + 300 * k, 1340, -300 + 300 * k, 2400, stroke("#6a90a8", 4))
            c2.drawPath(rrect(220, 1460, 640, 110, 10), fill("#f6f6f0"))
            PP._text(cv=c2, s="NURSES' STATION", x=540, y=1532, path=SANS_B, size=46, col="#2a3f7a")
            # the back of a monitor and a phone on the counter
            c2.drawPath(rrect(760, 1110, 260, 190, 10), fill("#2a2d33"))
            c2.drawRect(skia.Rect.MakeLTRB(870, 1290, 910, 1310), fill("#2a2d33"))
            c2.drawPath(rrect(60, 1250, 170, 54, 10), fill("#e8e4dc"))
            c2.drawPath(rrect(70, 1236, 150, 26, 12), fill("#d8d2c6"))
    img = over_premul(bg, to_bgra_float(s2))
    code = st.get("code", 0.0)
    if code > 0:
        img = _code_light(img, t, code)
    if st.get("dark", 0) > 0:
        img = img * (1 - st["dark"])
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= outside
def render_outside(R, st, t):
    """the hospital at the start of the day shift.  st: tod ('dawn'|'morning'|
    'night'), sun (0..1: how high), people (figure dicts with x, feet, s),
    cam, door (0..1 the staff entrance open)"""
    t = st.get("tw", t)
    from toon import lit, over_premul
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    tod = st.get("tod", "morning")
    sk = {"dawn": ["#3a3a7a", "#d0708a", "#f8b878"], "morning": ["#6aa8e0", "#bcdcf2", "#fde2b0"],
          "night": ["#060a20", "#141c48", "#2a2a5a"]}[tod]
    s1 = new_surface()
    cv = s1.getCanvas()
    with cam.layer(cv, 0.6):
        cv.drawRect(skia.Rect.MakeLTRB(-1500, -1500, 2600, 2600), fill(sk[0], shader=lin(
            (0, -400), (0, 1500), sk, [0, 0.6, 1])))
        if tod != "night":
            sy = lerp(1350, 600, st.get("sun", 0.6))
            cv.drawCircle(1000, sy, 340, fill("#fff0c0", 0.4, blur=120))
            cv.drawCircle(1000, sy, 80, fill("#fff6d8"))
        else:
            moon_icon(cv, 820, 300, 60, col="#f6efcc")
            for i in range(50):
                cv.drawCircle(-300 + 1700 * hash01(i, 71), -200 + 1100 * hash01(i, 72), 2, fill("#ffffff", 0.7))
        for i in range(5):     # soft clouds
            cx = -200 + 400 * i + 30 * math.sin(t * 0.1 + i)
            cy = 250 + 120 * hash01(i, 73)
            for j in range(5):
                cv.drawCircle(cx + 50 * j, cy + 12 * math.sin(j * 1.7), 50 - 6 * abs(j - 2),
                              fill("#ffffff" if tod == "morning" else "#f8c8b8", 0.35 if tod != "night" else 0.05))
    with cam.layer(cv, 0.8):
        for i in range(14):     # the city behind
            bx = -900 + 220 * i
            bh = 300 + 400 * hash01(i, 74)
            cv.drawRect(skia.Rect.MakeLTRB(bx, 1300 - bh, bx + 200, 1400), fill(mix(sk[1], "#2a3050", 0.55)))
    amb = {"dawn": (0.85, 0.75, 0.8), "morning": (1.0, 0.98, 0.95), "night": (0.4, 0.45, 0.65)}[tod]
    with cam.layer(cv, 1.0), lit(cv, amb):
        # the hospital
        cv.drawRect(skia.Rect.MakeLTRB(-420, 420, 760, 1460), fill("#e6e0d6", shader=lin(
            (-420, 0), (760, 0), ["#f0ebe2", "#cfc8bc"])))
        cv.drawRect(skia.Rect.MakeLTRB(-420, 400, 760, 430), fill("#c8c0b2"))
        for r in range(6):
            for col in range(7):
                x = -380 + 165 * col
                y = 470 + 120 * r
                if y > 1050 and 60 < x < 560:
                    continue
                lit_w = hash01(r, col, 75) > (0.55 if tod == "night" else 0.8)
                cv.drawRect(skia.Rect.MakeXYWH(x, y, 120, 80), fill("#ffd98a" if lit_w else
                                                                    ("#7aa8d0" if tod != "night" else "#1a2240")))
                cv.drawRect(skia.Rect.MakeXYWH(x, y, 120, 80), stroke("#b8b0a2", 4))
        cv.drawPath(rrect(40, 280, 300, 110, 12), fill("#2b6cb0"))
        PP._text(cv, "H", 100, 364, SANS_B, 80, "#ffffff")
        PP._text(cv, "CITY", 236, 330, SANS_B, 34, "#ffffff")
        PP._text(cv, "GENERAL", 236, 370, SANS_B, 24, "#ffffff")
        cv.drawRect(skia.Rect.MakeXYWH(180, 390, 20, 30), fill("#8a909a"))
        # the staff entrance and its canopy
        ex = 310
        cv.drawRect(skia.Rect.MakeLTRB(ex - 210, 1150, ex + 210, 1460), fill("#3a4a5a"))
        dk = ease_io(clamp(st.get("door", 0.0)))
        for sd in (-1, 1):
            cx = ex + sd * (52 + 100 * dk)
            cv.drawRect(skia.Rect.MakeLTRB(cx - 100, 1170, cx + 100, 1460), fill("#bcd8ea", 0.7))
            cv.drawRect(skia.Rect.MakeLTRB(cx - 100, 1170, cx + 100, 1460), stroke("#8a9aa8", 6))
        cv.drawPath(poly([(ex - 260, 1110), (ex + 260, 1110), (ex + 300, 1160), (ex - 300, 1160)]), fill("#2b6cb0"))
        PP._text(cv, "STAFF ENTRANCE", ex, 1148, SANS_B, 28, "#ffffff")
        # the ground, a path, trees, a lamp post
        cv.drawRect(skia.Rect.MakeLTRB(-1500, 1460, 2600, 3000), fill("#7aa060" if tod != "night" else "#2a3a3a"))
        cv.drawPath(poly([(ex - 160, 1460), (ex + 160, 1460), (ex + 700, 2400), (ex - 560, 2400)]), fill("#cfc6b6"))
        for tx, ts in ((980, 1.0), (1240, 1.3)):
            cv.drawRect(skia.Rect.MakeXYWH(tx - 16, 1260 * 1 + 0, 32, 260), fill("#5a3a2a"))
            for j in range(5):
                cv.drawCircle(tx + 60 * math.cos(j * 1.3), 1180 + 50 * math.sin(j * 1.9), 110 * ts,
                              fill("#4f8a4a" if tod != "night" else "#1e3a2a"))
        cv.drawRect(skia.Rect.MakeXYWH(806, 1000, 14, 560), fill("#3a3f48"))
        cv.drawPath(rrect(780, 980, 66, 30, 10), fill("#3a3f48"))
        if tod != "morning":
            cv.drawCircle(813, 1020, 60, fill("#ffe3a0", 0.6, blur=20))
        for p in sorted(st.get("people", []), key=lambda d: d.get("feet", 1800)):
            sc = p.get("s", 0.4)
            fy = p.get("feet", 1800)
            figure(cv, p["x"], fy - 1030 * sc, sc, dict(p, t=t))
    img = to_bgr_float(s1)
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= their fridge
FRIDGE_NOTES = [
    ("his", ["Look up."], 540, 520, -3, 1.0),
    ("hers", ["Morning,", "sunshine"], 330, 900, 5, 0.9),
    ("his", ["Bed 6 says hi"], 740, 860, -6, 0.9),
    ("hers", ["Eat", "something!"], 300, 1260, -4, 0.85),
    ("his", ["Proud", "of you."], 770, 1230, 7, 0.85),
    ("hers", ["Same shift", "tomorrow?"], 540, 1540, 3, 0.9),
    ("his", ["Always."], 760, 1600, -5, 0.8),
    ("hers", ["Day girl", "+ night guy"], 330, 1640, 6, 0.8),
]


def render_fridge(R, st, t):
    """their kitchen: the fridge covered in notes.  st: cam, n (how many notes
    are up), steam"""
    t = st.get("tw", t)
    from toon import lit
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    with cam.layer(cv, 1.0), lit(cv, (1.0, 0.97, 0.93), "#ffe2b0", 0.3, cam.to_screen(1.0, 1000, 400), 1000):
        cv.drawRect(skia.Rect.MakeLTRB(-1200, -800, 2400, 2000), fill("#f2e6d2"))
        for k in range(20):      # tiles behind the counter
            for j in range(8):
                cv.drawRect(skia.Rect.MakeXYWH(-1200 + 90 * k, 1000 + 60 * j, 86, 56), fill("#e8f0ee"))
        # the window light falling across
        cv.drawPath(poly([(1100, -200), (1600, -200), (900, 2000), (400, 2000)]), fill("#fff4d0", 0.25, blur=40))
        # the fridge
        cv.drawPath(rrect(120 + 12, 120 + 16, 840, 1900, 40), fill("#000", 0.25, blur=24))
        cv.drawPath(rrect(120, 120, 840, 1900, 40), fill("#f8f8f4", shader=lin((120, 0), (960, 0),
                                                                             ["#e8e8e2", "#fbfbf8", "#dcdcd4"],
                                                                             [0, 0.3, 1])))
        cv.drawLine(120, 720, 960, 720, stroke("#c8c8c0", 6))
        for y0, y1 in ((300, 620), (820, 1300)):
            cv.drawPath(rrect(900, y0, 26, y1 - y0, 12), fill("#d0d0c8"))
        # a photo of the two of them, held up by a sun magnet and a moon magnet
        with Xf(cv, 740, 300, rot=6):
            cv.drawRect(skia.Rect.MakeXYWH(-120, -110, 240, 270), fill("#000", 0.2, blur=8))
            cv.drawRect(skia.Rect.MakeXYWH(-124, -116, 240, 270), fill("#fbfbf6"))
            cv.drawRect(skia.Rect.MakeXYWH(-108, -100, 208, 190), fill("#cfe0ea"))
            bust(cv, -48, -20, 0.36, dict(who="mia", t=t, smile=0.9, tilt=8, steth=False))
            bust(cv, 44, -26, 0.36, dict(who="theo", t=t, smile=0.8, tilt=-6))
            cv.drawRect(skia.Rect.MakeXYWH(-108, -100, 208, 190), stroke("#e8e8e0", 2))
            CF.handwriting(cv, ["day 1"], -4, 136, HER_FONT, 30, "#8a2f45", align="center", seed=3)
            sun_icon(cv, -80, -110, 16, col="#f2b02a")
            moon_icon(cv, 80, -110, 20, col="#2a3f7a")
        n = int(st.get("n", len(FRIDGE_NOTES)))
        for i, (who, lines, x, y, rot, sc) in enumerate(FRIDGE_NOTES[:n]):
            with Xf(cv, x, y, s=1.0):
                sticky_small(cv, 0, 0, 1.9 * sc, who=who, rot=rot, lines=lines)
            cv.drawCircle(x - 4, y - 92 * sc, 14, fill(["#e86a6a", "#f2b02a", "#5a9ad0", "#6ab07a"][i % 4]))
        # the counter with their two mugs
        cv.drawRect(skia.Rect.MakeLTRB(960, 1300, 2400, 1360), fill("#c8a070"))
        cv.drawRect(skia.Rect.MakeLTRB(960, 1360, 2400, 2400), fill("#8a6a4a"))
        for mx, doodle in ((1080, "sun"), (1200, "moon")):
            cv.drawPath(rrect(mx - 44, 1180, 88, 120, 14), fill("#f6f2ea"))
            cv.drawPath(ellipse(mx + 52, 1236, 20, 26), stroke("#f6f2ea", 12))
            if doodle == "sun":
                sun_icon(cv, mx, 1236, 16, col="#f2b02a", face=True)
            else:
                moon_icon(cv, mx, 1236, 22, col="#2a3f7a")
            if st.get("steam", 1.0) > 0:
                for k in range(2):
                    ph = (t * 0.4 + k / 2 + mx * 0.001) % 1.0
                    cv.drawCircle(mx - 10 + 20 * k, 1160 - ph * 100, 18, fill("#ffffff", 0.3 * math.sin(math.pi * ph),
                                                                             blur=10))
    img = to_bgr_float(s1)
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= inserts (for toon_snow.render_closeup)
NOTE_COL = {"his": ("#a6d4f6", "#8cc2ea", "#1d2c52", HIS_FONT), "hers": ("#ffe56e", "#f6d24a", "#8a2f45", HER_FONT)}


def sticky_note(cv, x, y, sc, who, lines, progress=1e9, rot=-2.0, sign=True, doodle=None, size=84, line_h=None,
                shaky=0.0, tear=0.0, alpha=1.0, y_text=None):
    """a big sticky note (760 x 760 at sc 1), hand-written as far as progress
    (characters).  his are blue with a moon, hers yellow with a sun"""
    col, col2, ink, font = NOTE_COL[who]
    w = 760
    line_h = line_h or size * 1.22
    with Xf(cv, x, y, rot=rot, s=sc):
        cv.drawPath(rrect(-w / 2 + 18, -w / 2 + 26, w, w, 4), fill("#000", 0.35 * alpha, blur=22))
        p = skia.Path()
        p.moveTo(-w / 2, -w / 2)
        p.lineTo(w / 2, -w / 2)
        p.lineTo(w / 2, w / 2 - 30)
        p.quadTo(w / 2 - 10, w / 2 + 6, w / 2 - 60, w / 2 + 4)
        p.lineTo(-w / 2, w / 2)
        p.close()
        cv.drawPath(p, fill(col, alpha, shader=lin((0, -w / 2), (0, w / 2), [shade(col, 0.95), col, shade(col, 1.03)])))
        cv.drawRect(skia.Rect.MakeLTRB(-w / 2, -w / 2, w / 2, -w / 2 + 80), fill(col2, alpha))
        cv.drawPath(poly([(w / 2 - 60, w / 2 + 4), (w / 2, w / 2 - 30), (w / 2 - 40, w / 2 - 40)]),
                    fill(shade(col, 0.85), alpha))
        nl = len(lines)
        y0 = y_text if y_text is not None else -((nl - 1) * line_h) / 2 + size * 0.3 - (40 if sign else 0)
        if tear > 0:      # a tear that landed on the ink
            cv.drawPath(ellipse(110, y0 + 10, 60 * tear, 48 * tear), fill(shade(col, 0.88), 0.8 * alpha))
            cv.drawPath(ellipse(110, y0 + 10, 60 * tear, 48 * tear), stroke(shade(col, 0.75), 3, a=0.6 * alpha))
        CF.handwriting(cv, lines, 0, y0, font, size, ink, progress=progress, line_h=line_h, seed=len(lines[0]),
                       align="center", alpha=alpha, wobble_amt=1.0 + 3.0 * shaky, bleed=0.4)
        done = progress >= CF.chars(lines) - 1
        if sign and done:
            sg = "- Night guy" if who == "his" else "- Day girl"
            sy = y0 + nl * line_h + 40
            CF.handwriting(cv, [sg], 40, sy, font, size * 0.78, ink, seed=11, align="center", alpha=alpha)
            if who == "his":
                moon_icon(cv, 250, sy - 24, 28, col=ink, a=alpha)
            else:
                sun_icon(cv, 240, sy - 22, 18, col="#e0761c", a=alpha, face=True)
        if doodle and done:
            dx, dy = -250, 250
            if doodle == "pen":
                with Xf(cv, dx, dy, rot=-30):
                    cv.drawPath(rrect(-70, -9, 140, 18, 8), stroke(ink, 4, a=alpha))
                    cv.drawPath(poly([(70, -9), (70, 9), (92, 0)]), stroke(ink, 4, a=alpha))
                    cv.drawLine(40, -9, 40, 9, stroke(ink, 4, a=alpha))
            elif doodle == "pudding":
                cv.drawPath(poly([(dx - 50, dy - 40), (dx + 50, dy - 40), (dx + 38, dy + 30), (dx - 38, dy + 30)]),
                            stroke(ink, 4, a=alpha))
                cv.drawPath(ellipse(dx, dy - 52, 44, 16), stroke(ink, 4, a=alpha))
                cv.drawCircle(dx, dy - 70, 9, stroke(ink, 4, a=alpha))
            elif doodle == "heart":
                hp = skia.Path()
                hp.moveTo(dx, dy + 30)
                hp.cubicTo(dx - 60, dy - 10, dx - 30, dy - 60, dx, dy - 24)
                hp.cubicTo(dx + 30, dy - 60, dx + 60, dy - 10, dx, dy + 30)
                cv.drawPath(hp, stroke("#d8384a", 5, a=alpha))
            elif doodle == "drop":
                hp = skia.Path()
                hp.moveTo(dx, dy - 50)
                hp.quadTo(dx + 40, dy, dx, dy + 30)
                hp.quadTo(dx - 40, dy, dx, dy - 50)
                cv.drawPath(hp, stroke("#c8283a", 5, a=alpha))


def sticky_item(**kw):
    def fn(cv, t):
        sticky_note(cv, **kw)
    return fn


def writing_item(x, y, sc, lines, progress, who="hers", rot=-2.0, size=84, sign=True, doodle=None, t0=0.0, hand_s=1.6):
    """a note being written: the page and her (or his) hand with a pen"""
    def fn(cv, t_):
        sticky_note(cv, x, y, sc, who, lines, progress=progress, rot=rot, sign=sign, doodle=doodle, size=size)
        col, col2, ink, font = NOTE_COL[who]
        f = CF.font(font, size)
        line_h = size * 1.22
        nl = len(lines)
        y0 = -((nl - 1) * line_h) / 2 + size * 0.3 - (40 if sign else 0)
        left = progress
        li = 0
        while li < len(lines) - 1 and left > len(lines[li]) + 1:
            left -= len(lines[li]) + 1
            li += 1
        tw = f.measureText(lines[li])
        frac = clamp(left / max(1, len(lines[li])))
        px = -tw / 2 + tw * frac
        py = y0 + li * line_h
        if progress >= CF.chars(lines):
            px, py = 220, y0 + nl * line_h + 60
        P = MIA if who == "hers" else THEO
        sl, sl_sh = (P["cardi"], P["coat_sh"]) if who == "hers" else (P["uni"], P["uni_sh"])

        def capsule(x0, y0_, x1, y1, w):
            cv.drawLine(x0, y0_, x1, y1, stroke(P["skin_dk"], w + 6))
            cv.drawLine(x0, y0_, x1, y1, stroke(P["skin"], w))

        with Xf(cv, x, y, rot=rot, s=sc):
            with Xf(cv, px + 6, py - 6 + 3 * math.sin(t_ * 20), s=hand_s):
                cv.drawPath(ellipse(150, 30, 120, 80), fill("#000", 0.16, blur=22))
                with Xf(cv, 175, 35, rot=26):
                    cv.drawPath(rrect(30, -74, 620, 148, 62), fill(sl))
                    cv.drawPath(rrect(30, -74, 56, 148, 26), fill(sl_sh))
                    for k in range(8):
                        cv.drawLine(100 + 60 * k, -70, 100 + 60 * k, 70, stroke(sl_sh, 3, a=0.4))
                for (fx, fy) in ((52, -2), (78, 18), (108, 34)):
                    cv.drawPath(ellipse(fx, fy, 24, 18), fill(P["skin_dk"]))
                    cv.drawPath(ellipse(fx, fy - 1, 21, 15), fill(P["skin_sh"]))
                with Xf(cv, 118, -42, rot=32):
                    cv.drawPath(ellipse(0, 0, 80, 54), fill(P["skin_dk"]))
                    cv.drawPath(ellipse(0, 0, 77, 51), fill(P["skin"]))
                    cv.drawPath(ellipse(14, 18, 58, 26), fill(P["skin_sh"], 0.35, blur=8))
                capsule(96, -112, 16, -66, 30)
                with Xf(cv, 0, 0, rot=28):
                    cv.drawPath(rrect(-9, -300, 18, 300, 7), fill("#2a5fb0" if who == "hers" else "#1a1a1a"))
                    cv.drawPath(rrect(-9, -300, 6, 300, 3), fill("#ffffff", 0.3))
                    cv.drawPath(poly([(-9, 0), (9, 0), (0, 26)]), fill("#c9c3b6"))
                    cv.drawPath(rrect(-10, -300, 20, 50, 5), fill("#f2f2f2"))
                capsule(98, -88, 26, -44, 32)
                cv.drawPath(ellipse(30, -47, 9, 7), fill("#f6dccc", 0.9))
    return fn


def collage_layout(n_max=420, seed=0):
    """positions for the notes on the inside of the door (in door units:
    the door is 1000 x 3000), in the order they went up"""
    out = []
    cols, rows = 5, 15
    for i in range(n_max):
        layer = i // (cols * rows)
        j = i % (cols * rows)
        # spread the order so each new note lands somewhere new
        k = (j * 37 + layer * 11) % (cols * rows)
        cx = (k % cols + 0.5) / cols * 1000 + (hash01(i, seed, 1) - 0.5) * 120 + layer * 37
        cy = (k // cols + 0.5) / rows * 3000 + (hash01(i, seed, 2) - 0.5) * 120 + layer * 53
        out.append((cx, cy, (hash01(i, seed, 3) - 0.5) * 24, "his" if hash01(i, seed, 4) > 0.5 else "hers"))
    return out


_COLLAGE = collage_layout()
NOTE_WORDS = [["thank u!"], ["coffee?"], ["bed 6", "again"], ["ha!"], ["good luck", "today"], ["miss u"],
              ["eat!!"], ["2 more", "days"], ["you ok?"], ["proud", "of you"], ["sorry"], ["lol"], ["joke:", "see back"],
              ["thx for", "the snack"], ["rest!"], ["sunny", "today"], ["full moon", "tonight"], [":)"]]


def door_collage(cv, x, y, sc, n, t=0.0, pop=None, look_up=False, only=None):
    """the inside of locker 117's door with n notes on it (door 1000 x 3000
    at sc 1, (x, y) its centre).  pop: (index, k) the newest note popping on.
    look_up: the last note ('Look up.') at the top.  only: 'his' to fade hers"""
    with Xf(cv, x, y, s=sc):
        cv.drawRect(skia.Rect.MakeLTRB(-520, -1520, 520, 1520), fill("#000", 0.35, blur=30))
        cv.drawRect(skia.Rect.MakeLTRB(-500, -1500, 500, 1500), fill("#7f93a6", shader=lin(
            (-500, 0), (500, 0), ["#6c8196", "#8ea3b6", "#7f93a6"])))
        cv.drawRect(skia.Rect.MakeLTRB(-470, -1470, 470, 1470), stroke("#5c7086", 8))
        cv.drawPath(rrect(-170, -1400, 340, 300, 10), fill("#c8d4dc"))
        cv.drawPath(rrect(-170, -1400, 340, 300, 10), stroke("#5a6470", 8))
        n = int(n)
        for i in range(min(n, len(_COLLAGE))):
            cx, cy, rot, who = _COLLAGE[i]
            k = 1.0
            if pop and pop[0] == i:
                k = pop[1]
            if k <= 0:
                continue
            a = 1.0
            if only and who != only:
                a = 0.35
            s2 = 1.7 * (1 + 0.6 * (1 - ease_out(k)))
            with Xf(cv, cx - 500, cy - 1500):
                words = NOTE_WORDS[i % len(NOTE_WORDS)]
                sticky_small(cv, 0, 0, s2, who=who, rot=rot, lines=words, a=a * clamp(k * 3))
        if look_up:
            with Xf(cv, 0, -900):
                sticky_small(cv, 0, 0, 2.2, who="his", rot=-3, lines=["Look up."])


def collage_item(**kw):
    def fn(cv, t):
        door_collage(cv, t=t, **kw)
    return fn


def badge_item(k=1.0, cy=1020):
    """a close-up of his badge on his navy scrubs, and the DAY SHIFT sticker
    on it (k 0..1: the sticker slapping on)"""
    def fn(cv, t):
        P = THEO
        cv.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2400), fill(P["scrub"], shader=lin(
            (0, 0), (0, 1920), [P["scrub_hi"], P["scrub"], P["scrub_sh"]])))
        for i in range(30):
            cv.drawLine(-400 + 70 * i, -400, -380 + 70 * i, 2400, stroke(P["scrub_sh"], 2, a=0.25))
        moon_icon(cv, 170, 300, 56, col="#e8ecff", outline="#8a94b8")
        cx = 560
        with Xf(cv, cx, cy, rot=-3):
            # the reel and its cord
            cv.drawCircle(0, -620, 70, fill("#2c2f36"))
            cv.drawCircle(0, -620, 48, fill("#9aa6c8"))
            moon_icon(cv, 0, -620, 26, col="#2c2f36")
            cv.drawLine(0, -550, 0, -470, stroke("#20232a", 8))
            cv.drawPath(rrect(-50, -480, 100, 40, 10), fill("#c0c6ce"))
            # the card
            cv.drawPath(rrect(-300 + 18, -440 + 26, 600, 860, 30), fill("#000", 0.35, blur=24))
            cv.drawPath(rrect(-300, -440, 600, 860, 30), fill("#f6f7f9"))
            cv.drawPath(rrect(-300, -440, 600, 150, 30), fill("#2b6cb0"))
            cv.drawRect(skia.Rect.MakeLTRB(-300, -340, 300, -290), fill("#2b6cb0"))
            cv.drawPath(rrect(-240, -418, 90, 90, 12), fill("#ffffff"))
            PP._text(cv, "H", -195, -350, SANS_B, 70, "#2b6cb0")
            PP._text(cv, "CITY GENERAL", 60, -350, SANS_B, 48, "#ffffff")
            # his photo
            cv.save()
            cv.clipPath(rrect(-170, -250, 340, 330, 16), doAntiAlias=True)
            cv.drawRect(skia.Rect.MakeLTRB(-170, -250, 170, 80), fill("#cfd9e4"))
            bust(cv, 0, -100, 1.0, dict(who="theo", t=t, smile=0.35, blink=0.0))
            cv.restore()
            cv.drawPath(rrect(-170, -250, 340, 330, 16), stroke("#8a96a6", 4))
            PP._text(cv, "THEO K.", 0, 170, SANS_B, 76, "#1e2430")
            PP._text(cv, "RN  \u00b7  WARD 4B", 0, 236, SANS_B, 40, "#5a606a")
            # the sticker going on
            u = ease_out(clamp(k))
            if k > 0:
                with Xf(cv, 0, 340 + 80 * (1 - u), rot=-6 - 16 * (1 - u)):
                    sc = lerp(1.35, 1.0, u)
                    cv.drawPath(rrect(-270 * sc + 8, -64 * sc + 12, 540 * sc, 128 * sc, 14), fill("#000", 0.3 * u, blur=10))
                    cv.drawPath(rrect(-270 * sc, -64 * sc, 540 * sc, 128 * sc, 14), fill("#ffd23f", clamp(u * 2)))
                    sun_icon(cv, -196 * sc, 0, 34 * sc, col="#e0761c", a=clamp(u * 2), face=True)
                    PP._text(cv, "DAY SHIFT", 50 * sc, 26 * sc, SANS_B, 76 * sc, "#5a3a0a", a=clamp(u * 2))
    return fn


def clock_item(fn_hm, x=540, y=900, r=360):
    def fn(cv, t):
        h, m = fn_hm(t)
        cv.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2400), fill("#d3ddd6"))
        wall_clock(cv, x, y, r, h, m)
    return fn


def render_split(R, st, t):
    """two shots side by side: st left / right (each dict(render=fn, **st)),
    split (0..1 how far the divider has swept in), angle"""
    a = st["left"]
    b = st["right"]
    ia = a["render"](R, a, t)
    ib = b["render"](R, b, t)
    k = ease_io(clamp(st.get("split", 1.0)))
    xs = np.arange(W, dtype=np.float32)[None, :]
    ys = np.arange(H, dtype=np.float32)[:, None]
    tilt = st.get("tilt", 0.12)
    edge = lerp(W + 200, W / 2, k) + (ys - H / 2) * tilt
    m = np.clip((xs - edge) / 3.0 + 0.5, 0, 1)[..., None]
    img = ia * (1 - m) + ib * m
    # the bright seam, a sun and a moon on either side
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    x0 = lerp(W + 200, W / 2, k)
    p = skia.Path()
    p.moveTo(x0 - tilt * H / 2, 0)
    p.lineTo(x0 + tilt * H / 2, H)
    cv.drawPath(p, stroke("#fff6d8", 10, a=0.9))
    cv.drawPath(p, stroke("#fff6d8", 30, a=0.35, blur=10))
    img = img + to_bgra_float(s)[..., :3] * 0.9
    return PP.finish(img, dict(contrast=1.0, sat=1.0))
