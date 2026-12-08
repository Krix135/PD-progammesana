"""The Lost Ring: a one-off 2D animated short in the style of The Umbrella Girl,
The Paper Planes and The First Date.

Every frame is drawn in code (tools/toon_ring.py, on top of the Umbrella Girl
renderer and the people from the earlier films): no photos, no AI images.
Every cut is cued by a word of the voiceover (`at("some phrase")`, looked up
in audio/voiceover_words.json), so a new recording re-times the whole film.

Story (told by a girl who used to laugh at him)
  HOOK      four seasons, one old man, one metal detector, one beach: the DAY
            counter flies from #1 to #14,610.  "He searched the same beach
            every day... for forty years."
  ROUTINE   six in the morning from the sea wall; the old jacket, the
            headphones, the coil over the sand.
  US        the teenagers at the promenade railing, laughing.  "Found any
            treasure yet, Grandpa?"  "Not yet."
  THE FINDS bottle caps, coins, somebody's car keys, forty years of them in a
            bucket.  "But never the thing he was looking for."
  1986      "A ring.  My wife lost it here... on our honeymoon."  The same
            beach, the same lighthouse: Annie and Walter in the waves, her
            ring slips off, "Walter... it's gone!"  "Hey.  I'll find it.  I
            promise."  DAY #1.
  ANNIE     every summer, every winter, every morning (the counter rolls on);
            every morning she brought him coffee on the sea wall.  Then last
            spring the coffee stopped coming: her red mug, flowers.  He kept
            looking anyway.
  THE STORM by morning the waves have stripped the beach to the old sand
            (a red DAY #14,732), and his detector starts to sing.  He digs
            with his bare hands.  It was still there.  "W & A . Forever."
  PAYOFF    not on his finger: on a chain, by his heart.  He looks up at the
            sky and smiles.  "Found it, Annie.  Sorry it took so long."  We
            never laughed at him again.  Now every morning I bring him his
            coffee (in her red mug).

Hidden clues, for rewatchers
  * the lighthouse on the headland is in every beach shot, 1986 included:
    it is the same beach
  * his own wedding ring never comes off (the left hand, in every close-up)
  * the flowers on the coping, in the wide of the empty sea wall, before
    the close-up says why the coffee stopped
  * the narrator's mug at the end is Annie's red one
"""
import json
import math
import os
import re

import engine as E
import toon as T
import toon_ring as Rg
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
    h2=at("same") - 0.14,
    h3=at("beach") + 0.1,
    h4=at("day") - 0.03,
    forty=at("for forty") - CUT,
    every=at("Every morning") - CUT,
    jacket=at("Same old") - CUT,
    detector=at("Same metal") - CUT,
    laugh=at("We used") - CUT,
    one=at("I was one") - CUT,
    grandpa=at("Found any") - CUT,
    notyet=at("Not yet") - CUT,
    found=at("Every day he") - CUT,
    caps=at("Bottle") - CUT,
    coins=at("Coins") - CUT,
    keys=at("Somebody's") - CUT,
    never=at("But never") - CUT,
    thing=at("the thing") - CUT,
    asked=at("One morning") - CUT,
    ring=at("A ring") - CUT,
    wife=at("My wife") - CUT,
    honey=at("on our honeymoon") - CUT,
    y1986=at("Nineteen") - CUT,
    waves=at("They were playing") - CUT,
    slipped=at("and it slipped") - CUT,
    gone=at("Walter") - CUT,
    hey=at("Hey") - CUT,
    promise=at("I promise") - CUT,
    since=at("He'd been") - CUT,
    summer=at("Every summer") - CUT,
    winter=at("Every winter") - CUT,
    single=at("Every single") - CUT,
    coffee=at("And every morning") - CUT,
    seawall=at("coffee on the sea") - CUT,
    spring=at("Then last spring") - CUT,
    stopped=at("the coffee stopped") - CUT,
    anyway=at("He kept") - CUT,
    storm=at("Then came") - CUT,
    bymorning=at("By morning") - CUT,
    oldsand=at("right down") - CUT,
    det2=at("And his detector") - CUT,
    sing=at("started to sing") - CUT,
    face=end("started to sing") + 0.3,
    knees=at("He dropped") - CUT,
    dug=at("dug") - 0.3,
    still=at("It was still") - CUT,
    inside=at("Inside") - CUT,
    wa=at("W and A") - CUT,
    finger=at("He didn't put") - CUT,
    chain=at("He put it on a chain") - CUT,
    heart=at("right by his heart") - CUT,
    lookup=at("Then he looked") - CUT,
    skypov=at("at the sky") - CUT,
    smiled=at("and smiled") - CUT,
    annie=at("Found it Annie") - CUT,
    sorry=at("Sorry it took") - CUT,
    never2=at("We never") - CUT,
    now=at("Now every") - CUT,
)
C["last"] = end("his coffee") + 0.2
C["endcard"] = C["last"] + 0.7
DURATION = round(C["endcard"] + 4.8, 2)
C["duration"] = DURATION
CUES = C                                     # the name the music and mix scripts look for
C["bolt"] = at("storm") + 0.02               # lightning on "storm"
C["sing_t"] = at("sing")                     # the detector screams
C["found_t"] = at("still there")             # the ring is found (music hit)
C["drop"] = C["slipped"]                     # the music drops out as the ring slips
C["swell"] = C["still"]


# ================================================================= helpers
def base(render, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.35)
    st.update(kw)
    return st


def beach(**kw):
    return base(Rg.render_beach, **kw)


def prom(**kw):
    return base(Rg.render_prom, **kw)


def wall(**kw):
    return base(Rg.render_wall, **kw)


def close(**kw):
    return base(Rg.render_close, **kw)


def ramp(u, a, b):
    return clamp((u - a) / max(1e-6, b - a))


def bump(u, a, b, c, d):
    """0 -> 1 over a..b, 1 until c, back to 0 over c..d"""
    return ramp(u, a, b) * (1 - ramp(u, c, d))


def cam_lerp(a, b, k):
    """(cx, cy, zoom) -> (cx, cy, zoom), zoom interpolated in log space"""
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z)


def shake(cam, t, amt):
    return WD.Camera(cam.cx + amt * math.sin(t * 37.0), cam.cy + amt * math.sin(t * 29.0 + 1.0), cam.zoom)


def talk(t, amt=0.5):
    """mouth opening while a word of the voiceover is being said"""
    for w, a, b in WORDS:
        if a <= t < b:
            return 0.12 + amt * abs(math.sin((t - a) * 13.0))
        if a > t:
            break
    return 0.0


def laugh(t, amt=0.35, seed=0):
    return amt * (0.6 + 0.4 * abs(math.sin(t * 11.0 + seed)))


def Wl(**kw):
    """old Walter on the sand (face centre x, y; s)"""
    d = dict(kind="walter", x=560, y=1060, s=0.6, arms="detector", phones="on", meter=0.2)
    d.update(kw)
    return d


def dur(a, b):
    return C[b] - C[a]


GOLD_SUN = (800, 700, 60)
DAWN_SUN = (760, 640, 50)
AFTER_SUN = (700, 760, 58)
MORNING_SUN = (880, 380, 46)


# ================================================================= HOOK
def h_dawn(u, t):
    k = u / C["h2"]
    return beach(tod="dawn", sun=DAWN_SUN, gulls=3, cam=cam_lerp((540, 1000, 1.05), (545, 1010, 1.12), k),
                 people=[Wl(x=lerp(470, 530, k), pose="walk", phase=u * 1.6, look=-0.1, lookv=0.5)],
                 footprints=[(470 - 40 * i, 1700 + 4 * (i % 2)) for i in range(12)])


def h_winter(u, t):
    k = u / dur("h2", "h3")
    return beach(tod="winter", snow=1.0, snowfall=0.8, cam=cam_lerp((560, 1180, 1.7), (560, 1170, 1.8), k),
                 people=[Wl(lookv=0.55, turn=0.15, sweep=math.sin(t * 2.6))])


def h_rain(u, t):
    k = u / dur("h3", "h4")
    return beach(tod="rain", rain=0.9, cam=cam_lerp((500, 1120, 2.2), (510, 1110, 2.35), k),
                 people=[Wl(x=600, lookv=0.6, turn=-0.25, sweep=math.sin(t * 2.4 + 1))])


def h_golden(u, t):
    k = u / dur("h4", "forty")
    return beach(tod="golden", sun=GOLD_SUN, gulls=2, cam=cam_lerp((540, 960, 1.0), (540, 975, 1.07), k),
                 people=[Wl(x=lerp(440, 480, k), y=1100, s=0.45, pose="walk", phase=u * 1.6, lookv=0.5)])


def h_forty(u, t):
    k = u / dur("forty", "every")
    return beach(tod="golden", sun=GOLD_SUN, cam=cam_lerp((560, 1110, 2.5), (560, 1085, 3.3), ease_out(k)),
                 people=[Wl(lookv=lerp(0.5, 0.35, k), look=0.05, turn=0.1, sweep=0.4 * math.sin(t * 1.6),
                            brow=0.25, smile=0.05)])


# ================================================================= ROUTINE
def s_every(u, t):
    k = u / dur("every", "jacket")
    return wall(tod="dawn", sun=(700, 560, 46), gulls=2, cam=cam_lerp((540, 960, 1.0), (590, 1010, 1.18), ease_io(k)),
                beach_people=[Wl(x=640, y=1180, s=0.1, sweep=math.sin(t * 2.2))],
                footprints=[(300 + 28 * i, 1250 - 6 * i) for i in range(12)])


def s_jacket(u, t):
    k = u / dur("jacket", "detector")
    return beach(tod="morning", sun=MORNING_SUN, gulls=2,
                 cam=cam_lerp((560, 1560, 2.4), (560, 1150, 2.6), ease_io(ramp(k, 0.0, 0.9))),
                 people=[Wl(look=0.05, lookv=0.45, turn=0.05, smile=0.1, sweep=0.5 * math.sin(t * 1.8))])


def s_detector(u, t):
    k = u / dur("detector", "laugh")
    return close(tod="morning", bg_fn=Rg.sand_bg("dry"), bokeh=0, bg_blur=2,
                 items=[Rg.coil_item(lambda tt: 0.5 * math.sin(tt * 1.7))],
                 cam=WD.Camera(540, lerp(980, 940, k), lerp(1.0, 1.08, k)), key_at=(900, 200))


# ================================================================= THE TEENAGERS
def teens(mood="laugh", t=0.0, phone_k=1.0):
    if mood == "laugh":
        return [dict(who="teen1", x=330, y=700, s=0.72, arms="phone", k=phone_k, smile=1.0, mouth=laugh(t, 0.4, 1),
                     side=1, turn=0.15, look=0.4, lookv=0.3),
                dict(who="nar", x=560, y=690, s=0.7, arms="belly", smile=1.0, mouth=laugh(t, 0.4, 2), eyes_closed=0.7),
                dict(who="teen2", x=800, y=705, s=0.72, arms="point", side=-1, smile=1.0, mouth=laugh(t, 0.45, 3),
                     turn=-0.1, look=-0.3, lookv=0.3)]
    return [dict(who="teen1", x=330, y=700, s=0.72, arms="lean", smile=0.0, turn=0.2, look=0.5, lookv=0.45),
            dict(who="nar", x=560, y=690, s=0.7, arms="lean", smile=0.15, lookv=0.5, look=0.2, tear=0.7, brow=0.5),
            dict(who="teen2", x=800, y=705, s=0.72, arms="lean", smile=0.0, turn=-0.15, look=-0.4, lookv=0.45)]


def s_laugh(u, t):
    k = u / dur("laugh", "one")
    return prom(tod="morning", sun=(900, 200, 40), cam=cam_lerp((540, 960, 1.0), (545, 930, 1.06), k),
                teens=teens("laugh", t),
                fg=[dict(kind="walter_back", x=lerp(760, 960, k), y=1500, s=0.9, pose="walk", phase=u * 1.4,
                         phones=True)])


def s_one(u, t):
    k = u / dur("one", "grandpa")
    tt = teens("laugh", t)
    tt[1].update(arms="belly", smile=lerp(1.0, 0.75, ramp(u, 0.9, 1.6)), eyes_closed=lerp(0.7, 0.0, ramp(u, 0.8, 1.1)),
                 mouth=laugh(t, 0.4, 2) * (1 - 0.6 * ramp(u, 0.9, 1.6)), lookv=0.35, look=0.2)
    return prom(tod="morning", sun=(900, 200, 40), cam=cam_lerp((560, 780, 1.7), (560, 760, 2.5), ease_io(k)), teens=tt)


def s_grandpa(u, t):
    k = u / dur("grandpa", "notyet")
    tt = teens("laugh", t)
    tt[0].update(mouth=talk(t, 0.55) + 0.1, smile=0.9, brow_up=0.4, eyes_closed=0.0)
    return prom(tod="morning", sun=(900, 200, 40), cam=cam_lerp((350, 760, 2.4), (340, 740, 2.7), k), teens=tt)


def s_notyet(u, t):
    k = u / dur("notyet", "found")
    back = ramp(u, 1.1, 1.5)
    return beach(tod="morning", sun=MORNING_SUN, cam=cam_lerp((560, 1100, 3.1), (560, 1090, 3.35), k),
                 people=[Wl(lookv=lerp(-0.55, 0.45, back), look=lerp(-0.35, 0.0, back), turn=lerp(-0.2, 0.05, back),
                            smile=0.35, mouth=talk(t, 0.3), sweep=lerp(0.0, 0.5 * math.sin(t * 1.6), back),
                            brow_up=0.2)])


# ================================================================= THE FINDS
def s_found(u, t):
    k = u / dur("found", "caps")
    t0 = C["found"]
    lvl = lambda tt: 0.12 + 0.5 * bump(tt - t0, 0.6, 0.75, 1.2, 1.5) + 0.03 * math.sin(tt * 9)  # noqa: E731
    return close(tod="morning", bokeh=10, bg=("#d9e6ea", "#c9b48c"), items=[Rg.meter_item(lvl)],
                 cam=WD.Camera(540, 960, lerp(1.0, 1.08, k)))


def palm(kind, a, b):
    def fn(u, t):
        k = u / dur(a, b)
        return close(tod="morning", bg_fn=Rg.sand_bg("dry", seed=len(kind)), bokeh=0, bg_blur=8,
                     items=[Rg.palm_item(kind, lambda tt, t0=C[a]: ramp(tt - t0, 0.0, 0.45))],
                     cam=WD.Camera(540, lerp(960, 930, k), lerp(1.0, 1.05, k)))
    return fn


def s_never(u, t):
    k = u / dur("never", "thing")
    return close(tod="morning", bg_fn=Rg.sand_bg("dry", seed=9), bokeh=0, bg_blur=6, items=[Rg.bucket_item()],
                 cam=cam_lerp((540, 1080, 1.0), (540, 1000, 1.3), ease_io(k)))


def s_thing(u, t):
    k = u / dur("thing", "asked")
    return beach(tod="morning", sun=MORNING_SUN, gulls=2, cam=cam_lerp((600, 1080, 1.25), (560, 980, 1.0), ease_io(k)),
                 people=[Wl(x=720, y=1065, s=0.3, sweep=math.sin(t * 2.0), lookv=0.5)])


# ================================================================= "WHAT ARE YOU LOOKING FOR?"
NAR_ASK = dict(kind="young", who="nar", x=370, y=1150, s=1.05, arms="none", z=1e6)
WAL_ASK = dict(x=740, y=990, s=0.62)


def s_asked(u, t):
    k = u / dur("asked", "ring")
    stop = ramp(u, 1.4, 2.0)
    return beach(tod="morning", sun=MORNING_SUN, cam=cam_lerp((560, 1010, 1.75), (570, 1010, 1.9), ease_io(k)),
                 people=[Wl(**WAL_ASK, sweep=lerp(math.sin(t * 2.0), 0.0, stop), lookv=lerp(0.5, 0.0, stop),
                            turn=lerp(0.1, -0.3, stop), look=lerp(0.0, -0.6, stop)),
                         dict(NAR_ASK, turn=0.55, look=0.7, lookv=0.1, smile=0.25, mouth=talk(t, 0.35))])


def s_ring(u, t):
    k = u / dur("ring", "wife")
    return beach(tod="morning", sun=MORNING_SUN, cam=cam_lerp((735, 1050, 2.9), (735, 1040, 3.1), k),
                 people=[Wl(**WAL_ASK, sweep=0.0, turn=-0.3, look=-0.65, lookv=0.05, smile=0.2, brow_up=0.3,
                            mouth=talk(t, 0.3)), NAR_ASK])


def s_wife(u, t):
    k = u / dur("wife", "honey")
    away = ramp(u, 0.5, 1.4)
    return beach(tod="morning", sun=MORNING_SUN, cam=cam_lerp((735, 1040, 3.1), (740, 1030, 3.6), ease_io(k)),
                 people=[Wl(**WAL_ASK, sweep=0.0, turn=lerp(-0.3, 0.15, away), look=lerp(-0.65, 0.35, away),
                            lookv=lerp(0.05, -0.15, away), smile=0.15, brow=0.35, mouth=talk(t, 0.3),
                            tear=0.5 * ramp(u, 1.0, 2.0)), NAR_ASK])


def s_honey(u, t):
    k = u / dur("honey", "y1986")
    st = beach(tod="morning", sun=MORNING_SUN, gulls=3, cam=cam_lerp((540, 1000, 1.25), (560, 900, 1.7), ease_in(k)),
               people=[dict(kind="walter_back", x=760, y=1080, s=0.95, pose="walk", phase=0.0, phones=False)])
    st["flash"] = 0.9 * ramp(u, dur("honey", "y1986") - 0.35, dur("honey", "y1986"))
    return st


# ================================================================= 1986
ANNIE_SW = dict(kind="young", who="annie", x=470, y=960, s=0.42)
WALY_SW = dict(kind="young", who="waly", x=650, y=955, s=0.44, wet=1.0)


def past(**kw):
    st = beach(tod="summer", grade="past", crowd=True, sun=(800, 300, 50), **kw)
    return st


def s_1986(u, t):
    k = u / dur("y1986", "waves")
    st = past(water_y=1045, gulls=2, cam=cam_lerp((540, 960, 1.0), (560, 990, 1.2), ease_io(k)),
              swimmers=[dict(ANNIE_SW, arms="splash", smile=1.0, mouth=laugh(t, 0.35), turn=0.3, look=0.5),
                        dict(WALY_SW, arms="none", smile=0.9, mouth=laugh(t, 0.3, 2), turn=-0.3, look=-0.5)])
    st["flash"] = 0.9 * (1 - ramp(u, 0.0, 0.4))
    return st


def s_waves(u, t):
    k = u / dur("waves", "slipped")
    return past(bg_blur=1.0, water_y=1060, cam=cam_lerp((560, 990, 2.5), (560, 985, 2.8), k),
                swimmers=[dict(ANNIE_SW, arms="splash", smile=1.0, mouth=laugh(t, 0.4), turn=0.3, look=0.6,
                               eyes_closed=0.5 * bump(u, 0.3, 0.4, 0.8, 0.9)),
                          dict(WALY_SW, arms="none", smile=1.0, mouth=laugh(t, 0.35, 2), turn=-0.3, look=-0.6,
                               eyes_closed=0.6 * bump(u, 0.5, 0.6, 1.1, 1.2))])


def s_slipped(u, t):
    k = u / dur("slipped", "gone")
    t0 = C["slipped"]
    return close(tod="summer", grade="past", bloom=0.15, bokeh=10, bg=("#8cc6d8", "#2f7a96"),
                 items=[Rg.surf_hand_item(lambda tt: ramp(tt - t0, 0.25, 1.65))],
                 cam=WD.Camera(540, 960, lerp(1.0, 1.1, k)))


def s_gone(u, t):
    k = u / dur("gone", "hey")
    return past(bg_blur=1.0, water_y=1085, cam=cam_lerp((480, 1000, 3.6), (480, 995, 4.0), k),
                swimmers=[dict(ANNIE_SW, arms="hands", k=1.0, smile=-0.5, brow=1.0, brow_up=0.6, mouth=talk(t, 0.5),
                               lookv=lerp(0.5, 0.0, ramp(u, 0.8, 1.2)), look=lerp(0.0, 0.5, ramp(u, 0.8, 1.2)),
                               turn=0.2, tear=0.8),
                          dict(WALY_SW, arms="none", smile=0.0, brow_up=0.6, turn=-0.3, look=-0.6)])


def s_hey(u, t):
    k = u / dur("hey", "promise")
    return past(bg_blur=1.0, water_y=1085, cam=cam_lerp((640, 1000, 3.6), (640, 995, 3.9), k),
                swimmers=[dict(ANNIE_SW, arms="hands", k=1.0, smile=-0.4, brow=1.0, tear=0.8, turn=0.2, look=0.5),
                          dict(WALY_SW, arms="hold", side=-1, k=ease_out(ramp(u, 0.0, 0.6)), smile=0.55, brow=0.3,
                               mouth=talk(t, 0.4), turn=-0.3, look=-0.6)])


def s_promise(u, t):
    k = u / dur("promise", "since")
    st = past(bg_blur=1.0, water_y=1085, cam=cam_lerp((560, 1000, 2.6), (560, 995, 2.9), ease_io(k)),
              swimmers=[dict(ANNIE_SW, arms="none", smile=lerp(-0.2, 0.6, ramp(u, 0.6, 1.2)), brow=0.6, tear=0.8,
                             turn=0.3, look=0.6, lookv=-0.05),
                        dict(WALY_SW, arms="hold", side=-1, k=1.0, smile=0.7, mouth=talk(t, 0.4), turn=-0.3,
                             look=-0.6)])
    st["flash"] = 0.9 * ramp(u, dur("promise", "since") - 0.3, dur("promise", "since"))
    return st


# ================================================================= EVER SINCE
def s_since(u, t):
    k = u / dur("since", "summer")
    st = beach(tod="dawn", sun=DAWN_SUN, gulls=2, cam=cam_lerp((560, 1121, 2.78), (560, 1180, 1.9), ease_io(k)),
               people=[Wl(lookv=0.45, turn=0.05, sweep=math.sin(t * 2.0), brow=0.2)])
    st["flash"] = 0.9 * (1 - ramp(u, 0.0, 0.35))
    return st


def s_summer(u, t):
    k = u / dur("summer", "winter")
    return beach(tod="summer", crowd=True, sun=(800, 300, 50), cam=cam_lerp((540, 1000, 1.2), (545, 1005, 1.28), k),
                 people=[Wl(x=600, y=1090, s=0.42, sweep=math.sin(t * 2.2), lookv=0.5)])


def s_winter(u, t):
    k = u / dur("winter", "single")
    return beach(tod="winter", snow=1.0, snowfall=1.0, cam=cam_lerp((560, 1140, 1.55), (560, 1140, 1.65), k),
                 people=[Wl(lookv=0.55, turn=-0.1, sweep=math.sin(t * 2.0))])


def single_shot(i):
    tods = [("rain", dict(rain=0.9)), ("grey", dict()), ("dawn", dict(sun=DAWN_SUN, gulls=3))]
    tod, kw = tods[i]
    cams = [((520, 1100, 2.0), (520, 1095, 2.1)), ((560, 1000, 1.15), (560, 1000, 1.2)),
            ((560, 1150, 1.6), (560, 1140, 1.7))]

    def fn(u, t):
        a, b = cams[i]
        return beach(tod=tod, cam=cam_lerp(a, b, u / 0.6), tw=t * 3.0,
                     people=[Wl(x=560 + 40 * (i - 1), lookv=0.5, sweep=math.sin(t * 2.0 + i))], **kw)
    return fn


# ================================================================= ANNIE
def her_wall(t, tod, annie=True, props=None, walter_wave=False, cam=None, sun=(700, 560, 46), flowers=False):
    sit = [dict(kind="annie_back", x=380, y=1530 - 440 * 0.85, s=0.85, pose="sit")] if annie else []
    pr = props if props is not None else []
    if flowers:
        pr = pr + [lambda cv, t: Rg.mug(cv, 470, 1545, 0.9, Rg.MUG_HERS, steam=0.0, t=t, empty=True),
                   lambda cv, t: Rg.flowers(cv, 360, 1570, 0.9, t)]
    return wall(tod=tod, sun=sun, gulls=2, cam=cam or WD.Camera(500, 1160, 1.4), sitters=sit, props=pr,
                beach_people=[Wl(x=700, y=1180, s=0.1, arms="wave" if walter_wave else "detector",
                                 sweep=math.sin(t * 2.0))])


def s_coffee(u, t):
    k = u / dur("coffee", "seawall")
    props = [lambda cv, tt: Rg.thermos(cv, 640, 1560, 0.9),
             lambda cv, tt: Rg.mug(cv, 760, 1540, 0.9, Rg.MUG_HERS, steam=1.0, t=tt),
             lambda cv, tt: Rg.mug(cv, 860, 1548, 0.9, Rg.MUG_HIS, steam=1.0, t=tt + 1.1)]
    return her_wall(t, "dawn", props=props, walter_wave=u > 0.6, cam=cam_lerp((500, 1150, 1.35), (520, 1170, 1.45), k))


def s_seawall(u, t):
    k = u / dur("seawall", "spring")
    return close(tod="dawn", bg_fn=Rg.coping_bg("dawn"), bokeh=0, bg_blur=6, items=[Rg.mugs_item()],
                 cam=cam_lerp((560, 1000, 1.0), (580, 1080, 1.15), ease_io(k)), key_at=(900, 300))


def s_spring(u, t):
    k = u / dur("spring", "stopped")
    return her_wall(t, "grey", annie=False, flowers=True, sun=None,
                    cam=cam_lerp((500, 1150, 1.35), (490, 1170, 1.45), k))


def s_stopped(u, t):
    k = u / dur("stopped", "anyway")
    return close(tod="grey", bg_fn=Rg.coping_bg("grey"), bokeh=0, bg_blur=6,
                 items=[Rg.mugs_item(n=1, steam=0, flowers_k=1.0, thermos_on=False)],
                 cam=cam_lerp((640, 1300, 1.05), (650, 1400, 1.35), ease_io(k)), key_mul=0.3)


def s_anyway(u, t):
    k = u / dur("anyway", "storm")
    return beach(tod="rain", rain=0.7, cam=cam_lerp((540, 1000, 1.1), (560, 1060, 1.3), ease_io(k)),
                 people=[Wl(x=600, y=1090, s=0.45, pose="walk", phase=u * 1.3, lookv=0.55, brow=0.4)])


# ================================================================= THE STORM
def s_storm(u, t):
    k = u / dur("storm", "bymorning")
    hit = bump(t, C["bolt"], C["bolt"] + 0.05, C["bolt"] + 0.18, C["bolt"] + 0.45)
    hit2 = bump(t, C["bolt"] + 1.1, C["bolt"] + 1.13, C["bolt"] + 1.2, C["bolt"] + 1.4)
    cam = shake(cam_lerp((540, 960, 1.0), (540, 980, 1.1), k), t, 4 + 6 * hit)
    return beach(tod="storm", storm=1.0, rain=1.0, beam=1.0, heavy=1.0, bolt=max(hit, hit2),
                 bolt_seed=1 if hit >= hit2 else 3, lightning=0.6 * max(hit, 0.6 * hit2), cam=cam, groyne=True)


def s_bymorning(u, t):
    k = u / dur("bymorning", "oldsand")
    return beach(tod="after", scoured=1.0, sun=AFTER_SUN, gulls=3, cam=cam_lerp((540, 960, 1.0), (560, 1000, 1.12), k),
                 people=[Wl(x=lerp(330, 400, k), y=1120, s=0.3, pose="walk", phase=u * 1.5, lookv=0.5)])


def s_oldsand(u, t):
    k = u / dur("oldsand", "det2")
    return close(tod="after", bg_fn=Rg.sand_bg("old"), bokeh=0, bg_blur=2,
                 items=[Rg.coil_item(lambda tt: 0.5 * math.sin(tt * 1.5))],
                 cam=WD.Camera(540, lerp(980, 940, k), lerp(1.0, 1.08, k)))


def s_det2(u, t):
    k = u / dur("det2", "sing")
    t0 = C["det2"]
    lvl = lambda tt: 0.15 + 0.45 * ease_in(ramp(tt - t0, 0.2, 1.4)) + 0.06 * abs(math.sin(tt * 7))  # noqa: E731
    return close(tod="after", bokeh=12, bg=("#e8d6c0", "#6e6458"), items=[Rg.meter_item(lvl)],
                 cam=WD.Camera(540, 960, lerp(1.05, 1.2, k)))


def s_sing(u, t):
    k = u / dur("sing", "face")
    t0 = C["sing"]
    lvl = lambda tt: 0.6 + 0.4 * ease_out(ramp(tt - t0, 0.0, 0.5))  # noqa: E731
    cam = shake(WD.Camera(540, 960, lerp(1.2, 1.45, ease_out(k))), t, 3 * ramp(u, 0.3, 0.6))
    return close(tod="after", bokeh=12, bg=("#e8d6c0", "#6e6458"), items=[Rg.meter_item(lvl)], cam=cam)


def s_face(u, t):
    k = u / dur("face", "knees")
    return beach(tod="after", scoured=1.0, sun=AFTER_SUN,
                 cam=cam_lerp((560, 1090, 3.0), (560, 1080, 3.8), ease_out(k)),
                 people=[Wl(lookv=0.6, look=0.05, turn=0.05, brow_up=lerp(0.3, 1.0, ramp(u, 0.0, 0.35)),
                            mouth=lerp(0.0, 0.3, ramp(u, 0.1, 0.4)), smile=0.0, sweep=0.0, meter=1.0)])


# ================================================================= THE FIND
def s_knees(u, t):
    k = u / dur("knees", "dug")
    kneel = u > 0.4
    w = Wl(x=600, y=1700 - (490 if kneel else 735), s=0.7, pose="kneel" if kneel else "stand",
           arms="dig" if kneel else "detector", scoop_k=0.0, sweep=0.0, lookv=0.7, brow_up=0.6, phones="neck",
           meter=1.0)
    cam = cam_lerp((600, 1320, 1.55), (600, 1360, 1.7), k)
    if kneel:
        cam = shake(cam, t, 5 * (1 - ramp(u, 0.4, 0.7)))
    return beach(tod="after", scoured=1.0, sun=AFTER_SUN, cam=cam, people=[w])


def s_dug(u, t):
    t0 = C["dug"]
    k = u / dur("dug", "still")
    return close(tod="after", bg_fn=Rg.sand_bg("old", seed=4), bokeh=0, bg_blur=2,
                 items=[Rg.dig_item(lambda tt: ramp(tt - t0, 0.0, dur("dug", "still")))],
                 cam=shake(WD.Camera(540, 960, lerp(1.0, 1.12, k)), t, 2))


def s_still(u, t):
    t0 = C["still"]
    k = u / dur("still", "inside")
    return close(tod="after", bg_fn=Rg.sand_bg("old", seed=4), bokeh=0, bg_blur=2, bloom=0.5,
                 items=[Rg.ring_sand_item(lambda tt: ramp(tt - t0, 0.05, 1.3))],
                 cam=cam_lerp((540, 1000, 1.0), (540, 1030, 1.35), ease_io(k)))


def s_inside(u, t):
    t0 = C["inside"]
    k = u / dur("inside", "wa")
    return close(tod="dawn", bg_fn=Rg.sun_bg(560, 990, 110), bg_blur=14, bokeh=8, bloom=0.5,
                 items=[Rg.ring_held_item(lambda tt: ramp(tt - t0, 0.0, 1.0))],
                 cam=WD.Camera(540, lerp(980, 960, k), lerp(1.0, 1.08, k)))


def s_wa(u, t):
    t0 = C["wa"]
    k = u / dur("wa", "finger")
    uf = lambda tt: lerp(620, 0, ease_out(ramp(tt - t0, 0.0, 2.2)))  # noqa: E731
    return close(tod="dawn", bokeh=24, bloom=0.45, items=[Rg.engraving_item(uf)],
                 cam=cam_lerp((540, 940, 1.0), (540, 930, 1.12), ease_io(k)))


# ================================================================= THE CHAIN
def s_finger(u, t):
    t0 = C["finger"]
    k = u / dur("finger", "chain")
    return close(tod="dawn", bokeh=20, items=[Rg.his_hand_item(lambda tt: ramp(tt - t0, 0.0, 1.6))],
                 cam=WD.Camera(540, 960, lerp(1.0, 1.06, k)))


def s_chain(u, t):
    t0 = C["chain"]
    k = u / dur("chain", "heart")
    return close(tod="dawn", bokeh=24, bloom=0.45, items=[Rg.chain_item(lambda tt: ramp(tt - t0, 0.1, 1.3))],
                 cam=WD.Camera(540, lerp(1000, 1060, k), lerp(1.0, 1.1, k)))


def s_heart(u, t):
    k = u / dur("heart", "lookup")
    return beach(tod="after", scoured=1.0, sun=AFTER_SUN, cam=cam_lerp((560, 1230, 2.4), (560, 1200, 2.7), ease_io(k)),
                 people=[Wl(arms="heart", k=ease_io(ramp(u, 0.2, 1.0)), chain=1.0, glint=1.0, phones="neck",
                            lookv=0.55, smile=0.3, tear=0.5, brow=0.3)])


# ================================================================= THE SKY
def walter_up(u, t, smile=0.0, mouth=0.0, tear=0.6, drop=None, zoom=(3.3, 3.5), k=0.0, lookv=-0.8):
    return beach(tod="after", scoured=1.0, sun=AFTER_SUN, rays=0.7,
                 cam=cam_lerp((560, 1080, zoom[0]), (560, 1070, zoom[1]), k),
                 people=[Wl(arms="side", chain=1.0, glint=0.7, phones="neck", lookv=lookv, look=0.05, turn=0.05,
                            smile=smile, mouth=mouth, tear=tear, drop=drop, brow=0.3)])


def s_lookup(u, t):
    k = u / dur("lookup", "skypov")
    return walter_up(u, t, lookv=lerp(0.5, -0.85, ease_io(ramp(u, 0.1, 0.8))), k=k)


def s_skypov(u, t):
    k = u / dur("skypov", "smiled")
    return close(tod="after", bg_fn=Rg.sky_bg("after"), bg_depth=0.6, bg_blur=0.5, bokeh=0, rays=1.0,
                 items=[Rg.gulls_item()], cam=WD.Camera(540, lerp(1000, 940, k), lerp(1.0, 1.06, k)))


def s_smiled(u, t):
    k = u / dur("smiled", "annie")
    return walter_up(u, t, smile=lerp(0.0, 0.85, ease_out(ramp(u, 0.1, 0.9))), tear=0.9, k=k, zoom=(3.3, 3.6))


def s_annie(u, t):
    k = u / dur("annie", "sorry")
    return walter_up(u, t, smile=0.75, mouth=talk(t, 0.3), tear=1.0, drop=ramp(u, 0.2, 1.4), k=k, zoom=(3.7, 4.0),
                     lookv=-0.75)


def s_sorry(u, t):
    k = u / dur("sorry", "never2")
    return beach(tod="after", scoured=1.0, sun=AFTER_SUN, gulls=3, rays=0.8,
                 cam=cam_lerp((540, 1020, 1.25), (540, 990, 1.1), ease_io(k)),
                 people=[dict(kind="walter_back", x=560, y=1110, s=0.55, pose="walk", phase=0.0)])


# ================================================================= AFTER
def s_never2(u, t):
    k = u / dur("never2", "now")
    return prom(tod="morning", sun=(900, 200, 40), cam=cam_lerp((550, 760, 1.5), (560, 740, 1.75), ease_io(k)),
                teens=teens("quiet", t))


def s_now(u, t):
    k = u / (DURATION - C["now"])
    reach = ease_io(ramp(t, at("I bring") - 0.2, at("I bring") + 0.9))
    nx, ny, ns = 380, 1530 - 440 * 0.8, 0.8

    def her_mug(cv, tt):
        hx, hy = lerp(128, 330, smooth(reach)), lerp(400, 260, smooth(reach))
        Rg.mug(cv, nx + (hx + 20) * ns, ny + (hy - 30) * ns, 0.9, Rg.MUG_HERS, steam=1.0, t=tt)

    st = wall(tod="dawn", sun=(640, 600, 50), gulls=2, cam=cam_lerp((540, 960, 1.0), (560, 1080, 1.22), ease_io(clamp(k * 1.4))),
              sitters=[dict(kind="young_back", x=nx, y=ny, s=ns, reach=reach),
                       dict(kind="walter_back", x=720, y=1530 - 440 * 0.88, s=0.88, pose="sit")],
              props=[lambda cv, tt: Rg.thermos(cv, 190, 1560, 0.9), her_mug])
    if t > C["endcard"]:
        st["darken"] = lerp(1.0, 0.5, ease_io(clamp((t - C["endcard"]) / 0.8)))
    return st


# =================================================================== overlays
WHITE, YELLOW, RED = (255, 255, 255), (255, 214, 77), (255, 92, 80)


def stamp(t0, t1, text, col=YELLOW, cy=300, size=96, anim="stamp"):
    return dict(t0=t0, t1=t1, anim=anim, out=0.2,
                item=dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col))


def day_roll(t0, t1, n0, n1, ease=smooth, cy=300, size=96, col=YELLOW):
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
                        item=dict(font=E.F_XBOLD, size=size, text=f"DAY #{n:,}", cx=W2, cy=cy, stroke=7, fill=col)))
        last = n
    return out


def build():
    S = T.ToonShot
    c = C
    shots = [
        S(0.0, c["h2"], h_dawn, "hook: dawn"),
        S(c["h2"], c["h3"], h_winter, "hook: winter"),
        S(c["h3"], c["h4"], h_rain, "hook: rain"),
        S(c["h4"], c["forty"], h_golden, "hook: golden"),
        S(c["forty"], c["every"], h_forty, "hook: for forty years"),
        S(c["every"], c["jacket"], s_every, "six in the morning"),
        S(c["jacket"], c["detector"], s_jacket, "same old jacket"),
        S(c["detector"], c["laugh"], s_detector, "same metal detector"),
        S(c["laugh"], c["one"], s_laugh, "we used to laugh at him"),
        S(c["one"], c["grandpa"], s_one, "I was one of them"),
        S(c["grandpa"], c["notyet"], s_grandpa, "found any treasure yet?"),
        S(c["notyet"], c["found"], s_notyet, "not yet"),
        S(c["found"], c["caps"], s_found, "every day he found something"),
        S(c["caps"], c["coins"], palm("cap", "caps", "coins"), "bottle caps"),
        S(c["coins"], c["keys"], palm("coin", "coins", "keys"), "coins"),
        S(c["keys"], c["never"], palm("keys", "keys", "never"), "car keys"),
        S(c["never"], c["thing"], s_never, "the bucket"),
        S(c["thing"], c["asked"], s_thing, "the thing he was looking for"),
        S(c["asked"], c["ring"], s_asked, "I asked him"),
        S(c["ring"], c["wife"], s_ring, "a ring"),
        S(c["wife"], c["honey"], s_wife, "my wife lost it here"),
        S(c["honey"], c["y1986"], s_honey, "on our honeymoon"),
        S(c["y1986"], c["waves"], s_1986, "1986"),
        S(c["waves"], c["slipped"], s_waves, "playing in the waves"),
        S(c["slipped"], c["gone"], s_slipped, "the ring slips off"),
        S(c["gone"], c["hey"], s_gone, "Walter, it's gone!"),
        S(c["hey"], c["promise"], s_hey, "hey, I'll find it"),
        S(c["promise"], c["since"], s_promise, "I promise"),
        S(c["since"], c["summer"], s_since, "ever since"),
        S(c["summer"], c["winter"], s_summer, "every summer"),
        S(c["winter"], c["single"], s_winter, "every winter"),
        S(c["single"], c["single"] + 0.6, single_shot(0), "every single morning: rain"),
        S(c["single"] + 0.6, c["single"] + 1.2, single_shot(1), "every single morning: grey"),
        S(c["single"] + 1.2, c["coffee"], single_shot(2), "every single morning: dawn"),
        S(c["coffee"], c["seawall"], s_coffee, "she brought him coffee"),
        S(c["seawall"], c["spring"], s_seawall, "on the sea wall"),
        S(c["spring"], c["stopped"], s_spring, "then last spring"),
        S(c["stopped"], c["anyway"], s_stopped, "the coffee stopped coming"),
        S(c["anyway"], c["storm"], s_anyway, "he kept looking anyway"),
        S(c["storm"], c["bymorning"], s_storm, "the storm"),
        S(c["bymorning"], c["oldsand"], s_bymorning, "by morning"),
        S(c["oldsand"], c["det2"], s_oldsand, "the old sand"),
        S(c["det2"], c["sing"], s_det2, "his detector"),
        S(c["sing"], c["face"], s_sing, "started to sing"),
        S(c["face"], c["knees"], s_face, "his face"),
        S(c["knees"], c["dug"], s_knees, "to his knees"),
        S(c["dug"], c["still"], s_dug, "dug with his bare hands"),
        S(c["still"], c["inside"], s_still, "it was still there"),
        S(c["inside"], c["wa"], s_inside, "inside, it said"),
        S(c["wa"], c["finger"], s_wa, "W & A . Forever"),
        S(c["finger"], c["chain"], s_finger, "not on his finger"),
        S(c["chain"], c["heart"], s_chain, "on a chain"),
        S(c["heart"], c["lookup"], s_heart, "by his heart"),
        S(c["lookup"], c["skypov"], s_lookup, "he looked up"),
        S(c["skypov"], c["smiled"], s_skypov, "at the sky"),
        S(c["smiled"], c["annie"], s_smiled, "and smiled"),
        S(c["annie"], c["sorry"], s_annie, "found it, Annie"),
        S(c["sorry"], c["never2"], s_sorry, "sorry it took so long"),
        S(c["never2"], c["now"], s_never2, "we never laughed again"),
        S(c["now"], DURATION, s_now, "I bring him his coffee + end card"),
    ]
    hook = dict(t1=c["every"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=66, spans=[("He searched the same beach", WHITE)], cx=W2, cy=330,
                               stroke=7)),
        dict(t=at("every") - 0.05, item=dict(font=E.F_XBOLD, size=64,
                                             spans=[("EVERY DAY", YELLOW), (" for ", WHITE), ("40 YEARS", YELLOW)],
                                             cx=W2, cy=445, stroke=7)),
        dict(t=at("years") - 0.05, item=dict(font=E.F_XBOLD, size=66,
                                             spans=[("...for ", WHITE), ("ONE", YELLOW), (" ring", WHITE)],
                                             cx=W2, cy=560, stroke=7, emoji=("\U0001F48D", 62))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["every"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE LOST RING", cx=W2,
                                                          cy=196, stroke=4, fill=WHITE)),
        *day_roll(0.05, c["forty"] + 0.4, 1, 14610, ease=lambda x: ease_out(x) ** 0.8, cy=1430, size=88),
        stamp(c["forty"] + 0.4, c["every"], "DAY #14,610", cy=1430, size=88, anim="cut"),
        stamp(at("six") - 0.05, c["jacket"], "6:00 AM", size=84, col=WHITE),
        stamp(at("Nineteen") - 0.05, c["waves"], "SUMMER 1986", size=90, col=WHITE),
        stamp(at("I promise") + 0.1, c["since"], "DAY #1", size=96),
        *day_roll(c["since"] + 0.05, c["coffee"] - 0.1, 2, 14610, ease=lambda x: ease_out(x) ** 0.9),
        stamp(at("By morning") + 0.05, c["oldsand"] + 0.2, "DAY #14,732", col=RED, size=104),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=110, text="The Lost Ring", cx=W2, cy=700, stroke=8,
                                   fill=YELLOW)),
        dict(t=t0 + 1.2, item=dict(font=E.F_XBOLD, size=56, text="Send this to someone who'd", cx=W2, cy=880,
                                   stroke=5, fill=WHITE)),
        dict(t=t0 + 1.35, item=dict(font=E.F_XBOLD, size=56, text="search 40 years for you", cx=W2, cy=954,
                                    stroke=5, fill=WHITE, emoji=("\U0001F49B", 54))),
    ])
    mute = [(0.0, c["every"]), (c["wa"], c["finger"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays, caption_mute=mute)
