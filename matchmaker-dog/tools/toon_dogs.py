"""Dogs, people, sets and props for "The Matchmaker Dog" (2D, vector, fully procedural).

Every frame is drawn in code with skia, in the style of the earlier films (it
reuses their renderer, faces, hands and finishing pass).  New here:

  dogs      Waffles (short legs, one ear that never got the message) and Olive
            (black and white, one ear up, cleverer than everybody).
            dog(): from the side: stands, trots, gallops, with or without the ball.
            dog_front(): sitting, facing us: breathes, pants, tilts, blinks, wags.
            dog_back(): running away from us.
  people    Penny (the narrator) and Jonah, the neighbour.
  sets      render_yard(): the picket fence and its gate, with a house behind it:
            his (blue) seen from her garden, or hers (yellow) seen from his.
            render_close(): grass, close up.  render_plan(): his training plan.
            render_party(): the end card.
"""
import math
import os
import sys

import cv2
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "the-playlist", "tools"))

import toon_playlist as Q  # noqa: E402  (puts the other films' tools on the path)
from toon_playlist import (B, C, K, L, PP, R, SS, WD, W, H, Xf, blink_curve, clamp, ease_in, ease_io, ease_out,  # noqa
                           ellipse, fill, hash01, lerp, lin, mix, new_surface, poly, rad, rgb, rrect, shade, smooth,
                           spline, stroke, to_bgr_float, to_bgra_float, _P, _mk, _sp, _hair_fill, text, F_XBOLD, F_BOLD,
                           HAND, YELLOW, CORAL, MINT, note, notes, wall_clock)

RED = "#e23b3b"
BREED = {
    "waffles": dict(col="#eaa651", sh="#bf7c33", hi="#ffd291", white="#fff5e4", pad="#5a3a2a", leg=52, bh=50, bl=104,
                    collar="#3a8ad8", nose="#3a2420", ear="#d8903e"),
    "olive": dict(col="#343742", sh="#1f2129", hi="#626979", white="#faf8f4", pad="#2a2426", leg=92, bh=42, bl=98,
                  collar="#4fb878", nose="#15131a", ear="#24262e"),
}


# ================================================================= the ball
def ball(cv, x, y, r, rot=0.0, ring=0.0, t=0.0):
    """the red ball; ring: 0..1, a gold ring tied on with a ribbon"""
    cv.drawPath(ellipse(x, y + r * 0.92, r * 0.95, r * 0.2), fill("#1a2a10", 0.35, blur=r * 0.1))
    with Xf(cv, x, y, rot=rot):
        cv.drawCircle(0, 0, r, fill(RED, shader=rad((-r * .35, -r * .4), r * 1.5, ["#ff8a78", "#e23b3b", "#981c28"],
                                                    [0, 0.45, 1])))
        cv.save()
        cv.clipPath(ellipse(0, 0, r, r), doAntiAlias=True)
        for sd in (-1, 1):
            cv.drawPath(ellipse(sd * r * 1.25, 0, r * 0.85, r * 1.15), stroke("#fff2e4", r * 0.09))
        for i in range(5):              # tooth marks
            cv.drawCircle(-r * .3 + r * .17 * i, r * .5 - r * .05 * abs(i - 2), r * .055, fill("#8a1822", 0.7))
        cv.restore()
        cv.drawPath(ellipse(-r * .38, -r * .45, r * .2, r * .13), fill("#ffffff", 0.75, blur=r * .03))
    if ring > 0:
        cv.drawRect(skia.Rect.MakeLTRB(x - r * .09, y - r, x + r * .09, y + r * .98), fill("#fff6e8"))
        for sd in (-1, 1):
            with Xf(cv, x, y - r * 1.0, rot=sd * 28):
                cv.drawPath(ellipse(sd * r * .34, 0, r * .36, r * .19), fill("#ffffff"))
                cv.drawPath(ellipse(sd * r * .34, 0, r * .2, r * .09), fill("#e4d8ca"))
        q = (x, y - r * 1.36)
        cv.drawCircle(q[0], q[1], r * .33, stroke("#a87416", r * .15))
        cv.drawCircle(q[0], q[1], r * .33, stroke("#f6c844", r * .1))
        cv.drawPath(poly([(q[0] - r * .17, q[1] - r * .47), (q[0] + r * .17, q[1] - r * .47), (q[0], q[1] - r * .22)]), fill("#c8f0ff"))
        cv.drawPath(poly([(q[0] - r * .17, q[1] - r * .47), (q[0] - r * .09, q[1] - r * .58), (q[0] + r * .09, q[1] - r * .58),
                          (q[0] + r * .17, q[1] - r * .47)]), fill("#ffffff"))
        for i in range(4):
            a = t * 0.7 + i * math.pi / 2
            ln = r * (0.3 + 0.12 * math.sin(t * 5 + i)) * ring
            cx, cy = q[0], q[1] - r * .42
            cv.drawLine(cx + r * .12 * math.cos(a), cy + r * .12 * math.sin(a), cx + ln * 1.5 * math.cos(a), cy + ln * 1.5 * math.sin(a),
                        stroke("#ffffff", r * .045, a=0.9 * ring))


# ================================================================= the dogs
def _tuft(cv, x, y, w, h, col, rot=0.0):
    with Xf(cv, x, y, rot=rot):
        p = skia.Path()
        p.moveTo(-w / 2, 0)
        p.quadTo(-w * .2, h * .6, -w * .1, h)
        p.quadTo(w * .1, h * .5, w * .1, h * .35)
        p.quadTo(w * .2, h * .7, w * .3, h * .85)
        p.quadTo(w * .42, h * .4, w / 2, 0)
        p.close()
        cv.drawPath(p, fill(col))


def _leg(cv, hx, hy, L_, a, bend, w, col, paw):
    k = (hx + L_ * .5 * math.sin(a), hy + L_ * .5 * math.cos(a))
    f = (k[0] + L_ * .5 * math.sin(a - bend), k[1] + L_ * .5 * math.cos(a - bend))
    p = skia.Path()
    p.moveTo(hx, hy)
    p.quadTo(k[0], k[1], f[0], f[1] - 6)
    cv.drawPath(p, stroke(col, w, cap="round"))
    cv.drawPath(ellipse(f[0] + 5, f[1] - 8, w * .62, w * .42), fill(paw))


def dog(cv, x, y, s, st):
    """a dog from the side, its feet on y.  st: who, dir (1 right, -1 left), t,
    gait (0 stands, 1 trots, 2 gallops), hz (steps a second), head (degrees, up
    is negative), pant (0..1), bark (0..1), ball (in its mouth), wag, bow, down (0..1
    front end down: play bow), sad"""
    who = st.get("who", "waffles")
    P = BREED[who]
    t, g = st.get("t", 0.0), st.get("gait", 0)
    hz = st.get("hz", 2.2 if g == 2 else 2.0)
    ph = 2 * math.pi * hz * t
    amp = (0.0, 0.5, 1.05)[int(g)]
    lg, bl, bh = P["leg"], P["bl"], P["bh"]
    hop = {0: 0, 1: 5 * abs(math.sin(ph)), 2: 24 * max(0, math.sin(ph))}[int(g)]
    pitch = (6 * math.cos(ph) if g == 2 else 0.0) + 16 * st.get("down", 0.0)
    cv.save()
    cv.translate(x, y)
    cv.scale(s * st.get("dir", 1), s)
    cv.drawPath(ellipse(0, 2, bl * 1.15 - hop, 13), fill("#14220c", 0.3, blur=6))
    cv.translate(0, -hop)
    cy = -(lg + bh * .42)
    cv.translate(0, cy)
    cv.rotate(pitch)
    # the legs on the far side
    off = (0.0, math.pi) if g == 1 else (0.0, 0.55)
    fr = [(bl * .62, amp * math.sin(ph + o)) for o in off]
    bk = [(-bl * .68, amp * math.sin(ph + (math.pi if g == 1 else 2.5) + o)) for o in off]
    dn = st.get("down", 0.0)
    for (hx, a), rear in ((fr[1], 0), (bk[1], 1)):
        _leg(cv, hx + 10, bh * .30, lg + 4, a + (0 if rear else 0.9 * dn), 0.9 * abs(math.cos(ph)) * (amp > 0) * (-0.7 if rear else 1), 21,
             P["sh"], shade(P["white"], 0.82))
    # tail
    wag = math.sin(t * 15) * st.get("wag", 0.6)
    tl = skia.Path()
    tl.moveTo(-bl * .88, -bh * .35)
    if who == "waffles":
        tl.cubicTo(-bl * 1.35, -bh * .8 - 10 * wag, -bl * 1.35 - 14 * wag, -bh * 1.9, -bl * .98 + 10 * wag, -bh * 1.75)
        cv.drawPath(tl, stroke(P["sh"], 38, cap="round"))
        cv.drawPath(tl, stroke(P["col"], 31, cap="round"))
    else:
        tl.cubicTo(-bl * 1.4, -bh * .3 + 12 * wag, -bl * 1.7, -bh * 1.0 + 30 * wag, -bl * 1.95, -bh * 1.35 + 34 * wag)
        cv.drawPath(tl, stroke(P["sh"], 30, cap="round"))
        cv.drawPath(tl, stroke(P["col"], 24, cap="round"))
        cv.drawPath(ellipse(-bl * 1.93, -bh * 1.33 + 33 * wag, 15, 12), fill(P["white"]))
    # body
    body = spline([(-bl, -bh * .1), (-bl * .86, -bh * .72), (-bl * .3, -bh * .84), (bl * .4, -bh * .92), (bl * .95, -bh * .86),
                   (bl * 1.12, -bh * .1), (bl * .86, bh * .66), (bl * .2, bh * (.62 if who == "waffles" else .5)),
                   (-bl * .4, bh * (.6 if who == "waffles" else .34)), (-bl * .84, bh * .56)], tension=0.45)
    cv.drawPath(body, fill(P["col"], shader=lin((0, -bh), (0, bh * .8), [P["hi"], P["col"], P["sh"]], [0, 0.35, 1])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    cv.drawPath(ellipse(bl * .98, bh * .15, bl * .42, bh * 1.1), fill(P["white"]))
    cv.drawPath(ellipse(0, bh * .82, bl * .95, bh * .34), fill(P["white"], 0.95))
    cv.restore()
    for i in range(4):
        _tuft(cv, bl * (.98 - .1 * i), bh * (.2 + .13 * i), 26, 22, P["white"], rot=-14)
    for (hx, a), rear in ((fr[0], 0), (bk[0], 1)):
        _leg(cv, hx, bh * .32, lg + 4, a + (0 if rear else 0.9 * dn), 0.9 * abs(math.cos(ph)) * (amp > 0) * (-0.7 if rear else 1), 25,
             P["col"], P["white"])
        cv.drawPath(ellipse(hx + (2 if rear else 0), bh * .2, 25 if rear else 20, 30), fill(P["col"]))
    # neck, collar, head
    hx, hy = bl * 1.16, -bh * .8 - (52 if who == "waffles" else 58)
    nk = skia.Path()
    nk.moveTo(bl * .72, -bh * .5)
    nk.lineTo(hx - 10, hy + 14)
    cv.drawPath(nk, stroke(P["col"], 58 if who == "waffles" else 48, cap="round"))
    nk2 = skia.Path()
    nk2.moveTo(bl * .98, -bh * .2)
    nk2.lineTo(hx + 8, hy + 22)
    cv.drawPath(nk2, stroke(P["white"], 40, cap="round"))
    c1, c2 = (bl * .70, -bh * .78 - 16), (bl * 1.24, -bh * .52 - 2)
    cl = skia.Path()
    cl.moveTo(*c1)
    cl.quadTo(bl * 1.0, -bh * .3, *c2)
    cv.drawPath(cl, stroke(shade(P["collar"], .75), 15, cap="round"))
    cv.drawPath(cl, stroke(P["collar"], 11, cap="round"))
    cv.drawCircle(bl * 1.06, -bh * .3 + 6, 10, fill("#f6c844"))
    cv.save()
    cv.translate(hx, hy)
    bob = 5 * math.sin(ph + .8) * (g > 0)
    cv.rotate(st.get("head", 0.0) - pitch * .7 + bob)
    lag = -math.sin(ph) * (14 if g == 2 else 5 if g else 1.5 * math.sin(t * 2))
    bark = st.get("bark", 0.0)
    op = max(bark, 0.55 * st.get("pant", 0.0))
    far = [(-6, -26), (-26, -84), (8, -62), (18, -30)]
    with Xf(cv, 6, 0, rot=lag * .6):
        cv.drawPath(spline(far, tension=0.3), fill(P["sh"]))
    # lower jaw, tongue
    if op > 0.03:
        with Xf(cv, 22, 16, rot=30 * op):
            cv.drawPath(spline([(-6, -10), (30, -8), (50, 0), (44, 12), (8, 14)], tension=0.4), fill(shade(P["white"], .9)))
            cv.drawPath(spline([(0, -10), (34, -8), (42, 0), (4, 4)], tension=0.4), fill("#8a2f3a"))
            if st.get("pant", 0) > 0:
                tp = skia.Path()
                tp.moveTo(18, 0)
                tp.quadTo(44, 2, 50 - 10 * (g == 2), 26 + 5 * math.sin(t * 16))
                cv.drawPath(tp, stroke("#ff8a94", 17, cap="round"))
    cv.drawPath(ellipse(0, 0, 45, 41), fill(P["col"], shader=lin((0, -40), (0, 40), [P["hi"], P["col"], P["sh"]], [0, .4, 1])))
    cv.drawPath(spline([(4, 0), (30, -10), (66, -6), (80, 6), (74, 22), (34, 30), (2, 30)], tension=0.42), fill(P["white"]))
    cv.drawPath(spline([(4, -38), (22, -34), (30, -12), (16, -6)], tension=0.4), fill(P["white"]))
    cv.drawPath(ellipse(74, 0, 12, 9.5), fill(P["nose"]))
    cv.drawPath(ellipse(71, -3, 4, 2.4), fill("#ffffff", 0.6))
    m = skia.Path()
    m.moveTo(72, 14)
    m.quadTo(48, 26, 26, 15)
    cv.drawPath(m, stroke(P["nose"], 3.2, a=0.85, cap="round"))
    if blink_curve(t + (0.4 if who == "olive" else 1.3), 2.7) > .5:
        cv.drawLine(12, -9, 26, -8, stroke(P["nose"], 3.4, cap="round"))
    else:
        cv.drawPath(ellipse(20, -10, 7.2, 8.4), fill(P["nose"] if who == "waffles" else "#7a4a1a"))
        cv.drawPath(ellipse(20.5, -10, 5, 6.2), fill("#120c0c"))
        cv.drawCircle(22.6, -13, 2.6, fill("#ffffff"))
    bw = skia.Path()
    bw.moveTo(10, -23 - 4 * st.get("brow", 0.0))
    bw.quadTo(18, -29, 27, -22)
    cv.drawPath(bw, stroke(P["hi"], 4, a=0.8, cap="round"))
    if st.get("ball"):
        ball(cv, 78, 28, 25, rot=20)
        cv.drawPath(spline([(52, 6), (78, 4), (90, 12), (60, 18)], tension=0.4), fill(P["white"]))
        cv.drawPath(ellipse(74, 0, 12, 9.5), fill(P["nose"]))
    with Xf(cv, -14, -22, rot=lag):     # the near ear
        if who == "waffles":
            cv.drawPath(spline([(-18, 4), (-24, -60), (2, -52), (18, -4)], tension=0.28), fill(P["ear"]))
            cv.drawPath(spline([(-10, 0), (-16, -44), (0, -40), (9, -4)], tension=0.28), fill("#f4b8a0"))
        else:
            cv.drawPath(spline([(-16, 0), (-18, -34), (6, -44), (34, -22), (26, -12), (12, 2)], tension=0.3), fill(P["ear"]))
            cv.drawPath(spline([(-2, -34), (34, -22), (26, -10), (8, -16)], tension=0.3), fill(P["hi"], 0.6))
    cv.restore()
    cv.restore()


def dog_front(cv, x, y, s, st):
    """a dog sitting and facing us, its paws on y.  st: who, t, tilt, pant, look, lookv,
    ball, bark, brow, wag, bow (a bow tie), body (True), happy (closed, smiling eyes)"""
    who = st.get("who", "waffles")
    P = BREED[who]
    t = st.get("t", 0.0)
    br = 2.0 * math.sin(t * (9 if st.get("pant") else 2.4))
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)
    cv.translate(0, -345)
    if st.get("body", True):
        cv.drawPath(ellipse(0, 345, 150, 18), fill("#14220c", 0.32, blur=8))
        wag = math.sin(t * 14) * st.get("wag", 0.7)
        tl = skia.Path()
        tl.moveTo(70, 300)
        tl.cubicTo(150, 300, 165 + 20 * wag, 250, 150 + 46 * wag, 190)
        cv.drawPath(tl, stroke(P["sh"], 38, cap="round"))
        cv.drawPath(tl, stroke(P["col"], 30, cap="round"))
        if who == "olive":
            cv.drawPath(ellipse(150 + 46 * wag, 190, 15, 17), fill(P["white"]))
        for sd in (-1, 1):
            cv.drawPath(ellipse(sd * 74, 290, 50, 52), fill(P["sh"]))
            cv.drawPath(ellipse(sd * 92, 334, 34, 14), fill(shade(P["white"], .9)))
        body = spline([(-62, 60), (-88 - br, 170), (-84, 270), (-60, 330), (60, 330), (84, 270), (88 + br, 170), (62, 60)], tension=0.42)
        cv.drawPath(body, fill(P["col"], shader=lin((-90, 0), (90, 0), [P["sh"], P["col"], P["col"], P["sh"]], [0, .25, .7, 1])))
        cv.drawPath(spline([(-46, 60), (-54, 150), (-34, 240), (0, 262), (34, 240), (54, 150), (46, 60)], tension=0.42), fill(P["white"]))
        for i in range(5):
            _tuft(cv, -36 + 18 * i, 216 + 12 * (2 - abs(i - 2)), 26, 24, P["white"])
        for sd in (-1, 1):
            lg = skia.Path()
            lg.moveTo(sd * 38, 200)
            lg.lineTo(sd * 36, 328)
            cv.drawPath(lg, stroke(P["sh"] if who == "olive" else P["col"], 44, cap="round"))
            cv.drawPath(lg, stroke(P["white"], 30, cap="round"))
            cv.drawPath(ellipse(sd * 38, 336, 28, 15), fill(P["white"]))
            for q in (-9, 0, 9):
                cv.drawLine(sd * 38 + q, 334, sd * 38 + q, 345, stroke(P["sh"], 2.4, a=.6))
        cl = skia.Path()
        cl.moveTo(-60, 74)
        cl.quadTo(0, 126, 60, 74)
        cv.drawPath(cl, stroke(shade(P["collar"], .75), 22))
        cv.drawPath(cl, stroke(P["collar"], 16))
        if st.get("bow"):
            for sd in (-1, 1):
                cv.drawPath(poly([(0, 106), (sd * 46, 82), (sd * 46, 130)]), fill(YELLOW))
            cv.drawCircle(0, 106, 11, fill("#d89a1a"))
        else:
            cv.drawCircle(0, 118, 17, fill("#c8921a"))
            cv.drawCircle(0, 116, 16, fill("#f6c844"))
            if who == "waffles":
                for q in (-5, 5):
                    cv.drawLine(q, 104, q, 128, stroke("#b87a14", 2.4))
                    cv.drawLine(-12, 116 + q, 12, 116 + q, stroke("#b87a14", 2.4))
            else:
                cv.drawPath(ellipse(0, 116, 6, 8), fill("#5a8a3a"))
    cv.translate(0, 40)
    cv.rotate(st.get("tilt", 0.0))
    cv.translate(0, -40)
    ew = 3 * math.sin(t * 3.1) + 6 * st.get("perk", 0.0)
    # ears
    for sd in (-1, 1):
        with Xf(cv, sd * 48, -46, rot=sd * ew):
            up = (who == "waffles" and sd > 0) or (who == "olive" and sd < 0)
            if up:
                cv.drawPath(spline([(sd * -26, 6), (sd * 6, -86), (sd * 26, -78), (sd * 30, 14)], tension=0.3), fill(P["ear"]))
                cv.drawPath(spline([(sd * -12, 0), (sd * 8, -62), (sd * 18, -56), (sd * 18, 4)], tension=0.3), fill("#f0b09a"))
            else:
                cv.drawPath(spline([(sd * -26, 6), (sd * -4, -44), (sd * 36, -36), (sd * 62, 10), (sd * 40, 22), (sd * 26, 10)],
                                   tension=0.32), fill(P["ear"]))
                cv.drawPath(spline([(sd * -4, -40), (sd * 36, -34), (sd * 62, 10), (sd * 42, 20)], tension=0.3), fill(P["hi"], 0.55))
    bark = st.get("bark", 0.0)
    pant = st.get("pant", 0.0)
    op = max(bark, pant * (.7 + .1 * math.sin(t * 18)))
    # skull
    sk = spline([(-68, -10), (-58, -58), (-22, -80), (22, -80), (58, -58), (68, -10), (74, 26), (44, 62), (0, 74), (-44, 62), (-74, 26)],
                tension=0.42)
    cv.drawPath(sk, fill(P["col"], shader=lin((0, -80), (0, 74), [P["hi"], P["col"], P["sh"]], [0, .45, 1])))
    for sd in (-1, 1):
        for i in range(3):
            _tuft(cv, sd * (62 - 13 * i), 30 + 13 * i, 24, 24, P["col"] if i == 0 else P["white"], rot=-sd * 38)
    cv.save()
    cv.clipPath(sk, doAntiAlias=True)
    cv.drawPath(spline([(-9, -84), (9, -84), (15, -34), (30, 0), (54, 26), (50, 70), (0, 90), (-50, 70), (-54, 26), (-30, 0),
                        (-15, -34)], tension=0.4), fill(P["white"]))
    cv.restore()
    # mouth
    if op > 0.04:
        m = spline([(-25, 38), (0, 42), (25, 38), (20, 44 + 28 * op), (0, 50 + 34 * op), (-20, 44 + 28 * op)], tension=0.4)
        cv.drawPath(m, fill("#6a2430"))
        if pant > 0.04:
            cv.drawPath(rrect(-14, 46, 28, 36 + 12 * pant + 4 * math.sin(t * 18), 14), fill("#ff8a94"))
            cv.drawLine(0, 50, 0, 74, stroke("#e06a78", 2.6))
    cv.drawPath(ellipse(0, 24, 40, 21), fill(P["white"]))
    for sd in (-1, 1):
        p = skia.Path()
        p.moveTo(0, 28)
        p.quadTo(sd * 4, 42, sd * 18, 42)
        p.quadTo(sd * 30, 42, sd * 34, 32 - 4 * (pant > 0))
        cv.drawPath(p, stroke(P["nose"], 3.4, cap="round"))
        for q in range(3):
            cv.drawCircle(sd * (18 + 6 * q), 24 + 5 * (q % 2), 1.6, fill(P["sh"], .7))
    cv.drawPath(spline([(-17, 4), (0, -1), (17, 4), (10, 17), (0, 21), (-10, 17)], tension=0.42), fill(P["nose"]))
    cv.drawPath(ellipse(-4, 5, 6, 2.6), fill("#ffffff", .55))
    # eyes
    bk = max(st.get("happy", 0.0), blink_curve(t + (0.9 if who == "olive" else 0.1), 3.1))
    lx, ly = 3.4 * st.get("look", 0.0), 2.6 * st.get("lookv", 0.0)
    for sd in (-1, 1):
        ex, ey = sd * 31, -16
        if bk > .5:
            p = skia.Path()
            p.moveTo(ex - 13, ey + 3)
            p.quadTo(ex, ey - (13 if st.get("happy") else -5), ex + 13, ey + 3)
            cv.drawPath(p, stroke(P["nose"], 4.4, cap="round"))
        else:
            if who == "olive":
                cv.drawPath(ellipse(ex, ey, 15.5, 16.5), fill("#b8772c"))
            else:
                cv.drawPath(ellipse(ex, ey, 15.5, 16.5), fill("#4a2a1c"))
            cv.drawPath(ellipse(ex + lx, ey + ly, 11, 12.5), fill("#120c0e"))
            cv.drawCircle(ex + lx - 4, ey + ly - 5, 4.4, fill("#ffffff"))
            cv.drawCircle(ex + lx + 4, ey + ly + 5, 2, fill("#ffffff", .8))
        b = st.get("brow", 0.0)
        cv.drawPath(ellipse(ex - sd * 2, ey - 27 - 7 * abs(b), 10, 5.4), fill("#fff0d8" if who == "waffles" else "#c88a4a"))
    if st.get("ball"):
        ball(cv, 0, 56, 33, ring=st.get("ring", 0.0), t=t)
        cv.drawPath(spline([(-34, 26), (0, 32), (34, 26), (28, 40), (0, 42), (-28, 40)], tension=0.4), fill(P["white"]))
        cv.drawPath(spline([(-17, 4), (0, -1), (17, 4), (10, 17), (0, 21), (-10, 17)], tension=0.42), fill(P["nose"]))
    cv.restore()


def dog_back(cv, x, y, s, st):
    """a dog running away from us, its feet on y"""
    who = st.get("who", "waffles")
    P = BREED[who]
    t = st.get("t", 0.0)
    ph = 2 * math.pi * st.get("hz", 2.3) * t
    hop = 20 * abs(math.sin(ph))
    lg = P["leg"]
    wag = math.sin(t * 17)
    with Xf(cv, x, y, s=s, rot=5 * math.sin(ph)):
        cv.drawPath(ellipse(0, 2, 74, 12), fill("#14220c", 0.3, blur=6))
        cv.translate(0, -hop)
        for sd in (-1, 1):              # head and ears, ahead of the body
            up = (who == "waffles" and sd > 0) or (who == "olive" and sd < 0)
            with Xf(cv, sd * 30, -lg - 128, rot=sd * (8 + 10 * math.sin(ph))):
                cv.drawPath(spline([(-16, 10), (0, -56 if up else -30), (16, 10)], tension=0.3), fill(P["ear"]))
        cv.drawPath(ellipse(0, -lg - 104, 50, 42), fill(P["col"]))
        for sd in (-1, 1):
            k = max(0, math.sin(ph + (0 if sd < 0 else math.pi)))
            _leg(cv, sd * 34, -lg, lg - 14 * k, 0, 0, 30, P["col"], P["white"])
            if k > .4:
                cv.drawPath(ellipse(sd * 36, -10 - 14 * k, 12, 9), fill(P["pad"]))
        cv.drawPath(ellipse(0, -lg - 40, 74, 62), fill(P["col"], shader=lin((0, -lg - 100), (0, -lg + 20), [P["hi"], P["col"], P["sh"]])))
        for sd in (-1, 1):
            cv.drawPath(ellipse(sd * 27, -lg - 18, 34, 36), fill(P["white"]))
        cv.drawLine(0, -lg - 40, 0, -lg + 12, stroke(shade(P["white"], .8), 4, cap="round"))
        tl = skia.Path()
        tl.moveTo(0, -lg - 58)
        tl.quadTo(14 * wag, -lg - 106, 48 * wag, -lg - 130)
        cv.drawPath(tl, stroke(P["sh"], 34, cap="round"))
        cv.drawPath(tl, stroke(P["col"], 28, cap="round"))
        if who == "olive":
            cv.drawCircle(48 * wag, -lg - 130, 14, fill(P["white"]))


# ================================================================= people
PENNY = _mk(C.MAYA, skin="#f7d3b4", skin_sh="#e0ae8b", skin_dk="#c48c6a", blush="#f08474", hair="#dca13e", hair_hi="#ffdc8c",
            hair_sh="#a06c1e", brow="#a8742a", lash="#5a3a1c", iris_top="#1c4a3a", iris_bot="#58a884", lips="#d2685e",
            mouth="#4a1c20", inner="#f6f2ea", top="#f4efe4", kind="tee")
JONAH = _mk(C.BOY, skin="#8a5636", skin_sh="#6c4027", skin_dk="#53301c", blush="#b0503c", hair="#1c1412", hair_hi="#4c3a32",
            hair_sh="#0c0807", brow="#17100d", lash="#0a0605", iris_top="#160c07", iris_bot="#5a3418", lips="#8a4a40",
            mouth="#3a1414", inner="#f2efe8", top="#5a7a4a", kind="crew")
SS.CAST.update({"penny": dict(P=PENNY, female=True, sw=0.94), "jonah": dict(P=JONAH, female=False, sw=1.06)})
OUTFITS = {
    "overalls": dict(kind="overalls", top="#f4efe4", stripe="#e0685a", bib="#4a78b0"),
    "lilac": dict(kind="crew", top="#a88ad0"), "mustard": dict(kind="tee", top="#f4efe4", stripe="#e8a83a"),
    "teal": dict(kind="open", top="#3f9a94", inner="#fff4dc"), "sun": dict(kind="overalls", top="#ffd65a", stripe="#ffd65a", bib="#ee7f6c"),
    "olive": dict(kind="crew", top="#6a8a52"), "check": dict(kind="open", top="#c8604a", inner="#f6efe2"),
    "blue": dict(kind="crew", top="#4a7ab0"), "grey": dict(kind="hoodie", top="#7c8696"), "plum": dict(kind="open", top="#7d5596", inner="#fff4e0"),
}


def _penny_back(cv, c, s, P, st):
    dx = st.get("turn", 0.0) * 8
    sw = math.sin(st.get("t", 0) * 2.2) * 3 + 20 * st.get("sway", 0.0)
    _sp(cv, c, s, [(-60 + dx, -46), (-78 + dx, 10), (-86 + sw, 70), (-70 + sw, 128), (-40, 118), (40, 118), (70 + sw, 128),
                   (86 + sw, 70), (78 + dx, 10), (60 + dx, -46), (dx, -104)], fill(P["hair_sh"], shader=lin(
                       _P(c, s, 0, -60), _P(c, s, 0, 120), [P["hair_sh"], P["hair"]])))


def _penny_front(cv, c, s, P, st):
    """honey-blonde waves, a green bandana tied on top, freckles"""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    sw = math.sin(st.get("t", 0) * 2.2) * 3 + 20 * st.get("sway", 0.0)
    for i in range(12):
        x = -34 + 6.3 * i + 3 * hash01(i, 3)
        cv.drawCircle(*_P(c, s, x + dx * 1.1, 19 + 8 * hash01(i, 4)), 1.6 * s, fill(P["skin_dk"], 0.55))
    hp = _hair_fill(c, s, P, -112, 40)
    for sd in (-1, 1):
        _sp(cv, c, s, [(dx + sd * 6, -92), (sd * 40 + dx * .8, -88), (sd * 66 + dx * .5, -48), (sd * 72 + dx * .4, 10),
                       (sd * 82 + sw * .7, 60), (sd * 74 + sw, 108), (sd * 58 + sw, 90), (sd * 54 + dx * .3, 40), (sd * 50 + dx * .5, -8),
                       (sd * 40 + dx * .8, -44), (dx + sd * 14, -66)], hp, 0.42)
        for q in ((56, -40, 66, 20, 70, 90), (62, -30, 74, 26, 78, 74)):
            p = skia.Path()
            p.moveTo(*_P(c, s, sd * q[0] + dx * .5, q[1]))
            p.quadTo(*_P(c, s, sd * q[2] + dx * .4, q[3]), *_P(c, s, sd * q[4] + sw, q[5]))
            cv.drawPath(p, stroke(P["hair_hi"], 2.6 * s, a=.6))
    _sp(cv, c, s, [(-46 + dx, -48), (-30 + dx, -80), (8 + dx, -88), (44 + dx, -70), (50 + dx, -40), (30 + dx, -52), (4 + dx, -46),
                   (-20 + dx, -38), (-40 + dx, -28)], hp, 0.4)
    band = skia.Path()
    band.moveTo(*_P(c, s, -64 + dx * .5, -40))
    band.cubicTo(*_P(c, s, -54 + dx * .8, -104), *_P(c, s, 54 + dx * .8, -104), *_P(c, s, 64 + dx * .5, -40))
    cv.drawPath(band, stroke("#2f7a5c", 24 * s, cap="butt"))
    cv.drawPath(band, stroke("#46a87e", 19 * s, cap="butt"))
    for i in range(9):
        u = (i + .5) / 9
        a = math.pi * (1 - u)
        q = _P(c, s, dx * .7 + 59 * math.cos(a), -42 - 46 * math.sin(a))
        cv.drawCircle(*q, 2.8 * s, fill("#f6fff8", .9))
    k = _P(c, s, dx * .8 + 14, -92)
    for a_, ln in ((-52, 34), (18, 30)):
        with Xf(cv, *k, rot=a_, s=s):
            cv.drawPath(spline([(0, 6), (-11, -ln * .7), (2, -ln), (12, -ln * .6)], tension=0.35), fill("#46a87e"))
            cv.drawPath(spline([(0, 6), (-11, -ln * .7), (2, -ln), (12, -ln * .6)], tension=0.35), stroke("#2f7a5c", 1.8))
    cv.drawCircle(*k, 8 * s, fill("#2f7a5c"))
    if st.get("leaves"):
        for i, (lx, ly, r_) in enumerate(((-40, -84, -30), (30, -106, 20), (58, -50, 60), (-62, -20, -70), (4, -100, 0))):
            leaf(cv, *_P(c, s, lx + dx * .7, ly), 1.05 * s, r_)
        cv.drawLine(*_P(c, s, 40 + dx, -96), *_P(c, s, 62 + dx, -136), stroke("#6a4a2a", 4 * s, cap="round"))


def _jonah_back(cv, c, s, P, st):
    pass


def _jonah_front(cv, c, s, P, st):
    """short coils, a neat beard"""
    dx = st.get("turn", 0.0) * 13
    hp = _hair_fill(c, s, P, -116, -10)
    pts = [(-52 + dx * .4, 6), (-57 + dx * .5, -40), (-50 + dx * .8, -84), (-24 + dx, -106), (12 + dx, -110), (44 + dx * .8, -92),
           (57 + dx * .5, -46), (52 + dx * .4, 6), (43 + dx * .5, -30), (36 + dx * .8, -54), (10 + dx, -62), (-22 + dx, -60), (-37 + dx * .7, -50),
           (-43 + dx * .5, -30)]
    _sp(cv, c, s, pts, hp, 0.4)
    for i in range(46):                 # coils
        a = math.pi * (1.04 - 1.08 * hash01(i, 21))
        r_ = 0.74 + 0.3 * hash01(i, 22)
        q = _P(c, s, dx * .8 + 53 * r_ * math.cos(a), -40 - 62 * r_ * abs(math.sin(a)))
        cv.drawCircle(*q, (6.5 + 3 * hash01(i, 23)) * s, fill(P["hair"]))
        cv.drawCircle(q[0], q[1], 4.2 * s, stroke(P["hair_hi"], 1.7 * s, a=.55))
    # beard: round the jaw, open for the mouth
    bd = skia.Path()
    bd.addPath(spline([_P(c, s, x_ + dx * k_, y_) for x_, y_, k_ in ((-51, 4, .4), (-50, 34, .5), (-34, 62, .8), (0, 76, 1.1), (34, 62, .8),
                                                                      (50, 34, .5), (51, 4, .4), (43, 22, .7), (30, 32, 1), (0, 27, 1.1),
                                                                      (-30, 32, 1), (-43, 22, .7))], tension=0.4))
    bd.addPath(spline([_P(c, s, x_ + dx * 1.15, y_) for x_, y_ in ((-21, 41), (0, 35), (21, 41), (15, 56), (0, 59), (-15, 56))], tension=0.4))
    bd.setFillType(skia.PathFillType.kEvenOdd)
    cv.drawPath(bd, fill(P["hair"], .94))


Q.HAIR.update({"penny": (_penny_back, _penny_front), "jonah": (_jonah_back, _jonah_front)})


def _torso(cv, c, s, P, dx, by, st, sw):
    if P["kind"] == "overalls":
        L._torso_kid(cv, c, s, dict(P, kind="tee"), dx, by, st, sw)
        bot, col = st.get("bot", 440), P["bib"]
        body = K._torso_shape(c, s, dx, by, bot, sw=sw)
        cv.save()
        cv.clipPath(body, doAntiAlias=True)
        cv.drawPath(rrect(*_P(c, s, dx - 62, 190 + by), 124 * s, 400 * s, 14 * s), fill(col))
        cv.drawRect(skia.Rect.MakeLTRB(*_P(c, s, dx - 170, 318), *_P(c, s, dx + 170, bot + 20)), fill(col))
        cv.restore()
        for sd in (-1, 1):
            cv.drawLine(*_P(c, s, dx + sd * 56, 100 + by), *_P(c, s, dx + sd * 48, 208 + by), stroke(shade(col, .85), 20 * s, cap="butt"))
            cv.drawCircle(*_P(c, s, dx + sd * 48, 208 + by), 8.5 * s, fill("#f6c844"))
        cv.drawPath(rrect(*_P(c, s, dx - 34, 226 + by), 68 * s, 58 * s, 10 * s), stroke(shade(col, .75), 3.4 * s))
    else:
        L._torso_kid(cv, c, s, P, dx, by, st, sw)
    if st.get("pouch"):                 # Jonah's treat pouch, from the second day on
        q = _P(c, s, dx - 74, 330)
        cv.drawLine(*_P(c, s, dx + 70, 100 + by), *q, stroke("#3a2a1e", 9 * s))
        cv.drawPath(rrect(q[0] - 34 * s, q[1] - 10 * s, 68 * s, 70 * s, 14 * s), fill("#c8955a"))
        bone(cv, q[0], q[1] + 26 * s, 0.36 * s, -18)


def bone(cv, x, y, s, rot=0.0, col="#fff6e4"):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-44, -13, 88, 26, 10), fill(col))
        for sx in (-1, 1):
            for sy in (-1, 1):
                cv.drawCircle(sx * 46, sy * 13, 17, fill(col))


def person(cv, x, y, s, st):
    """Penny or Jonah from the waist up, the face centred on (x, y).  st: who, outfit,
    leaves (in her hair), pouch, hl / hr / held, and the face keys of toon_chars"""
    who = st["who"]
    female = SS.CAST[who]["female"]
    P = dict(SS.CAST[who]["P"])
    o = OUTFITS[st.get("outfit") or ("overalls" if who == "penny" else "olive")]
    P.update(o)
    P.update(L._shades(o["top"]))
    if "stripe" not in o:
        P.pop("stripe", None)
    t = st.get("t", 0.0)
    st = dict(st, female=female, age=26)
    st.setdefault("blink", blink_curve(t + (1.1 if female else 0.3), 2.9))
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
    hb, hf = Q.HAIR[who]
    hb(cv, c, s, P, st)
    cv.drawPath(rrect(*_P(c, s, -14 + dx * 0.6, 48), 28 * s, 54 * s, 12 * s), fill(P["skin_sh"]))
    _torso(cv, c, s, P, dx, by, st, sw)
    for sd in (-1, 1):
        if who == "jonah" and sd * turn < 0.35:
            cv.drawPath(ellipse(*_P(c, s, sd * 53 + dx * 0.2, 6), 9 * s, 16 * s), fill(P["skin_sh"]))
    pv = _P(c, s, dx * 0.5, 60)
    with Xf(cv, *pv, rot=st.get("tilt", 0.0)):
        cv.translate(-pv[0], -pv[1])
        C.head(cv, c, s, P, st, female=female)
        if who == "jonah":
            hf(cv, c, s, P, st)
        if st.get("grin", 0) > 0:
            L._grin(cv, c, s, P, st, "")
        elif st.get("mouth", 0) > 0.3:
            L._teeth(cv, c, s, P, st, female, "")
        elif st.get("smile", 0) > 0.35:
            Q._smile(cv, c, s, P, st)
        if who == "penny":
            hf(cv, c, s, P, st)
    B._arms(cv, c, s, P, st, who, dx, by, out)
    out["head"] = c
    return out


# ================================================================= garden things
def leaf(cv, x, y, s, rot=0.0, col="#5a9a48"):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(spline([(0, 14), (-10, 0), (0, -18), (10, 0)], tension=0.35), fill(col))
        cv.drawLine(0, 12, 0, -14, stroke(shade(col, .7), 1.8))


def grass(cv, x0, x1, y, t, seed=0, h=26, n=60, cols=("#6cb24c", "#5aa040", "#86c85e")):
    for i in range(n):
        x = lerp(x0, x1, hash01(i, seed))
        yy = y + 16 * hash01(i, seed + 1)
        hh = h * (.6 + .7 * hash01(i, seed + 2))
        sway = 5 * math.sin(t * 1.8 + x * .01)
        col = cols[i % len(cols)]
        for q in (-6, 0, 6):
            cv.drawPath(poly([(x + q - 3, yy), (x + q + 3, yy), (x + q * 2 + sway, yy - hh * (1 if q == 0 else .72))]), fill(col))


def flower(cv, x, y, s, col, t=0.0):
    sw = 3 * math.sin(t * 1.7 + x)
    cv.drawLine(x, y, x + sw, y - 46 * s, stroke("#4a8a3a", 5 * s))
    for k in range(6):
        cv.drawCircle(x + sw + 11 * s * math.cos(k * 1.05), y - 46 * s + 11 * s * math.sin(k * 1.05), 8 * s, fill(col))
    cv.drawCircle(x + sw, y - 46 * s, 6.5 * s, fill("#ffd84a"))


def tree(cv, x, base, s, t, col="#6fae58", seed=0):
    cv.drawPath(poly([(x - 20 * s, base), (x + 20 * s, base), (x + 12 * s, base - 260 * s), (x - 12 * s, base - 260 * s)]), fill("#8a6242"))
    for k, (dx, dy, r_) in enumerate(((-80, -290, 90), (80, -300, 95), (0, -390, 120), (-50, -350, 90), (60, -370, 90), (0, -280, 90))):
        cv.drawCircle(x + dx * s + 3 * math.sin(t * .9 + k), base + dy * s, r_ * s, fill(shade(col, (.86, .92, 1.1, 1, 1.06, .96)[k])))


def house(cv, x, base, s, t, kind="his", light=0.0):
    """his: blue, a porch, a white door.  hers: yellow, window boxes, a red door"""
    wall, trim, roof, door = (("#7fb0d6", "#ffffff", "#51627c", "#f4f0e6") if kind == "his" else ("#f8d882", "#ffffff", "#b8604a", "#cf4f42"))
    with Xf(cv, x, base, s=s):
        cv.drawRect(skia.Rect.MakeLTRB(-330, -430, 330, 0), fill(wall))
        for k in range(14):
            cv.drawLine(-330, -30 * k, 330, -30 * k, stroke(shade(wall, .9), 3))
        cv.drawRect(skia.Rect.MakeLTRB(150, -700, 210, -520), fill("#c07a5a"))
        cv.drawPath(poly([(-380, -420), (380, -420), (230, -640), (-230, -640)]), fill(roof))
        for k in range(5):
            cv.drawLine(-370 + 30 * k, -435 - 44 * k, 370 - 30 * k, -435 - 44 * k, stroke(shade(roof, .85), 4))
        cv.drawRect(skia.Rect.MakeLTRB(-388, -434, 388, -408), fill(trim))
        cv.drawPath(poly([(-90, -560), (90, -560), (0, -680)]), fill(shade(roof, .9)))
        cv.drawRect(skia.Rect.MakeLTRB(-66, -560, 66, -440), fill(wall))
        for wx, wy, ww, wh in ((-250, -310, 130, 150), (120, -310, 130, 150), (-38, -540, 76, 84)):
            cv.drawRect(skia.Rect.MakeXYWH(wx - 10, wy - 10, ww + 20, wh + 20), fill(trim))
            cv.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), fill(mix("#a8d0e4", "#ffe08a", light), shader=lin(
                (wx, wy), (wx + ww, wy + wh), [mix("#d4ecf6", "#fff0b0", light), mix("#8abcd8", "#ffcf6a", light)])))
            cv.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, stroke(trim, 6))
            cv.drawLine(wx, wy + wh / 2, wx + ww, wy + wh / 2, stroke(trim, 6))
            if kind == "hers" and ww > 100:
                cv.drawRect(skia.Rect.MakeXYWH(wx - 14, wy + wh + 4, ww + 28, 26), fill("#a8583c"))
                for q in range(6):
                    cv.drawCircle(wx + 6 + q * 24, wy + wh - 2 - 6 * (q % 2), 14, fill(("#f07a8a", "#ffffff", "#f8b04a")[q % 3]))
        cv.drawRect(skia.Rect.MakeLTRB(-70, -250, 70, 0), fill(trim))
        cv.drawRect(skia.Rect.MakeLTRB(-56, -238, 56, 0), fill(door))
        cv.drawCircle(38, -112, 7, fill("#d8a83a"))
        if kind == "his":               # the porch, and the book on its table
            cv.drawRect(skia.Rect.MakeLTRB(-360, -28, 360, 0), fill("#d8c8ac"))
            for px in (-340, -110, 110, 340):
                cv.drawRect(skia.Rect.MakeLTRB(px - 9, -408, px + 9, -28), fill(trim))
            cv.drawRect(skia.Rect.MakeLTRB(-300, -96, -170, -84), fill("#a87848"))
            for px in (-286, -184):
                cv.drawRect(skia.Rect.MakeLTRB(px - 4, -84, px + 4, -28), fill("#8a6238"))
            cv.drawPath(rrect(-268, -120, 62, 24, 4), fill("#e8703a"))
            cv.drawRect(skia.Rect.MakeLTRB(-262, -104, -206, -98), fill("#fff8ea"))


GATE = (560, 850)                       # the gate's two posts
FTOP, FBOT = 1080, 1400


def _picket(cv, x, y0, y1, w=44, col="#fbf7ee"):
    cv.drawPath(poly([(x - w / 2, y1), (x - w / 2, y0 + 26), (x, y0), (x + w / 2, y0 + 26), (x + w / 2, y1)]), fill(col, shader=lin(
        (x - w / 2, 0), (x + w / 2, 0), [col, col, shade(col, .84)], [0, .6, 1])))


def fence(cv, t, open_=0.0, latch=None, gap=None, x0=-900, x1=3200, sink=0.0):
    """white pickets, y FTOP..FBOT, with a gate at GATE.  open_: 0..1 the gate swings away
    from us.  latch: 1 = the lock hangs open"""
    if sink >= 1:
        return
    if sink > 0:                        # the whole fence goes down into the ground
        cv.save()
        cv.clipRect(skia.Rect.MakeLTRB(x0, FTOP - 200, x1, FBOT + 6))
        cv.translate(6 * math.sin(t * 60) * (sink < .95), 420 * sink)
        fence(cv, t, open_, latch, gap, x0, x1)
        cv.restore()
        return
    a, b = GATE
    for y in (FTOP + 80, FBOT - 90):
        for xa, xb in ((x0, a), (b, x1)):
            cv.drawRect(skia.Rect.MakeLTRB(xa, y, xb, y + 28), fill("#e6decf"))
    for i in range(int((x1 - x0) / 62)):
        x = x0 + 62 * i
        if a - 34 < x < b + 34 or (gap and gap[0] < x < gap[1]):
            continue
        _picket(cv, x, FTOP + 8 * hash01(i, 5), FBOT)
    k = math.cos(open_ * 1.35)
    cv.save()                           # the gate, hinged on the right post
    cv.translate(b, 0)
    cv.concat(skia.Matrix().setAll(k, 0, 0, -0.30 * open_, 1 - .1 * open_, 130 * open_, 0, 0, 1))
    wd = b - a
    for y in (FTOP + 90, FBOT - 96):
        cv.drawRect(skia.Rect.MakeLTRB(-wd + 14, y, -8, y + 28), fill("#d8cfbe"))
    cv.drawPath(poly([(-wd + 20, FBOT - 70), (-wd + 50, FBOT - 70), (-14, FTOP + 96), (-44, FTOP + 96)]), fill("#d8cfbe"))
    for i in range(4):
        _picket(cv, -wd + 44 + 66 * i, FTOP + 14 + 16 * abs(1.5 - i), FBOT - 14, w=48, col=mix("#fbf7ee", "#dcd6c8", open_ * .6))
    cv.restore()
    for x in (a, b):
        cv.drawPath(rrect(x - 24, FTOP - 34, 48, FBOT - FTOP + 44, 6), fill("#fffdf6", shader=lin((x - 24, 0), (x + 24, 0), [
            "#fffdf6", "#fffdf6", "#d4ccbc"], [0, .55, 1])))
        cv.drawPath(poly([(x - 32, FTOP - 30), (x + 32, FTOP - 30), (x, FTOP - 66)]), fill("#fffdf6"))
    lx, ly = a, FTOP + 116
    cv.drawPath(rrect(lx - 15, ly - 20, 30, 44, 6), fill("#8a93a2"))
    if latch == 0:                      # locked
        cv.drawPath(rrect(lx - 4, ly - 8, 62, 15, 6), fill("#a4acba"))
        with Xf(cv, lx + 34, ly + 4):
            cv.drawPath(rrect(-13, -10, 26, 34, 13), stroke("#c8ced8", 6))
            cv.drawPath(rrect(-18, 10, 36, 32, 6), fill("#e0a83a"))
    elif latch:                         # an open padlock, hanging
        with Xf(cv, lx + 4, ly + 12, rot=8 + 3 * math.sin(t * 2)):
            sh_ = skia.Path()
            sh_.addArc(skia.Rect.MakeLTRB(-10, -14, 14, 18), 170, 230)
            cv.drawPath(sh_, stroke("#c8ced8", 6))
            cv.drawPath(rrect(-16, 10, 32, 30, 6), fill("#e0a83a"))


def sky(cv, tod):
    cols = {"day": ["#79c0ee", "#bfe4f6", "#fdf3d8"], "gold": ["#78b6ec", "#ffe2ba", "#ffcb8c"], "dusk": ["#5a6ab0", "#e89a9a", "#ffc98a"],
            "grey": ["#a4b4c4", "#ccd6dc", "#e8e6dc"]}[tod]
    cv.drawRect(skia.Rect.MakeLTRB(-1600, -1400, 2700, 1200), fill("#fff", shader=lin((0, -100), (0, 1000), cols)))


def cloud(cv, x, y, s, a=.9):
    for dx, dy, r_ in ((-70, 8, 44), (-24, -18, 58), (36, -10, 52), (84, 12, 38)):
        cv.drawCircle(x + dx * s, y + dy * s, r_ * s, fill("#ffffff", a))
    cv.drawPath(rrect(x - 114 * s, y + 4 * s, 236 * s, 46 * s, 23 * s), fill("#ffffff", a))


def lawn(cv, y0, t, tod, seed=0, y1=3200):
    a, b = {"day": ("#9ed468", "#5e9c42"), "gold": ("#b8d060", "#6a9238"), "dusk": ("#8aa85a", "#48703e"), "grey": ("#94bc74", "#5a8850")}[tod]
    cv.drawRect(skia.Rect.MakeLTRB(-1600, y0, 2700, y1), fill(a, shader=lin((0, y0), (0, y0 + 900), [a, b])))
    for k in range(8):
        cv.drawPath(ellipse(-500 + 330 * k + 90 * hash01(k, seed), y0 + 60 + 500 * hash01(k, seed + 1), 200, 20), fill("#ffffff", .07))


def render_yard(Rr, st, t):
    """st: cam, side ('his': his house behind the fence | 'hers'), tod, fence (True), gate
    (0..1 open), latch, far [fn(cv, t): on the far lawn, behind the fence], front [fn: on the
    near lawn], fg [fn: right in front of the lens, soft], fg_blur, blur_bg, light"""
    t = st.get("tw", t)
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    side, tod = st.get("side", "his"), st.get("tod", "day")

    def blur(img, s_):
        return cv2.GaussianBlur(img, (0, 0), s_) if s_ > 0.4 else img
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.6):
        sky(cv, tod)
        for i in range(4):
            cloud(cv, -300 + 470 * i + 12 * t, 190 + 130 * hash01(i, 8), 1.0 + .5 * hash01(i, 9), .85)
    with cam.layer(cv, 0.78):
        for i in range(9):
            tree(cv, -500 + 260 * i, 1010, .8 + .4 * hash01(i, 12), t, ("#7cb866", "#6aa85a", "#8cc070")[i % 3], i)
        house(cv, 640 if side == "his" else 480, 1040, 1.02, t, side, st.get("light", 0.0))
        lawn(cv, 1030, t, tod)
        for i in range(12):
            cv.drawCircle(-260 + 150 * i, 1040, 50 + 20 * hash01(i, 15), fill(("#5e9c48", "#6cac52")[i % 2]))
    img = blur(to_bgr_float(s1), st.get("blur_bg", 2.2))
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 0.92):
        lawn(c2, 1180, t, tod, 3)
        for fn in st.get("far", ()):
            fn(c2, t)
    img = over_premul(img, blur(to_bgra_float(s2), st.get("blur_far", 0.0)))
    s3 = new_surface()
    c3 = s3.getCanvas()
    c3.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c3, 1.0):
        lawn(c3, FBOT - 14, t, tod, 5)
        if st.get("fence", True):
            fence(c3, t, st.get("gate", 0.0), st.get("latch"), sink=st.get("sink", 0.0))
        for i in range(9):
            fx = -330 + 200 * i + 60 * hash01(i, 18)
            if not (GATE[0] - 60 < fx < GATE[1] + 60):
                flower(c3, fx, FBOT + 26, 1.25, ("#ff8a9a", "#ffffff", "#b89af0", "#ffb04a")[i % 4], t)
        grass(c3, -900, 3000, FBOT + 16, t, 6, n=150)
        grass(c3, -900, 2000, FBOT + 300, t, 26, h=34, n=50)
        for fn in st.get("front", ()):
            fn(c3, t)
    img = over_premul(img, to_bgra_float(s3))
    if st.get("fg"):
        s4 = new_surface()
        c4 = s4.getCanvas()
        c4.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(c4, 1.12):
            for fn in st["fg"]:
                fn(c4, t)
        img = over_premul(img, blur(to_bgra_float(s4), st.get("fg_blur", 0.0)))
    if tod in ("gold", "dusk"):
        img = img * __import__("numpy").array([0.93, 0.98, 1.04] if tod == "gold" else [0.95, 0.93, 1.05], "float32")
    return R._finish(img, st, t, cam)


def bush(cv, x, y, s, t, shake=0.0, front=True, seed=0):
    """a round garden bush, its foot on y; front=False: only the darker back half"""
    sh_ = 7 * shake * math.sin(t * 38)
    for ring, (n, r0, col) in enumerate(((16, 1.0, "#3f7a38"), (18, .84, "#4f9244"), (18, .62, "#62a852"))[:3 if front else 1]):
        for i in range(n):
            a = math.pi * (i + .5) / n
            jx = r0 * 330 * math.cos(a) + 24 * (hash01(i, seed + ring) - .5) + sh_
            jy = -r0 * 330 * math.sin(a) + 24 * (hash01(i, seed + ring + 9) - .5)
            cv.drawCircle(x + jx * s, y + jy * s, 74 * s, fill(col))
        cv.drawPath(rrect(x - 330 * r0 * s + sh_, y - 170 * s, 660 * r0 * s, 190 * s, 60 * s), fill(col))
    if front:
        for i in range(90):
            a = math.pi * hash01(i, seed + 31)
            r_ = 370 * math.sqrt(hash01(i, seed + 32))
            leaf(cv, x + (r_ * math.cos(a) + sh_ * 1.4) * s, y - r_ * math.sin(a) * s - 10 * s, 1.5 * s, 360 * hash01(i, seed + 33),
                 ("#76bc60", "#5aa04a", "#8cce72", "#478a3e")[i % 4])


def render_close(Rr, st, t):
    """down in the grass.  st: cam, tod, post (True: the gate post), items [fn], grass (True), bg [fn: soft]"""
    t = st.get("tw", t)
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    tod = st.get("tod", "day")
    with cam.layer(cv, 0.8):
        sky(cv, tod)
        lawn(cv, 820, t, tod)
        for i in range(8):
            cv.drawCircle(-300 + 240 * i, 800, 150, fill(("#6aa856", "#7cb866")[i % 2]))
        for fn in st.get("bg", ()):
            fn(cv, t)
        if st.get("post", True):
            for i in range(16):
                x = -700 + 150 * i
                if not 330 < x < 830:
                    _picket(cv, x, 330, 1180, w=112)
            for y in (560, 960):
                cv.drawRect(skia.Rect.MakeLTRB(-800, y, 330, y + 60), fill("#e6decf"))
                cv.drawRect(skia.Rect.MakeLTRB(850, y, 2000, y + 60), fill("#e6decf"))
    img = cv2.GaussianBlur(to_bgr_float(s1), (0, 0), st.get("blur_bg", 7.0))
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.0):
        lawn(c2, 1200, t, tod)
        grass(c2, -500, 1600, 1215, t, 41, h=70, n=60)
        for fn in st.get("items", ()):
            fn(c2, t)
        if st.get("grass", True):
            grass(c2, -500, 1600, 1530, t, 47, h=110, n=60)
            grass(c2, -500, 1600, 1750, t, 49, h=150, n=50, cols=("#5aa040", "#4e9238", "#74b650"))
    img = over_premul(img, to_bgra_float(s2))
    if tod in ("gold", "dusk"):
        img = img * __import__("numpy").array([0.93, 0.98, 1.04] if tod == "gold" else [0.95, 0.93, 1.05], "float32")
    return R._finish(img, st, t, cam)


def puff(cv, x, y, s, k, seed=0, col="#fff4dc"):
    """a cloud of dust, k 0..1"""
    if not 0 < k < 1:
        return
    for i in range(12):
        a = i * .524 + hash01(i, seed)
        r_ = (60 + 170 * ease_out(k)) * (.5 + .6 * hash01(i, seed + 1))
        cv.drawCircle(x + r_ * math.cos(a) * s, y + r_ * .55 * math.sin(a) * s - 40 * k * s, (46 - 26 * k) * (.6 + .6 * hash01(i, seed + 2)) * s,
                      fill(col, .9 * (1 - k) ** .8, blur=5))


def dust(cv, x, y, s, t, d=1):
    """kicked up behind a running dog"""
    for i in range(7):
        u = (t * 2.4 + i / 7) % 1
        cv.drawCircle(x - d * (60 + 230 * u) * s, y - (12 + 60 * u * hash01(i, 4)) * s, (14 + 28 * u) * s, fill("#fff2d4", .7 * (1 - u), blur=5))


def mug(cv, x, y, s, t, col="#e8703a"):
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(24, -26, 34, 44, 16), stroke(col, 11))
        cv.drawPath(rrect(-36, -44, 72, 88, 14), fill(col, shader=lin((-36, 0), (36, 0), [shade(col, 1.15), col, shade(col, .75)])))
        cv.drawPath(ellipse(0, -42, 34, 9), fill("#5a3420"))
        heart(cv, 0, 6, .36, "#ffffff")
        for k in range(2):
            u = (t * .7 + k * .5) % 1
            cv.drawCircle(-10 + 20 * k + 8 * math.sin(t * 3 + k), -60 - 70 * u, 10 + 8 * u, fill("#ffffff", .5 * (1 - u), blur=5))


def book(cv, x, y, s, rot=0.0):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-84, -112, 172, 228, 10), fill("#a8481c"))
        cv.drawPath(rrect(-90, -116, 172, 228, 10), fill("#e8703a"))
        for i, w_ in enumerate(("DOG", "TRAINING", "FOR LOVE")):
            text(cv, w_, -4, -66 + 40 * i, F_XBOLD, (42, 29, 29)[i], "#fff8ea")
        bone(cv, -4, 72, .7, -12)


def hammer(cv, x, y, s, rot):
    with Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(rrect(-9, -120, 18, 170, 7), fill("#b8793e"))
        cv.drawPath(rrect(-46, -148, 84, 42, 9), fill("#6a7484"))


def woof(cv, x, y, s, k, rot=0.0, txt="WOOF!"):
    if k <= 0:
        return
    with Xf(cv, x, y, s=s * (1 + .4 * math.sin(math.pi * clamp(k)) ) * ease_out(clamp(k * 1.6)), rot=rot):
        text(cv, txt, 0, 0, F_XBOLD, 130, "#ffffff", outline="#2a2a34", ow=26)
        text(cv, txt, 0, 0, F_XBOLD, 130, YELLOW)


# ================================================================= the lock
def lock(cv, x, y, s, t, web=1.0, swing=4.0):
    """the gate's padlock, hanging open: nobody has closed it for a while"""
    with Xf(cv, x, y, s=s):
        cv.drawPath(rrect(-150, -300, 130, 420, 16), fill("#8a93a2", shader=lin((-150, 0), (-20, 0), ["#aab2c0", "#7c8594"])))
        for yy in (-260, 80):
            cv.drawCircle(-85, yy, 13, fill("#5a6272"))
        cv.drawPath(rrect(-60, -150, 190, 56, 22), fill("#a4acba"))
        cv.drawCircle(70, -122, 17, fill("#4a5262"))
        cv.save()
        cv.translate(70, -122)
        cv.rotate(swing * math.sin(t * 2.2) + 7)
        sh_ = skia.Path()
        sh_.moveTo(-6, 0)
        sh_.cubicTo(-40, -90, 96, -90, 74, 40)
        sh_.lineTo(74, 118)
        cv.drawPath(sh_, stroke("#8a93a2", 30, cap="round"))
        cv.drawPath(sh_, stroke("#d8dee8", 20, cap="round"))
        cv.drawPath(rrect(-74, 104, 200, 170, 26), fill("#e0a83a", shader=lin((-74, 104), (126, 274), ["#ffd878", "#e0a83a", "#a87418"])))
        cv.drawCircle(26, 176, 18, fill("#4a3414"))
        cv.drawPath(poly([(18, 182), (34, 182), (40, 228), (12, 228)]), fill("#4a3414"))
        cv.restore()
        if web > 0:                     # and a spider has moved in
            for a_ in range(6):
                an = math.radians(18 + 14 * a_)
                cv.drawLine(-20, -96, -20 + 300 * math.cos(an), -96 + 300 * math.sin(an), stroke("#ffffff", 3, a=.75 * web))
            for r_ in range(1, 6):
                p = skia.Path()
                for a_ in range(6):
                    an = math.radians(18 + 14 * a_)
                    q = (-20 + 52 * r_ * math.cos(an), -96 + 52 * r_ * math.sin(an))
                    p.moveTo(*q) if a_ == 0 else p.quadTo(pq[0] * .5 + q[0] * .5 - 6, pq[1] * .5 + q[1] * .5 - 6, *q)
                    pq = q
                cv.drawPath(p, stroke("#ffffff", 2.6, a=.7 * web))
            sx, sy = 190, 250 + 26 * math.sin(t * 1.3)
            cv.drawLine(190, 60, sx, sy, stroke("#ffffff", 2.4, a=.8 * web))
            for sd in (-1, 1):
                for q in range(4):
                    p = skia.Path()
                    p.moveTo(sx, sy)
                    p.quadTo(sx + sd * 26, sy - 20 + 10 * q, sx + sd * 30, sy + 2 + 11 * q)
                    cv.drawPath(p, stroke("#2a2430", 3.4))
            cv.drawCircle(sx, sy + 4, 14, fill("#3a3242"))
            for sd in (-1, 1):
                cv.drawCircle(sx + sd * 5, sy + 7, 4.4, fill("#ffffff"))
                cv.drawCircle(sx + sd * 5, sy + 8, 2, fill("#000000"))


# ================================================================= his plan
def heart(cv, x, y, s, col="#ff5a6e", a=1.0):
    with Xf(cv, x, y, s=s):
        p = skia.Path()
        p.moveTo(0, 34)
        p.cubicTo(-60, -8, -34, -48, 0, -18)
        p.cubicTo(34, -48, 60, -8, 0, 34)
        cv.drawPath(p, fill(col, a))


def _arrow(cv, a, b, k, col="#e23b3b", bend=60):
    if k <= 0:
        return
    m = ((a[0] + b[0]) / 2 + bend, (a[1] + b[1]) / 2)
    p = skia.Path()
    n = 24
    pts = []
    for i in range(int(n * k) + 1):
        u = i / n
        pts.append(((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * m[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * m[1] + u * u * b[1]))
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    cv.drawPath(p, stroke(col, 13, cap="round"))
    if k > .9:
        an = math.degrees(math.atan2(b[1] - m[1], b[0] - m[0]))
        with Xf(cv, *b, rot=an):
            cv.drawPath(poly([(16, 0), (-26, -24), (-26, 24)]), fill(col))


def render_plan(Rr, st, t):
    """his plan, on the last page of a dog training book.  st: cam, steps (six 0..1: Olive,
    the ball, Waffles, Penny, the heart, him), hands"""
    t = st.get("tw", t)
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    k = [clamp(x) for x in st.get("steps", (1,) * 6)]
    pop = lambda x: ease_out(x) * (1 + .18 * math.sin(math.pi * x))  # noqa: E731
    with cam.layer(cv, 1.0):
        B.wood(cv, "#c89a66")
        with Xf(cv, 540, 980, rot=-1.5):
            cv.drawPath(rrect(-470, -760, 960, 1560, 20), fill("#1a1008", .4, blur=24))
            cv.drawPath(rrect(-480, -780, 960, 1560, 20), fill("#e8703a"))
            cv.drawPath(rrect(-456, -760, 912, 1520, 10), fill("#fff9ea"))
            for i in range(21):
                cv.drawLine(-430, -560 + 62 * i, 430, -560 + 62 * i, stroke("#a8c8e0", 2.4, a=.6))
            text(cv, "THE PLAN", 60, -640, HAND, 130, "#2a3a5a")
            cv.drawLine(-130, -614, 250, -620, stroke("#e23b3b", 8))
        spots = [(250, 640), (790, 690), (290, 1085), (800, 1160), (400, 1500)]
        labels = ["1. Olive", "2. the ball", "3. Waffles", "4. HER", ""]
        for a_, b_, q in (((390, 660), (670, 690), 1), ((690, 770), (430, 1010), 2), ((430, 1110), (620, 1130), 3), ((700, 1330), (530, 1470), 4)):
            _arrow(cv, a_, b_, k[q], bend=0)
        if k[0] > 0:
            with Xf(cv, *spots[0], s=pop(k[0])):
                dog_front(cv, 0, 330, 1.2, dict(who="olive", t=t, body=False, brow=.6, tilt=-6))
        if k[1] > 0:
            with Xf(cv, *spots[1], s=pop(k[1])):
                ball(cv, 0, 0, 86, rot=12)
        if k[2] > 0:
            with Xf(cv, *spots[2], s=pop(k[2])):
                dog_front(cv, 0, 330, 1.2, dict(who="waffles", t=t, body=False, pant=1, tilt=7))
        if k[3] > 0:
            with Xf(cv, *spots[3], s=pop(k[3])):
                cv.save()
                cv.clipPath(ellipse(0, 10, 150, 150), doAntiAlias=True)
                cv.drawCircle(0, 10, 150, fill("#bfe4c8"))
                person(cv, 0, 10, 1.15, dict(who="penny", t=t, smile=.7))
                cv.restore()
                cv.drawCircle(0, 10, 150, stroke("#2a3a5a", 8))
        if k[4] > 0:
            with Xf(cv, *spots[4], s=pop(k[4]) * (1 + .05 * math.sin(t * 7))):
                heart(cv, 0, 0, 3.4)
                text(cv, "coffee?", 0, 14, HAND, 78, "#ffffff")
        for i in range(4):
            x, y = spots[i]
            if k[i] > 0:
                text(cv, labels[i], x, y + (178 if i != 3 else 222), HAND, 78, "#2a3a5a", a=k[i])
    return R._finish(to_bgr_float(s1), st, t, cam)


# ================================================================= the party
def render_party(Rr, st, t):
    """the end card: a summer evening, no fence, two matchmakers in bow ties"""
    t = st.get("tw", t)
    from toon import over_premul
    cam = st.get("cam") or WD.Camera(540, 960, 1.0)
    s1 = new_surface()
    cv = s1.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.8):
        sky(cv, "dusk")
        for i in range(9):
            tree(cv, -500 + 260 * i, 1130, .8 + .4 * hash01(i, 12), t, ("#5a8a5a", "#4c7c52")[i % 2], i)
        house(cv, 120, 1170, .74, t, "hers", 1.0)
        house(cv, 960, 1170, .74, t, "his", 1.0)
        lawn(cv, 1160, t, "dusk")
    img = cv2.GaussianBlur(to_bgr_float(s1), (0, 0), 2.6)
    s2 = new_surface()
    c2 = s2.getCanvas()
    c2.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(c2, 1.0):
        lawn(c2, 1330, t, "dusk", 4)
        for j in range(2):              # fairy lights
            y0 = 560 + 90 * j
            for i in range(-1, 4):
                x0, x1 = i * 400 - 120 * j, i * 400 + 400 - 120 * j
                p = skia.Path()
                p.moveTo(x0, y0)
                p.quadTo((x0 + x1) / 2, y0 + 130, x1, y0)
                c2.drawPath(p, stroke("#4a3a4a", 4))
                for q in range(7):
                    u = (q + .5) / 7
                    yy = y0 + 2 * u * (1 - u) * 130 + 12
                    on = .6 + .4 * math.sin(t * 3 + i + q * 1.7)
                    c2.drawCircle(lerp(x0, x1, u), yy, 26, fill("#ffe08a", .4 * on, blur=9))
                    c2.drawCircle(lerp(x0, x1, u), yy, 9, fill("#fff4c8"))
        grass(c2, -600, 1700, 1350, t, 61, n=90)
        for fn in st.get("items", ()):
            fn(c2, t)
        grass(c2, -600, 1700, 1810, t, 67, h=60, n=70)
    img = over_premul(img, to_bgra_float(s2))
    return R._finish(img * __import__("numpy").array([0.95, 0.95, 1.05], "float32"), st, t, cam)
