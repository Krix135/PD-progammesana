"""Sets, characters and props for "The Broken Cookies" (2D, vector, fully
procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands and finishing pass).  New here:

  people    Rosie, who bakes: a big auburn bun of curls in a red spotted
            headscarf, a cream apron with her name on it.  Milo, the regular
            (and the narrator): black mop, navy coat, a mustard scarf once it
            snows.  Arms are placed by where the hands go (two-link IK), and a
            hand can hold a cookie half.
  cookies   cookie(): eight kinds, drawn whole and then cut along a jagged
            line that depends only on the seed, so a left half and a right half
            with the same seed really are the same cookie and fit together.
  jar       jar(): the glass jar of halves; it can hold 0..80 of them.
  sets      render_set(): in the bakery (behind the counter, with the jar on
            the shelf | the door and the street | after closing).
            render_top(): the counter top or a table, close, with hands.
            render_shop(): the street outside a little bakery.
"""
import math
import os
import sys

import cv2
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in ("umbrella-girl", "paper-planes", "first-date", "lost-ring", "snow-heart", "last-bus", "night-shift",
            "rival", "red-thread", "library-book", "time-capsule", "wrong-number", "secret-santa", "blinking-lights",
            "last-train", "class-photos"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_photos as L  # noqa: E402
from toon_photos import SS, K, TC, C, PP, R  # noqa: E402,F401
import toon_world as WD  # noqa: E402
from toon_gfx import (ADD, W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01,  # noqa
                      lerp, lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke,
                      to_bgr_float, to_bgra_float, wobble)

_P, _mk, _sp, _hair_fill, text = SS._P, SS._mk, SS._sp, SS._hair_fill, SS.text
F_XBOLD, F_BOLD, HAND = SS.F_XBOLD, SS.F_BOLD, SS.CAVEAT
INK = "#4a2a1a"
N_DAYS = 80                         # mornings with a broken cookie

# ================================================================= people
ROSIE = _mk(C.MAYA, skin="#ecba95", skin_sh="#cf946e", skin_dk="#b0764f", blush="#ee7f6c",
            hair="#8e3d1f", hair_hi="#c8683a", hair_sh="#541f0e", brow="#6a2c16", lash="#2a120a",
            iris_top="#2a3a1c", iris_bot="#7c9a4a", lips="#c65a54", mouth="#5a1e22",
            top="#5b8f8a", top_sh="#427069", top_hi="#74aaa4", sleeve="#5b8f8a", sleeve_sh="#427069",
            scarf="#d23b36", kind="crew", inner="#f4f2ee")
MILO = _mk(C.BOY, skin="#efc39c", skin_sh="#d09c74", skin_dk="#b07d58", blush="#e8836a",
           hair="#22202a", hair_hi="#54506a", hair_sh="#0e0c14", brow="#1c1820", lash="#0e0c10",
           iris_top="#1e1410", iris_bot="#64442a", lips="#bc7560", mouth="#4a1c1c",
           top="#2f4468", top_sh="#20304c", top_hi="#435c86", sleeve="#2f4468", sleeve_sh="#20304c",
           inner="#e9e4d8", kind="open", jacket="#2f4468", jacket_sh="#20304c", bobble="#000", scrunchie="#000")
SS.CAST.update({"rosie": dict(P=ROSIE, female=True, sw=0.94), "milo": dict(P=MILO, female=False, sw=1.04)})
SWEATERS = {"teal": "#5b8f8a", "plum": "#8a5a86", "mustard": "#d09a35", "red": "#b8433c", "blue": "#5474a8",
            "green": "#5f8a4e"}


def _rosie_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    _sp(cv, c, s, [(-60 + dx, -40), (-66 + dx, 14), (-52, 44), (0, 34), (52, 44), (66 + dx, 14), (60 + dx, -40),
                   (dx, -100)], fill(P["hair_sh"]))


def _rosie_front(cv, c, s, P, st):
    """a cloud of curls piled on top, tied in a red spotted scarf; two loose curls"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    bx, by = dx * 0.6, -142 + math.sin(t * 2.2) * 1.4
    pf = _hair_fill(c, s, P, -206, -88)
    for i in range(16):
        a, r = i * 2.4, 42 * (i / 16) ** 0.5
        cv.drawPath(ellipse(*_P(c, s, bx + r * 1.25 * math.cos(a), by + r * math.sin(a)), 25 * s, 23 * s), pf)
    for i in range(15):                 # the curls: little spirals
        a, r = i * 2.4 + 0.5, 46 * (i / 15) ** 0.5
        x, y = bx + r * 1.25 * math.cos(a), by + r * math.sin(a)
        p = skia.Path()
        for k in range(9):
            q, rr = k * 0.75 + i, 11 - k * 1.0
            (p.moveTo if k == 0 else p.lineTo)(*_P(c, s, x + rr * math.cos(q), y + rr * math.sin(q)))
        cv.drawPath(p, stroke(P["hair_hi"] if i % 2 else P["hair_sh"], 2.0 * s, a=0.55))
    hp = _hair_fill(c, s, P, -110, 20)
    _sp(cv, c, s, [(-55 + dx * 0.4, 0), (-62 + dx * 0.5, -46), (-44 + dx * 0.8, -88), (dx, -102),
                   (44 + dx * 0.9, -88), (62 + dx * 0.5, -46), (55 + dx * 0.3, 0), (50 + dx * 0.5, -32),
                   (30 + dx, -54), (6 + dx, -46), (-22 + dx, -58), (-50 + dx * 0.5, -30)], hp, 0.45)
    # the headscarf: a band across, a knot with two ends
    band = spline([_P(c, s, x + dx * k, y) for x, y, k in
                   ((-62, -52, 0.5), (-46, -84, 0.8), (0, -98, 1), (46, -84, 0.9), (62, -52, 0.5), (58, -36, 0.5),
                    (40, -62, 0.9), (0, -73, 1), (-40, -62, 0.8), (-58, -36, 0.5))], tension=0.42)
    cv.drawPath(band, fill(P["scarf"]))
    cv.save()
    cv.clipPath(band, doAntiAlias=True)
    for i in range(-4, 5):
        for j in (0, 1):
            x = i * 15 + 7 * j
            y = -92 + 0.0125 * x * x + 13 * j
            cv.drawCircle(*_P(c, s, x + dx, y), 2.8 * s, fill("#fff4e4"))
    cv.restore()
    kx, ky = 26 + dx, -94
    for ex, ey in ((56, -122), (62, -92)):
        cv.drawPath(spline([_P(c, s, kx, ky), _P(c, s, (kx + ex + dx) / 2, ey - 8), _P(c, s, ex + dx, ey),
                            _P(c, s, (kx + ex + dx) / 2 + 4, ey + 9)], tension=0.4), fill(P["scarf"]))
    cv.drawPath(ellipse(*_P(c, s, kx, ky), 9 * s, 8 * s), fill(shade(P["scarf"], 0.8)))
    for sd in (-1, 1):                  # loose curls in front of the ears
        if sd * turn > 0.5:
            continue
        p = skia.Path()
        for k in range(16):
            y = -26 + k * 4.4
            x = sd * 56 + dx * 0.35 + 5.5 * math.sin(k * 0.95 + sd) + math.sin(t * 2 + sd) * 0.05 * k
            (p.moveTo if k == 0 else p.lineTo)(*_P(c, s, x, y))
        cv.drawPath(p, stroke(P["hair_sh"], 8 * s))
        cv.drawPath(p, stroke(P["hair"], 5.6 * s))
    if st.get("flour", 0) > 0:          # flour on her cheek
        cv.drawPath(ellipse(*_P(c, s, -30 + dx, 20), 9 * s, 5 * s), fill("#ffffff", 0.75, blur=2 * s))
        cv.drawPath(ellipse(*_P(c, s, -24 + dx, 27), 5 * s, 3 * s), fill("#ffffff", 0.7, blur=1.4 * s))


def _milo_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-60 + dx, -40), (-62 + dx, 6), (-54, 34), (-30, 42), (30, 42), (54, 34), (62 + dx, 6),
                   (60 + dx, -40), (dx, -100)], fill(P["hair_sh"]))


def _milo_front(cv, c, s, P, st):
    """black, thick, never combed: a side-swept fringe and a few tufts that stand up"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    wet = st.get("wet", 0.0)
    hp = _hair_fill(c, s, P, -122, 6)
    up = 1 - 0.45 * wet
    crown = [(-59, 2), (-66, -30), (-65, -62), (-56, -84), (-58, -98 * up - 8), (-40, -101), (-30, -120 * up - 8),
             (-14, -110), (4, -126 * up - 6), (14, -112), (34, -118 * up - 4), (40, -100), (58, -96), (58, -78),
             (66, -58), (66, -28), (59, 2)]
    fringe = [(54, -22), (48, -34), (40, -20 + 8 * wet), (30, -38), (16, -16 + 8 * wet), (6, -40),
              (-10, -14 + 8 * wet), (-20, -40), (-34, -18 + 8 * wet), (-42, -40), (-52, -20)]
    path = skia.Path()
    pts = [(x + dx * (0.5 if abs(x) > 50 else 0.95), y) for x, y in crown + fringe]
    path.moveTo(*_P(c, s, *pts[0]))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        path.quadTo(*_P(c, s, (x0 + x1) / 2 + 5, (y0 + y1) / 2 - 3), *_P(c, s, x1, y1))
    path.close()
    cv.drawPath(path, hp)
    cv.drawPath(path, stroke(P["hair"], 3 * s))
    for x0, y0, x1, y1 in ((20, -104, 40, -24), (6, -106, 16, -22), (-8, -104, -9, -20), (-24, -100, -33, -24),
                           (-40, -88, -50, -28), (40, -92, 54, -30)):
        ln = skia.Path()
        ln.moveTo(*_P(c, s, x0 + dx, y0))
        ln.quadTo(*_P(c, s, (x0 + x1) / 2 + dx - 8, (y0 + y1) / 2), *_P(c, s, x1 + dx, y1))
        cv.drawPath(ln, stroke(P["hair_hi"], 1.8 * s, a=0.4))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -40 + dx, -82))
    sh.quadTo(*_P(c, s, dx, -100), *_P(c, s, 38 + dx, -84))
    cv.drawPath(sh, stroke(P["hair_hi"], 7 * s, a=0.45 + 0.3 * wet, blur=2 * s))
    if wet > 0:                         # drips
        for i in range(5):
            u = (t * 0.9 + hash01(i, 5)) % 1.0
            cv.drawPath(ellipse(*_P(c, s, -52 + 26 * i + dx, -16 + 90 * u * u), 2.2 * s, 4.2 * s),
                        fill("#d6ecff", 0.9 * (1 - u)))


def _milo_from_behind(cv, c, s, P, st):
    t = st.get("t", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    bot = st.get("bot", 440)
    pts = [(-36, 84 + by), (-92, 104 + by), (-128, 164 + by), (-130, bot - 40), (-126, bot), (0, bot + 4), (126, bot),
           (130, bot - 40), (128, 164 + by), (92, 104 + by), (36, 84 + by)]
    cv.drawPath(spline([_P(c, s, *q) for q in pts], tension=0.4),
                fill(P["top"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [P["top_hi"], P["top"], P["top_sh"]])))
    cv.drawLine(*_P(c, s, 0, 130), *_P(c, s, 0, bot), stroke(P["top_sh"], 2.4 * s, a=0.8))
    for q in (-1, 1):
        a_ = skia.Path()
        a_.moveTo(*_P(c, s, q * 104, 156 + by))
        a_.lineTo(*_P(c, s, q * 142, 300))
        a_.lineTo(*_P(c, s, q * 134, 440))
        cv.drawPath(a_, stroke(P["top_sh"], 52 * s))
        cv.drawPath(a_, stroke(P["top"], 44 * s))
    cv.drawPath(rrect(*_P(c, s, -21, 34), 42 * s, 60 * s, 12 * s), fill(P["skin_sh"]))
    for q in (-1, 1):
        cv.drawPath(ellipse(*_P(c, s, q * 55, 8), 9 * s, 16 * s), fill(P["skin_sh"]))
    cv.drawPath(spline([_P(c, s, *q) for q in ((-60, 78 + by), (0, 92 + by), (60, 78 + by), (66, 116 + by),
                                               (0, 130 + by), (-66, 116 + by))], tension=0.35),
                fill("#dba435" if st.get("scarf") else P["top_sh"]))
    hair = [(-57, 6), (-62, -36), (-58, -72), (-46, -92), (-50, -106), (-28, -108), (-12, -120), (2, -110), (22, -118),
            (30, -104), (48, -100), (50, -84), (60, -64), (62, -34), (57, 6), (46, 34), (36, 50), (30, 44), (20, 58),
            (8, 48), (-4, 60), (-14, 48), (-26, 57), (-34, 44), (-46, 34)]
    cv.drawPath(spline([_P(c, s, *q) for q in hair], tension=0.3), _hair_fill(c, s, P, -122, 60))
    for i in range(9):
        x = -48 + 12 * i
        ln = skia.Path()
        ln.moveTo(*_P(c, s, x * 0.35 + 4, -86))
        ln.quadTo(*_P(c, s, x * 1.1, -30), *_P(c, s, x * 0.9, 34))
        cv.drawPath(ln, stroke(P["hair_hi"], 1.8 * s, a=0.3))
    return {"head": c}


def _apron(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    col, sh = "#f6ecd8", "#d9c8a8"
    for sd in (-1, 1):
        cv.drawLine(*_P(c, s, sd * 52 + dx, 176), *_P(c, s, sd * 40 + dx, 92 + by), stroke(sh, 17 * s, cap="butt"))
        cv.drawLine(*_P(c, s, sd * 52 + dx, 176), *_P(c, s, sd * 40 + dx, 92 + by), stroke(col, 13 * s, cap="butt"))
    bib = spline([_P(c, s, x + dx, y) for x, y in ((-62, 168), (-66, 260), (-104, 320), (-108, bot + 4),
                                                    (108, bot + 4), (104, 320), (66, 260), (62, 168))], tension=0.2)
    cv.drawPath(bib, fill(col, shader=lin(_P(c, s, 0, 160), _P(c, s, 0, bot), ["#fffaf0", col, sh])))
    cv.drawPath(bib, stroke(sh, 2 * s))
    cv.drawLine(*_P(c, s, -104 + dx, 322), *_P(c, s, 104 + dx, 322), stroke(sh, 7 * s))
    for i in range(6):                  # floury fingerprints
        cv.drawPath(ellipse(*_P(c, s, -70 + 28 * i + dx, 350 + 34 * hash01(i, 2)), 10 * s, 6 * s),
                    fill("#ffffff", 0.8, blur=2 * s))
    with Xf(cv, *_P(c, s, -30 + dx, 204), rot=-3, s=s):
        cv.drawPath(rrect(-33, -15, 66, 30, 6), fill("#ffffff"))
        cv.drawPath(rrect(-33, -15, 66, 30, 6), stroke("#d23b36", 2.4))
        text(cv, "Rosie", 0, 9, HAND, 28, "#7a2a20")


def _scarf(cv, c, s, dx, by, col="#dba435"):
    sh = shade(col, 0.78)
    cv.drawPath(spline([_P(c, s, 14 + dx, 104 + by), _P(c, s, 52 + dx, 110 + by), _P(c, s, 62 + dx, 260),
                        _P(c, s, 26 + dx, 268)], tension=0.25), fill(sh))
    for k in range(5):
        cv.drawLine(*_P(c, s, 28 + 8 * k + dx, 266), *_P(c, s, 28 + 8 * k + dx, 282), stroke(sh, 4 * s))
    for w_, yy, cc in ((74, 100, sh), (70, 90, col)):
        cv.drawPath(spline([_P(c, s, -w_ + dx, yy - 14 + by), _P(c, s, 0 + dx, yy + 4 + by),
                            _P(c, s, w_ + dx, yy - 14 + by), _P(c, s, w_ - 6 + dx, yy + 14 + by),
                            _P(c, s, dx, yy + 28 + by), _P(c, s, -w_ + 6 + dx, yy + 14 + by)], tension=0.4), fill(cc))
    for k in range(-5, 6):
        cv.drawLine(*_P(c, s, 12 * k + dx, 92 + by), *_P(c, s, 13 * k + dx, 112 + by), stroke(sh, 2 * s, a=0.5))


def _ik(a, b, sd):
    """the elbow between shoulder a and hand b; it points out and down (sd: side).
    The closer the hand, the more the arm is foreshortened."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1e-3, math.hypot(dx, dy))
    l1 = l2 = min(170.0, max(96.0, 0.5 * d + 26))
    if d >= l1 + l2 - 2:
        k = l1 / (l1 + l2)
        return (a[0] + dx * k, a[1] + dy * k)
    d = max(d, abs(l1 - l2) + 2)
    q = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - q * q))
    ux, uy = dx / d, dy / d
    c1 = (a[0] + ux * q - uy * h, a[1] + uy * q + ux * h)
    c2 = (a[0] + ux * q + uy * h, a[1] + uy * q - ux * h)
    return max((c1, c2), key=lambda e: sd * e[0] * 1.0 + e[1] * 0.8)


def _arms(cv, c, s, P, st, key, dx, by, out):
    """hands where st hl / hr say: (x, y[, open, rot]) in body units (the neck is
    y 86, the waist 440), None: hanging down.  held: [dict(hand 'l'|'r', plus
    cookie() keys, r, off)] or [dict(hand, fn(cv, x, y, s))]"""
    sw = SS.CAST[key]["sw"]
    sl, sl_sh = P["sleeve"], P["sleeve_sh"]
    pos = {}
    order = st.get("arm_order", (-1, 1))
    for sd in order:
        hd = st.get("hl" if sd < 0 else "hr")
        a = (sd * 100 * sw + dx, 152 + by)
        if hd is None:
            hd = (sd * 138, 455, 0.3, sd * 176)
        hx, hy = hd[0] + dx, hd[1]
        e = _ik(a, (hx, hy), sd)
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, hx, hy))
        cv.drawPath(p, stroke(sl_sh, 52 * s, cap="round"))
        cv.drawPath(p, stroke(sl, 44 * s, cap="round"))
        rot = hd[3] if len(hd) > 3 else math.degrees(math.atan2(hx - e[0], -(hy - e[1])))
        pos[sd] = (hx, hy, rot, hd[2] if len(hd) > 2 else 0.3)
    for h_ in st.get("held", ()):
        sd = -1 if h_["hand"] == "l" else 1
        hx, hy, rot, _ = pos[sd]
        off = h_.get("off", 84)
        ang = math.radians(rot)
        q = _P(c, s, hx + off * math.sin(ang) + h_.get("ox", 0), hy - off * math.cos(ang) + h_.get("oy", 0))
        if "fn" in h_:
            h_["fn"](cv, q[0], q[1], s)
        else:
            cookie(cv, q[0], q[1], h_.get("r", 58) * s, h_.get("kind", "choc"), h_.get("seed", 1),
                   half=h_.get("half"), rot=h_.get("rot", 0.0), a=h_.get("a", 1.0), bite=h_.get("bite", 0.0),
                   shadow=False)
    for sd, (hx, hy, rot, op) in pos.items():
        PP.hand(cv, *_P(c, s, hx, hy), s * 0.95, rot, P, open_k=op, flip=sd > 0)
        out["hl" if sd < 0 else "hr"] = _P(c, s, hx, hy)


def person(cv, x, y, s, st):
    """Rosie or Milo from the waist up, the face centred on (x, y), s the scale.
    st: who, sweater, scarf (0/1), wet, flour, hl/hr/held, view 'back', and the
    face keys of toon_chars (turn, look, lookv, smile, mouth, brow, blush, ...)"""
    who = st.get("who", "rosie")
    female = who == "rosie"
    P = dict(SS.CAST[who]["P"])
    if female and st.get("sweater"):
        P.update(L._shades(SWEATERS[st["sweater"]]))
    t = st.get("t", 0.0)
    st = dict(st, female=female, age=20)
    st.setdefault("blink", blink_curve(t + (1.7 if female else 0.4), 2.9))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    out = {}
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    c = (x, y + st.get("bounce", 0.0))
    sw = SS.CAST[who]["sw"]
    if st.get("view") == "back":
        return _milo_from_behind(cv, c, s, P, st)
    (_rosie_back if female else _milo_back)(cv, c, s, P, st)
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 54 * s, 12 * s), fill(P["skin_sh"]))
    L._torso_kid(cv, c, s, P, dx, by, st, sw)
    if female:
        _apron(cv, c, s, P, dx, by, st)
    elif st.get("scarf"):
        _scarf(cv, c, s, dx, by)
    if not female:
        for sd in (-1, 1):
            if sd * turn < 0.35:
                cv.drawPath(ellipse(*_P(c, s, sd * 53 + dx * 0.2, 6), 9 * s, 16 * s), fill(P["skin_sh"]))
    pv = _P(c, s, dx * 0.5, 60)
    with Xf(cv, *pv, rot=st.get("tilt", 0.0)):
        cv.translate(-pv[0], -pv[1])
        C.head(cv, c, s, P, st, female=female)
        if st.get("grin", 0) > 0:
            L._grin(cv, c, s, P, st, "")
        elif st.get("mouth", 0) > 0.3:
            L._teeth(cv, c, s, P, st, female, "")
        (_rosie_front if female else _milo_front)(cv, c, s, P, st)
        if st.get("tear", 0.0) > 0.4:
            K.D._tear_track(cv, c, s, st)
    _arms(cv, c, s, P, st, who, dx, by, out)
    out["head"] = c
    return out


# ================================================================= cookies
KINDS = {  # dough, edge, chip kind
    "choc": ("#d9a05a", "#a8682e", "chips"),
    "ginger": ("#b8682e", "#7e3f18", "cracks"),
    "oat": ("#cfa066", "#966a38", "raisins"),
    "double": ("#5a3524", "#331a10", "white"),
    "sugar": ("#ecc98c", "#c1924e", "icing"),
    "snow": ("#c98d4e", "#8e5a2c", "powder"),
    "jam": ("#e2b26c", "#b07c3a", "jam"),
    "gman": ("#b8692f", "#7c3f1a", "man"),
}
ORDER = ("choc", "ginger", "oat", "double", "sugar", "choc", "snow", "jam", "choc", "gman", "oat", "sugar")


def _break(seed, r):
    """the jagged line the cookie broke along, top to bottom: only the seed decides"""
    pts = [(r * 0.2 * (hash01(seed, 71) - 0.5), -1.25 * r)]
    for i in range(1, 12):
        y = lerp(-1.02, 1.02, i / 12)
        pts.append((r * (0.17 * (hash01(seed, i, 72) - 0.5) + 0.05 * (1 if i % 2 else -1)), y * r))
    pts.append((r * 0.2 * (hash01(seed, 73) - 0.5), 1.25 * r))
    return pts


def _outline(kind, seed, r):
    if kind == "man":
        p = skia.Path()
        p.addPath(ellipse(0, -0.56 * r, 0.4 * r, 0.4 * r))
        for el in ((0, 0.12, 0.36, 0.5), (0, 0.5, 0.36, 0.3)):
            p.addPath(ellipse(el[0] * r, el[1] * r, el[2] * r, el[3] * r))
        for sd in (-1, 1):
            for x0, y0, x1, y1, w in ((0.2, -0.05, 0.78, -0.12, 0.17), (0.18, 0.55, 0.42, 0.92, 0.19)):
                for k in range(7):
                    u = k / 6
                    p.addPath(ellipse(sd * lerp(x0, x1, u) * r, lerp(y0, y1, u) * r, w * r, w * r))
        p.setFillType(skia.PathFillType.kWinding)
        return p
    pts = []
    for i in range(22):
        a = 2 * math.pi * i / 22
        rr = r * (1 + 0.035 * (hash01(seed, i, 74) - 0.5) * 2)
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return spline(pts, tension=0.5)


def cookie(cv, x, y, r, kind="choc", seed=1, half=None, rot=0.0, a=1.0, bite=0.0, shadow=True, ghost=0.0):
    """a cookie of radius r; half -1: the left half, 1: the right half, None:
    whole.  bite 0..1: bites out of the round edge.  ghost: only a dashed outline"""
    dough, edge, deco = KINDS[kind]
    with Xf(cv, x, y, rot=rot):
        body = _outline("man" if kind == "gman" else "", seed, r)
        br = _break(seed, r)
        if half:
            hp = skia.Path()
            hp.moveTo(half * 1.6 * r, -1.25 * r)
            for q in br:
                hp.lineTo(*q)
            hp.lineTo(half * 1.6 * r, 1.25 * r)
            hp.close()
            shape = skia.Op(body, hp, skia.PathOp.kIntersect_PathOp) or body
        else:
            shape = body
        if bite > 0:
            for i in range(3):
                ba = math.radians((0 if (half or 1) > 0 else 180) - 34 + 34 * i)
                br_ = 0.3 * r * clamp(bite * 3 - i)
                if br_ > 1:
                    shape = skia.Op(shape, ellipse(0.98 * r * math.cos(ba), 0.98 * r * math.sin(ba), br_, br_),
                                    skia.PathOp.kDifference_PathOp) or shape
        if ghost > 0:
            pt = stroke("#ffffff", max(3, 0.045 * r), a=ghost)
            pt.setPathEffect(skia.DashPathEffect.Make([0.16 * r, 0.12 * r], 0))
            cv.drawPath(shape, pt)
            return
        if shadow:
            cv.save()
            cv.translate(0.05 * r, 0.09 * r)
            cv.drawPath(shape, fill("#2a1408", 0.34 * a, blur=0.06 * r))
            cv.restore()
        cv.save()
        cv.clipPath(shape, doAntiAlias=True)
        cv.drawPaint(fill(dough, a, shader=rad((-0.2 * r, -0.28 * r), 1.35 * r,
                                               [mix(dough, "#ffffff", 0.24), dough, mix(dough, edge, 0.75), edge],
                                               [0, 0.45, 0.82, 1])))
        for i in range(26):                 # dimples
            ang, q = 6.28 * hash01(seed, i, 80), r * 0.92 * hash01(seed, i, 81) ** 0.5
            cv.drawPath(ellipse(q * math.cos(ang), q * math.sin(ang), 0.05 * r, 0.03 * r),
                        fill(edge if i % 2 else mix(dough, "#ffffff", 0.35), 0.35 * a))
        spots = []
        for i in range(60):
            if len(spots) >= 11:
                break
            ang, q = 6.28 * hash01(seed, i, 82), r * 0.8 * hash01(seed, i, 83) ** 0.5
            pt = (q * math.cos(ang), q * math.sin(ang))
            if all(math.hypot(pt[0] - o[0], pt[1] - o[1]) > 0.33 * r for o in spots):
                spots.append(pt)
        if deco in ("chips", "white"):
            cc = "#3e2014" if deco == "chips" else "#f6ead6"
            for i, (sx, sy) in enumerate(spots):
                z = r * (0.12 + 0.05 * hash01(seed, i, 84))
                blob = spline([(sx + z * (1 + 0.25 * hash01(seed, i, k, 85)) * math.cos(k * 1.05),
                                sy + z * (0.85 + 0.25 * hash01(seed, i, k, 86)) * math.sin(k * 1.05))
                               for k in range(6)])
                cv.drawPath(blob, fill(cc, a))
                cv.drawPath(ellipse(sx - z * 0.3, sy - z * 0.35, z * 0.32, z * 0.2), fill("#ffffff", 0.35 * a))
        elif deco == "raisins":
            for i, (sx, sy) in enumerate(spots):
                cv.drawPath(ellipse(sx, sy, 0.1 * r, 0.07 * r), fill("#4a2430", a))
            for i in range(26):
                ang, q = 6.28 * hash01(seed, i, 87), r * 0.88 * hash01(seed, i, 88) ** 0.5
                with Xf(cv, q * math.cos(ang), q * math.sin(ang), rot=180 * hash01(seed, i, 89)):
                    cv.drawPath(ellipse(0, 0, 0.1 * r, 0.045 * r), fill("#f0d8a4", 0.75 * a))
        elif deco == "cracks":
            for i in range(9):
                p = skia.Path()
                ang, q = 0.7 * i, r * (0.25 + 0.6 * hash01(seed, i, 90))
                p.moveTo(q * math.cos(ang), q * math.sin(ang))
                p.quadTo(q * math.cos(ang + 0.35) * 1.1, q * math.sin(ang + 0.35) * 0.9,
                         q * math.cos(ang + 0.7), q * math.sin(ang + 0.7))
                cv.drawPath(p, stroke(edge, 0.035 * r, a=0.8 * a))
            for i in range(46):
                ang, q = 6.28 * hash01(seed, i, 91), r * 0.92 * hash01(seed, i, 92) ** 0.5
                cv.drawCircle(q * math.cos(ang), q * math.sin(ang), 0.018 * r, fill("#fff4dc", 0.9 * a))
        elif deco == "icing":
            pts = [(r * (0.74 + 0.06 * hash01(seed, i, 93)) * math.cos(i * 0.4833),
                    r * (0.74 + 0.06 * hash01(seed, i, 93)) * math.sin(i * 0.4833)) for i in range(13)]
            cv.drawPath(spline(pts), fill("#f59ab4", a))
            cv.drawPath(ellipse(-0.28 * r, -0.38 * r, 0.22 * r, 0.1 * r), fill("#ffffff", 0.35 * a))
            for i in range(26):
                ang, q = 6.28 * hash01(seed, i, 94), 0.66 * r * hash01(seed, i, 95) ** 0.5
                with Xf(cv, q * math.cos(ang), q * math.sin(ang), rot=180 * hash01(seed, i, 96)):
                    cv.drawLine(-0.045 * r, 0, 0.045 * r, 0,
                                stroke(("#ffffff", "#ffd84a", "#5ac8e8", "#7ad07a")[i % 4], 0.04 * r, a=a))
        elif deco == "powder":
            for i in range(16):
                ang, q = 6.28 * hash01(seed, i, 97), r * 0.75 * hash01(seed, i, 98) ** 0.5
                cv.drawPath(ellipse(q * math.cos(ang), q * math.sin(ang), 0.24 * r, 0.17 * r),
                            fill("#ffffff", 0.55 * a))
        elif deco == "jam":
            cv.drawPath(ellipse(0, 0, 0.46 * r, 0.44 * r), fill("#8e1424", a))
            cv.drawPath(ellipse(0, 0, 0.41 * r, 0.39 * r), fill("#c8263a", a))
            cv.drawPath(ellipse(-0.14 * r, -0.16 * r, 0.12 * r, 0.06 * r), fill("#ffffff", 0.5 * a))
        elif deco == "man":
            wh = fill("#fff8ec", a)
            for sd in (-1, 1):
                cv.drawCircle(sd * 0.14 * r, -0.62 * r, 0.05 * r, wh)
                cv.drawLine(sd * 0.68 * r, -0.3 * r, sd * 0.72 * r, 0.05 * r, stroke("#fff8ec", 0.045 * r, a=a))
                cv.drawLine(sd * 0.22 * r, 0.8 * r, sd * 0.52 * r, 0.66 * r, stroke("#fff8ec", 0.045 * r, a=a))
            m = skia.Path()
            m.moveTo(-0.16 * r, -0.46 * r)
            m.quadTo(0, -0.33 * r, 0.16 * r, -0.46 * r)
            cv.drawPath(m, stroke("#fff8ec", 0.045 * r, a=a))
            for k in range(3):
                cv.drawCircle(0, (-0.08 + 0.24 * k) * r, 0.06 * r, fill(("#d23b36", "#3a9a5a", "#d23b36")[k], a))
        if half:                            # the crumbly broken face, lighter than the crust
            p = skia.Path()
            for i, q in enumerate(br):
                (p.moveTo if i == 0 else p.lineTo)(*q)
            cv.drawPath(p, stroke(mix(dough, "#fff0cc", 0.6), 0.13 * r, a=a, cap="butt"))
            for i in range(14):
                q = br[1 + i % 11]
                cv.drawCircle(q[0] + half * 0.05 * r * hash01(seed, i, 99), q[1] + 0.12 * r * hash01(seed, i, 100),
                              0.022 * r, fill(edge, 0.7 * a))
        cv.restore()
        cv.drawPath(shape, stroke(shade(edge, 0.8), max(1.0, 0.018 * r), a=0.55 * a))


def crumbs(cv, x, y, r, k, seed=0, n=16, col="#c98d4a", spread=1.0, ground=None):
    """crumbs thrown out by a snap; k: seconds since it"""
    if k <= 0:
        return
    for i in range(n):
        ang = -math.pi * hash01(seed, i, 101)
        v = (200 + 460 * hash01(seed, i, 102)) * spread
        px, py = x + math.cos(ang) * v * k, y + math.sin(ang) * v * k + 1500 * k * k
        if ground is not None and py > ground:
            py = ground + 6 * hash01(seed, i, 103)
            tl = 0.35 + 0.2 * hash01(seed, i, 105)
            px = x + math.cos(ang) * v * min(k, tl)
        cv.drawCircle(px, py, r * (0.4 + 0.8 * hash01(seed, i, 104)), fill(col if i % 3 else "#8e5a2c"))


# ================================================================= tags, bag, cup, jar
def tag(cv, x, y, s, rot=0.0, day="MON · NOV 3", note="Rain.", k=1.0, k2=1.0, a=1.0, string=None, size=56):
    """a kraft tag, its hole at (x, y), hanging down; day and note write themselves on"""
    if string:
        p = skia.Path()
        p.moveTo(*string)
        p.quadTo((string[0] + x) / 2 + 12, max(string[1], y) + 6, x, y)
        cv.drawPath(p, stroke("#c23a34", 5 * s, a=a))
    with Xf(cv, x, y, rot=rot, s=s):
        shape = poly([(-60, -26), (60, -26), (150, 40), (150, 290), (-150, 290), (-150, 40)])
        cv.save()
        cv.translate(8, 12)
        cv.drawPath(shape, fill("#2a1408", 0.3 * a, blur=10))
        cv.restore()
        cv.drawPath(shape, fill("#e6c795", a, shader=lin((0, -20), (0, 290), ["#f0d6a8", "#dfbd86"])))
        cv.drawPath(shape, stroke("#b08a54", 3, a=a))
        cv.drawCircle(0, 2, 13, fill("#a8542e", a))
        cv.drawCircle(0, 2, 7, fill("#4a2414", a))
        for txt, yy, sz, kk, col in ((day, 118, size, k, INK), (note, 208, size * 1.12, k2, "#b02c2c")):
            n = int(round(len(txt) * clamp(kk)))
            if n:
                w = R._font(HAND, sz).measureText(txt)
                z = min(1.0, 272 / max(1, w))
                text(cv, txt[:n], -w * z / 2, yy, HAND, sz * z, col, a=a, align="left")


def bag(cv, x, y, s, a=1.0, rot=0.0, open_k=1.0, logo=True):
    """a small paper bakery bag, its bottom centre at (x, y)"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-128, -340, 270, 352, 8), fill("#2a1408", 0.28 * a, blur=14))
        if open_k > 0:
            cv.drawPath(poly([(-118, -330), (-96, -356), (100, -356), (124, -330)]), fill("#8a6a42", a))
        zz = [(-125, 0), (-125, -330)] + [(-125 + 250 * i / 20, -330 - (9 if i % 2 else 0)) for i in range(21)] + [
            (125, 0)]
        cv.drawPath(poly(zz), fill("#f3e3c4", a, shader=lin((-125, 0), (125, 0), ["#e4cfa6", "#fbeed4", "#dcc496"])))
        cv.drawLine(-70, -326, -78, -4, stroke("#c8ae7e", 2, a=0.6 * a))
        if logo:
            cookie(cv, 0, -205, 44, "choc", 3, a=a, shadow=False)
            text(cv, "corner crumb", 0, -100, HAND, 44, "#a8402e", a=a)


def cup(cv, x, y, s, a=1.0, rot=0.0, name="Milo", steam=0.0, t=0.0):
    """a takeaway coffee, its base at (x, y)"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-60, -20, 130, 34, 14), fill("#2a1408", 0.25 * a, blur=10))
        cv.drawPath(poly([(-70, -230), (70, -230), (56, 0), (-56, 0)]), fill("#fbf6ec", a, shader=lin(
            (-70, 0), (70, 0), ["#e6dccb", "#fffaf0", "#d8ccb8"])))
        cv.drawPath(poly([(-67, -178), (67, -178), (60, -58), (-60, -58)]), fill("#c8453c", a))
        cv.drawPath(rrect(-80, -262, 160, 36, 10), fill("#4a3428", a))
        cv.drawPath(rrect(-68, -276, 136, 20, 8), fill("#5e4434", a))
        text(cv, name, 0, -98, HAND, 58, "#fff6e4", a=a)
    if steam > 0:
        for i in range(3):
            u = (t * 0.45 + i / 3) % 1.0
            cv.drawPath(ellipse(x + 24 * math.sin(t * 2 + i * 2) * s, y - (280 + 170 * u) * s, 30 * s * (1 + u),
                                40 * s * (1 + u)), fill("#ffffff", 0.2 * steam * (1 - u), blur=14 * s))


TAG_NOTES = [("TUE · NOV 4", "He came back!"), ("WED · NOV 12", "He laughed."), ("THU · DEC 4", "First snow."),
             ("WED · DEC 24", "He wore a tie."), ("FRI · JAN 9", "New scarf."), ("TUE · JAN 20", "Bad day. Extra big."),
             ("FRI · FEB 13", "Almost told him.")]


def _jar_slots():
    out = []
    for i in range(N_DAYS):
        row, col = divmod(i, 7)
        x = -192 + 64 * col + (24 if row % 2 else 0) + 22 * (hash01(i, 110) - 0.5)
        y = -56 - 43 * row + 16 * (hash01(i, 111) - 0.5)
        out.append((x, y, 360 * hash01(i, 112)))
    return out


_JAR = _jar_slots()


def jar(cv, x, y, s, n=N_DAYS, t=0.0, a=1.0, label=True, glow=0.0, lid=1.0, rattle=0.0, tags=True):
    """the jar, standing on (x, y): 520 wide, 660 tall; n halves in it (the last
    ones drop in); lid 1: on, 0: lifted away"""
    with Xf(cv, x, y, rot=rattle * 1.6 * math.sin(t * 50), s=s):
        if glow > 0:
            cv.drawCircle(0, -310, 560, fill("#ffd27a", 0.5 * glow, shader=rad(
                (0, -310), 560, [(1.0, 0.82, 0.45, 0.75 * glow), (1.0, 0.82, 0.45, 0.0)])))
        cv.drawPath(ellipse(0, 4, 270, 26), fill("#2a1408", 0.4 * a, blur=12))
        body = spline([(-250, -30), (-256, -300), (-246, -520), (-196, -590), (-184, -640), (184, -640), (196, -590),
                       (246, -520), (256, -300), (250, -30), (190, 0), (-190, 0)], tension=0.28)
        cv.drawPath(body, fill("#d8ecec", 0.34 * a))
        cv.save()
        cv.clipPath(body, doAntiAlias=True)
        for i in range(int(n)):
            sx, sy, rot = _JAR[i]
            cookie(cv, sx, sy, 60, ORDER[i % len(ORDER)], 200 + i, half=1, rot=rot, shadow=False, a=a)
            if tags and i % 3 == 1:
                with Xf(cv, sx + 4, sy + 8, rot=-26 + 52 * hash01(i, 113)):
                    cv.drawLine(0, -16, 0, 0, stroke("#c23a34", 3))
                    cv.drawPath(poly([(-9, 0), (9, 0), (19, 9), (19, 48), (-19, 48), (-19, 9)]), fill("#ecd0a0", a))
                    cv.drawPath(poly([(-9, 0), (9, 0), (19, 9), (19, 48), (-19, 48), (-19, 9)]),
                                stroke("#a8804a", 1.6, a=a))
                    for q in (22, 34):
                        cv.drawLine(-12, q, 11, q - 1, stroke("#5a3420", 2.6, a=0.8 * a))
        cv.drawRect(skia.Rect.MakeLTRB(-270, -660, 270, 10), fill("#ffffff", a, shader=lin(
            (-256, 0), (256, 0), [(1, 1, 1, 0.42 * a), (1, 1, 1, 0.02), (1, 1, 1, 0.0), (0.5, 0.65, 0.7, 0.28 * a)],
            [0, 0.18, 0.75, 1])))
        cv.restore()
        cv.drawPath(body, stroke("#f4ffff", 7, a=0.75 * a))
        cv.drawPath(body, stroke("#7a9a9a", 2, a=0.6 * a))
        cv.drawPath(rrect(-216, -500, 26, 330, 13), fill("#ffffff", 0.6 * a))
        cv.drawPath(rrect(-216, -146, 26, 40, 13), fill("#ffffff", 0.5 * a))
        if label:
            cv.drawPath(rrect(-136, -262, 272, 140, 14), fill("#fffaf0", 0.97 * a))
            cv.drawPath(rrect(-136, -262, 272, 140, 14), stroke("#c23a34", 5, a=a))
            text(cv, "the other", 0, -202, HAND, 64, INK, a=a)
            text(cv, "halves", 0, -146, HAND, 64, INK, a=a)
        if lid > 0:                      # a cork under a red gingham cloth
            with Xf(cv, 0, -640 - 260 * (1 - lid)):
                cloth = spline([(-206, 40), (-196, -30), (-120, -62), (120, -62), (196, -30), (206, 40), (150, 26),
                                (90, 46), (30, 28), (-30, 46), (-90, 28), (-150, 46)], tension=0.4)
                cv.drawPath(cloth, fill("#fbf2e6", a))
                cv.save()
                cv.clipPath(cloth, doAntiAlias=True)
                for k in range(-6, 7):
                    cv.drawRect(skia.Rect.MakeXYWH(k * 36 - 9, -80, 18, 160), fill("#d23b36", 0.55 * a))
                for k in range(4):
                    cv.drawRect(skia.Rect.MakeXYWH(-230, -62 + 36 * k, 460, 18), fill("#d23b36", 0.55 * a))
                cv.restore()
                cv.drawLine(-190, 0, 190, 0, stroke("#8a5a30", 9, a=a))
                cv.drawCircle(0, 2, 13, fill("#8a5a30", a))


# ================================================================= the bakery
def _street(cv, rect, t, weather, tod="day"):
    x0, y0, x1, y1 = rect
    sky = {"rain": ["#6c7c8e", "#95a3b0"], "snow": ["#b4c4d8", "#e4ecf4"], "sun": ["#8cc4e8", "#fbe8c4"],
           "night": ["#0e1630", "#26365e"]}[weather if tod == "day" else "night"]
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#fff", shader=lin((0, y0), (0, y1), sky)))
    x, i = x0 - 60, 0
    cols = ("#8a6a5a", "#6a7a86", "#a08a6a", "#7a5a5a")
    while x < x1:
        w, h = 130 + 90 * hash01(i, 121), (y1 - y0) * (0.4 + 0.3 * hash01(i, 122))
        col = mix(cols[i % 4], sky[0], 0.45 if tod == "day" else 0.75)
        cv.drawRect(skia.Rect.MakeLTRB(x, y1 - h, x + w, y1), fill(col))
        if weather == "snow":
            cv.drawRect(skia.Rect.MakeLTRB(x - 4, y1 - h - 12, x + w + 4, y1 - h), fill("#ffffff"))
        for r_ in range(int(h / 90)):
            for q in range(int(w / 56)):
                cv.drawRect(skia.Rect.MakeXYWH(x + 16 + 56 * q, y1 - h + 26 + 90 * r_, 26, 40),
                            fill("#ffdf9a" if hash01(i, r_, q) < 0.45 else shade(col, 0.75), 0.9))
        x += w + 4
        i += 1
    if weather == "rain":
        for i in range(60):
            per = 0.4 + 0.3 * hash01(i, 123)
            u = ((t + hash01(i, 124) * per) % per) / per
            xx, yy = lerp(x0, x1, hash01(i, 125)), y0 + u * (y1 - y0 + 60) - 50
            cv.drawLine(xx, yy, xx - 6, yy + 46, stroke("#e4f0ff", 2.4, a=0.55))
        for i in range(34):
            cv.drawCircle(lerp(x0, x1, hash01(i, 126)), lerp(y0, y1, hash01(i, 127)), 3 + 6 * hash01(i, 128) ** 2,
                          fill("#e8f4ff", 0.4))
    elif weather == "snow":
        SS.snowfall(cv, rect, t, n=int((x1 - x0) * (y1 - y0) / 6500), seed=4)
    cv.restore()


def _loaf(cv, x, y, w, kind=0):
    col = ("#c98a44", "#a8642c", "#dba85a")[kind % 3]
    if kind % 3 == 1:                    # baguettes standing in a basket
        for k in range(4):
            with Xf(cv, x - 30 + 20 * k, y, rot=-7 + 5 * k):
                cv.drawPath(rrect(-13, -150, 26, 150, 13), fill(col))
                for q in range(4):
                    cv.drawLine(-8, -130 + 30 * q, 8, -120 + 30 * q, stroke("#f0c888", 4))
        cv.drawPath(poly([(x - 56, y - 56), (x + 56, y - 56), (x + 44, y), (x - 44, y)]), fill("#8a6238"))
        return
    cv.drawPath(spline([(x - w / 2, y), (x - w / 2, y - w * 0.3), (x, y - w * 0.52), (x + w / 2, y - w * 0.3),
                        (x + w / 2, y)], tension=0.35), fill(col))
    for q in (-0.2, 0.05, 0.3):
        cv.drawLine(x + w * q, y - w * 0.4, x + w * (q - 0.1), y - w * 0.16, stroke("#f4d098", 5))


def bg_counter(cv, t, st):
    """behind the counter: tiles, shelves of bread, the menu, and the jar"""
    night = st.get("night", 0.0)
    cv.drawRect(skia.Rect.MakeLTRB(-1400, -900, 2500, 2600), fill("#f2dfc0", shader=lin(
        (0, -300), (0, 1300), ["#e4c79c", "#f6e6ca", "#ecd2a8"])))
    for i in range(-14, 26):             # sage tiles below the shelves
        for j in range(8):
            x, y = i * 100 + (50 if j % 2 else 0), 860 + 62 * j
            cv.drawPath(rrect(x, y, 95, 57, 6), fill(("#8fb0a0", "#9abaa9", "#87a898")[int(3 * hash01(i, j))]))
    # the menu
    with Xf(cv, 236, 330):
        cv.drawPath(rrect(-236, -236, 472, 500, 14), fill("#7a5030"))
        cv.drawPath(rrect(-216, -216, 432, 460, 8), fill("#26302c"))
        text(cv, "Corner Crumb", 0, -140, HAND, 76, "#fdf6e6")
        for i, (nm, pr) in enumerate((("bread", "4"), ("bun", "2"), ("cookie", "2"), ("coffee", "3"))):
            text(cv, nm, -180, -44 + 66 * i, HAND, 58, "#f2efe6", align="left")
            text(cv, pr, 170, -44 + 66 * i, HAND, 58, "#ffd88a", align="right")
        text(cv, "(sorry about the coffee)", 0, 216, HAND, 34, "#f0a8a0")
    # shelves
    for yy, x0 in ((470, 560), (790, 560), (790, -520)):
        x1 = x0 + 700 if x0 > 0 else 470
        cv.drawRect(skia.Rect.MakeLTRB(x0, yy + 22, x1, yy + 40), fill("#2a1408", 0.18, blur=8))
        cv.drawRect(skia.Rect.MakeLTRB(x0, yy, x1, yy + 22), fill("#9a6a3e"))
        cv.drawRect(skia.Rect.MakeLTRB(x0, yy, x1, yy + 5), fill("#c08a56"))
    for i, xx in enumerate((640, 800, 960, 1120)):
        _loaf(cv, xx, 470, 130, i)
    for i, xx in enumerate((-380, -220, -60, 90, 250, 400)):
        _loaf(cv, xx, 790, 130, i + 1)
    if st.get("jar_n") is not None:      # hidden in plain sight: it fills up all winter
        jar(cv, 930, 790, 0.4, n=st["jar_n"], t=t, label=False, tags=True)
    cv.drawPath(rrect(680, 700, 90, 90, 14), fill("#d86a4e"))
    cv.drawPath(rrect(672, 688, 106, 20, 8), fill("#b8503a"))
    for i, bx in enumerate((120, 560, 1000)):
        sw = 3 * math.sin(t * 0.8 + i)
        with Xf(cv, bx, 0, rot=sw * 0.2):
            cv.drawLine(0, -900, 0, 20, stroke("#3a2a20", 4))
            cv.drawPath(poly([(-26, 14), (26, 14), (66, 74), (-66, 74)]), fill("#c8453c"))
            cv.drawPath(ellipse(0, 76, 40, 16), fill("#fff2c8"))
            on = 1.0 if (night == 0 or i == 1) else 0.0
            cv.drawCircle(0, 90, 330, fill("#ffd88a", 0.3 * on, shader=rad(
                (0, 90), 330, [(1, 0.86, 0.55, 0.5 * on), (1, 0.86, 0.55, 0.0)])))
    if night > 0:
        cv.drawRect(skia.Rect.MakeLTRB(-1400, -900, 2500, 2600), fill("#10142e", 0.62 * night, shader=rad(
            (560, 640), 1050, [(0.09, 0.08, 0.2, 0.12 * night), (0.05, 0.06, 0.18, 0.84 * night)])))


def bg_door(cv, t, st):
    """the customers' side: the window on the street and the door with its bell"""
    weather = st.get("weather", "rain")
    cv.drawRect(skia.Rect.MakeLTRB(-1400, -900, 2500, 2600), fill("#f0dcbc", shader=lin(
        (0, -300), (0, 1500), ["#dcbf94", "#f4e4c8", "#e6cba0"])))
    cv.drawRect(skia.Rect.MakeLTRB(-1400, 1150, 2500, 2600), fill("#8fb0a0"))
    cv.drawRect(skia.Rect.MakeLTRB(-1400, 1136, 2500, 1160), fill("#7a5030"))
    r_ = (-140, 150, 590, 1010)
    _street(cv, r_, t, weather, st.get("tod", "day"))
    cv.drawRect(skia.Rect.MakeLTRB(*r_), stroke("#7a5030", 30))
    cv.drawLine(225, 150, 225, 1010, stroke("#7a5030", 14))
    with Xf(cv, 225, 330):               # the name on the glass, read from inside
        cv.scale(-1, 1)
        text(cv, "Corner Crumb", 0, 0, HAND, 120, "#fff4dc", a=0.75)
    cv.drawRect(skia.Rect.MakeLTRB(-170, 1010, 620, 1044), fill("#a8744a"))
    for i, xx in enumerate((-60, 90, 480)):
        SS.pot(cv, xx, 1012, 80, 70)
        for k in range(5):
            cv.drawPath(ellipse(xx - 32 + 16 * k, 926 - 12 * (k % 2), 16, 30), fill("#4f8a5a" if k % 2 else "#69a86e"))
    dx0, dx1 = 700, 1130                 # the door
    cv.drawRect(skia.Rect.MakeLTRB(dx0, 110, dx1, 1700), fill("#a8402e"))
    _street(cv, (dx0 + 60, 200, dx1 - 60, 960), t + 3, weather, st.get("tod", "day"))
    cv.drawRect(skia.Rect.MakeLTRB(dx0 + 60, 200, dx1 - 60, 960), stroke("#7a2a20", 12))
    cv.drawCircle(dx0 + 40, 1060, 20, fill("#e8c060"))
    with Xf(cv, (dx0 + dx1) / 2, 330, rot=2 * math.sin(t * 1.3)):
        cv.drawLine(0, -70, -70, 0, stroke("#4a3020", 4))
        cv.drawLine(0, -70, 70, 0, stroke("#4a3020", 4))
        cv.drawPath(rrect(-104, 0, 208, 92, 12), fill("#fff8ea"))
        text(cv, "CLOSED", 0, 64, F_XBOLD, 46, "#a8402e")   # the inside face of the OPEN sign
    ring = st.get("bell", 0.0)
    with Xf(cv, dx0 + 20, 96, rot=26 * ring * math.sin(t * 26)):
        cv.drawPath(spline([(-32, 44), (-22, 2), (0, -10), (22, 2), (32, 44)], tension=0.35), fill("#e8b83a"))
        cv.drawCircle(0, 50, 9, fill("#b8862a"))


BGS = {"counter": bg_counter, "door": bg_door}
COUNTER_Y = 1330


def counter(cv, t, y=COUNTER_Y, side="front", jar_n=None):
    """the counter in front: a wooden top; from the customers' side a glass case below"""
    cv.drawRect(skia.Rect.MakeLTRB(-1400, y - 16, 2500, y + 30), fill("#2a1408", 0.25, blur=14))
    cv.drawRect(skia.Rect.MakeLTRB(-1400, y + 60, 2500, 3000), fill("#7a4a2c", shader=lin(
        (0, y + 60), (0, y + 800), ["#6a3c22", "#8a5836", "#5a321c"])))
    if side == "front":
        g = skia.Rect.MakeLTRB(-1400, y + 92, 2500, y + 440)
        cv.drawRect(g, fill("#fbeccc"))
        for i in range(-6, 14):
            x = i * 170 + 40
            kd = i % 4
            if kd in (0, 2):
                for k in range(3):
                    cookie(cv, x - 44 + 44 * k, y + 330 - (34 if k == 1 else 0), 40, ORDER[(i * 3 + k) % 9], 400 + i + k)
            elif kd == 1:
                _loaf(cv, x, y + 372, 130, 0)
            else:
                cv.drawPath(rrect(x - 60, y + 270, 120, 100, 16), fill("#f59ab4"))
                cv.drawPath(rrect(x - 60, y + 310, 120, 60, 10), fill("#8a5230"))
                cv.drawCircle(x, y + 262, 14, fill("#d23b36"))
        cv.drawRect(skia.Rect.MakeLTRB(-1400, y + 372, 2500, y + 390), fill("#c08a56"))
        for i in range(-3, 7):
            cv.drawPath(poly([(i * 420, y + 92), (i * 420 + 90, y + 92), (i * 420 - 60, y + 440),
                              (i * 420 - 150, y + 440)]), fill("#ffffff", 0.16))
    cv.drawRect(skia.Rect.MakeLTRB(-1400, y, 2500, y + 74), fill("#c89060", shader=lin(
        (0, y), (0, y + 74), ["#e4b27e", "#c08650", "#9a6436"])))
    cv.drawRect(skia.Rect.MakeLTRB(-1400, y, 2500, y + 7), fill("#fbdcae"))


def render_set(Rr, st, t):
    """the bakery.  st: bg ('counter' | 'door'), weather, jar_n, night, blur_bg,
    people [dict x, y, s + person keys; behind the counter], counter (True),
    mid (fn, between her and the
    counter), items (fn(cv, t), on the counter), fg (fn, in front: a customer's back), cam"""
    t = st.get("tw", t)
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.85):
        BGS[st.get("bg", "counter")](cv, t, st)
    img = to_bgr_float(s1)
    bl = st.get("blur_bg", 3.0)
    if bl > 0.4:
        img = cv2.GaussianBlur(img, (0, 0), bl)
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.0):
        for p_ in st.get("people", ()):
            person(c2, p_["x"], p_["y"], p_["s"], dict(p_, t=t))
        for fn in st.get("mid", ()):     # behind the counter, in front of her
            fn(c2, t)
        if st.get("counter", True):
            counter(c2, t, y=st.get("counter_y", COUNTER_Y), side="front" if st.get("bg") != "door" else "back")
        for fn in st.get("items", ()):
            fn(c2, t)
        for p_ in st.get("front", ()):
            person(c2, p_["x"], p_["y"], p_["s"], dict(p_, t=t))
        for fn in st.get("fg", ()):
            fn(c2, t)
    img = over_premul(img, to_bgra_float(s2))
    if st.get("night", 0) > 0:           # one warm lamp, the rest blue
        import numpy as np
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt((xx - 560) ** 2 + (yy - 820) ** 2) / 1000
        k = np.clip(1.12 - 0.62 * d, 0.3, 1.05)[..., None] * st["night"] + (1 - st["night"])
        img = img * (k * np.array([0.86, 0.95, 1.05], np.float32)).astype(np.float32)
    return R._finish(img, st, t, cam)


# ================================================================= close on the counter top
def wood(cv, col="#c08a58"):
    cv.drawRect(skia.Rect.MakeLTRB(-1500, -1500, 2600, 3400), fill(col))
    for i in range(7):
        y0 = -1500 + 420 * i * 1.0
        cv.drawRect(skia.Rect.MakeLTRB(-1500, y0, 2600, y0 + 416), fill(shade(col, 0.94 + 0.12 * hash01(i, 131))))
        cv.drawLine(-1500, y0, 2600, y0, stroke(shade(col, 0.62), 5))
        for k in range(11):
            y = y0 + 20 + 36 * k
            p = skia.Path()
            p.moveTo(-1500, y)
            for q in range(1, 9):
                xx = -1500 + 512 * q
                p.quadTo(xx - 256, y + 15 * math.sin(q * 1.7 + k + i), xx, y + 7 * math.sin(q + k * 2 + i))
            cv.drawPath(p, stroke(shade(col, 0.8), 2 + 3 * hash01(i, k, 132), a=0.4))


def napkin(cv, x, y, w, rot=0.0, col="#fbf4e6"):
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(rrect(-w / 2 + 8, -w / 2 + 14, w, w, 6), fill("#2a1408", 0.3, blur=14))
        cv.drawPath(rrect(-w / 2, -w / 2, w, w, 6), fill(col))
        for k in range(1, 6):
            q = -w / 2 + k * w / 6
            cv.drawLine(-w / 2, q, w / 2, q, stroke("#d23b36", w * 0.02, a=0.3))
            cv.drawLine(q, -w / 2, q, w / 2, stroke("#d23b36", w * 0.02, a=0.3))
        cv.drawLine(-w / 2, 0, w / 2, 0, stroke("#cbbfa4", 2, a=0.6))


def render_top(Rr, st, t):
    """close on a wooden top.  st: cam, col, items (fn(cv, t)), hands [dict who,
    x, y, rot, s, open_k, flip], fg (fn), dim (0..1: a vignette)"""
    t = st.get("tw", t)
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        wood(cv, st.get("col", "#c08a58"))
        cv.drawRect(skia.Rect.MakeLTRB(-1500, -1500, 2600, 3400), fill("#fff", shader=rad(
            (440, 640), 1500, [(1, 0.92, 0.72, 0.26), (0, 0, 0, 0.0), (0.08, 0.02, 0, 0.42)], [0, 0.5, 1])))
        for fn in st.get("items", ()):
            fn(cv, t)
        for hd in st.get("hands", ()):
            SS.arm_in(cv, hd["x"], hd["y"], hd.get("s", 1.0), hd.get("rot", 0.0), hd.get("who", "rosie"),
                      hd.get("open_k", 0.4), hd.get("flip", False))
        for fn in st.get("fg", ()):
            fn(cv, t)
    img = to_bgr_float(s1)
    return R._finish(img, st, t, cam)


# ================================================================= the street
def render_shop(Rr, st, t):
    """a little bakery from across the street.  st: name, style ('old' | 'new'),
    weather, inside (fn(cv, t): what stands in the window), front (people),
    fg, cam, dim_end"""
    t = st.get("tw", t)
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    new = st.get("style") == "new"
    weather = st.get("weather", "rain")
    wall, trim_, aw = ("#2f6f6a", "#f6e6c4", "#f0b840") if new else ("#8a4a3a", "#e8d4b0", "#c8453c")
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    sky = {"rain": ["#4e5c70", "#8a98a8"], "eve": ["#2a2f66", "#e88a6a"]}[weather]
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#fff", shader=lin((0, 0), (0, 1100), sky)))
    if weather == "eve":
        for i in range(26):
            cv.drawCircle(W * hash01(i, 141), 420 * hash01(i, 142), 1.5 + 1.5 * hash01(i, 143), fill("#ffffff", 0.7))
    with cam.layer(cv, 1.0):
        for sd, bx0, bx1, top, col in ((-1, -900, -10, 260, "#6a5a5e"), (1, 1090, 2000, 330, "#5e6470")):
            col = mix(col, sky[0], 0.35)
            cv.drawRect(skia.Rect.MakeLTRB(bx0, top, bx1, 1540), fill(col))
            for r_ in range(4):
                for q in range(6):
                    cv.drawRect(skia.Rect.MakeXYWH(bx0 + 50 + 150 * q, top + 80 + 250 * r_, 76, 130),
                                fill("#ffdf9a" if hash01(r_, q, sd + 5) < 0.4 else shade(col, 0.7)))
        cv.drawRect(skia.Rect.MakeLTRB(-10, 440, 1090, 1540), fill(wall, shader=lin(
            (0, 440), (0, 1540), [shade(wall, 1.12), wall, shade(wall, 0.8)])))
        cv.drawRect(skia.Rect.MakeLTRB(-30, 420, 1110, 460), fill(trim_))
        # the sign
        cv.drawPath(rrect(60, 500, 960, 170, 20), fill("#2a1a14", 0.4, blur=12))
        cv.drawPath(rrect(60, 490, 960, 170, 20), fill("#2c2320" if not new else "#fff6e0"))
        cv.drawPath(rrect(60, 490, 960, 170, 20), stroke(trim_ if not new else "#c8453c", 7))
        if new:                          # the logo: the first cookie (seed 3), its two halves
            gap = 10 + 6 * math.sin(t * 2)
            cookie(cv, 170 - gap, 575, 62, "choc", 3, half=-1, shadow=False)
            cookie(cv, 170 + gap, 575, 62, "choc", 3, half=1, shadow=False)
            text(cv, st.get("name", "The Other Half"), 610, 610, HAND, 124, "#8a3020")
        else:
            text(cv, st.get("name", "Corner Crumb"), 540, 612, HAND, 124, "#fbe8c4")
        # the window
        wx0, wy0, wx1, wy1 = 40, 800, 720, 1330
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), fill("#ffe2a4", shader=lin(
            (0, wy0), (0, wy1), ["#fff0c8", "#ffd88e", "#eab05e"])))
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1))
        for yy in (930,):
            cv.drawRect(skia.Rect.MakeLTRB(wx0, yy, wx1, yy + 12), fill("#a8744a"))
            for i in range(5):
                _loaf(cv, 110 + 140 * i, yy, 96, i)
        for fn in st.get("inside", ()):
            fn(cv, t)
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy1 - 60, wx1, wy1), fill("#9a6a3e"))
        for i in range(8):
            cookie(cv, 90 + 84 * i, wy1 - 74, 34, ORDER[i], 500 + i, shadow=False)
        cv.drawPath(poly([(wx0 + 60, wy0), (wx0 + 190, wy0), (wx0 + 20, wy1), (wx0 - 110, wy1)]), fill("#fff", 0.14))
        cv.restore()
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), stroke(trim_, 18))
        # the door
        cv.drawRect(skia.Rect.MakeLTRB(780, 800, 1040, 1540), fill("#a8402e" if not new else "#c8453c"))
        cv.drawRect(skia.Rect.MakeLTRB(820, 850, 1000, 1240), fill("#ffe2a4"))
        cv.drawRect(skia.Rect.MakeLTRB(820, 850, 1000, 1240), stroke(trim_, 10))
        cv.drawPath(rrect(846, 960, 128, 62, 8), fill("#fff8ea"))
        text(cv, "OPEN", 910, 1006, F_XBOLD, 40, "#2f7a4a")
        cv.drawCircle(1012, 1300, 13, fill("#e8c060"))
        # the awning
        n = 12
        for i in range(n):
            x0, x1 = 10 + 1060 * i / n, 10 + 1060 * (i + 1) / n
            col = aw if i % 2 == 0 else "#fff6e4"
            cv.drawPath(poly([(lerp(50, x0, 0.92), 690), (lerp(50, x1, 0.92), 690), (x1, 816), (x0, 816)]), fill(col))
            cv.drawPath(ellipse((x0 + x1) / 2, 816, (x1 - x0) / 2, 26), fill(shade(col, 0.93)))
        # the pavement
        pv = "#78808c" if weather == "rain" else "#6a5a70"
        cv.drawRect(skia.Rect.MakeLTRB(-900, 1540, 2000, 3000), fill(pv, shader=lin(
            (0, 1540), (0, 2100), [shade(pv, 1.1), shade(pv, 0.6)])))
        cv.drawRect(skia.Rect.MakeLTRB(-900, 1540, 2000, 1556), fill(shade(pv, 1.3)))
        for (gx, gw) in ((380, 330), (910, 110)):    # the light on the wet ground
            cv.drawPath(ellipse(gx, 1650, gw, 80), fill("#ffd88a", 0.34, blur=34))
        if new:
            for xx in (62, 752):
                SS.pot(cv, xx, 1548, 90, 80, col="#e0a03a")
                for k in range(7):
                    cv.drawCircle(xx - 42 + 14 * k, 1446 - 18 * (k % 3), 15,
                                  fill(("#f59ab4", "#ffffff", "#ffd84a")[k % 3]))
        for fn in st.get("fg", ()):
            fn(cv, t)
        for p_ in st.get("front", ()):
            person(cv, p_["x"], p_["y"], p_["s"], dict(p_, t=t))
    if weather == "rain":
        for i in range(150):
            per = 0.32 + 0.25 * hash01(i, 145)
            u = ((t + hash01(i, 146) * per) % per) / per
            x, y = W * 1.1 * hash01(i, 147), -80 + u * (H + 120)
            cv.drawLine(x, y, x - 14, y + 74, stroke("#dce8f8", 2.6, a=0.42))
    img = to_bgr_float(s1)
    if st.get("dim_end", 0) > 0:
        img = img * (1 - st["dim_end"])
    return R._finish(img, st, t, cam)
