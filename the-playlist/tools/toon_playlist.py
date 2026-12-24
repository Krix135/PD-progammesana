"""Sets, characters and props for "The Playlist" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands and finishing pass).  New here:

  people    Cleo (the narrator): long braids with gold beads, mint headphones.
            Will, two rows behind her: sandy hair, round glasses, freckles.
            Dee, the best friend: a teal hijab.  Max, the little brother.
  songs     SONGS: 25 invented songs.  The first letters of the first 21 spell
            a question, number 22 is called "?", the last three are her answer.
  app       app(): a music app made up for this film; the playlist as rows
            (cover, title, who added it and when), each row placed on its own,
            each first letter able to light up or hide behind a "?" block.
  sets      render_class(): the history room seen from the front, in three
            depths (back wall | Will's row | Cleo), each with its own focus.
            render_phone(): the phone on a desk, close.
            backgrounds for toon_cookies.render_set: hall, kitchen, bus, prom.
"""
import math
import os
import sys

import cv2
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "broken-cookies", "tools"))

import toon_cookies as B  # noqa: E402  (puts the other films' tools on the path)
from toon_cookies import (C, K, L, PP, R, SS, WD, ADD, W, H, Xf, blink_curve, clamp, ease_in, ease_io,  # noqa
                          ease_out, ellipse, fill, hash01, lerp, lin, mix, new_surface, poly, rad, rgb, rrect, shade,
                          smooth, spline, stroke, to_bgr_float, to_bgra_float)

_P, _mk, _sp, _hair_fill, text = SS._P, SS._mk, SS._sp, SS._hair_fill, SS.text
INTER = "/usr/share/fonts/opentype/inter/"
F_XBOLD, F_BOLD, HAND = INTER + "Inter-ExtraBold.otf", INTER + "Inter-SemiBold.otf", SS.CAVEAT
YELLOW, CORAL, MINT, NIGHT = "#ffd84a", "#ff7a5c", "#5fd6b4", "#171426"

# ================================================================= the songs (all invented)
APRIL = [1, 2, 3, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17, 20, 21, 22, 23, 24, 27, 28, 29, 30]   # the school days
SONGS = [  # title, artist, emoji of the cover, its two colours
    ("Window Seat", "The Night Buses", "🪟", "#8ac8f0", "#3a6ab8"),
    ("Ink on Your Sleeve", "Paper Lanterns", "✒️", "#c8b8f0", "#5a4a9a"),
    ("Late Bus Home", "The Night Buses", "🚌", "#f8b86a", "#c8583a"),
    ("Loud in the Library", "Quiet Riot Club", "📚", "#a8d88a", "#3a7a5a"),
    ("Yellow Raincoat Girl", "Marlo Finch", "🧥", "#fff0a0", "#e8a82a"),
    ("Orange Peel Moon", "Juniper Vale", "🍊", "#2a3a7a", "#141a3a"),
    ("Umbrella for Two", "Marlo Finch", "☔", "#9ab8d8", "#4a5a8a"),
    ("Good Morning, Stranger", "Sunday Kites", "🌅", "#ffc8a0", "#e8687a"),
    ("Only on Tuesdays", "Paper Lanterns", "🌮", "#f4e0a4", "#c8884a"),
    ("Two Rows Behind", "Quiet Riot Club", "🪑", "#d8a878", "#7a4a2a"),
    ("Out of Tune", "Small Piano", "🎹", "#e8e8f0", "#7a7a9a"),
    ("Paper Airplane Club", "Sunday Kites", "✈️", "#a8e0e8", "#3a8aa8"),
    ("Rooftop Bicycles", "Juniper Vale", "🚲", "#f0a8b8", "#a83a6a"),
    ("Over Your Shoulder", "Marlo Finch", "👀", "#b8a8e8", "#4a3a8a"),
    ("Mostly Shy", "Small Piano", "🙈", "#f8d8a8", "#c8884a"),
    ("Waiting by the Gym", "The Night Buses", "🕖", "#f09a8a", "#a8343a"),
    ("If You Turn Around", "Paper Lanterns", "🔄", "#8ae0c0", "#2a7a7a"),
    ("Third Time Lucky", "Quiet Riot Club", "🍀", "#d8f0a8", "#5a8a3a"),
    ("Hello, Finally", "Juniper Vale", "👋", "#ffd8b8", "#e8784a"),
    ("Middle of the Dance Floor", "Sunday Kites", "🕺", "#e878c8", "#5a2a8a"),
    ("Every Slow Song", "Small Piano", "🌙", "#4a5aa8", "#1a1a4a"),
    ("?", "Unknown artist", "❓", "#3a3450", "#1e1a30"),
    ("You Could've Just Asked", "Cleo's pick", "😂", "#ffe07a", "#f0983a"),
    ("Everyone's Looking", "Cleo's pick", "😳", "#ffb0a0", "#e0586a"),
    ("Save Me a Dance", "Cleo's pick", "💃", "#f8a0d0", "#8a3aa8"),
]
assert "".join(s[0][0] for s in SONGS) == "WILLYOUGOTOPROMWITHME?YES"

# ================================================================= people
CLEO = _mk(C.MAYA, skin="#a56a48", skin_sh="#85502f", skin_dk="#6b3e24", blush="#d0604e",
           hair="#241814", hair_hi="#5e4234", hair_sh="#100a08", brow="#1c110c", lash="#0e0806",
           iris_top="#1c0f08", iris_bot="#6a4020", lips="#a24a4a", mouth="#43161a", inner="#f6f2ea",
           top="#8a72c8", kind="hoodie")
WILL = _mk(C.BOY, skin="#f5d2b8", skin_sh="#dcac8e", skin_dk="#bd8c70", blush="#f0877a",
           hair="#c4924e", hair_hi="#eec488", hair_sh="#865c28", brow="#8c6230", lash="#4a3018",
           iris_top="#1e3a56", iris_bot="#5a92c0", lips="#c67a6c", mouth="#4a2020", inner="#f2efe8",
           top="#38607c", kind="hoodie")
DEE = _mk(C.MAYA, skin="#d9a67e", skin_sh="#b8835c", skin_dk="#996845", blush="#e07c6c",
          hair="#1a1414", hair_hi="#4a3a34", hair_sh="#0a0808", brow="#2a1a12", lash="#120a08",
          iris_top="#2a180c", iris_bot="#7a5230", lips="#c0605a", mouth="#4a1c20", inner="#f6f2ea",
          top="#e0855a", kind="open")
SS.CAST.update({"cleo": dict(P=CLEO, female=True, sw=0.95), "will": dict(P=WILL, female=False, sw=1.02),
                "dee": dict(P=DEE, female=True, sw=0.97)})
OUTFITS = {
    "lilac": dict(kind="hoodie", top="#8a72c8"), "denim": dict(kind="open", top="#5a7eb0", inner="#ffe7a8"),
    "coral": dict(kind="crew", top="#e07a62"), "raincoat": dict(kind="raincoat", top="#f6c22e"),
    "stripe": dict(kind="tee", top="#f4efe4", stripe="#3a8a86"), "green": dict(kind="crew", top="#5a9a72"),
    "navy": dict(kind="hoodie", top="#38607c"), "dress": dict(kind="dress", top="#f6c22e"),
    "suit": dict(kind="suit", top="#2c3352", inner="#ffffff"), "mustard": dict(kind="open", top="#e0855a"),
}


def _braids(cv, c, s, P, st, front):
    turn = st.get("turn", 0.0)
    dx, t = turn * 11, st.get("t", 0.0)
    sway = st.get("sway", 0.0)
    if not front:
        _sp(cv, c, s, [(-60 + dx, -40), (-68 + dx, 20), (-70, 110), (0, 120), (70, 110), (68 + dx, 20), (60 + dx, -40),
                       (dx, -104)], fill(P["hair_sh"]))
    xs = ((-66, 0), (-57, 1), (57, 1), (66, 0)) if front else ((-74, 0), (74, 0), (-48, 2), (48, 2))
    for j, (x0, lv) in enumerate(xs):
        sd = -1 if x0 < 0 else 1
        n = 11 if front else 13
        for k in range(n):
            u = k / (n - 1)
            x = x0 + dx * (1 - u) * 0.6 + sd * 16 * math.sin(u * 2.4) + math.sin(t * 1.9 + j + u * 2) * 3 * u + sway * u * 26
            y = -34 + (19.5 if front else 17) * k
            q = _P(c, s, x, y)
            cv.drawPath(ellipse(*q, 9.5 * s, 12.5 * s), fill(P["hair_sh"]))
            cv.drawPath(ellipse(q[0], q[1] - 1.5 * s, 8.2 * s, 10 * s), fill(P["hair"]))
            cv.drawLine(q[0] - 5 * s, q[1] - 3 * s, q[0] + 1 * s, q[1] + 5 * s, stroke(P["hair_hi"], 1.9 * s, a=0.55))
        cv.drawCircle(q[0], q[1] + 15 * s, 6.6 * s, fill("#e8b23a"))
        cv.drawCircle(q[0] - 2 * s, q[1] + 13 * s, 2.2 * s, fill("#fff0b8"))


def _cleo_back(cv, c, s, P, st):
    _braids(cv, c, s, P, st, False)


def _cleo_front(cv, c, s, P, st):
    """a centre parting, rows of braids drawn back, four long ones in front"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hp = _hair_fill(c, s, P, -110, 20)
    for sd in (-1, 1):
        _sp(cv, c, s, [(dx + 2 * sd, -70), (dx + 2 * sd, -100), (sd * 36 + dx * 0.8, -96), (sd * 60 + dx * 0.5, -56),
                       (sd * 64 + dx * 0.4, -10), (sd * 54 + dx * 0.4, 0), (sd * 47 + dx * 0.6, -34),
                       (sd * 26 + dx, -60)], hp, 0.4)
        for k in range(5):
            p = skia.Path()
            p.moveTo(*_P(c, s, dx + sd * (3 + 2 * k), -97 + 6 * k))
            p.quadTo(*_P(c, s, sd * (34 + 1.5 * k) + dx, -88 + 11 * k), *_P(c, s, sd * 61 + dx * 0.4, -46 + 11 * k))
            cv.drawPath(p, stroke(P["hair_hi"], 1.9 * s, a=0.5))
    _braids(cv, c, s, P, st, True)
    if st.get("phones", 0) > 0:
        _headphones(cv, c, s, dx, st["phones"], MINT)
    elif not st.get("bare"):
        pass
    ear = _P(c, s, -53 + dx * 0.4, 30)
    if turn > -0.4:
        cv.drawCircle(*ear, 4 * s, fill("#e8b23a"))


def _headphones(cv, c, s, dx, k, col):
    y = lerp(-20, 0, k)
    p = skia.Path()
    p.moveTo(*_P(c, s, -64 + dx * 0.4, -4 + y))
    p.cubicTo(*_P(c, s, -74 + dx * 0.7, -134 + y), *_P(c, s, 74 + dx, -134 + y), *_P(c, s, 64 + dx * 0.4, -4 + y))
    cv.drawPath(p, stroke(shade(col, 0.72), 15 * s, cap="round"))
    cv.drawPath(p, stroke(col, 10 * s, cap="round"))
    for sd in (-1, 1):
        q = _P(c, s, sd * 65 + dx * 0.4, 2 + y)
        cv.drawPath(ellipse(q[0], q[1], 14 * s, 27 * s), fill(shade(col, 0.7)))
        cv.drawPath(ellipse(q[0] + sd * 4 * s, q[1], 11 * s, 23 * s), fill(col))
        cv.drawPath(ellipse(q[0] + sd * 5 * s, q[1] - 6 * s, 4 * s, 9 * s), fill("#ffffff", 0.4))


def _neck_phones(cv, c, s, dx, by, col):
    p = skia.Path()
    p.moveTo(*_P(c, s, -50 + dx, 112 + by))
    p.cubicTo(*_P(c, s, -66 + dx, 70 + by), *_P(c, s, 66 + dx, 70 + by), *_P(c, s, 50 + dx, 112 + by))
    cv.drawPath(p, stroke(shade(col, 0.75), 12 * s))
    for sd in (-1, 1):
        with Xf(cv, *_P(c, s, sd * 44 + dx, 128 + by), rot=-sd * 24, s=s):
            cv.drawPath(ellipse(0, 0, 21, 26), fill(shade(col, 0.68)))
            cv.drawPath(ellipse(0, -2, 17, 22), fill(col))
            cv.drawPath(ellipse(-3, -8, 6, 8), fill("#ffffff", 0.35))


def _will_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-58 + dx, -40), (-61 + dx, 0), (-52, 26), (52, 26), (61 + dx, 0), (58 + dx, -40), (dx, -98)],
        fill(P["hair_sh"]))


def _will_front(cv, c, s, P, st):
    """sandy hair pushed to one side that never stays there; round glasses; freckles"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    for i in range(9):                  # freckles
        x = -30 + 7.5 * i + 3 * hash01(i, 3)
        if abs(x) < 7:
            continue
        cv.drawCircle(*_P(c, s, x + dx * 1.1, 21 + 8 * hash01(i, 4)), 1.7 * s, fill(P["skin_dk"], 0.6))
    hp = _hair_fill(c, s, P, -122, 4)
    _sp(cv, c, s, [(-57 + dx * .4, 2), (-65 + dx * .4, -36), (-56 + dx * .7, -80), (-26 + dx, -108), (14 + dx, -114),
                   (48 + dx * .8, -96), (65 + dx * .5, -52), (58 + dx * .4, 2), (52 + dx * .5, -26), (46 + dx * .8, -50),
                   (26 + dx, -42), (4 + dx, -30), (-16 + dx, -28), (-6 + dx, -46), (-26 + dx, -34), (-44 + dx * .7, -24),
                   (-38 + dx, -48), (-52 + dx * .5, -26)], hp, 0.42)
    lift = 3 * math.sin(t * 2.1)
    for a, b, m in (((6, -108), (30 + lift, -134), (12, -128)), ((-8, -106), (2 + lift, -130), (-10, -124))):
        p = skia.Path()                 # the cowlick
        p.moveTo(*_P(c, s, a[0] - 8 + dx, a[1]))
        p.quadTo(*_P(c, s, m[0] + dx, m[1]), *_P(c, s, b[0] + dx, b[1]))
        p.quadTo(*_P(c, s, m[0] + 10 + dx, m[1] + 6), *_P(c, s, a[0] + 9 + dx, a[1]))
        cv.drawPath(p, fill(P["hair"]))
    for x0, y0, x1, y1 in ((10, -106, -14, -36), (24, -104, 6, -38), (38, -96, 26, -48), (-10, -104, -34, -40),
                           (-28, -98, -50, -34)):
        p = skia.Path()
        p.moveTo(*_P(c, s, x0 + dx, y0))
        p.quadTo(*_P(c, s, (x0 + x1) / 2 + 12 + dx, (y0 + y1) / 2), *_P(c, s, x1 + dx, y1))
        cv.drawPath(p, stroke(P["hair_hi"], 2.4 * s, a=0.5))
    for sd in (-1, 1):                  # glasses
        q = _P(c, s, sd * 22 + dx * 1.25, 0)
        cv.drawCircle(*q, 18.5 * s, fill("#dff0ff", 0.14))
        cv.drawCircle(*q, 18.5 * s, stroke("#33302e", 3.1 * s))
        cv.drawLine(q[0] - 9 * s, q[1] - 4 * s, q[0] - 1 * s, q[1] - 12 * s, stroke("#ffffff", 2.2 * s, a=0.55))
        cv.drawLine(*_P(c, s, sd * 40 + dx * 1.2, -3), *_P(c, s, sd * 55 + dx * .4, -7), stroke("#33302e", 3 * s))
    p = skia.Path()
    p.moveTo(*_P(c, s, -4 + dx * 1.25, -2))
    p.quadTo(*_P(c, s, dx * 1.25, -6), *_P(c, s, 4 + dx * 1.25, -2))
    cv.drawPath(p, stroke("#33302e", 3 * s))


def _dee_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    _sp(cv, c, s, [(-64 + dx, -30), (-72, 60), (-86, 130), (0, 150), (86, 130), (72, 60), (64 + dx, -30), (dx, -108)],
        fill("#1f6e70"))


def _dee_front(cv, c, s, P, st):
    """a teal hijab, folded across under the chin"""
    dx = st.get("turn", 0.0) * 13
    col, sh = "#2f9698", "#1f6e70"
    hood = skia.Path()
    outer = [(-66, 40), (-68, -34), (-44, -94), (0, -112), (44, -94), (68, -34), (66, 40), (40, 92), (0, 104), (-40, 92)]
    hood.addPath(spline([_P(c, s, x + dx * .5, y) for x, y in outer], tension=0.42))
    inner = [(-46, 6), (-46, -30), (-30, -60), (0, -70), (30, -60), (46, -30), (46, 6), (32, 48), (0, 66), (-32, 48)]
    hood.addPath(spline([_P(c, s, x + dx * .95, y) for x, y in inner], tension=0.42))
    hood.setFillType(skia.PathFillType.kEvenOdd)
    cv.drawPath(hood, fill(col, shader=lin(_P(c, s, -60, -110), _P(c, s, 60, 100), ["#48b4b2", col, sh])))
    _sp(cv, c, s, [(-58, 66), (0, 84), (58, 60), (82, 118), (40, 176), (-20, 160), (-84, 126)], fill(col))
    for q in (((-52, 70), (0, 120), (70, 112)), ((-60, 92), (-10, 140), (52, 142)), ((-40, -80), (-62, -30), (-56, 40)),
              ((40, -84), (60, -30), (57, 40))):
        p = skia.Path()
        p.moveTo(*_P(c, s, q[0][0] + dx * .5, q[0][1]))
        p.quadTo(*_P(c, s, q[1][0] + dx * .5, q[1][1]), *_P(c, s, q[2][0] + dx * .5, q[2][1]))
        cv.drawPath(p, stroke(sh, 3 * s, a=0.6))


HAIR = {"cleo": (_cleo_back, _cleo_front), "will": (_will_back, _will_front), "dee": (_dee_back, _dee_front)}


def _torso_more(cv, c, s, P, dx, by, st, sw):
    kind, bot = P["kind"], st.get("bot", 440)
    if kind == "raincoat":
        L._torso_kid(cv, c, s, dict(P, kind="crew"), dx, by, st, sw)
        cv.drawPath(ellipse(*_P(c, s, dx, 98 + by), 78 * s, 28 * s), fill(P["top_sh"]))
        cv.drawPath(ellipse(*_P(c, s, dx, 94 + by), 40 * s, 14 * s), fill(P["skin_sh"]))
        cv.drawLine(*_P(c, s, dx, 112 + by), *_P(c, s, dx, bot), stroke(P["top_sh"], 4 * s))
        for k in range(4):
            cv.drawPath(rrect(*_P(c, s, dx - 16, 150 + 74 * k), 32 * s, 9 * s, 4 * s), fill("#8a5a1a"))
        for sd in (-1, 1):
            cv.drawPath(rrect(*_P(c, s, dx + sd * 70 - 30, 330), 60 * s, 12 * s, 5 * s), fill(P["top_sh"]))
    elif kind == "dress":
        body = K._torso_shape(c, s, dx, by, bot, sw=sw * 0.88)
        cv.drawPath(body, fill(P["skin"]))
        cv.save()
        cv.clipPath(body, doAntiAlias=True)
        d = [_P(c, s, x + dx, y) for x, y in ((-140, 190), (-62, 170), (0, 196), (62, 170), (140, 190), (150, bot + 10),
                                              (-150, bot + 10))]
        cv.drawPath(poly(d), fill(P["top"], shader=lin(_P(c, s, 0, 170), _P(c, s, 0, bot), ["#ffe07a", P["top"], P["top_sh"]])))
        for i in range(60):
            q = _P(c, s, -130 + 260 * hash01(i, 5) + dx, 200 + (bot - 200) * hash01(i, 6))
            cv.drawCircle(*q, 2.4 * s, fill("#fffbe0", 0.35 + 0.6 * abs(math.sin(st.get("t", 0) * 3 + i))))
        cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, -140 + dx, 330), *_P(c, s, 140 + dx, 346)), fill(P["top_sh"]))
        cv.restore()
        for sd in (-1, 1):
            cv.drawLine(*_P(c, s, sd * 60 + dx, 176), *_P(c, s, sd * 46 + dx, 100 + by), stroke(P["top"], 9 * s))
    elif kind == "suit":
        L._torso_kid(cv, c, s, dict(P, kind="open"), dx, by, st, sw)
        for sd in (-1, 1):
            cv.drawPath(poly([_P(c, s, sd * 40 + dx, 88 + by), _P(c, s, sd * 74 + dx, 120), _P(c, s, sd * 58 + dx, 160),
                              _P(c, s, sd * 20 + dx, 290)]), fill(P["top_hi"]))
            cv.drawPath(poly([_P(c, s, dx, 112 + by), _P(c, s, sd * 30 + dx, 98 + by), _P(c, s, sd * 30 + dx, 128 + by)]),
                        fill("#f6c22e"))
        cv.drawCircle(*_P(c, s, dx, 112 + by), 7 * s, fill("#c8921a"))
        with Xf(cv, *_P(c, s, 74 + dx, 196), s=s):          # a yellow flower
            for k in range(6):
                cv.drawCircle(9 * math.cos(k * 1.05), 9 * math.sin(k * 1.05), 6.4, fill("#ffe07a"))
            cv.drawCircle(0, 0, 5, fill("#c8781a"))


def _smile(cv, c, s, P, st):
    """a clear closed smile (the plain mouth is too small to read from far away)"""
    g = clamp((st["smile"] - 0.35) / 0.6)
    mx = st.get("turn", 0.0) * 15
    cv.drawPath(ellipse(*_P(c, s, mx, 45), 15 * s, 6 * s), fill(P["skin"]))
    w, y = 10 + 6 * g, 43 - 2.5 * g
    p = skia.Path()
    p.moveTo(*_P(c, s, mx - w, y))
    p.quadTo(*_P(c, s, mx, y + 8 + 8 * g), *_P(c, s, mx + w, y))
    cv.drawPath(p, stroke(mix(P["lips"], P["mouth"], 0.45), 3.2 * s, cap="round"))
    for sd in (-1, 1):
        cv.drawLine(*_P(c, s, mx + sd * w, y + 0.5), *_P(c, s, mx + sd * (w + 2.5), y - 2), stroke(P["skin_dk"], 2.2 * s, cap="round"))


def person(cv, x, y, s, st):
    """Cleo, Will, Dee or Max from the waist up, the face centred on (x, y).
    st: who, outfit, phones (headphones on), neck_phones, hl / hr / held, and
    the face keys of toon_chars (turn, look, lookv, smile, mouth, brow, ...)"""
    who = st.get("who", "cleo")
    if who == "max":
        return L.person(cv, x, y, s, dict(st, who="x", seed=1, age=8, arms=st.get("arms", "side")))
    female = SS.CAST[who]["female"]
    P = dict(SS.CAST[who]["P"])
    o = OUTFITS[st.get("outfit") or {"cleo": "lilac", "will": "navy", "dee": "mustard"}[who]]
    P.update(o)
    P.update(L._shades(o["top"]))
    if o["kind"] == "dress":
        P.update(sleeve=P["skin"], sleeve_sh=P["skin_sh"])
    if "stripe" not in o:
        P.pop("stripe", None)
    t = st.get("t", 0.0)
    st = dict(st, female=female, age=17)
    st.setdefault("blink", blink_curve(t + {"cleo": 1.1, "will": 0.3, "dee": 2.0}[who], 2.9))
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
    hb, hf = HAIR[who]
    hb(cv, c, s, P, st)
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 54 * s, 12 * s), fill(P["skin_sh"]))
    (_torso_more if P["kind"] in ("raincoat", "dress", "suit") else L._torso_kid)(cv, c, s, P, dx, by, st, sw)
    if st.get("neck_phones"):
        _neck_phones(cv, c, s, dx, by, MINT if female else "#c8553c")
    if who == "will":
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
        elif st.get("smile", 0) > 0.35:
            _smile(cv, c, s, P, st)
        hf(cv, c, s, P, st)
    B._arms(cv, c, s, P, st, who, dx, by, out)
    out["head"] = c
    return out


# ================================================================= the app (screen units: 1000 wide)
SW, SH, ROW, TOP = 1000, 2060, 156, 560       # the first row's top; rows are ROW apart
TX = 206                                      # where the titles start


def cover(cv, x, y, w, i):
    """the cover of song i, its top left corner at (x, y)"""
    _, _, em, a, b = SONGS[i]
    cv.save()
    cv.clipPath(rrect(x, y, w, w, w * 0.14), doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, w), fill("#fff", shader=lin((x, y), (x + w, y + w), [a, b])))
    k = i % 4
    if k == 0:
        cv.drawCircle(x + w * 0.8, y + w * 0.2, w * 0.36, fill("#ffffff", 0.16))
    elif k == 1:
        for q in range(4):
            cv.drawLine(x - 10, y + w * (0.3 * q), x + w * 0.6, y + w * (0.3 * q - 0.4), stroke("#ffffff", w * 0.05, a=0.14))
    elif k == 2:
        cv.drawCircle(x + w * 0.5, y + w * 0.5, w * 0.42, fill("#ffffff", 0.18))
    else:
        cv.drawRect(skia.Rect.MakeXYWH(x, y + w * 0.62, w, w * 0.38), fill("#000000", 0.14))
    if em == "❓":
        text(cv, "?", x + w / 2, y + w * 0.76, F_XBOLD, w * 0.76, YELLOW)
    else:
        sz = w * 0.62
        wd = SS.rich_width(em, sz, F_XBOLD)
        SS.rich(cv, em, x + w / 2 - wd / 2, y + w * 0.72, sz, "#ffffff", F_XBOLD)
    cv.restore()


def letter_xy(i, scroll=0.0):
    """the middle of song i's first letter, in screen units"""
    return TX + 22, TOP + ROW * i + 58 - scroll


def app(cv, st, t):
    """the screen.  st: n (songs in the list), scroll, row(i) -> 0..1 (how far row i
    has arrived), lit(i) -> 0..1 (the first letter glows), hide(i) -> 0..1 (the
    first letter behind a "?" block), dim (0..1: everything but the letters),
    title, focus(i) -> 0..1 (the whole row glows), toast (text, k), head (True)"""
    n = st.get("n", 1)
    sc = st.get("scroll", 0.0)
    one = lambda i: 1.0  # noqa: E731
    zero = lambda i: 0.0  # noqa: E731
    row, lit, hide, foc = st.get("row", one), st.get("lit", zero), st.get("hide", zero), st.get("focus", zero)
    dim = st.get("dim", 0.0)
    cv.drawRect(skia.Rect.MakeWH(SW, SH), fill(NIGHT, shader=lin((0, 0), (0, SH), ["#3a2c62", "#1d1832", "#141120"],
                                                                 [0, 0.32, 1])))
    y0 = -sc                            # the head of the playlist scrolls away with the list
    if y0 > -TOP:
        with Xf(cv, 0, y0):
            cv.drawPath(rrect(60, 150, 300, 300, 34), fill("#000", 0.35, blur=20))
            m = max(4, min(n, 22))
            for q in range(4):
                cv.save()
                cv.clipPath(rrect(60, 150, 300, 300, 34), doAntiAlias=True)
                if q < n:
                    cover(cv, 60 + 150 * (q % 2), 150 + 150 * (q // 2), 150, (m - 4 + q) if n >= 4 else q)
                else:
                    cv.drawRect(skia.Rect.MakeXYWH(60 + 150 * (q % 2), 150 + 150 * (q // 2), 150, 150),
                                fill(("#4a3d78", "#53458a")[q % 2]))
                cv.restore()
            text(cv, "PLAYLIST", 400, 206, F_BOLD, 32, "#b8aee0", align="left")
            SS.rich(cv, "add me a song", 400, 282, 72, "#ffffff", F_XBOLD)
            text(cv, "by cleo", 400, 340, F_BOLD, 40, "#d8d0f4", align="left")
            text(cv, "anyone with the link can add", 400, 396, F_BOLD, 32, "#9a8fc8", align="left")
            cv.drawCircle(884, 500, 50, fill(CORAL))
            cv.drawPath(poly([(869, 473), (869, 527), (913, 500)]), fill("#ffffff"))
            text(cv, "%d song%s" % (n, "" if n == 1 else "s"), 60, 518, F_BOLD, 38, "#b8aee0", align="left")
    for i in range(n):
        y = TOP + ROW * i - sc
        if y < -ROW or y > SH:
            continue
        k = row(i)
        if k <= 0:
            continue
        e = ease_out(clamp(k))
        a = clamp(k * 2.5)
        with Xf(cv, lerp(380, 0, e), 0):
            new = 1 - clamp((k - 1.0) / 1.5) if k >= 1 else 1.0       # a fresh row keeps a glow for a moment
            f = foc(i)
            g = max(0.0 if k > 2.5 else 0.5 * new, f)
            if g > 0:
                cv.drawPath(rrect(16, y + 4, SW - 32, ROW - 10, 28), fill(YELLOW if f else "#ffffff", (0.24 if f else 0.13) * g))
            aa = a * (1 - 0.72 * dim * (1 - f))
            cv.save()
            if aa < 0.99:
                cv.saveLayerAlpha(skia.Rect.MakeLTRB(0, y, SW, y + ROW), int(255 * aa))
            else:
                cv.save()
            cover(cv, 44, y + 14, 122, i)
            title = SONGS[i][0]
            sz = 54 if len(title) < 20 else 46 if len(title) < 24 else 43
            f0 = R._font(F_XBOLD, sz)
            w0 = f0.measureText(title[0])
            l_, h_ = lit(i), hide(i)
            sh_ = 20 * ease_out(clamp(l_ * 1.4)) + max(0.0, 72 - w0) * ease_out(clamp(h_))
            sh_ += (max(0.0, 60 - w0) * 0.5) * ease_out(clamp(l_ * 1.4))
            text(cv, title[1:], TX + w0 + sh_, y + 76, F_XBOLD, sz, "#ffffff", align="left")
            who_ = "guest" if i < 22 else "cleo"
            when = "Apr %d" % APRIL[i] if i < 22 else "Apr 30"
            text(cv, "added by %s  ·  %s  ·  %s" % (who_, when, "7:59" if i < 22 else "8:01"), TX, y + 124, F_BOLD, 33,
                 "#a89ed0" if i < 22 else "#ffd9a0", align="left")
            cv.restore()
            cv.restore()
            lx = TX + w0 / 2
            if l_ > 0:
                s_ = 1 + 0.35 * math.sin(clamp(l_) * math.pi) + 0.12 * clamp(l_)
                with Xf(cv, lx, y + 58, s=s_):
                    cv.drawPath(rrect(-34, -40, 68, 80, 16), fill(YELLOW, 0.55 * clamp(l_), blur=16))
                    cv.drawPath(rrect(-31, -36, 62, 72, 14), fill(YELLOW, clamp(l_ * 2)))
                text(cv, title[0], lx, y + 58 + sz * 0.36, F_XBOLD, sz * (1 + 0.1 * clamp(l_)), mix("#ffffff", "#2a1a4a",
                                                                                                    clamp(l_ * 2)))
            else:
                text(cv, title[0], lx, y + 76, F_XBOLD, sz, "#ffffff", a=a)
            if h_ > 0:
                with Xf(cv, TX + 24, y + 58, s=lerp(0.4, 1.0, ease_out(clamp(h_)))):
                    cv.drawPath(rrect(-46, -50, 92, 100, 20), fill(YELLOW, 0.5, blur=18))
                    cv.drawPath(rrect(-42, -46, 84, 92, 18), fill(YELLOW))
                    text(cv, "?", 0, 27, F_XBOLD, 76, "#2a1a4a")
    # the status bar and the player stay
    cv.drawRect(skia.Rect.MakeWH(SW, 96), fill("#241d3e", 0.94 if sc > 40 else 0.0))
    text(cv, st.get("clock", "7:59"), 70, 66, F_XBOLD, 42, "#ffffff", align="left")
    cv.drawPath(rrect(860, 36, 70, 34, 10), stroke("#ffffff", 4))
    cv.drawRect(skia.Rect.MakeXYWH(867, 43, 44, 20), fill("#ffffff"))
    if st.get("toast"):
        tx, k = st["toast"]
        if k > 0:
            w = SS.rich_width(tx, 44, F_XBOLD) + 100
            with Xf(cv, SW / 2, lerp(20, 170, ease_out(clamp(k)))):
                cv.drawPath(rrect(-w / 2, -52, w, 104, 52), fill("#000", 0.4 * clamp(k), blur=20))
                cv.drawPath(rrect(-w / 2, -52, w, 104, 52), fill("#ffffff", clamp(k * 2)))
                SS.rich(cv, tx, -w / 2 + 50, 16, 44, "#2a1a4a", F_XBOLD, a=clamp(k * 2))


PX, PY, PS = 540 - 390, 960 - 803, 0.78        # the phone on the desk: screen units -> world


def phone(cv, st, t):
    """the phone, flat, with app() on it"""
    with Xf(cv, PX, PY, s=PS):
        cv.drawPath(rrect(-46, -30, SW + 116, SH + 96, 120), fill("#0a0614", 0.5, blur=34))
        cv.drawPath(rrect(-44, -44, SW + 88, SH + 88, 118), fill(st.get("case", MINT)))
        cv.drawPath(rrect(-32, -32, SW + 64, SH + 64, 106), fill("#0c0a14"))
        cv.save()
        cv.clipPath(rrect(0, 0, SW, SH, 80), doAntiAlias=True)
        app(cv, st, t)
        cv.drawPath(poly([(620, 0), (900, 0), (300, SH), (20, SH)]), fill("#ffffff", 0.022))
        cv.restore()


def to_world(x, y):
    return PX + x * PS, PY + y * PS


def render_phone(Rr, st, t):
    """the phone close on a school desk.  st: app (dict), cam, thumb (x, y, k) in
    screen units, who (whose thumb), items"""
    t = st.get("tw", t)
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        B.wood(cv, "#d2a878")
        with Xf(cv, -110, 700, rot=-12):                 # the history notebook
            cv.drawPath(rrect(-300, -460, 640, 900, 20), fill("#2a1408", 0.3, blur=18))
            cv.drawPath(rrect(-310, -470, 640, 900, 20), fill("#3a7a8a" if st.get("who", "cleo") == "cleo" else "#38607c"))
        with Xf(cv, 1120, 1250, rot=16):                 # a pencil
            cv.drawPath(rrect(-16, -420, 32, 640, 6), fill("#f2b83a"))
            cv.drawPath(poly([(-16, -420), (16, -420), (0, -480)]), fill("#f0d8b0"))
            cv.drawPath(rrect(-16, 210, 32, 46, 8), fill("#e87a8a"))
        cv.drawRect(skia.Rect.MakeLTRB(-1500, -1500, 2600, 3400), fill("#fff", shader=rad(
            (300, 500), 1600, [(1, 0.95, 0.8, 0.22), (0, 0, 0, 0.0), (0.06, 0.03, 0.12, 0.5)], [0, 0.45, 1])))
        for fn in st.get("items", ()):
            fn(cv, t)
        phone(cv, st["app"], t)
        th = st.get("thumb")
        if th:
            x, y = to_world(th[0], th[1])
            P = SS.CAST[st.get("who", "cleo")]["P"]
            press = th[2]
            o = OUTFITS[st.get("outfit", "lilac" if st.get("who", "cleo") == "cleo" else "navy")]
            bx, by_ = x + 330, y + 900
            p = skia.Path()
            p.moveTo(bx + 60, by_ + 300)
            p.lineTo(x + 210, y + 520)
            cv.drawPath(p, stroke(shade(o["top"], 0.75), 260, cap="round"))
            cv.drawPath(p, stroke(o["top"], 236, cap="round"))
            p = skia.Path()
            p.moveTo(x + 190, y + 440)
            p.quadTo(x + 130, y + 200, x + 6, y + 14 + 8 * (1 - press))
            cv.drawPath(p, stroke("#0a0614", 104, a=0.25, blur=14))
            cv.drawPath(p, stroke(P["skin_sh"], 100, cap="round"))
            cv.drawPath(p, stroke(P["skin"], 88, cap="round"))
            with Xf(cv, x + 10, y + 18, rot=-34):
                cv.drawPath(rrect(-24, -26, 48, 56, 22), fill(mix(P["skin"], "#ffd8d0", 0.5)))
            if press > 0.6:
                cv.drawCircle(x, y, 80 * (press - 0.4), stroke("#ffffff", 6, a=0.5))
        for fn in st.get("fg", ()):
            fn(cv, t)
    return R._finish(to_bgr_float(s1), st, t, cam)


# ================================================================= little things
def note(cv, x, y, s, col=YELLOW, a=1.0, rot=0.0, double=False):
    with Xf(cv, x, y, rot=rot, s=s):
        if double:
            for q in (-24, 24):
                cv.drawPath(ellipse(q - 10, 0, 15, 11), fill(col, a))
                cv.drawLine(q + 3, -2, q + 3, -70, stroke(col, 7, a=a))
            cv.drawLine(-21, -68, 27, -68, stroke(col, 15, a=a, cap="butt"))
        else:
            cv.drawPath(ellipse(-10, 0, 15, 11), fill(col, a))
            cv.drawLine(3, -2, 3, -70, stroke(col, 7, a=a))
            p = skia.Path()
            p.moveTo(3, -70)
            p.quadTo(34, -56, 26, -28)
            cv.drawPath(p, stroke(col, 7, a=a))


def notes(cv, t, x, y, n=7, spread=300, rise=420, seed=0, a=1.0, cols=(YELLOW, CORAL, MINT, "#ffffff")):
    """music notes floating up out of (x, y)"""
    for i in range(n):
        per = 1.9 + 0.8 * hash01(i, seed)
        u = (t / per + hash01(i, seed + 1)) % 1.0
        xx = x + (hash01(i, seed + 2) - 0.5) * 2 * spread * (0.35 + 0.65 * u) + 20 * math.sin(t * 2 + i)
        note(cv, xx, y - rise * u, 0.7 + 0.5 * hash01(i, seed + 3), cols[i % len(cols)],
             a * math.sin(math.pi * u) ** 0.6, rot=14 * math.sin(t * 2.4 + i), double=i % 3 == 0)


def wall_clock(cv, x, y, r, h=7, m=59, sec=None):
    cv.drawCircle(x + 5, y + 9, r + 10, fill("#2a2018", 0.3, blur=10))
    cv.drawCircle(x, y, r + 8, fill("#2f3a4a"))
    cv.drawCircle(x, y, r, fill("#fffaf0"))
    for k in range(12):
        a = k * math.pi / 6
        cv.drawLine(x + r * 0.8 * math.sin(a), y - r * 0.8 * math.cos(a), x + r * 0.92 * math.sin(a),
                    y - r * 0.92 * math.cos(a), stroke("#2f3a4a", r * (0.07 if k % 3 == 0 else 0.035)))
    for a, ln, w, col in (((h % 12 + m / 60) * math.pi / 6, 0.5, 0.09, "#2f3a4a"), (m * math.pi / 30, 0.76, 0.06, "#2f3a4a"),
                          ((sec or 0) * math.pi / 30, 0.8, 0.025, "#e0483a")):
        if col == "#e0483a" and sec is None:
            continue
        cv.drawLine(x, y, x + r * ln * math.sin(a), y - r * ln * math.cos(a), stroke(col, r * w, cap="round"))
    cv.drawCircle(x, y, r * 0.07, fill("#e0483a"))


def small_phone(cv, x, y, s, rot=0.0, col="#c8553c", glow=0.0):
    """the back of a phone in a hand"""
    with Xf(cv, x, y, rot=rot, s=s):
        if glow > 0:
            cv.drawCircle(0, 0, 120, fill("#ffe9a0", 0.5 * glow, blur=30))
        cv.drawPath(rrect(-32, -62, 64, 124, 14), fill(shade(col, 0.7)))
        cv.drawPath(rrect(-29, -60, 58, 118, 12), fill(col))
        cv.drawPath(rrect(-22, -52, 22, 34, 8), fill("#241c1c"))
        cv.drawCircle(-11, -43, 6, fill("#5a6a7a"))
        cv.drawCircle(-11, -27, 6, fill("#5a6a7a"))


def notebook(cv, x, y, s, rot=0.0, name="Will", a=1.0):
    """the history notebook, standing up, with a name on it"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-96, -126, 200, 260, 12), fill("#1a1208", 0.3, blur=10))
        cv.drawPath(rrect(-100, -130, 200, 260, 12), fill("#c8553c"))
        cv.drawRect(skia.Rect.MakeXYWH(-100, -130, 26, 260), fill("#9a3a28"))
        cv.drawPath(rrect(-54, -88, 132, 92, 8), fill("#fff8ea"))
        text(cv, "HISTORY", 12, -60, F_XBOLD, 21, "#9a3a28")
        text(cv, name, 12, -16, HAND, 54, "#2a3a5a")


def desk(cv, x0, x1, y, col="#c89a68", thick=46):
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 10, y - 14, x1 + 10, y + 20), fill("#2a1a0c", 0.25, blur=12))
    cv.drawPath(rrect(x0, y, x1 - x0, thick, 12), fill(col, shader=lin((0, y), (0, y + thick), [shade(col, 1.15), col,
                                                                                                shade(col, 0.72)])))
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 8, y, x1 - 8, y + 6), fill("#fff0d0", 0.55))
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 40, y + thick, x1 - 40, y + 900), fill(shade(col, 0.55), shader=lin(
        (0, y + thick), (0, y + 600), [shade(col, 0.5), shade(col, 0.75)])))


# ================================================================= the history room
def _blossom_window(cv, x0, y0, x1, y1, t):
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#fff", shader=lin((0, y0), (0, y1), ["#7cc0ee", "#c8e8f8", "#fdf2dc"])))
    for i, (px, py, r_) in enumerate(((0.1, 0.98, 260), (0.75, 1.02, 300))):
        cv.drawCircle(lerp(x0, x1, px), lerp(y0, y1, py), r_, fill(("#8ac08a", "#79b47c")[i]))
    p = skia.Path()
    p.moveTo(x0 - 20, y0 + 120)
    p.quadTo(lerp(x0, x1, 0.4), y0 + 190, x1 - 10, y0 + 90)
    cv.drawPath(p, stroke("#7a5240", 20))
    for i in range(60):
        u = hash01(i, 71)
        bx = lerp(x0 - 10, x1, u)
        by_ = y0 + 120 + 50 * math.sin(u * 3) + 190 * (hash01(i, 72) - 0.42)
        cv.drawCircle(bx + 3 * math.sin(t + i), by_, 20 + 22 * hash01(i, 73), fill(("#ffd0dc", "#ffb8cc", "#ffe4ea")[i % 3], 0.95))
    for i in range(12):                 # petals coming down
        u = (t * 0.13 + hash01(i, 74)) % 1.0
        cv.drawPath(ellipse(lerp(x0, x1, hash01(i, 75)) + 40 * math.sin(t + i * 2), lerp(y0, y1, u), 9, 6), fill("#ffc4d4"))
    cv.restore()
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), stroke("#f6f2ea", 30))
    cv.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke("#f6f2ea", 14))
    cv.drawLine(x0, lerp(y0, y1, .5), x1, lerp(y0, y1, .5), stroke("#f6f2ea", 14))


def poster(cv, x, y, s, rot=0.0):
    """the prom poster: it has been on that wall since the first of April"""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(rrect(-104, -150, 216, 310, 6), fill("#1a1208", 0.25, blur=10))
        cv.drawRect(skia.Rect.MakeLTRB(-108, -155, 108, 155), fill("#fff", shader=lin((0, -155), (0, 155), ["#3a2a7a", "#8a3a8a"])))
        disco(cv, 0, -62, 46, 0.4)
        text(cv, "PROM", 0, 60, F_XBOLD, 66, YELLOW)
        text(cv, "SAT  MAY 9", 0, 104, F_XBOLD, 32, "#ffffff")
        for sx in (-1, 1):
            cv.drawRect(skia.Rect.MakeXYWH(sx * 90 - 22, -168, 44, 22), fill("#fff6c8", 0.8))


def bg_class(cv, t, st):
    cv.drawRect(skia.Rect.MakeLTRB(-1600, -1000, 2700, 2900), fill("#f3e3c4", shader=lin(
        (0, -300), (0, 1400), ["#ead2a6", "#f8ecd2", "#ecd6ae"])))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 1010, 2700, 2900), fill("#9fc0b4"))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 1000, 2700, 1022), fill("#c8986a"))
    _blossom_window(cv, -330, 150, 300, 930, t)
    wall_clock(cv, 560, 250, 84, sec=st.get("sec", t % 60), h=st.get("hm", (7, 59))[0], m=st.get("hm", (7, 59))[1])
    poster(cv, 930, 330, 1.02, rot=1.5)
    with Xf(cv, 1240, 480):             # a map: it is a history room
        cv.drawRect(skia.Rect.MakeLTRB(-150, -210, 230, 150), fill("#d8c090"))
        for k, (a, b, r_) in enumerate(((-60, -80, 70), (60, -60, 90), (20, 60, 60), (150, 40, 60))):
            cv.drawPath(ellipse(a, b, r_, r_ * 0.7), fill("#8aa878"))


def render_class(Rr, st, t):
    """the history room from the front.  st: cam, cleo (person keys or None), will
    (person keys or None), focus (0: on Cleo .. 1: on Will), others (True), hm,
    desk_items [fn(cv, t)] on her desk, will_items [fn], fg [fn], blur"""
    t = st.get("tw", t)
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    f = st.get("focus", 0.0)

    def blur(img, s_):
        return cv2.GaussianBlur(img, (0, 0), s_) if s_ > 0.4 else img
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.8):
        bg_class(cv, t, st)
    img = blur(to_bgr_float(s1), lerp(4.5, 2.0, f))
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 0.88):           # the back row
        for x, y, sd in ((118, 800, 4), (1190, 790, 7)):
            if st.get("others", True):
                L.person(c2, x, y, 0.62, dict(who="x", seed=sd, age=17, t=t, arms="side", smile=0.2,
                                              turn=0.2 * math.sin(t * 0.4 + sd), lookv=0.7))
                desk(c2, x - 150, x + 150, y + 210, thick=26)
        w_ = st.get("will")
        if w_:
            person(c2, w_.get("x", 832), w_.get("y", 792), w_.get("s", 0.86), dict(w_, who="will", t=t))
            c2.save()
            c2.clipRect(skia.Rect.MakeLTRB(-2000, -2000, 3000, 1086))
            for fn in st.get("will_items", ()):
                fn(c2, t)
            c2.restore()
            desk(c2, 600, 1066, 1082, thick=34)
    img = over_premul(img, blur(to_bgra_float(s2), lerp(3.6, 0.0, f)))
    cl = st.get("cleo")
    s3 = new_surface()
    c3 = s3.getCanvas()
    c3.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c3, 1.0):
        if cl:
            person(c3, cl["x"], cl["y"], cl["s"], dict(cl, who="cleo", t=t))
            dy = st.get("desk_y", 1450)
            for k, (x0, w_, h_, col) in enumerate(((770, 270, 46, "#3a7a8a"), (790, 236, 38, "#f6c22e"), (782, 220, 42, "#c8553c"))):
                yy = dy - (46, 84, 126)[k]
                c3.drawPath(rrect(x0, yy, w_, h_, 8), fill(col, shader=lin((0, yy), (0, yy + h_), [shade(col, 1.15), col, shade(col, 0.7)])))
                c3.drawRect(skia.Rect.MakeXYWH(x0 + w_ * 0.72, yy, 14, h_), fill("#fff8ea", 0.8))
            desk(c3, -400, 1500, dy, thick=64)
            for fn in st.get("desk_items", ()):
                fn(c3, t)
        for fn in st.get("fg", ()):
            fn(c3, t)
    img = over_premul(img, blur(to_bgra_float(s3), lerp(0.0, 9.0, f)))
    return R._finish(img, st, t, cam)


# ================================================================= other places (for toon_cookies.render_set)
def bg_hall(cv, t, st):
    cv.drawRect(skia.Rect.MakeLTRB(-1600, -1000, 2700, 2900), fill("#efe6d4"))
    for k in range(-8, 18):
        x = k * 170
        cv.drawPath(rrect(x + 5, 250, 160, 1300, 8), fill(("#e07a62", "#d86e58")[k % 2], shader=lin(
            (0, 250), (0, 1500), ["#f09078", "#d86e58", "#b85542"])))
        for j in range(4):
            cv.drawLine(x + 44, 330 + 22 * j, x + 126, 330 + 22 * j, stroke("#a84a38", 7))
        cv.drawPath(rrect(x + 130, 820, 18, 76, 8), fill("#d8dce2"))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 1550, 2700, 2900), fill("#c8bca4"))
    for k in range(-2, 5):
        cv.drawPath(rrect(k * 420, 60, 260, 34, 14), fill("#fffbe8"))
    poster(cv, 200, 560, 0.86, rot=-4)


def bg_kitchen(cv, t, st):
    cv.drawRect(skia.Rect.MakeLTRB(-1600, -1000, 2700, 2900), fill("#cfe4e0"))
    for i in range(-14, 26):
        for j in range(5):
            cv.drawPath(rrect(i * 110, 760 + 84 * j, 104, 78, 6), fill(("#ffffff", "#f2f6f4")[(i + j) % 2]))
    _blossom_window(cv, 120, 170, 660, 660, t)
    cv.drawPath(rrect(780, 130, 520, 1500, 40), fill("#f4a65a", shader=lin((780, 0), (1300, 0), ["#ffc07a", "#e08a3e"])))
    cv.drawLine(780, 620, 1300, 620, stroke("#b86a2a", 8))
    cv.drawPath(rrect(812, 420, 22, 150, 10), fill("#fff4e0"))
    cv.drawPath(rrect(812, 680, 22, 220, 10), fill("#fff4e0"))
    for i, (x, y, em) in enumerate(((930, 300, "🦖"), (1030, 420, "🌟"), (940, 760, "🍕"))):
        SS.rich(cv, em, x, y, 80, "#fff", F_XBOLD)


def bg_bus(cv, t, st):
    B._street(cv, (-900, -400, 2000, 1500), t, "rain")
    cv.drawRect(skia.Rect.MakeLTRB(-900, 1490, 2000, 2900), fill("#6a7688", shader=lin((0, 1490), (0, 2200), ["#8492a2", "#4a5466"])))
    for i in range(14):                 # rings in the puddles
        u = (t * 1.4 + hash01(i, 81)) % 1.0
        cv.drawPath(ellipse(-60 + 1200 * hash01(i, 82), 1540 + 330 * hash01(i, 83), 60 * u, 16 * u), stroke("#dceaf6", 4, a=0.7 * (1 - u)))


def shelter(cv, t):
    """the bus shelter she dances under: posts, a roof, the stop sign"""
    cv.drawRect(skia.Rect.MakeLTRB(-60, 350, 1140, 400), fill("#2f4a5a"))
    cv.drawPath(poly([(-90, 300), (1170, 300), (1140, 356), (-60, 356)]), fill("#48b4a0"))
    for x in (20, 1040):
        cv.drawRect(skia.Rect.MakeLTRB(x, 400, x + 26, 1900), fill("#2f4a5a"))
    for i in range(26):                 # rain bouncing on the roof
        u = (t * 3.1 + hash01(i, 91)) % 1.0
        x = -80 + 1240 * hash01(i, 92)
        cv.drawLine(x, 298 - 26 * math.sin(u * 3.1), x + 5, 292 - 26 * math.sin(u * 3.1), stroke("#e8f4ff", 5, a=0.8))
    with Xf(cv, 912, 660):
        cv.drawPath(rrect(-74, -84, 148, 168, 20), fill("#f6c22e"))
        SS.rich(cv, "🚌", -46, 20, 92, "#fff", F_XBOLD)


def disco(cv, x, y, r, t):
    cv.drawCircle(x, y, r * 1.9, fill("#fff", 1.0, shader=rad((x, y), r * 1.9, [(1, 1, 1, 0.4), (1, 1, 1, 0.0)])))
    cv.save()
    cv.clipPath(ellipse(x, y, r, r), doAntiAlias=True)
    cv.drawCircle(x, y, r, fill("#8a90b8"))
    n = 9
    for j in range(-n // 2 - 1, n // 2 + 2):
        la = j / n * math.pi
        rr, yy = r * math.cos(la), y + r * math.sin(la)
        for i in range(12):
            a = (i / 12 * math.pi + t * 0.6) % math.pi
            xx = x - rr * math.cos(a)
            wd = rr * math.sin(a) * 0.26
            g = hash01(i, j + 20, int(t * 5))
            cv.drawRect(skia.Rect.MakeXYWH(xx - wd / 2, yy - r * 0.15, wd * 0.88, r * 0.29),
                        fill(("#ffffff", "#c8d0f0", "#f0b8e0", "#ffe9a0", "#7a82b0")[int(g * 5)]))
    cv.restore()
    cv.drawPath(ellipse(x - r * 0.36, y - r * 0.4, r * 0.2, r * 0.13), fill("#ffffff", 0.7, blur=r * 0.05))


def bg_prom(cv, t, st):
    cv.drawRect(skia.Rect.MakeLTRB(-1600, -1000, 2700, 2900), fill("#2a1a5a", shader=lin(
        (0, -100), (0, 1900), ["#1c1244", "#4a2a7a", "#8a3a80"])))
    for i in range(46):                 # the disco ball's spots drift over the walls
        a = i * 2.39 + t * 0.22
        rr = 180 + 1100 * ((i * 0.618) % 1.0)
        cv.drawPath(ellipse(540 + rr * math.cos(a), 640 + rr * 0.9 * math.sin(a), 30, 22),
                    fill(("#ffe9a0", "#ffb0e0", "#a8f0e0", "#ffffff")[i % 4], 0.32))
    for j in range(2):                  # streamers and fairy lights
        for i in range(-1, 5):
            x0, x1 = i * 300 - 60 * j, i * 300 + 300 - 60 * j
            p = skia.Path()
            p.moveTo(x0, 660 + 30 * j)
            p.quadTo((x0 + x1) / 2, 780 + 40 * j, x1, 660 + 30 * j)
            cv.drawPath(p, stroke(("#f6c22e", "#5fd6b4")[j], 7, a=0.8))
            for k in range(6):
                u = (k + .5) / 6
                yy = 660 + 30 * j + 2 * u * (1 - u) * (120 + 10 * j)
                on = 0.5 + 0.5 * math.sin(t * 4 + i * 2 + k + j)
                cv.drawCircle(lerp(x0, x1, u), yy + 12, 24, fill("#ffe9a0", 0.35 * on, blur=8))
                cv.drawCircle(lerp(x0, x1, u), yy + 12, 8, fill("#fff4c8", 0.5 + 0.5 * on))
    cv.drawRect(skia.Rect.MakeLTRB(-1600, 1520, 2700, 2900), fill("#3a2060", shader=lin((0, 1520), (0, 2000), ["#7a4a9a", "#2a164a"])))
    for i in range(9):                  # the crowd, dancing
        x = -40 + 145 * i
        b = 14 * abs(math.sin(t * 4.2 + i * 1.3))
        cv.drawCircle(x, 1210 - b + 40 * hash01(i, 61), 52, fill("#1e1240"))
        cv.drawPath(rrect(x - 78, 1262 - b + 40 * hash01(i, 61), 156, 500, 70), fill("#1e1240"))


B.BGS.update({"hall": bg_hall, "kitchen": bg_kitchen, "bus": bg_bus, "prom": bg_prom})


def crew(cv, x, y, s, st):
    """person() under the name toon_cookies.render_set calls; st behind: fn(cv, t) drawn first"""
    if st.get("behind"):
        st["behind"](cv, st.get("t", 0.0))
    return person(cv, x, y, s, st)


def seating_map(cv, t, k, steps):
    """a plan of the room, seen from above, on a card: where the three titles point.
    k: the card arrives; steps: three 0..1 (two rows behind, over your shoulder, turn around)"""
    if k <= 0:
        return
    with Xf(cv, 540, 1300 + 500 * (1 - ease_out(k)) ** 2):
        cv.drawPath(rrect(-330, -226, 660, 452, 44), fill("#000", 0.55, blur=30))
        cv.drawPath(rrect(-330, -226, 660, 452, 44), fill("#fff6e2"))
        cv.drawPath(rrect(-330, -226, 660, 452, 44), stroke(YELLOW, 8))
        cv.drawPath(rrect(-150, -208, 300, 20, 8), fill("#3a7a5a"))          # the board
        xs, ys = (-190, 0, 190), (-112, 14, 140)
        for r_ in range(3):
            for q in range(3):
                cv.drawPath(rrect(xs[q] - 66, ys[r_] - 38, 132, 76, 14), fill("#e2c49a"))
        cv.drawPath(rrect(xs[0] - 66, ys[0] - 38, 132, 76, 14), fill(MINT))
        text(cv, "ME", xs[0], ys[0] + 16, F_XBOLD, 46, "#1c3a34")
        a, b, c_ = [ease_out(clamp(v)) for v in steps]
        for n, r_ in ((1, 1), (2, 2)):
            kk = clamp(a * 2 - (n - 1))
            if kk > 0:
                cv.drawPath(rrect(-272, ys[r_] - 48, 544, 96, 18), stroke(CORAL, 7, a=kk * (1 - 0.6 * b)))
                text(cv, str(n), -300, ys[r_] + 14, F_XBOLD, 40, CORAL, a=kk)
        if b > 0:                       # over her shoulder: his desk
            cv.drawPath(rrect(xs[1] - 66, ys[2] - 38, 132, 76, 14), fill(YELLOW, b))
            text(cv, "?" if c_ < 0.5 else "WILL", xs[1], ys[2] + 16, F_XBOLD, 46, "#2a1a4a", a=b)
            p = skia.Path()
            p.moveTo(xs[0] + 40, ys[0] + 48)
            p.quadTo(xs[0] + 60, ys[1] + 60, lerp(xs[0] + 40, xs[1] - 78, b), lerp(ys[0] + 48, ys[2] - 14, b))
            cv.drawPath(p, stroke("#e0483a", 11, cap="round"))
            if b > 0.9:
                cv.drawPath(poly([(xs[1] - 70, ys[2] - 8), (xs[1] - 104, ys[2] - 10), (xs[1] - 88, ys[2] - 42)]), fill("#e0483a"))
        if c_ > 0:                      # turn around
            p = skia.Path()
            p.addArc(skia.Rect.MakeLTRB(xs[0] - 88, ys[0] - 62, xs[0] + 88, ys[0] + 62), -60, 300 * c_)
            cv.drawPath(p, stroke("#e0483a", 10, cap="round"))


def cereal(cv, x, y, s, t):
    with Xf(cv, x, y, s=s):
        cv.drawPath(ellipse(0, 0, 130, 30), fill("#fffdf4"))
        for i in range(16):
            cv.drawCircle(-96 + 192 * hash01(i, 31), -10 + 18 * hash01(i, 32), 11, stroke(("#e0783a", "#f2b83a", "#d0504a")[i % 3], 7))
        cv.drawPath(spline([(-134, 0), (-104, 78), (-50, 112), (50, 112), (104, 78), (134, 0), (0, 32)], tension=0.35),
                    fill("#48a0c8", shader=lin((-130, 0), (130, 0), ["#6ac0e0", "#48a0c8", "#2f7a9e"])))


def table(cv, y, col="#e0b27a"):
    desk(cv, -500, 1600, y, col=col, thick=60)


def earbuds(cv, a, b, m, t):
    """one pair, two people: from ear a and ear b to the split at m"""
    for q in (a, b):
        p = skia.Path()
        p.moveTo(*q)
        p.cubicTo(q[0], q[1] + 150, m[0], m[1] - 90, *m)
        cv.drawPath(p, stroke("#2a1a4a", 11, a=0.35))
        cv.drawPath(p, stroke("#ffffff", 7))
        cv.drawCircle(*q, 13, fill("#ffffff"))
    p = skia.Path()
    p.moveTo(*m)
    p.quadTo(m[0] + 14 * math.sin(t * 2), m[1] + 140, m[0] + 10, m[1] + 320)
    cv.drawPath(p, stroke("#ffffff", 7))


def render_place(Rr, st, t):
    """toon_cookies.render_set with this film's people"""
    keep = B.person
    B.person = crew
    try:
        return B.render_set(Rr, dict(st, counter=False), t)
    finally:
        B.person = keep
