"""Small vector-drawing layer on top of skia for the 2D animation.

Everything is drawn with anti-aliased paths: smooth closed shapes come from
Catmull-Rom splines through a handful of control points, so characters and
props stay clean at any zoom.
"""
import math

import numpy as np
import skia

W, H = 1080, 1920


# ----------------------------------------------------------------- colour
def rgb(h, a=1.0):
    """'#rrggbb' or (r,g,b) 0-255 -> skia Color4f-compatible int (ARGB)."""
    if isinstance(h, str):
        h = h.lstrip("#")
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    else:
        r, g, b = (int(max(0, min(255, round(v)))) for v in h[:3])
    return skia.Color(r, g, b, int(max(0, min(1, a)) * 255))


def mix(c1, c2, u):
    """mix two '#rrggbb' / tuples -> tuple"""
    a = hex2t(c1)
    b = hex2t(c2)
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def hex2t(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        if len(c) == 3:
            c = "".join(ch * 2 for ch in c)
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    return tuple(c[:3])


def shade(c, k):
    """multiply brightness"""
    t = hex2t(c)
    return tuple(min(255, v * k) for v in t)


# ----------------------------------------------------------------- paints
def fill(c, a=1.0, blur=0.0, blend=None, shader=None):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kFill_Style)
    p.setColor(rgb(c, a))
    if shader is not None:
        p.setShader(shader)
        p.setAlphaf(a)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend:
        p.setBlendMode(blend)
    return p


def stroke(c, w, a=1.0, blur=0.0, cap="round", blend=None, shader=None):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    p.setColor(rgb(c, a))
    p.setStrokeCap({"round": skia.Paint.kRound_Cap, "butt": skia.Paint.kButt_Cap,
                    "square": skia.Paint.kSquare_Cap}[cap])
    p.setStrokeJoin(skia.Paint.kRound_Join)
    if shader is not None:
        p.setShader(shader)
        p.setAlphaf(a)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend:
        p.setBlendMode(blend)
    return p


def lin(p0, p1, cols, pos=None):
    return skia.GradientShader.MakeLinear(
        [skia.Point(*p0), skia.Point(*p1)],
        [rgb(c) if not (isinstance(c, tuple) and len(c) == 4) else rgb(c[:3], c[3]) for c in cols],
        pos)


def rad(c, r, cols, pos=None):
    return skia.GradientShader.MakeRadial(
        skia.Point(*c), max(r, 0.01),
        [rgb(c_) if not (isinstance(c_, tuple) and len(c_) == 4) else rgb(c_[:3], c_[3]) for c_ in cols],
        pos)


ADD = skia.BlendMode.kPlus
SCREEN = skia.BlendMode.kScreen
MULT = skia.BlendMode.kMultiply
SRC_ATOP = skia.BlendMode.kSrcATop


# ----------------------------------------------------------------- paths
def spline(pts, closed=True, tension=0.5):
    """Smooth path through pts (Catmull-Rom -> cubic Bezier)."""
    path = skia.Path()
    n = len(pts)
    if n < 2:
        return path
    P = [tuple(p) for p in pts]
    path.moveTo(*P[0])
    rng_ = range(n) if closed else range(n - 1)
    for i in rng_:
        p0 = P[(i - 1) % n] if (closed or i > 0) else P[i]
        p1 = P[i]
        p2 = P[(i + 1) % n]
        p3 = P[(i + 2) % n] if (closed or i + 2 < n) else P[(i + 1) % n]
        k = tension / 3.0 * 2
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 2, p1[1] + (p2[1] - p0[1]) * k / 2)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 2, p2[1] - (p3[1] - p1[1]) * k / 2)
        path.cubicTo(*c1, *c2, *p2)
    if closed:
        path.close()
    return path


def poly(pts, closed=True):
    path = skia.Path()
    path.moveTo(*pts[0])
    for p in pts[1:]:
        path.lineTo(*p)
    if closed:
        path.close()
    return path


def rrect(x, y, w, h, r):
    path = skia.Path()
    path.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r))
    return path


def ellipse(cx, cy, rx, ry):
    path = skia.Path()
    path.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    return path


def bez(p0, c0, c1, p1):
    path = skia.Path()
    path.moveTo(*p0)
    path.cubicTo(*c0, *c1, *p1)
    return path


def quad(p0, c, p1):
    path = skia.Path()
    path.moveTo(*p0)
    path.quadTo(*c, *p1)
    return path


# ----------------------------------------------------------------- canvas
class Layer:
    """Context manager: saveLayer with optional blur / opacity."""

    def __init__(self, cv, blur=0.0, alpha=1.0, blend=None):
        self.cv, self.blur, self.alpha, self.blend = cv, blur, alpha, blend

    def __enter__(self):
        p = skia.Paint()
        if self.blur > 0.3:
            p.setImageFilter(skia.ImageFilters.Blur(self.blur, self.blur, skia.TileMode.kDecal))
        if self.alpha < 0.999:
            p.setAlphaf(max(0.0, self.alpha))
        if self.blend:
            p.setBlendMode(self.blend)
        self.cv.saveLayer(None, p)
        return self.cv

    def __exit__(self, *a):
        self.cv.restore()


class Xf:
    """Context manager: save/translate/rotate/scale/restore."""

    def __init__(self, cv, tx=0.0, ty=0.0, s=1.0, rot=0.0, sx=None, sy=None):
        self.cv, self.tx, self.ty, self.s, self.rot = cv, tx, ty, s, rot
        self.sx, self.sy = sx, sy

    def __enter__(self):
        self.cv.save()
        self.cv.translate(self.tx, self.ty)
        if self.rot:
            self.cv.rotate(self.rot)
        sx = self.sx if self.sx is not None else self.s
        sy = self.sy if self.sy is not None else self.s
        if sx != 1 or sy != 1:
            self.cv.scale(sx, sy)
        return self.cv

    def __exit__(self, *a):
        self.cv.restore()


def new_surface(w=W, h=H):
    return skia.Surface(w, h)


def to_bgr_float(surface):
    """skia surface -> float32 BGR in [0,1] (premultiplied over black)."""
    arr = surface.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)
    return arr[..., :3].astype(np.float32) / 255.0


def to_bgra_float(surface):
    """skia surface -> float32 BGRA in [0,1], premultiplied (what over_premul expects).
    toarray() defaults to unpremultiplied pixels; Parts 1-2 were rendered with that,
    which blew faint light-coloured soft edges up to full brightness."""
    arr = surface.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType,
                                              alphaType=skia.kPremul_AlphaType)
    return arr.astype(np.float32) / 255.0


# ----------------------------------------------------------------- noise / hashing
def hash01(*xs):
    """deterministic pseudo-random in [0,1) from ints/floats"""
    h = 0
    for x in xs:
        h = (h * 1000003) ^ int(x * 1000) & 0xFFFFFFFF
        h = (h ^ (h >> 13)) * 0x5bd1e995 & 0xFFFFFFFF
    h ^= h >> 15
    return (h & 0xFFFFFF) / float(0x1000000)


def wobble(t, f, seed=0.0, amp=1.0):
    """sum of two sines: organic idle motion"""
    return amp * (0.65 * math.sin(2 * math.pi * f * t + seed * 2.3)
                  + 0.35 * math.sin(2 * math.pi * f * 2.13 * t + seed * 5.1))


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = clamp(u)
    return u ** 3


def ease_io(u):
    u = clamp(u)
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def lerp(a, b, u):
    return a + (b - a) * u


def lerp_pt(p, q, u):
    return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)


def blink_curve(t, seed=0.0, period=3.7):
    """0 = open, 1 = closed; quick natural blinks at irregular intervals"""
    # irregular schedule: blink times derived from hashed slots
    slot = math.floor((t + seed) / period)
    best = 0.0
    for s in (slot - 1, slot, slot + 1):
        bt = s * period + hash01(s, seed * 10) * period * 0.7 - seed
        d = t - bt
        if 0 <= d < 0.16:
            best = max(best, math.sin(math.pi * d / 0.16))
    return best
