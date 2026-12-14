"""The Time Capsule: a one-off 2D animated short in the style of The Umbrella
Girl, The Paper Planes, The First Date, The Lost Ring, The Snow Heart, The Last
Bus, The Night Shift Notes, The Rival, The Red Thread and Grandpa's Library
Book.

Every frame is drawn in code (tools/toon_capsule.py, on top of the renderer and
the faces and hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Ivy, 20)
  HOOK      her hands lift the lid of a rusty red tin in a hole in the ground:
            on top of everything, zip bags she has never seen, each with an
            age on it.  "Someone had opened it before me."
  2016      her tenth birthday: she and Theo bury the tin under the old oak on
            the hill ("DO NOT OPEN TILL WE'RE 20!!").  Pinky promise.
  AWAY      that winter his family moves six hundred miles away; she waves
            from the snowy pavement.  They lose touch.  She thinks he forgot.
  2026      her twentieth birthday: she goes back alone.  Three steps from the
            oak, toward the swing.  The dirt is soft, like someone dug there.
            Inside: her letter, his letter, their photo, and something new: a
            note for every year.  Age 11: "You weren't here.  Mom drove me nine
            hours.  See you next year."  13: "Still waiting.  I grew four
            inches."  16: "Got my license.  Drove here myself."  19: "One more
            year, Ivy."  Nine years, every birthday, and she never knew.
  TWIST     his letter from when he was ten: "Dear Ivy.  If you're reading
            this... I'm right behind you."  She turns around: Theo, by the
            swing, with a cupcake and one candle.  "Happy birthday, Ivy."
  ENDING    he never missed one.  They bury a new one: open at thirty,
            together.  Pinky promise.

Hidden clues, for rewatchers
  * when she walks up the hill in 2026 the swing is still swinging, and there
    is no wind: someone had just got off it
  * the soft dirt has fresh footprints in it, bigger than hers
  * the trunk has nine notches cut under the carved I+T, one for each year
    he came back (none in 2016, three at 13, and already nine when she walks
    up the hill in 2026)
  * the red minivan he left in (2016) is the one parked on the hill at 11
  * his stripes: a red and white striped T-shirt at ten, and under his jacket
    at 13, 16, 19 and 20
"""
import json
import math
import os
import re
import sys

import numpy as np

import engine as E
import toon as T
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, lerp, smooth

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import toon_capsule as TC  # noqa: E402

R_ = TC.R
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


NUM = {"tenth": "10th", "twentieth": "20th", "twentieth.": "20th.", "eleven.": "11.", "thirteen.": "13.",
       "sixteen.": "16.", "nineteen.": "19.", "nine": "9", "four": "4", "thirty...": "30...", "ten.": "10."}


def _display_words():
    """the captions: numbers as figures ("600 miles.", "age 11.")"""
    out = []
    i = 0
    while i < len(WORDS):
        w, a, b = WORDS[i]
        if _n(w) == "six" and i + 1 < len(WORDS) and _n(WORDS[i + 1][0]) == "hundred":
            out.append(("600", a, WORDS[i + 1][2]))
            i += 2
            continue
        key = w.lower().rstrip(",")
        if key in NUM:
            rep = NUM[key]
            if w[0].isupper():
                rep = rep[0].upper() + rep[1:]
            out.append((rep + ("," if w.endswith(",") else ""), a, b))
        else:
            out.append((w, a, b))
        i += 1
    return out


CAP_WORDS = _display_words()

CUT = 0.10
C = dict(
    bags=at("but someone") - CUT,
    face=at("before me.") - 0.05,
    tenth=at("On my tenth") - CUT,
    buried=at("buried") - 0.05,
    wed=at("We'd open") - CUT,
    pinky=at("Pinky promise?") - CUT,
    pinky2=at("Pinky promise.", 1) - 0.06,
    winter=at("That winter") - CUT,
    miles=at("Six hundred") - CUT,
    lost=at("We lost") - CUT,
    thought=at("I thought") - CUT,
    back=at("On my twentieth", 1) - CUT,
    steps=at("Three steps") - CUT,
    dirt=at("But the dirt") - CUT,
    dug=at("like someone") - 0.05,
    inside=at("Inside was") - CUT,
    my=at("My letter.") - 0.08,
    his=at("His letter.") - 0.06,
    photo=at("Our photo.") - 0.06,
    something=at("And something") - CUT,
    note=at("A note...") - CUT,
    y11=at("Age eleven.") - 0.12,
    n11=at("You weren't") - CUT,
    y13=at("Age thirteen.") - 0.12,
    n13=at("Still waiting.") - CUT,
    y16=at("Age sixteen.") - 0.12,
    n16=at("Got my") - CUT,
    y19=at("Age nineteen.") - 0.12,
    n19=at("One more") - CUT,
    nine=at("He came back") - CUT,
    never=at("And I never") - CUT,
    opened=at("Then I opened") - CUT,
    wrote=at("The one he wrote") - CUT,
    letter=at("Dear Ivy.") - CUT,
    turn=at("I turned") - CUT,
    standing=at("He was standing") - CUT,
    cupcake=at("with a cupcake.") - CUT,
    happy=at("Happy birthday,") - CUT,
    missed=at("He never missed") - CUT,
    new=at("So we buried") - CUT,
    thirty=at("Open at") - CUT,
)
C["endcard"] = end("together.", 1) + 0.45
DURATION = round(C["endcard"] + 3.7, 2)
C["duration"] = DURATION
C["lid"] = 0.25                                   # the hook: her hands start to lift the lid
C["lid_off"] = 1.55                               # the lid is off: the zip bags
C["hit"] = at("before me.")                       # BEFORE ME
C["drop"] = at("buried") + 0.05                   # the tin goes into the hole (2016)
C["link"] = at("promise.", 1) - 0.1               # the little fingers hook
C["drive"] = at("moved") - 0.2                    # the minivan pulls away
C["step1"], C["step2"], C["step3"] = at("Three") + 0.05, at("from") + 0.05, at("toward") + 0.12
C["touch"] = at("soft...") - 0.1                  # her hand on the soft dirt
C["prints"] = at("like someone") + 0.1            # the footprints
C["lidup"] = at("Inside") - 0.05
C["wasnt"] = at("wasn't") - 0.05
C["spread"] = at("for every") - 0.25
C["count"] = at("every birthday.") - 0.1          # the notches start to light
C["nine_w"] = at("Nine years.")
C["tear"] = at("knew.") - 0.1
C["env"] = at("opened his") + 0.05
C["behind"] = at("right behind")                  # I'm right behind you
C["whip"] = at("turned") - 0.05                   # she turns around
C["one"] = at("one candle.")
C["link2"] = at("together.", 1) - 0.25
C["lower"] = at("buried a new") + 0.05
CUES = C                                          # the name the music and mix scripts look for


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


def cam_lerp(a, b, k, rot=0.0, par=1.0):
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z, k=par, rot=rot)


def cam_path(keys, t, par=1.0):
    """keys [(t, (cx, cy, zoom))]: eased moves between them"""
    if t <= keys[0][0]:
        return WD.Camera(*keys[0][1], k=par)
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return cam_lerp(a, b, ease_io((t - t0) / max(1e-6, t1 - t0)), par=par)
    return WD.Camera(*keys[-1][1], k=par)


def move(a, b, t0, t1, t, par=0.6):
    return cam_lerp(a, b, ease_io(ramp(t, t0, t1)), par=par)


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


def keyed(t, keys):
    """piecewise-linear value through keys [(t, v)]"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return lerp(v0, v1, (t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]


def write_keys(lines, spans, start=0):
    """progress keys for handwriting: spans [(t0, t1)] -- one per line, written
    in that window (the pen rests between them); lines before `start` are
    already written"""
    n = sum(len(x) + 1 for x in lines[:start])
    keys = [(-1e9, n)]
    for li, (t0, t1) in enumerate(spans):
        keys.append((t0, n))
        n += len(lines[start + li]) + 1
        keys.append((t1, n))
    return keys


def chip(text_fn, y=250, a_fn=None, col="#ffe8b0", edge="#d8b45a"):
    """a dark rounded chip at the top (a year / age counter)"""
    def fn(cv, t):
        a = a_fn(t) if a_fn else 1.0
        if a <= 0:
            return
        txt = text_fn(t)
        w = 70 + 30 * len(txt)
        with TC.Xf(cv, W2, y):
            cv.drawPath(TC.rrect(-w / 2, -46, w, 92, 46), TC.fill("#120c08", 0.62 * a))
            cv.drawPath(TC.rrect(-w / 2, -46, w, 92, 46), TC.stroke(edge, 3, a=0.8 * a))
            R_.text(cv, txt, 0, 18, TC.F_XBOLD, 52, col, a=a)
    return fn


def year_chip(text, t0, t1, y=200):
    return chip(lambda tt: text, y=y, a_fn=lambda tt: bump(tt, t0, t0 + 0.2, t1 - 0.15, t1))


def ivy(**kw):
    d = dict(who="ivy", age=20)
    d.update(kw)
    return d


def theo(**kw):
    d = dict(who="theo", age=20)
    d.update(kw)
    return d


SPOT = (TC.SPOT_X, TC.ground_y(TC.SPOT_X))


def swing_settle(t0, amp=9.0):
    """the swing still swinging after someone got off it"""
    return lambda t: amp * math.sin((t - t0) * 2.3 + 0.6) * math.exp(-max(0.0, t - t0) * 0.22)


# ================================================================= HOOK
def h_open(u, t):
    lid = ease_io(ramp(t, C["lid"], C["lid_off"]))
    cam = move((540, 1060, 1.12), (540, 1020, 1.3), 0.0, C["bags"], t, par=0.3)
    return base(TC.render_close, kind="ground", hole=1.0, lid=lid, contents="bags", hands="lid", cam=cam, dirt=0.25,
                bloom=0.45)


def h_bags(u, t):
    cam = move((560, 1010, 1.5), (600, 990, 2.3), C["bags"], C["face"], t, par=0.2)
    cam = shake(cam, t, hit(t, C["bags"] + 0.02, 8))
    return base(TC.render_close, kind="ground", hole=1.0, lid=1.0, contents="bags", cam=cam, dirt=0.25, bloom=0.5)


def h_face(u, t):
    k = ease_out(ramp(t, C["face"], C["face"] + 0.25))
    cam = WD.Camera(540, 1000, lerp(1.0, 1.08, ramp(t, C["face"], C["tenth"])), k=0.5)
    cam = shake(cam, t, hit(t, C["hit"], 18))
    return base(TC.render_hill, sky="gold", spot="hole", notches=9, bg_blur=9.0, cam=cam, leaves=6,
                people=[ivy(x=540, y=1010, s=1.6, bot=700, brow_up=0.8 * k, mouth=0.55 * k, smile=0.0, lookv=0.7 - 0.6 * k,
                            look=0.0, arms="tin", tin_y=470, k=1.0, turn=0.05)],
                flash=flash(t, C["hit"], 0.12, 0.25), bloom=0.5)


# ================================================================= 2016
PAST = dict(past=0.72)


def s_tenth(u, t):
    cam = move((500, 1250, 1.7), (510, 1290, 2.05), C["tenth"], C["buried"], t)
    return base(TC.render_hill, sky="gold", spot="hole", notches=0, cam=cam, leaves=8, **PAST,
                hud=[year_chip("2016 · AGE 10", C["tenth"], C["winter"])],
                people=[ivy(age=10, x=400, s=0.42, arms="tin", tin_y=330, smile=1.0, mouth=0.5, turn=0.35, look=0.5),
                        theo(age=10, x=640, s=0.42, plaster=True, arms="side", smile=1.0, mouth=0.6,
                             turn=-0.35, look=-0.5, trowel=True)],
                bloom=0.45)


def s_buried(u, t):
    d = ease_in(ramp(t, C["buried"], C["drop"] + 0.45))
    cover = ramp(t, C["drop"] + 0.6, C["wed"] - 0.05)
    cam = move((540, 1020, 1.15), (540, 1040, 1.3), C["buried"], C["wed"], t, par=0.3)
    return base(TC.render_close, kind="ground", hole=1.0, lid=0.0, contents="old", dirt=0.0, label="old",
                tin_dy=lerp(-420, 0, d), tin_s=lerp(1.12, 1.0, d), hands="place" if cover < 0.05 else None,
                hand_whos=("theo", "ivy"), hand_age=10, cover=cover, cam=cam, **PAST,
                hud=[year_chip("2016 · AGE 10", C["tenth"], C["winter"])], bloom=0.45)


def s_wed(u, t):
    """the masking tape on the lid: DO NOT OPEN TILL WE'RE 20!!"""
    cam = move((540, 1030, 1.6), (520, 1040, 2.6), C["wed"], C["pinky"], t, par=0.3)
    return base(TC.render_close, kind="ground", hole=1.0, lid=0.0, contents="old", dirt=0.0, cam=cam, **PAST,
                hud=[year_chip("2016 · AGE 10", C["tenth"], C["winter"])], bloom=0.45)


def s_pinky(u, t):
    lift = ease_out(ramp(t, C["pinky"] + 0.1, C["pinky"] + 0.5))
    cam = move((560, 1120, 1.0), (560, 1090, 1.12), C["pinky"], C["pinky2"], t)
    return base(TC.render_hill, sky="gold", spot="mound", notches=0, cam=cam, bg_blur=7.0, leaves=6, **PAST,
                hud=[year_chip("2016 · AGE 10", C["tenth"], C["winter"])],
                people=[ivy(age=10, x=300, y=900, s=1.45, bot=800, smile=0.8, mouth=0.3, turn=0.4, look=0.6,
                            arms="side"),
                        theo(age=10, x=790, y=880, s=1.45, bot=800, plaster=True, smile=1.0, mouth=0.5, turn=-0.4,
                             look=-0.6, brow_up=0.4, arms="pinky", k=lift)],
                bloom=0.45)


def s_pinky2(u, t):
    k = ease_out(ramp(t, C["pinky2"], C["link"]))
    return base(TC.render_close, kind="pinky", age=10, k=k, hill_dark=0.75, heart=ramp(t, C["link"] + 0.1, C["link"] + 0.9),
                shake=0.4, spot="mound", **PAST, hud=[year_chip("2016 · AGE 10", C["tenth"], C["winter"])],
                bloom=0.5)


# ================================================================= that winter
WINTER = dict(beanie=("#f2c230", "#c89a20"), pal_over=dict(top="#d8483a", top_sh="#a83226", top_hi="#ec6a5a",
                                                           sleeve="#d8483a", sleeve_sh="#a83226"))


def s_winter(u, t):
    go = max(0.0, t - C["drive"])
    car_x = 700 + 60 * go ** 2 + 120 * go
    cam = move((600, 1360, 1.15), (760, 1420, 1.45), C["winter"], C["miles"], t)
    wave = 0.6 + 0.4 * ramp(t, C["drive"] - 0.4, C["drive"])
    return base(TC.render_street, car_x=car_x, snow=1.0, cam=cam, past=0.55,
                people=[ivy(age=10, x=330, fy=1860, s=0.55, arms="wave", k=wave, smile=0.0, brow=-0.6, mouth=0.15,
                            turn=0.45, look=0.7, **WINTER)],
                bloom=0.45)


def s_miles(u, t):
    k = ramp(t, C["miles"] + 0.1, C["lost"] - 0.15)
    cam = move((560, 980, 1.0), (560, 960, 1.1), C["miles"], C["lost"], t, par=0.0)
    miles = int(round(600 * ease_io(k)))
    return base(TC.render_map, k=k, cam=cam,
                hud=[chip(lambda tt: f"{int(round(600 * ease_io(ramp(tt, C['miles'] + 0.1, C['lost'] - 0.15))))} MILES",
                          y=1700, col="#ffd84d")], bloom=0.35)


def s_lost(u, t):
    sw = 7 * math.sin((t - C["lost"]) * 1.6)
    cam = move((700, 1180, 1.5), (740, 1200, 1.75), C["lost"], C["thought"], t)
    seat_fy = TC.SEAT_Y + 0.42 * 0.64 * (790 - 470)
    return base(TC.render_hill, sky="grey", spot="grass", notches=0, cam=cam, leaves=10, past=0.8, swing=sw,
                people=[ivy(age=10, x=lambda tt: TC.SWING_X + math.sin(math.radians(-sw)) * (TC.SEAT_Y - TC.BRANCH_Y), fy=seat_fy, s=0.42,
                            pose="sit", arms="hold", smile=0.0, brow=-0.6, lookv=0.6, look=-0.2)],
                bloom=0.4)


def s_thought(u, t):
    cam = WD.Camera(540, 980, lerp(1.0, 1.1, ramp(t, C["thought"], C["back"])), k=0.5)
    return base(TC.render_hill, sky="gold", spot="grass", notches=9, cam=cam, bg_blur=10.0, leaves=6,
                people=[ivy(x=560, y=900, s=1.55, bot=760, smile=0.0, brow=-0.7, lookv=0.5, look=-0.3, turn=-0.2,
                            arms="side", tilt=-3)],
                bloom=0.45)


# ================================================================= 2026
def walk_x(x0, x1, t0, t1, t):
    return lerp(x0, x1, ramp(t, t0, t1))


def s_back(u, t):
    t0, t1 = C["back"], C["steps"]
    x = walk_x(1150, 760, t0, t1 + 0.4, t)
    ph = ((1150 - x) / (880 * 0.42)) % 1.0
    cam = move((620, 1160, 1.0), (560, 1220, 1.18), t0, t1, t)
    return base(TC.render_hill, sky="gold", spot="soft", notches=9, cam=cam, leaves=12, swing=swing_settle(t0 - 1.5),
                hud=[year_chip("2026 · AGE 20", t0 + 0.3, C["dirt"])],
                people=[ivy(x=x, s=0.42, pose="walk", ph=ph, arms="side", trowel=True, turn=-0.4, look=-0.6,
                            smile=0.1)],
                bloom=0.45)


def s_steps(u, t):
    t0 = C["steps"]
    keys = [(t0, 0.0), (C["step1"], 0.0), (C["step1"] + 0.4, 1.0), (C["step2"], 1.0), (C["step2"] + 0.4, 2.0),
            (C["step3"], 2.0), (C["step3"] + 0.4, 3.0)]
    n = keyed(t, keys)
    x = TC.OAK_X + 90 + (SPOT[0] - TC.OAK_X - 90) * n / 3
    cam = move((360, 1260, 1.55), (440, 1300, 1.7), t0, C["dirt"], t)
    return base(TC.render_hill, sky="gold", spot="soft", notches=9, cam=cam, leaves=10,
                swing=swing_settle(C["back"] - 1.5),
                hud=[year_chip("2026 · AGE 20", C["back"] + 0.3, C["dirt"])],
                people=[ivy(x=x, s=0.42, pose="walk" if 0 < n % 1 < 1 else "stand", ph=(n * 0.5) % 1.0, arms="side",
                            trowel=True, turn=0.45, look=0.4, lookv=0.5, smile=0.0)],
                bloom=0.45)


def s_dirt(u, t):
    t0 = C["dirt"]
    k = ease_out(ramp(t, C["touch"] - 0.3, C["touch"] + 0.2))
    cam = cam_path([(t0, (520, 1060, 1.25)), (C["prints"], (520, 1040, 1.35)), (C["dug"] + 0.9, (450, 960, 1.9)),
                    (C["inside"], (470, 980, 2.0))], t, par=0.3)
    return base(TC.render_close, kind="ground", hole=0.0, soil="soft", cam=cam, hands="press", press=k,
                bloom=0.45)


def s_dig(u, t):
    t0 = C["dug"] + 1.1
    hole = ease_io(ramp(t, t0, C["inside"] - 0.15))
    cam = move((540, 1060, 1.2), (540, 1030, 1.15), t0, C["inside"], t, par=0.3)
    return base(TC.render_close, kind="ground", hole=hole, soil="soft", lid=0.0, contents="bags", hands="dig",
                dig_ph=(t - t0) * 2.6, cam=cam, bloom=0.45)


def s_inside(u, t):
    lid = ease_io(ramp(t, C["inside"], C["inside"] + 0.8))
    cam = move((540, 1020, 1.2), (540, 1030, 1.4), C["inside"], C["my"], t, par=0.3)
    return base(TC.render_close, kind="ground", hole=1.0, lid=lid, contents="bags", hands="lid", cam=cam, dirt=0.25,
                bloom=0.45)


def s_items(u, t):
    if t < C["his"]:
        it, z0 = "pink", (540, 960, 1.0)
    elif t < C["photo"]:
        it, z0 = "env", (540, 960, 1.0)
    else:
        it, z0 = "photo", (540, 940, 1.0)
    t0 = {"pink": C["my"], "env": C["his"], "photo": C["photo"]}[it]
    cam = move(z0, (z0[0], z0[1], 1.12), t0, t0 + 1.0, t, par=0.2)
    cam = shake(cam, t, hit(t, t0, 6, 0.25))
    return base(TC.render_close, kind="item", item=it, cam=cam, bloom=0.45)


def s_something(u, t):
    cam = move((540, 1020, 1.3), (600, 990, 2.1), C["something"], C["note"], t, par=0.3)
    cam = shake(cam, t, hit(t, C["wasnt"], 7))
    return base(TC.render_close, kind="ground", hole=1.0, lid=1.0, contents="bags", cam=cam, dirt=0.25, bloom=0.5)


def notes_txt(n):
    return f"{n} NOTE" + ("" if n == 1 else "S")


def s_note(u, t):
    n = 9 * ease_io(ramp(t, C["spread"], C["y11"] - 0.15))
    cam = move((540, 960, 1.08), (540, 900, 1.0), C["note"], C["y11"], t, par=0.2)
    return base(TC.render_close, kind="spread", n=n, cam=cam, bloom=0.45,
                hud=[chip(lambda tt: notes_txt(int(min(9, 9 * ease_io(ramp(tt, C['spread'], C['y11'] - 0.15)) + 0.5))),
                          y=1700, a_fn=lambda tt: ramp(tt, C["spread"], C["spread"] + 0.2), col="#ffd84d")])


# ----------------------------------------------------------------- the years
def year_shot(age, sky, notches, people, cars=(), cam=None, t=0.0, t0=0.0, t1=0.0, chip_txt="", swing=0.0,
              height=False):
    return base(TC.render_hill, sky=sky, spot="grass", notches=notches, cam=cam or WD.Camera(), leaves=10,
                cars=list(cars), people=people, height_mark=height, swing=swing,
                hud=[year_chip(chip_txt, t0, t1)], bloom=0.45)


def s_y11(u, t):
    cam = move((660, 1290, 1.7), (640, 1300, 1.85), C["y11"], C["n11"], t)
    return year_shot(11, "bright", 1, [theo(age=11, x=SPOT[0] + 20, s=0.42, pose="kneel", fy=SPOT[1] + 40,
                                            arms="lower", bag=True, k=ease_out(ramp(t, C["y11"], C["n11"])), ground_y=640,
                                            turn=-0.2, smile=0.0, brow=-0.4)],
                     cars=[dict(x=900, y=TC.ground_y(900) + 10, s=0.42, col="#c8402e", kind="minivan")],
                     cam=cam, t=t, t0=C["y11"], t1=C["n11"] + 0.4, chip_txt="2017 · AGE 11")


def note_shot(age, t0, t1, spans, start, t):
    lines = TC.NOTES[age]["lines"]
    prog = keyed(t, write_keys(lines, spans, start=start))
    cam = move((540, 900, 1.0), (540, 900, 1.08), t0, t1, t, par=0.1)
    return base(TC.render_close, kind="note", age=age, progress=prog, cam=cam, bloom=0.45, seed=age,
                hud=[year_chip(f"AGE {age}", t0, t1 + 0.4, y=1700)])


def sent_span(first, last):
    """the time from the first word of `first` to the end of the first `last`
    after it"""
    i, _ = _find(first)
    nth = 0
    while True:
        j, n = _find(last, nth)
        if j >= i:
            return (WORDS[i][1] - 0.04, WORDS[j + n - 1][2] - 0.02)
        nth += 1


def s_n11(u, t):
    spans = [sent_span("You weren't", "here."), sent_span("Mom drove", "hours."), sent_span("See you", "year.")]
    return note_shot(11, C["n11"], C["y13"], spans, 1, t)


def s_y13(u, t):
    cam = move((330, 1250, 1.55), (300, 1220, 1.75), C["y13"], C["n13"], t)
    return year_shot(13, "grey", 3, [theo(age=13, x=TC.OAK_X + 118, s=0.42, arms="side", turn=-0.3, look=-0.4,
                                          smile=0.2, lookv=-0.3)],
                     cam=cam, t=t, t0=C["y13"], t1=C["n13"] + 0.4, chip_txt="2019 · AGE 13", height=True)


def s_n13(u, t):
    spans = [sent_span("Still", "waiting."), sent_span("I grew", "inches.")]
    return note_shot(13, C["n13"], C["y16"], spans, 1, t)


def s_y16(u, t):
    cam = move((700, 1230, 1.4), (700, 1250, 1.55), C["y16"], C["n16"], t)
    return year_shot(16, "bright", 6, [theo(age=16, x=600, s=0.42, arms="wave", k=ease_out(ramp(t, C["y16"],
                                                                                                C["y16"] + 0.4)),
                                            turn=-0.2, smile=1.0, mouth=0.4)],
                     cars=[dict(x=1040, y=TC.ground_y(1040) + 10, s=0.36, col="#3a6ac8", kind="hatch")],
                     cam=cam, t=t, t0=C["y16"], t1=C["n16"] + 0.4, chip_txt="2022 · AGE 16")


def s_n16(u, t):
    spans = [sent_span("Got my", "license."), sent_span("Drove here", "myself.")]
    return note_shot(16, C["n16"], C["y19"], spans, 1, t)


def s_y19(u, t):
    sw = 4 * math.sin((t - C["y19"]) * 1.4)
    seat_fy = TC.SEAT_Y + 0.42 * (790 - 470)
    cam = move((700, 1180, 1.35), (740, 1180, 1.55), C["y19"], C["n19"], t)
    return year_shot(19, "dusk", 9, [theo(age=19, x=lambda tt: TC.SWING_X + math.sin(math.radians(-sw)) * (TC.SEAT_Y - TC.BRANCH_Y),
                                          fy=seat_fy, s=0.42, pose="sit", arms="hold", turn=-0.2, look=-0.5,
                                          smile=0.15, lookv=0.2)],
                     cam=cam, t=t, t0=C["y19"], t1=C["n19"] + 0.4, chip_txt="2025 · AGE 19", swing=sw)


def s_n19(u, t):
    spans = [sent_span("One more", "Ivy.")]
    return note_shot(19, C["n19"], C["nine"], spans, 1, t)


def s_nine(u, t):
    lit = 9.4 * ramp(t, C["count"], C["nine_w"] + 0.4)
    cam = move((540, 1000, 1.0), (540, 1060, 1.06), C["nine"], C["never"], t, par=0.2)
    cam = shake(cam, t, hit(t, C["nine_w"], 10))
    return base(TC.render_close, kind="trunk", notches=9, lit=lit, cam=cam, flash=flash(t, C["nine_w"], 0.12, 0.2),
                bloom=0.55)


def s_never(u, t):
    cam = WD.Camera(540, 960, lerp(1.0, 1.12, ramp(t, C["never"], C["opened"])), k=0.5)
    drop = ramp(t, C["tear"], C["tear"] + 1.0)
    return base(TC.render_hill, sky="gold", spot="hole", notches=9, cam=cam, bg_blur=10.0, leaves=6,
                people=[ivy(x=540, y=930, s=1.75, bot=760, smile=0.0, brow=-0.8, brow_up=0.3, lookv=0.6, look=0.1,
                            tear=0.6 * ramp(t, C["tear"], C["tear"] + 0.4), drop=drop if drop > 0 else None,
                            arms="note", note_y=560, k=1.0, mouth=0.15)],
                bloom=0.45)


def s_opened(u, t):
    op = ease_io(ramp(t, C["env"], C["wrote"] - 0.1))
    cam = move((540, 960, 1.0), (540, 940, 1.1), C["opened"], C["wrote"], t, par=0.2)
    return base(TC.render_close, kind="item", item="env", open=op, cam=cam, bloom=0.45)


def s_wrote(u, t):
    cam = WD.Camera(560, 960, lerp(1.0, 1.08, ramp(t, C["wrote"], C["letter"])), k=0.5)
    return base(TC.render_hill, sky="gold", spot="hole", notches=0, cam=cam, bg_blur=9.0, leaves=6, **PAST,
                hud=[year_chip("2016 · AGE 10", C["wrote"] + 0.1, C["letter"])],
                people=[theo(age=10, x=540, y=880, s=1.6, bot=760, plaster=True, smile=1.0, mouth=0.4, arms="note",
                             note_y=320, k=1.0, look=0.0, brow_up=0.3)],
                bloom=0.45)


LETTER = ["Dear Ivy,", "If you're reading this", "I'm right behind you.", "", "  - Theo (age 10)"]


def s_letter(u, t):
    spans = [sent_span("Dear", "Ivy."), sent_span("If you're", "this..."), sent_span("I'm right", "you.")]
    prog = keyed(t, write_keys(LETTER, spans))
    if t > end("behind you.") + 0.1:
        prog = 1e9
    cam = cam_path([(C["letter"], (540, 700, 1.05)), (C["behind"] - 0.2, (560, 690, 1.15)),
                    (C["behind"] + 0.6, (600, 760, 1.75)), (C["turn"], (610, 770, 1.85))], t, par=0.2)
    return base(TC.render_close, kind="letter", progress=prog, cam=cam, glow=ramp(t, C["behind"], C["behind"] + 0.6),
                bloom=0.5)


def s_turn(u, t):
    k = ease_io(ramp(t, C["whip"], C["whip"] + 0.35))
    cam = WD.Camera(540, 960, lerp(1.05, 1.18, ramp(t, C["turn"], C["standing"])), k=0.5)
    return base(TC.render_hill, sky="gold", spot="hole", notches=9, cam=cam, bg_blur=10.0, leaves=6,
                people=[ivy(x=540, y=930, s=1.75, bot=760, smile=0.0, brow_up=0.4 + 0.4 * k, lookv=lerp(0.6, 0.0, k),
                            look=lerp(0.0, 1.0, k), turn=lerp(0.0, 0.55, k), tear=0.5, mouth=0.25 * k, arms="note",
                            note_y=lerp(560, 620, k), k=1.0, wind=k * 0.6)],
                bloom=0.45)


def s_standing(u, t):
    cam = move((720, 1150, 1.4), (770, 1110, 1.6), C["standing"], C["cupcake"], t)
    return base(TC.render_hill, sky="gold", spot="hole", notches=9, cam=cam, leaves=12, swing=2.0,
                people=[theo(x=860, s=0.42, arms="cupcake", smile=1.0, mouth=0.25, turn=-0.4, look=-0.7, k=1.0),
                        ivy(x=520, y=1420, s=0.9, bot=760, view="back", peek=0.6)],
                bloom=0.5)


def s_cupcake(u, t):
    k = ease_out(ramp(t, C["cupcake"], C["cupcake"] + 0.6))
    cam = cam_path([(C["cupcake"], (540, 1100, 1.0)), (C["one"] - 0.2, (540, 1050, 1.08)),
                    (C["one"] + 0.5, (540, 800, 1.6)), (C["happy"], (540, 790, 1.7))], t, par=0.2)
    return base(TC.render_close, kind="cupcake", k=k, lit=1.0, cam=cam, notches=9, bloom=0.6)


def s_happy(u, t):
    cam = WD.Camera(540, 960, lerp(1.0, 1.1, ramp(t, C["happy"], C["missed"])), k=0.5)
    return base(TC.render_hill, sky="gold", spot="hole", notches=9, cam=cam, bg_blur=10.0, leaves=8,
                people=[theo(x=540, y=900, s=1.75, bot=760, smile=1.0, mouth=0.35, turn=-0.15, look=-0.3,
                             blush=0.3, arms="cupcake", cake_y=300, k=1.0)],
                bloom=0.55)


def s_missed(u, t):
    cam = WD.Camera(540, 960, lerp(1.0, 1.08, ramp(t, C["missed"], C["new"])), k=0.5)
    k = ease_out(ramp(t, C["missed"], C["missed"] + 0.4))
    return base(TC.render_hill, sky="gold", spot="hole", notches=9, cam=cam, bg_blur=10.0, leaves=8,
                people=[ivy(x=540, y=930, s=1.75, bot=760, smile=0.8, eyes_closed=0.55, tear=0.9, arms="mouth", k=k,
                            turn=0.15, look=0.4, blush=0.5)],
                bloom=0.55)


def s_new(u, t):
    d = ease_in(ramp(t, C["new"], C["lower"] + 0.4))
    cover = ramp(t, C["lower"] + 0.5, C["thirty"] - 0.05)
    cam = move((540, 1020, 1.15), (540, 1040, 1.3), C["new"], C["thirty"], t, par=0.3)
    return base(TC.render_close, kind="ground", hole=1.0, lid=0.0, contents="old", dirt=0.0, label="new",
                tin_dy=lerp(-420, 0, d), tin_s=lerp(1.12, 1.0, d), hands="place" if cover < 0.05 else None,
                hand_whos=("theo", "ivy"), hand_age=20, cover=cover * 0.85, cam=cam, bloom=0.45)


def s_thirty(u, t):
    k = ease_out(ramp(t, C["thirty"], C["link2"]))
    return base(TC.render_close, kind="pinky", age=20, k=k, hill_dark=0.8, heart=ramp(t, C["link2"] + 0.1, C["link2"] + 0.9),
                shake=0.3, spot="new", notches=9, bloom=0.55)


def s_end(u, t):
    cam = move((520, 1180, 1.35), (500, 1120, 1.05), C["endcard"], DURATION, t)
    return base(TC.render_hill, sky="gold", spot="new", notches=9, cam=cam, leaves=14, swing=lambda tt: 3 * math.sin(tt),
                people=[ivy(x=SPOT[0] - 70, s=0.42, arms="side", smile=1.0, turn=0.45, look=0.7),
                        theo(x=SPOT[0] + 90, s=0.42, arms="side", smile=1.0, turn=-0.45, look=-0.7)],
                exposure=lerp(1.0, 0.6, ease_io(ramp(t, C["endcard"], C["endcard"] + 0.8))), bloom=0.5)


# =================================================================== overlays
WHITE, YELLOW, RED, PINK, GOLD, BLUE = ((255, 255, 255), (255, 214, 77), (255, 70, 90), (255, 150, 175),
                                        (255, 200, 70), (110, 170, 255))


def stamp(t0, t1, text, col=YELLOW, cy=300, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    shots = [
        S_(0.0, c["bags"], h_open, "hook: her hands lift the lid"),
        S_(c["bags"], c["face"], h_bags, "hook: zip bags she has never seen"),
        S_(c["face"], c["tenth"], h_face, "hook: BEFORE ME"),
        S_(c["tenth"], c["buried"], s_tenth, "2016: the oak, the tin"),
        S_(c["buried"], c["wed"], s_buried, "2016: into the ground"),
        S_(c["wed"], c["pinky"], s_wed, "2016: TILL WE'RE 20"),
        S_(c["pinky"], c["pinky2"], s_pinky, "2016: pinky promise?"),
        S_(c["pinky2"], c["winter"], s_pinky2, "2016: pinky promise."),
        S_(c["winter"], c["miles"], s_winter, "that winter: moving day"),
        S_(c["miles"], c["lost"], s_miles, "600 miles"),
        S_(c["lost"], c["thought"], s_lost, "alone on the swing"),
        S_(c["thought"], c["back"], s_thought, "he forgot me"),
        S_(c["back"], c["steps"], s_back, "2026: back alone, the swing swinging"),
        S_(c["steps"], c["dirt"], s_steps, "three steps"),
        S_(c["dirt"], c["dug"] + 1.1, s_dirt, "the soft dirt, footprints"),
        S_(c["dug"] + 1.1, c["inside"], s_dig, "digging"),
        S_(c["inside"], c["my"], s_inside, "the lid comes off"),
        S_(c["my"], c["something"], s_items, "my letter, his letter, our photo"),
        S_(c["something"], c["note"], s_something, "something new"),
        S_(c["note"], c["y11"], s_note, "a note for every year"),
        S_(c["y11"], c["n11"], s_y11, "age 11 at the oak"),
        S_(c["n11"], c["y13"], s_n11, "note 11"),
        S_(c["y13"], c["n13"], s_y13, "age 13 at the oak"),
        S_(c["n13"], c["y16"], s_n13, "note 13"),
        S_(c["y16"], c["n16"], s_y16, "age 16 at the oak"),
        S_(c["n16"], c["y19"], s_n16, "note 16"),
        S_(c["y19"], c["n19"], s_y19, "age 19 on the swing"),
        S_(c["n19"], c["nine"], s_n19, "note 19"),
        S_(c["nine"], c["never"], s_nine, "nine notches"),
        S_(c["never"], c["opened"], s_never, "and I never knew"),
        S_(c["opened"], c["wrote"], s_opened, "his envelope"),
        S_(c["wrote"], c["letter"], s_wrote, "the one he wrote at ten"),
        S_(c["letter"], c["turn"], s_letter, "I'm right behind you"),
        S_(c["turn"], c["standing"], s_turn, "she turns around"),
        S_(c["standing"], c["cupcake"], s_standing, "him, by the swing"),
        S_(c["cupcake"], c["happy"], s_cupcake, "a cupcake, one candle"),
        S_(c["happy"], c["missed"], s_happy, "happy birthday, Ivy"),
        S_(c["missed"], c["new"], s_missed, "he never missed one"),
        S_(c["new"], c["thirty"], s_new, "a new one"),
        S_(c["thirty"], c["endcard"], s_thirty, "open at thirty, together"),
        S_(c["endcard"], DURATION, s_end, "end card"),
    ]
    hook = dict(t1=c["tenth"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=70, spans=[("I opened our ", WHITE), ("TIME CAPSULE", YELLOW)],
                               cx=W2, cy=290, stroke=8)),
        dict(t=at("alone...") - 0.1, item=dict(font=E.F_XBOLD, size=70, spans=[("alone...", WHITE)], cx=W2, cy=385,
                                               stroke=8)),
        dict(t=at("someone") - 0.1, item=dict(font=E.F_XBOLD, size=70, spans=[("but someone opened it", WHITE)],
                                              cx=W2, cy=500, stroke=8)),
        dict(t=at("before me.") - 0.08, item=dict(font=E.F_XBOLD, size=120, spans=[("BEFORE ME", YELLOW)], cx=W2,
                                                  cy=640, stroke=10, emoji=("⏳", 96))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["tenth"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE TIME CAPSULE",
                                                          cx=W2, cy=186, stroke=4, fill=WHITE)),
        stamp(c["wed"] + 0.15, c["pinky"], "OPEN AT 20", col=YELLOW, cy=330, size=110, emoji=("🤞", 92)),
        stamp(c["link"] + 0.05, c["winter"], "PROMISE", col=PINK, cy=330, size=110),
        stamp(c["winter"] + 0.1, c["miles"], "THAT WINTER", col=WHITE, cy=330, size=96, anim="fade"),
        stamp(c["step1"], c["step2"], "1", col=YELLOW, cy=420, size=200),
        stamp(c["step2"], c["step3"], "2", col=YELLOW, cy=420, size=200),
        stamp(c["step3"], c["dirt"], "3", col=YELLOW, cy=420, size=200),
        stamp(c["prints"] + 0.2, c["dug"] + 1.1, "FOOTPRINTS?", col=WHITE, cy=330, size=96),
        stamp(c["wasnt"] + 0.05, c["note"], "NOT OURS", col=RED, cy=330, size=110),
        stamp(c["nine_w"] + 0.02, c["never"], "9 YEARS", col=YELLOW, cy=330, size=130),
        stamp(c["behind"] + 0.05, c["turn"], "RIGHT BEHIND YOU", col=YELLOW, cy=1170, size=84, anim="fade"),
        stamp(c["one"] + 0.2, c["happy"], "1 CANDLE", col=YELLOW, cy=330, size=110, emoji=("🕯️", 92)),
        stamp(c["lower"] + 0.2, c["thirty"], "OPEN AT 30", col=YELLOW, cy=330, size=110),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=104, text="The Time", cx=W2, cy=380, stroke=8, fill=YELLOW)),
        dict(t=t0 + 0.45, item=dict(font=E.F_XBOLD, size=104, text="Capsule", cx=W2, cy=500, stroke=8,
                                    fill=YELLOW, emoji=("⏳", 88))),
        dict(t=t0 + 1.4, item=dict(font=E.F_XBOLD, size=58, text="Tag the friend", cx=W2, cy=1540, stroke=5,
                                   fill=WHITE)),
        dict(t=t0 + 1.6, item=dict(font=E.F_XBOLD, size=58, text="who'd keep the promise", cx=W2, cy=1620, stroke=5,
                                   fill=WHITE, emoji=("⭐", 56))),
    ])
    mute = [(0.0, c["tenth"]),
            (c["n11"], c["y13"]),
            (c["n13"], c["y16"]),
            (c["n16"], c["y19"]),
            (c["n19"], c["nine"]),
            (c["letter"], c["turn"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=CAP_WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1440, overlays=overlays, caption_mute=mute)


EDIT = build()
