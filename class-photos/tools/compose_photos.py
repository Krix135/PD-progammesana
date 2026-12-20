"""Compose the score for "The Class Photos" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

A growing-up theme in G major: it starts on a music box (she is six) and grows
up with her, until the whole orchestra plays it for the last photo.

THE THEME (4/4)   D5 G5 B5 | A5 G5 E5 | D5 G5 B5 D6 C6 B5 | A5 B5 A5 G5 E5 D5 | G5 A5 B5 A5 G5
                  over G | C | Am D | G

  hook        a ping for every circled photo, climbing; a swell and a hit on
              "twelve years."
  age 6       the theme on the music box; a plink for the missing teeth; a
              bell and a held chord for "Eli."
  7 8 9 10    four hits that climb (G, Am, Bm, C) with a ticking pulse
  montage     a light pop groove; a stop on "Same boy."; an "ooh" for
              "photo boyfriend"
  braces      a comic pizzicato fall; warm again for "He was still there."
  sixteen     a sneaky pizzicato walk in E minor; a wink on "On purpose."
  envelope    tremolo strings climb; a hush; a hit on "Again."
  coincidence a shrugging pizzicato; a riser
  graduation  a fanfare; then a ping for every year Mr. Hale took the photo
  the flash   a hit, then everything falls away
  the reveal  the theme on the piano alone, in E minor; a music-box ping on
              each whisper (6, 10, 14, 17); the strings come in on "Please"
  since six   the big landing on "six."
  outside     the theme in full; lifts for "every picture"
  the favor   a playful pulse, a wink
  last photo  a riser into the flash: the biggest hit, the theme flying on
              the glockenspiel, a sparkle for the heart; the end card on the
              music box

usage: python3 tools/compose_photos.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "rival", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "secret-santa", "tools"))
import compose_part2 as CP2  # noqa: E402
import compose_santa as CS  # noqa: E402  (programs: choir ooh, horn, music box)
from compose_part2 import Score, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM  # noqa: E402
from compose_rival import (BASS, BRASS, CELLO, CLAP, CRASH, GLOCK, HARP, HAT, KICK, SHAKER, SNARE, SUS,  # noqa: E402
                           TOM_L, TRIANGLE, drum, gliss, line, roll, sh, timp_roll)

OOH, strum = CS.OOH, CS.strum
CP2.PROGRAMS.update({BOX: 10, OOH: 53, BRASS: 60, CELLO: 42, HARP: 46, GLOCK: 9, BASS: 33})

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def tn(name, k):
    m = CP2.nn(name) + k
    return NAMES[m % 12] + str(m // 12 - 1)


# the theme (note, beat, length), 4/4
THEME = [("D5", 0, .5), ("G5", .5, .5), ("B5", 1, 1), ("A5", 2, .5), ("G5", 2.5, .5), ("E5", 3, 1),
         ("D5", 4, .5), ("G5", 4.5, .5), ("B5", 5, .5), ("D6", 5.5, .5), ("C6", 6, 1.5), ("B5", 7.5, .5),
         ("A5", 8, .5), ("B5", 8.5, .5), ("A5", 9, .5), ("G5", 9.5, .5), ("E5", 10, 1), ("D5", 11, 1),
         ("G5", 12, .5), ("A5", 12.5, .5), ("B5", 13, .5), ("A5", 13.5, .5), ("G5", 14, 2)]
HEAD = [n for n in THEME if n[1] < 4]

G = ("G1", ["D3", "G3", "B3", "D4"])
C = ("C2", ["E3", "G3", "C4", "E4"])
AM = ("A1", ["E3", "A3", "C4", "E4"])
D = ("D2", ["F#3", "A3", "D4", "F#4"])
D7 = ("D2", ["F#3", "A3", "C4", "D4"])
EM = ("E2", ["E3", "G3", "B3", "E4"])
BM = ("B1", ["F#3", "B3", "D4", "F#4"])
B7 = ("B1", ["F#3", "A3", "D#4", "F#4"])
DSUS = ("D2", ["G3", "A3", "D4", "E4"])
# bar by bar (two chords in bar 3)
T_BARS = [(G, 0), (C, 4), (AM, 8), (D, 10), (G, 12)]
T_MIN = [(EM, 0), (C, 4), (AM, 8), (B7, 10), (EM, 12)]
PENTA = (0, 2, 4, 7, 9)
PINGS = ["G4", "A4", "B4", "D5", "E5", "G5", "A5", "B5", "D6", "E6", "G6", "A6", "B6"]


def pad(sc, chord, t, dur, strings=36, low=34, pno=0, cello=0):
    root, tones = chord
    if strings:
        sc.chord(STRINGS, tones, t, dur + 0.08, strings)
    if low:
        sc.chord(STRINGS2, [sh(root, 1), sh(root, 2)], t, dur + 0.08, low)
    if cello:
        sc.note(CELLO, sh(root, 1), t, dur, cello)
    if pno:
        sc.chord(PIANO, [root, sh(root, 1)], t, dur, pno)
        strum(sc, PIANO, tones, t + 0.02, dur, pno - 8, gap=0.03)


def harmony(sc, bars, t0, unit, t_end, **kw):
    """pads under the theme: bars = [(chord, beat)]"""
    for i, (chd, b) in enumerate(bars):
        t = t0 + b * unit
        if t >= t_end - 0.05:
            break
        e = t0 + bars[i + 1][1] * unit if i + 1 < len(bars) else t0 + 16 * unit
        pad(sc, chd, t, min(e, t_end) - t, **kw)


def broken(sc, bars, t0, unit, t_end, vel, ch=PIANO, step=1.0):
    """a broken-chord accompaniment, one note per `step` beats"""
    for i, (chd, b) in enumerate(bars):
        e = bars[i + 1][1] if i + 1 < len(bars) else 16
        root, tones = chd
        pat = [sh(root, 1), tones[1], tones[2], tones[3]]
        k, bb = 0, b
        while bb < e - 0.01:
            t = t0 + bb * unit
            if t >= t_end - 0.05:
                return
            sc.note(ch, pat[k % 4], t, unit * step * 1.6, vel + (6 if k == 0 else 0))
            k += 1
            bb += step


def ping(sc, t, nm, vel=36):
    sc.note(GLOCK, nm, t + 0.01, 0.8, vel)
    sc.note(CELESTA, sh(nm, -1), t + 0.01, 0.6, vel - 6)


def sparkle(sc, t, vel=36, lo="D6"):
    gliss(sc, t, lo=lo, n=8, step=0.03, vel=vel, scale=PENTA, root="G", ch=GLOCK)
    gliss(sc, t + 0.02, lo=sh(lo, -1), n=10, step=0.03, vel=vel - 8, scale=PENTA, root="G", ch=HARP)


def slam_hit(sc, t, chord, bell, vel):
    """one of the four print slams"""
    root, tones = chord
    sc.chord(PIANO, [root, sh(root, 1)], t, 0.8, vel)
    sc.note(TIMP, sh(root, 1) if root[-1] in "01" else root, t, 0.5, vel + 14)
    sc.chord(PIZZ, [sh(root, 1), tones[1], tones[2]], t, 0.2, vel - 14)
    sc.chord(GLOCK, [bell, sh(bell, 1)], t + 0.01, 0.8, vel - 16)
    sc.chord(BRASS, [tones[1], tones[2], tones[3]], t + 0.01, 0.22, vel - 26)
    drum(sc, KICK, t, vel + 20)
    drum(sc, TOM_L, t, vel)
    drum(sc, CLAP, t, vel - 20)


def big_hit(sc, t, chord, vel=100, crash=54, brass=True, choir=0):
    root, tones = chord
    drum(sc, KICK, t, vel + 6)
    drum(sc, TOM_L, t, vel - 10)
    if crash:
        drum(sc, CRASH, t, crash, 2.2)
    sc.note(TIMP, sh(root, 1) if root[-1] in "01" else root, t, 1.2, vel)
    sc.chord(PIANO, [sh(root, -1) if root[-1] != "0" else root, root, sh(root, 1)], t, 1.8, vel - 30)
    if brass:
        sc.chord(BRASS, [sh(root, 1), tones[1], tones[2], tones[3]], t + 0.02, 0.35, vel - 46)
    if choir:
        sc.chord(OOH, [sh(x, 1) for x in tones[1:]], t + 0.04, 1.6, choir)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: a ping for every circle, a swell, a hit on "twelve years." -------------------------------------------
    tw = at("twelve")
    six = c["six"]
    pad(sc, DSUS, 0.0, tw, strings=24, low=24)
    sc.chord(OOH, ["G4", "A4", "D5"], 0.05, tw, 20)
    sc.chord(PIANO, ["G1", "G2"], 0.0, 1.6, 36)
    for i, tc in enumerate(c["circles_hook"]):
        ping(sc, tc, PINGS[i], 28 + i)
        sc.note(PIZZ, sh(PINGS[i], -1), tc, 0.12, 24 + i)
    sc.ramp(STRINGS, 11, 0.4, tw - 0.02, 60, 116)
    sc.ramp(STRINGS2, 11, 0.4, tw - 0.02, 60, 116)
    sc.ramp(OOH, 11, 0.4, tw - 0.02, 60, 110)
    roll(sc, SUS, 1.2, tw - 0.02, 8, 48, step=0.04)
    timp_roll(sc, "D2", tw - 0.7, tw - 0.03, 18, 56, step=0.05)
    big_hit(sc, tw, G, vel=92, crash=46, choir=34)
    for ch in (STRINGS, STRINGS2):
        sc.cc(ch, 11, 92, tw - 0.01)
    pad(sc, G, tw, six - tw + 0.4, strings=40, low=38)
    sc.chord(GLOCK, ["D6", "G6", "B6"], tw + 0.02, 1.2, 34)
    sparkle(sc, tw + 0.04, 30, lo="G5")
    sc.ramp(STRINGS, 11, tw + 0.5, six + 0.3, 92, 50)
    sc.ramp(STRINGS2, 11, tw + 0.5, six + 0.3, 92, 50)
    sc.ramp(OOH, 11, tw + 0.3, six, 110, 0)

    # ---- AGE 6: the theme on the music box; teeth; "Eli." ----------------------------------------------------------
    nm = c["name"]
    t0 = six + 0.12
    u6 = (nm - 0.25 - t0) / 16.0
    line(sc, BOX, t0, THEME, u6, 38, t_end=nm - 0.1)
    line(sc, CELESTA, t0, THEME, u6, 26, t_end=nm - 0.1, octave=1)
    harmony(sc, T_BARS, t0, u6, nm, strings=26, low=24)
    for k in range(16):
        tk = t0 + k * u6
        if tk < nm - 0.1 and k % 2 == 0:
            chd = [b for b in T_BARS if b[1] <= k][-1][0]
            sc.note(PIZZ, sh(chd[0], 1), tk, 0.15, 30)
    sc.note(GLOCK, "G7", c["flash6"] + 0.01, 0.5, 26)                                                 # the flash
    sc.note(PIZZ, "D6", c["teeth"] + 0.25, 0.1, 34)                                                    # teeth
    sc.note(PIZZ, "G6", c["teeth"] + 0.37, 0.1, 30)
    sc.chord(GLOCK, ["B5", "D6", "G6"], nm + 0.02, 1.4, 38)                                            # "Eli."
    sc.chord(HARP, ["G3", "D4", "A4", "B4", "D5"], nm, 1.0, 34)
    pad(sc, ("C2", ["E3", "G3", "B3", "D4"]), nm, c["seven"] - nm + 0.1, strings=34, low=30)
    sc.chord(OOH, ["G4", "B4", "E5"], nm + 0.05, c["seven"] - nm, 22)

    # ---- 7 8 9 10: four hits that climb, a ticking pulse --------------------------------------------------------------
    gr = c["grid"]
    slams = c["slams"]
    chords = [G, AM, BM, C]
    bells = ["D6", "E6", "F#6", "G6"]
    for i, ts in enumerate(slams):
        slam_hit(sc, ts, chords[i], bells[i], 64 + 6 * i)
        e = slams[i + 1] if i + 1 < len(slams) else gr
        pad(sc, chords[i], ts, e - ts, strings=30 + 3 * i, low=30)
        # the pulse: the clock of the years
        t, j = ts + 0.18, 0
        step = 0.18 if i == 0 else 0.15
        while t < e - 0.06:
            sc.note(PIZZ, [chords[i][1][2], chords[i][1][1]][j % 2] if j % 2 else sh(chords[i][0], 2), t, 0.1,
                    28 + 3 * i)
            drum(sc, HAT, t, 22 + 3 * i, 0.08)
            t += step
            j += 1
    sc.note(PIZZ, "B5", c["circle7"], 0.1, 30)                                                         # the circle
    timp_roll(sc, "D2", gr - 0.6, gr - 0.03, 20, 50, step=0.05)
    roll(sc, SNARE, gr - 0.5, gr - 0.03, 14, 46, step=0.05)

    # ---- MONTAGE: a light pop groove; stop on "Same boy."; "ooh" for "photo boyfriend" ---------------------------------
    sb = at("Same boy.", 1)
    tw12 = c["twelve"]
    f14 = c["fourteen"]
    pb = at("photo boyfriend.")
    q = 0.5
    prog = [G, C, EM, D]

    def groove(ta, tb, k0=0, vel=1.0):
        tb_ = ta
        k = k0
        while tb_ < tb - 0.05:
            root, tones = prog[k % 4]
            e = min(tb_ + 4 * q, tb)
            t, i = tb_, 0
            while t < e - 0.03:                                                  # bass eighths
                sc.note(BASS, sh(root, 1) if i % 4 != 3 else sh(root, 2), t, q * 0.4, int(48 * vel))
                t += q / 2
                i += 1
            for o in (0, 1.5, 3):                                                # piano stabs
                tk = tb_ + o * q
                if tk < e - 0.03:
                    sc.chord(PIANO, tones[1:], tk, q * 0.4, int(34 * vel))
            sc.chord(STRINGS2, tones[1:], tb_, e - tb_ + 0.05, int(24 * vel))
            for j in range(16):                                                  # drums
                tk = tb_ + j * q / 4
                if tk >= e - 0.03:
                    break
                if j in (0, 6, 8, 11):
                    drum(sc, KICK, tk, int((52 - (6 if j in (6, 11) else 0)) * vel), 0.2)
                if j in (4, 12):
                    drum(sc, CLAP, tk, int(40 * vel), 0.2)
                if j % 2 == 0:
                    drum(sc, HAT, tk, int((22 + (5 if j % 4 == 0 else 0)) * vel), 0.1)
                drum(sc, SHAKER, tk, int((12 + (4 if j % 2 else 0)) * vel), 0.08)
            tb_ += 4 * q
            k += 1

    sc.chord(BRASS, ["D4", "G4", "B4"], gr + 0.01, 0.3, 44)
    drum(sc, CRASH, gr, 40, 1.6)
    groove(gr, sb - 0.05)
    line(sc, GLOCK, gr, THEME, q / 2, 26, t_end=sb - 0.05, octave=0)
    line(sc, PIZZ, gr, THEME, q / 2, 30, t_end=sb - 0.05, legato=0.6)
    # stop-time on "Same boy."
    sc.chord(PIANO, ["G2", "D3", "G3", "B3"], sb, 0.6, 52)
    sc.chord(GLOCK, ["G6", "B6"], sb + 0.01, 0.8, 38)
    drum(sc, KICK, sb, 70)
    drum(sc, CRASH, sb, 34, 1.2)
    sc.note(PIZZ, "G5", sb + 0.45, 0.1, 34)
    sc.note(PIZZ, "D6", sb + 0.62, 0.1, 34)
    ga = at("Always") - 0.05
    groove(ga, pb - 0.05, k0=1)
    line(sc, CELESTA, ga, THEME, q / 2, 26, t_end=pb - 0.1, first=4, octave=0)
    ping(sc, tw12, "D6", 34)
    # "photo boyfriend": an "ooh", a wink
    sc.chord(OOH, ["G4", "B4", "E5"], pb, 0.7, 40)
    sc.chord(OOH, ["A4", "C#5", "F#5"], pb + 0.35, 0.9, 42)
    sc.ramp(OOH, 11, pb + 0.6, f14, 100, 0)
    sc.chord(PIZZ, ["D5", "A5"], pb + 0.02, 0.12, 40)
    sc.note(GLOCK, "F#6", end("photo boyfriend.") + 0.02, 0.6, 34)
    sc.chord(PIANO, ["D2", "A2", "D3", "F#3"], pb, f14 - pb + 0.2, 34)
    sc.chord(STRINGS, ["F#3", "A3", "D4", "E4"], pb, f14 - pb + 0.2, 26)

    # ---- 14: braces, the worst haircut; "He was still there." --------------------------------------------------------
    br = at("braces")
    wh = at("worst haircut")
    st_ = c["still"] + 0.1
    sc.chord(PIANO, ["E2", "B2", "E3"], f14 + 0.02, 0.4, 40)
    tick_t = f14 + 0.1
    i = 0
    while tick_t < wh - 0.1:                                                     # a sheepish tiptoe
        sc.note(PIZZ, ["E4", "B4", "G4", "B4"][i % 4], tick_t, 0.1, 22)
        tick_t += 0.3
        i += 1
    sc.note(PIZZ, "E6", br + 0.1, 0.08, 28)
    sc.note(PIZZ, "B5", br + 0.2, 0.08, 24)
    for k, nm_ in enumerate(["B4", "A#4", "A4", "G#4"]):                         # the comic fall
        sc.note(PIZZ, nm_, wh + 0.1 + k * 0.22, 0.14, 40 - 2 * k)
        sc.note(PIANO, sh(nm_, -2), wh + 0.1 + k * 0.22, 0.14, 34)
    sc.note(TIMP, "E2", at("life.") + 0.05, 0.4, 44)
    pad(sc, G, st_, c["sixteen"] - st_ + 0.1, strings=34, low=30)
    line(sc, CELESTA, st_, HEAD, 0.24, 32, t_end=c["sixteen"])
    line(sc, BOX, st_, HEAD, 0.24, 30, t_end=c["sixteen"])
    sc.note(HARP, "G3", st_, 1.0, 30)

    # ---- 16: a sneaky walk; a wink on "On purpose." -------------------------------------------------------------------
    s16 = c["sixteen"]
    op = at("On purpose.")
    env = c["envelope"]
    walk = ["E3", "G3", "B3", "G3", "C3", "E3", "G3", "E3", "A2", "C3", "E3", "C3", "B2", "D#3", "F#3", "D#3"]
    t, i = s16 + 0.05, 0
    while t < op - 0.1:
        sc.note(PIZZ, walk[i % 16], t, 0.14, 34 + (6 if i % 4 == 0 else 0))
        if i % 2 == 0:
            drum(sc, HAT, t, 18, 0.08)
        t += 0.25
        i += 1
    sc.chord(STRINGS2, ["E2", "B2"], s16, op - s16, 22)
    sc.note(PIZZ, "B4", op + 0.02, 0.12, 40)                                     # the wink
    sc.note(PIZZ, "E5", op + 0.32, 0.16, 46)
    sc.note(GLOCK, "B6", op + 0.34, 0.6, 32)
    sc.chord(PIANO, ["E3", "G3", "B3"], op + 0.32, 0.5, 32)

    # ---- the envelope: tremolo climbs; a hush; "Again." --------------------------------------------------------------
    ag = c["again"]
    rn = at("he was right")
    sc.chord(TREM, ["E3", "B3", "E4"], env, rn - env, 30)
    sc.ramp(TREM, 11, env, rn - 0.1, 50, 110)
    sc.chord(STRINGS2, ["E1", "E2"], env, ag - env, 34)
    timp_roll(sc, "E2", env + 0.3, rn - 0.1, 10, 42, step=0.08)
    sc.ramp(TREM, 11, rn - 0.1, rn + 0.1, 110, 0)
    sc.note(CELESTA, "B6", rn, 1.2, 22)                                          # the hush
    sc.note(GLOCK, "B6", rn + 0.01, 1.0, 16)
    roll(sc, SUS, rn + 0.3, ag - 0.02, 6, 44, step=0.04)
    big_hit(sc, ag, C, vel=96, crash=50, choir=30)                               # "Again."
    sc.chord(STRINGS, ["E3", "G3", "C4", "E4", "G4"], ag, c["coinc"] - ag + 0.1, 40)
    sc.chord(GLOCK, ["C6", "E6", "G6"], ag + 0.02, 1.0, 34)
    for ch in (STRINGS,):
        sc.ramp(ch, 11, ag + 0.3, c["coinc"], 100, 60)

    # ---- coincidence: a shrug; a riser into graduation ----------------------------------------------------------------
    co = c["coinc"]
    gh = c["grad_hit"]
    shrug = [("A4", 0), ("C5", 0.3), ("E5", 0.6), ("D5", 1.2), ("C5", 1.5), ("A4", 1.8)]
    for nm_, o in shrug:
        sc.note(PIZZ, nm_, co + 0.1 + o, 0.14, 34)
    sc.chord(PIANO, ["A2", "E3", "A3"], co + 0.1, 1.0, 30)
    cw = at("coincidence.")
    sc.chord(STRINGS, ["F3", "A3", "C4", "E4"], cw, gh - cw, 30)                 # a quizzical Fmaj7
    sc.note(CELESTA, "B5", cw + 0.05, 0.9, 26)
    sc.ramp(STRINGS, 11, cw + 0.4, gh - 0.02, 50, 110)
    roll(sc, SNARE, gh - 0.9, gh - 0.03, 10, 56, step=0.05)
    timp_roll(sc, "D2", gh - 0.9, gh - 0.03, 18, 60, step=0.05)

    # ---- graduation: a fanfare; a ping for every year ---------------------------------------------------------------
    hl = c["hale"]
    fl = c["flash"]
    big_hit(sc, gh, G, vel=104, crash=58, choir=36)
    fan = [("D4", 0, .25), ("G4", .25, .25), ("B4", .5, .25), ("D5", .75, 1.25)]
    line(sc, BRASS, gh + 0.02, fan, 0.28, 56)
    line(sc, GLOCK, gh + 0.02, fan, 0.28, 30, octave=1)
    for ch in (STRINGS, STRINGS2):
        sc.cc(ch, 11, 90, gh - 0.01)
    pad(sc, G, gh, hl - gh, strings=40, low=38, cello=30)
    sc.chord(OOH, ["G4", "B4", "D5"], gh + 0.05, hl - gh, 26)
    sc.ramp(OOH, 11, gh + 0.4, hl, 100, 50)
    lp = at("The last class")
    line(sc, CELESTA, lp, HEAD, 0.22, 28, t_end=hl)
    ht = at("had taken")
    tb = end("every single one.") + 0.2
    pad(sc, C, hl, ht - hl, strings=32, low=30)
    pad(sc, D, ht, fl - ht + 0.3, strings=34, low=32)
    for i in range(13):                                                          # the years
        ty = ht + (tb - ht) * i / 12
        ping(sc, ty, PINGS[i], 24 + i)
    sc.ramp(STRINGS, 11, ht, fl + 0.4, 70, 104)

    # ---- the flash: a hit, then everything falls away --------------------------------------------------------------
    f18 = c["flash18"]
    ht2 = c["hale_talk"]
    roll(sc, SUS, fl, f18 - 0.02, 8, 50, step=0.04)
    drum(sc, KICK, f18, 90)
    drum(sc, CRASH, f18, 44, 1.6)
    sc.note(TIMP, "G2", f18, 0.8, 80)
    sc.chord(GLOCK, ["G6", "B6", "D7"], f18 + 0.01, 1.2, 36)
    sc.chord(PIANO, ["G1", "G2"], f18, 1.0, 50)
    for ch in (STRINGS, STRINGS2):
        sc.cc(ch, 11, 70, f18)
    sc.chord(STRINGS, ["B4", "E5"], f18 + 0.3, ht2 - f18, 26)                      # a high, hanging note
    sc.chord(STRINGS2, ["E1", "E2"], f18 + 0.3, ht2 - f18, 26)
    sc.note(CELESTA, "E6", at("aside.") + 0.1, 0.8, 24)

    # ---- the reveal: the theme on the piano alone, in E minor; a ping per whisper --------------------------------------
    pl = c["please"]
    ev = c["every"]
    jn = at("June.")
    ur = (pl - 0.1 - ht2) / 12.0
    tmin = [(n, b, d) for n, b, d in THEME if b < 12]
    tmin = [("E5" if n == "D5" and b == 0 else n, b, d) for n, b, d in tmin]
    line(sc, PIANO, ht2 + 0.05, tmin, ur, 40, t_end=pl - 0.1)
    broken(sc, [(EM, 0), (C, 4), (AM, 8), (B7, 10)], ht2 + 0.05, ur, pl - 0.1, 26, step=1.0)
    sc.chord(STRINGS2, ["E1", "E2"], ht2, pl - ht2, 22)
    for k, w in enumerate(("w6", "w10", "w14", "w17")):
        nm_ = ["G5", "B5", "D6", "G6"][k]
        sc.note(BOX, nm_, c[w] + 0.03, 1.0, 40)
        sc.note(GLOCK, sh(nm_, 1), c[w] + 0.04, 0.8, 22)
    # "Please, put me next to June."
    sc.cc(STRINGS, 11, 50, pl - 0.05)
    pad(sc, C, pl, jn - pl, strings=38, low=34, cello=30)
    sc.ramp(STRINGS, 11, pl, jn, 50, 100)
    sc.chord(PIANO, ["C3", "G3", "E4"], pl, 1.0, 34)
    line(sc, CELESTA, pl + 0.1, [("E5", 0, 1), ("D5", 1, 1), ("C5", 2, 1), ("B4", 3, 2)], 0.32, 26, t_end=jn)
    pad(sc, ("G1", ["D3", "G3", "B3", "D4"]), jn, ev - jn, strings=40, low=36, cello=30)
    sc.chord(PIANO, ["B1", "G2", "D3", "G3"], jn + 0.02, ev - jn, 36)
    sc.note(BOX, "B5", jn + 0.05, 1.2, 36)

    # ---- "Every single year. Since he was six." -------------------------------------------------------------------
    sx = end("six.", 1) + 0.02                                                   # just after "six."
    out = c["outside"]
    pad(sc, EM, ev, c["since"] - ev, strings=40, low=38, cello=34)
    sc.chord(OOH, ["G4", "B4", "E5"], ev + 0.1, c["since"] - ev, 22)
    pad(sc, DSUS, c["since"], sx - c["since"], strings=44, low=40, cello=36)
    sc.ramp(STRINGS, 11, ev, sx - 0.02, 64, 100)
    sc.ramp(STRINGS2, 11, ev, sx - 0.02, 64, 100)
    sc.ramp(OOH, 11, ev, sx - 0.02, 56, 96)
    timp_roll(sc, "D2", sx - 0.5, sx - 0.03, 12, 40, step=0.05)
    roll(sc, SUS, c["since"], sx - 0.02, 6, 34, step=0.04)
    big_hit(sc, sx, G, vel=98, crash=52, brass=False, choir=38)                 # "six."
    for ch in (STRINGS, STRINGS2):
        sc.cc(ch, 11, 92, sx - 0.01)
    pad(sc, G, sx, out - sx + 0.1, strings=44, low=40, cello=34)
    sc.chord(GLOCK, ["D6", "G6", "B6"], sx + 0.02, 1.2, 34)
    sparkle(sc, sx + 0.04, 30, lo="G5")
    line(sc, BOX, sx + 0.05, HEAD, 0.2, 34, t_end=out)

    # ---- outside: the theme in full --------------------------------------------------------------------------------
    fv = c["favor"]
    uo = (fv - 0.25 - out) / 16.0
    line(sc, CELESTA, out + 0.05, THEME, uo, 34, t_end=fv)
    line(sc, BOX, out + 0.05, THEME, uo, 26, t_end=fv)
    line(sc, STRINGS, out + 0.05, THEME, uo, 26, t_end=fv, octave=-1, legato=1.0)
    harmony(sc, T_BARS, out + 0.05, uo, fv, strings=28, low=30, cello=26)
    broken(sc, T_BARS, out + 0.05, uo, fv, 28, step=0.5)
    sc.chord(HARP, ["G2", "D3", "B3", "G4"], out - 0.1, 1.4, 22)
    ep = at("every picture.")
    sc.chord(GLOCK, ["G6", "B6"], ep + 0.02, 1.0, 30)                            # "every picture."
    sparkle(sc, end("every picture.") - 0.1, 26, lo="D6")

    # ---- the favor: a playful pulse, a wink -------------------------------------------------------------------------
    two = c["two"]
    ft = at("favor too.")
    t, i = fv + 0.05, 0
    fav = [G, EM, C, D]
    while t < two - 0.05:
        root, tones = fav[int((t - fv) / 1.0) % 4]
        sc.note(PIZZ, [sh(root, 1), tones[2], tones[3], tones[2]][i % 4], t, 0.12, 32)
        if i % 2 == 0:
            drum(sc, SHAKER, t, 16, 0.08)
        t += 0.25
        i += 1
    for k_, chd in enumerate(fav):
        tc_ = fv + k_ * 1.0
        if tc_ < two:
            pad(sc, chd, tc_, min(1.0, two - tc_), strings=28, low=26)
    sc.note(PIZZ, "D5", ft + 0.05, 0.12, 40)                                     # the wink
    sc.note(PIZZ, "G5", ft + 0.3, 0.16, 46)
    sc.note(GLOCK, "D7", ft + 0.32, 0.6, 30)

    # ---- the last photo: a riser, the biggest hit, the theme flying ---------------------------------------------------
    ff = max(c["flash_final"], end("two of us.") + 0.04)          # the hit lands just after "us."
    ec = c["endcard"]
    pad(sc, DSUS, two, ff - two, strings=34, low=32, cello=28)
    sc.ramp(STRINGS, 11, two, ff - 0.02, 56, 96)
    sc.ramp(STRINGS2, 11, two, ff - 0.02, 56, 96)
    roll(sc, SUS, two + 0.1, ff - 0.02, 6, 40, step=0.035)
    timp_roll(sc, "D2", ff - 0.5, ff - 0.03, 14, 46, step=0.045)
    big_hit(sc, ff, G, vel=104, crash=62, choir=40)
    gliss(sc, ff + 0.02, lo="D4", n=14, step=0.03, vel=34, scale=PENTA, root="G", ch=HARP)
    for ch in (STRINGS, STRINGS2):
        sc.cc(ch, 11, 88, ff - 0.01)
    sc.chord(STRINGS, ["D4", "G4", "B4", "D5"], ff, ec - ff + 0.2, 34)
    sc.chord(STRINGS2, ["G1", "G2", "D3"], ff, ec - ff + 0.2, 40)
    sc.chord(OOH, ["G4", "B4", "D5"], ff + 0.05, ec - ff, 24)
    sc.chord(GLOCK, ["G6", "B6", "D7", "G7"], ff + 0.03, 1.6, 40)
    sparkle(sc, ff + 0.06, 34, lo="G6")
    uf = (c["pin"] + 0.1 - ff) / 4.0
    line(sc, GLOCK, ff + 0.08, THEME, 0.21, 28, t_end=at("who asked.") - 0.05, first=4, octave=1)
    line(sc, CELESTA, ff + 0.08, THEME, 0.21, 24, t_end=at("who asked.") - 0.05, first=4, octave=1)
    ping(sc, c["pin"], "G6", 36)                                                 # the pin
    sparkle(sc, c["heart"], 24, lo="D6")                                         # the heart
    wa = end("asked.", 1) + 0.04
    sc.chord(PIANO, ["G1", "G2", "D3", "B3"], wa, 1.6, 44)                        # after "who asked."
    sc.chord(HARP, ["G3", "D4", "G4", "B4", "D5"], wa + 0.02, 1.4, 32)
    sc.ramp(OOH, 11, ff + 0.5, ec, 100, 40)

    # ---- end card: the theme on the music box ----------------------------------------------------------------------
    pedal(sc, ec, dur)
    ue = (dur - ec - 1.4) / 12.0
    line(sc, BOX, ec + 0.1, THEME, ue, 44, last=12)
    line(sc, CELESTA, ec + 0.1, THEME, ue, 26, last=12, octave=1)
    harmony(sc, T_BARS[:4], ec + 0.1, ue, ec + 0.1 + 12 * ue, strings=30, low=30)
    sc.chord(BOX, ["G5", "D6"], ec + 0.1 + 12 * ue, 1.4, 40)
    sc.chord(GLOCK, ["G6", "B6", "D7"], ec + 0.1 + 12 * ue, 1.4, 26)
    pad(sc, G, ec + 0.1 + 12 * ue, dur - (ec + 0.1 + 12 * ue), strings=30, low=30)
    sc.ramp(STRINGS, 11, dur - 2.2, dur, 90, 16)
    sc.ramp(STRINGS2, 11, dur - 2.2, dur, 90, 16)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (twelve {tw:.2f}, Eli {nm:.2f}, Same boy {sb:.2f}, Again {ag:.2f}, "
          f"graduation {gh:.2f}, six {sx:.2f}, final {ff:.2f}, duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
