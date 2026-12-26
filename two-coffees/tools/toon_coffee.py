"""People, the cafe and the props for "The Two Coffees" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands and finishing pass).  New here:

  people    Frank and Dot (now, and in 1971), Nico the barista, Elena with the
            yellow beret, and the morning rush, seen from behind
  the cafe  render_cafe(): the room with its big window, or the back bar behind
            the counter; morning, night, or 1971
  props     cup() from the side (steam, foam, a heart, lipstick), cup_top() from
            above, tables, chairs, the till receipt, the photo on the wall
"""
import math
import os
import sys

import cv2
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "matchmaker-dog", "tools"))

import toon_dogs as D  # noqa: E402  (puts the other films' tools on the path)
import toon_date as DT  # noqa: E402
import toon_snow as SN  # noqa: E402
from toon_dogs import (B, C, K, L, PP, Q, R, SS, WD, W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out,  # noqa
                       ellipse, fill, hash01, lerp, lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth,
                       spline, stroke, to_bgr_float, to_bgra_float, _P, _mk, _sp, _hair_fill, text, F_XBOLD, F_BOLD,
                       HAND, YELLOW, CORAL, MINT, heart, wall_clock, house, puff)

RED = "#c8323a"                         # his tie, her scarf, her lipstick
WOOD, WOOD_DK = "#a8703f", "#6e4526"
TEAL, CREAM = "#2f6f6c", "#f3e4c8"
CAFE = "The Copper Spoon"

# ================================================================= people
FRANK = _mk(C.BOY, skin="#edbf98", skin_sh="#cf9a74", skin_dk="#a87350", blush="#e08468", hair="#f0eee9", hair_hi="#ffffff",
            hair_sh="#b9b4ac", brow="#e4e0d8", lash="#4a3a30", iris_top="#20324a", iris_bot="#5f8ab0", lips="#c27a68",
            mouth="#4a1c1c", inner="#f6f2ea", top="#6b5340", kind="crew",
            suit="#7a5c42", suit_sh="#553d2a", suit_hi="#96755a", shirt="#fbf6ea", shirt_sh="#dcd2bf", tie=RED, tie_sh="#8e1f28",
            tie_hi="#e0525a")
DOT = _mk(C.MAYA, skin="#a8714a", skin_sh="#875636", skin_dk="#643c22", blush="#c85a44", hair="#e6e4e2", hair_hi="#ffffff",
          hair_sh="#a8a4a4", brow="#8a807c", lash="#20140e", iris_top="#2a160c", iris_bot="#7a4a26", lips=RED,
          mouth="#4a1418", inner="#f2efe8", top="#2f7f86", kind="crew")
NICO = _mk(C.BOY, skin="#e2a878", skin_sh="#c1855a", skin_dk="#96603c", blush="#dc7a5c", hair="#4a2c1c", hair_hi="#8a5a3a",
           hair_sh="#2c180e", brow="#3a2216", lash="#1c100a", iris_top="#2a3a1c", iris_bot="#7a9448", lips="#b8665a",
           mouth="#421a1a", inner="#f2efe8", top="#e8b04a", kind="tee")
ELENA = _mk(C.MAYA, skin="#f6d6bc", skin_sh="#dcae92", skin_dk="#bc8a6e", blush="#ee8a80", hair="#221c28", hair_hi="#5a4c66",
            hair_sh="#120e16", brow="#2a2230", lash="#14101a", iris_top="#2a1c14", iris_bot="#7a5234", lips="#cc5a5e",
            mouth="#4a1820", inner="#f2efe8", top="#6a8a5a", kind="crew")
SS.CAST.update({"frank": dict(P=FRANK, female=False, sw=1.06), "dot": dict(P=DOT, female=True, sw=0.98),
                "nico": dict(P=NICO, female=False, sw=1.0), "elena": dict(P=ELENA, female=True, sw=0.9)})
OUTFITS = {
    "suit": dict(kind="suit", top="#7a5c42"), "dress": dict(kind="crew", top="#2f7f86"), "apron": dict(kind="apron", top="#f0e2c4"),
    "green": dict(kind="crew", top="#6a8a5a"), "pyjama": dict(kind="open", top="#5a6a9a", inner="#e8ecf4"),
}
YOUNG = {"frank": dict(hair="#3a2618", hair_hi="#7a563a", hair_sh="#20130a", brow="#2e1c10"),
         "dot": dict(hair="#241714", hair_hi="#5c4238", hair_sh="#120a08", brow="#1c100c")}


def _frank_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-60 + dx, -46), (-62, 6), (-50, 28), (50, 28), (62, 6), (60 + dx, -46), (dx, -98)], fill(P["hair_sh"]))


def _frank_front(cv, c, s, P, st):
    """combed back, a wave at the front; big round glasses"""
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -110, 10)
    _sp(cv, c, s, [(-53 + dx * .4, 8), (-62 + dx * .5, -36), (-50 + dx * .8, -84), (-14 + dx, -106), (30 + dx, -104), (56 + dx * .8, -78),
                   (62 + dx * .5, -34), (53 + dx * .4, 8), (47 + dx * .5, -30), (36 + dx, -58), (8 + dx, -66), (-22 + dx, -60),
                   (-46 + dx * .7, -34)], hp, 0.42)
    for k in range(6):
        p = skia.Path()
        p.moveTo(*_P(c, s, -40 + 15 * k + dx, -58 - 5 * (k in (2, 3))))
        p.quadTo(*_P(c, s, -34 + 15 * k + dx, -92), *_P(c, s, -14 + 13 * k + dx, -100))
        cv.drawPath(p, stroke(P["hair_sh"], 2 * s, a=.5))
    if not st.get("young"):
        DT._bushy_brows(cv, c, s, P, st)
        SN._glasses(cv, c, s, st, col="#3a2c24", big=True)
    if st.get("hat"):
        trilby(cv, *_P(c, s, dx * .8, -66 - 90 * st.get("tip", 0.0)), s, rot=-4 + 22 * st.get("tip", 0.0))


def trilby(cv, x, y, s, rot=0.0):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(spline([(-52, 0), (-50, -46), (-26, -66), (0, -56), (26, -66), (50, -46), (52, 0)], tension=.4), fill("#6a5038", shader=lin(
            (-50, 0), (50, 0), ["#86684c", "#6a5038", "#4c3826"])))
        cv.drawPath(rrect(-52, -16, 104, 18, 4), fill(RED))
        cv.drawPath(spline([(-92, 4), (-60, -6), (60, -6), (92, 4), (60, 14), (-60, 14)], tension=.4), fill("#5c4430"))


def _dot_front(cv, c, s, P, st):
    DT._curls_front(cv, c, s, P, st)
    if not st.get("young"):
        SN._lines(cv, c, s, P, st, amt=0.8)


def _nico_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-62 + dx, -50), (-64, -4), (-48, 22), (48, 22), (64, -4), (62 + dx, -50), (dx, -104)], fill(P["hair_sh"]))


def _nico_front(cv, c, s, P, st):
    """a mop of curls, a pencil behind his ear"""
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -130, -10)
    _sp(cv, c, s, [(-54 + dx * .4, -4), (-66 + dx * .5, -46), (-54 + dx * .8, -96), (-10 + dx, -120), (40 + dx, -112), (66 + dx * .6, -70),
                   (62 + dx * .5, -26), (54 + dx * .4, -4), (46 + dx * .5, -34), (20 + dx, -50), (-14 + dx, -44), (-44 + dx * .7, -32)], hp, .42)
    for i, (x, y, r) in enumerate(((-58, -26, 15), (-62, -54, 17), (-48, -84, 18), (-22, -106, 19), (10, -114, 19), (40, -102, 18), (60, -74, 17),
                                   (62, -42, 15), (54, -20, 12), (-40, -46, 13), (-20, -52, 14), (4, -56, 15), (28, -52, 14), (46, -44, 12),
                                   (-28, -78, 16), (4, -86, 17), (32, -78, 16))):
        q = _P(c, s, x + dx * (.8 if abs(x) < 45 else .4), y + math.sin(st.get("t", 0) * 1.7 + i) * .6)
        cv.drawCircle(*q, r * s, fill(mix(P["hair"], P["hair_hi"], .18 * (i % 3))))
        a = skia.Path()
        a.addArc(skia.Rect.MakeXYWH(q[0] - r * .7 * s, q[1] - r * .7 * s, 1.4 * r * s, 1.4 * r * s), 190, 150)
        cv.drawPath(a, stroke(P["hair_hi"], 2 * s, a=.6))
    if st.get("turn", 0.0) < .5:
        with Xf(cv, *_P(c, s, 56 + dx * .3, -8), rot=62, s=s):
            cv.drawPath(rrect(-34, -3.5, 62, 7, 2), fill("#e8b83a"))
            cv.drawPath(poly([(28, -3.5), (40, 0), (28, 3.5)]), fill("#f4d8a8"))


def _elena_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-62 + dx, -46), (-72, 10), (-70, 52), (-40, 62), (40, 62), (70, 52), (72, 10), (62 + dx, -46), (dx, -100)], fill(P["hair_sh"]))


def _elena_front(cv, c, s, P, st):
    """a black bob, a yellow beret"""
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -100, 60)
    _sp(cv, c, s, [(-50 + dx * .8, -36), (-44 + dx, -70), (0 + dx, -84), (44 + dx, -70), (52 + dx * .8, -34), (30 + dx, -26), (4 + dx, -30), (-24 + dx, -25)], hp, .35)
    for sd in (-1, 1):
        _sp(cv, c, s, [(sd * 44 + dx * .7, -60), (sd * 66 + dx * .4, -30), (sd * 72 + dx * .3, 20), (sd * 66 + dx * .3, 58), (sd * 50 + dx * .4, 52),
                       (sd * 53 + dx * .4, 10), (sd * 46 + dx * .6, -28)], hp, .4)
    b = _P(c, s, dx * .9 + 8, -80)
    with Xf(cv, *b, rot=9, s=s):
        cv.drawPath(spline([(-74, 6), (-78, -20), (-34, -50), (28, -48), (78, -18), (70, 10), (0, 18)], tension=.45), fill("#f2bc3c", shader=lin(
            (0, -50), (0, 18), ["#ffdc72", "#f2bc3c", "#c88a1c"])))
        cv.drawPath(rrect(-4, -62, 8, 16, 4), fill("#d89a24"))


Q.HAIR.update({"frank": (_frank_back, _frank_front), "dot": (DT._curls_back, _dot_front), "nico": (_nico_back, _nico_front),
               "elena": (_elena_back, _elena_front)})


def _dots(cv, c, s, pts, col="#fff2e4", r=2.6):
    for x, y in pts:
        cv.drawCircle(*_P(c, s, x, y), r * s, fill(col, .95))


def _torso(cv, c, s, P, dx, by, st, sw, who):
    k = P["kind"]
    if k == "suit":
        DT._suit_torso(cv, c, s, P, dx, by)
        cv.save()
        tw = st.get("tie", 0.0) * 14
        for i in range(9):              # white dots on the red tie, like the ones on her scarf
            yy = 140 + by + 15 * i
            cv.drawCircle(*_P(c, s, dx + (-5 if i % 2 else 5), yy), 2.6 * s, fill("#fff2e4"))
        if tw:
            pass
        cv.restore()
        cv.drawPath(poly([_P(c, s, 58 + dx, 218), _P(c, s, 70 + dx, 196), _P(c, s, 82 + dx, 210), _P(c, s, 94 + dx, 196), _P(c, s, 102 + dx, 218)]),
                    fill("#fbf6ea"))
        return
    if k == "apron":
        L._torso_kid(cv, c, s, dict(P, kind="tee"), dx, by, st, sw)
        bot = st.get("bot", 440)
        col = "#3f5f7a"
        for sd in (-1, 1):
            cv.drawLine(*_P(c, s, sd * 50 + dx, 176), *_P(c, s, sd * 40 + dx, 92 + by), stroke("#a8703f", 14 * s, cap="butt"))
        cv.drawPath(spline([_P(c, s, x + dx, y) for x, y in ((-62, 168), (-66, 260), (-104, 320), (-108, bot + 4), (108, bot + 4), (104, 320),
                                                              (66, 260), (62, 168))], tension=.2), fill(col, shader=lin(
                                                                  _P(c, s, 0, 160), _P(c, s, 0, bot), [shade(col, 1.15), col, shade(col, .8)])))
        cv.drawLine(*_P(c, s, -100 + dx, 322), *_P(c, s, 100 + dx, 322), stroke(shade(col, .75), 6 * s))
        with Xf(cv, *_P(c, s, -28 + dx, 204), rot=-3, s=s):
            cv.drawPath(rrect(-32, -15, 64, 30, 6), fill("#fff8ea"))
            text(cv, "Nico", 0, 10, HAND, 30, "#7a3a20")
        spoon(cv, *_P(c, s, 34 + dx, 214), .5 * s, 24)
        return
    L._torso_kid(cv, c, s, P, dx, by, st, sw)
    if who == "dot":                    # the red scarf with the white dots, and her pearls
        for w_, yy, cc in ((60, 98, "#8e1f28"), (56, 90, RED)):
            _sp(cv, c, s, [(-w_ + dx, yy - 14 + by), (dx, yy + 2 + by), (w_ + dx, yy - 14 + by), (w_ - 6 + dx, yy + 12 + by), (dx, yy + 26 + by),
                           (-w_ + 6 + dx, yy + 12 + by)], fill(cc), .4)
        _sp(cv, c, s, [(20 + dx, 104 + by), (44 + dx, 104 + by), (62 + dx, 168), (34 + dx, 178)], fill(RED), .25)
        _dots(cv, c, s, [(-42 + dx + 14 * i, 88 + by + 14 * math.sin(math.pi * (i + .5) / 7) + (5 if i % 2 else -3)) for i in range(7)] +
              [(36 + dx, 122), (46 + dx, 140), (42 + dx, 160)])


def person(cv, x, y, s, st):
    """anybody from the waist up, the face centred on (x, y).  st: who, outfit, young,
    hat, tip (the hat, 0..1), hl / hr / held, and the face keys of toon_chars"""
    who = st["who"]
    female = SS.CAST[who]["female"]
    P = dict(SS.CAST[who]["P"])
    if st.get("young"):
        P.update(YOUNG[who])
    o = OUTFITS[st.get("outfit") or dict(frank="suit", dot="dress", nico="apron", elena="green")[who]]
    P.update(o)
    P.update(L._shades(o["top"]))
    P.pop("stripe", None)
    if who == "nico" and P["kind"] == "apron":
        P["top"] = "#e8b04a"
        P.update(L._shades("#e8b04a"))
    t = st.get("t", 0.0)
    old = who in ("frank", "dot") and not st.get("young")
    st = dict(st, female=female, age=78 if old else 24)
    st.setdefault("blink", blink_curve(t + dict(frank=.3, dot=1.5, nico=.8, elena=2.1)[who], 3.0))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    if st.get("eyes_wide"):
        st["blink"] = -0.4 * st["eyes_wide"]
    st["pal"] = P
    out = {}
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    c = (x, y + st.get("bounce", 0.0))
    sw = SS.CAST[who]["sw"]
    hb, hf = Q.HAIR[who]
    if st.get("legs"):
        legs(cv, x, y, s, dict(frank="#6b5038", dot="#3a4a66", nico="#3a4660", elena="#4a4660")[who], 5 * math.sin(t * 9) if st["legs"] == 2 else 0)
    hb(cv, c, s, P, st)
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 54 * s, 12 * s), fill(P["skin_sh"]))
    _torso(cv, c, s, P, dx, by, st, sw, who)
    if not female:
        for sd in (-1, 1):
            if sd * turn < 0.35:
                cv.drawPath(ellipse(*_P(c, s, sd * 53 + dx * 0.2, 6), 9 * s, 16 * s), fill(P["skin_sh"]))
    pv = _P(c, s, dx * 0.5, 60)
    with Xf(cv, *pv, rot=st.get("tilt", 0.0)):
        cv.translate(-pv[0], -pv[1])
        C.head(cv, c, s, P, st, female=female)
        if who == "frank" and old:
            SN._lines(cv, c, s, P, st, amt=1.0, female=False)
        if st.get("grin", 0) > 0:
            L._grin(cv, c, s, P, st, "")
        elif st.get("mouth", 0) > 0.3:
            L._teeth(cv, c, s, P, st, female, "")
        elif st.get("smile", 0) > 0.35:
            Q._smile(cv, c, s, P, st)
        hf(cv, c, s, P, st)
        if st.get("wink"):              # one eye shut, behind the glasses
            q = _P(c, s, 21.5 + turn * 13, 7)
            cv.drawPath(ellipse(q[0], q[1], 13 * s, 11 * s), fill(P["skin"], st["wink"]))
            w_ = skia.Path()
            w_.moveTo(q[0] - 10 * s, q[1] + 2 * s)
            w_.quadTo(q[0], q[1] - 6 * s, q[0] + 10 * s, q[1] + 2 * s)
            cv.drawPath(w_, stroke(P["lash"], 3 * s, a=st["wink"], cap="round"))
    keep = PP.hand
    v, ring = st.get("vsign"), st.get("ring")
    if v or ring:                       # two fingers up, or a wedding band
        PP.hand = lambda cv_, hx, hy, hs, rot, P_, open_k=0, flip=False: (
            vhand(cv_, hx, hy, hs, rot, P_) if v and flip else keep(cv_, hx, hy, hs, rot, P_, open_k=open_k, flip=flip, ring=bool(ring) and flip))
    try:
        B._arms(cv, c, s, P, st, who, dx, by, out)
    finally:
        PP.hand = keep
    out["head"] = c
    return out


def legs(cv, x, y, s, col, step=0.0):
    """standing: hips, trousers and shoes"""
    cv.drawPath(rrect(x - 116 * s, y + 370 * s, 232 * s, 110 * s, 40 * s), fill(shade(col, .84)))
    for sd in (-1, 1):
        yy = y + (400 + sd * step) * s
        cv.drawPath(poly([(x + sd * 6 * s, yy), (x + sd * 116 * s, yy), (x + sd * 98 * s, yy + 470 * s), (x + sd * 24 * s, yy + 470 * s)]), fill(shade(col, .84 if sd < 0 else .76)))
        cv.drawPath(rrect(x + sd * 66 * s - 50 * s, yy + 452 * s, 100 * s, 46 * s, 20 * s), fill("#2a1c16"))


def vhand(cv, x, y, s, rot, P):
    """two (coffees, please)"""
    with Xf(cv, x, y, s=s, rot=rot):
        for a, h_ in ((-13, 74), (13, 78)):
            with Xf(cv, a * .9, -34, rot=a):
                cv.drawPath(rrect(-10.5, -h_, 21, h_ + 20, 10), fill(P["skin_sh"]))
                cv.drawPath(rrect(-9.5, -h_ + 1, 19, h_ + 18, 9), fill(P["skin"]))
        cv.drawPath(rrect(-30, -48, 60, 66, 24), fill(P["skin_sh"]))
        cv.drawPath(rrect(-28.5, -47, 57, 63, 23), fill(P["skin"]))
        for i in range(2):
            cv.drawPath(rrect(6 + 11 * i - 6, -40, 13, 26, 6), fill(shade(P["skin"], .96)))
            cv.drawPath(rrect(6 + 11 * i - 6, -40, 13, 26, 6), stroke(P["skin_dk"], 1.6, a=.6))
        with Xf(cv, -16, -10, rot=62):
            cv.drawPath(rrect(-9, -34, 18, 42, 9), fill(P["skin"]))
            cv.drawPath(rrect(-9, -34, 18, 42, 9), stroke(P["skin_dk"], 1.6, a=.6))


COATS = ("#8a4a52", "#4a5a7a", "#6a7a4a", "#c08a4a", "#5a4a6a", "#3a4a4a", "#a86a5a")
HAIRS = ("#3a2418", "#c89a4a", "#1c1618", "#8a4a2a", "#d8d4d0", "#5a3a28")


def back(cv, x, y, s, i, t, phone=False):
    """somebody in the morning rush, from behind: coat, hair, maybe a hat or a bun"""
    col, hr = COATS[i % 7], HAIRS[(i * 5 + 1) % 6]
    b = 5 * math.sin(t * 7 + i * 2)
    with Xf(cv, x, y + b, s=s, rot=1.6 * math.sin(t * 3.4 + i)):
        cv.drawPath(spline([(-34, 74), (-108, 102), (-136, 190), (-140, 700), (140, 700), (136, 190), (108, 102), (34, 74)], tension=.4), fill(col, shader=lin(
            (-140, 0), (140, 0), [shade(col, .8), shade(col, 1.12), shade(col, .75)])))
        cv.drawPath(rrect(-26, 40, 52, 56, 14), fill("#c89472"))
        cv.drawPath(spline([(-56, 0), (-50, -62), (0, -90), (50, -62), (56, 0), (38, 58 + 30 * (i % 3 == 1)), (-38, 58 + 30 * (i % 3 == 1))], tension=.42), fill(hr))
        for k in range(5):
            p = skia.Path()
            p.moveTo(-34 + 17 * k, -66 + 5 * abs(k - 2))
            p.quadTo(-40 + 20 * k, -10, -30 + 15 * k, 46)
            cv.drawPath(p, stroke(shade(hr, 1.35), 3, a=.4))
        if i % 3 == 0:
            cv.drawCircle(0, -100, 30, fill(hr))
        if i % 4 == 2:
            cv.drawPath(spline([(-64, -30), (-50, -96), (0, -112), (50, -96), (64, -30), (0, -20)], tension=.4), fill(COATS[(i + 3) % 7]))


# ================================================================= props
def spoon(cv, x, y, s, rot=0.0):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-5, -20, 10, 100, 5), fill("#c87a44"))
        cv.drawPath(ellipse(0, -46, 21, 32), fill("#d88a50", shader=lin((-20, 0), (20, 0), ["#f0b080", "#c87a44", "#9a5428"])))


def lips(cv, x, y, s, a=1.0, rot=0.0):
    """a lipstick print"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(spline([(-30, 0), (-12, -13), (0, -8), (12, -13), (30, 0), (12, -2), (0, 0), (-12, -2)], tension=.4), fill(RED, a))
        cv.drawPath(spline([(-28, 3), (-10, 3), (0, 5), (10, 3), (28, 3), (12, 17), (0, 19), (-12, 17)], tension=.4), fill(RED, a))
        for i in range(7):
            cv.drawLine(-18 + 6 * i, -7, -17 + 6 * i, 13, stroke("#f4e6d8", 1.5, a=.4 * a))


def cup(cv, x, y, s, t=0.0, steam=1.0, hrt=0.0, lip=0.0, full=1.0, saucer=True, flip=False, col="#fdf8ee"):
    """a cafe cup and its saucer, the base at (x, y).  hrt: a heart in the foam"""
    with Xf(cv, x, y, sx=s * (-1 if flip else 1), sy=s):
        cv.drawPath(ellipse(0, 4, 118, 16), fill("#1a0c04", .3, blur=7))
        if saucer:
            cv.drawPath(ellipse(0, -2, 112, 17), fill(shade(col, .86)))
            cv.drawPath(ellipse(0, -7, 112, 16), fill(col))
            cv.drawPath(ellipse(0, -7, 104, 13), stroke("#c87a44", 3.4))
            cv.drawPath(ellipse(0, -6, 60, 8), fill(shade(col, .82)))
        h_ = skia.Path()
        h_.moveTo(62, -92)
        h_.cubicTo(116, -104, 116, -36, 50, -34)
        cv.drawPath(h_, stroke(shade(col, .86), 17, cap="round"))
        cv.drawPath(h_, stroke(col, 12, cap="round"))
        body = spline([(-74, -112), (-70, -62), (-46, -18), (-26, -8), (26, -8), (46, -18), (70, -62), (74, -112)], tension=.35)
        cv.drawPath(body, fill(col, shader=lin((-74, 0), (74, 0), [shade(col, .84), col, col, shade(col, .8)], [0, .25, .65, 1])))
        cv.drawPath(ellipse(0, -112, 74, 17), fill(col))
        cv.drawPath(ellipse(0, -111, 66, 13.5), fill("#e9dfcd"))
        if full > 0:
            cv.drawPath(ellipse(0, -109, 64 * (.8 + .2 * full), 12 * full), fill("#8a4e26"))
            cv.drawPath(ellipse(0, -109, 58 * (.8 + .2 * full), 10 * full), fill("#c88a52"))
            if hrt > 0:
                with Xf(cv, 0, -109, sx=.72 * hrt, sy=.2 * hrt):
                    heart(cv, 0, 0, 1.0, "#fff4e0")
        p = skia.Path()
        p.moveTo(-66, -80)
        p.quadTo(0, -66, 66, -80)
        cv.drawPath(p, stroke("#c87a44", 4))
        spoon(cv, -4, -40, .3, 0)
        if lip > 0:
            lips(cv, -30, -94, .72, lip, rot=-5)
        if steam > 0:
            for i in range(3):
                q = skia.Path()
                yy = -136
                q.moveTo(-26 + 26 * i, yy)
                for k in range(1, 7):
                    q.lineTo(-26 + 26 * i + 11 * math.sin(t * 2.4 + k * .9 + i * 2) * k / 4, yy - 20 * k)
                cv.drawPath(q, stroke("#ffffff", 9, a=.34 * steam, blur=5, cap="round"))


def cup_top(cv, x, y, r, hk=0.0, t=0.0, rot=0.0, lip=0.0, swirl=0.0):
    """a cup from above; hk: 0..1 the heart being poured"""
    cv.drawCircle(x + r * .06, y + r * .1, r * 1.55, fill("#1a0c04", .35, blur=r * .1))
    cv.drawCircle(x, y, r * 1.52, fill("#fdf8ee"))
    cv.drawCircle(x, y, r * 1.42, stroke("#c87a44", r * .035))
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(rrect(r * .8, -r * .13, r * .68, r * .26, r * .12), fill("#efe6d6"))
        cv.drawPath(rrect(r * .8, -r * .10, r * .64, r * .2, r * .1), fill("#fffaf0"))
    cv.drawCircle(x, y, r * 1.06, fill("#e2d6c2"))
    cv.drawCircle(x, y, r, fill("#fffaf0"))
    cv.drawCircle(x, y, r * .92, fill("#7a4220"))
    cv.drawCircle(x, y, r * .87, fill("#c07c42", shader=rad((x - r * .2, y - r * .25), r * 1.2, ["#d89a5c", "#b87038", "#8a4c22"], [0, .6, 1])))
    for i in range(5):
        a = skia.Path()
        rr = r * (.8 - .1 * i)
        a.addArc(skia.Rect.MakeXYWH(x - rr, y - rr, 2 * rr, 2 * rr), 40 * i + swirl * 60, 100)
        cv.drawPath(a, stroke("#e8b880", r * .025, a=.45))
    if hk > 0:
        heart(cv, x, y - r * .02, r * .0125 * ease_out(hk), "#fff4e0")
        if hk > .55:
            heart(cv, x, y - r * .02, r * .0085 * ease_out((hk - .55) / .45), "#f0d4b0")
            heart(cv, x, y - r * .02, r * .0062 * ease_out((hk - .55) / .45), "#fff8ea")
    if lip > 0:
        lips(cv, x - r * .1, y + r * .92, r * .0125, lip)


def chair(cv, x, y, s, col="#8a5a34"):
    """a bentwood chair back; y: the seat"""
    with Xf(cv, x, y, s=s):
        p = skia.Path()
        p.moveTo(-104, 40)
        p.cubicTo(-120, -260, -90, -340, 0, -340)
        p.cubicTo(90, -340, 120, -260, 104, 40)
        cv.drawPath(p, stroke(shade(col, .7), 25))
        cv.drawPath(p, stroke(col, 18))
        q = skia.Path()
        q.moveTo(-54, 40)
        q.cubicTo(-64, -190, -46, -250, 0, -250)
        q.cubicTo(46, -250, 64, -190, 54, 40)
        cv.drawPath(q, stroke(shade(col, .85), 13))
        cv.drawPath(ellipse(0, 44, 124, 24), fill(shade(col, .8)))
        cv.drawPath(ellipse(0, 36, 124, 24), fill(shade(col, 1.12)))


def table(cv, x, y, w, floor=2100):
    """a round cafe table, the top at y, w: half its width"""
    h_ = w * .15
    cv.drawPath(poly([(x - 24, y), (x + 24, y), (x + 20, floor), (x - 20, floor)]), fill("#3a3230", shader=lin((x - 24, 0), (x + 24, 0), ["#5a504c", "#2c2624"])))
    cv.drawPath(ellipse(x, floor, w * .55, 34), fill("#2c2624"))
    cv.drawPath(ellipse(x, y + 24, w, h_), fill(WOOD_DK))
    cv.drawPath(ellipse(x, y, w, h_), fill(WOOD, shader=lin((x - w, y), (x + w, y), ["#c08a54", "#d8a46c", "#b07a48"])))
    cv.save()
    cv.clipPath(ellipse(x, y, w, h_), doAntiAlias=True)
    for i in range(7):
        cv.drawPath(ellipse(x - w * .2, y, w * (.2 + .22 * i), h_ * (.2 + .22 * i)), stroke("#9a6638", 3, a=.3))
    cv.restore()


def photo71(cv, x, y, s, rot=0.0, t=0.0, big=False):
    """the framed photo on the cafe wall: two young people, two coffees"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-128, -158, 256, 316, 8), fill("#1a0c04", .35, blur=8))
        cv.drawPath(rrect(-128, -162, 256, 316, 8), fill("#5a3a22"))
        cv.drawPath(rrect(-112, -146, 224, 284, 4), fill("#fbf2dc"))
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(-98, -132, 98, 82))
        cv.drawRect(skia.Rect.MakeLTRB(-98, -132, 98, 82), fill("#d8b07a", shader=lin((0, -132), (0, 82), ["#f0d4a0", "#c08e58"])))
        person(cv, -44, -44, .42, dict(who="frank", young=1, t=0, blink=0, turn=.5, look=.6, smile=.9, outfit="suit"))
        person(cv, 46, -36, .42, dict(who="dot", young=1, t=0, blink=0, turn=-.5, look=-.6, smile=.9))
        table(cv, 0, 62, 100, 200)
        for sd in (-1, 1):
            cup(cv, sd * 28, 66, .26, steam=0)
        cv.drawRect(skia.Rect.MakeLTRB(-98, -132, 98, 82), fill("#c88a3a", .3))
        cv.restore()
        text(cv, "June 1971", 0, 122, HAND, 38, "#5a3a22")


def receipt(cv, x, y, s, k=1.0, k2=1.0):
    """the till roll: k: how far it's printed; k2: the second cup goes free"""
    with Xf(cv, x, y, s=s, rot=-2):
        hh = 560 * k
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(-300, -20, 300, hh + 40))
        cv.translate(0, hh - 560)
        zz = [(-230, -300), (230, -300), (230, 550)] + [(230 - 46 * i, 550 + (22 if i % 2 else 0)) for i in range(11)] + [(-230, 550)]
        cv.drawPath(poly(zz), fill("#1a0c04", .3, blur=12))
        cv.drawPath(poly(zz), fill("#fffdf6"))
        text(cv, CAFE, 0, 70, HAND, 62, "#5a3a22")
        text(cv, "8:16 AM", 0, 120, F_BOLD, 30, "#8a7a68")
        for i, (a, b) in enumerate((("1 coffee", "$2.50"), ("1 coffee", "$2.50"))):
            yy = 220 + 90 * i
            text(cv, a, -110, yy, F_BOLD, 46, "#2a2a30")
            text(cv, b, 140, yy, F_BOLD, 46, "#2a2a30", a=1 if i == 0 else 1 - .5 * k2)
        if k2 > 0:
            cv.drawLine(66, 294, 66 + 150 * clamp(k2 * 2), 294, stroke("#d23b36", 9, cap="round"))
            if k2 > .5:
                q = ease_out((k2 - .5) * 2)
                with Xf(cv, 60, 410, s=lerp(1.6, 1, q), rot=-6):
                    text(cv, "on me", -40, 0, HAND, 110, "#d23b36", a=q)
                    heart(cv, 118, -28, .7, "#d23b36", a=q)
        cv.restore()
        cv.drawPath(rrect(-290, -46, 580, 60, 16), fill("#3a3230"))
        cv.drawPath(rrect(-250, -8, 500, 12, 6), fill("#151210"))


def bubble_chair(cv, x, y, s, k, t):
    """what he thinks happened: an empty chair, in a thought bubble"""
    if k <= 0:
        return
    for i, (dx, dy, r_) in enumerate(((-96, 210, 13), (-68, 170, 21))):
        cv.drawCircle(x + dx * s, y + dy * s, r_ * s * ease_out(clamp(k * 3 - i * .5)), fill("#ffffff", .95))
    with Xf(cv, x, y, s=s * ease_out(k)):
        for dx, dy, r_ in ((-110, 10, 90), (-50, -60, 100), (40, -70, 105), (110, 0, 95), (50, 60, 95), (-50, 66, 95)):
            cv.drawCircle(dx, dy, r_, fill("#ffffff"))
        with Xf(cv, 0, 60, s=.42):
            chair(cv, 0, 60, 1.0, "#8a94a8")
        heart(cv, 0, -100, .8, "#b8c0d0")
        cv.drawLine(-8, -128, 6, -76, stroke("#ffffff", 7))


# ================================================================= the cafe
def _street(cv, rect, t, tod):
    x0, y0, x1, y1 = rect
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(*rect))
    sk = {"day": ["#9fd4ee", "#fdf0cc"], "gold": ["#f6c98a", "#fff0cc"], "night": ["#0e1836", "#2c3a66"], "1971": ["#e8c890", "#fff0cc"],
          "rain": ["#8a9cb0", "#c4ccd2"]}[tod]
    cv.drawRect(skia.Rect.MakeLTRB(*rect), fill("#fff", shader=lin((0, y0), (0, y1), sk)))
    for i in range(int((x1 - x0) / 170) + 2):
        w_, h_ = 160, (y1 - y0) * (.45 + .3 * hash01(i, 71))
        xx = x0 - 40 + 170 * i
        col = mix(("#d08a6a", "#e0b878", "#8ab0a8", "#c87a72", "#b8a080")[i % 5], sk[0], .72 if tod == "night" else .25)
        cv.drawRect(skia.Rect.MakeLTRB(xx, y1 - h_, xx + w_, y1), fill(col))
        for a in range(3):
            for b in range(int(h_ / 110)):
                lit = tod == "night" and hash01(i, a, b) > .5
                cv.drawRect(skia.Rect.MakeXYWH(xx + 18 + 46 * a, y1 - h_ + 24 + 100 * b, 28, 48), fill("#ffe08a" if lit else shade(col, .8)))
        cv.drawPath(poly([(xx, y1 - 116), (xx + w_, y1 - 116), (xx + w_ - 8, y1 - 78), (xx + 8, y1 - 78)]), fill(("#c8453c", "#3a7a8a", "#e0a83a")[i % 3], .9 if tod != "night" else .4))
    if tod == "rain":
        for i in range(50):
            u = (t * 2.2 + hash01(i, 3)) % 1
            xx = lerp(x0, x1, hash01(i, 5))
            cv.drawLine(xx, y0 + u * (y1 - y0), xx - 5, y0 + u * (y1 - y0) + 44, stroke("#eaf4ff", 2.4, a=.6))
    for i in range(3):                  # people going to work
        u = (t * .07 * (1 + .3 * i) + i * .37) % 1.2 - .1
        xx = lerp(x0, x1, u if i % 2 else 1 - u)
        col = mix(COATS[i], sk[1], .2)
        if tod not in ("night",):
            cv.drawPath(rrect(xx - 24, y1 - 150, 48, 170, 20), fill(col))
            cv.drawCircle(xx, y1 - 176, 22, fill(HAIRS[i]))
    cv.restore()


def _lamp(cv, x, y, on, t):
    cv.drawLine(x, -900, x, y - 60, stroke("#3a2a20", 6))
    if on > 0:
        cv.drawCircle(x, y + 30, 170, fill("#ffd890", .28 * on, blur=60))
    cv.drawPath(spline([(-0 + x - 14, y - 64), (x + 14, y - 64), (x + 74, y + 14), (x - 74, y + 14)], tension=.2), fill("#c87a44", shader=lin(
        (x - 70, 0), (x + 70, 0), ["#e8a070", "#c87a44", "#8a4a24"])))
    cv.drawPath(ellipse(x, y + 14, 62, 13), fill("#fff0c4" if on else "#4a3a30"))


def bg_room(cv, t, st):
    """the room: the clock and the photo, the big window with the name on it (backwards), the door"""
    tod = st.get("tod", "day")
    wall = {"night": "#3a4668", "1971": "#e8c078"}.get(tod, CREAM)
    dado = {"night": "#1c2c48", "1971": "#a8682e"}.get(tod, TEAL)
    cv.drawRect(skia.Rect.MakeLTRB(-1600, -1400, 2700, 1240), fill(wall))
    if tod == "1971":                   # wallpaper
        for i in range(-10, 18):
            for j in range(12):
                cv.drawCircle(160 * i + 80 * (j % 2), 90 * j, 26, stroke("#d8a050", 9, a=.6))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 1000, 2700, 1300), fill(dado))
    for i in range(44):
        cv.drawLine(-1600 + 100 * i, 1012, -1600 + 100 * i, 1300, stroke(shade(dado, .82), 5))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 990, 2700, 1014), fill(shade(dado, 1.25)))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 1290, 2700, 3200), fill({"night": "#24262e"}.get(tod, "#b88a5c"), shader=lin(
        (0, 1290), (0, 2100), {"night": ["#2c3044", "#161a26"]}.get(tod, ["#c89a6a", "#8a5c38"]))))
    for i in range(9):
        cv.drawLine(-1600, 1330 + 90 * i, 2700, 1330 + 90 * i, stroke("#5a3820", 3, a=.35))
    win = (430, 330, 1290, 960)
    _street(cv, win, t, tod)
    fr = "#5a3a24" if tod != "night" else "#1c1a26"
    for x in (win[0], (win[0] + win[2]) / 2, win[2]):
        cv.drawRect(skia.Rect.MakeLTRB(x - 14, win[1] - 14, x + 14, win[3] + 14), fill(fr))
    for y in (win[1], win[3]):
        cv.drawRect(skia.Rect.MakeLTRB(win[0] - 14, y - 14, win[2] + 14, y + 14), fill(fr))
    cv.drawRect(skia.Rect.MakeLTRB(win[0] - 40, win[3] + 8, win[2] + 40, win[3] + 34), fill(shade(fr, 1.3)))
    with Xf(cv, 860, 0, sx=-1, sy=1):   # the name, seen from the inside
        text(cv, CAFE, 0, 430, HAND, 112, "#fff6e0", a=.8)
    dr = (-420, 330, -120, 1290)        # the door
    cv.drawRect(skia.Rect.MakeLTRB(dr[0] - 22, dr[1] - 22, dr[2] + 22, dr[3]), fill(fr))
    cv.drawRect(skia.Rect.MakeLTRB(*dr), fill("#c8453c" if tod != "night" else "#5a2a34"))
    _street(cv, (dr[0] + 40, dr[1] + 40, dr[2] - 40, 1000), t, tod)
    cv.drawCircle(dr[2] - 20, 1080, 13, fill("#f0c060"))
    wall_clock(cv, 170, 470, 92, *st.get("clock", (8, 15)))
    if tod != "1971":
        photo71(cv, 170, 770, .74)
    for i, x in enumerate((-560, 80, 640, 1180, 1720)):
        _lamp(cv, x, 170, 0 if tod == "night" else 1, t)
    if tod in ("day", "gold"):          # the sun comes in
        for i in range(2):
            x = 520 + 400 * i
            cv.drawPath(poly([(x, 344), (x + 300, 344), (x - 120, 1700), (x - 560, 1700)]), fill("#fff0c0", .16, blur=22))


def bg_bar(cv, t, st):
    """behind the counter: shelves of cups, the menu, the machine"""
    tod = st.get("tod", "day")
    cv.drawRect(skia.Rect.MakeLTRB(-1600, -1400, 2700, 3200), fill(TEAL, shader=lin((0, 0), (0, 1300), ["#3f8480", "#2a5f5c"])))
    for j in range(16):
        for i in range(-10, 18):
            cv.drawRect(skia.Rect.MakeXYWH(150 * i + 75 * (j % 2), 80 * j, 146, 76), stroke("#245450", 3, a=.6))
    cv.drawPath(rrect(330, 210, 500, 380, 14), fill("#6e4526"))
    cv.drawPath(rrect(350, 230, 460, 340, 6), fill("#26302e"))
    text(cv, "MENU", 580, 296, HAND, 74, "#fff6e0")
    for i, (a, b) in enumerate((("coffee", "2.50"), ("two coffees", "5.00"), ("advice", "free"))):
        text(cv, a, 500, 374 + 66 * i, HAND, 54, "#f4e6c8")
        text(cv, b, 736, 374 + 66 * i, HAND, 54, "#ffd070")
    for j, y in enumerate((420, 640)):
        for x0, x1 in ((-700, 270), (890, 1900)):
            cv.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + 22), fill("#a8703f"))
            for i in range(int((x1 - x0) / 118)):
                x = x0 + 60 + 118 * i
                if (i + j) % 4 == 3:
                    cv.drawPath(rrect(x - 36, y - 104, 72, 104, 10), fill(("#c87a44", "#e8d0a0", "#c8453c")[i % 3]))
                    cv.drawPath(rrect(x - 28, y - 70, 56, 40, 4), fill("#fff8ea"))
                else:
                    cup(cv, x, y, .52, steam=0, full=0, saucer=False)
    for i, x in enumerate((-300, 220, 960, 1500)):
        _lamp(cv, x, 130, 1, t)


def machine(cv, x, y, s, t, on=0.0):
    """the espresso machine, standing on y"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-230, -330, 460, 330, 26), fill("#c87a44", shader=lin((0, -330), (0, 0), ["#f0b080", "#c87a44", "#8a4a24"])))
        cv.drawPath(rrect(-204, -300, 408, 96, 14), fill("#e8e4de", shader=lin((-200, 0), (200, 0), ["#fdfbf6", "#c4beb6", "#f4f0ea"])))
        for i in range(4):
            cv.drawCircle(-150 + 60 * i, -252, 15, fill(("#c8453c", "#3a3230", "#3a3230", "#4fae6a")[i]))
        cv.drawCircle(146, -252, 34, fill("#fffdf6"))
        cv.drawCircle(146, -252, 34, stroke("#3a3230", 6))
        cv.drawLine(146, -252, 146 + 22 * math.cos(-2 + 1.2 * on + .1 * math.sin(t * 9)), -252 + 22 * math.sin(-2 + 1.2 * on + .1 * math.sin(t * 9)), stroke("#c8453c", 5, cap="round"))
        cv.drawPath(rrect(-190, -190, 380, 160, 12), fill("#2c2422"))
        for sx in (-90, 90):
            cv.drawPath(rrect(sx - 40, -196, 80, 36, 8), fill("#d8d2ca"))
            cv.drawPath(rrect(sx - 8, -166, 16, 28, 4), fill("#8a8078"))
        cv.drawPath(rrect(-200, -34, 400, 22, 6), fill("#a8a098"))


def counter(cv, t, y=1250, items=True):
    """the counter from the customers' side"""
    cv.drawRect(skia.Rect.MakeLTRB(-1500, y + 30, 2600, 3300), fill("#8a5a34"))
    for i in range(40):
        cv.drawRect(skia.Rect.MakeXYWH(-1500 + 104 * i, y + 60, 98, 1400), fill("#9a683e" if i % 2 else "#91603a"))
    cv.drawRect(skia.Rect.MakeLTRB(-1500, y, 2600, y + 44), fill("#e8d8ba", shader=lin((0, y), (0, y + 44), ["#fff2d8", "#cbb48c"])))
    cv.drawRect(skia.Rect.MakeLTRB(-1500, y + 44, 2600, y + 58), fill("#1a0c04", .3))


BGS = {"room": bg_room, "bar": bg_bar}


def render_cafe(Rr, st, t):
    """st: bg ('room' | 'bar'), tod, clock, cam, blur_bg, far [fn: other tables], blur_far, items [fn],
    fg [fn], fg_blur, night (0..1)"""
    t = st.get("tw", t)
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    layers = [(None, 0.82, st.get("blur_bg", 3.0)), ("far", 0.92, st.get("blur_far", 1.2)), ("items", 1.0, 0.0), ("fg", 1.12, st.get("fg_blur", 6.0))]
    img = None
    for key, depth, bl in layers:
        if key and not st.get(key):
            continue
        s_ = new_surface()
        cv = s_.getCanvas()
        cv.clear(rgb("#000") if key is None else skia.Color4f(0, 0, 0, 0))
        with cam.layer(cv, depth):
            if key is None:
                BGS[st.get("bg", "room")](cv, t, st)
            else:
                for fn in st[key]:
                    fn(cv, t)
        px = to_bgr_float(s_) if key is None else to_bgra_float(s_)
        if bl > 0.4:
            px = cv2.GaussianBlur(px, (0, 0), bl)
        img = px if img is None else over_premul(img, px)
    tod = st.get("tod", "day")
    if tod == "night":
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt((xx - 560) ** 2 + (yy - 900) ** 2) / 1000
        img = img * (np.clip(1.1 - .55 * d, .35, 1.05)[..., None] * np.array([1.04, .87, .86], np.float32)).astype(np.float32)
    elif tod == "1971":                 # an old colour photograph
        g = img.mean(axis=2, keepdims=True)
        img = (img * .72 + g * .28) * np.array([.86, .99, 1.1], np.float32) + np.array([.03, .035, .05], np.float32)
        img = img.astype(np.float32)
    elif tod == "gold":
        img = img * np.array([.93, .98, 1.04], np.float32)
    return R._finish(img, st, t, cam)


def render_top(Rr, st, t):
    """looking down on a cafe table.  st: items [fn], cam"""
    t = st.get("tw", t)
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        B.wood(cv, "#b8804c")
        cv.drawPath(poly([(200, -600), (760, -600), (1500, 2600), (700, 2600)]), fill("#fff0c0", .16, blur=40))
        for fn in st.get("items", ()):
            fn(cv, t)
    img = to_bgr_float(s1)
    if st.get("tod") == "night":
        img = (img * np.array([1.0, .8, .7], np.float32)).astype(np.float32)
    return R._finish(img, st, t, cam)


def render_street(Rr, st, t):
    """outside their house.  st: items [fn], far [fn], cam"""
    t = st.get("tw", t)
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.86):
        D.sky(cv, "gold")
        for i in range(4):
            D.cloud(cv, -200 + 430 * i + 10 * t, 210 + 110 * hash01(i, 8), 1.0, .8)
        for i in range(8):
            D.tree(cv, -500 + 290 * i, 1150, 1.0, t, ("#7cb866", "#8cc070")[i % 2], i)
        house(cv, 540, 1200, 1.12, t, "hers")
        D.lawn(cv, 1190, t, "day")
        cv.drawPath(poly([(480, 1196), (600, 1196), (760, 1500), (320, 1500)]), fill("#e0d0b0"))
    img = cv2.GaussianBlur(to_bgr_float(s1), (0, 0), 2.0)
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.0):
        c2.drawRect(skia.Rect.MakeLTRB(-1500, 1420, 2600, 3200), fill("#cfc6b6", shader=lin((0, 1420), (0, 1960), ["#d8cfbe", "#a89e8e"])))
        for i in range(16):
            c2.drawLine(-1500 + 260 * i, 1420, -1560 + 268 * i, 3200, stroke("#8a8070", 4, a=.5))
        D.grass(c2, -900, 2000, 1424, t, 6, n=110)
        for fn in st.get("items", ()):
            fn(c2, t)
    img = over_premul(img, to_bgra_float(s2))
    return R._finish(img * np.array([.93, .98, 1.04], np.float32), st, t, cam)


def lap(cv, x, y, s, col):
    """sitting down: knees and shins, mostly behind the table"""
    cv.drawPath(rrect(x - 120 * s, y + 372 * s, 240 * s, 130 * s, 46 * s), fill(shade(col, .8)))
    for sd in (-1, 1):
        cv.drawPath(rrect(x + sd * 62 * s - 40 * s, y + 420 * s, 80 * s, 700 * s, 30 * s), fill(shade(col, .68)))


def seat(cv, who, x, y, s, st):
    """somebody on a bentwood chair"""
    chair(cv, x, y + 400 * s, s * 1.05)
    lap(cv, x, y, s, dict(frank="#6b5038", dot="#2f7f86", nico="#3a4660", elena="#4a4660")[who])
    return person(cv, x, y, s, dict(st, who=who))


def beret_back(cv, x, y, s, t):
    """Elena in the queue, from behind"""
    back(cv, x, y, s, 9, t)
    with Xf(cv, x, y + 5 * math.sin(t * 7 + 18), s=s):
        cv.drawPath(spline([(-66, -14), (-70, 40), (-40, 62), (40, 62), (70, 40), (66, -14), (0, -84)], tension=.42), fill("#221c28"))
        cv.drawPath(spline([(-78, -40), (-82, -68), (-34, -100), (28, -98), (82, -66), (74, -36), (0, -26)], tension=.45), fill("#f2bc3c"))
        cv.drawPath(rrect(-4, -112, 8, 16, 4), fill("#d89a24"))


def tray(cv, x, y, s, rot=0.0):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(ellipse(0, 6, 190, 24), fill("#8a8680"))
        cv.drawPath(ellipse(0, 0, 190, 24), fill("#d8d4cc", shader=lin((-190, 0), (190, 0), ["#f4f0ea", "#b8b2a8", "#eeeae2"])))


def sketchbook(cv, x, y, s, rot=0.0):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-62, -44, 124, 88, 6), fill("#c8453c"))
        cv.drawPath(rrect(-56, -40, 112, 80, 3), fill("#fffaf0"))
        for i in range(8):
            cv.drawCircle(-50 + 14 * i, -42, 4, stroke("#3a3230", 2))
        # what she has been drawing: a curly head
        for i in range(9):
            cv.drawCircle(18 * math.cos(i * .7), -8 + 16 * math.sin(i * .7), 8, stroke("#4a3a30", 2.2))
        cv.drawPath(ellipse(0, 6, 13, 16), stroke("#4a3a30", 2.2))


def shine(cv, x, y, k, t):
    """a glint on gold"""
    if k <= 0:
        return
    with Xf(cv, x, y, s=k, rot=20 * t):
        cv.drawCircle(0, 0, 60, fill("#fff0b0", .5, blur=20))
        cv.drawPath(poly([(0, -70), (9, -9), (70, 0), (9, 9), (0, 70), (-9, 9), (-70, 0), (-9, -9)]), fill("#fffbe6"))


def clasp(cv, x, y, s, young=False):
    """his hand and hers, on the table, two gold bands"""
    for who, dx, rot, fl in (("dot", 34, -84, True), ("frank", -40, 80, False)):
        P = SS.CAST[who]["P"]
        PP.hand(cv, x + dx * s, y + (4 if who == "frank" else -4) * s, s, rot, P, open_k=.05, flip=fl, ring=True)
