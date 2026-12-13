"""Sets, characters and props for "Grandpa's Library Book" (2D, vector,
fully procedural).

Every frame is drawn in code with skia, in the style of the earlier films
(it reuses their renderer, faces and hands).  New here:

  people   Nora (16, the narrator: chestnut waves to her shoulders, a yellow
           clip, a green cardigan over a white tee), Grandma (white bob,
           reading glasses on a chain, a dusty-rose cardigan; the blue scarf
           at the end), and, in 1976, Sam (a shaggy brown 70s cut, a tan
           corduroy jacket, a cream turtleneck, the BLUE SCARF) and June
           (long honey hair parted in the middle, a mustard turtleneck,
           flared jeans).  Grandpa in a photo: grey hair, the same scarf.
  the book an old library copy of Jane Eyre (green cloth, gold title): the
           cover, the open spread with the printed text, pencil underlines
           and margin notes in two hands (his: Caveat, with a little flower;
           hers: Nothing You Could Do, with a little star), page turns, the
           DATE DUE card in its pocket, stamped through 1976
  library  render_library()  a public library in the afternoon: tall
                             windows and sunbeams, dust in the light, shelves
                             of coloured spines, the bottom shelf
  table    render_book()     the book open on a wooden table, close: notes
                             writing themselves, ghost hands from 1976,
                             Grandma's hand turning pages and writing
  kitchen  render_kitchen()  Grandma's kitchen: the fridge with Grandpa's
                             photo (blue scarf) and her list (a star), the
                             table, the teapot
  lounge   render_lounge()   his empty armchair, the scarf over its arm,
                             his photo on the side table
  1976     render_park()     the park with the fountain: Sam waiting in his
                             blue scarf, June walking up
           render_lib76()    the same library in 1976: him on one day, her
                             on another, at the same table (split screen)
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
            "rival", "red-thread"):
    p = os.path.join(ROOT, sub, "tools")
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_bus as B  # noqa: E402
import toon_cafe as CF  # noqa: E402
import toon_chars as C  # noqa: E402
import toon_date as D  # noqa: E402
import toon_night as N  # noqa: E402
import toon_planes as PP  # noqa: E402
import toon_rival as R  # noqa: E402
import toon_snow as S  # noqa: E402
import toon_thread as T  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01, lerp,  # noqa
                      lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P
F_XBOLD, F_BOLD = R.F_XBOLD, R.F_BOLD
FONTS = os.path.join(HERE, "..", "assets", "fonts")
SERIF = os.path.join(FONTS, "CrimsonPro-Regular.ttf")
SERIF_I = os.path.join(FONTS, "CrimsonPro-Italic.ttf")
SERIF_B = os.path.join(FONTS, "CrimsonPro-Bold.ttf")
HAND_SAM = CF.HIS                                            # Caveat
HAND_JUNE = os.path.join(FONTS, "NothingYouCouldDo-Regular.ttf")
PENCIL = "#3e3e48"
SCARF, SCARF_SH, SCARF_HI = "#3f78c8", "#2a5a9e", "#78a6e8"
CLOTH, CLOTH_SH, CLOTH_HI = "#4f7a52", "#3a5c3c", "#6a9468"        # the book's green cloth
GOLD = "#d8b45a"

# ================================================================= people
NORA = dict(C.MAYA, skin="#f5d3bd", skin_sh="#dcae94", skin_dk="#bf8b72", blush="#f2a09a",
            hair="#7a4a2e", hair_hi="#ad7650", hair_sh="#45281a", brow="#5a3520", lash="#2a1810",
            iris_top="#2f5a3e", iris_bot="#7aa070", lips="#d98080", mouth="#5a2a2c",
            cardi="#3f6b4f", cardi_sh="#2c4f39", cardi_hi="#5a8a6a", tee="#f4f1ea", tee_sh="#d9d3c6",
            pants="#3a4a6a", pants_sh="#28344c", shoes="#f0ece4", shoes_sh="#c4beb2", clip="#f2c230",
            sleeve="#3f6b4f", sleeve_sh="#2c4f39")
GRAN = dict(D.ELLIE, hair="#efede9", hair_hi="#ffffff", hair_sh="#bdb6ae", brow="#c4bab0",
            iris_top="#3d5468", iris_bot="#86a0b0",
            cloth="#c98e8e", cloth_sh="#a66c6e", cloth_hi="#e2abab", inner="#f6f1e8", inner_sh="#dcd3c4",
            button="#f6efe2", sleeve="#c98e8e", sleeve_sh="#a66c6e",
            pants="#5f6f8c", pants_sh="#4a5770", shoes="#6a4434", shoes_sh="#4a2e22")
SAM = dict(C.BOY, skin="#efc6a6", skin_sh="#d2a284", skin_dk="#b48266", blush="#ec9a8e",
           hair="#6a4426", hair_hi="#9a6a40", hair_sh="#3a2414", brow="#4a2e1a", lash="#24160e",
           iris_top="#3a2414", iris_bot="#8a6038", lips="#c48070", mouth="#4a2622",
           jacket="#a8743e", jacket_sh="#7e5428", jacket_hi="#c48e54", neck="#ece2cc", neck_sh="#cbbfa4",
           sleeve="#a8743e", sleeve_sh="#7e5428", pants="#5e544a", pants_sh="#433a32", shoes="#5a3a22",
           shoes_sh="#3a2414")
JUNE = dict(C.MAYA, skin="#f3d4bf", skin_sh="#dcae98", skin_dk="#be8c76", blush="#f0a09a",
            hair="#c49a5a", hair_hi="#e6c488", hair_sh="#8a6630", brow="#9a7442", lash="#4a3420",
            iris_top="#3d5468", iris_bot="#86a0b0", lips="#d47e76", mouth="#5a2a2c",
            top="#d89a30", top_sh="#b07a1c", top_hi="#ecba5a", vest="#8a5e3e", vest_sh="#6a4428",
            sleeve="#d89a30", sleeve_sh="#b07a1c", pants="#8a6448", pants_sh="#664632", shoes="#6a3e26",
            shoes_sh="#4a2814")
GPA = dict(SAM, skin="#ecc4a8", skin_sh="#cf9f86", skin_dk="#ae8068", hair="#dcdad6", hair_hi="#ffffff",
           hair_sh="#a8a29a", brow="#d6d2cc", jacket="#2f3e5e", jacket_sh="#1f2a42", jacket_hi="#45567c",
           sleeve="#2f3e5e", sleeve_sh="#1f2a42", neck="#e8e6e0", neck_sh="#c8c4bc")
PALS = {"nora": NORA, "gran": GRAN, "sam": SAM, "june": JUNE, "gpa": GPA}
FEMALE = {"nora", "gran", "june"}


def pal(who, over=None):
    P = dict(PALS[who])
    if over:
        P.update(over)
    return P


# ----------------------------------------------------------------- hair
def _nora_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    t = st.get("t", 0.0)
    sw = math.sin(t * 1.6) * 2.5
    pts = [(-62 + dx, -40), (-74 + dx, 30), (-86 + sw, 110), (-80 + sw, 160), (-40, 150), (40, 150),
           (80 + sw, 160), (86 + sw, 110), (74 + dx, 30), (62 + dx, -40), (dx, -98)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4),
                fill(P["hair_sh"], shader=lin(_P(c, s, 0, -90), _P(c, s, 0, 160), [P["hair"], P["hair_sh"]])))


def _wave_lock(cv, c, s, P, x0, sd, top, bot, sw, w=20, hi_a=0.4):
    """a wavy lock of hair falling from (x0, top) to bot on side sd"""
    pts_o, pts_i = [], []
    n = 6
    for i in range(n + 1):
        u = i / n
        y = lerp(top, bot, u)
        wv = math.sin(u * 7.0 + x0 * 0.05) * 7 * u
        x = x0 + sd * (8 + 22 * u) + wv + sw * u
        pts_o.append((x + sd * w * (1 - 0.5 * u), y))
        pts_i.append((x - sd * w * 0.6 * (1 - 0.3 * u), y))
    pts = pts_o + [(pts_o[-1][0] - sd * 6, bot + 10)] + pts_i[::-1]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4),
                fill(P["hair"], shader=lin(_P(c, s, 0, top), _P(c, s, 0, bot), [P["hair"], P["hair_sh"]])))
    ln = skia.Path()
    ln.moveTo(*_P(c, s, *pts_o[1]))
    for q in pts_o[2:-1]:
        ln.lineTo(*_P(c, s, q[0] - sd * w * 0.5, q[1]))
    cv.drawPath(ln, stroke(P["hair_hi"], 1.4 * s, a=hi_a))


def _nora_hair_front(cv, c, s, P, st):
    """chestnut waves to the shoulders, parted on her left, a yellow clip"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    sw = wobble(t, 0.4, 1.4, 1.6)
    hs = lin(_P(c, s, 0, -100), _P(c, s, 0, 0), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.45, 1])
    hp = fill(P["hair"], shader=hs)
    part = -22 + dx
    cap = [(-58 + dx * 0.4, -4), (-64 + dx * 0.5, -44), (-46 + dx * 0.8, -84), (part, -98), (46 + dx * 0.9, -86),
           (64 + dx * 0.5, -44), (58 + dx * 0.3, -4), (50 + dx * 0.5, -36), (30 + dx, -58), (part + 6, -66),
           (-36 + dx, -54), (-52 + dx * 0.5, -34)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    # the side-swept fringe, from the parting across her brow
    fr = skia.Path()
    fr.moveTo(*_P(c, s, part, -96))
    fr.cubicTo(*_P(c, s, part + 40, -88), *_P(c, s, 60 + dx, -60), *_P(c, s, 58 + dx * 0.5, -20))
    fr.cubicTo(*_P(c, s, 40 + dx, -40), *_P(c, s, 10 + dx, -52), *_P(c, s, part - 8, -58))
    fr.close()
    cv.drawPath(fr, hp)
    for k in range(5):
        p = skia.Path()
        p.moveTo(*_P(c, s, part + 4 + 6 * k, -92))
        p.quadTo(*_P(c, s, part + 30 + 8 * k, -76), *_P(c, s, 40 + dx + 4 * k, -40 + 4 * k))
        cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.4))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -40 + dx, -72))
    sh.quadTo(*_P(c, s, part, -90), *_P(c, s, 20 + dx, -84))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.5, blur=1.5 * s))
    # the waves down each side, to her shoulders
    for sd in (-1, 1):
        far = 1 - 0.4 * max(0.0, sd * turn)
        _wave_lock(cv, c, s, P, sd * 54 * far + dx * 0.5, sd, -40, 150, sw * 0.5, w=22)
    # the clip, above her right ear (screen left)
    if st.get("clip", True):
        with Xf(cv, *_P(c, s, -46 + dx * 0.5, -58), rot=-35):
            cv.drawPath(rrect(-16 * s, -5 * s, 32 * s, 10 * s, 4 * s), fill(P["clip"]))
            cv.drawPath(rrect(-16 * s, -5 * s, 32 * s, 4 * s, 2 * s), fill("#fff0a0", 0.7))


def _gran_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    pts = [(-66 + dx, -40), (-74 + dx, 10), (-66, 46), (-30, 52), (30, 52), (66, 46), (74 + dx, 10), (66 + dx, -40),
           (dx, -100)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4), fill(P["hair_sh"]))


def _gran_hair_front(cv, c, s, P, st):
    """a soft white bob, a side-swept wave over her brow"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hs = lin(_P(c, s, 0, -104), _P(c, s, 0, 40), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.5, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-62 + dx * 0.4, 0), (-70 + dx * 0.5, -46), (-50 + dx * 0.8, -90), (dx - 6, -104), (52 + dx * 0.9, -90),
           (70 + dx * 0.5, -46), (62 + dx * 0.3, 0), (52 + dx * 0.5, -36), (24 + dx, -56), (-20 + dx, -62),
           (-50 + dx * 0.5, -40)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    wave = skia.Path()
    wave.moveTo(*_P(c, s, -56 + dx, -50))
    wave.cubicTo(*_P(c, s, -40 + dx, -100), *_P(c, s, 30 + dx, -96), *_P(c, s, 54 + dx, -58))
    wave.cubicTo(*_P(c, s, 30 + dx, -70), *_P(c, s, 0 + dx, -50), *_P(c, s, -30 + dx, -46))
    wave.close()
    cv.drawPath(wave, hp)
    for k in range(6):          # soft curl lines
        p = skia.Path()
        p.moveTo(*_P(c, s, -44 + 16 * k + dx, -88 + 4 * abs(k - 2.5)))
        p.quadTo(*_P(c, s, -36 + 16 * k + dx, -70), *_P(c, s, -30 + 16 * k + dx, -56))
        cv.drawPath(p, stroke(P["hair_sh"], 1.3 * s, a=0.4))
    for sd in (-1, 1):          # the bob's sides, curling in at the jaw
        if sd * turn > 0.5:
            continue
        x0 = sd * 60 + dx * 0.4
        side = [(x0 - sd * 6, -46), (x0 + sd * 12, -10), (x0 + sd * 14, 24), (x0 + sd * 4, 46), (x0 - sd * 12, 44),
                (x0 - sd * 6, 20), (x0 - sd * 8, -20)]
        cv.drawPath(spline([_P(c, s, x, y) for x, y in side], tension=0.45), hp)
        cv.drawPath(spline([_P(c, s, x, y) for x, y in side], tension=0.45), stroke(P["hair_sh"], 1.2 * s, a=0.4))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -30 + dx, -86))
    sh.quadTo(*_P(c, s, dx, -98), *_P(c, s, 34 + dx, -84))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.7, blur=1.5 * s))


def _sam_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    pts = [(-68 + dx, -40), (-76 + dx, 20), (-70, 70), (-40, 84), (40, 84), (70, 70), (76 + dx, 20), (68 + dx, -40),
           (dx, -110)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4), fill(P["hair_sh"]))


def _sam_hair_front(cv, c, s, P, st):
    """a 1970s shag: full, feathered back from a middle parting, over the ears
    and down to his collar, with sideburns"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    sw = wobble(t, 0.3, 1.3, 1.5) + st.get("wind", 0.0) * 10
    hs = lin(_P(c, s, 0, -116), _P(c, s, 0, 20), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.5, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-62 + dx * 0.4, -2), (-70 + dx * 0.5, -44), (-54 + dx * 0.8, -92), (dx, -112), (54 + dx * 0.9, -92),
           (70 + dx * 0.5, -44), (62 + dx * 0.3, -2), (54 + dx * 0.5, -40), (24 + dx, -60), (dx, -70),
           (-24 + dx, -60), (-54 + dx * 0.5, -40)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in cap], tension=0.45), hp)
    # the feathered wings from the parting
    for sd in (-1, 1):
        wg = skia.Path()
        wg.moveTo(*_P(c, s, dx, -100))
        wg.cubicTo(*_P(c, s, sd * 40 + dx, -98), *_P(c, s, sd * 66 + dx, -70), *_P(c, s, sd * 70 + dx * 0.5, -30))
        wg.cubicTo(*_P(c, s, sd * 50 + dx, -46), *_P(c, s, sd * 26 + dx, -54), *_P(c, s, sd * 4 + dx, -66))
        wg.close()
        cv.drawPath(wg, hp)
        for k in range(4):
            p = skia.Path()
            p.moveTo(*_P(c, s, sd * (4 + 8 * k) + dx, -96 + 4 * k))
            p.quadTo(*_P(c, s, sd * (40 + 6 * k) + dx, -80 + 6 * k), *_P(c, s, sd * (62 + 2 * k) + dx * 0.5, -40 + 6 * k))
            cv.drawPath(p, stroke(P["hair_sh"], 1.3 * s, a=0.45))
        # over the ears, down to the collar
        if sd * turn < 0.5:
            x0 = sd * 62 + dx * 0.4
            side = [(x0 - sd * 4, -50), (x0 + sd * 14, -10), (x0 + sd * 16 + sw * 0.3, 40), (x0 + sd * 8 + sw * 0.5, 80),
                    (x0 - sd * 10 + sw * 0.4, 74), (x0 - sd * 8, 30), (x0 - sd * 10, -10)]
            cv.drawPath(spline([_P(c, s, x, y) for x, y in side], tension=0.4), hp)
            for k in range(3):
                p = skia.Path()
                p.moveTo(*_P(c, s, x0 + sd * 2 * k, -20))
                p.quadTo(*_P(c, s, x0 + sd * (6 + 3 * k), 30), *_P(c, s, x0 + sd * (2 + 4 * k) + sw * 0.4, 72))
                cv.drawPath(p, stroke(P["hair_hi"], 1.2 * s, a=0.35))
            # the sideburn
            cv.drawPath(rrect(*_P(c, s, sd * 50 + dx * 0.3 - 6, -14), 12 * s, 34 * s, 5 * s), fill(P["hair"], 0.9))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -34 + dx, -96))
    sh.quadTo(*_P(c, s, dx, -108), *_P(c, s, 36 + dx, -94))
    cv.drawPath(sh, stroke(P["hair_hi"], 6 * s, a=0.45, blur=1.5 * s))


def _june_hair_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 9
    t = st.get("t", 0.0)
    sw = math.sin(t * 1.7) * 3 + st.get("wind", 0.0) * 14
    pts = [(-60 + dx, -40), (-70 + dx, 30), (-82 + sw * 0.5, 170), (-84 + sw, 290), (-40 + sw, 300), (40 + sw, 300),
           (84 + sw, 290), (82 + sw * 0.5, 170), (70 + dx, 30), (60 + dx, -40), (dx, -98)]
    cv.drawPath(spline([_P(c, s, x, y) for x, y in pts], tension=0.4),
                fill(P["hair_sh"], shader=lin(_P(c, s, 0, -90), _P(c, s, 0, 300), [P["hair"], P["hair_sh"]])))


def _june_hair_front(cv, c, s, P, st):
    """long, straight, parted in the middle, falling past her shoulders"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    sw = wobble(t, 0.4, 1.4, 1.6) + st.get("wind", 0.0) * 12
    hs = lin(_P(c, s, 0, -100), _P(c, s, 0, 10), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.45, 1])
    hp = fill(P["hair"], shader=hs)
    for sd in (-1, 1):
        far = 1 - 0.4 * max(0.0, sd * turn)
        half = skia.Path()
        half.moveTo(*_P(c, s, dx, -98))
        half.cubicTo(*_P(c, s, sd * 40 + dx, -98), *_P(c, s, sd * 62 * far + dx, -70), *_P(c, s, sd * 62 * far + dx * 0.5, -20))
        half.lineTo(*_P(c, s, sd * 56 * far + dx * 0.5, -20))
        half.cubicTo(*_P(c, s, sd * 46 + dx, -60), *_P(c, s, sd * 20 + dx, -78), *_P(c, s, dx + sd * 2, -84))
        half.close()
        cv.drawPath(half, hp)
        for k in range(4):
            p = skia.Path()
            p.moveTo(*_P(c, s, sd * (4 + 8 * k) + dx, -94))
            p.quadTo(*_P(c, s, sd * (34 + 6 * k) + dx, -82), *_P(c, s, sd * (54 + 2 * k) * far + dx * 0.5, -30))
            cv.drawPath(p, stroke(P["hair_sh"], 1.1 * s, a=0.35))
        x0 = sd * 58 * far + dx * 0.5
        cur = [(x0 - sd * 8, -40), (x0 + sd * 8, -20), (x0 + sd * 12 + sw * 0.4, 60), (x0 + sd * 20 + sw * 0.8, 160),
               (x0 + sd * 22 + sw, 230), (x0 + sd * 2 + sw, 236), (x0 - sd * 8 + sw * 0.8, 160),
               (x0 - sd * 12 + sw * 0.4, 60), (x0 - sd * 12, 0)]
        cv.drawPath(spline([_P(c, s, x, y) for x, y in cur], tension=0.4),
                    fill(P["hair"], shader=lin(_P(c, s, 0, -40), _P(c, s, 0, 230), [P["hair"], P["hair_sh"]])))
        for k in range(3):
            p = skia.Path()
            p.moveTo(*_P(c, s, x0 - sd * 4 + sd * 5 * k, -10))
            p.quadTo(*_P(c, s, x0 + sd * 4 * k + sw * 0.4, 80), *_P(c, s, x0 + sd * (6 + 5 * k) + sw, 220))
            cv.drawPath(p, stroke(P["hair_hi"], 1.2 * s, a=0.4))
    sh = skia.Path()
    sh.moveTo(*_P(c, s, -36 + dx, -80))
    sh.quadTo(*_P(c, s, dx - 6, -94), *_P(c, s, -6 + dx, -96))
    cv.drawPath(sh, stroke(P["hair_hi"], 5 * s, a=0.55, blur=1.5 * s))
    sh2 = skia.Path()
    sh2.moveTo(*_P(c, s, 6 + dx, -96))
    sh2.quadTo(*_P(c, s, dx + 6, -94), *_P(c, s, 38 + dx, -80))
    cv.drawPath(sh2, stroke(P["hair_hi"], 5 * s, a=0.55, blur=1.5 * s))


HAIR = {"nora": (_nora_hair_back, _nora_hair_front), "gran": (_gran_hair_back, _gran_hair_front),
        "sam": (_sam_hair_back, _sam_hair_front), "june": (_june_hair_back, _june_hair_front),
        "gpa": (None, lambda cv, c, s, P, st: PP._hair_m(cv, c, s, P, st, 1.0))}


# ----------------------------------------------------------------- the blue scarf
def scarf(cv, c, s, dx, by, a=1.0, tails=True, t=0.0, wind=0.0):
    """a knitted blue scarf, wrapped once round the neck, the ends hanging down
    the front (screen right of centre)"""
    sw = math.sin(t * 1.6) * 3 + wind * 10
    if tails:
        for k, (x0, ln) in enumerate(((22, 250), (46, 210))):
            tl = poly([_P(c, s, x0 - 20 + dx, 100 + by), _P(c, s, x0 + 20 + dx, 100 + by),
                       _P(c, s, x0 + 22 + dx + sw, ln + by), _P(c, s, x0 - 18 + dx + sw, ln + by)])
            cv.drawPath(tl, fill(SCARF_SH if k else SCARF, a))
            for j in range(5):          # the knit's ribs
                xx = x0 - 14 + 7 * j + dx
                cv.drawLine(*_P(c, s, xx, 110 + by), *_P(c, s, xx + sw, ln - 6 + by), stroke(SCARF_SH, 1.4 * s, a=0.5 * a))
            for j in range(5):          # the fringe
                xx = x0 - 16 + 8 * j + dx + sw
                cv.drawLine(*_P(c, s, xx, ln + by), *_P(c, s, xx, ln + 18 + by), stroke(SCARF_HI, 3 * s, a=a))
    band = spline([_P(c, s, x + dx, y + by) for x, y in ((-66, 82), (-46, 60), (0, 70), (46, 60), (66, 82), (40, 112),
                                                          (0, 118), (-40, 112))], tension=0.4)
    cv.drawPath(band, fill(SCARF, a, shader=lin(_P(c, s, 0, 60), _P(c, s, 0, 118), [SCARF_HI, SCARF, SCARF_SH])))
    for j in range(9):
        xx = -48 + 12 * j
        cv.drawLine(*_P(c, s, xx + dx, 72 + by + abs(xx) * 0.1), *_P(c, s, xx * 0.9 + dx, 110 + by),
                    stroke(SCARF_SH, 1.4 * s, a=0.45 * a))


# ----------------------------------------------------------------- clothes
def _torso_shape(c, s, dx, by, bot, sw=1.0):
    pts = [(-30 + dx, 86 + by), (-90 * sw + dx, 102 + by), (-128 * sw + dx, 160), (-132 * sw + dx, bot - 40),
           (-128 * sw + dx, bot), (0 + dx, bot + 4), (128 * sw + dx, bot), (132 * sw + dx, bot - 40),
           (128 * sw + dx, 160), (90 * sw + dx, 102 + by), (30 + dx, 86 + by)]
    return spline([_P(c, s, x, y) for x, y in pts], tension=0.4)


def _nora_torso(cv, c, s, P, dx, by, st):
    """a green cardigan, open over a white tee; a tote bag strap on her shoulder"""
    bot = st.get("bot", 440)
    body = _torso_shape(c, s, dx, by, bot)
    cv.drawPath(body, fill(P["cardi"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                  [P["cardi_hi"], P["cardi"], P["cardi_sh"]])))
    tee = poly([_P(c, s, -44 + dx, 90 + by), _P(c, s, 44 + dx, 90 + by), _P(c, s, 40 + dx, bot + 4),
                _P(c, s, -40 + dx, bot + 4)])
    cv.drawPath(tee, fill(P["tee"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [P["tee"], P["tee_sh"]])))
    cv.drawPath(ellipse(*_P(c, s, dx, 92 + by), 34 * s, 12 * s), fill(P["skin_sh"]))
    nk = skia.Path()
    nk.moveTo(*_P(c, s, -34 + dx, 90 + by))
    nk.quadTo(*_P(c, s, dx, 112 + by), *_P(c, s, 34 + dx, 90 + by))
    cv.drawPath(nk, stroke(P["tee_sh"], 3 * s))
    # a little book printed on the tee
    cv.drawPath(rrect(*_P(c, s, -14 + dx, 200), 28 * s, 20 * s, 3 * s), stroke("#c25a4a", 2.4 * s))
    cv.drawLine(*_P(c, s, dx, 200), *_P(c, s, dx, 220), stroke("#c25a4a", 2 * s))
    for sd in (-1, 1):          # the cardigan's fronts and its buttons
        fr = poly([_P(c, s, sd * 44 + dx, 90 + by), _P(c, s, sd * 70 + dx, 96 + by), _P(c, s, sd * 58 + dx, bot + 4),
                   _P(c, s, sd * 40 + dx, bot + 4)])
        cv.drawPath(fr, fill(P["cardi_hi"]))
        cv.drawLine(*_P(c, s, sd * 42 + dx, 96 + by), *_P(c, s, sd * 40 + dx, bot), stroke(P["cardi_sh"], 2.4 * s))
    for k in range(4):
        cv.drawCircle(*_P(c, s, -50 + dx, 160 + 70 * k), 5 * s, fill("#efe6d0"))
    for k in range(10):         # rib knit
        xx = -120 + 24 * k
        if abs(xx) < 60:
            continue
        cv.drawLine(*_P(c, s, xx + dx, 170), *_P(c, s, xx * 1.04 + dx, bot), stroke(P["cardi_sh"], 1.2 * s, a=0.35))
    if st.get("tote", True):
        strap = skia.Path()
        strap.moveTo(*_P(c, s, 74 + dx, 100 + by))
        strap.lineTo(*_P(c, s, 100 + dx, bot))
        cv.drawPath(strap, stroke("#d8ccb0", 14 * s))
        cv.drawPath(strap, stroke("#bfb290", 2 * s))


def _gran_torso(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    if bot > 420:
        cv.drawPath(poly([_P(c, s, -128 + dx, 380), _P(c, s, 128 + dx, 380), _P(c, s, 130 + dx, bot),
                          _P(c, s, -130 + dx, bot)]), fill(P["cloth_sh"]))
        cv.drawPath(poly([_P(c, s, -10 + dx, 280), _P(c, s, 10 + dx, 280), _P(c, s, 10 + dx, bot),
                          _P(c, s, -10 + dx, bot)]), fill(P["inner"]))
    PP._torso(cv, c, s, P, "rose", 1.0, dx, by)
    if st.get("glasses_chain", True) and not st.get("glasses"):
        ch = skia.Path()
        ch.moveTo(*_P(c, s, -40 + dx, 60 + by))
        ch.quadTo(*_P(c, s, dx, 190 + by), *_P(c, s, 40 + dx, 60 + by))
        cv.drawPath(ch, stroke("#c8a860", 1.6 * s))
        # the glasses hanging on it
        for sd in (-1, 1):
            cv.drawPath(ellipse(*_P(c, s, sd * 16 + dx, 170 + by), 14 * s, 11 * s), stroke("#7a5a3a", 2.4 * s))
            cv.drawPath(ellipse(*_P(c, s, sd * 16 + dx, 170 + by), 14 * s, 11 * s), fill("#ffffff", 0.18))
        cv.drawLine(*_P(c, s, -2 + dx, 168 + by), *_P(c, s, 2 + dx, 168 + by), stroke("#7a5a3a", 2.4 * s))
    if st.get("scarf"):
        scarf(cv, c, s, dx, by, t=st.get("t", 0.0))


def _sam_torso(cv, c, s, P, dx, by, st):
    """a tan corduroy jacket with a wide collar over a cream turtleneck"""
    bot = st.get("bot", 440)
    body = _torso_shape(c, s, dx, by, bot, 1.08)
    cv.drawPath(body, fill(P["jacket"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                   [P["jacket_hi"], P["jacket"], P["jacket_sh"]])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for k in range(30):        # the corduroy wales
        xx = -150 + 10 * k
        cv.drawLine(*_P(c, s, xx + dx, 110), *_P(c, s, xx * 1.02 + dx, bot + 10), stroke(P["jacket_sh"], 1.6 * s, a=0.35))
    cv.restore()
    neck = poly([_P(c, s, -42 + dx, 88 + by), _P(c, s, 42 + dx, 88 + by), _P(c, s, 36 + dx, bot + 4),
                 _P(c, s, -36 + dx, bot + 4)])
    cv.drawPath(neck, fill(P["neck"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [P["neck"], P["neck_sh"]])))
    cv.drawPath(rrect(*_P(c, s, -34 + dx, 58 + by), 68 * s, 44 * s, 14 * s), fill(P["neck"]))
    for k in range(4):
        cv.drawLine(*_P(c, s, -30 + dx, 64 + 9 * k + by), *_P(c, s, 30 + dx, 64 + 9 * k + by),
                    stroke(P["neck_sh"], 1.2 * s, a=0.55))
    for sd in (-1, 1):         # the wide 70s collar and lapels
        lp = poly([_P(c, s, sd * 40 + dx, 92 + by), _P(c, s, sd * 104 + dx, 104 + by), _P(c, s, sd * 96 + dx, 150),
                   _P(c, s, sd * 70 + dx, 160), _P(c, s, sd * 44 + dx, 300)])
        cv.drawPath(lp, fill(P["jacket_hi"]))
        cv.drawPath(lp, stroke(P["jacket_sh"], 2 * s))
        cv.drawLine(*_P(c, s, sd * 44 + dx, 300), *_P(c, s, sd * 40 + dx, bot + 4), stroke(P["jacket_sh"], 3 * s))
        cv.drawPath(rrect(*_P(c, s, sd * 92 + dx - 22, 330), 44 * s, 40 * s, 6 * s), stroke(P["jacket_sh"], 2 * s))
    if st.get("scarf", True):
        scarf(cv, c, s, dx, by, t=st.get("t", 0.0), wind=st.get("wind", 0.0))


def _june_torso(cv, c, s, P, dx, by, st):
    """a mustard turtleneck under a brown suede waistcoat, a long pendant"""
    bot = st.get("bot", 440)
    body = _torso_shape(c, s, dx, by, bot)
    cv.drawPath(body, fill(P["top"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["top_hi"], P["top"], P["top_sh"]])))
    for k in range(12):
        xx = -110 + 20 * k
        cv.drawLine(*_P(c, s, xx + dx, 120), *_P(c, s, xx * 1.03 + dx, bot), stroke(P["top_sh"], 1.2 * s, a=0.3))
    cv.drawPath(rrect(*_P(c, s, -34 + dx, 58 + by), 68 * s, 44 * s, 14 * s), fill(P["top"]))
    for k in range(4):
        cv.drawLine(*_P(c, s, -30 + dx, 64 + 9 * k + by), *_P(c, s, 30 + dx, 64 + 9 * k + by),
                    stroke(P["top_sh"], 1.2 * s, a=0.55))
    for sd in (-1, 1):
        vt = poly([_P(c, s, sd * 60 + dx, 100 + by), _P(c, s, sd * 124 + dx, 150), _P(c, s, sd * 128 + dx, bot),
                   _P(c, s, sd * 50 + dx, bot + 4), _P(c, s, sd * 46 + dx, 200)])
        cv.drawPath(vt, fill(P["vest"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [P["vest"], P["vest_sh"]])))
        for j in range(4):          # fringe at the hem
            cv.drawLine(*_P(c, s, sd * (56 + 18 * j) + dx, bot - 4), *_P(c, s, sd * (56 + 18 * j) + dx, bot + 6),
                        stroke(P["vest_sh"], 3 * s))
    ch = skia.Path()
    ch.moveTo(*_P(c, s, -26 + dx, 96 + by))
    ch.quadTo(*_P(c, s, dx, 230 + by), *_P(c, s, 26 + dx, 96 + by))
    cv.drawPath(ch, stroke("#d8b45a", 1.6 * s))
    cv.drawCircle(*_P(c, s, dx, 222 + by), 8 * s, fill("#e8c86a"))
    cv.drawCircle(*_P(c, s, dx, 222 + by), 4 * s, fill("#5aa88a"))


def _gpa_torso(cv, c, s, P, dx, by, st):
    bot = st.get("bot", 440)
    body = _torso_shape(c, s, dx, by, bot, 1.08)
    cv.drawPath(body, fill(P["jacket"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                   [P["jacket_hi"], P["jacket"], P["jacket_sh"]])))
    cv.drawPath(poly([_P(c, s, -30 + dx, 90 + by), _P(c, s, 30 + dx, 90 + by), _P(c, s, dx, 170)]), fill(P["neck"]))
    scarf(cv, c, s, dx, by, t=st.get("t", 0.0))


TORSO = {"nora": _nora_torso, "gran": _gran_torso, "sam": _sam_torso, "june": _june_torso, "gpa": _gpa_torso}


# ----------------------------------------------------------------- the book, small (in their hands)
def small_book(cv, x, y, s, rot=0.0, open_k=1.0, face="cover", a=1.0, notes=True):
    """the green library book at bust scale, (x, y) its middle.  face: 'cover'
    (we see the outside: held up by someone reading) or 'pages' (held open
    toward us)."""
    w, h = 96 * s, 132 * s
    with Xf(cv, x, y, rot=rot):
        if face == "pages":
            sp = lerp(0.15, 1.0, open_k)
            cv.drawPath(rrect(-w * sp - 6 * s, -h / 2 - 6 * s, 2 * w * sp + 12 * s, h + 12 * s, 6 * s),
                        fill(CLOTH_SH, a))
            for sd in (-1, 1):
                pg = poly([(0, -h / 2 + 4 * s), (sd * w * sp, -h / 2), (sd * w * sp, h / 2), (0, h / 2 + 4 * s)])
                cv.drawPath(pg, fill("#f1e6c8", a, shader=lin((0, 0), (sd * w * sp, 0), ["#d8caa4", "#f4ead0"])))
                for k in range(9):
                    yy = -h / 2 + 18 * s + k * 12 * s
                    x0, x1 = sd * 10 * s * sp, sd * (w - 12 * s) * sp
                    cv.drawLine(min(x0, x1), yy, max(x0, x1) - (14 * s if k % 4 == 3 else 0), yy,
                                stroke("#8a8070", 2 * s, a=0.5 * a))
                if notes:
                    for k in range(3):
                        yy = -h / 2 + 30 * s + k * 36 * s
                        cv.drawLine(sd * (w - 10 * s) * sp, yy, sd * (w - 4 * s) * sp, yy + 12 * s,
                                    stroke(PENCIL, 2 * s, a=0.6 * a))
            cv.drawLine(0, -h / 2, 0, h / 2, stroke("#000", 3 * s, a=0.25 * a))
            return
        # the outside: two boards in a shallow V, the page block showing at the top
        sp = lerp(0.2, 1.0, open_k)
        cv.drawPath(poly([(-w * sp, -h / 2 + 6 * s), (0, -h / 2 - 4 * s), (w * sp, -h / 2 + 6 * s), (w * sp, -h / 2 + 14 * s),
                          (0, -h / 2 + 4 * s), (-w * sp, -h / 2 + 14 * s)]), fill("#efe2c0", a))
        for sd in (-1, 1):
            bd = poly([(0, -h / 2 + 2 * s), (sd * w * sp, -h / 2 + 10 * s), (sd * w * sp, h / 2 + 8 * s), (0, h / 2)])
            cv.drawPath(bd, fill(CLOTH, a, shader=lin((0, 0), (sd * w * sp, 0), [CLOTH_SH, CLOTH, CLOTH_HI])))
            cv.drawPath(bd, stroke(CLOTH_SH, 2 * s, a=a))
        cv.drawPath(rrect(-8 * s, -h / 2, 16 * s, h + 4 * s, 4 * s), fill(CLOTH_SH, a))
        cv.drawLine(-6 * s, -h / 2 + 20 * s, 6 * s, -h / 2 + 20 * s, stroke(GOLD, 2.5 * s, a=a))
        cv.drawLine(-6 * s, h / 2 - 20 * s, 6 * s, h / 2 - 20 * s, stroke(GOLD, 2.5 * s, a=a))
        # the library's spine label
        cv.drawPath(rrect(-7 * s, h / 2 - 50 * s, 14 * s, 22 * s, 2 * s), fill("#f4f0e4", a))


# ----------------------------------------------------------------- arms
def _arms_b(cv, c, s, P, st, who, dx, by, phase, out):
    arms = st.get("arms", "none")
    if arms == "none":
        return
    female = who in FEMALE
    sl, sl_sh = P["sleeve"], P["sleeve_sh"]
    cuff = sl_sh
    age = 1.0 if who in ("gran", "gpa") else 0.0
    k = ease_out(clamp(st.get("k", 1.0)))
    t = st.get("t", 0.0)
    sw = 1.0 if female else 1.08
    L = (-100 * sw + dx, 150 + by)
    Rr = (100 * sw + dx, 150 + by)
    arm = PP._arm

    def hand_at(hd, rot, flip=False, open_k=0.3):
        PP.hand(cv, *_P(c, s, *hd), s * 0.95, rot, P, age=age, open_k=open_k, flip=flip)

    def sleeve(a, e, h):
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, *h))
        cv.drawPath(p, stroke(sl_sh, 52 * s, cap="round"))
        cv.drawPath(p, stroke(sl, 44 * s, cap="round"))

    own = ("side", "book", "show", "hug", "mouth", "hello", "write", "lap", "reach", "tissue", "table")
    if phase == "pre":
        if arms in own:
            return
        P2 = dict(P, jumper=sl, jumper_sh=sl_sh, shirt=sl, shirt_sh=sl_sh, uni=sl, uni_sh=sl_sh, coat=sl,
                  coat_sh=sl_sh)
        R._arms_r(cv, c, s, P2, st, "iris" if female else "leo", dx, by, phase="pre")
        return
    if arms == "side":
        for sd, shp in ((-1, L), (1, Rr)):
            arm(cv, c, s, shp, (sd * 142 * sw + dx, 300), (sd * 132 + dx, 430), P, sl, sl_sh, cuff, age=age,
                hand_rot=sd * 172, open_k=0.3, flip=sd > 0)
        return
    if arms == "book":         # reading: the open book held up in both hands, we see its outside
        bx, byy = dx + st.get("book_dx", 0.0), lerp(420, st.get("book_y", 300), k)
        sleeve(L, (-150 * sw + dx, 330), (-90 + bx, byy + 30))
        sleeve(Rr, (150 * sw + dx, 330), (90 + bx, byy + 30))
        small_book(cv, *_P(c, s, bx, byy), s, rot=st.get("book_rot", 0.0), open_k=st.get("open", 1.0))
        hand_at((-92 + bx, byy + 34), 40)
        hand_at((92 + bx, byy + 34), -40, flip=True)
        out["book"] = _P(c, s, bx, byy)
        return
    if arms == "show":         # the open book held out toward us, pages showing
        bx, byy = dx + lerp(40, st.get("book_dx", 20.0), k), lerp(430, st.get("book_y", 300), k)
        sleeve(L, (-150 * sw + dx, 330), (-96 + bx, byy + 40))
        sleeve(Rr, (150 * sw + dx, 330), (96 + bx, byy + 40))
        small_book(cv, *_P(c, s, bx, byy), s * 1.05, rot=st.get("book_rot", -4.0), face="pages",
                   open_k=st.get("open", 1.0))
        hand_at((-100 + bx, byy + 46), 30)
        hand_at((100 + bx, byy + 46), -30, flip=True)
        out["book"] = _P(c, s, bx, byy)
        return
    if arms == "hug":          # the closed book hugged to her chest
        bx, byy = dx - 6, 250
        with Xf(cv, *_P(c, s, bx, byy), rot=-8):
            w, h = 96 * s, 132 * s
            cv.drawPath(rrect(-w / 2, -h / 2, w, h, 6 * s), fill(CLOTH, shader=lin((-w / 2, 0), (w / 2, 0),
                                                                                    [CLOTH_SH, CLOTH, CLOTH_HI])))
            cv.drawPath(rrect(-w / 2 + 8 * s, -h / 2 + 8 * s, w - 16 * s, h - 16 * s, 4 * s), stroke(GOLD, 2 * s, a=0.6))
            R.text(cv, "JANE EYRE", 0, -h / 2 + 34 * s, SERIF_B, 15 * s, GOLD, align="center")
        sleeve(L, (-150 * sw + dx, 330), (40 + dx, 250))
        sleeve(Rr, (150 * sw + dx, 330), (-30 + dx, 300))
        PP.hand(cv, *_P(c, s, 26 + dx, 238), s * 0.8, 64, P, age=age, open_k=0.05)
        PP.hand(cv, *_P(c, s, -24 + dx, 300), s * 0.8, -72, P, age=age, open_k=0.05, flip=True)
        return
    if arms == "mouth":        # one hand up over her mouth, the other in her lap
        u = k
        arm(cv, c, s, L, (-140 * sw + dx, 340), (-60 + dx, 440), P, sl, sl_sh, cuff, age=age, hand_rot=160, open_k=0.2)
        hd = (lerp(110, 22, u) + dx, lerp(440, 128, u))
        sleeve(Rr, (lerp(150, 120, u) * sw + dx, lerp(330, 300, u)), hd)
        PP.hand(cv, *_P(c, s, *hd), s * 0.8, lerp(-160, -12, u), P, age=age, open_k=0.15, flip=True)
        return
    if arms == "tissue":       # a hand dabbing under her eye
        u = k
        arm(cv, c, s, L, (-140 * sw + dx, 340), (-60 + dx, 440), P, sl, sl_sh, cuff, age=age, hand_rot=160, open_k=0.2)
        hd = (lerp(110, 40, u) + dx, lerp(440, 60, u))
        sleeve(Rr, (lerp(150, 130, u) * sw + dx, lerp(330, 270, u)), hd)
        hand_at(hd, lerp(-160, -30, u), flip=True, open_k=0.2)
        return
    if arms == "hello":        # one hand raised, open (screen right)
        u = k
        arm(cv, c, s, L, (-140 * sw + dx, 340), (-60 + dx, 440), P, sl, sl_sh, cuff, age=age, hand_rot=160, open_k=0.2)
        hd = (lerp(130, 170, u) + dx, lerp(430, 40 + 8 * math.sin(t * 9) * u, u))
        sleeve(Rr, (lerp(150, 200, u) * sw + dx, lerp(330, 250, u)), hd)
        hand_at(hd, lerp(170, 10, u), flip=True, open_k=0.9)
        if st.get("hold_book", True):   # the book in the other arm, against his side
            small_book(cv, *_P(c, s, -118 + dx, 330), s * 0.9, rot=8, open_k=0.0)
        return
    if arms == "write":        # forearms on the table: one hand flat, the other writing
        ty = st.get("table_y", 420)
        sleeve(L, (-150 * sw + dx, 330), (-70 + dx, ty))
        hand_at((-70 + dx, ty), 80, open_k=0.7)
        wob = 6 * math.sin(t * 7) * st.get("writing", 1.0)
        hd = (60 + dx + wob, ty - 4)
        sleeve(Rr, (150 * sw + dx, 340), hd)
        hand_at(hd, -100, flip=True, open_k=0.1)
        R.pencil(cv, *_P(c, s, hd[0] - 30, hd[1] - 34), s * 0.5, rot=-60)
        return
    if arms == "table":        # both forearms on the table, hands on the book (turning its pages)
        ty = st.get("table_y", 420)
        u = st.get("turn_k", 0.0)
        sleeve(L, (-150 * sw + dx, 330), (-90 + dx, ty))
        hand_at((-90 + dx, ty), 70, open_k=0.6)
        hx = lerp(90, -10, smooth(u)) + dx
        sleeve(Rr, (150 * sw + dx, 330), (hx, ty - 10 * math.sin(math.pi * u)))
        hand_at((hx, ty - 10 * math.sin(math.pi * u)), -70, flip=True, open_k=0.6)
        return
    if arms == "lap":          # hands together low, in front
        sleeve(L, (-150 * sw + dx, 330), (-30 + dx, 420))
        sleeve(Rr, (150 * sw + dx, 330), (30 + dx, 424))
        hand_at((-30 + dx, 420), 70, open_k=0.3)
        hand_at((30 + dx, 424), -70, flip=True, open_k=0.3)
        return
    if arms == "reach":        # one arm reaching down and out (screen right), to the bottom shelf
        u = k
        arm(cv, c, s, L, (-140 * sw + dx, 340), (-60 + dx, 440), P, sl, sl_sh, cuff, age=age, hand_rot=160, open_k=0.2)
        hd = (lerp(140, st.get("reach_x", 300), u) + dx, lerp(420, st.get("reach_y", 470), u))
        sleeve(Rr, (lerp(150, 200, u) * sw + dx, lerp(330, 300, u)), hd)
        hand_at(hd, lerp(-170, -110, u), flip=True, open_k=0.5)
        out["hand"] = _P(c, s, *hd)
        return
    P2 = dict(P, jumper=sl, jumper_sh=sl_sh, shirt=sl, shirt_sh=sl_sh, uni=sl, uni_sh=sl_sh, coat=sl, coat_sh=sl_sh)
    R._arms_r(cv, c, s, P2, st, "iris" if female else "leo", dx, by, phase="post")


# ----------------------------------------------------------------- the bust (front)
def bust(cv, x, y, s, st):
    """anyone from the waist up, face centre at (x, y), s px per unit.
    st: who ('nora' | 'gran' | 'sam' | 'june' | 'gpa'), arms, k, the face keys
    of toon_chars (turn, look, lookv, smile, mouth, brow, brow_up, tear, blush,
    blink, eyes_closed), tilt, glasses, scarf, drop (a single tear 0..1)"""
    who = st.get("who", "nora")
    P = pal(who, st.get("pal_over"))
    female = who in FEMALE
    old = who in ("gran", "gpa")
    t = st.get("t", 0.0)
    c = (x, y + st.get("bounce", 0.0))
    st = dict(st)
    st.setdefault("blink", blink_curve(t + (1.7 if female else 0.4), 3.3 if old else (2.9 if female else 2.3)))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    out = {}
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4 + st.get("sob", 0.0) * 4 * math.sin(t * 9)
    if st.get("only") == "arms":       # just the arms again (over a table top)
        dx = st.get("turn", 0.0) * 10
        by = math.sin(2 * math.pi * t / 3.8) * 1.4
        _arms_b(cv, c, s, P, st, who, dx, by, "post", out)
        return out
    hb, hf = HAIR[who]
    if hb:
        hb(cv, c, s, P, st)
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
    if old:
        for k in range(3):
            cv.drawLine(*_P(c, s, -10 + dx * 0.6, 64 + k * 9), *_P(c, s, 10 + dx * 0.6, 66 + k * 9),
                        stroke(P["skin_dk"], 1.2 * s, a=0.35))
    TORSO[who](cv, c, s, P, dx, by, st)
    _arms_b(cv, c, s, P, st, who, dx, by, "pre", out)
    tilt = st.get("tilt", 0.0)
    pv = _P(c, s, dx * 0.5, 60)
    with Xf(cv, *pv, rot=tilt):
        cv.translate(-pv[0], -pv[1])
        if not female:
            for sd in (-1, 1):
                if sd * turn < 0.35:
                    cv.drawPath(ellipse(*_P(c, s, sd * 53 + dx * 0.2, 6), 9 * s, 16 * s), fill(P["skin_sh"]))
        C.head(cv, c, s, P, st, female=female)
        if old:
            PP._wrinkles(cv, c, s, P, st, female)
        hf(cv, c, s, P, st)
        if st.get("glasses"):
            PP._glasses(cv, c, s, st)
        if st.get("tear", 0.0) > 0.4:
            D._tear_track(cv, c, s, st)
        if st.get("drop") is not None:          # a single tear running down her cheek (0..1)
            kk = clamp(st["drop"])
            dx2 = turn * 13
            x2, y2 = _P(c, s, -26 + dx2, 14 + 46 * ease_io(kk))
            cv.drawPath(ellipse(x2, y2, 3.2 * s, 4.4 * s), fill("#e8f6ff", 0.85 * (1 - 0.6 * kk)))
            cv.drawCircle(x2 - 1 * s, y2 - 1.5 * s, 1.2 * s, fill("#ffffff", 0.9 * (1 - 0.6 * kk)))
    _arms_b(cv, c, s, P, st, who, dx, by, "post", out)
    return out


# ----------------------------------------------------------------- from behind
def back_bust(cv, x, y, s, st):
    """from behind.  st: who, peek (-1..1), arms ('side' | 'book' | 'none')"""
    who = st.get("who", "nora")
    P = pal(who, st.get("pal_over"))
    female = who in FEMALE
    t = st.get("t", 0.0)
    c = (x, y)
    peek = st.get("peek", 0.0)
    by = math.sin(2 * math.pi * t / 3.8) * 1.4
    col = {"nora": "cardi", "gran": "cloth", "sam": "jacket", "june": "top", "gpa": "jacket"}[who]
    col, col_hi, col_sh = P[col], P[col + "_hi"], P[col + "_sh"]
    sw = 1.0 if female else 1.08
    arms = st.get("arms", "side")
    bot = st.get("bot", 440)

    def arm_line(a, e, h, w=44):
        p = skia.Path()
        p.moveTo(*_P(c, s, *a))
        p.lineTo(*_P(c, s, *e))
        p.lineTo(*_P(c, s, *h))
        cv.drawPath(p, stroke(col_sh, (w + 8) * s))
        cv.drawPath(p, stroke(col, w * s))
    pts = [(-30, 86 + by), (-88 * sw, 104 + by), (-124 * sw, 160 + by), (-128 * sw, bot - 40), (-124 * sw, bot),
           (0, bot + 4), (124 * sw, bot), (128 * sw, bot - 40), (124 * sw, 160 + by), (88 * sw, 104 + by),
           (30, 86 + by)]
    body = spline([_P(c, s, px, py) for px, py in pts], tension=0.4)
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [col_hi, col, col_sh])))
    if who == "june":       # the waistcoat's back
        cv.drawPath(poly([_P(c, s, -110, 150), _P(c, s, 110, 150), _P(c, s, 116, bot), _P(c, s, -116, bot)]),
                    fill(P["vest"]))
    cv.drawLine(*_P(c, s, 0, 120), *_P(c, s, 0, bot), stroke(col_sh, 2.5 * s, a=0.6))
    if arms in ("side", "book"):
        for q in (-1, 1):
            if arms == "book":
                arm_line((q * 100 * sw, 150 + by), (q * 150 * sw, 300), (q * 70, 280))
                continue
            arm_line((q * 100 * sw, 150 + by), (q * 140 * sw, 300), (q * 132, 430))
            cv.drawPath(ellipse(*_P(c, s, q * 132, 452), 22 * s, 28 * s), fill(P["skin_sh"]))
    if st.get("scarf") or who in ("sam", "gpa"):
        cv.drawPath(spline([_P(c, s, x_, y_ + by) for x_, y_ in ((-66, 82), (-46, 60), (0, 66), (46, 60), (66, 82),
                                                                 (40, 108), (0, 112), (-40, 108))], tension=0.4),
                    fill(SCARF))
    cv.drawPath(rrect(*_P(c, s, -18 + peek * 6, 30), 36 * s, 60 * s, 14 * s), fill(P["skin_sh"]))
    hx = peek * 8
    hp = fill(P["hair"], shader=lin(_P(c, s, 0, -96), _P(c, s, 0, 300), [P["hair_hi"], P["hair"], P["hair_sh"]],
                                    [0, 0.3, 1]))
    if who == "june":
        bot_h = 290
    elif who == "nora":
        bot_h = 150
    elif who == "sam":
        bot_h = 80
    else:
        bot_h = 40
    sw2 = math.sin(t * 1.7) * 3 + st.get("wind", 0.0) * 14
    hair = [(-60 + hx, -40), (-70 + hx, 30), (-76 + sw2 * 0.5, bot_h * 0.6), (-72 + sw2, bot_h), (0 + sw2, bot_h + 10),
            (72 + sw2, bot_h), (76 + sw2 * 0.5, bot_h * 0.6), (70 + hx, 30), (60 + hx, -40), (hx, -100)]
    cv.drawPath(spline([_P(c, s, px, py) for px, py in hair], tension=0.4), hp)
    for kx in range(10):
        xx = -60 + 13 * kx
        ln = skia.Path()
        ln.moveTo(*_P(c, s, xx * 0.6 + hx, -84))
        ln.quadTo(*_P(c, s, xx + hx, 20), *_P(c, s, xx * 1.1 + sw2, bot_h - 6))
        cv.drawPath(ln, stroke(P["hair_sh"], 1.3 * s, a=0.4))
    if who == "nora":
        with Xf(cv, *_P(c, s, 44 + hx, -56), rot=35):
            cv.drawPath(rrect(-16 * s, -5 * s, 32 * s, 10 * s, 4 * s), fill(P["clip"]))
    return {}


# ----------------------------------------------------------------- full length
def figure(cv, x, y, s, st):
    """full length: legs, then the bust (front or back); face centre at (x, y).
    st as bust/back_bust plus view, pose ('stand' | 'walk' | 'sit'), ph."""
    who = st.get("who", "nora")
    P = pal(who, st.get("pal_over"))
    pose = st.get("pose", "stand")
    bob = 0.0
    if pose == "walk":
        bob = -abs(math.sin(2 * math.pi * st.get("ph", 0.0))) * 10
    c = (x, y + bob * s)
    if st.get("shadow", True):
        fy = y + (790 if pose == "sit" else 1050) * s
        cv.drawPath(ellipse(x + 20 * s, fy, 150 * s, 26 * s), fill("#000", 0.25, blur=14 * s))
    N._legs_n(cv, c, s, P, pose, st.get("ph", 0.0), st.get("k", 0.0))
    if st.get("view", "front") == "back":
        return back_bust(cv, x, c[1], s, st)
    return bust(cv, x, c[1], s, st)


# ================================================================= the book, close up
PAGE_W, PAGE_H = 820.0, 1240.0
PAPER_C, PAPER_EDGE, PAPER_SH = "#f2e6c9", "#e0cc9e", "#c9b384"
PRINT = "#2e2822"
TEXT_SIZE, TEXT_LH = 26.0, 37.0
TXT_IN, TXT_OUT = 84.0, 292.0          # inner margin (the gutter side), outer margin (where the notes go)
TXT_TOP, TXT_BOT = 168.0, 1080.0
INK_SAM, INK_JUNE, INK_GRAN = "#3c3c48", "#44424e", "#2a2a36"
HAND_FONT = {"sam": HAND_SAM, "june": HAND_JUNE, "gran": HAND_JUNE}
HAND_INK = {"sam": INK_SAM, "june": INK_JUNE, "gran": INK_GRAN}
_LAYOUT = {}


def _font(path, size):
    return CF.font(path, size)


def layout_page(spec):
    """lay the printed text of a page out in its text block (justified).
    Returns (words, heading_y) where words = [(word, x0, x1, y, c0, c1)]:
    page-local coordinates (x = 0 at the page's left edge) and character
    offsets into the page's text ('\n'.join(paras))"""
    key = (spec["num"], spec.get("chapter"), tuple(spec.get("paras", ())))
    if key in _LAYOUT:
        return _LAYOUT[key]
    left = spec["num"] % 2 == 0
    x0 = TXT_OUT if left else TXT_IN
    tw = PAGE_W - TXT_IN - TXT_OUT
    f = _font(SERIF, TEXT_SIZE)
    sp = f.measureText(" ")
    y = TXT_TOP + TEXT_SIZE
    if spec.get("chapter"):
        y += 150
    out = []
    off = 0
    for pi, para in enumerate(spec.get("paras", ())):
        words = []
        o = off
        for w in para.split(" "):
            if w:
                words.append((w, o, o + len(w), f.measureText(w)))
            o += len(w) + 1
        off += len(para) + 1
        i = 0
        first = True
        while i < len(words) and y <= TXT_BOT:
            ind = 34 if first and not (pi == 0 and spec.get("chapter")) and not spec.get("cont") or (
                first and pi > 0) else 0
            if first and pi == 0 and spec.get("cont"):
                ind = 0
            lw = ind
            j = i
            while j < len(words) and lw + words[j][3] + (sp if j > i else 0) <= tw:
                lw += words[j][3] + (sp if j > i else 0)
                j += 1
            j = max(j, i + 1)
            last = j >= len(words)
            gaps = j - i - 1
            extra = 0.0 if last or gaps == 0 else (tw - lw) / gaps
            x = x0 + ind
            for k in range(i, j):
                w, c0, c1, ww = words[k]
                out.append((w, x, x + ww, y, c0, c1))
                x += ww + sp + extra
            y += TEXT_LH
            i = j
            first = False
        if y > TXT_BOT:
            break
    _LAYOUT[key] = out
    return out


def _measure_path(cv, path, k, paint):
    """draw the first k (0..1) of a path's length"""
    if k <= 0:
        return
    if k >= 1:
        cv.drawPath(path, paint)
        return
    pm = skia.PathMeasure(path, False)
    total = 0.0
    lens = []
    while True:
        L = pm.getLength()
        lens.append(L)
        total += L
        if not pm.nextContour():
            break
    want = total * k
    pm = skia.PathMeasure(path, False)
    for L in lens:
        dst = skia.Path()
        pm.getSegment(0, min(L, want), dst, True)
        cv.drawPath(dst, paint)
        want -= L
        if want <= 0:
            break
        pm.nextContour()


def doodle_star(cv, x, y, r, k=1.0, ink=INK_JUNE, a=0.9, w=3.0, seed=0):
    """her little star: drawn in one go, five points, a little crooked"""
    pts = []
    for i in range(11):
        ang = math.radians(-90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.45
        rr *= 1 + 0.08 * (hash01(seed, i, 7) - 0.5)
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.lineTo(pts[0][0] + r * 0.06, pts[0][1] + r * 0.12)
    _measure_path(cv, p, k, stroke(ink, w, a=a))


def doodle_flower(cv, x, y, r, k=1.0, ink=INK_SAM, a=0.9, w=3.0, seed=0, stem=True):
    """his little flower: five loopy petals round a dot, and a stem"""
    p = skia.Path()
    for i in range(5):
        ang = math.radians(-90 + i * 72)
        ca, sa = math.cos(ang), math.sin(ang)
        px, py = -sa, ca
        p.moveTo(x + ca * r * 0.25, y + sa * r * 0.25)
        tip = (x + ca * r, y + sa * r)
        p.cubicTo(x + ca * r * 0.5 + px * r * 0.55, y + sa * r * 0.5 + py * r * 0.55,
                  tip[0] + px * r * 0.45, tip[1] + py * r * 0.45, tip[0], tip[1])
        p.cubicTo(tip[0] - px * r * 0.45, tip[1] - py * r * 0.45,
                  x + ca * r * 0.5 - px * r * 0.55, y + sa * r * 0.5 - py * r * 0.55,
                  x + ca * r * 0.25, y + sa * r * 0.25)
    p.addCircle(x, y, r * 0.16)
    if stem:
        p.moveTo(x + r * 0.1, y + r * 0.95)
        p.cubicTo(x + r * 0.3, y + r * 1.6, x - r * 0.2, y + r * 2.0, x + r * 0.05, y + r * 2.6)
        p.moveTo(x + r * 0.02, y + r * 1.9)
        p.quadTo(x + r * 0.6, y + r * 1.55, x + r * 0.75, y + r * 1.75)
    _measure_path(cv, p, k, stroke(ink, w, a=a))


def pencil_text(cv, lines, x, y, who, size, progress=1e9, rot=0.0, a=1.0, seed=0):
    """a margin note in pencil: graphite (a soft grey with a faint sheen).
    Returns the pen tip in screen coordinates (or None once written)"""
    path, ink = HAND_FONT[who], HAND_INK[who]
    with Xf(cv, x, y, rot=rot):
        CF.handwriting(cv, lines, 1.2, 1.0, path, size, ink, progress=progress, seed=seed + 3, alpha=0.22 * a,
                       line_h=size * 1.12)
        pen = CF.handwriting(cv, lines, 0, 0, path, size, ink, progress=progress, seed=seed + 3, alpha=0.86 * a,
                             line_h=size * 1.12)
        m = cv.getTotalMatrix().mapXY(*pen)
    return (m.x(), m.y())


def note_extent(lines, who, size):
    f = _font(HAND_FONT[who], size)
    return max(f.measureText(s) for s in lines), size * 1.12 * len(lines)


def _paper(cv, left, seed, age=1.0):
    """the bare page: aged paper, darker at the edges, foxing"""
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, PAGE_W, PAGE_H), fill(PAPER_C))
    gx = PAGE_W if left else 0.0
    ox = 0.0 if left else PAGE_W
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, PAGE_W, PAGE_H), fill("#000", shader=lin(
        (ox, 0), (gx, 0), [(176, 140, 80, 0.30 * age), (176, 140, 80, 0.0), (176, 140, 80, 0.0)], [0, 0.18, 1])))
    for yy, d in ((0, 1), (PAGE_H, -1)):
        cv.drawRect(skia.Rect.MakeLTRB(0, min(yy, yy + d * 90), PAGE_W, max(yy, yy + d * 90)), fill(
            "#000", shader=lin((0, yy), (0, yy + d * 90), [(176, 140, 80, 0.22 * age), (176, 140, 80, 0.0)])))
    for i in range(26):          # foxing: little brown age spots
        fx, fy = PAGE_W * hash01(seed, i, 11), PAGE_H * hash01(seed, i, 12)
        r = 3 + 14 * hash01(seed, i, 13) ** 2
        cv.drawCircle(fx, fy, r, fill("#a87a40", (0.05 + 0.1 * hash01(seed, i, 14)) * age, blur=r * 0.5))
    # the gutter: the page curving down into the spine
    cv.drawRect(skia.Rect.MakeLTRB(gx - 120 if left else 0, 0, gx if left else 120, PAGE_H), fill("#000", shader=lin(
        (gx, 0), (gx + (-120 if left else 120), 0), [(60, 40, 20, 0.42), (60, 40, 20, 0.10), (60, 40, 20, 0.0)],
        [0, 0.35, 1])))


def draw_page(cv, spec, t=0.0, age=1.0, notes_a=1.0):
    """one page in page-local coordinates ([0, PAGE_W] x [0, PAGE_H]).
    spec: num, chapter, paras, cont, under [dict(text, k, who)], notes
    [dict(lines, who, x, y, size, rot, progress, a, doodle=(kind, dx, dy, r, k))],
    marks [fn(cv)].  Returns {name: pen tip (screen)} for notes being written"""
    num = spec["num"]
    left = num % 2 == 0
    _paper(cv, left, seed=num, age=age)
    words = layout_page(spec)
    pens = {}
    # running head and page number
    hx = (TXT_OUT + PAGE_W - TXT_IN) / 2 if left else (TXT_IN + PAGE_W - TXT_OUT) / 2
    R.text(cv, "JANE EYRE." if left else spec.get("head", "JANE EYRE."), hx, TXT_TOP - 40, SERIF, 22, PRINT, a=0.8)
    R.text(cv, str(num), (TXT_OUT if left else PAGE_W - TXT_OUT), TXT_TOP - 40, SERIF, 24, PRINT, a=0.85,
           align="left" if left else "right")
    cv.drawLine(hx - 40, TXT_TOP - 26, hx + 40, TXT_TOP - 26, stroke(PRINT, 1, a=0.0))
    if spec.get("chapter"):
        cx = hx
        R.text(cv, spec["chapter"], cx, TXT_TOP + 60, SERIF_B, 38, PRINT, a=0.9)
        if spec.get("subtitle"):
            R.text(cv, spec["subtitle"], cx, TXT_TOP + 110, SERIF_I, 28, PRINT, a=0.85)
        cv.drawLine(cx - 50, TXT_TOP + 130, cx + 50, TXT_TOP + 130, stroke(PRINT, 1.5, a=0.6))
    f = _font(SERIF, TEXT_SIZE)
    pr = fill(PRINT, 0.9)
    for (w, x0, x1, y, c0, c1) in words:
        cv.drawString(w, x0, y, f, pr)
    # pencil underlines
    full = "\n".join(spec.get("paras", ()))
    for u in spec.get("under", ()):
        k = u.get("k", 1.0)
        if k <= 0:
            continue
        s0 = full.find(u["text"])
        if s0 < 0:
            continue
        s1 = s0 + len(u["text"])
        spans = {}
        for (w, x0, x1, y, c0, c1) in words:
            if c1 > s0 and c0 < s1:
                # trim the word to the part inside the range
                a0 = x0 + (x1 - x0) * clamp((s0 - c0) / max(1, c1 - c0))
                a1 = x0 + (x1 - x0) * clamp((s1 - c0) / max(1, c1 - c0))
                lo, hi = spans.get(y, (1e9, -1e9))
                spans[y] = (min(lo, a0), max(hi, a1))
        tot = sum(hi - lo for lo, hi in spans.values())
        left_len = tot * k
        ink = HAND_INK[u.get("who", "june")]
        for i, (y, (lo, hi)) in enumerate(sorted(spans.items())):
            if left_len <= 0:
                break
            L = min(hi - lo + 6, left_len)
            p = skia.Path()
            p.moveTo(lo - 3, y + 7 + 1.5 * (hash01(num, i, 21) - 0.5))
            n = max(2, int(L / 40))
            for q in range(1, n + 1):
                p.lineTo(lo - 3 + L * q / n, y + 7 + 2.2 * math.sin(q * 1.7 + i) + 1.5 * (q / n))
            cv.drawPath(p, stroke(ink, 3.2, a=0.78 * notes_a))
            cv.drawPath(p, stroke(ink, 1.4, a=0.3 * notes_a))
            left_len -= L
    # margin notes and their little drawings
    for i, n in enumerate(spec.get("notes", ())):
        a = n.get("a", 1.0) * notes_a
        if a <= 0:
            continue
        who = n.get("who", "sam")
        pg = n.get("progress", 1e9)
        pen = pencil_text(cv, n["lines"], n["x"], n["y"], who, n.get("size", 40), progress=pg,
                          rot=n.get("rot", 0.0), a=a, seed=num * 7 + i)
        pens[n.get("name", who) + "_at"] = pen
        if pg < CF.chars(n["lines"]):
            pens[n.get("name", who)] = pen
        dd = n.get("doodle")
        if dd:
            kind, dx, dy, r, dk = dd
            if dk > 0:
                with Xf(cv, n["x"], n["y"], rot=n.get("rot", 0.0)):
                    if kind == "star":
                        doodle_star(cv, dx, dy, r, dk, ink=HAND_INK[who], a=0.85 * a, seed=num + i)
                    else:
                        doodle_flower(cv, dx, dy, r, dk, ink=HAND_INK[who], a=0.85 * a, seed=num + i)
                    if dk < 1:
                        m = cv.getTotalMatrix().mapXY(dx + r * 0.6, dy)
                        pens[n.get("name", who)] = (m.x(), m.y())
    for fn in spec.get("marks", ()):
        fn(cv, t)
    return pens


def page_edges(cv, x0, y0, x1, y1, n, side):
    """the stack of page edges beside a page (side -1 left, +1 right)"""
    for k in range(n):
        off = (k + 1) * 3.2
        if side > 0:
            r = skia.Rect.MakeLTRB(x1, y0 + off * 0.6, x1 + off, y1 - off * 0.2)
        else:
            r = skia.Rect.MakeLTRB(x0 - off, y0 + off * 0.6, x0, y1 - off * 0.2)
        cv.drawRect(r, fill(shade(PAPER_EDGE, 0.98 - 0.025 * k)))
        cv.drawRect(r, stroke(shade(PAPER_EDGE, 0.8), 0.8, a=0.6))


def open_book(cv, cx, cy, left, right, flip=0.0, nxt=None, t=0.0, stack=(6, 6), age=1.0, notes_a=1.0):
    """the book lying open, seen from above; the gutter at (cx, cy).
    left / right: page specs.  flip (0..1) turns the right-hand page over:
    nxt = (back of the turning leaf, the page under it).  Returns the pen
    tips of notes being written: {name: (x, y)}"""
    top = cy - PAGE_H / 2
    pens = {}
    # the boards (green cloth) peeking out, and their shadow on the table
    cv.drawPath(rrect(cx - PAGE_W - 40, top - 26, 2 * PAGE_W + 80, PAGE_H + 60, 18), fill("#000", 0.45, blur=26))
    cv.drawPath(rrect(cx - PAGE_W - 34, top - 22, 2 * PAGE_W + 68, PAGE_H + 44, 14), fill(CLOTH_SH))
    cv.drawPath(rrect(cx - PAGE_W - 34, top - 22, 2 * PAGE_W + 68, PAGE_H + 44, 14), stroke("#2a4430", 3))
    page_edges(cv, cx - PAGE_W, top, cx, top + PAGE_H, stack[0], -1)
    page_edges(cv, cx, top, cx + PAGE_W, top + PAGE_H, stack[1], 1)
    with Xf(cv, cx - PAGE_W, top):
        pens.update(draw_page(cv, left, t, age, notes_a))
    f = smooth(clamp(flip))
    under = nxt[1] if (nxt and f > 0) else None
    with Xf(cv, cx, top):
        pens.update(draw_page(cv, under if under else right, t, age, notes_a) if (under or f < 1) else {})
    if 0 < f < 1 and nxt:
        sx = math.cos(f * math.pi)
        lift = math.sin(f * math.pi)
        # the shadow the lifted leaf throws
        sh_x = cx + sx * PAGE_W
        cv.drawRect(skia.Rect.MakeLTRB(min(cx, sh_x) - 40, top, max(cx, sh_x) + 160 * lift, top + PAGE_H),
                    fill("#000", 0.18 * lift, blur=40))
        cv.save()
        if sx > 0:
            cv.translate(cx, top - 18 * lift)
            cv.scale(sx, 1 + 0.03 * lift)
            draw_page(cv, right, t, age, notes_a)
            cv.drawRect(skia.Rect.MakeLTRB(0, 0, PAGE_W, PAGE_H), fill("#000", shader=lin(
                (0, 0), (PAGE_W, 0), [(0, 0, 0, 0.0), (0, 0, 0, 0.35 * (1 - sx))])))
        else:
            cv.translate(cx + sx * PAGE_W, top - 18 * lift)
            cv.scale(-sx, 1 + 0.03 * lift)
            draw_page(cv, nxt[0], t, age, notes_a)
            cv.drawRect(skia.Rect.MakeLTRB(0, 0, PAGE_W, PAGE_H), fill("#000", shader=lin(
                (0, 0), (PAGE_W, 0), [(0, 0, 0, 0.3 * (1 + sx)), (0, 0, 0, 0.0)])))
        cv.restore()
    # the spine's crease
    cv.drawLine(cx, top, cx, top + PAGE_H, stroke("#4a3820", 3, a=0.5))
    return pens


# ----------------------------------------------------------------- the cover, the spine, the card
def cover(cv, x, y, s=1.0, rot=0.0, wear=1.0, a=1.0):
    """the closed book seen from above: green cloth, a gold frame and title.
    (x, y) its middle; at s = 1 it is the size of a page"""
    w, h = PAGE_W + 40, PAGE_H + 40
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-w / 2 + 10, -h / 2 + 16, w, h, 16), fill("#000", 0.45 * a, blur=24))
        page_edges(cv, -w / 2, -h / 2 + 8, w / 2 - 14, h / 2 - 8, 5, 1)
        cv.drawPath(rrect(-w / 2, -h / 2, w, h, 14), fill(CLOTH, a, shader=lin(
            (-w / 2, -h / 2), (w / 2, h / 2), [CLOTH_HI, CLOTH, CLOTH_SH])))
        for i in range(160):                    # the cloth's weave
            yy = -h / 2 + 8 * i
            cv.drawLine(-w / 2, yy, w / 2, yy, stroke(CLOTH_SH, 1.2, a=0.18 * a))
        for i in range(60):                     # rubbed, worn patches
            px, py = (hash01(i, 41) - 0.5) * w, (hash01(i, 42) - 0.5) * h
            cv.drawCircle(px, py, 6 + 30 * hash01(i, 43), fill(CLOTH_HI, 0.1 * wear * a, blur=10))
        for sx_, sy_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)):     # the corners, bumped pale
            cv.drawCircle(sx_ * w / 2, sy_ * h / 2, 46, fill("#a8b890", 0.4 * wear * a, blur=16))
        # the spine side (a darker band on the left)
        cv.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, -w / 2 + 60, h / 2), fill(CLOTH_SH, 0.6 * a))
        cv.drawLine(-w / 2 + 62, -h / 2 + 4, -w / 2 + 62, h / 2 - 4, stroke("#2a4430", 4, a=0.6 * a))
        # the gold frame and the title
        fr = rrect(-w / 2 + 110, -h / 2 + 70, w - 180, h - 140, 8)
        cv.drawPath(fr, stroke(GOLD, 6, a=0.85 * a))
        cv.drawPath(rrect(-w / 2 + 126, -h / 2 + 86, w - 212, h - 172, 6), stroke(GOLD, 2, a=0.7 * a))
        cx = 30
        R.text(cv, "JANE EYRE", cx, -150, SERIF_B, 104, GOLD, a=0.95 * a)
        cv.drawLine(cx - 150, -100, cx + 150, -100, stroke(GOLD, 3, a=0.8 * a))
        R.text(cv, "CHARLOTTE BRONTË", cx, -40, SERIF, 46, GOLD, a=0.9 * a)
        for k in range(3):                      # a little gold ornament
            ang = math.radians(-90 + k * 120)
            cv.drawPath(ellipse(cx + 26 * math.cos(ang), 160 + 26 * math.sin(ang), 14, 14), stroke(GOLD, 3, a=0.8 * a))
        cv.drawCircle(cx, 160, 8, fill(GOLD, 0.9 * a))
        # scuffs through the gold
        for i in range(30):
            px, py = cx + (hash01(i, 44) - 0.5) * 600, -200 + 260 * hash01(i, 45)
            cv.drawLine(px, py, px + 20 * hash01(i, 46), py + 4, stroke(CLOTH, 3, a=0.5 * wear * a))


def spine(cv, x, y, w, h, a=1.0, glow=0.0):
    """the book upright on a shelf, spine out: (x, y) its bottom middle"""
    x0, x1, y0 = x - w / 2, x + w / 2, y - h
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y), fill(CLOTH, a, shader=lin(
        (x0, 0), (x1, 0), [CLOTH_SH, CLOTH_HI, CLOTH, CLOTH_SH], [0, 0.3, 0.7, 1])))
    for yy in (y0 + 0.08 * h, y0 + 0.1 * h, y - 0.1 * h, y - 0.08 * h):
        cv.drawLine(x0 + 3, yy, x1 - 3, yy, stroke(GOLD, max(1.5, w * 0.04), a=0.8 * a))
    with Xf(cv, x, y0 + 0.45 * h, rot=-90):
        R.text(cv, "JANE EYRE", 0, w * 0.17, SERIF_B, w * 0.5, GOLD, a=0.9 * a)
    R.text(cv, "BRONTË", x, y0 + 0.86 * h - w * 0.1, SERIF, w * 0.2, GOLD, a=0.8 * a)
    cv.drawPath(rrect(x0 + w * 0.12, y - 0.075 * h - w * 0.62, w * 0.76, w * 0.5, 3), fill("#f4f0e2", a))
    R.text(cv, "F BRO", x, y - 0.075 * h - w * 0.28, F_BOLD, w * 0.18, "#2a2a2a", a=a)
    if glow > 0:
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 8, y0 - 8, x1 + 8, y + 8), stroke("#ffe8a0", 6, a=0.6 * glow,
                                                                              blur=10))


LIB_NAME = "ELMWOOD PUBLIC LIBRARY"


def due_dates():
    """the Saturdays of 1976 it was stamped out: Mar 6 .. Dec 4"""
    import datetime
    d = datetime.date(1976, 3, 6)
    out = []
    for i in range(40):
        q = d + datetime.timedelta(weeks=i)
        out.append(q.strftime("%b").upper() + f" {q.day} 1976")
    return out


STAMP_INKS = ("#6a3a8a", "#2f4f9a")     # purple, blue: one of them, then the other


def stamp_text(cv, txt, x, y, size, col, a=1.0, rot=0.0, seed=0, box=False):
    """a rubber-stamp impression: uneven ink"""
    with Xf(cv, x, y, rot=rot):
        f = _font(F_BOLD, size)
        w = f.measureText(txt)
        cv.drawString(txt, -w / 2, size * 0.36, f, fill(col, 0.82 * a))
        for i in range(12):        # patchy ink
            px = -w / 2 + w * hash01(seed, i, 51)
            cv.drawCircle(px, (hash01(seed, i, 52) - 0.5) * size * 0.6, size * (0.1 + 0.2 * hash01(seed, i, 53)),
                          fill(PAPER_C, 0.35 * a, blur=2))
        if box:
            cv.drawPath(rrect(-w / 2 - 14, -size * 0.62, w + 28, size * 1.24, 6), stroke(col, 3, a=0.8 * a))


def due_card(cv, x, y, s=1.0, rot=0.0, n=40.0, extra=(), slam=None, hl=None, a=1.0, t=0.0):
    """the DATE DUE card in its pocket, inside the back cover.  n: how many of
    the 1976 stamps are on it (float: the next one thumps in); extra: later
    stamps [(text, col)]; slam: (index into extra, k 0..1) the stamp landing;
    hl: index of a 1976 stamp to circle (k 0..1 as (i, k))"""
    W_, H_ = 640.0, 1000.0
    dates = due_dates()
    with Xf(cv, x, y, rot=rot, s=s):
        # the pocket
        cv.drawPath(rrect(-W_ / 2 - 30, 420, W_ + 60, 420, 10), fill("#000", 0.3 * a, blur=16))
        # the card
        cv.drawPath(rrect(-W_ / 2, -H_ / 2, W_, H_, 8), fill("#000", 0.35 * a, blur=18))
        cv.drawPath(rrect(-W_ / 2, -H_ / 2, W_, H_, 8), fill("#f4ecd4", a))
        cv.drawPath(rrect(-W_ / 2, -H_ / 2, W_, H_, 8), fill("#000", shader=lin(
            (0, -H_ / 2), (0, H_ / 2), [(170, 130, 70, 0.12), (170, 130, 70, 0.0), (170, 130, 70, 0.18)])))
        R.text(cv, "DATE DUE", 0, -H_ / 2 + 70, F_XBOLD, 50, "#8a2a2a", a=a)
        rows = 22
        top = -H_ / 2 + 110
        rh = (H_ / 2 - 70 - top) / rows
        cv.drawLine(0, top, 0, H_ / 2 - 20, stroke("#c86a6a", 2, a=0.7 * a))
        for r in range(rows + 1):
            cv.drawLine(-W_ / 2 + 14, top + r * rh, W_ / 2 - 14, top + r * rh, stroke("#8aa0c8", 1.5, a=0.6 * a))
        slots = []
        for c in range(2):
            for r in range(rows):
                slots.append((-W_ / 4 + c * W_ / 2, top + (r + 0.55) * rh))
        full = int(n)
        for i in range(min(full, len(dates))):
            sx, sy = slots[i]
            stamp_text(cv, dates[i], sx + 6 * (hash01(i, 61) - 0.5), sy, 26, STAMP_INKS[i % 2], a=a,
                       rot=3 * (hash01(i, 62) - 0.5), seed=i)
        if full < len(dates) and n - full > 0:     # the next one thumping down
            k = n - full
            sx, sy = slots[full]
            sc = 1 + 1.2 * (1 - ease_out(clamp(k * 1.6)))
            with Xf(cv, sx, sy, s=sc):
                stamp_text(cv, dates[full], 0, 0, 26, STAMP_INKS[full % 2], a=a * clamp(k * 3), seed=full)
        for j, (txt, col) in enumerate(extra):
            sx, sy = slots[len(dates) + j]
            k = 1.0
            if slam and slam[0] == j:
                k = slam[1]
            if k <= 0:
                continue
            sc = 1 + 2.4 * (1 - ease_out(clamp(k * 1.4)))
            with Xf(cv, sx, sy, s=sc, rot=-4 + 2 * j):
                stamp_text(cv, txt, 0, 0, 27, col, a=a * clamp(k * 2.5), seed=90 + j)
        if hl:
            i, k = hl
            sx, sy = slots[i]
            p = skia.Path()
            p.addOval(skia.Rect.MakeLTRB(sx - 150, sy - 26, sx + 150, sy + 26))
            _measure_path(cv, p, k, stroke("#d83a3a", 5, a=0.9 * a))
        # the pocket's front, over the card's foot
        py = H_ / 2 - 50
        cv.drawPath(rrect(-W_ / 2 - 30, py, W_ + 60, 330, 10), fill("#000", 0.25 * a, blur=10))
        cv.drawPath(rrect(-W_ / 2 - 30, py, W_ + 60, 330, 10), fill("#d9b98a", a))
        cv.drawPath(rrect(-W_ / 2 - 30, py, W_ + 60, 330, 10), stroke("#b8946a", 3, a=a))
        R.text(cv, LIB_NAME, 0, py + 70, F_XBOLD, 34, "#5a3a22", a=a)
        R.text(cv, "Please return this book on or before", 0, py + 126, SERIF_I, 28, "#5a3a22", a=a * 0.9)
        R.text(cv, "the last date stamped above.", 0, py + 160, SERIF_I, 28, "#5a3a22", a=a * 0.9)
        cv.drawLine(-200, py + 200, 200, py + 200, stroke("#5a3a22", 2, a=0.5 * a))
        R.text(cv, "F BRO   Jane Eyre", 0, py + 250, SERIF, 30, "#5a3a22", a=0.8 * a)


# ----------------------------------------------------------------- hands over the book
SLEEVE_OF = {"nora": ("cardi", "cardi_sh"), "gran": ("cloth", "cloth_sh"), "sam": ("jacket", "jacket_sh"),
             "june": ("top", "top_sh"), "gpa": ("jacket", "jacket_sh")}


def book_hand(cv, x, y, s, rot, who, side=1, curl=0.0, thumb=0.0, spread=0.0, view="back", ring=None):
    """a big hand over the book with its sleeve: (x, y) the wrist"""
    P = pal(who)
    k1, k2 = SLEEVE_OF[who]
    age = 1.0 if who in ("gran", "gpa") else 0.0
    if ring is None:
        ring = who in ("gran", "gpa")
    PP.big_hand(cv, x, y, s, rot, P, age=age, curl=curl, side=side, view=view, ring=ring, sleeve=P[k1],
                sleeve_sh=P[k2], spread=spread, thumb=thumb, arm_len=1400)


def writing_hand(cv, tip, who, t=0.0, s=1.15, ghost=0.0, moving=True):
    """a hand with a pencil, its point at tip (screen).  ghost > 0 draws it
    as a sepia ghost from 1976 (see-through)"""
    if tip is None:
        return
    px, py = tip
    wob = (math.sin(t * 13) * 3 + math.sin(t * 7.3) * 2) if moving else 0.0
    if ghost > 0:
        cv.saveLayerAlpha(None, int(255 * clamp(1 - ghost * 0.45)))
    d = (170 * s / 1.2, 270 * s / 1.2)
    ang = math.degrees(math.atan2(-d[1], -d[0]))
    L = 300
    mid = (px - math.cos(math.radians(ang)) * (L / 2 + 34) * s * 0.9,
           py - math.sin(math.radians(ang)) * (L / 2 + 34) * s * 0.9)
    cv.drawPath(ellipse(px + 200 * s, py + 330 * s, 190 * s, 120 * s), fill("#000", 0.16, blur=30))
    book_hand(cv, px + 250 * s / 1.2 + wob, py + 470 * s / 1.2, s, -30, who, side=1, curl=0.62, thumb=0.75)
    R.pencil(cv, mid[0] + wob * 0.3, mid[1], s * 0.9, rot=ang, L=L)
    P = pal(who)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    fx, fy = px - ca * 120 * s, py - sa * 120 * s          # the index finger pressing on it
    hx, hy = px + 250 * s / 1.2 + wob - 60 * s, py + 470 * s / 1.2 - 250 * s
    cv.drawLine(hx, hy, fx, fy, stroke(P["skin_dk"], 44 * s))
    cv.drawLine(hx, hy, fx, fy, stroke(P["skin"], 38 * s))
    with Xf(cv, fx, fy, rot=ang + 90):
        cv.drawPath(ellipse(0, -4 * s, 11 * s, 15 * s), fill(mix(P["skin"], "#ffffff", 0.35)))
        cv.drawPath(ellipse(0, -4 * s, 11 * s, 15 * s), stroke(P["skin_dk"], 1.5 * s, a=0.5))
    if ghost > 0:
        # wash it sepia
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#c8a06a", 0.55 * ghost, blend=skia.BlendMode.kSrcATop))
        cv.restore()


# ----------------------------------------------------------------- what's printed on the pages (Jane Eyre, 1847)
JE = {
    "speak": "Speak I must: I had been trodden on severely, and must turn: but how? What strength had I to dart "
             "retaliation at my antagonist? I gathered my energies and launched them in this blunt sentence—",
    "deceit": "“I am not deceitful: if I were, I should say I loved you; but I declare I do not love you: I "
              "dislike you the worst of anybody in the world except John Reed; and this book about the liar, you "
              "may give to your girl, Georgiana, for it is she who tells lies, and not I.”",
    "ice": "Mrs. Reed’s hands still lay on her work inactive: her eye of ice continued to dwell freezingly on "
           "mine.",
    "more": "“What more have you to say?” she asked, rather in the tone in which a person might address an "
            "opponent of adult age than such as is ordinarily used to a child.",
    "eye": "That eye of hers, that voice stirred every antipathy I had. Shaking from head to foot, thrilled with "
           "ungovernable excitement, I continued—",
    "glad": "“I am glad you are no relation of mine: I will never call you aunt again as long as I live. I will "
            "never come to see you when I am grown up; and if any one asks me how I liked you, and how you treated "
            "me, I will say the very thought of you makes me sick.”",
    "dare": "“How dare you affirm that, Jane Eyre?”",
    "feel": "“How dare I, Mrs. Reed? How dare I? Because it is the truth. You think I have no feelings, and "
            "that I can do without one bit of love or kindness; but I cannot live so: and you have no pity.”",
    "ere": "Ere I had finished this reply, my soul began to expand, to exult, with the strangest sense of freedom, "
           "of triumph, I ever felt. It seemed as if an invisible bond had burst, and that I had struggled out "
           "into unhoped-for liberty.",
    "vain": "It is in vain to say human beings ought to be satisfied with tranquillity: they must have action; and "
            "they will make it if they cannot find it. Millions are condemned to a stiller doom than mine, and "
            "millions are in silent revolt against their lot.",
    "women": "Women are supposed to be very calm generally: but women feel just as men feel; they need exercise "
             "for their faculties, and a field for their efforts, as much as their brothers do.",
    "auto": "“Do you think I am an automaton?—a machine without feelings? Do you think, because I am poor, "
            "obscure, plain, and little, I am soulless and heartless? You think wrong!—I have as much soul as "
            "you,—and full as much heart!”",
    "bird": "“I am no bird; and no net ensnares me: I am a free human being with an independent will, which I "
            "now exert to leave you.”",
    "solitary": "“I care for myself. The more solitary, the more friendless, the more unsustained I am, the "
                "more I will respect myself.”",
    "happy": "“I would always rather be happy than dignified.”",
    "reader": "Reader, I married him. A quiet wedding we had: he and I, the parson and clerk, were alone present. "
              "When we got back from church, I went into the kitchen of the manor-house, where Mary was cooking "
              "the dinner and John cleaning the knives, and I said—",
    "mary": "“Mary, I have been married to Mr. Rochester this morning.”",
}
_POOL = ["vain", "women", "auto", "bird", "solitary", "happy", "ere", "ice", "speak", "glad", "more", "deceit"]


def filler(num, n=6):
    """the printed text of any page: real paragraphs, a different run each page"""
    k = int(hash01(num, 3) * len(_POOL))
    return [JE[_POOL[(k + i) % len(_POOL)]] for i in range(n)]


def page(num, notes=(), under=(), **kw):
    """a page spec with its printed text"""
    base = {22: ["speak", "deceit", "ice", "more", "eye"], 23: ["eye", "glad", "dare", "feel", "ere"],
            24: ["ere", "vain"], 25: ["women", "auto"], 26: ["ere", "bird", "solitary"],
            27: ["solitary", "happy", "vain"]}
    if num in base:
        paras = [JE[k] for k in base[num]] + filler(num, 4)
    else:
        paras = filler(num)
    spec = dict(num=num, paras=paras, cont=True, notes=list(notes), under=list(under))
    spec.update(kw)
    return spec


LAST = 453        # the last chapter's page: "Reader, I married him."


def last_page(notes=(), under_k=1.0):
    return dict(num=LAST, chapter="CHAPTER XXXVIII.", subtitle="Conclusion.", paras=[JE["reader"], JE["mary"]],
                cont=False, notes=list(notes), under=[dict(text="Reader, I married him.", k=under_k, who="sam")])


# the notes: (who, lines, doodle) -- his end in a flower, hers in a star
N_SAM1 = ["Whoever", "underlined this...", "you have", "good taste."]
N_JUNE1 = ["Whoever wrote", "that... you have", "terrible", "handwriting."]
N_SAM2 = ["Rude.", "But fair."]
N_SAM_LAST = ["Saturday.", "The fountain", "in the park.", "I'll wear a", "blue scarf."]
N_GRAN = ["Yes.", "Every", "Saturday", "since."]
MONTAGE = [
    (["Chapter 5", "made me cry"], "june", ["Me too.", "Don't tell", "anyone"], "sam"),
    (["Favourite", "line?"], "sam", ["Ch. 34.", "\"Rather be happy", "than dignified\""], "june"),
    (["Rochester", "is the worst"], "june", ["I'll be", "better"], "sam"),
    (["Do you read", "anything else?"], "sam", ["Only this.", "Every week."], "june"),
    (["I wonder what", "you look like"], "sam", ["Like someone", "who reads", "too slow"], "june"),
]


def note(lines, who, x, y, size=None, rot=None, progress=1e9, doodle_k=1.0, a=1.0, name=None, doodle=True):
    """a margin note with its doodle placed after the last line"""
    size = size or (38 if who == "sam" else 33)
    rot = rot if rot is not None else (-3.0 if who == "sam" else 2.0)
    f = _font(HAND_FONT[who], size)
    lh = size * 1.12
    lw = f.measureText(lines[-1])
    kind = "flower" if who == "sam" else "star"
    r = size * (0.42 if kind == "flower" else 0.5)
    dd = (kind, lw + r * 1.5, (len(lines) - 1) * lh - size * 0.3, r, doodle_k) if doodle else None
    return dict(lines=lines, who=who, x=x, y=y, size=size, rot=rot, progress=progress, a=a, doodle=dd,
                name=name or who)


def margin_x(num, w=0.0):
    """the left edge of a note in the outer margin of page num"""
    if num % 2 == 0:
        return 26.0
    return PAGE_W - TXT_OUT + 26.0


# ================================================================= the book on the table
def table_bg(cv, t, light=1.0):
    """an old oak library table in afternoon light"""
    R.wood_bg(cv, "#a8743e", seed=5)
    # window light: long soft bands slanting across
    for k in range(3):
        x = -300 + k * 520 + 20 * math.sin(t * 0.2)
        cv.drawPath(poly([(x, -400), (x + 260, -400), (x + 900, 2400), (x + 640, 2400)]),
                    fill("#ffe2a8", 0.10 * light, blur=50))


def render_book(Rr, st, t):
    """close-ups of the book.  st: cam (WD.Camera, world = the table;
    the book's gutter at (540, 960) by default), light, items [fn(cv, t) ->
    pens] drawn under the camera (open_book, cover, due_card ...), hands
    [fn(cv, t, pens, cam)] drawn on screen over them, dust"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import over_premul
    cam = st.get("cam") or WD.Camera()
    light = st.get("light", 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    pens = {}
    with cam.layer(cv, 1.0):
        bg = st.get("bg", "table")
        if bg == "table":
            table_bg(cv, t, light)
        elif callable(bg):
            bg(cv, t)
        for fn in st.get("items", ()):
            r = fn(cv, t)
            if r:
                pens.update(r)
    img = to_bgr_float(s1)
    hands = st.get("hands", ())
    if hands:
        s2 = new_surface()
        c2 = s2.getCanvas()
        c2.clear(skia.Color4f(0, 0, 0, 0))
        for fn in hands:
            fn(c2, t, pens, cam)
        img = over_premul(img, to_bgra_float(s2))
    # warm light, and dust drifting through it
    s3, c3 = T._surf()
    c3.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), fill("#000", shader=rad(
        (W * 0.85, -100), 1900, [(255, 220, 160, 0.16 * light), (255, 220, 160, 0.0)])))
    for i in range(int(st.get("dust", 26))):
        px = W * hash01(i, 71) + 30 * math.sin(t * 0.35 + i)
        py = (H * hash01(i, 72) + 18 * t * (0.5 + hash01(i, 73))) % H
        c3.drawCircle(px, py, 1.5 + 2.5 * hash01(i, 74), fill("#fff0d0", 0.45 * light * hash01(i, 75), blur=1))
    img = img + to_bgra_float(s3)[..., :3]
    return _finish_b(img, st, t, cam)


def book_item(left, right, cx=540.0, cy=960.0, flip=0.0, nxt=None, stack=(6, 6), age=1.0, notes_a=1.0):
    def fn(cv, t):
        return open_book(cv, cx, cy, left, right, flip=flip, nxt=nxt, t=t, stack=stack, age=age, notes_a=notes_a)
    return fn


def write_hand(who, ghost=0.0, s=1.0, name=None, idle=None):
    """a hands entry: the writing hand follows the pen of note `name`;
    idle: a screen point to rest at when nothing is being written"""
    def fn(cv, t, pens, cam):
        tip = pens.get(name or who, idle)
        if tip is None:
            return
        writing_hand(cv, tip, who, t, s=s * cam.zoom, ghost=ghost, moving=(name or who) in pens)
    return fn


# ================================================================= 1976: faded film, but the scarf stays blue
def past_grade(img, t, k=1.0, keep_blue=True):
    """a warm faded-film look for 1976.  Pixels of the scarf's blue keep their
    colour (the only colour in the memory)"""
    if k <= 0:
        return img
    src = np.clip(img, 0, 1)
    lum = src.mean(axis=2, keepdims=True)
    tone = np.concatenate([lum * 0.80, lum * 0.94, lum * 1.10], axis=2)          # BGR, warm
    out = src * (1 - 0.82 * k) + (tone * 0.88 + 0.1) * 0.82 * k
    out = out + 0.14 * k * cv2.GaussianBlur(out, (0, 0), 12)
    if keep_blue:
        hsv = cv2.cvtColor((src * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        hue, sat, val = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
        m = (np.clip(1 - np.abs(hue - 214) / 16, 0, 1) * np.clip((sat - 0.3) / 0.12, 0, 1)
             * np.clip((val - 0.25) / 0.15, 0, 1))
        m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None] * k
        vivid = lum + (src - lum) * 1.35
        out = out * (1 - m) + (vivid * 1.06) * m
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.42 * k * (((yy / H - 0.5) * 1.5) ** 2 + ((xx / W - 0.5) * 1.5) ** 2)
    out = out * v[..., None]
    rng = np.random.default_rng(int(t * 30) + 5)
    n = cv2.resize(rng.normal(0, 1, (H // 3, W // 3)).astype(np.float32), (W, H))
    out = out + n[..., None] * 0.014 * k
    for _ in range(int(rng.integers(1, 5) * k)):
        x, y = int(rng.uniform(0, W)), int(rng.uniform(0, H))
        cv2.circle(out, (x, y), int(rng.uniform(1, 3)), (0.9, 0.93, 0.95), -1, cv2.LINE_AA)
    return out


def _finish_b(img, st, t, cam):
    if st.get("past", 0) > 0:
        img = past_grade(img, t, st["past"], st.get("keep_blue", True))
    return T._finish_t(img, st, t, cam)


# ================================================================= the library
LIB_SPINES = [("#7a2e2a", "#5a201c"), ("#2e4a6a", "#20344c"), ("#4a6a4a", "#344c34"), ("#8a6a34", "#6a5024"),
              ("#5a3a5a", "#402840"), ("#9a5232", "#743a22"), ("#2a3a3e", "#1c282c"), ("#c8b088", "#a89068"),
              ("#6a2e3a", "#4c2028"), ("#3a5a6a", "#28404c"), ("#b88a4a", "#946a34"), ("#4e4a6a", "#36344c")]
LIB_SPINES_76 = [c for c in LIB_SPINES if c[0] not in ("#2e4a6a", "#3a5a6a", "#4e4a6a")]
_SPINES = [LIB_SPINES]
WIN = (330.0, -1360.0, 750.0, -140.0)          # the tall arched window (glass)
LOW_CASE = (330.0, 40.0, 750.0, 1800.0)        # the low bookcase under it
OUR_SLOT = (548.0, 1786.0, 58.0, 228.0)        # our book on its bottom shelf: x, base y, w, h
FLOOR_Y = 1800.0


def books_row(cv, x0, x1, base, hmax, seed, slot=None, a=1.0):
    """a row of library books on a shelf; slot = (x, w) left empty for ours"""
    x = x0 + 8
    i = 0
    while x < x1 - 20:
        if slot and x + 70 > slot[0] - slot[1] / 2 and x < slot[0] + slot[1] / 2 + 2:
            x = slot[0] + slot[1] / 2 + 3
            continue
        bw = 34 + 30 * hash01(seed, i, 1)
        bw = min(bw, x1 - 8 - x)
        if bw < 16:
            break
        bh = hmax * (0.72 + 0.26 * hash01(seed, i, 2))
        col, col_sh = _SPINES[0][int(hash01(seed, i, 3) * len(_SPINES[0]))]
        if hash01(seed, i, 4) < 0.05 and not slot:      # a gap with a book leaning into it
            with Xf(cv, x + bw, base, rot=-12):
                cv.drawRect(skia.Rect.MakeLTRB(-bw, -bh, 0, 0), fill(col, a))
            x += bw + 30
            i += 1
            continue
        r = skia.Rect.MakeLTRB(x, base - bh, x + bw, base)
        cv.drawRect(r, fill(col, a, shader=lin((x, 0), (x + bw, 0), [col_sh, shade(col, 1.12), col, col_sh],
                                              [0, 0.3, 0.75, 1])))
        if hash01(seed, i, 5) < 0.7:        # gold bands
            for yy in (base - bh + 14, base - bh + 20):
                cv.drawLine(x + 3, yy, x + bw - 3, yy, stroke(GOLD, 2, a=0.55 * a))
        if hash01(seed, i, 6) < 0.6:        # a title block
            cv.drawRect(skia.Rect.MakeLTRB(x + bw * 0.25, base - bh * 0.8, x + bw * 0.75, base - bh * 0.45),
                        fill(shade(col, 0.75), 0.6 * a))
        # the call-number label
        cv.drawPath(rrect(x + bw * 0.14, base - 44, bw * 0.72, 26, 3), fill("#f2eee2", 0.9 * a))
        cv.drawLine(x + bw * 0.25, base - 31, x + bw * 0.75, base - 31, stroke("#3a3a3a", 2, a=0.5 * a))
        x += bw + 1.5
        i += 1


def bookcase(cv, x0, y0, x1, y1, rows, seed, ours=None, a=1.0):
    """a wooden bookcase front on; ours = (row, x, w) leaves a slot"""
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 22, y0 - 40, x1 + 22, y1 + 10), fill("#5a3820", a))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 30, y0 - 56, x1 + 30, y0 - 30), fill("#6e4628", a))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#2e1c10", a))
    rh = (y1 - y0) / rows
    for r in range(rows):
        base = y0 + (r + 1) * rh - 14
        slot = (ours[1], ours[2]) if ours and ours[0] == r else None
        books_row(cv, x0, x1, base, rh - 34, seed * 31 + r, slot=slot, a=a)
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 4, base, x1 + 4, base + 16), fill("#7a5030", a))
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 4, base + 16, x1 + 4, base + 20), fill("#3a2414", a))
    for xx in (x0 - 22, x1):
        cv.drawRect(skia.Rect.MakeLTRB(xx, y0 - 40, xx + 22, y1 + 10), fill("#6a4428", a))


def library_wall(cv, t, light=1.0, our_k=0.0, our_glow=0.0, era="now"):
    """the wall: the arched window, the tall bookcases either side, the low
    one under the window with our book on its bottom shelf.  our_k: 0 in the
    shelf .. 1 pulled out (gone)"""
    _SPINES[0] = LIB_SPINES_76 if era == "1976" else LIB_SPINES
    x0, y0, x1, y1 = WIN
    cv.drawRect(skia.Rect.MakeLTRB(-1400, -2400, 2500, FLOOR_Y), fill("#e6d6b8", shader=lin(
        (0, -1600), (0, FLOOR_Y), ["#efe2c6", "#d8c4a0"])))
    cv.drawRect(skia.Rect.MakeLTRB(-1400, 1100, 2500, FLOOR_Y), fill("#8a5a34"))        # the wainscot
    # the window: a bright afternoon beyond, trees
    win = skia.Path()
    win.moveTo(x0, y1)
    win.lineTo(x0, y0 + (x1 - x0) / 2)
    win.arcTo(skia.Rect.MakeLTRB(x0, y0, x1, y0 + (x1 - x0)), 180, 180, False)
    win.lineTo(x1, y1)
    win.close()
    cv.drawPath(win, fill("#000", shader=lin((0, y0), (0, y1), ["#bfe0f4", "#fff2d4", "#ffe2b0"])))
    cv.save()
    cv.clipPath(win, skia.ClipOp.kIntersect, True)
    cv.drawCircle(x1 - 60, y0 + 260, 260, fill("#fffbe8", 0.8, blur=80))
    for i in range(7):
        tx, ty = x0 - 40 + 90 * i, y1 - 160 - 120 * hash01(i, 81)
        cv.drawCircle(tx, ty, 90 + 40 * hash01(i, 82), fill("#9ab890", 0.55, blur=10))
    cv.restore()
    cv.drawPath(win, stroke("#f4ead8", 34))
    cv.drawPath(win, stroke("#c8b490", 4))
    for q in (1, 2):
        xx = x0 + (x1 - x0) * q / 3
        cv.drawLine(xx, y0 + 40, xx, y1, stroke("#f4ead8", 12))
    for yy in range(int(y0 + 300), int(y1), 230):
        cv.drawLine(x0, yy, x1, yy, stroke("#f4ead8", 12))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 50, y1 + 10, x1 + 50, y1 + 50), fill("#f4ead8"))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 50, y1 + 50, x1 + 50, y1 + 62), fill("#c8b490"))
    # the bookcases
    bookcase(cv, -620, -1250, 290, FLOOR_Y - 10, 11, seed=1)
    bookcase(cv, 790, -1250, 1700, FLOOR_Y - 10, 11, seed=2)
    lx0, ly0, lx1, ly1 = LOW_CASE
    bookcase(cv, lx0, ly0 + 120, lx1, ly1 - 10, 6, seed=3, ours=(5, OUR_SLOT[0], OUR_SLOT[2]))
    # a plaque on the low case
    cv.drawPath(rrect(470, ly0 + 70, 140, 34, 4), fill("#c8a050"))
    R.text(cv, "FICTION  A–C" if era == "now" else "FICTION", 540, ly0 + 94, F_BOLD, 18, "#3a2414")
    ox, ob, ow, oh = OUR_SLOT
    cv.drawRect(skia.Rect.MakeLTRB(ox - ow / 2 - 2, ob - oh - 30, ox + ow / 2 + 2, ob), fill("#120a04"))
    if our_k < 0.999:
        u = smooth(clamp(our_k))
        sc = 1 + 0.5 * u
        with Xf(cv, ox, ob + 80 * u, s=sc):
            if u > 0:      # its top tipping toward us: the page block shows
                cv.drawPath(poly([(-ow / 2, -oh), (ow / 2, -oh), (ow / 2 + 4, -oh - 30 * u), (-ow / 2 + 4, -oh - 30 * u)]),
                            fill(PAPER_EDGE))
            spine(cv, 0, 0, ow, oh, glow=our_glow)
    # the floor
    cv.drawRect(skia.Rect.MakeLTRB(-1400, FLOOR_Y, 2500, 3200), fill("#7a5032", shader=lin(
        (0, FLOOR_Y), (0, 2600), ["#5e3c24", "#8a5e3a"])))
    for i in range(-12, 30):
        cv.drawLine(i * 120, FLOOR_Y, i * 180 - 1000, 3200, stroke("#4a2e1a", 2, a=0.4))


def sunbeams(cv, t, light=1.0, motes=60):
    """shafts of light from the window falling down and to the left, dust in them"""
    x0, y0, x1, y1 = WIN
    for k in range(4):
        a0 = x0 + 30 + k * 100
        cv.drawPath(poly([(a0, y0 + 200), (a0 + 70, y0 + 200), (a0 - 900, FLOOR_Y + 300), (a0 - 1080, FLOOR_Y + 300)]),
                    fill("#ffe6b0", (0.07 + 0.03 * math.sin(t * 0.7 + k)) * light, blur=36))
    for i in range(motes):
        u = hash01(i, 91)
        v = (hash01(i, 92) + 0.02 * t * (0.5 + hash01(i, 93))) % 1.0
        yy = lerp(y1 - 300, FLOOR_Y, v)
        xx = lerp(x0, x1, u) - (yy - (y1 - 300)) * 0.55 + 20 * math.sin(t * 0.5 + i)
        cv.drawCircle(xx, yy, 2 + 3 * hash01(i, 94), fill("#fff4d8", 0.55 * light * (0.4 + 0.6 * hash01(i, 95))))


TABLE_D = 380.0      # how deep the table top looks from the front


def lib_table_front(cv, x, y, s=1.0, lamp=True, t=0.0):
    """a reading table seen from the front and a little above (its near edge
    at y, the far edge TABLE_D higher)"""
    w = 1500 * s
    d = TABLE_D * s
    top = poly([(x - w / 2 + 120 * s, y - d), (x + w / 2 - 120 * s, y - d), (x + w / 2, y), (x - w / 2, y)])
    cv.drawPath(top, fill("#000", shader=lin((0, y - d), (0, y), ["#7a4e2c", "#a87446"])))
    for k in range(7):
        cv.drawLine(x - w / 2 + 120 * s - k * 6, y - d + 50 * k * s + 20, x + w / 2 - 120 * s + k * 6,
                    y - d + 50 * k * s + 24, stroke("#6a4224", 2, a=0.35))
    cv.drawPath(poly([(x - w / 2 + 120 * s, y - d), (x + w / 2 - 120 * s, y - d), (x + w / 2 - 110 * s, y - d + 20 * s),
                      (x - w / 2 + 110 * s, y - d + 20 * s)]), fill("#ffe0a8", 0.18, blur=6))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y, x + w / 2, y + 44 * s), fill("#5a361c"))
    cv.drawRect(skia.Rect.MakeLTRB(x - w / 2, y + 44 * s, x + w / 2, y + 900 * s), fill("#24140a"))
    for sd in (-1, 1):
        cv.drawRect(skia.Rect.MakeLTRB(x + sd * (w / 2 - 60 * s) - 30 * s, y + 44 * s, x + sd * (w / 2 - 60 * s) + 30 * s,
                                       y + 900 * s), fill("#4a2c16"))


def bankers_lamp(cv, x, y, s=1.0, on=1.0):
    """(x, y) its foot on the table"""
    cv.drawPath(ellipse(x, y, 60 * s, 14 * s), fill("#b8923a"))
    cv.drawLine(x, y, x, y - 150 * s, stroke("#b8923a", 10 * s))
    sh = poly([(x - 130 * s, y - 150 * s), (x + 130 * s, y - 150 * s), (x + 100 * s, y - 210 * s), (x - 100 * s, y - 210 * s)])
    cv.drawPath(sh, fill("#2e6a46", shader=lin((0, y - 210 * s), (0, y - 150 * s), ["#4a8a62", "#1e4a30"])))
    cv.drawPath(ellipse(x, y - 150 * s, 130 * s, 10 * s), fill("#ffe8a8", on))
    cv.drawPath(ellipse(x, y - 140 * s, 160 * s, 50 * s), fill("#ffe0a0", 0.25 * on, blur=20 * s))


def table_book(cv, x, y, s=1.0, notes=True, a=1.0):
    """the book lying open on the table, seen low (a flattened spread)"""
    w, h = 170 * s, 70 * s
    cv.drawPath(poly([(x - w - 10 * s, y + 6 * s), (x + w + 10 * s, y + 6 * s), (x + w, y - h), (x - w, y - h)]),
                fill(CLOTH_SH, a))
    for sd in (-1, 1):
        pg = skia.Path()
        pg.moveTo(x, y - h * 0.9)
        pg.quadTo(x + sd * w * 0.5, y - h * 1.08, x + sd * w * 0.96, y - h * 0.94)
        pg.lineTo(x + sd * w * 1.02, y - 2 * s)
        pg.quadTo(x + sd * w * 0.5, y - 10 * s, x, y + 4 * s)
        pg.close()
        cv.drawPath(pg, fill(PAPER_C, a))
        for k in range(5):
            yy = y - h * 0.8 + k * 11 * s
            cv.drawLine(x + sd * 16 * s, yy, x + sd * (w * 0.8), yy - 2 * s, stroke("#7a7064", 1.6 * s, a=0.5 * a))
        if notes:
            cv.drawLine(x + sd * w * 0.86, y - h * 0.7, x + sd * w * 0.95, y - h * 0.5, stroke(PENCIL, 2 * s, a=0.6 * a))
    cv.drawLine(x, y - h * 0.9, x, y + 4 * s, stroke("#000", 2 * s, a=0.25 * a))


def render_library(Rr, st, t):
    """the public library on an autumn afternoon.  st: view ('wall' | 'table'),
    cam, light, our_k (the book pulled out 0..1), our_glow, people [bust dicts:
    x, y, s, view ('front' | 'back'), world coords], table (y of a reading
    table's near edge, view 'table'), lamp, items [fn(cv, t)] on the table,
    hands [fn(cv, t, cam)] on screen, era ('now' | '1976'), past"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    cam = st.get("cam") or WD.Camera()
    light = st.get("light", 1.0)
    view = st.get("view", "wall")
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    depth = 1.0 if view == "wall" else 0.55
    with cam.layer(cv, depth), lit(cv, (0.92, 0.88, 0.84), "#ffe0b0", 0.4 * light, (650, -700), 2200):
        if view == "table":
            cv.translate(540, 900)
            cv.scale(0.62, 0.62)
            cv.translate(-540, -900)
        library_wall(cv, t, light, st.get("our_k", 0.0), st.get("our_glow", 0.0), st.get("era", "now"))
    bg = to_bgr_float(s1)
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])
    s3, c3 = T._surf()
    with cam.layer(c3, depth):
        if view == "table":
            c3.translate(540, 900)
            c3.scale(0.62, 0.62)
            c3.translate(-540, -900)
        sunbeams(c3, t, light)
    bg = bg + to_bgra_float(s3)[..., :3]

    def draw(c2):
        with cam.layer(c2, 1.0):
            ty = st.get("table", 1720)
            far = ty - TABLE_D
            for p in st.get("people", ()):
                q = dict(p, t=t + p.get("t_off", 0.0))
                q.setdefault("bot", 760)
                if view == "table":
                    c2.save()
                    c2.clipRect(skia.Rect.MakeLTRB(-3000, -3000, 4000, far + 2))
                if p.get("view") == "back":
                    back_bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0), q)
                elif p.get("view") == "figure":
                    figure(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0), q)
                else:
                    bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0), q)
                if view == "table":
                    c2.restore()
            if view == "table":
                lib_table_front(c2, 540, ty, 1.0)
                if st.get("lamp", True):
                    bankers_lamp(c2, st.get("lamp_x", 900), far + 70, 1.1)
                for fn in st.get("items", ()):
                    fn(c2, t)
                for p in st.get("people", ()):
                    if p.get("view", "front") == "front":
                        bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0),
                             dict(p, t=t + p.get("t_off", 0.0), only="arms"))
            for fn in st.get("extra", ()):
                fn(c2, t)
    fg = R._people_layer(draw, st.get("amb", (0.95, 0.92, 0.9)), 0.45 * light, key_at=(900, 200), key="#ffe2b8")
    img = over_premul(bg, fg)
    hands = st.get("hands", ())
    if hands:
        s2 = new_surface()
        c2 = s2.getCanvas()
        c2.clear(skia.Color4f(0, 0, 0, 0))
        for fn in hands:
            fn(c2, t, cam)
        img = over_premul(img, to_bgra_float(s2))
    return _finish_b(img, st, t, cam)


def pull_hand(k, who="nora", push=False):
    """a hands entry: a hand rises to the slot on the bottom shelf, a finger
    hooks the top of the spine, and tips it out toward us (k 0..1: 0..0.35
    reaching, 0.35..1 pulling).  push: the other way (putting it back)"""
    def fn(cv, t, cam):
        ox, ob, ow, oh = OUR_SLOT
        u = smooth(clamp(k / 0.35)) if not push else 1.0
        v = smooth(clamp((k - 0.35) / 0.65))
        tip = cam.to_screen(1.0, ox, ob - oh - 4 + 80 * v)
        z = cam.zoom
        hs = 0.72 * z
        wx, wy = tip[0] + lerp(240, 150, u) * z, tip[1] + lerp(900, 200, u) * z + 160 * v * z
        book_hand(cv, wx, wy, hs, -30, who, side=1, curl=lerp(0.1, 0.62, u), thumb=0.3)
    return fn


# ================================================================= Grandma's kitchen
FRIDGE = (-80.0, 330.0, 330.0, 1600.0)       # x0, y0, x1, y1
KWIN = (690.0, 380.0, 1050.0, 900.0)
PHOTO_AT = (130.0, 640.0)                      # the photo on the fridge (centre)
LIST_AT = (170.0, 1010.0)                      # her shopping list (top left corner)
LIST_LINES = ["milk", "eggs", "tea bags", "lemons", "biscuits"]


def fountain_photo(cv, x, y, s=1.0, rot=0.0, a=1.0):
    """the faded colour print of a young couple at a fountain, 1976 (him in
    a blue scarf), with a white border"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-112, -132, 232, 280, 4), fill("#000", 0.3 * a, blur=8))
        cv.drawRect(skia.Rect.MakeLTRB(-116, -140, 116, 140), fill("#f8f4ea", a))
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(-100, -124, 100, 84))
        cv.drawRect(skia.Rect.MakeLTRB(-100, -124, 100, 84), fill("#000", shader=lin((0, -124), (0, 84),
                                                                                     ["#d8e0d8", "#c8d0b0"])))
        for i in range(5):
            cv.drawCircle(-100 + 50 * i, -60 + 10 * hash01(i, 5), 40, fill("#8aa070", 0.8 * a))
        cv.drawPath(ellipse(0, 70, 90, 16), fill("#b8b0a0", a))      # the fountain's rim
        cv.drawRect(skia.Rect.MakeLTRB(-8, -10, 8, 64), fill("#c8c0b0", a))
        for sd in (-1, 1):
            jet = skia.Path()
            jet.moveTo(0, -10)
            jet.quadTo(sd * 30, -50, sd * 50, 40)
            cv.drawPath(jet, stroke("#ffffff", 3, a=0.7 * a))
        st_j = dict(who="june", t=0.0, smile=0.8, turn=0.3, arms="none", bot=600)
        st_s = dict(who="sam", t=0.0, smile=0.8, turn=-0.3, arms="none", bot=600)
        bust(cv, -38, -6, 0.22, st_j)
        bust(cv, 40, -12, 0.23, st_s)
        cv.restore()
        cv.drawRect(skia.Rect.MakeLTRB(-100, -124, 100, 84), fill("#d8a860", 0.12 * a))
        CF.handwriting(cv, ["Dec. '76"], -40, 122, HAND_JUNE, 26, "#5a5a6a", alpha=0.8 * a)


def shopping_list(cv, x, y, s=1.0, rot=0.0, star_k=1.0, a=1.0, hl=0.0):
    """her list on the fridge, in her hand -- and the little star"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(4, 8, 200, 300, 3), fill("#000", 0.25 * a, blur=6))
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, 200, 300), fill("#fbf6e8", a))
        for k in range(7):
            cv.drawLine(0, 50 + 38 * k, 200, 50 + 38 * k, stroke("#a8c0d8", 1.2, a=0.6 * a))
        cv.drawLine(28, 0, 28, 300, stroke("#e8a0a0", 1.2, a=0.6 * a))
        CF.handwriting(cv, LIST_LINES, 38, 44, HAND_JUNE, 25, INK_GRAN, alpha=0.88 * a, line_h=38)
        if hl > 0:
            cv.drawCircle(150, 236, 40, fill("#fff2b0", 0.5 * hl, blur=14))
        doodle_star(cv, 150, 236, 16, star_k, ink=INK_GRAN, a=0.9 * a, w=2.4, seed=4)
        cv.drawCircle(100, 2, 14, fill("#d84a4a", a))           # the magnet
        cv.drawCircle(96, -2, 5, fill("#ffffff", 0.5 * a))


def teapot(cv, x, y, s=1.0, col="#e8d8c0", steam=0.0, t=0.0):
    """(x, y) its foot"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(ellipse(0, 0, 90, 14), fill("#000", 0.2, blur=8))
        body = spline([(-80, -10), (-92, -70), (-60, -120), (0, -130), (60, -120), (92, -70), (80, -10), (0, 0)])
        cv.drawPath(body, fill(col, shader=lin((-90, 0), (90, 0), [shade(col, 0.85), shade(col, 1.08), shade(col, 0.8)])))
        for k in range(3):     # little painted roses
            cv.drawCircle(-40 + 40 * k, -70, 10, fill("#d88a8a", 0.8))
            cv.drawCircle(-46 + 40 * k, -62, 6, fill("#7aa070", 0.8))
        cv.drawPath(ellipse(0, -130, 50, 12), fill(shade(col, 0.9)))
        cv.drawCircle(0, -146, 12, fill(shade(col, 0.95)))
        sp = skia.Path()
        sp.moveTo(80, -50)
        sp.quadTo(130, -60, 140, -110)
        cv.drawPath(sp, stroke(shade(col, 0.9), 18))
        hd = skia.Path()
        hd.moveTo(-84, -90)
        hd.cubicTo(-150, -100, -150, -30, -84, -40)
        cv.drawPath(hd, stroke(shade(col, 0.88), 14))
        if steam > 0:
            for i in range(2):
                p = skia.Path()
                p.moveTo(140, -116)
                for j in range(1, 6):
                    p.lineTo(140 + 12 * math.sin(t * 2 + j + i), -116 - j * 26)
                cv.drawPath(p, stroke("#ffffff", 6, a=0.25 * steam, blur=4))


def kitchen_wall(cv, t, light=1.0):
    D.wallpaper(cv, -1400, -1200, 2500, 1500, "#d6dcc4", kind="sprig")
    x0, y0, x1, y1 = KWIN
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#000", shader=lin((0, y0), (0, y1),
                                                                            ["#b8d8f0", "#e8f0e0"])))
    for i in range(6):
        cv.drawCircle(x0 + 70 * i, y1 - 80 - 60 * hash01(i, 3), 80, fill("#8ab07a", 0.8, blur=4))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), stroke("#f4efe4", 26))
    cv.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke("#f4efe4", 12))
    cv.drawLine(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, stroke("#f4efe4", 12))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 40, y1 + 10, x1 + 40, y1 + 44), fill("#f4efe4"))
    cv.drawPath(rrect(x0 + 40, y1 - 60, 90, 70, 10), fill("#c87a5a"))         # a pot of herbs on the sill
    for k in range(7):
        cv.drawPath(ellipse(x0 + 85 + 30 * math.cos(k * 0.9), y1 - 80 - 30 * abs(math.sin(k)), 12, 26), fill("#5a9a5a"))
    for sd, cx in ((-1, x0 - 20), (1, x1 + 20)):                              # gingham cafe curtains
        cur = poly([(cx - 70, y0 - 40), (cx + 70, y0 - 40), (cx + 60, y1 - 10), (cx - 60, y1 - 10)])
        cv.drawPath(cur, fill("#f4e4e0"))
        for k in range(8):
            cv.drawLine(cx - 66 + 18 * k, y0 - 40, cx - 60 + 17 * k, y1 - 10, stroke("#d87a7a", 5, a=0.45))
        for k in range(12):
            yy = y0 - 30 + 70 * k
            if yy < y1:
                cv.drawLine(cx - 66, yy, cx + 66, yy, stroke("#d87a7a", 5, a=0.45))
    cv.drawLine(x0 - 110, y0 - 44, x1 + 110, y0 - 44, stroke("#8a6a4a", 8))
    # a shelf with jars, a wall clock
    cv.drawRect(skia.Rect.MakeLTRB(380, 560, 640, 578), fill("#a07a52"))
    for k, col in enumerate(("#e8c070", "#c86a4a", "#f0e8d8", "#8ab07a")):
        cv.drawPath(rrect(392 + 62 * k, 470, 50, 90, 8), fill(col, 0.9))
        cv.drawPath(rrect(392 + 62 * k, 462, 50, 18, 4), fill("#9a8a7a"))
    cv.drawCircle(510, 330, 70, fill("#f8f4ea"))
    cv.drawCircle(510, 330, 70, stroke("#8a6a4a", 8))
    cv.drawLine(510, 330, 510, 284, stroke("#3a3a3a", 5))
    cv.drawLine(510, 330, 546, 344, stroke("#3a3a3a", 5))
    # the fridge: a rounded cream one, its door covered in bits
    fx0, fy0, fx1, fy1 = FRIDGE
    cv.drawPath(rrect(fx0 + 10, fy0 + 10, fx1 - fx0, fy1 - fy0, 40), fill("#000", 0.25, blur=20))
    cv.drawPath(rrect(fx0, fy0, fx1 - fx0, fy1 - fy0, 40), fill("#000", shader=lin((fx0, 0), (fx1, 0),
                                                                                   ["#e6dcc4", "#f6eedc", "#d8ccb0"])))
    cv.drawLine(fx0 + 10, fy0 + 380, fx1 - 10, fy0 + 380, stroke("#c8bca0", 4))
    cv.drawPath(rrect(fx1 - 50, fy0 + 120, 22, 200, 10), fill("#c8ccd0"))
    cv.drawPath(rrect(fx1 - 50, fy0 + 440, 22, 260, 10), fill("#c8ccd0"))
    fountain_photo(cv, *PHOTO_AT, 0.95, -5)
    shopping_list(cv, *LIST_AT, 1.0, 4)
    for k, (mx, my, col) in enumerate(((60, 900, "#f2c230"), (40, 1240, "#5a9ad8"), (250, 460, "#7ab07a"))):
        cv.drawCircle(mx, my, 16, fill(col))
    with Xf(cv, -20, 1300, rot=-6):      # a child's drawing, years old
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, 230, 180), fill("#fdfcf8"))
        cv.drawCircle(60, 60, 30, fill("#f2c230", 0.9))
        R.heart(cv, 150, 100, 0.3, col="#e86a6a")
        CF.handwriting(cv, ["GRAN"], 40, 160, HAND_SAM, 34, "#5a8ad8", alpha=0.8)


def render_kitchen(Rr, st, t):
    """Grandma's kitchen in the afternoon.  st: cam, people [bust dicts: x, y,
    s] (seated behind the table), table (y of its near edge; None = no table),
    items [fn(cv, t)] on the table, light, bg_blur, fridge (dict(star_k, hl)
    -- drawn again for a close-up), past"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    cam = st.get("cam") or WD.Camera()
    light = st.get("light", 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.8), lit(cv, (0.96, 0.92, 0.88), "#fff0d0", 0.4 * light, (900, 500), 1800):
        kitchen_wall(cv, t, light)
        fr = st.get("fridge")
        if fr:
            shopping_list(cv, *LIST_AT, 1.0, 4, star_k=fr.get("star_k", 1.0), hl=fr.get("hl", 0.0))
    bg = to_bgr_float(s1)
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])
    s3, c3 = T._surf()
    with cam.layer(c3, 0.8):
        x0, y0, x1, y1 = KWIN
        c3.drawPath(poly([(x0, y0), (x1, y0), (x1 - 300, 2200), (x0 - 900, 2200)]), fill("#fff0c8", 0.08 * light,
                                                                                        blur=50))
    bg = bg + to_bgra_float(s3)[..., :3]

    def draw(c2):
        with cam.layer(c2, 1.0):
            ty = st.get("table", 1720)
            far = ty - TABLE_D if ty else 1e9
            for p in st.get("people", ()):
                q = dict(p, t=t + p.get("t_off", 0.0))
                q.setdefault("bot", 760)
                c2.save()
                c2.clipRect(skia.Rect.MakeLTRB(-3000, -3000, 4000, far + 2))
                bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0), q)
                c2.restore()
            if ty:
                w = 1700
                top = poly([(540 - w / 2 + 140, far), (540 + w / 2 - 140, far), (540 + w / 2, ty), (540 - w / 2, ty)])
                c2.drawPath(top, fill("#f6f0e6"))
                c2.save()
                c2.clipPath(top)
                for k in range(-20, 24):     # a red gingham cloth
                    c2.drawLine(540 + k * 60, far, 540 + k * 80, ty, stroke("#d86a6a", 16, a=0.35))
                for k in range(9):
                    yy = far + (ty - far) * (k / 8) ** 1.1
                    c2.drawLine(-400, yy, 1500, yy, stroke("#d86a6a", 10 + 6 * k / 8, a=0.35))
                c2.restore()
                c2.drawRect(skia.Rect.MakeLTRB(540 - w / 2, ty, 540 + w / 2, ty + 70), fill("#efe6d8"))
                c2.drawRect(skia.Rect.MakeLTRB(540 - w / 2, ty + 70, 540 + w / 2, ty + 900), fill("#3a2a1e"))
                for fn in st.get("items", ()):
                    fn(c2, t)
                for p in st.get("people", ()):
                    if p.get("arms") in ("table", "write", "mouth", "tissue"):
                        bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0),
                             dict(p, t=t + p.get("t_off", 0.0), only="arms"))
            for fn in st.get("extra", ()):
                fn(c2, t)
    fg = R._people_layer(draw, st.get("amb", (0.96, 0.93, 0.9)), 0.4 * light, key_at=(900, 500), key="#fff0d0")
    img = over_premul(bg, fg)
    return _finish_b(img, st, t, cam)


# ================================================================= his armchair
def render_lounge(Rr, st, t):
    """the living room: his empty armchair in the window light, the blue
    scarf over its arm, their photo and a lamp on the side table.  st: cam,
    light, scarf (0..1), people [bust dicts]"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    cam = st.get("cam") or WD.Camera()
    light = st.get("light", 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    floor = 1640.0
    with cam.layer(cv, 1.0), lit(cv, (0.86, 0.82, 0.8), "#ffe0b0", 0.55 * light, (200, 500), 1600):
        D.wallpaper(cv, -1400, -1200, 2500, floor, "#d8c8b0", kind="stripe")
        cv.drawRect(skia.Rect.MakeLTRB(-1400, floor - 140, 2500, floor), fill("#e8dcc8"))
        cv.drawRect(skia.Rect.MakeLTRB(-1400, floor - 150, 2500, floor - 136), fill("#b8a888"))
        # the window, left, with net curtains
        wx0, wy0, wx1, wy1 = -260.0, 260.0, 220.0, 1100.0
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), fill("#000", shader=lin((0, wy0), (0, wy1),
                                                                                    ["#cfe4f2", "#fff0d8"])))
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), stroke("#f4efe4", 26))
        cv.drawLine((wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1, stroke("#f4efe4", 12))
        cv.drawRect(skia.Rect.MakeLTRB(wx0, wy0, wx1, wy1), fill("#ffffff", 0.35))
        for k in range(14):
            cv.drawLine(wx0 + 34 * k, wy0, wx0 + 34 * k + 6, wy1, stroke("#ffffff", 3, a=0.4))
        # a picture on the wall
        cv.drawRect(skia.Rect.MakeLTRB(470, 330, 760, 560), fill("#8a6a3a"))
        cv.drawRect(skia.Rect.MakeLTRB(486, 346, 744, 544), fill("#000", shader=lin((0, 346), (0, 544),
                                                                                    ["#c8d8e0", "#a8c090"])))
        cv.drawPath(poly([(486, 544), (560, 460), (620, 500), (700, 430), (744, 470), (744, 544)]), fill("#6a8a5a"))
        # the rug and the floor
        cv.drawRect(skia.Rect.MakeLTRB(-1400, floor, 2500, 3000), fill("#000", shader=lin((0, floor), (0, 2400),
                                                                                          ["#6a4a32", "#8a6444"])))
        cv.drawPath(ellipse(560, floor + 200, 640, 140), fill("#a85a4a"))
        cv.drawPath(ellipse(560, floor + 200, 580, 116), stroke("#e8c08a", 6))
        # the armchair (his), the scarf over its arm
        cx_, cs = 520.0, 0.72
        D.armchair(cv, cx_, floor, cs, part="back", col="#7a8a6a")
        D.armchair(cv, cx_, floor, cs, part="front", col="#7a8a6a")
        sk = st.get("scarf", 1.0)
        if sk > 0:
            seat = floor - 340 * cs
            ax = cx_ - 330 * cs
            atop = seat - 222 * cs
            sp = skia.Path()
            sp.moveTo(cx_ + 60, seat - 6)
            sp.cubicTo(cx_ - 60, seat - 30, ax + 70, atop + 10, ax + 10, atop)
            sp.cubicTo(ax - 50, atop - 4, ax - 80, atop + 40, ax - 84, atop + 120)
            sp.lineTo(ax - 88, atop + 300)
            cv.drawPath(sp, stroke(SCARF_SH, 62, a=sk))
            cv.drawPath(sp, stroke(SCARF, 52, a=sk))
            pm = skia.PathMeasure(sp, False)
            L = pm.getLength()
            for k in range(1, 22):      # the knit
                pos, tan = pm.getPosTan(L * k / 22)
                nx, ny = -tan.y(), tan.x()
                cv.drawLine(pos.x() - nx * 20, pos.y() - ny * 20, pos.x() + nx * 20, pos.y() + ny * 20,
                            stroke(SCARF_SH, 3, a=0.5 * sk))
            for k in range(6):          # fringe
                cv.drawLine(ax - 110 + 9 * k, atop + 300, ax - 112 + 9 * k, atop + 340, stroke(SCARF, 5, a=sk))
        # the side table: a lamp and their photo
        ty = D.side_table(cv, 950, floor, 0.8)
        D.table_lamp(cv, 1010, ty, 0.8, on=0.6)
        with Xf(cv, 900, ty - 90, rot=-4):
            cv.drawRect(skia.Rect.MakeLTRB(-70, -90, 70, 90), fill("#b8923a"))
            cv.drawRect(skia.Rect.MakeLTRB(-58, -78, 58, 78), fill("#e8e0d0"))
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(-58, -78, 58, 78))
            bust(cv, -22, -10, 0.2, dict(who="gran", smile=0.8, turn=0.3, arms="none", bot=600))
            bust(cv, 24, -16, 0.21, dict(who="gpa", smile=0.8, turn=-0.3, arms="none", bot=600))
            cv.restore()
    bg = to_bgr_float(s1)
    s3, c3 = T._surf()
    with cam.layer(c3, 1.0):
        c3.drawPath(poly([(-260, 260), (220, 260), (900, 1700), (200, 1800)]), fill("#ffe8b8", 0.14 * light, blur=60))
        for i in range(40):
            px = -100 + 900 * hash01(i, 31) + 20 * math.sin(t * 0.4 + i)
            py = 300 + 1300 * ((hash01(i, 32) + 0.01 * t) % 1.0)
            c3.drawCircle(px, py, 2 + 2 * hash01(i, 33), fill("#fff0d0", 0.5 * light))
    img = bg + to_bgra_float(s3)[..., :3]

    def draw(c2):
        with cam.layer(c2, 1.0):
            for p in st.get("people", ()):
                q = dict(p, t=t)
                q.setdefault("bot", 760)
                bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0), q)
    if st.get("people"):
        img = over_premul(img, R._people_layer(draw, (0.95, 0.9, 0.88), 0.4, key_at=(0, 500)))
    return _finish_b(img, st, t, cam)


# ================================================================= 1976: the park, the fountain
def fountain(cv, x, y, s=1.0, t=0.0):
    """a stone fountain: (x, y) the front of the basin's rim at the ground"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(ellipse(0, 0, 420, 70), fill("#000", 0.2, blur=16))
        cv.drawPath(ellipse(0, -60, 400, 80), fill("#b8ae9c"))
        cv.drawRect(skia.Rect.MakeLTRB(-400, -60, 400, 10), fill("#a89e8a"))
        cv.drawPath(ellipse(0, 10, 400, 70), fill("#a89e8a"))
        cv.drawPath(ellipse(0, -66, 370, 64), fill("#7a9aa0"))      # the water
        for k in range(5):
            r = (60 + 300 * ((t * 0.3 + k / 5) % 1.0))
            cv.drawPath(ellipse(0, -66, r, r * 0.17), stroke("#ffffff", 3, a=0.4 * (1 - r / 360)))
        cv.drawRect(skia.Rect.MakeLTRB(-34, -330, 34, -60), fill("#b8ae9c"))
        cv.drawPath(ellipse(0, -330, 150, 30), fill("#c8bea8"))
        cv.drawPath(ellipse(0, -340, 130, 22), fill("#8aa8b0"))
        cv.drawRect(skia.Rect.MakeLTRB(-14, -430, 14, -340), fill("#c8bea8"))
        for i in range(10):          # the jets: arcs of droplets
            ang = -1 + i * 0.22
            for j in range(9):
                q = ((t * 1.4 + j / 9 + i * 0.07) % 1.0)
                px = math.sin(ang) * 260 * q
                py = -440 - 200 * q + 330 * q * q
                cv.drawCircle(px, py, 6 * (1 - 0.4 * q), fill("#eef8ff", 0.8))
        for i in range(30):
            ang = 2 * math.pi * i / 30
            cv.drawCircle(150 * math.cos(ang), -330 + 30 * math.sin(ang) + 40 * ((t * 2 + i * 0.1) % 1.0), 3,
                          fill("#eef8ff", 0.6))


def park_bg(cv, t):
    horizon = 1180.0
    cv.drawRect(skia.Rect.MakeLTRB(-1400, -1400, 2500, horizon), fill("#000", shader=lin(
        (0, -400), (0, horizon), ["#a8c4d8", "#e8e0cc", "#f6e4c4"])))
    cv.drawCircle(820, 300, 180, fill("#fff4d8", 0.5, blur=70))
    for i in range(16):        # far trees
        tx = -900 + 210 * i
        cv.drawCircle(tx, horizon - 90 - 60 * hash01(i, 1), 150 + 60 * hash01(i, 2),
                      fill(("#a8925a", "#b87a4a", "#8a8a5a")[i % 3], 0.85))
    cv.drawRect(skia.Rect.MakeLTRB(-1400, horizon, 2500, 3200), fill("#000", shader=lin(
        (0, horizon), (0, 2200), ["#9aa06a", "#6e8048"])))
    path = poly([(400, horizon), (680, horizon), (1500, 3200), (-400, 3200)])       # the path to the fountain
    cv.drawPath(path, fill("#d8c8a8"))
    for i in range(60):        # fallen leaves on the grass
        lx, ly = -600 + 2200 * hash01(i, 11), horizon + 1600 * hash01(i, 12) ** 1.5
        cv.drawPath(ellipse(lx, ly, 10, 5), fill(("#c86a2a", "#d8a03a", "#a84a2a")[i % 3], 0.8))
    for sd, x in ((-1, -260), (1, 1340)):       # big trees at the sides
        cv.drawRect(skia.Rect.MakeLTRB(x - 40, 200, x + 40, horizon + 120), fill("#5a4030"))
        for k in range(9):
            cv.drawCircle(x + sd * (-120 + 240 * hash01(k, sd, 3)), 100 + 300 * hash01(k, sd, 4),
                          140 + 60 * hash01(k, sd, 5), fill(("#c87a3a", "#d8a04a", "#b85a2a")[k % 3], 0.92))
    # a bench and a lamp post
    cv.drawRect(skia.Rect.MakeLTRB(860, horizon + 40, 1180, horizon + 60), fill("#7a5a3a"))
    cv.drawRect(skia.Rect.MakeLTRB(860, horizon - 20, 1180, horizon), fill("#7a5a3a"))
    cv.drawLine(170, horizon + 160, 170, horizon - 420, stroke("#2e2e2e", 14))
    cv.drawPath(rrect(140, horizon - 480, 60, 70, 10), fill("#3a3a3a"))


def render_park(Rr, st, t):
    """1976: the park by the fountain on a December Saturday.  st: cam,
    people [dicts: x, y, s, view ('figure' | 'front' | 'back')], leaves,
    bg_blur, past (the faded film; the blue scarf keeps its colour)"""
    t = st.get("tw", t)
    import toon_world as WD
    from toon import lit, over_premul
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.7):
        park_bg(cv, t)
        fountain(cv, 540, 1300, 1.0, t)
    bg = to_bgr_float(s1)
    if st.get("bg_blur", 0) > 0.5:
        bg = cv2.GaussianBlur(bg, (0, 0), st["bg_blur"])

    def draw(c2):
        with cam.layer(c2, 1.0):
            for p in st.get("people", ()):
                q = dict(p, t=t + p.get("t_off", 0.0))
                v = p.get("view", "figure")
                if v == "figure":
                    figure(c2, p.get("x", 540), p.get("y", 900), p.get("s", 0.5), q)
                elif v == "back":
                    q.setdefault("bot", 760)
                    back_bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0), q)
                else:
                    q.setdefault("bot", 760)
                    bust(c2, p.get("x", 540), p.get("y", 900), p.get("s", 1.0), q)
    img = over_premul(bg, R._people_layer(draw, (0.95, 0.92, 0.9), 0.35, key_at=(820, 300), key="#fff0d0"))
    return _finish_b(img, st, t, cam)


def point_hand(who, at_fn, s=1.0, rot=-25.0):
    """a hands entry: a finger pointing at (tracing) a spot; at_fn(t) -> world point"""
    def fn(cv, t, pens, cam):
        p = at_fn(t)
        if p is None:
            return
        x, y = cam.to_screen(1.0, *p)
        P = pal(who)
        k1, k2 = SLEEVE_OF[who]
        z = s * cam.zoom
        r = math.radians(rot)
        L = 300 * z          # from the fingertip back to the wrist
        wx, wy = x - math.sin(r) * L, y + math.cos(r) * L
        cv.drawPath(ellipse(wx + 60 * z, wy + 60 * z, 160 * z, 110 * z), fill("#000", 0.15, blur=30))
        T.close_hand(cv, wx, wy, z, rot, P, curls=(0.0, 1.0, 1.0, 1.0), side=1, sleeve=P[k1], sleeve_sh=P[k2],
                     arm_len=1400, thumb=0.8, bow=False)
    return fn


def turn_hand(who, flip_fn, cx=540.0, cy=960.0, s=0.9):
    """a hands entry: a hand at the free corner of the page being turned"""
    def fn(cv, t, pens, cam):
        f = flip_fn(t)
        if f is None:
            return
        u = smooth(clamp(f))
        ex = cx + math.cos(u * math.pi) * PAGE_W
        ey = cy + PAGE_H / 2 - 120 - 60 * math.sin(u * math.pi)
        x, y = cam.to_screen(1.0, ex, ey)
        z = s * cam.zoom
        book_hand(cv, x + 120 * z, y + 260 * z, z, lerp(-30, 10, u), who, side=1, curl=0.35, thumb=0.6)
    return fn
