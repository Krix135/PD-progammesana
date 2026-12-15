"""Sets, characters and props for "The Wrong Number" (2D, vector, fully
procedural).

Every frame is drawn in code with skia, in the style of the earlier films
(it reuses their renderer, faces, hands and legs, and the person rig of
../time-capsule/tools/toon_capsule.py).  New here:

  people   Zoe (the narrator, 24): brown skin, dark hair in a messy top bun
           with curtain bangs; an oversized lilac sweatshirt at night, a teal
           dress on Saturday.  Leo (25), her neighbour in 4C: black wavy hair,
           round glasses; a green hoodie at night, a grey tee with a towel
           round his neck (and wet hair) in the mornings, a navy shirt and a
           sunflower on Saturday.
  phone    phone_screen(): a chat app drawn from scratch: status bar, the
           contact's name, bubbles that pop in and push the thread up, the
           typing dots, Delivered / Read, the text field filling as she types,
           the keyboard.  Light (hers, blue bubbles) or dark (his, green).
  rooms    render_rooms(): the fourth floor cut open like a doll's house:
           4B (hers) and 4C (his) with ONE wall between them, each bed's head
           against it.  The same moon and water tower in both windows.  Above
           and below, the other flats.  In "split" mode the wall is drawn as
           a thin white split-screen line.
  hall     render_hall(): the fourth-floor corridor, doors 4B and 4C side by
           side, the window at the end (the seasons change in it), the lift.
  lift     render_lift(): inside the lift, the two of them side by side.
  close    render_phone(): the phone held up close in two hands, the room
           blurred behind.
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
            "rival", "red-thread", "library-book", "time-capsule"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_book as K  # noqa: E402
import toon_capsule as TC  # noqa: E402
import toon_chars as C  # noqa: E402
import toon_night as N  # noqa: E402
import toon_planes as PP  # noqa: E402
import toon_rival as R  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01, lerp,  # noqa
                      lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P
F_XBOLD, F_BOLD = R.F_XBOLD, R.F_BOLD
UI = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
UI_B = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
UI_R = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# ================================================================= people
ZOE = dict(C.MAYA, skin="#c98e66", skin_sh="#a8704c", skin_dk="#8a5638", blush="#d8766a",
           hair="#2a1c18", hair_hi="#5a4034", hair_sh="#140c0a", brow="#1e1410", lash="#140c0a",
           iris_top="#3a2416", iris_bot="#7a5434", lips="#b0605a", mouth="#4a2024",
           top="#c4b2ea", top_sh="#9e8acc", top_hi="#dcd0f6", sleeve="#c4b2ea", sleeve_sh="#9e8acc",
           pants="#4a4a6a", pants_sh="#34344c", shoes="#f2efe8", shoes_sh="#c8c2b6", scrunchie="#f08aa8")
ZOE_DRESS = dict(top="#1f8a86", top_sh="#13625e", top_hi="#3aa8a2", sleeve="#1f8a86", sleeve_sh="#13625e",
                 pants="#c98e66", pants_sh="#a8704c", shoes="#e8c870", shoes_sh="#b8984a")
LEO = dict(C.BOY, skin="#e8b892", skin_sh="#c89470", skin_dk="#a87454", blush="#e0907e",
           hair="#1a1a22", hair_hi="#44465a", hair_sh="#0c0c10", brow="#1a1a20", lash="#101014",
           iris_top="#3a2a1c", iris_bot="#6a5034", lips="#c07a6a", mouth="#4a2420",
           top="#5f8f5a", top_sh="#466e42", top_hi="#7caa74", sleeve="#5f8f5a", sleeve_sh="#466e42",
           pants="#34343e", pants_sh="#22222a", shoes="#e8e2d8", shoes_sh="#bab2a4", frames="#2a2a30")
LEO_TEE = dict(top="#a8acb4", top_sh="#868a92", top_hi="#c4c8ce", sleeve="#a8acb4", sleeve_sh="#868a92")
LEO_SHIRT = dict(top="#2c3e66", top_sh="#1e2c4c", top_hi="#40568a", sleeve="#2c3e66", sleeve_sh="#1e2c4c",
                 pants="#c8b896", pants_sh="#a89670")
OUTFITS = {("zoe", "sweat"): {}, ("zoe", "dress"): ZOE_DRESS, ("leo", "hoodie"): {}, ("leo", "tee"): LEO_TEE,
           ("leo", "shirt"): LEO_SHIRT}


def pal(who, outfit=None, over=None):
    P = dict(ZOE if who == "zoe" else LEO)
    P.update(OUTFITS.get((who, outfit or ("sweat" if who == "zoe" else "hoodie")), {}))
    if over:
        P.update(over)
    return P


def _hair_fill(c, s, P, y0=-120, y1=10):
    return fill(P["hair"], shader=lin(_P(c, s, 0, y0), _P(c, s, 0, y1), [P["hair_hi"], P["hair"], P["hair_sh"]],
                                      [0, 0.45, 1]))


def _zoe_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    pts = [(-62 + dx, -40), (-68 + dx, 10), (-58, 44), (-30, 40), (30, 40), (58, 44), (68 + dx, 10), (62 + dx, -40),
           (dx, -102)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4), fill(P["hair_sh"]))
    # the messy bun on top
    t = st.get("t", 0.0)
    bx, by = dx * 0.7 + 4, -112
    hp = _hair_fill(c, s, P, -160, -80)
    cv.drawPath(ellipse(*_P(c, s, bx, by), 46 * s, 38 * s), hp)
    for k in range(5):              # the twists of the bun
        a0 = k * 72 + 20
        p = skia.Path()
        p.addArc(skia.Rect.MakeXYWH(*_P(c, s, bx - 30 + 6 * (k % 2), by - 26 + 4 * (k % 3)), 60 * s, 48 * s),
                 a0, 150)
        cv.drawPath(p, stroke(P["hair_hi"], 2.2 * s, a=0.45))
    for k in range(2):              # two stray wisps
        w = skia.Path()
        x0 = bx - 14 + 30 * k
        w.moveTo(*_P(c, s, x0, by - 32))
        w.quadTo(*_P(c, s, x0 - 8 + 5 * math.sin(t * 1.3 + k), by - 46), *_P(c, s, x0 + 4 - 10 * k, by - 50))
        cv.drawPath(w, stroke(P["hair"], 2.2 * s))
    # the scrunchie
    cv.drawPath(ellipse(*_P(c, s, bx, by + 30), 34 * s, 10 * s), fill(P["scrunchie"]))
    for k in range(6):
        cv.drawPath(ellipse(*_P(c, s, bx - 28 + 11 * k, by + 30), 5 * s, 9 * s), fill(shade(P["scrunchie"], 0.8),
                                                                                         0.7))


def _zoe_hair_front(cv, c, s, P, st):
    """pulled up into the bun; curtain bangs parted in the middle; two curly
    loose strands by the ears"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    hp = _hair_fill(c, s, P, -110, 0)
    cap = [(-58 + dx * 0.4, -4), (-64 + dx * 0.5, -46), (-46 + dx * 0.8, -88), (dx, -102), (46 + dx * 0.9, -90),
           (64 + dx * 0.5, -46), (58 + dx * 0.3, -4), (54 + dx * 0.5, -40), (30 + dx, -60), (dx, -66),
           (-30 + dx, -60), (-54 + dx * 0.5, -40)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    for k in range(8):              # pulled-back strands
        p = skia.Path()
        xx = -44 + 12.5 * k + dx * 0.8
        p.moveTo(*_P(c, s, xx * 0.4, -98))
        p.quadTo(*_P(c, s, xx * 1.1, -84), *_P(c, s, xx * 1.25, -62))
        cv.drawPath(p, stroke(P["hair_hi"], 1.3 * s, a=0.4))
    for sd in (-1, 1):              # curtain bangs
        b = skia.Path()
        b.moveTo(*_P(c, s, dx + sd * 2, -84))
        b.cubicTo(*_P(c, s, dx + sd * 30, -82), *_P(c, s, dx + sd * 52, -60), *_P(c, s, dx * 0.6 + sd * 60, -22))
        b.cubicTo(*_P(c, s, dx * 0.6 + sd * 48, -40), *_P(c, s, dx + sd * 26, -58), *_P(c, s, dx + sd * 6, -60))
        b.close()
        cv.drawPath(b, hp)
    for sd in (-1, 1):              # the loose curls by the ears
        if sd * turn > 0.5:
            continue
        x0 = sd * 60 + dx * 0.4
        sw = math.sin(t * 1.7 + sd) * 2
        cu = skia.Path()
        cu.moveTo(*_P(c, s, x0, -30))
        for k in range(5):
            y0 = -30 + 22 * k
            cu.quadTo(*_P(c, s, x0 + sd * 10 + sw, y0 + 6), *_P(c, s, x0 + sd * (2 + 3 * (k % 2)) + sw, y0 + 22))
        cv.drawPath(cu, stroke(P["hair"], 5 * s))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -30 + dx, -90))
    sh.quadTo(*_P(c, s, dx, -100), *_P(c, s, 30 + dx, -90))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.45, blur=1.5 * s))


def _leo_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    pts = [(-66 + dx, -40), (-70 + dx, 6), (-58, 30), (-30, 34), (30, 34), (58, 30), (70 + dx, 6), (66 + dx, -40),
           (dx, -112)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4), fill(P["hair_sh"]))


def _leo_hair_front(cv, c, s, P, st):
    """black and wavy, longer on top, a fringe swept to his left; wet and
    flat after the shower (st wet)"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    wet = st.get("wet", 0.0)
    vol = lerp(1.08, 0.96, wet)
    sw = wobble(t, 0.3, 1.1, 1.2) + st.get("wind", 0.0) * 6
    hp = _hair_fill(c, s, P, -124, 10)
    cap = [(-62 + dx * 0.4, -8), (-68 * vol + dx * 0.5, -52), (-52 * vol + dx * 0.8, -100 * vol),
           (dx, -118 * vol), (56 * vol + dx * 0.9, -100 * vol), (68 * vol + dx * 0.5, -52), (62 + dx * 0.3, -8),
           (54 + dx * 0.5, -44), (dx, -64), (-54 + dx * 0.5, -44)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    # the waves on top, swept across
    for i in range(6):
        x0 = -50 + 20 * i
        wv = skia.Path()
        wv.moveTo(*_P(c, s, x0 + dx, -104 * vol + 6 * abs(i - 2.5)))
        wv.cubicTo(*_P(c, s, x0 + 20 + dx + sw, -112 * vol), *_P(c, s, x0 + 34 + dx, -84),
                   *_P(c, s, x0 + 24 + dx + sw * 0.5, (-54 if i < 4 else -40) + 10 * wet))
        wv.cubicTo(*_P(c, s, x0 + 20 + dx, -80), *_P(c, s, x0 + 8 + dx, -96), *_P(c, s, x0 - 6 + dx, -94 * vol))
        wv.close()
        cv.drawPath(wv, hp)
        cv.drawPath(wv, stroke(P["hair_sh"], 1.2 * s, a=0.4))
    for sd in (-1, 1):
        if sd * turn > 0.5:
            continue
        x0 = sd * 64 * vol + dx * 0.4
        side = [(x0 - sd * 8, -62), (x0 + sd * 6, -30), (x0 + sd * 4, 0), (x0 - sd * 6, 4), (x0 - sd * 10, -26)]
        cv.drawPath(spline([_P(c, s, x, y) for x, y in side], tension=0.4), hp)
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -32 + dx, -100 * vol))
    sh.quadTo(*_P(c, s, dx, -114 * vol), *_P(c, s, 34 + dx, -100 * vol))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.45 + 0.3 * wet, blur=1.5 * s))
    if wet > 0.3:                   # drips
        for k in range(3):
            ph = (t * 0.7 + k * 0.37) % 1.0
            x = -40 + 40 * k + dx
            cv.drawPath(ellipse(*_P(c, s, x, -40 + 60 * ph), 2.6 * s, 3.6 * s), fill("#dff2ff", 0.8 * (1 - ph)))


def glasses(cv, c, s, P, st):
    turn = st.get("turn", 0.0)
    dx = turn * 13
    fr = P.get("frames", "#2a2a30")
    glint = st.get("glint", 0.0)
    for sd in (-1, 1):
        nar = 1 - 0.28 * max(0.0, sd * turn)
        ex = sd * 21.5 * (1 - 0.15 * max(0, sd * turn)) + dx
        rx, ry = 17 * nar, 15
        cv.drawPath(ellipse(*_P(c, s, ex, 6), rx * s, ry * s), fill("#cfe6ff", 0.12 + 0.35 * glint))
        cv.drawPath(ellipse(*_P(c, s, ex, 6), rx * s, ry * s), stroke(fr, 2.6 * s))
        if glint > 0.05:             # the phone's light in the lenses
            cv.drawPath(rrect(*_P(c, s, ex - 9 * nar, -1), 10 * nar * s, 6 * s, 2 * s), fill("#ffffff", 0.8 * glint))
        if sd * turn < 0.4:
            cv.drawLine(*_P(c, s, ex + sd * rx, 2), *_P(c, s, sd * 58 + dx * 0.4, -2), stroke(fr, 2.4 * s))
    br = skia.Path()
    br.moveTo(*_P(c, s, dx - 5, 4))
    br.quadTo(*_P(c, s, dx, 0), *_P(c, s, dx + 5, 4))
    cv.drawPath(br, stroke(fr, 2.4 * s))


HAIR = {"zoe": (_zoe_hair_back, _zoe_hair_front), "leo": (_leo_hair_back, _leo_hair_front)}


# ----------------------------------------------------------------- bodies (body units: neck at y=86)
def _zoe_torso(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    outfit = st.get("outfit", "sweat")
    if outfit == "dress":
        body = K._torso_shape(c, s, dx, by, bot, sw=0.94)
        cv.drawPath(body, fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["top_hi"], P["top"],
                                                                                          P["top_sh"]])))
        v = poly([_P(c, s, -34 + dx, 90 + by), _P(c, s, 34 + dx, 90 + by), _P(c, s, dx, 186)])
        cv.drawPath(v, fill(P["skin"]))
        cv.drawPath(v, fill(P["skin_sh"], 0.35, shader=lin(_P(c, s, 0, 90), _P(c, s, 0, 186),
                                                          [(0, 0, 0, 0.0), (0, 0, 0, 1.0)])))
        for sd in (-1, 1):             # the wrap
            w = skia.Path()
            w.moveTo(*_P(c, s, sd * 34 + dx, 92 + by))
            w.quadTo(*_P(c, s, sd * 10 + dx, 170), *_P(c, s, -sd * 60 + dx, 280))
            cv.drawPath(w, stroke(P["top_sh"], 3 * s))
        cv.drawPath(rrect(*_P(c, s, -110 + dx, 268), 220 * s, 18 * s, 8 * s), fill(P["top_sh"]))
        cv.drawPath(ellipse(*_P(c, s, dx, 118), 7 * s, 7 * s), fill("#f4e6c8"))           # a little pendant
        return
    # an oversized lilac sweatshirt: ribbed collar, a dropped shoulder, a tiny moon on the chest
    body = K._torso_shape(c, s, dx, by, bot, sw=1.06)
    cv.drawPath(body, fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["top_hi"], P["top"],
                                                                                      P["top_sh"]])))
    cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 40 * s, 14 * s), fill(P["top_sh"]))
    cv.drawPath(ellipse(*_P(c, s, dx, 90 + by), 32 * s, 9 * s), fill(P["skin_sh"]))
    for sd in (-1, 1):
        fold = skia.Path()
        fold.moveTo(*_P(c, s, sd * 70 + dx, 200))
        fold.quadTo(*_P(c, s, sd * 50 + dx, 300), *_P(c, s, sd * 64 + dx, bot))
        cv.drawPath(fold, stroke(P["top_sh"], 2.4 * s, a=0.5))
    with Xf(cv, *_P(c, s, 40 + dx, 170), s=s):
        m = skia.Path()
        m.addCircle(0, 0, 16)
        m2 = skia.Path()
        m2.addCircle(7, -5, 14)
        cv.drawPath(skia.Op(m, m2, skia.PathOp.kDifference_PathOp), fill("#fff6d8", 0.9))


def _leo_torso(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    outfit = st.get("outfit", "hoodie")
    body = K._torso_shape(c, s, dx, by, bot, sw=1.04)
    cv.drawPath(body, fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["top_hi"], P["top"],
                                                                                      P["top_sh"]])))
    if outfit == "shirt":
        cv.drawPath(poly([_P(c, s, -30 + dx, 90 + by), _P(c, s, 30 + dx, 90 + by), _P(c, s, dx, 150)]),
                    fill(P["skin"]))
        for sd in (-1, 1):             # the collar points
            cv.drawPath(poly([_P(c, s, sd * 30 + dx, 86 + by), _P(c, s, sd * 58 + dx, 100 + by),
                              _P(c, s, sd * 20 + dx, 156)]), fill(P["top_hi"]))
            cv.drawPath(poly([_P(c, s, sd * 30 + dx, 86 + by), _P(c, s, sd * 58 + dx, 100 + by),
                              _P(c, s, sd * 20 + dx, 156)]), stroke(P["top_sh"], 2 * s))
        cv.drawLine(*_P(c, s, dx, 150), *_P(c, s, dx, bot), stroke(P["top_sh"], 2.2 * s))
        for k in range(4):
            cv.drawCircle(*_P(c, s, dx + 8, 190 + 60 * k), 4.5 * s, fill("#e8e4dc"))
        cv.drawPath(rrect(*_P(c, s, -100 + dx, 200), 46 * s, 40 * s, 4 * s), stroke(P["top_sh"], 2 * s))
        return
    cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 34 * s, 12 * s), fill(P["skin_sh"]))
    if outfit == "tee":
        nk = skia.Path()
        nk.moveTo(*_P(c, s, -34 + dx, 90 + by))
        nk.quadTo(*_P(c, s, dx, 112 + by), *_P(c, s, 34 + dx, 90 + by))
        cv.drawPath(nk, stroke(P["top_sh"], 5 * s))
        if st.get("towel", True):      # a white towel round his neck
            for sd in (-1, 1):
                tw = poly([_P(c, s, sd * 20 + dx, 84 + by), _P(c, s, sd * 74 + dx, 96 + by),
                           _P(c, s, sd * 62 + dx, 300), _P(c, s, sd * 22 + dx, 296)])
                cv.drawPath(tw, fill("#f4f4f0", shader=lin(_P(c, s, 0, 90), _P(c, s, 0, 300),
                                                           ["#ffffff", "#dcdcd6"])))
                for k in range(3):
                    cv.drawLine(*_P(c, s, sd * 24 + dx, 270 + 8 * k), *_P(c, s, sd * 62 + dx, 272 + 8 * k),
                                stroke("#8ab0d0", 2.4 * s, a=0.7))
            cv.drawPath(spline([_P(c, s, x + dx, y + by) for x, y in ((-76, 98), (-40, 76), (40, 76), (76, 98),
                                                                    (40, 90), (-40, 90))], tension=0.4),
                        fill("#ececE6"))
        return
    # the green hoodie: the hood behind the neck, the strings, the pocket
    cv.drawPath(spline([_P(c, s, x + dx, y + by) for x, y in ((-92, 104), (-62, 74), (0, 68), (62, 74), (92, 104),
                                                            (40, 96), (0, 94), (-40, 96))], tension=0.4),
                fill(P["top_sh"]))
    for sd in (-1, 1):
        cv.drawLine(*_P(c, s, sd * 24 + dx, 108), *_P(c, s, sd * 30 + dx, 236), stroke("#f2f2ea", 3.4 * s))
        cv.drawCircle(*_P(c, s, sd * 30 + dx, 242), 5 * s, fill("#f2f2ea"))
    pk = poly([_P(c, s, -78 + dx, 330), _P(c, s, 78 + dx, 330), _P(c, s, 96 + dx, bot), _P(c, s, -96 + dx, bot)])
    cv.drawPath(pk, stroke(P["top_sh"], 2.6 * s))


TORSO = {"zoe": _zoe_torso, "leo": _leo_torso}


# ----------------------------------------------------------------- props held in the hands
def phone_back(cv, x, y, s, rot=0.0, case="#e86a8a", a=1.0, buzz=0.0, t=0.0):
    """a phone seen from behind (case, camera bump); buzz shakes it"""
    jx = math.sin(t * 90) * 4 * buzz
    with Xf(cv, x + jx * s, y, rot=rot + math.sin(t * 70) * 3 * buzz, s=s):
        cv.drawPath(rrect(-62, -128, 124, 256, 22), fill("#000", 0.3 * a, blur=6))
        cv.drawPath(rrect(-60, -126, 120, 252, 20), fill(case, a, shader=lin((0, -126), (0, 126),
                                                                             [shade(case, 1.12), shade(case, 0.9)])))
        cv.drawPath(rrect(-46, -112, 44, 44, 12), fill(shade(case, 0.75), a))
        for (cx, cy) in ((-34, -100), (-14, -100), (-34, -80)):
            cv.drawCircle(cx, cy, 7, fill("#20222a", a))
        cv.drawPath(rrect(-60, -126, 120, 252, 20), stroke(shade(case, 0.7), 2, a=a))


def phone_front(cv, x, y, s, rot=0.0, a=1.0, glow=1.0, buzz=0.0, t=0.0, dark=False, msg=None, name=None):
    """a small phone seen from the front (the screen lit): a notification card"""
    jx = math.sin(t * 90) * 4 * buzz
    with Xf(cv, x + jx * s, y, rot=rot + math.sin(t * 70) * 3 * buzz, s=s):
        cv.drawPath(rrect(-62, -128, 124, 256, 22), fill("#000", 0.3 * a, blur=6))
        cv.drawPath(rrect(-60, -126, 120, 252, 20), fill("#16181e", a))
        bg = ["#20283a", "#3a2a4a"] if dark else ["#d8e6ff", "#f6e8ff"]
        cv.drawPath(rrect(-54, -120, 108, 240, 15), fill("#000", a, shader=lin((0, -120), (0, 120), bg)))
        cv.drawPath(rrect(-54, -120, 108, 240, 15), fill("#ffffff", 0.25 * glow * a))
        cv.drawPath(rrect(-16, -114, 32, 9, 4.5), fill("#000", a))
        R.text(cv, "7:01", 0, -64, UI_B, 30, "#ffffff" if dark else "#1a1c22", a=a)
        if msg:
            cv.drawPath(rrect(-48, -30, 96, 54, 10), fill("#ffffff", 0.85 * a))
            cv.drawPath(rrect(-42, -24, 14, 14, 4), fill("#4cd964", a))
            if name:
                rich(cv, name, -24, -12, 11, "#111", UI_B, a=a)
            rich(cv, msg, -42, 12, 11, "#333", UI, a=a)


def sunflower(cv, x, y, s, rot=0.0, a=1.0, t=0.0):
    with Xf(cv, x, y, rot=rot + math.sin(t * 1.3) * 2, s=s):
        st_ = skia.Path()
        st_.moveTo(0, 0)
        st_.quadTo(6, 160, -4, 330)
        cv.drawPath(st_, stroke("#4a7a32", 10, a=a))
        for sd in (-1, 1):
            lf = skia.Path()
            lf.moveTo(0, 150)
            lf.quadTo(sd * 70, 110, sd * 90, 150)
            lf.quadTo(sd * 50, 175, 0, 160)
            cv.drawPath(lf, fill("#5a8a3a", a))
        for k in range(16):
            ang = k * 22.5 + 8 * math.sin(k)
            with Xf(cv, 0, 0, rot=ang):
                cv.drawPath(ellipse(0, -62, 16, 40), fill("#f6c232" if k % 2 else "#f0ae1e", a))
        cv.drawCircle(0, 0, 40, fill("#5a3a1e", a))
        for k in range(14):
            cv.drawCircle(18 * math.cos(k * 2.4) * (k / 14) ** 0.5 * 1.6, 18 * math.sin(k * 2.4) * (k / 14) ** 0.5 * 1.6,
                          3.2, fill("#3a2410", a))


def toast(cv, x, y, s, rot=0.0, a=1.0, burnt=1.0, bite=True):
    with Xf(cv, x, y, rot=rot, s=s):
        crust = mix("#c88a48", "#3a2414", burnt)
        mid = mix("#f0c878", "#5a3a22", burnt)
        sh_ = spline([(-60, 60), (-66, -20), (-50, -62), (0, -74), (50, -62), (66, -20), (60, 60)], tension=0.4)
        if bite:
            b = skia.Path()
            b.addCircle(58, -46, 26)
            sh_ = skia.Op(sh_, b, skia.PathOp.kDifference_PathOp)
        cv.drawPath(sh_, fill(crust, a))
        inner = spline([(-48, 50), (-52, -14), (-40, -50), (0, -60), (40, -50), (52, -14), (48, 50)], tension=0.4)
        if bite:
            inner = skia.Op(inner, b, skia.PathOp.kDifference_PathOp)
        cv.drawPath(inner, fill(mid, a))
        for k in range(7):
            cv.drawCircle(-30 + 60 * hash01(k, 1), -40 + 80 * hash01(k, 2), 6 + 5 * hash01(k, 3),
                          fill("#1a0e08", 0.5 * burnt * a))


# ----------------------------------------------------------------- arms
def _arms(cv, c, s, P, st, who, dx, by, out):
    arms = st.get("arms", "side")
    k = ease_out(clamp(st.get("k", 1.0)))
    t = st.get("t", 0.0)
    sw = 0.96 if who == "zoe" else 1.04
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

    def left_down():
        arm(cv, c, s, L, (-142 * sw + dx, 300), (-132 + dx, 430), P, sl, sl_sh, sl_sh, hand_rot=-172, open_k=0.3)

    case = st.get("case", "#e86a8a" if who == "zoe" else "#3a3e48")
    if arms in ("phone", "laugh"):     # the phone held in front of the chest, its screen to the face
        py = lerp(430, st.get("phone_y", 300), k)
        px = st.get("phone_x", 0.0) + dx
        if arms == "phone":
            sleeve(L, (-150 * sw + dx, 340), (px - 52, py + 70))
        else:
            left_down() if st.get("laugh_hand") == "down" else None
        sleeve(Rr, (150 * sw + dx, 340), (px + 52, py + 70))
        phone_back(cv, *_P(c, s, px, py), s * 0.62, rot=st.get("phone_rot", 0.0), case=case,
                   buzz=st.get("buzz", 0.0), t=t)
        if arms == "phone":
            hand_at((px - 56, py + 76), 34, open_k=0.25)
        hand_at((px + 56, py + 76), -34, flip=True, open_k=0.25)
        out["phone"] = _P(c, s, px, py - 40)
        if arms == "laugh" and st.get("laugh_hand") != "down":      # the other hand to the mouth
            u = st.get("laugh_k", 1.0)
            hd = (-lerp(120, 14, u) + dx, lerp(430, 120, u))
            sleeve(L, (-lerp(150, 116, u) * sw + dx, lerp(330, 300, u)), hd)
            hand_at(hd, lerp(-170, 14, u), open_k=0.15)
        return
    if arms == "ears":                 # both hands over her ears (his singing)
        u = k
        for sd in (-1, 1):
            hd = (sd * lerp(130, 80, u) + dx, lerp(430, 66, u))
            sleeve(L if sd < 0 else Rr, (sd * lerp(150, 186, u) * sw + dx, lerp(330, 236, u)), hd)
            hand_at(hd, sd * lerp(170, 14, u), flip=sd > 0, open_k=0.5)
        return
    if arms == "nod_wave":             # a little hand raised at the chest: hi
        left_down()
        u = k
        hd = (lerp(130, 96, u) + dx, lerp(430, 250, u))
        sleeve(Rr, (150 * sw + dx, 340), hd)
        hand_at(hd, lerp(170, -20, u) + 6 * math.sin(t * 9) * u, flip=True, open_k=0.9)
        return
    if arms == "phone_show":           # holding the phone up, screen out
        left_down()
        u = k
        hd = (lerp(130, 110, u) + dx, lerp(430, 170, u))
        sleeve(Rr, (lerp(150, 190, u) * sw + dx, lerp(330, 300, u)), (hd[0] + 6, hd[1] + 40))
        phone_front(cv, *_P(c, s, hd[0] - 10, hd[1] - 40), s * 0.62, rot=-8, glow=1.0, dark=who == "leo",
                    msg=st.get("show_msg"), name=st.get("show_name"), buzz=st.get("buzz", 0.0), t=t)
        hand_at((hd[0] + 6, hd[1] + 44), -20, flip=True, open_k=0.2)
        return
    if arms == "phone_low":            # one hand, the phone low at the hip, lit (the buzz in his hand)
        left_down()
        py = st.get("phone_y", 400)
        sleeve(Rr, (150 * sw + dx, 330), (110 + dx, py + 20))
        phone_back(cv, *_P(c, s, 96 + dx, py - 30), s * 0.5, rot=-10, case=case, buzz=st.get("buzz", 0.0), t=t)
        hand_at((112 + dx, py + 24), -24, flip=True, open_k=0.2)
        out["phone"] = _P(c, s, 96 + dx, py - 30)
        return
    if arms == "flower":               # a sunflower held at the chest
        left_down()
        u = k
        hd = (lerp(130, 70, u) + dx, lerp(430, 330, u))
        sleeve(Rr, (150 * sw + dx, 330), hd)
        sunflower(cv, *_P(c, s, hd[0] + 40, hd[1] - 160), s * 0.5, rot=-14, t=t)
        hand_at(hd, -60, flip=True, open_k=0.15)
        return
    if arms == "toast":                # a slice of (burnt) toast at the mouth, a mug in the other hand
        u = k
        hd = (lerp(130, 40, u) + dx, lerp(430, 150, u))
        sleeve(Rr, (150 * sw + dx, 330), hd)
        toast(cv, *_P(c, s, hd[0] - 30, hd[1] - 60), s * 0.62, rot=-30)
        hand_at(hd, lerp(170, -10, u), flip=True, open_k=0.2)
        hdl = (-70 + dx, 360)
        sleeve(L, (-150 * sw + dx, 330), hdl)
        cv.drawPath(rrect(*_P(c, s, -110 + dx, 300), 70 * s, 84 * s, 10 * s), fill("#f2efe8"))
        cv.drawPath(rrect(*_P(c, s, -110 + dx, 300), 70 * s, 14 * s, 6 * s), fill("#6a4a32"))
        hand_at(hdl, 70, open_k=0.4)
        return
    TC._arms(cv, c, s, P, st, "ivy" if who == "zoe" else "theo", dx, by, out)


# ----------------------------------------------------------------- the person
def person(cv, x, y, s, st):
    """Zoe or Leo from the waist up (bot) or full length (legs=True).  (x, y)
    the centre of the face, s the scale; st: who, outfit, arms, k, the face
    keys of toon_chars, bot, legs, pose, ph, wet, glint, view"""
    who = st.get("who", "zoe")
    outfit = st.get("outfit") or ("sweat" if who == "zoe" else "hoodie")
    P = pal(who, outfit, st.get("pal_over"))
    female = who == "zoe"
    hs = bsc = s
    t = st.get("t", 0.0)
    st = dict(st, outfit=outfit)
    st.setdefault("blink", blink_curve(t + (1.7 if female else 0.4), 2.9 if female else 2.3))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    out = {}
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    c = (x, y + st.get("bounce", 0.0))
    cb = (x, c[1])
    if st.get("legs"):
        pose = st.get("pose", "stand")
        if st.get("shadow", True):
            fy = cb[1] + {"sit": 1000}.get(pose, 1050) * bsc
            cv.drawPath(ellipse(x + 20 * bsc, fy, 150 * bsc, 26 * bsc), fill("#000", 0.25, blur=14 * bsc))
        bob = -abs(math.sin(2 * math.pi * st.get("ph", 0.0))) * 10 if pose == "walk" else 0.0
        N._legs_n(cv, (cb[0], cb[1] + bob * bsc), bsc, P, pose, st.get("ph", 0.0), st.get("k", 0.0))
        if who == "zoe" and outfit == "dress":
            _skirt(cv, (cb[0], cb[1] + bob * bsc), bsc, P)
    if st.get("view") == "back":
        return _back(cv, c, cb, hs, bsc, P, st, who)
    hb, hf = HAIR[who]
    hb(cv, c, hs, P, st)
    cv.drawPath(rrect(*_P(c, hs, -14 + dx * 0.6, 48), 28 * hs, 52 * hs, 12 * hs), fill(P["skin_sh"]))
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
        if who == "leo":
            glasses(cv, c, hs, P, st)
        if st.get("tear", 0.0) > 0.4:
            K.D._tear_track(cv, c, hs, st)
    _arms(cv, cb, bsc, P, st, who, dx, by, out)
    out["head"] = c
    out["hs"] = hs
    return out


def _skirt(cv, c, s, P):
    """the dress below the waist, to the knee"""
    sk = poly([_P(c, s, -112, 420), _P(c, s, 112, 420), _P(c, s, 150, 700), _P(c, s, -150, 700)])
    cv.drawPath(sk, fill(P["top"], shader=lin(_P(c, s, 0, 420), _P(c, s, 0, 700), [P["top"], P["top_sh"]])))
    for k in range(5):
        cv.drawLine(*_P(c, s, -80 + 40 * k, 440), *_P(c, s, -110 + 55 * k, 696), stroke(P["top_sh"], 2 * s, a=0.5))


def _back(cv, c, cb, hs, bsc, P, st, who):
    """from behind: the body, the back of the head (her bun)"""
    t = st.get("t", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    bot = st.get("bot", 440)
    col, col_sh = P["top"], P["top_sh"]
    sw = 0.96 if who == "zoe" else 1.04
    pts = [(-30, 86 + by), (-88 * sw, 104 + by), (-124 * sw, 160 + by), (-128 * sw, bot - 40), (-124 * sw, bot),
           (0, bot + 4), (124 * sw, bot), (128 * sw, bot - 40), (124 * sw, 160 + by), (88 * sw, 104 + by), (30, 86 + by)]
    body = spline([_P(cb, bsc, px, py) for px, py in pts], tension=0.4)
    cv.drawPath(body, fill(col, shader=lin(_P(cb, bsc, 0, 90), _P(cb, bsc, 0, bot), [col, col_sh])))
    for q in (-1, 1):
        a_ = skia.Path()
        a_.moveTo(*_P(cb, bsc, q * 100 * sw, 150 + by))
        a_.lineTo(*_P(cb, bsc, q * 140 * sw, 300))
        a_.lineTo(*_P(cb, bsc, q * 132, 430))
        cv.drawPath(a_, stroke(shade(col, 0.8), 52 * bsc))
        cv.drawPath(a_, stroke(col, 44 * bsc))
        cv.drawPath(ellipse(*_P(cb, bsc, q * 132, 452), 22 * bsc, 28 * bsc), fill(P["skin_sh"]))
    cv.drawPath(rrect(*_P(c, hs, -18, 30), 36 * hs, 60 * hs, 14 * hs), fill(P["skin_sh"]))
    hp = _hair_fill(c, hs, P, -110, 60)
    if who == "zoe":
        hair = [(-60, -40), (-62, 10), (-50, 40), (0, 46), (50, 40), (62, 10), (60, -40), (40, -90), (0, -104),
                (-40, -90)]
    else:
        hair = [(-66, -40), (-70, 10), (-60, 34), (0, 40), (60, 34), (70, 10), (66, -40), (50, -96), (0, -116),
                (-50, -96)]
    cv.drawPath(spline([_P(c, hs, px, py) for px, py in hair], tension=0.4), hp)
    if who == "zoe":
        _zoe_hair_back(cv, c, hs, P, dict(st, turn=0.0))
    return {"head": c, "hs": hs}


def feet_to_face(fy, s, pose="stand"):
    low = {"stand": 1030, "walk": 1030, "sit": 790}[pose]
    return fy - low * s


# ================================================================= text with emoji
_fonts = {}


def _font(path, size):
    k = (path, round(size, 2))
    if k not in _fonts:
        _fonts[k] = skia.Font(skia.Typeface.MakeFromFile(path), size)
    return _fonts[k]


def _runs(s):
    """split into (text, is_emoji) runs"""
    out = []
    for ch in s:
        o = ord(ch)
        em = o >= 0x1F000 or 0x2600 <= o <= 0x27BF or o in (0xFE0F, 0x200D, 0x2764)
        if out and out[-1][1] == em:
            out[-1][0] += ch
        else:
            out.append([ch, em])
    return out


def rich_width(s, size, path=UI):
    w = 0.0
    for txt, em in _runs(s):
        if em:
            w += _font(EMOJI, size * 0.92).measureText(txt.replace("️", ""))
        else:
            w += _font(path, size).measureText(txt)
    return w


def rich(cv, s, x, y, size, col, path=UI, a=1.0):
    """text with colour emoji; (x, y) the left end of the baseline"""
    for txt, em in _runs(s):
        if em:
            txt = txt.replace("️", "")
            f = _font(EMOJI, size * 0.92)
            p = skia.Paint(AntiAlias=True)
            p.setAlphaf(a)
            cv.drawString(txt, x, y + size * 0.06, f, p)
            x += f.measureText(txt)
        else:
            f = _font(path, size)
            cv.drawString(txt, x, y, f, fill(col, a))
            x += f.measureText(txt)
    return x


def wrap(s, size, maxw, path=UI):
    words = []
    for w in s.split(" "):                # an emoji sticks to the word before it
        if words and all(em for _, em in _runs(w)):
            words[-1] += " " + w
        else:
            words.append(w)
    lines, cur = [], ""
    for w in words:
        tst = (cur + " " + w).strip()
        if rich_width(tst, size, path) <= maxw or not cur:
            cur = tst
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ================================================================= the phone (a chat app drawn from scratch)
THEMES = {
    "light": dict(bg="#ffffff", head="#f6f6f8", txt="#111114", sub="#8a8a92", them="#e9e9ed", them_txt="#111114",
                  me=("#5a8cff", "#3a66f0"), me_txt="#ffffff", kb="#d1d4da", key="#ffffff", key_sh="#8c9098",
                  key_txt="#111114", key2="#adb2bc", field="#ffffff", field_line="#d0d0d6", line="#e2e2e6",
                  body="#20222a", sel="#e4e8f4"),
    "dark": dict(bg="#000000", head="#141416", txt="#f2f2f4", sub="#8a8a92", them="#2a2a2e", them_txt="#f2f2f4",
                 me=("#3ad070", "#24b050"), me_txt="#ffffff", kb="#2a2a2e", key="#5a5a60", key_sh="#141416",
                 key_txt="#ffffff", key2="#3c3c42", field="#1c1c1e", field_line="#3a3a3e", line="#26262a",
                 body="#2e3036", sel="#1e2230"),
}
SCR_W, SCR_H = 560, 1200                 # the screen, in phone units (the phone 600 x 1240)
FS, LH, MAXW = 33, 42, 372               # bubble font size, line height, max text width


def _status_bar(cv, th, st):
    R.text(cv, st.get("clock", "2:04"), -196, -552, UI_B, 28, th["txt"], align="center")
    cv.drawPath(rrect(-66, -588, 132, 38, 19), fill("#000"))
    x = 150
    for k in range(4):                    # the signal bars
        h = 8 + 5 * k
        cv.drawPath(rrect(x + 9 * k, -548 - h, 6, h, 1.5), fill(th["txt"]))
    wf = skia.Path()                      # wifi
    for r_, w_ in ((20, 4), (13, 4), (6, 4)):
        p = skia.Path()
        p.addArc(skia.Rect.MakeLTRB(206 - r_, -556 - r_, 206 + r_, -556 + r_), 225, 90)
        cv.drawPath(p, stroke(th["txt"], w_, cap="round"))
    cv.drawPath(rrect(226, -572, 40, 20, 5), stroke(th["txt"], 2.2, a=0.5))
    cv.drawPath(rrect(229, -569, 34 * st.get("battery", 0.62), 14, 3), fill(th["txt"]))
    cv.drawPath(rrect(267, -566, 3, 8, 1.5), fill(th["txt"], 0.5))


def _avatar(cv, x, y, r, st, th):
    cols = st.get("avatar_cols", ("#a8b0c0", "#7c8496"))
    cv.drawCircle(x, y, r, fill(cols[1], shader=lin((x, y - r), (x, y + r), list(cols))))
    av = st.get("avatar", "")
    if st.get("avatar_img") is not None:
        st["avatar_img"](cv, x, y, r)
    elif av:
        w = rich_width(av, r * 1.0)
        rich(cv, av, x - w / 2, y + r * 0.36, r * 1.0, "#ffffff", UI_B)


def _header(cv, th, st):
    cv.drawRect(skia.Rect.MakeLTRB(-280, -600, 280, -392), fill(th["head"], 0.96))
    cv.drawLine(-280, -392, 280, -392, stroke(th["line"], 2))
    ch = skia.Path()                      # back
    ch.moveTo(-236, -500)
    ch.lineTo(-252, -482)
    ch.lineTo(-236, -464)
    cv.drawPath(ch, stroke("#3a78f6" if st.get("theme", "light") == "light" else "#4a8cff", 5, cap="round"))
    if st.get("unread"):
        cv.drawPath(rrect(-232, -498, 44, 32, 16), fill("#3a78f6"))
        R.text(cv, str(st["unread"]), -210, -474, UI_B, 22, "#ffffff")
    _avatar(cv, 0, -478, 40, st, th)
    name = st.get("name", "")
    ne = st.get("name_edit")              # renaming: the new name types on, a caret
    if ne is not None:
        name = ne
    fs = 24
    w = rich_width(name, fs, UI_B)
    rich(cv, name, -w / 2 - 6, -412, fs, th["txt"], UI_B)
    if ne is not None and (st.get("t", 0) * 2.2) % 1 < 0.6:
        cv.drawRect(skia.Rect.MakeXYWH(w / 2 - 4, -434, 3, 28), fill("#3a78f6"))
    gt = skia.Path()
    gt.moveTo(w / 2 + 4, -428)
    gt.lineTo(w / 2 + 10, -421)
    gt.lineTo(w / 2 + 4, -414)
    if ne is None:
        cv.drawPath(gt, stroke(th["sub"], 2.6, cap="round"))


def _bubble_path(x0, y0, w, h, me, tail):
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 30, 30))
    if tail:
        t_ = skia.Path()
        if me:
            xr = x0 + w
            t_.moveTo(xr - 22, y0 + h - 30)
            t_.quadTo(xr - 4, y0 + h - 8, xr + 12, y0 + h)
            t_.quadTo(xr - 14, y0 + h + 2, xr - 34, y0 + h - 8)
        else:
            t_.moveTo(x0 + 22, y0 + h - 30)
            t_.quadTo(x0 + 4, y0 + h - 8, x0 - 12, y0 + h)
            t_.quadTo(x0 + 14, y0 + h + 2, x0 + 34, y0 + h - 8)
        t_.close()
        p = skia.Op(p, t_, skia.PathOp.kUnion_PathOp)
    return p


def _measure(m):
    """height of a thread entry (unscaled)"""
    if m.get("sep"):
        return 56
    if m.get("typing"):
        return 74
    lines = wrap(m["txt"], FS, MAXW)
    h = len(lines) * LH + 26
    if m.get("receipt"):
        h += 32
    return h


def _draw_entry(cv, m, y_bot, th, st, k):
    """draw one entry whose bottom is at y_bot; k its pop-in (0..1)"""
    t = st.get("t", 0.0)
    if m.get("sep"):
        a = clamp(k * 2)
        w = rich_width(m["sep"], 21, UI)
        rich(cv, m["sep"], -w / 2, y_bot - 20, 21, th["sub"], UI, a=a)
        return
    me = m.get("me", False)
    bk = 1.0 + 0.12 * math.sin(math.pi * clamp(k)) * (1 - clamp(k))    # a little overshoot
    sc = lerp(0.35, 1.0, ease_out(clamp(k * 1.4))) * bk
    a = clamp(k * 2.5)
    if m.get("typing"):
        w, h = 104, 62
        x0 = -258
        y0 = y_bot - h - 6
        with Xf(cv, x0, y0 + h, s=sc):
            cv.translate(-x0, -(y0 + h))
            cv.drawPath(_bubble_path(x0, y0, w, h, False, True), fill(th["them"], a))
            for d in range(3):
                ph = (t * 2.2 - d * 0.18) % 1.0
                yy = -8 * max(0.0, math.sin(ph * 2 * math.pi)) if ph < 0.5 else 0
                cv.drawCircle(x0 + 30 + 22 * d, y0 + h / 2 + yy, 8.5,
                              fill(th["sub"], a * (0.55 + 0.45 * (yy < -2))))
        return
    lines = wrap(m["txt"], FS, MAXW)
    tw = max(rich_width(ln, FS) for ln in lines)
    big = m.get("big", False) and len(lines) == 1 and all(_runs(lines[0])[i][1] for i in range(len(_runs(lines[0]))))
    w = tw + 50
    h = len(lines) * LH + 26
    yb = y_bot - (32 if m.get("receipt") else 0)
    y0 = yb - h
    x0 = 262 - w if me else -262
    ox = x0 + w if me else x0
    hl = m.get("hl", 0.0)
    with Xf(cv, ox, yb, s=sc):
        cv.translate(-ox, -yb)
        path = _bubble_path(x0, y0, w, h, me, m.get("tail", True))
        if hl > 0:
            cv.drawPath(path, fill("#ffd84a", 0.55 * hl * a, blur=18))
        if me:
            c0, c1 = m.get("col", th["me"])
            cv.drawPath(path, fill(c0, a, shader=lin((0, y0), (0, y0 + h), [c0, c1])))
        else:
            cv.drawPath(path, fill(m.get("col", th["them"]), a))
        col = th["me_txt"] if me else th["them_txt"]
        for i, ln in enumerate(lines):
            rich(cv, ln, x0 + 25, y0 + 13 + LH * (i + 1) - 11, FS, col, UI, a=a)
        if big:
            pass
    if m.get("receipt"):
        rc = m["receipt"]
        w2 = rich_width(rc, 20, UI_B)
        rich(cv, rc, 258 - w2, y_bot - 6, 20, th["sub"], UI_B, a=clamp(m.get("rk", 1.0)) * a)
    if m.get("react"):                    # a tapback (a heart) on the corner
        rk = ease_out(clamp(m.get("react_k", 1.0)))
        if rk > 0:
            cx = x0 + 4 if me else x0 + w - 4
            with Xf(cv, cx, y0 - 4, s=lerp(0.2, 1.0, rk)):
                cv.drawCircle(0, 0, 26, fill(th["them"] if me else th["me"][0], a))
                cv.drawCircle(0, 0, 26, stroke(th["bg"], 4, a=a))
                ww = rich_width(m["react"], 26)
                rich(cv, m["react"], -ww / 2, 9, 26, "#fff", UI_B, a=a)


def _keyboard(cv, th, st, top):
    cv.drawRect(skia.Rect.MakeLTRB(-280, top, 280, 600), fill(th["kb"]))
    rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
    kw, kh, gx = 48, 74, 7.6
    pressed = st.get("key")
    for r_, row in enumerate(rows):
        n = len(row)
        x = -(n * kw + (n - 1) * gx) / 2
        y = top + 18 + r_ * (kh + 16)
        for ch in row:
            on = pressed == ch
            cv.drawPath(rrect(x, y + 2, kw, kh, 8), fill(th["key_sh"], 0.6))
            cv.drawPath(rrect(x, y, kw, kh, 8), fill(th["key2"] if on else th["key"]))
            R.text(cv, ch, x + kw / 2, y + kh / 2 + 11, UI_R, 32, th["key_txt"])
            if on:                         # the pop-up over the pressed key
                cv.drawPath(rrect(x - 8, y - 92, kw + 16, 100, 14), fill(th["key"]))
                cv.drawPath(rrect(x - 8, y - 92, kw + 16, 100, 14), stroke(th["key_sh"], 1.5, a=0.4))
                R.text(cv, ch, x + kw / 2, y - 26, UI_R, 46, th["key_txt"])
            x += kw + gx
    y = top + 18 + 3 * (kh + 16)
    cv.drawPath(rrect(-266, y, 100, kh, 8), fill(th["key2"]))
    R.text(cv, "123", -216, y + kh / 2 + 9, UI_R, 26, th["key_txt"])
    cv.drawPath(rrect(-156, y, 300, kh, 8), fill(th["key"]))
    R.text(cv, "space", -6, y + kh / 2 + 9, UI_R, 26, th["key_txt"])
    cv.drawPath(rrect(154, y, 112, kh, 8), fill(th["key2"]))
    R.text(cv, "return", 210, y + kh / 2 + 9, UI_R, 24, th["key_txt"])
    for sd, lab in ((-1, "⇧"), (1, "⌫")):
        cv.drawPath(rrect(-266 if sd < 0 else 196, top + 18 + 2 * (kh + 16), 70, kh, 8), fill(th["key2"]))
    cv.drawPath(rrect(-60, 584, 120, 8, 4), fill(th["txt"], 0.8))


def _input(cv, th, st, ybar):
    """the text field above the keyboard: draft text, caret, the send arrow"""
    cv.drawRect(skia.Rect.MakeLTRB(-280, ybar - 96, 280, ybar), fill(th["bg"]))
    cv.drawCircle(-238, ybar - 48, 26, fill(th["kb"]))
    cv.drawLine(-250, ybar - 48, -226, ybar - 48, stroke(th["sub"], 3.4, cap="round"))
    cv.drawLine(-238, ybar - 60, -238, ybar - 36, stroke(th["sub"], 3.4, cap="round"))
    cv.drawPath(rrect(-200, ybar - 80, 466, 64, 32), fill(th["field"]))
    cv.drawPath(rrect(-200, ybar - 80, 466, 64, 32), stroke(th["field_line"], 2))
    draft = st.get("draft", "")
    t = st.get("t", 0.0)
    if draft:
        fs = 29
        w = rich_width(draft, fs)
        x0 = -176 - max(0.0, w - 370)
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(-196, ybar - 80, 210, ybar - 16))
        rich(cv, draft, x0, ybar - 38, fs, th["txt"], UI)
        cv.restore()
        if (t * 2.0) % 1 < 0.6:
            cv.drawRect(skia.Rect.MakeXYWH(min(x0 + w + 3, 206), ybar - 70, 3, 44), fill("#3a78f6"))
        cv.drawCircle(234, ybar - 48, 25, fill(th["me"][1]))
        ar = skia.Path()
        ar.moveTo(234, ybar - 34)
        ar.lineTo(234, ybar - 62)
        ar.moveTo(222, ybar - 50)
        ar.lineTo(234, ybar - 62)
        ar.lineTo(246, ybar - 50)
        cv.drawPath(ar, stroke("#ffffff", 4.4, cap="round"))
    else:
        R.text(cv, st.get("placeholder", "Text Message"), -176, ybar - 38, UI_R, 28, th["sub"], align="left")
        if st.get("caret") and (t * 2.0) % 1 < 0.6:
            cv.drawRect(skia.Rect.MakeXYWH(-180, ybar - 70, 3, 44), fill("#3a78f6"))


def _thread(cv, th, st, y_bot):
    msgs = st.get("msgs", [])
    y = y_bot - st.get("pad", 18)
    for m in reversed(msgs):
        k = m.get("k", 1.0)
        if k <= 0:
            continue
        h = _measure(m) + (6 if m.get("sep") else 12)
        _draw_entry(cv, m, y, th, st, k)
        y -= h * ease_out(clamp(k * 1.6))
        if y < -420:
            break


def _list(cv, th, st):
    """the conversations list"""
    R.text(cv, "Messages", -248, -440, UI_B, 54, th["txt"], align="left")
    cv.drawPath(rrect(-252, -410, 504, 54, 14), fill(th["kb"], 0.6))
    R.text(cv, "Search", -208, -373, UI_R, 26, th["sub"], align="left")
    y = -340
    for i, row in enumerate(st.get("rows", [])):
        sel = row.get("sel", 0.0)
        if sel > 0:
            cv.drawRect(skia.Rect.MakeLTRB(-280, y, 280, y + 130), fill(th["sel"], sel))
        cols = row.get("cols", ("#a8b0c0", "#7c8496"))
        cv.drawCircle(-204, y + 65, 46, fill(cols[1], shader=lin((0, y + 20), (0, y + 110), list(cols))))
        if row.get("av"):
            w = rich_width(row["av"], 40)
            rich(cv, row["av"], -204 - w / 2, y + 80, 40, "#fff", UI_B)
        nx = rich(cv, row["name"], -142, y + 52, 29, th["txt"], UI_B)
        if row.get("tag"):
            ta = row.get("tag_a", 1.0)
            tw_ = rich_width(row["tag"], 20, UI_B) + 22
            cv.drawPath(rrect(nx + 12, y + 28, tw_, 32, 16), fill(row.get("tag_col", "#ff4a5a"), ta))
            rich(cv, row["tag"], nx + 23, y + 51, 20, "#ffffff", UI_B, a=ta)
        pv = row.get("prev", "")
        lines = wrap(pv, 24, 380, UI_R)[:2]
        for j, ln in enumerate(lines):
            rich(cv, ln, -142, y + 86 + 30 * j, 24, th["sub"], UI_R)
        R.text(cv, row.get("when", ""), 258, y + 50, UI_R, 22, th["sub"], align="right")
        if row.get("dot"):
            cv.drawCircle(-268, y + 65, 9, fill("#3a78f6"))
        cv.drawLine(-142, y + 130, 280, y + 130, stroke(th["line"], 1.5))
        y += 132


def phone_screen(cv, st):
    """draw the screen in phone units (centre at 0, 0; the screen
    560 x 1200).  st: theme, mode ('thread' | 'list'), clock, name, avatar,
    msgs [{txt, me, k, receipt, react, sep, typing}], kb (0..1), draft,
    key, caret, rows (list mode), banner (name, msg, k)"""
    th = THEMES[st.get("theme", "light")]
    scr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-280, -600, 280, 600), 64, 64)
    cv.save()
    cv.clipRRect(scr, True)
    cv.drawRect(skia.Rect.MakeLTRB(-280, -600, 280, 600), fill(th["bg"]))
    mode = st.get("mode", "thread")
    if mode == "list":
        _list(cv, th, st)
        _status_bar(cv, th, st)
    else:
        kb = ease_io(clamp(st.get("kb", 0.0)))
        top = 600 - 470 * kb
        ybar = top if kb > 0.01 else 560
        _thread(cv, th, st, ybar - 96)
        _header(cv, th, st)
        _status_bar(cv, th, st)
        _input(cv, th, st, ybar)
        if kb > 0.01:
            _keyboard(cv, th, st, top)
        else:
            cv.drawPath(rrect(-60, 584, 120, 8, 4), fill(th["txt"], 0.8))
    bn = st.get("banner")
    if bn:
        name, msg, k = bn
        k = ease_out(clamp(k))
        y0 = lerp(-760, -584, k)
        cv.drawPath(rrect(-264, y0 + 4, 528, 132, 34), fill("#000", 0.25, blur=10))
        cv.drawPath(rrect(-264, y0, 528, 132, 34), fill("#f4f4f6" if th is THEMES["light"] else "#2c2c30", 0.97))
        cv.drawPath(rrect(-240, y0 + 30, 72, 72, 18), fill("#38c45a"))
        bub = _bubble_path(-226, y0 + 46, 44, 34, False, True)
        cv.drawPath(bub, fill("#ffffff"))
        rich(cv, name, -150, y0 + 58, 26, th["txt"], UI_B)
        R.text(cv, "now", 244, y0 + 56, UI_R, 22, th["sub"], align="right")
        rich(cv, msg, -150, y0 + 100, 26, th["txt"], UI)
    glow = st.get("dim", 0.0)
    if glow > 0:
        cv.drawRect(skia.Rect.MakeLTRB(-280, -600, 280, 600), fill("#000", glow))
    cv.restore()


def phone(cv, x, y, s, st, rot=0.0):
    """the whole phone (body, buttons, the screen); (x, y) its centre"""
    th = THEMES[st.get("theme", "light")]
    case = st.get("case")
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-306, -616, 612, 1252, 92), fill("#000", 0.45, blur=30))
        if case:
            cv.drawPath(rrect(-312, -632, 624, 1264, 96), fill(case))
        cv.drawPath(rrect(-300, -620, 600, 1240, 88), fill("#30323a", shader=lin((-300, 0), (300, 0),
                                                                                  ["#5a5e68", "#2a2c32", "#5a5e68"],
                                                                                  [0, 0.5, 1])))
        cv.drawPath(rrect(-292, -612, 584, 1224, 82), fill("#08080a"))
        for yy, hh in ((-380, 70), (-280, 110), (-150, 110)):
            cv.drawPath(rrect(-306, yy, 8, hh, 3), fill("#44464e"))
        cv.drawPath(rrect(298, -300, 8, 160, 3), fill("#44464e"))
        phone_screen(cv, st)
        sh = skia.Path()                  # a sheen on the glass
        sh.moveTo(-280, -600)
        sh.lineTo(-40, -600)
        sh.lineTo(-280, -200)
        sh.close()
        cv.drawPath(sh, fill("#ffffff", 0.025 * (1 - st.get("dim", 0.0))))


def close_thumbs(cv, x, y, s, P, side="both", tap=None, t=0.0, sleeve=None, sleeve_sh=None, behind=False):
    """hands holding a phone (centre x, y; phone units scaled by s): the
    fingers peeking round its sides (behind=True) or the thumbs over the
    screen and the sleeves (behind=False).  tap: (u, v) where the right
    thumb's tip is, in phone units, or None to rest"""
    sk, sk_sh, sk_dk = P["skin"], P["skin_sh"], P["skin_dk"]
    sl = sleeve or P["sleeve"]
    sl_sh = sleeve_sh or P["sleeve_sh"]
    with Xf(cv, x, y, s=s):
        if behind:                        # fingertips round the sides
            for sd in (-1, 1):
                for k in range(3 if sd > 0 else 2):
                    fy = 150 + 92 * k + (46 if sd < 0 else 0)
                    cv.drawPath(rrect(sd * 304 - 24, fy, 48, 76, 24), fill(sk_sh))
                    cv.drawPath(rrect(sd * 304 - 20 + sd * 3, fy + 4, 40, 66, 20), fill(sk))
            return
        for sd in (-1, 1):
            if side != "both" and (side == "left") != (sd < 0):
                continue
            # the palm and the sleeve under the phone's bottom corner
            cv.drawPath(spline([(sd * 420, 980), (sd * 360, 640), (sd * 300, 520), (sd * 250, 560), (sd * 200, 760),
                                (sd * 220, 980)], tension=0.4), fill(sk_sh))
            cv.drawPath(spline([(sd * 410, 980), (sd * 350, 650), (sd * 296, 536), (sd * 256, 570), (sd * 212, 760),
                                (sd * 232, 980)], tension=0.4), fill(sk))
            cv.drawPath(rrect(sd * 330 - 150, 860, 300, 400, 80), fill(sl_sh))
            cv.drawPath(rrect(sd * 330 - 140, 870, 280, 400, 70), fill(sl))
            # the thumb
            if sd > 0 and tap is not None:
                tx, ty = tap
            else:
                tx, ty = sd * 205, 560 if sd < 0 else 540
            base = (sd * 310, 720)
            th_ = skia.Path()
            th_.moveTo(*base)
            mx, my = (base[0] + tx) / 2 + sd * 40, (base[1] + ty) / 2 + 30
            th_.quadTo(mx, my, tx, ty)
            cv.drawPath(th_, stroke(sk_sh, 74, cap="round"))
            cv.drawPath(th_, stroke(sk, 64, cap="round"))
            ang = math.degrees(math.atan2(ty - my, tx - mx))
            with Xf(cv, tx, ty, rot=ang + 90):
                cv.drawPath(rrect(-20, -14, 40, 46, 18), fill(mix(sk, "#ffffff", 0.35), 0.9))
                cv.drawPath(rrect(-20, -14, 40, 46, 18), stroke(sk_dk, 2, a=0.3))


# ================================================================= the building: floor 4 cut open
WALL_X, WALL_W = 540.0, 40.0             # the ONE wall between 4B and 4C
FLOOR_Y, CEIL_Y, SLAB = 1300.0, 560.0, 60.0
FLOOR_H = 800.0                           # floor to floor
LEFT_X, RIGHT_X = -560.0, 1640.0          # inside faces of the outer walls
GROUND_Y = FLOOR_Y + 3 * FLOOR_H          # floor 1's floor: the street
HER_BED = (250.0, 516.0)
HIS_BED = (564.0, 830.0)
HER_WIN = (316.0, 506.0)
HIS_WIN = (574.0, 764.0)
WIN_Y = (640.0, 880.0)
MATTRESS_Y = 1158.0
HER_X, HIS_X = 400.0, 680.0               # where they sit up in bed
BED_S = 0.42
SHOWER = (1400.0, 1620.0)
TOASTER = (-300.0, 990.0)

SKY = {"night": dict(sky=["#05081a", "#101a3a", "#26325e"], stars=1.0, moon=1.0, city="#0c1228", win="#ffd27a",
                     win_k=0.8),
       "dawn": dict(sky=["#24305e", "#8a6a9a", "#f0a080"], stars=0.2, moon=0.4, city="#2a2a48", win="#ffd27a",
                    win_k=0.4),
       "day": dict(sky=["#5a9ae0", "#8cc0f0", "#cfe6fa"], stars=0.0, moon=0.0, city="#8aa0c0", win="#dfe8f2",
                   win_k=0.0),
       "dusk": dict(sky=["#2a2a5a", "#c0607a", "#f4b070"], stars=0.1, moon=0.0, city="#3a2a4a", win="#ffd27a",
                    win_k=0.6)}


def _sky(cv, cam, S, t, st):
    with cam.layer(cv, 0.2):
        cv.drawRect(skia.Rect.MakeLTRB(-6000, -6000, 8000, 9000), fill("#000", shader=lin(
            (0, -1200), (0, 2400), S["sky"])))
        if S["stars"] > 0:
            for i in range(160):
                x = -1600 + 3800 * hash01(i, 71)
                y = -1400 + 3400 * hash01(i, 72)
                tw = 0.6 + 0.4 * math.sin(t * (1 + 2 * hash01(i, 73)) + i)
                cv.drawCircle(x, y, 1.6 + 2.2 * hash01(i, 74), fill("#ffffff", S["stars"] * tw * 0.8))
    with cam.layer(cv, 0.55):               # the city behind
        for i in range(40):
            x0 = -2400 + 160 * i + 60 * hash01(i, 81)
            w = 120 + 120 * hash01(i, 82)
            h = 500 + 1400 * hash01(i, 83) ** 1.5
            top = GROUND_Y - h - 200
            cv.drawRect(skia.Rect.MakeLTRB(x0, top, x0 + w, GROUND_Y + 600), fill(S["city"]))
            if S["win_k"] > 0:
                for r_ in range(int(h // 90)):
                    for c_ in range(int(w // 50)):
                        if hash01(i, r_, c_) < 0.3:
                            cv.drawRect(skia.Rect.MakeXYWH(x0 + 14 + 50 * c_, top + 30 + 90 * r_, 20, 30),
                                        fill(S["win"], S["win_k"] * (0.5 + 0.5 * hash01(i, r_, c_, 2))))
            if i == 31:                      # a water tower on one roof
                cv.drawRect(skia.Rect.MakeXYWH(x0 + w / 2 - 50, top - 150, 100, 110), fill(shade(S["city"], 1.3)))
                cv.drawPath(poly([(x0 + w / 2 - 60, top - 150), (x0 + w / 2 + 60, top - 150),
                                  (x0 + w / 2, top - 200)]), fill(shade(S["city"], 1.3)))
                for q in (-40, 40):
                    cv.drawLine(x0 + w / 2 + q, top - 40, x0 + w / 2 + q * 1.2, top, stroke(shade(S["city"], 1.3), 8))
    tower(cv, cam, S, t, st)
    with cam.layer(cv, 0.98):               # the moon: right behind the wall, half in each window
        if S["moon"] > 0:
            cv.drawCircle(WALL_X, 730, 260, fill("#c8d8ff", 0.25 * S["moon"], blur=80))
            cv.drawCircle(WALL_X, 730, 112, fill("#f6f2e0", S["moon"]))
            for (mx, my, mr) in ((-70, -30, 20), (74, 34, 16), (64, -46, 12), (-62, 44, 12)):
                cv.drawCircle(WALL_X + mx, 730 + my, mr, fill("#d8d2bc", 0.7 * S["moon"]))


TOWER = (1400.0, -500.0)                    # the phone mast on the hill (depth 0.6)


def tower(cv, cam, S, t, st):
    with cam.layer(cv, 0.6):
        x, y = TOWER
        col = shade(S["city"], 0.7)
        cv.drawPath(ellipse(x, GROUND_Y + 200, 1300, 700), fill(shade(S["city"], 0.85)))
        for sd in (-1, 1):
            cv.drawLine(x + sd * 140, GROUND_Y - 300, x + sd * 16, y, stroke(col, 14))
        for k in range(12):
            yy = y + (GROUND_Y - 300 - y) * k / 12
            w_ = 16 + 124 * k / 12
            yy2 = y + (GROUND_Y - 300 - y) * (k + 1) / 12
            w2 = 16 + 124 * (k + 1) / 12
            cv.drawLine(x - w_, yy, x + w2, yy2, stroke(col, 6))
            cv.drawLine(x + w_, yy, x - w2, yy2, stroke(col, 6))
        for k in range(3):
            cv.drawRect(skia.Rect.MakeXYWH(x - 40 - 10 * k, y + 60 + 120 * k, 24, 90), fill(col))
            cv.drawRect(skia.Rect.MakeXYWH(x + 16 + 10 * k, y + 60 + 120 * k, 24, 90), fill(col))
        blink = 1.0 if (t % 1.6) < 0.8 else 0.25
        cv.drawCircle(x, y - 20, 60, fill("#ff3030", 0.35 * blink, blur=24))
        cv.drawCircle(x, y - 20, 14, fill("#ff5050", blink))
        pulse = st.get("tower_pulse", 0.0)
        if pulse > 0:
            for k in range(3):
                ph = (t * 1.2 + k / 3) % 1.0
                p = skia.Path()
                p.addCircle(x, y - 20, 60 + 400 * ph)
                cv.drawPath(p, stroke("#9ad0ff", 10, a=pulse * (1 - ph) * 0.8))


def _section(cv, l, t_, r, b, a=1.0):
    """a cut face (walls and slabs): plaster grey with hatching"""
    cv.drawRect(skia.Rect.MakeLTRB(l, t_, r, b), fill("#d6d0c6", a))
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(l, t_, r, b))
    k = l - (b - t_) - ((l - (b - t_)) % 28)
    while k < r:
        cv.drawLine(k, b, k + (b - t_), t_, stroke("#b4ab9e", 2.2, a=a))
        k += 28
    cv.restore()
    cv.drawRect(skia.Rect.MakeLTRB(l, t_, r, b), stroke("#8a8276", 3, a=a))


def _planks(cv, l, r, y, col):
    cv.drawRect(skia.Rect.MakeLTRB(l, y - 40, r, y), fill(shade(col, 0.9)))
    cv.drawRect(skia.Rect.MakeLTRB(l, y - 40, r, y - 34), fill(shade(col, 0.75)))
    x = l
    i = 0
    while x < r:
        cv.drawLine(x, y - 34, x - 14, y, stroke(shade(col, 0.78), 2))
        x += 90 + 40 * hash01(i, 5)
        i += 1


def _window(cv, x0, x1, y0, y1, frame="#f4f0ea", curtains=None, sill=True, blinds=0.0, cur_out=(40, 40)):
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 14, y0 - 14, x1 + 14, y1 + 14), fill(frame))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 14, y0 - 14, x1 + 14, y1 + 14), stroke(shade(frame, 0.8), 3))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), stroke(shade(frame, 0.85), 3))
    mx = (x0 + x1) / 2
    cv.drawRect(skia.Rect.MakeLTRB(mx - 6, y0, mx + 6, y1), fill(frame))
    cv.drawRect(skia.Rect.MakeLTRB(x0, (y0 + y1) / 2 - 5, x1, (y0 + y1) / 2 + 5), fill(frame))
    if sill:
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 28, y1 + 12, x1 + 28, y1 + 28), fill(shade(frame, 0.92)))
    if curtains:
        c0, c1 = curtains
        for sd in (-1, 1):
            xa = x0 - cur_out[0] if sd < 0 else x1 + cur_out[1]
            xb = x0 + 20 if sd < 0 else x1 - 20
            p = skia.Path()
            p.moveTo(xa, y0 - 40)
            p.lineTo(xb, y0 - 40)
            p.quadTo((xa + xb) / 2 + sd * 10, (y0 + y1) / 2, xb - sd * 10, y1 + 40)
            p.lineTo(xa, y1 + 40)
            p.close()
            cv.drawPath(p, fill(c0, shader=lin((xa, 0), (xb, 0), [c1, c0, c1, c0])))
        cv.drawLine(x0 - cur_out[0] - 20, y0 - 40, x1 + cur_out[1] + 4, y0 - 40, stroke("#8a7a6a", 6, cap="round"))


def _win_holes(x0, x1, y0, y1):
    return skia.Rect.MakeLTRB(x0, y0, x1, y1)


def _bed_back(cv, x0, x1, head, pillow, cover):
    """the headboard and the pillows (behind the sitter)"""
    cv.drawPath(rrect(x0, 990, x1 - x0, 200, 40), fill(shade(head, 0.85)))
    cv.drawPath(rrect(x0 + 8, 998, x1 - x0 - 16, 184, 34), fill(head))
    for k in range(3):
        cv.drawLine(x0 + (x1 - x0) * (k + 1) / 4, 1010, x0 + (x1 - x0) * (k + 1) / 4, 1150,
                    stroke(shade(head, 0.85), 3))
    for sd in (-1, 1):
        cx = (x0 + x1) / 2 + sd * (x1 - x0) * 0.22
        cv.drawPath(ellipse(cx, 1120, (x1 - x0) * 0.24, 46), fill(shade(pillow, 0.85)))
        cv.drawPath(ellipse(cx, 1114, (x1 - x0) * 0.23, 40), fill(pillow))


def _duvet(cv, x0, x1, top, col, col2, pattern="dots", knees=True):
    """the duvet over the sitter's legs, falling off the foot of the bed"""
    p = skia.Path()
    mx = (x0 + x1) / 2
    p.moveTo(x0 - 10, 1210)
    if knees:
        p.cubicTo(x0 + 10, top + 40, mx - 90, top - 26, mx, top - 30)
        p.cubicTo(mx + 90, top - 26, x1 - 10, top + 40, x1 + 10, 1210)
    else:
        p.quadTo(mx, top + 10, x1 + 10, 1210)
    p.lineTo(x1 + 16, 1262)
    p.quadTo(mx, 1278, x0 - 16, 1262)
    p.close()
    cv.drawPath(p, fill(col, shader=lin((0, top - 30), (0, 1270), [shade(col, 1.08), col, shade(col, 0.82)])))
    cv.save()
    cv.clipPath(p, doAntiAlias=True)
    if pattern == "dots":
        for i in range(40):
            cv.drawCircle(x0 + (x1 - x0) * hash01(i, 11), top - 30 + 320 * hash01(i, 12), 6, fill(col2, 0.8))
    else:
        for k in range(6):
            cv.drawLine(x0 + 40 * k + 20, top - 40, x0 + 40 * k - 20, 1280, stroke(col2, 9, a=0.7))
    cv.drawPath(ellipse(mx, top + 30, 110, 40), fill("#ffffff", 0.12, blur=20))
    cv.restore()
    fold = skia.Path()
    fold.moveTo(x0 - 4, 1222)
    fold.quadTo(mx, 1236, x1 + 4, 1222)
    cv.drawPath(fold, stroke(shade(col, 0.75), 4))
    for lx in (x0 + 16, x1 - 26):
        cv.drawRect(skia.Rect.MakeLTRB(lx, 1262, lx + 12, FLOOR_Y - 40), fill("#6a4a32"))


def _her_room(cv, st, t):
    wall, wall2 = "#e6c2c6", "#dcb4ba"
    cv.drawRect(skia.Rect.MakeLTRB(LEFT_X, CEIL_Y, WALL_X, FLOOR_Y), fill(wall))
    for k in range(int((WALL_X - LEFT_X) // 60)):
        cv.drawRect(skia.Rect.MakeXYWH(LEFT_X + 60 * k + 20, CEIL_Y, 20, FLOOR_Y - CEIL_Y), fill(wall2, 0.5))
    cv.drawRect(skia.Rect.MakeLTRB(LEFT_X, CEIL_Y, WALL_X, CEIL_Y + 18), fill("#f4ece4"))
    cv.drawRect(skia.Rect.MakeLTRB(LEFT_X, FLOOR_Y - 70, WALL_X, FLOOR_Y - 40), fill("#f4ece4"))
    # the kitchenette (far left)
    kx0, kx1 = LEFT_X, -170.0
    cv.drawRect(skia.Rect.MakeLTRB(kx0, 860, kx1, 1000), fill("#e4ddd2"))
    for k in range(int((kx1 - kx0) // 40)):
        for j in range(4):
            cv.drawRect(skia.Rect.MakeXYWH(kx0 + 40 * k + (20 if j % 2 else 0), 860 + 35 * j, 38, 33),
                        stroke("#cfc6b8", 1.5))
    cv.drawRect(skia.Rect.MakeLTRB(kx0, 640, kx1, 820), fill("#94c2b0"))
    for k in range(3):
        xa = kx0 + 10 + (kx1 - kx0 - 20) * k / 3
        cv.drawRect(skia.Rect.MakeLTRB(xa + 4, 650, xa + (kx1 - kx0 - 20) / 3 - 4, 810), stroke("#7aa898", 3))
        cv.drawRect(skia.Rect.MakeXYWH(xa + (kx1 - kx0 - 20) / 6 - 14, 790, 28, 6), fill("#e8d8a0"))
    cv.drawRect(skia.Rect.MakeLTRB(kx0, 1000, kx1, FLOOR_Y - 40), fill("#94c2b0"))
    cv.drawRect(skia.Rect.MakeLTRB(kx0 - 6, 990, kx1 + 10, 1012), fill("#f2eee6"))
    for k in range(3):
        xa = kx0 + 10 + (kx1 - kx0 - 20) * k / 3
        cv.drawRect(skia.Rect.MakeLTRB(xa + 4, 1024, xa + (kx1 - kx0 - 20) / 3 - 4, FLOOR_Y - 56), stroke("#7aa898", 3))
        cv.drawRect(skia.Rect.MakeXYWH(xa + (kx1 - kx0 - 20) / 6 - 14, 1040, 28, 6), fill("#e8d8a0"))
    # the toaster (red, retro), a kettle, a plant
    tx, ty = TOASTER
    burnt = st.get("toast_up", 0.0)
    if burnt > 0:
        for sd in (-1, 1):
            yy = ty - 70 - 50 * ease_out(clamp(burnt))
            cv.drawPath(rrect(tx + sd * 22 - 18, yy, 36, 60, 10), fill("#3a2414"))
    cv.drawPath(rrect(tx - 70, ty - 80, 140, 84, 28), fill("#d8524a", shader=lin((0, ty - 80), (0, ty),
                                                                              ["#ee6a5e", "#c0443c"])))
    for sd in (-1, 1):
        cv.drawPath(rrect(tx + sd * 22 - 20, ty - 84, 40, 10, 4), fill("#3a2020"))
    cv.drawPath(rrect(tx + 62, ty - 50, 14, 30, 4), fill("#3a3a3a"))
    cv.drawPath(rrect(-460, 910, 90, 80, 30), fill("#e8e4dc"))
    cv.drawPath(rrect(-430, 896, 30, 18, 6), fill("#3a3a3a"))
    cv.drawPath(rrect(-232, 940, 46, 50, 8), fill("#c87a52"))
    for k in range(5):
        cv.drawPath(ellipse(-209 + 22 * math.cos(k * 1.3), 920 - 14 * k, 20, 9), fill("#5aa05a"))
    # a framed print and a mirror between the kitchen and the bed
    cv.drawRect(skia.Rect.MakeLTRB(-110, 700, 40, 880), fill("#f8f4ec"))
    cv.drawRect(skia.Rect.MakeLTRB(-110, 700, 40, 880), stroke("#c8a070", 8))
    cv.drawCircle(-35, 770, 40, fill("#f0c86a"))
    cv.drawPath(poly([(-100, 870), (-50, 800), (-10, 850), (20, 820), (30, 870)]), fill("#7aa8c8"))
    cv.drawPath(ellipse(110, 780, 50, 70), fill("#e0d8cc"))
    cv.drawPath(ellipse(110, 780, 42, 62), fill("#cfe0ec"))
    # the window over her bed
    _window(cv, *HER_WIN, *WIN_Y, frame="#f6f2ec", curtains=("#f2d8a8", "#dcbc88"), cur_out=(40, 8))
    # fairy lights strung across the wall (the bulbs glow in the emissive pass)
    for x0_, x1_, y_ in _fairy_spans():
        p = skia.Path()
        p.moveTo(x0_, y_)
        p.quadTo((x0_ + x1_) / 2, y_ + 60, x1_, y_)
        cv.drawPath(p, stroke("#3a3a30", 2.4))
    # the nightstand and the lamp
    cv.drawRect(skia.Rect.MakeLTRB(150, 1110, 240, FLOOR_Y - 40), fill("#d4ae84"))
    cv.drawRect(skia.Rect.MakeLTRB(150, 1110, 240, 1124), fill("#e4c49a"))
    cv.drawLine(170, 1190, 220, 1190, stroke("#a8845c", 4))
    cv.drawPath(rrect(176, 1060, 18, 50, 6), fill("#f2eee6"))
    cv.drawPath(poly([(158, 1064), (212, 1064), (204, 1010), (166, 1010)]), fill("#fff0d0"))
    cv.drawPath(rrect(206, 1078, 26, 32, 5), fill("#7a9ac8"))
    # the rug
    cv.drawPath(ellipse(-20, FLOOR_Y - 20, 220, 24), fill("#c6a0d8"))
    _bed_back(cv, *HER_BED, "#f2e2cc", "#ffffff", "#f6c8d6")


def _fairy_spans():
    return [(-140.0, 60.0, 640.0), (60.0, 260.0, 640.0), (260.0, 516.0, 610.0)]


def _fairy_bulbs():
    out = []
    for x0, x1, y in _fairy_spans():
        for k in range(1, 7):
            u = k / 7
            x = x0 + (x1 - x0) * u
            yy = y + 4 * 60 * u * (1 - u) * 0.5 * 2
            out.append((x, yy + 6))
    return out


def _his_room(cv, st, t):
    wall, wall2 = "#9cb0c2", "#90a4b6"
    cv.drawRect(skia.Rect.MakeLTRB(WALL_X, CEIL_Y, RIGHT_X, FLOOR_Y), fill(wall))
    for k in range(int((RIGHT_X - WALL_X) // 120)):
        cv.drawLine(WALL_X + 120 * k + 60, CEIL_Y, WALL_X + 120 * k + 60, FLOOR_Y, stroke(wall2, 3))
    cv.drawRect(skia.Rect.MakeLTRB(WALL_X, CEIL_Y, RIGHT_X, CEIL_Y + 18), fill("#e8ecef"))
    cv.drawRect(skia.Rect.MakeLTRB(WALL_X, FLOOR_Y - 70, RIGHT_X, FLOOR_Y - 40), fill("#e8ecef"))
    _window(cv, *HIS_WIN, *WIN_Y, frame="#eef0f2", curtains=None)
    for k in range(9):                    # blinds, half up
        yy = WIN_Y[0] + 14 * k
        cv.drawRect(skia.Rect.MakeLTRB(HIS_WIN[0], yy, HIS_WIN[1], yy + 10), fill("#e6e8ea"))
    cv.drawLine(HIS_WIN[1] - 20, WIN_Y[0], HIS_WIN[1] - 20, WIN_Y[0] + 200, stroke("#c8ccd0", 2))
    # the guitar on the wall
    gx, gy = 1000.0, 900.0
    cv.drawRect(skia.Rect.MakeXYWH(gx - 12, 690, 24, 22), fill("#3a3a3a"))
    cv.drawPath(rrect(gx - 14, 700, 28, 200, 6), fill("#4a3020"))
    for k in range(5):
        cv.drawLine(gx - 14, 730 + 30 * k, gx + 14, 730 + 30 * k, stroke("#c8c0b0", 2))
    body = skia.Path()
    body.addCircle(gx, gy + 40, 86)
    b2 = skia.Path()
    b2.addCircle(gx, gy + 140, 104)
    body = skia.Op(body, b2, skia.PathOp.kUnion_PathOp)
    cv.drawPath(body, fill("#c88a48", shader=lin((gx - 100, 0), (gx + 100, 0), ["#e0a464", "#b0743a"])))
    cv.drawPath(body, stroke("#5a3820", 5))
    cv.drawCircle(gx, gy + 60, 30, fill("#2a1a10"))
    cv.drawRect(skia.Rect.MakeXYWH(gx - 40, gy + 160, 80, 14), fill("#3a2414"))
    for k in range(6):
        cv.drawLine(gx - 10 + 4 * k, 700, gx - 10 + 4 * k, gy + 166, stroke("#e8e0c8", 1))
    # the desk, the monitor, the chair
    cv.drawRect(skia.Rect.MakeLTRB(1090, 1080, 1310, 1100), fill("#6a4c36"))
    for lx in (1100, 1290):
        cv.drawRect(skia.Rect.MakeLTRB(lx - 6, 1100, lx + 6, FLOOR_Y - 40), fill("#3a3a3e"))
    cv.drawPath(rrect(1120, 920, 170, 110, 8), fill("#1a1c22"))
    cv.drawPath(rrect(1128, 928, 154, 94, 4), fill("#2a3446"))
    cv.drawRect(skia.Rect.MakeLTRB(1196, 1030, 1214, 1080), fill("#2a2a2e"))
    cv.drawPath(rrect(1150, 1064, 110, 14, 4), fill("#2a2a2e"))
    cv.drawPath(rrect(1150, 1000 + 120, 100, 120, 30), fill("#2a2c34"))
    # a poster, the record shelf, a plant
    cv.drawRect(skia.Rect.MakeLTRB(860, 650, 960, 790), fill("#f2c84a"))
    cv.drawCircle(910, 710, 30, fill("#2a2a3a"))
    cv.drawCircle(910, 710, 8, fill("#f2c84a"))
    cv.drawRect(skia.Rect.MakeLTRB(1090, 760, 1300, 776), fill("#6a4c36"))
    for k in range(9):
        cv.drawRect(skia.Rect.MakeXYWH(1096 + 22 * k, 690 + 8 * (k % 3), 16, 70 - 8 * (k % 3)),
                    fill(["#c84a3a", "#2a2a2a", "#f2e2c2", "#3a6a9a", "#e8a030"][k % 5]))
    cv.drawPath(rrect(1238, 1176, 60, 84, 10), fill("#e8e4dc"))
    for k in range(7):
        a_ = -70 + 24 * k
        with Xf(cv, 1268, 1176, rot=a_):
            cv.drawPath(ellipse(0, -60, 24, 52), fill("#3a8a4a" if k % 2 else "#4a9a5a"))
    # the nightstand
    cv.drawRect(skia.Rect.MakeLTRB(842, 1110, 920, FLOOR_Y - 40), fill("#4a4c56"))
    cv.drawRect(skia.Rect.MakeLTRB(842, 1110, 920, 1122), fill("#5a5c66"))
    cv.drawPath(rrect(860, 1086, 40, 24, 5), fill("#e8e8e8"))           # a little clock
    R.text(cv, "2:04", 880, 1104, UI_B, 14, "#3a8aff", align="center")
    # the bathroom: a partition, tiles, the shower
    _section(cv, 1330, CEIL_Y, 1352, 900)
    cv.drawRect(skia.Rect.MakeLTRB(1352, CEIL_Y, RIGHT_X, FLOOR_Y), fill("#dce6ea"))
    for i in range(int((RIGHT_X - 1352) // 46) + 1):
        for j in range(int((FLOOR_Y - CEIL_Y) // 46)):
            cv.drawRect(skia.Rect.MakeXYWH(1352 + 46 * i, CEIL_Y + 46 * j, 46, 46), stroke("#c4d0d6", 2))
    cv.drawRect(skia.Rect.MakeLTRB(1352, FLOOR_Y - 60, RIGHT_X, FLOOR_Y - 40), fill("#f4f6f8"))
    cv.drawLine(1560, 700, 1560, 640, stroke("#a8b0b8", 8))
    cv.drawLine(1560, 700, 1510, 720, stroke("#a8b0b8", 8))
    cv.drawPath(ellipse(1500, 726, 30, 12), fill("#c0c8d0"))
    cv.drawRect(skia.Rect.MakeLTRB(1380, FLOOR_Y - 120, RIGHT_X, FLOOR_Y - 40), fill("#f4f6f8"))
    _bed_back(cv, *HIS_BED, "#4a5060", "#d8dce2", "#3a5a8a")


def _shower_curtain(cv, t, k_open=0.0):
    x0, x1 = SHOWER
    cv.drawLine(x0 - 20, 760, x1 + 20, 760, stroke("#b0b8c0", 6, cap="round"))
    w = (x1 - x0) * (1 - 0.7 * k_open)
    p = skia.Path()
    n = 8
    p.moveTo(x0, 764)
    for k in range(n):
        xa = x0 + w * k / n
        xb = x0 + w * (k + 1) / n
        p.quadTo((xa + xb) / 2, 790 + 4 * math.sin(t * 2 + k), xb, 764)
    p.lineTo(x0 + w + 10, FLOOR_Y - 120)
    p.lineTo(x0 - 6, FLOOR_Y - 120)
    p.close()
    cv.drawPath(p, fill("#f4f8fa", 0.82))
    cv.save()
    cv.clipPath(p, doAntiAlias=True)
    for k in range(10):
        cv.drawRect(skia.Rect.MakeXYWH(x0 + 26 * k, 760, 12, 600), fill("#7ab0d8", 0.5))
    cv.restore()
    for k in range(n + 1):
        cv.drawCircle(x0 + w * k / n, 764, 6, fill("#8a9098"))


def _generic_unit(cv, x0, x1, y_off, seed, S, side):
    """another flat on another floor: a wall colour, a window, a lamp, a sofa
    or a table or a bookcase or a bed.  Returns the lamp's position"""
    walls = ["#d8c8a8", "#a8c0b0", "#c8b0c8", "#b8c4d8", "#e0b89a", "#c8c8b8"]
    w = walls[int(hash01(seed, 1) * len(walls))]
    cv.save()
    cv.translate(0, y_off)
    cv.drawRect(skia.Rect.MakeLTRB(x0, CEIL_Y, x1, FLOOR_Y), fill(w))
    cv.drawRect(skia.Rect.MakeLTRB(x0, FLOOR_Y - 70, x1, FLOOR_Y - 40), fill(shade(w, 1.1)))
    wx = x0 + (x1 - x0) * (0.25 + 0.5 * hash01(seed, 2))
    _window(cv, wx - 100, wx + 100, *WIN_Y, frame="#eeeae2")
    kind = int(hash01(seed, 3) * 4)
    fx = (x0 + x1) / 2 + (x1 - x0) * (0.26 if wx < (x0 + x1) / 2 else -0.26)
    y1 = FLOOR_Y - 40
    if kind == 0:                         # a sofa
        cv.drawPath(rrect(fx - 170, y1 - 200, 340, 160, 40), fill(shade(w, 0.62)))
        cv.drawPath(rrect(fx - 190, y1 - 130, 380, 130, 30), fill(shade(w, 0.5)))
    elif kind == 1:                       # a table and chairs
        cv.drawRect(skia.Rect.MakeLTRB(fx - 120, y1 - 150, fx + 120, y1 - 132), fill("#6a4a32"))
        for q in (-100, 100):
            cv.drawRect(skia.Rect.MakeLTRB(fx + q - 6, y1 - 132, fx + q + 6, y1), fill("#6a4a32"))
            cv.drawPath(rrect(fx + q * 1.6 - 30, y1 - 210, 60, 210, 12), fill(shade(w, 0.55)))
    elif kind == 2:                       # a bookcase
        cv.drawRect(skia.Rect.MakeLTRB(fx - 110, y1 - 420, fx + 110, y1), fill("#7a5a3e"))
        for r_ in range(4):
            for k in range(8):
                hh = 70 + 10 * hash01(seed, r_, k)
                cv.drawRect(skia.Rect.MakeXYWH(fx - 100 + 25 * k, y1 - 410 + 104 * r_ + 80 - hh, 20, hh),
                            fill(LIB_COLS[(k + r_ + seed) % len(LIB_COLS)]))
    else:                                 # a bed
        _bed_back(cv, fx - 150, fx + 150, "#e8e0d4", "#ffffff", "#ffffff")
        _duvet(cv, fx - 150, fx + 150, 1150, shade(w, 0.7), shade(w, 0.6), "stripes", knees=False)
    lx = x1 - 110 if fx < (x0 + x1) / 2 else x0 + 110
    cv.drawLine(lx, y1, lx, y1 - 300, stroke("#3a3a3a", 6))
    cv.drawPath(poly([(lx - 50, y1 - 300), (lx + 50, y1 - 300), (lx + 34, y1 - 380), (lx - 34, y1 - 380)]),
                fill("#fff0d0"))
    cv.restore()
    return (lx, y1 - 330 + y_off)


LIB_COLS = ["#7a2e2a", "#2e4a6a", "#4a6a4a", "#8a6a34", "#5a3a5a", "#9a5232", "#c8b088"]


def _cafe(cv, y_off, t):
    """floor 1, right: the café on the corner"""
    cv.save()
    cv.translate(0, y_off)
    x0, x1 = WALL_X + 20, RIGHT_X
    cv.drawRect(skia.Rect.MakeLTRB(x0, CEIL_Y, x1, FLOOR_Y), fill("#e8d4b4"))
    for k in range(int((x1 - x0) // 40)):
        cv.drawRect(skia.Rect.MakeXYWH(x0 + 40 * k, 1000, 20, 260), fill("#d8c09a"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, 980, x1, 1000), fill("#8a5a3a"))
    cv.drawRect(skia.Rect.MakeLTRB(700, 650, 960, 860), fill("#2a3a32"))
    cv.drawRect(skia.Rect.MakeLTRB(700, 650, 960, 860), stroke("#8a5a3a", 10))
    R.text(cv, "MENU", 830, 700, F_BOLD, 34, "#f4f0e0")
    for k in range(4):
        cv.drawLine(730, 730 + 30 * k, 900 - 30 * (k % 2), 730 + 30 * k, stroke("#e8e4d0", 4, a=0.7))
    cv.drawRect(skia.Rect.MakeLTRB(1000, 1060, 1360, 1260), fill("#6a4430"))
    cv.drawRect(skia.Rect.MakeLTRB(990, 1050, 1370, 1072), fill("#3a2a20"))
    cv.drawPath(rrect(1060, 970, 90, 80, 10), fill("#b8bcc4"))
    for k in range(3):
        px = 1100 + 180 * k
        cv.drawLine(px, CEIL_Y, px, 760, stroke("#2a2a2a", 3))
        cv.drawPath(poly([(px - 40, 800), (px + 40, 800), (px + 20, 760), (px - 20, 760)]), fill("#2a6a5a"))
    for tx in (720, 900):
        cv.drawRect(skia.Rect.MakeLTRB(tx - 60, 1130, tx + 60, 1146), fill("#3a2a20"))
        cv.drawRect(skia.Rect.MakeLTRB(tx - 5, 1146, tx + 5, 1260), fill("#2a2a2a"))
        cv.drawPath(rrect(tx - 20, 1104, 26, 26, 6), fill("#f4f0e8"))
    cv.restore()


def _lobby(cv, y_off):
    cv.save()
    cv.translate(0, y_off)
    cv.drawRect(skia.Rect.MakeLTRB(LEFT_X, CEIL_Y, WALL_X - 20, FLOOR_Y), fill("#cfc8bc"))
    for i in range(4):
        for j in range(3):
            cv.drawPath(rrect(-300 + 70 * i, 880 + 60 * j, 60, 50, 4), fill("#b8a888"))
            cv.drawCircle(-270 + 70 * i, 905 + 60 * j, 5, fill("#5a4a3a"))
    cv.drawRect(skia.Rect.MakeLTRB(160, 800, 420, FLOOR_Y - 40), fill("#8a9096"))
    cv.drawRect(skia.Rect.MakeLTRB(288, 800, 292, FLOOR_Y - 40), fill("#5a6066"))
    cv.drawPath(rrect(196, 740, 190, 46, 8), fill("#1a1a1e"))
    R.text(cv, "▼ 4", 290, 776, UI_B, 30, "#ff8a3a")
    cv.restore()


def _street(cv, cam, S, t):
    y = GROUND_Y + SLAB
    cv.drawRect(skia.Rect.MakeLTRB(-3000, y, 5000, y + 3000), fill("#3a3a42"))
    cv.drawRect(skia.Rect.MakeLTRB(-3000, y, 5000, y + 120), fill("#8a8a90"))
    cv.drawRect(skia.Rect.MakeLTRB(-3000, y + 120, 5000, y + 136), fill("#b0b0b4"))
    for k in range(-10, 30):
        cv.drawRect(skia.Rect.MakeXYWH(-3000 + 260 * k, y + 300, 140, 16), fill("#e8e0a0", 0.8))
    for lx in (-1000, 2200):
        cv.drawRect(skia.Rect.MakeLTRB(lx - 10, y - 700, lx + 10, y + 10), fill("#2a2a30"))
        cv.drawPath(rrect(lx - 50, y - 730, 100, 40, 14), fill("#2a2a30"))


def _cafe_awning(cv, y_off, t):
    y = FLOOR_Y + y_off - FLOOR_H + SLAB + 10      # just under the slab above floor 1
    x0, x1 = WALL_X + 40, RIGHT_X + 120
    p = poly([(x0, y), (x1, y), (x1 + 60, y + 150), (x0 - 60, y + 150)])
    cv.drawPath(p, fill("#1f7a70"))
    cv.save()
    cv.clipPath(p, doAntiAlias=True)
    for k in range(int((x1 - x0) // 80) + 2):
        cv.drawRect(skia.Rect.MakeXYWH(x0 - 60 + 80 * k, y, 40, 160), fill("#f4f0e6"))
    cv.restore()
    for k in range(int((x1 - x0 + 120) // 80) + 1):
        xx = x0 - 60 + 80 * k
        p2 = skia.Path()
        p2.addArc(skia.Rect.MakeXYWH(xx, y + 130, 80, 40), 0, 180)
        cv.drawPath(p2, fill("#1f7a70" if k % 2 else "#f4f0e6"))
    cv.drawPath(rrect(x0 + 260, y - 140, 560, 120, 20), fill("#2a1a14"))
    rich(cv, "CAFÉ ON THE CORNER ☕", x0 + 290, y - 60, 44, "#f6e6c4", F_XBOLD)


def _roof(cv, y_top):
    cv.drawRect(skia.Rect.MakeLTRB(LEFT_X - 60, y_top - 80, RIGHT_X + 60, y_top), fill("#6a5a52"))
    cv.drawRect(skia.Rect.MakeLTRB(LEFT_X - 70, y_top - 100, RIGHT_X + 70, y_top - 80), fill("#8a7a70"))
    cv.drawRect(skia.Rect.MakeLTRB(1200, y_top - 300, 1400, y_top - 100), fill("#5a4e48"))
    cv.drawLine(1300, y_top - 300, 1300, y_top - 520, stroke("#4a4440", 10))
    cv.drawLine(1260, y_top - 460, 1340, y_top - 460, stroke("#4a4440", 8))


def flying_bubble(cv, x, y, s, txt="", me=True, a=1.0, col=None):
    """a little chat bubble (an icon of a text)"""
    with Xf(cv, x, y, s=s):
        w = max(90.0, rich_width(txt, 30) + 44) if txt else 90.0
        c = col or ("#4a7cff" if me else "#e9e9ed")
        path = _bubble_path(-w / 2, -32, w, 64, me, True)
        cv.drawPath(path, fill("#000", 0.3 * a, blur=8))
        cv.drawPath(path, fill(c, a))
        if txt:
            rich(cv, txt, -w / 2 + 22, 11, 30, "#ffffff" if me else "#111", UI_B, a=a)
        else:
            for k in range(3):
                cv.drawCircle(-22 + 22 * k, 0, 7, fill("#ffffff" if me else "#8a8a92", a))


def music_note(cv, x, y, s, a=1.0, col="#2a2a3a", double=False):
    with Xf(cv, x, y, s=s):
        if double:
            cv.drawPath(ellipse(-24, 40, 16, 12), fill(col, a))
            cv.drawPath(ellipse(24, 32, 16, 12), fill(col, a))
            cv.drawLine(-10, 40, -10, -30, stroke(col, 5, a=a))
            cv.drawLine(38, 32, 38, -38, stroke(col, 5, a=a))
            cv.drawPath(poly([(-12, -32), (40, -40), (40, -26), (-12, -18)]), fill(col, a))
        else:
            cv.drawPath(ellipse(0, 40, 16, 12), fill(col, a))
            cv.drawLine(14, 40, 14, -30, stroke(col, 5, a=a))
            p = skia.Path()
            p.moveTo(14, -30)
            p.quadTo(40, -10, 30, 14)
            cv.drawPath(p, stroke(col, 5, a=a))


def _light_map(cam, lights, amb, shape=(H, W), split_dark=0.0):
    """screen-space light: amb + sum of soft round lights.  lights: (x, y, r,
    (r, g, b), I) in world units on the near plane; returns BGR float"""
    sh, sw = shape[0] // 4, shape[1] // 4
    ys, xs = np.mgrid[0:sh, 0:sw].astype(np.float32)
    xs = xs * 4 + 2
    ys = ys * 4 + 2
    L = np.empty((sh, sw, 3), np.float32)
    L[:] = np.array(amb[::-1], np.float32)
    if split_dark > 0:                     # his side darker (he stays a silhouette)
        wx = cam.to_screen(1.0, WALL_X, 0)[0]
        L[:, xs[0] > wx] *= (1 - split_dark)
    z = cam.zoom
    for (x, y, r, col, I) in lights:
        if I <= 0.001:
            continue
        sx, sy = cam.to_screen(1.0, x, y)
        rs = r * z
        if sx < -3 * rs or sx > W + 3 * rs or sy < -3 * rs or sy > H + 3 * rs:
            continue
        g = np.exp(-((xs - sx) ** 2 + (ys - sy) ** 2) / (rs * rs)) * I
        L += g[..., None] * np.array(col[::-1], np.float32)
    return cv2.resize(L, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR)


WARM = (1.0, 0.74, 0.46)
PHONE = (0.72, 0.84, 1.0)
MOON = (0.55, 0.62, 0.95)


def render_rooms(Rr, st, t):
    """floor 4 cut open (and the building round it).  st: cam, sky ('night' |
    'dawn' | 'day' | 'dusk'), lights (0 night .. 1 lights on), wall (0 a thin
    split-screen line .. 1 the real wall), sil (his side dark), fairy, lamp,
    led, people [dict: who, x, y (face), s, bed (duvet colours), glow, + person
    keys], pops [dict: who, txt, k], route (0..1: a text via the mast),
    route_txt, notes (0..1: his singing drifts through the wall), shower (he's
    in it), smoke (0..1: her toast), heart (0..1 over the wall)"""
    t = st.get("tw", t)
    import toon_world as WD
    S = SKY[st.get("sky", "night")]
    cam = st.get("cam") or WD.Camera()
    lights_on = st.get("lights", 0.0)
    wall_k = st.get("wall", 1.0)
    # --- the sky, the city, the mast, the moon (emissive)
    s0 = new_surface()
    c0 = s0.getCanvas()
    c0.clear(rgb("#000"))
    _sky(c0, cam, S, t, st)
    sky = to_bgr_float(s0)
    # --- the building, the rooms and the people (albedo, lit afterwards)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    lamps = []
    outs = {}
    with cam.layer(cv, 1.0):
        # floors other than 4
        for f in (-2, -1, 1, 2, 3):
            yo = f * FLOOR_H
            if f == 3:
                _lobby(cv, yo)
                _cafe(cv, yo, t)
                continue
            for side, (x0, x1) in enumerate(((LEFT_X, WALL_X - 20), (WALL_X + 20, RIGHT_X))):
                lamps.append((_generic_unit(cv, x0, x1, yo, 7 * f + side + 20, S, side), hash01(f, side, 9) < 0.6))
        _her_room(cv, st, t)
        _his_room(cv, st, t)
        if st.get("shower", 0) > 0:
            q = dict(st["shower_person"]) if st.get("shower_person") else dict(who="leo", outfit="tee", towel=False,
                                                                               wet=1.0, arms="side", smile=1.0,
                                                                               mouth=0.8, eyes_closed=0.9)
            q.update(t=t, bot=440, pal_over=dict(top=LEO["skin"], top_sh=LEO["skin_sh"], top_hi=LEO["skin"],
                                                 sleeve=LEO["skin"], sleeve_sh=LEO["skin_sh"]))
            person(cv, 1510 + 8 * math.sin(t * 3), 900 + 6 * math.sin(t * 6), BED_S, q)
        _shower_curtain(cv, t)
        # the people
        for p in st.get("people", ()):
            q = dict(p, t=t + p.get("t_off", 0.0))
            q.setdefault("bot", 440)
            s_ = q.get("s", BED_S)
            o = person(cv, q["x"], q["y"], s_, q)
            outs[q.get("who", "zoe")] = (o, q)
            bed = q.get("bed")
            if bed:
                x0, x1 = HER_BED if q.get("who") == "zoe" else HIS_BED
                if isinstance(bed, tuple) and len(bed) == 2 and isinstance(bed[0], float):
                    x0, x1 = bed
                col, col2, pat = (("#f4b8cc", "#ffffff", "dots") if q.get("who") == "zoe"
                                  else ("#34507e", "#4a6a9a", "stripes"))
                if q.get("duvet") == "hers":
                    col, col2, pat = "#f4b8cc", "#ffffff", "dots"
                _duvet(cv, x0, x1, q["y"] + 380 * s_, col, col2, pat)
        pz = st.get("pizza")
        if pz:
            pizza_box(cv, pz[0], pz[1], pz[2], slices=pz[3] if len(pz) > 3 else 0)
        # slabs, outer walls, the ONE wall
        for f in range(-2, 4):
            yo = f * FLOOR_H
            _section(cv, LEFT_X - 40, FLOOR_Y + yo, RIGHT_X + 40, FLOOR_Y + yo + SLAB)
            if f != 0:
                _section(cv, WALL_X - WALL_W / 2, CEIL_Y + yo, WALL_X + WALL_W / 2, FLOOR_Y + yo)
        _section(cv, LEFT_X - 40, CEIL_Y - 2 * FLOOR_H - SLAB, RIGHT_X + 40, CEIL_Y - 2 * FLOOR_H)
        ww = WALL_W * wall_k
        if ww > 0.5:
            _section(cv, WALL_X - ww / 2, CEIL_Y, WALL_X + ww / 2, FLOOR_Y)
        for xw in (LEFT_X - 40, RIGHT_X):
            cv.drawRect(skia.Rect.MakeLTRB(xw, CEIL_Y - 2 * FLOOR_H - SLAB, xw + 40, GROUND_Y + SLAB),
                        fill("#9a5a46"))
            for k in range(int((GROUND_Y + SLAB - (CEIL_Y - 2 * FLOOR_H - SLAB)) // 30)):
                cv.drawLine(xw, CEIL_Y - 2 * FLOOR_H - SLAB + 30 * k, xw + 40, CEIL_Y - 2 * FLOOR_H - SLAB + 30 * k,
                            stroke("#7a4636", 2))
        _roof(cv, CEIL_Y - 2 * FLOOR_H - SLAB)
        _street(cv, cam, S, t)
        _cafe_awning(cv, 3 * FLOOR_H, t)
    # window holes: the sky shows through (floor 4's two windows + the others)
    bld = to_bgra_float(s1)
    hole = new_surface()
    ch = hole.getCanvas()
    ch.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(ch, 1.0):
        for f in (-2, -1, 0, 1, 2):
            yo = f * FLOOR_H
            if f == 0:
                wins = [HER_WIN, HIS_WIN]
            else:
                wins = []
                for side, (x0, x1) in enumerate(((LEFT_X, WALL_X - 20), (WALL_X + 20, RIGHT_X))):
                    wx = x0 + (x1 - x0) * (0.25 + 0.5 * hash01(7 * f + side + 20, 2))
                    wins.append((wx - 100, wx + 100))
            for (a_, b_) in wins:
                for qx0, qx1 in ((a_, (a_ + b_) / 2 - 6), ((a_ + b_) / 2 + 6, b_)):
                    for qy0, qy1 in ((WIN_Y[0], (WIN_Y[0] + WIN_Y[1]) / 2 - 5),
                                     ((WIN_Y[0] + WIN_Y[1]) / 2 + 5, WIN_Y[1])):
                        ch.drawRect(skia.Rect.MakeLTRB(qx0 + 2, qy0 + yo + 2, qx1 - 2, qy1 + yo - 2), fill("#fff"))
    hmask = to_bgra_float(hole)[..., 3:4]
    # the blinds: put them back over the hole
    s_bl = new_surface()
    cb = s_bl.getCanvas()
    cb.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cb, 1.0):
        for k in range(9):
            yy = WIN_Y[0] + 14 * k
            cb.drawRect(skia.Rect.MakeLTRB(HIS_WIN[0], yy, HIS_WIN[1], yy + 10), fill("#fff"))
    bl = to_bgra_float(s_bl)[..., 3:4]
    hmask = np.clip(hmask - bl, 0, 1)
    # curtains of hers overlap the window edges: keep the drawn curtains
    alpha = bld[..., 3:4] * (1 - hmask)
    # --- lighting
    night_amb = (0.2, 0.22, 0.38)
    day_amb = {"day": (1.0, 1.0, 1.0), "dawn": (1.0, 0.9, 0.85), "dusk": (1.0, 0.88, 0.8),
               "night": (0.98, 0.92, 0.84)}[st.get("sky", "night")]
    lights = []
    fairy = st.get("fairy", 1.0)
    for (bx, by_) in _fairy_bulbs()[::2]:
        lights.append((bx, by_ + 110, 220, WARM, 0.16 * fairy))
    lights.append((195, 1040, 380, WARM, 0.9 * st.get("lamp", 0.0)))
    sil = st.get("sil", 0.0)
    for (o, q) in outs.values():
        g = q.get("glow", 0.0)
        if g > 0 and "phone" in o:
            px, py = o["phone"]
            if q.get("who") == "leo" and sil > 0:     # only his hands and the phone catch the light
                lights.append((px, py + 60, 80, PHONE, 0.9 * g * sil))
                g *= 1 - sil
            lights.append((px, py - 70, 130, PHONE, 0.75 * g))
            lights.append((px, py - 10, 320, PHONE, 0.18 * g))
    for wx in (HER_X, HIS_X):
        lights.append((wx, 900, 300, MOON, 0.18 * S["moon"] * (1 - 0.8 * sil * (wx > WALL_X))))
    led = st.get("led", 0.0)
    for k in range(5):
        lights.append((640 + 160 * k, 600, 240, (0.6, 0.36, 0.95), 0.35 * led))
    lights.append((1500, 700, 420, (1.0, 0.96, 0.88), 1.0 * st.get("shower", 0.0)))
    lights.append((-360, 760, 520, WARM, 1.0 * st.get("kitchen", 0.0)))
    for (lp, on) in lamps:
        if on:
            lights.append((lp[0], lp[1], 460, WARM, 0.85))
    Ln = np.minimum(_light_map(cam, lights, night_amb, split_dark=0.7 * sil), 1.18)
    if lights_on > 0:
        Ld = np.empty_like(Ln)
        Ld[:] = np.array(day_amb[::-1], np.float32)
        L = Ln * (1 - lights_on) + Ld * lights_on
    else:
        L = Ln
    img = sky * (1 - alpha) + bld[..., :3] * (1 - hmask) * L
    # --- emissive bits and graphics (unlit)
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    em = 1 - 0.6 * lights_on
    with cam.layer(c2, 1.0):
        if fairy > 0:
            for i, (bx, by_) in enumerate(_fairy_bulbs()):
                tw = 0.75 + 0.25 * math.sin(t * 2.4 + i * 1.7)
                col = ["#ffd27a", "#ffb0c8", "#bfe0ff", "#ffe8a0"][i % 4]
                c2.drawCircle(bx, by_, 22, fill(col, 0.35 * fairy * tw * em, blur=10))
                c2.drawCircle(bx, by_, 7, fill(col, fairy * (0.6 + 0.4 * tw)))
        if st.get("lamp", 0.0) > 0:
            c2.drawPath(poly([(158, 1064), (212, 1064), (204, 1010), (166, 1010)]),
                        fill("#fff2c8", 0.8 * st["lamp"]))
        if led > 0:
            c2.drawRect(skia.Rect.MakeLTRB(WALL_X + 30, CEIL_Y + 16, 1330, CEIL_Y + 22), fill("#c890ff", led))
            c2.drawRect(skia.Rect.MakeLTRB(WALL_X + 30, CEIL_Y + 10, 1330, CEIL_Y + 30),
                        fill("#a060ff", 0.4 * led, blur=12))
        for (lp, on) in lamps:
            if on:
                c2.drawPath(poly([(lp[0] - 50, lp[1] + 30), (lp[0] + 50, lp[1] + 30), (lp[0] + 34, lp[1] - 50),
                                  (lp[0] - 34, lp[1] - 50)]), fill("#fff0c0", 0.75 * em))
        # the glasses glint (he's a silhouette but the phone catches his lenses)
        for (o, q) in outs.values():
            if q.get("who") == "leo" and q.get("glow", 0) > 0 and st.get("sil", 0) > 0:
                hx, hy = o["head"]
                hs = o["hs"]
                for sd in (-1, 1):
                    gx_ = hx + (sd * 21.5 + q.get("turn", 0) * 13) * hs
                    c2.drawPath(rrect(gx_ - 7 * hs, hy - 2 * hs, 10 * hs, 7 * hs, 2 * hs),
                                fill("#dff0ff", 0.85 * q["glow"] * st["sil"]))
                    c2.drawPath(ellipse(gx_, hy + 6 * hs, 17 * hs, 15 * hs), stroke("#9ab8e0", 2.2 * hs,
                                                                                     a=0.45 * st["sil"] * q["glow"]))
        # his singing: notes drift up and left, through the wall into her room
        nk = st.get("notes", 0.0)
        if nk > 0:
            for i in range(10):
                ph = (t * 0.32 + i / 10) % 1.0
                x = 1500 - 1300 * ph
                y = 820 - 140 * math.sin(ph * math.pi) + 30 * math.sin(t * 3 + i) + 50 * (i % 3)
                a = nk * min(1.0, ph * 5) * min(1.0, (1 - ph) * 4)
                music_note(c2, x, y, 0.9 + 0.3 * (i % 2), a, col=["#e04a6a", "#4a6ae0", "#2a2a3a"][i % 3],
                           double=i % 2 == 0)
        sk = st.get("smoke", 0.0)
        if sk > 0:
            tx, ty = TOASTER
            for i in range(16):
                ph = (t * 0.28 + i / 16) % 1.0
                x = tx + 900 * ph ** 1.3 + 40 * math.sin(t + i)
                y = ty - 110 - 380 * ph ** 0.7
                r_ = 40 + 120 * ph
                c2.drawCircle(x, y, r_, fill("#6a6664", sk * 0.4 * min(1.0, ph * 6) * (1 - ph), blur=18))
        hk = st.get("heart", 0.0)
        if hk > 0:
            hb = 1 + 0.08 * math.sin(t * 6)
            with Xf(c2, WALL_X, 760, s=lerp(0.2, 1.0, ease_out(clamp(hk))) * hb):
                hp = skia.Path()
                hp.moveTo(0, 60)
                hp.cubicTo(-120, -20, -60, -110, 0, -50)
                hp.cubicTo(60, -110, 120, -20, 0, 60)
                c2.drawPath(hp, fill("#ff4a7a", 0.6 * hk, blur=26))
                c2.drawPath(hp, fill("#ff4a7a", hk))
    # little bubbles over their heads (graphics, screen-space)
    for pp in st.get("pops", ()):
        k = pp.get("k", 1.0)
        if k <= 0 or pp["who"] not in outs:
            continue
        o, q = outs[pp["who"]]
        hx, hy = o["head"]
        sx, sy = cam.to_screen(1.0, hx, hy - 190 * o["hs"])
        sc = cam.zoom * 0.9 * lerp(0.3, 1.0, ease_out(clamp(k * 1.5)))
        flying_bubble(c2, sx, sy - 40 * k, sc * pp.get("s", 1.0), pp.get("txt", ""), me=pp["who"] == "zoe",
                      a=clamp(k * 3) * (1 - clamp((k - 0.8) * 5)) if pp.get("fade", True) else clamp(k * 3))
    # the long way round: her phone -> the mast -> his phone
    ru = st.get("route")
    if ru is not None and "zoe" in outs and "leo" in outs:
        p0 = cam.to_screen(1.0, *outs["zoe"][0]["phone"])
        p2 = cam.to_screen(1.0, *outs["leo"][0]["phone"])
        p1 = cam.to_screen(0.6, TOWER[0], TOWER[1] - 20)
        if st.get("route_rev"):
            p0, p2 = p2, p0

        def at(u):
            if u < 0.5:
                v = u * 2
                cxy = (p0[0] - 0.1 * (p1[0] - p0[0]), min(p0[1], p1[1]) - 400)
                a_, b_ = p0, p1
            else:
                v = u * 2 - 1
                cxy = (p2[0] + 0.3 * (p1[0] - p2[0]), min(p1[1], p2[1]) - 300)
                a_, b_ = p1, p2
            x = (1 - v) ** 2 * a_[0] + 2 * (1 - v) * v * cxy[0] + v * v * b_[0]
            y = (1 - v) ** 2 * a_[1] + 2 * (1 - v) * v * cxy[1] + v * v * b_[1]
            return x, y
        u = clamp(ru)
        n = 60
        for i in range(int(n * u)):
            x, y = at(i / n)
            c2.drawCircle(x, y, 5, fill("#ffffff", 0.75 * st.get("route_a", 1.0)))
        x, y = at(u)
        if u < 0.999:
            flying_bubble(c2, x, y, 1.0, st.get("route_txt", ""), me=not st.get("route_rev"))
        if 0.42 < u < 0.62:
            px_, py_ = p1
            p = skia.Path()
            p.addCircle(px_, py_, 30 + 300 * (u - 0.42) * 5)
            c2.drawPath(p, stroke("#9ad0ff", 8, a=1 - (u - 0.42) * 5))
    # the split-screen line
    sp = 1 - wall_k
    if sp > 0.01:
        wx, wy0 = cam.to_screen(1.0, WALL_X, CEIL_Y - 200)
        _, wy1 = cam.to_screen(1.0, WALL_X, FLOOR_Y + 200)
        c2.drawRect(skia.Rect.MakeLTRB(wx - 5, -10, wx + 5, H + 10), fill("#ffffff", sp))
    ov = to_bgra_float(s2)
    img = ov[..., :3] + img * (1 - ov[..., 3:4])
    return K._finish_b(img, dict(st, keep_blue=False), t, cam)


# ================================================================= the fourth-floor hallway
HALL_FLOOR = 1500.0
HALL_CEIL = 600.0
DOOR_B, DOOR_C = 340.0, 740.0             # 4B and 4C side by side; the wall between them at x = 540
DOOR_W, DOOR_H = 220.0, 560.0
LIFT_X = 1180.0
HALL_WIN = (10.0, 220.0)


def _season_view(cv, x0, x1, y0, y1, season, t):
    sky = {"autumn": ["#f0c890", "#f6e0c0"], "winter": ["#c8d4e0", "#eef2f6"], "spring": ["#9ccaf0", "#e0f0fa"],
           "summer": ["#7ab8ee", "#d8ecfa"]}[season]
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#000", shader=lin((0, y0), (0, y1), sky)))
    for i in range(4):                     # the roofs across the street
        bx = x0 - 40 + 80 * i
        cv.drawRect(skia.Rect.MakeLTRB(bx, y1 - 120 - 40 * hash01(i, 3), bx + 70, y1), fill("#9a8a8a"))
    tx = (x0 + x1) / 2
    br = skia.Path()
    br.moveTo(tx, y1)
    br.lineTo(tx, y0 + 160)
    for (a, b, c_, d) in ((tx, y0 + 240, tx - 80, y0 + 140), (tx, y0 + 200, tx + 90, y0 + 120),
                          (tx, y0 + 170, tx - 30, y0 + 60)):
        br.moveTo(a, b)
        br.lineTo(c_, d)
    cv.drawPath(br, stroke("#5a4030", 12, cap="round"))
    leaf = {"autumn": ["#e07a2a", "#c8502a", "#f0a030"], "spring": ["#f6b8cc", "#f0a0b8", "#fbe0ea"],
            "summer": ["#4a9a4a", "#3a8a3a", "#6ab05a"], "winter": None}[season]
    if leaf:
        for i in range(34):
            cv.drawCircle(tx - 120 + 240 * hash01(i, 1), y0 + 40 + 200 * hash01(i, 2), 26 + 14 * hash01(i, 3),
                          fill(leaf[i % 3], 0.9))
    if season == "autumn":
        for i in range(5):
            ph = (t * 0.25 + i / 5) % 1.0
            cv.drawCircle(x0 + (x1 - x0) * hash01(i, 8) + 30 * math.sin(t * 2 + i), y0 + (y1 - y0) * ph, 8,
                          fill("#e07a2a", 0.9))
    if season == "winter":
        cv.drawRect(skia.Rect.MakeLTRB(x0, y1 - 30, x1, y1), fill("#ffffff"))
        for i in range(30):
            ph = (t * 0.15 + hash01(i, 9)) % 1.0
            cv.drawCircle(x0 + (x1 - x0) * hash01(i, 10) + 12 * math.sin(t + i), y0 + (y1 - y0) * ph, 4,
                          fill("#ffffff", 0.9))
        for (a, b, c_, d) in ((tx - 80, y0 + 140, 0, 0),):
            cv.drawCircle(a, b, 14, fill("#ffffff"))


def door(cv, x, num, col, open_k=0.0, inside="#f0d8b0", mat=None, mat_col="#c88a9a", deco=None, inside_fn=None):
    l, r = x - DOOR_W / 2, x + DOOR_W / 2
    top = HALL_FLOOR - DOOR_H
    cv.drawRect(skia.Rect.MakeLTRB(l - 22, top - 22, r + 22, HALL_FLOOR), fill("#f4f0e8"))
    cv.drawRect(skia.Rect.MakeLTRB(l - 22, top - 22, r + 22, HALL_FLOOR), stroke("#c8c0b0", 3))
    cv.drawRect(skia.Rect.MakeLTRB(l, top, r, HALL_FLOOR), fill(inside, shader=lin((0, top), (0, HALL_FLOOR),
                                                                                [inside, shade(inside, 0.8)])))
    if inside_fn:
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(l, top, r, HALL_FLOOR + 40))
        inside_fn(cv)
        cv.restore()
    k = ease_io(clamp(open_k))
    w = DOOR_W * (1 - 0.82 * k)             # it swings in, hinged on the left
    dp = poly([(l, top), (l + w, top + 30 * k), (l + w, HALL_FLOOR - 20 * k), (l, HALL_FLOOR)])
    cv.drawPath(dp, fill(col, shader=lin((l, 0), (l + w, 0), [shade(col, 1.05), shade(col, 1.0 - 0.25 * k)])))
    if k < 0.6:
        a = 1 - k / 0.6
        for (py0, py1) in ((top + 40, top + 250), (top + 290, HALL_FLOOR - 40)):
            cv.drawPath(poly([(l + 24 * w / DOOR_W, py0 + 10 * k), (l + w - 24 * w / DOOR_W, py0 + 20 * k),
                              (l + w - 24 * w / DOOR_W, py1 - 14 * k), (l + 24 * w / DOOR_W, py1)]),
                        stroke(shade(col, 0.8), 4, a=a))
        cv.drawCircle(l + w - 30 * w / DOOR_W, top + 300, 11, fill("#d8b85a", a))
        cv.drawCircle(l + w / 2, top + 150, 7, fill("#2a2a2a", a))
        cv.drawPath(rrect(l + w / 2 - 44 * w / DOOR_W, top + 70, 88 * w / DOOR_W, 50, 8), fill("#d8b85a", a))
        R.text(cv, num, l + w / 2, top + 108, F_XBOLD, 36 * max(0.3, w / DOOR_W), "#3a2a10", a=a)
        if deco == "heart":
            with Xf(cv, l + w / 2, top + 190, s=w / DOOR_W):
                hp = skia.Path()
                hp.moveTo(0, 22)
                hp.cubicTo(-40, -6, -20, -36, 0, -16)
                hp.cubicTo(20, -36, 40, -6, 0, 22)
                cv.drawPath(hp, fill("#e85a7a", a))
    if mat:
        cv.drawPath(poly([(l - 10, HALL_FLOOR + 6), (r + 10, HALL_FLOOR + 6), (r + 30, HALL_FLOOR + 50),
                          (l - 30, HALL_FLOOR + 50)]), fill(mat_col))
        R.text(cv, mat, x, HALL_FLOOR + 40, F_XBOLD, 30, shade(mat_col, 0.6))


def lift_doors(cv, open_k=0.0, floor_txt="4", arrow=""):
    x = LIFT_X
    top = HALL_FLOOR - 580
    cv.drawRect(skia.Rect.MakeLTRB(x - 160, top - 30, x + 160, HALL_FLOOR), fill("#9aa0a8"))
    cv.drawRect(skia.Rect.MakeLTRB(x - 140, top, x + 140, HALL_FLOOR), fill("#3a3e46"))
    k = ease_io(clamp(open_k))
    for sd in (-1, 1):
        x0 = x + sd * 140 * k
        cv.drawRect(skia.Rect.MakeLTRB(min(x0, x0 + sd * 140), top, max(x0, x0 + sd * 140), HALL_FLOOR),
                    fill("#c8ccd2", shader=lin((x0, 0), (x0 + sd * 140, 0), ["#d8dce2", "#aab0b8"])))
    cv.drawLine(x, top, x, HALL_FLOOR, stroke("#8a9098", 3, a=1 - k))
    cv.drawPath(rrect(x - 60, top - 110, 120, 60, 10), fill("#1a1a1e"))
    R.text(cv, floor_txt + arrow, x, top - 64, UI_B, 40, "#ff8a3a")
    cv.drawPath(rrect(x + 186, 1120, 40, 90, 10), fill("#b8bcc4"))
    cv.drawCircle(x + 206, 1150, 11, fill("#f4f4f4"))
    cv.drawCircle(x + 206, 1182, 11, fill("#f4f4f4"))


def render_hall(Rr, st, t):
    """the fourth-floor hallway: doors 4B and 4C, the window at the end (the
    seasons), the lift.  st: cam, season, open_b, open_c (doors), lift_open,
    people [dict: x, fy (feet), s, + person keys], night"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 1150, 1.6)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(-900, HALL_CEIL, 2000, HALL_FLOOR), fill("#ecdcc4"))
        for k in range(-20, 40):
            cv.drawLine(80 * k, HALL_CEIL, 80 * k, 1160, stroke("#e2d0b6", 3))
        cv.drawRect(skia.Rect.MakeLTRB(-900, 1160, 2000, HALL_FLOOR), fill("#b89c7c"))
        cv.drawRect(skia.Rect.MakeLTRB(-900, 1150, 2000, 1172), fill("#f4ece0"))
        for k in range(-12, 26):
            cv.drawRect(skia.Rect.MakeLTRB(120 * k + 14, 1196, 120 * k + 106, HALL_FLOOR - 50), stroke("#a68a6a", 3))
        cv.drawRect(skia.Rect.MakeLTRB(-900, HALL_FLOOR - 30, 2000, HALL_FLOOR), fill("#f4ece0"))
        cv.drawRect(skia.Rect.MakeLTRB(-900, HALL_CEIL - 400, 2000, HALL_CEIL + 20), fill("#f6f2ec"))
        cv.drawRect(skia.Rect.MakeLTRB(-900, HALL_FLOOR, 2000, HALL_FLOOR + 600), fill("#8a3a3e"))
        cv.drawRect(skia.Rect.MakeLTRB(-900, HALL_FLOOR, 2000, HALL_FLOOR + 14), fill("#6a2a2e"))
        for k in range(-20, 40):
            cv.drawLine(90 * k, HALL_FLOOR + 30, 90 * k - 40, HALL_FLOOR + 600, stroke("#7a3236", 3))
        # the window at the end of the corridor
        x0, x1 = HALL_WIN
        _window(cv, x0, x1, 760, 1140, frame="#f4f0e8")      # frame + sill (its fill is the backing)
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(x0, 760, x1, 1140))
        _season_view(cv, x0, x1, 760, 1140, st.get("season", "autumn"), t)
        cv.restore()
        mx = (x0 + x1) / 2                                     # the glazing bars over the view
        cv.drawRect(skia.Rect.MakeLTRB(mx - 6, 760, mx + 6, 1140), fill("#f4f0e8"))
        cv.drawRect(skia.Rect.MakeLTRB(x0, 945, x1, 955), fill("#f4f0e8"))
        cv.drawRect(skia.Rect.MakeLTRB(x0, 760, x1, 1140), stroke("#d0ccc4", 3))
        # sconces
        for sx in (540, 960):
            cv.drawPath(rrect(sx - 26, 830, 52, 70, 20), fill("#fff2d0"))
            cv.drawCircle(sx, 860, 110, fill("#fff2d0", 0.25, blur=40))
        def inside_people(dx):
            def fn(c_):
                for p in st.get("people", ()):
                    if p.get("inside") and abs(p["x"] - dx) < 150:
                        q = dict(p, t=t + p.get("t_off", 0.0), legs=True)
                        s_ = q.get("s", 0.42)
                        person(c_, q["x"], feet_to_face(q.get("fy", HALL_FLOOR + 20), s_), s_, q)
            return fn
        door(cv, DOOR_B, "4B", "#4a6a8a", st.get("open_b", 0.0), inside="#f2c8cc", mat="hello", mat_col="#e0a0b0",
             deco="heart", inside_fn=inside_people(DOOR_B))
        door(cv, DOOR_C, "4C", "#4a6a8a", st.get("open_c", 0.0), inside="#a8bccc", mat="hey", mat_col="#8a9aa8",
             inside_fn=inside_people(DOOR_C))
        lift_doors(cv, st.get("lift_open", 0.0), st.get("lift_txt", "4"))
        # a plant by her door; his bike by his
        cv.drawPath(rrect(110, 1380, 70, 110, 12), fill("#c8745a"))
        for k in range(7):
            with Xf(cv, 145, 1380, rot=-60 + 20 * k):
                cv.drawPath(ellipse(0, -60, 18, 50), fill("#4a9a5a" if k % 2 else "#3a8a4a"))
    bg = to_bgr_float(s1)

    def draw(c2):
        with cam.layer(c2, 1.0):
            for p in sorted(st.get("people", ()), key=lambda q: q.get("fy", HALL_FLOOR + 20)):
                if p.get("inside"):
                    continue
                q = dict(p, t=t + p.get("t_off", 0.0), legs=p.get("legs", True))
                s_ = q.get("s", 0.42)
                fy = q.get("fy", HALL_FLOOR + 20)
                y = q.get("y", feet_to_face(fy, s_, q.get("pose", "stand")))
                person(c2, q["x"], y, s_, q)
    amb = (1.0, 0.97, 0.92)
    img = over_premul(bg, R._people_layer(draw, amb, 0.15, key_at=cam.to_screen(1.0, 540, 860), key="#fff0d0"))
    return K._finish_b(img, dict(st, keep_blue=False), t, cam)


# ================================================================= inside the lift
LIFT_BACK = (250.0, 330.0, 830.0, 1330.0)


def render_lift(Rr, st, t):
    """inside the lift, one-point perspective: steel walls, a handrail, the
    button panel and the floor display.  st: cam, floor (the number shown),
    people [dict: x, fy, s, + person keys], doors (0..1 shut .. open at the
    front, i.e. the edges of the frame)"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    l, tp, r, b = LIFT_BACK
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    FL, FR, FT, FB = -260.0, 1340.0, -300.0, 2300.0
    with cam.layer(cv, 1.0):
        cv.drawPath(poly([(FL, FT), (l, tp), (l, b), (FL, FB)]), fill("#a8aeb6", shader=lin((FL, 0), (l, 0),
                                                                                         ["#c4c8ce", "#9aa0a8"])))
        cv.drawPath(poly([(FR, FT), (r, tp), (r, b), (FR, FB)]), fill("#a8aeb6", shader=lin((FR, 0), (r, 0),
                                                                                         ["#c4c8ce", "#9aa0a8"])))
        for k in range(1, 6):
            u = k / 6
            for (X0, X1) in ((FL, l), (FR, r)):
                x = lerp(X0, X1, u)
                cv.drawLine(x, lerp(FT, tp, u), x, lerp(FB, b, u), stroke("#8a9098", 2, a=0.5))
        cv.drawPath(poly([(FL, FT), (FR, FT), (r, tp), (l, tp)]), fill("#d8dce0"))
        cv.drawPath(poly([(lerp(FL, l, 0.5) + 60, lerp(FT, tp, 0.5) + 10), (lerp(FR, r, 0.5) - 60, lerp(FT, tp, 0.5) + 10),
                          (r - 60, tp - 20), (l + 60, tp - 20)]), fill("#fffaf0"))
        cv.drawPath(poly([(FL, FB), (FR, FB), (r, b), (l, b)]), fill("#5a5450"))
        for k in range(1, 8):
            u = k / 8
            cv.drawLine(lerp(l, r, u), b, lerp(FL, FR, u), FB, stroke("#4a4440", 3))
        cv.drawRect(skia.Rect.MakeLTRB(l, tp, r, b), fill("#b8bec6", shader=lin((l, 0), (r, 0),
                                                                              ["#c8ccd2", "#a8aeb6", "#c8ccd2"])))
        cv.drawRect(skia.Rect.MakeLTRB(l + 30, tp + 30, r - 30, tp + 520), fill("#cfd8e0"))
        cv.drawRect(skia.Rect.MakeLTRB(l + 30, tp + 30, r - 30, tp + 520), stroke("#8a9098", 4))
        for k in range(3):
            cv.drawLine(l + 60 + 120 * k, tp + 60, l + 160 + 120 * k, tp + 200, stroke("#ffffff", 8, a=0.25))
        cv.drawRect(skia.Rect.MakeLTRB(l - 4, 1010, r + 4, 1024), fill("#e0e4e8"))
        for (X0, X1) in ((FL, l), (FR, r)):          # the handrails on the side walls
            u0, u1 = 0.35, 1.0
            p = skia.Path()
            p.moveTo(lerp(X0, X1, u0), lerp(FT, tp, u0) + (1017 - tp) * lerp((FB - FT) / (b - tp), 1.0, u0))
            p.lineTo(X1, 1017)
            cv.drawPath(p, stroke("#e0e4e8", 16, cap="round"))
        # the button panel on the right wall
        u = 0.55
        px = lerp(FR, r, u)
        pt = lerp(FT, tp, u) + 600 * lerp(2.6, 1.0, u)
        cv.drawPath(poly([(px - 70, pt), (px + 10, pt + 40), (px + 10, pt + 560), (px - 70, pt + 620)]),
                    fill("#8a9098"))
        for k in range(6):
            yy = pt + 120 + 76 * k
            cv.drawPath(ellipse(px - 30, yy, 18, 22), fill("#ffb050" if (6 - k) == 1 else "#e8eaec"))
            R.text(cv, str(6 - k), px - 30, yy + 9, UI_B, 22, "#3a3a3a")
        cv.drawPath(poly([(px - 66, pt + 20), (px + 6, pt + 50), (px + 6, pt + 110), (px - 66, pt + 90)]),
                    fill("#1a1a1e"))
        R.text(cv, st.get("floor", "4") + " ▼", px - 30, pt + 90, UI_B, 30, "#ff8a3a")
    bg = to_bgr_float(s1)

    def draw(c2):
        with cam.layer(c2, 1.0):
            for p in sorted(st.get("people", ()), key=lambda q: q.get("fy", 1700)):
                q = dict(p, t=t + p.get("t_off", 0.0), legs=p.get("legs", True))
                s_ = q.get("s", 0.9)
                fy = q.get("fy", 1760)
                y = q.get("y", feet_to_face(fy, s_, q.get("pose", "stand")))
                person(c2, q["x"], y, s_, q)
    img = over_premul(bg, R._people_layer(draw, (0.98, 1.0, 1.0), 0.2, key_at=(540, 200), key="#f0f8ff"))
    return K._finish_b(img, dict(st, keep_blue=False), t, cam)


# ================================================================= the phone, close
def _bokeh(cv, cols, seed, t, dark="#0a0c18"):
    cv.drawRect(skia.Rect.MakeLTRB(-400, -400, W + 400, H + 400), fill(dark))
    for i in range(26):
        x = -100 + 1280 * hash01(seed, i, 1)
        y = -100 + 2100 * hash01(seed, i, 2)
        r = 40 + 110 * hash01(seed, i, 3)
        a = (0.15 + 0.3 * hash01(seed, i, 4)) * (0.8 + 0.2 * math.sin(t * 1.3 + i))
        cv.drawCircle(x, y, r, fill(cols[i % len(cols)], a, blur=r * 0.15))


def render_phone(Rr, st, t):
    """the phone held up close in two hands, the room a blur of lights behind.
    st: phone (the phone_screen keys: theme, name, msgs, ...), who ('zoe' |
    'leo': whose hands), cam (depth 1 = the phone), x, y, s, rot, tap (thumb
    tip in phone units), bg ('her' | 'his' | 'day'), buzz"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    bgk = st.get("bg", "her")
    with cam.layer(cv, 0.5):
        if bgk == "her":
            _bokeh(cv, ["#ffd27a", "#ffb0c8", "#bfe0ff", "#ffe8a0"], 3, t, dark="#140e20")
        elif bgk == "his":
            _bokeh(cv, ["#6a8aff", "#a060ff", "#5ad0ff"], 5, t, dark="#06080e")
        elif bgk == "lift":
            _bokeh(cv, ["#e8eef4", "#c8d0d8", "#fff8e8"], 7, t, dark="#8a9098")
        else:
            _bokeh(cv, ["#fff6e0", "#f0d8b0", "#ffffff"], 9, t, dark="#d8c8b0")
    who = st.get("who", "zoe")
    P = pal(who, st.get("outfit"))
    ph = dict(st.get("phone", {}), t=t)
    x, y, s = st.get("x", 540.0), st.get("y", 1000.0), st.get("s", 1.32)
    buzz = st.get("buzz", 0.0)
    rot = st.get("rot", 0.0) + math.sin(t * 70) * 1.5 * buzz
    x += math.sin(t * 90) * 8 * buzz
    night = bgk in ("her", "his")
    amb = (0.62, 0.62, 0.78) if night else (1.0, 0.98, 0.95)
    with cam.layer(cv, 1.0):
        cv.save()
        cv.rotate(0)
        with Xf(cv, x, y, rot=rot):
            with lit(cv, amb, "#cfe0ff", 0.5 if night else 0.0, cam.to_screen(1.0, x, y), 900):
                close_thumbs(cv, 0, 0, s, P, behind=True)
            phone(cv, 0, 0, s, ph)
            with lit(cv, amb, "#cfe0ff", 0.55 if night else 0.0, cam.to_screen(1.0, x, y - 200), 900):
                close_thumbs(cv, 0, 0, s, P, tap=st.get("tap"), t=t)
        cv.restore()
    img = to_bgr_float(s1)
    return K._finish_b(img, dict(st, keep_blue=False), t, cam)


# ----------------------------------------------------------------- odds and ends
def key_pos(ch, kb=1.0):
    """where a key sits on the phone's keyboard (phone units), for the thumb"""
    top = 600 - 470 * ease_io(clamp(kb))
    rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
    kw, kh, gx = 48, 74, 7.6
    c = ch.lower()
    for r_, row in enumerate(rows):
        if c in row:
            n = len(row)
            x = -(n * kw + (n - 1) * gx) / 2 + row.index(c) * (kw + gx) + kw / 2
            return (x, top + 18 + r_ * (kh + 16) + kh / 2)
    return (-6.0, top + 18 + 3 * (kh + 16) + kh / 2)          # space, emoji, punctuation


def typed(text, t0, t1, t):
    """the draft as it types on between t0 and t1 (emoji count as one key)"""
    chars = list(text)
    n = int(round(len(chars) * clamp((t - t0) / max(1e-6, t1 - t0))))
    return "".join(chars[:n]), (chars[n - 1] if 0 < n < len(chars) + 1 and t < t1 + 0.05 and t >= t0 else None)


def pizza_box(cv, x, y, s, a=1.0, slices=0, pineapple=True):
    """an open pizza box (lid up behind), the slices left in it"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(poly([(-120, -10), (120, -10), (110, -150), (-110, -150)]), fill("#e8d4ac", a))
        cv.drawPath(poly([(-120, -10), (120, -10), (110, -150), (-110, -150)]), stroke("#b89c70", 3, a=a))
        cv.drawCircle(0, -80, 34, stroke("#c84a3a", 5, a=a))
        R.text(cv, "PIZZA", 0, -70, F_XBOLD, 22, "#c84a3a", a=a)
        cv.drawPath(poly([(-130, -10), (130, -10), (150, 40), (-150, 40)]), fill("#f0dcb4", a))
        cv.drawPath(ellipse(0, 14, 110, 22), fill("#d8c098", a))
        for i in range(slices):
            ang = -60 + 40 * i
            with Xf(cv, 0, 14, rot=ang):
                cv.drawPath(poly([(0, 0), (-40, -18), (40, -18)]), fill("#f0b850", a))
        for i in range(6):                  # crumbs, a crust
            cv.drawCircle(-80 + 160 * hash01(i, 31), 6 + 16 * hash01(i, 32), 4, fill("#c89048", a))
        cv.drawPath(rrect(30, 4, 60, 14, 7), fill("#c88a40", a))
        if pineapple:
            cv.drawPath(rrect(-50, 6, 16, 12, 3), fill("#f6d84a", a))


def selfie_avatar(cv, x, y, r):
    """the contact photo at the end: the two of them, cheek to cheek"""
    cv.save()
    p = skia.Path()
    p.addCircle(x, y, r)
    cv.clipPath(p, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), fill("#f6c8a8"))
    person(cv, x - r * 0.38, y + r * 0.05, r / 120, dict(who="zoe", smile=1.0, tilt=8, turn=0.2, t=0.3, arms="none",
                                                          bot=300))
    person(cv, x + r * 0.42, y + r * 0.02, r / 120, dict(who="leo", smile=1.0, tilt=-6, turn=-0.2, t=0.5,
                                                          arms="none", bot=300))
    cv.restore()
