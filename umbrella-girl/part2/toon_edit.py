"""Part 2 as a 2D animated short: "The Note".

Every frame is drawn in code (tools/toon_*.py): no photos, no AI images.

The edit is cued by the words of the voiceover, not by fixed seconds: every cut
is `at("some phrase")`, looked up in audio/voiceover_words.json (real word
timings) or, until a recording exists, audio/voiceover_words_provisional.json.
Record a new voiceover, drop in its word timings and the whole video re-times.

Story beats
  0  HOOK       her note "Who are you?" tied to the umbrella; his reply slides in
  1  RECAP      Part 1 in 14 s for new viewers (replayed Part 1 shots, "previously")
  2  THE NOTES  she ties a note; the next morning he has answered; a week of notes
  3  THE LAST   "You still don't remember me... do you?" (sets up Part 3)
  4  NOTHING    three rainy days: DAY 1 / DAY 2 / DAY 3
  5  TWIST      DAY 4: she runs into Cafe Lumen... the barista turns: it's him.
                He drops the mug.  End card: "Why would she remember him? PART 3"

Hidden clues, for rewatchers
  * the cafe's chalkboard sign outside (in every street shot) is written in the
    same handwriting as his notes, with the same little umbrella doodle
  * the blur that brings the umbrella back at dawn wears a cafe apron
  * during "No him." he is watching from the cafe window, in his apron
  * a small "M" is carved into the umbrella's wooden handle (pays off in Part 3)
"""
import importlib.util
import json
import math
import os
import re

import toon as T
import toon_cafe as CF
import toon_chars as C
import toon_world as WD
import engine as E
from toon_gfx import Layer, Xf, clamp, ease_in, ease_out, ease_io, ellipse, fill, hash01, lerp, rrect, smooth, stroke

HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------- Part 1 (helpers + recap shots)
_spec = importlib.util.spec_from_file_location("p1edit", os.path.join(HERE, "..", "part1", "toon_edit.py"))
P1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P1)
kf, pulse, cam, walker, lightning = P1.kf, P1.pulse, P1.cam, P1.walker, P1.lightning
MS, MX, MF, FACE = P1.MS, P1.MX, P1.MF, P1.FACE
BX, BF, BS, BFACE = P1.BX, P1.BF, P1.BS, P1.BFACE
W2 = 540


# ----------------------------------------------------------------- word cues
def _load_words():
    for name in ("voiceover_words.json", "voiceover_words_provisional.json"):
        path = os.path.join(HERE, "audio", name)
        if os.path.exists(path):
            with open(path) as f:
                return [tuple(w) for w in json.load(f)], name
    raise FileNotFoundError("part2/audio/voiceover_words*.json")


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
    """start time of a spoken phrase"""
    i, _ = _find(phrase, nth)
    return WORDS[i][1]


def end(phrase, nth=0):
    """end time of a spoken phrase"""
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
CUT = 0.10   # cut a little before the word lands
CUES = dict(
    hook_reply=at("and he wrote back") - CUT,
    recap=at("If you're new") - CUT,
    r2=at("someone left") - CUT,
    r3=at("It was a boy") - CUT,
    r4=at("Soaked") - CUT,
    r5=at("Every single time") - CUT,
    r6=at("Then my bus came") - CUT,
    r7=at("and he was gone") - CUT,
    tie=at("So I tied") - 0.15,
    who=at("Who are you") - CUT,
    morning=at("The next morning") - CUT,
    answer=at("with an answer") - CUT,
    reply=at("Someone who likes") - CUT,
    blush=at("smile at the rain") - 0.05,
    week=at("We wrote all week") - CUT,
    why=at("Why are you always") - CUT,
    one=at("I only have one") - CUT,
    last=at("Then his last note") - 0.15,
    still=at("You still don't") - CUT,
    doyou=at("do you") - 0.05,
    day1=at("After that") - CUT,
    day2=at("No umbrella") - CUT,
    day3=at("No notes") - CUT,
    nohim=at("No him") - CUT,
    day4=at("On the fourth day") - CUT,
    inside=at("and the boy behind") - CUT,
    him=at("was him") - CUT,
)
CUES["him_end"] = end("was him") + 0.7
CUES["maya"] = CUES["him_end"]
CUES["drop"] = CUES["maya"] + 0.85
CUES["crash"] = CUES["drop"] + 0.62
CUES["endcard"] = CUES["drop"] + 1.30
DURATION = round(max(60.0, CUES["endcard"] + 3.1), 2)
CUES["duration"] = DURATION

NIGHT, DAY, RAINDAY = ("night",), ("day",), ("rainday",)
STREET = dict(aframe=1)   # the cafe's A-frame chalkboard is out in every Part 2 street shot


def pal(**kw):
    d = dict(STREET)
    d.update(kw)
    return d


# ================================================================= small props
def note_on_handle(kind="hers", sway_t=0.0, handle=WD.UMB_HANDLE, scale=1.0):
    """A small folded note hanging from the umbrella on the bench (wide shots)."""
    col = CF.PAPER[kind]["col"]

    def draw(cv):
        hx, hy = handle
        sw = 3 * math.sin(sway_t * 1.7)
        with Xf(cv, hx + 18 * scale, hy + 20 * scale, rot=-8 + sw):
            cv.drawLine(0, -18 * scale, 0, 6 * scale, stroke("#b3262e", 2.2 * scale))
            cv.drawPath(rrect(-20 * scale, 4 * scale, 44 * scale, 30 * scale, 2 * scale), fill(col))
            cv.drawLine(-16 * scale, 18 * scale, 20 * scale, 18 * scale, stroke("#000", 1.2 * scale, a=0.15))
            if kind != "hers":
                for k in range(3):
                    cv.drawLine(-14 * scale, (10 + 7 * k) * scale, 16 * scale, (10 + 7 * k) * scale,
                                stroke("#9bb7dd", 1.0 * scale, a=0.7))
    return draw


def maya(t, x=MX, feet=MF, **pose):
    return P1.maya(t, x, feet, **pose)


def boy_window(t, x=330, **pose):
    """The boy, in his apron, watching from the cafe window (far layer)."""
    d = dict(who="barista", x=x, y=905, s=0.2, t=t, turn=0.35, look=0.9, lookv=0.25, amb=(1.0, 0.85, 0.7),
             key_k=0.0, wet=0.3, hands="mug", steam=0.0, clip=(-120, 790, 470, 975))
    d.update(pose)
    return d


def recap(fn, p1_from, p1_shot_t0, speed=1.0, flash_in=0.0):
    """Replay a Part 1 shot (Part 1 times) in the 'previously' look."""
    def f(u, t):
        tp = p1_from + u * speed
        st = fn(tp - p1_shot_t0, tp)
        st["grade"] = "memory"
        st["tw"] = tp
        if flash_in:
            st["flash"] = max(st.get("flash", 0.0), clamp(1 - u / flash_in) * 0.8)
        return st
    return f


def recap_circle(u, t):
    """'Every single time.' - Part 1's flashback: red circles around the hidden boy."""
    t0 = CUES["r5"]
    n = 3
    seg = (CUES["r6"] - t0) / n
    k = min(int(u / seg), n - 1)
    uu = u - k * seg
    which = [(P1.s02_wide, 3.6, 2.3), (P1.s07_rain_again, 18.05, 17.8), (P1.s10b_nobody, 28.6, 27.8)][k]
    st = P1.flashback(*which, t0 + k * seg + 0.08)(uu, t)
    st["grade"] = "memory"
    st["tw"] = which[1] + uu * 0.3
    return st


# ================================================================= SHOTS
def h1_note(u, t):
    """HOOK 'I left him three words...' - her note tied to the umbrella, lightning."""
    lines = ["Who are you?"]
    n = dict(kind="hers", x=545, y=840, w=840, h=520, rot=-4, lines=lines, size=128, top=290, pad=95,
             progress=2.0 + t * 11, damp=0.5, seed=1)
    z = kf(u, [(0, 1.0), (CUES["hook_reply"], 1.12)], ease_out)
    return dict(set="note", cam=WD.Camera(540, 940, z, k=0), light="night", notes=[n], rain=1.2,
                lightning=lightning(u, 0.05), focus_at=(540, 840), seed=1)


def h2_reply(u, t):
    """'...and he wrote back.' - his reply slides in over hers."""
    t0 = CUES["hook_reply"]
    hers = dict(kind="hers", x=545, y=840, w=840, h=520, rot=-4, lines=["Who are you?"], size=128, top=290, pad=95,
                damp=0.5, seed=1)
    his_lines = ["Someone who likes", "the way you smile", "at the rain."]
    his = dict(kind="his", x=560, y=890, w=900, h=640, rot=3, lines=his_lines, size=104, top=165, t_in=t0 + 0.08,
               slide=(950, -420), slide_rot=22, progress=max(0.0, (t - t0 - 0.45) * 14), damp=0.15, seed=2)
    z = 1.12 + 0.05 * smooth(u / 1.2)
    return dict(set="note", cam=WD.Camera(540, 940, z, k=0), light="night", notes=[hers, his], rain=1.1,
                focus_at=(540, 860), seed=2)


def s_tie(u, t):
    """'So I tied a note to the handle.' - rainy morning, she ties the note."""
    pose = dict(arms="reach", turn=-0.55, look=-0.8, lookv=0.85, smile=0.25, blush=0.2, wind=0.3)
    c = kf(u, [(0, (520, 1400, 2.0)), (3.0, (505, 1415, 2.18))])
    return dict(cam=cam(c, t, 2, seed=2), tod=RAINDAY, pal_over=pal(), rain=0.95, dof=(6.0, 0, 18),
                umb_bench={}, near_extra=[note_on_handle("hers", t)], maya=maya(t, 640, **pose), seed=21)


def s_who(u, t):
    """'"Who are you?"' - the note, written as she says it."""
    lines = ["Who are you?"]
    n = dict(kind="hers", x=545, y=840, w=840, h=520, rot=-4, lines=lines, size=128, top=290, pad=95,
             progress=written(lines, "Who are you", t), damp=0.2, seed=1)
    return dict(set="note", cam=WD.Camera(540, 940, 1.05 + 0.04 * u, k=0), light="morning", notes=[n], rain=0.9,
                focus_at=(540, 840), seed=22)


def s_morning(u, t):
    """'The next morning, the umbrella was back...' - night to morning time-lapse.
    Hidden: the blur that brings it back wears the cafe apron."""
    t0, t1 = CUES["morning"], CUES["answer"]
    back_t = at("was back") - 0.25
    dawn = smooth(clamp((t - t0) / max(back_t - t0, 0.3)))
    gone_t = t0 + 0.30 * (back_t - t0)
    ghost_t = (t0 + 0.55 * (back_t - t0), back_t)
    c = kf(u, [(0, (560, 1255, 1.22)), (t1 - t0, (575, 1245, 1.3))])
    items = []
    if t < gone_t:
        umb, items = {}, [note_on_handle("hers", t)]
    elif t >= back_t:
        umb, items = {}, [note_on_handle("his", t)]
    else:
        umb = None

    def ghost(cv):
        if ghost_t[0] <= t <= ghost_t[1]:
            v = (t - ghost_t[0]) / (ghost_t[1] - ghost_t[0])
            gx = lerp(-250, 1300, v)
            with Layer(cv, alpha=0.4 * math.sin(math.pi * v)):
                C.boy(cv, gx, FACE, MS * 1.02, dict(t=t, turn=0.8, look=1, step=v * 6, wet=0.3, apron=True))
    items.append(ghost)
    return dict(cam=cam(c, t, 1.5), tod=("night", "rainday", dawn), tw=t0 + (t - t0) * 7, rain=1.0,
                pal_over=pal(lamp_on=1 - dawn), dof=(1.5, 0, 9), umb_bench=umb, near_extra=items,
                led="14  CENTRAL 5'", seed=23)


def s_answer(u, t):
    """'...with an answer.' - she arrives and sees the note."""
    t0 = CUES["answer"]
    x, step, bob = walker(t, 980, 700, t0, t0 + 0.75, stride=150)
    seen = t > t0 + 0.65
    pose = dict(arms="down", turn=kf(t, [(t0 + 0.55, -0.4), (t0 + 0.8, -0.7)]),
                look=kf(t, [(t0 + 0.55, -0.3), (t0 + 0.8, -0.9)]), lookv=kf(t, [(t0 + 0.6, 0.2), (t0 + 0.85, 0.8)]),
                brow_up=0.9 if seen else 0.0, mouth=kf(t, [(t0 + 0.7, 0.0), (t0 + 0.9, 0.25)]),
                smile=kf(t, [(t0 + 1.0, 0.0), (t0 + 1.4, 0.55)]))
    c = kf(u, [(0, (600, 1330, 1.65)), (1.8, (585, 1345, 1.8))])
    return dict(cam=cam(c, t, 2.5, seed=1), tod=RAINDAY, pal_over=pal(), rain=0.95, dof=(4.0, 0, 12),
                umb_bench={}, near_extra=[note_on_handle("his", t)], maya=maya(t, x, MF + bob, step=step, **pose),
                led="14  CENTRAL 4'", seed=24)


HIS_REPLY = ["Someone who likes", "the way you smile", "at the rain."]


def s_reply(u, t):
    """'Someone who likes the way you smile at the rain.' - his note, written as she reads it."""
    n = dict(kind="his", x=550, y=860, w=900, h=640, rot=3, lines=HIS_REPLY, size=104, top=165,
             progress=written(HIS_REPLY, "Someone who likes the way you smile at the rain", t), damp=0.15, seed=2,
             doodle="umbrella", doodle_at=(330, 240))
    return dict(set="note", cam=WD.Camera(540, 930, 1.04 + 0.05 * u / 3, k=0), light="morning", notes=[n],
                rain=0.8, focus_at=(540, 860), seed=25)


def s_blush(u, t):
    """'...smile at the rain.' - close-up: she blushes and smiles."""
    c = kf(u, [(0, (720, FACE + 30, 4.2)), (2.2, (720, FACE + 24, 4.6))])
    pose = dict(arms="down", turn=-0.3, look=kf(u, [(0, -0.5), (0.8, -0.2)]), lookv=kf(u, [(0, 0.8), (0.9, 0.3)]),
                smile=kf(u, [(0, 0.35), (0.6, 0.9)]), blush=kf(u, [(0, 0.3), (0.7, 1.0)]), wind=0.4)
    return dict(cam=cam(c, t, 1.5, seed=3), tod=RAINDAY, pal_over=pal(), rain=0.9, dof=(16, 0, 30),
                maya=maya(t, 720, **pose), seed=26)


WEEK = [  # (kind, lines, light, day)
    ("hers", ["Do you like", "the rain?"], "night", "MON"),
    ("his", ["Only at this", "bus stop."], "morning", "TUE"),
    ("hers", ["What's your", "name?"], "night", "WED"),
    ("his", ["Guess."], "morning", "THU"),
]


def _week_times():
    t0, t1 = CUES["week"], CUES["why"]
    step = (t1 - t0) / len(WEEK)
    return [t0 + 0.05 + i * step for i in range(len(WEEK))], step


def s_week(u, t):
    """'We wrote all week.' - notes pile up, one a day (unspoken lines for rewatchers)."""
    starts, step = _week_times()
    notes = []
    light = "morning"
    for i, (kind, lines, lt, _) in enumerate(WEEK):
        if t >= starts[i] - 0.01:
            light = lt
            notes.append(dict(kind=kind, x=540 + (30 if i % 2 else -30), y=900 + 20 * (i % 2), w=820, h=540,
                              rot=(-6, 5, -3, 7)[i], lines=lines, size=112, top=210, pad=90, t_in=starts[i],
                              slide=((1000, -300), (-1000, 200), (900, 500), (-900, -400))[i], slide_rot=20,
                              slide_dur=0.28, damp=0.3, seed=10 + i, doodle="umbrella" if lines == ["Guess."] else None,
                              doodle_at=(140, 150)))
    return dict(set="note", cam=WD.Camera(540, 940, 1.02 + 0.03 * u, k=0), light=light, notes=notes, rain=0.8,
                focus_at=(540, 860), seed=27)


def s_why(u, t):
    lines = ["Why are you", "always soaked?"]
    n = dict(kind="hers", x=545, y=850, w=860, h=600, rot=-3, lines=lines, size=118, top=230, pad=90,
             progress=written(lines, "Why are you always soaked", t), damp=0.3, seed=14)
    return dict(set="note", cam=WD.Camera(540, 940, 1.04 + 0.03 * u, k=0), light="night", notes=[n], rain=1.0,
                focus_at=(540, 850), seed=28)


def s_one(u, t):
    lines = ["I only have", "one umbrella."]
    n = dict(kind="his", x=550, y=860, w=880, h=600, rot=4, lines=lines, size=112, top=200,
             progress=written(lines, "I only have one umbrella", t), damp=0.2, seed=15, doodle="umbrella",
             doodle_at=(300, 200))
    return dict(set="note", cam=WD.Camera(540, 930, 1.04 + 0.04 * u, k=0), light="morning", notes=[n], rain=0.8,
                focus_at=(540, 860), seed=29)


LAST = ["You still don't", "remember me..."]


def s_last(u, t):
    """'Then his last note said... "You still don't remember me..."' - darker; slow."""
    t0 = CUES["last"]
    n = dict(kind="his_last", x=550, y=860, w=880, h=600, rot=-2, lines=LAST, size=112, top=210,
             progress=written(LAST, "You still don't remember me", t, speed=0.9), damp=0.6, seed=16,
             t_in=t0 + 0.15, slide=(0, 1400), slide_rot=-6, slide_dur=1.0)
    z = kf(t, [(t0, 1.0), (CUES["doyou"], 1.16)], ease_io)
    return dict(set="note", cam=WD.Camera(540, 930, z, k=0), light="dim", notes=[n], rain=1.3,
                focus_at=(540, 860), focus_r=470, seed=30)


def s_doyou(u, t):
    """'...do you?"' - she looks up from the note, searching across the street."""
    c = kf(u, [(0, (MX, FACE + 30, 4.4)), (1.6, (MX + 10, FACE + 22, 4.9))])
    pose = dict(arms="down", turn=kf(u, [(0.1, -0.1), (0.7, 0.6)], ease_io), look=kf(u, [(0.1, 0.0), (0.6, 1.0)]),
                lookv=kf(u, [(0, 0.8), (0.5, 0.0)]), brow_up=0.7, brow=0.4, mouth=0.2, blink=-0.1, wind=0.5)
    return dict(cam=cam(c, t, 1.5, seed=4), rain=1.3, dof=(18, 0, 30), maya=maya(t, **pose),
                pal_over=pal(), seed=31)


def s_day1(u, t):
    """'After that, three rainy days.' - DAY 1: no umbrella on the bench."""
    pose = dict(arms="down", turn=0.7, look=1.0, lookv=0.1, brow=0.6)
    c = kf(u, [(0, (560, 1255, 1.22)), (2.4, (575, 1245, 1.3))])
    return dict(cam=cam(c, t, 2.5), tod=RAINDAY, pal_over=pal(), rain=1.35, dof=(2.0, 0, 9),
                maya=maya(t, 760, **pose), led="14  CENTRAL 3'", boy=boy_window(t, x=310), seed=32)


def s_day2(u, t):
    """'No umbrella.' - DAY 2: the empty bench in the rain, at dusk."""
    c = kf(u, [(0, (300, 1520, 2.4)), (1.4, (310, 1515, 2.55))])
    return dict(cam=cam(c, t, 1.5, seed=2), tod=("rainday", "night", 0.55), pal_over=pal(), rain=1.4,
                dof=(10.0, 0, 20), seed=33)


def s_day3(u, t):
    """'No notes.' - DAY 3: she's soaked, alone, at night."""
    c = kf(u, [(0, (MX, FACE + 30, 4.3)), (1.4, (MX + 6, FACE + 26, 4.6))])
    pose = dict(arms="down", turn=0.45, look=0.9, lookv=0.1, brow=0.9, wet=1.0, tear=0.4, wind=0.6)
    return dict(cam=cam(c, t, 1.5, seed=5), rain=1.5, dof=(18, 0, 30), maya=maya(t, **pose), pal_over=pal(),
                rain_front=0.5, seed=34)


def s_nohim(u, t):
    """'No him.' - the empty spot under the lamp.  Hidden: he's in the cafe window."""
    c = kf(u, [(0, (600, 860, 1.7)), (1.6, (640, 850, 1.85))])
    return dict(cam=cam(c, t, 1.5, k=0.6, ref=WD.D_FAR), rain=1.4, dof=(1.0, 0, 0), dof_boy=0, fg=False,
                shelter=False, boy=boy_window(t, x=375), pal_over=pal(), rain_front=0.4, seed=35)


def s_run(u, t):
    """'On the fourth day, I ran into the cafe across the street...' - DAY 4."""
    t0, t1 = CUES["day4"], CUES["inside"]
    dur = t1 - t0
    arrive = t0 + 0.68 * dur
    x, step, bob = walker(t, 1120, 560, t0 + 0.1, arrive, stride=80)
    bob *= 1.6
    door = smooth(clamp((t - arrive + 0.1) / 0.35))
    bell = 14 * math.sin((t - arrive) * 16) * math.exp(-(t - arrive) * 2.5) if t > arrive else 0.0
    turn = -0.6 if t < arrive else kf(t, [(arrive, -0.6), (arrive + 0.3, -0.85)])
    m = dict(who="maya", x=x, y=BFACE + bob * BS, s=BS, t=t, step=step, wet=0.9, turn=turn, look=-0.9, lookv=0.1,
             arms="down", wind=0.8, amb=(0.92, 0.92, 1.0), key_k=0.15, rot=-7 if step is not None else 0)
    cx = lerp(820, 600, smooth(clamp((t - t0) / (arrive - t0))))
    c = (cx, BFACE + 95, lerp(2.15, 2.55, smooth(u / dur)))
    return dict(cam=cam(c, t, 2.0, k=0.6, ref=WD.D_FAR), tod=RAINDAY, rain=1.45, dof=(1.2, 0, 0), dof_boy=0,
                fg=False, shelter=False, boy=m, pal_over=pal(door_open=door, bell=bell), rain_front=0.45, seed=36)


def s_inside(u, t):
    """'...and the boy behind the counter...' - inside: his back, at the machine."""
    c = kf(u, [(0, (560, 1010, 1.0)), (3.0, (640, 955, 1.32))], ease_io)
    b = dict(view="back", x=720, y=930, s=1.2, t=t, lean=0.1 * math.sin(t * 1.3))
    return dict(set="cafe", cam=WD.Camera(*c, k=0.6, ref=0.8), boy=b, dof=(kf(u, [(0, 3.0), (2.5, 6.0)]), 0, 3, 8),
                seed=37)


def s_him(u, t):
    """'...was him.' - he turns around.  It's him."""
    t0 = CUES["him"]
    v = ease_out(clamp(u / 0.32))
    turn = lerp(0.95, 0.05, v)
    look = lerp(0.9, 0.0, ease_out(clamp((u - 0.1) / 0.3)))
    b = dict(view="front", x=560, y=880, s=1.25, t=t, turn=turn, look=look, lookv=0.05, blink=-0.18 * v,
             brow_up=v, mouth=0.28 * v, wet=0.8, hands="mug", steam=1.0)
    c = kf(u, [(0, (560, 900, 2.55)), (1.8, (560, 890, 3.0))], ease_out)
    return dict(set="cafe", cam=WD.Camera(*c, k=0.6, ref=0.8), boy=b, dof=(9.0, 0, 8, 10),
                lightning=lightning(u, 0.12), whip=(1 - v) * 150, seed=38)


def s_maya_cafe(u, t):
    """Her face: it's really him."""
    pose = dict(body=False, turn=-0.1, look=0.1, lookv=-0.05, brow_up=0.85, brow=0.3, mouth=0.25, blink=-0.12,
                wet=1.0, tear=kf(u, [(0, 0.2), (0.7, 0.8)]), blush=0.3)
    c = (540, 1040, 2.05 + 0.12 * u)
    return dict(set="cafe", cam=WD.Camera(*c, k=0.6, ref=1.3), maya=dict(x=540, y=1000, s=1.55, t=t, **pose),
                boy=dict(view="front", x=760, y=930, s=1.2, t=t, turn=0.1, look=-0.6, wet=0.8, hands="mug"),
                dof=(14, 12, 12, 0), seed=39)


def s_drop(u, t):
    """The mug slips out of his hands (slow motion) and smashes behind the counter."""
    t0, tc = CUES["drop"], CUES["crash"]
    k = smooth(clamp((t - t0 - 0.05) / 0.25))
    x0, y0, s = 560, 880, 1.25
    mx, my = x0, y0 + 300 * s
    fall = clamp((t - t0 - 0.12) / (tc - t0 - 0.12))
    mf = None
    if t > t0 + 0.12:
        mf = dict(x=mx + 40 * fall, y=my + 700 * fall ** 2, s=s * 1.1, rot=150 * fall ** 1.3)
        mf["drops"] = [(mx + 40 * fall + (i - 3) * 14 * fall, my + 700 * fall ** 2 - 60 - i * 18 * fall, 6, 9)
                       for i in range(6)] if fall > 0.3 else []
    b = dict(view="front", x=x0, y=y0, s=s, t=t, turn=0.05, look=0.0, lookv=0.1, blink=-0.18, brow_up=1.0,
             mouth=0.35, wet=0.8, hands="mug", mug=t <= t0 + 0.12, hands_k=k, steam=0.0)

    def splash(cv):
        if t >= tc:
            v = clamp((t - tc) / 0.7)
            for i in range(16):
                a = math.pi * (0.15 + 0.7 * hash01(i, 3))
                sp = 260 + 380 * hash01(i, 4)
                px = mx + 40 + math.cos(a) * sp * v * (1 if i % 2 else -1)
                py = 1500 - math.sin(a) * sp * v + 900 * v * v
                cv.drawPath(ellipse(px, py, 7, 10), fill("#5a3222" if i % 3 else "#f4f1ea", 0.95 * (1 - v)))
    shake = 0.0
    if t >= tc:
        shake = 10 * math.exp(-(t - tc) * 7) * math.sin((t - tc) * 70)
    c = kf(u, [(0, (560, 1080, 1.35)), (1.4, (560, 1100, 1.42))])
    return dict(set="cafe", cam=WD.Camera(c[0] + shake, c[1], c[2], k=0.6, ref=0.8), boy=b, mug_fall=mf,
                splash=splash, dof=(7.0, 0, 3, 8), seed=40)


def s_end(u, t):
    st = s_drop(CUES["endcard"] - CUES["drop"], CUES["endcard"])
    st["darken"] = lerp(1.0, 0.42, smooth(u / 0.8))
    st["blur"] = lerp(0.0, 9.0, smooth(u / 0.8))
    st["splash"] = None
    return st


# ================================================================= EDIT
def build():
    S = T.ToonShot
    c = CUES
    shots = [
        S(0.0, c["hook_reply"], h1_note, "hook: her note"),
        S(c["hook_reply"], c["recap"], h2_reply, "hook: he wrote back"),
        S(c["recap"], c["r2"], recap(P1.s01_hook, 0.45, 0.0, speed=0.75, flash_in=0.15), "recap 1"),
        S(c["r2"], c["r3"], recap(P1.s02_wide, 2.55, 2.3, speed=0.75), "recap 2"),
        S(c["r3"], c["r4"], recap(P1.s13_reveal, 40.35, 39.9), "recap 3"),
        S(c["r4"], c["r5"], recap(P1.s14_soaked, 43.8, 43.6), "recap 4"),
        S(c["r5"], c["r6"], recap_circle, "recap 5"),
        S(c["r6"], c["r7"], recap(P1.s17_bus, 51.25, 50.5), "recap 6"),
        S(c["r7"], c["tie"], recap(P1.s18_gone, 53.35, 52.75), "recap 7"),
        S(c["tie"], c["who"], s_tie, "tie the note"),
        S(c["who"], c["morning"], s_who, "who are you"),
        S(c["morning"], c["answer"], s_morning, "next morning"),
        S(c["answer"], c["reply"], s_answer, "an answer"),
        S(c["reply"], c["blush"], s_reply, "his reply"),
        S(c["blush"], c["week"], s_blush, "blush"),
        S(c["week"], c["why"], s_week, "a week of notes"),
        S(c["why"], c["one"], s_why, "why soaked"),
        S(c["one"], c["last"], s_one, "one umbrella"),
        S(c["last"], c["doyou"], s_last, "last note"),
        S(c["doyou"], c["day1"], s_doyou, "do you?"),
        S(c["day1"], c["day2"], s_day1, "day 1"),
        S(c["day2"], c["day3"], s_day2, "day 2"),
        S(c["day3"], c["nohim"], s_day3, "day 3"),
        S(c["nohim"], c["day4"], s_nohim, "no him"),
        S(c["day4"], c["inside"], s_run, "day 4: the cafe"),
        S(c["inside"], c["him"], s_inside, "behind the counter"),
        S(c["him"], c["maya"], s_him, "it's him"),
        S(c["maya"], c["drop"], s_maya_cafe, "her face"),
        S(c["drop"], c["endcard"], s_drop, "the mug"),
        S(c["endcard"], DURATION, s_end, "end card"),
    ]
    white, yellow = (255, 255, 255), (255, 214, 77)
    hook = dict(t1=c["recap"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=74, spans=[("She left", white), ("him", yellow), ("a note…", white)],
                               cx=W2, cy=300, stroke=7, emoji=("\U0001F48C", 74))),
        dict(t=c["hook_reply"] + 0.05, item=dict(font=E.F_XBOLD, size=74, spans=[("…and", white), ("he wrote back", yellow)],
                                                  cx=W2, cy=400, stroke=7, emoji=("\U0001F633", 74))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["recap"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE UMBRELLA GIRL  ·  PART 2",
                                                          cx=W2, cy=196, stroke=4, fill=white)),
        dict(t0=c["recap"], t1=c["tie"], anim="fade", out=0.3,
             item=dict(font=E.F_XBOLD, size=54, text="PREVIOUSLY", cx=W2, cy=250, stroke=5, fill=white,
                       emoji=("⏪", 54))),
        dict(t0=c["tie"], t1=c["tie"] + 1.6, anim="pop", item=dict(font=E.F_XBOLD, size=54, text="NOW", cx=W2, cy=250,
                                                                   stroke=5, fill=yellow, emoji=("☔", 54))),
    ]
    starts, step = _week_times()
    for (kind, lines, lt, day), s0 in zip(WEEK, starts):
        overlays.append(dict(t0=s0, t1=s0 + step, anim="stamp", out=0.05,
                             item=dict(font=E.F_XBOLD, size=96, text=day, cx=W2, cy=300, stroke=7, fill=white)))
    for i, (a, b) in enumerate([("day1", "day2"), ("day2", "day3"), ("day3", "nohim"), ("day4", "inside")]):
        t_end = c[b] if i < 3 else c[a] + 1.6
        overlays.append(dict(t0=c[a], t1=t_end, anim="stamp", out=0.15,
                             item=dict(font=E.F_XBOLD, size=130, text=f"DAY {i + 1}", cx=W2, cy=360, stroke=8,
                                       fill=yellow if i == 3 else white)))
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.25, item=dict(font=E.F_XBOLD, size=84, text="Why would she", cx=W2, cy=640, stroke=6,
                                    fill=white)),
        dict(t=t0 + 0.40, item=dict(font=E.F_XBOLD, size=84, text="remember him?", cx=W2, cy=745, stroke=6,
                                    fill=white, emoji=("\U0001F914", 84))),
        dict(t=t0 + 1.00, item=dict(font=E.F_XBOLD, size=150, text="PART 3", cx=W2, cy=1000, stroke=8, fill=yellow,
                                    emoji=("☂", 130))),
        dict(t=t0 + 1.50, item=dict(font=E.F_SEMI, size=50, text="Follow so you don't miss it", cx=W2, cy=1160,
                                    stroke=4, fill=white)),
    ])
    mute = [(c["who"], c["morning"]), (c["reply"], c["blush"]), (c["why"], c["last"]), (c["still"], c["doyou"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays, caption_mute=mute)
