"""Part 2 sets for The Umbrella Girl, drawn in code like the rest of the world.

  * note inserts: macro close-ups of the wet bench, the umbrella's carved wooden
    handle and the paper notes tied to it, with handwriting that writes itself on
  * Cafe Lumen inside: chalkboard menu, pendant bulbs, rainy window, shelves,
    the counter, and the boy as the barista (back view and front view with a mug)
  * the A-frame chalkboard sign outside the cafe (drawn from toon_world.draw_far)

Handwriting fonts (SIL Open Font License, in assets/fonts):
  his notes and the cafe chalkboards: Caveat     her notes: Indie Flower
The same hand on the notes and on the cafe's chalkboards is Part 2's hidden clue.
"""
import math
import os

import cv2
import numpy as np
import skia

import toon_chars as C
from toon_gfx import (ADD, SCREEN, Layer, W, H, Xf, clamp, ease_in, ease_out, ellipse, fill, hash01, lerp, lin, mix,
                      new_surface, poly, rad, rgb, rrect, shade, smooth, spline, stroke, to_bgr_float,
                      to_bgra_float, wobble)

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
HIS = os.path.join(FONT_DIR, "Caveat[wght].ttf")
HERS = os.path.join(FONT_DIR, "IndieFlower-Regular.ttf")
_TF = {}


def typeface(path):
    if path not in _TF:
        _TF[path] = skia.Typeface.MakeFromFile(path)
    return _TF[path]


def font(path, size):
    f = skia.Font(typeface(path), size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


# ================================================================= handwriting
def handwriting(cv, lines, x, y, path, size, ink, progress=1e9, line_h=None, seed=0, bleed=0.0, align="left",
                alpha=1.0, wobble_amt=1.0):
    """Draw lines of handwriting starting at (x, y) (baseline of the first line).
    `progress` counts revealed characters (float): the next character is
    revealed left to right, as if written.  Returns (x, y) of the pen tip."""
    f = font(path, size)
    line_h = line_h or size * 1.18
    left = progress
    pen = (x, y)
    for li, text in enumerate(lines):
        by = y + li * line_h
        widths = [f.measureText(text[:k]) for k in range(len(text) + 1)]
        x0 = x - (widths[-1] / 2 if align == "center" else 0)
        if left <= 0:
            break
        n = min(len(text), left)
        full = int(math.floor(n))
        frac = n - full
        for k in range(min(full + 1, len(text))):
            ch = text[k]
            if ch == " ":
                continue
            cx = x0 + widths[k]
            jy = (hash01(seed, li, k, 1) - 0.5) * size * 0.05 * wobble_amt
            rot = (hash01(seed, li, k, 2) - 0.5) * 5 * wobble_amt
            cw = widths[k + 1] - widths[k]
            cv.save()
            if k == full:          # the character being written: reveal left to right
                if frac <= 0.01:
                    cv.restore()
                    continue
                cv.clipRect(skia.Rect.MakeLTRB(cx - 2, by - size * 1.2, cx + cw * frac + 1, by + size * 0.6))
            cv.translate(cx, by + jy)
            cv.rotate(rot)
            if bleed > 0:
                cv.drawString(ch, 0, 0, f, fill(ink, 0.35 * bleed * alpha, blur=size * 0.05))
            cv.drawString(ch, 0, 0, f, fill(ink, alpha))
            cv.restore()
        pen = (x0 + widths[min(full, len(text))] + (widths[min(full + 1, len(text))] - widths[min(full, len(text))])
               * frac, by)
        left -= len(text) + 1   # a newline costs one "character" of time
    return pen


def chars(lines):
    return sum(len(s) + 1 for s in lines)


# ================================================================= paper notes
PAPER = {
    "hers": dict(col="#f6e7c8", edge="#e2cfa8", ink="#2a2140", font=HERS),
    "his": dict(col="#f4f2ea", edge="#dcd8cc", ink="#1c2f6b", font=HIS, rules="#9bb7dd", margin="#e29a9a"),
    "his_last": dict(col="#ece9df", edge="#d4cfc2", ink="#16234f", font=HIS, rules="#8fa9cf", margin="#d98c8c"),
}


def umbrella_doodle(cv, x, y, sz, ink, a=1.0, w=2.4):
    p = skia.Path()
    p.moveTo(x - sz, y)
    p.cubicTo(x - sz, y - sz * 1.1, x + sz, y - sz * 1.1, x + sz, y)
    for i in range(3, 0, -1):
        x1 = x - sz + 2 * sz * (i - 1) / 3
        p.quadTo(x1 + sz / 3, y - sz * 0.25, x1, y)
    cv.drawPath(p, stroke(ink, w, a=a))
    cv.drawLine(x, y - sz * 0.95, x, y + sz * 0.9, stroke(ink, w, a=a))
    hk = skia.Path()
    hk.moveTo(x, y + sz * 0.9)
    hk.quadTo(x, y + sz * 1.25, x - sz * 0.3, y + sz * 1.15)
    cv.drawPath(hk, stroke(ink, w, a=a))


def heart(cv, x, y, sz, col, a=1.0, w=2.4, filled=False):
    p = skia.Path()
    p.moveTo(x, y + sz * 0.9)
    p.cubicTo(x - sz * 1.3, y, x - sz * 0.6, y - sz * 0.9, x, y - sz * 0.3)
    p.cubicTo(x + sz * 0.6, y - sz * 0.9, x + sz * 1.3, y, x, y + sz * 0.9)
    cv.drawPath(p, fill(col, a) if filled else stroke(col, w, a=a))


def note(cv, n, t):
    """One paper note.  n: dict(kind, x, y, w, h, rot, lines, size, progress,
    damp, doodle, t_in, slide) - x, y is the note centre in screen pixels."""
    k = PAPER[n.get("kind", "his")]
    w, h = n.get("w", 640), n.get("h", 430)
    x, y, rot = n["x"], n["y"], n.get("rot", -3)
    # slide in from off-screen
    if "t_in" in n:
        u = ease_out(clamp((t - n["t_in"]) / n.get("slide_dur", 0.45)))
        if u <= 0:
            return
        sx, sy = n.get("slide", (900, -300))
        x += (1 - u) * sx
        y += (1 - u) * sy
        rot += (1 - u) * n.get("slide_rot", 18)
    with Xf(cv, x, y, rot=rot):
        # soft contact shadow, then paper with a slight curl (lighter middle, darker edges)
        cv.drawPath(rrect(-w / 2 + 10, -h / 2 + 18, w, h, 6), fill("#000", 0.45, blur=16))
        body = rrect(-w / 2, -h / 2, w, h, 5)
        cv.drawPath(body, fill(k["col"], shader=lin((-w / 2, -h / 2), (w / 2, h / 2),
                                                     [shade(k["col"], 1.03), k["col"], k["edge"]], [0, 0.55, 1])))
        cv.save()
        cv.clipPath(body, doAntiAlias=True)
        if "rules" in k:
            for j in range(-4, 9):
                ry = -h / 2 + 70 + j * 52
                cv.drawLine(-w / 2, ry, w / 2, ry, stroke(k["rules"], 2, a=0.55))
            cv.drawLine(-w / 2 + 70, -h / 2, -w / 2 + 70, h / 2, stroke(k["margin"], 2.2, a=0.7))
            # torn top edge of a notebook page
            for i in range(26):
                xx = -w / 2 + i * w / 25
                cv.drawCircle(xx, -h / 2 - 2, 7 + 4 * hash01(i, 5), fill("#000", 0.16))
        else:
            for i in range(90):   # paper fibres
                cv.drawCircle(-w / 2 + w * hash01(i, 11), -h / 2 + h * hash01(i, 12), 1.2, fill(k["edge"], 0.5))
        # fold creases (it was folded in three)
        for fy in (-h / 6, h / 6):
            cv.drawLine(-w / 2, fy, w / 2, fy + 3, stroke("#000", 3, a=0.07, blur=2))
            cv.drawLine(-w / 2, fy + 3, w / 2, fy + 6, stroke("#ffffff", 2, a=0.35))
        # wet blots where drops landed
        damp = n.get("damp", 0.0)
        for i in range(int(12 * damp)):
            px, py = -w / 2 + w * hash01(i, 21, n.get("seed", 0)), -h / 2 + h * hash01(i, 22, n.get("seed", 0))
            r = 8 + 22 * hash01(i, 23, n.get("seed", 0))
            cv.drawPath(ellipse(px, py, r, r * 0.9), fill(shade(k["col"], 0.86), 0.55, blur=3))
            cv.drawPath(ellipse(px, py, r, r * 0.9), stroke(shade(k["col"], 0.8), 1.5, a=0.35))
        # handwriting
        lines = n.get("lines", [])
        size = n.get("size", 74)
        lh = n.get("line_h", size * 1.12)
        tx = -w / 2 + n.get("pad", 60) + (40 if "rules" in k else 0)
        ty = -h / 2 + n.get("top", 120)
        pen = handwriting(cv, lines, tx if n.get("align") != "center" else 0, ty, k["font"], size, k["ink"],
                          n.get("progress", 1e9), lh, seed=n.get("seed", 0), bleed=0.6 + damp,
                          align=n.get("align", "left"))
        prog = n.get("progress", 1e9)
        dz = n.get("doodle")
        if dz and prog >= chars(lines):
            u = clamp((prog - chars(lines)) / 6.0)
            dx, dy = n.get("doodle_at", (w / 2 - 90, h / 2 - 80))
            with Layer(cv, alpha=u):
                if dz == "umbrella":
                    umbrella_doodle(cv, dx, dy, 34, k["ink"], w=3.0)
                elif dz == "heart":
                    heart(cv, dx, dy, 22, "#c0392b", w=3.4)
                elif dz == "sig":
                    handwriting(cv, ["- L"], dx - 30, dy, k["font"], size * 0.8, k["ink"], 99)
        cv.restore()
        # punched hole with the red string tied through it
        hx, hy = -w / 2 + 34, -h / 2 + 34
        cv.drawCircle(hx, hy, 9, fill("#3a2a1e", 0.85))
        n["_hole"] = (hx, hy)
        n["_pen"] = pen
    return n


# ================================================================= bench close-up
def wood_planks(cv, P, t, rain, y0=-400, y1=2400, plank=360, gap=20, seed=0):
    wood = P.get("wood", "#5b3b26")
    for j in range(int((y1 - y0) / (plank + gap)) + 1):
        py = y0 + j * (plank + gap)
        cv.drawRect(skia.Rect.MakeLTRB(-600, py - gap, 1700, py), fill("#0b0806"))
        r = skia.Rect.MakeLTRB(-600, py, 1700, py + plank)
        c0 = shade(wood, 0.92 + 0.16 * hash01(j, seed, 1))
        cv.drawRect(r, fill(c0, shader=lin((0, py), (0, py + plank), [shade(c0, 1.18), c0, shade(c0, 0.72)],
                                           [0, 0.35, 1])))
        cv.save()
        cv.clipRect(r)
        # grain: long wavy lines
        for i in range(16):
            gy = py + plank * hash01(j, i, seed, 2)
            p = skia.Path()
            p.moveTo(-600, gy)
            for xx in range(-600, 1800, 200):
                p.quadTo(xx + 100, gy + 9 * math.sin(xx * 0.01 + i + j), xx + 200, gy + 3 * math.sin(i + xx))
            cv.drawPath(p, stroke(shade(c0, 0.7), 2.0 + 2 * hash01(i, j), a=0.45))
        # knots
        for i in range(2):
            kx, ky = -300 + 1800 * hash01(j, i, 7), py + plank * (0.3 + 0.4 * hash01(j, i, 8))
            cv.drawPath(ellipse(kx, ky, 34, 14), stroke(shade(c0, 0.6), 3, a=0.6))
            cv.drawPath(ellipse(kx, ky, 16, 6), fill(shade(c0, 0.55), 0.7))
        # wet varnish sheen
        cv.drawRect(skia.Rect.MakeLTRB(-600, py + 18, 1700, py + 48), fill(P.get("sheen", "#ffd9a0"), 0.10, blur=10))
        # water beads
        for i in range(40):
            bx, byy = -200 + 1500 * hash01(j, i, 9), py + plank * hash01(j, i, 10)
            r0 = 2.5 + 7 * hash01(j, i, 11) ** 2
            cv.drawPath(ellipse(bx, byy, r0, r0 * 0.8), fill("#000", 0.25, blur=1.5))
            cv.drawCircle(bx - r0 * 0.3, byy - r0 * 0.35, r0 * 0.4, fill("#ffffff", 0.55))
        cv.restore()


def carved_handle(cv, x, y, L, ang, P, carve=True, carve_k=1.0):
    """Close-up of the umbrella's curved wooden handle (J hook) at (x, y),
    the straight part pointing along `ang` degrees.  A small 'M' is carved
    into the wood (a clue for Part 3)."""
    wood = "#c49a6c"
    with Xf(cv, x, y, rot=ang):
        th = L * 0.16
        hook = skia.Path()
        hook.moveTo(L * 0.55, 0)
        hook.lineTo(0, 0)
        hook.cubicTo(-L * 0.34, 0, -L * 0.36, -L * 0.42, -L * 0.06, -L * 0.42)
        cv.drawPath(hook, stroke("#000", th * 1.05, a=0.45, blur=th * 0.4))
        cv.drawPath(hook, stroke(shade(wood, 0.7), th))
        cv.drawPath(hook, stroke(wood, th * 0.78))
        cv.drawPath(hook, stroke("#e9c99f", th * 0.22, a=0.75, blur=th * 0.06))
        # grain along the straight part
        for i in range(6):
            yy = (-0.32 + 0.13 * i) * th
            cv.drawLine(L * 0.02, yy, L * 0.53, yy + th * 0.03 * math.sin(i), stroke(shade(wood, 0.72), 1.6, a=0.6))
        # end cap at the tip of the hook
        cv.drawCircle(-L * 0.06, -L * 0.42, th * 0.42, fill(shade(wood, 0.85)))
        # metal collar where the shaft starts
        cv.drawPath(rrect(L * 0.53, -th * 0.42, L * 0.06, th * 0.84, 4), fill("#9aa3ad"))
        cv.drawPath(rrect(L * 0.53, -th * 0.42, L * 0.06, th * 0.2, 3), fill("#e2e6ea", 0.8))
        cv.drawLine(L * 0.59, 0, L * 2.5, 0, stroke("#7f8892", th * 0.22))
        if carve:
            # the carved 'M': two dark grooves with a light lower edge
            mx, my, ms = L * 0.30, -th * 0.12, th * 0.5
            m = skia.Path()
            m.moveTo(mx - ms * 0.45, my + ms * 0.4)
            m.lineTo(mx - ms * 0.38, my - ms * 0.4)
            m.lineTo(mx, my + ms * 0.12)
            m.lineTo(mx + ms * 0.38, my - ms * 0.4)
            m.lineTo(mx + ms * 0.45, my + ms * 0.4)
            k = clamp(carve_k)
            if k < 1.0:   # Part 4: the M being carved, stroke by stroke, with a few shavings
                if k <= 0.0:
                    return
                m2 = skia.Path()
                skia.TrimPathEffect.Make(0.0, k).filterPath(m2, m, skia.StrokeRec(skia.StrokeRec.kHairline_InitStyle), None)
                tip = m2.getPoint(m2.countPoints() - 1) if m2.countPoints() else skia.Point(mx, my)
                for i in range(6):
                    a = hash01(i, int(k * 40)) * 6.28
                    r = ms * (0.15 + 0.5 * hash01(i, 3, int(k * 40)))
                    cv.drawCircle(tip.x() + math.cos(a) * r, tip.y() + math.sin(a) * r + ms * 0.3,
                                  1.2 + 1.5 * hash01(i, 4), fill("#e9c99f", 0.8))
                m = m2
            cv.drawPath(m, stroke("#5a3a22", 3.2, cap="round"))
            with Xf(cv, 0, 1.6):
                cv.drawPath(m, stroke("#f0d2a8", 1.2, a=0.6, cap="round"))


def string_tie(cv, a, b, t, col="#b3262e"):
    """Red string from the note's hole `a` to the handle collar `b`, with a bow."""
    p = skia.Path()
    p.moveTo(*a)
    mx, my = (a[0] + b[0]) / 2, min(a[1], b[1]) - 40   # lies in an arc above the note, clear of the text
    p.quadTo(mx, my, *b)
    cv.drawPath(p, stroke("#000", 7, a=0.35, blur=4))
    cv.drawPath(p, stroke(col, 5))
    cv.drawPath(p, stroke("#ff8a8a", 1.4, a=0.5))
    # wraps around the shaft and a small bow
    bx, by = b
    for i in range(3):
        cv.drawPath(ellipse(bx + i * 9 - 9, by, 6, 22), stroke(col, 4.5))
    sw = 4 * math.sin(t * 1.3)
    for sd in (-1, 1):
        loop = skia.Path()
        loop.moveTo(bx, by + 4)
        loop.cubicTo(bx + sd * 50, by - 40 + sw, bx + sd * 64, by + 20, bx, by + 6)
        cv.drawPath(loop, stroke(col, 4.5))
        tail = skia.Path()
        tail.moveTo(bx, by + 6)
        tail.quadTo(bx + sd * 22, by + 40, bx + sd * 30 + sw, by + 78)
        cv.drawPath(tail, stroke(col, 4.5))
    cv.drawCircle(bx, by + 5, 6, fill(shade(col, 0.8)))


def splashes(cv, t, rain, x0, x1, y0, y1, seed=0, n=20, size=1.0, col="#dbe8ff"):
    if rain <= 0.02:
        return
    for i in range(int(n * min(rain, 1.5))):
        per = 0.5 + 0.6 * hash01(i, seed, 1)
        ph = hash01(i, seed, 2) * per
        cyc = math.floor((t + ph) / per)
        u = ((t + ph) % per) / per
        x = x0 + (x1 - x0) * hash01(i, seed, cyc, 3)
        y = y0 + (y1 - y0) * hash01(i, seed, cyc, 4)
        if u < 0.35:
            v = u / 0.35
            r = (6 + 26 * v) * size
            cv.drawPath(ellipse(x, y, r, r * 0.8), stroke(col, 2.0 * size, a=0.5 * (1 - v)))
            for k in range(6):
                a = k * math.pi / 3 + hash01(i, k)
                d = v * 30 * size
                cv.drawCircle(x + math.cos(a) * d, y + math.sin(a) * d * 0.8 - math.sin(math.pi * v) * 14 * size,
                              2.2 * size * (1 - v), fill(col, 0.8 * (1 - v)))
        elif u < 0.9:
            cv.drawPath(ellipse(x, y, 6 * size, 5 * size), fill(col, 0.18 * (1 - (u - 0.35) / 0.55)))


NOTE_PAL = {
    "cafe": dict(amb=(1.0, 0.9, 0.78), key="#ffcf8a", key_k=0.45, wood="#6a4128", sheen="#ffd9a0"),
    "night": dict(amb=(0.72, 0.74, 0.92), key="#ffd9a0", key_k=0.42, wood="#4e3322", sheen="#ffcf8a"),
    "morning": dict(amb=(0.88, 0.92, 1.0), key="#fff1dc", key_k=0.2, wood="#5d3f2a", sheen="#dfe8ff"),
    "dim": dict(amb=(0.55, 0.58, 0.75), key="#9fb6ff", key_k=0.15, wood="#46302a", sheen="#9fb6ff"),
}


def render_note(R, st, t):
    """The insert set.  st: cam, light ('night'|'morning'|'dim'), notes [..],
    handle (x, y, L, ang), rain, string (True), focus_r."""
    from toon import blur_rgba, dof, lit, over_premul  # noqa: avoid import cycle at module load
    import engine as E
    L = NOTE_PAL[st.get("light", "night")]
    cam = st["cam"]
    rain = st.get("rain", 1.0)
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        with lit(cv, L["amb"], L["key"], L["key_k"], cam.to_screen(1.0, 300, 200), 1600 * cam.zoom):
            wood_planks(cv, L, t, rain)
            splashes(cv, t, rain, -200, 1300, -300, 2300, seed=3, n=26)
            for extra in st.get("under", []):   # things lying under the umbrella (e.g. a ticket)
                extra(cv)
            hx, hy, hl, ha = st.get("handle", (250, 400, 520, 28)) or (0, 0, 0, 0)
            if hl:
                carved_handle(cv, hx, hy, hl, ha, L, carve=st.get("carve", True), carve_k=st.get("carve_k", 1.0))
            # folded canopy continuing off-frame
            with Xf(cv, hx, hy, rot=ha) if hl else Layer(cv, alpha=0.0):
                fold = skia.Path()
                fold.moveTo(hl * 1.5, 0)
                fold.cubicTo(hl * 2.0, -hl * 0.22, hl * 3.4, -hl * 0.3, hl * 4.6, -hl * 0.05)
                fold.lineTo(hl * 4.6, hl * 0.08)
                fold.cubicTo(hl * 3.4, hl * 0.32, hl * 2.0, hl * 0.25, hl * 1.5, 0)
                cv.drawPath(fold, fill("#1f2f5a", shader=lin((0, -hl * 0.3), (0, hl * 0.3),
                                                             ["#3a5190", "#1f2f5a", "#141f3d"])))
                for kk in (-0.12, 0.05, 0.18):
                    cv.drawLine(hl * 1.7, kk * hl, hl * 4.5, kk * hl * 0.4, stroke("#141f3d", 3, a=0.8))
            notes = [note(cv, dict(nn), t) for nn in st.get("notes", [])]
            if hl and st.get("string", True) and notes and notes[-1] is not None and "_hole" in notes[-1]:
                nn = notes[-1]
                hx2, hy2 = nn["_hole"]
                ang = math.radians(nn.get("rot", -3))
                ox, oy = nn["x"], nn["y"]
                if "t_in" in nn:
                    u = ease_out(clamp((t - nn["t_in"]) / nn.get("slide_dur", 0.45)))
                    ox += (1 - u) * nn.get("slide", (900, -300))[0]
                    oy += (1 - u) * nn.get("slide", (900, -300))[1]
                    ang = math.radians(nn.get("rot", -3) + (1 - u) * nn.get("slide_rot", 18))
                a = (ox + hx2 * math.cos(ang) - hy2 * math.sin(ang), oy + hx2 * math.sin(ang) + hy2 * math.cos(ang))
                ca = math.radians(ha)
                b = (hx + hl * 0.68 * math.cos(ca), hy + hl * 0.68 * math.sin(ca))
                string_tie(cv, a, b, t)
            splashes(cv, t, rain * 0.6, -100, 1200, 300, 1600, seed=7, n=8, size=1.3)
            for extra in st.get("near_extra", []):
                extra(cv)
    img = to_bgr_float(s)
    # macro lens: sharp centre, soft edges
    fr = st.get("focus_r", 560)
    blur = dof(img, st.get("edge_blur", 14), bokeh=0.6)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    fx, fy = st.get("focus_at", (W / 2, H / 2))
    d = np.sqrt((xx - fx) ** 2 + ((yy - fy) * 0.75) ** 2)
    m = np.clip((d - fr) / 420, 0, 1)[..., None]
    img = img * (1 - m) + blur * m
    # out-of-focus rain falling past the lens
    if rain > 0.02:
        al = R.rain(st.get("seed", 21)).alpha(t, rain * 0.6)
        if al is not None:
            img = E.shade_rain(img, cv2.GaussianBlur(al, (0, 0), 3), rain * 0.6)
    return img


# ================================================================= A-frame sign outside the cafe
def aframe_sign(cv, x, base, P, sc=1.0):
    """Small chalkboard A-frame on the far pavement, in the boy's handwriting."""
    wood = mix("#6b4a30", P.get("bld", "#151c29"), 0.3)
    with Xf(cv, x, base, s=sc):
        cv.drawPath(poly([(-38, 0), (-30, -118), (30, -118), (38, 0), (32, 0), (25, -108), (-25, -108), (-32, 0)]),
                    fill(wood))
        cv.drawPath(poly([(-28, -112), (28, -112), (33, -10), (-33, -10)]), fill("#1d2420"))
        chalk = "#f2efe6"
        handwriting(cv, ["Rainy-day", "cocoa"], 0, -88, HIS, 17, chalk, 99, 18, seed=5, align="center", alpha=0.9,
                    wobble_amt=0.5)
        umbrella_doodle(cv, -12, -40, 7, chalk, a=0.85, w=1.4)
        handwriting(cv, ["- L"], 8, -30, HIS, 15, chalk, 99, seed=6, alpha=0.9, wobble_amt=0.4)
        heart(cv, 20, -18, 4, "#ff9a9a", a=0.8, w=1.2)


# ================================================================= the cafe inside
CAFE = dict(wall="#6a432e", wall_hi="#8c5c3d", wains="#2f4a42", wains_hi="#3f6157", wood="#3a2418",
            wood_hi="#6b4428", counter="#4a2e1d", counter_top="#7a5236", board="#1c2320", chalk="#f2efe6",
            bulb="#fff0c2", glow="#ffbe6a")


def _bulb(cv, x, y, t, i, on=1.0):
    sw = 3 * math.sin(t * 0.9 + i)
    with Xf(cv, x, 0, rot=sw * 0.2):
        cv.drawLine(0, -200, 0, y, stroke("#1a120c", 3))
        cv.drawPath(rrect(-14, y - 6, 28, 22, 4), fill("#2a2018"))
        cv.drawPath(ellipse(0, y + 40, 24, 30), fill(CAFE["bulb"], 0.95))
        cv.drawPath(ellipse(0, y + 40, 10, 16), stroke("#ffb347", 2, a=0.8))
        cv.drawCircle(0, y + 40, 140, fill(CAFE["glow"], 0.32 * on, blend=ADD,
                                            shader=rad((0, y + 40), 140, [(255, 190, 106, 0.9), (255, 190, 106, 0.0)])))


def cafe_wall(cv, t, lightning=0.0, rain=1.0):
    P = CAFE
    # plaster wall + green wainscot
    cv.drawRect(skia.Rect.MakeLTRB(-1200, -800, 2400, 1250),
                fill(P["wall"], shader=lin((0, -300), (0, 1250), [shade(P["wall"], 0.7), P["wall_hi"], P["wall"]],
                                           [0, 0.45, 1])))
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 1250, 2400, 2600), fill(P["wains"]))
    for i in range(-12, 26):
        cv.drawLine(i * 90, 1250, i * 90, 2600, stroke(P["wains_hi"], 3, a=0.6))
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 1238, 2400, 1262), fill(P["wood_hi"]))
    # window (right): rainy night street outside
    win = skia.Rect.MakeLTRB(610, 120, 1120, 760)
    cv.drawRect(win, fill("#000", shader=lin((0, 120), (0, 760), ["#0c1426", "#1b2740", "#26324a"])))
    cv.save()
    cv.clipRect(win)
    for i in range(14):   # blurred lights of the street outside
        bx, by = 620 + 500 * hash01(i, 31), 420 + 300 * hash01(i, 32)
        c = "#ffcf7a" if hash01(i, 33) < 0.6 else "#9fc0ff"
        cv.drawCircle(bx, by, 14 + 30 * hash01(i, 34), fill(c, 0.35, blur=10))
    for i in range(70):   # rain streaks
        per = 0.35 + 0.3 * hash01(i, 35)
        u = ((t + hash01(i, 36) * per) % per) / per
        x = 610 + 520 * hash01(i, 37)
        y = 120 + u * 700
        cv.drawLine(x, y, x - 6, y + 46, stroke("#b8ccff", 2, a=0.35))
    for i in range(50):   # drops on the glass
        x, y = 615 + 500 * hash01(i, 41), 125 + 630 * hash01(i, 42)
        r = 3 + 8 * hash01(i, 43) ** 2
        cv.drawCircle(x, y, r, fill("#cfe0ff", 0.18))
        cv.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.35, fill("#ffffff", 0.4))
    if lightning > 0:
        cv.drawRect(win, fill("#dfe9ff", 0.85 * lightning, blend=SCREEN))
    cv.restore()
    cv.drawRect(win, stroke(P["wood"], 22))
    cv.drawLine(865, 120, 865, 760, stroke(P["wood"], 12))
    cv.drawLine(610, 440, 1120, 440, stroke(P["wood"], 12))
    handwriting(cv, ["nemuL"], 690, 300, HIS, 70, "#ffd89a", 99, seed=9, alpha=0.18)   # sign seen from inside
    # chalkboard menu (left)
    bx0, by0, bx1, by1 = -40, 170, 540, 900
    cv.drawPath(rrect(bx0 - 22, by0 - 22, bx1 - bx0 + 44, by1 - by0 + 44, 10), fill(P["wood"]))
    cv.drawPath(rrect(bx0, by0, bx1 - bx0, by1 - by0, 6), fill(P["board"]))
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(bx0, by0, bx1, by1))
    for i in range(30):   # chalk dust smudges
        cv.drawPath(ellipse(bx0 + 580 * hash01(i, 51), by0 + 730 * hash01(i, 52), 60, 18),
                    fill("#ffffff", 0.025, blur=12))
    ch = P["chalk"]
    handwriting(cv, ["Café Lumen"], 250, 270, HIS, 88, ch, 99, seed=11, align="center", alpha=0.92)
    cv.drawLine(80, 300, 420, 296, stroke(ch, 2.5, a=0.6))
    items = [("espresso", "2.5"), ("cappuccino", "3.2"), ("chai latte", "3.6"), ("rainy-day cocoa", "3.8")]
    for i, (a, b) in enumerate(items):
        yy = 400 + i * 92
        handwriting(cv, [a], 40, yy, HIS, 58, ch, 99, seed=20 + i, alpha=0.9)
        handwriting(cv, [b], 450, yy, HIS, 58, ch, 99, seed=30 + i, alpha=0.9)
    umbrella_doodle(cv, 395, 655, 22, ch, a=0.85, w=2.4)
    handwriting(cv, ["made with love  - L"], 70, 820, HIS, 50, ch, 99, seed=40, alpha=0.88)
    heart(cv, 470, 805, 14, "#ff9a9a", a=0.85, w=2.4)
    for i in range(8):   # little raindrop doodles
        dx, dy = 60 + 420 * hash01(i, 61), 180 + 40 * hash01(i, 62)
        cv.drawPath(ellipse(dx, dy + 6, 5, 7), stroke(ch, 1.8, a=0.5))
    cv.restore()
    # shelf with mugs and jars (under the window)
    cv.drawPath(rrect(600, 860, 520, 22, 4), fill(P["wood_hi"]))
    for i in range(6):
        mx = 630 + i * 80
        c = ["#f3efe6", "#c96f4a", "#f3efe6", "#e2c27a", "#f3efe6", "#6d8f86"][i]
        cv.drawPath(rrect(mx, 800, 52, 60, 8), fill(c))
        cv.drawPath(ellipse(mx + 58, 830, 12, 16), stroke(c, 6))
        cv.drawPath(rrect(mx, 800, 52, 10, 4), fill("#000", 0.12))
    # back counter + espresso machine
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 1120, 2400, 1250), fill(P["wood"]))
    cv.drawRect(skia.Rect.MakeLTRB(-1200, 1108, 2400, 1124), fill(P["wood_hi"]))
    em = rrect(640, 880, 380, 232, 18)
    cv.drawPath(em, fill("#b9c1c9", shader=lin((640, 0), (1020, 0), ["#7d868f", "#e6ebef", "#9aa3ad", "#5d656e"],
                                               [0, 0.3, 0.7, 1])))
    cv.drawPath(rrect(660, 900, 340, 40, 8), fill("#2a2e33"))
    for gx in (720, 830, 940):
        cv.drawPath(rrect(gx - 22, 980, 44, 26, 6), fill("#2a2e33"))
        cv.drawLine(gx, 1006, gx, 1040, stroke("#3a3f45", 10))
    cv.drawCircle(1000 - 40, 920, 10, fill("#c0392b"))
    # steam from the machine
    for i in range(3):
        u = (t * 0.4 + i / 3) % 1.0
        sx = 760 + 70 * i + 20 * math.sin(t * 2 + i)
        cv.drawPath(ellipse(sx, 860 - u * 260, 30 + 60 * u, 40 + 50 * u), fill("#ffffff", 0.10 * (1 - u), blur=20))
    # pendant bulbs
    for i, bx in enumerate((150, 560, 960)):
        _bulb(cv, bx, 60 + 30 * (i % 2), t, i)


def cafe_counter(cv, t, y=1520, splash=None):
    """Front counter (closest layer), with a pastry dome and a tip jar."""
    P = CAFE
    cv.drawRect(skia.Rect.MakeLTRB(-1200, y, 2400, 3000), fill(P["counter"]))
    for i in range(-12, 26):
        cv.drawLine(i * 70, y + 40, i * 70, 3000, stroke(shade(P["counter"], 0.75), 4))
        cv.drawLine(i * 70 + 4, y + 40, i * 70 + 4, 3000, stroke(shade(P["counter"], 1.25), 1.5, a=0.6))
    top = skia.Rect.MakeLTRB(-1200, y - 26, 2400, y + 30)
    cv.drawRect(top, fill(P["counter_top"], shader=lin((0, y - 26), (0, y + 30), [shade(P["counter_top"], 1.3),
                                                                                    P["counter_top"],
                                                                                    shade(P["counter_top"], 0.7)])))
    cv.drawRect(skia.Rect.MakeLTRB(-1200, y - 26, 2400, y - 20), fill("#ffe2b0", 0.35))
    # pastry dome (left)
    cv.drawPath(rrect(-40, y - 46, 260, 22, 8), fill("#d9d2c4"))
    for i in range(3):
        cv.drawPath(ellipse(20 + i * 75, y - 66, 34, 18), fill("#d99a45"))
        cv.drawPath(ellipse(20 + i * 75, y - 72, 22, 8), fill("#f0c170", 0.8))
    dome = skia.Path()
    dome.moveTo(-30, y - 40)
    dome.cubicTo(-30, y - 250, 210, y - 250, 210, y - 40)
    cv.drawPath(dome, fill("#dfe9ff", 0.10))
    cv.drawPath(dome, stroke("#ffffff", 3, a=0.35))
    cv.drawLine(40, y - 200, 20, y - 110, stroke("#ffffff", 8, a=0.25, blur=3))
    # tip jar (right)
    cv.drawPath(rrect(880, y - 130, 90, 110, 16), fill("#cfe3f0", 0.25))
    cv.drawPath(rrect(880, y - 130, 90, 110, 16), stroke("#ffffff", 2.5, a=0.4))
    cv.drawPath(rrect(895, y - 70, 60, 46, 8), fill("#5a8a4a", 0.7))
    handwriting(cv, ["tips ♡"], 886, y - 150, HIS, 34, "#f2efe6", 99, seed=70)
    if splash:
        splash(cv)


def boy_back(cv, x, y, s, st):
    """The boy seen from behind, at the back counter (hoodie, apron straps, wet hair)."""
    P = C.BOY
    t = st.get("t", 0.0)
    c = (x, y)
    p = lambda a, b: C._p(c, s, a, b)  # noqa: E731
    breathe = math.sin(2 * math.pi * t / 3.2) * 1.0
    lean = st.get("lean", 0.0)
    # torso: grey hoodie
    hood = P["hood"]
    torso = spline([p(*q) for q in [(-36, 92 + breathe), (-104, 118), (-124, 180), (-132, 420), (132, 420),
                                    (124, 180), (104, 118), (36, 92 + breathe)]], tension=0.4)
    cv.drawPath(torso, fill(hood, shader=lin(p(-120, 100), p(120, 420), [shade(hood, 1.15), hood, P["hood_sh"]])))
    # sleeves pushed up, arms forward (working at the machine): only the shoulders show
    for sd in (-1, 1):
        cv.drawPath(ellipse(*p(sd * 112, 170), 30 * s, 60 * s), fill(shade(hood, 0.92)))
    # hood bunched at the nape
    cv.drawPath(spline([p(*q) for q in [(-64, 66), (0, 52), (64, 66), (74, 116), (0, 132), (-74, 116)]]),
                fill(P["hood_sh"]))
    if st.get("wet", 0.0) > 0:   # soaked: darker, with water running down
        cv.save()
        cv.clipPath(torso, doAntiAlias=True)
        cv.drawPath(torso, fill(P["hood_wet"], 0.6 * st["wet"]))
        for i in range(10):
            xx = -110 + 220 * hash01(i, 91)
            cv.drawLine(*p(xx, 120 + 60 * hash01(i, 92)), *p(xx + 4, 300 + 100 * hash01(i, 93)),
                        stroke("#cfe3ff", 2.0 * s, a=0.25 * st["wet"]))
        cv.restore()
    if st.get("apron", True):   # apron straps crossing on his back + neck loop
        ap = "#2a1d17"
        for sd in (-1, 1):
            cv.drawLine(*p(sd * 24, 92), *p(-sd * 96, 400), stroke(ap, 16 * s))
        cv.drawLine(*p(-30, 70), *p(30, 70), stroke(ap, 9 * s))
    # neck
    cv.drawPath(rrect(*p(-16, 30), 32 * s, 50 * s, 12 * s), fill(P["skin_sh"]))
    # head from behind: ears + a full head of wet, clumped black hair
    with Xf(cv, *p(0, 0), rot=lean * 6):
        q = lambda a, b: (a * s, b * s)  # noqa: E731
        for sd in (-1, 1):
            cv.drawPath(ellipse(*q(sd * 52, 6), 9 * s, 15 * s), fill(P["skin_sh"]))
        pts = [(-54, -22), (-56, 14), (-48, 40), (-34, 58), (-22, 50), (-10, 66), (2, 54), (14, 68), (26, 52),
               (38, 60), (48, 38), (56, 10), (54, -24), (40, -58), (0, -76), (-40, -58)]
        hair = spline([q(*a) for a in pts], tension=0.4)
        cv.drawPath(hair, fill(P["hair"], shader=lin(q(0, -76), q(0, 66), [P["hair"], "#1c1f27"])))
        for i, (x0, y0, x1, y1) in enumerate([(-30, -50, -24, 30), (-4, -60, 2, 40), (22, -52, 26, 34)]):
            sp = skia.Path()
            sp.moveTo(*q(x0, y0))
            sp.quadTo(*q((x0 + x1) / 2 + 6, (y0 + y1) / 2), *q(x1, y1))
            cv.drawPath(sp, stroke(P["hair_hi"], 2.4 * s, a=0.45, blur=0.6 * s))
        for i, (xx, yy) in enumerate([(-22, 52), (2, 56), (26, 54)]):   # drips from the nape
            ph = hash01(i, 77)
            u = ((t + ph * 3) % 1.4) / 1.4
            if u < 0.7:
                r = 1.2 + 1.6 * u / 0.7
                cv.drawPath(ellipse(*q(xx, yy + r), r * s * 0.85, r * s * 1.15), fill("#cfe3ff", 0.75))
            else:
                v = (u - 0.7) / 0.3
                cv.drawPath(ellipse(*q(xx, yy + 4 + v * v * 90), 1.4 * s, 3.2 * s), fill("#cfe3ff", 0.7 * (1 - v)))


def mug(cv, x, y, s, rot=0.0, t=0.0, steam=1.0, spill=0.0):
    """White mug of cocoa with cream, at (x, y) (centre), s = px per unit."""
    with Xf(cv, x, y, rot=rot, s=s):
        cv.drawPath(ellipse(44, 2, 16, 22), stroke("#f4f1ea", 9))
        body = rrect(-38, -40, 76, 86, 12)
        cv.drawPath(body, fill("#f4f1ea", shader=lin((-38, 0), (38, 0), ["#d8d3c8", "#ffffff", "#e9e4da", "#bdb7ab"],
                                                     [0, 0.35, 0.7, 1])))
        cv.drawPath(ellipse(0, -40, 38, 9), fill("#e8e2d6"))
        cv.drawPath(ellipse(0, -39, 33, 7), fill("#5a3222"))
        cv.drawPath(ellipse(-4, -42, 22, 6), fill("#fff8ec"))
        cv.drawPath(ellipse(6, -45, 12, 4), fill("#fffdf8"))
        umbrella_doodle(cv, 0, 6, 11, "#1f2f5a", a=0.9, w=2.0)   # a tiny umbrella printed on the mug
        if steam > 0:
            for i in range(3):
                u = (t * 0.5 + i / 3) % 1.0
                sp = skia.Path()
                sx = -14 + i * 14
                sp.moveTo(sx, -50 - u * 20)
                sp.cubicTo(sx - 10, -70 - u * 40, sx + 12, -90 - u * 50, sx + 2 * math.sin(t * 3 + i), -120 - u * 60)
                cv.drawPath(sp, stroke("#ffffff", 5, a=0.22 * steam * (1 - u), blur=2))


def barista(cv, x, y, s, st):
    """The boy as the barista, facing us: wet hair, grey hoodie (sleeves pushed up),
    Cafe Lumen apron, holding a mug at his chest.  st['hands']: 'mug' | 'open'."""
    P = C.BOY
    t = st.get("t", 0.0)
    st = dict(st)
    st.setdefault("blink", C.blink_curve(t, 2.1, 4.3))
    st.setdefault("wet", 0.7)
    c = (x, y)
    p = lambda a, b: C._p(c, s, a, b)  # noqa: E731
    breathe = math.sin(2 * math.pi * t / 3.2) * 1.0
    hood = P["hood"]
    C.boy_hair_back(cv, c, s, st)
    cv.drawPath(rrect(*p(-15, 50), 30 * s, 50 * s, 12 * s), fill(P["skin_sh"]))
    torso = spline([p(*q) for q in [(-38, 92 + breathe), (-96, 110), (-114, 170), (-110, 520), (110, 520),
                                    (114, 170), (96, 110), (38, 92 + breathe)]], tension=0.4)
    cv.drawPath(torso, fill(hood, shader=lin(p(-120, 100), p(120, 520), [shade(hood, 1.15), hood, P["hood_sh"]])))
    cv.drawPath(spline([p(*q) for q in [(-56, 76), (0, 66), (56, 76), (62, 104), (0, 112), (-62, 104)]]),
                fill(P["hood_sh"]))
    for sd in (-1, 1):   # hoodie drawstrings
        cv.drawLine(*p(sd * 12, 104 + breathe), *p(sd * 14, 150), stroke("#d8d8d8", 2.2 * s, a=0.8))
    C._apron(cv, c, s, breathe, bottom=520, ticket=st.get("ticket", 0.0))
    hands = st.get("hands", "mug")
    k = st.get("hands_k", 0.0)   # 0 = holding, 1 = hands thrown open
    mx, my = st.get("mug_at", (0, 300))
    for sd in (-1, 1):
        sh = p(sd * 98, 150)
        el = p(sd * 124, 322)
        hx = lerp(sd * 40, sd * 96, k) + (mx if hands in ("mug", "umbrella") else 0)
        hy = lerp(my + 10, my - 30, k)
        hd = p(hx, hy)
        arm = skia.Path()
        arm.moveTo(*sh)
        arm.lineTo(*el)
        arm.lineTo(*hd)
        cv.drawPath(arm, stroke(P["hood_sh"], 46 * s))
        cv.drawPath(arm, stroke(hood, 40 * s))
        # forearm skin (sleeves pushed up)
        fa = skia.Path()
        fa.moveTo(*C._p(c, s, lerp(sd * 124, hx, 0.3), lerp(322, hy, 0.3)))
        fa.lineTo(*hd)
        cv.drawPath(fa, stroke(P["skin_sh"], 30 * s))
        cv.drawPath(fa, stroke(P["skin"], 24 * s))
    if hands == "mug" and st.get("mug", True):
        mug(cv, *p(mx, my), s * 1.1, rot=st.get("mug_rot", 0.0), t=t, steam=st.get("steam", 1.0))
    if hands == "umbrella":   # Part 3: her umbrella, closed, held out across his hands
        ua = st.get("umb_ang", -12)
        L = 520 * s
        hx0, hy0 = p(-40 + mx, my + 10)
        C.umbrella_closed(cv, (hx0 - 40 * s, hy0 + 4 * s), (hx0 - 40 * s + L * math.cos(math.radians(ua)),
                                                           hy0 + 4 * s + L * math.sin(math.radians(ua))), s * 1.1)
    for sd in (-1, 1):   # hands / fingers over the mug
        hx = lerp(sd * 40, sd * 96, k) + (mx if hands in ("mug", "umbrella") else 0)
        hy = lerp(my + 10, my - 30, k)
        cv.drawPath(ellipse(*p(hx, hy), 17 * s, 20 * s), fill(P["skin"]))
        for f in range(3):
            fy = hy - 10 + f * 9
            cv.drawPath(ellipse(*p(hx - sd * 14 * (1 - k), fy), 9 * s, 5 * s), fill(shade(P["skin"], 0.95)))
    C.head(cv, c, s, P, st, female=False)
    C.boy_hair_front(cv, c, s, st)
    if st.get("rim"):
        C._rim(cv, c, s, st["rim"], False)


def render_cafe(R, st, t):
    """Inside Cafe Lumen.  st: cam (WD.Camera, depths: wall 0.55, boy 0.8,
    counter 1.0, near 1.3), boy {view:'back'|'front', ...}, maya {...},
    mug_fall {t0, x, y}, lightning, dof (wall, boy, counter, near)."""
    from toon import blur_rgba, dof, lit, over_premul
    import engine as E
    cam = st["cam"]
    lg = st.get("lightning", 0.0)
    d_wall, d_boy, d_counter, d_near = st.get("dof", (6.0, 0.0, 4.0, 10.0))
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 0.55):
        cafe_wall(cv, t, lg, st.get("rain", 1.0))
    img = dof(to_bgr_float(s), d_wall, bokeh=1.2, thr=0.6)
    # the boy
    b = st.get("boy")
    if b:
        sb = new_surface()
        cv = sb.getCanvas()
        cv.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(cv, 0.8):
            with lit(cv, b.get("amb", (1.0, 0.9, 0.8)), "#ffcf8a", 0.3, cam.to_screen(0.8, 560, 120),
                     900 * cam.zoom ** cam.q(0.8)):
                if b.get("view", "front") == "back":
                    boy_back(cv, b["x"], b["y"], b["s"], b)
                else:
                    barista(cv, b["x"], b["y"], b["s"], b)
                mf = st.get("mug_fall")
                if mf:
                    mug(cv, mf["x"], mf["y"], mf["s"], rot=mf["rot"], t=t, steam=0.3)
                    for dr in mf.get("drops", []):
                        cv.drawPath(ellipse(*dr), fill("#5a3222", 0.95))
        img = over_premul(img, blur_rgba(to_bgra_float(sb), d_boy))
        if lg > 0:   # cool flash from the window side on him
            pass
    # front counter
    sc = new_surface()
    cv = sc.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    with cam.layer(cv, 1.0):
        with lit(cv, (1.0, 0.92, 0.84)):
            cafe_counter(cv, t, splash=st.get("splash"))
    img = over_premul(img, blur_rgba(to_bgra_float(sc), d_counter))
    m = st.get("maya")
    if m:
        sm = new_surface()
        cv = sm.getCanvas()
        cv.clear(skia.Color4f(0, 0, 0, 0))
        with cam.layer(cv, 1.3):
            with lit(cv, (1.0, 0.9, 0.8), "#ffcf8a", 0.35, cam.to_screen(1.3, 300, 0), 1400 * cam.zoom):
                C.maya(cv, m["x"], m["y"], m["s"], m)
        img = over_premul(img, blur_rgba(to_bgra_float(sm), d_near))
    # warm haze from the bulbs
    img = img + st.get("haze", 0.04) * np.array([0.35, 0.6, 1.0], np.float32)
    if st.get("rain_front", 0) > 0:
        al = R.rain(st.get("seed", 31)).alpha(t, st["rain_front"])
        if al is not None:
            img = E.shade_rain(img, al, st["rain_front"])
    return img


# ================================================================= Part 3 props
def train_ticket(cv, x, y, w=560, rot=-8, t=0.0, day="FRI", time="07:40", alpha=1.0):
    """A one-way train ticket (generic, made-up line), centre (x, y)."""
    h = w * 0.46
    ink, red = "#2b2b2e", "#b3262e"
    with Layer(cv, alpha=alpha):
        with Xf(cv, x, y, rot=rot):
            cv.drawPath(rrect(-w / 2 + 10, -h / 2 + 16, w, h, 10), fill("#000", 0.45, blur=14))
            body = rrect(-w / 2, -h / 2, w, h, 10)
            cv.drawPath(body, fill("#efe6cf", shader=lin((-w / 2, -h / 2), (w / 2, h / 2),
                                                         ["#f6efdc", "#efe6cf", "#ddd2b6"], [0, 0.6, 1])))
            cv.save()
            cv.clipPath(body, doAntiAlias=True)
            cv.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, -h / 2 + h * 0.2), fill(red))
            for i in range(60):   # paper fibres
                cv.drawCircle(-w / 2 + w * hash01(i, 81), -h / 2 + h * hash01(i, 82), 1.2, fill("#c8bc9e", 0.6))
            cv.restore()
            f = lambda sz, b=True: skia.Font(skia.Typeface("DejaVu Sans", skia.FontStyle.Bold() if b else  # noqa
                                                           skia.FontStyle.Normal()), sz)
            u = w / 560
            cv.drawString("CITY RAIL", -w / 2 + 26 * u, -h / 2 + 38 * u, f(30 * u), fill("#f6efdc"))
            cv.drawString("TICKET", w / 2 - 140 * u, -h / 2 + 38 * u, f(26 * u, False), fill("#f6efdc"))
            cv.drawString("ONE WAY", -w / 2 + 26 * u, -h / 2 + 112 * u, f(58 * u), fill(ink))
            cv.drawString(f"{day}  {time}", -w / 2 + 26 * u, -h / 2 + 168 * u, f(40 * u), fill(red))
            cv.drawString("PLATFORM 3  ·  SEAT 14", -w / 2 + 26 * u, -h / 2 + 206 * u, f(22 * u, False), fill(ink))
            cv.drawString("NO RETURN", -w / 2 + 26 * u, -h / 2 + 238 * u, f(20 * u), fill(ink, 0.8))
            for i in range(26):   # barcode
                bw = (2 + 4 * hash01(i, 91)) * u
                cv.drawRect(skia.Rect.MakeXYWH(w / 2 - 170 * u + i * 6 * u, -h / 2 + 140 * u, bw, 90 * u), fill(ink))
            for i in range(9):   # perforated stub edge
                cv.drawCircle(w / 2 - 190 * u, -h / 2 + 70 * u + i * 20 * u, 4 * u, fill("#000", 0.25))


def chalk_text(cv, lines, x, y, size, progress, seed=0, align="center", line_h=None):
    """Chalk handwriting: grainy, a little smudged, written on with `progress`."""
    pen = None
    for dx, dy, a, bleed in ((0, 0, 0.14, 1.2), (1.2, -0.8, 0.62, 0.0), (-0.8, 0.9, 0.5, 0.0)):
        with Xf(cv, dx, dy):
            pen = handwriting(cv, lines, x, y, HIS, size, "#f4f1e8", progress, line_h, seed=seed, align=align,
                              alpha=a, bleed=bleed)
    return pen


def render_chalk(R, st, t):
    """Close-up of the cafe's A-frame chalkboard being written (his hand + chalk).
    st: cam, progress (characters), doodle 0..1, sig 0..1, light ('day'|'rainday')."""
    from toon import dof
    cam = st["cam"]
    s = new_surface()
    cv = s.getCanvas()
    cv.clear(rgb("#000"))
    with cam.layer(cv, 1.0):
        # out-of-focus street behind the board
        cv.drawRect(skia.Rect.MakeLTRB(-800, -800, 1900, 2800), fill("#000", shader=lin((0, -200), (0, 2200),
                    ["#8aa0b8", "#5a5048", "#3a3a40"], [0, 0.5, 1])))
        for i in range(12):
            cv.drawCircle(-300 + 1700 * hash01(i, 5), -200 + 600 * hash01(i, 6), 60 + 80 * hash01(i, 7),
                          fill("#ffd9a0" if i % 3 else "#cfe0ff", 0.25, blur=30))
        # the board in its wooden frame
        frame = rrect(-60, 120, 1200, 1900, 18)
        cv.drawPath(frame, fill("#6b4a30", shader=lin((0, 120), (0, 2020), ["#8a6242", "#6b4a30", "#4a321f"])))
        board = rrect(10, 190, 1060, 1760, 8)
        cv.drawPath(board, fill("#1d2420"))
        cv.save()
        cv.clipPath(board, doAntiAlias=True)
        for i in range(40):   # old chalk smudges
            cv.drawPath(ellipse(20 + 1040 * hash01(i, 11), 200 + 1740 * hash01(i, 12), 120, 30),
                        fill("#ffffff", 0.03, blur=20))
        wiped = st.get("wiped", 0.0)
        lines = ["Rainy-day", "cocoa"]
        if wiped > 0:   # Part 4: wiped clean - only smears are left ... and one small line in the corner
            with Layer(cv, alpha=0.07 * wiped):
                chalk_text(cv, lines, 540, 560, 230, 1e9, seed=5, line_h=250)
                umbrella_doodle(cv, 380, 1010, 110, "#f4f1e8", a=0.85, w=9)
            for i in range(14):
                y = 260 + i * 120 + 30 * hash01(i, 13)
                sm = skia.Path()
                sm.moveTo(-40, y)
                sm.cubicTo(300, y - 80, 700, y + 90, 1120, y - 20)
                cv.drawPath(sm, stroke("#cfd6cf", 120, a=0.05 * wiped, blur=26))
            note_k = st.get("note", 1.0)
            if note_k > 0:
                with Layer(cv, alpha=note_k):
                    chalk_text(cv, ["see you when it rains"], 880, 1790, 46, 1e9, seed=8, align="center")
                    umbrella_doodle(cv, 1000, 1850, 16, "#f4f1e8", a=0.85, w=3)
                    chalk_text(cv, ["- L"], 940, 1880, 36, 1e9, seed=9, align="left")
        pen = chalk_text(cv, lines, 540, 560, 230, st.get("progress", 1e9) if not wiped else 0, seed=5, line_h=250)
        u = st.get("doodle", 0.0)
        if u > 0:
            with Layer(cv, alpha=u):
                umbrella_doodle(cv, 380, 1010, 110 * min(1.0, 0.4 + u), "#f4f1e8", a=0.85, w=9)
        v = st.get("sig", 0.0)
        if v > 0:
            pen = chalk_text(cv, ["- L"], 640, 1110, 170, v * 4, seed=6, align="left")
            if v > 0.8:
                heart(cv, 880, 1160, 40, "#ff9a9a", a=(v - 0.8) / 0.2 * 0.9, w=6)
        cv.restore()
        # his hand with the chalk, following the writing (right hand, arm off-frame bottom-right)
        hx, hy = st.get("hand_at") or (pen if pen else (700, 900))
        if st.get("hand", True):
            sk, sks = C.BOY["skin"], C.BOY["skin_sh"]
            with Xf(cv, hx + 6, hy + 10, rot=-32 + 4 * math.sin(t * 9)):
                arm = skia.Path()
                arm.moveTo(30, 150)
                arm.lineTo(90, 760)
                cv.drawPath(arm, stroke(sks, 120))
                cv.drawPath(arm, stroke(sk, 106, shader=lin((30, 150), (90, 760), [sk, sks])))
                sl = skia.Path()
                sl.moveTo(80, 560)
                sl.lineTo(150, 1300)
                cv.drawPath(sl, stroke(C.BOY["hood_sh"], 170))
                cv.drawPath(sl, stroke(C.BOY["hood"], 154))
                cv.drawPath(ellipse(28, 128, 70, 62), fill(sk))                   # back of the hand
                cv.drawPath(ellipse(52, 150, 40, 40), fill(sks, 0.5, blur=10))
                cv.drawPath(rrect(-9, -6, 18, 78, 6), fill("#f4f1e8"))              # chalk
                cv.drawPath(rrect(-9, -6, 18, 14, 6), fill("#ffffff", 0.9))
                for i, (fx, fy, rx, ry) in enumerate(((-18, 70, 22, 26), (6, 64, 24, 24), (30, 74, 22, 24),
                                                       (50, 92, 18, 22))):
                    cv.drawPath(ellipse(fx, fy, rx, ry), fill(sk))
                    cv.drawPath(ellipse(fx + 4, fy + 8, rx * 0.7, ry * 0.5), fill(sks, 0.35))
                cv.drawPath(ellipse(-34, 112, 20, 34), fill(sk))                  # thumb
                cv.drawPath(ellipse(-30, 120, 12, 22), fill(sks, 0.35))
    img = to_bgr_float(s)
    img = dof(img, st.get("blur", 0.0)) if st.get("blur", 0) > 0.6 else img
    if st.get("rain", 0) > 0.02:
        al = R.rain(st.get("seed", 61)).alpha(t, st["rain"])
        if al is not None:
            import engine as E
            img = E.shade_rain(img, cv2.GaussianBlur(al, (0, 0), 2.5), st["rain"])
    return img


def held_umbrella(cv, hand, s, tilt=-20.0, t=0.0, rain=1.0, openk=1.0, scarf=True):
    """Someone off-frame (left) holds the open navy umbrella out over him:
    her coat sleeve, her hand, the end of a yellow scarf blowing into frame."""
    P = C.MAYA
    hx, hy = hand
    C.umbrella_open(cv, (hx, hy + 4 * s), s, openk=openk, tilt=tilt, t=t, rain=rain)
    sl = skia.Path()
    sl.moveTo(hx - 420 * s, hy + 260 * s)
    sl.quadTo(hx - 200 * s, hy + 120 * s, hx, hy)
    cv.drawPath(sl, stroke(P["coat_sh"], 40 * s))
    cv.drawPath(sl, stroke(P["coat"], 34 * s, shader=lin((hx - 400 * s, hy), (hx, hy), [P["coat_sh"], P["coat"]])))
    cv.drawPath(ellipse(hx, hy, 14 * s, 16 * s), fill(P["skin"]))
    if scarf:
        sw = wobble(t, 1.4, 3.0, 1.0)
        tail = spline([(hx - 470 * s, hy + 330 * s), (hx - 300 * s, hy + 300 * s + sw * 8 * s),
                       (hx - 230 * s, hy + 360 * s + sw * 14 * s), (hx - 300 * s, hy + 400 * s),
                       (hx - 470 * s, hy + 400 * s)])
        cv.drawPath(tail, fill(P["scarf"], shader=lin((hx - 470 * s, 0), (hx - 230 * s, 0),
                                                       [P["scarf_sh"], P["scarf"], P["scarf_hi"]])))
