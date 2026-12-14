"""Sets, characters and props for "The Time Capsule" (2D, vector, fully
procedural).

Every frame is drawn in code with skia, in the style of the earlier films
(it reuses their renderer, faces, hands and legs).  New here:

  people   Ivy (the narrator) at 10 and at 20: auburn hair, two braids with
           red bobbles at ten (a yellow tee under denim dungarees), one braid
           over her shoulder at twenty (a mustard jumper, a denim jacket).
           Theo at 10, 11, 13, 16, 19 and 20: a sandy mop with a cowlick, the
           red-and-white striped tee he never grows out of (a plaster on his
           cheek at ten), a grey hoodie at thirteen, a navy jacket at sixteen,
           an olive jacket at nineteen and twenty.  Children are drawn with a
           bigger head on a smaller body (age_scale), so the same drawing grows
           up across the film.
  the hill render_hill()   a hill above the town with one old oak, a rope
                           swing, a fence; golden afternoon, leaves falling.
                           The trunk has "I + T" carved in a heart, and a
                           notch for every year he came back.
  ground   render_close()  close-ups: the dig spot from above (grass,
                           leaves, the hole, the tin), the tin's lid and what
                           is inside it, the notes, his letter, the
                           photo, the pinky promise, the cupcake
  street   render_street() moving day: his house with a SOLD sign, the
                           moving van, his mum's car pulling away
  the past memory_grade()  2016 as a warm, washed home-video memory

The tin: a red biscuit tin with white stars, masking tape across the lid in
two kids' writing: TIME CAPSULE / DO NOT OPEN TILL WE'RE 20!! / IVY + THEO.
"""
import math
import os
import sys

import cv2
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in ("umbrella-girl", "paper-planes", "first-date", "lost-ring", "snow-heart", "last-bus", "night-shift",
            "rival", "red-thread", "library-book"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_book as K  # noqa: E402
import toon_cafe as CF  # noqa: E402
import toon_chars as C  # noqa: E402
import toon_night as N  # noqa: E402
import toon_planes as PP  # noqa: E402
import toon_rival as R  # noqa: E402
import toon_thread as T  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01, lerp,  # noqa
                      lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P
F_XBOLD, F_BOLD = R.F_XBOLD, R.F_BOLD
FONTS = os.path.join(HERE, "..", "assets", "fonts")
KID_THEO = os.path.join(FONTS, "GochiHand-Regular.ttf")       # Theo at ten and eleven
KID_IVY = os.path.join(FONTS, "ComingSoon-Regular.ttf")        # Ivy at ten
TEEN13 = os.path.join(FONTS, "PatrickHand-Regular.ttf")        # thirteen
TEEN16 = os.path.join(FONTS, "Kalam-Regular.ttf")              # sixteen
ADULT = CF.HIS                                                 # Caveat: nineteen
HAND_OF = {10: KID_THEO, 11: KID_THEO, 13: TEEN13, 16: TEEN16, 19: ADULT, 20: ADULT}
INK_OF = {10: "#2a52a8", 11: "#4a4a52", 13: "#1e3a8a", 16: "#22242e", 19: "#1c2f6b", 20: "#1c2f6b"}
TIN, TIN_SH, TIN_HI = "#c8382e", "#962620", "#e8645a"
TAPE, TAPE_SH = "#ecdcae", "#d2bf8c"
STRIPE = "#c8402e"

# ================================================================= people
IVY = dict(C.MAYA, skin="#f6d6c0", skin_sh="#dfb096", skin_dk="#c08c74", blush="#f2a09a",
           hair="#a0502c", hair_hi="#d27c4a", hair_sh="#6a3018", brow="#7a3a20", lash="#2a1810",
           iris_top="#2f5a3e", iris_bot="#7aa070", lips="#d98080", mouth="#5a2a2c",
           top="#d8a03a", top_sh="#b07e22", top_hi="#ecc060", jacket="#6a8ab4", jacket_sh="#4a6a94",
           jacket_hi="#8aa8cc", sleeve="#6a8ab4", sleeve_sh="#4a6a94", pants="#3a4a6a", pants_sh="#28344c",
           shoes="#f0ece4", shoes_sh="#c4beb2", bobble="#e0483a", scrunchie="#f2c230")
IVY10 = dict(IVY, top="#f6cc48", top_sh="#d8a82a", top_hi="#fce07a", jacket="#5a82b8", jacket_sh="#3e6496",
             jacket_hi="#7ea0cc", sleeve="#f6cc48", sleeve_sh="#d8a82a", pants="#5a82b8", pants_sh="#3e6496",
             shoes="#e04a3a", shoes_sh="#a83226")
THEO = dict(C.BOY, skin="#efc6a6", skin_sh="#d2a284", skin_dk="#b48266", blush="#ec9a8e",
            hair="#9a6a3a", hair_hi="#c89458", hair_sh="#6a4422", brow="#6a4426", lash="#24160e",
            iris_top="#3a5470", iris_bot="#8aa8c8", lips="#c48070", mouth="#4a2622",
            top="#f4efe6", top_sh="#d8d0c2", top_hi="#ffffff", stripe=STRIPE,
            jacket="#6a7448", jacket_sh="#4e5634", jacket_hi="#8a9460", sleeve="#6a7448", sleeve_sh="#4e5634",
            pants="#3a3a44", pants_sh="#26262e", shoes="#e8e2d8", shoes_sh="#bab2a4")
THEO10 = dict(THEO, sleeve="#f4efe6", sleeve_sh="#d8d0c2", pants="#5a7aa8", pants_sh="#3e5a86",
              shoes="#3a6ac8", shoes_sh="#284a90", jacket=None)
THEO13 = dict(THEO, jacket="#8a8a92", jacket_sh="#6a6a72", jacket_hi="#a8a8b0", sleeve="#8a8a92",
              sleeve_sh="#6a6a72", pants="#4a5a7a", pants_sh="#344260")
THEO16 = dict(THEO, jacket="#2e3e66", jacket_sh="#1e2a4a", jacket_hi="#46588a", sleeve="#2e3e66",
              sleeve_sh="#1e2a4a")
PALS = {("ivy", 10): IVY10, ("ivy", 20): IVY, ("theo", 10): THEO10, ("theo", 11): THEO10, ("theo", 13): THEO13,
        ("theo", 16): THEO16, ("theo", 19): THEO, ("theo", 20): THEO}
# head scale, body scale (relative to s): children have a bigger head on a smaller body
AGE_SCALE = {10: (0.9, 0.64), 11: (0.91, 0.67), 13: (0.95, 0.8), 16: (0.99, 0.94), 19: (1.0, 1.0), 20: (1.0, 1.0)}


def pal(who, age, over=None):
    P = dict(PALS.get((who, age)) or PALS[(who, 20 if who == "ivy" else 20)])
    if over:
        P.update(over)
    return P


# ----------------------------------------------------------------- hair
def _braid(cv, c, s, P, pts, w0, w1, tie=None, a=1.0):
    """a plaited braid along pts (local units), from width w0 to w1; tie: colour of the band at its end"""
    path = spline([_P(c, s, x, y) for x, y in pts], closed=False, tension=0.5)
    meas = skia.PathMeasure(path, False)
    L = meas.getLength()
    n = 40
    left, right, mids = [], [], []
    for i in range(n + 1):
        u = i / n
        pos, tan = meas.getPosTan(L * u)
        w = lerp(w0, w1, u) * s * 0.5
        nx, ny = -tan.y(), tan.x()
        left.append((pos.x() + nx * w, pos.y() + ny * w))
        right.append((pos.x() - nx * w, pos.y() - ny * w))
        mids.append((pos.x(), pos.y(), nx, ny, w))
    shape = poly(left + right[::-1])
    cv.drawPath(shape, fill(P["hair"], a, shader=lin(left[0], right[0], [P["hair_hi"], P["hair"], P["hair_sh"]])))
    # the plaits: alternate lobes, each a crescent down and across
    k = max(4, int(L / (w0 * s * 0.55)))
    for j in range(k):
        u0, u1 = j / k, (j + 1) / k
        i0_, i1_ = int(u0 * n), min(n, int(u1 * n))
        x0, y0, nx, ny, w = mids[i0_]
        x1, y1, _, _, _ = mids[i1_]
        sd = 1 if j % 2 else -1
        lob = skia.Path()
        lob.moveTo(x0 + sd * nx * w, y0 + sd * ny * w)
        lob.quadTo(x0 * 0.3 + x1 * 0.7 + sd * nx * w * 0.2, y0 * 0.3 + y1 * 0.7 + sd * ny * w * 0.2,
                   x1 - sd * nx * w * 0.15, y1 - sd * ny * w * 0.15)
        cv.drawPath(lob, stroke(P["hair_sh"], 2.2 * s, a=0.75 * a))
        cv.drawLine(x0 + sd * nx * w * 0.55, y0 + sd * ny * w * 0.55, x0 * 0.5 + x1 * 0.5 + sd * nx * w * 0.2,
                    y0 * 0.5 + y1 * 0.5 + sd * ny * w * 0.2, stroke(P["hair_hi"], 2.4 * s, a=0.45 * a))
    cv.drawPath(shape, stroke(P["hair_sh"], 1.4 * s, a=0.6 * a))
    if tie:
        pos, tan = meas.getPosTan(L)
        cv.drawCircle(pos.x(), pos.y(), w1 * 0.55 * s, fill(tie, a))
        cv.drawCircle(pos.x() - w1 * 0.15 * s, pos.y() - w1 * 0.15 * s, w1 * 0.18 * s, fill("#ffffff", 0.45 * a))
        tail = poly([(pos.x() - w1 * 0.45 * s * tan.y() * 0 - w1 * 0.4 * s, pos.y()),
                     (pos.x() + w1 * 0.4 * s, pos.y()),
                     (pos.x() + tan.x() * 34 * s + w1 * 0.6 * s, pos.y() + tan.y() * 34 * s),
                     (pos.x() + tan.x() * 30 * s - w1 * 0.6 * s, pos.y() + tan.y() * 36 * s)])
        cv.drawPath(tail, fill(P["hair"], a))
        for q in (-1, 0, 1):
            cv.drawLine(pos.x() + q * w1 * 0.2 * s, pos.y() + 4 * s, pos.x() + tan.x() * 30 * s + q * w1 * 0.4 * s,
                        pos.y() + tan.y() * 34 * s, stroke(P["hair_sh"], 1.2 * s, a=0.6 * a))
        cv.drawCircle(pos.x(), pos.y(), w1 * 0.5 * s, fill(tie, a))
        cv.drawCircle(pos.x() - w1 * 0.15 * s, pos.y() - w1 * 0.15 * s, w1 * 0.16 * s, fill("#ffffff", 0.45 * a))


def _ivy_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    if st.get("age", 20) <= 11:
        pts = [(-62 + dx, -40), (-72 + dx, 20), (-66, 60), (-30, 66), (30, 66), (66, 60), (72 + dx, 20), (62 + dx, -40),
               (dx, -100)]
    else:
        t = st.get("t", 0.0)
        sw = math.sin(t * 1.6) * 2.5 + st.get("wind", 0.0) * 10
        pts = [(-62 + dx, -40), (-74 + dx, 30), (-84 + sw, 130), (-76 + sw, 190), (-30, 176), (40, 176),
               (80 + sw, 190), (86 + sw, 130), (74 + dx, 30), (62 + dx, -40), (dx, -98)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4),
                fill(P["hair_sh"], shader=lin(_P(c, s, 0, -90), _P(c, s, 0, 180), [P["hair"], P["hair_sh"]])))


def _ivy_hair_front(cv, c, s, P, st):
    """auburn; at ten a straight fringe and two braids with red bobbles; at
    twenty a side-swept fringe and one braid over her right shoulder, a
    yellow scrunchie"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    kid = st.get("age", 20) <= 11
    hs = lin(_P(c, s, 0, -100), _P(c, s, 0, 0), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.45, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-58 + dx * 0.4, -4), (-64 + dx * 0.5, -46), (-46 + dx * 0.8, -86), (dx, -100), (46 + dx * 0.9, -88),
           (64 + dx * 0.5, -46), (58 + dx * 0.3, -4), (52 + dx * 0.5, -34), (30 + dx, -52), (dx, -58),
           (-30 + dx, -52), (-52 + dx * 0.5, -34)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    if kid:
        # a straight fringe, cut a little crooked
        fr = [(-56 + dx * 0.5, -36), (-50 + dx, -80), (dx, -94), (50 + dx, -80), (56 + dx * 0.5, -36)]
        for i in range(9):
            fr.append((52 - 13 * i + dx, -34 - 4 * hash01(i, 5) - (6 if i % 2 else 0)))
        cv.drawPath(spline([_P(c, s, x, y) for x, y in fr], tension=0.3), hp)
        for k in range(7):
            p = skia.Path()
            p.moveTo(*_P(c, s, -36 + 12 * k + dx, -86))
            p.lineTo(*_P(c, s, -40 + 13 * k + dx, -40))
            cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.35))
        cv.drawLine(*_P(c, s, dx, -100), *_P(c, s, dx, -84), stroke(P["hair_sh"], 2 * s, a=0.5))   # the parting
        sw = math.sin(t * 2.2) * 3
        for sd in (-1, 1):
            if sd * turn > 0.55:
                continue
            x0 = sd * 60 + dx * 0.4
            _braid(cv, c, s, P, [(x0, -20), (x0 + sd * 12, 30), (x0 + sd * 16 + sw, 90), (x0 + sd * 14 + sw, 140)],
                   26, 18, tie=P["bobble"])
    else:
        part = 20 + dx
        fr = skia.Path()
        fr.moveTo(*_P(c, s, part, -98))
        fr.cubicTo(*_P(c, s, part - 40, -92), *_P(c, s, -62 + dx, -66), *_P(c, s, -60 + dx * 0.5, -20))
        fr.cubicTo(*_P(c, s, -44 + dx, -44), *_P(c, s, -12 + dx, -56), *_P(c, s, part + 8, -60))
        fr.close()
        cv.drawPath(fr, hp)
        for k in range(5):
            p = skia.Path()
            p.moveTo(*_P(c, s, part - 4 - 6 * k, -92))
            p.quadTo(*_P(c, s, part - 30 - 8 * k, -76), *_P(c, s, -40 + dx - 4 * k, -40 + 4 * k))
            cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.4))
        # loose hair down the left side, the braid over the right shoulder (screen left)
        K._wave_lock(cv, c, s, P, 56 + dx * 0.5, 1, -40, 150, math.sin(t * 1.6) * 1.5, w=18)
        sw = math.sin(t * 1.4) * 2 + st.get("wind", 0.0) * 6
        if turn < 0.6:
            _braid(cv, c, s, P, [(-58 + dx * 0.4, -10), (-70 + dx * 0.3, 50), (-64 + sw, 130), (-52 + sw, 210)],
                   30, 20, tie=P["scrunchie"])
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -34 + dx, -84))
    sh.quadTo(*_P(c, s, dx, -98), *_P(c, s, 30 + dx, -86))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.5, blur=1.5 * s))


def _theo_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    pts = [(-68 + dx, -40), (-74 + dx, 10), (-62, 40), (-30, 46), (30, 46), (62, 40), (74 + dx, 10), (68 + dx, -40),
           (dx, -112)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4), fill(P["hair_sh"]))


def _theo_hair_front(cv, c, s, P, st):
    """a sandy mop, messy, falling over his brow, a cowlick at the crown"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    age = st.get("age", 20)
    vol = 1.12 if age <= 11 else (1.06 if age <= 13 else 1.0)
    sw = wobble(t, 0.3, 1.3, 1.5) + st.get("wind", 0.0) * 8
    hs = lin(_P(c, s, 0, -118), _P(c, s, 0, 10), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.5, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-62 + dx * 0.4, -6), (-70 * vol + dx * 0.5, -48), (-56 * vol + dx * 0.8, -94 * vol),
           (dx, -114 * vol), (56 * vol + dx * 0.9, -96 * vol), (70 * vol + dx * 0.5, -48), (62 + dx * 0.3, -6),
           (52 + dx * 0.5, -40), (dx, -60), (-52 + dx * 0.5, -40)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    # tufts falling over the brow
    tips = [(-56, -34), (-40, -18), (-20, -26), (-2, -10), (18, -22), (36, -12), (54, -30)]
    for i, (tx, ty) in enumerate(tips):
        ln = 1.0 + 0.1 * hash01(i, 3)
        tuft = skia.Path()
        tuft.moveTo(*_P(c, s, tx - 16 + dx, -80))
        tuft.quadTo(*_P(c, s, tx - 14 + dx + sw * 0.3, -46), *_P(c, s, tx + 10 + dx + sw * 0.5, ty * ln))
        tuft.quadTo(*_P(c, s, tx + 2 + dx, -52), *_P(c, s, tx + 18 + dx, -80))
        tuft.close()
        cv.drawPath(tuft, hp)
        cv.drawPath(tuft, stroke(P["hair_sh"], 1.1 * s, a=0.35))
    # over the ears
    for sd in (-1, 1):
        if sd * turn > 0.5:
            continue
        x0 = sd * 64 * vol + dx * 0.4
        side = [(x0 - sd * 8, -60), (x0 + sd * 8, -30), (x0 + sd * 6, 4), (x0 - sd * 6, 10), (x0 - sd * 10, -24)]
        cv.drawPath(spline([_P(c, s, x, y) for x, y in side], tension=0.4), hp)
    # the cowlick
    ck = skia.Path()
    ck.moveTo(*_P(c, s, 10 + dx, -104 * vol))
    ck.cubicTo(*_P(c, s, 14 + dx, -128 * vol), *_P(c, s, 34 + dx + sw, -132 * vol), *_P(c, s, 40 + dx + sw, -120 * vol))
    ck.cubicTo(*_P(c, s, 30 + dx, -122 * vol), *_P(c, s, 24 + dx, -116 * vol), *_P(c, s, 22 + dx, -100 * vol))
    ck.close()
    cv.drawPath(ck, hp)
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -34 + dx, -96 * vol))
    sh.quadTo(*_P(c, s, dx, -110 * vol), *_P(c, s, 36 + dx, -96 * vol))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.45, blur=1.5 * s))


HAIR = {"ivy": (_ivy_hair_back, _ivy_hair_front), "theo": (_theo_hair_back, _theo_hair_front)}


# ----------------------------------------------------------------- bodies (in body units: neck at y=86)
def _stripes(cv, c, s, path, P, x0, x1, y0, y1, step=34, w=14):
    cv.save()
    cv.clipPath(path, doAntiAlias=True)
    y = y0
    while y < y1:
        cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, x0, y), *_P(c, s, x1, y + w)), fill(P["stripe"], 0.92))
        y += step
    cv.restore()


def _ivy_torso(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    kid = st.get("age", 20) <= 11
    body = K._torso_shape(c, s, dx, by, bot, sw=0.96)
    cv.drawPath(body, fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["top_hi"], P["top"],
                                                                                      P["top_sh"]])))
    if kid:
        # a yellow tee with a white star; denim dungarees: the bib and straps
        cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 34 * s, 12 * s), fill(P["skin_sh"]))
        bib = poly([_P(c, s, -66 + dx, 250), _P(c, s, 66 + dx, 250), _P(c, s, 72 + dx, bot + 4),
                    _P(c, s, -72 + dx, bot + 4)])
        cv.drawPath(bib, fill(P["jacket"], shader=lin(_P(c, s, 0, 250), _P(c, s, 0, bot), [P["jacket_hi"],
                                                                                          P["jacket"]])))
        cv.drawPath(rrect(*_P(c, s, -30 + dx, 290), 60 * s, 44 * s, 6 * s), stroke(P["jacket_sh"], 2.4 * s))
        for sd in (-1, 1):
            strap = skia.Path()
            strap.moveTo(*_P(c, s, sd * 58 + dx, 252))
            strap.lineTo(*_P(c, s, sd * 70 + dx, 100 + by))
            cv.drawPath(strap, stroke(P["jacket_sh"], 26 * s))
            cv.drawPath(strap, stroke(P["jacket"], 20 * s))
            cv.drawCircle(*_P(c, s, sd * 58 + dx, 262), 7 * s, fill("#e8c860"))
        with Xf(cv, *_P(c, s, dx + 4, 180), s=s):
            pts = []
            for i in range(10):
                r = 30 if i % 2 == 0 else 13
                a = -math.pi / 2 + i * math.pi / 5
                pts.append((r * math.cos(a), r * math.sin(a)))
            cv.drawPath(poly(pts), fill("#ffffff", 0.9))
        return
    # a mustard jumper (ribbed collar) under an open denim jacket
    cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 36 * s, 12 * s), fill(P["top_sh"]))
    cv.drawPath(ellipse(*_P(c, s, dx, 88 + by), 30 * s, 8 * s), fill(P["skin_sh"]))
    for k in range(9):
        xx = -50 + 12.5 * k
        cv.drawLine(*_P(c, s, xx + dx, 120), *_P(c, s, xx * 1.05 + dx, bot), stroke(P["top_sh"], 1.4 * s, a=0.4))
    if st.get("jacket", True):
        for sd in (-1, 1):
            fr = [(sd * 34 + dx, 92 + by), (sd * 96 + dx, 104 + by), (sd * 130 + dx, 170), (sd * 134 + dx, bot),
                  (sd * 62 + dx, bot + 4), (sd * 52 + dx, 240), (sd * 44 + dx, 130)]
            cv.drawPath(poly([_P(c, s, x, y) for x, y in fr]),
                        fill(P["jacket"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["jacket_hi"], P["jacket"],
                                                                                       P["jacket_sh"]])))
            col = poly([_P(c, s, sd * 34 + dx, 92 + by), _P(c, s, sd * 74 + dx, 98 + by), _P(c, s, sd * 60 + dx, 170)])
            cv.drawPath(col, fill(P["jacket_sh"]))
            cv.drawLine(*_P(c, s, sd * 54 + dx, 180), *_P(c, s, sd * 60 + dx, bot), stroke("#e8c860", 1.6 * s, a=0.7))
            cv.drawPath(rrect(*_P(c, s, sd * 96 - 20 + dx, 210), 40 * s, 34 * s, 4 * s), stroke(P["jacket_sh"], 2 * s))


def _theo_torso(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    age = st.get("age", 20)
    body = K._torso_shape(c, s, dx, by, bot, sw=1.04)
    cv.drawPath(body, fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["top_hi"], P["top"],
                                                                                      P["top_sh"]])))
    _stripes(cv, c, s, body, P, -160, 160, 130, bot + 10)
    cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 34 * s, 12 * s), fill(P["skin_sh"]))
    nk = skia.Path()
    nk.moveTo(*_P(c, s, -34 + dx, 90 + by))
    nk.quadTo(*_P(c, s, dx, 110 + by), *_P(c, s, 34 + dx, 90 + by))
    cv.drawPath(nk, stroke(P["stripe"], 5 * s))
    jk = P.get("jacket")
    if not jk:
        return
    hood = age == 13
    for sd in (-1, 1):
        fr = [(sd * 36 + dx, 92 + by), (sd * 100 + dx, 104 + by), (sd * 134 + dx, 170), (sd * 136 + dx, bot),
              (sd * 60 + dx, bot + 4), (sd * 50 + dx, 240), (sd * 44 + dx, 130)]
        cv.drawPath(poly([_P(c, s, x, y) for x, y in fr]),
                    fill(jk, shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["jacket_hi"], jk, P["jacket_sh"]])))
        if hood:
            cv.drawLine(*_P(c, s, sd * 30 + dx, 110), *_P(c, s, sd * 36 + dx, 230), stroke("#f2f2f2", 3 * s))
            cv.drawCircle(*_P(c, s, sd * 36 + dx, 236), 5 * s, fill("#f2f2f2"))
        else:
            col = poly([_P(c, s, sd * 36 + dx, 92 + by), _P(c, s, sd * 80 + dx, 96 + by), _P(c, s, sd * 62 + dx, 176)])
            cv.drawPath(col, fill(P["jacket_sh"]))
            cv.drawPath(rrect(*_P(c, s, sd * 100 - 22 + dx, 260), 44 * s, 36 * s, 4 * s), stroke(P["jacket_sh"], 2 * s))
    if hood:
        cv.drawPath(spline([_P(c, s, x + dx, y + by) for x, y in ((-90, 104), (-60, 76), (0, 70), (60, 76), (90, 104),
                                                                  (40, 96), (0, 94), (-40, 96))], tension=0.4),
                    fill(P["jacket_sh"]))


TORSO = {"ivy": _ivy_torso, "theo": _theo_torso}


# ----------------------------------------------------------------- props held in the hands
def cupcake(cv, x, y, s, t=0.0, lit=1.0, a=1.0):
    """a cupcake with pink icing and one candle; (x, y) the bottom of the case"""
    with Xf(cv, x, y, s=s):
        case = poly([(-46, 0), (46, 0), (58, -58), (-58, -58)])
        cv.drawPath(case, fill("#7ab8d8", a))
        for k in range(8):
            cv.drawLine(-42 + 12 * k, -2, -52 + 15 * k, -56, stroke("#5a98b8", 2.5, a=a))
        ic = spline([(-62, -56), (-66, -80), (-40, -104), (-10, -112), (20, -110), (52, -96), (66, -74), (60, -54)],
                    tension=0.5)
        cv.drawPath(ic, fill("#f4a6c0", a))
        cv.drawPath(ellipse(-16, -96, 26, 8), fill("#ffd8e6", 0.8 * a))
        for i in range(12):
            cv.drawPath(rrect(-50 + 100 * hash01(i, 1), -100 + 40 * hash01(i, 2), 7, 3, 1.5),
                        fill(("#f2c230", "#5ab0e0", "#ffffff", "#6ac86a")[i % 4], a))
        cv.drawPath(rrect(-5, -168, 10, 60, 3), fill("#ffffff", a))
        for k in range(4):
            cv.drawLine(-5, -160 + 14 * k, 5, -154 + 14 * k, stroke("#e04a6a", 2.5, a=a))
        cv.drawLine(0, -168, 0, -178, stroke("#2a2a2a", 2, a=a))
        if lit > 0:
            fl = 1 + 0.12 * math.sin(t * 23) + 0.08 * math.sin(t * 37)
            cv.drawCircle(0, -196, 60 * lit, fill("#ffb040", 0.22 * lit * a, blur=26))
            cv.drawPath(ellipse(math.sin(t * 9) * 1.5, -194, 8 * lit, 17 * fl * lit), fill("#ffb030", 0.95 * a))
            cv.drawPath(ellipse(0, -188, 4 * lit, 8 * lit), fill("#fff6c0", a))


def paper_note(cv, x, y, s, rot=0.0, w=300, h=220, col="#f8f4e8", lines=None, font=None, size=30, ink="#22242e",
               a=1.0, ruled=True, bag=False, back=False, progress=1e9, seed=0):
    """a folded-out note: (x, y) its centre"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-w / 2 + 6, -h / 2 + 8, w, h, 4), fill("#000", 0.22 * a, blur=8))
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 3), fill(col, a))
        cv.drawLine(-w / 2, 0, w / 2, 0, stroke(shade(col, 0.9), 1.5, a=0.5 * a))          # the fold
        if ruled and not back:
            for k in range(int(h / 34)):
                yy = -h / 2 + 40 + 34 * k
                cv.drawLine(-w / 2 + 6, yy, w / 2 - 6, yy, stroke("#9bb7dd", 1.2, a=0.6 * a))
            cv.drawLine(-w / 2 + 36, -h / 2, -w / 2 + 36, h / 2, stroke("#e29a9a", 1.4, a=0.6 * a))
        if lines and not back:
            CF.handwriting(cv, lines, -w / 2 + 46, -h / 2 + 64, font or ADULT, size, ink, alpha=0.92 * a,
                           line_h=34 * (size / 30) if size < 40 else size * 1.12, progress=progress, seed=seed)
        if bag:          # a zip bag around it
            cv.drawPath(rrect(-w / 2 - 22, -h / 2 - 34, w + 44, h + 56, 10), fill("#eaf4ff", 0.16 * a))
            cv.drawPath(rrect(-w / 2 - 22, -h / 2 - 34, w + 44, h + 56, 10), stroke("#ffffff", 2, a=0.5 * a))
            cv.drawRect(skia.Rect.MakeLTRB(-w / 2 - 22, -h / 2 - 34, w / 2 + 22, -h / 2 - 20), fill("#c8e0f8", 0.5 * a))
            cv.drawLine(-w / 2 - 10, -h / 2 + 30, -w / 2 + 40, h / 2 + 10, stroke("#ffffff", 6, a=0.25 * a))


def trowel(cv, x, y, s, rot=0.0, a=1.0, dirt=0.0):
    """a garden trowel: (x, y) the end of the handle"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-14, -150, 28, 150, 12), fill("#3a8a4a", a))
        cv.drawPath(rrect(-8, -144, 8, 138, 4), fill("#6ac07a", 0.5 * a))
        cv.drawRect(skia.Rect.MakeLTRB(-5, -190, 5, -150), fill("#a8a8b0", a))
        bl = spline([(-36, -190), (-30, -260), (0, -330), (30, -260), (36, -190), (0, -176)], tension=0.4)
        cv.drawPath(bl, fill("#b8bcc4", a))
        cv.drawPath(ellipse(-10, -250, 10, 40), fill("#ffffff", 0.35 * a))
        if dirt > 0:
            cv.drawPath(ellipse(0, -300, 26, 30), fill("#5a3e28", 0.8 * dirt * a))


def shovel(cv, x, y, s, rot=0.0, a=1.0, dirt=0.0):
    """a spade: (x, y) the top of the handle (the grip)"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-40, -16, 80, 30, 12), fill("#2a2a2a", a))
        cv.drawRect(skia.Rect.MakeLTRB(-9, 10, 9, 640), fill("#b08a5a", a))
        cv.drawRect(skia.Rect.MakeLTRB(-9, 10, -2, 640), fill("#d0aa78", 0.6 * a))
        blade = poly([(-56, 640), (56, 640), (60, 800), (0, 840), (-60, 800)])
        cv.drawPath(blade, fill("#8a8e96", a))
        cv.drawPath(poly([(-40, 650), (-20, 650), (-26, 800), (-46, 790)]), fill("#c0c4cc", 0.5 * a))
        if dirt > 0:
            cv.drawPath(ellipse(0, 790, 50, 40), fill("#5a3e28", 0.7 * dirt * a))


# ----------------------------------------------------------------- arms
def _arms(cv, c, s, P, st, who, dx, by, out):
    arms = st.get("arms", "side")
    if arms == "none":
        return
    k = ease_out(clamp(st.get("k", 1.0)))
    t = st.get("t", 0.0)
    female = who == "ivy"
    sw = 0.96 if female else 1.04
    sl, sl_sh = P["sleeve"], P["sleeve_sh"]
    L = (-100 * sw + dx, 150 + by)
    Rr = (100 * sw + dx, 150 + by)
    arm = PP._arm

    def hand_at(hd, rot, flip=False, open_k=0.3):
        PP.hand(cv, *_P(c, s, *hd), s * 0.95, rot, P, open_k=open_k, flip=flip)

    def sleeve(a, e, h):
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, *h))
        cv.drawPath(p, stroke(sl_sh, 52 * s, cap="round"))
        cv.drawPath(p, stroke(sl, 44 * s, cap="round"))

    if arms == "side":
        if st.get("trowel"):
            trowel(cv, *_P(c, s, 136 + dx, 440), s * 0.45, rot=178)
        for sd, shp in ((-1, L), (1, Rr)):
            arm(cv, c, s, shp, (sd * 142 * sw + dx, 300), (sd * 132 + dx, 430), P, sl, sl_sh, sl_sh,
                hand_rot=sd * 172, open_k=0.3, flip=sd > 0)
        return
    if arms == "wave":          # her/his left arm down, the right hand up and waving (screen right)
        arm(cv, c, s, L, (-142 * sw + dx, 300), (-132 + dx, 430), P, sl, sl_sh, sl_sh, hand_rot=-172, open_k=0.3)
        u = k
        hd = (lerp(130, 190, u) + dx + 14 * math.sin(t * 9) * u, lerp(430, 20, u))
        sleeve(Rr, (lerp(150, 214, u) * sw + dx, lerp(330, 220, u)), hd)
        hand_at(hd, lerp(170, 12 + 14 * math.sin(t * 9), u), flip=True, open_k=0.95)
        return
    if arms == "note":          # a note held up in both hands, read (we see its back)
        ny = lerp(430, st.get("note_y", 300), k)
        sleeve(L, (-150 * sw + dx, 330), (-80 + dx, ny + 40))
        sleeve(Rr, (150 * sw + dx, 330), (80 + dx, ny + 40))
        with Xf(cv, *_P(c, s, dx, ny), rot=st.get("note_rot", -3.0)):
            w, h = 220 * s, 160 * s
            cv.drawPath(rrect(-w / 2, -h / 2, w, h, 3 * s), fill("#f4f0e4"))
            cv.drawLine(-w / 2, 0, w / 2, 0, stroke("#d8d0c0", 1.5 * s))
            for kk in range(4):      # the writing showing through
                cv.drawLine(-w / 2 + 30 * s, -h / 2 + (40 + 28 * kk) * s, w / 2 - (40 + 30 * (kk % 2)) * s,
                            -h / 2 + (40 + 28 * kk) * s, stroke("#8890a8", 2 * s, a=0.25))
        hand_at((-84 + dx, ny + 44), 40, open_k=0.2)
        hand_at((84 + dx, ny + 44), -40, flip=True, open_k=0.2)
        return
    if arms == "tin":           # the tin held at the chest in both hands
        ty = lerp(430, st.get("tin_y", 320), k)
        sleeve(L, (-150 * sw + dx, 330), (-86 + dx, ty + 10))
        sleeve(Rr, (150 * sw + dx, 330), (86 + dx, ty + 10))
        tin(cv, *_P(c, s, dx, ty), s * 0.5, rot=st.get("tin_rot", 0.0), view="side", dirt=st.get("dirt", 0.0))
        hand_at((-92 + dx, ty + 14), 60, open_k=0.4)
        hand_at((92 + dx, ty + 14), -60, flip=True, open_k=0.4)
        return
    if arms == "cupcake":       # a cupcake held out at the chest, the other hand under it
        cy = lerp(430, st.get("cake_y", 300), k)
        sleeve(L, (-150 * sw + dx, 330), (-40 + dx, cy + 30))
        sleeve(Rr, (150 * sw + dx, 330), (50 + dx, cy + 34))
        cupcake(cv, *_P(c, s, 6 + dx, cy + 4), s * 0.9, t=t, lit=st.get("lit", 1.0))
        hand_at((-36 + dx, cy + 30), 70, open_k=0.6)
        hand_at((48 + dx, cy + 34), -80, flip=True, open_k=0.6)
        out["flame"] = _P(c, s, 6 + dx, cy + 4 - 0.9 * 196)
        return
    if arms == "pinky":         # the right hand raised, little finger out (wide shots)
        arm(cv, c, s, L, (-142 * sw + dx, 300), (-132 + dx, 430), P, sl, sl_sh, sl_sh, hand_rot=-172, open_k=0.3)
        u = k
        hd = (lerp(130, 150, u) + dx, lerp(430, 150, u))
        sleeve(Rr, (lerp(150, 200, u) * sw + dx, lerp(330, 300, u)), hd)
        hand_at(hd, lerp(170, 20, u), flip=True, open_k=0.05)
        cv.drawLine(*_P(c, s, hd[0] + 10, hd[1] - 40), *_P(c, s, hd[0] + 22, hd[1] - 74), stroke(P["skin"], 12 * s))
        return
    if arms == "mouth":         # both hands over the mouth
        u = k
        for sd, shp in ((-1, L), (1, Rr)):
            hd = (sd * lerp(120, 16, u) + dx, lerp(430, 120, u))
            sleeve(shp, (sd * lerp(150, 116, u) * sw + dx, lerp(330, 300, u)), hd)
            hand_at(hd, -sd * lerp(-170, 14, u), flip=sd > 0, open_k=0.15)
        return
    if arms == "dig":           # kneeling: both hands down at the ground, the trowel in the right
        ph = st.get("dig_ph", 0.0)
        u = math.sin(2 * math.pi * ph)
        gy = st.get("ground_y", 470)
        hdL = (-70 + dx, gy - 10)
        hdR = (70 + dx + 10 * u, gy - 30 - 22 * max(0.0, u))
        sleeve(L, (-150 * sw + dx, 330), hdL)
        sleeve(Rr, (150 * sw + dx, 330), hdR)
        hand_at(hdL, 150, open_k=0.6)
        trowel(cv, *_P(c, s, hdR[0], hdR[1] + 10), s * 0.42, rot=170 - 20 * u, dirt=1.0)
        hand_at(hdR, -160, flip=True, open_k=0.1)
        return
    if arms == "lower":         # kneeling: the tin lowered into the hole in both hands
        gy = st.get("ground_y", 470)
        ty = lerp(330, gy, k)
        sleeve(L, (-150 * sw + dx, 330), (-80 + dx, ty))
        sleeve(Rr, (150 * sw + dx, 330), (80 + dx, ty))
        if st.get("bag"):
            zip_bag(cv, *_P(c, s, dx, ty - 40), s * 0.9, rot=-6, age=st.get("bag_age", st.get("age", 11)))
        else:
            tin(cv, *_P(c, s, dx, ty - 6), s * 0.48, view="side")
        hand_at((-86 + dx, ty + 4), 60, open_k=0.4)
        hand_at((86 + dx, ty + 4), -60, flip=True, open_k=0.4)
        return
    if arms == "shovel":        # a spade over the right shoulder, the left arm down
        arm(cv, c, s, L, (-142 * sw + dx, 300), (-132 + dx, 430), P, sl, sl_sh, sl_sh, hand_rot=-172, open_k=0.3)
        hd = (120 + dx, 210)
        shovel(cv, *_P(c, s, 40 + dx, 60), s * 0.55, rot=160)
        sleeve(Rr, (150 * sw + dx, 340), hd)
        hand_at(hd, -150, flip=True, open_k=0.1)
        return
    if arms == "hold":          # hands together in front, low
        sleeve(L, (-150 * sw + dx, 330), (-30 + dx, 420))
        sleeve(Rr, (150 * sw + dx, 330), (30 + dx, 424))
        hand_at((-30 + dx, 420), 70, open_k=0.3)
        hand_at((30 + dx, 424), -70, flip=True, open_k=0.3)
        return


# ----------------------------------------------------------------- the person
def person(cv, x, y, s, st):
    """Ivy or Theo from the waist up (bot) or full length (legs=True), at any
    age.  (x, y) the centre of the face, s the adult scale; st: who, age
    (10 | 11 | 13 | 16 | 19 | 20), arms, k, the face keys of toon_chars, bot,
    legs, pose, ph, plaster (Theo at ten), view ('front' | 'back')"""
    who = st.get("who", "ivy")
    age = st.get("age", 20)
    P = pal(who, age, st.get("pal_over"))
    female = who == "ivy"
    hs_, bs_ = AGE_SCALE[age]
    hs, bsc = s * hs_, s * bs_
    t = st.get("t", 0.0)
    st = dict(st)
    st.setdefault("blink", blink_curve(t + (1.7 if female else 0.4), 2.9 if female else 2.3))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    out = {}
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    c = (x, y + st.get("bounce", 0.0))
    cb = (x, c[1] + 86 * hs - 86 * bsc)           # the body's frame: its neck under the chin
    if st.get("legs"):
        pose = st.get("pose", "stand")
        if st.get("shadow", True):
            fy = cb[1] + {"sit": 1000, "kneel": 710}.get(pose, 1050) * bsc
            cv.drawPath(ellipse(x + 20 * bsc, fy, 150 * bsc, 26 * bsc), fill("#000", 0.25, blur=14 * bsc))
        bob = -abs(math.sin(2 * math.pi * st.get("ph", 0.0))) * 10 if pose == "walk" else 0.0
        if pose == "kneel":
            _legs_kneel(cv, cb, bsc, P)
        else:
            N._legs_n(cv, (cb[0], cb[1] + bob * bsc), bsc, P, pose, st.get("ph", 0.0), st.get("k", 0.0))
    if st.get("view") == "back":
        return _back(cv, c, cb, hs, bsc, P, st, who)
    hb, hf = HAIR[who]
    hb(cv, c, hs, P, st)
    cv.drawPath(rrect(*_P(c, hs, -14 + dx * 0.6, 48), 28 * hs, (cb[1] + 100 * bsc - c[1]) / hs * hs - 48 * hs,
                      12 * hs), fill(P["skin_sh"]))
    TORSO[who](cv, cb, bsc, P, dx, by, st)
    if not female:
        for sd in (-1, 1):
            if sd * turn < 0.35:
                cv.drawPath(ellipse(*_P(c, hs, sd * 53 + dx * 0.2, 6), 9 * hs, 16 * hs), fill(P["skin_sh"]))
    tilt = st.get("tilt", 0.0)
    pv = _P(c, hs, dx * 0.5, 60)
    with Xf(cv, *pv, rot=tilt):
        cv.translate(-pv[0], -pv[1])
        C.head(cv, c, hs, P, st, female=female)
        hf(cv, c, hs, P, st)
        if st.get("beanie"):
            beanie(cv, c, hs, *st["beanie"], turn=turn)
        if st.get("plaster"):           # a plaster on his cheek
            with Xf(cv, *_P(c, hs, 34 + turn * 13, 22), rot=-28):
                cv.drawPath(rrect(-15 * hs, -6 * hs, 30 * hs, 12 * hs, 5 * hs), fill("#f0c8a0"))
                cv.drawPath(rrect(-5 * hs, -5 * hs, 10 * hs, 10 * hs, 2 * hs), fill("#e0b088"))
        if st.get("tear", 0.0) > 0.4:
            K.D._tear_track(cv, c, hs, st)
        if st.get("drop") is not None:
            kk = clamp(st["drop"])
            x2, y2 = _P(c, hs, -26 + turn * 13, 14 + 46 * ease_io(kk))
            cv.drawPath(ellipse(x2, y2, 3.2 * hs, 4.4 * hs), fill("#e8f6ff", 0.85 * (1 - 0.6 * kk)))
    _arms(cv, cb, bsc, P, st, who, dx, by, out)
    out["head"] = c
    out["hs"] = hs
    return out


def _back(cv, c, cb, hs, bsc, P, st, who):
    """from behind: the body in its colours, the back of the head; Ivy's braid(s)"""
    t = st.get("t", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    bot = st.get("bot", 440)
    kid = st.get("age", 20) <= 11
    col = P["jacket"] if (P.get("jacket") and not (who == "ivy" and kid)) else P["top"]
    col_sh = P["jacket_sh"] if col == P.get("jacket") else P["top_sh"]
    sw = 0.96 if who == "ivy" else 1.04
    pts = [(-30, 86 + by), (-88 * sw, 104 + by), (-124 * sw, 160 + by), (-128 * sw, bot - 40), (-124 * sw, bot),
           (0, bot + 4), (124 * sw, bot), (128 * sw, bot - 40), (124 * sw, 160 + by), (88 * sw, 104 + by), (30, 86 + by)]
    body = spline([_P(cb, bsc, px, py) for px, py in pts], tension=0.4)
    cv.drawPath(body, fill(col, shader=lin(_P(cb, bsc, 0, 90), _P(cb, bsc, 0, bot), [col, col_sh])))
    if who == "theo" and not P.get("jacket"):
        _stripes(cv, cb, bsc, body, P, -160, 160, 130, bot + 10)
    if who == "ivy" and kid:
        for sd in (-1, 1):
            cv.drawLine(*_P(cb, bsc, sd * 40, 100), *_P(cb, bsc, sd * 20, 300), stroke(P["jacket"], 20 * bsc))
        cv.drawPath(rrect(*_P(cb, bsc, -70, 300), 140 * bsc, (bot - 296) * bsc, 6 * bsc), fill(P["jacket"]))
    for q in (-1, 1):
        a_ = skia.Path()
        a_.moveTo(*_P(cb, bsc, q * 100 * sw, 150 + by))
        a_.lineTo(*_P(cb, bsc, q * 140 * sw, 300))
        a_.lineTo(*_P(cb, bsc, q * 132, 430))
        cv.drawPath(a_, stroke(shade(col, 0.8), 52 * bsc))
        cv.drawPath(a_, stroke(col, 44 * bsc))
        cv.drawPath(ellipse(*_P(cb, bsc, q * 132, 452), 22 * bsc, 28 * bsc), fill(P["skin_sh"]))
    cv.drawPath(rrect(*_P(c, hs, -18, 30), 36 * hs, 60 * hs, 14 * hs), fill(P["skin_sh"]))
    peek = st.get("peek", 0.0)
    hx = peek * 8
    hp = fill(P["hair"], shader=lin(_P(c, hs, 0, -96), _P(c, hs, 0, 200), [P["hair_hi"], P["hair"], P["hair_sh"]],
                                    [0, 0.3, 1]))
    if who == "ivy" and not kid:
        bot_h = 150
    elif who == "ivy":
        bot_h = 40
    else:
        bot_h = 30
    hair = [(-66 + hx, -40), (-72 + hx, 20), (-70, max(30, bot_h * 0.6)), (-60, bot_h), (0, bot_h + 8), (60, bot_h),
            (70, max(30, bot_h * 0.6)), (72 + hx, 20), (66 + hx, -40), (54 + hx, -82), (26 + hx, -104),
            (hx, -108), (-26 + hx, -104), (-54 + hx, -82)]
    cv.drawPath(spline([_P(c, hs, px, py) for px, py in hair], tension=0.4), hp)
    for kx in range(10):
        xx = -56 + 12 * kx
        ln = skia.Path()
        ln.moveTo(*_P(c, hs, xx * 0.5 + hx, -90))
        ln.quadTo(*_P(c, hs, xx + hx, 0), *_P(c, hs, xx * 1.05, bot_h - 6))
        cv.drawPath(ln, stroke(P["hair_sh"], 1.3 * hs, a=0.4))
    if who == "ivy":
        sw2 = math.sin(t * 1.4) * 2 + st.get("wind", 0.0) * 6
        if kid:
            for sd in (-1, 1):
                _braid(cv, c, hs, P, [(sd * 40, 20), (sd * 58, 70), (sd * 62 + sw2, 120), (sd * 60 + sw2, 160)], 26, 18,
                       tie=P["bobble"])
        else:
            _braid(cv, c, hs, P, [(10, 40), (30 + sw2, 120), (40 + sw2, 220), (36 + sw2, 300)], 32, 22,
                   tie=P["scrunchie"])
    else:
        ck = skia.Path()
        ck.moveTo(*_P(c, hs, -10, -100))
        ck.cubicTo(*_P(c, hs, -6, -128), *_P(c, hs, 16, -132), *_P(c, hs, 22, -120))
        ck.cubicTo(*_P(c, hs, 12, -122), *_P(c, hs, 6, -116), *_P(c, hs, 2, -98))
        cv.drawPath(ck, hp)
    return {"head": c, "hs": hs}


def _legs_kneel(cv, c, s, P):
    """kneeling, seen from the front: the thighs down to the knees on the
    ground (body y 700), the soles of the shoes just showing behind"""
    leg_c, leg_sh = P["pants"], P["pants_sh"]
    for sd in (-1, 1):
        cv.drawPath(ellipse(*_P(c, s, sd * 92, 702), 34 * s, 16 * s), fill(P["shoes_sh"]))
        p = skia.Path()
        p.moveTo(*_P(c, s, sd * 44, 430))
        p.lineTo(*_P(c, s, sd * 60, 670))
        cv.drawPath(p, stroke(leg_sh, 92 * s, cap="round"))
        cv.drawPath(p, stroke(leg_c, 84 * s, cap="round"))
        cv.drawPath(ellipse(*_P(c, s, sd * 60, 690), 48 * s, 14 * s), fill("#000", 0.22, blur=6 * s))


def feet_to_face(fy, s, age, pose="stand"):
    """the face's y for someone whose feet (or knees) are on fy"""
    hs_, bs_ = AGE_SCALE[age]
    low = {"stand": 1030, "walk": 1030, "lean": 1030, "sit": 790, "kneel": 700}[pose]
    return fy - low * bs_ * s - 86 * hs_ * s + 86 * bs_ * s


def beanie(cv, c, s, col, col_sh, pom="#ffffff", turn=0.0):
    dx = turn * 12
    cap = spline([_P(c, s, x + dx, y) for x, y in ((-70, -30), (-64, -84), (-30, -116), (0, -122), (30, -116),
                                                    (64, -84), (70, -30))], closed=False)
    cap.close()
    cv.drawPath(cap, fill(col, shader=lin(_P(c, s, 0, -120), _P(c, s, 0, -30), [shade(col, 1.12), col])))
    for k in range(7):
        xx = -54 + 18 * k
        cv.drawLine(*_P(c, s, xx * 0.7 + dx, -108), *_P(c, s, xx + dx, -50), stroke(col_sh, 2.2 * s, a=0.5))
    cv.drawPath(rrect(*_P(c, s, -74 + dx, -58), 148 * s, 30 * s, 12 * s), fill(col_sh))
    cv.drawCircle(*_P(c, s, dx, -128), 20 * s, fill(pom))


# ================================================================= the tin
def tin(cv, x, y, s, rot=0.0, view="top", lid=0.0, dirt=0.0, label="old", a=1.0, contents=None, t=0.0):
    """the red biscuit tin with white stars.  view 'top' (from above: the lid
    and its masking-tape label; lid 0..1 lifts it off to the upper right and
    shows what is inside: contents, a function(cv) drawn in tin units) or
    'side' (held, three-quarter view); label 'old' (the one from 2016) or
    'new' (OPEN AT 30)"""
    TW, TH = 420.0, 300.0
    with Xf(cv, x, y, rot=rot, s=s):
        if view == "side":
            body = rrect(-TW / 2, -60, TW, 170, 20)
            cv.drawPath(rrect(-TW / 2 + 10, -50, TW, 170, 20), fill("#000", 0.25 * a, blur=10))
            cv.drawPath(body, fill(TIN, a, shader=lin((-TW / 2, 0), (TW / 2, 0), [TIN_SH, TIN, TIN_HI, TIN, TIN_SH],
                                                      [0, 0.2, 0.45, 0.75, 1])))
            for i in range(9):
                _star(cv, -TW / 2 + 30 + 46 * i, 30 + 26 * (i % 2), 9 + 3 * (i % 3), "#ffffff", 0.9 * a)
            cv.drawPath(rrect(-TW / 2 - 8, -96, TW + 16, 52, 18), fill(TIN_SH, a))
            cv.drawPath(rrect(-TW / 2 - 8, -100, TW + 16, 44, 18), fill(TIN, a, shader=lin(
                (-TW / 2, 0), (TW / 2, 0), [TIN_SH, TIN_HI, TIN, TIN_SH])))
            cv.drawPath(rrect(-130, -110, 260, 28, 4), fill(TAPE, 0.95 * a))
            R.text(cv, "OPEN AT 30" if label == "new" else "TIME CAPSULE", 0, -88, KID_THEO, 24, "#2a52a8",
                   a=a, align="center")
            if dirt > 0:
                for i in range(14):
                    cv.drawPath(ellipse(-TW / 2 + TW * hash01(i, 7), 60 + 50 * hash01(i, 8), 30, 12),
                                fill("#4a3424", 0.6 * dirt * a))
            return
        cv.drawPath(rrect(-TW / 2 + 12, -TH / 2 + 16, TW, TH, 30), fill("#000", 0.35 * a, blur=14))
        # the inside (a darker rim, then whatever is in it)
        cv.drawPath(rrect(-TW / 2, -TH / 2, TW, TH, 30), fill(TIN_SH, a))
        cv.drawPath(rrect(-TW / 2 + 12, -TH / 2 + 12, TW - 24, TH - 24, 22), fill("#d8d4cc", a, shader=lin(
            (0, -TH / 2), (0, TH / 2), ["#bdb8ae", "#e4e0d8"])))
        if contents and lid > 0.05:
            cv.save()
            cv.clipPath(rrect(-TW / 2 + 12, -TH / 2 + 12, TW - 24, TH - 24, 22), doAntiAlias=True)
            contents(cv)
            cv.restore()
        u = ease_io(clamp(lid))
        if u < 0.999:
            lx_, ly_ = lerp(0, 330, u), lerp(0, -250, u)
            with Xf(cv, lx_, ly_, rot=lerp(0, 24, u)):
                if u > 0:
                    cv.drawPath(rrect(-TW / 2 + 20 * u, -TH / 2 + 30 * u, TW + 8, TH + 8, 32), fill("#000", 0.3 * a,
                                                                                                     blur=18))
                _lid(cv, TW, TH, label, a, dirt)
        if dirt > 0 and u < 0.2:
            for i in range(24):
                cv.drawPath(ellipse(-TW / 2 + TW * hash01(i, 3), -TH / 2 + TH * hash01(i, 4), 18 + 20 * hash01(i, 5),
                                    10 + 8 * hash01(i, 6)), fill(("#5a3e28", "#4a3220", "#6a4a30")[i % 3],
                                                                 0.75 * dirt * a))


def _star(cv, x, y, r, col, a=1.0):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        an = -math.pi / 2 + i * math.pi / 5
        pts.append((x + rr * math.cos(an), y + rr * math.sin(an)))
    cv.drawPath(poly(pts), fill(col, a))


def _lid(cv, TW, TH, label, a, dirt):
    cv.drawPath(rrect(-TW / 2 - 6, -TH / 2 - 6, TW + 12, TH + 12, 34), fill(TIN_SH, a))
    cv.drawPath(rrect(-TW / 2, -TH / 2, TW, TH, 30), fill(TIN, a, shader=rad(
        (-TW * 0.2, -TH * 0.25), TW * 0.75, [TIN_HI, TIN, TIN_SH], [0, 0.55, 1])))
    cv.drawPath(rrect(-TW / 2 + 18, -TH / 2 + 18, TW - 36, TH - 36, 22), stroke(TIN_SH, 3, a=0.6 * a))
    for i in range(16):
        sx_, sy_ = -TW / 2 + 30 + (TW - 60) * hash01(i, 21), -TH / 2 + 30 + (TH - 60) * hash01(i, 22)
        if abs(sy_) < 70 and abs(sx_) < 170:
            continue
        _star(cv, sx_, sy_, 8 + 8 * hash01(i, 23), "#ffffff", 0.85 * a)
    # rust spots (eleven years in the ground) and scratches
    if label == "old":
        for i in range(9):
            cv.drawPath(ellipse(-TW / 2 + TW * hash01(i, 31), -TH / 2 + TH * hash01(i, 32), 8 + 14 * hash01(i, 33),
                                5 + 8 * hash01(i, 34)), fill("#7a4a26", 0.5 * a, blur=2))
    # the masking tape
    with Xf(cv, 0, 0, rot=-3):
        cv.drawPath(rrect(-190, -64, 380, 128, 3), fill(TAPE, 0.96 * a))
        for k in range(6):
            cv.drawLine(-190, -60 + 24 * k, 190, -62 + 24 * k, stroke(TAPE_SH, 1.0, a=0.35 * a))
        if label == "new":
            R.text(cv, "OPEN AT 30", 0, -4, KID_IVY, 46, "#c8382e", a=a, align="center")
            R.text(cv, "TOGETHER!  I + T", 0, 44, KID_THEO, 34, "#2a52a8", a=a, align="center")
        else:
            R.text(cv, "TIME CAPSULE", 0, -20, KID_THEO, 44, "#2a52a8", a=a, align="center")
            R.text(cv, "DO NOT OPEN TILL WE'RE 20!!", 0, 18, KID_IVY, 22, "#c8382e", a=a, align="center")
            R.text(cv, "IVY + THEO", 0, 52, KID_THEO, 28, "#2a52a8", a=a, align="center")
    cv.drawPath(ellipse(-TW * 0.22, -TH * 0.3, TW * 0.22, TH * 0.06), fill("#ffffff", 0.22 * a, blur=4))


def zip_bag(cv, x, y, s, rot=0.0, age=11, a=1.0, label=True):
    """one of his notes, folded small in a zip bag, the age on a tag"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-86, -60, 180, 130, 8), fill("#000", 0.22 * a, blur=6))
        cv.drawPath(rrect(-80, -50, 160, 110, 6), fill(("#f8f4e8", "#fff8c8", "#e8f4ff", "#fbe8ee")[age % 4], a))
        for k in range(3):
            cv.drawLine(-62, -20 + 22 * k, 62, -20 + 22 * k, stroke("#9bb7dd", 1.4, a=0.5 * a))
        cv.drawPath(rrect(-96, -68, 192, 146, 10), fill("#eaf4ff", 0.22 * a))
        cv.drawPath(rrect(-96, -68, 192, 146, 10), stroke("#ffffff", 2.4, a=0.55 * a))
        cv.drawRect(skia.Rect.MakeLTRB(-96, -68, 96, -54), fill("#9ec8f0", 0.65 * a))
        cv.drawLine(-70, -40, -20, 60, stroke("#ffffff", 8, a=0.25 * a))
        if label:
            cv.drawPath(rrect(18, 24, 70, 40, 6), fill("#ffffff", 0.95 * a))
            R.text(cv, str(age), 53, 56, HAND_OF.get(age, ADULT), 32, INK_OF.get(age, "#22242e"), a=a, align="center")


def polaroid(cv, x, y, s, rot=0.0, a=1.0, t=0.0):
    """the photo from 2016: the two of them at ten under the oak"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-112, -122, 236, 280, 4), fill("#000", 0.3 * a, blur=8))
        cv.drawRect(skia.Rect.MakeLTRB(-118, -130, 118, 150), fill("#f6f2ea", a))
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(-100, -112, 100, 88))
        cv.drawRect(skia.Rect.MakeLTRB(-100, -112, 100, 88), fill("#000", a, shader=lin(
            (0, -112), (0, 88), ["#f2c890", "#e8b070", "#8aa050"], [0, 0.6, 1])))
        for i in range(6):
            cv.drawCircle(-90 + 40 * i, -100 + 20 * hash01(i, 3), 40, fill(("#d88a3a", "#c86a2a", "#e0a848")[i % 3],
                                                                         0.9 * a))
        cv.drawRect(skia.Rect.MakeLTRB(-100, 40, 100, 88), fill("#7a9048", a))
        cv.drawRect(skia.Rect.MakeLTRB(-94, -80, -70, 60), fill("#5a4030", a))
        for who, px, P_ in (("ivy", -26, IVY10), ("theo", 34, THEO10)):
            st = dict(who=who, age=10, t=t, arms="side", smile=1.0, mouth=0.5, bot=440, turn=0.2 if px < 0 else -0.2)
            if who == "theo":
                st.update(plaster=True)
            person(cv, px, -18, 0.17, st)
        cv.restore()
        cv.drawRect(skia.Rect.MakeLTRB(-100, -112, 100, 88), fill("#fff3d8", 0.14 * a))
        R.text(cv, "us! age 10", 0, 128, KID_IVY, 24, "#2a52a8", a=a, align="center")


def dino(cv, x, y, s, rot=0.0, a=1.0):
    """a small green plastic dinosaur"""
    with Xf(cv, x, y, rot=rot, s=s):
        body = spline([(-70, 10), (-40, -30), (10, -34), (40, -20), (60, -60), (84, -70), (96, -56), (80, -40),
                       (66, -8), (60, 24), (20, 30), (-30, 26), (-100, 30)], tension=0.45)
        cv.drawPath(body, fill("#4aa84a", a, shader=lin((0, -60), (0, 30), ["#7ad06a", "#3a8a3a"])))
        for lx_ in (-30, -6, 26, 46):
            cv.drawPath(rrect(lx_, 16, 14, 30, 5), fill("#3a8a3a", a))
        for k in range(5):
            cv.drawPath(poly([(-40 + 16 * k, -28 - 4 * (k % 2)), (-32 + 16 * k, -44), (-24 + 16 * k, -30)]),
                        fill("#e8c040", a))
        cv.drawCircle(84, -60, 3.5, fill("#1a1a1a", a))


def envelope(cv, x, y, s, rot=0.0, a=1.0, open_k=0.0):
    """his envelope: FOR IVY / NO PEEKING!! in marker"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-176, -100, 360, 220, 4), fill("#000", 0.25 * a, blur=8))
        cv.drawRect(skia.Rect.MakeLTRB(-180, -110, 180, 110), fill("#f2ead6", a))
        u = clamp(open_k)
        flap = poly([(-180, -110), (180, -110), (0, -110 + lerp(110, -120, u))])
        cv.drawPath(flap, fill("#e4dac0" if u < 0.5 else "#d8ccb0", a))
        cv.drawPath(flap, stroke("#cfc2a2", 2, a=a))
        if u < 0.5:
            R.text(cv, "FOR IVY", 0, 34, KID_THEO, 60, "#1e6a3a", a=a, align="center")
            R.text(cv, "NO PEEKING!!", 0, 84, KID_THEO, 30, "#c8382e", a=a, align="center")


def pink_letter(cv, x, y, s, rot=0.0, a=1.0):
    """her letter: folded pink paper, a heart sticker"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-146, -96, 300, 200, 4), fill("#000", 0.2 * a, blur=8))
        cv.drawRect(skia.Rect.MakeLTRB(-150, -100, 150, 100), fill("#f6c4d4", a))
        cv.drawLine(-150, 0, 150, 0, stroke("#e0a4b8", 2, a=a))
        R.text(cv, "to THEO", -10, -30, KID_IVY, 38, "#7a2a8a", a=a, align="center")
        with Xf(cv, 90, 50, s=1.4):
            hp = skia.Path()
            hp.moveTo(0, 12)
            hp.cubicTo(-22, -4, -12, -22, 0, -10)
            hp.cubicTo(12, -22, 22, -4, 0, 12)
            cv.drawPath(hp, fill("#e04a6a", a))


def theo_letter(cv, x, y, s, rot=0.0, a=1.0, progress=1e9, glow=0.0):
    """his letter at ten, felt-tip on lined paper, with a drawing of the two
    of them under the tree, little fingers linked"""
    lines = ["Dear Ivy,", "If you're reading this", "I'm right behind you.", "", "  - Theo (age 10)"]
    with Xf(cv, x, y, rot=rot, s=s):
        w, h = 760, 1000
        cv.drawPath(rrect(-w / 2 + 14, -h / 2 + 18, w, h, 6), fill("#000", 0.3 * a, blur=16))
        cv.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), fill("#fbf8ee", a))
        for k in range(22):
            yy = -h / 2 + 90 + 42 * k
            cv.drawLine(-w / 2, yy, w / 2, yy, stroke("#9bb7dd", 1.6, a=0.55 * a))
        cv.drawLine(-w / 2 + 80, -h / 2, -w / 2 + 80, h / 2, stroke("#e29a9a", 2, a=0.6 * a))
        for k in range(3):
            cv.drawCircle(-w / 2 + 36, -h / 2 + 160 + 340 * k, 14, fill("#e8e2d0", a))
        cv.drawLine(-w / 2, -60, w / 2, -60, stroke("#e4dcc6", 3, a=0.8 * a))      # fold lines
        cv.drawLine(-w / 2, 240, w / 2, 240, stroke("#e4dcc6", 3, a=0.8 * a))
        CF.handwriting(cv, lines, -w / 2 + 110, -h / 2 + 168, KID_THEO, 66, "#1e6a3a", progress=progress,
                       line_h=84, alpha=0.95 * a, seed=4)
        # the drawing: the oak, two stick kids, little fingers linked
        dy = 220
        g = stroke("#1e6a3a", 6, a=a)
        cv.drawLine(-80, dy + 140, -80, dy - 40, stroke("#8a5a2a", 16, a=a))
        crown = [(-80 + 90 * math.cos(i * 2 * math.pi / 9), dy - 90 + 60 * math.sin(i * 2 * math.pi / 9)) for i in range(9)]
        for i, (cx_, cy_) in enumerate(crown):
            cv.drawCircle(cx_, cy_, 44, fill("#6ac06a", 0.85 * a))
        cv.drawCircle(-80, dy - 90, 70, fill("#6ac06a", 0.85 * a))
        for i, (cx_, cy_) in enumerate(crown):
            cv.drawCircle(cx_, cy_, 44, stroke("#2a7a3a", 5, a=0.8 * a))
        cv.drawCircle(-80, dy - 90, 64, fill("#6ac06a", a))
        cv.drawLine(-30, dy + 4, 20, dy + 40, stroke("#8a5a2a", 3, a=a))       # the swing
        cv.drawLine(30, dy + 4, 30, dy + 40, stroke("#8a5a2a", 3, a=a))
        for px, col in ((40, "#c8382e"), (140, "#2a52a8")):
            cv.drawCircle(px, dy + 10, 24, stroke(col, 6, a=a))
            cv.drawLine(px, dy + 34, px, dy + 100, stroke(col, 6, a=a))
            cv.drawLine(px, dy + 100, px - 20, dy + 140, stroke(col, 6, a=a))
            cv.drawLine(px, dy + 100, px + 20, dy + 140, stroke(col, 6, a=a))
        cv.drawLine(40, dy + 54, 90, dy + 44, g)
        cv.drawLine(140, dy + 54, 90, dy + 44, g)
        cv.drawLine(40, dy + 54, 10, dy + 80, g)
        cv.drawLine(140, dy + 54, 170, dy + 80, g)
        hp = skia.Path()
        hp.moveTo(90, dy + 24)
        hp.cubicTo(76, dy + 10, 82, dy - 4, 90, dy + 6)
        hp.cubicTo(98, dy - 4, 104, dy + 10, 90, dy + 24)
        cv.drawPath(hp, fill("#e04a6a", a))
        R.text(cv, "PINKY PROMISE!", 40, dy + 206, KID_THEO, 46, "#c8382e", a=a, align="center")
        if glow > 0:
            cv.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), fill("#fff6d0", 0.15 * glow))


# ================================================================= the hill
OAK_X = 210.0
SWING_X = 770.0            # the middle of the swing's seat
BRANCH_Y = 600.0           # where the ropes hang from
SEAT_Y = 1262.0
SPOT_X = 492.0             # three steps from the oak, toward the swing


def ground_y(x):
    return 1420.0 + 0.00006 * (x - 480.0) ** 2


SKIES = {
    "gold": dict(sky=["#8fb6dc", "#f3d6b0", "#ffcf96"], sun=(940, 1020), haze="#ffd8a0", sun_a=0.9,
                 far="#b9a88e", far2="#cdb497", grass=["#b4b060", "#8e9446", "#6e7a38"], amb=(1.0, 0.95, 0.86),
                 key="#ffe2b0", key_k=0.35, leaves=("#e0862e", "#f0b23a", "#c8502a", "#e8a040", "#b8402a")),
    "grey": dict(sky=["#7a8696", "#a6aeb8", "#c4c6c6"], sun=None, haze="#d6d8d8", sun_a=0.0,
                 far="#8e9498", far2="#a4a8a6", grass=["#8e9668", "#727c4e", "#5a6440"], amb=(0.82, 0.86, 0.9),
                 key="#e8eef8", key_k=0.0, leaves=("#b86a2e", "#c89a3a", "#9a4a2a", "#b88a40", "#8a3a2a"), rain=0.6),
    "bright": dict(sky=["#6aa8e0", "#b8daf2", "#f2e6c8"], sun=(900, 560), haze="#fff2d0", sun_a=0.8,
                   far="#9ab0a8", far2="#b4c0aa", grass=["#a8b85e", "#86984a", "#687a3a"], amb=(1.02, 1.0, 0.95),
                   key="#fff6e0", key_k=0.3, leaves=("#e8962e", "#f6c23a", "#d0602a", "#f0b040", "#c04a2a")),
    "dusk": dict(sky=["#33386e", "#b8688a", "#ffa86a"], sun=(980, 1180), haze="#ff9a6a", sun_a=1.0,
                 far="#5a4a6a", far2="#7a5a6e", grass=["#8a7a58", "#6a6044", "#4e4836"], amb=(0.95, 0.78, 0.74),
                 key="#ffa060", key_k=0.45, leaves=("#c8622a", "#d8902e", "#a83a2a", "#d07a36", "#902a22"),
                 lights=1.0),
}


def _leaf(cv, x, y, s, rot, col, a=1.0):
    with Xf(cv, x, y, rot=rot, s=s):
        lp = skia.Path()
        lp.moveTo(0, -16)
        lp.cubicTo(12, -10, 12, 8, 0, 16)
        lp.cubicTo(-12, 8, -12, -10, 0, -16)
        cv.drawPath(lp, fill(col, a))
        cv.drawLine(0, -14, 0, 18, stroke(shade(col, 0.7), 1.4, a=0.6 * a))


def falling_leaves(cv, t, n, cols, seed=0, area=(-200, -400, 1300, 2100), size=1.0, a=1.0):
    x0, y0, x1, y1 = area
    for i in range(n):
        sp = 70 + 60 * hash01(seed, i, 1)
        y = y0 + ((y1 - y0) * hash01(seed, i, 2) + t * sp) % (y1 - y0)
        x = x0 + (x1 - x0) * hash01(seed, i, 3) + 60 * math.sin(t * (0.8 + hash01(seed, i, 4)) + i) + t * 18
        rot = t * (60 + 120 * hash01(seed, i, 5)) * (1 if i % 2 else -1) + 360 * hash01(seed, i, 6)
        _leaf(cv, x, y, size * (1.1 + 0.9 * hash01(seed, i, 7)), rot, cols[i % len(cols)], a)


def town(cv, S, t, horizon):
    """the town in the valley below: rooftops, a church spire, a water tower"""
    for i in range(7):        # the far hills
        cv.drawCircle(-600 + 420 * i, horizon + 120, 360 + 80 * hash01(i, 41), fill(S["far2"], 0.9))
    x = -800
    i = 0
    while x < 2200:
        w = 60 + 70 * hash01(i, 51)
        h = 50 + 60 * hash01(i, 52)
        base = horizon + 70 + 30 * hash01(i, 55)
        cv.drawRect(skia.Rect.MakeLTRB(x, base - h, x + w, base + 200), fill(S["far"]))
        cv.drawPath(poly([(x - 6, base - h), (x + w / 2, base - h - 34 - 20 * hash01(i, 53)), (x + w + 6, base - h)]),
                    fill(shade(S["far"], 0.86)))
        if S.get("lights") and hash01(i, 54) > 0.4:
            cv.drawRect(skia.Rect.MakeLTRB(x + w * 0.3, base - h * 0.6, x + w * 0.5, base - h * 0.4),
                        fill("#ffd890", 0.9 * S["lights"]))
        x += w + 14
        i += 1
    cv.drawRect(skia.Rect.MakeLTRB(660, horizon - 140, 690, horizon + 60), fill(shade(S["far"], 0.92)))     # spire
    cv.drawPath(poly([(650, horizon - 140), (675, horizon - 230), (700, horizon - 140)]), fill(shade(S["far"], 0.88)))
    cv.drawRect(skia.Rect.MakeLTRB(-160, horizon - 60, -150, horizon + 60), fill(shade(S["far"], 0.9)))   # water tower
    cv.drawRect(skia.Rect.MakeLTRB(-120, horizon - 60, -110, horizon + 60), fill(shade(S["far"], 0.9)))
    cv.drawPath(rrect(-180, -110 + horizon, 90, 60, 20), fill(shade(S["far"], 0.9)))
    for i in range(30):       # trees in the town
        cv.drawCircle(-700 + 2800 * hash01(i, 61), horizon + 80 + 60 * hash01(i, 62), 26 + 20 * hash01(i, 63),
                      fill(mix(S["leaves"][i % 3], S["far"], 0.55)))


def car(cv, x, y, s, col="#c8402e", kind="minivan", t=0.0, wheel=0.0, a=1.0, lights=0.0, window=None, flip=False):
    """a car side-on, (x, y) the middle of its bottom; window(cv, rect) draws
    whoever is at the rear side window"""
    sx = -1 if flip else 1
    with Xf(cv, x, y, sx=sx * s, sy=s):
        L = 560 if kind == "minivan" else 470
        cv.drawPath(ellipse(0, 4, L * 0.55, 18), fill("#000", 0.3 * a, blur=10))
        if kind == "minivan":
            body = spline([(-280, -40), (-284, -130), (-240, -150), (-160, -250), (180, -258), (250, -240),
                           (282, -160), (284, -40)], tension=0.25)
        else:
            body = spline([(-236, -40), (-240, -120), (-170, -140), (-110, -220), (110, -224), (190, -150),
                           (238, -126), (240, -40)], tension=0.25)
        cv.drawPath(body, fill(col, a, shader=lin((0, -250), (0, -30), [shade(col, 1.18), col, shade(col, 0.75)])))
        cv.drawRect(skia.Rect.MakeLTRB(-L / 2 - 6, -66, L / 2 + 6, -40), fill(shade(col, 0.6), a))
        # windows
        if kind == "minivan":
            wins = [(-232, -228, -150, -146), (-140, -238, 20, -146), (30, -240, 168, -146), (178, -236, 240, -160)]
        else:
            wins = [(-168, -132, -104, -206), (-96, -210, 20, -138), (28, -212, 120, -138), (128, -206, 180, -144)]
            wins = [(min(a_, c_), min(b_, d_), max(a_, c_), max(b_, d_)) for a_, b_, c_, d_ in wins]
        for i, (l, tp, r, b) in enumerate(wins):
            rr = rrect(l, tp, r - l, b - tp, 14)
            cv.drawPath(rr, fill("#3a4a5e", a, shader=lin((l, tp), (r, b), ["#9ab8d4", "#4a5e74"])))
            if window and i == 1:
                cv.save()
                cv.clipPath(rr, doAntiAlias=True)
                window(cv, (l, tp, r, b))
                cv.restore()
            cv.drawLine(l + 14, tp + 10, l + 40, b - 10, stroke("#ffffff", 5, a=0.3 * a))
        cv.drawLine(-L / 2 + 40, -110, L / 2 - 40, -110, stroke(shade(col, 0.82), 2.5, a=a))
        for wx in (-L / 2 + 100, L / 2 - 100):
            cv.drawCircle(wx, -20, 52, fill("#1e1e22", a))
            cv.drawCircle(wx, -20, 26, fill("#a8acb4", a))
            with Xf(cv, wx, -20, rot=wheel):
                for k in range(5):
                    an = k * 2 * math.pi / 5
                    cv.drawLine(0, 0, 22 * math.cos(an), 22 * math.sin(an), stroke("#7a7e86", 4, a=a))
        cv.drawPath(rrect(L / 2 - 14, -110, 20, 26, 6), fill("#fff4c8" if lights else "#f0e0b0", a))
        cv.drawPath(rrect(-L / 2 - 6, -112, 18, 30, 6), fill("#e0302a", a))
        if lights:
            cv.drawCircle(L / 2 + 10, -98, 70, fill("#fff2c0", 0.35 * lights * a, blur=30))
            cv.drawCircle(-L / 2, -98, 40, fill("#ff4030", 0.3 * lights * a, blur=20))


def oak(cv, t, S, notches=0, carve=True, height_mark=False, sway=1.0):
    """the old oak: trunk, roots, the long swing branch, the autumn crown"""
    base = ground_y(OAK_X)
    bark, bark_sh, bark_hi = "#6a4a32", "#4a3222", "#8a6a4a"
    for sd in (-1, 1):          # roots
        rp = poly([(OAK_X + sd * 60, base - 140), (OAK_X + sd * 170, base + 10), (OAK_X + sd * 40, base + 10)])
        cv.drawPath(rp, fill(bark_sh))
    tr = spline([(OAK_X - 92, base + 6), (OAK_X - 70, base - 300), (OAK_X - 64, 720), (OAK_X - 120, 520),
                 (OAK_X - 40, 560), (OAK_X + 10, 470), (OAK_X + 60, 560), (OAK_X + 160, 540),
                 (OAK_X + 70, 720), (OAK_X + 74, base - 300), (OAK_X + 100, base + 6)], tension=0.3)
    cv.drawPath(tr, fill(bark, shader=lin((OAK_X - 90, 0), (OAK_X + 100, 0), [bark_sh, bark_hi, bark, bark_sh],
                                          [0, 0.35, 0.6, 1])))
    for k in range(14):           # bark grooves
        bx = OAK_X - 70 + 140 * hash01(k, 71)
        p = skia.Path()
        p.moveTo(bx, base - 20 - 300 * hash01(k, 72))
        p.cubicTo(bx + 8, base - 200 - 300 * hash01(k, 73), bx - 8, 800, bx + 4 * math.sin(k), 700 + 60 * hash01(k, 74))
        cv.drawPath(p, stroke(bark_sh, 3 + 3 * hash01(k, 75), a=0.55))
    # the swing branch (out to the right)
    br = skia.Path()
    br.moveTo(OAK_X + 40, 640)
    br.cubicTo(OAK_X + 260, 560, 620, 560, 1000, BRANCH_Y - 40)
    cv.drawPath(br, stroke(bark_sh, 66))
    cv.drawPath(br, stroke(bark, 56))
    br2 = skia.Path()
    br2.moveTo(OAK_X - 20, 620)
    br2.cubicTo(OAK_X - 160, 500, -200, 460, -380, 420)
    cv.drawPath(br2, stroke(bark_sh, 54))
    cv.drawPath(br2, stroke(bark, 44))
    for bx, by_, ex, ey in ((OAK_X, 520, OAK_X - 40, 200), (OAK_X + 40, 520, 380, 220), (OAK_X - 30, 540, -120, 250),
                             (600, 575, 760, 380)):
        b3 = skia.Path()
        b3.moveTo(bx, by_)
        b3.quadTo((bx + ex) / 2 + 30, (by_ + ey) / 2, ex, ey)
        cv.drawPath(b3, stroke(bark, 30))
    if carve:        # I + T in a heart, cut deep, the edges paler
        hx, hy = OAK_X + 4, 1010
        hp = skia.Path()
        hp.moveTo(hx, hy + 64)
        hp.cubicTo(hx - 80, hy + 10, hx - 50, hy - 50, hx, hy - 18)
        hp.cubicTo(hx + 50, hy - 50, hx + 80, hy + 10, hx, hy + 64)
        cv.drawPath(hp, stroke("#c8a47a", 9))
        cv.drawPath(hp, stroke("#3a2618", 4))
        R.text(cv, "I+T", hx, hy + 26, F_XBOLD, 38, "#3a2618", align="center")
        R.text(cv, "I+T", hx - 1, hy + 24, F_XBOLD, 38, "#c8a47a", a=0.55, align="center")
    for k in range(notches):          # a notch for every year he came back
        nx = OAK_X - 52 + 13 * k
        cv.drawLine(nx, 1140, nx + 1, 1180, stroke("#c8a47a", 6))
        cv.drawLine(nx, 1141, nx + 1, 1179, stroke("#3a2618", 2.6))
    if height_mark:         # where his head came up to at eleven
        cv.drawLine(OAK_X + 22, 1086, OAK_X + 74, 1084, stroke("#c8a47a", 6))
        cv.drawLine(OAK_X + 22, 1087, OAK_X + 74, 1085, stroke("#3a2618", 2.4))
        R.text(cv, "T 11", OAK_X + 48, 1076, F_XBOLD, 18, "#e8c89a", align="center")
    # the crown: overlapping clumps, three tones, light from the right
    L_ = S["leaves"]
    for i in range(46):
        a0 = hash01(i, 81)
        cx = -420 + 1400 * a0
        cy = 120 + 420 * hash01(i, 82) - 140 * math.sin(a0 * math.pi)
        r = 120 + 90 * hash01(i, 83)
        sw = wobble(t, 0.25, i, 6 * sway)
        col = L_[i % 4]
        cv.drawCircle(cx + sw, cy + 10, r, fill(shade(col, 0.72)))
        cv.drawCircle(cx + sw - 10, cy - 6, r * 0.9, fill(col))
        cv.drawCircle(cx + sw + r * 0.25, cy - r * 0.3, r * 0.45, fill(shade(col, 1.15), 0.7))
    for i in range(80):            # single leaves at the edge
        cx = -440 + 1460 * hash01(i, 91)
        cy = 60 + 640 * hash01(i, 92)
        _leaf(cv, cx + wobble(t, 0.4, i, 4 * sway), cy, 1.6, 360 * hash01(i, 93), L_[i % 5])


def swing(cv, t, angle=0.0, s=1.0):
    """the rope swing hanging from the branch; angle (deg) swings it"""
    px, py = SWING_X, BRANCH_Y - 4
    with Xf(cv, px, py, rot=angle):
        for sd in (-1, 1):
            rp = skia.Path()
            rp.moveTo(sd * 66, 0)
            rp.lineTo(sd * 70, SEAT_Y - py - 10)
            cv.drawPath(rp, stroke("#8a7656", 9))
            cv.drawPath(rp, stroke("#c8b48a", 5))
            for k in range(20):
                yy = 20 + (SEAT_Y - py - 40) * k / 20
                cv.drawLine(sd * 66 - 4, yy, sd * 66 + 4, yy + 8, stroke("#8a7656", 1.6, a=0.6))
            cv.drawPath(ellipse(sd * 66, 2, 16, 10), fill("#8a7656"))
        y0 = SEAT_Y - py
        cv.drawPath(rrect(-104, y0 - 10, 208, 30, 6), fill("#5a3a22"))
        cv.drawPath(rrect(-104, y0 - 14, 208, 24, 6), fill("#9a6a3e", shader=lin((0, y0 - 14), (0, y0 + 10),
                                                                                   ["#b8844e", "#8a5a32"])))
    return (px + math.sin(math.radians(-angle)) * (SEAT_Y - py), SEAT_Y)


def dig_spot(cv, state, t=0.0):
    """the spot three steps from the oak: 'mound' (just buried, 2016),
    'grass' (grown over), 'soft' (loose, freshly turned), 'hole' (dug up),
    'new' (the new one buried)"""
    if not state:
        return
    x, y = SPOT_X, ground_y(SPOT_X) + 30
    if state == "grass":
        cv.drawPath(ellipse(x, y, 90, 22), fill("#7a6a3a", 0.25))
        return
    dark = "#4a3220"
    cv.drawPath(ellipse(x, y + 4, 120, 30), fill(dark, 0.6, blur=4))
    if state == "hole":
        cv.drawPath(ellipse(x, y, 104, 26), fill("#2a1a10"))
        cv.drawPath(ellipse(x - 150, y + 6, 60, 22), fill("#5a3e28"))       # the pile of dirt beside it
        cv.drawPath(ellipse(x - 150, y - 2, 44, 16), fill("#6a4a30"))
        return
    cv.drawPath(ellipse(x, y - (8 if state in ("mound", "new") else 2), 100, 24 if state != "soft" else 20),
                fill("#5a3e28", shader=lin((0, y - 24), (0, y + 20), ["#7a5636", "#4a3220"])))
    for i in range(16):
        cv.drawPath(ellipse(x - 90 + 180 * hash01(i, 5), y - 12 + 22 * hash01(i, 6), 8, 4), fill("#3a2616", 0.7))
    if state == "soft":            # a footprint
        cv.drawPath(ellipse(x + 40, y + 2, 14, 7), fill("#2a1a10", 0.5))


def render_hill(Rr, st, t):
    """the hill above the town with the oak and the swing.  st: sky ('gold' |
    'grey' | 'bright' | 'dusk'), cam, people [dict: x, fy (feet), s, who,
    age, pose, view, + person keys], notches, height_mark, swing (deg or a
    function of t), spot ('mound' | 'grass' | 'soft' | 'hole' | 'new'),
    cars [dict: x, y, s, col, kind, lights], leaves (n falling), past
    (the 2016 memory), snow"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    S = SKIES[st.get("sky", "gold")]
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    horizon = 1240.0
    with cam.layer(cv, 0.2):
        cv.drawRect(skia.Rect.MakeLTRB(-2000, -2400, 3200, horizon + 400), fill("#000", shader=lin(
            (0, -600), (0, horizon), S["sky"])))
        if S["sun"]:
            cv.drawCircle(*S["sun"], 520, fill(S["haze"], 0.5 * S["sun_a"], blur=160))
            cv.drawCircle(*S["sun"], 90, fill("#fff6e0", 0.95 * S["sun_a"], blur=6))
        for i in range(5):
            cx = (100 + 340 * i + t * 6) % 1800 - 400
            cy = 200 + 320 * hash01(i, 4)
            for j in range(4):
                cv.drawCircle(cx + j * 70 - 100, cy - 30 * math.sin(j * 1.4), 70 + 20 * hash01(i, j),
                              fill("#ffffff", 0.3 if not S.get("rain") else 0.18, blur=8))
    with cam.layer(cv, 0.45):
        town(cv, S, t, horizon)
    with cam.layer(cv, 1.0):
        gp = skia.Path()
        gp.moveTo(-1400, 3200)
        for k in range(0, 41):
            xx = -1400 + 3800 * k / 40
            gp.lineTo(xx, ground_y(xx) - 0)
        gp.lineTo(2400, 3200)
        gp.close()
        cv.drawPath(gp, fill("#000", shader=lin((0, 1380), (0, 2200), S["grass"])))
        for i in range(70):          # tufts and fallen leaves
            gx = -500 + 2100 * hash01(i, 101)
            gy = ground_y(gx) + 20 + 700 * hash01(i, 102) ** 1.4
            cv.drawLine(gx, gy, gx - 6, gy - 18, stroke(shade(S["grass"][1], 0.85), 3))
            cv.drawLine(gx + 6, gy, gx + 10, gy - 16, stroke(shade(S["grass"][1], 0.85), 3))
            _leaf(cv, gx + 30, gy + 10, 1.2, 360 * hash01(i, 103), S["leaves"][i % 5], 0.9)
        for c_ in st.get("cars", ()):
            car(cv, c_.get("x", 980), c_.get("y", ground_y(980)), c_.get("s", 0.5), c_.get("col", "#c8402e"),
                c_.get("kind", "minivan"), t, lights=c_.get("lights", 0.0), flip=c_.get("flip", False))
        cv.drawPath(ellipse(OAK_X + 40, ground_y(OAK_X) + 20, 320, 46), fill("#000", 0.22, blur=20))
        dig_spot(cv, st.get("spot"), t)
        oak(cv, t, S, notches=st.get("notches", 0), height_mark=st.get("height_mark", False))
        sw = st.get("swing", 0.0)
        sw = sw(t) if callable(sw) else sw
        swing(cv, t, sw)
    bg = to_bgr_float(s1)
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])

    def draw(c2):
        with cam.layer(c2, 1.0):
            for p in sorted(st.get("people", ()), key=lambda q: q.get("fy", 3000 if "y" in q else 1450)):
                q = dict(p, t=t + p.get("t_off", 0.0), legs=p.get("legs", "y" not in p))
                if callable(q.get("x")):
                    q["x"] = q["x"](t)
                s_ = q.get("s", 0.42)
                if "y" in q:
                    y = q["y"]
                else:
                    fy = q.get("fy", ground_y(q.get("x", 540)) + 20)
                    y = feet_to_face(fy, s_, q.get("age", 20), q.get("pose", "stand"))
                person(c2, q["x"], y, s_, q)
    img = over_premul(bg, R._people_layer(draw, S["amb"], S["key_k"], key_at=S["sun"] or (800, 300), key=S["key"]))
    n_leaves = st.get("leaves", 10)
    if n_leaves or S.get("rain"):
        s3 = new_surface()
        c3 = s3.getCanvas()
        c3.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(c3, 1.1):
            falling_leaves(c3, t, n_leaves, S["leaves"], seed=3)
        if S.get("rain"):
            for i in range(140):
                x = (W * hash01(i, 201) + t * 120) % (W + 100) - 50
                y = (H * hash01(i, 202) + t * 1500 * (0.8 + 0.4 * hash01(i, 203))) % (H + 200) - 100
                c3.drawLine(x, y, x - 6, y + 36, stroke("#e8f0ff", 1.6, a=0.35 * S["rain"]))
        img = over_premul(img, to_bgra_float(s3))
    if S.get("lights"):
        pass
    return K._finish_b(img, dict(st, keep_blue=False), t, cam)


# ================================================================= the notes
NOTES = {
    11: dict(lines=["Age 11.", "You weren't here.", "Mom drove me 9 hours.", "See you next year!"], date="Oct 14, 2017",
             col="#f8f4e8", size=64, rot=-3.0),
    13: dict(lines=["Age 13.", "Still waiting.", "I grew 4 inches."], date="Oct 14, 2019", col="#fff8c8", size=74,
             rot=2.5),
    16: dict(lines=["Age 16.", "Got my license.", "Drove here myself."], date="Oct 14, 2022", col="#e8f4ff",
             size=70, rot=-2.0),
    19: dict(lines=["Age 19.", "One more year, Ivy."], date="Oct 14, 2025", col="#fbe8ee", size=92, rot=1.5),
}


def big_note(cv, x, y, s, age, progress=1e9, a=1.0, t=0.0):
    """one of his yearly notes, filling the frame; returns the pen tip"""
    N_ = NOTES[age]
    font = HAND_OF[age]
    ink = INK_OF[age]
    with Xf(cv, x, y, rot=N_["rot"], s=s):
        w, h = 820, 620
        cv.drawPath(rrect(-w / 2 + 16, -h / 2 + 20, w, h, 6), fill("#000", 0.3 * a, blur=18))
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 5), fill(N_["col"], a))
        cv.drawLine(-w / 2, 0, w / 2, 0, stroke(shade(N_["col"], 0.88), 2.5, a=0.6 * a))
        cv.drawLine(0, -h / 2, 0, h / 2, stroke(shade(N_["col"], 0.92), 2, a=0.4 * a))
        lh = max(84.0, N_["size"] * 1.22)
        for k in range(10):
            yy = -h / 2 + 150 + 14 + lh * k
            if yy < h / 2 - 10:
                cv.drawLine(-w / 2 + 10, yy, w / 2 - 10, yy, stroke("#9bb7dd", 1.6, a=0.5 * a))
        cv.drawLine(-w / 2 + 70, -h / 2, -w / 2 + 70, h / 2, stroke("#e29a9a", 2, a=0.55 * a))
        R.text(cv, N_["date"], w / 2 - 30, -h / 2 + 60, font, 30, ink, a=0.75 * a, align="right")
        pen = CF.handwriting(cv, N_["lines"], -w / 2 + 96, -h / 2 + 150, font, N_["size"], ink, progress=progress,
                             line_h=lh, alpha=0.95 * a, seed=age)
        total = CF.chars(N_["lines"])
        if progress >= total:        # a little birthday cake doodle in the corner
            with Xf(cv, w / 2 - 110, h / 2 - 90, s=0.9):
                g = stroke(ink, 4, a=0.85 * a)
                cv.drawPath(rrect(-50, -30, 100, 56, 6), g)
                cv.drawLine(-50, -6, 50, -6, g)
                for cx_ in ((0,) if age < 13 else (-20, 0, 20)):
                    cv.drawLine(cx_, -30, cx_, -62, g)
                    cv.drawPath(ellipse(cx_, -72, 6, 10), fill("#f2a030", 0.9 * a))
    return pen


# ================================================================= close-ups
def _grass_top(cv, t, seed=0, dark=1.0):
    cv.drawRect(skia.Rect.MakeLTRB(-1000, -1000, 2200, 3000), fill("#000", shader=lin((0, 0), (0, H), [
        shade("#7e8a44", dark), shade("#6a7838", dark)])))
    for i in range(900):
        x = -200 + 1480 * hash01(seed, i, 1)
        y = -200 + 2320 * hash01(seed, i, 2)
        an = -0.4 + 0.8 * hash01(seed, i, 3)
        L = 18 + 22 * hash01(seed, i, 4)
        col = ("#98a452", "#5e6c30", "#8a9a48", "#727e3c")[i % 4]
        cv.drawLine(x, y, x + math.sin(an) * L, y - math.cos(an) * L, stroke(shade(col, dark), 3.2))
    for i in range(90):
        x = -100 + 1280 * hash01(seed, i, 5)
        y = -100 + 2120 * hash01(seed, i, 6)
        _leaf(cv, x, y, 2.4 + 1.4 * hash01(seed, i, 7), 360 * hash01(seed, i, 8),
              ("#e0862e", "#f0b23a", "#c8502a", "#e8a040", "#a8502a")[i % 5])


def _tin_contents(kind, t=0.0, n_bags=9):
    """what is in the tin, in tin units"""
    def fn(cv):
        pink_letter(cv, -70, -40, 0.62, rot=-9)
        envelope(cv, 80, 30, 0.6, rot=7)
        polaroid(cv, -120, 50, 0.55, rot=-14, t=t)
        dino(cv, 120, -80, 0.7, rot=20)
        if kind == "bags":
            for i in range(n_bags):
                age = 11 + i
                bx = -110 + 110 * (i % 3) + 18 * hash01(i, 1)
                by = -70 + 70 * (i // 3) + 14 * hash01(i, 2)
                zip_bag(cv, bx, by, 0.72, rot=-20 + 40 * hash01(i, 3), age=age)
    return fn


def kid_hand(cv, x, y, s, rot, who, age, curls=(1.0, 1.0, 1.0, 0.0), side=1, thumb=0.6, sleeve=True):
    P = pal(who, age)
    sl, sl_sh = (P["sleeve"], P["sleeve_sh"])
    if who == "ivy" and age >= 19:
        sl, sl_sh = P["jacket"], P["jacket_sh"]
    if who == "theo" and age >= 19:
        sl, sl_sh = P["jacket"], P["jacket_sh"]
    T.close_hand(cv, x, y, s, rot, P, curls=curls, side=side, sleeve=sl if sleeve else None,
                 sleeve_sh=sl_sh, arm_len=1600, thumb=thumb, bow=False)
    if who == "theo" and age <= 11 and sleeve:     # red stripes on his sleeve
        with Xf(cv, x, y, rot=rot, sx=side * s, sy=s):
            for k in range(6):
                cv.drawRect(skia.Rect.MakeLTRB(-84, 90 + 110 * k, 84, 130 + 110 * k), fill(STRIPE, 0.9))


def render_close(Rr, st, t):
    """close-ups.  st: kind
      'ground'   the dig spot from above: hole (0..1), tin (lid 0..1,
                 contents 'old' | 'bags'), hands ('dig' | 'lid' | None), dig_ph
      'spread'   his nine notes laid out on the grass: n (how many shown)
      'note'     one note (age, progress chars)
      'letter'   his letter at ten (progress, pan 0..1)
      'trunk'    the bark: the carved heart, notches (n), lit (how many glow)
      'pinky'    two hands, little fingers linked (age 10 | 20), k (0..1 together)
      'cupcake'  the cupcake held out, the candle lit
    plus cam, past, bg_blur"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera()
    kind = st.get("kind", "ground")
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    if kind in ("ground", "spread", "note"):
        with cam.layer(cv, 0.9):
            _grass_top(cv, t, seed=st.get("seed", 0), dark=st.get("dark", 1.0))
        with cam.layer(cv, 1.0):
            if kind == "ground":
                _ground_dig(cv, st, t)
            elif kind == "spread":
                tin(cv, 540, 1600, 1.1, view="top", lid=1.0, contents=_tin_contents("old", t), label="old", dirt=0.3)
                n = st.get("n", 9)
                for i in range(9):
                    k = clamp((n - i) * 1.0)
                    if k <= 0:
                        continue
                    bx = 230 + 310 * (i % 3)
                    by = 330 + 330 * (i // 3)
                    pop = 1 + 0.25 * math.sin(math.pi * clamp(k)) * (1 - clamp(k))
                    zip_bag(cv, bx, by - 40 * (1 - ease_out(k)), 1.45 * pop * ease_out(k), rot=-8 + 16 * hash01(i, 9),
                            age=11 + i, a=ease_out(k))
            else:
                img_bg = None
                age = st.get("age", 11)
                cv.drawRect(skia.Rect.MakeLTRB(-1000, -1000, 2200, 3000), fill("#000", 0.25))
                big_note(cv, 540, 900, st.get("note_s", 1.18), age, progress=st.get("progress", 1e9), t=t)
                zip_bag(cv, 820, 1560, 1.7, rot=18, age=age, label=True)
    elif kind == "letter":
        with cam.layer(cv, 0.9):
            _grass_top(cv, t, seed=2, dark=0.8)
        with cam.layer(cv, 1.0):
            theo_letter(cv, 540, 960, st.get("letter_s", 1.3), rot=-1.5, progress=st.get("progress", 1e9),
                        glow=st.get("glow", 0.0))
    elif kind == "trunk":
        with cam.layer(cv, 1.0):
            _bark(cv, st, t)
    elif kind == "item":
        with cam.layer(cv, 0.9):
            _grass_top(cv, t, seed=5, dark=0.75)
        with cam.layer(cv, 1.0):
            it = st.get("item", "pink")
            if it == "pink":
                pink_letter(cv, 540, 960, 2.6, rot=-6)
            elif it == "env":
                envelope(cv, 540, 960, 2.3, rot=4, open_k=st.get("open", 0.0))
                if st.get("open", 0.0) > 0.5:      # the letter sliding out
                    u = ease_out(clamp((st["open"] - 0.5) / 0.5))
                    with Xf(cv, 540, 960 - 300 * u, rot=4, s=2.3):
                        cv.save()
                        cv.clipRect(skia.Rect.MakeLTRB(-180, -400, 180, -110 + 130 * u + 110))
                        cv.drawRect(skia.Rect.MakeLTRB(-160, -120, 160, 100), fill("#fbf8ee"))
                        for k in range(5):
                            cv.drawLine(-150, -90 + 36 * k, 150, -90 + 36 * k, stroke("#9bb7dd", 1.4, a=0.6))
                        R.text(cv, "Dear Ivy,", -130, -66, KID_THEO, 40, "#1e6a3a")
                        cv.restore()
            elif it == "photo":
                polaroid(cv, 540, 940, 3.4, rot=-5, t=t)
    bg = to_bgr_float(s1)
    if kind in ("pinky", "cupcake"):
        import toon_world as WD2
        hst = dict(sky=st.get("sky", "gold"), leaves=0, spot=st.get("spot"), notches=st.get("notches", 0),
                   cam=st.get("hill_cam") or WD2.Camera(330, 1330, 1.7, k=0.3), people=st.get("hill_people", ()))
        bg = cv2.GaussianBlur(render_hill(None, hst, t), (0, 0), 22) * st.get("hill_dark", 1.0)
        s5 = new_surface()
        c5 = s5.getCanvas()
        c5.clear(skia.Color4f(0, 0, 0, 0))
        T.bokeh(c5, t, cols=tuple(SKIES[st.get("sky", "gold")]["leaves"][:3]) + ("#fff0c0",), n=22, seed=7, a=0.9)
        bg = over_premul(bg, to_bgra_float(s5))
        if kind == "cupcake":
            s4 = new_surface()
            c4 = s4.getCanvas()
            c4.clear(skia.Color4f(0, 0, 0, 0))
            c4.drawRect(skia.Rect.MakeLTRB(200, 1000, 880, 2200), fill(THEO["jacket"], 0.9, blur=30))
            c4.drawRect(skia.Rect.MakeLTRB(420, 1000, 660, 2200), fill("#f4efe6", 0.9, blur=24))
            for k in range(6):
                c4.drawRect(skia.Rect.MakeLTRB(420, 1080 + 120 * k, 660, 1130 + 120 * k), fill(STRIPE, 0.8, blur=20))
            bg = over_premul(bg, to_bgra_float(s4))
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])
    sky = SKIES[st.get("sky", "gold")]

    def draw(c2):
        if kind == "pinky":
            _pinkies(c2, st, t)
        elif kind == "cupcake":
            with cam.layer(c2, 1.0):
                u = st.get("k", 1.0)
                cy = lerp(2200, 1240, ease_out(clamp(u)))
                P = pal("theo", 20)
                for sd in (-1, 1):
                    p = skia.Path()
                    p.moveTo(540 + sd * 260, cy + 140)
                    p.lineTo(540 + sd * 600, cy + 1000)
                    c2.drawPath(p, stroke(P["jacket_sh"], 210))
                    c2.drawPath(p, stroke(P["jacket"], 190))
                cupcake(c2, 540, cy + 40, 3.2, t=t, lit=st.get("lit", 1.0))
                for sd in (-1, 1):
                    PP.hand(c2, 540 + sd * 230, cy + 120, 3.0, -sd * 58, P, open_k=0.5, flip=sd > 0)
        elif kind == "ground" and st.get("hands"):
            with cam.layer(c2, 1.0):
                _ground_hands(c2, st, t)
    img = over_premul(bg, R._people_layer(draw, sky["amb"], sky["key_k"] * 0.6, key_at=(900, 200), key=sky["key"]))
    return K._finish_b(img, dict(st, keep_blue=False), t, cam)


HOLE = (540.0, 1000.0)


def _ground_dig(cv, st, t):
    hole = clamp(st.get("hole", 0.0))
    x, y = HOLE
    state = st.get("soil", "soft")
    rx, ry = 470, 360
    cv.drawPath(ellipse(x, y, rx + 40, ry + 36), fill("#3a2a18", 0.5, blur=20))
    cv.drawPath(ellipse(x, y, rx, ry), fill("#5a3e28", shader=rad((x - 100, y - 100), rx * 1.2,
                                                                  ["#7a5636", "#5a3e28", "#3e2a1a"])))
    for i in range(120):
        cx = x + (rx - 30) * (2 * hash01(i, 1) - 1)
        cy = y + (ry - 30) * (2 * hash01(i, 2) - 1)
        if ((cx - x) / rx) ** 2 + ((cy - y) / ry) ** 2 > 0.85:
            continue
        cv.drawPath(ellipse(cx, cy, 10 + 18 * hash01(i, 3), 6 + 10 * hash01(i, 4)),
                    fill(("#3a2616", "#6a4a30", "#4a3220", "#80603e")[i % 4], 0.8))
    if state == "soft" and hole < 0.05:
        for fx, fy, rot in ((420, 900, -12), (620, 1120, 8)):        # someone's footprints
            with Xf(cv, fx, fy, rot=rot):
                cv.drawPath(ellipse(0, -40, 46, 70), fill("#2a1a10", 0.45))
                cv.drawPath(ellipse(0, 70, 36, 40), fill("#2a1a10", 0.45))
                for k in range(6):
                    cv.drawLine(-30, -90 + 22 * k, 30, -90 + 22 * k, stroke("#1a1008", 4, a=0.35))
    if hole > 0:
        hx, hy = rx * 0.82 * ease_out(hole), ry * 0.82 * ease_out(hole)
        cv.drawPath(ellipse(x, y + 10, hx, hy), fill("#1e140c"))
        cv.drawPath(ellipse(x, y + 30, hx * 0.92, hy * 0.86), fill("#2e2014"))
        for i in range(20):        # the pile of dug soil at the side
            cv.drawPath(ellipse(x - rx - 40 + 120 * hash01(i, 11), y - 200 + 380 * hash01(i, 12), 50, 34),
                        fill(("#5a3e28", "#6a4a30", "#4a3220")[i % 3], 0.9 * clamp(hole * 2)))
        tk = clamp((hole - 0.45) / 0.4)
        if tk > 0:
            lid = st.get("lid", 0.0)
            cont = st.get("contents", "old")
            tin(cv, x, y + 30 + st.get("tin_dy", 0.0), 1.35 * (0.9 + 0.1 * tk) * st.get("tin_s", 1.0), view="top",
                lid=lid, dirt=st.get("dirt", 1 - 0.6 * tk), contents=_tin_contents(cont, t, st.get("n_bags", 9)),
                label=st.get("label", "old"), a=1.0, t=t)
            cv.drawPath(ellipse(x, y + 30, hx, hy), fill("#2e2014", 0.9 * (1 - tk)))
        cov = clamp(st.get("cover", 0.0))
        if cov > 0:       # soil shovelled back over it
            cv.drawPath(ellipse(x, y + 20, hx * 1.02, hy * 1.02), fill("#5a3e28", min(1.0, cov * 1.3), shader=rad(
                (x - 80, y - 60), hx * 1.2, ["#7a5636", "#5e4029", "#46301e"])))
            for i in range(70):
                if hash01(i, 41) > cov:
                    continue
                cv.drawPath(ellipse(x + hx * 0.85 * (2 * hash01(i, 42) - 1), y + 20 + hy * 0.85 * (2 * hash01(i, 43) - 1),
                                    14 + 18 * hash01(i, 44), 9 + 10 * hash01(i, 45)),
                            fill(("#7a5636", "#6a4a30", "#4a3220")[i % 3], 0.9))


def _ground_hands(c2, st, t):
    hands = st.get("hands")
    if hands == "dig":
        ph = st.get("dig_ph", 0.0)
        u = math.sin(2 * math.pi * ph)
        hx, hy = 640 + 40 * u, 1200 - 120 * max(0.0, u) + 60
        trowel(c2, hx - 10, hy + 20, 1.9, rot=-20 + 18 * u, dirt=1.0)
        kid_hand(c2, hx, hy + 120, 1.15, -20 + 18 * u, "ivy", 20, curls=(0.9, 0.9, 0.9, 0.9), side=-1, thumb=0.9)
        kid_hand(c2, 300, 1500, 1.1, 20, "ivy", 20, curls=(0.1, 0.1, 0.1, 0.2), side=1, thumb=0.3)
    elif hands == "press":       # her palm pressed flat into the soft dirt
        k = ease_out(clamp(st.get("press", 1.0)))
        x, y = 700, lerp(2000, 1330, k)
        kid_hand(c2, x, y + 260, 1.25, -8, "ivy", 20, curls=(0.05, 0.05, 0.1, 0.15), side=-1, thumb=0.2)
        if k > 0.95:
            for i in range(10):
                c2.drawPath(ellipse(x - 120 + 240 * hash01(i, 61), y + 10 - 60 * hash01(i, 62), 12, 7),
                            fill("#4a3220", 0.85))
    elif hands in ("lid", "place"):
        lid = ease_io(clamp(st.get("lid", 0.0))) if hands == "lid" else 0.0
        x, y = HOLE
        y += st.get("tin_dy", 0.0)
        s_ = 1.35 * st.get("tin_s", 1.0)
        wl, wr = st.get("hand_whos", ("ivy", "ivy"))
        ag = st.get("hand_age", 20)
        hs_ = 1.05 if ag >= 16 else 0.8
        lx_, ly_ = x + lerp(0, 330, lid) * s_ - 220 * s_, y + 30 + lerp(0, -250, lid) * s_ + 120 * s_
        kid_hand(c2, lx_ + 40, ly_ + 160 * hs_, hs_, 25 + 10 * lid, wl, ag, curls=(0.4, 0.4, 0.5, 0.6), side=1)
        rx_, ry_ = x + lerp(0, 330, lid) * s_ + 200 * s_, y + 30 + lerp(0, -250, lid) * s_ + 130 * s_
        kid_hand(c2, rx_, ry_ + 160 * hs_, hs_, -25 + 10 * lid, wr, ag, curls=(0.4, 0.4, 0.5, 0.6), side=-1)


def _bark(cv, st, t):
    bark, bark_sh, bark_hi = "#6a4a32", "#3e2a1c", "#8e6e4e"
    cv.drawRect(skia.Rect.MakeLTRB(-600, -600, 1700, 2600), fill("#000", shader=lin((-200, 0), (1300, 0), [
        bark_sh, bark, bark_hi, bark, bark_sh], [0, 0.25, 0.5, 0.75, 1])))
    for k in range(40):
        bx = -200 + 1500 * hash01(k, 1)
        p = skia.Path()
        p.moveTo(bx, -300)
        p.cubicTo(bx + 40 * math.sin(k), 400, bx - 40 * math.cos(k), 1200, bx + 20, 2300)
        cv.drawPath(p, stroke(bark_sh, 8 + 14 * hash01(k, 2), a=0.6))
        cv.drawPath(p, stroke(bark_hi, 2 + 3 * hash01(k, 3), a=0.25))
    # the heart I + T, cut deep
    hx, hy = 540, 500
    hp = skia.Path()
    hp.moveTo(hx, hy + 300)
    hp.cubicTo(hx - 380, hy + 40, hx - 240, hy - 250, hx, hy - 90)
    hp.cubicTo(hx + 240, hy - 250, hx + 380, hy + 40, hx, hy + 300)
    cv.drawPath(hp, stroke("#d8b88e", 36))
    cv.drawPath(hp, stroke("#4a3020", 16))
    R.text(cv, "I + T", hx, hy + 110, F_XBOLD, 150, "#d8b88e", align="center")
    R.text(cv, "I + T", hx + 4, hy + 104, F_XBOLD, 150, "#3a2618", a=0.85, align="center")
    R.text(cv, "2016", hx, hy + 220, F_XBOLD, 60, "#d8b88e", a=0.8, align="center")
    n = st.get("notches", 9)
    lit = st.get("lit", -1)
    for k in range(n):
        nx = 160 + 95 * k
        g = clamp(lit - k) if lit >= 0 else 1.0
        if lit >= 0 and g > 0:
            cv.drawLine(nx, 1000, nx + 6, 1240, stroke("#ffd890", 44, a=0.55 * g, blur=14))
        cv.drawLine(nx, 1000, nx + 6, 1240, stroke("#d8b88e", 26))
        cv.drawLine(nx, 1004, nx + 6, 1236, stroke("#3a2618", 10))
        if lit >= 0 and g > 0:
            R.text(cv, str(11 + k), nx + 3, 1330, F_XBOLD, 44, "#ffe8b0", a=g, align="center")


def _pinkies(c2, st, t):
    """two hands, little fingers hooked: hers from the left, his from the right"""
    age = st.get("age", 10)
    k = ease_out(clamp(st.get("k", 1.0)))
    s_ = 1.6 if age <= 11 else 1.85
    off = lerp(420, 0, k)
    shake = 6 * math.sin(t * 7) * k * st.get("shake", 1.0)
    # her hand, from the bottom left, pointing up and right
    d = 256 * s_ - 70
    kid_hand(c2, 540 - d - off, 1420 + off * 0.4 + shake, s_, 40, "theo", age,
             curls=(1.0, 1.0, 1.0, 0.25), side=1, thumb=0.9)
    kid_hand(c2, 540 + d + off, 1420 + off * 0.4 - shake, s_, -40, "ivy", age,
             curls=(1.0, 1.0, 1.0, 0.25), side=-1, thumb=0.9)
    if k > 0.95:
        tw = clamp((st.get("heart", 0.0)))
        if tw > 0:
            with Xf(c2, 540, 700 - 120 * tw, s=1 + 0.3 * tw):
                hp = skia.Path()
                hp.moveTo(0, 30)
                hp.cubicTo(-56, -10, -30, -56, 0, -26)
                hp.cubicTo(30, -56, 56, -10, 0, 30)
                c2.drawPath(hp, fill("#ff5a7a", 0.9 * (1 - tw) ** 0.5))


# ================================================================= moving day
def render_street(Rr, st, t):
    """moving day, that winter: his house with a SOLD sign, the moving van,
    the family car pulling away with him at the back window; Ivy on the
    pavement.  st: car_x (fn of t), people, snow, cam"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    KERB = 1330.0
    with cam.layer(cv, 0.3):
        cv.drawRect(skia.Rect.MakeLTRB(-2000, -2000, 3200, 1300), fill("#000", shader=lin(
            (0, -200), (0, 1100), ["#9aa8bc", "#c8ced6", "#e2e2e0"])))
    with cam.layer(cv, 0.7):
        for i in range(6):            # the houses across
            hx = -500 + 420 * i
            col = ("#c88a6a", "#8aa0b8", "#d8c08a", "#a8b88a", "#b88aa0", "#8ab0a8")[i]
            cv.drawRect(skia.Rect.MakeLTRB(hx, 740, hx + 360, 1180), fill(col))
            cv.drawPath(poly([(hx - 30, 750), (hx + 180, 560), (hx + 390, 750)]), fill(shade(col, 0.7)))
            cv.drawPath(poly([(hx - 30, 750), (hx + 180, 560), (hx + 390, 750), (hx + 180, 600)]), fill("#f6f8fa"))
            for wx in (hx + 40, hx + 240):
                cv.drawRect(skia.Rect.MakeLTRB(wx, 820, wx + 80, 920), fill("#ffe8b0", 0.85))
                cv.drawRect(skia.Rect.MakeLTRB(wx, 820, wx + 80, 920), stroke("#ffffff", 6))
            cv.drawRect(skia.Rect.MakeLTRB(hx + 150, 1000, hx + 210, 1180), fill(shade(col, 0.6)))
        cv.drawRect(skia.Rect.MakeLTRB(-2000, 1180, 3200, 1240), fill("#f2f4f6"))
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(-2000, 1240, 3200, KERB), fill("#e8ecf0"))       # the far pavement
        cv.drawRect(skia.Rect.MakeLTRB(-2000, KERB, 3200, 1640), fill("#5a5e66"))       # the road
        for k in range(12):
            cv.drawRect(skia.Rect.MakeLTRB(-1000 + 260 * k, 1480, -880 + 260 * k, 1492), fill("#e8e8e0", 0.8))
        cv.drawRect(skia.Rect.MakeLTRB(-2000, 1640, 3200, 3200), fill("#eef1f4"))       # our pavement, snowy
        cv.drawRect(skia.Rect.MakeLTRB(-2000, 1630, 3200, 1660), fill("#c8ccd2"))
        # the SOLD sign on his lawn
        cv.drawRect(skia.Rect.MakeLTRB(820, 1130, 832, 1260), fill("#5a4030"))
        cv.drawRect(skia.Rect.MakeLTRB(740, 1040, 960, 1130), fill("#ffffff"))
        cv.drawRect(skia.Rect.MakeLTRB(740, 1040, 960, 1130), stroke("#c8382e", 6))
        R.text(cv, "SOLD", 850, 1104, F_XBOLD, 56, "#c8382e", align="center")
        # the moving van
        vx = -300
        cv.drawRect(skia.Rect.MakeLTRB(vx - 40, 900, vx + 520, 1300), fill("#f2f2ee"))
        cv.drawRect(skia.Rect.MakeLTRB(vx - 40, 900, vx + 520, 1300), stroke("#c8ccd0", 4))
        R.text(cv, "MOVING", vx + 240, 1080, F_XBOLD, 84, "#2e6ab0", align="center")
        R.text(cv, "& STORAGE", vx + 240, 1150, F_BOLD, 40, "#2e6ab0", align="center")
        cv.drawPath(poly([(vx + 520, 1000), (vx + 640, 1000), (vx + 700, 1120), (vx + 700, 1300), (vx + 520, 1300)]),
                    fill("#2e6ab0"))
        cv.drawPath(poly([(vx + 540, 1020), (vx + 630, 1020), (vx + 680, 1120), (vx + 540, 1120)]), fill("#9ab8d4"))
        for wx in (vx + 60, vx + 420, vx + 600):
            cv.drawCircle(wx, 1300, 54, fill("#1e1e22"))
            cv.drawCircle(wx, 1300, 26, fill("#a8acb4"))
        for i, (bx, bw, bh) in enumerate(((-560, 120, 100), (-430, 100, 80), (-520, 90, 70))):
            by_ = 1300 - (bh if i < 2 else 180)
            cv.drawRect(skia.Rect.MakeLTRB(bx, by_, bx + bw, by_ + bh), fill("#c8a070"))
            cv.drawLine(bx, by_ + bh / 2, bx + bw, by_ + bh / 2, stroke("#a88050", 3))
        cx = st.get("car_x", 700)
        cx = cx(t) if callable(cx) else cx

        def window(c3, rect):
            l, tp, r, b = rect
            person(c3, (l + r) / 2 - 10, tp + 60, 0.24, dict(who="theo", age=10, t=t, plaster=True, arms="wave",
                                                             k=1.0, brow=-0.5, smile=0.0, mouth=0.2, bot=440,
                                                             turn=-0.3, look=-0.6))
        car(cv, cx, 1520, 0.9, col="#c8402e", kind="minivan", t=t, wheel=-cx * 0.6, window=window, flip=False)
    bg = to_bgr_float(s1)

    def draw(c2):
        with cam.layer(c2, 1.0):
            for p in st.get("people", ()):
                q = dict(p, t=t + p.get("t_off", 0.0), legs=True)
                s_ = q.get("s", 0.5)
                fy = q.get("fy", 1820)
                person(c2, q.get("x", 540), feet_to_face(fy, s_, q.get("age", 10), q.get("pose", "stand")), s_, q)
    img = over_premul(bg, R._people_layer(draw, (0.86, 0.9, 0.98), 0.0))
    if st.get("snow", 1.0) > 0:
        s3 = new_surface()
        c3 = s3.getCanvas()
        c3.clear(skia.Color4f(0, 0, 0, 0))
        for i in range(160):
            x = (W * hash01(i, 301) + 40 * math.sin(t * 0.7 + i) + t * 20) % (W + 40) - 20
            y = (H * hash01(i, 302) + t * (90 + 80 * hash01(i, 303))) % (H + 40) - 20
            c3.drawCircle(x, y, 3 + 5 * hash01(i, 304), fill("#ffffff", 0.85 * st.get("snow", 1.0)))
        img = over_premul(img, to_bgra_float(s3))
    return K._finish_b(img, dict(st, keep_blue=False), t, cam)


# ================================================================= the map
def render_map(Rr, st, t):
    """six hundred miles: a paper road map, the route drawing itself from her
    town to his, the red minivan along it.  st: k (route 0..1)"""
    t = st.get("tw", t)
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2400), fill("#efe4c8"))
        for i in range(14):        # forests and lakes
            cv.drawPath(ellipse(-200 + 1500 * hash01(i, 1), -200 + 2300 * hash01(i, 2), 90 + 120 * hash01(i, 3),
                                60 + 80 * hash01(i, 4)), fill("#b8cc98" if i % 3 else "#a8c8e0", 0.8))
        river = spline([(-300, 400), (200, 640), (420, 980), (760, 1100), (1400, 1500)], closed=False)
        cv.drawPath(river, stroke("#8ab4d8", 16))
        for k in range(6):          # roads
            p = skia.Path()
            p.moveTo(-300, 200 + 380 * k)
            p.cubicTo(300, 100 + 400 * k, 700, 380 + 330 * k, 1400, 300 + 360 * k)
            cv.drawPath(p, stroke("#d8c8a8", 8))
        for k in range(8):
            cv.drawLine(-400 + 240 * k, -400, -400 + 240 * k, 2400, stroke("#d8caa8", 1.5, a=0.5))
            cv.drawLine(-400, -400 + 300 * k, 1500, -400 + 300 * k, stroke("#d8caa8", 1.5, a=0.5))
        A, B = (300.0, 1560.0), (800.0, 380.0)
        route = spline([A, (180, 1240), (420, 1000), (360, 760), (700, 640), B], closed=False, tension=0.6)
        meas = skia.PathMeasure(route, False)
        L = meas.getLength()
        k = ease_io(clamp(st.get("k", 1.0)))
        seg = skia.Path()
        meas.getSegment(0, L * k, seg, True)
        dash = stroke("#c8382e", 12)
        dash.setPathEffect(skia.DashPathEffect.Make([30, 22], 0))
        cv.drawPath(seg, dash)
        for (px, py), name, col in ((A, "IVY", "#c8382e"), (B, "THEO", "#2a52a8")):
            cv.drawPath(spline([(px, py), (px - 34, py - 60), (px, py - 100), (px + 34, py - 60)]), fill(col))
            cv.drawCircle(px, py - 64, 14, fill("#ffffff"))
            R.text(cv, name, px + 50, py - 46, F_XBOLD, 58, col, align="left")
        pos, tan = meas.getPosTan(L * k)
        with Xf(cv, pos.x(), pos.y(), rot=math.degrees(math.atan2(tan.y(), tan.x())) + (180 if tan.x() < 0 else 0)):
            car(cv, 0, 30, 0.22, col="#c8402e", flip=tan.x() < 0)
    img = to_bgr_float(s1)
    return K._finish_b(img, dict(st, keep_blue=False), t, cam)
