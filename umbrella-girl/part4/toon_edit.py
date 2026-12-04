"""Part 4 as a 2D animated short: "Why She Forgot" (her side).

Every frame is drawn in code (tools/toon_*.py): no photos, no AI images.
Like Parts 2 and 3, the edit is cued by the words of the voiceover: every cut
is `at("some phrase")`, looked up in audio/voiceover_words.json, so a new
recording re-times the whole video.

Story beats
  0  HOOK        Part 3's "she ran off laughing", then her face from the
                 front: "I wasn't laughing."  "She didn't forget him... she
                 never SAW him"
  1  PREVIOUSLY  Parts 1-3 in 14 s, for new viewers (replayed shots)
  2  NOW         "But that's his side. This is mine."
  3  1 YEAR AGO  (warm faded film) platform 3 at night: her dad gets on the
                 9:40 train ("Keep it dry for me, kiddo"), the M he carved in
                 the handle, the tail lights going away.  He never came back.
                 She walks to the bus stop crying, gives the umbrella to a
                 soaked boy without looking at his face, and runs so he won't
                 see her cry.  That is why she never knew it was him.
  4  THIS WEEK   WEDNESDAY she ties one last note: "Don't get on that train."
                 THURSDAY the note is still there; the cafe sign is wiped.
  5  FRIDAY      07:38.  The station she hasn't been to in a year.  She runs:
                 platform 3, seat 14... the doors close, and seat 14 is empty.
  6  CLIFF       End card: "So where is Leo?  FINAL PART"

Hidden clues, for rewatchers
  * a torn ticket lies on the platform at her feet in the last shot:
    FRI 07:40, SEAT 14 (he never got on)
  * the wiped cafe sign still has one small line in the corner:
    "see you when it rains" and "- L"
  * the dad's train was on platform 3 too, and his window had a seat number
"""
import importlib.util
import json
import math
import os
import re

import skia

import toon as T
import toon_cafe as CF
import toon_chars as C
import toon_station as ST
import toon_world as WD
import engine as E
from toon_gfx import Layer, clamp, ease_in, ease_io, ease_out, ellipse, fill, lerp, smooth

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", rel, "toon_edit.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P3 = _load("p3edit", "part3")      # Part 3 loads Part 2 (P3.P2) and Part 1 (P3.P1)
P2, P1 = P3.P2, P3.P1
kf, pulse, cam, walker, lightning = P1.kf, P1.pulse, P1.cam, P1.walker, P1.lightning
MS, MX, MF, FACE = P1.MS, P1.MX, P1.MF, P1.FACE
replay, boy_near = P3.replay, P3.boy_near
W2, H2 = 540, 960


# ----------------------------------------------------------------- word cues
def _load_words():
    for name in ("voiceover_words.json", "voiceover_words_provisional.json"):
        path = os.path.join(HERE, "audio", name)
        if os.path.exists(path):
            with open(path) as f:
                return [tuple(w) for w in json.load(f)], name
    raise FileNotFoundError("part4/audio/voiceover_words*.json")


WORDS, WORDS_SRC = _load_words()


def _n(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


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


def written(lines, phrase, t, nth=0, speed=1.0):
    """Handwriting progress (characters) so each word is written while it is said."""
    i, n = _find(phrase, nth)
    text = "\n".join(lines)
    offs = [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    prog = 0.0
    for k, (a, b) in enumerate(offs):
        s0, s1 = WORDS[min(i + k, len(WORDS) - 1)][1:3]
        s1 = s0 + (s1 - s0) / speed
        if t < s0:
            return prog
        if t < s1:
            return a + (b - a) * (t - s0) / max(s1 - s0, 1e-3)
        prog = b + 1
    return 1e9


# ----------------------------------------------------------------- cut points
CUT = 0.10
CUES = dict(
    wasnt=at("I wasn't") - CUT,
    recap=at("If you're new") - CUT,
    r2=at("a boy left") - CUT,
    leo=at("His name is") - CUT,
    ago=at("A year ago") - CUT,
    girl=at("a girl gave") - CUT,
    me=at("It was me") - CUT,
    friday=at("And on Friday") - CUT,
    good=at("For good") - CUT,
    side=at("But that's his") - CUT,
    mine=at("This is mine") - CUT,
    night=at("That night") - CUT,
    dad=at("My dad") - CUT,
    keep=at("Keep it dry") - CUT,
    back=at("I'll be back") - CUT,
    carved=at("He'd carved") - CUT,
    never=at("He never came") - CUT,
    walked=at("I walked") - CUT,
    want=at("I didn't want") - CUT,
    boy=at("There was a boy") - CUT,
    soaked=at("Soaked") - CUT,
    shaking=at("Shaking") - CUT,
    look=at("I didn't even") - CUT,
    pushed=at("I pushed") - CUT,
    ran=at("and ran so") - CUT,
    saw=at("I never saw") - CUT,
    why=at("That's why") - CUT,
    year=at("And for a whole") - CUT,
    giving=at("he's been giving") - CUT,
    umb_back=at("umbrella back to me") - 0.05,
    now=at("Now someone") - CUT,
    train=at("is getting on") - CUT,
    again=at("Again") - CUT,
    wed=at("Wednesday") - CUT,
    tied=at("I tied") - CUT,
    dont=at("Don't get on") - CUT,
    thu=at("Thursday") - CUT,
    still=at("The note was") - CUT,
    sign=at("And the café sign") - CUT,
    fri=at("Friday", 1) - CUT,
    clock=at("Seven thirty-eight") - CUT,
    hadnt=at("I hadn't") - CUT,
    iran=at("I ran", 1) - CUT,
    plat=at("Platform three") - CUT,
    seat=at("Seat fourteen") - CUT,
    doors=at("The doors") - CUT,
    s14=at("and seat fourteen") - CUT,
    empty=at("was empty") - CUT,
)
CUES["endcard"] = end("was empty") + 0.85
DURATION = round(CUES["endcard"] + 3.8, 2)
CUES["duration"] = DURATION
CUES["click"] = end("thirty-eight") - 0.2          # the clock's minute hand jumps to 38
CUES["shut"] = at("closing") + 0.7                 # the doors meet
CUES["go"] = at("and seat fourteen") + 0.35        # the train starts to move

NIGHT, DUSK, RAINDAY = ("night",), ("dusk",), ("rainday",)
PAST = "past"
STOP_PAST = dict(aframe=0)

NIGHT_BOARD = [("21:40", "RIVERTON", "3", "BOARDING"), ("21:55", "HARBOUR", "1", "")]
FRI_BOARD = [("07:40", "RIVERTON", "3", "BOARDING"), ("07:52", "HARBOUR", "1", "")]
NIGHT_X = 760 - ST.DOOR_W / 2 - (ST.CAR + ST.GAP) - ST.DOORS[0]   # her dad's door (car 1) centred
FRI_X = -2600


def maya(t, x=MX, feet=MF, **pose):
    return P1.maya(t, x, feet, **pose)


# ================================================================= helpers
def aim(depth, X, Y, Z, k=1.0, rot=0.0, t=None, amp=0.0, seed=0.0):
    """camera that puts point (X, Y) of the layer at `depth` in the centre of
    the frame, at zoom Z on that layer (optionally with hand-held drift)"""
    q = 1 - k * (1 - depth)
    if t is not None and amp > 0:
        hx, hy = P1.hand(t, amp, Z, seed)
        X, Y = X + hx, Y + hy
    return WD.Camera(W2 + (X - W2) / q, H2 + (Y - H2) / q, Z ** (1 / q), k=k, rot=rot)


def to_plat(cm, sx, sy):
    inv = skia.Matrix()
    cm.matrix(ST.D_PLAT).invert(inv)
    p = inv.mapXY(sx, sy)
    return p.x(), p.y()


def girl(t, x, feet, s, blur=0.0, alpha=1.0, rot=0.0, shadow=True, **pose):
    """Maya from the front, standing on a floor (station platform or near pavement)."""
    d = dict(t=t, **pose)

    def draw(cv):
        with Layer(cv, blur=blur, alpha=alpha):
            if shadow:
                cv.drawPath(ellipse(x, feet + 6, 95 * s / 0.75, 16 * s / 0.75), fill("#000", 0.45, blur=10))
            cv.save()
            if rot:
                cv.translate(x, feet)
                cv.rotate(rot)
                cv.translate(-x, -feet)
            C.maya(cv, x, feet - 820 * s, s, d)
            cv.restore()
    return draw


def girl_back(t, x, feet, s, blur=0.0, umbrella=True, **pose):
    """Maya from behind, holding the closed umbrella down by her side."""
    d = dict(t=t, **pose)

    def draw(cv):
        with Layer(cv, blur=blur):
            cv.drawPath(ellipse(x, feet + 6, 90 * s / 0.75, 15 * s / 0.75), fill("#000", 0.4, blur=10))
            y = feet - 820 * s
            C.maya_back(cv, x, y, s, d)
            if umbrella:
                hx, hy = x + 100 * s, y + 410 * s
                C.umbrella_closed(cv, (hx, hy + 6 * s), (hx + 26 * s, hy + 400 * s), s)
                cv.drawPath(ellipse(hx, hy + 12 * s, 12 * s, 15 * s), fill(C.MAYA["skin_sh"]))
    return draw


def boy_back(t, x, y, s, blur=0.0, **pose):
    """Leo seen from behind, a year ago: soaked hoodie, no cafe apron yet."""
    d = dict(t=t, apron=False, wet=1.0)
    d.update(pose)

    def draw(cv):
        with Layer(cv, blur=blur):
            CF.boy_back(cv, x, y, s, d)
    return draw


def held_by_him(t, x, y, s, blur=0.0):
    """her umbrella, now in his hands (in front of him, so his back hides the shaft)"""
    def draw(cv):
        with Layer(cv, blur=blur):
            C.umbrella_open(cv, (x - 20 * s, y + 230 * s), s, openk=1.0, tilt=-10, t=t, rain=1.0)
    return draw


def station(cm, light, tr=None, **kw):
    d = dict(set="station", cam=cm, light=light, train=tr, rain=1.3 if light == "night" else 1.0,
             board_at=(40, 300), sign3=(-560, 330), clock_at=(940, 400))
    d.update(kw)
    return d


def night_train(**kw):
    d = dict(x=NIGHT_X, cars=4, door=1.0, lit=1.0, rain=1.0, people=0.35, people_seed=2, dest="21:40 RIVERTON",
             dad=dict(at=(1, 0), wave=0.0))
    d.update(kw)
    return d


def fri_x(t):
    """the 07:40 pulls out at CUES['go'] and accelerates away to the left"""
    dt = max(0.0, t - CUES["go"])
    return FRI_X - 300 * dt * dt, 20 * dt   # x, blur (px per frame)


def fri_train(t, **kw):
    x, sp = fri_x(t)
    shut = t >= CUES["shut"]
    d = dict(x=x, speed=sp, cars=4, door=0.0 if shut else 1.0, lit=1.0, rain=1.0, people=0.7, people_seed=5,
             empty=(14,), dest="07:40 RIVERTON", warn=CUES["doors"] - 0.6 < t < CUES["shut"] + 0.3)
    d.update(kw)
    return d


def stamp_clock(t):
    """Friday: 07:37 until the click, then 07:38; the second hand sweeps up to 12"""
    tc = CUES["click"]
    if t < tc:
        return (7, 37, (60 + (t - tc) * 4) % 60)
    bounce = 0.3 * math.exp(-(t - tc) / 0.08) * math.sin((t - tc) * 60)
    return (7, 38 + bounce, ((t - tc) * 4) % 60)


def cry_close(u, t, run=True, z=(4.0, 4.5), rain_front=0.55, flash_in=0.0, **extra):
    """her face from the front in the storm, crying (running: a bobbing hand-held camera)"""
    bob = math.sin(t * 2 * math.pi * 2.6) if run else 0.0
    pose = dict(arms="down", turn=-0.12, look=-0.15, lookv=0.4, brow=0.95, tear=1.0, wet=0.9,
                wind=0.9 if run else 0.4, mouth=0.1, blush=0.4)
    pose.update(extra)
    c = (MX + 4 * math.sin(t * 3.1), FACE + 30 + 9 * bob, lerp(z[0], z[1], smooth(u / 2.2)))
    cm = WD.Camera(*c, k=1.0, rot=1.6 * bob)
    return dict(cam=cm, rain=1.6, dof=(18, 0, 30), shelter=False, maya=maya(t, **pose), rain_front=rain_front,
                grade=PAST, pal_over=STOP_PAST, flash=0.8 * clamp(1 - u / max(flash_in, 1e-3)) if flash_in else 0.0,
                seed=2)


# ================================================================= HOOK
def h1_ran(u, t):
    """'He said I ran off laughing...' - Part 3's flashback: she runs off into the storm."""
    return replay(P3.f_ran, P3.CUES["ran"] + 0.05, P3.CUES["ran"], 0.85, grade=None)(u, t)


def h2_cry(u, t):
    """'I wasn't laughing.' - the same moment, from the front: she is crying."""
    return cry_close(u, t, flash_in=0.18, blink=kf(u, [(1.3, 0.2), (1.45, 1.0), (1.7, 0.25)]))


# ================================================================= RECAP (Parts 1-3)
def mem(fn, t_from, t0, speed=1.0, flash_in=0.0):
    return replay(fn, t_from, t0, speed, grade="memory", flash_in=flash_in)


# ================================================================= NOW
def n_side(u, t):
    """'But that's his side.' - today, at her bus stop, the umbrella in her hands."""
    pose = dict(arms="hold", turn=-0.2, look=-0.2, lookv=0.85, brow=0.6, wet=0.2, wind=0.3)
    c = kf(u, [(0, (MX, FACE + 250, 2.0)), (1.4, (MX, FACE + 225, 2.15))])
    return dict(cam=cam(c, t, 1.5), tod=RAINDAY, rain=1.0, dof=(5, 0, 14), maya=maya(t, **pose),
                pal_over=P3.pal(), led="14  CENTRAL 4'", flash=0.6 * clamp(1 - u / 0.15), seed=10)


def n_mine(u, t):
    """'This is mine.' - she looks up, straight at us.  A whip pan into the past."""
    span = CUES["night"] - CUES["mine"]
    up = smooth(clamp((u - 0.15) / 0.5))
    pose = dict(arms="hold", turn=-0.08, look=lerp(-0.2, 0.0, up), lookv=lerp(0.8, 0.0, up), brow=0.55,
                tear=0.45, wet=0.2, wind=0.3)
    c = (MX, FACE + 40, lerp(3.6, 3.9, smooth(u / span)))
    whip = 240 * ease_in(clamp((u - (span - 0.22)) / 0.22))
    return dict(cam=cam(c, t, 1.0), tod=RAINDAY, rain=1.0, dof=(16, 0, 30), maya=maya(t, **pose),
                pal_over=P3.pal(), whip=whip, seed=11)


# ================================================================= 1 YEAR AGO: the station
def p_station(u, t):
    """'That night, I'd just come from the station.' - platform 3, the 9:40 in, a storm."""
    whip = 240 * (1 - ease_out(clamp(u / 0.4)))
    cm = WD.Camera(540 + 12 * math.sin(t * 0.7), 990, lerp(1.0, 1.07, smooth(u / 2.4)))
    items = [girl(t, 300, 1830, 0.64, arms="cane", turn=0.55, look=0.75, lookv=-0.1, brow=0.55, tear=0.3, wet=0.2)]
    return station(cm, "night", night_train(), whip=whip, flash=0.7 * clamp(1 - u / 0.3),
                   lightning=lightning(u, 0.9), board=NIGHT_BOARD, clock=(21, 38, (t * 6) % 60),
                   near_extra=items, grade=PAST, seed=30)


def p_dad(u, t):
    """'My dad was getting on the nine-forty train.' - he turns in the lit doorway; her back."""
    cm = aim(ST.D_TRAIN, 760, 1060, lerp(1.45, 1.55, smooth(u / 2.7)), t=t, amp=2.0)
    px, py = to_plat(cm, 250, 1950)
    wave = smooth(clamp((t - at("nine-forty")) / 0.5))
    tr = night_train(dad=dict(at=(1, 0), wave=wave))
    return station(cm, "night", tr, dof=(10, 1.5, 0, 0), board=NIGHT_BOARD, clock=(21, 39, (t * 6) % 60),
                   near_extra=[girl_back(t, px, py, 0.95, blur=4.0, wet=0.15)], grade=PAST, seed=31)


def p_keep(u, t):
    """'Keep it dry for me, kiddo.' - her dad, a silhouette against the warm carriage, waving."""
    cm = aim(ST.D_TRAIN, 760, 1000, lerp(2.5, 2.75, smooth(u / 2.3)), t=t, amp=2.0, seed=1)
    tr = night_train(dad=dict(at=(1, 0), wave=1.0))
    return station(cm, "night", tr, dof=(12, 0, 0, 0), grade=PAST, seed=32)


def p_back(u, t):
    """'I'll be back for your birthday.' - her face, looking up at him."""
    cm = aim(ST.D_PLAT, 540, 1290, lerp(3.3, 3.55, smooth(u / 2.3)), t=t, amp=1.5)
    pose = dict(arms="cane", turn=0.25, look=0.3, lookv=-0.5, smile=kf(u, [(0.4, 0.0), (1.2, 0.35)]), tear=0.6,
                brow=0.35, blush=0.3, wet=0.15)
    tr = night_train(dad=dict(at=(1, 0), wave=1.0))
    return station(cm, "night", tr, dof=(16, 12, 0, 0), near_extra=[girl(t, 540, 1905, 0.75, **pose)],
                   key_at=(900, 900), grade=PAST, seed=33)


def p_carve(u, t):
    """'He'd carved an M in the handle, so I'd never lose it.'"""
    t0, t1 = at("carved"), end("M") + 0.15
    v = ease_io(clamp(u / 2.2))
    return dict(set="note", cam=WD.Camera(lerp(500, 392, v), lerp(760, 468, v), lerp(1.3, 2.55, v), k=0),
                light="night", notes=[], handle=(250, 400, 520, 28), carve_k=clamp((t - t0) / (t1 - t0)),
                rain=0.0, focus_at=(540, 900), focus_r=480, grade=PAST, seed=34)


def p_gone(u, t):
    """'He never came back.' - down the line: his tail lights shrink into the rain."""
    span = CUES["walked"] - CUES["never"]
    tz = 7.5 + 120 * ease_in(clamp(u / (span + 0.6)))

    def umb(cv, fx, fy, s):
        hx, hy = fx + 100 * s, fy - 410 * s
        C.umbrella_closed(cv, (hx, hy + 6 * s), (hx + 26 * s, hy + 400 * s), s)
    return dict(set="tracks", light="night", tz=tz, f=lerp(760, 800, u / span),
                maya=dict(at=(2.55, 1.0, 3.1), arms="down", wet=0.3, extra=[umb]), rain=1.4,
                darken=lerp(1.0, 0.8, smooth(u / span)), grade=PAST, seed=35)


# ================================================================= 1 YEAR AGO: the bus stop
def p_walk(u, t):
    """'I walked to my bus stop, crying.'"""
    t0, t1 = CUES["walked"], CUES["want"]
    x, step, bob = walker(t, 1330, 980, t0 - 0.2, t1 + 0.3, stride=140)
    pose = dict(arms="umbrella", tilt=4, urain=1.0, turn=-0.35, look=-0.2, lookv=0.7, brow=0.95, tear=1.0,
                mouth=0.08, wet=0.35, step=step, wind=0.4)
    c = (x - 30, FACE + 160 + bob, 2.3)
    return dict(cam=cam(c, t, 2.0), rain=1.6, dof=(8, 0, 20), shelter=False, maya=maya(t, x, MF + bob, **pose),
                grade=PAST, pal_over=STOP_PAST, lightning=0.5 * lightning(u, 1.4), seed=36)


def p_want(u, t):
    """'I didn't want his umbrella anymore.' - she lets it tip away; the rain hits her."""
    lower = smooth(clamp((t - at("anymore") + 0.4) / 0.7))
    pose = dict(arms="umbrella", tilt=lerp(4, 40, lower), urain=1.0, turn=-0.1, look=-0.1, lookv=0.65, brow=0.95,
                tear=1.0, mouth=0.1, wet=lerp(0.35, 0.8, lower), blink=0.2 + 0.5 * lower)
    c = (MX, FACE + 70, lerp(3.2, 3.45, smooth(u / 2.1)))
    return dict(cam=cam(c, t, 1.5, seed=2), rain=1.6, dof=(16, 0, 30), shelter=False, maya=maya(t, **pose),
                rain_front=lerp(0.2, 0.6, lower), grade=PAST, pal_over=STOP_PAST, seed=37)


def p_boy(u, t):
    """'There was a boy there.' - what she saw through the tears: a blur in the shelter."""
    pose = dict(turn=0.25, look=0.4, lookv=0.6, brow=0.7, wet=1.0, shiver=0.8, cold=1.0)
    c = kf(u, [(0, (720, MF - 500, 1.55)), (1.3, (730, MF - 520, 1.7))])
    return dict(cam=cam(c, t, 2.0), rain=1.6, dof=(10, 0, 20), grade=PAST, pal_over=STOP_PAST,
                near_extra=[boy_near(t, 790, **pose)], rain_front=0.35, blur=lerp(16, 8, smooth(u / 1.3)),
                led="14  CENTRAL --", seed=38)


def p_soaked(u, t):
    """'Soaked.' - closer: his hoodie wet through, head down."""
    pose = dict(turn=0.2, look=0.3, lookv=1.0, brow=0.8, wet=1.0, shiver=0.9, cold=1.0)
    c = (800, FACE + 250, 3.3 + 0.2 * u)
    return dict(cam=cam(c, t, 1.5, seed=3), rain=1.6, dof=(16, 0, 30), shelter=False, grade=PAST,
                pal_over=STOP_PAST, near_extra=[boy_near(t, 790, **pose)], rain_front=0.4, blur=4.0, seed=39)


def p_shaking(u, t):
    """'Shaking.' - his arms wrapped round himself, trembling."""
    pose = dict(turn=0.2, look=0.3, lookv=1.0, brow=0.8, wet=1.0, shiver=1.0, cold=1.0)
    sh = 3.0 * math.sin(t * 53)
    c = (790 + sh, FACE + 330, 3.6 + 0.25 * u)
    return dict(cam=cam(c, t, 1.0, seed=4), rain=1.6, dof=(18, 0, 30), shelter=False, grade=PAST,
                pal_over=STOP_PAST, near_extra=[boy_near(t, 790, **pose)], rain_front=0.45, blur=2.0, seed=40)


def p_look(u, t):
    """'I didn't even look at his face.' - her face, eyes down; his wet back in front of us."""
    c = kf(u, [(0, (MX + 90, FACE + 70, 2.9)), (1.8, (MX + 90, FACE + 60, 3.15))])
    pose = dict(arms="umbrella", tilt=24, urain=1.0, turn=0.35, look=0.35, lookv=0.9, brow=0.95, tear=1.0, wet=0.4,
                blink=0.3)
    return dict(cam=cam(c, t, 1.5, seed=5), rain=1.6, dof=(16, 0, 30), shelter=False, grade=PAST,
                pal_over=STOP_PAST, near_extra=[girl(t, MX, MF, MS, **pose),
                                                boy_back(t, MX + 260, FACE + 130, MS * 1.55, blur=8)], seed=41)


def p_pushed(u, t):
    """'I pushed the umbrella into his hands...' - and steps back into the rain."""
    tp = at("into his hands") - 0.15
    swap = t >= tp
    back = smooth(clamp((t - tp - 0.2) / 0.9))
    c = kf(u, [(0, (MX + 170, FACE + 190, 2.2)), (2.1, (MX + 160, FACE + 185, 2.3))])
    bx, by, bs = MX + 300, FACE + 130, MS * 1.55
    if not swap:
        her = girl(t, MX, MF, MS, arms="umbrella", tilt=24, urain=1.0, turn=0.35, look=0.35, lookv=0.9, brow=0.95,
                   tear=1.0, wet=0.4)
        items = [her, boy_back(t, bx, by, bs, blur=7)]
    else:
        her = girl(t, MX - 70 * back, MF, MS, arms="reach" if back < 0.5 else "down", turn=0.35 - 0.5 * back,
                   look=0.35 - 0.6 * back, lookv=0.9, brow=0.95, tear=1.0, wet=0.4 + 0.5 * back, blink=0.4)
        items = [her, held_by_him(t, bx, by, bs, blur=4), boy_back(t, bx, by, bs, blur=7)]
    return dict(cam=cam(c, t, 2.0, seed=6), rain=1.6, dof=(14, 0, 30), shelter=False, grade=PAST,
                pal_over=STOP_PAST, near_extra=items, rain_front=0.2 + 0.3 * back, seed=42)


def p_ran(u, t):
    """'...and ran, so he wouldn't see me cry.'"""
    shut = kf(t, [(at("cry") - 0.3, 0.25), (at("cry"), 1.0)])
    return cry_close(u, t, z=(3.4, 4.2), rain_front=0.7, wet=1.0, blink=shut, lookv=0.25)


def p_saw(u, t):
    """'I never saw him.' - Part 3's flashback again: the boy under her umbrella, her gone."""
    st = replay(P3.f_ran, P3.CUES["ran"] + 1.2, P3.CUES["ran"], 0.6, grade=None)(u, t)
    st["blur"] = 3.0
    st["darken"] = 0.85
    return st


# ================================================================= today
def p_why(u, t):
    """'That's why I didn't remember.' - today: she opens her eyes."""
    pose = dict(arms="hold", turn=-0.1, look=-0.1, lookv=0.5, brow=0.7, tear=0.7, wet=0.2, wind=0.3,
                blink=kf(u, [(0.0, 1.0), (0.9, 1.0), (1.2, 0.0)]))
    c = (MX, FACE + 40, lerp(3.7, 3.95, smooth(u / 2.0)))
    return dict(cam=cam(c, t, 1.0, seed=7), tod=RAINDAY, rain=1.0, dof=(16, 0, 30), maya=maya(t, **pose),
                pal_over=P3.pal(), flash=0.6 * clamp(1 - u / 0.15), seed=12)


def teardrop(t, t0, x, y):
    """a tear falls onto the handle (note-set coords) and stays as a wet spot"""
    def draw(cv):
        v = (t - t0) / 0.35
        if v < 0:
            return
        if v < 1:
            yy = y - 420 * (1 - v * v)
            cv.drawPath(ellipse(x, yy, 7, 10), fill("#dfeaff", 0.85))
            cv.drawCircle(x - 2, yy - 3, 2.5, fill("#ffffff", 0.9))
            return
        w = t - t0 - 0.35
        cv.drawPath(ellipse(x, y, 13, 8), fill("#3a2a1a", 0.35))
        cv.drawPath(ellipse(x - 3, y - 2, 6, 3), fill("#ffffff", 0.5))
        if w < 0.4:
            r = 10 + 90 * w
            cv.drawPath(ellipse(x, y, r, r * 0.5), fill("#dfeaff", 0.0))
            for i in range(6):
                a = i * 1.05 + 0.3
                cv.drawCircle(x + math.cos(a) * r, y + math.sin(a) * r * 0.5 - 30 * w, 2.5, fill("#dfeaff", 0.8 * (1 - w / 0.4)))
    return draw


def p_handle(u, t):
    """'...umbrella back to me.' - the handle, today; a tear lands on the M."""
    v = ease_io(clamp(u / 1.9))
    return dict(set="note", cam=WD.Camera(lerp(470, 395, v), lerp(620, 472, v), lerp(1.8, 2.6, v), k=0),
                light="morning", notes=[], handle=(250, 400, 520, 28), rain=0.0, focus_at=(540, 900), focus_r=520,
                near_extra=[teardrop(t, at("back to me") - 0.1, 400, 466)], seed=13)


def p_now(u, t):
    """'Now someone I love...' - Leo, behind the rainy cafe window."""
    st = P3.a_window(u, t)
    st["flash"] = 0.5 * clamp(1 - u / 0.15)
    return st


def p_train(u, t):
    """'...is getting on a train.' - his ticket: FRI 07:40."""
    return P3.c_ticket(u + 0.4, t)


def p_again(u, t):
    """'Again.' - a year ago: the doors close on her dad."""
    k = 1 - ease_io(clamp((u - 0.05) / 0.5))
    thud = 6 * pulse(u, 0.55, 0.12) * math.sin(u * 70)
    cm = aim(ST.D_TRAIN, 760 + thud, 1000, 2.2)
    tr = night_train(door_k={(1, 0): k}, warn=True, dad=dict(at=(1, 0), wave=0.0))
    return station(cm, "night", tr, dof=(10, 0, 0, 0), flash=0.85 * clamp(1 - u / 0.15), grade=PAST,
                   darken=lerp(1.0, 0.7, smooth((u - 0.7) / 0.5)), seed=43)


# ================================================================= this week
def c_wed(u, t):
    """'Wednesday.' - dusk: the umbrella back on the bench, in the rain."""
    c = kf(u, [(0, (560, 1255, 1.22)), (1.0, (575, 1260, 1.28))])
    return dict(cam=cam(c, t, 1.0), tod=DUSK, rain=0.9, dof=(2.0, 0, 9), umb_bench={},
                pal_over=P3.pal(lamp_on=0.7), led="14  CENTRAL 6'", flash=0.5 * clamp(1 - u / 0.12), seed=14)


def c_tied(u, t):
    """'I tied one last note to the handle.'"""
    pose = dict(arms="reach", turn=-0.55, look=-0.8, lookv=0.85, brow=0.7, tear=0.3, wind=0.3, wet=0.3)
    c = kf(u, [(0, (520, 1400, 2.0)), (2.3, (505, 1415, 2.15))])
    return dict(cam=cam(c, t, 2, seed=2), tod=DUSK, pal_over=P3.pal(lamp_on=0.7), rain=0.9, dof=(6.0, 0, 18),
                umb_bench={}, near_extra=[P2.note_on_handle("hers", t)], maya=maya(t, 640, **pose), seed=15)


DONT = ["Don't get on", "that train."]


def c_dont(u, t):
    """'"Don't get on that train."' - written as she says it."""
    n = dict(kind="hers", x=545, y=850, w=860, h=560, rot=-4, lines=DONT, size=118, top=220, pad=80,
             progress=written(DONT, "Don't get on that train", t), damp=0.3, seed=4)
    return dict(set="note", cam=WD.Camera(540, 940, 1.04 + 0.04 * u, k=0), light="night", notes=[n], rain=0.9,
                handle=(250, 400, 520, 28), focus_at=(540, 860), seed=16)


def c_thu(u, t):
    """'Thursday.' - dawn: the umbrella and her note, still on the bench."""
    c = kf(u, [(0, (560, 1255, 1.22)), (1.0, (565, 1300, 1.4))])
    return dict(cam=cam(c, t, 1.0), tod=("night", "rainday", 0.6), rain=0.9, dof=(2.0, 0, 9), umb_bench={},
                near_extra=[P2.note_on_handle("hers", t)], pal_over=P3.pal(lamp_on=0.4), led="14  CENTRAL 7'",
                flash=0.5 * clamp(1 - u / 0.12), seed=17)


def c_still(u, t):
    """'The note was still there.' - unread, soaked through, no answer."""
    n = dict(kind="hers", x=545, y=850, w=860, h=560, rot=-4, lines=DONT, size=118, top=220, pad=80, damp=1.4,
             seed=4)
    return dict(set="note", cam=WD.Camera(540, 920, 1.12 + 0.06 * u, k=0), light="morning", notes=[n], rain=1.0,
                handle=(250, 400, 520, 28), focus_at=(540, 860), seed=18)


def c_sign(u, t):
    """'And the cafe sign was wiped clean.' - (look in the bottom corner)"""
    v = ease_io(clamp(u / 2.4))
    return dict(set="chalk", cam=WD.Camera(lerp(540, 580, v), lerp(900, 1010, v), lerp(1.02, 1.1, v)),
                progress=0, wiped=1.0, hand=False, rain=0.5, seed=19)


# ================================================================= Friday
def c_fri(u, t):
    """'Friday.' - platform 3, the 07:40 waiting with its doors open."""
    cm = WD.Camera(540, 990, lerp(1.0, 1.05, smooth(u / 1.0)))
    return station(cm, "morning", fri_train(t), board=FRI_BOARD, clock=stamp_clock(t), flash=0.5 * clamp(1 - u / 0.12),
                   seed=50)


def c_clock(u, t):
    """'Seven thirty-eight.'"""
    cm = aim(ST.D_PLAT, 940, 400, lerp(6.2, 6.8, smooth(u / 1.5)), k=0.3)
    return station(cm, "morning", fri_train(t), board=FRI_BOARD, clock=stamp_clock(t), dof=(14, 14, 0, 0), seed=51)


def c_hadnt(u, t):
    """'I hadn't been to that station in a year.' - she stops dead at the top of the platform."""
    cm = WD.Camera(540, lerp(990, 1040, smooth(u / 2.2)), lerp(1.0, 1.12, smooth(u / 2.2)))
    breath = 4 * math.sin(t * 2 * math.pi * 0.9)
    me = girl_back(t, 560, 2010 + breath * 0.2, 1.02, umbrella=False, arms="down", wet=0.85, wind=0.2)
    return station(cm, "morning", fri_train(t), board=FRI_BOARD, clock=stamp_clock(t), near_extra=[me], seed=52)


def c_iran(u, t):
    """'I ran.' - along the train, tracking with her."""
    t0 = CUES["iran"]
    x = 200 + 820 * (t - t0)
    bob = abs(math.sin((t - t0) * math.pi * 3.2))
    cm = aim(ST.D_PLAT, x + 60, 1300, 1.3)
    me = girl(t, x, 1850 - 14 * bob, 0.78, rot=9, arms="down", step=(t - t0) * 3.2, turn=0.85, look=0.9, lookv=0.1,
              brow=0.8, mouth=0.15, wet=0.85, wind=1.0)
    return station(cm, "morning", fri_train(t), board=FRI_BOARD, clock=stamp_clock(t), near_extra=[me],
                   dof=(8, 2.0, 0, 0), seed=53)


def c_plat(u, t):
    """'Platform three.' - she runs under the sign."""
    t0 = CUES["plat"]
    x = -950 + 1100 * (t - t0)
    cm = aim(ST.D_PLAT, -440, 760, 1.55, rot=-3)
    me = girl(t, x, 1850, 0.78, rot=9, blur=3, arms="down", step=(t - t0) * 3.2, turn=0.85, look=0.9, lookv=-0.1,
              brow=0.8, mouth=0.15, wet=0.85, wind=1.0)
    return station(cm, "morning", fri_train(t), board=FRI_BOARD, clock=stamp_clock(t), near_extra=[me],
                   dof=(8, 3.0, 0, 0), seed=54)


def _win_c(seat):
    tr = dict(x=FRI_X)
    return ST.window_x(tr, seat) + ST.WIN_W / 2


def c_seat(u, t):
    """'Seat fourteen.' - the numbers going past: 12, 13... the door, 14."""
    span = CUES["doors"] - CUES["seat"]
    v = ease_io(clamp(u / span))
    X = lerp(_win_c(12), _win_c(14) - 120, v)
    cm = aim(ST.D_TRAIN, X, 880, 1.75)
    bob = abs(math.sin(t * math.pi * 3.2))
    px, py = to_plat(cm, 230, 1990 - 16 * bob)
    me = girl_back(t, px, py, 1.0, blur=5, umbrella=False, step=t * 3.2, run=1.0, arms="run", wet=0.85, wind=0.8)
    return station(cm, "morning", fri_train(t), dof=(8, 0, 0, 0), near_extra=[me], seed=55)


def c_doors(u, t):
    """'The doors were closing...'"""
    tr = fri_train(t)
    dc = ST.door_x(dict(x=FRI_X), 2, 0) + ST.DOOR_W / 2
    k = 1 - ease_io(clamp((t - (CUES["shut"] - 0.9)) / 0.9))
    tr["door_k"] = {(2, 0): k}
    tr["door"] = k
    thud = 5 * pulse(t, CUES["shut"], 0.1) * math.sin(t * 80)
    cm = aim(ST.D_TRAIN, dc + thud, 990, lerp(2.0, 2.2, smooth(u / 1.6)))
    return station(cm, "morning", tr, dof=(10, 0, 0, 0), seed=56)


def c_s14(u, t):
    """'...and seat fourteen...' - through the glass: seat 14."""
    cm = aim(ST.D_TRAIN, _win_c(14) + 10, 860, lerp(2.5, 2.8, smooth(u / 1.8)))
    return station(cm, "morning", fri_train(t), dof=(10, 0, 0, 0), seed=57)


def c_empty(u, t):
    """'...was empty.' - the train pulls out past her; 14 goes by, empty."""
    cm = WD.Camera(540, 1000, lerp(1.06, 0.98, smooth(u / 5.0)))
    me = girl(t, 600, 1800, 0.72, arms="down", turn=-0.45, look=-0.7, lookv=0.05, brow=0.9, tear=0.8, wet=0.85,
              wind=0.3, blink=kf(u, [(1.2, 0.0), (1.35, 1.0), (1.5, 0.1)]))
    tick = lambda cv: ST.torn_ticket(cv, 420, 1880, 1.0, rot=16)  # noqa: E731
    return station(cm, "morning", fri_train(t), board=[("07:40", "RIVERTON", "3", "DEPARTED"),
                                                       ("07:52", "HARBOUR", "1", "")],
                   clock=(7, 40, (t * 6) % 60), near_extra=[tick, me], dof=(4, 0, 0, 0), seed=58)


def s_end(u, t):
    st = c_empty(CUES["endcard"] - CUES["empty"] + u, t)
    st["darken"] = lerp(1.0, 0.4, smooth(u / 0.8))
    st["blur"] = lerp(0.0, 9.0, smooth(u / 0.8))
    return st


# ================================================================= EDIT
def build():
    S = T.ToonShot
    c = CUES
    P3C, P2C = P3.CUES, P2.CUES
    shots = [
        S(0.0, c["wasnt"], h1_ran, "hook: she ran off"),
        S(c["wasnt"], c["recap"], h2_cry, "hook: crying"),
        S(c["recap"], c["r2"], mem(P1.s01_hook, 0.45, 0.0, 0.8, flash_in=0.15), "recap: umbrella"),
        S(c["r2"], c["leo"], mem(P1.s07_rain_again, 18.1, 17.8, 1.0), "recap: he leaves it"),
        S(c["leo"], c["ago"], mem(P3.t_hi, P3C["hi"] + 0.25, P3C["hi"]), "recap: Leo"),
        S(c["ago"], c["girl"], mem(P3.f_someone, P3C["someone"] + 0.2, P3C["someone"]), "recap: storm"),
        S(c["girl"], c["me"], mem(P3.f_pushed, P3C["pushed"] + 0.1, P3C["pushed"]), "recap: a girl"),
        S(c["me"], c["friday"], mem(P3.t_you, P3C["you"], P3C["you"]), "recap: it was me"),
        S(c["friday"], c["good"], mem(P3.c_ticket, P3C["friday"] + 0.3, P3C["friday"]), "recap: the ticket"),
        S(c["good"], c["side"], mem(P3.c_good, P3C["good"], P3C["good"]), "recap: for good"),
        S(c["side"], c["mine"], n_side, "his side"),
        S(c["mine"], c["night"], n_mine, "this is mine"),
        S(c["night"], c["dad"], p_station, "1 year ago: the station"),
        S(c["dad"], c["keep"], p_dad, "her dad"),
        S(c["keep"], c["back"], p_keep, "keep it dry"),
        S(c["back"], c["carved"], p_back, "your birthday"),
        S(c["carved"], c["never"], p_carve, "the M"),
        S(c["never"], c["walked"], p_gone, "never came back"),
        S(c["walked"], c["want"], p_walk, "walked, crying"),
        S(c["want"], c["boy"], p_want, "didn't want it"),
        S(c["boy"], c["soaked"], p_boy, "a boy"),
        S(c["soaked"], c["shaking"], p_soaked, "soaked"),
        S(c["shaking"], c["look"], p_shaking, "shaking"),
        S(c["look"], c["pushed"], p_look, "didn't look"),
        S(c["pushed"], c["ran"], p_pushed, "pushed it"),
        S(c["ran"], c["saw"], p_ran, "ran"),
        S(c["saw"], c["why"], p_saw, "never saw him"),
        S(c["why"], c["year"], p_why, "didn't remember"),
        S(c["year"], c["giving"], mem(P2.s_morning, P2C["morning"] + 0.55, P2C["morning"], 0.72), "a whole year"),
        S(c["giving"], c["umb_back"], mem(P1.s03_pickup, 5.2, 4.85, 1.0), "giving it back"),
        S(c["umb_back"], c["now"], p_handle, "dad's umbrella"),
        S(c["now"], c["train"], p_now, "someone I love"),
        S(c["train"], c["again"], p_train, "a train"),
        S(c["again"], c["wed"], p_again, "again"),
        S(c["wed"], c["tied"], c_wed, "wednesday"),
        S(c["tied"], c["dont"], c_tied, "one last note"),
        S(c["dont"], c["thu"], c_dont, "don't get on"),
        S(c["thu"], c["still"], c_thu, "thursday"),
        S(c["still"], c["sign"], c_still, "still there"),
        S(c["sign"], c["fri"], c_sign, "sign wiped"),
        S(c["fri"], c["clock"], c_fri, "friday"),
        S(c["clock"], c["hadnt"], c_clock, "07:38"),
        S(c["hadnt"], c["iran"], c_hadnt, "the station"),
        S(c["iran"], c["plat"], c_iran, "I ran"),
        S(c["plat"], c["seat"], c_plat, "platform 3"),
        S(c["seat"], c["doors"], c_seat, "seat 14"),
        S(c["doors"], c["s14"], c_doors, "doors closing"),
        S(c["s14"], c["empty"], c_s14, "seat 14"),
        S(c["empty"], c["endcard"], c_empty, "empty"),
        S(c["endcard"], DURATION, s_end, "end card"),
    ]
    white, yellow, red = (255, 255, 255), (255, 214, 77), (255, 92, 80)
    hook = dict(t1=c["recap"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=74, spans=[("She didn't forget him…", white)], cx=W2, cy=330,
                               stroke=7)),
        dict(t=c["wasnt"] + 0.05, item=dict(font=E.F_XBOLD, size=82, spans=[("…she never", white), ("SAW", yellow),
                                                                            ("him", white)],
                                            cx=W2, cy=450, stroke=7, emoji=("\U0001F494", 76))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["recap"], anim="fade", item=dict(font=E.F_SEMI, size=40,
                                                          text="THE UMBRELLA GIRL  ·  PART 4  ·  HER SIDE",
                                                          cx=W2, cy=196, stroke=4, fill=white)),
        dict(t0=c["recap"], t1=c["side"], anim="fade", out=0.3,
             item=dict(font=E.F_XBOLD, size=54, text="PREVIOUSLY", cx=W2, cy=250, stroke=5, fill=white,
                       emoji=("⏪", 54))),
        dict(t0=c["mine"] + 0.1, t1=c["night"], anim="pop", out=0.15,
             item=dict(font=E.F_XBOLD, size=60, text="HER SIDE", cx=W2, cy=250, stroke=5, fill=yellow,
                       emoji=("\U0001F49B", 56))),
        dict(t0=at("That night") - 0.05, t1=c["dad"] + 0.9, anim="stamp", out=0.3,
             item=dict(font=E.F_XBOLD, size=120, text="1 YEAR AGO", cx=W2, cy=620, stroke=8, fill=yellow)),
        dict(t0=at("Wednesday"), t1=c["tied"] + 0.3, anim="stamp", out=0.25,
             item=dict(font=E.F_XBOLD, size=104, text="WEDNESDAY", cx=W2, cy=600, stroke=7, fill=white)),
        dict(t0=at("Thursday"), t1=c["still"] + 0.3, anim="stamp", out=0.25,
             item=dict(font=E.F_XBOLD, size=104, text="THURSDAY", cx=W2, cy=600, stroke=7, fill=white)),
        dict(t0=at("Friday", 1), t1=c["clock"], anim="stamp", out=0.2,
             item=dict(font=E.F_XBOLD, size=120, text="FRIDAY", cx=W2, cy=600, stroke=8, fill=yellow)),
        dict(t0=c["click"], t1=c["hadnt"] + 0.4, anim="stamp", out=0.25,
             item=dict(font=E.F_XBOLD, size=96, text="07:38", cx=W2, cy=1560, stroke=7, fill=red)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.25, item=dict(font=E.F_XBOLD, size=84, text="So where", cx=W2, cy=640, stroke=6, fill=white)),
        dict(t=t0 + 0.40, item=dict(font=E.F_XBOLD, size=84, text="is Leo?", cx=W2, cy=745, stroke=6, fill=white,
                                    emoji=("\U0001F633", 84))),
        dict(t=t0 + 1.00, item=dict(font=E.F_XBOLD, size=130, text="FINAL PART", cx=W2, cy=1000, stroke=8,
                                    fill=yellow, emoji=("☂", 120))),
        dict(t=t0 + 1.50, item=dict(font=E.F_SEMI, size=50, text="Follow so you don't miss it", cx=W2, cy=1160,
                                    stroke=4, fill=white)),
    ])
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays)
