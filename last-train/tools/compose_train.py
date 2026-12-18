"""Compose the score for "The Last Train on New Year's Eve" as MIDI, placed on
the edit's cue times (60 BPM in the file, so one beat = one second, straight
from the cues in toon_edit.py).

A wistful waltz for piano and strings in D major, with a station clock that
ticks through it (wood block and pizzicato), and two countdowns that mirror
each other.

THE THEME is a waltz (3/4).  It has two endings:

  "the question"  F#5 E5 | D5 E5 F#5 | A5 G5 | F#5 || E5 D5 | B4 C#5 D5 | E5 | A4
                  stops on A, waiting (the night they part)
  "home"          ... || G5 F#5 | E5 F#5 G5 | E5 C#5 | D5
                  comes home on D (the night he comes back)

  hook        the theme on the celesta over fireworks; a swell into "his name."
  Dec 31      the clock ticks (wood block, pizzicato) over B minor
  the stairs  a running ostinato that climbs; a low hit on "last train"
              (THE LAST TRAIN), everything falls away; a plink for "So did he."
  platform    the waltz starts: a ping for each stamp (2 / 1 / 19); a sad
              little fall for the dead phone; a pizzicato bounce for the
              clementines; the theme on the celesta under Theo
  talking     the waltz in full; B minor for "our worst year"; a sparkle for
              "what we'd wish for"; a suspended chord on "our names."
  11:59       the clock again, faster, strings and timpani building
  3 2 1       three hits that climb (vi, IV, V), a cymbal swell, then
  midnight    the biggest hit of the film: D major, brass, choir, the theme
              flying on glockenspiel and horns over the fireworks; softer for
              "Happy New Year, stranger."
  the buses   bittersweet: a harp that climbs for north, falls for south
  the spell   the theme in B minor on the piano alone; a shimmer that
              dissolves on "break the spell."
  all year    the theme on the music box, a pulse, a ping per stamp
  one year    the clock again; the running ostinato again; then nothing for
  later       "The platform was empty."  A heartbeat for "someone running";
              a harp and the theme in D for the clementines
  3 2 1       the countdown again, a step higher (vi, IV, V in E), and
  midnight    the second hit, bigger, in E major, with the choir
  "It's Theo." a hush: one glockenspiel bell for his name
  on purpose  the theme comes home in E on "on purpose."; a pizzicato wink;
              the end card on the music box

usage: python3 tools/compose_train.py toon_edit.py OUT.mid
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
from compose_rival import (BRASS, CELLO, CRASH, GLOCK, HARP, KICK, SUS, TOM_L, TRIANGLE, drum, gliss,  # noqa: E402
                           line, roll, sh, timp_roll)

OOH, strum = CS.OOH, CS.strum
CP2.PROGRAMS.update({BOX: 10, OOH: 53, BRASS: 60, CELLO: 42, HARP: 46, GLOCK: 9})
WB_HI, WB_LO = 76, 77                                    # GM wood blocks: the station clock

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def tn(name, k):
    """transpose a note name by k semitones"""
    m = CP2.nn(name) + k
    return NAMES[m % 12] + str(m // 12 - 1)


def tline(notes, k):
    return [(tn(n, k), b, d) for n, b, d in notes]


def tch(chord, k):
    return (tn(chord[0], k), [tn(x, k) for x in chord[1]])


# the theme (note, beat, length) -- a waltz, three beats to the bar
HEAD = [("F#5", 0, 2), ("E5", 2, 1), ("D5", 3, 1), ("E5", 4, 1), ("F#5", 5, 1), ("A5", 6, 2), ("G5", 8, 1),
        ("F#5", 9, 3)]
T_Q = HEAD + [("E5", 12, 2), ("D5", 14, 1), ("B4", 15, 1), ("C#5", 16, 1), ("D5", 17, 1), ("E5", 18, 3),
              ("A4", 21, 3)]
T_H = HEAD + [("G5", 12, 2), ("F#5", 14, 1), ("E5", 15, 1), ("F#5", 16, 1), ("G5", 17, 1), ("E5", 18, 2),
              ("C#5", 20, 1), ("D5", 21, 3)]
T_MIN = [("D5", 0, 2), ("C#5", 2, 1), ("B4", 3, 3), ("G5", 6, 2), ("F#5", 8, 1), ("E5", 9, 3)]

D = ("D2", ["F#3", "A3", "D4", "E4"])
BM = ("B1", ["F#3", "A3", "B3", "D4"])
G = ("G1", ["F#3", "A3", "B3", "D4"])
EM = ("E2", ["G3", "B3", "D4", "F#4"])
A = ("A1", ["E3", "A3", "C#4", "E4"])
ASUS = ("A1", ["E3", "A3", "D4", "E4"])
A7 = ("A1", ["G3", "A3", "C#4", "E4"])
DF = ("F#1", ["F#3", "A3", "D4", "E4"])
F7S = ("F#1", ["E3", "F#3", "B3", "C#4"])
F7 = ("F#1", ["E3", "A#3", "C#4", "F#4"])
Q_BARS = [D, BM, G, D, EM, BM, A, A]
H_BARS = [D, BM, G, D, G, A, A7, D]
PENTA = (0, 2, 4, 7, 9)


def pad(sc, chord, t, dur, strings=36, low=34, pno=0, cello=0):
    """strings on the tones, low strings on the root, an optional piano chord"""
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


def segs(sc, pairs, t_end, **kw):
    """pads on a list of (chord, start), each until the next"""
    for i, (chd, t) in enumerate(pairs):
        e = pairs[i + 1][1] if i + 1 < len(pairs) else t_end
        pad(sc, chd, t, e - t, **kw)


def waltz(sc, chords, t0, t1, beat, vel, ch=PIANO, first=0):
    """oom-pah-pah: the root on one, the chord on two and three; one chord a bar"""
    t, k = t0, first
    while t < t1 - 0.05:
        root, tones = chords[k % len(chords)]
        sc.note(ch, sh(root, 1), t, min(beat * 2.6, t1 - t + 0.4), vel + 8)
        for b in (1, 2):
            tb = t + b * beat
            if tb < t1 - 0.03:
                sc.chord(ch, tones[1:], tb, beat * 0.75, vel - (3 if b == 2 else 0))
        t += 3 * beat
        k += 1


def bars(sc, chords, t0, t1, beat, first=0, **kw):
    """pads one bar (three beats) each"""
    t, k = t0, first
    while t < t1 - 0.05:
        d = min(3 * beat, t1 - t)
        pad(sc, chords[k % len(chords)], t, d, **kw)
        t += 3 * beat
        k += 1


def clock(sc, t0, t1, step=0.5, vel=34, pz=26, hi="B5", lo="F#5", accel=None):
    """the station clock: tick, tock (wood block), with a pizzicato under it"""
    t, i = t0, 0
    while t < t1 - 0.04:
        k = (t - t0) / max(0.01, t1 - t0)
        drum(sc, WB_HI if i % 2 == 0 else WB_LO, t, vel + 10 * k, 0.1)
        if pz:
            sc.note(PIZZ, hi if i % 2 == 0 else lo, t, 0.12, pz + 12 * k)
        st = step
        if accel and t > t1 - accel:
            st = step / 2
        t += st
        i += 1


def run(sc, t0, t1, chords, step=0.14, v0=30, v1=56):
    """running feet: driving eighths on pizzicato and piano, a pulse in the timpani"""
    t, i = t0, 0
    n = len(chords)
    while t < t1 - 0.03:
        k = (t - t0) / max(0.01, t1 - t0)
        root, tones = chords[min(n - 1, int(k * n))]
        nm = [sh(root, 1), tones[1], sh(root, 2), tones[2]][i % 4]
        sc.note(PIZZ, nm, t, 0.1, v0 + (v1 - v0) * k + (6 if i % 4 == 0 else 0))
        sc.note(PIANO, sh(nm, 1) if i % 2 else nm, t, 0.1, (v0 + (v1 - v0) * k) * 0.7)
        if i % 4 == 0:
            sc.note(TIMP, sh(root, 1), t, 0.2, 30 + 40 * k)
        t += step
        i += 1


def sparkle(sc, t, vel=36, lo="D6", root="D"):
    gliss(sc, t, lo=lo, n=8, step=0.03, vel=vel, scale=PENTA, root=root, ch=GLOCK)
    gliss(sc, t + 0.02, lo=sh(lo, -1), n=10, step=0.03, vel=vel - 8, scale=PENTA, root=root, ch=HARP)


def ping(sc, t, nm, vel=36):
    sc.note(GLOCK, nm, t + 0.01, 0.8, vel)
    sc.note(CELESTA, sh(nm, -1), t + 0.01, 0.6, vel - 6)


def count_hit(sc, t, root, tones, bell, vel):
    """one number of the countdown"""
    sc.chord(PIANO, [root, sh(root, 1)], t, 0.9, vel)
    sc.note(TIMP, sh(root, 1) if root[-1] in "01" else root, t, 0.6, vel + 16)
    sc.chord(PIZZ, [sh(root, 1), tones[1], tones[2]], t, 0.2, vel - 16)
    sc.chord(GLOCK, [bell, sh(bell, 1)], t + 0.01, 0.9, vel - 14)
    sc.note(CELESTA, bell, t + 0.01, 0.6, vel - 16)
    drum(sc, KICK, t, vel + 18)
    drum(sc, TOM_L, t, vel)
    sc.chord(TREM, tones, t, 0.9, vel - 28)


def midnight_hit(sc, t, chord, t_end, theme, unit, k=0, choir=30, big=1.0):
    """the fireworks: everything at once, the theme flying over it"""
    root, tones = chord
    drum(sc, KICK, t, 112)
    drum(sc, TOM_L, t, 96)
    drum(sc, CRASH, t, 64 + 10 * (big - 1), 2.8)
    drum(sc, SUS, t + 0.02, 50, 2.4)
    sc.note(TIMP, sh(root, 1) if root[-1] == "1" else root, t, 1.4, 108)
    sc.chord(PIANO, [sh(root, -1), root, tn(root, 7)], t, 2.2, 74)
    sc.note(PIANO, tones[0], t, 2.2, 56)
    sc.chord(STRINGS, [tones[0], tones[2], tn(tones[2], 4), sh(tones[2], 1)], t, t_end - t + 0.2, 38)
    sc.chord(STRINGS2, [sh(root, 1), tn(sh(root, 1), 7), sh(root, 2)], t, t_end - t + 0.2, 50)
    sc.chord(BRASS, [sh(root, 1), tn(sh(root, 1), 7), sh(tones[2], 0), tn(tones[2], 4)], t + 0.02, 0.25, 46)
    sc.chord(OOH, [tn(tones[2], 0), tn(tones[2], 4), tn(tones[2], 7)], t + 0.04, t_end - t, choir - 6)
    sc.ramp(STRINGS, 11, t + 0.12, t + 0.4, 110, 76)
    sc.ramp(STRINGS2, 11, t + 0.2, t + 0.6, 116, 86)
    top = sh(tones[2], 2)
    sc.chord(GLOCK, [top, tn(top, 4), tn(top, 7), sh(top, 1)], t + 0.03, 1.8, 40)
    gliss(sc, t + 0.02, lo=sh(tones[2], 0), n=18, step=0.028, vel=32, scale=PENTA, root=root[:-1], ch=HARP)
    sparkle(sc, t + 0.06, 34, lo=sh(tones[2], 2), root=root[:-1])
    th = tline(theme, k)
    line(sc, GLOCK, t + 0.05, th, unit, 34, t_end=t_end, octave=1)
    line(sc, CELESTA, t + 0.05, th, unit, 34, t_end=t_end, octave=1)
    line(sc, BRASS, t + 0.05, th, unit, 30, t_end=t_end, octave=-1, legato=1.0)
    line(sc, STRINGS, t + 0.05, th, unit, 30, t_end=t_end, legato=1.0)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: the theme on the celesta over fireworks; a swell into "his name." ----------------------------------------
    dec = c["dec"]
    nm_t = at("name.")
    pad(sc, D, 0.0, 2.25, strings=26, low=26)
    sc.chord(OOH, ["F#4", "A4", "D5"], 0.05, 2.2, 24)
    sc.ramp(OOH, 11, 1.8, 2.4, 100, 0)
    sc.chord(PIANO, ["D1", "D2"], 0.0, 2.3, 40)
    line(sc, CELESTA, 0.12, HEAD, 0.24, 34, t_end=2.2)
    line(sc, BOX, 0.12, HEAD, 0.24, 26, t_end=2.2)
    gliss(sc, 0.1, lo="D5", n=12, step=0.04, vel=30, scale=PENTA, root="D", ch=HARP)
    sc.chord(GLOCK, ["F#6", "A6"], at("stranger...") + 0.02, 1.0, 30)                        # "stranger..."
    pad(sc, BM, 2.25, nm_t - 2.25, strings=36, low=34, cello=30)
    sc.ramp(STRINGS, 11, 2.3, nm_t - 0.02, 64, 116)
    sc.ramp(STRINGS2, 11, 2.3, nm_t - 0.02, 64, 112)
    roll(sc, SUS, 2.4, nm_t - 0.02, 8, 46, step=0.04)
    timp_roll(sc, "F#2", nm_t - 0.6, nm_t - 0.03, 18, 54, step=0.05)
    sc.chord(PIANO, ["G0", "G1", "D2"], nm_t, dec - nm_t + 0.5, 54)                             # "name."
    sc.note(TIMP, "G1", nm_t, 1.0, 78)
    drum(sc, KICK, nm_t, 76)
    drum(sc, CRASH, nm_t, 40, 1.6)
    sc.cc(STRINGS, 11, 96, nm_t - 0.01)
    sc.cc(STRINGS2, 11, 96, nm_t - 0.01)
    sc.chord(STRINGS, ["G3", "B3", "D4", "A4"], nm_t, dec - nm_t + 0.2, 40)
    sc.chord(STRINGS2, ["G1", "G2"], nm_t, dec - nm_t + 0.2, 38)
    sc.chord(GLOCK, ["A5", "D6"], nm_t + 0.02, 1.0, 30)
    sc.ramp(STRINGS, 11, dec - 0.3, dec + 0.2, 96, 60)
    sc.ramp(STRINGS2, 11, dec - 0.3, dec + 0.2, 96, 60)

    # ---- DECEMBER 31: the clock ticks over B minor -----------------------------------------------------------------------
    stairs = c["stairs"]
    clock(sc, dec + 0.05, stairs - 0.05, step=0.5, vel=34, pz=24)
    pad(sc, BM, dec, 1.4, strings=28, low=30)
    pad(sc, G, dec + 1.4, 1.4, strings=28, low=30)
    pad(sc, EM, dec + 2.8, stairs - dec - 2.8, strings=30, low=30)
    sc.note(PIANO, "B4", at("Eleven") + 0.02, 1.2, 30)
    sc.note(PIANO, "F#5", at("forty-one.") + 0.02, 1.0, 28)
    sc.chord(STRINGS, ["G3", "B3", "E4"], at("forty-one.") - 0.1, stairs - at("forty-one.") + 0.1, 22)

    # ---- THE STAIRS: a running ostinato; a low hit on "last train" ---------------------------------------------------------
    lt, sodid, wide = c["last_train"], c["sodid"], c["wide"]  # noqa: F841
    leave = c["leave"]
    lv = end("leave.") + 0.02
    run(sc, stairs + 0.02, leave - 0.02, [BM, G, EM, F7S], step=0.14, v0=32, v1=48)
    drum(sc, KICK, leave, 60)
    sc.chord(TREM, ["F#3", "B3", "D4"], stairs, lv - stairs, 28)
    sc.cc(TREM, 11, 60, stairs)
    sc.ramp(TREM, 11, stairs, leave, 60, 86)
    sc.ramp(TREM, 11, leave, leave + 0.3, 86, 70)
    sc.ramp(TREM, 11, leave + 0.3, lv - 0.1, 70, 100)
    sc.chord(STRINGS2, ["B1", "B2"], stairs, lv - stairs, 34)
    timp_roll(sc, "F#2", leave + 0.4, lv - 0.04, 12, 50, step=0.06)
    roll(sc, SUS, lv - 1.0, lv - 0.03, 8, 46, step=0.04)
    sc.ramp(TREM, 11, lv - 0.06, lv + 0.05, 100, 0)
    sc.chord(PIANO, ["B0", "B1", "F#2"], lv, sodid - lv + 0.4, 66)                               # THE LAST TRAIN
    sc.note(TIMP, "B1", lv, 1.2, 92)
    drum(sc, KICK, lv, 92)
    drum(sc, TOM_L, lv, 80)
    drum(sc, CRASH, lv, 46, 2.0)
    sc.chord(STRINGS2, ["B1", "B2"], lv, sodid - lv + 0.5, 40)
    sc.chord(BRASS, ["B1", "F#2"], lv + 0.02, 0.5, 40)
    sc.chord(STRINGS, ["F#3", "B3", "D4", "F#4"], lv, sodid - lv + 0.5, 40)
    for j, nm in enumerate(["F#5", "D5", "B4", "F#4", "D4"]):                                   # ...falls away
        sc.note(STRINGS, nm, lv + 0.02 + 0.07 * j, 0.2, 30 - 3 * j)
    sc.ramp(STRINGS, 11, sodid + 0.1, wide - 0.2, 100, 0)
    sc.ramp(STRINGS2, 11, sodid + 0.1, wide - 0.2, 100, 0)
    he = at("he.")
    sc.note(PIZZ, "B4", at("So") + 0.02, 0.2, 40)                                                 # "So did he."
    sc.note(PIZZ, "F#5", he + 0.02, 0.25, 46)
    sc.note(GLOCK, "F#6", he + 0.04, 0.6, 30)
    sc.note(CELESTA, "B5", he + 0.04, 0.5, 28)

    # ---- THE PLATFORM: the waltz starts; a ping per stamp ----------------------------------------------------------------
    phone, bag, want = c["phone"], c["bag"], c["want"]
    for ch in (STRINGS, STRINGS2):
        sc.cc(ch, 11, 70, wide - 0.05)
    ub = 0.5
    t_th = at("Two") + 0.02
    waltz(sc, Q_BARS, t_th, phone, ub, 32)
    bars(sc, Q_BARS, t_th, phone, ub, strings=26, low=26)
    line(sc, PIANO, t_th, T_Q, ub, 46, t_end=phone - 0.05, last=9, legato=1.0)
    for w, nm in (("Two", "D6"), ("One empty", "F#6"), ("Nineteen", "A6")):
        ping(sc, at(w), nm, 32)
    clock(sc, at("Nineteen") + 0.05, phone - 0.1, step=0.5, vel=22, pz=0)
    # "My phone was dead."
    pad(sc, EM, phone, bag - phone, strings=28, low=28)
    sc.chord(PIANO, ["E2", "E3"], phone, bag - phone, 34)
    sc.note(CELESTA, "B5", at("dead.") + 0.02, 0.35, 34)
    sc.note(CELESTA, "E5", at("dead.") + 0.22, 0.6, 30)
    # "He had a bag of clementines."
    pad(sc, G, bag, 0.9, strings=30, low=30)
    pad(sc, A, bag + 0.9, want - bag - 0.9, strings=30, low=30)
    for nm, d in (("D5", 0.0), ("A4", 0.2), ("D5", 0.4), ("F#5", 0.6)):                          # a little bounce
        sc.note(PIZZ, nm, bag + 0.12 + d, 0.15, 40)
    cl = at("clementines.")
    for j, nm in enumerate(["A5", "C#6", "E6"]):                                                  # pop, pop, pop
        sc.note(PIZZ, sh(nm, -1), cl + 0.08 * j, 0.15, 44)
        sc.note(GLOCK, nm, cl + 0.08 * j + 0.01, 0.4, 30 + 3 * j)
    # Theo: "Want one? I bought way too many."
    talk = c["talk"]
    uc = 0.38
    t_w = want + 0.05
    bars(sc, [D, BM, G, A], t_w, talk, uc * 2, strings=30, low=28, cello=26)
    line(sc, CELESTA, t_w, T_Q, uc, 30, t_end=talk - 0.05, last=12)
    sc.note(HARP, "D4", t_w, 1.0, 26)
    gliss(sc, at("many.") + 0.05, lo="A4", n=8, step=0.04, vel=26, scale=PENTA, root="D", ch=HARP)

    # ---- TALKING: the waltz in full; B minor for the worst year; a sparkle for the wishes ---------------------------------
    hands, names, clk = c["hands"], c["names"], c["clock"]
    worst, what = at("Our worst"), at("What")
    ut = 0.42
    sc.ramp(STRINGS, 11, talk, worst, 70, 96)
    waltz(sc, [D, G], talk, worst, ut, 34)
    segs(sc, [(D, talk), (G, talk + 3 * ut)], worst, strings=34, low=32, cello=30)
    line(sc, PIANO, talk + 0.02, T_Q, ut, 48, t_end=worst - 0.05, first=12, legato=1.0)
    segs(sc, [(BM, worst), (F7S, worst + 0.5)], what, strings=36, low=34, cello=32)                  # "Our worst year."
    sc.chord(PIANO, ["B1", "B2"], worst, what - worst, 40)
    strum(sc, PIANO, ["F#3", "B3", "D4"], worst + 0.02, what - worst, 34, gap=0.05)
    sc.note(PIANO, "D5", worst + 0.03, 0.6, 40)
    sc.note(PIANO, "C#5", worst + 0.5, 0.5, 36)
    segs(sc, [(G, what), (A, what + 0.6)], names, strings=38, low=34, cello=32)                        # "what we'd wish for"
    waltz(sc, [G, A], what, names, 0.3, 32)
    sparkle(sc, at("wish") + 0.02, 30)
    sc.note(PIANO, "B5", at("wish"), 0.8, 30)
    sc.note(PIANO, "A5", at("for."), 0.8, 28)
    # "We just never said our names."
    nms = at("names.")
    sc.ramp(STRINGS, 11, names, nms, 96, 64)
    pad(sc, ASUS, names, clk - names, strings=30, low=28)
    for j, nm in enumerate(["E5", "D5", "B4", "A4"]):
        sc.note(PIANO, nm, names + 0.15 + 0.32 * j, 0.6, 36 - 2 * j)
    sc.chord(CELESTA, ["D6", "E6", "A6"], nms + 0.02, 1.0, 26)                                     # unresolved

    # ---- 11:59: the clock again, faster; strings and timpani building -------------------------------------------------
    n3, n2, n1, mid = c["n3"], c["n2"], c["n1"], c["midnight"]
    clock(sc, clk + 0.1, n3 - 0.05, step=0.5, vel=34, pz=28, accel=1.6)
    segs(sc, [(BM, clk), (G, clk + 1.0), (EM, clk + 2.0), (ASUS, clk + 3.0)], n3, strings=32, low=32, cello=30)
    sc.ramp(STRINGS, 11, clk, n3 - 0.05, 60, 116)
    sc.ramp(STRINGS2, 11, clk, n3 - 0.05, 60, 112)
    sc.chord(TREM, ["E4", "A4", "D5"], clk + 1.0, n3 - clk - 1.0, 26)
    sc.cc(TREM, 11, 50, clk + 1.0)
    sc.ramp(TREM, 11, clk + 1.0, n3 - 0.05, 50, 116)
    timp_roll(sc, "A1", n3 - 1.2, n3 - 0.04, 14, 60, step=0.05)
    for ch in (STRINGS, STRINGS2, TREM):
        sc.ramp(ch, 11, n3 - 0.06, n3 - 0.01, 116, 80)

    # ---- 3 2 1: three hits that climb; a cymbal swell into midnight -------------------------------------------------------
    for t_, chd, bell, v in ((n3, BM, "A5", 64), (n2, G, "B5", 70), (n1, A, "C#6", 76)):
        count_hit(sc, t_, chd[0], chd[1], bell, v)
    sc.chord(STRINGS, ["F#3", "B3", "D4"], n3, n2 - n3, 40)
    sc.chord(STRINGS, ["G3", "B3", "D4"], n2, n1 - n2, 44)
    sc.chord(STRINGS, ["A3", "C#4", "E4", "G4"], n1, mid - n1 - 0.12, 48)
    sc.chord(STRINGS2, ["B1", "B2"], n3, n2 - n3, 40)
    sc.chord(STRINGS2, ["G1", "G2"], n2, n1 - n2, 44)
    sc.chord(STRINGS2, ["A1", "A2"], n1, mid - n1 - 0.12, 48)
    sc.ramp(STRINGS, 11, n1, mid - 0.15, 80, 118)
    sc.ramp(STRINGS2, 11, n1, mid - 0.15, 80, 116)
    roll(sc, SUS, n1 + 0.1, mid - 0.03, 8, 72, step=0.035)
    timp_roll(sc, "A1", n1 + 0.3, mid - 0.03, 20, 86, step=0.045)
    gliss(sc, mid - 0.55, lo="D4", n=18, step=0.03, vel=34, scale=PENTA, root="D", ch=HARP)

    # ---- MIDNIGHT: the biggest hit; the theme flying; softer for "Happy New Year, stranger." -----------------------------
    happy, buses = c["happy"], c["buses"]
    midnight_hit(sc, mid, D, buses + 0.1, T_Q, 0.4, choir=32)
    waltz(sc, Q_BARS, mid + 0.05, buses, 0.4, 40)
    CS.bells_shake(sc, mid, mid + 1.6, 40, 12)
    for ch in (STRINGS, STRINGS2):
        sc.ramp(ch, 11, happy - 0.2, happy + 0.4, 84, 64)
    sc.ramp(BRASS, 11, happy - 0.3, happy + 0.2, 100, 50)
    sc.ramp(OOH, 11, happy - 0.3, happy + 0.3, 100, 70)
    sc.chord(GLOCK, ["D6", "A6"], at("stranger.", 1) + 0.03, 1.0, 30)
    sc.ramp(BRASS, 11, buses - 0.3, buses + 0.1, 50, 0)
    sc.ramp(OOH, 11, buses - 0.4, buses + 0.1, 70, 0)
    for ch in (STRINGS, STRINGS2):
        sc.ramp(ch, 11, buses - 0.4, buses + 0.05, 64, 40)

    # ---- THE BUSES: bittersweet; a harp climbs for north, falls for south ------------------------------------------------
    window, north, south = c["window"], at("north."), at("south.")
    for ch in (STRINGS, STRINGS2):
        sc.cc(ch, 11, 70, buses + 0.06)
    for ch in (BRASS, OOH):
        sc.cc(ch, 11, 100, window)
    segs(sc, [(BM, buses), (G, buses + 1.1), (DF, at("His")), (EM, at("Mine")), (A, south + 0.3)], window,
         strings=34, low=32, cello=30)
    waltz(sc, [BM, G, DF, EM], buses + 0.05, window - 0.1, 0.45, 30)
    line(sc, PIANO, buses + 0.1, T_Q, 0.45, 40, first=12, t_end=at("His") - 0.05, legato=1.0)
    gliss(sc, north - 0.05, lo="D5", n=10, step=0.045, vel=32, scale=PENTA, root="D", ch=HARP)              # north ^
    for j, nm in enumerate(["A6", "F#6", "E6", "D6", "B5", "A5", "F#5", "E5", "D5", "B4"]):                 # south v
        sc.note(HARP, nm, south - 0.05 + 0.045 * j, 1.6, 40 - j)

    # ---- THE SPELL: the theme in B minor on the piano alone; a shimmer that dissolves ----------------------------------------
    year, spell = c["year"], at("spell.")
    um = 0.34
    for ch in (STRINGS, STRINGS2):
        sc.ramp(ch, 11, window, window + 0.6, 70, 50)
    segs(sc, [(BM, window), (BM, window + 6 * um), (G, window + 6 * um + 0.01), (F7S, window + 12 * um),
              (F7, at("break") - 0.05)], spell, strings=24, low=24)
    line(sc, PIANO, window + 0.08, T_MIN, um * 1.2, 46, t_end=at("It felt") - 0.02, legato=1.0)
    sc.chord(PIANO, ["B1", "B2"], window + 0.05, 2.0, 32)
    strum(sc, PIANO, ["F#3", "B3", "D4"], window + 0.3, 1.8, 26, gap=0.12)
    t_f = at("It felt")
    sc.chord(PIANO, ["G1", "G2"], t_f, 1.4, 30)
    strum(sc, PIANO, ["D3", "G3", "B3"], t_f + 0.2, 1.2, 24, gap=0.12)
    sc.note(PIANO, "B4", t_f + 0.1, 0.6, 38)
    sc.note(PIANO, "A4", t_f + 0.7, 0.6, 36)
    sc.note(PIANO, "F#4", at("asking") + 0.05, 0.9, 36)
    sc.chord(PIANO, ["F#1", "F#2"], at("break") - 0.05, year - at("break") + 0.3, 34)
    for j, nm in enumerate(["C#6", "E6", "F#6", "A#6", "C#7", "E7"]):                                        # the spell...
        sc.note(CELESTA, nm, spell + 0.02 + 0.07 * j, 0.6, 30 - 3 * j)
        sc.note(GLOCK, nm, spell + 0.03 + 0.07 * j, 0.5, 22 - 2 * j)
    for ch in (STRINGS, STRINGS2):
        sc.ramp(ch, 11, spell, year - 0.05, 50, 0)

    # ---- ALL YEAR: the theme on the music box; a pulse; a ping per stamp ----------------------------------------------------
    clem, summer, later = c["clem"], c["summer"], c["later"]
    for ch in (STRINGS, STRINGS2):
        sc.cc(ch, 11, 64, year)
    uy = (later - year - 0.15) / 24.0
    t_y = year + 0.08
    line(sc, BOX, t_y, T_Q, uy, 46, t_end=later - 0.05)
    line(sc, CELESTA, t_y, T_Q, uy, 26, t_end=later - 0.05, octave=1)
    bars(sc, Q_BARS, t_y, later, uy, strings=32, low=30, cello=28)
    t_, i = t_y, 0
    while t_ < later - 0.05:                                                                            # the pulse
        k = int((t_ - t_y) / (3 * uy))
        root = Q_BARS[k % 8][0]
        sc.note(PIZZ, sh(root, 1) if i % 3 == 0 else Q_BARS[k % 8][1][1 + i % 3], t_, 0.15, 30 + (8 if i % 3 == 0 else 0))
        t_ += uy
        i += 1
    sc.ramp(STRINGS, 11, year, later - 0.1, 64, 96)
    ping(sc, at("Platform Four."), "A6", 34)
    ping(sc, at("Every clementine."), "D6", 34)
    ping(sc, at("Every empty"), "F#6", 34)
    sc.ramp(STRINGS, 11, later - 0.3, later + 0.1, 96, 60)

    # ---- ONE YEAR LATER: the clock again; the running ostinato again; nothing for "empty." ----------------------------------
    stairs2, empty, heard = c["stairs2"], c["empty"], c["heard"]
    clock(sc, later + 0.08, stairs2 - 0.05, step=0.5, vel=34, pz=26)
    segs(sc, [(BM, later), (G, later + 1.2)], stairs2, strings=30, low=30, cello=26)
    sc.note(PIANO, "B4", at("fifty-nine...", 1) + 0.02, 1.0, 32)
    sc.note(PIANO, "F#5", at("fifty-nine...", 1) + 0.4, 1.0, 30)
    run(sc, stairs2 + 0.02, empty - 0.06, [BM, G, EM, F7S], step=0.13, v0=34, v1=54)
    sc.chord(TREM, ["F#3", "B3", "D4"], stairs2, empty - stairs2, 30)
    sc.cc(TREM, 11, 60, stairs2)
    sc.ramp(TREM, 11, stairs2, empty - 0.1, 60, 104)
    sc.chord(STRINGS2, ["B1", "B2"], stairs2, empty - stairs2, 36)
    roll(sc, SUS, empty - 0.9, empty - 0.05, 10, 50, step=0.04)
    sc.ramp(TREM, 11, empty - 0.08, empty + 0.02, 104, 0)
    sc.ramp(STRINGS2, 11, empty - 0.08, empty + 0.02, 100, 0)
    # "The platform was empty."  -- one low note, one high one
    emp = at("was empty.")
    sc.note(PIANO, "B0", empty + 0.05, heard - empty, 34)
    sc.note(PIANO, "B1", empty + 0.05, heard - empty, 30)
    sc.note(CELESTA, "F#6", emp + 0.2, 1.2, 26)
    sc.note(GLOCK, "F#6", emp + 0.21, 1.0, 16)
    sc.cc(STRINGS, 11, 40, empty)
    sc.chord(STRINGS, ["F#4", "B4", "C#5"], emp + 0.1, heard - emp + 0.1, 22)

    # ---- SOMEONE RUNNING: a heartbeat; then a harp and the theme for the clementines ------------------------------------
    breath, remember = c["breath"], c["remember"]
    cl2 = at("clementines.", 1)
    for ch in (STRINGS2,):
        sc.cc(ch, 11, 60, heard)
    sc.ramp(STRINGS, 11, heard, cl2 - 0.1, 40, 96)
    sc.ramp(STRINGS2, 11, heard, cl2 - 0.1, 60, 104)
    segs(sc, [(G, heard), (EM, at("running") - 0.05), (ASUS, breath), (A, at("Holding"))], cl2, strings=32, low=32,
         cello=30)
    t_ = heard + 0.2
    while t_ < cl2 - 0.3:                                                                             # the heartbeat
        k = (t_ - heard) / (cl2 - heard)
        drum(sc, KICK, t_, 44 + 30 * k, 0.2)
        drum(sc, KICK, t_ + 0.2, 30 + 20 * k, 0.2)
        t_ += 0.8 - 0.25 * k
    t_, i = at("running") + 0.02, 0
    while t_ < breath - 0.05:                                                                        # running behind me
        sc.note(PIZZ, ["E4", "G4", "B4", "D5"][i % 4], t_, 0.1, 30 + 2 * i)
        t_ += 0.13
        i += 1
    sc.chord(TREM, ["E4", "A4", "D5"], breath, cl2 - breath, 26)
    sc.cc(TREM, 11, 50, breath)
    sc.ramp(TREM, 11, breath, cl2 - 0.05, 50, 110)
    timp_roll(sc, "A1", cl2 - 0.8, cl2 - 0.03, 16, 60, step=0.05)
    sc.ramp(TREM, 11, cl2 - 0.04, cl2 + 0.3, 110, 0)
    # "...a bag of clementines."  He remembered.
    sc.cc(STRINGS, 11, 84, cl2 - 0.02)
    gliss(sc, cl2, lo="D4", n=18, step=0.03, vel=40, scale=PENTA, root="D", ch=HARP)
    sc.note(TIMP, "D2", cl2, 1.0, 66)
    drum(sc, SUS, cl2, 40, 1.8)
    drum(sc, TRIANGLE, cl2 + 0.02, 34, 1.2)
    sc.chord(GLOCK, ["D6", "F#6", "A6"], cl2 + 0.02, 1.4, 38)
    pad(sc, D, cl2, remember - cl2, strings=38, low=40, cello=36, pno=40)
    sc.chord(OOH, ["F#4", "A4", "D5"], cl2 + 0.05, remember - cl2 + 0.5, 22)
    sc.ramp(OOH, 11, remember, remember + 0.6, 100, 0)

    # ---- "I didn't think you'd remember." / "...you would either." -- the theme, quietly ------------------------------
    three2, m3, m2, m1, mid2 = c["three2"], c["m3"], c["m2"], c["m1"], c["midnight2"]
    for ch in (OOH,):
        sc.cc(ch, 11, 100, three2)
    ur = (three2 - remember - 0.1) / 12.0
    sc.ramp(STRINGS, 11, remember, remember + 0.5, 84, 64)
    bars(sc, Q_BARS, remember + 0.05, three2, ur, strings=34, low=32, cello=30)
    waltz(sc, Q_BARS, remember + 0.05, three2, ur, 30)
    line(sc, PIANO, remember + 0.05, T_Q, ur, 46, t_end=three2 - 0.03, last=12, legato=1.0)
    sc.ramp(STRINGS, 11, at("either.") - 0.6, three2, 64, 104)
    timp_roll(sc, "B1", three2 - 0.7, m3 - 0.04, 14, 54, step=0.05)

    # ---- 3 2 1 again, a step higher (vi IV V in E); the second midnight, bigger, in E --------------------------------
    E = tch(D, 2)
    for t_, chd, bell, v in ((m3, tch(BM, 2), "B5", 66), (m2, tch(G, 2), "C#6", 72), (m1, tch(A, 2), "D#6", 80)):
        count_hit(sc, t_, chd[0], chd[1], bell, v)
    for (a, b), chd, v in (((m3, m2), tch(BM, 2), 42), ((m2, m1), tch(G, 2), 46), ((m1, mid2 - 0.12), tch(A7, 2), 50)):
        sc.chord(STRINGS, chd[1], a, b - a, v)
        sc.chord(STRINGS2, [sh(chd[0], 1), sh(chd[0], 2)], a, b - a, v)
    sc.cc(STRINGS, 11, 84, m3 - 0.02)
    sc.cc(STRINGS2, 11, 84, m3 - 0.02)
    sc.ramp(STRINGS, 11, m1, mid2 - 0.15, 84, 122)
    sc.ramp(STRINGS2, 11, m1, mid2 - 0.15, 84, 120)
    roll(sc, SUS, m1 + 0.1, mid2 - 0.03, 8, 80, step=0.033)
    timp_roll(sc, "B1", m1 + 0.25, mid2 - 0.03, 20, 92, step=0.04)
    gliss(sc, mid2 - 0.6, lo="E4", n=20, step=0.028, vel=36, scale=PENTA, root="E", ch=HARP)
    CS.bells_shake(sc, mid2 - 0.6, mid2 - 0.02, 10, 34)

    theo_t, board, purpose = c["theo"], c["board"], c["purpose"]
    midnight_hit(sc, mid2, E, theo_t + 0.1, T_Q, 0.36, k=2, choir=40, big=1.3)
    waltz(sc, [tch(x, 2) for x in Q_BARS], mid2 + 0.05, theo_t, 0.36, 42)
    CS.bells_shake(sc, mid2, mid2 + 1.8, 44, 12)
    for ch in (STRINGS, STRINGS2):
        sc.ramp(ch, 11, at("asked his") - 0.2, at("asked his") + 0.3, 84, 66)
    sc.ramp(BRASS, 11, at("asked his") - 0.3, theo_t, 100, 0)
    sc.ramp(OOH, 11, at("asked his") - 0.2, theo_t, 100, 40)
    for ch in (STRINGS, STRINGS2):
        sc.ramp(ch, 11, theo_t - 0.4, theo_t + 0.05, 66, 30)

    # ---- "It's Theo." -- a hush; one bell for his name ------------------------------------------------------------------
    th = at("Theo.")
    sc.cc(BRASS, 11, 100, board)
    pad(sc, tch(G, 2), theo_t, board - theo_t, strings=30, low=26)
    sc.chord(OOH, ["B4", "E5", "F#5"], theo_t + 0.05, board - theo_t, 26)
    sc.ramp(OOH, 11, theo_t + 0.05, theo_t + 0.3, 40, 100)
    sc.chord(GLOCK, ["E6", "B6"], th + 0.03, 1.6, 42)                                                     # THEO
    sc.chord(CELESTA, ["B5", "E6"], th + 0.03, 1.2, 36)
    drum(sc, TRIANGLE, th + 0.03, 36, 1.4)
    sc.note(HARP, "E3", th + 0.03, 1.6, 34)
    gliss(sc, th + 0.08, lo="B4", n=10, step=0.04, vel=28, scale=PENTA, root="E", ch=HARP)
    sc.ramp(OOH, 11, board - 0.3, board + 0.2, 100, 0)

    # ---- THIS YEAR: the theme comes home in E on "on purpose."; a pizzicato wink; the end card ----------------------
    ec = c["endcard"]
    pp = at("purpose.")
    for ch in (STRINGS, STRINGS2):
        sc.cc(ch, 11, 60, board - 0.02)
        sc.ramp(ch, 11, board, pp - 0.1, 60, 104)
    sc.cc(OOH, 11, 100, pp - 0.05)
    uh = (pp - board - 0.08) / 9.0
    t_h = pp - 9 * uh
    hbars = [tch(x, 2) for x in H_BARS]
    line(sc, PIANO, t_h, tline(T_H, 2), uh, 54, first=12, t_end=pp + 0.6, legato=1.0)
    line(sc, STRINGS, t_h, tline(T_H, 2), uh, 40, first=12, t_end=pp - 0.02, legato=1.0)
    for j, chd in enumerate(hbars[4:7]):
        a = t_h + 3 * uh * j
        pad(sc, chd, a, 3 * uh, strings=40, low=38, cello=36)
    waltz(sc, hbars, t_h, pp - 0.02, uh, 36, first=4)
    timp_roll(sc, "B1", pp - 0.6, pp - 0.03, 16, 58, step=0.05)
    # "on purpose."  -- home
    drum(sc, KICK, pp, 80)
    drum(sc, CRASH, pp, 46, 2.2)
    sc.note(TIMP, "E2", pp, 1.0, 76)
    sc.chord(PIANO, ["E1", "E2", "B2", "G#3"], pp, dur - pp, 54)
    for ch in (STRINGS, STRINGS2):
        sc.ramp(ch, 11, pp, pp + 0.5, 104, 80)
    sc.chord(STRINGS, ["G#3", "B3", "E4", "F#4", "B4"], pp, dur - pp, 46)
    sc.chord(STRINGS2, ["E2", "B2", "E3"], pp, dur - pp, 44)
    sc.chord(OOH, ["G#4", "B4", "E5"], pp + 0.05, dur - pp - 0.4, 34)
    sc.chord(BRASS, ["E3", "B3", "G#4"], pp + 0.03, 1.6, 34)
    sparkle(sc, pp + 0.05, 36, lo="E6", root="E")
    sc.note(PIZZ, "B4", pp + 0.62, 0.15, 44)                                                              # the wink
    sc.note(PIZZ, "E5", pp + 0.8, 0.2, 50)
    sc.note(GLOCK, "B6", pp + 0.82, 0.6, 32)
    pedal(sc, pp, dur)
    ue = (dur - ec - 1.4) / 12.0
    line(sc, BOX, ec + 0.15, tline(T_H, 2), ue, 46, last=12)
    line(sc, CELESTA, ec + 0.15, tline(T_H, 2), ue, 30, last=12, octave=1)
    sc.chord(BOX, ["E5", "B5"], ec + 0.15 + 12 * ue, 1.4, 40)
    sc.chord(GLOCK, ["E6", "G#6", "B6"], ec + 0.15 + 12 * ue, 1.4, 26)
    sc.ramp(BRASS, 11, pp + 0.8, pp + 1.6, 100, 0)
    sc.ramp(STRINGS, 11, dur - 2.6, dur, 80, 16)
    sc.ramp(STRINGS2, 11, dur - 2.6, dur, 80, 16)
    sc.ramp(OOH, 11, dur - 2.6, dur - 0.3, 100, 0)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (name {nm_t:.2f}, leave {lv:.2f}, midnight {mid:.2f}, "
          f"clementines {cl2:.2f}, midnight2 {mid2:.2f}, Theo {th:.2f}, purpose {pp:.2f}, duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
