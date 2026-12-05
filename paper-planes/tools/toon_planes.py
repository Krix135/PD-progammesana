"""Sets, characters and props for "The Paper Planes" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the same style as The Umbrella Girl
(it reuses that series' renderer, faces, handwriting and rain).  New here:

  buildings   two facing apartment blocks round a courtyard: hers (cream
              plaster, geraniums) and his (red brick).  era="young" (1964:
              washing line, bicycle) or era="now" (Willow Court care home: the
              sign, a ramp and handrail, a wheelchair, a nurse, a bird feeder)
  views       corner()  the courtyard from inside the corner, both windows
              facade()  one building straight on (window shots, the pull-back)
              pov()     from inside her room, out across to his window
              insert()  close-ups: notes, hands, folding, the photo
  people      bust(): Rose and Tom at their windows, at 18 or at 80
              (age adds white hair, glasses, wrinkles; the same red cardigan)
  props       a 3D paper plane (any heading, bank and pitch), the unfolded
              note with its creases and handwriting, hands young and old,
              folding a plane, the wedding photo, snow and falling leaves

Units: a building facade is drawn in its own local frame: x across, y down,
the ground at y = FH.  Windows sit on a grid; the "hero" window of each
building (third floor, middle) is HERO.
"""
import math
import os
import sys

import cv2
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
UG = os.path.abspath(os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
if UG not in sys.path:
    sys.path.insert(0, UG)

import engine as E  # noqa: E402
import toon_cafe as CF  # noqa: E402
import toon_chars as C  # noqa: E402
from toon_gfx import (ADD, Layer, W, H, Xf, blink_curve, clamp, ease_io, ease_out, ellipse, fill, hash01,  # noqa: E402
                      lerp, lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke,
                      to_bgr_float, to_bgra_float, wobble)

# ================================================================= light
TOD = {
    "dawn": dict(sky_top="#e6a083", sky_bot="#fde1bf", amb=(1.0, 0.92, 0.84), key="#ffc68c", key_k=0.5,
                 win_in="#3a2a24", lamp=0.45, haze="#ffd8b0"),
    "day": dict(sky_top="#86b0da", sky_bot="#dfeaf2", amb=(1.0, 0.99, 0.97), key="#fff1d0", key_k=0.25,
                win_in="#2a2c33", lamp=0.0, haze="#e9eff4"),
    "rain": dict(sky_top="#56606c", sky_bot="#939ca7", amb=(0.66, 0.72, 0.8), key="#c8d6ec", key_k=0.06,
                 win_in="#1b1f27", lamp=0.8, haze="#8a96a4"),
    "snow": dict(sky_top="#a9b6c7", sky_bot="#e8edf3", amb=(0.88, 0.92, 1.0), key="#ffffff", key_k=0.1,
                 win_in="#252933", lamp=0.65, haze="#e3e9f0"),
    "autumn": dict(sky_top="#d99a63", sky_bot="#f5d6a6", amb=(1.0, 0.9, 0.78), key="#ffbb72", key_k=0.45,
                   win_in="#33261f", lamp=0.3, haze="#ffd2a0"),
    "sunset": dict(sky_top="#b9483f", sky_bot="#f5a862", amb=(1.0, 0.74, 0.6), key="#ff9150", key_k=0.62,
                   win_in="#2a1918", lamp=0.75, haze="#ffa070"),
    "dusk": dict(sky_top="#383c63", sky_bot="#c27766", amb=(0.66, 0.62, 0.74), key="#ffa77a", key_k=0.3,
                 win_in="#1a1418", lamp=1.0, haze="#c88a80"),
}


def palette(tod):
    """'dawn' or ('dawn', 'sunset', k) -> a palette dict (colours as tuples)"""
    if isinstance(tod, str):
        tod = (tod,)
    a = TOD[tod[0]]
    if len(tod) == 1:
        return dict(a)
    b, k = TOD[tod[1]], tod[2]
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


# ================================================================= buildings
FW0, FW1 = -1000, 2500          # facade extent (local x)
FH = 2300                       # ground line (local y)
ROWS = [450, 850, 1250, 1650]
COLS = [750 + 500 * k for k in range(-3, 4)]
HERO = (750, 1250)
WIN_W, WIN_H = 240, 340
FACE = (HERO[0], HERO[1] + 78)  # where a person's face sits in the hero window
BUST_S = 0.5

BLD = {
    "hers": dict(wall="#e7d6ba", wall_sh="#c9b596", trim="#f6f0e5", sill="#d7cab3", shutter="#7b9474",
                 brick=False, roof="#6a5650", door="#5d6f5a"),
    "his": dict(wall="#a5553e", wall_sh="#83402e", trim="#f3eee5", sill="#d0c7b7", shutter=None,
                brick=True, roof="#4b484f", door="#3d4a63"),
}
_BRICK = {}


def _brick_path(x0, x1, y0, y1):
    key = (x0, x1, y0, y1)
    if key not in _BRICK:
        p = skia.Path()
        bh, bw = 34, 92
        r = 0
        y = y0
        while y < y1:
            p.moveTo(x0, y)
            p.lineTo(x1, y)
            off = (bw / 2) * (r % 2)
            x = x0 - off
            while x < x1:
                p.moveTo(x, y)
                p.lineTo(x, y + bh)
                x += bw
            y += bh
            r += 1
        _BRICK[key] = p
    return _BRICK[key]


def win_rect(cx, cy, w=WIN_W, h=WIN_H):
    return skia.Rect.MakeLTRB(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def opening(cx, cy, w=WIN_W, h=WIN_H):
    """the glazed opening inside the frame"""
    return skia.Rect.MakeLTRB(cx - w / 2 + 16, cy - h / 2 + 16, cx + w / 2 - 16, cy + h / 2 - 12)


def window_back(cv, cx, cy, P, B, lamp=0.0, curtain=0.4, seed=0, w=WIN_W, h=WIN_H):
    """the room behind the glass: dark interior, a lamp glow, curtains"""
    o = opening(cx, cy, w, h)
    cv.drawRect(o, fill(P["win_in"]))
    if lamp > 0.01:
        cv.drawRect(o, fill("#000", lamp, shader=rad((cx + 40, cy - 30), h * 0.9,
                                                     [(255, 196, 120), (150, 90, 50), (40, 25, 20)], [0, 0.5, 1])))
    # back wall picture / shelf hint
    cv.drawRect(skia.Rect.MakeLTRB(cx - 60 + 40 * hash01(seed, 3), cy - 70, cx - 10 + 40 * hash01(seed, 3), cy - 20),
                fill("#000", 0.18))
    if curtain > 0:
        cw = (o.width() / 2) * curtain
        for sd in (-1, 1):
            x_edge = o.left() if sd < 0 else o.right()
            p = skia.Path()
            p.moveTo(x_edge, o.top())
            p.lineTo(x_edge - sd * cw, o.top())
            p.cubicTo(x_edge - sd * cw * 0.6, o.top() + o.height() * 0.4, x_edge - sd * cw * 1.1, o.top() + o.height() * 0.8,
                      x_edge - sd * cw * 0.7, o.bottom())
            p.lineTo(x_edge, o.bottom())
            p.close()
            col = "#c9b38f" if B is BLD["hers"] else "#8d9aa6"
            cv.drawPath(p, fill(col, 0.85, shader=lin((x_edge, 0), (x_edge - sd * cw, 0), [shade(col, 0.7), col])))


def window_front(cv, cx, cy, P, B, open_k=0.0, refl=1.0, flowers=False, t=0.0, w=WIN_W, h=WIN_H, snow=0.0,
                 frost=0.0):
    """frame, two sashes (the lower one slides up by open_k), glass, sill"""
    r = win_rect(cx, cy, w, h)
    o = opening(cx, cy, w, h)
    trim = B["trim"]
    # reveal shadow + frame
    frame = skia.Path()
    frame.addRect(r)
    frame.addRect(o)
    frame.setFillType(skia.PathFillType.kEvenOdd)
    rv = skia.Path()
    rv.addRect(skia.Rect.MakeLTRB(r.left() - 14, r.top() - 18, r.right() + 14, r.bottom()))
    rv.addRect(o)
    rv.setFillType(skia.PathFillType.kEvenOdd)
    cv.drawPath(rv, fill(shade(B["wall"], 0.82)))
    cv.drawPath(frame, fill(trim))
    # lintel
    cv.drawRect(skia.Rect.MakeLTRB(r.left() - 22, r.top() - 34, r.right() + 22, r.top() - 4), fill(shade(trim, 0.96)))
    cv.drawRect(skia.Rect.MakeLTRB(r.left() - 22, r.top() - 8, r.right() + 22, r.top() - 2), fill("#000", 0.12))
    mid = (o.top() + o.bottom()) / 2
    rail = 12
    lift = open_k * (mid - o.top() - 6)
    sky = mix(P["sky_top"], P["sky_bot"], 0.6)

    def pane(top, bot, a=0.33):
        rc = skia.Rect.MakeLTRB(o.left() + rail, top, o.right() - rail, bot)
        cv.drawRect(rc, fill(sky, a * refl))
        hp = skia.Path()
        hp.moveTo(rc.left() + rc.width() * 0.25, rc.top())
        hp.lineTo(rc.left() + rc.width() * 0.55, rc.top())
        hp.lineTo(rc.left() + rc.width() * 0.15, rc.bottom())
        hp.lineTo(rc.left() - rc.width() * 0.15, rc.bottom())
        hp.close()
        cv.save()
        cv.clipRect(rc)
        cv.drawPath(hp, fill("#ffffff", 0.16 * refl))
        if frost > 0:
            cv.drawRect(rc, fill("#e8eef6", 0.35 * frost, blur=6))
        cv.restore()
        return rc

    # upper sash (fixed)
    pane(o.top() + rail, mid - rail / 2)
    up = skia.Rect.MakeLTRB(o.left(), o.top(), o.right(), mid + rail / 2)
    sash = skia.Path()
    sash.addRect(up)
    sash.addRect(skia.Rect.MakeLTRB(up.left() + rail, up.top() + rail, up.right() - rail, up.bottom() - rail))
    sash.setFillType(skia.PathFillType.kEvenOdd)
    cv.drawPath(sash, fill(shade(trim, 0.97)))
    cv.drawLine(cx, up.top() + rail, cx, up.bottom() - rail, stroke(shade(trim, 0.97), 6))
    # lower sash (slides up)
    lo_top, lo_bot = mid - rail / 2 - lift, o.bottom() - lift
    pane(lo_top + rail, lo_bot - rail)
    lo = skia.Rect.MakeLTRB(o.left(), lo_top, o.right(), lo_bot)
    sash = skia.Path()
    sash.addRect(lo)
    sash.addRect(skia.Rect.MakeLTRB(lo.left() + rail, lo.top() + rail, lo.right() - rail, lo.bottom() - rail))
    sash.setFillType(skia.PathFillType.kEvenOdd)
    cv.drawPath(sash, fill(trim))
    cv.drawLine(cx, lo.top() + rail, cx, lo.bottom() - rail, stroke(trim, 6))
    cv.drawRect(skia.Rect.MakeLTRB(lo.left(), lo.bottom() - 4, lo.right(), lo.bottom() + 2), fill("#000", 0.15))
    # sill
    cv.drawRect(skia.Rect.MakeLTRB(r.left() - 26, r.bottom() - 2, r.right() + 26, r.bottom() + 20), fill(B["sill"]))
    cv.drawRect(skia.Rect.MakeLTRB(r.left() - 26, r.bottom() + 20, r.right() + 26, r.bottom() + 30), fill("#000", 0.18,
                                                                                                         blur=3))
    if snow > 0:
        cv.drawPath(rrect(r.left() - 28, r.bottom() - 12 * snow, w + 56, 14 * snow, 6), fill("#f4f7fb"))
    if B.get("shutter") and flowers is not None:
        for sd in (-1, 1):
            x = r.left() - 70 if sd < 0 else r.right() + 8
            sh = skia.Rect.MakeLTRB(x, r.top() - 4, x + 62, r.bottom())
            cv.drawRect(sh, fill(B["shutter"]))
            for k in range(9):
                yy = sh.top() + 14 + k * (sh.height() - 20) / 9
                cv.drawLine(x + 8, yy, x + 54, yy + 8, stroke(shade(B["shutter"], 0.75), 3))
    if flowers:
        flower_box(cv, cx, r.bottom() + 20, w + 30, t)


def flower_box(cv, cx, y, w, t):
    """a window box of red geraniums"""
    y += 14
    box = skia.Rect.MakeLTRB(cx - w / 2, y, cx + w / 2, y + 56)
    for i in range(16):
        x = cx - w / 2 + 10 + (w - 20) * hash01(i, 71)
        yy = y - 4 - 18 * hash01(i, 72)
        sw = 3 * math.sin(t * 1.3 + i)
        cv.drawPath(ellipse(x + sw, yy, 22, 16), fill("#3f6b35"))
        cv.drawPath(ellipse(x + sw - 4, yy - 4, 12, 8), fill("#5c8a48", 0.8))
    for i in range(9):
        x = cx - w / 2 + 18 + (w - 36) * hash01(i, 73)
        yy = y - 16 - 16 * hash01(i, 74)
        sw = 3 * math.sin(t * 1.3 + i * 0.7)
        for j in range(5):
            a = j * 1.2566 + i
            cv.drawCircle(x + sw + 9 * math.cos(a), yy + 9 * math.sin(a), 8, fill("#d6303a"))
        cv.drawCircle(x + sw, yy, 6, fill("#f05a5a"))
    cv.drawPath(rrect(box.left(), box.top(), box.width(), box.height(), 6), fill("#8a5a3a"))
    cv.drawRect(skia.Rect.MakeLTRB(box.left(), box.top(), box.right(), box.top() + 10), fill("#a06a45"))


def facade(cv, bld, P, t, era="young", x0=FW0, x1=FW1, hero_back=False, lit_seed=0, snow=0.0, door=True,
           hero=True):
    """One building, straight on, in local coordinates.  The hero window is left
    out (hero=False) when the caller draws it in layers round a person."""
    B = BLD[bld]
    # wall
    cv.drawRect(skia.Rect.MakeLTRB(x0, -60, x1, FH), fill(B["wall"], shader=lin((0, -60), (0, FH),
                                                                                  [shade(B["wall"], 1.04), B["wall"],
                                                                                   shade(B["wall"], 0.9)])))
    if B["brick"]:
        cv.drawPath(_brick_path(x0, x1, -40, FH - 420), stroke(shade(B["wall"], 0.72), 2.2, a=0.55))
        cv.drawPath(_brick_path(x0, x1, -40, FH - 420), stroke(shade(B["wall"], 1.25), 1.0, a=0.18))
    else:
        for i in range(26):   # plaster stains
            x = x0 + (x1 - x0) * hash01(i, 81)
            y = -40 + FH * hash01(i, 82)
            cv.drawPath(ellipse(x, y, 60 + 120 * hash01(i, 83), 30 + 80 * hash01(i, 84)),
                        fill(B["wall_sh"], 0.12, blur=30))
    # ground floor band (rusticated)
    gb = skia.Rect.MakeLTRB(x0, FH - 420, x1, FH)
    cv.drawRect(gb, fill(shade(B["wall"], 0.85) if B["brick"] else shade(B["wall"], 0.93)))
    for k in range(7):
        y = FH - 420 + k * 60
        cv.drawLine(x0, y, x1, y, stroke("#000", 2, a=0.12))
    # string courses
    for y in (650, 1050, 1450, 1880):
        cv.drawRect(skia.Rect.MakeLTRB(x0, y - 10, x1, y + 12), fill(B["trim"], 0.92))
        cv.drawRect(skia.Rect.MakeLTRB(x0, y + 12, x1, y + 18), fill("#000", 0.12))
    # cornice + roof
    cv.drawRect(skia.Rect.MakeLTRB(x0, -60, x1, 10), fill(shade(B["trim"], 0.95)))
    cv.drawRect(skia.Rect.MakeLTRB(x0, 10, x1, 22), fill("#000", 0.16))
    for k in range(int((x1 - x0) / 60)):
        x = x0 + 20 + k * 60
        cv.drawRect(skia.Rect.MakeLTRB(x, 10, x + 24, 34), fill(shade(B["trim"], 0.9)))
    roof = skia.Path()
    roof.moveTo(x0, -60)
    roof.lineTo(x0, -200)
    roof.lineTo(x1, -200)
    roof.lineTo(x1, -60)
    roof.close()
    cv.drawPath(roof, fill(B["roof"]))
    for k in range(int((x1 - x0) / 520) + 1):
        x = x0 + 200 + k * 520 + 80 * hash01(k, bld == "his")
        cv.drawRect(skia.Rect.MakeLTRB(x, -330, x + 70, -190), fill(shade(B["roof"], 1.2)))
        cv.drawRect(skia.Rect.MakeLTRB(x - 8, -345, x + 78, -325), fill(shade(B["roof"], 0.9)))
    # windows
    for ci, x in enumerate(COLS):
        if x < x0 - 200 or x > x1 + 200:
            continue
        for ri, y in enumerate(ROWS):
            if (x, y) == HERO:
                if hero:
                    window_back(cv, x, y, P, B, lamp=P["lamp"] * 0.8, seed=ci * 7 + ri)
                    window_front(cv, x, y, P, B, flowers=(bld == "hers"), t=t, snow=snow)
                continue
            litk = P["lamp"] * (1.0 if hash01(ci, ri, lit_seed, 5) < 0.3 else 0.0)
            window_back(cv, x, y, P, B, lamp=litk, curtain=0.2 + 0.6 * hash01(ci, ri, 6), seed=ci * 7 + ri)
            window_front(cv, x, y, P, B, flowers=(bld == "hers" and hash01(ci, ri, 9) < 0.25), t=t, snow=snow)
        # ground floor windows
        if door and x == HERO[0]:
            continue
        gw = skia.Rect.MakeLTRB(x - 120, FH - 330, x + 120, FH - 90)
        cv.drawRect(gw, fill(P["win_in"]))
        cv.drawRect(gw, fill(mix(P["sky_top"], P["sky_bot"], 0.6), 0.3))
        cv.drawRect(gw, stroke(B["trim"], 14))
        cv.drawLine(x, gw.top(), x, gw.bottom(), stroke(B["trim"], 8))
    if door:
        _door(cv, HERO[0], B, P, era, bld)
    # drainpipe
    xp = HERO[0] + 250
    cv.drawRect(skia.Rect.MakeLTRB(xp - 9, -40, xp + 9, FH), fill(shade(B["wall"], 0.55)))
    cv.drawRect(skia.Rect.MakeLTRB(xp - 9, -40, xp - 4, FH), fill("#ffffff", 0.12))
    if era == "now" and bld == "hers":
        care_sign(cv, HERO[0], FH - 470)


def _door(cv, x, B, P, era, bld):
    d = skia.Rect.MakeLTRB(x - 110, FH - 380, x + 110, FH)
    cv.drawRect(skia.Rect.MakeLTRB(d.left() - 24, d.top() - 24, d.right() + 24, d.bottom()), fill(B["trim"]))
    if era == "now":
        cv.drawRect(d, fill(P["win_in"]))
        cv.drawRect(d, fill(mix(P["sky_top"], P["sky_bot"], 0.6), 0.35))
        cv.drawLine(x, d.top(), x, d.bottom(), stroke("#9aa3ad", 8))
        cv.drawRect(d, stroke("#9aa3ad", 10))
    else:
        cv.drawRect(d, fill(B["door"]))
        for sd in (-1, 1):
            cv.drawRect(skia.Rect.MakeLTRB(x + sd * 20 - (80 if sd < 0 else 0), d.top() + 30,
                                           x + sd * 20 + (80 if sd > 0 else 0), d.top() + 170), stroke("#000", 4, a=0.2))
        cv.drawCircle(x + 70, FH - 190, 9, fill("#d4b26a"))
        cv.drawPath(ellipse(x, d.top() - 2, 110, 40), fill(P["win_in"]))
    # step
    cv.drawRect(skia.Rect.MakeLTRB(d.left() - 40, FH - 16, d.right() + 40, FH + 8), fill(shade(B["sill"], 0.95)))


def care_sign(cv, x, y):
    """WILLOW COURT · CARE HOME, on a plaque over the door"""
    pl = skia.Rect.MakeLTRB(x - 330, y - 70, x + 330, y + 46)
    cv.drawRect(skia.Rect.MakeLTRB(pl.left() + 6, pl.top() + 8, pl.right() + 6, pl.bottom() + 8), fill("#000", 0.25,
                                                                                                     blur=6))
    cv.drawPath(rrect(pl.left(), pl.top(), pl.width(), pl.height(), 10), fill("#2f4a3a"))
    cv.drawPath(rrect(pl.left() + 8, pl.top() + 8, pl.width() - 16, pl.height() - 16, 7), stroke("#d8c48a", 3))
    _text(cv, "WILLOW COURT", x, y - 4, E.F_XBOLD, 54, "#f3e6c0", spacing=3)
    _text(cv, "CARE HOME", x, y + 34, E.F_BOLD, 30, "#e4d29a", spacing=8)
    # a little leaf emblem
    for sd in (-1, 1):
        cv.drawPath(ellipse(x + sd * 285, y - 12, 14, 26), fill("#8fb37a"))


_FONTS = {}


def _font(path, size):
    k = (path, size)
    if k not in _FONTS:
        f = skia.Font(skia.Typeface.MakeFromFile(path), size)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        f.setSubpixel(True)
        _FONTS[k] = f
    return _FONTS[k]


def _text(cv, s, x, y, path, size, col, spacing=0.0, a=1.0):
    f = _font(path, size)
    if spacing:
        widths = [f.measureText(ch) + spacing for ch in s]
        tw = sum(widths) - spacing
        xx = x - tw / 2
        for ch, wch in zip(s, widths):
            cv.drawString(ch, xx, y, f, fill(col, a))
            xx += wch
    else:
        tw = f.measureText(s)
        cv.drawString(s, x - tw / 2, y, f, fill(col, a))


# ================================================================= people
ROSE = dict(C.MAYA, hair="#8b3a1e", hair_hi="#c4693c", hair_sh="#55200e", brow="#6b331f", lash="#2a140c",
            iris_top="#3b2614", iris_bot="#7d7040", cloth="#b8474c", cloth_sh="#8c3338", cloth_hi="#d3696b",
            inner="#f3eadb", inner_sh="#d7cbb4", button="#f2e6cc")
ROSE_OLD = dict(ROSE, skin="#f0cfbd", skin_sh="#d8ab96", skin_dk="#b98672", blush="#e8948f",
                hair="#e7e4df", hair_hi="#ffffff", hair_sh="#aea89f", brow="#b3aa9e", lash="#5a4a44",
                lips="#c07d78", cloth="#ad4c50", cloth_sh="#86383c", cloth_hi="#c66a6c")
TOM = dict(C.BOY, hair="#4a2d1b", hair_hi="#7c5236", hair_sh="#2a170c", brow="#3a2416",
           cloth="#2f3f5f", cloth_sh="#212d45", cloth_hi="#475a80", inner="#f2f0ea", inner_sh="#d2cec4",
           button="#c9c3b6")
TOM_OLD = dict(TOM, skin="#ebc3a8", skin_sh="#cc9f86", skin_dk="#ad8068", hair="#e5e3df", hair_hi="#ffffff",
               hair_sh="#a8a39b", brow="#d0cbc3", lash="#4a3c36", cloth="#7d6a55", cloth_sh="#5d4e3e",
               cloth_hi="#9a8670", inner="#eef0f3", inner_sh="#cdd1d8")


def _pal(who, age):
    if who == "rose":
        return ROSE_OLD if age > 0.5 else ROSE
    return TOM_OLD if age > 0.5 else TOM


def _P(c, s, x, y):
    return (c[0] + x * s, c[1] + y * s)


def hand(cv, x, y, s, rot, P, age=0.0, open_k=0.6, ring=False, flip=False, back=True):
    """a hand at (x, y) (wrist), pointing along rot (deg, 0 = up); s = px per unit"""
    sx = -1 if flip else 1
    with Xf(cv, x, y, rot=rot, sx=sx * s, sy=s):
        skin, sh = P["skin"], P["skin_sh"]
        cv.drawPath(ellipse(0, -30, 26, 32), fill(skin))
        spread = lerp(4, 16, open_k)
        for i in range(4):
            a = math.radians((i - 1.5) * spread)
            L = (40, 46, 44, 36)[i] * lerp(0.75, 1.0, open_k)
            bx, by = (i - 1.5) * 12, -52
            tx, ty = bx + math.sin(a) * L, by - math.cos(a) * L
            cv.drawLine(bx, by, tx, ty, stroke(skin, 13))
            if age > 0.5:
                mx, my = (bx + tx) / 2, (by + ty) / 2
                cv.drawLine(mx - 4, my, mx + 4, my + 1, stroke(sh, 1.4, a=0.7))
            if ring and i == 2:
                rx, ry = bx + math.sin(a) * L * 0.35, by - math.cos(a) * L * 0.35
                cv.drawLine(rx - 8, ry, rx + 8, ry, stroke("#d9b04a", 4.5))
                cv.drawLine(rx - 6, ry - 1.5, rx + 2, ry - 1.5, stroke("#fff3c0", 1.4, a=0.8))
        # thumb
        cv.drawLine(-22, -26, -40 - 8 * open_k, -50 - 6 * open_k, stroke(skin, 15))
        cv.drawPath(ellipse(4, -24, 18, 14), fill(sh, 0.35, blur=5))
        if age > 0.5:
            for i in range(5):   # age spots and tendons
                cv.drawCircle(-12 + 24 * hash01(i, 91), -40 + 26 * hash01(i, 92), 2.2, fill(P["skin_dk"], 0.4))
            for i in range(3):
                cv.drawLine(-10 + i * 10, -10, -12 + i * 12, -46, stroke(sh, 1.3, a=0.45))


def _arm(cv, c, s, sh_pt, el, hd, P, sleeve, sleeve_sh, cuff=None, age=0.0, hand_rot=None, open_k=0.6, ring=False,
         flip=False, holding=None):
    """upper arm + forearm (sleeved) from the shoulder to the hand (all local units)"""
    a, b, d = _P(c, s, *sh_pt), _P(c, s, *el), _P(c, s, *hd)
    path = skia.Path()
    path.moveTo(*a)
    path.lineTo(*b)
    path.lineTo(*d)
    cv.drawPath(path, stroke(sleeve_sh, 52 * s, cap="round"))
    cv.drawPath(path, stroke(sleeve, 44 * s, cap="round"))
    # cuff band near the wrist
    vx, vy = d[0] - b[0], d[1] - b[1]
    L = math.hypot(vx, vy) + 1e-6
    ux, uy = vx / L, vy / L
    w0 = (d[0] - ux * 8 * s, d[1] - uy * 8 * s)
    cv.drawLine(w0[0] - uy * 22 * s, w0[1] + ux * 22 * s, w0[0] + uy * 22 * s, w0[1] - ux * 22 * s,
                stroke(cuff or sleeve_sh, 9 * s))
    if hand_rot is None:
        hand_rot = math.degrees(math.atan2(ux, -uy))
    hand(cv, d[0] + ux * 2 * s, d[1] + uy * 2 * s, s * 0.95, hand_rot, P, age=age, open_k=open_k, ring=ring,
         flip=flip)
    if holding:
        holding(cv, d[0] + ux * 40 * s, d[1] + uy * 40 * s)


def bust(cv, x, y, s, st, arms_pass="both"):
    """Rose or Tom from the waist up, face centre at (x, y), s = px per unit.
    st: who ('rose'|'tom'), age (0 = 18, 1 = 80), arms ('rest'|'sill'|'wave'|
    'throw'|'hold'|'chin'|'catch'|'push'), k (pose progress), plus the face
    keys of toon_chars (turn, look, lookv, smile, mouth, brow, tear, blink...).
    arms_pass: 'body' (no arms), 'arms' (only arms), 'both'."""
    who = st.get("who", "rose")
    age = st.get("age", 0.0)
    P = st.get("pal_force") or _pal(who, age)
    female = who == "rose"
    t = st.get("t", 0.0)
    c = (x, y)
    st = dict(st)
    st.setdefault("blink", blink_curve(t, 2.1 if female else 0.7))
    st["pal"] = P
    turn = st.get("turn", 0.0)
    dx = turn * 10
    by = math.sin(2 * math.pi * t / 3.8) * 1.4 + st.get("hunch", 0.0) * 8 * age
    if arms_pass in ("body", "both"):
        # back hair
        if female and age <= 0.5:
            C.maya_hair_back(cv, c, s, st)
        elif female:
            _old_bun(cv, c, s, P, st)
        # neck
        cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 56 * s, 12 * s), fill(P["skin_sh"]))
        if age > 0.5:
            for k in range(3):
                cv.drawLine(*_P(c, s, -10 + dx * 0.6, 64 + k * 9), *_P(c, s, 10 + dx * 0.6, 66 + k * 9),
                            stroke(P["skin_dk"], 1.2 * s, a=0.35))
        _torso(cv, c, s, P, who, age, dx, by)
        C.head(cv, c, s, P, st, female=female)
        if age > 0.5:
            _wrinkles(cv, c, s, P, st, female)
        if female and age <= 0.5:
            C.maya_hair_front(cv, c, s, st)
        elif female:
            _old_hair_f(cv, c, s, P, st)
        else:
            _hair_m(cv, c, s, P, st, age)
        if age > 0.5 and st.get("glasses", True):
            _glasses(cv, c, s, st)
    if arms_pass in ("arms", "both"):
        _arms(cv, c, s, P, st, who, age, dx, by)


def _torso(cv, c, s, P, who, age, dx, by):
    sw = 1.0 if who == "rose" else 1.12
    pts = [(-28 + dx, 88 + by), (-84 * sw + dx, 108 + by), (-118 * sw + dx, 160), (-128 * sw + dx, 420),
           (128 * sw + dx, 420), (118 * sw + dx, 160), (84 * sw + dx, 108 + by), (28 + dx, 88 + by)]
    body = spline([_P(c, s, px, py) for px, py in pts])
    cv.drawPath(body, fill(P["cloth"], shader=lin(_P(c, s, 0, 100), _P(c, s, 0, 420), [P["cloth_hi"], P["cloth"],
                                                                                    P["cloth_sh"]])))
    if who == "rose":
        # blouse in the cardigan's V, a round collar, buttons
        cv.drawPath(poly([_P(c, s, -34 + dx, 92 + by), _P(c, s, 34 + dx, 92 + by), _P(c, s, 10 + dx, 300),
                          _P(c, s, -10 + dx, 300)]), fill(P["inner"]))
        for sd in (-1, 1):
            col = skia.Path()
            col.moveTo(*_P(c, s, dx, 98 + by))
            col.cubicTo(*_P(c, s, sd * 14 + dx, 120 + by), *_P(c, s, sd * 40 + dx, 118 + by), *_P(c, s, sd * 40 + dx, 96 + by))
            col.close()
            cv.drawPath(col, fill(P["inner"]))
            cv.drawPath(col, stroke(P["inner_sh"], 1.5 * s))
            edge = skia.Path()
            edge.moveTo(*_P(c, s, sd * 34 + dx, 92 + by))
            edge.lineTo(*_P(c, s, sd * 12 + dx, 300))
            cv.drawPath(edge, stroke(P["cloth_sh"], 7 * s))
        for k in range(3):
            cv.drawCircle(*_P(c, s, 16 + dx + k * 1.5, 180 + k * 46), 4.5 * s, fill(P["button"]))
        # knit ribbing
        for k in range(10):
            xx = -110 + 22 * k
            cv.drawLine(*_P(c, s, xx + dx, 150), *_P(c, s, xx * 1.05 + dx, 410), stroke(P["cloth_sh"], 1.1 * s, a=0.25))
    else:
        # shirt collar + sweater (young: crew-neck jumper; old: cardigan)
        cv.drawPath(poly([_P(c, s, -30 + dx, 90 + by), _P(c, s, 30 + dx, 90 + by), _P(c, s, 8 + dx, 190),
                          _P(c, s, -8 + dx, 190)]), fill(P["inner"]))
        for sd in (-1, 1):
            cv.drawPath(poly([_P(c, s, dx, 104 + by), _P(c, s, sd * 36 + dx, 86 + by), _P(c, s, sd * 42 + dx, 118 + by),
                              _P(c, s, sd * 8 + dx, 132 + by)]), fill(P["inner"]))
            cv.drawPath(poly([_P(c, s, dx, 104 + by), _P(c, s, sd * 36 + dx, 86 + by), _P(c, s, sd * 42 + dx, 118 + by),
                              _P(c, s, sd * 8 + dx, 132 + by)]), stroke(P["inner_sh"], 1.5 * s))
        if age > 0.5:
            for sd in (-1, 1):
                edge = skia.Path()
                edge.moveTo(*_P(c, s, sd * 40 + dx, 96 + by))
                edge.lineTo(*_P(c, s, sd * 14 + dx, 420))
                cv.drawPath(edge, stroke(P["cloth_sh"], 7 * s))
            cv.drawPath(poly([_P(c, s, -10 + dx, 190), _P(c, s, 10 + dx, 190), _P(c, s, 12 + dx, 420),
                              _P(c, s, -12 + dx, 420)]), fill(P["inner"]))
            for k in range(3):
                cv.drawCircle(*_P(c, s, 18 + dx, 220 + k * 50), 4.5 * s, fill(P["button"]))
        else:
            neck = skia.Path()
            neck.moveTo(*_P(c, s, -46 + dx, 112 + by))
            neck.quadTo(*_P(c, s, dx, 150 + by), *_P(c, s, 46 + dx, 112 + by))
            cv.drawPath(neck, stroke(P["cloth_sh"], 10 * s))
            for k in range(12):
                xx = -120 + 22 * k
                cv.drawLine(*_P(c, s, xx + dx, 170), *_P(c, s, xx * 1.04 + dx, 410), stroke(P["cloth_sh"], 1.1 * s, a=0.22))


def _hair_m(cv, c, s, P, st, age):
    """Tom's hair: a neat 1960s side parting (young) or thin and white (old)"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    t = st.get("t", 0.0)
    sw = wobble(t, 0.3, 4.0, 1.0)
    hs = lin(_P(c, s, 0, -86), _P(c, s, 0, 0), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.4, 1])
    hp = fill(P["hair"], shader=hs)
    if age <= 0.5:
        cap = [(-54 + dx * 0.4, -2), (-58 + dx * 0.5, -40), (-44 + dx * 0.8, -74), (-10 + dx, -90), (30 + dx, -86),
               (56 + dx * 0.6, -60), (56 + dx * 0.3, -4), (46 + dx * 0.5, -34), (20 + dx, -50), (-18 + dx, -54),
               (-46 + dx * 0.6, -32)]
        cv.drawPath(spline([_P(c, s, px, py) for px, py in cap], tension=0.5), hp)
        # quiff sweeping from the parting (screen-left) to the right
        q = skia.Path()
        q.moveTo(*_P(c, s, -24 + dx, -84))
        q.cubicTo(*_P(c, s, 0 + dx, -104 + sw), *_P(c, s, 46 + dx, -92), *_P(c, s, 58 + dx * 0.5, -54))
        q.cubicTo(*_P(c, s, 40 + dx, -66), *_P(c, s, 10 + dx, -70), *_P(c, s, -24 + dx, -60))
        q.close()
        cv.drawPath(q, hp)
        for k in range(4):
            ln = skia.Path()
            ln.moveTo(*_P(c, s, -18 + dx + k * 4, -80 + k * 3))
            ln.quadTo(*_P(c, s, 14 + dx + k * 6, -94 + k * 6), *_P(c, s, 50 + dx * 0.6, -58 + k * 4))
            cv.drawPath(ln, stroke(P["hair_sh"], 1.0 * s, a=0.5))
        cv.drawLine(*_P(c, s, -26 + dx, -84), *_P(c, s, -30 + dx, -56), stroke(P["skin_dk"], 1.2 * s, a=0.5))
        for sd in (-1, 1):   # sideburns
            cv.drawPath(rrect(*_P(c, s, sd * 50 - (6 if sd > 0 else 0) + dx * 0.3, -14), 8 * s, 26 * s, 4 * s), hp)
    else:
        # receding: white at the sides, thin on top
        for sd in (-1, 1):
            side = [(sd * 46 + dx * 0.3, 8), (sd * 58 + dx * 0.4, -24), (sd * 52 + dx * 0.6, -56), (sd * 36 + dx, -70),
                    (sd * 40 + dx * 0.7, -44), (sd * 46 + dx * 0.4, -10)]
            cv.drawPath(spline([_P(c, s, px, py) for px, py in side], tension=0.5), hp)
        top = skia.Path()
        top.moveTo(*_P(c, s, -40 + dx, -64))
        top.cubicTo(*_P(c, s, -20 + dx, -88), *_P(c, s, 30 + dx, -90), *_P(c, s, 44 + dx, -62))
        cv.drawPath(top, stroke(P["hair"], 7 * s, a=0.75))
        for k in range(6):
            ln = skia.Path()
            ln.moveTo(*_P(c, s, -34 + dx + k * 12, -70 - 6 * math.sin(k)))
            ln.quadTo(*_P(c, s, -24 + dx + k * 12, -84), *_P(c, s, -10 + dx + k * 12, -76))
            cv.drawPath(ln, stroke(P["hair_hi"], 1.4 * s, a=0.7))
        # ears look bigger with age
        for sd in (-1, 1):
            if sd * turn > 0.3:
                continue
            cv.drawPath(ellipse(*_P(c, s, sd * 53 + dx * 0.2, 4), 9 * s, 17 * s), fill(P["skin_sh"]))


def _old_bun(cv, c, s, P, st):
    turn = st.get("turn", 0.0)
    dx = turn * 8
    cv.drawPath(ellipse(*_P(c, s, 8 + dx, -84), 38 * s, 30 * s), fill(P["hair_sh"]))
    cv.drawPath(ellipse(*_P(c, s, 8 + dx, -88), 32 * s, 24 * s), fill(P["hair"]))


def _old_hair_f(cv, c, s, P, st):
    """Rose at 80: soft white hair swept back into a bun"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    hs = lin(_P(c, s, 0, -86), _P(c, s, 0, 10), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.45, 1])
    hp = fill(P["hair"], shader=hs)
    cap = [(-56 + dx * 0.4, 6), (-60 + dx * 0.5, -36), (-42 + dx * 0.8, -72), (-4 + dx, -86), (36 + dx, -76),
           (58 + dx * 0.5, -40), (56 + dx * 0.3, 6), (46 + dx * 0.6, -26), (20 + dx, -44), (-20 + dx, -46),
           (-48 + dx * 0.6, -24)]
    cv.drawPath(spline([_P(c, s, px, py) for px, py in cap], tension=0.5), hp)
    for k in range(7):
        ln = skia.Path()
        x0 = -44 + k * 14
        ln.moveTo(*_P(c, s, x0 + dx, -30 - abs(k - 3) * 4))
        ln.quadTo(*_P(c, s, x0 * 0.6 + dx, -74), *_P(c, s, x0 * 0.2 + 8 + dx, -84))
        cv.drawPath(ln, stroke(P["hair_sh"], 1.1 * s, a=0.5))
    # a few soft wisps
    for sd in (-1, 1):
        w = skia.Path()
        w.moveTo(*_P(c, s, sd * 52 + dx * 0.4, -10))
        w.quadTo(*_P(c, s, sd * 60 + dx * 0.4, 12), *_P(c, s, sd * 54 + dx * 0.4, 26))
        cv.drawPath(w, stroke(P["hair"], 2.0 * s, a=0.8))


def _wrinkles(cv, c, s, P, st, female):
    turn = st.get("turn", 0.0)
    dx = turn * 13
    sm = st.get("smile", 0.0)
    col = P["skin_dk"]
    a = 0.42
    # forehead
    for k in range(3):
        ln = skia.Path()
        yy = -28 - k * 8
        ln.moveTo(*_P(c, s, -26 + dx, yy + 2))
        ln.quadTo(*_P(c, s, dx, yy - 3), *_P(c, s, 26 + dx, yy + 2))
        cv.drawPath(ln, stroke(col, 1.0 * s, a=a * (0.9 - 0.2 * k)))
    for sd in (-1, 1):
        ex = sd * 21.5 + dx
        # crow's feet (deeper when smiling)
        for k in range(3):
            ln = skia.Path()
            ln.moveTo(*_P(c, s, ex + sd * 14, 2 + k * 5))
            ln.lineTo(*_P(c, s, ex + sd * (21 + 2 * sm), -2 + k * 7))
            cv.drawPath(ln, stroke(col, 1.0 * s, a=a * (0.7 + 0.4 * sm)))
        # bags under the eyes
        ln = skia.Path()
        ln.moveTo(*_P(c, s, ex - 9, 13))
        ln.quadTo(*_P(c, s, ex, 18), *_P(c, s, ex + 9, 13))
        cv.drawPath(ln, stroke(col, 1.0 * s, a=a * 0.8))
        # smile lines
        ln = skia.Path()
        ln.moveTo(*_P(c, s, sd * 11 + dx * 1.2, 28))
        ln.quadTo(*_P(c, s, sd * (20 + 2 * sm) + dx * 1.15, 40), *_P(c, s, sd * (17 + 2 * sm) + dx * 1.15, 52))
        cv.drawPath(ln, stroke(col, 1.2 * s, a=a * (0.8 + 0.4 * sm)))
        # jowl
        ln = skia.Path()
        ln.moveTo(*_P(c, s, sd * 22 + dx, 56))
        ln.quadTo(*_P(c, s, sd * 26 + dx, 62), *_P(c, s, sd * 30 + dx, 58))
        cv.drawPath(ln, stroke(col, 1.0 * s, a=a * 0.6))
    if not female:
        for i in range(3):
            cv.drawCircle(*_P(c, s, 30 * (hash01(i, 5) - 0.5) + dx, -40 + 10 * hash01(i, 6)), 2.5 * s,
                          fill(col, 0.25))


def _glasses(cv, c, s, st):
    turn = st.get("turn", 0.0)
    dx = turn * 13
    col = "#7a5a3a"
    for sd in (-1, 1):
        nar = 1 - 0.28 * max(0.0, sd * turn)
        ex = sd * 21.5 * (1 - 0.15 * max(0, sd * turn)) + dx
        cv.drawPath(ellipse(*_P(c, s, ex, 7), 15.5 * s * nar, 13 * s), stroke(col, 2.2 * s))
        cv.drawPath(ellipse(*_P(c, s, ex - 4 * sd, 3), 7 * s * nar, 4 * s), fill("#ffffff", 0.18))
        cv.drawLine(*_P(c, s, ex + sd * 15.5 * nar, 4), *_P(c, s, sd * 50 + dx * 0.3, 0), stroke(col, 1.8 * s))
    br = skia.Path()
    br.moveTo(*_P(c, s, -6 + dx, 5))
    br.quadTo(*_P(c, s, dx, 1), *_P(c, s, 6 + dx, 5))
    cv.drawPath(br, stroke(col, 2.0 * s))


def _arms(cv, c, s, P, st, who, age, dx, by):
    arms = st.get("arms", "rest")
    k = st.get("k", 0.0)
    t = st.get("t", 0.0)
    sleeve, sleeve_sh = P["cloth"], P["cloth_sh"]
    cuff = P["cloth_sh"]
    ring = age > 0.5
    sw = 1.0 if who == "rose" else 1.12
    L = (-100 * sw + dx, 150 + by)
    R = (100 * sw + dx, 150 + by)
    hold = st.get("holding")       # callable(cv, x, y) drawn at the hand
    if arms == "rest":
        return
    sy = st.get("sill", 184)        # where the window sill is, in bust units below the face
    if arms == "sill":
        for sd, shp in ((-1, L), (1, R)):
            _arm(cv, c, s, shp, (sd * 112 + dx, sy - 2), (sd * 58 + dx, sy - 12), P, sleeve, sleeve_sh, cuff, age,
                 hand_rot=sd * -95, open_k=0.15, ring=ring and sd < 0, flip=sd > 0)
    elif arms == "chin":
        _arm(cv, c, s, L, (-104 + dx, sy + 4), (-30 + dx, sy - 8), P, sleeve, sleeve_sh, cuff, age, hand_rot=80,
             open_k=0.2, ring=ring)
        _arm(cv, c, s, R, (64 + dx, sy), (16 + dx, 86), P, sleeve, sleeve_sh, cuff, age, hand_rot=-10,
             open_k=0.1, flip=True)
    elif arms == "wave":
        wv = math.sin(t * 2 * math.pi * 1.6) * 18 * st.get("wave_amp", 1.0)
        _arm(cv, c, s, R, (150 + dx, 120), (128 + dx, -10), P, sleeve, sleeve_sh, cuff, age, hand_rot=wv,
             open_k=1.0, flip=True)
    elif arms == "throw":
        # k: 0 cocked back by the head ... 0.55 release ... 1 follow-through
        if k < 0.55:
            u = smooth(k / 0.55)
            el = (lerp(150, 120, u) + dx, lerp(80, 110, u))
            hd = (lerp(110, 60, u) + dx, lerp(-30, 40, u))
        else:
            u = smooth((k - 0.55) / 0.45)
            el = (lerp(120, 110, u) + dx, lerp(110, 170, u))
            hd = (lerp(60, 30, u) + dx, lerp(40, 160, u))
        _arm(cv, c, s, R, el, hd, P, sleeve, sleeve_sh, cuff, age, open_k=0.2 if k < 0.55 else 0.9, flip=True,
             holding=hold if k < 0.55 else None)
    elif arms == "hold":
        for sd, shp in ((-1, L), (1, R)):
            _arm(cv, c, s, shp, (sd * 110 + dx, sy + 10), (sd * 46 + dx, sy - 40), P, sleeve, sleeve_sh, cuff, age,
                 hand_rot=sd * -20, open_k=0.3, ring=ring and sd < 0, flip=sd > 0)
        if hold:
            hold(cv, *_P(c, s, dx, sy - 60))
    elif arms == "catch":
        u = smooth(k)
        _arm(cv, c, s, R, (lerp(110, 140, u) + dx, lerp(250, 120, u)), (lerp(50, 110, u) + dx, lerp(240, 10, u)), P,
             sleeve, sleeve_sh, cuff, age, open_k=lerp(0.3, 1.0, u) if k < 0.9 else 0.4, flip=True,
             holding=hold)
    elif arms == "push":
        u = smooth(k)
        for sd, shp in ((-1, L), (1, R)):
            _arm(cv, c, s, shp, (sd * 120 + dx, 160), (sd * 70 + dx, lerp(170, 60, u)), P, sleeve, sleeve_sh, cuff,
                 age, hand_rot=sd * 10, open_k=0.7, ring=ring and sd < 0, flip=sd > 0)


# ================================================================= the paper plane
PAPER = "#f6f2e8"
_PLANE_V = {
    "N": (1.0, 0.0, 0.02), "L": (-0.58, 0.56, 0.06), "R": (-0.58, -0.56, 0.06), "T": (-0.6, 0.0, 0.0),
    "K": (-0.5, 0.0, -0.17), "M": (0.1, 0.0, -0.06),
}
_PLANE_F = [("N", "T", "L", 1.0), ("N", "R", "T", 1.0), ("N", "K", "T", 0.8), ("N", "T", "K", 0.8)]


def _norm(v):
    L = math.sqrt(sum(x * x for x in v)) + 1e-9
    return tuple(x / L for x in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def draw_plane(cv, x, y, s, fwd=(1, 0, 0), roll=0.0, col=PAPER, ink=None, shadow=None, alpha=1.0):
    """A paper dart at screen (x, y), wingspan ~ s px.  fwd: direction it flies
    in view space (x right, y into the screen, z up); roll in degrees."""
    f = _norm(fwd)
    up0 = (0, 0, 1)
    r = _cross(f, up0)
    if math.sqrt(sum(v * v for v in r)) < 1e-3:
        r = (1, 0, 0)
    r = _norm(r)
    u = _cross(r, f)
    a = math.radians(roll)
    r2 = tuple(r[i] * math.cos(a) + u[i] * math.sin(a) for i in range(3))
    u2 = tuple(u[i] * math.cos(a) - r[i] * math.sin(a) for i in range(3))
    left = tuple(-v for v in r2)

    def proj(v):
        X = v[0] * f[0] + v[1] * left[0] + v[2] * u2[0]
        Y = v[0] * f[1] + v[1] * left[1] + v[2] * u2[1]
        Z = v[0] * f[2] + v[1] * left[2] + v[2] * u2[2]
        # seen from a little above, so the wings always read
        return (x + X * s * 0.62, y - (Z * 0.8 + Y * 0.58) * s * 0.62), Y * 0.8 - Z * 0.58

    P2 = {k: proj(v) for k, v in _PLANE_V.items()}
    faces = []
    light = _norm((-0.3, -0.5, 0.8))
    for a_, b_, c_, base in _PLANE_F:
        va, vb, vc = _PLANE_V[a_], _PLANE_V[b_], _PLANE_V[c_]
        wa = [va[0] * f[i] + va[1] * left[i] + va[2] * u2[i] for i in range(3)]
        wb = [vb[0] * f[i] + vb[1] * left[i] + vb[2] * u2[i] for i in range(3)]
        wc = [vc[0] * f[i] + vc[1] * left[i] + vc[2] * u2[i] for i in range(3)]
        n = _norm(_cross([wb[i] - wa[i] for i in range(3)], [wc[i] - wa[i] for i in range(3)]))
        lum = 0.62 + 0.38 * abs(sum(n[i] * light[i] for i in range(3)))
        depth = (P2[a_][1] + P2[b_][1] + P2[c_][1]) / 3
        faces.append((depth, a_, b_, c_, lum * base))
    faces.sort(key=lambda q: -q[0])
    if shadow:
        sx, sy, sa = shadow
        cv.drawPath(ellipse(sx, sy, s * 0.45, s * 0.08), fill("#000", sa * alpha, blur=s * 0.08))
    for depth, a_, b_, c_, lum in faces:
        pth = poly([P2[a_][0], P2[b_][0], P2[c_][0]])
        cv.drawPath(pth, fill(shade(col, lum), alpha))
        cv.drawPath(pth, stroke(shade(col, 0.55), max(1.2, s * 0.014), a=(0.85 if s < 120 else 0.5) * alpha))
    if ink and s > 60:   # a hint of the writing showing through the wing
        p0, p1 = P2["N"][0], P2["T"][0]
        for k in range(3):
            q = 0.25 + 0.18 * k
            cv.drawLine(lerp(p0[0], p1[0], q), lerp(p0[1], p1[1], q) + s * 0.03,
                        lerp(p0[0], p1[0], q + 0.12), lerp(p0[1], p1[1], q + 0.12) + s * 0.03,
                        stroke(ink, max(1, s * 0.01), a=0.25 * alpha))


def flight(u, p0, p1, arc=-260.0, s0=40.0, s1=40.0, wobble_amt=0.0, t=0.0, dive=0.0):
    """position, size and heading along a glide from p0 to p1 (u 0..1)"""
    def pos(v):
        x = lerp(p0[0], p1[0], v)
        y = lerp(p0[1], p1[1], v) + arc * 4 * v * (1 - v) + dive * 900 * max(0.0, v - 0.45) ** 2
        y += wobble_amt * 30 * math.sin(v * 13 + t * 3)
        return x, y
    v = clamp(u)
    x, y = pos(v)
    x2, y2 = pos(min(1.0, v + 0.01)) if v < 0.99 else pos(v)
    if v >= 0.99:
        xa, ya = pos(v - 0.01)
        x2, y2 = x + (x - xa), y + (y - ya)
    sc = lerp(s0, s1, v)
    dsc = (lerp(s0, s1, min(1, v + 0.01)) - sc)
    fwd = (x2 - x, -dsc * 3.0, -(y2 - y))
    roll = wobble_amt * 25 * math.sin(v * 9 + t * 2) + (x2 - x) * 0.0
    return dict(x=x, y=y, s=sc, fwd=fwd, roll=roll)


# ================================================================= paper notes
HIS_INK, HER_INK = "#1d2f6b", "#3a2240"


def doodle(cv, kind, x, y, sz, ink, k=1.0, shaky=0.0):
    p = stroke(ink, max(2.0, sz * 0.06))
    j = lambda i: shaky * sz * 0.05 * (hash01(i, 3) - 0.5)  # noqa: E731
    if kind == "sun":
        cv.drawCircle(x, y, sz * 0.28, p)
        for i in range(8):
            a = i * math.pi / 4
            cv.drawLine(x + math.cos(a) * sz * 0.4, y + math.sin(a) * sz * 0.4, x + math.cos(a) * sz * 0.58 + j(i),
                        y + math.sin(a) * sz * 0.58, p)
    elif kind == "smile":
        cv.drawCircle(x, y, sz * 0.45, p)
        cv.drawCircle(x - sz * 0.15, y - sz * 0.1, sz * 0.04, fill(ink))
        cv.drawCircle(x + sz * 0.15, y - sz * 0.1, sz * 0.04, fill(ink))
        m = skia.Path()
        m.moveTo(x - sz * 0.22, y + sz * 0.1)
        m.quadTo(x, y + sz * 0.32, x + sz * 0.22, y + sz * 0.1)
        cv.drawPath(m, p)
    elif kind == "plane":
        cv.drawPath(poly([(x - sz * 0.5, y + sz * 0.1), (x + sz * 0.5, y - sz * 0.2), (x - sz * 0.2, y + sz * 0.25)]), p)
        cv.drawLine(x - sz * 0.2, y + sz * 0.25, x - sz * 0.1, y + sz * 0.05, p)
        dash = skia.Path()
        dash.moveTo(x - sz * 0.6, y + sz * 0.15)
        dash.cubicTo(x - sz * 0.9, y + sz * 0.3, x - sz * 1.1, y - sz * 0.1, x - sz * 1.4, y + sz * 0.1)
        pd = stroke(ink, max(1.5, sz * 0.04))
        pd.setPathEffect(skia.DashPathEffect.Make([sz * 0.08, sz * 0.08], 0))
        cv.drawPath(dash, pd)
    elif kind == "heart":
        h = skia.Path()
        h.moveTo(x, y + sz * 0.35)
        h.cubicTo(x - sz * 0.6, y - sz * 0.05, x - sz * 0.25, y - sz * 0.5, x, y - sz * 0.15)
        h.cubicTo(x + sz * 0.25, y - sz * 0.5, x + sz * 0.6, y - sz * 0.05, x, y + sz * 0.35)
        cv.drawPath(h, p)
    elif kind == "cake":
        cv.drawRect(skia.Rect.MakeLTRB(x - sz * 0.4, y - sz * 0.05, x + sz * 0.4, y + sz * 0.35), p)
        cv.drawLine(x - sz * 0.4, y + sz * 0.12, x + sz * 0.4, y + sz * 0.12, p)
        cv.drawLine(x, y - sz * 0.05, x, y - sz * 0.3, p)
        cv.drawPath(ellipse(x, y - sz * 0.37, sz * 0.05, sz * 0.08), fill("#e0902a"))


def note(cv, cx, cy, w, h, st):
    """An unfolded paper-plane note.  st: lines, style ('his'|'hers'), doodle,
    unfold (0 folded .. 1 flat), reveal (chars), shaky (0..1), rot, wet."""
    uf = st.get("unfold", 1.0)
    rot = st.get("rot", -3.0)
    style = st.get("style", "his")
    ink = HIS_INK if style == "his" else HER_INK
    paper = "#f6f3ea" if style == "his" else "#f7ead2"
    ex = lerp(0.12, 1.0, ease_out(uf))
    with Xf(cv, cx, cy, rot=rot * uf):
        cv.save()
        cv.scale(ex, 1.0)
        rc = skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2)
        cv.drawRect(skia.Rect.MakeLTRB(rc.left() + 14, rc.top() + 18, rc.right() + 14, rc.bottom() + 18),
                    fill("#000", 0.35, blur=16))
        cv.drawRect(rc, fill(paper))
        if style == "his":
            for k in range(14):
                yy = -h / 2 + 90 + k * (h - 110) / 14
                cv.drawLine(-w / 2, yy, w / 2, yy, stroke("#9ab3d8", 2, a=0.7))
            cv.drawLine(-w / 2 + 70, -h / 2, -w / 2 + 70, h / 2, stroke("#e29a9a", 2.4, a=0.8))
        # creases from the folds: centre, the first folds, the wings
        cr = lambda x0, y0, x1, y1, a: (cv.drawLine(x0, y0, x1, y1, stroke("#000", 3.2, a=a * 0.16)),  # noqa: E731
                                        cv.drawLine(x0 + 2, y0, x1 + 2, y1, stroke("#ffffff", 2.0, a=a * 0.55)))
        ca = lerp(1.6, 1.0, uf)
        cr(0, -h / 2, 0, h / 2, ca)
        cr(-w / 2, -h / 2 + w / 2, 0, -h / 2, ca)
        cr(w / 2, -h / 2 + w / 2, 0, -h / 2, ca)
        cr(-w / 2, -h / 2 + w * 0.9, 0, -h / 2, ca * 0.8)
        cr(w / 2, -h / 2 + w * 0.9, 0, -h / 2, ca * 0.8)
        cr(-w / 4, -h / 2 + 30, -w / 4, h / 2, ca * 0.7)
        cr(w / 4, -h / 2 + 30, w / 4, h / 2, ca * 0.7)
        # folded flaps still lifting while it opens
        if uf < 0.999:
            fl = (1 - uf)
            for sd in (-1, 1):
                fp = poly([(sd * w / 2, -h / 2 + w / 2), (0, -h / 2), (sd * w / 2 * (1 - fl), -h / 2 + w / 2 * fl)])
                cv.drawPath(fp, fill(shade(paper, 0.86), 0.8 * fl))
        if st.get("wet"):
            for i in range(9):
                cv.drawPath(ellipse(-w / 2 + w * hash01(i, 61), -h / 2 + h * hash01(i, 62), 18 + 26 * hash01(i, 63),
                                    14 + 20 * hash01(i, 64)), fill("#9aa6b6", 0.22 * st["wet"]))
        cv.restore()
        if uf > 0.6:
            a = clamp((uf - 0.6) / 0.3)
            lines = st.get("lines", [])
            size = st.get("size", 78)
            sh = st.get("shaky", 0.0)
            font_path = CF.HIS if style == "his" else CF.HERS
            y0 = -h / 2 + st.get("top", 210)
            shaky_writing(cv, lines, 0, y0, font_path, size, ink, progress=st.get("reveal", 1e9),
                          line_h=size * 1.25, seed=st.get("seed", 3), alpha=a, shaky=sh,
                          bleed=0.4 + 0.6 * st.get("wet", 0.0))
            if st.get("doodle"):
                dx, dy = st.get("doodle_at", (0, h / 2 - 140))
                doodle(cv, st["doodle"], dx, dy, st.get("doodle_size", 110), ink, shaky=sh)
            sig = st.get("sign")
            if sig:
                shaky_writing(cv, [sig], w / 2 - 130, h / 2 - 60, font_path, size * 0.8, ink, alpha=a, shaky=sh,
                              seed=9)


def shaky_writing(cv, lines, x, y, path, size, ink, progress=1e9, line_h=None, seed=3, alpha=1.0, shaky=0.0,
                  bleed=0.4):
    """handwriting; shaky > 0 adds an old man's tremor: wavering letters and a
    faint second stroke where the pen wobbled"""
    if shaky <= 0.01:
        return CF.handwriting(cv, lines, x, y, path, size, ink, progress=progress, line_h=line_h, seed=seed,
                              align="center", alpha=alpha, bleed=bleed)
    w = 1.0 + 2.2 * shaky
    CF.handwriting(cv, lines, x + 1.6 * shaky, y + 1.2 * shaky, path, size, ink, progress=progress, line_h=line_h,
                   seed=seed + 1, align="center", alpha=alpha * 0.4 * shaky, wobble_amt=w, bleed=0.0)
    return CF.handwriting(cv, lines, x, y, path, size, ink, progress=progress, line_h=line_h, seed=seed,
                          align="center", alpha=alpha, wobble_amt=w, bleed=bleed)


# ================================================================= big hands (inserts)
def _capsule(cv, a, b, w, paint):
    p = skia.Path()
    p.moveTo(*a)
    p.lineTo(*b)
    pt = skia.Paint(paint)
    pt.setStyle(skia.Paint.kStroke_Style)
    pt.setStrokeWidth(w)
    pt.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawPath(p, pt)


def big_hand(cv, x, y, s, rot, P, age=0.0, curl=0.0, side=1, view="back", ring=False, sleeve=None,
             sleeve_sh=None, spread=0.0, thumb=0.0, arm_len=700):
    """A hand for close-ups. (x, y) = wrist, fingers point along rot (deg, 0 =
    up).  side: +1 right hand, -1 left.  view: 'back' (nails, knuckles) or
    'palm'.  curl 0..1 closes the fingers; thumb 0..1 swings the thumb in."""
    skin, sh, dk = P["skin"], P["skin_sh"], P["skin_dk"]
    thumb_x = -1 if view == "back" else 1      # where the thumb is for a right hand
    with Xf(cv, x, y, rot=rot, sx=side * s, sy=s):
        if sleeve:
            arm = skia.Path()
            arm.moveTo(0, 20)
            arm.lineTo(0, arm_len)
            cv.drawPath(arm, stroke(sleeve_sh or shade(sleeve, 0.75), 180))
            cv.drawPath(arm, stroke(sleeve, 160))
            cv.drawPath(rrect(-94, 10, 188, 46, 20), fill(sleeve_sh or shade(sleeve, 0.75)))   # cuff
            for k in range(9):
                cv.drawLine(-80 + k * 20, 14, -80 + k * 20, 52, stroke(shade(sleeve, 0.7), 2, a=0.5))
        # wrist
        cv.drawPath(rrect(-56, -40, 112, 70, 30), fill(skin))
        # thumb (behind the palm in back view, it starts low on the side)
        ta = math.radians(lerp(-38, -6, thumb))
        del ta
        tb = (thumb_x * 58, -50)
        t1 = (tb[0] + thumb_x * lerp(46, 0, thumb), tb[1] - lerp(62, 70, thumb))
        t2 = (t1[0] + thumb_x * lerp(14, -46, thumb), t1[1] - lerp(56, 30, thumb))
        tpaint = fill(skin)
        _capsule(cv, tb, t1, 50, tpaint)
        _capsule(cv, t1, t2, 42, tpaint)
        if view == "back":
            nx, ny = t2[0] * 0.9 + t1[0] * 0.1, t2[1] * 0.9 + t1[1] * 0.1
            cv.drawPath(ellipse(nx, ny + 2, 13, 17), fill(mix(skin, "#ffffff", 0.35)))
            cv.drawPath(ellipse(nx, ny + 2, 13, 17), stroke(dk, 1.5, a=0.4))
        # palm / back of the hand
        body = spline([(-70, -20), (-74, -100), (-64, -168), (0, -182), (64, -172), (74, -100), (66, -20), (0, 0)])
        cv.drawPath(body, fill(skin))
        cv.drawPath(ellipse(thumb_x * 30, -60, 40, 50), fill(sh, 0.25, blur=12))
        if view == "palm":
            for pts in (((-60, -140), (0, -118), (58, -150)), ((-62, -110), (-10, -90), (30, -60)),
                        ((-thumb_x * 10 - 40, -40), (thumb_x * 10, -90), (thumb_x * 30, -150))):
                ln = skia.Path()
                ln.moveTo(*pts[0])
                ln.quadTo(*pts[1], *pts[2])
                cv.drawPath(ln, stroke(dk, 2.0 + age, a=0.35 + 0.2 * age))
        else:
            for k in range(4):   # knuckles
                kx = -54 + k * 36
                cv.drawPath(ellipse(kx, -168, 12, 7), fill(sh, 0.45))
            if age > 0.5:
                for i in range(9):
                    cv.drawCircle(-50 + 100 * hash01(i, 31), -150 + 120 * hash01(i, 32), 3 + 5 * hash01(i, 33),
                                  fill(dk, 0.3))
                for k in range(3):     # veins and tendons
                    v = skia.Path()
                    v.moveTo(-30 + k * 26, -10)
                    v.cubicTo(-20 + k * 30, -60, -40 + k * 34, -110, -50 + k * 36, -160)
                    cv.drawPath(v, stroke(mix(sh, "#8fa3c4", 0.35), 4, a=0.45))
        # fingers
        lens = (150, 166, 156, 124)
        wid = (36, 37, 35, 31)
        for i in range(4):
            fx = thumb_x * (-54 + i * 36) * -1 if view == "back" else (-54 + i * 36) * -thumb_x
            fx = (-54 + i * 36) if thumb_x < 0 else (54 - i * 36)
            fa = math.radians((i - 1.5) * lerp(4, 11, spread) * (-thumb_x))
            base = (fx, -170)
            L = lens[i] * (1 - 0.72 * curl)
            tip = (base[0] + math.sin(fa) * L, base[1] - math.cos(fa) * L)
            _capsule(cv, base, tip, wid[i], fill(skin))
            # joint creases
            for q in (0.42, 0.72):
                jx, jy = lerp(base[0], tip[0], q), lerp(base[1], tip[1], q)
                cr = skia.Path()
                cr.moveTo(jx - wid[i] * 0.28, jy)
                cr.quadTo(jx, jy + (3 if view == "back" else -3), jx + wid[i] * 0.28, jy)
                cv.drawPath(cr, stroke(dk, 1.6 + 1.2 * age, a=0.35 + 0.25 * age))
                if age > 0.5 and view == "back":
                    cr2 = skia.Path()
                    cr2.moveTo(jx - wid[i] * 0.22, jy - 5)
                    cr2.quadTo(jx, jy - 2, jx + wid[i] * 0.22, jy - 5)
                    cv.drawPath(cr2, stroke(dk, 1.2, a=0.3))
            if view == "back" or curl > 0.45:
                nl = (tip[0] - math.sin(fa) * 14, tip[1] + math.cos(fa) * 14)
                cv.drawPath(ellipse(nl[0], nl[1], wid[i] * 0.3, wid[i] * 0.4), fill(mix(skin, "#ffffff", 0.35)))
                cv.drawPath(ellipse(nl[0], nl[1], wid[i] * 0.3, wid[i] * 0.4), stroke(dk, 1.2, a=0.35))
            if ring and i == 2:
                rq = 0.22
                rx, ry = lerp(base[0], tip[0], rq), lerp(base[1], tip[1], rq)
                cv.drawPath(rrect(rx - wid[i] * 0.55, ry - 7, wid[i] * 1.1, 14, 6), fill("#c99a35"))
                cv.drawPath(rrect(rx - wid[i] * 0.45, ry - 5, wid[i] * 0.5, 4, 2), fill("#fff1b8", 0.85))
        if view == "palm":
            # the thumb crosses in front of the palm when it closes
            pass


def holding_hand(cv, cx, cy, s, side, P, age=0.0, layer="front", sleeve="#b8474c", sleeve_sh="#8c3338"):
    """a hand holding the bottom corner of a sheet at (cx, cy) (the corner).
    layer 'back' is drawn before the paper (arm, palm, fingers behind),
    'front' after it (the thumb pressing on the paper)."""
    skin, sh, dk = P["skin"], P["skin_sh"], P["skin_dk"]
    with Xf(cv, cx, cy, sx=side * s, sy=s):
        if layer == "back":
            arm = skia.Path()
            arm.moveTo(40, 120)
            arm.lineTo(260, 900)
            cv.drawPath(arm, stroke(sleeve_sh, 190))
            cv.drawPath(arm, stroke(sleeve, 170))
            cv.drawPath(rrect(-50, 70, 190, 60, 26), fill(sleeve_sh))
            with Xf(cv, 30, 60, rot=-28):
                cv.drawPath(spline([(-70, 40), (-76, -40), (-40, -120), (40, -120), (74, -40), (66, 40), (0, 70)]),
                            fill(skin))
                cv.drawPath(ellipse(0, 0, 50, 60), fill(sh, 0.25, blur=12))
            for i in range(3):    # fingertips curling round the outside edge
                fy = -40 - i * 52
                _capsule(cv, (-30, fy), (34, fy - 10), 38, fill(skin))
                cv.drawPath(ellipse(36, fy - 10, 9, 13), fill(mix(skin, "#ffffff", 0.3)))
                if age > 0.5:
                    cv.drawLine(14, fy - 22, 14, fy + 8, stroke(dk, 1.5, a=0.4))
        else:
            # the thumb on the front of the paper, nail toward us
            a, b, c = (60, 70), (8, -6), (-52, -54)
            _capsule(cv, a, b, 58, fill(skin))
            _capsule(cv, b, c, 48, fill(skin))
            cv.drawPath(ellipse(-44, -48, 16, 20), fill(mix(skin, "#ffffff", 0.35)))
            cv.drawPath(ellipse(-44, -48, 16, 20), stroke(dk, 1.6, a=0.4))
            cr = skia.Path()
            cr.moveTo(-10, -24)
            cr.quadTo(6, -18, 22, -30)
            cv.drawPath(cr, stroke(dk, 2.0 + 1.5 * age, a=0.35 + 0.2 * age))
            cv.drawPath(ellipse(30, 40, 30, 22), fill(sh, 0.3, blur=6))
            if age > 0.5:
                for k in range(3):
                    cr = skia.Path()
                    cr.moveTo(-6 + k * 6, -14 + k * 9)
                    cr.quadTo(10 + k * 6, -8 + k * 9, 24 + k * 6, -20 + k * 9)
                    cv.drawPath(cr, stroke(dk, 1.4, a=0.3))
                for i in range(4):
                    cv.drawCircle(20 + 40 * hash01(i, 41), 30 + 30 * hash01(i, 42), 4, fill(dk, 0.3))


def note_hands(cv, cx, cy, w, h, P, age, rot=-3.0, sleeve="#b8474c", sleeve_sh="#8c3338", layer="front", s=1.15):
    """both hands holding the note's lower corners (call with layer='back'
    before the note and 'front' after it)"""
    with Xf(cv, cx, cy, rot=rot):
        for sd in (-1, 1):
            holding_hand(cv, sd * w / 2, h / 2, s, sd, P, age=age, layer=layer, sleeve=sleeve, sleeve_sh=sleeve_sh)


# ================================================================= folding a plane
def _reflect(p, a, b):
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    L2 = dx * dx + dy * dy
    k = ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2
    fx, fy = ax + k * dx, ay + k * dy
    return (fx, fy)


def _flip(p, a, b, u):
    """p rotated about the fold line a-b by u*180 degrees, seen from above"""
    f = _reflect(p, a, b)
    c = math.cos(math.pi * u)
    return (f[0] + (p[0] - f[0]) * c, f[1] + (p[1] - f[1]) * c), c


def fold_sheet(cv, cx, cy, w, h, k, paper=PAPER, ink=None, lines_fn=None):
    """A sheet folding into a dart, seen from above (nose up).  k: 0 flat ..
    1/3 corners to the middle .. 2/3 edges to the middle .. 1 folded in half.
    Returns the pinch point (screen) of the fold in progress, for a hand."""
    k1, k2, k3 = clamp(k * 3), clamp(k * 3 - 1), clamp(k * 3 - 2)
    back = shade(paper, 0.9)
    pinch = None
    with Xf(cv, cx, cy):
        apex = (0.0, -h / 2)
        y1 = -h / 2 + w / 2
        y2 = -h / 2 + w / 2 * 2.414
        y2 = min(y2, h / 2 - 20)
        sx = lerp(1.0, 0.5, ease_io(k3))       # folding in half
        def X(p, sd=1):  # noqa: E301
            if k3 <= 0:
                return p
            x = p[0]
            if x * sd < 0:   # the far half swings over
                return (x * math.cos(math.pi * ease_io(k3)) * 1.0, p[1])
            return p
        cv.drawPath(poly([(-w / 2 + 10, -h / 2 + 14), (w / 2 + 14, -h / 2 + 14), (w / 2 + 14, h / 2 + 16),
                          (-w / 2 + 10, h / 2 + 16)]) if k1 <= 0 else
                    poly([(apex[0] + 12, apex[1] + 14), (w / 2 + 12, y1 + 14), (w / 2 + 12, h / 2 + 16),
                          (-w / 2 + 12, h / 2 + 16), (-w / 2 + 12, y1 + 14)]) if k2 <= 0 else
                    poly([(apex[0] + 12, apex[1] + 14), (w / 2 + 12, y2 + 14), (w / 2 + 12, h / 2 + 16),
                          (-w / 2 * sx + 12, h / 2 + 16), (-w / 2 * sx + 12, y2 + 14)]),
                    fill("#000", 0.22, blur=14))
        if k2 <= 0:
            base = [apex, (w / 2, y1), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, y1)] if k1 > 0 else \
                [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
            cv.drawPath(poly(base), fill(paper))
            if lines_fn:
                lines_fn(cv)
            cv.drawLine(0, -h / 2, 0, h / 2, stroke("#000", 1.5, a=0.12))
            if k1 > 0:
                for sd in (-1, 1):
                    corner = (sd * w / 2, -h / 2)
                    v, c = _flip(corner, apex, (sd * w / 2, y1), ease_io(k1))
                    flap = poly([apex, (sd * w / 2, y1), v])
                    cv.drawPath(flap, fill(back if c < 0 else paper))
                    cv.drawPath(flap, stroke("#000", 1.4, a=0.18))
                    if sd > 0:
                        pinch = v
        else:
            # after the first fold: the narrow kite, and the second flaps
            hw = w / 2
            base = [apex, (hw, y2), (hw, h / 2), (-hw, h / 2), (-hw, y2)]
            if k3 > 0:
                base = [X(p, -1) for p in base]
            cv.drawPath(poly(base), fill(paper))
            cv.drawLine(0, -h / 2, 0, h / 2, stroke("#000", 1.5, a=0.15))
            for sd in (-1, 1):
                q = (sd * hw, y1)
                inner = poly([apex, (sd * hw, y1), (0, y1)])
                if k3 <= 0:
                    cv.drawPath(inner, fill(back))
                v, c = _flip(q, apex, (sd * hw, y2), ease_io(k2))
                flap = [apex, v, (sd * hw, y2)]
                if k3 > 0:
                    flap = [X(p, -1) for p in flap]
                cv.drawPath(poly(flap), fill(back if c < 0 else paper))
                cv.drawPath(poly(flap), stroke("#000", 1.4, a=0.2))
                if sd > 0:
                    pinch = v
            if k3 > 0:
                pinch = (0, 0)
    if pinch is not None:
        pinch = (cx + pinch[0], cy + pinch[1])
    return pinch


# ================================================================= weather
def draw_snow(cv, t, amount, seed=0, n=220, depth=(0.6, 1.6)):
    if amount <= 0.01:
        return
    for i in range(int(n * min(1.5, amount))):
        z = lerp(*depth, hash01(i, seed, 1))
        sp = 70 * z
        x0 = W * hash01(i, seed, 2)
        y = (H * hash01(i, seed, 3) + t * sp) % (H + 60) - 30
        x = x0 + 26 * z * math.sin(t * (0.6 + 0.4 * hash01(i, 4)) + i)
        r = 2.0 + 4.0 * (z - depth[0]) / (depth[1] - depth[0])
        cv.drawCircle(x, y, r, fill("#ffffff", 0.85 if z < 1.2 else 0.5, blur=0.5 + max(0, z - 1.1) * 4))


def draw_leaves(cv, t, amount, seed=0, n=26):
    if amount <= 0.01:
        return
    cols = ["#d9772c", "#c4472a", "#e8a33a", "#a8562a"]
    for i in range(int(n * amount)):
        z = lerp(0.7, 1.5, hash01(i, seed, 1))
        sp = 90 * z
        y = (H * hash01(i, seed, 3) + t * sp) % (H + 120) - 60
        x = W * hash01(i, seed, 2) + 80 * math.sin(t * 0.9 + i) * z
        a = t * (1.5 + hash01(i, 5) * 2) + i
        with Xf(cv, x, y, rot=math.degrees(a)):
            sc = 0.6 + 0.6 * z
            lf = skia.Path()
            lf.moveTo(0, -16 * sc)
            lf.quadTo(12 * sc * math.cos(a * 1.7), 0, 0, 16 * sc)
            lf.quadTo(-12 * sc * math.cos(a * 1.7), 0, 0, -16 * sc)
            cv.drawPath(lf, fill(cols[i % 4], 0.95, blur=max(0, z - 1.2) * 3))


# ================================================================= the hero window, with someone in it
def hero_window(cv, bld, P, t, who=None, open_k=0.0, curtain=0.35, lamp=None, drops=0.0, snow=0.0, frost=0.0,
                dark=False, x=None, y=None):
    """The window people sit at, in facade coordinates: room, person, sash, sill,
    then the person's arms over the sill when it's open.
    who: a bust state (who/age/arms/...) or None.  dark: lights off, curtains drawn."""
    B = BLD[bld]
    x = HERO[0] if x is None else x
    y = HERO[1] if y is None else y
    lamp = P["lamp"] if lamp is None else lamp
    window_back(cv, x, y, P, B, lamp=0.0 if dark else lamp, curtain=1.0 if dark else curtain, seed=3)
    o = opening(x, y)
    fx, fy = x + (FACE[0] - HERO[0]), y + (FACE[1] - HERO[1])
    inside = open_k < 0.5
    if who and not dark:
        wst = dict(who)
        wst.setdefault("t", t)
        cv.save()
        cv.clipRect(o)
        # room light falling on the person from behind / the sky in front
        bust(cv, fx + wst.get("dx", 0.0), fy + wst.get("dy", 0.0), BUST_S * wst.get("scale", 1.0), wst,
             arms_pass="both" if inside else "body")
        cv.restore()
    window_front(cv, x, y, P, B, open_k=open_k, flowers=(bld == "hers"), t=t, snow=snow, frost=frost)
    if drops > 0:
        glass_drops(cv, o, t, drops, seed=7 if bld == "hers" else 11)
    if who and not dark and not inside:
        wst = dict(who)
        wst.setdefault("t", t)
        r = win_rect(x, y)
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(r.left() - 60, o.top() + (o.height() / 2) * open_k - 10, r.right() + 60,
                                       r.bottom() + 70))
        bust(cv, fx + wst.get("dx", 0.0), fy + wst.get("dy", 0.0), BUST_S * wst.get("scale", 1.0), wst,
             arms_pass="arms")
        cv.restore()


def glass_drops(cv, o, t, amount, seed=0):
    """rain on a window pane: beads, and the odd drop running down"""
    cv.save()
    cv.clipRect(o)
    for i in range(int(70 * amount)):
        x = o.left() + o.width() * hash01(i, seed, 1)
        y = o.top() + o.height() * hash01(i, seed, 2)
        r = 1.2 + 2.6 * hash01(i, seed, 3)
        cv.drawCircle(x, y, r, fill("#dfe8f2", 0.35))
        cv.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.35, fill("#ffffff", 0.5))
    for i in range(int(7 * amount)):
        sp = 30 + 60 * hash01(i, seed, 5)
        x = o.left() + o.width() * hash01(i, seed, 4)
        y = o.top() + (t * sp + o.height() * hash01(i, seed, 6)) % (o.height() + 40) - 20
        tr = skia.Path()
        tr.moveTo(x, y - 40)
        tr.quadTo(x + 3 * math.sin(i), y - 20, x, y)
        cv.drawPath(tr, stroke("#dfe8f2", 1.6, a=0.35))
        cv.drawCircle(x, y, 3.0, fill("#eef4fa", 0.6))
    cv.restore()


# ================================================================= sky
def sky(cv, P, t, rect=(0, 0, W, H), sun=None, clouds=0.6, seed=0, stars=0.0):
    x0, y0, x1, y1 = rect
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), fill("#000", shader=lin((0, y0), (0, y1),
                                                                             [P["sky_top"], P["sky_bot"]])))
    if stars > 0:
        for i in range(80):
            cv.drawCircle(x0 + (x1 - x0) * hash01(i, 31), y0 + (y1 - y0) * 0.6 * hash01(i, 32),
                          0.8 + 1.4 * hash01(i, 33), fill("#fff8e8", stars * (0.4 + 0.6 * hash01(i, 34))))
    if sun:
        sx, sy, sr, scol = sun
        cv.drawCircle(sx, sy, sr * 5, fill(scol, 0.18, blur=sr * 1.5))
        cv.drawCircle(sx, sy, sr * 2, fill(scol, 0.35, blur=sr * 0.6))
        cv.drawCircle(sx, sy, sr, fill(mix(scol, "#ffffff", 0.6)))
    if clouds > 0:
        cc = mix(P["sky_bot"], "#ffffff", 0.35)
        for i in range(9):
            cx = x0 + ((x1 - x0) * hash01(i, seed, 41) + t * 6 * (0.5 + hash01(i, 42))) % (x1 - x0 + 600) - 300
            cy = y0 + (y1 - y0) * (0.08 + 0.5 * hash01(i, seed, 43))
            wv = 160 + 220 * hash01(i, 44)
            for j in range(5):
                cv.drawPath(ellipse(cx + (j - 2) * wv * 0.32, cy - 18 * math.sin(j * 1.3 + i),
                                    wv * (0.32 + 0.1 * hash01(i, j)), wv * 0.16),
                            fill(cc, 0.42 * clouds, blur=18))
            cv.drawPath(ellipse(cx, cy + wv * 0.1, wv * 0.8, wv * 0.1), fill(shade(cc, 0.85), 0.25 * clouds, blur=14))


def skyline(cv, P, y_base, x0=-600, x1=W + 600, seed=0, col=None):
    """far rooftops, chimneys and a church spire"""
    col = col or mix(P["sky_bot"], P["sky_top"], 0.35)
    col = shade(col, 0.82)
    x = x0
    i = 0
    while x < x1:
        w = 140 + 200 * hash01(i, seed, 51)
        h = 60 + 160 * hash01(i, seed, 52)
        cv.drawRect(skia.Rect.MakeLTRB(x, y_base - h, x + w + 2, y_base + 400), fill(col))
        if hash01(i, 53) < 0.5:
            cx = x + w * hash01(i, 54)
            cv.drawRect(skia.Rect.MakeLTRB(cx, y_base - h - 40, cx + 22, y_base - h), fill(col))
        if hash01(i, seed, 55) < 0.25:
            pr = poly([(x, y_base - h), (x + w / 2, y_base - h - 70), (x + w, y_base - h)])
            cv.drawPath(pr, fill(col))
        x += w
        i += 1
    sx = x0 + 0.62 * (x1 - x0)
    cv.drawRect(skia.Rect.MakeLTRB(sx - 26, y_base - 330, sx + 26, y_base), fill(shade(col, 0.95)))
    cv.drawPath(poly([(sx - 34, y_base - 330), (sx, y_base - 470), (sx + 34, y_base - 330)]), fill(shade(col, 0.95)))
    cv.drawRect(skia.Rect.MakeLTRB(sx - 2, y_base - 500, sx + 2, y_base - 460), fill(shade(col, 0.95)))


# ================================================================= foreground tree
SEASON = {
    "summer": dict(leaf="#4f7d3a", leaf2="#78a24f", k=1.0, snow=0.0, blossom=0.0),
    "spring": dict(leaf="#6f9e45", leaf2="#a8c96a", k=0.9, snow=0.0, blossom=0.6),
    "autumn": dict(leaf="#c9672a", leaf2="#e8a13d", k=0.75, snow=0.0, blossom=0.0),
    "winter": dict(leaf="#4f7d3a", leaf2="#78a24f", k=0.0, snow=1.0, blossom=0.0),
    "rain": dict(leaf="#3f6a34", leaf2="#5f8a46", k=1.0, snow=0.0, blossom=0.0),
}


def branches(cv, P, t, season="summer", side=-1, x=None, y=-60, s=1.0, seed=0):
    """an overhanging branch in the top corner (side -1 left, +1 right)"""
    S = SEASON[season]
    x = (-40 if side < 0 else W + 40) if x is None else x
    sw = math.sin(t * 0.9 + seed) * 6
    bark = shade(P["win_in"], 1.2)
    with Xf(cv, x, y, sx=-side * s, sy=s):
        main = [(0, 60), (180, 140), (360, 170 + sw), (560, 230 + sw * 1.4)]
        br = skia.Path()
        br.moveTo(*main[0])
        br.cubicTo(*main[1], *main[2], *main[3])
        cv.drawPath(br, stroke(bark, 34, cap="round"))
        twigs = [((180, 140), (260, 300 + sw)), ((300, 165), (420, 60 + sw)), ((420, 190 + sw), (500, 340 + sw)),
                 ((90, 100), (130, 260))]
        for a, b in twigs:
            cv.drawLine(*a, *b, stroke(bark, 12, cap="round"))
        if S["snow"] > 0:
            cv.drawPath(br, stroke("#f4f7fb", 12, cap="round"))
            for a, b in twigs:
                cv.drawLine(a[0], a[1] - 4, b[0], b[1] - 4, stroke("#f4f7fb", 4, cap="round"))
        if S["k"] > 0:
            for i in range(int(70 * S["k"])):
                k = hash01(i, seed, 61)
                bx = lerp(20, 560, k) + 140 * (hash01(i, 62) - 0.5)
                by = 120 + 110 * k + 200 * (hash01(i, 63) - 0.4) + sw * k
                col = S["leaf"] if hash01(i, 64) < 0.6 else S["leaf2"]
                a = math.radians(360 * hash01(i, 65) + 8 * math.sin(t * 1.4 + i))
                with Xf(cv, bx, by, rot=math.degrees(a)):
                    lf = skia.Path()
                    lf.moveTo(0, -26)
                    lf.quadTo(18, 0, 0, 26)
                    lf.quadTo(-18, 0, 0, -26)
                    cv.drawPath(lf, fill(col, 0.97))
                    cv.drawLine(0, -22, 0, 22, stroke(shade(col, 0.7), 1.5, a=0.6))
                if S["blossom"] and hash01(i, 66) < S["blossom"]:
                    cv.drawCircle(bx + 14, by - 8, 9, fill("#f7c9d4"))


# ================================================================= ground-level props
def nurse(cv, x, y, s, t, walk=0.0, face=1):
    """a care worker in teal scrubs; (x, y) = feet"""
    st = math.sin(t * 2 * math.pi * 0.9) * walk
    with Xf(cv, x, y, sx=face * s, sy=s):
        for sd in (-1, 1):
            cv.drawLine(sd * 14, -170, sd * 16 + st * 18 * sd, -4, stroke("#2e7f86", 30, cap="round"))
            cv.drawPath(ellipse(sd * 16 + st * 18 * sd + 8, 0, 22, 9), fill("#f0f0f0"))
        cv.drawPath(rrect(-46, -330, 92, 175, 30), fill("#3a9aa1"))
        cv.drawPath(poly([(-16, -330), (0, -300), (16, -330)]), fill("#2e7f86"))
        cv.drawLine(-44, -310, -58, -200, stroke("#3a9aa1", 26, cap="round"))
        cv.drawLine(44, -310, 64, -230, stroke("#3a9aa1", 26, cap="round"))
        cv.drawCircle(-60, -192, 12, fill("#c9946f"))
        cv.drawCircle(66, -222, 12, fill("#c9946f"))
        cv.drawRect(skia.Rect.MakeLTRB(-8, -352, 8, -328), fill("#b98260"))
        cv.drawPath(ellipse(0, -386, 34, 40), fill("#c9946f"))
        cv.drawPath(ellipse(-2, -404, 38, 28), fill("#2a1c16"))
        cv.drawCircle(-30, -380, 16, fill("#2a1c16"))
        cv.drawRect(skia.Rect.MakeLTRB(10, -290, 30, -276), fill("#ffffff", 0.9))


def wheelchair(cv, x, y, s, t, person=True, face=1):
    with Xf(cv, x, y, sx=face * s, sy=s):
        cv.drawCircle(-20, -70, 70, stroke("#4a4f58", 9))
        cv.drawCircle(-20, -70, 60, stroke("#8a9099", 3))
        for k in range(8):
            a = k * math.pi / 4 + t
            cv.drawLine(-20, -70, -20 + 60 * math.cos(a), -70 + 60 * math.sin(a), stroke("#9aa0a8", 1.6))
        cv.drawCircle(70, -16, 16, fill("#3a3f47"))
        cv.drawLine(-40, -150, 60, -150, stroke("#2b3039", 12))
        cv.drawLine(-50, -260, -40, -150, stroke("#2b3039", 12))
        cv.drawLine(-50, -260, -80, -270, stroke("#2b3039", 10, cap="round"))
        cv.drawLine(60, -150, 70, -30, stroke("#2b3039", 8))
        if person:
            cv.drawPath(rrect(-50, -320, 70, 170, 30), fill("#6c7aa0"))
            cv.drawLine(0, -160, 70, -160, stroke("#8a6b5a", 34, cap="round"))
            cv.drawLine(70, -160, 76, -40, stroke("#8a6b5a", 28, cap="round"))
            cv.drawPath(ellipse(-14, -350, 30, 34), fill("#e8c2a8"))
            cv.drawPath(ellipse(-20, -370, 32, 22), fill("#e6e3de"))
            cv.drawPath(rrect(-60, -200, 120, 40, 14), fill("#c9b48a"))   # a blanket on the knees


def bench(cv, x, y, s, P):
    with Xf(cv, x, y, s=s):
        wood = "#8b6a4a"
        for k in range(3):
            cv.drawPath(rrect(-150, -110 + k * 26, 300, 18, 4), fill(shade(wood, 1 - 0.06 * k)))
        for k in range(2):
            cv.drawPath(rrect(-150, -200 + k * 28, 300, 18, 4), fill(shade(wood, 1.05)))
        for sd in (-1, 1):
            cv.drawLine(sd * 130, -200, sd * 130, 0, stroke("#2e3136", 10))
            cv.drawLine(sd * 130, -60, sd * 150, 0, stroke("#2e3136", 10))
        cv.drawPath(ellipse(0, 4, 170, 12), fill("#000", 0.2, blur=6))


def lamp_post(cv, x, y, s, P, on=0.0):
    with Xf(cv, x, y, s=s):
        cv.drawLine(0, 0, 0, -560, stroke("#25282d", 14))
        cv.drawPath(rrect(-26, -640, 52, 80, 10), fill("#25282d"))
        cv.drawPath(rrect(-18, -628, 36, 60, 6), fill(mix("#ffe3a8", "#3a3a3a", 1 - on)))
        if on > 0:
            cv.drawCircle(0, -598, 140, fill("#ffcf7a", 0.25 * on, blur=50))
        cv.drawPath(poly([(-34, -640), (0, -668), (34, -640)]), fill("#25282d"))


def bicycle(cv, x, y, s, col="#2f6b8c"):
    with Xf(cv, x, y, s=s):
        for wx in (-90, 90):
            cv.drawCircle(wx, -60, 60, stroke("#222", 6))
            cv.drawCircle(wx, -60, 6, fill("#888"))
        fr = poly([(-90, -60), (-20, -60), (50, -140), (-40, -140)])
        cv.drawPath(fr, stroke(col, 8))
        cv.drawLine(50, -140, 90, -60, stroke(col, 8))
        cv.drawLine(-40, -140, -50, -170, stroke(col, 8))
        cv.drawPath(rrect(-74, -182, 50, 14, 6), fill("#3a2a22"))
        cv.drawLine(50, -140, 44, -186, stroke("#444", 6))
        cv.drawLine(28, -190, 64, -186, stroke("#222", 7, cap="round"))
        cv.drawPath(rrect(60, -200, 60, 34, 6), fill("#8c6a3c"))     # a basket


def bird_feeder(cv, x, y, s, t):
    with Xf(cv, x, y, s=s):
        cv.drawLine(0, 0, 0, -300, stroke("#5a4632", 10))
        cv.drawPath(poly([(-60, -300), (0, -350), (60, -300)]), fill("#7a5a3a"))
        cv.drawRect(skia.Rect.MakeLTRB(-44, -300, 44, -270), fill("#c9b48a"))
        hop = abs(math.sin(t * 3.1)) * 6
        cv.drawPath(ellipse(30, -288 - hop, 14, 10), fill("#8a5a3a"))
        cv.drawCircle(40, -294 - hop, 7, fill("#8a5a3a"))
        cv.drawPath(poly([(46, -294 - hop), (54, -292 - hop), (46, -290 - hop)]), fill("#e0a030"))


def washing_line(cv, a, b, t, sag=60, seed=0):
    """a line strung between two points with clothes pegged on it"""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag
    ln = skia.Path()
    ln.moveTo(*a)
    ln.quadTo(mx, my + sag, *b)
    cv.drawPath(ln, stroke("#e8e2d6", 2.0, a=0.8))
    cols = ["#e9e4d8", "#c45a5a", "#5b7fb0", "#f0d58a", "#e9e4d8", "#8fb37a"]
    n = 6
    for i in range(n):
        u = (i + 0.7) / (n + 0.4)
        x = (1 - u) ** 2 * a[0] + 2 * u * (1 - u) * mx + u ** 2 * b[0]
        y = (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * (my + sag) + u ** 2 * b[1]
        sc = abs(b[0] - a[0]) / 900 * (0.8 + 0.4 * hash01(i, seed, 71))
        sw = math.sin(t * 1.7 + i) * 4
        col = cols[i % len(cols)]
        if i % 2 == 0:
            sh = poly([(x - 40 * sc, y), (x + 40 * sc, y), (x + 34 * sc + sw, y + 90 * sc), (x - 34 * sc + sw, y + 90 * sc)])
        else:
            sh = poly([(x - 30 * sc, y), (x + 30 * sc, y), (x + 24 * sc + sw, y + 60 * sc), (x - 24 * sc + sw, y + 60 * sc)])
        cv.drawPath(sh, fill(col))
        cv.drawPath(sh, stroke(shade(col, 0.75), 1.2, a=0.6))


# ================================================================= the views
def _amb(P, st):
    a = st.get("amb", P["amb"])
    k = st.get("amb_k", 1.0)
    return tuple(lerp(1.0, c, 1.0) * k for c in a)


def _weather(R, st, t, img):
    import engine as E_
    rain = st.get("rain", 0.0)
    if rain > 0.02:
        al = R.rain(st.get("seed", 3)).alpha(t, rain)
        if al is not None:
            img = E_.shade_rain(img, al, rain)
    return img


def _sun(P, st, default):
    if "sun" in st:
        return st["sun"]
    return default


def quad_matrix(src, dst):
    m = skia.Matrix()
    ok = m.setPolyToPoly([skia.Point(*p) for p in src], [skia.Point(*p) for p in dst])
    assert ok
    return m


LOC = [(-150, -60), (1650, -60), (1650, FH), (-150, FH)]     # the part of each facade the corner view shows
CORNER = dict(
    hers=[(-420, -60), (540, 410), (540, 1330), (-420, 2010)],   # near edge on the left, corner in the middle
    his=[(540, 410), (1500, -60), (1500, 2010), (540, 1330)],    # corner on the left, near edge on the right
)


def corner_matrix(bld):
    """facade-local -> corner-view world.  Her wall runs from the left edge
    toward the corner, his from the corner out to the right edge."""
    if bld == "hers":
        return quad_matrix(LOC, CORNER["hers"])
    src = [(1650, -60), (-150, -60), (-150, FH), (1650, FH)]  # mirrored so his hero window faces hers
    return quad_matrix(src, CORNER["his"])


def corner_point(bld, x, y):
    p = corner_matrix(bld).mapXY(x, y)
    return (p.x(), p.y())


def corner_scale(bld, x, y):
    a = corner_point(bld, x - 50, y)
    b = corner_point(bld, x + 50, y)
    return math.hypot(b[0] - a[0], b[1] - a[1]) / 100.0


def window_sill_pt(bld, view="corner"):
    """screen point (world, corner view) just in front of the hero window's sill"""
    return corner_point(bld, HERO[0], HERO[1] + 120)


def _vp(q):
    """vanishing point of a wall quad (intersection of its top and bottom edges)"""
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = q[0], q[1], q[3], q[2]
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    a = x1 * y2 - y1 * x2
    b = x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d)


def _floor(cv, P, era, t, snow=0.0, wet=0.0):
    base = "#9b958a" if era == "young" else "#a9a39a"
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 900, W + 1200, H + 1400),
                fill(base, shader=lin((0, 1330), (0, H + 200), [shade(base, 0.9), shade(base, 1.08)])))
    vh = _vp(CORNER["hers"])     # her wall's direction
    vg = _vp(CORNER["his"])
    Mh, Mg = corner_matrix("hers"), corner_matrix("his")
    p = stroke(shade(base, 0.72), 2.2, a=0.55)
    for k in range(-2, 40):
        lx = -150 + k * 120
        a = Mh.mapXY(lx, FH)
        b = Mg.mapXY(lx, FH)
        for (px, py), (vx, vy) in (((a.x(), a.y()), vg), ((b.x(), b.y()), vh)):
            dx, dy = px - vx, py - vy
            cv.drawLine(px, py, px + dx * 6, py + dy * 6, p)
    if era == "now":
        # a round lawn and a path
        cv.drawPath(ellipse(540, 1700, 520, 150), fill("#6f8f55"))
        cv.drawPath(ellipse(540, 1700, 520, 150), stroke("#c9c0ae", 18))
        for i in range(60):
            a = 2 * math.pi * hash01(i, 77)
            rr = 0.9 * math.sqrt(hash01(i, 78))
            cv.drawLine(540 + 500 * rr * math.cos(a), 1700 + 140 * rr * math.sin(a), 540 + 500 * rr * math.cos(a) + 3,
                        1700 + 140 * rr * math.sin(a) - 9, stroke("#88a86a", 2.5))
    if snow > 0:
        cv.drawRect(skia.Rect.MakeLTRB(-1200, 900, W + 1200, H + 1400), fill("#eef2f7", 0.85 * snow))
    if wet > 0:
        cv.drawRect(skia.Rect.MakeLTRB(-1200, 900, W + 1200, H + 1400), fill(P["sky_top"], 0.25 * wet))


def plane_trail(cv, pts, s, alpha=1.0):
    """the dotted line a plane leaves behind it, like the doodle on his notes"""
    if len(pts) < 2:
        return
    n = len(pts)
    for i in range(n - 1):
        a = (i + 1) / n
        p = stroke("#ffffff", max(2.0, s * 0.05), a=0.6 * a * alpha, cap="round")
        p.setPathEffect(skia.DashPathEffect.Make([max(4.0, s * 0.12), max(6.0, s * 0.16)], 0))
        cv.drawLine(*pts[i], *pts[i + 1], p)


def _planes(cv, cam, planes, lo=-1e9, hi=1e9):
    """planes: [(plane dict, depth)]; depth None = screen space (a chase camera)"""
    for pl, depth in planes:
        if depth is not None and not (lo <= depth < hi):
            continue
        if depth is None and lo > -1e9:
            continue
        if depth is None:
            cv.save()
        else:
            cam.layer(cv, depth).__enter__()
        if pl.get("trail"):
            plane_trail(cv, pl["trail"], pl["s"], pl.get("alpha", 1.0))
        draw_plane(cv, pl["x"], pl["y"], pl["s"], pl.get("fwd", (1, 0, 0)), pl.get("roll", 0.0),
                   ink=pl.get("ink"), alpha=pl.get("alpha", 1.0), shadow=pl.get("shadow"))
        cv.restore()


def finish(img, st):
    """the film's look: a touch more contrast and colour than the raw paint"""
    con = st.get("contrast", 1.07)
    sat = st.get("sat", 1.1)
    lum = img.mean(axis=2, keepdims=True)
    img = lum + (img - lum) * sat
    return 0.5 + (img - 0.5) * con


def render_corner(R, st, t):
    """Wide: the inside corner of the courtyard, her wall on the left, his on the
    right, both hero windows facing each other across the yard.
    st: tod, era, cam, rose/tom (bust states or None), open_rose/open_tom,
    dark_tom, planes [(plane dict, depth)], season, snow, rain, leaves, extra."""
    t = st.get("tw", t)          # a time-lapse can run the clock faster
    from toon import lit
    import engine as E_
    P = palette(st.get("tod", "dawn"))
    P.update(st.get("pal_over", {}))
    cam = st.get("cam") or __import__("toon_world").Camera()
    era = st.get("era", "young")
    season = st.get("season", "summer")
    snow = st.get("snow", 0.0)
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.15):
        sky(cv, P, t, rect=(-1400, -1600, W + 1400, 1500), sun=st.get("sun"), clouds=st.get("clouds", 0.6),
            seed=st.get("seed", 0), stars=st.get("stars", 0.0))
    with cam.layer(cv, 0.45):
        skyline(cv, P, 640, seed=2)
    with cam.layer(cv, 1.0):
        with lit(cv, _amb(P, st), P["key"], P["key_k"], st.get("key_pos", (W * 0.2, 300)), 1500):
            _floor(cv, P, era, t, snow=snow, wet=st.get("wet", 0.0))
            for bld in ("hers", "his"):
                cv.save()
                cv.concat(corner_matrix(bld))
                facade(cv, bld, P, t, era=era, x0=-150 - (0 if bld == "hers" else 0), x1=1650, hero=False,
                       lit_seed=1 if bld == "his" else 0, snow=snow)
                who = st.get("rose" if bld == "hers" else "tom")
                hero_window(cv, bld, P, t, who=who, open_k=st.get("open_rose" if bld == "hers" else "open_tom", 1.0),
                            dark=st.get("dark_tom", False) and bld == "his", snow=snow,
                            drops=st.get("drops", 0.0), lamp=st.get("lamp_" + bld))
                cv.restore()
            # wall shading: the corner itself is darker
            for bld in ("hers", "his"):
                q = CORNER[bld]
                cv.drawPath(poly(q), fill("#000", st.get("wall_shade_" + bld, 0.18 if bld == "his" else 0.0)))
            cv.drawLine(540, 410, 540, 1330, stroke("#000", 6, a=0.25, blur=3))
            if era == "young":
                if st.get("washing", True):
                    washing_line(cv, corner_point("hers", 1450, 900), corner_point("his", 1450, 900), t)
                bicycle(cv, *corner_point("hers", 1300, FH), corner_scale("hers", 1300, FH) * 1.4)
            else:
                bench(cv, *corner_point("his", 1250, FH), corner_scale("his", 1250, FH) * 1.3, P)
                bird_feeder(cv, 300, 1720, 0.9, t)
                if st.get("care", True):
                    wx = st.get("chair_x", 760)
                    wheelchair(cv, wx, 1880, 0.95, t * 0.4, face=-1)
                    nurse(cv, wx + 140, 1890, 0.95, t, walk=st.get("walk", 0.0), face=-1)
            for extra in st.get("extra", []):
                extra(cv, t)
    _planes(cv, cam, st.get("planes", []))
    with cam.layer(cv, 1.5):
        if st.get("branches", True):
            with lit(cv, _amb(P, st)):
                branches(cv, P, t, season=season, side=-1, y=-120, s=1.2, seed=1)
    img = to_bgr_float(s)
    fx = st.get("fx", {})
    if snow > 0 or st.get("snowfall", 0) > 0:
        s2 = new_surface()
        c2 = s2.getCanvas()
        c2.clear(skia.Color4f(0, 0, 0, 0))
        draw_snow(c2, t, st.get("snowfall", snow))
        from toon import over_premul
        img = over_premul(img, to_bgra_float(s2))
    if st.get("leaves", 0) > 0:
        s2 = new_surface()
        c2 = s2.getCanvas()
        c2.clear(skia.Color4f(0, 0, 0, 0))
        draw_leaves(c2, t, st["leaves"])
        from toon import over_premul
        img = over_premul(img, to_bgra_float(s2))
    del fx
    return finish(_weather(R, st, t, img), st)


def render_facade(R, st, t):
    """One building straight on; cam in facade coordinates (depth 1 = the wall).
    st: bld, tod, era, cam, who (bust state) / open / dark / drops / snow,
    planes [(plane, depth)] in facade coordinates, extra [fn(cv, t)], ground
    (props in front: 'care'), rain, snowfall, leaves."""
    t = st.get("tw", t)          # a time-lapse can run the clock faster
    from toon import lit, over_premul
    import toon_world as WD
    P = palette(st.get("tod", "dawn"))
    P.update(st.get("pal_over", {}))
    cam = st.get("cam") or WD.Camera(HERO[0], HERO[1], 1.0)
    bld = st.get("bld", "hers")
    era = st.get("era", "young")
    snow = st.get("snow", 0.0)
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.2):
        sky(cv, P, t, rect=(-3000, -4000, 4000, 2600), sun=st.get("sun"), clouds=st.get("clouds", 0.6),
            seed=st.get("seed", 0) + 5)
    with cam.layer(cv, 0.55):
        skyline(cv, P, -100, x0=-2600, x1=3600, seed=4)
    with cam.layer(cv, 1.0):
        with lit(cv, _amb(P, st), P["key"], P["key_k"], cam.to_screen(1.0, *st.get("key_at", (200, 600))), 1600 *
                 cam.zoom):
            # the ground in front of the building
            gcol = "#9b958a" if era == "young" else "#a9a39a"
            cv.drawRect(skia.Rect.MakeLTRB(-4000, FH, 5000, FH + 3000), fill(gcol))
            if snow > 0:
                cv.drawRect(skia.Rect.MakeLTRB(-4000, FH, 5000, FH + 3000), fill("#eef2f7", 0.9 * snow))
            facade(cv, bld, P, t, era=era, x0=-2600, x1=3600, hero=False, lit_seed=0 if bld == "hers" else 1,
                   snow=snow)
            hero_window(cv, bld, P, t, who=st.get("who"), open_k=st.get("open", 0.0), dark=st.get("dark", False),
                        drops=st.get("drops", 0.0), snow=snow, frost=st.get("frost", 0.0), lamp=st.get("lamp"),
                        curtain=st.get("curtain", 0.35))
            if era == "now" and st.get("ground", True):
                # the ramp and handrail to the door, a bench, the feeder
                d0 = HERO[0] + 140
                cv.drawPath(poly([(d0, FH), (d0 + 600, FH), (d0 + 600, FH - 6), (d0, FH - 30)]), fill("#b9b2a6"))
                cv.drawLine(d0, FH - 120, d0 + 600, FH - 96, stroke("#8a9099", 8))
                for k in range(4):
                    cv.drawLine(d0 + 200 * k, FH - 120 + 8 * k, d0 + 200 * k, FH - 20, stroke("#8a9099", 6))
                bench(cv, HERO[0] - 520, FH + 60, 1.1, P)
                bird_feeder(cv, HERO[0] + 980, FH + 80, 1.1, t)
                if st.get("care", True):
                    wx = st.get("chair_x", HERO[0] - 180)
                    wheelchair(cv, wx, FH + 140, 1.15, t * 0.3, face=1)
                    nurse(cv, wx - 170, FH + 150, 1.15, t, walk=st.get("walk", 0.0), face=1)
            elif era == "young" and st.get("ground", True):
                bicycle(cv, HERO[0] - 420, FH + 40, 1.3)
            for extra in st.get("extra", []):
                extra(cv, t)
    _planes(cv, cam, st.get("planes", []))
    if st.get("branches"):
        with cam.layer(cv, 1.6):
            with lit(cv, _amb(P, st)):
                branches(cv, P, t, season=st.get("season", "summer"), side=st["branches"],
                         x=cam.cx + st["branches"] * 700, y=cam.cy - 1100, s=1.6, seed=2)
    img = to_bgr_float(s)
    for kind in ("snowfall", "leaves"):
        a = st.get(kind, 0.0)
        if a > 0:
            s2 = new_surface()
            c2 = s2.getCanvas()
            c2.clear(skia.Color4f(0, 0, 0, 0))
            (draw_snow if kind == "snowfall" else draw_leaves)(c2, t, a)
            img = over_premul(img, to_bgra_float(s2))
    return finish(_weather(R, st, t, img), st)


# ------------------------------------------------------------------ from inside her room
POV_WIN = skia.Rect.MakeLTRB(120, 250, 960, 1460)     # her window opening, on screen


def pov_his_matrix(push=0.0):
    """his facade as seen from her window: a little off-axis, hero window near the middle"""
    sc = lerp(0.62, 0.62 * 1.9, push)
    cx, cy = 540, 1000
    hx, hy = HERO
    src = [(hx - 900, hy - 1000), (hx + 900, hy - 1000), (hx + 900, hy + 1100), (hx - 900, hy + 1100)]
    k = 0.06    # perspective: the right side is a bit nearer
    dst = [(cx - 900 * sc, cy - 1000 * sc * (1 - k)), (cx + 900 * sc, cy - 1000 * sc * (1 + k)),
           (cx + 900 * sc, cy + 1100 * sc * (1 + k)), (cx - 900 * sc, cy + 1100 * sc * (1 - k))]
    return quad_matrix(src, dst)


def pov_point(x, y, push=0.0):
    p = pov_his_matrix(push).mapXY(x, y)
    return (p.x(), p.y())


def render_pov(R, st, t):
    """From inside her room, out of her open window, across to his.
    st: tod, era, cam (screen space), tom (bust state), open_tom, dark_tom,
    push (0..1 zooms the far side), planes [(plane, depth)], sill_props,
    open (her sash), curtain, rain, snowfall, season, near (callables drawn
    at depth 1.25, e.g. her hand)."""
    t = st.get("tw", t)          # a time-lapse can run the clock faster
    from toon import dof, lit, over_premul
    import toon_world as WD
    P = palette(st.get("tod", "dawn"))
    P.update(st.get("pal_over", {}))
    cam = st.get("cam") or WD.Camera()
    era = st.get("era", "young")
    push = st.get("push", 0.0)
    snow = st.get("snow", 0.0)
    # ---- outside (rendered sharp, then softened a touch)
    so = new_surface()
    cv = so.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.7):
        sky(cv, P, t, rect=(-800, -1200, W + 800, H), sun=st.get("sun"), clouds=st.get("clouds", 0.6), seed=9)
        with lit(cv, _amb(P, st), P["key"], P["key_k"] * 0.8, (900, 500), 1400):
            cv.save()
            cv.concat(pov_his_matrix(push))
            gcol = "#9b958a" if era == "young" else "#a9a39a"
            cv.drawRect(skia.Rect.MakeLTRB(-2000, FH, 3500, FH + 2000), fill(gcol))
            facade(cv, "his", P, t, era=era, x0=-400, x1=1900, hero=False, lit_seed=1, snow=snow)
            hero_window(cv, "his", P, t, who=st.get("tom"), open_k=st.get("open_tom", 1.0),
                        dark=st.get("dark_tom", False), snow=snow, drops=st.get("drops_far", 0.0))
            cv.restore()
        if st.get("branches", True):
            with lit(cv, _amb(P, st)):
                branches(cv, P, t, season=st.get("season", "summer"), side=1, y=240, s=1.0, seed=4)
    _planes(cv, cam, st.get("planes", []), -10, 1.1)
    img = to_bgr_float(so)
    a = st.get("snowfall", 0.0)
    if a > 0:
        s2 = new_surface()
        c2 = s2.getCanvas()
        c2.clear(skia.Color4f(0, 0, 0, 0))
        draw_snow(c2, t, a, n=160)
        img = over_premul(img, to_bgra_float(s2))
    img = _weather(R, st, t, img)
    img = dof(img, st.get("far_blur", 1.2), bokeh=0.3)
    # ---- her room around the window (in focus)
    sf = new_surface()
    cv = sf.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    wall = st.get("wall", "#d9c6a5" if era == "young" else "#d8d2c4")
    o = POV_WIN
    open_k = st.get("open", 1.0)
    with cam.layer(cv, 1.25):
        with lit(cv, _amb(P, st), P["key"], P["key_k"] * 0.6, (540, 900), 1100):
            room = skia.Path()
            room.addRect(skia.Rect.MakeLTRB(-600, -800, W + 600, H + 800))
            room.addRect(o)
            room.setFillType(skia.PathFillType.kEvenOdd)
            cv.drawPath(room, fill(wall, shader=rad((540, 900), 1300, [wall, shade(wall, 0.55)], [0.35, 1])))
            if era == "young":   # wallpaper stripes
                for k in range(-14, 30):
                    x = -600 + k * 60
                    cv.save()
                    cv.clipPath(room)
                    cv.drawLine(x, -800, x, H + 800, stroke(shade(wall, 0.9), 14, a=0.35))
                    cv.restore()
            # deep reveal + frame
            fr = skia.Path()
            fr.addRect(skia.Rect.MakeLTRB(o.left() - 40, o.top() - 40, o.right() + 40, o.bottom() + 30))
            fr.addRect(o)
            fr.setFillType(skia.PathFillType.kEvenOdd)
            cv.drawPath(fr, fill("#efe8dc"))
            cv.drawRect(skia.Rect.MakeLTRB(o.left(), o.top(), o.right(), o.top() + 26), fill("#000", 0.15))
            # sashes: the upper one fixed; the lower one pushed up behind it, so the
            # bottom 60% is open air
            split = o.top() + o.height() * 0.4
            lo_h = o.bottom() - split
            lift = open_k * (lo_h - 6)
            sashes = [(o.top(), split + 14), (split - 14 - lift, o.bottom() - lift)]
            for top, bot in sashes:
                sp = skia.Path()
                sp.addRect(skia.Rect.MakeLTRB(o.left(), top, o.right(), bot))
                sp.addRect(skia.Rect.MakeLTRB(o.left() + 28, top + 28, o.right() - 28, bot - 28))
                sp.setFillType(skia.PathFillType.kEvenOdd)
                cv.save()
                cv.clipRect(o)
                cv.drawPath(sp, fill("#f6f1e8"))
                gl = skia.Rect.MakeLTRB(o.left() + 28, top + 28, o.right() - 28, bot - 28)
                cv.drawRect(gl, fill("#ffffff", 0.06))
                hp = poly([(gl.left() + gl.width() * 0.2, gl.top()), (gl.left() + gl.width() * 0.42, gl.top()),
                           (gl.left() + gl.width() * 0.12, gl.bottom()), (gl.left() - gl.width() * 0.1, gl.bottom())])
                cv.save()
                cv.clipRect(gl)
                cv.drawPath(hp, fill("#ffffff", 0.07))
                cv.restore()
                cv.drawLine(540, top + 28, 540, bot - 28, stroke("#f6f1e8", 14))
                cv.restore()
            if st.get("drops", 0) > 0 and open_k < 0.5:
                glass_drops(cv, skia.Rect.MakeLTRB(o.left() + 28, split, o.right() - 28, o.bottom() - 28), t,
                            st["drops"] * 3, seed=19)
            # sill (deep, we look down onto it)
            sill = poly([(o.left() - 60, o.bottom()), (o.right() + 60, o.bottom()),
                         (o.right() + 170, o.bottom() + 190), (o.left() - 170, o.bottom() + 190)])
            cv.drawPath(sill, fill("#e9e1d3", shader=lin((0, o.bottom()), (0, o.bottom() + 190),
                                                         ["#d6ccba", "#f3ede2"])))
            cv.drawRect(skia.Rect.MakeLTRB(o.left() - 170, o.bottom() + 190, o.right() + 170, o.bottom() + 232),
                        fill("#cfc4b0"))
            cv.drawRect(skia.Rect.MakeLTRB(o.left() - 170, o.bottom() + 232, o.right() + 170, o.bottom() + 250),
                        fill("#000", 0.2, blur=6))
            # curtains, tied back at the sides
            cu = st.get("curtain", 0.25)
            ccol = "#c98f7a" if era == "young" else "#a9b8a4"
            for sd in (-1, 1):
                edge = o.left() if sd < 0 else o.right()
                inner = edge - sd * (30 + 300 * cu)        # how far it reaches into the window
                outer = edge + sd * 260
                tie_y = o.top() + o.height() * 0.62
                p = skia.Path()
                p.moveTo(outer, o.top() - 130)
                p.lineTo(inner, o.top() - 130)
                p.cubicTo(inner, o.top() + 200, edge - sd * 10, tie_y - 160, edge + sd * 20, tie_y)
                p.cubicTo(edge - sd * 30, tie_y + 160, edge - sd * 60, o.bottom() + 120, edge - sd * 40,
                          o.bottom() + 250)
                p.lineTo(outer, o.bottom() + 250)
                p.close()
                cv.drawPath(p, fill(ccol, shader=lin((inner, 0), (outer, 0),
                                                     [ccol, shade(ccol, 0.85), ccol, shade(ccol, 0.6)])))
                for k in range(5):
                    fx = lerp(inner, outer, k / 5)
                    fl = skia.Path()
                    fl.moveTo(fx, o.top() - 120)
                    fl.quadTo(lerp(edge + sd * 20, outer, k / 5) - sd * 20, tie_y,
                              lerp(edge - sd * 40, outer, k / 5), o.bottom() + 240)
                    cv.drawPath(fl, stroke(shade(ccol, 0.7), 5, a=0.4))
                cv.drawPath(ellipse(edge + sd * 30, tie_y, 46, 16), fill("#b08a4a"))
            cv.drawRect(skia.Rect.MakeLTRB(-600, o.top() - 150, W + 600, o.top() - 126), fill("#6a5240"))
            for prop in st.get("sill_props", ["plant", "jar"]):
                _sill_prop(cv, prop, o, t, st)
    for fn in st.get("near", []):
        with cam.layer(cv, 1.25):
            fn(cv, t)
    _planes(cv, cam, st.get("planes", []), 1.1, 10)
    for pl, depth in st.get("planes", []):
        if depth is None:
            draw_plane(cv, pl["x"], pl["y"], pl["s"], pl.get("fwd", (1, 0, 0)), pl.get("roll", 0.0))
    from toon import blur_rgba
    img = over_premul(img, blur_rgba(to_bgra_float(sf), st.get("near_blur", 0.0)))
    return finish(img, st)


def _sill_prop(cv, prop, o, t, st):
    y = o.bottom() + 120
    if prop == "plant":
        x = o.left() + 10
        cv.drawPath(poly([(x - 60, y - 70), (x + 60, y - 70), (x + 44, y + 30), (x - 44, y + 30)]), fill("#b5653f"))
        cv.drawRect(skia.Rect.MakeLTRB(x - 66, y - 84, x + 66, y - 64), fill("#c97650"))
        for i in range(9):
            a = math.radians(-150 + 120 * i / 8 + 4 * math.sin(t + i))
            L = 110 + 50 * hash01(i, 5)
            tip = (x + math.cos(a) * L, y - 80 + math.sin(a) * L)
            lf = skia.Path()
            lf.moveTo(x, y - 76)
            lf.quadTo((x + tip[0]) / 2 + 20 * math.cos(a + 1.5), (y - 76 + tip[1]) / 2 + 20 * math.sin(a + 1.5), *tip)
            lf.quadTo((x + tip[0]) / 2 - 20 * math.cos(a + 1.5), (y - 76 + tip[1]) / 2 - 20 * math.sin(a + 1.5), x, y - 76)
            cv.drawPath(lf, fill("#4f7d3a" if i % 2 else "#6c9a4a"))
    elif prop == "jar":
        x = o.right() - 40
        n = st.get("jar_n", 5)
        jar = skia.Rect.MakeLTRB(x - 70, y - 170, x + 70, y + 30)
        for i in range(n):
            px = x - 40 + 80 * hash01(i, 1)
            py = y + 10 - 170 * min(1.0, (i + 1) / max(n, 1)) * 0.9 + 20 * hash01(i, 2)
            draw_plane(cv, px, py, 70, fwd=(math.cos(i * 2.1), 0.3, 0.2 * math.sin(i)), roll=30 * math.sin(i * 3))
        cv.drawPath(rrect(jar.left(), jar.top(), jar.width(), jar.height(), 24), fill("#d8ecf0", 0.22))
        cv.drawPath(rrect(jar.left(), jar.top(), jar.width(), jar.height(), 24), stroke("#ffffff", 4, a=0.45))
        cv.drawLine(jar.left() + 24, jar.top() + 30, jar.left() + 24, jar.bottom() - 30, stroke("#ffffff", 7, a=0.35))
        cv.drawPath(rrect(jar.left() - 6, jar.top() - 20, jar.width() + 12, 30, 8), fill("#b08a4a"))
    elif prop == "photo":
        x = o.left() + 210
        photo_frame(cv, x, y - 40, 0.55, rot=-6)


def photo_frame(cv, x, y, s, rot=0.0, k=1.0):
    """a wedding photo in a little silver frame: the two of them at 21"""
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-170, -230, 340, 440, 14), fill("#000", 0.3, blur=12))
        cv.drawPath(rrect(-180, -240, 340, 440, 14), fill("#c9c6c0", shader=lin((-180, -240), (160, 200),
                                                                                   ["#efece6", "#a9a59e", "#dcd9d2"])))
        ph = skia.Rect.MakeLTRB(-150, -210, 130, 170)
        cv.drawRect(ph, fill("#d9c7a2"))
        cv.save()
        cv.clipRect(ph)
        cv.drawRect(ph, fill("#000", shader=rad((-10, -40), 300, ["#efe2c4", "#b39a72"])))
        # the couple, sepia, at the church door
        sep = dict(ROSE, skin="#e8d3b0", skin_sh="#c9ae88", skin_dk="#a88c66", blush="#d9b08a", hair="#6a4a32",
                   hair_hi="#8f6c4c", hair_sh="#4a3222", brow="#5a4030", iris_top="#3a2a1c", iris_bot="#6a5a40",
                   lips="#a8805c", mouth="#5a3e2a", cloth="#f4ecdc", cloth_sh="#d8ccb4", cloth_hi="#ffffff",
                   inner="#f4ecdc", inner_sh="#d8ccb4", button="#e8dcc0")
        sepm = dict(TOM, skin="#e3cba6", skin_sh="#c4a682", skin_dk="#a3865f", hair="#4a3424", hair_hi="#6a5038",
                    hair_sh="#2e1e14", brow="#3e2a1c", lips="#a07a58", mouth="#4e3424", cloth="#3e3428",
                    cloth_sh="#2a2219", cloth_hi="#5a4c3c", inner="#f2ead8", inner_sh="#d4c8b0", button="#8a7a62")
        bust(cv, -55, -40, 0.62, dict(who="rose", pal_force=sep, smile=0.9, t=0.0, blink=0.0, turn=0.25, look=0.2))
        bust(cv, 45, -55, 0.66, dict(who="tom", pal_force=sepm, smile=0.8, t=0.0, blink=0.0, turn=-0.2, look=-0.3))
        # veil
        v = skia.Path()
        v.moveTo(-100, -110)
        v.cubicTo(-150, -40, -150, 80, -130, 170)
        v.lineTo(-40, 170)
        v.cubicTo(-60, 80, -20, -60, -20, -110)
        v.close()
        cv.drawPath(v, fill("#ffffff", 0.35))
        for i in range(5):   # a little bouquet
            cv.drawCircle(-50 + 14 * math.cos(i * 1.3), 120 + 10 * math.sin(i * 1.3), 12, fill("#f3ead8"))
        cv.drawRect(ph, fill("#6a4a2a", 0.12))
        cv.restore()
        cv.drawRect(ph, stroke("#fff", 3, a=0.5))


# ------------------------------------------------------------------ inserts
def render_insert(R, st, t):
    """Close-up on a dark-warm or daylight bokeh background; st['items'] are
    callables(cv, t) drawn in screen space through st['cam'].
    st: bg (top, bottom), bokeh n, bokeh_cols, tod (for the light), amb."""
    t = st.get("tw", t)          # a time-lapse can run the clock faster
    from toon import blur_rgba, dof, lit, over_premul
    import toon_world as WD
    P = palette(st.get("tod", "dawn"))
    cam = st.get("cam") or WD.Camera()
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    top, bot = st.get("bg", (P["sky_top"], P["sky_bot"]))
    cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [top, bot])))
    seed = st.get("seed", 0)
    cols = st.get("bokeh_cols", (P["key"], "#ffffff", P["sky_bot"], P["haze"]))
    for i in range(st.get("bokeh", 22)):
        x = W * hash01(i, 51, seed) + 30 * math.sin(t * 0.3 + i)
        y = H * hash01(i, 52, seed)
        cv.drawCircle(x, y, 50 + 90 * hash01(i, 53), fill(cols[i % len(cols)], 0.16, blur=8))
    if st.get("bg_fn"):
        st["bg_fn"](cv, t)
    img = dof(to_bgr_float(s), st.get("bg_blur", 10), bokeh=0.5)
    img = _weather(R, dict(st, rain=st.get("rain", 0.0)), t, img)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, 1.0):
        with lit(cv, _amb(P, st), P["key"], P["key_k"] * 0.5, (300, 300), 1500):
            for item in st.get("items", []):
                item(cv, t)
    img = over_premul(img, blur_rgba(to_bgra_float(s2), st.get("blur", 0.0)))
    a = st.get("snowfall", 0.0)
    if a > 0:
        s3 = new_surface()
        c3 = s3.getCanvas()
        c3.clear(skia.Color4f(0, 0, 0, 0))
        draw_snow(c3, t, a, n=120, depth=(1.0, 2.0))
        img = over_premul(img, to_bgra_float(s3))
    rf = st.get("rain_front", 0.0)
    if rf > 0:
        img = _weather(R, dict(rain=rf, seed=st.get("seed", 0) + 50), t, img)
    return finish(img, st)
