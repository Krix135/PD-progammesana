"""Part 4 sets: the train station (platform 3) and the close-up inserts.

set "station": a side view across platform 3.  Layers, back to front:
    back   (D_BACK)   sky between the canopies, the far platform and its wall
    tracks (D_TRAIN)  ballast and rails (seen when no train is in)
    train  (D_TRAIN)  the train: lit windows with seats and seat numbers,
                      sliding doors with warning lights, a man in a doorway
    platform (D_PLAT) wet floor, edge, yellow line, pillars, hanging lamps,
                      the "3" sign, the clock, the departure board, people
    front  (D_FRONT)  optional out-of-focus things passing close to the lens
  st: cam, light ('night' | 'morning'), train {x, cars, door, door_k (per
      car-door overrides), warn, speed, lit, dad, people, empty (seat numbers
      left empty), rain}, board [(time, dest, plat, status)], clock (h, m, s),
      near_extra [fn(cv)] in platform coords, front_extra, rain, rain_front,
      dof (back, train, platform, front), lightning, seed.

set "tracks": looking down the line from the end of the platform (one-point
perspective); the train's tail lights shrink into the rain.
  st: light, tz (distance of the train's rear, m; None = no train), maya
      (dict for C.maya_back or None), rain, lightning, cam_shake.

set "insert": a generic close-up: out-of-focus lights behind, things drawn in
front (hands on the umbrella, feet in a puddle), rain.
  st: light, items [fn(cv)], bokeh, rain, rain_front, cam.
"""
import math

import cv2
import numpy as np
import skia

import toon_chars as C
from toon_gfx import (ADD, SCREEN, Layer, W, H, Xf, clamp, ellipse, fill, hash01, lerp, lin, mix, new_surface,
                      poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float, to_bgra_float, wobble)

D_BACK, D_TRAIN, D_PLAT, D_FRONT = 0.45, 0.78, 1.0, 1.4

EDGE = 1440            # platform edge (platform layer y)
TT, TB = 560, 1405     # train roof / bottom of the body (train layer y)
CAR, GAP = 2300, 44    # car length, gangway
WIN_Y0, WIN_Y1, WIN_W = 700, 965, 230
WINS = (60, 630, 890, 1150, 1410, 1980)   # window left edges within a car
DOORS = (330, 1680)                        # door left edges within a car
DOOR_W = 260
PILLARS = (-560, 1640, 3840, 6040)
CEIL = 210             # leading edge of our canopy (platform layer y)

PAL_ST = {
    "night": dict(sky0="#05080f", sky1="#121a2b", cloud="#1a2232", wall="#1e2229", wall2="#262b33",
                  poster=("#7a3a2e", "#2e4f6e", "#6b5a2a"), far_floor="#2a2d33", far_edge="#8d8a80",
                  ceil="#0b0d11", beam="#1a1e25", pillar="#25302f", pillar_hi="#3d4b49",
                  floor0="#26282d", floor1="#16171b", joint="#101114", coping="#8f8b80", yellow="#e0b53a",
                  lamp="#ffd08a", lamp_k=1.0, body="#aab1bb", body_hi="#d6dbe1", body_sh="#6c737d",
                  stripe="#b3262e", band="#14171c", inside="#ffd79a", inside2="#c98b4c", seat="#2c3f66",
                  seat_hi="#40598a", people="#3a2a20", far_win="#0c1018", ballast="#17181b", rail="#8a8f96",
                  amb=(0.74, 0.76, 0.9), key="#ffcf8a", key_k=0.35, fog="#1a2030", refl=1.0, bokeh=0.8),
    "morning": dict(sky0="#6f7d90", sky1="#9eaabb", cloud="#b9c3d0", wall="#59606b", wall2="#646b76",
                    poster=("#a04a3a", "#3b6a90", "#9a8a40"), far_floor="#5b6068", far_edge="#b3b0a6",
                    ceil="#2b3038", beam="#3a404a", pillar="#3d4b4a", pillar_hi="#5e706e",
                    floor0="#5d6168", floor1="#45484e", joint="#383b40", coping="#b9b5aa", yellow="#e8c040",
                    lamp="#eef4ff", lamp_k=0.55, body="#c3c9d1", body_hi="#e9edf1", body_sh="#7f8790",
                    stripe="#b3262e", band="#1b1f25", inside="#eef2f6", inside2="#aeb8c4", seat="#2e4f86",
                    seat_hi="#4a6fae", people="#30343c", far_win="#7d8896", ballast="#3a3b3f", rail="#a8adb3",
                    amb=(0.86, 0.9, 0.98), key="#eef3ff", key_k=0.15, fog="#8e99a8", refl=0.7, bokeh=0.0),
}


def _font(sz, bold=True, mono=False):
    fam = "DejaVu Sans Mono" if mono else "DejaVu Sans"
    return skia.Font(skia.Typeface(fam, skia.FontStyle.Bold() if bold else skia.FontStyle.Normal()), sz)


def _text_c(cv, s, x, y, f, p):
    cv.drawString(s, x - f.measureText(s) / 2, y, f, p)


# ================================================================= back: far platform and sky
def draw_back(cv, P, t, lightning=0.0):
    cv.drawRect(skia.Rect.MakeLTRB(-4000, -3000, 9000, 700),
                fill("#000", shader=lin((0, -200), (0, 700), [P["sky0"], P["sky1"]])))
    for i in range(9):
        x = -1500 + (i * 700 + t * 10 * (1 + hash01(i, 2))) % 6300
        cv.drawPath(ellipse(x, 120 + 200 * hash01(i, 3), 380, 70), fill(P["cloud"], 0.5, blur=40))
    if lightning > 0:
        cv.drawRect(skia.Rect.MakeLTRB(-4000, -3000, 9000, 700), fill("#cfe0ff", 0.7 * lightning, blend=SCREEN))
    # far canopy edge and the wall of the station building behind the far platform
    cv.drawRect(skia.Rect.MakeLTRB(-4000, 470, 9000, 1240), fill(P["wall"]))
    for j in range(14):   # tiles
        y = 520 + j * 52
        cv.drawLine(-4000, y, 9000, y, stroke(P["wall2"], 2, a=0.7))
    for i in range(-6, 22):   # posters in frames
        x = i * 420 + 60
        col = P["poster"][i % 3]
        cv.drawPath(rrect(x, 700, 220, 300, 6), fill("#0c0d10", 0.8))
        cv.drawPath(rrect(x + 10, 710, 200, 280, 4), fill(col))
        cv.drawPath(ellipse(x + 110, 800, 60, 60), fill("#ffffff", 0.25))
        cv.drawRect(skia.Rect.MakeXYWH(x + 30, 900, 160, 18), fill("#ffffff", 0.35))
        cv.drawRect(skia.Rect.MakeXYWH(x + 30, 930, 110, 12), fill("#ffffff", 0.25))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, 400, 9000, 480), fill(P["beam"]))
    for i in range(-8, 30):   # far canopy pillars and lamps
        x = i * 760 + 200
        cv.drawRect(skia.Rect.MakeLTRB(x - 16, 470, x + 16, 1200), fill(P["pillar"]))
        cv.drawRect(skia.Rect.MakeLTRB(x + 300, 480, x + 460, 496), fill(P["lamp"], 0.9))
        cv.drawCircle(x + 380, 500, 120, fill(P["lamp"], 0.25 * P["lamp_k"], blend=ADD,
                                              shader=rad((x + 380, 500), 120, [(*_t(P["lamp"]), 0.8),
                                                                                (*_t(P["lamp"]), 0.0)])))
    # far platform surface and its edge
    cv.drawRect(skia.Rect.MakeLTRB(-4000, 1150, 9000, 1215), fill(P["far_floor"]))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, 1205, 9000, 1218), fill(P["yellow"], 0.8))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, 1215, 9000, 1232), fill(P["far_edge"]))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, 1232, 9000, 1400), fill("#0b0c0e"))


def _t(c):
    from toon_gfx import hex2t
    return hex2t(c)


def draw_tracks(cv, P, t, rain=1.0):
    cv.drawRect(skia.Rect.MakeLTRB(-4000, 1232, 9000, 1600), fill("#000", shader=lin((0, 1232), (0, 1500),
                                                                                      ["#0a0b0d", P["ballast"]])))
    for i in range(-40, 140):   # sleepers
        x = i * 70
        cv.drawRect(skia.Rect.MakeLTRB(x, 1352, x + 46, 1372), fill("#2a2420"))
    for y in (1340, 1390):
        cv.drawRect(skia.Rect.MakeLTRB(-4000, y, 9000, y + 12), fill(P["rail"]))
        cv.drawRect(skia.Rect.MakeLTRB(-4000, y, 9000, y + 3), fill("#ffffff", 0.45 * P["refl"]))
    from toon_world import draw_puddle_ripples
    draw_puddle_ripples(cv, t, rain, -1500, 3500, 1300, 1430, seed=12, n=60, sy=0.2)


# ================================================================= the train
def car_x(tr, k):
    return tr.get("x", 0.0) + k * (CAR + GAP)


def seat_no(car, j):
    return car * 6 + j + 1


def window_x(tr, seat):
    """left edge of the window of a seat number (train layer x)"""
    k, j = divmod(seat - 1, 6)
    return car_x(tr, k) + WINS[j]


def door_x(tr, car, d):
    return car_x(tr, car) + DOORS[d]


def _passenger(cv, x, y, s, col, seed):
    """seated passenger seen through a window: head and shoulders, facing left"""
    cv.drawPath(spline([(x - 52 * s, y + 160 * s), (x - 46 * s, y + 70 * s), (x - 6 * s, y + 40 * s),
                        (x + 40 * s, y + 70 * s), (x + 50 * s, y + 160 * s)]), fill(col))
    cv.drawPath(ellipse(x - 4 * s, y, 30 * s, 36 * s), fill(col))
    if hash01(seed, 4) < 0.4:   # a hat or a hood
        cv.drawPath(ellipse(x - 2 * s, y - 22 * s, 34 * s, 20 * s), fill(shade(col, 0.8)))


def _window(cv, P, x0, t, seat, tr):
    y0, y1 = WIN_Y0, WIN_Y1
    win = rrect(x0, y0, WIN_W, y1 - y0, 22)
    lit = tr.get("lit", 1.0)
    cv.save()
    cv.clipPath(win, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x0 + WIN_W, y1),
                fill("#000", shader=lin((0, y0), (0, y1), [mix(P["far_win"], P["inside"], 0.5 * lit),
                                                           mix(P["far_win"], P["inside2"], lit)])))
    # the windows on the far side of the carriage
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 40, y0 + 40, x0 + WIN_W + 40, y0 + 150), fill(P["far_win"], 0.85))
    cv.drawRect(skia.Rect.MakeLTRB(x0 - 40, y0 + 12, x0 + WIN_W + 40, y0 + 22), fill("#ffffff", 0.6 * lit))
    empty = seat in tr.get("empty", ())
    occupied = (not empty) and hash01(seat, tr.get("people_seed", 3)) < tr.get("people", 0.5)
    # the seat: a high back in profile, facing the way the train goes (left)
    sx = x0 + 150
    cv.drawPath(rrect(sx, y1 - 190, 44, 230, 18), fill(P["seat"]))
    cv.drawPath(rrect(sx + 4, y1 - 186, 14, 220, 8), fill(P["seat_hi"], 0.8))
    cv.drawPath(rrect(sx - 6, y1 - 200, 50, 44, 10), fill("#e9e4d8", 0.9))   # headrest cover
    cv.drawPath(rrect(sx - 150, y1 - 30, 190, 40, 12), fill(P["seat"]))
    if occupied:
        _passenger(cv, sx - 50, y1 - 150, 1.0, mix(P["people"], P["inside2"], 0.2), seat)
    # rain running down the glass, then a sheen
    if tr.get("rain", 0.0) > 0.05:
        for i in range(7):
            dx = x0 + WIN_W * hash01(seat, i, 1)
            v = (t * (60 + 90 * hash01(seat, i, 2)) + 300 * hash01(seat, i, 3)) % (y1 - y0 + 80)
            cv.drawLine(dx, y0 + v - 60, dx + 2, y0 + v, stroke("#ffffff", 2.2, a=0.35))
            cv.drawCircle(dx + 2, y0 + v, 3.2, fill("#ffffff", 0.45))
    cv.drawPath(poly([(x0, y0), (x0 + 90, y0), (x0 + 10, y1), (x0 - 80, y1)]), fill("#ffffff", 0.08))
    cv.restore()
    cv.drawPath(win, stroke("#0b0c0f", 6))
    # seat number decal above the window
    f = _font(34)
    lab = str(seat)
    w = f.measureText(lab) + 26
    lx, ly = x0 + WIN_W - w - 8, y0 - 56
    cv.drawPath(rrect(lx, ly, w, 44, 8), fill("#f4f1e8"))
    cv.drawString(lab, lx + 13, ly + 35, f, fill("#1d2430"))


def _door(cv, P, x0, t, k, warn, tr, dad=None):
    """double sliding door at x0 (train layer), opening k 0..1"""
    y0, y1 = TT + 70, TB - 14
    frame = rrect(x0, y0, DOOR_W, y1 - y0, 14)
    cv.drawPath(frame, fill("#0d0f12"))
    lit = tr.get("lit", 1.0)
    if k > 0.01:   # inside the vestibule
        cv.save()
        cv.clipPath(frame, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x0 + DOOR_W, y1),
                    fill("#000", shader=lin((0, y0), (0, y1), [mix("#222", P["inside"], lit),
                                                               mix("#111", P["inside2"], lit)])))
        cv.drawRect(skia.Rect.MakeLTRB(x0, y1 - 80, x0 + DOOR_W, y1), fill("#3a3530", 0.9))
        if not dad:
            cv.drawRect(skia.Rect.MakeLTRB(x0 + DOOR_W / 2 - 7, y0, x0 + DOOR_W / 2 + 7, y1 - 80), fill("#e0b53a"))
        if dad:
            dad_silhouette(cv, x0 + DOOR_W / 2 + dad.get("dx", 0), y1 - 70, dad.get("s", 1.0), t,
                           dad.get("wave", 0.0), lit)
        cv.restore()
    half = DOOR_W / 2
    off = k * (half - 8)
    cv.save()
    cv.clipPath(rrect(x0 - 4, y0 - 4, DOOR_W + 8, y1 - y0 + 8, 14), doAntiAlias=True)
    for sd in (-1, 1):
        lx = x0 + (0 if sd < 0 else half) + sd * off
        leaf = skia.Rect.MakeLTRB(lx + 3, y0 + 3, lx + half - 3, y1)
        cv.drawRect(leaf, fill("#000", shader=lin((0, y0), (0, y1), [P["body_hi"], P["body"], P["body_sh"]],
                                                  [0, 0.5, 1])))
        gw = rrect(lx + 22, y0 + 60, half - 44, 330, 14)
        cv.drawPath(gw, fill("#000", shader=lin((0, y0 + 60), (0, y0 + 390), [mix(P["far_win"], P["inside"], lit),
                                                                             mix(P["far_win"], P["inside2"], lit)])))
        cv.drawPath(gw, stroke("#0b0c0f", 4))
        edge_x = lx + half - 3 if sd < 0 else lx + 3
        cv.drawLine(edge_x, y0 + 4, edge_x, y1, stroke("#0b0c0f", 7))
        cv.drawRect(skia.Rect.MakeLTRB(lx + 3, 1000, lx + half - 3, 1046), fill(P["stripe"]))
    cv.restore()
    cv.drawPath(frame, stroke("#0b0c0f", 5))
    # warning light above the door: blinks orange while the doors close
    on = warn and math.sin(t * 2 * math.pi * 2.4) > -0.2
    cv.drawPath(rrect(x0 + DOOR_W / 2 - 46, y0 - 46, 92, 26, 8), fill("#2a1a0a"))
    if on:
        cv.drawPath(rrect(x0 + DOOR_W / 2 - 42, y0 - 43, 84, 20, 6), fill("#ff9a1f"))
        cv.drawCircle(x0 + DOOR_W / 2, y0 - 33, 130, fill("#ff9a1f", 0.45, blend=ADD,
                                                          shader=rad((x0 + DOOR_W / 2, y0 - 33), 130,
                                                                     [(255, 154, 31, 0.8), (255, 154, 31, 0.0)])))
    # door button
    cv.drawCircle(x0 + half - 30 + (-off), 1110, 13, fill("#2a2f36"))
    cv.drawCircle(x0 + half - 30 + (-off), 1110, 9, fill("#7ad06a" if k > 0.5 else "#e0b53a"))


def dad_silhouette(cv, x, feet, s, t, wave=0.0, lit=1.0):
    """Her dad: a man in a long coat and a brimmed hat, backlit in the doorway,
    a small suitcase in one hand; wave 0..1 raises the other."""
    col = "#120e0d"
    hh = 560 * s
    body = spline([(-58 * s, 0), (-66 * s, -hh * 0.42), (-74 * s, -hh * 0.66), (-50 * s, -hh * 0.76),
                   (-16 * s, -hh * 0.8), (16 * s, -hh * 0.8), (50 * s, -hh * 0.76), (74 * s, -hh * 0.66),
                   (66 * s, -hh * 0.42), (58 * s, 0)], tension=0.35)
    with Xf(cv, x, feet):
        # rim light first (a warm halo round the edge), then the dark figure on top
        for pth in (body, ellipse(0, -hh * 0.88, 30 * s, 37 * s)):
            cv.drawPath(pth, stroke("#ffd9a0", 9 * s, a=0.45 * lit, blur=5 * s))
        cv.drawPath(body, fill(col))
        cv.drawLine(-6 * s, -hh * 0.74, -6 * s, -hh * 0.1, stroke("#2a2220", 3 * s))     # coat opening
        cv.drawPath(rrect(-14 * s, -hh * 0.83, 28 * s, 30 * s, 8 * s), fill(col))        # neck
        cv.drawPath(ellipse(0, -hh * 0.88, 30 * s, 37 * s), fill(col))                   # head
        cv.drawPath(ellipse(0, -hh * 0.935, 62 * s, 10 * s), fill(col))                  # hat brim
        cv.drawPath(rrect(-32 * s, -hh * 1.02, 64 * s, 50 * s, 14 * s), fill(col))       # crown
        cv.drawPath(ellipse(0, -hh * 0.935, 62 * s, 10 * s), stroke("#ffd9a0", 3 * s, a=0.35 * lit, blur=2 * s))
        # suitcase in his left hand (screen right)
        cv.drawLine(62 * s, -hh * 0.62, 78 * s, -hh * 0.2, stroke(col, 26 * s))
        cv.drawPath(rrect(52 * s, -hh * 0.2, 96 * s, 120 * s, 10 * s), fill("#1c1512"))
        cv.drawPath(rrect(84 * s, -hh * 0.2 - 16 * s, 32 * s, 18 * s, 6 * s), stroke("#1c1512", 5 * s))
        # his right arm: down, or raised in a wave
        sh = (-60 * s, -hh * 0.7)
        if wave > 0.01:
            wv = math.sin(t * 6.5) * 0.25 * wave
            el = (sh[0] - 70 * s * wave - 20 * s, sh[1] + 60 * s * (1 - wave) - 30 * s * wave)
            a = math.radians(-90 - 25 * (1 - wave) + 25 * wv * 2)
            hd = (el[0] + 95 * s * math.cos(a), el[1] + 95 * s * math.sin(a))
        else:
            el = (sh[0] - 14 * s, sh[1] + 110 * s)
            hd = (el[0] + 4 * s, el[1] + 110 * s)
        arm = skia.Path()
        arm.moveTo(*sh)
        arm.lineTo(*el)
        arm.lineTo(*hd)
        cv.drawPath(arm, stroke("#ffd9a0", 34 * s, a=0.3 * lit, blur=4 * s))
        cv.drawPath(arm, stroke(col, 28 * s))
        cv.drawPath(ellipse(hd[0], hd[1], 17 * s, 22 * s), fill(col))
        if wave > 0.01:   # fingers spread
            for i in range(4):
                fa = math.radians(-120 + i * 22)
                cv.drawLine(hd[0], hd[1], hd[0] + 30 * s * math.cos(fa), hd[1] + 30 * s * math.sin(fa),
                            stroke(col, 7 * s))


def draw_train(cv, P, t, tr):
    n = tr.get("cars", 4)
    k_door = tr.get("door", 0.0)
    warn = tr.get("warn", False)
    for k in range(n):
        x0 = car_x(tr, k)
        if x0 > 9000 or x0 + CAR < -4000:
            continue
        # undercarriage (mostly hidden by the platform)
        cv.drawRect(skia.Rect.MakeLTRB(x0 + 40, TB - 30, x0 + CAR - 40, TB + 120), fill("#0c0d10"))
        for wx in (x0 + 260, x0 + 470, x0 + CAR - 470, x0 + CAR - 260):
            cv.drawCircle(wx, TB + 80, 70, fill("#17191d"))
        front, rear = k == 0, k == n - 1
        body = skia.Path()
        r = 46
        nose = 260 if front else 0
        body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 + (40 if front else 0), TT, x0 + CAR, TB), r, r))
        cv.drawPath(body, fill("#000", shader=lin((0, TT), (0, TB), [P["body_hi"], P["body"], P["body"],
                                                                   P["body_sh"]], [0, 0.12, 0.7, 1])))
        if front:   # rounded cab nose
            cab = spline([(x0 + 300, TT), (x0 + 120, TT + 30), (x0 - 10, TT + 260), (x0 - 30, TB - 120),
                          (x0 + 10, TB), (x0 + 300, TB)], closed=True, tension=0.45)
            cv.drawPath(cab, fill("#000", shader=lin((0, TT), (0, TB), [P["body_hi"], P["body"], P["body_sh"]])))
            cv.drawPath(spline([(x0 + 200, TT + 60), (x0 + 60, TT + 120), (x0 + 6, TT + 330), (x0 + 200, TT + 380)],
                               closed=True), fill(P["band"]))
            cv.drawPath(ellipse(x0 + 20, TB - 170, 22, 16), fill("#fff6dc"))
        cv.save()
        cv.clipPath(body, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeLTRB(x0, TT, x0 + CAR, TT + 34), fill(P["body_sh"], 0.7))
        cv.drawRect(skia.Rect.MakeLTRB(x0, WIN_Y0 - 30, x0 + CAR, WIN_Y1 + 26), fill(P["band"]))
        cv.drawRect(skia.Rect.MakeLTRB(x0, 1000, x0 + CAR, 1046), fill(P["stripe"]))
        cv.drawRect(skia.Rect.MakeLTRB(x0, 1060, x0 + CAR, 1068), fill(P["stripe"], 0.8))
        cv.drawRect(skia.Rect.MakeLTRB(x0, TT + 6, x0 + CAR, TT + 12), fill("#ffffff", 0.35))
        cv.restore()
        for j, wx in enumerate(WINS):
            if front and j == 0:
                continue
            _window(cv, P, x0 + wx, t, seat_no(k, j), tr)
        for d, dx in enumerate(DOORS):
            dk = tr.get("door_k", {}).get((k, d), k_door)
            dad = tr.get("dad") if tr.get("dad", {}).get("at") == (k, d) else None
            _door(cv, P, x0 + dx, t, dk, warn, tr, dad)
        f = _font(40)
        cv.drawString("CITY RAIL", x0 + 1250, 1150, f, fill(P["body_sh"]))
        # destination display by the first door
        cv.drawPath(rrect(x0 + 1150, TT + 22, 300, 42, 6), fill("#0a0a0a"))
        cv.drawString(tr.get("dest", "07:40 RIVERTON"), x0 + 1163, TT + 53, _font(26, mono=True), fill("#ffb02e"))
        if rear:   # tail lights
            for yy in (TB - 190, TB - 140):
                cv.drawPath(rrect(x0 + CAR - 26, yy, 22, 30, 6), fill("#ff2a2a"))
                cv.drawCircle(x0 + CAR - 10, yy + 15, 70, fill("#ff2a2a", 0.4, blend=ADD,
                                                               shader=rad((x0 + CAR - 10, yy + 15), 70,
                                                                          [(255, 42, 42, 0.8), (255, 42, 42, 0)])))
        if k < n - 1:   # gangway bellows
            gx = x0 + CAR
            cv.drawRect(skia.Rect.MakeLTRB(gx, TT + 60, gx + GAP, TB - 20), fill("#111316"))
            for i in range(5):
                cv.drawLine(gx + 4 + i * 9, TT + 60, gx + 4 + i * 9, TB - 20, stroke("#25282d", 3))
        # wet sheen streaks running down the side
        if tr.get("rain", 0.0) > 0.05:
            for i in range(30):
                sx = x0 + CAR * hash01(k, i, 7)
                sy = TT + 40 + 500 * hash01(k, i, 8)
                cv.drawLine(sx, sy, sx, sy + 60 + 80 * hash01(k, i, 9), stroke("#ffffff", 2, a=0.12))


def train_glow(cv, P, t, tr):
    """light from the windows spilling out, drawn additively"""
    n = tr.get("cars", 4)
    lit = tr.get("lit", 1.0)
    if lit < 0.05:
        return
    for k in range(n):
        x0 = car_x(tr, k)
        for wx in WINS:
            cx = x0 + wx + WIN_W / 2
            cv.drawCircle(cx, (WIN_Y0 + WIN_Y1) / 2, 230, fill(P["inside"], 0.16 * lit, blend=ADD,
                                                              shader=rad((cx, (WIN_Y0 + WIN_Y1) / 2), 230,
                                                                         [(*_t(P["inside"]), 0.7),
                                                                          (*_t(P["inside"]), 0.0)])))


def train_reflection(cv, P, t, tr):
    """the lit windows mirrored in the wet platform (drawn in train coords, below the edge)"""
    n = tr.get("cars", 4)
    lit = tr.get("lit", 1.0) * P["refl"]
    for k in range(n):
        x0 = car_x(tr, k)
        for wx in WINS:
            cv.drawRect(skia.Rect.MakeLTRB(x0 + wx + 30, EDGE + 60, x0 + wx + WIN_W - 30, EDGE + 330),
                        fill(P["inside"], 0.16 * lit, blur=22))
        for dx in DOORS:
            dk = tr.get("door", 0.0)
            if dk > 0.05:
                cv.drawRect(skia.Rect.MakeLTRB(x0 + dx + 30, EDGE + 50, x0 + dx + DOOR_W - 30, EDGE + 420),
                            fill(P["inside"], 0.2 * lit * dk, blur=26))


# ================================================================= platform furniture
def draw_clock(cv, x, y, r, hms, P=None, face="#f4f1e8"):
    """Station clock: white face, bold ticks, black hands, red second hand."""
    h, m, s = hms
    cv.drawCircle(x, y + r * 0.08, r * 1.08, fill("#000", 0.5, blur=r * 0.12))
    cv.drawCircle(x, y, r * 1.08, fill("#1a1d22"))
    cv.drawCircle(x, y, r * 1.02, fill("#4a4f57"))
    cv.drawCircle(x, y, r, fill(face, shader=rad((x - r * 0.3, y - r * 0.3), r * 1.6, [face, shade(face, 0.82)])))
    for i in range(60):
        a = math.radians(i * 6 - 90)
        big = i % 5 == 0
        r0 = r * (0.78 if big else 0.88)
        cv.drawLine(x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r * 0.94,
                    y + math.sin(a) * r * 0.94, stroke("#15171b", r * (0.06 if big else 0.018), cap="butt"))
    f = _font(r * 0.13)
    _text_c(cv, "CITY RAIL", x, y - r * 0.32, f, fill("#15171b", 0.8))

    def hand(ang, L, w, col, tail=0.0):
        a = math.radians(ang - 90)
        cv.drawLine(x - math.cos(a) * tail, y - math.sin(a) * tail, x + math.cos(a) * L, y + math.sin(a) * L,
                    stroke(col, w, cap="butt"))
    hand((h % 12 + m / 60) * 30, r * 0.52, r * 0.085, "#15171b", r * 0.12)
    hand((m + s / 60) * 6, r * 0.8, r * 0.06, "#15171b", r * 0.14)
    sa = math.radians(s * 6 - 90)
    hand(s * 6, r * 0.62, r * 0.022, "#c8231f", r * 0.22)
    cv.drawCircle(x + math.cos(sa) * r * 0.62, y + math.sin(sa) * r * 0.62, r * 0.07, fill("#c8231f"))
    cv.drawCircle(x, y, r * 0.05, fill("#c8231f"))
    cv.drawPath(ellipse(x - r * 0.35, y - r * 0.45, r * 0.5, r * 0.25), fill("#ffffff", 0.18, blur=r * 0.05))


def draw_board(cv, x, y, rows, t, P, w=760):
    """Departure board hanging from the canopy: amber dot-matrix rows."""
    h = 90 + 70 * len(rows)
    for rx in (x + 80, x + w - 80):
        cv.drawLine(rx, CEIL - 400, rx, y, stroke("#1a1d22", 8))
    cv.drawPath(rrect(x, y, w, h, 12), fill("#0c0d10"))
    cv.drawPath(rrect(x + 10, y + 10, w - 20, h - 20, 8), fill("#120e06"))
    f, fs = _font(40, mono=True), _font(26, mono=True)
    cv.drawString("DEPARTURES", x + 30, y + 56, fs, fill("#ffb02e", 0.7))
    for i, row in enumerate(rows):
        tm, dest, plat, status = row
        yy = y + 120 + i * 70
        col = "#ffb02e"
        cv.drawString(tm, x + 30, yy, f, fill(col))
        cv.drawString(dest, x + 190, yy, f, fill(col))
        cv.drawString(plat, x + w - 250, yy, f, fill(col))
        blink = status in ("CLOSING", "DEPARTED") and math.sin(t * 2 * math.pi * 1.4) < -0.1
        if status and not blink:
            cv.drawString(status, x + w - 200, yy, fs, fill("#ff6a3a" if status == "CLOSING" else col))
    cv.drawPath(rrect(x + 16, y + 16, w - 32, h - 32, 8), fill("#ffb02e", 0.05, blur=10))


def draw_sign3(cv, x, y, sz=200):
    """Hanging platform sign: a big white 3 on blue."""
    cv.drawLine(x + sz * 0.2, CEIL - 400, x + sz * 0.2, y, stroke("#1a1d22", 7))
    cv.drawLine(x + sz * 0.8, CEIL - 400, x + sz * 0.8, y, stroke("#1a1d22", 7))
    cv.drawPath(rrect(x, y, sz, sz, sz * 0.08), fill("#1d4f9a"))
    cv.drawPath(rrect(x + sz * 0.04, y + sz * 0.04, sz * 0.92, sz * 0.92, sz * 0.06), stroke("#ffffff", sz * 0.025))
    _text_c(cv, "3", x + sz / 2, y + sz * 0.8, _font(sz * 0.72), fill("#ffffff"))


def _lamp(cv, P, x, t):
    y = CEIL + 70
    cv.drawLine(x - 150, CEIL - 20, x - 150, y, stroke("#1a1d22", 4))
    cv.drawLine(x + 150, CEIL - 20, x + 150, y, stroke("#1a1d22", 4))
    cv.drawPath(rrect(x - 190, y, 380, 34, 10), fill("#1a1d22"))
    fl = 1.0 + 0.05 * math.sin(t * 31 + x) * math.sin(t * 7 + x)
    cv.drawPath(rrect(x - 176, y + 20, 352, 16, 8), fill(mix(P["lamp"], "#ffffff", 0.5)))
    k = P["lamp_k"] * fl
    cv.drawPath(poly([(x - 180, y + 30), (x + 180, y + 30), (x + 520, EDGE + 300), (x - 520, EDGE + 300)]),
                fill(P["lamp"], 0.06 * k, blur=30, blend=ADD))
    cv.drawCircle(x, y + 30, 260, fill(P["lamp"], 0.35 * k, blend=ADD,
                                       shader=rad((x, y + 30), 260, [(*_t(P["lamp"]), 0.8), (*_t(P["lamp"]), 0.0)])))


def draw_ceiling(cv, P, t, rain=1.0):
    cv.drawRect(skia.Rect.MakeLTRB(-4000, -3000, 9000, CEIL), fill(P["ceil"]))
    for i in range(-20, 60):   # roof trusses seen from below
        x = i * 220
        cv.drawLine(x, CEIL - 300, x + 120, CEIL, stroke(P["beam"], 10))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, CEIL - 46, 9000, CEIL), fill(P["beam"]))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, CEIL - 6, 9000, CEIL), fill("#ffffff", 0.08))
    if rain > 0.05:   # drips falling off the canopy edge
        for i in range(80):
            x = -1500 + 5000 * hash01(i, 31)
            per = 0.7 + 0.8 * hash01(i, 32)
            v = ((t + per * hash01(i, 33)) % per) / per
            y = CEIL + v * v * 1300
            cv.drawLine(x, y - 26, x, y, stroke("#dbe8ff", 2.4, a=0.5 * rain * (1 - v)))


def draw_pillar(cv, P, x):
    base = 1640
    cv.drawRect(skia.Rect.MakeLTRB(x - 40, CEIL - 60, x + 40, base),
                fill("#000", shader=lin((x - 40, 0), (x + 40, 0), [P["pillar_hi"], P["pillar"], shade(P["pillar"], 0.7)])))
    cv.drawRect(skia.Rect.MakeLTRB(x - 54, CEIL - 60, x + 54, CEIL - 20), fill(P["pillar"]))
    cv.drawRect(skia.Rect.MakeLTRB(x - 56, base - 40, x + 56, base), fill(shade(P["pillar"], 0.8)))
    cv.drawPath(ellipse(x, base + 6, 90, 14), fill("#000", 0.4, blur=8))


def draw_floor(cv, P, t, rain=1.0):
    cv.drawRect(skia.Rect.MakeLTRB(-4000, EDGE, 9000, 2800), fill("#000", shader=lin((0, EDGE), (0, 2100),
                                                                                     [P["floor1"], P["floor0"]])))
    for j in range(9):
        y = EDGE + 130 + j * j * 22
        cv.drawLine(-4000, y, 9000, y, stroke(P["joint"], 3, a=0.6))
    for i in range(-30, 60):
        x = i * 170
        cv.drawLine(x, EDGE + 130, (x - 540) * 1.7 + 540, 2800, stroke(P["joint"], 3, a=0.45))
    # edge: coping stone, white line, tactile strip, yellow line
    cv.drawRect(skia.Rect.MakeLTRB(-4000, EDGE - 4, 9000, EDGE + 26), fill(P["coping"]))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, EDGE - 4, 9000, EDGE + 2), fill("#ffffff", 0.5))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, EDGE + 26, 9000, EDGE + 34), fill("#000", 0.35))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, EDGE + 40, 9000, EDGE + 92), fill(P["yellow"], 0.85))
    for i in range(-200, 450):
        cv.drawCircle(i * 20 + 10, EDGE + 52, 4, fill(shade(P["yellow"], 0.75)))
        cv.drawCircle(i * 20, EDGE + 72, 4, fill(shade(P["yellow"], 0.75)))
    cv.drawRect(skia.Rect.MakeLTRB(-4000, EDGE + 104, 9000, EDGE + 114), fill("#f4f1e8", 0.8))


def torn_ticket(cv, x, y, sc=1.0, rot=14, alpha=1.0):
    """Half of a torn train ticket lying on the wet platform: SEAT 14, FRI 07:40 (a clue)."""
    with Layer(cv, alpha=alpha):
        with Xf(cv, x, y, rot=rot, s=sc):
            w, h = 150, 70
            edge = [(w / 2, -h / 2)]
            for i in range(9):   # the torn edge
                edge.append((w / 2 + (8 if i % 2 else -6) * hash01(i, 5), -h / 2 + (i + 1) * h / 9))
            pts = [(-w / 2, -h / 2)] + edge + [(-w / 2, h / 2)]
            cv.drawPath(poly([(px + 4, py + 6) for px, py in pts]), fill("#000", 0.45, blur=5))
            body = poly(pts)
            cv.drawPath(body, fill("#e9dfc6"))
            cv.save()
            cv.clipPath(body, doAntiAlias=True)
            cv.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2 + 10, -h / 2 + 14), fill("#b3262e"))
            cv.drawPath(ellipse(10, 6, 40, 20), fill("#b9ad90", 0.5, blur=6))   # wet
            cv.restore()
            cv.drawString("FRI 07:40", -w / 2 + 8, -h / 2 + 36, _font(17), fill("#b3262e"))
            cv.drawString("SEAT 14", -w / 2 + 8, -h / 2 + 60, _font(19), fill("#2b2b2e"))


# ================================================================= renderers
def render_station(R, st, t):
    from toon import blur_rgba, dof, lit, over_premul
    import engine as E
    P = dict(PAL_ST[st.get("light", "night")])
    P.update(st.get("pal_over", {}))
    cam = st["cam"]
    rain = st.get("rain", 1.0)
    d_back, d_train, d_plat, d_front = st.get("dof", (6.0, 2.0, 0.0, 14.0))
    tr = st.get("train")
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, D_BACK):
        with lit(cv, P["amb"]):
            draw_back(cv, P, t, st.get("lightning", 0.0))
    with cam.layer(cv, D_TRAIN):
        with lit(cv, P["amb"]):
            draw_tracks(cv, P, t, rain)
    bg = dof(to_bgr_float(s), d_back, bokeh=P["bokeh"])   # (a bright morning sky must not bloom into bokeh)
    if tr:
        s2 = new_surface()
        cv = s2.getCanvas()
        cv.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(cv, D_TRAIN):
            with lit(cv, P["amb"]):
                draw_train(cv, P, t, tr)
            train_glow(cv, P, t, tr)
        lay = to_bgra_float(s2)
        sp = abs(tr.get("speed", 0.0)) * cam.zoom ** cam.q(D_TRAIN)
        if sp > 2:   # motion blur along the track
            k = int(min(sp, 400)) | 1
            lay = cv2.blur(lay, (k, 1))
        lay = blur_rgba(lay, d_train)
        bg = over_premul(bg, lay)
    # rain falling over the tracks (our canopy keeps the platform dry)
    if rain > 0.02:
        al = R.rain(st.get("seed", 1)).alpha(t, rain)
        if al is not None:
            if d_back > 4:
                al = cv2.GaussianBlur(al, (0, 0), 2.5)
            bg = E.shade_rain(bg, al, rain)
    # the platform
    s3 = new_surface()
    cv = s3.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, D_PLAT):
        with lit(cv, P["amb"], P["key"], P["key_k"], cam.to_screen(D_PLAT, *st.get("key_at", (540, 300))),
                 1500 * cam.zoom):
            draw_floor(cv, P, t, rain)
            from toon_world import draw_puddle_ripples
            draw_puddle_ripples(cv, t, 0.25 * rain, -1500, 3500, EDGE + 120, 2200, seed=14, n=30, sy=0.2)
            for x in st.get("pillars", PILLARS):
                draw_pillar(cv, P, x)
            for item in st.get("under_extra", []):
                item(cv)
            draw_ceiling(cv, P, t, rain)
            for x in st.get("lamps", (-900, 140, 1180, 2220, 3260)):
                _lamp(cv, P, x, t)
            sg = st.get("sign3", (200, 330))
            if sg:
                draw_sign3(cv, *sg)
            ck = st.get("clock_at", (840, 420))
            if ck:
                cv.drawLine(ck[0], CEIL - 30, ck[0], ck[1] - 80, stroke("#1a1d22", 10))
                draw_clock(cv, ck[0], ck[1], 72, st.get("clock", (7, 38, 0)), P)
            bd = st.get("board_at", (-1100, 330))
            if bd and st.get("board"):
                draw_board(cv, bd[0], bd[1], st["board"], t, P)
            for item in st.get("near_extra", []):
                item(cv)
    if tr:   # the train's lit windows in the wet floor
        with cam.layer(cv, D_TRAIN):
            cv.save()
            cv.resetMatrix()
            cv.clipRect(skia.Rect.MakeLTRB(0, cam.to_screen(D_PLAT, 0, EDGE + 34)[1], W, H))
            cv.setMatrix(cam.matrix(D_TRAIN))
            train_reflection(cv, P, t, tr)
            cv.restore()
    lay = blur_rgba(to_bgra_float(s3), d_plat)
    img = over_premul(bg, lay)
    fe = st.get("front_extra")
    if fe:
        s4 = new_surface()
        cv = s4.getCanvas()
        cv.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(cv, D_FRONT):
            with lit(cv, P["amb"]):
                for item in fe:
                    item(cv)
        img = over_premul(img, blur_rgba(to_bgra_float(s4), d_front))
    rf = st.get("rain_front", 0.0)
    if rf > 0.02:
        al = R.rain(st.get("seed", 1) + 50).alpha(t, rf)
        if al is not None:
            img = E.shade_rain(img, al * 0.8, rf)
    return img


def project(X, Y, Z, cam):
    """one-point perspective for the 'tracks' view (metres -> pixels)"""
    cx, cy, f, camx, camy = cam
    z = max(Z, 0.05)
    return cx + (X - camx) * f / z, cy + (camy - Y) * f / z


def render_tracks(R, st, t):
    """Down the line from the end of platform 3: rails to the horizon, lamps
    receding, and the train's rear lights shrinking into the rain."""
    from toon import dof, lit
    import engine as E
    P = dict(PAL_ST[st.get("light", "night")])
    sh = st.get("cam_shake", 0.0)
    pc = (540 + sh * math.sin(t * 41), 760 + sh * math.sin(t * 37), st.get("f", 760), 2.1, 2.7)
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    pr = lambda X, Y, Z: project(X, Y, Z, pc)  # noqa: E731
    with lit(cv, P["amb"]):
        cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, pc[1] + 30), fill("#000", shader=lin((0, 0), (0, pc[1] + 30),
                                                                                    [P["sky0"], P["sky1"]])))
        for i in range(6):
            cv.drawPath(ellipse(W * hash01(i, 41) + 30 * math.sin(t * 0.2 + i), 200 + 400 * hash01(i, 42),
                                300, 60), fill(P["cloud"], 0.4, blur=40))
        if st.get("lightning", 0.0) > 0:
            cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, pc[1] + 30), fill("#cfe0ff", 0.7 * st["lightning"], blend=SCREEN))
        # distant city lights at the horizon
        for i in range(40):
            x = W * hash01(i, 43)
            cv.drawCircle(x, pc[1] - 6 - 30 * hash01(i, 44), 3 + 3 * hash01(i, 45),
                          fill("#ffd08a" if i % 3 else "#cfe0ff", 0.6, blur=2))
        # ground: ballast between the rails and beyond, fading into the rain at the horizon
        cv.drawRect(skia.Rect.MakeLTRB(0, pc[1], W, H), fill("#000", shader=lin((0, pc[1]), (0, H),
                                                                                [P["fog"], P["ballast"]], [0, 0.3])))
        far = 400.0
        for i in range(900):   # stones
            X, Z = lerp(-6.0, 1.5, hash01(i, 46)), 1.5 * (far / 1.5) ** (hash01(i, 47) ** 1.6)
            q = pr(X, 0.0, Z)
            if q[1] < H + 10:
                cv.drawCircle(q[0], q[1], max(0.4, 4.5 / Z * 3), fill("#55504a" if i % 3 else "#25221f", 0.6))
        for z in np.geomspace(1.6, far, 140):   # sleepers
            a0, b0 = pr(-1.25, 0, z), pr(1.25, 0, z)
            a1 = pr(-1.25, 0, z + 0.25)
            th = max(0.6, a0[1] - a1[1])
            cv.drawRect(skia.Rect.MakeLTRB(a0[0], a0[1] - th, b0[0], a0[1]),
                        fill(mix("#4a4642", P["fog"], clamp(z / 120)), 0.95))

        def rail(X):
            pts_l = [pr(X - 0.035, 0.16, z) for z in (1.4, far)]
            pts_r = [pr(X + 0.035, 0.16, z) for z in (1.4, far)]
            cv.drawPath(poly([pts_l[0], pts_l[1], pts_r[1], pts_r[0]]), fill("#3d4046"))
            top = [pr(X, 0.17, z) for z in (1.4, far)]
            cv.drawLine(*top[0], *top[1], stroke(mix("#9aa1aa", "#ffffff", 0.3), 2.2, a=0.55 * P["refl"]))
        for X in (-0.72, 0.72, -5.0, -3.56):
            rail(X)
        # our platform on the right: edge face, surface with joints, yellow line
        e0, e1 = pr(1.55, 1.0, 1.2), pr(1.55, 1.0, far)
        f0, f1 = pr(1.55, 0.0, 1.2), pr(1.55, 0.0, far)
        cv.drawPath(poly([e0, e1, f1, f0]), fill("#0d0e10"))
        cv.drawPath(poly([e0, e1, (W + 400, e1[1]), (W + 400, H + 200)]),
                    fill("#000", shader=lin((0, e1[1]), (0, H), [P["fog"], P["floor0"]], [0, 0.35])))
        for z in np.geomspace(1.5, 80, 26):
            a0, b0 = pr(1.9, 1.0, z), pr(7.0, 1.0, z)
            cv.drawLine(*a0, *b0, stroke(P["joint"], max(0.5, 6 / z * 2), a=0.6))
        y0, y1 = pr(1.95, 1.0, 1.2), pr(1.95, 1.0, far)
        y2, y3 = pr(2.05, 1.0, 1.2), pr(2.05, 1.0, far)
        cv.drawPath(poly([y0, y1, y3, y2]), fill(P["yellow"], 0.75))
        cv.drawLine(*e0, *e1, stroke(P["coping"], 3))
        # the canopy over our platform, then its pillars and hanging lamps
        c0, c1 = pr(1.3, 4.7, 1.0), pr(1.3, 4.7, far)
        cv.drawPath(poly([c0, c1, (W + 400, c1[1] - 2), (W + 400, -400)]), fill(P["ceil"]))
        for z in (4.0, 10.0, 16.0, 22.0, 28.0, 34.0, 46.0, 58.0, 70.0):
            a0, b0 = pr(3.4, 1.0, z), pr(3.4, 4.7, z)
            cv.drawLine(a0[0], a0[1], b0[0], b0[1], stroke(mix(P["pillar"], P["fog"], clamp(z / 80)),
                                                           max(1.0, 0.25 * pc[2] / z)))
            lp = pr(2.3, 4.25, z + 3)
            r = max(1.5, 0.12 * pc[2] / (z + 3))
            cv.drawPath(rrect(lp[0] - r * 3, lp[1] - r * 0.4, r * 6, r * 0.8, r * 0.4), fill(P["lamp"]))
            g = max(6.0, 1.6 * pc[2] / (z + 3))
            cv.drawCircle(lp[0], lp[1], g, fill(P["lamp"], 0.3 * P["lamp_k"], blend=ADD,
                                                shader=rad(lp, g, [(*_t(P["lamp"]), 0.7), (*_t(P["lamp"]), 0.0)])))
            pool = pr(2.4, 1.0, z + 3)
            cv.drawPath(ellipse(pool[0], pool[1], g * 0.9, g * 0.18), fill(P["lamp"], 0.12 * P["lamp_k"], blur=6,
                                                                          blend=ADD))
        # the other side: a low wall with a row of lamp posts
        w0, w1 = pr(-5.6, 1.2, 1.2), pr(-5.6, 1.2, far)
        cv.drawPath(poly([(-400, H), (-400, w0[1]), w0, w1, pr(-5.6, 0, far), pr(-5.6, 0, 1.2)]),
                    fill("#000", shader=lin((0, w1[1]), (0, H), [P["fog"], P["wall"]], [0, 0.3])))
        for z in (6.0, 18.0, 30.0, 42.0, 54.0, 66.0):
            a0, b0 = pr(-6.0, 1.2, z), pr(-6.0, 5.0, z)
            cv.drawLine(*a0, *b0, stroke(mix(P["pillar"], P["fog"], clamp(z / 80)), max(1.0, 0.1 * pc[2] / z)))
            g = max(5.0, 1.2 * pc[2] / z)
            cv.drawCircle(b0[0], b0[1], g, fill(P["lamp"], 0.3 * P["lamp_k"], blend=ADD,
                                                shader=rad(b0, g, [(*_t(P["lamp"]), 0.7), (*_t(P["lamp"]), 0.0)])))
            cv.drawCircle(b0[0], b0[1], max(1.0, g * 0.08), fill(P["lamp"]))
        # the train's rear, going away
        tz = st.get("tz")
        if tz is not None and tz < far:
            fade = clamp(1 - (tz - 30) / 220)
            a, b = pr(-1.45, 4.0, tz), pr(1.45, 0.35, tz)
            with Layer(cv, alpha=fade):
                rr = 0.3 * pc[2] / tz
                cv.drawPath(rrect(a[0], a[1], b[0] - a[0], b[1] - a[1], rr),
                            fill("#000", shader=lin((0, a[1]), (0, b[1]), [P["body"], P["body_sh"], "#2a2e34"])))
                cv.drawPath(rrect(a[0], a[1], b[0] - a[0], b[1] - a[1], rr), stroke("#0b0c0f", max(1, 0.04 * pc[2] / tz)))
                d0, d1 = pr(-0.45, 3.5, tz), pr(0.45, 0.6, tz)     # the rear door with its lit window
                cv.drawPath(rrect(d0[0], d0[1], d1[0] - d0[0], d1[1] - d0[1], rr * 0.3), fill("#1b1f25"))
                ww0, ww1 = pr(-0.35, 3.3, tz), pr(0.35, 2.3, tz)
                cv.drawPath(rrect(ww0[0], ww0[1], ww1[0] - ww0[0], ww1[1] - ww0[1], rr * 0.2),
                            fill(mix(P["inside"], P["far_win"], 0.15)))
                st_ = pr(-1.45, 1.75, tz)
                cv.drawRect(skia.Rect.MakeLTRB(a[0], st_[1], d0[0], st_[1] + max(1, 0.12 * pc[2] / tz)), fill(P["stripe"]))
                cv.drawRect(skia.Rect.MakeLTRB(d1[0], st_[1], b[0], st_[1] + max(1, 0.12 * pc[2] / tz)), fill(P["stripe"]))
            for X in (-1.05, 1.05):
                lp = pr(X, 1.0, tz)
                r = max(2.0, 0.11 * pc[2] / tz)
                cv.drawCircle(lp[0], lp[1], r, fill("#ff2a2a", min(1.0, fade + 0.4)))
                cv.drawCircle(lp[0], lp[1], r * 7, fill("#ff2a2a", 0.5 * min(1.0, fade + 0.3), blend=ADD,
                                                        shader=rad(lp, r * 7, [(255, 42, 42, 0.8), (255, 42, 42, 0)])))
            # its reflection running along the wet rails
            for X in (-0.72, 0.72):
                lp = pr(X, 0.05, tz * 0.9)
                cv.drawPath(ellipse(lp[0], lp[1], 6, 40 * 30 / max(tz, 30)), fill("#ff2a2a", 0.35 * fade, blur=6,
                                                                                    blend=ADD))
        m = st.get("maya")
        if m:
            fx, fy = pr(*m["at"])
            s_ = m.get("h", 1.65) * pc[2] / m["at"][2] / 900
            cv.drawPath(ellipse(fx, fy + 4, 80 * s_, 14 * s_), fill("#000", 0.45, blur=8))
            C.maya_back(cv, fx, fy - 820 * s_, s_, dict(m, t=t))
            for it in m.get("extra", []):
                it(cv, fx, fy, s_)
    img = to_bgr_float(s)
    img = dof(img, st.get("blur", 1.2), bokeh=P["bokeh"])
    rain = st.get("rain", 1.0)
    if rain > 0.02:
        al = R.rain(st.get("seed", 90)).alpha(t, rain)
        if al is not None:
            img = E.shade_rain(img, al, rain)
    return img


def render_insert(R, st, t):
    """Close-up: out-of-focus lights behind; st['items'] drawn in front (cam at depth 1)."""
    from toon import dof, lit
    import engine as E
    P = dict(PAL_ST[st.get("light", "night")])
    cam = st["cam"]
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    top, bot = st.get("bg", ("#0b1020", "#1b1f2a"))
    cv.drawRect(skia.Rect.MakeWH(W, H), fill("#000", shader=lin((0, 0), (0, H), [top, bot])))
    for i in range(st.get("bokeh", 26)):
        x, y = W * hash01(i, 51, st.get("seed", 0)), H * 0.75 * hash01(i, 52, st.get("seed", 0))
        col = st.get("bokeh_cols", ("#ffd08a", "#ffd08a", "#cfe0ff", "#ff8a5a"))[i % 4]
        cv.drawCircle(x + 20 * math.sin(t * 0.3 + i), y, 40 + 70 * hash01(i, 53), fill(col, 0.18, blur=6))
    img = dof(to_bgr_float(s), 6, bokeh=0.5)
    rain = st.get("rain", 1.0)
    if rain > 0.02:
        al = R.rain(st.get("seed", 1)).alpha(t, rain)
        if al is not None:
            img = E.shade_rain(img, cv2.GaussianBlur(al, (0, 0), 3), rain)
    s2 = new_surface()
    cv = s2.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, 1.0):
        with lit(cv, st.get("amb", P["amb"]), P["key"], 0.4, cam.to_screen(1.0, 540, 300), 1400 * cam.zoom):
            for item in st.get("items", []):
                item(cv)
    from toon import blur_rgba, over_premul
    img = over_premul(img, blur_rgba(to_bgra_float(s2), st.get("blur", 0.0)))
    rf = st.get("rain_front", 0.0)
    if rf > 0.02:
        al = R.rain(st.get("seed", 1) + 50).alpha(t, rf)
        if al is not None:
            img = E.shade_rain(img, al * 0.8, rf)
    return img


# ================================================================= insert props
def _hand(cv, x, y, s, rot, skin, skin_sh, sleeve, sleeve_sh, grip=1.0, flip=False, cuff=None):
    """A hand (seen from the back) closing round a vertical shaft at (x, y)."""
    sx = -1 if flip else 1
    with Xf(cv, x, y, rot=rot, sx=sx * s, sy=s):
        arm = skia.Path()
        arm.moveTo(110, 40)
        arm.lineTo(700, 260)
        cv.drawPath(arm, stroke(sleeve_sh, 190))
        cv.drawPath(arm, stroke(sleeve, 170, shader=lin((110, 40), (700, 260), [sleeve, sleeve_sh])))
        if cuff:
            cv.drawLine(150, -40, 110, 130, stroke(cuff, 26))
        cv.drawPath(ellipse(70, 20, 90, 70), fill(skin))
        cv.drawPath(ellipse(90, 40, 60, 40), fill(skin_sh, 0.4, blur=10))
        # fingers wrapping round the shaft (they curl further with grip)
        for i in range(4):
            fy = -36 + i * 30
            L = lerp(90, 46, grip)
            cv.drawPath(rrect(-L + 10, fy - 13, L + 30, 26, 13), fill(skin))
            cv.drawLine(-L + 18, fy + 6, 30, fy + 9, stroke(skin_sh, 3, a=0.4))
        cv.drawPath(rrect(-6, -70, 80, 30, 15), fill(skin))     # thumb over the top
        cv.drawPath(ellipse(-8, -56, 14, 12), fill("#ffffff", 0.25))


def hands_umbrella(t, give=0.0, shake=1.0, rain=1.0):
    """'I pushed the umbrella into his hands': the shaft and wooden handle;
    his cold, shaking hands close round it (give 0..1), hers lets go and pulls
    away, the yellow scarf's end swinging past.  Screen coords at zoom 1."""
    def draw(cv):
        U = C.UMB
        tr = 4 * shake * math.sin(t * 47) * (1 - 0.6 * give)
        # the open canopy overhead, a dark curve at the top of frame
        cv.drawPath(spline([(-300, -100), (540, 120), (1380, -100), (1380, -400), (-300, -400)]),
                    fill(U["canopy"], shader=lin((0, -300), (0, 120), [U["canopy_hi"], U["canopy"]])))
        for i in range(9):   # drips off its rim
            x = 40 + i * 120 + 30 * hash01(i, 61)
            v = ((t * 1.3 + hash01(i, 62)) % 1.0)
            y = 40 + 50 * math.sin(math.pi * x / 1080) + v * 900
            cv.drawLine(x, y - 30, x, y, stroke("#dbe8ff", 4, a=0.6 * (1 - v)))
        # shaft and handle
        cv.drawLine(540, -100, 540, 1180, stroke("#7f8892", 26))
        cv.drawLine(534, -100, 534, 1180, stroke("#dfe5ea", 6, a=0.6))
        hook = skia.Path()
        hook.moveTo(540, 1150)
        hook.lineTo(540, 1350)
        hook.cubicTo(540, 1520, 330, 1520, 330, 1380)
        cv.drawPath(hook, stroke(shade(U["wood"], 0.7), 74))
        cv.drawPath(hook, stroke(U["wood"], 60))
        cv.drawPath(hook, stroke("#e9c99f", 14, a=0.7, blur=3))
        # his hands (cold, pale) close round the shaft from the right and below
        g = smooth(clamp(give / 0.6))
        bs = C.BOY
        cold = mix(bs["skin"], "#d8c4c0", 0.5)
        _hand(cv, 590 + lerp(240, 0, g) + tr, 1230 + tr * 0.5, 1.0, -8, cold, bs["skin_sh"], bs["hood_wet"],
              shade(bs["hood_wet"], 0.75), grip=g)
        _hand(cv, 600 + lerp(260, 0, g) - tr, 980 - tr * 0.4, 1.0, 6, cold, bs["skin_sh"], bs["hood_wet"],
              shade(bs["hood_wet"], 0.75), grip=g)
        # her hand on the shaft above, letting go and pulling away to the left
        ms = C.MAYA
        r = smooth(clamp((give - 0.45) / 0.55))
        hx = 490 - 700 * r
        _hand(cv, hx, 720 - 120 * r, 1.0, -4 - 20 * r, ms["skin"], ms["skin_sh"], ms["coat"], ms["coat_sh"],
              grip=1 - r, flip=True)
        sw = wobble(t, 1.3, 2.0, 1.0)
        tail = spline([(hx - 330, 700), (hx - 160, 760 + sw * 10), (hx - 200, 1100 + sw * 30),
                       (hx - 320, 1120 + sw * 30), (hx - 380, 760)])
        cv.drawPath(tail, fill(ms["scarf"], shader=lin((hx - 380, 0), (hx - 160, 0),
                                                       [ms["scarf_sh"], ms["scarf"], ms["scarf_hi"]])))
        for i in range(6):
            fx = hx - 310 + i * 22
            cv.drawLine(fx, 1110 + sw * 30, fx - 6, 1150 + sw * 30, stroke(ms["scarf_sh"], 4))
        # water on everything
        for i in range(30):
            x, y = 300 + 500 * hash01(i, 71), 700 + 700 * hash01(i, 72)
            cv.drawCircle(x, y, 3 + 4 * hash01(i, 73), fill("#ffffff", 0.35))
    return draw


def feet_puddle(t, her=0.0, rain=1.0, run=0.0):
    """'Soaked.': his worn white sneakers in a puddle, jeans wet to the shin;
    her boots step into frame (her 0..1) and, with run, turn and go."""
    def draw(cv):
        # wet pavement and the puddle reflecting a warm street lamp
        cv.drawRect(skia.Rect.MakeLTRB(-400, 900, 1480, 2300), fill("#000", shader=lin((0, 900), (0, 2000),
                                                                                       ["#15171c", "#24272e"])))
        pud = ellipse(560, 1450, 640, 260)
        cv.drawPath(pud, fill("#0b0d12"))
        cv.save()
        cv.clipPath(pud, doAntiAlias=True)
        cv.drawPath(ellipse(760, 1330, 240, 70), fill("#ffcf86", 0.35, blur=30))
        from toon_world import draw_puddle_ripples
        draw_puddle_ripples(cv, t, rain * 1.4, -100, 1200, 1200, 1700, seed=17, n=40, sy=0.35, size=2.2)
        cv.restore()
        bs = C.BOY
        # his sneakers and jeans
        for k, x in enumerate((420, 690)):
            sh = 3 * math.sin(t * 40 + k)
            cv.drawRect(skia.Rect.MakeLTRB(x - 70 + sh, 300, x + 70 + sh, 1330), fill(shade(bs["jeans"], 0.8)))
            cv.drawRect(skia.Rect.MakeLTRB(x - 70 + sh, 900, x + 70 + sh, 1330), fill("#000", 0.25))
            shoe = spline([(x - 90, 1330), (x + 90, 1330), (x + 120, 1420), (x + 40, 1460), (x - 110, 1450),
                           (x - 120, 1390)])
            cv.drawPath(shoe, fill(mix(bs["shoes"], "#8a8478", 0.45)))
            cv.drawPath(rrect(x - 125, 1430, 250, 30, 12), fill("#e9e4da", 0.8))
            cv.drawLine(x - 40, 1350, x + 40, 1350, stroke("#3a3a3a", 4))
            cv.drawPath(ellipse(x, 1462, 150, 26), fill("#cfe0ff", 0.15, blur=6))
        # her boots
        if her > 0:
            ms = C.MAYA
            bx = lerp(-500, 0, smooth(clamp(her)))
            if run > 0:
                bx -= 1400 * smooth(clamp(run))
            for k, x in enumerate((120, 300)):
                xx = x + bx + (80 * math.sin(t * 14 + k * 3) if run > 0 else 0)
                cv.drawRect(skia.Rect.MakeLTRB(xx - 60, 1500, xx + 60, 1980), fill(ms["legs"]))
                boot = spline([(xx - 70, 1700), (xx + 70, 1700), (xx + 80, 1900), (xx + 150, 1930),
                               (xx + 140, 1975), (xx - 80, 1975)], tension=0.35)
                cv.drawPath(boot, fill(ms["boots"]))
                cv.drawPath(rrect(xx - 80, 1960, 230, 22, 8), fill(shade(ms["boots"], 0.6)))
    return draw
