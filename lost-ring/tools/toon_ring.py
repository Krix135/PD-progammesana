"""Sets, characters and props for "The Lost Ring" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of The Umbrella Girl, The
Paper Planes and The First Date (it reuses their renderer, faces, hands and
handwriting).  New here:

  people   Walter (70s: a waxed olive jacket over a cream jumper, a tweed flat
           cap, a short white beard, headphones, his metal detector and sand
           scoop), full length (walking, sweeping, kneeling) and from behind;
           Annie (his wife: at 24 in 1986, and from behind at 60-something on
           the sea wall); the narrator (17, a yellow hoodie) and her friends,
           from the waist up at the promenade railing or from behind; young
           Walter in 1986
  sets     beach()   on the sand, looking out to sea: the headland and its
                     lighthouse, the sea, breaking waves and swash, wet and dry
                     sand, a groyne, gulls; in every light (dawn, morning,
                     summer, golden, grey, winter, rain, the storm at night,
                     the morning after it with the beach stripped)
           wall()    from the promenade, over the sea wall's coping, out to sea
           prom()    from the sand, up at the promenade railing (the teens)
           close-ups (render_close from The First Date): the coil over the
                     sand, the detector's meter, finds in an old palm, the
                     bucket, digging hands, the ring in the sand, the ring held
                     up, the engraving, the chain, the mugs on the wall, her
                     hand in the surf in 1986

Units: figures are drawn in "figure units" around the face centre (face about
130 tall, standing feet at +1050); sets are in world pixels at the default
camera, with the horizon at HZ.
"""
import math
import os
import sys

import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
UG = os.path.abspath(os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
PPT = os.path.abspath(os.path.join(HERE, "..", "..", "paper-planes", "tools"))
FDT = os.path.abspath(os.path.join(HERE, "..", "..", "first-date", "tools"))
for p in (UG, PPT, FDT):
    if p not in sys.path:
        sys.path.insert(0, p)

import toon_chars as C  # noqa: E402
import toon_date as D  # noqa: E402
import toon_planes as PP  # noqa: E402
from toon_gfx import (W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out, ellipse, fill, hash01, lerp, lin,  # noqa: E402
                      mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

_P = PP._P

# ================================================================= light
LIGHT = {
    "dawn": dict(sky_top="#5b6aa0", sky_bot="#f6b88c", amb=(1.0, 0.9, 0.86), key="#ffb47c", key_k=0.45,
                 haze="#f0b594", sea_far="#a092b2", sea_near="#45607f", sea_line="#d1a3a2", foam="#fde9df",
                 sand="#d9c0a3", sand_lo="#b99d81", wet="#94838c", wet_hi="#f4bc93", far="#5d5570",
                 far_hi="#867b94", grass="#8a8f5a", sun_col="#ffd4a2", cloud="#f4c4b1"),
    "morning": dict(sky_top="#7eaedc", sky_bot="#f3e6d1", amb=(1.0, 0.98, 0.95), key="#fff0d0", key_k=0.35,
                    haze="#eef0ea", sea_far="#82b3cf", sea_near="#3d7c9e", sea_line="#acd3e4", foam="#ffffff",
                    sand="#ead6b4", sand_lo="#d1b78e", wet="#b3a28b", wet_hi="#e7eff3", far="#7b9a86",
                    far_hi="#9ab59f", grass="#97a25e", sun_col="#fff4d8", cloud="#ffffff"),
    "summer": dict(sky_top="#4c95d6", sky_bot="#cfe6f1", amb=(1.0, 1.0, 0.98), key="#fff6dc", key_k=0.32,
                   haze="#e0f0f4", sea_far="#5fa8cf", sea_near="#2a789e", sea_line="#a2d7ea", foam="#ffffff",
                   sand="#f0dcb4", sand_lo="#dbc18f", wet="#bdac8d", wet_hi="#e0f2fa", far="#6f9a74",
                   far_hi="#90b892", grass="#9aa95a", sun_col="#fffbe6", cloud="#ffffff"),
    "golden": dict(sky_top="#d79563", sky_bot="#fbdca6", amb=(1.0, 0.93, 0.82), key="#ffc56a", key_k=0.45,
                   haze="#ffdca0", sea_far="#e6b27c", sea_near="#6b7886", sea_line="#f6cf92", foam="#fff1d8",
                   sand="#efcf9c", sand_lo="#cfa974", wet="#a68d76", wet_hi="#ffd99c", far="#9a7a5e",
                   far_hi="#c09a72", grass="#a69a52", sun_col="#fff0b0", cloud="#ffe3ba"),
    "grey": dict(sky_top="#7a8591", sky_bot="#c3c8cc", amb=(0.84, 0.87, 0.91), key="#dfe5ea", key_k=0.06,
                 haze="#b3b9bf", sea_far="#8c979f", sea_near="#4f5d68", sea_line="#a6b0b7", foam="#e6eaed",
                 sand="#c9bfae", sand_lo="#aa9f8e", wet="#8b8780", wet_hi="#c7ccd0", far="#6c7378", far_hi="#878e92",
                 grass="#7d8160", sun_col="#eef0f2", cloud="#d3d7da"),
    "rain": dict(sky_top="#56606b", sky_bot="#9aa3aa", amb=(0.72, 0.76, 0.82), key="#c8d2dc", key_k=0.04,
                 haze="#8e979f", sea_far="#6f7a83", sea_near="#38434d", sea_line="#8b969e", foam="#d5dbe0",
                 sand="#a99f90", sand_lo="#8c8274", wet="#706c67", wet_hi="#a9b1b8", far="#4f565c", far_hi="#666e74",
                 grass="#666b4e", sun_col="#e0e4e8", cloud="#a6adb3"),
    "winter": dict(sky_top="#9db0c6", sky_bot="#e9eef3", amb=(0.93, 0.96, 1.0), key="#ffffff", key_k=0.15,
                   haze="#e4e9ef", sea_far="#9fb3c2", sea_near="#5d7587", sea_line="#c4d2dc", foam="#f4f8fb",
                   sand="#e8ecf0", sand_lo="#cdd5de", wet="#9a9a98", wet_hi="#dde5ec", far="#a2adb6",
                   far_hi="#c4ccd3", grass="#b9bca4", sun_col="#ffffff", cloud="#f4f6f8"),
    "storm": dict(sky_top="#1a2231", sky_bot="#45526a", amb=(0.58, 0.63, 0.74), key="#a8b8d8", key_k=0.12,
                  haze="#3e4a5c", sea_far="#3a4758", sea_near="#1d2835", sea_line="#5d6e84", foam="#dde6ef",
                  sand="#5d5c59", sand_lo="#454440", wet="#3d424a", wet_hi="#6c7890", far="#161b25",
                  far_hi="#252c38", grass="#2a2e26", sun_col="#e8eeff", cloud="#4a5568"),
    "after": dict(sky_top="#8695b3", sky_bot="#f6d3b3", amb=(0.97, 0.93, 0.9), key="#ffcf9e", key_k=0.4,
                  haze="#efcdb5", sea_far="#a0a8bc", sea_near="#4d6077", sea_line="#cab8b9", foam="#f7ede7",
                  sand="#c6aa8b", sand_lo="#a5896c", wet="#847462", wet_hi="#f5caa4", far="#6b6777",
                  far_hi="#8c8699", grass="#8a8a5c", sun_col="#ffe3ba", cloud="#f8dccc"),
}
STORMY = ("storm",)


def light(tod):
    """'dawn' or ('grey', 'golden', k) -> a palette dict"""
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


def tod_name(tod):
    if isinstance(tod, str):
        return tod
    if isinstance(tod, tuple):
        return tod[0] if len(tod) == 1 or tod[2] < 0.5 else tod[1]
    return "custom"


# ================================================================= palettes
WALTER = dict(D.HENRY, skin="#ecc0a3", skin_sh="#cd9c81", skin_dk="#ab7c63", blush="#e0948a",
              hair="#ecebe7", hair_hi="#ffffff", hair_sh="#b3ada5", brow="#e4e0da", tash="#efede9",
              tash_sh="#bdb7ae", iris_top="#2a3a4a", iris_bot="#6d8aa0",
              jacket="#5d6847", jacket_sh="#444d33", jacket_hi="#7a8660", collar="#6a4a30",
              sweater="#e8dfcb", sweater_sh="#cbbfa6", trousers="#5b5d62", trousers_sh="#45474b",
              shoe="#4a3324", shoe_hi="#6e5040", cap="#7a6a54", cap_sh="#5c4f3e",
              cloth="#5d6847", cloth_sh="#444d33")
ANNIE_OLD = dict(D.ELLIE, hair="#d9d6d2", hair_hi="#f6f4f0", hair_sh="#a9a39c", cloth="#b8474c", cloth_sh="#8c3338",
                 cloth_hi="#d3696b")
ANNIE = dict(PP.ROSE, hair="#c9874a", hair_hi="#e8b070", hair_sh="#8a5528", brow="#9a6236",
             iris_top="#2c3a2a", iris_bot="#6f8a5a", dress="#f2c84b", dress_sh="#d4a72c", dress_hi="#fbe08a")
WAL_Y = dict(PP.TOM, hair="#3b2617", hair_hi="#6e4a30", hair_sh="#20130a", brow="#2e1d11", skin="#eab99a",
             skin_sh="#c9967a", shirt="#f4f4f0", shirt_sh="#d3d3cc")
NAR = dict(C.MAYA, hair="#2f1d16", hair_hi="#5f3d2b", hair_sh="#1a0f0a", hood="#f0b62d", hood_sh="#c98f18",
           hood_hi="#fbd36a", string="#f7f2e6")
TEEN1 = dict(C.BOY, skin="#e8bd9a", hair="#5a3a22", hair_hi="#8a6040", hair_sh="#3a2414", brow="#4a3018",
             hood="#3f5f8f", hood_sh="#2d4670", hood_hi="#5f80b0", string="#e6e6e6", cap="#c0392b",
             cap_sh="#922a1f")
TEEN2 = dict(C.BOY, skin="#c99872", skin_sh="#a8775a", skin_dk="#8c6048", hair="#151515", hair_hi="#3c3c44",
             hair_sh="#050505", brow="#151515", hood="#4d7d5b", hood_sh="#365c42", hood_hi="#6f9c7c",
             string="#e6e6e6")
TEEN3 = dict(C.MAYA, hair="#d9b46a", hair_hi="#f2d79a", hair_sh="#a8823e", brow="#a8823e", hood="#c46a8a",
             hood_sh="#9c4c6a", hood_hi="#de8eaa", string="#f7f2e6")
GOLD, GOLD_SH, GOLD_HI = "#e0b23e", "#a87a1c", "#fff2b0"
MUG_HERS, MUG_HIS = "#c0392b", "#2f5f8f"


# ================================================================= the metal detector
def detector(cv, grip, coil, s, P=None, coil_tilt=0.0, lit_k=0.0, t=0.0):
    """the detector from the front: grip (hand) and coil centre in canvas px.
    s = px per figure unit.  lit_k lights the meter's LEDs (0..1)."""
    gx, gy = grip
    cx, cy = coil
    vx, vy = cx - gx, cy - gy
    L = math.hypot(vx, vy) + 1e-6
    ux, uy = vx / L, vy / L
    # the shaft and its coiled cable
    cv.drawLine(gx - ux * 150 * s, gy - uy * 150 * s, cx - ux * 30 * s, cy - uy * 30 * s, stroke("#2a2c30", 11 * s))
    cv.drawLine(gx - ux * 150 * s, gy - uy * 150 * s, cx - ux * 30 * s, cy - uy * 30 * s,
                stroke("#8a9098", 4 * s, a=0.6))
    for i in range(14):
        u = 0.1 + 0.8 * i / 13
        px, py = gx + vx * u, gy + vy * u
        cv.drawLine(px - uy * 8 * s, py + ux * 8 * s, px + uy * 8 * s, py - ux * 8 * s, stroke("#111214", 2.6 * s))
    # the armrest cuff, up behind the forearm
    ax, ay = gx - ux * 150 * s, gy - uy * 150 * s
    cv.drawPath(ellipse(ax, ay, 22 * s, 12 * s), fill("#1c1d20"))
    # the control box just below the hand, with its meter
    bx, by = gx + ux * 46 * s, gy + uy * 46 * s
    with Xf(cv, bx, by, rot=math.degrees(math.atan2(uy, ux)) - 90):
        cv.drawPath(rrect(-24 * s, -20 * s, 48 * s, 40 * s, 6 * s), fill("#23252a"))
        cv.drawPath(rrect(-17 * s, -13 * s, 34 * s, 14 * s, 3 * s), fill(mix("#2b3a2e", "#9cff7a", lit_k)))
        for k in range(4):
            on = lit_k > k / 4
            cv.drawCircle((-12 + 8 * k) * s, 10 * s, 2.6 * s, fill("#ff5040" if (on and k == 3) else
                                                                  ("#7cff6a" if on else "#3a3c40")))
    # the coil: a flat ellipse on the sand (in perspective), black rim, open centre
    rx, ry = 92 * s, (26 + 30 * coil_tilt) * s
    cv.drawPath(ellipse(cx, cy + 8 * s, rx * 1.05, ry * 0.8), fill("#000", 0.25, blur=6 * s))
    cv.drawPath(ellipse(cx, cy, rx, ry), stroke("#1a1b1e", 16 * s))
    cv.drawPath(ellipse(cx, cy - 2 * s, rx, ry), stroke("#3a3d44", 5 * s, a=0.8))
    cv.drawLine(cx - rx * 0.7, cy, cx + rx * 0.7, cy, stroke("#1a1b1e", 8 * s))
    cv.drawLine(cx, cy - 14 * s, cx, cy + 4 * s, stroke("#1a1b1e", 12 * s))


def scoop(cv, top, s, rot=0.0):
    """the long-handled sand scoop (a perforated basket), hanging from his hand"""
    x, y = top
    with Xf(cv, x, y, rot=rot):
        cv.drawLine(0, 0, 0, 300 * s, stroke("#8a6a44", 10 * s))
        cv.drawLine(0, 0, 0, 300 * s, stroke("#b08a5a", 4 * s, a=0.6))
        bk = poly([(-42 * s, 290 * s), (42 * s, 290 * s), (34 * s, 370 * s), (-34 * s, 370 * s)])
        cv.drawPath(bk, fill("#9aa1a8"))
        for i in range(5):
            for j in range(3):
                cv.drawCircle((-26 + 13 * i) * s, (306 + 22 * j) * s, 3.4 * s, fill("#4a4e54"))
        cv.drawPath(bk, stroke("#6c737a", 2.5 * s))


# ================================================================= Walter
def _walter_legs(cv, c, s, P, pose, dx, ph=0.0, bob=0.0):
    if pose == "kneel":
        for sd in (-1, 1):
            th = poly([_P(c, s, sd * 10 + dx, 470), _P(c, s, sd * 112 + dx, 470), _P(c, s, sd * 100 + dx, 690),
                       _P(c, s, sd * 22 + dx, 690)])
            cv.drawPath(th, fill(P["trousers"], shader=lin(_P(c, s, 0, 470), _P(c, s, 0, 700),
                                                           [P["trousers_sh"], P["trousers"]])))
            cv.drawPath(ellipse(*_P(c, s, sd * 62 + dx, 692), 50 * s, 22 * s), fill(P["trousers"]))
            cv.drawPath(ellipse(*_P(c, s, sd * 62 + dx, 700), 54 * s, 10 * s), fill("#5a4a3a", 0.55))
        return
    for sd in (-1, 1):
        sw = math.sin(ph * math.pi + (0 if sd < 0 else math.pi)) if pose == "walk" else 0.0
        lift = max(0.0, sw) * 26
        foot_y = 1020 - lift
        leg = poly([_P(c, s, sd * 8 + dx, 470 + bob), _P(c, s, sd * 110 + dx, 470 + bob),
                    _P(c, s, sd * 74 + dx, foot_y), _P(c, s, sd * 18 + dx, foot_y)])
        cv.drawPath(leg, fill(P["trousers"], shader=lin(_P(c, s, sd * 100 + dx, 0), _P(c, s, sd * 10 + dx, 0),
                                                        [P["trousers_sh"], P["trousers"]])))
        cv.drawLine(*_P(c, s, sd * 50 + dx, 520), *_P(c, s, sd * 46 + dx, foot_y - 10),
                    stroke(P["trousers_sh"], 2 * s, a=0.6))
        # walking boots
        bt = skia.Path()
        bt.addOval(skia.Rect.MakeLTRB(*_P(c, s, sd * 14 + dx - 34, foot_y - 14), *_P(c, s, sd * 82 + dx + 14,
                                                                                         foot_y + 40)))
        cv.drawPath(bt, fill(P["shoe"]))
        cv.drawPath(rrect(*_P(c, s, sd * 16 + dx - 30, foot_y - 36), 86 * s, 34 * s, 10 * s), fill(shade(P["shoe"], 1.1)))
        cv.drawPath(ellipse(*_P(c, s, sd * 46 + dx, foot_y + 4), 18 * s, 5 * s), fill(P["shoe_hi"], 0.6))


def _walter_torso(cv, c, s, P, dx, by, bot=540, chain=0.0, glint=0.0, t=0.0):
    sw = 1.14
    pts = [(-30 + dx, 86 + by), (-88 * sw + dx, 104 + by), (-124 * sw + dx, 160), (-134 * sw + dx, bot),
           (134 * sw + dx, bot), (124 * sw + dx, 160), (88 * sw + dx, 104 + by), (30 + dx, 86 + by)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(P["jacket"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, bot),
                                                   [P["jacket_hi"], P["jacket"], P["jacket_sh"]])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    vb = 270
    V = poly([_P(c, s, -44 + dx, 86 + by), _P(c, s, 44 + dx, 86 + by), _P(c, s, 12 + dx, vb), _P(c, s, -12 + dx, vb)])
    cv.drawPath(V, fill(P["sweater"]))
    for k in range(9):        # cable knit
        xx = -36 + 9 * k
        cv.drawLine(*_P(c, s, xx + dx, 120), *_P(c, s, xx * 0.4 + dx, vb), stroke(P["sweater_sh"], 1.6 * s, a=0.5))
    cv.drawPath(rrect(*_P(c, s, -36 + dx, 76 + by), 72 * s, 30 * s, 14 * s), fill(P["sweater"]))  # roll neck
    cv.drawPath(rrect(*_P(c, s, -36 + dx, 76 + by), 72 * s, 30 * s, 14 * s), stroke(P["sweater_sh"], 2 * s))
    if chain > 0:             # the ring on its chain, at his heart
        ry = lerp(150, 200, chain)
        ch = skia.Path()
        ch.moveTo(*_P(c, s, -30 + dx, 98 + by))
        ch.quadTo(*_P(c, s, -16 + dx, ry - 6), *_P(c, s, dx, ry - 12))
        ch.quadTo(*_P(c, s, 16 + dx, ry - 6), *_P(c, s, 30 + dx, 98 + by))
        cv.drawPath(ch, stroke("#c9a646", 2.4 * s))
        rx, ryy = _P(c, s, dx, ry)
        cv.drawPath(ellipse(rx, ryy, 10 * s, 12 * s), stroke(GOLD_SH, 6 * s))
        cv.drawPath(ellipse(rx, ryy, 10 * s, 12 * s), stroke(GOLD, 4 * s))
        cv.drawPath(ellipse(rx - 3 * s, ryy - 6 * s, 4 * s, 2 * s), fill(GOLD_HI, 0.9))
        if glint > 0:
            g = glint * (0.6 + 0.4 * math.sin(t * 5))
            cv.drawCircle(rx + 5 * s, ryy - 7 * s, 30 * s, fill("#fff3c4", 0.5 * g, blur=12 * s))
            for a in (0, 90):
                with Xf(cv, rx + 5 * s, ryy - 7 * s, rot=a + 20):
                    cv.drawLine(-26 * s * g, 0, 26 * s * g, 0, stroke("#fffbe8", 2.0 * s, a=0.9 * g))
    for sd in (-1, 1):         # the open jacket fronts and the zip
        e = skia.Path()
        e.moveTo(*_P(c, s, sd * 44 + dx, 88 + by))
        e.lineTo(*_P(c, s, sd * 12 + dx, vb + 2))
        cv.drawPath(e, stroke(P["jacket_sh"], 6 * s))
    cv.drawLine(*_P(c, s, dx, vb), *_P(c, s, dx + 2, bot), stroke("#2e3324", 4 * s))
    for k in range(int((bot - vb) / 12)):
        y = vb + 6 + 12 * k
        cv.drawLine(*_P(c, s, dx - 3, y), *_P(c, s, dx + 5, y), stroke("#8f8a6a", 1.2 * s, a=0.7))
    for sd in (-1, 1):         # flap pockets
        cv.drawPath(rrect(*_P(c, s, sd * 62 + dx - (52 if sd > 0 else 0), 380), 52 * s, 64 * s, 6 * s),
                    stroke(P["jacket_sh"], 2.4 * s, a=0.8))
        cv.drawPath(rrect(*_P(c, s, sd * 62 + dx - (56 if sd > 0 else -4), 372), 56 * s, 18 * s, 4 * s),
                    fill(P["jacket_sh"]))
        f = skia.Path()
        f.moveTo(*_P(c, s, sd * 100 + dx, 170))
        f.quadTo(*_P(c, s, sd * 90 + dx, 270), *_P(c, s, sd * 108 + dx, 350))
        cv.drawPath(f, stroke(P["jacket_sh"], 2 * s, a=0.5))
        cv.drawPath(ellipse(*_P(c, s, sd * 70 + dx, 210), 18 * s, 60 * s), fill(P["jacket_hi"], 0.18, blur=10 * s))
    cv.restore()
    for sd in (-1, 1):         # the corduroy collar
        cp = poly([_P(c, s, sd * 32 + dx, 80 + by), _P(c, s, sd * 90 + dx, 100 + by), _P(c, s, sd * 74 + dx, 146 + by),
                   _P(c, s, sd * 42 + dx, 116 + by)])
        cv.drawPath(cp, fill(P["collar"]))
        for k in range(4):
            cv.drawLine(*_P(c, s, sd * (40 + 10 * k) + dx, 90 + by + 3 * k), *_P(c, s, sd * (46 + 9 * k) + dx, 124 + by),
                        stroke(shade(P["collar"], 0.8), 1.2 * s, a=0.7))


def _beard(cv, c, s, P, st):
    turn = st.get("turn", 0.0)
    dx = turn * 13
    k = 1 - 0.0
    pts = [(-52, -2), (-56, 26), (-46, 56), (-26, 76), (0, 84), (26, 76), (46, 56), (56, 26), (52, -2),
           (44, 18), (34, 44), (16, 54), (0, 56), (-16, 54), (-34, 44), (-44, 18)]
    out = []
    for x, y in pts:
        kk = 1 - (x / 58.0) ** 2
        out.append(_P(c, s, x * k + dx * kk + turn * 6 * kk, y))
    b = spline(out, tension=0.45)
    cv.drawPath(b, fill(P["hair"], 0.96, shader=lin(_P(c, s, 0, 0), _P(c, s, 0, 86), [P["hair_hi"], P["hair"],
                                                                                    P["hair_sh"]])))
    for i in range(26):
        u = hash01(i, 71)
        x = -46 + 92 * u
        y0 = 30 + 40 * (1 - abs(x) / 50) * hash01(i, 72)
        cv.drawLine(*_P(c, s, x + dx, y0), *_P(c, s, x * 1.04 + dx, y0 + 10), stroke(P["hair_sh"], 1.1 * s, a=0.45))


def _phones(cv, c, s, st, where="on"):
    turn = st.get("turn", 0.0)
    dx = turn * 10
    if where == "on":
        band = skia.Path()
        band.moveTo(*_P(c, s, -62 + dx * 0.4, 0))
        band.cubicTo(*_P(c, s, -66 + dx, -110), *_P(c, s, 66 + dx, -110), *_P(c, s, 62 + dx * 0.4, 0))
        cv.drawPath(band, stroke("#1b1c20", 9 * s))
        cv.drawPath(band, stroke("#4a4d55", 3 * s, a=0.7))
        for sd in (-1, 1):
            cv.drawPath(rrect(*_P(c, s, sd * 64 - 13 + dx * 0.4, -14), 26 * s, 44 * s, 12 * s), fill("#1b1c20"))
            cv.drawPath(rrect(*_P(c, s, sd * 64 - 8 + dx * 0.4, -8), 10 * s, 30 * s, 5 * s), fill("#3a3d44"))
    else:     # round his neck
        for sd in (-1, 1):
            cv.drawPath(rrect(*_P(c, s, sd * 50 - 15 + dx * 0.6, 80), 30 * s, 40 * s, 12 * s), fill("#1b1c20"))
        b = skia.Path()
        b.moveTo(*_P(c, s, -50 + dx * 0.6, 96))
        b.quadTo(*_P(c, s, dx * 0.6, 136), *_P(c, s, 50 + dx * 0.6, 96))
        cv.drawPath(b, stroke("#1b1c20", 7 * s))


def _walter_cap(cv, c, s, P, st):
    turn = st.get("turn", 0.0)
    dx = turn * 10
    cap = skia.Path()
    cap.moveTo(*_P(c, s, -62 + dx * 0.5, -42))
    cap.cubicTo(*_P(c, s, -66 + dx, -112), *_P(c, s, 52 + dx, -118), *_P(c, s, 66 + dx * 0.5, -50))
    cap.close()
    cv.drawPath(cap, fill(P["cap"], shader=lin(_P(c, s, 0, -118), _P(c, s, 0, -40), [shade(P["cap"], 1.15), P["cap"]])))
    for k in range(7):   # tweed flecks and the panel seams
        cv.drawLine(*_P(c, s, -52 + 17 * k + dx, -100 + abs(k - 3) * 7), *_P(c, s, -46 + 17 * k + dx, -54),
                    stroke(P["cap_sh"], 1.3 * s, a=0.5))
    br = skia.Path()     # the peak, toward us
    br.moveTo(*_P(c, s, -58 + dx * 0.6, -46))
    br.cubicTo(*_P(c, s, -40 + dx, -24), *_P(c, s, 44 + dx, -24), *_P(c, s, 64 + dx * 0.6, -48))
    br.cubicTo(*_P(c, s, 40 + dx, -40), *_P(c, s, -36 + dx, -40), *_P(c, s, -58 + dx * 0.6, -46))
    cv.drawPath(br, fill(P["cap_sh"]))
    cv.drawPath(ellipse(*_P(c, s, dx, -30), 50 * s, 8 * s), fill("#000", 0.18, blur=5 * s))


def _walter_arms(cv, c, s, P, st, dx, by, front=True):
    """arms: 'side' | 'detector' (sweeping; sweep -1..1) | 'phones' (both hands
    at his ears) | 'dig' (both hands down at the sand, kneeling) | 'ring_up'
    (holding the ring up to his eyes) | 'heart' (a hand flat on his chest) |
    'mug' | 'wave'.  holding: callable(cv, x, y, rot, s)."""
    arms = st.get("arms", "side")
    k = clamp(st.get("k", 1.0))
    t = st.get("t", 0.0)
    sl, sl_sh, cuff = P["jacket"], P["jacket_sh"], P["jacket_sh"]
    sw = 1.14
    L = (-100 * sw + dx, 150 + by)
    R = (100 * sw + dx, 150 + by)
    arm = PP._arm
    age = 1.0
    if arms == "side":
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 146 + dx, 330), (sd * 140 + dx, 486), P, sl, sl_sh, cuff, age,
                hand_rot=180 + sd * 6, open_k=0.2, ring=sd > 0, flip=sd > 0)
        return
    if arms == "detector":
        sweep = st.get("sweep", math.sin(t * 2 * math.pi * 0.5))
        ground = st.get("ground", 1100)          # how far down the coil is (figure units)
        hd = (-150 + dx + 18 * sweep, 470)
        coil = _P(c, s, -40 + dx + 150 * sweep, ground)
        grip = _P(c, s, *hd)
        detector(cv, grip, coil, s, coil_tilt=0.0, lit_k=st.get("meter", 0.25))
        arm(cv, c, s, L, (-160 + dx, 320), hd, P, sl, sl_sh, cuff, age, hand_rot=200, open_k=0.1)
        # the left hand (screen right) carries the scoop
        arm(cv, c, s, R, (150 + dx, 330), (146 + dx, 480), P, sl, sl_sh, cuff, age, hand_rot=174, open_k=0.1,
            ring=True, flip=True)
        if st.get("scoop", True):
            scoop(cv, _P(c, s, 150 + dx, 500), s, rot=-4)
        return
    if arms == "phones":
        u = smooth(k)
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * lerp(146, 120, u) + dx, lerp(330, 170, u)), (sd * lerp(140, 70, u) + dx,
                                                                                  lerp(486, 10, u)),
                P, sl, sl_sh, cuff, age, hand_rot=sd * lerp(-180, -20, u), open_k=0.3, ring=sd > 0, flip=sd > 0)
        return
    if arms == "dig":
        scoop_k = st.get("scoop_k", 0.0)
        for sd, shp in ((-1, L), (1, R)):
            ph = math.sin(t * 7 + (0 if sd < 0 else 1.7)) * scoop_k
            arm(cv, c, s, shp, (sd * 150 + dx, 340 + 20 * ph), (sd * 70 + dx, 620 + 30 * ph), P, sl, sl_sh, cuff, age,
                hand_rot=sd * -160, open_k=0.5, ring=sd > 0, flip=sd > 0)
        return
    if arms == "ring_up":
        u = smooth(k)
        hd = (lerp(60, 34, u) + dx, lerp(300, 30, u))
        arm(cv, c, s, L, (-150 + dx, 340), (-60 + dx, lerp(320, 120, u)), P, sl, sl_sh, cuff, age, hand_rot=60,
            open_k=0.3)
        arm(cv, c, s, R, (lerp(150, 130, u) + dx, lerp(330, 220, u)), hd, P, sl, sl_sh, cuff, age, hand_rot=-14,
            open_k=0.05, ring=True, flip=True)
        if st.get("holding"):
            st["holding"](cv, *_P(c, s, hd[0] - 10, hd[1] - 66), 0, s)
        return
    if arms == "heart":
        u = smooth(k)
        arm(cv, c, s, L, (-150 + dx, 330), (-144 + dx, 486), P, sl, sl_sh, cuff, age, hand_rot=186, open_k=0.2)
        arm(cv, c, s, R, (lerp(146, 120, u) + dx, lerp(330, 300, u)), (lerp(140, 20, u) + dx, lerp(486, 236, u)), P,
            sl, sl_sh, cuff, age, hand_rot=lerp(174, -60, u), open_k=lerp(0.2, 0.6, u), ring=True, flip=True)
        return
    if arms == "mug":
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 128 + dx, 330), (sd * 30 + dx, 300), P, sl, sl_sh, cuff, age,
                hand_rot=sd * -60, open_k=0.2, ring=sd > 0, flip=sd > 0)
        mug(cv, *_P(c, s, dx, 250), s * 1.1, MUG_HIS, steam=st.get("steam", 0.6), t=t)
        return
    if arms == "wave":
        wv = math.sin(t * 2 * math.pi * 1.4) * 16
        arm(cv, c, s, L, (-146 + dx, 330), (-140 + dx, 486), P, sl, sl_sh, cuff, age, hand_rot=186, open_k=0.2)
        arm(cv, c, s, R, (170 + dx, 120), (150 + dx, -40), P, sl, sl_sh, cuff, age, hand_rot=wv, open_k=1.0,
            ring=True, flip=True)
        return


def walter(cv, x, y, s, st):
    """Walter, face centre at (x, y), s px per unit.
    st: pose ('stand'|'walk'|'kneel'), phase (walk), arms (see _walter_arms),
    sweep, cap (True), phones ('on'|'neck'|None), chain (0..1: the ring on
    his chest), glint, plus face keys (turn, look, lookv, smile, mouth, brow,
    brow_up, tear, drop, blink, eyes_closed)."""
    P = dict(WALTER)
    P.update(st.get("pal_over", {}))
    t = st.get("t", 0.0)
    c = (x, y)
    st = dict(st)
    st.setdefault("blink", blink_curve(t, 2.7))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    pose = st.get("pose", "stand")
    turn = st.get("turn", 0.0)
    dx = turn * 10
    ph = st.get("phase", 0.0)
    bob = abs(math.sin(ph * math.pi)) * 6 if pose == "walk" else 0.0
    by = math.sin(2 * math.pi * t / 4.4) * 1.4 + bob * 0.5
    if pose in ("stand", "walk", "kneel"):
        _walter_legs(cv, c, s, P, pose, dx * 0.3, ph, bob)
    cv.drawPath(rrect(*_P(c, s, -15 + dx * 0.6, 46), 30 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
    _walter_torso(cv, c, s, P, dx, by, bot=560 if pose != "kneel" else 500, chain=st.get("chain", 0.0),
                  glint=st.get("glint", 0.0), t=t)
    if st.get("phones") == "neck":
        _phones(cv, c, s, st, "neck")
    C.head(cv, c, s, P, st, female=False)
    PP._wrinkles(cv, c, s, P, st, False)
    PP._hair_m(cv, c, s, P, st, 1.0)
    _beard(cv, c, s, P, st)
    D._moustache(cv, c, s, P, st)
    D._bushy_brows(cv, c, s, P, st)
    if st.get("cap", True):
        _walter_cap(cv, c, s, P, st)
    if st.get("phones") == "on":
        _phones(cv, c, s, st, "on")
    if st.get("tear", 0.0) > 0.4:
        D._tear_track(cv, c, s, st)
    if st.get("drop") is not None:
        k = clamp(st["drop"])
        x2, y2 = _P(c, s, -26 + turn * 13, 14 + 46 * ease_io(k))
        cv.drawPath(ellipse(x2, y2, 3.2 * s, 4.4 * s), fill("#e8f6ff", 0.85 * (1 - 0.6 * k)))
        cv.drawCircle(x2 - 1 * s, y2 - 1.5 * s, 1.2 * s, fill("#ffffff", 0.9 * (1 - 0.6 * k)))
    _walter_arms(cv, c, s, P, st, dx, by)


def walter_back(cv, x, y, s, st):
    """Walter from behind (D.back_figure in his jacket and cap); pose 'walk' or 'sit'"""
    q = dict(st)
    q.update(who="henry", outfit="home", hat=st.get("cap", True), pal_force=dict(WALTER))
    D.back_figure(cv, x, y, s, q)
    if st.get("phones"):     # the headband over the cap
        band = skia.Path()
        band.moveTo(x - 58 * s, y - 50 * s)
        band.cubicTo(x - 60 * s, y - 140 * s, x + 60 * s, y - 140 * s, x + 58 * s, y - 50 * s)
        cv.drawPath(band, stroke("#1b1c20", 9 * s))
        for sd in (-1, 1):
            cv.drawPath(rrect(x + sd * 60 * s - 12 * s, y - 64 * s, 24 * s, 42 * s, 10 * s), fill("#1b1c20"))


# ================================================================= the young (waist up)
def _hoodie(cv, c, s, P, dx, by, female=True, hood=True):
    sw = 1.0 if female else 1.12
    pts = [(-30 + dx, 86 + by), (-88 * sw + dx, 106 + by), (-124 * sw + dx, 160), (-132 * sw + dx, 430),
           (132 * sw + dx, 430), (124 * sw + dx, 160), (88 * sw + dx, 106 + by), (30 + dx, 86 + by)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(P["hood"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, 430), [P["hood_hi"], P["hood"],
                                                                                     P["hood_sh"]])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    pk = spline([_P(c, s, px + dx, py) for px, py in [(-80, 330), (80, 330), (96, 430), (-96, 430)]])
    cv.drawPath(pk, stroke(P["hood_sh"], 3 * s))          # the front pocket
    for sd in (-1, 1):
        f = skia.Path()
        f.moveTo(*_P(c, s, sd * 100 + dx, 180))
        f.quadTo(*_P(c, s, sd * 90 + dx, 260), *_P(c, s, sd * 104 + dx, 330))
        cv.drawPath(f, stroke(P["hood_sh"], 2 * s, a=0.5))
    cv.restore()
    if hood:   # the hood bunched round the neck, and its strings
        hb = skia.Path()
        hb.moveTo(*_P(c, s, -64 + dx, 90 + by))
        hb.cubicTo(*_P(c, s, -60 + dx, 140 + by), *_P(c, s, 60 + dx, 140 + by), *_P(c, s, 64 + dx, 90 + by))
        cv.drawPath(hb, stroke(P["hood_sh"], 22 * s))
        cv.drawPath(hb, stroke(P["hood"], 14 * s))
        for sd in (-1, 1):
            cv.drawLine(*_P(c, s, sd * 14 + dx, 124 + by), *_P(c, s, sd * 18 + dx, 220 + by), stroke(P["string"], 4 * s))
            cv.drawCircle(*_P(c, s, sd * 18 + dx, 222 + by), 4 * s, fill(shade(P["string"], 0.85)))


def _tee(cv, c, s, P, dx, by, col, col_sh, female=False, straps=False, wet=0.0):
    sw = 1.0 if female else 1.12
    if straps:     # a sundress: bare shoulders, thin straps
        pts = [(-70 + dx, 190 + by), (-118 * sw + dx, 230), (-126 * sw + dx, 430), (126 * sw + dx, 430),
               (118 * sw + dx, 230), (70 + dx, 190 + by), (0 + dx, 214 + by)]
        sh = spline([_P(c, s, px, py) for px, py in [(-30 + dx, 86 + by), (-90 + dx, 108 + by), (-122 + dx, 170),
                                                     (-126 + dx, 260), (126 + dx, 260), (122 + dx, 170),
                                                     (90 + dx, 108 + by), (30 + dx, 86 + by)]])
        cv.drawPath(sh, fill(P["skin"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, 260), [P["skin"], P["skin_sh"]])))
        body = spline([_P(c, s, px, py) for px, py in pts])
        cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 190), _P(c, s, 0, 430), [P.get("dress_hi", col), col,
                                                                                   col_sh])))
        for i in range(18):     # white dots
            cv.drawCircle(*_P(c, s, -100 + 200 * hash01(i, 21) + dx, 230 + 190 * hash01(i, 22)), 5 * s,
                          fill("#fffaf0", 0.85))
        for sd in (-1, 1):
            cv.drawLine(*_P(c, s, sd * 58 + dx, 196 + by), *_P(c, s, sd * 50 + dx, 100 + by), stroke(col_sh, 6 * s))
        return
    pts = [(-30 + dx, 86 + by), (-88 * sw + dx, 106 + by), (-124 * sw + dx, 160), (-130 * sw + dx, 430),
           (130 * sw + dx, 430), (124 * sw + dx, 160), (88 * sw + dx, 106 + by), (30 + dx, 86 + by)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(col, shader=lin(_P(c, s, 0, 100), _P(c, s, 0, 430), [shade(col, 1.05), col, col_sh])))
    neck = skia.Path()
    neck.moveTo(*_P(c, s, -40 + dx, 92 + by))
    neck.quadTo(*_P(c, s, dx, 126 + by), *_P(c, s, 40 + dx, 92 + by))
    cv.drawPath(neck, stroke(col_sh, 8 * s))
    if wet > 0:   # wet cloth clings: darker patches
        cv.save()
        cv.clipPath(body, doAntiAlias=True)
        cv.drawPath(ellipse(*_P(c, s, dx, 400), 140 * s, 110 * s), fill(col_sh, 0.6 * wet, blur=20 * s))
        cv.restore()


def _cap_back(cv, c, s, P, st):
    """a baseball cap worn backwards"""
    turn = st.get("turn", 0.0)
    dx = turn * 10
    cp = skia.Path()
    cp.moveTo(*_P(c, s, -60 + dx * 0.5, -34))
    cp.cubicTo(*_P(c, s, -64 + dx, -108), *_P(c, s, 60 + dx, -108), *_P(c, s, 62 + dx * 0.5, -34))
    cp.close()
    cv.drawPath(cp, fill(P["cap"], shader=lin(_P(c, s, 0, -108), _P(c, s, 0, -34), [shade(P["cap"], 1.2), P["cap"]])))
    cv.drawPath(rrect(*_P(c, s, -18 + dx, -52), 36 * s, 14 * s, 6 * s), fill("#000", 0.5))   # the strap gap
    cv.drawPath(ellipse(*_P(c, s, dx, -36), 58 * s, 7 * s), fill(P["cap_sh"]))


def young(cv, x, y, s, st, part="both"):
    """A young person from the waist up, face centre at (x, y).
    st: who ('nar'|'teen1'|'teen2'|'teen3'|'annie'|'waly'), arms ('none'|'lean'
    (forearms on a rail rail_y units below the face)|'point'|'phone'|'belly'|
    'splash'|'hands'|'hold' (his hands on her shoulders, side = which way)|
    'mug'|'wave'), wet, plus the face keys.  part: 'body' | 'arms' | 'both'."""
    who = st.get("who", "nar")
    P = dict({"nar": NAR, "teen1": TEEN1, "teen2": TEEN2, "teen3": TEEN3, "annie": ANNIE, "waly": WAL_Y}[who])
    female = who in ("nar", "teen3", "annie")
    t = st.get("t", 0.0)
    c = (x, y + st.get("bounce", 0.0))
    st = dict(st)
    st.setdefault("blink", blink_curve(t, hash01(len(who), 3) * 5))
    if st.get("eyes_closed"):
        st["blink"] = st["eyes_closed"]
    st["pal"] = P
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.6) * 1.4
    if part in ("body", "both"):
        if female:
            C.maya_hair_back(cv, c, s, st)
        cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
        if who == "annie":
            _tee(cv, c, s, P, dx, by, P["dress"], P["dress_sh"], female=True, straps=True)
        elif who == "waly":
            _tee(cv, c, s, P, dx, by, P["shirt"], P["shirt_sh"], wet=st.get("wet", 0.0))
        else:
            _hoodie(cv, c, s, P, dx, by, female=female)
        C.head(cv, c, s, P, st, female=female)
        if female:
            C.maya_hair_front(cv, c, s, st)
        else:
            PP._hair_m(cv, c, s, P, st, 0.0)
        if who == "teen1":
            _cap_back(cv, c, s, P, st)
        if st.get("tear", 0.0) > 0.4:
            D._tear_track(cv, c, s, st)
    if part in ("arms", "both"):
        _young_arms(cv, c, s, P, st, who, female, dx, by)


def _young_arms(cv, c, s, P, st, who, female, dx, by):
    arms = st.get("arms", "none")
    k = clamp(st.get("k", 1.0))
    t = st.get("t", 0.0)
    bare = who in ("annie", "waly")
    if who == "annie":
        sl, sl_sh = P["skin"], P["skin_sh"]
    elif who == "waly":
        sl, sl_sh = P["shirt"], P["shirt_sh"]
    else:
        sl, sl_sh = P["hood"], P["hood_sh"]
    cuff = P["skin_sh"] if bare else P["hood_sh"]
    sw = 1.0 if female else 1.12
    L = (-100 * sw + dx, 150 + by)
    R = (100 * sw + dx, 150 + by)
    arm = PP._arm
    ring = who == "annie" and st.get("ring", True)
    ry = st.get("rail_y", 250)
    if arms == "none":
        return
    if arms == "lean":
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 150 + dx, ry + 10), (sd * 50 + dx, ry - 8), P, sl, sl_sh, cuff, 0.0,
                hand_rot=sd * -96, open_k=0.15, flip=sd > 0)
        return
    if arms == "point":
        sd = st.get("side", 1)
        u = smooth(k)
        arm(cv, c, s, L if sd > 0 else R, (-sd * 150 + dx, ry + 10), (-sd * 50 + dx, ry - 8), P, sl, sl_sh, cuff, 0.0,
            hand_rot=-sd * -96, open_k=0.15, flip=sd < 0)
        arm(cv, c, s, R if sd > 0 else L, (sd * 150 + dx, lerp(ry, 200, u)), (sd * lerp(60, 230, u) + dx,
                                                                              lerp(ry - 8, 210, u)),
            P, sl, sl_sh, cuff, 0.0, hand_rot=sd * lerp(-96, -110, u), open_k=0.05, flip=sd > 0)
        return
    if arms == "phone":     # holding a phone up, filming
        sd = st.get("side", 1)
        u = smooth(k)
        arm(cv, c, s, L if sd > 0 else R, (-sd * 150 + dx, ry + 10), (-sd * 50 + dx, ry - 8), P, sl, sl_sh, cuff, 0.0,
            hand_rot=-sd * -96, open_k=0.15, flip=sd < 0)
        hd = (sd * lerp(60, 110, u) + dx, lerp(ry - 8, 60, u))
        arm(cv, c, s, R if sd > 0 else L, (sd * 140 + dx, lerp(ry, 230, u)), hd, P, sl, sl_sh, cuff, 0.0,
            hand_rot=sd * lerp(-96, -10, u), open_k=0.2, flip=sd > 0)
        px, py = _P(c, s, hd[0] - sd * 4, hd[1] - 70)
        with Xf(cv, px, py, rot=sd * 6):
            cv.drawPath(rrect(-26 * s, -46 * s, 52 * s, 92 * s, 8 * s), fill("#16171a"))
            cv.drawPath(rrect(-22 * s, -42 * s, 44 * s, 84 * s, 6 * s), fill("#2c3440"))
            cv.drawCircle(-12 * s, -34 * s, 4 * s, fill("#5a6270"))
        return
    if arms == "belly":     # doubled up laughing: a hand on the rail, one on the belly
        bob = math.sin(t * 13) * 6
        arm(cv, c, s, L, (-150 + dx, ry + 10), (-50 + dx, ry - 8), P, sl, sl_sh, cuff, 0.0, hand_rot=96, open_k=0.15)
        arm(cv, c, s, R, (140 + dx, 280 + bob), (40 + dx, 330 + bob), P, sl, sl_sh, cuff, 0.0, hand_rot=-100,
            open_k=0.4, flip=True)
        return
    if arms == "splash":    # Annie flings water: one arm swings up and out
        u = (math.sin(t * 5.5) * 0.5 + 0.5) if k >= 1 else smooth(k)
        arm(cv, c, s, L, (-150 + dx, 300), (-110 + dx, 420), P, sl, sl_sh, cuff, 0.0, hand_rot=200, open_k=0.6)
        arm(cv, c, s, R, (lerp(150, 170, u) + dx, lerp(320, 150, u)), (lerp(120, 250, u) + dx, lerp(430, 40, u)), P,
            sl, sl_sh, cuff, 0.0, hand_rot=lerp(160, 40, u), open_k=0.9, ring=ring, flip=True)
        return
    if arms == "hands":     # both hands up in front of her, looking at them
        u = smooth(k)
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 140 + dx, lerp(380, 330, u)), (sd * lerp(110, 40, u) + dx, lerp(440, 250, u)),
                P, sl, sl_sh, cuff, 0.0, hand_rot=sd * lerp(-160, -10, u), open_k=0.9, ring=False, flip=sd > 0)
        return
    if arms == "hold":      # his hands reaching out to her shoulders (side = toward her)
        sd = st.get("side", 1)
        u = smooth(k)
        for j, shp in ((-1, L), (1, R)):
            reach = 1.0 if j == sd else 0.55
            arm(cv, c, s, shp, (j * 140 + dx + sd * 40 * u, 300), (j * 60 + dx + sd * lerp(60, 280, u) * reach,
                                                                     lerp(420, 200, u)),
                P, sl, sl_sh, cuff, 0.0, hand_rot=sd * lerp(150, 90, u), open_k=0.6, flip=j > 0)
        return
    if arms == "mug":
        for sd, shp in ((-1, L), (1, R)):
            arm(cv, c, s, shp, (sd * 128 + dx, 330), (sd * 30 + dx, 300), P, sl, sl_sh, cuff, 0.0, hand_rot=sd * -60,
                open_k=0.2, flip=sd > 0)
        mug(cv, *_P(c, s, dx, 250), s * 1.1, MUG_HERS, steam=0.6, t=t)
        return


def young_back(cv, x, y, s, st):
    """the narrator from behind, sitting (torso only; the wall hides the rest):
    yellow hoodie, long dark hair.  reach (0..1) stretches her right arm out to
    her right with whatever `holding` draws."""
    P = NAR
    c = (x, y)
    t = st.get("t", 0.0)
    bob = math.sin(t * 2 * math.pi / 4.0) * 1.2
    reach = smooth(clamp(st.get("reach", 0.0)))
    pts = [(-30, 86 + bob), (-88, 104 + bob), (-122, 160 + bob), (-124, 440), (124, 440), (122, 160 + bob),
           (88, 104 + bob), (30, 86 + bob)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(P["hood"], shader=lin(_P(c, s, 0, 90), _P(c, s, 0, 440), [P["hood_hi"], P["hood"],
                                                                                    P["hood_sh"]])))
    hood = spline([_P(c, s, px, py) for px, py in [(-70, 96 + bob), (0, 84 + bob), (70, 96 + bob), (60, 200 + bob),
                                                     (0, 236 + bob), (-60, 200 + bob)]])
    cv.drawPath(hood, fill(P["hood_sh"]))
    cv.drawPath(hood, stroke(shade(P["hood_sh"], 0.85), 2 * s))
    # arms: left down at her side, the right one reaching across to him
    a = _P(c, s, -112, 150 + bob)
    b = _P(c, s, -128, 400)
    cv.drawLine(*a, *b, stroke(P["hood_sh"], 52 * s))
    cv.drawLine(*a, *b, stroke(P["hood"], 44 * s))
    a = _P(c, s, 112, 150 + bob)
    hx, hy = lerp(128, 330, reach), lerp(400, 260, reach)
    e = (lerp(128, 230, reach), lerp(300, 250, reach))
    p = skia.Path()
    p.moveTo(*a)
    p.lineTo(*_P(c, s, *e))
    p.lineTo(*_P(c, s, hx, hy))
    cv.drawPath(p, stroke(P["hood_sh"], 52 * s))
    cv.drawPath(p, stroke(P["hood"], 44 * s))
    cv.drawCircle(*_P(c, s, hx + 14 * reach, hy + 10), 22 * s, fill(P["skin_sh"]))
    if st.get("holding") and reach > 0.01:
        st["holding"](cv, *_P(c, s, hx + 20, hy - 30), 0, s)
    # the back of her head: long dark hair over the hood
    sw = math.sin(t * 1.1) * 3
    cv.drawPath(rrect(*_P(c, s, -16, 0), 32 * s, 46 * s, 10 * s), fill(P["skin_sh"]))
    hair = spline([_P(c, s, px, py) for px, py in [(-56, -60), (0, -122), (56, -60), (64, 20), (60 + sw, 150),
                                                     (30 + sw, 200), (-30 + sw, 200), (-60 + sw, 150), (-64, 20)]])
    cv.drawPath(hair, fill(P["hair"], shader=lin(_P(c, s, 0, -120), _P(c, s, 0, 200), [P["hair_hi"], P["hair"],
                                                                                      P["hair_sh"]])))
    for k in range(9):
        xx = -44 + 11 * k
        ln = skia.Path()
        ln.moveTo(*_P(c, s, xx * 0.6, -90))
        ln.quadTo(*_P(c, s, xx * 1.1, 40), *_P(c, s, xx + sw, 190))
        cv.drawPath(ln, stroke(P["hair_sh"], 1.4 * s, a=0.5))


def annie_back(cv, x, y, s, st):
    """Annie at 60-something, from behind on the wall: white curls, red cardigan"""
    q = dict(st)
    q.update(who="ellie", pal_force=dict(ANNIE_OLD))
    D.back_figure(cv, x, y, s, q)


# ================================================================= small props
def mug(cv, x, y, s, col, steam=0.0, t=0.0, empty=False):
    """an enamel camping mug, (x, y) its centre"""
    body = rrect(x - 40 * s, y - 44 * s, 80 * s, 88 * s, 8 * s)
    h = skia.Path()
    h.addOval(skia.Rect.MakeLTRB(x + 30 * s, y - 26 * s, x + 66 * s, y + 20 * s))
    cv.drawPath(h, stroke(shade(col, 0.8), 11 * s))
    cv.drawPath(body, fill(col, shader=lin((x - 40 * s, 0), (x + 40 * s, 0), [shade(col, 1.2), col, shade(col, 0.75)])))
    cv.drawPath(ellipse(x, y - 44 * s, 40 * s, 9 * s), fill("#f4f1ea"))       # the white enamel rim
    cv.drawPath(ellipse(x, y - 42 * s, 34 * s, 6 * s), fill("#3a2416" if not empty else "#d9d3c8"))
    for i in range(5):        # chips in the enamel
        cv.drawCircle(x - 30 * s + 60 * s * hash01(i, 5, int(x)), y - 20 * s + 50 * s * hash01(i, 6), 2.4 * s,
                      fill("#2a2a2a", 0.5))
    if steam > 0:
        for i in range(3):
            ph = (t * 0.35 + i / 3) % 1
            sx = x + (i - 1) * 14 * s + 10 * s * math.sin(t * 1.3 + i * 2 + ph * 5)
            sy = y - 60 * s - ph * 140 * s
            cv.drawPath(ellipse(sx, sy, (10 + 16 * ph) * s, (16 + 10 * ph) * s),
                        fill("#ffffff", steam * 0.35 * math.sin(math.pi * ph), blur=8 * s))


def thermos(cv, x, y, s):
    """a tall green thermos flask, (x, y) the bottom centre"""
    cv.drawPath(rrect(x - 34 * s, y - 230 * s, 68 * s, 230 * s, 14 * s),
                fill("#3f6b4c", shader=lin((x - 34 * s, 0), (x + 34 * s, 0), ["#5e8a6a", "#3f6b4c", "#2c4c36"])))
    cv.drawPath(rrect(x - 30 * s, y - 270 * s, 60 * s, 46 * s, 10 * s), fill("#c9ccd1"))
    cv.drawPath(rrect(x - 30 * s, y - 270 * s, 60 * s, 46 * s, 10 * s), stroke("#8c9096", 2 * s))
    for k in range(3):
        cv.drawLine(x - 34 * s, y - (60 + 50 * k) * s, x + 34 * s, y - (60 + 50 * k) * s, stroke("#2c4c36", 2 * s, a=0.6))


def flowers(cv, x, y, s, t=0.0):
    """a small bunch of white and yellow flowers tied with a ribbon, laid down"""
    for i in range(7):
        a = math.radians(-160 + 24 * i + 6 * math.sin(t * 0.7 + i))
        L = (120 + 30 * hash01(i, 3)) * s
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L * 0.4
        cv.drawLine(x, y, ex, ey, stroke("#4f7a3a", 5 * s))
        col = ("#f6f3ea", "#f3cf4a", "#f6f3ea", "#e7e1f0")[i % 4]
        for j in range(5):
            b = math.radians(72 * j + 15 * i)
            cv.drawPath(ellipse(ex + math.cos(b) * 10 * s, ey + math.sin(b) * 10 * s, 9 * s, 7 * s), fill(col))
        cv.drawCircle(ex, ey, 6 * s, fill("#e0a020"))
    for sd in (-1, 1):
        cv.drawLine(x, y, x + sd * 40 * s, y + 40 * s, stroke("#6a8fbf", 7 * s))
    cv.drawCircle(x, y, 10 * s, fill("#6a8fbf"))


def gull(cv, x, y, s, t, seed=0, col="#fbfbf8", dark="#5a5f66"):
    """a gull in flight, wings beating"""
    f = math.sin(t * 7 + seed * 3)
    for sd in (-1, 1):
        p = skia.Path()
        p.moveTo(x, y)
        p.quadTo(x + sd * 22 * s, y - (14 + 16 * f) * s, x + sd * 46 * s, y - (2 + 22 * f) * s)
        p.quadTo(x + sd * 24 * s, y - (4 + 8 * f) * s, x, y + 4 * s)
        cv.drawPath(p, fill(col))
        cv.drawPath(p, stroke(dark, 1.5 * s, a=0.6))
    cv.drawPath(ellipse(x, y + 2 * s, 10 * s, 5 * s), fill(col))


# ================================================================= the beach
HZ = 840          # horizon (world y at the default camera)
SHORE = 1200      # where the swash runs up to on average


def persp(y, hz=HZ, ref=1900.0):
    """scale of something standing on the sand at world y (1 at y = ref)"""
    return max(0.02, (y - hz) / (ref - hz))


def _clouds_storm(cv, P, t, y0, y1, amount=1.0):
    for i in range(22):
        x = (-1600 + 260 * i + 40 * t * (0.6 + hash01(i, 4))) % 4200 - 1600
        y = y0 + (y1 - y0) * hash01(i, 5)
        cv.drawPath(ellipse(x, y, 380 + 200 * hash01(i, 6), 110 + 60 * hash01(i, 7)),
                    fill(shade(P["sky_top"], 0.8 + 0.5 * hash01(i, 8)), 0.55 * amount, blur=40))


def _headland(cv, P, t, hz, beam=0.0, x_off=0.0):
    """the headland on the left with its lighthouse (red and white bands)"""
    pts = [(-2400, hz + 6), (-2400, 560), (-1200, 520), (-700, 560), (-360, 600), (-120, 640), (80, 676),
           (260, 740), (420, hz - 14), (560, hz + 6)]
    hl = spline([(x + x_off, y) for x, y in pts], tension=0.3)
    cv.drawPath(hl, fill(P["far"], shader=lin((0, 520), (0, hz), [P["far_hi"], P["far"]])))
    for i in range(10):      # the cliff face, falling to the sea
        x = 60 + 36 * i + x_off
        cv.drawLine(x, 690 + 6 * i, x + 30, hz - 4, stroke(shade(P["far"], 0.8), 3, a=0.5))
    cv.drawRect(skia.Rect.MakeLTRB(-2400 + x_off, hz - 8, 560 + x_off, hz + 6), fill(P["foam"], 0.25, blur=4))
    lx, ly = 150 + x_off, 702           # the lighthouse base, on the headland's shoulder
    tw = poly([(lx - 22, ly), (lx + 22, ly), (lx + 15, ly - 170), (lx - 15, ly - 170)])
    cv.drawPath(tw, fill(mix("#f4f1ea", P["far_hi"], 0.25)))
    cv.save()
    cv.clipPath(tw, doAntiAlias=True)
    for k in range(3):
        y = ly - 30 - 50 * k
        cv.drawRect(skia.Rect.MakeLTRB(lx - 30, y - 22, lx + 30, y), fill(mix("#c0392b", P["far"], 0.3)))
    cv.drawRect(skia.Rect.MakeLTRB(lx + 2, ly - 170, lx + 30, ly), fill("#000", 0.15))
    cv.restore()
    cv.drawPath(rrect(lx - 19, ly - 196, 38, 28, 4), fill(mix("#fff4c8", P["far"], 0.2 if beam < 0.1 else 0.0)))
    cv.drawPath(poly([(lx - 22, ly - 196), (lx + 22, ly - 196), (lx, ly - 220)]), fill(mix("#2a2a2a", P["far"], 0.3)))
    if beam > 0:
        cv.drawCircle(lx, ly - 182, 40, fill("#fff6c8", 0.7 * beam, blur=16))
        a = (t * 0.9) % (2 * math.pi)
        if math.cos(a) > -0.2:
            span = 0.06
            L = 2600
            d = 1 if math.sin(a) > 0 else -1
            p = poly([(lx, ly - 182), (lx + d * L, ly - 182 - L * span + 300 * math.cos(a)),
                      (lx + d * L, ly - 182 + L * span + 300 * math.cos(a))])
            cv.drawPath(p, fill("#fff6d0", 0.16 * beam * max(0, math.cos(a)) + 0.04 * beam, blur=24))


def _sea(cv, P, t, hz, y1, sun_x=None, chop=0.3, x0=-2600, x1=3600):
    cv.drawRect(skia.Rect.MakeLTRB(x0, hz, x1, y1), fill("#000", shader=lin((0, hz), (0, hz + 500),
                                                                              [P["sea_far"], P["sea_near"]])))
    cv.drawRect(skia.Rect.MakeLTRB(x0, hz - 4, x1, hz + 26), fill(P["haze"], 0.35, blur=10))
    n = 34
    for i in range(n):        # swell lines, spreading as they come in
        u = ((i + (t * 0.06) % 1.0) / n)
        y = hz + 420 * u ** 1.7
        th = 1.0 + 6 * u * (1 + chop)
        for j in range(26):
            xx = x0 + (x1 - x0) * hash01(i, j, 3) + 30 * math.sin(t * 0.4 + j)
            L = (30 + 140 * hash01(i, j, 4)) * (0.4 + u)
            cv.drawLine(xx, y + 3 * math.sin(xx / 70 + t), xx + L, y + 3 * math.sin((xx + L) / 70 + t),
                        stroke(P["sea_line"], th, a=0.22 + 0.15 * chop))
    if chop > 0.9:            # a storm: rows of dark swells with breaking white crests
        k = clamp(chop - 0.9)
        for i in range(7):
            u = ((i + (t * 0.12) % 1.0) / 7)
            y = hz + 30 + 380 * u ** 1.4
            hgt = (14 + 70 * u) * k
            crest = skia.Path()
            crest.moveTo(x0, y)
            for xx in range(x0, x1 + 1, 60):
                crest.lineTo(xx, y - hgt * (0.5 + 0.5 * math.sin(xx / (120 + 200 * u) + i * 1.7 + t * 0.8)))
            crest.lineTo(x1, y + 40)
            crest.lineTo(x0, y + 40)
            crest.close()
            cv.drawPath(crest, fill(shade(P["sea_near"], 0.85), 0.9))
            top = skia.Path()
            top.moveTo(x0, y)
            for xx in range(x0, x1 + 1, 60):
                top.lineTo(xx, y - hgt * (0.5 + 0.5 * math.sin(xx / (120 + 200 * u) + i * 1.7 + t * 0.8)))
            cv.drawPath(top, stroke(P["foam"], 2 + 8 * u, a=0.7 * k))
            cv.drawPath(top, stroke(P["foam"], 10 + 24 * u, a=0.2 * k, blur=8))
    if sun_x is not None:     # glitter on the water under the sun
        for i in range(140):
            u = hash01(i, 61) ** 1.4
            y = hz + 6 + 380 * u
            spread = 20 + 260 * u
            x = sun_x + (hash01(i, 62) - 0.5) * 2 * spread
            fl = 0.5 + 0.5 * math.sin(t * (3 + 4 * hash01(i, 63)) + i)
            cv.drawLine(x, y, x + 10 + 40 * u, y, stroke(P["sun_col"], 1.5 + 3 * u, a=0.75 * fl))


def _surf(cv, P, t, ya, yb, storm=0.0, x0=-2600, x1=3600):
    """breaking waves between ya (out) and yb (the shore line), and the swash"""
    period = lerp(6.0, 3.2, storm)
    for i in range(4):
        p = (t / period + i / 4) % 1.0
        y = lerp(ya, yb - 20, ease_in(p) ** 0.9)
        a = math.sin(math.pi * p) ** 0.7
        hgt = (18 + 30 * storm) * (1 - 0.5 * p)
        face = skia.Path()
        face.moveTo(x0, y)
        for xx in range(x0, x1 + 1, 80):
            face.lineTo(xx, y - hgt - 6 * math.sin(xx / 110 + i * 2 + t * 0.6))
        face.lineTo(x1, y)
        face.close()
        cv.drawPath(face, fill(P["sea_line"], 0.35 * a))
        foam = skia.Path()
        foam.moveTo(x0, y)
        for xx in range(x0, x1 + 1, 40):
            foam.lineTo(xx, y + 5 * math.sin(xx / 90 + i * 2.3 + t * 0.7) + 3 * math.sin(xx / 23 + i))
        cv.drawPath(foam, stroke(P["foam"], lerp(4, 16, p) * (1 + storm), a=0.85 * a))
        cv.drawPath(foam, stroke(P["foam"], lerp(10, 40, p) * (1 + storm), a=0.25 * a, blur=6))
        for j in range(30):   # spray and foam flecks behind the break
            xx = x0 + (x1 - x0) * hash01(i, j, 9)
            cv.drawCircle(xx, y - 8 - 30 * hash01(i, j, 10) * (1 + storm), 2 + 4 * hash01(i, j, 11) * (1 + storm),
                          fill(P["foam"], 0.5 * a))
    # the swash: a thin sheet of water running up the wet sand and back
    sw = 0.5 - 0.5 * math.cos(2 * math.pi * t / period)
    edge = yb + lerp(-10, 70, sw) * (1 + storm)
    sh = skia.Path()
    sh.moveTo(x0, yb - 30)
    sh.lineTo(x1, yb - 30)
    for xx in range(x1, x0 - 1, -60):
        sh.lineTo(xx, edge + 10 * math.sin(xx / 140 + t * 0.3) + 6 * math.sin(xx / 37))
    sh.close()
    cv.drawPath(sh, fill(mix(P["sea_near"], P["wet_hi"], 0.45), 0.55))
    ed = skia.Path()
    ed.moveTo(x0, edge)
    for xx in range(x0, x1 + 1, 30):
        ed.lineTo(xx, edge + 10 * math.sin(xx / 140 + t * 0.3) + 6 * math.sin(xx / 37))
    cv.drawPath(ed, stroke(P["foam"], 4, a=0.8))


def _sand(cv, P, t, yb, x0=-2600, x1=3600, snow=0.0, scoured=0.0, ripples=True, seed=0):
    """wet sand below the shore line, then the dry sand down to the camera"""
    g = skia.Path()
    g.addRect(skia.Rect.MakeLTRB(x0, yb - 40, x1, 4200))
    cv.drawPath(g, fill(P["sand"], shader=lin((0, yb), (0, yb + 1400), [P["wet"], P["sand"], P["sand"],
                                                                      P["sand_lo"]], [0, 0.14, 0.5, 1])))
    # the shine on the wet band
    cv.drawRect(skia.Rect.MakeLTRB(x0, yb - 30, x1, yb + 120), fill(P["wet_hi"], 0.28, blur=18))
    if scoured > 0:   # the storm took the top sand away: dark, firm old sand, pebbles, weed, pools
        cv.drawRect(skia.Rect.MakeLTRB(x0, yb - 30, x1, yb + 560), fill(shade(P["wet"], 0.82), 0.7 * scoured,
                                                                         blur=30))
        for i in range(9):      # standing pools reflecting the sky
            px = -600 + 2200 * hash01(i, 81)
            py = yb + 80 + 380 * hash01(i, 82)
            sc = persp(py)
            cv.drawPath(ellipse(px, py, (90 + 160 * hash01(i, 83)) * sc, (14 + 16 * hash01(i, 84)) * sc),
                        fill(P["wet_hi"], 0.6 * scoured))
    n = 520
    for i in range(n):           # grains, pebbles and shells, bigger toward us
        u = hash01(i, 31, seed)
        y = yb + 40 + 1900 * u ** 1.5
        sc = persp(y)
        x = x0 + (x1 - x0) * hash01(i, 32, seed)
        r = (1.5 + 5 * hash01(i, 33)) * sc * (1.6 if scoured and y < yb + 600 and i % 3 == 0 else 1.0)
        col = (P["sand_lo"], shade(P["sand"], 1.12), "#8a8076", "#f2ece2")[i % 4]
        if scoured and y < yb + 600 and i % 3 == 0:
            col = ("#6d6660", "#8f8a84", "#5a524c")[i % 3]
        cv.drawPath(ellipse(x, y, r * 1.4, r), fill(col, 0.55))
    if ripples:                  # wind ripples in the dry sand
        for i in range(90):
            u = hash01(i, 41, seed)
            y = yb + 260 + 1600 * u ** 1.4
            sc = persp(y)
            x = x0 + 400 + 3400 * hash01(i, 42, seed)
            L = (60 + 120 * hash01(i, 43)) * sc
            p = skia.Path()
            p.moveTo(x, y)
            p.quadTo(x + L / 2, y - 8 * sc, x + L, y)
            cv.drawPath(p, stroke(P["sand_lo"], 3 * sc, a=0.45))
    if snow > 0:
        for i in range(160):
            u = hash01(i, 51)
            y = yb + 200 + 1800 * u ** 1.4
            sc = persp(y)
            x = x0 + (x1 - x0) * hash01(i, 52)
            cv.drawPath(ellipse(x, y, (80 + 160 * hash01(i, 53)) * sc, (10 + 16 * hash01(i, 54)) * sc),
                        fill("#ffffff", 0.75 * snow, blur=4 * sc))


def _debris(cv, P, t, yb, amount=1.0):
    """after the storm: weed, a driftwood log, a tangle of rope"""
    for i in range(14):
        x = -500 + 2200 * hash01(i, 91)
        y = yb + 60 + 600 * hash01(i, 92) ** 1.3
        sc = persp(y)
        for j in range(6):
            p = skia.Path()
            p.moveTo(x, y)
            p.cubicTo(x + 40 * sc * j, y - 20 * sc, x + 70 * sc * j - 40 * sc, y + 16 * sc,
                      x + (60 + 50 * j) * sc * (1 if j % 2 else -1), y + 6 * sc * j)
            cv.drawPath(p, stroke(("#3f4a24", "#5a4a22", "#2e3a1c")[j % 3], (5 + 3 * hash01(i, j)) * sc,
                                  a=0.9 * amount))
    x, y = 860, yb + 300
    sc = persp(y)
    log = rrect(x - 260 * sc, y - 34 * sc, 520 * sc, 56 * sc, 26 * sc)
    cv.drawPath(log, fill("#9a8a76", amount, shader=lin((0, y - 34 * sc), (0, y + 22 * sc), ["#c9b9a2", "#8a7a66"])))
    for k in range(5):
        cv.drawLine(x - 220 * sc, y - 20 * sc + 10 * k * sc, x + 200 * sc, y - 18 * sc + 10 * k * sc,
                    stroke("#7a6a56", 2 * sc, a=0.6 * amount))
    cv.drawPath(ellipse(x, y + 26 * sc, 270 * sc, 14 * sc), fill("#000", 0.2 * amount, blur=6))


def _groyne(cv, P, t, yb, x_near=1040, x_far=760, storm=0.0):
    """a line of old timber posts running down the beach into the sea"""
    for k in range(11):
        u = k / 10
        y = lerp(yb + 520, HZ + 140, u ** 0.8)
        sc = persp(y)
        x = lerp(x_near, x_far, u)
        hgt, wid = 210 * sc, 36 * sc
        cv.drawPath(rrect(x - wid / 2, y - hgt, wid, hgt, 6 * sc), fill("#6a5442", shader=lin(
            (x - wid / 2, 0), (x + wid / 2, 0), ["#8a725c", "#5a4636"])))
        cv.drawPath(rrect(x - wid / 2, y - hgt * 0.35, wid, hgt * 0.35, 4 * sc), fill("#3d4a2a", 0.6))
        cv.drawPath(ellipse(x, y - hgt, wid / 2, wid / 5), fill("#a08a72"))
        if y < yb:
            cv.drawPath(ellipse(x, y, wid * 1.2, wid * 0.3), stroke("#ffffff", 3 * sc, a=0.6 + 0.3 * math.sin(t * 2 + k)))


def _umbrellas(cv, P, t, yb):
    """summer: striped beach umbrellas and towels, off to the sides"""
    for i, (x, y, c1, c2) in enumerate([(-60, yb + 700, "#e74c3c", "#fdf6e3"), (1120, yb + 760, "#2980b9", "#fdf6e3"),
                                        (90, yb + 300, "#f1c40f", "#e67e22"), (980, yb + 260, "#16a085", "#fdf6e3")]):
        sc = persp(y)
        cv.drawPath(ellipse(x + 40 * sc, y + 6 * sc, 230 * sc, 36 * sc), fill("#000", 0.15, blur=8 * sc))
        tw = rrect(x - 150 * sc, y - 16 * sc, 300 * sc, 90 * sc, 8 * sc)
        cv.drawPath(tw, fill(c2))
        for k in range(3):
            cv.drawRect(skia.Rect.MakeLTRB(x - 150 * sc + 100 * k * sc + 20 * sc, y - 16 * sc,
                                           x - 150 * sc + 100 * k * sc + 60 * sc, y + 74 * sc), fill(c1, 0.9))
        top = y - 420 * sc
        cv.drawLine(x, y + 10 * sc, x + 12 * sc, top, stroke("#e6e2da", 9 * sc))
        R0 = 230 * sc
        for k in range(8):
            a0 = math.pi + math.pi * k / 8
            a1 = math.pi + math.pi * (k + 1) / 8
            p = skia.Path()
            p.moveTo(x + 12 * sc, top - 70 * sc)
            p.lineTo(x + 12 * sc + R0 * math.cos(a0), top + 26 * sc - 6 * sc * math.sin(a0 * 4))
            p.quadTo(x + 12 * sc + R0 * math.cos((a0 + a1) / 2), top + 50 * sc, x + 12 * sc + R0 * math.cos(a1),
                     top + 26 * sc)
            p.close()
            cv.drawPath(p, fill(c1 if k % 2 else c2))
        cv.drawPath(ellipse(x + 12 * sc, top + 30 * sc, R0, 20 * sc), fill("#000", 0.08))


def _footprints(cv, P, path, phase=0.0):
    """a line of boot prints along a list of (x, y) points"""
    for i, (x, y) in enumerate(path):
        sc = persp(y)
        sd = -1 if i % 2 else 1
        cv.drawPath(ellipse(x + sd * 16 * sc, y, 13 * sc, 7 * sc), fill(shade(P["sand_lo"], 0.85), 0.55))


def _gulls(cv, t, n=3, seed=0, y0=300, scale=1.0):
    for i in range(n):
        x = (200 + 900 * hash01(i, seed, 1) + t * (50 + 40 * hash01(i, 2))) % 1600 - 260
        y = y0 + 300 * hash01(i, seed, 3) + 20 * math.sin(t * 0.8 + i)
        gull(cv, x, y, (0.7 + 0.6 * hash01(i, 4)) * scale, t, i)


def _rain(cv, t, amount, wind=0.4, seed=0):
    for i in range(int(420 * amount)):
        sp = 1800 + 900 * hash01(i, seed, 1)
        x = (W * 1.4 * hash01(i, seed, 2) + t * sp * wind) % (W * 1.4) - W * 0.2
        y = (H * hash01(i, seed, 3) + t * sp) % (H + 200) - 100
        L = 40 + 50 * hash01(i, seed, 4)
        cv.drawLine(x, y, x - L * wind * 0.5, y - L, stroke("#dfe7f0", 1.6 + hash01(i, 5), a=0.28 + 0.2 * hash01(i, 6)))


def _draw_people(cv, people, t):
    """people: dicts with kind ('walter'|'walter_back'|'young'|'young_back'|'annie_back'), x, y (face), s"""
    for p in sorted(people, key=lambda q: q.get("z", q["y"] + 1050 * q["s"])):
        q = dict(p)
        q.setdefault("t", t)
        kind = q.pop("kind", "walter")
        x, y, s = q["x"], q["y"], q["s"]
        if kind == "walter":
            pose = q.get("pose", "stand")
            fy = y + (700 if pose == "kneel" else 1050) * s
            if q.get("shadow", True):
                cv.drawPath(ellipse(x + 30 * s, fy + 10 * s, 190 * s, 40 * s), fill("#000", 0.22, blur=12 * s))
            walter(cv, x, y, s, q)
        elif kind == "walter_back":
            if q.get("pose") == "walk":
                cv.drawPath(ellipse(x, y + 1080 * s, 130 * s, 28 * s), fill("#000", 0.2, blur=10 * s))
            walter_back(cv, x, y, s, q)
        elif kind == "young":
            young(cv, x, y, s, q, part=q.get("part", "both"))
            w = q.get("water")
            if w is not None:     # waist-deep in the sea: the water in front of them
                wy = y + w * s
                ww = 260 * s
                band = skia.Path()
                band.moveTo(x - ww, wy)
                for k in range(0, 21):
                    xx = x - ww + 2 * ww * k / 20
                    band.lineTo(xx, wy + 6 * s * math.sin(xx / (30 * s) + t * 3))
                band.lineTo(x + ww, wy + 400 * s)
                band.lineTo(x - ww, wy + 400 * s)
                band.close()
                cv.drawPath(band, fill(q.get("sea", "#2a789e"), shader=lin((0, wy), (0, wy + 300 * s),
                                                                          [q.get("sea_hi", "#5fa8cf"),
                                                                           q.get("sea", "#2a789e")])))
                cv.drawPath(ellipse(x, wy + 4 * s, 150 * s, 16 * s), stroke("#ffffff", 5 * s, a=0.85))
                cv.drawPath(ellipse(x, wy + 4 * s, 190 * s, 26 * s), stroke("#ffffff", 3 * s, a=0.4))
        elif kind == "young_back":
            young_back(cv, x, y, s, q)
        elif kind == "annie_back":
            annie_back(cv, x, y, s, q)


def render_beach(R, st, t):
    """On the sand, looking out to sea.
    st: tod (or blend), cam, sun (world x, y, r in the sky layer) or None,
    people [see _draw_people], storm (0..1), scoured (0..1, the morning after),
    snow (0..1), snowfall, rain (0..1), crowd (umbrellas), groyne, gulls (n),
    footprints [(x, y)...], beam (lighthouse), bg_blur, fg_grass, extra_fg."""
    t = st.get("tw", t)
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "morning"))
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    storm = st.get("storm", 0.0)
    sun = st.get("sun")
    amb = st.get("amb", P["amb"])
    yb = st.get("shore", SHORE)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.1):
        PP.sky(cv, P, t, rect=(-3000, -600, 4000, HZ + 60), sun=(sun[0], sun[1], sun[2], P["sun_col"]) if sun else None,
               clouds=st.get("clouds", 0.5), seed=st.get("seed", 5), stars=st.get("stars", 0.0))
        if storm > 0 or st.get("heavy", 0.0) > 0:
            _clouds_storm(cv, P, t, -300, HZ - 100, max(storm, st.get("heavy", 0.0)))
        if st.get("bolt", 0.0) > 0:
            b = st["bolt"]
            p = skia.Path()
            x, y = 820.0, -100.0
            p.moveTo(x, y)
            for k in range(9):
                x += (hash01(k, 3, int(st.get("bolt_seed", 1))) - 0.5) * 120
                y += 100
                p.lineTo(x, y)
            cv.drawPath(p, stroke("#f4f8ff", 6, a=b))
            cv.drawPath(p, stroke("#c8d8ff", 26, a=0.5 * b, blur=14))
    with cam.layer(cv, 0.3):
        if st.get("headland", True):
            _headland(cv, P, t, HZ, beam=st.get("beam", 0.0))
    with cam.layer(cv, 0.5):
        _sea(cv, P, t, HZ, 3600, sun_x=sun[0] if sun else None, chop=st.get("chop", 0.3 + storm))
    with cam.layer(cv, 0.6):
        if st.get("gulls", 0):
            _gulls(cv, t, st["gulls"], seed=st.get("seed", 5))
    with cam.layer(cv, 1.0):
        with lit(cv, amb, P["key"], P["key_k"] * 0.7, cam.to_screen(1.0, *(sun[:2] if sun else (900, 400))), 1500):
            sw = st.get("swimmers")
            if sw:                # people waist-deep: drawn, then the sea in front of them
                wy = st.get("water_y", 1060)
                _draw_people(cv, sw, t)
                band = skia.Path()
                band.moveTo(-2600, wy)
                for xx in range(-2600, 3601, 40):
                    band.lineTo(xx, wy + 5 * math.sin(xx / 47 + t * 2.4) + 3 * math.sin(xx / 13 + t))
                band.lineTo(3600, yb + 40)
                band.lineTo(-2600, yb + 40)
                band.close()
                cv.drawPath(band, fill(P["sea_near"], shader=lin((0, wy), (0, yb), [mix(P["sea_near"], P["sea_line"], 0.35),
                                                                                    P["sea_near"]])))
                for p in sw:      # foam rings where the water meets them
                    sc = p["s"]
                    cv.drawPath(ellipse(p["x"], wy + 4 * sc, 150 * sc, 18 * sc), stroke(P["foam"], 6 * sc, a=0.9))
                    cv.drawPath(ellipse(p["x"], wy + 8 * sc, 210 * sc, 30 * sc), stroke(P["foam"], 4 * sc, a=0.4))
            _surf(cv, P, t, max(HZ + 150, st.get("water_y", 0) + 30), yb, storm=storm)
            _sand(cv, P, t, yb, snow=st.get("snow", 0.0), scoured=st.get("scoured", 0.0))
            if st.get("scoured", 0.0) > 0:
                _debris(cv, P, t, yb, st["scoured"])
            if st.get("groyne", True):
                _groyne(cv, P, t, yb, storm=storm)
            if st.get("crowd"):
                _umbrellas(cv, P, t, yb)
            if st.get("footprints"):
                _footprints(cv, P, st["footprints"])
            for fn in st.get("extra_bg", []):
                fn(cv, t)
    img = dof(to_bgr_float(s1), st.get("bg_blur", max(0.0, (cam.zoom - 1.2) * 3.0)), bokeh=0.35, thr=0.92)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, 1.0):
        with lit(cv, amb, P["key"], P["key_k"], cam.to_screen(1.0, *(sun[:2] if sun else (900, 400))), 1500 * cam.zoom):
            _draw_people(cv, st.get("people", []), t)
            for fn in st.get("extra_fg", []):
                fn(cv, t)
    img = over_premul(img, to_bgra_float(s2))
    img = _beach_overlays(img, st, t, cam, P)
    return PP.finish(img, st)


def _beach_overlays(img, st, t, cam, P):
    from toon import blur_rgba, over_premul
    s3 = new_surface()
    c3 = s3.getCanvas()
    c3.clear(skia.Color4f(0, 0, 0, 0))
    used = False
    if st.get("fg_grass"):        # dune grass at the bottom corners, out of focus
        used = True
        with cam.layer(c3, 1.25):
            for i in range(40):
                side = -1 if i % 2 else 1
                bx = 540 + side * (480 + 160 * hash01(i, 7))
                by = 2100 + 80 * hash01(i, 8)
                L = 260 + 260 * hash01(i, 9)
                a = math.radians(-90 + side * (5 + 25 * hash01(i, 10)) + 4 * math.sin(t * 1.3 + i))
                p = skia.Path()
                p.moveTo(bx, by)
                p.quadTo(bx + math.cos(a) * L * 0.5 - side * 20, by + math.sin(a) * L * 0.5,
                         bx + math.cos(a) * L, by + math.sin(a) * L)
                c3.drawPath(p, stroke(mix(P["grass"], "#000", 0.25), 10, a=0.95))
    if used:
        img = over_premul(img, blur_rgba(to_bgra_float(s3), st.get("fg_blur", 7)))
    for kind in ("snowfall",):
        a = st.get(kind, 0.0)
        if a > 0:
            s4 = new_surface()
            c4 = s4.getCanvas()
            c4.clear(skia.Color4f(0, 0, 0, 0))
            PP.draw_snow(c4, t, a)
            img = over_premul(img, to_bgra_float(s4))
    r = st.get("rain", 0.0)
    if r > 0:
        s5 = new_surface()
        c5 = s5.getCanvas()
        c5.clear(skia.Color4f(0, 0, 0, 0))
        _rain(c5, t, r, wind=0.3 + 0.4 * st.get("storm", 0.0))
        img = over_premul(img, to_bgra_float(s5))
    rays = st.get("rays", 0.0)
    if rays > 0:
        img = D._overlays(img, dict(rays=rays), t, cam)
    return img


# ================================================================= the promenade, from the sand
RAIL_Y = 880
WALL_TOP = 1010
WALL_BOT = 1640


def _houses(cv, P, t, lights=0.0):
    cols = ["#e8c9b4", "#b9d3d0", "#f1e2a8", "#d4bfd8", "#c9dbbf", "#f0d0c0", "#bcd0e6"]
    x = -900
    i = 0
    while x < 2200:
        w = 220 + 90 * hash01(i, 11)
        h = 300 + 160 * hash01(i, 12)
        col = mix(cols[i % len(cols)], P["far_hi"], 0.25)
        top = 880 - h
        cv.drawRect(skia.Rect.MakeLTRB(x, top, x + w - 8, 900), fill(col))
        roof = poly([(x - 14, top), (x + w / 2 - 4, top - 90 - 40 * hash01(i, 13)), (x + w + 6, top)])
        cv.drawPath(roof, fill(mix("#7a5a4a" if i % 2 else "#4f5f6f", P["far"], 0.3)))
        for r in range(2):
            for k in range(int(w // 80)):
                wx = x + 26 + 80 * k
                wy = top + 50 + 120 * r
                if wy + 70 > 860:
                    continue
                lit_ = lights > 0 and hash01(i, r, k) > 0.4
                cv.drawPath(rrect(wx, wy, 44, 64, 3), fill("#ffd98a" if lit_ else mix("#3a4a5a", P["sky_bot"], 0.3)))
                cv.drawPath(rrect(wx, wy, 44, 64, 3), stroke("#f6f2ea", 4))
        x += w
        i += 1


def _railing(cv, P, x0=-1400, x1=2400):
    col, hi = "#2f5f6f", "#6f9aaa"
    for y, w in ((RAIL_Y, 16), (RAIL_Y + 70, 10)):
        cv.drawLine(x0, y, x1, y, stroke(col, w))
        cv.drawLine(x0, y - w * 0.25, x1, y - w * 0.25, stroke(hi, w * 0.25, a=0.6))
    for x in range(x0, x1, 170):
        cv.drawLine(x, RAIL_Y - 6, x, WALL_TOP, stroke(col, 12))
        cv.drawCircle(x, RAIL_Y - 10, 11, fill(col))


def _wall_face(cv, P, t, x0=-1400, x1=2400, buoy=True):
    stone = mix("#b8ad9c", P["sand"], 0.25)
    cv.drawRect(skia.Rect.MakeLTRB(x0, WALL_TOP, x1, WALL_BOT), fill(stone, shader=lin((0, WALL_TOP), (0, WALL_BOT), [
        shade(stone, 1.05), shade(stone, 0.85)])))
    cv.drawRect(skia.Rect.MakeLTRB(x0, WALL_TOP - 12, x1, WALL_TOP + 26), fill(shade(stone, 1.15)))
    for r in range(9):
        y = WALL_TOP + 26 + 70 * r
        cv.drawLine(x0, y, x1, y, stroke(shade(stone, 0.75), 3, a=0.6))
        off = 80 if r % 2 else 0
        for x in range(x0 + off, x1, 160):
            cv.drawLine(x, y, x, y + 70, stroke(shade(stone, 0.75), 3, a=0.6))
    cv.drawRect(skia.Rect.MakeLTRB(x0, WALL_BOT - 140, x1, WALL_BOT), fill("#3c4a2c", 0.45, blur=10))   # weed line
    if buoy:   # a lifebuoy on the wall
        bx, by = 300, 1200
        cv.drawPath(ellipse(bx, by, 70, 70), stroke("#f4f1ea", 30))
        for k in range(4):
            cv.drawArc(skia.Rect.MakeLTRB(bx - 70, by - 70, bx + 70, by + 70), 90 * k + 20, 50, False,
                       stroke("#d23b2b", 30, cap="butt"))
        cv.drawLine(bx - 80, by - 90, bx + 80, by - 90, stroke("#6a5a4a", 6))


def render_prom(R, st, t):
    """From the sand, up at the promenade railing over the sea wall.
    st: tod, cam, teens [young() states with x, y, s] (drawn body, rail, arms),
    fg [people dicts drawn big in front, out of focus], lights, sun."""
    t = st.get("tw", t)
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "morning"))
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    amb = st.get("amb", P["amb"])
    sun = st.get("sun")
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.1):
        PP.sky(cv, P, t, rect=(-3000, -600, 4000, 1000), sun=(sun[0], sun[1], sun[2], P["sun_col"]) if sun else None,
               clouds=st.get("clouds", 0.5), seed=9)
    with cam.layer(cv, 0.45):
        with lit(cv, amb):
            _houses(cv, P, t, st.get("lights", 0.0))
            pave = mix("#b9b2a6", P["sand"], 0.3)
            cv.drawRect(skia.Rect.MakeLTRB(-3000, 896, 4000, 2600), fill(pave, shader=lin((0, 896), (0, 1300), [
                shade(pave, 0.8), shade(pave, 1.0)])))
            for i in range(30):      # lamp posts and benches along the prom
                x = -900 + 160 * i
                if i % 4 == 0:
                    cv.drawLine(x, 900, x, 640, stroke("#2f5f6f", 10))
                    cv.drawCircle(x, 632, 16, fill("#f4f1ea"))
    with cam.layer(cv, 0.6):
        _gulls(cv, t, st.get("gulls", 2), seed=3, y0=200)
    img = dof(to_bgr_float(s1), st.get("bg_blur", 2.0 + max(0.0, (cam.zoom - 1.2) * 3.0)), bokeh=0.3, thr=0.92)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    teens = st.get("teens", [])
    with cam.layer(cv, 1.0):
        with lit(cv, amb, P["key"], P["key_k"], cam.to_screen(1.0, 900, 300), 1500 * cam.zoom):
            for p in teens:
                q = dict(p)
                q.setdefault("t", t)
                q.setdefault("rail_y", (RAIL_Y - p["y"]) / p["s"])
                young(cv, p["x"], p["y"], p["s"], q, part="body")
            _railing(cv, P)
            _wall_face(cv, P, t)
            for p in teens:
                q = dict(p)
                q.setdefault("t", t)
                q.setdefault("rail_y", (RAIL_Y - p["y"]) / p["s"])
                young(cv, p["x"], p["y"], p["s"], q, part="arms")
            g = skia.Path()
            g.addRect(skia.Rect.MakeLTRB(-1400, WALL_BOT, 2400, 4000))
            cv.drawPath(g, fill(P["sand"], shader=lin((0, WALL_BOT), (0, 2600), [shade(P["sand"], 0.85), P["sand"]])))
            cv.drawRect(skia.Rect.MakeLTRB(-1400, WALL_BOT, 2400, WALL_BOT + 40), fill("#000", 0.18, blur=14))
            for i in range(160):
                u = hash01(i, 31)
                y = WALL_BOT + 30 + 1200 * u ** 1.4
                x = -800 + 2800 * hash01(i, 32)
                cv.drawPath(ellipse(x, y, 4 + 6 * u, 3 + 4 * u), fill(P["sand_lo"], 0.5))
    img = over_premul(img, to_bgra_float(s2))
    fg = st.get("fg", [])
    if fg:
        s3 = new_surface()
        cv = s3.getCanvas()
        cv.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(cv, 1.0):
            with lit(cv, amb, P["key"], P["key_k"], cam.to_screen(1.0, 900, 300), 1500 * cam.zoom):
                _draw_people(cv, fg, t)
        img = over_premul(img, blur_rgba(to_bgra_float(s3), st.get("fg_blur", 6)))
    return PP.finish(img, st)


# ================================================================= over the sea wall, out to sea
WHZ = 760          # the horizon from up on the promenade
WSHORE = 1100
COPE = 1530        # where people sit on the coping


def _coping(cv, P, t, x0=-1400, x1=2400):
    stone = mix("#c4b9a8", P["sand"], 0.2)
    top = poly([(x0, COPE - 40), (x1, COPE - 40), (x1, COPE + 70), (x0, COPE + 70)])
    cv.drawPath(top, fill(stone, shader=lin((0, COPE - 40), (0, COPE + 70), [shade(stone, 0.95), shade(stone, 1.12)])))
    for x in range(x0, x1, 260):
        cv.drawLine(x, COPE - 40, x - 20, COPE + 70, stroke(shade(stone, 0.78), 3, a=0.7))
    for i in range(40):     # lichen
        x = x0 + (x1 - x0) * hash01(i, 21)
        y = COPE - 30 + 90 * hash01(i, 22)
        cv.drawPath(ellipse(x, y, 10 + 18 * hash01(i, 23), 4 + 6 * hash01(i, 24)),
                    fill(("#d9c46a", "#9aa27a", "#e6e0cf")[i % 3], 0.5))
    face = skia.Path()
    face.addRect(skia.Rect.MakeLTRB(x0, COPE + 70, x1, 3000))
    cv.drawPath(face, fill(shade(stone, 0.8), shader=lin((0, COPE + 70), (0, 2300), [shade(stone, 0.85),
                                                                                    shade(stone, 0.6)])))
    cv.drawLine(x0, COPE + 70, x1, COPE + 70, stroke(shade(stone, 1.25), 4))
    for r in range(6):
        y = COPE + 70 + 90 * (r + 1)
        cv.drawLine(x0, y, x1, y, stroke(shade(stone, 0.55), 3, a=0.5))


def render_wall(R, st, t):
    """From the promenade, over the sea wall's coping, out over the beach.
    st: tod, cam, sun, sitters [people dicts: 'annie_back'|'young_back'|
    'walter_back' with pose 'sit'], beach_people [people dicts on the sand,
    world coords of the beach layer], props [fn(cv, t) on the coping],
    storm, scoured, snow, gulls, footprints, rays."""
    t = st.get("tw", t)
    from toon import dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "morning"))
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    amb = st.get("amb", P["amb"])
    sun = st.get("sun")
    storm = st.get("storm", 0.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.1):
        PP.sky(cv, P, t, rect=(-3000, -600, 4000, WHZ + 60), sun=(sun[0], sun[1], sun[2], P["sun_col"]) if sun else None,
               clouds=st.get("clouds", 0.5), seed=st.get("seed", 6))
        if st.get("heavy", 0.0) > 0:
            _clouds_storm(cv, P, t, -300, WHZ - 100, st["heavy"])
    with cam.layer(cv, 0.3):
        _headland(cv, P, t, WHZ, beam=st.get("beam", 0.0), x_off=-120)
    with cam.layer(cv, 0.5):
        _sea(cv, P, t, WHZ, 3600, sun_x=sun[0] if sun else None, chop=st.get("chop", 0.3 + storm))
    with cam.layer(cv, 0.6):
        if st.get("gulls", 0):
            _gulls(cv, t, st["gulls"], seed=st.get("seed", 6), y0=250, scale=0.7)
    with cam.layer(cv, 0.8):
        with lit(cv, amb, P["key"], P["key_k"] * 0.6, cam.to_screen(0.8, *(sun[:2] if sun else (900, 400))), 1400):
            # the beach below, seen from above: surf, wet band, sand
            _surf(cv, P, t, WHZ + 160, WSHORE, storm=storm)
            g = skia.Path()
            g.addRect(skia.Rect.MakeLTRB(-2600, WSHORE - 30, 3600, 2400))
            cv.drawPath(g, fill(P["sand"], shader=lin((0, WSHORE), (0, 1500), [P["wet"], P["sand"]], [0, 0.35])))
            cv.drawRect(skia.Rect.MakeLTRB(-2600, WSHORE - 20, 3600, WSHORE + 60), fill(P["wet_hi"], 0.25, blur=14))
            if st.get("scoured", 0.0) > 0:
                cv.drawRect(skia.Rect.MakeLTRB(-2600, WSHORE - 20, 3600, WSHORE + 220),
                            fill(shade(P["wet"], 0.8), 0.7 * st["scoured"], blur=20))
            for i in range(240):
                x = -1200 + 3200 * hash01(i, 71)
                y = WSHORE + 20 + 420 * hash01(i, 72)
                cv.drawPath(ellipse(x, y, 3, 2), fill(P["sand_lo"], 0.5))
            if st.get("snow", 0.0) > 0:
                for i in range(60):
                    x = -1200 + 3200 * hash01(i, 73)
                    y = WSHORE + 80 + 400 * hash01(i, 74)
                    cv.drawPath(ellipse(x, y, 60 + 80 * hash01(i, 75), 8), fill("#ffffff", 0.7 * st["snow"]))
            if st.get("footprints"):
                for i, (x, y) in enumerate(st["footprints"]):
                    cv.drawPath(ellipse(x + (6 if i % 2 else -6), y, 5, 3), fill(shade(P["sand_lo"], 0.8), 0.6))
            _draw_people(cv, st.get("beach_people", []), t)
    img = dof(to_bgr_float(s1), st.get("bg_blur", 1.5 + max(0.0, (cam.zoom - 1.0) * 2.5)), bokeh=0.35, thr=0.92)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, 1.0):
        with lit(cv, amb, P["key"], P["key_k"], cam.to_screen(1.0, *(sun[:2] if sun else (900, 400))), 1500 * cam.zoom):
            _coping(cv, P, t)
            for fn in st.get("props_back", []):
                fn(cv, t)
            _draw_people(cv, [dict(p, z=p.get("z", 0)) for p in st.get("sitters", [])], t)
            for fn in st.get("props", []):
                fn(cv, t)
    img = over_premul(img, to_bgra_float(s2))
    img = _beach_overlays(img, st, t, cam, P)
    return PP.finish(img, st)


# ================================================================= close-ups (items for D.render_close)
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
OLD = dict(WALTER)
YOUNG_HER = dict(ANNIE)


def sand_bg(kind="dry", tod="morning", seed=0, wet=0.0):
    """a full-frame bed of sand, seen from just above (kind 'dry' | 'wet' |
    'old': the dark, firm sand the storm uncovered, with pebbles and shells)"""
    def fn(cv, t):
        P = light(tod)
        top = {"dry": P["sand"], "wet": mix(P["wet"], P["sand"], 0.4), "old": "#6e6458"}[kind]
        bot = {"dry": P["sand_lo"], "wet": P["wet"], "old": "#4f463e"}[kind]
        cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [top, bot])))
        for i in range(1400):
            x = W * hash01(i, 11, seed)
            y = H * hash01(i, 12, seed)
            r = 1.2 + 3.0 * hash01(i, 13)
            col = (shade(top, 1.25), shade(top, 0.7), "#f4efe6", shade(bot, 0.8))[i % 4]
            cv.drawCircle(x, y, r, fill(col, 0.55))
        for i in range(26):
            y = H * hash01(i, 21, seed)
            p = skia.Path()
            p.moveTo(-50, y)
            for xx in range(-50, W + 60, 60):
                p.lineTo(xx, y + 14 * math.sin(xx / 120 + i))
            cv.drawPath(p, stroke(shade(bot, 0.85), 5, a=0.35 if kind == "dry" else 0.2))
        if kind == "old":
            for i in range(70):     # pebbles and broken shells
                x, y = W * hash01(i, 31, seed), H * hash01(i, 32, seed)
                r = 8 + 26 * hash01(i, 33)
                col = ("#8d867c", "#5f5850", "#b8b0a2", "#3e3a36")[i % 4]
                cv.drawPath(ellipse(x, y, r * 1.3, r), fill(col))
                cv.drawPath(ellipse(x - r * 0.3, y - r * 0.3, r * 0.5, r * 0.3), fill("#ffffff", 0.25))
            for i in range(9):
                x, y = W * hash01(i, 41, seed), H * hash01(i, 42, seed)
                with Xf(cv, x, y, rot=360 * hash01(i, 43), s=0.8 + 0.6 * hash01(i, 44)):
                    sh = skia.Path()
                    sh.moveTo(0, 26)
                    sh.arcTo(skia.Rect.MakeLTRB(-38, -34, 38, 42), 200, 140, False)
                    sh.close()
                    cv.drawPath(sh, fill(("#e6d8c4", "#cdb49a", "#efe4d6")[i % 3]))
                    for k in range(5):
                        a = math.radians(205 + 32 * k)
                        cv.drawLine(0, 24, 36 * math.cos(a), 4 + 36 * math.sin(a), stroke("#a8927a", 2.5, a=0.7))
        if wet > 0 or kind in ("wet", "old"):
            for i in range(40):     # a film of water catching the light
                x, y = W * hash01(i, 51, seed), H * hash01(i, 52, seed)
                cv.drawPath(ellipse(x, y, 60 + 120 * hash01(i, 53), 8 + 10 * hash01(i, 54)),
                            fill("#ffffff", 0.08 + 0.1 * (0.5 + 0.5 * math.sin(t * 2 + i))))
    return fn


def coil_item(sweep_fn, depth=0.0, beep=0.0):
    """the coil from above, sweeping low over the sand; the shaft runs off
    to the top right"""
    def fn(cv, t):
        sw = sweep_fn(t)
        cx, cy = 540 + 260 * sw, 1080
        cv.drawPath(ellipse(cx + 30, cy + 40, 330, 150), fill("#000", 0.28, blur=30))
        rot = -8 + 10 * sw
        with Xf(cv, cx, cy, rot=rot):
            cv.drawPath(ellipse(0, 0, 300, 150), stroke("#1a1b1e", 52))
            cv.drawPath(ellipse(0, -6, 300, 150), stroke("#3a3d44", 14, a=0.8))
            cv.drawPath(ellipse(0, 0, 160, 70), fill("#000", 0.0))
            for a in (-60, 60):
                cv.drawLine(0, 0, 300 * math.cos(math.radians(a)) * 0.7, 150 * math.sin(math.radians(a)) * 0.7,
                            stroke("#1a1b1e", 26))
            cv.drawPath(rrect(-40, -40, 80, 80, 16), fill("#1a1b1e"))
            cv.drawPath(rrect(-30, -32, 60, 20, 6), fill("#4a4e56"))
            if beep > 0:
                g = beep * (0.5 + 0.5 * math.sin(t * 40))
                cv.drawPath(ellipse(0, 0, 300, 150), stroke("#9cff7a", 10, a=0.25 * g, blur=12))
        # shaft, cable
        tx, ty = cx + 40, cy - 30
        cv.drawLine(tx, ty, tx + 900, ty - 1500, stroke("#2a2c30", 46))
        cv.drawLine(tx, ty, tx + 900, ty - 1500, stroke("#6a7078", 12, a=0.6))
        for i in range(16):
            u = i / 16
            px, py = tx + 900 * u, ty - 1500 * u
            cv.drawLine(px - 26, py - 14, px + 26, py + 14, stroke("#111214", 9))
    return fn


def meter_item(level_fn, beep_fn=None):
    """the detector's control box, close: a needle meter and a row of LEDs"""
    def fn(cv, t):
        lv = clamp(level_fn(t))
        cx, cy = 540, 960
        with Xf(cv, cx, cy, rot=-4):
            cv.drawPath(rrect(-380, -300, 760, 600, 60), fill("#000", 0.35, blur=30))
            cv.drawPath(rrect(-370, -310, 740, 600, 56), fill("#23252a", shader=lin((0, -310), (0, 290),
                                                                                       ["#3a3d44", "#1b1c20"])))
            cv.drawPath(rrect(-330, -270, 660, 330, 30), fill("#e9e4d6"))       # the meter face
            cv.drawPath(rrect(-330, -270, 660, 330, 30), stroke("#0e0f12", 8))
            for k in range(11):
                a = math.radians(-140 + 100 * k / 10)
                r0, r1 = 230, 260 if k % 5 == 0 else 245
                cv.drawLine(math.cos(a) * r0, 40 + math.sin(a) * r0, math.cos(a) * r1, 40 + math.sin(a) * r1,
                            stroke("#2a2a2a" if k < 8 else "#c0392b", 5))
            arc = skia.Path()
            arc.addArc(skia.Rect.MakeLTRB(-235, -195, 235, 275), -140, 100)
            cv.drawPath(arc, stroke("#2a2a2a", 3))
            arc2 = skia.Path()
            arc2.addArc(skia.Rect.MakeLTRB(-235, -195, 235, 275), -60, 20)
            cv.drawPath(arc2, stroke("#c0392b", 10))
            PP._text(cv, "SIGNAL", 0, -60, C_FONT, 34, "#2a2a2a")
            jit = (math.sin(t * 37) * 0.02 + math.sin(t * 23) * 0.015) * (0.3 + lv)
            a = math.radians(-140 + 100 * clamp(lv + jit))
            cv.drawLine(0, 40, math.cos(a) * 250, 40 + math.sin(a) * 250, stroke("#b0281c", 7))
            cv.drawCircle(0, 40, 18, fill("#2a2a2a"))
            for k in range(10):        # the LED bar
                on = lv * 10 > k + 0.2
                col = "#5be35b" if k < 6 else ("#f2c230" if k < 8 else "#ff4a3a")
                x = -270 + 60 * k
                cv.drawPath(rrect(x - 22, 140, 44, 70, 8), fill(col if on else "#3a3d40"))
                if on:
                    cv.drawPath(rrect(x - 30, 132, 60, 86, 12), fill(col, 0.35, blur=14))
            for k, lab in enumerate(("TONE", "DEPTH")):
                x = -150 + 300 * k
                cv.drawCircle(x, 250, 26, fill("#111214"))
                cv.drawLine(x, 250, x + 14, 232, stroke("#c9ccd1", 4))
                PP._text(cv, lab, x, 296, C_FONT, 22, "#9aa0a8")
    return fn


C_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def bottle_cap(cv, x, y, r, col="#c0392b", rust=0.5):
    p = skia.Path()
    for i in range(43):
        a = 2 * math.pi * i / 42
        rr = r * (1.0 if i % 2 else 0.9)
        (p.moveTo if i == 0 else p.lineTo)(x + rr * math.cos(a), y + rr * math.sin(a))
    p.close()
    cv.drawPath(p, fill(shade(col, 0.8)))
    cv.drawPath(ellipse(x, y, r * 0.8, r * 0.8), fill(col))
    cv.drawPath(ellipse(x - r * 0.25, y - r * 0.25, r * 0.35, r * 0.2), fill("#ffffff", 0.35))
    for i in range(6):
        cv.drawCircle(x + r * 0.6 * (hash01(i, 3) - 0.5) * 2, y + r * 0.6 * (hash01(i, 4) - 0.5) * 2,
                      r * (0.06 + 0.1 * hash01(i, 5)), fill("#7a4a2a", rust))


def coin(cv, x, y, r, col="#c9c9c4"):
    cv.drawPath(ellipse(x, y, r, r * 0.95), fill(shade(col, 0.8)))
    cv.drawPath(ellipse(x, y - 2, r * 0.92, r * 0.88), fill(col, shader=lin((x - r, y - r), (x + r, y + r),
                                                                            [shade(col, 1.2), col, shade(col, 0.8)])))
    cv.drawPath(ellipse(x, y - 2, r * 0.75, r * 0.72), stroke(shade(col, 0.8), 2))
    prof = spline([(x - r * 0.2, y - r * 0.5), (x + r * 0.2, y - r * 0.45), (x + r * 0.3, y),
                   (x + r * 0.15, y + r * 0.45), (x - r * 0.25, y + r * 0.4), (x - r * 0.1, y)])
    cv.drawPath(prof, fill(shade(col, 0.85)))


def car_keys(cv, x, y, s):
    cv.drawPath(ellipse(x, y, 46 * s, 46 * s), stroke("#b8bcc2", 7 * s))
    with Xf(cv, x + 30 * s, y + 20 * s, rot=30, s=s * 1.1):
        cv.drawPath(rrect(-34, -50, 68, 100, 26), fill("#1f2126"))
        cv.drawCircle(0, -20, 12, fill("#3a3d44"))
        cv.drawCircle(0, 16, 12, fill("#3a3d44"))
        cv.drawPath(rrect(-12, 46, 24, 120, 4), fill("#c9ccd1"))
        for k in range(5):
            cv.drawRect(skia.Rect.MakeLTRB(12, 70 + 18 * k, 20, 80 + 18 * k), fill("#c9ccd1"))
    with Xf(cv, x - 34 * s, y + 30 * s, rot=-20, s=s):
        D._key(cv, 0, 0, 0.8)


def palm_item(kind, k_fn):
    """an old palm held open, a find on it (kind 'cap' | 'coin' | 'keys' | 'ring')"""
    def fn(cv, t):
        k = ease_out(clamp(k_fn(t)))
        x, y = 560, lerp(2300, 1500, k)
        PP.big_hand(cv, x, y, 2.3, 8, OLD, age=1.0, curl=0.12, side=1, view="palm", sleeve=WALTER["jacket"],
                    sleeve_sh=WALTER["jacket_sh"], spread=0.4, thumb=0.2)
        ox, oy = x - 10, y - 2.3 * 105
        if kind == "cap":
            bottle_cap(cv, ox, oy, 70)
        elif kind == "coin":
            coin(cv, ox, oy, 74, "#c9c9c4")
            coin(cv, ox + 70, oy + 50, 56, "#c38a5a")
        elif kind == "keys":
            car_keys(cv, ox, oy, 1.5)
        elif kind == "ring":
            ring_shape(cv, ox, oy, 1.4, t=t)
        # a few grains of sand on the palm
        for i in range(30):
            cv.drawCircle(ox + 180 * (hash01(i, 7) - 0.5), oy + 160 * (hash01(i, 8) - 0.5), 2 + 2 * hash01(i, 9),
                          fill("#c9b48c", 0.8))
    return fn


def bucket_item(k_fn=lambda t: 1.0):
    """his old bucket of forty years of finds"""
    def fn(cv, t):
        x, y = 540, 1130
        cv.drawPath(ellipse(x + 20, y + 470, 380, 60), fill("#000", 0.25, blur=20))
        body = poly([(x - 330, y - 20), (x + 330, y - 20), (x + 250, y + 470), (x - 250, y + 470)])
        cv.drawPath(body, fill("#9aa1a8", shader=lin((x - 330, 0), (x + 330, 0), ["#c9ced4", "#9aa1a8", "#6c737a"])))
        for k in range(3):
            cv.drawLine(x - 320 + 26 * k, y + 120 + 150 * k, x + 320 - 26 * k, y + 120 + 150 * k,
                        stroke("#6c737a", 8, a=0.7))
        for i in range(12):     # rust streaks
            xx = x - 280 + 560 * hash01(i, 3)
            cv.drawLine(xx, y + 10, xx - 8, y + 120 + 200 * hash01(i, 4), stroke("#8a5a3a", 6, a=0.35))
        cv.drawPath(ellipse(x, y - 20, 330, 90), fill("#4a4e54"))
        cv.save()
        cv.clipPath(ellipse(x, y - 20, 318, 82), doAntiAlias=True)
        for i in range(140):    # heaped finds
            u, v = hash01(i, 11), hash01(i, 12)
            px, py = x - 300 + 600 * u, y - 90 + 150 * v - 40 * math.sin(math.pi * u)
            kind = i % 6
            if kind in (0, 1):
                bottle_cap(cv, px, py, 22, ("#c0392b", "#2f6f9f", "#d4a72c", "#3a3a3a")[i % 4], 0.6)
            elif kind == 2:
                coin(cv, px, py, 20, ("#c9c9c4", "#c38a5a")[i % 2])
            elif kind == 3:
                with Xf(cv, px, py, rot=360 * hash01(i, 13)):
                    cv.drawLine(-36, 0, 36, 0, stroke("#7a5a3a", 7))
                    cv.drawLine(-36, -8, -36, 8, stroke("#7a5a3a", 9))
            elif kind == 4:
                cv.drawPath(ellipse(px, py, 18, 12), stroke("#b8bcc2", 5))
            else:
                cv.drawPath(rrect(px - 14, py - 10, 28, 20, 4), fill(("#8a8f96", "#4f7a3a")[i % 2]))
        cv.restore()
        cv.drawPath(ellipse(x, y - 20, 330, 90), stroke("#c9ced4", 14))
        h = skia.Path()
        h.moveTo(x - 320, y - 10)
        h.cubicTo(x - 300, y - 520, x + 300, y - 520, x + 320, y - 10)
        cv.drawPath(h, stroke("#8a9098", 10))
    return fn


def _ring_band(outer, inner):
    band = skia.Path(outer)
    band.addPath(inner)
    band.setFillType(skia.PathFillType.kEvenOdd)
    return band


def ring_shape(cv, x, y, s, tilt=0.35, rot=0.0, t=0.0, glint=0.6, sandy=0.0):
    """a plain gold wedding band, (x, y) its centre"""
    with Xf(cv, x, y, rot=rot, s=s):
        R, Rin = 60, 46
        ry = lerp(1.0, 0.3, tilt)
        cv.drawPath(ellipse(0, 6, R * 1.02, R * ry + 10), fill("#000", 0.2, blur=8))
        outer = ellipse(0, 0, R, R * ry)
        inner = ellipse(0, -4 * ry, Rin, Rin * ry)
        band = _ring_band(outer, inner)
        cv.drawPath(band, fill(GOLD, shader=lin((-R, -R), (R, R), [GOLD_HI, GOLD, GOLD_SH, GOLD])))
        cv.drawPath(ellipse(0, -4 * ry, Rin, Rin * ry), stroke(GOLD_SH, 5))
        cv.drawPath(ellipse(0, 0, R, R * ry), stroke(shade(GOLD_SH, 0.8), 2.5))
        hl = skia.Path()
        hl.addArc(skia.Rect.MakeLTRB(-R + 8, -R * ry + 4, R - 8, R * ry - 4), 200, 70)
        cv.drawPath(hl, stroke("#fffbe0", 6, a=0.9))
        if sandy > 0:
            for i in range(24):
                a = 2 * math.pi * hash01(i, 3)
                cv.drawCircle(math.cos(a) * 53, math.sin(a) * 53 * ry, 2 + 3 * hash01(i, 4), fill("#7a6a58", sandy))
        if glint > 0:
            g = glint * (0.55 + 0.45 * math.sin(t * 4.0))
            gx, gy = -30, -R * ry + 6
            cv.drawCircle(gx, gy, 46, fill("#fff6d0", 0.45 * g, blur=18))
            for a in (0, 90, 45, 135):
                with Xf(cv, gx, gy, rot=a + 10 * math.sin(t)):
                    L = (70 if a in (0, 90) else 34) * g
                    cv.drawLine(-L, 0, L, 0, stroke("#fffdf0", 3.5 if a in (0, 90) else 2, a=0.95))


def dig_item(k_fn):
    """from above: two old hands clawing at the dark wet sand, the hole getting
    deeper, sand flying"""
    def fn(cv, t):
        k = clamp(k_fn(t))
        cx, cy = 540, 860
        rx, ryy = 250 + 50 * k, 140 + 30 * k
        cv.drawPath(ellipse(cx, cy + 30, rx + 70, ryy + 50), fill("#867a6a", 0.8, blur=10))   # the spoil heap rim
        cv.drawPath(ellipse(cx, cy, rx, ryy), fill("#2c2620", shader=lin((0, cy - ryy), (0, cy + ryy),
                                                                         ["#1c1814", "#3e352c"])))
        cv.drawPath(ellipse(cx, cy + ryy * 0.5, rx * 0.7, ryy * 0.35), fill("#5a6670", 0.35 + 0.3 * k, blur=6))
        for sd in (-1, 1):
            ph = (t * 1.5 + (0 if sd < 0 else 0.5)) % 1.0
            dig = math.sin(math.pi * ph) ** 1.5
            x = cx + sd * lerp(230, 150, dig)
            y = lerp(1560, 1300, dig)
            PP.big_hand(cv, x, y, 1.75, sd * lerp(28, 8, dig), OLD, age=1.0, curl=lerp(0.35, 0.7, dig), side=sd,
                        view="back", ring=sd < 0, sleeve=WALTER["jacket"], sleeve_sh=WALTER["jacket_sh"])
            for i in range(10):           # wet sand on the fingers
                cv.drawCircle(x + sd * (30 * (hash01(i, 3) - 0.5) * 6), y - 1.75 * (150 + 60 * hash01(i, 4)),
                              5 + 7 * hash01(i, 5), fill("#4a4036", 0.85))
            if ph > 0.5:                  # a scoop of sand thrown out
                u = (ph - 0.5) / 0.5
                for i in range(16):
                    px = x + sd * (80 + 460 * u) * (0.5 + 0.7 * hash01(i, 3, sd))
                    py = y - 420 - 380 * u * (1 - u) * 2 * hash01(i, 4, sd) + 600 * u * u
                    cv.drawCircle(px, py, 8 + 14 * hash01(i, 5), fill("#5e5246", 1 - u))
    return fn


def ring_sand_item(k_fn):
    """the ring half-buried in the dark old sand; a fingertip brushes it clear"""
    def fn(cv, t):
        k = clamp(k_fn(t))
        x, y = 540, 1040
        ring_shape(cv, x, y, 2.6, tilt=0.55, rot=-12, t=t, glint=0.2 + 0.8 * k, sandy=0.8 * (1 - k))
        cover = 1 - ease_out(clamp(k * 1.2))
        if cover > 0:            # sand still over most of it
            for i in range(60):
                a = 2 * math.pi * hash01(i, 3)
                r = 150 * hash01(i, 4) ** 0.5
                px, py = x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 0.7 + 10
                if px > x - 260 + 520 * (1 - cover):
                    cv.drawCircle(px, py, 22 + 26 * hash01(i, 5), fill(("#6e6458", "#5a5248", "#7a7064")[i % 3]))
        # the fingertip sweeping across
        fx = lerp(820, 200, ease_io(clamp(k * 1.3)))
        if k < 0.9:
            PP.big_hand(cv, fx + 380, 1180, 1.6, -96, OLD, age=1.0, curl=0.3, side=1, view="back", ring=True,
                        sleeve=WALTER["jacket"], sleeve_sh=WALTER["jacket_sh"])
    return fn


def ring_held_item(k_fn):
    """the ring held up between finger and thumb against the rising sun, the
    sun right in the middle of it"""
    def fn(cv, t):
        k = ease_out(clamp(k_fn(t)))
        y = lerp(1420, 820, k)
        PP.big_hand(cv, 610, y + 820, 2.2, -8, OLD, age=1.0, curl=0.62, side=1, view="back", thumb=0.9, ring=True,
                    sleeve=WALTER["jacket"], sleeve_sh=WALTER["jacket_sh"])
        ring_shape(cv, 560, y + 170, 3.1, tilt=0.06, rot=4, t=t, glint=1.0)
    return fn


def sun_bg(x, y, r=120, tod="dawn"):
    """a low sun over the sea (for the blurred background of a close-up)"""
    def fn(cv, t):
        P = light(tod)
        cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [P["sky_top"], P["sky_bot"],
                                                                                   P["sea_far"], P["sea_near"]],
                                                                    [0, 0.5, 0.62, 1])))
        cv.drawCircle(x, y, r * 4, fill(P["sun_col"], 0.35, blur=r * 1.5))
        cv.drawCircle(x, y, r, fill("#fff8e6"))
        for i in range(30):
            yy = H * 0.62 + 20 + 26 * i
            w = (220 - 5 * i) * (0.6 + 0.4 * hash01(i, 3))
            cv.drawPath(rrect(x - w / 2 + 30 * math.sin(t + i), yy, w, 6, 3), fill("#fff1cc", 0.5))
    return fn


def engraving_item(u_fn, text="W & A · Forever"):
    """the ring big and tilted toward us: through the opening we see the inside
    of the far wall, and the engraving on it slides round into view as he
    turns the ring (u_fn(t): how far round, 0 = centred)"""
    def fn(cv, t):
        u0 = u_fn(t)
        R, Rin, ry, h = 430, 392, 0.44, 190
        cx, cy = 540, 900
        with Xf(cv, cx, cy, rot=-6):
            top_o = ellipse(0, 0, R, R * ry)
            top_i = ellipse(0, 0, Rin, Rin * ry)
            bot_o = ellipse(0, h, R, R * ry)
            bot_i = ellipse(0, h, Rin, Rin * ry)
            cv.drawPath(ellipse(0, h + 70, R * 1.05, R * ry * 0.9), fill("#000", 0.22, blur=40))
            # the outside of the near wall
            body = skia.Path(bot_o)
            body.addRect(skia.Rect.MakeLTRB(-R, 0, R, h))
            cv.drawPath(body, fill(GOLD, shader=lin((-R, 0), (R, 0), [GOLD_SH, GOLD, GOLD_HI, GOLD, GOLD_SH],
                                                    [0, 0.25, 0.45, 0.7, 1])))
            cv.drawPath(bot_o, stroke(shade(GOLD_SH, 0.8), 3))
            spec = skia.Path()
            spec.addArc(skia.Rect.MakeLTRB(-R * 0.9, h * 0.35 - R * ry * 0.9, R * 0.9, h * 0.35 + R * ry * 0.9), 30, 120)
            cv.drawPath(spec, stroke("#fff8d8", 16, a=0.55, blur=4))
            # the top edge of the band
            cv.drawPath(_ring_band(top_o, top_i), fill(GOLD_HI, shader=lin((-R, -R * ry), (R, R * ry),
                                                                            ["#fff4c4", GOLD_HI, GOLD, GOLD_HI])))
            # the inside of the far wall
            cv.save()
            cv.clipPath(top_i, doAntiAlias=True)
            cv.drawPath(top_i, fill(GOLD, shader=lin((0, -Rin * ry), (0, h), [shade(GOLD, 0.72), shade(GOLD, 0.95),
                                                                             shade(GOLD, 0.8)])))
            # the engraving, along the middle of the far wall
            f = PP._font(SERIF_I, 92)
            widths = [f.measureText(ch) + 4 for ch in text]
            tw = sum(widths)
            acc = -tw / 2 + u0
            for ch, wch in zip(text, widths):
                uc = acc + wch / 2
                acc += wch
                a = 1.5 * math.pi + uc / Rin
                sa = -math.sin(a)
                if sa < 0.15:
                    continue
                px = Rin * math.cos(a)
                py = Rin * ry * math.sin(a) + h * 0.62
                ang = math.degrees(math.atan2(Rin * ry * math.cos(a), -Rin * math.sin(a)))
                with Xf(cv, px, py, rot=ang, sx=sa ** 0.85, sy=1.0):
                    PP._text(cv, ch, 1.5, 2.5, SERIF_I, 92, "#fff3c0", a=0.5 * sa)
                    PP._text(cv, ch, 0, 0, SERIF_I, 92, "#5e3f0c", a=0.92 * sa)
            # through the ring: the opening
            cv.drawPath(bot_i, skia.Paint(BlendMode=skia.BlendMode.kClear, AntiAlias=True))
            cv.restore()
            cv.drawPath(top_i, stroke(GOLD_SH, 4))
            cv.drawPath(top_o, stroke(shade(GOLD_SH, 0.9), 3))
            g = 0.6 + 0.4 * math.sin(t * 2.5)
            gx, gy = -R * 0.55, -R * ry * 0.75
            cv.drawCircle(gx, gy, 70, fill("#fff6d0", 0.45 * g, blur=26))
            for a in (0, 90):
                with Xf(cv, gx, gy, rot=a + 8 * math.sin(t * 0.8)):
                    cv.drawLine(-110 * g, 0, 110 * g, 0, stroke("#fffdf0", 4, a=0.9))
    return fn


def chain_item(k_fn):
    """his hands hold a thin chain; the ring slides down to the bottom of it"""
    def fn(cv, t):
        k = clamp(k_fn(t))
        lx, ly, rx_, ry_ = 230, 700, 850, 700
        PP.big_hand(cv, lx - 40, ly + 420, 1.5, 20, OLD, age=1.0, curl=0.6, side=-1, view="back", thumb=0.8,
                    sleeve=WALTER["jacket"], sleeve_sh=WALTER["jacket_sh"])
        PP.big_hand(cv, rx_ + 40, ry_ + 420, 1.5, -20, OLD, age=1.0, curl=0.6, side=1, view="back", thumb=0.8,
                    ring=True, sleeve=WALTER["jacket"], sleeve_sh=WALTER["jacket_sh"])
        sag = 520
        ch = skia.Path()
        ch.moveTo(lx, ly)
        ch.quadTo(540, ly + sag * 2 - 0, rx_, ry_)
        cv.drawPath(ch, stroke("#a88a2c", 6))
        cv.drawPath(ch, stroke("#f2dc8a", 2.5, a=0.8))
        u = lerp(0.12, 0.5, ease_io(k))       # where the ring is along the chain
        bx = (1 - u) ** 2 * lx + 2 * (1 - u) * u * 540 + u * u * rx_
        by = (1 - u) ** 2 * ly + 2 * (1 - u) * u * (ly + sag * 2) + u * u * ry_
        ring_shape(cv, bx, by + 50, 1.3, tilt=0.1, rot=8 * math.sin(t * 2), t=t, glint=0.4 + 0.6 * k)
    return fn


def coping_bg(tod="dawn"):
    def fn(cv, t):
        P = light(tod)
        stone = mix("#c4b9a8", P["sand"], 0.2)
        cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [P["sky_bot"], P["sea_far"],
                                                                                   P["sea_near"]], [0, 0.35, 0.6])))
        top = poly([(-100, 1250), (W + 100, 1180), (W + 100, H + 100), (-100, H + 100)])
        cv.drawPath(top, fill(stone, shader=lin((0, 1200), (0, H), [shade(stone, 1.1), shade(stone, 0.85)])))
        for i in range(60):
            x, y = W * hash01(i, 21), 1260 + 640 * hash01(i, 22)
            cv.drawPath(ellipse(x, y, 16 + 30 * hash01(i, 23), 6 + 10 * hash01(i, 24)),
                        fill(("#d9c46a", "#9aa27a", "#e6e0cf")[i % 3], 0.55))
    return fn


def mugs_item(n=2, steam=1.0, flowers_k=0.0, thermos_on=True):
    """on the coping: the thermos and their two mugs (or just hers, and flowers)"""
    def fn(cv, t):
        if thermos_on:
            thermos(cv, 300, 1500, 2.0)
        if n >= 1:
            mug(cv, 600, 1440, 2.2, MUG_HERS, steam=steam, t=t, empty=steam <= 0)
        if n >= 2:
            mug(cv, 860, 1480, 2.2, MUG_HIS, steam=steam, t=t + 1.3)
        if flowers_k > 0:
            flowers(cv, 760, 1600, 2.2 * flowers_k, t)
    return fn


def surf_hand_item(k_fn):
    """1986: her hand in the surf; the ring slides off her finger and is gone"""
    def fn(cv, t):
        k = clamp(k_fn(t))
        P = light("summer")
        wy = 1180 + 20 * math.sin(t * 2.2)
        rise = 120 * math.sin(t * 3) * (1 - k)
        PP.big_hand(cv, 520, 1500 - rise, 2.0, 12, YOUNG_HER, age=0.0, curl=0.15, side=1, view="back", spread=0.7,
                    ring=False)
        # the ring: on the finger, then sliding off the tip and falling into the foam
        fx, fy = 520 + 2.0 * (54 - 2 * 36) - 10, 1500 - rise - 2.0 * (170 + 40)
        if k < 0.35:
            rx, ry = fx, fy - 140 * ease_in(k / 0.35)
            a = 1.0
        else:
            u = (k - 0.35) / 0.65
            rx, ry = fx - 60 * u, fy - 140 + 520 * ease_in(u)
            a = 1 - clamp((ry - wy) / 120)
        if a > 0:
            cv.saveLayerAlpha(None, int(255 * a))
            ring_shape(cv, rx, ry, 0.9, tilt=0.6, rot=20 + 200 * k, t=t, glint=1.0)
            cv.restore()
        # the sea over her wrist
        band = skia.Path()
        band.moveTo(-100, wy)
        for xx in range(-100, W + 101, 30):
            band.lineTo(xx, wy + 14 * math.sin(xx / 60 + t * 3) + 6 * math.sin(xx / 17 + t * 5))
        band.lineTo(W + 100, H + 100)
        band.lineTo(-100, H + 100)
        band.close()
        cv.drawPath(band, fill(P["sea_near"], 0.9, shader=lin((0, wy), (0, H), [mix(P["sea_near"], "#ffffff", 0.25),
                                                                               P["sea_near"]])))
        foam = skia.Path()
        foam.moveTo(-100, wy)
        for xx in range(-100, W + 101, 30):
            foam.lineTo(xx, wy + 14 * math.sin(xx / 60 + t * 3) + 6 * math.sin(xx / 17 + t * 5))
        cv.drawPath(foam, stroke("#ffffff", 14, a=0.9))
        for i in range(60):
            cv.drawCircle(W * hash01(i, 3), wy + 30 + 400 * hash01(i, 4), 4 + 10 * hash01(i, 5),
                          fill("#ffffff", 0.35 + 0.3 * math.sin(t * 4 + i)))
        if k > 0.55:              # the last glint under the water
            u = (k - 0.55) / 0.45
            cv.drawCircle(fx - 60, wy + 60 + 100 * u, 30 * (1 - u), fill("#fff6c0", 0.8 * (1 - u), blur=10))
    return fn


def his_hand_item(k_fn):
    """his left hand with his own ring; her ring comes to his finger... and stops"""
    def fn(cv, t):
        k = clamp(k_fn(t))
        PP.big_hand(cv, 300, 1460, 2.0, 35, OLD, age=1.0, curl=0.1, side=-1, view="back", spread=0.3, ring=True,
                    sleeve=WALTER["jacket"], sleeve_sh=WALTER["jacket_sh"])
        a = ease_io(clamp(k / 0.5)) - ease_io(clamp((k - 0.62) / 0.38))
        rx, ry = lerp(840, 575, a), lerp(640, 1010, a)
        PP.big_hand(cv, rx + 215, ry + 185, 1.5, -50, OLD, age=1.0, curl=0.7, side=1, view="back", thumb=0.9,
                    sleeve=WALTER["jacket"], sleeve_sh=WALTER["jacket_sh"])
        ring_shape(cv, rx, ry, 1.1, tilt=0.3, rot=-30, t=t, glint=0.7)
    return fn


def render_close(R, st, t):
    """D.render_close in this film's light.  st: tod, bg (top, bottom) or
    bg_fn(cv, t) (drawn before the depth blur), bokeh n, bokeh_cols, bg_blur,
    items [fn(cv, t)] drawn through cam, amb, key_mul, key_at, blur, rays,
    snowfall, rain"""
    t = st.get("tw", t)
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    P = light(st.get("tod", "morning"))
    cam = st.get("cam") or WD.Camera()
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    top, bot = st.get("bg", (P["sky_bot"], P["sand"]))
    cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [top, bot])))
    seed = st.get("seed", 0)
    cols = st.get("bokeh_cols", (P["key"], "#ffffff", P["sky_bot"], P["haze"]))
    for i in range(st.get("bokeh", 22)):
        x = W * hash01(i, 51, seed) + 30 * math.sin(t * 0.3 + i)
        y = H * hash01(i, 52, seed)
        cv.drawCircle(x, y, 50 + 90 * hash01(i, 53), fill(cols[i % len(cols)], 0.18, blur=8))
    if st.get("bg_fn"):
        with cam.layer(cv, st.get("bg_depth", 0.85)):
            st["bg_fn"](cv, t)
    img = dof(to_bgr_float(s), st.get("bg_blur", 10), bokeh=0.5, thr=0.9)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, 1.0):
        with lit(cv, st.get("amb", P["amb"]), P["key"], P["key_k"] * st.get("key_mul", 0.8),
                 st.get("key_at", (200, 200)), 1600):
            for item in st.get("items", []):
                item(cv, t)
    img = over_premul(img, blur_rgba(to_bgra_float(s2), st.get("blur", 0.0)))
    img = D._overlays(img, st, t, cam)
    if st.get("rain", 0) > 0:
        s3 = new_surface()
        c3 = s3.getCanvas()
        c3.clear(skia.Color4f(0, 0, 0, 0))
        _rain(c3, t, st["rain"])
        img = over_premul(img, to_bgra_float(s3))
    return PP.finish(img, st)


def sky_bg(tod="after", sun=(700, 1450, 95), clouds=0.8, seed=3):
    """looking straight up into the sky (a POV for render_close's bg_fn)"""
    def fn(cv, t):
        P = light(tod)
        PP.sky(cv, P, t, rect=(-300, -300, W + 300, H + 300), sun=(sun[0], sun[1], sun[2], P["sun_col"]),
               clouds=clouds, seed=seed)
    return fn


def gulls_item(n=4, seed=2, y0=600, scale=2.2):
    def fn(cv, t):
        _gulls(cv, t, n, seed=seed, y0=y0, scale=scale)
    return fn
