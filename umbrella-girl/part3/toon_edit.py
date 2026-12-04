"""Part 3 as a 2D animated short: "It Was Never My Umbrella" (his side).

Every frame is drawn in code (tools/toon_*.py): no photos, no AI images.
Like Part 2, the edit is cued by the words of the voiceover: every cut is
`at("some phrase")`, looked up in audio/voiceover_words.json, so a new
recording re-times the whole video.

Story beats
  0  HOOK        the mug smashes (slow motion, freeze): "She thinks I started
                 this... She has no idea."  "He wasn't giving her an umbrella...
                 he was giving it BACK"
  1  PREVIOUSLY  Parts 1 + 2 in 10 s, for new viewers (replayed shots)
  2  1 YEAR AGO  (warm faded film) a storm, a new city, bus 14 splashes past
                 him; a girl in a yellow scarf holds her umbrella over him,
                 pushes it into his hands and runs off laughing.  He never sees
                 her face: only the scarf, and the "M" carved in the handle.
  3  WAITING     he comes back every day; takes the job at Cafe Lumen (writes
                 the chalkboard sign); waits
  4  THIS AUTUMN it rains... the yellow scarf.  She doesn't remember him, so
                 every time it rains he gives the umbrella back (Part 1 seen
                 from his side)
  5  TWIST       "It was never my umbrella. It was always hers."
                 Maya: "That night in the storm... that was you?"  "Hi. I'm Leo."
  6  CLIFF       a one-way train ticket in his apron: Friday.  "For good."
                 End card: "Will she let him go? PART 4"

Hidden clues, for rewatchers
  * the girl in the flashback has Maya's tote bag and boots, not just the scarf
  * his ticket says SEAT 14 (bus 14), and it was in his apron pocket in the
    café shots before it is shown
  * the "- L" he chalks on the sign is the one on the café menu in Part 2
"""
import importlib.util
import json
import math
import os
import re

import skia

import toon as T
import toon_cafe as CF
import toon_chars as C
import toon_world as WD
import engine as E
from toon_gfx import Layer, clamp, ease_out, ease_io, ellipse, fill, hash01, lerp, smooth, stroke

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", rel, "toon_edit.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P2 = _load("p2edit", "part2")      # Part 2 also loads Part 1 (as P2.P1)
P1 = P2.P1
kf, pulse, cam, walker, lightning = P1.kf, P1.pulse, P1.cam, P1.walker, P1.lightning
MS, MX, MF, FACE = P1.MS, P1.MX, P1.MF, P1.FACE
BX, BF, BS, BFACE = P1.BX, P1.BF, P1.BS, P1.BFACE
W2 = 540


# ----------------------------------------------------------------- word cues
def _load_words():
    for name in ("voiceover_words.json", "voiceover_words_provisional.json"):
        path = os.path.join(HERE, "audio", name)
        if os.path.exists(path):
            with open(path) as f:
                return [tuple(w) for w in json.load(f)], name
    raise FileNotFoundError("part3/audio/voiceover_words*.json")


WORDS, WORDS_SRC = _load_words()


def _n(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


_NW = [_n(w[0]) for w in WORDS]


def _find(phrase, nth=0):
    toks = [_n(x) for x in phrase.split()]
    hits = [i for i in range(len(_NW) - len(toks) + 1) if _NW[i:i + len(toks)] == toks]
    if len(hits) <= nth:
        raise KeyError(f"phrase not in the voiceover: {phrase!r}")
    return hits[nth], len(toks)


def at(phrase, nth=0):
    i, _ = _find(phrase, nth)
    return WORDS[i][1]


def end(phrase, nth=0):
    i, n = _find(phrase, nth)
    return WORDS[i + n - 1][2]


# ----------------------------------------------------------------- cut points
CUT = 0.10
CUES = dict(
    no_idea=at("She has no idea") - CUT,
    recap=at("If you're new") - CUT,
    r2=at("every time it rained") - CUT,
    r3=at("I left an umbrella") - CUT,
    r4=at("She left me a note") - CUT,
    r5=at("I wrote back") - CUT,
    r6=at("Then she ran") - CUT,
    r7=at("and found me") - CUT,
    now=at("But this didn't") - CUT,
    ago=at("It started one year") - CUT,
    worst=at("Worst day") - CUT,
    city=at("New city") - CUT,
    soaked=at("Soaked") - CUT,
    bus=at("Bus fourteen") - CUT,
    someone=at("Then someone held") - CUT,
    girl=at("A girl in") - CUT,
    pushed=at("She pushed") - CUT,
    ran=at("and ran off") - CUT,
    never=at("I never saw") - CUT,
    scarf=at("Just the scarf") - CUT,
    letter=at("and one letter") - CUT,
    came=at("I came back") - CUT,
    never_did=at("She never did") - CUT,
    job=at("So I took a job") - CUT,
    waited=at("and waited") - CUT,
    months=at("Months later") - CUT,
    there=at("And there it was") - CUT,
    yellow=at("the yellow scarf") - CUT,
    remember=at("She didn't remember") - CUT,
    tell=at("And I didn't know") - CUT,
    every=at("So every time") - CUT,
    gave=at("I gave it back") - CUT,
    twist=at("It was never my") - CUT,
    hers=at("It was always hers") - CUT,
    storm=at("That night in") - CUT,
    you=at("that was you") - CUT,
    hi=at("Hi") - CUT,
    didnt=at("What I didn't") - CUT,
    friday=at("is that on Friday") - CUT,
    good=at("For good") - CUT,
)
CUES["endcard"] = end("For good") + 0.75
DURATION = round(CUES["endcard"] + 3.7, 2)
CUES["duration"] = DURATION
CUES["crash"] = 0.0   # set below, once the hook's slow motion is known

NIGHT, DAY, RAINDAY = ("night",), ("day",), ("rainday",)
STREET = dict(aframe=1)
PAST = "past"


def pal(**kw):
    d = dict(STREET)
    d.update(kw)
    return d


# ================================================================= helpers
def replay(mod_fn, t_from, t_shot0, speed=1.0, grade="memory", flash_in=0.0, hold=None):
    """Replay a shot of an earlier part (its own times), optionally in a grade."""
    def f(u, t):
        tp = t_from + u * speed
        if hold is not None:
            tp = min(tp, hold)
        st = mod_fn(tp - t_shot0, tp)
        if grade:
            st["grade"] = grade
        st["tw"] = tp
        if flash_in:
            st["flash"] = max(st.get("flash", 0.0), clamp(1 - u / flash_in) * 0.8)
        return st
    return f


def boy_near(t, x, feet=MF, s=MS * 1.02, **pose):
    """Leo standing on the near pavement (the bus-stop side), full size."""
    d = dict(t=t, **pose)

    def draw(cv):
        y = feet - 820 * s
        cv.drawPath(ellipse(x, feet + 6, 90 * s / 0.75, 15 * s / 0.75), fill("#000", 0.45, blur=10))
        C.boy(cv, x, y, s, d)
    return draw


def maya_back_near(t, x, feet=MF, s=MS, blur=0.0, alpha=1.0, **pose):
    d = dict(t=t, **pose)

    def draw(cv):
        with Layer(cv, blur=blur, alpha=alpha):
            cv.drawPath(ellipse(x, feet + 6, 90 * s / 0.75, 15 * s / 0.75), fill("#000", 0.4, blur=10))
            C.maya_back(cv, x, feet - 820 * s, s, d)
    return draw


def to_near(cm, sx, sy):
    inv = skia.Matrix()
    cm.matrix(WD.D_NEAR).invert(inv)
    p = inv.mapXY(sx, sy)
    return p.x(), p.y()


def runner(t, cm, d, near=(560, MF + 20, MS), far=(840, WD.FAR_BASE + 6, WD.BOY_S), alpha=1.0):
    """Maya (from behind) running from the near pavement across the street:
    d = 0 near, 1 far kerb, >1 further away.  Perspective-correct, drawn in
    the near layer."""
    zn = cm.zoom ** cm.q(WD.D_NEAR)
    zf = cm.zoom ** cm.q(WD.D_FAR)
    sn = cm.to_screen(WD.D_NEAR, near[0], near[1])
    sf = cm.to_screen(WD.D_FAR, far[0], far[1])
    r = (near[2] * zn) / (far[2] * zf)          # how much bigger she is near than far
    z = 1 + (r - 1) * d                         # distance, 1 = near
    w = (1 - 1 / z) / (1 - 1 / r)
    px, py = lerp(sn[0], sf[0], w), lerp(sn[1], sf[1], w)
    scale_screen = near[2] * zn / z
    nx, ny = to_near(cm, px, py)
    s = scale_screen / zn
    step = t * 2.7
    bob = -abs(math.sin(math.pi * step)) * 14 * s / MS
    return maya_back_near(t, nx, ny + bob, s, alpha=alpha, step=step, run=1.0, arms="run", wet=0.7, wind=0.6)


def bus_splash(t, t0, cm, xs=(380, 900)):
    """Bus 14 hits the puddle along the kerb: a curtain of water thrown onto the pavement."""
    def draw(cv):
        u = t - t0
        if u < 0 or u > 1.4:
            return
        for k, x0 in enumerate(xs):
            uu = u - 0.12 * k
            if uu < 0:
                continue
            sx, sy = cm.to_screen(0.7, x0, WD.CURB_NEAR - 10)
            nx, ny = to_near(cm, sx, sy)
            a = 0.75 * clamp(1 - uu / 1.1)
            # the curtain: a filled crescent rising and falling back
            hgt = 300 * math.sin(math.pi * clamp(uu / 0.8))
            if hgt > 4:
                v = ease_out(clamp(uu / 0.3))
                sheet = skia.Path()
                sheet.moveTo(nx - 320, ny + 50)
                sheet.quadTo(nx - 120, ny - hgt, nx + 220 * v, ny + 40)
                sheet.quadTo(nx - 110, ny - hgt * 0.62, nx - 300, ny + 50)
                sheet.close()
                cv.drawPath(sheet, fill("#cfe0ff", 0.22 * a, blur=5))
            # flying water: streaks along their velocity
            for i in range(110):
                ang = math.radians(195 + 120 * hash01(i, k, 1))
                sp = 500 + 1000 * hash01(i, k, 2)
                tt = uu * (0.75 + 0.5 * hash01(i, k, 3))
                vx = math.cos(ang) * sp * 0.6 - 300
                vy = -math.sin(ang) * sp * 0.9 + 1800 * tt
                px = nx + math.cos(ang) * sp * tt * 0.6 - 300 * tt
                py = ny + 30 + (-math.sin(ang) * sp * tt) * 0.9 + 900 * tt * tt
                ln = 0.03 + 0.03 * hash01(i, k, 6)
                w = 3 + 5 * hash01(i, k, 4)
                cv.drawLine(px, py, px - vx * ln, py - vy * ln, stroke("#dbe8ff", w, a=a * (0.5 + 0.5 * hash01(i, k, 5))))
    return draw


def glass_drops(seed=0, rect=(-120, 790, 470, 975), n=40):
    """raindrops on the cafe window, in front of him (far-layer coords)"""
    def draw(cv):
        x0, y0, x1, y1 = rect
        for i in range(n):
            x, y = x0 + (x1 - x0) * hash01(i, seed, 1), y0 + (y1 - y0) * hash01(i, seed, 2)
            r = 0.8 + 2.6 * hash01(i, seed, 3) ** 2
            cv.drawCircle(x, y, r, fill("#dfe9ff", 0.22))
            cv.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.35, fill("#ffffff", 0.5))
    return draw


def window_leo(t, x=330, **pose):
    d = P2.boy_window(t, x=x, **pose)
    d["extra"] = [glass_drops(3)]
    return d


# ================================================================= HOOK
_HOOK_CRASH = end("started this") + 0.08     # the mug falls in slow motion and smashes in the pause
SLOW = (P2.CUES["crash"] - P2.CUES["drop"]) / _HOOK_CRASH   # after "She thinks I started this..."
CUES["crash"] = _HOOK_CRASH
_HOLD = P2.CUES["crash"] + 0.09               # ...and freezes just after it smashes


def h1_mug(u, t):
    st = replay(P2.s_drop, P2.CUES["drop"], P2.CUES["drop"], SLOW, grade=None, hold=_HOLD)(u, t)
    if u * SLOW + P2.CUES["drop"] >= _HOLD:   # freeze frame: slow push, a little desaturated
        k = smooth(clamp((u - _HOOK_CRASH - 0.2) / 1.0))
        c = st["cam"]
        st["cam"] = WD.Camera(c.cx, c.cy, c.zoom * (1 + 0.06 * k), k=c.k, ref=c.ref)
        st["grade"] = "flash"
        st["flash"] = 0.6 * pulse(u, _HOOK_CRASH + 0.2, 0.08)
    return st


def h2_handle(u, t):
    """'She has no idea.' - the umbrella's handle at night, lightning: the 'M'."""
    z = 1.15 + 0.35 * smooth(u / 2.0)
    return dict(set="note", cam=WD.Camera(lerp(540, 420, smooth(u / 2)), lerp(900, 520, smooth(u / 2)), z, k=0),
                light="night", notes=[], handle=(250, 400, 520, 28), rain=1.3, lightning=lightning(u, 0.05),
                focus_at=(540, 820), focus_r=520, seed=1)


# ================================================================= RECAP (Parts 1 + 2)
def r_leave(u, t):
    """'every time it rained,' - Part 1: he walks away from the bench, Maya arrives."""
    return replay(P1.s07_rain_again, 18.3, 17.8, 1.25, flash_in=0.15)(u, t)


def r_ghost(u, t):
    """'I left an umbrella at her bus stop.' - Part 2's dawn time-lapse: the blur is him."""
    return replay(P2.s_morning, P2.CUES["morning"] + 0.55, P2.CUES["morning"], 0.72)(u, t)


# ================================================================= NOW (just after the crash)
def p_now(u, t):
    """'But this didn't start with me.' - behind the counter, he can't move."""
    b = dict(view="front", x=560, y=880, s=1.25, t=t, turn=0.08, look=-0.55, lookv=0.1, blink=-0.12, brow_up=0.7,
             brow=0.35, mouth=0.18, wet=0.8, hands="mug", mug=False, hands_k=0.85, steam=0.0, ticket=1.0)
    c = kf(u, [(0, (560, 900, 2.5)), (2.0, (560, 892, 2.75))])
    return dict(set="cafe", cam=WD.Camera(*c, k=0.6, ref=0.8), boy=b, dof=(9.0, 0, 8, 10), seed=41)


# ================================================================= 1 YEAR AGO
def f_storm(u, t):
    """'It started one year ago.' - rewind into a storm: the empty stop, a boy alone."""
    whip = 220 * (1 - ease_out(clamp(u / 0.45)))
    c = kf(u, [(0, (600, 1240, 1.25)), (2.2, (620, 1235, 1.32))])
    cm = cam(c, t, 2.0)
    pose = dict(turn=0.25, look=0.4, lookv=0.5, brow=0.7, wet=1.0, shiver=0.6, cold=1.0)
    return dict(cam=cm, rain=1.6, lightning=lightning(u, 0.75), dof=(2.0, 0, 9), whip=whip,
                flash=0.7 * clamp(1 - u / 0.3), near_extra=[boy_near(t, 790, **pose)], grade=PAST,
                pal_over=dict(aframe=0), led="14  CENTRAL --", seed=50)


def f_worst(u, t):
    """'Worst day of my life.' - close-up, head down, shivering."""
    c = kf(u, [(0, (790, FACE + 40, 4.0)), (1.5, (790, FACE + 34, 4.35))])
    pose = dict(turn=0.15, look=0.2, lookv=0.85, brow=0.9, wet=1.0, shiver=1.0, cold=1.0)
    return dict(cam=cam(c, t, 1.5, seed=2), rain=1.5, dof=(16, 0, 30), shelter=False,
                near_extra=[boy_near(t, 790, **pose)], rain_front=0.45, grade=PAST, pal_over=dict(aframe=0), seed=51)


def f_city(u, t):
    """'New city.' - what he sees: a street he doesn't know, in the storm."""
    c = (lerp(1100, 500, smooth(u / 1.1)), BFACE + 60, 1.65)
    return dict(cam=cam(c, t, 1.5, k=0.6, ref=WD.D_FAR), rain=1.6, dof=(1.6, 0, 0), fg=False, shelter=False,
                rain_front=0.5, lightning=0.5 * lightning(u, 0.5), grade=PAST, pal_over=dict(aframe=0), seed=52)


def f_soaked(u, t):
    """'Soaked.' - extreme close-up: water running off his hair and face."""
    c = (790, FACE + 8, 7.0 + 0.4 * u)
    pose = dict(turn=0.05, look=-0.2, lookv=0.3, brow=0.8, wet=1.0, shiver=1.0, cold=1.0, blink=0.0)
    return dict(cam=cam(c, t, 1.0, seed=3), rain=1.5, dof=(22, 0, 30), shelter=False,
                near_extra=[boy_near(t, 790, **pose)], rain_front=0.6, grade=PAST, pal_over=dict(aframe=0), seed=53)


def f_bus(u, t):
    """'Bus fourteen didn't even stop.' - it roars past and drenches him."""
    t0 = CUES["bus"]
    tb = at("didn't even stop") - 0.35
    bx = lerp(1500, -2600, clamp((t - tb) / 1.15))
    hit = tb + 0.42
    flinch = smooth(clamp((t - hit + 0.05) / 0.15)) * (1 - smooth(clamp((t - hit - 0.9) / 0.4)))
    pose = dict(turn=0.25 + 0.6 * flinch, look=0.6, lookv=0.2 + 0.5 * flinch, brow=0.8, wet=1.0, cold=1.0,
                blink=flinch, shiver=0.5)
    c = kf(u, [(0, (640, 1260, 1.3)), (2.3, (650, 1255, 1.36))])
    cm = cam(c, t, 2.5)
    shake = 8 * pulse(t, hit, 0.25) * math.sin(t * 60)
    cm = WD.Camera(cm.cx + shake, cm.cy, cm.zoom, k=cm.k, ref=cm.ref)
    return dict(cam=cm, rain=1.6, dof=(2.0, 0, 9), bus=dict(x=bx) if -2600 < bx < 1500 else None,
                near_extra=[boy_near(t, 790, **pose), bus_splash(t, hit - 0.1, cm)], grade=PAST,
                pal_over=dict(aframe=0), led="14  CENTRAL --", seed=54)


def f_someone(u, t):
    """'Then someone held an umbrella over me.' - the rain stops falling on him."""
    th = at("held") - 0.05
    v = ease_out(clamp((t - th) / 0.45))
    hand = (lerp(300, 610, v), lerp(1120, 1330, v))
    up = smooth(clamp((t - th - 0.35) / 0.4))
    pose = dict(turn=-0.15 * up, look=-0.3 * up, lookv=lerp(0.6, -0.9, up), brow=lerp(0.8, 0.2, up),
                brow_up=0.8 * up, mouth=0.15 * up, wet=1.0, cold=1.0, shiver=0.8 * (1 - up))
    c = kf(u, [(0, (740, FACE + 40, 3.3)), (2.6, (735, FACE + 20, 3.55))])
    items = [boy_near(t, 740, **pose)]
    if t > th:
        items.append(lambda cv: CF.held_umbrella(cv, hand, MS, tilt=lerp(-10, 22, v), t=t))
    return dict(cam=cam(c, t, 1.5, seed=4), rain=1.4, dof=(16, 0, 30), shelter=False, near_extra=items,
                rain_front=lerp(0.55, 0.12, v), grade=PAST, pal_over=dict(aframe=0), seed=55)


def _ots(u, t, holder="her", step_back=0.0, zoom=(1.6, 1.72)):
    """Over her shoulder: the girl's back (yellow scarf) in front, him facing us."""
    c = kf(u, [(0, (590, 1250, zoom[0])), (2.0, (600, 1245, zoom[1]))])
    look_up = dict(turn=-0.3, look=-0.75, lookv=-0.35, brow_up=0.7, mouth=0.12, wet=1.0, cold=0.8)
    if holder == "him":
        look_up.update(arms="umbrella", tilt=-12, urain=1.0, open=1.0)
    her = dict(arms="umbrella" if holder == "her" else "down", tilt=30, urain=1.0, wet=0.25 + 0.6 * step_back,
               wind=0.5)
    hx = lerp(500, 380, step_back)
    return dict(cam=cam(c, t, 1.5, seed=5), rain=1.5, dof=(3.5, 0, 12), shelter=False,
                near_extra=[boy_near(t, 720, **look_up),
                            maya_back_near(t, hx, MF + 70, MS * 1.18, blur=2.5, **her)],
                grade=PAST, pal_over=dict(aframe=0), led="14  CENTRAL --", seed=56)


def f_girl(u, t):
    """'A girl in a yellow scarf.' - her back, the umbrella over both of them."""
    return _ots(u, t, "her")


def f_pushed(u, t):
    """'She pushed it into my hands...' - the umbrella is his; she steps back into the rain."""
    tp = at("pushed") + 0.3
    swap = t >= tp
    back = smooth(clamp((t - tp) / 1.2))
    return _ots(u, t, "him" if swap else "her", step_back=back if swap else 0.0, zoom=(1.72, 1.8))


def f_ran(u, t):
    """'...and ran off, laughing, into the rain.' - she runs away across the street,
    the yellow scarf flying; he stands there holding her umbrella."""
    t0 = at("ran off") - 0.15
    c = kf(u, [(0, (600, 1235, 1.24)), (2.3, (590, 1215, 1.36))])
    cm = cam(c, t, 2.0)
    d = clamp((t - t0) / 1.5) ** 1.15 + max(0.0, t - t0 - 1.5) * 0.3
    fade = 1 - smooth(clamp((t - t0 - 1.9) / 0.6))
    look = lerp(-0.4, -0.85, smooth(clamp((t - t0) / 1.2)))
    pose = dict(arms="umbrella", tilt=-8, urain=1.0, turn=-0.45, look=look, lookv=-0.05, brow_up=0.6,
                mouth=0.2, wet=1.0)
    items = [boy_near(t, 860, **pose)]
    if t >= t0:
        items.append(runner(t, cm, d, near=(430, MF + 40, MS * 1.02), far=(250, WD.FAR_BASE + 6, WD.BOY_S),
                            alpha=fade))
    else:
        items.append(maya_back_near(t, 430, MF + 40, MS * 1.02, arms="down", wet=0.9, wind=0.4))
    return dict(cam=cm, rain=1.6, dof=(1.8, 0, 9), near_extra=items, grade=PAST, pal_over=dict(aframe=0),
                led="14  CENTRAL --", lightning=0.4 * lightning(u, 1.2), seed=57)


def f_never(u, t):
    """'I never saw her face.' - under her umbrella, he stares after her."""
    c = kf(u, [(0, (790, FACE + 70, 3.0)), (1.6, (790, FACE + 55, 3.3))])
    pose = dict(arms="umbrella", tilt=-6, urain=1.0, turn=-0.25, look=-0.5, lookv=-0.15, brow_up=0.6,
                smile=kf(u, [(0.3, 0.0), (1.4, 0.35)]), wet=1.0)
    return dict(cam=cam(c, t, 1.5, seed=6), rain=1.5, dof=(14, 0, 30), shelter=False,
                near_extra=[boy_near(t, 790, **pose)], rain_front=0.2, grade=PAST, pal_over=dict(aframe=0), seed=58)


def f_scarf(u, t):
    """'Just the scarf...' - far away, a yellow scarf under the street lamp, then only rain."""
    v = u / max(CUES["letter"] - CUES["scarf"], 0.5)
    s = WD.BOY_S * lerp(1.0, 0.7, v)
    m = dict(who="maya_back", x=lerp(860, 900, v), y=BF - 820 * s - 4, s=s, t=t, step=t * 2.6, run=1.0, arms="run",
             wet=0.8, wind=0.7, amb=(0.95, 0.9, 0.8), key_k=0.5, alpha=1 - smooth(clamp((v - 0.45) / 0.45)))
    c = (lerp(880, 890, v), BFACE + 90, lerp(3.6, 3.9, v))
    return dict(cam=cam(c, t, 1.5, k=0.6, ref=WD.D_FAR), rain=1.6, dof=(2.4, 0, 0), dof_boy=0, fg=False,
                shelter=False, boy=m, rain_front=0.55, grade=PAST, pal_over=dict(aframe=0), seed=59)


def f_letter(u, t):
    """'...and one letter, carved in the handle. M.' - the handle; push in on the M."""
    tm = at("M") - 0.1
    v = ease_io(clamp(u / max(tm - CUES["letter"], 0.5)))
    punch = 0.25 * ease_out(clamp((t - tm) / 0.25))
    cx, cy = lerp(520, 392, v), lerp(800, 470, v)
    z = lerp(1.25, 2.6, v) + punch
    return dict(set="note", cam=WD.Camera(cx, cy, z, k=0), light="night", notes=[], handle=(250, 400, 520, 28),
                rain=1.1, lightning=0.6 * pulse(t, tm, 0.12), focus_at=(540, 900), focus_r=480, grade=PAST, seed=60)


def f_came(u, t):
    """'I came back to that stop every day.' - a time-lapse of him waiting."""
    segs = [("day", 700, 0.0, dict(turn=0.5, look=0.8, lookv=0.2)), ("dusk", 760, 0.0, dict(turn=-0.4, look=-0.8)),
            ("night", 640, 0.6, dict(turn=0.6, look=1.0, lookv=0.3, brow=0.5)),
            ("rainday", 720, 1.1, dict(turn=0.1, look=0.3, lookv=0.6, brow=0.6)),
            ("day", 690, 0.0, dict(turn=-0.5, look=-0.9))]
    n = len(segs)
    span = CUES["never_did"] - CUES["came"]
    k = min(int(u / (span / n)), n - 1)
    uu = u - k * span / n
    tod, x, rain, pose = segs[k]
    pose = dict(pose, arms="cane", wet=0.3 + 0.5 * rain)
    c = (600, 1250, 1.25 + 0.02 * k)
    return dict(cam=cam(c, t, 1.0), tod=(tod,), rain=rain, wet=0.3 + 0.6 * rain, dof=(1.8, 0, 9),
                flash=0.6 * clamp(1 - uu / 0.12), near_extra=[boy_near(t, x, **pose)], tw=t * 3,
                led="14  CENTRAL %d'" % (3 + k), grade=PAST, pal_over=dict(aframe=0), seed=61 + k)


def f_never_did(u, t):
    """'She never did.' - alone at the stop at night, holding her umbrella."""
    c = kf(u, [(0, (700, FACE + 200, 2.1)), (1.5, (705, FACE + 190, 2.25))])
    pose = dict(arms="cane", turn=0.2, look=0.2, lookv=0.85, brow=0.8, wet=0.4)
    return dict(cam=cam(c, t, 1.5, seed=7), rain=0.35, dof=(10, 0, 20), shelter=False,
                near_extra=[boy_near(t, 700, **pose), P1.falling_leaves(t, 6, 3, 300, 1100, 900, 1900, 14)],
                grade=PAST, pal_over=dict(aframe=0), seed=66)


def f_job(u, t):
    """'So I took a job at the cafe across the street...' - he chalks the sign."""
    t0, t1 = CUES["job"] + 0.15, CUES["waited"] - 0.55
    span = t1 - t0
    prog = clamp((t - t0) / (span * 0.7)) * 16.5
    doodle = clamp((t - t0 - span * 0.72) / (span * 0.14))
    sig = clamp((t - t0 - span * 0.86) / (span * 0.16))
    hand_at = None
    if doodle > 0 and sig <= 0:
        hand_at = (380 + 110 * math.cos(math.pi * (1 - doodle)), 1010 - 110 * math.sin(math.pi * doodle))
    c = kf(u, [(0, (560, 880, 0.98)), (3.2, (560, 920, 1.08))])
    return dict(set="chalk", cam=WD.Camera(*c), progress=prog, doodle=doodle, sig=sig, hand_at=hand_at,
                hand=t < t1 + 0.3, grade=PAST, rain=0.0, seed=67)


def f_waited(u, t):
    """'...and waited.' - the cafe across the street, him in the window, the empty stop."""
    c = kf(u, [(0, (560, 1255, 1.22)), (1.4, (480, 1150, 1.4))], ease_io)
    return dict(cam=cam(c, t, 1.0), tod=DAY, rain=0.0, wet=0.3, dof=(1.5, 0, 9),
                boy=P2.boy_window(t, x=330, look=1.0, lookv=0.3), grade=PAST, pal_over=pal(),
                near_extra=[P1.falling_leaves(t, 6, 4, -200, 1300, 700, 1900, 16)], led="14  CENTRAL 6'", seed=68)


# ================================================================= THIS AUTUMN
def a_rain(u, t):
    """'Months later, it rained.' - the rain comes back."""
    c = kf(u, [(0, (560, 1255, 1.24)), (1.5, (575, 1245, 1.3))])
    return dict(cam=cam(c, t, 2.0), tod=RAINDAY, rain=lerp(0.1, 1.2, smooth(u / 1.0)), dof=(2.0, 0, 9),
                boy=P2.boy_window(t, x=330, look=0.9, lookv=0.3), pal_over=pal(), led="14  CENTRAL 4'", seed=70)


def a_there(u, t):
    """'And there it was...' - a girl walks into the shelter: no umbrella."""
    t0 = CUES["there"]
    x, step, bob = walker(t, 1250, MX, t0, t0 + 1.3)
    pose = dict(arms="down", turn=kf(t, [(t0 + 1.1, -0.4), (t0 + 1.4, -0.2)]), look=-0.3, lookv=0.3, wet=0.6,
                wind=0.5)
    c = kf(u, [(0, (560, 1255, 1.22)), (1.4, (575, 1245, 1.3))])
    return dict(cam=cam(c, t, 2.0), tod=RAINDAY, rain=1.2, dof=(2.0, 0, 9),
                boy=P2.boy_window(t, x=330, look=1.0, lookv=0.3, brow_up=0.6),
                maya=maya(t, x, MF + bob, step=step, **pose), pal_over=pal(), led="14  CENTRAL 3'", seed=71)


def maya(t, x=MX, feet=MF, **pose):
    return P1.maya(t, x, feet, **pose)


def a_yellow(u, t):
    """'the yellow scarf.' - close on her: the scarf, in the rain."""
    c = kf(u, [(0, (MX, FACE + 150, 2.7)), (1.5, (MX + 5, FACE + 120, 3.0))])
    pose = dict(arms="phone", turn=-0.1, look=-0.1, lookv=0.85, wet=0.6, wind=0.9)
    return dict(cam=cam(c, t, 1.5, seed=8), tod=RAINDAY, rain=1.2, dof=(14, 0, 30), maya=maya(t, **pose),
                pal_over=pal(), seed=72)


def a_window(u, t, down=False):
    c = kf(u, [(0, (338, 905, 8.5)), (1.8, (338, 902, 9.2))])
    pose = dict(look=0.9, lookv=0.25, brow=0.5, smile=0.25)
    if down:
        pose = dict(look=0.1, lookv=0.85, brow=0.75, smile=0.0, hands="umbrella", umb_ang=-14)
    return dict(cam=cam(c, t, 1.0, k=0.6, ref=WD.D_FAR), tod=RAINDAY, rain=1.2, dof=(1.0, 0, 0), dof_boy=0,
                fg=False, shelter=False, boy=window_leo(t, x=338, **pose), pal_over=pal(), rain_front=0.3, seed=73)


def a_remember(u, t):
    """'She didn't remember me.' - him, behind the rainy cafe window."""
    return a_window(u, t)


def a_tell(u, t):
    """'And I didn't know how to tell her.' - he looks down at her umbrella."""
    return a_window(u, t, down=True)


def a_every(u, t):
    """'So every time it rained...' - dawn: he leans her umbrella on the bench, and goes."""
    t0, t1 = CUES["every"], CUES["gave"]
    span = t1 - t0
    put = t0 + 0.5 * span
    if t < put:
        x, step, bob = walker(t, 1250, 560, t0, put - 0.05, stride=130)
        pose = dict(arms="cane", turn=-0.6, look=-0.8, step=step, apron=True, wet=0.5)
    else:
        x, step, bob = walker(t, 560, 1300, put + 0.15, t1 + 0.4, stride=130)
        pose = dict(arms="down", turn=0.7, look=1.0, step=step, apron=True, wet=0.5)
    dawn = smooth(clamp(u / span))
    c = kf(u, [(0, (560, 1255, 1.22)), (span, (575, 1245, 1.3))])
    return dict(cam=cam(c, t, 1.5), tod=("night", "rainday", dawn), rain=1.0, dof=(1.8, 0, 9),
                pal_over=pal(lamp_on=1 - dawn), umb_bench={} if t >= put else None,
                near_extra=[boy_near(t, x, MF + bob, **pose)], led="14  CENTRAL 7'", seed=74)


def a_gave(u, t):
    """'I gave it back.' - Part 1 again, seen from his side: she picks it up; he turns away."""
    return replay(P1.s03_pickup, 5.2, 4.85, 1.2, grade=None)(u, t)


# ================================================================= NOW: the twist
def t_never(u, t):
    """'It was never my umbrella.' - the handle, on the cafe counter."""
    v = ease_io(clamp(u / 1.8))
    return dict(set="note", cam=WD.Camera(lerp(520, 392, v), lerp(760, 470, v), lerp(1.1, 2.4, v), k=0),
                light="cafe", notes=[], handle=(250, 400, 520, 28), rain=0.0, focus_at=(540, 900), focus_r=520,
                seed=80)


def _maya_cafe(u, t, **pose):
    p = dict(body=False, turn=-0.1, look=0.2, lookv=-0.05, wet=1.0, blush=0.3)
    p.update(pose)
    c = (540, 1040, 2.05 + 0.1 * u)
    return dict(set="cafe", cam=WD.Camera(*c, k=0.6, ref=1.3), maya=dict(x=540, y=1000, s=1.55, t=t, **p),
                boy=dict(view="front", x=760, y=930, s=1.2, t=t, turn=0.1, look=-0.6, wet=0.8, hands="umbrella",
                         mug_at=(0, 300), ticket=1.0),
                dof=(14, 12, 12, 0), seed=81)


def t_hers(u, t):
    """'It was always hers.' - she looks down at it... and it lands."""
    th = at("hers") - 0.1
    up = smooth(clamp((t - th) / 0.35))
    return _maya_cafe(u, t, lookv=lerp(0.85, -0.05, up), look=lerp(-0.1, 0.3, up), brow_up=0.9 * up,
                      mouth=0.25 * up, tear=0.3 + 0.4 * up, blink=-0.12 * up)


def t_storm(u, t):
    """'That night in the storm...' - her memory: the boy under her umbrella."""
    st = _ots(u + 0.5, t, "her", zoom=(1.75, 1.85))
    st["flash"] = 0.85 * clamp(1 - u / 0.18) + 0.85 * clamp(1 - (CUES["you"] - t) / 0.15)
    return st


def t_you(u, t):
    """'...that was you?' - tears."""
    return _maya_cafe(u, t, look=0.35, lookv=-0.1, brow_up=0.6, brow=0.5, mouth=0.22, tear=1.0, blink=-0.1,
                      blush=0.5)


def _leo(u, t, c0, c1, **pose):
    b = dict(view="front", x=560, y=880, s=1.25, t=t, turn=0.12, look=-0.45, lookv=0.05, wet=0.7,
             hands="umbrella", mug_at=(0, 300), ticket=1.0)
    b.update(pose)
    c = kf(u, [(0, c0), (2.6, c1)], ease_io)
    return dict(set="cafe", cam=WD.Camera(*c, k=0.6, ref=0.8), boy=b, dof=(10.0, 0, 8, 10), seed=82)


def t_hi(u, t):
    """'Hi. I'm Leo.'"""
    tl = at("Leo") - 0.2
    sm = kf(t, [(CUES["hi"] + 0.1, 0.1), (CUES["hi"] + 0.5, 0.35), (tl, 0.35), (tl + 0.4, 0.55)])
    return _leo(u, t, (560, 880, 2.6), (560, 872, 2.95), smile=sm, brow_up=0.25, blush=0.4)


def c_pocket(u, t):
    """'What I didn't tell her...' - the ticket in his apron pocket."""
    px, py = 560 + 28 * 1.25, 880 + 190 * 1.25
    return _leo(u, t, (px, py, 4.2), (px + 4, py - 10, 4.9), smile=0.0, brow=0.4, look=-0.2, lookv=0.6)


def c_ticket(u, t):
    """'...is that on Friday, I'm leaving.' - ONE WAY, FRI 07:40."""
    v = ease_io(clamp(u / 2.2))
    tick = lambda cv: CF.train_ticket(cv, 540, 840, 760, -6)  # noqa: E731
    return dict(set="note", cam=WD.Camera(lerp(540, 505, v), lerp(880, 905, v), lerp(1.05, 1.4, v), k=0),
                light="cafe", notes=[], handle=None, rain=0.0, under=[tick], focus_at=(520, 840), focus_r=470,
                seed=83)


def c_good(u, t):
    """'For good.' - his face; the smile is gone."""
    return _leo(u, t, (560, 885, 2.9), (560, 880, 3.3), smile=0.0, brow=0.7, look=-0.4, lookv=0.1,
                mouth=0.05, blink=kf(u, [(0.6, 0.0), (0.7, 1.0), (0.85, 0.0)]))


def s_end(u, t):
    st = c_good(CUES["endcard"] - CUES["good"] + u * 0.3, t)
    st["darken"] = lerp(1.0, 0.4, smooth(u / 0.8))
    st["blur"] = lerp(0.0, 9.0, smooth(u / 0.8))
    return st


# ================================================================= EDIT
def build():
    S = T.ToonShot
    c = CUES
    shots = [
        S(0.0, c["no_idea"], h1_mug, "hook: the mug"),
        S(c["no_idea"], c["recap"], h2_handle, "hook: the handle"),
        S(c["recap"], c["r2"], replay(P1.s01_hook, 0.45, 0.0, 0.8, flash_in=0.15), "recap: umbrella"),
        S(c["r2"], c["r3"], r_leave, "recap: he leaves it"),
        S(c["r3"], c["r4"], r_ghost, "recap: dawn blur"),
        S(c["r4"], c["r5"], replay(P2.s_who, P2.CUES["who"] + 0.6, P2.CUES["who"], 0.8), "recap: her note"),
        S(c["r5"], c["r6"], replay(P2.s_reply, P2.end("smile at the rain") - 0.25, P2.CUES["reply"], 0.5),
          "recap: his note"),
        S(c["r6"], c["r7"], replay(P2.s_run, P2.CUES["day4"] + 1.3, P2.CUES["day4"], 1.05), "recap: she runs"),
        S(c["r7"], c["now"], replay(P2.s_him, P2.CUES["him"], P2.CUES["him"], 1.0), "recap: it's him"),
        S(c["now"], c["ago"], p_now, "now"),
        S(c["ago"], c["worst"], f_storm, "1 year ago: storm"),
        S(c["worst"], c["city"], f_worst, "worst day"),
        S(c["city"], c["soaked"], f_city, "new city"),
        S(c["soaked"], c["bus"], f_soaked, "soaked"),
        S(c["bus"], c["someone"], f_bus, "bus 14"),
        S(c["someone"], c["girl"], f_someone, "an umbrella over me"),
        S(c["girl"], c["pushed"], f_girl, "yellow scarf"),
        S(c["pushed"], c["ran"], f_pushed, "pushed it"),
        S(c["ran"], c["never"], f_ran, "ran off"),
        S(c["never"], c["scarf"], f_never, "never saw her face"),
        S(c["scarf"], c["letter"], f_scarf, "just the scarf"),
        S(c["letter"], c["came"], f_letter, "the M"),
        S(c["came"], c["never_did"], f_came, "every day"),
        S(c["never_did"], c["job"], f_never_did, "she never did"),
        S(c["job"], c["waited"], f_job, "the chalkboard"),
        S(c["waited"], c["months"], f_waited, "waited"),
        S(c["months"], c["there"], a_rain, "months later"),
        S(c["there"], c["yellow"], a_there, "there it was"),
        S(c["yellow"], c["remember"], a_yellow, "the yellow scarf"),
        S(c["remember"], c["tell"], a_remember, "she didn't remember"),
        S(c["tell"], c["every"], a_tell, "how to tell her"),
        S(c["every"], c["gave"], a_every, "every time it rained"),
        S(c["gave"], c["twist"], a_gave, "gave it back"),
        S(c["twist"], c["hers"], t_never, "never my umbrella"),
        S(c["hers"], c["storm"], t_hers, "always hers"),
        S(c["storm"], c["you"], t_storm, "that night"),
        S(c["you"], c["hi"], t_you, "that was you?"),
        S(c["hi"], c["didnt"], t_hi, "I'm Leo"),
        S(c["didnt"], c["friday"], c_pocket, "the pocket"),
        S(c["friday"], c["good"], c_ticket, "the ticket"),
        S(c["good"], c["endcard"], c_good, "for good"),
        S(c["endcard"], DURATION, s_end, "end card"),
    ]
    white, yellow = (255, 255, 255), (255, 214, 77)
    hook = dict(t1=c["recap"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=70, spans=[("He wasn't giving her", white)], cx=W2, cy=300,
                               stroke=7)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=70, spans=[("an umbrella…", white)], cx=W2, cy=390, stroke=7,
                               emoji=("☂", 66))),
        dict(t=c["no_idea"] + 0.05, item=dict(font=E.F_XBOLD, size=78, spans=[("…he was giving it", white),
                                                                             ("BACK", yellow)],
                                              cx=W2, cy=500, stroke=7, emoji=("\U0001F633", 74))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["recap"], anim="fade", item=dict(font=E.F_SEMI, size=40,
                                                          text="THE UMBRELLA GIRL  ·  PART 3  ·  HIS SIDE",
                                                          cx=W2, cy=196, stroke=4, fill=white)),
        dict(t0=c["recap"], t1=c["now"], anim="fade", out=0.3,
             item=dict(font=E.F_XBOLD, size=54, text="PREVIOUSLY", cx=W2, cy=250, stroke=5, fill=white,
                       emoji=("⏪", 54))),
        dict(t0=at("one year ago") - 0.05, t1=c["worst"] + 1.0, anim="stamp", out=0.3,
             item=dict(font=E.F_XBOLD, size=120, text="1 YEAR AGO", cx=W2, cy=580, stroke=8, fill=yellow)),
        dict(t0=c["months"], t1=c["months"] + 1.7, anim="stamp", out=0.3,
             item=dict(font=E.F_XBOLD, size=96, text="THIS AUTUMN", cx=W2, cy=600, stroke=7, fill=white,
                       emoji=("\U0001F342", 90))),
        dict(t0=c["twist"], t1=c["twist"] + 1.5, anim="pop", out=0.3,
             item=dict(font=E.F_XBOLD, size=54, text="NOW", cx=W2, cy=250, stroke=5, fill=yellow,
                       emoji=("☕", 54))),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.25, item=dict(font=E.F_XBOLD, size=84, text="Will she", cx=W2, cy=640, stroke=6, fill=white)),
        dict(t=t0 + 0.40, item=dict(font=E.F_XBOLD, size=84, text="let him go?", cx=W2, cy=745, stroke=6,
                                    fill=white, emoji=("\U0001F494", 84))),
        dict(t=t0 + 1.00, item=dict(font=E.F_XBOLD, size=150, text="PART 4", cx=W2, cy=1000, stroke=8, fill=yellow,
                                    emoji=("☂", 130))),
        dict(t=t0 + 1.50, item=dict(font=E.F_SEMI, size=50, text="Follow so you don't miss it", cx=W2, cy=1160,
                                    stroke=4, fill=white)),
    ])
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays)
