"""Compose the score for "The Time Capsule" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

One theme, THE PROMISE: a music-box lullaby in D major in two halves.

  the QUESTION  F# A B A | F# . E D | E F# E D | B . A .   - it stops on A, open
  the ANSWER    F# A B D | C# . B A | B A F# E | D . . .   - it comes home to D

The question is everything he leaves unfinished; the answer is only heard
in full once he is right behind her.

  hook       the music box from the first frame; tremolo strings swell; the
             lid comes off on a harp; it darkens to B minor at "someone" and
             lands with a soft low hit on "before me"
  2016       the question on the music box and celesta, a piano rocking under
             it; a glitter for OPEN AT 20; it holds still for "Pinky promise?"
             and blooms with a harp when the little fingers hook
  winter     B minor: cello and a lonely piano as the car pulls away; the map
             on a soft pulse; the question alone on the piano for "I thought
             he forgot me", left hanging
  2026       a light pizzicato walk up the hill; a glockenspiel note for each
             of the three steps; low tremolo and timpani for the soft dirt and
             the digging; a harp as the lid comes off, a chime for each thing
             in the tin; a low sting for "wasn't there before"
  the notes  a celesta sparkle for "a note for every year", then the theme
             grows with every year: the music box at 11, strings join at 13,
             pizzicato at 16, and at 19 the question on the strings, ending
             open on "One more year, Ivy"
  nine       a glockenspiel note for each notch as it lights, rising up the
             scale, and a swell on "Nine years"
  the letter the music box, slow; tremolo rising under "If you're reading
             this..." and then, on "right behind you", silence: one high
             string harmonic
  him        on "I turned around" it breaks: the answer, at last, on full
             strings and horn with a harp sweep; a twinkle for the candle;
             the music box plays Happy Birthday (public domain) after his line
  ending     the answer's last bar lands on D exactly on "together."; the end
             card holds D major while the music box starts the question again
             (open at thirty)

usage: python3 tools/compose_capsule.py toon_edit.py OUT.mid
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "rival", "tools"))
import compose_part2 as CP2  # noqa: E402
import compose_rival as CR  # noqa: E402,F401
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM  # noqa: E402
from compose_rival import (BASS, CELLO, GLOCK, HARP, KICK, SUS, BRASS,  # noqa: E402
                           drum, gliss, line, roll, sh, timp_roll)

FLUTE = 15
CP2.PROGRAMS.update({FLUTE: 73, BRASS: 60})     # a flute, a french horn

# THE PROMISE: (note, beat, beats) in 4/4
Q = [("F#5", 0, 1), ("A5", 1, 1), ("B5", 2, 1), ("A5", 3, 1), ("F#5", 4, 1.5), ("E5", 5.5, .5), ("D5", 6, 2),
     ("E5", 8, 1), ("F#5", 9, 1), ("E5", 10, 1), ("D5", 11, 1), ("B4", 12, 2), ("A4", 14, 2)]
A = [("F#5", 0, 1), ("A5", 1, 1), ("B5", 2, 1), ("D6", 3, 1), ("C#6", 4, 1.5), ("B5", 5.5, .5), ("A5", 6, 2),
     ("B5", 8, 1), ("A5", 9, 1), ("F#5", 10, 1), ("E5", 11, 1), ("D5", 12, 4)]
QA = Q + [(n, b + 16, d) for n, b, d in A]
CH_Q = [("D2", ["D3", "F#3", "A3"]), ("B1", ["B2", "D3", "F#3"]), ("G1", ["G2", "B2", "D3"]),
        ("A1", ["A2", "C#3", "E3"])]
CH_A = [("D2", ["D3", "F#3", "A3"]), ("F#1", ["F#2", "A2", "C#3"]), ("G1", ["G2", "B2", "D3"]),
        ("D2", ["D3", "F#3", "A3"])]
CH_MIN = [("B1", ["B2", "D3", "F#3"]), ("G1", ["G2", "B2", "D3"]), ("E1", ["E2", "G2", "B2"]),
          ("F#1", ["F#2", "A#2", "C#3"])]
# Happy Birthday (public domain), in D: A A B A D C# | A A B A E D
HB = [("A4", 0, .75), ("A4", .75, .25), ("B4", 1, 1), ("A4", 2, 1), ("D5", 3, 1), ("C#5", 4, 2),
      ("A4", 6, .75), ("A4", 6.75, .25), ("B4", 7, 1), ("A4", 8, 1), ("E5", 9, 1), ("D5", 10, 2)]


def chords_over(sc, ch, chords, t0, t1, span, vel, bass_ch=None, bass_vel=0):
    t, k = t0, 0
    while t < t1 - 0.05:
        b, tones = chords[k % len(chords)]
        e = min(t + span, t1)
        sc.chord(ch, tones, t, e - t + 0.05, vel)
        if bass_ch is not None:
            sc.note(bass_ch, b, t, e - t, bass_vel)
        t += span
        k += 1


def rock(sc, t0, unit, chords, t_end, vel=30, bass_vel=36, per=4):
    """a rocking piano: the bass on one, the chord broken over the bar"""
    t, k = t0, 0
    while t < t_end - 0.05:
        b, tones = chords[k % len(chords)]
        sc.note(PIANO, b, t, unit * per * 0.95, bass_vel)
        for i in range(1, per * 2):
            tk = t + i * unit / 2
            if tk >= t_end - 0.03:
                break
            sc.note(PIANO, sh(tones[i % len(tones)], 1), tk, unit, vel - (4 if i % 2 else 0))
        t += per * unit
        k += 1


def shimmer(sc, t, vel=40):
    gliss(sc, t, lo="D5", n=10, step=0.035, vel=vel, scale=(0, 2, 4, 7, 9), root="D", ch=GLOCK)
    gliss(sc, t + 0.02, lo="D4", n=10, step=0.04, vel=vel - 6, scale=(0, 2, 4, 7, 9), root="D", ch=CELESTA)
    drum(sc, SUS, t, vel - 12, 1.5)


def bloom(sc, t, tones, vel=60, low="D1", timp="D2", dur=2.4, crash=0):
    """a soft swell: strings, horn, a low piano, a timpani touch - no stab"""
    sc.chord(STRINGS, tones, t, dur, vel)
    sc.chord(BRASS, [sh(x, -1) for x in tones[:3]], t + 0.05, dur * 0.8, vel - 24)
    if low:
        sc.chord(PIANO, [low, sh(low, 1)], t, dur, vel - 16)
    if timp:
        sc.note(TIMP, timp, t, 1.2, vel + 4)
    if crash:
        drum(sc, SUS, t, crash, 2.0)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, FLUTE):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: "I opened our time capsule alone... but someone had opened it before me." -----------------------
    bg, hitt, tn = c["bags"], c["hit"], c["tenth"]
    line(sc, BOX, 0.05, Q, 0.26, 42, t_end=bg + 0.05, last=8)                      # the promise, from frame one
    arp(sc, PIANO, ["D3", "A3", "E4", "F#4", "A4", "E4"], 0.0, bg, 0.2, 30)
    pedal(sc, 0.0, bg)
    sc.chord(TREM, ["D4", "F#4", "A4"], 0.0, bg + 0.1, 28)
    sc.ramp(TREM, 11, 0.0, bg, 60, 110)
    sc.note(CELLO, "D2", 0.0, bg, 32)
    gliss(sc, c["lid"] + 0.6, lo="A3", n=12, step=0.04, vel=40, scale=(0, 2, 4, 7, 9), root="D")   # the lid
    sc.chord(STRINGS2, ["B2", "F#3", "B3", "D4"], bg, tn - bg, 40)                  # someone...
    sc.chord(TREM, ["B3", "D4", "F#4"], bg, hitt - bg, 34)
    sc.ramp(TREM, 11, bg, hitt, 70, 124)
    timp_roll(sc, "F#2", bg + 0.4, hitt - 0.03, 34, 76, step=0.06)
    roll(sc, SUS, bg + 0.6, hitt - 0.02, 18, 60, step=0.05)
    sc.note(CELESTA, "F#6", bg + 0.1, 0.6, 34)
    sc.note(CELESTA, "D6", bg + 0.5, 0.8, 30)
    bloom(sc, hitt, ["B3", "D4", "F#4", "B4"], vel=62, low="B0", timp="B1", dur=tn - hitt + 0.15, crash=42)
    drum(sc, KICK, hitt, 76)
    sc.cc(TREM, 11, 100, hitt + 0.2)
    sc.ramp(STRINGS, 11, tn - 0.5, tn + 0.1, 100, 40)

    # ---- 2016: "On my tenth birthday..." the question on the music box, a rocking piano -----------------------
    pk, pk2, lk, wi = c["pinky"], c["pinky2"], c["link"], c["winter"]
    sc.cc(STRINGS, 11, 100, tn + 0.6)
    u = (pk - tn - 0.2) / 16.0
    line(sc, BOX, tn + 0.1, Q, u, 40, t_end=pk, legato=0.95)
    line(sc, CELESTA, tn + 0.1 + 8 * u, Q, u, 28, t_end=pk, first=8)
    rock(sc, tn + 0.1, u, CH_Q, pk - 0.05, vel=26, bass_vel=32)
    pedal(sc, tn + 0.1, pk, every=4 * u)
    chords_over(sc, STRINGS2, CH_Q, tn, pk, 4 * u, 24, bass_ch=CELLO, bass_vel=28)
    shimmer(sc, c["wed"] + 0.15, vel=42)                                                   # OPEN AT 20
    sc.note(GLOCK, "A6", c["buried"] + 0.35, 0.5, 30)
    sc.chord(STRINGS2, ["A2", "E3", "A3", "C#4"], pk, lk - pk, 30)                        # "Pinky promise?" (held)
    sc.note(CELLO, "A1", pk, lk - pk, 30)
    sc.note(CELESTA, "E6", pk2 + 0.05, 0.5, 30)
    gliss(sc, lk - 0.15, lo="D4", n=14, step=0.035, vel=44, scale=(0, 2, 4, 7, 9), root="D")   # the fingers hook
    sc.chord(STRINGS, ["D4", "F#4", "A4", "D5"], lk, wi - lk + 0.2, 44)
    sc.chord(PIANO, ["D2", "A2", "F#3", "A3"], lk, wi - lk + 0.3, 34)
    sc.chord(GLOCK, ["D6", "F#6"], lk + 0.1, 1.0, 30)
    sc.ramp(STRINGS, 11, wi - 0.4, wi + 0.1, 100, 40)

    # ---- that winter: B minor, the car pulls away; the map; "I thought he forgot me" --------------------------
    mi, lo_, th, bk = c["miles"], c["lost"], c["thought"], c["back"]
    sc.cc(STRINGS, 11, 100, wi + 0.5)
    chords_over(sc, STRINGS2, CH_MIN, wi, mi, (mi - wi) / 2, 30, bass_ch=CELLO, bass_vel=36)
    for i, n in enumerate(["F#5", "E5", "D5", "C#5", "B4"]):                              # the car pulls away
        sc.note(PIANO, n, c["drive"] + 0.05 + i * 0.32, 0.9, 36 - 2 * i)
    sc.note(PIANO, "B2", wi, 1.6, 32)
    t = mi
    while t < lo_ - 0.1:                                                                  # the map: a soft pulse
        sc.note(PIZZ, "B2" if int((t - mi) / 0.4) % 2 == 0 else "F#2", t, 0.2, 34)
        t += 0.4
    chords_over(sc, STRINGS2, [("G1", ["G2", "B2", "D3", "F#3"]), ("E1", ["E2", "G2", "B2", "D3"])], mi, lo_,
                (lo_ - mi) / 2, 30, bass_ch=CELLO, bass_vel=32)
    timp_roll(sc, "B1", mi + 0.3, lo_ - 0.1, 20, 40, step=0.08)
    sc.chord(STRINGS2, ["B2", "D3", "F#3"], lo_, bk - lo_ + 0.1, 26)
    sc.note(CELLO, "B1", lo_, bk - lo_, 30)
    line(sc, PIANO, lo_ + 0.1, Q, (bk - lo_ - 0.4) / 16.0, 34, t_end=bk - 0.1, legato=1.0)   # the question, alone
    pedal(sc, lo_, bk)

    # ---- 2026: "I went back alone." a light walk up the hill; three steps -----------------------------------------
    st_, dt = c["steps"], c["dirt"]
    walk = ["D4", "A3", "F#4", "A3", "G4", "B3", "E4", "A3"]
    t, i = bk + 0.1, 0
    while t < dt - 0.1:
        sc.note(PIZZ, walk[i % len(walk)], t, 0.15, 36 + (4 if i % 2 == 0 else 0))
        if i % 2 == 0:
            sc.note(PIZZ, "D2" if (i // 4) % 2 == 0 else "A1", t, 0.2, 34)
        t += 0.36
        i += 1
    chords_over(sc, STRINGS2, [("D2", ["D3", "F#3", "A3"]), ("G1", ["G2", "B2", "D3"]), ("D2", ["D3", "F#3", "A3"]),
                               ("A1", ["A2", "C#3", "E3"])], bk, dt, 1.25, 24, bass_ch=CELLO, bass_vel=28)
    sc.note(CELESTA, "A5", bk + 0.2, 1.0, 30)
    for k, n in zip(("step1", "step2", "step3"), ("D6", "F#6", "A6")):
        sc.note(GLOCK, n, c[k] + 0.02, 0.6, 40)

    # ---- the soft dirt, the digging: low tremolo, timpani --------------------------------------------------------
    ins = c["inside"]
    sc.chord(TREM, ["D3", "A3", "D#4"], dt, ins - dt + 0.1, 28)
    sc.ramp(TREM, 11, dt, ins, 60, 112)
    sc.note(CELLO, "D2", dt, ins - dt, 34)
    sc.note(CELESTA, "D#6", c["prints"] + 0.15, 0.8, 30)
    t = c["dug"] + 1.1
    k = 0
    while t < ins - 0.1:                                                                   # digging
        sc.note(TIMP, "D2", t, 0.3, 30 + 4 * k)
        t += 0.385
        k += 1
    roll(sc, SUS, ins - 1.0, ins - 0.03, 14, 50, step=0.05)

    # ---- "Inside was everything we left." the lid, three chimes; "wasn't there before" -------------------------
    so, nt = c["something"], c["note"]
    gliss(sc, c["lidup"] + 0.1, lo="D4", n=12, step=0.04, vel=42, scale=(0, 2, 4, 7, 9), root="D")
    sc.chord(STRINGS, ["D4", "F#4", "A4"], ins, so - ins, 34)
    sc.chord(STRINGS2, ["D3", "A3"], ins, so - ins, 30)
    for k, n in (("my", "F#6"), ("his", "A6"), ("photo", "D7")):
        sc.note(GLOCK, n, c[k] + 0.1, 0.8, 34)
        sc.note(HARP, sh(n, -2), c[k] + 0.1, 1.0, 30)
    sc.chord(TREM, ["B2", "F3", "B3"], so, nt - so + 0.1, 30)                              # something that wasn't...
    sc.ramp(TREM, 11, so, c["wasnt"], 70, 120)
    sc.note(TIMP, "B1", c["wasnt"], 1.0, 56)
    sc.chord(STRINGS2, ["B1", "F#2", "B2"], c["wasnt"], nt - c["wasnt"], 38)
    sc.note(PIANO, "B0", c["wasnt"], 1.4, 40)
    sc.cc(TREM, 11, 100, nt + 0.3)
    shimmer(sc, c["spread"], vel=40)                                                        # a note for every year

    # ---- the notes: the theme grows with every year -------------------------------------------------------------
    y11, y13, y16, y19, nn = c["y11"], c["y13"], c["y16"], c["y19"], c["nine"]
    sc.chord(STRINGS2, ["D3", "F#3", "A3"], nt, y11 - nt, 26)
    uy = 0.3
    line(sc, BOX, y11 + 0.05, QA, uy, 36, t_end=y16, legato=0.95)                         # 11: the music box
    rock(sc, y11 + 0.05, uy, CH_Q + CH_A, y19 - 0.05, vel=22, bass_vel=28)
    pedal(sc, y11, y19, every=4 * uy)
    chords_over(sc, STRINGS2, CH_Q + CH_A, y13 + 0.05 - ((y13 - y11 - 0.05) % (4 * uy)), y19, 4 * uy, 24,
                bass_ch=CELLO, bass_vel=28)                                                 # 13: strings join
    t = y16
    i = 0
    while t < y19 - 0.1:                                                                    # 16: pizzicato
        sc.note(PIZZ, ["D3", "A3", "F#3", "A3"][i % 4], t, 0.15, 30)
        t += uy
        i += 1
    u19 = (nn - y19 - 0.2) / 16.0                                                           # 19: the question, open
    line(sc, STRINGS, y19 + 0.1, Q, u19, 40, t_end=nn + 0.3, legato=1.0)
    line(sc, BOX, y19 + 0.1, Q, u19, 30, t_end=nn + 0.3)
    chords_over(sc, STRINGS2, CH_Q, y19, nn, 4 * u19, 28, bass_ch=CELLO, bass_vel=32)
    sc.chord(STRINGS2, ["A2", "E3", "A3", "C#4"], nn - 0.6, 0.9, 30)

    # ---- nine notches, one note each; "Nine years." ---------------------------------------------------------------
    nv, cnt, nw = c["never"], c["count"], c["nine_w"]
    scale = ["D5", "E5", "F#5", "G5", "A5", "B5", "C#6", "D6", "E6"]
    for k in range(9):
        tk = cnt + (nw + 0.4 - cnt) * k / 9.4
        sc.note(GLOCK, scale[k], tk, 0.7, 30 + 2 * k)
        sc.note(CELESTA, scale[k], tk, 0.5, 24 + k)
    sc.chord(STRINGS2, ["D3", "A3", "D4"], nn, nw - nn, 26)
    sc.ramp(STRINGS2, 11, nn, nw, 70, 110)
    bloom(sc, nw, ["G3", "B3", "D4", "F#4"], vel=58, low="G1", timp="G2", dur=nv - nw + 0.4, crash=34)
    sc.note(BASS, "G1", nw, nv - nw, 36)

    # ---- "And I never knew." the cello; his envelope; the one he wrote at ten -----------------------------------------
    op, wr, lt = c["opened"], c["wrote"], c["letter"]
    sc.note(CELLO, "E2", nv, op - nv + 0.3, 36)
    sc.chord(STRINGS2, ["E3", "G3", "B3"], nv, op - nv + 0.2, 26)
    sc.note(PIANO, "B4", nv + 0.2, 1.2, 28)
    sc.note(PIANO, "G4", nv + 0.8, 1.2, 26)
    ul = (lt - op - 0.2) / 8.0
    line(sc, BOX, op + 0.1, Q, ul, 34, t_end=lt, last=8)                                     # the music box, slow
    chords_over(sc, STRINGS2, CH_Q[:2], op, lt, 4 * ul, 22, bass_ch=CELLO, bass_vel=26)
    sc.note(CELESTA, "A6", c["env"] + 0.4, 0.6, 26)

    # ---- the letter: tremolo rising... and on "right behind you", silence ---------------------------------------
    bh, tu, sd = c["behind"], c["turn"], c["standing"]
    sc.chord(TREM, ["A3", "D4", "E4"], lt, bh - lt, 26)
    sc.ramp(TREM, 11, lt, bh - 0.05, 60, 118)
    sc.note(CELLO, "A1", lt, bh - lt, 30)
    timp_roll(sc, "A1", bh - 1.4, bh - 0.04, 20, 54, step=0.07)
    sc.note(STRINGS, "A6", bh, tu - bh + 0.3, 22)                                            # one high harmonic
    sc.note(CELESTA, "E7", bh + 0.05, 0.9, 20)
    sc.cc(TREM, 11, 100, bh + 0.3)

    # ---- "I turned around." it breaks: the answer, at last ------------------------------------------------------
    cu, hp, ms = c["cupcake"], c["happy"], c["missed"]
    wh = c["whip"]
    sc.chord(STRINGS2, ["A2", "E3", "A3"], wh, sd - wh, 30)
    sc.ramp(STRINGS2, 11, wh, sd, 50, 110)
    roll(sc, SUS, wh + 0.2, sd - 0.03, 12, 50, step=0.05)
    gliss(sc, sd - 0.35, lo="D3", n=16, step=0.022, vel=46, scale=(0, 2, 4, 7, 9), root="D")
    bloom(sc, sd, ["D4", "F#4", "A4", "D5"], vel=56, low="D1", timp="D2", dur=1.8, crash=40)
    ua = (hp - sd - 0.1) / 16.0
    line(sc, STRINGS, sd + 0.05, A, ua, 46, t_end=hp + 0.4, legato=1.0)
    line(sc, BRASS, sd + 0.05 + 4 * ua, A, ua, 30, t_end=hp + 0.4, first=4, octave=-1, legato=1.0)
    line(sc, BOX, sd + 0.05, A, ua, 34, t_end=hp + 0.4)
    rock(sc, sd + 0.05, ua, CH_A, hp, vel=30, bass_vel=40)
    pedal(sc, sd, hp, every=4 * ua)
    chords_over(sc, STRINGS2, CH_A, sd, hp, 4 * ua, 34, bass_ch=CELLO, bass_vel=38)
    shimmer(sc, c["one"] + 0.1, vel=36)                                                     # one candle

    # ---- "Happy birthday, Ivy." soft; the music box plays Happy Birthday after his line ---------------------------
    nw_, tt = c["new"], c["thirty"]
    sc.chord(STRINGS2, ["D3", "F#3", "A3", "D4"], hp, ms - hp + 0.2, 30)
    sc.note(CELLO, "D2", hp, ms - hp, 32)
    uh = (nw_ - (end("Ivy.", 2) + 0.1)) / 12.0
    line(sc, BOX, end("Ivy.", 2) + 0.1, HB, uh, 34, t_end=nw_ + 0.2)
    chords_over(sc, STRINGS2, [("D2", ["D3", "F#3", "A3"]), ("A1", ["A2", "C#3", "E3"]),
                               ("A1", ["A2", "C#3", "E3"]), ("D2", ["D3", "F#3", "A3"])], ms, nw_, 3 * uh, 26,
                bass_ch=CELLO, bass_vel=30)

    # ---- "So we buried a new one. Open at thirty... together." the answer's last bar on "together." -------------------
    ec = c["endcard"]
    tg = at("together.", 1)
    chords_over(sc, STRINGS2, [("G1", ["G2", "B2", "D3"]), ("A1", ["A2", "C#3", "E3"])], nw_, tt, (tt - nw_) / 2, 30,
                bass_ch=CELLO, bass_vel=34)
    sc.note(HARP, "D5", c["lower"] + 0.3, 1.0, 30)
    sc.note(HARP, "A5", c["lower"] + 0.5, 1.0, 28)
    ue = (tg - tt) / 8.0                                                                      # beats 8..15 land on D
    line(sc, STRINGS, tt, A, ue, 52, first=8, last=12, legato=1.0)
    line(sc, BOX, tt, A, ue, 38, first=8, last=12)
    line(sc, FLUTE, tt, A, ue, 34, first=8, last=12, legato=1.0)
    chords_over(sc, STRINGS2, [("G1", ["G2", "B2", "D3"]), ("A1", ["A2", "C#3", "E3", "G3"])], tt, tg, 2 * ue, 34,
                bass_ch=CELLO, bass_vel=36)
    timp_roll(sc, "A1", tg - 0.8, tg - 0.03, 20, 50, step=0.07)
    bloom(sc, tg, ["D4", "F#4", "A4", "D5"], vel=64, low="D1", timp="D2", dur=dur - tg, crash=42)
    sc.chord(STRINGS2, ["D2", "A2", "F#3", "D4"], tg, dur - tg, 40)
    sc.note(BASS, "D1", tg, dur - tg, 40)
    sc.note(FLUTE, "D5", tg, 2.0, 34)
    sc.chord(GLOCK, ["D6", "F#6", "A6"], tg + 0.3, 2.0, 28)
    sc.chord(PIANO, ["D1", "D2", "A2", "F#3", "A3", "D4"], tg, dur - tg, 40)
    pedal(sc, tg, dur)

    # ---- END CARD: D major held; the music box starts the question again ------------------------------------------
    line(sc, BOX, ec + 0.3, Q, 0.36, 34, t_end=dur - 0.3, last=8)
    sc.ramp(STRINGS, 11, dur - 2.4, dur, 100, 20)
    sc.ramp(STRINGS2, 11, dur - 2.4, dur, 100, 20)
    sc.ramp(BRASS, 11, dur - 2.6, dur, 100, 10)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (behind {bh:.2f}, together {tg:.2f}, end card {ec:.2f}, "
          f"duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
