"""Part 1 as a 2D animated short: "Every Time It Rained".

Every frame is drawn in code (tools/toon_*.py): no photos, no AI images.
Shot times follow the voiceover's word timings (audio/voiceover_take2_words.json).

Hidden boy (before the reveal at 39.9 s), for rewatchers:
  S01 bokeh behind the umbrella   S02 under the lamp   S03 turns away when she looks around
  S06 the blur that takes the umbrella at dusk   S07 walking away in the rain
  S09 under the lamp as she walks by   S10b in the cafe window   S12a under the lamp
"""
import json
import math
import os

import toon as T
import toon_chars as C
import toon_world as WD
import engine as E
from toon_gfx import Layer, clamp, ease_in, ease_out, ease_io, fill, hash01, lerp, smooth

HERE = os.path.dirname(os.path.abspath(__file__))

MS, MX, MF = WD.MAYA_S, WD.MAYA_X, WD.MAYA_FEET
FACE = MF - 820 * MS                        # Maya's face centre (near layer)
BX, BF, BS = WD.BOY_SPOT[0], WD.FAR_BASE, WD.BOY_S
BFACE = BF - 820 * BS                       # boy's face centre (far layer)
NIGHT, DAY = ("night",), ("day",)


# ----------------------------------------------------------------- helpers
def kf(t, keys, ease=smooth):
    """keyframes [(time, value)], value float or tuple"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / max(t1 - t0, 1e-6))
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def pulse(t, at, dur):
    d = t - at
    return math.exp(-d / dur) if d >= 0 else 0.0


def hand(t, amp, zoom, seed=0.0):
    """hand-held drift (screen px) converted to near-plane units"""
    hx = amp * (math.sin(2 * math.pi * 0.31 * t + seed) + 0.5 * math.sin(2 * math.pi * 0.77 * t + 2 * seed))
    hy = amp * (math.sin(2 * math.pi * 0.27 * t + 3 * seed) + 0.5 * math.sin(2 * math.pi * 0.61 * t + seed))
    return hx / zoom, hy / zoom


def cam(c, t, amp=3.0, k=1.0, ref=1.0, seed=0.0):
    cx, cy, z = c
    hx, hy = hand(t, amp, z, seed)
    return WD.Camera(cx + hx, cy + hy, z, k=k, ref=ref)


def maya(t, x=MX, feet=MF, **pose):
    d = dict(x=x, y=feet - 820 * MS, feet=feet, s=MS, t=t)
    d.update(pose)
    return d


def walker(t, x0, x1, t0, t1, stride=150):
    """position, step phase and head bob of someone walking from x0 to x1"""
    u = clamp((t - t0) / (t1 - t0))
    x = lerp(x0, x1, u)
    moving = 0 < u < 1
    step = abs(x - x0) / stride if moving else None
    bob = -abs(math.sin(math.pi * (step or 0))) * 5 if moving else 0.0
    return x, step, bob


def boy_at_spot(t, **pose):
    d = dict(x=BX, y=BFACE, s=BS, t=t, turn=-0.3, look=-0.5)
    d.update(pose)
    return d


def lightning(u, at):
    return clamp(pulse(u, at, 0.06) + 0.7 * pulse(u, at + 0.17, 0.05))


# ================================================================= SHOTS
def s01_hook(u, t):
    """0.00 'Every time it rained, someone left an umbrella' - crane down onto
    the umbrella waiting on the bench, lightning."""
    c = kf(u, [(0.0, (700, 930, 1.35)), (1.25, (470, 1520, 2.5)), (2.3, (470, 1560, 2.75))], ease_io)
    return dict(cam=cam(c, t, 2), rain=1.35, lightning=lightning(u, 0.04),
                dof=(lerp(4, 12, smooth(u / 1.25)), 0, 16), boy=boy_at_spot(t), umb_bench={}, seed=1)


def s02_wide(u, t):
    """2.30 '...at my bus stop.' - Maya walks into the shelter."""
    x, step, bob = walker(t, 1250, MX, 2.3, 3.85)
    turn = kf(t, [(3.7, -0.45), (4.1, -0.75)])
    look = kf(t, [(3.7, -0.4), (4.1, -0.9)])
    c = kf(u, [(0, (560, 1255, 1.22)), (2.55, (575, 1245, 1.3))])
    return dict(cam=cam(c, t, 3), rain=1.2, dof=(2.0, 0, 9), boy=boy_at_spot(t), umb_bench={},
                maya=maya(t, x, MF + bob, step=step, turn=turn, look=look, lookv=0.3, arms="down"),
                led="14  CENTRAL 3'", seed=2)


def s03_pickup(u, t):
    """4.85 'The first time, I thought someone forgot it.' - she picks it up and
    looks around; across the street the boy turns away."""
    holding = t >= 5.45
    turn = kf(t, [(4.85, -0.7), (5.6, -0.45), (6.1, -0.85), (6.75, 0.75), (7.4, 0.15)])
    look = kf(t, [(4.85, -0.9), (5.6, -0.3), (6.1, -1.0), (6.75, 1.0), (7.4, 0.2)])
    lookv = kf(t, [(4.85, 0.8), (5.6, 0.2)])
    pose = dict(turn=turn, look=look, lookv=lookv, arms="cane" if holding else "reach", brow=0.35)
    c = kf(u, [(0, (585, 1330, 1.7)), (2.95, (600, 1318, 1.82))])
    boy = boy_at_spot(t, turn=kf(t, [(6.3, -0.3), (6.8, 0.8)]), look=kf(t, [(6.3, -0.5), (6.8, 0.9)]))
    return dict(cam=cam(c, t, 3, seed=1), rain=1.1, dof=(3.0, 0, 12), boy=boy,
                umb_bench=None if holding else {}, maya=maya(t, **pose), led="14  CENTRAL 2'", seed=3)


def s04_details(u, t):
    """7.80 'Navy blue. Wooden handle. No name.' - the camera travels along the
    umbrella in her hand, then up to her puzzled face."""
    hx, hy = MX - 70 * MS, FACE + 300 * MS
    c = kf(t, [(7.8, (hx + 18, hy + 250, 4.4)), (8.9, (hx + 14, hy + 190, 4.6)),
               (9.35, (hx + 4, hy + 20, 4.9)), (10.25, (hx + 6, hy + 8, 5.0)),
               (10.75, (MX + 5, FACE + 20, 3.7)), (11.5, (MX + 5, FACE + 16, 3.95))], ease_io)
    lookv = kf(t, [(10.3, 0.8), (10.8, 0.0)])
    pose = dict(turn=-0.15, look=kf(t, [(10.3, -0.2), (10.8, 0.15)]), lookv=lookv, arms="cane",
                tipdx=30 + 10 * math.sin(t * 2.2), brow=kf(t, [(10.4, 0.0), (10.9, 0.6)]),
                mouth=kf(t, [(10.6, 0.0), (10.9, 0.12)]))
    return dict(cam=cam(c, t, 2, seed=2), rain=0.9, dof=(14, 0, 30), boy=boy_at_spot(t),
                maya=maya(t, **pose), seed=4)


def s05_day(u, t):
    """11.50 'So when the sun came out, I left it on the bench.'"""
    leaving = t >= 13.4
    x, step, bob = walker(t, MX, 1400, 13.75, 15.3)
    pose = dict(arms="down" if leaving else "cane", turn=kf(t, [(13.0, -0.5), (13.7, 0.5)]),
                look=kf(t, [(13.0, -0.8), (13.7, 0.6)]), lookv=0.2, smile=0.3)
    c = kf(u, [(0, (560, 1255, 1.25)), (3.6, (575, 1245, 1.32))])
    return dict(cam=cam(c, t, 2.5), tod=DAY, rain=0.0, wet=0.7, dof=(1.5, 0, 9),
                flash=clamp(1 - u / 0.35) * 0.9, umb_bench={} if leaving else None,
                maya=maya(t, x, MF + bob, step=step, **pose), led="14  CENTRAL 6'", exposure=1.02, seed=5)


def s06_dusk(u, t):
    """15.10 'By evening... it was gone.' - time-lapse; a blur takes the umbrella."""
    dusk = smooth(u / 0.9)
    lamp = clamp((t - 16.55) / 0.12) * (0.6 + 0.4 * (math.sin(t * 60) > -0.2) if t < 16.9 else 1.0)
    gone = t >= 16.17
    c = kf(u, [(0, (575, 1245, 1.32)), (2.7, (585, 1235, 1.4))])

    def ghost(cv):
        # fast-motion streak of the boy (denim jacket) crossing past the bench
        if 15.9 <= t <= 16.45:
            v = (t - 15.9) / 0.55
            gx = lerp(1300, -300, v)
            for k, al in ((0, 0.4),):
                with Layer(cv, alpha=al):
                    C.boy(cv, gx + k * 55, FACE, MS * 1.02, dict(t=t, turn=-0.8, look=-1, step=v * 6, wet=0.3))
    return dict(cam=cam(c, t, 1.5), tod=("day", "dusk", dusk), tw=15.1 + u * 8, rain=0.0, wet=0.4,
                pal_over=dict(lamp_on=lamp, shelter_light=0.3 + 0.7 * lamp), dof=(1.5, 0, 9),
                umb_bench=None if gone else {}, near_extra=[ghost], led="14  CENTRAL 4'", seed=6)


def s07_rain_again(u, t):
    """17.80 'Then it rained again. And it was back.' - the boy walks away."""
    x, step, bob = walker(t, 1260, 760, 18.35, 19.55)
    pose = dict(arms="down", turn=kf(t, [(19.4, -0.45), (19.85, -0.75)]), look=kf(t, [(19.4, -0.5), (19.85, -1.0)]),
                lookv=0.35, smile=kf(t, [(19.7, 0.0), (20.0, 0.6)]))
    bx, bstep, bbob = walker(t, BX, 1320, 17.8, 20.2, stride=150)
    boy = dict(x=bx, y=BFACE + bbob * BS, s=BS, t=t, turn=0.7, look=0.6, step=bstep)
    c = kf(u, [(0, (565, 1250, 1.22)), (2.2, (585, 1240, 1.32))])
    return dict(cam=cam(c, t, 3), rain=kf(u, [(0, 0.15), (0.8, 1.3)]), dof=(2.0, 0, 9), boy=boy, umb_bench={},
                maya=maya(t, x, MF + bob, step=step, **pose), led="14  CENTRAL 3'", seed=7)


def s08_waiting(u, t):
    """20.00 'Waiting for me.' - close-up, she smiles."""
    c = kf(u, [(0, (760, FACE + 25, 4.3)), (2.35, (760, FACE + 18, 4.75))])
    pose = dict(arms="down", turn=-0.3, look=kf(t, [(21.2, -0.7), (21.7, -0.15)]),
                lookv=kf(t, [(21.2, 0.55), (21.7, 0.0)]), smile=kf(u, [(0, 0.3), (0.7, 0.8)]), wind=0.4)
    return dict(cam=cam(c, t, 2, seed=3), rain=1.0, dof=(16, 0, 30), boy=boy_at_spot(t),
                maya=maya(t, 760, **pose), seed=8)


def falling_leaves(t, n=7, seed=0, x0=-200, x1=1400, y0=600, y1=2100, size=18):
    from toon_gfx import ellipse, Xf
    cols = ["#c9702a", "#a54a22", "#d99a35", "#b8562a"]

    def draw(cv):
        for i in range(n):
            ph = hash01(i, seed, 1)
            per = 4.0 + 3 * hash01(i, seed, 2)
            v = ((t + ph * per) % per) / per
            x = lerp(x0, x1, hash01(i, seed, 3)) + math.sin(t * 1.7 + i) * 60 + v * 160
            y = lerp(y0 - 300, y1, v)
            with Xf(cv, x, y, rot=t * 140 * (0.6 + ph) + i * 40, sx=1.0, sy=0.55 + 0.45 * math.sin(t * 3 + i)):
                cv.drawPath(ellipse(0, 0, size, size * 0.55), fill(cols[i % 4]))
    return draw


def s09a_autumn(u, t):
    """22.35 'This went on all autumn.' - walking under the umbrella, leaves fall."""
    x = 260 + 210 * u
    step = (x - 260) / 140
    bob = -abs(math.sin(math.pi * step)) * 5
    pose = dict(arms="umbrella", open=1.0, urain=1.0, turn=0.35, look=0.3, smile=0.55, step=step, wind=0.5)
    c = (x + 60, 1310, 1.75)
    return dict(cam=cam(c, t, 2.5), rain=1.1, dof=(4.0, 0, 0), boy=boy_at_spot(t), bench=False, shelter=False,
                maya=maya(t, x, MF + bob, **pose), near_extra=[falling_leaves(t, 6, 1, x - 500, x + 700, 900, 1900, 16)],
                rain_front=0.35, seed=9)


def s09b_driver(u, t):
    """24.55 'I asked the driver.' - bus 14 at the stop, the driver shakes his head."""
    nod = math.sin(2 * math.pi * 2.4 * (t - 25.05)) * 0.8 if t > 25.05 else 0.0
    pose = dict(arms="umbrella", open=1.0, urain=1.0, turn=-0.75, look=-1.0, lookv=-0.1)
    c = kf(u, [(0, (470, 1180, 1.6)), (1.4, (455, 1175, 1.7))])
    return dict(cam=cam(c, t, 2.5), rain=1.1, dof=(3.0, 0, 0), bus=dict(x=215, door=1.0, nod=nod),
                bench=False, shelter=False, maya=maya(t, 650, **pose), rain_front=0.3, seed=10)


def s10a_kiosk(u, t):
    """25.95 'The lady at the kiosk.'"""
    nod = math.sin(2 * math.pi * 2.2 * (t - 26.55)) * 0.9 if t > 26.55 else 0.0
    return dict(set="kiosk", cam=WD.Camera(540, 1000, 1.0 + 0.05 * u), nod=nod, rain=1.0, dof=(2.0,), seed=11)


def s10b_nobody(u, t):
    """27.80 'Nobody ever saw who left it.' - the boy watches from the cafe window."""
    pose = dict(arms="cane", turn=-0.25, look=-0.3, lookv=0.6, brow=0.45)
    c = kf(u, [(0, (560, 1250, 1.24)), (2.4, (585, 1232, 1.4))])
    boy = dict(x=300, y=905, s=0.2, t=t, body=False, turn=0.3, look=0.8, lookv=0.2,
               amb=(1.0, 0.82, 0.62), key_k=0.0, wet=0.4)
    return dict(cam=cam(c, t, 2.5), rain=1.0, dof=(2.0, 0, 9), boy=boy, maya=maya(t, **pose),
                led="14  CENTRAL 2'", seed=12)


def s11_mine(u, t):
    """30.20 'I started calling it... my umbrella.' - she twirls it, happy."""
    pose = dict(arms="umbrella", open=1.0, urain=1.0, tilt=7 + 11 * math.sin(2 * math.pi * 0.55 * u), turn=0.15,
                smile=kf(t, [(30.2, 0.5), (31.9, 0.95)]), blink=kf(t, [(31.75, 0.0), (31.95, 1.0)]), wind=0.6)
    c = kf(u, [(0, (MX + 10, FACE + 140, 2.05)), (3.0, (MX + 10, FACE + 110, 2.3))])
    return dict(cam=cam(c, t, 2.5), rain=1.1, dof=(9.0, 0, 0), boy=boy_at_spot(t), bench=False, shelter=False,
                maya=maya(t, **pose), near_extra=[falling_leaves(t, 5, 2, MX - 500, MX + 500, 900, 1700, 14)],
                rain_front=0.3, seed=13)


def s12a_late(u, t):
    """33.20 'Then one Tuesday, my bus was late.' - phone, the sign says DELAYED."""
    pose = dict(arms="phone", turn=-0.1, look=-0.1, lookv=0.85, brow=kf(t, [(35.4, 0.0), (35.9, 0.6)]))
    c = kf(u, [(0, (600, 1170, 1.38)), (3.0, (612, 1160, 1.52))])
    return dict(cam=cam(c, t, 2.5), rain=1.2, dof=(3.0, 0, 9), boy=boy_at_spot(t), umb_bench={},
                maya=maya(t, **pose), led="14  DELAYED", led_blink=True, seed=14)


def s12b_looks(u, t):
    """36.20 'And for the first time... I actually looked around.' - she turns."""
    phone = t < 36.75
    turn = kf(t, [(38.2, -0.05), (39.25, 0.8)], ease_io)
    look = kf(t, [(38.0, 0.0), (39.0, 1.0)])
    lookv = kf(t, [(36.4, 0.85), (37.1, 0.0)])
    pose = dict(arms="phone" if phone else "down", turn=turn, look=look, lookv=lookv,
                brow=kf(t, [(36.8, 0.5), (37.4, 0.1)]))
    c = kf(u, [(0, (MX, FACE + 30, 4.2)), (3.7, (MX + 10, FACE + 24, 4.7))])
    whip = 0.0
    cx, cy, z = c
    if t > 39.5:
        v = ease_in((t - 39.5) / 0.4)
        cx += v * 360
        whip = v * 190
    return dict(cam=cam((cx, cy, z), t, 2, seed=4), rain=1.2, dof=(16, 0, 30), boy=boy_at_spot(t),
                maya=maya(t, **pose), whip=whip, seed=15)


def s13_reveal(u, t):
    """39.90 'Across the street stood a boy. No umbrella.'"""
    v = 1 - ease_out(u / 0.35)
    c = kf(u, [(0, (BX - 10, BFACE + 120, 3.7)), (3.7, (BX - 4, BFACE + 95, 4.9))], ease_out)
    cx, cy, z = c
    cx -= v * 260
    boy = boy_at_spot(t, turn=-0.25, look=-0.6, lookv=-0.1, cold=1.0)
    return dict(cam=cam((cx, cy, z), t, 2, k=0.6, ref=WD.D_FAR), rain=1.45, lightning=lightning(u, 0.05),
                dof=(2.6, 0, 0), dof_boy=0, fg=False, shelter=False, boy=boy, rain_front=0.55, whip=v * 190,
                seed=16)


def s14_soaked(u, t):
    """43.60 'Soaked to the bone.' - close-up, he looks up at her, then away."""
    c = kf(u, [(0, (BX + 4, BFACE + 14, 15.5)), (1.9, (BX + 4, BFACE + 12, 17.0))])
    boy = boy_at_spot(t, turn=-0.2, look=kf(t, [(43.6, -0.55), (44.7, -0.6), (45.0, -0.2)]),
                      lookv=kf(t, [(44.7, -0.15), (45.1, 0.6)]), shiver=1.0, cold=1.0)
    return dict(cam=cam(c, t, 1.5, k=0.6, ref=WD.D_FAR), rain=1.4, dof=(18, 0, 0), dof_boy=0, fg=False,
                shelter=False, boy=boy, rain_front=0.5, seed=17)


def flashback(shot_fn, t_replay, t0_replay, circle_t):
    def fn(u, t):
        st = shot_fn(t_replay - t0_replay + u * 0.3, t_replay + u * 0.3)
        b = st.get("boy")
        cm = st["cam"]
        if b:
            cy = b["y"] + (250 * b["s"] if b.get("body", True) else 40 * b["s"])
            px, py = cm.to_screen(WD.D_FAR, b["x"], cy)
            zf = cm.zoom ** cm.q(WD.D_FAR)
            r = (330 if b.get("body", True) else 130) * b["s"] * zf
            st["circle"] = ((px, py), max(r, 62), (t - circle_t) / 0.3)
        st["grade"] = "flash"
        st["flash"] = clamp(1 - u / 0.14)
        return st
    return fn


def s16_never(u, t):
    """48.30 'I just never looked.'"""
    c = kf(u, [(0, (MX + 10, FACE + 22, 4.6)), (2.2, (MX + 10, FACE + 20, 5.1))])
    pose = dict(arms="down", turn=0.4, look=0.8, lookv=-0.05, brow=1.0, tear=kf(u, [(0, 0.2), (1.4, 1.0)]),
                mouth=0.18, wind=0.4)
    return dict(cam=cam(c, t, 1.5, seed=5), rain=1.2, dof=(18, 0, 30), boy=boy_at_spot(t), maya=maya(t, **pose),
                seed=18)


def bus_x(t):
    """bus 14 pulls in (decelerating), waits between them, then pulls away"""
    if t < 52.35:
        return lerp(1300.0, 260.0, ease_out(clamp((t - 51.45) / 0.9)))
    if t < 53.2:
        return 260.0
    return lerp(260.0, -1900.0, ease_in(clamp((t - 53.2) / 1.1)) * 0.6 + clamp((t - 53.2) / 1.1) * 0.4)


def s17_bus(u, t):
    """50.50 'Then my bus pulled in between us...'"""
    c = kf(u, [(0, (BX - 15, BFACE + 110, 2.7)), (2.25, (BX - 15, BFACE + 100, 2.85))])
    boy = boy_at_spot(t, turn=-0.25, look=-0.55, smile=kf(t, [(51.0, 0.0), (51.5, 0.4)]), cold=1.0)
    bus = dict(x=bus_x(t)) if t > 51.4 else None
    return dict(cam=cam(c, t, 1.5, k=0.6, ref=WD.D_FAR), rain=1.3, dof=(2.4, 0, 0), dof_boy=0, fg=False,
                shelter=False, boy=boy, bus=bus, rain_front=0.45, seed=19)


def s18_gone(u, t):
    """52.75 '...and when it left, so had he.'"""
    c = kf(t, [(52.75, (BX - 15, BFACE + 100, 2.85)), (55.7, (BX - 5, BFACE + 95, 3.3))])
    bus = dict(x=bus_x(t)) if t < 54.4 else None
    return dict(cam=cam(c, t, 1.5, k=0.6, ref=WD.D_FAR), rain=1.25, dof=(2.4, 0, 0), dof_boy=0, fg=False,
                shelter=False, bus=bus, rain_front=0.4, seed=19)


def s19_end(u, t):
    st = s18_gone(55.7 - 52.75, 55.7)
    st["darken"] = lerp(1.0, 0.42, smooth(u / 0.8))
    st["blur"] = lerp(0.0, 9.0, smooth(u / 0.8))
    cx, cy, z = BX - 5, BFACE + 95, 3.3 + 0.08 * u
    st["cam"] = cam((cx, cy, z), t, 1.0, k=0.6, ref=WD.D_FAR)
    return st


# ================================================================= EDIT
def build():
    S = T.ToonShot
    shots = [
        S(0.00, 2.30, s01_hook, "hook"),
        S(2.30, 4.85, s02_wide, "wide"),
        S(4.85, 7.80, s03_pickup, "pickup"),
        S(7.80, 11.50, s04_details, "details"),
        S(11.50, 15.10, s05_day, "day"),
        S(15.10, 17.80, s06_dusk, "dusk"),
        S(17.80, 20.00, s07_rain_again, "rain again"),
        S(20.00, 22.35, s08_waiting, "waiting"),
        S(22.35, 24.55, s09a_autumn, "autumn"),
        S(24.55, 25.95, s09b_driver, "driver"),
        S(25.95, 27.80, s10a_kiosk, "kiosk"),
        S(27.80, 30.20, s10b_nobody, "nobody"),
        S(30.20, 33.20, s11_mine, "mine"),
        S(33.20, 36.20, s12a_late, "late"),
        S(36.20, 39.90, s12b_looks, "looks"),
        S(39.90, 43.60, s13_reveal, "reveal"),
        S(43.60, 45.50, s14_soaked, "soaked"),
        S(45.50, 46.43, flashback(s02_wide, 3.6, 2.3, 45.62), "flash 1"),
        S(46.43, 47.37, flashback(s07_rain_again, 18.05, 17.8, 46.55), "flash 2"),
        S(47.37, 48.30, flashback(s10b_nobody, 28.6, 27.8, 47.49), "flash 3"),
        S(48.30, 50.50, s16_never, "never looked"),
        S(50.50, 52.75, s17_bus, "bus"),
        S(52.75, 55.70, s18_gone, "gone"),
        S(55.70, 60.00, s19_end, "end"),
    ]
    with open(os.path.join(HERE, "audio", "voiceover_take2_words.json")) as f:
        words = [tuple(w) for w in json.load(f)]
    white, yellow = (255, 255, 255), (255, 214, 77)
    hook = dict(t1=2.3, lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=76, spans=[("She never noticed", white), ("him…", yellow)],
                               cx=W2, cy=330, stroke=7, emoji=("\U0001F97A", 76))),
    ])
    end_card = dict(t0=55.7, lines=[
        dict(t=55.95, item=dict(font=E.F_XBOLD, size=84, text="Did you spot him", cx=W2, cy=690, stroke=6,
                                fill=white)),
        dict(t=56.10, item=dict(font=E.F_XBOLD, size=84, text="in every scene?", cx=W2, cy=795, stroke=6,
                                fill=white, emoji=("\U0001F440", 84))),
        dict(t=56.70, item=dict(font=E.F_XBOLD, size=150, text="PART 2", cx=W2, cy=1040, stroke=8, fill=yellow,
                                emoji=("☂", 130))),
        dict(t=57.20, item=dict(font=E.F_SEMI, size=50, text="Follow so you don't miss it", cx=W2, cy=1195,
                                stroke=4, fill=white)),
    ])
    return T.ToonEdit(duration=60.0, shots=shots, words=words, caption_until=55.6, hook=hook, end_card=end_card,
                      caption_y=1290)


W2 = 540
