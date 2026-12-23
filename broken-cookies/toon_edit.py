"""The Broken Cookies: a one-off 2D animated short in the style of The Umbrella
Girl, Paper Planes, The First Date, The Lost Ring, The Snow Heart, The Last Bus,
The Night Shift Notes, The Rival, The Red Thread, Grandpa's Library Book, The
Time Capsule, The Wrong Number, The Secret Santa, The Blinking Lights, The Last
Train on New Year's Eve and The Class Photos.

Every frame is drawn in code (tools/toon_cookies.py, on top of the renderer, the
faces and the hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Milo, a regular at the Corner Crumb bakery)
  HOOK      A cookie snaps in two; a hand takes one half away.  A table full of
            halves: "Every cookie she gave me was broken... now I know why."
  NOVEMBER  A rainy Monday.  Rosie: "Oops.  This one broke.  It's on the house."
            Half a cookie in the bag.  Tuesday, Wednesday: broken, broken.
  WINTER    Always half.  The clumsiest baker in the world -- who once carried
            six plates and didn't drop a crumb.  The coffee is terrible; he
            comes every morning, and never asks her out.  Tomorrow.
  FEBRUARY  "There was no oops.  Today's my last day."  She puts a jar on the
            counter: all the other halves, each one with a dated tag.  The
            oldest: "Mon, Nov 3.  Rain."  "I wanted us to share every one."
  ENDING    The last cookie is whole.  He breaks it and gives her half.  "Oops."
  END CARD  A summer evening, a new shop: "The Other Half".

Hidden clues, for rewatchers
  * the jar stands on the shelf behind Rosie from the first morning and fills up
    all winter; on her last day the shelf is empty
  * Milo always gets the left half; the jar holds only right halves
  * the first cookie, the oldest tag's half and the cookie on the new shop's
    sign broke along the same line
  * in the very first second a hand in Rosie's sleeve takes the other half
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
import toon_cookies as B  # noqa: E402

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


CUT = 0.10
C = dict(
    start=at("It started") - CUT,
    oops1=at("Oops.") - 0.42,
    inside=at("Inside the bag") - CUT,
    tue=at("Tuesday.") - CUT,
    wed=at("Wednesday.") - CUT,
    choc=at("Chocolate chip.") - CUT,
    always=at("Always broken.") - CUT,
    oops2=at("Oops.", 1) - 0.4,
    thought=at("I thought she") - CUT,
    plates=at("But once,") - CUT,
    coffee=at("The coffee was") - CUT,
    every=at("I went every") - 0.05,
    ask=at("I kept meaning") - CUT,
    tomorrow=at("Tomorrow.", 1) - CUT,
    friday=at("Then, one Friday") - CUT,
    lastday=at("Today's my last") - CUT,
    out=at("I was out") - CUT,
    reach=at("She reached") - CUT,
    full=at("It was full") - CUT,
    tags=at("Every half had") - CUT,
    oldest=at("The oldest one") - CUT,
    accident=at("They were never") - CUT,
    share=at("I wanted us") - CUT,
    winter=at("All winter,", 1) - CUT,
    last=at("Then she gave") - CUT,
    whole=at("It wasn't broken.") - CUT,
    so=at("So I broke") - CUT,
    gave=at("and gave her") - 0.05,
    oops4=end("gave her half.") + 0.12,
)
C["endcard"] = end("Oops.", 3) + 0.62
DURATION = round(C["endcard"] + 4.4, 2)
C["duration"] = DURATION
# moments the music and the mix listen for
C["snap0"] = 0.2
C["hook_drops"] = [0.55 + 0.115 * i for i in range(11)]
C["ghost"] = at("now I know") - 0.05
C["snap1"] = at("Oops.") - 0.06
C["slide"] = C["inside"] + 0.45
C["snap_tue"] = at("Broken.", 1) - 0.06
C["snap_wed"] = at("Broken.", 2) - 0.06
C["slams"] = [at("Chocolate chip.") - 0.04, at("Ginger.") - 0.04, at("Oatmeal.") - 0.04]
C["snap2"] = at("Oops.", 1) - 0.06
C["plate_pops"] = [at("carry six plates") + 0.13 * i for i in range(6)]
C["thud"] = end("put down") + 0.02
C["join"] = end("the other half.") + 0.04
C["snap3"] = at("broke it in") - 0.02
C["clink"] = at("Oops.", 3) - 0.12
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
        w = SS.rich_width(txt, size, SS.F_XBOLD) + 90
        with SS.Xf(cv, W2, y, s=lerp(1.25, 1.0, ease_out(clamp(a * 1.6)))):
            cv.drawPath(SS.rrect(-w / 2, -48, w, 96, 48), SS.fill("#0a0c18", 0.7 * a))
            cv.drawPath(SS.rrect(-w / 2, -48, w, 96, 48), SS.stroke(edge, 3, a=0.85 * a))
            SS.rich(cv, txt, -w / 2 + 45, 18, size, col, SS.F_XBOLD, a=a)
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



def rosie(t, **kw):
    d = dict(who="rosie", x=540, y=850, s=2.0, sweater="teal", smile=0.4, flour=1.0)
    d.update(kw)
    return d


def milo(t, **kw):
    d = dict(who="milo", x=540, y=830, s=2.05, smile=0.2)
    d.update(kw)
    return d


def shop(t, hud=None, **kw):
    kw.setdefault("counter_y", 1440)
    return base(B.render_set, hud=hud, **kw)


def top(t, hud=None, **kw):
    return base(B.render_top, hud=hud, **kw)


def street(t, hud=None, **kw):
    return base(B.render_shop, hud=hud, **kw)


def day_chip(text_, t0, t1):
    return chip(lambda tt: text_, a_fn=lambda tt: bump(tt, t0, t0 + 0.15, t1 - 0.1, t1 + 0.05), size=56)


def two_hands(t, ts, kind, seed, y=232, r=62, drop=0.0, give=0.0):
    """both hands on a cookie that breaks at ts (None: it stays whole); drop: the
    right half goes down behind the counter, give: the left half comes towards us"""
    k = ease_out(ramp(t, ts, ts + 0.12)) if ts is not None else 0.0
    sep = 48 * k
    jolt = 10 * math.sin(k * math.pi)
    gx = r * (0.5 if kind == "gman" else 0.92) + 14          # the hands hold the rim
    hl = (-gx - sep, y + 22 - jolt - 20 * give, 0.15, 28)
    hr = (gx + sep + 40 * drop, y + 22 - jolt + 260 * drop, 0.15, lerp(-28, 150, drop))
    rr = r * (1 + 0.16 * give)
    if k <= 0:
        return dict(hl=hl, hr=hr, held=[dict(hand="l", seed=seed, kind=kind, r=r, off=0, ox=gx, oy=-72)])
    return dict(hl=hl, hr=hr, held=[
        dict(hand="l", half=-1, seed=seed, kind=kind, r=rr, off=0, ox=gx, oy=-72, rot=-7 * k),
        dict(hand="r", half=1, seed=seed, kind=kind, r=r, off=0, ox=-gx, oy=-72, rot=7 * k)])


def drop_cookie(cv, t, td, x, y, r, kind, seed, half=-1, rot=0.0, d=0.16):
    """a half lands on the table at td"""
    if t < td - d:
        return
    k = ease_in(ramp(t, td - d, td))
    s = lerp(1.9, 1.0, k)
    B.cookie(cv, x, y - 60 * (1 - k), r * s, kind, seed, half=half, rot=rot + 30 * (1 - k), a=clamp(k * 2))


FIRST = 3          # the seed of the first cookie: the hook, Monday, the oldest tag, the last sign


# ================================================================= the shots
GRID = [(540, 1010, "choc", FIRST)]
for _i, (_x, _y) in enumerate(((205, 700), (540, 700), (875, 700), (205, 1010), (875, 1010), (205, 1320), (540, 1320),
                               (875, 1320), (205, 1630), (540, 1630), (875, 1630))):
    GRID.append((_x, _y, ("ginger", "oat", "sugar", "double", "jam", "sugar", "snow", "oat", "choc", "gman",
                          "double")[_i], 20 + _i))


def h_hook(u, t):
    """the hook: a cookie snaps, a hand takes the other half; a table of halves; where are the others?"""
    ts = C["snap0"]
    cam = cam_path([(0.0, (540, 1000, 2.0)), (0.34, (540, 1000, 2.05)), (1.7, (540, 1000, 1.0)),
                    (C["start"], (540, 990, 1.06))], t)
    cam = shake(cam, t, ts, 16)
    k = ease_out(ramp(t, ts, ts + 0.1))
    away = ease_in(ramp(t, ts + 0.12, ts + 0.62))
    g = ramp(t, C["ghost"], C["ghost"] + 0.35)
    pulse = 0.75 + 0.25 * math.sin(t * 9)

    def items(cv, tt):
        for i, (x, y, kd, sd) in enumerate(GRID):
            if i == 0:
                if t < ts:
                    B.cookie(cv, x, y, 138, kd, sd)
                    continue
                B.cookie(cv, x - 12 * k, y, 138, kd, sd, half=-1, rot=-5 * k)
                B.cookie(cv, x + 16 * k + 900 * away, y - 120 * away, 138, kd, sd, half=1, rot=6 * k + 40 * away)
            else:
                drop_cookie(cv, tt, C["hook_drops"][i - 1], x - 12, y, 138, kd, sd, rot=-5)
            if g > 0 and t > ts:
                B.cookie(cv, x + 22, y, 138, kd, sd, half=1, rot=5, ghost=g * pulse)
        B.crumbs(cv, 540, 1010, 7, t - ts, seed=2, n=26, ground=1150)
    hands = [dict(who="rosie", x=700 + 900 * away, y=1120 - 120 * away, rot=-62, s=0.95, open_k=0.2, flip=True)]
    return top(t, cam=cam, items=[items], hands=hands)


def s_start(u, t):
    """a rainy Monday in November: Milo runs for the bakery"""
    t0, t1 = C["start"], C["oops1"]
    k = ramp(t, t0, t1)
    cam = move((540, 1000, 1.0), (600, 1040, 1.22), t0, t1, t)
    bob = abs(math.sin((t - t0) * 7.5)) * 16
    return street(t, hud=[day_chip("MONDAY  ·  NOV 3", t0, t1)], cam=cam, name="Corner Crumb", weather="rain", front=[
        dict(who="milo", view="back", x=lerp(420, 640, k), y=lerp(1330, 1250, k) - bob, s=lerp(2.1, 1.7, k))])


def s_oops1(u, t):
    """Oops. This one broke. It's on the house."""
    t0, t1 = C["oops1"], C["inside"]
    ts = C["snap1"]
    dr = ease_io(ramp(t, at("This one") + 0.1, at("It's on") + 0.1))
    gv = ease_io(ramp(t, at("It's on") - 0.1, at("the house.") + 0.1))
    cam = shake(move((540, 980, 1.0), (540, 930, 1.12), t0, t1, t), t, ts, 12)
    oh = bump(t, ts, ts + 0.08, at("This one") - 0.2, at("This one"))
    p = rosie(t, smile=lerp(0.2, 0.85, gv), blush=0.3 + 0.4 * gv, brow_up=oh, tilt=5 * gv,
              look=lerp(0.0, 0.7, bump(t, at("broke."), at("broke.") + 0.1, at("It's on") - 0.05, at("It's on"))),
              lookv=lerp(0.6, 0.0, ramp(t, ts, ts + 0.15)),
              mouth=max(said(t, "Oops."), said(t, "This one broke."), said(t, "It's on the house.")),
              **two_hands(t, ts, "choc", FIRST, drop=dr, give=gv))
    return shop(t, hud=[day_chip("MONDAY  ·  NOV 3", t0, t1)], cam=cam, jar_n=0, people=[p],
                fg=[lambda cv, tt: B.crumbs(cv, 540, 1200, 6, tt - ts, seed=4, n=22, ground=1436)])


def s_inside(u, t):
    """inside the bag: half a cookie. Just half."""
    t0, t1 = C["inside"], C["tue"]
    k = ease_out(ramp(t, C["slide"], C["slide"] + 0.35))
    cam = cam_path([(t0, (560, 960, 1.0)), (at("Just half.") - 0.1, (560, 980, 1.06)),
                    (at("Just half.") + 0.25, (640, 1090, 1.6)), (t1, (640, 1090, 1.68))], t)

    def items(cv, tt):
        B.napkin(cv, 640, 1090, 560, rot=8)
        B.cup(cv, 180, 960, 1.05, steam=1.0, t=tt)
        B.cookie(cv, lerp(590, 640, k), lerp(560, 1090, k), 190, "choc", FIRST, half=-1, rot=lerp(-50, -8, k))
        B.bag(cv, 640, 300, 1.35, rot=lerp(158, 176, ramp(tt, t0, C["slide"])))
        for i in range(9):
            q = ease_out(ramp(tt, C["slide"] + 0.02 * i, C["slide"] + 0.45))
            cv.drawCircle(lerp(580, 520 + 40 * i, q), lerp(760, 1230 + 26 * (i % 3), q), 5 + i % 3,
                          SS.fill("#a8682e", q))
    return top(t, cam=cam, items=[items], hands=[
        dict(who="milo", x=lerp(1010, 880, k), y=lerp(1400, 1250, k), rot=-32, s=0.95, open_k=0.5, flip=True)])


def _day(t, t0, t1, ts, chip_, sweater, kind, seed, n, side):
    dr = ease_io(ramp(t, ts + 0.22, ts + 0.6))
    cam = shake(move((540, 980, 1.06), (540, 950, 1.14), t0, t1, t), t, ts, 14)
    p = rosie(t, sweater=sweater, smile=0.6, blush=0.4, brow_up=bump(t, ts, ts + 0.06, ts + 0.4, ts + 0.6), tilt=side * 5,
              look=side * 0.2, **two_hands(t, ts, kind, seed, drop=dr))
    return shop(t, hud=[day_chip(chip_, t0, t1)], cam=cam, jar_n=n, people=[p],
                fg=[lambda cv, tt: B.crumbs(cv, 540, 1200, 6, tt - ts, seed=seed, n=20, ground=1436)])


def s_tue(u, t):
    """Tuesday. Broken."""
    return _day(t, C["tue"], C["wed"], C["snap_tue"], "TUESDAY", "mustard", "double", 21, 1, 1)


def s_wed(u, t):
    """Wednesday. Broken."""
    return _day(t, C["wed"], C["choc"], C["snap_wed"], "WEDNESDAY", "blue", "jam", 22, 2, -1)


FLAV = [("choc", 31, 540, 700), ("ginger", 32, 540, 1010), ("oat", 33, 540, 1320)]
MORE = [("sugar", 34, 190, 850), ("jam", 35, 190, 1170), ("double", 36, 890, 850), ("snow", 37, 890, 1170)]


def s_flavors(u, t):
    """chocolate chip, ginger, oatmeal"""
    t0, t1 = C["choc"], C["always"]
    a, b, c = C["slams"]
    cam = cam_path([(t0, (540, 720, 1.9)), (b - 0.25, (540, 715, 1.95)), (b, (540, 1010, 1.95)),
                    (c - 0.25, (540, 1010, 2.0)), (c, (540, 1320, 1.95)), (t1, (540, 1310, 2.0))], t)
    for s_ in C["slams"]:
        if s_ <= t < s_ + 0.4:
            cam = shake(cam, t, s_, 16, 0.25)

    def items(cv, tt):
        B.napkin(cv, 540, 1010, 1180, rot=0)
        for s_, (kd, sd, x, y) in zip(C["slams"], FLAV):
            drop_cookie(cv, tt, s_, x, y, 150, kd, sd, rot=-6)
    return top(t, cam=cam, items=[items])


def s_always(u, t):
    """always broken, always half: the whole table"""
    t0, t1 = C["always"], C["oops2"]
    cam = cam_path([(t0, (540, 1310, 2.0)), (t0 + 0.45, (540, 1000, 1.0)), (t1, (540, 1000, 1.05))], t)

    def items(cv, tt):
        B.napkin(cv, 540, 1010, 1180, rot=0)
        for kd, sd, x, y in FLAV:
            B.cookie(cv, x, y, 150, kd, sd, half=-1, rot=-6)
        for i, (kd, sd, x, y) in enumerate(MORE):
            drop_cookie(cv, tt, t0 + 0.4 + 0.14 * i, x, y, 150, kd, sd, rot=8 - 5 * i)
    return top(t, cam=cam, items=[items])


def s_oops2(u, t):
    """Oops. Clumsy me. (a gingerbread man, this time)"""
    t0, t1 = C["oops2"], C["thought"]
    ts = C["snap2"]
    dr = ease_io(ramp(t, at("Clumsy me.") + 0.25, end("Clumsy me.") + 0.1))
    cam = shake(move((540, 960, 1.05), (540, 930, 1.16), t0, t1, t), t, ts, 14)
    p = rosie(t, sweater="red", smile=0.85, blush=0.6, tilt=-6, look=0.0,
              mouth=max(said(t, "Oops.", 1), said(t, "Clumsy me.")),
              **two_hands(t, ts, "gman", 41, r=78, drop=dr))
    return shop(t, hud=[day_chip("DECEMBER", t0, t1)], cam=cam, jar_n=28, people=[p],
                fg=[lambda cv, tt: B.crumbs(cv, 540, 1190, 6, tt - ts, seed=9, n=22, ground=1436)])


def s_thought(u, t):
    """the clumsiest baker in the world: Milo with half a gingerbread man"""
    t0, t1 = C["thought"], C["plates"]
    cam = move((540, 960, 1.0), (560, 900, 1.14), t0, t1, t)
    ch = math.sin(t * 11)
    p = milo(t, scarf=1, smile=0.45, look=0.5, lookv=-0.5, tilt=5, brow_up=0.3,
             mouth=0.14 * max(0, ch), hr=(92, 214 + 3 * ch, 0.15, -14),
             held=[dict(hand="r", half=-1, seed=41, kind="gman", r=78, bite=0.0, off=92)])
    return shop(t, bg="door", weather="snow", cam=cam, people=[p])


def _plate(cv, x, y, s, i, t):
    """a plate with something on it"""
    sway = 3 * math.sin(t * 5 + i * 1.3)
    with SS.Xf(cv, x, y, rot=sway * 0.5, s=s):
        if i % 3 == 0:
            cv.drawPath(SS.rrect(-32, -62, 64, 54, 10), SS.fill("#8a5230"))
            cv.drawPath(SS.rrect(-32, -72, 64, 30, 12), SS.fill("#f59ab4"))
            cv.drawCircle(0, -76, 9, SS.fill("#d23b36"))
        elif i % 3 == 1:
            for k in range(3):
                B.cookie(cv, -28 + 28 * k, -26 - (16 if k == 1 else 0), 25, B.ORDER[(i + k) % 9], 60 + i + k,
                         shadow=False)
        else:
            cv.drawPath(SS.poly([(-42, -8), (42, -8), (30, -56), (-34, -40)]), SS.fill("#d9983e"))
            cv.drawPath(SS.poly([(-34, -40), (30, -56), (30, -44), (-36, -28)]), SS.fill("#b83a4a"))
        cv.drawPath(SS.poly([(-64, -12), (64, -12), (34, 10), (-34, 10)]), SS.fill("#ffffff"))
        cv.drawPath(B.ellipse(0, -12, 66, 9), SS.fill("#f4ecdf"))
        cv.drawPath(B.ellipse(0, -12, 66, 9), SS.stroke("#c9bfae", 2))


def s_plates(u, t):
    """but once: six plates at the same time, and not a crumb"""
    t0, t1 = C["plates"], C["coffee"]
    tm = at("and not drop")
    cam = cam_path([(t0, (540, 980, 0.98)), (tm - 0.2, (540, 960, 1.04)), (t1, (540, 920, 1.12))], t)
    held = []
    lean = 5 * math.sin((t - t0) * 3.1) * (1 - ramp(t, tm - 0.4, tm))
    for i in range(6):                   # two towers of three, one on each hand
        sd, lv = (-1, 1)[i % 2], i // 2
        k = ease_out(ramp(t, C["plate_pops"][i] - 0.05, C["plate_pops"][i] + 0.12))
        if k > 0:
            held.append(dict(hand="l" if sd < 0 else "r", off=0, ox=lean * lv * 0.8 - 4 * sd,
                             oy=-92 - 74 * lv - 60 * (1 - k),
                             fn=lambda cv, x, yy, s, i=i, k=k: _plate(cv, x, yy, s * 0.95 * k, i // 2 + i % 2, t)))
    sway = 14 * math.sin((t - t0) * 2.1) * (1 - ramp(t, tm - 0.4, tm))
    p = rosie(t, sweater="green", x=540 + sway, smile=lerp(0.6, 0.95, ramp(t, tm, tm + 0.3)), tilt=-sway * 0.3,
              look=lerp(0.7 * math.sin(t * 2.5), 0.0, ramp(t, tm, tm + 0.2)), brow_up=0.3,
              hl=(-186, 236, 0.9, -4), hr=(186, 236, 0.9, 4), held=held)
    return shop(t, cam=cam, jar_n=44, people=[p])


def s_coffee(u, t):
    """the coffee was terrible"""
    t0, t1 = C["coffee"], C["every"]
    tb = at("terrible.")
    sip = 1 - ramp(t, tb - 0.25, tb)
    cam = shake(move((540, 940, 1.05), (540, 900, 1.16), t0, t1, t), t, tb, 7)
    yuck = ramp(t, tb - 0.1, tb + 0.1)
    p = milo(t, scarf=1, smile=lerp(0.2, -0.9, yuck), eyes_closed=lerp(0.0, 1.0, bump(t, tb, tb + 0.08, t1 - 0.2, t1)),
             brow=-0.6 * yuck, tilt=lerp(0, -8, yuck), look=0.0,
             hr=(lerp(80, 42, sip), lerp(270, 158, sip), 0.3, -40),
             held=[dict(hand="r", off=46, ox=-10, fn=lambda cv, x, y, s: B.cup(cv, x, y + 70 * s, s * 0.6,
                                                                              rot=-14 * sip, steam=1, t=t))])
    return shop(t, bg="door", weather="snow", cam=cam, people=[p])


def s_every(u, t):
    """every morning, all winter long: a counter that runs up while the weather changes"""
    t0, t1 = C["every"], C["ask"]
    k = ramp(t, t0 + 0.05, t1 - 0.35)
    i = min(6, int(k * 7))
    weather = ("rain", "snow", "snow", "sun", "snow", "rain", "snow")[i]
    kind = ("oat", "snow", "gman", "sugar", "ginger", "double", "jam")[i]
    hop = 26 * abs(math.sin(k * 7 * math.pi))
    n = int(round(lerp(1, B.N_DAYS, k)))
    p = milo(t, scarf=1 if i else 0, x=540 + (-1) ** i * 40, y=830 - hop, smile=0.8, tilt=(-1) ** i * 6,
             wet=1.0 if weather == "rain" else 0.0, look=0.0,
             hr=(96, 206, 0.15, -10), held=[dict(hand="r", half=-1, seed=50 + i, kind=kind, r=74, off=90)])
    return shop(t, hud=[chip(lambda tt: "MORNING %d" % n, size=64)], bg="door", weather=weather,
                cam=move((540, 940, 1.06), (540, 930, 1.1), t0, t1, t), people=[p])


def s_ask(u, t):
    """I kept meaning to ask her out"""
    t0, t1 = C["ask"], C["tomorrow"]
    tn = at("Tomorrow,")
    cam = move((540, 940, 1.02), (540, 900, 1.12), t0, t1, t)
    panic = ramp(t, tn - 0.15, tn + 0.05)
    p = milo(t, scarf=1, y=880, smile=lerp(0.5, 0.1, panic), blush=lerp(0.4, 1.0, panic), look=lerp(0.0, -0.9, panic),
             lookv=lerp(0.0, 0.5, panic), brow_up=0.6, tilt=lerp(0, 6, panic), counter=True,
             mouth=max(talk(t, t0 + 0.5, tn - 0.4, amt=0.35), talk(t, tn, t1 - 0.4, amt=0.2)),
             hr=(lerp(150, 60, panic), lerp(330, -52, panic), 0.4, lerp(20, -30, panic)))
    hud = [bubble("Would you maybe\nlike to...", 600, 440, t0 + 0.45, tn - 0.05, size=84),
           bubble("...pass me\na napkin?", 600, 440, tn - 0.02, t1 + 0.1, size=84)]
    return shop(t, hud=hud, bg="door", weather="snow", cam=cam, people=[p])


def s_tomorrow(u, t):
    """Tomorrow. (Rosie, after he's gone; the jar is nearly full)"""
    t0, t1 = C["tomorrow"], C["friday"]
    cam = move((560, 940, 1.08), (640, 900, 1.2), t0, t1, t)
    k = ease_io(ramp(t, t0 + 0.3, t0 + 0.9))
    p = rosie(t, sweater="plum", x=470, smile=lerp(0.6, 0.05, k), turn=lerp(0.0, 0.5, k), look=lerp(-0.2, 1.0, k),
              lookv=lerp(0, -0.1, k), brow=0.6 * k, tilt=4 * k, hl=(-60, 285, 0.4, 60), hr=(60, 290, 0.4, -60))
    return shop(t, cam=cam, jar_n=76, blur_bg=1.4, people=[p])


def s_friday(u, t):
    """one Friday in February there was no oops (and no jar on the shelf)"""
    t0, t1 = C["friday"], C["lastday"]
    cam = move((560, 960, 1.0), (540, 900, 1.12), t0, t1, t)
    p = rosie(t, sweater="teal", smile=-0.1, brow=0.7, look=0.0, lookv=lerp(0.7, 0.2, ramp(t, t0 + 1.4, t1)),
              flour=0.0, hl=(-70, 292, 0.3, 66), hr=(70, 296, 0.3, -66))
    return shop(t, hud=[day_chip("FRIDAY  ·  FEB 27", t0, t1)], cam=cam, blur_bg=1.4, people=[p])


def s_lastday(u, t):
    """Today's my last day."""
    t0, t1 = C["lastday"], C["out"]
    cam = move((540, 880, 1.2), (540, 850, 1.32), t0, t1, t)
    p = rosie(t, sweater="teal", smile=0.15, brow=0.9, look=0.0, lookv=0.05, flour=0.0, tear=0.3,
              tilt=3, mouth=said(t, "Today's my last day.", amt=0.34), hl=(-70, 292, 0.3, 66), hr=(70, 296, 0.3, -66))
    return shop(t, cam=cam, blur_bg=5, people=[p])


def s_out(u, t):
    """I was out of tomorrows."""
    t0, t1 = C["out"], C["reach"]
    cam = move((540, 900, 1.06), (540, 850, 1.3), t0, t1, t)
    p = milo(t, scarf=1, y=850, smile=-0.45, brow=0.9, brow_up=0.4, look=0.0, lookv=lerp(0.0, 0.4, ramp(t, t0 + 0.6, t1)))
    return shop(t, bg="door", weather="rain", cam=cam, people=[p])


def _jar_people(t, **kw):
    return rosie(t, sweater="teal", y=600, flour=0.0, **kw)


def s_reach(u, t):
    """she reached under the counter and put down a big glass jar"""
    t0, t1 = C["reach"], C["full"]
    td = C["thud"]
    down = bump(t, t0 + 0.15, t0 + 0.65, td - 0.75, td - 0.2)
    lift = ease_out(ramp(t, td - 0.8, td - 0.25))
    fall = ease_in(ramp(t, td - 0.2, td))
    jy = lerp(2150, 1330, lift) + 116 * fall
    cam = shake(cam_path([(t0, (540, 980, 1.0)), (td, (540, 1000, 1.0)), (t1, (540, 1040, 1.12))], t), t, td, 24, 0.5)
    p = _jar_people(t, smile=0.3, brow=0.5, lookv=lerp(0.2, 0.6, down), look=0.1, tilt=6 * down)
    p["y"] = 600 + 760 * ease_io(down)

    def item(cv, tt):
        if tt > td - 0.8:
            B.jar(cv, 540, jy, 1.0, t=tt, rattle=max(0.0, 1 - (tt - td) / 0.5) if tt > td else 0.0,
                  glow=0.5 * ramp(tt, td, td + 0.5))
    k = ramp(t, td - 0.8, td - 0.4) * (1 - ramp(t, td + 0.35, td + 0.7))
    if k > 0.5:
        yy = (jy - 330 - p["y"]) / 2.0
        p.update(hl=(-150, yy, 0.7, 60), hr=(150, yy, 0.7, -60))
    return shop(t, cam=cam, blur_bg=3, people=[p], **({"mid": [item]} if lift < 0.97 else {"fg": [item]}))


def s_full(u, t):
    """full of broken cookies. All halves."""
    t0, t1 = C["full"], C["tags"]
    th = at("All halves.")
    cam = cam_path([(t0, (540, 1100, 1.25)), (th - 0.1, (540, 1100, 1.45)), (th + 0.2, (540, 1130, 2.0)),
                    (t1, (540, 1130, 2.12))], t)
    p = _jar_people(t, smile=0.35, brow=0.5, lookv=0.3)
    return shop(t, cam=cam, blur_bg=3, people=[p], items=[lambda cv, tt: B.jar(cv, 540, 1446, 1.0, t=tt, glow=0.5)])


TAGS = [(330, 560, 0, "double", 21, -7), (760, 1030, 3, "gman", 41, 6), (330, 1500, 5, "sugar", 44, -5),
        (760, 1970, 6, "choc", 46, 7)]


def s_tags(u, t):
    """every half had a tag, with a date on it"""
    t0, t1 = C["tags"], C["oldest"]
    k = ramp(t, t0, t1)
    cam = WD.Camera(lerp(470, 620, 0.5 + 0.5 * math.sin(k * 6)), lerp(760, 1900, 0.15 * k + 0.85 * smooth(k)), 1.0)

    def items(cv, tt):
        for i in range(45):              # the pile
            x, y = 40 + 250 * (i % 5) + 90 * B.hash01(i, 3), 150 + 340 * (i // 5) + 120 * B.hash01(i, 4)
            B.cookie(cv, x, y, 150, B.ORDER[i % 12], 300 + i, half=1, rot=360 * B.hash01(i, 5))
        cv.drawRect(SS.skia.Rect.MakeLTRB(-600, -600, 1800, 3400), SS.fill("#2a1408", 0.35))
        for x, y, n, kd, sd, rot in TAGS:
            B.cookie(cv, x + 40, y - 120, 175, kd, sd, half=1, rot=rot * 2)
            B.tag(cv, x, y, 1.5, rot=rot, day=B.TAG_NOTES[n][0], note=B.TAG_NOTES[n][1], string=(x + 70, y - 70))
    return top(t, cam=cam, items=[items])


def s_oldest(u, t):
    """the oldest one: Monday, November third. Rain."""
    t0, t1 = C["oldest"], C["accident"]
    a, b, r0 = at("Monday, November"), end("November third."), at("Rain.", 0)
    cam = cam_path([(t0, (540, 900, 1.0)), (a, (540, 960, 1.12)), (r0, (540, 1000, 1.2)), (t1, (540, 1020, 1.36))], t)

    def items(cv, tt):
        for i in range(16):
            B.cookie(cv, 80 + 300 * (i % 4), 120 + 480 * (i // 4), 150, B.ORDER[i % 12], 340 + i, half=1,
                     rot=360 * B.hash01(i, 7))
        cv.drawRect(SS.skia.Rect.MakeLTRB(-600, -600, 1800, 3400), SS.fill("#2a1408", 0.5))
        B.cookie(cv, 520, 560, 240, "choc", FIRST, half=1, rot=8)
        B.tag(cv, 540, 820, 2.5, rot=-3 + math.sin(tt * 1.5), string=(620, 700), size=62, day="MON · NOV 3", note="Rain.",
              k=ramp(tt, a, b), k2=ramp(tt, r0, r0 + 0.35))
    return top(t, cam=cam, items=[items])


def s_accident(u, t):
    """They were never accidents."""
    t0, t1 = C["accident"], C["share"]
    cam = move((540, 960, 1.06), (540, 900, 1.16), t0, t1, t)
    p = _jar_people(t, smile=0.4, brow=0.6, blush=0.5, look=0.0, mouth=said(t, "They were never accidents.", amt=0.34),
                    lookv=lerp(0.6, 0.0, ramp(t, t0, t0 + 0.4)), tilt=-3)
    return shop(t, cam=cam, blur_bg=4, people=[p], items=[lambda cv, tt: B.jar(cv, 540, 1446, 1.0, t=tt, glow=0.6)])


def s_share(u, t):
    """I wanted us to share every one."""
    t0, t1 = C["share"], C["winter"]
    te = end("share every one.")
    cam = move((540, 640, 1.6), (540, 620, 1.84), t0, t1, t)
    p = _jar_people(t, smile=lerp(0.35, 0.8, ramp(t, te - 0.4, te)), brow=0.8, blush=0.8, look=0.0,
                    mouth=said(t, "I wanted us to share every one.", amt=0.34), tear=0.9,
                    drop=ramp(t, t0 + 0.6, t1), tilt=4)
    return shop(t, cam=cam, blur_bg=7, people=[p], items=[lambda cv, tt: B.jar(cv, 540, 1446, 1.0, t=tt, glow=0.8)])


def render_split(Rr, st, t):
    """two rooms, one cookie: the screen is broken along the cookie's own line"""
    a = B.render_set(Rr, st["left"], t)
    b = B.render_set(Rr, st["right"], t)
    s1 = B.new_surface()
    cv = s1.getCanvas()
    cv.clear(SS.skia.Color4f(0, 0, 0, 1))
    br = B._break(FIRST, 1.0)
    pts = [(W2 + q[0] * 300, B.H / 2 + q[1] * (B.H / 2)) for q in br]
    cv.drawPath(SS.poly([(-10, -10)] + [(pts[0][0], -10)] + pts + [(pts[-1][0], B.H + 10), (-10, B.H + 10)]),
                SS.fill("#ffffff"))
    m = B.to_bgr_float(s1)
    img = a * m + b * (1 - m)
    s2 = B.new_surface()
    c2 = s2.getCanvas()
    c2.clear(SS.skia.Color4f(0, 0, 0, 0))
    p = SS.skia.Path()
    for i, q in enumerate(pts):
        (p.moveTo if i == 0 else p.lineTo)(*q)
    c2.drawPath(p, SS.stroke("#fff2d0", 12))
    j = st["join"]
    gap = lerp(240, 0, j)
    if st["glow"] > 0:
        c2.drawCircle(W2, 1240, 420, SS.fill("#ffd27a", 0.5 * st["glow"], blur=70))
    B.cookie(c2, W2 - gap, 1240, 215, "choc", FIRST, half=-1, rot=-14 * (1 - j))
    B.cookie(c2, W2 + gap, 1240, 215, "choc", FIRST, half=1, rot=14 * (1 - j))
    from toon import over_premul
    img = over_premul(img, B.to_bgra_float(s2))
    return R_._finish(img, dict(flash=st.get("flash", 0)), t, WD.Camera(540, 960, 1.0))


def s_winter(u, t):
    """all winter, she'd been keeping the other half: his mornings, her nights, one cookie"""
    t0, t1 = C["winter"], C["last"]
    j = ease_in(ramp(t, at("keeping the") - 0.2, C["join"]))
    left = dict(bg="door", weather="snow", counter_y=1500, blur_bg=4, cam=WD.Camera(540, 960, 1.0), people=[
        milo(t, scarf=1, x=235, y=760, s=1.7, smile=0.7, turn=0.35, look=0.8, lookv=0.5)])
    right = dict(bg="counter", night=1.0, counter_y=1500, blur_bg=4, jar_n=60, cam=WD.Camera(540, 960, 1.0), people=[
        rosie(t, x=845, y=790, s=1.6, sweater="plum", smile=0.65, turn=-0.35, look=-0.8, lookv=0.5)])
    return dict(set="custom", render=render_split, grade="none", bloom=0.4, left=left, right=right, join=j,
                glow=ramp(t, C["join"] - 0.05, C["join"] + 0.2), flash=flash(t, C["join"], d=0.35, a=0.35))


def s_last(u, t):
    """then she gave me one last cookie"""
    t0, t1 = C["last"], C["whole"]
    k = ease_out(ramp(t, t0, t0 + 0.7))
    cam = move((540, 960, 1.04), (540, 920, 1.14), t0, t1, t)
    d = two_hands(t, None, "choc", 77, y=lerp(400, 240, k), r=88)
    p = rosie(t, sweater="teal", flour=0.0, smile=0.6, brow=0.4, blush=0.5, tear=0.5, look=0.0, **d)
    return shop(t, cam=cam, blur_bg=4, people=[p])


def s_whole(u, t):
    """It wasn't broken."""
    t0, t1 = C["whole"], C["so"]
    cam = cam_path([(t0, (540, 960, 1.2)), (at("broken.", 5), (540, 960, 1.36)), (t1, (540, 960, 1.46))], t)
    g = ramp(t, t0 + 0.2, t0 + 0.7)

    def items(cv, tt):
        cv.drawCircle(540, 960, 520, SS.fill("#ffd27a", 0.5 * g, blur=80))
        B.cookie(cv, 540, 960, 285, "choc", 77)
        q = ramp(tt, end("wasn't broken.") - 0.1, end("wasn't broken.") + 0.45)
        if 0 < q < 1:
            for i, (dx, dy) in enumerate(((-150, -170), (170, -110), (90, 190))):
                R_.star4(cv, 540 + dx, 960 + dy, 60 * math.sin(math.pi * q), "#ffffff", a=0.95)
    return top(t, cam=cam, items=[items], hands=[
        dict(who="rosie", x=250, y=1290, rot=38, s=1.1, open_k=0.4), dict(who="rosie", x=830, y=1290, rot=-38, s=1.1,
                                                                        open_k=0.4, flip=True)])


def s_so(u, t):
    """so I broke it in two"""
    t0, t1 = C["so"], C["gave"]
    ts = C["snap3"]
    cam = shake(move((540, 940, 1.06), (540, 900, 1.16), t0, t1, t), t, ts, 18)
    p = milo(t, scarf=1, y=850, smile=lerp(0.2, 0.8, ramp(t, ts, ts + 0.3)), look=0.0,
             lookv=lerp(0.7, 0.0, ramp(t, ts + 0.1, ts + 0.3)), brow_up=0.4, blush=0.4,
             **two_hands(t, ts, "choc", 77, r=88))
    return shop(t, bg="door", weather="sun", cam=cam, people=[p],
                fg=[lambda cv, tt: B.crumbs(cv, 540, 1180, 7, tt - ts, seed=13, n=30, ground=1436)])


def s_gave(u, t):
    """and gave her half"""
    t0, t1 = C["gave"], C["oops4"]
    k = ease_io(ramp(t, t0, end("gave her half.")))
    cam = move((540, 960, 1.0), (560, 950, 1.1), t0, t1, t)
    x = lerp(470, 640, k)
    return top(t, cam=cam, items=[
        lambda cv, tt: B.napkin(cv, 540, 960, 900, rot=4),
        lambda cv, tt: B.cookie(cv, 300, 1000, 230, "choc", 77, half=-1, rot=-10),
        lambda cv, tt: B.cookie(cv, x, 940, 230, "choc", 77, half=1, rot=6)], hands=[
        dict(who="rosie", x=lerp(1180, 960, k), y=lerp(700, 800, k), rot=-128, s=1.05, open_k=0.5),
        dict(who="milo", x=x + 60, y=1200, rot=-12, s=1.1, open_k=0.3, flip=True)])


def s_oops4(u, t):
    """Oops. (both of them laughing, the halves held up together)"""
    t0, t1 = C["oops4"], C["endcard"]
    tc = C["clink"]
    k = ease_out(ramp(t, t0, tc))
    cam = shake(move((540, 960, 1.04), (540, 940, 1.14), t0, t1, t), t, tc, 8)
    to = at("Oops.", 3)
    a = milo(t, scarf=1, x=275, y=840, s=1.62, turn=0.3, look=0.9, smile=0.9, blush=0.6, tilt=5,
             mouth=said(t, "Oops.", 3), grin=0.6 * ramp(t, end("Oops.", 3), end("Oops.", 3) + 0.15),
             brow_up=bump(t, to, to + 0.1, t1, t1 + 1), hr=(lerp(62, 104, k),
                                                                                    lerp(330, 300, k), 0.15, 26),
             held=[dict(hand="r", half=-1, seed=77, kind="choc", r=92, off=84)])
    laugh = ramp(t, to + 0.1, to + 0.3)
    b = rosie(t, sweater="teal", x=815, y=850, s=1.62, turn=-0.3, look=-0.9, smile=lerp(0.6, 1.0, laugh), blush=0.8,
              flour=0.0, tear=0.8, drop=0.6, tilt=-5, bounce=5 * laugh * math.sin(t * 22),
              eyes_closed=0.9 * laugh, grin=0.9 * laugh, hl=(-lerp(74, 116, k), lerp(330, 294, k), 0.15, -26),
              held=[dict(hand="l", half=1, seed=77, kind="choc", r=92, off=84)])
    hud = []
    if t > tc:
        def spark(cv, tt):
            SS.sparkle_burst(cv, 545, 1140, 190, clamp((tt - tc) / 0.7), n=12, seed=3)
        hud = [spark]
    return shop(t, hud=hud, cam=cam, blur_bg=5, people=[a, b], jar_n=None,
                items=[], counter_y=1500)


def s_end(u, t):
    """a summer evening, a new shop: The Other Half; end card"""
    t0 = C["endcard"]
    cam = cam_path([(t0, (540, 700, 1.5)), (t0 + 1.3, (540, 920, 1.0)), (DURATION, (540, 930, 1.03))], t)

    def inside(cv, tt):
        B.person(cv, 230, 1090, 0.92, dict(who="rosie", sweater="mustard", t=tt, smile=0.9, turn=0.3, look=0.9,
                                           flour=1.0, blush=0.4, hr=(112, 200, 0.15, 30), held=[
                                               dict(hand="r", half=-1, seed=FIRST, kind="choc", r=60)]))
        B.person(cv, 450, 1075, 0.92, dict(who="milo", t=tt + 1, smile=0.9, turn=-0.3, look=-0.9, blush=0.3,
                                           hl=(-112, 210, 0.15, -30), held=[
                                               dict(hand="l", half=1, seed=FIRST, kind="choc", r=60)]))
        B.jar(cv, 636, 1272, 0.32, t=tt, label=False)
    return street(t, cam=cam, name="The Other Half", style="new", weather="eve", inside=[inside])


# =================================================================== overlays
WHITE, YELLOW, RED, PINK, GOLD, BLUE, GREEN = ((255, 255, 255), (255, 214, 77), (255, 70, 90), (255, 150, 200),
                                               (255, 200, 70), (110, 170, 255), (110, 220, 140))


def stamp(t0, t1, text, col=YELLOW, cy=330, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    seq = [("start", s_start), ("oops1", s_oops1), ("inside", s_inside), ("tue", s_tue), ("wed", s_wed),
           ("choc", s_flavors), ("always", s_always), ("oops2", s_oops2), ("thought", s_thought), ("plates", s_plates),
           ("coffee", s_coffee), ("every", s_every), ("ask", s_ask), ("tomorrow", s_tomorrow), ("friday", s_friday),
           ("lastday", s_lastday), ("out", s_out), ("reach", s_reach), ("full", s_full), ("tags", s_tags),
           ("oldest", s_oldest), ("accident", s_accident), ("share", s_share), ("winter", s_winter), ("last", s_last),
           ("whole", s_whole), ("so", s_so), ("gave", s_gave), ("oops4", s_oops4), ("endcard", s_end)]
    shots = [S_(0.0, c["start"], h_hook, h_hook.__doc__)]
    for (k0, fn), nxt in zip(seq, [k for k, _ in seq[1:]] + ["duration"]):
        shots.append(S_(c[k0], c[nxt], fn, fn.__doc__))
    hook = dict(t1=c["start"] + 0.02, lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=68, spans=[("Every cookie she gave me", WHITE)], cx=W2, cy=190,
                               stroke=9)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=128, spans=[("was BROKEN", YELLOW)], cx=W2, cy=310, stroke=11,
                               emoji=("🍪", 100))),
        dict(t=c["ghost"], item=dict(font=E.F_XBOLD, size=84, spans=[("...now I know why.", WHITE)], cx=W2, cy=450,
                                     stroke=10)),
    ])
    overlays = [
        stamp(at("Oops.") - 0.04, at("This one") - 0.02, "OOPS.", col=YELLOW, size=170, emoji=("🫢", 120)),
        stamp(at("on the house.") - 0.05, c["inside"], "ON THE HOUSE", col=WHITE, size=110, emoji=("🍪", 90)),
        stamp(at("Just half.") - 0.02, c["tue"], "JUST HALF", col=YELLOW, size=140, emoji=("🤨", 110)),
        stamp(at("Broken.", 1) - 0.02, c["wed"], "BROKEN", col=RED, size=140),
        stamp(at("Broken.", 2) - 0.02, c["choc"], "BROKEN", col=RED, size=160),
        stamp(c["slams"][0], c["slams"][1] - 0.15, "CHOCOLATE CHIP", col=WHITE, size=96),
        stamp(c["slams"][1], c["slams"][2] - 0.15, "GINGER", col=WHITE, size=110),
        stamp(c["slams"][2], c["always"], "OATMEAL", col=WHITE, size=110),
        stamp(at("Always broken.") + 0.1, at("Always half.") - 0.03, "ALWAYS BROKEN", col=RED, size=108),
        stamp(at("Always half.") - 0.02, c["oops2"], "ALWAYS HALF", col=YELLOW, size=120, emoji=("🌗", 96)),
        stamp(at("Oops.", 1) - 0.04, at("Clumsy me.") - 0.02, "OOPS.", col=YELLOW, size=170, emoji=("🫢", 120)),
        stamp(at("Clumsy me.") - 0.02, c["thought"], "CLUMSY ME", col=WHITE, size=120, emoji=("🙈", 100)),
        stamp(at("the clumsiest") - 0.05, c["plates"], "CLUMSIEST BAKER EVER", col=WHITE, size=70, emoji=("😅", 64)),
        stamp(at("six plates") - 0.03, at("and not drop") - 0.05, "6 PLATES", col=YELLOW, size=140, emoji=("👀", 110)),
        stamp(at("not drop") - 0.05, c["coffee"], "0 CRUMBS", col=RED, size=140, emoji=("🤔", 110)),
        stamp(at("terrible.") - 0.03, c["every"], "TERRIBLE", col=RED, size=140, emoji=("🤢", 110)),
        stamp(at("all winter") - 0.03, c["ask"], "ALL WINTER LONG", col=WHITE, size=92, emoji=("❄️", 80)),
        stamp(at("Tomorrow.", 1) - 0.03, c["friday"], "TOMORROW...", col=WHITE, size=120),
        stamp(at("no oops.") - 0.03, c["lastday"], "NO OOPS", col=YELLOW, size=150),
        stamp(at("my last day.") + 0.1, c["out"], "HER LAST DAY", col=RED, size=116, emoji=("💔", 96)),
        stamp(at("out of tomorrows.") - 0.03, c["reach"], "OUT OF TOMORROWS", col=WHITE, size=88),
        stamp(at("All halves.") - 0.03, c["tags"], "ALL HALVES", col=YELLOW, size=130, emoji=("😳", 104)),
        stamp(at("The oldest") - 0.02, at("Monday, November") - 0.05, "THE OLDEST ONE", col=WHITE, size=100),
        stamp(at("never accidents.") - 0.03, c["share"], "NEVER ACCIDENTS", col=YELLOW, size=94, emoji=("🥹", 82)),
        stamp(c["join"], c["last"], "THE OTHER HALF", col=YELLOW, size=94, emoji=("❤️", 80)),
        stamp(at("wasn't broken.") - 0.03, c["so"], "NOT BROKEN", col=YELLOW, size=130, emoji=("🍪", 104)),
        stamp(at("Oops.", 3) - 0.03, c["endcard"], "OOPS.", col=YELLOW, size=180, emoji=("❤️", 130)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.7, item=dict(font=E.F_XBOLD, size=92, text="The Broken Cookies", cx=W2, cy=215, stroke=8,
                                   fill=YELLOW, emoji=("🍪", 84))),
        dict(t=t0 + 0.9, item=dict(font=E.F_XBOLD, size=56, text="80 mornings. 80 other halves.", cx=W2, cy=325,
                                   stroke=6, fill=WHITE)),
        dict(t=t0 + 1.6, item=dict(font=E.F_XBOLD, size=58, text="Who gets your other half?", cx=W2, cy=1690, stroke=6,
                                   fill=WHITE, emoji=("👇", 54))),
    ])
    mute = [(0.0, c["start"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=mute)


EDIT = build()
