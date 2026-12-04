"""Part 5 (the finale) as a 2D animated short: "The Last Rain".

Every frame is drawn in code (tools/toon_*.py): no photos, no AI images.
Like Parts 2-4, the edit is cued by the words of the voiceover: every cut is
`at("some phrase")`, looked up in audio/voiceover_words.json, so a new
recording re-times the whole video.

Story beats
  0  HOOK        Part 4's last shot - the train pulls out, seat 14 empty, Maya
                 alone on platform 3 - then the camera pulls back: Leo is
                 standing right behind her, her umbrella in his hand.
  1  PREVIOUSLY  Parts 1-4 in 14 s, for new viewers (both voices)
  2  HIS SIDE    06:50: her umbrella on the bench with her note, "Don't get
                 on that train."  He didn't even know her name.  He went
                 anyway.  07:38: the doors open, he almost gets on... someone
                 running: a yellow scarf runs right past him.  She doesn't see
                 him.  He tears his ticket in half.  The doors close; he is
                 three steps behind her - and she runs, like a year ago.
  3  HER SIDE    the bus stop in the rain: for the first time, no umbrella on
                 the bench.  Bus 14 comes and goes without her.  She stands in
                 the rain like he did a year ago... and the rain stops falling
                 on her.  "I think this is yours."  "It's you."  "Hi. I'm Leo."
                 "I'm Maya."  "M."  (Her dad, from Part 4: "Keep it dry for me,
                 kiddo.")
  4  ENDING      two people under one umbrella; the rain thins and the sun
                 comes out.  "Every time it rained, someone left me an
                 umbrella. This time... I stayed to find out who."  THE END.

Hidden clue, for rewatchers
  * her note is still tied to the umbrella in his hand in the very first
    shot, on platform 3: he had read "Don't get on that train" before he
    got there
"""
import importlib.util
import json
import math
import os
import re

import skia

import toon as T
import toon_chars as C
import toon_finale as FN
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


P4 = _load("p4edit", "part4")      # Part 4 loads Part 3 (P4.P3), Part 2 and Part 1
P3, P2, P1 = P4.P3, P4.P2, P4.P1
kf, pulse, cam, walker = P1.kf, P1.pulse, P1.cam, P1.walker
MS, MX, MF, FACE = P1.MS, P1.MX, P1.MF, P1.FACE
replay, boy_near, maya_back_near = P3.replay, P3.boy_near, P3.maya_back_near
aim, to_plat, girl, station = P4.aim, P4.to_plat, P4.girl, P4.station
P3C, P4C = P3.CUES, P4.CUES
W2, H2 = 540, 960
LS = MS * 1.02                       # Leo's scale on the near pavement
LFACE = MF - 820 * LS                # his face centre there


# ----------------------------------------------------------------- word cues
def _load_words():
    for name in ("voiceover_words.json", "voiceover_words_provisional.json"):
        path = os.path.join(HERE, "audio", name)
        if os.path.exists(path):
            with open(path) as f:
                return [tuple(w) for w in json.load(f)], name
    raise FileNotFoundError("part5/audio/voiceover_words*.json")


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


# ----------------------------------------------------------------- cut points
CUT = 0.10
CUES = dict(
    because=at("because") - CUT,
    recap=at("If you're new") - CUT,
    r_left=at("I left an umbrella") - CUT,
    r_hers=at("It was hers") - CUT,
    r_gave=at("She gave it") - CUT,
    r_dad=at("the night my dad") - CUT,
    r_never=at("and never came") - CUT,
    r_today=at("And today") - CUT,
    r_s14=at("Seat fourteen", 1) - CUT,
    fifty=at("Six fifty") - CUT,
    note=at("with a note") - CUT,
    dont=at("Don't get on") - CUT,
    name=at("I didn't even know") - CUT,
    letter=at("Just one letter") - CUT,
    sorry=at("I thought she") - CUT,
    anyway=at("So I went") - CUT,
    clock=at("Seven thirty-eight") - CUT,
    open=at("The doors were open") - CUT,
    almost=at("I almost") - CUT,
    heard=at("Then I heard") - CUT,
    scarf=at("A yellow scarf") - CUT,
    see=at("She didn't see me") - CUT,
    tore=at("So I tore") - CUT,
    closed=at("The doors closed") - CUT,
    steps=at("and I was three") - CUT,
    before=at("But before I") - CUT,
    ran=at("she ran") - CUT,
    year=at("Just like a year") - CUT,
    knew=at("This time I knew") - CUT,
    back=at("I went back") - CUT,
    first=at("For the first time") - CUT,
    bus=at("Bus fourteen came") - CUT,
    didnt=at("I didn't get on") - CUT,
    stood=at("I just stood") - CUT,
    like=at("like he did") - CUT,
    stopped=at("And then the rain") - CUT,
    yours=at("I think this") - CUT,
    you=at("It's you") - CUT,
    hi=at("Hi I'm Leo") - CUT,
    maya=at("I'm Maya") - CUT,
    m=at("M", 1) - CUT,
    dad=end("M", 1) + 0.45,                  # her dad's line from Part 4 comes back (placed in the mix)
    every=at("Every time it rained", 1) - CUT,
    this=at("This time", 1) - CUT,
)
CUES["endcard"] = end("find out who") + 1.1
DURATION = round(CUES["endcard"] + 4.6, 2)
CUES["duration"] = DURATION
CUES["tear"] = at("tore") + 0.15             # the ticket rips
CUES["shut"] = at("closed") + 0.2            # the doors meet
CUES["held"] = at("rain stopped") - 0.45     # the umbrella comes over her

RAINDAY, DAWN = ("rainday",), ("night", "rainday", 0.62)
STOP = dict(aframe=1)
PAST = "past"
P4E = P4C["empty"]
STATIC_TP = P4C["doors"] - 1.5                # Part 4's time with the 07:40 standing, doors open, 07:38
H_TP0 = P4E - 0.35                            # Part 4's time at the start of our hook


# ================================================================= helpers
def mem(fn, t_from, t0, speed=1.0, flash_in=0.0, grade="memory"):
    return replay(fn, t_from, t0, speed, grade=grade, flash_in=flash_in)


def leo(t, x, feet, s, blur=0.0, alpha=1.0, shadow=True, **pose):
    """Leo from the front, standing on a floor (platform or pavement)."""
    d = dict(t=t, wet=0.25, apron=False)
    d.update(pose)

    def draw(cv):
        with Layer(cv, blur=blur, alpha=alpha):
            if shadow:
                cv.drawPath(ellipse(x, feet + 6, 95 * s / 0.75, 16 * s / 0.75), fill("#000", 0.45, blur=10))
            C.boy(cv, x, feet - 820 * s, s, d)
    return draw


def leo_back(t, x, feet, s, blur=0.0, **pose):
    d = dict(t=t, umbrella=True, note=True, ticket=False, wet=0.2)
    d.update(pose)

    def draw(cv):
        with Layer(cv, blur=blur):
            if d.get("legs", True):
                cv.drawPath(ellipse(x, feet + 6, 100 * s / 0.75, 16 * s / 0.75), fill("#000", 0.4, blur=10))
            FN.leo_back(cv, x, feet - 820 * s, s, d)
    return draw


def case(x, floor, s, blur=0.0, **kw):
    def draw(cv):
        with Layer(cv, blur=blur):
            FN.suitcase(cv, x, floor, s, **kw)
    return draw


def fri(tp, **kw):
    return P4.fri_train(tp, **kw)


def fri_station(cm, tp, **kw):
    d = dict(board=P4.FRI_BOARD, clock=P4.stamp_clock(tp))
    d.update(kw)
    return station(cm, "morning", fri(tp), **d)


def maya(t, x=MX, feet=MF, **pose):
    return P1.maya(t, x, feet, **pose)


def stop(c, t, amp=2.0, **kw):
    d = dict(cam=cam(c, t, amp), tod=RAINDAY, rain=1.3, pal_over=P3.pal(), led="14  CENTRAL 4'")
    d.update(kw)
    return d


def umbrella_over(t, hand, tilt, v=1.0, side=1, size=1.0):
    def draw(cv):
        FN.held_by_leo(cv, hand, MS, tilt=tilt, t=t, rain=1.0, openk=1.0, side=side, size=size)
    return draw


# ================================================================= HOOK
def _empty_state(tp, t, cm, leo_blur, plat_blur, show_leo=True, maya_pose=None):
    """Part 4's last shot at Part 4 time tp, re-framed by cm; Leo in the foreground."""
    st = P4.c_empty(tp - P4E, tp)
    pose = dict(arms="down", turn=-0.45, look=-0.7, lookv=0.05, brow=0.9, tear=0.8, wet=0.85, wind=0.3)
    if maya_pose:
        pose.update(maya_pose)
    me = girl(t, 600, 1800, 0.72, blur=plat_blur, **pose)
    tick = lambda cv: ST.torn_ticket(cv, 420, 1880, 1.0, rot=16)  # noqa: E731
    st["near_extra"] = [tick, me]
    st["cam"] = cm
    if show_leo:
        st["front_extra"] = [case(-70, 2420, 1.3), leo_back(t, 150, 2440, 1.32, ticket=True, wet=0.3)]
        st["dof"] = (4 + plat_blur, plat_blur, 0, leo_blur)
    return st


def h1_empty(u, t):
    """'Seat fourteen was empty...' - Part 4's last shot: the 07:40 pulls out; she is alone."""
    tp = H_TP0 + t
    return _empty_state(tp, t, WD.Camera(540, 1000, lerp(1.06, 1.02, smooth(u / 2.2))), 14, 0, show_leo=False)


def h2_reveal(u, t):
    """'...because I was standing right behind her.' - pull back: Leo is right there."""
    tp = H_TP0 + t
    v = ease_io(clamp(u / 2.0))
    cm = WD.Camera(lerp(540, 470, v), lerp(1000, 1190, v), lerp(1.02, 0.8, v))
    rack = smooth(clamp((u - 0.9) / 0.8))
    return _empty_state(tp, t, cm, lerp(14, 0, rack), lerp(0, 3.0, rack))


# ================================================================= RECAP (Parts 1-4)
def r_umbrella(u, t):
    return mem(P1.s01_hook, 0.45, 0.0, 0.8, flash_in=0.15)(u, t)


def r_left(u, t):
    return mem(P1.s07_rain_again, 18.1, 17.8)(u, t)


def r_hers(u, t):
    return mem(P3.t_hers, P3C["hers"] + 0.25, P3C["hers"])(u, t)


def r_gave(u, t):
    return mem(P3.f_pushed, P3C["pushed"] + 0.1, P3C["pushed"])(u, t)


def r_dad(u, t):
    return mem(P4.p_keep, P4C["keep"] + 0.3, P4C["keep"])(u, t)


def r_never(u, t):
    return mem(P4.p_gone, P4C["never"] + 0.3, P4C["never"])(u, t)


def r_today(u, t):
    return mem(P3.c_ticket, P3C["friday"] + 0.3, P3C["friday"])(u, t)


def r_s14(u, t):
    return mem(P4.c_s14, P4C["s14"] + 0.3, P4C["s14"])(u, t)


# ================================================================= HIS SIDE: 06:50
def m_fifty(u, t):
    """'Six fifty this morning. Her umbrella was on the bench...' - Leo, his suitcase, her umbrella."""
    c = kf(u, [(0, (600, 1250, 1.2)), (2.6, (585, 1270, 1.3))])
    look = kf(u, [(0.2, -0.3), (1.0, -0.85)])
    pose = dict(arms="down", turn=-0.55, look=look, lookv=kf(u, [(0.2, 0.2), (1.0, 0.75)]), brow=0.5, wet=0.15)
    items = [P2.note_on_handle("hers", t), case(960, MF + 4, LS * 0.95), boy_near(t, 790, **pose)]
    return stop(c, t, 2.5, tod=DAWN, rain=0.45, dof=(2.0, 0, 9), umb_bench={}, near_extra=items,
                pal_over=P3.pal(lamp_on=0.5), led="14  CENTRAL 9'", flash=0.5 * clamp(1 - u / 0.15), seed=101)


def m_note(u, t):
    """'...with a note.' - her note, tied to the handle."""
    c = kf(u, [(0, (500, 1460, 2.6)), (1.2, (485, 1475, 2.9))])
    return stop(c, t, 1.0, tod=DAWN, rain=0.45, dof=(5.0, 0, 0), umb_bench={},
                near_extra=[P2.note_on_handle("hers", t)], pal_over=P3.pal(lamp_on=0.5), seed=102)


DONT = ["Don't get on", "that train."]


def m_dont(u, t):
    """'"Don't get on that train."' - in her handwriting, the ink run by Thursday's rain."""
    n = dict(kind="hers", x=545, y=850, w=860, h=560, rot=-4, lines=DONT, size=118, top=220, pad=80, damp=0.9,
             seed=4)
    return dict(set="note", cam=WD.Camera(540, lerp(905, 880, smooth(u / 1.8)), lerp(1.14, 1.26, smooth(u / 1.8)),
                                           k=0), light="morning", notes=[n], rain=0.45, handle=(250, 400, 520, 28),
                focus_at=(540, 860), seed=103)


def _leo_close(u, t, c0, c1, tod=DAWN, rain=0.45, x=790, **pose):
    p = dict(arms="down", turn=-0.35, look=-0.6, lookv=0.7, brow=0.55, wet=0.15)
    p.update(pose)
    c = kf(u, [(0, c0), (2.4, c1)])
    return stop(c, t, 1.2, tod=tod, rain=rain, dof=(14, 0, 24), near_extra=[boy_near(t, x, **p)],
                pal_over=P3.pal(lamp_on=0.5) if tod == DAWN else P3.pal(), rain_front=0.15 * rain, seed=104)


def m_name(u, t):
    """'I didn't even know her name.'"""
    return _leo_close(u, t, (780, LFACE + 40, 3.1), (780, LFACE + 30, 3.35))


def m_letter(u, t):
    """'Just one letter. M.' - the handle; push in on the M."""
    v = ease_io(clamp(u / 2.2))
    return dict(set="note", cam=WD.Camera(lerp(500, 392, v), lerp(760, 468, v), lerp(1.3, 2.5, v), k=0),
                light="morning", notes=[], handle=(250, 400, 520, 28), rain=0.4, focus_at=(540, 900), focus_r=480,
                seed=105)


def m_sorry(u, t):
    """'I thought she just felt sorry for me.' - he looks away."""
    return _leo_close(u, t, (800, LFACE + 50, 2.7), (795, LFACE + 40, 2.9), turn=0.25, look=0.5,
                      lookv=kf(u, [(0, 0.6), (1.2, 0.2)]), brow=0.75)


def m_anyway(u, t):
    """'So I went anyway.' - he takes her umbrella and goes; the bench is empty."""
    t0 = CUES["anyway"]
    x, step, bob = walker(t, 760, -120, t0 + 0.25, t0 + 2.6, stride=130)
    pose = dict(arms="cane", turn=-0.7, look=-0.8, lookv=0.1, brow=0.6, wet=0.2, step=step)
    items = [case(x + 235, MF + 4, LS * 0.95, handle=1.15, tilt=-28), boy_near(t, x, MF + bob, **pose)]
    c = kf(u, [(0, (560, 1255, 1.22)), (2.6, (540, 1250, 1.18))])
    return stop(c, t, 2.0, tod=DAWN, rain=0.45, dof=(2.0, 0, 9), near_extra=items, pal_over=P3.pal(lamp_on=0.5),
                led="14  CENTRAL 9'", seed=106)


# ================================================================= HIS SIDE: 07:38
DOOR_C = ST.door_x(dict(x=P4.FRI_X), 2, 0) + ST.DOOR_W / 2      # car 2's door, the one for seat 14


def s_clock(u, t):
    """'Seven thirty-eight.' - the station clock jumps to 07:38."""
    return replay(P4.c_clock, P4C["click"] - 0.45, P4C["clock"], 1.0, grade=None)(u, t)


def _at_door(u, t, X, Y, Z, z1, lx=470, s=1.0, lean=0.0, step=None, blur=0.0, front=False, face_y=None,
             tp=STATIC_TP, **pose):
    """the 07:40 standing at platform 3 with its doors open; Leo at screen x lx, his
    feet at screen y 1880 (or his face at screen y face_y, for close-ups)"""
    cm = aim(ST.D_TRAIN, X, Y, lerp(Z, z1, smooth(u / 2.2)), t=t, amp=1.2, seed=2)
    if face_y is None:
        px, py = to_plat(cm, lx, 1880)
    else:
        px, py = to_plat(cm, lx, face_y)
        py += 820 * s
    if front:
        who = leo(t, px, py, s, blur=blur, **pose)
    else:
        who = leo_back(t, px, py, s, blur=blur, lean=lean, step=step, **pose)
    return fri_station(cm, tp, near_extra=[case(px + 250 * s, py, s * 0.9), who], dof=(10, 1.5, 0, 0),
                       seed=110)


def s_open(u, t):
    """'The doors were open.' - Leo in front of the open door of car 2; her umbrella in his hand."""
    return _at_door(u, t, DOOR_C, 1000, 1.25, 1.35, lx=470, s=1.0)


def s_almost(u, t):
    """'I almost got on.' - he steps up to the door."""
    k = smooth(clamp((u - 0.3) / 1.0))
    return _at_door(u, t, DOOR_C, 980, 1.6, 1.75, lx=lerp(500, 530, k), s=lerp(1.0, 1.02, k), lean=0.4 * k)


def s_heard(u, t):
    """'Then I heard someone running.' - he turns round."""
    turn = kf(u, [(0.15, 0.0), (0.45, -0.75)])
    return _at_door(u, t, DOOR_C - 120, 900, 2.1, 2.25, lx=560, s=1.0, front=True, arms="cane", face_y=720,
                    turn=turn, look=kf(u, [(0.15, 0.0), (0.4, -0.95)]), lookv=0.0, brow_up=0.7, mouth=0.1)


def s_scarf(u, t):
    """'A yellow scarf ran right past me.' - she flashes past in front of him."""
    t0 = CUES["scarf"]
    cm = aim(ST.D_TRAIN, DOOR_C - 60, 960, 1.6, t=t, amp=1.5, seed=3)
    px, py = to_plat(cm, 600, 560)
    py += 820 * 0.95
    look = kf(u, [(0.2, -0.9), (1.2, 0.95)])
    me_x = lerp(-500, 1700, clamp((t - t0 - 0.1) / 1.15))
    mx, my = to_plat(cm, me_x, 2080)
    bob = abs(math.sin((t - t0) * math.pi * 3.2))
    her = girl(t, mx, my - 16 * bob, 1.25, rot=9, blur=9, arms="down", step=(t - t0) * 3.2, turn=0.85, look=0.9,
               lookv=0.1, brow=0.8, mouth=0.15, wet=0.85, wind=1.0)
    me = leo(t, px, py, 0.95, arms="cane", turn=lerp(-0.7, 0.6, smooth(clamp((u - 0.3) / 0.9))), look=look,
             lookv=0.05, brow_up=0.8, mouth=0.15)
    return fri_station(cm, STATIC_TP, near_extra=[case(px + 240 * 0.95, py, 0.86), me, her], dof=(10, 1.5, 0, 0),
                       seed=111)


def s_see(u, t):
    """'She didn't see me. She never does.' - a small, sad smile."""
    tn = at("She never does") - 0.05
    sm = kf(t, [(tn, 0.0), (tn + 0.5, 0.32)])
    return _at_door(u, t, DOOR_C - 140, 860, 2.6, 2.8, lx=540, s=1.0, front=True, arms="cane", face_y=780,
                    turn=0.45, look=0.85,
                    lookv=0.05, brow=lerp(0.3, 0.75, smooth(clamp((t - tn) / 0.5))), smile=sm)


def s_tore(u, t):
    """'So I tore my ticket in half.'"""
    k = clamp((t - CUES["tear"]) / 0.9)
    k = ease_in(k) if k < 0.6 else k
    items = [lambda cv: FN.ticket_tear(cv, 540, 930, 760, k, t)]
    return dict(set="insert", cam=WD.Camera(540, 960, lerp(1.0, 1.06, smooth(u / 1.6)), k=0), light="morning",
                bg=("#7d8894", "#4a525c"), bokeh_cols=("#ffe2b0", "#ffd08a", "#dfe9f5", "#c9d6e6"), rain=0.0,
                items=items, seed=112)


def s_closed(u, t):
    """'The doors closed...'"""
    return replay(P4.c_doors, P4C["shut"] - (CUES["shut"] - CUES["closed"]), P4C["doors"], 1.0, grade=None)(u, t)


def _behind(u, t, tp, cm, rack=1.0, maya_pose=None):
    return _empty_state(tp, t, cm, lerp(12, 0, rack), lerp(0, 2.5, rack), maya_pose=maya_pose)


def s_steps(u, t):
    """'...and I was three steps behind her.' - the 07:40 leaves; he is right there."""
    tp = P4C["go"] - 0.3 + u
    cm = WD.Camera(470, 1190, lerp(0.8, 0.84, smooth(u / 2.0)))
    return _behind(u, t, tp, cm, rack=0.6)


def s_before(u, t):
    """'But before I could say a word...' - over his shoulder; she's right there."""
    tp = P4C["go"] - 0.3 + (CUES["before"] - CUES["steps"]) + u
    cm = WD.Camera(lerp(380, 400, smooth(u / 2)), lerp(1500, 1480, smooth(u / 2)), lerp(1.25, 1.35, smooth(u / 2)))
    return _behind(u, t, tp, cm, rack=0.0)


def s_ran(u, t):
    """'...she ran.' - she turns and runs, away down the platform."""
    tp = P4C["go"] - 0.3 + (CUES["ran"] - CUES["steps"]) + u
    t0 = CUES["ran"] + 0.15
    k = clamp((t - t0) / 0.9)
    pose = dict(turn=lerp(-0.45, 0.85, smooth(clamp((t - t0 + 0.15) / 0.3))), look=0.9, step=(t - t0) * 3.2 if k > 0
                else None, mouth=0.15, rot=9 * smooth(k))
    cm = WD.Camera(470, 1190, 0.84)
    st = _behind(u, t, tp, cm, rack=0.6, maya_pose=None)
    x = 600 + 1400 * ease_in(k)
    me = girl(t, x, 1800, 0.72, blur=2.0 + 6 * k, arms="down", brow=0.9, tear=0.8, wet=0.85, wind=0.3 + 0.7 * k,
              **pose)
    st["near_extra"] = [st["near_extra"][0], me]
    return st


def s_year(u, t):
    """'Just like a year ago.' - Part 3's flashback: she runs off; he holds her umbrella."""
    return replay(P3.f_ran, P3C["ran"] + 0.05, P3C["ran"], 0.9, grade=PAST, flash_in=0.15)(u, t)


def s_knew(u, t):
    """'This time, I knew where she was going.' - he looks down at her umbrella... and up."""
    up = smooth(clamp((t - at("knew")) / 0.6))
    sm = kf(t, [(at("going") - 0.2, 0.0), (at("going") + 0.3, 0.4)])
    return _at_door(u, t, DOOR_C - 140, 860, 2.7, 2.95, lx=540, s=1.0, front=True, arms="cane", face_y=780,
                    tp=P4C["go"] + 30 + u, turn=0.1,
                    look=lerp(-0.3, 0.15, up), lookv=lerp(0.85, -0.15, up), brow=0.35, smile=sm)


# ================================================================= HER SIDE: the bus stop
def b_back(u, t):
    """'I went back to the only place I knew.' - she walks into the shelter in the rain."""
    t0 = CUES["back"]
    x, step, bob = walker(t, 1250, MX, t0 + 0.1, t0 + 2.4)
    pose = dict(step=step, turn=kf(t, [(t0 + 2.2, -0.45), (t0 + 2.7, -0.8)]), look=kf(t, [(t0 + 2.2, -0.4),
                                                                                           (t0 + 2.7, -0.95)]),
                lookv=0.35, arms="down", brow=0.85, tear=0.7, wet=0.85, wind=0.3)
    c = kf(u, [(0, (560, 1255, 1.22)), (2.9, (575, 1245, 1.3))])
    return stop(c, t, 3.0, rain=1.3, dof=(2.0, 0, 9), maya=maya(t, x, MF + bob, **pose), led="14  CENTRAL 2'",
                flash=0.6 * clamp(1 - u / 0.15), seed=120)


def b_first(u, t):
    """'For the first time... there was no umbrella on the bench.'"""
    c = kf(u, [(0, (470, 1500, 2.3)), (3.0, (470, 1545, 2.6))], ease_io)
    return stop(c, t, 1.5, rain=1.35, dof=(12, 0, 16), seed=121)


def _bus_x(t, t_in, t_out):
    if t < t_in + 1.1:
        return lerp(1500.0, 215.0, ease_out(clamp((t - t_in) / 1.1)))
    if t < t_out:
        return 215.0
    return lerp(215.0, -2100.0, ease_in(clamp((t - t_out) / 1.3)))


def _bus_shot(u, t, **pose):
    t_in, t_out = CUES["bus"] - 0.3, at("didn't get on") + 0.45
    bx = _bus_x(t, t_in, t_out)
    door = smooth(clamp((t - t_in - 1.15) / 0.4)) * (1 - smooth(clamp((t - t_out + 0.45) / 0.35)))
    p = dict(arms="chest", turn=-0.35, look=-0.55, lookv=0.3, brow=0.9, tear=0.7, wet=1.0, wind=0.3)
    p.update(pose)
    c = kf(t, [(CUES["bus"], (520, 1190, 1.6)), (CUES["stood"], (500, 1185, 1.72))])
    return stop(c, t, 2.0, rain=1.4, dof=(3.0, 0, 0), bus=dict(x=bx, door=door) if -2100 < bx < 1500 else None,
                maya=maya(t, 650, **p), rain_front=0.3, led="14  CENTRAL 0'", seed=122)


def b_bus(u, t):
    """'Bus fourteen came.'"""
    return _bus_shot(u, t)


def b_didnt(u, t):
    """'I didn't get on.' - the doors close, the bus pulls away... she is still there."""
    look = kf(t, [(CUES["didnt"] + 0.3, -0.55), (CUES["didnt"] + 0.9, -0.1)])
    return _bus_shot(u, t, look=look, lookv=kf(t, [(CUES["didnt"] + 0.3, 0.3), (CUES["didnt"] + 0.9, 0.75)]))


def b_stood(u, t):
    """'I just stood there in the rain...' - soaked, arms round herself, like him a year ago."""
    c = kf(u, [(0, (MX, FACE + 260, 2.0)), (2.6, (MX, FACE + 200, 2.4))])
    pose = dict(arms="chest", turn=-0.1, look=-0.1, lookv=0.75, brow=0.9, tear=1.0, wet=1.0, wind=0.4, mouth=0.05)
    return stop(c, t, 1.5, rain=1.5, dof=(10, 0, 22), shelter=False, maya=maya(t, **pose), rain_front=0.55,
                seed=123)


def b_like(u, t):
    """'...like he did, a year ago.' - Part 3: him, soaked, at this stop."""
    return replay(P3.f_soaked, P3C["soaked"] + 0.1, P3C["soaked"], 1.0, grade=PAST, flash_in=0.15)(u, t)


def _her_close(u, t, c0, c1, held=True, hv=1.0, **pose):
    """Maya close; Leo's umbrella over her from off-frame right (hv 0..1 = how far it has come in)"""
    p = dict(arms="chest", turn=0.0, look=-0.1, lookv=0.2, brow=0.6, tear=0.9, wet=1.0, wind=0.3)
    p.update(pose)
    c = kf(u, [(0, c0), (2.4, c1)])
    items = []
    if held and hv > 0:
        hand = (lerp(1180, 800, ease_out(hv)), lerp(1250, 1305, ease_out(hv)))
        items.append(umbrella_over(t, hand, lerp(-35, -14, hv)))
    return stop(c, t, 1.2, rain=1.4, dof=(16, 0, 30), shelter=False, maya=maya(t, **p), near_extra=items,
                rain_front=lerp(0.55, 0.1, hv if held else 0.0), seed=124)


def b_stopped(u, t):
    """'And then the rain stopped falling on me.' - an umbrella comes over her."""
    th = CUES["held"]
    hv = clamp((t - th) / 0.5)
    up = smooth(clamp((t - th - 0.45) / 0.5))
    return _her_close(u, t, (MX, FACE + 40, 3.2), (MX, FACE + 25, 3.45), hv=hv, lookv=lerp(0.75, -0.8, up),
                      look=lerp(-0.1, 0.15, up), brow=lerp(0.9, 0.25, up), brow_up=0.8 * up, mouth=0.12 * up,
                      shiver=1 - up)


def b_yours(u, t):
    """'I think this is yours.' - his voice, behind her.  She turns."""
    tt = at("yours") + 0.1
    turn = smooth(clamp((t - tt) / 0.6))
    return _her_close(u, t, (MX, FACE + 25, 3.6), (MX + 10, FACE + 20, 3.9), lookv=lerp(-0.6, 0.0, turn),
                      look=lerp(0.1, 0.95, turn), turn=0.55 * turn, brow_up=0.9, mouth=0.2, tear=1.0, blush=0.4)


def b_you(u, t):
    """'It's you.' - over her shoulder: Leo, holding her umbrella over both of them."""
    c = kf(u, [(0, (600, 1250, 1.62)), (2.0, (610, 1245, 1.75))])
    look_down = dict(arms="umbrella", tilt=-27, urain=1.0, open=1.0, usize=1.32, turn=-0.25, look=-0.7,
                     lookv=0.25, brow=0.45, smile=kf(u, [(0.3, 0.05), (0.9, 0.3)]), wet=0.55, blush=0.3)
    her = dict(arms="down", wet=1.0, wind=0.4)
    return stop(c, t, 1.5, rain=1.4, dof=(3.5, 0, 12), shelter=False,
                near_extra=[boy_near(t, 730, **look_down), maya_back_near(t, 515, MF + 70, MS * 1.18, blur=2.5, **her)],
                seed=125)


def b_hi(u, t):
    """'Hi. I'm Leo.'"""
    sm = kf(t, [(CUES["hi"] + 0.1, 0.25), (at("Leo") + 0.1, 0.6)])
    pose = dict(arms="umbrella", tilt=-14, urain=1.0, open=1.0, usize=1.12, turn=-0.15, look=-0.45, lookv=0.2,
                brow=0.3, smile=sm, wet=0.55, blush=0.35)
    c = kf(u, [(0, (730, LFACE + 60, 3.0)), (1.6, (730, LFACE + 50, 3.25))])
    return stop(c, t, 1.2, rain=1.4, dof=(16, 0, 30), shelter=False, near_extra=[boy_near(t, 730, **pose)],
                rain_front=0.1, seed=126)


def b_maya(u, t):
    """'I'm Maya.' - laughing and crying at once."""
    sm = kf(u, [(0.1, 0.2), (0.7, 0.65)])
    return _her_close(u, t, (MX + 10, FACE + 25, 3.5), (MX + 10, FACE + 15, 3.75), hv=1.0, turn=0.4, look=0.6,
                      lookv=-0.25, smile=sm, brow=0.4, brow_up=0.3, tear=1.0, blush=0.6, mouth=0.1)


def b_m(u, t):
    """'M...' - he finally knows what the M stands for."""
    pose = dict(arms="umbrella", tilt=-14, urain=1.0, open=1.0, usize=1.12, turn=-0.15, look=-0.5, lookv=0.25,
                brow=0.2, brow_up=0.3, smile=kf(u, [(0.1, 0.5), (0.6, 0.85)]), wet=0.55, blush=0.5)
    c = kf(u, [(0, (730, LFACE + 50, 3.3)), (1.4, (730, LFACE + 45, 3.5))])
    return stop(c, t, 1.0, rain=1.4, dof=(16, 0, 30), shelter=False, near_extra=[boy_near(t, 730, **pose)],
                rain_front=0.1, seed=127)


def b_dad(u, t):
    """(her dad, from Part 4: 'Keep it dry for me, kiddo.') - the M, dry under the umbrella."""
    v = ease_io(clamp(u / 2.6))
    return dict(set="note", cam=WD.Camera(lerp(430, 392, v), lerp(520, 468, v), lerp(2.2, 2.6, v), k=0),
                light="morning", notes=[], handle=(250, 400, 520, 28), rain=0.0, focus_at=(400, 480), focus_r=380,
                seed=128)


def _two(u, t, c, rain=1.3, tod=RAINDAY, lamp=None):
    lean = smooth(clamp((t - CUES["every"] - 0.6) / 1.2))
    leo_pose = dict(arms="umbrella", tilt=-24, urain=rain / 1.3, open=1.0, usize=1.3, turn=-0.4, look=-0.6,
                    lookv=0.3, smile=0.6, wet=0.55, blush=0.3)
    her = dict(arms="chest", turn=0.45, look=0.75, lookv=-0.2 + 0.3 * lean, smile=0.6, wet=0.95, tear=0.4,
               blush=0.5, brow=0.3)
    return stop(c, t, 1.5, tod=tod, rain=rain, dof=(2.5, 0, 10), shelter=False,
                maya=maya(t, 590 + 18 * lean, **her), near_extra=[boy_near(t, 790, **leo_pose)],
                pal_over=P3.pal(**(lamp or {})), seed=129)


def b_every(u, t):
    """'Every time it rained, someone left me an umbrella.' - two people, one umbrella."""
    c = kf(u, [(0, (680, 1230, 1.85)), (3.6, (660, 1215, 1.55))], ease_io)
    return _two(u, t, c)


def _sky(t):
    """the last rain: it thins out and the sun comes through"""
    return smooth(clamp((t - CUES["this"] - 0.3) / 3.5))


def b_this(u, t):
    """'This time... I stayed to find out who.' - crane up: the street, the rain thinning, the sun."""
    v = ease_io(clamp(u / 4.5))
    k = _sky(t)
    c = (lerp(660, 600, v), lerp(1215, 1090, v), lerp(1.55, 1.08, v))
    tod = ("rainday", "day", 0.75 * k)
    return _two(u, t, c, rain=lerp(1.3, 0.15, k), tod=tod)


def s_end(u, t):
    st = b_this(CUES["endcard"] - CUES["this"] + u, t)
    st["darken"] = lerp(1.0, 0.45, smooth(u / 0.9))
    st["blur"] = lerp(0.0, 8.0, smooth(u / 0.9))
    return st


# ================================================================= EDIT
def build():
    S = T.ToonShot
    c = CUES
    shots = [
        S(0.0, c["because"], h1_empty, "hook: seat 14 empty"),
        S(c["because"], c["recap"], h2_reveal, "hook: he was right there"),
        S(c["recap"], c["r_left"], r_umbrella, "recap: umbrella"),
        S(c["r_left"], c["r_hers"], r_left, "recap: he leaves it"),
        S(c["r_hers"], c["r_gave"], r_hers, "recap: it was hers"),
        S(c["r_gave"], c["r_dad"], r_gave, "recap: she gave it to me"),
        S(c["r_dad"], c["r_never"], r_dad, "recap: her dad"),
        S(c["r_never"], c["r_today"], r_never, "recap: never came back"),
        S(c["r_today"], c["r_s14"], r_today, "recap: the ticket"),
        S(c["r_s14"], c["fifty"], r_s14, "recap: seat 14"),
        S(c["fifty"], c["note"], m_fifty, "06:50 the bench"),
        S(c["note"], c["dont"], m_note, "with a note"),
        S(c["dont"], c["name"], m_dont, "don't get on"),
        S(c["name"], c["letter"], m_name, "her name"),
        S(c["letter"], c["sorry"], m_letter, "the M"),
        S(c["sorry"], c["anyway"], m_sorry, "sorry for me"),
        S(c["anyway"], c["clock"], m_anyway, "went anyway"),
        S(c["clock"], c["open"], s_clock, "07:38"),
        S(c["open"], c["almost"], s_open, "doors open"),
        S(c["almost"], c["heard"], s_almost, "almost got on"),
        S(c["heard"], c["scarf"], s_heard, "someone running"),
        S(c["scarf"], c["see"], s_scarf, "a yellow scarf"),
        S(c["see"], c["tore"], s_see, "she never does"),
        S(c["tore"], c["closed"], s_tore, "the ticket"),
        S(c["closed"], c["steps"], s_closed, "doors closed"),
        S(c["steps"], c["before"], s_steps, "three steps"),
        S(c["before"], c["ran"], s_before, "before I could"),
        S(c["ran"], c["year"], s_ran, "she ran"),
        S(c["year"], c["knew"], s_year, "a year ago"),
        S(c["knew"], c["back"], s_knew, "I knew"),
        S(c["back"], c["first"], b_back, "the bus stop"),
        S(c["first"], c["bus"], b_first, "no umbrella"),
        S(c["bus"], c["didnt"], b_bus, "bus 14"),
        S(c["didnt"], c["stood"], b_didnt, "didn't get on"),
        S(c["stood"], c["like"], b_stood, "in the rain"),
        S(c["like"], c["stopped"], b_like, "like he did"),
        S(c["stopped"], c["yours"], b_stopped, "the rain stopped"),
        S(c["yours"], c["you"], b_yours, "this is yours"),
        S(c["you"], c["hi"], b_you, "it's you"),
        S(c["hi"], c["maya"], b_hi, "I'm Leo"),
        S(c["maya"], c["m"], b_maya, "I'm Maya"),
        S(c["m"], c["dad"], b_m, "M"),
        S(c["dad"], c["every"], b_dad, "keep it dry"),
        S(c["every"], c["this"], b_every, "one umbrella"),
        S(c["this"], c["endcard"], b_this, "the last rain"),
        S(c["endcard"], DURATION, s_end, "end card"),
    ]
    white, yellow, red = (255, 255, 255), (255, 214, 77), (255, 92, 80)
    hook = dict(t1=c["recap"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=76, spans=[("Seat 14 was empty…", white)], cx=W2, cy=330,
                               stroke=7)),
        dict(t=c["because"] + 0.05, item=dict(font=E.F_XBOLD, size=70, spans=[("…because he was", white)],
                                              cx=W2, cy=440, stroke=7)),
        dict(t=c["because"] + 0.6, item=dict(font=E.F_XBOLD, size=84, spans=[("RIGHT THERE", yellow)], cx=W2,
                                             cy=548, stroke=7, emoji=("\U0001F62D", 78))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["recap"], anim="fade", item=dict(font=E.F_SEMI, size=40,
                                                          text="THE UMBRELLA GIRL  ·  FINAL PART",
                                                          cx=W2, cy=196, stroke=4, fill=white)),
        dict(t0=c["recap"], t1=c["fifty"], anim="fade", out=0.3,
             item=dict(font=E.F_XBOLD, size=54, text="PREVIOUSLY", cx=W2, cy=250, stroke=5, fill=white,
                       emoji=("⏪", 54))),
        dict(t0=at("Six fifty"), t1=c["note"] + 0.4, anim="stamp", out=0.3,
             item=dict(font=E.F_XBOLD, size=104, text="FRIDAY 06:50", cx=W2, cy=600, stroke=7, fill=yellow)),
        dict(t0=at("Seven thirty-eight"), t1=c["open"] + 0.3, anim="stamp", out=0.2,
             item=dict(font=E.F_XBOLD, size=104, text="07:38", cx=W2, cy=600, stroke=7, fill=red)),
        dict(t0=c["you"] + 0.15, t1=c["hi"] + 0.5, anim="pop", out=0.2,
             item=dict(font=E.F_XBOLD, size=66, text="She finally SAW him", cx=W2, cy=420, stroke=6, fill=yellow,
                       emoji=("\U0001F97A", 62))),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.25, item=dict(font=E.F_SEMI, size=52, text="The Umbrella Girl", cx=W2, cy=640, stroke=5,
                                    fill=white)),
        dict(t=t0 + 0.75, item=dict(font=E.F_XBOLD, size=150, text="THE END", cx=W2, cy=840, stroke=9, fill=yellow,
                                    emoji=("☂", 130))),
        dict(t=t0 + 1.5, item=dict(font=E.F_XBOLD, size=56, text="Watched all 5?", cx=W2, cy=1040, stroke=5,
                                   fill=white, emoji=("\U0001F49B", 52))),
        dict(t=t0 + 1.65, item=dict(font=E.F_XBOLD, size=56, text="Comment", cx=W2, cy=1112, stroke=5,
                                    fill=white, emoji=("☂", 52))),
    ])
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays)
