"""The Matchmaker Dog: a one-off 2D animated short in the style of The Umbrella
Girl and the films after it (see README.md for the list).

Every frame is drawn in code (tools/toon_dogs.py, on top of the renderer, the
faces and the hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Penny)
  HOOK      A dog races across a garden, through a gate, to the same house again.
  EVERY DAY Five o'clock: Waffles vanishes.  Five past: she finds him next door,
            in the cute neighbor's yard.  By day nine there's coffee.
  THE CLUE  She fixes the fence, fills the holes.  He still gets out, and there's
            always a red ball by the gate.  They don't own a red ball.
  DAY 47    She hides in the bushes.  The neighbor's dog, Olive, brings the ball,
            barks twice, and Waffles runs after her.  A whisper: "Good girl."
  TWIST     "The first time was an accident.  The other forty-six... I trained her."
  TWIST 2   That gate has a lock.  She stopped using it on day three.
  THE END   No fence.  Olive brings the red ball.  There's a ring tied to it.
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
import toon_dogs as B  # noqa: E402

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
    house=at("to the same house...") - 0.05,
    count=at("it took me") - 0.04,
    waffles=at("This is Waffles.") - CUT,
    five=at("Every day, at") - CUT,
    nextdoor=at("And every day,") - CUT,
    cute=at("In the cute") - CUT,
    yours=at("I think this") - CUT,
    day1=at("Day one,") - CUT,
    day2=at("Day two,") - CUT,
    day9=at("By day nine,") - CUT,
    fix=at("I fixed the") - CUT,
    holes=at("I filled in") - CUT,
    still=at("Waffles still got") - CUT,
    ball=at("And every time,") - CUT,
    notours=at("We don't own") - CUT,
    bush=at("So on day") - CUT,
    olive=at("Five o'clock. The") - CUT,
    drop=at("She dropped a") - CUT,
    bark=at("She barked twice.") - CUT,
    run=at("And Waffles ran") - CUT,
    whisper=at("Then I heard") - CUT,
    good=at("Good girl, Olive.") - CUT,
    stood=at("I stood up.") - CUT,
    explain=at("I can explain.") - CUT,
    accident=at("The first time") - CUT,
    trained=at("The other forty-six...") - CUT,
    what=at("To do what?") - CUT,
    plan=at("To invite him") - CUT,
    angry=at("I should have") - CUT,
    lock=at("That gate has") - CUT,
    react=end("on day three.") + 0.08,
    nofence=at("There's no fence") - CUT,
    brings=at("Olive brought me") - CUT,
    ring=at("There was a ring") - CUT,
    good2=at("Good girl, Olive.", 1) - CUT,
)
C["endcard"] = end("Good girl, Olive.", 1) + 0.42
DURATION = round(C["endcard"] + 4.3, 2)
C["duration"] = DURATION
# moments the music and the mix listen for
C["vanish"] = at("he vanished.") + 0.32
C["count_end"] = at("days to find")
C["nails"] = [at("I fixed the") + 0.1 + 0.36 * i for i in range(4)]
C["pats"] = [at("I filled in") + 0.12 + 0.44 * i for i in range(3)]
C["land"] = end("She dropped a red ball.") + 0.02
C["barks"] = [end("barked twice.") + 0.06, end("barked twice.") + 0.36]
C["rise"] = at("stood up.") + 0.05
C["steps"] = [at("To invite him") - 0.02, at("invite him over."), at("him over. So"), at("So you'd have"), at("come and get")]
C["sink"] = at("fence anymore. But") - 0.02
C["shine"] = at("ring tied to") + 0.02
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





def D(fn, x, y, s, **k):
    """a dog, or anything drawn as fn(cv, x, y, s, st)"""
    return lambda cv, t: fn(cv, x, y, s, dict(k, t=t))


def per(who, x, y, s, **k):
    return lambda cv, t: B.person(cv, x, y, s, dict(k, who=who, t=t))


def yard(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    return base(B.render_yard, hud=hud, **kw)


def close(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    return base(B.render_close, hud=hud, **kw)


def day_chip(txt, t0, t1, size=56):
    return chip(lambda tt: txt, a_fn=lambda tt: bump(tt, t0, t0 + 0.15, t1 - 0.1, t1 + 0.05), size=size)


# ================================================================= the shots
def h_hook(u, t):
    """the hook: Waffles, at full speed; the same house; forty-seven days"""
    if t < C["house"]:                  # across the garden, with Penny behind him
        x = 420 + 330 * t
        cam = WD.Camera(x + 60, 1010, 1.12)
        run = 14 * math.sin(t * 13)
        return yard(t, cam=cam, gate=1.0, latch=1, front=[
            per("penny", x - 340, 1000 + run, 1.62, bot=1000, blink=0, turn=.5, look=.8, brow_up=.9, mouth=.42, sway=.8 * math.sin(t * 6.5), tilt=5,
                hl=(-150, 190 + run, .8, -30), hr=(200, 60 - run, .9, 34)),
            lambda cv, tt: B.dust(cv, x + 60, 1620, 1.9, tt),
            D(B.dog, x + 130, 1630, 1.9, who="waffles", gait=2, pant=1, hz=2.6)])
    if t < C["count"]:                  # through the gate, to the same house
        k = ramp(t, C["house"], C["count"])
        cam = cam_lerp((640, 1000, 1.15), (690, 900, 1.5), ease_io(k))
        return yard(t, cam=cam, gate=1.0, latch=1, light=k,
                    far=[D(B.dog_back, 705, lerp(1500, 1230, k), lerp(1.75, .95, k), who="waffles", hz=2.8)])
    k = ramp(t, C["count"], C["count_end"])
    n = max(1, int(round(47 * ease_io(k))))
    tod = ("day", "gold", "grey", "day", "dusk")[n % 5] if k < 1 else "gold"
    cam = cam_lerp((540, 980, 1.05), (560, 1010, 1.34), ease_io(ramp(t, C["count"], C["waffles"])))
    return yard(t, cam=cam, tod=tod, gate=0.0, fence=False, hud=[chip(lambda tt: "DAY %d" % n, size=84, y=640)], front=[
        D(B.dog_front, 330, 1610, 1.5, who="waffles", pant=1, tilt=5 * math.sin(n * 1.3), look=.4),
        D(B.dog_front, 760, 1590, 1.5, who="olive", tilt=-5 * math.sin(n * 1.1), look=-.4, ball=True)])


def s_waffles(u, t):
    """this is Waffles"""
    t0, t1 = C["waffles"], C["five"]
    cam = move((540, 1000, 1.0), (540, 980, 1.14), t0, t1, t)
    return close(t, cam=cam, items=[D(B.dog_front, 540, 1760, 2.6, who="waffles", pant=1, tilt=9 * math.sin((t - t0) * 3.4), wag=1.0)])


def s_five(u, t):
    """every day at five: his ear goes up, and he's gone"""
    t0, t1, v = C["five"], C["nextdoor"], C["vanish"]
    f = at("five o'clock, he")
    cam = move((560, 1020, 1.05), (560, 1050, 1.16), t0, t1, t)
    if t > v:
        cam = shake(cam, t, v, 14, 0.4)
    fr = [lambda cv, tt: B.puff(cv, 420, 1590, 1.5, ramp(tt, v, v + 0.7), 3)]
    if t < v:
        fr = [D(B.dog_front, 420, 1680, 1.75, who="waffles", pant=1 if t < f else 0, perk=2.5 * ramp(t, f, f + 0.12), brow=ramp(t, f, f + 0.1),
                look=ramp(t, f, f + 0.2) * 1.3, tilt=-8 * ramp(t, f + 0.2, f + 0.5))]
    elif t < v + 0.6:
        fr = [lambda cv, tt: B.dust(cv, 420 + 2100 * (tt - v), 1640, 1.6, tt),
              D(B.dog, 470 + 2100 * (t - v), 1650, 1.6, who="waffles", gait=2, hz=3.2, pant=1)] + fr
    return yard(t, cam=cam, tod="gold", gate=1.0 * ramp(t, v, v + 0.15), latch=1, front=fr,
                hud=[chip(lambda tt: "4:59 PM" if tt < f else "5:00 PM", size=60)])


def s_nextdoor(u, t):
    """and there he is, next door, with Olive and a red ball"""
    t0, t1 = C["nextdoor"], C["cute"]
    k = ease_io(ramp(t, at("I found him") - 0.1, at("next door.") + 0.1))
    cam = cam_lerp((430, 1010, 1.05), (800, 1040, 1.5), k)
    return yard(t, cam=cam, tod="gold", gate=1.0, latch=1,
                far=[D(B.dog_front, 640, 1365, .8, who="waffles", pant=1, look=.4, wag=1.2, tilt=4 * math.sin(t * 3)),
                     D(B.dog_front, 782, 1350, .8, who="olive", look=-.5, wag=1.4, ball=True, tilt=-4)],
                front=[per("penny", lerp(210, -60, k), 1010, 1.75, bot=900, turn=.8, look=1, brow_up=.6, mouth=.0, smile=-.2, tilt=4,
                           hl=(-120, 420, .3, 170), hr=(120, 400, .3, -170))])


def s_cute(u, t):
    """the cute neighbor"""
    t0, t1 = C["cute"], C["yours"]
    cam = move((560, 900, 1.2), (560, 850, 1.5), t0, t1, t)

    def shine(cv, tt):
        for i in range(9):
            a = i * .7 + tt * .5
            r = 330 + 60 * math.sin(tt * 2 + i)
            x, y = 560 + r * math.cos(a), 800 + r * .95 * math.sin(a)
            if i % 2:
                B.heart(cv, x, y, .55 + .15 * math.sin(tt * 5 + i), a=.85)
            else:
                with SS.Xf(cv, x, y, rot=tt * 40, s=.9 + .4 * math.sin(tt * 6 + i)):
                    cv.drawPath(SS.poly([(0, -26), (6, -6), (26, 0), (6, 6), (0, 26), (-6, 6), (-26, 0), (-6, -6)]), SS.fill("#fff4b0"))
    return yard(t, cam=cam, tod="gold", gate=0.0, latch=1, blur_bg=6, far=[
        shine, per("jonah", 560, 830, 1.55, outfit="olive", smile=1, grin=.75 * ramp(t, t0 + .25, t0 + .5), turn=lerp(-.5, .1, ease_io(ramp(t, t0, t0 + .7))),
                   tilt=5, hl=(-110, 300, .3, 40), hr=(96, 60, .5, 6))])


def s_yours(u, t):
    """he hands him back over the fence"""
    t0, t1 = C["yours"], C["day1"]
    cam = move((560, 960, 1.22), (560, 930, 1.36), t0, t1, t)
    return yard(t, cam=cam, tod="gold", gate=0.0, latch=0, blur_bg=4, far=[
        per("jonah", 560, 690, 1.5, outfit="olive", smile=.8, mouth=said(t, "I think this one's yours."), look=.0, lookv=.1,
            brow_up=.4, hl=(-108, 215, .5, 30), hr=(108, 215, .5, -30)),
        D(B.dog_front, 560, 1405, 1.35, who="waffles", pant=1, tilt=5 * math.sin(t * 3), look=.2, wag=1.2)])


def _pair(t, p, j, tod="day", cam=None, hud=None, extra=(), latch=0, gate=0.0, pdog=True):
    """over the fence: Penny on this side, Jonah on his"""
    fr = [per("penny", 262, 960, 1.72, bot=900, **dict(dict(turn=.62, look=.8), **p))]
    if pdog:
        fr.append(D(B.dog_front, 660, 1775, 1.0, who="waffles", pant=1, tilt=4 * math.sin(t * 3), look=.4))
    return yard(t, cam=cam, tod=tod, gate=gate, latch=latch, hud=hud, far=[per("jonah", 806, 830, 1.38, **dict(dict(turn=-.5, look=-.8), **j))] + list(extra), front=fr)


def s_day1(u, t):
    """day one: sorry"""
    t0, t1 = C["day1"], C["day2"]
    s = at("sorry. Day")
    return _pair(t, dict(outfit="overalls", brow=.8, brow_up=.6, smile=-.1, blush=.6, mouth=.36 * bump(t, s, s + .05, s + .3, s + .4), tilt=6 * ramp(t, s, s + .2),
                         hl=(-28, 250, .5, 28), hr=(28, 250, .5, -28)),
                 dict(outfit="olive", smile=.7, hr=(110, 200, .8, 20 + 12 * math.sin(t * 8))),
                 cam=move((540, 960, 1.0), (540, 950, 1.07), t0, t1, t), hud=[day_chip("DAY 1", t0, t1, 70)])


def s_day2(u, t):
    """day two: sorry, again"""
    t0, t1 = C["day2"], C["day9"]
    s = at("sorry again.")
    return _pair(t, dict(outfit="lilac", brow=.9, brow_up=.8, smile=.1, blush=.9, mouth=.36 * bump(t, s, s + .05, s + .5, s + .6), tilt=8 * ramp(t, s, s + .2),
                         hl=(-40, 210, .5, 10), hr=(40, 210, .5, -10)),
                 dict(outfit="check", pouch=1, smile=1, grin=.6, hr=(96, 210, .3, 8),
                      held=[dict(hand="r", off=78, fn=lambda cv, x, y, sc: B.mug(cv, x, y, sc * 1.1, t))]),
                 tod="gold", cam=move((540, 960, 1.0), (540, 950, 1.07), t0, t1, t), hud=[day_chip("DAY 2", t0, t1, 70)])


def s_day9(u, t):
    """day nine: two mugs, and the lock is hanging open"""
    t0, t1 = C["day9"], C["fix"]
    g = ease_io(ramp(t, at("had a coffee"), at("waiting for me.")))
    return _pair(t, dict(outfit="mustard", smile=.95, grin=.6 * ramp(t, at("coffee waiting"), at("coffee waiting") + .3), blush=.8, brow_up=.5,
                         hl=(-90, 400, .3, 160), hr=(lerp(120, 150, g), lerp(330, 120, g), .7, 30)),
                 dict(outfit="blue", pouch=1, smile=1, grin=.5, hr=(76, 155, .3, 6), hl=(lerp(-90, -170, g), lerp(190, 128, g), .3, -14),
                      held=[dict(hand="r", off=78, fn=lambda cv, x, y, sc: B.mug(cv, x, y, sc * 1.1, t, "#ffd65a")),
                            dict(hand="l", off=78, fn=lambda cv, x, y, sc: B.mug(cv, x, y, sc * 1.25, t))]),
                 tod="gold", latch=1, cam=move((540, 960, 1.0), (570, 940, 1.14), t0, t1, t), hud=[day_chip("DAY 9", t0, t1, 70)])


def s_fix(u, t):
    """she fixes the fence"""
    t0, t1 = C["fix"], C["holes"]
    hit = max(bump(t, x - .16, x - .02, x, x + .1) for x in C["nails"])
    cam = move((500, 1020, 1.12), (480, 1010, 1.2), t0, t1, t)
    for x in C["nails"]:
        cam = shake(cam, t, x, 9, .15)
    return yard(t, cam=cam, gate=0.0, latch=1, front=[
        per("penny", 330, 960, 1.7, bot=900, outfit="overalls", turn=.45, look=.7, lookv=.3, brow=-.3, smile=.0, tilt=5,
            hl=(-70, 330, .3, 40), hr=(176, lerp(96, 226, hit), .1, lerp(-14, 50, hit)),
            held=[dict(hand="r", off=6, fn=lambda cv, x, y, sc: B.hammer(cv, x, y, sc, lerp(-30, 48, hit)))]),
        lambda cv, tt: [note_star(cv, 775, 1180, tt, x) for x in C["nails"]]])


def note_star(cv, x, y, t, t0):
    k = ramp(t, t0, t0 + .2)
    if 0 < k < 1:
        for i in range(8):
            a = i * math.pi / 4
            cv.drawLine(x + 30 * math.cos(a), y + 30 * math.sin(a), x + (40 + 80 * k) * math.cos(a), y + (40 + 80 * k) * math.sin(a),
                        SS.stroke("#ffe07a", 11 * (1 - k)))


def s_holes(u, t):
    """she fills in the holes"""
    t0, t1 = C["holes"], C["still"]
    k = ramp(t, t0, C["pats"][-1])
    pat = max(bump(t, x - .16, x - .02, x, x + .12) for x in C["pats"])

    def dig(cv, tt):
        fl, el, st_ = SS.fill, SS.ellipse, SS.stroke
        cv.drawPath(el(540, 1420, 330, 88), fl("#5a3a22"))
        cv.drawPath(el(540, 1436, 290, 66), fl("#3a2414"))
        cv.drawPath(el(540, 1440 - 74 * k, 290, 40 + 56 * k), fl("#7a5232"))
        for i in range(26):
            cv.drawCircle(300 + 480 * SS.hash01(i, 3), 1440 - 74 * k - 30 * SS.hash01(i, 4) * k, 9 + 9 * SS.hash01(i, 5), fl("#94683f"))
        with SS.Xf(cv, 640, 1330 - 74 * k - 170 * (1 - pat), rot=16):
            cv.drawLine(0, -900, 0, -120, st_("#b8793e", 34))
            cv.drawPath(SS.rrect(-92, -140, 184, 190, 36), fl("#8a94a4", shader=SS.lin((-92, 0), (92, 0), ["#b8c0cc", "#8a94a4", "#66707f"])))
    cam = shake(move((540, 1050, 1.0), (540, 1070, 1.1), t0, t1, t), t, C["pats"][-1], 10, .2)
    return close(t, cam=cam, items=[dig])


def s_still(u, t):
    """and there he goes again, behind her back; the gate isn't even shut"""
    t0, t1 = C["still"], C["ball"]
    g = at("got out.")
    k = ramp(t, t0 + .1, t1 - .15)
    cam = move((520, 1000, 1.04), (560, 990, 1.14), t0, t1, t)
    return yard(t, cam=cam, gate=1.0, latch=1,
                front=[D(B.dog_back, lerp(660, 705, k), lerp(1640, 1190, k), lerp(1.7, .72, k), who="waffles", hz=3)] if t > t0 + .1 and k < .55 else [],
                far=[D(B.dog_back, lerp(660, 705, k), lerp(1640, 1190, k), lerp(1.7, .72, k), who="waffles", hz=3)] if k >= .55 else [],
                fg=[per("penny", 270, 960, 1.72, bot=900, outfit="overalls", turn=lerp(-.3, .7, ramp(t, g - .1, g + .2)), look=lerp(-.4, 1, ramp(t, g - .25, g)),
                        smile=lerp(.95, -.5, ramp(t, g - .1, g + .1)), brow_up=.9 * ramp(t, g - .1, g + .1), eyes_wide=.8 * ramp(t, g - .1, g + .1),
                        hl=(-64, 300, .1, 60), hr=(64, 300, .1, -60), tilt=5 * ramp(t, g, g + .2))])


def s_ball(u, t):
    """every time: a red ball by the gate"""
    t0, t1 = C["ball"], C["notours"]
    a, b = at("time, there"), at("there was a")
    tod, x, r = ("day", 380, 14) if t < a - .05 else ("grey", 660, 80) if t < b - .05 else ("gold", 560, 40)
    s0 = t0 if t < a - .05 else a - .05 if t < b - .05 else b - .05
    kb = at("red ball by")
    cam = cam_path([(s0, (540, 1080, 1.05)), (kb, (560, 1160, 1.18)), (t1, (560, 1250, 1.65))], t) if s0 >= b - .06 else move((540, 1080, 1.05), (540, 1090, 1.12), s0, s0 + 1, t)
    dr = 1 - ease_out(ramp(t, s0, s0 + .22))
    return close(t, cam=cam, tod=tod, items=[lambda cv, tt: B.ball(cv, x - 260 * dr, 1420, 128, rot=r - 200 * dr)])


def s_notours(u, t):
    """we don't own a red ball"""
    t0, t1 = C["notours"], C["bush"]
    cam = move((520, 1000, 1.02), (500, 960, 1.14), t0, t1, t)
    k = ramp(t, at("own a red"), at("own a red") + .3)
    return yard(t, cam=cam, gate=.4, latch=1, front=[
        per("penny", 380, 930, 1.85, bot=900, outfit="lilac", turn=.3, look=.7, lookv=.15, brow=-.35, brow_up=.5, smile=-.35, tilt=7 * k,
            hl=(-80, 330, .2, 60), hr=(118, 176, .8, 4), held=[dict(hand="r", off=128, fn=lambda cv, x, y, sc: B.ball(cv, x, y, 74, rot=30 * math.sin(t * 2)))]),
        D(B.dog_front, 850, 1790, 1.35, who="waffles", look=lerp(-.8, 1.4, k), lookv=-.6 * k, brow=1, wag=.2, tilt=-4)])


def _bush(t, x=540, y=1130, s=2.0, sk=0.0, **kw):
    """Penny in the bushes"""
    d = dict(who="penny", t=t, leaves=1, outfit="overalls")
    d.update(kw)
    return lambda cv, tt: (B.bush(cv, 540, 1950, 1.5, tt, front=False), B.person(cv, x, y, s, d), B.bush(cv, 540, 2080, 1.45, tt, shake=sk))


def s_bush(u, t):
    """day forty-seven: the bushes"""
    t0, t1 = C["bush"], C["olive"]
    h = at("hid in the")
    up = ease_out(ramp(t, h - .1, h + .35))
    pk = 1 - ease_out(ramp(t, h + .1, h + .4))
    cam = move((540, 1080, 1.0), (540, 1060, 1.1), t0, t1, t)
    lk = math.sin((t - h) * 3.4)
    return yard(t, cam=cam, gate=1.0, latch=1, tod="gold", hud=[day_chip("DAY 47", t0, t1, 70)],
                fg=[_bush(t, y=lerp(1900, 1190, up), sk=max(1 - ramp(t, t0, t0 + .5), pk * up), eyes_wide=.9, look=lk, turn=.35 * lk, smile=-.2, brow_up=.5)])


def s_olive(u, t):
    """five o'clock.  Olive, with a red ball, walks up to the gate"""
    t0, t1 = C["olive"], C["drop"]
    a, b = at("The neighbor's dog,") - .1, at("my gate. She") + .25
    k = ramp(t, a, b)
    x = lerp(1400, 735, k)
    f = ease_io(ramp(t, t0 + .5, a + .5))
    cam = cam_lerp((620, 940, 1.02), (790, 1120, 1.55), f)
    return yard(t, cam=cam, gate=1.0, latch=1, tod="gold", hud=[chip(lambda tt: "5:00 PM", size=60)], fence=True,
                far=[D(B.dog, x, 1318, 1.3, who="olive", dir=-1, gait=1 if 0 < k < 1 else 0, ball=True, hz=1.9, head=-4)] if t > a else [],
                fg=[lambda cv, tt: [B.leaf(cv, 60 + 140 * i, 1890 + 40 * math.sin(i * 2.1), 9, 40 * math.sin(i * 1.7), ("#4f9244", "#3f7a38")[i % 2]) for i in range(8)]],
                fg_blur=8)


def s_drop(u, t):
    """she drops it, exactly there"""
    t0, t1, l_ = C["drop"], C["bark"], C["land"]
    r = l_ - .3
    y = 1050 + (1440 - 1050) * ease_in(ramp(t, r, l_)) if t < l_ else 1440 - 90 * abs(math.sin(math.pi * ramp(t, l_, l_ + .3))) * (t < l_ + .3)
    cam = shake(move((560, 1080, 1.0), (540, 1130, 1.14), t0, t1, t), t, l_, 9, .2)
    return close(t, cam=cam, tod="gold", items=[
        D(B.dog, 800, 1500, 3.0, who="olive", dir=-1, head=lerp(16, 4, ramp(t, l_, l_ + .3)), ball=t < r, bark=.35 * bump(t, r - .1, r, r + .2, r + .4), wag=1),
        lambda cv, tt: B.ball(cv, 330, y, 76, rot=-30 + 60 * (tt - r)) if t >= r else None])


def s_bark(u, t):
    """two barks"""
    t0, t1 = C["bark"], C["run"]
    b1, b2 = C["barks"]
    bk = max(bump(t, x - .03, x + .03, x + .12, x + .2) for x in (b1, b2))
    cam = move((560, 960, 1.05), (560, 940, 1.14), t0, t1, t)
    for x in (b1, b2):
        cam = shake(cam, t, x, 16, .2)
    return close(t, cam=cam, tod="gold", items=[
        D(B.dog_front, 560, 1650 - 40 * bk, 2.5, who="olive", bark=bk, brow=.8, tilt=-6 + 12 * (t > b1 + .2), wag=1.2),
        lambda cv, tt: B.ball(cv, 210, 1560, 80, rot=24)],
        hud=[lambda cv, tt: (B.woof(cv, 300, 470, .9, ramp(tt, b1, b1 + .18), -9), B.woof(cv, 745, 330, .98, ramp(tt, b2, b2 + .18), 8))])


def s_run(u, t):
    """and Waffles is off"""
    t0, t1 = C["run"], C["whisper"]
    x = 300 + 640 * (t - t0)
    cam = WD.Camera(x + 270, 1040, 1.02)
    return yard(t, cam=cam, gate=1.0, latch=1, tod="gold", front=[
        lambda cv, tt: B.dust(cv, x + 400, 1540, 1.2, tt), D(B.dog, x + 600, 1550, 1.2, who="olive", gait=2, pant=1, hz=2.5),
        lambda cv, tt: B.dust(cv, x - 40, 1690, 1.8, tt), D(B.dog, x - 20, 1700, 1.5, who="waffles", gait=2, pant=1, hz=2.9)])


def s_whisper(u, t):
    """a whisper"""
    t0, t1 = C["whisper"], C["good"]
    cam = move((560, 1100, 1.2), (570, 1080, 1.36), t0, t1, t)
    k = ramp(t, t0 + .15, t0 + .45)
    return yard(t, cam=cam, gate=.8, latch=1, tod="gold", fg=[_bush(t, y=1190, eyes_wide=.7, look=k, turn=.7 * k, smile=-.1, brow_up=.8, tilt=8 * k,
                                                                    sk=.3 * bump(t, t0, t0 + .1, t0 + .2, t0 + .4))],
                hud=[lambda cv, tt: B.text(cv, "psst...", 800, 720, B.HAND, 120, "#ffffff", a=ramp(tt, at("a whisper."), at("a whisper.") + .2), outline="#2a2a34", ow=14)])


def _his_side(t, j, o, far=(), cam=None, hud=None, **kw):
    """in his garden; behind the fence, her bush"""
    return yard(t, cam=cam, side="hers", tod="gold", gate=.8, latch=None, hud=hud, blur_far=0.0,
                far=list(far) + [lambda cv, tt: B.bush(cv, 330, 1420, .62, tt, shake=kw.get("sk", 0.0))],
                front=[per("jonah", 690, 1010, 1.7, bot=900, **dict(dict(outfit="grey", pouch=1), **j)), D(B.dog_front, 300, 1830, 1.5, **dict(dict(who="olive"), **o))])


def _eyes(t, y=1190, **k):
    d = dict(who="penny", t=t, leaves=1, outfit="overalls", eyes_wide=1, look=.6, bot=600)
    d.update(k)
    return lambda cv, tt: B.person(cv, 330, y, .92, d)


def s_good(u, t):
    """behind the fence: "Good girl, Olive."  Somebody's bush is listening"""
    t0, t1 = C["good"], C["stood"]
    g = ease_io(ramp(t, at("girl, Olive. I"), at("girl, Olive. I") + .35))
    cam = move((520, 1060, 1.08), (500, 1080, 1.2), t0, t1, t)
    return _his_side(t, dict(turn=-.5, look=-.8, lookv=.8, smile=.9, mouth=said(t, "Good girl, Olive.", amt=.3), tilt=-6, grin=.7 * ramp(t, end("Good girl, Olive."), end("Good girl, Olive.") + .2),
                             hl=(lerp(-90, -170, g), lerp(300, 330, g), .3, lerp(-20, -70, g)), 
                             held=[dict(hand="l", off=100, fn=lambda cv, x, y, sc: B.bone(cv, x, y, sc * .55, 30))]),
                     dict(look=.9, lookv=-.7, happy=ramp(t, end("Good girl, Olive."), end("Good girl, Olive.") + .05), tilt=9, wag=1.6), far=[_eyes(t, 1020)], cam=cam)


def s_stood(u, t):
    """she stands up"""
    t0, t1, r = C["stood"], C["explain"], C["rise"]
    k = ease_out(ramp(t, r - .1, r + .3))
    cam = shake(cam_lerp((480, 1040, 1.16), (460, 960, 1.26), k), t, r, 8, .3)
    fz = ramp(t, r + .15, r + .3)
    return _his_side(t, dict(turn=lerp(-.5, 0, fz), look=lerp(-.8, 0, fz), lookv=lerp(.8, 0, fz), smile=lerp(.9, -.4, fz), eyes_wide=fz, brow_up=fz,
                             hl=(-150, 300, .3, -60)),
                     dict(look=.4, lookv=.0, brow=fz, tilt=0, perk=2 * fz, wag=.6 * (1 - fz)), sk=1 - ramp(t, r, r + .5),
                     far=[_eyes(t, lerp(1020, 850, k), eyes_wide=.3, brow=-.8, smile=-.7, look=.7, turn=.5, hl=(-70, 270, .1, 60), hr=(70, 270, .1, -60))], cam=cam)


def s_explain(u, t):
    """I can explain"""
    t0, t1 = C["explain"], C["accident"]
    cam = move((680, 980, 1.35), (680, 960, 1.52), t0, t1, t)
    return _his_side(t, dict(turn=-.1, eyes_wide=.8, brow_up=1, brow=.6, smile=.3, mouth=said(t, "I can explain."), blush=.7, tilt=4 * math.sin(t * 5),
                             hl=(-140, 200, .9, -12), hr=(140, 200, .9, 12), bounce=3 * math.sin(t * 40) * (t < t0 + .3)),
                     dict(look=1.2, lookv=-.3, brow=1, tilt=-6), cam=cam)


def s_accident(u, t):
    """day one, really an accident: two dogs, one ball"""
    t0, t1 = C["accident"], C["trained"]
    cam = move((540, 1080, 1.08), (540, 1100, 1.2), t0, t1, t)
    b = abs(math.sin((t - t0) * 5))
    return yard(t, cam=cam, side="hers", gate=1.0, latch=None, hud=[day_chip("DAY 1", t0, t1, 70)], front=[
        D(B.dog, 235, 1620, 1.45, who="waffles", gait=0, down=.7, wag=1.8, pant=1), D(B.dog, 880, 1610, 1.4, who="olive", dir=-1, gait=0, down=.8 * (1 - b), wag=1.8, bark=.5 * b),
        lambda cv, tt: B.ball(cv, 560, 1600 - 130 * b, 52, rot=tt * 200)])


def s_trained(u, t):
    """he trained her"""
    t0, t1 = C["trained"], C["what"]
    tr = at("I trained her.")
    pt = ramp(t, tr - .1, tr + .15)
    n = 1 + int(45 * ramp(t, t0 + .1, end("forty-six...")))
    cam = cam_path([(t0, (540, 1030, 1.0)), (tr - .1, (540, 1030, 1.06)), (tr + .3, (520, 1060, 1.22)), (t1, (520, 1060, 1.27))], t)
    o = dict(who="olive", ball=(n % 6 < 4) if t < tr else True, tilt=5 * math.sin(n), brow=.8, happy=1.0 if t > tr + .4 else 0, wag=1.5, look=.5)
    return yard(t, cam=cam, side="hers", gate=.0, tod=("day", "gold", "grey")[n // 5 % 3] if t < tr else "gold",
                hud=[chip(lambda tt: "LESSON %d" % n, size=66)] if t < tr else None, front=[
        per("jonah", 740, 960, 1.65, bot=900, outfit="blue", pouch=1, turn=-.35, look=lerp(-.7, 0, pt), lookv=lerp(.6, 0, pt), smile=.5, blush=.8 * pt, brow=.5 * pt, brow_up=.7 * pt,
            mouth=max(said(t, "The other forty-six...", amt=.25), said(t, "I trained her.")), hl=(-150, 210, .1, -46), hr=(86, 330, .2, -4),
            held=[dict(hand="r", off=132, fn=lambda cv, x, y, sc: B.book(cv, x, y, sc * .85, 6)),
                  dict(hand="l", off=48, fn=lambda cv, x, y, sc: B.bone(cv, x, y, sc * .5, 20 + 20 * math.sin(t * 6)))]),
        D(B.dog_front, 290, 1800, 1.75, **{k: v for k, v in o.items()})])


def s_what(u, t):
    """to do what?"""
    t0, t1 = C["what"], C["plan"]
    cam = move((520, 930, 1.3), (520, 910, 1.42), t0, t1, t)
    return yard(t, cam=cam, gate=.8, latch=1, tod="gold", blur_bg=5, front=[
        per("penny", 520, 900, 1.8, bot=900, leaves=1, brow=-.7, brow_up=.3, smile=-.4, tilt=-7, look=.3, mouth=said(t, "To do what?"),
            hl=(64, 268, .1, 70), hr=(-60, 300, .1, -70))])


def s_plan(u, t):
    """the plan: Olive, the ball, Waffles, her"""
    t0, t1 = C["plan"], C["angry"]
    st = C["steps"]
    k = [ramp(t, x, x + .22) for x in st]
    cam = cam_path([(t0, (540, 880, 1.1)), (st[2], (540, 920, 1.1)), (st[3], (540, 1070, 1.12)), (t1 - .3, (540, 1070, 1.05)), (t1, (540, 1070, 1.05))], t)
    return base(B.render_plan, cam=cam, steps=k + [0])


def s_angry(u, t):
    """she should be angry"""
    t0, t1 = C["angry"], C["lock"]
    b = at("But I had")
    k = ease_io(ramp(t, b - .1, b + .3))
    cam = move((520, 930, 1.2), (520, 900, 1.42), t0, t1, t)
    return yard(t, cam=cam, gate=.8, latch=1, tod="gold", blur_bg=5, front=[
        per("penny", 520, 900, 1.8, bot=900, leaves=1, brow=lerp(-1, .6, k), brow_up=.6 * k, smile=lerp(-.8, .45, k), tilt=lerp(-3, 7, k), look=lerp(0, .95, k), lookv=-.25 * k,
            blush=.95 * k, turn=.35 * k, hl=(lerp(64, -30, k), lerp(268, 330, k), .1, lerp(70, 30, k)), hr=(lerp(-60, 36, k), lerp(300, 330, k), .1, lerp(-70, -30, k)))])


def s_lock(u, t):
    """the lock"""
    t0, t1 = C["lock"], C["react"]
    s = at("I stopped using")
    k = ease_io(ramp(t, s, s + .6))
    cam = cam_path([(t0, (500, 900, .95)), (s, (510, 930, 1.12)), (t1, (560, 1040, 1.3))], t)
    return close(t, cam=cam, tod="gold", blur_bg=9, items=[lambda cv, tt: B.lock(cv, 480, 860, 1.75, tt, web=k)])


def s_react(u, t):
    """his face"""
    t0, t1 = C["react"], C["nofence"]
    k = ramp(t, t0 + .1, t0 + .3)
    cam = move((680, 960, 1.45), (680, 950, 1.55), t0, t1, t)
    return _his_side(t, dict(turn=-.1, eyes_wide=1 - .8 * k, brow_up=1, smile=.9, grin=1.0 * k, blush=.8, hl=(-100, 330, .3, 40), hr=(100, 330, .3, -40)),
                     dict(look=1, lookv=-.4, pant=1), cam=cam)


def s_nofence(u, t):
    """the fence goes"""
    t0, t1, s = C["nofence"], C["brings"], C["sink"]
    k = ease_in(ramp(t, s, s + .5))
    cam = shake(move((540, 960, 1.0), (540, 980, 1.1), t0, t1, t), t, s, 9, .6)
    return yard(t, cam=cam, tod="gold", sink=k, latch=1, light=.6, far=[
        per("penny", 330, 880, 1.36, bot=900, outfit="sun", smile=1, grin=.6 * ramp(t, s, s + .3), turn=.4, look=.7, tilt=6, hr=(150, 257, .3, 130), hl=(-100, 420, .3, 170)),
        per("jonah", 740, 840, 1.42, bot=900, outfit="plum", smile=1, grin=.5 * ramp(t, s, s + .3), turn=-.35, look=-.7, tilt=-4, hl=(-144, 275, .3, -130), hr=(100, 420, .3, -170))],
        front=[D(B.dog, lerp(-250, 1500, ramp(t, s + .2, t1 + .2)), 1700, 1.45, who="waffles", gait=2, pant=1)] if t > s + .2 else [])


def s_brings(u, t):
    """Olive, and the red ball"""
    t0, t1 = C["brings"], C["ring"]
    k = ease_out(ramp(t, t0, t0 + .55))
    cam = move((540, 1080, 1.05), (540, 1130, 1.3), t0 + .3, t1, t)
    return yard(t, cam=cam, tod="gold", sink=1.0, light=.8, blur_bg=4, front=[
        D(B.dog_front, 540, lerp(1500, 1800, k) - 60 * abs(math.sin(k * math.pi * 3)) * (1 - k), lerp(1.0, 2.2, k), who="olive", ball=True, ring=0.0, brow=.8, wag=1.7,
          tilt=7 * ramp(t, t0 + .8, t0 + 1.1))])


def s_ring(u, t):
    """there was a ring tied to it"""
    t0, t1, g = C["ring"], C["good2"], C["shine"]
    cam = cam_path([(t0, (540, 1230, 1.1)), (g, (540, 1240, 1.3)), (t1, (540, 1265, 1.62))], t)
    return close(t, cam=cam, tod="gold", post=False, blur_bg=9, items=[lambda cv, tt: B.ball(cv, 540, 1390, 170, ring=1.0, t=tt)],
                 flash=.13 * bump(t, g, g + .04, g + .08, g + .3))


def s_good2(u, t):
    """Good girl, Olive."""
    t0, t1 = C["good2"], C["endcard"]
    cam = move((540, 1000, 1.05), (540, 1000, 1.18), t0, t1, t)
    k = ramp(t, end("Good girl, Olive.", 1) - .15, end("Good girl, Olive.", 1) + .1)
    return yard(t, cam=cam, tod="gold", sink=1.0, light=.9, blur_bg=4, front=[
        per("jonah", 830, 1160, 1.55, bot=900, outfit="plum", smile=.8, grin=.8 * k, brow_up=.9, brow=.6 * (1 - k), blush=.7, turn=-.5, look=-.9, lookv=-.5,
            hl=(-150, 150, .7, -8), hr=(60, 330, .3, -40), held=[dict(hand="l", off=120, fn=lambda cv, x, y, sc: B.ball(cv, x, y, 72, ring=1.0, t=t))]),
        per("penny", 270, 900, 1.7, bot=900, outfit="sun", smile=1, grin=.95, blush=1, brow=.5, brow_up=.8, turn=.45, look=.8, lookv=.5, tilt=7 + 2 * math.sin(t * 5), blink=k,
            hl=(-22, 200, .4, 24), hr=(26, 200, .4, -24)),
        D(B.dog_front, 480, 1850, 1.2, who="olive", happy=1.0, tilt=8 * math.sin((t - t0) * 4), wag=2)],
        hud=[lambda cv, tt: [B.heart(cv, 200 + 170 * i, 700 - 260 * ((tt * .7 + i * .23) % 1), .6, a=.8 * (1 - (tt * .7 + i * .23) % 1)) for i in range(5)]])


def s_end(u, t):
    """the end card: a summer evening, two bow ties"""
    t0 = C["endcard"]
    q = math.sin((t - t0) * 2.4)
    cam = move((540, 1030, 1.14), (540, 960, 1.0), t0, t0 + 1.2, t)
    return base(B.render_party, cam=cam, confetti=(.9, t0), items=[
        per("penny", 340, 880, 1.36, outfit="sun", smile=1, grin=.8, bot=760, turn=.3, look=.7, tilt=5 + 2 * q, blush=.6, hl=(-90, 420, .3, 160), hr=(147, 235, .3, 130)),
        per("jonah", 740, 836, 1.42, outfit="plum", smile=1, grin=.8, bot=760, turn=-.3, look=-.7, tilt=-4 + 2 * q, hl=(-141, 256, .3, -130), hr=(90, 420, .3, -160)),
        D(B.dog_front, 320, 1700, 1.45, who="waffles", bow=1, pant=1, tilt=5 * q, wag=1.4),
        D(B.dog_front, 770, 1700, 1.45, who="olive", bow=1, tilt=-5 * q, wag=1.4, ball=t > t0 + 2.6, happy=bump(t, t0 + 1.2, t0 + 1.25, t0 + 2.3, t0 + 2.35))])


# ================================================================= the edit
def stamp(t0, t1, text, col=YELLOW, cy=330, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    seq = [("waffles", s_waffles), ("five", s_five), ("nextdoor", s_nextdoor), ("cute", s_cute), ("yours", s_yours),
           ("day1", s_day1), ("day2", s_day2), ("day9", s_day9), ("fix", s_fix), ("holes", s_holes),
           ("still", s_still), ("ball", s_ball), ("notours", s_notours), ("bush", s_bush), ("olive", s_olive),
           ("drop", s_drop), ("bark", s_bark), ("run", s_run), ("whisper", s_whisper), ("good", s_good),
           ("stood", s_stood), ("explain", s_explain), ("accident", s_accident), ("trained", s_trained), ("what", s_what),
           ("plan", s_plan), ("angry", s_angry), ("lock", s_lock), ("react", s_react), ("nofence", s_nofence),
           ("brings", s_brings), ("ring", s_ring), ("good2", s_good2), ("endcard", s_end)]
    shots = [S_(0.0, c["waffles"], h_hook, h_hook.__doc__)]
    for (k0, fn), nxt in zip(seq, [k for k, _ in seq[1:]] + ["duration"]):
        shots.append(S_(c[k0], c[nxt], fn, fn.__doc__))
    hook = dict(t1=c["waffles"] + 0.02, lines=[
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=76, spans=[("My dog kept running away", WHITE)], cx=W2, cy=190, stroke=11)),
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=98, spans=[("to the SAME HOUSE", YELLOW)], cx=W2, cy=310, stroke=12)),
        dict(t=at("forty-seven days to") - 0.05, item=dict(font=B.F_XBOLD, size=80, spans=[("47 DAYS", PINK), (" to find out why", WHITE)], cx=W2, cy=445,
                                                          stroke=11)),
    ])
    overlays = [
        stamp(at("Waffles. Every") - 0.03, c["five"], "WAFFLES", col=YELLOW, size=170, emoji=("🧇", 140)),
        stamp(c["vanish"] - 0.02, c["nextdoor"], "GONE", col=WHITE, size=180, emoji=("💨", 140)),
        stamp(at("next door.") - 0.03, c["cute"], "NEXT DOOR", col=WHITE, size=130, emoji=("🙄", 110)),
        stamp(at("cute neighbor's") - 0.03, c["yours"], "CUTE NEIGHBOR", col=YELLOW, size=104, emoji=("😳", 96)),
        stamp(at("sorry. Day") - 0.03, c["day2"], "SORRY!", col=WHITE, size=150, emoji=("🙏", 120)),
        stamp(at("sorry again.") - 0.03, c["day9"], "SORRY AGAIN!", col=WHITE, size=112, emoji=("😅", 100)),
        stamp(at("coffee waiting") - 0.03, c["fix"], "COFFEE", col=YELLOW, size=150, emoji=("☕", 120)),
        stamp(at("got out.") - 0.03, c["ball"], "STILL GOT OUT", col=RED, size=110, emoji=("🤦‍♀️", 96)),
        stamp(at("red ball by") - 0.03, c["notours"], "A RED BALL", col=WHITE, size=130, emoji=("🔴", 104)),
        stamp(at("own a red") + 0.0, c["bush"], "NOT OURS", col=YELLOW, size=140, emoji=("🤨", 116)),
        stamp(at("the bushes.") - 0.03, c["olive"], "UNDERCOVER", col=YELLOW, size=124, emoji=("🌿", 104)),
        stamp(at("Olive, walked") - 0.03, c["drop"] - 0.05, "OLIVE", col=WHITE, size=160, emoji=("👀", 124)),
        stamp(at("straight after") - 0.03, c["whisper"], "AND HE'S GONE", col=WHITE, size=110, emoji=("💨", 96)),
        stamp(end("Good girl, Olive.") - 0.05, c["stood"], "GOOD GIRL?!", col=YELLOW, size=124, emoji=("😲", 104)),
        stamp(at("explain. The") - 0.03, c["accident"], "BUSTED", col=RED, size=170, emoji=("🫣", 130)),
        stamp(at("an accident.") - 0.03, c["trained"], "1 ACCIDENT", col=WHITE, size=130, emoji=("🤷‍♂️", 104)),
        stamp(at("trained her.") - 0.03, c["what"], "HE TRAINED HER", col=YELLOW, size=104, emoji=("😱", 94)),
        stamp(at("angry. But") - 0.03, at("But I had") - 0.04, "ANGRY", col=RED, size=160, emoji=("😤", 126)),
        stamp(at("admit something") - 0.03, c["lock"], "UM...", col=WHITE, size=170, emoji=("😳", 130)),
        stamp(at("a lock.") - 0.03, at("I stopped using") - 0.04, "A LOCK", col=WHITE, size=160, emoji=("🔒", 120)),
        stamp(at("day three.") - 0.03, c["react"], "SINCE DAY 3", col=YELLOW, size=130, emoji=("😇", 110)),
        stamp(at("fence anymore. But") - 0.03, at("But last night,") - 0.05, "NO FENCE", col=YELLOW, size=150, emoji=("❤️", 116)),
        stamp(at("ring tied to") - 0.03, c["good2"], "A RING", col=YELLOW, size=180, emoji=("💍", 140)),
        stamp(at("girl, Olive.", 1) - 0.03, c["endcard"], "GOOD GIRL", col=YELLOW, size=140, emoji=("❤️", 116)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.6, item=dict(font=B.F_XBOLD, size=92, text="The Matchmaker Dog", cx=W2, cy=215, stroke=9, fill=YELLOW)),
        dict(t=t0 + 0.8, item=dict(font=B.F_XBOLD, size=52, text="46 invitations. 1 proposal.", cx=W2, cy=330, stroke=6, fill=WHITE,
                                   emoji=("🐶", 54))),
        dict(t=t0 + 1.5, item=dict(font=B.F_XBOLD, size=56, text="Who was YOUR matchmaker?", cx=W2, cy=1810, stroke=7, fill=WHITE,
                                   emoji=("👇", 54))),
    ])
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=[(0.0, c["waffles"])])


EDIT = build()
