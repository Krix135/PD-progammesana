"""Sets, characters and props for "The Blinking Lights" (2D, vector, fully
procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands, legs and the office rig of The Secret
Santa).  New here:

  people   Nora (26, the narrator): long auburn waves, an oversized cream
           cable-knit sweater, fuzzy pink socks.  Ben (28), across the street:
           short black hair, stubble, a red beanie, a navy peacoat and a red
           scarf; two hot chocolates.  Grandpa, the old radio ham: a white
           moustache, round glasses, a brown cardigan, big headphones.  Nora at
           eight (the kid rig of The Time Capsule).
  street   render_street(): the building across the street at night in the
           snow, seen out of her window (or hers, seen from his side): the
           window with the string of Christmas lights, his two mugs on the sill,
           the Morse chart taped to the glass, the fire escape, the neighbours.
  room     render_room(): her studio: the big window (his building through it),
           the armchair, the desk lamp, the bookshelf with grandpa's telegraph
           key, the moving boxes, the door with its peephole (Ben behind it).
  radio    render_radio(): grandpa's radio shack, in sepia.
  inserts  close-ups through render_table() of The Secret Santa: the notepad
           (dots, dashes, letters), the clock, the telegraph key, the lamp and
           its switch, the hot chocolates, his Morse chart.
  morse    MORSE, morse_plan() and level(): an on/off schedule with standard
           timing (dot 1, dash 3, gaps 1 / 3 / 7) and lamp-like attack/decay.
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
            "rival", "red-thread", "library-book", "time-capsule", "wrong-number", "secret-santa"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_santa as SS  # noqa: E402
from toon_santa import K, B, TC, C, D, N, PP, R, S, WN  # noqa: E402,F401
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01, lerp,  # noqa
                      lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = SS._P
_mk, _sp, _hair_fill, _body = SS._mk, SS._sp, SS._hair_fill, SS._body
text, star = SS.text, SS.star
F_XBOLD, F_BOLD = SS.F_XBOLD, SS.F_BOLD
CAVEAT, HAND_BEN, HAND_NORA, MONO = SS.CAVEAT, SS.HAND_OWEN, SS.HAND_CLARA, SS.MONO
GOLD, GOLD_SH, GOLD_HI = SS.GOLD, SS.GOLD_SH, SS.GOLD_HI
INK = "#2a3550"
PENCIL = "#4a4a52"

# classic C9 bulbs
BULBS = ["#ff4d4d", "#ffb02e", "#3fd46a", "#4d8dff", "#ffe066", "#ff6ac8"]


# ================================================================= morse
MORSE = {"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..",
         "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
         "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..",
         "?": "..--.."}


def morse_plan(msg, unit, t0=0.0):
    """standard timing: returns (elements [(a, b, letter_index, '.'|'-')],
    letters [(char, a, b)], end)"""
    els, letters = [], []
    t = t0
    for word in msg.split():
        for ch in word:
            a = t
            for e in MORSE[ch]:
                d = unit if e == "." else 3 * unit
                els.append((t, t + d, len(letters), e))
                t += d + unit
            letters.append((ch, a, t - unit))
            t += 2 * unit
        t += 4 * unit
    end = els[-1][1] if els else t0
    return els, letters, end


def level(els, t, att=0.03, rel=0.07):
    """the brightness 0..1 of a lamp switched by els (a list of (a, b, ...))"""
    v = 0.0
    for e in els:
        a, b = e[0], e[1]
        if t < a:
            break
        if t < b:
            v = max(v, min(1.0, (t - a) / att))
        else:
            dt = t - b
            if dt < 6 * rel:
                v = max(v, min(1.0, (b - a) / att) * math.exp(-dt / rel))
    return v


class Loop:
    """a message blinking over and over: level(t) for any t"""

    def __init__(self, msg, unit, t0=0.0, rest=None):
        self.els, self.letters, end = morse_plan(msg, unit, 0.0)
        self.period = end + (rest if rest is not None else 10 * unit)
        self.t0 = t0

    def __call__(self, t):
        u = (t - self.t0) % self.period
        return level(self.els, u)


# ================================================================= people
NORA = _mk(C.MAYA, skin="#f8dccb", skin_sh="#e2b49e", skin_dk="#c89078", blush="#f29a90",
           hair="#a4472a", hair_hi="#de7e4e", hair_sh="#62240f", brow="#7a3620", lash="#2a1410",
           iris_top="#24442a", iris_bot="#6a9a5a", lips="#c8605c", mouth="#5a2228",
           top="#efe4cf", top_sh="#c9ba9c", top_hi="#fbf5e8", sleeve="#efe4cf", sleeve_sh="#c9ba9c",
           pants="#4a4e66", pants_sh="#34384c", shoes="#f4c2cc", shoes_sh="#d49aa8")
BEN = _mk(C.BOY, skin="#a8704c", skin_sh="#8a5436", skin_dk="#6e4028", blush="#c06450",
          hair="#1c1616", hair_hi="#4a3c3a", hair_sh="#0a0606", brow="#1a1010", lash="#0a0606",
          iris_top="#1a100a", iris_bot="#5a3a22", lips="#8a4a40", mouth="#3a1418",
          top="#273150", top_sh="#182038", top_hi="#3a4670", sleeve="#273150", sleeve_sh="#182038",
          scarf="#c23a3e", scarf_sh="#8e2428", beanie="#c8343c", beanie_sh="#962228",
          pants="#2e2e36", pants_sh="#1e1e24", shoes="#3a2a20", shoes_sh="#22180f")
GRANDPA = _mk(C.BOY, skin="#f0c8aa", skin_sh="#d4a488", skin_dk="#b8866a", blush="#e8907e",
              hair="#dcdad6", hair_hi="#f6f4f0", hair_sh="#a8a6a2", brow="#c8c6c2", lash="#6a5a50",
              iris_top="#2a3a4a", iris_bot="#6a8a9a", lips="#c07a6a", mouth="#4a2420",
              tash="#eeece8", tash_sh="#b0aea8",
              top="#8a6440", top_sh="#664628", top_hi="#a88058", sleeve="#8a6440", sleeve_sh="#664628",
              shirt="#e8e0cc", shirt_sh="#c8bea6", pants="#4a4438", pants_sh="#34302a", shoes="#3a2a1e",
              shoes_sh="#22180e")
KID_OVER = dict(hair="#b0502c", hair_hi="#e2864e", hair_sh="#6e2a12", brow="#8a4026", iris_top="#24442a",
                iris_bot="#6a9a5a")

SS.CAST.update({
    "nora": dict(P=NORA, female=True, sw=1.0),
    "ben": dict(P=BEN, female=False, sw=1.07),
    "grandpa": dict(P=GRANDPA, female=False, sw=1.06, age=0.85),
})
SS.OUTFITS[("nora", "coat")] = dict(top="#6a7a5a", top_sh="#4e5c42", top_hi="#86966e", sleeve="#6a7a5a",
                                    sleeve_sh="#4e5c42")


# ----------------------------------------------------------------- hair
def _nora_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    sw = math.sin(st.get("t", 0.0) * 1.5) * 2.5
    pts = [(-62 + dx, -40), (-78 + dx, 40), (-94 + sw, 140), (-92 + sw, 230), (-64, 266), (0, 252), (64, 266),
           (92 + sw, 230), (94 + sw, 140), (78 + dx, 40), (62 + dx, -40), (dx, -102)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4),
                fill(P["hair_sh"], shader=lin(_P(c, s, 0, -90), _P(c, s, 0, 260), [P["hair"], P["hair_sh"]])))


def _nora_front(cv, c, s, P, st):
    """long auburn waves past her shoulders, a soft middle-ish parting"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    sw = wobble(t, 0.4, 1.4, 1.6)
    hs = lin(_P(c, s, 0, -100), _P(c, s, 0, 0), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.45, 1])
    hp = fill(P["hair"], shader=hs)
    part = -10 + dx
    cap = [(-58 + dx * 0.4, -4), (-66 + dx * 0.5, -46), (-46 + dx * 0.8, -88), (part, -102), (46 + dx * 0.9, -88),
           (66 + dx * 0.5, -46), (58 + dx * 0.3, -4), (52 + dx * 0.5, -30), (36 + dx, -52), (part + 8, -64),
           (part - 8, -64), (-36 + dx, -52), (-52 + dx * 0.5, -30)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    for sd in (-1, 1):              # the curtain fringe, swept out from the parting
        fr = skia.Path()
        fr.moveTo(*_P(c, s, part, -100))
        fr.cubicTo(*_P(c, s, part + sd * 34, -92), *_P(c, s, sd * 62 + dx, -60), *_P(c, s, sd * 60 + dx * 0.5, -14))
        fr.cubicTo(*_P(c, s, sd * 46 + dx, -36), *_P(c, s, sd * 22 + dx, -54), *_P(c, s, part + sd * 4, -64))
        fr.close()
        cv.drawPath(fr, hp)
        for k in range(4):
            p = skia.Path()
            p.moveTo(*_P(c, s, part + sd * (4 + 6 * k), -96))
            p.quadTo(*_P(c, s, part + sd * (28 + 8 * k), -80), *_P(c, s, sd * (40 + 4 * k) + dx, -40 + 4 * k))
            cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.4))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -40 + dx, -74))
    sh.quadTo(*_P(c, s, part, -94), *_P(c, s, 30 + dx, -80))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.5, blur=1.5 * s))
    for sd in (-1, 1):              # the long waves, over her shoulders
        far = 1 - 0.4 * max(0.0, sd * turn)
        K._wave_lock(cv, c, s, P, sd * 54 * far + dx * 0.5, sd, -40, 250, sw * 0.6, w=24)
        K._wave_lock(cv, c, s, P, sd * 62 * far + dx * 0.4, sd, -10, 200, sw * 0.4, w=16, hi_a=0.25)


def _ben_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-60 + dx, -30), (-64 + dx, 10), (-54, 26), (0, 30), (54, 26), (64 + dx, 10), (60 + dx, -30),
                   (dx, -108)], fill(P["hair_sh"]))


def stubble(cv, c, s, P, st, a=0.32):
    turn = st.get("turn", 0.0)
    dx = turn * 13
    sm = st.get("smile", 0.0)
    op = st.get("mouth", 0.0)
    outer = [(-50, 0), (-50, 26), (-40, 52), (-20, 70), (0, 75), (20, 70), (40, 52), (50, 26), (50, 0),
             (42, 18), (28, 30), (0, 24), (-28, 30), (-42, 18)]
    pts = [_P(c, s, x + dx * (1 - (x / 56.0) ** 2), y) for x, y in outer]
    b = spline(pts, tension=0.45)
    mo = skia.Path()
    mo.addOval(skia.Rect.MakeXYWH(*_P(c, s, dx * 1.15 - 15, 40 - 3 * sm), 30 * s, (10 + 14 * op) * s))
    b = skia.Op(b, mo, skia.PathOp.kDifference_PathOp)
    cv.drawPath(b, fill(P["hair"], a, blur=1.5 * s))
    for i in range(70):
        u = hash01(i, 171)
        x = -46 + 92 * u
        y = 22 + 48 * (1 - abs(x) / 52) * hash01(i, 172)
        cv.drawCircle(*_P(c, s, x + dx * (1 - (x / 56.0) ** 2), y), 0.9 * s, fill(P["hair"], 0.5))


def _ben_front(cv, c, s, P, st):
    """short black hair (just the sides under the beanie), stubble, the red beanie"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    stubble(cv, c, s, P, st)
    hp = _hair_fill(c, s, P, -110, 10)
    if st.get("beanie", True):
        for sd in (-1, 1):          # the sides and the sideburns
            if sd * turn > 0.6:
                continue
            _sp(cv, c, s, [(sd * 52 + dx * 0.4, -46), (sd * 60 + dx * 0.4, -30), (sd * 58 + dx * 0.4, 0),
                           (sd * 52 + dx * 0.4, 14), (sd * 49 + dx * 0.4, -20)], hp)
        TC.beanie(cv, c, s, P["beanie"], P["beanie_sh"], pom="#f4f0e8", turn=turn)
        if st.get("snow", 0.0) > 0:  # flakes caught on the wool
            for i in range(14):
                x = -60 + 120 * hash01(i, 181) + dx
                y = -120 + 80 * hash01(i, 182)
                cv.drawCircle(*_P(c, s, x, y), (2 + 2.5 * hash01(i, 183)) * s, fill("#ffffff", 0.9 * st["snow"]))
    else:
        cap = [(-56 + dx * 0.4, -16), (-62 + dx * 0.5, -60), (-40 + dx * 0.8, -98), (dx, -108), (42 + dx * 0.9, -98),
               (62 + dx * 0.5, -60), (56 + dx * 0.3, -16), (48 + dx * 0.5, -46), (dx, -60), (-48 + dx * 0.5, -46)]
        _sp(cv, c, s, cap, hp, 0.45)
        for i in range(26):
            x = -48 + 96 * hash01(i, 185) + dx
            y = -96 + 40 * hash01(i, 186)
            cv.drawLine(*_P(c, s, x, y), *_P(c, s, x + 4, y + 8), stroke(P["hair_hi"], 1.3 * s, a=0.4))


def _gpa_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 10
    cv.drawPath(ellipse(*_P(c, s, dx * 0.5, -44), 56 * s, 64 * s), fill(P["skin"]))
    for sd in (-1, 1):
        _sp(cv, c, s, [(sd * 50 + dx * 0.3, -56), (sd * 64 + dx * 0.3, -32), (sd * 64 + dx * 0.3, 10),
                       (sd * 54, 26), (sd * 48, 0), (sd * 48, -40)], fill(P["hair"]))


def headphones(cv, c, s, turn=0.0, col="#2a2a2e"):
    dx = turn * 13
    band = skia.Path()
    band.moveTo(*_P(c, s, -66 + dx * 0.3, -6))
    band.cubicTo(*_P(c, s, -74 + dx * 0.5, -120), *_P(c, s, 74 + dx * 0.5, -120), *_P(c, s, 66 + dx * 0.3, -6))
    cv.drawPath(band, stroke(col, 11 * s))
    cv.drawPath(band, stroke("#5a5a60", 3 * s, a=0.6))
    for sd in (-1, 1):
        if sd * turn > 0.7:
            continue
        cx = sd * 66 + dx * 0.3
        cv.drawPath(rrect(*_P(c, s, cx - 18, -16), 36 * s, 54 * s, 16 * s), fill(col))
        cv.drawPath(rrect(*_P(c, s, cx - 12 - sd * 4, -10), 24 * s, 42 * s, 11 * s), fill("#4a4a52"))
    cord = skia.Path()
    cord.moveTo(*_P(c, s, 62 + dx * 0.3, 36))
    cord.cubicTo(*_P(c, s, 72, 90), *_P(c, s, 40, 140), *_P(c, s, 80, 220))
    cv.drawPath(cord, stroke(col, 3 * s))


def _gpa_front(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 13
    cv.drawPath(ellipse(*_P(c, s, dx * 0.8 - 12, -84), 18 * s, 9 * s), fill("#ffffff", 0.35, blur=4 * s))
    D._bushy_brows(cv, c, s, P, st)
    D._moustache(cv, c, s, P, st)
    S._lines(cv, c, s, P, st, amt=0.9, female=False)
    S._glasses(cv, c, s, st, col="#8a6a4a")
    if st.get("headphones", True):
        headphones(cv, c, s, st.get("turn", 0.0))


SS.HAIR.update({"nora": (_nora_back, _nora_front), "ben": (_ben_back, _ben_front), "grandpa": (_gpa_back, _gpa_front)})


# ----------------------------------------------------------------- bodies
def _torso_nora(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    if st.get("outfit") == "coat":
        _body(cv, c, s, P, dx, by, bot, sw * 1.08)
        for sd in (-1, 1):
            cv.drawPath(poly([_P(c, s, sd * 30 + dx, 94 + by), _P(c, s, sd * 76 + dx, 124), _P(c, s, sd * 24 + dx, 260)]),
                        fill(P["top_hi"]))
        cv.drawPath(rrect(*_P(c, s, -60 + dx, 62 + by), 120 * s, 56 * s, 26 * s), fill("#e8d8b8"))
        return
    body = K._torso_shape(c, s, dx, by, bot, sw=sw * 1.1)
    cv.drawPath(body, fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["top_hi"], P["top"],
                                                                                      P["top_sh"]])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for cx in (-62, 0, 62):           # the cables
        for k in range(9):
            y = 150 + 34 * k
            for sd in (-1, 1):
                p = skia.Path()
                p.moveTo(*_P(c, s, cx + dx - sd * 12, y))
                p.cubicTo(*_P(c, s, cx + dx - sd * 12, y + 14), *_P(c, s, cx + dx + sd * 12, y + 20),
                          *_P(c, s, cx + dx + sd * 12, y + 34))
                cv.drawPath(p, stroke(P["top_sh"], 4.2 * s, a=0.55))
        for sd in (-1, 1):
            cv.drawLine(*_P(c, s, cx + dx + sd * 22, 140), *_P(c, s, cx + dx + sd * 22, bot),
                        stroke(P["top_sh"], 1.6 * s, a=0.4))
    for k in range(10):               # the purl texture
        for q in range(-5, 6):
            cv.drawCircle(*_P(c, s, q * 31 + 15 + dx, 160 + 30 * k), 1.6 * s, fill(P["top_sh"], 0.3))
    cv.restore()
    # the slouchy crew neck, a little off one shoulder
    cv.drawPath(ellipse(*_P(c, s, dx - 4, 100 + by), 58 * s, 20 * s), fill(P["top_sh"]))
    cv.drawPath(ellipse(*_P(c, s, dx - 4, 96 + by), 46 * s, 12 * s), fill(P["skin_sh"]))
    for k in range(12):
        ang = math.pi * (0.05 + 0.9 * k / 11)
        x0 = dx - 4 - 52 * math.cos(ang)
        y0 = 100 + by + 16 * math.sin(ang)
        cv.drawLine(*_P(c, s, x0, y0), *_P(c, s, x0 * 1.05, y0 + 10), stroke(P["top"], 2.2 * s, a=0.6))


def _torso_ben(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    _body(cv, c, s, P, dx, by, bot, sw * 1.06)
    cv.drawPath(poly([_P(c, s, -34 + dx, 92 + by), _P(c, s, 34 + dx, 92 + by), _P(c, s, 22 + dx, 240),
                      _P(c, s, -22 + dx, 240)]), fill("#3a3a44"))     # a grey jumper under it
    for sd in (-1, 1):                # the wide lapels
        cv.drawPath(poly([_P(c, s, sd * 34 + dx, 92 + by), _P(c, s, sd * 92 + dx, 118), _P(c, s, sd * 70 + dx, 170),
                          _P(c, s, sd * 82 + dx, 182), _P(c, s, sd * 20 + dx, 290)]), fill(P["top_hi"]))
        cv.drawLine(*_P(c, s, sd * 34 + dx, 94 + by), *_P(c, s, sd * 20 + dx, 290), stroke(P["top_sh"], 2.4 * s))
    for r in range(3):                # double-breasted buttons
        for sd in (-1, 1):
            cv.drawCircle(*_P(c, s, sd * 44 + dx, 320 + 46 * r), 7 * s, fill("#12182a"))
            cv.drawCircle(*_P(c, s, sd * 44 + dx - 2, 318 + 46 * r), 2.4 * s, fill("#5a6a90", 0.8))
    # the red scarf, wrapped, one end down his front
    sc, sc_sh = P["scarf"], P["scarf_sh"]
    end_ = poly([_P(c, s, -40 + dx, 100), _P(c, s, -6 + dx, 104), _P(c, s, -14 + dx, 300), _P(c, s, -50 + dx, 296)])
    cv.drawPath(end_, fill(sc, shader=lin(_P(c, s, 0, 100), _P(c, s, 0, 300), [sc, sc_sh])))
    for k in range(5):
        cv.drawLine(*_P(c, s, -48 + 7 * k + dx, 296), *_P(c, s, -49 + 7 * k + dx, 314), stroke(sc, 3 * s))
    cv.drawPath(rrect(*_P(c, s, -64 + dx, 60 + by), 128 * s, 56 * s, 26 * s), fill(sc))
    cv.drawPath(rrect(*_P(c, s, -58 + dx, 66 + by), 116 * s, 16 * s, 8 * s), fill(shade(sc, 1.12), 0.6))
    for k in range(9):
        cv.drawLine(*_P(c, s, -52 + 13 * k + dx, 64 + by), *_P(c, s, -50 + 13 * k + dx, 112 + by),
                    stroke(sc_sh, 1.4 * s, a=0.5))
    if st.get("snow", 0.0) > 0:       # snow on his shoulders
        for i in range(22):
            sd = -1 if i % 2 else 1
            x = sd * (60 + 70 * hash01(i, 191)) * sw + dx
            y = 126 + 30 * hash01(i, 192) + (abs(x) - 60) * 0.15
            cv.drawCircle(*_P(c, s, x, y), (2.4 + 2.6 * hash01(i, 193)) * s, fill("#ffffff", 0.9 * st["snow"]))


def _torso_gpa(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    _body(cv, c, s, P, dx, by, bot, sw)
    shirt = poly([_P(c, s, -40 + dx, 92 + by), _P(c, s, 40 + dx, 92 + by), _P(c, s, 6 + dx, 260),
                  _P(c, s, -6 + dx, 260)])
    cv.drawPath(shirt, fill(P["shirt"]))
    for sd in (-1, 1):                # collar points
        cv.drawPath(poly([_P(c, s, sd * 2 + dx, 104 + by), _P(c, s, sd * 42 + dx, 88 + by), _P(c, s, sd * 30 + dx, 132)]),
                    fill(P["shirt_sh"]))
        cv.drawLine(*_P(c, s, sd * 40 + dx, 92 + by), *_P(c, s, sd * 8 + dx, bot), stroke(P["top_sh"], 5 * s))
    for k in range(4):
        cv.drawCircle(*_P(c, s, -16 + dx, 290 + 44 * k), 5 * s, fill("#4a3018"))
    cv.drawPath(rrect(*_P(c, s, 50 + dx, 200), 46 * s, 50 * s, 4 * s), stroke(P["top_sh"], 2.2 * s))
    cv.drawLine(*_P(c, s, 64 + dx, 190), *_P(c, s, 64 + dx, 214), stroke("#2a4a8a", 4 * s))


SS.TORSO.update({"nora": _torso_nora, "ben": _torso_ben, "grandpa": _torso_gpa})


# ----------------------------------------------------------------- props
def cocoa(cv, x, y, s, col="#c8343c", steam=1.0, t=0.0, a=1.0, rot=0.0, pattern="flake", marsh=True, seed=0):
    """a mug of hot chocolate, (x, y) = the bottom centre: marshmallows, steam"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(ellipse(4, 2, 70, 12), fill("#000", 0.25 * a, blur=6))
        hd = skia.Path()
        hd.addCircle(62, -70, 30)
        cv.drawPath(hd, stroke(shade(col, 0.78), 16, a=a))
        body = rrect(-60, -136, 120, 136, 18)
        cv.drawPath(body, fill(col, a, shader=lin((-60, 0), (60, 0), [shade(col, 1.15), col, shade(col, 0.78)],
                                                  [0, 0.45, 1])))
        if pattern == "flake":
            for k in range(3):
                with Xf(cv, -4, -72, rot=k * 60):
                    cv.drawLine(0, -26, 0, 26, stroke("#ffffff", 5, a=0.9 * a))
                    for e in (-1, 1):
                        cv.drawLine(0, e * 16, 8, e * 24, stroke("#ffffff", 3, a=0.9 * a))
                        cv.drawLine(0, e * 16, -8, e * 24, stroke("#ffffff", 3, a=0.9 * a))
        elif pattern == "stripes":
            cv.save()
            cv.clipPath(body, doAntiAlias=True)
            for k in range(5):
                cv.drawRect(skia.Rect.MakeLTRB(-70, -120 + 26 * k, 70, -110 + 26 * k), fill("#c8343c", 0.9 * a))
            cv.restore()
        cv.drawPath(ellipse(0, -136, 60, 13), fill(shade(col, 0.85), a))
        cv.drawPath(ellipse(0, -134, 52, 9), fill("#6a3a22", a))
        if marsh:
            for k in range(6):
                mx = -34 + 14 * k + 6 * hash01(seed, k)
                my = -138 + 4 * hash01(seed, k, 2)
                with Xf(cv, mx, my, rot=40 * hash01(seed, k, 3) - 20):
                    cv.drawPath(rrect(-9, -7, 18, 14, 5), fill("#fbf6ee", a))
                    cv.drawPath(rrect(-9, -7, 18, 5, 3), fill("#ffffff", a))
        if steam > 0:
            for k in range(3):
                ph = (t * 0.45 + k / 3) % 1.0
                sp = skia.Path()
                x0 = -24 + 24 * k
                sp.moveTo(x0, -150 - 10 * ph)
                for j in range(1, 5):
                    sp.lineTo(x0 + 10 * math.sin(t * 2.2 + j * 1.3 + k), -150 - 10 * ph - 26 * j)
                cv.drawPath(sp, stroke("#ffffff", 8, a=0.35 * steam * a * math.sin(math.pi * ph), blur=3))


def notepad(cv, x, y, s, rot=0.0, rows=(), a=1.0, ink=INK, title=None, w=800, h=940):
    """a spiral notepad; rows = [[(code, letter, code_k, letter_k), ...], ...]
    each row is a word: its letters' dots and dashes (drawn stroke by stroke as
    code_k goes 0..1) and the letter under each, written in as letter_k goes"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-w / 2 + 6, -h / 2 + 10, w, h, 10), fill("#000", 0.3 * a, blur=12))
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 10), fill("#fbf6e6", a))
        for k in range(15):
            yy = -h / 2 + 120 + 56 * k
            if yy > h / 2 - 20:
                break
            cv.drawLine(-w / 2 + 10, yy, w / 2 - 10, yy, stroke("#9ab8e0", 2, a=0.6 * a))
        cv.drawLine(-w / 2 + 70, -h / 2 + 60, -w / 2 + 70, h / 2 - 6, stroke("#e88a8a", 2, a=0.7 * a))
        for k in range(14):           # the spiral
            xx = -w / 2 + 40 + (w - 80) * k / 13
            cv.drawCircle(xx, -h / 2 + 26, 9, fill("#2a2a30", a))
            cv.drawPath(rrect(xx - 4, -h / 2 - 8, 8, 40, 4), fill("#9a9aa4", a))
        if title:
            text(cv, title, -w / 2 + 96, -h / 2 + 100, CAVEAT, 48, ink, a=a * 0.8, align="left")
        DOT, DASH, GAP, LGAP = 13.0, 40.0, 10.0, 30.0
        row_y0 = -h / 2 + 210
        for r, row in enumerate(rows):
            widths = []
            for code, letter, ck, lk in row:
                widths.append(sum(DOT if e == "." else DASH for e in code) + GAP * (len(code) - 1))
            total = sum(widths) + LGAP * (len(row) - 1)
            xx = -total / 2 + 20
            yy = row_y0 + 200 * r
            for (code, letter, ck, lk), wd in zip(row, widths):
                n = len(code)
                shown = ck * n
                ex = xx
                for j, e in enumerate(code):
                    u = clamp(shown - j)
                    if u <= 0:
                        break
                    if e == ".":
                        cv.drawCircle(ex + DOT / 2, yy, 7.5 * min(1.0, u * 1.5), fill(ink, a))
                        ex += DOT + GAP
                    else:
                        cv.drawLine(ex + 2, yy + 1, ex + 2 + (DASH - 4) * u, yy - 1, stroke(ink, 9, a=a))
                        ex += DASH + GAP
                if lk > 0:
                    k_ = ease_out(clamp(lk * 1.4))
                    with Xf(cv, xx + wd / 2, yy + 92, s=lerp(1.5, 1.0, k_)):
                        text(cv, letter, 0, 0, CAVEAT, 76, "#b8343a", a=a * clamp(lk * 2.5))
                xx += wd + LGAP


def alarm_clock(cv, x, y, s, txt="9:59", a=1.0, pm=True, glow=1.0):
    """a black bedside clock, red digits"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-196, -98, 392, 200, 30), fill("#000", 0.4 * a, blur=14))
        cv.drawPath(rrect(-190, -100, 380, 196, 28), fill("#1c1c22", a))
        cv.drawPath(rrect(-170, -80, 340, 140, 14), fill("#0a0606", a))
        text(cv, "8:88", 6, 40, MONO, 120, "#3a0c0c", a=0.6 * a)
        text(cv, txt, 6, 40, MONO, 120, "#ff3a2a", a=a)
        if glow > 0:
            cv.save()
            text(cv, txt, 6, 40, MONO, 120, "#ff3a2a", a=0.25 * a * glow)
            cv.restore()
            cv.drawPath(rrect(-150, -60, 300, 100, 20), fill("#ff3a2a", 0.08 * a * glow, blur=30))
        if pm:
            cv.drawCircle(-150, 40, 6, fill("#ff3a2a", a))
            text(cv, "PM", -150, 66, F_BOLD, 18, "#ff6a5a", a=0.8 * a)
        cv.drawPath(rrect(-150, 96, 60, 14, 4), fill("#1c1c22", a))
        cv.drawPath(rrect(90, 96, 60, 14, 4), fill("#1c1c22", a))


def telegraph_key(cv, x, y, s, press=0.0, a=1.0, rot=0.0):
    """a straight key: a wooden base, the brass lever, the black knob; (x, y) = base centre"""
    p = clamp(press)
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(ellipse(0, 30, 200, 24), fill("#000", 0.3 * a, blur=10))
        cv.drawPath(rrect(-190, -30, 380, 60, 12), fill("#7a4a2a", a, shader=lin((0, -30), (0, 30),
                                                                                 ["#9a6238", "#6a3e22"])))
        cv.drawPath(rrect(-190, -30, 380, 10, 6), fill("#b07a48", 0.6 * a))
        for bx in (-150, 150):
            cv.drawCircle(bx, -4, 8, fill(GOLD, a))
        cv.drawPath(rrect(-150, -66, 50, 40, 6), fill("#b8902e", a))      # the pivot block
        tip_y = -86 + 18 * p
        lever = poly([(-130, -78), (120, tip_y - 6), (120, tip_y + 8), (-130, -62)])
        cv.drawPath(lever, fill("#d8a83a", a, shader=lin((0, -80), (0, -60), [GOLD_HI, "#b8902e"])))
        cv.drawCircle(-125, -70, 10, fill("#8a6a1e", a))
        cv.drawLine(30, -40, 30 + 0, tip_y + 30 * 0.6, stroke("#8a8a90", 5, a=a))   # the spring
        cv.drawPath(rrect(16, -40, 28, 12, 4), fill("#b8902e", a))
        cv.drawPath(ellipse(130, tip_y - 18, 46, 22), fill("#1a1a1e", a))
        cv.drawPath(ellipse(130, tip_y - 30, 46, 18), fill("#2a2a30", a))
        cv.drawPath(ellipse(118, tip_y - 34, 18, 6), fill("#ffffff", 0.3 * a))
        if p > 0.5:                   # the contact sparks a little
            cv.drawCircle(120, -36, 10, fill("#fff2a0", 0.7 * a * p, blur=6))


def radio(cv, x, y, s, t=0.0, on=1.0, signal=0.0, a=1.0):
    """an old ham radio: dials, a glowing meter whose needle jumps on signal"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-236, -150, 472, 300, 16), fill("#000", 0.35 * a, blur=14))
        cv.drawPath(rrect(-230, -156, 460, 300, 16), fill("#4a4c42", a, shader=lin((0, -156), (0, 144),
                                                                                   ["#5a5c50", "#3a3c34"])))
        cv.drawPath(rrect(-214, -140, 428, 268, 10), fill("#2e302a", a))
        # the meter
        cv.drawPath(rrect(-190, -120, 170, 110, 8), fill("#f2d890", a * (0.5 + 0.5 * on)))
        cv.drawPath(rrect(-190, -120, 170, 110, 8), fill("#ffcc66", 0.4 * a * on, blur=16))
        for k in range(9):
            ang = math.radians(-60 + 120 * k / 8)
            cv.drawLine(-105 + 70 * math.sin(ang), -30 - 70 * math.cos(ang), -105 + 80 * math.sin(ang),
                        -30 - 80 * math.cos(ang), stroke("#3a2a1a", 2, a=a))
        ang = math.radians(-50 + 90 * clamp(signal) + 4 * math.sin(t * 7))
        cv.drawLine(-105, -24, -105 + 82 * math.sin(ang), -24 - 82 * math.cos(ang), stroke("#c8343c", 3, a=a))
        # the big tuning dial
        cv.drawCircle(90, -50, 72, fill("#1a1a1e", a))
        cv.drawCircle(90, -50, 62, fill("#e8dcc0", a * (0.6 + 0.4 * on)))
        for k in range(24):
            ang = 2 * math.pi * k / 24
            cv.drawLine(90 + 50 * math.cos(ang), -50 + 50 * math.sin(ang), 90 + 60 * math.cos(ang),
                        -50 + 60 * math.sin(ang), stroke("#3a2a1a", 2, a=a))
        cv.drawLine(90, -50, 90 + 54 * math.cos(-1.1), -50 + 54 * math.sin(-1.1), stroke("#c8343c", 3, a=a))
        for kx, kr in ((-150, 26), (-70, 20), (10, 20), (160, 30)):
            cv.drawCircle(kx, 80, kr, fill("#1a1a1e", a))
            cv.drawCircle(kx - kr * 0.3, 80 - kr * 0.3, kr * 0.3, fill("#5a5a60", a))
        cv.drawCircle(200, -122, 7, fill("#ff8a3a", a * on))
        cv.drawCircle(200, -122, 18, fill("#ff8a3a", 0.5 * a * on, blur=8))
        text(cv, "HAM-7", -150, 132, F_BOLD, 18, "#c8c0a0", a=0.7 * a)


def big_lamp(cv, x, y, s, on=1.0, a=1.0, flip=False, beam=1.0):
    """a desk lamp: (x, y) = the base centre; returns the base button's position"""
    sx = -1 if flip else 1
    with Xf(cv, x, y, s=s, sx=sx, sy=1.0):
        cv.drawPath(ellipse(0, 6, 120, 24), fill("#000", 0.3 * a, blur=10))
        cv.drawPath(ellipse(0, -10, 110, 30), fill("#2c4a58", a))
        cv.drawPath(ellipse(0, -18, 104, 24), fill("#3c6070", a))
        cv.drawPath(ellipse(-20, -24, 50, 8), fill("#ffffff", 0.2 * a))
        cv.drawCircle(56, -20, 13, fill("#c8c4b8", a))          # the click button
        cv.drawCircle(56, -22, 9, fill("#f2eee2", a))
        arm = skia.Path()
        arm.moveTo(-10, -30)
        arm.lineTo(-60, -280)
        arm.lineTo(90, -420)
        cv.drawPath(arm, stroke("#2c4a58", 14, a=a))
        for jx, jy in ((-10, -30), (-60, -280), (90, -420)):
            cv.drawCircle(jx, jy, 12, fill("#1e3440", a))
        with Xf(cv, 90, -420, rot=50):
            if on > 0 and beam > 0:   # the beam
                bp = poly([(-60, 70), (60, 70), (300, 900), (-300, 900)])
                cv.drawPath(bp, fill("#fff2c0", 0.12 * on * beam * a, shader=lin((0, 70), (0, 900),
                                                                                 [("#fff2c0"), ("#fff2c0")]),
                                     blur=30))
            shade_ = poly([(-36, -30), (36, -30), (90, 80), (-90, 80)])
            cv.drawPath(shade_, fill("#3c6070", a, shader=lin((-90, 0), (90, 0), ["#4c7484", "#2c4a58"])))
            cv.drawPath(ellipse(0, 80, 90, 18), fill(mix("#3a3a30", "#fff6d0", on), a))
            if on > 0:
                cv.drawCircle(0, 74, 46, fill("#fff6d0", 0.9 * on * a))
                cv.drawCircle(0, 90, 160, fill("#ffe8a0", 0.5 * on * a, blur=60))
    return (x + sx * 56 * s, y - 22 * s)


def morse_chart(cv, x, y, s, rot=0.0, a=1.0, notes=1.0, t=0.0):
    """a printed MORSE CODE chart, taped up, with his pencilled practice on it"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-300, -400, 600, 800, 6), fill("#000", 0.25 * a, blur=10))
        cv.drawPath(rrect(-300, -406, 600, 800, 6), fill("#f6f4ee", a))
        text(cv, "MORSE CODE", 0, -330, F_XBOLD, 56, "#1c2a48", a=a)
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        for i, ch in enumerate(letters):
            col, row = i // 13, i % 13
            lx = -250 + 280 * col
            ly = -260 + 34 * row
            text(cv, ch, lx, ly, F_XBOLD, 26, "#1c2a48", a=a, align="left")
            ex = lx + 40
            for e in MORSE[ch]:
                if e == ".":
                    cv.drawCircle(ex + 5, ly - 9, 5, fill("#1c2a48", a))
                    ex += 18
                else:
                    cv.drawPath(rrect(ex, ly - 13, 26, 8, 3), fill("#1c2a48", a))
                    ex += 34
        if notes > 0:                 # his practice, in pencil
            na = a * notes
            text(cv, "ARE YOU LONELY TOO?", 0, 236, HAND_BEN, 42, PENCIL, a=na)
            xx = -250
            for k, ch in enumerate("AREYOU"):
                ex = xx
                for e in MORSE[ch]:
                    if e == ".":
                        cv.drawCircle(ex + 5, 290, 5, fill(PENCIL, na))
                        ex += 16
                    else:
                        cv.drawLine(ex, 290, ex + 22, 290, stroke(PENCIL, 5, a=na))
                        ex += 30
                xx = ex + 14
            cv.drawLine(-240, 336, 40, 330, stroke(PENCIL, 3, a=na * 0.8))
            text(cv, "practice!!", 150, 350, HAND_BEN, 36, PENCIL, a=na * 0.9)
            cv.drawCircle(-160, 344, 30, stroke("#c8343c", 3, a=na * 0.8))
        for tx, ty, tr in ((-270, -400, -20), (270, -400, 18), (-270, 380, 15), (270, 380, -12)):
            with Xf(cv, tx, ty, rot=tr):
                cv.drawRect(skia.Rect.MakeLTRB(-50, -16, 50, 16), fill("#f6f0d0", 0.75 * a))


def morse_book(cv, x, y, s, rot=0.0, a=1.0):
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-236, -316, 480, 640, 10), fill("#000", 0.3 * a, blur=12))
        cv.drawPath(rrect(-240, -320, 480, 640, 10), fill("#24508a", a))
        cv.drawRect(skia.Rect.MakeLTRB(-240, -320, -200, 320), fill("#1a3a66", a))
        text(cv, "MORSE", 20, -160, F_XBOLD, 96, "#ffe066", a=a)
        text(cv, "CODE", 20, -66, F_XBOLD, 96, "#ffe066", a=a)
        text(cv, "for absolute beginners", 20, 0, F_BOLD, 30, "#e8eef8", a=a)
        xx = -150
        for e in "-.-- . ...":
            if e == " ":
                xx += 30
                continue
            if e == ".":
                cv.drawCircle(xx + 10, 120, 13, fill("#ffffff", a))
                xx += 44
            else:
                cv.drawPath(rrect(xx, 108, 60, 24, 12), fill("#ffffff", a))
                xx += 84
        for k, col in enumerate(("#ffcf4a", "#ff7a8a", "#7ad08a")):     # sticky tabs
            cv.drawRect(skia.Rect.MakeLTRB(230, -240 + 120 * k, 270, -190 + 120 * k), fill(col, a))


def carton(cv, x, y, w, h, label="", a=1.0, seed=0, tape=True):
    """a moving box: (x, y) = the bottom centre"""
    col = mix("#c89a64", "#b88a56", hash01(seed, 1))
    cv.drawPath(ellipse(x, y + 4, w * 0.55, 14), fill("#000", 0.25 * a, blur=8))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y - h, x + w / 2, y), fill(col, a))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y - h, x + w / 2, y - h + 14), fill(shade(col, 0.85), a))
    if tape:
        cv.drawRect(skia.Rect.MakeLTRB(x - 16, y - h, x + 16, y - h * 0.6), fill("#d8c08a", 0.9 * a))
    if label:
        text(cv, label, x + 10, y - h * 0.38, CAVEAT, min(52, h * 0.3), "#3a2a1a", a=0.85 * a)


def photo_frame(cv, x, y, s, a=1.0, rot=0.0):
    """grandpa and her at eight, at the radio, in sepia"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-74, -94, 148, 188, 6), fill("#000", 0.3 * a, blur=6))
        cv.drawPath(rrect(-74, -96, 148, 188, 6), fill("#6a4a2a", a))
        cv.drawRect(skia.Rect.MakeLTRB(-58, -80, 58, 76), fill("#d8c49a", a))
        cv.drawCircle(14, -20, 22, fill("#a88a62", a))
        cv.drawPath(rrect(-16, 4, 60, 72, 20), fill("#8a6a44", a))
        cv.drawCircle(-30, 10, 15, fill("#a87a52", a))
        cv.drawPath(rrect(-46, 24, 32, 52, 12), fill("#9a7a54", a))
        cv.drawPath(rrect(-58, 56, 116, 20, 2), fill("#6a5236", a))


def mini_tree(cv, x, base, s, t=0.0, lights=1.0, a=1.0):
    SS.xmas_tree(cv, x, base, s, t=t, lights=lights, star_glow=0.6 * lights, a=a)


# ----------------------------------------------------------------- the string of lights
def _polyline_len(pts):
    return [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]


def _sag_pts(pts, sag, n=10):
    """a wire hung between consecutive anchors: each span drooping by sag"""
    out = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for j in range(1, n + 1):
            u = j / n
            out.append((lerp(x0, x1, u), lerp(y0, y1, u) + 4 * sag * u * (1 - u)))
    return out


def bulb_string(cv, anchors, t, lev=1.0, n=14, cols=BULBS, size=1.0, a=1.0, sag=16, tw=0.0, seed=0, glow=1.0,
                wire="#1c2a1e", phase=0):
    """a string of C9 bulbs along anchors (a drooping wire). lev = 0..1 for
    all of them, or a function i -> level; tw > 0 twinkles them at random"""
    pts = _sag_pts(anchors, sag)
    segs = _polyline_len(pts)
    total = sum(segs)
    wp = skia.Path()
    wp.moveTo(*pts[0])
    for q in pts[1:]:
        wp.lineTo(*q)
    cv.drawPath(wp, stroke(wire, 3 * size, a=a))
    halos = []
    for i in range(n):
        d = total * (i + 0.5) / n
        j = 0
        while j < len(segs) - 1 and d > segs[j]:
            d -= segs[j]
            j += 1
        u = d / max(1e-6, segs[j])
        bx, by_ = lerp(pts[j][0], pts[j + 1][0], u), lerp(pts[j][1], pts[j + 1][1], u)
        dxs, dys = pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]
        ang = math.degrees(math.atan2(dys, dxs)) + 90 + 18 * math.sin(i * 2.1 + seed)
        col = cols[(i + phase) % len(cols)]
        v = lev(i) if callable(lev) else lev
        if tw > 0:
            twv = 0.5 + 0.5 * math.sin(t * (2.2 + 2.4 * hash01(seed, i)) + 6.28 * hash01(seed, i, 2))
            v = lerp(v, twv ** 1.5, tw)
        v = clamp(v)
        with Xf(cv, bx, by_, rot=ang, s=size):
            cv.drawPath(rrect(-5, -4, 10, 12, 2), fill("#2a5a32", a))
            bulb = skia.Path()
            bulb.moveTo(-7, 6)
            bulb.cubicTo(-14, 18, -10, 34, 0, 40)
            bulb.cubicTo(10, 34, 14, 18, 7, 6)
            bulb.close()
            cv.drawPath(bulb, fill(mix(shade(col, 0.32), col, v), a))
            if v > 0.05:
                cv.drawPath(ellipse(0, 24, 5, 10), fill(mix(col, "#ffffff", 0.7), a * v))
            cv.drawPath(ellipse(-4, 16, 2.2, 6), fill("#ffffff", a * (0.35 + 0.4 * v)))
        if v > 0.02 and glow > 0:
            ra = math.radians(ang)
            halos.append((bx - 24 * size * math.sin(ra), by_ + 24 * size * math.cos(ra), col, v))
    for hx, hy, col, v in halos:
        cv.drawCircle(hx, hy, 46 * size, fill(col, 0.45 * v * a * glow, blur=16 * size))
        cv.drawCircle(hx, hy, 15 * size, fill(col, 0.5 * v * a * glow, blur=5 * size))


def window_string(cv, x0, y0, x1, y1, t, lev=1.0, n=26, size=1.0, a=1.0, tw=0.0, seed=0, glow=1.0, sides=True):
    """the classic: along the top of a window frame and down both sides"""
    if sides:
        anchors = [(x0 + 10, y1 - 30), (x0 + 6, y0 + (y1 - y0) * 0.45), (x0 + 6, y0 + 8), (x0 + (x1 - x0) / 3, y0 + 6),
                   (x0 + 2 * (x1 - x0) / 3, y0 + 6), (x1 - 6, y0 + 8), (x1 - 6, y0 + (y1 - y0) * 0.45),
                   (x1 - 10, y1 - 30)]
    else:
        anchors = [(x0 + 6, y0 + 8), (x0 + (x1 - x0) / 3, y0 + 6), (x0 + 2 * (x1 - x0) / 3, y0 + 6), (x1 - 6, y0 + 8)]
    bulb_string(cv, anchors, t, lev, n=n, size=size, a=a, sag=10 * size, tw=tw, seed=seed, glow=glow)


# ----------------------------------------------------------------- new arm poses
_orig_arms = SS._arms
MY_POSES = ("cocoa", "cocoa2", "write", "carton", "lamp", "tap")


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
        cv.drawPath(p, stroke(sl_sh, 52 * s, cap="round"))
        cv.drawPath(p, stroke(sl, 44 * s, cap="round"))

    if arms == "cocoa":                # a mug at her chest in both hands
        my = lerp(430, 310, k)
        sleeve(L, (-150 * sw + dx, 340), (-70 + dx, my - 10))
        sleeve(Rr, (150 * sw + dx, 340), (70 + dx, my - 10))
        cocoa(cv, *_P(c, s, dx - 6, my + 44), s * 0.62, col=st.get("mug_col", "#f2ece0"), steam=st.get("steam", 1.0),
              t=t, pattern=st.get("mug_pat", "stripes"), seed=3)
        hand_at((-72 + dx, my - 6), 76, open_k=0.4)
        hand_at((72 + dx, my - 6), -76, flip=True, open_k=0.4)
        return
    if arms == "cocoa2":               # a mug in each hand (offer: the one on screen left comes forward)
        my = lerp(440, 300, k)
        off = ease_io(clamp(st.get("offer", 0.0)))
        lx, ly, ls = lerp(-110, -50, off), lerp(my, my - 30, off), lerp(0.6, 0.8, off)
        rx = 110
        sleeve(Rr, (150 * sw + dx, 340), (rx + 44 + dx, my + 20))
        cocoa(cv, *_P(c, s, rx + dx, my + 70), s * 0.6, col="#f2ece0", pattern="stripes", t=t + 0.6, seed=5)
        hand_at((rx + 42 + dx, my + 20), -80, flip=True, open_k=0.45)
        hw = 60 * ls
        sleeve(L, (-150 * sw + dx, 340), (lx - hw - 6 + dx, ly + 20))
        cocoa(cv, *_P(c, s, lx + dx, ly + 70 * ls / 0.6), s * ls, col="#c8343c", pattern="flake", t=t, seed=7)
        hand_at((lx - hw - 2 + dx, ly + 20), 80, open_k=0.45)
        return
    if arms == "write":                # a notepad in one hand, writing with the other
        pad = (dx - 40, lerp(430, 300, k))
        sleeve(L, (-150 * sw + dx, 340), (pad[0] - 70, pad[1] + 40))
        with Xf(cv, *_P(c, s, *pad), rot=-12, s=s * 0.32):
            cv.drawPath(rrect(-150, -180, 300, 360, 10), fill("#fbf6e6"))
            for q in range(5):
                cv.drawLine(-130, -100 + 50 * q, 130, -100 + 50 * q, stroke("#9ab8e0", 3, a=0.7))
            cv.drawPath(rrect(-150, -190, 300, 24, 6), fill("#2a2a30"))
        hand_at((pad[0] - 80, pad[1] + 40), 60, open_k=0.4)
        wig = 6 * math.sin(t * 14) * st.get("scribble", 1.0)
        hd = (dx + 40 + wig, pad[1] + 20 + 3 * math.sin(t * 9))
        sleeve(Rr, (150 * sw + dx, 340), (hd[0] + 30, hd[1] + 40))
        cv.drawLine(*_P(c, s, hd[0] - 14, hd[1] - 8), *_P(c, s, hd[0] - 54, hd[1] - 2), stroke("#2a4a8a", 7 * s))
        hand_at(hd, -60, flip=True, open_k=0.15)
        return
    if arms == "carton":               # a moving box at her chest
        by_ = lerp(520, 420, k)
        sleeve(L, (-150 * sw + dx, 340), (-150 + dx, by_ - 100))
        sleeve(Rr, (150 * sw + dx, 340), (150 + dx, by_ - 100))
        carton(cv, *_P(c, s, dx, by_ + 30), 330 * s, 230 * s, st.get("carton_label", "BOOKS"), seed=2)
        hand_at((-158 + dx, by_ - 96), 100, open_k=0.5)
        hand_at((158 + dx, by_ - 96), -100, flip=True, open_k=0.5)
        return
    if arms == "lamp":                 # carrying the desk lamp
        ly = lerp(520, 420, k)
        sleeve(L, (-150 * sw + dx, 340), (-60 + dx, ly - 10))
        sleeve(Rr, (150 * sw + dx, 340), (40 + dx, ly - 150))
        big_lamp(cv, *_P(c, s, dx - 30, ly), s * 0.42, on=st.get("lamp_on", 0.0), beam=0.0)
        hand_at((-64 + dx, ly - 16), 80, open_k=0.5)
        hand_at((36 + dx, ly - 150), -40, flip=True, open_k=0.2)
        return
    if arms == "tap":                  # grandpa at the key: one hand on the knob
        press = clamp(st.get("press", 0.0))
        sleeve(L, (-150 * sw + dx, 330), (-120 + dx, 420))
        hand_at((-120 + dx, 420), 150, open_k=0.5)
        hd = (130 + dx, 404 + 10 * press)
        sleeve(Rr, (150 * sw + dx, 330), (hd[0] + 10, hd[1] + 20))
        hand_at(hd, -150, flip=True, open_k=0.2)
        out["key_hand"] = _P(c, s, *hd)
        return


SS._arms = _arms


def person(cv, x, y, s, st):
    return SS.person(cv, x, y, s, st)


def arms_only(cv, x, y, s, st):
    """just the arms of person() (to draw them again over a desk)"""
    who = st.get("who", "nora")
    P = SS.pal(who, st.get("outfit"), st.get("pal_over"))
    t = st.get("t", 0.0)
    dx = st.get("turn", 0.0) * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    out = {}
    _arms(cv, (x, y + st.get("bounce", 0.0)), s, P, dict(st, who=who, pal=P), who, dx, by, out)
    return out


def kid(cv, x, y, s, st):
    """Nora at eight: the kid rig of The Time Capsule, auburn plaits"""
    return TC.person(cv, x, y, s, dict(st, who="ivy", age=10, pal_over=dict(KID_OVER, **st.get("pal_over", {}))))


def nora_back(cv, x, y, s, st):
    """Nora from behind (at the window): the sweater, the long waves; arms 'down' | 'reach'"""
    P = SS.pal("nora", st.get("outfit"))
    t = st.get("t", 0.0)
    c = (x, y)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    bot = st.get("bot", 440)
    if st.get("legs"):
        N._legs_n(cv, c, s, P, "stand", 0.0, 0.0)
    body = K._torso_shape(c, s, 0, by, bot, sw=1.1)
    cv.drawPath(body, fill(P["top"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [P["top"], P["top_sh"]])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for cx in (-62, 0, 62):
        for kk in range(9):
            yy = 150 + 34 * kk
            for sd in (-1, 1):
                p = skia.Path()
                p.moveTo(*_P(c, s, cx - sd * 12, yy))
                p.cubicTo(*_P(c, s, cx - sd * 12, yy + 14), *_P(c, s, cx + sd * 12, yy + 20), *_P(c, s, cx + sd * 12, yy + 34))
                cv.drawPath(p, stroke(P["top_sh"], 4 * s, a=0.45))
    cv.restore()
    reach = ease_io(clamp(st.get("reach", 0.0)))
    for q in (-1, 1):
        a_ = skia.Path()
        a_.moveTo(*_P(c, s, q * 104, 150 + by))
        if q > 0 and reach > 0:
            rx_, ry_ = st.get("reach_xy", (230, 110))
            a_.lineTo(*_P(c, s, lerp(144, (104 + rx_) / 2 + 30, reach), lerp(300, (150 + ry_) / 2 + 20, reach)))
            a_.lineTo(*_P(c, s, lerp(132, rx_, reach), lerp(430, ry_ + 10, reach)))
            hx, hy = lerp(132, rx_, reach), lerp(452, ry_, reach)
        else:
            a_.lineTo(*_P(c, s, q * 144, 300))
            a_.lineTo(*_P(c, s, q * 132, 430))
            hx, hy = q * 132, 452
        cv.drawPath(a_, stroke(P["top_sh"], 56 * s))
        cv.drawPath(a_, stroke(P["top"], 48 * s))
        cv.drawPath(ellipse(*_P(c, s, hx, hy), 22 * s, 28 * s), fill(P["skin_sh"]))
    cv.drawPath(rrect(*_P(c, s, -18, 30), 36 * s, 60 * s, 14 * s), fill(P["skin_sh"]))
    hp = _hair_fill(c, s, P, -110, 260)
    sw_ = math.sin(t * 1.4) * 3
    hair = [(-66, -40), (-78, 30), (-92 + sw_, 140), (-88 + sw_, 236), (-54, 272), (0, 262), (54, 272),
            (88 + sw_, 236), (92 + sw_, 140), (78, 30), (66, -40), (44, -96), (0, -112), (-44, -96)]
    cv.drawPath(spline([_P(c, s, px, py) for px, py in hair], tension=0.4), hp)
    for i in range(9):
        x0 = -70 + 17.5 * i
        p = skia.Path()
        p.moveTo(*_P(c, s, x0 * 0.6, -90))
        for j in range(1, 6):
            p.lineTo(*_P(c, s, x0 * (0.6 + 0.1 * j) + 6 * math.sin(j * 1.7 + i), -90 + 70 * j))
        cv.drawPath(p, stroke(P["hair_sh"], 2.2 * s, a=0.4))
    cv.drawPath(ellipse(*_P(c, s, -20, -70), 30 * s, 12 * s), fill(P["hair_hi"], 0.35, blur=4 * s))
    return {"head": c, "hs": s}


# ================================================================= the street
COLS = (-350.0, 95.0, 540.0, 985.0, 1430.0)
ROWS = (330.0, 740.0, 1150.0)
WW, WH_ = 260.0, 320.0                 # a window's glass
GROUND = 1640.0
HIS = (540.0, 740.0)                   # his window (and hers, on her side)
FACADE = (-780.0, 1860.0)


def his_level(st, t):
    v = st.get("his", 0.0)
    return v(t) if callable(v) else v


def _neighbour(cv, x, y, kind, t, seed, a_lit=1.0):
    x0, y0, x1, y1 = x - WW / 2, y - WH_ / 2, x + WW / 2, y + WH_ / 2
    r_ = skia.Rect.MakeLTRB(x0, y0, x1, y1)
    if kind == "dark" or a_lit <= 0.01:
        cv.drawRect(r_, fill("#10142a"))
        cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 120), fill("#2a3050", 0.4))      # a sky reflection
        if kind != "dark":
            return
        return
    if kind == "warm":
        cv.drawRect(r_, fill("#10142a"))
        cv.drawRect(r_, fill("#f0b868", a_lit, shader=lin((0, y0), (0, y1), ["#f6c47a", "#c8824a"])))
        for sd in (-1, 1):            # the curtains
            cx = x + sd * WW / 2
            cv.drawPath(poly([(cx, y0), (cx - sd * 70, y0), (cx - sd * 40, y1), (cx, y1)]),
                        fill(["#8a3a3a", "#3a6a5a", "#6a5a8a"][seed % 3], 0.9 * a_lit))
        cv.drawCircle(x + 50, y + 70, 60, fill("#fff2c8", 0.5 * a_lit, blur=20))                    # a lamp
        cv.drawPath(poly([(x + 34, y + 50), (x + 66, y + 50), (x + 78, y + 84), (x + 22, y + 84)]), fill("#3a2418", 0.7 * a_lit))
        cv.drawLine(x + 50, y + 84, x + 50, y + 150, stroke("#3a2418", 5, a=0.7 * a_lit))
    elif kind == "tv":
        fl = 0.7 + 0.3 * math.sin(t * 9 + seed) * math.sin(t * 3.3 + seed)
        cv.drawRect(r_, fill("#10142a"))
        cv.drawRect(r_, fill("#4a6ad0", 0.75 * fl * a_lit))
        cv.drawCircle(x + 30, y + 90, 34, fill("#141830", a_lit))                                  # a head, his back to us
        cv.drawPath(rrect(x - 90, y + 110, 210, 60, 20), fill("#141830", a_lit))                   # the sofa back
    elif kind == "cat":
        cv.drawRect(r_, fill("#10142a"))
        cv.drawRect(r_, fill("#e8a860", 0.8 * a_lit))
        cv.drawPath(ellipse(x - 50, y + 130, 40, 30), fill("#1a1420", a_lit))
        cv.drawCircle(x - 70, y + 96, 20, fill("#1a1420", a_lit))
        cv.drawPath(poly([(x - 86, y + 84), (x - 80, y + 64), (x - 70, y + 80)]), fill("#1a1420", a_lit))
        cv.drawPath(poly([(x - 66, y + 80), (x - 56, y + 64), (x - 54, y + 84)]), fill("#1a1420", a_lit))
        tl = skia.Path()
        tl.moveTo(x - 14, y + 150)
        tl.quadTo(x + 20, y + 150 + 10 * math.sin(t * 2), x + 10, y + 120)
        cv.drawPath(tl, stroke("#1a1420", 8, a=a_lit))
    elif kind == "plant":
        cv.drawRect(r_, fill("#10142a"))
        cv.drawRect(r_, fill("#d8a060", 0.6 * a_lit))
        for i in range(7):
            ang = math.radians(-70 + 140 * i / 6)
            cv.drawPath(ellipse(x + 50 + 40 * math.sin(ang), y + 100 - 40 * math.cos(ang), 14, 30), fill("#1a2a1a", a_lit))
        cv.drawPath(rrect(x + 28, y + 120, 44, 40, 6), fill("#1a1412", a_lit))


def _frame(cv, x, y, col="#e6e0d4", snow=1.0, lintel="#c8bca8"):
    x0, y0, x1, y1 = x - WW / 2, y - WH_ / 2, x + WW / 2, y + WH_ / 2
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 22, y0 - 44, x1 + 22, y0 - 8), fill(lintel))      # the lintel
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 22, y0 - 48, x1 + 22, y0 - 40), fill("#ffffff", 0.7 * snow))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 6, y0 - 6, x1 + 6, y1 + 6), stroke(col, 14))
    cv.drawLine(x, y0, x, y1, stroke(col, 9))
    cv.drawLine(x0, y0 + WH_ * 0.42, x1, y0 + WH_ * 0.42, stroke(col, 9))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 26, y1 + 6, x1 + 26, y1 + 28), fill(lintel))       # the sill
    cv.drawPath(spline([(x0 - 24, y1 + 8), (x0, y1 - 6), (x, y1 - 10), (x1, y1 - 6), (x1 + 24, y1 + 8)], closed=True,
                       tension=0.4), fill("#f4f8ff", 0.95 * snow))


def _bricks(cv, x0, x1, y0, y1, col, seed=0):
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill(col, shader=lin((0, y0), (0, y1),
                                                                         [shade(col, 0.72), col, shade(col, 0.9)])))
    row = 0
    y = y0
    while y < y1:
        cv.drawLine(x0, y, x1, y, stroke(shade(col, 0.6), 2, a=0.5))
        off = 0 if row % 2 else 40
        x = x0 + off
        while x < x1:
            if hash01(seed, row, int(x)) < 0.12:
                cv.drawRect(skia.Rect.MakeLTRB(x, y, x + 80, y + 26), fill(shade(col, 0.85 + 0.3 * hash01(row, x)), 0.6))
            cv.drawLine(x, y, x, y + 26, stroke(shade(col, 0.6), 2, a=0.45))
            x += 80
        y += 26
        row += 1


def fire_escape(cv, x, t, snow=1.0):
    ink = "#15161c"
    for r, y in enumerate(ROWS):
        py = y + WH_ / 2 + 40
        cv.drawRect(skia.Rect.MakeLTRB(x - 190, py, x + 190, py + 14), fill(ink))
        cv.drawRect(skia.Rect.MakeLTRB(x - 190, py - 6, x + 190, py + 2), fill("#ffffff", 0.85 * snow))
        cv.drawLine(x - 190, py - 110, x + 190, py - 110, stroke(ink, 6))
        cv.drawLine(x - 190, py - 60, x + 190, py - 60, stroke(ink, 3))
        for k in range(11):
            xx = x - 190 + 38 * k
            cv.drawLine(xx, py - 110, xx, py, stroke(ink, 3))
        for sd in (-1, 1):
            cv.drawLine(x + sd * 190, py - 110, x + sd * 190, py + 14, stroke(ink, 6))
        cv.drawLine(x - 180, py + 14, x - 120, py + 40, stroke(ink, 5))
        if r < len(ROWS) - 1:         # the stairs down to the next landing
            ny = ROWS[r + 1] + WH_ / 2 + 40
            cv.drawLine(x + 150, py + 14, x - 120, ny, stroke(ink, 7))
            cv.drawLine(x + 190, py - 60, x - 80, ny - 74, stroke(ink, 4))
            for k in range(9):
                u = k / 8
                cv.drawLine(lerp(x + 150, x - 120, u) - 12, lerp(py + 14, ny, u), lerp(x + 150, x - 120, u) + 12,
                            lerp(py + 14, ny, u), stroke(ink, 4))


def his_window(cv, st, t, x=HIS[0], y=HIS[1]):
    """his window: the dark room, two mugs, the chart on the glass, the string
    of lights round the frame (st his: its level), every bulb (st extra), his
    silhouette waving (st sil)"""
    x0, y0, x1, y1 = x - WW / 2, y - WH_ / 2, x + WW / 2, y + WH_ / 2
    lev = his_level(st, t)
    extra = clamp(st.get("extra", 0.0))
    room = clamp(0.12 + 0.88 * extra)
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#141226"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#ffcf8a", 0.75 * room, shader=lin(
        (0, y0), (0, y1), ["#ffd99a", "#e8946a"])))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill(mix("#ff7a6a", "#7aa8ff", 0.35), 0.28 * lev))
    # inside: a bookcase, a chair, a little tree (unlit until everything lights up)
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 10, y0 + 60, x0 + 70, y1), fill("#1e1626", 0.9))
    cv.drawPath(rrect(x + 40, y + 60, 70, 100, 10), fill("#221a2a", 0.9))
    cv.drawPath(poly([(x - 70, y + 150), (x - 40, y + 30), (x - 10, y + 150)]), fill("#1a3022", 0.95))
    if extra > 0:
        for i in range(8):
            cv.drawCircle(x - 40 + 22 * math.sin(i * 2.4), y + 50 + 12 * i, 4, fill(BULBS[i % 6], extra))
        star(cv, x - 40, y + 28, 10, GOLD, a=extra, glow=extra)
    if extra > 0:                     # every other string in the room
        for k, (ya, yb) in enumerate(((y0 + 40, y0 + 110), (y0 + 150, y0 + 90), (y + 20, y + 70))):
            bulb_string(cv, [(x0 - 20, ya), (x1 + 20, yb)], t, lev=extra, n=9, size=0.62, sag=18, seed=k + 3,
                        phase=k, glow=0.8)
    else:
        for k, (ya, yb) in enumerate(((y0 + 40, y0 + 110), (y0 + 150, y0 + 90), (y + 20, y + 70))):
            bulb_string(cv, [(x0 - 20, ya), (x1 + 20, yb)], t, lev=0.0, n=9, size=0.62, sag=18, seed=k + 3,
                        phase=k, glow=0.0, a=0.7)
    sil = clamp(st.get("sil", 0.0))
    if sil > 0:                       # him, waving with both arms
        ink = fill("#120c18", sil)
        cv.drawCircle(x + 10, y + 10, 34, ink)
        cv.drawPath(rrect(x - 50, y + 40, 120, 200, 40), ink)
        wv = math.sin(t * 8) * 26
        arm = skia.Path()
        arm.moveTo(x + 58, y + 70)
        arm.lineTo(x + 94 + wv * 0.3, y + 6)
        arm.lineTo(x + 84 + wv, y - 66)
        cv.drawPath(arm, stroke("#120c18", 22, a=sil))
        cv.drawCircle(x + 84 + wv, y - 76, 15, ink)
        arm2 = skia.Path()
        arm2.moveTo(x - 38, y + 70)
        arm2.lineTo(x - 56, y + 150)
        cv.drawPath(arm2, stroke("#120c18", 22, a=sil))
        cv.drawRect(skia.Rect.MakeLTRB(x - 40, y - 26, x + 60, y - 14), fill(st.get("beanie_col", "#3a1018"), sil))
    # the chart taped on the lower left pane, two mugs on the sill
    with Xf(cv, x - 76, y + 80, rot=-4):
        cv.drawRect(skia.Rect.MakeLTRB(-38, -48, 38, 48), fill("#f2f0e8", 0.92))
        for q in range(10):
            cv.drawLine(-28, -34 + 8 * q, -28 + 20 + 30 * hash01(q, 3), -34 + 8 * q, stroke("#3a3a4a", 2, a=0.7))
        cv.drawRect(skia.Rect.MakeLTRB(-46, -54, -26, -44), fill("#f6f0d0", 0.8))
    for k, mc in enumerate(("#c8343c", "#f2ece0")):
        mx = x + 70 + 40 * k
        cv.drawPath(rrect(mx - 14, y1 - 34, 28, 32, 5), fill(mc))
        cv.drawCircle(mx + 16, y1 - 20, 8, stroke(mc, 4))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 100), fill("#ffffff", 0.05))
    cv.restore()
    _frame(cv, x, y, snow=st.get("snow_k", 1.0))
    window_string(cv, x0 - 2, y0 - 4, x1 + 2, y1, t, lev=lev, n=22, size=1.0, tw=st.get("tw_k", 0.0), seed=11)
    glow = max(lev, extra)
    if glow > 0:                      # the light on the bricks and the snow
        for i, col in enumerate(BULBS[:4]):
            ang = 2 * math.pi * i / 4
            cv.drawCircle(x + 120 * math.cos(ang), y + 80 * math.sin(ang), 260, fill(col, 0.12 * glow, blur=90))
        cv.drawCircle(x, y, 360, fill("#ffd0a0", 0.12 * glow, blur=120))


def her_window(cv, st, t, x=HIS[0], y=HIS[1]):
    """her window from outside: her desk lamp on the sill (st her: its level),
    her own lights (st her_lights), the two of them (st sil2)"""
    x0, y0, x1, y1 = x - WW / 2, y - WH_ / 2, x + WW / 2, y + WH_ / 2
    lamp = st.get("her", 0.0)
    lamp = lamp(t) if callable(lamp) else lamp
    room = clamp(st.get("her_room", 0.15))
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#141226"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#ffcf8a", 0.7 * room, shader=lin(
        (0, y0), (0, y1), ["#ffd99a", "#e8946a"])))
    if lamp > 0:
        cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#fff0c0", 0.85 * lamp))
        cv.drawCircle(x + 60, y + 60, 220, fill("#ffffff", 0.6 * lamp, blur=60))
    for sd in (-1, 1):                # her sheer curtains
        cx = x + sd * WW / 2
        cv.drawPath(poly([(cx, y0), (cx - sd * 50, y0), (cx - sd * 26, y1), (cx, y1)]), fill("#e8e0d0", 0.5))
    sil2 = clamp(st.get("sil2", 0.0))
    if sil2 > 0:
        for k, hx in enumerate((x - 40, x + 40)):
            cv.drawCircle(hx, y + 30 + 8 * k, 30, fill("#1a1222", sil2))
            cv.drawPath(rrect(hx - 44, y + 60 + 8 * k, 88, 140, 34), fill("#1a1222", sil2))
            cv.drawPath(rrect(hx - 14 + 30 * (1 - 2 * k) * 0.4, y + 90, 26, 30, 5), fill("#1a1222", sil2))
        cv.drawRect(skia.Rect.MakeLTRB(x + 10, y - 6, x + 72, y + 6), fill("#2a0c12", sil2))
    # the lamp's silhouette on the sill
    with Xf(cv, x + 70, y1 - 4, s=0.22):
        big_lamp(cv, 0, 0, 1.0, on=0.0, beam=0.0, a=0.9)
    if lamp > 0:
        cv.drawCircle(x + 92, y1 - 96, 26, fill("#ffffff", lamp))
    cv.restore()
    _frame(cv, x, y, snow=st.get("snow_k", 1.0), col="#f0ece4", lintel="#d8ceb8")
    hl = st.get("her_lights", 0.0)
    hl_lev = hl(t) if callable(hl) else hl
    if st.get("her_string", 0.0) > 0:
        window_string(cv, x0 - 2, y0 - 4, x1 + 2, y1, t, lev=hl_lev, n=22, size=1.0, seed=21,
                      a=st.get("her_string", 0.0))
    if lamp > 0:
        cv.drawCircle(x, y, 380, fill("#fff0c0", 0.2 * lamp, blur=120))
    if hl_lev > 0:
        for i, col in enumerate(BULBS[:4]):
            ang = 2 * math.pi * i / 4
            cv.drawCircle(x + 120 * math.cos(ang), y + 80 * math.sin(ang), 260, fill(col, 0.12 * hl_lev, blur=90))


NEIGHBOURS = {(0, 0): "warm", (1, 0): "dark", (3, 0): "tv", (4, 0): "warm", (0, 1): "plant", (1, 1): "warm",
              (3, 1): "dark", (4, 1): "cat", (0, 2): "dark", (1, 2): "tv", (3, 2): "warm", (4, 2): "dark",
              (2, 0): "warm", (2, 2): "plant"}


def facade(cv, st, t, side="his"):
    """the building across the street (side 'his': red brick, the fire escape)
    or hers (cream stone).  st others 0..1: how many neighbours are still up"""
    x0, x1 = FACADE
    others = st.get("others", 1.0)
    if side == "his":
        _bricks(cv, x0, x1, 120, GROUND, "#7a3a30", seed=3)
    else:
        cv.drawRect(skia.Rect.MakeLTRB(x0, 120, x1, GROUND), fill("#a89a86", shader=lin(
            (0, 120), (0, GROUND), ["#7a6e60", "#b0a28c", "#9a8c78"])))
        for k in range(int((GROUND - 120) / 60)):
            cv.drawLine(x0, 120 + 60 * k, x1, 120 + 60 * k, stroke("#6a5e50", 2, a=0.35))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 30, 70, x1 + 30, 130), fill("#5a4a44" if side == "his" else "#8a7e6e"))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 30, 58, x1 + 30, 74), fill("#f4f8ff", 0.9))
    for i, x in enumerate(COLS):
        for j, y in enumerate(ROWS):
            if (x, y) == HIS:
                continue
            kind = NEIGHBOURS.get((i, j), "dark")
            lit_ = 1.0 if hash01(i, j, 7) < others else 0.0
            if kind != "dark" and others < 1.0:
                lit_ = clamp((others - hash01(i, j, 7) * 0.9) * 6)
            _neighbour(cv, x, y, kind, t, i * 3 + j, a_lit=lit_)
            _frame(cv, x, y, snow=st.get("snow_k", 1.0))
    if side == "his":
        his_window(cv, st, t)
        fire_escape(cv, COLS[3], t)
    else:
        her_window(cv, st, t)
    # the ground floor: the door, the steps, two shop fronts
    cv.drawRect(skia.Rect.MakeLTRB(x0, 1330, x1, 1350), fill("#3a2a26" if side == "his" else "#6a5e50"))
    for sx in (COLS[1], COLS[3]):
        cv.drawRect(skia.Rect.MakeLTRB(sx - 170, 1400, sx + 170, 1620), fill("#141a2c"))
        cv.drawRect(skia.Rect.MakeLTRB(sx - 170, 1400, sx + 170, 1620), stroke("#2a2a30", 10))
        cv.drawRect(skia.Rect.MakeLTRB(sx - 180, 1370, sx + 180, 1400), fill("#2a4a3a" if side == "his" else "#4a2a3a"))
    dx_ = HIS[0]
    cv.drawRect(skia.Rect.MakeLTRB(dx_ - 110, 1380, dx_ + 110, GROUND - 30), fill("#3a2420"))
    cv.drawPath(rrect(dx_ - 90, 1400, 180, 90, 10), fill("#f2c27a", 0.7))
    cv.drawCircle(dx_ + 70, 1520, 8, fill(GOLD))
    cv.drawCircle(dx_, 1360, 30, stroke("#2a6a3a", 12))                              # a wreath
    cv.drawCircle(dx_, 1388, 6, fill("#c8343c"))
    for k in range(3):
        cv.drawRect(skia.Rect.MakeLTRB(dx_ - 150 - 14 * k, GROUND - 30 + 10 * k, dx_ + 150 + 14 * k, GROUND - 20 + 10 * k),
                    fill("#8a8074"))
        cv.drawRect(skia.Rect.MakeLTRB(dx_ - 150 - 14 * k, GROUND - 32 + 10 * k, dx_ + 150 + 14 * k, GROUND - 26 + 10 * k),
                    fill("#ffffff", 0.9))
    cv.drawCircle(dx_ - 140, 1440, 70, fill("#ffe2a0", 0.35, blur=30))
    cv.drawCircle(dx_ - 140, 1440, 12, fill("#fff2c8"))


def street(cv, st, t):
    x0, x1 = FACADE[0] - 600, FACADE[1] + 600
    cv.drawRect(skia.Rect.MakeLTRB(x0, GROUND, x1, GROUND + 70), fill("#dfe6f2"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, GROUND + 70, x1, GROUND + 86), fill("#8a8e9a"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, GROUND + 86, x1, 3200), fill("#c8d2e4", shader=lin(
        (0, GROUND + 86), (0, 2600), ["#b8c4dc", "#e6ecf6"])))
    for k in range(2):                # tyre tracks
        for sd in (-1, 1):
            y = GROUND + 200 + 260 * k + sd * 34
            cv.drawLine(x0, y, x1, y + 20, stroke("#9aa6bc", 16, a=0.6))
    for sx in (-200.0, 1280.0):       # street lamps
        cv.drawRect(skia.Rect.MakeLTRB(sx - 9, 1000, sx + 9, GROUND + 80), fill("#1c1e26"))
        cv.drawPath(rrect(sx - 34, 970, 68, 40, 10), fill("#1c1e26"))
        cv.drawPath(ellipse(sx, 1012, 26, 9), fill("#ffe2a0"))
        cv.drawCircle(sx, 1040, 220, fill("#ffe2a0", 0.22, blur=70))
        cv.drawPath(poly([(sx - 26, 1012), (sx + 26, 1012), (sx + 200, GROUND + 80), (sx - 200, GROUND + 80)]),
                    fill("#ffe8b0", 0.08, blur=20))
    # a parked car under the snow
    cx = 180.0
    cv.drawPath(rrect(cx - 220, GROUND + 100, 440, 120, 40), fill("#3a4a6a"))
    cv.drawPath(rrect(cx - 140, GROUND + 40, 280, 100, 40), fill("#3a4a6a"))
    cv.drawPath(spline([(cx - 230, GROUND + 112), (cx - 150, GROUND + 40), (cx, GROUND + 26), (cx + 150, GROUND + 40),
                        (cx + 230, GROUND + 112), (cx, GROUND + 120)], tension=0.4), fill("#f2f6fc"))
    for wx in (cx - 140, cx + 140):
        cv.drawCircle(wx, GROUND + 224, 40, fill("#16161c"))
    foot = clamp(st.get("foot", 0.0))
    if foot > 0:                      # footprints, from his door across the street to ours
        n = 22
        for i in range(int(n * foot)):
            u = i / (n - 1)
            px = lerp(HIS[0] + 30, HIS[0] + 140, u) + (14 if i % 2 else -14)
            py = lerp(GROUND + 40, GROUND + 900, u)
            sc = lerp(1.2, 3.0, u)
            cv.drawPath(ellipse(px, py, 10 * sc, 17 * sc * 0.6), fill("#6a7894", 0.85))
            cv.drawPath(ellipse(px, py - 2 * sc, 7 * sc, 12 * sc * 0.6), fill("#58647e", 0.6))


def skyline(cv, t):
    for i in range(14):
        x = -900 + 230 * i
        h = 300 + 380 * hash01(i, 301)
        cv.drawRect(skia.Rect.MakeLTRB(x, 500 - h, x + 200, 1400), fill("#0e1430"))
        cv.drawRect(skia.Rect.MakeLTRB(x - 4, 492 - h, x + 204, 504 - h), fill("#dfe8f6", 0.6))
        for r in range(int(h / 50)):
            for q in range(4):
                if hash01(i, r, q, 302) < 0.22:
                    cv.drawRect(skia.Rect.MakeXYWH(x + 20 + 46 * q, 520 - h + 50 * r, 18, 24), fill("#ffd88a", 0.55))


def night_sky(cv, t, moon=True):
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#000", shader=lin((0, 0), (0, H),
                                                                        ["#04071a", "#0c1636", "#1e2a58"])))
    for i in range(90):
        tw = 0.6 + 0.4 * math.sin(t * (1 + hash01(i, 5)) + i)
        cv.drawCircle(W * hash01(i, 151), 1100 * hash01(i, 152), 1 + 1.5 * hash01(i, 153),
                      fill("#ffffff", (0.3 + 0.5 * hash01(i, 154)) * tw))
    if moon:
        cv.drawCircle(820, 210, 160, fill("#dfe8ff", 0.15, blur=60))
        cv.drawCircle(820, 210, 54, fill("#f2f4ff"))
        cv.drawCircle(842, 196, 50, fill("#0c1636", 0.0))


def pov_frame(cv, st, t):
    """her own window, from inside: the dark frame round the edges, frost in
    the corners, the sill with her one mug (st mugs), her lamp (st lamp_sill),
    her own string of lights (st her_lights)"""
    a = st.get("frame", 1.0)
    lev = his_level(st, t)
    wood = mix("#1a1418", "#4a2a30", 0.35 * lev)
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, 70), fill(wood, a))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, 56, H), fill(wood, a))
    cv.drawRect(skia.Rect.MakeLTRB(W - 56, 0, W, H), fill(wood, a))
    cv.drawRect(skia.Rect.MakeLTRB(56, 70, W - 56, 86), fill(shade(wood, 1.4), a))
    for cx, cy in ((56, 86), (W - 56, 86), (56, 1730), (W - 56, 1730)):     # frost
        cv.drawCircle(cx, cy, 170, fill("#dfe8ff", 0.22 * a, blur=60))
    sill_y = st.get("sill_y", 1730)
    cv.drawRect(skia.Rect.MakeLTRB(0, sill_y, W, sill_y + 40), fill(shade(wood, 1.6), a))
    cv.drawRect(skia.Rect.MakeLTRB(0, sill_y + 40, W, H), fill(shade(wood, 0.8), a))
    cv.drawRect(skia.Rect.MakeLTRB(0, sill_y, W, sill_y + 6), fill(mix("#ffb0a0", "#a0c0ff", 0.5), 0.3 * lev * a))
    nm = st.get("mugs", 1)
    for k in range(nm):
        cocoa(cv, 200 + 120 * k, sill_y + 30, 0.7, col=("#f2ece0", "#c8343c")[k], pattern=("stripes", "flake")[k],
              steam=st.get("steam", 0.6), t=t + k, a=a, marsh=False, seed=k)
    if st.get("lamp_sill", 0.0) > 0:
        big_lamp(cv, 860, sill_y + 34, 0.62, on=st.get("her", 0.0) if not callable(st.get("her")) else st["her"](t),
                 a=st["lamp_sill"], beam=0.6)
    if st.get("her_string", 0.0) > 0:
        hl = st.get("her_lights", 0.0)
        bulb_string(cv, [(40, 40), (360, 52), (720, 52), (1040, 40)], t, lev=hl(t) if callable(hl) else hl, n=12,
                    size=1.5, sag=20, seed=31, a=st["her_string"])


def render_street(Rr, st, t):
    """across the street at night.  st: cam, side ('his' | 'hers'), his (level
    or fn), tw_k (twinkle), extra, sil, others, foot, frame (her window round
    the edges, + mugs, lamp_sill, her, her_string, her_lights), her, her_room,
    sil2, snow"""
    t = st.get("tw", t)
    import toon_world as WD
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    night_sky(cv, t)
    with cam.layer(cv, 0.45):
        skyline(cv, t)
    with cam.layer(cv, 1.0):
        facade(cv, st, t, st.get("side", "his"))
        street(cv, st, t)
    if st.get("snow", 1.0) > 0:
        snowfall(cv, (0, 0, W, H), t, n=120, seed=3, a=0.85 * st.get("snow", 1.0), size=1.3)
    if st.get("frame", 0.0) > 0:
        pov_frame(cv, st, t)
    img = to_bgr_float(s1)
    return R._finish(img, st, t, cam)


snowfall = SS.snowfall


# ================================================================= her studio (world units)
FLOOR = 1500.0
WIN_R = (250.0, 330.0, 830.0, 1240.0)       # her big window (glass)
SILL = 1240.0
CHAIR_X = 1090.0
SEAT_Y = 990.0                              # her face, seated in the armchair
SEAT_S = 0.56
DESK = (-560.0, -40.0, 1220.0)              # x0, x1, top
SHELF = (1460.0, 1800.0, 560.0)             # x0, x1, top
DOOR = (2240.0, 2640.0, 580.0)              # x0, x1 (hinge side), top
BOX_X = 1990.0


def _view_matrix(cam, depth=0.6):
    """the street through her window: his window lands at (540, 640)"""
    m = cam.matrix(depth)
    m2 = skia.Matrix()
    m2.setTranslate(540, 640)
    m2.preScale(0.42, 0.42)
    m2.preTranslate(-HIS[0], -HIS[1])
    m.preConcat(m2)
    return m


def window_view(cv, st, t, cam):
    x0, y0, x1, y1 = WIN_R
    cv.save()
    cv.concat(cam.matrix(1.0))
    cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    cv.resetMatrix()
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#000", shader=lin((0, 0), (0, H), ["#04071a", "#0e1838"])))
    cv.concat(_view_matrix(cam))
    facade(cv, dict(st, side="his"), t, "his")
    street(cv, st, t)
    cv.resetMatrix()
    snowfall(cv, (0, 0, W, H), t, n=60, seed=9, a=0.5, size=0.8)
    cv.restore()


def room_bg(cv, st, t, cam):
    """the walls, the window and its view, the furniture behind people"""
    lev = his_level(st, t)
    lamp = st.get("lamp", 0.0)
    lamp = lamp(t) if callable(lamp) else lamp
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(-1400, -400, 3400, FLOOR), fill("#343852", shader=lin(
            (0, 0), (0, FLOOR), ["#232640", "#3a3e5a", "#2e3250"])))
        for k in range(48):           # wallpaper
            x = -1400 + 100 * k
            cv.drawLine(x, -400, x, FLOOR, stroke("#4a4e6e", 3, a=0.25))
            for j in range(20):
                cv.drawCircle(x + 50, -380 + 100 * j + (50 if k % 2 else 0), 4, fill("#4a4e6e", 0.35))
        cv.drawRect(skia.Rect.MakeLTRB(-1400, FLOOR - 44, 3400, FLOOR), fill("#22243a"))
        cv.drawRect(skia.Rect.MakeLTRB(-1400, FLOOR, 3400, 3200), fill("#4a3426", shader=lin(
            (0, FLOOR), (0, 2400), ["#3a281e", "#5a3e2c"])))
        for k in range(30):
            x = -1400 + 160 * k
            cv.drawLine(x, FLOOR, x + (x - 540) * 0.9, 3200, stroke("#2e2018", 3, a=0.5))
        cv.drawPath(ellipse(900, 1720, 700, 130), fill("#6a3a4a"))
        cv.drawPath(ellipse(900, 1720, 620, 104), stroke("#8a5a6a", 8))
    window_view(cv, st, t, cam)
    with cam.layer(cv, 1.0):
        x0, y0, x1, y1 = WIN_R
        cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#ffffff", 0.04))
        for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            cv.drawCircle(cx, cy, 120, fill("#dfe8ff", 0.25, blur=40))     # frost
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 10, y0 - 10, x1 + 10, y1 + 10), stroke("#e8e2d6", 22))
        cv.drawLine(x0, 900, x1, 900, stroke("#e8e2d6", 14))
        cv.drawLine(540, 900, 540, y1, stroke("#e8e2d6", 12))
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 50, SILL, x1 + 50, SILL + 30), fill("#efe8dc"))
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 40, SILL + 30, x1 + 40, SILL + 44), fill("#c8c0b2"))
        # the radiator under it
        for k in range(14):
            cv.drawPath(rrect(300 + 34 * k, 1300, 26, 150, 10), fill("#d8d4cc"))
        cv.drawRect(skia.Rect.MakeLTRB(296, 1440, 784, 1452), fill("#b8b2a6"))
        for sd in (-1, 1):            # the sheer curtains, tied back
            cx = x0 - 40 if sd < 0 else x1 + 40
            cv.drawPath(poly([(cx - 70, y0 - 60), (cx + 70, y0 - 60), (cx + sd * -30 + 20, 900), (cx + 30, y1 + 40),
                              (cx - 30, y1 + 40), (cx - sd * -30 - 20, 900)]), fill("#e8e0d0", 0.55))
            cv.drawPath(ellipse(cx, 900, 40, 12), fill("#a86a5a"))
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 140, y0 - 76, x1 + 140, y0 - 62), fill("#7a6a5a"))
        if st.get("her_string", 0.0) > 0:
            hl = st.get("her_lights", 0.0)
            window_string(cv, x0 - 16, y0 - 50, x1 + 16, y1, t, lev=hl(t) if callable(hl) else hl, n=24, size=1.1,
                          seed=41, a=st["her_string"])
        # on the sill
        nm = st.get("mugs", 1)
        for k in range(nm):
            cocoa(cv, 330 + 70 * k, SILL + 2, 0.38, col=("#f2ece0", "#c8343c")[k], pattern=("stripes", "flake")[k],
                  steam=0.5, t=t + k, marsh=k == 1)
        if st.get("tree", 0.0) > 0:
            mini_tree(cv, 700, SILL + 4, 0.2, t=t, lights=st["tree"])
        else:
            cv.drawPath(rrect(690, SILL - 40, 44, 42, 6), fill("#b86a4a"))
            for i in range(6):
                ang = math.radians(-60 + 24 * i)
                cv.drawPath(ellipse(712 + 30 * math.sin(ang), SILL - 54 - 24 * math.cos(ang), 9, 22), fill("#4a7a4a"))
        # the desk and the lamp
        dx0, dx1, top = DESK
        cv.drawRect(skia.Rect.MakeLTRB(dx0, top, dx1, top + 30), fill("#8a6448"))
        cv.drawRect(skia.Rect.MakeLTRB(dx0 + 20, top + 30, dx0 + 50, FLOOR), fill("#6a4a34"))
        cv.drawRect(skia.Rect.MakeLTRB(dx1 - 50, top + 30, dx1 - 20, FLOOR), fill("#6a4a34"))
        cv.drawRect(skia.Rect.MakeLTRB(dx0 + 60, top + 30, dx0 + 300, top + 140), fill("#7a5a40"))
        cv.drawCircle(dx0 + 180, top + 86, 8, fill(GOLD))
        cv.drawPath(rrect(dx0 + 40, top - 26, 260, 26, 6), fill("#5a5e6a"))        # a closed laptop
        for k, col in enumerate(("#8a3a3a", "#3a5a7a", "#c8a050")):
            cv.drawRect(skia.Rect.MakeLTRB(dx0 + 330, top - 30 - 22 * k, dx0 + 470, top - 8 - 22 * k), fill(col))
        if st.get("lamp_pos", "desk") == "desk":
            big_lamp(cv, -130, top, 0.62, on=lamp, beam=0.0, flip=True)
        elif st.get("lamp_pos") == "sill":
            big_lamp(cv, 760, SILL + 2, 0.5, on=lamp, beam=0.0)
        # the bookshelf, grandpa's key and photo on it
        sx0, sx1, stop = SHELF
        cv.drawRect(skia.Rect.MakeLTRB(sx0, stop, sx1, FLOOR), fill("#5a4030"))
        for k in range(5):
            y = stop + 20 + 230 * k
            cv.drawRect(skia.Rect.MakeLTRB(sx0 + 16, y, sx1 - 16, y + 210), fill("#2a1e18"))
            cv.drawRect(skia.Rect.MakeLTRB(sx0 + 16, y + 200, sx1 - 16, y + 214), fill("#6a4a36"))
            if k in (1, 2, 4):
                x = sx0 + 30
                i = 0
                while x < sx1 - 60 - (150 if k == 1 else 0):
                    bw = 26 + 22 * hash01(k, i)
                    bh = 130 + 60 * hash01(k, i, 2)
                    cv.drawRect(skia.Rect.MakeLTRB(x, y + 200 - bh, x + bw, y + 200),
                                fill(["#8a3a3a", "#3a5a7a", "#c8a050", "#4a6a4a", "#6a4a7a"][i % 5]))
                    x += bw + 4
                    i += 1
        telegraph_key(cv, sx0 + 120, stop + 20 + 200 - 32, 0.38)
        photo_frame(cv, sx1 - 90, stop + 20 + 200 - 96, 0.62)
        photo_frame(cv, sx1 - 80, stop + 250 + 200 - 96, 0.0, a=0.0)
        cv.drawPath(rrect(sx0 + 40, stop + 480 + 200 - 60, 60, 60, 8), fill("#b86a4a"))
        # the boxes
        nb = st.get("boxes", 2)
        labels = ("BOOKS", "KITCHEN", "FRAGILE!")
        for k in range(nb):
            carton(cv, BOX_X + (k % 2) * 40 - 10, FLOOR - 230 * (k // 2) * 0.95 if k < 2 else FLOOR - 220,
                   220, 220 if k < 2 else 180, labels[k % 3], seed=k)
        # the door: the hallway behind it first
        drx0, drx1, dtop = DOOR
        cv.drawRect(skia.Rect.MakeLTRB(drx0 - 30, dtop - 40, drx1 + 30, FLOOR), fill("#e8e0d2"))
        coat(cv, 2780, 760)
    _door(cv, st, t, cam)
    with cam.layer(cv, 1.0):
        # the spill of his lights through the window, the lamp's pool
        if lev > 0:
            cv.drawCircle(540, 800, 900, fill("#ff8a8a", 0.10 * lev, blur=200))
            cv.drawCircle(540, 800, 600, fill("#8aa8ff", 0.08 * lev, blur=160))
            cv.drawPath(poly([(250, FLOOR), (830, FLOOR), (1300, 2400), (-200, 2400)]), fill("#ffb0a0", 0.1 * lev, blur=40))
        if lamp > 0 and st.get("lamp_pos", "desk") != "none":
            lx, ly = (-190, DESK[2] - 250) if st.get("lamp_pos", "desk") == "desk" else (790, SILL - 180)
            cv.drawCircle(lx, ly, 520, fill("#ffe2a0", 0.25 * lamp, blur=140))
        if st.get("armchair", True):
            armchair_back(cv, CHAIR_X, t)


def _door(cv, st, t, cam):
    """her door: closed (st knock shakes it), or open (st door 0..1) on the
    hallway, Ben in it (st hall: person dicts)"""
    drx0, drx1, dtop = DOOR
    k = ease_io(clamp(st.get("door", 0.0)))
    with cam.layer(cv, 1.0):
        if k > 0:                     # the hallway
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(drx0, dtop, drx1, FLOOR))
            cv.drawRect(skia.Rect.MakeLTRB(drx0, dtop, drx1, FLOOR), fill("#d8b070", shader=lin(
                (0, dtop), (0, FLOOR), ["#f0c888", "#b88a54"])))
            cv.drawRect(skia.Rect.MakeLTRB(drx0, FLOOR - 140, drx1, FLOOR), fill("#7a5a3a"))
            cv.drawCircle((drx0 + drx1) / 2, dtop - 20, 260, fill("#fff2c8", 0.6, blur=60))
            cv.drawRect(skia.Rect.MakeLTRB(drx0 + 260, dtop + 120, drx0 + 400, FLOOR - 140), fill("#8a6444"))
            cv.restore()
    if k > 0 and st.get("hall"):
        from toon import over_premul  # noqa: F401
        with cam.layer(cv, 1.0):
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(drx0, dtop, drx1, FLOOR))
            for p in st["hall"]:
                q = dict(p, t=t + p.get("t_off", 0.0))
                s_ = q.get("s", 0.6)
                q.setdefault("legs", True)
                y = q.get("y", WN.feet_to_face(q.get("fy", FLOOR - 10), s_, q.get("pose", "stand")))
                person(cv, q["x"], y, s_, q)
            cv.restore()
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(drx0 - 28, dtop - 28, drx1 + 28, FLOOR), stroke("#d8d0c0", 26))
        kn = st.get("knock", 0.0)
        jit = 0.0
        if kn > 0:
            jit = 4 * math.sin(t * 90) * kn
        ang = math.radians(84 * k)
        cx_, ey = (drx0 + drx1) / 2, 1000.0
        z = (drx1 - drx0) * math.sin(ang)
        g = 1.0 / (1.0 - z / 1700.0)
        xf = drx1 - (drx1 - drx0) * math.cos(ang)
        xe = cx_ + (xf - cx_) * g
        leaf = poly([(drx1 + jit, dtop), (drx1 + jit, FLOOR), (xe + jit, ey + (FLOOR - ey) * g),
                     (xe + jit, ey + (dtop - ey) * g)])
        col_ = "#6a4a3a" if xe < drx1 else "#8a6a54"
        cv.drawPath(leaf, fill(col_, shader=lin((min(xe, drx1), 0), (max(xe, drx1) + 1, 0),
                                                ["#7a5844", "#5a3e30"] if xe < drx1 else ["#6a4c3a", "#9a7a62"])))
        if k > 0.05:
            cv.drawLine(xe + jit, ey + (FLOOR - ey) * g, xe + jit, ey + (dtop - ey) * g, stroke("#3a2820", 10))
        if k < 0.05:
            for r in range(2):
                for q in range(2):
                    cv.drawPath(rrect(drx0 + 40 + 170 * q + jit, dtop + 50 + 440 * r, 150, 380 if r == 0 else 360, 8),
                                stroke("#4a3226", 6))
            cv.drawCircle(drx0 + 60 + jit, 1080, 16, fill(GOLD))
            cv.drawCircle((drx0 + drx1) / 2 + jit, 930, 9, fill("#1a1410"))
            cv.drawCircle((drx0 + drx1) / 2 + jit, 930, 12, stroke(GOLD, 4))
            if st.get("peep", 0.0) > 0:
                cv.drawCircle((drx0 + drx1) / 2 + jit, 930, 40, fill("#ffe8b0", 0.6 * st["peep"], blur=14))
            ch = skia.Path()             # the chain
            ch.moveTo(drx0 + 30 + jit, 980)
            ch.quadTo(drx0 + 60 + jit, 1010, drx0 + 92 + jit, 984)
            cv.drawPath(ch, stroke("#b8b8c0", 4))


def coat(cv, x, y):
    """her green coat and her scarf on a hook"""
    col, sh = SS.OUTFITS[("nora", "coat")]["top"], SS.OUTFITS[("nora", "coat")]["top_sh"]
    cv.drawRect(skia.Rect.MakeLTRB(x - 10, y - 20, x + 10, y + 6), fill("#8a8a90"))
    body = poly([(x - 40, y), (x + 40, y), (x + 96, y + 90), (x + 110, y + 420), (x - 110, y + 420), (x - 96, y + 90)])
    cv.drawPath(body, fill(col, shader=lin((x - 110, 0), (x + 110, 0), [shade(col, 1.1), col, sh])))
    for sd in (-1, 1):
        cv.drawPath(poly([(x + sd * 96, y + 90), (x + sd * 120, y + 380), (x + sd * 86, y + 384), (x + sd * 70, y + 140)]),
                    fill(sh))
    cv.drawLine(x, y + 10, x, y + 420, stroke(sh, 4))
    for k in range(4):
        cv.drawCircle(x - 16, y + 120 + 80 * k, 7, fill("#3a3020"))
    cv.drawPath(rrect(x - 30, y - 6, 60, 40, 18), fill("#c8a050"))
    cv.drawPath(poly([(x + 6, y + 20), (x + 36, y + 20), (x + 40, y + 300), (x + 10, y + 296)]), fill("#c8a050"))
    for k in range(4):
        cv.drawLine(x + 12 + 8 * k, y + 298, x + 12 + 8 * k, y + 318, stroke("#c8a050", 3))


def armchair_back(cv, x, t):
    col = "#8a4a3a"
    cv.drawPath(rrect(x - 220, 760, 440, 560, 120), fill(col, shader=lin((x - 220, 0), (x + 220, 0),
                                                                         ["#9a5a48", col, "#6a3428"])))
    for k in range(3):
        cv.drawLine(x - 140 + 140 * k, 800, x - 140 + 140 * k, 1100, stroke("#6a3428", 3, a=0.5))


def armchair_front(cv, x, t, blanket=True):
    col = "#8a4a3a"
    cv.drawPath(rrect(x - 250, 1220, 500, 160, 60), fill(col))
    for sd in (-1, 1):
        cv.drawPath(rrect(x + sd * 236 - 56, 1090, 112, 300, 50), fill(shade(col, 1.08 if sd < 0 else 0.86)))
    cv.drawRect(skia.Rect.MakeLTRB(x - 210, 1350, x - 180, 1500), fill("#3a2418"))
    cv.drawRect(skia.Rect.MakeLTRB(x + 180, 1350, x + 210, 1500), fill("#3a2418"))
    if blanket:                       # a knit throw across her lap
        bp = spline([(x - 200, 1236), (x, 1214), (x + 190, 1232), (x + 170, 1420), (x, 1440), (x - 160, 1410)],
                    tension=0.4)
        cv.drawPath(bp, fill("#c8b48a", shader=lin((0, 1214), (0, 1440), ["#d8c49a", "#a8946a"])))
        for k in range(7):
            cv.drawLine(x - 160 + 52 * k, 1232, x - 150 + 50 * k, 1420, stroke("#a8946a", 4, a=0.6))
    # the side table
    cv.drawPath(ellipse(x + 330, 1190, 110, 26), fill("#6a4a34"))
    cv.drawRect(skia.Rect.MakeLTRB(x + 320, 1200, x + 340, FLOOR), fill("#4a3424"))


def render_room(Rr, st, t):
    """her studio at night.  st: cam, his (level or fn) through the window,
    lamp (level or fn), lamp_pos ('desk' | 'sill'), mugs, tree, her_string,
    her_lights, boxes, door, knock, hall [person dicts], people [dicts: who,
    x, y / fy, s, seated (the armchair), back (from behind), kid, z], key
    (colour of the light on faces), key_k"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    room_bg(cv, st, t, cam)
    bg = to_bgr_float(s1)
    lev = his_level(st, t)

    def draw(c2):
        with cam.layer(c2, 1.0):
            for p in sorted(st.get("people", ()), key=lambda q: q.get("z", 0)):
                q = dict(p, t=t + p.get("t_off", 0.0))
                s_ = q.get("s", SEAT_S)
                if q.get("back"):
                    y = q.get("y", WN.feet_to_face(q.get("fy", FLOOR + 40), s_, "stand"))
                    nora_back(c2, q["x"], y, s_, q)
                    continue
                if q.get("seated"):
                    q.setdefault("bot", 440)
                    person(c2, q.get("x", CHAIR_X), q.get("y", SEAT_Y), s_, q)
                    armchair_front(c2, q.get("x", CHAIR_X), t, blanket=q.get("blanket", True))
                    continue
                q.setdefault("legs", True)
                y = q.get("y", WN.feet_to_face(q.get("fy", FLOOR + 40), s_, q.get("pose", "stand")))
                person(c2, q["x"], y, s_, q)
            for fn in st.get("fg", ()):
                fn(c2, t)
    key = st.get("key", mix("#ff9a9a", "#9ab8ff", 0.4))
    key_k = st.get("key_k", 0.5 * lev)
    key_at = cam.to_screen(1.0, *st.get("key_at", (540, 760)))
    amb = st.get("amb", (0.78, 0.8, 0.95))
    img = over_premul(bg, R._people_layer(draw, amb, key_k, key_at=key_at, key=key if isinstance(key, str) else
                                          "#%02x%02x%02x" % tuple(int(v) for v in key[:3])))
    return R._finish(img, st, t, cam)


# ================================================================= grandpa's radio shack (sepia)
RADIO_DESK = 1290.0


def render_radio(Rr, st, t):
    """the radio shack: wallpaper, the chart on the wall, QSL cards, the desk,
    the radio (st signal), the key; people [dicts; kid=True for her at eight]"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(-800, -400, 1900, 2400), fill("#b88a5a", shader=lin(
            (0, 0), (0, 1400), ["#8a6440", "#c89a64"])))
        for k in range(30):
            for j in range(26):
                x = -800 + 90 * k + (45 if j % 2 else 0)
                y = -400 + 90 * j
                cv.drawPath(poly([(x, y - 14), (x + 10, y), (x, y + 14), (x - 10, y)]), fill("#a87a4a", 0.5))
        # the window: snow at night
        cv.drawRect(skia.Rect.MakeLTRB(-420, 380, -60, 900), fill("#1a2440"))
        snowfall(cv, (-420, 380, -60, 900), t, n=24, seed=4, a=0.8, size=1.0)
        cv.drawRect(skia.Rect.MakeLTRB(-420, 380, -60, 900), stroke("#e8dcc0", 18))
        cv.drawLine(-240, 380, -240, 900, stroke("#e8dcc0", 10))
        # the chart on the wall and the QSL cards
        morse_chart(cv, 230, 560, 0.5, rot=-2, notes=0.0)
        for i in range(9):
            x = 760 + 120 * (i % 3) + 10 * hash01(i, 1)
            y = 380 + 130 * (i // 3)
            with Xf(cv, x, y, rot=-8 + 16 * hash01(i, 2)):
                cv.drawRect(skia.Rect.MakeLTRB(-50, -36, 50, 36), fill(["#f2e6c8", "#c8e0f0", "#f0c8c8", "#d0e8c0"][i % 4]))
                cv.drawRect(skia.Rect.MakeLTRB(-40, -24, 10, -14), fill("#3a3a5a", 0.6))
                cv.drawCircle(0, -36, 5, fill("#c8343c"))
        # the shelf lamp
        cv.drawCircle(120, 160, 420, fill("#ffe2a0", 0.25, blur=120))
    bg = to_bgr_float(s1)

    def draw(c2):
        with cam.layer(c2, 1.0):
            for p in st.get("people", ()):
                q = dict(p, t=t + p.get("t_off", 0.0))
                if q.get("kid"):
                    kid(c2, q["x"], q["y"], q.get("s", 0.6), q)
                else:
                    person(c2, q["x"], q["y"], q.get("s", 0.56), dict(q, arms="none"))
            # the desk over their laps
            c2.drawRect(skia.Rect.MakeLTRB(-600, RADIO_DESK - 120, 1700, RADIO_DESK), fill("#7a5032"))
            c2.drawRect(skia.Rect.MakeLTRB(-600, RADIO_DESK - 124, 1700, RADIO_DESK - 112), fill("#9a6a44"))
            c2.drawRect(skia.Rect.MakeLTRB(-600, RADIO_DESK, 1700, 2600), fill("#5a3a24"))
            for k in range(6):
                c2.drawLine(-600, RADIO_DESK + 40 + 60 * k, 1700, RADIO_DESK + 40 + 60 * k, stroke("#4a2e1c", 3, a=0.5))
            radio(c2, 860, RADIO_DESK - 270, 0.62, t=t, on=1.0, signal=st.get("signal", 0.0))
            telegraph_key(c2, st.get("key_x", 650), RADIO_DESK - 60, 0.5, press=st.get("press", 0.0))
            for p in st.get("people", ()):
                if not p.get("kid"):
                    q = dict(p, t=t + p.get("t_off", 0.0))
                    arms_only(c2, q["x"], q["y"], q.get("s", 0.56), q)
            for fn in st.get("fg", ()):
                fn(c2, t)
    img = over_premul(bg, R._people_layer(draw, (1.0, 0.96, 0.9), 0.25, key_at=cam.to_screen(1.0, 120, 300),
                                          key="#ffd89a"))
    return R._finish(img, dict(st, sepia=st.get("sepia", 0.85)), t, cam)


# ================================================================= the close-up bokeh
SS.BOKEH["xmas"] = (["#070a1c", "#121834"], ["#ff5a5a", "#ffb03a", "#4ae07a", "#5a9aff", "#ffe066"])
SS.BOKEH["sepia"] = (["#3a2818", "#4a3422"], ["#ffcf86", "#ffe9b0", "#ffb070"])
SS.BOKEH["hall"] = (["#3a2a1a", "#5a4026"], ["#ffe2a0", "#fff2c8", "#ffb070", "#ff6a5a"])
render_table = SS.render_table
