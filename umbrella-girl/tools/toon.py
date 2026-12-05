"""2D animation renderer for The Umbrella Girl.

A part is described by an edit file (e.g. part1/toon_edit.py) whose build()
returns a ToonEdit: a list of shots, where each shot is a function
    state = shot.fn(t_local, t_global)
returning a dict that describes one frame of the street set (camera, time of
day, rain, characters and their poses, focus).  This module turns that state
into pixels: layered vector drawing (skia), depth of field with bokeh, rain,
lighting, bloom, grain, captions and the end card.

usage:
  python3 tools/toon.py still part1/toon_edit.py 12.5 out.png
  python3 tools/toon.py video part1/toon_edit.py out.mp4 [t0 t1]
"""
import math
import os
import subprocess
import sys
from dataclasses import dataclass, field
from multiprocessing import Pool

import cv2
import numpy as np
import skia

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E  # noqa: E402  (rain, captions, text, grain, vignette)
import toon_cafe as CF  # noqa: E402  (Part 2 sets: note inserts, cafe inside)
import toon_chars as C  # noqa: E402
import toon_station as ST  # noqa: E402  (Part 4: the station, the tracks, close-up inserts)
import toon_world as WD  # noqa: E402
from toon_gfx import (ADD, Layer, W, H, ellipse, fill, lin, new_surface, rad, rgb, smooth, stroke,  # noqa: E402
                      to_bgra_float, to_bgr_float)

FPS = 30


@dataclass
class ToonShot:
    t0: float
    t1: float
    fn: object            # fn(u_seconds_into_shot, t_global) -> state dict
    label: str = ""


@dataclass
class ToonEdit:
    duration: float
    shots: list
    words: list = field(default_factory=list)
    caption_until: float = 1e9
    hook: dict = None       # {"lines": [...items], "t1": s}
    end_card: dict = None
    caption_y: int = 1270
    overlays: list = field(default_factory=list)   # [{t0, t1, item, anim: 'stamp'|'fade'|'pop'}]
    caption_mute: list = field(default_factory=list)   # [(t0, t1)] no captions (e.g. the note says it already)


# ----------------------------------------------------------------- focus
_DISC = {}


def _disc(r):
    r = max(1, int(round(r)))
    if r not in _DISC:
        k = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
        cv2.circle(k, (r, r), r, 1.0, -1, cv2.LINE_AA)
        _DISC[r] = k / k.sum()
    return _DISC[r]


def dof(img, sigma, bokeh=1.0, thr=0.5):
    """Lens blur: soft gaussian + disc-shaped bokeh on the bright lights."""
    if sigma < 0.6:
        return img
    if sigma < 4:
        return cv2.GaussianBlur(img, (0, 0), sigma)
    f = 4
    small = cv2.resize(img, (W // f, H // f), interpolation=cv2.INTER_AREA)
    base = cv2.GaussianBlur(small, (0, 0), sigma / f)
    if bokeh > 0:
        hi = np.clip(small - thr, 0, None)
        disc = cv2.filter2D(hi, -1, _disc(sigma * 0.9 / f))
        base = base + disc * 1.6 * bokeh
    return cv2.resize(base, (W, H), interpolation=cv2.INTER_LINEAR)


def blur_rgba(img, sigma):
    if sigma < 0.6:
        return img
    if sigma < 5:
        return cv2.GaussianBlur(img, (0, 0), sigma)
    f = 4
    small = cv2.resize(img, (W // f, H // f), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), sigma / f)
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)


def over_premul(dst, src):
    """src, dst: premultiplied BGRA float; returns BGR(A)."""
    a = src[..., 3:4]
    return src[..., :3] + dst * (1 - a)


# ----------------------------------------------------------------- lighting
def lit(cv, amb, key=None, key_k=0.0, key_pos=None, key_r=900):
    """saveLayer that multiplies everything drawn inside by the ambient colour.
    Call .close() after drawing; optional warm key light is overlaid first."""
    return _Lit(cv, amb, key, key_k, key_pos, key_r)


class _Lit:
    def __init__(self, cv, amb, key, key_k, key_pos, key_r):
        self.cv, self.amb, self.key, self.key_k, self.key_pos, self.key_r = cv, amb, key, key_k, key_pos, key_r

    def __enter__(self):
        r, g, b = self.amb
        m = [r, 0, 0, 0, 0,
             0, g, 0, 0, 0,
             0, 0, b, 0, 0,
             0, 0, 0, 1, 0]
        p = skia.Paint()
        p.setColorFilter(skia.ColorFilters.Matrix(m))
        self.cv.saveLayer(None, p)
        return self.cv

    def __exit__(self, *a):
        if self.key and self.key_k > 0 and self.key_pos:
            kp = skia.Paint(AntiAlias=True)
            kp.setShader(rad(self.key_pos, self.key_r, [(*E_hex(self.key), 1.0), (*E_hex(self.key), 0.0)]))
            kp.setAlphaf(self.key_k)
            kp.setBlendMode(skia.BlendMode.kSrcATop)
            self.cv.save()
            self.cv.resetMatrix()
            self.cv.drawRect(skia.Rect.MakeWH(W, H), kp)
            self.cv.restore()
        self.cv.restore()


def E_hex(c):
    from toon_gfx import hex2t
    return hex2t(c)


# ----------------------------------------------------------------- the set
class Renderer:
    def __init__(self, edit: ToonEdit):
        self.e = edit
        self.chunks = E.build_chunks(edit.words) if edit.words else []
        self.rains = {}

    def rain(self, seed):
        if seed not in self.rains:
            self.rains[seed] = E.Rain(seed)
        return self.rains[seed]

    def shot_at(self, t):
        for s in self.e.shots:
            if s.t0 <= t < s.t1:
                return s
        return self.e.shots[-1]

    # ---------------------------------------------------------- one frame
    def render_state(self, st, t):
        kind = st.get("set", "stop")
        if kind == "kiosk":
            img = self._render_kiosk(st, t)
        elif kind == "note":
            img = CF.render_note(self, st, t)
        elif kind == "cafe":
            img = CF.render_cafe(self, st, t)
        elif kind == "chalk":
            img = CF.render_chalk(self, st, t)
        elif kind == "station":
            img = ST.render_station(self, st, t)
        elif kind == "tracks":
            img = ST.render_tracks(self, st, t)
        elif kind == "insert":
            img = ST.render_insert(self, st, t)
        elif kind == "custom":
            # a set drawn by another project's module: st["render"](renderer, st, t)
            img = st["render"](self, st, t)
        else:
            img = self._render_stop(st, t)
        return self._post(img, st, t)

    def _pal(self, st):
        tod = st.get("tod", ("night",))
        P = WD.palette(*tod) if isinstance(tod, tuple) else WD.palette(tod)
        P.update(st.get("pal_over", {}))
        return P

    def _render_stop(self, st, t):
        t = st.get("tw", t)
        P = self._pal(st)
        cam = st["cam"]
        rain = st.get("rain", 1.0)
        wet = st.get("wet", 1.0)
        dof_bg, dof_fg, dof_ffg = st.get("dof", (3.0, 0.0, 14.0))

        # ---- background group: sky, far side, street
        sb = new_surface()
        cv = sb.getCanvas()
        cv.clear(rgb("#000000"))
        with cam.layer(cv, WD.D_SKY):
            WD.draw_sky(cv, P, t, st.get("lightning", 0.0))
        boy = st.get("boy")
        with cam.layer(cv, WD.D_FAR):
            WD.draw_far(cv, P, t, boy_fn=None, leaves=st.get("leaves", True), umbrella_far=st.get("far_extra"))
        with cam.layer(cv, WD.D_STREET):
            WD.draw_street(cv, P, t, wet)
        if not st.get("fg", True):
            with cam.layer(cv, WD.D_NEAR):
                with lit(cv, P["amb"]):
                    WD.draw_near(cv, P, t, rain, bench=False)
        # reflections live at the depth of what they mirror, clipped to the road
        cv.save()
        cv.concat(cam.matrix(WD.D_STREET))
        cv.clipRect(skia.Rect.MakeLTRB(-3000, WD.CURB_FAR, 4000, WD.CURB_NEAR - 6))
        cv.setMatrix(cam.matrix(WD.D_FAR))
        WD.draw_reflections(cv, P, t, wet)
        cv.setMatrix(cam.matrix(WD.D_STREET))
        WD.draw_puddle_ripples(cv, t, rain, -1500, 2500, WD.CURB_FAR + 10, WD.CURB_NEAR - 10, seed=3, n=70, sy=0.18)
        cv.restore()
        bg = to_bgr_float(sb)
        bg = dof(bg, dof_bg, bokeh=st.get("bokeh", 1.0))
        # the boy and the bus get their own focus plane
        dof_boy = st.get("dof_boy", dof_bg)
        bus = st.get("bus")
        if boy or bus:
            sy = new_surface()
            cv = sy.getCanvas()
            cv.clear(skia.Color4f(0, 0, 0, 0))
            if boy:
                with cam.layer(cv, WD.D_FAR):
                    if boy.get("clip"):
                        cv.clipRect(skia.Rect.MakeLTRB(*boy["clip"]), doAntiAlias=True)
                    with lit(cv, boy.get("amb", tuple(v * 0.82 for v in P["amb"])), "#ffd38a", boy.get("key_k", 0.25),
                             cam.to_screen(WD.D_FAR, WD.LAMP_X, WD.FAR_BASE - 420), 420 * cam.zoom ** cam.q(WD.D_FAR)):
                        who = boy.get("who", "boy")
                        if boy.get("rot"):   # lean (e.g. running): rotate about the feet
                            fx, fy = boy["x"], boy["y"] + 820 * boy["s"]
                            cv.translate(fx, fy)
                            cv.rotate(boy["rot"])
                            cv.translate(-fx, -fy)
                        if boy.get("alpha", 1.0) < 1.0:
                            cv.saveLayerAlpha(None, int(255 * max(0.0, boy["alpha"])))
                        if who == "maya":
                            C.maya(cv, boy["x"], boy["y"], boy["s"], boy)
                        elif who == "maya_back":
                            C.maya_back(cv, boy["x"], boy["y"], boy["s"], boy)
                        elif who == "barista":
                            CF.barista(cv, boy["x"], boy["y"], boy["s"], boy)
                        else:
                            C.boy(cv, boy["x"], boy["y"], boy["s"], boy)
                        for extra in boy.get("extra", []):
                            extra(cv)
                        if boy.get("alpha", 1.0) < 1.0:
                            cv.restore()
            if bus:
                with cam.layer(cv, 0.7):
                    WD.draw_bus(cv, bus["x"], P, t, door=bus.get("door", 0.0), driver_nod=bus.get("nod"))
            layer = blur_rgba(to_bgra_float(sy), dof_boy)
            bg = over_premul(bg, layer)
        # rain behind the shelter (falls over the street)
        if rain > 0.02:
            al = self.rain(st.get("seed", 1)).alpha(t, rain)
            if al is not None:
                if dof_bg > 3:
                    al = cv2.GaussianBlur(al, (0, 0), min(dof_bg * 0.25, 6))
                bg = E.shade_rain(bg, al, rain)

        # ---- near group: pavement, bench, umbrella, Maya
        img = bg
        if st.get("fg", True):
            sf = new_surface()
            cv = sf.getCanvas()
            cv.clear(skia.Color4f(0, 0, 0, 0))
            with cam.layer(cv, WD.D_NEAR):
                with lit(cv, P["amb"], P["key"], P["key_k"], cam.to_screen(WD.D_NEAR, 540, 120), 1500 * cam.zoom):
                    WD.draw_near(cv, P, t, rain, bench=st.get("bench", True), sign=st.get("sign", False))
                    ub = st.get("umb_bench")
                    if ub is not None:
                        C.umbrella_closed(cv, ub.get("handle", WD.UMB_HANDLE), ub.get("tip", WD.UMB_TIP), 1.0)
                    for item in st.get("near_extra", []):
                        item(cv)
                    m = st.get("maya")
                    if m:
                        cv.drawPath(ellipse(m["x"], m.get("feet", WD.MAYA_FEET) + 4, 95 * m["s"] / 0.75,
                                            16 * m["s"] / 0.75), fill("#000", 0.45, blur=10))
                        C.maya(cv, m["x"], m["y"], m["s"], m)
                if st.get("led"):
                    WD.draw_led(cv, *st.get("led_pos", (296, 692)), st["led"], t, st.get("led_blink", False))
            fg = to_bgra_float(sf)
            fg = blur_rgba(fg, dof_fg)
            img = over_premul(img, fg)

        # ---- foreground frame: shelter roof + glass
        if st.get("shelter", True):
            ss = new_surface()
            cv = ss.getCanvas()
            cv.clear(skia.Color4f(0, 0, 0, 0))
            with cam.layer(cv, WD.D_FG):
                WD.draw_shelter_fg(cv, P, t, rain, glass=st.get("glass", False), roof=st.get("roof", True),
                                   led=None)
            ff = blur_rgba(to_bgra_float(ss), dof_ffg)
            img = over_premul(img, ff)

        # ---- rain in front of everything (camera out in the rain)
        rf = st.get("rain_front", 0.0)
        if rf > 0.02:
            al = self.rain(st.get("seed", 1) + 50).alpha(t, rf)
            if al is not None:
                img = E.shade_rain(img, al * 0.8, rf)
        return img

    def _render_kiosk(self, st, t):
        P = self._pal(st)
        cam = st["cam"]
        s = new_surface()
        cv = s.getCanvas()
        with cam.layer(cv, 1.0):
            WD.draw_kiosk_set(cv, P, t, st.get("nod", 0.0))
        img = to_bgr_float(s)
        img = dof(img, st.get("dof", (2.0,))[0] if isinstance(st.get("dof"), tuple) else 2.0)
        # Maya's umbrella in the near foreground
        s2 = new_surface()
        cv = s2.getCanvas()
        cv.clear(skia.Color4f(0, 0, 0, 0))
        with lit(cv, P["amb"]):
            C.umbrella_open(cv, (180, 2050), 2.6, openk=1.0, tilt=12, t=t, rain=1.0)
        fg = blur_rgba(to_bgra_float(s2), 6)
        img = over_premul(img, fg)
        al = self.rain(st.get("seed", 3)).alpha(t, st.get("rain", 1.0))
        if al is not None:
            img = E.shade_rain(img, al, st.get("rain", 1.0))
        return img

    # ---------------------------------------------------------- finishing
    def _post(self, img, st, t):
        exp = st.get("exposure", 1.0)
        img = img * exp
        g = st.get("grade", "night")
        if g == "flash":
            lum = img.mean(axis=2, keepdims=True)
            img = lum * 0.65 + img * 0.35
            img = img * np.array([1.06, 1.0, 0.92], np.float32)
            img = 0.5 + (img - 0.5) * 1.15
        elif g == "warm":
            img = img * np.array([0.9, 1.0, 1.1], np.float32)
        elif g == "memory":
            # "previously": washed-out, slightly sepia, soft and a little flickery
            lum = img.mean(axis=2, keepdims=True)
            img = lum * 0.6 + img * 0.4
            img = img * np.array([0.86, 0.98, 1.1], np.float32) * (0.97 + 0.03 * math.sin(t * 37))
            img = 0.06 + img * 0.92
        elif g == "past":
            # Part 3's flashback (one year ago): warm, faded film with a soft glow and a
            # little gate weave, clearly different from the cool "previously" recap
            lum = img.mean(axis=2, keepdims=True)
            img = lum * 0.5 + img * 0.5
            img = img * np.array([0.74, 0.93, 1.13], np.float32) * (0.96 + 0.04 * math.sin(t * 29) * math.sin(t * 7))
            img = 0.07 + img * 0.9
            img = img + 0.18 * cv2.GaussianBlur(img, (0, 0), 14)
            wx, wy = 2.0 * math.sin(t * 13.1), 1.5 * math.sin(t * 9.7 + 1)
            img = cv2.warpAffine(img, np.float32([[1, 0, wx], [0, 1, wy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        img = E.bloom(np.clip(img, 0, 1.5), st.get("bloom", 0.6), 0.7)
        lg = st.get("lightning", 0.0)
        if lg > 0:
            img = img + lg * 0.35 * np.array([1.0, 0.92, 0.85], np.float32)
        c = st.get("circle")
        if c:
            img = self._circle(img, *c)
        fl = st.get("flash", 0.0)
        if fl > 0:
            img = img * (1 - 0.85 * fl) + 0.85 * fl
        wb = st.get("whip", 0.0)
        if wb > 2:
            img = cv2.blur(img, (int(wb), 1))
        bl = st.get("blur", 0.0)
        if bl > 0.5:
            img = cv2.GaussianBlur(img, (0, 0), bl)
        img = img * st.get("darken", 1.0)
        if g == "past":   # film dust and the odd scratch
            rng = np.random.default_rng(int(t * 30))
            for _ in range(rng.integers(2, 6)):
                x, y = int(rng.uniform(0, W)), int(rng.uniform(0, H))
                cv2.circle(img, (x, y), int(rng.uniform(1, 3)), (0.92, 0.95, 0.98), -1, cv2.LINE_AA)
            if rng.random() < 0.25:
                x = int(rng.uniform(80, W - 80))
                cv2.line(img, (x, 0), (x + int(rng.uniform(-6, 6)), H), (0.85, 0.88, 0.9), 1, cv2.LINE_AA)
        return img

    def _circle(self, img, pos, r, u):
        if u <= 0:
            return img
        ox, oy = pos
        im8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
        glow = np.zeros_like(im8)
        ang = 360 * min(u, 1.0)
        axes = (int(r * 1.0), int(r * 1.25))
        cv2.ellipse(glow, (int(ox), int(oy)), axes, -100, 0, ang, (60, 60, 255), 18, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (0, 0), 8)
        im8 = cv2.add(im8, glow)
        cv2.ellipse(im8, (int(ox), int(oy)), axes, -100, 0, ang, (50, 50, 240), 8, cv2.LINE_AA)
        return im8.astype(np.float32) / 255.0

    def frame(self, fi):
        t = fi / FPS
        e = self.e
        sh = self.shot_at(t)
        st = sh.fn(t - sh.t0, t)
        img = self.render_state(st, t)
        img = img * E.vignette()
        img = E.grain(img, fi, 0.022)
        items = []
        muted = any(a <= t < b for a, b in e.caption_mute)
        if t < e.caption_until and self.chunks and not muted:
            for it in E.caption_items(self.chunks, t):
                it["cy"] = e.caption_y
                items.append(it)
        if e.hook and t < e.hook["t1"]:
            for ln in e.hook["lines"]:
                age = t - ln.get("t", 0.0)
                if age <= 0:
                    continue
                k = E.ease_out(age / 0.25)
                it = dict(ln["item"])
                it["alpha"] = min(k, (e.hook["t1"] - t) / 0.3)
                it["scale"] = 0.85 + 0.15 * k
                items.append(it)
        for ov in e.overlays:
            if not (ov["t0"] <= t < ov["t1"]):
                continue
            age, left = t - ov["t0"], ov["t1"] - t
            it = dict(ov["item"])
            anim = ov.get("anim", "fade")
            fade_out = min(1.0, left / ov.get("out", 0.2))
            if anim == "stamp":
                k = E.ease_out(min(age / 0.18, 1.0))
                it["scale"] = 1.0 + 0.6 * (1 - k)
                it["alpha"] = min(k * 1.2, 1.0) * fade_out
            elif anim == "cut":      # no fade at all (a counter rolling frame by frame)
                it["alpha"] = 1.0
            elif anim == "pop":
                k = E.ease_out(min(age / 0.25, 1.0))
                it["scale"] = 0.85 + 0.15 * k
                it["alpha"] = k * fade_out
            else:
                it["alpha"] = min(age / 0.25, 1.0) * fade_out
            items.append(it)
        if e.end_card and t >= e.end_card["t0"]:
            for ln in e.end_card["lines"]:
                age = t - ln["t"]
                if age <= 0:
                    continue
                k = E.ease_out(age / 0.4)
                it = dict(ln["item"])
                it["alpha"] = k
                it["cy"] = it["cy"] + (1 - k) * 40
                items.append(it)
        if items:
            img = E.over(np.clip(img, 0, 1), E.text_layer(items))
        return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


# ----------------------------------------------------------------- output
_R = None


def _load(edit_path):
    sys.path.insert(0, os.path.dirname(os.path.abspath(edit_path)))
    ns = {"__file__": os.path.abspath(edit_path), "__name__": "toon_edit"}
    with open(edit_path) as f:
        exec(compile(f.read(), edit_path, "exec"), ns)
    return ns["build"]()


def _init(edit_path):
    global _R
    _R = Renderer(_load(edit_path))


def _render_range(args):
    a, b, out = args
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
           "-crf", "16", "-pix_fmt", "yuv420p", "-x264-params", "keyint=30", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(a, b):
        p.stdin.write(_R.frame(fi).tobytes())
    p.stdin.close()
    p.wait()
    return out


def render(edit_path, out_path, workers=4, frames=None):
    edit = _load(edit_path)
    n = int(round(edit.duration * FPS))
    tmp = out_path + ".parts"
    os.makedirs(tmp, exist_ok=True)
    rng = frames or (0, n)
    chunk = 15  # interleave small chunks so slow shots spread over workers
    jobs = [(i, min(i + chunk, rng[1]), os.path.join(tmp, f"part_{k:04d}.mp4"))
            for k, i in enumerate(range(rng[0], rng[1], chunk))]
    with Pool(workers, initializer=_init, initargs=(edit_path,)) as pool:
        parts = pool.map(_render_range, jobs, chunksize=1)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        for p in parts:
            f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", lst, "-c", "copy", out_path], check=True)
    return out_path


def still(edit_path, t, out_png):
    _init(edit_path)
    cv2.imwrite(out_png, _R.frame(int(round(t * FPS))))


def sheet(edit_path, out_jpg, times, cols=6, scale=0.25):
    _init(edit_path)
    tiles = []
    for tt in times:
        im = _R.frame(int(round(tt * FPS)))
        im = cv2.resize(im, (int(W * scale), int(H * scale)), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f"{tt:.1f}", (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        tiles.append(im)
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    cv2.imwrite(out_jpg, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        still(sys.argv[2], float(sys.argv[3]), sys.argv[4])
    elif mode == "sheet":
        sheet(sys.argv[2], sys.argv[3], [float(x) for x in sys.argv[4:]])
    elif mode == "video":
        fr = None
        if len(sys.argv) > 4:
            fr = (int(float(sys.argv[4]) * FPS), int(float(sys.argv[5]) * FPS))
        render(sys.argv[2], sys.argv[3], frames=fr)
