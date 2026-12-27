"""The Crosswords: a one-off 2D animated short in the style of The Umbrella
Girl and the films after it (see README.md for the list).

Every frame is drawn in code (tools/toon_crosswords.py, on top of the renderer,
the faces and the hands of the earlier films): no photos, no AI images.  Every
cut is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Nell)
  HOOK      A box: "For Nell, one a day".  365 crosswords, and the last one gave
            away his secret.
  46 YEARS  Every morning Arthur is stuck on the last one, so she sits down.
  AUTUMN    He's always at his desk.  "Just writing letters."
  WINTER    An empty chair.  Two cups of tea.
  THE BOX   Good morning gorgeous.  Take your umbrella.  Eat the cake.  Wear the
            red dress.  Dance around the kitchen.
  TWIST     Never stuck, sweetheart.  "I just wanted you to sit with me."
  THE END   "Poppy?  I'm stuck on the last one."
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
import toon_crosswords as B  # noqa: E402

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
    oneday=at("One for every") - CUT,
    last=at("And the last") - CUT,
    secret=at("gave away his") - CUT,
    years=at("Every morning, for") - CUT,
    arthur=at("Arthur did the") - CUT,
    every=at("And every morning...") - CUT,
    stuck=at("Sweetheart? I'm") - CUT,
    finish=at("So I'd sit") - CUT,
    without=at("What would I") - CUT,
    autumn=at("His last autumn,") - CUT,
    letters=at("Just writing letters.") - CUT,
    winter=at("Then came winter.") - CUT,
    empty=at("And an empty") - CUT,
    tea=at("I still made") - CUT,
    desk=at("Until I opened") - CUT,
    label=at("For Nell.") - CUT,
    all365=at("Three hundred and") - CUT,
    byhand=at("All by hand.") - CUT,
    first=at("So I did") - CUT,
    good=at("Good. Morning.") - CUT,
    answers=at("The answers were") - CUT,
    tome=at("To me!") - CUT,
    umbrella=at("Take your umbrella.") - CUT,
    rained=at("And it rained!") - CUT,
    cake=at("Eat the cake.") - CUT,
    birthday=at("It was my") - CUT,
    dress=at("Wear the red") - CUT,
    dance=at("Dance around the") - CUT,
    idid=at("So I did.", 0) - CUT,
    breakfast=at("For a whole") - CUT,
    lastone=at("Then, the last") - CUT,
    never=at("Never. Stuck.") - CUT,
    sitme=at("I just wanted") - CUT,
    sithere=end("sit with me.") + 0.12,
    morning=at("This morning, I") - CUT,
    except_=at("Except for one") - CUT,
    poppy=at("Poppy? I'm") - CUT,
    easy=at("That's easy, Grandma!") - CUT,
)
C["idid"] = at("did. For a") - 0.45
C["face"] = end("Stuck. Sweetheart.") + 0.22
C["endcard"] = end("Move over!") + 0.45
DURATION = round(C["endcard"] + 3.9, 2)
C["duration"] = DURATION
# moments the music and the mix listen for
C["lid"] = at("I found a") + 0.1
C["drawer"] = at("opened his desk.") - 0.1
C["blank3"] = [lerp(C["finish"], C["without"], i / 3) for i in range(3)]
C["clips"] = [C["sithere"] + 0.06 + .45 * i for i in range(3)]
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


REST = dict(hl=(-66, 268, .2, 62), hr=(66, 268, .2, -62), bot=372)     # both hands on the table
COLD = (1.08, .96, .88)
GOLD_T = (.88, .97, 1.05)


def per(who, x, y, s, **k):
    return lambda cv, t: B.person(cv, x, y, s, dict(k, who=who, t=t))


def sit(who, x, y, s, chair=True, **k):
    """somebody at the kitchen table"""
    def fn(cv, t):
        if chair:
            B.kchair(cv, x, y + 320 * s, s * .9)
        B.person(cv, x, y, s, dict(REST, **dict(k, who=who, t=t)))
    return fn


def F(fn, *a, **k):
    return lambda cv, t: fn(cv, *a, **k)


def mug(x, y, s, who, **k):
    return lambda cv, t: B.mug(cv, x, y, s, who, t, **k)


TABLE = F(B.ktable)
HISPOS = (290, 1330, 1.36)
HISCHAIR = F(B.kchair, *HISPOS, 1)


def home(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    return base(B.render_home, hud=hud, **kw)


def top(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    return base(B.V.render_top, hud=hud, **kw)


def hands_top(cv, k, wear="#8a7ac0"):
    """her hands coming in from the bottom of the picture, k: how far"""
    P = B.pal("nell")
    for sd in (-1, 1):
        x, y = 540 + sd * 360, lerp(2300, 1560, k)
        cv.drawLine(x, y + 30, x + sd * 150, y + 900, SS.stroke(B.shade(wear, .78), 132, cap="round"))
        cv.drawLine(x, y + 30, x + sd * 150, y + 900, SS.stroke(wear, 116, cap="round"))
        B.PP.hand(cv, x, y, 1.75, -sd * 14, P, open_k=.35, flip=sd > 0, ring=sd < 0)


# ================================================================= the shots
def h_hook(u, t):
    """the hook: a box, a year of crosswords, a secret"""
    if t < C["oneday"]:
        k = ramp(t, C["lid"], C["lid"] + .75)
        cam = move((540, 960, 1.0), (540, 1010, 1.16), 0, C["oneday"], t)
        return top(t, cam=cam, items=[F(B.box_top, 540, 1120, .84, lid=k, t=t), lambda cv, tt: hands_top(cv, ease_out(ramp(tt, -.6, .1)) * (1 - .55 * ramp(tt, C["lid"], C["lid"] + .4)))])
    if t < C["last"]:                   # one for every day
        k = ramp(t, C["oneday"], C["last"] - .12)
        n = 16
        f = k * (n - .001)
        i = int(f)
        keys = ("good", "umbrella", "cake", "dress", "dance")
        day = lambda j: 1 + round(364 * min(j, n - 1) / (n - 1))  # noqa: E731

        def fly(cv, tt):
            B.card(cv, 540, 1130, .92, keys[(i + 1) % 5], day(i + 1))
            q = ease_in(f - i)
            sd = -1 if i % 2 else 1
            B.card(cv, 540 + sd * 1050 * q, 1130 - 260 * q, .92, keys[i % 5], day(i), rot=sd * 24 * q)
        return top(t, cam=WD.Camera(540, 960, 1.0 + .04 * k), items=[fly])
    if t < C["secret"]:                 # and the last one
        cam = move((540, 1000, 1.0), (540, 1010, 1.32), C["last"], C["secret"], t)
        return top(t, cam=cam, items=[F(B.box_top, 540, 1130, .84, lid=1, last=True, top="never", day=365)])
    w = at("secret. Every")
    cam = shake(move((540, 820, 1.12), (540, 780, 1.3), C["secret"], C["years"], t), t, w + .3, 7)
    k = ramp(t, w - .1, w + .3)
    return home(t, cam=cam, season="winter", blur_bg=6, items=[
        sit("nell", 540, 860, 1.75, brow=.8, brow_up=.6, smile=.25 + .35 * k, tear=1, lookv=.5 * (1 - k), look=0, blush=.5, tilt=-5 * k, hl=(-14, lerp(250, 106, k), .2, 22)), TABLE])


def _couple(t, yr, cam, a=None, n=None, extra=(), **kw):
    """the two of them at breakfast"""
    kw = dict(dict(season=("summer", "autumn", "spring")[yr], old=.8 if yr == 0 else 0), **kw)
    return home(t, cam=cam, era=yr, items=[
        sit("arthur", 290, 860, 1.45, yr=yr, **dict(dict(turn=.25, look=.6, smile=.7), **(a or {}))), sit("nell", 800, 890, 1.45, yr=yr, **dict(dict(turn=-.25, look=-.6, smile=.7), **(n or {}))),
        TABLE, mug(110, 1360, .85, "arthur"), mug(985, 1360, .85, "nell"), F(B.paper_flat, 420, 1330, 1.05)] + list(extra), **kw)


def s_years(u, t):
    """every morning, for forty-six years"""
    t0, t1 = C["years"], C["arthur"]
    yr = min(2, int(3 * ramp(t, t0, t1)))
    ti = lerp(t0, t1, yr / 3)
    cam = cam_lerp((540, 980, 1.02), (540, 970, 1.12), ease_io(ramp(t, t0, t1)))
    b = -7 * math.exp(-(t - ti) * 9)
    return _couple(t, yr, cam, dict(bounce=b, lookv=.3), dict(bounce=b, tilt=(-3, 3, -2)[yr]), hud=[
        chip(lambda tt: ("1979", "2001", "2025")[yr], size=84, y=560), lambda cv, tt: cv.drawPaint(SS.fill("#ffffff", .7 * flash(tt, ti, .16) if yr else 0))])


def s_arthur(u, t):
    """Arthur did the crossword"""
    t0, t1 = C["arthur"], C["every"]
    cam = move((330, 960, 1.35), (330, 990, 1.5), t0, t1, t)
    w = math.sin(t * 17)
    return _couple(t, 2, cam, dict(turn=.05, look=.2, lookv=.9, smile=.35, tilt=4, brow=-.2, hr=(74 + 6 * w, 256 + 3 * w, .1, -40), held=[PEN]))


def _pen(cv, x, y, sc):
    pen_small(cv, x - 4 * sc, y + 66 * sc, 1.0 * sc)


PEN = dict(hand="r", off=26, fn=_pen)


def pen_small(cv, x, y, s=1.0, rot=-58):
    with SS.Xf(cv, x, y, s=s, rot=rot):
        cv.drawPath(SS.rrect(0, -7, 120, 14, 5), SS.fill("#24407e"))
        cv.drawPath(SS.poly([(0, -7), (-18, 0), (0, 7)]), SS.fill("#d8b45a"))


def s_every(u, t):
    """and every morning... one word left"""
    t0, t1 = C["every"], C["stuck"]
    cam = move((540, 960, 1.0), (640, 960, 1.22), t0, t1, t)
    k = ramp(t, t0 + .1, t0 + .7)
    x, y = 540, 1010
    hx, hy = B.news_cell(x, y, 1.0, "n2025", 8, .9)
    lift = ease_io(ramp(t, t0 + .45, t0 + .9))
    return top(t, cam=cam, items=[
        lambda cv, tt: B.news(cv, x, y, 1.0, "n2025", 0, 3, hk=k * (.75 + .25 * math.sin(tt * 9)), date="No. 14,310"),
        lambda cv, tt: B.writing(cv, hx + 260 * lift, hy + 230 * lift, "arthur", tool="pen"), F(B.mug_top, 930, 1690, 120, "arthur")])


def s_stuck(u, t):
    """sweetheart? I'm stuck on the last one"""
    t0, t1, w = C["stuck"], C["finish"], at("I'm stuck on")
    cam = cam_path([(t0, (540, 920, 1.05)), (w, (540, 900, 1.12)), (t1, (540, 890, 1.28))], t)
    e = ease_io(ramp(t, at("one. So") + .1, t1 - .1))
    dn = bump(t, w, w + .2, at("on the last") + .1, at("on the last") + .4)
    return home(t, cam=cam, season="spring", blur_bg=5, items=[
        sit("arthur", 520, 860, 1.75, look=lerp(.9, .2, dn), turn=lerp(.4, .1, dn), lookv=.9 * dn, brow_up=.9, brow=.4, smile=.35 + .5 * e, tilt=lerp(-4, 5, e),
            mouth=max(said(t, "Sweetheart? I'm"), said(t, "I'm stuck on the last one.")) if t > t0 + .05 else 0, hl=(-34, 128 + 80 * dn, .2, 20)),
        TABLE, mug(150, 1370, .95, "arthur"), F(B.paper_flat, 600, 1335, 1.2), lambda cv, tt: pen_small(cv, 560, 1338, 1.1, -14)])


def s_finish(u, t):
    """so I'd sit down, and I'd finish it (1979, 2001, 2025)"""
    b = C["blank3"]
    i = 2 if t >= b[2] else 1 if t >= b[1] else 0
    t1 = (b + [C["without"]])[i + 1]
    ti = C["finish"] if i == 0 else b[i]
    key, bl, yr, date = (("n1980", 2, 0, "No. 1"), ("n2001", 6, 1, "No. 6,890"), ("n2025", 3, 2, "No. 14,310"))[i]
    k = ramp(t, ti + .06, min(t1 - .2, ti + .55))
    r, c = B.cells(B.PUZ[key][bl])[1]
    h_, w_ = B.size(key)
    x, y = 540, 1010
    fx, fy = x - w_ * 45 + (c + .5) * 90, y - 300 + (r + .5) * 90
    cam = cam_lerp((fx, fy + 60, 1.75), (fx, fy + 40, 2.05), ramp(t, ti, t1))
    hx, hy = B.news_cell(x, y, 1.0, key, bl, k)
    lift = ease_io(ramp(t, t1 - .22, t1))
    return top(t, cam=cam, items=[
        lambda cv, tt: B.news(cv, x, y, 1.0, key, k, bl, hk=1, date=date), lambda cv, tt: B.writing(cv, hx + 60 * lift, hy + 60 * lift, "nell", yr, s=.62)],
        hud=[chip(lambda tt: ("1979", "2001", "2025")[i], size=80, y=230)])


def s_without(u, t):
    """what would I do without you?"""
    t0, t1, w = C["without"], C["autumn"], at("without you? His")
    cam = move((540, 970, 1.1), (560, 940, 1.26), t0, t1, t)
    k = ease_io(ramp(t, w - .1, w + .4))
    return _couple(t, 2, cam, dict(turn=.45, look=.95, smile=.8, blush=.5, tilt=4, brow=.4, mouth=said(t, "What would I do without you?", amt=.35)),
                   dict(turn=lerp(.0, -.4, k), look=lerp(.2, -.9, k), lookv=.5 * (1 - k), smile=.6 + .4 * k, tilt=-6 * k, blush=.7 * k, brow_up=.4, hr=(60, 262, .1, -40)), tint=GOLD_T)


def _papers(cv, n=3):
    for i in range(n):
        B.paper_flat(cv, 300 + 215 * i, 1166 + 8 * (i % 2), .95, card_=True)


def s_autumn(u, t):
    """his last autumn, always at his desk"""
    t0, t1 = C["autumn"], C["letters"]
    cam = move((540, 960, 1.0), (560, 940, 1.14), t0, t1, t)
    w = math.sin(t * 15)
    return home(t, bg="study", season="autumn", cam=cam, tint=(.9, .97, 1.04), items=[
        F(B.kchair, 520, 1130, 1.3), per("arthur", 520, 770, 1.45, lookv=.9, look=-.1, smile=.3, tilt=4, hl=(-96, 262, .2, 50), hr=(62 + 7 * w, 246 + 3 * w, .1, -40), held=[PEN], bot=300),
        F(B.desk), lambda cv, tt: _papers(cv), F(B.lamp, 950, 1168, 1.0), mug(140, 1176, .75, "arthur", steam=.6)])


def s_letters(u, t):
    """just writing letters"""
    t0, t1, w = C["letters"], C["winter"], at("letters. Then")
    cam = move((520, 880, 1.35), (520, 870, 1.5), t0, t1, t)
    k = ease_out(ramp(t, t0, t0 + .3))
    e = ramp(t, w + .1, w + .4)
    return home(t, bg="study", season="autumn", cam=cam, tint=(.9, .97, 1.04), items=[
        F(B.kchair, 520, 1130, 1.3), per("arthur", 520, 770, 1.45, look=lerp(0, -.8, k), turn=-.25 * k, lookv=.9 * (1 - k), smile=.5 + .4 * e, brow_up=.8 * k, mouth=said(t, "Just writing letters."),
                                          tilt=-4 * k, hl=(lerp(-96, -30, k), 270, .4, lerp(50, 74, k)), hr=(lerp(66, 40, k), 266, .4, -74), bot=300),
        F(B.desk), lambda cv, tt: _papers(cv), F(B.lamp, 950, 1168, 1.0)])


def s_winter(u, t):
    """then came winter"""
    t0, t1 = C["winter"], C["empty"]
    cam = move((600, 640, 1.75), (600, 660, 1.95), t0, t1, t)
    return home(t, cam=cam, season="winter", tint=COLD, blur_bg=1.0)


def s_empty(u, t):
    """and an empty chair"""
    t0, t1 = C["empty"], C["tea"]
    cam = move((330, 1080, 1.5), (310, 1090, 1.72), t0, t1, t)
    return home(t, cam=cam, season="winter", tint=COLD, blur_bg=4, items=[HISCHAIR, TABLE])


def s_tea(u, t):
    """I still made two cups of tea"""
    t0, t1 = C["tea"], C["desk"]
    cam = move((560, 980, 1.18), (540, 970, 1.02), t0, t1, t)
    k = ease_out(ramp(t, t0, t0 + .7))
    return home(t, cam=cam, season="winter", tint=COLD, items=[
        HISCHAIR, sit("nell", 800, 890, 1.45, turn=-.25, look=-.7, lookv=.6, brow=1, brow_up=.3, smile=-.3, tear=.9, tilt=5), TABLE, mug(lerp(560, 300, k), 1366, .95, "arthur"), mug(985, 1360, .9, "nell"),
        F(B.paper_flat, 620, 1326, .8)])


def s_desk(u, t):
    """until I opened his desk"""
    t0, t1, d = C["desk"], C["label"], C["drawer"]
    k = ramp(t, d, d + .55)
    cam = cam_path([(t0, (540, 960, 1.0)), (d, (540, 1000, 1.05)), (t1, (540, 1210, 1.75))], t)
    return home(t, bg="study", season="winter", cam=cam, tint=(1.02, .98, .95), blur_bg=4, items=[
        lambda cv, tt: B.desk(cv, 960, k, lambda c_, q: B.box_front(c_, 540, 1090 + 330 * q - 20, 1.45))])


def s_label(u, t):
    """For Nell. One a day."""
    t0, t1 = C["label"], C["all365"]
    cam = move((540, 1000, 1.25), (540, 1000, 1.5), t0, t1, t)
    return top(t, cam=cam, items=[F(B.box_top, 540, 1050, .84), lambda cv, tt: hands_top(cv, .8 * ease_out(ramp(tt, t0, t0 + .5)))])


def s_all365(u, t):
    """three hundred and sixty-five crosswords"""
    t0, t1 = C["all365"], C["byhand"]
    k = ease_io(ramp(t, t0 + .15, t1 - .25))
    z = math.exp(lerp(math.log(1.0), math.log(.2), k))
    keys = ("good", "umbrella", "cake", "dress", "dance")

    def many(cv, tt):
        rx, ry = 540 / z + 480, 960 / z + 640
        for r in range(-6, 7):
            for c in range(-6, 7):
                x, y = 540 + 860 * c + 60 * (B.hash01(r, c) - .5), 960 + 1200 * r + 60 * (B.hash01(c, r, 2) - .5)
                if abs(x - 540) < rx and abs(y - 960) < ry:
                    i = (r * 13 + c) % 365
                    B.card(cv, x, y, .98, keys[i % 5], 1 + i, rot=5 * (B.hash01(r, c, 5) - .5))
    return top(t, cam=WD.Camera(540, 960, z), items=[lambda cv, tt: cv.drawRect(B.skia.Rect.MakeLTRB(-9000, -9000, 9000, 9000), SS.fill("#a8703f")), many])


def _her_card(cv, x, y, sc, key="good", day=1, s=.3, **k):
    B.card(cv, x, y - 120 * sc, s * sc, key, day, rot=-3, **k)


def s_byhand(u, t):
    """all by hand"""
    t0, t1 = C["byhand"], C["first"]
    cam = move((540, 900, 1.1), (540, 890, 1.24), t0, t1, t)
    k = ramp(t, t0 + .2, t0 + .6)
    return home(t, bg="study", season="winter", cam=cam, blur_bg=7, items=[
        per("nell", 540, 800, 1.7, look=-.1, lookv=.9, brow=.9, brow_up=.7 * k, smile=.1 + .4 * k, tear=1, blush=.4, hl=(-104, 330, .3, 12), hr=(104, 330, .3, -12)),
        lambda cv, tt: B.card(cv, 540, 1400, .5, "good", 1, rot=-1.5),
        lambda cv, tt: [B.PP.hand(cv, 540 + sd * 226, 1440, 1.6, -sd * 28, B.pal("nell"), open_k=.1, flip=sd > 0) for sd in (-1, 1)]])


def s_first(u, t):
    """so I did the first one"""
    t0, t1 = C["first"], C["good"]
    cam = move((560, 970, 1.04), (640, 960, 1.25), t0, t1, t)
    w = math.sin(t * 15)
    return home(t, cam=cam, season="winter", items=[
        HISCHAIR, sit("nell", 800, 890, 1.45, turn=-.1, look=-.2, lookv=.9, brow_up=.5, smile=.3, tilt=3, hr=(40 + 5 * w, 254, .1, -40), held=[PEN]), TABLE, mug(300, 1366, .95, "arthur"), mug(1000, 1360, .85, "nell"),
        F(B.paper_flat, 720, 1330, 1.3, card_=True)])


def _writes(t, key, starts, dur, cam, day, s=1.12, y=1010, glow=None, rest=None):
    """one of his cards from above, and her hand filling it in"""
    f = {i: ramp(t, a, a + d) for i, (a, d) in enumerate(zip(starts, dur))}
    i = max([j for j, a in enumerate(starts) if t >= a - .08], default=0)
    p0 = B.card_cell(540, y, s, key, i, f[i])
    if i > 0:                           # the hand hops to the next word
        q = B.card_cell(540, y, s, key, i - 1, 1)
        h = ease_io(ramp(t, starts[i] - .08, starts[i] + .04))
        p0 = (lerp(q[0], p0[0], h), lerp(q[1], p0[1], h))
    o = ease_io(ramp(t, starts[-1] + dur[-1] + .05, starts[-1] + dur[-1] + .4))
    j = 5 * math.sin(t * 24) * (0 < f[i] < 1)
    return top(t, cam=cam, items=[F(B.card, 540, y, s, key, day, f, glow=glow, clue=i if o < .5 else None),
                                  lambda cv, tt: B.writing(cv, p0[0] + 420 * o + j, p0[1] + 700 * o + j, "nell", s=.95)])


def s_good(u, t):
    """good. morning. gorgeous."""
    t0, t1 = C["good"], C["answers"]
    st = [at("Good. Morning.") - .05, at("Morning. Gorgeous.") - .05, at("Gorgeous. The") - .05]
    cam = cam_path([(t0, (540, 1050, 1.02)), (st[2], (540, 1060, 1.1)), (t1, (540, 1070, 1.17))], t)
    return _writes(t, "good", st, (.45, .6, .65), cam, 1)


def s_answers(u, t):
    """the answers were a message"""
    t0, t1 = C["answers"], C["tome"]
    g = {i: ease_out(ramp(t, t0 + .1 + .28 * i, t0 + .35 + .28 * i)) for i in range(3)}
    cam = move((540, 1070, 1.12), (540, 1060, 1.0), t0, t1, t)
    return top(t, cam=cam, items=[F(B.card, 540, 1010, 1.12, "good", 1, {0: 1, 1: 1, 2: 1}, glow=g)])


def s_tome(u, t):
    """to me!"""
    t0, t1 = C["tome"], C["umbrella"]
    k = ease_out(ramp(t, t0, t0 + .25))
    cam = cam_lerp((540, 900, 1.1), (540, 880, 1.34), k)
    return home(t, cam=cam, season="winter", blur_bg=6, items=[
        sit("nell", 540, 860, 1.75, eyes_wide=.4, brow_up=.9, brow=.4, smile=1, mouth=said(t, "To me!", amt=.5), blush=1.1, tear=.7, tilt=-4, hl=(-20, 196, .3, 30)), TABLE, mug(150, 1366, .95, "arthur")])


def s_umbrella(u, t):
    """take your umbrella"""
    t0, t1 = C["umbrella"], C["rained"]
    st = [at("Take your umbrella.") - .08, at("your umbrella.") - .05, at("umbrella. And") - .02]
    return _writes(t, "umbrella", st, (.25, .2, .45), move((540, 1050, 1.04), (540, 1070, 1.16), t0, t1, t), 72)


def s_rained(u, t):
    """and it rained!"""
    t0, t1 = C["rained"], C["cake"]
    cam = move((560, 900, 1.0), (560, 900, 1.12), t0, t1, t)
    k = ramp(t, t0, t1)
    return home(t, bg="street", cam=cam, blur_bg=2.5, items=[
        lambda cv, tt: [B.V.back(cv, lerp(1350 - 230 * i, 100 - 330 * i, k), 1010, .85, 2 * i + 1, tt * 1.6) for i in range(2)],
        per("nell", 500, 960, 1.55, wear="coat", legs=1, smile=1, grin=.7, lookv=-.6, look=.3, tilt=5, blush=.5, hr=(100, 196, .0, 0), hl=(-150, 130 + 10 * math.sin(t * 6), .8, -30)),
        lambda cv, tt: B.umbrella(cv, 655, 1240, 1.45, rot=3 * math.sin(tt * 2))], hud=[lambda cv, tt: B.rain(cv, tt)])


def s_cake(u, t):
    """eat the cake"""
    t0, t1 = C["cake"], C["birthday"]
    st = [at("Eat the cake.") - .08, at("the cake. It") - .05, at("cake. It") - .02]
    return _writes(t, "cake", st, (.22, .2, .35), move((540, 1050, 1.04), (540, 1070, 1.16), t0, t1, t), 140)


def s_birthday(u, t):
    """it was my birthday"""
    t0, t1 = C["birthday"], C["dress"]
    cam = move((560, 960, 1.05), (560, 950, 1.16), t0, t1, t)
    b = 8 * abs(math.sin(t * 7))
    return home(t, cam=cam, season="summer", items=[
        F(B.kchair, 230, 1300, 1.2, 1), per("poppy", 250, 960, 1.1, grin=1, smile=1, bounce=-b, bob=1, turn=.4, look=.8, bot=400, hl=(-70, 180, .8, -20), hr=(90, 150, .8, 20)),
        sit("nell", 640, 850, 1.5, eyes_wide=.3, smile=1, grin=.5, brow_up=.8, blush=.7, lookv=.4, hr=(150, 170, .1, 10), held=[dict(hand="r", off=70, fn=fork)]),
        TABLE, lambda cv, tt: B.birthday_cake(cv, 610, 1370, 1.0, tt), mug(180, 1370, .85, "arthur")])


def fork(cv, x, y, s):
    cv.drawLine(x, y + 90 * s, x, y - 30 * s, SS.stroke("#c8ccd4", 9 * s, cap="round"))
    for i in (-1, 0, 1):
        cv.drawLine(x + 10 * i * s, y - 30 * s, x + 10 * i * s, y - 76 * s, SS.stroke("#c8ccd4", 6 * s, cap="round"))
    cv.drawLine(x - 12 * s, y - 30 * s, x + 12 * s, y - 30 * s, SS.stroke("#c8ccd4", 8 * s, cap="round"))


def s_dress(u, t):
    """wear the red dress"""
    t0, t1 = C["dress"], C["dance"]
    st = [at("Wear the red") - .08, at("the red dress.") - .04, at("red dress. Dance") - .03, at("dress. Dance") - .02]
    return _writes(t, "dress", st, (.24, .16, .2, .35), move((540, 1050, 1.02), (540, 1070, 1.14), t0, t1, t), 265)


def s_dance(u, t):
    """dance around the kitchen"""
    t0, t1 = C["dance"], C["idid"]
    st = [at("Dance around the") - .08, at("around the kitchen.") - .04, at("the kitchen. So") - .03, at("kitchen. So") - .02]
    return _writes(t, "dance", st, (.28, .3, .14, .34), move((540, 1050, 1.02), (540, 1070, 1.14), t0, t1, t), 266)


def s_idid(u, t):
    """so I did"""
    t0, t1 = C["idid"], C["breakfast"]
    cam = move((540, 960, .92), (540, 960, 1.04), t0, t1, t)
    q = (t - t0) * 6.2
    sw = math.sin(q)
    return home(t, cam=cam, season="autumn", tint=GOLD_T, items=[
        F(B.kchair, 170, 1330, 1.15, 1),
        per("nell", 560 + 70 * sw, 690 - 22 * abs(math.sin(q)), 1.32, wear="red", skirt=-1.1 * math.cos(q), step=sw, grin=1, smile=1, eyes_closed=.9 * (sw > .2), blush=.9, turn=.5 * sw, tilt=9 * sw,
            hl=(-185, 90 + 60 * sw, .8, -50), hr=(185, 90 - 60 * sw, .8, 50))], hud=[lambda cv, tt: B.notes(cv, 880, 900, tt)])


def _chair_fades(cv, g):
    """his cardigan leaves the chair as he comes to sit in it"""
    B.kchair(cv, *HISPOS)
    cv.saveLayerAlpha(None, int(255 * (1 - g)))
    B.kchair(cv, *HISPOS, 1)
    cv.restore()


def s_breakfast(u, t):
    """for a whole year, I had breakfast with my husband"""
    t0, t1, w = C["breakfast"], C["lastone"], at("with my husband.")
    n = ramp(t, t0, w)
    sea = ("spring", "summer", "autumn", "winter")[min(3, int(4 * n))]
    g = ease_io(ramp(t, w - .1, w + .7))
    cam = cam_path([(t0, (540, 980, 1.02)), (w, (540, 970, 1.08)), (t1, (540, 940, 1.22))], t)
    return home(t, cam=cam, season=sea, tint=(.93, .98, 1.03), items=[
        HISCHAIR if g <= 0 else lambda cv, tt: _chair_fades(cv, g),
        lambda cv, tt: B.person(cv, 290, 860, 1.45, dict(REST, who="arthur", t=tt, a=.9 * g, turn=.4, look=.9, smile=.95, tilt=4, blush=.4)),
        sit("nell", 800, 890, 1.45, turn=lerp(0, -.4, g), look=lerp(-.2, -.9, g), lookv=.7 * (1 - g), smile=.5 + .5 * g, brow=.6 * g, brow_up=.4, blush=.6, tear=.8 * g, tilt=-5 * g), TABLE, mug(110, 1366, .9, "arthur"), mug(1000, 1360, .85, "nell"),
        F(B.paper_flat, 720, 1330, 1.2, card_=True)],
        hud=[chip(lambda tt: f"DAY {int(lerp(2, 364, n))}", size=80, y=300)])


def s_lastone(u, t):
    """then, the last one"""
    t0, t1 = C["lastone"], C["never"]
    cam = move((540, 1000, .98), (540, 960, 1.25), t0, t1, t)
    return top(t, cam=cam, items=[F(B.box_top, 540, 1060, .84, lid=1, last=True, top="never", day=365)])


def s_never(u, t):
    """never. stuck. sweetheart."""
    t0, t1 = C["never"], C["sitme"]
    if t >= C["face"]:
        cam = move((540, 900, 1.2), (540, 885, 1.36), C["face"], t1, t)
        return home(t, cam=cam, season="winter", blur_bg=6, items=[
            sit("nell", 540, 860, 1.75, eyes_wide=.5, brow_up=1, brow=.9, mouth=.2, tear=1, lookv=.3, hl=(-14, 118, .2, 22)), TABLE, mug(150, 1366, .95, "arthur")])
    st = [at("Never. Stuck.") - .05, at("Stuck. Sweetheart.") - .05, at("Sweetheart. I") - .05]
    cam = cam_path([(t0, (540, 1050, 1.02)), (st[1], (540, 1050, 1.08)), (st[2], (540, 1040, 1.1)), (t1, (540, 1020, 1.17))], t)
    return _writes(t, "never", st, (.5, .5, .62), cam, 365)


def s_sitme(u, t):
    """I just wanted you to sit with me"""
    t0, t1 = C["sitme"], C["sithere"]
    f = ramp(t, t0, t0 + .3)
    sx = abs(math.cos(math.pi * f))
    cam = move((540, 1050, 1.0), (540, 1070, 1.12), t0, t1, t)
    k = ramp(t, at("I just wanted"), end("sit with me.") - .05)

    def turnover(cv, tt):
        cv.save()
        cv.translate(540, 0)
        cv.scale(max(.02, sx), 1)
        cv.translate(-540, 0)
        if f < .5:
            B.card(cv, 540, 1010, 1.12, "never", 365, {0: 1, 1: 1, 2: 1})
        else:
            B.card_back(cv, 540, 1010, 1.12, k)
        cv.restore()
    return top(t, cam=cam, items=[turnover])


def s_sithere(u, t):
    """sit. here. love.  the words he'd left her, all along"""
    t0, t1 = C["sithere"], C["morning"]
    cam = move((540, 960, 1.0), (540, 960, 1.1), t0, t1, t)
    cl = C["clips"]
    return top(t, cam=cam, items=[
        lambda cv, tt: [B.clipping(cv, x, y, 1.12, w, d, ramp(tt, a, a + .2), rot) for (x, y, w, d, rot), a in zip(((500, 560, "SIT", 1979, -5), (580, 940, "HERE", 2001, 3), (510, 1330, "LOVE", 2025, -3)), cl)]])


def s_morning(u, t):
    """this morning, I did the whole crossword"""
    t0, t1 = C["morning"], C["except_"]
    cam = move((560, 970, 1.02), (600, 960, 1.16), t0, t1, t)
    w = math.sin(t * 15)
    return home(t, cam=cam, season="spring", items=[
        HISCHAIR, sit("nell", 800, 890, 1.45, turn=-.1, look=-.2, lookv=.9, smile=.6, tilt=3, hr=(40 + 5 * w, 254, .1, -40), held=[PEN]), TABLE, mug(300, 1366, .95, "arthur"), mug(1000, 1360, .85, "nell"),
        F(B.paper_flat, 720, 1330, 1.3)])


def s_except_(u, t):
    """except for one word"""
    t0, t1 = C["except_"], C["poppy"]
    cam = move((540, 980, 1.05), (640, 880, 1.4), t0, t1, t)
    hx, hy = B.news_cell(540, 1010, 1.0, "npoppy", 5, 1)
    o = ease_io(ramp(t, t0 + .1, t0 + .8))
    return top(t, cam=cam, items=[
        lambda cv, tt: B.news(cv, 540, 1010, 1.0, "npoppy", 0, 1, his=B.HER_INK, hk=.75 + .25 * math.sin(tt * 9), date="No. 14,702"),
        lambda cv, tt: B.writing(cv, hx + 320 * o, hy + 520 * o, "nell", tool="pen")])


def s_poppy(u, t):
    """Poppy? I'm stuck on the last one"""
    t0, t1, w = C["poppy"], C["easy"], at("I'm stuck on", 1)
    cam = cam_path([(t0, (540, 920, 1.05)), (w, (540, 900, 1.12)), (t1, (540, 890, 1.28))], t)
    dn = bump(t, w, w + .2, at("on the last", 1) + .1, at("on the last", 1) + .3)
    e = ease_io(ramp(t, at("one. That's") + .05, t1 - .02))
    return home(t, cam=cam, season="spring", blur_bg=5, items=[
        sit("nell", 520, 860, 1.75, look=lerp(.9, .2, dn), turn=lerp(.4, .1, dn), lookv=.9 * dn, brow_up=.9, brow=.4, smile=.45 + .5 * e, tilt=lerp(-4, 5, e),
            mouth=max(said(t, "Poppy? I'm"), said(t, "I'm stuck on the last one.", 1)) if t > t0 + .05 else 0, hl=(-34, 128 + 80 * dn, .2, 20)),
        TABLE, mug(150, 1370, .95, "arthur"), F(B.paper_flat, 600, 1335, 1.2), lambda cv, tt: pen_small(cv, 560, 1338, 1.1, -14)])


def s_easy(u, t):
    """that's easy, Grandma! move over!"""
    t0, t1, m = C["easy"], C["endcard"], at("Move over!")
    k = ease_out(ramp(t, t0 - .15, t0 + .3))
    q = ease_io(ramp(t, m - .1, m + .4))
    cam = move((560, 960, 1.1), (540, 950, 1.2), t0, t1, t)
    b = 14 * abs(math.sin((t - t0) * 9)) * (1 - ramp(t, m + .3, m + .5))
    return home(t, cam=cam, season="spring", blur_bg=4, items=[
        F(B.kchair, 330, 1310, 1.36, 1), sit("nell", lerp(620, 790, q), 880, 1.5, turn=-.35, look=-.9, smile=1, grin=.7 * q, blush=.6, brow_up=.6, tilt=5 * q),
        per("poppy", lerp(-250, 300, k) + 50 * q, 985, 1.3, turn=lerp(.4, .15, q), look=.8, smile=1, mouth=said(t, "That's easy, Grandma! Move over!", amt=.6), brow_up=.8, bounce=-b, bob=1, bot=330,
            hl=(-80, 180, .6, -10), hr=(lerp(120, 60, q), lerp(120, 250, q), .5, lerp(10, -40, q))),
        TABLE, mug(110, 1370, .9, "arthur"), F(B.paper_flat, 560, 1335, 1.25), mug(1000, 1360, .85, "nell")])


def s_end(u, t):
    """the end card: the last word"""
    t0 = C["endcard"]
    k = ramp(t, t0 + .9, t0 + 1.7)
    q = math.sin((t - t0) * 2.4)
    cam = move((540, 990, 1.16), (540, 960, 1.0), t0, t0 + 1.2, t)
    w = math.sin(t * 15) * (0 < k < 1)
    return home(t, cam=cam, season="spring", tint=(.95, .99, 1.03), items=[
        F(B.kchair, 310, 1310, 1.36), per("poppy", 310, 980, 1.3, wear="his", turn=.1, look=.3, lookv=.8 * (k < 1), smile=1, grin=.9 * ramp(t, t0 + 1.7, t0 + 1.9), tilt=4 + 2 * q, bot=330, bob=.3, hl=(-60, 246, .2, 62), hr=(66 + 5 * w, 236, .1, -40), held=[PEN]),
        sit("nell", 780, 880, 1.45, turn=-.35, look=-.8, lookv=.3, smile=1, brow=.5, blush=.7, tilt=-5 + 2 * q), TABLE, mug(110, 1370, .9, "arthur"), F(B.paper_flat, 470, 1335, 1.25), mug(1000, 1360, .85, "nell")],
        hud=[lambda cv, tt: [B.heart(cv, 540 + 40 * i, 800 - 220 * ((tt * .5 + i * .27) % 1), .5, a=.8 * ramp(tt, t0 + 1.6, t0 + 2) * (1 - (tt * .5 + i * .27) % 1)) for i in range(4)]])


# ================================================================= the edit
def stamp(t0, t1, text, col=YELLOW, cy=330, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


NAMES = ["years", "arthur", "every", "stuck", "finish", "without", "autumn", "letters", "winter", "empty", "tea", "desk", "label", "all365", "byhand", "first", "good",
         "answers", "tome", "umbrella", "rained", "cake", "birthday", "dress", "dance", "idid", "breakfast", "lastone", "never", "sitme", "sithere", "morning", "except_",
         "poppy", "easy", "endcard"]


def build():
    S_ = T.ToonShot
    c = C
    fns = dict(globals(), s_endcard=s_end)
    shots = [S_(0.0, c["years"], h_hook, h_hook.__doc__)]
    for k0, nxt in zip(NAMES, NAMES[1:] + ["duration"]):
        assert c[nxt] > c[k0], (k0, nxt)
        shots.append(S_(c[k0], c[nxt], fns["s_" + k0], fns["s_" + k0].__doc__))
    hook = dict(t1=c["years"] + 0.02, lines=[
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=82, spans=[("After he died,", WHITE)], cx=W2, cy=180, stroke=11)),
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=82, spans=[("I found a ", WHITE), ("BOX", YELLOW)], cx=W2, cy=285, stroke=11)),
        dict(t=at("of crosswords he") - 0.05, item=dict(font=B.F_XBOLD, size=74, spans=[("of ", WHITE), ("CROSSWORDS", YELLOW), (" for me", WHITE)], cx=W2, cy=388, stroke=11)),
    ])
    overlays = [
        stamp(at("day of the") - 0.03, c["last"], "365 DAYS", col=YELLOW, size=130, cy=1760, emoji=("📅", 110)),
        stamp(at("secret. Every") - 0.03, c["years"], "HIS SECRET", col=PINK, size=128, cy=560, emoji=("🤫", 108)),
        stamp(at("forty-six years,") - 0.03, c["arthur"], "46 YEARS", col=YELLOW, size=150, emoji=("❤️", 120)),
        stamp(at("stuck on the") - 0.03, c["finish"], "STUCK?", col=YELLOW, size=160, emoji=("🤔", 126)),
        stamp(at("letters. Then") - 0.03, c["winter"], "LETTERS?", col=WHITE, size=140, emoji=("✍️", 116)),
        stamp(at("sixty-five crosswords.") - 0.03, c["byhand"], "365", col=YELLOW, size=230, emoji=("✏️", 160)),
        stamp(at("hand. So I") - 0.03, c["first"], "BY HAND", col=WHITE, size=140, emoji=("🥹", 116)),
        stamp(at("message. To") - 0.03, c["tome"], "A MESSAGE", col=YELLOW, size=124, cy=1770, emoji=("💌", 106)),
        stamp(at("me! Take") - 0.03, c["umbrella"], "GORGEOUS?!", col=PINK, size=122, emoji=("🥰", 104)),
        stamp(at("rained! Eat") - 0.03, c["cake"], "HE KNEW", col=YELLOW, size=150, cy=250, emoji=("☔", 120)),
        stamp(at("birthday. Wear") - 0.03, c["dress"], "MY BIRTHDAY", col=PINK, size=112, emoji=("🎂", 100)),
        stamp(at("did. For a") - 0.03, c["breakfast"], "SO I DID", col=RED, size=150, cy=250, emoji=("💃", 120)),
        stamp(at("word. Poppy?") - 0.03, c["poppy"], "ONE WORD", col=YELLOW, size=140, cy=1770, emoji=("😏", 112)),
        stamp(at("stuck on the", 1) - 0.03, c["easy"], "STUCK?", col=YELLOW, size=160, emoji=("😏", 126)),
        stamp(at("Move over!") - 0.03, c["endcard"], "MOVE OVER!", col=YELLOW, size=124, emoji=("😂", 104)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.5, item=dict(font=B.F_XBOLD, size=108, text="The Crosswords", cx=W2, cy=215, stroke=9, fill=YELLOW)),
        dict(t=t0 + 0.8, item=dict(font=B.F_XBOLD, size=54, text="He was never stuck.", cx=W2, cy=330, stroke=6, fill=WHITE, emoji=("✏️", 54))),
        dict(t=t0 + 1.4, item=dict(font=B.F_XBOLD, size=54, text="Who would YOU get stuck for?", cx=W2, cy=1800, stroke=7, fill=WHITE, emoji=("👇", 54))),
    ])
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=[(0.0, c["years"])])


EDIT = build()
