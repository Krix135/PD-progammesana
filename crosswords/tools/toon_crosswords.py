"""People, the kitchen, the desk and the puzzles for "The Crosswords" (2D, vector,
fully procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands and finishing pass).  New here:

  puzzles   real crosswords: every grid in PUZ interlocks, is numbered by the
            usual rule, and (his ones) reads as a message in number order.
            check() proves it.  card(): one of his, by hand; news(): the paper's
  people    Arthur and Nell in 1979, in 2001 and today; Poppy, their granddaughter
  places    the kitchen through the years and the seasons, his desk, the street
            in the rain
  props     the box, mugs, a birthday cake, an umbrella, his cardigan on his chair
"""
import math
import os
import sys

import cv2
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "two-coffees", "tools"))

import toon_coffee as V  # noqa: E402  (puts the other films' tools on the path)
from toon_coffee import (B, C, D, DT, K, L, PP, Q, R, SN, SS, WD, W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out,  # noqa
                         ellipse, fill, hash01, lerp, lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline,
                         stroke, to_bgr_float, to_bgra_float, _P, _mk, _sp, _hair_fill, text, F_XBOLD, F_BOLD, HAND, YELLOW,
                         heart, wall_clock, shine)

BLUE_INK, PENCIL, HER_INK = "#2a4a9a", "#3a3f4c", "#a02c6a"

# ================================================================= the puzzles
# (word, row, column, direction, clue)
PUZ = {
    "good": [("GOOD", 0, 1, "D", "Not bad"), ("MORNING", 0, 5, "D", "Tea and crossword time"), ("GORGEOUS", 1, 0, "A", "You")],
    "umbrella": [("TAKE", 0, 4, "D", "Don't leave"), ("YOUR", 1, 0, "D", "Not mine"), ("UMBRELLA", 3, 0, "A", "It's April, love")],
    "cake": [("EAT", 0, 1, "A", "Not just look"), ("THE", 0, 3, "D", "Definite article"), ("CAKE", 2, 0, "A", "Candles go on it")],
    "dress": [("WEAR", 0, 2, "D", "Put on"), ("THE", 1, 0, "A", "Definite article"), ("RED", 3, 2, "A", "Your colour"), ("DRESS", 3, 4, "D", "Back of the wardrobe")],
    "dance": [("DANCE", 0, 5, "A", "Two left feet? So what"), ("AROUND", 0, 6, "D", "In circles"), ("THE", 3, 4, "D", "You know this one"),
              ("KITCHEN", 4, 0, "A", "Best floor in town")],
    "never": [("NEVER", 0, 2, "D", "Not once"), ("STUCK", 0, 4, "D", "What I said I was"), ("SWEETHEART", 1, 0, "A", "You")],
    "n1980": [("SPOON", 0, 0, "A", "Stirs tea"), ("NURSE", 0, 4, "D", "Ward worker"), ("SIT", 0, 6, "A", "Take a chair"), ("ISLAND", 0, 7, "D", "Sea all round"),
              ("OTTER", 2, 0, "A", "River swimmer"), ("SUGAR", 3, 4, "A", "One lump?"), ("STONE", 4, 0, "A", "Pebble"), ("TENOR", 4, 1, "D", "High singer"),
              ("ANCHOR", 6, 0, "A", "Ship's hook")],
    "n2001": [("ROBIN", 0, 3, "D", "Red breast"), ("KETTLE", 0, 5, "D", "It whistles"), ("HONEY", 1, 2, "A", "Bees make it"), ("EAGLE", 1, 8, "D", "Big bird"),
              ("IDEA", 3, 0, "D", "Bright thought"), ("HEDGE", 5, 4, "A", "Garden wall"), ("HERE", 5, 4, "D", "In this place"), ("APPLE", 6, 0, "A", "One a day"),
              ("PEN", 8, 3, "A", "It writes")],
    "n2025": [("KETTLE", 0, 0, "D", "It whistles"), ("PEN", 0, 2, "A", "It writes"), ("PIANO", 0, 2, "D", "88 keys"), ("LOVE", 1, 7, "D", "Nil, in tennis"),
              ("TEA", 2, 0, "A", "Cuppa"), ("HONEY", 2, 5, "D", "Bees make it"), ("ORANGE", 4, 2, "A", "Fruit, or colour"), ("ROSE", 4, 3, "D", "It has thorns"),
              ("IDEA", 7, 1, "A", "Bright thought")],
    "npoppy": [("KETTLE", 0, 2, "D", "It whistles"), ("SIT", 0, 5, "A", "Take a chair"), ("SHORE", 0, 5, "D", "Edge of the sea"), ("TENOR", 2, 2, "A", "High singer"),
               ("PEN", 4, 4, "A", "It writes"), ("PIANO", 4, 4, "D", "88 keys"), ("APPLE", 6, 4, "A", "One a day"), ("SPOON", 7, 0, "A", "Stirs tea"),
               ("OPERA", 8, 4, "A", "Singing, at length")],
}
MESSAGES = {"good": "GOOD MORNING GORGEOUS", "umbrella": "TAKE YOUR UMBRELLA", "cake": "EAT THE CAKE", "dress": "WEAR THE RED DRESS",
            "dance": "DANCE AROUND THE KITCHEN", "never": "NEVER STUCK SWEETHEART"}


def cells(w):
    return [((w[1], w[2] + i) if w[3] == "A" else (w[1] + i, w[2])) for i in range(len(w[0]))]


def letters(key):
    return {q: ch for w in PUZ[key] for q, ch in zip(cells(w), w[0])}


def size(key):
    g = letters(key)
    return max(r for r, _ in g) + 1, max(c for _, c in g) + 1


def numbers(key):
    return {q: i + 1 for i, q in enumerate(sorted({(w[1], w[2]) for w in PUZ[key]}))}


def check():
    """every crossing agrees, no stray two-letter runs, it hangs together, and his read in order"""
    for key, ws in PUZ.items():
        g = {}
        for w in ws:
            for q, ch in zip(cells(w), w[0]):
                assert g.setdefault(q, ch) == ch, (key, w[0])
        runs = set()
        for r, c in g:
            for d, dr, dc in (("A", 0, 1), ("D", 1, 0)):
                if (r - dr, c - dc) not in g and (r + dr, c + dc) in g:
                    s_, a, b = "", r, c
                    while (a, b) in g:
                        s_, a, b = s_ + g[(a, b)], a + dr, b + dc
                    runs.add((s_, r, c, d))
        assert runs == {w[:4] for w in ws}, (key, runs ^ {w[:4] for w in ws})
        seen, todo = set(), [next(iter(g))]
        while todo:
            q = todo.pop()
            if q in g and q not in seen:
                seen.add(q)
                todo += [(q[0] + a, q[1] + b) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))]
        assert len(seen) == len(g), key
        if key in MESSAGES:
            assert " ".join(w[0] for w in sorted(ws, key=lambda w: (w[1], w[2], w[3]))) == MESSAGES[key], key
    return len(PUZ)


def grid(cv, x, y, cell, key, fills=None, inks=None, glow=None, hl=None, hk=0.0, hand=True):
    """the squares, their top left at (x, y).  fills {word: 0..1}, inks {word: colour}, glow {word: 0..1}, hl: a word to mark"""
    ws, g, nm = PUZ[key], letters(key), numbers(key)
    h_, w_ = size(key)
    fills, inks, glow = fills or {}, inks or {}, glow or {}
    ln = max(1.5, cell * .035)
    cv.drawRect(skia.Rect.MakeXYWH(x - ln, y - ln, w_ * cell + 2 * ln, h_ * cell + 2 * ln), fill("#23242c"))
    mark = set(cells(ws[hl])) if hl is not None else set()
    gl = {}
    for i, k in glow.items():
        for q in cells(ws[i]):
            gl[q] = max(gl.get(q, 0), k)
    for r, c in g:
        col = mix("#fffef8", "#ffe07a", clamp(max(gl.get((r, c), 0), hk if (r, c) in mark else 0)))
        cv.drawRect(skia.Rect.MakeXYWH(x + c * cell + ln, y + r * cell + ln, cell - 2 * ln, cell - 2 * ln), fill(col))
    for (r, c), n in nm.items():
        text(cv, str(n), x + (c + .17) * cell, y + (r + .3) * cell, F_BOLD, cell * .25, "#3a3a44")
    done = {}
    for i, k in fills.items():
        for j, q in enumerate(cells(ws[i])):
            u = clamp(k * len(ws[i][0]) - j)
            if u > done.get(q, (0,))[0]:
                done[q] = (u, inks.get(i, PENCIL), i)
    for (r, c), (u, ink, i) in done.items():
        sz = cell * (.92 if hand else .62)
        k = gl.get((r, c), 0)
        with Xf(cv, x + (c + .53) * cell, y + (r + .83) * cell, s=1 + .1 * k, rot=5 * (hash01(r, c, i) - .5)):
            text(cv, g[(r, c)], 0, 0, HAND if hand else F_BOLD, sz, ink, a=ease_out(u))


CW, CH = 820, 1160                      # one of his cards


def card_geo(key):
    h_, w_ = size(key)
    cell = min(690 / w_, 560 / h_, 128)
    return -w_ * cell / 2, -CH / 2 + 190 + (560 - h_ * cell) * .5, cell


def card_cell(x, y, s, key, i, k):
    """where the pencil is, k (0..1) of the way through word i, on a card centred at (x, y)"""
    gx, gy, cell = card_geo(key)
    w = PUZ[key][i]
    u = clamp(k) * len(w[0]) - .5
    r, c = (w[1], w[2] + u) if w[3] == "A" else (w[1] + u, w[2])
    return x + s * (gx + (c + .6) * cell), y + s * (gy + (r + .75) * cell)


def card(cv, x, y, s, key, day, fills=None, glow=None, rot=0.0, note=0.0, clue=None):
    """one of his crosswords: cream paper, ruled by hand, clues in his writing"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-CW / 2 + 10, -CH / 2 + 16, CW, CH, 14), fill("#1a0c04", .4, blur=16))
        cv.drawPath(rrect(-CW / 2, -CH / 2, CW, CH, 14), fill("#fdf6e2", shader=lin((-CW / 2, -CH / 2), (CW / 2, CH / 2), ["#fffaf0", "#f6e9c8"])))
        text(cv, f"Day {day}", 0, -CH / 2 + 128, HAND, 118, BLUE_INK)
        p = skia.Path()
        p.moveTo(-130, -CH / 2 + 150)
        p.quadTo(0, -CH / 2 + 164, 134, -CH / 2 + 146)
        cv.drawPath(p, stroke(BLUE_INK, 5, a=.6, cap="round"))
        gx, gy, cell = card_geo(key)
        grid(cv, gx, gy, cell, key, fills, glow=glow)
        nm = numbers(key)
        ws = PUZ[key]
        y0 = -CH / 2 + 850
        for i, w in enumerate(ws):
            dy = 66 if len(ws) > 3 else 78
            if note > 0:
                break
            yy = y0 + dy * i
            if clue == i:
                cv.drawPath(rrect(-370, yy - 50, 740, 64, 14), fill("#ffe07a", .7))
            text(cv, f"{nm[(w[1], w[2])]}", -340, yy, HAND, 56, "#c8453c")
            arrow(cv, -290, yy - 16, w[3])
            text(cv, f"{w[4]} ({len(w[0])})", -250, yy, HAND, 56, BLUE_INK, align="left")
        if note > 0:                    # under the last one
            for i, ln in enumerate(("I just wanted you", "to sit with me.")):
                k = clamp(note * 2 - i)
                cv.save()
                cv.clipRect(skia.Rect.MakeLTRB(-400, y0 - 60 + 110 * i, -400 + 800 * k, y0 + 70 + 110 * i))
                text(cv, ln, 0, y0 + 24 + 110 * i, HAND, 108, BLUE_INK)
                cv.restore()


def card_back(cv, x, y, s, k, rot=0.0):
    """turn the last one over"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-CW / 2 + 10, -CH / 2 + 16, CW, CH, 14), fill("#1a0c04", .4, blur=16))
        cv.drawPath(rrect(-CW / 2, -CH / 2, CW, CH, 14), fill("#fbf1d8", shader=lin((-CW / 2, -CH / 2), (CW / 2, CH / 2), ["#fff8ea", "#f2e2ba"])))
        lines = ("I just", "wanted you", "to sit", "with me.")
        for i, ln in enumerate(lines):
            u = clamp(k * len(lines) - i)
            yy = -250 + 180 * i
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(-400, yy - 180, -400 + 800 * u, yy + 90))
            text(cv, ln, 0, yy, HAND, 176, BLUE_INK)
            cv.restore()
        if k >= 1:
            text(cv, "- A", 220, 460, HAND, 110, BLUE_INK)


def clipping(cv, x, y, s, word, year, k=1.0, rot=0.0):
    """a corner of an old paper: the word he left her"""
    if k <= 0:
        return
    with Xf(cv, x, y, s=s * lerp(1.5, 1, ease_out(k)), rot=rot):
        n, c = len(word), 150
        w_ = n * c + 110
        zz = [(-w_ / 2, -130)] + [(-w_ / 2 + w_ * i / 14, -130 + 14 * (hash01(i, len(word)) - .5)) for i in range(1, 14)] + [(w_ / 2, -130), (w_ / 2, 120)]
        zz += [(w_ / 2 - w_ * i / 14, 120 + 16 * (hash01(i, len(word), 2) - .5)) for i in range(1, 14)] + [(-w_ / 2, 120)]
        cv.save()
        cv.translate(8, 14)
        cv.drawPath(poly(zz), fill("#1a0c04", .4 * k, blur=12))
        cv.restore()
        cv.drawPath(poly(zz), fill("#efe8d2", k))
        text(cv, str(year), 0, -82, F_BOLD, 40, "#7a7468", a=k)
        for i, ch in enumerate(word):
            x0 = -n * c / 2 + i * c
            cv.drawRect(skia.Rect.MakeXYWH(x0, -62, c, c), fill("#23242c", k))
            cv.drawRect(skia.Rect.MakeXYWH(x0 + 5, -57, c - 10, c - 10), fill("#ffe58c", k))
            text(cv, ch, x0 + c / 2, 62, HAND, 142, HER_INK, a=k)


def arrow(cv, x, y, d, col=BLUE_INK):
    with Xf(cv, x, y, rot=0 if d == "A" else 90):
        cv.drawLine(-14, 0, 14, 0, stroke(col, 4.5, cap="round"))
        for sd in (-1, 1):
            cv.drawLine(14, 0, 4, sd * 9, stroke(col, 4.5, cap="round"))


def news_cell(x, y, s, key, i, k):
    h_, w_ = size(key)
    w = PUZ[key][i]
    u = clamp(k) * len(w[0]) - .5
    r, c = (w[1], w[2] + u) if w[3] == "A" else (w[1] + u, w[2])
    return x + s * (-w_ * 45 + (c + .6) * 90), y + s * (-300 + (r + .75) * 90)


def news(cv, x, y, s, key, k=0.0, blank=0, his=None, hk=0.0, date="", rot=0.0):
    """the paper's crossword: his letters in blue, all but one word; hers in pink, k (0..1)"""
    his, h_, w_ = HIS if his is None else his, *size(key)
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawRect(skia.Rect.MakeXYWH(-690, -690, 1400, 1700), fill("#1a0c04", .35, blur=18))
        cv.drawRect(skia.Rect.MakeXYWH(-700, -700, 1400, 1700), fill("#efece2"))
        text(cv, "THE MORNING POST", 0, -560, F_XBOLD, 96, "#2a2a30")
        cv.drawRect(skia.Rect.MakeXYWH(-600, -520, 1200, 5), fill("#2a2a30"))
        text(cv, "CROSSWORD", -300, -450, F_BOLD, 50, "#2a2a30")
        text(cv, date, 330, -450, F_BOLD, 46, "#6a6a70")
        cv.drawRect(skia.Rect.MakeXYWH(-600, -415, 1200, 3), fill("#2a2a30"))
        for sd in (-1, 1):              # columns of print
            for i in range(44):
                cv.drawRect(skia.Rect.MakeXYWH(-650 if sd < 0 else 460, -340 + 28 * i, 190 * (.6 + .4 * hash01(i, sd + 4)), 9), fill("#a8a69e"))
        grid(cv, -w_ * 45, -300, 90, key, {**{i: (1 if i != blank else 0) for i in range(len(PUZ[key]))}, blank: k}, {i: his for i in range(9) if i != blank} | {blank: HER_INK},
             hl=blank, hk=hk)
        w = PUZ[key][blank]
        cv.drawPath(rrect(-400, 548, 800, 100, 18), fill("#ffe07a", .75))
        text(cv, f"{numbers(key)[(w[1], w[2])]} {'ACROSS' if w[3] == 'A' else 'DOWN'}:  {w[4]} ({len(w[0])})", 0, 616, F_BOLD, 50, "#2a2a30")
        for i in range(8):
            cv.drawRect(skia.Rect.MakeXYWH(-400, 700 + 28 * i, 760 * (.6 + .4 * hash01(i, 9)), 9), fill("#a8a69e"))


HIS = BLUE_INK


def writing(cv, x, y, who="nell", yr=2, s=1.0, tool="pencil", sleeve=None, lift=0.0):
    """a hand writing, the point of the pencil at (x, y)"""
    P = pal(who, yr)
    x, y = x + 40 * lift, y - 30 * lift
    col = sleeve or (OUT[who][yr]["top"])
    wx, wy = x + 150 * s, y + 175 * s
    for w_, c_ in ((118, shade(col, .75)), (104, col)):
        cv.drawLine(wx + 26 * s, wy + 40 * s, wx + 1094 * s, wy + 1960 * s, stroke(c_, w_ * s, cap="round"))
    cv.drawLine(wx + 14 * s, wy + 22 * s, wx + 44 * s, wy + 80 * s, stroke(P["skin_sh"], 62 * s, cap="round"))
    with Xf(cv, wx, wy, s=1.55 * s, rot=-36):
        cv.drawPath(spline([(-30, 26), (-36, -30), (-22, -62), (16, -66), (36, -34), (30, 26)], tension=.42), fill(P["skin_sh"]))
        cv.drawPath(spline([(-27, 26), (-33, -29), (-20, -59), (15, -63), (33, -33), (27, 26)], tension=.42), fill(P["skin"]))
    ang = math.degrees(math.atan2(-150, 118))
    cl = {"pencil": "#f2c230", "pen": "#24407e"}[tool]
    with Xf(cv, x, y, s=s, rot=ang):
        cv.drawPath(poly([(0, 0), (34, -9), (34, 9)]), fill("#f0d6a8" if tool == "pencil" else "#d8b45a"))
        cv.drawPath(poly([(0, 0), (12, -3), (12, 3)]), fill("#2a2a2a"))
        cv.drawPath(rrect(34, -11, 300, 22, 4), fill(cl))
        cv.drawRect(skia.Rect.MakeXYWH(34, -4, 300, 5), fill(shade(cl, 1.25)))
        if tool == "pencil":
            cv.drawPath(rrect(334, -11, 14, 22, 2), fill("#b8bcc4"))
            cv.drawPath(rrect(348, -11, 26, 22, 7), fill("#f2a0a8"))
    with Xf(cv, wx, wy, s=1.55 * s, rot=-36):       # fingers and thumb over it
        for i, (fx, fy, ln, a) in enumerate(((-16, -50, 48, -20), (2, -58, 44, -26), (18, -50, 36, -34))):
            with Xf(cv, fx, fy, rot=a):
                cv.drawPath(rrect(-10, -ln, 20, ln + 14, 10), fill(P["skin_sh"]))
                cv.drawPath(rrect(-9, -ln + 1, 18, ln + 12, 9), fill(P["skin"]))
        with Xf(cv, -28, -14, rot=6):
            cv.drawPath(rrect(-10, -58, 20, 66, 10), fill(P["skin_sh"]))
            cv.drawPath(rrect(-9, -57, 18, 64, 9), fill(P["skin"]))
            cv.drawPath(ellipse(0, -46, 6, 8), fill(mix(P["skin"], "#ffffff", .4)))


# ================================================================= people
ARTHUR = _mk(C.BOY, skin="#eebc98", skin_sh="#d09874", skin_dk="#a87150", blush="#e07a60", hair="#f2efe9", hair_hi="#ffffff", hair_sh="#bcb6ae",
             brow="#dcd6cc", lash="#4a3a30", iris_top="#1c3c4a", iris_bot="#5aa0b0", lips="#c07868", mouth="#4a1c1c", inner="#f4efe2", top="#4f7a56",
             kind="open", tash="#f2efe9", tash_sh="#b0aaa0")
NELL = _mk(C.MAYA, skin="#f6cfb4", skin_sh="#dba889", skin_dk="#b9826a", blush="#ec7f78", hair="#dedce2", hair_hi="#ffffff", hair_sh="#a4a2ae",
           brow="#a89e9c", lash="#3a2a28", iris_top="#22402a", iris_bot="#6aa86a", lips="#cc5f66", mouth="#4a1820", inner="#fbf4e6", top="#8a7ac0", kind="open")
POPPY = _mk(C.MAYA, skin="#fad6bc", skin_sh="#e0b092", skin_dk="#be8a70", blush="#f0827a", hair="#d8692c", hair_hi="#f8a860", hair_sh="#a04418",
            brow="#b0501e", lash="#4a2a1c", iris_top="#22402a", iris_bot="#6aa86a", lips="#d8686a", mouth="#5a1c24", inner="#f6f2ea", top="#f2b83c", kind="crew")
SS.CAST.update({"arthur": dict(P=ARTHUR, female=False, sw=1.05), "nell": dict(P=NELL, female=True, sw=.95), "poppy": dict(P=POPPY, female=True, sw=.8)})
YR = {"arthur": (dict(hair="#4e3020", hair_hi="#8a5c3c", hair_sh="#2c1a10", brow="#3e2618", tash="#4e3020", tash_sh="#2c1a10"),
                 dict(hair="#9a948c", hair_hi="#c8c2b8", hair_sh="#6e6860", brow="#7e776e", tash="#9a948c", tash_sh="#6e6860"), {}),
      "nell": (dict(hair="#cf6428", hair_hi="#f49a54", hair_sh="#963c14", brow="#a84c1c"),
               dict(hair="#c08a62", hair_hi="#e0b690", hair_sh="#8e6040", brow="#96683e"), {}), "poppy": ({}, {}, {})}
OUT = {"arthur": (dict(kind="open", top="#b06a34", inner="#f2d9a0"), dict(kind="open", top="#4a6a90", inner="#eef0f2"), dict(kind="open", top="#4f7a56", inner="#f4efe2")),
       "nell": (dict(kind="crew", top="#e0a02c"), dict(kind="open", top="#5a9a94", inner="#fbf4e6"), dict(kind="open", top="#8a7ac0", inner="#fbf4e6")),
       "poppy": (dict(kind="crew", top="#f2b83c"),) * 3}
WEAR = {"red": dict(kind="crew", top="#cc2e3c"), "coat": dict(kind="open", top="#3f6f9a", inner="#fbf4e6"), "his": dict(kind="open", top="#4f7a56", inner="#f2b83c"), "gown": dict(kind="open", top="#d88aa0", inner="#fff4ee")}


def pal(who, yr=2, wear=None):
    P = dict(SS.CAST[who]["P"])
    P.update(YR[who][yr])
    o = WEAR[wear] if wear else OUT[who][yr]
    P.update(o)
    P.update(L._shades(o["top"]))
    P.pop("stripe", None)
    return P


def _arthur_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    if st["yr"] == 2:
        for sd in (-1, 1):
            _sp(cv, c, s, [(sd * 50 + dx, -34), (sd * 68 + dx, -22), (sd * 70 + dx, 14), (sd * 58 + dx, 30), (sd * 46 + dx, 16)], fill(P["hair_sh"]))
    else:
        _sp(cv, c, s, [(-60 + dx, -46), (-62, 6), (-50, 28), (50, 28), (62, 6), (60 + dx, -46), (dx, -98)], fill(P["hair_sh"]))


def _arthur_front(cv, c, s, P, st):
    """1979: a mop and a moustache; 2001: going; today: gone, but for two tufts"""
    dx = st.get("turn", 0.0) * 13
    yr = st["yr"]
    hp = _hair_fill(c, s, P, -110, 10)
    if yr == 0:
        _sp(cv, c, s, [(-53 + dx * .4, 16), (-65 + dx * .5, -36), (-56 + dx * .8, -92), (-8 + dx, -112), (48 + dx, -98), (66 + dx * .6, -40), (53 + dx * .4, 16),
                       (47 + dx * .5, -26), (38 + dx, -48), (-4 + dx, -38), (-34 + dx, -56), (-46 + dx * .7, -28)], hp, .42)
        for k in range(5):
            p = skia.Path()
            p.moveTo(*_P(c, s, 36 - 17 * k + dx, -98 + 3 * k))
            p.quadTo(*_P(c, s, 26 - 19 * k + dx, -72), *_P(c, s, 30 - 19 * k + dx, -48))
            cv.drawPath(p, stroke(P["hair_hi"], 2.4 * s, a=.5))
    elif yr == 1:
        _sp(cv, c, s, [(-53 + dx * .4, 10), (-62 + dx * .5, -36), (-50 + dx * .8, -86), (-10 + dx, -102), (30 + dx, -100), (55 + dx * .8, -78), (62 + dx * .5, -34),
                       (53 + dx * .4, 10), (47 + dx * .5, -34), (40 + dx, -66), (16 + dx, -84), (-14 + dx, -80), (-38 + dx, -70), (-47 + dx * .7, -36)], hp, .4)
    else:
        for sd in (-1, 1):
            _sp(cv, c, s, [(sd * 49 + dx * .5, -38), (sd * 62 + dx * .4, -36), (sd * 70 + dx * .3, -14), (sd * 64 + dx * .3, 10), (sd * 54 + dx * .3, 12), (sd * 51 + dx * .4, -12)], hp, .42)
        cv.drawPath(ellipse(*_P(c, s, -14 + dx, -66), 17 * s, 9 * s), fill("#ffffff", .3))
        DT._bushy_brows(cv, c, s, P, st)
    DT._moustache(cv, c, s, P, st)
    if yr:
        SN._glasses(cv, c, s, st, col="#b08a3a", big=False)


def _nell_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    if st["yr"] == 0:                   # long and loose in 1979
        _sp(cv, c, s, [(-62 + dx, -50), (-80, 20), (-84, 110), (-50, 142), (50, 142), (84, 110), (80, 20), (62 + dx, -50), (dx, -100)], fill(P["hair_sh"]))
        return
    b = (-dx * .8, -112)
    cv.drawCircle(*_P(c, s, *b), 33 * s, fill(P["hair"], shader=rad(_P(c, s, b[0] - 8, b[1] - 10), 40 * s, [P["hair_hi"], P["hair"], P["hair_sh"]], [0, .55, 1])))
    for k in range(3):
        a = skia.Path()
        r = (24 - 7 * k) * s
        q = _P(c, s, *b)
        a.addArc(skia.Rect.MakeXYWH(q[0] - r, q[1] - r, 2 * r, 2 * r), 200 + 40 * k, 170)
        cv.drawPath(a, stroke(P["hair_sh"], 2.2 * s, a=.7))
    _sp(cv, c, s, [(-60 + dx, -46), (-66, 4), (-54, 30), (54, 30), (66, 4), (60 + dx, -46), (dx, -98)], fill(P["hair_sh"]))


def _nell_front(cv, c, s, P, st):
    """a side parting, swept back into a bun (loose, in 1979); little gold earrings"""
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -110, 20)
    ly = 70 if st["yr"] == 0 else 12
    for sd, pt in ((-1, -18), (1, -18)):
        _sp(cv, c, s, [(pt + dx, -98), (sd * 34 + dx, -100), (sd * 62 + dx * .6, -58), (sd * 68 + dx * .4, -6), (sd * 62 + dx * .3, ly), (sd * 50 + dx * .4, ly - 10),
                       (sd * 52 + dx * .5, -14), (sd * 40 + dx * .8, -48), (pt + (8 if sd > 0 else -2) + dx, -72)], hp, .42)
    for sd in (-1, 1):
        for k in range(3):
            p = skia.Path()
            p.moveTo(*_P(c, s, -18 + sd * (4 + 7 * k) + dx, -92))
            p.quadTo(*_P(c, s, sd * (38 + 7 * k) + dx, -78), *_P(c, s, sd * (54 + 4 * k) + dx * .5, -22))
            cv.drawPath(p, stroke(P["hair_sh"], 1.8 * s, a=.5))
        cv.drawCircle(*_P(c, s, sd * 55 + dx * .3, 26), 4.2 * s, fill("#f0c850"))
    if st["yr"] == 2:
        SN._lines(cv, c, s, P, st, amt=.8)


def _poppy_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    b = 6 * math.sin(st.get("t", 0) * 7) * st.get("bob", 0)
    for sd in (-1, 1):
        _sp(cv, c, s, [(sd * 56, -40), (sd * 92, -56 + b), (sd * 116, -20 + b), (sd * 108, 40 + b), (sd * 88, 56 + b), (sd * 80, 8), (sd * 58, -10)], fill(P["hair"], shader=lin(
            _P(c, s, 0, -50), _P(c, s, 0, 60), [P["hair_hi"], P["hair"], P["hair_sh"]])), .42)
        cv.drawCircle(*_P(c, s, sd * 62, -30), 10 * s, fill("#3f8ab0"))
    _sp(cv, c, s, [(-60 + dx, -46), (-62, 6), (-50, 28), (50, 28), (62, 6), (60 + dx, -46), (dx, -98)], fill(P["hair_sh"]))


def _poppy_front(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 13
    _sp(cv, c, s, [(-54 + dx * .4, 0), (-65 + dx * .5, -40), (-50 + dx * .8, -90), (dx, -106), (50 + dx * .8, -90), (65 + dx * .5, -40), (54 + dx * .4, 0), (46 + dx * .6, -30),
                   (24 + dx, -34), (4 + dx, -28), (-20 + dx, -34), (-44 + dx * .7, -28)], _hair_fill(c, s, P, -110, 0), .42)
    for i in range(6):                  # freckles
        cv.drawCircle(*_P(c, s, (-30 + 6 * (i % 3) if i < 3 else 18 + 6 * (i % 3)) + dx, 21 + 4 * (i % 2)), 1.7 * s, fill("#c8763c", .8))


Q.HAIR.update({"arthur": (_arthur_back, _arthur_front), "nell": (_nell_back, _nell_front), "poppy": (_poppy_back, _poppy_front)})


def person(cv, x, y, s, st):
    """anybody from the waist up, the face centred on (x, y).  st: who, yr (0: 1979, 1: 2001, 2: now), wear, legs,
    skirt, hl / hr / held, a (opacity), and the face keys of toon_chars"""
    if st.get("a", 1.0) < 1.0:
        if st["a"] <= 0:
            return
        cv.saveLayer(None, skia.Paint(Alphaf=st["a"]))
        person(cv, x, y, s, dict(st, a=1.0))
        cv.restore()
        return
    who, t = st["who"], st.get("t", 0.0)
    yr = st.get("yr", 2)
    female, sw = SS.CAST[who]["female"], SS.CAST[who]["sw"]
    P = pal(who, yr, st.get("wear"))
    st = dict(st, female=female, yr=yr, age=(30, 50, 76)[yr] if who != "poppy" else 9, pal=P)
    st.setdefault("blink", blink_curve(t + dict(arthur=.3, nell=1.5, poppy=.8).get(who, .6), 3.1))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    if st.get("eyes_wide"):
        st["blink"] = -.4 * st["eyes_wide"]
    turn = st.get("turn", 0.0)
    dx, by = turn * 10, math.sin(2 * math.pi * t / 3.8) * 1.4
    c = (x, y + st.get("bounce", 0.0))
    hb, hf = Q.HAIR[who]
    if st.get("skirt") is not None:
        skirt(cv, x, y, s, P["top"], st["skirt"], st.get("step", 0.0), P)
    elif st.get("legs"):
        V.legs(cv, x, y, s, dict(arthur="#6a5a48", nell="#4a4a62", poppy="#3f6a94")[who], 5 * math.sin(t * 9) if st["legs"] == 2 else 0)
    hb(cv, c, s, P, st)
    cv.drawPath(rrect(*_P(c, s, -14 + dx * .6, 48), 28 * s, 54 * s, 12 * s), fill(P["skin_sh"]))
    L._torso_kid(cv, c, s, P, dx, by, st, sw)
    if who == "arthur" and yr == 2:     # a pen in his top pocket, always
        for k, cc in enumerate(("#24407e", "#c8453c")):
            cv.drawPath(rrect(*_P(c, s, 72 + 11 * k + dx, 190), 7 * s, 34 * s, 3 * s), fill(cc))
        cv.drawPath(rrect(*_P(c, s, 58 + dx, 212), 44 * s, 42 * s, 5 * s), fill(shade(P["top"], .86)))
    if not female:
        for sd in (-1, 1):
            if sd * turn < .35:
                cv.drawPath(ellipse(*_P(c, s, sd * 53 + dx * .2, 6), 9 * s, 16 * s), fill(P["skin_sh"]))
    pv = _P(c, s, dx * .5, 60)
    with Xf(cv, *pv, rot=st.get("tilt", 0.0)):
        cv.translate(-pv[0], -pv[1])
        C.head(cv, c, s, P, st, female=female)
        if who == "arthur" and yr == 2:
            SN._lines(cv, c, s, P, st, amt=.9, female=False)
        if st.get("grin", 0) > 0:
            L._grin(cv, c, s, P, st, "")
        elif st.get("mouth", 0) > .3:
            L._teeth(cv, c, s, P, st, female, "")
        elif st.get("smile", 0) > .35:
            Q._smile(cv, c, s, P, st)
        hf(cv, c, s, P, st)
        if st.get("tear", 0) > .4:
            DT._tear_track(cv, c, s, st)
            k = clamp((st["tear"] - .4) / .6)
            cv.drawPath(ellipse(*_P(c, s, 25 + turn * 13, 22 + 24 * k), 3.6 * s, 4.8 * s), fill("#e4f4ff", .95))
        if st.get("wink"):
            q = _P(c, s, 21.5 + turn * 13, 7)
            cv.drawPath(ellipse(q[0], q[1], 12 * s, 10 * s), fill(P["skin"], st["wink"]))
            w_ = skia.Path()
            w_.moveTo(q[0] - 10 * s, q[1] + 2 * s)
            w_.quadTo(q[0], q[1] - 6 * s, q[0] + 10 * s, q[1] + 2 * s)
            cv.drawPath(w_, stroke(P["lash"], 3 * s, a=st["wink"], cap="round"))
    if st.get("skirt") is not None:
        belt(cv, x, y, s)
    B._arms(cv, c, s, P, st, who, dx, by, {})


def skirt(cv, x, y, s, col, sway, step, P):
    """the red dress, below the waist: it swings; slippers"""
    for sd in (-1, 1):
        lx = x + (sd * 44 + sway * 14) * s
        up = max(0, sd * step) * 40
        cv.drawLine(lx, y + 640 * s, lx + sd * 10 * s, y + (850 - up) * s, stroke(P["skin_sh"], 34 * s, cap="round"))
        cv.drawPath(rrect(lx + sd * 10 * s - 40 * s, y + (842 - up) * s, 84 * s, 40 * s, 20 * s), fill("#d88aa0"))
        cv.drawCircle(lx + sd * 12 * s, y + (846 - up) * s, 13 * s, fill("#fff4ee"))
    a = sway * 90
    p = spline([(x - 100 * s, y + 372 * s), (x + 100 * s, y + 372 * s), (x + (150 + a * .5) * s, y + 560 * s), (x + (218 + a) * s, y + 716 * s), (x + (60 + a) * s, y + 742 * s),
                (x + (-70 + a) * s, y + 740 * s), (x + (-218 + a) * s, y + 716 * s), (x + (-150 + a * .5) * s, y + 560 * s)], tension=.3)
    cv.drawPath(p, fill(col, shader=lin((x - 200 * s, 0), (x + 200 * s, 0), [shade(col, .8), shade(col, 1.12), shade(col, .8)])))
    for i in range(5):
        cv.drawLine(x + (-60 + 30 * i) * s, y + 420 * s, x + (-140 + 70 * i + a) * s, y + 724 * s, stroke(shade(col, .7), 5 * s, a=.5))


def belt(cv, x, y, s, col="#8e1a26"):
    cv.drawPath(rrect(x - 112 * s, y + 366 * s, 224 * s, 30 * s, 12 * s), fill(col))
    cv.drawPath(rrect(x - 20 * s, y + 362 * s, 40 * s, 38 * s, 8 * s), stroke("#f0c850", 6 * s))


# ================================================================= props
def mug(cv, x, y, s, who="nell", t=0.0, steam=1.0, full=1.0):
    """his is blue and says A, hers is pink and says N"""
    col, ch = {"nell": ("#e88aa0", "N"), "arthur": ("#4a86b8", "A")}[who]
    with Xf(cv, x, y, s=s):
        cv.drawPath(ellipse(4, 3, 80, 13), fill("#1a0c04", .32, blur=7))
        h_ = skia.Path()
        h_.moveTo(56, -118)
        h_.cubicTo(120, -126, 120, -30, 54, -34)
        cv.drawPath(h_, stroke(shade(col, .78), 22, cap="round"))
        cv.drawPath(h_, stroke(col, 16, cap="round"))
        cv.drawPath(spline([(-64, -146), (-62, -20), (-48, 0), (48, 0), (62, -20), (64, -146)], tension=.2), fill(col, shader=lin(
            (-64, 0), (64, 0), [shade(col, .8), shade(col, 1.12), shade(col, .82)])))
        cv.drawPath(ellipse(0, -146, 64, 14), fill(shade(col, 1.2)))
        cv.drawPath(ellipse(0, -145, 57, 11), fill("#9a5a2a" if full else shade(col, .6)))
        text(cv, ch, 0, -44, HAND, 96, "#fff8ec")
        if steam > 0:
            for i in range(3):
                q = skia.Path()
                q.moveTo(-26 + 26 * i, -164)
                for k in range(1, 7):
                    q.lineTo(-26 + 26 * i + 11 * math.sin(t * 2.4 + k * .9 + i * 2) * k / 4, -164 - 20 * k)
                cv.drawPath(q, stroke("#ffffff", 9, a=.4 * steam, blur=5, cap="round"))


def mug_top(cv, x, y, r, who="nell"):
    col = {"nell": "#e88aa0", "arthur": "#4a86b8"}[who]
    cv.drawCircle(x + r * .1, y + r * .14, r * 1.05, fill("#1a0c04", .4, blur=r * .12))
    cv.drawPath(rrect(x + r * .8, y - r * .16, r * .62, r * .32, r * .14), fill(shade(col, .85)))
    cv.drawCircle(x, y, r, fill(col))
    cv.drawCircle(x, y, r * .86, fill(shade(col, .7)))
    cv.drawCircle(x, y, r * .82, fill("#a8662e", shader=rad((x - r * .2, y - r * .2), r, ["#c88a4c", "#96561f"])))


def ktable(cv, y=1290, x0=-260, x1=1340):
    """the kitchen table, across the picture"""
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 40, y + 120, x1 - 40, 3000), fill("#3a2416", .55))
    for sd in (0, 1):
        x = x0 + 90 if sd == 0 else x1 - 150
        cv.drawRect(skia.Rect.MakeLTRB(x, y + 100, x + 60, 2400), fill("#8a5a34"))
    cv.drawPath(poly([(x0 + 130, y - 50), (x1 - 130, y - 50), (x1, y + 104), (x0, y + 104)]), fill("#d8a468", shader=lin((0, y - 50), (0, y + 104), ["#c48f56", "#e8ba80"])))
    for i in range(1, 5):
        yy = y - 50 + 154 * (i / 5) ** 1.3
        cv.drawLine(x0 + 130 - 26 * i, yy, x1 - 130 + 26 * i, yy, stroke("#a87440", 3, a=.45))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y + 104, x1, y + 152), fill("#a87440"))
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 60, y + 152, x1 - 60, y + 236), fill("#8a5a34"))


def kchair(cv, x, y, s, cardigan=0, col="#c08a50"):
    """a ladder-back kitchen chair, (x, y) the middle of the seat; cardigan: his, over the back"""
    with Xf(cv, x, y, s=s):
        for sd in (-1, 1):
            cv.drawPath(rrect(sd * 118 - 13, -370, 26, 440, 10), fill(shade(col, .85)))
            cv.drawCircle(sd * 118, -374, 18, fill(col))
        for i in range(4):
            cv.drawPath(spline([(-112, -330 + 86 * i), (0, -346 + 86 * i), (112, -330 + 86 * i), (112, -292 + 86 * i), (0, -308 + 86 * i), (-112, -292 + 86 * i)], tension=.3), fill(col))
        cv.drawPath(rrect(-136, 20, 272, 40, 14), fill(shade(col, 1.12)))
        for sd in (-1, 1):
            cv.drawPath(rrect(sd * 112 - 12, 56, 24, 560, 6), fill(shade(col, .75)))
        if cardigan:
            cv.translate(0, -44)
            cv.scale(.86, .8)
            g = "#4f7a56"
            cv.drawPath(spline([(-150, -350), (-70, -388), (70, -388), (150, -350), (158, -60), (120, -20), (-120, -20), (-158, -60)], tension=.25), fill(g, shader=lin(
                (0, -388), (0, 0), [shade(g, 1.15), g, shade(g, .82)])))
            cv.drawLine(0, -384, 0, -24, stroke(shade(g, .68), 7))
            for sd in (-1, 1):
                cv.drawPath(poly([(sd * 4, -386), (sd * 60, -392), (sd * 8, -240)]), fill(shade(g, .85)))
                cv.drawPath(spline([(sd * 128, -346), (sd * 184, -300), (sd * 190, 40), (sd * 146, 50), (sd * 132, -200)], tension=.3), fill(shade(g, .9)))
            for i in range(4):
                cv.drawCircle(12, -210 + 48 * i, 7, fill("#e8d8b0"))
            for k, cc in enumerate(("#24407e", "#c8453c")):
                cv.drawPath(rrect(66 + 13 * k, -262, 9, 44, 4), fill(cc))
            cv.drawPath(rrect(50, -232, 58, 56, 6), fill(shade(g, .84)))


def paper_flat(cv, x, y, s, done=1.0, card_=False):
    """the paper (or one of his cards) lying on the table, seen from across it"""
    with Xf(cv, x, y, s=s):
        w0, w1 = (90, 118) if card_ else (150, 200)
        cv.drawPath(poly([(-w0, -34), (w0, -34), (w1, 34), (-w1, 34)]), fill("#fdf6e2" if card_ else "#efece2"))
        cv.drawPath(poly([(-w0, -34), (w0, -34), (w1, 34), (-w1, 34)]), stroke("#b8b0a0", 2.5))
        cv.save()
        m = skia.Matrix()
        m.setPolyToPoly([skia.Point(0, 0), skia.Point(100, 0), skia.Point(100, 100), skia.Point(0, 100)],
                        [skia.Point(-w0 * .5, -28), skia.Point(w0 * .5, -28), skia.Point(w1 * .55, 28), skia.Point(-w1 * .55, 28)])
        cv.concat(m)
        for r in range(6):
            for c_ in range(6):
                cv.drawRect(skia.Rect.MakeXYWH(c_ * 16.6, r * 16.6, 14.6, 14.6), fill("#2a2a32" if hash01(r, c_, 4) > .62 else "#ffffff"))
        cv.restore()


def lid_label(cv, x, y, s, rot=0.0):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-240, -118, 480, 236, 12), fill("#1a0c04", .35, blur=8))
        cv.drawPath(rrect(-240, -122, 480, 236, 12), fill("#fff8e6"))
        cv.drawPath(rrect(-226, -108, 452, 208, 8), stroke("#c8453c", 5))
        text(cv, "For Nell", 0, -6, HAND, 124, BLUE_INK)
        text(cv, "one a day", 0, 72, HAND, 74, BLUE_INK)


def box_top(cv, x, y, s, lid=0.0, n=1.0, last=False, t=0.0, top="good", day=1):
    """his box from above.  lid: 0 shut .. 1 off; n: how full; last: one card left"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-470, -640, 960, 1310, 30), fill("#1a0c04", .5, blur=24))
        cv.drawPath(rrect(-470, -650, 940, 1300, 26), fill("#9a6234", shader=lin((-470, 0), (470, 0), ["#a86c3a", "#c48a50", "#8a5428"])))
        cv.drawPath(rrect(-436, -616, 872, 1232, 14), fill("#4a2a14"))
        if last:
            for i in range(5):
                cv.drawPath(rrect(-424 + 3 * i, -604 + 3 * i, 848 - 6 * i, 1208 - 6 * i, 8), stroke("#2a160a", 6, a=.25))
        for i in range(int(9 * n) if not last else 0):
            cv.drawPath(rrect(-410 + 5 * (hash01(i, 2) - .5), -584 + 5 * (hash01(i, 3) - .5) - (9 - i) * 1.5, CW, CH, 10), fill(shade("#fdf6e2", .8 + .02 * i)))
        card(cv, 0, 0, 1.0, top, day)
        if lid < 1:
            k = ease_io(lid)
            with Xf(cv, 1250 * k, -240 * k, rot=26 * k):
                cv.drawPath(rrect(-490, -670, 1000, 1360, 28), fill("#1a0c04", .45, blur=26))
                cv.drawPath(rrect(-486, -668, 972, 1336, 28), fill("#b87a44", shader=lin((-486, -668), (486, 668), ["#cc9058", "#b07440", "#94602f"])))
                for i in range(6):
                    p = skia.Path()
                    p.moveTo(-480, -520 + 210 * i)
                    p.quadTo(0, -560 + 210 * i + 60 * (i % 2), 480, -500 + 210 * i)
                    cv.drawPath(p, stroke("#8a5428", 5, a=.35))
                lid_label(cv, 0, -60, 1.45, -3)


def box_front(cv, x, y, s, open_=0.0, cards=1.0):
    """the box from the side, standing on y"""
    with Xf(cv, x, y, s=s):
        if open_ > 0:
            for i in range(int(12 * cards)):
                cv.drawPath(rrect(-128 + 2 * i, -190 - 3 * i, 236, 120, 4), fill(shade("#fdf6e2", .78 + .02 * i)))
        cv.drawPath(rrect(-150, -150, 300, 150, 10), fill("#b07440", shader=lin((-150, 0), (150, 0), ["#c08650", "#b07440", "#8a5428"])))
        cv.drawPath(rrect(-64, -112, 128, 74, 5), fill("#fff8e6"))
        text(cv, "For Nell", 0, -64, HAND, 36, BLUE_INK)
        if open_ < 1:
            cv.drawPath(rrect(-160, -186 - 60 * open_, 320, 44, 10), fill("#c48a50"))


def birthday_cake(cv, x, y, s, t, bite=0.0, blow=0.0):
    with Xf(cv, x, y, s=s):
        cv.drawPath(ellipse(0, 4, 250, 30), fill("#e8eef2"))
        cv.drawPath(rrect(-190, -170, 380, 176, 24), fill("#f6d8a8", shader=lin((-190, 0), (190, 0), ["#e8bc80", "#fbe4bc", "#dcac70"])))
        cv.drawRect(skia.Rect.MakeLTRB(-190, -96, 190, -74), fill("#d8465a"))
        cv.drawPath(ellipse(0, -168, 192, 34), fill("#fffaf2"))
        for i in range(8):
            cv.drawPath(rrect(-188 + 47.5 * i, -172, 46, 44 + 22 * hash01(i, 6), 22), fill("#fffaf2"))
        for i in range(5):
            xx, yy = -120 + 60 * i, -176 - 8 * (i % 2)
            cv.drawPath(rrect(xx - 6, yy - 84, 12, 86, 5), fill(("#e88aa0", "#4a86b8", "#f2b83c", "#6aa86a", "#8a7ac0")[i]))
            f = (1 - blow) * (1 + .12 * math.sin(t * 13 + i))
            if f > 0:
                cv.drawCircle(xx, yy - 104, 40, fill("#ffd870", .35 * f, blur=14))
                cv.drawPath(spline([(xx, yy - 132 * 1.0), (xx + 11, yy - 102), (xx, yy - 86), (xx - 11, yy - 102)], tension=.45), fill("#ffb030", f))


def umbrella(cv, x, y, s, rot=0.0, col="#d84a5a"):
    """(x, y) the hand on the handle"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawLine(0, 40, 0, -560, stroke("#4a3a34", 12, cap="round"))
        p = skia.Path()
        p.moveTo(0, 30)
        p.cubicTo(0, 90, 60, 90, 56, 40)
        cv.drawPath(p, stroke("#8a5a34", 15, cap="round"))
        q = skia.Path()
        q.moveTo(-400, -330)
        q.cubicTo(-360, -640, 360, -640, 400, -330)
        for i in range(5):
            x1 = 400 - 160 * (i + 1)
            q.quadTo(x1 + 80, -392, x1, -330)
        q.close()
        cv.drawPath(q, fill(col, shader=lin((-400, 0), (400, 0), [shade(col, .82), shade(col, 1.15), shade(col, .8)])))
        cv.save()
        cv.clipPath(q, doAntiAlias=True)
        for i in range(-6, 7):
            for j in range(5):
                cv.drawCircle(i * 74 + 37 * (j % 2), -590 + 62 * j, 12, fill("#fff4ee", .85))
        cv.restore()
        for i in range(1, 5):
            r = skia.Path()
            r.moveTo(0, -562)
            r.quadTo((-400 + 160 * i) * .8, -520, -400 + 160 * i, -330)
            cv.drawPath(r, stroke(shade(col, .7), 4, a=.6))
        cv.drawLine(0, -560, 0, -592, stroke("#4a3a34", 10, cap="round"))


def notes(cv, x, y, t, a=1.0):
    """the radio is on"""
    for i in range(4):
        u = (t * .55 + i * .25) % 1
        xx, yy = x + 50 * math.sin(u * 7 + i) + 120 * u, y - 330 * u
        al = a * math.sin(math.pi * u)
        with Xf(cv, xx, yy, s=1.3, rot=12 * math.sin(t * 3 + i)):
            cv.drawPath(ellipse(0, 0, 15, 11), fill("#c8453c", al))
            cv.drawLine(13, -2, 13, -56, stroke("#c8453c", 5, a=al))
            cv.drawLine(13, -56, 34, -40, stroke("#c8453c", 7, a=al))


# ================================================================= places
def garden(cv, rect, t, season):
    """out of the window"""
    x0, y0, x1, y1 = rect
    w_, h_ = x1 - x0, y1 - y0
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(*rect))
    sk = {"spring": ["#9fd8f2", "#fdf2da"], "summer": ["#7cc8f0", "#fdf6d0"], "autumn": ["#e8c090", "#fbe8c4"], "winter": ["#b4c4d6", "#e8eef4"], "rain": ["#8a9cb0", "#c4ccd2"],
          "dusk": ["#5a5a98", "#f0a88a"]}[season]
    gr = {"spring": "#96cc6a", "summer": "#7cba56", "autumn": "#c8a850", "winter": "#f4f8fc", "rain": "#7aa468", "dusk": "#6a7a5a"}[season]
    lf = {"spring": "#f6b8c8", "summer": "#5ca04c", "autumn": "#e08a34", "winter": None, "rain": "#6a9a58", "dusk": "#8a6a5a"}[season]
    cv.drawRect(skia.Rect.MakeLTRB(*rect), fill("#fff", shader=lin((0, y0), (0, y1), sk)))
    for i in range(9):                  # a hedge
        cv.drawCircle(x0 + w_ * i / 8, y1 - h_ * .25, w_ * .09, fill(shade(gr, .8) if season != "winter" else "#dfe8f0"))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y1 - h_ * .22, x1, y1), fill(gr))
    tx, ty = x0 + w_ * .72, y1 - h_ * .16
    tr = "#6a4a34"
    cv.drawLine(tx, ty, tx, y1 - h_ * .55, stroke(tr, w_ * .04, cap="round"))
    for a in (-1, 1):
        for b in (0, 1):
            cv.drawLine(tx, y1 - h_ * (.42 + .1 * b), tx + a * w_ * (.15 - .03 * b), y1 - h_ * (.66 + .1 * b), stroke(tr, w_ * .018, cap="round"))
    if lf:
        for i, (a, b, r) in enumerate(((-.16, .66, .1), (-.08, .78, .11), (.05, .82, .11), (.16, .7, .1), (.02, .66, .12))):
            cv.drawCircle(tx + a * w_, y1 - b * h_ + 3 * math.sin(t * 1.4 + i), r * w_, fill(shade(lf, .92 + .05 * (i % 3))))
    else:
        for a in (-1, 1):
            cv.drawLine(tx, y1 - h_ * .47, tx + a * w_ * .14, y1 - h_ * .7, stroke("#ffffff", w_ * .009, cap="round"))
    if season in ("autumn", "winter", "spring", "rain"):
        for i in range(46 if season in ("winter", "rain") else 9):
            sp = {"winter": .16, "rain": 2.2, "autumn": .2, "spring": .12}[season]
            u = (t * sp * (1 + .4 * hash01(i, 2)) + hash01(i, 3)) % 1
            xx, yy = lerp(x0, x1, hash01(i, 5)) + (30 * math.sin(t + i) if season != "rain" else 0), y0 + u * h_
            if season == "rain":
                cv.drawLine(xx, yy, xx - 5, yy + 40, stroke("#eaf4ff", 2.4, a=.6))
            else:
                cv.drawPath(ellipse(xx, yy, 7, 7 if season == "winter" else 4.5), fill("#ffffff" if season == "winter" else lf, .95))
    cv.restore()


def _window(cv, win, t, season, curtain="#d8574e"):
    garden(cv, win, t, season)
    x0, y0, x1, y1 = win
    fr = "#fbf6ea"
    for x in (x0, (x0 + x1) / 2, x1):
        cv.drawRect(skia.Rect.MakeLTRB(x - 11, y0 - 14, x + 11, y1 + 14), fill(fr))
    for y in (y0, (y0 + y1) / 2 - 40, y1):
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 11, y - 9, x1 + 11, y + 9), fill(fr))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 50, y1 + 10, x1 + 50, y1 + 40), fill(shade(fr, .92)))
    if curtain:
        for sd in (-1, 1):
            xe = x0 - 30 if sd < 0 else x1 + 30
            xi = xe - sd * 150 if sd > 0 else xe + 150
            p = spline([(xe, y0 - 50), (xi, y0 - 50), (xi + sd * 34, y0 + (y1 - y0) * .5), (xe - sd * 14, y1 - 10), (xe + sd * 30, y1 - 10), (xe + sd * 30, y0 - 50)], tension=.2)
            cv.drawPath(p, fill("#fff4ea"))
            cv.save()
            cv.clipPath(p, doAntiAlias=True)
            for i in range(9):          # gingham
                cv.drawRect(skia.Rect.MakeXYWH(min(xe, xi) - 60 + 44 * i, y0 - 60, 22, y1 - y0 + 90), fill(curtain, .45))
            for i in range(18):
                cv.drawRect(skia.Rect.MakeXYWH(min(xe, xi) - 70, y0 - 60 + 44 * i, 400, 22), fill(curtain, .45))
            cv.restore()
        cv.drawPath(rrect(x0 - 80, y0 - 66, x1 - x0 + 160, 20, 10), fill("#a87440"))


def wedding(cv, x, y, s):
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-104, -130, 212, 268, 8), fill("#1a0c04", .3, blur=8))
        cv.drawPath(rrect(-106, -134, 212, 268, 8), fill("#b8863c"))
        cv.drawRect(skia.Rect.MakeLTRB(-88, -116, 88, 116), fill("#e8d4ac"))
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(-88, -116, 88, 116))
        person(cv, -34, -30, .46, dict(who="arthur", yr=0, t=0, blink=0, turn=.3, smile=.9))
        person(cv, 38, -14, .44, dict(who="nell", yr=0, t=0, blink=0, turn=-.3, smile=.9, tilt=-6))
        cv.drawRect(skia.Rect.MakeLTRB(-88, -116, 88, 116), fill("#c88a3a", .28))
        cv.restore()


def bg_kitchen(cv, t, st):
    """the same kitchen in 1979, in 2001 and now; st: era, season, clock, notes"""
    era = st.get("era", 2)
    wall, dado, cup_ = (("#eeb868", "#b8622c", "#c8783a"), ("#d4e2dc", "#7a9aa4", "#eef2f0"), ("#f6e2b0", "#7f9f82", "#8fae90"))[era]
    cv.drawRect(skia.Rect.MakeLTRB(-1600, -1400, 2700, 1240), fill(wall))
    for i in range(-10, 18):
        for j in range(-3, 9):
            x, y = 150 * i + 75 * (j % 2), 128 * j
            if era == 0:
                cv.drawCircle(x, y, 40, fill("#e09a40", .7))
                cv.drawCircle(x, y, 20, fill("#b8622c", .6))
            elif era == 2:
                for sd in (-1, 1):
                    with Xf(cv, x, y, rot=sd * 40):
                        cv.drawPath(ellipse(0, -13, 6, 15), fill("#d8b860", .55))
    win = (330, 330, 890, 880)
    _window(cv, win, t, st.get("season", "spring"), ("#8a4a1c", "#4a7a94", "#d8574e")[era])
    cv.drawPath(rrect(520, 836, 60, 54, 8), fill("#c8693c"))       # a geranium on the sill
    for i in range(5):
        cv.drawCircle(524 + 13 * i, 812 - 14 * (i % 2), 18, fill("#5f9a52"))
        cv.drawCircle(530 + 12 * i, 796 - 12 * (i % 2), 9, fill("#e0506a"))
    wall_clock(cv, 130, 420, 84, *st.get("clock", (8, 0)))
    wedding(cv, 118, 700, .84)
    for j, y in enumerate((470, 700)):  # shelves
        cv.drawRect(skia.Rect.MakeLTRB(1010, y, 1700, y + 20), fill("#a87440"))
        for i in range(6):
            x = 1060 + 104 * i
            if (i + j) % 2:
                cv.drawPath(rrect(x - 32, y - 96, 64, 96, 10), fill(("#c8783a", "#7f9f82", "#e8c050")[i % 3]))
                cv.drawPath(rrect(x - 24, y - 62, 48, 34, 3), fill("#fff8ea"))
            else:
                cv.drawCircle(x, y - 48, 47, fill("#ffffff"))
                cv.drawCircle(x, y - 48, 30, stroke("#5a8ab0", 5))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 985, 2700, 1022), fill("#c89a68"))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 1022, 2700, 1420), fill(dado))
    for i in range(18):
        x = -1580 + 240 * i
        cv.drawPath(rrect(x, 1050, 216, 340, 10), fill(cup_))
        cv.drawPath(rrect(x + 20, 1070, 176, 300, 8), stroke(shade(cup_, .84), 6))
        cv.drawCircle(x + 186, 1200, 10, fill("#d8b45a"))
    with Xf(cv, 985, 985):              # the radio
        cv.drawPath(rrect(-96, -124, 192, 126, 18), fill(("#8a4a24", "#3a4048", "#c8453c")[era]))
        cv.drawCircle(-40, -62, 38, fill("#f0e0c0"))
        for i in range(4):
            cv.drawLine(-66, -78 + 11 * i, -14, -78 + 11 * i, stroke("#8a7a60", 3))
        cv.drawPath(rrect(14, -96, 66, 30, 5), fill("#fff4d0"))
        cv.drawCircle(30, -34, 12, fill("#f0e0c0"))
        cv.drawCircle(64, -34, 12, fill("#f0e0c0"))
        cv.drawLine(70, -122, 120, -230, stroke("#a8a8b0", 5))
    with Xf(cv, 220, 985):              # the kettle
        cv.drawPath(spline([(-62, 0), (-70, -56), (-34, -104), (34, -104), (70, -56), (62, 0)], tension=.35), fill("#5a86a8" if era else "#d8a02c"))
        k = skia.Path()
        k.moveTo(-44, -96)
        k.cubicTo(-44, -168, 44, -168, 44, -96)
        cv.drawPath(k, stroke("#2c2c34", 12, cap="round"))
        cv.drawPath(poly([(58, -52), (104, -92), (96, -104), (56, -78)]), fill("#5a86a8" if era else "#d8a02c"))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 1420, 2700, 3200), fill("#b88a5c", shader=lin((0, 1420), (0, 2100), ["#d0b48c", "#947048"])))
    for i in range(-8, 22):             # a tiled floor
        cv.drawLine(540 + (i * 150 - 540), 1420, 540 + (i * 150 - 540) * 1.9, 2300, stroke("#8a6a44", 3, a=.4))
    for i in range(6):
        cv.drawLine(-1600, 1430 + 34 * i * (1 + i * .45), 2700, 1430 + 34 * i * (1 + i * .45), stroke("#8a6a44", 3, a=.4))
    if st.get("season", "spring") in ("spring", "summer", "autumn"):
        for i in range(2):
            x = 400 + 270 * i
            cv.drawPath(poly([(x, 344), (x + 220, 344), (x - 180, 1700), (x - 560, 1700)]), fill("#fff0c0", .17, blur=22))


def bg_study(cv, t, st):
    """his corner: a desk by the window, books, a lamp"""
    cv.drawRect(skia.Rect.MakeLTRB(-1600, -1400, 2700, 1500), fill("#4a5f5c", shader=lin((0, 0), (0, 1400), ["#54706a", "#3a4e4c"])))
    for i in range(-10, 18):
        cv.drawRect(skia.Rect.MakeXYWH(160 * i, -1400, 80, 2900), fill("#3e5450", .35))
    _window(cv, (90, 300, 520, 860), t, st.get("season", "autumn"), "#b8863c")
    for j in range(4):
        y = 420 + 210 * j
        cv.drawRect(skia.Rect.MakeLTRB(640, y, 1700, y + 24), fill("#7a4e2c"))
        x, i = 660, 0
        while x < 1660:
            w_ = 26 + 26 * hash01(i, j)
            h_ = 110 + 62 * hash01(i, j, 3)
            cc = ("#a8453c", "#c89a3c", "#4a6a8a", "#6a8a5a", "#8a5a7a", "#d8c8a0", "#3a4a5a")[int(7 * hash01(i, j, 7))]
            cv.drawRect(skia.Rect.MakeLTRB(x, y - h_, x + w_, y), fill(cc))
            cv.drawRect(skia.Rect.MakeLTRB(x + 5, y - h_ + 20, x + w_ - 5, y - h_ + 28), fill("#f4e6c8", .6))
            x += w_ + 3
            i += 1
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 1420, 2700, 3200), fill("#6a4a30"))


def bg_street(cv, t, st):
    """outside, in the rain"""
    D.sky(cv, "grey")
    for i in range(5):
        D.cloud(cv, -300 + 360 * i + 14 * t, 180 + 130 * hash01(i, 8), 1.2, .8)
    for i in range(8):
        D.tree(cv, -500 + 290 * i, 1150, 1.0, t, ("#6a9a5a", "#7aa866")[i % 2], i)
    V.house(cv, 540, 1200, 1.12, t, "hers")
    D.lawn(cv, 1190, t, "grey")
    cv.drawRect(skia.Rect.MakeLTRB(-1500, 1430, 2600, 3200), fill("#a8a8a8", shader=lin((0, 1430), (0, 1960), ["#b4b4b2", "#7e8086"])))
    for i in range(9):
        cv.drawPath(ellipse(-300 + 230 * i, 1520 + 330 * hash01(i, 3), 120, 16), fill("#d8e4ee", .5))


def rain(cv, t, n=130, a=.55):
    for i in range(n):
        u = (t * (1.9 + .6 * hash01(i, 1)) + hash01(i, 3)) % 1
        x, y = lerp(-100, 1240, hash01(i, 5)) - 60 * u, lerp(-120, 2000, u)
        cv.drawLine(x, y, x - 9, y + 70, stroke("#eaf4ff", 3.2, a=a))


def desk(cv, y=1180, drawer=0.0, inside=None):
    """his desk; drawer 0..1 comes out towards us, inside: fn(cv) in it"""
    cv.drawPath(poly([(-60, y - 60), (1140, y - 60), (1220, y + 60), (-140, y + 60)]), fill("#a8703f", shader=lin((0, y - 60), (0, y + 60), ["#8e5c32", "#c08650"])))
    cv.drawRect(skia.Rect.MakeLTRB(-140, y + 60, 1220, y + 104), fill("#7a4e2c"))
    cv.drawRect(skia.Rect.MakeLTRB(-100, y + 104, 1180, 3000), fill("#6a4226"))
    for x0, x1 in ((-60, 230), (850, 1140)):
        for j in range(3):
            cv.drawPath(rrect(x0, y + 134 + 230 * j, x1 - x0, 206, 10), fill("#8e5c32"))
            cv.drawPath(rrect(x0 + 14, y + 148 + 230 * j, x1 - x0 - 28, 178, 8), stroke("#6a4226", 5))
            cv.drawCircle((x0 + x1) / 2, y + 236 + 230 * j, 15, fill("#e0b850"))
    k = ease_out(drawer)
    y0 = y + 130
    if k > 0:
        cv.drawRect(skia.Rect.MakeLTRB(262, y0, 818, y0 + 40 + 330 * k), fill("#2a160a"))
        cv.drawPath(poly([(262, y0), (818, y0), (850, y0 + 330 * k), (230, y0 + 330 * k)]), fill("#3a2212"))
        if inside:
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(200, y0 - 700 * 0, 880, y0 + 330 * k + 8))
            inside(cv, k)
            cv.restore()
    yy, g = y0 + 330 * k, 32 * k
    cv.drawPath(rrect(262 - g, yy, 556 + 2 * g, 170 + 34 * k, 12), fill("#9a683a", shader=lin((0, yy), (0, yy + 190), ["#b47c48", "#8e5c32"])))
    cv.drawPath(rrect(280 - g, yy + 16, 520 + 2 * g, 138 + 34 * k, 8), stroke("#6a4226", 5))
    cv.drawPath(rrect(490, yy + 74 + 14 * k, 100, 24, 12), fill("#e0b850"))


def lamp(cv, x, y, s, on=1.0):
    with Xf(cv, x, y, s=s):
        if on:
            cv.drawCircle(0, -200, 420, fill("#ffd890", .3 * on, blur=90))
        cv.drawPath(ellipse(0, 0, 76, 16), fill("#b8863c"))
        cv.drawLine(0, 0, 0, -230, stroke("#d8a84c", 14))
        cv.drawPath(spline([(-60, -350), (60, -350), (128, -210), (-128, -210)], tension=.1), fill("#3f8a5a", shader=lin((-120, 0), (120, 0), ["#2f6a44", "#5fb07c", "#2a5c3c"])))
        cv.drawPath(ellipse(0, -210, 124, 15), fill("#fff0c0" if on else "#e8e0c8"))


BGS = {"kitchen": bg_kitchen, "study": bg_study, "street": bg_street}


def render_home(Rr, st, t):
    """st: bg, cam, blur_bg, far / items / fg [fn], tint (b, g, r), old (0..1: an old colour photograph)"""
    t = st.get("tw", t)
    from toon import over_premul
    import numpy as np
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    img = None
    for key, depth, bl in ((None, .84, st.get("blur_bg", 3.0)), ("far", .92, st.get("blur_far", 1.2)), ("items", 1.0, 0.0), ("fg", 1.12, st.get("fg_blur", 6.0))):
        if key and not st.get(key):
            continue
        s_ = new_surface()
        cv = s_.getCanvas()
        cv.clear(rgb("#000") if key is None else skia.Color4f(0, 0, 0, 0))
        with cam.layer(cv, depth):
            if key is None:
                BGS[st.get("bg", "kitchen")](cv, t, st)
            else:
                for fn in st[key]:
                    fn(cv, t)
        px = to_bgr_float(s_) if key is None else to_bgra_float(s_)
        if bl > .4:
            px = cv2.GaussianBlur(px, (0, 0), bl)
        img = px if img is None else over_premul(img, px)
    old = st.get("old", 0.0)
    if old:
        g = img.mean(axis=2, keepdims=True)
        o = (img * .72 + g * .28) * np.array([.84, .98, 1.1], np.float32) + np.array([.03, .035, .05], np.float32)
        img = img * (1 - old) + o * old
    if st.get("tint"):
        img = img * np.array(st["tint"], np.float32)
    return R._finish(img.astype(np.float32), st, t, cam)


if __name__ == "__main__":
    print(check(), "puzzles, all sound")
