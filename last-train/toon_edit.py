"""The Last Train on New Year's Eve: a one-off 2D animated short in the style
of The Umbrella Girl, The Paper Planes, The First Date, The Lost Ring, The Snow
Heart, The Last Bus, The Night Shift Notes, The Rival, The Red Thread,
Grandpa's Library Book, The Time Capsule, The Wrong Number, The Secret Santa
and The Blinking Lights.

Every frame is drawn in code (tools/toon_train.py, on top of the renderer, the
faces and hands of the earlier films, the train of The Umbrella Girl and the
night bus of The Last Bus): no photos, no AI images.  Every cut is cued by a
word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.  A clock at
the top of the screen keeps the story's time (23:41 ... 23:59 ... 00:00), and
the station clock on the platform agrees with it.

Story (told by Lena, 27, on her way home from a party)
  HOOK      Platform 4 at midnight: two people on a bench from behind, the whole
            sky full of fireworks.  "I spent New Year's Eve with a stranger...
            and never got his name."  (His face, and a NAME: ??? tag.)
  MISSED    December 31st, 23:41.  She runs down the stairs just in time to see
            the last train's tail lights go.  So did he: Theo skids in behind
            her with a paper bag of clementines.
  PLATFORM  Two strangers, one empty platform, nineteen minutes to midnight.
            Her phone is dead (0%).  "Want one?  I bought way too many."
  TALK      On the bench: peeling clementines, their worst year, their wishes.
            They never say their names.
  MIDNIGHT  23:59 by the station clock.  Three.  Two.  One.  The whole city
            lights up.  "Happy New Year, stranger."
  BUSES     The night buses: his N12 goes north, her S9 goes south.  Nobody asks
            for a number; it would break the spell.
  THE YEAR  The calendar flips January to December next to her old ticket stub.
            Every clementine.  Every empty platform (summer, alone).
  AGAIN     One year later, 23:59: she runs down the same stairs.  The platform
            is empty.  Then someone running behind her: Theo, out of breath,
            holding a bag of clementines.  "I didn't think you'd remember."  "I
            didn't think you would either."
  ENDING    Three, two, one: fireworks.  This time she asks first.  "It's Theo."
            The board says the last train has DEPARTED.  They missed it on
            purpose.

Hidden clues, for rewatchers
  * the hook is the ending: the clock over the bench says 00:00, his arm is
    round her and she's leaning on his shoulder -- that only happens in year two
  * the departure board on both nights: the 23:40 to HARBOUR has DEPARTED
  * her ticket stub on the calendar: 31 DEC, 23:40, PLATFORM 4
  * the paper bag says FRESH FRUIT both years; the gold clip in her hair too
  * in the crate shot one clementine is missing: the one in her hand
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
import toon_train as L  # noqa: E402

SS = L.SS
R_ = L.R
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
    face=at("and never got") - 0.08,
    dec=at("December") - CUT,
    stairs=at("I ran down the stairs") - CUT,
    leave=at("just in time") - CUT,
    sodid=at("So did he.") - CUT,
    wide=at("Two strangers.") - CUT,
    phone=at("My phone") - CUT,
    bag=at("He had a bag") - CUT,
    want=at("Want one?") - CUT,
    talk=at("We talked") - CUT,
    hands=at("What we'd") - CUT,
    names=at("We just never") - CUT,
    clock=at("At eleven fifty-nine,") - CUT,
    three=at("Three. Two.", 0) - CUT,
    two=at("Two. One.", 0) - CUT,
    one=at("One. And the whole") - CUT,
    lit=at("And the whole city") - CUT,
    happy=at("Happy New Year,") - CUT,
    buses=at("Then the night buses") - CUT,
    north=at("His went north.") - CUT,
    south=at("Mine went south.") - CUT,
    window=at("Neither of us") - CUT,
    year=at("All year,") - CUT,
    clem=at("Every clementine.") - CUT,
    summer=at("Every empty platform.") - CUT,
    later=at("One year later,") - CUT,
    stairs2=at("I ran down the same") - CUT,
    empty=at("The platform was empty.") - CUT,
    heard=at("Then I heard") - CUT,
    breath=at("Out of breath.") - CUT,
    remember=at("I didn't think you'd") - CUT,
    either=at("I didn't think you would") - CUT,
    three2=at("Three. Two.", 1) - CUT,
    two2=at("Two. One.", 1) - CUT,
    one2=at("One. This time,") - CUT,
    first=at("This time,") - CUT,
    theo=at("It's Theo.") - CUT,
    board=at("This year,") - CUT,
    purpose=at("On purpose.") - CUT,
)
C["endcard"] = end("On purpose.") + 0.4
DURATION = round(C["endcard"] + 3.4, 2)
C["duration"] = DURATION
C["midnight"] = at("And the whole city")          # 00:00 in year one (the big hit)
C["midnight2"] = at("This time,")                 # 00:00 in year two
C["n3"], C["n2"], C["n1"] = at("Three. Two.", 0), at("Two. One.", 0), at("One. And the whole")
C["m3"], C["m2"], C["m1"] = at("Three. Two.", 1), at("Two. One.", 1), at("One. This time,")
C["last_train"] = at("last train leave.")
C["running"] = at("running behind")
C["missed"] = at("missed the last")
CUES = C                                           # the name the music and mix scripts look for


# ================================================================= story time
def _hms(h, m, s=0.0):
    return h * 3600 + m * 60 + s


Y1 = [(C["dec"], _hms(23, 41)), (at("Nineteen"), _hms(23, 41, 20)), (at("At eleven fifty-nine,"), _hms(23, 59)),
      (C["n3"], _hms(23, 59, 57)), (C["n2"], _hms(23, 59, 58)), (C["n1"], _hms(23, 59, 59)),
      (C["midnight"], _hms(24, 0))]
Y2 = [(C["later"], _hms(23, 58, 40)), (at("fifty-nine...", 1), _hms(23, 59)), (C["heard"], _hms(23, 59, 40)),
      (C["m3"], _hms(23, 59, 57)), (C["m2"], _hms(23, 59, 58)), (C["m1"], _hms(23, 59, 59)),
      (C["midnight2"], _hms(24, 0))]


def story_secs(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            if b - a <= 1.01 and t1 - t0 > 0.3:     # a countdown second: hold, then tick on the word
                return a
            return lerp(a, b, (t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1] + (t - keys[-1][0])


def story_hms(t, keys):
    tot = story_secs(t, keys)
    whole = math.floor(tot)
    frac = tot - whole
    tot = whole + ease_out(clamp(frac / 0.12))
    return (int(tot // 3600) % 24, int((tot % 3600) // 60), tot % 60)


def y1(t):
    return story_hms(t, Y1)


def y2(t):
    return story_hms(t, Y2)


# ================================================================= helpers
def base(render, hud=None, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.5)
    if hud:
        st.update(render=R_.render_hud, inner=render, hud=hud)
    st.update(kw)
    return st


def ramp(u, a, b):
    return clamp((u - a) / max(1e-6, b - a))


def bump(u, a, b, c, d):
    return ramp(u, a, b) * (1 - ramp(u, c, d))


def cam_lerp(a, b, k, rot=0.0, par=1.0):
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z, k=par, rot=rot)


def move(a, b, t0, t1, t, par=1.0):
    return cam_lerp(a, b, ease_io(ramp(t, t0, t1)), par=par)


def cam_path(keys, t, par=1.0):
    if t <= keys[0][0]:
        return WD.Camera(*keys[0][1], k=par)
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return cam_lerp(a, b, ease_io((t - t0) / max(1e-6, t1 - t0)), par=par)
    return WD.Camera(*keys[-1][1], k=par)


def shake(cam, t, amt):
    return WD.Camera(cam.cx + amt * math.sin(t * 37.0), cam.cy + amt * math.sin(t * 29.0 + 1.0), cam.zoom, k=cam.k,
                     rot=cam.rot)


def hit(t, t0, amt=14.0, d=0.35):
    if t < t0:
        return 0.0
    return amt * math.exp(-(t - t0) / d * 3.0)


def flash(t, t0, d=0.18, a=0.8):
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


def timed_chip(txt, t0, t1, **kw):
    return chip(lambda tt: txt, a_fn=lambda tt: bump(tt, t0, t0 + 0.15, t1 - 0.12, t1), **kw)


def hud_clock(keys, t0, t1, date="DEC 31", y=150):
    """the story's clock, top centre: an amber digital readout that ticks over"""
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        h, m, s = story_hms(t, keys)
        mid = h == 0
        txt = "%02d:%02d" % (h, m)
        f = R_._font(L.MONO, 64)
        w = 520
        col = "#ffe066" if mid else L.AMBER
        pop = 1.0 + 0.25 * math.exp(-max(0.0, story_secs(t, keys) - _hms(24, 0)) * 3) * (1 if mid else 0)
        with SS.Xf(cv, W2, y, s=pop):
            cv.drawPath(SS.rrect(-w / 2, -50, w, 100, 50), SS.fill("#0a0c18", 0.72 * a))
            cv.drawPath(SS.rrect(-w / 2, -50, w, 100, 50), SS.stroke(col, 3, a=0.85 * a))
            SS.text(cv, date if not mid else "JAN 1", -w / 2 + 120, 16, SS.F_XBOLD, 40, "#dfe6f2", a=a)
            cv.drawString(txt, 10, 22, f, L.fill(col, a))
            if (s % 1.0) < 0.5 and not mid:          # the blinking colon
                cv.drawRect(L.skia.Rect.MakeXYWH(10 + f.measureText("00"), -24, f.measureText(":"), 50),
                            L.fill("#0a0c18", 0.72 * a))
    return fn


def label(text_, x, y, t0, t1, size=48, col="#ffe8b0", edge="#d8b45a"):
    """a name-tag bubble pointing down at someone"""
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        yy = y + (1 - ease_out(ramp(t, t0, t0 + 0.3))) * 30
        sc = lerp(1.4, 1.0, ease_out(ramp(t, t0, t0 + 0.25)))
        w = SS.rich_width(text_, size, SS.F_XBOLD) + 60
        with SS.Xf(cv, x, yy, s=sc):
            cv.drawPath(SS.rrect(-w / 2, -42, w, 84, 42), SS.fill("#0a0c18", 0.78 * a))
            cv.drawPath(SS.rrect(-w / 2, -42, w, 84, 42), SS.stroke(edge, 3, a=0.85 * a))
            SS.rich(cv, text_, -w / 2 + 30, 16, size, col, SS.F_XBOLD, a=a)
            cv.drawPath(SS.poly([(-16, 42), (16, 42), (0, 66)]), SS.fill("#0a0c18", 0.78 * a))
    return fn


# ----------------------------------------------------------------- sets and people
def platform(t, hud=None, **kw):
    return base(L.render_platform, hud=hud, **kw)


def close(t, hud=None, **kw):
    return base(L.render_close, hud=hud, **kw)


def street(t, hud=None, **kw):
    return base(L.render_street, hud=hud, **kw)


def buswin(t, hud=None, **kw):
    return base(L.render_buswin, hud=hud, **kw)


def table(t, hud=None, **kw):
    st = dict(bg="station")
    st.update(kw)
    return base(L.render_table, hud=hud, **st)


def lena(**kw):
    d = dict(who="lena", snow=0.6)
    d.update(kw)
    return d


def theo(**kw):
    d = dict(who="theo", snow=0.6)
    d.update(kw)
    return d


def snow_fg(n=40, seed=5, a=0.8, size=2.0):
    def fn(cv, t):
        L.snowfall(cv, (0, 0, 1080, 1920), t, n=n, seed=seed, a=a, size=size)
    return fn


# fireworks: year one (from midnight), year two (from midnight), and the hook
FW1 = L.big_finale(C["midnight"] + 0.02, seed=7) + L.show(C["midnight"] + 0.5, C["buses"] + 0.2, seed=11, rate=2.4)
FW2 = (L.big_finale(C["midnight2"] + 0.02, seed=9) +
       L.show(C["midnight2"] + 0.5, DURATION + 0.5, seed=13, rate=2.4))
FW_HOOK = ([dict(t0=0.12, x=560, y=360, r=420, col="#ffd24a", col2="#fff2b0", kind="willow", n=80, seed=901)] +
           L.show(0.25, C["dec"] + 0.3, seed=17, rate=2.8))

H1 = hud_clock(Y1, C["dec"], C["buses"])
H2 = hud_clock(Y2, at("fifty-nine...", 1) - 0.1, C["first"] + 1.6)
BOARD1 = [("23:40", "HARBOUR", "DEPARTING"), ("00:20", "NIGHT BUS N12", "")]
BOARD_GONE = [("23:40", "HARBOUR", "DEPARTED"), ("00:20", "NIGHT BUS N12", "")]
BOARD2 = [("23:40", "HARBOUR", "DEPARTED"), ("00:20", "NIGHT BUS S9", "")]


# ================================================================= the shots
def h_bench(u, t):
    """the hook: the two of them on the bench from behind, the sky on fire"""
    cam = move((540, 1230, 1.0), (540, 1330, 1.22), 0.0, C["face"], t)
    return platform(t, cam=cam, clock=(0, 0, 3 + t), fw=FW_HOOK, board=BOARD2,
                    people=[lena(x=452, bench=True, fy=1880, lean=0.55),
                            theo(x=640, bench=True, fy=1880, lean=-0.15, back_arms="around", around_side=-1)])


def h_face(u, t):
    """his face lit by the fireworks -- and no name"""
    cam = move((700, 820, 2.0), (720, 800, 2.35), C["face"], C["dec"], t)
    x, y = cam.to_screen(1.0, 750, 600)
    return close(t, hud=[label("NAME: ???", x, y, C["face"] + 0.25, C["dec"] + 0.2, size=54)], cam=cam, fw=FW_HOOK,
                 people=[lena(x=330, turn=0.55, look=0.7, smile=0.7),
                         theo(x=750, turn=-0.45, look=-0.6, smile=1.0, mouth=0.25)])


def s_dec(u, t):
    """December 31st, 23:41: the station clock and the board"""
    cam = move((540, 960, 1.0), (540, 930, 1.12), C["dec"], C["stairs"], t)
    return table(t, hud=[H1], cam=cam,
                 items=[lambda cv, tt: L.station_clock(cv, 540, 760, 330, y1(tt)),
                        lambda cv, tt: L.led_board(cv, 70, 1240, BOARD1, tt, w=940)],
                 fg=[snow_fg()])


def run_x(t, t0, t1, x0, x1):
    return lerp(x0, x1, ramp(t, t0, t1))


def s_stairs(u, t, year=1):
    """she runs down the stairs from the footbridge"""
    t0, t1 = (C["stairs"], C["leave"]) if year == 1 else (C["stairs2"], C["empty"])
    x = run_x(t, t0 - 0.3, t1 + 0.1, -3240, -2260)
    (sx0, sy0), (sx1, sy1) = L.STAIR_TOP, L.STAIR_BOT
    ly = lerp(sy0, sy1, clamp((x - sx0) / (sx1 - sx0)))
    cam = WD.Camera(x + 130, ly - 380, 1.18)
    return platform(t, hud=[H1 if year == 1 else H2], cam=cam, clock=y1(t) if year == 1 else y2(t),
                    board=BOARD1 if year == 1 else BOARD2,
                    people=[lena(x=x, stairs=True, pose="walk", ph=t * 2.6, arms="run", turn=0.35, look=0.5,
                                 mouth=0.35, brow=0.3 if year == 1 else 0.0, smile=0.0 if year == 1 else 0.3)])


TR_A = 900.0                                           # the train's acceleration (px/s^2)


def train_x(t, t0):
    u = max(0.0, t - t0)
    return -7650.0 - (200.0 * u + 0.5 * TR_A * u * u), (200.0 + TR_A * u) / 30.0


def s_leave(u, t):
    """just in time to watch the last train leave"""
    t0 = C["leave"]
    tx, sp = train_x(t, t0)
    lx = lerp(-150, 520, ease_out(ramp(t, t0, t0 + 0.7)))
    walking = t < t0 + 0.7
    cam = move((540, 1080, 0.66), (520, 1110, 0.72), t0, C["sodid"], t)
    return platform(t, hud=[H1], cam=cam, clock=y1(t), board=BOARD1 if t < C["last_train"] else BOARD_GONE,
                    train=dict(x=tx, cars=4, speed=sp, door=0.0, lit=1.0, warn=False),
                    people=[lena(x=lx, fy=1760, back=True, pose="walk" if walking else "stand", ph=t * 2.4,
                                 rise=3 * math.sin(t * 7) if not walking else 0.0)])


def s_sodid(u, t):
    """so did he: Theo skids in behind her with a bag of clementines"""
    t0 = C["sodid"]
    k = ease_out(ramp(t, t0, t0 + 0.55))
    tx = lerp(1180, 790, k)
    cam = move((640, 1320, 1.42), (650, 1330, 1.55), t0, C["wide"], t)
    pant = 5 * math.sin(t * 10) * ramp(t, t0 + 0.5, t0 + 0.7)
    return platform(t, hud=[H1], cam=cam, clock=y1(t), board=BOARD_GONE,
                    people=[lena(x=470, fy=1800, turn=lerp(-0.2, 0.55, ramp(t, t0 + 0.3, t0 + 0.6)),
                                 look=lerp(-0.4, 0.8, ramp(t, t0 + 0.3, t0 + 0.6)), brow=0.5, mouth=0.2,
                                 arms="cold", shiver=0.3),
                            theo(x=tx, fy=1820, pose="walk" if k < 0.95 else "stand", ph=t * 2.8, arms="bag",
                                 turn=-0.45, look=-0.7, mouth=0.45, sweat=0.6, rise=pant, fog=0.4)])


def s_wide(u, t):
    """two strangers, one empty platform, nineteen minutes to midnight"""
    t0 = C["wide"]
    cam = move((560, 1120, 0.66), (560, 1110, 0.52), t0, C["phone"], t)
    return platform(t, hud=[H1], cam=cam, clock=y1(t), board=BOARD_GONE,
                    people=[lena(x=-30, fy=1700, arms="cold", turn=0.35, look=0.5, shiver=0.4),
                            theo(x=1300, fy=1740, arms="bag", turn=-0.35, look=-0.5)])


def s_phone(u, t):
    """her phone: dead"""
    cam = move((540, 940, 1.05), (540, 930, 1.18), C["phone"], C["bag"], t)
    shake_ = 6 * math.sin(t * 30) * bump(t, at("dead.") - 0.05, at("dead.") + 0.05, at("dead.") + 0.2,
                                         at("dead.") + 0.35)
    return table(t, hud=[H1], cam=cam, hands=[dict(who="lena", x=600, y=1180, rot=-12, s=1.1, open_k=0.7)],
                 fg=[lambda cv, tt: L.phone(cv, 540 + shake_, 900, 2.3, rot=-8, t=tt), snow_fg()])


def s_bag(u, t):
    """a bag of clementines (his hand goes in for one)"""
    t0, t1 = C["bag"], C["want"]
    cam = move((540, 1060, 1.0), (540, 1020, 1.12), t0, t1, t)
    k = ramp(t, t0 + 0.6, t1 - 0.4)
    hy = lerp(-300, 960, ease_io(min(1.0, k * 1.6))) - 240 * ease_io(ramp(k, 0.65, 1.0))
    hold = k > 0.62

    def clem(cv, tt):
        if hold:
            L.clementine(cv, 620, hy - 60, 62, rot=-10, seed=3)

    return table(t, hud=[H1], cam=cam, items=[lambda cv, tt: L.paper_bag(cv, 540, 1600, 1.75, n=7)],
                 hands=[dict(who="theo", x=640, y=hy, rot=-178, s=1.05, open_k=0.3 if hold else 0.7)],
                 fg=[clem, snow_fg()])


def s_want(u, t):
    """'Want one? I bought way too many.'"""
    t0 = C["want"]
    cam = move((660, 1330, 1.6), (650, 1320, 1.72), t0, C["talk"], t)
    off = ramp(t, t0 + 0.1, t0 + 0.6)
    return platform(t, hud=[H1], cam=cam, clock=y1(t), board=BOARD_GONE,
                    people=[lena(x=460, fy=1800, turn=0.5, look=0.8, smile=lerp(0.1, 0.9, ramp(t, at("way too") - 0.1,
                                                                                               at("many.") + 0.2)),
                                 mouth=0.2 * ramp(t, at("many.") - 0.1, at("many.") + 0.2), arms="cold", shiver=0.2),
                            theo(x=790, fy=1800, arms="clem_offer", offer=off, offer_dir=-1, turn=-0.4, look=-0.7,
                                 smile=0.65, blush=0.4, mouth=said(t, "Want one?") + said(t, "I bought way too many."))])


def s_talk(u, t):
    """on the bench: they talk about everything"""
    t0 = C["talk"]
    cam = move((540, 880, 1.2), (560, 870, 1.32), t0, C["hands"], t)
    laugh = bump(t, at("worst year.") - 0.1, at("worst year.") + 0.1, C["hands"], C["hands"] + 0.1)
    return close(t, hud=[H1], cam=cam,
                 people=[lena(x=330, turn=0.45, look=0.7, smile=0.6 + 0.4 * laugh, arms="peel",
                              peel_k=ramp(t, t0, C["hands"]) * 0.9 + 0.1,
                              mouth=talk(t, t0, t0 + 0.9) + 0.4 * laugh, eyes_closed=0.7 * laugh),
                         theo(x=750, turn=-0.4, look=-0.7, smile=0.8, arms="eat",
                              mouth=talk(t, t0 + 1.0, C["hands"] - 0.2))])


def s_hands(u, t):
    """what we'd wish for: she holds out the peeled clementine, he takes a segment"""
    t0, t1 = C["hands"], C["names"]
    k = ease_io(ramp(t, t0 + 0.1, t1 - 0.15))
    cam = move((540, 1000, 1.08), (540, 990, 1.18), t0, t1, t)
    hx, hy = lerp(760, 610, ramp(k, 0.0, 0.5)) + 150 * ramp(k, 0.6, 1.0), lerp(560, 900, ramp(k, 0.0, 0.5)) - 220 * ramp(k, 0.6, 1.0)

    def segs(cv, tt):
        L.clem_segments(cv, 500, 1010, 130, n=10, gone=2 + (1 if k > 0.55 else 0))

    def seg(cv, tt):
        if k > 0.55:
            cv.drawPath(L.ellipse(hx - 30, hy + 40, 40, 24), L.fill("#f7a43a"))
            cv.drawPath(L.ellipse(hx - 30, hy + 34, 30, 10), L.fill("#ffd08a", 0.7))

    return table(t, hud=[H1], cam=cam,
                 hands=[dict(who="lena", x=480, y=1120, rot=12, s=1.25, open_k=0.95),
                        dict(who="theo", x=hx, y=hy, rot=-145, s=1.1, open_k=0.25 if k > 0.55 else 0.6)],
                 fg=[segs, seg, snow_fg(n=24)])


def s_names(u, t):
    """they never said their names"""
    t0 = C["names"]
    cam = move((540, 840, 1.55), (540, 830, 1.7), t0, C["clock"], t)
    lx, ly = cam.to_screen(1.0, 330, 600)
    tx, ty = cam.to_screen(1.0, 750, 600)
    return close(t, hud=[H1, label("???", lx, ly, at("names.") - 0.15, C["clock"] + 0.1, size=60),
                         label("???", tx, ty, at("names.") - 0.05, C["clock"] + 0.1, size=60)], cam=cam,
                 people=[lena(x=330, turn=0.4, look=0.6, smile=0.45, arms="clem", peeled=True),
                         theo(x=750, turn=-0.35, look=-0.5, smile=0.55, arms="clem", peeled=True, gone=4)])


def s_clock(u, t):
    """23:59: they look up at the station clock (the camera tilts up)"""
    t0 = C["clock"]
    cam = move((540, 1540, 1.4), (540, 760, 1.2), t0 + 0.4, C["three"] - 0.2, t)
    return platform(t, hud=[H1], cam=cam, clock=y1(t), board=BOARD_GONE,
                    people=[lena(x=452, bench=True, fy=1880, lean=0.1),
                            theo(x=640, bench=True, fy=1880, back_arms="up", up_side=1)])


def count_clock(t, keys, zoom0=1.0, zoom1=1.15, top=False):
    if top:
        cam = WD.Camera(540, lerp(640, 600, smooth(clamp(t % 1))), zoom1)
    else:
        cam = WD.Camera(540, 920, zoom0)
    return table(t, cam=cam, items=[lambda cv, tt: L.station_clock(cv, 540, 900, 420, story_hms(tt, keys))],
                 fg=[snow_fg()])


def s_three(u, t):
    return count_clock(t, Y1, zoom0=lerp(1.0, 1.08, ramp(t, C["three"], C["two"])))


def s_two(u, t):
    """'Two': their faces, looking up, counting"""
    cam = move((540, 860, 1.45), (540, 850, 1.55), C["two"], C["one"], t)
    m = talk(t, C["n2"] - 0.03, C["n2"] + 0.45, amt=0.6)
    return close(t, cam=cam, people=[lena(x=330, turn=0.2, lookv=-0.9, look=0.3, smile=0.5, mouth=m),
                                     theo(x=750, turn=-0.2, lookv=-0.9, look=-0.2, smile=0.5, mouth=m)])


def s_one(u, t):
    return count_clock(t, Y1, zoom1=lerp(1.7, 2.1, ramp(t, C["one"], C["lit"])), top=True)


def s_lit(u, t):
    """midnight: the whole city lights up"""
    t0 = C["midnight"]
    cam = move((540, 1180, 0.8), (540, 1120, 0.72), C["lit"], C["happy"], t)
    cam = shake(cam, t, hit(t, t0, 12))
    up = ramp(t, t0 + 0.05, t0 + 0.3)
    return platform(t, hud=[H1], cam=cam, clock=y1(t), board=BOARD_GONE, fw=FW1, flash=flash(t, t0, 0.25, 0.5),
                    people=[lena(x=452, bench=True, fy=1880, back_arms="up" if up > 0.5 else "down", up_side=-1),
                            theo(x=640, bench=True, fy=1880, back_arms="up" if up > 0.5 else "down", up_side=1)])


def s_happy(u, t):
    """'Happy New Year, stranger.'"""
    t0 = C["happy"]
    cam = move((560, 840, 1.55), (660, 820, 1.9), t0, C["buses"], t)
    return close(t, hud=[H1], cam=cam, fw=FW1,
                 people=[lena(x=330, turn=0.5, look=0.8, smile=1.0, mouth=0.2 + 0.2 * ramp(t, at("stranger.", 1),
                                                                                         at("stranger.", 1) + 0.3),
                              eyes_closed=0.6 * bump(t, at("stranger.", 1), at("stranger.", 1) + 0.2, C["buses"],
                                                     C["buses"] + 0.1)),
                         theo(x=750, turn=-0.45, look=-0.8, smile=0.9, blush=0.4,
                              mouth=said(t, "Happy New Year, stranger."))])


def s_buses(u, t):
    """the night buses come"""
    t0, t1 = C["buses"], C["north"]
    bx = lerp(-700, 1500, ease_out(ramp(t, t0, t1 + 0.3)))
    cam = move((560, 1180, 0.72), (560, 1170, 0.76), t0, t1, t)
    return street(t, cam=cam, stop_x=200, lamp_x=980, fw=FW1,
                  buses=[dict(x=bx, s=1.6, route="N12  NORTH", travel=bx)],
                  people=[lena(x=420, fy=1800, s=0.62, turn=0.35, look=0.5, smile=0.4, arms="cold", shiver=0.2),
                          theo(x=720, fy=1810, s=0.64, turn=-0.3, look=-0.5, smile=0.5, arms="bag_side")])


def s_north(u, t):
    """his went north (he waves from the window)"""
    t0, t1 = C["north"], C["south"]
    bx = 1500 + 260 * (t - t0) + 900 * (t - t0) ** 2
    cam = move((700, 1180, 0.74), (760, 1170, 0.78), t0, t1, t)
    return street(t, cam=cam, stop_x=200, lamp_x=980, fw=FW1,
                  buses=[dict(x=bx, s=1.6, route="N12  NORTH", travel=bx,
                              passengers=[theo(pane=1, turn=-0.5, look=-0.8, smile=0.6, arms="wave", k=1.0, s=0.4)])],
                  people=[lena(x=420, fy=1800, s=0.62, turn=0.35, look=0.6, smile=0.5, arms="wave", k=1.0)])


def s_south(u, t):
    """mine went south (she looks back from hers)"""
    t0, t1 = C["south"], C["window"]
    bx = 300 - 220 * (t - t0) - 800 * (t - t0) ** 2
    cam = move((520, 1180, 0.74), (480, 1170, 0.78), t0, t1, t)
    return street(t, cam=cam, stop_x=200, lamp_x=980, fw=FW1,
                  buses=[dict(x=bx, s=1.6, dirx=-1, route="S9  SOUTH", travel=-bx,
                              passengers=[lena(pane=1, turn=0.5, look=0.8, smile=0.3, s=0.4)])])


def s_window(u, t):
    """neither of us asked for a number"""
    t0, t1 = C["window"], C["year"]
    cam = move((560, 990, 1.25), (560, 960, 1.5), t0, t1, t)
    return buswin(t, cam=cam, speed=0.8,
                  lena=dict(x=580, y=980, s=1.45, turn=-0.5, look=-0.7, lookv=0.1,
                            smile=lerp(0.2, 0.55, ramp(t, at("break the spell.") - 0.3, at("break the spell.") + 0.3)),
                            arms="none", tilt=-4))


def s_year(u, t):
    """all year: the calendar flips, her ticket stub beside it"""
    t0, t1 = C["year"], C["clem"]
    k = 11.0 * ease_io(ramp(t, t0 + 0.15, t1 - 0.35))
    cam = move((540, 960, 1.0), (540, 980, 1.08), t0, t1, t)
    return table(t, bg="home", cam=cam,
                 items=[lambda cv, tt: L.calendar(cv, 540, 520, 740, k),
                        lambda cv, tt: L.ticket(cv, 770, 1560, 1.05, rot=8)])


def s_clem(u, t):
    """every clementine"""
    t0, t1 = C["clem"], C["summer"]
    k = ramp(t, t0 + 0.05, t1 - 0.1)
    hy = lerp(300, 840, ease_out(min(1.0, k * 2.2))) - 160 * ease_io(ramp(k, 0.55, 1.0))
    hold = k > 0.5
    cam = move((540, 1000, 1.0), (540, 990, 1.1), t0, t1, t)

    def clem(cv, tt):
        if hold:
            L.clementine(cv, 545, hy + 70, 66, seed=4)

    return table(t, bg="shop", cam=cam, amb=(1.0, 1.0, 1.0), key_k=0.0,
                 items=[lambda cv, tt: L.crate(cv, 540, 1130, 1.0, taken=1 if hold else 0)],
                 hands=[dict(who="lena", outfit="summer", x=540, y=hy, rot=-178, s=1.05, open_k=0.3 if hold else 0.8)],
                 fg=[clem])


def s_summer(u, t):
    """every empty platform (summer, alone)"""
    t0, t1 = C["summer"], C["later"]
    cam = move((540, 1260, 0.82), (540, 1250, 0.9), t0, t1, t)
    return platform(t, cam=cam, tod="summer", snow=0.0, clock=(14, 32, (t * 1.0) % 60),
                    board=[("14:40", "HARBOUR", "ON TIME"), ("15:10", "CENTRAL", "")],
                    people=[lena(x=560, fy=1820, outfit="summer", snow=0.0, arms="side",
                                 turn=0.55 * math.sin((t - t0) * 2.2), look=0.6 * math.sin((t - t0) * 2.2),
                                 smile=0.0, brow=-0.2)])


def s_later(u, t):
    """one year later, at 23:59"""
    t0, t1 = C["later"], C["stairs2"]
    cam = move((540, 980, 0.66), (540, 520, 1.55), t0 + 0.2, t1, t)
    return platform(t, hud=[H2], cam=cam, clock=y2(t), board=BOARD2)


def s_stairs2(u, t):
    return s_stairs(u, t, year=2)


def s_empty(u, t):
    """the platform was empty"""
    t0, t1 = C["empty"], C["heard"]
    cam = move((560, 1150, 0.64), (560, 1140, 0.56), t0, t1, t)
    look = 0.6 * math.sin((t - t0) * 1.8)
    return platform(t, hud=[H2], cam=cam, clock=y2(t), board=BOARD2,
                    people=[lena(x=540, fy=1760, arms="cold", shiver=0.3, turn=look, look=look, smile=0.0,
                                 brow=-0.3)])


def s_heard(u, t):
    """then someone running behind her: Theo on the stairs"""
    t0, t1 = C["heard"], C["breath"]
    tx = run_x(t, t0 + 0.1, t1 + 0.4, -2760, -2160)
    turn_k = ease_io(ramp(t, C["running"] - 0.3, C["running"] + 0.2))
    cam = move((-2000, 1240, 0.8), (-1990, 1260, 0.86), t0, t1, t)
    return platform(t, hud=[H2], cam=cam, clock=y2(t), board=BOARD2,
                    people=[theo(x=tx, stairs=True, pose="walk", ph=t * 2.7, arms="bag_side", swing=1.0, turn=0.4,
                                 look=0.6, mouth=0.4, fog=0.3),
                            lena(x=-1560, fy=2060, arms="cold", shiver=0.2, turn=lerp(0.1, -0.8, turn_k),
                                 look=lerp(0.2, -1.0, turn_k), brow=0.6 * turn_k, mouth=0.25 * turn_k)])


def s_breath(u, t):
    """out of breath, holding a bag of clementines"""
    t0, t1 = C["breath"], C["remember"]
    cam = move((-1960, 1420, 1.45), (-1950, 1380, 1.75), t0, t1, t)
    pant = 5 * math.sin(t * 9)

    def puff(cv, tt):
        L.breath(cv, -1950 + 20, 1760 - 1030 * 0.44 + 50, tt, 0.6, d=-1, period=0.9)

    return platform(t, hud=[H2], cam=cam, clock=y2(t), board=BOARD2, fg=[puff],
                    people=[theo(x=-1950, fy=1760, s=0.44, arms="bag", turn=-0.3, look=-0.6, mouth=0.45, smile=0.3,
                                 rise=pant, fog=0.7, sweat=0.4, snow=1.0)])


def s_remember(u, t):
    """'I didn't think you'd remember.'"""
    t0, t1 = C["remember"], C["either"]
    cam = move((600, 900, 1.0), (600, 890, 1.1), t0, t1, t)
    return close(t, cam=cam, bench=False,
                 people=[theo(x=600, y=860, s=1.5, legs=False, pose="stand", turn=-0.35, look=-0.7, smile=0.55,
                              blush=0.6, arms="bag", fog=0.2, snow=1.0, mouth=said(t, "I didn't think you'd remember."))])


def s_either(u, t):
    """'I didn't think you would either.'"""
    t0, t1 = C["either"], C["three2"]
    cam = move((480, 900, 1.0), (480, 890, 1.1), t0, t1, t)
    return close(t, cam=cam, bench=False,
                 people=[lena(x=480, y=860, s=1.5, legs=False, pose="stand", turn=0.35, look=0.7, smile=0.75,
                              blush=0.5, tear=0.7, arms="heart", snow=1.0,
                              mouth=said(t, "I didn't think you would either."))])


def s_three2(u, t):
    """'Three': face to face, looking up at the clock"""
    cam = move((540, 880, 1.35), (540, 870, 1.45), C["three2"], C["two2"], t)
    m = talk(t, C["m3"] - 0.03, C["m3"] + 0.5, amt=0.6)
    return close(t, hud=[H2], cam=cam, bench=False,
                 people=[lena(x=360, y=820, legs=False, pose="stand", turn=0.4, lookv=-0.8, look=0.3, smile=0.6,
                              mouth=m),
                         theo(x=720, y=800, legs=False, pose="stand", turn=-0.4, lookv=-0.8, look=-0.3, smile=0.6,
                              mouth=m)])


def s_two2(u, t):
    return count_clock(t, Y2, zoom0=lerp(1.05, 1.12, ramp(t, C["two2"], C["one2"])))


def s_one2(u, t):
    """'One': they look at each other instead"""
    cam = move((540, 840, 1.6), (540, 830, 1.8), C["one2"], C["first"], t)
    m = talk(t, C["m1"] - 0.03, C["m1"] + 0.4, amt=0.5)
    return close(t, hud=[H2], cam=cam, bench=False,
                 people=[lena(x=400, y=820, legs=False, pose="stand", turn=0.55, look=0.9, smile=0.8, mouth=m, blush=0.5),
                         theo(x=690, y=800, legs=False, pose="stand", turn=-0.55, look=-0.9, smile=0.8, mouth=m,
                              blush=0.5)])


def s_first(u, t):
    """midnight again -- and this time she asks first"""
    t0, t1 = C["first"], C["theo"]
    cam = move((540, 880, 1.3), (560, 870, 1.42), t0, t1, t)
    cam = shake(cam, t, hit(t, C["midnight2"], 9))
    return close(t, hud=[H2], cam=cam, bench=False, fw=FW2, flash=flash(t, C["midnight2"], 0.22, 0.35),
                 people=[lena(x=360, y=820, legs=False, pose="stand", turn=0.45, look=0.8, smile=0.9, arms="reach",
                              reach_dir=1, reach=175, z=2, k=ramp(t, at("asked his") - 0.2, at("asked his") + 0.3),
                              mouth=0.2 * ramp(t, at("name first.") - 0.1, at("name first.") + 0.2)),
                         theo(x=720, y=800, legs=False, pose="stand", turn=-0.45, look=-0.8,
                              smile=lerp(0.5, 0.95, ramp(t, at("name first."), at("name first.") + 0.4)), blush=0.5)])


def s_theo(u, t):
    """'It's Theo.'"""
    t0, t1 = C["theo"], C["board"]
    cam = move((680, 840, 1.9), (690, 830, 2.1), t0, t1, t)
    x, y = cam.to_screen(1.0, 720, 640)
    return close(t, hud=[label("THEO", x, y, at("Theo.") + 0.05, t1 + 0.2, size=78, col="#ffe066")], cam=cam,
                 bench=False, fw=FW2,
                 people=[lena(x=360, y=820, legs=False, pose="stand", turn=0.45, look=0.8, smile=1.0, arms="reach",
                              reach_dir=1, reach=175, z=2, k=1.0),
                         theo(x=720, y=800, legs=False, pose="stand", turn=-0.45, look=-0.8, smile=1.0, blush=0.6,
                              arms="reach", reach_dir=-1, reach=150, k=ease_out(ramp(t, t0, t0 + 0.4)),
                              mouth=said(t, "It's Theo."))])


def s_board(u, t):
    """this year, we both missed the last train: the board"""
    t0, t1 = C["board"], C["purpose"]
    cam = move((540, 1000, 1.0), (540, 1010, 1.12), t0, t1, t)
    return table(t, bg="fw", cam=cam,
                 items=[lambda cv, tt: L.fireworks(cv, FW2, tt, a=0.55),
                        lambda cv, tt: L.station_clock(cv, 540, 560, 260, y2(tt)),
                        lambda cv, tt: L.led_board(cv, 70, 1000, BOARD2, tt, w=940)],
                 fg=[snow_fg()])


def s_end(u, t):
    """on purpose: the bench from behind, the sky on fire (the hook, again)"""
    t0 = C["purpose"]
    cam = cam_path([(t0, (540, 1300, 1.08)), (C["endcard"], (540, 1180, 0.9)), (DURATION, (540, 900, 0.7))], t)
    return platform(t, cam=cam, clock=y2(t), fw=FW2, board=BOARD2,
                    people=[lena(x=452, bench=True, fy=1880, lean=0.55),
                            theo(x=640, bench=True, fy=1880, lean=-0.15, back_arms="around", around_side=-1)],
                    exposure=lerp(1.0, 0.82, ease_io(ramp(t, C["endcard"] + 0.3, C["endcard"] + 1.4))))


# =================================================================== overlays
WHITE, YELLOW, RED, PINK, GOLD, BLUE, ORANGE = ((255, 255, 255), (255, 214, 77), (255, 70, 90), (255, 150, 175),
                                                (255, 200, 70), (110, 170, 255), (255, 150, 50))


def stamp(t0, t1, text, col=YELLOW, cy=330, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    shots = [
        S_(0.0, c["face"], h_bench, "hook: the two of them on the bench from behind, fireworks"),
        S_(c["face"], c["dec"], h_face, "hook: his face in the fireworks; NAME: ???"),
        S_(c["dec"], c["stairs"], s_dec, "Dec 31, 23:41: the station clock and the board"),
        S_(c["stairs"], c["leave"], s_stairs, "she runs down the stairs"),
        S_(c["leave"], c["sodid"], s_leave, "the last train leaves"),
        S_(c["sodid"], c["wide"], s_sodid, "so did he: Theo skids in with a bag of clementines"),
        S_(c["wide"], c["phone"], s_wide, "two strangers, one empty platform"),
        S_(c["phone"], c["bag"], s_phone, "her phone: 0%"),
        S_(c["bag"], c["want"], s_bag, "the bag of clementines"),
        S_(c["want"], c["talk"], s_want, "want one?"),
        S_(c["talk"], c["hands"], s_talk, "on the bench: they talk about everything"),
        S_(c["hands"], c["names"], s_hands, "she hands him a segment"),
        S_(c["names"], c["clock"], s_names, "no names: ??? and ???"),
        S_(c["clock"], c["three"], s_clock, "23:59: they look up at the clock"),
        S_(c["three"], c["two"], s_three, "three: the clock"),
        S_(c["two"], c["one"], s_two, "two: their faces"),
        S_(c["one"], c["lit"], s_one, "one: the second hand"),
        S_(c["lit"], c["happy"], s_lit, "midnight: the whole city lights up"),
        S_(c["happy"], c["buses"], s_happy, "happy new year, stranger"),
        S_(c["buses"], c["north"], s_buses, "the night buses"),
        S_(c["north"], c["south"], s_north, "his went north"),
        S_(c["south"], c["window"], s_south, "hers went south"),
        S_(c["window"], c["year"], s_window, "her through the bus window: no number"),
        S_(c["year"], c["clem"], s_year, "the calendar flips; her ticket stub"),
        S_(c["clem"], c["summer"], s_clem, "every clementine"),
        S_(c["summer"], c["later"], s_summer, "every empty platform (summer)"),
        S_(c["later"], c["stairs2"], s_later, "one year later, 23:59"),
        S_(c["stairs2"], c["empty"], s_stairs2, "she runs down the same stairs"),
        S_(c["empty"], c["heard"], s_empty, "the platform is empty"),
        S_(c["heard"], c["breath"], s_heard, "someone running behind her"),
        S_(c["breath"], c["remember"], s_breath, "Theo, out of breath, a bag of clementines"),
        S_(c["remember"], c["either"], s_remember, "I didn't think you'd remember"),
        S_(c["either"], c["three2"], s_either, "I didn't think you would either"),
        S_(c["three2"], c["two2"], s_three2, "three"),
        S_(c["two2"], c["one2"], s_two2, "two: the clock"),
        S_(c["one2"], c["first"], s_one2, "one: they look at each other"),
        S_(c["first"], c["theo"], s_first, "midnight; she asks his name first"),
        S_(c["theo"], c["board"], s_theo, "It's Theo"),
        S_(c["board"], c["purpose"], s_board, "the board: the last train has departed"),
        S_(c["purpose"], DURATION, s_end, "on purpose; the bench and the fireworks; end card"),
    ]
    hook = dict(t1=c["face"] + 0.02, lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=64, spans=[("I spent", WHITE)], cx=W2, cy=170, stroke=8)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=88, spans=[("NEW YEAR'S EVE", YELLOW)], cx=W2, cy=270,
                               stroke=10, emoji=("🎆", 76))),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=64, spans=[("with a", WHITE)], cx=W2, cy=370, stroke=8)),
        dict(t=at("stranger...") - 0.1, item=dict(font=E.F_XBOLD, size=96, spans=[("STRANGER...", YELLOW)], cx=W2,
                                                   cy=475, stroke=10)),
    ])
    overlays = [
        dict(t0=c["face"] + 0.02, t1=c["dec"], anim="pop",
             item=dict(font=E.F_XBOLD, size=64, text="...and never got", cx=W2, cy=200, stroke=8, fill=WHITE)),
        stamp(at("his name.") - 0.05, c["dec"], "HIS NAME", col=YELLOW, cy=320, size=110, emoji=("🤷", 90)),
        dict(t0=0.0, t1=c["dec"], anim="fade", item=dict(font=E.F_SEMI, size=34, text="THE LAST TRAIN", cx=W2, cy=72,
                                                        stroke=4, fill=WHITE)),
        stamp(at("last train leave.") - 0.05, c["sodid"], "THE LAST TRAIN", col=YELLOW, cy=330, size=92,
              emoji=("🚆", 80)),
        stamp(at("So did he.") + 0.05, c["wide"], "SO DID HE", col=WHITE, cy=330, size=110, emoji=("😳", 90)),
        stamp(at("Two strangers.") - 0.02, at("One empty"), "2 STRANGERS", col=WHITE, cy=330, size=96),
        stamp(at("One empty") - 0.02, at("Nineteen"), "1 EMPTY PLATFORM", col=WHITE, cy=330, size=86),
        stamp(at("Nineteen") - 0.02, c["phone"], "19 MIN TO MIDNIGHT", col=YELLOW, cy=330, size=80, emoji=("⏳", 70)),
        stamp(at("phone was") - 0.05, c["bag"], "0%", col=RED, cy=330, size=150, emoji=("📵", 110)),
        stamp(at("clementines.") - 0.05, c["want"], "CLEMENTINES", col=ORANGE, cy=330, size=104, emoji=("🍊", 90)),
        stamp(at("Our worst") - 0.05, c["hands"], "OUR WORST YEAR", col=WHITE, cy=330, size=84, emoji=("😩", 72)),
        stamp(at("wish for.") - 0.1, c["names"], "OUR WISHES", col=YELLOW, cy=330, size=96, emoji=("✨", 80)),
        stamp(at("never said") - 0.05, c["clock"], "NO NAMES", col=YELLOW, cy=330, size=110, emoji=("🤐", 90)),
        stamp(c["n3"] - 0.02, c["two"], "3", col=WHITE, cy=420, size=330, anim="pop"),
        stamp(c["n2"] - 0.02, c["one"], "2", col=WHITE, cy=420, size=330, anim="pop"),
        stamp(c["n1"] - 0.02, c["lit"], "1", col=YELLOW, cy=420, size=330, anim="pop"),
        stamp(c["midnight"] + 0.02, c["happy"], "HAPPY NEW YEAR!", col=YELLOW, cy=360, size=92, emoji=("🎆", 84)),
        stamp(at("stranger.", 1) - 0.05, c["buses"], "...STRANGER", col=WHITE, cy=330, size=100, emoji=("🥲", 84)),
        stamp(at("His went") + 0.05, c["south"], "HIS: NORTH", col=BLUE, cy=330, size=100, emoji=("🚌", 84)),
        stamp(at("Mine went") + 0.05, c["window"], "MINE: SOUTH", col=RED, cy=330, size=100, emoji=("🚌", 84)),
        stamp(at("asked for") - 0.05, at("It felt"), "NO NUMBERS", col=WHITE, cy=330, size=104, emoji=("📵", 86)),
        stamp(at("break the spell.") - 0.05, c["year"], "THE SPELL", col=YELLOW, cy=330, size=104, emoji=("✨", 86)),
        stamp(c["year"] + 0.1, at("Platform Four."), "365 DAYS", col=WHITE, cy=300, size=96, emoji=("📅", 80)),
        stamp(at("Platform Four.") - 0.05, c["clem"], "PLATFORM 4", col=YELLOW, cy=300, size=104, emoji=("🚉", 86)),
        stamp(at("Every clementine.") + 0.1, c["summer"], "EVERY CLEMENTINE", col=ORANGE, cy=330, size=82,
              emoji=("🍊", 72)),
        stamp(at("One year later,") - 0.02, c["stairs2"], "ONE YEAR LATER", col=YELLOW, cy=330, size=100),
        stamp(at("was empty.") - 0.05, c["heard"], "EMPTY", col=WHITE, cy=330, size=120, emoji=("💔", 96)),
        stamp(at("running behind") - 0.05, c["breath"], "SOMEONE...", col=WHITE, cy=330, size=110, emoji=("👀", 90)),
        stamp(at("clementines.", 1) - 0.05, c["remember"], "CLEMENTINES", col=ORANGE, cy=330, size=104,
              emoji=("🍊", 90)),
        stamp(at("remember.") - 0.05, c["either"], "HE REMEMBERED", col=YELLOW, cy=330, size=92, emoji=("🥹", 80)),
        stamp(c["m3"] - 0.02, c["two2"], "3", col=WHITE, cy=420, size=330, anim="pop"),
        stamp(c["m2"] - 0.02, c["one2"], "2", col=WHITE, cy=420, size=330, anim="pop"),
        stamp(c["m1"] - 0.02, c["first"], "1", col=YELLOW, cy=420, size=330, anim="pop"),
        stamp(at("asked his") - 0.05, c["theo"], "WHAT'S YOUR NAME?", col=WHITE, cy=330, size=80, emoji=("🙂", 70)),
        stamp(c["missed"] - 0.05, c["purpose"], "WE MISSED IT", col=WHITE, cy=300, size=100, emoji=("🚆", 84)),
        stamp(at("On purpose.") - 0.03, c["endcard"], "ON PURPOSE", col=YELLOW, cy=330, size=120, emoji=("😉", 96)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.4, item=dict(font=E.F_XBOLD, size=100, text="The Last Train", cx=W2, cy=330, stroke=8,
                                   fill=YELLOW)),
        dict(t=t0 + 0.55, item=dict(font=E.F_XBOLD, size=70, text="on New Year's Eve", cx=W2, cy=440, stroke=7,
                                    fill=WHITE, emoji=("🚉", 64))),
        dict(t=t0 + 1.4, item=dict(font=E.F_XBOLD, size=56, text="Tag someone you'd", cx=W2, cy=1560, stroke=5,
                                   fill=WHITE)),
        dict(t=t0 + 1.55, item=dict(font=E.F_XBOLD, size=56, text="miss a train for", cx=W2, cy=1640, stroke=5,
                                    fill=WHITE, emoji=("🍊", 54))),
    ])
    mute = [(0.0, c["dec"]),
            (c["three"], c["lit"]),
            (c["three2"], c["first"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=mute)


EDIT = build()
