"""People, the dance and the rooms for "Our Song" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands and finishing pass).  New here:

  people    Ray and Joan, today and on their wedding day in 1967; Finn, their
            grandson
  the dance waltz(): where every foot is on every beat; couple(): the two of them
            in hold, with real steps, a turn and a twirl; feet(): only the shoes
  places    the living room (day, evening, and with the lights of 1967 in it),
            the hall in 1967
  props     the record and its player, the labels, the fridge, the calendar, the
            broom, the box of records
"""
import math
import os
import sys

import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "crosswords", "tools"))

import toon_crosswords as X  # noqa: E402  (puts the other films' tools on the path)
from toon_crosswords import (B, C, D, DT, K, L, PP, Q, R, SN, SS, V, WD, W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out,  # noqa
                             ellipse, fill, hash01, lerp, lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline,
                             stroke, to_bgr_float, to_bgra_float, _P, _mk, _sp, _hair_fill, text, F_XBOLD, F_BOLD, HAND, YELLOW,
                             heart, wall_clock, _window, notes, render_home, BGS)

INK = "#24407e"

# ================================================================= people
RAY = _mk(C.BOY, skin="#eab894", skin_sh="#cc9270", skin_dk="#cc9270", blush="#e07a60", hair="#eceae6", hair_hi="#ffffff", hair_sh="#b0aca6",
          brow="#c8c2b8", lash="#4a3a30", iris_top="#2c3c5a", iris_bot="#6a98d0", lips="#bc7464", mouth="#4a1c1c", inner="#f6ecd4", top="#33507a", kind="open")
JOAN = _mk(C.MAYA, skin="#f4cbb0", skin_sh="#d8a386", skin_dk="#dcaa8e", blush="#ec7f78", hair="#e4e0dc", hair_hi="#ffffff", hair_sh="#a8a29c",
           brow="#a49a90", lash="#3a2a28", iris_top="#4a3018", iris_bot="#b07a3a", lips="#cc4f56", mouth="#4a1820", inner="#fff6ea", top="#dd6a52", kind="crew")
FINN = _mk(C.BOY, skin="#c98d66", skin_sh="#a86e4a", skin_dk="#80502f", blush="#d4705a", hair="#33221a", hair_hi="#6a4a36", hair_sh="#1c120c",
           brow="#2c1c14", lash="#241610", iris_top="#3a2414", iris_bot="#94643a", lips="#b0604e", mouth="#4a1c1c", inner="#f6f2ea", top="#f0b43c", kind="crew")
SS.CAST.update({"ray": dict(P=RAY, female=False, sw=1.08), "joan": dict(P=JOAN, female=True, sw=.93), "finn": dict(P=FINN, female=False, sw=.78)})
X.YR.update({"ray": (dict(hair="#2c1e16", hair_hi="#6a4a34", hair_sh="#160e0a", brow="#24170f"),) * 2 + ({},),
             "joan": (dict(hair="#7a4526", hair_hi="#b87848", hair_sh="#4c2812", brow="#5e341a"),) * 2 + ({},), "finn": ({}, {}, {})})
X.OUT.update({"ray": (dict(kind="open", top="#23232c", inner="#fbfaf6"),) * 2 + (dict(kind="open", top="#33507a", inner="#f6ecd4"),),
              "joan": (dict(kind="crew", top="#fbf6ee"),) * 2 + (dict(kind="crew", top="#dd6a52"),),
              "finn": (dict(kind="crew", top="#f0b43c"),) * 3})
X.WEAR.update({"apron67": dict(kind="open", top="#8aa85a", inner="#f6ecd4"), "robe": dict(kind="open", top="#c88aa0", inner="#fff4ee")})
BLINK = dict(ray=.4, joan=1.7, finn=.9)


def _say(cv, c, s, P, st):
    """an open mouth, for talking: st["say"] 0..1"""
    o = st.get("say", 0.0)
    if o <= 0:
        return
    f = st.get("female", False)
    mx, y = st.get("turn", 0.0) * 15, 43.5
    w = 15 - 3.5 * o + 3 * st.get("say_smile", 0)
    up = 1.5 + 3.5 * st.get("say_smile", 0)
    h = 3.5 + 15 * o
    cv.drawPath(ellipse(*_P(c, s, mx, y + 1), 26 * s, 8 * s), fill(P["skin"], .95, blur=2.5 * s))
    m = skia.Path()
    m.moveTo(*_P(c, s, mx - w, y - up))
    m.cubicTo(*_P(c, s, mx - w * .4, y + 1), *_P(c, s, mx + w * .4, y + 1), *_P(c, s, mx + w, y - up))
    m.cubicTo(*_P(c, s, mx + w * .75, y + h), *_P(c, s, mx - w * .75, y + h), *_P(c, s, mx - w, y - up))
    m.close()
    cv.drawPath(m, fill(P["mouth"]))
    cv.save()
    cv.clipPath(m, doAntiAlias=True)
    cv.drawPath(ellipse(*_P(c, s, mx, y - 1.5), w * .82 * s, 4.6 * s), fill("#fbf8f2"))
    cv.drawPath(ellipse(*_P(c, s, mx, y + h * .85), w * .6 * s, h * .3 * s), fill("#d8686a"))
    cv.restore()
    cv.drawPath(m, stroke(P["lips"] if f else P["skin_sh"], (2.8 if f else 2.0) * s))


def _ray_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-58 + dx, -46), (-61, 6), (-50, 26), (50, 26), (61, 6), (58 + dx, -46), (dx, -98)], fill(P["hair_sh"]))


def _ray_front(cv, c, s, P, st):
    """a full head of hair, combed back: black in 1967, white now; thick brows"""
    _say(cv, c, s, P, st)
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -120, 0)
    up = 14 if st["yr"] == 0 else 0
    _sp(cv, c, s, [(-52 + dx * .4, 8), (-64 + dx * .5, -34), (-58 + dx * .8, -84), (-22 + dx, -108 - up), (24 + dx, -112 - up), (58 + dx * .8, -88), (65 + dx * .5, -36),
                   (52 + dx * .4, 8), (48 + dx * .5, -26), (42 + dx, -56), (10 + dx, -72 - up * .4), (-26 + dx, -66), (-44 + dx * .8, -44), (-47 + dx * .6, -22)], hp, .42)
    for k in range(5):
        p = skia.Path()
        p.moveTo(*_P(c, s, -34 + 17 * k + dx, -66 - up * .4))
        p.quadTo(*_P(c, s, -34 + 19 * k + dx, -92 - up), *_P(c, s, -14 + 15 * k + dx, -104 - up))
        cv.drawPath(p, stroke(P["hair_hi"] if st["yr"] == 0 else P["hair_sh"], 2.2 * s, a=.55))
    if st["yr"] == 2:
        DT._bushy_brows(cv, c, s, P, st)
        SN._lines(cv, c, s, P, st, amt=.9, female=False)
    if st.get("specs_up"):              # his glasses: on his head, the whole time
        with Xf(cv, *_P(c, s, dx, -74), s=s):
            for sd in (-1, 1):
                cv.drawPath(ellipse(sd * 27, 0, 22, 17), fill("#dff2ff", .55))
                cv.drawPath(ellipse(sd * 27, 0, 22, 17), stroke("#7a3a24", 5))
            cv.drawLine(-6, 0, 6, 0, stroke("#7a3a24", 5))


def _joan_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    if st["yr"] == 0:                   # a flip, and a short veil
        _sp(cv, c, s, [(-60 + dx, -84), (-104, 10), (-124, 170), (-60, 196), (60, 196), (124, 170), (104, 10), (60 + dx, -84), (dx, -118)], fill("#ffffff", .5))
        _sp(cv, c, s, [(-64 + dx, -50), (-76, 10), (-92, 56), (-70, 72), (-48, 56), (48, 56), (70, 72), (92, 56), (76, 10), (64 + dx, -50), (dx, -104)], fill(P["hair_sh"]))
        return
    _sp(cv, c, s, [(-64 + dx, -52), (-78, -8), (-74, 34), (-52, 50), (52, 50), (74, 34), (78, -8), (64 + dx, -52), (dx, -108)], fill(P["hair_sh"]))


def _joan_front(cv, c, s, P, st):
    """a soft white bob now; a sixties flip with a band of flowers in 1967"""
    _say(cv, c, s, P, st)
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -116, 40)
    y0 = st["yr"] == 0
    for sd in (-1, 1):
        _sp(cv, c, s, [(-14 + dx, -104), (sd * 38 + dx, -108), (sd * 70 + dx * .6, -66), (sd * 78 + dx * .4, -10), (sd * (90 if y0 else 74) + dx * .3, 46 if y0 else 34),
                       (sd * 56 + dx * .4, 42), (sd * 54 + dx * .5, -8), (sd * 42 + dx * .8, -44), (-14 + (10 if sd > 0 else -2) + dx, -72)], hp, .42)
        for k in range(3):
            p = skia.Path()
            p.moveTo(*_P(c, s, -14 + sd * (5 + 8 * k) + dx, -96))
            p.quadTo(*_P(c, s, sd * (44 + 8 * k) + dx, -76), *_P(c, s, sd * (58 + 5 * k) + dx * .5, 10))
            cv.drawPath(p, stroke(P["hair_sh"], 1.9 * s, a=.45))
        if not y0:
            cv.drawCircle(*_P(c, s, sd * 54 + dx * .3, 36), 5 * s, fill("#fff8ee"))
            cv.drawCircle(*_P(c, s, sd * 54 + dx * .3 - 1.4, 34.4), 1.8 * s, fill("#ffffff"))
    if y0:
        for i in range(7):
            a = math.radians(200 + 140 * i / 6)
            q = _P(c, s, 62 * math.cos(a) + dx, -34 + 66 * math.sin(a))
            for j in range(5):
                b = math.radians(72 * j)
                cv.drawCircle(q[0] + 5 * s * math.cos(b), q[1] + 5 * s * math.sin(b), 4.6 * s, fill("#ffffff" if i % 2 else "#f8b4c4"))
            cv.drawCircle(*q, 3.4 * s, fill("#f0c040"))
    else:
        SN._lines(cv, c, s, P, st, amt=.75)


def _finn_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    for i in range(12):
        a = math.radians(150 + 240 * i / 11)
        cv.drawCircle(*_P(c, s, 60 * math.cos(a) + dx, -36 + 60 * math.sin(a)), 24 * s, fill(P["hair_sh"]))


def _finn_front(cv, c, s, P, st):
    """curls"""
    _say(cv, c, s, P, st)
    dx = st.get("turn", 0.0) * 13
    for i in range(9):
        a = math.radians(196 + 148 * i / 8)
        q = _P(c, s, 52 * math.cos(a) + dx, -34 + 54 * math.sin(a))
        cv.drawCircle(*q, 23 * s, fill(P["hair"]))
        cv.drawArc(skia.Rect.MakeXYWH(q[0] - 12 * s, q[1] - 12 * s, 24 * s, 24 * s), 190 + 20 * i, 160, False, stroke(P["hair_hi"], 3 * s, a=.7))
    for i in range(5):
        cv.drawCircle(*_P(c, s, -40 + 20 * i + dx, -58 - 6 * (i % 2)), 17 * s, fill(P["hair"]))


Q.HAIR.update({"ray": (_ray_back, _ray_front), "joan": (_joan_back, _joan_front), "finn": (_finn_back, _finn_front)})


def label(cv, x, y, s, txt, rot=0.0, a=1.0, ks=None):
    """one of Joan's stickers.  ks: how visible every letter is"""
    if a <= 0:
        return
    f = R._font(HAND, 62)
    w = max(130, f.measureText(txt) + 56)
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-w / 2 + 4, -44 + 6, w, 92, 10), fill("#1a0c04", .3 * a, blur=6))
        cv.drawPath(rrect(-w / 2, -46, w, 92, 10), fill("#fffaf0", a))
        cv.drawPath(rrect(-w / 2, -46, w, 18, 6), fill("#d84a4a", a))
        xx = -f.measureText(txt) / 2
        for i, ch in enumerate(txt):
            cv.drawString(ch, xx, 32, f, fill(INK, a * (1 if ks is None else ks[i])))
            xx += f.measureText(ch)


def pal_top(st):
    return X.pal(st["who"], st.get("yr", 2), st.get("wear"))["top"]


def person(cv, x, y, s, st):
    """anybody, the face centred on (x, y).  On top of toon_crosswords.person: noarms, tag (the label on her dress), back"""
    st = dict(st)
    who = st["who"]
    if st.get("a", 1.0) < 1.0:
        if st["a"] <= 0:
            return
        cv.saveLayer(None, skia.Paint(Alphaf=st["a"]))
        person(cv, x, y, s, dict(st, a=1.0))
        cv.restore()
        return
    st.setdefault("blink", blink_curve(st.get("t", 0.0) + BLINK[who], 3.2))
    if st.get("mouth", 0) > 0:          # talking: the smile gives way to a real mouth
        st["say"], st["say_smile"] = max(.12, st["mouth"]), clamp(st.get("smile", 0))
        st["mouth"], st["smile"], st["grin"] = 0, .2, 0
    if not st.get("noarms") and "bot" not in st and not st.get("sit"):      # standing: the rest of them
        still = ((.5, 0), (.5, 0))
        if who == "joan":
            st["bot"] = 322
            st["over"] = lambda cv_: skirt(cv_, x, y + 340 * s, s, *still, y + 900 * s, pal_top(st), -1, "court", 0)
        else:
            trousers(cv, x, y + 410 * s, s * (1 if who == "ray" else .84), *still, y + 890 * s, "#6b5a4a" if who == "ray" else "#3f6a94", 1, "slipper", spread=52)
    keep = X.B._arms

    def extras(cv_, c, s_, P, st_, who_, dx, by, out):
        """what goes over the body and under the arms"""
        if who == "joan":
            if st_["yr"] == 2:          # a white collar
                for sd in (-1, 1):
                    _sp(cv_, c, s_, [(dx, 100 + by), (sd * 34 + dx, 84 + by), (sd * 62 + dx, 98 + by), (sd * 50 + dx, 128 + by), (sd * 18 + dx, 130 + by)], fill("#fff8ee"), .3)
                    cv_.drawPath(spline([_P(c, s_, *q) for q in ((dx, 100 + by), (sd * 18 + dx, 130 + by), (sd * 50 + dx, 128 + by), (sd * 62 + dx, 98 + by))], closed=False, tension=.3), stroke("#e4d4c0", 2.4 * s_))
            else:
                for i in range(7):
                    cv_.drawCircle(*_P(c, s_, -33 + 11 * i + dx, 96 + by + 9 * math.sin(math.pi * i / 6)), 4.2 * s_, fill("#fffdf6"))
        if who == "ray" and st_["yr"] == 0 and st_.get("wear") is None:     # a bow tie, and a flower
            q = _P(c, s_, dx, 104 + by)
            for sd in (-1, 1):
                cv_.drawPath(poly([q, (q[0] + sd * 24 * s_, q[1] - 13 * s_), (q[0] + sd * 24 * s_, q[1] + 13 * s_)]), fill("#16161c"))
            cv_.drawCircle(*q, 6 * s_, fill("#2c2c34"))
            cv_.drawCircle(*_P(c, s_, 66 + dx, 178), 10 * s_, fill("#e0455a"))
            cv_.drawCircle(*_P(c, s_, 66 + dx, 178), 5 * s_, fill("#f8a0a8"))
        if who == "ray" and st_["yr"] == 2 and not st_.get("wear"):
            for i in range(4):
                cv_.drawCircle(*_P(c, s_, 38 + dx, 214 + 54 * i), 6 * s_, fill("#d8b45a"))
        if st_.get("over"):
            st_["over"](cv_)
        if st_.get("tag"):
            with Xf(cv_, *_P(c, s_, 12 + dx, 178 + by), s=s_):
                label(cv_, 0, 0, .62, "Joan", rot=-6, a=st_["tag"])
        if not st_.get("noarms"):
            keep(cv_, c, s_, P, st_, who_, dx, by, out)
    X.B._arms = extras
    try:
        X.person(cv, x, y, s, st)
    finally:
        X.B._arms = keep


def arm(cv, x, y, s, who, sd, hd, yr=2, wear=None, turn=0.0, open_k=.2, rot=None, hand=True, ring=False):
    """one arm of somebody whose face is at (x, y): sd -1 screen left, 1 right; hd the hand, in body units"""
    from toon_cookies import _ik
    P = X.pal(who, yr, wear)
    c = (x, y)
    dx = turn * 10
    a = (sd * 100 * SS.CAST[who]["sw"] + dx, 152)
    e = _ik(a, hd, sd)
    p = skia.Path()
    p.moveTo(*_P(c, s, *a))
    p.lineTo(*_P(c, s, *e))
    p.lineTo(*_P(c, s, *hd))
    cv.drawPath(p, stroke(P["sleeve_sh"], 52 * s, cap="round"))
    cv.drawPath(p, stroke(P["sleeve"], 44 * s, cap="round"))
    if hand:
        r = rot if rot is not None else math.degrees(math.atan2(hd[0] - e[0], -(hd[1] - e[1])))
        PP.hand(cv, *_P(c, s, *hd), s * .95, r, P, open_k=open_k, flip=sd > 0, ring=ring)


# ================================================================= the dance
def waltz(b):
    """b in beats (three to a bar): where the feet are.  -> dict(a, b: (how far along, how high), body, rise).
    One bar forward: one foot, the other, close; one bar back."""
    q = b % 6

    def go(t0):
        k = ease_io(clamp((q - t0) / .8))
        return k, math.sin(math.pi * clamp((q - t0) / .8))
    k1, h1 = go(0)
    k2, h2 = go(1)
    k3, h3 = go(3)
    k4, h4 = go(4)
    tap1, tap2 = math.sin(math.pi * clamp((q - 2) / .7)), math.sin(math.pi * clamp((q - 5) / .7))
    fa = (k1 - k4, .5 * h1 + h4 + .45 * tap1)
    fb = (k2 - k3, h2 + .5 * h3 + .45 * tap2)
    return dict(a=fa, b=fb, body=(fa[0] + fb[0]) / 2, rise=math.sin(math.pi * ((q % 3) / 3)) ** 1.4)


def shoe(cv, x, y, s, kind, d=1, tilt=0.0):
    """from the side, the toe towards d; (x, y): the middle of the sole"""
    with Xf(cv, x, y, sx=d * s, sy=s, rot=tilt):
        if kind == "slipper":           # tartan
            p = spline([(-54, -6), (-56, -44), (-34, -58), (6, -52), (44, -38), (68, -20), (66, -4), (0, -2)], tension=.35)
            cv.drawPath(p, fill("#a8323a"))
            cv.save()
            cv.clipPath(p, doAntiAlias=True)
            for i in range(9):
                cv.drawLine(-70 + 18 * i, -70, -70 + 18 * i, 10, stroke("#24407e", 5, a=.75))
                cv.drawLine(-62 + 18 * i, -70, -62 + 18 * i, 10, stroke("#f0c850", 1.8, a=.9))
            for i in range(4):
                cv.drawLine(-80, -54 + 16 * i, 90, -54 + 16 * i, stroke("#24407e", 5, a=.6))
            cv.restore()
            cv.drawPath(spline([(-56, -44), (-34, -60), (-2, -54), (-8, -40), (-32, -44)], tension=.35), fill("#f4e8d4"))
            cv.drawPath(rrect(-58, -8, 128, 12, 6), fill("#5a3420"))
        elif kind == "black":
            cv.drawPath(spline([(-54, -4), (-54, -44), (-22, -52), (14, -36), (62, -26), (74, -10), (68, -2)], tension=.3), fill("#1c1a20"))
            cv.drawPath(spline([(10, -32), (52, -24), (62, -16)], closed=False, tension=.3), stroke("#7a7888", 4, a=.8))
            cv.drawPath(rrect(-56, -8, 130, 10, 4), fill("#0c0a0e"))
            cv.drawRect(skia.Rect.MakeXYWH(-56, -8, 34, 14), fill("#0c0a0e"))
        else:                           # a court shoe
            col = {"court": "#8e2f2a", "white": "#f4ece0"}[kind]
            cv.drawPath(spline([(-46, -34), (-44, -44), (-24, -40), (6, -20), (44, -28), (62, -14), (60, -2), (14, -4), (-20, -14)], tension=.35), fill(col))
            cv.drawPath(poly([(-46, -34), (-24, -18), (-32, 4), (-44, 4)]), fill(shade(col, .8)))
            cv.drawLine(-14, -40, 12, -34, stroke(shade(col, .8), 6))


def trousers(cv, x, y, s, fa, fb, floor, col, d, kind, spread=50, step=70):
    """from the waist (x, y) to his shoes.  fa, fb: waltz() feet; d: which way he faces"""
    cv.drawPath(rrect(x - 108 * s, y - 40 * s, 216 * s, 120 * s, 40 * s), fill(shade(col, .84)))
    for i, (k, h_) in enumerate((fb, fa)):
        sd = (1, -1)[i] * d
        fx = x + (sd * spread + d * (k - .5) * step) * s
        fy = floor - 34 * h_ * s - (0 if i else 15 * s)
        c_ = shade(col, .74 if i == 0 else .9)
        kx = (x + sd * 42 * s + fx) / 2 + d * 26 * h_ * s
        ky = (y + fy) / 2
        shoe(cv, fx + 12 * d * s, fy, s, kind, d, tilt=d * 16 * h_)
        p = skia.Path()
        p.moveTo(x + sd * 40 * s, y + 34 * s)
        p.quadTo(kx, ky, fx - 6 * d * s, fy - 62 * s)
        cv.drawPath(p, stroke(c_, 92 * s, cap="butt"))
        cv.drawLine(fx - 6 * d * s - 44 * s, fy - 60 * s, fx - 6 * d * s + 44 * s, fy - 60 * s, stroke(shade(c_, .8), 7 * s))


def skirt(cv, x, y, s, fa, fb, floor, col, d, kind, sway, gown=False, P=None, spread=38, step=70):
    """her dress below the waist, and her shoes.  d: which way she faces; she goes back where he goes forward"""
    P = P or X.pal("joan")
    for i, (k, h_) in enumerate((fb, fa)):
        sd = (1, -1)[i] * d
        fx = x + (sd * spread - d * (k - .5) * step) * s
        fy = floor - 34 * h_ * s - (0 if i else 13 * s)
        if not gown:
            cv.drawLine(x + sd * 34 * s, y + 300 * s, fx - 14 * d * s, fy - 32 * s, stroke(shade(P["skin_sh"], .96 if i else .86), 36 * s, cap="round"))
        shoe(cv, fx, fy, .92 * s, kind, d, tilt=d * 14 * h_)
    a = sway * 60
    bot = (floor - y) / s
    hem = bot - 26 if gown else 400
    wd = 236 if gown else 196
    p = spline([(x - 103 * s, y - 30 * s), (x + 103 * s, y - 30 * s), (x + (136 + a * .4) * s, y + hem * .5 * s), (x + (wd + a) * s, y + (hem - 26) * s), (x + (wd * .4 + a) * s, y + hem * s),
                (x + (-wd * .4 + a) * s, y + (hem + 2) * s), (x + (-wd + a) * s, y + (hem - 26) * s), (x + (-136 + a * .4) * s, y + hem * .5 * s)], tension=.3)
    cv.drawPath(p, fill(col, shader=lin((x - 200 * s, 0), (x + 200 * s, 0), [shade(col, .82), shade(col, 1.08), shade(col, .82)])))
    for i in range(5):
        cv.drawLine(x + (-60 + 30 * i) * s, y + 20 * s, x + (-132 + 66 * i + a) * s, y + (hem - 18) * s, stroke(shade(col, .74), 4.5 * s, a=.45))
    cv.drawPath(rrect(x - 105 * s, y - 46 * s, 210 * s, 26 * s, 12 * s), fill(shade(col, .72) if not gown else "#f0c4cc"))


def couple(cv, x, y, s, t, b, yr=2, flip=1.0, floor=None, ray=None, joan=None, tag=0.0, twirl=None, a=1.0):
    """the two of them in hold, his face at (x - 92 s, y).  b: beats; flip: 1..-1 a half turn; twirl 0..1: she goes round under his arm"""
    if a < 1:
        if a <= 0:
            return
        cv.saveLayer(None, skia.Paint(Alphaf=a))
    w = waltz(b)
    floor = floor or y + 880 * s
    f = math.copysign(max(.46, abs(flip)), flip)
    cv.drawPath(ellipse(x, floor + 6 * s, 270 * s * max(.5, abs(f)), 24 * s), fill("#1a0c04", .35, blur=12))
    cv.save()
    cv.translate(x, 0)
    cv.scale(f, 1)
    bx = (w["body"] - .5) * 62 * s
    ry = y - 16 * w["rise"] * s
    jy = ry + 26 * s
    rx, jx = bx - 116 * s, bx + 116 * s
    if twirl is not None:
        jx += 40 * s
        rx -= 24 * s
    col = "#23232c" if yr == 0 else "#6b5a4a"
    dress = X.pal("joan", yr)["top"]
    sway = .7 * math.sin(math.pi * b / 3) + (0 if twirl is None else .5 * math.sin(2 * math.pi * twirl))
    js_ = s * .97

    def lower(cv_, sw=sway):
        skirt(cv_, jx, jy + 330 * s, js_, w["a"], w["b"], floor + 10 * s, dress, -1, "white" if yr == 0 else "court", sw, gown=yr == 0)
    rs = dict(dict(who="ray", yr=yr, t=t, noarms=1, turn=.62, look=.85, lookv=.15, smile=.95, tilt=5, bot=430), **(ray or {}))
    js = dict(dict(who="joan", yr=yr, t=t, noarms=1, turn=-.62, look=-.85, lookv=-.25, smile=.95, tilt=-6, bot=322, tag=tag, blush=.5, over=lower), **(joan or {}))
    trousers(cv, rx, ry + 410 * s, s, w["a"], w["b"], floor, col, 1, "black" if yr == 0 else "slipper")
    if twirl is None:
        arm(cv, rx, ry, s, "ray", 1, (190, 300), yr, hand=False)
    person(cv, rx, ry, s, rs)
    if twirl is None:
        person(cv, jx, jy, js_, js)
        cv.save()                       # his hand on her back: the fingers come round her waist
        cv.clipRect(skia.Rect.MakeLTRB(-9999, -9999, jx + 95 * s, 9999))
        PP.hand(cv, jx + 124 * s, jy + 262 * s, s * .9, -94, X.pal("ray", yr), open_k=.15, flip=True)
        cv.restore()
        arm(cv, jx, jy, js_, "joan", -1, (-146, 132), yr, open_k=.15, rot=-64)
        arm(cv, rx, ry, s, "ray", -1, (104, 268), yr, open_k=.1, rot=52)
        arm(cv, jx, jy, js_, "joan", 1, (-92, 240), yr, open_k=.1, rot=-58, ring=True)
    else:                               # round she goes
        k = math.cos(2 * math.pi * twirl)
        kk = math.copysign(max(.36, abs(k)), k)
        top = (jx + 6 * s, jy - 196 * s)
        cv.save()
        cv.translate(jx, 0)
        cv.scale(kk, 1)
        cv.translate(-jx, 0)
        person(cv, jx, jy, js_, dict(js, turn=0, look=0, eyes_closed=1, tilt=0, grin=.6, noarms=1, tag=0))
        if k < 0:                       # the back of her head
            P = X.pal("joan", yr)
            c = (jx, jy)
            _sp(cv, c, js_, [(-66, -50), (-80, -4), (-76, 40), (-50, 60), (50, 60), (76, 40), (80, -4), (66, -50), (0, -110)], _hair_fill(c, s, P, -110, 60))
        cv.restore()
        arm(cv, jx, jy, js_, "joan", -1, (-160 - 20 * math.sin(6.28 * twirl), 300), yr, open_k=.6)
        arm(cv, rx, ry, s, "ray", -1, (-120, 380), yr, open_k=.2)
        arm(cv, jx, jy, js_, "joan", 1, (10, -176), yr, open_k=.1, rot=0)
        arm(cv, rx, ry, s, "ray", 1, ((top[0] - rx) / s - 14, (top[1] - ry) / s + 6), yr, open_k=.1, rot=30)
    cv.restore()
    if a < 1:
        cv.restore()


def broom(cv, x, y, s, rot=0.0):
    """his first partner: a hat, a scarf, no complaints"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-13, -90, 26, 820, 10), fill("#c8935a"))
        cv.drawPath(poly([(-46, 716), (46, 716), (104, 900), (-104, 900)]), fill("#e8c060", shader=lin((-100, 0), (100, 0), ["#c89a3c", "#f0d078", "#c89a3c"])))
        for i in range(9):
            cv.drawLine(-38 + 9.5 * i, 730, -92 + 23 * i, 896, stroke("#a87a2c", 4, a=.7))
        cv.drawPath(rrect(-50, 700, 100, 34, 8), fill("#c8453c"))
        cv.drawPath(spline([(-62, 60), (0, 84), (62, 60), (56, 104), (0, 122), (-56, 104)], tension=.4), fill("#e8708a"))
        cv.drawPath(spline([(14, 96), (52, 104), (74, 220), (34, 226)], tension=.3), fill("#d85a76"))
        cv.drawPath(ellipse(0, -84, 132, 26), fill("#f4e0a8"))
        cv.drawPath(spline([(-70, -88), (-62, -160), (0, -180), (62, -160), (70, -88)], tension=.35), fill("#f8e8b8"))
        cv.drawPath(spline([(-71, -92), (-68, -118), (0, -108), (68, -118), (71, -92), (0, -80)], tension=.3), fill("#e8708a"))
        for sd in (-1, 1):
            cv.drawCircle(sd * 6, -20, 0, fill("#000"))


# ================================================================= props
def record(cv, x, y, r, ang=0.0, col="#c8392f"):
    """the record, from above.  The label: "For Joan / our song / 13 May 1967\""""
    cv.drawCircle(x + r * .02, y + r * .04, r * 1.02, fill("#000000", .4, blur=r * .05))
    cv.drawCircle(x, y, r, fill("#17151a"))
    for i in range(16):
        cv.drawCircle(x, y, r * (.96 - .036 * i), stroke("#34313a" if i % 4 else "#4a4654", r * .006))
    for k in (0, 180):
        cv.save()
        cv.rotate(-38 + k, x, y)
        p = skia.Path()
        p.moveTo(x, y)
        p.arcTo(skia.Rect.MakeXYWH(x - r * .97, y - r * .97, r * 1.94, r * 1.94), -13, 26, False)
        p.close()
        cv.drawPath(p, fill("#ffffff", .13, blur=r * .02))
        cv.restore()
    with Xf(cv, x, y, s=r / 400, rot=ang):
        cv.drawCircle(0, 0, 148, fill(col))
        cv.drawCircle(0, 0, 136, stroke("#f4d8a0", 4))
        text(cv, "For Joan", 0, -48, HAND, 62, "#fff4dc")
        text(cv, "Our Song", 0, 72, F_XBOLD, 38, "#f8d890")
        text(cv, "13 May 1967", 0, 108, F_BOLD, 24, "#f4e4c0")
        cv.drawCircle(0, 0, 13, fill("#e8e4dc"))
        cv.drawCircle(0, 0, 6, fill("#3a3a40"))


def deck(cv, t, x=500, y=980, r=440, arm_k=1.0, ang=0.0, lift=0.0):
    """the record player from above.  arm_k 0: at rest .. 1: on the first groove .. 2: at the end; lift: the needle in the air"""
    cv.drawRect(skia.Rect.MakeLTRB(-1500, -1500, 2600, 3600), fill("#a8703f"))
    cv.drawPath(rrect(-60, 380, 1230, 1240, 46), fill("#1a0c04", .45, blur=24))
    cv.drawPath(rrect(-70, 356, 1230, 1240, 46), fill("#c8463c", shader=lin((0, 356), (0, 1600), ["#d85a4c", "#a8342c"])))
    cv.drawPath(rrect(-40, 386, 1170, 1180, 34), fill("#f2e4c8"))
    cv.drawCircle(x, y, r * 1.06, fill("#c8c0b0"))
    cv.drawCircle(x, y, r * 1.03, fill("#3a3638"))
    record(cv, x, y, r, ang)
    for i in range(2):
        cv.drawCircle(990, 1440 - 130 * i, 42, fill("#d8b45a", shader=rad((978, 1428 - 130 * i), 60, ["#fff0c0", "#d8b45a", "#8a6a24"])))
    px, py = 1010, 540
    a = lerp(4, 24, clamp(arm_k)) + 17 * clamp(arm_k - 1)
    for (dx_, dy_, cc, al, w_) in ((14 + 26 * lift, 20 + 34 * lift, "#000000", .35, 24), (0, -10 * lift, "#d8d4d0", 1, 20)):
        with Xf(cv, px + dx_, py + dy_, rot=a, s=1 + .04 * lift):
            cv.drawLine(0, -90, 0, 560, stroke(cc, w_, a=al, cap="round"))
            cv.drawPath(poly([(-26, 540), (26, 540), (34, 650), (-14, 660)]), fill("#2a2830" if al == 1 else cc, al))
            if al == 1:
                cv.drawLine(-4, -80, -4, 540, stroke("#ffffff", 5, a=.7))
                cv.drawPath(rrect(-34, -130, 68, 70, 14), fill("#8a8480"))
    cv.drawCircle(px, py, 62, fill("#b8b0a4"))
    cv.drawCircle(px, py, 40, fill("#e8e4dc"))


def player(cv, x, y, s, t, on=0.0):
    """the record player on its cabinet, from the front, (x, y) the floor"""
    with Xf(cv, x, y, s=s):
        for sd in (-1, 1):
            cv.drawPath(poly([(sd * 176, -70), (sd * 200, -70), (sd * 214, 0), (sd * 200, 0)]), fill("#6a4426"))
        cv.drawPath(rrect(-230, -330, 460, 268, 14), fill("#b0733e", shader=lin((0, -330), (0, -60), ["#c4854c", "#965c2c"])))
        for i in range(9):              # records
            cv.drawRect(skia.Rect.MakeXYWH(-206 + 22 * i, -288 + 6 * (i % 3), 18, 214 - 6 * (i % 3)), fill(("#c8453c", "#e8b84a", "#3f7a86", "#f0e4cc", "#6a4a7a")[i % 5]))
        cv.drawPath(rrect(6, -300, 208, 220, 8), fill("#8a5530"))
        cv.drawPath(rrect(22, -284, 176, 188, 6), fill("#d8b888"))
        for i in range(8):
            cv.drawLine(30, -274 + 24 * i, 190, -274 + 24 * i, stroke("#a8845a", 3, a=.7))
        cv.drawPath(rrect(-150, -412, 300, 84, 14), fill("#c8463c"))
        cv.drawPath(rrect(-150, -412, 300, 20, 8), fill("#f2e4c8"))
        cv.drawPath(ellipse(-20, -418, 112, 13), fill("#17151a"))
        cv.drawPath(ellipse(-20, -420, 38, 5), fill("#e8b84a"))
        cv.drawLine(116, -420, 40, -430, stroke("#d8d4d0", 8, cap="round"))
        cv.drawPath(poly([(-150, -412), (150, -412), (170, -640), (-130, -640)]), fill("#c8463c", .95))
        cv.drawPath(poly([(-134, -426), (138, -426), (154, -624), (-116, -624)]), fill("#f2e4c8"))
        for i in range(2):
            cv.drawCircle(60 + 46 * i, -366, 13, fill("#d8b45a"))
    if on:
        notes(cv, x + 20 * s, y - 470 * s, t, a=on)


def armchair(cv, x, y, s, front=False):
    """his chair, mustard; front: only the arms, over whoever sits in it"""
    m = "#d8a03a"
    with Xf(cv, x, y, s=s):
        if not front:
            cv.drawPath(ellipse(0, 6, 330, 30), fill("#1a0c04", .35, blur=12))
            cv.drawPath(spline([(-220, -120), (-236, -560), (-170, -690), (0, -720), (170, -690), (236, -560), (220, -120)], tension=.3), fill(m, shader=lin(
                (0, -720), (0, -100), [shade(m, 1.12), m, shade(m, .78)])))
            for i in range(3):
                for j in range(2):
                    cv.drawCircle(-90 + 90 * i, -560 + 130 * j, 8, fill(shade(m, .62)))
            cv.drawPath(rrect(-216, -270, 432, 130, 40), fill(shade(m, 1.05)))
            return
        for sd in (-1, 1):
            cv.drawPath(rrect(sd * 246 - 62, -380, 124, 350, 52), fill(m, shader=lin((0, -380), (0, -30), [shade(m, 1.14), m, shade(m, .76)])))
            cv.drawPath(rrect(sd * 200 - 14, -34, 28, 40, 6), fill("#6a4426"))
        cv.drawPath(rrect(-190, -160, 380, 130, 20), fill(shade(m, .84)))


def floor_lamp(cv, x, y, s, on=1.0):
    with Xf(cv, x, y, s=s):
        cv.drawPath(ellipse(0, 0, 74, 14), fill("#8a6a2c"))
        cv.drawLine(0, 0, 0, -760, stroke("#b8923c", 12))
        if on:
            cv.drawCircle(0, -780, 420, fill("#ffd890", .3 * on, blur=90))
        cv.drawPath(poly([(-70, -930), (70, -930), (130, -740), (-130, -740)]), fill("#f8dc9a" if on else "#e8d0a0", shader=lin((-130, 0), (130, 0), ["#e8b860", "#fff0c4", "#e8b860"] if on else ["#c8a878", "#e8d4ac", "#c8a878"])))


def photo67(cv, x, y, s):
    """the wedding photo on the wall: the same hold as today"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-124, -158, 252, 328, 8), fill("#1a0c04", .35, blur=9))
        cv.drawPath(rrect(-126, -164, 252, 328, 8), fill("#b8863c"))
        cv.drawPath(rrect(-112, -150, 224, 300, 4), fill("#fff8ea"))
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(-96, -134, 96, 134))
        cv.drawRect(skia.Rect.MakeLTRB(-96, -134, 96, 134), fill("#c89a6a"))
        for i in range(6):
            cv.drawCircle(-90 + 36 * i, -112 + 9 * math.sin(i * 1.3), 6, fill("#fff0b8"))
        couple(cv, 0, -44, .27, .0, 1.4, yr=0, ray=dict(blink=0), joan=dict(blink=0))
        cv.drawRect(skia.Rect.MakeLTRB(-96, -134, 96, 134), fill("#c88a3a", .3))
        cv.restore()


def string_lights(cv, t, a, y=150):
    if a <= 0:
        return
    for j in range(3):
        p = skia.Path()
        pts = []
        for i in range(41):
            x = -700 + 62 * i
            yy = y + 130 * j + 90 * math.sin((i + 5 * j) / 41 * math.pi * 5) ** 2
            pts.append((x, yy))
            p.moveTo(x, yy) if i == 0 else p.lineTo(x, yy)
        cv.drawPath(p, stroke("#3a2a2a", 4, a=.8 * a))
        for i, (x, yy) in enumerate(pts):
            if i % 2 == j % 2:
                g = .7 + .3 * math.sin(t * 2.2 + i * 1.7 + j)
                cv.drawCircle(x, yy + 14, 40, fill("#ffd070", .4 * a * g, blur=18))
                cv.drawCircle(x, yy + 14, 10, fill("#fff4cc", a))


# ================================================================= places
def bg_room(cv, t, st):
    """the living room.  season, tod (day / eve), labels, lamp, lights (0..1: the lights of 1967), chair, on (the record is playing)"""
    eve = st.get("tod") == "eve"
    wall = "#4d7674" if eve else "#6f9c98"
    cv.drawRect(skia.Rect.MakeLTRB(-1700, -1400, 2800, 1160), fill(wall, shader=lin((0, -400), (0, 1160), [shade(wall, .9), wall, shade(wall, 1.1)])))
    for i in range(-12, 22):
        cv.drawLine(130 * i, -1400, 130 * i, 1160, stroke(shade(wall, 1.12), 26, a=.35))
    _window(cv, (360, 330, 780, 830), t, st.get("season", "dusk" if eve else "summer"), None)
    for sd in (-1, 1):                  # plain curtains
        xe = 570 + sd * 300
        cv.drawPath(spline([(xe, 270), (xe - sd * 130, 270), (xe - sd * 92, 560), (xe - sd * 26, 880), (xe + sd * 26, 880), (xe + sd * 18, 270)], tension=.2),
                    fill("#c8604c", shader=lin((xe - 130, 0), (xe + 130, 0), ["#a84a3c", "#e0806a", "#a84a3c"])))
    cv.drawPath(rrect(230, 252, 680, 20, 10), fill("#b8923c"))
    photo67(cv, 118, 560, .9)
    cv.drawRect(skia.Rect.MakeLTRB(-1700, 1000, 2800, 1026), fill("#fbf2de"))
    cv.drawRect(skia.Rect.MakeLTRB(-1700, 1026, 2800, 1300), fill("#e8dcc2" if not eve else "#c8b898"))
    for i in range(-10, 18):
        cv.drawPath(rrect(170 * i, 1050, 142, 220, 8), stroke("#c8b896", 6))
    cv.drawRect(skia.Rect.MakeLTRB(-1700, 1290, 2800, 1322), fill("#fbf2de"))
    cv.drawRect(skia.Rect.MakeLTRB(-1700, 1322, 2800, 3300), fill("#a86c3c", shader=lin((0, 1322), (0, 2100), ["#8a5430", "#b87a46"])))
    for i in range(-12, 26):
        cv.drawLine(540 + (i * 120 - 540), 1322, 540 + (i * 120 - 540) * 2.3, 2400, stroke("#6a3e20", 3, a=.5))
    cv.drawPath(ellipse(540, 1640, 700, 170), fill("#a8343a"))
    cv.drawPath(ellipse(540, 1640, 650, 150), stroke("#f0c878", 10))
    cv.drawPath(ellipse(540, 1640, 560, 122), stroke("#f0c878", 4))
    player(cv, 950, 1420, .92, t, on=st.get("on", 0))
    if not st.get("nolamp"):
        floor_lamp(cv, 316, 1400, .86, on=1.0 if eve else 0)
    if st.get("chair"):
        armchair(cv, 190, 1560, .8)
        armchair(cv, 190, 1560, .8, front=True)
    if st.get("labels"):
        label(cv, 960, 1130, .8, "music", 4)
        label(cv, 570, 905, .62, "window", -2)
        label(cv, 316, 700, .6, "lamp", 5)
    li = st.get("lights", 0.0)
    if li:
        cv.drawRect(skia.Rect.MakeLTRB(-1700, -1400, 2800, 3300), fill("#241038", .5 * li))
        for i in range(3):
            cv.drawPath(poly([(200 + 340 * i, -300), (300 + 340 * i, -300), (700 + 260 * (i - 1), 1900), (100 + 260 * (i - 1), 1900)]), fill("#ffd890", .12 * li, blur=40))
        string_lights(cv, t, li)
    elif not eve:
        cv.drawPath(poly([(380, 340), (770, 340), (520, 1900), (-60, 1900)]), fill("#fff0c0", .16, blur=26))


def bg_hall(cv, t, st):
    """the hall, 13 May 1967"""
    cv.drawRect(skia.Rect.MakeLTRB(-1700, -1400, 2800, 1300), fill("#6a3a5a", shader=lin((0, -200), (0, 1300), ["#3c2042", "#7a4460", "#a86a5c"])))
    for i in range(-8, 16):             # the stage curtain
        x = 180 * i
        cv.drawPath(spline([(x, 240), (x + 180, 240), (x + 170, 1190), (x + 10, 1190)], tension=.1), fill("#a83a4c", shader=lin((x, 0), (x + 180, 0), ["#6e2030", "#b8485a", "#6e2030"])))
    if not st.get("nobanner"):
        cv.drawPath(rrect(120, 330, 840, 170, 20), fill("#fff4dc"))
        text(cv, "Ray & Joan", 540, 446, HAND, 116, "#a83a4c")
    for sd in (-1, 1):
        for i in range(3):
            x, y = 540 + sd * (440 + 74 * i), 700 + 74 * (i % 2) + 8 * math.sin(t * 1.4 + i)
            cv.drawLine(x, y + 60, 540 + sd * 520, 1180, stroke("#e8d8b0", 3))
            cv.drawPath(ellipse(x, y, 54, 66), fill(("#f0b0c0", "#fff0d0", "#e8708a")[i]))
            cv.drawPath(ellipse(x - 18, y - 24, 12, 18), fill("#ffffff", .5))
    cv.drawRect(skia.Rect.MakeLTRB(-1700, 1180, 2800, 1240), fill("#5a2c22"))
    cv.drawRect(skia.Rect.MakeLTRB(-1700, 1240, 2800, 3300), fill("#b8703a", shader=lin((0, 1240), (0, 2000), ["#8a4c28", "#d08a4c"])))
    for i in range(-12, 26):
        cv.drawLine(540 + (i * 120 - 540), 1240, 540 + (i * 120 - 540) * 2.3, 2400, stroke("#6e3a1c", 3, a=.5))
    for i in range(2):
        cv.drawPath(poly([(100 + 780 * i, -300), (200 + 780 * i, -300), (940 - 200 * i, 1900), (240 - 200 * i, 1900)]), fill("#ffe0a0", .13, blur=40))
    string_lights(cv, t, 1.0, y=60)


def bg_plain(cv, t, st):
    cv.drawRect(skia.Rect.MakeLTRB(-1700, -1400, 2800, 3300), fill(st.get("col", "#6f9c98")))


def bg_rug(cv, t, st):
    """straight down: the edge of the red rug"""
    cv.drawRect(skia.Rect.MakeLTRB(-1700, -1400, 2800, 3300), fill("#a86c3c"))
    for i in range(-10, 24):
        cv.drawLine(150 * i, -1400, 150 * i, 3300, stroke("#6a3e20", 5, a=.5))
    cv.drawCircle(540, 2050, 1160, fill("#a8343a"))
    for r, w_ in ((1090, 22), (1030, 7), (900, 10)):
        cv.drawCircle(540, 2050, r, stroke("#f0c878", w_))
    li = st.get("lights", 0)
    cv.drawRect(skia.Rect.MakeLTRB(-1700, -1400, 2800, 3300), fill("#241038", .4 * li))
    cv.drawCircle(540, 1100, 620, fill("#ffd890", .3 * li, blur=120))


BGS.update({"room": bg_room, "hall": bg_hall, "plain": bg_plain, "rug": bg_rug})


def fridge(cv, t, k=1.0):
    """his keys, between the milk and the eggs"""
    cv.drawRect(skia.Rect.MakeLTRB(-1200, -1200, 2400, 3200), fill("#dfeaf0", shader=lin((0, 100), (0, 1900), ["#f4fbff", "#cfe0ea"])))
    for y in (700, 1260, 1800):
        cv.drawRect(skia.Rect.MakeLTRB(-1200, y, 2400, y + 22), fill("#a8c4d4"))
        cv.drawRect(skia.Rect.MakeLTRB(-1200, y - 6, 2400, y), fill("#ffffff"))
    for (x, h_, c1, tx) in ((130, 380, "#ffffff", "MILK"), (900, 330, "#f0a04a", "JUICE")):
        cv.drawPath(rrect(x - 92, 1258 - h_, 184, h_, 14), fill(c1, shader=lin((x - 92, 0), (x + 92, 0), [c1, shade(c1, .86)])))
        cv.drawPath(poly([(x - 92, 1262 - h_), (x + 92, 1262 - h_), (x + 50, 1200 - h_), (x - 50, 1200 - h_)]), fill(shade(c1, .9)))
        cv.drawRect(skia.Rect.MakeLTRB(x - 92, 1120, x + 92, 1190), fill("#4a86b8" if tx == "MILK" else "#ffffff"))
        text(cv, tx, x, 1172, F_XBOLD, 46, "#ffffff" if tx == "MILK" else "#e07a24")
    for i in range(6):
        cv.drawPath(ellipse(180 + 130 * i, 650, 52, 62), fill("#f4d8b8" if i % 2 else "#fbeada"))
    cv.drawPath(rrect(110, 660, 780, 44, 10), fill("#8aa0b0"))
    for (x, r, c_) in ((210, 74, "#d84a3a"), (352, 66, "#e05a44"), (560, 104, "#8ab85a"), (760, 62, "#f0b43c"), (886, 70, "#d84a3a")):
        cv.drawCircle(x, 1800 - r, r, fill(c_, shader=rad((x - r * .4, 1800 - 1.5 * r), 1.7 * r, [shade(c_, 1.25), c_, shade(c_, .75)])))
    cv.drawPath(ellipse(520, 1246, 214, 30), fill("#ffffff"))
    cv.drawPath(ellipse(520, 1240, 170, 20), fill("#dce8ee"))
    cv.drawPath(rrect(440, 1130, 170, 104, 12), fill("#f8dc74"))                     # butter
    with Xf(cv, 566, 1106, rot=6 * math.sin(t * 9) * math.exp(-2 * k)):              # and his keys
        cv.drawCircle(0, 0, 54, stroke("#c8ccd4", 13))
        for i, (a, c_) in enumerate(((-34, "#d8b45a"), (4, "#b8bcc4"), (38, "#d8b45a"))):
            with Xf(cv, 0, 0, rot=a):
                cv.drawCircle(0, 92, 34, fill(c_))
                cv.drawCircle(0, 84, 12, fill("#dce8ee"))
                cv.drawRect(skia.Rect.MakeXYWH(-9, 116, 18, 92), fill(c_))
                for j in range(3):
                    cv.drawRect(skia.Rect.MakeXYWH(9, 142 + 22 * j, 13, 11), fill(c_))
        cv.drawPath(rrect(-104, -70, 72, 110, 14), fill("#a8323a"))
        text(cv, "RAY", -68, 0, F_XBOLD, 30, "#fff4dc")


def calendar(cv, t, k):
    """a page a day.  The page he can't make sense of: 13 May"""
    cv.drawRect(skia.Rect.MakeLTRB(-1200, -1200, 2400, 3200), fill("#6f9c98"))
    for i in range(-8, 18):
        cv.drawLine(130 * i, -1200, 130 * i, 3200, stroke("#7fb0ac", 26, a=.35))
    cv.drawPath(rrect(196, 480, 700, 900, 20), fill("#1a0c04", .35, blur=18))
    cv.drawPath(rrect(190, 460, 700, 900, 20), fill("#fffaf0"))
    cv.drawPath(rrect(190, 460, 700, 190, 20), fill("#d84a4a"))
    text(cv, "MAY", 540, 598, F_XBOLD, 130, "#ffffff")
    w = 9 * math.sin(t * 5)
    text(cv, "13", 540 + w, 1070, F_XBOLD, 400, "#2c2830")
    text(cv, "TUESDAY", 540 - w, 1250, F_XBOLD, 104, "#8a8480")
    for i in range(5):
        a = clamp(k * 5 - i)
        if a > 0:
            x, y = ((250, 860), (850, 780), (280, 1240), (830, 1180), (560, 740))[i]
            with Xf(cv, x, y, s=ease_out(a), rot=(-16, 14, 10, -12, 6)[i]):
                text(cv, "?", 0, 40, F_XBOLD, (190, 230, 170, 210, 120)[i], "#e0a02c")


def door(cv, t, k):
    cv.drawRect(skia.Rect.MakeLTRB(-1200, -1200, 2400, 3200), fill("#6f9c98"))
    cv.drawRect(skia.Rect.MakeLTRB(130, 200, 950, 2400), fill("#fbf2de"))
    cv.drawRect(skia.Rect.MakeLTRB(180, 250, 900, 2400), fill("#b8743e", shader=lin((180, 0), (900, 0), ["#9a5c2e", "#c8864c"])))
    for y0, y1 in ((330, 800), (1180, 1800)):
        cv.drawPath(rrect(270, y0, 540, y1 - y0, 14), stroke("#8a5028", 14))
    cv.drawCircle(820, 1070, 44, fill("#d8b45a", shader=rad((806, 1056), 60, ["#fff0c0", "#d8b45a", "#8a6a24"])))
    label(cv, 540, 985, 2.1 * lerp(1.5, 1, ease_out(k)), "door", -4, a=clamp(k * 3))


def cup(cv, t, k):
    cv.drawRect(skia.Rect.MakeLTRB(-1200, -1200, 2400, 1300), fill("#e8dcc2"))
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 1300, 2400, 3200), fill("#b07842", shader=lin((0, 1300), (0, 1900), ["#c48a50", "#96602e"])))
    with Xf(cv, 520, 1420, s=4.2):
        cv.drawPath(ellipse(4, 3, 80, 13), fill("#1a0c04", .32, blur=7))
        h_ = skia.Path()
        h_.moveTo(56, -118)
        h_.cubicTo(120, -126, 120, -30, 54, -34)
        cv.drawPath(h_, stroke("#c8a040", 20, cap="round"))
        cv.drawPath(spline([(-64, -146), (-62, -20), (-48, 0), (48, 0), (62, -20), (64, -146)], tension=.2), fill("#e8c05a", shader=lin((-64, 0), (64, 0), ["#c89a3a", "#f4d47a", "#c89a3a"])))
        cv.drawPath(ellipse(0, -146, 64, 14), fill("#f8e09a"))
        cv.drawPath(ellipse(0, -145, 57, 11), fill("#9a5a2a"))
    label(cv, 520, 1130, 1.9 * lerp(1.5, 1, ease_out(k)), "cup", 4, a=clamp(k * 3))


def crate(cv, x, y, s):
    """the box from the attic, full of records"""
    with Xf(cv, x, y, s=s):
        for i in range(9):
            with Xf(cv, -190 + 46 * i, 0, rot=-6 + 2 * (i % 4)):
                cv.drawPath(rrect(-20, -330 - 14 * (i % 3), 40, 330, 4), fill(("#c8453c", "#e8b84a", "#3f7a86", "#f0e4cc", "#6a4a7a")[i % 5]))
        cv.drawPath(poly([(-270, -230), (270, -230), (240, 60), (-240, 60)]), fill("#c89a60", shader=lin((0, -230), (0, 60), ["#d8aa70", "#a87a44"])))
        cv.drawPath(poly([(-270, -230), (-330, -170), (-300, -150), (-250, -190)]), fill("#b88a54"))
        cv.drawPath(poly([(270, -230), (330, -170), (300, -150), (250, -190)]), fill("#b88a54"))
        text(cv, "ATTIC", 0, -60, F_XBOLD, 64, "#8a5a2c")


def sleeve(cv, x, y, s, rot=0.0, out=0.0):
    """the record in its paper sleeve"""
    with Xf(cv, x, y, s=s, rot=rot):
        if out:
            with Xf(cv, 0, -150 * out, s=.42):
                record(cv, 0, 0, 400)
        cv.drawPath(rrect(-180, -180, 360, 360, 6), fill("#1a0c04", .3, blur=8))
        cv.drawPath(rrect(-184, -186, 368, 368, 6), fill("#ecd9b0"))
        cv.drawPath(rrect(-184, -186, 368, 368, 6), stroke("#c8a870", 5))
        cv.drawCircle(0, 0, 74, fill("#c8392f"))
        text(cv, "For Joan", 0, 10, HAND, 34, "#fff4dc")


def dust(cv, x, y, t, a=1.0, n=26):
    for i in range(n):
        u = (t * .4 + hash01(i, 3)) % 1
        cv.drawCircle(x + 420 * (hash01(i, 5) - .5) + 30 * math.sin(t * 2 + i), y - 260 * u, 3 + 4 * hash01(i, 7), fill("#fff4d0", .7 * a * math.sin(math.pi * u)))
