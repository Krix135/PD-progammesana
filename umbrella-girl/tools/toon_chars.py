"""Character puppets for The Umbrella Girl (2D, vector, fully procedural).

Both characters are drawn in a local frame where the head is ~124 units tall
and the origin is the centre of the face.  `s` scales units to pixels, so the
same puppet works for a tiny figure in a wide shot and a full-frame close-up.

Pose state (dict) keys, all optional:
  t       time (s) - drives breathing, hair sway, idle motion
  turn    -1..1 head turn (neg = toward screen-left)
  look    -1..1 eye direction, lookv -1..1 vertical
  blink   0..1 (use blink_curve), smile 0..1, mouth 0..1 (open), brow 0..1 (sad / moved)
  tear    0..1 shine of welling tears
  arms    'down' | 'umbrella' (open, held above) | 'cane' (closed umbrella held)
          | 'phone' | 'chest' | 'pockets' | 'reach'
  open    0..1 umbrella openness when arms == 'umbrella'
  body    draw the body (False for head-only close-ups)
  wet     0..1 how soaked (boy always a bit; Maya in Part 2's rainy days)
  blush   0..1 extra blush, brow_up 0..1 raised brows (surprise)
  apron   (boy) wears the Cafe Lumen apron; ticket (boy) a train ticket in its pocket
  arms    (boy) also 'umbrella' (holds the open umbrella) | 'cane' (closed)
  rim     (colour, strength, side) warm/cool rim light
"""
import math

import skia

from toon_gfx import (ADD, SCREEN, SRC_ATOP, Layer, Xf, bez, blink_curve, clamp, ellipse, fill, hash01,
                      lin, lerp, mix, poly, quad, rad, rgb, rrect, shade, spline, stroke, wobble)

# ----------------------------------------------------------------- palettes
MAYA = dict(
    skin="#f3cdb0", skin_sh="#d9a588", skin_dk="#c08a70", blush="#ee8f8a",
    hair="#3a2219", hair_hi="#73492f", hair_sh="#22130d",
    iris_top="#2b170d", iris_bot="#8a5630", lash="#1d110c", brow="#3b2418",
    lips="#c9726c", mouth="#5a2a26",
    scarf="#d9a12b", scarf_sh="#ad7b18", scarf_hi="#f0c556",
    coat="#b3855a", coat_sh="#8d6440", coat_hi="#cfa275",
    sweater="#efe3cf", sweater_sh="#cfc0a6",
    tote="#d8c7a4", tote_sh="#b5a27e",
    legs="#272c3a", boots="#4a2f22",
)
BOY = dict(
    skin="#e9c09f", skin_sh="#c99a7b", skin_dk="#ad7f62", blush="#e09a8e",
    hair="#121318", hair_hi="#5b6678", hair_sh="#08090b",
    iris_top="#1a120d", iris_bot="#5b3d27", lash="#121014", brow="#16171b",
    lips="#b57466", mouth="#4a2622",
    hood="#80838a", hood_sh="#5c5f66", hood_wet="#53565d",
    denim="#2f4b6e", denim_sh="#213650", denim_hi="#4a6890", stitch="#c9a46a",
    pack="#16181c", jeans="#20263a", shoes="#cfcac0",
)

UMB = dict(canopy="#1f2f5a", canopy_sh="#141f3d", canopy_hi="#3a5190", wood="#c49a6c",
           wood_sh="#8d6640", metal="#9aa3ad")


def _p(c, s, x, y):
    return (x * s + c[0], y * s + c[1])


# ================================================================= EYES
def eye(cv, cx, cy, s, side, P, st, wscale=1.0, female=True):
    """One eye at local (cx, cy). side: -1 screen-left eye, +1 right."""
    blink = st.get("blink", 0.0)
    look = st.get("look", 0.0)
    lookv = st.get("lookv", 0.0)
    smile = st.get("smile", 0.0)
    w = (11.5 if female else 11.0) * wscale
    h = (8.2 if female else 6.4) * (1 - 0.25 * smile)
    openk = 1 - blink
    T = lambda x, y: (cx * s + x * s, cy * s + y * s)  # noqa: E731
    lift = -1.2 * side  # outer corner slightly higher
    if openk < 0.12:
        # closed: a soft downward-curving lash line
        path = quad(T(-w, 0.5), T(0, 4.5 - 10 * smile), T(w, 0.5 + lift * 0.3))
        cv.drawPath(path, stroke(P["lash"], 2.2 * s))
        return
    top = -h * openk
    bot = h * 0.55 * openk
    outer = (w * side, -1.0 + lift)
    inner = (-w * side, 1.2)
    sclera = skia.Path()
    sclera.moveTo(*T(*inner))
    sclera.cubicTo(*T(inner[0] * 0.55, top * 1.15), *T(outer[0] * 0.6, top * 1.2), *T(*outer))
    sclera.cubicTo(*T(outer[0] * 0.6, bot * 1.1), *T(inner[0] * 0.5, bot * 1.15), *T(*inner))
    sclera.close()
    cv.drawPath(sclera, fill("#fbf6f2"))
    # iris + pupil, clipped to the eye
    cv.save()
    cv.clipPath(sclera, doAntiAlias=True)
    ir = (7.2 if female else 6.0) * (0.95 + 0.05 * wscale)
    ix = look * 4.2 + side * 0.6
    iy = 0.6 + lookv * 2.5 - (1 - openk) * 2
    ic = T(ix, iy)
    cv.drawCircle(*ic, ir * s * 1.02, fill(P["lash"]))
    cv.drawCircle(*ic, ir * s * 0.92, fill("#000", shader=lin((ic[0], ic[1] - ir * s), (ic[0], ic[1] + ir * s),
                                                               [P["iris_top"], P["iris_top"], P["iris_bot"]],
                                                               [0, 0.35, 1])))
    cv.drawCircle(*ic, ir * s * 0.45, fill("#0b0605"))
    # lid shadow on the eye
    cv.drawRect(skia.Rect.MakeLTRB(ic[0] - 20 * s, ic[1] - 20 * s, ic[0] + 20 * s, T(0, top * 0.45)[1]),
                fill("#3a2016", 0.35, blur=1.5 * s))
    # highlights
    cv.drawCircle(ic[0] - 2.4 * s, ic[1] - 2.8 * s, 2.0 * s, fill("#ffffff", 0.95))
    cv.drawCircle(ic[0] + 2.6 * s, ic[1] + 2.6 * s, 0.95 * s, fill("#ffffff", 0.8))
    tear = st.get("tear", 0.0)
    if tear > 0:
        cv.drawPath(ellipse(*T(0, bot * 0.75), w * 0.85 * s, 1.6 * s), fill("#ffffff", 0.55 * tear, blur=0.6 * s))
        cv.drawCircle(ic[0] + 3.6 * s, ic[1] + 3.4 * s, 1.5 * s, fill("#ffffff", 0.9 * tear))
    cv.restore()
    # upper lash line (thick, tapered flick at outer corner)
    lash = skia.Path()
    lash.moveTo(*T(inner[0] * 1.02, inner[1] - 0.3))
    lash.cubicTo(*T(inner[0] * 0.55, top * 1.2), *T(outer[0] * 0.6, top * 1.25), *T(outer[0] * 1.05, outer[1] - 0.2))
    cv.drawPath(lash, stroke(P["lash"], (2.6 if female else 2.0) * s))
    if female:
        flick = skia.Path()
        flick.moveTo(*T(outer[0] * 0.9, outer[1] - 1.2))
        flick.quadTo(*T(outer[0] * 1.18, outer[1] - 1.8), *T(outer[0] * 1.3, outer[1] - 3.4))
        cv.drawPath(flick, stroke(P["lash"], 1.6 * s))
    # crease
    cr = skia.Path()
    cr.moveTo(*T(inner[0] * 0.6, top * 1.3 - 1.6))
    cr.quadTo(*T(0, top * 1.55 - 2.4), *T(outer[0] * 0.85, top * 1.05 - 1.8))
    cv.drawPath(cr, stroke(P["skin_dk"], 0.9 * s, a=0.55))
    # lower lid
    lo = skia.Path()
    lo.moveTo(*T(outer[0] * 0.85, outer[1] + 1.4))
    lo.quadTo(*T(0, bot * 1.35), *T(inner[0] * 0.4, bot * 1.0))
    cv.drawPath(lo, stroke(P["skin_dk"], 0.9 * s, a=0.6))


def brow(cv, cx, cy, s, side, P, st, female=True):
    b = st.get("brow", 0.0)
    T = lambda x, y: (cx * s + x * s, cy * s + y * s)  # noqa: E731
    inner = (-side * 10, 1.0 - 3.5 * b)
    outer = (side * 11, 1.8 + 1.0 * b)
    mid = (side * 1.5, -2.6 - 0.6 * b)
    path = skia.Path()
    path.moveTo(*T(*inner))
    path.quadTo(*T(*mid), *T(*outer))
    cv.drawPath(path, stroke(P["brow"], (2.6 if female else 3.6) * s, a=0.9))


# ================================================================= HEAD
def face_outline(s, c, turn, female=True):
    jaw = 1.0 if female else 1.08
    pts = [(-50, -22), (-49, 12), (-40 * jaw, 40), (-19, 60), (0, 65 if female else 67),
           (19, 60), (40 * jaw, 40), (49, 12), (50, -22), (38, -52), (0, -64), (-38, -52)]
    out = []
    for x, y in pts:
        k = 1 - (x / 52.0) ** 2
        x2 = x + turn * 12 * k
        # the side we turn toward gets slimmer
        if x * turn > 0:
            x2 -= turn * 3 * abs(x) / 50
        out.append(_p(c, s, x2, y))
    return spline(out)


def head(cv, c, s, P, st, female=True):
    """Face, features and front hair.  Back hair is drawn separately (behind body)."""
    turn = st.get("turn", 0.0)
    dx = turn * 13
    face = face_outline(s, c, turn, female)
    # base skin + soft shading
    cv.drawPath(face, fill(P["skin"]))
    cv.save()
    cv.clipPath(face, doAntiAlias=True)
    # side shading on the far cheek
    cv.drawPath(ellipse(*_p(c, s, 46 + dx * 0.6 if turn <= 0 else -46 + dx * 0.6, 12), 22 * s, 70 * s),
                fill(P["skin_sh"], 0.55, blur=12 * s))
    # under-fringe shadow
    cv.drawPath(ellipse(*_p(c, s, dx, -38), 60 * s, 16 * s), fill(P["skin_dk"], 0.45, blur=7 * s))
    # cheeks
    if female or st.get("cold", 0) > 0 or st.get("blush", 0) > 0:
        bl = st.get("blush", 0.0)
        a = (0.38 if female else 0.3 * st.get("cold", 0)) + 0.4 * bl
        for sd in (-1, 1):
            cv.drawPath(ellipse(*_p(c, s, sd * 27 + dx, 25), (11 + 5 * bl) * s, (5.5 + 2 * bl) * s),
                        fill(P["blush"], min(a, 0.85), blur=(4 + 2 * bl) * s))
    cv.restore()
    # nose
    nx = dx * 1.25
    nose = skia.Path()
    nose.moveTo(*_p(c, s, nx + 1.5 - turn * 2, 14))
    nose.quadTo(*_p(c, s, nx + 4 + turn * 1, 27), *_p(c, s, nx - 0.5, 30))
    cv.drawPath(nose, stroke(P["skin_dk"], 1.2 * s, a=0.55))
    cv.drawCircle(*_p(c, s, nx - 2.5, 30.5), 0.9 * s, fill(P["skin_dk"], 0.55))
    if not female and st.get("cold", 0) > 0:
        cv.drawPath(ellipse(*_p(c, s, nx + 1, 27), 6 * s, 4 * s), fill(P["blush"], 0.35 * st["cold"], blur=3 * s))
    # freckles (Maya)
    if female:
        for i in range(16):
            sd = -1 if i % 2 else 1
            fx = sd * (12 + 16 * hash01(i, 3)) + dx
            fy = 18 + 10 * hash01(i, 7)
            cv.drawCircle(*_p(c, s, fx, fy), (0.55 + 0.35 * hash01(i, 9)) * s, fill("#b4744f", 0.45))
    # mouth
    mouth(cv, c, s, P, st, dx * 1.15, female)
    # eyes + brows
    for sd in (-1, 1):
        nar = 1 - 0.28 * max(0.0, sd * turn)
        ex = sd * 21.5 * (1 - 0.15 * max(0, sd * turn)) + dx
        eye(cv, c[0] / s + ex, c[1] / s + 6, s, sd, P, st, wscale=nar, female=female)
        brow(cv, c[0] / s + ex - sd * 0.5, c[1] / s - 11 - (2 if female else 0) - 5 * st.get("brow_up", 0.0), s, sd,
             P, st, female)


def mouth(cv, c, s, P, st, mx, female):
    smile = st.get("smile", 0.0)
    op = st.get("mouth", 0.0)
    y = 44 if female else 45
    w = 7.5 + 2.5 * smile
    lift = 2.2 * smile - 0.4
    if op > 0.05:
        m = skia.Path()
        m.moveTo(*_p(c, s, mx - w, y - lift))
        m.quadTo(*_p(c, s, mx, y + 1 + 0.5 * smile), *_p(c, s, mx + w, y - lift))
        m.quadTo(*_p(c, s, mx, y + 1 + 5.5 * op), *_p(c, s, mx - w, y - lift))
        m.close()
        cv.drawPath(m, fill(P["mouth"]))
    path = skia.Path()
    path.moveTo(*_p(c, s, mx - w, y - lift))
    path.quadTo(*_p(c, s, mx, y + 1.6 + 1.5 * smile), *_p(c, s, mx + w, y - lift))
    cv.drawPath(path, stroke(P["mouth"], 1.5 * s, a=0.85))
    # lower lip hint
    cv.drawPath(ellipse(*_p(c, s, mx, y + 4.5 + 3 * op), 5.5 * s, 1.8 * s), fill(P["lips"], 0.35, blur=1.6 * s))


# ----------------------------------------------------------------- Maya's hair
def maya_hair_back(cv, c, s, st):
    P = st.get("pal", MAYA)
    t = st.get("t", 0.0)
    turn = st.get("turn", 0.0)
    sw = wobble(t, 0.35, 1.0, 3.0) + st.get("wind", 0.0) * 6
    dx = turn * 8
    pts = [(-50 + dx, -40), (-66 + dx, -5), (-70, 40), (-74 + sw * 0.5, 85), (-86 + sw, 130), (-70 + sw, 150),
           (-50 + sw, 138), (-30, 120), (30, 120), (50 + sw, 140), (72 + sw, 152), (86 + sw, 128),
           (74 + sw * 0.5, 82), (70, 38), (66 + dx, -5), (50 + dx, -42), (0 + dx, -80)]
    path = spline([_p(c, s, x, y) for x, y in pts])
    cv.drawPath(path, fill(P["hair"], shader=lin(_p(c, s, 0, -80), _p(c, s, 0, 150), [P["hair"], P["hair_sh"]])))


def _lock(cv, c, s, root_l, root_r, tip, bend, paint):
    """A tapered lock of hair from a root edge (two points) to a tip."""
    mx = (root_l[0] + root_r[0]) / 2 + bend
    my = (root_l[1] + tip[1]) / 2
    path = skia.Path()
    path.moveTo(*_p(c, s, *root_l))
    path.cubicTo(*_p(c, s, root_l[0] + bend * 0.6, my), *_p(c, s, tip[0] - bend * 0.2 - 3, tip[1] - 12),
                 *_p(c, s, *tip))
    path.cubicTo(*_p(c, s, tip[0] - bend * 0.1 + 4, tip[1] - 14), *_p(c, s, mx + 6, my - 4), *_p(c, s, *root_r))
    path.close()
    cv.drawPath(path, paint)
    return path


def maya_hair_front(cv, c, s, st):
    P = st.get("pal", MAYA)
    t = st.get("t", 0.0)
    turn = st.get("turn", 0.0)
    dx = turn * 13
    sw = wobble(t, 0.35, 1.0, 2.0) + st.get("wind", 0.0) * 4
    hs = lin(_p(c, s, 0, -84), _p(c, s, 0, 40), [P["hair_hi"], P["hair"], P["hair_sh"]], [0, 0.4, 1])
    hp = fill(P["hair"], shader=hs)
    # smooth skull cap
    cap = [(-55 + dx * 0.4, -6), (-58 + dx * 0.5, -38), (-40 + dx * 0.8, -70), (-4 + dx, -84), (34 + dx, -74),
           (56 + dx * 0.5, -42), (55 + dx * 0.3, -6), (40 + dx * 0.6, -40), (0 + dx, -54), (-40 + dx * 0.6, -40)]
    cv.drawPath(spline([_p(c, s, x, y) for x, y in cap], tension=0.5), hp)
    # face-framing side locks (wavy), in front of the face edges
    for sd in (-1, 1):
        ox = sd * 50 + dx * 0.45
        lock = [(ox - sd * 2, -34), (ox + sd * 5, 0), (ox + sd * 1 + sw * 0.3, 30), (ox + sd * 9 + sw * 0.6, 62),
                (ox + sd * 3 + sw, 96), (ox + sd * 12 + sw, 120), (ox + sd * 19 + sw * 0.8, 92),
                (ox + sd * 21 + sw * 0.5, 56), (ox + sd * 17, 20), (ox + sd * 15, -20), (ox + sd * 8, -50)]
        cv.drawPath(spline([_p(c, s, x, y) for x, y in lock], tension=0.5), hp)
        wv = skia.Path()
        wv.moveTo(*_p(c, s, ox + sd * 9, -10))
        wv.cubicTo(*_p(c, s, ox + sd * 3, 30), *_p(c, s, ox + sd * 16 + sw * 0.5, 60), *_p(c, s, ox + sd * 9 + sw, 100))
        cv.drawPath(wv, stroke(P["hair_sh"], 1.1 * s, a=0.5))
    # side-swept fringe: part on screen-left, locks sweep to screen-right
    px = -20 + dx
    locks = [  # root_l, root_r, tip, bend
        ((px - 2, -80), (px + 16, -78), (52 + dx * 0.7, -14), 16),
        ((px - 4, -80), (px + 10, -80), (34 + dx * 0.9, -20), 12),
        ((px - 6, -79), (px + 6, -80), (16 + dx, -26), 8),
        ((px - 6, -78), (px + 4, -79), (0 + dx, -30), 4),
        ((px + 2, -80), (px - 12, -78), (-30 + dx * 0.8, -36), -6),
        ((px - 2, -78), (px - 18, -74), (-46 + dx * 0.6, -24), -10),
    ]
    for i, (rl, rr, tip, bend) in enumerate(locks):
        tipw = (tip[0] + sw * 0.3, tip[1])
        _lock(cv, c, s, rl, rr, tipw, bend, hp)
        # separation line
        sep = skia.Path()
        sep.moveTo(*_p(c, s, (rl[0] + rr[0]) / 2, -76))
        sep.quadTo(*_p(c, s, (rl[0] + tip[0]) / 2 + bend * 0.7, (rl[1] + tip[1]) / 2), *_p(c, s, tipw[0] - 2, tipw[1] - 4))
        cv.drawPath(sep, stroke(P["hair_sh"], 0.9 * s, a=0.55))
    # anime-style shine band
    sh = skia.Path()
    sh.moveTo(*_p(c, s, -42 + dx, -60))
    sh.quadTo(*_p(c, s, -4 + dx, -76), *_p(c, s, 34 + dx, -62))
    cv.drawPath(sh, stroke(P["hair_hi"], 5 * s, a=0.5, blur=1.5 * s))


# ----------------------------------------------------------------- boy's hair
def boy_hair_back(cv, c, s, st):
    P = BOY
    turn = st.get("turn", 0.0)
    dx = turn * 8
    pts = [(-50 + dx, -30), (-58 + dx, 0), (-54, 30), (-44, 40), (44, 40), (54, 30), (58 + dx, 0),
           (50 + dx, -34), (0 + dx, -80)]
    cv.drawPath(spline([_p(c, s, x, y) for x, y in pts]), fill(P["hair_sh"]))


def boy_hair_front(cv, c, s, st):
    """Wet, clumped black hair hanging over the forehead, dripping."""
    P = BOY
    t = st.get("t", 0.0)
    turn = st.get("turn", 0.0)
    dx = turn * 13
    wet = st.get("wet", 1.0)
    cap = [(-55 + dx * 0.4, 8), (-58 + dx * 0.5, -30), (-40 + dx * 0.8, -68), (-4 + dx, -82), (34 + dx, -72),
           (56 + dx * 0.5, -36), (56 + dx * 0.3, 4)]
    # clumped fringe: pointy wet strands hanging down
    tips = [(50, -6, 8), (40, -14, 18), (30, -4, 26), (18, -12, 22), (8, 0, 30), (-4, -10, 24), (-16, 2, 30),
            (-28, -10, 20), (-38, -2, 16), (-48, -12, 8)]
    fr = list(cap)
    for x, y, L in tips:
        fr.append((x + dx, y + L * 0.2 * wet))
        fr.append((x - 5 + dx, y - 14))
    hs = lin(_p(c, s, 0, -82), _p(c, s, 0, 30), [P["hair"], P["hair"], "#1c1f27"], [0, 0.6, 1])
    cv.drawPath(spline([_p(c, s, x, y) for x, y in fr], tension=0.35), fill(P["hair"], shader=hs))
    # wet sheen streaks
    for i, (x0, y0, x1, y1) in enumerate([(-34, -64, -14, -30), (-6, -74, 6, -34), (20, -70, 32, -30),
                                          (40, -56, 46, -20)]):
        p = skia.Path()
        p.moveTo(*_p(c, s, x0 + dx, y0))
        p.quadTo(*_p(c, s, (x0 + x1) / 2 + dx + 4, (y0 + y1) / 2), *_p(c, s, x1 + dx, y1))
        cv.drawPath(p, stroke(P["hair_hi"], 2.2 * s, a=0.5 * wet, blur=0.6 * s))
    # drips forming at the strand tips and falling
    if wet > 0.3:
        for i, (x, y, L) in enumerate(tips[1:-1:2]):
            ph = hash01(i, 41)
            period = 1.3 + ph
            u = ((t + ph * 3) % period) / period
            tx, ty = x + dx, y + L * 0.2 * wet + 2
            if u < 0.7:
                r = 1.2 + 1.6 * (u / 0.7)
                cv.drawPath(ellipse(*_p(c, s, tx, ty + r), r * s * 0.85, r * s * 1.15), fill("#cfe3ff", 0.75))
                cv.drawCircle(*_p(c, s, tx - r * 0.3, ty + r * 0.6), r * 0.35 * s, fill("#ffffff", 0.9))
            else:
                v = (u - 0.7) / 0.3
                yy = ty + 3 + v * v * 120
                cv.drawPath(ellipse(*_p(c, s, tx, yy), 1.4 * s, 3.2 * s), fill("#cfe3ff", 0.7 * (1 - v)))


# ================================================================= UMBRELLA
def umbrella_closed(cv, base, tip, s, wood_hook=True):
    """Closed umbrella from handle point `base` to ferrule `tip` (pixel coords)."""
    P = UMB
    bx, by = base
    tx, ty = tip
    L = math.hypot(tx - bx, ty - by)
    ang = math.degrees(math.atan2(ty - by, tx - bx))
    with Xf(cv, bx, by, rot=ang):
        # handle (J hook) behind the hand
        hook = skia.Path()
        hook.moveTo(0, 0)
        hook.lineTo(-0.02 * L, 0)
        hook.cubicTo(-0.12 * L, 0, -0.14 * L, -0.09 * L, -0.08 * L, -0.1 * L)
        cv.drawPath(hook, stroke(P["wood"], 0.028 * L))
        cv.drawPath(hook, stroke("#e7c49a", 0.009 * L, a=0.6))
        # shaft
        cv.drawLine(0, 0, L, 0, stroke(P["metal"], 0.012 * L))
        # folded canopy: teardrop from ~0.28L to L
        c0, c1 = 0.26 * L, 0.97 * L
        wmax = 0.058 * L
        fold = skia.Path()
        fold.moveTo(c0, 0)
        fold.cubicTo(c0 + 0.1 * L, -wmax * 1.2, c1 - 0.35 * L, -wmax * 0.9, c1, -0.004 * L)
        fold.lineTo(c1, 0.004 * L)
        fold.cubicTo(c1 - 0.35 * L, wmax * 0.9, c0 + 0.1 * L, wmax * 1.25, c0, 0)
        fold.close()
        cv.drawPath(fold, fill(P["canopy"], shader=lin((0, -wmax), (0, wmax),
                                                       [P["canopy_hi"], P["canopy"], P["canopy_sh"]])))
        for k in (-0.4, 0.15, 0.6):
            fl = skia.Path()
            fl.moveTo(c0 + 0.08 * L, k * wmax)
            fl.quadTo(c0 + 0.35 * L, k * wmax * 1.1, c1 - 0.04 * L, k * wmax * 0.1)
            cv.drawPath(fl, stroke(P["canopy_sh"], 0.006 * L, a=0.8))
        # strap
        cv.drawPath(rrect(c0 + 0.24 * L, -wmax * 1.05, 0.05 * L, wmax * 2.1, 0.01 * L), fill(P["canopy_sh"]))
        cv.drawCircle(c0 + 0.265 * L, 0, 0.012 * L, fill("#c8ccd2"))
        # ferrule
        cv.drawLine(c1, 0, L * 1.04, 0, stroke("#c8ccd2", 0.012 * L))


def umbrella_open(cv, hand, s, openk=1.0, tilt=0.0, t=0.0, size=1.0, rain=0.0):
    """Open umbrella held at `hand` (pixels), canopy above.  openk 0..1 animates
    the opening.  size in head-units * s."""
    P = UMB
    R = 185 * s * size                      # canopy radius
    shaft = 300 * s * size
    hx, hy = hand
    with Xf(cv, hx, hy, rot=tilt):
        top = (0, -shaft - 0.42 * R * (0.4 + 0.6 * openk))
        cv.drawLine(0, 0, 0, top[1], stroke(P["metal"], 2.0 * s * size))
        # handle under the hand
        hk = skia.Path()
        hk.moveTo(0, 0)
        hk.lineTo(0, 10 * s * size)
        hk.cubicTo(0, 22 * s * size, -14 * s * size, 22 * s * size, -14 * s * size, 12 * s * size)
        cv.drawPath(hk, stroke(P["wood"], 5.5 * s * size))
        # canopy: dome with scalloped rim; openness narrows it and lifts the rim
        wr = R * (0.18 + 0.82 * openk)
        rim_y = -shaft + (1 - openk) * 0.55 * R
        dome_h = 0.48 * R * (0.35 + 0.65 * openk)
        ny = top[1]
        n = 8
        dome = skia.Path()
        dome.moveTo(-wr, rim_y)
        dome.cubicTo(-wr * 0.95, ny + dome_h * 0.15, -wr * 0.45, ny, 0, ny)
        dome.cubicTo(wr * 0.45, ny, wr * 0.95, ny + dome_h * 0.15, wr, rim_y)
        # scallops back along the rim
        for i in range(n, 0, -1):
            x1 = -wr + 2 * wr * (i - 1) / n
            xm = -wr + 2 * wr * (i - 0.5) / n
            dome.quadTo(xm, rim_y - 0.07 * R * openk, x1, rim_y)
        dome.close()
        cv.drawPath(dome, fill(P["canopy"], shader=lin((-wr, ny), (wr, rim_y),
                                                       [P["canopy_hi"], P["canopy"], P["canopy_sh"]],
                                                       [0, 0.45, 1])))
        # ribs / panel seams
        for i in range(1, n):
            xr = -wr + 2 * wr * i / n
            rib = skia.Path()
            rib.moveTo(0, ny + 2)
            rib.quadTo(xr * 0.7, ny + dome_h * 0.25, xr, rim_y)
            cv.drawPath(rib, stroke(P["canopy_sh"], 1.4 * s * size, a=0.9))
        # specular sheen of wet nylon
        sh = skia.Path()
        sh.moveTo(-wr * 0.7, rim_y - dome_h * 0.35)
        sh.quadTo(-wr * 0.45, ny + dome_h * 0.08, -wr * 0.05, ny + dome_h * 0.05)
        cv.drawPath(sh, stroke("#9db4ff", 4.5 * s * size, a=0.35 * openk, blur=2 * s * size))
        # tip
        cv.drawLine(0, ny, 0, ny - 10 * s * size, stroke("#c8ccd2", 2.2 * s * size))
        # rain bouncing off the canopy and dripping from the rim
        if rain > 0 and openk > 0.8:
            for i in range(int(14 * rain)):
                ph = hash01(i, 77)
                u = ((t * 2.2 + ph * 5) % 1.0)
                x = (-0.9 + 1.8 * hash01(i, 5)) * wr
                yb = ny + dome_h * 0.15 + (abs(x) / wr) ** 2 * (rim_y - ny) * 0.9
                if u < 0.35:
                    v = u / 0.35
                    cv.drawCircle(x + v * 8 * s * (1 if i % 2 else -1), yb - math.sin(math.pi * v) * 9 * s,
                                  1.1 * s, fill("#d8e6ff", 0.6 * (1 - v)))
            for i in range(n + 1):
                ph = hash01(i, 99)
                u = ((t * 1.3 + ph * 3) % 1.0)
                x = -wr + 2 * wr * i / n
                cv.drawLine(x, rim_y + u * 160 * s, x + 0.5 * s, rim_y + u * 160 * s + 9 * s,
                            stroke("#d8e6ff", 1.4 * s, a=0.5 * (1 - u)))


# ================================================================= MAYA
def maya(cv, x, y, s, st):
    """Draw Maya with her face centre at pixel (x, y), s = px per unit."""
    P = MAYA
    t = st.get("t", 0.0)
    c = (x, y)
    body = st.get("body", True)
    arms = st.get("arms", "down")
    breathe = math.sin(2 * math.pi * t / 3.6) * 1.2
    turn = st.get("turn", 0.0)
    bt = turn * 0.35
    st = dict(st)
    st.setdefault("blink", blink_curve(t, 1.3))
    wet = st.get("wet", 0.0)
    if wet > 0:
        P = dict(MAYA)
        for k in ("hair", "hair_hi", "hair_sh"):
            P[k] = shade(MAYA[k], 1 - 0.35 * wet)
        P["hair_hi"] = mix(P["hair_hi"], "#8fa6c8", 0.35 * wet)
        for k in ("coat", "coat_sh", "coat_hi", "scarf", "scarf_sh", "scarf_hi"):
            P[k] = shade(MAYA[k], 1 - 0.22 * wet)
    st["pal"] = P

    maya_hair_back(cv, c, s, st)
    if body:
        _maya_body(cv, c, s, st, breathe, bt, arms)
    else:
        _maya_shoulders(cv, c, s, st, breathe, bt)
    # neck shadow is part of body; head on top
    head(cv, c, s, P, st, female=True)
    maya_hair_front(cv, c, s, st)
    if wet > 0.3:
        _maya_wet(cv, c, s, st, wet)
    if body and arms in ("umbrella", "cane", "phone", "chest", "reach", "hold"):
        _maya_arms_front(cv, c, s, st, breathe, bt, arms)
    rim = st.get("rim")
    if rim:
        _rim(cv, c, s, rim, body)


def _maya_wet(cv, c, s, st, wet):
    """Drops gathering at the tips of her wet hair and running down her cheek."""
    t = st.get("t", 0.0)
    turn = st.get("turn", 0.0)
    dx = turn * 13 * 0.45
    tips = [(-62, 118), (-44, 96), (60, 118), (46, 100), (-30, -26), (20, -28)]
    for i, (x, y) in enumerate(tips):
        ph = hash01(i, 141)
        period = 1.2 + ph
        u = ((t + ph * 3) % period) / period
        tx, ty = x + dx, y
        if u < 0.7:
            r = 1.0 + 1.5 * (u / 0.7)
            cv.drawPath(ellipse(*_p(c, s, tx, ty + r), r * s * 0.85, r * s * 1.15), fill("#cfe3ff", 0.7 * wet))
            cv.drawCircle(*_p(c, s, tx - r * 0.3, ty + r * 0.6), r * 0.35 * s, fill("#ffffff", 0.85 * wet))
        else:
            v = (u - 0.7) / 0.3
            cv.drawPath(ellipse(*_p(c, s, tx, ty + 3 + v * v * 110), 1.3 * s, 3.0 * s), fill("#cfe3ff", 0.65 * (1 - v)))
    # a drop running down her cheek
    u = (t * 0.3 + 0.2) % 1.0
    p0 = _p(c, s, -34 + turn * 10, 0 + u * 50)
    cv.drawLine(*p0, p0[0], p0[1] + 7 * s, stroke("#ffffff", 1.1 * s, a=0.3 * wet * (1 - u)))


def _apron(cv, c, s, by=0.0, bottom=470, k=1.0, ticket=0.0):
    """Cafe Lumen apron: dark brown bib with a neck strap, pocket, pen and name tag.
    ticket > 0: a folded train ticket sticks out of the pocket (Part 3)."""
    ap, ap_sh = "#3b2a22", "#2a1d17"
    for sd in (-1, 1):
        cv.drawLine(*_p(c, s, sd * 22, 64), *_p(c, s, sd * 44 * k, 150 + by), stroke(ap_sh, 7 * s))
    bib = spline([_p(c, s, x, y) for x, y in [(-48 * k, 148 + by), (48 * k, 148 + by), (56 * k, 250),
                                               (96 * k, 320), (100 * k, bottom), (-100 * k, bottom),
                                               (-96 * k, 320), (-56 * k, 250)]], tension=0.3)
    cv.drawPath(bib, fill(ap, shader=lin(_p(c, s, 0, 150), _p(c, s, 0, bottom), [shade(ap, 1.2), ap, ap_sh])))
    cv.drawPath(bib, stroke("#1c130f", 1.6 * s, a=0.7))
    # stitching, chest pocket with a navy pen, name tag
    if ticket > 0:
        with Xf(cv, *_p(c, s, 20 * k, 194 + by), rot=-9):
            cv.drawPath(rrect(-8 * s, -26 * s * ticket, 26 * s, 30 * s, 1.5 * s), fill("#efe6cf"))
            cv.drawRect(skia.Rect.MakeXYWH(-8 * s, -26 * s * ticket, 26 * s, 6 * s), fill("#b3262e"))
            cv.drawLine(-4 * s, -14 * s * ticket, 14 * s, -14 * s * ticket, stroke("#2a2a2a", 1.2 * s, a=0.7))
    cv.drawPath(rrect(*_p(c, s, 10 * k, 190 + by), 36 * s * k, 30 * s, 3 * s), stroke("#6a5040", 1.2 * s, a=0.8))
    cv.drawLine(*_p(c, s, 30 * k, 176 + by), *_p(c, s, 31 * k, 200 + by), stroke("#1c2f6b", 4.5 * s))
    cv.drawCircle(*_p(c, s, 30 * k, 176 + by), 2.4 * s, fill("#c8ccd2"))
    cv.drawPath(rrect(*_p(c, s, -44 * k, 180 + by), 30 * s * k, 16 * s, 3 * s), fill("#efe6d2"))
    cv.drawLine(*_p(c, s, -36 * k, 184 + by), *_p(c, s, -36 * k, 192 + by), stroke("#1c2f6b", 1.6 * s))
    cv.drawLine(*_p(c, s, -36 * k, 192 + by), *_p(c, s, -31 * k, 192 + by), stroke("#1c2f6b", 1.6 * s))
    cv.drawLine(*_p(c, s, -90 * k, 330), *_p(c, s, 90 * k, 330), stroke("#6a5040", 1.0 * s, a=0.5))


def _rim(cv, c, s, rim, body):
    col, k, side = rim
    with Layer(cv, alpha=k, blend=ADD):
        cv.drawPath(ellipse(*_p(c, s, side * 52, -10), 8 * s, 60 * s), fill(col, 0.5, blur=6 * s))
        if body:
            cv.drawPath(ellipse(*_p(c, s, side * 88, 300), 8 * s, 220 * s), fill(col, 0.35, blur=8 * s))


def _maya_shoulders(cv, c, s, st, breathe, bt):
    """Head-and-shoulders version for close-ups (coat collar + scarf)."""
    P = st.get("pal", MAYA)
    dx = bt * 10
    by = breathe
    cv.drawPath(rrect(*_p(c, s, -13 + dx * 0.6, 50), 26 * s, 50 * s, 10 * s), fill(P["skin_sh"]))
    coat = spline([_p(c, s, x, y) for x, y in [(-30 + dx, 92 + by), (-80 + dx, 112 + by), (-108 + dx, 160),
                                                (-122 + dx, 330), (122 + dx, 330), (108 + dx, 160),
                                                (80 + dx, 112 + by), (30 + dx, 92 + by)]])
    cv.drawPath(coat, fill(P["coat"], shader=lin(_p(c, s, 0, 100), _p(c, s, 0, 320), [P["coat_hi"], P["coat_sh"]])))
    # sweater V and lapels
    cv.drawPath(poly([_p(c, s, -30 + dx, 100 + by), _p(c, s, 30 + dx, 100 + by), _p(c, s, 6 + dx, 320),
                      _p(c, s, -6 + dx, 320)]), fill(P["sweater"]))
    for sd in (-1, 1):
        cv.drawPath(poly([_p(c, s, sd * 30 + dx, 98 + by), _p(c, s, sd * 64 + dx, 116 + by),
                          _p(c, s, sd * 30 + dx, 230), _p(c, s, sd * 8 + dx, 320)]), fill(P["coat_sh"], 0.9))
    _scarf(cv, c, s, dx, by, st)


def _scarf(cv, c, s, dx, by, st):
    P = st.get("pal", MAYA)
    t = st.get("t", 0.0)
    sw = wobble(t, 0.3, 4.0, 2.0)
    wrap = spline([_p(c, s, x, y) for x, y in [(-46 + dx, 70 + by), (-10 + dx, 82 + by), (40 + dx, 66 + by),
                                                (54 + dx, 92 + by), (40 + dx, 118 + by), (0 + dx, 124 + by),
                                                (-44 + dx, 116 + by), (-56 + dx, 92 + by)]])
    sh = lin(_p(c, s, 0, 66), _p(c, s, 0, 126), [P["scarf_hi"], P["scarf"], P["scarf_sh"]])
    cv.drawPath(wrap, fill(P["scarf"], shader=sh))
    # hanging end
    end = spline([_p(c, s, x, y) for x, y in [(-30 + dx, 104 + by), (-6 + dx, 108 + by), (-4 + dx + sw * 0.4, 200),
                                               (-10 + dx + sw, 236), (-34 + dx + sw, 232), (-34 + dx + sw * 0.4, 190)]])
    cv.drawPath(end, fill(P["scarf"], shader=lin(_p(c, s, -30, 110), _p(c, s, -10, 236),
                                                  [P["scarf"], P["scarf_sh"]])))
    # knit ribs
    cv.save()
    cv.clipPath(wrap, doAntiAlias=True)
    for i in range(-10, 11):
        xx = i * 5.5 + dx
        cv.drawLine(*_p(c, s, xx, 60), *_p(c, s, xx + 3, 130), stroke(P["scarf_sh"], 1.2 * s, a=0.45))
    cv.restore()
    cv.save()
    cv.clipPath(end, doAntiAlias=True)
    for i in range(-6, 2):
        xx = i * 5 + dx + sw * 0.5
        cv.drawLine(*_p(c, s, xx, 100), *_p(c, s, xx + 2, 240), stroke(P["scarf_sh"], 1.2 * s, a=0.45))
    cv.restore()
    # fringe
    for i in range(6):
        fx = -32 + i * 4.8 + dx + sw
        cv.drawLine(*_p(c, s, fx, 232), *_p(c, s, fx + 0.5 * sw, 248), stroke(P["scarf_sh"], 1.6 * s))


def _maya_body(cv, c, s, st, breathe, bt, arms):
    P = st.get("pal", MAYA)
    t = st.get("t", 0.0)
    dx = bt * 10
    by = breathe
    step = st.get("step", None)        # walk cycle phase (None = standing)
    # legs + boots
    for sd in (-1, 1):
        lx = sd * 22 + dx * 0.3
        sway = 0
        if step is not None:
            sway = math.sin(2 * math.pi * step + (0 if sd < 0 else math.pi)) * 26
        leg = poly([_p(c, s, lx - 15, 520), _p(c, s, lx + 15, 520), _p(c, s, lx + 12 + sway * 0.6, 760),
                    _p(c, s, lx - 12 + sway * 0.6, 760)])
        cv.drawPath(leg, fill(P["legs"]))
        boot = spline([_p(c, s, lx - 14 + sway * 0.6, 730), _p(c, s, lx + 14 + sway * 0.6, 730),
                       _p(c, s, lx + 16 + sway * 0.7, 800), _p(c, s, lx + 26 * sd + sway * 0.8, 818),
                       _p(c, s, lx - 16 + sway * 0.7, 820)], tension=0.3)
        cv.drawPath(boot, fill(P["boots"]))
    # neck
    cv.drawPath(rrect(*_p(c, s, -12 + dx * 0.6, 50), 24 * s, 50 * s, 10 * s), fill(P["skin_sh"]))
    # coat (long, A-line), arms down or bent
    coat = spline([_p(c, s, x, y) for x, y in [(-28 + dx, 92 + by), (-84 + dx, 118 + by), (-96 + dx, 170),
                                                (-92 + dx, 330), (-100 + dx * 0.5, 540), (100 + dx * 0.5, 540),
                                                (92 + dx, 330), (96 + dx, 170), (84 + dx, 118 + by),
                                                (28 + dx, 92 + by)]], tension=0.45)
    cv.drawPath(coat, fill(P["coat"], shader=lin(_p(c, s, -90, 100), _p(c, s, 90, 540),
                                                  [P["coat_hi"], P["coat"], P["coat_sh"]], [0, 0.4, 1])))
    # sweater, lapels, belt, buttons
    cv.drawPath(poly([_p(c, s, -26 + dx, 100 + by), _p(c, s, 26 + dx, 100 + by), _p(c, s, 6 + dx, 300),
                      _p(c, s, -6 + dx, 300)]), fill(P["sweater"]))
    for sd in (-1, 1):
        cv.drawPath(poly([_p(c, s, sd * 26 + dx, 96 + by), _p(c, s, sd * 58 + dx, 112 + by),
                          _p(c, s, sd * 22 + dx, 230), _p(c, s, sd * 4 + dx, 300)]), fill(P["coat_sh"], 0.85))
    cv.drawPath(rrect(*_p(c, s, -94 + dx, 318), 188 * s, 16 * s, 4 * s), fill(P["coat_sh"]))
    cv.drawLine(*_p(c, s, 2 + dx, 300), *_p(c, s, 2 + dx * 0.5, 540), stroke(P["coat_sh"], 1.6 * s))
    for i in range(3):
        cv.drawCircle(*_p(c, s, 12 + dx, 360 + i * 55), 3.2 * s, fill("#5b3d22"))
    # tote bag on her right shoulder (screen-left)
    cv.drawLine(*_p(c, s, -60 + dx, 112), *_p(c, s, -100 + dx, 380), stroke(P["tote_sh"], 6 * s))
    cv.drawPath(rrect(*_p(c, s, -146 + dx, 360), 74 * s, 96 * s, 8 * s), fill(P["tote"]))
    cv.drawPath(rrect(*_p(c, s, -146 + dx, 360), 74 * s, 14 * s, 6 * s), fill(P["tote_sh"]))
    # sleeves (behind-front decided by pose)
    if arms in ("down",):
        for sd in (-1, 1):
            sx = sd * 88 + dx
            sl = spline([_p(c, s, sx - sd * 4, 124), _p(c, s, sx + sd * 18, 150), _p(c, s, sx + sd * 22, 300),
                         _p(c, s, sx + sd * 14, 410), _p(c, s, sx - sd * 12, 410), _p(c, s, sx - sd * 16, 260)],
                        tension=0.4)
            cv.drawPath(sl, fill(P["coat"], shader=lin(_p(c, s, sx, 120), _p(c, s, sx, 410),
                                                       [P["coat_hi"], P["coat_sh"]])))
            cv.drawPath(ellipse(*_p(c, s, sx + sd * 2, 428), 13 * s, 17 * s), fill(P["skin"]))
    else:
        # the left (screen-right) arm hangs down; the right arm is drawn in front by _maya_arms_front
        sd = 1
        sx = sd * 88 + dx
        sl = spline([_p(c, s, sx - sd * 4, 124), _p(c, s, sx + sd * 18, 150), _p(c, s, sx + sd * 22, 300),
                     _p(c, s, sx + sd * 14, 410), _p(c, s, sx - sd * 12, 410), _p(c, s, sx - sd * 16, 260)],
                    tension=0.4)
        if arms != "umbrella2":
            cv.drawPath(sl, fill(P["coat"], shader=lin(_p(c, s, sx, 120), _p(c, s, sx, 410),
                                                       [P["coat_hi"], P["coat_sh"]])))
            cv.drawPath(ellipse(*_p(c, s, sx + sd * 2, 428), 13 * s, 17 * s), fill(P["skin"]))
    _scarf(cv, c, s, dx, by, st)


def _maya_arms_front(cv, c, s, st, breathe, bt, arms):
    """Her right arm (screen-left) bent forward: holding the umbrella, phone etc."""
    P = st.get("pal", MAYA)
    dx = bt * 10
    t = st.get("t", 0.0)
    shoulder = _p(c, s, -84 + dx, 132)
    if arms == "umbrella":
        hand = _p(c, s, -46 + dx, 200 + breathe)
        elbow = _p(c, s, -96 + dx, 270)
    elif arms == "cane":
        hand = _p(c, s, -70 + dx, 300 + breathe)
        elbow = _p(c, s, -104 + dx, 250)
    elif arms == "phone":
        hand = _p(c, s, -16 + dx, 230 + breathe)
        elbow = _p(c, s, -96 + dx, 300)
    elif arms == "chest":
        hand = _p(c, s, 0 + dx, 150 + breathe)
        elbow = _p(c, s, -80 + dx, 270)
    elif arms == "reach":
        hand = _p(c, s, -150 + dx, 330)
        elbow = _p(c, s, -128 + dx, 250)
    else:  # hold (closed umbrella in front, both look)
        hand = _p(c, s, -40 + dx, 300 + breathe)
        elbow = _p(c, s, -100 + dx, 280)
    sleeve = skia.Path()
    sleeve.moveTo(*shoulder)
    sleeve.lineTo(*elbow)
    sleeve.lineTo(*hand)
    cv.drawPath(sleeve, stroke(P["coat_sh"], 38 * s))
    cv.drawPath(sleeve, stroke(P["coat"], 32 * s, shader=lin(shoulder, hand, [P["coat_hi"], P["coat"]])))
    if arms == "umbrella":
        umbrella_open(cv, (hand[0], hand[1] + 4 * s), s, openk=st.get("open", 1.0), tilt=st.get("tilt", 7),
                      t=t, size=st.get("usize", 1.0), rain=st.get("urain", 0.0))
    elif arms in ("cane", "hold"):
        tip = (hand[0] + st.get("tipdx", 30) * s, hand[1] + 420 * s)
        umbrella_closed(cv, (hand[0], hand[1] + 6 * s), tip, s)
    elif arms == "phone":
        ph = rrect(hand[0] - 13 * s, hand[1] - 50 * s, 28 * s, 52 * s, 5 * s)
        cv.drawPath(ph, fill("#1b1d22"))
        cv.drawPath(rrect(hand[0] - 11 * s, hand[1] - 47 * s, 24 * s, 45 * s, 4 * s), fill("#9fc4ff"))
        # screen glow on her face
        with Layer(cv, blend=ADD, alpha=0.35):
            cv.drawCircle(*_p(c, s, 0, 40), 70 * s, fill("#5c86ff", shader=rad(_p(c, s, 0, 60), 90 * s,
                                                                              [(92, 134, 255, 0.6),
                                                                               (92, 134, 255, 0.0)])))
    cv.drawPath(ellipse(hand[0], hand[1], 13 * s, 15 * s), fill(P["skin"]))
    cv.drawPath(ellipse(hand[0] - 4 * s, hand[1] + 2 * s, 7 * s, 10 * s), fill(P["skin_sh"], 0.5))


# ================================================================= BOY
def boy(cv, x, y, s, st):
    """Draw the boy with his face centre at pixel (x, y)."""
    P = BOY
    t = st.get("t", 0.0)
    c = (x, y)
    body = st.get("body", True)
    st = dict(st)
    st.setdefault("blink", blink_curve(t, 2.1, 4.3))
    st.setdefault("wet", 1.0)
    breathe = math.sin(2 * math.pi * t / 3.2) * 1.0
    shiver = st.get("shiver", 0.0) * math.sin(2 * math.pi * 9 * t) * 0.8
    c = (x + shiver * s, y)
    boy_hair_back(cv, c, s, st)
    if body:
        _boy_body(cv, c, s, st, breathe)
    else:
        _boy_shoulders(cv, c, s, st, breathe)
    head(cv, c, s, P, st, female=False)
    boy_hair_front(cv, c, s, st)
    if body and st.get("arms") in ("umbrella", "cane"):
        _boy_arm_front(cv, c, s, st, breathe)
    # rain streaming down his face
    if st["wet"] > 0.5:
        for i in range(3):
            ph = hash01(i, 13)
            u = (t * 0.35 + ph) % 1.0
            xx = (-30 + 60 * hash01(i, 17)) + st.get("turn", 0) * 10
            p0 = _p(c, s, xx, -10 + u * 60)
            cv.drawLine(*p0, p0[0], p0[1] + 8 * s, stroke("#ffffff", 1.2 * s, a=0.35 * (1 - u)))
    rim = st.get("rim")
    if rim:
        _rim(cv, c, s, rim, body)


def _boy_shoulders(cv, c, s, st, breathe):
    P = BOY
    wet = st.get("wet", 1.0)
    by = breathe
    cv.drawPath(rrect(*_p(c, s, -15, 50), 30 * s, 50 * s, 12 * s), fill(P["skin_sh"]))
    # hood bunched behind the neck
    cv.drawPath(spline([_p(c, s, x, y) for x, y in [(-60, 70), (0, 60), (60, 70), (70, 110), (0, 120),
                                                     (-70, 110)]]), fill(P["hood_wet"] if wet > 0.5 else P["hood"]))
    jacket = spline([_p(c, s, x, y) for x, y in [(-36, 92 + by), (-92, 112 + by), (-118, 165), (-130, 330),
                                                  (130, 330), (118, 165), (92, 112 + by), (36, 92 + by)]])
    cv.drawPath(jacket, fill(P["denim"], shader=lin(_p(c, s, 0, 100), _p(c, s, 0, 330),
                                                     [P["denim_hi"], P["denim_sh"]])))
    # hoodie front
    cv.drawPath(poly([_p(c, s, -40, 96 + by), _p(c, s, 40, 96 + by), _p(c, s, 34, 330), _p(c, s, -34, 330)]),
                fill(P["hood_wet"] if wet > 0.5 else P["hood"]))
    for sd in (-1, 1):
        cv.drawLine(*_p(c, s, sd * 10, 104 + by), *_p(c, s, sd * 12, 190), stroke("#d8d8d8", 2.2 * s, a=0.8))
        cv.drawPath(poly([_p(c, s, sd * 38, 94 + by), _p(c, s, sd * 74, 118 + by), _p(c, s, sd * 40, 200),
                          _p(c, s, sd * 34, 330)]), fill(P["denim_sh"]))
        cv.drawLine(*_p(c, s, sd * 74, 120), *_p(c, s, sd * 42, 205), stroke(P["stitch"], 1.0 * s, a=0.5))
        # backpack straps
        cv.drawLine(*_p(c, s, sd * 70, 116), *_p(c, s, sd * 80, 330), stroke(P["pack"], 16 * s))
    if wet > 0.3:
        _wet_patches(cv, c, s, jacket)
    if st.get("apron"):
        _apron(cv, c, s, by, bottom=330)


def _wet_patches(cv, c, s, clip):
    cv.save()
    cv.clipPath(clip, doAntiAlias=True)
    for i in range(10):
        px = -150 + 300 * hash01(i, 5)
        py = 110 + 220 * hash01(i, 6)
        cv.drawPath(ellipse(*_p(c, s, px, py), (14 + 20 * hash01(i, 7)) * s, (20 + 30 * hash01(i, 8)) * s),
                    fill("#0d1a2c", 0.25, blur=6 * s))
    cv.restore()


def _boy_body(cv, c, s, st, breathe):
    P = BOY
    wet = st.get("wet", 1.0)
    by = breathe
    step = st.get("step", None)
    for sd in (-1, 1):
        lx = sd * 24
        sway = 0 if step is None else math.sin(2 * math.pi * step + (0 if sd < 0 else math.pi)) * 30
        cv.drawPath(poly([_p(c, s, lx - 17, 470), _p(c, s, lx + 17, 470), _p(c, s, lx + 15 + sway * 0.6, 780),
                          _p(c, s, lx - 15 + sway * 0.6, 780)]), fill(P["jeans"]))
        cv.drawPath(spline([_p(c, s, lx - 17 + sway * 0.6, 770), _p(c, s, lx + 17 + sway * 0.6, 770),
                            _p(c, s, lx + 20 + sd * 10 + sway * 0.7, 815), _p(c, s, lx - 18 + sway * 0.7, 820)],
                           tension=0.3), fill(P["shoes"]))
    cv.drawPath(rrect(*_p(c, s, -15, 50), 30 * s, 50 * s, 12 * s), fill(P["skin_sh"]))
    hood = P["hood_wet"] if wet > 0.5 else P["hood"]
    # backpack peeking out behind
    cv.drawPath(rrect(*_p(c, s, -84, 130), 168 * s, 230 * s, 30 * s), fill(P["pack"]))
    cv.drawPath(spline([_p(c, s, x, y) for x, y in [(-60, 70), (0, 60), (60, 70), (70, 110), (0, 120),
                                                     (-70, 110)]]), fill(hood))
    jacket = spline([_p(c, s, x, y) for x, y in [(-36, 92 + by), (-100, 116 + by), (-112, 170), (-104, 300),
                                                  (-100, 470), (100, 470), (104, 300), (112, 170),
                                                  (100, 116 + by), (36, 92 + by)]], tension=0.4)
    cv.drawPath(jacket, fill(P["denim"], shader=lin(_p(c, s, -100, 100), _p(c, s, 100, 470),
                                                     [P["denim_hi"], P["denim"], P["denim_sh"]], [0, 0.45, 1])))
    cv.drawPath(poly([_p(c, s, -40, 96 + by), _p(c, s, 40, 96 + by), _p(c, s, 34, 470), _p(c, s, -34, 470)]),
                fill(hood))
    cv.drawPath(rrect(*_p(c, s, -34, 380), 68 * s, 60 * s, 10 * s), fill(shade(hood, 0.85)))  # pocket
    for sd in (-1, 1):
        cv.drawLine(*_p(c, s, sd * 10, 104 + by), *_p(c, s, sd * 12, 190), stroke("#d8d8d8", 2.2 * s, a=0.8))
        cv.drawPath(poly([_p(c, s, sd * 38, 94 + by), _p(c, s, sd * 72, 116 + by), _p(c, s, sd * 42, 200),
                          _p(c, s, sd * 36, 470)]), fill(P["denim_sh"]))
        cv.drawLine(*_p(c, s, sd * 100, 300), *_p(c, s, sd * 36, 300), stroke(P["stitch"], 1.2 * s, a=0.5))
        cv.drawLine(*_p(c, s, sd * 70, 118), *_p(c, s, sd * 78, 300), stroke(P["pack"], 14 * s))
        # arms down, hands in jacket pockets (his right arm is drawn in front when he holds the umbrella)
        if sd < 0 and st.get("arms") in ("umbrella", "cane"):
            continue
        sx = sd * 104
        arm = spline([_p(c, s, sx - sd * 6, 122), _p(c, s, sx + sd * 16, 150), _p(c, s, sx + sd * 18, 300),
                      _p(c, s, sx + sd * 4, 400), _p(c, s, sx - sd * 22, 396), _p(c, s, sx - sd * 16, 260)],
                     tension=0.4)
        cv.drawPath(arm, fill(P["denim"], shader=lin(_p(c, s, sx, 120), _p(c, s, sx, 400),
                                                      [P["denim_hi"], P["denim_sh"]])))
    if st.get("apron"):
        _apron(cv, c, s, by, bottom=470)
    if wet > 0.3:
        _wet_patches(cv, c, s, jacket)
        # drips falling from the jacket hem
        t = st.get("t", 0.0)
        for i in range(5):
            ph = hash01(i, 31)
            u = (t * 1.1 + ph * 3) % 1.0
            xx = -90 + 180 * hash01(i, 37)
            cv.drawPath(ellipse(*_p(c, s, xx, 472 + u * u * 300), 1.6 * s, 4 * s), fill("#cfe3ff", 0.6 * (1 - u)))


def _boy_arm_front(cv, c, s, st, breathe):
    """His right arm (screen-left) holding Maya's umbrella: open above him, or closed."""
    P = BOY
    t = st.get("t", 0.0)
    arms = st["arms"]
    shoulder = _p(c, s, -100, 130)
    if arms == "umbrella":
        hand = _p(c, s, -40, 205 + breathe)
        elbow = _p(c, s, -112, 278)
    else:
        hand = _p(c, s, -72, 305 + breathe)
        elbow = _p(c, s, -112, 250)
    sleeve = skia.Path()
    sleeve.moveTo(*shoulder)
    sleeve.lineTo(*elbow)
    sleeve.lineTo(*hand)
    cv.drawPath(sleeve, stroke(P["denim_sh"], 40 * s))
    cv.drawPath(sleeve, stroke(P["denim"], 34 * s, shader=lin(shoulder, hand, [P["denim_hi"], P["denim"]])))
    if arms == "umbrella":
        umbrella_open(cv, (hand[0], hand[1] + 4 * s), s, openk=st.get("open", 1.0), tilt=st.get("tilt", 6),
                      t=t, size=st.get("usize", 1.0), rain=st.get("urain", 0.0))
    else:
        tip = (hand[0] + st.get("tipdx", 30) * s, hand[1] + 430 * s)
        umbrella_closed(cv, (hand[0], hand[1] + 6 * s), tip, s)
    cv.drawPath(ellipse(hand[0], hand[1], 14 * s, 16 * s), fill(P["skin"]))
    cv.drawPath(ellipse(hand[0] - 4 * s, hand[1] + 2 * s, 7 * s, 10 * s), fill(P["skin_sh"], 0.5))


# ================================================================= MAYA from behind (Part 3)
def maya_back(cv, x, y, s, st):
    """Maya seen from behind: Part 3's flashback never shows her face.
    st: t, step (walk/run phase or None), run 0..1 (longer stride, knee lift,
    swinging arms, flying scarf), arms 'down' | 'run' | 'umbrella' (her right
    arm, screen-right, holds the open umbrella up), open, tilt, wind, wet."""
    P = dict(MAYA)
    wet = st.get("wet", 0.0)
    if wet > 0:
        for k in ("hair", "hair_hi", "hair_sh"):
            P[k] = shade(MAYA[k], 1 - 0.35 * wet)
        for k in ("coat", "coat_sh", "coat_hi", "scarf", "scarf_sh", "scarf_hi"):
            P[k] = shade(MAYA[k], 1 - 0.22 * wet)
    t = st.get("t", 0.0)
    step = st.get("step")
    run = st.get("run", 0.0)
    arms = st.get("arms", "down")
    wind = st.get("wind", 0.0) + 0.9 * run
    c = (x, y)
    by = math.sin(2 * math.pi * t / 3.6) * 1.2
    sw = wobble(t, 0.35, 1.0, 3.0) + wind * 7
    st = dict(st, pal=P)
    # the open umbrella first: from behind, her head and shoulders hide its shaft
    hand = None
    if arms == "umbrella":
        hand = _p(c, s, 52, 196 + by)
        umbrella_open(cv, (hand[0], hand[1] + 4 * s), s, openk=st.get("open", 1.0), tilt=st.get("tilt", -6),
                      t=t, size=st.get("usize", 1.0), rain=st.get("urain", 0.0))
    # legs + boots, heels toward us
    for sd in (-1, 1):
        lx = sd * 22
        sway, lift = 0.0, 0.0
        if step is not None:
            ph = 2 * math.pi * step + (0 if sd < 0 else math.pi)
            sway = math.sin(ph) * 22 * (1 + 0.5 * run)
            lift = max(0.0, math.sin(ph)) * 70 * run
        cv.drawPath(poly([_p(c, s, lx - 15, 520), _p(c, s, lx + 15, 520), _p(c, s, lx + 12 + sway * 0.5, 760 - lift),
                          _p(c, s, lx - 12 + sway * 0.5, 760 - lift)]), fill(P["legs"]))
        cv.drawPath(spline([_p(c, s, lx - 15 + sway * 0.5, 730 - lift), _p(c, s, lx + 15 + sway * 0.5, 730 - lift),
                            _p(c, s, lx + 16 + sway * 0.5, 806 - lift), _p(c, s, lx - 16 + sway * 0.5, 808 - lift)],
                           tension=0.3), fill(P["boots"]))
        cv.drawPath(rrect(*_p(c, s, lx - 14 + sway * 0.5, 794 - lift), 28 * s, 14 * s, 4 * s), fill(shade(P["boots"], 0.7)))
    # coat from behind: back seam, belt, vent
    flare = 10 * run * math.sin(2 * math.pi * (step or 0))
    coat = spline([_p(c, s, x_, y_) for x_, y_ in [(-28, 92 + by), (-84, 118 + by), (-96, 170), (-92, 330),
                                                    (-102 - flare, 540), (102 - flare, 540), (92, 330), (96, 170),
                                                    (84, 118 + by), (28, 92 + by)]], tension=0.45)
    cv.drawPath(coat, fill(P["coat"], shader=lin(_p(c, s, 90, 100), _p(c, s, -90, 540),
                                                  [P["coat_hi"], P["coat"], P["coat_sh"]], [0, 0.45, 1])))
    cv.drawLine(*_p(c, s, 0, 130), *_p(c, s, -flare * 0.3, 540), stroke(P["coat_sh"], 1.8 * s))
    cv.drawPath(rrect(*_p(c, s, -94, 318), 188 * s, 16 * s, 4 * s), fill(P["coat_sh"]))
    cv.drawPath(poly([_p(c, s, -3, 470), _p(c, s, 3, 470), _p(c, s, 6 - flare * 0.3, 540), _p(c, s, -6 - flare * 0.3, 540)]),
                fill(shade(P["coat_sh"], 0.8)))
    # tote bag on her right shoulder (screen-right from behind)
    cv.drawLine(*_p(c, s, 60, 112), *_p(c, s, 100, 380), stroke(P["tote_sh"], 6 * s))
    swing = 8 * run * math.sin(2 * math.pi * (step or 0) + 1)
    cv.drawPath(rrect(*_p(c, s, 72 + swing, 360), 74 * s, 96 * s, 8 * s), fill(P["tote"]))
    cv.drawPath(rrect(*_p(c, s, 72 + swing, 360), 74 * s, 14 * s, 6 * s), fill(P["tote_sh"]))
    # arms
    for sd in (-1, 1):
        if sd > 0 and arms == "umbrella":
            continue
        sh = _p(c, s, sd * 84, 132)
        if arms == "run" or (step is not None and run > 0.3):
            a = math.sin(2 * math.pi * (step or 0) + (math.pi if sd < 0 else 0)) * 0.9
            el = _p(c, s, sd * (100 + 10 * abs(a)), 250 - 40 * a)
            hd = _p(c, s, sd * (70 + 30 * abs(a)), 330 - 120 * a)
        else:
            el = _p(c, s, sd * 104, 270)
            hd = _p(c, s, sd * 100, 410)
        arm = skia.Path()
        arm.moveTo(*sh)
        arm.lineTo(*el)
        arm.lineTo(*hd)
        cv.drawPath(arm, stroke(P["coat_sh"], 36 * s))
        cv.drawPath(arm, stroke(P["coat"], 30 * s))
        cv.drawPath(ellipse(hd[0], hd[1] + 12 * s, 12 * s, 15 * s), fill(P["skin_sh"]))
    # the scarf: wrapped round her neck (shows below her hair) ...
    wrap = spline([_p(c, s, x_, y_) for x_, y_ in [(-80, 100 + by), (0, 92 + by), (80, 100 + by), (86, 126 + by),
                                                    (0, 142 + by), (-86, 126 + by)]])
    cv.drawPath(wrap, fill(P["scarf"], shader=lin(_p(c, s, 0, 92), _p(c, s, 0, 142),
                                                   [P["scarf_hi"], P["scarf"], P["scarf_sh"]])))
    cv.save()
    cv.clipPath(wrap, doAntiAlias=True)
    for i in range(-16, 17):
        cv.drawLine(*_p(c, s, i * 5.5, 88), *_p(c, s, i * 5.5 + 3, 146), stroke(P["scarf_sh"], 1.2 * s, a=0.45))
    cv.restore()
    # ... her hair over it (long, from behind) ...
    hb = [(-50, -40), (-66, -5), (-70, 40), (-74 + sw * 0.5, 85), (-80 + sw, 124), (-62 + sw, 136), (-40 + sw * 0.6, 128),
          (0 + sw * 0.4, 122), (40 + sw * 0.6, 128), (62 + sw, 138), (80 + sw, 122), (74 + sw * 0.5, 82), (70, 38),
          (66, -5), (50, -42), (0, -84)]
    hp = spline([_p(c, s, x_, y_) for x_, y_ in hb])
    cv.drawPath(hp, fill(P["hair"], shader=lin(_p(c, s, 0, -84), _p(c, s, 0, 136), [P["hair_hi"], P["hair"], P["hair_sh"]],
                                               [0, 0.35, 1])))
    for i, (x0, x1) in enumerate(((-40, -54), (-14, -22), (12, 14), (38, 52))):
        sp = skia.Path()
        sp.moveTo(*_p(c, s, x0 * 0.4, -70))
        sp.quadTo(*_p(c, s, x0 + 6, 20), *_p(c, s, x1 + sw * 0.6, 118))
        cv.drawPath(sp, stroke(P["hair_sh"], 1.3 * s, a=0.55))
    sh = skia.Path()
    sh.moveTo(*_p(c, s, -40, -54))
    sh.quadTo(*_p(c, s, 0, -74), *_p(c, s, 38, -56))
    cv.drawPath(sh, stroke(P["hair_hi"], 5 * s, a=0.45, blur=1.5 * s))
    # ... and its loose end flying out behind her in the wind
    fl = wobble(t, 1.6, 2.0, 1.0) * (0.4 + wind)
    tail = spline([_p(c, s, x_, y_) for x_, y_ in [(-40, 108 + by), (-12, 112 + by), (-30 - 40 * wind + fl * 6, 200),
                                                    (-60 - 90 * wind + fl * 12, 250 - 40 * wind),
                                                    (-86 - 90 * wind + fl * 12, 236 - 40 * wind),
                                                    (-58 - 40 * wind + fl * 6, 190)]])
    cv.drawPath(tail, fill(P["scarf"], shader=lin(_p(c, s, -20, 110), _p(c, s, -80, 250),
                                                   [P["scarf_hi"], P["scarf"], P["scarf_sh"]])))
    for i in range(5):
        fx, fy = _p(c, s, -66 - 90 * wind + fl * 12 + i * 4.5, 244 - 40 * wind)
        cv.drawLine(fx, fy, fx - (6 + 10 * wind) * s, fy + 12 * s, stroke(P["scarf_sh"], 1.6 * s))
    if hand is not None:   # her raised right arm, holding the umbrella
        sh = _p(c, s, 84, 132)
        el = _p(c, s, 112, 238)
        arm = skia.Path()
        arm.moveTo(*sh)
        arm.lineTo(*el)
        arm.lineTo(*hand)
        cv.drawPath(arm, stroke(P["coat_sh"], 36 * s))
        cv.drawPath(arm, stroke(P["coat"], 30 * s))
        cv.drawPath(ellipse(hand[0], hand[1], 13 * s, 15 * s), fill(P["skin_sh"]))


# ================================================================= silhouettes
def silhouette_person(cv, x, y, s, kind="driver", nod=0.0, col="#0b0c10"):
    """Simple dark silhouette (driver with cap / kiosk lady with bun)."""
    with Xf(cv, x, y, s=s):
        with Xf(cv, nod * 8, 0, rot=nod * 6):
            cv.drawPath(ellipse(0, 0, 40, 48), fill(col))
            if kind == "driver":
                cv.drawPath(rrect(-44, -48, 88, 26, 10), fill(col))
                cv.drawPath(rrect(-10, -36, 70, 12, 6), fill(col))
            else:
                cv.drawCircle(18, -46, 20, fill(col))
        cv.drawPath(spline([(-30, 40), (30, 40), (110, 90), (130, 240), (-130, 240), (-110, 90)]), fill(col))
