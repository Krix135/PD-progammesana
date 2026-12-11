"""Sets, characters and props for "The Rival" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of The Umbrella Girl, The
Paper Planes, The First Date, The Lost Ring, The Snow Heart, The Last Bus and
The Night Shift Notes (it reuses their renderer, faces and hands).  New here:

  people   Iris (the narrator: auburn hair in a high ponytail with a red
           scrunchie, a red jumper over a white collar) and Leo (chestnut hair
           in a swept-up quiff, a white shirt, a navy sweater vest and a loose
           tie); both also in graduation gowns and caps (her with the gold
           valedictorian stole and medal).  From the waist up, front and back,
           and full length.  Classmates with their own colours.
  vs       render_vs()       the hook: a split screen, red | blue, with
                             lightning down the seam, VS, the two of them
                             arms crossed, their name plates
  card     render_card()     a single "fighter card": one of them close on a
                             red or blue ground with speed lines (a rank
                             badge that flips #1 / #2, a rage glow)
  class    render_class()    the classroom: the chalkboard wall (students'
                             backs) or the back wall (students' faces), rows
                             of desks; the exam hall is the same room
  library  render_library()  the school library at night: bookshelves, a
                             tall window with the moon, long tables with
                             green lamps (theirs is broken, with a tag)
  stage    render_stage()   graduation: the stage, the podium, the banner,
                             the spotlight; the crowd of caps and gowns;
                             the caps thrown in the air
  inserts  test papers with red scores, sticky notes ("Lucky."), the pop
           quiz, the science fair boards and the ribbon, the results sheet,
           his note (written as it's read), the speech card, the lamp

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
for sub in ("umbrella-girl", "paper-planes", "first-date", "lost-ring", "snow-heart", "last-bus",
            os.path.join("night-shift")):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_bus as B  # noqa: E402
import toon_cafe as CF  # noqa: E402
import toon_chars as C  # noqa: E402
import toon_date as D  # noqa: E402
import toon_night as N  # noqa: E402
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
RED, RED_SH, RED_HI = "#d6333f", "#a01f2c", "#ee5a62"
BLUE, BLUE_SH, BLUE_HI = "#2f5fae", "#1d3f7c", "#4f82d0"
GOLD, GOLD_SH, GOLD_HI = "#e8b53a", "#b8861c", "#f8d878"
GOWN, GOWN_SH, GOWN_HI = "#1e2b4e", "#121b34", "#2f4170"

# ================================================================= people
IRIS = dict(C.MAYA, skin="#f3cdb2", skin_sh="#daa588", skin_dk="#bf8769", blush="#ef8f8c",
            hair="#7a3220", hair_hi="#b0583a", hair_sh="#45180e", brow="#5a2418", lash="#2a120c",
            iris_top="#2c4a2a", iris_bot="#6f9a4c", lips="#cf5f62", mouth="#5a2228",
            jumper=RED, jumper_sh=RED_SH, jumper_hi=RED_HI, shirt="#f7f5f0", shirt_sh="#d9d5cc",
            coat=RED, coat_sh=RED_SH, coat_hi=RED_HI,                 # her sleeves, for toon_bus's arms
            pants="#33333d", pants_sh="#22222a", shoes="#26262c", shoes_sh="#101014",
            tie_col="#d6333f", scrunchie="#e0283a")
LEO = dict(C.BOY, skin="#ecc4a4", skin_sh="#cd9d7e", skin_dk="#b07f62", blush="#e2988c",
           hair="#6e4528", hair_hi="#a8774c", hair_sh="#3c2414", brow="#4a2e1a", lash="#24160e",
           iris_top="#1d3554", iris_bot="#5a8ac0", lips="#b8786a", mouth="#4a2622",
           shirt="#f4f5f8", shirt_sh="#d3d6de", vest=BLUE, vest_sh=BLUE_SH, vest_hi=BLUE_HI,
           uni="#f4f5f8", uni_sh="#d3d6de", uni_hi="#ffffff",          # his sleeves (white shirt)
           tie_col="#e8b53a", pants="#2c3448", pants_sh="#1c2232", shoes="#eceef2", shoes_sh="#b8bcc6")
PALS = {"iris": IRIS, "leo": LEO}

# classmates: skin, hair, top
EXTRA_SKIN = [("#f3cdb2", "#daa588"), ("#d9a27c", "#b9805c"), ("#a8714e", "#87553a"), ("#ecc6a8", "#cf9f80"),
              ("#7e5038", "#623a26"), ("#f0c9a8", "#d3a084")]
EXTRA_HAIR = [("#1a1414", "#3c3030", "#0c0808"), ("#d9b26a", "#f0d090", "#a88040"), ("#3a2418", "#6a4a34", "#1e120a"),
              ("#5a3a22", "#8a6040", "#30200e"), ("#101012", "#34343a", "#000000"), ("#8a4a2a", "#b87050", "#52281a")]
EXTRA_TOP = [("#3f8a5a", "#2c6a42"), ("#8a8f99", "#6a6f78"), ("#d9a12b", "#ad7b18"), ("#6a4a8a", "#4c3268"),
             ("#2f6f8a", "#1e5168"), ("#b85a3a", "#8c3e24"), ("#4a4f5a", "#33373f")]


def pal(who, over=None, seed=0):
    if who == "extra":
        sk = EXTRA_SKIN[seed % len(EXTRA_SKIN)]
        hr = EXTRA_HAIR[(seed * 3 + 1) % len(EXTRA_HAIR)]
        tp = EXTRA_TOP[(seed * 5 + 2) % len(EXTRA_TOP)]
        base = dict(LEO if seed % 2 else IRIS)
        base.update(skin=sk[0], skin_sh=sk[1], skin_dk=shade(sk[1], 0.88), hair=hr[0], hair_hi=hr[1], hair_sh=hr[2],
                    brow=shade(hr[0], 0.8), jumper=tp[0], jumper_sh=tp[1], jumper_hi=shade(tp[0], 1.15),
                    vest=tp[0], vest_sh=tp[1], vest_hi=shade(tp[0], 1.15), coat=tp[0], coat_sh=tp[1],
                    iris_top="#24160e", iris_bot="#6a4a30",
                    scrunchie=("#3a3f4a", "#f0f0f0", "#5a8f5a", "#2f5fae")[seed % 4])
        P = base
    else:
        P = dict(PALS[who])
    if over:
        P.update(over)
    return P


def female_of(who, seed=0):
    return who == "iris" or (who == "extra" and seed % 2 == 0)


# ----------------------------------------------------------------- hair
def _pony(cv, c, s, P, st, front=True):
    """her high ponytail: from the crown, out behind her right side, swinging"""
    t = st.get("t", 0.0)
    dx = st.get("turn", 0.0) * 9
    sw = math.sin(t * 2.1) * 6 + st.get("swing", 0.0)
    pts = [(30 + dx, -96), (62 + dx, -98), (92 + dx + sw * 0.3, -60), (104 + dx + sw * 0.6, 10),
           (98 + dx + sw, 90), (84 + dx + sw * 1.3, 150), (80 + dx + sw * 1.2, 110), (76 + dx + sw * 0.7, 20),
           (64 + dx + sw * 0.3, -40), (40 + dx, -70)]
    hp = fill(P["hair"], shader=lin(_P(c, s, 40, -100), _P(c, s, 110, 150), [P["hair_hi"], P["hair"], P["hair_sh"]],
                                    [0, 0.45, 1]))
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.45), hp)
    for k in range(4):
        p = skia.Path()
        p.moveTo(*_P(c, s, 52 + dx + 6 * k, -86))
        p.cubicTo(*_P(c, s, 90 + dx + 3 * k + sw * 0.3, -40), *_P(c, s, 92 + dx + sw * 0.8 - 4 * k, 40),
                  *_P(c, s, 86 + dx + sw * 1.2 - 2 * k, 120))
        cv.drawPath(p, stroke(P["hair_sh"], 1.3 * s, a=0.45))


def _iris_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    if not st.get("cap"):
        _pony(cv, c, s, P, st)
    pts = [(-54 + dx, -40), (-60 + dx, 0), (-56, 36), (-40, 52), (40, 52), (56, 36), (60 + dx, 0), (54 + dx, -40),
           (dx, -88)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts]), fill(P["hair_sh"]))
    if not st.get("cap"):
        # the scrunchie at the top of the ponytail, peeping over her crown
        bx, by = _P(c, s, 46 + dx, -96)
        cv.drawPath(ellipse(bx, by, 20 * s, 15 * s), fill(P["scrunchie"]))
        for k in range(5):
            cv.drawLine(bx - 16 * s + 8 * k * s, by - 12 * s, bx - 14 * s + 8 * k * s, by + 12 * s,
                        stroke(shade(P["scrunchie"], 0.75), 1.4 * s, a=0.7))


def _leo_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    pts = [(-54 + dx, -30), (-58 + dx, 0), (-50, 26), (50, 26), (58 + dx, 0), (54 + dx, -30), (dx, -96)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts]), fill(P["hair_sh"]))


def _leo_hair_front(cv, c, s, P, st):
    """short at the sides, a swept-up chestnut quiff, a strand on the brow"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    hs = lin(_P(c, s, 0, -120), _P(c, s, 0, -20), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.5, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-55 + dx * 0.4, -8), (-58 + dx * 0.5, -40), (-44 + dx * 0.8, -74), (dx, -90), (44 + dx * 0.9, -74),
           (58 + dx * 0.5, -40), (55 + dx * 0.3, -8), (50 + dx * 0.5, -36), (30 + dx, -52), (0 + dx, -56),
           (-30 + dx, -52), (-50 + dx * 0.5, -34)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    if st.get("cap"):
        return
    # the quiff, swept up and over to his left (screen right) from a parting on the right
    q = [(-36 + dx, -58), (-44 + dx, -86), (-20 + dx, -112), (18 + dx, -120), (52 + dx, -106), (66 + dx * 0.8, -78),
         (60 + dx * 0.6, -54), (44 + dx, -66), (20 + dx, -70), (-6 + dx, -64)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in q], tension=0.5), hp)
    for k in range(6):
        p = skia.Path()
        p.moveTo(*_P(c, s, -34 + 9 * k + dx, -60))
        p.quadTo(*_P(c, s, -24 + 12 * k + dx, -108 + 2 * k), *_P(c, s, 22 + 8 * k + dx, -112 + 6 * k))
        cv.drawPath(p, stroke(P["hair_sh"], 1.3 * s, a=0.45))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -22 + dx, -100))
    sh.quadTo(*_P(c, s, 12 + dx, -118), *_P(c, s, 46 + dx, -102))
    cv.drawPath(sh, stroke(P["hair_hi"], 5 * s, a=0.5, blur=1.5 * s))
    # the one strand that falls onto his forehead
    sw = wobble(t, 0.3, 1.3, 1.5)
    p = skia.Path()
    p.moveTo(*_P(c, s, -14 + dx, -62))
    p.cubicTo(*_P(c, s, -26 + dx, -50), *_P(c, s, -30 + dx + sw, -38), *_P(c, s, -22 + dx + sw, -28))
    cv.drawPath(p, stroke(P["hair"], 4.5 * s))
    # short sideburns
    for sd in (-1, 1):
        if sd * turn < 0.4:
            cv.drawPath(rrect(*_P(c, s, sd * 52 - 4 + dx * 0.3, -20), 8 * s, 22 * s, 3 * s), fill(P["hair_sh"]))


def _extra_hair_front(cv, c, s, P, st, seed):
    if seed % 2 == 0:
        N._mia_hair_front(cv, c, s, P, st)
    else:
        _leo_hair_front(cv, c, s, P, dict(st, t=st.get("t", 0) + seed))


def cap_on(cv, c, s, st, tassel_col=GOLD, back=False):
    """a graduation cap: the skull band, the flat board in perspective, the
    button and the tassel (it hangs on her right)"""
    turn = st.get("turn", 0.0) if not back else st.get("peek", 0.0) * 0.6
    dx = turn * 12
    tilt = st.get("cap_tilt", -4.0)
    pv = _P(c, s, dx, -84)
    with Xf(cv, *pv, rot=tilt):
        cv.translate(-pv[0], -pv[1])
        band = spline([_P(c, s, x + dx, y) for x, y in ((-56, -56), (-58, -86), (0, -100), (58, -86), (56, -56),
                                                        (0, -66))], tension=0.4)
        cv.drawPath(band, fill(GOWN_SH))
        bx, by = _P(c, s, dx, -100)
        w, h = 104 * s, 26 * s
        board = poly([(bx - w, by), (bx + dx * 0.4 * s, by - h), (bx + w, by), (bx - dx * 0.4 * s, by + h)])
        cv.drawPath(board, fill(GOWN, shader=lin((bx, by - h), (bx, by + h), [GOWN_HI, GOWN, GOWN_SH])))
        cv.drawPath(poly([(bx - w, by), (bx - dx * 0.4 * s, by + h), (bx + w, by), (bx + w, by + 6 * s),
                          (bx - dx * 0.4 * s, by + h + 6 * s), (bx - w, by + 6 * s)]), fill("#0c1224"))
        cv.drawCircle(bx, by, 6 * s, fill(tassel_col))
        # the tassel, hanging off the board's right edge
        tx, ty = bx + w * 0.82, by + 3 * s
        sw = math.sin(st.get("t", 0.0) * 2.3) * 3 * s
        cv.drawLine(bx, by, tx, ty, stroke(tassel_col, 2.6 * s))
        cv.drawLine(tx, ty, tx + sw, ty + 46 * s, stroke(tassel_col, 3 * s))
        cv.drawPath(poly([(tx - 8 * s + sw, ty + 40 * s), (tx + 8 * s + sw, ty + 40 * s), (tx + 10 * s + sw * 1.2, ty + 76 * s),
                          (tx - 10 * s + sw * 1.2, ty + 76 * s)]), fill(tassel_col))
        cv.drawPath(rrect(tx - 9 * s + sw, ty + 36 * s, 18 * s, 8 * s, 3 * s), fill(shade(tassel_col, 0.8)))


# ----------------------------------------------------------------- clothes
def _iris_torso(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    pts = [(-30 + dx, 86 + by), (-88 + dx, 102 + by), (-126 + dx, 160), (-130 + dx, bot - 40), (-126 + dx, bot),
           (0 + dx, bot + 4), (126 + dx, bot), (130 + dx, bot - 40), (126 + dx, 160), (88 + dx, 102 + by),
           (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts], tension=0.4)
    cv.drawPath(body, fill(P["jumper"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                   [P["jumper_hi"], P["jumper"], P["jumper_sh"]])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for k in range(15):       # the knit
        x = -126 + 18 * k + dx
        cv.drawLine(*_P(c, s, x, 150), *_P(c, s, x, bot), stroke(P["jumper_sh"], 1.2 * s, a=0.25))
    cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, -140 + dx, bot - 30), *_P(c, s, 140 + dx, bot + 10)),
                fill(P["jumper_sh"], 0.45))
    cv.restore()
    # the crew neck and the white collar over it
    cv.drawPath(ellipse(*_P(c, s, dx, 96 + by), 44 * s, 18 * s), fill(P["jumper_sh"]))
    cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 36 * s, 12 * s), fill(P["shirt"]))
    for sd in (-1, 1):
        cv.drawPath(poly([_P(c, s, dx, 98 + by), _P(c, s, sd * 38 + dx, 84 + by), _P(c, s, sd * 30 + dx, 122 + by)]),
                    fill(P["shirt"]))
        cv.drawPath(poly([_P(c, s, dx, 98 + by), _P(c, s, sd * 38 + dx, 84 + by), _P(c, s, sd * 30 + dx, 122 + by)]),
                    stroke(P["shirt_sh"], 1.5 * s))


def _leo_torso(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    sw = 1.1
    pts = [(-30 + dx, 86 + by), (-90 * sw + dx, 102 + by), (-126 * sw + dx, 160), (-128 * sw + dx, bot - 40),
           (-124 * sw + dx, bot), (0 + dx, bot + 4), (124 * sw + dx, bot), (128 * sw + dx, bot - 40),
           (126 * sw + dx, 160), (90 * sw + dx, 102 + by), (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts], tension=0.4)
    cv.drawPath(body, fill(P["shirt"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), ["#ffffff", P["shirt"],
                                                                                        P["shirt_sh"]])))
    # the tie, loose
    tie = poly([_P(c, s, -10 + dx, 104 + by), _P(c, s, 10 + dx, 104 + by), _P(c, s, 18 + dx, 300),
                _P(c, s, dx, 330), _P(c, s, -18 + dx, 300)])
    cv.drawPath(tie, fill(P["tie_col"]))
    cv.save()
    cv.clipPath(tie, doAntiAlias=True)
    for k in range(8):
        y = 110 + 30 * k
        cv.drawLine(*_P(c, s, -30 + dx, y), *_P(c, s, 30 + dx, y + 24), stroke(BLUE_SH, 5 * s))
    cv.restore()
    cv.drawPath(ellipse(*_P(c, s, dx, 102 + by), 12 * s, 10 * s), fill(shade(P["tie_col"], 0.85)))
    # the sweater vest: a deep V, no sleeves
    vest = [(-50 + dx, 100 + by), (-96 * sw + dx, 130), (-112 * sw + dx, 230), (-118 * sw + dx, bot),
            (0 + dx, bot + 4), (118 * sw + dx, bot), (112 * sw + dx, 230), (96 * sw + dx, 130), (50 + dx, 100 + by),
            (0 + dx, 250)]
    vp = poly([_P(c, s, x, y) for x, y in vest])
    cv.drawPath(vp, fill(P["vest"], shader=lin(_P(c, s, 0, 120), _P(c, s, 0, bot),
                                               [P["vest_hi"], P["vest"], P["vest_sh"]])))
    cv.save()
    cv.clipPath(vp, doAntiAlias=True)
    for k in range(13):   # a cable knit
        x = -110 + 18 * k + dx
        cv.drawLine(*_P(c, s, x, 120), *_P(c, s, x, bot), stroke(P["vest_sh"], 1.4 * s, a=0.35))
    cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, -140 + dx, bot - 30), *_P(c, s, 140 + dx, bot + 10)),
                fill(P["vest_sh"], 0.5))
    cv.restore()
    vb = skia.Path()
    vb.moveTo(*_P(c, s, -50 + dx, 100 + by))
    vb.lineTo(*_P(c, s, dx, 250))
    vb.lineTo(*_P(c, s, 50 + dx, 100 + by))
    cv.drawPath(vb, stroke(P["vest_sh"], 8 * s, cap="butt"))
    # the collar, open
    for sd in (-1, 1):
        cp = poly([_P(c, s, sd * 6 + dx, 100 + by), _P(c, s, sd * 42 + dx, 82 + by), _P(c, s, sd * 36 + dx, 126 + by)])
        cv.drawPath(cp, fill(P["shirt"]))
        cv.drawPath(cp, stroke(P["shirt_sh"], 1.5 * s))


def _gown_torso(cv, c, s, P, dx, by, st, who):
    bot = st.get("bot", 440)
    sw = 1.08 if who != "leo" else 1.14
    pts = [(-30 + dx, 86 + by), (-92 * sw + dx, 100 + by), (-132 * sw + dx, 160), (-138 * sw + dx, bot - 40),
           (-134 * sw + dx, bot + 40), (0 + dx, bot + 44), (134 * sw + dx, bot + 40), (138 * sw + dx, bot - 40),
           (132 * sw + dx, 160), (92 * sw + dx, 100 + by), (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts], tension=0.4)
    cv.drawPath(body, fill(GOWN, shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [GOWN_HI, GOWN, GOWN_SH])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for k in range(9):        # the gown's pleats
        x = -120 + 30 * k + dx
        cv.drawLine(*_P(c, s, x, 180), *_P(c, s, x * 1.1, bot + 40), stroke(GOWN_SH, 2.5 * s, a=0.4))
    cv.restore()
    # the V-neck, a white collar inside
    cv.drawPath(poly([_P(c, s, -38 + dx, 88 + by), _P(c, s, 38 + dx, 88 + by), _P(c, s, dx, 170 + by)]),
                fill(P["shirt"] if who != "iris" else P["shirt"]))
    if who == "leo":
        cv.drawPath(poly([_P(c, s, -8 + dx, 104 + by), _P(c, s, 8 + dx, 104 + by), _P(c, s, 12 + dx, 170),
                          _P(c, s, -12 + dx, 170)]), fill(P["tie_col"]))
    vb = skia.Path()
    vb.moveTo(*_P(c, s, -40 + dx, 88 + by))
    vb.lineTo(*_P(c, s, dx, 174 + by))
    vb.lineTo(*_P(c, s, 40 + dx, 88 + by))
    cv.drawPath(vb, stroke(GOWN_SH, 8 * s, cap="butt"))
    if st.get("stole"):       # the valedictorian's gold stole and her medal
        for sd in (-1, 1):
            band = skia.Path()
            band.moveTo(*_P(c, s, sd * 40 + dx, 84 + by))
            band.cubicTo(*_P(c, s, sd * 46 + dx, 140), *_P(c, s, sd * 50 + dx, 300), *_P(c, s, sd * 54 + dx, bot + 40))
            cv.drawPath(band, stroke(GOLD_SH, 40 * s, cap="butt"))
            cv.drawPath(band, stroke(GOLD, 34 * s, cap="butt"))
            cv.drawPath(band, stroke(GOLD_HI, 6 * s, a=0.6, cap="butt"))
        rib = skia.Path()
        rib.moveTo(*_P(c, s, -26 + dx, 92 + by))
        rib.lineTo(*_P(c, s, dx, 186 + by))
        rib.lineTo(*_P(c, s, 26 + dx, 92 + by))
        cv.drawPath(rib, stroke(RED, 9 * s))
        mx, my = _P(c, s, dx, 206 + by)
        cv.drawCircle(mx, my, 24 * s, fill(GOLD_SH))
        cv.drawCircle(mx, my, 20 * s, fill(GOLD, shader=rad((mx - 6 * s, my - 6 * s), 24 * s, [GOLD_HI, GOLD, GOLD_SH])))
        cv.drawPath(B.star_path(mx, my, 10 * s, rot=0), fill(GOLD_SH))


def _torso(cv, c, s, P, who, dx, by, st):
    if st.get("gown"):
        _gown_torso(cv, c, s, P, dx, by, st, who)
    elif who == "leo" or (who == "extra" and st.get("seed", 0) % 2):
        _leo_torso(cv, c, s, P, dx, by, st) if who == "leo" else _extra_torso(cv, c, s, P, dx, by, st)
    elif who == "extra":
        _extra_torso(cv, c, s, P, dx, by, st)
    else:
        _iris_torso(cv, c, s, P, dx, by, st)


def _extra_torso(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    pts = [(-30 + dx, 86 + by), (-90 + dx, 102 + by), (-128 + dx, 160), (-130 + dx, bot - 40), (-126 + dx, bot),
           (0 + dx, bot + 4), (126 + dx, bot), (130 + dx, bot - 40), (128 + dx, 160), (90 + dx, 102 + by),
           (30 + dx, 86 + by)]
    body = spline([_P(c, s, x, y) for x, y in pts], tension=0.4)
    cv.drawPath(body, fill(P["jumper"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                   [P["jumper_hi"], P["jumper"], P["jumper_sh"]])))
    cv.drawPath(ellipse(*_P(c, s, dx, 96 + by), 40 * s, 15 * s), fill(P["jumper_sh"]))
    cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 32 * s, 10 * s), fill(P["skin_sh"]))


def sleeves(P, who, st):
    if st.get("gown"):
        return GOWN, GOWN_SH, GOWN_SH
    if who == "leo":
        return P["shirt"], P["shirt_sh"], P["shirt_sh"]
    return P["jumper"], P["jumper_sh"], P["jumper_sh"]


# ----------------------------------------------------------------- props held
def pencil(cv, x, y, s, rot=0.0, L=260, snapped=0.0):
    """a yellow pencil, (x, y) its middle; snapped 0..1 breaks it in two"""
    def half(sd):
        with Xf(cv, x + sd * snapped * 18 * s, y - snapped * 10 * s, rot=rot + sd * 28 * snapped):
            x0, x1 = (0, L / 2) if sd > 0 else (-L / 2, 0)
            cv.drawPath(rrect(x0 * s, -9 * s, (x1 - x0) * s, 18 * s, 3 * s), fill("#f2c230"))
            cv.drawLine(x0 * s, -3 * s, x1 * s, -3 * s, stroke("#d8a418", 2 * s))
            cv.drawLine(x0 * s, 4 * s, x1 * s, 4 * s, stroke("#ffe070", 2 * s, a=0.8))
            if sd > 0:
                cv.drawPath(poly([(L / 2 * s, -9 * s), (L / 2 * s, 9 * s), ((L / 2 + 34) * s, 0)]), fill("#f0d6a8"))
                cv.drawPath(poly([((L / 2 + 24) * s, -3 * s), ((L / 2 + 24) * s, 3 * s), ((L / 2 + 34) * s, 0)]),
                            fill("#2a2a2a"))
            else:
                cv.drawPath(rrect((-L / 2 - 30) * s, -10 * s, 26 * s, 20 * s, 3 * s), fill("#f2a0a8"))
                cv.drawPath(rrect((-L / 2 - 6) * s, -10 * s, 10 * s, 20 * s, 1 * s), fill("#b8bcc4"))
            if snapped > 0.05:     # the splintered end
                ex = 0
                pts = [(ex, -9 * s)] + [(ex + sd * (6 + 8 * hash01(i, sd + 3)) * s, (-9 + 4.5 * i) * s) for i in range(5)]
                cv.drawPath(poly(pts + [(ex, 9 * s)]), fill("#e8c488"))
    half(-1)
    half(1)


def fist(cv, x, y, s, rot, P):
    """a closed fist at (x, y), knuckles toward rot (deg, 0 = up)"""
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(rrect(-21 * s, -26 * s, 42 * s, 46 * s, 15 * s), fill(P["skin"]))
        cv.drawPath(rrect(-21 * s, -26 * s, 42 * s, 46 * s, 15 * s), stroke(P["skin_sh"], 1.6 * s))
        for i in range(3):
            xx = (-10 + i * 10) * s
            cv.drawLine(xx, -24 * s, xx, -12 * s, stroke(P["skin_sh"], 1.5 * s, a=0.8))
        th = skia.Path()
        th.moveTo(-20 * s, 0)
        th.quadTo(-6 * s, -6 * s, 10 * s, 2 * s)
        cv.drawPath(th, stroke(P["skin_sh"], 1.8 * s))


def _arm_fist(cv, c, s, sh_pt, el, hd, P, sl, sl_sh, cuff, rot=0.0):
    """a sleeved arm ending in a fist"""
    a, b, d = _P(c, s, *sh_pt), _P(c, s, *el), _P(c, s, *hd)
    path = skia.Path()
    path.moveTo(*a)
    path.lineTo(*b)
    path.lineTo(*d)
    cv.drawPath(path, stroke(sl_sh, 52 * s, cap="round"))
    cv.drawPath(path, stroke(sl, 44 * s, cap="round"))
    vx, vy = d[0] - b[0], d[1] - b[1]
    L = math.hypot(vx, vy) + 1e-6
    ux, uy = vx / L, vy / L
    w0 = (d[0] - ux * 8 * s, d[1] - uy * 8 * s)
    cv.drawLine(w0[0] - uy * 22 * s, w0[1] + ux * 22 * s, w0[0] + uy * 22 * s, w0[1] - ux * 22 * s,
                stroke(cuff or sl_sh, 9 * s))
    fist(cv, d[0] + ux * 20 * s, d[1] + uy * 20 * s, s, rot, P)


def _arms_r(cv, c, s, P, st, who, dx, by, phase="post"):
    arms = st.get("arms", "none")
    if arms == "none":
        return
    k = ease_out(clamp(st.get("k", 1.0)))
    t = st.get("t", 0.0)
    sl, sl_sh, cuff = sleeves(P, who, st)
    sw = 1.0 if who == "iris" else 1.1
    L = (-100 * sw + dx, 150 + by)
    R = (100 * sw + dx, 150 + by)
    arm = PP._arm
    if phase == "pre":
        if arms == "neck":       # drawn before the head, so the head covers the hand
            el = (lerp(-150, -178, k) + dx, lerp(330, 96, k))
            arm(cv, c, s, L, el, (lerp(-90, -44, k) + dx, lerp(450, 40, k)),
                P, sl, sl_sh, cuff, hand_rot=lerp(160, 60, k), open_k=0.5)
        return
    if arms == "cross":           # arms folded across the chest
        arm(cv, c, s, L, (-140 * sw + dx, 340), (70 + dx, 300), P, sl, sl_sh, cuff, hand_rot=100, open_k=0.1)
        arm(cv, c, s, R, (140 * sw + dx, 340), (-62 + dx, 282), P, sl, sl_sh, cuff, hand_rot=-80, open_k=0.1,
            flip=True)
        cv.drawPath(ellipse(*_P(c, s, 116 * sw + dx, 300), 22 * s, 30 * s), fill(P["skin"]))
        cv.drawPath(ellipse(*_P(c, s, 116 * sw + dx, 300), 22 * s, 30 * s), stroke(P["skin_sh"], 1.4 * s))
        return
    if arms == "chin":            # chin on his hand, the elbow on the table
        arm(cv, c, s, L, (-150 * sw + dx, 380), (-40 + dx, 420), P, sl, sl_sh, cuff, hand_rot=100, open_k=0.2)
        _arm_fist(cv, c, s, R, (118 * sw + dx, 440), (28 + dx, 118), P, sl, sl_sh, cuff, rot=-8)
        return
    if arms == "point_up":        # one finger pointing up (at the lamp)
        u = ease_out(k)
        arm(cv, c, s, L, (-140 * sw + dx, 360), (-50 + dx, 430), P, sl, sl_sh, cuff, hand_rot=140, open_k=0.2)
        tip = (lerp(90, 150, u) + dx, lerp(400, -150, u))
        el = (lerp(150, 200, u) * sw + dx, lerp(330, 180, u))
        a, b = _P(c, s, *R), _P(c, s, *el)
        hd = _P(c, s, tip[0] + 10, tip[1] + 70)
        S._sleeve_arm(cv, a, b, hd, sl, sl_sh, w=44, s=s, cuff=cuff)
        S.point_hand(cv, *_P(c, s, *tip), s * 0.95, -8, P)
        return
    if arms == "snap":            # a pencil in both fists, snapped in two
        snap = clamp(st.get("snap", 0.0))
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 140 * sw + dx, 340), (sd * 66 + dx, 300 - 6 * snap), P, sl, sl_sh, cuff,
                hand_rot=sd * -70 + sd * 20 * snap, open_k=0.0, flip=sd > 0)
        pencil(cv, *_P(c, s, dx, 270), s * 0.95, rot=0, L=230, snapped=snap)
        for sd in (-1, 1):
            cv.drawPath(ellipse(*_P(c, s, sd * 62 + dx, 262 - 6 * snap), 18 * s, 22 * s), fill(P["skin"]))
            cv.drawPath(ellipse(*_P(c, s, sd * 62 + dx, 262 - 6 * snap), 18 * s, 22 * s),
                        stroke(P["skin_sh"], 1.4 * s))
        return
    if arms == "fist":            # one fist pumped
        u = ease_out(k)
        arm(cv, c, s, L, (-140 * sw + dx, 340), (-60 + dx, 440), P, sl, sl_sh, cuff, hand_rot=160, open_k=0.2)
        _arm_fist(cv, c, s, R, (lerp(140, 190, u) * sw + dx, lerp(340, 220, u)),
                  (lerp(80, 150, u) + dx, lerp(420, 40, u)), P, sl, sl_sh, cuff, rot=lerp(180, 0, u))
        return
    if arms == "cheer":           # both arms up
        u = ease_out(k)
        for sd, shp in ((-1, L), (1, R)):
            wv = math.sin(t * 8 + sd) * 8 * u
            arm(cv, c, s, shp, (sd * lerp(140, 200, u) * sw + dx, lerp(340, 160, u)),
                (sd * lerp(70, 210, u) + dx + wv, lerp(440, -60, u)), P, sl, sl_sh, cuff,
                hand_rot=sd * lerp(-160, 20, u), open_k=lerp(0.2, 0.9, u), flip=sd > 0)
        return
    if arms == "podium":          # hands on the podium's edges
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 150 * sw + dx, 340), (sd * 110 + dx, 420), P, sl, sl_sh, cuff,
                hand_rot=sd * -120, open_k=0.4, flip=sd > 0)
        return
    if arms == "side":
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 142 * sw + dx, 300), (sd * 132 + dx, 430), P, sl, sl_sh, cuff,
                hand_rot=sd * 172, open_k=0.3, flip=sd > 0)
        return
    if arms == "neck":           # a shy hand on the back of the neck (the hand hides behind his head)
        arm(cv, c, s, R, (132 + dx, 330), (60 + dx, 450), P, sl, sl_sh, cuff, hand_rot=-160, open_k=0.2, flip=True)
        return
    # anything else: toon_bus's poses (lap, note, read, book, write, wave, phone, ...)
    P2 = dict(P, coat=sl, coat_sh=sl_sh, uni=sl, uni_sh=sl_sh)
    B._arms(cv, c, s, P2, st, "ellie" if who == "iris" else "driver", dx, by)


# ----------------------------------------------------------------- the bust (front)
def bust(cv, x, y, s, st):
    """Iris, Leo or a classmate ('extra', st seed) from the waist up, face
    centre at (x, y), s px per unit.  st: who, arms, k, the face keys of
    toon_chars (turn, look, lookv, smile, mouth, brow, brow_up, tear, blush,
    blink, eyes_closed; NB brow < 0 is angry, > 0 worried), tilt, wink, grit,
    gown, cap, stole, snap, bounce"""
    who = st.get("who", "iris")
    seed = st.get("seed", 0)
    P = pal(who, st.get("pal_over"), seed)
    female = female_of(who, seed)
    t = st.get("t", 0.0)
    c = (x, y + st.get("bounce", 0.0))
    st = dict(st)
    st.setdefault("blink", blink_curve(t + (1.7 if female else 0.4) + seed * 0.37, 2.9 if female else 2.3))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    if who == "iris":
        _iris_hair_back(cv, c, s, P, st)
    elif who == "leo":
        _leo_hair_back(cv, c, s, P, st)
    elif female:
        N._mia_hair_back(cv, c, s, P, dict(st, pen=False)) if seed % 4 == 0 else _iris_hair_back(cv, c, s, P, st)
    else:
        _leo_hair_back(cv, c, s, P, st)
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
    _torso(cv, c, s, P, who, dx, by, st)
    _arms_r(cv, c, s, P, st, who, dx, by, phase="pre")
    tilt = st.get("tilt", 0.0)
    pv = _P(c, s, dx * 0.5, 60)
    with Xf(cv, *pv, rot=tilt):
        cv.translate(-pv[0], -pv[1])
        if not female:
            for sd in (-1, 1):   # ears
                if sd * turn < 0.35:
                    cv.drawPath(ellipse(*_P(c, s, sd * 53 + dx * 0.2, 6), 9 * s, 16 * s), fill(P["skin_sh"]))
        C.head(cv, c, s, P, st, female=female)
        if who == "iris":
            N._mia_hair_front(cv, c, s, P, st)
        elif who == "leo":
            _leo_hair_front(cv, c, s, P, st)
        else:
            _extra_hair_front(cv, c, s, P, st, seed)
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
        gr = st.get("grit", 0.0)
        if gr > 0:            # gritted teeth
            mx = turn * 13 * 1.15
            w, h = 10 * gr + 3, 4.5 * gr + 1.5
            r = skia.Rect.MakeLTRB(*_P(c, s, mx - w, 44 - h), *_P(c, s, mx + w, 44 + h))
            cv.drawRRect(skia.RRect.MakeRectXY(r, 2.5 * s, 2.5 * s), fill("#fbfaf6"))
            cv.drawLine(*_P(c, s, mx - w + 1, 44), *_P(c, s, mx + w - 1, 44), stroke("#b8a8a0", 0.9 * s))
            for k in (-2, -1, 0, 1, 2):
                xx = mx + k * w / 3
                cv.drawLine(*_P(c, s, xx, 44 - h + 0.6), *_P(c, s, xx, 44 + h - 0.6), stroke("#c8b8b0", 0.7 * s))
            cv.drawRRect(skia.RRect.MakeRectXY(r, 2.5 * s, 2.5 * s), stroke(P["mouth"], 1.4 * s))
        if st.get("cap"):
            cap_on(cv, c, s, st, tassel_col=GOLD if who == "iris" else st.get("tassel", GOLD))
    _arms_r(cv, c, s, P, st, who, dx, by, phase="post")


# ----------------------------------------------------------------- the bust (back)
def back_bust(cv, x, y, s, st):
    """from behind.  st: who, seed, peek (-1..1), arms ('side' | 'desk' | 'none'),
    gown, cap"""
    who = st.get("who", "iris")
    seed = st.get("seed", 0)
    P = pal(who, st.get("pal_over"), seed)
    female = female_of(who, seed)
    t = st.get("t", 0.0)
    c = (x, y)
    peek = st.get("peek", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    gown = st.get("gown", False)
    if gown:
        col, col_hi, col_sh = GOWN, GOWN_HI, GOWN_SH
    elif who == "leo" or (who == "extra" and not female):
        col, col_hi, col_sh = P["vest"], P["vest_hi"], P["vest_sh"]
    else:
        col, col_hi, col_sh = P["jumper"], P["jumper_hi"], P["jumper_sh"]
    sw = 1.0 if female else 1.1
    sl, sl_sh, _cuff = sleeves(P, "leo" if (who == "leo" or (who == "extra" and not female)) else "iris", st)
    arms = st.get("arms", "side")

    def arm_line(a, e, h, w=44):
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, *h))
        cv.drawPath(p, stroke(sl_sh, (w + 8) * s))
        cv.drawPath(p, stroke(sl, w * s))

    bot = 480 if gown else 440
    pts = [(-30, 86 + by), (-88 * sw, 104 + by), (-124 * sw, 160 + by), (-128 * sw, bot - 40), (-124 * sw, bot),
           (0, bot + 4), (124 * sw, bot), (128 * sw, bot - 40), (124 * sw, 160 + by), (88 * sw, 104 + by),
           (30, 86 + by)]
    if arms == "desk":       # forearms forward on the desk: the upper arms show at the sides
        for q in (-1, 1):
            arm_line((q * 100 * sw, 150 + by), (q * 140 * sw, 330), (q * 90, 400))
    body = spline([_P(c, s, px, py) for px, py in pts], tension=0.4)
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [col_hi, col, col_sh])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for kx in range(14):
        xx = -120 + 18 * kx
        cv.drawLine(*_P(c, s, xx, 120), *_P(c, s, xx, bot), stroke(col_sh, 1.3 * s, a=0.28))
    if not gown and (who == "leo" or (who == "extra" and not female)):    # the white shirt's sleeves at the vest's armholes
        for q in (-1, 1):
            cv.drawPath(ellipse(*_P(c, s, q * 122 * sw, 170 + by), 28 * s, 60 * s), fill(P["shirt"]))
    cv.restore()
    if arms == "side":
        for q in (-1, 1):
            arm_line((q * 100 * sw, 150 + by), (q * 140 * sw, 300), (q * 132, 430))
            cv.drawPath(ellipse(*_P(c, s, q * 132, 452), 22 * s, 28 * s), fill(P["skin_sh"]))
    # the collar
    if gown:
        cv.drawPath(rrect(*_P(c, s, -50, 80 + by), 100 * s, 26 * s, 12 * s), fill(GOWN_SH))
        if st.get("stole"):
            for q in (-1, 1):
                cv.drawLine(*_P(c, s, q * 30, 86 + by), *_P(c, s, q * 60, 110 + by), stroke(GOLD, 30 * s))
    elif female:
        cv.drawPath(rrect(*_P(c, s, -40, 84 + by), 80 * s, 18 * s, 9 * s), fill(P["shirt"]))
    else:
        cv.drawPath(rrect(*_P(c, s, -38, 80 + by), 76 * s, 22 * s, 9 * s), fill(P["shirt"]))
    # the neck and the back of the head
    cv.drawPath(rrect(*_P(c, s, -18 + peek * 6, 30), 36 * s, 60 * s, 14 * s), fill(P["skin_sh"]))
    hx = peek * 8
    for q in (-1, 1):   # ears
        if q * peek > -0.5:
            cv.drawPath(ellipse(*_P(c, s, q * 54 + hx * 0.4, 4), 9 * s, 16 * s), fill(P["skin_sh"]))
    hp_sh = lin(_P(c, s, 0, -96), _P(c, s, 0, 44), [P["hair_hi"], P["hair"], P["hair_sh"]])
    if female:
        hair = [(-56 + hx, -36), (-60 + hx, 0), (-52, 28), (-30, 40), (30, 40), (52, 28), (60 + hx, 0), (56 + hx, -36),
                (hx, -94)]
        cv.drawPath(spline([_P(c, s, px, py) for px, py in hair]), fill(P["hair"], shader=hp_sh))
        for kx in range(9):     # combed up to the ponytail
            xx = -48 + 12 * kx
            ln = skia.Path()
            ln.moveTo(*_P(c, s, xx * 1.05 + hx * 0.5, 34))
            ln.quadTo(*_P(c, s, xx * 1.1 + hx, -20), *_P(c, s, xx * 0.2 + hx, -88))
            cv.drawPath(ln, stroke(P["hair_sh"], 1.2 * s, a=0.45))
        if not st.get("cap"):
            # the ponytail falling down her back, swinging
            sw2 = math.sin(t * 2.1) * 6
            pt = [(-16 + hx, -96), (16 + hx, -96), (30 + hx + sw2 * 0.3, -40), (32 + hx + sw2 * 0.6, 60),
                  (18 + hx + sw2, 170), (4 + hx + sw2, 196), (-10 + hx + sw2, 160), (-22 + hx + sw2 * 0.5, 50),
                  (-26 + hx + sw2 * 0.2, -40)]
            cv.drawPath(spline([_P(c, s, px, py) for px, py in pt], tension=0.45), fill(P["hair"], shader=lin(
                _P(c, s, 0, -96), _P(c, s, 0, 196), [P["hair_hi"], P["hair"], P["hair_sh"]])))
            for kk in range(4):
                ln = skia.Path()
                ln.moveTo(*_P(c, s, -12 + 8 * kk + hx, -80))
                ln.quadTo(*_P(c, s, -16 + 10 * kk + hx + sw2 * 0.5, 40), *_P(c, s, -4 + 5 * kk + hx + sw2, 170))
                cv.drawPath(ln, stroke(P["hair_sh"], 1.3 * s, a=0.4))
            cv.drawPath(ellipse(*_P(c, s, hx, -96), 26 * s, 16 * s), fill(P.get("scrunchie", "#e0283a")))
    else:
        hair = [(-56 + hx, -30), (-57 + hx, 4), (-48, 26), (0, 33), (48, 26), (57 + hx, 4), (56 + hx, -30),
                (46 + hx, -76), (hx, -98), (-46 + hx, -76)]
        cv.drawPath(spline([_P(c, s, px, py) for px, py in hair]), fill(P["hair"], shader=hp_sh))
        for kx in range(8):
            xx = -42 + 12 * kx
            ln = skia.Path()
            ln.moveTo(*_P(c, s, xx + hx, 24))
            ln.quadTo(*_P(c, s, xx * 1.1 + hx, -30), *_P(c, s, xx * 0.6 + hx + 14, -96))
            cv.drawPath(ln, stroke(P["hair_sh"], 1.3 * s, a=0.4))
        # the quiff's top showing over the crown
        cv.drawPath(spline([_P(c, s, px + hx, py) for px, py in ((-30, -92), (0, -114), (40, -104), (52, -80),
                                                                 (20, -92))]), fill(P["hair"]))
    if st.get("cap"):
        cap_on(cv, c, s, dict(st, turn=0.0), back=True)


# ----------------------------------------------------------------- full length
def figure(cv, x, y, s, st):
    """full length: legs (under the gown, if any) plus the bust, front or
    back; face centre at (x, y).  st as bust/back_bust plus view, pose, ph"""
    who = st.get("who", "iris")
    P = pal(who, st.get("pal_over"), st.get("seed", 0))
    pose = st.get("pose", "stand")
    bob = 0.0
    if pose == "walk":
        bob = -abs(math.sin(2 * math.pi * st.get("ph", 0.0))) * 10
    c = (x, y + bob * s)
    if st.get("shadow", True):
        fy = y + (790 if pose == "sit" else 1050) * s
        cv.drawPath(ellipse(x + 20 * s, fy, 150 * s, 26 * s), fill("#000", 0.25, blur=14 * s))
    N._legs_n(cv, c, s, P, pose, st.get("ph", 0.0), st.get("k", 0.0))
    if st.get("gown") and pose != "sit":     # the gown's skirt, to the calves
        sway = math.sin(2 * math.pi * st.get("ph", 0.0)) * 12 if pose == "walk" else 0.0
        sk = poly([_P(c, s, -128, 420), _P(c, s, 128, 420), _P(c, s, 150 + sway, 820), _P(c, s, -150 + sway, 820)])
        cv.drawPath(sk, fill(GOWN, shader=lin(_P(c, s, 0, 420), _P(c, s, 0, 820), [GOWN, GOWN_SH])))
        cv.save()
        cv.clipPath(sk, doAntiAlias=True)
        for kx in range(9):
            xx = -120 + 30 * kx
            cv.drawLine(*_P(c, s, xx, 430), *_P(c, s, xx * 1.2 + sway, 820), stroke(GOWN_SH, 3 * s, a=0.5))
        cv.restore()
    if st.get("view", "front") == "back":
        back_bust(cv, x, c[1], s, st)
    else:
        bust(cv, x, c[1], s, st)


# ================================================================= shared effects
F_XBOLD = os.path.join(ROOT, "umbrella-girl", "assets", "fonts", "Inter-ExtraBold.otf")
F_BOLD = os.path.join(ROOT, "umbrella-girl", "assets", "fonts", "Inter-Bold.otf")
SERIF_B = B.SERIF_B
_FONTS = {}


def _font(path, size):
    key = (path, round(size, 1))
    if key not in _FONTS:
        _FONTS[key] = skia.Font(skia.Typeface.MakeFromFile(path), size)
    return _FONTS[key]


def text(cv, s, x, y, path, size, col, a=1.0, align="center", outline=None, ow=0.0, shadow=0.0, skew=0.0):
    """one line of text with its baseline at y; an optional outline and drop shadow"""
    f = _font(path, size)
    w = f.measureText(s)
    x0 = x - (w / 2 if align == "center" else (w if align == "right" else 0))
    cv.save()
    if skew:
        cv.translate(x, y)
        cv.skew(skew, 0)
        cv.translate(-x, -y)
    if shadow > 0:
        cv.drawString(s, x0 + size * 0.05, y + size * 0.07, f, fill("#000", 0.45 * a * shadow, blur=size * 0.04))
    if outline and ow > 0:
        cv.drawString(s, x0, y, f, stroke(outline, ow, a=a))
    cv.drawString(s, x0, y, f, fill(col, a))
    cv.restore()
    return w


def speed_lines(cv, cx, cy, col, a=0.25, n=48, t=0.0, spin=4.0, r0=160, r1=2400, seed=0, w0=0.012):
    """manga burst lines from (cx, cy)"""
    for i in range(n):
        ang = 2 * math.pi * (i + hash01(i, seed) * 0.6) / n + math.radians(t * spin)
        w = (w0 + 0.02 * hash01(i, seed, 2)) * (1 + 0.4 * math.sin(t * 3 + i))
        rr0 = r0 * (0.8 + 0.6 * hash01(i, seed, 3))
        p = poly([(cx + rr0 * math.cos(ang), cy + rr0 * math.sin(ang)),
                  (cx + r1 * math.cos(ang - w), cy + r1 * math.sin(ang - w)),
                  (cx + r1 * math.cos(ang + w), cy + r1 * math.sin(ang + w))])
        cv.drawPath(p, fill(col, a * (0.5 + 0.5 * hash01(i, seed, 4))))


def halftone(cv, x0, y0, x1, y1, col, a=0.25, step=26, grow=(0.0, 1.0), axis="y"):
    """a field of dots that grow along an axis"""
    j = 0
    y = y0
    while y < y1:
        x = x0 + (step / 2 if j % 2 else 0)
        while x < x1:
            u = (y - y0) / max(1, y1 - y0) if axis == "y" else (x - x0) / max(1, x1 - x0)
            r = step * 0.45 * lerp(grow[0], grow[1], u)
            if r > 0.6:
                cv.drawCircle(x, y, r, fill(col, a))
            x += step
        y += step * 0.87
        j += 1


def bolt_points(x0, y0, x1, y1, seed, jag=60, n=14):
    pts = []
    for i in range(n + 1):
        u = i / n
        x = lerp(x0, x1, u)
        y = lerp(y0, y1, u)
        if 0 < i < n:
            x += (hash01(seed, i, 1) - 0.5) * 2 * jag
            y += (hash01(seed, i, 2) - 0.5) * jag * 0.4
        pts.append((x, y))
    return pts


def lightning(cv, x0, y0, x1, y1, t, a=1.0, col="#fff6c8", glow="#ffd84a", jag=60, w=9, rate=18, seed=0):
    """a crackling bolt (it re-forks every few frames)"""
    sd = int(t * rate) + seed * 101
    pts = bolt_points(x0, y0, x1, y1, sd, jag)
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    cv.drawPath(p, stroke(glow, w * 6, a=0.25 * a, blur=w * 3))
    cv.drawPath(p, stroke(glow, w * 2.2, a=0.6 * a, blur=w * 0.8))
    cv.drawPath(p, stroke(col, w, a=a))
    # forks
    for k in range(3):
        i = 2 + int(hash01(sd, k, 7) * (len(pts) - 4))
        bx, by = pts[i]
        L = 90 + 120 * hash01(sd, k, 8)
        ang = math.radians(90 + (hash01(sd, k, 9) - 0.5) * 140)
        sd2 = sd * 7 + k
        fp = bolt_points(bx, by, bx + L * math.cos(ang) * (1 if k % 2 else -1), by + L * math.sin(ang) * 0.5, sd2, 20, 5)
        q = skia.Path()
        q.moveTo(*fp[0])
        for v in fp[1:]:
            q.lineTo(*v)
        cv.drawPath(q, stroke(glow, w * 1.2, a=0.5 * a, blur=4))
        cv.drawPath(q, stroke(col, w * 0.45, a=0.9 * a))


def sparks(cv, cx, cy, t, a=1.0, n=26, seed=0, spread=(300, 900), col="#ffe27a", life=0.7):
    for i in range(n):
        ph = (t / life + hash01(i, seed)) % 1.0
        ang = math.radians(hash01(i, seed, 2) * 360)
        sp = lerp(*spread, hash01(i, seed, 3)) * life
        x = cx + math.cos(ang) * sp * ph + (hash01(i, seed, 5) - 0.5) * 80
        y = cy + math.sin(ang) * sp * ph + 400 * ph * ph + (hash01(i, seed, 6) - 0.5) * 900
        r = 5 * (1 - ph) + 1
        cv.drawLine(x, y, x - math.cos(ang) * 22 * (1 - ph), y - math.sin(ang) * 22 * (1 - ph),
                    stroke(col, r, a=a * (1 - ph)))


def star4(cv, x, y, r, col="#ffffff", a=1.0, rot=0.0):
    """a four-point twinkle"""
    with Xf(cv, x, y, rot=rot):
        p = skia.Path()
        p.moveTo(0, -r)
        p.quadTo(r * 0.12, -r * 0.12, r, 0)
        p.quadTo(r * 0.12, r * 0.12, 0, r)
        p.quadTo(-r * 0.12, r * 0.12, -r, 0)
        p.quadTo(-r * 0.12, -r * 0.12, 0, -r)
        cv.drawPath(p, fill(col, a))
        cv.drawCircle(0, 0, r * 0.5, fill(col, 0.4 * a, blur=r * 0.4))


def confetti(cv, t, amount, t0=0.0, n=90, seed=3, cols=(RED, BLUE, GOLD, "#ffffff", "#3fae6a")):
    """confetti falling (and fluttering) from the top, from t0"""
    if amount <= 0:
        return
    tt = t - t0
    for i in range(int(n * amount)):
        fall = 260 + 220 * hash01(i, seed, 1)
        delay = hash01(i, seed, 7) * 0.8
        y = -60 + (tt - delay) * fall - 200 * hash01(i, seed, 3)
        if y < -80 or y > H + 80:
            continue
        x = W * hash01(i, seed, 2) + 60 * math.sin(tt * 2.2 + i)
        flip = math.cos(tt * (5 + 4 * hash01(i, seed, 4)) + i)
        with Xf(cv, x, y, rot=(tt * 160 * (1 if i % 2 else -1) + i * 37) % 360):
            cv.drawRect(skia.Rect.MakeLTRB(-11, -6 * abs(flip) - 1, 11, 6 * abs(flip) + 1),
                        fill(cols[i % len(cols)], 0.95))


def sepia(img, k=1.0, grain=0.0, t=0.0, vig=0.5):
    """a warm faded flashback look"""
    if k <= 0:
        return img
    lum = img.mean(axis=2, keepdims=True)
    tone = np.concatenate([lum * 0.78, lum * 0.93, lum * 1.08], axis=2)   # BGR: warm
    out = img * (1 - k) + (tone * 0.92 + 0.05) * k
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - vig * k * (((yy / H - 0.5) * 1.6) ** 2 + ((xx / W - 0.5) * 1.6) ** 2)
    out = out * v[..., None]
    if grain > 0:
        rng = np.random.default_rng(int(t * 30) + 11)
        n = cv2.resize(rng.normal(0, 1, (H // 3, W // 3)).astype(np.float32), (W, H))
        out = out + n[..., None] * 0.03 * grain
    return out


def _finish(img, st, t, cam):
    """the shared tail of every set: confetti, flash, sepia, darken, the overlays"""
    cf = st.get("confetti")
    if cf:
        from toon import over_premul
        s3 = new_surface()
        c3 = s3.getCanvas()
        c3.clear(skia.Color4f(0, 0, 0, 0))
        confetti(c3, t, cf[0], t0=cf[1])
        img = over_premul(img, to_bgra_float(s3))
    if st.get("flash", 0) > 0:
        img = img + st["flash"] * np.array([0.95, 0.98, 1.0], np.float32)
    if st.get("sepia", 0) > 0:
        img = sepia(img, st["sepia"], grain=st.get("grain", 1.0), t=t)
    if st.get("darken", 0) > 0:
        img = img * (1 - st["darken"])
    img = D._overlays(img, st, t, cam)
    return PP.finish(img, st)


def _people_layer(draw_fn, amb, key_k=0.0, key_at=(540, 300), key="#fff2d8"):
    """draw on a transparent full-frame layer and return it (BGRA float)"""
    from toon import lit
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with lit(c2, amb, key, key_k, key_at, 1400):
        draw_fn(c2)
    return to_bgra_float(s2)


def bottom_fade(cv, y0, a=0.85, col="#05060a", y1=None):
    y1 = y1 if y1 is not None else y0 + 420
    r, g, b = int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16)
    cv.drawRect(skia.Rect.MakeLTRB(-600, y0, W + 600, y1 + 600), fill(col, a, shader=lin(
        (0, y0), (0, y1), [(r, g, b, 0.0), (r, g, b, 1.0)])))


# ================================================================= the hook: VS
def name_plate(cv, x, y, s, name, sub, col, col_sh, side=-1, a=1.0, k=1.0):
    """a slanted fighter name plate, sliding in from its side"""
    off = (1 - ease_out(clamp(k))) * 700 * side
    with Xf(cv, x + off, y, s=s):
        sk = -0.18
        p = poly([(-250, -58), (250, -58), (250 + sk * 116, 58), (-250 + sk * 116, 58)])
        cv.drawPath(p, fill("#000", 0.4 * a, blur=10))
        cv.drawPath(p, fill(col_sh, a))
        p2 = poly([(-240, -50), (240, -50), (240 + sk * 100, 50), (-240 + sk * 100, 50)])
        cv.drawPath(p2, fill(col, a, shader=lin((0, -50), (0, 50), [shade(col, 1.15), col])))
        text(cv, name, -8, 14, F_XBOLD, 58, "#ffffff", a=a, outline=col_sh, ow=6, skew=-0.18)
        # the rank tab under it
        q = poly([(-120, 50), (120, 50), (120 + sk * 60, 106), (-120 + sk * 60, 106)])
        cv.drawPath(q, fill("#111318", a))
        text(cv, sub, -10, 92, F_XBOLD, 36, GOLD, a=a, skew=-0.18)


def vs_badge(cv, x, y, s, k=1.0, t=0.0, a=1.0):
    """the big VS: punches in, then breathes"""
    if k <= 0:
        return
    pk = ease_out(clamp(k))
    sc = s * (lerp(2.6, 1.0, pk) + 0.03 * math.sin(t * 9))
    with Xf(cv, x, y, rot=-8, s=sc):
        cv.drawCircle(0, -10, 150, fill("#ffe27a", 0.35 * a * pk, blur=60))
        text(cv, "VS", 6, 68, F_XBOLD, 230, "#1a1208", a=a * pk, outline="#1a1208", ow=40)
        text(cv, "VS", 0, 60, F_XBOLD, 230, GOLD, a=a * pk, outline="#ffffff", ow=10)
        f = _font(F_XBOLD, 230)
        w = f.measureText("VS")
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(-w / 2, -120, w / 2, -6))
        text(cv, "VS", 0, 60, F_XBOLD, 230, GOLD_HI, a=a * pk)
        cv.restore()


def heart(cv, x, y, s, t=0.0, col="#e8283a"):
    if s <= 0:
        return
    sc = s * (1 + 0.06 * math.sin(t * 7))
    with Xf(cv, x, y, s=sc):
        hp = skia.Path()
        hp.moveTo(0, 110)
        hp.cubicTo(-190, -10, -110, -170, 0, -70)
        hp.cubicTo(110, -170, 190, -10, 0, 110)
        cv.drawCircle(0, -10, 170, fill("#ffd0d8", 0.35, blur=60))
        cv.drawPath(hp, stroke("#1a1208", 34))
        cv.drawPath(hp, fill(col, shader=lin((0, -150), (0, 110), ["#ff5a6a", col])))
        cv.drawPath(hp, stroke(GOLD, 9))
        cv.drawPath(ellipse(-60, -70, 30, 18), fill("#ffffff", 0.5))


def render_vs(R, st, t):
    """the hook: a split screen, her on red and him on blue, lightning down the
    seam.  st: iris / leo (bust dicts, x y s), slide (0..1, they slide in),
    vs (0..1, VS punches in), plates (0..1), bolt (0..1), cam, flash,
    tilt (the seam's lean)"""
    t = st.get("tw", t)
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    tilt = st.get("tilt", 0.14)
    sx = W / 2
    top_x, bot_x = sx + tilt * H / 2, sx - tilt * H / 2
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    slide = ease_out(clamp(st.get("slide", 1.0)))
    with cam.layer(cv, 1.0):
        left = poly([(-600, -600), (top_x + 600 * tilt, -600), (bot_x - 600 * tilt, H + 600), (-600, H + 600)])
        right = poly([(top_x + 600 * tilt, -600), (W + 600, -600), (W + 600, H + 600), (bot_x - 600 * tilt, H + 600)])
        for side, path, cols, ctr, lc in (
                (-1, left, ("#f0505a", "#b0202c", "#5a0a12"), (250, 1000), "#ffb0a0"),
                (1, right, ("#4f86e0", "#1f4ea0", "#0a1a44"), (830, 1000), "#a8d0ff")):
            cv.save()
            cv.clipPath(path, skia.ClipOp.kIntersect, True)
            cv.drawRect(skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), fill(cols[1], shader=skia.GradientShader.MakeRadial(
                ctr, 1300, [rgb(cols[0]), rgb(cols[1]), rgb(cols[2])], [0.0, 0.45, 1.0])))
            speed_lines(cv, *ctr, lc, a=0.22, n=44, t=t, spin=6 * side, seed=3 + side)
            halftone(cv, -100 if side < 0 else W / 2 - 200, 1250, W / 2 + 200 if side < 0 else W + 100, H + 40,
                     "#000", a=0.18, step=30, grow=(0.0, 1.0))
            cv.restore()
    # the two of them, each inside their own half
    def draw_people(c2):
        with cam.layer(c2, 1.0):
            for side, key, path in ((-1, "iris", left), (1, "leo", right)):
                p = st.get(key)
                if not p:
                    continue
                c2.save()
                c2.clipPath(path, skia.ClipOp.kIntersect, True)
                x = p.get("x", 255 if side < 0 else 825) + side * (1 - slide) * 700
                bust(c2, x, p.get("y", 960), p.get("s", 1.45), dict(p, who=key, t=t))
                c2.restore()
    fg = _people_layer(draw_people, (1, 1, 1), 0.0)
    from toon import over_premul
    img = over_premul(to_bgr_float(s1), fg)
    # the seam, the VS, the plates (over everything)
    s3 = new_surface()
    c3 = s3.getCanvas()
    c3.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c3, 1.0):
        bottom_fade(c3, st.get("fade_y", 1300), 0.9)
        bk = clamp(st.get("bolt", 1.0))
        if bk > 0:
            y_end = lerp(-200, H + 200, ease_out(bk))
            u = (y_end + 200) / (H + 400)
            lightning(c3, top_x + 200 * tilt, -200, lerp(top_x + 200 * tilt, bot_x - 200 * tilt, u), y_end, t,
                      a=1.0, jag=46, w=8)
            sparks(c3, sx, 1000, t, a=0.9 * bk, n=30, seed=5)
        pk = clamp(st.get("plates", 1.0))
        if pk > 0:
            name_plate(c3, 275, 1530, 0.95, "IRIS BELL", "RANK #1", RED, "#6a0a14", side=-1, k=pk)
            name_plate(c3, 805, 1680, 0.95, "LEO HART", "RANK #1", BLUE, "#0a2050", side=1, k=clamp(pk * 1.3 - 0.3))
        if st.get("heart"):
            heart(c3, sx, st.get("vs_y", 1290) - 40, 1.0 * ease_out(clamp(st["heart"])), t)
        else:
            vs_badge(c3, sx, st.get("vs_y", 1290), 0.95, k=st.get("vs", 1.0), t=t)
    img = over_premul(img, to_bgra_float(s3))
    return _finish(img, st, t, cam)


# ================================================================= the fighter card
CARD_COLS = {"red": ("#f0505a", "#b0202c", "#4a0810", "#ffb0a0"),
             "blue": ("#4f86e0", "#1f4ea0", "#081638", "#a8d0ff"),
             "gold": ("#ffd36a", "#d08a1a", "#5a2e04", "#fff0b0"),
             "rage": ("#ff4a2a", "#a0100c", "#200204", "#ffc070"),
             "ink": ("#3a4258", "#1a1f2e", "#05070c", "#8a98c0")}


def rank_badge(cv, x, y, s, label, flip=0.0, col=GOLD, a=1.0):
    """a round medal badge with a rank on it; flip (0..1) turns it over edge-on
    halfway (the label swaps at the half)"""
    sx = abs(math.cos(math.pi * clamp(flip)))
    with Xf(cv, x, y, s=s):
        cv.save()
        cv.scale(max(0.02, sx), 1)
        cv.drawCircle(6, 10, 120, fill("#000", 0.35 * a, blur=12))
        for i in range(16):      # the rosette's scallops
            ang = 2 * math.pi * i / 16
            cv.drawCircle(118 * math.cos(ang), 118 * math.sin(ang), 26, fill(shade(col, 0.8), a))
        cv.drawCircle(0, 0, 118, fill(col, a, shader=skia.GradientShader.MakeLinear(
            [(0, -118), (0, 118)], [rgb(shade(col, 1.2)), rgb(shade(col, 0.85))])))
        cv.drawCircle(0, 0, 96, stroke("#ffffff", 5, a=0.6 * a))
        text(cv, label, 0, 40, F_XBOLD, 112, "#1a1208", a=a)
        cv.restore()


def render_card(R, st, t):
    """one of them close up on a coloured burst ground.  st: col ('red' |
    'blue' | 'gold' | 'rage' | 'ink'), p (bust dict incl. who, x, y, s),
    badge (dict label, x, y, s, flip), rage (0..1: a heat glow, shake),
    spin, items [fn(cv, t)] drawn over, cam, flash"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera()
    c0, c1, c2_, lc = CARD_COLS[st.get("col", "red")]
    p = st.get("p", {})
    ctr = st.get("burst_at", (p.get("x", 540), p.get("y", 900)))
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        cv.drawRect(skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), fill(c1, shader=skia.GradientShader.MakeRadial(
            ctr, 1400, [rgb(c0), rgb(c1), rgb(c2_)], [0.0, 0.42, 1.0])))
        speed_lines(cv, *ctr, lc, a=st.get("lines_a", 0.25), n=52, t=t, spin=st.get("spin", 5.0), seed=7)
        halftone(cv, -100, 1300, W + 100, H + 60, "#000", a=0.2, step=30)
        halftone(cv, -100, -60, W + 100, 520, "#000", a=0.14, step=30, grow=(1.0, 0.0))
    def draw_people(c2):
        with cam.layer(c2, 1.0):
            if p:
                bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.3), dict(p, t=t))
            for fn in st.get("items", []):
                fn(c2, t)
        with cam.layer(c2, 1.0):
            if st.get("fade", True):
                bottom_fade(c2, st.get("fade_y", 1350), 0.85)
            rg = st.get("rage", 0.0)
            if rg > 0:
                for i in range(14):     # flames licking up behind her
                    fx = -60 + (W + 120) * i / 13
                    fh = (240 + 260 * hash01(i, 9)) * rg * (0.8 + 0.2 * math.sin(t * 13 + i * 2))
                    fp = skia.Path()
                    fp.moveTo(fx - 90, H + 40)
                    fp.quadTo(fx - 40, H - fh * 0.5, fx + 10 * math.sin(t * 9 + i), H - fh)
                    fp.quadTo(fx + 40, H - fh * 0.5, fx + 90, H + 40)
                    fp.close()
                    c2.drawPath(fp, fill("#ffb02a", 0.55 * rg, blur=18))
                    c2.drawPath(fp, fill("#ff6a1a", 0.35 * rg, blur=4))
    fg = _people_layer(draw_people, (1, 1, 1), 0.0)
    img = over_premul(to_bgr_float(s1), fg)
    bd = st.get("badge")
    if bd:
        s3 = new_surface()
        c3 = s3.getCanvas()
        c3.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(c3, 1.0):
            lab = bd["label"](t) if callable(bd["label"]) else bd["label"]
            fl = bd["flip"](t) if callable(bd.get("flip")) else bd.get("flip", 0.0)
            rank_badge(c3, bd.get("x", 820), bd.get("y", 1350), bd.get("s", 1.0), lab, flip=fl,
                       col=bd.get("col", GOLD))
        img = over_premul(img, to_bgra_float(s3))
    if st.get("rage", 0) > 0:
        img = img * np.array([0.9, 0.92, 1.06], np.float32) * (1 - 0.0) + st["rage"] * 0.03
    return _finish(img, st, t, cam)


# ================================================================= the classroom / the exam hall
WOOD, WOOD_SH, WOOD_HI = "#c79a62", "#9a7040", "#ddb680"


def desk(cv, x, y, s, view="front", col=WOOD, paper=None, t=0.0):
    """a school desk, (x, y) the middle of its top's front edge; s px per
    unit (about 420 wide).  view 'front' (we face the student: top, then
    the modesty panel) or 'back' (we are behind the student: only the top)"""
    w, d = 420 * s, 70 * s
    top = poly([(x - w / 2 + 26 * s, y - d), (x + w / 2 - 26 * s, y - d), (x + w / 2, y), (x - w / 2, y)])
    if view == "front":
        cv.drawPath(top, fill(col, shader=lin((0, y - d), (0, y), [shade(col, 1.08), col])))
        if paper:
            pp = poly([(x - 90 * s, y - d + 8 * s), (x + 80 * s, y - d + 6 * s), (x + 90 * s, y - 8 * s),
                       (x - 100 * s, y - 6 * s)])
            cv.drawPath(pp, fill("#f6f4ee"))
            for k in range(3):
                cv.drawLine(x - 76 * s, y - d + (22 + 14 * k) * s, x + 70 * s, y - d + (22 + 14 * k) * s,
                            stroke("#8a96b0", 1.6 * s, a=0.6))
        cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y, x + w / 2, y + 16 * s), fill(shade(col, 0.82)))
        cv.drawRect(skia.Rect.MakeLTRB(x - w / 2 + 30 * s, y + 16 * s, x + w / 2 - 30 * s, y + 190 * s),
                    fill("#6f7884", shader=lin((0, y), (0, y + 190 * s), ["#7f8894", "#5a626c"])))
        for sd in (-1, 1):
            cv.drawRect(skia.Rect.MakeLTRB(x + sd * (w / 2 - 34 * s) - 7 * s, y + 16 * s,
                                           x + sd * (w / 2 - 34 * s) + 7 * s, y + 330 * s), fill("#4a5058"))
    else:
        cv.drawPath(top, fill(col, shader=lin((0, y - d), (0, y), [shade(col, 0.95), shade(col, 1.06)])))
        cv.drawRect(skia.Rect.MakeLTRB(x - w / 2 + 26 * s, y - d - 12 * s, x + w / 2 - 26 * s, y - d),
                    fill(shade(col, 0.78)))


def chair_back(cv, x, fy, s, col="#3f5a7a"):
    """a classroom chair seen from behind, under a student whose face is at fy"""
    for sd in (-1, 1):
        cv.drawRect(skia.Rect.MakeLTRB(x + sd * 120 * s - 9 * s, fy + 300 * s, x + sd * 120 * s + 9 * s, fy + 700 * s),
                    fill("#4a5058"))
    cv.drawPath(rrect(x - 150 * s, fy + 330 * s, 300 * s, 120 * s, 22 * s), fill(col, shader=lin(
        (0, fy + 330 * s), (0, fy + 450 * s), [shade(col, 1.15), shade(col, 0.85)])))
    cv.drawPath(rrect(x - 150 * s, fy + 330 * s, 300 * s, 120 * s, 22 * s), stroke(shade(col, 0.7), 3 * s))


def near_desk(cv, y, items=(), t=0.0, col=WOOD):
    """our own desk across the bottom of the frame (a POV shot)"""
    cv.drawRect(skia.Rect.MakeLTRB(-600, y, W + 600, H + 600), fill(col, shader=lin(
        (0, y), (0, H), [shade(col, 1.08), shade(col, 0.9)])))
    for i in range(9):
        yy = y + 30 + i * 55
        cv.drawLine(-600, yy, W + 600, yy + 10 * math.sin(i), stroke(shade(col, 0.88), 3, a=0.5))
    cv.drawRect(skia.Rect.MakeLTRB(-600, y - 10, W + 600, y + 8), fill(shade(col, 1.15)))
    for fn in items:
        fn(cv, t)


def chalkboard(cv, x0, y0, x1, y1, lines=(), t=0.0, a=1.0, wipe=None):
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 22, y0 - 22, x1 + 22, y1 + 30), fill("#9a7a52"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#2f4a3c", shader=lin((x0, y0), (x1, y1),
                                                                            ["#35523f", "#27402f"])))
    for i in range(7):     # old chalk smudges
        cv.drawPath(ellipse(x0 + (x1 - x0) * hash01(i, 21), y0 + (y1 - y0) * hash01(i, 22), 120, 40),
                    fill("#ffffff", 0.04, blur=30))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 10, y1 + 8, x1 + 10, y1 + 26), fill("#b08a5a"))
    for i, (s_, x, y, sz) in enumerate(lines):
        CF.handwriting(cv, [s_], x, y, HIS_FONT, sz, "#f2f2ea", seed=40 + i, align="center", alpha=0.92 * a)


def wall_clock_r(cv, x, y, r, h, m, a=1.0, sec=None):
    cv.drawCircle(x + 6, y + 8, r, fill("#000", 0.25 * a, blur=10))
    cv.drawCircle(x, y, r, fill("#2a2f38", a))
    cv.drawCircle(x, y, r * 0.88, fill("#fbfaf4", a))
    for k in range(12):
        ang = 2 * math.pi * k / 12
        cv.drawLine(x + math.sin(ang) * r * 0.74, y - math.cos(ang) * r * 0.74, x + math.sin(ang) * r * 0.82,
                    y - math.cos(ang) * r * 0.82, stroke("#2a2f38", r * (0.06 if k % 3 == 0 else 0.03), a=a))
    ha = 2 * math.pi * ((h % 12) + m / 60) / 12
    ma = 2 * math.pi * m / 60
    cv.drawLine(x, y, x + math.sin(ha) * r * 0.45, y - math.cos(ha) * r * 0.45, stroke("#1a1d22", r * 0.08, a=a))
    cv.drawLine(x, y, x + math.sin(ma) * r * 0.68, y - math.cos(ma) * r * 0.68, stroke("#1a1d22", r * 0.05, a=a))
    if sec is not None:
        sa = 2 * math.pi * sec / 60
        cv.drawLine(x - math.sin(sa) * r * 0.15, y + math.cos(sa) * r * 0.15, x + math.sin(sa) * r * 0.76,
                    y - math.cos(sa) * r * 0.76, stroke("#d6333f", r * 0.025, a=a))
    cv.drawCircle(x, y, r * 0.06, fill("#d6333f", a))


def class_rows(view):
    """(desk-top y, scale) per row, back to front"""
    if view == "board":
        return [(1150, 0.40), (1290, 0.55), (1500, 0.76), (1830, 1.05)]
    return [(1000, 0.40), (1150, 0.52), (1350, 0.70), (1660, 0.98)]


def seat_xy(view, row, col, ncols=4):
    y, s = class_rows(view)[row]
    sp = 470 * s
    x = W / 2 + (col - (ncols - 1) / 2) * sp
    return x, y, s


def render_class(R, st, t):
    """the classroom.  st: view ('board': from the back, the students' backs
    and the chalkboard | 'hall': from the front, their faces, the clock on
    the back wall - the exam hall), board (list of (text, x, y, size)),
    clock ((h, m) or fn(t)), people [dict(row, col | x, y, s, who, seed,
    arms, view...)], fill (fill the empty seats with classmates), papers,
    banner, cam, tod ('day' | 'exam'), flash, darken, bg_blur"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    cam = st.get("cam") or WD.Camera()
    view = st.get("view", "board")
    amb = st.get("amb", (1.0, 0.98, 0.95))
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    floor_y = 1060 if view == "board" else 900
    with cam.layer(cv, 1.0), lit(cv, amb, "#fff2d0", 0.25, cam.to_screen(1.0, -100, 200), 1200):
        cv.drawRect(skia.Rect.MakeLTRB(-1200, -800, W + 1200, floor_y), fill("#efe4c8", shader=lin(
            (0, -200), (0, floor_y), ["#f4ead2", "#e2d4b0"])))
        cv.drawRect(skia.Rect.MakeLTRB(-1200, floor_y - 170, W + 1200, floor_y), fill("#b8a888"))
        cv.drawLine(-1200, floor_y - 170, W + 1200, floor_y - 170, stroke("#8a7a5a", 5))
        if view == "board":
            # tall windows at the left with the sun coming in
            for wx in (-420, -150):
                cv.drawRect(skia.Rect.MakeLTRB(wx, 120, wx + 200, 760), fill("#bfe0f4", shader=lin(
                    (0, 120), (0, 760), ["#9ccff0", "#e6f4fa"])))
                cv.drawRect(skia.Rect.MakeLTRB(wx, 120, wx + 200, 760), stroke("#f8f4ea", 14))
                cv.drawLine(wx + 100, 120, wx + 100, 760, stroke("#f8f4ea", 9))
                cv.drawLine(wx, 440, wx + 200, 440, stroke("#f8f4ea", 9))
            chalkboard(cv, 120, 270, 960, 700, st.get("board", []), t)
            clk = st.get("clock", (9, 5))
            clk = clk(t) if callable(clk) else clk
            wall_clock_r(cv, 540, 150, 70, clk[0], clk[1], sec=clk[2] if len(clk) > 2 else None)
            # the door at the right, a poster
            cv.drawRect(skia.Rect.MakeLTRB(1080, 300, 1330, floor_y), fill("#8a6a48"))
            cv.drawRect(skia.Rect.MakeLTRB(1110, 340, 1300, 560), fill("#bcd8e8", 0.8))
            cv.drawPath(rrect(970 + 20, 760, 70, 90, 6), fill("#f2f0e8"))
            # the teacher's desk
            cv.drawRect(skia.Rect.MakeLTRB(640, 820, 990, 1000), fill(WOOD_SH))
            cv.drawRect(skia.Rect.MakeLTRB(630, 800, 1000, 828), fill(WOOD))
            cv.drawPath(rrect(690, 760, 90, 40, 6), fill("#d6333f"))       # an apple, a mug
            cv.drawCircle(860, 780, 22, fill("#c8283a"))
            cv.drawLine(860, 758, 866, 744, stroke("#5a3a1a", 4))
        else:
            # the back wall: windows, the big clock, the banner
            for wx in (-300, 820):
                cv.drawRect(skia.Rect.MakeLTRB(wx, 160, wx + 300, 640), fill("#bfe0f4", shader=lin(
                    (0, 160), (0, 640), ["#9ccff0", "#e6f4fa"])))
                cv.drawRect(skia.Rect.MakeLTRB(wx, 160, wx + 300, 640), stroke("#f8f4ea", 14))
                cv.drawLine(wx + 150, 160, wx + 150, 640, stroke("#f8f4ea", 9))
            clk = st.get("clock", (9, 0))
            clk = clk(t) if callable(clk) else clk
            wall_clock_r(cv, 540, 330, st.get("clock_r", 120), clk[0], clk[1], sec=clk[2] if len(clk) > 2 else None)
            bn = st.get("banner")
            if bn:
                cv.drawPath(rrect(250, 520, 580, 96, 10), fill("#1e2b4e"))
                text(cv, bn, 540, 584, F_XBOLD, 46, "#ffffff")
        cv.drawRect(skia.Rect.MakeLTRB(-1200, floor_y, W + 1200, 3200), fill("#c9c2b0", shader=lin(
            (0, floor_y), (0, 2000), ["#b9b2a0", "#d8d2c2"])))
        for i in range(-6, 12):
            cv.drawLine(W / 2 + i * 60, floor_y, W / 2 + i * 260, 2400, stroke("#a8a290", 2, a=0.5))
    bg = to_bgr_float(s1)
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])

    def draw(c2):
        with cam.layer(c2, 1.0):
            rows = class_rows(view)
            ppl = list(st.get("people", []))
            taken = {(p.get("row"), p.get("col")) for p in ppl if "row" in p}
            if st.get("fill", True):
                for r in range(len(rows)):
                    for cc in range(4):
                        if (r, cc) in taken or (r, cc) in st.get("empty", ()):
                            continue
                        sd = r * 4 + cc + st.get("seed", 0)
                        ex = dict(row=r, col=cc, who="extra", seed=sd,
                                  view="back" if view == "board" else "front",
                                  arms=st.get("extra_arms", "desk" if view == "board" else "write"))
                        ppl.append(ex)
            # per row: back to front
            for r in range(len(rows)):
                y, s = rows[r]
                row_people = [p for p in ppl if p.get("row") == r]
                for p in sorted(row_people, key=lambda d: d.get("col", 0)):
                    x, y_, s_ = seat_xy(view, r, p.get("col", 0))
                    x += p.get("dx", 0.0) * s_
                    fy = y_ - p.get("lift", 330) * s_
                    q = dict(p, t=t + p.get("seed", 0) * 0.37)
                    if view == "board":
                        desk(c2, x, y_ - 40 * s_, s_ * 0.95, "back")
                        if p.get("view", "back") == "back":
                            back_bust(c2, x, fy, s_, q)
                        else:
                            bust(c2, x, fy, s_, q)
                        chair_back(c2, x, fy, s_, col=st.get("chair", "#3f5a7a"))
                    else:
                        bust(c2, x, fy, s_, q)
                        desk(c2, x, y_, s_, "front", paper=st.get("papers", True), t=t)
            for p in st.get("free", []):        # anyone placed by hand (x, y, s)
                q = dict(p, t=t)
                (back_bust if p.get("view") == "back" else bust)(c2, p["x"], p["y"], p["s"], q)
                if p.get("desk"):
                    desk(c2, p["x"], p["y"] + p.get("desk_dy", 330) * p["s"], p["s"] * p.get("desk_s", 1.0),
                         p.get("desk"), paper=True)
            if st.get("near_desk"):
                near_desk(c2, st["near_desk"], st.get("desk_items", ()), t)
            for fn in st.get("extra", []):
                fn(c2, t)
    fg = _people_layer(draw, amb, 0.2, (100, 300))
    img = over_premul(bg, fg)
    return _finish(img, st, t, cam)


# ================================================================= the library at night
LAMP_GREEN, LAMP_GREEN_SH, LAMP_GREEN_HI = "#2f7a52", "#1c4e33", "#5aa87a"
TABLE_Y = 1250.0     # the near edge of their table's top (table view)


def pendant(cv, x, y, s, on=1.0, tag=False, t=0.0, cord_top=-600, tag_k=1.0, since=False):
    """a green enamel pendant lamp, (x, y) the rim's centre; on (0..1)"""
    cv.drawLine(x, cord_top, x, y - 80 * s, stroke("#1a1c20", 4 * s + 1))
    cv.drawPath(rrect(x - 14 * s, y - 96 * s, 28 * s, 26 * s, 6 * s), fill("#b8962a"))
    dome = skia.Path()
    dome.moveTo(x - 110 * s, y)
    dome.cubicTo(x - 100 * s, y - 60 * s, x - 50 * s, y - 84 * s, x, y - 84 * s)
    dome.cubicTo(x + 50 * s, y - 84 * s, x + 100 * s, y - 60 * s, x + 110 * s, y)
    dome.close()
    cv.drawPath(dome, fill(LAMP_GREEN, shader=lin((x - 110 * s, 0), (x + 110 * s, 0),
                                                 [LAMP_GREEN_SH, LAMP_GREEN_HI, LAMP_GREEN, LAMP_GREEN_SH],
                                                 [0, 0.35, 0.6, 1])))
    cv.drawPath(ellipse(x, y, 110 * s, 16 * s), fill("#f2ead0" if on > 0.5 else "#6a6a5a"))
    if on > 0:
        cv.drawPath(ellipse(x, y + 4 * s, 40 * s, 14 * s), fill("#fff6c0", on))
        cv.drawCircle(x, y + 4 * s, 70 * s, fill("#ffe08a", 0.6 * on, blur=30 * s))
    else:
        cv.drawPath(ellipse(x, y + 4 * s, 34 * s, 12 * s), fill("#4a4a40"))
    if tag:
        sw = math.sin(t * 1.7) * 6
        with Xf(cv, x + 80 * s, y + 4 * s, rot=sw):
            cv.drawLine(0, 0, 0, 70 * s * tag_k, stroke("#e8e0c8", 2 * s))
            with Xf(cv, 0, 70 * s * tag_k, rot=-4):
                th = 92 if since else 62
                cv.drawPath(rrect(-62 * s, 0, 124 * s, th * s, 6 * s), fill("#f6f0dc"))
                cv.drawPath(rrect(-62 * s, 0, 124 * s, th * s, 6 * s), stroke("#b8a888", 2 * s))
                cv.drawCircle(0, 9 * s, 4 * s, fill("#8a7a5a"))
                text(cv, "OUT OF", 0, 32 * s, F_XBOLD, 17 * s, "#c8283a")
                text(cv, "ORDER", 0, 52 * s, F_XBOLD, 17 * s, "#c8283a")
                if since:
                    CF.handwriting(cv, ["since 2022"], 0, 82 * s, HIS_FONT, 18 * s, "#5a5a6a", seed=4,
                                   align="center")


def light_cone(cv, x, y, s, on=1.0, floor=None):
    """the warm light falling from a lamp at (x, y) (additive layer)"""
    if on <= 0:
        return
    fy = floor if floor is not None else y + 520 * s
    p = poly([(x - 90 * s, y), (x + 90 * s, y), (x + 330 * s, fy), (x - 330 * s, fy)])
    cv.drawPath(p, fill("#ffd890", 0.14 * on, blur=26 * s, shader=lin((0, y), (0, fy), ["#ffe6a0", "#ffc870"])))
    cv.drawPath(ellipse(x, fy, 330 * s, 60 * s), fill("#ffd890", 0.28 * on, blur=30 * s))


def bookshelf(cv, x0, x1, y0, y1, seed=0, a=1.0):
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#3a2416"))
    rows = int((y1 - y0) // 150)
    cols = ["#7a2a26", "#2a4a6a", "#3a5a3a", "#8a6a2a", "#5a3a5a", "#9a4a2a", "#2a3a4a", "#c8b088", "#4a2a1a"]
    for r in range(rows):
        sy = y0 + 20 + r * 150
        x = x0 + 16
        i = 0
        while x < x1 - 30:
            bw = 16 + 18 * hash01(seed, r, i, 1)
            bh = 92 + 32 * hash01(seed, r, i, 2)
            col = cols[int(hash01(seed, r, i, 3) * len(cols))]
            if hash01(seed, r, i, 4) < 0.08:        # a leaning book
                with Xf(cv, x + bw, sy + 124, rot=-14):
                    cv.drawRect(skia.Rect.MakeLTRB(-bw, -bh, 0, 0), fill(col))
                x += bw + 24
            else:
                cv.drawRect(skia.Rect.MakeLTRB(x, sy + 124 - bh, x + bw, sy + 124), fill(col))
                cv.drawLine(x + 3, sy + 124 - bh + 14, x + bw - 3, sy + 124 - bh + 14, stroke("#e8d8a8", 2, a=0.5))
                x += bw + 1.5
            i += 1
        cv.drawRect(skia.Rect.MakeLTRB(x0, sy + 124, x1, sy + 140), fill("#5a3a22"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x0 + 14, y1), fill("#4a2e1c"))
    cv.drawRect(skia.Rect.MakeLTRB(x1 - 14, y0, x1, y1), fill("#4a2e1c"))


def lib_table(cv, x, y, s, front=True):
    """a long library table, front on; (x, y) the middle of the top's near edge"""
    w = 1080 * s
    cv.drawPath(poly([(x - w / 2 + 30 * s, y - 70 * s), (x + w / 2 - 30 * s, y - 70 * s), (x + w / 2, y),
                      (x - w / 2, y)]), fill("#8a5a34", shader=lin((0, y - 70 * s), (0, y), ["#9a6a40", "#7a4c2a"])))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y, x + w / 2, y + 22 * s), fill("#5a361c"))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2 + 20 * s, y + 22 * s, x + w / 2 - 20 * s, y + 110 * s), fill("#6a4226"))
    for sd in (-1, 1):
        cv.drawRect(skia.Rect.MakeLTRB(x + sd * (w / 2 - 50 * s) - 18 * s, y + 22 * s, x + sd * (w / 2 - 50 * s) + 18 * s,
                                       y + 330 * s), fill("#4a2c16"))


def lib_book(cv, x, y, s, col="#2a4a6a", open_=False, rot=0.0, h=1):
    """a book (or a stack of h books) lying on a table, (x, y) its front bottom"""
    with Xf(cv, x, y, rot=rot):
        if open_:
            cv.drawPath(poly([(-120 * s, 0), (0, 10 * s), (120 * s, 0), (104 * s, -40 * s), (0, -34 * s),
                              (-104 * s, -40 * s)]), fill("#f4ecd8"))
            cv.drawLine(0, 10 * s, 0, -34 * s, stroke("#c8b898", 2 * s))
            for k in range(3):
                cv.drawLine(-90 * s, (-28 + 8 * k) * s, -16 * s, (-26 + 8 * k) * s, stroke("#9a9080", 1.5 * s, a=0.6))
                cv.drawLine(16 * s, (-26 + 8 * k) * s, 90 * s, (-28 + 8 * k) * s, stroke("#9a9080", 1.5 * s, a=0.6))
        else:
            cols = [col, "#7a2a26", "#3a5a3a", "#8a6a2a"]
            for k in range(h):
                yy = -k * 26 * s
                dx = (hash01(k, 3) - 0.5) * 20 * s
                cv.drawRect(skia.Rect.MakeLTRB(-100 * s + dx, yy - 26 * s, 100 * s + dx, yy), fill(cols[k % 4]))
                cv.drawRect(skia.Rect.MakeLTRB(-96 * s + dx, yy - 20 * s, 96 * s + dx, yy - 6 * s), fill("#f2ead6"))
                cv.drawRect(skia.Rect.MakeLTRB(-100 * s + dx, yy - 26 * s, -86 * s + dx, yy), fill(shade(cols[k % 4], 0.7)))


def render_library(R, st, t):
    """the school library at night.  st: view ('table' | 'wide' | 'side'),
    people [bust dicts with x, y, s] (behind their table), lamp (their lamp:
    0..1 lit; default dark), tag (the OUT OF ORDER tag), others (0..1: the
    other lamps), clock ((h, m) or fn(t)), items [fn(cv, t)] on the table,
    moon_x, cam, sepia (the flashback), flash, darken"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    cam = st.get("cam") or WD.Camera()
    view = st.get("view", "table")
    others = st.get("others", 1.0)
    ours = st.get("lamp", 0.0)
    ours = ours(t) if callable(ours) else ours
    amb = st.get("amb", (0.62, 0.66, 0.86))
    wide = view == "wide"
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    horizon = 1000.0
    with cam.layer(cv, 1.0), lit(cv, amb, "#ffd890", 0.0, (540, 300), 900):
        cv.save()
        if wide:     # the back wall further away
            cv.translate(540, 760)
            cv.scale(0.52, 0.52)
            cv.translate(-540, -horizon)
        cv.drawRect(skia.Rect.MakeLTRB(-1600, -1200, W + 1600, horizon), fill("#4a3a3a"))
        # the window: night sky and the moon
        wx0, wx1, wy0, wy1 = 360.0, 720.0, 140.0, 880.0
        win = skia.Path()
        win.moveTo(wx0, wy1)
        win.lineTo(wx0, wy0 + 180)
        win.arcTo(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy0 + 360), 180, 180, False)
        win.lineTo(wx1, wy1)
        win.close()
        cv.drawPath(win, fill("#1a2450", shader=lin((0, wy0), (0, wy1), ["#141c44", "#34407a"])))
        cv.save()
        cv.clipPath(win, skia.ClipOp.kIntersect, True)
        mx = st.get("moon_x", 610)
        mx = mx(t) if callable(mx) else mx
        N.moon_icon(cv, mx, 330, 54, col="#f4eed0")
        cv.drawCircle(mx, 330, 110, fill("#f4eed0", 0.15, blur=40))
        for i in range(14):
            cv.drawCircle(wx0 + 360 * hash01(i, 61), wy0 + 600 * hash01(i, 62), 2.2, fill("#ffffff", 0.7))
        for i in range(5):     # the roofs of the town
            bx = wx0 - 20 + i * 90
            cv.drawRect(skia.Rect.MakeLTRB(bx, 700 + 60 * hash01(i, 63), bx + 80, wy1), fill("#0e1230"))
            if hash01(i, 64) > 0.4:
                cv.drawRect(skia.Rect.MakeXYWH(bx + 26, 760 + 40 * hash01(i, 65), 14, 18), fill("#ffd060", 0.8))
        cv.restore()
        cv.drawPath(win, stroke("#5a4030", 22))
        cv.drawLine((wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1, stroke("#5a4030", 10))
        cv.drawLine(wx0, 520, wx1, 520, stroke("#5a4030", 10))
        # moonlight on the floor
        bookshelf(cv, -1200, 320, -200, horizon, seed=1)
        bookshelf(cv, 760, 2280, -200, horizon, seed=2)
        cv.drawPath(rrect(-60, 22, 300, 64, 8), fill("#2a1c14"))
        text(cv, "QUIET PLEASE", 90, 66, F_XBOLD, 30, "#e8d8a8")
        clk = st.get("clock")
        if clk:
            clk = clk(t) if callable(clk) else clk
            wall_clock_r(cv, 840, 140, 60, clk[0], clk[1])
        cv.drawRect(skia.Rect.MakeLTRB(-1600, horizon, W + 1600, 4000), fill("#6a4a32", shader=lin(
            (0, horizon), (0, 2400), ["#5a3e2a", "#7a5638"])))
        for i in range(-10, 18):
            cv.drawLine(W / 2 + i * 70, horizon, W / 2 + i * 300, 3000, stroke("#4a3020", 2, a=0.5))
        cv.drawPath(poly([(wx0, horizon), (wx1, horizon), (wx1 + 300, 2000), (wx0 - 300, 2000)]),
                    fill("#b0c0ff", 0.07, blur=40))
        cv.restore()
    bg = to_bgr_float(s1)
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])

    # tables, lamps and people
    lamps = []     # (x, y, s, on, floor) for the light pass

    def draw(c2):
        with cam.layer(c2, 1.0):
            if wide:
                rows = [(1010, 0.26), (1090, 0.33), (1200, 0.43), (1360, 0.57), (1600, 0.76)]
                ours_at = st.get("ours_at", (3, 2))
                for r, (ty, s) in enumerate(rows):
                    n = 5
                    sp = 1250 * s
                    for k in range(-1, n + 1):
                        x = W / 2 + (k - (n - 1) / 2 + (0.5 if r == len(rows) - 1 else 0.0)) * sp
                        if x < -700 or x > W + 700:
                            continue
                        is_ours = (r, k) == tuple(ours_at)
                        on = ours if is_ours else others
                        ly = ty - 560 * s
                        pendant(c2, x, ly, s, on=on, tag=is_ours and st.get("tag", True), t=t, cord_top=-1200)
                        if is_ours:
                            for p in st.get("people", []):
                                bust(c2, x + p.get("dx", 0) * s, ty - 330 * s * 0.95, s * 0.95,
                                     dict(p, t=t, s=None))
                        lib_table(c2, x, ty, s)
                        if not is_ours and hash01(r, k, 9) > 0.5:
                            lib_book(c2, x + (hash01(r, k, 8) - 0.5) * 600 * s, ty - 30 * s, s, h=1 + int(hash01(r, k, 7) * 3))
                        lamps.append((x, ly, s, on, ty - 30 * s))
            else:
                # tables further back (empty, lit)
                for bx, by, bs in ((-140, 1060, 0.42), (1220, 1060, 0.42)):
                    if view == "side":
                        continue
                    ly = by - 560 * bs
                    pendant(c2, bx, ly, bs, on=others, t=t, cord_top=-600)
                    lib_table(c2, bx, by, bs)
                    lamps.append((bx, ly, bs, others, by - 30 * bs))
                ly = TABLE_Y - 680
                pendant(c2, 540, ly, 0.95, on=ours, tag=st.get("tag", True), t=t, cord_top=-900)
                lamps.append((540, ly, 0.95, ours, TABLE_Y - 30))
                for p in st.get("people", []):
                    if p.get("free"):
                        continue
                    bust(c2, p.get("x", 300), p.get("y", 930), p.get("s", 0.9), dict(p, t=t))
                lib_table(c2, 540, TABLE_Y, 1.1)
                for fn in st.get("items", []):
                    fn(c2, t)
                for p in st.get("people", []):
                    if p.get("free"):
                        bust(c2, p.get("x", 300), p.get("y", 930), p.get("s", 0.9), dict(p, t=t))
            for fn in st.get("extra", []):
                fn(c2, t)
    fg = _people_layer(draw, st.get("amb_people", (0.86, 0.86, 0.96)), 0.0)
    img = over_premul(bg, fg)
    # the light: warm cones and pools
    s3 = new_surface()
    c3 = s3.getCanvas()
    c3.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c3, 1.0):
        for (x, y, s, on, fl) in lamps:
            light_cone(c3, x, y, s, on, floor=fl)
        if not wide:
            c3.drawPath(poly([(380, 160), (700, 160), (1000, 1900), (100, 1900)]), fill("#a8b8ff", 0.05, blur=40))
    img = img + to_bgra_float(s3)[..., :3] * 0.9
    return _finish(img, st, t, cam)


# ================================================================= graduation
def curtain(cv, x0, x1, y0, y1, col="#8a1420", folds=14, t=0.0, a=1.0):
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill(col, a))
    w = (x1 - x0) / folds
    for i in range(folds):
        x = x0 + i * w
        cv.drawRect(skia.Rect.MakeLTRB(x, y0, x + w, y1), fill("#000", a, shader=lin(
            (x, 0), (x + w, 0), [(0, 0, 0, 0.35), (255, 255, 255, 0.0), (255, 200, 200, 0.10), (0, 0, 0, 0.35)],
            [0, 0.35, 0.55, 1])))


def podium(cv, x, y, s, crest=True):
    """a lectern, (x, y) the middle of its top front edge"""
    w, h = 300 * s, 420 * s
    cv.drawPath(poly([(x - w / 2 - 20 * s, y - 30 * s), (x + w / 2 + 20 * s, y - 30 * s), (x + w / 2 + 26 * s, y),
                      (x - w / 2 - 26 * s, y)]), fill("#7a4a26"))
    cv.drawPath(poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 20 * s, y + h), (x - w / 2 + 20 * s, y + h)]),
                fill("#6a3e1e", shader=lin((x - w / 2, 0), (x + w / 2, 0), ["#5a3216", "#8a5630", "#5a3216"])))
    if crest:
        cy = y + h * 0.42
        cv.drawPath(poly([(x - 70 * s, cy - 80 * s), (x + 70 * s, cy - 80 * s), (x + 70 * s, cy + 10 * s),
                          (x, cy + 80 * s), (x - 70 * s, cy + 10 * s)]), fill(GOWN))
        cv.drawPath(poly([(x - 70 * s, cy - 80 * s), (x + 70 * s, cy - 80 * s), (x + 70 * s, cy + 10 * s),
                          (x, cy + 80 * s), (x - 70 * s, cy + 10 * s)]), stroke(GOLD, 6 * s))
        cv.drawPath(B.star_path(x, cy - 10 * s, 30 * s), fill(GOLD))


def mic(cv, x, y, s, base_y=None):
    """a microphone on a gooseneck, its head at (x, y)"""
    by = base_y if base_y is not None else y + 120 * s
    p = skia.Path()
    p.moveTo(x + 40 * s, by)
    p.quadTo(x + 50 * s, y + 30 * s, x + 6 * s, y + 14 * s)
    cv.drawPath(p, stroke("#2a2c30", 8 * s))
    with Xf(cv, x, y, rot=-20):
        cv.drawPath(rrect(-16 * s, -30 * s, 32 * s, 52 * s, 16 * s), fill("#3a3c42"))
        for k in range(4):
            cv.drawLine(-14 * s, (-20 + 9 * k) * s, 14 * s, (-20 + 9 * k) * s, stroke("#6a6c72", 2 * s))


def flying_cap(cv, x, y, s, rot, tassel=GOLD):
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(poly([(-90, 0), (0, -34), (90, 0), (0, 34)]), fill(GOWN_HI))
        cv.drawPath(poly([(-90, 0), (0, -34), (90, 0), (0, 34)]), stroke(GOWN_SH, 3))
        cv.drawPath(rrect(-46, 6, 92, 40, 10), fill(GOWN))
        cv.drawCircle(0, 0, 7, fill(tassel))
        cv.drawLine(0, 0, 60, 30, stroke(tassel, 4))
        cv.drawPath(rrect(54, 28, 14, 30, 4), fill(tassel))


def render_stage(R, st, t):
    """graduation.  st: view ('hall': from the audience, the stage beyond the
    caps | 'podium': her at the lectern | 'crowd': from the stage, the
    classmates' faces), speaker (bust dict at the podium), walker (figure dict
    on the stage), people [bust dicts with row, col] for the crowd, leo (dict:
    his place in the front row), toss (seconds since the caps flew, or None),
    spot (0..1), banner, cam, confetti, flash, darken"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    cam = st.get("cam") or WD.Camera()
    view = st.get("view", "hall")
    amb = st.get("amb", (0.8, 0.78, 0.86))
    spot = st.get("spot", 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0), lit(cv, amb, "#fff0c8", 0.0, (540, 300), 900):
        if view in ("hall", "podium"):
            stage_y = 1000.0 if view == "hall" else 2400.0
            curtain(cv, -1200, W + 1200, -800, stage_y, folds=26)
            # the side curtains, the valance and the banner
            curtain(cv, -1200, -60, -800, stage_y, col="#6a0e18", folds=8)
            curtain(cv, W + 60, W + 1200, -800, stage_y, col="#6a0e18", folds=8)
            for i in range(-8, 14):
                cx = i * 120
                cv.drawPath(ellipse(cx, 40, 70, 60), fill("#7a1018"))
            by = 170 if view == "hall" else 120
            bs = 1.0 if view == "hall" else 1.25
            cv.drawPath(rrect(540 - 400 * bs, by, 800 * bs, 150 * bs, 14), fill(GOWN))
            cv.drawPath(rrect(540 - 400 * bs, by, 800 * bs, 150 * bs, 14), stroke(GOLD, 6))
            text(cv, st.get("banner", "CLASS OF 2026"), 540, by + 102 * bs, F_XBOLD, 78 * bs, GOLD)
            for sd in (-1, 1):
                cv.drawPath(B.star_path(540 + sd * 340 * bs, by + 76 * bs, 22 * bs), fill(GOLD))
            if view == "hall":
                cv.drawRect(skia.Rect.MakeLTRB(-1200, stage_y, W + 1200, stage_y + 160), fill("#8a5a34", shader=lin(
                    (0, stage_y), (0, stage_y + 160), ["#9a6a40", "#7a4c2a"])))
                for i in range(12):
                    cv.drawLine(-1200, stage_y + 14 * i, W + 1200, stage_y + 14 * i, stroke("#6a4022", 1.5, a=0.4))
                cv.drawRect(skia.Rect.MakeLTRB(-1200, stage_y + 160, W + 1200, stage_y + 300), fill("#2a1a12"))
                cv.drawRect(skia.Rect.MakeLTRB(-1200, stage_y + 300, W + 1200, 4000), fill("#1a1620"))
                # flowers along the apron
                for i in range(9):
                    fx = 40 + i * 125
                    cv.drawPath(ellipse(fx, stage_y + 160, 50, 30), fill("#2a5a2a"))
                    for k in range(5):
                        cv.drawCircle(fx - 30 + 15 * k, stage_y + 140 - 10 * (k % 2), 12,
                                      fill(("#ffffff", GOLD, "#f2a0b0")[(i + k) % 3]))
        else:   # the crowd: the back of the auditorium
            cv.drawRect(skia.Rect.MakeLTRB(-1200, -800, W + 1200, 4000), fill("#2a2434", shader=lin(
                (0, 0), (0, 1400), ["#1a1622", "#3a3044"])))
            for i in range(6):        # balcony lights
                cv.drawCircle(-100 + i * 260, 300, 14, fill("#ffe6a8"))
                cv.drawCircle(-100 + i * 260, 300, 50, fill("#ffe6a8", 0.25, blur=20))
            cv.drawRect(skia.Rect.MakeLTRB(-1200, 340, W + 1200, 380), fill("#4a3a2a"))
            cv.drawPath(rrect(860, 140, 120, 50, 6), fill("#1a8a3a"))
            text(cv, "EXIT", 920, 178, F_XBOLD, 32, "#ffffff")
    bg = to_bgr_float(s1)
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])
    toss = st.get("toss")
    caps_fly = []

    def draw(c2):
        with cam.layer(c2, 1.0):
            if view == "hall":
                pk = st.get("podium_x", 680)
                w = st.get("walker")
                if w and w.get("behind_podium"):
                    figure(c2, w["x"], w.get("y", 640), w.get("s", 0.36), dict(w, t=t))
                podium(c2, pk, 760, 0.62)
                mic(c2, pk - 20, 700, 0.62, base_y=760)
                if w and not w.get("behind_podium"):
                    figure(c2, w["x"], w.get("y", 640), w.get("s", 0.36), dict(w, t=t))
                # the audience: three rows of caps and gowns from behind
                rows = [(1330, 0.72, 6), (1560, 0.9, 5), (1830, 1.1, 4)]
                for r, (fy, s, n) in enumerate(rows):
                    sp = 1080 / (n - 0.6)
                    for k in range(n):
                        x = (k + 0.2 + 0.4 * (r % 2)) * sp - sp * 0.3
                        sd = r * 7 + k + 3
                        back_bust(c2, x, fy - 330 * s, s, dict(who="extra", seed=sd, gown=True, cap=True,
                                                                  arms="none", t=t + sd))
            elif view == "podium":
                sp_ = dict(st.get("speaker", {}), t=t)
                bust(c2, sp_.get("x", 540), sp_.get("y", 700), sp_.get("s", 1.3), sp_)
                podium(c2, 540, 1300, 1.9)
                mic(c2, 610, 900, 1.2, base_y=1250)
            else:     # the crowd
                rows = [(820, 0.48, 6), (1060, 0.62, 5), (1360, 0.8, 4), (1760, 1.05, 3)]
                leo = st.get("leo")
                lr, lc = (leo.get("row", 3), leo.get("col", 1)) if leo else (-1, -1)
                lx_ = None
                for r, (fy, s, n) in enumerate(rows):
                    sp = 1080 / (n - 0.5)
                    for k in range(n):
                        x = (k + 0.25 + 0.3 * (r % 2)) * sp - sp * 0.25 + (0.0 if r < 3 else 60)
                        if r == lr and k == lc:
                            lx_ = (x, fy - 330 * s, s)
                    for k in range(n):
                        x = (k + 0.25 + 0.3 * (r % 2)) * sp - sp * 0.25 + (0.0 if r < 3 else 60)
                        y = fy - 330 * s
                        sd = r * 9 + k + 11
                        if r == lr and k == lc:
                            q = dict(leo, who="leo", gown=True, t=t)
                        else:
                            q = dict(who="extra", seed=sd, gown=True, t=t + sd * 0.7, smile=0.3)
                            lt = st.get("look_at_leo", 0.0)
                            if lt > 0 and lx_ is not None and abs(r - lr) <= 1:
                                d = clamp((lx_[0] - x) / 400, -1, 1)
                                q.update(turn=d * 0.45 * lt, look=d * 0.9 * lt, smile=0.3 + 0.5 * lt,
                                         mouth=0.5 * lt * (hash01(sd, 4) > 0.5), brow_up=0.6 * lt)
                            q.update(st.get("crowd_over", {}))
                            if toss is not None:
                                q.update(arms="cheer", k=clamp(toss * 3), smile=0.9, mouth=0.6)
                        capped = toss is None or toss < 0.12 * hash01(sd, 2)
                        q["cap"] = q.get("cap", True) and capped
                        if not capped:
                            caps_fly.append((x, y - 110 * s, s, sd))
                        bust(c2, x, y + (math.sin(t * 9 + sd) * 8 * s if toss is not None else 0), s, q)
                # the thrown caps
                if toss is not None:
                    for (x, y, s, sd) in caps_fly:
                        tt = toss - 0.12 * hash01(sd, 2)
                        vy = 1900 + 700 * hash01(sd, 3)
                        cy = y - vy * tt + 900 * tt * tt
                        cx = x + (hash01(sd, 5) - 0.5) * 500 * tt
                        flying_cap(c2, cx, cy, s * 1.1, rot=tt * (300 + 300 * hash01(sd, 6)) * (1 if sd % 2 else -1))
            for fn in st.get("extra", []):
                fn(c2, t)
    fg = _people_layer(draw, st.get("amb_people", (0.92, 0.9, 0.95)), 0.0)
    img = over_premul(bg, fg)
    # the spotlight and the confetti
    s3 = new_surface()
    c3 = s3.getCanvas()
    c3.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c3, 1.0):
        if spot > 0 and view == "hall":
            px = st.get("spot_x", st.get("podium_x", 680))
            c3.drawPath(poly([(px - 60, -200), (px + 60, -200), (px + 240, 1000), (px - 240, 1000)]),
                        fill("#fff2c8", 0.14 * spot, blur=30))
            c3.drawPath(ellipse(px, 1010, 260, 50), fill("#fff2c8", 0.3 * spot, blur=20))
        if spot > 0 and view == "podium":
            c3.drawCircle(540, 760, 520, fill("#fff2c8", 0.16 * spot, blur=140))
    img = img + to_bgra_float(s3)[..., :3]
    if view == "podium" and spot > 0:     # the rest of the room falls away
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        v = 1 - 0.45 * spot * np.clip((((xx - 540) / 700) ** 2 + ((yy - 820) / 1000) ** 2), 0, 1)
        img = img * v[..., None]
    return _finish(img, st, t, cam)


# ================================================================= inserts
RED_INK = "#d0202c"
N.NOTE_COL["iris"] = ("#ffb3c6", "#f797b0", "#8a1f3a", HER_FONT)
N.NOTE_COL["leo"] = ("#a6d4f6", "#8cc2ea", "#1d2c52", HIS_FONT)


def wood_bg(cv, col="#b98a58", seed=0):
    cv.drawRect(skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), fill(col, shader=lin(
        (0, 0), (W, H), [shade(col, 1.08), shade(col, 0.88)])))
    for i in range(46):
        y = -800 + i * 80 + 30 * hash01(i, seed)
        p = skia.Path()
        p.moveTo(-800, y)
        for k in range(1, 9):
            p.lineTo(-800 + k * 340, y + 18 * math.sin(k * 1.3 + i))
        cv.drawPath(p, stroke(shade(col, 0.82), 3 + 3 * hash01(i, 2), a=0.45))


def cork_bg(cv):
    cv.drawRect(skia.Rect.MakeLTRB(-800, -800, W + 800, H + 800), fill("#c4945a"))
    for i in range(900):
        cv.drawCircle(-200 + 1500 * hash01(i, 71), -200 + 2400 * hash01(i, 72), 2 + 3 * hash01(i, 73),
                      fill(("#a87840", "#d8ac70", "#8a5e30")[i % 3], 0.55))


def red_circle(cv, x, y, rx, ry, k, w=9, col=RED_INK, seed=0):
    """a hand-drawn red pen circle, drawn as far as k (0..1)"""
    if k <= 0:
        return
    p = skia.Path()
    n = 40
    for i in range(int(n * min(1.0, k) * 1.12) + 1):
        u = i / n
        ang = -2.2 + u * 2 * math.pi * 1.06
        rr = 1 + 0.05 * math.sin(u * 7 + seed)
        px, py = x + rx * rr * math.cos(ang), y + ry * rr * math.sin(ang)
        if i == 0:
            p.moveTo(px, py)
        else:
            p.lineTo(px, py)
    cv.drawPath(p, stroke(col, w))


def tick(cv, x, y, s, col=RED_INK, a=1.0):
    p = skia.Path()
    p.moveTo(x - 14 * s, y)
    p.lineTo(x - 2 * s, y + 14 * s)
    p.lineTo(x + 22 * s, y - 18 * s)
    cv.drawPath(p, stroke(col, 5 * s, a=a))


def cross(cv, x, y, s, col=RED_INK, a=1.0):
    cv.drawLine(x - 14 * s, y - 14 * s, x + 14 * s, y + 14 * s, stroke(col, 5 * s, a=a))
    cv.drawLine(x + 14 * s, y - 14 * s, x - 14 * s, y + 14 * s, stroke(col, 5 * s, a=a))


def test_paper(cv, x, y, sc, who="iris", score="98", subject="BIOLOGY - TEST 1", circle_k=1.0, rot=-3.0,
               grade=None, star=False, wrong=(4,), name=None, score_k=1.0, erase=False, a=1.0, nq=6):
    """a marked test: the name in the student's hand, ticks, the red score
    circled.  (x, y) its centre, 760 x 1000 at sc 1"""
    font = HER_FONT if who == "iris" else HIS_FONT
    ink = "#22314f"
    w, h = 760, 1000
    with Xf(cv, x, y, rot=rot, s=sc):
        cv.drawPath(rrect(-w / 2 + 14, -h / 2 + 20, w, h, 6), fill("#000", 0.35 * a, blur=20))
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 6), fill("#fbfaf5", a))
        text(cv, subject, -w / 2 + 50, -h / 2 + 90, F_XBOLD, 34, "#2a2f3a", a=a, align="left")
        text(cv, "NAME:", -w / 2 + 50, -h / 2 + 170, F_BOLD, 28, "#5a606a", a=a, align="left")
        cv.drawLine(-w / 2 + 150, -h / 2 + 176, 40, -h / 2 + 176, stroke("#9aa0aa", 2, a=a))
        CF.handwriting(cv, [name or ("Iris Bell" if who == "iris" else "Leo Hart")], -w / 2 + 160, -h / 2 + 166,
                       font, 50, ink, seed=3, alpha=a)
        for q in range(nq):
            qy = -h / 2 + 280 + q * 112
            text(cv, f"{q + 1}.", -w / 2 + 50, qy, F_BOLD, 28, "#5a606a", a=a, align="left")
            cv.drawLine(-w / 2 + 100, qy + 6, w / 2 - 140, qy + 6, stroke("#c8ccd4", 2, a=a))
            L = 180 + 200 * hash01(q, 5, ord(who[0]))
            cv.drawLine(-w / 2 + 110, qy - 8, -w / 2 + 110 + L, qy - 8, stroke(ink, 4, a=0.75 * a))
            if erase and q == nq - 1:     # an answer rubbed out and written again (wrong)
                cv.drawPath(rrect(-w / 2 + 100, qy - 40, L + 60, 50, 12), fill("#e8e4dc", 0.9 * a))
                cv.drawLine(-w / 2 + 110, qy - 14, -w / 2 + 110 + L * 0.8, qy - 10, stroke("#b8b4ac", 3, a=0.6 * a))
                CF.handwriting(cv, ["(B)"], -w / 2 + 130, qy - 4, font, 44, ink, seed=7, alpha=a)
            if q in wrong:
                cross(cv, w / 2 - 90, qy - 10, 1.3, a=a)
            else:
                tick(cv, w / 2 - 90, qy - 8, 1.3, a=a)
        # the score, top right, circled
        if score_k > 0:
            sk = ease_out(clamp(score_k))
            with Xf(cv, w / 2 - 150, -h / 2 + 140, s=lerp(1.8, 1.0, sk), rot=-6):
                CF.handwriting(cv, [score], 0, 40, HIS_FONT, 150, RED_INK, seed=12, align="center", alpha=a * sk)
                red_circle(cv, 0, -10, 130, 96, circle_k, w=8, seed=2)
                if grade:
                    CF.handwriting(cv, [grade], -200, -40, HIS_FONT, 84, RED_INK, seed=13, align="center", alpha=a * sk)
                if star and circle_k >= 1:
                    cv.drawPath(B.star_path(120, -110, 34, rot=10), fill(RED_INK, a * sk))


def lucky_note(cv, x, y, sc, who, lines=("Lucky.",), progress=1e9, rot=-3.0, doodle=None, a=1.0):
    """a small sticky note: hers pink, his blue (with his little lamp doodle)"""
    N.sticky_note(cv, x, y, sc, who, list(lines), progress=progress, rot=rot, sign=False, size=130,
                  line_h=150, alpha=a)
    col, col2, ink, font = N.NOTE_COL[who]
    if doodle and progress >= CF.chars(list(lines)) - 1:
        with Xf(cv, x, y, rot=rot, s=sc):
            if doodle == "lamp":       # a tiny pendant lamp with an X on its bulb
                dx, dy = 210, 230
                cv.drawLine(dx, dy - 120, dx, dy - 50, stroke(ink, 5, a=a))
                lp = skia.Path()
                lp.moveTo(dx - 60, dy)
                lp.quadTo(dx, dy - 90, dx + 60, dy)
                lp.close()
                cv.drawPath(lp, stroke(ink, 5, a=a))
                cross(cv, dx, dy + 20, 0.8, col=ink, a=a)
            elif doodle == "heart":
                hp = skia.Path()
                dx, dy = -230, 230
                hp.moveTo(dx, dy + 30)
                hp.cubicTo(dx - 60, dy - 10, dx - 30, dy - 60, dx, dy - 24)
                hp.cubicTo(dx + 30, dy - 60, dx + 60, dy - 10, dx, dy + 30)
                cv.drawPath(hp, stroke(ink, 5, a=a))
            elif doodle == "angry":
                dx, dy = 220, 230
                cv.drawCircle(dx, dy, 52, stroke(ink, 5, a=a))
                cv.drawLine(dx - 30, dy - 22, dx - 8, dy - 12, stroke(ink, 5, a=a))
                cv.drawLine(dx + 30, dy - 22, dx + 8, dy - 12, stroke(ink, 5, a=a))
                cv.drawLine(dx - 20, dy + 22, dx + 20, dy + 22, stroke(ink, 5, a=a))


def rosette(cv, x, y, s, label="1st", col=BLUE, rot=0.0, a=1.0):
    with Xf(cv, x, y, rot=rot, s=s):
        for sd in (-1, 1):
            cv.drawPath(poly([(sd * 10, 40), (sd * 60, 40), (sd * 70, 220), (sd * 40, 190), (sd * 10, 230)]),
                        fill(shade(col, 0.85), a))
        for i in range(20):
            ang = 2 * math.pi * i / 20
            cv.drawCircle(92 * math.cos(ang), 92 * math.sin(ang), 26, fill(col, a))
        cv.drawCircle(0, 0, 96, fill(shade(col, 0.8), a))
        cv.drawCircle(0, 0, 70, fill(GOLD, a))
        cv.drawCircle(0, 0, 58, stroke("#ffffff", 3, a=0.7 * a))
        text(cv, label, 0, 20, F_XBOLD, 56, "#1a1208", a=a)


def fair_board(cv, x, y, s, title, col, pic="volcano", a=1.0):
    """a tri-fold science fair board standing on a table"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(poly([(-330, -40), (-200, -20), (-200, 420), (-330, 440)]), fill(shade(col, 0.85), a))
        cv.drawPath(poly([(330, -40), (200, -20), (200, 420), (330, 440)]), fill(shade(col, 0.85), a))
        cv.drawRect(skia.Rect.MakeLTRB(-200, -20, 200, 420), fill(col, a))
        cv.drawPath(rrect(-180, 10, 360, 80, 8), fill("#ffffff", a))
        text(cv, title, 0, 66, F_XBOLD, 40, "#1a1d24", a=a)
        cv.drawRect(skia.Rect.MakeLTRB(-150, 120, 150, 330), fill("#f6f4ee", a))
        if pic == "volcano":
            cv.drawPath(poly([(-110, 320), (-20, 170), (20, 170), (110, 320)]), fill("#8a5a34", a))
            for k in range(5):
                cv.drawCircle(-10 + 14 * k - 30, 160 - 14 * (k % 2), 18, fill("#e8502a", a))
        else:
            cv.drawCircle(0, 220, 60, fill(GOLD, a))
            for k in range(8):
                ang = 2 * math.pi * k / 8
                cv.drawLine(80 * math.cos(ang), 220 + 80 * math.sin(ang), 100 * math.cos(ang),
                            220 + 100 * math.sin(ang), stroke(GOLD, 8, a=a))
        for sd in (-1, 1):
            for k in range(4):
                cv.drawLine(sd * 300, 40 + 80 * k, sd * 230, 50 + 80 * k, stroke("#ffffff", 6, a=0.7 * a))


RESULTS = [("IRIS BELL", "99"), ("LEO HART", "98"), ("MAYA OKAFOR", "91"), ("SAM PRICE", "90"), ("JO KIM", "88"),
           ("ALEX REYES", "87")]


def results_sheet(cv, x, y, sc, ks, rot=1.5, hl=0.0, a=1.0):
    """the final ranking pinned on the board; ks: per row reveal (0..1)"""
    w, h = 820, 1100
    with Xf(cv, x, y, rot=rot, s=sc):
        cv.drawPath(rrect(-w / 2 + 16, -h / 2 + 22, w, h, 4), fill("#000", 0.4 * a, blur=20))
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 4), fill("#fbfaf5", a))
        cv.drawCircle(0, -h / 2 + 30, 16, fill("#d0202c", a))
        cv.drawCircle(-4, -h / 2 + 26, 6, fill("#ffffff", 0.6 * a))
        text(cv, "FINAL RANKING", 0, -h / 2 + 140, F_XBOLD, 64, "#1a1d24", a=a)
        text(cv, "CLASS OF 2026", 0, -h / 2 + 200, F_BOLD, 38, "#5a606a", a=a)
        cv.drawLine(-w / 2 + 60, -h / 2 + 240, w / 2 - 60, -h / 2 + 240, stroke("#1a1d24", 4, a=a))
        for i, (nm, sc_) in enumerate(RESULTS):
            k = ks[i] if i < len(ks) else 1.0
            if k <= 0:
                continue
            ry = -h / 2 + 350 + i * 130
            kk = ease_out(clamp(k))
            with Xf(cv, 0, ry, s=lerp(1.9, 1.0, kk)):
                if i == 0 and hl > 0:
                    cv.drawRect(skia.Rect.MakeLTRB(-w / 2 + 40, -62, -w / 2 + 40 + (w - 80) * clamp(hl), 26),
                                fill("#ffe23a", 0.6 * a))
                col = RED if i == 0 else (BLUE if i == 1 else "#2a2f3a")
                text(cv, f"{i + 1}.", -w / 2 + 70, 0, F_XBOLD, 60 if i < 2 else 46, col, a=a * kk, align="left")
                text(cv, nm, -w / 2 + 160, 0, F_XBOLD, 60 if i < 2 else 46, col, a=a * kk, align="left")
                text(cv, sc_, w / 2 - 70, 0, F_XBOLD, 66 if i < 2 else 46, col, a=a * kk, align="right")


NOTE_LINES = ["I only studied so hard", "so I'd have a reason", "to sit next to you", "in the library",
              "every night."]


def his_note(cv, x, y, sc, progress=1e9, rot=-2.0, unfold=1.0, sign=True, a=1.0, lines=NOTE_LINES):
    """his note on torn notebook paper, written as far as progress (characters)"""
    font, ink, paper = HIS_FONT, "#1d2c52", "#f7f5ee"
    w, h = 820, 1060
    ex = lerp(0.5, 1.0, ease_out(clamp(unfold)))
    ey = lerp(0.5, 1.0, ease_out(clamp(unfold * 1.4 - 0.4)))
    with Xf(cv, x, y, rot=rot, s=sc):
        cv.save()
        cv.scale(ex, ey)
        cv.drawRect(skia.Rect.MakeLTRB(-w / 2 + 16, -h / 2 + 22, w / 2 + 16, h / 2 + 22), fill("#000", 0.35 * a, blur=18))
        edge = [(-w / 2 + 6 * (hash01(i, 5) - 0.5) * 2, -h / 2 + h * i / 40) for i in range(41)]
        pts = [(w / 2, -h / 2), (w / 2, h / 2)] + edge[::-1]
        cv.drawPath(poly(pts), fill(paper, a))
        for k in range(18):
            yy = -h / 2 + 130 + k * 52
            cv.drawLine(-w / 2, yy, w / 2, yy, stroke("#9ab3d8", 2, a=0.7 * a))
        cv.drawLine(-w / 2 + 80, -h / 2, -w / 2 + 80, h / 2, stroke("#e29a9a", 2.4, a=0.8 * a))
        for k in range(11):
            cv.drawCircle(-w / 2 + 30, -h / 2 + 60 + k * 90, 9, fill("#d8d4ca", a))
        cv.drawLine(0, -h / 2, 0, h / 2, stroke("#000", 3, a=0.12 * a))
        cv.drawLine(-w / 2, 0, w / 2, 0, stroke("#000", 3, a=0.12 * a))
        cv.restore()
        if unfold > 0.85:
            aa = clamp((unfold - 0.85) / 0.15) * a
            y0 = -h / 2 + 230
            lh = 112
            CF.handwriting(cv, lines, 30, y0, font, 82, ink, progress=progress, line_h=lh, seed=5, align="center",
                           alpha=aa)
            nch = CF.chars(lines)
            if sign and progress >= nch - 3:
                CF.handwriting(cv, ["- Leo"], 170, y0 + len(lines) * lh + 30, font, 76, ink, seed=9, align="center",
                               alpha=aa)
                # the little lamp doodle
                dx, dy = -200, y0 + len(lines) * lh + 10
                cv.drawLine(dx, dy - 90, dx, dy - 40, stroke(ink, 4, a=aa))
                lp = skia.Path()
                lp.moveTo(dx - 50, dy)
                lp.quadTo(dx, dy - 76, dx + 50, dy)
                lp.close()
                cv.drawPath(lp, stroke(ink, 4, a=aa))
                for k in range(3):
                    ang = math.radians(60 + 30 * k)
                    cv.drawLine(dx + 40 * math.cos(ang), dy + 10 + 40 * math.sin(ang), dx + 64 * math.cos(ang),
                                dy + 10 + 64 * math.sin(ang), stroke(ink, 4, a=aa))


SPEECH_OLD = ["...and so, to my teachers,", "to my parents, and to", "everyone in this room:", "thank you."]
SPEECH_NEW = ["To Leo Hart.", "My rival.", "Same table tomorrow?"]


def speech_card(cv, x, y, sc, strike=0.0, progress=0.0, rot=2.0, a=1.0):
    """her speech card: the old ending crossed out (strike 0..1), the new
    one written under it in her hand (progress, characters)"""
    w, h = 900, 1180
    with Xf(cv, x, y, rot=rot, s=sc):
        cv.drawPath(rrect(-w / 2 + 16, -h / 2 + 22, w, h, 10), fill("#000", 0.35 * a, blur=20))
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 10), fill("#fdfbf3", a))
        cv.drawLine(-w / 2, -h / 2 + 120, w / 2, -h / 2 + 120, stroke("#e29a9a", 3, a=a))
        for k in range(14):
            cv.drawLine(-w / 2, -h / 2 + 190 + k * 72, w / 2, -h / 2 + 190 + k * 72, stroke("#b8c8e0", 2, a=0.6 * a))
        text(cv, "SPEECH - p. 4", -w / 2 + 40, -h / 2 + 80, F_BOLD, 34, "#8a909a", a=a, align="left")
        for i, ln in enumerate(SPEECH_OLD):
            yy = -h / 2 + 250 + i * 72
            text(cv, ln, -w / 2 + 50, yy, SERIF_B, 46, "#2a2f3a", a=a, align="left")
            k = clamp(strike * len(SPEECH_OLD) - i)
            if k > 0:
                f = _font(SERIF_B, 46)
                tw = f.measureText(ln)
                p = skia.Path()
                p.moveTo(-w / 2 + 40, yy - 14)
                for j in range(1, 13):
                    u = j / 12 * k
                    p.lineTo(-w / 2 + 40 + (tw + 20) * u, yy - 14 + 9 * math.sin(j * 2.6))
                cv.drawPath(p, stroke(RED_INK, 9, a=a))
        CF.handwriting(cv, SPEECH_NEW, 0, -h / 2 + 700, HER_FONT, 92, "#8a1f3a", progress=progress, line_h=120, seed=21,
                       align="center", alpha=a)


def pass_hands(cv, k, t=0.0, open_k=0.0):
    """his hand (a gown sleeve) from the right passes her a folded note; her
    hand comes in from the left and takes it (k 0..1)"""
    u = ease_io(clamp(k))
    hx = lerp(1500, 1000, u)
    hy = lerp(1080, 1000, u)
    v = ease_out(clamp((k - 0.45) / 0.55))
    if v > 0:       # her hand reaching in from the left, palm up
        ix = lerp(-450, 90, v)
        iy = lerp(1200, 1060, v)
        PP.big_hand(cv, ix, iy, 2.3, rot=80, P=IRIS, curl=0.2 + 0.4 * v, side=-1, view="palm",
                    sleeve=GOWN, sleeve_sh=GOWN_SH, arm_len=1200)
    PP.big_hand(cv, hx, hy, 2.4, rot=-95, P=LEO, curl=0.65, side=1, view="back", sleeve=GOWN, sleeve_sh=GOWN_SH,
                arm_len=1200, thumb=0.6)
    if open_k < 0.5:
        B.folded_note(cv, hx - 330, hy + 20, 3.0, rot=-10, col="#f7f5ee", label="Iris", ink="#1d2c52", font=HIS_FONT)


def scoreboard(cv, x, y, sc, a_score, b_score, pulse_a=0.0, pulse_b=0.0, alpha=1.0, label=None):
    """the score HUD: IRIS (red) vs LEO (blue)"""
    with Xf(cv, x, y, s=sc):
        cv.drawPath(rrect(-330, -60, 660, 120, 60), fill("#000", 0.45 * alpha, blur=14))
        cv.drawPath(rrect(-320, -56, 320, 112, 56), fill(RED, alpha))
        cv.drawRect(skia.Rect.MakeLTRB(-60, -56, 0, 56), fill(RED, alpha))
        cv.drawPath(rrect(0, -56, 320, 112, 56), fill(BLUE, alpha))
        cv.drawRect(skia.Rect.MakeLTRB(0, -56, 60, 56), fill(BLUE, alpha))
        cv.drawPath(poly([(-28, -56), (28, -56), (12, 56), (-44, 56)]), fill("#111318", alpha))
        text(cv, "VS", -8, 14, F_XBOLD, 34, GOLD, a=alpha)
        text(cv, "IRIS", -220, 16, F_XBOLD, 42, "#ffffff", a=alpha)
        text(cv, "LEO", 220, 16, F_XBOLD, 42, "#ffffff", a=alpha)
        for sc_, px, pul in ((a_score, -92, pulse_a), (b_score, 92, pulse_b)):
            sz = 70 * (1 + 0.45 * pul)
            if pul > 0:
                cv.drawCircle(px, 0, 60 + 40 * pul, fill("#ffffff", 0.35 * pul * alpha, blur=16))
            text(cv, str(sc_), px, sz * 0.36, F_XBOLD, sz, "#ffffff", a=alpha, outline="#111318", ow=6)
        if label:
            lw = _font(F_XBOLD, 30).measureText(label) + 44
            cv.drawPath(rrect(-lw / 2, 62, lw, 50, 12), fill("#111318", 0.85 * alpha))
            text(cv, label, 0, 98, F_XBOLD, 30, GOLD, a=alpha)


def broken_pencil_item(x, y, s, snap_fn):
    def fn(cv, t):
        pencil(cv, x, y, s, rot=-10, L=420, snapped=snap_fn(t))
    return fn


# ================================================================= a HUD over any set
def render_hud(R, st, t):
    """st inner (the set's render function) drawn as usual, then st hud
    [fn(cv, t)] on top in screen space (the scoreboard)"""
    img = st["inner"](R, st, t)
    hud = st.get("hud") or []
    if not hud:
        return img
    from toon import over_premul
    s3 = new_surface()
    c3 = s3.getCanvas()
    c3.clear(skia.Color4f(0, 0, 0, 0))
    for fn in hud:
        fn(c3, t)
    return over_premul(img, to_bgra_float(s3))


def render_closeup(R, st, t):
    """a close-up insert (as toon_snow's): st items [fn(cv, t)] drawn through
    cam on a coloured ground, plus amb, key_k, key_at, blur; and this film's
    flash, confetti, sepia, darken"""
    t = st.get("tw", t)
    from toon import lit
    import toon_world as WD
    cam = st.get("cam") or WD.Camera()
    s = new_surface()
    cv = s.getCanvas()
    top, bot = st.get("bg", ("#1a2030", "#0c0f16"))
    cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [top, bot])))
    with cam.layer(cv, 1.0), lit(cv, st.get("amb", (1.0, 1.0, 1.0)), st.get("key", "#ffe2b0"), st.get("key_k", 0.25),
                                 st.get("key_at", (200, 200)), 1600):
        for item in st.get("items", []):
            item(cv, t)
    img = to_bgr_float(s)
    if st.get("blur", 0) > 0.5:
        img = cv2.GaussianBlur(img, (0, 0), st["blur"])
    return _finish(img, st, t, cam)
