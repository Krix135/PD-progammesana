"""The First Date: a one-off 2D animated short in the style of The Umbrella Girl
and The Paper Planes.

Every frame is drawn in code (tools/toon_date.py, on top of the Umbrella Girl
renderer and the Paper Planes people): no photos, no AI images.  Every cut is
cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the whole film.

Story (told by Lily, their granddaughter)
  HOOK      four seasons, four first dates, one bench, one yellow rose: the
            DATE counter flies from #1 to #1,200.  "My grandpa has been on
            twelve hundred first dates... with the same woman."
  ROUTINE   10:00 on his watch; the suit in the hall mirror (a wedding photo
            and a note tucked in its frame); the florist; the walk to the lake.
  THE DATE  "Excuse me. Is this seat taken?" / "It is now." / "Would you go on
            a date with me?" / "I don't usually do this... but yes."
  WHY       a time-lapse to dusk: by tonight she won't remember him.  Married
            fifty-five years; the fridge full of notes (keys, names... HENRY -
            your husband).  He takes his own photo down and starts making her
            fall in love instead, every single morning.  His notebook: Date 1,
            "She said yes."  Date 907, "She held my hand."
  1,201     a grey day.  "I'm sorry... I'm waiting for someone."  "Who?"  "My
            husband.  He comes every morning at ten... with a yellow rose.  I
            can't remember his face... but I know he'll come."  "Then... may I
            wait with you?"
  PAYOFF    she looks at the rose, then at him, and the light turns gold:
            "You're late, Henry."  "I'm here now, love."  Just for a moment, she
            remembered.  Tomorrow is date 1,202; the rose is already on his sill.

Hidden clues, for rewatchers
  * the hall mirror: the 1971 wedding photo (her bouquet is yellow roses) and
    a note in his writing, "Bench by the lake. 10 o'clock. Yellow rose."
  * the same photo hangs on her sitting-room wall, above the rose she can't
    place
  * the bench: "H + E 1971" is carved by his shoulder in every park shot
  * Date 212 in the notebook: "Rain. She shared her umbrella."
"""
import json
import math
import os
import re

import engine as E
import toon as T
import toon_date as D
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, lerp, smooth

HERE = os.path.dirname(os.path.abspath(__file__))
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
    h2=at("hundred") - 0.5,
    h3=at("first dates") - 0.5,
    h4=at("first dates") + 0.15,
    same=at("with the same") - 0.25,
    every=at("Every morning") - CUT,
    suit=at("he puts") - CUT,
    buys=at("buys") - CUT,
    walks=at("and walks") - CUT,
    excuse=at("Excuse me") - CUT,
    seat=at("Is this seat") - CUT,
    now=at("It is now") - CUT,
    would=at("Would you") - CUT,
    go=at("go on a date") - CUT,
    usually=at("I don't usually") - CUT,
    yes=at("but yes") - CUT,
    how=at("So how can") - CUT,
    tonight=at("Because by") - CUT,
    wont=at("she won't") - CUT,
    married=at("They've been") - CUT,
    keys=at("First she forgot") - CUT,
    names=at("then our names") - CUT,
    him=at("then him") - CUT,
    stopped=at("So Grandpa") - CUT,
    love=at("and started") - CUT,
    single=at("Every single") - CUT,
    writes=at("He writes") - CUT,
    d1=at("Date one") - CUT,
    d907=at("Date nine") - CUT,
    held=at("She held") - CUT,
    until=at("Until date") - CUT,
    excuse2=at("Excuse me", 1) - CUT,
    seat2=at("Is this seat", 1) - CUT,
    sorry=at("I'm sorry") - CUT,
    waiting=at("I'm waiting") - CUT,
    who=at("Who") - CUT,
    husband=at("My husband") - CUT,
    comes=at("He comes") - CUT,
    yrose=at("with a yellow rose") - CUT,
    face=at("I can't remember") - CUT,
    know=at("but I know") - CUT,
    tearh=end("he'll come") + 0.35,
    then=at("Then may") - CUT,
    sits=end("wait with you") + 0.3,
    looked=at("She looked") - CUT,
    athim=at("then at him") - CUT,
    late=at("You're late") - CUT,
    here=at("I'm here now") - CUT,
    moment=at("Just for a") - CUT,
    remembered=at("she remembered") - CUT,
    tomorrow=at("Tomorrow") - CUT,
    bought=at("He's already") - CUT,
)
C["last"] = end("already bought the rose") + 0.2
C["endcard"] = C["last"] + 0.7
DURATION = round(C["endcard"] + 4.8, 2)
C["duration"] = DURATION
CUES = C                                     # the name the music and mix scripts look for
C["ten"] = at("ten") + 0.05                  # the watch reaches 10:00
C["give"] = at("yes") - 0.15                 # the rose changes hands
C["drop1201"] = C["until"]                    # the music stops
C["gold"] = at("then at him") + 0.2           # the light turns
C["swell"] = C["late"]

BX, GY, FS = D.BX, D.GY, D.FS
EX, HX, SF, STF = D.ELLIE_X, D.HENRY_X, D.SEATED_FACE, D.STAND_FACE
HSX, HSY, HS = BX + 440, STF - 20, FS * 1.04       # Henry standing beside the bench
ROSE = D.rose_holder()
SMELL = D.rose_holder(stem=0.45)
FLORIST = dict(who="florist", sleeve="florist", young=True, ring=False, **{"from": 1})
HEN = dict(who="henry", sleeve="suit", **{"from": -1})
ELL = dict(who="ellie", sleeve="lilac", **{"from": 1})
LAMP = (1.0, 0.9, 0.78)


# ================================================================= helpers
def base(render, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.35)
    st.update(kw)
    return st


def park(**kw):
    return base(D.render_park, **kw)


def lake(**kw):
    return base(D.render_lake, **kw)


def room(**kw):
    return base(D.render_room, **kw)


def close(**kw):
    return base(D.render_close, **kw)


def ramp(u, a, b):
    return clamp((u - a) / max(1e-6, b - a))


def cam_lerp(a, b, k):
    """(cx, cy, zoom) -> (cx, cy, zoom), zoom interpolated in log space"""
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z)


def talk(t, amt=0.5):
    """mouth opening while a word of the voiceover is being said"""
    for w, a, b in WORDS:
        if a <= t < b:
            return 0.12 + amt * abs(math.sin((t - a) * 13.0))
        if a > t:
            break
    return 0.0


def E_(**kw):
    """Ellie, seated on the left of the bench"""
    d = dict(who="ellie", pose="sit", layer="sit", x=EX, y=SF, s=FS, turn=0.3, look=0.6)
    d.update(kw)
    return d


def H_(**kw):
    """Henry, seated on the right"""
    d = dict(who="henry", pose="sit", layer="sit", x=HX, y=SF - 12, s=FS * 1.04, turn=-0.3, look=-0.6)
    d.update(kw)
    return d


def Hst(**kw):
    """Henry standing beside the bench, on her right"""
    d = dict(who="henry", pose="stand", layer="stand", x=HSX, y=HSY, s=HS, turn=-0.3, look=-0.5, lookv=0.3)
    d.update(kw)
    return d


TWO_STAND = (680, 1320, 1.4)
TWO_SIT = (BX, 1380, 1.55)
ELLIE_CU = (EX + 10, SF + 60, 4.2)
HENRY_CU = (HX - 10, SF + 40, 4.4)
HENRY_ST_CU = (HSX - 6, HSY + 80, 3.6)


def season_kw(season):
    return dict(summer=dict(tod="morning", season="summer"),
                winter=dict(tod="winter", season="winter", snowfall=0.6),
                autumn=dict(tod="autumn", season="autumn", leaves=0.5),
                spring=dict(tod="spring", season="spring", petals=0.8),
                golden=dict(tod="golden", season="summer"))[season]


def dressed(season, d):
    if season == "winter":
        d = dict(d, outfit="coat", hat=True)
    return d


# ================================================================= HOOK
def offer_shot(season, react, z0, z1):
    """one of the hook's first dates: he offers the rose, she reacts
    (react: 'chest' delighted, 'laugh', 'smell' (she has it already))"""
    def fn(u, t):
        cam = WD.Camera(BX + 20, 1360, lerp(z0, z1, ease_out(clamp(u / 1.2))))
        if react == "smell":
            people = [dressed(season, E_(arms="smell", k=1.0, holding=SMELL, eyes_closed=0.9, turn=0.15, look=0.4,
                                         smile=0.9, blush=0.5)),
                      dressed(season, H_(arms="lap", smile=0.8))]
        else:
            people = [dressed(season, E_(arms="chest", smile=1.0 if react == "laugh" else 0.85,
                                         mouth=0.35 if react == "laugh" else 0.1, blush=0.5,
                                         eyes_closed=0.5 if react == "laugh" else 0.0, brow_up=0.4)),
                      dressed(season, H_(arms="offer", side=-1, k=1.0, holding=ROSE, smile=0.7))]
        return park(cam=cam, people=people, **season_kw(season))
    return fn


def h_same(u, t):
    k = u / (C["every"] - C["same"])
    return park(tod="morning", cam=cam_lerp((EX + 10, SF + 70, 3.9), (EX + 10, SF + 60, 4.5), ease_out(k)),
                people=[E_(arms="smell", k=1.0, holding=SMELL, eyes_closed=lerp(0.95, 0.0, ramp(u, 1.1, 1.4)),
                           turn=0.15, look=0.5, smile=0.85, blush=0.5),
                        H_(arms="lap", smile=0.7)])


# ================================================================= ROUTINE
def s_watch(u, t):
    tick = 0.24
    n = math.ceil((C["ten"] - t) / tick)
    if n > 0:
        hh, mm, ss = 9, 59, 60 - n
    else:
        hh, mm, ss = 10, 0, min(59, -n)
    k = u / (C["suit"] - C["every"])
    st = close(tod="morning", items=[D.watch_item(hh, mm, ss)], bg=("#efe2c8", "#b8a07a"),
               cam=WD.Camera(lerp(470, 430, k), 980, lerp(1.0, 1.12, ease_io(k))), bokeh_cols=("#fff4d6", "#ffd9a0"))
    return st


def s_suit(u, t):
    k = u / (C["buys"] - C["suit"])
    return room(room="hall", cam=WD.Camera(lerp(560, 600, k), lerp(900, 840, k), lerp(1.12, 1.3, ease_io(k))),
                henry=dict(arms="tie", turn=0.08, look=0.05, lookv=0.1, smile=lerp(0.2, 0.55, ramp(u, 0.6, 1.2)),
                           brow_up=0.1))


def s_buys(u, t):
    k = ease_io(ramp(u, 0.15, 1.35))
    kk = clamp(0.5 + 0.5 * ramp(u, 1.1, 1.6)) if u > 1.1 else k * 0.5
    return close(tod="morning", items=[D.rose_pass(FLORIST, HEN, kk, taker_k=k)], bg_fn=D.florist_bg,
                 bg=("#f4ead8", "#c9b89a"), cam=WD.Camera(540, lerp(980, 940, u / 1.8), lerp(1.0, 1.06, u / 1.8)),
                 key_at=(900, 300))


def s_walks(u, t):
    k = u / (C["excuse"] - C["walks"])
    return lake(tod="morning", bench=(540, 1700, 0.3),
                sitters=[dict(who="ellie", pose="sit", x=540 - 90, y=1700 - 900 * 0.3, s=0.3)],
                walker=dict(who="henry", pose="walk", x=lerp(700, 650, k), y=lerp(1520, 1430, k), s=lerp(0.7, 0.6, k),
                            phase=u * 1.9, holding=ROSE),
                cam=WD.Camera(540, lerp(1330, 1290, k), lerp(1.0, 1.08, k)))


# ================================================================= THE FIRST DATE (date #1,200)
def s_excuse(u, t):
    k = u / (C["seat"] - C["excuse"])
    return park(tod="morning", cam=cam_lerp(TWO_STAND, (680, 1310, 1.48), ease_io(k)),
                people=[E_(arms="lap", look=0.6, lookv=-0.3, smile=lerp(0.1, 0.35, k), brow_up=0.4),
                        Hst(arms="behind", smile=0.45, mouth=talk(t))])


def s_seat(u, t):
    k = u / (C["now"] - C["seat"])
    return park(tod="morning", cam=cam_lerp(HENRY_ST_CU, (HSX - 6, HSY + 70, 3.9), ease_io(k)),
                people=[E_(arms="lap", lookv=-0.3), Hst(arms="behind", smile=0.5, brow_up=0.35, mouth=talk(t))])


def s_now(u, t):
    k = u / (C["would"] - C["now"])
    return park(tod="morning", cam=cam_lerp((EX + 80, SF + 150, 2.7), (EX + 70, SF + 140, 2.95), ease_io(k)),
                people=[E_(arms="pat", side=1, k=0.0, look=0.7, lookv=-0.35, smile=0.9, blush=0.3,
                           mouth=talk(t, 0.4)), Hst(arms="behind", smile=0.5)])


def s_would(u, t):
    k = u / (C["go"] - C["would"])
    return park(tod="morning", cam=cam_lerp(HENRY_CU, (HX - 10, SF + 40, 4.7), ease_io(k)),
                people=[E_(arms="lap", rose=None), H_(arms="offer", side=-1, k=0.0, holding=ROSE, smile=0.3,
                                                      brow_up=0.5, look=lerp(-0.2, -0.6, ramp(u, 0.3, 0.7)),
                                                      lookv=lerp(0.4, 0.0, ramp(u, 0.3, 0.7)), mouth=talk(t))])


def s_go(u, t):
    k = u / (C["usually"] - C["go"])
    ko = ease_io(ramp(u, 0.2, 1.3))
    return park(tod="morning", cam=cam_lerp(TWO_SIT, (BX, 1375, 1.7), ease_io(k)),
                people=[E_(arms="lap", smile=lerp(0.3, 0.75, ko), brow_up=lerp(0.2, 0.5, ko), blush=0.5 * ko,
                           lookv=lerp(0.0, 0.2, ko)),
                        H_(arms="offer", side=-1, k=ko, holding=ROSE, smile=0.45, brow_up=0.3, mouth=talk(t))])


def s_usually(u, t):
    k = u / (C["yes"] - C["usually"])
    up = ramp(u, 1.0, 1.4)
    return park(tod="morning", cam=cam_lerp((EX + 10, SF + 60, 4.0), (EX + 10, SF + 55, 4.5), ease_io(k)),
                people=[E_(arms="lap", look=lerp(0.2, 0.6, up), lookv=lerp(0.45, 0.0, up), smile=lerp(0.5, 0.8, up),
                           blush=0.6, mouth=talk(t, 0.4)), H_(arms="offer", side=-1, k=1.0, holding=ROSE)])


def s_yes(u, t):
    k = ease_io(ramp(u, 0.0, 0.9))
    kk = k * 0.5 if u < 0.9 else 0.5 + 0.5 * ramp(u, 0.9, 1.5)
    return close(tod="summer", items=[D.rose_pass(HEN, ELL, kk, taker_k=k)],
                 cam=WD.Camera(540, 960, lerp(1.0, 1.07, u / 1.7)), key_at=(900, 200))


# ================================================================= WHY
def s_how(u, t):
    d = C["tonight"] - C["how"]
    k = u / d
    tod = ("morning", "golden", ramp(k, 0.0, 0.55)) if k < 0.55 else ("golden", "dusk", ramp(k, 0.55, 1.0))
    sun = (lerp(640, 780, k), lerp(700, 1010, ease_in(k)), lerp(50, 64, k))
    return lake(tod=tod, tw=t + u * 9.0, sun=sun, lamp_on=ramp(k, 0.7, 0.95),
                sitters=[dict(who="ellie", pose="sit", x=540 - 170, y=2060 - 900 * 0.55, s=0.55),
                         dict(who="henry", pose="sit", x=540 + 170, y=2060 - 900 * 0.55, s=0.55 * 1.04)],
                cam=WD.Camera(540, lerp(1575, 1560, k), lerp(1.3, 1.38, k)))


def s_tonight(u, t):
    k = u / (C["wont"] - C["tonight"])
    return room(room="evening", cam=WD.Camera(lerp(540, 560, k), 960, lerp(1.0, 1.1, ease_io(k))),
                ellie=dict(arms="lap", turn=0.45, look=0.8, lookv=0.2, smile=0.15))


def s_wont(u, t):
    k = u / (C["married"] - C["wont"])
    return room(room="evening", cam=cam_lerp((620, 860, 1.9), (600, 830, 2.15), ease_io(k)),
                ellie=dict(arms="lap", turn=0.45, look=0.85, lookv=0.25, smile=0.0, brow_up=0.6,
                           mouth=0.08 + 0.1 * ramp(u, 0.8, 1.2)))


def s_married(u, t):
    k = u / (C["keys"] - C["married"])
    return close(tod="dusk", amb=(0.95, 0.88, 0.85), items=[lambda cv, tt: D.wedding_print(cv, 540, 900, 2.0, rot=-3)],
                 bg=("#5a4a6a", "#2a2236"), bokeh_cols=("#ffcf8a", "#c9a0e0"),
                 cam=WD.Camera(540, lerp(960, 900, k), lerp(1.0, 1.12, ease_io(k))), key_at=(800, 300))


def fridge(cam, peel=0.0, hand_k=0.0):
    return close(tod="morning", amb=(1.0, 0.98, 0.95), items=[D.fridge_item(peel, hand_k)], bg=("#ddd", "#bbb"),
                 cam=cam, key_at=(700, 200), key_mul=0.4)


def s_keys(u, t):
    k = u / (C["names"] - C["keys"])
    return fridge(cam_lerp((560, -860, 1.45), (540, -760, 1.3), ease_io(k)))


def s_names(u, t):
    k = u / (C["him"] - C["names"])
    return fridge(cam_lerp((540, -60, 1.0), (540, 330, 1.1), ease_io(k)))


def s_him(u, t):
    k = u / (C["stopped"] - C["him"])
    return fridge(cam_lerp((560, 850, 1.3), (545, 870, 1.6), ease_out(k)))


def s_stopped(u, t):
    return fridge(cam_lerp((580, 900, 1.35), (640, 950, 1.2), ease_io(u / 2.7)), peel=ramp(u, 1.2, 2.4),
                  hand_k=ramp(u, 0.1, 1.0))


def s_love(u, t):
    k = u / (C["single"] - C["love"])
    return park(cam=cam_lerp((BX + 20, 1360, 1.8), (BX + 20, 1350, 2.0), ease_io(k)),
                people=[E_(arms="smell", k=1.0, holding=SMELL, eyes_closed=lerp(0.9, 0.0, ramp(u, 1.2, 1.6)),
                           turn=0.15, look=0.5, smile=0.9, blush=0.6),
                        H_(arms="lap", smile=0.85)], **season_kw("spring"))


def single_shot(season, react):
    def fn(u, t):
        return offer_shot(season, react, 1.85, 1.95)(u, t)
    return fn


# ----------------------------------------------------------------- the notebook
def book(items, cam=None, **kw):
    return close(tod="dusk", amb=LAMP, key_mul=0.3, items=items, bg=("#3a2a20", "#1a120c"),
                 bokeh_cols=("#ffcf8a",), cam=cam or WD.Camera(), **kw)


def s_writes(u, t):
    k = u / (C["d1"] - C["writes"])
    head, lines, _ = D.NOTE_PAGES[7]
    total = len(head) + 1 + 3 + sum(len(s) + 1 for s in lines)
    prog = lerp(0, total * 0.85, ramp(u, 0.0, 1.8))
    return book([D.notebook_item(7, prog)], cam=WD.Camera(560, lerp(1000, 960, k), lerp(1.05, 1.15, k)))


def s_d1(u, t):
    d = C["d907"] - C["d1"]
    k = u / d
    flip = ramp(u, d - 0.4, d)
    return book([D.notebook_item(0, 1e9, flip=flip, next_page=1, hand=False, shaky=0.05, rose_on=True)],
                cam=WD.Camera(540, lerp(920, 880, k), lerp(1.05, 1.18, ease_io(clamp(k / 0.85)))))


def s_d907(u, t):
    d = C["held"] - C["d907"]
    # flip through 43, 212, 388, 560 to 907
    pages = [1, 2, 3, 4, 5]
    per = 0.2
    i = min(len(pages) - 1, int(u / per))
    if u < per * (len(pages) - 1):
        fl = (u - i * per) / per
        item = D.notebook_item(pages[i], 1e9, flip=fl, next_page=pages[i + 1], hand=False, shaky=0.15)
    else:
        item = D.notebook_item(5, 1e9, hand=False, shaky=0.2)
    k = u / d
    return book([item], cam=WD.Camera(540, lerp(940, 900, k), lerp(1.05, 1.15, ease_io(k))))


def s_held(u, t):
    k = u / (C["until"] - C["held"])
    return close(tod="spring", items=[D.hands_item(ramp(u, 0.15, 1.3), squeeze=ramp(u, 1.5, 2.0))],
                 bg_fn=D.bench_wood_bg, bg_blur=4, cam=WD.Camera(560, lerp(1060, 1100, k), lerp(1.0, 1.08, k)),
                 key_at=(800, 200))


# ================================================================= DATE #1,201 (grey)
GREY = dict(tod="grey", wind=0.7, ducks=False, clouds=1.0)


def s_until(u, t):
    k = u / (C["excuse2"] - C["until"])
    return lake(bench=(540, 1700, 0.3), sun=None,
                sitters=[dict(who="ellie", pose="sit", x=540 - 90, y=1700 - 900 * 0.3, s=0.3)],
                walker=dict(who="henry", pose="walk", x=lerp(690, 640, k), y=lerp(1520, 1440, k), s=lerp(0.7, 0.6, k),
                            phase=u * 1.6, holding=ROSE),
                cam=WD.Camera(540, lerp(1330, 1300, k), lerp(1.0, 1.06, k)), **GREY)


def s_excuse2(u, t):
    k = u / (C["seat2"] - C["excuse2"])
    return park(cam=cam_lerp(TWO_STAND, (680, 1310, 1.48), ease_io(k)),
                people=[E_(arms="lap", look=0.6, lookv=-0.3, smile=0.05, brow_up=0.2),
                        Hst(arms="behind", smile=0.45, mouth=talk(t))], **GREY)


def s_seat2(u, t):
    k = u / (C["sorry"] - C["seat2"])
    return park(cam=cam_lerp(HENRY_ST_CU, (HSX - 6, HSY + 70, 3.9), ease_io(k)),
                people=[E_(arms="lap"), Hst(arms="behind", smile=0.55, brow_up=0.35, mouth=talk(t))], **GREY)


def s_sorry(u, t):
    k = u / (C["waiting"] - C["sorry"])
    return park(cam=cam_lerp(ELLIE_CU, (EX + 10, SF + 55, 4.5), ease_io(k)),
                people=[E_(arms="lap", look=0.65, lookv=-0.3, smile=0.1, brow=-0.3, mouth=talk(t, 0.35)),
                        Hst(arms="behind")], **GREY)


def s_waiting(u, t):
    k = u / (C["who"] - C["waiting"])
    lk = ramp(u, 0.2, 0.7)
    return park(cam=cam_lerp((EX + 60, SF + 160, 2.5), (EX + 50, SF + 150, 2.75), ease_io(k)),
                people=[E_(arms="lap", turn=lerp(0.3, -0.25, lk), look=lerp(0.6, -0.7, lk), lookv=0.0, smile=0.2,
                           mouth=talk(t, 0.35)), Hst(arms="behind", smile=0.3)], **GREY)


def s_who(u, t):
    k = u / (C["husband"] - C["who"])
    return park(cam=cam_lerp((HSX - 6, HSY + 60, 4.0), (HSX - 6, HSY + 50, 4.5), ease_io(k)),
                people=[E_(arms="lap"), Hst(arms="behind", smile=lerp(0.4, 0.0, ramp(u, 0, 0.6)), brow_up=0.5,
                                            mouth=talk(t, 0.3))], **GREY)


def s_husband(u, t):
    k = u / (C["comes"] - C["husband"])
    return park(cam=cam_lerp(ELLIE_CU, (EX + 10, SF + 55, 4.6), ease_io(k)),
                people=[E_(arms="lap", turn=-0.1, look=-0.4, lookv=-0.1, smile=0.55, blush=0.3,
                           mouth=talk(t, 0.35)), Hst(arms="behind")], **GREY)


def s_comes(u, t):
    k = u / (C["yrose"] - C["comes"])
    return park(cam=cam_lerp((HSX - 6, HSY + 55, 4.3), (HSX - 6, HSY + 45, 5.0), ease_io(k)),
                people=[E_(arms="lap"), Hst(arms="behind", smile=0.12, brow_up=0.55, mouth=0.15, tear=lerp(0.1, 0.55, k),
                                            look=-0.45, lookv=0.35)], **GREY)


def s_yrose(u, t):
    k = u / (C["face"] - C["yrose"])
    return close(items=[D.rose_pass(HEN, None, 0.0, tremble=lerp(0.6, 1.0, k))],
                 cam=WD.Camera(540, lerp(900, 860, k), lerp(1.0, 1.1, k)), bg=("#a9b0b8", "#56616c"),
                 bokeh_cols=("#d6dde6", "#8e98a2"), **GREY)


def s_face(u, t):
    k = u / (C["know"] - C["face"])
    return close(items=[D.ring_item(ramp(u, 0.4, 1.6), t0=C["face"])], bg=("#5f6f8c", "#3a4458"),
                 bokeh_cols=("#d6dde6", "#8e98a2"), cam=WD.Camera(500, 1120, lerp(1.0, 1.1, k)), **GREY)


def s_know(u, t):
    k = u / (C["tearh"] - C["know"])
    return park(cam=cam_lerp(ELLIE_CU, (EX + 10, SF + 55, 4.7), ease_io(k)),
                people=[E_(arms="lap", turn=-0.15, look=-0.6, lookv=0.0, smile=0.4, mouth=talk(t, 0.35)),
                        Hst(arms="behind")], **GREY)


def s_tearh(u, t):
    k = u / (C["then"] - C["tearh"])
    return park(cam=cam_lerp((HSX - 6, HSY + 40, 5.0), (HSX - 6, HSY + 35, 5.5), ease_io(k)),
                people=[E_(arms="lap"), Hst(arms="behind", smile=0.05, brow_up=0.6, tear=0.9, drop=ramp(u, 0.1, 1.1),
                                            look=-0.45, lookv=0.35, eyes_closed=0.25)], **GREY)


def s_then(u, t):
    k = u / (C["sits"] - C["then"])
    return park(cam=cam_lerp((HSX - 6, HSY + 60, 4.4), (HSX - 6, HSY + 55, 4.8), ease_io(k)),
                people=[E_(arms="lap"), Hst(arms="behind", smile=lerp(0.1, 0.45, ramp(u, 1.0, 1.8)), brow_up=0.5,
                                            tear=1.0, look=-0.5, lookv=0.3, mouth=talk(t, 0.35))], **GREY)


def s_sits(u, t):
    k = u / (C["looked"] - C["sits"])
    return park(cam=WD.Camera(BX, lerp(1310, 1320, k), lerp(1.05, 1.12, k)),
                people=[E_(arms="lap", turn=0.0, look=0.0, smile=0.1),
                        H_(arms="offer", side=-1, k=0.0, holding=ROSE, turn=0.0, look=0.0, smile=0.1)], **GREY)


def gold_k(t):
    """grey -> gold: it starts warming as she looks at the rose"""
    return ease_io(clamp((t - C["looked"] - 0.4) / (C["late"] + 0.6 - C["looked"] - 0.4)))


def golden_state(t):
    g = gold_k(t)
    return dict(tod=("grey", "golden", g), wind=0.7 * (1 - g), ducks=g > 0.6, clouds=lerp(1.0, 0.5, g),
                exposure=lerp(1.0, 0.88, g),
                rays=ramp(g, 0.5, 1.0) * 0.6, sun=(760, 640, 46) if g > 0.35 else None)


def s_looked(u, t):
    k = u / (C["athim"] - C["looked"])
    return park(cam=cam_lerp((EX + 30, SF + 90, 3.6), (EX + 25, SF + 80, 3.9), ease_io(k)),
                people=[E_(arms="lap", turn=0.3, look=0.5, lookv=0.65, smile=0.05),
                        H_(arms="offer", side=-1, k=0.0, holding=ROSE, turn=0.0, look=0.0)], **golden_state(t))


def s_athim(u, t):
    k = u / (C["late"] - C["athim"])
    up = ease_io(ramp(u, 0.0, 0.6))
    return park(cam=cam_lerp(ELLIE_CU, (EX + 10, SF + 55, 4.8), ease_io(k)),
                people=[E_(arms="lap", look=lerp(0.5, 0.75, up), lookv=lerp(0.6, -0.05, up),
                           brow_up=lerp(0.0, 0.6, ramp(u, 0.5, 1.4)), mouth=lerp(0.0, 0.18, ramp(u, 0.8, 1.6)),
                           smile=0.05 + 0.2 * ramp(u, 1.2, 1.8), tear=0.4 * ramp(u, 0.8, 1.8)),
                        H_(arms="lap")], **golden_state(t))


def s_late(u, t):
    k = u / (C["here"] - C["late"])
    return park(cam=cam_lerp((EX + 10, SF + 55, 4.6), (EX + 10, SF + 50, 5.1), ease_io(k)),
                people=[E_(arms="lap", look=0.75, lookv=-0.05, smile=lerp(0.35, 0.85, ramp(u, 0.0, 1.2)), blush=0.4,
                           tear=0.8, mouth=talk(t, 0.3)), H_(arms="lap")], **golden_state(t))


def s_here(u, t):
    k = u / (C["moment"] - C["here"])
    return park(cam=cam_lerp(HENRY_CU, (HX - 10, SF + 30, 4.9), ease_io(k)),
                people=[E_(arms="lap"), H_(arms="lap", turn=-0.3, look=-0.6, smile=0.85, tear=1.0,
                                           drop=ramp(u, 0.6, 2.0), mouth=talk(t, 0.3), brow_up=0.4)],
                **golden_state(t))


def s_moment(u, t):
    k = u / (C["remembered"] - C["moment"])
    return close(tod="golden", items=[D.hands_item(ramp(u, 0.0, 1.0), squeeze=ramp(u, 1.0, 1.4))],
                 bg_fn=D.bench_wood_bg, bg_blur=4, cam=WD.Camera(560, lerp(1080, 1110, k), lerp(1.04, 1.12, k)),
                 key_at=(900, 200), rays=0.6)


def s_remembered(u, t):
    k = u / (C["tomorrow"] - C["remembered"])
    tilt = 20 * ease_io(ramp(u, 0.0, 0.9))
    y = 2060 - 900 * 0.55
    return lake(tod="golden", sun=(700, 820, 60), rays=0.4, exposure=0.92,
                sitters=[dict(who="henry", pose="sit", x=540 + 150, y=y, s=0.55 * 1.04),
                         dict(who="ellie", pose="sit", x=lerp(560, 572, tilt / 20), y=y + 4 * tilt / 20, s=0.55,
                              tilt=tilt)],
                cam=WD.Camera(lerp(600, 580, k), lerp(1560, 1500, k), lerp(1.7, 1.35, ease_io(k))))


# ================================================================= TOMORROW
def s_tomorrow(u, t):
    d = C["bought"] - C["tomorrow"]
    k = u / d
    flip = ramp(u, d - 0.75, d - 0.25)
    return book([D.notebook_item(8, 1e9, flip=flip, next_page=9, hand=False, shaky=0.45)],
                cam=WD.Camera(540, lerp(900, 880, k), lerp(1.1, 1.2, ease_io(k))))


def s_bought(u, t):
    k = u / (DURATION - C["bought"])
    st = room(room="sill", cam=cam_lerp((560, 1040, 1.0), (560, 1110, 1.5), ease_io(clamp(k * 1.3))))
    if t > C["endcard"]:
        st["darken"] = lerp(1.0, 0.5, ease_io(clamp((t - C["endcard"]) / 0.8)))
    return st


# =================================================================== overlays
WHITE, YELLOW, RED = (255, 255, 255), (255, 214, 77), (255, 92, 80)


def date_stamp(t0, t1, n, col=YELLOW, cy=300, size=96, anim="stamp"):
    return dict(t0=t0, t1=t1, anim=anim, out=0.2,
                item=dict(font=E.F_XBOLD, size=size, text=f"DATE #{n:,}", cx=W2, cy=cy, stroke=7, fill=col))


def date_roll(t0, t1, n0, n1, ease=smooth, cy=300, size=96, col=YELLOW):
    out = []
    fps = 30
    steps = max(1, int(round((t1 - t0) * fps)))
    last = None
    for i in range(steps):
        ta = t0 + i / fps
        n = int(round(lerp(n0, n1, ease(i / max(1, steps - 1)))))
        if out and n == last:
            out[-1]["t1"] = ta + 1 / fps
            continue
        out.append(dict(t0=ta, t1=ta + 1 / fps, anim="cut", out=0.01,
                        item=dict(font=E.F_XBOLD, size=size, text=f"DATE #{n:,}", cx=W2, cy=cy, stroke=7, fill=col)))
        last = n
    return out


def build():
    S = T.ToonShot
    c = C
    shots = [
        S(0.0, c["h2"], offer_shot("summer", "chest", 1.8, 1.95), "hook: summer"),
        S(c["h2"], c["h3"], offer_shot("winter", "laugh", 1.85, 1.95), "hook: winter"),
        S(c["h3"], c["h4"], offer_shot("autumn", "chest", 1.85, 1.95), "hook: autumn"),
        S(c["h4"], c["same"], offer_shot("spring", "laugh", 1.85, 2.0), "hook: spring"),
        S(c["same"], c["every"], h_same, "hook: the same woman"),
        S(c["every"], c["suit"], s_watch, "10:00"),
        S(c["suit"], c["buys"], s_suit, "his best suit"),
        S(c["buys"], c["walks"], s_buys, "one yellow rose"),
        S(c["walks"], c["excuse"], s_walks, "the walk to the lake"),
        S(c["excuse"], c["seat"], s_excuse, "excuse me"),
        S(c["seat"], c["now"], s_seat, "is this seat taken?"),
        S(c["now"], c["would"], s_now, "it is now"),
        S(c["would"], c["go"], s_would, "would you..."),
        S(c["go"], c["usually"], s_go, "go on a date with me?"),
        S(c["usually"], c["yes"], s_usually, "I don't usually do this"),
        S(c["yes"], c["how"], s_yes, "but yes"),
        S(c["how"], c["tonight"], s_how, "how is it a first date? (time-lapse)"),
        S(c["tonight"], c["wont"], s_tonight, "by tonight"),
        S(c["wont"], c["married"], s_wont, "she won't remember him"),
        S(c["married"], c["keys"], s_married, "married 55 years"),
        S(c["keys"], c["names"], s_keys, "her keys"),
        S(c["names"], c["him"], s_names, "our names"),
        S(c["him"], c["stopped"], s_him, "then him"),
        S(c["stopped"], c["love"], s_stopped, "he takes his photo down"),
        S(c["love"], c["single"], s_love, "fall in love"),
        S(c["single"], c["single"] + 0.58, single_shot("winter", "laugh"), "every single morning: winter"),
        S(c["single"] + 0.58, c["single"] + 1.16, single_shot("autumn", "smell"), "every single morning: autumn"),
        S(c["single"] + 1.16, c["writes"], single_shot("golden", "chest"), "every single morning: summer"),
        S(c["writes"], c["d1"], s_writes, "he writes down every date"),
        S(c["d1"], c["d907"], s_d1, "date 1"),
        S(c["d907"], c["held"], s_d907, "date 907"),
        S(c["held"], c["until"], s_held, "she held my hand"),
        S(c["until"], c["excuse2"], s_until, "DATE #1,201"),
        S(c["excuse2"], c["seat2"], s_excuse2, "excuse me (1,201)"),
        S(c["seat2"], c["sorry"], s_seat2, "is this seat taken? (1,201)"),
        S(c["sorry"], c["waiting"], s_sorry, "I'm sorry"),
        S(c["waiting"], c["who"], s_waiting, "waiting for someone"),
        S(c["who"], c["husband"], s_who, "who?"),
        S(c["husband"], c["comes"], s_husband, "my husband"),
        S(c["comes"], c["yrose"], s_comes, "he comes every morning"),
        S(c["yrose"], c["face"], s_yrose, "with a yellow rose"),
        S(c["face"], c["know"], s_face, "can't remember his face"),
        S(c["know"], c["tearh"], s_know, "I know he'll come"),
        S(c["tearh"], c["then"], s_tearh, "his tear"),
        S(c["then"], c["sits"], s_then, "may I wait with you?"),
        S(c["sits"], c["looked"], s_sits, "he sits beside her"),
        S(c["looked"], c["athim"], s_looked, "she looks at the rose"),
        S(c["athim"], c["late"], s_athim, "then at him"),
        S(c["late"], c["here"], s_late, "you're late, Henry"),
        S(c["here"], c["moment"], s_here, "I'm here now, love"),
        S(c["moment"], c["remembered"], s_moment, "her hand on his"),
        S(c["remembered"], c["tomorrow"], s_remembered, "she remembered"),
        S(c["tomorrow"], c["bought"], s_tomorrow, "date 1,202"),
        S(c["bought"], DURATION, s_bought, "the rose on his sill + end card"),
    ]
    hook = dict(t1=c["every"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=68, spans=[("My grandpa has been on", WHITE)], cx=W2, cy=330,
                               stroke=7)),
        dict(t=at("twelve") - 0.05, item=dict(font=E.F_XBOLD, size=96, spans=[("1,200 FIRST DATES", YELLOW)],
                                              cx=W2, cy=450, stroke=8)),
        dict(t=at("with the same") - 0.05, item=dict(font=E.F_XBOLD, size=68,
                                                     spans=[("...with the ", WHITE), ("SAME", YELLOW),
                                                            (" woman", WHITE)],
                                                     cx=W2, cy=565, stroke=7, emoji=("\U0001F633", 64))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["every"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE FIRST DATE", cx=W2,
                                                          cy=196, stroke=4, fill=WHITE)),
        date_stamp(0.05, c["h2"], 1, cy=1430, size=88),
        date_stamp(c["h2"], c["h3"], 212, cy=1430, size=88, anim="cut"),
        date_stamp(c["h3"], c["h4"], 540, cy=1430, size=88, anim="cut"),
        *date_roll(c["h4"], c["same"] - 0.05, 907, 1200, ease=ease_out, cy=1430, size=88),
        date_stamp(c["same"] - 0.05, c["every"], 1200, cy=1430, size=88, anim="cut"),
        *date_roll(c["single"] + 0.05, c["writes"] - 0.1, 2, 1200, ease=lambda x: ease_out(x) ** 0.8),
        date_stamp(at("Until date") + 0.05, c["excuse2"] + 0.2, 1201, col=RED, size=104),
        date_stamp(at("two") + 0.05, c["endcard"] - 0.05, 1202, size=96),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=110, text="The First Date", cx=W2, cy=700, stroke=8,
                                   fill=YELLOW)),
        dict(t=t0 + 1.2, item=dict(font=E.F_XBOLD, size=60, text="Send this to someone", cx=W2, cy=880, stroke=5,
                                   fill=WHITE)),
        dict(t=t0 + 1.35, item=dict(font=E.F_XBOLD, size=60, text="you'd ask out 1,200 times", cx=W2, cy=958,
                                    stroke=5, fill=WHITE, emoji=("\U0001F49B", 56))),
    ])
    mute = [(0.0, c["every"]), (c["d1"], c["held"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays, caption_mute=mute)
