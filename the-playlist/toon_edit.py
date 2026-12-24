"""The Playlist: a one-off 2D animated short in the style of The Umbrella Girl
and the films after it (see README.md for the list).

Every frame is drawn in code (tools/toon_playlist.py, on top of the renderer, the
faces and the hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Cleo)
  HOOK      Songs drop into a playlist, one after another: "Someone kept adding
            songs to my playlist... then I noticed the pattern."
  APRIL     One new song every school day at 7:59, added by "guest".  It isn't
            her best friend, it isn't her brother, and the songs are good.
  DAY 22    The new song is called "?".  She reads only the first letters:
            WILL YOU GO TO PROM - WITH ME - ?
  WHO       Nobody signed it.  Then she reads the first word again: WILL.
            He signed it with the first four songs.  Three more are directions:
            Two Rows Behind.  Over Your Shoulder.  If You Turn Around.
  ANSWER    She turns around.  "Hi."  She adds three songs of her own: Y, E, S.
  END CARD  The prom, one pair of earbuds.

Hidden clues, for rewatchers
  * the first four songs, W I L L, are on screen by 0:13
  * Will is two rows behind her, over her shoulder, in every classroom shot
  * his phone is out every time a song lands
  * the prom poster hangs on the wall from the first of April
  * April 2026 has 22 school days; 21 letters and a question mark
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
import toon_playlist as B  # noqa: E402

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
    start=at("It started") - CUT,
    one=at("One new song.") - CUT,
    more=at("The next day,") - CUT,
    every=at("One new song,", 1) - CUT,
    clock=at("Always at seven") - CUT,
    dee=at("I asked my best") - CUT,
    max=at("I asked my little") - CUT,
    good=at("The worst part?") - CUT,
    dance=at("By week three,") - CUT,
    last=at("Then, on the last") - CUT,
    qmark=at("the new song had") - CUT,
    scroll=at("So I scrolled") - CUT,
    read=at("And I read only") - CUT,
    spell=at("Will... you...") - 0.16,
    scream=at("I screamed.") - CUT,
    who=at("But who?") - CUT,
    again=at("Then I read") - CUT,
    quiet=at("The quiet boy") - CUT,
    dirs=at("And three of") - CUT,
    turn=at("So I turned") - CUT,
    hi=end("turned around.") + 0.3,
    word=at("I didn't say") - CUT,
    reply=end("of my own.") + 0.22,
    yes=at("Yes.") - 0.14,
)
C["endcard"] = end("Yes.") + 0.42
DURATION = round(C["endcard"] + 4.3, 2)
C["duration"] = DURATION
# moments the music and the mix listen for
C["hook_rows"] = [-0.3 + 0.122 * i for i in range(22)]
C["blocks"] = [at("the pattern.") - 0.05 + 0.055 * i for i in range(9)]
C["row1"] = at("One new song.") + 0.12
C["rows3"] = [at("another one.") + 0.05, at("And another.") + 0.25, at("And another.", 1) + 0.25]
C["run"] = [C["every"] + 0.1 + 0.235 * i for i in range(10)]
C["ping"] = [C["start"] + 1.15, C["clock"] + 1.75, C["last"] + 0.85]
C["qrow"] = at("had no name.") + 0.1
C["words"] = [at("Will... you..."), at("you... go..."), at("go... to..."), at("to... prom?"), at("prom? With"), at("With me?")]
C["will"] = at("Will. The")
C["foc"] = [at("Two Rows Behind."), at("Over Your Shoulder."), at("If You Turn")]
C["yes3"] = [C["reply"] + 0.12 + 0.44 * i for i in range(3)]
C["taps"] = [at("added three") + 0.05, at("three songs of") + 0.15, at("of my own.") + 0.2]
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




def cleo(t, **kw):
    d = dict(x=430, y=870, s=2.0, smile=0.3, phones=1, outfit="lilac")
    d.update(kw)
    return d


def hold(t, buzz=None, x=56, y=236, glow=0.0, case=B.MINT):
    """her phone in her right hand, the other hand under it"""
    sh = 0.0
    if buzz is not None and buzz <= t < buzz + 0.5:
        sh = 5 * math.sin(t * 90) * (1 - (t - buzz) / 0.5)
    g = max(glow, bump(t, buzz, buzz + 0.1, buzz + 0.6, buzz + 1.2)) if buzz is not None else glow
    return dict(hl=(-52, 306, 0.3, 42), hr=(x + sh, y, 0.15, -14),
                held=[dict(hand="r", off=58, fn=lambda cv, xx, yy, s: B.small_phone(cv, xx, yy, s, rot=-6, col=case, glow=g))])


def will(t, tap=None, **kw):
    """Will at his desk two rows back, phone in his hand; tap: he presses "add" """
    b = 0.0
    if tap is not None:
        b = 10 * bump(t, tap - 0.12, tap - 0.02, tap + 0.02, tap + 0.14)
    d = dict(smile=0.15, neck_phones=1, lookv=0.75, look=-0.1, outfit="navy", hl=(-60, 300, 0.3, 40), hr=(36, 246 + b, 0.15, -14),
             held=[dict(hand="r", off=58, fn=lambda cv, x, y, s: B.small_phone(cv, x, y, s, rot=-6))])
    d.update(kw)
    return d


def klass(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    return base(B.render_class, hud=hud, **kw)


def place(t, hud=None, **kw):
    return base(B.render_place, hud=hud, **kw)


def stamps_on(t):
    """0..1: big words are on the screen (the list goes darker behind them)"""
    return max([bump(t, o["t0"] - 0.02, o["t0"] + 0.1, o["t1"] - 0.15, o["t1"] + 0.05) for o in EDIT.overlays] or [0.0])


def shade_hud(top=0.0, y=560, bottom=1.0):
    """the list goes dark behind the big words (top, down to y) and behind the captions"""
    def f(cv, t):
        k = max(top(t) if callable(top) else top, stamps_on(t) if y == 560 else 0.0)
        if k > 0:
            cv.drawRect(SS.skia.Rect.MakeLTRB(0, 0, 1080, y), SS.fill("#000", shader=SS.lin((0, 0), (0, y), [
                (0.05, 0.03, 0.12, 0.92 * k), (0.05, 0.03, 0.12, 0.84 * k), (0.05, 0.03, 0.12, 0.0)], [0, 0.72, 1])))
        if bottom:
            cv.drawRect(SS.skia.Rect.MakeLTRB(0, 1440, 1080, 1760), SS.fill("#000", shader=SS.lin((0, 1440), (0, 1760), [
                (0.05, 0.03, 0.12, 0.0), (0.05, 0.03, 0.12, 0.8), (0.05, 0.03, 0.12, 0.8), (0.05, 0.03, 0.12, 0.0)], [0, 0.32, 0.7, 1])))
    return f


def screen(t, app, hud=None, dark=None, **kw):
    return base(B.render_phone, hud=[dark or shade_hud()] + (hud or []), app=app, **kw)


def day_chip(txt, t0, t1, size=56):
    return chip(lambda tt: txt, a_fn=lambda tt: bump(tt, t0, t0 + 0.15, t1 - 0.1, t1 + 0.05), size=size)


def landed(times):
    """row(i) for a list of landing times: 0 before, 1 when it has landed, growing after"""
    def row(i, t):
        if i >= len(times) or times[i] is None:
            return 9.0
        return max(0.0, (t - times[i]) / 0.22)
    return row


# ================================================================= the shots
def h_hook(u, t):
    """the hook: songs drop into the list, one after another; then "?" blocks hide a pattern"""
    ts, bl = C["hook_rows"], C["blocks"]
    n = sum(1 for x in ts if x <= t)
    row = landed(ts)
    k = clamp((t - ts[0]) / 0.122 / 21)
    sc = B.ROW * max(0.0, lerp(0, 22, k) - 6.6) * smooth(clamp(k * 1.6)) if k < 1 else B.ROW * 15.4
    p = ramp(t, bl[0] - 0.25, bl[-1])
    cam = cam_lerp((540, 700, 1.12), (430, 900, 1.42), ease_io(p))
    for x in bl[:1]:
        cam = shake(cam, t, x, 10)
    app = dict(n=max(1, n), scroll=sc, row=lambda i: row(i, t), dim=0.55 * p,
               hide=lambda i: ramp(t, bl[i - 13], bl[i - 13] + 0.14) if 13 <= i < 22 else 0.0)
    dk = shade_hud(top=1.0, y=lerp(520, 840, ease_io(ramp(t, at("then I noticed") - 0.2, at("then I noticed") + 0.1))), bottom=0)
    return screen(t, app, cam=cam, dark=dk)


def s_start(u, t):
    """the first of April: Cleo by the window, Will two rows behind her"""
    t0, t1 = C["start"], C["one"]
    pg = C["ping"][0]
    cam = move((560, 940, 1.0), (520, 920, 1.12), t0, t1, t)
    k = ramp(t, pg, pg + 0.25)
    return klass(t, cam=cam, hud=[day_chip("WED  ·  APRIL 1", t0, t1)],
                 cleo=cleo(t, smile=0.25, look=lerp(-0.7, 0.2, k), lookv=lerp(0.0, 0.75, k), turn=lerp(-0.4, 0.0, k),
                           brow_up=0.6 * bump(t, pg, pg + 0.15, t1, t1 + 1), **hold(t, buzz=pg)),
                 will=will(t, tap=pg - 0.12))


def s_one(u, t):
    """one new song, added by a guest"""
    t0, t1 = C["one"], C["more"]
    r, g = C["row1"], at("Added by:")
    cam = cam_path([(t0, (540, 900, 1.05)), (g - 0.1, (540, 850, 1.12)), (g + 0.35, (450, 690, 1.75)), (t1, (450, 690, 1.85))], t)
    row = landed([r])
    return screen(t, dict(n=1, row=lambda i: row(i, t), focus=lambda i: 0.9 * bump(t, g, g + 0.2, t1, t1 + 1)), cam=cam,
                  hud=[day_chip("DAY 1", t0, t1)])


def s_more(u, t):
    """another one.  And another.  And another.  (W, I, L, L)"""
    t0, t1 = C["more"], C["every"]
    ts = C["rows3"]
    row = landed([None] + ts)
    cam = cam_path([(t0, (500, 780, 1.34)), (t1, (470, 830, 1.48))], t)
    for x in ts:
        cam = shake(cam, t, x + 0.2, 8, 0.25)
    n = 1 + sum(1 for x in ts if x <= t)
    hud = [day_chip("DAY %d" % (i + 2), a, b) for i, (a, b) in enumerate(zip(ts, ts[1:] + [t1]))]
    return screen(t, dict(n=n, row=lambda i: row(i, t)), cam=cam, hud=hud)


def s_every(u, t):
    """one new song, every single school day: the list runs down the screen"""
    t0, t1 = C["every"], C["clock"]
    ts = [None] * 4 + C["run"]
    row = landed(ts)
    n = 4 + sum(1 for x in C["run"] if x <= t)
    k = clamp((t - C["run"][0]) / (C["run"][-1] - C["run"][0]))
    sc = B.ROW * max(0.0, lerp(4, 14, k) - 7.5)
    cam = move((540, 930, 1.12), (510, 1000, 1.24), t0, t1, t)
    return screen(t, dict(n=n, scroll=sc, row=lambda i: row(i, t)), cam=cam,
                  hud=[chip(lambda tt: "DAY %d" % n, size=64)])


def s_clock(u, t):
    """always at 7:59: the clock, the ping, and somebody behind her with a phone in his hand"""
    t0, t1 = C["clock"], C["dee"]
    pg = C["ping"][1]
    tk = at("seven fifty-nine.") - 0.05
    cam = cam_path([(t0, (570, 190, 4.2)), (pg - 0.7, (570, 190, 4.5)), (pg - 0.1, (560, 900, 1.06)), (t1, (560, 900, 1.12))], t)
    return klass(t, cam=cam, hm=(7, 59) if t >= tk else (7, 58), sec=round((t - tk) * 6) % 60 if t < tk else round((t - tk) * 6), cleo=cleo(t, outfit="denim", look=0.1, lookv=0.6, smile=0.55 * ramp(t, pg, pg + 0.3),
                                       brow_up=0.6 * ramp(t, pg, pg + 0.15), **hold(t, buzz=pg)),
                 will=will(t, tap=pg - 0.1, outfit="green", look=-0.5, lookv=lerp(0.7, 0.1, ramp(t, pg, pg + 0.3))))


def s_dee(u, t):
    """suspect one: Dee, by the lockers"""
    t0, t1 = C["dee"], C["max"]
    tn = at("Not me.")
    cam = move((540, 930, 1.0), (540, 880, 1.12), t0, t1, t)
    sh = ramp(t, tn - 0.05, tn + 0.15)
    p = dict(who="dee", x=540, y=860, s=2.15, bot=600, smile=0.45, turn=0.16 * math.sin((t - tn) * 9) * bump(t, tn, tn + 0.1, tn + 0.6, tn + 0.9),
             brow_up=0.7 * sh, look=0.0, tilt=5 * ramp(t, at("I only listen"), at("I only listen") + 0.3),
             mouth=max(said(t, "Not me."), said(t, "I only listen to podcasts.")),
             hl=(lerp(-118, -190, sh), lerp(420, 250, sh), lerp(.3, 0.9, sh), lerp(160, -24, sh)),
             hr=(lerp(118, 190, sh), lerp(420, 250, sh), lerp(.3, 0.9, sh), lerp(-160, 24, sh)))
    return place(t, bg="hall", cam=cam, people=[p], hud=[day_chip("SUSPECT #1:  DEE", t0, tn)])


def s_max(u, t):
    """suspect two: Max, eight, over his cereal"""
    t0, t1 = C["max"], C["good"]
    tn = at("You have a")
    cam = move((540, 960, 1.0), (520, 940, 1.14), t0, t1, t)
    p = dict(who="max", x=500, y=870, s=2.5, bot=560, smile=0.2, arms="side", look=0.0, lookv=lerp(0.6, 0.0, ramp(t, tn - 0.3, tn - 0.1)),
             brow_up=0.9 * ramp(t, tn - 0.2, tn), tilt=-6 * ramp(t, tn, tn + 0.3), mouth=said(t, "You have a playlist?"),
             grin=0.8 * ramp(t, end("a playlist?") + 0.03, end("a playlist?") + 0.15),
             pal_over=dict(skin="#a56a48", skin_sh="#85502f", skin_dk="#6b3e24"))
    return place(t, bg="kitchen", cam=cam, people=[p], hud=[day_chip("SUSPECT #2:  MAX", t0, tn)],
                 fg=[lambda cv, tt: (B.table(cv, 1430), B.cereal(cv, 500, 1396, 1.25, tt))])


def s_good(u, t):
    """the songs were really good; behind her, somebody looks up to see if she likes it"""
    t0, t1 = C["good"], C["dance"]
    k = ramp(t, at("The songs were"), at("really good."))
    cam = move((520, 930, 1.06), (520, 900, 1.2), t0, t1, t)
    nod = 7 * math.sin((t - t0) * 7.4) * k
    return klass(t, cam=cam, cleo=cleo(t, outfit="stripe", smile=lerp(-0.1, 0.95, k), grin=0.75 * k, eyes_closed=ramp(t, at("really good.") - 0.2, at("really good.")),
                                       tilt=nod, bounce=5 * math.sin((t - t0) * 14.8) * k, blush=0.5 * k, **hold(t)),
                 will=will(t, outfit="navy", look=-0.9, lookv=0.1, smile=0.9 * k),
                 fg=[lambda cv, tt: B.notes(cv, tt, 430, 640, n=8, a=k)])


def s_dance(u, t):
    """week three: dancing at the bus stop in a yellow raincoat"""
    t0, t1 = C["dance"], C["last"]
    b = (t - t0) * 2 * math.pi * 1.95
    q = math.sin(b / 2)
    cam = move((540, 960, 1.0), (540, 920, 1.1), t0, t1, t)
    p = dict(who="cleo", x=530 + 46 * q, y=880, s=1.85, bot=700, phones=1, outfit="raincoat", smile=0.95, grin=0.9, eyes_closed=1.0,
             behind=lambda cv, tt: B.notes(cv, tt, 530, 900, n=10, spread=470, rise=480),
             tilt=9 * q, sway=1.5 * q, bounce=-26 * abs(math.sin(b / 2)), blush=0.5,
             hl=(-186 - 10 * q, 150 - 100 * q, 0.7, -20 - 14 * q), hr=(186 - 10 * q, 150 + 100 * q, 0.7, 20 - 14 * q))
    return place(t, bg="bus", cam=cam, blur_bg=4, people=[p], hud=[day_chip("WEEK 3", t0, t1)],
                 fg=[lambda cv, tt: B.shelter(cv, tt)])


def s_last(u, t):
    """the last day of April, 7:59"""
    t0, t1 = C["last"], C["qmark"]
    pg = C["ping"][2]
    cam = move((560, 930, 1.04), (530, 900, 1.16), t0, t1, t)
    return klass(t, cam=cam, hud=[day_chip("THU  ·  APRIL 30", t0, t1)],
                 cleo=cleo(t, outfit="coral", smile=0.7, look=0.1, lookv=0.7, brow_up=0.5, **hold(t, buzz=pg)),
                 will=will(t, tap=pg - 0.1, outfit="navy", blush=0.9, look=-0.6, lookv=0.2, smile=-0.2, brow=0.6))


END_SC = B.ROW * 14.2


def s_qmark(u, t):
    """song 22 has no name: just a question mark"""
    t0, t1 = C["qmark"], C["scroll"]
    r, q = C["qrow"], at("Just a question")
    row = landed([None] * 21 + [r])
    yy = B.to_world(0, B.TOP + B.ROW * 21 + 70 - END_SC)[1]
    cam = cam_path([(t0, (530, 1190, 1.12)), (q - 0.1, (530, 1220, 1.2)), (q + 0.3, (330, yy, 2.5)), (t1, (330, yy, 2.75))], t)
    return screen(t, dict(n=22 if t >= r else 21, scroll=END_SC, row=lambda i: row(i, t),
                          lit=lambda i: ramp(t, q, q + 0.2) if i == 21 else 0.0), cam=cam, outfit="coral",
                  hud=[day_chip("DAY 22", t0, q)])


def s_scroll(u, t):
    """scrolling back up to the very first song"""
    t0, t1 = C["scroll"], C["read"]
    a, b = t0 + 0.2, at("first song.") + 0.1
    marks = [END_SC, END_SC * 0.62, END_SC * 0.26, 0.0]      # three swipes
    d = (b - a) / 3
    sc, sw = END_SC, 1.0
    for i in range(3):
        if t >= a + d * i:
            k = ramp(t, a + d * i, a + d * (i + 0.95))
            sc = lerp(marks[i], marks[i + 1], ease_out(k))
            sw = k
    cam = move((540, 960, 1.14), (520, 900, 1.2), t0, t1, t)
    ty = lerp(820, 1500, ease_out(clamp(sw * 1.5))) if t < b else 1560
    away = ramp(t, b, b + 0.3)
    return screen(t, dict(n=22, scroll=sc, focus=lambda i: ramp(t, b - 0.05, b + 0.15) if i == 0 else 0.0), cam=cam, outfit="coral",
                  thumb=(770 + 500 * away, ty + 500 * away, 1.0 if sw < 0.6 else 0.2))


SPX, SPY, SPZ = 505, 596, 1.3                               # the camera while she spells


def s_read(u, t):
    """only the first letters: everything else goes dim"""
    t0, t1 = C["read"], C["spell"]
    tl = at("the first letters.")
    k = ramp(t, tl, tl + 0.5)
    cam = move((520, 900, 1.2), (SPX, SPY, SPZ), t0 + 0.2, t1 - 0.2, t)
    return screen(t, dict(n=22, scroll=0, dim=ease_io(k)), cam=cam, outfit="coral")


LINES = [("WILL YOU", 330, 178, B.YELLOW), ("GO TO", 508, 178, B.YELLOW), ("PROM?", 686, 178, B.YELLOW), ("WITH ME?", 836, 122, "#ffffff")]
WORDPOS = [(0, 0, 4), (4, 5, 3), (7, 0, 2), (9, 3, 2), (11, 0, 4), (15, 0, 6)]      # first song, place in its line, letters
WLINE = [0, 0, 1, 1, 2, 3]


def _slots():
    """where every one of the 21 letters ends up on the screen"""
    out = []
    for w, (i0, pos, n) in enumerate(WORDPOS):
        txt, y, size, col = LINES[WLINE[w]]
        f = R_._font(B.F_XBOLD, size)
        x0 = W2 - f.measureText(txt) / 2
        js = list(range(pos, pos + n))
        if w == 5:
            js = [0, 1, 2, 3, 5, 6]
        for q, j in enumerate(js):
            out.append((i0 + q, x0 + f.measureText(txt[:j]) + f.measureText(txt[j]) / 2, y, size, col, txt[j], w, q))
    return out


SLOTS = _slots()


def letter_time(w, q):
    return C["words"][w] - 0.1 + (0.075 if w < 5 else 0.06) * q


def spell_scroll(t):
    sc = 0.0
    for w in range(1, 6):
        i0 = WORDPOS[w][0]
        a = letter_time(w, 0) - 0.3
        sc = lerp(sc, B.ROW * i0, ease_io(ramp(t, a, a + 0.26)))
    return sc


def spell_hud(cv, t):
    k0 = ramp(t, C["spell"] - 0.1, C["spell"] + 0.25)
    cv.drawRect(SS.skia.Rect.MakeLTRB(0, 0, 1080, 1010), SS.fill("#000", shader=SS.lin((0, 0), (0, 1010), [
        (0.05, 0.03, 0.12, 0.93 * k0), (0.05, 0.03, 0.12, 0.9 * k0), (0.05, 0.03, 0.12, 0.0)], [0, 0.84, 1])))
    for i, x, y, size, col, ch, w, q in SLOTS:
        a = letter_time(w, q)
        if t < a:
            continue
        lx, ly = B.to_world(*B.letter_xy(i, spell_scroll(a)))
        sx, sy = (lx - SPX) * SPZ + 540, (ly - SPY) * SPZ + 960
        e = ease_io(ramp(t, a, a + 0.24))
        px, py = lerp(sx, x, e), lerp(sy + 20, y, e) - 60 * math.sin(math.pi * e)
        pop = 1 + 0.22 * bump(t, a + 0.2, a + 0.27, a + 0.29, a + 0.45)
        sz = lerp(70, size, e) * pop
        B.text(cv, ch, px, py, B.F_XBOLD, sz, "#120a24", outline="#120a24", ow=16)
        B.text(cv, ch, px, py, B.F_XBOLD, sz, col)
    for ln, tq in ((2, end("prom? With") - 0.75 + 0.0), (3, end("With me?") - 0.2)):       # the question marks
        txt, y, size, col = LINES[ln]
        tq = (C["words"][4] + 0.42) if ln == 2 else C["words"][5] + 0.42
        k = ramp(t, tq, tq + 0.14)
        if k > 0:
            f = R_._font(B.F_XBOLD, size)
            x = W2 - f.measureText(txt) / 2 + f.measureText(txt[:-1]) + f.measureText("?") / 2
            s_ = lerp(2.0, 1.0, ease_out(k))
            with SS.Xf(cv, x, y - size * 0.35, s=s_):
                B.text(cv, "?", 0, size * 0.35, B.F_XBOLD, size, "#120a24", outline="#120a24", ow=16)
                B.text(cv, "?", 0, size * 0.35, B.F_XBOLD, size, B.CORAL if ln == 2 else col)


def s_spell(u, t):
    """the first letters fly out of the list: WILL YOU / GO TO / PROM? / WITH ME?"""
    cam = WD.Camera(SPX, SPY, SPZ)
    cam = shake(cam, t, C["words"][4] + 0.42, 16)
    lt = {i: letter_time(w, q) for i, _, _, _, _, _, w, q in SLOTS}
    return screen(t, dict(n=22, scroll=spell_scroll(t), dim=1.0, lit=lambda i: ramp(t, lt.get(i, 1e9) - 0.04, lt.get(i, 1e9) + 0.12)),
                  cam=cam, outfit="coral", dark=spell_hud)


def scream_bubble(cv, t):
    a = at("On the inside.") - 0.02
    k = ramp(t, C["scream"] + 0.15, C["scream"] + 0.3)
    if k <= 0:
        return
    j = 5
    with SS.Xf(cv, 700 + j * math.sin(t * 71), 470 + j * math.sin(t * 57), s=lerp(0.4, 1.18, ease_out(k)), rot=2 * math.sin(t * 40)):
        pts = []
        for i in range(28):
            r_ = 1.0 if i % 2 else 0.8
            an = i * math.pi / 14
            pts.append((290 * r_ * math.cos(an), 150 * r_ * math.sin(an)))
        cv.drawPath(SS.poly([(-120, 90), (-60, 120), (-190, 230)]), SS.fill("#ffffff"))
        cv.drawPath(SS.poly(pts), SS.fill("#ffffff"))
        B.text(cv, "AAAAAAAH!", 0, 26, B.F_XBOLD, 76, "#e0483a")


def s_scream(u, t):
    """she screams, on the inside: it's history class"""
    t0, t1 = C["scream"], C["who"]
    ti, tc = at("On the inside."), at("I was in history")
    cam = cam_path([(t0, (440, 800, 1.7)), (ti, (440, 800, 1.9)), (tc - 0.1, (440, 810, 1.95)), (tc + 0.4, (540, 930, 1.06)),
                    (t1, (540, 930, 1.1))], t)
    if t < ti:
        cam = shake(cam, t, t0 + 0.12, 26, 0.9)
    q = ramp(t, tc, tc + 0.3)
    return klass(t, cam=cam, hud=[scream_bubble] if t < tc else None,
                 cleo=cleo(t, outfit="coral", smile=lerp(-0.6, 0.3, q), brow_up=1.0, eyes_wide=1.0, blink=0.0, look=lerp(0, -0.6, q), blush=0.8,
                           x=430 + (3 * math.sin(t * 70) if t < tc else 0), **hold(t)),
                 will=will(t, outfit="navy", look=-0.9, lookv=0.0, blush=1.0, brow=0.8, brow_up=0.8))


def s_who(u, t):
    """but who?  She looks left, she looks right; behind her a notebook goes up"""
    t0, t1 = C["who"], C["again"]
    k = ramp(t, t0 + 0.55, t0 + 0.8)
    k2 = ramp(t, t0 + 1.45, t0 + 1.7)
    lk = lerp(lerp(-0.9, 0.9, k), 0.0, k2)
    cam = move((520, 930, 1.12), (560, 910, 1.2), t0, t1, t)
    hide = ease_out(ramp(t, t0 + 0.5, t0 + 0.72))
    return klass(t, cam=cam, cleo=cleo(t, outfit="coral", smile=-0.15, brow=0.35, brow_up=0.5, look=lk, turn=lk * 0.75, tilt=lk * 4,
                                       lookv=0.7 * k2, sway=-0.4 * lk, **hold(t)),
                 will=will(t, outfit="navy", look=-0.5, lookv=0.0, blush=1.0, brow=0.7, hl=None, hr=(20, 300, 0.2, 0), held=[]),
                 focus=0.12, will_items=[lambda cv, tt: B.notebook(cv, 836, lerp(1240, 846, hide), 1.0, rot=3)])


def s_again(u, t):
    """the first word again: W, I, L, L"""
    t0, t1 = C["again"], C["quiet"]
    tw = C["will"]
    tf = at("the first word")
    cam = cam_path([(t0, (505, 760, 1.36)), (tw - 0.1, (430, 790, 1.6)), (tw + 0.25, (430, 800, 1.72)), (t1, (430, 800, 1.8))], t)
    cam = shake(cam, t, tw, 18)
    lit = lambda i: ramp(t, tf + 0.12 * i, tf + 0.12 * i + 0.15) if i < 4 else 0.0  # noqa: E731
    return screen(t, dict(n=22, scroll=0, dim=ramp(t, t0, t0 + 0.4), lit=lit, focus=lambda i: 0.8 * ramp(t, tw, tw + 0.15) if i < 4 else 0.0),
                  cam=cam, outfit="coral")


def s_quiet(u, t):
    """Will, the quiet boy from history: the focus goes past her shoulder to him"""
    t0, t1 = C["quiet"], C["dirs"]
    ts = at("He'd signed it")
    f = ease_io(ramp(t, t0, t0 + 0.55))
    cam = cam_path([(t0, (560, 900, 1.2)), (t0 + 0.65, (810, 850, 1.85)), (ts, (820, 850, 1.95)), (ts + 0.5, (890, 900, 2.25)), (t1, (890, 900, 2.35))], t)
    pk = ramp(t, ts + 0.1, ts + 0.4)
    return klass(t, cam=cam, focus=f, cleo=cleo(t, outfit="coral", lookv=0.6, **hold(t)),
                 will=will(t, outfit="navy", look=lerp(-0.2, -0.85, pk), lookv=lerp(0.7, 0.05, pk), smile=0.2, blush=lerp(0.3, 1.0, pk)),
                 will_items=[lambda cv, tt: B.notebook(cv, 1010, 1004, 0.62, rot=4)])


def s_dirs(u, t):
    """three of the songs were directions"""
    t0, t1 = C["dirs"], C["turn"]
    ids, ts = (9, 13, 16), C["foc"]
    sc = B.ROW * 8.2
    wy = [B.to_world(0, B.TOP + B.ROW * i + 74 - sc)[1] for i in ids]
    keys = [(t0, (530, 960, 1.1)), (ts[0] - 0.15, (530, 960, 1.14))]
    for y, a in zip(wy, ts):
        keys += [(a + 0.18, (500, y + 190, 1.42)), (a + 0.95, (500, y + 180, 1.5))]
    keys += [(t1, (500, wy[-1] + 180, 1.52))]
    cam = cam_path(keys, t)
    return screen(t, dict(n=22, scroll=sc, dim=0.85 * ramp(t, ts[0] - 0.4, ts[0]),
                          focus=lambda i: ramp(t, ts[ids.index(i)] - 0.05, ts[ids.index(i)] + 0.12) if i in ids else 0.0),
                  cam=cam, outfit="coral", hud=[lambda cv, tt: B.seating_map(cv, tt, ramp(tt, ts[0] - 0.35, ts[0]), [
                      ramp(tt, ts[0] + 0.1, ts[0] + 0.7), ramp(tt, ts[1] + 0.15, ts[1] + 0.6), ramp(tt, ts[2] + 0.2, ts[2] + 0.75)])])


def s_turn(u, t):
    """so she turns around"""
    t0, t1 = C["turn"], C["hi"]
    a, b = at("turned around."), end("turned around.")
    k = ease_io(ramp(t, a - 0.1, b))
    cam = cam_path([(t0, (450, 860, 1.35)), (b, (560, 850, 1.45)), (t1, (640, 850, 1.55))], t)
    return klass(t, cam=cam, focus=0.75 * ramp(t, b - 0.1, t1),
                 cleo=cleo(t, outfit="coral", phones=1, turn=lerp(0, 1.0, k), look=lerp(0, 1.0, ramp(t, a - 0.2, a + 0.1)), lookv=-0.05,
                           smile=0.3, brow_up=0.5 * k, sway=-2.2 * math.sin(k * math.pi), tilt=4 * k, **hold(t)),
                 will=will(t, outfit="navy", look=-0.9, lookv=0.0, blush=1.0, brow_up=1.0, brow=0.6, hl=None, hr=(20, 300, .2, 0), held=[]),
                 will_items=[lambda cv, tt: B.notebook(cv, 836, 850, 1.0, rot=3)])


def s_hi(u, t):
    """Hi."""
    t0, t1 = C["hi"], C["word"]
    th = at("Hi.")
    dn = ease_io(ramp(t, t0 + 0.12, th - 0.05))
    wv = ramp(t, th - 0.1, th + 0.1)
    cam = move((832, 800, 2.05), (832, 790, 2.3), t0, t1, t)
    return klass(t, cam=cam, focus=1.0, cleo=None,
                 will=will(t, outfit="navy", look=-0.05, lookv=0.0, blush=1.0, smile=lerp(-0.1, 0.75, wv), brow_up=lerp(1.0, 0.5, wv), brow=0.5,
                           eyes_wide=0.4, grin=0.75 * ramp(t, end("Hi.") - 0.05, end("Hi.") + 0.15), mouth=said(t, "Hi.", amt=0.36), tilt=5 * wv, hl=(-70, 300, 0.3, 40),
                           hr=(lerp(20, 116, wv), lerp(300, 170, wv), lerp(.2, .9, wv), 14 * math.sin((t - th) * 13) * wv), held=[]),
                 will_items=[lambda cv, tt: B.notebook(cv, 836, lerp(846, 1300, dn), 1.0, rot=lerp(3, 14, dn))])


def s_word(u, t):
    """she doesn't say a word: she types"""
    t0, t1 = C["word"], C["reply"]
    cam = move((520, 920, 1.14), (460, 880, 1.4), t0, t1, t)
    tp = sum(9 * bump(t, x - 0.08, x, x + 0.02, x + 0.12) for x in C["taps"])
    k = ramp(t, t0 + 0.1, t0 + 0.5)
    h = hold(t, y=236)
    h["hl"] = (18, 262 - tp, 0.2, 18)
    return klass(t, cam=cam, cleo=cleo(t, outfit="coral", turn=lerp(0.7, 0.05, k), look=lerp(1.0, 0.15, k), lookv=lerp(0, 0.75, k), smile=0.8,
                                       blush=0.9, tilt=lerp(6, -3, k), sway=0.8 * (1 - k), **h),
                 will=will(t, outfit="navy", look=-0.9, lookv=0.0, blush=1.0, brow=0.9, brow_up=0.9, smile=-0.3, hl=(-40, 330, .3, 60),
                           hr=(40, 330, .3, -60), held=[]))


def s_reply(u, t):
    """his phone: three new songs, one after another: Y, E, S"""
    t0, t1 = C["reply"], C["yes"]
    ys = C["yes3"]
    n = 22 + sum(1 for x in ys if x <= t)
    row = landed([None] * 22 + ys)
    sc = B.ROW * 17.0
    cam = move((500, 1000, 1.3), (450, 1010, 1.42), t0, t1, t)
    for x in ys:
        cam = shake(cam, t, x + 0.12, 10, 0.25)

    def yes_hud(cv, tt):
        for i, ch in enumerate("YES"):
            k = ramp(tt, ys[i] + 0.12, ys[i] + 0.3)
            if k > 0:
                with SS.Xf(cv, 330 + 210 * i, 400, s=lerp(2.2, 1.0, ease_out(k))):
                    B.text(cv, ch, 0, 90, B.F_XBOLD, 270, "#120a24", a=k, outline="#120a24", ow=20)
                    B.text(cv, ch, 0, 90, B.F_XBOLD, 270, B.YELLOW, a=k)
    lit = lambda i: ramp(t, ys[i - 22] + 0.12, ys[i - 22] + 0.26) if i >= 22 else 0.0  # noqa: E731
    return screen(t, dict(n=n, scroll=sc, row=lambda i: row(i, t), clock="8:01", case="#c8553c", dim=0.45, lit=lit,
                          focus=lambda i: 0.7 * lit(i)), cam=cam, who="will", dark=shade_hud(top=1.0, y=640, bottom=0), hud=[yes_hud])


def s_yes(u, t):
    """Yes."""
    t0, t1 = C["yes"], C["endcard"]
    a = at("Yes.")
    k = ramp(t, a, a + 0.25)
    cam = move((600, 900, 1.08), (600, 885, 1.16), t0, t1, t)
    return klass(t, cam=cam, focus=0.3,
                 cleo=cleo(t, outfit="coral", x=350, turn=0.7, look=0.9, smile=0.9, blush=0.9, grin=0.9 * k, sway=-0.5, **hold(t)),
                 will=will(t, outfit="navy", look=-0.9, lookv=lerp(0.5, 0.0, k), blush=1.0, smile=0.9, grin=0.95 * k, brow_up=0.9 * k,
                           bounce=-20 * abs(math.sin((t - a) * 8)) * k))


def s_end(u, t):
    """the prom: the last song on the list, one pair of earbuds"""
    t0 = C["endcard"]
    q = math.sin((t - t0) * 2.6)
    cam = move((540, 1000, 1.14), (540, 960, 1.0), t0, t0 + 1.2, t)
    cx, wx, cy, wy = 366 + 16 * q, 716 + 16 * q, 1010, 950
    mx = (cx + wx) / 2

    def fg(cv, tt):
        B.disco(cv, 540, 590, 92, tt)
        cv.drawLine(540, -200, 540, 500, SS.stroke("#c8d0f0", 5))
        B.earbuds(cv, (cx + 90, cy + 18), (wx - 90, wy + 22), (mx + 6, 1236), tt)
    people = [dict(who="cleo", x=cx, y=cy, s=1.52, bot=700, outfit="dress", smile=0.95, turn=0.25, look=0.9, lookv=-0.15, tilt=6 + 3 * q,
                   blush=0.6, sway=0.6 * q, eyes_closed=bump(t, t0 + 1.9, t0 + 2.05, t0 + 3.0, t0 + 3.2), hl=(-120, 330, 0.3, 160), hr=(112, 276, 0.3, 40), grin=0.7,
                   behind=lambda cv, tt: B.notes(cv, tt, 540, 1150, n=12, spread=560, rise=560, a=0.95)),
              dict(who="will", x=wx, y=wy, s=1.56, bot=700, outfit="suit", smile=0.9, turn=-0.15, look=-0.95, lookv=0.2, tilt=-5 + 3 * q,
                   blush=0.8, hl=(-112, 306, 0.3, -40), grin=0.7, hr=(120, 330, 0.3, -160))]
    return place(t, bg="prom", cam=cam, blur_bg=3, people=people, fg=[fg])


# ================================================================= the edit
def stamp(t0, t1, text, col=YELLOW, cy=330, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    seq = [("start", s_start), ("one", s_one), ("more", s_more), ("every", s_every), ("clock", s_clock), ("dee", s_dee),
           ("max", s_max), ("good", s_good), ("dance", s_dance), ("last", s_last), ("qmark", s_qmark), ("scroll", s_scroll),
           ("read", s_read), ("spell", s_spell), ("scream", s_scream), ("who", s_who), ("again", s_again), ("quiet", s_quiet),
           ("dirs", s_dirs), ("turn", s_turn), ("hi", s_hi), ("word", s_word), ("reply", s_reply), ("yes", s_yes),
           ("endcard", s_end)]
    shots = [S_(0.0, c["start"], h_hook, h_hook.__doc__)]
    for (k0, fn), nxt in zip(seq, [k for k, _ in seq[1:]] + ["duration"]):
        shots.append(S_(c[k0], c[nxt], fn, fn.__doc__))
    hook = dict(t1=c["start"] + 0.02, lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=70, spans=[("Someone kept adding songs", WHITE)], cx=W2, cy=180, stroke=9)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=112, spans=[("to my PLAYLIST", YELLOW)], cx=W2, cy=292, stroke=11,
                               emoji=("🎵", 92))),
        dict(t=at("then I noticed") - 0.05, item=dict(font=E.F_XBOLD, size=72, spans=[("...then I noticed", WHITE)], cx=W2, cy=420,
                                                      stroke=10)),
        dict(t=at("the pattern.") - 0.05, item=dict(font=E.F_XBOLD, size=126, spans=[("the PATTERN", PINK)], cx=W2, cy=535, stroke=11,
                                                    emoji=("👀", 100))),
    ])
    overlays = [
        stamp(at("April first.") + 0.05, c["one"], "APRIL FOOLS?", col=WHITE, size=110, emoji=("🤔", 90)),
        stamp(at("a guest.") + 0.05, c["more"], "A GUEST?!", col=YELLOW, size=140, emoji=("👤", 110)),
        stamp(at("every single") - 0.03, c["clock"], "EVERY SCHOOL DAY", col=WHITE, size=92, emoji=("📚", 80)),
        stamp(at("seven fifty-nine.") - 0.03, c["dee"], "7:59", col=YELLOW, size=190, emoji=("⏰", 140)),
        stamp(at("Not me.") - 0.02, at("I only listen") - 0.03, "NOPE", col=RED, size=170, emoji=("❌", 120)),
        stamp(at("podcasts.") - 0.02, c["max"], "PODCASTS", col=WHITE, size=120, emoji=("🎙️", 104)),
        stamp(end("a playlist?") - 0.05, c["good"], "ALSO NOPE", col=RED, size=130, emoji=("❌", 104)),
        stamp(at("really good.") - 0.03, c["dance"], "REALLY GOOD", col=YELLOW, size=120, emoji=("🔥", 104)),
        stamp(at("dancing at") - 0.03, c["last"], "DANCING", col=YELLOW, size=150, emoji=("💃", 120)),
        stamp(at("no name.") - 0.03, at("Just a question") - 0.03, "NO NAME", col=WHITE, size=140),
        stamp(at("question mark.") - 0.03, c["scroll"], "JUST A \"?\"", col=YELLOW, size=150),
        stamp(at("very first") - 0.03, c["read"], "SONG #1", col=WHITE, size=130, emoji=("⬆️", 100)),
        stamp(at("the first letters.") - 0.03, c["spell"] - 0.05, "FIRST LETTERS", col=YELLOW, size=112, emoji=("👀", 96)),
        stamp(at("history class.") - 0.03, c["who"], "HISTORY CLASS", col=WHITE, size=110, emoji=("🤐", 94)),
        stamp(at("who? Nobody") - 0.03, at("Nobody had") - 0.03, "BUT WHO?", col=YELLOW, size=150, emoji=("🕵️", 116)),
        stamp(at("signed it.") - 0.03, c["again"], "NO SIGNATURE", col=WHITE, size=112, emoji=("🤷‍♀️", 92)),
        stamp(c["will"] - 0.02, c["quiet"], "WILL.", col=YELLOW, size=220, emoji=("😳", 150)),
        stamp(at("signed it with") - 0.03, c["dirs"], "W · I · L · L", col=YELLOW, size=150, emoji=("✍️", 100)),
        stamp(at("directions.") - 0.03, c["foc"][0] - 0.1, "DIRECTIONS", col=WHITE, size=130, emoji=("🧭", 108)),
        stamp(at("three songs of") - 0.03, c["reply"], "3 SONGS", col=YELLOW, size=150, emoji=("🎵", 120)),
        stamp(at("Yes.") - 0.03, c["endcard"], "YES!", col=YELLOW, size=230, emoji=("❤️", 160)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.6, item=dict(font=E.F_XBOLD, size=116, text="The Playlist", cx=W2, cy=215, stroke=9, fill=YELLOW,
                                   emoji=("🎵", 98))),
        dict(t=t0 + 0.8, item=dict(font=E.F_XBOLD, size=54, text="22 songs. 1 question. 3 songs back.", cx=W2, cy=335, stroke=6,
                                   fill=WHITE)),
        dict(t=t0 + 1.5, item=dict(font=E.F_XBOLD, size=56, text="What does your playlist spell?", cx=W2, cy=1700, stroke=7,
                                   fill=WHITE, emoji=("👇", 54))),
    ])
    mute = [(0.0, c["start"]), (c["spell"], c["scream"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=mute)


EDIT = build()
