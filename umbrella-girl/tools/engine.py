"""Tiny cinematic stills-to-video engine for vertical story Shorts.

Each shot is a still image (optionally with a person mask + clean plate for
2.5D parallax) filmed by a virtual camera, then finished with physically
shaded rain, bloom, grade, vignette, film grain and handheld drift.
Captions and title/end cards are drawn with Pillow.

A part's edit file (e.g. part1/edit.py) builds an Edit and calls render().
"""
import math
import os
import subprocess
import sys
from dataclasses import dataclass, field
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_DIR = "/usr/share/fonts/opentype/inter"
F_XBOLD = os.path.join(FONT_DIR, "Inter-ExtraBold.otf")
F_BOLD = os.path.join(FONT_DIR, "Inter-Bold.otf")
F_SEMI = os.path.join(FONT_DIR, "Inter-SemiBold.otf")
F_SYMBOL = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


# ----------------------------------------------------------------- helpers
def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = min(max(u, 0.0), 1.0)
    return u ** 3


def lerp(a, b, u):
    return a + (b - a) * u


def load_rgbf(path):
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(path)
    return img.astype(np.float32) / 255.0


def load_maskf(path, feather=3.0):
    m = cv2.imread(path, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
    if feather:
        m = cv2.GaussianBlur(m, (0, 0), feather)
    return m


@dataclass
class Source:
    img: np.ndarray
    plate: np.ndarray = None
    mask: np.ndarray = None

    @property
    def size(self):
        return self.img.shape[1], self.img.shape[0]


@dataclass
class Shot:
    t0: float
    t1: float
    src: str
    cam0: tuple            # (cx, cy, crop_height) in source pixels
    cam1: tuple
    ease: str = "smooth"   # smooth | linear | out
    parallax: float = 0.0  # 0 = off; 0.5 = background moves half as much
    rain: tuple = (1.0, 1.0)
    grade: str = "night"
    exposure: tuple = (1.0, 1.0)
    handheld: float = 1.0
    whip_in: float = 0.0
    whip_out: float = 0.0
    seed: int = 0
    circle: dict = None    # {"pos": (sx, sy), "r": src_px, "t": start_time}
    flash_in: float = 0.0  # seconds of white flash at the start
    blur: tuple = (0.0, 0.0)
    darken: tuple = (1.0, 1.0)
    label: str = ""


@dataclass
class Edit:
    duration: float
    shots: list
    sources: dict
    words: list = field(default_factory=list)        # [(word, start, end)]
    caption_until: float = 1e9
    title: dict = None
    end_card: dict = None
    bus_wipe: dict = None   # {"t0", "t1", "switch"}


# ----------------------------------------------------------------- camera
def clamp_cam(src_wh, cx, cy, ch):
    sw, sh = src_wh
    ch = min(ch, sh, sw * 16 / 9)
    cw = ch * 9 / 16
    cx = min(max(cx, cw / 2), sw - cw / 2)
    cy = min(max(cy, ch / 2), sh - ch / 2)
    return cx, cy, ch


def cam_matrix(cx, cy, ch, rot=0.0):
    s = H / ch
    M = cv2.getRotationMatrix2D((float(cx), float(cy)), rot, s)
    M[0, 2] += W / 2 - cx
    M[1, 2] += H / 2 - cy
    return M


def warp(img, M, interp=cv2.INTER_CUBIC):
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT101)


# ----------------------------------------------------------------- rain
class Rain:
    """Analytic particle rain (state is a pure function of time, so any frame
    can be rendered independently by any worker)."""

    def __init__(self, seed, wind=0.13):
        r = np.random.default_rng(1000 + seed)
        n_far, n_near = 1300, 150
        self.wind = wind
        self.far = dict(x=r.uniform(-300, W + 300, n_far), y=r.uniform(0, H + 500, n_far),
                        v=r.uniform(52, 80, n_far), L=r.uniform(24, 52, n_far),
                        a=r.uniform(0.25, 0.75, n_far))
        self.near = dict(x=r.uniform(-300, W + 300, n_near), y=r.uniform(0, H + 800, n_near),
                         v=r.uniform(115, 170, n_near), L=r.uniform(130, 260, n_near),
                         a=r.uniform(0.25, 0.6, n_near), th=r.integers(2, 5, n_near))

    def _layer(self, p, t, count, span, thick=None):
        can = np.zeros((H, W), np.uint8)
        y = (p["y"][:count] + p["v"][:count] * t * FPS) % span - (span - H) / 2
        x = p["x"][:count] + self.wind * y
        L = p["L"][:count]
        a = (p["a"][:count] * 255).astype(int)
        for i in range(count):
            x0, y0 = int(x[i]), int(y[i])
            x1, y1 = int(x[i] + self.wind * L[i]), int(y[i] + L[i])
            cv2.line(can, (x0, y0), (x1, y1), int(a[i]),
                     int(thick[i]) if thick is not None else 1, cv2.LINE_AA)
        return can

    def alpha(self, t, intensity):
        if intensity <= 0.01:
            return None
        nf = int(len(self.far["x"]) * min(intensity, 1.4) / 1.4)
        nn = int(len(self.near["x"]) * min(intensity, 1.4) / 1.4)
        far = self._layer(self.far, t, nf, H + 500).astype(np.float32) / 255.0
        far = cv2.GaussianBlur(far, (0, 0), 0.7)
        near = self._layer(self.near, t, nn, H + 800, self.near["th"]).astype(np.float32) / 255.0
        near = cv2.GaussianBlur(near, (0, 0), 3.0)
        return np.clip(far * 0.85 + near * 0.9, 0, 1)


def shade_rain(frame, alpha, intensity):
    """Rain is only visible where light hits it: modulate by blurred scene light."""
    small = cv2.resize(frame, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    light = cv2.GaussianBlur(small, (0, 0), 5)
    light = cv2.resize(light, (W, H), interpolation=cv2.INTER_LINEAR)
    lum = light.mean(axis=2, keepdims=True)
    col = 0.08 + 1.7 * light + 0.6 * lum
    rain = np.clip(alpha[..., None] * col * min(1.0, 0.55 + 0.35 * intensity), 0, 1)
    return 1 - (1 - frame) * (1 - rain)


# ----------------------------------------------------------------- finishing
_VIG = None


def vignette():
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H / 2) / (H / 2)) ** 2)
        _VIG = (1 - 0.42 * np.clip(r / 1.25, 0, 1) ** 2.4)[..., None].astype(np.float32)
    return _VIG


def grade(img, name):
    if name == "night":
        img = img * np.array([1.03, 1.0, 0.98], np.float32)
        img = img + 0.06 * (img - 0.5) * (1 - np.abs(2 * img - 1))
    elif name == "golden":
        img = img * np.array([0.80, 0.97, 1.16], np.float32)
        img = np.power(np.clip(img, 0, 1), 0.82) * 1.05
    elif name == "dusk":
        img = img * np.array([1.10, 1.0, 0.88], np.float32) * 0.92
    elif name == "flash":
        lum = img.mean(axis=2, keepdims=True)
        img = lum * 0.7 + img * 0.3
        img = img * np.array([1.08, 1.0, 0.92], np.float32)
        img = 0.5 + (img - 0.5) * 1.18
    return np.clip(img, 0, 1)


def bloom(img, strength=0.55, thr=0.72):
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip(small - thr, 0, 1)
    hi = cv2.GaussianBlur(hi, (0, 0), 9)
    hi = cv2.resize(hi, (W, H), interpolation=cv2.INTER_LINEAR)
    return img + strength * hi


def grain(img, fi, amount=0.028):
    r = np.random.default_rng(fi * 7919 + 13)
    g = r.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    return img + g[..., None] * amount


def sharpen(img, amt):
    if amt <= 0:
        return img
    b = cv2.GaussianBlur(img, (0, 0), 1.3)
    return img + amt * (img - b)


# ----------------------------------------------------------------- text
_fonts = {}


def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]


_emoji_cache = {}


def emoji_img(ch, px):
    k = (ch, px)
    if k not in _emoji_cache:
        f = ImageFont.truetype(F_EMOJI, 109)
        im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox()).resize((px, px), Image.LANCZOS)
        _emoji_cache[k] = im
    return _emoji_cache[k]


def text_layer(items):
    """items: list of dict(text, font, size, fill, cx, cy, stroke, alpha, scale,
    spans=[(text, fill)], emoji=(ch, px)). Returns RGBA float array."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for it in items:
        if it.get("alpha", 1) <= 0.01:
            continue
        size = int(it["size"] * it.get("scale", 1.0))
        f = font(it["font"], size)
        spans = it.get("spans") or [(it["text"], it.get("fill", (255, 255, 255)))]
        space = f.getlength(" ")
        widths = [f.getlength(s) for s, _ in spans]
        total = sum(widths) + space * (len(spans) - 1)
        em = it.get("emoji")
        if em:
            total += space + em[1] * it.get("scale", 1.0)
        x = it["cx"] - total / 2
        asc, desc = f.getmetrics()
        y = it["cy"] - (asc + desc) / 2
        a = int(255 * it.get("alpha", 1))
        stroke = int(it.get("stroke", 0) * it.get("scale", 1.0))
        d = ImageDraw.Draw(layer)
        ds = ImageDraw.Draw(shadow)
        for (s, fill), w in zip(spans, widths):
            ds.text((x, y + 6), s, font=f, fill=(0, 0, 0, int(a * 0.75)),
                    stroke_width=stroke + 4, stroke_fill=(0, 0, 0, int(a * 0.75)))
            d.text((x, y), s, font=f, fill=tuple(fill) + (a,),
                   stroke_width=stroke, stroke_fill=(0, 0, 0, a))
            x += w + space
        if em:
            px = int(em[1] * it.get("scale", 1.0))
            ei = emoji_img(em[0], px)
            if a < 255:
                ei = ei.copy()
                ei.putalpha(ei.getchannel("A").point(lambda v: v * a // 255))
            layer.alpha_composite(ei, (int(x), int(it["cy"] - px / 2)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    shadow.alpha_composite(layer)
    arr = np.asarray(shadow).astype(np.float32) / 255.0
    return arr


def over(frame_bgr, rgba):
    a = rgba[..., 3:4]
    rgb = rgba[..., [2, 1, 0]]
    return frame_bgr * (1 - a) + rgb * a


# ----------------------------------------------------------------- captions
def _balanced(clause, max_chars):
    """Split one clause into the fewest chunks of <= max_chars, as even as possible."""
    def ln(ws):
        return len(" ".join(w[0] for w in ws))
    n = len(clause)
    best = None
    for k in range(1, n + 1):
        # DP: minimise the longest chunk when cutting into k contiguous pieces
        INF = 10 ** 9
        dp = [[INF] * (n + 1) for _ in range(k + 1)]
        cut = [[0] * (n + 1) for _ in range(k + 1)]
        dp[0][0] = 0
        for j in range(1, k + 1):
            for i in range(1, n + 1):
                for m in range(j - 1, i):
                    v = max(dp[j - 1][m], ln(clause[m:i]))
                    if v < dp[j][i]:
                        dp[j][i], cut[j][i] = v, m
        if dp[k][n] <= max_chars or k == n:
            parts, i = [], n
            for j in range(k, 0, -1):
                m = cut[j][i]
                parts.append(clause[m:i])
                i = m
            best = parts[::-1]
            break
    return best


def build_chunks(words, max_chars=19):
    clauses, cur = [], []
    for w in words:
        cur.append(w)
        if w[0].endswith((".", ",", "?", "!", "...")):
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)
    chunks = []
    for c in clauses:
        chunks += _balanced(c, max_chars)
    out = []
    for i, c in enumerate(chunks):
        start = c[0][1] - 0.06
        nxt = chunks[i + 1][0][1] - 0.06 if i + 1 < len(chunks) else 1e9
        end = min(nxt, c[-1][2] + 0.55)
        out.append(dict(words=c, start=start, end=end))
    return out


def clean_word(w, last):
    w = w.replace("...", "…")
    if last:
        w = w.rstrip(".,")
    else:
        w = w.rstrip(",")
    return w


def caption_items(chunks, t):
    for c in chunks:
        if c["start"] <= t < c["end"]:
            ws = c["words"]
            spans = []
            for i, (w, s, e) in enumerate(ws):
                nxt = ws[i + 1][1] if i + 1 < len(ws) else c["end"]
                active = s - 0.04 <= t < nxt
                spans.append((clean_word(w, i == len(ws) - 1),
                              (255, 214, 77) if active else (255, 255, 255)))
            age = t - c["start"]
            scale = 0.9 + 0.1 * ease_out(age / 0.12)
            alpha = min(1.0, age / 0.06) * min(1.0, (c["end"] - t) / 0.08)
            size = 80
            f = font(F_XBOLD, size)
            tw = sum(f.getlength(s) for s, _ in spans) + f.getlength(" ") * (len(spans) - 1)
            if tw > 880:
                size = int(size * 880 / tw)
            return [dict(font=F_XBOLD, size=size, spans=spans, cx=W / 2, cy=1270,
                         stroke=8, alpha=alpha, scale=scale)]
    return []


# ----------------------------------------------------------------- shot render
class Renderer:
    def __init__(self, edit: Edit):
        self.e = edit
        self.rains = {}
        self.chunks = build_chunks(edit.words)

    def rain(self, seed):
        if seed not in self.rains:
            self.rains[seed] = Rain(seed)
        return self.rains[seed]

    def shot_at(self, t):
        for s in self.e.shots:
            if s.t0 <= t < s.t1:
                return s
        return self.e.shots[-1]

    def render_shot(self, s: Shot, t, fi):
        src = self.e.sources[s.src]
        dur = max(s.t1 - s.t0, 1e-3)
        u = (t - s.t0) / dur
        k = {"smooth": smooth, "linear": lambda x: min(max(x, 0), 1), "out": ease_out}[s.ease](u)
        cx, cy, ch = (lerp(a, b, k) for a, b in zip(s.cam0, s.cam1))
        cx0, cy0, ch0 = s.cam0

        # handheld drift (output px) and roll
        ph = s.seed * 1.7
        hx = s.handheld * (3.0 * math.sin(2 * math.pi * 0.31 * t + ph) + 1.6 * math.sin(2 * math.pi * 0.77 * t + 2 * ph))
        hy = s.handheld * (2.4 * math.sin(2 * math.pi * 0.27 * t + 3 * ph) + 1.3 * math.sin(2 * math.pi * 0.61 * t + ph))
        rot = s.handheld * 0.12 * math.sin(2 * math.pi * 0.19 * t + ph)

        # whip pans
        whip_blur = 0
        if s.whip_out and t > s.t1 - s.whip_out:
            v = ease_in((t - (s.t1 - s.whip_out)) / s.whip_out)
            cx += v * ch * 0.55
            whip_blur = int(v * 170)
        if s.whip_in and t < s.t0 + s.whip_in:
            v = 1 - ease_out((t - s.t0) / s.whip_in)
            cx -= v * ch * 0.45
            whip_blur = max(whip_blur, int(v * 170))

        scale = H / ch
        cx_s, cy_s = cx - hx / scale, cy - hy / scale
        cx_s, cy_s, ch_s = clamp_cam(src.size, cx_s, cy_s, ch * 0.985)
        M = cam_matrix(cx_s, cy_s, ch_s, rot)
        fg = warp(src.img, M)
        if s.parallax and src.plate is not None:
            p = s.parallax
            bx, by, bh = cx0 + (cx - cx0) * p, cy0 + (cy - cy0) * p, ch0 + (ch - ch0) * p
            bx, by = bx - hx * p / scale, by - hy * p / scale
            bx, by, bh = clamp_cam(src.size, bx, by, bh * 0.985)
            bg = warp(src.plate, cam_matrix(bx, by, bh, rot * p))
            a = warp(src.mask, M, cv2.INTER_LINEAR)[..., None]
            frame = bg * (1 - a) + fg * a
        else:
            frame = fg

        if scale > 1.6:
            frame = sharpen(frame, min(0.7, (scale - 1.4) * 0.35))
        exp = lerp(s.exposure[0], s.exposure[1], smooth(u))
        exp *= 1 + 0.008 * math.sin(2 * math.pi * 1.7 * t) + 0.005 * math.sin(2 * math.pi * 3.1 * t)
        frame = grade(frame * exp, s.grade)

        ri = lerp(s.rain[0], s.rain[1], smooth(u))
        al = self.rain(s.seed).alpha(t, ri)
        if al is not None:
            frame = shade_rain(frame, al, ri)
        frame = bloom(frame)

        if whip_blur > 2:
            frame = cv2.blur(frame, (whip_blur, 1))
        b = lerp(s.blur[0], s.blur[1], smooth(u))
        if b > 0.3:
            frame = cv2.GaussianBlur(frame, (0, 0), b)
        frame = frame * lerp(s.darken[0], s.darken[1], smooth(u))

        if s.circle:
            frame = self.draw_circle(frame, s, M, t)
        if s.flash_in and t < s.t0 + s.flash_in:
            f = 1 - (t - s.t0) / s.flash_in
            frame = frame * (1 - 0.85 * f) + 0.85 * f
        return frame

    def draw_circle(self, frame, s, M, t):
        c = s.circle
        u = (t - c["t"]) / 0.32
        if u <= 0:
            return frame
        sx, sy = c["pos"]
        ox = M[0, 0] * sx + M[0, 1] * sy + M[0, 2]
        oy = M[1, 0] * sx + M[1, 1] * sy + M[1, 2]
        r = c["r"] * M[0, 0]
        img = (np.clip(frame, 0, 1) * 255).astype(np.uint8)
        glow = np.zeros_like(img)
        ang = 360 * min(u, 1.0)
        axes = (int(r * 1.05), int(r * 1.25))
        cv2.ellipse(glow, (int(ox), int(oy)), axes, -100, 0, ang, (60, 60, 255), 18, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (0, 0), 8)
        img = cv2.add(img, glow)
        cv2.ellipse(img, (int(ox), int(oy)), axes, -100, 0, ang, (50, 50, 240), 8, cv2.LINE_AA)
        return img.astype(np.float32) / 255.0

    def bus_texture(self):
        """Side of a city bus at night, in bus space (width 2.6*W)."""
        if getattr(self, "_bus", None) is None:
            bw = int(2.6 * W)
            r = np.random.default_rng(77)
            yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
            body = np.zeros((H, bw, 3), np.float32)
            body[:] = np.array([0.055, 0.05, 0.045], np.float32)
            body *= (0.8 + 0.4 * (1 - np.abs(yy - 0.45) * 1.6)).clip(0.5, 1.2)
            # specular street-light reflections running along the body
            for y0, amp in ((330, 0.10), (1110, 0.07), (1460, 0.05)):
                g = np.exp(-((np.arange(H) - y0) / 14.0) ** 2)[:, None, None]
                body += g * amp * np.array([0.8, 0.9, 1.0], np.float32)
            # windows: lit ceiling strip, dim warm interior, passenger silhouettes
            x = 60
            while x < bw - 200:
                pw = int(r.uniform(300, 380))
                if x + pw > bw - 140:
                    break
                y0, y1 = 590, 930
                win = np.zeros((y1 - y0, pw - 36, 3), np.float32)
                gy = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]
                win += np.array([0.10, 0.16, 0.22], np.float32) * (1.25 - 0.6 * gy)
                win[:30] += np.array([0.35, 0.50, 0.62], np.float32)
                for _ in range(r.integers(0, 3)):
                    cx = int(r.uniform(30, pw - 70))
                    cv2.ellipse(win, (cx, 210), (32, 40), 0, 0, 360, (0.03, 0.03, 0.035), -1)
                    cv2.rectangle(win, (cx - 55, 245), (cx + 55, 340), (0.03, 0.03, 0.035), -1)
                body[y0:y1, x + 18:x + pw - 18] = win
                x += pw
            # destination-light amber marker near the front, wheel arches
            body[1290:1310, bw - 120:bw - 60] = np.array([0.1, 0.55, 1.0], np.float32)
            for wx in (int(bw * 0.18), int(bw * 0.78)):
                cv2.circle(body, (wx, 1830), 190, (0.012, 0.012, 0.012), -1)
            self._bus = body
        return self._bus

    def bus_overlay(self, frame, t):
        bw = self.e.bus_wipe
        u = (t - bw["t0"]) / (bw["t1"] - bw["t0"])
        if not 0 <= u <= 1:
            return frame
        tex = self.bus_texture()
        body_w = tex.shape[1]
        x0 = int(lerp(-body_w, W, u))
        canvas = np.zeros((H, W, 3), np.float32)
        mask = np.zeros((H, W), np.float32)
        a, b = max(0, x0), min(W, x0 + body_w)
        if b > a:
            canvas[:, a:b] = tex[:, a - x0:b - x0]
            mask[:, a:b] = 1.0
        canvas = cv2.blur(canvas, (120, 1))
        mask = cv2.blur(mask, (120, 1))[..., None]
        out = frame * (1 - mask) + canvas * mask
        return bloom(out, 0.45, 0.55)

    def frame(self, fi):
        t = fi / FPS
        e = self.e
        if e.bus_wipe and e.bus_wipe["t0"] <= t <= e.bus_wipe["t1"]:
            frame = self.render_shot(self.shot_at(t), t, fi)
            frame = self.bus_overlay(frame, t)
        else:
            frame = self.render_shot(self.shot_at(t), t, fi)

        frame = frame * vignette()
        frame = grain(frame, fi)

        items = []
        if t < e.caption_until:
            items += caption_items(self.chunks, t)
        if e.title and t < e.title["t1"]:
            a = min(1, t / 0.25) * min(1, (e.title["t1"] - t) / 0.4)
            items.append(dict(font=F_SEMI, size=40, text=e.title["text"], cx=W / 2, cy=300,
                              stroke=2, alpha=a * 0.95, fill=(255, 255, 255)))
        if e.end_card and t >= e.end_card["t0"]:
            for ln in e.end_card["lines"]:
                age = t - ln["t"]
                if age <= 0:
                    continue
                k = ease_out(age / 0.4)
                it = dict(ln["item"])
                it["alpha"] = k
                it["cy"] = it["cy"] + (1 - k) * 40
                items.append(it)
        if items:
            frame = over(np.clip(frame, 0, 1), text_layer(items))
        return (np.clip(frame, 0, 1) * 255 + 0.5).astype(np.uint8)


# ----------------------------------------------------------------- output
_R = None


def _init(edit_builder_path):
    global _R
    sys.path.insert(0, os.path.dirname(edit_builder_path))
    ns = {"__file__": os.path.abspath(edit_builder_path), "__name__": "edit"}
    with open(edit_builder_path) as f:
        exec(compile(f.read(), edit_builder_path, "exec"), ns)
    _R = Renderer(ns["build"]())


def _render_range(args):
    a, b, out = args
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
           "-crf", "15", "-pix_fmt", "yuv420p", "-x264-params", "keyint=30", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(a, b):
        p.stdin.write(_R.frame(fi).tobytes())
    p.stdin.close()
    p.wait()
    return out


def render(edit_builder_path, out_path, workers=4, frames=None):
    ns = {"__file__": os.path.abspath(edit_builder_path), "__name__": "edit"}
    with open(edit_builder_path) as f:
        exec(compile(f.read(), edit_builder_path, "exec"), ns)
    edit = ns["build"]()
    n = int(round(edit.duration * FPS))
    tmp = out_path + ".parts"
    os.makedirs(tmp, exist_ok=True)
    rng = frames or (0, n)
    step = math.ceil((rng[1] - rng[0]) / workers)
    jobs = [(i, min(i + step, rng[1]), os.path.join(tmp, f"part_{k:02d}.mp4"))
            for k, i in enumerate(range(rng[0], rng[1], step))]
    with Pool(workers, initializer=_init, initargs=(edit_builder_path,)) as pool:
        parts = pool.map(_render_range, jobs)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        for p in parts:
            f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", lst, "-c", "copy", out_path], check=True)
    return out_path


def still(edit_builder_path, t, out_png):
    _init(edit_builder_path)
    cv2.imwrite(out_png, _R.frame(int(round(t * FPS))))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        still(sys.argv[2], float(sys.argv[3]), sys.argv[4])
    elif mode == "video":
        fr = None
        if len(sys.argv) > 4:
            fr = (int(float(sys.argv[4]) * FPS), int(float(sys.argv[5]) * FPS))
        render(sys.argv[2], sys.argv[3], frames=fr)
