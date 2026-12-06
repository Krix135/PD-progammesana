"""Sets, characters and props for "The First Date" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of The Umbrella Girl and
The Paper Planes (it reuses their renderer, faces, hands and handwriting).
New here:

  people   Henry (82, his only suit: navy, white shirt, a burgundy tie, a
           white moustache) and Ellie (80, a lilac cardigan, pearls, soft white
           curls), as full figures that stand, sit on a bench or walk away
           from us, from the front or from behind
  props    a yellow rose (in a hand, offered, on a lap, in a glass), the park
           bench (cast-iron ends, wooden slats, "H + E 1971" carved in the back)
  sets     park()   the bench by the lake, straight on: sky, far shore, the
                    lake with its ducks and glitter, a willow, a lamp post
           lake()   from behind the bench, out over the water (also the path
                    that leads to it, for the walk)
           room()   inside: his hallway mirror, her armchair at dusk, the
                    night windowsill
           insert() close-ups (the watch, the florist, the fridge notes, the
                    notebook, the ring, two hands)
  light    morning, summer, spring, autumn, winter, grey (the day she doesn't
           know him), golden (the moment she does), dusk, night

Units: figures are drawn in "figure units" around the face centre (face
about 130 tall, standing feet at +1050, seated feet at +900); the park is in
world pixels with the ground line at GY.
"""
import math
import os
import sys

import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
UG = os.path.abspath(os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
PPT = os.path.abspath(os.path.join(HERE, "..", "..", "paper-planes", "tools"))
for p in (UG, PPT):
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_chars as C  # noqa: E402
import toon_planes as PP  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_io, ease_out, ellipse, fill, hash01, lerp, lin,  # noqa: E402
                      mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P

# ================================================================= light
LIGHT = {
    "morning": dict(sky_top="#8fb6dc", sky_bot="#fbe3c4", amb=(1.0, 0.97, 0.93), key="#ffd9a0", key_k=0.42,
                    haze="#fde6c8", water_top="#9cc0d8", water_bot="#5d87a6", far="#8fa8b4", grass="#7da352",
                    grass_dk="#5b8040", path="#d9c7a6", win_in="#3a2f2a", sun_col="#ffe3a8"),
    "summer": dict(sky_top="#6fa6dd", sky_bot="#dcecf4", amb=(1.0, 1.0, 0.98), key="#fff3d6", key_k=0.3,
                   haze="#e8f1f5", water_top="#8dbbd8", water_bot="#3f7298", far="#7f9fa6", grass="#6f9e45",
                   grass_dk="#4f7d34", path="#dccbaa", win_in="#2c2a28", sun_col="#fff6d8"),
    "spring": dict(sky_top="#9cc4e6", sky_bot="#f4e8ee", amb=(1.0, 0.98, 0.98), key="#fff0e0", key_k=0.3,
                   haze="#f3e6ec", water_top="#a9cbe0", water_bot="#6992b0", far="#97b0ae", grass="#8fbc5a",
                   grass_dk="#6a9a42", path="#e0d0b4", win_in="#2c2a28", sun_col="#fff6e8"),
    "autumn": dict(sky_top="#c9a37f", sky_bot="#f6dcb4", amb=(1.0, 0.92, 0.82), key="#ffc27a", key_k=0.45,
                   haze="#f6d4a6", water_top="#b9b4a2", water_bot="#6a7782", far="#a98a62", grass="#9a9a4e",
                   grass_dk="#76743a", path="#d6bf98", win_in="#33261f", sun_col="#ffd08a"),
    "winter": dict(sky_top="#a8b8cc", sky_bot="#eef1f5", amb=(0.9, 0.93, 1.0), key="#ffffff", key_k=0.12,
                   haze="#e6ebf1", water_top="#b8c6d2", water_bot="#7d90a2", far="#b9c3cc", grass="#e9eef3",
                   grass_dk="#c9d2dc", path="#e4e8ee", win_in="#252933", sun_col="#ffffff"),
    "grey": dict(sky_top="#7b848f", sky_bot="#b9bec4", amb=(0.78, 0.81, 0.86), key="#d6dde6", key_k=0.05,
                 haze="#a9b0b8", water_top="#8e98a2", water_bot="#56616c", far="#7d878c", grass="#6d8156",
                 grass_dk="#536645", path="#b6ad9c", win_in="#20232a", sun_col="#e6e9ee"),
    "golden": dict(sky_top="#d99a64", sky_bot="#f8dca8", amb=(1.0, 0.92, 0.8), key="#ffc96e", key_k=0.42,
                   haze="#ffe2a6", water_top="#f4cc8a", water_bot="#8c8a7c", far="#b99c6c", grass="#8fa64a",
                   grass_dk="#6c8236", path="#e8cf9e", win_in="#3a2a20", sun_col="#fff0b8"),
    "dusk": dict(sky_top="#3c3f69", sky_bot="#e0896a", amb=(0.7, 0.64, 0.74), key="#ff9e6e", key_k=0.35,
                 haze="#d08a7a", water_top="#b7706a", water_bot="#2f3552", far="#4a4560", grass="#4f5a3e",
                 grass_dk="#3a4430", path="#8a7a72", win_in="#1a1418", sun_col="#ffb080"),
    "night": dict(sky_top="#0d1430", sky_bot="#2c3a63", amb=(0.42, 0.48, 0.66), key="#a8c0ff", key_k=0.18,
                  haze="#30406a", water_top="#25345a", water_bot="#0c1224", far="#1c2540", grass="#202c26",
                  grass_dk="#141c18", path="#3a3e4a", win_in="#0a0c12", sun_col="#e8eeff"),
}


def light(tod):
    """'morning' or ('grey', 'golden', k) -> a palette dict"""
    if isinstance(tod, dict):
        return dict(tod)
    if isinstance(tod, str):
        tod = (tod,)
    a = LIGHT[tod[0]]
    if len(tod) == 1:
        return dict(a)
    b, k = LIGHT[tod[1]], clamp(tod[2])
    out = {}
    for key, v in a.items():
        w = b[key]
        if isinstance(v, str):
            out[key] = mix(v, w, k)
        elif isinstance(v, tuple):
            out[key] = tuple(lerp(p, q, k) for p, q in zip(v, w))
        else:
            out[key] = lerp(v, w, k)
    return out


# ================================================================= people
ELLIE = dict(PP.ROSE_OLD, skin="#f2d2c0", skin_sh="#dbb09c", skin_dk="#bb8a76", blush="#ec958f",
             hair="#eeece8", hair_hi="#ffffff", hair_sh="#b9b2aa", brow="#bdb4a9", lash="#5a4a44",
             iris_top="#3d5468", iris_bot="#86a0b0", lips="#c27e7c",
             cloth="#a993c6", cloth_sh="#7f6a9f", cloth_hi="#c4b3db", inner="#f6f1e8", inner_sh="#dcd3c4",
             button="#f6efe2", skirt="#5f6f8c", skirt_sh="#4a5770", skirt_hi="#7584a0", legs="#e8c8b6",
             legs_sh="#c9a592", shoe="#6a4434", shoe_hi="#8c5e4a")
HENRY = dict(PP.TOM_OLD, skin="#eec4a9", skin_sh="#cf9f86", skin_dk="#ae8068", hair="#e9e7e3", hair_hi="#ffffff",
             hair_sh="#aca69e", brow="#e2ded8", iris_top="#3a2818", iris_bot="#7a5a3a",
             suit="#2d3b5a", suit_sh="#1f2840", suit_hi="#44557c", shirt="#f5f4f0", shirt_sh="#d6d4cd",
             tie="#7c2934", tie_sh="#5c1c25", tie_hi="#a0414e", trousers="#28344f", trousers_sh="#1c2539",
             shoe="#1d1a1a", shoe_hi="#4a4444", tash="#ece9e4", tash_sh="#b8b2aa",
             cloth="#8a7660", cloth_sh="#6a5946", cloth_hi="#a8937a", inner="#eef0f3", inner_sh="#cdd1d8",
             button="#c9c3b6", coat="#5b4a3c", coat_sh="#45372c", coat_hi="#76624f", scarf="#a33a3a",
             scarf_sh="#7c2a2a")
YELLOW_ROSE = dict(petal="#f7cd45", petal_sh="#e0a21c", petal_hi="#fff0a6", core="#c98510", leaf="#4f8a3a",
                   leaf_sh="#356a28", stem="#4a7a32")


def palette_for(who, st):
    P = st.get("pal_force")
    if P:
        return P
    P = dict(ELLIE if who == "ellie" else HENRY)
    P.update(st.get("pal_over", {}))
    return P


# ----------------------------------------------------------------- hair
def _curls_back(cv, c, s, P, st):
    """Ellie's soft white curls: the mass behind her head"""
    turn = st.get("turn", 0.0)
    dx = turn * 8
    cv.drawPath(ellipse(*_P(c, s, dx, -30), 76 * s, 74 * s), fill(P["hair_sh"]))
    for i in range(9):
        a = math.radians(150 + 240 * i / 8)
        cx, cy = 62 * math.cos(a) + dx, -26 + 60 * math.sin(a) * 0.95
        if cy > 26:
            continue
        cv.drawCircle(*_P(c, s, cx, cy), 22 * s, fill(P["hair_sh"]))
    # down to just below the ears at the sides
    for sd in (-1, 1):
        cv.drawPath(ellipse(*_P(c, s, sd * 58 + dx * 0.5, 10), 22 * s, 34 * s), fill(P["hair_sh"]))


def _curl(cv, p, r, P, s, i=0):
    """one soft curl: a disc with a shaded lower edge, a light upper edge and a
    faint spiral (no shiny dots)"""
    col = P["hair"] if i % 3 else mix(P["hair"], P["hair_sh"], 0.2)
    cv.drawCircle(p[0], p[1], r, fill(col))
    box = skia.Rect.MakeXYWH(p[0] - r * 0.86, p[1] - r * 0.86, r * 1.72, r * 1.72)
    a = skia.Path()
    a.addArc(box, 10, 130)
    cv.drawPath(a, stroke(P["hair_sh"], 2.2 * s, a=0.55))
    h = skia.Path()
    h.addArc(box, 200, 70)
    cv.drawPath(h, stroke(P["hair_hi"], 2.0 * s, a=0.7))
    sp = skia.Path()
    sp.addArc(skia.Rect.MakeXYWH(p[0] - r * 0.42, p[1] - r * 0.42, r * 0.84, r * 0.84), 30 + 37 * (i % 5), 230)
    cv.drawPath(sp, stroke(P["hair_sh"], 1.1 * s, a=0.4))


def _curls_front(cv, c, s, P, st):
    """the curls over her crown and temples, drawn after the face"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    sw = wobble(t, 0.25, 7.0, 0.6)
    hs = lin(_P(c, s, 0, -100), _P(c, s, 0, 20), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.5, 1])
    hp = fill(P["hair"], shader=hs)
    # the crown: a soft cap that ends above the forehead
    cap = [(-60 + dx * 0.4, 2), (-64 + dx * 0.5, -36), (-46 + dx * 0.8, -74), (-6 + dx, -92), (38 + dx, -82),
           (62 + dx * 0.5, -44), (60 + dx * 0.3, 2), (48 + dx * 0.6, -30), (22 + dx, -50), (-18 + dx, -52),
           (-50 + dx * 0.6, -28)]
    cv.drawPath(spline([_P(c, s, px, py) for px, py in cap], tension=0.5), hp)
    # curls along the hairline and over the crown
    curls = [(-54, -12, 15), (-58, -40, 16), (-46, -64, 17), (-24, -80, 17), (2, -86, 17), (28, -80, 17),
             (48, -62, 16), (58, -36, 15), (56, -10, 14), (-34, -54, 14), (-8, -60, 14), (18, -58, 14),
             (40, -48, 13), (-14, -74, 13), (14, -74, 13)]
    for i, (x, y, r) in enumerate(curls):
        x = x + dx * (0.6 if abs(x) < 40 else 0.35)
        y = y + sw * (0.3 if y < -40 else 0)
        _curl(cv, _P(c, s, x, y), r * s, P, s, i)
    # pearl earrings
    for sd in (-1, 1):
        if sd * turn > 0.35:
            continue
        cv.drawCircle(*_P(c, s, sd * 54 + dx * 0.2, 30), 4.2 * s, fill("#f6f2ea"))
        cv.drawCircle(*_P(c, s, sd * 54 + dx * 0.2 - 1.2, 28.8), 1.5 * s, fill("#ffffff"))


def _moustache(cv, c, s, P, st):
    turn = st.get("turn", 0.0)
    mx = turn * 13 * 1.2
    sm = st.get("smile", 0.0)
    for sd in (-1, 1):
        m = skia.Path()
        m.moveTo(*_P(c, s, mx, 34))
        m.cubicTo(*_P(c, s, mx + sd * 8, 31), *_P(c, s, mx + sd * 18, 33), *_P(c, s, mx + sd * (22 + 2 * sm), 42 - 3 * sm))
        m.cubicTo(*_P(c, s, mx + sd * 16, 43), *_P(c, s, mx + sd * 8, 40), *_P(c, s, mx, 40))
        m.close()
        cv.drawPath(m, fill(P["tash"]))
        cv.drawPath(m, stroke(P["tash_sh"], 0.9 * s, a=0.6))
        for k in range(3):
            cv.drawLine(*_P(c, s, mx + sd * (5 + 5 * k), 35), *_P(c, s, mx + sd * (7 + 5 * k), 40),
                        stroke(P["tash_sh"], 0.8 * s, a=0.5))


def _bushy_brows(cv, c, s, P, st):
    turn = st.get("turn", 0.0)
    dx = turn * 13
    b = st.get("brow", 0.0)
    up = st.get("brow_up", 0.0)
    for sd in (-1, 1):
        ex = sd * 21.5 * (1 - 0.15 * max(0, sd * turn)) + dx
        y0 = -13 - 5 * up
        for k in range(6):
            u = k / 5
            x = ex - sd * 10 + sd * 21 * u
            y = y0 + (1.0 - 3.5 * b) * (1 - u) + (1.8 + b) * u - 3.0 * math.sin(math.pi * u)
            cv.drawLine(*_P(c, s, x, y + 1.5), *_P(c, s, x + sd * 4, y - 2.5), stroke(P["brow"], 2.2 * s, a=0.95))


# ----------------------------------------------------------------- bodies
def _pearls(cv, c, s, dx, by):
    for i in range(15):
        u = i / 14
        x = lerp(-34, 34, u) + dx
        y = 94 + by + 22 * math.sin(math.pi * u)
        cv.drawCircle(*_P(c, s, x, y), 3.8 * s, fill("#efe9de"))
        cv.drawCircle(*_P(c, s, x - 1.1, y - 1.2), 1.3 * s, fill("#ffffff"))


def _brooch(cv, c, s, dx):
    x, y = -62 + dx, 168
    for k in range(5):
        a = k * 2 * math.pi / 5
        cv.drawCircle(*_P(c, s, x + 6 * math.cos(a), y + 6 * math.sin(a)), 4.5 * s, fill("#d9b65a"))
    cv.drawCircle(*_P(c, s, x, y), 4 * s, fill("#7fa8c9"))
    cv.drawCircle(*_P(c, s, x - 1, y - 1), 1.4 * s, fill("#ffffff", 0.8))


def _suit_torso(cv, c, s, P, dx, by, outfit="suit", standing=False):
    """Henry's only suit (or his winter overcoat and scarf over it)"""
    sw = 1.12
    coat = outfit == "coat"
    col, col_sh, col_hi = (P["coat"], P["coat_sh"], P["coat_hi"]) if coat else (P["suit"], P["suit_sh"], P["suit_hi"])
    bot = (560 if coat else 490) if standing else (470 if coat else 430)
    pts = [(-28 + dx, 88 + by), (-86 * sw + dx, 106 + by), (-122 * sw + dx, 160), (-128 * sw + dx, bot),
           (128 * sw + dx, bot), (122 * sw + dx, 160), (86 * sw + dx, 106 + by), (28 + dx, 88 + by)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot), [col_hi, col, col_sh])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    # shirt and tie in the V
    vb = 300
    cv.drawPath(poly([_P(c, s, -34 + dx, 90 + by), _P(c, s, 34 + dx, 90 + by), _P(c, s, 6 + dx, vb),
                      _P(c, s, -6 + dx, vb)]), fill(P["shirt"]))
    tie = poly([_P(c, s, -8 + dx, 126 + by), _P(c, s, 8 + dx, 126 + by), _P(c, s, 17 + dx, 262),
                _P(c, s, dx, 286), _P(c, s, -17 + dx, 262)])
    cv.drawPath(tie, fill(P["tie"], shader=lin(_P(c, s, dx, 126), _P(c, s, dx, 286), [P["tie_hi"], P["tie"],
                                                                                      P["tie_sh"]])))
    for k in range(5):     # little dots on the tie
        cv.drawCircle(*_P(c, s, dx + (-6 if k % 2 else 6), 150 + 26 * k), 2.0 * s, fill("#e8c46a", 0.8))
    knot = poly([_P(c, s, -11 + dx, 108 + by), _P(c, s, 11 + dx, 108 + by), _P(c, s, 8 + dx, 128 + by),
                 _P(c, s, -8 + dx, 128 + by)])
    cv.drawPath(knot, fill(P["tie_sh"]))
    for sd in (-1, 1):      # shirt collar points
        cp = poly([_P(c, s, dx, 106 + by), _P(c, s, sd * 34 + dx, 86 + by), _P(c, s, sd * 40 + dx, 120 + by),
                   _P(c, s, sd * 10 + dx, 132 + by)])
        cv.drawPath(cp, fill(P["shirt"]))
        cv.drawPath(cp, stroke(P["shirt_sh"], 1.4 * s))
    # lapels: from the collar down to the button, with the notch
    for sd in (-1, 1):
        lp = poly([_P(c, s, sd * 36 + dx, 90 + by), _P(c, s, sd * 64 + dx, 132), _P(c, s, sd * 52 + dx, 142),
                   _P(c, s, sd * 62 + dx, 154), _P(c, s, sd * 8 + dx, vb + 4), _P(c, s, sd * 22 + dx, 112 + by)])
        cv.drawPath(lp, fill(shade(col, 1.08)))
        cv.drawPath(lp, stroke(col_sh, 2.0 * s))
        edge = skia.Path()
        edge.moveTo(*_P(c, s, sd * 6 + dx, vb + 2))
        edge.quadTo(*_P(c, s, sd * 10 + dx, 380), *_P(c, s, sd * 46 + dx, bot))
        cv.drawPath(edge, stroke(col_sh, 3.0 * s))
        # pocket flaps
        cv.drawLine(*_P(c, s, sd * 56 + dx, 372), *_P(c, s, sd * 104 + dx, 368), stroke(col_sh, 3 * s))
    cv.drawCircle(*_P(c, s, dx + 1, vb + 18), 5 * s, fill("#151b2a" if not coat else "#2a2019"))
    if not coat:
        # a yellow pocket square, to match the rose
        cv.drawPath(poly([_P(c, s, 62 + dx, 214), _P(c, s, 72 + dx, 196), _P(c, s, 82 + dx, 210),
                          _P(c, s, 92 + dx, 198), _P(c, s, 98 + dx, 216)]), fill("#f2c64a"))
        cv.drawLine(*_P(c, s, 58 + dx, 216), *_P(c, s, 102 + dx, 216), stroke(col_sh, 2.4 * s))
    # cloth folds
    for sd in (-1, 1):
        f = skia.Path()
        f.moveTo(*_P(c, s, sd * 96 + dx, 170))
        f.quadTo(*_P(c, s, sd * 86 + dx, 260), *_P(c, s, sd * 100 + dx, 340))
        cv.drawPath(f, stroke(col_sh, 2 * s, a=0.45))
    cv.restore()
    if coat:   # a red wool scarf
        sc = skia.Path()
        sc.moveTo(*_P(c, s, -50 + dx, 84 + by))
        sc.quadTo(*_P(c, s, dx, 120 + by), *_P(c, s, 50 + dx, 84 + by))
        cv.drawPath(sc, stroke(P["scarf"], 30 * s))
        cv.drawPath(rrect(*_P(c, s, 14 + dx, 96), 30 * s, 150 * s, 8 * s), fill(P["scarf"]))
        for k in range(5):
            cv.drawLine(*_P(c, s, 16 + dx, 110 + 26 * k), *_P(c, s, 42 + dx, 110 + 26 * k), stroke(P["scarf_sh"], 2 * s))


def _ellie_torso(cv, c, s, P, dx, by, outfit="cardigan"):
    PP._torso(cv, c, s, P, "rose", 1.0, dx, by)
    _pearls(cv, c, s, dx, by)
    _brooch(cv, c, s, dx)
    if outfit == "coat":   # winter: a knitted scarf over the cardigan
        sc = skia.Path()
        sc.moveTo(*_P(c, s, -52 + dx, 86 + by))
        sc.quadTo(*_P(c, s, dx, 124 + by), *_P(c, s, 52 + dx, 86 + by))
        cv.drawPath(sc, stroke("#d9d2c4", 30 * s))
        cv.drawPath(rrect(*_P(c, s, -44 + dx, 98), 28 * s, 140 * s, 8 * s), fill("#d9d2c4"))
        for k in range(5):
            cv.drawLine(*_P(c, s, -42 + dx, 112 + 24 * k), *_P(c, s, -18 + dx, 112 + 24 * k), stroke("#b9b1a2", 2 * s))


def _legs(cv, c, s, P, who, pose, dx, k=0.0):
    """pose: 'stand' | 'sit' (front view).  Henry: trousers and black shoes;
    Ellie: a skirt to below the knee, stockings, low heels."""
    if pose == "stand":
        lift = math.sin(k * math.pi) if k else 0.0
        for sd in (-1, 1):
            leg = poly([_P(c, s, sd * 8 + dx, 430), _P(c, s, sd * 108 + dx, 430), _P(c, s, sd * 74 + dx, 1020),
                        _P(c, s, sd * 18 + dx, 1020)])
            cv.drawPath(leg, fill(P["trousers"], shader=lin(_P(c, s, sd * 100 + dx, 0), _P(c, s, sd * 10 + dx, 0),
                                                            [P["trousers_sh"], P["trousers"]])))
            cv.drawLine(*_P(c, s, sd * 50 + dx, 470), *_P(c, s, sd * 46 + dx, 1010), stroke(P["trousers_sh"], 2 * s, a=0.6))
            sh = skia.Path()
            sh.addOval(skia.Rect.MakeLTRB(*_P(c, s, sd * 14 + dx - 30, 1010 - 6 * lift), *_P(c, s, sd * 80 + dx + 12, 1056)))
            cv.drawPath(sh, fill(P["shoe"]))
            cv.drawPath(ellipse(*_P(c, s, sd * 46 + dx, 1022), 16 * s, 5 * s), fill(P["shoe_hi"], 0.6))
        return
    # seated, straight on: thighs toward us, knees, shins down to the floor
    if who == "ellie":
        for sd in (-1, 1):
            shin = poly([_P(c, s, sd * 6 + dx, 600), _P(c, s, sd * 56 + dx, 600), _P(c, s, sd * 46 + dx, 870),
                         _P(c, s, sd * 14 + dx, 870)])
            cv.drawPath(shin, fill(P["legs"], shader=lin(_P(c, s, sd * 56 + dx, 0), _P(c, s, sd * 6 + dx, 0),
                                                         [P["legs_sh"], P["legs"]])))
            sh = skia.Path()
            sh.addOval(skia.Rect.MakeLTRB(*_P(c, s, sd * 4 + dx - 8, 860), *_P(c, s, sd * 58 + dx + 8, 900)))
            cv.drawPath(sh, fill(P["shoe"]))
            cv.drawPath(ellipse(*_P(c, s, sd * 30 + dx, 868), 12 * s, 4 * s), fill(P["shoe_hi"], 0.7))
        sk = spline([_P(c, s, px + dx, py) for px, py in [(-122, 420), (-150, 560), (-140, 650), (-60, 668),
                                                          (0, 660), (60, 668), (140, 650), (150, 560), (122, 420)]])
        cv.drawPath(sk, fill(P["skirt"], shader=lin(_P(c, s, 0, 420), _P(c, s, 0, 668),
                                                    [P["skirt_sh"], P["skirt"], P["skirt_hi"]])))
        for k2 in range(5):
            x = -100 + 50 * k2
            f = skia.Path()
            f.moveTo(*_P(c, s, x * 0.8 + dx, 560))
            f.quadTo(*_P(c, s, x + dx, 610), *_P(c, s, x * 1.05 + dx, 660))
            cv.drawPath(f, stroke(P["skirt_sh"], 2 * s, a=0.5))
        return
    for sd in (-1, 1):
        shin = poly([_P(c, s, sd * 22 + dx, 590), _P(c, s, sd * 104 + dx, 590), _P(c, s, sd * 92 + dx, 880),
                     _P(c, s, sd * 36 + dx, 880)])
        cv.drawPath(shin, fill(P["trousers"], shader=lin(_P(c, s, sd * 104 + dx, 0), _P(c, s, sd * 22 + dx, 0),
                                                         [P["trousers_sh"], P["trousers"]])))
        sh = skia.Path()
        sh.addOval(skia.Rect.MakeLTRB(*_P(c, s, sd * 30 + dx - 10, 866), *_P(c, s, sd * 100 + dx + 10, 908)))
        cv.drawPath(sh, fill(P["shoe"]))
        cv.drawPath(ellipse(*_P(c, s, sd * 64 + dx, 874), 16 * s, 4 * s), fill(P["shoe_hi"], 0.7))
    lap = spline([_P(c, s, px + dx, py) for px, py in [(-128, 430), (-132, 520), (-118, 600), (-60, 612), (0, 596),
                                                       (60, 612), (118, 600), (132, 520), (128, 430)]])
    cv.drawPath(lap, fill(P["trousers"], shader=lin(_P(c, s, 0, 430), _P(c, s, 0, 610),
                                                    [P["trousers_sh"], P["trousers"], shade(P["trousers"], 1.12)])))
    cv.drawLine(*_P(c, s, dx, 470), *_P(c, s, dx, 596), stroke(P["trousers_sh"], 2.2 * s, a=0.7))
    for sd in (-1, 1):   # knee highlights
        cv.drawPath(ellipse(*_P(c, s, sd * 64 + dx, 588), 30 * s, 10 * s), fill(shade(P["trousers"], 1.25), 0.4,
                                                                               blur=4 * s))


# ----------------------------------------------------------------- arms
def _arms_fd(cv, c, s, P, st, who, dx, by):
    """arms: 'none' | 'lap' | 'offer' | 'side' | 'behind' | 'tie' | 'smell' |
    'take' | 'pat' | 'chest' | 'wipe'.  side = +1/-1 (which way he offers),
    k = pose progress, holding = callable(cv, x, y, rot) drawn at the hand."""
    arms = st.get("arms", "lap")
    k = clamp(st.get("k", 1.0))
    t = st.get("t", 0.0)
    suit = who == "henry" and st.get("outfit", "suit") in ("suit", "coat")
    if who == "henry":
        if st.get("outfit", "suit") == "coat":
            sleeve, sleeve_sh = P["coat"], P["coat_sh"]
        elif suit:
            sleeve, sleeve_sh = P["suit"], P["suit_sh"]
        else:
            sleeve, sleeve_sh = P["cloth"], P["cloth_sh"]
        cuff = P["shirt"] if suit else P["cloth_sh"]
    else:
        sleeve, sleeve_sh, cuff = P["cloth"], P["cloth_sh"], P["cloth_sh"]
    ring = True
    sw = 1.0 if who == "ellie" else 1.12
    L = (-100 * sw + dx, 150 + by)
    R = (100 * sw + dx, 150 + by)
    hold = st.get("holding")
    side = st.get("side", 1)
    arm = PP._arm

    def held(pt, rot):
        if hold:
            hold(cv, *_P(c, s, *pt), rot, s)

    if arms == "none":
        return
    if arms == "lap":
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 134 + dx, 380), (sd * 62 + dx, 488), P, sleeve, sleeve_sh, cuff, 1.0,
                hand_rot=sd * -100, open_k=0.08, ring=ring and sd < 0, flip=sd > 0)
        held((dx - 20, 476), -84)
        return
    if arms == "side":       # standing, arms down; the right hand may hold the rose
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 138 + dx, 320), (sd * 132 + dx, 470), P, sleeve, sleeve_sh, cuff, 1.0,
                hand_rot=180 + sd * 6, open_k=0.2, ring=ring and sd < 0, flip=sd > 0)
        held((side * 132 + dx, 500), 180 - side * 10)
        return
    if arms == "behind":     # standing, hands clasped behind his back (the rose hidden)
        for sd, shp in ((-1, L), (1, R)):
            p = skia.Path()
            p.moveTo(*_P(c, s, *shp))
            p.lineTo(*_P(c, s, sd * 146 + dx, 330))
            p.lineTo(*_P(c, s, sd * 70 + dx, 440))
            cv.drawPath(p, stroke(sleeve_sh, 52 * s, cap="round"))
            cv.drawPath(p, stroke(sleeve, 44 * s, cap="round"))
        return
    if arms == "tie":        # both hands at the knot
        wig = math.sin(t * 9) * 3
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 156 + dx, 290), (sd * 30 + dx + wig * sd, 150 - wig * sd), P, sleeve, sleeve_sh,
                cuff, 1.0, hand_rot=-sd * 24, open_k=0.1, ring=ring and sd < 0, flip=sd > 0)
        return
    if arms == "offer":      # one arm out toward `side`, the rose up; the other on the lap / at his side
        u = smooth(k)
        sd = side
        el = (sd * lerp(130, 150, u) + dx, lerp(380, 300, u))
        hd = (sd * lerp(60, 210, u) + dx, lerp(470, 200, u))
        o = -sd
        if st.get("seated", True):
            arm(cv, c, s, L if o < 0 else R, (o * 132 + dx, 380), (o * 34 + dx, 486), P, sleeve, sleeve_sh, cuff, 1.0,
                hand_rot=o * -70, open_k=0.25, ring=o < 0, flip=o > 0)
        else:
            arm(cv, c, s, L if o < 0 else R, (o * 138 + dx, 320), (o * 132 + dx, 470), P, sleeve, sleeve_sh, cuff,
                1.0, hand_rot=180, open_k=0.2, ring=o < 0, flip=o > 0)
        arm(cv, c, s, R if sd > 0 else L, el, hd, P, sleeve, sleeve_sh, cuff, 1.0, hand_rot=sd * lerp(-60, 10, u),
            open_k=0.15, ring=sd < 0, flip=sd > 0)
        held((hd[0] + sd * 4, hd[1] - 30), lerp(sd * -30, sd * 8, u))
        return
    if arms == "take":       # her hand reaching to the side, open, then closing on the stem
        u = smooth(k)
        sd = side
        arm(cv, c, s, L if sd > 0 else R, (-sd * 132 + dx, 380), (-sd * 34 + dx, 486), P, sleeve, sleeve_sh, cuff, 1.0,
            hand_rot=-sd * -70, open_k=0.25, ring=sd > 0, flip=sd < 0)
        hd = (sd * lerp(40, 190, u) + dx, lerp(470, 260, u))
        arm(cv, c, s, R if sd > 0 else L, (sd * 145 + dx, lerp(380, 320, u)), hd, P, sleeve, sleeve_sh, cuff, 1.0,
            hand_rot=sd * lerp(-60, 0, u), open_k=lerp(0.25, 0.8, u), ring=sd < 0, flip=sd > 0)
        held((hd[0], hd[1] - 30), sd * 6)
        return
    if arms == "smell":      # the rose held up under her nose with both hands (use a short-stemmed holder)
        u = smooth(k)
        hy = lerp(480, 200, u)
        hx = lerp(0, 34, u) + dx
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 126 + dx, lerp(380, 330, u)), (hx + sd * 16, hy + sd * 14), P, sleeve, sleeve_sh,
                cuff, 1.0, hand_rot=sd * lerp(-70, -30, u), open_k=0.1, ring=ring and sd < 0, flip=sd > 0)
        held((hx, hy - 10), lerp(-80, 6, u))
        return
    if arms == "chest":      # the rose held against her chest
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 128 + dx, 330), (sd * 26 + dx, 250), P, sleeve, sleeve_sh, cuff, 1.0,
                hand_rot=sd * -50, open_k=0.15, ring=ring and sd < 0, flip=sd > 0)
        held((dx, 236), -14)
        return
    if arms == "pat":        # her hand pats the bench beside her
        sd = side
        pat = abs(math.sin(t * 7)) * 14 * (1 - k)
        arm(cv, c, s, L if sd > 0 else R, (-sd * 132 + dx, 380), (-sd * 34 + dx, 486), P, sleeve, sleeve_sh, cuff, 1.0,
            hand_rot=-sd * -70, open_k=0.25, ring=sd > 0, flip=sd < 0)
        arm(cv, c, s, R if sd > 0 else L, (sd * 160 + dx, 400), (sd * 236 + dx, 520 - pat), P, sleeve, sleeve_sh, cuff,
            1.0, hand_rot=sd * 100, open_k=0.6, ring=sd < 0, flip=sd > 0)
        return
    if arms == "wipe":       # a hand at the eye
        arm(cv, c, s, L, (-132 + dx, 380), (-34 + dx, 486), P, sleeve, sleeve_sh, cuff, 1.0, hand_rot=70, open_k=0.25,
            ring=True)
        arm(cv, c, s, R, (128 + dx, 300), (40 + dx, 40), P, sleeve, sleeve_sh, cuff, 1.0, hand_rot=-30, open_k=0.1,
            flip=True)
        return


def figure(cv, x, y, s, st):
    """Henry or Ellie, face centre at (x, y), s px per unit.
    st: who ('henry'|'ellie'), pose ('stand'|'sit'|'bust'), arms (see _arms_fd),
    outfit ('suit'|'coat'|'home' for Henry; 'cardigan'|'coat' for Ellie),
    holding callable(cv, x, y, rot), hat (winter), plus face keys (turn, look,
    lookv, smile, mouth, brow, brow_up, tear, blush, blink, eyes_closed)."""
    who = st.get("who", "ellie")
    P = palette_for(who, st)
    female = who == "ellie"
    t = st.get("t", 0.0)
    c = (x, y)
    st = dict(st)
    st.setdefault("blink", blink_curve(t, 4.3 if female else 1.9))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    pose = st.get("pose", "sit")
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 4.2) * 1.4 + st.get("lean", 0.0) * 4
    outfit = st.get("outfit", "cardigan" if female else "suit")
    arms = st.get("arms", "lap")
    if arms == "behind":
        _arms_fd(cv, c, s, P, st, who, dx, by)
    if female:
        _curls_back(cv, c, s, P, st)
    if pose in ("stand", "sit"):
        _legs(cv, c, s, P, who, pose, dx * 0.3)
    # neck
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
    for k in range(3):
        cv.drawLine(*_P(c, s, -10 + dx * 0.6, 64 + k * 9), *_P(c, s, 10 + dx * 0.6, 66 + k * 9),
                    stroke(P["skin_dk"], 1.2 * s, a=0.35))
    if female:
        _ellie_torso(cv, c, s, P, dx, by, outfit)
    elif outfit == "home":
        PP._torso(cv, c, s, P, "tom", 1.0, dx, by)
    else:
        _suit_torso(cv, c, s, P, dx, by, outfit, standing=pose == "stand")
    C.head(cv, c, s, P, st, female=female)
    PP._wrinkles(cv, c, s, P, st, female)
    if female:
        _curls_front(cv, c, s, P, st)
    else:
        PP._hair_m(cv, c, s, P, st, 1.0)
        _bushy_brows(cv, c, s, P, st)
        _moustache(cv, c, s, P, st)
    if st.get("hat"):
        _hat(cv, c, s, st, female)
    if st.get("tear", 0.0) > 0.4:
        _tear_track(cv, c, s, st)
    if st.get("drop") is not None:          # a single tear running down his cheek (0..1)
        k = clamp(st["drop"])
        dx2 = st.get("turn", 0.0) * 13
        x2, y2 = _P(c, s, -26 + dx2, 14 + 46 * ease_io(k))
        cv.drawPath(ellipse(x2, y2, 3.2 * s, 4.4 * s), fill("#e8f6ff", 0.85 * (1 - 0.6 * k)))
        cv.drawCircle(x2 - 1 * s, y2 - 1.5 * s, 1.2 * s, fill("#ffffff", 0.9 * (1 - 0.6 * k)))
    if arms != "behind":
        _arms_fd(cv, c, s, P, st, who, dx, by)


def _tear_track(cv, c, s, st):
    """a wet line down the cheek once a tear has fallen"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    k = clamp((st["tear"] - 0.4) / 0.6)
    for sd in (-1, 1):
        x = sd * 24 + dx
        p = skia.Path()
        p.moveTo(*_P(c, s, x, 16))
        p.quadTo(*_P(c, s, x + sd * 3, 28 + 10 * k), *_P(c, s, x + sd * 1, 22 + 26 * k))
        cv.drawPath(p, stroke("#dff0ff", 2.2 * s, a=0.55 * k))


def _hat(cv, c, s, st, female):
    turn = st.get("turn", 0.0)
    dx = turn * 10
    if female:   # a knitted bobble hat
        cv.drawPath(ellipse(*_P(c, s, dx, -66), 70 * s, 46 * s), fill("#c9566a"))
        cv.drawPath(rrect(*_P(c, s, -70 + dx, -58), 140 * s, 26 * s, 12 * s), fill("#a8455a"))
        for k in range(8):
            cv.drawLine(*_P(c, s, -60 + 17 * k + dx, -58), *_P(c, s, -60 + 17 * k + dx, -34),
                        stroke("#8c3a4c", 1.6 * s))
        cv.drawCircle(*_P(c, s, dx, -116), 18 * s, fill("#f2ece2"))
    else:        # a flat cap
        cap = skia.Path()
        cap.moveTo(*_P(c, s, -58 + dx, -50))
        cap.cubicTo(*_P(c, s, -60 + dx, -104), *_P(c, s, 50 + dx, -110), *_P(c, s, 62 + dx, -56))
        cap.close()
        cv.drawPath(cap, fill("#6b5b4a"))
        cv.drawPath(ellipse(*_P(c, s, 8 + dx, -50), 66 * s, 12 * s), fill("#54473a"))
        for k in range(6):
            cv.drawLine(*_P(c, s, -50 + 20 * k + dx, -92 + abs(k - 2.5) * 6), *_P(c, s, -44 + 20 * k + dx, -56),
                        stroke("#5a4c3e", 1.4 * s, a=0.6))


# ----------------------------------------------------------------- from behind
def back_figure(cv, x, y, s, st):
    """Henry or Ellie seen from behind, head centre at (x, y).
    st: who, pose ('sit' = torso only, the bench hides the rest; 'walk'),
    walk (phase, s), tilt (deg, the head leaning), holding (the rose, in the
    right hand), outfit."""
    who = st.get("who", "ellie")
    P = palette_for(who, st)
    c = (x, y)
    t = st.get("t", 0.0)
    pose = st.get("pose", "sit")
    tilt = st.get("tilt", 0.0)
    ph = st.get("phase", 0.0)
    female = who == "ellie"
    outfit = st.get("outfit", "cardigan" if female else "suit")
    if female:
        col, col_sh = P["cloth"], P["cloth_sh"]
    elif outfit == "coat":
        col, col_sh = P["coat"], P["coat_sh"]
    elif outfit == "home":
        col, col_sh = P["cloth"], P["cloth_sh"]
    else:
        col, col_sh = P["suit"], P["suit_sh"]
    sw = 1.0 if female else 1.12
    bob = abs(math.sin(ph * math.pi)) * 8 if pose == "walk" else math.sin(t * 2 * math.pi / 4.2) * 1.2
    if pose == "walk":
        # legs: the far leg forward/back in turn, a heel lifting
        for sd in (-1, 1):
            sw_k = math.sin(ph * math.pi + (0 if sd < 0 else math.pi))
            top = _P(c, s, sd * 52, 440 + bob)
            foot = _P(c, s, sd * 48 + sw_k * 6, 1010 - 30 * max(0, sw_k) + bob * 0.3)
            cv.drawLine(*top, *foot, stroke(P["trousers"] if not female else P["skirt"], 92 * s, cap="round"))
            cv.drawPath(ellipse(foot[0], foot[1] + 28 * s, 38 * s, 22 * s), fill(P["shoe"]))
            if sw_k > 0.2:
                cv.drawPath(ellipse(foot[0], foot[1] + 34 * s, 32 * s, 10 * s), fill("#5a4e44"))
    # the body from behind
    bot = 470 if pose == "walk" else 440
    pts = [(-30, 86 + bob), (-90 * sw, 104 + bob), (-124 * sw, 160 + bob), (-126 * sw, bot), (126 * sw, bot),
           (124 * sw, 160 + bob), (90 * sw, 104 + bob), (30, 86 + bob)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 90), _P(c, s, 0, bot), [shade(col, 1.12), col, col_sh])))
    if not female and outfit == "suit":
        cv.drawLine(*_P(c, s, 0, 260 + bob), *_P(c, s, 0, bot), stroke(col_sh, 3 * s))    # the jacket's back vent
        cv.drawPath(rrect(*_P(c, s, -40, 80 + bob), 80 * s, 22 * s, 8 * s), fill(P["shirt"]))  # collar
    if female:
        for k in range(10):
            xx = -110 + 24 * k
            cv.drawLine(*_P(c, s, xx, 150 + bob), *_P(c, s, xx * 1.04, bot - 8), stroke(col_sh, 1.1 * s, a=0.25))
    # arms
    swing = math.sin(ph * math.pi) * 22 if pose == "walk" else 0.0
    for sd in (-1, 1):
        a = _P(c, s, sd * 112 * sw, 150 + bob)
        if pose == "walk":
            b = _P(c, s, sd * 132 * sw + sd * swing * 0.2, 470 + bob - sd * swing)
        else:
            b = _P(c, s, sd * 128 * sw, 400)
        cv.drawLine(*a, *b, stroke(col_sh, 52 * s, cap="round"))
        cv.drawLine(*a, *b, stroke(col, 44 * s, cap="round"))
        if pose == "walk":
            cv.drawCircle(b[0], b[1] + 24 * s, 22 * s, fill(P["skin_sh"]))
            if sd > 0 and st.get("holding"):
                st["holding"](cv, b[0], b[1] + 34 * s, 180 - swing * 0.6, s)
    # neck and the back of the head
    with Xf(cv, *_P(c, s, 0, 60), rot=tilt):
        hc = (0, -60 * s)
        cv.drawPath(rrect(-16 * s, 0, 32 * s, 40 * s, 10 * s), fill(P["skin_sh"]))
        for sd in (-1, 1):
            cv.drawPath(ellipse(sd * 51 * s, hc[1] + 2 * s, 10 * s, 17 * s), fill(P["skin_sh"]))
        if female:
            cv.drawPath(ellipse(0, hc[1] - 18 * s, 70 * s, 72 * s), fill(P["hair_sh"]))
            for i in range(16):
                a = math.radians(360 * i / 16)
                rr = 48 + 8 * hash01(i, 3)
                cx, cy = rr * math.cos(a), -18 + rr * math.sin(a) * 1.05
                _curl(cv, (cx * s, hc[1] + cy * s), 20 * s, P, s, i)
            for i in range(7):
                _curl(cv, ((-36 + 12 * i) * s, hc[1] + (-26 + 12 * math.sin(i * 1.7)) * s), 18 * s, P, s, i + 2)
            for i in range(4):
                _curl(cv, ((-18 + 12 * i) * s, hc[1] + (-56 + 6 * math.sin(i)) * s), 16 * s, P, s, i + 5)
        else:
            cv.drawPath(ellipse(0, hc[1], 54 * s, 66 * s), fill(P["skin"]))
            hair = skia.Path()
            hair.moveTo(-50 * s, hc[1] - 30 * s)
            hair.cubicTo(-62 * s, hc[1] + 30 * s, -40 * s, hc[1] + 62 * s, 0, hc[1] + 64 * s)
            hair.cubicTo(40 * s, hc[1] + 62 * s, 62 * s, hc[1] + 30 * s, 50 * s, hc[1] - 30 * s)
            hair.cubicTo(36 * s, hc[1] - 62 * s, -36 * s, hc[1] - 62 * s, -50 * s, hc[1] - 30 * s)
            cv.drawPath(hair, fill(P["hair"], shader=lin((0, hc[1] - 60 * s), (0, hc[1] + 64 * s),
                                                          [P["hair_hi"], P["hair"], P["hair_sh"]])))
            cv.drawPath(ellipse(0, hc[1] - 34 * s, 26 * s, 20 * s), fill(P["skin"], 0.85, blur=6 * s))
            for k in range(9):
                xx = (-44 + 11 * k) * s
                p2 = skia.Path()
                p2.moveTo(xx * 0.7, hc[1] - 20 * s)
                p2.quadTo(xx, hc[1] + 20 * s, xx * 0.8, hc[1] + 56 * s)
                cv.drawPath(p2, stroke(P["hair_sh"], 1.2 * s, a=0.45))
            if st.get("hat"):
                cv.drawPath(ellipse(0, hc[1] - 40 * s, 60 * s, 40 * s), fill("#6b5b4a"))


# ================================================================= the rose
def rose(cv, x, y, s, rot=0.0, R=None, stem=1.0, bloom=1.0, leaves=True, droop=0.0, alpha=1.0):
    """A yellow rose.  (x, y) is where the stem is held; rot (deg, 0 = bloom up)."""
    R = R or YELLOW_ROSE
    with Xf(cv, x, y, rot=rot, s=s):
        if alpha < 1:
            cv.saveLayerAlpha(None, int(255 * alpha))
        L = 230 * stem
        st = skia.Path()
        st.moveTo(0, 70)
        st.cubicTo(4, 20, -6, -L * 0.5, 2 * (1 + droop * 6), -L)
        cv.drawPath(st, stroke(R["stem"], 7))
        for k in range(4):      # thorns
            yy = 40 - k * L * 0.25
            sd = 1 if k % 2 else -1
            cv.drawPath(poly([(sd * 2, yy), (sd * 11, yy - 8), (sd * 2, yy - 10)]), fill(shade(R["stem"], 0.8)))
        if leaves:
            for yy, sd, sz in ((-L * 0.35, 1, 1.0), (-L * 0.6, -1, 0.85)):
                with Xf(cv, 1, yy, rot=sd * 55, s=sz):
                    lf = skia.Path()
                    lf.moveTo(0, 0)
                    lf.cubicTo(18, -10, 30, -38, 0, -66)
                    lf.cubicTo(-30, -38, -18, -10, 0, 0)
                    cv.drawPath(lf, fill(R["leaf"], shader=lin((0, 0), (0, -66), [R["leaf_sh"], R["leaf"]])))
                    cv.drawLine(0, -4, 0, -60, stroke(R["leaf_sh"], 1.6))
                    for j in range(4):
                        cv.drawLine(0, -14 - 12 * j, 9, -22 - 12 * j, stroke(R["leaf_sh"], 1.0))
                        cv.drawLine(0, -14 - 12 * j, -9, -22 - 12 * j, stroke(R["leaf_sh"], 1.0))
        with Xf(cv, 2 * (1 + droop * 6), -L, rot=droop * 40, s=bloom):
            # sepals
            for a in (-60, -20, 25, 65):
                with Xf(cv, 0, 4, rot=a + 180):
                    sp = skia.Path()
                    sp.moveTo(-5, 0)
                    sp.quadTo(0, 30, 2, 34)
                    sp.quadTo(6, 18, 5, 0)
                    cv.drawPath(sp, fill(R["leaf"]))
            cv.drawPath(ellipse(0, 6, 12, 9), fill(R["leaf_sh"]))
            # back petals
            cv.drawPath(ellipse(0, -30, 40, 30), fill(R["petal_sh"]))
            for sd in (-1, 1):
                op = skia.Path()
                op.moveTo(sd * 6, 2)
                op.cubicTo(sd * 40, 0, sd * 54, -26, sd * 46, -44)
                op.cubicTo(sd * 40, -50, sd * 26, -46, sd * 14, -40)
                op.close()
                cv.drawPath(op, fill(R["petal"], shader=lin((sd * 6, 0), (sd * 46, -44), [R["petal_sh"], R["petal"],
                                                                                         R["petal_hi"]])))
                cv.drawPath(op, stroke(R["petal_sh"], 1.2, a=0.7))
            # the inner bud: a spiral of edges
            cv.drawPath(ellipse(0, -40, 24, 16), fill(R["petal_sh"]))
            for k in range(3):
                sp = skia.Path()
                r = 20 - k * 6
                sp.addArc(skia.Rect.MakeXYWH(-r + k * 2, -44 - r * 0.6 + k, 2 * r, r * 1.2), 160 + 40 * k, 250)
                cv.drawPath(sp, stroke(R["petal_hi"], 2.2))
                cv.drawPath(sp, stroke(R["core"], 1.0, a=0.6))
            # front cup
            fc = skia.Path()
            fc.moveTo(-36, -26)
            fc.cubicTo(-38, -4, -16, 6, 0, 6)
            fc.cubicTo(16, 6, 38, -4, 36, -26)
            fc.cubicTo(24, -34, 12, -26, 0, -32)
            fc.cubicTo(-12, -26, -24, -34, -36, -26)
            fc.close()
            cv.drawPath(fc, fill(R["petal"], shader=lin((0, -34), (0, 6), [R["petal_hi"], R["petal"], R["petal_sh"]])))
            cv.drawPath(fc, stroke(R["petal_sh"], 1.2, a=0.6))
            for sd in (-1, 1):    # a curled petal edge
                ce = skia.Path()
                ce.moveTo(sd * 36, -26)
                ce.quadTo(sd * 30, -36, sd * 16, -30)
                cv.drawPath(ce, stroke(R["petal_hi"], 2.4))
            cv.drawPath(ellipse(-12, -18, 8, 5), fill("#ffffff", 0.35, blur=2))
        if alpha < 1:
            cv.restore()


def rose_holder(sz=0.85, **kw):
    """a callable for figure(holding=...): the rose at the hand, along rot,
    sized to the figure (sz x the figure's px per unit)"""
    def h(cv, x, y, rot, s=1.0):
        rose(cv, x, y, sz * s, rot=rot + kw.get("dr", 0.0), **{k: v for k, v in kw.items() if k != "dr"})
    return h


# ================================================================= the bench
IRON = "#26332e"
WOOD = "#8f6a47"


def bench(cv, x, floor, s, P=None, part="all", carve=True, snow=0.0, rose_on=None):
    """The park bench straight on, centre x, feet on `floor`, s px per figure
    unit.  part: 'back' (backrest and iron ends, drawn behind the people),
    'front' (the seat edge and legs, drawn over their laps), 'all'."""
    seat = floor - 340 * s
    hw = 600 * s
    wood = WOOD
    if part in ("back", "all"):
        # backrest slats
        for k in range(3):
            y0 = floor - (720 - 92 * k) * s
            r = skia.Rect.MakeLTRB(x - hw + 10 * s, y0, x + hw - 10 * s, y0 + 66 * s)
            cv.drawRect(r, fill(shade(wood, 1.04 - 0.05 * k), shader=lin((0, r.top()), (0, r.bottom()),
                                                                        [shade(wood, 1.12), shade(wood, 0.9)])))
            cv.drawLine(r.left(), r.bottom(), r.right(), r.bottom(), stroke(shade(wood, 0.6), 3 * s))
            for g in range(6):     # wood grain
                gx = x - hw + (90 + 190 * g + 40 * hash01(k, g)) * s
                cv.drawLine(gx, y0 + 18 * s, gx + 120 * s, y0 + (22 + 8 * hash01(g, k)) * s,
                            stroke(shade(wood, 0.78), 1.4 * s, a=0.5))
            if snow > 0:
                cv.drawRect(skia.Rect.MakeLTRB(r.left(), y0 - 10 * s, r.right(), y0 + 6 * s), fill("#f4f7fb", snow))
        if carve:   # carved into the top slat, by his right shoulder: H + E 1971
            cx, cy = x + 330 * s, floor - 686 * s
            PP._text(cv, "H + E", cx, cy + 6 * s, _HAND, 46 * s, shade(wood, 0.5), a=0.9)
            PP._text(cv, "1971", cx + 110 * s, cy + 6 * s, _HAND, 30 * s, shade(wood, 0.55), a=0.85)
            hp = skia.Path()     # a little heart
            hx, hy = cx - 92 * s, cy - 6 * s
            hp.moveTo(hx, hy + 10 * s)
            hp.cubicTo(hx - 16 * s, hy - 2 * s, hx - 8 * s, hy - 16 * s, hx, hy - 6 * s)
            hp.cubicTo(hx + 8 * s, hy - 16 * s, hx + 16 * s, hy - 2 * s, hx, hy + 10 * s)
            cv.drawPath(hp, stroke(shade(wood, 0.5), 3 * s))
        # the iron ends: back legs, uprights and a scrolled armrest
        for sd in (-1, 1):
            ex = x + sd * hw
            cv.drawLine(ex, floor - 740 * s, ex, seat, stroke(IRON, 26 * s))
            arm = skia.Path()
            arm.moveTo(ex, floor - 560 * s)
            arm.cubicTo(ex + sd * 30 * s, floor - 600 * s, ex + sd * 100 * s, floor - 560 * s, ex + sd * 90 * s,
                        floor - 480 * s)
            arm.cubicTo(ex + sd * 84 * s, floor - 430 * s, ex + sd * 40 * s, floor - 430 * s, ex + sd * 46 * s,
                        floor - 470 * s)
            cv.drawPath(arm, stroke(IRON, 18 * s))
            cv.drawLine(ex + sd * 76 * s, floor - 450 * s, ex + sd * 60 * s, seat, stroke(IRON, 16 * s))
            sc = skia.Path()
            sc.addArc(skia.Rect.MakeXYWH(ex - 30 * s, floor - 700 * s, 60 * s, 60 * s), 0, 300)
            cv.drawPath(sc, stroke(IRON, 8 * s))
        # the seat's top surface (we look down on it a little)
        top = skia.Rect.MakeLTRB(x - hw, seat - 46 * s, x + hw, seat)
        cv.drawRect(top, fill(shade(wood, 1.08)))
        for k in range(3):
            cv.drawLine(x - hw, seat - (46 - 15 * k) * s, x + hw, seat - (46 - 15 * k) * s,
                        stroke(shade(wood, 0.7), 2 * s))
        if snow > 0:
            cv.drawRect(skia.Rect.MakeLTRB(x - hw, seat - 56 * s, x + hw, seat - 30 * s), fill("#f4f7fb", snow))
    if rose_on is not None:   # a rose lying on the seat between them
        rose(cv, x + rose_on * s, seat - 26 * s, 0.75 * s, rot=-96, leaves=True)
    if part in ("front", "all"):
        fr = skia.Rect.MakeLTRB(x - hw, seat, x + hw, seat + 34 * s)
        cv.drawRect(fr, fill(wood, shader=lin((0, fr.top()), (0, fr.bottom()), [shade(wood, 1.05), shade(wood, 0.75)])))
        cv.drawLine(fr.left(), fr.bottom(), fr.right(), fr.bottom(), stroke(shade(wood, 0.5), 3 * s))
        if snow > 0:
            cv.drawRect(skia.Rect.MakeLTRB(x - hw, seat - 6 * s, x + hw, seat + 10 * s), fill("#f4f7fb", snow))
        for sd in (-1, 1):
            ex = x + sd * hw
            leg = skia.Path()
            leg.moveTo(ex, seat)
            leg.cubicTo(ex + sd * 10 * s, seat + 120 * s, ex - sd * 30 * s, floor - 120 * s, ex + sd * 20 * s, floor)
            cv.drawPath(leg, stroke(IRON, 26 * s))
            cv.drawPath(ellipse(ex + sd * 22 * s, floor, 36 * s, 10 * s), fill(IRON))
            cv.drawLine(ex, seat + 20 * s, ex - sd * 90 * s, seat + 20 * s, stroke(IRON, 14 * s))
        cv.drawPath(ellipse(x, floor + 6 * s, hw * 1.1, 26 * s), fill("#000", 0.22, blur=14 * s))


import toon_cafe as CF  # noqa: E402
_HAND = CF.HIS        # Henry's handwriting (and the carving)


# ================================================================= the park, straight on
GY = 1720                   # the ground line under the bench (world px)
BX = 540                    # the bench's centre
FS = 0.5                    # figure units -> world px
HZ = 1040                   # the lake's far shore (in its own layer)
SEATED_FACE = GY - 900 * FS
STAND_FACE = GY - 1050 * FS
ELLIE_X = BX - 160 * 2 * FS        # her place on the left of the bench
HENRY_X = BX + 160 * 2 * FS        # his, on the right


def _far_shore(cv, P, t, season, y0, x0=-2600, x1=3600):
    far = P["far"]
    if season == "winter":
        far = mix(far, "#eef2f6", 0.5)
    hill = skia.Path()
    hill.moveTo(x0, y0 + 10)
    for i in range(0, 61):
        x = lerp(x0, x1, i / 60)
        yy = y0 - 60 - 70 * (0.5 + 0.5 * math.sin(x * 0.0021 + 1.3)) - 40 * math.sin(x * 0.0057)
        hill.lineTo(x, yy)
    hill.lineTo(x1, y0 + 10)
    hill.close()
    cv.drawPath(hill, fill(mix(far, P["sky_bot"], 0.45)))
    # a line of trees along the far bank, and a little white boathouse
    for i in range(70):
        x = x0 + (x1 - x0) * i / 70 + 30 * hash01(i, 7)
        r = 28 + 26 * hash01(i, 8)
        col = mix(far, P["sky_bot"], 0.18 + 0.15 * hash01(i, 9))
        cv.drawCircle(x, y0 - r * 0.6, r, fill(col))
        if season == "autumn" and hash01(i, 10) < 0.5:
            cv.drawCircle(x + 8, y0 - r * 0.8, r * 0.6, fill(mix("#c9763a", P["sky_bot"], 0.4)))
        if season == "winter":
            cv.drawCircle(x - 4, y0 - r * 1.1, r * 0.5, fill("#f3f6fa", 0.7))
    bx = 1480
    cv.drawRect(skia.Rect.MakeLTRB(bx, y0 - 46, bx + 70, y0 + 2), fill(mix("#f2eee6", P["sky_bot"], 0.3)))
    cv.drawPath(poly([(bx - 8, y0 - 46), (bx + 35, y0 - 74), (bx + 78, y0 - 46)]), fill(mix("#9a5a48", P["sky_bot"], 0.4)))


def _water(cv, P, t, y0, y1, x0=-2600, x1=3600, sun=None, chop=0.0, ducks=True, season="summer"):
    """the lake from its far shore (y0) to the near bank (y1)"""
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#000", shader=lin((0, y0), (0, y1),
                                                                            [P["water_top"], P["water_bot"]])))
    # the far trees reflected
    for i in range(50):
        x = x0 + (x1 - x0) * i / 50 + 30 * hash01(i, 7)
        r = 30 + 26 * hash01(i, 8)
        cv.drawPath(ellipse(x, y0 + r * 0.5, r, r * 0.6), fill(mix(P["far"], P["water_top"], 0.5), 0.35, blur=6))
    # sun glitter
    if sun:
        sx = sun[0]
        for i in range(70):
            yy = y0 + (y1 - y0) * (i / 70) ** 1.3
            w = (8 + 40 * (i / 70)) * (0.5 + hash01(i, int(t * 6) % 7))
            ox = (hash01(i, 3) - 0.5) * (30 + 160 * i / 70)
            a = 0.5 * hash01(i, int(t * 5 + i) % 9, 2)
            cv.drawLine(sx + ox - w, yy, sx + ox + w, yy, stroke(P["sun_col"], 2.5, a=a))
    # ripples
    n = int(60 + 120 * chop)
    for i in range(n):
        u = hash01(i, 11)
        yy = y0 + (y1 - y0) * u ** 1.2
        x = x0 + (x1 - x0) * hash01(i, 12) + math.sin(t * (0.4 + chop) + i) * 20
        w = 20 + 90 * u
        col = "#ffffff" if hash01(i, 13) < 0.6 else shade(P["water_bot"], 0.8)
        cv.drawLine(x - w, yy, x + w, yy, stroke(col, 1.6 + 1.6 * u, a=(0.16 + 0.2 * chop) * (0.4 + u)))
    if ducks and season != "winter":
        for i, (dx0, dy, sp) in enumerate(((300, 70, 9.0), (420, 92, 7.0), (-200, 150, -6.0))):
            x = dx0 + t * sp
            y = y0 + dy + math.sin(t * 1.3 + i) * 2
            duck(cv, x, y, 0.9 + 0.3 * (dy - 60) / 90, face=1 if sp > 0 else -1, t=t + i, P=P)


def duck(cv, x, y, s, face=1, t=0.0, P=None):
    with Xf(cv, x, y, sx=face * s, sy=s):
        # wake
        for k in range(3):
            cv.drawLine(-30 - 26 * k, 6 + 3 * k, -12 - 20 * k, 4, stroke("#ffffff", 1.6, a=0.35 - 0.1 * k))
        cv.drawPath(ellipse(0, 0, 26, 11), fill("#7a6450"))
        cv.drawPath(ellipse(-4, -4, 20, 7), fill("#9a8268"))
        bob = math.sin(t * 2.0) * 2
        cv.drawLine(14, -4, 18, -20 + bob, stroke("#2f6a4a", 9))
        cv.drawCircle(20, -24 + bob, 8, fill("#2f6a4a"))
        cv.drawPath(poly([(26, -24 + bob), (36, -21 + bob), (26, -19 + bob)]), fill("#e0a42a"))
        cv.drawCircle(22, -26 + bob, 1.5, fill("#111"))
        cv.drawLine(12, -9, 18, -11, stroke("#ffffff", 2.0, a=0.8))
        cv.drawPath(ellipse(0, 6, 28, 3), fill(P["water_bot"] if P else "#335", 0.5))


def _near_bank(cv, P, t, y0, season, x0=-2600, x1=3600, wind=0.0):
    g, gd = P["grass"], P["grass_dk"]
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 2000), fill(g))
    edge = skia.Path()
    edge.moveTo(x0, y0 + 6)
    for i in range(0, 121):
        x = lerp(x0, x1, i / 120)
        edge.lineTo(x, y0 - 6 * math.sin(i * 1.7) - 4 * hash01(i, 21))
    edge.lineTo(x1, y0 + 30)
    edge.lineTo(x0, y0 + 30)
    edge.close()
    cv.drawPath(edge, fill(gd))
    if season == "winter":
        return
    # reeds and bulrushes at the water's edge
    for i in range(90):
        x = x0 + (x1 - x0) * hash01(i, 22)
        h = 40 + 90 * hash01(i, 23)
        bend = (10 + 30 * wind) * math.sin(t * (1.0 + 2 * wind) + i * 0.7)
        p = skia.Path()
        p.moveTo(x, y0 + 4)
        p.quadTo(x + bend * 0.3, y0 - h * 0.5, x + bend, y0 - h)
        cv.drawPath(p, stroke(mix(gd, "#c9b46a", 0.35 if season == "autumn" else 0.1), 3))
        if hash01(i, 24) < 0.18:
            cv.drawPath(rrect(x + bend - 4, y0 - h - 6, 8, 26, 4), fill("#6a4a2e"))


def willow(cv, P, t, x, y_top, ground, season="summer", wind=0.0):
    """a weeping willow: a leaning trunk, a rounded crown and curtains of thin
    leafy strands that sway"""
    bark = shade(P["win_in"], 1.5)
    tr = skia.Path()
    tr.moveTo(x - 60, ground)
    tr.cubicTo(x - 40, ground - 320, x + 10, y_top + 420, x + 110, y_top + 170)
    tr.lineTo(x + 170, y_top + 200)
    tr.cubicTo(x + 70, y_top + 440, x + 50, ground - 320, x + 70, ground)
    tr.close()
    cv.drawPath(tr, fill(bark))
    for k in range(5):
        cv.drawLine(x - 30 + 20 * k, ground - 40, x + 10 + 26 * k, ground - 420, stroke(shade(bark, 0.75), 3, a=0.5))
    for a0, L0 in ((-30, 260), (20, 300), (60, 220)):      # main limbs into the crown
        cv.drawLine(x + 130, y_top + 190, x + 130 + L0 * math.sin(math.radians(a0)),
                    y_top + 190 - L0 * math.cos(math.radians(a0)) * 0.6, stroke(bark, 22))
    if season == "winter":
        lc, lc2, ld = "#8a7a6a", "#9a8a7a", "#6a5a4a"
    elif season == "autumn":
        lc, lc2, ld = "#d6a43a", "#eac25a", "#b0832a"
    elif season == "spring":
        lc, lc2, ld = "#a6cc68", "#c8e292", "#83a84e"
    else:
        lc, lc2, ld = "#6f9a46", "#8db85a", "#4e7634"
    cx, cy = x + 140, y_top + 40
    sway = (6 + 34 * wind) * math.sin(t * (0.7 + 1.4 * wind))
    if season != "winter":
        # the crown: overlapping leafy masses
        for i in range(26):
            a = hash01(i, 36)
            px = cx + (a - 0.5) * 820
            py = cy - 140 + 200 * hash01(i, 37) + 120 * abs(a - 0.5)
            r = 70 + 50 * hash01(i, 38)
            cv.drawCircle(px, py, r, fill(ld if i % 3 == 0 else (lc if i % 2 else lc2)))
    # the hanging strands
    for i in range(70):
        a = hash01(i, 31)
        sx = cx + (a - 0.5) * 860
        sy = cy - 60 + 160 * abs(a - 0.5) + 60 * hash01(i, 32)
        L = 420 + 620 * hash01(i, 33)
        bend = sway * (0.5 + hash01(i, 34)) + 40 * wind
        p = skia.Path()
        p.moveTo(sx, sy)
        p.cubicTo(sx + (a - 0.5) * 120, sy + L * 0.3, sx + bend * 0.4, sy + L * 0.7, sx + bend, sy + L)
        col = ld if i % 4 == 0 else (lc if i % 2 else lc2)
        cv.drawPath(p, stroke(col if season != "winter" else "#7a6a5a", 3.5 if season != "winter" else 2.2))
        if season == "winter":
            continue
        for j in range(14):          # little leaves along the strand
            u = (j + 0.5) / 14
            px = lerp(sx, sx + bend, u ** 1.4) + (a - 0.5) * 120 * math.sin(math.pi * u) * 0.5
            py = sy + L * u
            sd = 1 if j % 2 else -1
            with Xf(cv, px, py, rot=sd * 25 + bend * 0.2):
                lf = skia.Path()
                lf.moveTo(0, 0)
                lf.quadTo(sd * 7, 9, 0, 22)
                lf.quadTo(-sd * 3, 9, 0, 0)
                cv.drawPath(lf, fill(col))


def park_lamp(cv, P, x, ground, on=0.0, snow=0.0):
    cv.drawLine(x, ground, x, ground - 820, stroke("#232b2a", 18))
    cv.drawPath(rrect(x - 26, ground - 60, 52, 60, 8), fill("#232b2a"))
    for sd in (-1, 1):
        cv.drawLine(x, ground - 760, x + sd * 40, ground - 800, stroke("#232b2a", 6))
    lamp = poly([(x - 34, ground - 900), (x + 34, ground - 900), (x + 22, ground - 820), (x - 22, ground - 820)])
    cv.drawPath(lamp, fill(mix("#f6e0a8", "#5a5a58", 1 - on)))
    cv.drawPath(lamp, stroke("#232b2a", 5))
    cv.drawPath(poly([(x - 44, ground - 900), (x, ground - 940), (x + 44, ground - 900)]), fill("#232b2a"))
    if on > 0:
        cv.drawCircle(x, ground - 860, 130, fill("#ffd98a", 0.25 * on, blur=50))
    if snow > 0:
        cv.drawPath(ellipse(x, ground - 932, 40, 10), fill("#f4f7fb", snow))


def _path(cv, P, y0, x0=-2600, x1=3600, snow=0.0):
    """the gravel path in front of the bench"""
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 3000), fill(P["path"]))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 14), fill(shade(P["grass_dk"], 0.9)))
    for i in range(500):
        x = x0 + (x1 - x0) * hash01(i, 41)
        y = y0 + 20 + 700 * hash01(i, 42)
        cv.drawCircle(x, y, 1.5 + 3 * hash01(i, 43), fill(shade(P["path"], 0.75 + 0.3 * hash01(i, 44)), 0.6))
    if snow > 0:
        cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 3000), fill("#f2f5f9", 0.85 * snow))


def _flowers(cv, P, t, x0, x1, y, season, n=40, seed=0):
    if season == "winter":
        return
    cols = {"spring": ("#f4f0f6", "#f3c4d6", "#ffe07a"), "summer": ("#ffffff", "#f6d65a", "#e26a8a"),
            "autumn": ("#e8a13d", "#c9672a", "#f2d27a")}.get(season, ("#ffffff", "#f6d65a"))
    for i in range(n):
        x = x0 + (x1 - x0) * hash01(i, seed, 51)
        yy = y + 60 * hash01(i, seed, 52)
        h = 20 + 40 * hash01(i, 53)
        sw = 3 * math.sin(t * 1.2 + i)
        cv.drawLine(x, yy, x + sw, yy - h, stroke(P["grass_dk"], 2.5))
        col = cols[i % len(cols)]
        for k in range(5):
            a = k * 2 * math.pi / 5
            cv.drawCircle(x + sw + 6 * math.cos(a), yy - h + 6 * math.sin(a), 5, fill(col))
        cv.drawCircle(x + sw, yy - h, 3.5, fill("#e8b42a"))


def _people_front(cv, people, t, part):
    """people: list of figure states with x, face y (world) and scale"""
    for p in people:
        if p.get("layer", "sit") != part:
            continue
        st = dict(p)
        st.setdefault("t", t)
        figure(cv, p["x"], p["y"], p["s"], st)


def render_park(R, st, t):
    """The bench by the lake, straight on.
    st: tod (or blend), season, cam, people [figure states with x, y, s, layer:
    'sit'|'stand'], rose_on (x offset of a rose lying on the seat), wind,
    petals/leaves/snowfall, sun (screen-free: world (x, y, r) in the sky layer),
    chop, lamp_on, bg_blur (default from the zoom), rays (0..1, sun breaking
    through), extra_fg [fn(cv, t)]."""
    t = st.get("tw", t)
    from toon import dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "morning"))
    season = st.get("season", "summer")
    cam = st.get("cam") or WD.Camera(BX, 1300, 1.4)
    wind = st.get("wind", 0.0)
    snow = 1.0 if season == "winter" else 0.0
    sun = st.get("sun", (760, 640, 46) if st.get("tod", "morning") not in ("grey", "night") else None)
    amb = st.get("amb", P["amb"])
    # ---- background: sky, far shore, lake, bank, willow, lamp
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.12):
        PP.sky(cv, P, t, rect=(-3000, -300, 4000, 1500), sun=(sun[0], sun[1], sun[2], P["sun_col"]) if sun else None,
               clouds=st.get("clouds", 0.55 if st.get("tod") != "grey" else 1.0), seed=3)
        if st.get("tod") == "grey" or (isinstance(st.get("tod"), tuple) and st["tod"][0] == "grey"):
            for i in range(14):   # a low, heavy sky
                x = -1400 + 300 * i + 20 * t
                cv.drawPath(ellipse(x % 3600 - 1200, 300 + 140 * hash01(i, 5), 420, 120),
                            fill(shade(P["sky_top"], 0.9), 0.5, blur=30))
    with cam.layer(cv, 0.35):
        _far_shore(cv, P, t, season, HZ)
    with cam.layer(cv, 0.5):
        wy0 = HZ + 0.0
        _water(cv, P, t, wy0, wy0 + 700, sun=(sun[0], 0) if sun else None, chop=st.get("chop", 0.3 * wind),
               ducks=st.get("ducks", True), season=season)
    with cam.layer(cv, 0.75):
        with lit(cv, amb):
            _near_bank(cv, P, t, 1420, season, wind=wind)
            _flowers(cv, P, t, -800, 2000, 1440, season, n=50, seed=2)
    with cam.layer(cv, 0.86):
        with lit(cv, amb, P["key"], P["key_k"] * 0.6, cam.to_screen(0.86, 900, 700), 1600):
            if st.get("willow", True):
                willow(cv, P, t, -330, 120, GY + 40, season=season, wind=wind)
            if st.get("lamp", True):
                park_lamp(cv, P, 1080, GY - 60, on=st.get("lamp_on", 0.0), snow=snow)
    bgb = st.get("bg_blur", max(0.0, (cam.zoom - 1.25) * 3.2))
    img = dof(to_bgr_float(s1), bgb, bokeh=0.35, thr=0.92)
    # ---- the near plane: path, bench, people
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    people = st.get("people", [])
    with cam.layer(cv, 1.0):
        with lit(cv, amb, P["key"], P["key_k"], cam.to_screen(1.0, *st.get("key_at", (900, 900))), 1500 * cam.zoom):
            cv.drawRect(skia.Rect.MakeLTRB(-2600, 1440, 3600, GY - 30), fill(P["grass"]))
            if snow:
                cv.drawRect(skia.Rect.MakeLTRB(-2600, 1440, 3600, GY - 30), fill("#eef2f7", 0.92))
            _path(cv, P, GY - 40, snow=snow)
            bench(cv, BX, GY, FS, P, part="back", snow=snow * 0.9)
            _people_front(cv, people, t, "sit")
            bench(cv, BX, GY, FS, P, part="front", snow=snow * 0.9, rose_on=st.get("rose_on"))
            _people_front(cv, people, t, "stand")
            for fn in st.get("extra_fg", []):
                fn(cv, t)
    img = over_premul(img, to_bgra_float(s2))
    img = _overlays(img, st, t, cam)
    return PP.finish(img, st)


def _overlays(img, st, t, cam):
    from toon import over_premul
    for kind in ("snowfall", "leaves", "petals"):
        a = st.get(kind, 0.0)
        if a > 0:
            s3 = new_surface()
            c3 = s3.getCanvas()
            c3.clear(skia.Color4f(0, 0, 0, 0))
            if kind == "snowfall":
                PP.draw_snow(c3, t, a)
            elif kind == "leaves":
                PP.draw_leaves(c3, t, a)
            else:
                draw_petals(c3, t, a, wind=st.get("wind", 0.0))
            img = over_premul(img, to_bgra_float(s3))
    r = st.get("rays", 0.0)
    if r > 0:     # sunlight breaking through: warm shafts from the top right
        s4 = new_surface()
        c4 = s4.getCanvas()
        c4.clear(skia.Color4f(0, 0, 0, 0))
        for i in range(6):
            a0 = math.radians(112 + 9 * i + 2 * math.sin(t * 0.5 + i))
            ox, oy = W + 120, -200
            L = 2600
            p = poly([(ox, oy), (ox + L * math.cos(a0 - 0.035), oy + L * math.sin(a0 - 0.035)),
                      (ox + L * math.cos(a0 + 0.035), oy + L * math.sin(a0 + 0.035))])
            c4.drawPath(p, fill("#ffe2a0", 0.09 * r * (0.6 + 0.4 * hash01(i, 3)), blur=30))
        c4.drawCircle(W + 40, -100, 700, fill("#fff0c0", 0.18 * r, blur=200))
        img = img + to_bgra_float(s4)[..., :3]
    return img


def draw_petals(cv, t, amount, seed=0, n=40, wind=0.0):
    for i in range(int(n * amount)):
        fall = 90 + 60 * hash01(i, seed, 1)
        x = (W * hash01(i, seed, 2) + t * (40 + 120 * wind) + 60 * math.sin(t * 0.8 + i)) % (W + 200) - 100
        y = (H * hash01(i, seed, 3) + t * fall) % (H + 100) - 50
        with Xf(cv, x, y, rot=(t * 90 + i * 40) % 360):
            cv.drawPath(ellipse(0, 0, 9, 5), fill("#f7d3de", 0.95))
            cv.drawPath(ellipse(-2, -1, 4, 2), fill("#ffffff", 0.6))


# ================================================================= the lake, from behind the bench
def bench_back(cv, x, floor, s, part="back", snow=0.0):
    """the bench from behind: part 'seat' (drawn under the people) or 'back'
    (the backrest over their lower backs)"""
    hw = 600 * s
    seat = floor - 340 * s
    if part == "seat":
        cv.drawRect(skia.Rect.MakeLTRB(x - hw, seat - 30 * s, x + hw, seat + 10 * s), fill(shade(WOOD, 0.8)))
        for sd in (-1, 1):
            cv.drawLine(x + sd * hw, seat, x + sd * (hw - 30 * s), floor, stroke(IRON, 24 * s))
        cv.drawPath(ellipse(x, floor + 6 * s, hw * 1.1, 26 * s), fill("#000", 0.2, blur=14 * s))
        return
    for k in range(3):
        y0 = floor - (720 - 92 * k) * s
        r = skia.Rect.MakeLTRB(x - hw + 10 * s, y0, x + hw - 10 * s, y0 + 66 * s)
        cv.drawRect(r, fill(WOOD, shader=lin((0, r.top()), (0, r.bottom()), [shade(WOOD, 0.95), shade(WOOD, 0.72)])))
        cv.drawLine(r.left(), r.top(), r.right(), r.top(), stroke(shade(WOOD, 1.15), 3 * s))
        if snow > 0:
            cv.drawRect(skia.Rect.MakeLTRB(r.left(), y0 - 10 * s, r.right(), y0 + 6 * s), fill("#f4f7fb", snow))
    for sd in (-1, 0, 1):        # the iron uprights behind the slats
        ex = x + sd * (hw - 20 * s) if sd else x
        cv.drawLine(ex, floor - 740 * s, ex, seat + 20 * s, stroke(IRON, 22 * s))
    for sd in (-1, 1):
        ex = x + sd * hw
        cv.drawLine(ex, seat, ex + sd * 20 * s, floor, stroke(IRON, 24 * s))


def render_lake(R, st, t):
    """From behind the bench, out over the lake (or further back, down the path
    that leads to it).
    st: tod, season, cam, sitters [back_figure states with x, y, s], bench
    (x, floor, s), walker (a back_figure state with x, y, s, phase), path,
    rose_on, wind, petals/leaves/snowfall, sun (world x, y, r)."""
    t = st.get("tw", t)
    from toon import dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "morning"))
    season = st.get("season", "summer")
    cam = st.get("cam") or WD.Camera(540, 1150, 1.0)
    wind = st.get("wind", 0.0)
    snow = 1.0 if season == "winter" else 0.0
    sun = st.get("sun", (640, 760, 52))
    amb = st.get("amb", P["amb"])
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    hz = st.get("hz", 1000)
    with cam.layer(cv, 0.12):
        PP.sky(cv, P, t, rect=(-3000, -300, 4000, hz + 200), sun=(sun[0], sun[1], sun[2], P["sun_col"]) if sun else None,
               clouds=st.get("clouds", 0.5), seed=7)
        if sun:
            cv.drawCircle(sun[0], sun[1], 420, fill(P["sun_col"], 0.18, blur=120))
    with cam.layer(cv, 0.35):
        _far_shore(cv, P, t, season, hz)
    with cam.layer(cv, 0.5):
        _water(cv, P, t, hz, hz + 1200, sun=(sun[0] * 0.95 + 20, 0) if sun else None, chop=st.get("chop", 0.3 * wind),
               ducks=st.get("ducks", True), season=season)
    with cam.layer(cv, 0.8):
        with lit(cv, amb):
            _near_bank(cv, P, t, 1480, season, wind=wind)
    with cam.layer(cv, 0.88):
        with lit(cv, amb):
            if st.get("willow", True):
                willow(cv, P, t, -420, 60, 2100, season=season, wind=wind)
            if st.get("lamp", True):
                park_lamp(cv, P, 1180, 2000, on=st.get("lamp_on", 0.0), snow=snow)
    img = dof(to_bgr_float(s1), st.get("bg_blur", 1.2), bokeh=0.3, thr=0.92)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    bx, bfl, bs = st.get("bench", (540, 2060, 0.55))
    with cam.layer(cv, 1.0):
        with lit(cv, amb, P["key"], P["key_k"] * 0.8, cam.to_screen(1.0, sun[0], sun[1]) if sun else (540, 400), 1300):
            g = skia.Path()
            g.moveTo(-2600, 1560)
            g.lineTo(3600, 1560)
            g.lineTo(3600, 4000)
            g.lineTo(-2600, 4000)
            g.close()
            cv.drawPath(g, fill(P["grass"], shader=lin((0, 1560), (0, 2600), [P["grass_dk"], P["grass"]])))
            if snow:
                cv.drawPath(g, fill("#eef2f7", 0.92))
            if st.get("path", True):
                pth = poly([(bx - 520 * bs * 2, bfl + 40), (bx + 520 * bs * 2, bfl + 40), (bx + 1400, 4000),
                            (bx - 1400, 4000)])
                cv.drawPath(pth, fill(P["path"] if not snow else "#e9edf2"))
                for i in range(260):
                    u = hash01(i, 61)
                    yy = bfl + 60 + 1800 * u ** 1.6
                    half = lerp(520 * bs * 2, 1400, (yy - bfl) / (4000 - bfl))
                    xx = bx + (hash01(i, 62) - 0.5) * 2 * half
                    cv.drawCircle(xx, yy, 1.5 + 4 * u, fill(shade(P["path"], 0.75), 0.5))
            bench_back(cv, bx, bfl, bs, "seat", snow)
            for p in st.get("sitters", []):
                q = dict(p)
                q.setdefault("t", t)
                back_figure(cv, p["x"], p["y"], p["s"], q)
            bench_back(cv, bx, bfl, bs, "back", snow)
            if st.get("rose_on") is not None:
                rose(cv, bx + st["rose_on"], bfl - 750 * bs, 0.7 * bs, rot=st.get("rose_rot", 60))
            w = st.get("walker")
            if w:
                q = dict(w)
                q.setdefault("t", t)
                cv.drawPath(ellipse(w["x"], w["y"] + 1080 * w["s"], 120 * w["s"], 26 * w["s"]), fill("#000", 0.2, blur=10))
                back_figure(cv, w["x"], w["y"], w["s"], q)
            for fn in st.get("extra_fg", []):
                fn(cv, t)
    img = over_premul(img, to_bgra_float(s2))
    img = _overlays(img, st, t, cam)
    return PP.finish(img, st)


# ================================================================= rooms
WALL_HALL = "#e9dcc4"
WALL_ELLIE = "#d9cfe0"
WALL_NIGHT = "#2a3048"


def wallpaper(cv, x0, y0, x1, y1, base, kind="stripe", seed=0):
    """a papered wall: 'stripe' (his hallway) or 'sprig' (little flowers, hers)"""
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill(base))
    if kind == "stripe":
        x = x0
        while x < x1:
            cv.drawRect(skia.Rect.MakeLTRB(x, y0, x + 30, y1), fill(shade(base, 0.94), 0.8))
            cv.drawLine(x + 46, y0, x + 46, y1, stroke(shade(base, 1.06), 2.5))
            x += 96
    else:
        j = 0
        y = y0
        while y < y1:
            x = x0 + (60 if j % 2 else 0)
            i = 0
            while x < x1:
                with Xf(cv, x, y, rot=40 * (hash01(i, j, seed) - 0.5)):
                    for a in (-50, 50):
                        with Xf(cv, 0, 0, rot=a):
                            cv.drawPath(ellipse(0, -9, 4, 8), fill(shade(base, 0.78), 0.55))
                    cv.drawCircle(0, -16, 5, fill(mix(base, "#c98aa8", 0.45), 0.7))
                x += 120
                i += 1
            y += 104
            j += 1


def dado(cv, x0, x1, y, col):
    """the dado rail and the panelling under it"""
    cv.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + 2000), fill(shade(col, 0.92)))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y - 10, x1, y + 18), fill(shade(col, 1.08)))
    cv.drawLine(x0, y + 18, x1, y + 18, stroke(shade(col, 0.7), 3))
    x = x0 + 40
    while x < x1:
        cv.drawPath(rrect(x, y + 70, 300, 420, 8), stroke(shade(col, 0.78), 4, a=0.7))
        x += 360


def window_view(cv, rect, P, t, sun=None, moon=None, stars=0.0, lights=0.0, curtains="#b38a8a", sash=True):
    """a window in a wall: the sky (P from light()), roofs and trees beyond,
    the frame, a sill and curtains.  rect = (x0, y0, x1, y1) of the glass."""
    x0, y0, x1, y1 = rect
    r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
    cv.save()
    cv.clipRect(r)
    cv.drawRect(r, fill("#000", shader=lin((0, y0), (0, y1), [P["sky_top"], P["sky_bot"]])))
    if stars:
        for i in range(60):
            cv.drawCircle(x0 + (x1 - x0) * hash01(i, 71), y0 + (y1 - y0) * 0.6 * hash01(i, 72),
                          1.2 + 1.8 * hash01(i, 73), fill("#ffffff", stars * (0.4 + 0.5 * math.sin(t * 2 + i) ** 2)))
    if moon:
        mx, my, mr = moon
        cv.drawCircle(mx, my, mr * 3.2, fill("#cfdcff", 0.16, blur=mr))
        cv.drawCircle(mx, my, mr, fill("#f4f1e4"))
        cv.drawCircle(mx + mr * 0.35, my - mr * 0.2, mr * 0.25, fill("#d9d4c2", 0.6))
        cv.drawCircle(mx - mr * 0.3, my + mr * 0.3, mr * 0.18, fill("#d9d4c2", 0.5))
    if sun:
        cv.drawCircle(sun[0], sun[1], sun[2] * 4, fill(P["sun_col"], 0.25, blur=sun[2] * 1.5))
        cv.drawCircle(sun[0], sun[1], sun[2], fill(P["sun_col"]))
    # rooftops and trees across the road
    base = y0 + (y1 - y0) * 0.68
    far = shade(P["far"], 0.8)
    for i in range(7):
        bx = x0 - 60 + (x1 - x0 + 120) * i / 6
        bw = 120 + 60 * hash01(i, 81)
        bh = 60 + 90 * hash01(i, 82)
        roof = poly([(bx - bw / 2, base), (bx - bw / 2, base - bh), (bx, base - bh - 50), (bx + bw / 2, base - bh),
                     (bx + bw / 2, base)])
        cv.drawPath(roof, fill(far))
        if lights:
            for k in range(2):
                if hash01(i, k, 83) > 0.35:
                    cv.drawRect(skia.Rect.MakeXYWH(bx - 30 + 34 * k, base - bh + 30, 18, 22),
                                fill("#ffd98a", lights))
    for i in range(5):
        tx = x0 + (x1 - x0) * hash01(i, 84)
        cv.drawCircle(tx, base - 30, 70 + 30 * hash01(i, 85), fill(shade(P["grass_dk"], 0.7)))
    cv.drawRect(skia.Rect.MakeLTRB(x0, base, x1, y1), fill(shade(P["grass_dk"], 0.6)))
    cv.restore()
    # frame, glazing bars, sill
    fc = "#f1ece2"
    cv.drawRect(r, stroke(fc, 26))
    if sash:
        cv.drawLine(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, stroke(fc, 18))
        cv.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, stroke(fc, 12))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 50, y1 + 6, x1 + 50, y1 + 40), fill(shade(fc, 0.96)))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 50, y1 + 40, x1 + 50, y1 + 54), fill(shade(fc, 0.7)))
    cv.drawRect(r, fill("#ffffff", 0.05))
    if curtains:
        for sd in (-1, 1):
            cx = x0 - 40 if sd < 0 else x1 + 40
            p = skia.Path()
            p.moveTo(cx - 90, y0 - 80)
            p.lineTo(cx + 90, y0 - 80)
            p.cubicTo(cx + 60 - sd * 40, y0 + 400, cx + 70 - sd * 20, y1 - 100, cx + 80, y1 + 200)
            p.lineTo(cx - 80, y1 + 200)
            p.cubicTo(cx - 70 + sd * 10, y1 - 100, cx - 60, y0 + 400, cx - 90, y0 - 80)
            cv.drawPath(p, fill(curtains, shader=lin((cx - 90, 0), (cx + 90, 0), [shade(curtains, 0.75), curtains,
                                                                                 shade(curtains, 1.1),
                                                                                 shade(curtains, 0.8)])))
            for k in range(4):
                cv.drawLine(cx - 60 + 40 * k, y0 - 60, cx - 64 + 42 * k, y1 + 190, stroke(shade(curtains, 0.7), 3,
                                                                                          a=0.5))
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 160, y0 - 96, x1 + 160, y0 - 80), fill("#7a5a3e"))


def wall_clock(cv, x, y, r, hh, mm, ss=None):
    cv.drawCircle(x + 8, y + 12, r + 14, fill("#000", 0.25, blur=10))
    cv.drawCircle(x, y, r + 14, fill("#6b4a2e"))
    cv.drawCircle(x, y, r, fill("#f7f1e2"))
    for k in range(12):
        a = math.radians(k * 30)
        L = 16 if k % 3 == 0 else 8
        cv.drawLine(x + math.sin(a) * (r - 6), y - math.cos(a) * (r - 6), x + math.sin(a) * (r - 6 - L),
                    y - math.cos(a) * (r - 6 - L), stroke("#2a2420", 4 if k % 3 == 0 else 2))
    ah = math.radians((hh % 12 + mm / 60) * 30)
    am = math.radians(mm * 6)
    cv.drawLine(x, y, x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5, stroke("#2a2420", 7, cap="round"))
    cv.drawLine(x, y, x + math.sin(am) * r * 0.78, y - math.cos(am) * r * 0.78, stroke("#2a2420", 4.5, cap="round"))
    if ss is not None:
        a = math.radians(ss * 6)
        cv.drawLine(x, y, x + math.sin(a) * r * 0.85, y - math.cos(a) * r * 0.85, stroke("#b0302a", 2))
    cv.drawCircle(x, y, 6, fill("#2a2420"))


def wedding_print(cv, x, y, s, rot=0.0, caption=True, fade=0.0):
    """the 1971 wedding photo: a faded colour print with a white border.  She
    holds a bouquet of yellow roses; "Henry & Ellie - June 1971" on the border."""
    young_e = dict(PP.ROSE, hair="#7a5232", hair_hi="#a37650", hair_sh="#4e321e", brow="#5a3c26",
                   skin="#f3d6bf", cloth="#fbf6ec", cloth_sh="#e0d6c6", cloth_hi="#ffffff", inner="#fbf6ec",
                   inner_sh="#e0d6c6", button="#efe6d4", iris_top="#3d5468", iris_bot="#86a0b0")
    young_h = dict(PP.TOM, hair="#3d2a1c", hair_hi="#5e4330", hair_sh="#24170e", cloth="#2d3b5a",
                   cloth_sh="#1f2840", cloth_hi="#44557c", inner="#f5f4f0", inner_sh="#d6d4cd", button="#c9c3b6")
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-196, -246, 400, 520, 6), fill("#000", 0.35, blur=14))
        cv.drawRect(skia.Rect.MakeLTRB(-200, -250, 200, 270), fill("#f6f0e2"))
        ph = skia.Rect.MakeLTRB(-176, -226, 176, 170)
        cv.save()
        cv.clipRect(ph)
        cv.drawRect(ph, fill("#000", shader=lin((0, -226), (0, 170), ["#a9c6d6", "#e9dcc0"])))
        cv.drawRect(skia.Rect.MakeLTRB(-176, 60, 176, 170), fill("#8aa060"))       # the church lawn
        cv.drawPath(rrect(-176, -226, 110, 290, 4), fill("#b8a58a"))                # the church door
        cv.drawPath(rrect(-160, -200, 78, 250, 30), fill("#6a4a32"))
        PP.bust(cv, -52, -50, 0.62, dict(who="rose", pal_force=young_e, smile=1.0, t=0.0, blink=0.0, turn=0.3,
                                         look=0.25, arms="rest"), arms_pass="body")
        PP.bust(cv, 62, -64, 0.66, dict(who="tom", pal_force=young_h, smile=0.9, t=0.0, blink=0.0, turn=-0.25,
                                        look=-0.35, arms="rest"), arms_pass="body")
        v = skia.Path()      # her veil
        v.moveTo(-92, -118)
        v.cubicTo(-150, -40, -156, 80, -140, 170)
        v.lineTo(-50, 170)
        v.cubicTo(-70, 80, -30, -60, -28, -118)
        v.close()
        cv.drawPath(v, fill("#ffffff", 0.4))
        for i in range(7):   # the bouquet: yellow roses
            a = i * 0.9
            bx, by = -40 + 26 * math.cos(a) * (i > 0), 122 + 18 * math.sin(a) * (i > 0)
            cv.drawCircle(bx, by, 17, fill("#e0a21c"))
            cv.drawCircle(bx - 2, by - 2, 12, fill("#f7cd45"))
            cv.drawCircle(bx - 3, by - 4, 5, fill("#fff0a6", 0.8))
        for i in range(4):
            cv.drawPath(ellipse(-40 + 40 * math.cos(i * 1.6), 140 + 14 * math.sin(i * 1.6), 14, 6), fill("#4f8a3a"))
        # the yellow rose in his buttonhole
        cv.drawCircle(18, 40, 9, fill("#e0a21c"))
        cv.drawCircle(17, 38, 6, fill("#f7cd45"))
        cv.drawRect(ph, fill("#f0c890", 0.16 + 0.2 * fade))    # faded colour
        cv.drawRect(ph, fill("#000", shader=rad((0, -20), 330, [(0, 0, 0, 0.0), (90, 58, 26, 0.38)])))
        cv.restore()
        if caption:
            PP._text(cv, "Henry & Ellie", -10, 218, _HAND, 46, "#3a3a6a", a=0.85)
            PP._text(cv, "June 1971", 120, 256, _HAND, 30, "#3a3a6a", a=0.75)
        for i in range(5):     # wear
            cv.drawLine(-200 + 400 * hash01(i, 91), -250, -200 + 400 * hash01(i, 92), 270,
                        stroke("#ffffff", 1.2, a=0.12))


def sticky(cv, x, y, w, lines, rot=0.0, col="#fbe98a", size=44, ink="#2c3d78", seed=0, path=None, peel=0.0,
           heart=False):
    """a sticky note with handwriting; peel lifts its bottom edge"""
    with Xf(cv, x, y, rot=rot):
        cv.drawPath(rrect(-w / 2 + 6, -w / 2 + 10, w, w, 3), fill("#000", 0.25 + 0.15 * peel, blur=8 + 10 * peel))
        p = skia.Path()
        p.moveTo(-w / 2, -w / 2)
        p.lineTo(w / 2, -w / 2)
        p.lineTo(w / 2, w / 2 - 30 * peel)
        p.quadTo(w / 4, w / 2 - 10 * peel, -w / 2 + 40 * peel, w / 2 - 50 * peel)
        p.close()
        cv.drawPath(p, fill(col, shader=lin((0, -w / 2), (0, w / 2), [shade(col, 1.03), col, shade(col, 0.95)])))
        cv.drawRect(skia.Rect.MakeLTRB(-w / 2, -w / 2, w / 2, -w / 2 + 34), fill(shade(col, 0.92), 0.6))
        CF.handwriting(cv, lines, 0, -w / 2 + 40 + size, path or _HAND, size, ink, line_h=size * 1.12, seed=seed,
                       align="center")
        if heart:
            CF.heart(cv, w / 2 - 34, w / 2 - 40, size * 0.42, "#c0303a", filled=True)


def armchair(cv, x, floor, s, part="back", col="#6f8f86", pattern=True):
    """a wing-back armchair, straight on (the seat level matches the bench's).
    'back' = backrest, cushion and skirt (under the sitter), 'front' = the arms."""
    seat = floor - 340 * s
    hi, sh = shade(col, 1.15), shade(col, 0.7)
    if part == "back":
        cv.drawPath(ellipse(x, floor, 420 * s, 40 * s), fill("#000", 0.3, blur=20 * s))
        b = skia.Path()
        b.moveTo(x - 330 * s, seat)
        b.lineTo(x - 340 * s, floor - 1020 * s)
        b.cubicTo(x - 340 * s, floor - 1200 * s, x - 200 * s, floor - 1180 * s, x, floor - 1190 * s)
        b.cubicTo(x + 200 * s, floor - 1180 * s, x + 340 * s, floor - 1200 * s, x + 340 * s, floor - 1020 * s)
        b.lineTo(x + 330 * s, seat)
        b.close()
        cv.drawPath(b, fill(col, shader=lin((x - 340 * s, 0), (x + 340 * s, 0), [sh, col, hi, col, sh])))
        if pattern:
            for i in range(16):
                px = x + (-260 + 520 * hash01(i, 11)) * s
                py = floor - (420 + 700 * hash01(i, 12)) * s
                cv.drawCircle(px, py, 14 * s, fill(mix(col, "#f2d6dc", 0.5), 0.55))
                cv.drawCircle(px, py, 6 * s, fill(mix(col, "#c96a7a", 0.5), 0.6))
        for i in range(3):        # buttons
            for j in range(2):
                bx = x + (-160 + 160 * i) * s
                by = floor - (800 + 180 * j) * s
                cv.drawCircle(bx, by, 9 * s, fill(sh))
        for sd in (-1, 1):        # the wings
            w = skia.Path()
            w.moveTo(x + sd * 340 * s, floor - 1020 * s)
            w.cubicTo(x + sd * 420 * s, floor - 1000 * s, x + sd * 430 * s, floor - 760 * s, x + sd * 400 * s,
                      floor - 620 * s)
            w.lineTo(x + sd * 330 * s, floor - 620 * s)
            w.close()
            cv.drawPath(w, fill(shade(col, 0.85)))
        # seat cushion and the skirt
        cv.drawPath(rrect(x - 330 * s, seat - 50 * s, 660 * s, 110 * s, 30 * s), fill(hi))
        sk = skia.Rect.MakeLTRB(x - 340 * s, seat + 50 * s, x + 340 * s, floor - 30 * s)
        cv.drawRect(sk, fill(col, shader=lin((0, sk.top()), (0, sk.bottom()), [col, sh])))
        for k in range(12):
            kx = x + (-320 + 58 * k) * s
            cv.drawLine(kx, seat + 120 * s, kx + 4 * s, floor - 34 * s, stroke(sh, 2 * s, a=0.5))
        for sd in (-1, 1):
            cv.drawPath(rrect(x + sd * 300 * s - 18 * s, floor - 40 * s, 36 * s, 40 * s, 6 * s), fill("#4a3424"))
        return
    for sd in (-1, 1):            # rolled arms
        ax = x + sd * 330 * s
        a = skia.Path()
        a.moveTo(ax - 70 * s, floor - 40 * s)
        a.lineTo(ax - 78 * s, seat - 160 * s)
        a.cubicTo(ax - 80 * s, seat - 240 * s, ax + 80 * s, seat - 240 * s, ax + 78 * s, seat - 160 * s)
        a.lineTo(ax + 70 * s, floor - 40 * s)
        a.close()
        cv.drawPath(a, fill(col, shader=lin((ax - 80 * s, 0), (ax + 80 * s, 0), [sh, col, hi, col])))
        cv.drawPath(ellipse(ax, seat - 182 * s, 64 * s, 44 * s), fill(shade(col, 0.9)))
        sc = skia.Path()
        sc.addArc(skia.Rect.MakeXYWH(ax - 40 * s, seat - 220 * s, 80 * s, 76 * s), 200, 300)
        cv.drawPath(sc, stroke(sh, 3 * s, a=0.7))


def side_table(cv, x, floor, s, top_y=None):
    """a little round side table; returns the y of its top"""
    ty = top_y if top_y is not None else floor - 560 * s
    cv.drawPath(ellipse(x, floor, 190 * s, 22 * s), fill("#000", 0.3, blur=12 * s))
    cv.drawLine(x, ty + 30 * s, x, floor - 40 * s, stroke("#6a4630", 34 * s))
    for sd in (-1, 1):
        f = skia.Path()
        f.moveTo(x, floor - 80 * s)
        f.quadTo(x + sd * 90 * s, floor - 40 * s, x + sd * 130 * s, floor)
        cv.drawPath(f, stroke("#5a3a26", 18 * s))
    cv.drawPath(rrect(x - 200 * s, ty, 400 * s, 34 * s, 14 * s), fill("#7a5238"))
    cv.drawPath(ellipse(x, ty + 2 * s, 200 * s, 22 * s), fill("#8e6446"))
    cv.drawPath(ellipse(x, ty + 2 * s, 170 * s, 14 * s), fill("#f1e9dc"))       # a lace doily
    for k in range(18):
        a = 2 * math.pi * k / 18
        cv.drawCircle(x + math.cos(a) * 168 * s, ty + 2 * s + math.sin(a) * 14 * s, 6 * s, fill("#f1e9dc"))
    return ty


def table_lamp(cv, x, ty, s, on=1.0, col="#f0d9a8"):
    """a lamp standing on a table top at ty; returns the bulb position"""
    cv.drawPath(ellipse(x, ty, 70 * s, 14 * s), fill("#8a6a3a"))
    b = spline([(x - 60 * s, ty), (x - 70 * s, ty - 120 * s), (x - 30 * s, ty - 220 * s), (x, ty - 230 * s),
                (x + 30 * s, ty - 220 * s), (x + 70 * s, ty - 120 * s), (x + 60 * s, ty)])
    cv.drawPath(b, fill("#c9a46a", shader=lin((x - 70 * s, 0), (x + 70 * s, 0), ["#9a7a44", "#e6c88a", "#a8884e"])))
    cv.drawLine(x, ty - 230 * s, x, ty - 300 * s, stroke("#8a6a3a", 8 * s))
    sh = poly([(x - 110 * s, ty - 290 * s), (x + 110 * s, ty - 290 * s), (x + 70 * s, ty - 460 * s),
               (x - 70 * s, ty - 460 * s)])
    shade_col = mix(col, "#ffffff", 0.3 * on)
    cv.drawPath(sh, fill(shade_col, shader=lin((x - 110 * s, 0), (x + 110 * s, 0),
                                               [shade(col, 0.85), shade_col, shade(col, 0.9)])))
    if on:
        cv.drawPath(sh, fill("#fff4d0", 0.4 * on, blur=6 * s))
        cv.drawPath(ellipse(x, ty - 290 * s, 110 * s, 12 * s), fill("#fff6d8", 0.9 * on))
    return (x, ty - 320 * s)


def glass_rose(cv, x, y, s, t=0.0, R=None, droop=0.0, rot=4.0):
    """a yellow rose standing in a tumbler of water; (x, y) = the glass's base"""
    cv.drawPath(ellipse(x, y, 70 * s, 10 * s), fill("#000", 0.25, blur=6 * s))
    rose(cv, x - 4 * s, y - 90 * s, 0.85 * s, rot=rot + 1.5 * math.sin(t * 0.7), R=R, droop=droop, stem=1.05)
    g = poly([(x - 62 * s, y - 210 * s), (x + 62 * s, y - 210 * s), (x + 52 * s, y), (x - 52 * s, y)])
    cv.drawPath(g, fill("#dfeaf2", 0.25))
    cv.drawPath(poly([(x - 59 * s, y - 130 * s), (x + 59 * s, y - 130 * s), (x + 52 * s, y), (x - 52 * s, y)]),
                fill("#bcd4e6", 0.3))
    cv.drawLine(x - 59 * s, y - 130 * s, x + 59 * s, y - 130 * s, stroke("#ffffff", 2.5 * s, a=0.6))
    cv.drawPath(g, stroke("#ffffff", 3 * s, a=0.55))
    cv.drawLine(x - 40 * s, y - 196 * s, x - 34 * s, y - 20 * s, stroke("#ffffff", 7 * s, a=0.35))
    cv.drawPath(ellipse(x, y - 210 * s, 62 * s, 9 * s), stroke("#ffffff", 2.5 * s, a=0.6))


def hanging_suit(cv, x, y, s, P=None):
    """his navy suit on a wooden hanger, the burgundy tie over it; (x, y) = the hook"""
    P = P or HENRY
    cv.drawPath(ellipse(x + 30 * s, y + 620 * s, 240 * s, 520 * s), fill("#000", 0.25, blur=30 * s))
    h = skia.Path()
    h.addArc(skia.Rect.MakeXYWH(x - 18 * s, y - 10 * s, 36 * s, 36 * s), 180, 270)
    cv.drawPath(h, stroke("#b8b0a0", 4 * s))
    cv.drawLine(x, y + 26 * s, x, y + 54 * s, stroke("#b8b0a0", 4 * s))
    j = spline([(x - 30 * s, y + 70 * s), (x - 180 * s, y + 110 * s), (x - 230 * s, y + 180 * s),
                (x - 220 * s, y + 900 * s), (x + 220 * s, y + 900 * s), (x + 230 * s, y + 180 * s),
                (x + 180 * s, y + 110 * s), (x + 30 * s, y + 70 * s)])
    cv.drawPath(j, fill(P["suit"], shader=lin((x - 230 * s, 0), (x + 230 * s, 0),
                                              [P["suit_sh"], P["suit"], P["suit_hi"], P["suit_sh"]])))
    cv.drawPath(poly([(x - 50 * s, y + 80 * s), (x + 50 * s, y + 80 * s), (x, y + 420 * s)]), fill(P["shirt"]))
    for sd in (-1, 1):
        lap = poly([(x + sd * 50 * s, y + 80 * s), (x + sd * 120 * s, y + 130 * s), (x + sd * 70 * s, y + 250 * s),
                    (x + sd * 6 * s, y + 470 * s)])
        cv.drawPath(lap, fill(P["suit_hi"]))
        cv.drawPath(lap, stroke(P["suit_sh"], 2 * s))
    cv.drawPath(poly([(x - 18 * s, y + 100 * s), (x + 18 * s, y + 100 * s), (x + 30 * s, y + 430 * s),
                      (x, y + 470 * s), (x - 30 * s, y + 430 * s)]), fill(P["tie"]))
    cv.drawPath(poly([(x - 22 * s, y + 84 * s), (x + 22 * s, y + 84 * s), (x + 16 * s, y + 116 * s),
                      (x - 16 * s, y + 116 * s)]), fill(P["tie_sh"]))
    for k in range(3):
        cv.drawCircle(x + 14 * s, y + (560 + 110 * k) * s, 9 * s, fill("#1a2236"))
    cv.drawPath(poly([(x + 120 * s, y + 250 * s), (x + 190 * s, y + 250 * s), (x + 186 * s, y + 262 * s),
                      (x + 122 * s, y + 262 * s)]), fill(P["suit_sh"]))      # breast pocket
    # a yellow rose petal in the buttonhole? no: an empty buttonhole, ready
    cv.drawLine(x - 100 * s, y + 200 * s, x - 76 * s, y + 196 * s, stroke(P["suit_sh"], 3 * s))


def render_room(R, st, t):
    """Inside.  st['room']:
      'hall'    his hallway, over his shoulder into the mirror: he ties his tie;
                the wedding photo and a note are tucked into the mirror's frame
                (st: henry = a figure state, clock (h, m))
      'evening' her sitting room at dusk: Ellie in her armchair, the rose in a
                glass on the side table under a lamp (st: ellie, lamp_on, glass)
      'sill'    his window at night: tomorrow's rose in a glass, the notebook,
                his watch; the suit on the wardrobe door (st: moon, lights)
    plus cam, tod (the light outside), bg_blur, extra_fg [fn(cv, t)]."""
    t = st.get("tw", t)
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    room = st.get("room", "hall")
    P = light(st.get("tod", {"hall": "morning", "evening": "dusk", "sill": "night"}[room]))
    cam = st.get("cam") or WD.Camera()
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    fg_blur = 0.0
    if room == "hall":
        MX, MY, MW, MH = 640, 860, 640, 1080          # the mirror (centre, inner size)
        oval = skia.Path()
        oval.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(MX - MW / 2, MY - MH / 2, MW, MH), MW / 2, MW / 2))
        with cam.layer(cv, 0.9):
            with lit(cv, (1.0, 0.96, 0.9), "#ffd9a0", 0.35, cam.to_screen(0.9, -200, 300), 1600):
                wallpaper(cv, -1400, -1200, 2600, 2400, WALL_HALL, "stripe")
                dado(cv, -1400, 2600, 1560, "#d8cbb2")
                cv.drawPath(rrect(MX - MW / 2 - 10, MY - MH / 2 + 30, MW + 40, MH + 30, MW / 2), fill("#000", 0.35,
                                                                                                   blur=26))
                # inside the mirror: the hall behind him, reversed
                cv.save()
                cv.clipPath(oval, doAntiAlias=True)
                wallpaper(cv, MX - MW, MY - MH, MX + MW, MY + MH, shade(WALL_HALL, 0.86), "stripe")
                window_view(cv, (MX + 120, MY - 420, MX + 420, MY + 40), light("morning"), t,
                            sun=(MX + 330, MY - 300, 30), curtains="#9a7a6a")
                cv.drawRect(skia.Rect.MakeLTRB(MX - 500, MY - 430, MX - 200, MY + 600), fill("#7a5a3e"))   # a door
                cv.drawRect(skia.Rect.MakeLTRB(MX - 470, MY - 400, MX - 230, MY + 600), fill("#8c6a4a"))
                for k in range(2):
                    cv.drawPath(rrect(MX - 450, MY - 370 + 300 * k, 200, 260, 6), stroke("#6a4a30", 4))
                cv.drawRect(skia.Rect.MakeLTRB(MX - 520, MY - 520, MX + 520, MY - 470), fill("#c9b896", 0.6))
                cv.drawRect(skia.Rect.MakeLTRB(MX - MW, MY - MH, MX + MW, MY + MH), fill("#7f8b94", 0.12))
                cv.restore()
        img = dof(to_bgr_float(s1), st.get("bg_blur", 3.0), bokeh=0.2, thr=0.92)
        # Henry, in the mirror
        h = dict(st.get("henry", {}))
        h.setdefault("t", t)
        h.setdefault("who", "henry")
        h.setdefault("pose", "bust")
        with cam.layer(c2, 0.9):
            c2.save()
            c2.clipPath(oval, doAntiAlias=True)
            with lit(c2, (1.0, 0.97, 0.92), "#ffe2b0", 0.4, cam.to_screen(0.9, MX + 300, MY - 300), 1300):
                figure(c2, h.pop("x", MX - 20), h.pop("y", MY - 140), h.pop("s", 1.05), h)
            # the glass: a soft diagonal sheen
            c2.drawPath(poly([(MX - MW, MY - MH), (MX - MW + 260, MY - MH), (MX + 200, MY + MH),
                              (MX - 60, MY + MH)]), fill("#ffffff", 0.07, blur=30))
            c2.restore()
            # the frame
            fr = skia.Path()
            fr.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(MX - MW / 2 - 50, MY - MH / 2 - 50, MW + 100,
                                                                  MH + 100), MW / 2 + 50, MW / 2 + 50))
            fr.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(MX - MW / 2, MY - MH / 2, MW, MH), MW / 2, MW / 2))
            fr.setFillType(skia.PathFillType.kEvenOdd)
            c2.drawPath(fr, fill("#8a6332", shader=lin((MX - MW, MY - MH), (MX + MW, MY + MH),
                                                       ["#c9a25e", "#7a5228", "#d8b46c", "#6a4420"])))
            c2.drawPath(oval, stroke("#5a3a1a", 6))
            for k in range(28):     # beading
                a = 2 * math.pi * k / 28
                c2.drawCircle(MX + math.cos(a) * (MW / 2 + 24), MY + math.sin(a) * (MH / 2 + 24) * 0.98, 7,
                              fill("#e8c880", 0.7))
            # tucked into the frame: the photo (left) and a note (right)
            wedding_print(c2, MX - MW / 2 + 40, MY + MH / 2 - 210, 0.5, rot=-8, fade=0.3)
            sticky(c2, MX + MW / 2 - 40, MY + MH / 2 - 250, 210,
                   ["Bench by", "the lake.", "10 o'clock.", "Yellow rose."], rot=7, size=36, seed=4, heart=True)
        # his shoulder, out of focus in front of us
        s3 = new_surface()
        c3 = s3.getCanvas()
        c3.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(c3, 1.15):
            back_figure(c3, st.get("shoulder_x", 70), 1360, 2.1, dict(who="henry", pose="sit", t=t))
        img = over_premul(img, to_bgra_float(s2))
        img = over_premul(img, blur_rgba(to_bgra_float(s3), 14))
    elif room == "evening":
        lamp_on = st.get("lamp_on", 1.0)
        with cam.layer(cv, 0.85):
            with lit(cv, (0.72, 0.68, 0.78), "#ffcf8a", 0.7 * lamp_on, cam.to_screen(0.85, 900, 640), 1400):
                wallpaper(cv, -1400, -1200, 2600, 2400, WALL_ELLIE, "sprig")
                dado(cv, -1400, 2600, 1240, "#c9bcd2")
                window_view(cv, (60, 300, 400, 900), P, t, sun=(260, 760, 26), lights=0.8, curtains="#9a8ab0")
                wedding_print(cv, 760, 520, 0.42, rot=3, caption=False, fade=0.2)
                cv.drawPath(rrect(752 - 92, 520 - 112, 200, 250, 4), stroke("#c9a25e", 10))
                cv.drawRect(skia.Rect.MakeLTRB(-1400, 1560, 2600, 2600), fill("#6b4e3a"))     # floor
                for k in range(14):
                    cv.drawLine(-1400, 1560 + 40 * k * (1 + k * 0.1), 2600, 1560 + 40 * k * (1 + k * 0.1),
                                stroke("#55392a", 3, a=0.6))
                cv.drawPath(ellipse(500, 1720, 700, 120), fill("#8a4a4a", 0.85))      # a rug
                cv.drawPath(ellipse(500, 1720, 640, 100), stroke("#d8b46c", 6, a=0.6))
        img = dof(to_bgr_float(s1), st.get("bg_blur", 2.5), bokeh=0.3, thr=0.92)
        e = dict(st.get("ellie", {}))
        e.setdefault("t", t)
        e.setdefault("who", "ellie")
        e.setdefault("pose", "sit")
        ex, ey, es = e.pop("x", 420), e.pop("y", 780), e.pop("s", 0.9)
        floor = ey + 900 * es
        with cam.layer(c2, 1.0):
            with lit(c2, (0.74, 0.7, 0.8), "#ffcf8a", 0.75 * lamp_on, cam.to_screen(1.0, 930, 700), 1300):
                armchair(c2, ex, floor, es, "back")
                figure(c2, ex, ey, es, e)
                armchair(c2, ex, floor, es, "front")
                tx = ex + 560 * es
                ty = side_table(c2, tx, floor + 40, es)
                bulb = table_lamp(c2, tx + 80 * es, ty, es, on=lamp_on)
                if st.get("glass", True):
                    glass_rose(c2, tx - 130 * es, ty + 6 * es, es * 0.9, t)
        img = over_premul(img, to_bgra_float(s2))
        if lamp_on:
            s4 = new_surface()
            c4 = s4.getCanvas()
            c4.clear(skia.Color4f(0, 0, 0, 0))
            bx, by = cam.to_screen(1.0, *bulb)
            c4.drawCircle(bx, by, 520 * cam.zoom, fill("#ffc070", 0.1 * lamp_on, blur=220))
            c4.drawCircle(bx, by, 120 * cam.zoom, fill("#fff0c0", 0.25 * lamp_on, blur=60))
            img = img + to_bgra_float(s4)[..., :3]
    else:   # 'sill': his window at night
        with cam.layer(cv, 0.8):
            with lit(cv, (0.55, 0.6, 0.8)):
                wallpaper(cv, -1400, -1200, 2600, 2400, shade(WALL_HALL, 0.6), "stripe")
                window_view(cv, (180, 260, 900, 1180), P, t, moon=st.get("moon", (700, 470, 52)), stars=1.0,
                            lights=0.9, curtains="#5a5a7a")
        img = dof(to_bgr_float(s1), st.get("bg_blur", 2.0), bokeh=0.5, thr=0.85)
        with cam.layer(c2, 1.0):
            with lit(c2, (0.6, 0.66, 0.86), "#c8d8ff", 0.5, cam.to_screen(1.0, 700, 470), 1200):
                sy = 1290       # the sill's top (near layer)
                c2.drawRect(skia.Rect.MakeLTRB(-200, sy, 1300, sy + 70), fill("#d8d2c6"))
                c2.drawRect(skia.Rect.MakeLTRB(-200, sy + 70, 1300, sy + 100), fill("#9a948a"))
                c2.drawRect(skia.Rect.MakeLTRB(-200, sy + 100, 1300, 2400), fill(shade(WALL_HALL, 0.45)))
                # the notebook, closed, with a pen; his watch; reading glasses
                with Xf(c2, 300, sy + 30, rot=-6):
                    c2.drawPath(rrect(-150, -26, 300, 40, 6), fill("#000", 0.3, blur=8))
                    c2.drawPath(rrect(-150, -40, 300, 36, 6), fill("#6a2a2a"))
                    c2.drawRect(skia.Rect.MakeLTRB(-140, -10, 140, -2), fill("#efe6d2"))
                    c2.drawLine(60, -40, 60, -4, stroke("#d8b46c", 5))
                    c2.drawLine(-120, -52, 110, -46, stroke("#1a1a2a", 9, cap="round"))
                watch_face(c2, 820, sy + 10, 0.5, 21, 40, flat=True)
                glass_rose(c2, 560, sy + 40, 1.15, t, rot=st.get("rose_rot", -3.0))
            if st.get("suit", True):
                with lit(c2, (0.5, 0.55, 0.74), "#c8d8ff", 0.4, cam.to_screen(1.0, 700, 470), 1400):
                    hanging_suit(c2, st.get("suit_x", 120), 330, 0.8)
        img = over_premul(img, to_bgra_float(s2))
    if st.get("extra_fg"):
        s5 = new_surface()
        c5 = s5.getCanvas()
        c5.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(c5, 1.0):
            for fn in st["extra_fg"]:
                fn(c5, t)
        img = over_premul(img, to_bgra_float(s5))
    return PP.finish(img, st)


# ================================================================= inserts
def watch_face(cv, x, y, s, hh, mm, ss=None, flat=False, strap="#6a3e24"):
    """his old wristwatch: gold case, cream dial; flat=True lies on a surface"""
    sy = 0.45 if flat else 1.0
    with Xf(cv, x, y, sx=s, sy=s * sy):
        for sd in (-1, 1):
            cv.drawPath(rrect(-62, -280 if sd < 0 else 100, 124, 180, 14), fill(strap))
            for k in range(3):
                cv.drawLine(-50, sd * (140 + 22 * k), 50, sd * (140 + 22 * k), stroke(shade(strap, 0.75), 2, a=0.6))
        cv.drawCircle(4, 8, 116, fill("#000", 0.35, blur=10))
        cv.drawCircle(0, 0, 116, fill("#c9a24e", shader=lin((-116, -116), (116, 116), ["#f4dc94", "#a8802e",
                                                                                         "#e8c86e", "#8a6420"])))
        cv.drawPath(rrect(108, -16, 26, 32, 6), fill("#c9a24e"))      # crown
        cv.drawCircle(0, 0, 98, fill("#f6efdc", shader=rad((-20, -30), 140, ["#fffaf0", "#eee2c4"])))
        for k in range(60):
            a = math.radians(k * 6)
            L = 14 if k % 5 == 0 else 5
            cv.drawLine(math.sin(a) * 90, -math.cos(a) * 90, math.sin(a) * (90 - L), -math.cos(a) * (90 - L),
                        stroke("#2a2420", 3.2 if k % 5 == 0 else 1.2))
        f = PP._font(C_FONT, 22)
        for n, k in ((12, 0), (3, 3), (6, 6), (9, 9)):
            a = math.radians(k * 30)
            txt = str(n)
            tw = f.measureText(txt)
            cv.drawString(txt, math.sin(a) * 62 - tw / 2, -math.cos(a) * 62 + 8, f, fill("#2a2420"))
        ah = math.radians((hh % 12 + mm / 60) * 30)
        am = math.radians(mm * 6)
        cv.drawLine(0, 0, math.sin(ah) * 48, -math.cos(ah) * 48, stroke("#1e1a16", 8, cap="round"))
        cv.drawLine(0, 0, math.sin(am) * 76, -math.cos(am) * 76, stroke("#1e1a16", 5, cap="round"))
        if ss is not None:
            a = math.radians(ss * 6)
            cv.drawLine(-math.sin(a) * 16, math.cos(a) * 16, math.sin(a) * 84, -math.cos(a) * 84,
                        stroke("#b0302a", 2.2))
        cv.drawCircle(0, 0, 7, fill("#1e1a16"))
        cv.drawPath(poly([(-80, -60), (-30, -96), (40, -96), (-60, -20)]), fill("#ffffff", 0.18))   # glass glint


C_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def render_close(R, st, t):
    """A close-up on a soft bokeh background (like toon_planes.render_insert,
    but in this film's light).  st: tod, bg (top, bottom), bokeh n, bokeh_cols,
    bg_fn(cv, t) (drawn before the blur), items [fn(cv, t)] drawn through cam,
    key_at (screen), blur, rays, snowfall/leaves/petals."""
    t = st.get("tw", t)
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "morning"))
    cam = st.get("cam") or WD.Camera()
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    top, bot = st.get("bg", (P["sky_bot"], P["grass"]))
    cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [top, bot])))
    seed = st.get("seed", 0)
    cols = st.get("bokeh_cols", (P["key"], "#ffffff", P["sky_bot"], P["haze"]))
    for i in range(st.get("bokeh", 22)):
        x = W * hash01(i, 51, seed) + 30 * math.sin(t * 0.3 + i)
        y = H * hash01(i, 52, seed)
        cv.drawCircle(x, y, 50 + 90 * hash01(i, 53), fill(cols[i % len(cols)], 0.18, blur=8))
    if st.get("bg_fn"):
        st["bg_fn"](cv, t)
    img = dof(to_bgr_float(s), st.get("bg_blur", 12), bokeh=0.5, thr=0.9)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, 1.0):
        with lit(cv, st.get("amb", P["amb"]), P["key"], P["key_k"] * st.get("key_mul", 0.8),
                 st.get("key_at", (200, 200)), 1600):
            for item in st.get("items", []):
                item(cv, t)
    img = over_premul(img, blur_rgba(to_bgra_float(s2), st.get("blur", 0.0)))
    img = _overlays(img, st, t, cam)
    return PP.finish(img, st)


SLEEVES = {
    "suit": ("#2d3b5a", "#1f2840", "#f5f4f0"),       # sleeve, shadow, shirt cuff
    "coat": ("#5b4a3c", "#45372c", "#f5f4f0"),
    "home": ("#8a7660", "#6a5946", None),
    "lilac": ("#a993c6", "#7f6a9f", None),
    "ellie_coat": ("#8c5a6a", "#6a4250", None),
    "florist": ("#5f8f6e", "#46705a", None),
}


def old_hand(cv, x, y, s, rot, who="henry", side=1, curl=0.0, view="back", sleeve="suit", thumb=0.0, spread=0.0,
             ring=True, arm_len=900, young=False):
    """a big hand for close-ups (PP.big_hand) with this film's sleeves: Henry's
    navy suit shows a white shirt cuff.  (x, y) = the wrist; rot: 0 = fingers up."""
    P = (ELLIE if who == "ellie" else HENRY) if not young else dict(C.MAYA)
    sl, sl_sh, cuff = SLEEVES[sleeve]
    with Xf(cv, x, y, rot=rot, sx=side * s, sy=s):
        arm = skia.Path()
        arm.moveTo(0, 30)
        arm.lineTo(0, arm_len)
        cv.drawPath(arm, stroke(sl_sh, 200))
        cv.drawPath(arm, stroke(sl, 178))
        if cuff:
            cv.drawPath(rrect(-82, 8, 164, 64, 14), fill(cuff))
            cv.drawPath(rrect(-82, 52, 164, 20, 8), fill(shade(cuff, 0.85)))
            cv.drawCircle(40, 40, 6, fill("#c9c3b6"))
            cv.drawPath(rrect(-100, 60, 200, 40, 14), fill(sl))
            cv.drawLine(-96, 64, 96, 64, stroke(sl_sh, 4))
        else:
            cv.drawPath(rrect(-96, 10, 192, 56, 22), fill(sl_sh))
            for k in range(9):
                cv.drawLine(-80 + k * 20, 14, -80 + k * 20, 62, stroke(shade(sl, 0.7), 2.5, a=0.5))
    PP.big_hand(cv, x, y, s, rot, P, age=0.0 if young else 1.0, curl=curl, side=side, view=view, ring=ring,
                spread=spread, thumb=thumb)


def rose_pass(giver, taker, k, x=540, y_top=470, s=1.6, tremble=0.0, t=0.0, taker_k=None, grip=1060):
    """an item: a rose held upright, passed from one hand to another.
    giver/taker: dicts for old_hand (who, sleeve, from = -1 left / +1 right,
    young), or None.  k: 0 = the giver holds it alone, the taker reaching in;
    0.5 = both hold it; 1 = the taker holds it, the giver's hand opens and
    leaves.  grip: the giver's grip height (the taker's is 240 px lower)."""
    def item(cv, tt):
        jit = tremble * (math.sin(tt * 37) * 0.6 + math.sin(tt * 23 + 1) * 0.4)
        rot = jit * 2.4
        sc = s * 1.45
        L = 230 * 1.95 * sc                 # the stem, on screen
        ax = 1640                           # its anchor (70 units above the stem's foot)
        with Xf(cv, x, ax, rot=rot):
            rose(cv, 0, 0, sc, rot=0, stem=(ax - y_top) / (230 * sc))
        del L
        gy = grip
        ty_ = grip + 240
        if taker:
            kk = taker_k if taker_k is not None else smooth(clamp(k / 0.5))
            sd = taker.get("from", 1)
            reach = (1 - kk) * 260 * s
            old_hand(cv, x + sd * (205 * s + reach) - rot * (ax - ty_) * 0.017, ty_ + (1 - kk) * 60 * s, s, -90 * sd,
                     who=taker.get("who", "ellie"), side=taker.get("side", -sd), curl=lerp(0.15, 0.8, kk),
                     thumb=lerp(0.0, 0.85, kk), sleeve=taker.get("sleeve", "lilac"), young=taker.get("young", False),
                     spread=lerp(0.6, 0.0, kk), ring=taker.get("ring", True))
        if giver:
            kg = smooth(clamp((k - 0.55) / 0.45))
            sd = giver.get("from", -1)
            away = kg * 320 * s
            old_hand(cv, x + sd * (205 * s + away) - rot * (ax - gy) * 0.017, gy + kg * 40 * s, s, -90 * sd,
                     who=giver.get("who", "henry"), side=giver.get("side", -sd), curl=lerp(0.8, 0.2, kg),
                     thumb=lerp(0.85, 0.1, kg), sleeve=giver.get("sleeve", "suit"), young=giver.get("young", False),
                     spread=lerp(0.0, 0.5, kg), ring=giver.get("ring", True))
    return item


def watch_item(hh, mm, ss, x=430, y=980, s=2.3):
    """his left wrist across the frame, the watch at 9:59:5x"""
    def item(cv, t):
        old_hand(cv, x, y, s, 90, who="henry", side=-1, curl=0.25, sleeve="suit", ring=True)
        watch_face(cv, x - 10 * s, y, 0.62 * s / 1.0 * 0.7, hh, mm, ss)
    return item


def florist_bg(cv, t):
    """buckets of flowers in a shop, for the bokeh"""
    cols = ["#e8455a", "#f7cd45", "#f2a6c0", "#ffffff", "#9a6ad0", "#ff8a3a", "#f7cd45", "#f7cd45"]
    for i in range(70):
        x = W * hash01(i, 21)
        y = 500 + 1300 * hash01(i, 22)
        cv.drawCircle(x, y, 26 + 40 * hash01(i, 23), fill(cols[i % len(cols)], 0.85))
    for i in range(8):
        cv.drawPath(rrect(-60 + 150 * i, 1500 + 60 * hash01(i, 24), 120, 400, 20), fill("#5a7a8a", 0.8))


# ----------------------------------------------------------------- the fridge
FRIDGE = "#f1eee6"


def polaroid(cv, x, y, s, rot, who, label, heart=False, lift=0.0):
    """a photo on the fridge with a strip of tape label under it.
    who: 'lily' | 'david' | 'henry' | 'ellie'"""
    with Xf(cv, x, y, rot=rot, s=s * (1 + 0.08 * lift)):
        cv.drawPath(rrect(-150 + 8 + 30 * lift, -170 + 14 + 40 * lift, 300, 360, 4),
                    fill("#000", 0.28 + 0.1 * lift, blur=10 + 20 * lift))
        cv.drawRect(skia.Rect.MakeLTRB(-150, -170, 150, 190), fill("#fbfaf6"))
        ph = skia.Rect.MakeLTRB(-130, -150, 130, 110)
        cv.save()
        cv.clipRect(ph)
        bgc = {"lily": "#9cc4e6", "david": "#c9b89a", "henry": "#a9c48a", "ellie": "#e6c9d6"}[who]
        cv.drawRect(ph, fill("#000", shader=lin((0, -150), (0, 110), [shade(bgc, 1.1), bgc])))
        if who == "henry":
            figure(cv, 0, -30, 0.62, dict(who="henry", pose="bust", arms="none", smile=0.9, blink=0.0, t=0.0))
        elif who == "ellie":
            figure(cv, 0, -30, 0.62, dict(who="ellie", pose="bust", arms="none", smile=0.9, blink=0.0, t=0.0))
        elif who == "lily":
            PP.bust(cv, 0, -20, 0.6, dict(who="rose", smile=1.0, blink=0.0, t=0.0, turn=0.1,
                                          pal_force=dict(PP.ROSE, hair="#8b5a2b", hair_hi="#b8844c",
                                                         hair_sh="#5a3418", cloth="#e2788a", cloth_sh="#b85868",
                                                         cloth_hi="#f29aa8")), arms_pass="body")
        else:
            PP.bust(cv, 0, -24, 0.62, dict(who="tom", smile=0.8, blink=0.0, t=0.0, turn=-0.1,
                                           pal_force=dict(PP.TOM, hair="#6a5a4e", hair_hi="#8a7a6e",
                                                          hair_sh="#4a3e34", cloth="#4a6a8a", cloth_sh="#3a5470",
                                                          cloth_hi="#6a8aaa")), arms_pass="body")
        cv.restore()
        # masking-tape label, marker capitals
        cv.drawPath(rrect(-160, 120, 320, 70, 3), fill("#efe2b8", 0.95))
        f = PP._font(CF.HERS, 46)
        tw = f.measureText(label)
        sc = min(1.0, 300 / max(tw, 1))
        with Xf(cv, 0, 168, s=sc):
            cv.drawString(label, -tw / 2, 0, f, fill("#1c1c28"))
        if heart:
            CF.heart(cv, 150, 132, 22, "#c0303a", filled=True)
        cv.drawCircle(0, -176, 22, fill("#d04a4a"))       # the magnet
        cv.drawCircle(-6, -182, 7, fill("#ffffff", 0.5))


def fridge_item(peel=0.0, hand_k=0.0):
    """the fridge door, in world units: notes at the top, the family photos
    lower down (pan with the camera).  peel lifts HENRY's photo off, in his hand."""
    def item(cv, t):
        cv.drawRect(skia.Rect.MakeLTRB(-200, -1400, 1280, 3200), fill(FRIDGE, shader=lin((0, -1400), (1080, 3200),
                                                                                        ["#fbf9f3", FRIDGE,
                                                                                         "#dedad0"])))
        cv.drawPath(rrect(30, -1200, 40, 900, 18), fill("#d8d4ca"))           # the handle
        cv.drawPath(rrect(36, -1190, 12, 880, 6), fill("#ffffff", 0.7))
        sticky(cv, 560, -900, 330, ["KEYS", "are in the", "blue bowl", "by the door"], rot=-4, size=50, seed=11,
               heart=False)
        _key(cv, 690, -760, 1.0)
        sticky(cv, 230, -560, 270, ["Tablets", "with", "breakfast"], rot=5, col="#a8e0f0", size=42, seed=12)
        sticky(cv, 820, -430, 270, ["Lunch:", "soup in", "the blue pot"], rot=-6, col="#f8c0d0", size=40, seed=13)
        sticky(cv, 480, -250, 300, ["Lily visits", "on Sunday"], rot=3, size=44, seed=14, heart=True)
        cv.drawCircle(560, -1080, 20, fill("#3a7ac0"))
        cv.drawCircle(230, -700, 18, fill("#e0a020"))
        cv.drawCircle(820, -570, 18, fill("#4aa060"))
        polaroid(cv, 290, 200, 1.1, -5, "lily", "LILY - granddaughter")
        polaroid(cv, 790, 330, 1.1, 4, "david", "DAVID - your son")
        if peel < 1:
            lift = smooth(clamp(peel))
            px, py = lerp(540, 700, lift), lerp(860, 1000, lift)
            polaroid(cv, px, py, 1.2, lerp(-2, 14, lift), "henry", "HENRY - your husband", heart=True, lift=lift)
        else:
            px, py = 700, 1000
        if hand_k > 0:      # his hand at the photo's right edge, thumb on the front
            hk = smooth(clamp(hand_k))
            hx, hy = lerp(1300, px + 330, hk), lerp(1500, py + 260, hk)
            old_hand(cv, hx, hy, 1.0, -62, who="henry", side=1, curl=lerp(0.1, 0.45, hk), thumb=lerp(0.0, 0.9, hk),
                     sleeve="home", ring=False)
    return item


def _key(cv, x, y, s):
    with Xf(cv, x, y, s=s, rot=-30):
        cv.drawCircle(0, 0, 34, stroke("#b89a4a", 14))
        cv.drawLine(30, 0, 150, 0, stroke("#b89a4a", 14))
        cv.drawLine(120, 0, 120, 26, stroke("#b89a4a", 12))
        cv.drawLine(144, 0, 144, 20, stroke("#b89a4a", 12))


# ----------------------------------------------------------------- the notebook
NOTE_PAGES = [
    ("Date 1", ["She said yes."], None),
    ("Date 43", ["She laughed at", "my terrible joke."], None),
    ("Date 212", ["Rain. She shared", "her umbrella."], None),
    ("Date 388", ["She called me", "\"a charmer\"."], None),
    ("Date 560", ["She took", "my arm."], None),
    ("Date 907", ["She held", "my hand."], "heart"),
    ("Date 1,104", ["She fed", "the ducks with me."], None),
    ("Date 1,200", ["She said my suit", "was very smart."], None),
    ("Date 1,201", ["She remembered."], "tear"),
    ("Date 1,202", [], None),
]


def notebook_page(cv, x0, y0, w, h, page, progress=1e9, shaky=0.3, pressed=False):
    """one page: ruled paper, the date heading and the line, written on with
    `progress` characters; returns the pen tip"""
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x0 + w, y0 + h), fill("#f7f2e4"))
    for k in range(16):
        yy = y0 + 180 + k * 62
        if yy > y0 + h - 30:
            break
        cv.drawLine(x0 + 20, yy, x0 + w - 20, yy, stroke("#9fb6d6", 2, a=0.6))
    cv.drawLine(x0 + 110, y0, x0 + 110, y0 + h, stroke("#e29a9a", 2.4, a=0.7))
    head, lines, mark = NOTE_PAGES[page] if isinstance(page, int) else page
    cx = x0 + w / 2 + 40
    pen = PP.shaky_writing(cv, [head], cx, y0 + 230, _HAND, 92, "#1c2f6b", progress=progress, seed=page if
                           isinstance(page, int) else 0, shaky=shaky)
    left = progress - (len(head) + 1)
    if left > 0:
        cv.drawLine(cx - 150, y0 + 256, cx - 150 + 300 * clamp(left / 3), y0 + 256, stroke("#1c2f6b", 4, a=0.8))
    left -= 3
    if left > 0:
        pen = PP.shaky_writing(cv, lines, cx, y0 + 420, _HAND, 76, "#1c2f6b", progress=left, line_h=124,
                               seed=7 + (page if isinstance(page, int) else 0), shaky=shaky)
    done = left - sum(len(s) + 1 for s in lines)
    if mark == "heart" and done > 0:
        CF.heart(cv, cx + 230, y0 + 640, 30, "#c0303a", w=4, a=clamp(done / 3))
    if mark == "tear" and done > 0:
        cv.drawPath(ellipse(cx + 120, y0 + 560, 46, 34), fill("#9fb6d6", 0.35 * clamp(done / 3)))
        cv.drawPath(ellipse(cx + 120, y0 + 560, 46, 34), stroke("#7f9ac0", 2, a=0.35 * clamp(done / 3)))
    if pressed:
        with Xf(cv, x0 + w - 150, y0 + h - 220, rot=-30):
            rose(cv, 0, 0, 0.55, rot=0, R=dict(YELLOW_ROSE, petal="#e3bb5a", petal_sh="#c08a30", petal_hi="#f0d890",
                                            leaf="#6a7a4a", leaf_sh="#4a5a32", stem="#5a6a3a"))
    return pen


def notebook_item(page, progress=1e9, flip=0.0, next_page=None, hand=True, shaky=0.3, rose_on=False):
    """the notebook open on his kitchen table, the right-hand page filling the
    frame.  flip (0..1) turns the page over to next_page."""
    def item(cv, t):
        x0, y0, w, h = 110, 340, 900, 1240
        cv.drawRect(skia.Rect.MakeLTRB(-400, -400, 1500, 2400), fill("#7a5238"))     # the table
        for k in range(12):
            cv.drawLine(-400, -300 + 230 * k, 1500, -280 + 230 * k, stroke("#6a4630", 4, a=0.5))
        cv.drawPath(rrect(x0 - 140, y0 - 30, w + 180, h + 70, 16), fill("#000", 0.4, blur=24))
        cv.drawPath(rrect(x0 - 140, y0 - 20, w + 170, h + 40, 16), fill("#6a2a2a"))   # the cover
        for k in range(5):      # page edges
            cv.drawRect(skia.Rect.MakeLTRB(x0, y0 + 6 + k * 3, x0 + w + 10 - k * 2, y0 + h + 4 - k * 2),
                        fill(shade("#f7f2e4", 0.92 - 0.02 * k)))
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 130, y0, x0, y0 + h), fill("#efe8d6"))     # the left page's edge
        cv.drawRect(skia.Rect.MakeLTRB(x0 - 30, y0, x0 + 30, y0 + h), fill("#000", 0.12, blur=12))
        f = smooth(clamp(flip))
        under = next_page if (flip > 0 and next_page is not None) else None
        if under is not None:
            notebook_page(cv, x0, y0, w, h, under, progress=1e9 if flip < 1 else progress, shaky=shaky)
        pen = None
        if f < 1:
            cv.save()
            cv.translate(x0, 0)
            sx = math.cos(f * math.pi)
            if sx > 0:
                cv.scale(sx, 1.0)
                cv.translate(-x0, 0)
                pen = notebook_page(cv, x0, y0, w, h, page, progress=1e9 if flip > 0 else progress, shaky=shaky,
                                    pressed=rose_on)
                cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x0 + w, y0 + h), fill("#000", 0.25 * (1 - sx)))
            else:
                cv.scale(sx, 1.0)
                cv.translate(-x0, 0)
                cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x0 + w, y0 + h), fill("#efe8d6"))
                cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x0 + w, y0 + h), fill("#000", 0.2 * (1 + sx)))
            cv.restore()
        cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x0 + 40, y0 + h), fill("#000", 0.1, blur=10))
        if hand and pen is not None and flip == 0:
            px, py = pen
            # the pen and the hand that holds it
            pt = (px + 4, py - 6)
            wob = math.sin(t * 11) * 3
            old_hand(cv, pt[0] + 250 + wob, pt[1] + 470, 1.2, -30, who="henry", side=1, curl=0.62, thumb=0.75,
                     sleeve="home", ring=False)
            cv.drawLine(pt[0], pt[1], pt[0] + 170, pt[1] + 270, stroke("#14141f", 16, cap="round"))
            cv.drawLine(pt[0] + 60, pt[1] + 96, pt[0] + 150, pt[1] + 240, stroke("#5a5a7a", 3, a=0.6))
            cv.drawLine(pt[0], pt[1], pt[0] + 16, pt[1] + 26, stroke("#c9a24e", 7, cap="round"))
    return item


def _hand_pt(x, y, s, rot, side, lx, ly):
    """a point given in old_hand's local units -> screen"""
    r = math.radians(rot)
    px, py = lx * side * s, ly * s
    return (x + px * math.cos(r) - py * math.sin(r), y + px * math.sin(r) + py * math.cos(r))


def ring_item(k, t0=0.0):
    """her hands in her lap, the left on top: the wedding ring catches the
    light as her fingers close a little"""
    def item(cv, t):
        u = smooth(clamp(k))
        old_hand(cv, 860, 1420, 1.8, -64, who="ellie", side=1, curl=0.3, sleeve="lilac", ring=False)
        x, y, s, rot = 300, 1180, 2.0, 74
        old_hand(cv, x, y, s, rot, who="ellie", side=-1, curl=lerp(0.12, 0.3, u), sleeve="lilac", ring=True)
        rx, ry = _hand_pt(x, y, s, rot, -1, 22, -200)
        a = 0.5 + 0.5 * math.sin((t - t0) * 2.0)
        cv.drawCircle(rx - 8 + 16 * a, ry - 8, 10, fill("#fff6c8", 0.5 + 0.4 * a, blur=4))
        cv.drawCircle(rx - 8 + 16 * a, ry - 8, 4, fill("#ffffff", 0.9))
    return item


def bench_wood_bg(cv, t):
    """bench slats seen from above, for close-ups of the hands"""
    for k in range(6):
        y0 = 200 + 300 * k
        cv.drawRect(skia.Rect.MakeLTRB(-50, y0, W + 50, y0 + 250), fill(WOOD, shader=lin((0, y0), (0, y0 + 250),
                                                                                       [shade(WOOD, 1.1),
                                                                                        shade(WOOD, 0.85)])))
        for g in range(5):
            cv.drawLine(-50, y0 + 40 + 40 * g, W + 50, y0 + 50 + 40 * g, stroke(shade(WOOD, 0.75), 3, a=0.5))


def hands_item(k, t0=0.0, squeeze=0.0):
    """his hand on the bench; hers comes in from below-left and rests across it"""
    def item(cv, t):
        old_hand(cv, 980, 1260, 1.6, -96, who="henry", side=1, curl=0.14 + 0.1 * squeeze, sleeve="suit", ring=True)
        kk = smooth(clamp(k))
        old_hand(cv, lerp(420, 685, kk), lerp(1900, 1370, kk), 1.5, lerp(20, 30, kk), who="ellie", side=-1,
                 curl=lerp(0.2, 0.5, kk) + 0.08 * squeeze, sleeve="lilac", ring=True)
    return item
