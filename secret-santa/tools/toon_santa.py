"""Sets, characters and props for "The Secret Santa" (2D, vector, fully
procedural).

Every frame is drawn in code with skia, in the style of the earlier films
(it reuses their renderer, faces, hands and legs).  New here:

  people   Clara (the narrator, 27): a black bob with blunt bangs, a red
           turtleneck (a camel coat and a plaid scarf at her freezing desk).
           Owen (28), the quiet one from IT: dark-blond curls, freckles, a
           mustard cardigan, a headset round his neck, a lanyard whose badge
           has a little gold star sticker on it.  Their colleagues: Linda
           (grey bob, cat-eye glasses on a chain), Mark (bald, a beard, a
           Christmas tie), Priya (a long braid, a navy blazer), Gary (a white
           moustache, a sweater vest) and Jess (an afro puff, a Christmas
           jumper).
  office   render_office(): one long open-plan floor seen from the front: the
           kitchenette and the printer, Clara's desk under the big windows
           (the snowy city at dusk, her dead plants on the sill, the air vent
           right above her), the Christmas tree and the party table with the
           Santa hat, and the glass IT room with Owen's desk, the blinking
           server rack, his monitors.
  inserts  render_table(): close-ups on a desk top against the office lights
           (the gifts, the star cards, the Santa hat and the folded names, the
           snow globe, his monitor with its sticky notes, the drawer).
  outside  render_ext(): the office block at night in the snow, two windows
           still lit on the third floor: her desk lamp and the IT room.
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
            "rival", "red-thread", "library-book", "time-capsule", "wrong-number"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_book as K  # noqa: E402
import toon_bus as B  # noqa: E402
import toon_capsule as TC  # noqa: E402
import toon_chars as C  # noqa: E402
import toon_date as D  # noqa: E402
import toon_night as N  # noqa: E402
import toon_planes as PP  # noqa: E402
import toon_rival as R  # noqa: E402
import toon_snow as S  # noqa: E402
import toon_wrong as WN  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01, lerp,  # noqa
                      lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P
F_XBOLD, F_BOLD = R.F_XBOLD, R.F_BOLD
UI, UI_B, UI_R = WN.UI, WN.UI_B, WN.UI_R
rich, rich_width = WN.rich, WN.rich_width
CAVEAT = os.path.join(ROOT, "umbrella-girl", "assets", "fonts", "Caveat[wght].ttf")
HAND_OWEN = os.path.join(ROOT, "time-capsule", "assets", "fonts", "PatrickHand-Regular.ttf")
HAND_CLARA = os.path.join(ROOT, "time-capsule", "assets", "fonts", "Kalam-Regular.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
GOLD, GOLD_SH, GOLD_HI = "#f2b632", "#c88a1a", "#ffe07a"
INK = "#2a3550"


def text(cv, s, x, y, path, size, col, a=1.0, align="center", **kw):
    R.text(cv, s, x, y, path, size, col, a=a, align=align, **kw)


def star(cv, x, y, r, col=GOLD, a=1.0, rot=0.0, edge=None, glow=0.0):
    """a five-point star (the signature on every card)"""
    p = B.star_path(x, y, r, rot=rot, inner=0.48)
    if glow > 0:
        cv.drawCircle(x, y, r * 2.4, fill(GOLD_HI, 0.35 * glow * a, blur=r * 0.9))
    cv.drawPath(p, fill(col, a))
    if edge:
        cv.drawPath(p, stroke(edge, max(1.0, r * 0.12), a=a))


def doodle_star(cv, x, y, r, k=1.0, ink=INK, a=0.95, w=3.0, seed=0):
    K.doodle_star(cv, x, y, r, k=k, ink=ink, a=a, w=w, seed=seed)


# ================================================================= people
def _mk(base, **kw):
    d = dict(base)
    d.update(kw)
    return d


CLARA = _mk(C.MAYA, skin="#f6d8c4", skin_sh="#dfb19a", skin_dk="#c48d76", blush="#f09a96",
            hair="#1c1a22", hair_hi="#4c4860", hair_sh="#0b0a10", brow="#1c181c", lash="#0e0c10",
            iris_top="#2a1a10", iris_bot="#6a4a2c", lips="#c8545c", mouth="#5a2228",
            top="#c8343c", top_sh="#9a2228", top_hi="#e2525a", sleeve="#c8343c", sleeve_sh="#9a2228",
            pants="#2e2e3a", pants_sh="#1e1e28", shoes="#3a2a24", shoes_sh="#22180f")
CLARA_COAT = dict(top="#c49a6a", top_sh="#9a744a", top_hi="#dab688", sleeve="#c49a6a", sleeve_sh="#9a744a")
OWEN = _mk(C.BOY, skin="#f3d0b6", skin_sh="#d9a98d", skin_dk="#bc8a70", blush="#ee9686",
           hair="#b8864a", hair_hi="#e0b474", hair_sh="#7a5428", brow="#8a6034", lash="#4a3420",
           iris_top="#24402f", iris_bot="#5a8a66", lips="#c47c6c", mouth="#4a2420",
           top="#d6a43a", top_sh="#aa7c22", top_hi="#eec25c", sleeve="#d6a43a", sleeve_sh="#aa7c22",
           tee="#e6e4de", tee_sh="#c6c4bc", pants="#3a4256", pants_sh="#262c3c", shoes="#e8e2d8",
           shoes_sh="#bab2a4")
LINDA = _mk(C.MAYA, skin="#f2d0bc", skin_sh="#d9ad98", skin_dk="#bf8f7a", blush="#e8948e",
            hair="#c4c2c8", hair_hi="#eeecf2", hair_sh="#86848c", brow="#7a7076", lash="#3a3034",
            iris_top="#2a3a4a", iris_bot="#6a8aa0", lips="#b84a6a", mouth="#5a2232",
            top="#7a4a8c", top_sh="#5a3268", top_hi="#9a68aa", sleeve="#7a4a8c", sleeve_sh="#5a3268",
            blouse="#f4ecdc", frames="#c23a4c", pants="#3a3444", pants_sh="#28222e", shoes="#5a2a3a",
            shoes_sh="#3a1a24")
MARK = _mk(C.BOY, skin="#d8a27c", skin_sh="#b8825e", skin_dk="#9a6a4a", blush="#d88a72",
           hair="#4a3020", hair_hi="#7a5434", hair_sh="#2a1a10", brow="#3a2618", lash="#2a1a10",
           iris_top="#2a1a10", iris_bot="#6a4a2a", lips="#b47060", mouth="#4a2420",
           top="#f2f2ee", top_sh="#cfd0d0", top_hi="#ffffff", sleeve="#f2f2ee", sleeve_sh="#cfd0d0",
           tie="#2a7a4a", tie_sh="#1c5a34", pants="#3a3a44", pants_sh="#26262e", shoes="#2a1e18",
           shoes_sh="#140e0a")
PRIYA = _mk(C.MAYA, skin="#b47a58", skin_sh="#96603e", skin_dk="#7a4a2e", blush="#c46a5a",
            hair="#1c1414", hair_hi="#4a3434", hair_sh="#0c0808", brow="#1c1212", lash="#0c0808",
            iris_top="#1c120c", iris_bot="#5a3a22", lips="#a84a50", mouth="#4a1a20",
            top="#26365e", top_sh="#1a2644", top_hi="#3a4e80", sleeve="#26365e", sleeve_sh="#1a2644",
            blouse="#f4ece0", pants="#26365e", pants_sh="#1a2644", shoes="#1a1a1e", shoes_sh="#0a0a0c")
GARY = _mk(C.BOY, skin="#f0c4a6", skin_sh="#d4a084", skin_dk="#b88468", blush="#e8907e",
           hair="#dcdad6", hair_hi="#f6f4f0", hair_sh="#a8a6a2", brow="#c8c6c2", lash="#6a5a50",
           iris_top="#2a3a4a", iris_bot="#6a8a9a", lips="#c07a6a", mouth="#4a2420",
           tash="#eeece8", tash_sh="#b0aea8",
           top="#8ab4dc", top_sh="#6a92ba", top_hi="#a8ccec", sleeve="#8ab4dc", sleeve_sh="#6a92ba",
           vest="#7a2c34", vest_sh="#5a1c24", pants="#5a5244", pants_sh="#403a30", shoes="#3a2a1e",
           shoes_sh="#22180e")
JESS = _mk(C.MAYA, skin="#8a5a3e", skin_sh="#6e4430", skin_dk="#583222", blush="#b0604e",
           hair="#1e1410", hair_hi="#54382a", hair_sh="#0e0806", brow="#1a100c", lash="#0e0806",
           iris_top="#1a100a", iris_bot="#4a2e1a", lips="#9a4a48", mouth="#3a1418",
           top="#c8343a", top_sh="#9a2228", top_hi="#e0545a", sleeve="#c8343a", sleeve_sh="#9a2228",
           pants="#2a3a5a", pants_sh="#1c2840", shoes="#f2efe8", shoes_sh="#c8c2b6")

CAST = {
    "clara": dict(P=CLARA, female=True, sw=0.95),
    "owen": dict(P=OWEN, female=False, sw=1.04),
    "linda": dict(P=LINDA, female=True, sw=1.0, age=0.5),
    "mark": dict(P=MARK, female=False, sw=1.1),
    "priya": dict(P=PRIYA, female=True, sw=0.96),
    "gary": dict(P=GARY, female=False, sw=1.08, age=0.7),
    "jess": dict(P=JESS, female=True, sw=0.97),
}
OUTFITS = {("clara", "coat"): CLARA_COAT}


def pal(who, outfit=None, over=None):
    P = dict(CAST[who]["P"])
    P.update(OUTFITS.get((who, outfit), {}))
    if over:
        P.update(over)
    return P


def _hair_fill(c, s, P, y0=-120, y1=10):
    return fill(P["hair"], shader=lin(_P(c, s, 0, y0), _P(c, s, 0, y1), [P["hair_hi"], P["hair"], P["hair_sh"]],
                                      [0, 0.45, 1]))


def _sp(cv, c, s, pts, paint, tension=0.4):
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=tension), paint)


# ----------------------------------------------------------------- hair (local face units: face +-50, chin 65)
def _bob_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    _sp(cv, c, s, [(-64 + dx, -40), (-72 + dx, 10), (-70 + dx * 0.5, 50), (-56, 64), (0, 56), (56, 64),
                   (70 + dx * 0.5, 50), (72 + dx, 10), (64 + dx, -40), (dx, -106)], fill(P["hair_sh"]))


def _bob_front(cv, c, s, P, st):
    """a glossy black bob to the jaw, blunt bangs, a little pearl clip"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hp = _hair_fill(c, s, P, -110, 60)
    cap = [(-56 + dx * 0.5, -18), (-63 + dx * 0.6, -60), (-42 + dx * 0.8, -96), (dx, -107), (42 + dx * 0.8, -96),
           (63 + dx * 0.6, -60), (56 + dx * 0.5, -18), (44 + dx, -27), (20 + dx, -31), (dx, -32), (-20 + dx, -31),
           (-44 + dx, -27)]
    _sp(cv, c, s, cap, hp, 0.4)
    for k in range(9):              # the fringe's strands
        x = -40 + 10 * k + dx
        cv.drawLine(*_P(c, s, x + 2, -66), *_P(c, s, x, -33), stroke(P["hair_sh"], 1.4 * s, a=0.45))
    for sd in (-1, 1):              # the sides, to the jaw, curving in at the ends
        if sd * turn > 0.6:
            continue
        x0 = sd * 1 + dx * 0.45
        side = [(x0 + sd * 50, -46), (x0 + sd * 67, -34), (x0 + sd * 72, 10), (x0 + sd * 70, 46),
                (x0 + sd * 58, 62), (x0 + sd * 44, 58), (x0 + sd * 49, 36), (x0 + sd * 49, 0), (x0 + sd * 47, -26)]
        _sp(cv, c, s, side, hp, 0.35)
        cv.drawPath(spline([_P(c, s, x0 + sd * 56, -20), _P(c, s, x0 + sd * 60, 20), _P(c, s, x0 + sd * 54, 52)],
                           closed=False), stroke(P["hair_hi"], 2.2 * s, a=0.35))
    sh = skia.Path()                # the shine
    sh.moveTo(*_P(c, s, -36 + dx, -86))
    sh.quadTo(*_P(c, s, dx, -100), *_P(c, s, 34 + dx, -86))
    cv.drawPath(sh, stroke(P["hair_hi"], 7 * s, a=0.55, blur=1.5 * s))
    if st.get("clip", True) and turn < 0.6:     # the clip above her left temple (screen right)
        for k in range(3):
            cv.drawCircle(*_P(c, s, 36 + dx * 0.8 + 9 * k, -52 + 4 * k), 4.6 * s, fill("#f6f0e4"))
            cv.drawCircle(*_P(c, s, 35 + dx * 0.8 + 9 * k, -53.5 + 4 * k), 1.6 * s, fill("#ffffff", 0.9))


def _curls_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-70 + dx, -40), (-76 + dx, 4), (-62, 30), (0, 34), (62, 30), (76 + dx, 4), (70 + dx, -40),
                   (dx, -122)], fill(P["hair_sh"]))


def _curl(cv, c, s, P, x, y, r, seed, hp):
    cv.drawPath(ellipse(*_P(c, s, x, y), r * s, r * 0.92 * s), hp)
    a0 = 360 * hash01(seed, 1)
    p = skia.Path()
    p.addArc(skia.Rect.MakeXYWH(*_P(c, s, x - r * 0.62, y - r * 0.56), r * 1.24 * s, r * 1.12 * s), a0, 250)
    cv.drawPath(p, stroke(P["hair_hi"], 1.8 * s, a=0.55))
    p2 = skia.Path()
    p2.addArc(skia.Rect.MakeXYWH(*_P(c, s, x - r, y - r * 0.92), 2 * r * s, 1.84 * r * s), a0 + 160, 120)
    cv.drawPath(p2, stroke(P["hair_sh"], 1.6 * s, a=0.5))


def _curls_front(cv, c, s, P, st):
    """dark-blond curls, a soft mop; a few fall over his forehead"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    hp = _hair_fill(c, s, P, -130, 0)
    cap = [(-60 + dx * 0.4, -10), (-68 + dx * 0.5, -54), (-50 + dx * 0.8, -100), (dx, -114), (52 + dx * 0.9, -100),
           (68 + dx * 0.5, -54), (60 + dx * 0.3, -10), (52 + dx * 0.5, -46), (dx, -62), (-52 + dx * 0.5, -46)]
    _sp(cv, c, s, cap, hp, 0.45)
    bob = math.sin(t * 2.1) * 0.8
    ring = [(-62, -40), (-66, -66), (-56, -92), (-36, -110), (-12, -120), (14, -120), (38, -110), (58, -92),
            (66, -66), (62, -40)]
    for i, (x, y) in enumerate(ring):
        _curl(cv, c, s, P, x + dx * (0.5 + 0.4 * (1 - abs(x) / 66)), y + bob * (i % 2), 15 + 3 * hash01(i, 5),
              i + 10, hp)
    for i, (x, y) in enumerate(((-34, -66), (-12, -74), (10, -72), (32, -64), (-22, -92), (2, -98), (26, -90))):
        _curl(cv, c, s, P, x + dx, y + bob * ((i + 1) % 2), 14 + 3 * hash01(i, 9), i + 30, hp)
    for i, (x, y) in enumerate(((-26, -50), (-4, -54), (20, -48))):        # the fringe curls
        _curl(cv, c, s, P, x + dx * 1.05, y + bob, 11 + 2 * hash01(i, 13), i + 50, hp)


def _greybob_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    _sp(cv, c, s, [(-66 + dx, -40), (-74 + dx, 6), (-68, 36), (0, 30), (68, 36), (74 + dx, 6), (66 + dx, -40),
                   (dx, -112)], fill(P["hair_sh"]))


def _greybob_front(cv, c, s, P, st):
    """a short silver bob with a side-swept fringe, lots of volume"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hp = _hair_fill(c, s, P, -118, 40)
    cap = [(-58 + dx * 0.5, -6), (-72 + dx * 0.5, -50), (-52 + dx * 0.8, -102), (dx, -116), (54 + dx * 0.8, -102),
           (74 + dx * 0.5, -50), (60 + dx * 0.5, -6), (52 + dx * 0.6, -30), (34 + dx, -46), (-10 + dx, -60),
           (-40 + dx, -52), (-52 + dx * 0.6, -36)]
    _sp(cv, c, s, cap, hp, 0.42)
    sw_ = skia.Path()                # the swoop across the forehead, from a part on her right
    sw_.moveTo(*_P(c, s, -24 + dx, -104))
    sw_.cubicTo(*_P(c, s, 10 + dx, -96), *_P(c, s, 46 + dx, -70), *_P(c, s, 58 + dx * 0.6, -24))
    sw_.cubicTo(*_P(c, s, 36 + dx, -52), *_P(c, s, 0 + dx, -58), *_P(c, s, -30 + dx, -52))
    sw_.close()
    cv.drawPath(sw_, hp)
    for k in range(5):
        p = skia.Path()
        p.moveTo(*_P(c, s, -18 + 10 * k + dx, -100 + 2 * k))
        p.quadTo(*_P(c, s, 20 + 8 * k + dx, -84 + 4 * k), *_P(c, s, 40 + 4 * k + dx, -40 + 4 * k))
        cv.drawPath(p, stroke(P["hair_sh"], 1.4 * s, a=0.35))
    for sd in (-1, 1):
        if sd * turn > 0.6:
            continue
        x0 = dx * 0.45
        side = [(x0 + sd * 52, -40), (x0 + sd * 72, -30), (x0 + sd * 76, 8), (x0 + sd * 66, 34), (x0 + sd * 52, 30),
                (x0 + sd * 50, 0)]
        _sp(cv, c, s, side, hp, 0.4)
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -40 + dx, -92))
    sh.quadTo(*_P(c, s, dx, -110), *_P(c, s, 36 + dx, -96))
    cv.drawPath(sh, stroke(P["hair_hi"], 8 * s, a=0.6, blur=2 * s))


def _bald_back(cv, c, s, P, st):
    """the scalp (behind the face outline), with a short fringe of hair at the sides"""
    dx = st.get("turn", 0.0) * 10
    cv.drawPath(ellipse(*_P(c, s, dx * 0.5, -44), 56 * s, 64 * s), fill(P["skin"]))
    if st.get("who") == "gary":
        for sd in (-1, 1):
            _sp(cv, c, s, [(sd * 50 + dx * 0.3, -50), (sd * 62 + dx * 0.3, -30), (sd * 62 + dx * 0.3, 10),
                           (sd * 54, 24), (sd * 48, 0), (sd * 48, -36)], fill(P["hair"]))
    else:
        for sd in (-1, 1):
            _sp(cv, c, s, [(sd * 50 + dx * 0.3, -46), (sd * 58 + dx * 0.3, -26), (sd * 57 + dx * 0.3, 6),
                           (sd * 51, 12), (sd * 49, -30)], fill(P["hair_sh"], 0.85))


def _bald_front(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 13
    cv.drawPath(ellipse(*_P(c, s, dx * 0.8 - 12, -84), 18 * s, 9 * s), fill("#ffffff", 0.35, blur=4 * s))
    if st.get("who") == "gary":
        D._bushy_brows(cv, c, s, P, st)
        D._moustache(cv, c, s, P, st)
        S._lines(cv, c, s, P, st, amt=0.9, female=False)
        S._glasses(cv, c, s, st, col="#8a6a4a")
    else:
        _boxbeard(cv, c, s, P, st)


def _boxbeard(cv, c, s, P, st):
    """a short, full dark beard and moustache (Mark)"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    sm = st.get("smile", 0.0)
    op = st.get("mouth", 0.0)
    outer = [(-50, -4), (-52, 24), (-42, 52), (-22, 72), (0, 78), (22, 72), (42, 52), (52, 24), (50, -4),
             (44, 16), (30, 34), (14, 30), (0, 28), (-14, 30), (-30, 34), (-44, 16)]
    pts = []
    for x, y in outer:
        kk = 1 - (x / 56.0) ** 2
        pts.append(_P(c, s, x + dx * kk + turn * 4 * kk, y))
    b = spline(pts, tension=0.45)
    mo = skia.Path()                                  # leave the mouth clear
    mo.addOval(skia.Rect.MakeXYWH(*_P(c, s, dx * 1.15 - 14, 40 - 3 * sm), 28 * s, (10 + 14 * op) * s))
    b = skia.Op(b, mo, skia.PathOp.kDifference_PathOp)
    cv.drawPath(b, fill(P["hair"], shader=lin(_P(c, s, 0, 0), _P(c, s, 0, 80), [P["hair_hi"], P["hair"],
                                                                               P["hair_sh"]])))
    for sd in (-1, 1):                                # the moustache over it
        m = skia.Path()
        m.moveTo(*_P(c, s, dx * 1.15, 33))
        m.quadTo(*_P(c, s, dx * 1.15 + sd * 14, 29), *_P(c, s, dx * 1.15 + sd * 22, 40 - 2 * sm))
        m.quadTo(*_P(c, s, dx * 1.15 + sd * 12, 38), *_P(c, s, dx * 1.15, 39))
        cv.drawPath(m, fill(P["hair_sh"]))
    for i in range(30):
        u = hash01(i, 71)
        x = -44 + 88 * u
        y0 = 26 + 40 * (1 - abs(x) / 50) * hash01(i, 72)
        cv.drawLine(*_P(c, s, x + dx, y0), *_P(c, s, x * 1.04 + dx, y0 + 8), stroke(P["hair_sh"], 1.1 * s, a=0.4))


def _braid_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    _sp(cv, c, s, [(-62 + dx, -40), (-66 + dx, 20), (-60, 60), (-30, 70), (30, 70), (60, 60), (66 + dx, 20),
                   (62 + dx, -40), (dx, -104)], fill(P["hair_sh"]))


def _braid_front(cv, c, s, P, st):
    """sleek, a centre parting, pulled back into one long braid over her right shoulder"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hp = _hair_fill(c, s, P, -110, 20)
    cap = [(-54 + dx * 0.5, -4), (-62 + dx * 0.6, -50), (-44 + dx * 0.8, -94), (dx, -105), (44 + dx * 0.8, -94),
           (62 + dx * 0.6, -50), (54 + dx * 0.5, -4), (50 + dx * 0.6, -36), (24 + dx, -58), (dx, -66),
           (-24 + dx, -58), (-50 + dx * 0.6, -36)]
    _sp(cv, c, s, cap, hp, 0.45)
    cv.drawLine(*_P(c, s, dx, -104), *_P(c, s, dx, -66), stroke(P["hair_sh"], 2 * s, a=0.7))
    for sd in (-1, 1):
        for k in range(3):
            p = skia.Path()
            p.moveTo(*_P(c, s, dx + sd * (4 + 8 * k), -100))
            p.quadTo(*_P(c, s, dx + sd * (30 + 8 * k), -90), *_P(c, s, dx + sd * (50 + 4 * k), -40))
            cv.drawPath(p, stroke(P["hair_hi"], 1.4 * s, a=0.35))
    sw = math.sin(st.get("t", 0.0) * 1.3) * 3
    TC._braid(cv, c, s, P, [(-54 + dx * 0.5, 10), (-70, 80), (-74 + sw, 170), (-66 + sw, 260)], 34, 22,
              tie="#d8b45a")
    for sd in (-1, 1):              # gold hoops
        if sd * turn < 0.5:
            cv.drawPath(ellipse(*_P(c, s, sd * 52 + dx * 0.3, 26), 6 * s, 9 * s), stroke(GOLD, 2.2 * s))


def _puff_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    _sp(cv, c, s, [(-58 + dx, -40), (-62 + dx, 10), (-50, 30), (50, 30), (62 + dx, 10), (58 + dx, -40),
                   (dx, -100)], fill(P["hair_sh"]))


def _puff_front(cv, c, s, P, st):
    """an afro puff high on her head, a green velvet band, gold hoops"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    hp = _hair_fill(c, s, P, -110, 0)
    cap = [(-54 + dx * 0.5, -10), (-60 + dx * 0.6, -54), (-42 + dx * 0.8, -94), (dx, -104), (42 + dx * 0.8, -94),
           (60 + dx * 0.6, -54), (54 + dx * 0.5, -10), (50 + dx * 0.6, -40), (24 + dx, -60), (dx, -64),
           (-24 + dx, -60), (-50 + dx * 0.6, -40)]
    _sp(cv, c, s, cap, hp, 0.45)
    bx, by = dx * 0.7, -150 + math.sin(t * 2.4) * 1.5
    pf = _hair_fill(c, s, P, -210, -100)
    for i in range(18):             # the puff: a cloud of little coils
        a = i * 2.4
        r = 44 * (i / 18) ** 0.5
        cv.drawPath(ellipse(*_P(c, s, bx + r * math.cos(a) * 1.1, by + r * math.sin(a)), 26 * s, 24 * s), pf)
    for i in range(26):
        a = i * 2.4
        r = 50 * (i / 26) ** 0.5
        cv.drawCircle(*_P(c, s, bx + r * math.cos(a) * 1.1, by + r * math.sin(a)), 3.5 * s,
                      fill(P["hair_hi"], 0.4))
    cv.drawPath(ellipse(*_P(c, s, bx, -100), 30 * s, 9 * s), fill("#2a8a4a"))
    for sd in (-1, 1):
        if sd * turn < 0.5:
            cv.drawPath(ellipse(*_P(c, s, sd * 52 + dx * 0.3, 32), 9 * s, 12 * s), stroke(GOLD, 2.4 * s))


HAIR = {"clara": (_bob_back, _bob_front), "owen": (_curls_back, _curls_front),
        "linda": (_greybob_back, _greybob_front), "mark": (_bald_back, _bald_front),
        "priya": (_braid_back, _braid_front), "gary": (_bald_back, _bald_front), "jess": (_puff_back, _puff_front)}


def _cat_eye(cv, c, s, P, st):
    """Linda's red cat-eye glasses; the chain runs down to her collar"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    fr = P.get("frames", "#c23a4c")
    for sd in (-1, 1):
        nar = 1 - 0.28 * max(0.0, sd * turn)
        ex = sd * 21.5 * (1 - 0.15 * max(0, sd * turn)) + dx
        p = spline([_P(c, s, ex - sd * 15 * nar, 2), _P(c, s, ex - sd * 10 * nar, 16), _P(c, s, ex + sd * 8 * nar, 17),
                    _P(c, s, ex + sd * 17 * nar, 4), _P(c, s, ex + sd * 21 * nar, -6), _P(c, s, ex, -4)], tension=0.4)
        cv.drawPath(p, fill("#e8f2ff", 0.15))
        cv.drawPath(p, stroke(fr, 2.8 * s))
        cv.drawLine(*_P(c, s, ex + sd * 20 * nar, -4), *_P(c, s, sd * 52 + dx * 0.3, -4), stroke(fr, 2 * s))
        if sd * turn < 0.4:          # the chain
            ch = skia.Path()
            ch.moveTo(*_P(c, s, sd * 52 + dx * 0.3, -2))
            ch.cubicTo(*_P(c, s, sd * 60, 40), *_P(c, s, sd * 58, 80), *_P(c, s, sd * 40, 104))
            cv.drawPath(ch, stroke(GOLD, 1.3 * s, a=0.85))
    br = skia.Path()
    br.moveTo(*_P(c, s, dx - 6, 4))
    br.quadTo(*_P(c, s, dx, 0), *_P(c, s, dx + 6, 4))
    cv.drawPath(br, stroke(fr, 2.4 * s))


def _freckles(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 13
    for i in range(22):
        sd = -1 if i % 2 else 1
        fx = sd * (6 + 22 * hash01(i, 31)) + dx * 1.1
        fy = 14 + 14 * hash01(i, 37)
        cv.drawCircle(*_P(c, s, fx, fy), (0.7 + 0.5 * hash01(i, 39)) * s, fill("#b8744a", 0.55))


# ----------------------------------------------------------------- bodies (body units: neck at y=86)
def _body(cv, c, s, P, dx, by, bot, sw):
    body = K._torso_shape(c, s, dx, by, bot, sw=sw)
    cv.drawPath(body, fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["top_hi"], P["top"],
                                                                                      P["top_sh"]])))
    return body


def _torso_clara(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    if st.get("outfit") == "coat":
        _body(cv, c, s, P, dx, by, bot, sw * 1.06)
        cv.drawPath(poly([_P(c, s, -36 + dx, 92 + by), _P(c, s, 36 + dx, 92 + by), _P(c, s, 26 + dx, bot),
                          _P(c, s, -26 + dx, bot)]), fill("#c8343c"))
        for sd in (-1, 1):           # lapels
            cv.drawPath(poly([_P(c, s, sd * 36 + dx, 92 + by), _P(c, s, sd * 74 + dx, 120), _P(c, s, sd * 30 + dx, 250)]),
                        fill(P["top_hi"]))
        # the plaid scarf, wrapped twice, one end hanging
        sc, sc2 = "#3a6a5a", "#e8d8a8"
        cv.drawPath(rrect(*_P(c, s, -62 + dx, 62 + by), 124 * s, 52 * s, 24 * s), fill(sc))
        end_ = poly([_P(c, s, 14 + dx, 100), _P(c, s, 56 + dx, 104), _P(c, s, 62 + dx, 260), _P(c, s, 22 + dx, 258)])
        cv.drawPath(end_, fill(sc))
        for k in range(4):
            cv.drawLine(*_P(c, s, -60 + dx, 72 + 11 * k + by), *_P(c, s, 60 + dx, 72 + 11 * k + by),
                        stroke(sc2, 2 * s, a=0.55))
            cv.drawLine(*_P(c, s, 18 + dx, 130 + 34 * k), *_P(c, s, 58 + dx, 132 + 34 * k), stroke(sc2, 2 * s, a=0.55))
        for k in range(5):
            cv.drawLine(*_P(c, s, -50 + 24 * k + dx, 64 + by), *_P(c, s, -50 + 24 * k + dx, 112 + by),
                        stroke("#c84a3a", 2 * s, a=0.5))
        for k in range(5):
            cv.drawLine(*_P(c, s, 26 + 8 * k + dx, 260), *_P(c, s, 25 + 8 * k + dx, 276), stroke(sc, 3 * s))
        return
    _body(cv, c, s, P, dx, by, bot, sw)
    # the turtleneck: a folded roll collar
    cv.drawPath(rrect(*_P(c, s, -36 + dx * 0.6, 56 + by), 72 * s, 50 * s, 18 * s), fill(P["top_sh"]))
    cv.drawPath(rrect(*_P(c, s, -40 + dx * 0.6, 78 + by), 80 * s, 30 * s, 14 * s), fill(P["top"]))
    for k in range(7):
        x = -30 + 10 * k + dx * 0.6
        cv.drawLine(*_P(c, s, x, 60 + by), *_P(c, s, x, 80 + by), stroke(P["top"], 1.6 * s, a=0.5))
    for sd in (-1, 1):
        fold = skia.Path()
        fold.moveTo(*_P(c, s, sd * 66 + dx, 220))
        fold.quadTo(*_P(c, s, sd * 50 + dx, 320), *_P(c, s, sd * 60 + dx, bot))
        cv.drawPath(fold, stroke(P["top_sh"], 2.2 * s, a=0.45))
    if st.get("necklace", True):
        cv.drawLine(*_P(c, s, dx, 110), *_P(c, s, dx, 168), stroke(GOLD, 1.2 * s, a=0.8))
        cv.drawCircle(*_P(c, s, dx, 172), 4.5 * s, fill(GOLD_HI))


def headset_neck(cv, c, s, dx, by):
    """a headset resting round his neck: two ear cups on the collarbones, a mic boom"""
    band = skia.Path()
    band.moveTo(*_P(c, s, -54 + dx * 0.6, 112 + by))
    band.quadTo(*_P(c, s, dx * 0.6, 150 + by), *_P(c, s, 54 + dx * 0.6, 112 + by))
    cv.drawPath(band, stroke("#25272c", 7 * s))
    for sd in (-1, 1):
        cv.drawPath(ellipse(*_P(c, s, sd * 60 + dx * 0.6, 108 + by), 18 * s, 22 * s), fill("#25272c"))
        cv.drawPath(ellipse(*_P(c, s, sd * 60 + dx * 0.6, 108 + by), 11 * s, 14 * s), fill("#3c3f46"))
    mic = skia.Path()
    mic.moveTo(*_P(c, s, 64 + dx * 0.6, 120 + by))
    mic.quadTo(*_P(c, s, 54 + dx * 0.6, 160 + by), *_P(c, s, 22 + dx * 0.6, 166 + by))
    cv.drawPath(mic, stroke("#25272c", 3.6 * s))
    cv.drawPath(ellipse(*_P(c, s, 18 + dx * 0.6, 166 + by), 7 * s, 5 * s), fill("#3c3f46"))


def badge(cv, x, y, s, rot=0.0, name="OWEN", a=1.0, star_glint=0.0):
    """his ID badge: a photo, a name, IT, and a little gold star sticker"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-34, -6, 68, 92, 6), fill("#000", 0.25 * a, blur=3))
        cv.drawPath(rrect(-34, -8, 68, 92, 6), fill("#f6f6f2", a))
        cv.drawRect(skia.Rect.MakeLTRB(-34, -2, 34, 10), fill("#2a6ac8", a))
        cv.drawPath(rrect(-8, -14, 16, 8, 3), fill("#9aa0a8", a))
        cv.drawPath(rrect(-24, 16, 26, 30, 3), fill("#cfd8e4", a))
        cv.drawCircle(-11, 27, 7, fill(OWEN["hair"], a))
        cv.drawPath(ellipse(-11, 44, 10, 6), fill(OWEN["top"], a))
        text(cv, name, 0, 64, F_XBOLD, 13, "#1a1c22", a=a)
        text(cv, "IT", 0, 78, F_BOLD, 10, "#2a6ac8", a=a)
        star(cv, 20, 26, 9, GOLD, a=a, rot=10, edge=GOLD_SH, glow=star_glint)


def _torso_owen(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    _body(cv, c, s, dict(P, top=P["tee"], top_hi=P["tee"], top_sh=P["tee_sh"]), dx, by, bot, sw)
    cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 34 * s, 12 * s), fill(P["skin_sh"]))
    nk = skia.Path()
    nk.moveTo(*_P(c, s, -34 + dx, 90 + by))
    nk.quadTo(*_P(c, s, dx, 110 + by), *_P(c, s, 34 + dx, 90 + by))
    cv.drawPath(nk, stroke(P["tee_sh"], 5 * s))
    for sd in (-1, 1):               # the open cardigan
        panel = [(sd * 40 + dx, 92 + by), (sd * 92 * sw + dx, 104 + by), (sd * 128 * sw + dx, 160),
                 (sd * 132 * sw + dx, bot - 40), (sd * 128 * sw + dx, bot), (sd * 52 + dx, bot + 4),
                 (sd * 46 + dx, 260), (sd * 38 + dx, 140)]
        cv.drawPath(poly([_P(c, s, x, y) for x, y in panel]),
                    fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["top_hi"], P["top"],
                                                                                    P["top_sh"]])))
        cv.drawLine(*_P(c, s, sd * 40 + dx, 94 + by), *_P(c, s, sd * 52 + dx, bot), stroke(P["top_sh"], 5 * s))
        for k in range(8):           # the knit
            yy = 150 + 36 * k
            if yy > bot - 10:
                break
            cv.drawLine(*_P(c, s, sd * 60 + dx, yy), *_P(c, s, sd * 118 * sw + dx, yy + 4),
                        stroke(P["top_sh"], 1.2 * s, a=0.3))
    for k in range(4):
        cv.drawCircle(*_P(c, s, -50 + dx, 190 + 60 * k), 5 * s, fill("#7a5420"))
    cv.drawPath(rrect(*_P(c, s, 66 + dx, 330), 46 * s, 44 * s, 4 * s), stroke(P["top_sh"], 2.2 * s))
    # the lanyard and the badge
    for sd in (-1, 1):
        cv.drawLine(*_P(c, s, sd * 30 + dx, 96 + by), *_P(c, s, sd * 6 + dx, 236), stroke("#2a6ac8", 5 * s))
    badge(cv, *_P(c, s, dx, 240), s * 1.0, rot=-3 + math.sin(st.get("t", 0.0) * 1.4) * 2,
          star_glint=st.get("star_glint", 0.0))
    if st.get("headset", True):
        headset_neck(cv, c, s, dx, by)


def _torso_linda(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    _body(cv, c, s, P, dx, by, bot, sw)
    cv.drawPath(poly([_P(c, s, -40 + dx, 90 + by), _P(c, s, 40 + dx, 90 + by), _P(c, s, 34 + dx, bot),
                      _P(c, s, -34 + dx, bot)]), fill(P["blouse"]))
    cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 32 * s, 12 * s), fill(P["skin_sh"]))
    for sd in (-1, 1):
        cv.drawLine(*_P(c, s, sd * 40 + dx, 92 + by), *_P(c, s, sd * 36 + dx, bot), stroke(P["top_sh"], 4 * s))
        cv.drawPath(poly([_P(c, s, sd * 6 + dx, 98 + by), _P(c, s, sd * 36 + dx, 92 + by), _P(c, s, sd * 30 + dx, 124)]),
                    fill("#ffffff"))
    for k in range(13):              # pearls
        a = math.pi * (0.15 + 0.7 * k / 12)
        cv.drawCircle(*_P(c, s, dx + 36 * math.cos(a), 104 + by + 26 * math.sin(a)), 4.2 * s, fill("#f8f4ec"))
    for k in range(4):
        cv.drawCircle(*_P(c, s, 30 + dx, 190 + 60 * k), 4.5 * s, fill(P["top_sh"]))
    # a Christmas brooch: a holly sprig
    for sd in (-1, 1):
        cv.drawPath(ellipse(*_P(c, s, -76 + dx + sd * 9, 176), 10 * s, 5 * s), fill("#2a7a3a"))
    cv.drawCircle(*_P(c, s, -76 + dx, 172), 4.5 * s, fill("#d82a2a"))


def _torso_mark(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    _body(cv, c, s, P, dx, by, bot, sw)
    for sd in (-1, 1):               # the collar
        cv.drawPath(poly([_P(c, s, sd * 4 + dx, 98 + by), _P(c, s, sd * 42 + dx, 82 + by), _P(c, s, sd * 36 + dx, 128)]),
                    fill("#ffffff"))
        cv.drawPath(poly([_P(c, s, sd * 4 + dx, 98 + by), _P(c, s, sd * 42 + dx, 82 + by), _P(c, s, sd * 36 + dx, 128)]),
                    stroke(P["top_sh"], 1.6 * s))
    tie = poly([_P(c, s, -10 + dx, 100 + by), _P(c, s, 10 + dx, 100 + by), _P(c, s, 22 + dx, 330),
                _P(c, s, dx, 360), _P(c, s, -22 + dx, 330)])
    cv.drawPath(tie, fill(P["tie"]))
    cv.save()
    cv.clipPath(tie, doAntiAlias=True)
    for k in range(9):               # little Christmas trees on it
        tx, ty = dx + (-8 if k % 2 else 8), 130 + 26 * k
        cv.drawPath(poly([_P(c, s, tx, ty - 8), _P(c, s, tx + 6, ty + 5), _P(c, s, tx - 6, ty + 5)]),
                    fill("#f2f2ee", 0.85))
        cv.drawCircle(*_P(c, s, tx, ty - 9), 1.8 * s, fill("#f2c232"))
    cv.restore()
    cv.drawPath(poly([_P(c, s, -12 + dx, 96 + by), _P(c, s, 12 + dx, 96 + by), _P(c, s, 8 + dx, 116 + by),
                      _P(c, s, -8 + dx, 116 + by)]), fill(P["tie_sh"]))
    for k in range(4):
        cv.drawCircle(*_P(c, s, dx + 30, 170 + 60 * k), 3.6 * s, fill(P["top_sh"]))
    cv.drawPath(rrect(*_P(c, s, -104 + dx, 190), 44 * s, 44 * s, 3 * s), stroke(P["top_sh"], 1.8 * s))
    cv.drawLine(*_P(c, s, -92 + dx, 186), *_P(c, s, -92 + dx, 214), stroke("#2a4ac8", 3 * s))


def _torso_priya(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    _body(cv, c, s, P, dx, by, bot, sw)
    cv.drawPath(poly([_P(c, s, -34 + dx, 92 + by), _P(c, s, 34 + dx, 92 + by), _P(c, s, 10 + dx, 300),
                      _P(c, s, -10 + dx, 300)]), fill(P["blouse"]))
    cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 30 * s, 11 * s), fill(P["skin_sh"]))
    cv.drawPath(poly([_P(c, s, -22 + dx, 96 + by), _P(c, s, 22 + dx, 96 + by), _P(c, s, dx, 150)]), fill(P["skin"]))
    for sd in (-1, 1):               # lapels
        lp = poly([_P(c, s, sd * 34 + dx, 92 + by), _P(c, s, sd * 70 + dx, 110), _P(c, s, sd * 58 + dx, 170),
                   _P(c, s, sd * 12 + dx, 300)])
        cv.drawPath(lp, fill(P["top_hi"]))
        cv.drawPath(lp, stroke(P["top_sh"], 2 * s))
    cv.drawLine(*_P(c, s, -24 + dx, 114), *_P(c, s, 24 + dx, 114), stroke(GOLD, 1.4 * s, a=0.0))
    cv.drawCircle(*_P(c, s, dx, 136), 5 * s, fill(GOLD))
    cv.drawCircle(*_P(c, s, 16 + dx, 330), 5 * s, fill(P["top_sh"]))


def _torso_gary(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    _body(cv, c, s, P, dx, by, bot, sw)
    vest = [(-44 + dx, 100 + by), (-96 * sw + dx, 130), (-112 * sw + dx, 200), (-124 * sw + dx, bot),
            (124 * sw + dx, bot), (112 * sw + dx, 200), (96 * sw + dx, 130), (44 + dx, 100 + by), (dx, 220)]
    vp = poly([_P(c, s, x, y) for x, y in vest])
    cv.drawPath(vp, fill(P["vest"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["vest"], P["vest_sh"]])))
    cv.save()
    cv.clipPath(vp, doAntiAlias=True)
    for r in range(5):               # argyle
        for q in range(-3, 4):
            x, y = dx + q * 56 + (28 if r % 2 else 0), 230 + 56 * r
            cv.drawPath(poly([_P(c, s, x, y - 28), _P(c, s, x + 28, y), _P(c, s, x, y + 28), _P(c, s, x - 28, y)]),
                        fill("#9a4a3a" if (q + r) % 2 else P["vest_sh"], 0.7))
    cv.restore()
    cv.drawPath(vp, stroke(P["vest_sh"], 3 * s))
    for sd in (-1, 1):
        cv.drawPath(poly([_P(c, s, sd * 4 + dx, 98 + by), _P(c, s, sd * 40 + dx, 82 + by), _P(c, s, sd * 32 + dx, 124)]),
                    fill(P["top_hi"]))
    cv.drawPath(poly([_P(c, s, -8 + dx, 100 + by), _P(c, s, 8 + dx, 100 + by), _P(c, s, 6 + dx, 210),
                      _P(c, s, -6 + dx, 210)]), fill("#2a3a5a"))


def _torso_jess(cv, c, s, P, dx, by, st, sw):
    bot = st.get("bot", 440)
    _body(cv, c, s, P, dx, by, bot, sw * 1.04)
    cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 40 * s, 14 * s), fill(P["top_sh"]))
    cv.drawPath(ellipse(*_P(c, s, dx, 90 + by), 32 * s, 9 * s), fill(P["skin_sh"]))
    body = K._torso_shape(c, s, dx, by, bot, sw=sw * 1.04)
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for row, yy in enumerate((150, 400)):          # zigzag bands
        zz = skia.Path()
        zz.moveTo(*_P(c, s, -150 + dx, yy))
        for k in range(16):
            zz.lineTo(*_P(c, s, -150 + 20 * k + 10 + dx, yy + (12 if k % 2 == 0 else -12)))
        cv.drawPath(zz, stroke("#f4f0e8", 6 * s))
    for k in range(8):                             # snowflakes
        x, y = dx - 100 + 60 * (k % 4) + (30 if k >= 4 else 0), 210 + 80 * (k // 4)
        for a in range(3):
            with Xf(cv, *_P(c, s, x, y), rot=a * 60):
                cv.drawLine(0, -9 * s, 0, 9 * s, stroke("#f4f0e8", 2.2 * s))
    tr = poly([_P(c, s, dx, 210), _P(c, s, dx + 40, 330), _P(c, s, dx - 40, 330)])   # a knitted tree
    cv.drawPath(tr, fill("#2a8a4a"))
    star(cv, *_P(c, s, dx, 206), 11 * s, GOLD)
    for k in range(5):
        cv.drawCircle(*_P(c, s, dx - 22 + 11 * k, 300 - 22 * (k % 3)), 3.2 * s, fill(["#f4f0e8", GOLD, "#5ab0f0"][k % 3]))
    cv.restore()


TORSO = {"clara": _torso_clara, "owen": _torso_owen, "linda": _torso_linda, "mark": _torso_mark,
         "priya": _torso_priya, "gary": _torso_gary, "jess": _torso_jess}


# ================================================================= props
GIFT_COLS = {1: ("#2a8a5a", "#f2c232"), 2: ("#c8343c", "#f4f0e8"), 3: ("#2a5aa8", "#f2c232"),
             4: ("#6a3a8a", "#f4f0e8"), 5: ("#e8e2d4", "#c8343c"), 6: ("#1e2a4a", "#f2c232")}


def gift_box(cv, x, y, s, col="#c8343c", rib="#f4f0e8", lid=0.0, tag=True, a=1.0, rot=0.0, w=200, h=150, t=0.0,
             tag_text=None, shadow=True):
    """a wrapped present, (x, y) the centre of its base; lid 0..1 lifts the lid off"""
    with Xf(cv, x, y, rot=rot, s=s):
        if shadow:
            cv.drawPath(ellipse(0, 4, w * 0.62, 16), fill("#000", 0.3 * a, blur=8))
        body = rrect(-w / 2, -h, w, h, 6)
        cv.drawPath(body, fill(col, a, shader=lin((-w / 2, 0), (w / 2, 0), [shade(col, 1.12), col, shade(col, 0.8)])))
        for k in range(6):          # a little paper pattern
            for q in range(4):
                cv.drawCircle(-w / 2 + 18 + (w - 36) * k / 5, -h + 22 + (h - 40) * q / 3, 4,
                              fill(shade(col, 1.3), 0.45 * a))
        cv.drawRect(skia.Rect.MakeLTRB(-14, -h, 14, 0), fill(rib, a))
        lk = ease_out(clamp(lid))
        with Xf(cv, 40 * lk, -h - 160 * lk, rot=24 * lk):
            cv.drawPath(rrect(-w / 2 - 10, -34, w + 20, 40, 6), fill(shade(col, 1.05), a))
            cv.drawRect(skia.Rect.MakeLTRB(-14, -34, 14, 6), fill(rib, a))
            for sd in (-1, 1):      # the bow
                with Xf(cv, sd * 30, -46, rot=sd * 20):
                    cv.drawPath(ellipse(0, 0, 34, 20), fill(rib, a))
                    cv.drawPath(ellipse(0, 0, 18, 8), fill(shade(rib, 0.8), a))
            cv.drawCircle(0, -42, 13, fill(shade(rib, 0.92), a))
            if tag:
                cv.drawLine(10, -40, 60, -6, stroke("#8a6a4a", 2, a=a))
                with Xf(cv, 74, 10, rot=-14):
                    cv.drawPath(rrect(-26, -18, 52, 36, 5), fill("#fbf6ea", a))
                    cv.drawCircle(-18, 0, 3, fill("#8a6a4a", a))
                    star(cv, 6, 0, 11, GOLD, a=a, edge=GOLD_SH)
                    if tag_text:
                        text(cv, tag_text, 6, 30, HAND_OWEN, 18, INK, a=a)
        if lk > 0.2:                # the glow from inside
            cv.drawPath(ellipse(0, -h, w * 0.4, 20), fill("#fff2c0", 0.6 * a * lk, blur=14))


def star_card(cv, x, y, s, rot=0.0, lines=(), k=1.0, sig_k=1.0, a=1.0, to=None, size=34, paper="#fbf6ea", w=380,
              h=250, seed=0, glow=0.0):
    """a little card in his handwriting, signed with a hand-drawn star"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-w / 2 + 6, -h / 2 + 8, w, h, 8), fill("#000", 0.3 * a, blur=10))
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 8), fill(paper, a))
        cv.drawPath(rrect(-w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 4), stroke("#d8b45a", 2, a=0.6 * a))
        n = sum(len(l_) for l_ in lines)
        shown = int(round(clamp(k) * n))
        yy = -h / 2 + 64
        if to:
            text(cv, to, -w / 2 + 34, yy, HAND_OWEN, size * 0.8, "#6a6a7a", a=a, align="left")
            yy += size * 1.1
        for l_ in lines:
            part = l_[:max(0, shown)]
            shown -= len(l_)
            if part:
                text(cv, part, -w / 2 + 34, yy, HAND_OWEN, size, INK, a=a, align="left")
            yy += size * 1.15
        if sig_k > 0:
            if glow > 0:
                cv.drawCircle(w / 2 - 60, h / 2 - 52, 50, fill(GOLD_HI, 0.5 * glow * a, blur=18))
            doodle_star(cv, w / 2 - 60, h / 2 - 52, 26, k=sig_k, ink="#c88a1a", a=a, w=4.5, seed=seed)


def pot(cv, x, y, w, h, col="#c8744a", a=1.0):
    p = poly([(x - w / 2, y - h), (x + w / 2, y - h), (x + w * 0.38, y), (x - w * 0.38, y)])
    cv.drawPath(p, fill(col, a, shader=lin((x - w / 2, 0), (x + w / 2, 0), [shade(col, 1.1), col, shade(col, 0.78)])))
    cv.drawPath(rrect(x - w / 2 - 6, y - h - 4, w + 12, h * 0.26, 4), fill(shade(col, 1.08), a))
    cv.drawPath(ellipse(x, y - h + 2, w / 2 - 2, 8), fill("#4a3022", a))


def cactus(cv, x, y, s, t=0.0, a=1.0, flower=1.0, face=False):
    """a tiny, round, very forgiving cactus in a terracotta pot (x, y: the pot's base)"""
    with Xf(cv, x, y, s=s):
        g, g_sh, g_hi = "#4aa060", "#2e7a44", "#7cc88a"
        sw = math.sin(t * 1.6) * 1.5
        with Xf(cv, 0, -92, rot=sw):
            for sd in (-1, 1):       # the arms
                arm = skia.Path()
                arm.moveTo(sd * 28, -40)
                arm.quadTo(sd * 66, -40, sd * 62, -96)
                cv.drawPath(arm, stroke(g_sh, 30, a=a))
                cv.drawPath(arm, stroke(g, 24, a=a))
            body = rrect(-38, -150, 76, 160, 38)
            cv.drawPath(body, fill(g, a, shader=lin((-38, 0), (38, 0), [g_hi, g, g_sh])))
            for k in (-18, 0, 18):
                cv.drawLine(k, -140, k * 1.1, 0, stroke(g_sh, 2.4, a=0.6 * a))
            for i in range(16):
                px = -30 + 60 * hash01(i, 3)
                py = -140 + 130 * hash01(i, 4)
                cv.drawLine(px, py, px + 6, py - 5, stroke("#f6f2e0", 1.6, a=0.9 * a))
            if flower > 0:
                for k in range(5):
                    with Xf(cv, 0, -150, rot=k * 72):
                        cv.drawPath(ellipse(0, -12 * flower, 7 * flower, 12 * flower), fill("#f58aa8", a))
                cv.drawCircle(0, -150, 5 * flower, fill("#f6d24a", a))
            if face:
                for sd in (-1, 1):
                    cv.drawCircle(sd * 12, -80, 3.5, fill("#1a2a1a", a))
                sm = skia.Path()
                sm.moveTo(-7, -68)
                sm.quadTo(0, -61, 7, -68)
                cv.drawPath(sm, stroke("#1a2a1a", 2.4, a=a))
        pot(cv, 0, 0, 120, 92, a=a)


def dead_plant(cv, x, y, s, seed=0, a=1.0, t=0.0):
    """a pot of brown, crispy, drooping stems (her track record)"""
    with Xf(cv, x, y, s=s):
        for i in range(5):
            ang = -40 + 20 * i + 10 * hash01(seed, i)
            st_ = skia.Path()
            st_.moveTo(0, -80)
            mx = math.sin(math.radians(ang)) * 60
            st_.quadTo(mx * 0.8, -170 - 20 * hash01(seed, i, 2), mx * 1.6, -120 + 30 * hash01(seed, i, 3))
            cv.drawPath(st_, stroke("#8a6a3a", 4, a=a))
            with Xf(cv, mx * 1.6, -120 + 30 * hash01(seed, i, 3), rot=90 + ang * 2):
                cv.drawPath(ellipse(0, 10, 7, 16), fill("#a8844a" if i % 2 else "#7a5a2e", a))
        cv.drawPath(ellipse(50, -6, 12, 6), fill("#9a7a42", a))
        pot(cv, 0, 0, 100, 80, col="#d8d0c0", a=a)


def knit_gloves(cv, x, y, s, rot=0.0, a=1.0):
    """fingerless gloves, red with cream stripes"""
    with Xf(cv, x, y, rot=rot, s=s):
        for i, (gx, gr) in enumerate(((-70, -10), (64, 12))):
            with Xf(cv, gx, 0, rot=gr):
                g = rrect(-48, -90, 96, 170, 30)
                cv.drawPath(g, fill("#c8343c", a, shader=lin((-48, 0), (48, 0), ["#e0484e", "#c8343c", "#9a2228"])))
                for k in range(4):   # finger stubs
                    cv.drawPath(rrect(-44 + 23 * k, -118, 20, 36, 9), fill("#c8343c", a))
                    cv.drawPath(rrect(-44 + 23 * k, -122, 20, 10, 4), fill("#f4ecd8", a))
                cv.drawPath(rrect(-70, -40, 32, 60, 14), fill("#c8343c", a))
                for yy in (-30, -4):
                    cv.drawRect(skia.Rect.MakeLTRB(-48, yy, 48, yy + 12), fill("#f4ecd8", a))
                cv.drawPath(rrect(-50, 40, 100, 44, 8), fill("#9a2228", a))
                for k in range(9):
                    cv.drawLine(-44 + 11 * k, 44, -44 + 11 * k, 80, stroke("#7a1820", 2, a=a))
                for k in range(8):
                    for q in range(5):
                        cv.drawPath(ellipse(-36 + 10 * k, -76 + 26 * q, 3, 5), stroke(shade("#c8343c", 0.8), 1, a=0.5 * a))


def name_mug(cv, x, y, s, name="CLARA", col="#ffffff", ink="#c8343c", steam=0.0, t=0.0, a=1.0, rot=0.0):
    """a mug with her name on it, spelled right"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(ellipse(0, 4, 110, 14), fill("#000", 0.25 * a, blur=8))
        h_ = skia.Path()
        h_.addOval(skia.Rect.MakeLTRB(70, -150, 150, -50))
        cv.drawPath(h_, stroke(shade(col, 0.85), 22, a=a))
        body = rrect(-90, -200, 180, 200, 20)
        cv.drawPath(body, fill(col, a, shader=lin((-90, 0), (90, 0), [shade(col, 0.9), col, shade(col, 0.82)])))
        cv.drawPath(ellipse(0, -200, 90, 16), fill(shade(col, 0.8), a))
        cv.drawPath(ellipse(0, -198, 80, 11), fill("#6a3e22", a))
        text(cv, name, 0, -82, F_XBOLD, 46 if len(name) <= 5 else 38, ink, a=a)
        star(cv, 0, -148, 14, GOLD, a=a)
        for k in range(3) if steam > 0 else ():
            u = (t * 0.5 + k * 0.33) % 1.0
            p = skia.Path()
            p.moveTo(-30 + 30 * k, -210 - 60 * u)
            p.cubicTo(-50 + 30 * k, -240 - 60 * u, -10 + 30 * k, -270 - 60 * u, -30 + 30 * k, -300 - 60 * u)
            cv.drawPath(p, stroke("#ffffff", 8, a=0.35 * steam * a * math.sin(math.pi * u), blur=3))


def paper_cup(cv, x, y, s, name="KLARA", a=1.0, rot=0.0):
    with Xf(cv, x, y, rot=rot, s=s):
        body = poly([(-70, -230), (70, -230), (56, 0), (-56, 0)])
        cv.drawPath(body, fill("#f6f2ea", a))
        cv.drawPath(poly([(-66, -160), (66, -160), (61, -80), (-61, -80)]), fill("#a87a4a", a))
        cv.drawPath(rrect(-80, -262, 160, 36, 10), fill("#ffffff", a))
        cv.drawPath(rrect(-80, -262, 160, 36, 10), stroke("#d8d2c8", 2, a=a))
        text(cv, name, 0, -186, HAND_OWEN, 44, "#1a1c22", a=a)


def name_tag(cv, x, y, s, name="KIARA", a=1.0, rot=0.0):
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-150, -100, 300, 200, 16), fill("#000", 0.25 * a, blur=6))
        cv.drawPath(rrect(-150, -100, 300, 200, 16), fill("#ffffff", a))
        cv.drawPath(rrect(-150, -100, 300, 74, 16), fill("#d82a3a", a))
        cv.drawRect(skia.Rect.MakeLTRB(-150, -50, 150, -26), fill("#d82a3a", a))
        text(cv, "HELLO", 0, -56, F_XBOLD, 40, "#ffffff", a=a)
        text(cv, "my name is", 0, -32, F_BOLD, 16, "#ffffff", a=a)
        text(cv, name, 0, 58, HAND_OWEN, 66, "#1a1c22", a=a)


def birthday_card(cv, x, y, s, name="CLAIRE", a=1.0, rot=0.0):
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-150, -110, 300, 220, 8), fill("#000", 0.25 * a, blur=6))
        cv.drawPath(rrect(-150, -110, 300, 220, 8), fill("#f6e6f0", a))
        for k in range(7):
            cv.drawCircle(-120 + 40 * k, -86, 6, fill(["#f2c232", "#5ab0f0", "#f06a8a"][k % 3], a))
        text(cv, "Happy Birthday", 0, -24, CAVEAT, 40, "#8a2a5a", a=a)
        text(cv, name + "!", 0, 50, CAVEAT, 64, "#8a2a5a", a=a)


def cross_out(cv, x, y, r, k=1.0, a=1.0):
    """a big red X, drawn in two strokes"""
    for i, (x0, y0, x1, y1) in enumerate(((-1, -1, 1, 1), (1, -1, -1, 1))):
        u = clamp(k * 2 - i)
        if u <= 0:
            continue
        cv.drawLine(x + x0 * r, y + y0 * r, x + lerp(x0, x1, u) * r, y + lerp(y0, y1, u) * r,
                    stroke("#e8232e", r * 0.22, a=a, cap="round"))


def vinyl(cv, x, y, s, out_k=0.0, spin=0.0, a=1.0, rot=0.0, title="Snowlight"):
    """a record in its sleeve; out_k slides the disc out to the right"""
    with Xf(cv, x, y, rot=rot, s=s):
        u = ease_out(clamp(out_k))
        dx_ = 190 * u
        with Xf(cv, dx_, 0, rot=spin * 57.3):
            cv.drawCircle(0, 0, 196, fill("#111114", a))
            for r in range(70, 194, 10):
                cv.drawCircle(0, 0, r, stroke("#2a2a30", 1.4, a=a))
            sh = skia.Path()
            sh.addArc(skia.Rect.MakeLTRB(-180, -180, 180, 180), -60, 40)
            cv.drawPath(sh, stroke("#ffffff", 20, a=0.12 * a))
            cv.drawCircle(0, 0, 64, fill("#c8343c", a))
            star(cv, 0, -26, 14, GOLD, a=a)
            text(cv, title.upper(), 0, 14, F_BOLD, 13, "#fbeedd", a=a)
            cv.drawCircle(0, 0, 6, fill("#111114", a))
        sl = rrect(-210, -210, 420, 420, 6)
        cv.drawPath(sl, fill("#1e2a5a", a, shader=lin((0, -210), (0, 210), ["#2a3a7a", "#141c40"])))
        cv.drawCircle(80, -80, 70, fill("#f6eed0", a))              # a moon
        cv.drawCircle(110, -100, 62, fill("#22306a", a))
        for i in range(30):
            cv.drawCircle(-190 + 380 * hash01(i, 61), -190 + 300 * hash01(i, 62), 2 + 2 * hash01(i, 63),
                          fill("#ffffff", 0.7 * a))
        for k in range(3):
            WN.music_note(cv, -120 + 70 * k, 40 - 20 * (k % 2), 1.4, a=a, col="#f6eed0", double=k == 1)
        text(cv, title, -40, 150, CAVEAT, 70, "#f6eed0", a=a)


def snow_globe(cv, x, y, s, t=0.0, shake=0.0, lamp=1.0, it=0.0, a=1.0, two=False):
    """a snow globe of their office block; (x, y) the centre of the base; one
    window lit (her desk lamp) -- and, once you know, the IT room's blue"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(ellipse(0, 6, 210, 24), fill("#000", 0.3 * a, blur=10))
        base = poly([(-190, -80), (190, -80), (170, 0), (-170, 0)])
        cv.drawPath(base, fill("#6a3e22", a, shader=lin((-190, 0), (190, 0), ["#8a5a32", "#6a3e22", "#4a2a16"])))
        cv.drawPath(rrect(-70, -56, 140, 34, 4), fill(GOLD, a))
        text(cv, "FLOOR 3", 0, -32, F_BOLD, 18, "#5a3a10", a=a)
        R_ = 200
        cy = -80 - R_ + 30
        glass = skia.Path()
        glass.addCircle(0, cy, R_)
        cv.save()
        cv.clipPath(glass, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeLTRB(-R_, cy - R_, R_, cy + R_), fill("#000", a, shader=lin(
            (0, cy - R_), (0, cy + R_), ["#24305e", "#4a5a8e"])))
        cv.drawPath(ellipse(0, -60, 220, 60), fill("#f4f8ff", a))
        # the office block
        bx0, bx1, by0, by1 = -110, 110, -330, -70
        cv.drawRect(skia.Rect.MakeLTRB(bx0, by0, bx1, by1), fill("#d8c8b0", a))
        cv.drawRect(skia.Rect.MakeLTRB(bx0 - 8, by0 - 14, bx1 + 8, by0), fill("#f4f8ff", a))
        for fl in range(4):
            for wx in range(4):
                X0 = bx0 + 18 + 50 * wx
                Y0 = by0 + 20 + 62 * fl
                lit_ = 0.0
                col = "#3a4466"
                if fl == 1 and wx == 1:
                    lit_ = lamp
                    col = "#ffd27a"
                if fl == 1 and wx == 2 and it > 0:
                    lit_ = it
                    col = "#8ad0ff"
                cv.drawRect(skia.Rect.MakeLTRB(X0, Y0, X0 + 34, Y0 + 40), fill("#3a4466", a))
                if lit_ > 0:
                    cv.drawRect(skia.Rect.MakeLTRB(X0, Y0, X0 + 34, Y0 + 40), fill(col, a * lit_))
                    cv.drawCircle(X0 + 17, Y0 + 20, 40, fill(col, 0.45 * a * lit_, blur=14))
        cv.drawPath(rrect(-26, -120, 52, 50, 4), fill("#6a4a32", a))
        for k in range(5):           # little trees
            px = -170 + 70 * k if k < 2 else 60 + 50 * (k - 2)
            if abs(px) < 120 and k >= 2:
                px = 130 + 20 * (k - 2)
            cv.drawPath(poly([(px, -150), (px + 22, -90), (px - 22, -90)]), fill("#2a6a4a", a))
            cv.drawPath(poly([(px, -150), (px + 10, -128), (px - 10, -128)]), fill("#f4f8ff", a))
        # the snow, swirling after a shake and settling
        for i in range(90):
            ph = hash01(i, 81)
            r0 = R_ * 0.95 * math.sqrt(hash01(i, 82))
            ang = 2 * math.pi * hash01(i, 83) + shake * (1.5 + hash01(i, 84)) * math.sin(t * 2 + i)
            fall = (t * (12 + 10 * hash01(i, 85)) + ph * 300) % 300
            sx_ = r0 * math.cos(ang) * (0.3 + 0.7 * shake) + (1 - shake) * (-R_ + 2 * R_ * hash01(i, 86))
            sy_ = cy + (r0 * math.sin(ang)) * shake + (1 - shake) * (-R_ + fall + 20)
            cv.drawCircle(sx_, sy_, 3 + 3 * hash01(i, 87), fill("#ffffff", 0.9 * a))
        cv.restore()
        cv.drawCircle(0, cy, R_, stroke("#dfe8f6", 4, a=0.6 * a))
        hl = skia.Path()
        hl.addArc(skia.Rect.MakeLTRB(-R_ + 24, cy - R_ + 24, R_ - 24, cy + R_ - 24), 200, 60)
        cv.drawPath(hl, stroke("#ffffff", 18, a=0.35 * a, cap="round"))
        cv.drawCircle(R_ * 0.45, cy - R_ * 0.55, 14, fill("#ffffff", 0.5 * a))


def santa_hat(cv, x, y, s, t=0.0, papers=7, a=1.0, rot=0.0, fold=1.0, names=None):
    """the Santa hat, upright like a bag, folded names inside (x, y: the centre of its fur rim)"""
    with Xf(cv, x, y, rot=rot, s=s):
        body = skia.Path()
        body.moveTo(-170, 10)
        body.cubicTo(-160, 220, 160, 220, 170, 10)
        body.close()
        cv.drawPath(body, fill("#c8202c", a, shader=lin((-170, 0), (170, 0), ["#e0343e", "#c8202c", "#8a141c"])))
        tip = skia.Path()             # the tip flops over the back
        tip.moveTo(-120, -20)
        tip.cubicTo(-60, -200, 120, -230, 200 * fold + 40, -90)
        tip.lineTo(170 * fold + 40, -60)
        tip.cubicTo(100, -150, 20, -120, 120, -20)
        tip.close()
        cv.drawPath(tip, fill("#b81c28", a))
        cv.drawCircle(200 * fold + 54, -70, 38, fill("#f6f4ee", a))
        for i in range(papers):      # the folded names sticking out of the rim
            px = -110 + 220 * (i + 0.5) / papers + 10 * math.sin(i * 2.1)
            with Xf(cv, px, -6, rot=-30 + 60 * hash01(i, 91)):
                cv.drawPath(rrect(-26, -60, 52, 66, 3), fill("#fbf8ee", a))
                cv.drawLine(-26, -28, 26, -28, stroke("#d8d0c0", 2, a=a))
                if names and i < len(names):
                    text(cv, names[i], 0, -36, HAND_OWEN, 15, INK, a=0.8 * a)
        rim = rrect(-190, -22, 380, 64, 32)
        cv.drawPath(rim, fill("#f6f4ee", a))
        for i in range(28):
            cv.drawCircle(-180 + 360 * hash01(i, 92), -16 + 52 * hash01(i, 93), 9 + 6 * hash01(i, 94),
                          fill("#e6e2d8", 0.7 * a))


def paper_slip(cv, x, y, s, rot=0.0, name="CLARA", open_k=1.0, a=1.0, star_k=0.0, hand=HAND_OWEN, ink=INK,
               glow=0.0):
    """a slip from the hat: folded in half (open_k 0) or open, the name written on it"""
    u = ease_io(clamp(open_k))
    with Xf(cv, x, y, rot=rot, s=s):
        w, h = 340, 200
        cv.drawPath(rrect(-w / 2 + 6, -h / 2 + 8, w, h, 4), fill("#000", 0.3 * a, blur=10))
        if glow > 0:
            cv.drawPath(rrect(-w / 2 - 20, -h / 2 - 20, w + 40, h + 40, 20), fill(GOLD_HI, 0.4 * glow * a, blur=24))
        cv.drawPath(rrect(-w / 2, 0, w, h / 2, 4), fill("#f4efe2", a))
        top_h = h / 2 * (2 * u - 1)            # the top half: folded down over the bottom, swinging up
        if top_h >= 0:
            cv.drawPath(rrect(-w / 2, -top_h, w, top_h + 1, 4), fill("#fbf8ee", a))
            cv.drawLine(-w / 2, 0, w / 2, 0, stroke("#d8d0c0", 2, a=a))
            if u > 0.75:
                aa = a * clamp((u - 0.75) / 0.2)
                text(cv, name, -12 if star_k > 0 else 0, 30, hand, 84, ink, a=aa)
                if star_k > 0:
                    doodle_star(cv, w / 2 - 60, 6, 26, k=star_k, ink="#c88a1a", a=aa, w=5)
        else:
            cv.drawPath(rrect(-w / 2, 0, w, -top_h + 1, 4), fill("#ece4d2", a))
            cv.drawLine(-w / 2, 0, w / 2, 0, stroke("#c8c0ae", 2, a=a))


def printer(cv, x, y, s, t=0.0, printing=0.0, a=1.0, fixed=0.0):
    """an office printer on a cabinet, (x, y) its base"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-170, -260, 340, 260, 8), fill("#6a6e78", a))
        cv.drawPath(rrect(-200, -470, 400, 220, 14), fill("#e8e8e4", a, shader=lin((0, -470), (0, -250),
                                                                                  ["#f6f6f2", "#cfd0cc"])))
        cv.drawPath(rrect(-180, -500, 360, 40, 10), fill("#d8d8d4", a))
        cv.drawPath(rrect(-150, -380, 300, 20, 6), fill("#2a2a30", a))
        cv.drawPath(rrect(110, -450, 60, 34, 6), fill("#2a3a4a", a))
        cv.drawCircle(124, -433, 5, fill("#5ae07a" if fixed > 0.5 else ("#f04a3a" if int(t * 3) % 2 else "#4a1a1a"), a))
        if printing > 0:
            for k in range(3):
                u = (t * 1.6 + k / 3) % 1.0
                with Xf(cv, -20 + 260 * u * printing, -370 + 160 * u * u, rot=-30 * u):
                    cv.drawRect(skia.Rect.MakeLTRB(-70, -50, 70, 50), fill("#ffffff", a * (1 - u * 0.5)))
                    for q in range(4):
                        cv.drawLine(-50, -30 + 16 * q, 40, -30 + 16 * q, stroke("#aab0bc", 2, a=a))
        cv.drawPath(rrect(-140, -250, 280, 30, 6), fill("#f4f4f0", a))


def car_keys(cv, x, y, s, t=0.0, a=1.0):
    """a ring with two keys and a fob, swinging (x, y: the ring's top)"""
    sw = math.sin(t * 5) * 14
    with Xf(cv, x, y, rot=sw, s=s):
        cv.drawCircle(0, 30, 26, stroke("#c8ccd2", 6, a=a))
        with Xf(cv, -10, 54, rot=14):
            cv.drawPath(rrect(-26, 0, 52, 84, 22), fill("#1a1c22", a))
            cv.drawCircle(0, 30, 9, fill("#c8343c", a))
        with Xf(cv, 16, 54, rot=-24):
            cv.drawCircle(0, 10, 18, fill("#d8b45a", a))
            cv.drawPath(rrect(-6, 20, 12, 70, 3), fill("#d8b45a", a))
            for k in range(3):
                cv.drawRect(skia.Rect.MakeLTRB(6, 50 + 12 * k, 14, 56 + 12 * k), fill("#d8b45a", a))


def parking_sign(cv, x, y, s, k=1.0, a=1.0):
    """'RESERVED: OWEN', the name struck out and PRIYA stuck over it"""
    with Xf(cv, x, y, s=s):
        cv.drawRect(skia.Rect.MakeLTRB(-10, -300, 10, 300), fill("#8a8e96", a))
        cv.drawPath(rrect(-170, -330, 340, 240, 12), fill("#2a5aa8", a))
        cv.drawPath(rrect(-160, -320, 320, 220, 8), stroke("#ffffff", 4, a=a))
        text(cv, "P", -112, -170, F_XBOLD, 110, "#ffffff", a=a)
        text(cv, "RESERVED", 40, -270, F_XBOLD, 30, "#ffffff", a=a)
        text(cv, "OWEN", 40, -200, F_XBOLD, 56, "#ffffff", a=a)
        u = clamp(k)
        if u > 0:
            with Xf(cv, 40, -190, rot=-6, s=lerp(1.4, 1.0, ease_out(u))):
                cv.drawPath(rrect(-110, -50, 220, 80, 6), fill("#fbf2a8", a * u))
                text(cv, "PRIYA", 0, 18, HAND_OWEN, 62, "#1a1c22", a=a * u)


def laptop(cv, x, y, s, screen="fixed", a=1.0, rot=0.0, t=0.0):
    """a laptop held up, its screen to us (x, y: the hinge centre)"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(poly([(-230, 0), (230, 0), (260, 40), (-260, 40)]), fill("#b8bcc4", a))
        cv.drawPath(rrect(-220, -300, 440, 300, 14), fill("#2a2c32", a))
        cv.drawPath(rrect(-204, -286, 408, 266, 6), fill("#1a1c22", a))
        sc = skia.Rect.MakeLTRB(-198, -280, 198, -26)
        if screen == "fixed":
            cv.drawRect(sc, fill("#000", a, shader=lin((0, -280), (0, -26), ["#e8f4ec", "#c8e8d4"])))
            cv.drawCircle(0, -170, 64, fill("#2aa85a", a))
            p = skia.Path()
            p.moveTo(-30, -172)
            p.lineTo(-8, -148)
            p.lineTo(34, -196)
            cv.drawPath(p, stroke("#ffffff", 14, a=a, cap="round"))
            text(cv, "All fixed!", 0, -60, F_BOLD, 34, "#1a5a34", a=a)
        else:
            cv.drawRect(sc, fill("#2a6ac8", a))
            text(cv, ":(", -140, -170, F_XBOLD, 80, "#ffffff", a=a, align="left")
        star(cv, 180, -12, 9, GOLD, a=a)      # his little sticker on the bezel


def donut_box(cv, x, y, s, t=0.0, a=1.0, open_k=1.0):
    """a pink box of a dozen donuts, lid up (x, y: the front of the box)"""
    with Xf(cv, x, y, s=s):
        u = ease_out(clamp(open_k))
        cv.drawPath(poly([(-260, -260 * u - 10), (260, -260 * u - 10), (260, -10), (-260, -10)]),
                    fill("#f6b8c8", a))
        text(cv, "DONUTS", 0, -200 * u, F_XBOLD, 54 * u + 1, "#c8346a", a=a * u)
        cv.drawPath(poly([(-280, 0), (280, 0), (240, -150), (-240, -150)]), fill("#f0e0d0", a))
        cols = ["#f58aa8", "#6a3a22", "#f6f2e8", "#f2c232", "#6ab0e8", "#f58aa8"]
        for r in range(2):
            for k in range(6):
                dx_ = -200 + 80 * k + (20 if r else 0) * 0
                dy_ = -110 + 64 * r
                cv.drawPath(ellipse(dx_, dy_, 40, 26), fill("#d8a060", a))
                cv.drawPath(ellipse(dx_, dy_ - 4, 34, 20), fill(cols[(k + r) % 6], a))
                cv.drawPath(ellipse(dx_, dy_ - 3, 11, 7), fill("#c8905a", a))
                for q in range(5):
                    cv.drawLine(dx_ - 20 + 9 * q, dy_ - 10 + 8 * (q % 2), dx_ - 15 + 9 * q, dy_ - 12 + 8 * (q % 2),
                                stroke(["#ffffff", "#5ab0f0", "#f2c232"][q % 3], 3, a=a))
        cv.drawPath(poly([(-280, 0), (280, 0), (280, 60), (-280, 60)]), fill("#f6b8c8", a))


def paper_coffee(cv, x, y, s, a=1.0, rot=0.0):
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(poly([(-50, -160), (50, -160), (40, 0), (-40, 0)]), fill("#f6f2ea", a))
        cv.drawPath(poly([(-47, -110), (47, -110), (43, -56), (-43, -56)]), fill("#c8343c", a))
        cv.drawPath(rrect(-58, -182, 116, 26, 8), fill("#ffffff", a))
        star(cv, 0, -83, 12, GOLD, a=a)


def desk_lamp(cv, x, y, s, on=1.0, a=1.0):
    """an angled desk lamp, warm; (x, y) its base"""
    with Xf(cv, x, y, s=s):
        if on > 0:
            cv.drawPath(poly([(70, -300), (150, -290), (300, 0), (-80, 0)]), fill("#ffd68a", 0.22 * on * a, blur=30))
            cv.drawCircle(110, -280, 120, fill("#ffd68a", 0.35 * on * a, blur=50))
        cv.drawPath(ellipse(0, -10, 70, 16), fill("#2a2c32", a))
        cv.drawLine(0, -14, -40, -220, stroke("#2a2c32", 12, a=a))
        cv.drawLine(-40, -220, 80, -330, stroke("#2a2c32", 12, a=a))
        cv.drawCircle(-40, -220, 12, fill("#3a3c44", a))
        with Xf(cv, 100, -320, rot=30):
            cv.drawPath(poly([(-50, -30), (40, -40), (70, 50), (-70, 50)]), fill("#2f7a6a", a))
            if on > 0:
                cv.drawPath(ellipse(0, 50, 70, 14), fill("#fff2c8", on * a))


def monitor(cv, x, y, s, screen=None, t=0.0, a=1.0, back=False, glow=1.0, w=420, h=260):
    """a monitor on its stand, (x, y) the foot; screen(cv, rect, t) draws its picture;
    back=True: seen from behind (a glow round it)"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-80, -18, 160, 18, 6), fill("#2a2c32", a))
        cv.drawRect(skia.Rect.MakeLTRB(-16, -120, 16, -10), fill("#34363e", a))
        if back:
            if glow > 0:
                cv.drawPath(rrect(-w / 2 - 30, -120 - h - 30, w + 60, h + 60, 40), fill("#9ad0ff", 0.3 * glow * a,
                                                                                       blur=30))
            cv.drawPath(rrect(-w / 2, -120 - h, w, h, 12), fill("#3a3c44", a, shader=lin((0, -120 - h), (0, -120),
                                                                                       ["#4a4c54", "#2a2c32"])))
            cv.drawPath(rrect(-60, -120 - h * 0.6, 120, h * 0.4, 20), fill("#2a2c32", a))
            return
        cv.drawPath(rrect(-w / 2, -120 - h, w, h, 12), fill("#1a1c22", a))
        rect = skia.Rect.MakeLTRB(-w / 2 + 12, -120 - h + 12, w / 2 - 12, -132)
        cv.save()
        cv.clipRect(rect)
        if screen:
            screen(cv, rect, t)
        else:
            cv.drawRect(rect, fill("#2a3a5a", a))
        cv.restore()


def sticky(cv, x, y, s, txt, rot=0.0, col="#fbe87a", a=1.0, size=34, k=1.0, emoji=None):
    """a sticky note in his handwriting"""
    u = ease_out(clamp(k))
    if u <= 0:
        return
    with Xf(cv, x, y, rot=rot + (1 - u) * 20, s=s * lerp(1.4, 1.0, u)):
        cv.drawPath(rrect(-84, -80, 172, 172, 3), fill("#000", 0.25 * a * u, blur=6))
        cv.drawPath(rrect(-86, -86, 172, 172, 3), fill(col, a * u))
        cv.drawRect(skia.Rect.MakeLTRB(-86, -86, 86, -66), fill(shade(col, 0.92), a * u))
        lines = txt.split("\n")
        for i, l_ in enumerate(lines):
            text(cv, l_, 0, -26 + (size + 6) * i + size * 0.5, HAND_OWEN, size, INK, a=a * u)
        if emoji:
            rich(cv, emoji, -22, 66, 40, INK, a=a * u)


def mug_404(cv, x, y, s, a=1.0, steam=0.0, t=0.0):
    with Xf(cv, x, y, s=s):
        h_ = skia.Path()
        h_.addOval(skia.Rect.MakeLTRB(56, -120, 120, -40))
        cv.drawPath(h_, stroke("#2a2c32", 18, a=a))
        cv.drawPath(rrect(-70, -160, 140, 160, 16), fill("#2a2c32", a))
        text(cv, "404", 0, -86, MONO, 42, "#5ae07a", a=a)
        text(cv, "COFFEE", 0, -54, MONO, 16, "#5ae07a", a=a)
        text(cv, "NOT FOUND", 0, -32, MONO, 16, "#5ae07a", a=a)


# ================================================================= arms
def v_hand(cv, x, y, s, rot, P):
    """a hand making a V: two fingers up, the others folded, the thumb across"""
    skin, sh = P["skin"], P["skin_sh"]
    with Xf(cv, x, y, rot=rot, s=s):
        for j, (fx, ang) in enumerate(((-9, -9), (9, 9))):
            with Xf(cv, fx, -52, rot=ang):
                cv.drawPath(rrect(-7.5, -62, 15, 66, 7.5), fill(sh))
                cv.drawPath(rrect(-6.5, -61, 13, 64, 6.5), fill(skin))
        cv.drawPath(ellipse(0, -30, 26, 30), fill(skin))
        for j in range(2):
            cv.drawCircle(-4 + 14 * j, -54 + 4 * j, 9, fill(skin))
            cv.drawCircle(-4 + 14 * j, -54 + 4 * j, 9, stroke(sh, 1.4))
        cv.drawPath(ellipse(-14, -40, 18, 8), fill(skin))
        cv.drawPath(ellipse(-14, -40, 18, 8), stroke(sh, 1.4))


def _arms(cv, c, s, P, st, who, dx, by, out):
    arms = st.get("arms", "side")
    k = ease_out(clamp(st.get("k", 1.0)))
    t = st.get("t", 0.0)
    spec = CAST[who]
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

    def left_down():
        PP._arm(cv, c, s, L, (-142 * sw + dx, 300), (-132 + dx, 430), P, sl, sl_sh, sl_sh, hand_rot=-172, open_k=0.3,
                age=age)

    def right_down():
        PP._arm(cv, c, s, Rr, (142 * sw + dx, 300), (132 + dx, 430), P, sl, sl_sh, sl_sh, hand_rot=172, open_k=0.3,
                flip=True, age=age)

    if arms in ("side", "wave", "mouth", "hold", "note"):
        TC._arms(cv, c, s, P, st, "ivy" if spec["female"] else "theo", dx, by, out)
        return
    if arms == "none":
        return
    if arms == "box":                  # a present held at the chest in both hands
        gy = lerp(430, st.get("box_y", 330), k)
        sleeve(L, (-150 * sw + dx, 340), (-96 + dx, gy - 40))
        sleeve(Rr, (150 * sw + dx, 340), (96 + dx, gy - 40))
        yr = st.get("year", 1)
        col, rib = GIFT_COLS.get(yr, GIFT_COLS[1])
        gift_box(cv, *_P(c, s, dx, gy + 30), s * 0.9, col, rib, lid=st.get("lid", 0.0), t=t,
                 tag_text=st.get("tag_text"), shadow=False)
        hand_at((-100 + dx, gy - 30), 70, open_k=0.5)
        hand_at((100 + dx, gy - 30), -70, flip=True, open_k=0.5)
        return
    if arms in ("paper", "offer"):     # a folded slip in the right hand: up by the face, or held out
        left_down()
        if arms == "paper":
            hd = (lerp(130, 128, k) + dx, lerp(430, 200, k))
            el = (lerp(150, 190, k) * sw + dx, lerp(330, 300, k))
        else:
            hd = (lerp(130, 250, k) + dx, lerp(430, 250, k))
            el = (lerp(150, 200, k) * sw + dx, lerp(330, 280, k))
        sleeve(Rr, el, hd)
        paper_slip(cv, *_P(c, s, hd[0] + 10, hd[1] - 60), s * 0.42, rot=st.get("paper_rot", -8),
                   name=st.get("paper_name", "CLARA"), open_k=st.get("paper_open", 0.0),
                   star_k=st.get("paper_star", 0.0), hand=st.get("paper_hand", HAND_OWEN))
        hand_at(hd, lerp(170, -12, k), flip=True, open_k=0.15)
        out["paper"] = _P(c, s, hd[0] + 10, hd[1] - 60)
        return
    if arms == "mug":                  # her name mug at the chest, both hands round it
        my = lerp(430, 330, k)
        sleeve(L, (-150 * sw + dx, 340), (-70 + dx, my - 40))
        sleeve(Rr, (150 * sw + dx, 340), (70 + dx, my - 40))
        name_mug(cv, *_P(c, s, dx - 10, my + 20), s * 0.5, steam=st.get("steam", 1.0), t=t)
        hand_at((-74 + dx, my - 36), 76, open_k=0.4)
        hand_at((74 + dx, my - 36), -76, flip=True, open_k=0.4)
        return
    if arms == "coffee":               # a takeaway coffee in the right hand, at the chest
        left_down()
        hd = (lerp(130, 70, k) + dx, lerp(430, 300, k))
        sleeve(Rr, (150 * sw + dx, 340), hd)
        paper_coffee(cv, *_P(c, s, hd[0] - 6, hd[1] + 36), s * 0.62)
        hand_at(hd, -80, flip=True, open_k=0.5)
        return
    if arms == "cold":                 # hugging herself, shivering
        sh_ = math.sin(t * 40) * 2 * st.get("shiver", 1.0)
        sleeve(L, (-150 * sw + dx, 330), (60 + dx + sh_, 250))
        sleeve(Rr, (150 * sw + dx, 330), (-56 + dx - sh_, 280))
        hand_at((64 + dx + sh_, 246), 60, open_k=0.2)
        hand_at((-60 + dx - sh_, 276), -60, flip=True, open_k=0.2)
        return
    if arms == "chin":                 # a hand at the chin (thinking / humming)
        left_down()
        hd = (lerp(130, 34, k) + dx, lerp(430, 130, k))
        sleeve(Rr, (150 * sw + dx, 330), hd)
        hand_at(hd, lerp(170, -20, k), flip=True, open_k=0.1)
        return
    if arms == "heart":                # a hand flat on her chest
        left_down()
        hd = (lerp(130, -10, k) + dx, lerp(430, 240, k))
        sleeve(Rr, (150 * sw + dx, 340), hd)
        hand_at(hd, lerp(170, -70, k), flip=True, open_k=0.6)
        return
    if arms == "point":                # pointing off to screen right (or left: point_dir -1)
        d = st.get("point_dir", 1)
        if d > 0:
            left_down()
        else:
            right_down()
        sh_pt = Rr if d > 0 else L
        hd = (d * lerp(130, 270, k) + dx, lerp(430, 220, k))
        sleeve(sh_pt, (d * lerp(150, 200, k) * sw + dx, lerp(330, 240, k)), hd)
        S.point_hand(cv, *_P(c, s, hd[0] + d * 60, hd[1] - 6), s * 0.95, d * 86, P)
        return
    if arms == "shrug":
        for sd, shp in ((-1, L), (1, Rr)):
            hd = (sd * lerp(130, 200, k) + dx, lerp(430, 300, k))
            sleeve(shp, (sd * 150 * sw + dx, 330), hd)
            hand_at(hd, sd * lerp(172, 60, k), flip=sd > 0, open_k=0.9)
        return
    if arms == "two":                  # two fingers up: "twice"
        left_down()
        hd = (lerp(130, 150, k) + dx, lerp(430, 170, k))
        sleeve(Rr, (lerp(150, 200, k) * sw + dx, lerp(330, 300, k)), hd)
        v_hand(cv, *_P(c, s, *hd), s * 0.95, lerp(170, 8, k), P)
        return
    if arms == "keys":                 # car keys dangling from a raised hand
        left_down()
        hd = (lerp(130, 140, k) + dx, lerp(430, 170, k))
        sleeve(Rr, (lerp(150, 200, k) * sw + dx, lerp(330, 300, k)), hd)
        car_keys(cv, *_P(c, s, hd[0] + 4, hd[1] - 40), s * 0.8, t=t)
        hand_at(hd, lerp(170, 6, k), flip=True, open_k=0.1)
        return
    if arms == "laptop":               # a laptop held open, screen to us
        ly = lerp(460, 380, k)
        sleeve(L, (-150 * sw + dx, 340), (-150 + dx, ly - 30))
        sleeve(Rr, (150 * sw + dx, 340), (150 + dx, ly - 30))
        laptop(cv, *_P(c, s, dx, ly), s * 0.72, screen=st.get("screen", "fixed"), t=t)
        hand_at((-150 + dx, ly - 30), 100, open_k=0.4)
        hand_at((150 + dx, ly - 30), -100, flip=True, open_k=0.4)
        return
    if arms == "donuts":               # an open box of donuts held out
        dy = lerp(460, 360, k)
        sleeve(L, (-150 * sw + dx, 340), (-170 + dx, dy + 10))
        sleeve(Rr, (150 * sw + dx, 340), (170 + dx, dy + 10))
        donut_box(cv, *_P(c, s, dx, dy + 40), s * 0.66, t=t)
        hand_at((-176 + dx, dy + 20), 140, open_k=0.6)
        hand_at((176 + dx, dy + 20), -140, flip=True, open_k=0.6)
        return
    if arms == "hat":                  # the Santa hat held out in both hands
        hy = lerp(430, 330, k)
        sleeve(L, (-150 * sw + dx, 340), (-120 + dx, hy))
        sleeve(Rr, (150 * sw + dx, 340), (120 + dx, hy))
        santa_hat(cv, *_P(c, s, dx, hy - 30), s * 0.62, t=t, names=st.get("hat_names"))
        hand_at((-124 + dx, hy + 4), 120, open_k=0.5)
        hand_at((124 + dx, hy + 4), -120, flip=True, open_k=0.5)
        return
    if arms == "shy":                  # scratching his curls, sheepish
        left_down()
        u = k
        hd = (lerp(130, 74, u) + dx, lerp(430, -70, u) + 5 * math.sin(t * 9) * u)
        sleeve(Rr, (lerp(150, 190, u) * sw + dx, lerp(330, 180, u)), (hd[0] + 26, hd[1] + 40))
        hand_at(hd, lerp(170, -40, u), flip=True, open_k=0.3)
        return
    if arms == "type":                 # at the desk: forearms forward, hands on the keyboard
        for sd, shp in ((-1, L), (1, Rr)):
            tap = 3 * math.sin(t * 18 + sd) * st.get("typing", 1.0)
            hd = (sd * 60 + dx, 360 + tap)
            sleeve(shp, (sd * 140 * sw + dx, 320), hd)
            hand_at(hd, sd * -150, flip=sd > 0, open_k=0.4)
        return
    if arms == "unwrap":               # both hands at the lid of a box on the desk (low)
        for sd, shp in ((-1, L), (1, Rr)):
            hd = (sd * 80 + dx, 380 - 30 * st.get("lift", 0.0))
            sleeve(shp, (sd * 146 * sw + dx, 320), hd)
            hand_at(hd, sd * -140, flip=sd > 0, open_k=0.6)
        return
    if arms == "gloves":               # hands up, showing off the fingerless gloves
        glove = dict(P, skin="#c8343c", skin_sh="#9a2228")
        for sd, shp in ((-1, L), (1, Rr)):
            hd = (sd * lerp(130, 110, k) + dx, lerp(430, 180, k))
            sleeve(shp, (sd * lerp(150, 180, k) * sw + dx, lerp(330, 310, k)), hd)
            PP.hand(cv, *_P(c, s, *hd), s * 0.95, sd * lerp(172, 10, k) + 4 * math.sin(t * 6 + sd), glove,
                    open_k=0.95, flip=sd > 0)
            for f in range(4):       # the bare fingertips
                ang = math.radians(sd * lerp(172, 10, k) - 24 + 16 * f)
                fx, fy = hd[0] + 66 * math.sin(ang) * sd ** 0, hd[1] - 66 * math.cos(ang)
                cv.drawCircle(*_P(c, s, fx, fy), 8 * s, fill(P["skin"]))
        return
    if arms == "drawer":               # reaching down to a drawer at his right
        left_down()
        u = k
        hd = (lerp(130, 190, u) + dx, lerp(430, 470, u))
        sleeve(Rr, (lerp(150, 190, u) * sw + dx, 330), hd)
        hand_at(hd, lerp(170, 150, u), flip=True, open_k=0.4)
        return
    TC._arms(cv, c, s, P, dict(st, arms="side"), "ivy" if spec["female"] else "theo", dx, by, out)


# ================================================================= the person
def person(cv, x, y, s, st):
    """anyone in the office, from the waist up (bot) or full length (legs).
    (x, y) the centre of the face, s the scale; st: who, outfit, arms, k, the
    face keys of toon_chars (turn, look, lookv, smile, mouth, brow, blush,
    blink, eyes_closed, tilt), bot, legs, pose, ph, view ('back')"""
    who = st.get("who", "clara")
    spec = CAST[who]
    P = pal(who, st.get("outfit"), st.get("pal_over"))
    female = spec["female"]
    sw = spec["sw"]
    hs = bsc = s
    t = st.get("t", 0.0)
    st = dict(st, who=who)
    st.setdefault("blink", blink_curve(t + 3.7 * hash01(len(who), 3), 2.4 + 0.6 * hash01(len(who), 5)))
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
        c = (c[0], c[1] + bob * bsc)
        cb = (cb[0], cb[1] + bob * bsc)
    if st.get("view") == "back":
        return _back(cv, c, cb, hs, bsc, P, st, who)
    hb, hf = HAIR[who]
    hb(cv, c, hs, P, st)
    cv.drawPath(rrect(*_P(c, hs, -14 + dx * 0.6, 48), 28 * hs, 52 * hs, 12 * hs), fill(P["skin_sh"]))
    TORSO[who](cv, cb, bsc, P, dx, by, st, sw)
    if not female or who in ("clara",):
        pass
    for sd in (-1, 1):              # ears (hers are under the bob)
        if sd * turn < 0.35 and who not in ("clara",):
            cv.drawPath(ellipse(*_P(c, hs, sd * 53 + dx * 0.2, 6), 9 * hs, 16 * hs), fill(P["skin_sh"]))
    tilt = st.get("tilt", 0.0)
    pv = _P(c, hs, dx * 0.5, 60)
    with Xf(cv, *pv, rot=tilt):
        cv.translate(-pv[0], -pv[1])
        C.head(cv, c, hs, P, st, female=female)
        if who == "owen":
            _freckles(cv, c, hs, P, st)
        if who == "linda":
            S._lines(cv, c, hs, P, st, amt=0.6, female=True)
        hf(cv, c, hs, P, st)
        if who == "linda":
            _cat_eye(cv, c, hs, P, st)
        if st.get("tear", 0.0) > 0.4:
            K.D._tear_track(cv, c, hs, st)
        if st.get("sweat", 0.0) > 0:
            u = st["sweat"]
            cv.drawPath(ellipse(*_P(c, hs, 56 + dx, -50 + 10 * math.sin(t * 3)), 5 * hs, 8 * hs),
                        fill("#bfe6ff", 0.85 * u))
    _arms(cv, cb, bsc, P, st, who, dx, by, out)
    out["head"] = c
    out["hs"] = hs
    return out


def _back(cv, c, cb, hs, bsc, P, st, who):
    """from behind: the body, the arms down, the back of the head"""
    t = st.get("t", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    bot = st.get("bot", 440)
    col, col_sh = P["top"], P["top_sh"]
    sw = CAST[who]["sw"]
    body = K._torso_shape(cb, bsc, 0, by, bot, sw=sw)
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
    if who in ("mark", "gary"):
        cv.drawPath(ellipse(*_P(c, hs, 0, -30), 56 * hs, 70 * hs), fill(P["skin"]))
        cv.drawPath(ellipse(*_P(c, hs, 0, 0), 58 * hs, 30 * hs), fill(P["hair"] if who == "gary" else P["hair_sh"]))
        return {"head": c, "hs": hs}
    hp = _hair_fill(c, hs, P, -110, 60)
    low = {"clara": 62, "linda": 34, "owen": 36, "priya": 40, "jess": 30}.get(who, 40)
    hair = [(-64, -40), (-70, 10), (-62, low - 6), (0, low), (62, low - 6), (70, 10), (64, -40), (44, -94), (0, -110),
            (-44, -94)]
    cv.drawPath(spline([_P(c, hs, px, py) for px, py in hair], tension=0.4), hp)
    if who == "owen":
        for i in range(16):
            _curl(cv, c, hs, P, -56 + 112 * hash01(i, 41), -96 + 120 * hash01(i, 42), 15, i, hp)
    if who == "priya":
        TC._braid(cv, c, hs, P, [(0, 20), (4, 120), (0, 230), (-4, 320)], 36, 24, tie="#d8b45a")
    if who == "jess":
        _puff_front(cv, c, hs, P, dict(st, turn=0.0))
    return {"head": c, "hs": hs}


# ================================================================= the office (world units)
CEIL = 380.0                 # ceiling line
WALL_FLOOR = 1460.0          # where the back wall meets the floor
WIN_Y = (560.0, 1200.0)      # the big windows
WINS = [(-540.0, -200.0), (-170.0, 170.0), (200.0, 540.0)]
SILL = 1200.0
DESK_TOP = 1330.0            # desk tops (front edge)
CLARA_X = 0.0
OWEN_X = 1850.0
TREE_X = 820.0
TABLE_X = 1120.0
PRINTER_X = -760.0
COFFEE_X = -1240.0
IT_X = (1360.0, 2460.0)      # the glass IT room
IT_DOOR = (1380.0, 1560.0)
SEAT_Y = 1100.0              # a seated face
SEAT_S = 0.5

TOD = {
    "dusk": dict(sky=["#1c2a5c", "#5a4a8a", "#e88a7a", "#f6c48a"], city="#2a2e52", amb=(1.0, 0.96, 0.92),
                 win_lit=0.55, wall="#ece4d8", glow=0.6),
    "night": dict(sky=["#060a1e", "#101a3c", "#1e2a54", "#2a3462"], city="#0e1430", amb=(0.86, 0.86, 0.98),
                  win_lit=0.7, wall="#d8d0c4", glow=1.0),
    "day": dict(sky=["#8ab4e0", "#b8d4ee", "#dce8f4", "#eef2f6"], city="#9aa8c0", amb=(1.0, 1.0, 1.0),
                win_lit=0.0, wall="#f2ece2", glow=0.0),
}


def snowfall(cv, rect, t, n=70, seed=0, a=0.85, size=1.0, wind=0.3):
    x0, y0, x1, y1 = rect
    for i in range(n):
        sp = 40 + 50 * hash01(seed, i, 1)
        y = y0 + ((hash01(seed, i, 2) * (y1 - y0) + t * sp) % (y1 - y0))
        x = x0 + ((hash01(seed, i, 3) * (x1 - x0) + 20 * math.sin(t * 0.8 + i) + t * sp * wind) % (x1 - x0))
        cv.drawCircle(x, y, (2.5 + 3.5 * hash01(seed, i, 4)) * size, fill("#ffffff", a * (0.5 + 0.5 * hash01(seed, i, 5))))


def city_view(cv, rect, tod, t, seed=0, snow=1.0):
    """the view out of the big windows: the snowy city, lights coming on"""
    T_ = TOD[tod]
    x0, y0, x1, y1 = rect
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#000", shader=lin((0, y0), (0, y1), T_["sky"])))
    if tod == "night":
        for i in range(30):
            cv.drawCircle(lerp(x0, x1, hash01(seed, i, 1)), lerp(y0, y0 + 0.4 * (y1 - y0), hash01(seed, i, 2)),
                          1.5 + hash01(seed, i, 3), fill("#ffffff", 0.6))
    for layer, (base, hmax, col, lit_) in enumerate(((y1 - 40, 300, shade(T_["city"], 1.35), 0.35),
                                                    (y1 + 10, 190, T_["city"], 1.0))):
        x = x0 - 200
        i = 0
        while x < x1 + 200:
            w = 70 + 120 * hash01(seed, layer, i, 1)
            h = 80 + hmax * hash01(seed, layer, i, 2) ** 1.3
            cv.drawRect(skia.Rect.MakeLTRB(x, base - h, x + w, y1 + 400), fill(col))
            cv.drawRect(skia.Rect.MakeLTRB(x - 2, base - h - 8, x + w + 2, base - h + 2), fill("#f4f8ff", 0.85 * snow))
            for r in range(int(h / 34)):
                for q in range(int(w / 26)):
                    if hash01(seed, layer, i, r, q) < T_["win_lit"] * 0.5:
                        cv.drawRect(skia.Rect.MakeXYWH(x + 8 + 26 * q, base - h + 16 + 34 * r, 10, 14),
                                    fill("#ffd88a", 0.75 * lit_))
            x += w + 10
            i += 1
    if snow > 0:
        snowfall(cv, rect, t, n=int(40 * (x1 - x0) / 340), seed=seed + 7, a=0.8 * snow)
    cv.restore()


def xmas_tree(cv, x, base, s, t=0.0, lights=1.0, star_glow=1.0, a=1.0):
    """the office tree: tiers of branches, lights, baubles, a gold star on top"""
    with Xf(cv, x, base, s=s):
        cv.drawPath(rrect(-50, -80, 100, 80, 6), fill("#a8443a", a))
        cv.drawRect(skia.Rect.MakeLTRB(-16, -130, 16, -70), fill("#5a3a22", a))
        tiers = [(-130, 250, 180), (-280, 210, 170), (-420, 165, 160), (-550, 115, 150), (-660, 70, 130)]
        for j, (y, w, h) in enumerate(tiers):
            p = skia.Path()
            p.moveTo(0, y - h)
            p.lineTo(w, y)
            for k in range(6):          # a scalloped hem
                xx = w - 2 * w * (k + 1) / 6
                p.quadTo(xx + w / 6, y + 24, xx, y)
            p.close()
            cv.drawPath(p, fill("#2a7a4a", a, shader=lin((-w, 0), (w, 0), ["#3a9a5a", "#2a7a4a", "#1a5a34"])))
            for k in range(8):
                xx = -w * 0.8 + 1.6 * w * k / 7
                cv.drawLine(xx * 0.3, y - h * 0.7, xx, y - 6, stroke("#1a5a34", 2, a=0.5 * a))
        for i in range(34):             # lights
            j = i % 5
            y, w, h = tiers[j]
            u = hash01(i, 101)
            yy = y - h * (0.15 + 0.7 * hash01(i, 102))
            ww = w * (1 - (y - yy) / h)
            xx = -ww * 0.85 + 1.7 * ww * u
            tw = 0.6 + 0.4 * math.sin(t * 2.6 + i * 1.7)
            col = ["#ffd86a", "#ff6a6a", "#7ac8ff", "#fff2c8"][i % 4]
            cv.drawCircle(xx, yy, 7, fill(col, a * (0.3 + 0.7 * lights * tw)))
            if lights > 0:
                cv.drawCircle(xx, yy, 22, fill(col, 0.3 * lights * tw * a, blur=8))
        for i in range(14):             # baubles
            j = i % 5
            y, w, h = tiers[j]
            yy = y - 20 - 30 * hash01(i, 111)
            xx = (-0.7 + 1.4 * hash01(i, 112)) * w * 0.9
            col = ["#c8343c", GOLD, "#e8e8f0", "#3a6ac8"][i % 4]
            cv.drawCircle(xx, yy, 15, fill(col, a))
            cv.drawCircle(xx - 5, yy - 5, 5, fill("#ffffff", 0.6 * a))
        star(cv, 0, -800, 56, GOLD, a=a, glow=star_glow, edge=GOLD_SH)


def fairy_line(cv, x0, x1, y, sag, t, n=16, a=1.0):
    p = skia.Path()
    p.moveTo(x0, y)
    p.quadTo((x0 + x1) / 2, y + 2 * sag, x1, y)
    cv.drawPath(p, stroke("#3a3430", 2.5, a=a))
    for i in range(n):
        u = (i + 0.5) / n
        xx = lerp(x0, x1, u)
        yy = y + 4 * sag * u * (1 - u) + 10
        tw = 0.7 + 0.3 * math.sin(t * 2.2 + i * 1.3)
        col = ["#ffe2a0", "#ff9a8a", "#a8d8ff", "#c8f0a8"][i % 4]
        cv.drawCircle(xx, yy, 7, fill(col, tw * a))
        cv.drawCircle(xx, yy, 24, fill(col, 0.3 * tw * a, blur=9))


def server_rack(cv, x, y0, y1, t, a=1.0):
    cv.drawRect(skia.Rect.MakeLTRB(x - 110, y0, x + 110, y1), fill("#1a1c22", a))
    n = int((y1 - y0 - 40) / 46)
    for r in range(n):
        yy = y0 + 20 + 46 * r
        cv.drawRect(skia.Rect.MakeLTRB(x - 96, yy, x + 96, yy + 38), fill("#2a2c34", a))
        for q in range(6):
            on = math.sin(t * (3 + hash01(r, q) * 7) + r * q) > 0.2
            col = "#5ae07a" if (r + q) % 3 else "#ffb03a"
            cv.drawCircle(x - 80 + 14 * q, yy + 19, 3.5, fill(col if on else "#2a3a2a", a))
            if on:
                cv.drawCircle(x - 80 + 14 * q, yy + 19, 9, fill(col, 0.35 * a, blur=4))
        cv.drawRect(skia.Rect.MakeLTRB(x + 10, yy + 12, x + 86, yy + 26), fill("#14161a", a))


def office_bg(cv, st, t):
    """the static part of the floor (world units, drawn through the camera)"""
    tod = st.get("tod", "dusk")
    T_ = TOD[tod]
    wall = T_["wall"]
    X0, X1 = -2400.0, 3400.0
    cv.drawRect(skia.Rect.MakeLTRB(X0, -400, X1, CEIL), fill("#f2eee8"))
    for k in range(-12, 18):          # ceiling tiles and light panels
        cv.drawLine(200 * k, -400, 200 * k, CEIL, stroke("#dedad2", 3))
        if k % 3 == 0:
            cv.drawPath(rrect(200 * k + 20, CEIL - 70, 160, 40, 6), fill("#fffef6"))
    cv.drawRect(skia.Rect.MakeLTRB(X0, CEIL, X1, WALL_FLOOR), fill(wall))
    cv.drawRect(skia.Rect.MakeLTRB(X0, CEIL, X1, CEIL + 16), fill("#fbf8f2"))
    cv.drawRect(skia.Rect.MakeLTRB(X0, WALL_FLOOR, X1, 3400), fill("#5e6880", shader=lin(
        (0, WALL_FLOOR), (0, 2600), ["#56607a", "#6e7890"])))
    for k in range(-30, 40):          # carpet tiles
        cv.drawLine(160 * k, WALL_FLOOR, 160 * k * 1.6, 3400, stroke("#525c74", 2, a=0.6))
    for yy in (1560, 1700, 1880, 2120, 2420):
        cv.drawLine(X0, yy, X1, yy, stroke("#525c74", 2, a=0.6))
    cv.drawRect(skia.Rect.MakeLTRB(X0, WALL_FLOOR - 26, X1, WALL_FLOOR), fill(shade(wall, 0.85)))
    # the kitchenette
    cv.drawRect(skia.Rect.MakeLTRB(-1640, 620, -1000, 900), fill("#d8c8b0"))
    for k in range(4):
        cv.drawRect(skia.Rect.MakeLTRB(-1630 + 158 * k, 630, -1484 + 158 * k, 890), stroke("#b8a890", 3))
    cv.drawRect(skia.Rect.MakeLTRB(-1640, 1170, -1000, WALL_FLOOR - 26), fill("#c8b8a0"))
    cv.drawRect(skia.Rect.MakeLTRB(-1650, 1150, -990, 1180), fill("#8a8e96"))
    cv.drawRect(skia.Rect.MakeLTRB(-1640, 900, -1000, 1150), fill("#e8eef0"))
    for k in range(10):
        cv.drawLine(-1640 + 64 * k, 900, -1640 + 64 * k, 1150, stroke("#d0d8dc", 2))
    with Xf(cv, COFFEE_X, 1150):         # the coffee machine
        cv.drawPath(rrect(-90, -230, 180, 230, 12), fill("#2a2c32"))
        cv.drawPath(rrect(-70, -200, 140, 60, 8), fill("#1a1c22"))
        cv.drawCircle(40, -170, 10, fill("#5ae07a"))
        cv.drawPath(rrect(-30, -110, 60, 70, 4), fill("#14161a"))
        cv.drawPath(rrect(-20, -60, 40, 56, 6), fill("#f2efe8"))
    for k, col in enumerate(("#c8343c", "#2a8a5a", "#f2c232")):
        name_mug(cv, -1460 + 70 * k, 1150, 0.22, name="", col=col)
    cv.drawPath(rrect(-1600, 700, 120, 150, 6), fill("#f6f2e8"))       # a fridge-door notice
    text(cv, "XMAS PARTY", -1540, 750, F_XBOLD, 20, "#c8343c")
    text(cv, "FRI 4PM", -1540, 790, F_BOLD, 20, "#2a2c32")
    star(cv, -1540, 820, 12, GOLD)
    # the printer
    printer(cv, PRINTER_X, WALL_FLOOR + 10, 0.55, t=t, printing=st.get("printing", 0.0), fixed=st.get("fixed", 1.0))
    # the windows
    for (x0, x1) in WINS:
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 16, WIN_Y[0] - 16, x1 + 16, WIN_Y[1] + 16), fill("#f6f4f0"))
        city_view(cv, (x0, WIN_Y[0], x1, WIN_Y[1]), tod, t, seed=int(x0) % 97, snow=st.get("snow", 1.0))
        cv.drawRect(skia.Rect.MakeLTRB(x0, WIN_Y[0], x1, WIN_Y[1]), fill("#cfe6ff", 0.08))
        cv.drawLine(x0, (WIN_Y[0] + WIN_Y[1]) / 2, x1, (WIN_Y[0] + WIN_Y[1]) / 2, stroke("#f6f4f0", 10))
        for q in range(3):
            cv.drawLine(x0 + 40 + 100 * q, WIN_Y[0] + 30, x0 + 140 + 100 * q, WIN_Y[0] + 200,
                        stroke("#ffffff", 10, a=0.08))
        cv.drawPath(ellipse((x0 + x1) / 2, WIN_Y[1] - 4, (x1 - x0) / 2, 14), fill("#ffffff", 0.7))   # snow on the ledge
    cv.drawRect(skia.Rect.MakeLTRB(WINS[0][0] - 40, SILL, WINS[-1][1] + 40, SILL + 26), fill("#fbf8f2"))
    cv.drawRect(skia.Rect.MakeLTRB(WINS[0][0] - 40, SILL + 26, WINS[-1][1] + 40, SILL + 34), fill("#d8d2c8"))
    fairy_line(cv, WINS[0][0] - 30, WINS[-1][1] + 30, WIN_Y[0] - 40, 30, t, n=26)
    # her dead plants on the sill
    for i, px in enumerate(st.get("dead", (-430, -330, 350))):
        dead_plant(cv, px, SILL, 0.34, seed=i)
    # the air vent right above her desk, and the cold coming out of it
    cv.drawPath(rrect(CLARA_X - 130, CEIL + 24, 260, 56, 6), fill("#e4e2de"))
    for k in range(9):
        cv.drawLine(CLARA_X - 110 + 27.5 * k, CEIL + 34, CLARA_X - 110 + 27.5 * k, CEIL + 70, stroke("#9a9890", 5))
    vent = st.get("vent", 0.0)
    if vent > 0:
        for i in range(14):
            u = (t * 0.5 + hash01(i, 121)) % 1.0
            x = CLARA_X - 100 + 200 * hash01(i, 122) + 40 * math.sin(t * 2 + i) * u
            y = CEIL + 90 + 640 * u
            p = skia.Path()
            p.moveTo(x, y)
            p.cubicTo(x + 30, y + 40, x - 30, y + 80, x, y + 120)
            cv.drawPath(p, stroke("#bfe2ff", 6, a=0.55 * vent * math.sin(math.pi * u), blur=2))
            if i % 3 == 0:
                star4_ = B.star_path(x + 10, y + 60, 8, rot=t * 40, inner=0.3)
                cv.drawPath(star4_, fill("#e8f6ff", 0.7 * vent * math.sin(math.pi * u)))
    # the tree and the party table
    xmas_tree(cv, TREE_X, WALL_FLOOR + 110, 0.9, t=t, lights=st.get("tree_lights", 1.0))
    for k, (gx, col) in enumerate(((-150, 1), (120, 3), (10, 4))):
        c_, r_ = GIFT_COLS[col]
        gift_box(cv, TREE_X + gx, WALL_FLOOR + 130 + 10 * k, 0.4, c_, r_, tag=False)
    # the IT room, behind its glass
    x0, x1 = IT_X
    cv.drawRect(skia.Rect.MakeLTRB(x0, CEIL, x1, WALL_FLOOR), fill("#c8d0dc"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, WALL_FLOOR - 26, x1, WALL_FLOOR), fill("#a8b0bc"))
    server_rack(cv, x1 - 170, 640, WALL_FLOOR, t)
    with Xf(cv, x0 + 330, 720):            # a poster
        cv.drawPath(rrect(-110, -130, 220, 260, 6), fill("#1a2a4a"))
        text(cv, "HAVE YOU", 0, -70, F_XBOLD, 30, "#ffffff")
        text(cv, "TRIED", 0, -30, F_XBOLD, 30, "#ffffff")
        text(cv, "TURNING IT", 0, 10, F_XBOLD, 30, "#ffffff")
        text(cv, "OFF AND ON?", 0, 50, F_XBOLD, 28, "#5ae07a")
        cv.drawCircle(0, 96, 20, stroke("#5ae07a", 5))
        cv.drawLine(0, 72, 0, 94, stroke("#5ae07a", 5))
    for k in range(6):                     # cables along the wall
        p = skia.Path()
        p.moveTo(x1 - 260, 700 + 20 * k)
        p.cubicTo(x1 - 400, 900 + 40 * k, x0 + 700, 1300, x0 + 560, WALL_FLOOR - 30)
        cv.drawPath(p, stroke(["#2a6ac8", "#f2c232", "#c8343c", "#2a2c32", "#5ae07a", "#e8e8e8"][k], 5, a=0.8))


def desk(cv, x, w=600, top=DESK_TOP, col="#e8dcc8", a=1.0):
    """a desk seen from the front: its top and its modesty panel"""
    cv.drawPath(poly([(x - w / 2 + 20, top - 24), (x + w / 2 - 20, top - 24), (x + w / 2, top), (x - w / 2, top)]),
                fill(shade(col, 1.06), a))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, top, x + w / 2, top + 22), fill(shade(col, 0.82), a))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2 + 30, top + 22, x + w / 2 - 30, top + 260), fill(shade(col, 0.7), a))
    for sd in (-1, 1):
        cv.drawRect(skia.Rect.MakeLTRB(x + sd * (w / 2 - 30) - 14, top + 22, x + sd * (w / 2 - 30) + 14, top + 280),
                    fill("#8a8e96", a))


def chair_back(cv, x, y, s, col="#2a2c34"):
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-170, -60, 340, 420, 60), fill(col))
        cv.drawPath(rrect(-150, -40, 300, 380, 50), fill(shade(col, 1.25)))


def clara_desk_items(cv, st, t):
    """what sits on her desk (in front of her): the lamp, the monitor, the keyboard, the gifts so far"""
    x = CLARA_X
    have = st.get("gifts", ())
    desk_lamp(cv, x - 240, DESK_TOP - 14, 0.62, on=st.get("lamp", 1.0))
    if "vinyl" in have:
        vinyl(cv, x + 278, DESK_TOP - 120, 0.26, rot=8)
    monitor(cv, x + 180, DESK_TOP - 10, 0.55, back=True, glow=0.3)
    cv.drawPath(rrect(x - 110, DESK_TOP - 30, 220, 18, 4), fill("#2a2c32"))
    if "cactus" in have:
        cactus(cv, x - 130, DESK_TOP - 12, 0.36, t=t)
    if "globe" in have:
        snow_globe(cv, x + 74, DESK_TOP - 12, 0.2, t=t, lamp=1.0)
    if "mug" in have:
        name_mug(cv, x + 160, DESK_TOP - 8, 0.22, steam=0.6, t=t)
    if "gloves" in have:
        knit_gloves(cv, x - 40, DESK_TOP - 20, 0.2, rot=-6)
    for g in st.get("desk_extra", ()):
        g(cv, t)


def it_desk_items(cv, st, t):
    x = OWEN_X
    for sd in (-1, 1):
        monitor(cv, x + sd * 210, DESK_TOP - 10, 0.56, back=True, glow=1.0)
    mug_404(cv, x - 60, DESK_TOP - 12, 0.3)
    cv.drawPath(rrect(x - 110, DESK_TOP - 30, 220, 18, 4), fill("#2a2c32"))
    if st.get("star_jar", True):            # a jar of little gold star stickers
        with Xf(cv, x + 90, DESK_TOP - 12, s=0.5):
            cv.drawPath(rrect(-40, -110, 80, 110, 14), fill("#e8f2ff", 0.6))
            for i in range(12):
                star(cv, -24 + 48 * hash01(i, 131), -90 + 80 * hash01(i, 132), 10, GOLD, rot=60 * hash01(i, 133))
            cv.drawPath(rrect(-44, -126, 88, 22, 6), fill(GOLD_SH))


def it_glass(cv, st, t):
    """the glass front of the IT room: tint, reflections, the frosted band, the door"""
    x0, x1 = IT_X
    cv.drawRect(skia.Rect.MakeLTRB(x0, CEIL, x1, WALL_FLOOR + 60), fill("#cfe6ff", 0.16))
    for k in range(6):
        xx = x0 + 120 + 180 * k
        cv.drawPath(poly([(xx, CEIL), (xx + 60, CEIL), (xx - 260, WALL_FLOOR), (xx - 320, WALL_FLOOR)]),
                    fill("#ffffff", 0.07))
    cv.drawRect(skia.Rect.MakeLTRB(x0, 980, x1, 1050), fill("#f4f8fc", 0.75))
    for k in range(int((x1 - x0) / 400)):
        text(cv, "IT · HELP DESK", x0 + 330 + 400 * k, 1028, F_BOLD, 30, "#4a5a72", a=0.9)
    for xx in (x0, IT_DOOR[1], x1):
        cv.drawRect(skia.Rect.MakeLTRB(xx - 9, CEIL, xx + 9, WALL_FLOOR + 60), fill("#9aa2ae"))
    cv.drawRect(skia.Rect.MakeLTRB(IT_DOOR[1] - 40, 1120, IT_DOOR[1] - 26, 1260), fill("#c8ccd2"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, WALL_FLOOR + 50, x1, WALL_FLOOR + 66), fill("#9aa2ae"))
    with Xf(cv, (IT_DOOR[0] + IT_DOOR[1]) / 2, 840, rot=-3):
        cv.drawPath(rrect(-60, -40, 120, 80, 4), fill("#fbe87a"))
        text(cv, "knock", 0, -4, HAND_OWEN, 26, INK)
        text(cv, "anytime :)", 0, 26, HAND_OWEN, 24, INK)


def party_table(cv, st, t):
    x = TABLE_X
    cv.drawPath(poly([(x - 260, DESK_TOP - 20), (x + 260, DESK_TOP - 20), (x + 280, DESK_TOP + 6),
                      (x - 280, DESK_TOP + 6)]), fill("#f6f2ea"))
    cv.drawPath(poly([(x - 280, DESK_TOP + 6), (x + 280, DESK_TOP + 6), (x + 290, DESK_TOP + 250),
                      (x - 290, DESK_TOP + 250)]), fill("#c8343c", shader=lin((0, DESK_TOP), (0, DESK_TOP + 250),
                                                                               ["#d8404a", "#a82830"])))
    for k in range(9):
        cv.drawLine(x - 260 + 65 * k, DESK_TOP + 20, x - 270 + 67 * k, DESK_TOP + 246, stroke("#9a2028", 3, a=0.5))
    if st.get("hat_on_table", True):
        santa_hat(cv, x - 60, DESK_TOP - 70, 0.5, t=t)
    for k in range(5):                      # a plate of star cookies
        star(cv, x + 120 + 26 * (k % 3), DESK_TOP - 34 - 14 * (k // 3), 16, "#e8b86a", rot=20 * k)
    cv.drawPath(ellipse(x + 140, DESK_TOP - 24, 80, 14), stroke("#d8d2c8", 4))


def render_office(Rr, st, t):
    """the open-plan floor from the front.  st: cam, tod, people [dict: who,
    x, y (face) or fy (feet), s, z (depth order), inside (behind the IT
    glass), seated, + person keys], gifts (on her desk), lamp, vent,
    hat_on_table, fg [fn(cv, t)] drawn last in world space"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    tod = st.get("tod", "dusk")
    T_ = TOD[tod]
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        office_bg(cv, st, t)
    bg = to_bgr_float(s1)

    def draw_person(c2, p):
        q = dict(p, t=t + p.get("t_off", 0.0))
        s_ = q.get("s", SEAT_S)
        if q.get("seated"):
            q.setdefault("bot", 440)
            y = q.get("y", SEAT_Y)
        else:
            q.setdefault("legs", True)
            y = q.get("y", WN.feet_to_face(q.get("fy", 1700), s_, q.get("pose", "stand")))
        person(c2, q["x"], y, s_, q)

    def draw(c2):
        with cam.layer(c2, 1.0):
            people = list(st.get("people", ()))
            inside = [p for p in people if p.get("inside")]
            outside_ = [p for p in people if not p.get("inside")]
            for p in inside:
                if p.get("seated"):
                    chair_back(c2, p["x"], p.get("y", SEAT_Y) + 120, 0.5)
                draw_person(c2, p)
            desk(c2, OWEN_X, w=640, col="#d8dce2")
            it_desk_items(c2, st, t)
            it_glass(c2, st, t)
            party_table(c2, st, t)
            layers = [(p.get("z", 1700 if not p.get("seated") else 1590), 0, p) for p in outside_]
            layers.append((1600, 1, "clara_desk"))
            for z, _, p in sorted(layers, key=lambda q: (q[0], q[1])):
                if p == "clara_desk":
                    desk(c2, CLARA_X, w=640)
                    clara_desk_items(c2, st, t)
                    continue
                if p.get("seated"):
                    chair_back(c2, p["x"], p.get("y", SEAT_Y) + 120, 0.5)
                draw_person(c2, p)
            for fn in st.get("fg", ()):
                fn(c2, t)
    key_at = cam.to_screen(1.0, CLARA_X - 120, 1050)
    img = over_premul(bg, R._people_layer(draw, T_["amb"], 0.18 * st.get("lamp", 1.0), key_at=key_at, key="#ffd89a"))
    return K._finish_b(img, dict(st, keep_blue=False), t, cam)


# ================================================================= close-up inserts
BOKEH = {
    "warm": (["#2a2030", "#3a2a2a"], ["#ffcf86", "#ffe9b0", "#ff9a7a", "#9ac8ff", "#c8f0a8"]),
    "cool": (["#141c34", "#202a48"], ["#9ac8ff", "#cfe6ff", "#ffcf86", "#7a9ad8"]),
    "it": (["#0c1426", "#142036"], ["#5ab0ff", "#5ae07a", "#9ad0ff", "#ffb03a"]),
    "night": (["#060a18", "#10162a"], ["#ffd27a", "#9ac8ff", "#ff9a8a"]),
}


def bokeh_bg(cv, kind, t, seed=0, a=1.0):
    dark, cols = BOKEH[kind]
    cv.drawRect(skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), fill("#000", shader=lin((0, 0), (0, H), dark)))
    for i in range(34):
        x = -100 + 1280 * hash01(seed, i, 1) + 14 * math.sin(t * 0.3 + i)
        y = -100 + 1500 * hash01(seed, i, 2)
        r = 30 + 80 * hash01(seed, i, 3)
        tw = 0.6 + 0.4 * math.sin(t * (0.8 + hash01(seed, i, 4)) + i)
        cv.drawCircle(x, y, r, fill(cols[i % len(cols)], 0.22 * tw * a, blur=r * 0.25))


def table_top(cv, y, col="#e8dcc8", x0=-2000, x1=3000):
    cv.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + 3000), fill(col, shader=lin((0, y), (0, y + 1400),
                                                                              [shade(col, 0.92), col, shade(col, 1.06)])))
    for k in range(14):
        yy = y + 40 + 90 * k + 30 * hash01(k, 141)
        cv.drawLine(x0, yy, x1, yy + 10 * math.sin(k), stroke(shade(col, 0.9), 2, a=0.4))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + 10), fill("#ffffff", 0.25))


def arm_in(cv, x, y, s, rot, who="clara", open_k=0.5, flip=False, length=900, outfit=None, a=1.0):
    """a forearm coming into frame along -rot to the wrist at (x, y), then the hand"""
    P = pal(who, outfit)
    ang = math.radians(rot)
    bx, by_ = x - math.sin(ang) * length * s, y + math.cos(ang) * length * s
    p = skia.Path()
    p.moveTo(bx, by_)
    p.lineTo(x - math.sin(ang) * 30 * s, y + math.cos(ang) * 30 * s)
    cv.drawPath(p, stroke(P["sleeve_sh"], 110 * s, a=a, cap="round"))
    cv.drawPath(p, stroke(P["sleeve"], 96 * s, a=a, cap="round"))
    PP.hand(cv, x, y, s * 2.0, rot, P, open_k=open_k, flip=flip, age=CAST[who].get("age", 0.0))


def render_table(Rr, st, t):
    """a close-up insert: a bokeh of the office lights behind, optionally a desk
    top (st table: its edge, in world units), st items [fn(cv, t)] drawn
    through cam, then hands [dict: who, x, y, rot, s, open_k, flip]"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    bokeh_bg(cv, st.get("bg", "warm"), t, seed=st.get("seed", 0))
    with cam.layer(cv, 1.0), lit(cv, st.get("amb", (1.0, 1.0, 1.0)), st.get("key", "#ffe2b0"), st.get("key_k", 0.2),
                                 st.get("key_at", (300, 300)), 1600):
        if st.get("table") is not None:
            table_top(cv, st["table"], st.get("table_col", "#e8dcc8"))
        for item in st.get("items", ()):
            item(cv, t)
        for hd in st.get("hands", ()):
            arm_in(cv, hd["x"], hd["y"], hd.get("s", 1.0), hd.get("rot", 0.0), hd.get("who", "clara"),
                   hd.get("open_k", 0.5), hd.get("flip", False), outfit=hd.get("outfit"))
        for fn in st.get("fg", ()):
            fn(cv, t)
    img = to_bgr_float(s1)
    if st.get("blur", 0) > 0.5:
        img = cv2.GaussianBlur(img, (0, 0), st["blur"])
    return R._finish(img, st, t, cam)


def ticket_screen(cv, rect, t, hl=1.0, n_clara=7):
    """his help-desk queue: her tickets, again and again"""
    x0, y0, x1, y1 = rect.left(), rect.top(), rect.right(), rect.bottom()
    cv.drawRect(rect, fill("#f2f4f8"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 56), fill("#2a3a5a"))
    text(cv, "HELP DESK · MY TICKETS", x0 + 24, y0 + 38, F_BOLD, 24, "#ffffff", align="left")
    rows = [("#4471", "Clara · 3F", "Computer frozen again"), ("#4502", "Clara · 3F", "Printer?? (not mine)"),
            ("#4519", "Clara · 3F", "Monitor flickers"), ("#4533", "Clara · 3F", "Can't log in (sorry!)"),
            ("#4560", "Clara · 3F", "Mouse is cold. Is that IT?"), ("#4588", "Clara · 3F", "Computer frozen again")]
    for i, (num, who, what) in enumerate(rows[:n_clara]):
        yy = y0 + 74 + 62 * i
        if yy + 50 > y1:
            break
        cv.drawRect(skia.Rect.MakeLTRB(x0 + 12, yy, x1 - 12, yy + 52), fill("#ffffff"))
        cv.drawRect(skia.Rect.MakeLTRB(x0 + 12, yy, x0 + 20, yy + 52), fill("#e8a23a" if i % 2 else "#2a6ac8"))
        text(cv, num, x0 + 34, yy + 34, MONO, 20, "#6a7488", align="left")
        text(cv, who, x0 + 130, yy + 34, F_BOLD, 22, "#c8343c" if hl > 0.5 else "#1a1c22", align="left")
        text(cv, what, x0 + 280, yy + 34, UI, 21, "#2a2c32", align="left")
        star(cv, x1 - 40, yy + 26, 10, GOLD, a=hl)


def monitor_notes(cv, x, y, s, t=0.0, notes_k=(1, 1, 1, 1), hl=1.0, title_k=1.0):
    """his monitor, front on: the ticket queue, and round the bezel his sticky
    notes about her -- a list of gift ideas"""
    with Xf(cv, x, y, s=s):
        monitor(cv, 0, 0, 1.0, screen=lambda c2, r, tt: ticket_screen(c2, r, tt, hl=hl), t=t, w=880, h=560)
        star(cv, 400, -170, 14, GOLD, edge=GOLD_SH)
        sticky(cv, -40, -790, 1.3, "GIFT IDEAS", rot=-2, col="#ffd4e0", size=34, k=title_k)
        if title_k > 0.3:
            doodle_star(cv, 76, -790, 18, k=clamp(title_k * 2 - 1), ink="#c88a1a", w=4)
        notes = [(-330, -600, -6, "kills every\nplant", "🌵", "#fbe87a"),
                 (330, -610, 5, "always\ncold :(", "🧤", "#b8f0d0"),
                 (-330, -330, 4, "Clara.\nWITH a C", "☕", "#bfe0ff"),
                 (330, -340, -4, "hums the\nsame song", "🎵", "#ffd8a8")]
        for i, (nx, ny, rot, txt, em, col) in enumerate(notes):
            kk = notes_k[i] if i < len(notes_k) else 0.0
            sticky(cv, nx, ny, 1.25, txt, rot=rot, col=col, size=30, k=kk, emoji=em)


def drawer(cv, x, y, s, open_k=1.0, t=0.0, gift=True, glow=0.0):
    """his desk drawer, pulled open: cables, a stapler -- and a present, wrapped
    and tagged YEAR 6"""
    u = ease_out(clamp(open_k))
    with Xf(cv, x, y, s=s):
        cv.drawRect(skia.Rect.MakeLTRB(-520, -420, 520, -300), fill("#c8ccd2"))
        dy = 260 * u
        with Xf(cv, 0, dy):
            cv.drawPath(poly([(-460, -380), (460, -380), (500, 0), (-500, 0)]), fill("#3a3e46"))
            cv.drawPath(poly([(-430, -360), (430, -360), (466, -20), (-466, -20)]), fill("#22252c"))
            for k in range(3):          # a coil of cable
                cv.drawPath(ellipse(-300, -170, 90 - 14 * k, 50 - 8 * k), stroke("#2a6ac8", 8))
            cv.drawPath(rrect(240, -170, 150, 50, 10), fill("#c8343c"))
            if gift:
                if glow > 0:
                    cv.drawCircle(0, -200, 260, fill(GOLD_HI, 0.35 * glow, blur=60))
                col, rib = GIFT_COLS[6]
                gift_box(cv, 0, -60, 1.05, col, rib, tag=True, t=t, tag_text="year 6", shadow=False)
            cv.drawRect(skia.Rect.MakeLTRB(-520, 0, 520, 140), fill("#d8dce2"))
            cv.drawPath(rrect(-120, 50, 240, 34, 17), fill("#9aa0a8"))


# ================================================================= outside, at night
def render_ext(Rr, st, t):
    """the office block at night in the snow; on the third floor her desk lamp
    and the IT room still lit.  st: cam, lamp, it (0..1), sil (two figures in
    her window), snow"""
    t = st.get("tw", t)
    import toon_world as WD
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#000", shader=lin((0, 0), (0, H),
                                                                        ["#05081a", "#0e1838", "#24305c"])))
    for i in range(80):
        cv.drawCircle(W * hash01(i, 151), 900 * hash01(i, 152), 1 + 1.5 * hash01(i, 153),
                      fill("#ffffff", 0.3 + 0.5 * hash01(i, 154)))
    with cam.layer(cv, 0.4):
        x = -900
        i = 0
        while x < 2000:
            w = 140 + 160 * hash01(i, 161)
            h = 500 + 700 * hash01(i, 162)
            cv.drawRect(skia.Rect.MakeLTRB(x, 1500 - h, x + w, 2400), fill("#141c3a"))
            cv.drawRect(skia.Rect.MakeLTRB(x - 4, 1490 - h, x + w + 4, 1504 - h), fill("#dfe8f6", 0.7))
            for r in range(int(h / 60)):
                for q in range(int(w / 44)):
                    if hash01(i, r, q, 9) < 0.2:
                        cv.drawRect(skia.Rect.MakeXYWH(x + 12 + 44 * q, 1530 - h + 60 * r, 18, 26),
                                    fill("#ffd88a", 0.5))
            x += w + 30
            i += 1
    with cam.layer(cv, 1.0):
        # the block: five floors
        bx0, bx1, top, ground = 60.0, 1020.0, 300.0, 1560.0
        cv.drawRect(skia.Rect.MakeLTRB(bx0, top, bx1, ground), fill("#c8b8a0", shader=lin(
            (bx0, 0), (bx1, 0), ["#b8a890", "#d4c4ac", "#a89880"])))
        cv.drawRect(skia.Rect.MakeLTRB(bx0 - 20, top - 30, bx1 + 20, top), fill("#f2f6fc"))
        fl_h = (ground - top - 160) / 5
        for fl in range(5):
            y0 = top + 30 + fl_h * fl
            for q in range(4):
                X0 = bx0 + 50 + 232 * q
                r_ = skia.Rect.MakeLTRB(X0, y0, X0 + 170, y0 + fl_h - 60)
                cv.drawRect(r_, fill("#1a2240"))
                lit_, col = 0.0, "#ffd27a"
                if fl == 2 and q == 1:
                    lit_ = st.get("lamp", 1.0)
                if fl == 2 and q == 2:
                    lit_, col = st.get("it", 0.0), "#8ad0ff"
                if lit_ > 0:
                    cv.drawRect(r_, fill(col, 0.85 * lit_))
                    cv.drawCircle(X0 + 85, y0 + (fl_h - 60) / 2, 160, fill(col, 0.3 * lit_, blur=50))
                    if col == "#ffd27a":     # her desk: the lamp on, the monitor, the cactus
                        wb = y0 + fl_h - 60
                        ink_ = fill("#3a2a28", 0.85 * lit_)
                        cv.drawRect(skia.Rect.MakeLTRB(X0 + 6, wb - 46, X0 + 164, wb - 38), ink_)
                        cv.drawPath(rrect(X0 + 92, wb - 112, 58, 42, 4), ink_)
                        cv.drawRect(skia.Rect.MakeLTRB(X0 + 117, wb - 72, X0 + 125, wb - 46), ink_)
                        ap = skia.Path()
                        ap.moveTo(X0 + 30, wb - 46)
                        ap.lineTo(X0 + 44, wb - 96)
                        ap.lineTo(X0 + 66, wb - 118)
                        cv.drawPath(ap, stroke("#3a2a28", 5, a=0.85 * lit_))
                        cv.drawPath(poly([(X0 + 56, wb - 128), (X0 + 84, wb - 112), (X0 + 74, wb - 96),
                                          (X0 + 50, wb - 108)]), ink_)
                        cv.drawCircle(X0 + 74, wb - 96, 30, fill("#fff6c0", 0.9 * lit_, blur=12))
                        cv.drawPath(rrect(X0 + 14, wb - 62, 12, 16, 3), ink_)
                if st.get("sil", 0.0) > 0 and fl == 2 and q == 1:
                    a_ = st["sil"]
                    for k, hx in enumerate((X0 + 62, X0 + 108)):
                        cv.drawCircle(hx, y0 + 96 + 6 * k, 18, fill("#2a2030", a_))
                        cv.drawPath(rrect(hx - 24, y0 + 114 + 6 * k, 48, 80, 18), fill("#2a2030", a_))
                    cv.drawPath(B.star_path(X0 + 85, y0 + 70, 12), fill(GOLD, a_))
                cv.drawRect(r_, stroke("#f2ece2", 8))
                cv.drawLine(X0 + 85, y0, X0 + 85, y0 + fl_h - 60, stroke("#f2ece2", 6))
                cv.drawRect(skia.Rect.MakeLTRB(X0 - 8, y0 + fl_h - 64, X0 + 178, y0 + fl_h - 50), fill("#f4f8ff"))
        # the entrance: a wreath, a lit tree, the name
        cv.drawRect(skia.Rect.MakeLTRB(400, ground - 220, 680, ground), fill("#ffe2a0"))
        cv.drawRect(skia.Rect.MakeLTRB(400, ground - 220, 680, ground), stroke("#5a4a3a", 10))
        cv.drawLine(540, ground - 220, 540, ground, stroke("#5a4a3a", 6))
        cv.drawRect(skia.Rect.MakeLTRB(330, ground - 290, 750, ground - 230), fill("#2a3048"))
        text(cv, "NORTHWIND & CO.", 540, ground - 248, F_XBOLD, 34, "#f2ece2")
        cv.drawCircle(540, ground - 330, 40, stroke("#2a7a3a", 18))
        cv.drawCircle(540, ground - 296, 8, fill("#c8343c"))
        xmas_tree(cv, 240, ground + 30, 0.42, t=t, star_glow=0.8)
        xmas_tree(cv, 860, ground + 30, 0.36, t=t + 1, star_glow=0.6)
        cv.drawRect(skia.Rect.MakeLTRB(-600, ground, 1700, 2600), fill("#dfe8f6", shader=lin(
            (0, ground), (0, 2200), ["#eef4fc", "#b8c4dc"])))
        for i in range(12):
            cv.drawPath(ellipse(-300 + 160 * i, ground + 6, 120, 20), fill("#ffffff", 0.8))
        for sx in (-80, 1160):           # street lamps
            cv.drawRect(skia.Rect.MakeLTRB(sx - 8, ground - 560, sx + 8, ground + 60), fill("#2a2c34"))
            cv.drawCircle(sx, ground - 570, 26, fill("#ffe2a0"))
            cv.drawCircle(sx, ground - 570, 160, fill("#ffe2a0", 0.25, blur=60))
        fairy_line(cv, bx0, bx1, top + 10, 24, t, n=30)
    if st.get("snow", 1.0) > 0:
        snowfall(cv, (0, 0, W, H), t, n=140, seed=5, a=0.9, size=1.4)
    img = to_bgr_float(s1)
    return R._finish(img, st, t, cam)


# ================================================================= little effects
def sparkle_burst(cv, x, y, r, k, n=10, col=GOLD_HI, seed=0, a=1.0):
    """stars flying out of a point (a reveal); k 0..1"""
    if k <= 0 or k >= 1:
        return
    for i in range(n):
        ang = 2 * math.pi * (i + 0.3 * hash01(seed, i)) / n
        d = r * (0.18 + 0.82 * ease_out(k)) * (0.7 + 0.5 * hash01(seed, i, 2))
        rr = r * 0.07 * (1 - k) * min(1.0, k / 0.12) * (0.8 + 0.6 * hash01(seed, i, 3))
        star(cv, x + d * math.cos(ang), y + d * math.sin(ang), max(1.0, rr), col, a=a * (1 - k) ** 0.5,
             rot=360 * k * (1 if i % 2 else -1))


def owen_icon(cv, x, y, r, a=1.0):
    """a tiny round Owen (curls, freckles, a smile), for the tracker"""
    P = OWEN
    cv.drawCircle(x, y, r * 1.12, fill("#ffffff", a))
    cv.drawCircle(x, y + r * 0.12, r * 0.74, fill(P["skin"], a))
    for i in range(9):
        ang = math.radians(200 + 140 * i / 8)
        cv.drawCircle(x + r * 0.72 * math.cos(ang), y - r * 0.05 + r * 0.66 * math.sin(ang), r * 0.26,
                      fill(P["hair"], a))
    for sd in (-1, 1):
        cv.drawCircle(x + sd * r * 0.26, y + r * 0.14, r * 0.09, fill("#2a1a10", a))
        cv.drawCircle(x + sd * r * 0.36, y + r * 0.34, r * 0.12, fill(P["blush"], 0.6 * a))
    sm = skia.Path()
    sm.moveTo(x - r * 0.2, y + r * 0.42)
    sm.quadTo(x, y + r * 0.58, x + r * 0.2, y + r * 0.42)
    cv.drawPath(sm, stroke("#5a2a22", max(1.0, r * 0.08), a=a))


def mug_c_spot(x, y, s, name="CLARA"):
    """where the first letter of the name on name_mug(x, y, s) sits: (cx, cy, r)"""
    size = 46 if len(name) <= 5 else 38
    f = R._font(F_XBOLD, size)
    w = f.measureText(name)
    wc = f.measureText(name[0])
    return x + s * (-w / 2 + wc / 2), y + s * (-82 - size * 0.36), s * size * 0.62
