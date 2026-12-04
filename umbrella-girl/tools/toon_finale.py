"""New drawings for Part 5 (the finale), in the same vector style.

  leo_back      Leo seen from behind, travelling: denim jacket, hood, backpack,
                arms down; optional closed umbrella (with her note tied to the
                handle) in one hand and half a torn ticket in the other
  suitcase      his rolling suitcase, standing on the floor
  held_by_leo   the navy umbrella held out over someone by a denim sleeve
                coming from off-frame (the mirror of toon_cafe.held_umbrella)
  ticket_tear   a train ticket being torn in half, close up, with his thumbs
  hung_note     her folded note on its red string, for the umbrella in his hand
"""
import math

import skia

import toon_cafe as CF
import toon_chars as C
from toon_gfx import Layer, Xf, ellipse, fill, hash01, lerp, lin, poly, rrect, shade, spline, stroke


def _p(c, s, a, b):
    return C._p(c, s, a, b)


# ----------------------------------------------------------------- Leo from behind
def hung_note(cv, x, y, s, t=0.0, col=None):
    """her small folded note hanging on a red string from point (x, y)"""
    col = col or CF.PAPER["hers"]["col"]
    sw = 4 * math.sin(t * 1.9)
    with Xf(cv, x, y, rot=-6 + sw):
        cv.drawLine(0, 0, 0, 34 * s, stroke("#b3262e", 3.0 * s))
        cv.drawPath(rrect(-26 * s + 5 * s, 34 * s + 6 * s, 56 * s, 40 * s, 3 * s), fill("#000", 0.3, blur=4 * s))
        cv.drawPath(rrect(-26 * s, 34 * s, 56 * s, 40 * s, 3 * s), fill(col))
        cv.drawLine(-22 * s, 54 * s, 26 * s, 54 * s, stroke("#000", 1.4 * s, a=0.15))


def leo_back(cv, x, y, s, st):
    """Leo from behind, face centre at (x, y).  st: t, legs (bool), step (walk
    phase or None), umbrella (closed umbrella in his right hand, screen-right),
    note (her note tied to its handle), ticket (half a ticket in his left hand),
    pack (backpack), wet 0..1, lean (head tilt)."""
    P = C.BOY
    t = st.get("t", 0.0)
    c = (x, y)
    p = lambda a, b: _p(c, s, a, b)  # noqa: E731
    wet = st.get("wet", 0.0)
    breathe = math.sin(2 * math.pi * t / 3.2) * 1.0
    step = st.get("step")
    denim = shade(P["denim"], 1 - 0.18 * wet)
    denim_sh = shade(P["denim_sh"], 1 - 0.18 * wet)
    denim_hi = shade(P["denim_hi"], 1 - 0.18 * wet)

    # legs (from behind: heels of his white trainers)
    if st.get("legs", True):
        for sd in (-1, 1):
            lx = sd * 26
            sw = 0 if step is None else math.sin(2 * math.pi * step + (0 if sd < 0 else math.pi)) * 26
            cv.drawPath(poly([p(lx - 19, 430), p(lx + 19, 430), p(lx + 16 + sw * 0.5, 782), p(lx - 16 + sw * 0.5, 782)]),
                        fill(P["jeans"], shader=lin(p(lx, 430), p(lx, 782), [shade(P["jeans"], 1.1), P["jeans"]])))
            lift = 0 if step is None else max(0.0, math.sin(2 * math.pi * step + (0 if sd < 0 else math.pi))) * 14
            cv.drawPath(rrect(*p(lx - 19 + sw * 0.55, 774 - lift), 38 * s, 44 * s, 12 * s), fill(P["shoes"]))
            cv.drawPath(rrect(*p(lx - 19 + sw * 0.55, 808 - lift), 38 * s, 10 * s, 4 * s), fill("#8c877d"))

    # arms hanging at his sides
    hands = {}
    for sd in (-1, 1):
        sh = p(sd * 106, 126)
        el = p(sd * 124, 270)
        hd = p(sd * 118, 402 + breathe)
        arm = skia.Path()
        arm.moveTo(*sh)
        arm.quadTo(*el, *hd)
        cv.drawPath(arm, stroke(denim_sh, 44 * s))
        cv.drawPath(arm, stroke(denim, 36 * s, shader=lin(sh, hd, [denim_hi, denim])))
        hands[sd] = hd
    # torso: denim jacket
    torso = spline([p(*q) for q in [(-36, 92 + breathe), (-104, 116), (-126, 180), (-128, 446), (128, 446),
                                    (126, 180), (104, 116), (36, 92 + breathe)]], tension=0.4)
    cv.drawPath(torso, fill(denim, shader=lin(p(-120, 100), p(120, 446), [denim_hi, denim, denim_sh], [0, 0.5, 1])))
    for sd in (-1, 1):   # back seams + yoke
        cv.drawLine(*p(sd * 60, 200), *p(sd * 64, 440), stroke(P["stitch"], 1.3 * s, a=0.45))
    cv.drawLine(*p(-110, 196), *p(110, 196), stroke(P["stitch"], 1.3 * s, a=0.45))
    cv.drawPath(rrect(*p(-128, 420), 256 * s, 28 * s, 6 * s), fill(denim_sh))   # waistband
    if wet > 0.2:
        C._wet_patches(cv, c, s, torso)
    # backpack
    if st.get("pack", True):
        pk = P["pack"]
        for sd in (-1, 1):
            cv.drawLine(*p(sd * 70, 108), *p(sd * 82, 150), stroke(shade(pk, 1.3), 16 * s))
        body = rrect(*p(-88, 134), 176 * s, 256 * s, 38 * s)
        cv.drawPath(rrect(*p(-84, 142), 176 * s, 256 * s, 38 * s), fill("#000", 0.35, blur=8 * s))
        cv.drawPath(body, fill(pk, shader=lin(p(-80, 134), p(80, 390), [shade(pk, 1.6), pk])))
        cv.drawPath(rrect(*p(-60, 250), 120 * s, 110 * s, 24 * s), fill(shade(pk, 1.25)))
        cv.drawLine(*p(-52, 262), *p(52, 262), stroke("#6c7280", 2.2 * s, a=0.8))   # zip
        loop = skia.Path()
        loop.moveTo(*p(-18, 136))
        loop.quadTo(*p(0, 116), *p(18, 136))
        cv.drawPath(loop, stroke(shade(pk, 1.5), 6 * s))
        if wet > 0.2:
            cv.save()
            cv.clipPath(body, doAntiAlias=True)
            for i in range(8):
                xx = -80 + 160 * hash01(i, 61)
                cv.drawLine(*p(xx, 140 + 80 * hash01(i, 62)), *p(xx + 3, 300 + 80 * hash01(i, 63)),
                            stroke("#cfe3ff", 2.0 * s, a=0.22 * wet))
            cv.restore()
    # hood bunched over the collar
    hood = P["hood_wet"] if wet > 0.5 else P["hood"]
    cv.drawPath(spline([p(*q) for q in [(-66, 70), (0, 56), (66, 70), (78, 112), (0, 128), (-78, 112)]]),
                fill(hood, shader=lin(p(0, 56), p(0, 128), [shade(hood, 1.1), P["hood_sh"]])))
    # hands, umbrella, ticket
    for sd in (-1, 1):
        hx, hy = hands[sd]
        if sd > 0 and st.get("umbrella"):
            tip = (hx + 34 * s, hy + 420 * s)
            C.umbrella_closed(cv, (hx, hy + 6 * s), tip, s)
            if st.get("note"):
                hung_note(cv, hx - 20 * s, hy + 10 * s, s * 0.9, t)
        if sd < 0 and st.get("ticket"):
            with Xf(cv, hx - 10 * s, hy + 26 * s, rot=-70):
                cv.drawPath(rrect(-34 * s, -16 * s, 68 * s, 32 * s, 3 * s), fill("#efe6cf"))
                cv.drawRect(skia.Rect.MakeXYWH(-34 * s, -16 * s, 68 * s, 7 * s), fill("#b3262e"))
        cv.drawPath(ellipse(hx, hy + 8 * s, 15 * s, 19 * s), fill(P["skin_sh"]))
        cv.drawPath(ellipse(hx - sd * 3 * s, hy + 6 * s, 10 * s, 14 * s), fill(P["skin"], 0.7))
    # neck + head from behind (hair as in the cafe back view, but dry-ish)
    cv.drawPath(rrect(*p(-16, 30), 32 * s, 50 * s, 12 * s), fill(P["skin_sh"]))
    with Xf(cv, *p(0, 0), rot=st.get("lean", 0.0) * 6):
        q = lambda a, b: (a * s, b * s)  # noqa: E731
        for sd in (-1, 1):
            cv.drawPath(ellipse(*q(sd * 52, 6), 9 * s, 15 * s), fill(P["skin_sh"]))
        pts = [(-54, -22), (-56, 14), (-50, 40), (-36, 56), (-22, 50), (-10, 62), (2, 52), (14, 64), (26, 50),
               (38, 58), (48, 38), (56, 10), (54, -24), (40, -58), (0, -76), (-40, -58)]
        hair = spline([q(*a) for a in pts], tension=0.4)
        cv.drawPath(hair, fill(P["hair"], shader=lin(q(0, -76), q(0, 66), [P["hair"], "#1c1f27"])))
        for x0, y0, x1, y1 in [(-30, -50, -24, 30), (-4, -60, 2, 40), (22, -52, 26, 34)]:
            sp = skia.Path()
            sp.moveTo(*q(x0, y0))
            sp.quadTo(*q((x0 + x1) / 2 + 6, (y0 + y1) / 2), *q(x1, y1))
            cv.drawPath(sp, stroke(P["hair_hi"], 2.4 * s, a=0.45, blur=0.6 * s))


# ----------------------------------------------------------------- props
def suitcase(cv, x, floor, s, handle=1.0, col="#2f5f57", tag=True, tilt=0.0):
    """A rolling suitcase standing on the floor, centred on x (character units: s).
    tilt (degrees) leans it on its wheels, as when it is being pulled."""
    w, h = 220 * s, 310 * s
    cv.drawPath(ellipse(x, floor + 2 * s, w * 0.62, 14 * s), fill("#000", 0.4, blur=8 * s))
    if tilt:
        cv.save()
        px = x + (w / 2 - 26 * s) * (1 if tilt > 0 else -1)
        cv.translate(px, floor - 8 * s)
        cv.rotate(tilt)
        cv.translate(-px, -(floor - 8 * s))
        suitcase(cv, x, floor, s, handle, col, tag, 0.0)
        cv.restore()
        return
    x0, y0 = x - w / 2, floor - h - 16 * s
    # telescopic handle
    if handle > 0:
        hh = 190 * s * handle
        for sd in (-1, 1):
            cv.drawLine(x + sd * 52 * s, y0 + 4 * s, x + sd * 52 * s, y0 - hh, stroke("#9aa3ad", 9 * s))
        cv.drawPath(rrect(x - 66 * s, y0 - hh - 16 * s, 132 * s, 26 * s, 12 * s), fill("#1d2126"))
    body = rrect(x0, y0, w, h, 26 * s)
    cv.drawPath(body, fill(col, shader=lin((x0, y0), (x0 + w, y0 + h), [shade(col, 1.25), col, shade(col, 0.75)],
                                           [0, 0.5, 1])))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    for i in range(1, 5):   # moulded ribs
        xx = x0 + w * i / 5
        cv.drawLine(xx, y0 + 18 * s, xx, y0 + h - 18 * s, stroke(shade(col, 0.7), 5 * s, a=0.8))
        cv.drawLine(xx + 4 * s, y0 + 18 * s, xx + 4 * s, y0 + h - 18 * s, stroke(shade(col, 1.35), 2 * s, a=0.6))
    cv.drawRect(skia.Rect.MakeXYWH(x0, y0 + h * 0.48, w, 8 * s), fill(shade(col, 0.6)))   # zip line
    cv.restore()
    for sd in (-1, 1):   # wheels + corner guards
        cv.drawCircle(x + sd * (w / 2 - 26 * s), floor - 8 * s, 12 * s, fill("#15181c"))
        cv.drawPath(rrect(x + sd * (w / 2 - 6 * s) - 14 * s, y0 + h - 40 * s, 28 * s, 34 * s, 8 * s), fill("#1d2126"))
    if tag:   # a yellow luggage tag
        with Xf(cv, x + w / 2 - 30 * s, y0 + 30 * s, rot=14):
            cv.drawLine(0, 0, 0, 30 * s, stroke("#1d2126", 3 * s))
            cv.drawPath(rrect(-18 * s, 28 * s, 36 * s, 52 * s, 6 * s), fill("#e2b23a"))


def held_by_leo(cv, hand, s, tilt=-15.0, t=0.0, rain=1.0, openk=1.0, side=1, size=1.0):
    """Leo, off-frame (side=+1: right, -1: left), holds the open navy umbrella
    out over someone: his denim sleeve and his hand on the handle."""
    P = C.BOY
    hx, hy = hand
    C.umbrella_open(cv, (hx, hy + 4 * s), s, openk=openk, tilt=tilt, t=t, rain=rain, size=size)
    sl = skia.Path()
    sl.moveTo(hx + side * 460 * s, hy + 300 * s)
    sl.quadTo(hx + side * 220 * s, hy + 140 * s, hx, hy)
    cv.drawPath(sl, stroke(P["denim_sh"], 46 * s))
    cv.drawPath(sl, stroke(P["denim"], 38 * s, shader=lin((hx + side * 440 * s, hy), (hx, hy),
                                                         [P["denim_sh"], P["denim_hi"]])))
    cv.drawPath(ellipse(hx, hy, 15 * s, 17 * s), fill(P["skin"]))
    cv.drawPath(ellipse(hx + side * 4 * s, hy + 3 * s, 8 * s, 11 * s), fill(P["skin_sh"], 0.5))


def _tear_edge(w, h, seed=3, n=14, amp=10.0, x=0.0):
    """jagged vertical tear line, top to bottom (ticket-local coords)"""
    pts = []
    for i in range(n + 1):
        yy = -h / 2 + h * i / n
        pts.append((x + (hash01(i, seed) - 0.5) * 2 * amp + 6 * math.sin(i * 1.7), yy))
    return pts


def ticket_tear(cv, cx, cy, w, k, t=0.0, rot=-4.0, day="FRI", time="07:40"):
    """The ticket torn in half in front of the camera.  k 0 = whole, 0..0.6 the
    tear runs down from the top (the halves hinge open), 0.6..1 they come apart."""
    P = C.BOY
    h = w * 0.46
    tx = -w * 0.06                       # where it tears (between ONE WAY and the barcode)
    edge = _tear_edge(w, h, amp=w * 0.012, x=tx)
    run = min(1.0, k / 0.6)               # how far down the tear has run
    apart = max(0.0, (k - 0.6) / 0.4)
    hinge_y = -h / 2 + h * run
    ang = 9 * run + 10 * apart
    sep = w * 0.16 * apart
    shake = 1.5 * math.sin(t * 40) * (1 if 0 < k < 1 else 0)
    with Xf(cv, cx, cy + shake, rot=rot):
        for sd in (-1, 1):
            if sd < 0:
                half = [(-w / 2 - 4, -h / 2 - 4)] + edge + [(-w / 2 - 4, h / 2 + 4)]
            else:
                half = [(w / 2 + 4, -h / 2 - 4)] + edge + [(w / 2 + 4, h / 2 + 4)]
            # still joined below the hinge: clip each half only above it (plus everything when apart)
            cv.save()
            cv.translate(sd * sep, 0)
            cv.translate(tx, hinge_y)
            cv.rotate(sd * ang)
            cv.translate(-tx, -hinge_y)
            clip = skia.Path()
            if apart > 0 or run >= 1.0:
                clip = poly(half)
            else:
                cut = [(x_, y_) for x_, y_ in edge if y_ <= hinge_y] + [(tx, hinge_y)]
                far = -w / 2 - 4 if sd < 0 else w / 2 + 4
                clip = poly([(far, -h / 2 - 4)] + cut + [(tx, hinge_y), (tx, h / 2 + 4), (far, h / 2 + 4)])
            cv.clipPath(clip, doAntiAlias=True)
            CF.train_ticket(cv, 0, 0, w=w, rot=0, day=day, time=time)
            cv.restore()
            # white paper fibres along the torn edge
            if run > 0:
                cv.save()
                cv.translate(sd * sep, 0)
                cv.translate(tx, hinge_y)
                cv.rotate(sd * ang)
                cv.translate(-tx, -hinge_y)
                for i, (ex, ey) in enumerate(edge):
                    if ey > hinge_y + 1:
                        break
                    cv.drawCircle(ex + sd * 2, ey, 2.2 + 1.5 * hash01(i, sd + 7), fill("#fbf7ec", 0.9))
                cv.restore()
        # his hands: thumbs on the front, fingers behind, near the top on each side of the tear
        for sd in (-1, 1):
            gx = tx + sd * (w * 0.2 + sep)
            gy = -h / 2 + h * 0.22
            gx, gy = _rot_about(gx, gy, tx, hinge_y, sd * ang)
            cuff = skia.Path()
            cuff.moveTo(gx + sd * w * 0.08, gy + h * 0.25)
            cuff.quadTo(gx + sd * w * 0.25, gy + h * 0.9, gx + sd * w * 0.5, gy + h * 1.6)
            cv.drawPath(cuff, stroke(P["denim_sh"], w * 0.2))
            cv.drawPath(cuff, stroke(P["denim"], w * 0.17))
            cv.drawPath(ellipse(gx + sd * w * 0.06, gy + h * 0.12, w * 0.075, h * 0.2), fill(P["skin_sh"]))
            with Xf(cv, gx, gy, rot=sd * 25):
                cv.drawPath(rrect(-w * 0.028, -h * 0.17, w * 0.056, h * 0.36, w * 0.028), fill(P["skin"]))
                cv.drawPath(rrect(-w * 0.017, -h * 0.15, w * 0.034, h * 0.1, w * 0.012), fill("#f3d7c4"))
                cv.drawPath(rrect(-w * 0.028, -h * 0.17, w * 0.056, h * 0.36, w * 0.028),
                            stroke(P["skin_dk"], 1.6, a=0.6))


def _rot_about(x, y, ox, oy, deg):
    a = math.radians(deg)
    dx, dy = x - ox, y - oy
    return ox + dx * math.cos(a) - dy * math.sin(a), oy + dx * math.sin(a) + dy * math.cos(a)
