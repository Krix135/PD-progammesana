"""Our Song: a one-off 2D animated short in the style of The Umbrella Girl and the
films after it (see README.md for the list).

Every frame is drawn in code (tools/toon_song.py, on top of the renderer, the
faces and the hands of the earlier films): no photos, no AI images.  Every cut is
cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.  The dance runs
on the music's beat: U seconds a beat, "One" is a one.

Story (told by Joan)
  HOOK      A needle drops.  He forgot my name... but not this.  Watch his feet.
  SMALL     His keys, his glasses, the day.  "Have we met?"
  LABELS    Cup.  Door.  Me.  Every night it was gone.
  THE SONG  Finn finds the record.  1967: Ray practised with a broom, and she led.
  THE DANCE "May I have this dance?"  Every step.  "You're leading again, Joan."
  THE END   "Have we met?"  "Not yet.  Finn?  Play it again."
"""
import json
import math
import os
import re
import sys

import engine as E
import toon as T
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, lerp, smooth  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import toon_song as B  # noqa: E402

SS = B.SS
R_ = B.R
W2 = 540

# ----------------------------------------------------------------- word cues
with open(os.path.join(HERE, "audio", "voiceover_words.json")) as _f:
    WORDS = [tuple(w) for w in json.load(_f)]


def _n(w):
    return re.sub(r"[^a-z0-9'-]", "", w.lower().replace("’", "'"))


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


WHITE, YELLOW, RED, PINK, GOLD, BLUE, GREEN = ((255, 255, 255), (255, 214, 77), (255, 70, 90), (255, 150, 200),
                                               (255, 200, 70), (110, 170, 255), (110, 220, 140))

CUT = 0.10
U = 0.52                                # a beat.  "One. Two. Three." is spoken on it
ONE = at("One. Two.")
C = dict(
    keysin=at("It started small.") - CUT, keys=at("His keys. His") - CUT, specs=at("His glasses. Then,") - CUT, day=at("Then, what day") - CUT,
    polite=at("And one morning,") - CUT, met=at("I'm sorry. Have") - CUT, years58=at("We'd been married") - CUT, labels=at("So I put") - CUT,
    cup=at("Cup. Door.") - CUT, door=at("Door. Me.") - CUT, me=at("Me. Joan.") - CUT, pretty=at("Joan. What a") - CUT, learned=at("Every morning, he") - CUT,
    gone=at("And every night,") - CUT, fine=at("I told everyone") - CUT, wasnt=at("I wasn't. Then") - CUT, grandson=at("Then our grandson") - CUT,
    whats=at("Grandma? What's this") - CUT, song=at("Our wedding song.") - CUT, y67=at("Nineteen sixty-seven.") - CUT, couldnt=at("Ray couldn't dance.") - CUT,
    broom=at("So he practiced") - CUT, onday=at("And on the") - CUT, leading=at("Joan! You're leading!") - CUT, always=at("I always did.") - CUT,
    needle=at("So Finn put") - CUT, foot=at("And Ray's foot") - CUT, stood=at("He stood up.") - CUT, hand=at("He held out") - CUT, may=at("May I have") - CUT,
    danced=at("And he danced.") - CUT, step=at("Every step. Every") - CUT, turn=at("Every turn. He") - CUT, single=at("He didn't miss") - CUT,
    but=at("But I did.") - CUT, toes=at("I stepped on") - CUT, again=at("You're leading again,") - CUT, joan=at("Joan. And I") - CUT, nolabel=at("And I wasn't") - CUT,
    three=at("For three minutes,") - CUT, ended=at("Then the song") - CUT, thank=at("Thank you, miss.") - CUT, met2=at("Have we met?", 1) - CUT,
    notyet=at("Not yet. Finn?") - CUT, playit=at("Finn? Play it") - CUT,
)
C["endcard"] = end("Play it again.") + 0.35
DURATION = round(C["endcard"] + 3.6, 2)
C["duration"] = DURATION
# moments the music and the mix listen for
C["drop1"] = 0.22                       # the needle, in the first second
C["drop2"] = at("down. And") + .02      # and when Finn puts it down
C["bar0"] = ONE - 3 * U                 # the song starts, a bar before the "One"
C["fall"] = C["danced"] + 1.35          # her label comes off
C["ouch"] = at("toes. You're") - .02
C["end_of_song"] = end("song ended.") - .1
CUES = C


def beat(t):
    """beats since the song's first downbeat"""
    return (t - C["bar0"]) / U


# ================================================================= helpers
def base(render, hud=None, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.4)
    if hud:
        st.update(render=R_.render_hud, inner=render, hud=hud)
    st.update(kw)
    return st


def ramp(u, a, b):
    return clamp((u - a) / max(1e-6, b - a))


def bump(u, a, b, c, d):
    return ramp(u, a, b) * (1 - ramp(u, c, d))


def cam_lerp(a, b, k, par=1.0):
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z, k=par)


def move(a, b, t0, t1, t, par=1.0):
    return cam_lerp(a, b, ease_io(ramp(t, t0, t1)), par=par)


def cam_path(keys, t, par=1.0):
    if t <= keys[0][0]:
        return WD.Camera(*keys[0][1], k=par)
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return cam_lerp(a, b, ease_io((t - t0) / max(1e-6, t1 - t0)), par=par)
    return WD.Camera(*keys[-1][1], k=par)


def pc_lerp(a, b, k):
    return (lerp(a[0], b[0], k), lerp(a[1], b[1], k), math.exp(lerp(math.log(a[2]), math.log(b[2]), k)))


def pc_move(a, b, t0, t1, t, ease=ease_io):
    return pc_lerp(a, b, ease(ramp(t, t0, t1)))


def pc_path(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return pc_lerp(a, b, ease_io((t - t0) / max(1e-6, t1 - t0)))
    return keys[-1][1]


def pshake(pc, t, t0, amt=10.0, d=0.35):
    if t < t0:
        return pc
    e = amt * math.exp(-(t - t0) / d * 3.0) / pc[2]
    return (pc[0] + e * math.sin(t * 61), pc[1] + e * math.sin(t * 47 + 1), pc[2])


def shake(cam, t, t0, amt=14.0, d=0.35):
    if t < t0:
        return cam
    e = amt * math.exp(-(t - t0) / d * 3.0)
    return WD.Camera(cam.cx + e * math.sin(t * 61), cam.cy + e * math.sin(t * 47 + 1), cam.zoom, k=cam.k)


def flash(t, t0, d=0.35, a=1.0):
    if t < t0 or t > t0 + d:
        return 0.0
    return a * (1 - (t - t0) / d) ** 2


def talk(t, t0, t1, rate=9.0, amt=0.4):
    if t < t0 or t > t1:
        return 0.0
    return amt * abs(math.sin((t - t0) * rate)) * (0.6 + 0.4 * math.sin((t - t0) * 3.1) ** 2)


def said(t, phrase, nth=0, amt=0.4):
    return talk(t, at(phrase, nth) - 0.04, end(phrase, nth), amt=amt)



def chip(text_fn, y=150, a_fn=None, col="#ffe8b0", edge="#d8b45a", size=50):
    """a dark rounded chip at the top"""
    def fn(cv, t):
        a = a_fn(t) if a_fn else 1.0
        if a <= 0:
            return
        txt = text_fn(t)
        w = SS.rich_width(txt, size, B.F_XBOLD) + 90
        with SS.Xf(cv, W2, y, s=lerp(1.25, 1.0, ease_out(clamp(a * 1.6)))):
            cv.drawPath(SS.rrect(-w / 2, -48, w, 96, 48), SS.fill("#0a0c18", 0.7 * a))
            cv.drawPath(SS.rrect(-w / 2, -48, w, 96, 48), SS.stroke(edge, 3, a=0.85 * a))
            SS.rich(cv, txt, -w / 2 + 45, 18, size, col, B.F_XBOLD, a=a)
    return fn


def bubble(text_, x, y, t0, t1, size=44, tail=(-1, 1)):
    """a white speech bubble in handwriting"""
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        sc = lerp(0.6, 1.0, ease_out(ramp(t, t0, t0 + 0.3)))
        lines = text_.split("\n")
        f = R_._font(B.HAND, size)
        w = max(f.measureText(ln) for ln in lines) + 70
        h = len(lines) * size * 1.25 + 40
        with SS.Xf(cv, x, y, s=sc):
            cv.drawPath(SS.rrect(-w / 2 + 6, -h / 2 + 8, w, h, 30), SS.fill("#000", 0.25 * a, blur=10))
            cv.drawPath(SS.poly([(tail[0] * 30, h / 2 - 4), (tail[0] * 80, h / 2 - 4),
                                 (tail[0] * 120 + tail[0] * 30, h / 2 + 60)]), SS.fill("#ffffff", a))
            cv.drawPath(SS.rrect(-w / 2, -h / 2, w, h, 30), SS.fill("#ffffff", a))
            for i, ln in enumerate(lines):
                B.text(cv, ln, 0, -h / 2 + 20 + size * 1.0 + i * size * 1.25, B.HAND, size, "#4a2a1a", a=a)
    return fn



COLD = (1.06, .97, .90)
GOLD_T = (.90, .97, 1.05)
DUSK = (1.0, .93, .92)


def per(who, x, y, s, **k):
    return lambda cv, t: B.person(cv, x, y, s, dict(k, who=who, t=t))


def F(fn, *a, **k):
    return lambda cv, t: fn(cv, *a, **k)


def room(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    kw.setdefault("bg", "room")
    if t >= C["needle"] and kw["bg"] == "room":     # it's evening when they dance
        kw.setdefault("tod", "eve")
    return base(B.render_home, hud=hud, **kw)


def num(i):
    """one, two, three"""
    t0 = ONE + i * U
    return dict(t0=t0 - .02, t1=ONE + 3 * U * (i // 3 + 1) - .07, anim="stamp", out=.1, item=dict(font=B.F_XBOLD, size=250, text=str(i % 3 + 1), cx=300 + 240 * (i % 3), cy=370, stroke=12, fill=YELLOW))


def flat(t, fn, cam=None, hud=None, **kw):
    """a close-up of one thing"""
    return base(B.render_home, hud=hud, bg="plain", blur_bg=0, cam=cam or WD.Camera(540, 960, 1.0), items=[fn] + list(kw.pop("over", ())), **kw)


def spin(t, t0=0.0):
    return 95 * (t - t0) - 20


def seated(who, y=880, s=1.5, x=540, **k):
    """in his mustard chair, seen close"""
    return [F(B.armchair, x, y + 640 * s, s * 1.08), per(who, x, y, s, sit=1, **k), F(B.armchair, x, y + 640 * s, s * 1.08, front=True)]


def fallen(cv, t, x=250, y=1560, s=1.1):
    """her label, on the floor"""
    with SS.Xf(cv, x, y, sx=s, sy=.62 * s, rot=-14):
        B.label(cv, 0, 0, 1, "Joan")


def feet(t, b, yr=2, lab=True, step_on=0.0, y=1500, s=2.1, **k):
    """only the shoes"""
    w = B.waltz(b)
    bx = (w["body"] - .5) * 62 * s
    floor = y
    jw = dict(a=w["a"], b=w["b"])

    def fn(cv, tt):
        cv.drawPath(B.ellipse(540, floor + 8, 330 * s, 22 * s), SS.fill("#1a0c04", .35, blur=16))
        if lab:
            fallen(cv, tt, 210, floor + 190, 1.5)
        cv.drawRect(B.skia.Rect.MakeLTRB(540 + bx - 212 * s, -600, 540 + bx + 4 * s, floor - 455 * s), SS.fill("#23232c" if yr == 0 else "#33507a"))
        cv.drawRect(B.skia.Rect.MakeLTRB(540 + bx + (4 - 62 * step_on) * s, -600, 540 + bx + (204 - 62 * step_on) * s, floor - 540 * s), SS.fill(B.X.pal("joan", yr)["top"]))
        hop = 26 * math.exp(-(tt - C["ouch"]) * 5) * (tt >= C["ouch"]) * step_on
        B.trousers(cv, 540 + bx - 104 * s, floor - 470 * s - hop, s, w["a"], w["b"], floor - hop, "#23232c" if yr == 0 else "#6b5a4a", 1, "black" if yr == 0 else "slipper")
        B.skirt(cv, 540 + bx + (104 - 62 * step_on) * s, floor - 565 * s, s, jw["a"], jw["b"], floor + 14 * s - 10 * step_on * s, B.X.pal("joan", yr)["top"], -1, "white" if yr == 0 else "court", .6 * math.sin(math.pi * b / 3), gown=yr == 0)
    return fn


def pair(t, x, y, s, b=None, **k):
    return lambda cv, tt: B.couple(cv, x, y, s, tt, beat(tt) if b is None else b, **k)


# ================================================================= the shots
def h_hook(u, t):
    """the hook: a needle, a blank look, a hand, his feet"""
    n1, n2 = .92, at("but not this.") - .08
    if t < n1:
        k = ease_in(ramp(t, 0, C["drop1"]))
        cam = shake(move((560, 960, 1.05), (520, 980, 1.3), 0, n1, t), t, C["drop1"], 9)
        return flat(t, lambda cv, tt: B.deck(cv, tt, arm_k=1, ang=spin(tt), lift=1 - k), cam=cam)
    if t < n2:
        cam = move((540, 860, 1.2), (540, 840, 1.34), n1, n2, t)
        return room(t, cam=cam, blur_bg=7, tint=COLD, tod="eve", items=seated("ray", brow=.7, brow_up=.5, smile=-.1, look=.1, lookv=.1, tilt=4))
    if t < C["watch"]:
        k = ease_out(ramp(t, n2 + .05, n2 + .5))
        cam = move((560, 900, 1.05), (570, 880, 1.12), n2, C["watch"], t)
        return room(t, cam=cam, blur_bg=6, lights=.8, on=1, tod="eve", items=[
            per("ray", 390, 800, 1.45, smile=1, blush=.5, brow_up=.4, look=.6, turn=.3, tilt=4 * k, hl=(-150, 420, .3, 176), hr=(lerp(130, 336, k), lerp(440, 300, k), .8 * k, lerp(170, 76, k)))])
    cam = move((540, 1180, 1.0), (540, 1230, 1.12), C["watch"], C["keysin"], t)
    return room(t, cam=cam, blur_bg=5, lights=.8, tod="eve", items=[feet(t, (t - C["watch"]) / U)])


def s_keysin(u, t):
    """it started small: he's lost something"""
    t0, t1 = C["keysin"], C["keys"]
    q = math.sin(t * 9)
    cam = move((540, 960, 1.0), (540, 940, 1.1), t0, t1, t)
    return room(t, cam=cam, on=0, items=[per("ray", 540, 760, 1.4, brow=.6, brow_up=.6, look=.8 * q, lookv=.6, smile=0, tilt=4 * q, hl=(-86 + 10 * q, 380 - 24 * q, .3, 150), hr=(86 + 10 * q, 380 + 24 * q, .3, -150))])


def s_keys(u, t):
    """his keys: in the fridge"""
    t0, t1 = C["keys"], C["specs"]
    return flat(t, lambda cv, tt: B.fridge(cv, tt, tt - t0), cam=move((540, 1040, 1.0), (530, 1120, 1.28), t0, t1, t))


def s_specs(u, t):
    """his glasses: on his head"""
    t0, t1 = C["specs"], C["day"]
    q = math.sin(t * 8)
    cam = move((540, 800, 1.25), (540, 770, 1.4), t0, t1, t)
    return room(t, cam=cam, blur_bg=6, items=[per("ray", 540, 860, 1.6, specs_up=1, brow_up=.8, brow=.4, look=.9 * q, lookv=.5, mouth=.2, tilt=5 * q, hl=(-150, 210, .8, -20), hr=(150, 210, .8, 20))])


def s_day(u, t):
    """then, what day it was"""
    t0, t1 = C["day"], C["polite"]
    return flat(t, lambda cv, tt: B.calendar(cv, tt, ramp(tt, t0 + .1, t1 - .5)), cam=move((540, 940, 1.0), (540, 960, 1.14), t0, t1, t))


def s_polite(u, t):
    """he looked at me, so politely"""
    t0, t1 = C["polite"], C["met"]
    cam = move((540, 900, 1.05), (540, 860, 1.25), t0, t1, t)
    k = ease_io(ramp(t, at("he looked at") - .1, at("at me, so") + .1))
    return room(t, cam=cam, blur_bg=5, season="autumn", items=seated("ray", look=lerp(-.8, .05, k), turn=lerp(-.4, 0, k), smile=lerp(.1, .6, k), brow_up=.6 * k, tilt=-4 * k, brow=.3))


def s_met(u, t):
    """I'm sorry.  Have we met?"""
    t0, t1, w = C["met"], C["years58"], end("Have we met?")
    if t < w + .02:
        cam = move((540, 850, 1.3), (540, 840, 1.42), t0, w, t)
        return room(t, cam=cam, blur_bg=6, season="autumn", items=seated("ray", smile=.6, brow_up=.8, brow=.5, tilt=5, mouth=max(said(t, "I'm sorry."), said(t, "Have we met?"))))
    cam = move((540, 860, 1.25), (540, 850, 1.36), w, t1, t)
    return room(t, cam=cam, blur_bg=6, season="autumn", tint=COLD, items=[per("joan", 540, 880, 1.65, brow=1, brow_up=.7, eyes_wide=.35, smile=-.3, tear=.4 * ramp(t, w, t1), hl=(-20, 230, .3, 30))])


def s_years58(u, t):
    """we'd been married fifty-eight years: the photo on the wall"""
    t0, t1 = C["years58"], C["labels"]
    return room(t, blur_bg=0, nolamp=1, season="autumn", tint=COLD, cam=move((170, 580, 2.3), (118, 565, 2.9), t0, t1, t))


def s_labels(u, t):
    """so I put labels on everything"""
    t0, t1 = C["labels"], C["cup"]
    k = ease_out(ramp(t, t0 + .1, t0 + .7))
    cam = move((540, 960, 1.02), (540, 960, 1.1), t0, t1, t)
    return room(t, cam=cam, labels=1, blur_bg=1.2, season="autumn", items=[
        per("joan", 480, 780, 1.4, look=.8, turn=.4, smile=.3, brow=.5, brow_up=.3, hl=(-110, 330, .3, 60), hr=(lerp(120, 190, k), lerp(400, 190, k), .5, 60)),
        lambda cv, tt: B.label(cv, 850, 1010, 1.15 * lerp(1.4, 1, k), "fern", 6, a=k)])


def _inserts(fn, key, nxt):
    def sh_(u, t):
        k = ramp(t, C[key], C[key] + .22)
        return flat(t, lambda cv, tt: fn(cv, tt, k), cam=shake(move((540, 1060, 1.0), (540, 1060, 1.08), C[key], C[nxt], t), t, C[key] + .1, 6))
    sh_.__doc__ = "a label: " + key
    return sh_


s_cup, s_door = _inserts(B.cup, "cup", "door"), _inserts(B.door, "door", "me")


def s_me(u, t):
    """me"""
    t0, t1 = C["me"], C["pretty"]
    k = ease_out(ramp(t, t0, t0 + .22))
    return room(t, cam=move((560, 960, 1.35), (580, 1000, 1.5), t0, t1, t), blur_bg=6, season="autumn", items=[
        per("joan", 540, 800, 1.65, smile=.35, brow=.7, brow_up=.4, lookv=.2, tag=k, hr=(84, 336, .3, -32), hl=(-120, 400, .3, 150))])


def s_pretty(u, t):
    """Joan.  What a pretty name."""
    t0, t1 = C["pretty"], C["learned"]
    w = at("What a pretty") - .05
    if t < w:
        return room(t, cam=move((540, 860, 1.2), (540, 850, 1.3), t0, w, t), blur_bg=6, season="autumn", items=seated("ray", look=.2, lookv=.6, brow=.3, brow_up=.3, smile=.4, tilt=3, mouth=said(t, "Joan. What", amt=.4)))
    return room(t, cam=move((540, 850, 1.3), (540, 840, 1.44), w, t1, t), blur_bg=6, season="autumn", items=seated("ray", look=.05, smile=1, brow_up=.6, blush=.5, tilt=-3, mouth=said(t, "What a pretty name.", amt=.35)))


def s_learned(u, t):
    """every morning, he learned it"""
    t0, t1 = C["learned"], C["gone"]
    q = math.sin(t * 4)
    return room(t, cam=move((540, 960, 1.05), (540, 940, 1.16), t0, t1, t), blur_bg=4, season=("autumn", "winter", "spring")[min(2, int(3 * ramp(t, t0, t1)))], items=[
        *seated("ray", x=300, y=930, s=1.12, look=.8, turn=.45, smile=.9, brow_up=.4, tilt=3 * q),
        per("joan", 800, 850, 1.35, look=-.8, turn=-.4, smile=.8, brow=.3, tag=1, tilt=-3 * q, hr=(60, 360, .3, -50), hl=(-60, 360, .3, 50))])


def s_gone(u, t):
    """and every night, it was gone: the letters go"""
    t0, t1 = C["gone"], C["fine"]
    ks = [1 - ease_io(ramp(t, t0 + .45 + .22 * i, t0 + .85 + .22 * i)) for i in range(4)]

    def fn(cv, tt):
        cv.drawRect(B.skia.Rect.MakeLTRB(-1200, -1200, 2400, 3200), SS.fill("#a8483a", shader=B.lin((0, 0), (0, 1900), ["#8a3a34", "#b85646"])))
        for i in range(-6, 16):
            cv.drawLine(150 * i, -1200, 150 * i + 260, 3200, SS.stroke("#8a3a30", 5, a=.35))
        B.label(cv, 540, 900, 4.6, "Joan", -5, ks=ks)
        for i in range(4):              # each letter lifts off
            g = 1 - ks[i]
            if 0 < g < 1:
                f = B.R._font(B.HAND, 62 * 4.6)
                with SS.Xf(cv, 320 + 150 * i + 120 * g, 1040 - 380 * g, rot=40 * g):
                    cv.drawString("Joan"[i], -50, 0, f, SS.fill(B.INK, (1 - g) * .8))
    return flat(t, fn, tint=(1.0, .86, .80), cam=move((540, 940, 1.0), (540, 920, 1.12), t0, t1, t))


def s_fine(u, t):
    """I told everyone I was fine"""
    t0, t1 = C["fine"], C["wasnt"]
    return room(t, cam=move((540, 900, 1.15), (540, 880, 1.25), t0, t1, t), tod="eve", blur_bg=5, items=[
        per("joan", 540, 850, 1.6, smile=1, grin=.5, brow=.8, brow_up=.4, tag=1, hl=(-110, 400, .3, 150), hr=(150, 170 + 8 * math.sin(t * 9), .9, 14))])


def s_wasnt(u, t):
    """I wasn't"""
    t0, t1 = C["wasnt"], C["grandson"]
    k = ease_io(ramp(t, t0, t0 + .4))
    return room(t, cam=move((540, 900, 1.15), (540, 850, 1.4), t0, t1, t), tod="eve", blur_bg=6, tint=lambda_tint(k), items=[
        per("joan", 540, 850, 1.6, smile=lerp(.5, -.5, k), brow=1, brow_up=.3, tear=k, lookv=.7 * k, tag=1, tilt=6 * k, hl=(-110, 400, .3, 150), hr=(lerp(150, 30, k), lerp(170, 200, k), .3, lerp(14, -30, k)))])


def lambda_tint(k):
    return tuple(lerp(1, c, k) for c in (1.05, .92, .86))


def s_grandson(u, t):
    """then our grandson found an old record"""
    t0, t1 = C["grandson"], C["whats"]
    k = ease_out(ramp(t, t0 + .5, t0 + 1.0))
    return room(t, cam=move((540, 960, 1.05), (540, 940, 1.18), t0, t1, t), blur_bg=4, items=[
        per("finn", 540, lerp(1080, 830, k), 1.45, bot=330, smile=.9, eyes_wide=.4 * k, brow_up=.8 * k, lookv=lerp(.7, 0, k), hl=(-70, 200, .3, 20), hr=(90, 190, .3, -20)),
        lambda cv, tt: B.sleeve(cv, 560, lerp(1400, 1210, k), 1.05, rot=6 - 10 * k), F(B.crate, 540, 1530, 1.35), lambda cv, tt: B.dust(cv, 540, 1250, tt)])


def s_whats(u, t):
    """Grandma?  What's this one?"""
    t0, t1 = C["whats"], C["song"]
    return room(t, cam=move((540, 940, 1.15), (540, 920, 1.28), t0, t1, t), blur_bg=5, items=[
        per("finn", 540, 800, 1.6, brow_up=.9, brow=.3, smile=.6, look=.5, turn=.2, tilt=-5, mouth=max(said(t, "Grandma?"), said(t, "What's this one?")), hl=(-150, 330, .3, 60), hr=(150, 330, .3, -60)),
        lambda cv, tt: B.sleeve(cv, 540, 1260, 1.15, rot=-4 + 2 * math.sin(tt * 3))])


def s_song(u, t):
    """our wedding song"""
    t0, t1 = C["song"], C["y67"]
    return room(t, cam=move((540, 880, 1.2), (540, 860, 1.34), t0, t1, t), blur_bg=6, items=[
        per("joan", 540, 850, 1.65, eyes_wide=.4, brow=.7, brow_up=.9, smile=.6, tear=.5, tag=1, lookv=.2, hl=(-60, 340, .3, 40))])


def s_y67(u, t):
    """1967: the hall"""
    t0, t1 = C["y67"], C["couldnt"]
    return room(t, bg="hall", old=.25, blur_bg=1.5, cam=move((540, 940, 1.0), (540, 960, 1.12), t0, t1, t), items=[pair(t, 540, 690, .92, b=(t - t0) / U, yr=0)],
                hud=[chip(lambda tt: "1967", size=110, y=205), lambda cv, tt: cv.drawPaint(SS.fill("#ffffff", .8 * flash(tt, t0, .25)))])


def _kitchen67(t, **kw):
    return room(t, bg="kitchen", era=0, season="spring", old=.4, clock=(11, 40), **kw)


def s_couldnt(u, t):
    """Ray couldn't dance"""
    t0, t1 = C["couldnt"], C["broom"]
    q = (t - t0) * 7
    return _kitchen67(t, cam=move((540, 960, .98), (540, 960, 1.06), t0, t1, t), items=[
        lambda cv, tt: B.trousers(cv, 540, 720 + 410, 1, (.5 + .9 * math.sin(q), max(0, math.sin(q))), (.5 - .9 * math.sin(q), max(0, -math.sin(q))), 1560, "#5a5a68", 1, "black"),
        per("ray", 540 + 26 * math.sin(q), 720 - 14 * abs(math.sin(q)), 1.0, yr=0, wear="apron67", eyes_wide=.6, brow=1, brow_up=.6, lookv=.9, mouth=.3, tilt=9 * math.sin(q + .5), bot=430,
            hl=(-220, 150 + 60 * math.sin(q), .9, -60), hr=(220, 150 - 60 * math.sin(q), .9, 60))])


def s_broom(u, t):
    """so he practised for months.  With a broom"""
    t0, t1, w = C["broom"], C["onday"], at("With a broom.") - .1
    b = (t - t0) / U
    f = B.waltz(b)
    bx = (f["body"] - .5) * 90
    if t < w:
        cam = move((540, 1330, 1.55), (540, 1300, 1.45), t0, w, t)
    else:
        cam = move((560, 960, 1.0), (560, 940, 1.1), w, t1, t)
    sea = ("winter", "spring", "summer")[min(2, int(3 * ramp(t, t0, w + .1)))]
    ry = 690 - 16 * f["rise"]
    return room(t, bg="kitchen", era=0, season=sea, old=.4, clock=(11, 40), cam=cam, items=[
        lambda cv, tt: B.trousers(cv, 440 + bx, ry + 410, 1, f["a"], f["b"], 1570, "#5a5a68", 1, "black"),
        lambda cv, tt: B.arm(cv, 440 + bx, ry, 1, "ray", 1, (196, 310), 0, "apron67", hand=False),
        per("ray", 440 + bx, ry, 1.0, yr=0, wear="apron67", eyes_closed=.95 * (t > w), smile=1, blush=.6, turn=.6, look=.9, tilt=6, noarms=1, bot=430),
        lambda cv, tt: B.broom(cv, 650 + bx, ry + 24, .92, 4 + 3 * math.sin(math.pi * b / 3)),
        lambda cv, tt: B.arm(cv, 440 + bx, ry, 1, "ray", -1, (196, 210), 0, "apron67", open_k=.1, rot=60)])


def s_onday(u, t):
    """and on the day"""
    t0, t1 = C["onday"], C["leading"]
    return room(t, bg="hall", old=.25, blur_bg=1.5, cam=move((540, 960, 1.0), (560, 900, 1.2), t0, t1, t), items=[pair(t, 540, 690, .95, b=(t - t0) / U, yr=0)])


def s_leading(u, t):
    """Joan!  You're leading!"""
    t0, t1 = C["leading"], C["always"]
    k = ramp(t, t0, t1)
    x = lerp(420, 700, ease_io(k))      # she's off, he follows
    return room(t, bg="hall", nobanner=1, old=.25, blur_bg=1.5, cam=move((560, 860, 1.3), (580, 850, 1.42), t0, t1, t), items=[
        lambda cv, tt: B.couple(cv, x, 700, .95, tt, (tt - t0) / U * 1.6, yr=0,
                                ray=dict(eyes_wide=.6, brow_up=1, brow=.6, smile=.4, mouth=max(said(t, "Joan! You're"), said(t, "You're leading!")), tilt=-9),
                                joan=dict(grin=1, smile=1, eyes_closed=.95, tilt=-9))])


def s_always(u, t):
    """I always did"""
    t0, t1 = C["always"], C["needle"]
    return room(t, cam=move((540, 880, 1.25), (540, 870, 1.36), t0, t1, t), blur_bg=6, items=[
        per("joan", 540, 850, 1.65, smile=1, blush=.7, brow=.4, brow_up=.3, tear=.7, tag=1, look=.3, lookv=.2, tilt=-5, hl=(-60, 340, .3, 40))])


def s_needle(u, t):
    """so Finn put the needle down"""
    t0, t1, d = C["needle"], C["foot"], C["drop2"]
    k = ease_io(ramp(t, t0 + .2, d - .3))
    q = ease_in(ramp(t, d - .3, d))
    cam = shake(cam_path([(t0, (620, 960, .96)), (d, (560, 1000, 1.18)), (t1, (520, 980, 1.34))], t), t, d, 8)
    a = lerp(0, 1, k)

    def hand(cv, tt):
        P = B.X.pal("finn")
        o = ease_io(ramp(tt, d + .1, d + .7))
        ang = math.radians(lerp(4, 24, a))
        hx, hy = 1010 - 520 * math.sin(ang) + 60 + 500 * o, 540 + 560 * math.cos(ang) + 130 + 500 * o
        cv.drawLine(hx + 40, hy + 40, hx + 420, hy + 900, SS.stroke("#b8842a", 128, cap="round"))
        cv.drawLine(hx + 40, hy + 40, hx + 420, hy + 900, SS.stroke("#f0b43c", 114, cap="round"))
        B.PP.hand(cv, hx, hy, 1.9, -24, P, open_k=.15, flip=True)
    return flat(t, lambda cv, tt: B.deck(cv, tt, arm_k=a, ang=spin(tt, t0), lift=1 - q), cam=cam, over=[hand])


def s_foot(u, t):
    """and Ray's foot started to tap.  One, two, three"""
    t0, t1 = C["foot"], C["stood"]
    b = beat(t)
    w2 = ONE + 3 * U - .06
    if t < w2:                          # the slipper
        z = 1.0 if t < ONE else 1.0 + .05 * math.exp(-((b % 1) * U) * 7)
        amt = ease_io(ramp(t, at("foot started to") - .1, at("tap.") + .1))
        up = amt * abs(math.sin(math.pi * clamp((b % 1 - .35) / .65)))
        cam = move((540, 1180, 1.05 * z), (540, 1200, 1.2 * z), t0, w2, t)

        def fn(cv, tt):
            cv.drawPath(B.ellipse(540, 1450, 560, 60), SS.fill("#1a0c04", .4, blur=20))
            B.armchair(cv, 440, 1330, 2.3)
            B.armchair(cv, 440, 1330, 2.3, front=True)
            for i, (x, u_) in enumerate(((330, 0), (730, up))):
                c_ = B.shade("#6b5a4a", (.8, .98)[i])
                cv.drawLine(x - 30, 860, x - 34, 1290, SS.stroke(c_, 190, cap="butt"))
                cv.drawCircle(x - 30, 860, 104, SS.fill(B.shade(c_, 1.06), shader=B.rad((x - 40, 820), 130, [B.shade(c_, 1.2), c_])))
                cv.drawLine(x - 130, 1296, x + 62, 1296, SS.stroke(B.shade(c_, .8), 14))
                with SS.Xf(cv, x - 120, 1450, rot=-20 * u_):
                    B.shoe(cv, 120, 0, 2.3, "slipper")
        return room(t, cam=cam, blur_bg=7, on=1, items=[fn])
    k = ease_io(ramp(t, w2, w2 + 1.1))  # his face wakes up
    b2 = 7 * math.sin(math.pi * b)
    return room(t, cam=move((540, 880, 1.22), (540, 860, 1.36), w2, t1, t), blur_bg=6, on=1, items=seated(
        "ray", look=lerp(-.3, .6, k), lookv=lerp(.6, -.1, k), eyes_wide=.5 * k, brow_up=k, brow=.4, smile=lerp(.1, .9, k), tilt=b2 * .7, bounce=-abs(b2)))


def s_stood(u, t):
    """he stood up"""
    t0, t1 = C["stood"], C["hand"]
    k = ease_io(ramp(t, t0 + .05, t0 + .75))
    y = lerp(1010, 640, k)
    return room(t, cam=cam_path([(t0, (540, 1060, 1.12)), (t1, (540, 900, 1.05))], t), blur_bg=4, on=1, lights=.25 * k, items=[
        F(B.armchair, 540, 1590, 1.1), lambda cv, tt: B.trousers(cv, 540, y + 1.05 * 410, 1.05, (.5, 0), (.5, 0), 1575, "#6b5a4a", 1, "slipper", spread=52),
        per("ray", 540, y, 1.05, look=.4, smile=.8, brow_up=.5, eyes_wide=.2, bot=430, hl=(-130, lerp(330, 430, k), .3, lerp(150, 176, k)), hr=(130, lerp(330, 430, k), .3, lerp(-150, -176, k)))])


def _ask(t, cam, k, **kw):
    """he holds out his hand to her: the two of them, standing"""
    rs = dict(dict(turn=.5, look=.9, smile=.9, tilt=4, brow_up=.4, blush=.4), **kw.pop("ray", {}))
    js = dict(dict(turn=-.5, look=-.9, smile=.3, brow=.8, brow_up=.8, eyes_wide=.3, tag=1, tear=.6), **kw.pop("joan", {}))
    g = kw.pop("give", 0)
    return room(t, cam=cam, on=1, items=[
        lambda cv, tt: cv.drawPath(B.ellipse(540, 1530, 420, 28), SS.fill("#1a0c04", .3, blur=12)),
        lambda cv, tt: B.trousers(cv, 320, 660 + 390, .95, (.5, 0), (.5, 0), 1520, "#6b5a4a", 1, "slipper", spread=46),
        per("ray", 320, 660, .95, bot=430, hl=(-120, 420, .3, 160), hr=(lerp(130, 232, k), lerp(430, 236, k), .8 * k, lerp(170, 74, k)), **rs),
        per("joan", 770, 690, .93, bot=322, over=lambda cv_: B.skirt(cv_, 770, 690 + 318, .93, (.5, 0), (.5, 0), 1530, B.X.pal("joan")["top"], -1, "court", 0), hr=(54, 340, .3, -44), hl=(lerp(-54, -236, g), lerp(340, 214, g), .4, lerp(44, -80, g)), **js)], **kw)


def s_hand(u, t):
    """he held out his hand"""
    t0, t1 = C["hand"], C["may"]
    return _ask(t, move((540, 1000, 1.0), (540, 940, 1.15), t0, t1, t), ease_out(ramp(t, t0 + .2, t0 + .7)), lights=.35)


def s_may(u, t):
    """may I have this dance?"""
    t0, t1, w = C["may"], C["danced"], end("have this dance?")
    return _ask(t, move((500, 850, 1.35), (540, 860, 1.42), t0, t1, t), 1, lights=lerp(.35, .7, ramp(t, t0, t1)), blur_bg=4,
                ray=dict(mouth=said(t, "May I have this dance?"), tilt=6), joan=dict(smile=lerp(.3, 1, ramp(t, w - .1, w + .3))), give=ease_io(ramp(t, w - .05, w + .4)))


def s_danced(u, t):
    """and he danced"""
    t0, t1, f = C["danced"], C["step"], C["fall"]
    fl = 1 - 2 * ease_io(ramp(t, t0 + 1.6, t0 + 2.4))
    q = ramp(t, f, f + 1.0)

    def falling(cv, tt):                # the label comes off.  Nobody notices
        if tt >= f:
            with SS.Xf(cv, lerp(668, 790, q) + 60 * math.sin(q * 9) * (1 - q), lerp(860, 1600, q), sx=.55, sy=lerp(.55, .3, q), rot=-14 + 130 * (1 - q) * math.sin(q * 7)):
                B.label(cv, 0, 0, 1, "Joan")
    return room(t, on=1, blur_bg=2, lights=lerp(.7, 1, ramp(t, t0, t0 + .6)), cam=move((540, 960, 1.08), (540, 960, .98), t0, t1, t), items=[
        pair(t, 540, 660, 1.0, flip=fl, tag=1 if t < f else 0, joan=dict(eyes_wide=.3 * (t < t0 + 1), brow_up=.5)), falling])


def s_step(u, t):
    """every step"""
    t0, t1 = C["step"], C["turn"]
    return room(t, blur_bg=5, lights=1, cam=move((540, 1200, 1.05), (540, 1240, 1.16), t0, t1, t), items=[feet(t, beat(t))])


def s_turn(u, t):
    """every turn"""
    t0, t1 = C["turn"], C["single"]
    return room(t, on=1, blur_bg=2.5, lights=1, cam=move((540, 920, 1.1), (560, 920, 1.18), t0, t1, t), items=[pair(t, 520, 690, .98, twirl=ease_io(ramp(t, t0 + .1, t1 - .12)))])


def s_single(u, t):
    """he didn't miss a single one: now, and 1967"""
    t0, t1 = C["single"], C["but"]
    m = at("miss a single") - .02
    cam = move((540, 900, 1.12), (540, 890, 1.22), t0, t1, t)
    if t < m:
        return room(t, on=1, blur_bg=2.5, lights=1, cam=cam, items=[pair(t, 540, 670, 1.0)])
    return room(t, bg="hall", old=.25, blur_bg=2, cam=cam, items=[pair(t, 540, 670, 1.0, yr=0)], hud=[lambda cv, tt: cv.drawPaint(SS.fill("#fff4d8", .8 * flash(tt, m, .3)))])


def s_but(u, t):
    """but I did"""
    t0, t1 = C["but"], C["toes"]
    return room(t, on=1, blur_bg=4, lights=1, cam=move((620, 800, 1.6), (640, 790, 1.75), t0, t1, t), items=[pair(t, 540, 690, 1.0, joan=dict(eyes_wide=.5, brow_up=1, brow=.8, smile=.1, lookv=.9, look=-.3, tilt=2))])


def s_toes(u, t):
    """I stepped on his toes"""
    t0, t1 = C["toes"], C["again"]
    k = ease_io(ramp(t, C["ouch"] - .35, C["ouch"]))
    return room(t, blur_bg=5, lights=1, cam=shake(move((540, 1230, 1.15), (520, 1270, 1.35), t0, t1, t), t, C["ouch"], 16), items=[
        feet(t, 0.0 if t > C["ouch"] - .4 else beat(t), step_on=k, lab=True)])


def s_again(u, t):
    """You're leading again, Joan."""
    t0, t1 = C["again"], C["joan"]
    return room(t, on=1, blur_bg=4, lights=1, tint=GOLD_T, cam=move((450, 770, 1.9), (450, 750, 2.15), t0, t1, t), items=[
        pair(t, 540, 690, 1.0, ray=dict(smile=1, grin=.0, mouth=said(t, "You're leading again, Joan.", amt=.4), brow_up=.5, blush=.7, tilt=8, wink=0), joan=dict(smile=.7, brow_up=.4))])


def s_joan(u, t):
    """Joan."""
    t0, t1 = C["joan"], C["nolabel"]
    return room(t, on=1, blur_bg=5, lights=1, cam=move((590, 790, 1.8), (640, 775, 2.35), t0, t1, t), items=[
        pair(t, 540, 690, 1.0, b=beat(t0) + .2, ray=dict(smile=1, tilt=8, blush=.6), joan=dict(eyes_wide=.7, brow_up=1, brow=.9, smile=.2, mouth=.3 * bump(t, t0, t0 + .2, t0 + .5, t0 + .7), tear=ramp(t, t0, t0 + .6), tilt=2))])


def s_nolabel(u, t):
    """and I wasn't wearing my label"""
    t0, t1, w = C["nolabel"], C["three"], at("my label. For") - .1
    if t < w:
        k = ease_io(ramp(t, t0, w - .2))
        return room(t, on=1, blur_bg=6, lights=1, cam=cam_lerp((560, 850, 1.3), (610, 1060, 1.75), k), items=[
            per("joan", 540, 800, 1.6, lookv=.9, look=.3, brow_up=1, brow=.8, eyes_wide=.3, mouth=.2, tear=.8, hr=(74, 226, .5, -40), hl=(-120, 410, .3, 150))])

    def fn(cv, tt):
        with SS.Xf(cv, 540, 1080, sx=2.9, sy=2.1, rot=-10):
            B.label(cv, 0, 0, 1, "Joan")
    return room(t, blur_bg=1.0, lights=.8, cam=move((540, 1130, 1.1), (540, 1110, 1.3), w, t1, t), bg="rug", items=[fn])


def s_three(u, t):
    """for three minutes, I had my husband back"""
    t0, t1 = C["three"], C["ended"]
    k = bump(t, at("I had my") - .1, at("I had my") + .5, t1 - .5, t1 - .1)
    cam = move((540, 860, 1.25), (540, 830, 1.5), t0, t1, t)
    cl = dict(eyes_closed=.95, smile=1, look=0)
    return room(t, on=1, blur_bg=4, lights=1, tint=GOLD_T, cam=cam, items=[
        pair(t, 540, 690, 1.0, ray=dict(cl, tilt=10), joan=dict(cl, tilt=-14, tear=.8), a=1.0 if k < .97 else 0),
        lambda cv, tt: B.couple(cv, 540, 690, 1.0, tt, beat(tt), yr=0, a=k, ray=dict(cl, tilt=10), joan=dict(cl, tilt=-14))])


def s_ended(u, t):
    """then the song ended: the lights go"""
    t0, t1, e = C["ended"], C["thank"], C["end_of_song"]
    k = ease_io(ramp(t, t0 + .1, e + .35))
    return room(t, on=0, blur_bg=2.5, lights=1 - k, cam=move((540, 900, 1.12), (540, 940, 1.0), t0, t1, t), tint=lambda_tint(.6 * k), tod="eve", items=[
        pair(t, 540, 670, 1.0, b=beat(t0) + .8 * ease_out(ramp(t, t0, e)), ray=dict(smile=lerp(1, .2, k), brow=.5 * k, brow_up=.5 * k, look=lerp(.85, .4, k), tilt=lerp(5, 0, k)), joan=dict(smile=lerp(1, .3, k), brow=.7 * k, tear=k))])


def s_thank(u, t):
    """thank you, miss"""
    t0, t1 = C["thank"], C["met2"]
    return room(t, tod="eve", blur_bg=6, cam=move((540, 870, 1.25), (540, 860, 1.32), t0, t1, t), items=[
        per("ray", 540, 850, 1.6, smile=.8, brow_up=.5, brow=.3, tilt=5 * ramp(t, t0, t1), mouth=said(t, "Thank you, miss."), hl=(-130, 430, .3, 170), hr=(30, 250, .3, -40))])


def s_met2(u, t):
    """have we met?"""
    t0, t1 = C["met2"], C["notyet"]
    return room(t, tod="eve", blur_bg=6, cam=move((540, 860, 1.32), (540, 850, 1.42), t0, t1, t), items=[
        per("ray", 540, 850, 1.6, smile=.6, brow_up=.8, brow=.5, tilt=5, mouth=said(t, "Have we met?", 1), hl=(-130, 430, .3, 170), hr=(30, 250, .3, -40))])


def s_notyet(u, t):
    """not yet"""
    t0, t1 = C["notyet"], C["playit"]
    return room(t, tod="eve", blur_bg=6, cam=move((540, 900, 1.5), (540, 880, 1.7), t0, t1, t), items=[
        per("joan", 540, 860, 1.65, smile=1, blush=.7, brow=.4, brow_up=.4, tear=1, tilt=-6, mouth=said(t, "Not yet."), hl=(-30, 250, .3, 30))])


def s_playit(u, t):
    """Finn?  Play it again."""
    t0, t1 = C["playit"], C["endcard"]
    w = at("Play it again.") - .1
    if t < w:
        return room(t, tod="eve", blur_bg=6, cam=move((540, 870, 1.35), (540, 860, 1.4), t0, w, t), items=[
            per("joan", 540, 860, 1.65, smile=.9, look=.9, turn=.5, blush=.6, brow_up=.6, tear=.8, tilt=3, mouth=said(t, "Finn? Play"), hl=(-30, 250, .3, 30))])
    k = ease_out(ramp(t, w, w + .3))
    return room(t, tod="eve", blur_bg=5, cam=move((540, 900, 1.2), (540, 890, 1.28), w, t1, t), items=[
        per("finn", 540, 840, 1.6, grin=1, smile=1, brow_up=.7, tear=.6, hl=(-120, 400, .3, 150), hr=(lerp(120, 120, k), lerp(400, 150, k), .1, lerp(150, 6, k)))])


def s_end(u, t):
    """the end card: again"""
    t0 = C["endcard"]
    b = (t - t0) / U
    fl = 1 - 2 * ease_io(ramp(t, t0 + 1.5, t0 + 2.3))
    cam = move((540, 960, 1.12), (540, 960, 1.0), t0, t0 + 1.2, t)
    return room(t, on=1, blur_bg=2, lights=ramp(t, t0, t0 + .5), tod="eve", cam=cam, items=[
        F(B.armchair, 170, 1500, .78), per("finn", 170, 1090, .74, grin=.9, smile=1, look=.8, turn=.4, bounce=-6 * abs(math.sin(math.pi * b)), hl=(-20, 230, .5, 20 + 14 * math.sin(math.pi * b)), hr=(30, 230, .5, -20 - 14 * math.sin(math.pi * b)), bot=400),
        F(B.armchair, 170, 1500, .78, front=True), lambda cv, tt: B.couple(cv, 620, 700, .95, tt, b, flip=fl, ray=dict(blush=.5), joan=dict(blush=.6))],
        hud=[lambda cv, tt: [B.heart(cv, 560 + 50 * i, 640 - 200 * ((tt * .5 + i * .27) % 1), .5, a=.8 * ramp(tt, t0 + .8, t0 + 1.2) * (1 - (tt * .5 + i * .27) % 1)) for i in range(4)]])


# ================================================================= the edit
def stamp(t0, t1, text, col=YELLOW, cy=330, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


NAMES = ["keysin", "keys", "specs", "day", "polite", "met", "years58", "labels", "cup", "door", "me", "pretty", "learned", "gone", "fine", "wasnt", "grandson", "whats", "song", "y67",
         "couldnt", "broom", "onday", "leading", "always", "needle", "foot", "stood", "hand", "may", "danced", "step", "turn", "single", "but", "toes", "again", "joan", "nolabel",
         "three", "ended", "thank", "met2", "notyet", "playit", "endcard"]
C["watch"] = at("Watch his feet.") - CUT


def build():
    S_ = T.ToonShot
    c = C
    fns = dict(globals(), s_endcard=s_end)
    shots = [S_(0.0, c["keysin"], h_hook, h_hook.__doc__)]
    for k0, nxt in zip(NAMES, NAMES[1:] + ["duration"]):
        assert c[nxt] > c[k0], (k0, nxt)
        shots.append(S_(c[k0], c[nxt], fns["s_" + k0], fns["s_" + k0].__doc__))
    hook = dict(t1=c["keysin"] + 0.02, lines=[
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=96, spans=[("He forgot", WHITE)], cx=W2, cy=190, stroke=11)),
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=96, spans=[("my ", WHITE), ("NAME", YELLOW), ("...", WHITE)], cx=W2, cy=305, stroke=11)),
        dict(t=at("but not this.") - 0.05, item=dict(font=B.F_XBOLD, size=96, spans=[("but not ", WHITE), ("THIS", PINK)], cx=W2, cy=420, stroke=11)),
    ])
    overlays = [
        stamp(c["watch"] + .05, c["keysin"], "WATCH HIS FEET", col=YELLOW, size=104, cy=590, emoji=("👀", 96)),
        stamp(c["keys"] + .12, c["specs"], "THE FRIDGE?!", col=WHITE, size=112, emoji=("🔑", 104)),
        stamp(at("glasses. Then,") + .1, c["day"], "ON HIS HEAD", col=WHITE, size=124, emoji=("👓", 104)),
        stamp(at("met? We'd") + .1, c["years58"], "MY HUSBAND", col=PINK, size=118, emoji=("💔", 100)),
        stamp(at("fifty-eight years.") - .03, c["labels"], "58 YEARS", col=YELLOW, size=150, emoji=("💍", 120)),
        stamp(at("pretty name.") - .03, c["learned"], "PRETTY NAME", col=YELLOW, size=116, emoji=("🥹", 100)),
        stamp(at("gone. I told") - .03, c["fine"], "GONE", col=WHITE, size=150, emoji=("🌙", 120)),
        stamp(at("song. Nineteen") - .03, c["y67"], "OUR SONG", col=YELLOW, size=140, emoji=("🎵", 116)),
        stamp(c["couldnt"] + .35, c["broom"], "TWO LEFT FEET", col=WHITE, size=106, emoji=("😬", 96)),
        stamp(at("broom. And on") - .03, c["onday"], "WITH A BROOM", col=YELLOW, size=108, emoji=("🧹", 98)),
        stamp(at("leading! I always") - .03, c["always"], "YOU'RE LEADING!", col=PINK, size=100, emoji=("😂", 92)),
        *[num(i) for i in range(6)],
        stamp(at("dance? And he") - .03, c["danced"], "MAY I?", col=YELLOW, size=160, emoji=("🥹", 126)),
        stamp(at("step. Every turn.") - .03, c["turn"], "EVERY STEP", col=YELLOW, size=130, emoji=("👣", 110)),
        stamp(at("turn. He didn't") - .03, c["single"], "EVERY TURN", col=YELLOW, size=130, emoji=("💫", 110)),
        stamp(c["ouch"], c["again"], "OUCH", col=RED, size=170, emoji=("😅", 130)),
        stamp(at("Joan. And I") - .03, c["nolabel"], "JOAN?!", col=PINK, size=180, emoji=("😳", 136)),
        stamp(at("label. For") + .05, c["three"], "NO LABEL", col=YELLOW, size=150, emoji=("🥹", 120)),
        stamp(at("yet. Finn?") - .03, c["playit"], "NOT YET", col=PINK, size=160, emoji=("❤️", 124)),
        stamp(at("it again.") - .03, c["endcard"], "AGAIN!", col=YELLOW, size=170, emoji=("🎵", 130)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.4, item=dict(font=B.F_XBOLD, size=136, text="Our Song", cx=W2, cy=225, stroke=10, fill=YELLOW)),
        dict(t=t0 + 0.7, item=dict(font=B.F_XBOLD, size=56, text="Some things you don't forget.", cx=W2, cy=350, stroke=6, fill=WHITE, emoji=("💃", 56))),
        dict(t=t0 + 1.2, item=dict(font=B.F_XBOLD, size=62, text="What's YOUR song?", cx=W2, cy=1790, stroke=7, fill=WHITE, emoji=("👇", 62))),
    ])
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=[(0.0, c["keysin"])])


EDIT = build()
