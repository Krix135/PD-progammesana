"""Sets, characters and props for "The Red Thread" (2D, vector, fully
procedural).

Every frame is drawn in code with skia, in the style of the earlier films
(it reuses their renderer, faces and hands).  New here:

  people   Hana (the narrator: long straight black hair with a blunt fringe,
           a camel coat over a cream knit, white wired earphones) and Ren
           (the shy boy: soft messy black hair over his brows, an olive parka
           over an oatmeal hoodie, a yellow umbrella).  From the waist up,
           front and back, and full length (standing, walking).  Passers-by
           with their own colours, some with umbrellas.
  thread   the red thread: a glowing line with a soft halo and sparks, tied
           to a little finger in a tiny bow; it sags, sways, tugs and fades
  room     render_room()    her bedroom at dawn: the bed, the window, the
                            thread running out of it
  street   render_street()  the city from the side: shop fronts, trees,
                            lamps, people walking; morning, rain, crowds,
                            dusk; the bus stop
  bridge   render_bridge()  the river, a long bridge, the skyline; far off,
                            another bridge
  crowd    render_crowd()   a crossing seen from above: umbrellas, people,
                            the zebra stripes, the thread weaving through
  map      render_map()     the city as a map: the river, the parks, the
                            roads, her path drawn in red, his in red too
  scroll   render_scroll()  the legend on old paper: the moon, the old man,
                            two little figures and the thread
  inserts  hands: her little finger with the bow; two hands meeting; their
           little fingers hooked; earphones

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
for sub in ("umbrella-girl", "paper-planes", "first-date", "lost-ring", "snow-heart", "last-bus", "night-shift",
            "rival"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_bus as B  # noqa: E402
import toon_chars as C  # noqa: E402
import toon_date as D  # noqa: E402
import toon_night as N  # noqa: E402
import toon_planes as PP  # noqa: E402
import toon_rival as R  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01, lerp,  # noqa: E402
                      lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P
F_XBOLD, F_BOLD = R.F_XBOLD, R.F_BOLD
THREAD, THREAD_HI, THREAD_GLOW = "#e8203a", "#ff8a8a", "#ff2a48"
UMB, UMB_SH, UMB_HI = "#f2c230", "#c8961a", "#ffe07a"

# ================================================================= people
HANA = dict(C.MAYA, skin="#f6d6c0", skin_sh="#ddb096", skin_dk="#c08c70", blush="#f09a98",
            hair="#1f1d2a", hair_hi="#4c4862", hair_sh="#0b0a12", brow="#1f1a22", lash="#141018",
            iris_top="#2a1a14", iris_bot="#6a4430", lips="#d87a7a", mouth="#5a2a2c",
            coat="#cfa46c", coat_sh="#a87e48", coat_hi="#e6c48e", knit="#f3ece0", knit_sh="#d8cfbf",
            jumper="#cfa46c", jumper_sh="#a87e48", jumper_hi="#e6c48e",          # her sleeves, for the shared arms
            shirt="#f3ece0", shirt_sh="#d8cfbf",
            pants="#2c3040", pants_sh="#1c1f2a", shoes="#f2f0ea", shoes_sh="#c8c4ba", phones="#f6f6f4")
REN = dict(C.BOY, skin="#ebc8aa", skin_sh="#cfa284", skin_dk="#b28264", blush="#ec9a8e",
           hair="#2a2224", hair_hi="#5a4c50", hair_sh="#120e10", brow="#231b1c", lash="#18120f",
           iris_top="#24160e", iris_bot="#6a4a30", lips="#c08070", mouth="#4a2622",
           parka="#64704a", parka_sh="#4a5436", parka_hi="#7e8a5e", hood="#ddd5c4", hood_sh="#bdb3a0",
           shirt="#64704a", shirt_sh="#4a5436", uni="#64704a", uni_sh="#4a5436",   # his sleeves
           pants="#3a3d46", pants_sh="#262830", shoes="#e8e8e4", shoes_sh="#b8b8b2")
PALS = {"hana": HANA, "ren": REN}

EXTRA_SKIN = R.EXTRA_SKIN
EXTRA_HAIR = R.EXTRA_HAIR + [("#c8c0b8", "#e8e2da", "#9a928a")]
EXTRA_COAT = [("#3f6a8a", "#2c4e6a"), ("#8a4a5a", "#6a3442"), ("#4a4f5a", "#33373f"), ("#9a8a6a", "#7a6c50"),
              ("#2f5a4a", "#1f4034"), ("#6a5a8a", "#4c3e6a"), ("#b86a3a", "#8c4e26"), ("#3a3a42", "#26262c"),
              ("#7a8a9a", "#5a6a7a")]
UMB_COLS = [("#2a3a5a", "#1a2640"), ("#5a2a3a", "#3e1a26"), ("#2a2a2e", "#141416"), ("#3a6a5a", "#284a3e"),
            ("#8a8a90", "#66666c"), ("#6a4a8a", "#4c3268"), ("#c8c8cc", "#9a9aa0"), ("#3a5a8a", "#284068")]


def pal(who, seed=0, over=None):
    if who == "extra":
        sk = EXTRA_SKIN[seed % len(EXTRA_SKIN)]
        hr = EXTRA_HAIR[(seed * 3 + 1) % len(EXTRA_HAIR)]
        co = EXTRA_COAT[(seed * 5 + 2) % len(EXTRA_COAT)]
        base = dict(HANA if seed % 2 == 0 else REN)
        base.update(skin=sk[0], skin_sh=sk[1], skin_dk=shade(sk[1], 0.88), hair=hr[0], hair_hi=hr[1], hair_sh=hr[2],
                    brow=shade(hr[0], 0.8), coat=co[0], coat_sh=co[1], coat_hi=shade(co[0], 1.15),
                    jumper=co[0], jumper_sh=co[1], jumper_hi=shade(co[0], 1.15), parka=co[0], parka_sh=co[1],
                    parka_hi=shade(co[0], 1.15), shirt=co[0], shirt_sh=co[1], uni=co[0], uni_sh=co[1],
                    knit=("#e8e4dc", "#3a3a42", "#c84a4a", "#d8c8a0")[seed % 4],
                    hood=("#9a9aa2", "#e0d8c8", "#4a4a52")[seed % 3],
                    pants=("#2c3040", "#3a3a3e", "#4a3e34", "#1e2230")[seed % 4],
                    iris_top="#24160e", iris_bot="#6a4a30")
        P = base
    else:
        P = dict(PALS[who])
    if over:
        P.update(over)
    return P


def is_female(who, seed=0):
    return who == "hana" or (who == "extra" and seed % 2 == 0)


# ----------------------------------------------------------------- hair
def _hana_hair_back(cv, c, s, P, st):
    """long, straight, past the shoulders"""
    dx = st.get("turn", 0.0) * 9
    t = st.get("t", 0.0)
    sw = math.sin(t * 1.7) * 3 + st.get("wind", 0.0) * 14
    pts = [(-60 + dx, -40), (-70 + dx, 30), (-86 + sw * 0.5, 160), (-92 + sw, 250), (-40 + sw, 262), (40 + sw, 262),
           (92 + sw, 250), (86 + sw * 0.5, 160), (70 + dx, 30), (60 + dx, -40), (dx, -96)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4),
                fill(P["hair_sh"], shader=lin(_P(c, s, 0, -90), _P(c, s, 0, 260), [P["hair"], P["hair_sh"]])))


def _hana_hair_front(cv, c, s, P, st):
    """a blunt fringe at her brows, long side curtains falling over her shoulders"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    sw = wobble(t, 0.4, 1.4, 1.6) + st.get("wind", 0.0) * 12
    hs = lin(_P(c, s, 0, -100), _P(c, s, 0, 0), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.45, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-58 + dx * 0.4, -6), (-62 + dx * 0.5, -42), (-44 + dx * 0.8, -80), (dx, -96), (44 + dx * 0.9, -80),
           (62 + dx * 0.5, -42), (58 + dx * 0.3, -6), (52 + dx * 0.5, -30), (40 + dx, -40), (0 + dx, -44),
           (-40 + dx, -40), (-52 + dx * 0.5, -30)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    # the blunt fringe: straight across, a few soft points
    fr = skia.Path()
    fr.moveTo(*_P(c, s, -52 + dx * 0.6, -50))
    fr.cubicTo(*_P(c, s, -40 + dx, -92), *_P(c, s, 40 + dx, -92), *_P(c, s, 52 + dx * 0.6, -50))
    edge = [(52 + dx * 0.6, -50), (50 + dx * 0.7, -22)]
    for i in range(9):
        x = 46 - i * 11.5 + dx
        edge += [(x, -18 + 2.5 * math.sin(i * 1.7)), (x - 6, -23)]
    edge += [(-50 + dx * 0.7, -22), (-52 + dx * 0.6, -50)]
    for x, y in edge:
        fr.lineTo(*_P(c, s, x, y))
    fr.close()
    cv.drawPath(fr, hp)
    for k in range(8):
        p = skia.Path()
        x = -40 + 11 * k + dx
        p.moveTo(*_P(c, s, x * 0.7, -84))
        p.quadTo(*_P(c, s, x, -60), *_P(c, s, x + 1, -24))
        cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.4))
    # the shine across the crown
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -34 + dx, -74))
    sh.quadTo(*_P(c, s, dx, -88), *_P(c, s, 34 + dx, -74))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.55, blur=1.5 * s))
    # the side curtains, down over the shoulders
    for sd in (-1, 1):
        far = 1 - 0.4 * max(0.0, sd * turn)
        x0 = sd * 56 * far + dx * 0.5
        w0 = sd * 18
        cur = [(x0 - w0, -46), (x0 + sd * 8, -30), (x0 + sd * 12 + sw * 0.4, 40), (x0 + sd * 22 + sw * 0.8, 120),
               (x0 + sd * 26 + sw, 176), (x0 + sd * 4 + sw, 182), (x0 - sd * 6 + sw * 0.8, 120),
               (x0 - sd * 12 + sw * 0.4, 40), (x0 - sd * 14, -10), (x0 - sd * 16, -36)]
        cv.drawPath(spline([_P(c, s, x, y) for x, y in cur], tension=0.4),
                    fill(P["hair"], shader=lin(_P(c, s, 0, -40), _P(c, s, 0, 180), [P["hair"], P["hair_sh"]])))
        for k in range(3):
            p = skia.Path()
            p.moveTo(*_P(c, s, x0 - sd * 4 + sd * 5 * k, -20))
            p.quadTo(*_P(c, s, x0 + sd * 4 * k + sw * 0.4, 60), *_P(c, s, x0 + sd * (6 + 6 * k) + sw, 170))
            cv.drawPath(p, stroke(P["hair_hi"], 1.2 * s, a=0.35))


def _ren_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    pts = [(-58 + dx, -30), (-62 + dx, 6), (-54, 34), (54, 34), (62 + dx, 6), (58 + dx, -30), (dx, -100)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts]), fill(P["hair_sh"]))


def _ren_hair_front(cv, c, s, P, st):
    """soft, messy, a heavy fringe that falls over his brows"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    sw = wobble(t, 0.3, 1.3, 1.5) + st.get("wind", 0.0) * 10
    wet = st.get("wet", 0.0)
    hs = lin(_P(c, s, 0, -120), _P(c, s, 0, -10), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.5, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-58 + dx * 0.4, -4), (-64 + dx * 0.5, -40), (-50 + dx * 0.8, -84), (dx, -104), (50 + dx * 0.9, -84),
           (64 + dx * 0.5, -40), (58 + dx * 0.3, -4), (52 + dx * 0.5, -30), (30 + dx, -46), (0 + dx, -50),
           (-30 + dx, -46), (-52 + dx * 0.5, -30)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    # tufts on top
    for i, (x, y, a) in enumerate(((-30, -96, -30), (0, -106, -8), (28, -98, 20), (48, -82, 40))):
        p = skia.Path()
        p.moveTo(*_P(c, s, x - 16 + dx, y + 14))
        p.quadTo(*_P(c, s, x + dx + math.sin(math.radians(a)) * 20, y - 18 - 4 * (1 - wet)),
                 *_P(c, s, x + 16 + dx, y + 14))
        p.close()
        cv.drawPath(p, hp)
    # the fringe: pointed clumps falling forward, down to his brows
    clumps = [(-48, -18), (-34, -12), (-20, -8), (-4, -10), (12, -6), (28, -12), (44, -16)]
    for i, (x, yb) in enumerate(clumps):
        xb = x + dx + sw * (0.5 + 0.1 * i)
        yb = yb + 6 * wet
        p = skia.Path()
        p.moveTo(*_P(c, s, x - 16 + dx, -62))
        p.quadTo(*_P(c, s, x - 12 + dx + sw * 0.3, -34), *_P(c, s, xb + 2, yb))
        p.quadTo(*_P(c, s, x + 8 + dx + sw * 0.3, -34), *_P(c, s, x + 14 + dx, -62))
        p.close()
        cv.drawPath(p, fill(P["hair"], shader=lin(_P(c, s, 0, -70), _P(c, s, 0, 0), [P["hair"], P["hair_sh"]])))
    for k in range(5):
        p = skia.Path()
        p.moveTo(*_P(c, s, -40 + 18 * k + dx, -84))
        p.quadTo(*_P(c, s, -36 + 18 * k + dx, -50), *_P(c, s, -34 + 18 * k + dx + sw * 0.5, -20))
        cv.drawPath(p, stroke(P["hair_sh"], 1.2 * s, a=0.45))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -26 + dx, -88))
    sh.quadTo(*_P(c, s, 4 + dx, -100), *_P(c, s, 34 + dx, -86))
    cv.drawPath(sh, stroke(P["hair_hi"], 5 * s, a=0.45, blur=1.5 * s))
    # over the ears
    for sd in (-1, 1):
        if sd * turn < 0.4:
            cv.drawPath(poly([_P(c, s, sd * 50 + dx * 0.3, -40), _P(c, s, sd * 64 + dx * 0.3, -20),
                              _P(c, s, sd * 58 + dx * 0.3, 8), _P(c, s, sd * 52 + dx * 0.3, -6)]), fill(P["hair"]))
    if wet > 0:      # drops in his hair
        for i in range(5):
            cv.drawCircle(*_P(c, s, -40 + 20 * i + dx, -20 + 8 * hash01(i, 5)), 2.4 * s, fill("#ffffff", 0.7 * wet))


def _extra_hair(cv, c, s, P, st, seed, part):
    kind = seed % 4
    if part == "back":
        if kind == 0:
            _hana_hair_back(cv, c, s, P, st)
        elif kind == 2:
            R._iris_hair_back(cv, c, s, dict(P, scrunchie=P["coat_sh"]), dict(st, cap=True))
        else:
            _ren_hair_back(cv, c, s, P, st)
        return
    if kind == 0:
        _hana_hair_front(cv, c, s, P, st)
    elif kind == 1:
        R._leo_hair_front(cv, c, s, P, st)
    elif kind == 2:
        N._mia_hair_front(cv, c, s, P, st)
    else:
        _ren_hair_front(cv, c, s, P, st)


# ----------------------------------------------------------------- clothes
def _hana_torso(cv, c, s, P, dx, by, st):
    """the camel coat, open over a cream knit with a high neck"""
    bot = st.get("bot", 440)
    pts = [(-30 + dx, 86 + by), (-92 + dx, 100 + by), (-130 + dx, 160), (-134 + dx, bot - 40), (-130 + dx, bot),
           (0 + dx, bot + 4), (130 + dx, bot), (134 + dx, bot - 40), (130 + dx, 160), (92 + dx, 100 + by),
           (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts], tension=0.4)
    cv.drawPath(body, fill(P["coat"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                 [P["coat_hi"], P["coat"], P["coat_sh"]])))
    # the knit between the open fronts
    kn = poly([_P(c, s, -40 + dx, 92 + by), _P(c, s, 40 + dx, 92 + by), _P(c, s, 36 + dx, bot + 4),
               _P(c, s, -36 + dx, bot + 4)])
    cv.drawPath(kn, fill(P["knit"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [P["knit"], P["knit_sh"]])))
    cv.save()
    cv.clipPath(kn, doAntiAlias=True)
    for k in range(8):
        x = -36 + 10 * k + dx
        cv.drawLine(*_P(c, s, x, 110), *_P(c, s, x, bot), stroke(P["knit_sh"], 1.4 * s, a=0.5))
    cv.restore()
    # the high neck
    cv.drawPath(rrect(*_P(c, s, -34 + dx, 62 + by), 68 * s, 40 * s, 14 * s), fill(P["knit"]))
    for k in range(4):
        cv.drawLine(*_P(c, s, -30 + dx, 68 + 9 * k + by), *_P(c, s, 30 + dx, 68 + 9 * k + by),
                    stroke(P["knit_sh"], 1.2 * s, a=0.55))
    # the lapels
    for sd in (-1, 1):
        lp = poly([_P(c, s, sd * 38 + dx, 96 + by), _P(c, s, sd * 86 + dx, 108 + by), _P(c, s, sd * 64 + dx, 170),
                   _P(c, s, sd * 74 + dx, 186), _P(c, s, sd * 40 + dx, 300)])
        cv.drawPath(lp, fill(P["coat_hi"]))
        cv.drawPath(lp, stroke(P["coat_sh"], 1.8 * s))
        edge = skia.Path()
        edge.moveTo(*_P(c, s, sd * 40 + dx, 300))
        edge.lineTo(*_P(c, s, sd * 38 + dx, bot + 4))
        cv.drawPath(edge, stroke(P["coat_sh"], 3 * s))
    for k in range(2):
        cv.drawCircle(*_P(c, s, 56 + dx, 320 + 70 * k), 6 * s, fill(P["coat_sh"]))


def _ren_torso(cv, c, s, P, dx, by, st):
    """the olive parka, open over the oatmeal hoodie; the hood bunched behind his neck"""
    bot = st.get("bot", 440)
    sw = 1.08
    # the hood, behind the neck
    cv.drawPath(ellipse(*_P(c, s, dx, 88 + by), 78 * s, 30 * s), fill(P["hood_sh"]))
    pts = [(-30 + dx, 86 + by), (-92 * sw + dx, 102 + by), (-128 * sw + dx, 160), (-130 * sw + dx, bot - 40),
           (-126 * sw + dx, bot), (0 + dx, bot + 4), (126 * sw + dx, bot), (130 * sw + dx, bot - 40),
           (128 * sw + dx, 160), (92 * sw + dx, 102 + by), (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts], tension=0.4)
    cv.drawPath(body, fill(P["parka"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                  [P["parka_hi"], P["parka"], P["parka_sh"]])))
    hd = poly([_P(c, s, -46 + dx, 92 + by), _P(c, s, 46 + dx, 92 + by), _P(c, s, 40 + dx, bot + 4),
               _P(c, s, -40 + dx, bot + 4)])
    cv.drawPath(hd, fill(P["hood"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [P["hood"], P["hood_sh"]])))
    # the hoodie's neck and strings
    cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 40 * s, 14 * s), fill(P["hood_sh"]))
    cv.drawPath(ellipse(*_P(c, s, dx, 90 + by), 30 * s, 9 * s), fill(P["skin_sh"]))
    for sd in (-1, 1):
        cv.drawLine(*_P(c, s, sd * 14 + dx, 100 + by), *_P(c, s, sd * 18 + dx, 230), stroke(P["hood_sh"], 4 * s))
        cv.drawCircle(*_P(c, s, sd * 18 + dx, 234), 4.5 * s, fill(shade(P["hood_sh"], 0.85)))
    # the pocket of the hoodie
    cv.drawPath(rrect(*_P(c, s, -36 + dx, 330), 72 * s, 60 * s, 10 * s), stroke(P["hood_sh"], 2 * s))
    # the parka's fronts, a zip and a standing collar
    for sd in (-1, 1):
        fr = poly([_P(c, s, sd * 46 + dx, 86 + by), _P(c, s, sd * 64 + dx, 80 + by), _P(c, s, sd * 54 + dx, bot + 4),
                   _P(c, s, sd * 40 + dx, bot + 4)])
        cv.drawPath(fr, fill(P["parka_sh"]))
        cv.drawLine(*_P(c, s, sd * 42 + dx, 110), *_P(c, s, sd * 40 + dx, bot), stroke("#2a2c22", 2 * s, a=0.7))
        cv.drawPath(rrect(*_P(c, s, sd * 100 + dx - 26, 300), 52 * s, 50 * s, 6 * s), stroke(P["parka_sh"], 2 * s))
    cv.drawPath(spline([_P(c, s, x + dx, y + by) for x, y in ((-64, 80), (-50, 62), (0, 70), (50, 62), (64, 80),
                                                              (40, 96), (0, 100), (-40, 96))], tension=0.4),
                fill(P["parka_hi"]))


def _extra_torso(cv, c, s, P, dx, by, st, female):
    bot = st.get("bot", 440)
    pts = [(-30 + dx, 86 + by), (-90 + dx, 102 + by), (-128 + dx, 160), (-130 + dx, bot - 40), (-126 + dx, bot),
           (0 + dx, bot + 4), (126 + dx, bot), (130 + dx, bot - 40), (128 + dx, 160), (90 + dx, 102 + by),
           (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts], tension=0.4)
    cv.drawPath(body, fill(P["coat"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                 [P["coat_hi"], P["coat"], P["coat_sh"]])))
    cv.drawPath(poly([_P(c, s, -30 + dx, 92 + by), _P(c, s, 30 + dx, 92 + by), _P(c, s, dx, 200)]), fill(P["knit"]))
    cv.drawLine(*_P(c, s, dx, 200), *_P(c, s, dx, bot), stroke(P["coat_sh"], 3 * s))
    if not female:
        cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 36 * s, 12 * s), fill(P["hood"]))


def earphones(cv, c, s, P, st, dx, by, which=(-1, 1), into=None):
    """white wired earphones: a bud in each ear (which: the ears that have one),
    the cords meeting under the chin and running down into her coat"""
    turn = st.get("turn", 0.0)
    col = P.get("phones", "#f6f6f4")
    yj = (dx * 0.6, 190 + by)
    for sd in (-1, 1):
        ex = sd * 56 + turn * 6
        if sd * turn > 0.45:
            continue
        if sd in which:
            cv.drawPath(ellipse(*_P(c, s, ex, 10), 7 * s, 8 * s), fill(col))
            cv.drawPath(ellipse(*_P(c, s, ex, 10), 7 * s, 8 * s), stroke("#b8b8b4", 1 * s))
            cv.drawLine(*_P(c, s, ex, 16), *_P(c, s, ex - sd * 2, 34), stroke(col, 4 * s))
            p = skia.Path()
            p.moveTo(*_P(c, s, ex - sd * 2, 34))
            p.cubicTo(*_P(c, s, ex - sd * 2, 90), *_P(c, s, sd * 26 + dx * 0.5, 120), *_P(c, s, *yj))
            cv.drawPath(p, stroke(col, 2.2 * s))
    if into is None:
        p = skia.Path()
        p.moveTo(*_P(c, s, *yj))
        p.cubicTo(*_P(c, s, yj[0] + 4, 240), *_P(c, s, 46 + dx, 300), *_P(c, s, 60 + dx, 360))
        cv.drawPath(p, stroke(col, 2.4 * s))


# ----------------------------------------------------------------- hands with a little finger up
def pinky_hand(cv, x, y, s, rot, P, curl=1.0, pinky=1.0, side=1, view="back", bow=True, a_bow=1.0):
    """a small hand for the busts: (x, y) the wrist, fingers along rot (deg, 0 up).
    The three middle fingers curl in, the little finger stays up.  Returns the
    point where the thread is tied (the little finger's middle)"""
    skin, sh = P["skin"], P["skin_sh"]
    out = None
    with Xf(cv, x, y, rot=rot, sx=side * s, sy=s):
        cv.drawPath(rrect(-26, -64, 52, 66, 20), fill(skin))
        cv.drawPath(rrect(-26, -64, 52, 66, 20), stroke(sh, 1.4))
        # the curled fingers: knuckles
        for i in range(3):
            fx = -18 + i * 13
            L = lerp(40, 10, curl)
            cv.drawLine(fx, -60, fx, -60 - L, stroke(skin, 13))
            cv.drawPath(ellipse(fx, -62 - L * 0.5, 6.5, 7 + L * 0.3), stroke(sh, 1.2, a=0.6))
        # the little finger, up
        L = lerp(lerp(34, 10, curl), 40, pinky)
        px0, py0 = 21, -54
        ang = math.radians(lerp(0, 22, pinky))
        tip = (px0 + math.sin(ang) * L, py0 - math.cos(ang) * L)
        cv.drawLine(px0, py0, *tip, stroke(skin, 11))
        cv.drawLine(px0, py0, *tip, stroke(sh, 1.0, a=0.0))
        # the thumb
        cv.drawLine(-24, -26, -38, -52, stroke(skin, 14))
        cv.drawPath(ellipse(0, -30, 16, 14), fill(sh, 0.3, blur=4))
        mx, my = lerp(px0, tip[0], 0.45), lerp(py0, tip[1], 0.45)
        m = cv.getTotalMatrix()
        out = m.mapXY(mx, my)
        out = (out.x(), out.y())
    if bow:
        bow_knot(cv, out[0], out[1], s * 0.5, rot + (20 if side > 0 else -20), a=a_bow)
    return out


def bow_knot(cv, x, y, s, rot=0.0, a=1.0):
    """the thread tied in a tiny bow"""
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(rrect(-14 * s, -5 * s, 28 * s, 10 * s, 5 * s), fill(THREAD, a))
        for sd in (-1, 1):
            p = skia.Path()
            p.moveTo(0, 0)
            p.cubicTo(sd * 22 * s, -30 * s, sd * 46 * s, -10 * s, sd * 30 * s, 2 * s)
            p.cubicTo(sd * 22 * s, 8 * s, sd * 8 * s, 4 * s, 0, 0)
            cv.drawPath(p, fill("#b0102a", a))
            cv.drawPath(p, stroke(THREAD, 4 * s, a=a))
            hl = skia.Path()
            hl.moveTo(sd * 8 * s, -6 * s)
            hl.quadTo(sd * 22 * s, -20 * s, sd * 34 * s, -8 * s)
            cv.drawPath(hl, stroke(THREAD_HI, 2 * s, a=0.8 * a))
            q = skia.Path()
            q.moveTo(0, 2 * s)
            q.cubicTo(sd * 8 * s, 14 * s, sd * 20 * s, 18 * s, sd * 16 * s, 34 * s)
            cv.drawPath(q, stroke(THREAD, 4.5 * s, a=a))
        cv.drawCircle(0, 0, 6 * s, fill(THREAD_HI, a))
        cv.drawCircle(0, 0, 18 * s, fill(THREAD_GLOW, 0.35 * a, blur=8 * s))


# ----------------------------------------------------------------- arms
def _arms_t(cv, c, s, P, st, who, dx, by, phase, out):
    arms = st.get("arms", "none")
    if arms == "none":
        return
    female = who == "hana" or (who == "extra" and st.get("seed", 0) % 2 == 0)
    sl, sl_sh = (P["coat"], P["coat_sh"]) if female or who == "extra" else (P["parka"], P["parka_sh"])
    cuff = sl_sh
    k = ease_out(clamp(st.get("k", 1.0)))
    t = st.get("t", 0.0)
    sw = 1.0 if female else 1.08
    L = (-100 * sw + dx, 150 + by)
    Rr = (100 * sw + dx, 150 + by)
    arm = PP._arm

    def sleeve(a, e, h):
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, *h))
        cv.drawPath(p, stroke(sl_sh, 52 * s, cap="round"))
        cv.drawPath(p, stroke(sl, 44 * s, cap="round"))

    own = ("pinky", "follow", "umbrella", "phone_out", "heart", "pocket", "side")
    if phase == "pre" and arms in own:
        return
    if arms == "pinky":        # one hand up by her face, the little finger raised (screen right)
        side = st.get("side", 1)
        u = k
        hd = (side * lerp(110, 150, u) + dx, lerp(440, 40 + st.get("hand_y", 0), u))
        el = (side * lerp(150, 200, u) * sw + dx, lerp(330, 250, u))
        sleeve(Rr if side > 0 else L, el, hd)
        rot = side * lerp(170, 10 + st.get("hand_rot", 0), u)
        if side < 0:
            arm(cv, c, s, Rr, (140 * sw + dx, 340), (60 + dx, 440), P, sl, sl_sh, cuff, hand_rot=-160, open_k=0.2,
                flip=True)
        else:
            arm(cv, c, s, L, (-140 * sw + dx, 340), (-60 + dx, 440), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
        out["pinky"] = pinky_hand(cv, *_P(c, s, *hd), s * 0.95, rot, P, curl=0.9, pinky=u, side=side,
                                  bow=st.get("bow", True))
        return
    if arms == "follow":       # the arm out in front, the little finger leading (screen right)
        side = st.get("side", 1)
        reach = st.get("reach", 1.0)
        hd = (side * lerp(150, 290, reach) + dx, lerp(300, 170, reach) + 8 * math.sin(t * 2.0))
        el = (side * lerp(170, 210, reach) * sw + dx, lerp(330, 260, reach))
        if side > 0:
            arm(cv, c, s, L, (-140 * sw + dx, 340), (-60 + dx, 440), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
        else:
            arm(cv, c, s, Rr, (140 * sw + dx, 340), (60 + dx, 440), P, sl, sl_sh, cuff, hand_rot=-160, open_k=0.2,
                flip=True)
        sleeve(Rr if side > 0 else L, el, hd)
        out["pinky"] = pinky_hand(cv, *_P(c, s, *hd), s * 0.95, side * lerp(60, 80, reach), P, curl=0.9, pinky=1.0,
                                  side=side, bow=st.get("bow", True))
        return
    if arms == "umbrella":     # an umbrella in one hand (screen left), the other down
        hx = -70 + dx
        hy = 230
        sleeve(L, (-150 * sw + dx, 330), (hx, hy))
        cv.drawPath(ellipse(*_P(c, s, hx, hy), 22 * s, 26 * s), fill(P["skin"]))
        cv.drawPath(ellipse(*_P(c, s, hx, hy), 22 * s, 26 * s), stroke(P["skin_sh"], 1.4 * s))
        if st.get("pinky_out", False):
            hd = (250 + dx, 210 + 8 * math.sin(t * 2.0))
            sleeve(Rr, (190 * sw + dx, 290), hd)
            out["pinky"] = pinky_hand(cv, *_P(c, s, *hd), s * 0.95, 70, P, curl=0.9, pinky=1.0, side=1,
                                      bow=st.get("bow", True))
        else:
            arm(cv, c, s, Rr, (140 * sw + dx, 340), (60 + dx, 440), P, sl, sl_sh, cuff, hand_rot=-160, open_k=0.2,
                flip=True)
        out["umbrella"] = (hx, hy)
        return
    if arms == "phone_out":    # one hand up at her ear, taking an earphone out
        u = k
        arm(cv, c, s, L, (-140 * sw + dx, 340), (-60 + dx, 440), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
        hd = (lerp(70, 90, u) + dx, lerp(40, 70, u))
        sleeve(Rr, (170 * sw + dx, 260), hd)
        PP.hand(cv, *_P(c, s, *hd), s * 0.95, -30, P, open_k=0.15, flip=True)
        if u > 0.3:
            bx, by_ = _P(c, s, hd[0] - 6, hd[1] - 50)
            cv.drawPath(ellipse(bx, by_, 7 * s, 8 * s), fill(P.get("phones", "#f6f6f4")))
        return
    if arms == "heart":        # a hand on her chest
        arm(cv, c, s, L, (-140 * sw + dx, 340), (-60 + dx, 440), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
        arm(cv, c, s, Rr, (150 * sw + dx, 330), (30 + dx, 230), P, sl, sl_sh, cuff, hand_rot=-70, open_k=0.6,
            flip=True)
        return
    if arms == "pocket":
        for sd, shp in ((-1, L), (1, Rr)):
            sleeve(shp, (sd * 140 * sw + dx, 320), (sd * 96 + dx, 400))
        return
    if arms == "side":
        for sd, shp in ((-1, L), (1, Rr)):
            arm(cv, c, s, shp, (sd * 142 * sw + dx, 300), (sd * 132 + dx, 430), P, sl, sl_sh, cuff,
                hand_rot=sd * 172, open_k=0.3, flip=sd > 0)
        return
    # anything else: the shared poses (neck, cross, lap, wave, ...)
    P2 = dict(P, jumper=sl, jumper_sh=sl_sh, shirt=sl, shirt_sh=sl_sh, uni=sl, uni_sh=sl_sh, coat=sl, coat_sh=sl_sh)
    R._arms_r(cv, c, s, P2, st, "iris" if female else "leo", dx, by, phase="pre" if phase == "pre" else "post")


def umbrella(cv, x, y, s, col=UMB, col_sh=UMB_SH, col_hi=UMB_HI, tilt=0.0, shaft=420, open_k=1.0, a=1.0,
             clear=False, inverted=False):
    """an umbrella, (x, y) the hand on its handle; the canopy above (clear: a
    see-through plastic one)"""
    if clear:
        col, col_sh, col_hi = "#e8f0f6", "#b8c8d6", "#ffffff"
    with Xf(cv, x, y, rot=tilt):
        top = -shaft * s
        cv.drawLine(0, 30 * s, 0, top, stroke("#3a3a3a", 6 * s, a=a))
        hook = skia.Path()
        hook.moveTo(0, 20 * s)
        hook.quadTo(0, 50 * s, -16 * s, 46 * s)
        cv.drawPath(hook, stroke("#5a3a2a", 7 * s, a=a))
        w = 290 * s * open_k + 40 * s
        hgt = 130 * s
        can = skia.Path()
        can.moveTo(-w, top + hgt * 0.75)
        can.cubicTo(-w * 0.9, top - hgt * 0.55, w * 0.9, top - hgt * 0.55, w, top + hgt * 0.75)
        n = 6
        for i in range(n, -1, -1):
            xx = -w + 2 * w * i / n
            if i < n:
                can.quadTo(xx + w / n, top + hgt * 0.5, xx, top + hgt * 0.75)
        can.close()
        if inverted:       # blown inside out: the canopy cupped upward, the ribs poking out
            cup = skia.Path()
            cup.moveTo(-w * 0.8, top - hgt * 0.9)
            cup.cubicTo(-w * 0.5, top + hgt * 0.5, w * 0.5, top + hgt * 0.5, w * 0.8, top - hgt * 0.9)
            for i in range(6, -1, -1):
                xx = -w * 0.8 + 1.6 * w * i / 6
                cup.lineTo(xx, top - hgt * (0.9 + 0.25 * (i % 2)))
            cup.close()
            cv.drawPath(cup, fill(col, a, shader=lin((0, top - hgt), (0, top + hgt * 0.4), [col_hi, col, col_sh])))
            for i in range(7):
                xx = -w * 0.8 + 1.6 * w * i / 6
                cv.drawLine(0, top + hgt * 0.2, xx * 1.08, top - hgt * (1.0 + 0.3 * (i % 2)),
                            stroke("#3a3a3a", 3 * s, a=a))
            return
        if clear:
            cv.drawPath(can, fill(col, 0.28 * a))
            cv.drawPath(can, stroke("#ffffff", 3 * s, a=0.7 * a))
            for i in range(9):      # drops on the plastic
                cv.drawCircle(-w * 0.7 + 1.4 * w * hash01(i, 41), top - hgt * 0.2 + hgt * 0.8 * hash01(i, 42),
                              (3 + 3 * hash01(i, 43)) * s, fill("#ffffff", 0.6 * a))
        else:
            cv.drawPath(can, fill(col, a, shader=lin((0, top - hgt * 0.4), (0, top + hgt * 0.75),
                                                     [col_hi, col, col_sh])))
        for i in range(1, n):
            xx = -w + 2 * w * i / n
            rib = skia.Path()
            rib.moveTo(0, top - hgt * 0.34)
            rib.quadTo(xx * 0.6, top - hgt * 0.2, xx, top + hgt * 0.6)
            cv.drawPath(rib, stroke(col_sh, 2 * s, a=0.6 * a))
        cv.drawLine(0, top - hgt * 0.34, 0, top - hgt * 0.34 - 24 * s, stroke("#3a3a3a", 6 * s, a=a))


# ----------------------------------------------------------------- the bust (front)
def bust(cv, x, y, s, st):
    """Hana, Ren or a passer-by ('extra', st seed) from the waist up, face
    centre at (x, y), s px per unit.  st: who, arms, k, side, the face keys
    of toon_chars (turn, look, lookv, smile, mouth, brow, brow_up, tear,
    blush, blink, eyes_closed), tilt, earphones (tuple of ears), wet, wind,
    umbrella (dict or None).  Returns {'pinky': (x, y)} for a raised little
    finger"""
    who = st.get("who", "hana")
    seed = st.get("seed", 0)
    P = pal(who, seed, st.get("pal_over"))
    female = is_female(who, seed)
    t = st.get("t", 0.0)
    c = (x, y + st.get("bounce", 0.0))
    st = dict(st)
    st.setdefault("blink", blink_curve(t + (1.7 if female else 0.4) + seed * 0.37, 2.9 if female else 2.3))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    out = {}
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4 + st.get("breath", 0.0) * 6 * math.sin(t * 7)
    if who == "hana":
        _hana_hair_back(cv, c, s, P, st)
    elif who == "ren":
        _ren_hair_back(cv, c, s, P, st)
    else:
        _extra_hair(cv, c, s, P, st, seed, "back")
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
    if who == "hana":
        _hana_torso(cv, c, s, P, dx, by, st)
    elif who == "ren":
        _ren_torso(cv, c, s, P, dx, by, st)
    else:
        _extra_torso(cv, c, s, P, dx, by, st, female)
    _arms_t(cv, c, s, P, st, who, dx, by, "pre", out)
    if st.get("arms") == "umbrella" and st.get("umbrella", True):     # the umbrella goes behind the head
        u = st.get("umbrella") if isinstance(st.get("umbrella"), dict) else {}
        umbrella(cv, *_P(c, s, -70 + dx, 230), s * 1.0, tilt=u.get("tilt", 6.0), shaft=u.get("shaft", 400),
                 col=u.get("col", UMB), col_sh=u.get("col_sh", UMB_SH), col_hi=u.get("col_hi", UMB_HI),
                 clear=u.get("clear", False), inverted=u.get("inverted", False))
    tilt = st.get("tilt", 0.0)
    pv = _P(c, s, dx * 0.5, 60)
    with Xf(cv, *pv, rot=tilt):
        cv.translate(-pv[0], -pv[1])
        if not female:
            for sd in (-1, 1):   # ears
                if sd * turn < 0.35:
                    cv.drawPath(ellipse(*_P(c, s, sd * 53 + dx * 0.2, 6), 9 * s, 16 * s), fill(P["skin_sh"]))
        C.head(cv, c, s, P, st, female=female)
        if who == "hana":
            _hana_hair_front(cv, c, s, P, st)
        elif who == "ren":
            _ren_hair_front(cv, c, s, P, st)
        else:
            _extra_hair(cv, c, s, P, st, seed, "front")
        if st.get("tear", 0.0) > 0.4:
            D._tear_track(cv, c, s, st)
        ep = st.get("earphones")
        if ep:
            earphones(cv, c, s, P, st, dx, by, which=ep, into=st.get("phones_into"))
        if st.get("sweat", 0.0) > 0:
            for i in range(3):
                cv.drawPath(ellipse(*_P(c, s, 58 + 6 * i, -30 + 26 * i), 4 * s, 6 * s), fill("#cfe6ff", 0.8 * st["sweat"]))
    _arms_t(cv, c, s, P, st, who, dx, by, "post", out)
    return out


# ----------------------------------------------------------------- the bust (back)
def back_bust(cv, x, y, s, st):
    """from behind.  st: who, seed, peek (-1..1), arms ('side' | 'follow' |
    'umbrella' | 'none')"""
    who = st.get("who", "hana")
    seed = st.get("seed", 0)
    P = pal(who, seed, st.get("pal_over"))
    female = is_female(who, seed)
    t = st.get("t", 0.0)
    c = (x, y)
    out = {}
    peek = st.get("peek", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    if who == "ren":
        col, col_hi, col_sh = P["parka"], P["parka_hi"], P["parka_sh"]
    else:
        col, col_hi, col_sh = P["coat"], P["coat_hi"], P["coat_sh"]
    sw = 1.0 if female else 1.08
    arms = st.get("arms", "side")

    def arm_line(a, e, h, w=44):
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, *h))
        cv.drawPath(p, stroke(col_sh, (w + 8) * s))
        cv.drawPath(p, stroke(col, w * s))

    bot = st.get("bot", 440)
    pts = [(-30, 86 + by), (-88 * sw, 104 + by), (-124 * sw, 160 + by), (-128 * sw, bot - 40), (-124 * sw, bot),
           (0, bot + 4), (124 * sw, bot), (128 * sw, bot - 40), (124 * sw, 160 + by), (88 * sw, 104 + by),
           (30, 86 + by)]
    side = st.get("side", 1)
    if arms == "follow" and st.get("umb_too"):
        u = st["umb_too"]
        umbrella(cv, *_P(c, s, -side * 70, 220), s, tilt=u.get("tilt", 0.0), shaft=u.get("shaft", 330),
                 col=u.get("col", UMB), col_sh=u.get("col_sh", UMB_SH), col_hi=u.get("col_hi", UMB_HI))
    if arms == "follow":       # the arm reaching ahead (screen side), behind the body a little
        hd = (side * 300, 170 + 8 * math.sin(t * 2.0))
        arm_line((side * 100 * sw, 150 + by), (side * 210 * sw, 250), hd)
        out["pinky"] = pinky_hand(cv, *_P(c, s, *hd), s * 0.95, side * 75, P, curl=0.9, pinky=1.0, side=side,
                                  view="palm", bow=st.get("bow", True))
    if arms == "umbrella" and st.get("umbrella", True):
        u = st.get("umbrella") if isinstance(st.get("umbrella"), dict) else {}
        umbrella(cv, *_P(c, s, -60, 230), s, tilt=u.get("tilt", -4.0), shaft=u.get("shaft", 400),
                 col=u.get("col", UMB), col_sh=u.get("col_sh", UMB_SH), col_hi=u.get("col_hi", UMB_HI),
                 clear=u.get("clear", False), inverted=u.get("inverted", False))
    body = spline([_P(c, s, px, py) for px, py in pts], tension=0.4)
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [col_hi, col, col_sh])))
    cv.drawLine(*_P(c, s, 0, 120), *_P(c, s, 0, bot), stroke(col_sh, 2.5 * s, a=0.6))
    if arms in ("side", "follow", "umbrella"):
        for q in (-1, 1):
            if arms == "follow" and q == side:
                continue
            if arms == "follow" and st.get("umb_too"):
                arm_line((q * 100 * sw, 150 + by), (q * 140 * sw, 320), (q * 70, 220))
                continue
            if arms == "umbrella" and q == -1:
                arm_line((q * 100 * sw, 150 + by), (q * 140 * sw, 320), (q * 60, 230))
                out["umbrella"] = (q * 60, 230)
                continue
            arm_line((q * 100 * sw, 150 + by), (q * 140 * sw, 300), (q * 132, 430))
            cv.drawPath(ellipse(*_P(c, s, q * 132, 452), 22 * s, 28 * s), fill(P["skin_sh"]))
    # the collar / hood
    if who == "ren" or (who == "extra" and not female):
        cv.drawPath(ellipse(*_P(c, s, 0, 96 + by), 70 * s, 34 * s), fill(P["hood"]))
        cv.drawPath(ellipse(*_P(c, s, 0, 92 + by), 50 * s, 18 * s), fill(P["hood_sh"]))
    else:
        cv.drawPath(rrect(*_P(c, s, -46, 80 + by), 92 * s, 26 * s, 12 * s), fill(col_hi))
    cv.drawPath(rrect(*_P(c, s, -18 + peek * 6, 30), 36 * s, 60 * s, 14 * s), fill(P["skin_sh"]))
    hx = peek * 8
    for q in (-1, 1):
        if q * peek > -0.5 and not female:
            cv.drawPath(ellipse(*_P(c, s, q * 54 + hx * 0.4, 4), 9 * s, 16 * s), fill(P["skin_sh"]))
    hp_sh = lin(_P(c, s, 0, -96), _P(c, s, 0, 44), [P["hair_hi"], P["hair"], P["hair_sh"]])
    kind = "hana" if who == "hana" else ("ren" if who == "ren" else ("long" if seed % 4 == 0 else "short"))
    if kind in ("hana", "long"):
        sw2 = math.sin(t * 1.7) * 4 + st.get("wind", 0.0) * 14
        hair = [(-58 + hx, -40), (-66 + hx, 30), (-84 + sw2 * 0.5, 160), (-90 + sw2, 250), (-40 + sw2, 262),
                (40 + sw2, 262), (90 + sw2, 250), (84 + sw2 * 0.5, 160), (66 + hx, 30), (58 + hx, -40), (hx, -96)]
        cv.drawPath(spline([_P(c, s, px, py) for px, py in hair], tension=0.4),
                    fill(P["hair"], shader=lin(_P(c, s, 0, -96), _P(c, s, 0, 262), [P["hair_hi"], P["hair"],
                                                                                    P["hair_sh"]], [0, 0.3, 1])))
        for kx in range(10):
            xx = -60 + 13 * kx
            ln = skia.Path()
            ln.moveTo(*_P(c, s, xx * 0.6 + hx, -80))
            ln.quadTo(*_P(c, s, xx + hx, 40), *_P(c, s, xx * 1.3 + sw2, 250))
            cv.drawPath(ln, stroke(P["hair_sh"], 1.3 * s, a=0.45))
        sh = skia.Path()
        sh.moveTo(*_P(c, s, -38 + hx, -66))
        sh.quadTo(*_P(c, s, hx, -82), *_P(c, s, 38 + hx, -66))
        cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.5, blur=1.5 * s))
    else:
        hair = [(-58 + hx, -30), (-60 + hx, 8), (-50, 30), (0, 38), (50, 30), (60 + hx, 8), (58 + hx, -30),
                (48 + hx, -80), (hx, -102), (-48 + hx, -80)]
        cv.drawPath(spline([_P(c, s, px, py) for px, py in hair]), fill(P["hair"], shader=hp_sh))
        for kx in range(8):
            xx = -42 + 12 * kx
            ln = skia.Path()
            ln.moveTo(*_P(c, s, xx + hx, 30))
            ln.quadTo(*_P(c, s, xx * 1.1 + hx, -30), *_P(c, s, xx * 0.6 + hx, -98))
            cv.drawPath(ln, stroke(P["hair_sh"], 1.3 * s, a=0.4))
        for i, (px, py) in enumerate(((-30, -96), (0, -106), (28, -98))):
            p = skia.Path()
            p.moveTo(*_P(c, s, px - 14 + hx, py + 12))
            p.quadTo(*_P(c, s, px + hx, py - 16), *_P(c, s, px + 14 + hx, py + 12))
            cv.drawPath(p, fill(P["hair"]))
    return out


# ----------------------------------------------------------------- full length
def figure(cv, x, y, s, st):
    """full length: legs, a coat's skirt, then the bust (front or back); face
    centre at (x, y).  st as bust/back_bust plus view, pose ('stand' | 'walk'
    | 'sit'), ph (step phase).  Returns the bust's anchors."""
    who = st.get("who", "hana")
    seed = st.get("seed", 0)
    P = pal(who, seed, st.get("pal_over"))
    pose = st.get("pose", "stand")
    bob = 0.0
    if pose == "walk":
        bob = -abs(math.sin(2 * math.pi * st.get("ph", 0.0))) * 10
    c = (x, y + bob * s)
    if st.get("shadow", True):
        fy = y + (790 if pose == "sit" else 1050) * s
        cv.drawPath(ellipse(x + 20 * s, fy, 150 * s, 26 * s), fill("#000", 0.25, blur=14 * s))
    N._legs_n(cv, c, s, P, pose, st.get("ph", 0.0), st.get("k", 0.0))
    if pose != "sit":          # the coat's skirt
        sway = math.sin(2 * math.pi * st.get("ph", 0.0)) * 12 if pose == "walk" else 0.0
        col, col_sh = (P["parka"], P["parka_sh"]) if who == "ren" else (P["coat"], P["coat_sh"])
        ln = 560 if who != "ren" else 500
        sk = poly([_P(c, s, -130, 420), _P(c, s, 130, 420), _P(c, s, 146 + sway, ln), _P(c, s, -146 + sway, ln)])
        cv.drawPath(sk, fill(col, shader=lin(_P(c, s, 0, 420), _P(c, s, 0, ln), [col, col_sh])))
        cv.drawLine(*_P(c, s, 0 if st.get("view") == "back" else 38, 430), *_P(c, s, sway * 0.5, ln),
                    stroke(col_sh, 3 * s, a=0.7))
    if st.get("view", "front") == "back":
        return back_bust(cv, x, c[1], s, st)
    return bust(cv, x, c[1], s, st)


# ================================================================= the thread
def thread_pts(a, b, sag=60.0, sway=0.0, t=0.0, n=40, wig=0.0, seed=0):
    """points along the thread from a to b: a soft catenary sag, a sway and
    a slow wiggle"""
    pts = []
    for i in range(n + 1):
        u = i / n
        x = lerp(a[0], b[0], u)
        y = lerp(a[1], b[1], u)
        bump = math.sin(math.pi * u)
        y += sag * bump
        x += sway * bump * math.sin(t * 1.3)
        if wig:
            x += wig * bump * math.sin(u * 9 + t * 3.1 + seed)
            y += wig * 0.6 * bump * math.cos(u * 7 - t * 2.3 + seed)
        pts.append((x, y))
    return pts


def thread(cv, pts, t=0.0, a=1.0, w=5.0, glow=1.0, sparks=1.0, seed=0, pulse=0.0):
    """draw the glowing thread along pts (screen px); w its core width"""
    if a <= 0.01 or len(pts) < 2:
        return
    path = skia.Path()
    path.moveTo(*pts[0])
    for i in range(1, len(pts) - 1):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
        path.quadTo(pts[i][0], pts[i][1], mx, my)
    path.lineTo(*pts[-1])
    g = glow * (1 + 0.35 * pulse)
    cv.drawPath(path, stroke(THREAD_GLOW, w * 9 * g, a=0.16 * a, blur=w * 6))
    cv.drawPath(path, stroke(THREAD_GLOW, w * 3.6, a=0.42 * a, blur=w * 1.6))
    cv.drawPath(path, stroke(THREAD, w * 1.15, a=a))
    cv.drawPath(path, stroke(THREAD_HI, w * 0.4, a=0.9 * a))
    if sparks > 0:      # little sparks drifting off it
        L = len(pts)
        for i in range(int(18 * sparks)):
            ph = (t * 0.35 + hash01(i, seed + 3)) % 1.0
            j = int(hash01(i, seed + 5) * (L - 1))
            px, py = pts[j]
            px += (hash01(i, seed + 7) - 0.5) * 30 + math.sin(t * 2 + i) * 6
            py -= ph * 60
            r = (1.5 + 2.5 * hash01(i, seed + 9)) * (1 - ph) * w / 5
            cv.drawCircle(px, py, r * 2.4, fill(THREAD_GLOW, 0.25 * a * (1 - ph), blur=r * 1.5))
            cv.drawCircle(px, py, r, fill("#ffd0d0", 0.8 * a * (1 - ph)))


# ================================================================= shared passes
def _surf():
    s = new_surface()
    c = s.getCanvas()
    c.clear(skia.Color4f(0, 0, 0, 0))
    return s, c


def layer_img(draw_fn):
    """draw on a clear full-frame layer, return it as BGRA float"""
    s, c = _surf()
    draw_fn(c)
    return to_bgra_float(s)


def glow_over(img, draw_fn, bloom=0.7, sigma=14):
    """lay a glowing layer (the thread, sparks) over img, with a soft bloom"""
    from toon import over_premul
    lay = layer_img(draw_fn)
    if lay[..., 3].max() <= 0.001:
        return img
    out = over_premul(img, lay)
    if bloom > 0:
        b = cv2.GaussianBlur(np.ascontiguousarray(lay[..., :3]), (0, 0), sigma)
        out = out + b * bloom
    return out


def thread_layer(img, segs, t, bloom=0.8):
    """segs: [dict(pts=[...], a, w, glow, sparks, seed, pulse)] in screen px"""
    def draw(c):
        for g in segs:
            if g and g.get("pts"):
                thread(c, g["pts"], t=t, a=g.get("a", 1.0), w=g.get("w", 5.0), glow=g.get("glow", 1.0),
                       sparks=g.get("sparks", 1.0), seed=g.get("seed", 0), pulse=g.get("pulse", 0.0))
    return glow_over(img, draw, bloom=bloom)


def _tf(st, key, t, default=None):
    v = st.get(key, default)
    return v(t) if callable(v) else v


# ================================================================= the street
TOD = {
    "morning": dict(sky=["#8fbbe6", "#f2d6c4", "#ffe6c6"], haze="#f6e2d2", far="#b4bccd", amb=(1.0, 0.97, 0.93),
                    key="#fff0d0", key_k=0.22, pave="#cbc3b6", pave_sh="#b2aa9c", road="#6c7078", wet=0.0, rain=0.0,
                    lamps=0.0, lit=0.05, sun=(880, 520), people_amb=(1.0, 0.98, 0.95)),
    "rain": dict(sky=["#56657a", "#7a8898", "#9aa6b2"], haze="#a4b0bc", far="#7a8696", amb=(0.72, 0.78, 0.88),
                 key="#dfe8ff", key_k=0.0, pave="#6e737c", pave_sh="#5a5f68", road="#3a3e46", wet=1.0, rain=1.0,
                 lamps=0.55, lit=0.4, sun=None, people_amb=(0.8, 0.85, 0.94)),
    "dusk": dict(sky=["#3a3c7a", "#c8708a", "#ffae6e"], haze="#f0a07a", far="#5c4a6c", amb=(1.0, 0.82, 0.72),
                 key="#ffb070", key_k=0.35, pave="#a08a80", pave_sh="#887268", road="#4a4048", wet=0.35, rain=0.0,
                 lamps=0.8, lit=0.55, sun=(160, 1150), people_amb=(1.0, 0.86, 0.78)),
    "night": dict(sky=["#070c26", "#151c48", "#2c2a5a"], haze="#2c2c58", far="#121834", amb=(0.5, 0.56, 0.82),
                  key="#ffd8a0", key_k=0.0, pave="#454656", pave_sh="#36374a", road="#202230", wet=0.4, rain=0.0,
                  lamps=1.0, lit=0.7, sun=None, people_amb=(0.62, 0.66, 0.9)),
    "flash": dict(sky=["#b6d0ea", "#e0ebf5", "#f2efe8"], haze="#e6edf4", far="#c2cad6", amb=(0.96, 0.98, 1.0),
                  key="#ffffff", key_k=0.0, pave="#c9c9c6", pave_sh="#b4b4b0", road="#7a7e86", wet=0.0, rain=0.0,
                  lamps=0.0, lit=0.0, sun=None, people_amb=(0.98, 0.99, 1.0)),
}
BASE_Y = 1330.0      # where the shop fronts meet the pavement
KERB_Y = 1730.0      # the near kerb
SLOT = 500.0         # one building per slot
FACADES = [("#e8c9a8", "#cfa983"), ("#c8d4dc", "#a8b6c0"), ("#e6b8a8", "#c8988a"), ("#d8d0b8", "#bab296"),
           ("#b8c8b0", "#98a892"), ("#ead8c0", "#ccb89e"), ("#c0b4cc", "#a094ae"), ("#d6a888", "#b88a6a")]
SHOPS = [("BAKERY", "#c8503a"), ("CAFE", "#2f5a4a"), ("BOOKS", "#2a4a7a"), ("FLOWERS", "#8a3a5a"),
         ("RAMEN", "#b8302a"), ("LAUNDRY", "#3a7a9a"), ("RECORDS", "#3a3a3a"), ("TEA", "#6a7a3a"),
         ("PHARMACY", "#2a8a6a"), ("BIKES", "#c8862a")]


def street_layout(i, seed=0):
    """building i of the street: (x0, x1, height, facade, shop)"""
    w = SLOT - 10 - 40 * hash01(seed, i, 1)
    x0 = i * SLOT + 5
    h = 640 + 480 * hash01(seed, i, 2)
    fa = FACADES[int(hash01(seed, i, 3) * len(FACADES))]
    sh = SHOPS[int(hash01(seed, i, 4) * len(SHOPS))]
    return x0, x0 + w, h, fa, sh


def _facade(cv, i, T, t, seed, emit):
    x0, x1, h, (col, col_sh), (name, scol) = street_layout(i, seed)
    top = BASE_Y - h
    cv.drawRect(skia.Rect.MakeLTRB(x0, top, x1, BASE_Y), fill(col))
    cv.drawRect(skia.Rect.MakeLTRB(x0, top, x1, top + 24), fill(col_sh))         # the cornice
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 6, top - 10, x1 + 6, top + 4), fill(shade(col_sh, 0.85)))
    w = x1 - x0
    # upper windows
    rows = int((h - 360) / 150)
    cols = max(2, int(w / 140))
    for r in range(rows):
        for c in range(cols):
            wx = x0 + (c + 0.5) * w / cols - 34
            wy = top + 70 + r * 150
            cv.drawRect(skia.Rect.MakeXYWH(wx - 8, wy - 8, 84, 116), fill(col_sh))
            on = hash01(seed, i, r, c, 7) < T["lit"]
            cv.drawRect(skia.Rect.MakeXYWH(wx, wy, 68, 100), fill("#3a4458" if not on else "#ffd690"))
            if not on:
                cv.drawPath(poly([(wx, wy + 100), (wx + 68, wy), (wx + 68, wy + 30), (wx + 24, wy + 100)]),
                            fill("#ffffff", 0.12))
            else:
                emit.append(("win", wx, wy, 68, 100))
            cv.drawLine(wx + 34, wy, wx + 34, wy + 100, stroke(col_sh, 4))
            if hash01(seed, i, r, c, 8) < 0.25:      # a little balcony / flower box
                cv.drawRect(skia.Rect.MakeXYWH(wx - 10, wy + 92, 88, 16), fill("#5a4a3a"))
                for k in range(5):
                    cv.drawCircle(wx - 2 + k * 18, wy + 90, 8, fill(("#d8504a", "#f0c040", "#e88ab0")[k % 3]))
    # the shop front
    sf = BASE_Y - 300
    cv.drawRect(skia.Rect.MakeLTRB(x0, sf - 60, x1, BASE_Y), fill(shade(col, 0.9)))
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 30, sf, x1 - 30, BASE_Y - 10), fill("#2c3440"))
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 30, sf, x1 - 30, BASE_Y - 10),
                fill("#ffffff", 0.1, shader=lin((x0, sf), (x1, BASE_Y), ["#ffffff00", "#ffffff40", "#ffffff00"])))
    emit.append(("shop", x0 + 30, sf, x1 - x0 - 60, 290))
    dx = x0 + 60 + (w - 180) * hash01(seed, i, 9)
    cv.drawRect(skia.Rect.MakeLTRB(dx, sf + 20, dx + 90, BASE_Y - 10), fill("#1e242c"))     # the door
    # the awning, striped
    aw = skia.Path()
    aw.moveTo(x0 + 16, sf - 8)
    aw.lineTo(x1 - 16, sf - 8)
    aw.lineTo(x1 + 4, sf + 60)
    aw.lineTo(x0 - 4, sf + 60)
    aw.close()
    cv.drawPath(aw, fill(scol))
    cv.save()
    cv.clipPath(aw, doAntiAlias=True)
    for k in range(int(w / 40) + 2):
        cv.drawRect(skia.Rect.MakeXYWH(x0 - 4 + k * 40, sf - 10, 20, 80), fill("#f6f0e6", 0.85))
    cv.restore()
    for k in range(int(w / 40) + 1):
        cv.drawCircle(x0 + 16 + k * 40, sf + 60, 20, fill(scol if k % 2 else "#f6f0e6"))
    # the sign above
    cv.drawPath(rrect(x0 + w / 2 - 130, sf - 130, 260, 64, 8), fill(scol))
    PP._text(cv, name, x0 + w / 2, sf - 84, F_XBOLD, 36, "#fff6e8", spacing=3)
    emit.append(("sign", x0 + w / 2 - 130, sf - 130, 260, 64, scol))


def _skyline_far(cv, T, seed=11):
    x = -3000
    i = 0
    while x < 12000:
        w = 160 + 220 * hash01(seed, i, 1)
        h = 420 + 820 * hash01(seed, i, 2) ** 1.3
        cv.drawRect(skia.Rect.MakeLTRB(x, BASE_Y - 200 - h, x + w, BASE_Y), fill(T["far"]))
        if hash01(seed, i, 3) < 0.3:     # an antenna
            cv.drawLine(x + w / 2, BASE_Y - 200 - h, x + w / 2, BASE_Y - 300 - h, stroke(T["far"], 6))
        x += w + 20 * hash01(seed, i, 4)
        i += 1


def lamp_post(cv, x, y, h=820, on=0.0):
    cv.drawLine(x, y, x, y - h, stroke("#2a2e36", 14))
    cv.drawPath(rrect(x - 12, y - 40, 24, 40, 6), fill("#2a2e36"))
    cv.drawPath(poly([(x - 34, y - h), (x + 34, y - h), (x + 22, y - h - 60), (x - 22, y - h - 60)]), fill("#2a2e36"))
    cv.drawPath(rrect(x - 26, y - h - 50, 52, 44, 6), fill("#fff2c8" if on > 0.1 else "#8a96a4"))
    return (x, y - h - 28)


def tree(cv, x, y, s=1.0, col="#5a8a4a", col_sh="#3e6a34", t=0.0, seed=0):
    cv.drawLine(x, y, x, y - 380 * s, stroke("#5a4232", 26 * s))
    sw = math.sin(t * 0.8 + seed) * 6 * s
    for j in range(7):
        a = j / 7 * 2 * math.pi
        cx = x + math.cos(a) * 110 * s + sw
        cy = y - 520 * s + math.sin(a) * 90 * s
        cv.drawCircle(cx, cy, 120 * s, fill(col_sh))
    for j in range(6):
        a = j / 6 * 2 * math.pi + 0.4
        cx = x + math.cos(a) * 80 * s + sw - 10 * s
        cy = y - 540 * s + math.sin(a) * 70 * s - 16 * s
        cv.drawCircle(cx, cy, 96 * s, fill(col))
    cv.drawRect(skia.Rect.MakeLTRB(x - 70 * s, y - 6, x + 70 * s, y + 10), fill("#5a4a3a"))


def bus_shelter(cv, x, y, sign="365", t=0.0):
    """the bus stop: a glass shelter with a bench, the stop sign at its right"""
    cv.drawRect(skia.Rect.MakeLTRB(x - 20, y - 560, x + 640, y - 530), fill("#2a3a5a"))
    cv.drawRect(skia.Rect.MakeLTRB(x - 20, y - 534, x + 640, y - 524), fill("#e8c230"))
    for k in range(3):
        cv.drawLine(x + 10 + 300 * k, y, x + 10 + 300 * k, y - 530, stroke("#2a3a5a", 10))
    cv.drawRect(skia.Rect.MakeLTRB(x + 10, y - 520, x + 610, y - 60), fill("#d8ecf8", 0.22))
    cv.drawLine(x + 40, y - 500, x + 200, y - 80, stroke("#ffffff", 6, a=0.25))
    cv.drawLine(x + 340, y - 500, x + 500, y - 80, stroke("#ffffff", 6, a=0.2))
    cv.drawRect(skia.Rect.MakeLTRB(x + 60, y - 200, x + 560, y - 176), fill("#6a4a32"))     # the bench
    for k in (90, 530):
        cv.drawLine(x + k, y - 176, x + k, y, stroke("#3a3e46", 8))
    # the stop sign
    sx = x + 720
    cv.drawLine(sx, y, sx, y - 720, stroke("#3a3e46", 12))
    cv.drawCircle(sx, y - 720, 60, fill("#2a6a3a"))
    cv.drawCircle(sx, y - 720, 50, fill("#f4f0e6"))
    PP._text(cv, "BUS", sx, y - 720, F_XBOLD, 30, "#2a6a3a")
    PP._text(cv, "STOP", sx, y - 694, F_XBOLD, 20, "#1a1a1a")
    cv.drawPath(rrect(sx - 50, y - 640, 100, 120, 8), fill("#f4f0e6"))
    PP._text(cv, sign, sx, y - 568, F_XBOLD, 44, "#c8302a")


def render_street(Rr, st, t):
    """the street from the side.  st: tod ('morning' | 'rain' | 'dusk' |
    'night' | 'flash'), cam (a toon_world Camera; cx is the world x at the
    centre), seed, people [figure dicts with x, y (feet), s, + figure keys;
    'vx' walks them, 'hero': True keeps the anchors], stop (world x of the
    bus shelter or None), trees, lamps, rain, thread (fn(anchors, cam, t) ->
    segs), extra_fg [fn(cv, t)], sepia, flash, darken, bg_blur"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    T = dict(TOD[st.get("tod", "morning")])
    T.update(st.get("tod_over", {}))
    cam = st.get("cam") or WD.Camera()
    seed = st.get("seed", 0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    emit = []
    # sky
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#000", shader=lin((0, 0), (0, BASE_Y + 100), T["sky"])))
    if T.get("sun"):
        sx, sy = T["sun"]
        cv.drawCircle(sx, sy, 320, fill(T["haze"], 0.5, blur=120))
        cv.drawCircle(sx, sy, 90, fill("#fff6e0", 0.9, blur=6))
    if st.get("tod") == "night":
        for i in range(40):
            cv.drawCircle(W * hash01(i, 71), 700 * hash01(i, 72), 1.6 + 1.4 * hash01(i, 73), fill("#ffffff", 0.6))
    with cam.layer(cv, 0.3):
        _skyline_far(cv, T)
    cv.drawRect(skia.Rect.MakeLTRB(0, BASE_Y - 700, W, BASE_Y), fill(T["haze"], 0.0, shader=lin(
        (0, BASE_Y - 700), (0, BASE_Y), [(*_rgbt(T["haze"]), 0.0), (*_rgbt(T["haze"]), 0.55)])))
    with cam.layer(cv, 0.88), lit(cv, T["amb"], T["key"], T["key_k"], (W * 0.8, 300), 1400):
        x_l = cam.matrix(0.88)
        inv = skia.Matrix()
        x_l.invert(inv)
        a = inv.mapXY(-200, 0).x()
        b = inv.mapXY(W + 200, 0).x()
        for i in range(int(math.floor(a / SLOT)) - 1, int(math.ceil(b / SLOT)) + 1):
            _facade(cv, i, T, t, seed, emit)
        cv.drawRect(skia.Rect.MakeLTRB(a - 2000, BASE_Y - 4, b + 2000, BASE_Y + 6), fill("#5a5a60"))
    # the lit windows and signs, full strength over the amb
    with cam.layer(cv, 0.88):
        for e in emit:
            if e[0] == "win":
                _, x, y, w_, h_ = e
                cv.drawRect(skia.Rect.MakeXYWH(x, y, w_, h_), fill("#ffd690", 0.9))
                cv.drawRect(skia.Rect.MakeXYWH(x - 20, y - 20, w_ + 40, h_ + 40), fill("#ffcf80", 0.25, blur=24))
            elif e[0] == "shop" and T["lamps"] > 0:
                _, x, y, w_, h_ = e
                cv.drawRect(skia.Rect.MakeXYWH(x, y, w_, h_), fill("#ffd9a0", 0.55 * T["lamps"]))
                cv.drawRect(skia.Rect.MakeXYWH(x, y + h_ - 40, w_, 120), fill("#ffd9a0", 0.25 * T["lamps"], blur=40))
            elif e[0] == "sign" and T["lamps"] > 0:
                _, x, y, w_, h_, col = e
                cv.drawRect(skia.Rect.MakeXYWH(x - 20, y - 20, w_ + 40, h_ + 40), fill(col, 0.4 * T["lamps"],
                                                                                      blur=30))
    # the pavement and the road
    with cam.layer(cv, 1.0), lit(cv, T["amb"]):
        cv.drawRect(skia.Rect.MakeLTRB(-6000, BASE_Y, 16000, KERB_Y), fill(T["pave"], shader=lin(
            (0, BASE_Y), (0, KERB_Y), [T["pave_sh"], T["pave"]])))
        m = cam.matrix(1.0)
        inv = skia.Matrix()
        m.invert(inv)
        a = inv.mapXY(-200, 0).x()
        b = inv.mapXY(W + 200, 0).x()
        k0 = int(a // 160) - 1
        for k in range(k0, int(b // 160) + 2):
            x = k * 160
            cv.drawLine(x, BASE_Y, x + (x - cam.cx) * 0.35, KERB_Y, stroke(T["pave_sh"], 3, a=0.6))
        for yy in (1420, 1530, 1650):
            cv.drawLine(a - 400, yy, b + 400, yy, stroke(T["pave_sh"], 2.5, a=0.5))
        cv.drawRect(skia.Rect.MakeLTRB(-6000, KERB_Y, 16000, KERB_Y + 26), fill("#9a9a9e"))
        cv.drawRect(skia.Rect.MakeLTRB(-6000, KERB_Y + 26, 16000, 4000), fill(T["road"]))
        for k in range(int(a // 400) - 1, int(b // 400) + 2):
            cv.drawRect(skia.Rect.MakeXYWH(k * 400, KERB_Y + 150, 200, 18), fill("#e8e4d8", 0.7))
        stp = st.get("stop")
        if stp is not None:
            bus_shelter(cv, stp, 1450, sign=st.get("stop_sign", "365"), t=t)
    bg = to_bgr_float(s1)
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])

    # people, trees and lamps, sorted back to front
    anchors = {}
    items = []
    for tr in st.get("trees", ()):
        items.append((1440, "tree", tr))
    for lp in st.get("lamps", ()):
        items.append((1460, "lamp", lp))
    for p in st.get("people", ()):
        items.append((p.get("y", 1600), "p", p))
    items.sort(key=lambda q: q[0])
    lamp_heads = []

    def draw(c2):
        with cam.layer(c2, 1.0):
            for y, kind, it in items:
                if kind == "tree":
                    tree(c2, it, 1440, 1.0, t=t, seed=int(it) % 7,
                         col="#5a8a4a" if st.get("tod") != "dusk" else "#6a7a3a")
                elif kind == "lamp":
                    lamp_heads.append(lamp_post(c2, it, 1460, on=T["lamps"]))
                else:
                    p = dict(it)
                    x = p.get("x", 540) + p.get("vx", 0.0) * t
                    s_ = p.get("s", 0.36 + (y - 1400) / 300 * 0.3)
                    if p.get("pose", "walk") == "walk" and "ph" not in it:
                        p["ph"] = (abs(x) / (s_ * 230)) % 1.0 if p.get("vx") else 0.0
                    p.setdefault("pose", "walk")
                    p["t"] = t + p.get("seed", 0) * 0.37
                    um = p.get("umb")
                    if um:
                        p["arms"] = "umbrella"
                        p["umbrella"] = dict(col=um[0], col_sh=um[1], col_hi=shade(um[0], 1.25), tilt=um[2] if len(um) > 2 else 6,
                                             clear=p.get("clear", False))
                    o = figure(c2, x, y - 1030 * s_, s_, p)
                    if p.get("name"):
                        anchors[p["name"]] = dict(o or {}, x=x, y=y, s=s_)
    fg = R._people_layer(draw, T["people_amb"], 0.0)
    # wet: mirror the people onto the pavement
    if T["wet"] > 0:
        from toon_bus import _flip_about
        fy = cam.to_screen(1.0, 0, st.get("refl_y", 1640))[1]
        rf = _flip_about(fg, fy) * (0.28 * T["wet"])
        rf = cv2.GaussianBlur(rf, (0, 0), 3)
        bg = over_premul(bg, rf)
    img = over_premul(bg, fg)
    # light: lamps, rain, reflections
    s3, c3 = _surf()
    with cam.layer(c3, 1.0):
        for (hx, hy) in lamp_heads:
            if T["lamps"] > 0:
                c3.drawCircle(hx, hy, 140, fill("#ffd98a", 0.3 * T["lamps"], blur=50))
                c3.drawPath(poly([(hx - 30, hy + 20), (hx + 30, hy + 20), (hx + 260, 1480), (hx - 260, 1480)]),
                            fill("#ffd98a", 0.08 * T["lamps"], blur=30))
                if T["wet"] > 0:
                    c3.drawPath(rrect(hx - 16, 1500, 32, 380, 16), fill("#ffd98a", 0.25 * T["wet"], blur=14))
    if T["wet"] > 0:
        with cam.layer(c3, 0.88):
            for e in emit:
                if e[0] == "shop" and T["lamps"] > 0:
                    _, x, y, w_, h_ = e
                    c3.drawRect(skia.Rect.MakeXYWH(x + 20, BASE_Y + 20, w_ - 40, 300),
                                fill("#ffd9a0", 0.12 * T["wet"] * T["lamps"], blur=30))
    rn = st.get("rain", T["rain"])
    if rn > 0:
        B._rain(c3, t, rn, seed=seed)
        B._splashes(c3, t, 1380, 1900, rn, seed=seed)
    img = img + to_bgra_float(s3)[..., :3]
    for fn in st.get("extra_fg", ()):
        img = over_premul(img, layer_img(lambda c, fn=fn: fn(c, t)))
    thr = st.get("thread")
    if thr:
        img = thread_layer(img, thr(anchors, cam, t), t)
    for fn in st.get("over_thread", ()):
        img = over_premul(img, layer_img(lambda c, fn=fn: fn(c, t, cam)))
    st["_anchors"] = anchors
    return _finish_t(img, st, t, cam)


def ad_panel(cv, t, cam, x, y=1450):
    """the lit ad board at the right end of the shelter (it hides what's behind it)"""
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(x + 430, y - 520, x + 612, y - 70), fill("#2a3a5a"))
        cv.drawRect(skia.Rect.MakeLTRB(x + 442, y - 506, x + 600, y - 84), fill("#ffe8d8"))
        cv.drawRect(skia.Rect.MakeLTRB(x + 442, y - 506, x + 600, y - 84), fill("#ffd8c0", 0.4, blur=20))
        R.heart(cv, x + 521, y - 380, 0.28, col="#e8203a")
        PP._text(cv, "FIND", x + 521, y - 250, F_XBOLD, 30, "#c8302a")
        PP._text(cv, "YOUR", x + 521, y - 214, F_XBOLD, 30, "#c8302a")
        PP._text(cv, "PERSON", x + 521, y - 178, F_XBOLD, 30, "#c8302a")


def _rgbt(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _finish_t(img, st, t, cam):
    tint = st.get("tint")
    if tint:      # a colour wash: (hex, k)
        col = np.array([_rgbt(tint[0])[2], _rgbt(tint[0])[1], _rgbt(tint[0])[0]], np.float32) / 255.0
        lum = img.mean(axis=2, keepdims=True)
        img = img * (1 - tint[1]) + lum * col * 1.15 * tint[1]
    return R._finish(img, st, t, cam)


# ================================================================= the bridge
def render_bridge(Rr, st, t):
    """the river, a long stone bridge across it side-on, the skyline behind.
    st: tod, cam, people (on the deck: x, + figure keys; feet on DECK_Y),
    thread (fn(anchors, cam, t) -> segs), birds"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    T = dict(TOD[st.get("tod", "morning")])
    cam = st.get("cam") or WD.Camera()
    DECK = 1180.0
    WATER = 1240.0
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#000", shader=lin((0, 0), (0, 1100), T["sky"])))
    if T.get("sun"):
        cv.drawCircle(820, 640, 340, fill(T["haze"], 0.55, blur=120))
        cv.drawCircle(820, 640, 80, fill("#fff6e0", 0.95, blur=5))
    for i in range(5):          # soft clouds
        cx = (180 + 300 * i + t * 8 * (1 + hash01(i, 3))) % (W + 600) - 300
        cy = 220 + 260 * hash01(i, 4)
        for j in range(4):
            cv.drawCircle(cx + j * 60 - 90, cy - 30 * math.sin(j * 1.4), 70 + 20 * hash01(i, j), fill("#ffffff", 0.35,
                                                                                                      blur=6))
    with cam.layer(cv, 0.3):
        x = -2500
        i = 0
        while x < 5000:
            w = 120 + 200 * hash01(4, i, 1)
            h = 160 + 520 * hash01(4, i, 2) ** 1.5
            cv.drawRect(skia.Rect.MakeLTRB(x, WATER - 30 - h, x + w, WATER - 20), fill(T["far"]))
            for r in range(int(h / 40)):
                for c in range(int(w / 30)):
                    if hash01(4, i, r, c) < 0.25:
                        cv.drawRect(skia.Rect.MakeXYWH(x + 8 + 30 * c, WATER - 10 - h + 40 * r, 10, 14),
                                    fill("#ffffff", 0.25))
            x += w + 14
            i += 1
        cv.drawRect(skia.Rect.MakeLTRB(-3000, WATER - 300, 6000, WATER - 20), fill(T["haze"], 0.25, blur=30))
    # the water
    cv.drawRect(skia.Rect.MakeLTRB(0, WATER - 22, W, H), fill("#000", shader=lin(
        (0, WATER), (0, H), ["#6a9cc0", "#3a6a92", "#20425e"] if st.get("tod") != "dusk" else
        ["#c08a8a", "#6a4a6a", "#2a2a4a"])))
    for i in range(140):         # glints
        y = WATER + (H - WATER) * hash01(i, 21) ** 1.6
        x = (W * hash01(i, 22) + t * (20 + 40 * hash01(i, 23))) % (W + 200) - 100
        L = 20 + 120 * (y - WATER) / (H - WATER) * hash01(i, 24)
        cv.drawLine(x, y, x + L, y, stroke("#ffffff", 2 + 3 * (y - WATER) / (H - WATER),
                                           a=0.25 + 0.3 * math.sin(t * 3 + i) ** 2))
    if T.get("sun"):
        cv.drawPath(poly([(780, WATER), (860, WATER), (980, H), (660, H)]), fill("#fff0d0", 0.18, blur=40))
    # the far bridge
    with cam.layer(cv, 0.55), lit(cv, T["amb"]):
        cv.drawRect(skia.Rect.MakeLTRB(-2000, WATER - 120, 4000, WATER - 96), fill(shade(T["far"], 0.9)))
        for k in range(-6, 12):
            cv.drawPath(ellipse(k * 300, WATER - 40, 120, 70), fill(shade(T["far"], 0.9)))
    # the near bridge
    stone, stone_sh, stone_hi = "#c8b8a0", "#a0907a", "#ddd0bc"
    with cam.layer(cv, 1.0), lit(cv, T["amb"], T["key"], T["key_k"], (900, 500), 1500):
        a, b = -3000, 6000
        cv.drawRect(skia.Rect.MakeLTRB(a, DECK, b, DECK + 110), fill(stone, shader=lin((0, DECK), (0, DECK + 110),
                                                                                         [stone_hi, stone_sh])))
        for k in range(-8, 16):        # arches and piers
            px = k * 640
            pier = poly([(px - 70, DECK + 100), (px + 70, DECK + 100), (px + 90, H + 400), (px - 90, H + 400)])
            cv.drawPath(pier, fill(stone_sh))
            arch = skia.Path()
            arch.moveTo(px + 70, DECK + 110)
            arch.cubicTo(px + 140, DECK + 360, px + 500, DECK + 360, px + 570, DECK + 110)
            cv.drawPath(arch, stroke(stone, 40))
            cv.drawPath(arch, stroke(stone_hi, 6, a=0.6))
        for k in range(-8, 16):
            px = k * 640 + 320
            cv.drawRect(skia.Rect.MakeLTRB(px - 24, DECK - 160, px + 24, DECK), fill(stone_sh))
            if k % 2 == 0:
                cv.drawLine(px, DECK - 160, px, DECK - 520, stroke("#2a2e36", 10))
                cv.drawPath(rrect(px - 22, DECK - 570, 44, 52, 8), fill("#2a2e36"))
                cv.drawPath(rrect(px - 14, DECK - 560, 28, 34, 5), fill("#fff2c8" if T["lamps"] > 0.3 else "#b0bac8"))
    # reflection of the bridge in the water
    bg = to_bgr_float(s1)
    from toon_bus import _flip_about
    rf = _flip_about(bg, WATER + 330)
    m = (np.arange(H) > WATER + 330)[:, None, None].astype(np.float32)
    rf = cv2.GaussianBlur(rf, (0, 0), 5)
    bg = bg * (1 - 0.25 * m) + rf * 0.25 * m
    anchors = {}

    def draw(c2):
        with cam.layer(c2, 1.0):
            for p in st.get("people", ()):
                p = dict(p)
                x = p.get("x", 540) + p.get("vx", 0.0) * t
                s_ = p.get("s", 0.2)
                p.setdefault("pose", "walk")
                if p["pose"] == "walk" and "ph" not in p:
                    p["ph"] = (abs(x) / (s_ * 230)) % 1.0
                p["t"] = t
                p["shadow"] = False
                o = figure(c2, x, DECK - 1030 * s_ - 4, s_, p)
                if p.get("name"):
                    anchors[p["name"]] = dict(o or {}, x=x, s=s_)
            # the railing, in front of them
            m = cam.matrix(1.0)
            inv = skia.Matrix()
            m.invert(inv)
            a = inv.mapXY(-100, 0).x()
            b = inv.mapXY(W + 100, 0).x()
            c2.drawRect(skia.Rect.MakeLTRB(a, DECK - 70, b, DECK - 58), fill("#ddd0bc"))
            k0 = int(a // 30)
            for k in range(k0, int(b // 30) + 1):
                c2.drawPath(rrect(k * 30, DECK - 58, 12, 58, 5), fill("#c8b8a0"))
            for k in range(int(a // 640) - 1, int(b // 640) + 2):
                px = k * 640 + 320
                c2.drawRect(skia.Rect.MakeLTRB(px - 20, DECK - 90, px + 20, DECK), fill("#a0907a"))
            # birds
            for i in range(st.get("birds", 5)):
                bx = (300 + 400 * hash01(i, 51) + t * (60 + 30 * hash01(i, 52))) % 2400 - 600
                by = 420 + 300 * hash01(i, 53) + 20 * math.sin(t * 2 + i)
                f = math.sin(t * 9 + i * 2) * 14
                bp = skia.Path()
                bp.moveTo(bx - 22, by - f)
                bp.quadTo(bx - 10, by - 8, bx, by)
                bp.quadTo(bx + 10, by - 8, bx + 22, by - f)
                c2.drawPath(bp, stroke("#3a3a4a", 4))
    fg = R._people_layer(draw, T["people_amb"], 0.0)
    img = over_premul(bg, fg)
    thr = st.get("thread")
    if thr:
        img = thread_layer(img, thr(anchors, cam, t), t)
    return _finish_t(img, st, t, cam)


# ================================================================= the crossing, from above
def top_person(cv, x, y, s, ang, P, umb=None, t=0.0, ph=0.0, clear=False):
    """a person seen from straight above: shoulders, head, an umbrella"""
    with Xf(cv, x, y, rot=ang):
        cv.drawPath(ellipse(14 * s, 18 * s, 70 * s, 40 * s), fill("#000", 0.3, blur=10 * s))      # shadow
        sw = math.sin(2 * math.pi * ph) * 10 * s                                                # stride
        for sd in (-1, 1):
            cv.drawPath(ellipse(sd * 22 * s, -sd * sw, 16 * s, 26 * s), fill(P["shoes"]))
        co = P.get("coat", P.get("parka", "#555"))
        co_sh = P.get("coat_sh", P.get("parka_sh", "#333"))
        for sd in (-1, 1):       # arms
            cv.drawPath(ellipse(sd * 58 * s, 10 * s + sd * sw * 0.5, 16 * s, 30 * s), fill(co_sh))
        cv.drawPath(spline([(-66 * s, 4 * s), (-50 * s, -24 * s), (50 * s, -24 * s), (66 * s, 4 * s),
                            (50 * s, 30 * s), (-50 * s, 30 * s)]), fill(co))
        cv.drawLine(-40 * s, 18 * s, 40 * s, 18 * s, stroke(co_sh, 3 * s, a=0.6))
        cv.drawCircle(0, -4 * s, 30 * s, fill(P["hair_sh"]))
        cv.drawCircle(0, -6 * s, 27 * s, fill(P["hair"]))
        for k in range(5):
            cv.drawLine(0, -6 * s, math.cos(k * 1.26) * 26 * s, -6 * s + math.sin(k * 1.26) * 26 * s,
                        stroke(P["hair_hi"], 2 * s, a=0.4))
        if umb:
            r = 96 * s
            col, col_sh = umb
            if clear:
                cv.drawCircle(0, -10 * s, r, fill("#e8f2fa", 0.25))
                cv.drawCircle(0, -10 * s, r, stroke("#ffffff", 3 * s, a=0.8))
            else:
                cv.drawCircle(0, -10 * s, r, fill(col, shader=rad((0, -10 * s), r, [shade(col, 1.25), col, col_sh])))
            for k in range(8):
                a = k * math.pi / 4
                cv.drawLine(0, -10 * s, math.cos(a) * r, -10 * s + math.sin(a) * r,
                            stroke("#ffffff" if clear else col_sh, 2 * s, a=0.6))
            cv.drawCircle(0, -10 * s, 6 * s, fill("#3a3a3a"))


def render_crowd(Rr, st, t):
    """a crossing in the rain seen from straight above: umbrellas everywhere.
    st: cam, rot, hero (dict: who, x0, y0, vx, vy, clear, umb), crowd n,
    thread (fn(anchors, cam, t) -> segs), rain, tod"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#2a2e36"))
    anchors = {}
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(-2000, -2000, 3000, 4000), fill("#2c3038"))
        for i in range(300):     # wet patches
            cv.drawPath(ellipse(-1000 + 3000 * hash01(i, 1), -1000 + 4000 * hash01(i, 2), 60 + 160 * hash01(i, 3),
                                30 + 80 * hash01(i, 4)), fill("#3e4652", 0.35, blur=20))
        # the zebra crossings: a big X and the four sides
        for (cx, cy, ang, n) in ((540, 160, 0, 16), (540, 1760, 0, 16), (-120, 960, 90, 12), (1200, 960, 90, 12),
                                 (540, 960, 38, 12)):
            with Xf(cv, cx, cy, rot=ang):
                for k in range(n):
                    xx = (k - n / 2) * 96
                    cv.drawRect(skia.Rect.MakeXYWH(xx, -150, 54, 300), fill("#e8e8e4", 0.72))
        cv.drawLine(-600, 1960, 1700, 1960, stroke("#e8c230", 10, a=0.7))
        cv.drawLine(-600, -40, 1700, -40, stroke("#e8c230", 10, a=0.7))
        for i in range(60):
            cv.drawCircle(-500 + 2000 * hash01(i, 7), -400 + 2700 * hash01(i, 8), 3, fill("#ffffff", 0.15))
        # the crowd
        n = st.get("n", 46)
        for i in range(n):
            P = pal("extra", i)
            ang = (hash01(i, 11) * 4 // 1) * 90 + (hash01(i, 12) - 0.5) * 30
            sp = 70 + 60 * hash01(i, 13)
            dx, dy = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
            span = 2600
            x = (hash01(i, 14) * span + dx * sp * t) % span - 760
            y = (hash01(i, 15) * span + dy * sp * t) % span - 340
            um = UMB_COLS[i % len(UMB_COLS)] if hash01(i, 16) < 0.85 else None
            top_person(cv, x, y, 1.0, ang, P, umb=um, t=t, ph=sp * t / 120 + hash01(i, 17))
        lt = st.get("lt", t)
        for h in st.get("heroes", ()):
            P = pal(h.get("who", "hana"))
            x = h.get("x0", 540) + h.get("vx", 0) * lt
            y = h.get("y0", 1300) + h.get("vy", -100) * lt
            ang = math.degrees(math.atan2(h.get("vx", 0), -h.get("vy", -100)))
            umb = h.get("umb", (UMB, UMB_SH))
            top_person(cv, x, y, 1.05, ang, P, umb=umb, t=t, ph=t * 1.2, clear=h.get("clear", False))
            fx, fy = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
            anchors[h.get("who", "hana")] = dict(x=x, y=y, pinky=cam.to_screen(1.0, x + fx * 110 + fy * 30,
                                                                               y + fy * 110 - fx * 30))
    img = to_bgr_float(s1)
    s3, c3 = _surf()
    rn = st.get("rain", 1.0)
    if rn > 0:
        for i in range(int(90 * rn)):      # rain seen from above: splash rings
            ph = (t * 1.6 + hash01(i, 31)) % 1.0
            x, y = W * hash01(i, 32), H * hash01(i, 33)
            c3.drawCircle(x, y, 4 + 30 * ph, stroke("#dfe8f6", 2, a=0.5 * (1 - ph)))
        for i in range(int(60 * rn)):      # drops falling toward us
            x, y = W * hash01(i, 34, int(t * 6)), H * hash01(i, 35, int(t * 6))
            c3.drawCircle(x, y, 2.5, fill("#ffffff", 0.35))
    img = over_premul(img, to_bgra_float(s3))
    thr = st.get("thread")
    if thr:
        img = thread_layer(img, thr(anchors, cam, t), t)
    return _finish_t(img, st, t, cam)


# ================================================================= her room at dawn
ROOM_WIN = (600.0, 300.0, 1010.0, 900.0)     # the window (x0, y0, x1, y1)


def render_room(Rr, st, t):
    """her bedroom at dawn.  st: cam, hana (bust dict or None; x, y, s),
    duvet (y of the duvet's top edge), light (0..1 dawn through the window),
    thread (fn(anchors, cam, t) -> segs), clock ('6:12'), phone (bool: the
    phone and earphones on the nightstand)"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    cam = st.get("cam") or WD.Camera()
    light = st.get("light", 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    x0, y0, x1, y1 = ROOM_WIN
    with cam.layer(cv, 0.6):       # the view: a dawn sky over the rooftops, the thread running off
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 400, y0 - 400, x1 + 600, y1 + 400), fill("#000", shader=lin(
            (0, y0 - 200), (0, y1 + 100), ["#3a4a8a", "#c87a9a", "#ffb88a", "#ffe0b0"], [0, 0.45, 0.8, 1])))
        cv.drawCircle(x1 - 80, y1 - 40, 180, fill("#fff0c8", 0.5, blur=60))
        for i in range(9):
            bx = x0 - 200 + i * 110
            bh = 80 + 220 * hash01(i, 81)
            cv.drawRect(skia.Rect.MakeLTRB(bx, y1 + 40 - bh, bx + 100, y1 + 400), fill("#3a3050"))
            for r in range(int(bh / 40)):
                if hash01(i, r, 82) < 0.3:
                    cv.drawRect(skia.Rect.MakeXYWH(bx + 20, y1 + 60 - bh + r * 40, 14, 18), fill("#ffd080", 0.8))
    with cam.layer(cv, 1.0), lit(cv, (0.62 + 0.3 * light, 0.56 + 0.3 * light, 0.72 + 0.2 * light),
                                 "#ffc8a0", 0.45 * light, (x0 + 100, y0 + 200), 1100):
        wall = skia.Path()
        wall.addRect(skia.Rect.MakeLTRB(-1000, -1000, 2200, 3000))
        hole = skia.Path()
        hole.addRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
        wall = skia.Op(wall, hole, skia.PathOp.kDifference_PathOp)
        cv.drawPath(wall, fill("#c8a8b8", shader=lin((0, 0), (0, 1500), ["#d8bcc8", "#b89aaa"])))
        for k in range(-10, 30):           # a soft wallpaper of little dots
            for j in range(20):
                px, py = k * 90 + (45 if j % 2 else 0), j * 90
                if not (x0 - 20 < px < x1 + 20 and y0 - 20 < py < y1 + 20):
                    cv.drawCircle(px, py, 4, fill("#ffffff", 0.18))
        # the window frame and the sill
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 24, y0 - 24, x1 + 24, y1 + 24), stroke("#f4ece4", 28))
        cv.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke("#f4ece4", 14))
        cv.drawLine(x0, (y0 + y1) / 2 - 60, x1, (y0 + y1) / 2 - 60, stroke("#f4ece4", 14))
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 60, y1 + 20, x1 + 60, y1 + 56), fill("#f4ece4"))
        # the curtains
        for sd, cx in ((-1, x0 - 30), (1, x1 + 30)):
            cur = poly([(cx - 70, y0 - 80), (cx + 70, y0 - 80), (cx + 60 + sd * 20, y1 + 260), (cx - 60 + sd * 20,
                                                                                              y1 + 260)])
            cv.drawPath(cur, fill("#f2d8c8"))
            for k in range(4):
                cv.drawLine(cx - 50 + 32 * k, y0 - 70, cx - 46 + 32 * k + sd * 16, y1 + 250, stroke("#d8b8a8", 4))
        cv.drawLine(x0 - 160, y0 - 84, x1 + 160, y0 - 84, stroke("#8a6a5a", 10))
        # a shelf with plants and books, on the left
        cv.drawRect(skia.Rect.MakeLTRB(60, 520, 420, 540), fill("#a07a5a"))
        for k, (bw, bh, col) in enumerate(((30, 120, "#c86a5a"), (26, 100, "#5a7aa8"), (34, 130, "#e0c070"),
                                           (24, 90, "#7aa07a"))):
            cv.drawRect(skia.Rect.MakeLTRB(90 + 40 * k, 520 - bh, 90 + 40 * k + bw, 520), fill(col))
        cv.drawPath(rrect(300, 450, 70, 70, 10), fill("#e0a080"))
        for k in range(6):
            cv.drawPath(ellipse(335 + 30 * math.cos(k), 430 - 20 * abs(math.sin(k)), 14, 30), fill("#5a9a5a"))
        # a framed photo / poster
        cv.drawRect(skia.Rect.MakeLTRB(120, 180, 330, 420), fill("#f8f2ea"))
        cv.drawRect(skia.Rect.MakeLTRB(136, 196, 314, 404), fill("#8ab0c8"))
        cv.drawCircle(225, 270, 34, fill("#ffe8a0"))
        cv.drawPath(poly([(136, 404), (200, 320), (260, 380), (314, 300), (314, 404)]), fill("#5a7a6a"))
        # the bed: a headboard, the pillow, the duvet
        cv.drawPath(rrect(-200, 760, 1000, 600, 40), fill("#e8dcd0"))
        cv.drawPath(rrect(-120, 900, 560, 220, 80), fill("#ffffff"))
        # the nightstand with the clock, the phone and the earphones
        cv.drawRect(skia.Rect.MakeLTRB(760, 1180, 1100, 1700), fill("#b88a62"))
        cv.drawRect(skia.Rect.MakeLTRB(740, 1160, 1120, 1190), fill("#c89a72"))
        cv.drawLine(780, 1420, 1080, 1420, stroke("#9a6e4a", 4))
        cv.drawCircle(930, 1440, 8, fill("#7a5a3a"))
        cv.drawPath(rrect(780, 1030, 150, 130, 20), fill("#f4ece4"))
        PP._text(cv, st.get("clock", "6:12"), 855, 1118, F_XBOLD, 54, "#e86a6a")
        if st.get("phone", True):
            cv.drawPath(rrect(960, 1146, 130, 22, 6), fill("#2a2a30"))
            ear = skia.Path()
            ear.moveTo(980, 1150)
            ear.cubicTo(950, 1200, 1040, 1210, 1060, 1160)
            cv.drawPath(ear, stroke("#ffffff", 4))
            cv.drawCircle(980, 1150, 8, fill("#ffffff"))
            cv.drawCircle(1060, 1160, 8, fill("#ffffff"))
    bg = to_bgr_float(s1)
    # light through the window: a soft shaft across the room
    s3, c3 = _surf()
    with cam.layer(c3, 1.0):
        c3.drawPath(poly([(x0, y0), (x1, y0), (x1 - 200, 1900), (x0 - 700, 1900)]), fill("#ffd8b0", 0.12 * light,
                                                                                      blur=50))
        for i in range(20):       # dust in the light
            px = x0 - 300 + 700 * hash01(i, 91) + 20 * math.sin(t * 0.4 + i)
            py = y0 + 900 * hash01(i, 92) - 15 * t % 300
            c3.drawCircle(px, py, 2 + 2 * hash01(i, 93), fill("#fff0d8", 0.5 * light))
    bg = bg + to_bgra_float(s3)[..., :3]
    anchors = {}

    def draw(c2):
        with cam.layer(c2, 1.0):
            h = st.get("hana")
            if h:
                o = bust(c2, h.get("x", 380), h.get("y", 860), h.get("s", 1.05), dict(h, who="hana", t=t))
                anchors["hana"] = o
            dy = st.get("duvet", 1290)
            du = skia.Path()
            du.moveTo(-200, dy + 30)
            du.cubicTo(100, dy - 40, 400, dy + 20, 740, dy - 10)
            du.lineTo(740, 2400)
            du.lineTo(-200, 2400)
            du.close()
            c2.drawPath(du, fill("#f2c8c0", shader=lin((0, dy), (0, 1900), ["#f8d8d0", "#d8a8a0"])))
            for k in range(6):
                fp = skia.Path()
                fp.moveTo(-100 + 140 * k, dy + 40)
                fp.quadTo(-60 + 140 * k, dy + 300, -120 + 150 * k, 1900)
                c2.drawPath(fp, stroke("#c89890", 3, a=0.6))
            for k in range(30):     # little hearts on the duvet
                hx, hy = -150 + 900 * hash01(k, 95), dy + 80 + 600 * hash01(k, 96)
                R.heart(c2, hx, hy, 0.07, col="#e8a0a0")
    fg = R._people_layer(draw, (0.8 + 0.2 * light, 0.76 + 0.2 * light, 0.86 + 0.14 * light), 0.5 * light,
                         key_at=(x0 + 100, y0 + 300), key="#ffd0a8")
    img = over_premul(bg, fg)
    thr = st.get("thread")
    if thr:
        img = thread_layer(img, thr(anchors, cam, t), t)
    return _finish_t(img, st, t, cam)


# ================================================================= the legend, on a scroll
PAPER, PAPER_SH, INK = "#efe2c4", "#d8c49c", "#2a2420"


def _ink_mountain(cv, x, y, w, h, a=1.0, seed=0):
    p = skia.Path()
    p.moveTo(x - w, y)
    n = 7
    for i in range(n + 1):
        u = i / n
        px = x - w + 2 * w * u
        py = y - h * math.sin(math.pi * u) ** 1.4 * (0.75 + 0.25 * hash01(seed, i))
        p.lineTo(px, py)
    p.lineTo(x + w, y)
    p.close()
    cv.drawPath(p, fill(INK, 0.16 * a, blur=4))
    cv.drawPath(p, stroke(INK, 3, a=0.55 * a))


def ink_figure(cv, x, y, s, a=1.0, female=False, staff=False):
    """a little ink figure in a long robe"""
    cv.drawCircle(x, y - 120 * s, 18 * s, fill(INK, a))
    robe = poly([(x - 14 * s, y - 100 * s), (x + 14 * s, y - 100 * s), (x + 34 * s, y), (x - 34 * s, y)])
    cv.drawPath(robe, fill(INK, 0.85 * a))
    if female:
        cv.drawPath(ellipse(x, y - 134 * s, 16 * s, 10 * s), fill(INK, a))
        cv.drawLine(x + 10 * s, y - 120 * s, x + 26 * s, y - 70 * s, stroke(INK, 5 * s, a=a))
    if staff:
        cv.drawLine(x + 30 * s, y - 160 * s, x + 40 * s, y, stroke(INK, 5 * s, a=a))
        cv.drawPath(ellipse(x, y - 150 * s, 10 * s, 6 * s), fill(INK, a))


def render_scroll(Rr, st, t):
    """the legend on a hanging scroll.  st: cam, draw (0..1 the thread drawn
    on), apart (0..1 the two little figures pulled apart: the thread
    stretches), tangle (0..1 a loop in it), snip (0..1 scissors close on it:
    it holds), glow (0..1 how much the thread glows), old (the old man), a_text"""
    t = st.get("tw", t)
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#3a1a16"))
    X0, Y0, X1, Y1 = 90.0, 150.0, 990.0, 1770.0
    with cam.layer(cv, 1.0):
        # dark red lacquer behind, a soft vignette
        cv.drawRect(skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), fill("#000", shader=rad((540, 960), 1300, [
            "#5a2620", "#2a100c"])))
        # the scroll
        cv.drawRect(skia.Rect.MakeLTRB(X0 + 14, Y0 + 20, X1 + 14, Y1 + 20), fill("#000", 0.5, blur=20))
        cv.drawRect(skia.Rect.MakeLTRB(X0, Y0, X1, Y1), fill("#2a4a5a"))           # the silk border
        cv.drawRect(skia.Rect.MakeLTRB(X0 + 40, Y0 + 60, X1 - 40, Y1 - 60), fill(PAPER, shader=lin(
            (0, Y0), (0, Y1), [PAPER, "#e8d8b4", PAPER])))
        for i in range(60):           # the age of the paper
            cv.drawCircle(X0 + 60 + (X1 - X0 - 120) * hash01(i, 101), Y0 + 80 + (Y1 - Y0 - 160) * hash01(i, 102),
                          10 + 50 * hash01(i, 103), fill(PAPER_SH, 0.25, blur=16))
        for (yy, hh) in ((Y0 - 20, 40), (Y1 - 20, 40)):    # the wooden rollers
            cv.drawPath(rrect(X0 - 40, yy, X1 - X0 + 80, hh, 20), fill("#5a3a22", shader=lin((0, yy), (0, yy + hh), [
                "#8a5a32", "#3a2210"])))
            for sd in (-1, 1):
                ex = X0 - 50 if sd < 0 else X1 + 50
                cv.drawCircle(ex, yy + hh / 2, 26, fill("#c8a050"))
        cv.drawLine(540, Y0 - 20, 540, 40, stroke("#c8a050", 4))
        cv.drawLine(400, 40, 680, 40, stroke("#c8a050", 4))
        # the picture: the moon, mountains, mist, the old man, two little people
        a = st.get("a_pic", 1.0)
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(X0 + 40, Y0 + 60, X1 - 40, Y1 - 60))
        cv.drawCircle(700, 420, 120, fill("#f6ead0", a))
        cv.drawCircle(700, 420, 120, stroke(INK, 3, a=0.5 * a))
        cv.drawCircle(700, 420, 180, fill("#fff8e0", 0.3 * a, blur=30))
        _ink_mountain(cv, 300, 900, 300, 380, a, seed=1)
        _ink_mountain(cv, 820, 1050, 280, 300, a, seed=2)
        _ink_mountain(cv, 420, 1450, 380, 260, a, seed=3)
        _ink_mountain(cv, 900, 1620, 260, 220, a, seed=4)
        for i in range(5):        # mist bands
            cv.drawRect(skia.Rect.MakeXYWH(X0 + 40, 700 + i * 220, X1 - X0, 50), fill(PAPER, 0.6 * a, blur=20))
        # the old man under the moon, his book of names
        if st.get("old", 1.0) > 0:
            ink_figure(cv, 700, 720, 1.1, a=a * st.get("old", 1.0), staff=True)
            cv.drawPath(rrect(640, 600, 40, 30, 4), fill(INK, 0.8 * a * st.get("old", 1.0)))
        # the two little people
        ap = ease_io(clamp(st.get("apart", 0.0)))
        pa = (lerp(310, 210, ap), lerp(540, 470, ap))
        pb = (lerp(780, 880, ap), lerp(1540, 1640, ap))
        pa = (pa[0], pa[1] + 140)
        ink_figure(cv, pa[0], pa[1], 0.8, a=a, female=True)
        ink_figure(cv, pb[0], pb[1], 0.8, a=a)
        cv.restore()
        # the seal
        cv.drawPath(rrect(X1 - 190, Y1 - 210, 110, 110, 10), fill("#c8302a", 0.9))
        cv.drawPath(rrect(X1 - 180, Y1 - 200, 90, 90, 6), stroke("#f4e4c8", 4))
        sp = skia.Path()
        sp.moveTo(X1 - 170, Y1 - 160)
        sp.cubicTo(X1 - 130, Y1 - 210, X1 - 110, Y1 - 110, X1 - 100, Y1 - 160)
        cv.drawPath(sp, stroke("#f4e4c8", 6))
        cv.drawCircle(X1 - 135, Y1 - 160, 10, stroke("#f4e4c8", 5))
    img = to_bgr_float(s1)
    # the red thread, between their little fingers
    dk = clamp(st.get("draw", 1.0))
    if dk > 0:
        ha = cam.to_screen(1.0, pa[0] + 26 * 0.8, pa[1] - 70 * 0.8)
        hb = cam.to_screen(1.0, pb[0] - 26 * 0.8, pb[1] - 70 * 0.8)
        pts = []
        n = 80
        tg = ease_io(clamp(st.get("tangle", 0.0)))
        for i in range(n + 1):
            u = i / n
            x = lerp(ha[0], hb[0], u)
            y = lerp(ha[1], hb[1], u)
            x += math.sin(u * math.pi * 2.0) * 220 * (1 - 0.6 * ap) * cam.zoom
            # the tangle: a loop near the middle
            if tg > 0:
                L = math.exp(-((u - 0.55) / 0.08) ** 2)
                x += math.cos(u * 60) * 70 * tg * L * cam.zoom
                y += math.sin(u * 60) * 60 * tg * L * cam.zoom
            pts.append((x, y))
        m = max(2, int(len(pts) * dk))
        pts = pts[:m]
        glow = st.get("glow", 1.0)
        img = thread_layer(img, [dict(pts=pts, w=5 * cam.zoom, glow=glow, sparks=0.4 * glow,
                                      pulse=st.get("pulse", 0.0))], t, bloom=0.5 * glow)
        sn = st.get("snip", 0.0)
        if sn > 0 and len(pts) > n // 2:
            sx, sy = pts[int(n * 0.3)]

            def scissors(c):
                cl = ease_in(clamp(sn * 1.6))
                op = lerp(26, 2, cl)
                a = clamp(sn * 5) * clamp((1.25 - sn) * 4)
                for sd in (-1, 1):
                    with Xf(c, sx + 10, sy, rot=-20 + sd * op):
                        c.drawPath(poly([(0, -8), (260, -4), (260, 4), (0, 8)]), fill("#c8ccd4", a))
                        c.drawPath(poly([(0, -8), (260, -4), (260, 0), (0, 0)]), fill("#ffffff", 0.6 * a))
                        c.drawCircle(320, sd * 30, 44, stroke("#3a3a44", 16, a=a))
                c.drawCircle(sx + 10, sy, 10, fill("#3a3a44", a))
                if cl > 0.95:      # a burst of sparks: the thread holds
                    for i in range(14):
                        an = i / 14 * 2 * math.pi
                        r = 40 + 80 * clamp((sn - 0.62) * 3)
                        c.drawCircle(sx + math.cos(an) * r, sy + math.sin(an) * r, 6, fill("#ffd0d0", a))
            img = glow_over(img, scissors, bloom=0.3)
    return _finish_t(img, st, t, cam)


# ================================================================= the city map
HER_PATH = [(150, 1500), (220, 1380), (330, 1340), (380, 1200), (300, 1080), (360, 960), (470, 900), (430, 780),
            (520, 700), (560, 820), (540, 960)]
HIS_PATH = [(950, 420), (880, 520), (900, 640), (790, 700), (700, 620), (640, 760), (720, 860), (640, 900),
            (540, 960)]
STOP_PT = (540, 960)
RIVER = [(-100, 520), (150, 600), (330, 760), (560, 1040), (700, 1180), (900, 1260), (1200, 1300)]


def _poly_len(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def _poly_upto(pts, k):
    """the polyline cut at fraction k of its length; also the end point"""
    total = _poly_len(pts)
    goal = total * clamp(k)
    out = [pts[0]]
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + L >= goal:
            u = (goal - acc) / max(L, 1e-6)
            e = (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
            out.append(e)
            return out, e
        out.append(b)
        acc += L
    return out, pts[-1]


def map_pin(cv, x, y, s, col, label=None, a=1.0, icon=None):
    with Xf(cv, x, y, s=s):
        cv.drawPath(ellipse(0, 4, 18, 6), fill("#000", 0.3 * a, blur=4))
        p = skia.Path()
        p.moveTo(0, 0)
        p.cubicTo(-30, -40, -34, -70, 0, -76)
        p.cubicTo(34, -70, 30, -40, 0, 0)
        cv.drawPath(p, fill(col, a))
        cv.drawCircle(0, -52, 13, fill("#ffffff", a))
        if label:
            R.text(cv, label, 0, -96, F_XBOLD, 30, col, a=a, outline="#ffffff", ow=8)


def render_map(Rr, st, t):
    """the city as a map.  st: cam, her (0..1 her path drawn), him (0..1 his),
    her_col / him_col, pins ({'home','stop','his'}: alpha), glow, meet (0..1:
    the meeting burst at the stop), dots (bool: walkers at the path heads)"""
    t = st.get("tw", t)
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#e9e0cc"))
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(-1500, -1500, 2600, 3500), fill("#ebe3cf"))
        # blocks between a grid of streets, slightly rotated districts
        for d, (cx, cy, rot) in enumerate(((270, 1300, 8), (800, 500, -12), (300, 600, 4), (820, 1450, -5),
                                           (540, 960, 0), (-200, 900, 10), (1300, 900, -8), (540, 2000, 3),
                                           (540, -100, -3))):
            with Xf(cv, cx, cy, rot=rot):
                for i in range(-5, 6):
                    for j in range(-5, 6):
                        bx, by = i * 110, j * 110
                        if hash01(d, i, j) < 0.1:
                            cv.drawPath(rrect(bx - 50, by - 50, 100, 100, 10), fill("#c8e0b0"))    # a park
                            cv.drawCircle(bx - 15, by - 10, 14, fill("#a8cc90"))
                            cv.drawCircle(bx + 15, by + 12, 12, fill("#a8cc90"))
                        else:
                            cv.drawPath(rrect(bx - 48, by - 48, 96, 96, 6), fill("#f8f3e6"))
                            cv.drawPath(rrect(bx - 48, by - 48, 96, 96, 6), stroke("#ddd2bc", 2))
        # the main roads
        for (a, b, w) in (((-400, 960), (1500, 960), 26), ((540, -400), (540, 2400), 26), ((-300, 300), (1400, 1700), 20),
                          ((-300, 1700), (1400, 300), 18)):
            cv.drawLine(*a, *b, stroke("#e6c87a", w + 8))
            cv.drawLine(*a, *b, stroke("#f8e6a8", w))
        # the river and its bridges
        rp = spline(RIVER, closed=False, tension=0.5)
        cv.drawPath(rp, stroke("#7ab0d8", 120))
        cv.drawPath(rp, stroke("#9cc6e6", 96))
        for k in range(30):
            u = k / 30
            x, y = lerp(-100, 1200, u), 520 + 780 * u
        for (bx, by, ang) in ((380, 830, 40), (690, 1170, 30)):
            with Xf(cv, bx, by, rot=ang):
                cv.drawRect(skia.Rect.MakeLTRB(-16, -90, 16, 90), fill("#d8ccb4"))
                cv.drawRect(skia.Rect.MakeLTRB(-16, -90, 16, 90), stroke("#9a8e78", 3))
        R.text(cv, "RIVER", 160, 640, F_XBOLD, 24, "#5a8ab0", a=0.8)
        # compass
        with Xf(cv, 960, 160):
            cv.drawCircle(0, 0, 50, fill("#ffffff", 0.7))
            cv.drawPath(poly([(0, -44), (12, 0), (0, 10), (-12, 0)]), fill("#c8302a"))
            cv.drawPath(poly([(0, 44), (12, 0), (0, -10), (-12, 0)]), fill("#3a3a44"))
            R.text(cv, "N", 0, -56, F_XBOLD, 22, "#3a3a44")
    img = to_bgr_float(s1)
    # the paths (a glowing red line each) and the pins
    segs = []
    heads = {}
    for key, path in (("her", HER_PATH), ("him", HIS_PATH)):
        k = st.get(key, 0.0)
        k = k(t) if callable(k) else k
        if k <= 0:
            continue
        pts_w, e = _poly_upto(path, k)
        dense = []
        for a, b in zip(pts_w, pts_w[1:]):
            n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 12))
            for i in range(n):
                dense.append(cam.to_screen(1.0, lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)))
        dense.append(cam.to_screen(1.0, *e))
        segs.append(dict(pts=dense, w=6 * cam.zoom ** 0.5, glow=st.get("glow", 1.0), sparks=0.3, seed=len(segs)))
        heads[key] = cam.to_screen(1.0, *e)
    if segs:
        img = thread_layer(img, segs, t, bloom=0.5)
    pins = st.get("pins", {"home": 1.0, "stop": 1.0})

    def pin_draw(c):
        z = cam.zoom ** 0.6
        if pins.get("home", 0) > 0:
            map_pin(c, *cam.to_screen(1.0, *HER_PATH[0]), 1.2 * z, "#c8302a", "HER", a=pins["home"])
        if pins.get("his", 0) > 0:
            map_pin(c, *cam.to_screen(1.0, *HIS_PATH[0]), 1.2 * z, "#2a5a8a", "HIM", a=pins["his"])
        if pins.get("stop", 0) > 0:
            x, y = cam.to_screen(1.0, *STOP_PT)
            c.drawCircle(x, y, 34 * z, fill("#2a6a3a", pins["stop"]))
            c.drawCircle(x, y, 26 * z, fill("#ffffff", pins["stop"]))
            R.text(c, "BUS", x, y + 8 * z, F_XBOLD, 18 * z, "#2a6a3a", a=pins["stop"])
        for key, (x, y) in heads.items():
            if st.get("dots", True):
                c.drawCircle(x, y, 22 * z, fill("#ff4a5a", 0.35, blur=10))
                c.drawCircle(x, y, 13 * z, fill("#ffffff"))
                c.drawCircle(x, y, 9 * z, fill("#e8203a" if key == "her" else "#2a5a8a"))
        mt = st.get("meet", 0.0)
        if mt > 0:
            x, y = cam.to_screen(1.0, *STOP_PT)
            for i in range(3):
                r = (60 + 400 * clamp(mt - i * 0.15)) * z
                c.drawCircle(x, y, r, stroke("#ff4a5a", 8 * z, a=0.6 * (1 - clamp(mt - i * 0.15))))
            R.heart(c, x, y - 90 * z, 40 * z * ease_out(clamp(mt * 2)), col="#e8203a")
    img = glow_over(img, pin_draw, bloom=0.15)
    return _finish_t(img, st, t, cam)


# ================================================================= close-ups: hands
def close_hand(cv, x, y, s, rot, P, curls=(1.0, 1.0, 1.0, 0.0), side=1, sleeve=None, sleeve_sh=None,
               arm_len=900, thumb=0.6, bow=True, bow_a=1.0, bow_s=1.0):
    """a close-up hand, back view.  (x, y) the wrist, fingers along rot (deg,
    0 up); curls (index, middle, ring, little) 0 straight .. 1 folded down.
    Returns the screen point of the knot on the little finger"""
    skin, sh, dk = P["skin"], P["skin_sh"], P["skin_dk"]
    nail = mix(skin, "#ffffff", 0.35)
    knot = (x, y)
    with Xf(cv, x, y, rot=rot, sx=side * s, sy=s):
        if sleeve:
            arm = skia.Path()
            arm.moveTo(0, 20)
            arm.lineTo(0, arm_len)
            cv.drawPath(arm, stroke(sleeve_sh or shade(sleeve, 0.75), 190))
            cv.drawPath(arm, stroke(sleeve, 170))
            cv.drawPath(rrect(-98, 6, 196, 50, 22), fill(sleeve_sh or shade(sleeve, 0.75)))
            for k in range(9):
                cv.drawLine(-84 + k * 21, 10, -84 + k * 21, 52, stroke(shade(sleeve, 0.7), 2, a=0.5))
        cv.drawPath(rrect(-56, -40, 112, 70, 30), fill(skin))
        # the thumb, on the left (back view of a right hand)
        tb = (-58, -50)
        t1 = (tb[0] - lerp(46, 10, thumb), tb[1] - lerp(62, 66, thumb))
        t2 = (t1[0] + lerp(-14, 40, thumb), t1[1] - lerp(56, 36, thumb))
        PP._capsule(cv, tb, t1, 50, fill(skin))
        PP._capsule(cv, t1, t2, 42, fill(skin))
        cv.drawPath(ellipse(t2[0] * 0.9 + t1[0] * 0.1, t2[1] * 0.9 + t1[1] * 0.1 + 2, 13, 17), fill(nail))
        body = spline([(-70, -20), (-74, -100), (-64, -168), (0, -182), (64, -172), (74, -100), (66, -20), (0, 0)])
        cv.drawPath(body, fill(skin))
        cv.drawPath(ellipse(-30, -60, 40, 50), fill(sh, 0.25, blur=12))
        lens = (150, 166, 156, 124)
        wid = (36, 37, 35, 31)
        for i in range(4):
            fx = -54 + i * 36
            cu = clamp(curls[i])
            fa = math.radians((i - 1.5) * 5 + (16 if i == 3 else 0) * (1 - cu))
            base = (fx, -170)
            L = lens[i] * (1 - 0.8 * cu)
            tip = (base[0] + math.sin(fa) * L, base[1] - math.cos(fa) * L)
            PP._capsule(cv, base, tip, wid[i], fill(skin))
            if cu > 0.5:       # folded: the knuckle on top, the rest tucked under
                cv.drawPath(ellipse(tip[0], tip[1] - wid[i] * 0.1, wid[i] * 0.36, wid[i] * 0.22),
                            fill("#ffffff", 0.18))
                cr = skia.Path()
                cr.moveTo(base[0] - wid[i] * 0.3, base[1] + 6)
                cr.quadTo(base[0], base[1] + 10, base[0] + wid[i] * 0.3, base[1] + 6)
                cv.drawPath(cr, stroke(dk, 1.6, a=0.3))
            else:
                for q in (0.42, 0.72):
                    jx, jy = lerp(base[0], tip[0], q), lerp(base[1], tip[1], q)
                    cr = skia.Path()
                    cr.moveTo(jx - wid[i] * 0.28, jy)
                    cr.quadTo(jx, jy + 3, jx + wid[i] * 0.28, jy)
                    cv.drawPath(cr, stroke(dk, 1.6, a=0.35))
                nl = (tip[0] - math.sin(fa) * 14, tip[1] + math.cos(fa) * 14)
                cv.drawPath(ellipse(nl[0], nl[1], wid[i] * 0.3, wid[i] * 0.4), fill(nail))
                cv.drawPath(ellipse(nl[0], nl[1], wid[i] * 0.3, wid[i] * 0.4), stroke(dk, 1.2, a=0.35))
            if i == 3:
                q = 0.3
                kx, ky = lerp(base[0], tip[0], q), lerp(base[1], tip[1], q)
                m = cv.getTotalMatrix().mapXY(kx, ky)
                knot = (m.x(), m.y())
                if bow:      # the thread wound twice around the finger
                    for d in (-8, 8):
                        cv.drawLine(kx - wid[i] * 0.55, ky + d, kx + wid[i] * 0.55, ky + d - 4,
                                    stroke(THREAD, 7, a=bow_a))
                        cv.drawLine(kx - wid[i] * 0.4, ky + d - 2, kx + wid[i] * 0.4, ky + d - 5,
                                    stroke(THREAD_HI, 2.5, a=0.8 * bow_a))
    if bow:
        bow_knot(cv, knot[0], knot[1], s * 1.6 * bow_s, rot * side + 10 * side, a=bow_a)
    return knot


def bokeh(cv, t, cols=("#ffd890", "#ff9a8a", "#a8c8ff"), n=26, seed=0, a=1.0):
    for i in range(n):
        x = W * hash01(seed, i, 1) + 30 * math.sin(t * 0.3 + i)
        y = H * hash01(seed, i, 2) + 20 * math.cos(t * 0.25 + i)
        r = 40 + 110 * hash01(seed, i, 3)
        col = cols[i % len(cols)]
        cv.drawCircle(x, y, r, fill(col, 0.18 * a * (0.5 + hash01(seed, i, 4)), blur=6))
        cv.drawCircle(x, y, r, stroke(col, 3, a=0.12 * a))


def render_hands(Rr, st, t):
    """close-ups of hands.  st: bg ('dawn' | 'rain' | 'dusk' | 'night' | an
    image), hands [dict(who, x, y, s, rot, side, curls, sleeve key, bow,
    bow_a)], thread (fn(anchors, t) -> segs), shake, zoom"""
    t = st.get("tw", t)
    from toon import lit, over_premul
    bgk = st.get("bg", "dawn")
    if isinstance(bgk, np.ndarray):
        img = bgk.copy()
    else:
        cols = {"dawn": ("#4a4a8a", "#c87a9a", "#ffc8a0"), "rain": ("#3a4658", "#5a6a7e", "#8a98a8"),
                "dusk": ("#4a3a6a", "#c86a6a", "#ffb070"), "night": ("#060a1e", "#141a3a", "#2a2050")}[bgk]
        s1 = new_surface()
        cv = s1.getCanvas()
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#000", shader=lin((0, 0), (0, H), list(cols))))
        bokeh(cv, t, seed=3, a=1.0 if bgk != "rain" else 0.7,
              cols=("#ffd890", "#ff9a8a", "#a8c8ff") if bgk != "dawn" else ("#ffe0b0", "#ffc0c0", "#ffffff"))
        img = to_bgr_float(s1)
    anchors = {}
    amb = st.get("amb", (1.0, 0.96, 0.94))

    def draw(c2):
        for h in st.get("hands", ()):
            P = pal(h.get("who", "hana"), over=h.get("pal_over"))
            sl = P["coat"] if h.get("who", "hana") == "hana" else P["parka"]
            sl_sh = P["coat_sh"] if h.get("who", "hana") == "hana" else P["parka_sh"]
            x = h.get("x", 540) + h.get("dx_t", 0.0) * t
            y = h.get("y", 1300) + math.sin(t * 1.3 + h.get("ph", 0)) * 6 * st.get("shake", 1.0)
            anchors[h.get("who", "hana")] = close_hand(
                c2, x, y, h.get("s", 1.6), h.get("rot", 0.0), P, curls=h.get("curls", (1, 1, 1, 0)),
                side=h.get("side", 1), sleeve=sl, sleeve_sh=sl_sh, bow=h.get("bow", True),
                bow_a=h.get("bow_a", 1.0), thumb=h.get("thumb", 0.6))
    fg = R._people_layer(draw, amb, 0.0)
    img = over_premul(img, fg)
    thr = st.get("thread")
    if thr:
        img = thread_layer(img, thr(anchors, t), t)
    for fn in st.get("extra_fg", ()):
        img = glow_over(img, lambda c, fn=fn: fn(c, t, anchors), bloom=0.3)
    return _finish_t(img, st, t, None)


# ================================================================= portraits
def render_portrait(Rr, st, t):
    """one or two people from the waist up over a soft background.  st: bg
    (an image, or a fn(t) returning one), people [bust dicts with x, y, s,
    view ('front' | 'back')], amb, key_k, key_at, thread (fn(anchors, t) ->
    segs), extra_fg [fn(cv, t, anchors)], rain"""
    t = st.get("tw", t)
    from toon import over_premul
    bg = st.get("bg")
    bg = bg(t) if callable(bg) else bg
    img = bg.copy() if bg is not None else np.zeros((H, W, 3), np.float32)
    if st.get("bg_blur", 0) > 0.5:
        img = cv2.GaussianBlur(img, (0, 0), st["bg_blur"])
    anchors = {}

    def draw(c2):
        for p in st.get("people", ()):
            q = dict(p, t=t + p.get("t_off", 0.0))
            q.setdefault("bot", 760)
            if p.get("view") == "back":
                o = back_bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.4), q)
            else:
                o = bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.4), q)
            anchors[p.get("name", p.get("who", "hana"))] = o
    fg = R._people_layer(draw, st.get("amb", (1.0, 0.97, 0.95)), st.get("key_k", 0.0),
                         key_at=st.get("key_at", (900, 300)), key=st.get("key", "#ffd8b0"))
    img = over_premul(img, fg)
    rn = st.get("rain", 0.0)
    if rn > 0:
        s3, c3 = _surf()
        B._rain(c3, t, rn, seed=4)
        img = img + to_bgra_float(s3)[..., :3]
    thr = st.get("thread")
    if thr:
        img = thread_layer(img, thr(anchors, t), t)
    for fn in st.get("extra_fg", ()):
        img = glow_over(img, lambda c, fn=fn: fn(c, t, anchors), bloom=0.25)
    return _finish_t(img, st, t, None)


# ================================================================= the km chip, the split screen
def spool(cv, x, y, s, t=0.0):
    """a little spool of red thread"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-22, -30, 44, 10, 4), fill("#c89a6a"))
        cv.drawPath(rrect(-22, 20, 44, 10, 4), fill("#c89a6a"))
        cv.drawPath(rrect(-16, -22, 32, 44, 6), fill(THREAD))
        for k in range(5):
            cv.drawLine(-16, -16 + k * 9, 16, -12 + k * 9, stroke(THREAD_HI, 2, a=0.7))
        p = skia.Path()
        p.moveTo(16, 10)
        p.cubicTo(36, 14, 30, 34, 46, 30 + 3 * math.sin(t * 4))
        cv.drawPath(p, stroke(THREAD, 3))


def km_chip(cv, x, y, km, a=1.0, t=0.0, label="km", col="#ffffff", pulse=0.0):
    """a dark rounded chip: a spool and the distance walked"""
    if a <= 0:
        return
    txt = f"{km:.1f} {label}"
    w = 64 + 26 * len(txt) + 30
    sc = 1 + 0.12 * pulse
    with Xf(cv, x, y, s=sc):
        cv.drawPath(rrect(-w / 2, -44, w, 88, 44), fill("#0c0a12", 0.62 * a))
        cv.drawPath(rrect(-w / 2, -44, w, 88, 44), stroke(THREAD, 3, a=0.8 * a))
        spool(cv, -w / 2 + 50, 0, 1.0, t)
        R.text(cv, txt, -w / 2 + 92, 17, F_XBOLD, 48, col, a=a, align="left")


def render_split(Rr, st, t):
    """two shots stacked: st top / bottom (state dicts with their render),
    crop (y0 of the top crop, y0 of the bottom crop), k (0..1 the bottom
    half slides in), link (fn(t) -> list of screen points: the thread across
    the seam), seam_y"""
    from toon import over_premul
    top, bot = st["top"], st["bottom"]
    a = top["render"](Rr, top, t)
    k = st.get("k", 1.0)
    y0a, y0b = st.get("crop", (480, 480))
    seam = int(st.get("seam_y", 960))
    out = np.zeros((H, W, 3), np.float32)
    if k <= 0.0:
        out[:] = a
    else:
        b = bot["render"](Rr, bot, t)
        hs = int(lerp(H, seam, ease_out(k)))      # where the seam is as it slides up
        ya = int(lerp(0, y0a, ease_out(k)))
        ya = min(ya, H - hs)
        out[:hs] = a[ya:ya + hs]
        nb = H - hs
        yb = min(y0b, H - nb)
        out[hs:] = b[yb:yb + nb]
        out[max(0, hs - 3):hs + 3] = 0.98
    lk = st.get("link_keys")
    if lk and k > 0:
        a_an = top.get("_anchors", {}).get(lk[0], {})
        b_an = bot.get("_anchors", {}).get(lk[1], {})
        pa, pb = a_an.get("pinky"), b_an.get("pinky")
        if pa and pb:
            pa = (pa[0], pa[1] - ya)
            pb = (pb[0], pb[1] - yb + hs)
            sx = st.get("seam_x", 540)
            m = (sx, hs)
            seg1 = thread_pts(pa, m, sag=-40, t=t, wig=4)
            seg2 = thread_pts(m, pb, sag=40, t=t, wig=4, seed=3)
            out = thread_layer(out, [dict(pts=seg1 + seg2[1:], w=5)], t)
    elif k <= 0 and st.get("solo_thread"):
        an = top.get("_anchors", {}).get(st["solo_thread"], {})
        if an.get("pinky"):
            pa = an["pinky"]
            out = thread_layer(out, [dict(pts=thread_pts(pa, (W + 100, pa[1] + 40), sag=50, t=t, wig=4), w=5)], t)
    return out
