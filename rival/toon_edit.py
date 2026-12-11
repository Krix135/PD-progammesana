"""The Rival: a one-off 2D animated short in the style of The Umbrella Girl,
The Paper Planes, The First Date, The Lost Ring, The Snow Heart, The Last Bus
and The Night Shift Notes.

Every frame is drawn in code (tools/toon_rival.py, on top of the renderer and
the faces and hands of the earlier films): no photos, no AI images.  Every
cut is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Iris Bell)
  HOOK      a fighting-game VS screen: her on red, him on blue, lightning down
            the seam, both RANK #1.  "He was my biggest enemy... for four years."
  THE WAR   Leo Hart: number one or number two, depending on the week.  First
            test: she gets 98, he gets 99, turns around and smiles.  War.
            Every test, quiz and science fair; a scoreboard that never settles;
            "Lucky." notes back and forth.
  LIBRARY   every night she studies until it closes; every night he sits at
            her table.  Twenty empty tables.  "This one has the best light."
  FINAL     senior year, the final exam, the winner gives the speech.
            99 to 98: she wins by one point.
  THE NOTE  graduation: he passes her a note.  "I only studied so hard so I'd
            have a reason to sit next to you in the library every night."
  AFTER     four years he wasn't fighting her.  She changes her speech: "To
            Leo Hart. My rival. Same table tomorrow?"  He said yes.  Now they
            sit at that table side by side; he swears it was for the light.
            That lamp was broken for four years.

Hidden clues, for rewatchers
  * their lamp has an OUT OF ORDER tag in every library shot: "the best
    light" was never about the light
  * his "Lucky. ;)" notes have a little lamp doodle on them, and so does the
    note he passes her at graduation
  * the final exam: he rubs out his last answer and writes a wrong one
  * when she wins by one point, he isn't upset: he's smiling at her
  * in the classroom, his desk is always the one in front of hers
"""
import json
import math
import os
import re
import sys

import engine as E
import toon as T
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, lerp, smooth

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import toon_rival as R  # noqa: E402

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
    leo=at("Leo Hart") - CUT,
    test1=at("First test") - CUT,
    test2=at("He got") - CUT,
    turned=at("He turned") - CUT,
    war=at("That meant") - CUT,
    tests=at("Every test") - CUT,
    quiz=at("Every quiz") - CUT,
    fair=at("Every science") - CUT,
    lucky1=at("When I won") - CUT,
    lucky2=at("When he won") - CUT,
    lib=at("Every night, I") - CUT,
    sat=at("And every night") - CUT,
    empty=at("There were") - CUT,
    light=at("This one") - CUT,
    senior=at("Senior year") - CUT,
    exam=at("The final exam") - CUT,
    stakes=at("The winner") - CUT,
    results=at("Ninety-nine to") - 0.35,
    beat=at("I beat") - CUT,
    grad=at("Graduation day") - CUT,
    passed=at("He passed") - CUT,
    thought=at("I thought") - CUT,
    note=at("I only") - 0.15,
    four=at("Four years he") - CUT,
    close=at("He was just") - CUT,
    changed=at("So I changed") - CUT,
    speech=at("To Leo Hart") - CUT,
    tomorrow=at("Same table") - CUT,
    yes=at("He said yes") - CUT,
    now=at("Now we sit") - CUT,
    swears=at("He still swears") - CUT,
    lamp=at("That lamp") - CUT,
)
C["last"] = end("four years", 2) + 0.25
C["endcard"] = C["last"] + 0.35
DURATION = round(C["endcard"] + 3.7, 2)
C["duration"] = DURATION
C["impact"] = 0.22                               # the hook: they slam in
C["vs"] = 0.42                                   # VS punches in
C["snap"] = at("war") - 0.02                     # the pencil snaps
C["slam2"] = at("He got") + 0.02                 # his 99 slams down on her 98
C["glint"] = at("smiled") + 0.08                 # his smile glints
C["slap1"] = at("note", 0) - 0.05                # her "Lucky." lands on his desk
C["slap2"] = at("one back") + 0.15               # his lands on hers
C["thud"] = at("sat") + 0.25                     # his books hit the table
C["r1"] = at("Ninety-nine to")                   # IRIS BELL 99
C["r2"] = at("ninety-eight", 1)                  # LEO HART 98
C["fist"] = at("I beat") + 0.05
C["soft"] = end("one point") + 0.05              # his soft smile (a clue)
C["toss"] = at("yes") - 0.1                      # the caps fly
C["flicker"] = at("broken")
CUES = C                                         # the name the music and mix scripts look for


# ================================================================= helpers
def base(render, hud=None, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.35)
    if hud:
        st.update(render=R.render_hud, inner=render, hud=hud)
    st.update(kw)
    return st


def closeup(**kw):
    return base(R.render_closeup, **kw)


def ramp(u, a, b):
    return clamp((u - a) / max(1e-6, b - a))


def bump(u, a, b, c, d):
    return ramp(u, a, b) * (1 - ramp(u, c, d))


def cam_lerp(a, b, k):
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z)


def shake(cam, t, amt):
    return WD.Camera(cam.cx + amt * math.sin(t * 37.0), cam.cy + amt * math.sin(t * 29.0 + 1.0), cam.zoom)


def hit(t, t0, amt=14.0, d=0.35):
    """a decaying shake amount after an impact at t0"""
    if t < t0:
        return 0.0
    return amt * math.exp(-(t - t0) / d * 3.0)


def flash(t, t0, d=0.18, a=0.8):
    if t < t0 or t > t0 + d:
        return 0.0
    return a * (1 - (t - t0) / d) ** 2


def talk(t, amt=0.5, a0=None, a1=None):
    for w, a, b in WORDS:
        if a0 is not None and (a < a0 or a > a1):
            continue
        if a <= t < b:
            return 0.12 + amt * abs(math.sin((t - a) * 13.0))
        if a > t:
            break
    return 0.0


def dur(a, b):
    return C[b] - C[a]


def sync_progress(lines, first, t, after_cps=26.0):
    """how many characters of `lines` are written at time t, so the ink keeps
    pace with the voice reading them (the voiced words start at WORDS[first])"""
    toks = " ".join(lines).split()
    offs = []
    pos = 0
    for li, ln in enumerate(lines):
        for m in re.finditer(r"\S+", ln):
            offs.append((pos + m.start(), pos + m.end()))
        pos += len(ln) + 1
    total = pos
    keys = []
    for j in range(len(toks)):
        if first + j >= len(WORDS) or _n(WORDS[first + j][0]) != _n(toks[j]):
            break
        a, b = WORDS[first + j][1], WORDS[first + j][2]
        keys.append((a, offs[j][0]))
        keys.append((b, offs[j][1]))
    if not keys:
        return total
    if t <= keys[0][0]:
        return 0.0
    for (t0, c0), (t1, c1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return lerp(c0, c1, (t - t0) / max(1e-6, t1 - t0))
    tl, cl = keys[-1]
    return min(total, cl + (t - tl) * after_cps)


def idx(phrase, nth=0):
    return _find(phrase, nth)[0]


def drop(t, t0, d=0.16):
    """0 -> 1 as something slams down at t0 (ease in, from above)"""
    return ease_in(clamp((t - (t0 - d)) / d))


# ----------------------------------------------------------------- the scoreboard
def _steps():
    """(time, who) for every point scored on the board"""
    ev = [(C["slam2"] + 0.08, "leo")]
    n = 48
    t0, t1 = C["tests"] + 0.1, C["lucky1"] - 0.15
    for i in range(n):
        ev.append((t0 + (t1 - t0) * (i / (n - 1)) ** 0.9, "iris" if i % 2 == 0 else "leo"))
    ev.append((C["slap1"] + 0.05, "iris"))
    ev.append((C["slap2"] + 0.05, "leo"))
    return ev


STEPS = _steps()


def score(t):
    """IRIS, LEO and how fresh each one's last point is (for the pulse)"""
    a = b = 0
    la = lb = -9.0
    for (ts, who) in STEPS:
        if ts <= t:
            if who == "iris":
                a += 1
                la = ts
            else:
                b += 1
                lb = ts
    if t >= C["senior"]:
        a, b = 63, 63
        la = lb = -9.0
    if t >= C["r1"]:
        a, la = 64, C["r1"]
    return a, b, la, lb


def hud(label=None, y=150, sc=0.85, alpha_fn=None):
    def fn(cv, t):
        a, b, la, lb = score(t)
        pa = clamp(1 - (t - la) / 0.3) if t >= la else 0.0
        pb = clamp(1 - (t - lb) / 0.3) if t >= lb else 0.0
        al = alpha_fn(t) if alpha_fn else 1.0
        lab = label(t) if callable(label) else label
        R.scoreboard(cv, W2, y, sc, a, b, pulse_a=pa, pulse_b=pb, alpha=al, label=lab)
    return [fn]


# ----------------------------------------------------------------- people
def iris(**kw):
    d = dict(who="iris")
    d.update(kw)
    return d


def leo(**kw):
    d = dict(who="leo")
    d.update(kw)
    return d


# ================================================================= HOOK
def h_vs(u, t):
    sl = ease_out(ramp(u, -0.1, C["impact"]))
    vs = ramp(u, C["vs"] - 0.05, C["vs"] + 0.12)
    z = lerp(1.0, 1.07, ease_io(ramp(u, 0.3, C["leo"])))
    zp = 0.06 * bump(u, at("enemy") - 0.05, at("enemy") + 0.05, at("enemy") + 0.25, at("enemy") + 0.6)
    cam = WD.Camera(540, 1000, z + zp)
    cam = shake(cam, t, hit(t, C["impact"], 18) + hit(t, C["vs"], 10) + hit(t, at("enemy"), 6))
    fl = flash(t, C["impact"], 0.16, 0.55)
    return base(R.render_vs, slide=sl, vs=vs, bolt=ramp(u, -0.05, 0.15), plates=ramp(u, 0.55, 0.95),
                iris=iris(arms="cross", brow=-1.2, smile=-0.1, turn=0.25, look=0.6,
                          grit=0.7 * bump(u, at("enemy") - 0.1, at("enemy"), 2.2, 2.5)),
                leo=leo(arms="cross", smile=0.8, turn=-0.25, look=-0.6, brow=-0.4,
                        wink=1.0 * bump(u, 1.9, 2.0, 2.3, 2.4)),
                cam=cam, flash=fl)


# ================================================================= THE WAR
def s_leo(u, t):
    d = dur("leo", "test1")
    k = u / d
    n1, n2 = at("Number one"), at("number two")
    dep = at("depending")
    # the badge: #1, flips to #2, then flips back and forth on "depending on the week"
    flips = [n2 - 0.15] + [dep + 0.22 * i for i in range(6)]

    def label(tt):
        n = sum(1 for f in flips if tt >= f + 0.09)
        return "#1" if n % 2 == 0 else "#2"

    def flip(tt):
        for f in flips:
            if f <= tt < f + 0.18:
                return (tt - f) / 0.18
        return 0.0
    badge_in = ease_out(ramp(t, n1 - 0.25, n1 + 0.05))
    cam = cam_lerp((520, 860, 1.0), (500, 820, 1.12), ease_io(k))
    cam = shake(cam, t, hit(t, n1 - 0.05, 8) + hit(t, n2 - 0.05, 6))
    return base(R.render_card, col="blue",
                p=leo(arms="cross", smile=0.85, turn=-0.12, look=-0.2, brow=-0.35, x=470, y=820, s=1.75,
                      wink=bump(u, 0.45, 0.55, 0.85, 0.95)),
                badge=dict(label=label, flip=flip, x=840, y=470, s=0.85 * badge_in) if badge_in > 0.01 else None,
                cam=cam, fade_y=1300,
                hud=[lambda cv, tt: R.name_plate(cv, 540, 1560, 1.0, "LEO HART", "THE RIVAL", R.BLUE, "#0a2050",
                                                 side=1, k=ramp(tt, C["leo"] + 0.05, C["leo"] + 0.4))])


def s_test1(u, t):
    d = dur("test1", "test2")
    k = u / d
    sc_t = at("ninety-eight")
    pin = ease_out(ramp(u, 0.0, 0.4))
    item = lambda cv, tt: R.test_paper(cv, 540, lerp(1500, 980, pin), 1.1, "iris", "98", rot=lerp(12, -3, pin),
                                       score_k=ramp(tt, sc_t - 0.1, sc_t + 0.1),
                                       circle_k=ramp(tt, sc_t + 0.1, sc_t + 0.5), grade="A")
    cam = cam_lerp((540, 980, 1.0), (680, 620, 1.55), ease_io(ramp(t, sc_t - 0.9, sc_t + 0.1)))
    return closeup(items=[lambda cv, tt: R.wood_bg(cv), item], bg=("#3a2a1e", "#1a120c"), cam=cam,
                   amb=(1.0, 0.98, 0.95), key_k=0.25, key_at=(300, 300))


def s_test2(u, t):
    sc_t = at("ninety-nine", 0)
    dk = drop(t, C["slam2"] + 0.1)
    her = lambda cv, tt: R.test_paper(cv, 520, 1000, 1.1, "iris", "98", rot=-3, grade="A")
    his = lambda cv, tt: (R.test_paper(cv, 600, 940, lerp(1.6, 1.12, dk), "leo", "99", rot=lerp(-14, 4, dk),
                                       score_k=ramp(tt, sc_t - 0.1, sc_t + 0.1), circle_k=ramp(tt, sc_t, sc_t + 0.35),
                                       grade="A+", star=True, wrong=(), a=clamp(dk * 3)) if dk > 0 else None)
    cam = WD.Camera(620, 760, lerp(1.25, 1.4, ease_out(u / dur("test2", "turned"))))
    cam = shake(cam, t, hit(t, C["slam2"] + 0.1, 16))
    return closeup(items=[lambda cv, tt: R.wood_bg(cv), her, his], bg=("#3a2a1e", "#1a120c"), cam=cam,
                   amb=(1.0, 0.98, 0.95), key_k=0.25, key_at=(300, 300), hud=hud(),
                   flash=flash(t, C["slam2"] + 0.1, 0.12, 0.35))


CLASS_EMPTY = [(r, c) for r in (2, 3) for c in range(4)] + [(1, 1), (1, 2)]


def s_smile(u, t):
    d = dur("turned", "war")
    k = u / d
    tt = at("turned") + 0.32           # he swings round
    front = t >= tt
    gl = C["glint"]
    p = dict(x=560, y=820, s=1.5)
    if front:
        p.update(leo(turn=-0.15, look=-0.15, lookv=0.15, smile=lerp(0.3, 1.0, ease_out(ramp(t, gl - 0.4, gl))),
                     brow=-0.35, arms="none", wink=bump(t, gl + 0.2, gl + 0.28, gl + 0.5, gl + 0.6)))
    else:
        p.update(leo(view="back", arms="desk", peek=-0.6 * ramp(t, tt - 0.35, tt)))
    glint = lambda cv, t_: (R.star4(cv, 560 + 28, 820 + 44 * 1.5, 34 * bump(t_, gl, gl + 0.06, gl + 0.25, gl + 0.4),
                                    rot=t_ * 90) if t_ > gl else None)
    paper = lambda cv, t_: R.test_paper(cv, 250, 1720, 0.5, "iris", "98", rot=12, grade="A")
    cam = cam_lerp((560, 960, 1.0), (560, 860, 1.2), ease_io(k))
    cam = shake(cam, t, hit(t, tt, 7, 0.2))
    return base(R.render_class, view="board", fill=True, empty=CLASS_EMPTY, seed=4,
                board=[("BIOLOGY 101", 540, 380, 70), ("TEST RESULTS", 540, 500, 60)],
                free=[p], near_desk=1500, desk_items=[paper], extra=[glint], cam=cam, bg_blur=2.0 if front else 0,
                hud=hud(), flash=flash(t, tt, 0.1, 0.25))


def s_war(u, t):
    d = dur("war", "tests")
    sn = C["snap"]
    snap = ease_out(ramp(t, sn - 0.04, sn + 0.06))
    rage = ease_out(ramp(u, 0.0, 0.4))
    cam = WD.Camera(540, 860, lerp(1.0, 1.1, ease_out(u / d)))
    cam = shake(cam, t, 4 * rage + hit(t, sn, 22))
    return base(R.render_card, col="rage", rage=rage, spin=14,
                p=iris(arms="snap", snap=snap, brow=-1.7, smile=-0.45, grit=1.0, x=540, y=740, s=1.95, look=0.0),
                cam=cam, fade_y=1250, flash=flash(t, sn, 0.14, 0.6))


def _tests_item(t0, t1, n=9):
    """papers slamming down one after another, hers and his"""
    times = [t0 + (t1 - t0) * i / n for i in range(n)]

    def fn(cv, t):
        for i, ts in enumerate(times):
            if t < ts - 0.12:
                break
            dk = drop(t, ts, 0.12)
            who = "iris" if i % 2 == 0 else "leo"
            sc_ = str(95 + int(R.hash01(i, 4) * 5) + (1 if who == "leo" and i % 4 == 1 else 0))
            x = 540 + (R.hash01(i, 7) - 0.5) * 220
            y = 980 + (R.hash01(i, 8) - 0.5) * 260
            R.test_paper(cv, x, y, lerp(1.5, 1.0, dk), who, sc_, subject=f"BIOLOGY - TEST {i + 2}",
                         rot=(R.hash01(i, 9) - 0.5) * 30, score_k=1.0, circle_k=1.0, wrong=(i % 6,),
                         a=clamp(dk * 3))
    return fn


def s_tests(u, t):
    d = dur("tests", "quiz")
    cam = WD.Camera(540, 960, lerp(1.0, 1.08, u / d))
    cam = shake(cam, t, 5)
    return closeup(items=[lambda cv, tt: R.wood_bg(cv), _tests_item(C["tests"] + 0.05, C["quiz"] + 0.1, 6)],
                   bg=("#3a2a1e", "#1a120c"), cam=cam, key_k=0.25, hud=hud("EVERY TEST"))


def s_quiz(u, t):
    d = dur("quiz", "fair")
    t1, t2 = at("quiz") - 0.25, at("quiz") + 0.05
    a = lambda cv, tt: R.test_paper(cv, 300, lerp(980, 1000, drop(tt, t1)), lerp(1.5, 0.72, drop(tt, t1)), "iris",
                                    "10/10", subject="POP QUIZ", rot=-6, wrong=(), nq=5,
                                    a=clamp(drop(tt, t1) * 3)) if tt > t1 - 0.16 else None
    b = lambda cv, tt: R.test_paper(cv, 790, lerp(980, 960, drop(tt, t2)), lerp(1.5, 0.72, drop(tt, t2)), "leo",
                                    "10/10", subject="POP QUIZ", rot=5, wrong=(), nq=5,
                                    a=clamp(drop(tt, t2) * 3)) if tt > t2 - 0.16 else None
    cam = shake(WD.Camera(540, 980, lerp(1.0, 1.06, u / d)), t, hit(t, t1, 10) + hit(t, t2, 10))
    return closeup(items=[lambda cv, tt: R.wood_bg(cv, "#a87a4a"), a, b], bg=("#3a2a1e", "#1a120c"), cam=cam,
                   key_k=0.25, hud=hud("EVERY QUIZ"))


def s_fair(u, t):
    d = dur("fair", "lucky1")
    swaps = [C["fair"] + 0.35 + 0.33 * i for i in range(4)]

    def ros(cv, tt):
        n = sum(1 for s_ in swaps if tt >= s_)
        f0 = [s_ for s_ in swaps if tt >= s_]
        k = ease_io(clamp((tt - f0[-1]) / 0.18)) if f0 else 1.0
        src = 300 if n % 2 == 1 else 790
        dst = 790 if n % 2 == 1 else 300
        if n == 0:
            src = dst = 300
        x = lerp(src, dst, k)
        y = 1090 - 160 * math.sin(math.pi * k) if n else 1090
        R.rosette(cv, x, y, 0.9, "1st", col=R.BLUE if n % 2 == 1 else R.RED, rot=10 * math.sin(tt * 8))
    items = [lambda cv, tt: R.fair_board(cv, 290, 560, 0.95, "VOLCANO 2.0", R.RED),
             lambda cv, tt: R.fair_board(cv, 800, 560, 0.95, "SOLAR CAR", R.BLUE, pic="sun"),
             lambda cv, tt: cv.drawRect(R.skia.Rect.MakeLTRB(-400, 980, 1500, 2400), R.fill("#e8e0d0")), ros]
    cam = WD.Camera(545, 900, lerp(1.0, 1.08, u / d))
    return closeup(items=items, bg=("#d8d0c0", "#a8a090"), cam=cam, key_k=0.2, hud=hud("EVERY SCIENCE FAIR"))


def s_lucky1(u, t):
    d = dur("lucky1", "lucky2")
    sl = C["slap1"]
    dk = drop(t, sl, 0.22)
    prog = sync_progress(["Lucky."], idx("Lucky"), t) if t > at("Lucky") - 0.05 else 0.0
    note = lambda cv, tt: (R.lucky_note(cv, lerp(-200, 560, dk), lerp(500, 980, dk), lerp(1.4, 0.95, dk), "iris",
                                        ["Lucky."], progress=prog, doodle="angry", rot=lerp(-30, -4, dk))
                           if tt > sl - 0.22 else None)
    paper = lambda cv, tt: R.test_paper(cv, 520, 1000, 1.05, "leo", "97", rot=6, grade="A", wrong=(2,),
                                        subject="CHEMISTRY - TEST 4")
    cam = shake(WD.Camera(560, 980, lerp(1.05, 1.18, ease_out(u / d))), t, hit(t, sl, 10))
    return closeup(items=[lambda cv, tt: R.wood_bg(cv), paper, note], bg=("#3a2a1e", "#1a120c"), cam=cam, key_k=0.25,
                   hud=hud())


def s_lucky2(u, t):
    d = dur("lucky2", "lib")
    sl = C["slap2"]
    dk = drop(t, sl, 0.22)
    prog = lerp(0, 9, ease_out(ramp(t, sl + 0.05, sl + 0.55)))
    note = lambda cv, tt: (R.lucky_note(cv, lerp(1300, 540, dk), lerp(500, 980, dk), lerp(1.4, 0.95, dk), "leo",
                                        ["Lucky. ;)"], progress=prog, doodle="lamp", rot=lerp(30, 3, dk))
                           if tt > sl - 0.22 else None)
    paper = lambda cv, tt: R.test_paper(cv, 540, 1000, 1.05, "iris", "96", rot=-5, grade="A", wrong=(1,),
                                        subject="HISTORY - TEST 6")
    cam = shake(WD.Camera(540, 980, lerp(1.05, 1.18, ease_out(u / d))), t, hit(t, sl, 10))
    return closeup(items=[lambda cv, tt: R.wood_bg(cv, "#c49868"), paper, note], bg=("#3a2a1e", "#1a120c"), cam=cam,
                   key_k=0.25, hud=hud())


# ================================================================= THE LIBRARY
def _books_iris(cv, t):
    R.lib_book(cv, 150, 1215, 1.0, h=3)
    R.lib_book(cv, 330, 1228, 1.0, open_=True)


def _books_leo(t0):
    def fn(cv, t):
        if t < t0 - 0.2:
            return
        dk = drop(t, t0, 0.2)
        R.lib_book(cv, 880, lerp(900, 1215, dk), 1.0, h=2, rot=lerp(-20, 0, dk))
    return fn


def s_lib(u, t):
    d = dur("lib", "sat")
    k = u / d
    clock = lambda tt: (7, lerp(0, 175, ease_io(clamp((tt - C["lib"]) / d))))
    cam = cam_lerp((540, 1040, 1.15), (430, 1040, 1.32), ease_io(k))
    return base(R.render_library, view="table", clock=clock, moon_x=lambda tt: lerp(470, 650, clamp((tt - C["lib"]) / d)),
                people=[iris(x=280, y=930, s=0.9, arms="write", lookv=0.6, brow=-0.5, k=1.0)],
                items=[_books_iris], cam=cam)


def s_sat(u, t):
    d = dur("sat", "empty")
    sit = ease_out(ramp(t, at("he sat") - 0.35, at("he sat") + 0.15))
    th = C["thud"]
    glare = ramp(t, th, th + 0.3)
    cam = cam_lerp((540, 1040, 1.15), (560, 1040, 1.22), ease_io(u / d))
    cam = shake(cam, t, hit(t, th, 6, 0.25))
    return base(R.render_library, view="table", clock=(10, 5),
                people=[iris(x=280, y=930, s=0.9, arms="write", lookv=lerp(0.6, 0.1, glare), look=0.7 * glare,
                             brow=-0.5 - 0.7 * glare, smile=-0.3 * glare),
                        leo(x=lerp(1350, 800, sit), y=lerp(870, 930, sit), s=0.9, arms="cross", smile=0.8, look=-0.6,
                            brow=-0.3)],
                items=[_books_iris, _books_leo(th)], cam=cam)


def s_empty(u, t):
    d = dur("empty", "light")
    k = ease_io(ramp(u, 0.05, 1.3))
    ty, s_ = 1360, 0.57
    cam = cam_lerp((540, ty - 220, 3.0), (540, 980, 1.0), k)
    return base(R.render_library, view="wide", people=[iris(dx=-250, arms="write", lookv=0.5),
                                                        leo(dx=250, arms="chin", smile=0.6, look=-0.8)], cam=cam)


def s_light(u, t):
    d = dur("light", "senior")
    cam = cam_lerp((690, 860, 1.45), (720, 880, 1.62), ease_io(u / d))
    return base(R.render_library, view="table", clock=(10, 20),
                people=[iris(x=280, y=930, s=0.9, arms="write", lookv=0.2, look=0.8, brow=-1.0, smile=-0.2),
                        leo(x=800, y=930, s=0.9, arms="cross", smile=0.85, look=-0.7, brow=-0.3, turn=-0.15,
                            mouth=talk(t, 0.45, C["light"], C["senior"]))],
                items=[_books_iris, _books_leo(-9)], cam=cam)


# ================================================================= THE FINAL
def s_senior(u, t):
    d = dur("senior", "exam")
    clock = lambda tt: (10, 41 + (tt - C["senior"]) * 0.5, (tt * 1.0) % 60)
    cam = cam_lerp((540, 980, 1.05), (540, 1060, 1.15), ease_io(u / d))
    return base(R.render_class, view="hall", banner="FINAL EXAM", clock=clock, seed=9,
                people=[iris(row=3, col=1, arms="write", brow=-1.0, lookv=0.7, look=0.2),
                        leo(row=3, col=2, arms="write", lookv=0.7, look=-0.4 * bump(u, 0.4, 0.5, 0.8, 0.9), smile=0.2)],
                cam=cam)


def _eraser(t0):
    """his pencil, the eraser end rubbing out his last answer"""
    def fn(cv, t):
        rub = math.sin((t - t0) * 26) * 40 * ramp(t, t0, t0 + 0.1) * (1 - ramp(t, t0 + 0.9, t0 + 1.0))
        px, py = 330 + rub, 1262
        rot = -58
        L = 300
        cx = px + (L / 2 + 17) * 1.4 * math.cos(math.radians(rot))
        cy = py + (L / 2 + 17) * 1.4 * math.sin(math.radians(rot))
        R.pencil(cv, cx, cy, 1.4, rot=rot, L=L)
        for i in range(6):        # eraser crumbs
            cv.drawCircle(240 + 240 * R.hash01(i, 3), 1290 + 40 * R.hash01(i, 4), 4, R.fill("#c8a0a8", 0.8))
    return fn


def s_exam(u, t):
    d = dur("exam", "stakes")
    paper = lambda cv, tt: R.test_paper(cv, 540, 900, 1.15, "leo", "", subject="FINAL EXAM", wrong=(), score_k=0,
                                        erase=True, rot=-2, nq=6)
    cam = cam_lerp((480, 1080, 1.3), (420, 1200, 1.6), ease_io(u / d))
    return closeup(items=[lambda cv, tt: R.wood_bg(cv), paper, _eraser(C["exam"] + 0.1)], bg=("#3a2a1e", "#1a120c"),
                   cam=cam, key_k=0.25, hud=hud("TIED"))


def s_stakes(u, t):
    d = dur("stakes", "results")
    cam = cam_lerp((560, 900, 1.0), (660, 700, 1.5), ease_io(u / d))
    return base(R.render_stage, view="hall", spot=lerp(0.4, 1.0, ramp(u, 0.0, 0.5)), cam=cam, amb=(0.6, 0.58, 0.68))


def s_results(u, t):
    d = dur("results", "beat")
    r1, r2 = C["r1"], C["r2"]
    ks = [ramp(t, r1 - 0.12, r1), ramp(t, r2 - 0.12, r2)] + [ramp(t, C["results"] + 0.05 * i, C["results"] + 0.05 * i + 0.1)
                                                             for i in range(4)]
    hl = ramp(t, r2 + 0.35, r2 + 0.75)
    cam = cam_lerp((540, 840, 1.08), (540, 820, 1.16), ease_io(u / d))
    cam = shake(cam, t, hit(t, r1, 14) + hit(t, r2, 10))
    return closeup(items=[lambda cv, tt: R.cork_bg(cv), lambda cv, tt: R.results_sheet(cv, 540, 960, 1.15, ks, hl=hl)],
                   bg=("#c4945a", "#8a5e30"), cam=cam, key_k=0.2,
                   hud=hud(lambda tt: "FINAL EXAM" if tt < r1 else "IRIS WINS", y=170),
                   flash=flash(t, r1, 0.15, 0.4))


def s_beat(u, t):
    sf = C["soft"]
    if t < sf:
        cam = shake(WD.Camera(540, 860, lerp(1.0, 1.08, ramp(t, C["beat"], sf))), t, hit(t, C["fist"] + 0.2, 10))
        return base(R.render_card, col="gold", spin=10,
                    p=iris(arms="fist", k=ramp(t, C["fist"], C["fist"] + 0.25), smile=1.0, mouth=0.5, brow=0.0,
                           x=540, y=780, s=1.8),
                    cam=cam, fade_y=1300, confetti=(0.6, C["fist"]), hud=hud("IRIS WINS"))
    # a beat on him: he isn't upset, he's smiling at her (a clue)
    return base(R.render_card, col="ink", spin=1.5, lines_a=0.12,
                p=leo(arms="none", smile=0.55, look=-0.55, lookv=0.1, turn=-0.2, brow=0.15, x=540, y=820, s=1.8,
                      blush=0.3),
                cam=WD.Camera(540, 860, lerp(1.1, 1.18, ramp(t, sf, C["grad"]))), fade_y=1300)


# ================================================================= GRADUATION
def s_grad(u, t):
    d = dur("grad", "passed")
    wk = ramp(t, at("I walked") - 0.2, at("stage") + 0.3)
    x = lerp(120, 560, ease_io(wk))
    walker = iris(x=x, y=640, s=0.36, pose="walk" if 0.02 < wk < 0.98 else "stand", ph=t * 1.6, gown=True,
                  cap=True, stole=True, arms="side", smile=0.6)
    cam = cam_lerp((540, 960, 1.0), (520, 840, 1.25), ease_io(u / d))
    return base(R.render_stage, view="hall", walker=walker, spot_x=x, cam=cam)


def s_pass(u, t):
    d = dur("passed", "thought")
    k = ramp(t, C["passed"] + 0.1, C["thought"] - 0.1)
    return closeup(items=[lambda cv, tt: R.pass_hands(cv, k, tt)], bg=("#2a2440", "#0c0a18"),
                   cam=WD.Camera(560, 1000, lerp(1.0, 1.1, u / d)), amb=(0.95, 0.92, 1.0), key_k=0.3)


def s_unfold(u, t):
    d = dur("thought", "note")
    uf = ramp(t, C["thought"] + 0.35, C["note"] - 0.05)
    items = [lambda cv, tt: R.wood_bg(cv, "#5a4030")]
    if uf <= 0:
        items.append(lambda cv, tt: R.B.folded_note(cv, 540, 960, 4.0, rot=-6, col="#f7f5ee", label="Iris",
                                                     ink="#1d2c52", font=R.HIS_FONT))
    else:
        items.append(lambda cv, tt: R.his_note(cv, 540, 960, 1.0, progress=0, unfold=uf))
    return closeup(items=items, bg=("#2a2030", "#0c0a10"), cam=WD.Camera(540, 960, lerp(1.0, 1.05, u / d)),
                   key_k=0.25)


def s_note(u, t):
    d = dur("note", "four")
    pr = sync_progress(R.NOTE_LINES, idx("I only"), t)
    # follow the pen down the page
    y0 = 960 - 530 + 230
    line = clamp(pr / 24.0)
    cy = lerp(y0 + 40, y0 + 440, ease_io(clamp(u / (d - 0.6))))
    return closeup(items=[lambda cv, tt: R.wood_bg(cv, "#5a4030"),
                          lambda cv, tt: R.his_note(cv, 540, 960, 1.0, progress=pr)],
                   bg=("#2a2030", "#0c0a10"), cam=WD.Camera(540, cy, lerp(1.25, 1.15, ease_io(u / d))), key_k=0.25)


# ================================================================= THE TRUTH
def s_four(u, t):
    d = dur("four", "close")
    cam = cam_lerp((540, 1040, 1.15), (740, 900, 1.6), ease_io(u / d))
    return base(R.render_library, view="table", clock=(9, 30), sepia=1.0,
                people=[iris(x=280, y=930, s=0.9, arms="read", lookv=0.7, look=0.1),
                        leo(x=800, y=930, s=0.9, arms="chin", smile=0.7, look=-0.8, lookv=0.15, blush=0.3)],
                items=[_books_iris, _books_leo(-9)], cam=cam)


def s_close(u, t):
    d = dur("close", "changed")
    scoot = ease_io(ramp(u, 0.2, 1.2))
    look = bump(u, 1.3, 1.45, 1.75, 1.9)
    return base(R.render_library, view="table", clock=(9, 45), sepia=1.0,
                people=[iris(x=280, y=930, s=0.9, arms="read", lookv=0.7 * (1 - look), look=0.8 * look),
                        leo(x=lerp(800, 640, scoot), y=930, s=0.9, arms="write",
                            smile=0.7 - 0.3 * look, look=-0.8 * (1 - look), lookv=0.7 * look, blush=0.4)],
                items=[_books_iris], cam=cam_lerp((480, 960, 1.25), (460, 960, 1.35), ease_io(u / d)))


def s_changed(u, t):
    d = dur("changed", "speech")
    strike = ramp(t, at("changed") - 0.1, C["speech"] - 0.55)
    pr = lerp(0, 12, ramp(t, C["speech"] - 0.5, C["speech"] + 0.05))
    return closeup(items=[lambda cv, tt: R.wood_bg(cv, "#5a4a3a"),
                          lambda cv, tt: R.speech_card(cv, 540, 960, 1.0, strike=strike, progress=pr)],
                   bg=("#2a2030", "#0c0a10"), cam=cam_lerp((540, 840, 1.08), (540, 900, 1.14), ease_io(u / d)),
                   key_k=0.25)


def s_speech(u, t):
    d = dur("speech", "tomorrow")
    return base(R.render_stage, view="podium",
                speaker=iris(gown=True, cap=True, stole=True, arms="podium", smile=0.45,
                             mouth=talk(t, 0.45, C["speech"], C["yes"]), look=0.2, lookv=0.1),
                cam=cam_lerp((540, 860, 1.0), (540, 760, 1.25), ease_io(u / d)))


def s_tomorrow(u, t):
    d = dur("tomorrow", "yes")
    lk = ease_out(ramp(u, 0.15, 0.55))
    cam = cam_lerp((600, 1250, 1.15), (630, 1330, 1.5), ease_io(ramp(u, 0.2, d)))
    return base(R.render_stage, view="crowd", look_at_leo=lk,
                leo=dict(row=3, col=1, smile=lerp(0.2, 0.75, lk), blush=lk, arms="neck", k=ease_out(ramp(u, 0.7, 1.2)),
                         lookv=-0.2, brow=0.2 * lk),
                cam=cam)


def s_yes(u, t):
    d = dur("yes", "now")
    tz = C["toss"]
    toss = (t - tz) if t >= tz else None
    cam = cam_lerp((630, 1330, 1.5), (600, 1050, 1.0), ease_out(ramp(t, tz - 0.1, tz + 0.5)))
    cam = shake(cam, t, hit(t, tz, 8))
    return base(R.render_stage, view="crowd", look_at_leo=1.0, toss=toss,
                leo=dict(row=3, col=1, smile=1.0, mouth=0.6, arms="cheer", k=ramp(t, tz - 0.3, tz),
                         blush=0.6, cap=toss is None),
                confetti=(1.0, tz) if t >= tz else None, cam=cam, flash=flash(t, tz, 0.15, 0.3))


# ================================================================= NOW
def s_now(u, t):
    d = dur("now", "swears")
    lean = ease_io(ramp(t, at("side by side") - 0.2, at("side by side") + 0.4))
    return base(R.render_library, view="side", clock=(8, 10),
                people=[iris(x=lerp(420, 440, lean), y=930, s=0.9, arms="write", lookv=0.6 - 0.6 * lean, look=0.7 * lean,
                             smile=0.3 + 0.5 * lean, tilt=7 * lean),
                        leo(x=670, y=930, s=0.9, arms="read", lookv=0.5 - 0.5 * lean, look=-0.6 * lean,
                            smile=0.4 + 0.5 * lean)],
                cam=cam_lerp((550, 1000, 1.2), (550, 960, 1.38), ease_io(u / d)))


def s_swears(u, t):
    d = dur("swears", "lamp")
    pk = ease_out(ramp(t, at("swears") - 0.1, at("swears") + 0.35))
    roll = ramp(t, at("light", 1) - 0.1, at("light", 1) + 0.2)
    return base(R.render_library, view="side", clock=(8, 15),
                people=[iris(x=440, y=930, s=0.9, arms="write", lookv=lerp(0.0, -0.8, roll), look=0.6,
                             smile=0.6, tilt=7 * (1 - roll)),
                        leo(x=670, y=930, s=0.9, arms="point_up", k=pk, smile=0.85, lookv=-0.5 * pk, look=-0.3,
                            brow=-0.2)],
                cam=cam_lerp((550, 900, 1.25), (550, 860, 1.35), ease_io(u / d)))


def s_lamp(u, t):
    d = C["endcard"] - C["lamp"]
    fl = C["flicker"]
    on = 0.0
    if fl - 0.05 < t < fl + 0.45:
        on = 0.8 if (int((t - fl) * 30) % 3 != 2 and R.hash01(int(t * 30), 3) > 0.35) else 0.0
    spark = bump(t, fl + 0.42, fl + 0.45, fl + 0.55, fl + 0.7)
    items = [lambda cv, tt: R.pendant(cv, 540, 660, 3.0, on=on, tag=True, t=tt, cord_top=-500, since=True),
             lambda cv, tt: R.star4(cv, 540, 680, 90 * spark, col="#fff2b0", rot=30) if spark > 0 else None]
    return closeup(items=items, bg=("#2a2236", "#0c0a14"), cam=cam_lerp((540, 860, 1.0), (560, 880, 1.18), ease_io(u / d)),
                   amb=(0.9, 0.9, 1.0), key_k=0.0, flash=0.15 * on)


def s_end(u, t):
    st = base(R.render_vs, slide=1.0, heart=ease_out(ramp(u, 0.2, 0.6)), bolt=0.0, plates=0.0,
              iris=iris(arms="cross", smile=0.8, turn=0.25, look=0.7, blush=0.4),
              leo=leo(arms="cross", smile=0.9, turn=-0.25, look=-0.7, blush=0.4),
              cam=WD.Camera(540, 1000, 1.05))
    st["darken"] = lerp(1.0, 0.45, ease_io(clamp(u / 0.8)))
    return st


# =================================================================== overlays
WHITE, YELLOW, RED, PINK, BLUE, GOLD = (255, 255, 255), (255, 214, 77), (255, 92, 80), (255, 140, 170), (140, 200, 255), \
    (255, 200, 70)


def stamp(t0, t1, text, col=YELLOW, cy=300, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    shots = [
        S_(0.0, c["leo"], h_vs, "hook: VS"),
        S_(c["leo"], c["test1"], s_leo, "Leo Hart, #1 or #2"),
        S_(c["test1"], c["test2"], s_test1, "first test: 98"),
        S_(c["test2"], c["turned"], s_test2, "his 99"),
        S_(c["turned"], c["war"], s_smile, "he turned around and smiled"),
        S_(c["war"], c["tests"], s_war, "that meant war"),
        S_(c["tests"], c["quiz"], s_tests, "every test"),
        S_(c["quiz"], c["fair"], s_quiz, "every quiz"),
        S_(c["fair"], c["lucky1"], s_fair, "every science fair"),
        S_(c["lucky1"], c["lucky2"], s_lucky1, "Lucky."),
        S_(c["lucky2"], c["lib"], s_lucky2, "Lucky. ;)"),
        S_(c["lib"], c["sat"], s_lib, "the library until it closed"),
        S_(c["sat"], c["empty"], s_sat, "he sat at my table"),
        S_(c["empty"], c["light"], s_empty, "twenty empty tables"),
        S_(c["light"], c["senior"], s_light, "the best light"),
        S_(c["senior"], c["exam"], s_senior, "senior year"),
        S_(c["exam"], c["stakes"], s_exam, "the final exam (he rubs out an answer)"),
        S_(c["stakes"], c["results"], s_stakes, "the winner gives the speech"),
        S_(c["results"], c["beat"], s_results, "99 to 98"),
        S_(c["beat"], c["grad"], s_beat, "by one point"),
        S_(c["grad"], c["passed"], s_grad, "graduation day"),
        S_(c["passed"], c["thought"], s_pass, "he passed me a note"),
        S_(c["thought"], c["note"], s_unfold, "I thought it said lucky"),
        S_(c["note"], c["four"], s_note, "the note"),
        S_(c["four"], c["close"], s_four, "he wasn't fighting me"),
        S_(c["close"], c["changed"], s_close, "trying to stay close"),
        S_(c["changed"], c["speech"], s_changed, "I changed my speech"),
        S_(c["speech"], c["tomorrow"], s_speech, "to Leo Hart, my rival"),
        S_(c["tomorrow"], c["yes"], s_tomorrow, "same table tomorrow?"),
        S_(c["yes"], c["now"], s_yes, "he said yes"),
        S_(c["now"], c["swears"], s_now, "side by side"),
        S_(c["swears"], c["lamp"], s_swears, "for the light"),
        S_(c["lamp"], c["endcard"], s_lamp, "that lamp was broken"),
        S_(c["endcard"], DURATION, s_end, "end card"),
    ]
    hook = dict(t1=c["leo"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=84, spans=[("He was my", WHITE)], cx=W2, cy=300, stroke=8)),
        dict(t=at("biggest") - 0.08, item=dict(font=E.F_XBOLD, size=118, spans=[("BIGGEST ENEMY", RED)], cx=W2,
                                               cy=430, stroke=10)),
        dict(t=at("for four") - 0.05, item=dict(font=E.F_XBOLD, size=84, spans=[("for 4 years...", WHITE)], cx=W2,
                                                cy=550, stroke=8, emoji=("😤", 70))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["leo"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE RIVAL", cx=W2,
                                                        cy=196, stroke=4, fill=WHITE)),
        stamp(c["test1"] + 0.05, at("I got") - 0.1, "FRESHMAN YEAR", col=YELLOW, cy=300, size=92),
        stamp(c["snap"], c["tests"], "WAR.", col=RED, cy=330, size=170),
        stamp(at("twenty") - 0.05, c["light"], "20 EMPTY TABLES", col=YELLOW, cy=320, size=84, emoji=("👀", 70)),
        stamp(c["senior"] + 0.05, c["exam"], "SENIOR YEAR", col=YELLOW, cy=250, size=92),
        stamp(c["stakes"] + 0.05, c["results"], "THE WINNER GIVES", col=WHITE, cy=560, size=76),
        stamp(at("graduation speech") - 0.05, c["results"], "THE SPEECH", col=YELLOW, cy=670, size=96, emoji=("🎤", 80)),
        stamp(at("one point") - 0.05, c["soft"], "BY 1 POINT", col=GOLD, cy=360, size=110, emoji=("🏆", 90)),
        stamp(c["grad"] + 0.05, at("I walked") - 0.05, "GRADUATION DAY", col=YELLOW, cy=560, size=88, emoji=("🎓", 76)),
        stamp(at("lucky", 1) - 0.05, c["note"] - 0.05, '"Lucky."?', col=PINK, cy=320, size=96, anim="fade"),
        stamp(at("yes") + 0.05, c["now"], "YES!", col=GOLD, cy=330, size=150, emoji=("💛", 110)),
        stamp(at("four years", 2) - 0.05, c["endcard"], "4 YEARS.", col=YELLOW, cy=320, size=110, emoji=("😂", 90)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=110, text="The Rival", cx=W2, cy=600, stroke=8, fill=GOLD,
                                   emoji=("🏆", 90))),
        dict(t=t0 + 1.1, item=dict(font=E.F_XBOLD, size=60, text="Tag your rival", cx=W2, cy=1540, stroke=5,
                                   fill=WHITE, emoji=("👀", 58))),
        dict(t=t0 + 1.3, item=dict(font=E.F_XBOLD, size=50, text="(you know who it is)", cx=W2, cy=1620, stroke=5,
                                   fill=WHITE)),
    ])
    mute = [(0.0, c["leo"]), (c["note"], c["four"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays, caption_mute=mute)
