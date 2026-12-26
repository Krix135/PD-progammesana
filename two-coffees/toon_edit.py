"""The Two Coffees: a one-off 2D animated short in the style of The Umbrella
Girl and the films after it (see README.md for the list).

Every frame is drawn in code (tools/toon_coffee.py, on top of the renderer, the
faces and the hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Nico, the barista)
  HOOK      An old man, two coffees, an empty chair.
  EVERY DAY 8:15, same suit, same table.  Nico thinks he lost his wife, stops
            charging for the second cup and draws a heart on it.  "Wish me luck."
  THE CLUE  One cup left on his table; the other on the next one, with lipstick.
  HE WATCHES  "Is this seat taken?"  "That depends.  Who's asking?"
  TWIST     "You should marry her!"  "I did.  Fifty-five years ago."
  WHY       They leave the house five minutes apart, so he can ask her out again.
  THE END   Nico makes two coffees.  "Wish me luck."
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
import toon_coffee as B  # noqa: E402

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
C = dict(
    everyday=at("every day...") - CUT,
    alone=at("but always sat") - CUT,
    iknew=at("I thought I") - CUT,
    wrong=at("I was so") - 0.05,
    eight=at("Every morning. Eight") - CUT,
    suit=at("Same suit,") - CUT,
    order=at("Two coffees, please.") - CUT,
    him=at("One for him.") - CUT,
    lost=at("I figured he'd") - CUT,
    receipt=at("So I stopped") - CUT,
    heart=at("And I drew") - CUT,
    same=at("He always said") - CUT,
    luck=at("Luck? With what?") - CUT,
    rush=at("But then came") - CUT,
    rest=at("and I never") - CUT,
    clear=at("Until I cleared") - CUT,
    other=at("The other one") - CUT,
    lipstick=at("With lipstick on") - CUT,
    watched=at("So the next") - CUT,
    tie=at("He fixed his") - CUT,
    pick=at("He picked up") - CUT,
    walk=at("And he walked") - CUT,
    seat=at("Excuse me.") - CUT,
    depends=at("That depends.") - CUT,
    laughed=at("She laughed.") - CUT,
    blushed=at("He blushed.") - CUT,
    tray=at("I nearly dropped") - CUT,
    sugar=at("When he came") - CUT,
    marry=at("You should marry") - CUT,
    did=at("I did.") - CUT,
    years=at("Fifty-five years ago.") - CUT,
    what=at("What?! We") - CUT,
    leave=at("We leave the") - CUT,
    again=at("And every morning,") - CUT,
    why=at("But why?") - CUT,
    yes=at("Her saying yes") - CUT,
    once=at("Why would I") - CUT,
    night=at("I thought about") - CUT,
    made=at("And the next") - CUT,
    luck2=at("Wish me luck.", 1) - CUT,
    seat2=at("Excuse me.", 1) - CUT,
    depends2=at("That depends.", 1) - CUT,
)
C["endcard"] = end("Who's asking?", 1) + 0.42
DURATION = round(C["endcard"] + 4.2, 2)
C["duration"] = DURATION
# moments the music and the mix listen for
C["lands"] = [at("ordered two") - 0.04, at("two coffees every") + 0.06]
C["door"] = at("Eight fifteen.") - 0.3
C["pour"] = at("drew a little") - 0.05
C["strike"] = at("charging him for")
C["laugh"] = at("laughed. He") - 0.02
C["wobble"] = at("dropped a tray.") - 0.02
C["ring"] = end("I did.") + 0.03
C["hearts2"] = [at("I made two"), at("coffees. Wish")]
CUES = C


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


def per(who, x, y, s, **k):
    return lambda cv, t: B.person(cv, x, y, s, dict(k, who=who, t=t))


def sit(who, x, y, s, **k):
    return lambda cv, t: B.seat(cv, who, x, y, s, dict(k, t=t))


def F(fn, *a, **k):
    return lambda cv, t: fn(cv, *a, **k)


def cup(x, y, s, **k):
    return lambda cv, t: B.cup(cv, x, y, s, t=t, **k)


def cafe(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    return base(B.render_cafe, hud=hud, **kw)


def top(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    return base(B.render_top, hud=hud, **kw)


def cup_held(hand="r", s=.74, hrt=1.0, off=70, dy=48, **k):
    """a cup and saucer in somebody's hand"""
    return dict(hand=hand, off=off, fn=lambda cv, x, y, sc: B.cup(cv, x, y + dy * sc, s * sc, hrt=hrt, t=k.get("t", 0), steam=k.get("steam", 1)))


REST = dict(hl=(-66, 268, .2, 62), hr=(66, 268, .2, -62))        # both hands on the table


def dot_table(t, x=860, y=850, s=.92, cup_on=False, lip=0.0, elena=True, ex=505, **k):
    """the next table, by the window: always Dot, in the red scarf (and Elena beyond her)"""
    st = dict(dict(smile=.55, turn=-.2, look=-.35), **k)
    ty = y + 318 * s
    r = []
    if elena:
        r += [sit("elena", ex, 905, .62, look=-.3, lookv=.5, tilt=4, hl=(-40, 268, .2, 50), hr=(52, 262, .2, -40)), F(B.table, ex, 1105, 105), F(B.sketchbook, ex, 1096, .62)]
    r += [sit("dot", x, y, s, **dict(REST, **st)), F(B.table, x, ty, 205)]
    if cup_on:
        r.append(cup(x - 50, ty + 12, .56, hrt=1 if not lip else 0, lip=lip, steam=0 if lip else 1, full=.2 if lip else 1))
    return r


# ================================================================= the shots
def h_hook(u, t):
    """the hook: two coffees land, every day, an empty chair"""
    if t < C["everyday"]:
        k = [ease_out(ramp(t, x - .16, x)) for x in C["lands"]]
        cam = shake(shake(move((540, 1000, 1.16), (540, 1020, 1.28), 0, C["everyday"], t), t, C["lands"][0], 9), t, C["lands"][1], 9)
        its = [F(B.chair, 800, 1330, 1.35), sit("frank", 400, 800, 1.5, smile=.55, look=.5, lookv=.5, turn=.2, brow_up=.3, **REST), F(B.table, 560, 1290, 430)]
        its += [cup(390 + 330 * i, lerp(700, 1300, q), 1.12, hrt=i) for i, q in enumerate(k) if q > 0]
        return cafe(t, cam=cam, items=its, far=dot_table(t, 900, 800, .8, elena=False), blur_far=5)
    if t < C["alone"]:                  # the days go by, he doesn't
        k = ramp(t, C["everyday"], C["alone"])
        n = 1 + int(k * 5.99)
        return cafe(t, cam=WD.Camera(540, 1000, 1.05 + .02 * n), tod=("day", "rain", "gold", "day", "rain", "gold")[n - 1], blur_far=2.5,
                    far=dot_table(t, elena=False), items=[
                        sit("frank", 330, 830, 1.5, smile=.5, look=.6, tilt=(-3, 2, 4, -2, 3, 0)[n - 1], turn=.25, **REST), F(B.table, 420, 1290, 340),
                        cup(290, 1300, .95), cup(560, 1300, .95, hrt=1)],
                    hud=[chip(lambda tt: ("MON", "TUE", "WED", "THU", "FRI", "SAT")[n - 1], size=76, y=600)])
    if t < C["iknew"]:                  # alone
        cam = move((560, 1010, 1.0), (640, 1040, 1.2), C["alone"], C["iknew"], t)
        return cafe(t, cam=cam, tod="gold", blur_far=4, far=dot_table(t, 1040, 800, .74, elena=False), items=[
            F(B.chair, 860, 1370, 1.35), sit("frank", 290, 830, 1.5, smile=.15, brow=.25, look=.9, turn=.4, lookv=.15, **REST), F(B.table, 560, 1290, 440),
            cup(330, 1300, 1.0), cup(800, 1300, 1.0, hrt=1)])
    if t < C["wrong"]:                  # Nico, being sorry for him
        cam = move((540, 900, 1.12), (540, 880, 1.24), C["iknew"], C["wrong"], t)
        return cafe(t, bg="bar", cam=cam, items=[
            per("nico", 540, 850, 1.75, brow=.9, brow_up=.4, smile=-.25, look=-.6, tilt=-6, turn=-.2, hl=(-24, 250, .2, 30), hr=(24, 262, .2, -30)),
            lambda cv, tt: B.counter(cv, tt, 1440)])
    k = ramp(t, C["wrong"], C["wrong"] + .18)
    cam = shake(cam_lerp((540, 880, 1.3), (540, 850, 1.75), ease_out(k)), t, C["wrong"], 10)
    return cafe(t, bg="bar", cam=cam, blur_bg=6, items=[
        per("nico", 540, 850, 1.75, eyes_wide=1, brow_up=1, mouth=.45, hl=(-62, 40, .8, 10), hr=(62, 40, .8, -10)), lambda cv, tt: B.counter(cv, tt, 1440)])


def s_eight(u, t):
    """a quarter past eight: the clock, the door, the hat"""
    t0, t1, d = C["eight"], C["suit"], C["door"]
    cam = cam_path([(t0, (190, 600, 1.7)), (d, (200, 620, 1.62)), (d + .5, (430, 960, 1.08)), (t1, (440, 960, 1.14))], t)
    k = ease_out(ramp(t, d, d + .55))
    tip = bump(t, d + .6, d + .8, t1, t1 + 1)
    return cafe(t, cam=cam, far=dot_table(t, 900, 850, .92, elena=True, ex=670, look=-.8), items=[
        per("frank", lerp(-420, 400, k), 860 + 12 * math.sin(t * 9) * (1 - k), 1.6, legs=1 if k > .98 else 2, ring=1, hat=1, tip=.35 * tip, smile=.7, look=.5, turn=.2, hr=(108, lerp(400, -40, tip), .3, lerp(150, -20, tip)))],
        hud=[chip(lambda tt: "8:15 AM", size=72, y=250, a_fn=lambda tt: ramp(tt, at("Eight fifteen.") - .05, at("Eight fifteen.") + .12))])


def s_suit(u, t):
    """same suit, same table"""
    t0, t1 = C["suit"], C["order"]
    s = at("same table.")
    cam = cam_path([(t0, (420, 1060, 1.5)), (s - .1, (420, 1040, 1.45)), (s + .25, (540, 1030, 1.05)), (t1, (540, 1030, 1.1))], t)
    return cafe(t, cam=cam, far=dot_table(t), items=[
        sit("frank", 330, 830, 1.5, smile=.6, look=.2, tilt=2 * math.sin(t * 2), **REST), F(B.table, 420, 1290, 340)])


def s_order(u, t):
    """two coffees, please"""
    t0, t1 = C["order"], C["him"]
    cam = move((540, 900, 1.05), (540, 880, 1.16), t0, t1, t)
    n = ramp(t, t0, t0 + .25)
    return cafe(t, cam=cam, blur_bg=4, far=dot_table(t, 900, 900, .8, elena=False), items=[
        per("frank", 500, 860, 1.8, smile=.75, mouth=said(t, "Two coffees, please."), brow_up=.4, tilt=3 * math.sin(t * 3), hr=(130, lerp(300, 110, n), .7, 8), hl=(-80, 330, .2, 50), vsign=1),
        lambda cv, tt: B.counter(cv, tt, 1430)])


def s_him(u, t):
    """one for him, and one for nobody"""
    t0, t1 = C["him"], C["lost"]
    a, b = at("him. And"), at("nobody. I")
    q = ease_io(ramp(t, at("And one for") - .05, b))
    cam = cam_path([(t0, (380, 1060, 1.35)), (at("And one for") - .1, (390, 1060, 1.4)), (b, (830, 1130, 1.5)), (t1, (840, 1120, 1.62))], t)
    return cafe(t, cam=cam, blur_bg=4, items=[
        F(B.chair, 860, 1370, 1.45), sit("frank", 290, 830, 1.5, smile=.4, look=.9, lookv=.3, turn=.35, **REST), F(B.table, 560, 1290, 440),
        cup(lerp(480, 300, ease_out(ramp(t, t0, a))), 1300, 1.05), cup(lerp(560, 800, q), 1310, 1.05)])


def s_lost(u, t):
    """what Nico thinks"""
    t0, t1 = C["lost"], C["receipt"]
    cam = move((540, 900, 1.0), (540, 890, 1.08), t0, t1, t)
    k = ramp(t, at("he'd lost") - .1, at("he'd lost") + .25)
    return cafe(t, bg="bar", cam=cam, blur_bg=5, items=[
        lambda cv, tt: B.machine(cv, 860, 1420, 1.1, tt),
        per("nico", 390, 900, 1.7, brow=1, smile=-.5, look=.5, lookv=-.4, tilt=-5, hl=(-24, 250, .2, 30), hr=(24, 262, .2, -30)),
        lambda cv, tt: B.counter(cv, tt, 1430), lambda cv, tt: B.bubble_chair(cv, 760, 600, 1.15, k, tt)])


def s_receipt(u, t):
    """the second cup is free"""
    t0, t1 = C["receipt"], C["heart"]
    cam = move((540, 920, 1.05), (540, 900, 1.2), t0, t1, t)
    k = ease_out(ramp(t, t0 - .1, t0 + .45))
    return cafe(t, bg="bar", cam=cam, blur_bg=9, items=[lambda cv, tt: B.receipt(cv, 540, 600, 1.45, k, ramp(t, C["strike"], C["strike"] + .7))])


def s_heart(u, t):
    """and a little heart"""
    t0, t1, p = C["heart"], C["same"], C["pour"]
    k = ramp(t, p, p + .8)
    cam = move((540, 960, 1.0), (540, 940, 1.22), t0, t1, t)

    def jug(cv, tt):
        q = 1 - ramp(tt, p + .75, p + 1.05)
        if q <= 0:
            return
        x, y = 660 + 700 * (1 - q), 560 - 300 * (1 - q)
        cv.drawPath(SS.poly([(x - 22, y + 70), (x - 6, y + 70), (548, 900), (538, 900)]), SS.fill("#fff8ea", q))
        with SS.Xf(cv, x + 90, y - 60, rot=-52, s=1.25):
            cv.drawPath(SS.rrect(-120, -150, 240, 300, 60), SS.fill("#c8c4bc", shader=B.lin((-120, 0), (120, 0), ["#f8f6f2", "#b4aea4", "#ece8e2"])))
            cv.drawPath(SS.poly([(-120, 70), (-190, 140), (-90, 150)]), SS.fill("#d8d4cc"))
    return top(t, cam=cam, items=[lambda cv, tt: B.cup_top(cv, 540, 960, 300, hk=k, rot=28, swirl=t), jug])


def s_same(u, t):
    """wish me luck"""
    t0, t1, w = C["same"], C["luck"], at("Wish me luck.")
    cam = cam_path([(t0, (540, 920, 1.0)), (w - .1, (540, 900, 1.08)), (w + .2, (500, 870, 1.3)), (t1, (500, 865, 1.36))], t)
    wk = bump(t, end("Wish me luck.") - .15, end("Wish me luck."), t1 + 1, t1 + 2)
    return cafe(t, cam=cam, blur_bg=4, far=dot_table(t, 930, 900, .8, elena=False, look=-.7), items=[
        per("frank", 500, 860, 1.8, smile=.8, grin=.4 * wk, mouth=said(t, "Wish me luck."), brow_up=.5, tilt=5 * wk, wink=wk,
            hl=(-112, 250, .3, -20), hr=(112, 250, .3, 20), held=[cup_held("l", hrt=0, t=t), cup_held("r", t=t)]),
        lambda cv, tt: B.counter(cv, tt, 1470)])


def s_luck(u, t):
    """luck? with what?"""
    t0, t1 = C["luck"], C["rush"]
    cam = move((540, 900, 1.12), (540, 880, 1.24), t0, t1, t)
    return cafe(t, bg="bar", cam=cam, items=[
        per("nico", 540, 860, 1.8, brow=-.2, brow_up=.8, smile=-.1, mouth=said(t, "Luck? With what?"), tilt=8 * ease_io(ramp(t, t0, t0 + .5)), look=-.5,
            hl=(-150, 210, .9, -30), hr=(150, 210, .9, 30)), lambda cv, tt: B.counter(cv, tt, 1430)])


def s_rush(u, t):
    """the morning rush (and a yellow beret)"""
    t0, t1 = C["rush"], C["rest"]
    cam = move((540, 920, 1.0), (540, 900, 1.1), t0, t1, t)
    fr = [lambda cv, tt: [B.back(cv, lerp(1500 if i % 2 else -500, 90 + 235 * i, ease_out(ramp(tt, t0 + .1 * i, t0 + .1 * i + .4))), 1260 + 40 * (i % 2), 1.35, i, tt) for i in (0, 1, 3, 4)],
          lambda cv, tt: B.beret_back(cv, lerp(1400, 560, ease_out(ramp(tt, t0 + .1, t0 + .5))), 1280, 1.3, tt)]
    return cafe(t, bg="bar", cam=cam, tod="day", items=[
        lambda cv, tt: B.machine(cv, 170, 1200, .9, tt, on=1),
        per("nico", 560, 740, 1.4, eyes_wide=.3, look=.0, lookv=.4, smile=.75, blush=.8 * ramp(t, t0 + .5, t0 + .8), brow_up=.7, tilt=5 * math.sin(t * 8) * (1 - ramp(t, t0 + .5, t0 + .8)), hl=(-90, 250, .5, -10), hr=(100, 240, .5, 10)),
        lambda cv, tt: B.counter(cv, tt, 1200)] + fr)


def s_rest(u, t):
    """and he never sees the rest"""
    t0, t1 = C["rest"], C["clear"]
    k = ramp(t, t0 - .2, t1)
    cam = move((540, 960, 1.05), (540, 960, 1.15), t0, t1, t)
    return cafe(t, cam=cam, far=dot_table(t, 880, 800, .95, elena=False, look=-.9, smile=.9), items=[
        per("frank", lerp(180, 520, k), 760 + 8 * math.sin(t * 9), 1.25, legs=2, smile=.8, turn=.6, look=.9, hr=(120, 220, .3, 30), held=[cup_held("r", t=t)]),
        lambda cv, tt: [B.back(cv, lerp(-420 - 300 * i, 1250 - 215 * i, ease_io(ramp(tt, t0 - .35, t1 - .2))), 1010 + 50 * (i % 2), 1.55, i + 2, tt) for i in range(6)]])


def s_clear(u, t):
    """only one cup"""
    t0, t1 = C["clear"], C["other"]
    o = at("Only one cup.")
    cam = cam_path([(t0, (500, 960, 1.0)), (o - .1, (500, 980, 1.05)), (o + .25, (330, 1180, 1.65)), (t1, (330, 1180, 1.75))], t)
    return cafe(t, cam=cam, clock=(9, 5), items=[
        F(B.chair, 330, 1340, 1.35), per("nico", 740, 800, 1.5, legs=1, look=-.8, lookv=.6, turn=-.45, tilt=-6, brow_up=.6 * ramp(t, o, o + .2), smile=.1, hl=(-140, 300, .3, -120), hr=(90, 250, .4, 20),
                                              held=[dict(hand="r", off=64, fn=lambda cv, x, y, sc: B.tray(cv, x, y + 10, sc * .8))]),
        F(B.table, 420, 1290, 340), cup(420, 1300, 1.1, steam=0, full=0)])


def s_other(u, t):
    """the other one is on the next table"""
    t0, t1 = C["other"], C["lipstick"]
    cam = cam_path([(t0, (340, 1200, 1.45)), (at("on the next") - .1, (360, 1200, 1.45)), (at("table. With") + .15, (850, 1170, 1.6)), (t1, (850, 1170, 1.7))], t)
    return cafe(t, cam=cam, clock=(9, 5), blur_far=.6, far=[F(B.chair, 960, 1210, .95), F(B.chair, 720, 1210, .95), F(B.table, 850, 1180, 230), cup(850, 1192, .9, steam=0, full=0, lip=1)],
                items=[F(B.chair, 330, 1340, 1.35), F(B.table, 420, 1290, 340), cup(420, 1300, 1.1, steam=0, full=0)])


def s_lipstick(u, t):
    """with lipstick on it"""
    t0, t1, w = C["lipstick"], C["watched"], at("lipstick on it.")
    cam = shake(cam_path([(t0, (540, 1000, 1.0)), (w - .05, (540, 1000, 1.05)), (w + .2, (490, 1010, 1.45)), (t1, (485, 1010, 1.6))], t), t, w + .1, 8)
    return cafe(t, cam=cam, clock=(9, 5), blur_bg=10, items=[F(B.table, 540, 1300, 560), cup(540, 1320, 3.6, steam=0, full=0, lip=1)])


def s_watched(u, t):
    """the next morning, he watches"""
    t0, t1, w = C["watched"], C["tie"], at("I watched.")
    k = ease_out(ramp(t, w - .25, w + .1))
    cam = move((540, 960, 1.05), (540, 940, 1.2), t0, t1, t)
    return cafe(t, bg="bar", cam=cam, items=[
        per("nico", 540, lerp(1330, 1050, k), 1.8, eyes_wide=.5 * k, brow_up=.8, look=-.9 * math.sin((t - w) * 3) if t > w else 0, hl=(-120, 60 + 90, .6, 0), hr=(120, 150, .6, 0)),
        lambda cv, tt: B.counter(cv, tt, 1260), lambda cv, tt: B.machine(cv, 1000, 1262, 1.0, tt)],
        hud=[chip(lambda tt: "8:15 AM", size=60)])


def s_tie(u, t):
    """he fixes his tie"""
    t0, t1 = C["tie"], C["pick"]
    cam = move((540, 1000, 1.05), (540, 960, 1.2), t0, t1, t)
    w = math.sin((t - t0) * 14) * (1 - ramp(t, t1 - .35, t1 - .2))
    return cafe(t, cam=cam, blur_bg=6, items=[
        per("frank", 540, 860, 1.95, legs=1, smile=.5, brow_up=.5, lookv=-.2, tilt=2 * w, tie=w, hl=(-14 + 5 * w, 176, .15, 34), hr=(20 + 5 * w, 172, .15, -34), ring=0)])


def s_pick(u, t):
    """he picks up the second coffee"""
    t0, t1 = C["pick"], C["walk"]
    k = ease_io(ramp(t, at("up the second") - .1, at("coffee. And") + .1))
    cam = move((540, 1080, 1.15), (560, 960, 1.3), t0, t1, t)
    y = lerp(300, 178, k)
    return cafe(t, cam=cam, blur_bg=6, items=[
        per("frank", 480, 830, 1.7, legs=1, smile=.6, look=.6, lookv=lerp(.8, 0, k), hl=(-66, 268, .2, 62), hr=(120, y, .3, 24), held=[cup_held("r", s=.95, t=t)]),
        F(B.table, 480, 1410, 460), cup(270, 1420, 1.2)])


def s_walk(u, t):
    """he walks over to the old lady by the window"""
    t0, t1 = C["walk"], C["seat"]
    k = ramp(t, t0, t1 - .1)
    x = lerp(40, 300, k)
    cam = cam_path([(t0, (330, 960, 1.15)), (at("old lady by") - .1, (480, 960, 1.05)), (at("window. Excuse"), (570, 940, 1.08)), (t1, (570, 940, 1.12))], t)
    return cafe(t, cam=cam, far=[], items=[
        F(B.chair, 540, 1330, 1.1)] + [sit("dot", 830, 850, 1.3, smile=.5 + .4 * k, look=lerp(.6, -.8, ramp(t, at("window. Excuse") - .1, t1 - .1)), turn=lerp(.3, -.4, ramp(t, at("window. Excuse"), t1)), **REST),
        F(B.table, 760, 1270, 300), per("frank", x, 730 + 12 * math.sin(t * 9), 1.4, legs=2, smile=.6, turn=.6, look=.9, hr=(120, 200, .3, 26), held=[cup_held("r", s=.9, t=t)])])


def _ask(t, f, d, cam, cup_on=0, **kw):
    """the two of them at her table: he stands, she sits"""
    held = [] if cup_on else [cup_held("r", s=.9, t=t)]
    f = dict(dict(hr=(118, 210, .3, 24), held=held), **f)
    return cafe(t, cam=cam, blur_bg=4, items=[
        F(B.chair, 520, 1370, 1.2), sit("dot", 810, 900, 1.45, **dict(dict(turn=-.4, look=-.8, lookv=-.4), **dict(REST, **d))),
        per("frank", 270, 740, 1.55, **dict(dict(legs=1, turn=.4, look=.8, lookv=.3), **f)), F(B.table, 780, 1360, 330)] + ([cup(620, 1372, .95, hrt=1)] if cup_on else []), **kw)


def s_seat(u, t):
    """excuse me, is this seat taken?"""
    t0, t1 = C["seat"], C["depends"]
    cam = cam_path([(t0, (400, 900, 1.2)), (at("Is this seat") - .1, (400, 900, 1.24)), (at("seat taken? That") + .3, (520, 930, 1.05)), (t1, (520, 930, 1.08))], t)
    q = "Is this seat"
    return _ask(t, dict(smile=.65, brow_up=.7, blush=.5, mouth=max(said(t, "Excuse me."), said(t, "Is this seat taken?")), tilt=5 * ease_io(ramp(t, at(q), at(q) + .4))),
                dict(smile=.35, brow_up=.4), cam)


def s_depends(u, t):
    """that depends. who's asking?"""
    t0, t1, w = C["depends"], C["laughed"], at("Who's asking?")
    cam = cam_path([(t0, (740, 940, 1.35)), (w, (750, 920, 1.45)), (t1, (760, 900, 1.6))], t)
    return _ask(t, dict(smile=.5, brow_up=.6), dict(smile=.7, brow=-.2, brow_up=.9 * ramp(t, w - .1, w + .15), tilt=lerp(-3, 8, ease_io(ramp(t, w - .1, w + .4))),
                                                    mouth=max(said(t, "That depends."), said(t, "Who's asking?")), hl=(-34, 226, .2, 14), hr=(66, 268, .2, -62)), cam)


def s_laughed(u, t):
    """she laughs"""
    t0, t1 = C["laughed"], C["blushed"]
    cam = move((800, 940, 1.5), (800, 930, 1.6), t0, t1, t)
    b = 8 * abs(math.sin((t - t0) * 12))
    return _ask(t, dict(smile=.7), dict(grin=1, eyes_closed=1, smile=1, tilt=8, bounce=-b, blush=.5, hl=(-24, 150, .2, 26)), cam)


def s_blushed(u, t):
    """he blushes"""
    t0, t1 = C["blushed"], C["tray"]
    cam = move((290, 800, 1.6), (290, 780, 1.75), t0, t1, t)
    return _ask(t, dict(smile=.9, blush=1.6 * ramp(t, t0 + .1, t0 + .5), brow=.7, brow_up=.4, lookv=.6, look=.2, tilt=-7, hl=(-30, 130, .3, 40)), dict(smile=.8), cam)


def s_tray(u, t):
    """he nearly drops a tray"""
    t0, t1, w = C["tray"], C["sugar"], C["wobble"]
    e = math.exp(-max(0, t - w) * 1.6) if t > w else 0
    q = 17 * math.sin((t - w) * 15) * e
    cam = shake(move((540, 920, 1.05), (540, 900, 1.15), t0, t1, t), t, w, 14, .6)

    def load(cv, x, y, sc):
        with SS.Xf(cv, x, y - 6, rot=q):
            B.tray(cv, 0, 0, sc * .7)
            for i in range(4):
                h_ = 60 * abs(math.sin((t - w) * 9 + i)) * e
                B.cup(cv, (-84 + 56 * i) * sc, (-4 - h_) * sc, .35 * sc, steam=0, saucer=False)
    return cafe(t, bg="bar", cam=cam, items=[
        per("nico", 660, 860, 1.75, eyes_wide=1, brow_up=1, mouth=.4 + .1 * e, tilt=q * .4, look=-.8, blush=.4, hl=(-186 + q, 150, .9, 0), hr=(130, 200 + q, .9, 20), held=[dict(hand="l", off=70, fn=load)]),
        lambda cv, tt: B.counter(cv, tt, 1430)])


def _counter2(t, f, n, cam, **kw):
    """Frank at the counter, Nico leaning over it"""
    return cafe(t, cam=cam, blur_bg=4, far=dot_table(t, 560, 830, .72, elena=False, cup_on=True), items=[
        per("frank", 290, 860, 1.6, **dict(dict(turn=.35, look=.8), **f)), per("nico", 810, 850, 1.6, **dict(dict(turn=-.45, look=-.9), **n)),
        lambda cv, tt: B.counter(cv, tt, 1420), lambda cv, tt: sugar(cv, 540, 1428)], **kw)


def sugar(cv, x, y):
    cv.drawPath(SS.rrect(x - 62, y - 120, 124, 122, 26), SS.fill("#fdf8ee"))
    cv.drawPath(SS.rrect(x - 70, y - 142, 140, 30, 14), SS.fill("#c87a44"))
    B.text(cv, "sugar", x, y - 40, B.HAND, 46, "#5a3a22")


def s_sugar(u, t):
    """he comes back for sugar"""
    t0, t1, w = C["sugar"], C["marry"], at("I whispered.")
    cam = move((540, 940, 1.0), (560, 920, 1.12), t0, t1, t)
    k = ease_io(ramp(t, w - .1, w + .3))
    return _counter2(t, dict(smile=.6, look=lerp(.4, .8, k), lookv=.4 * (1 - k)), dict(tilt=-9 * k, brow_up=.6, smile=.2, look=-.9, hl=(lerp(-70, -78, k), lerp(300, 128, k), .5, lerp(60, 20, k)), hr=(60, 330, .2, -50)), cam)


def s_marry(u, t):
    """you should marry her!"""
    t0, t1 = C["marry"], C["did"]
    cam = move((700, 900, 1.3), (720, 890, 1.42), t0, t1, t)
    return _counter2(t, dict(smile=.5, brow_up=.5), dict(tilt=-6, brow_up=1, eyes_wide=.3, grin=.0, smile=.9, mouth=said(t, "You should marry her!", amt=.55), hl=(-120, 190, .8, -30), hr=(120, 230, .8, 30)), cam)


def s_did(u, t):
    """I did."""
    t0, t1, w = C["did"], C["years"], C["ring"]
    k = ease_out(ramp(t, at("did. Fifty-five") - .15, w + .1))
    cam = cam_path([(t0, (500, 900, 1.15)), (w, (520, 890, 1.25)), (t1, (540, 890, 1.42))], t)
    return cafe(t, cam=cam, blur_bg=7, far=dot_table(t, 900, 860, .8, elena=False, cup_on=True, look=-.9, smile=.9), items=[
        per("frank", 480, 860, 1.85, smile=.7 + .3 * k, mouth=said(t, "I did.", amt=.3), brow=.4, brow_up=.3, tilt=3, hr=(128, lerp(330, 104, k), .8, 6), hl=(-80, 340, .2, 50), ring=1),
        lambda cv, tt: B.counter(cv, tt, 1470),
        lambda cv, tt: B.shine(cv, 712, 930, .7 * bump(tt, w, w + .12, w + .5, w + .8), tt)])


def s_years(u, t):
    """fifty-five years ago: the photo that was on the wall all along"""
    t0, t1 = C["years"], C["what"]
    k = ease_io(ramp(t, t0, t0 + .9))
    cam = cam_lerp((250, 800, 1.5), (98, 742, 4.1), k)
    return cafe(t, cam=cam, blur_bg=.3)


def s_what(u, t):
    """what?!"""
    t0, t1 = C["what"], C["leave"]
    k = ease_out(ramp(t, t0, t0 + .15))
    cam = shake(cam_lerp((540, 900, 1.1), (540, 870, 1.6), k), t, t0, 14)
    return cafe(t, bg="bar", cam=cam, blur_bg=6, items=[
        per("nico", 540, 860, 1.75, eyes_wide=1, brow_up=1, mouth=.75, hl=(-78, 26, .9, 8), hr=(78, 26, .9, -8)), lambda cv, tt: B.counter(cv, tt, 1440)])


def s_leave(u, t):
    """they leave the house five minutes apart"""
    t0, t1, f = C["leave"], C["again"], at("five minutes apart.")
    k = ramp(t, t0, t1)
    cam = move((560, 960, 1.05), (520, 960, 1.12), t0, t1, t)
    fr = per("frank", lerp(1300, 760, ease_out(ramp(t, f - .2, f + .5))), 860 + 8 * math.sin(t * 9), 1.4, legs=2, hat=1, smile=.8, turn=-.5, look=-.8, wink=bump(t, t1 - .5, t1 - .4, t1 + 1, t1 + 2), hl=(-116, 180, .3, -10))
    return base(B.render_street, cam=cam, items=[
        fr, per("dot", lerp(560, 190, k), 900 + 8 * math.sin(t * 8), 1.4, legs=2, smile=.8, turn=-.4, look=-.4, mouth=said(t, "We leave the house five minutes apart."))],
        hud=[chip(lambda tt: "8:05 AM" if tt < f - .1 else "8:10 AM", size=70, y=560)])


def s_again(u, t):
    """and every morning, he asks me out again"""
    t0, t1 = C["again"], C["why"]
    cam = move((560, 960, 1.08), (580, 960, 1.2), t0, t1, t)
    return cafe(t, cam=cam, tod="gold", blur_bg=4, items=[
        sit("frank", 280, 850, 1.45, smile=.9, turn=.4, look=.9, blush=.6, **dict(REST, hr=(140, 280, .3, 90)), ring=1),
        sit("dot", 800, 880, 1.45, smile=.8, turn=-.1, look=lerp(0, -.9, ease_io(ramp(t, at("out again. But"), t1 - .1))), brow_up=.4, blush=.4, tilt=3 * math.sin(t * 2.4),
            mouth=said(t, "And every morning, he asks me out again."), **dict(REST, hl=(-140, 268, .3, -90)), ring=1),
        F(B.table, 540, 1300, 430), F(B.clasp, 540, 1262, 1.35), cup(290, 1330, .95), cup(800, 1330, .95, hrt=1, lip=1)])


def s_why(u, t):
    """but why?"""
    t0, t1 = C["why"], C["yes"]
    cam = move((540, 900, 1.25), (540, 880, 1.4), t0, t1, t)
    return cafe(t, bg="bar", cam=cam, blur_bg=6, items=[
        per("nico", 540, 860, 1.75, brow=.8, brow_up=.7, mouth=said(t, "But why?"), tilt=-6, look=-.4, hl=(-24, 250, .2, 30), hr=(24, 262, .2, -30)), lambda cv, tt: B.counter(cv, tt, 1440)])


def s_yes(u, t):
    """1971: her saying yes"""
    t0, t1, y = C["yes"], C["once"], at("yes was the")
    k = ramp(t, y - .05, y + .2)
    cam = cam_path([(t0, (540, 960, 1.05)), (y, (560, 940, 1.12)), (t1, (560, 910, 1.36))], t)
    return cafe(t, cam=cam, tod="1971", blur_bg=3, items=[
        sit("frank", 290, 850, 1.45, young=1, turn=.45, look=.9, smile=.3 + .7 * k, grin=.8 * k, brow_up=.9, brow=.5 * (1 - k), eyes_wide=.5 * k, blush=.9, tilt=4 * k, **REST),
        sit("dot", 800, 890, 1.45, young=1, turn=-.4, look=-.9, smile=.6 + .4 * k, tilt=-3 + 9 * k, blush=.8, brow_up=.4, bounce=-10 * abs(math.sin((t - y) * 9)) * bump(t, y, y + .05, y + .5, y + .7), **REST),
        F(B.table, 540, 1300, 430), cup(300, 1310, .95), cup(790, 1310, .95, hrt=1)],
        hud=[bubble("Yes!", 800, 610, y - .02, t1 + 1, size=96)])


def s_once(u, t):
    """why would I only do it once?"""
    t0, t1, w = C["once"], C["night"], at("once? I")
    cam = move((420, 900, 1.35), (560, 930, 1.15), t0, t1 - .3, t)
    k = ease_io(ramp(t, w - .3, w + .3))
    return cafe(t, cam=cam, tod="gold", blur_bg=5, items=[
        sit("frank", 280, 850, 1.45, smile=.8, turn=lerp(.1, .45, k), look=lerp(.1, .95, k), brow=.5, brow_up=.3, blush=.6, mouth=said(t, "Why would I only do it once?", amt=.3), **dict(REST, hr=(140, 280, .3, 90)), ring=1),
        sit("dot", 800, 880, 1.45, smile=.9, brow=.6, brow_up=.3, turn=-.4, look=-.9, blush=.8, tilt=-5, **dict(REST, hl=(-140, 268, .3, -90)), ring=1),
        F(B.table, 540, 1300, 430), F(B.clasp, 540, 1262, 1.35), cup(290, 1330, .95), cup(800, 1330, .95, hrt=1, lip=1)],
        hud=[lambda cv, tt: [B.heart(cv, 420 + 60 * i, 640 - 220 * ((tt * .6 + i * .27) % 1), .55, a=.85 * k * (1 - (tt * .6 + i * .27) % 1)) for i in range(4)]])


def s_night(u, t):
    """he thinks about it all night"""
    t0, t1 = C["night"], C["made"]
    cam = move((540, 960, 1.05), (540, 940, 1.18), t0, t1, t)
    k = ramp(t, at("about that all") - .1, at("about that all") + .3)

    def think(cv, tt):
        if k <= 0:
            return
        for i, (x, y, r) in enumerate(((560, 760, 14), (610, 710, 22))):
            cv.drawCircle(x, y, r * ease_out(ramp(k, .2 * i, .2 * i + .4)), SS.fill("#ffffff", .92))
        with SS.Xf(cv, 760, 560, s=1.15 * ease_out(k)):
            for dx, dy, r in ((-100, 10, 90), (-50, -60, 100), (40, -70, 105), (100, 0, 95), (50, 60, 95), (-50, 66, 95)):
                cv.drawCircle(dx, dy, r, SS.fill("#ffffff"))
            cv.drawPath(SS.spline([(-88, 14), (-92, -20), (-40, -62), (34, -60), (92, -18), (82, 16), (0, 28)], tension=.45), SS.fill("#f2bc3c"))
            cv.drawPath(SS.rrect(-5, -76, 10, 20, 4), SS.fill("#d89a24"))
            B.heart(cv, 0, 90, .5)
    return cafe(t, cam=cam, tod="night", clock=(2, 10), items=[
        sit("nico", 400, 930, 1.6, look=.5, lookv=-.6, tilt=-9, brow=.4, brow_up=.3, smile=.2, hl=(-70, 112, .2, 10), hr=(66, 268, .2, -62)), F(B.table, 480, 1420, 420), cup(660, 1430, 1.0), think])


def s_made(u, t):
    """two coffees"""
    t0, t1 = C["made"], C["luck2"]
    h = C["hearts2"]
    k = [ramp(t, x - .1, x + .45) for x in h]
    cam = cam_path([(t0, (540, 960, .92)), (h[0], (540, 960, .98)), (t1, (540, 960, 1.12))], t)
    return top(t, cam=cam, items=[lambda cv, tt: B.cup_top(cv, 330, 660, 205, hk=k[0], rot=28, swirl=t), lambda cv, tt: B.cup_top(cv, 730, 1170, 205, hk=k[1], rot=28, swirl=t)])


def s_luck2(u, t):
    """wish me luck (it's his turn)"""
    t0, t1, w = C["luck2"], C["seat2"], end("Wish me luck.", 1)
    cam = move((540, 940, 1.03), (540, 930, 1.12), t0, t1, t)
    k = ramp(t, w - .1, w + .1)
    return cafe(t, cam=cam, blur_bg=4, blur_far=1.0, far=[
        sit("frank", 180, 800, .95, smile=1, grin=.8 * k, turn=.3, look=.7, wink=k, **dict(REST, hr=(116, 110, .8, 8)), ring=1), sit("dot", 900, 820, .95, smile=1, grin=.8 * k, turn=-.3, look=-.7, **REST),
        F(B.table, 180, 1100, 190), F(B.table, 900, 1110, 190), cup(150, 1110, .55), cup(870, 1120, .55, lip=1)], items=[
        per("nico", 540, 860, 1.7, legs=1, smile=.5, brow=.7, brow_up=.7, mouth=said(t, "Wish me luck.", 1), blush=.6, tilt=3 * math.sin(t * 9),
            hl=(-112, 250, .3, -20), hr=(112, 250, .3, 20), held=[cup_held("l", t=t), cup_held("r", t=t)])])


def _ask2(t, n, e, cam, far=1.0, **kw):
    """the same picture, fifty-five years younger"""
    return cafe(t, cam=cam, blur_bg=4, blur_far=.8, far=[
        sit("frank", 420, 770, .66, turn=.3, look=.7, eyes_wide=.3, smile=.9, tilt=9, brow_up=.8, **REST), sit("dot", 620, 780, .66, turn=.2, look=.5, smile=.9, tilt=-7, brow_up=.8, **REST),
        F(B.table, 520, 990, 190), cup(450, 998, .4, steam=0), cup(590, 998, .4, steam=0, lip=1)] if far else [], items=[
        F(B.chair, 520, 1370, 1.2), sit("elena", 810, 900, 1.45, **dict(dict(turn=-.4, look=-.8, lookv=-.4), **dict(REST, **e))),
        per("nico", 270, 740, 1.55, **dict(dict(legs=1, turn=.4, look=.8, lookv=.3, hr=(118, 210, .3, 24), held=[cup_held("r", s=.9, t=t)]), **n)), F(B.table, 780, 1360, 330), F(B.sketchbook, 900, 1350, 1.05, -6)], **kw)


def s_seat2(u, t):
    """excuse me, is this seat taken? (Nico, this time)"""
    t0, t1, q = C["seat2"], C["depends2"], at("Is this seat", 1)
    cam = cam_path([(t0, (400, 900, 1.2)), (q - .1, (400, 900, 1.24)), (q + .7, (520, 930, 1.05)), (t1, (520, 930, 1.08))], t)
    return _ask2(t, dict(smile=.55, brow=.6, brow_up=.7, blush=1.1, mouth=max(said(t, "Excuse me.", 1), said(t, "Is this seat taken?", 1)), tilt=5 * ease_io(ramp(t, q, q + .4))),
                 dict(smile=.4, brow_up=.6), cam)


def s_depends2(u, t):
    """that depends. who's asking?"""
    t0, t1, w = C["depends2"], C["endcard"], at("Who's asking?", 1)
    cam = cam_path([(t0, (700, 930, 1.22)), (w, (710, 910, 1.3)), (t1, (720, 900, 1.42))], t)
    return _ask2(t, dict(smile=.8, brow_up=.8, blush=1.2, brow=.4), dict(smile=.8, blush=.6, brow_up=.9 * ramp(t, w - .1, w + .15), tilt=lerp(-3, 8, ease_io(ramp(t, w - .1, w + .4))),
                 mouth=max(said(t, "That depends.", 1), said(t, "Who's asking?", 1)), hl=(-34, 226, .2, 14)), cam)


def s_end(u, t):
    """the end card: two tables, four coffees"""
    t0 = C["endcard"]
    q = math.sin((t - t0) * 2.4)
    l1 = bump(t, t0 + 1.0, t0 + 1.1, t0 + 2.2, t0 + 2.4)
    cam = move((600, 1000, 1.2), (540, 960, 1.0), t0, t0 + 1.2, t)
    return cafe(t, cam=cam, tod="gold", blur_far=.4, far=[
        sit("frank", 270, 700, .92, smile=1, grin=.5, turn=.4, look=.9, tilt=4 + 2 * q, blush=.6, **dict(REST, hr=(120, 288, .3, 90)), ring=1), sit("dot", 620, 716, .92, smile=1, grin=.9 * l1, turn=-.4, look=-.9, tilt=-4 + 2 * q, blush=.5, **dict(REST, hl=(-120, 280, .3, -90)), ring=1),
        F(B.table, 445, 992, 290), F(B.clasp, 445, 968, .86), cup(300, 1006, .55), cup(600, 1000, .55, lip=1, hrt=1)], items=[
        sit("nico", 330, 1140, 1.1, smile=1, grin=.7, turn=.45, look=.9, blush=.9, tilt=5 - 2 * q, **REST), sit("elena", 800, 1150, 1.1, smile=1, grin=.8 * (1 - l1), turn=-.45, look=-.9, blush=.7, tilt=-6 + 2 * q, **REST),
        F(B.table, 565, 1480, 420), cup(400, 1490, .85, hrt=1), cup(730, 1490, .85, hrt=1)],
        hud=[lambda cv, tt: [B.heart(cv, 395 + 34 * i, 640 - 200 * ((tt * .5 + i * .27) % 1), .5, a=.8 * (1 - (tt * .5 + i * .27) % 1)) for i in range(4)]])


# ================================================================= the edit
def stamp(t0, t1, text, col=YELLOW, cy=330, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    names = ["eight", "suit", "order", "him", "lost", "receipt", "heart", "same", "luck", "rush", "rest", "clear", "other", "lipstick", "watched", "tie", "pick",
             "walk", "seat", "depends", "laughed", "blushed", "tray", "sugar", "marry", "did", "years", "what", "leave", "again", "why", "yes", "once", "night",
             "made", "luck2", "seat2", "depends2", "endcard"]
    fns = dict(globals(), s_endcard=s_end)
    shots = [S_(0.0, c["eight"], h_hook, h_hook.__doc__)]
    for k0, nxt in zip(names, names[1:] + ["duration"]):
        fn = fns["s_" + k0]
        shots.append(S_(c[k0], c[nxt], fn, fn.__doc__))
    hook = dict(t1=c["eight"] + 0.02, lines=[
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=76, spans=[("He ordered ", WHITE), ("2 COFFEES", YELLOW)], cx=W2, cy=190, stroke=11)),
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=98, spans=[("EVERY DAY", YELLOW)], cx=W2, cy=310, stroke=12)),
        dict(t=at("but always sat") - 0.05, item=dict(font=B.F_XBOLD, size=76, spans=[("but always sat ", WHITE), ("ALONE", PINK)], cx=W2, cy=440, stroke=11)),
    ])
    overlays = [
        stamp(at("Same suit,") - 0.03, at("same table.") - 0.05, "SAME SUIT", col=WHITE, size=140, emoji=("👔", 116)),
        stamp(at("same table.") - 0.03, c["order"], "SAME TABLE", col=WHITE, size=130, emoji=("🪑", 110)),
        stamp(at("coffees, please.") - 0.03, c["him"], "TWO COFFEES", col=YELLOW, size=120, emoji=("☕", 104)),
        stamp(at("nobody. I") - 0.03, c["lost"], "NOBODY", col=WHITE, size=160, emoji=("💔", 124)),
        stamp(at("lost his wife.") + 0.2, c["receipt"], "POOR GUY", col=WHITE, size=130, emoji=("😢", 110)),
        stamp(at("heart on it.") - 0.03, c["same"], "A LITTLE HEART", col=YELLOW, size=104, emoji=("🤍", 94)),
        stamp(at("luck. Luck?") - 0.03, c["luck"], "LUCK?", col=YELLOW, size=170, emoji=("😉", 130)),
        stamp(at("morning rush,") - 0.03, c["rest"], "RUSH HOUR", col=WHITE, size=130, emoji=("🏃", 110)),
        stamp(at("one cup.") - 0.03, c["other"], "ONLY ONE", col=WHITE, size=150, emoji=("🤔", 120)),
        stamp(at("next table. With") - 0.03, c["lipstick"], "NEXT TABLE", col=WHITE, size=124, emoji=("👉", 104)),
        stamp(at("lipstick on it.") + 0.08, c["watched"], "LIPSTICK?!", col=RED, size=140, emoji=("💋", 116)),
        stamp(at("watched. He") - 0.03, c["tie"], "SPY MODE", col=YELLOW, size=140, emoji=("🕵️", 116)),
        stamp(at("laughed. He") - 0.03, c["blushed"], "SHE LAUGHED", col=YELLOW, size=116, emoji=("😂", 100)),
        stamp(at("blushed. I") - 0.03, c["tray"], "HE BLUSHED", col=PINK, size=124, emoji=("😊", 104)),
        stamp(at("dropped a tray.") - 0.03, c["sugar"], "WHOA", col=WHITE, size=170, emoji=("😳", 130)),
        stamp(at("marry her!") - 0.03, c["did"], "MARRY HER!", col=YELLOW, size=126, emoji=("💍", 104)),
        stamp(end("I did.") + 0.02, c["years"], "I DID.", col=WHITE, size=170, emoji=("😌", 130)),
        stamp(at("years ago.") - 0.03, c["what"], "55 YEARS AGO", col=YELLOW, size=110, emoji=("❤️", 96)),
        stamp(at("What?! We") - 0.02, c["leave"], "WHAT?!", col=RED, size=180, emoji=("🤯", 136)),
        stamp(at("minutes apart.") - 0.03, c["again"], "5 MIN APART", col=YELLOW, size=116, emoji=("🤫", 100)),
        stamp(at("out again. But") - 0.03, c["why"], "EVERY MORNING", col=YELLOW, size=104, emoji=("🥹", 94)),
        stamp(at("yes was the") + 0.05, c["once"], "1971", col=YELLOW, size=170, emoji=("💛", 126)),
        stamp(at("once? I") - 0.03, c["night"], "ONLY ONCE?", col=YELLOW, size=130, emoji=("❤️", 108)),
        stamp(at("coffees. Wish") + 0.1, c["luck2"], "TWO COFFEES", col=YELLOW, size=120, emoji=("☕", 104)),
        stamp(at("luck. Excuse") - 0.03, c["seat2"], "MY TURN", col=YELLOW, size=150, emoji=("😅", 120)),
        stamp(at("asking? ", 1) - 0.03, c["endcard"], "WHO'S ASKING?", col=YELLOW, size=110, emoji=("😏", 96)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.6, item=dict(font=B.F_XBOLD, size=104, text="The Two Coffees", cx=W2, cy=215, stroke=9, fill=YELLOW)),
        dict(t=t0 + 0.8, item=dict(font=B.F_XBOLD, size=52, text="55 years. Still asking.", cx=W2, cy=330, stroke=6, fill=WHITE, emoji=("☕", 54))),
        dict(t=t0 + 1.5, item=dict(font=B.F_XBOLD, size=56, text="Who would YOU ask again?", cx=W2, cy=1810, stroke=7, fill=WHITE, emoji=("👇", 54))),
    ])
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=[(0.0, c["eight"])])


EDIT = build()
