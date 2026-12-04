"""The street set for The Umbrella Girl: one layered 2D world, drawn in code.

Layout at the base camera (1080x1920, zoom 1), looking from the bus shelter
across the street:

  far side (depth 0.4):  cafe (left), autumn tree, iron street lamp (right),
                         where the boy stands; stone building; sky above
  street   (depth 0.6):  wet asphalt with mirrored reflections of the lights
  near     (depth 1.0):  pavement, bench, bus-stop pole, Maya
  shelter  (depth 1.35): roof edge and glass panel framing the shot

Every layer is drawn through Camera.layer(depth): far layers move and zoom
less than near ones, which gives real parallax on every camera move.
"""
import math

import numpy as np
import skia

from toon_gfx import (ADD, SCREEN, Layer, Xf, clamp, ellipse, fill, hash01, lerp, lin, mix, poly, rad, rgb,
                      rrect, shade, spline, stroke, wobble, W, H)

# ----------------------------------------------------------------- geometry
FAR_BASE = 990        # far pavement line (feet of people across the street)
CURB_FAR = 1030
CURB_NEAR = 1250
LAMP_X = 860
BOY_SPOT = (905, FAR_BASE)
BOY_S = 0.235
MAYA_FEET = 1785
MAYA_S = 0.75
MAYA_X = 660
BENCH_X0, BENCH_X1, BENCH_SEAT = 40, 450, 1600
UMB_HANDLE, UMB_TIP = (452, 1446), (536, 1832)
D_SKY, D_FAR, D_STREET, D_NEAR, D_FG = 0.12, 0.4, 0.62, 1.0, 1.35


# ----------------------------------------------------------------- palettes
PAL = {
    "night": dict(
        sky0="#070d1a", sky1="#1d2238", sky2="#3a2d40", cloud="#1b2134",
        bld="#151c29", bld2="#1b2433", bld_hi="#263246", win_warm="#ffc46b", win_cool="#8fb0d6",
        win_off="#18202d", cafe_wall="#2e2321", cafe_win="#ffae4a", cafe_in="#7a4320", awning="#6e2a2a",
        awning2="#c9b796", lamp="#0c0f15", lamp_on=1.0,
        trunk="#1f1612", leaf0="#a54a22", leaf1="#c9702a", leaf2="#7a301b", leaf3="#d99a35",
        pave_far="#222a37", curb="#394253", asphalt="#0f141c", asphalt2="#171e29", lane="#6f7468",
        near="#262d39", near2="#1f252f", near_joint="#161b23", metal="#1b222c", glass_a=0.10,
        shelter_light=1.0, amb=(0.78, 0.78, 0.9), key="#ffd9a0", key_k=0.35, refl=1.0, sun=0.0),
    "day": dict(
        sky0="#5d93cf", sky1="#9cc3e6", sky2="#f6dcb3", cloud="#ffffff",
        bld="#8c7f76", bld2="#a39385", bld_hi="#c2b3a2", win_warm="#e8d3ae", win_cool="#a9c8e3",
        win_off="#6d7b8a", cafe_wall="#7a5a4c", cafe_win="#e6c08c", cafe_in="#8a6a52", awning="#9c3a35",
        awning2="#efe2c7", lamp="#20252c", lamp_on=0.0,
        trunk="#5a3d2c", leaf0="#d9692b", leaf1="#eea23d", leaf2="#b8452a", leaf3="#f2c14e",
        pave_far="#9a948d", curb="#b8b2aa", asphalt="#4a4f58", asphalt2="#5a606a", lane="#e8e4d4",
        near="#a39d95", near2="#948e86", near_joint="#7f7a73", metal="#4a525c", glass_a=0.16,
        shelter_light=0.0, amb=(1.0, 1.0, 1.0), key="#fff3d6", key_k=0.25, refl=0.55, sun=1.0),
    "dusk": dict(
        sky0="#1f2350", sky1="#7b4a73", sky2="#f39250", cloud="#c77a6e",
        bld="#3a2f40", bld2="#47394b", bld_hi="#6a5265", win_warm="#ffc46b", win_cool="#9db0d0",
        win_off="#2f2a3a", cafe_wall="#4a3330", cafe_win="#ffb055", cafe_in="#8a4c24", awning="#7a2e2e",
        awning2="#d9c3a0", lamp="#16141c", lamp_on=0.0,
        trunk="#3a261d", leaf0="#c4582a", leaf1="#e08a34", leaf2="#963a24", leaf3="#eab048",
        pave_far="#4d4450", curb="#6a5e66", asphalt="#2a2630", asphalt2="#38323e", lane="#c9b9a0",
        near="#5a4e58", near2="#4e444e", near_joint="#3a323b", metal="#2a2630", glass_a=0.12,
        shelter_light=0.3, amb=(0.92, 0.78, 0.78), key="#ffcf9a", key_k=0.35, refl=0.8, sun=0.4),
    # Part 2: grey rainy morning (overcast daylight, the cafe glowing warm across the street)
    "rainday": dict(
        sky0="#4c5d74", sky1="#7d8da1", sky2="#a9adb0", cloud="#93a0b0",
        bld="#4a5361", bld2="#58606e", bld_hi="#727c89", win_warm="#ffd08a", win_cool="#b5c6d8",
        win_off="#3b4452", cafe_wall="#574440", cafe_win="#ffbf6a", cafe_in="#8a5a36", awning="#7a2f2d",
        awning2="#d6cab2", lamp="#1c2128", lamp_on=0.0,
        trunk="#3d2b22", leaf0="#b8602d", leaf1="#d98d3c", leaf2="#8f3e25", leaf3="#e0b04c",
        pave_far="#5e646d", curb="#80858c", asphalt="#262a32", asphalt2="#343942", lane="#c4c1b4",
        near="#5f636a", near2="#53575e", near_joint="#42454b", metal="#30353c", glass_a=0.14,
        shelter_light=0.2, amb=(0.84, 0.88, 0.97), key="#eef3ff", key_k=0.12, refl=0.7, sun=0.0),
}


def palette(a, b=None, u=0.0):
    pa = PAL[a]
    if b is None or u <= 0:
        return dict(pa)
    pb = PAL[b]
    out = {}
    for k, v in pa.items():
        w = pb[k]
        if isinstance(v, str):
            out[k] = mix(v, w, u)
        elif isinstance(v, tuple):
            out[k] = tuple(lerp(x, y, u) for x, y in zip(v, w))
        else:
            out[k] = lerp(v, w, u)
    return out


# ----------------------------------------------------------------- camera
class Camera:
    """cx, cy: point of the near (depth 1) plane at screen centre; zoom: scale
    of the near plane; k: parallax strength (0 = flat lens zoom)."""

    def __init__(self, cx=W / 2, cy=H / 2, zoom=1.0, k=1.0, rot=0.0, ref=1.0):
        self.cx, self.cy, self.zoom, self.k, self.rot, self.ref = cx, cy, zoom, k, rot, ref

    def q(self, depth):
        """ref = the depth the camera numbers (cx, cy, zoom) refer to."""
        return 1 - self.k * (self.ref - depth)

    def matrix(self, depth):
        q = self.q(depth)
        z = self.zoom ** q
        ox = W / 2 + (self.cx - W / 2) * q
        oy = H / 2 + (self.cy - H / 2) * q
        m = skia.Matrix()
        m.setTranslate(W / 2, H / 2)
        if self.rot:
            m.preRotate(self.rot * q)
        m.preScale(z, z)
        m.preTranslate(-ox, -oy)
        return m

    def to_screen(self, depth, x, y):
        p = self.matrix(depth).mapXY(x, y)
        return (p.x(), p.y())

    def layer(self, cv, depth):
        return _CamCtx(cv, self.matrix(depth))


class _CamCtx:
    def __init__(self, cv, m):
        self.cv, self.m = cv, m

    def __enter__(self):
        self.cv.save()
        self.cv.concat(self.m)
        return self.cv

    def __exit__(self, *a):
        self.cv.restore()


# ================================================================= SKY
def draw_sky(cv, P, t, lightning=0.0):
    cv.drawRect(skia.Rect.MakeLTRB(-3000, -3000, 5000, 1100),
                fill("#000", shader=lin((0, -300), (0, 1000), [P["sky0"], P["sky1"], P["sky2"]], [0, 0.55, 1])))
    # drifting clouds
    for i in range(7):
        x = -600 + (i * 420 + t * 12 * (1 + hash01(i, 2))) % 2600
        y = -120 + 220 * hash01(i, 3)
        rx, ry = 260 + 200 * hash01(i, 4), 60 + 40 * hash01(i, 5)
        cv.drawPath(ellipse(x, y, rx, ry), fill(P["cloud"], 0.55, blur=40))
    if P["sun"] > 0.05:
        cv.drawCircle(820, 150, 420, fill("#fff1c9", 0.55 * P["sun"], blend=SCREEN,
                                           shader=rad((820, 150), 420, [(255, 245, 210, 1.0), (255, 245, 210, 0.0)])))
    if lightning > 0:
        cv.drawRect(skia.Rect.MakeLTRB(-3000, -3000, 5000, 1100), fill("#cfe0ff", 0.65 * lightning, blend=SCREEN))
        # forked bolt
        r = np.random.default_rng(11)
        x, y = 260.0, -200.0
        path = skia.Path()
        path.moveTo(x, y)
        while y < 520:
            x += r.uniform(-45, 45)
            y += r.uniform(30, 70)
            path.lineTo(x, y)
        cv.drawPath(path, stroke("#ffffff", 5, a=lightning))
        cv.drawPath(path, stroke("#9fc0ff", 18, a=0.5 * lightning, blur=10))


# ================================================================= FAR SIDE
def _windows(cv, x0, y0, x1, y1, cols, rows, P, seed, lit=0.45):
    cw = (x1 - x0) / cols
    rh = (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            hx = hash01(seed, i, j)
            x = x0 + i * cw + cw * 0.18
            y = y0 + j * rh + rh * 0.16
            w, h = cw * 0.64, rh * 0.62
            if hx < lit * (1 if P["lamp_on"] > 0.5 or P["sun"] < 0.5 else 0.2):
                c = P["win_warm"] if hash01(seed, i, j, 5) < 0.75 else P["win_cool"]
                cv.drawPath(rrect(x, y, w, h, 3), fill(c))
                cv.drawPath(rrect(x, y, w, h * 0.35, 3), fill("#ffffff", 0.12))
                # curtain silhouettes
                if hash01(seed, i, j, 9) < 0.4:
                    cv.drawRect(skia.Rect.MakeXYWH(x, y, w * 0.3, h), fill("#000", 0.25))
            else:
                cv.drawPath(rrect(x, y, w, h, 3), fill(P["win_off"]))
                cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h * 0.4), fill(P["sky1"], 0.18))
            cv.drawRect(skia.Rect.MakeXYWH(x - 4, y + h, w + 8, 6), fill(P["bld_hi"], 0.8))


def draw_far(cv, P, t, boy_fn=None, leaves=True, umbrella_far=None):
    """Far side of the street. boy_fn(cv) draws the boy in far-layer coords."""
    # background skyline
    for i in range(9):
        x = -700 + i * 300
        h = 380 + 260 * hash01(i, 21)
        cv.drawRect(skia.Rect.MakeLTRB(x, 520 - h, x + 280, 760), fill(P["bld"], 0.9))
        _windows(cv, x + 20, 540 - h, x + 260, 700, 4, 6, P, 100 + i, 0.3)
    # cafe building (left)
    cv.drawRect(skia.Rect.MakeLTRB(-700, 120, 560, FAR_BASE), fill(P["bld2"]))
    cv.drawRect(skia.Rect.MakeLTRB(-700, 120, 560, 150), fill(P["bld_hi"]))
    _windows(cv, -680, 170, 540, 640, 8, 3, P, 7, 0.5)
    # cafe ground floor
    cv.drawRect(skia.Rect.MakeLTRB(-700, 690, 560, FAR_BASE), fill(P["cafe_wall"]))
    win = skia.Rect.MakeLTRB(-120, 790, 470, 975)
    cv.drawRect(win, fill("#000", shader=lin((0, 790), (0, 975), [P["cafe_win"], P["cafe_in"]])))
    # interior: hanging bulbs, counter, chairs
    for i in range(6):
        bx = -80 + i * 95
        cv.drawLine(bx, 790, bx, 828, stroke("#2a1a10", 2))
        cv.drawCircle(bx, 834, 7, fill("#fff1c0"))
        cv.drawCircle(bx, 834, 30, fill("#ffd27a", 0.35, blur=14))
    cv.drawRect(skia.Rect.MakeLTRB(-120, 905, 470, 975), fill(P["cafe_in"], 0.9))
    for i in range(4):
        tx = -60 + i * 140
        cv.drawPath(rrect(tx, 890, 70, 10, 4), fill("#3a2214"))
        cv.drawLine(tx + 35, 900, tx + 35, 960, stroke("#3a2214", 5))
    cv.drawRect(win, stroke("#1a1210", 10))
    cv.drawLine(175, 790, 175, 975, stroke("#1a1210", 6))
    # cafe glow spilling out
    if P["lamp_on"] > 0.1 or P["sun"] < 0.5:
        cv.drawRect(skia.Rect.MakeLTRB(-200, 760, 560, 1060), fill(P["cafe_win"], 0.18, blur=50, blend=ADD))
    # door (Part 2: it can swing open, spilling warm light onto the pavement)
    door_open = P.get("door_open", 0.0)
    if door_open > 0:
        cv.drawRect(skia.Rect.MakeLTRB(488, 800, 552, FAR_BASE), fill("#ffcf8a"))
        cv.drawRect(skia.Rect.MakeLTRB(488, 800, 552, FAR_BASE), fill("#7a4320", 0.35))
        dw = 64 * (1 - 0.8 * door_open)
        cv.drawRect(skia.Rect.MakeLTRB(488, 796, 488 + dw, FAR_BASE + 4), fill("#24160f"))
        cv.drawPath(poly([(488, FAR_BASE), (552, FAR_BASE), (600, FAR_BASE + 40), (470, FAR_BASE + 40)]),
                    fill("#ffcf8a", 0.35 * door_open, blur=10, blend=ADD))
    else:
        cv.drawRect(skia.Rect.MakeLTRB(488, 800, 552, FAR_BASE), fill("#24160f"))
        cv.drawRect(skia.Rect.MakeLTRB(498, 812, 542, 900), fill(P["cafe_win"], 0.8))
    if P.get("bell", None) is not None:
        sw = P["bell"]
        with Xf(cv, 520, 792, rot=sw):
            cv.drawLine(0, 0, 0, 8, stroke("#c9a64a", 2))
            cv.drawPath(poly([(-6, 16), (6, 16), (3, 6), (-3, 6)]), fill("#d9b45a"))
    # awning (striped, scalloped)
    aw = skia.Path()
    aw.moveTo(-140, 720)
    aw.lineTo(490, 720)
    aw.lineTo(510, 778)
    for i in range(14, -1, -1):
        x = -160 + i * 670 / 14
        aw.quadTo(x + 670 / 28, 796, x, 778)
    aw.close()
    cv.drawPath(aw, fill(P["awning"]))
    cv.save()
    cv.clipPath(aw, doAntiAlias=True)
    for i in range(14):
        x = -160 + i * 670 / 14
        if i % 2 == 0:
            cv.drawRect(skia.Rect.MakeLTRB(x, 700, x + 670 / 14, 800), fill(P["awning2"], 0.9))
    cv.drawRect(skia.Rect.MakeLTRB(-200, 760, 600, 800), fill("#000", 0.25))
    cv.restore()
    # sign
    f = skia.Font(skia.Typeface("DejaVu Serif"), 52)
    f.setEmbolden(True)
    cv.drawString("Café Lumen", 40, 690, f, fill(P["cafe_win"] if P["lamp_on"] > 0.3 else P["awning2"]))
    if P["lamp_on"] > 0.3:
        cv.drawRect(skia.Rect.MakeLTRB(30, 640, 360, 700), fill(P["cafe_win"], 0.25, blur=22, blend=ADD))
    # stone building (right)
    cv.drawRect(skia.Rect.MakeLTRB(560, 60, 1900, FAR_BASE), fill(P["bld"]))
    for j in range(16):
        cv.drawLine(560, 80 + j * 58, 1900, 80 + j * 58, stroke(P["bld2"], 2, a=0.6))
    _windows(cv, 600, 100, 1880, 700, 9, 4, P, 13, 0.4)
    cv.drawRect(skia.Rect.MakeLTRB(1000, 760, 1500, 960), fill(P["win_off"]))       # closed bookshop
    cv.drawRect(skia.Rect.MakeLTRB(1000, 740, 1500, 770), fill(P["bld_hi"]))
    # road surface under the far kerb (fills the parallax gap at high zoom)
    cv.drawRect(skia.Rect.MakeLTRB(-1000, CURB_FAR, 2200, CURB_FAR + 700), fill(P["asphalt2"]))
    # far pavement
    cv.drawRect(skia.Rect.MakeLTRB(-1000, FAR_BASE - 4, 2200, CURB_FAR), fill(P["pave_far"]))
    cv.drawRect(skia.Rect.MakeLTRB(-1000, CURB_FAR - 8, 2200, CURB_FAR), fill(P["curb"]))
    # autumn tree between cafe and lamp
    draw_tree(cv, 690, FAR_BASE, 1.0, P, t, leaves)
    # Part 2: the cafe's A-frame chalkboard, written in the same hand as his notes
    if P.get("aframe"):
        from toon_cafe import aframe_sign
        aframe_sign(cv, 420, FAR_BASE + 2, P)
    # the boy (behind the lamp post so he can be half-hidden)
    if boy_fn:
        boy_fn(cv)
    if umbrella_far:
        umbrella_far(cv)
    draw_lamp(cv, LAMP_X, FAR_BASE, P, t)


def draw_tree(cv, x, base, sc, P, t, leaves=True):
    trunk = poly([(x - 16 * sc, base), (x + 16 * sc, base), (x + 9 * sc, base - 300 * sc), (x - 7 * sc, base - 300 * sc)])
    cv.drawPath(trunk, fill(P["trunk"]))
    for a, L in ((-35, 120), (28, 140), (-8, 150)):
        cv.drawLine(x, base - 260 * sc, x + math.sin(math.radians(a)) * L * sc, base - 260 * sc - L * sc,
                    stroke(P["trunk"], 9 * sc))
    sway = wobble(t, 0.18, 3.0, 6.0)
    cols = [P["leaf2"], P["leaf0"], P["leaf1"], P["leaf3"]]
    cx0, cy0 = x, base - 430 * sc
    # three tonal passes: dark underside, mid tone, lit top-right highlights
    for pas, (col, n, rr0, off, a) in enumerate(((P["leaf2"], 46, 44, (-10, 30), 1.0),
                                                 (P["leaf0"], 60, 36, (0, 0), 0.95),
                                                 (P["leaf1"], 40, 26, (22, -24), 0.9),
                                                 (P["leaf3"], 18, 16, (40, -50), 0.85))):
        for i in range(n):
            ang = hash01(i, pas, 1) * math.pi * 2
            rr = 175 * math.sqrt(hash01(i, pas, 2))
            px = cx0 + math.cos(ang) * rr * 1.2 + off[0] * sc + sway * (0.4 + hash01(i, 6))
            py = cy0 + math.sin(ang) * rr * 0.78 + off[1] * sc
            r = rr0 * (0.6 + 0.6 * hash01(i, pas, 3)) * sc
            cv.drawCircle(px, py, r, fill(col, a))
    if P["lamp_on"] > 0.3:
        cv.drawCircle(x + 150, base - 410, 150, fill("#ffcf7a", 0.10, blur=50, blend=ADD))
    if leaves:
        for i in range(10):
            ph = hash01(i, 8)
            u = (t * 0.09 + ph) % 1.0
            lx = x - 150 + 300 * hash01(i, 9) + math.sin(t * 2 + i) * 30 + u * 120
            ly = base - 420 + u * 460
            with Xf(cv, lx, ly, rot=t * 180 * (0.5 + ph)):
                cv.drawPath(ellipse(0, 0, 9, 5), fill(cols[i % 4]))


def draw_lamp(cv, x, base, P, t, on=None):
    on = P["lamp_on"] if on is None else on
    m = P["lamp"]
    # base, fluted post, arm, lantern
    cv.drawPath(poly([(x - 26, base), (x + 26, base), (x + 16, base - 60), (x - 16, base - 60)]), fill(m))
    cv.drawRect(skia.Rect.MakeLTRB(x - 8, base - 410, x + 8, base - 56), fill(m))
    cv.drawRect(skia.Rect.MakeLTRB(x - 14, base - 300, x + 14, base - 288), fill(m))
    ly = base - 410
    lan = poly([(x - 34, ly - 40), (x + 34, ly - 40), (x + 24, ly + 22), (x - 24, ly + 22)])
    flick = 1.0 + 0.04 * math.sin(t * 23) * math.sin(t * 7.1)
    glass = P["cafe_win"] if on > 0.3 else P["win_off"]
    cv.drawPath(lan, fill(mix(glass, "#fff4cf", 0.6 * on) if on > 0 else glass))
    cv.drawPath(lan, stroke(m, 5))
    cv.drawPath(poly([(x - 44, ly - 40), (x + 44, ly - 40), (x, ly - 84)]), fill(m))
    cv.drawCircle(x, ly - 90, 7, fill(m))
    if on > 0.02:
        k = on * flick
        cv.drawCircle(x, ly - 8, 230, fill("#ffd38a", 0.45 * k, blend=ADD,
                                           shader=rad((x, ly - 8), 230, [(255, 211, 138, 0.9), (255, 211, 138, 0.0)])))
        # light cone + pool on the pavement
        cone = poly([(x - 26, ly + 20), (x + 26, ly + 20), (x + 170, base + 10), (x - 170, base + 10)])
        cv.drawPath(cone, fill("#ffd38a", 0.12 * k, blur=18, blend=ADD))
        cv.drawPath(ellipse(x, base + 6, 190, 26), fill("#ffd38a", 0.35 * k, blur=14, blend=ADD))


# ================================================================= STREET
def draw_street(cv, P, t, wet=1.0):
    cv.drawRect(skia.Rect.MakeLTRB(-2000, CURB_FAR, 3000, CURB_NEAR + 40),
                fill("#000", shader=lin((0, CURB_FAR), (0, CURB_NEAR), [P["asphalt2"], P["asphalt"]])))
    # dashed centre line
    for i in range(-20, 30):
        x = i * 170
        cv.drawPath(poly([(x, 1132), (x + 90, 1132), (x + 92, 1142), (x - 2, 1142)]), fill(P["lane"], 0.5))
    # near curb
    cv.drawRect(skia.Rect.MakeLTRB(-2000, CURB_NEAR - 6, 3000, CURB_NEAR + 14), fill(P["curb"]))
    cv.drawRect(skia.Rect.MakeLTRB(-2000, CURB_NEAR - 6, 3000, CURB_NEAR - 2), fill("#ffffff", 0.08))


def draw_reflections(cv, P, t, wet=1.0):
    """Mirror images of the far lights on the wet road (drawn in far-layer coords)."""
    k = wet * P["refl"]
    if k <= 0.01:
        return
    wob = lambda i: 6 * math.sin(t * 3.0 + i)  # noqa: E731
    on = P["lamp_on"]
    if on > 0.02:
        cv.drawPath(ellipse(LAMP_X + wob(1), 1140, 26, 120), fill("#ffcf7a", 0.55 * k * on, blur=12, blend=ADD))
    # cafe window and bulbs
    cv.drawPath(rrect(-110, CURB_FAR + 8, 570, 150, 40), fill(P["cafe_win"], 0.22 * k, blur=20, blend=ADD))
    for i in range(6):
        cv.drawPath(ellipse(-80 + i * 95 + wob(i), 1080 + 30, 6, 46), fill("#ffe2a0", 0.4 * k, blur=5, blend=ADD))
    # sky sheen
    cv.drawRect(skia.Rect.MakeLTRB(-2000, CURB_FAR, 3000, CURB_FAR + 60),
                fill(P["sky2"], 0.18 * k, blur=18))


def draw_puddle_ripples(cv, t, rain, x0, x1, y0, y1, seed=0, n=40, col="#c9dbff", sy=0.3, size=1.0):
    """Expanding ripple rings where drops hit (analytic in time)."""
    if rain <= 0.02:
        return
    count = int(n * min(rain, 1.4))
    for i in range(count):
        per = 0.55 + 0.5 * hash01(i, seed, 1)
        ph = hash01(i, seed, 2) * per
        cyc = math.floor((t + ph) / per)
        u = ((t + ph) % per) / per
        x = x0 + (x1 - x0) * hash01(i, seed, cyc, 3)
        y = y0 + (y1 - y0) * hash01(i, seed, cyc, 4)
        r = (4 + 30 * u) * size
        cv.drawPath(ellipse(x, y, r, r * sy), stroke(col, 1.6 * size, a=0.55 * (1 - u)))
        if u < 0.25:
            v = u / 0.25
            cv.drawCircle(x, y - 10 * size * math.sin(math.pi * v), 1.8 * size, fill(col, 0.7 * (1 - v)))


# ================================================================= NEAR SIDE
def draw_near(cv, P, t, rain, bench=True, sign=False):
    cv.drawRect(skia.Rect.MakeLTRB(-2000, CURB_NEAR + 14, 3000, 2600),
                fill("#000", shader=lin((0, CURB_NEAR), (0, 2100), [P["near2"], P["near"]])))
    for j in range(8):
        y = CURB_NEAR + 80 + j * j * 22
        cv.drawLine(-2000, y, 3000, y, stroke(P["near_joint"], 3, a=0.7))
    for i in range(-10, 20):
        x = i * 160
        cv.drawLine(x, CURB_NEAR + 14, x * 1.6 - 300, 2600, stroke(P["near_joint"], 3, a=0.5))
    # puddle in front of the bench reflecting the shelter light
    pud = ellipse(760, 1860, 330, 48)
    cv.drawPath(pud, fill(P["asphalt"], 0.6))
    cv.drawPath(ellipse(760, 1858, 260, 30), fill(P["sky2"], 0.25 * P["refl"], blur=10))
    cv.save()
    cv.clipPath(pud, doAntiAlias=True)
    draw_puddle_ripples(cv, t, rain, 440, 1080, 1820, 1900, seed=5, n=10)
    cv.restore()
    draw_puddle_ripples(cv, t, rain * 0.5, -300, 1400, CURB_NEAR + 30, CURB_NEAR + 200, seed=9, n=26, sy=0.22)
    if sign:
        draw_stop_sign(cv, 64, CURB_NEAR + 40, P)
    if bench:
        draw_bench(cv, P)


def draw_stop_sign(cv, x, base, P):
    cv.drawRect(skia.Rect.MakeLTRB(x - 7, base - 640, x + 7, base), fill(P["metal"]))
    cv.drawCircle(x, base - 660, 62, fill("#1d6b3a"))
    cv.drawCircle(x, base - 660, 52, fill("#f3efe2"))
    f = skia.Font(skia.Typeface("DejaVu Sans", skia.FontStyle.Bold()), 58)
    cv.drawString("14", x - 34, base - 640, f, fill("#1d3a6b"))
    cv.drawRect(skia.Rect.MakeLTRB(x - 50, base - 590, x + 50, base - 520), fill("#f3efe2"))
    f2 = skia.Font(skia.Typeface("DejaVu Sans", skia.FontStyle.Bold()), 18)
    cv.drawString("BUS STOP", x - 46, base - 548, f2, fill("#1d3a6b"))


def draw_bench(cv, P):
    m = mix(P["metal"], "#6b7480", 0.35)
    wood = mix("#a8703f", P["near"], 0.15)
    x0, x1, y = BENCH_X0, BENCH_X1, BENCH_SEAT
    cv.drawPath(ellipse((x0 + x1) / 2, y + 182, (x1 - x0) / 2 + 40, 18), fill("#000", 0.45, blur=10))
    for lx in (x0 + 40, x1 - 40):
        cv.drawPath(rrect(lx - 9, y - 160, 18, 345, 6), fill(m))
        cv.drawPath(rrect(lx - 30, y + 170, 60, 12, 4), fill(m))
    for k, yy in enumerate((y - 160, y - 118)):
        cv.drawPath(rrect(x0, yy, x1 - x0, 30, 7), fill(wood, shader=lin((0, yy), (0, yy + 30), [shade(wood, 1.25), wood, shade(wood, 0.7)])))
    cv.drawPath(rrect(x0 - 14, y, x1 - x0 + 28, 34, 7), fill(wood, shader=lin((0, y), (0, y + 34), [shade(wood, 1.3), wood, shade(wood, 0.65)])))
    for xx in range(int(x0) + 30, int(x1) - 20, 70):
        cv.drawLine(xx, y + 6, xx + 30, y + 6, stroke("#ffffff", 2, a=0.12))


def draw_led(cv, x, y, text, t, blink=False):
    cv.drawLine(x + 40, y - 1400, x + 40, y, stroke("#2a2f38", 6))
    cv.drawLine(x + 280, y - 1400, x + 280, y, stroke("#2a2f38", 6))
    cv.drawPath(rrect(x, y, 320, 70, 8), fill("#0b0c0f"))
    cv.drawPath(rrect(x + 8, y + 8, 304, 54, 5), fill("#141008"))
    on = (not blink) or (math.sin(t * 2 * math.pi * 1.2) > -0.3)
    if on:
        f = skia.Font(skia.Typeface("DejaVu Sans Mono", skia.FontStyle.Bold()), 34)
        cv.drawString(text, x + 20, y + 47, f, fill("#ffae2a"))
        cv.drawPath(rrect(x + 14, y + 12, 292, 46, 6), fill("#ffae2a", 0.10, blur=6))


def draw_shelter_fg(cv, P, t, rain, glass=True, roof=True, led=None, led_blink=False, led_pos=(230, 820)):
    """Foreground framing: roof edge with its light at the top, glass on the right."""
    if roof:
        cv.drawRect(skia.Rect.MakeLTRB(-1000, -400, 2200, 60), fill(P["metal"]))
        cv.drawRect(skia.Rect.MakeLTRB(-1000, 40, 2200, 64), fill(shade(P["metal"], 1.6)))
        if P["shelter_light"] > 0.05:
            k = P["shelter_light"]
            cv.drawPath(rrect(560, -6, 300, 14, 7), fill("#fff3d8", 0.6 * k))
            cv.drawPath(ellipse(710, 40, 300, 60), fill("#ffe6b8", 0.08 * k, blur=40, blend=ADD))
        if led:
            draw_led(cv, led_pos[0], led_pos[1], led, t, led_blink)
        # drips falling off the roof edge
        if rain > 0.05:
            for i in range(26):
                x = -400 + 1900 * hash01(i, 61)
                per = 0.7 + 0.9 * hash01(i, 62)
                u = ((t + hash01(i, 63) * per) % per) / per
                if u < 0.45:
                    r = 3 + 4 * u / 0.45
                    cv.drawPath(ellipse(x, 64 + r, r * 0.8, r * 1.2), fill("#d6e6ff", 0.75))
                else:
                    v = (u - 0.45) / 0.55
                    yy = 70 + v * v * 2400
                    cv.drawLine(x, yy, x, yy + 40 + 60 * v, stroke("#d6e6ff", 5, a=0.55))
    if glass:
        gx = 1000
        cv.drawRect(skia.Rect.MakeLTRB(gx, -400, 1600, 2600), fill("#a8c4dc", P["glass_a"] * 0.4))
        cv.drawRect(skia.Rect.MakeLTRB(gx - 18, -400, gx, 2600), fill(P["metal"]))
        cv.drawRect(skia.Rect.MakeLTRB(gx, 1180, 1600, 1196), fill(P["metal"]))
        # droplets and runnels on the glass
        for i in range(60):
            x = gx + 20 + 300 * hash01(i, 71)
            y = -100 + 2400 * hash01(i, 72)
            r = 3 + 9 * hash01(i, 73) ** 2
            cv.drawCircle(x, y, r, fill("#dbe8ff", 0.16))
            cv.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.35, fill("#ffffff", 0.35))
        for i in range(6):
            per = 3 + 3 * hash01(i, 74)
            u = ((t + hash01(i, 75) * per) % per) / per
            x = gx + 30 + 260 * hash01(i, 76) + math.sin(u * 9 + i) * 6
            y = -100 + u * 2400
            cv.drawLine(x, y - 200, x, y, stroke("#dbe8ff", 3, a=0.3))
            cv.drawCircle(x, y, 7, fill("#dbe8ff", 0.5))


# ================================================================= BUS
def draw_bus(cv, x, P, t, door=0.0, driver_nod=None, lit=1.0, y_base=None, sc=1.0, dest="14"):
    """Side of bus 14, front at x (facing left), drawn in street-layer coords."""
    yb = (CURB_NEAR - 10) if y_base is None else y_base
    L, Hh = 1500 * sc, 560 * sc
    x0, y0 = x, yb - Hh
    body = rrect(x0, y0, L, Hh - 40 * sc, 40 * sc)
    cv.drawPath(body, fill("#000", shader=lin((0, y0), (0, yb), ["#2b6e8f", "#1e5571", "#123a4f"])))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0 + Hh * 0.68, x0 + L, y0 + Hh * 0.74), fill("#f2c14e"))
    # windows
    wy0, wy1 = y0 + 60 * sc, y0 + 270 * sc
    for i in range(6):
        wx = x0 + 230 * sc + i * 210 * sc
        cv.drawPath(rrect(wx, wy0, 180 * sc, wy1 - wy0, 14 * sc),
                    fill("#000", shader=lin((0, wy0), (0, wy1), ["#ffe7b5", "#c98a4a"]) if lit > 0.5 else None))
        if lit > 0.5 and hash01(i, 3) < 0.6:
            cv.drawCircle(wx + 60 * sc + 60 * hash01(i, 4) * sc, wy1 - 70 * sc, 26 * sc, fill("#2a1a12", 0.8))
            cv.drawPath(rrect(wx + 20 * sc + 60 * hash01(i, 4) * sc, wy1 - 50 * sc, 90 * sc, 60 * sc, 20 * sc),
                        fill("#2a1a12", 0.8))
    # windscreen + driver
    ws = rrect(x0 + 18 * sc, wy0 - 20 * sc, 170 * sc, wy1 - wy0 + 80 * sc, 24 * sc)
    cv.drawPath(ws, fill("#000", shader=lin((0, wy0), (0, wy1), ["#ffe7b5", "#b77a40"])))
    if driver_nod is not None:
        cv.save()
        cv.clipPath(ws, doAntiAlias=True)
        from toon_chars import silhouette_person
        silhouette_person(cv, x0 + 110 * sc, wy0 + 120 * sc, 0.9 * sc, "driver", nod=driver_nod, col="#20140c")
        cv.restore()
    # door (folding)
    dx0 = x0 + 200 * sc
    cv.drawRect(skia.Rect.MakeLTRB(dx0 - 6 * sc, wy0 - 10 * sc, dx0 + 6 * sc, yb - 40 * sc), fill("#0d2633"))
    if door > 0:
        cv.drawRect(skia.Rect.MakeLTRB(x0 + 10 * sc, wy1 + 10 * sc, dx0 - 10 * sc, yb - 40 * sc), fill("#ffdca0", 0.9 * door))
    # route display
    cv.drawPath(rrect(x0 + 40 * sc, y0 + 14 * sc, 380 * sc, 40 * sc, 6 * sc), fill("#0a0a0a"))
    f = skia.Font(skia.Typeface("DejaVu Sans Mono", skia.FontStyle.Bold()), 34 * sc)
    cv.drawString(f"{dest}  CENTRAL", x0 + 52 * sc, y0 + 46 * sc, f, fill("#ffb02e"))
    # wheels
    for wx in (x0 + 300 * sc, x0 + L - 300 * sc):
        cv.drawCircle(wx, yb - 40 * sc, 78 * sc, fill("#0a0a0c"))
        cv.drawCircle(wx, yb - 40 * sc, 40 * sc, fill("#5a6068"))
        a = -t * 400
        for k in range(5):
            ang = math.radians(a + k * 72)
            cv.drawLine(wx, yb - 40 * sc, wx + math.cos(ang) * 36 * sc, yb - 40 * sc + math.sin(ang) * 36 * sc,
                        stroke("#2a2e34", 5 * sc))
    # headlight + glow
    cv.drawPath(ellipse(x0 + 14 * sc, yb - 120 * sc, 16 * sc, 22 * sc), fill("#fff6dc"))
    cv.drawCircle(x0, yb - 120 * sc, 60 * sc, fill("#fff1c9", 0.18, blend=ADD,
                                                   shader=rad((x0, yb - 120 * sc), 60 * sc,
                                                              [(255, 241, 201, 0.7), (255, 241, 201, 0.0)])))
    # wet sheen along the roof
    cv.drawRect(skia.Rect.MakeLTRB(x0 + 40 * sc, y0 + 4 * sc, x0 + L - 40 * sc, y0 + 10 * sc), fill("#ffffff", 0.25))
    # reflection on the road
    cv.drawRect(skia.Rect.MakeLTRB(x0, yb, x0 + L, yb + 80 * sc), fill("#ffe7b5", 0.12, blur=16))


# ================================================================= KIOSK (separate small set)
def draw_kiosk_set(cv, P, t, lady_nod=0.0):
    cv.drawRect(skia.Rect.MakeLTRB(-1000, -1000, 3000, 3000),
                fill("#000", shader=lin((0, 0), (0, H), [P["sky1"], P["bld"], P["near"]], [0, 0.45, 1])))
    _windows(cv, -200, 0, 1300, 900, 7, 4, P, 44, 0.4)
    # kiosk box
    cv.drawPath(rrect(140, 620, 800, 1100, 20), fill("#3b5a3a"))
    cv.drawPath(rrect(120, 560, 840, 90, 20), fill("#2c442c"))
    f = skia.Font(skia.Typeface("DejaVu Sans", skia.FontStyle.Bold()), 60)
    cv.drawString("KIOSK", 440, 625, f, fill("#f2e7c9"))
    win = skia.Rect.MakeLTRB(200, 700, 880, 1180)
    cv.drawRect(win, fill("#000", shader=lin((0, 700), (0, 1180), ["#ffe4ad", "#d8964d"])))
    cv.save()
    cv.clipRect(win)
    # shelves of magazines
    for j in range(3):
        for i in range(9):
            c = ["#c0392b", "#2980b9", "#f1c40f", "#16a085", "#8e44ad"][(i + j) % 5]
            cv.drawRect(skia.Rect.MakeXYWH(220 + i * 72, 740 + j * 130, 56, 100), fill(c, 0.55))
    from toon_chars import silhouette_person
    silhouette_person(cv, 540, 1010, 1.15, "lady", nod=lady_nod, col="#24160e")
    cv.restore()
    cv.drawRect(win, stroke("#223322", 14))
    cv.drawRect(skia.Rect.MakeLTRB(180, 1180, 900, 1220), fill("#24361f"))
    cv.drawRect(skia.Rect.MakeLTRB(100, 1220, 980, 1300), fill("#000", 0.3, blur=20))
    cv.drawRect(win, fill("#ffd8a0", 0.25, blur=60, blend=ADD))
