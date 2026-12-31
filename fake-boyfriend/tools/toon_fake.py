"""People, props and places for "The Fake Boyfriend" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands and finishing pass).  New here:

  people    Tess (also in her wedding dress), Wes (also in a suit), and the pushy guy
  props     the sunflower, the menu he hides behind (upside down), the napkin he
            practised on, Chloe's messages, a falling spoon, two sugars
  places    the cafe of "The Two Coffees" (Frank and Dot are at their table), what is
            under his chair, and a garden with an arch of sunflowers
"""
import math
import os
import sys

import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "our-song", "tools"))

import toon_song as SG  # noqa: E402  (puts the other films' tools on the path)
from toon_song import (X, B, C, D, L, PP, Q, R, SN, SS, V, WD, W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out,  # noqa
                       ellipse, fill, hash01, lerp, lin, mix, poly, rad, rgb, rrect, shade, spline, stroke, _P, _mk, _sp,
                       _hair_fill, text, F_XBOLD, F_BOLD, HAND, YELLOW, heart, wall_clock, render_home, BGS)

SUN, SUN_DK = "#ffc62e", "#e8961c"
INK = "#24407e"

# ================================================================= people
TESS = _mk(C.MAYA, skin="#b97c55", skin_sh="#965e3c", skin_dk="#8a5434", blush="#d8604e", hair="#2c1a18", hair_hi="#6e443a", hair_sh="#180d0c",
           brow="#24140f", lash="#160c0a", iris_top="#2c180c", iris_bot="#8a5528", lips="#c0424a", mouth="#481418", inner="#fff6ea", top="#7d54bc", kind="crew")
WES = _mk(C.BOY, skin="#f4cfa8", skin_sh="#d8a87e", skin_dk="#d0a076", blush="#ec7a68", hair="#231e28", hair_hi="#5c5270", hair_sh="#131018",
          brow="#231c22", lash="#18121a", iris_top="#22140e", iris_bot="#6e4628", lips="#c47868", mouth="#4a1c1c", inner="#fbf4e4", top="#c05f34", kind="open")
GUY = _mk(C.BOY, skin="#e8a878", skin_sh="#c68454", skin_dk="#bc7c4e", blush="#d87050", hair="#e4b95c", hair_hi="#fbe6a4", hair_sh="#b0842c",
          brow="#a87a34", lash="#4a3218", iris_top="#24506a", iris_bot="#6ab4d0", lips="#bc6c58", mouth="#4a1c1c", inner="#f6f2ea", top="#f0708e", kind="crew")
SS.CAST.update({"tess": dict(P=TESS, female=True, sw=.92), "wes": dict(P=WES, female=False, sw=.98), "guy": dict(P=GUY, female=False, sw=1.16)})
X.YR.update({k: ({}, {}, {}) for k in ("tess", "wes", "guy")})
X.OUT.update({"tess": (dict(kind="crew", top="#7d54bc"),) * 3, "wes": (dict(kind="open", top="#c05f34", inner="#fbf4e4"),) * 3, "guy": (dict(kind="crew", top="#f0708e"),) * 3})
X.WEAR.update({"gown": dict(kind="crew", top="#fdf8f0"), "groom": dict(kind="open", top="#34466e", inner="#fbfaf6")})
BLINK = dict(tess=.5, wes=1.6, guy=2.3)
LEGS = dict(wes="#44506e", guy="#efe6d4", tess="#7d54bc")


def _tess_back(cv, c, s, P, st):
    """a big curly puff, up high"""
    dx = st.get("turn", 0.0) * 8
    if st.get("wear") == "gown":        # the veil
        _sp(cv, c, s, [(-50 + dx, -120), (-104, -20), (-136, 190), (-120, 330), (120, 330), (136, 190), (104, -20), (50 + dx, -120), (dx, -150)], fill("#ffffff", .55))
    b = 3 * math.sin(st.get("t", 0) * 2.1)
    px = -dx * 1.4 + b * .4
    for i in range(13):
        a = 2 * math.pi * i / 13
        cv.drawCircle(*_P(c, s, px + 50 * math.cos(a), -138 + 40 * math.sin(a) + b * .3), 25 * s, fill(P["hair_sh"]))
    for i in range(11):
        a = 2 * math.pi * i / 11 + .3
        q = _P(c, s, px + 40 * math.cos(a), -142 + 31 * math.sin(a))
        cv.drawCircle(*q, 23 * s, fill(P["hair"]))
        cv.drawArc(skia.Rect.MakeXYWH(q[0] - 13 * s, q[1] - 13 * s, 26 * s, 26 * s), 190 + 24 * i, 150, False, stroke(P["hair_hi"], 2.8 * s, a=.65))
    cv.drawCircle(*_P(c, s, px, -142), 30 * s, fill(P["hair"]))
    for i in range(4):
        q = _P(c, s, px - 18 + 12 * i, -146 + 8 * (i % 2))
        cv.drawArc(skia.Rect.MakeXYWH(q[0] - 12 * s, q[1] - 12 * s, 24 * s, 24 * s), 170 + 50 * i, 170, False, stroke(P["hair_hi"], 2.6 * s, a=.5))
    _sp(cv, c, s, [(-58 + dx, -44), (-60, 4), (-46, 24), (46, 24), (60, 4), (58 + dx, -44), (dx, -98)], fill(P["hair_sh"]))


def _tess_front(cv, c, s, P, st):
    """swept up, a band, hoops, two loose curls"""
    SG._say(cv, c, s, P, st)
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -112, -10)
    _sp(cv, c, s, [(-54 + dx * .4, 2), (-63 + dx * .5, -38), (-48 + dx * .8, -88), (dx, -108), (48 + dx * .8, -88), (63 + dx * .5, -38), (54 + dx * .4, 2), (47 + dx * .6, -36),
                   (30 + dx, -60), (dx, -68), (-30 + dx, -60), (-47 + dx * .6, -36)], hp, .42)
    for k in range(6):
        p = skia.Path()
        p.moveTo(*_P(c, s, -40 + 16 * k + dx, -58 - 9 * math.sin(math.pi * k / 5)))
        p.quadTo(*_P(c, s, -30 + 12 * k + dx, -86), *_P(c, s, -14 + 6 * k + dx, -104))
        cv.drawPath(p, stroke(P["hair_hi"], 2 * s, a=.5))
    bride = st.get("wear") == "gown"
    if bride:
        for i in range(5):
            a = math.radians(214 + 112 * i / 4)
            q = _P(c, s, 58 * math.cos(a) + dx, -40 + 58 * math.sin(a))
            bloom(cv, *q, .125 * s)
    else:
        p = skia.Path()
        p.moveTo(*_P(c, s, -58 + dx * .6, -52))
        p.quadTo(*_P(c, s, dx, -118), *_P(c, s, 58 + dx * .6, -52))
        cv.drawPath(p, stroke(SUN_DK, 13 * s, cap="butt"))
        cv.drawPath(p, stroke(SUN, 9 * s, cap="butt"))
    for sd in (-1, 1):
        p = skia.Path()
        p.moveTo(*_P(c, s, sd * 52 + dx * .5, -34))
        p.cubicTo(*_P(c, s, sd * 66 + dx * .4, -14), *_P(c, s, sd * 46 + dx * .4, 4), *_P(c, s, sd * 60 + dx * .3, 24))
        cv.drawPath(p, stroke(P["hair"], 7 * s, cap="round"))
        cv.drawCircle(*_P(c, s, sd * 55 + dx * .3, 40), 12 * s, stroke("#f0c850", 3.4 * s))


def _wes_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-60 + dx, -46), (-63, 2), (-50, 28), (50, 28), (63, 2), (60 + dx, -46), (dx, -102)], fill(P["hair_sh"]))


def _wes_front(cv, c, s, P, st):
    """a floppy fringe, round glasses, ears that give him away"""
    e = st.get("ears", 0.0)
    if e > 0:
        for sd in (-1, 1):
            if sd * st.get("turn", 0.0) < .35:
                q = _P(c, s, sd * 56 + st.get("turn", 0) * 2, 6)
                cv.drawPath(ellipse(*q, 24 * s, 30 * s), fill("#ff5a3c", .45 * e, blur=9 * s))
                cv.drawPath(ellipse(*q, 11 * s, 17 * s), fill("#f0442e", e))
                cv.drawPath(ellipse(q[0] - sd * 1 * s, q[1], 5 * s, 9 * s), fill("#b82c22", .7 * e))
    SG._say(cv, c, s, P, st)
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -126, 6)
    # parted on one side, swept across, and longer over his ears
    _sp(cv, c, s, [(-55 + dx * .4, 2), (-72 + dx * .5, -22), (-76 + dx * .6, -62), (-54 + dx * .8, -106), (-8 + dx, -126), (40 + dx, -116), (70 + dx * .8, -80), (74 + dx * .5, -34), (56 + dx * .4, 0),
                   (52 + dx * .5, -26), (46 + dx * .8, -46), (30 + dx, -66), (22 + dx, -46), (2 + dx, -30), (-10 + dx, -36), (-26 + dx, -20), (-36 + dx, -30), (-50 + dx * .7, -14)], hp, .4)
    for k in range(6):
        p = skia.Path()
        p.moveTo(*_P(c, s, 32 + dx - 3 * k, -72 - 7 * k))
        p.quadTo(*_P(c, s, -4 - 7 * k + dx, -78 - 6 * k), *_P(c, s, -2 - 12 * k + dx, -38 + 1.5 * k))
        cv.drawPath(p, stroke(P["hair_hi"], 2.4 * s, a=.55))
    for k in range(3):
        p = skia.Path()
        p.moveTo(*_P(c, s, 36 + dx, -76 - 8 * k))
        p.quadTo(*_P(c, s, 58 + 3 * k + dx, -78 - 5 * k), *_P(c, s, 58 + 5 * k + dx * .6, -36))
        cv.drawPath(p, stroke(P["hair_hi"], 2.2 * s, a=.45))
    for x0, y0, x1, y1 in ((10, -120, 34, -140), (-14, -122, -2, -142)):                      # the bits that never lie down
        p = skia.Path()
        p.moveTo(*_P(c, s, x0 + dx, y0))
        p.quadTo(*_P(c, s, x0 + 2 + dx, y1), *_P(c, s, x1 + dx, y1))
        cv.drawPath(p, stroke(P["hair"], 6 * s, cap="round"))
    SN._glasses(cv, c, s, st, col="#3a2a30", big=True)
    f = st.get("fog", 0.0)
    if f > 0:
        for sd in (-1, 1):
            cv.drawPath(ellipse(*_P(c, s, sd * 23 + dx, 5), 20 * s, 18 * s), fill("#ffffff", .8 * f, blur=2 * s))


def _guy_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-56 + dx, -46), (-59, 0), (-48, 20), (48, 20), (59, 0), (56 + dx, -46), (dx, -98)], fill(P["hair_sh"]))


def _guy_front(cv, c, s, P, st):
    """a lot of gel, and sunglasses, indoors"""
    SG._say(cv, c, s, P, st)
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -150, -20)
    _sp(cv, c, s, [(-52 + dx * .4, -6), (-60 + dx * .5, -44), (-56 + dx * .8, -88), (-40 + dx, -128), (10 + dx, -150), (56 + dx, -138), (62 + dx * .8, -96), (61 + dx * .5, -44),
                   (52 + dx * .4, -6), (47 + dx * .5, -38), (36 + dx, -62), (dx, -70), (-34 + dx, -62), (-46 + dx * .7, -38)], hp, .42)
    for k in range(6):
        p = skia.Path()
        p.moveTo(*_P(c, s, -40 + 15 * k + dx, -66))
        p.quadTo(*_P(c, s, -46 + 17 * k + dx, -104), *_P(c, s, -22 + 14 * k + dx, -138))
        cv.drawPath(p, stroke(P["hair_hi"] if k % 2 else P["hair_sh"], 3 * s, a=.65))
    with Xf(cv, *_P(c, s, dx, -86), s=s, rot=-3):
        for sd in (-1, 1):
            cv.drawPath(spline([(sd * 6, -9), (sd * 46, -12), (sd * 44, 11), (sd * 26, 17), (sd * 9, 10)], tension=.35), fill("#1c1a24"))
            cv.drawLine(sd * 16, -4, sd * 25, 7, stroke("#8ab0d8", 4, a=.8))
        cv.drawLine(-8, -6, 8, -6, stroke("#1c1a24", 5))


Q.HAIR.update({"tess": (_tess_back, _tess_front), "wes": (_wes_back, _wes_front), "guy": (_guy_back, _guy_front)})


def person(cv, x, y, s, st):
    """anybody, the face centred on (x, y): our people get their clothes and legs here, the guests go to their own film"""
    st = dict(st)
    who = st["who"]
    if who not in BLINK:
        return V.person(cv, x, y, s, st)
    if st.get("a", 1.0) < 1.0:
        if st["a"] <= 0:
            return
        cv.saveLayer(None, skia.Paint(Alphaf=st["a"]))
        person(cv, x, y, s, dict(st, a=1.0))
        cv.restore()
        return
    st.setdefault("blink", blink_curve(st.get("t", 0.0) + BLINK[who], 3.2))
    if st.get("mouth", 0) > 0:
        st["say"], st["say_smile"] = max(.12, st["mouth"]), clamp(st.get("smile", 0))
        st["mouth"], st["smile"], st["grin"] = 0, .2, 0
    P0 = X.pal(who, 2, st.get("wear"))
    gown = st.get("wear") == "gown"
    if not st.get("sit") and "bot" not in st:
        w = st.get("walk")              # beats
        fa, fb = ((.5, 0), (.5, 0)) if w is None else ((.5 + .8 * math.sin(math.pi * w), max(0, math.cos(math.pi * w))), (.5 - .8 * math.sin(math.pi * w), max(0, -math.cos(math.pi * w))))
        d = st.get("face", 1)
        if who == "tess":
            st["bot"] = 322
            st["over"] = lambda cv_: SG.skirt(cv_, x, y + 340 * s, s, fa, fb, y + 900 * s, P0["top"], d, "white" if gown else "court", .4 * math.sin(math.pi * (w or 0)), gown=gown, P=P0)
        else:
            SG.trousers(cv, x, y + 410 * s, s, fa, fb, y + 890 * s, "#34466e" if st.get("wear") == "groom" else LEGS[who], d, "black", spread=50)
    keep = X.B._arms

    def extras(cv_, c, s_, P, st_, who_, dx, by, out):
        if who == "guy":                # the collar, up; a chain
            for sd in (-1, 1):
                _sp(cv_, c, s_, [(sd * 12 + dx, 124 + by), (sd * 30 + dx, 62 + by), (sd * 62 + dx, 48 + by), (sd * 74 + dx, 98 + by), (sd * 44 + dx, 122 + by)], fill(shade(P["top"], 1.14)), .25)
                cv_.drawPath(spline([_P(c, s_, *q) for q in ((sd * 12 + dx, 124 + by), (sd * 30 + dx, 62 + by), (sd * 62 + dx, 48 + by))], closed=False, tension=.25), stroke(shade(P["top"], .74), 3.4 * s_))
            for i in range(11):
                cv_.drawCircle(*_P(c, s_, -30 + 6 * i + dx, 112 + by + 24 * math.sin(math.pi * i / 10)), 4.4 * s_, fill("#f4cc50"))
            cv_.drawLine(*_P(c, s_, dx, 142 + by), *_P(c, s_, dx, 196 + by), stroke(shade(P["top"], .78), 4 * s_))
        elif who == "wes" and st_.get("wear") == "groom":
            q = _P(c, s_, dx, 104 + by)
            for sd in (-1, 1):
                cv_.drawPath(poly([q, (q[0] + sd * 25 * s_, q[1] - 14 * s_), (q[0] + sd * 25 * s_, q[1] + 14 * s_)]), fill(SUN))
            cv_.drawCircle(*q, 6.5 * s_, fill(SUN_DK))
            bloom(cv_, *_P(c, s_, 64 + dx, 180), .22 * s_)
        elif who == "tess" and not gown:
            for sd in (-1, 1):          # little white dots
                pass
            for i in range(26):
                a, b = -84 + 34 * (i % 6) + (17 if (i // 6) % 2 else 0), 150 + 44 * (i // 6)
                cv_.drawCircle(*_P(c, s_, a + dx, b + by), 4.4 * s_, fill("#f4e8ff", .9))
        elif gown:
            for i in range(9):
                cv_.drawCircle(*_P(c, s_, -36 + 9 * i + dx, 96 + by + 10 * math.sin(math.pi * i / 8)), 4.2 * s_, fill("#fff0c8"))
        if st_.get("over"):
            st_["over"](cv_)
        if st_.get("over2"):
            st_["over2"](cv_)
        if not st_.get("noarms"):
            keep(cv_, c, s_, P, st_, who_, dx, by, out)
    X.B._arms = extras
    try:
        X.person(cv, x, y, s, st)
    finally:
        X.B._arms = keep


def lap(cv, who, x, y, s):
    """sitting down: knees, shins, shoes; Tess has her skirt over her knees"""
    col, fl = LEGS[who], y + 1100 * s
    girl = who == "tess"
    for sd in (-1, 1):
        lx = x + sd * (44 if girl else 62) * s
        if girl:
            cv.drawLine(lx, y + 620 * s, lx, fl - 40 * s, stroke(shade(TESS["skin"], .84), 44 * s, cap="round"))
        else:
            cv.drawPath(rrect(lx - 42 * s, y + 420 * s, 84 * s, fl - 30 * s - y - 420 * s, 26 * s), fill(shade(col, .68)))
        cv.drawPath(rrect(lx - 44 * s, fl - 48 * s, 88 * s, 50 * s, 22 * s), fill("#8e2f2a" if girl else "#1c1a20"))
    if girl:
        cv.drawPath(spline([(x - 104 * s, y + 370 * s), (x + 104 * s, y + 370 * s), (x + 142 * s, y + 520 * s), (x + 122 * s, y + 740 * s), (x, y + 756 * s), (x - 122 * s, y + 740 * s), (x - 142 * s, y + 520 * s)], tension=.3), fill(shade(col, .78)))
        for k in range(4):
            cv.drawLine(x + (-54 + 36 * k) * s, y + 560 * s, x + (-66 + 44 * k) * s, y + 738 * s, stroke(shade(col, .6), 5 * s, a=.6))
    else:
        cv.drawPath(rrect(x - 120 * s, y + 372 * s, 240 * s, 130 * s, 46 * s), fill(shade(col, .8)))


def seat(cv, who, x, y, s, st, chair=True):
    """somebody on a cafe chair"""
    if chair:
        V.chair(cv, x, y + 400 * s, s * 1.05)
    lap(cv, who, x, y, s)
    person(cv, x, y, s, dict(st, who=who, sit=1))


# ================================================================= props
def bloom(cv, x, y, s, rot=0.0):
    """a sunflower's face, 100 units to the tip of a petal"""
    with Xf(cv, x, y, s=s, rot=rot):
        for ring, (n, r, c_) in enumerate(((16, 100, SUN_DK), (16, 92, SUN), (12, 74, "#ffd95c"))):
            for i in range(n):
                with Xf(cv, 0, 0, rot=360 * i / n + 11 * ring):
                    cv.drawPath(spline([(0, -r), (13, -r * .72), (10, -30), (-10, -30), (-13, -r * .72)], tension=.4), fill(c_))
        cv.drawCircle(0, 0, 42, fill("#5a3218"))
        cv.drawCircle(0, 0, 38, fill("#7a4822"))
        for i in range(34):
            a, r = 2.4 * i, 6.2 * math.sqrt(i)
            cv.drawCircle(r * math.cos(a), r * math.sin(a), 2.8, fill("#c88a3c" if i % 2 else "#3a1e0e"))


def sunflower(cv, x, y, s, rot=0.0, wrap=True):
    """the whole flower; (x, y): its face"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawLine(0, 40, 6, 430, stroke("#4e8a3a", 17, cap="round"))
        for sd, yy in ((-1, 180), (1, 250)):
            cv.drawPath(spline([(3, yy), (sd * 50, yy - 56), (sd * 112, yy - 44), (sd * 72, yy + 14)], tension=.4), fill("#5fa446"))
            cv.drawLine(3, yy, sd * 86, yy - 30, stroke("#3f7a30", 4))
        if wrap:                        # brown paper and a ribbon
            cv.drawPath(poly([(-92, 170), (0, 214), (92, 170), (40, 420), (-34, 420)]), fill("#d8ac74"))
            cv.drawPath(poly([(-92, 170), (0, 214), (-34, 420)]), fill("#c4965c"))
            cv.drawPath(rrect(-44, 330, 90, 24, 8), fill("#7d54bc"))
            for sd in (-1, 1):
                cv.drawPath(spline([(0, 342), (sd * 46, 314), (sd * 58, 346), (sd * 30, 366)], tension=.5), fill("#9a74d4"))
        bloom(cv, 0, 0, 1.0)


def menu(cv, x, y, s, rot=0.0, up=False):
    """what he hides behind.  It is upside down"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-104, -124, 212, 262, 10), fill("#1a0c04", .3, blur=8))
        cv.drawPath(rrect(-106, -130, 212, 262, 10), fill("#2f6f6c"))
        cv.drawPath(rrect(-92, -116, 184, 234, 5), stroke("#e8c878", 4))
        with Xf(cv, 0, 0, rot=0 if up else 180):
            text(cv, "MENU", 0, -34, HAND, 74, "#fff6e0")
            V.cup(cv, 0, 82, .62, steam=0, saucer=True)


def napkin(cv, x, y, s, k=1.0, rot=0.0):
    """twelve ways to say hi.  k: how much of it is written"""
    lines = (("Hi, I'm Wes.", 0, 1), ("Hello! Wes. Hi!", 1, 1), ("Hey. You're Tess?", 2, 1), ("I'm your blind date (hi)", 3, 1), ("nice flower. I mean-", 4, 1), ("JUST SAY HI!!", 5, 0))
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-330, -400, 676, 820, 14), fill("#1a0c04", .35, blur=16))
        cv.drawPath(rrect(-340, -412, 680, 820, 14), fill("#fffdf8"))
        for i in range(27):
            for sd in (-1, 1):
                cv.drawCircle(sd * 322, -396 + 30 * i, 3.4, fill("#e4dccc"))
        cv.drawLine(0, -410, 0, 406, stroke("#ece4d6", 4))
        cv.drawLine(-338, 0, 338, 0, stroke("#ece4d6", 4))
        cv.drawCircle(214, 300, 78, stroke("#a8703f", 9, a=.35))
        for ln, i, x_ in lines:
            a = clamp(k * 6.6 - i)
            if a <= 0:
                continue
            yy = -300 + 112 * i
            f = R._font(HAND, (72 if i == 3 else 84) if x_ else 108)
            w = f.measureText(ln)
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(-w / 2 - 14, yy - 120, -w / 2 - 14 + (w + 34) * clamp(a * 1.5), yy + 60))
            cv.drawString(ln, -w / 2, yy + (0 if x_ else 26), f, fill(INK if x_ else "#d23b36"))
            cv.restore()
            q = clamp((a - .66) * 3)
            if x_ and q > 0:
                cv.drawLine(-w / 2 - 8, yy - 22, -w / 2 - 8 + (w + 16) * q, yy - 30, stroke(INK, 6, a=.8, cap="round"))
            elif q > 0:
                for j in range(2):
                    cv.drawLine(-w / 2, yy + 52 + 16 * j, -w / 2 + w * q, yy + 46 + 16 * j, stroke("#d23b36", 7, cap="round"))


def phone(cv, t, k1, k2, k3):
    """Chloe, on the phone.  k1..k3: her messages"""
    cv.drawRect(skia.Rect.MakeLTRB(-1200, -1200, 2400, 3200), fill("#f2d8c0", shader=lin((0, 0), (1080, 1920), ["#f8dcc4", "#c8a4d8"])))
    cv.drawPath(rrect(112, 292, 880, 1500, 96), fill("#1a0c24", .4, blur=30))
    cv.drawPath(rrect(100, 270, 880, 1500, 96), fill("#1c1a26"))
    cv.drawPath(rrect(126, 296, 828, 1448, 74), fill("#fbf6ff"))
    cv.save()
    cv.clipPath(rrect(126, 296, 828, 1448, 74), doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(126, 296, 954, 520), fill("#7d54bc"))
    cv.restore()
    cv.drawCircle(236, 424, 62, fill("#ffd9c0"))
    cv.drawPath(spline([(178, 430), (180, 366), (236, 346), (292, 366), (294, 430), (274, 396), (236, 388), (198, 396)], tension=.4), fill("#d8462e"))
    for sd in (-1, 1):
        cv.drawCircle(236 + sd * 22, 424, 6.5, fill("#3a2018"))
    p = skia.Path()
    p.addArc(skia.Rect.MakeXYWH(212, 418, 48, 42), 20, 140)
    cv.drawPath(p, stroke("#c04a3c", 6, cap="round"))
    text(cv, "Chloe", 420, 446, F_XBOLD, 66, "#ffffff")
    text(cv, "11:02", 876, 440, F_BOLD, 38, "#e4d4ff")

    def bub(y, h, k, w=700):
        a = ease_out(clamp(k))
        cv.save()
        cv.translate(170, y + h)
        cv.scale(a, a)
        cv.translate(-170, -(y + h))
        cv.drawPath(rrect(170, y, w, h, 44), fill("#e6daf8"))
        cv.drawPath(poly([(170, y + h - 60), (150, y + h + 6), (226, y + h - 8)]), fill("#e6daf8"))
    if k1 > 0:
        bub(600, 210, k1)
        text(cv, "His name is", 372, 726, F_BOLD, 62, "#3a2850")
        text(cv, "Wes", 688, 730, F_XBOLD, 84, "#7d54bc")
        cv.restore()
    if k2 > 0:
        bub(860, 420, k2)
        text(cv, "He'll have a", 384, 960, F_BOLD, 62, "#3a2850")
        text(cv, "sunflower", 400, 1050, F_XBOLD, 78, "#d8860c")
        text(cv, "with him!", 356, 1140, F_BOLD, 62, "#3a2850")
        sunflower(cv, 742, 1000, .56, 8 + 5 * math.sin(t * 4), wrap=False)
        cv.restore()
    if k3 > 0:                          # a clue
        bub(1330, 210, k3)
        text(cv, "Be nice. He's SHY", 520, 1456, F_BOLD, 66, "#3a2850")
        cv.restore()


def clock_face(cv, t, h, m):
    """the clock on the cafe wall, filling the frame"""
    cv.drawRect(skia.Rect.MakeLTRB(-1200, -1200, 2400, 3200), fill("#f3e4c8"))
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 1560, 2400, 3200), fill("#2f6f6c"))
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 1540, 2400, 1570), fill("#4a908c"))
    cv.drawCircle(556, 960, 420, fill("#1a0c04", .3, blur=26))
    wall_clock(cv, 540, 930, 400, h, m)


def spoon(cv, x, y, s, rot):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-9, -20, 18, 250, 9), fill("#b8bcc6", shader=lin((-9, 0), (9, 0), ["#eef0f4", "#9498a4"])))
        cv.drawPath(ellipse(0, -66, 42, 62), fill("#c8ccd6", shader=lin((-40, 0), (40, 0), ["#f8faff", "#b4b8c4", "#8a8e9a"])))
        cv.drawPath(ellipse(-4, -70, 27, 43), fill("#a4a8b4", .6))


def sugar(cv, x, y, s, rot=0.0):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(poly([(-50, -30), (0, -56), (54, -30), (4, -4)]), fill("#ffffff"))
        cv.drawPath(poly([(-50, -30), (4, -4), (4, 56), (-50, 28)]), fill("#ece6dc"))
        cv.drawPath(poly([(54, -30), (4, -4), (4, 56), (54, 28)]), fill("#d8d0c2"))


def under_chair(cv, t, glow=0.0):
    """what has been under his chair the whole time"""
    cv.drawRect(skia.Rect.MakeLTRB(-1200, -1200, 2400, 900), fill("#2f6f6c"))
    for i in range(30):
        cv.drawLine(-1200 + 120 * i, -1200, -1200 + 120 * i, 860, stroke("#245a57", 6))
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 850, 2400, 900), fill("#5a3a24"))
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 896, 2400, 3200), fill("#b88a5c", shader=lin((0, 896), (0, 2000), ["#a87848", "#d8a870"])))
    for i in range(12):
        cv.drawLine(-1200, 960 + 118 * i, 2400, 960 + 118 * i, stroke("#7a5030", 4, a=.4))
    wd = "#8a5a34"
    for x0, x1, y1, c_ in ((330, 306, 1130, .66), (770, 794, 1130, .66)):                      # the back legs
        cv.drawLine(x0, 300, x1, y1, stroke(shade(wd, c_), 34, cap="round"))
    cv.drawPath(ellipse(550, 1420, 430, 60), fill("#1a0c04", .3, blur=22))
    if glow > 0:
        cv.drawCircle(560, 1240, 420, fill("#ffe08a", .5 * glow, blur=70))
    with Xf(cv, 400, 1230, rot=0):
        sunflower(cv, 0, 0, 1.05, -72)
    for i, (x, y, r) in enumerate(((250, 1452, 20), (360, 1500, 80), (640, 1470, 150))):      # petals
        with Xf(cv, x, y, rot=r):
            cv.drawPath(spline([(0, -36), (13, -8), (8, 24), (-8, 24), (-13, -8)], tension=.4), fill(SUN))
    for sd in (-1, 1):                  # his legs, his shoes
        cv.drawPath(rrect(550 + sd * 300 - 66, -200, 132, 1540, 40), fill(shade(LEGS["wes"], .8 if sd < 0 else .95)))
        SG.shoe(cv, 550 + sd * 300 + 20, 1420, 1.9, "black", 1)
    for sd in (-1, 1):                  # the front legs and the seat
        cv.drawLine(550 + sd * 420, 330, 550 + sd * 452, 1500, stroke(shade(wd, .9), 44, cap="round"))
    cv.drawPath(rrect(60, 240, 980, 100, 50), fill(shade(wd, .8)))
    cv.drawPath(rrect(60, 210, 980, 90, 45), fill(shade(wd, 1.12)))
    for sd in (-1, 1):
        cv.drawPath(rrect(550 + sd * 200 - 150, 40, 300, 200, 60), fill(shade(LEGS["wes"], .9)))


def steamy(cv, x, y, t, a=1.0):
    """out of his ears"""
    for sd in (-1, 1):
        for i in range(5):
            u = (t * 1.6 + i / 5) % 1
            cv.drawCircle(x + sd * (40 + 150 * u), y - 90 * u + 8 * math.sin(9 * u + i), 14 + 30 * u, fill("#ffffff", .7 * a * (1 - u), blur=5))


def frank_dot(cv, t, x=930, y=880, s=.5):
    """regulars from another film, at their table by the window"""
    for who, dx, k in (("frank", -120, dict(turn=.4, look=.7, smile=.9)), ("dot", 120, dict(turn=-.4, look=-.7, smile=.9))):
        V.seat(cv, who, x + dx * s * 2.0, y, s, dict(k, t=t, hl=(-60, 330, .3, 60), hr=(60, 330, .3, -60)))
    V.table(cv, x, y + 390 * s, 300 * s, floor=y + 1000 * s)
    for sd in (-1, 1):
        V.cup(cv, x + sd * 90 * s, y + 398 * s, .8 * s, t, steam=.8)


# ================================================================= the wedding
def arch(cv, x, y, s, t):
    """white wood, leaves and sunflowers; (x, y): the middle of its feet"""
    with Xf(cv, x, y, s=s):
        p = skia.Path()
        p.moveTo(-330, 0)
        p.lineTo(-330, -760)
        p.cubicTo(-330, -1130, 330, -1130, 330, -760)
        p.lineTo(330, 0)
        cv.drawPath(p, stroke("#d8ccb8", 46))
        cv.drawPath(p, stroke("#fffaf0", 34))
        m = skia.PathMeasure(p, False)
        ln = m.getLength()
        for i in range(56):
            q, tn = m.getPosTan(ln * (i + .5) / 56)
            a = math.degrees(math.atan2(tn.y(), tn.x()))
            with Xf(cv, q.x() + 16 * math.sin(i * 2.3), q.y() + 14 * math.cos(i * 1.9), rot=a + 60 * (-1) ** i + 4 * math.sin(t * 1.6 + i)):
                cv.drawPath(spline([(0, 0), (22, -28), (66, -20), (88, 4), (50, 20), (14, 16)], tension=.4), fill(("#5fa446", "#4a8a3a", "#7cb85c")[i % 3]))
        for i in range(17):
            q, _ = m.getPosTan(ln * (.06 + .88 * i / 16))
            bloom(cv, q.x() + 14 * math.sin(i * 1.7), q.y(), .56 + .16 * (i % 3 == 0), 30 * i)


def bg_garden(cv, t, st):
    """the garden, looking up the aisle"""
    D.sky(cv, "day")
    for i in range(4):
        D.cloud(cv, -200 + 430 * i + 10 * t, 210 + 110 * hash01(i, 8), 1.0, .8)
    for i in range(9):
        D.tree(cv, -500 + 270 * i, 1130, 1.05, t, ("#7cb866", "#8cc070")[i % 2], i)
    D.lawn(cv, 1120, t, "day")
    cv.drawPath(poly([(440, 1120), (640, 1120), (1000, 3200), (80, 3200)]), fill("#fff8ea"))
    for i in range(44):                 # petals on it
        v = hash01(i, 4)
        yy = 1140 + 900 * v
        cv.drawPath(ellipse(540 + (hash01(i, 6) - .5) * (190 + 330 * v), yy, 7 + 8 * v, 4 + 4 * v), fill(SUN if i % 3 else "#fff0b0"))
    if st.get("arch", 1):
        arch(cv, 540, 1230, .86, t)


BGS.update({"cafe": V.bg_room, "garden": bg_garden})


def petals(cv, t, n=26, a=1.0, seed=0):
    """thrown by somebody just out of frame"""
    for i in range(n):
        u = (t * (.24 + .12 * hash01(i, 2 + seed)) + hash01(i, 5 + seed)) % 1
        x = 1080 * hash01(i, 9 + seed) + 60 * math.sin(t * 2 + i)
        with Xf(cv, x, -60 + 2000 * u, rot=200 * t * (hash01(i, 11) - .5) + 60 * i, s=.6 + .6 * hash01(i, 13)):
            cv.drawPath(spline([(0, -30), (11, -6), (7, 20), (-7, 20), (-11, -6)], tension=.4), fill((SUN, "#ffd95c", "#fff4d8")[i % 3], a))


def togo(cv, x, y, s, rot=0.0, name="Tess"):
    """a coffee to go, with a name on it; (x, y): the middle"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(poly([(-52, -70), (52, -70), (40, 90), (-40, 90)]), fill("#fdf8ee", shader=lin((-52, 0), (52, 0), ["#fffdf8", "#fdf8ee", "#d8ccb8"])))
        cv.drawPath(poly([(-49, -30), (49, -30), (43, 46), (-43, 46)]), fill("#a8703f"))
        cv.drawPath(rrect(-60, -88, 120, 22, 8), fill("#3a2a24"))
        cv.drawPath(rrect(-46, -102, 92, 18, 8), fill("#4a3830"))
        text(cv, name, 0, 22, HAND, 46, "#fff6e0")
        heart(cv, 0, 66, .16, "#d23b36")


def running(cv, t, y=1480, s=2.2):
    """under the hem of a wedding dress: yellow sneakers"""
    b = t * 3.4
    for i in (1, 0):
        ph = b + i
        k, h_ = math.sin(math.pi * ph), max(0.0, math.cos(math.pi * ph))
        fx, fy = 540 + 170 * k, y - 120 * h_ - (22 if i else 0)
        cv.drawLine(540 + 30 * (1 if i else -1), y - 460, fx - 34, fy - 60, stroke(shade(TESS["skin"], .8 if i else 1.0), 74, cap="round"))
        with Xf(cv, fx, fy, s=s, rot=22 * h_ - 8 * k):
            cv.drawPath(rrect(-54, -72, 46, 40, 10), fill("#fffaf0"))
            cv.drawPath(spline([(-56, -4), (-58, -52), (-26, -58), (0, -44), (44, -32), (70, -18), (68, -2)], tension=.3), fill(SUN if not i else SUN_DK))
            cv.drawPath(spline([(40, -32), (70, -18), (70, -2), (36, -2)], tension=.3), fill("#fffaf0"))
            cv.drawPath(rrect(-60, -10, 134, 16, 7), fill("#ffffff"))
            for j in range(3):
                cv.drawLine(-14 + 15 * j, -48 + 5 * j, -4 + 15 * j, -32 + 4 * j, stroke("#ffffff", 5, cap="round"))
    sw = 40 * math.sin(math.pi * b)
    top, bot = -400, y - 230
    p = spline([(190, top), (890, top), (980 + sw, bot - 60), (900 + sw, bot), (760 + sw, bot + 26), (620 + sw, bot - 6), (460 + sw, bot + 30), (300 + sw, bot - 4), (150 + sw, bot + 20), (90 + sw, bot - 60)], tension=.3)
    cv.drawPath(p, fill("#fdf8f0", shader=lin((100, 0), (980, 0), ["#e0d4c8", "#fffdf8", "#f4ece0", "#fffdf8", "#d8ccc0"])))
    for i in range(6):
        cv.drawLine(300 + 100 * i, top, 210 + 138 * i + sw, bot - 14, stroke("#cdbfb0", 8, a=.5))


def framed(cv, x, y, s, k=1.0):
    """they kept it"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-420, -492, 860, 1000, 14), fill("#1a0c04", .35, blur=22))
        cv.drawPath(rrect(-430, -510, 860, 1000, 14), fill("#c89a50", shader=lin((-430, -510), (430, 490), ["#f4d890", "#b8863c", "#ecc878"])))
        cv.drawPath(rrect(-388, -468, 776, 916, 6), fill("#f4ead8"))
        napkin(cv, 0, -10, 1.0)
        cv.drawPath(poly([(-388, -468), (-120, -468), (-388, 60)]), fill("#ffffff", .22))
