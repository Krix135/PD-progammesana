"""Compose the score for "The Last Bus" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues
in toon_edit.py).

The film has its own theme: a slow late-night tune in D minor / F major,
on an electric piano over a soft bass and a shaker, like the rhythm of a bus
at night.  It is asked as a question (D minor - B flat - F - C) while he says
nothing for 212 nights, and answered (B flat - C - F) when she is waiting
under the streetlight.  Both notes are read to the same tune on the music
box: they say the same thing.

  hook        a celesta figure in D minor over a low D, a swell into the
              groove on "For seven months"
  the bus     the theme (the question) on the electric piano, bass and
              shaker under it, a glockenspiel ping on "eleven forty" and on
              each montage cut as the NIGHT counter rolls to 212
  "never"     everything stops: one low B flat
  noticing    the answer on the piano, tender, with a harp; celesta for the
              stars on the window, a chime for "goodnight"
  the job     the music thins to a cello and a pizzicato clock ticking
              through "Tomorrow, I'd be gone"
  his note    a harp rising on "So I wrote her a note"; the theme on the
              music box as it is read; eleven glockenspiel notes climbing with
              the TRY counter
  tonight     a low pedal, a heartbeat on the timpani speeding up, tremolo
              strings climbing as he stands... cut to silence; a harp
              glissando as she turns round first
  her note    the same tune on the music box and piano - and the full F major
              chord, timpani and cymbal, on "It was my note"
  the doors   staccato pizzicato and a ticking hi-hat; a timpani roll under
              "Well? Go on, son"... the jump: a glissando and a crash
  waiting     the answer, the whole band, under the streetlight; a ping for
              TRY #12, a wink on the celesta
  after       "I still moved": the piano alone; a harp for "a year later",
              and the theme comes home in F for the same row, closing on F

usage: python3 tools/compose_bus.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM, seq  # noqa: E402

EP, DRUM, BASS, HARP, GLOCK, CELLO = 8, 9, 10, 11, 12, 13     # (channel 9 is the GM drum kit)
CP2.PROGRAMS.update({EP: 4, BASS: 32, HARP: 46, GLOCK: 9, CELLO: 42})
SHAKER, HAT, TRIANGLE, CRASH, SUS, RIM = 82, 42, 81, 49, 57, 37

# the theme: phrases of four 4/4 bars (16 beats); chords (bass, tones) per bar
THEME = {
    # the question
    "Q": ([("A4", 0, 1), ("D5", 1, 1), ("E5", 2, 1), ("F5", 3, 1),
           ("F5", 4, 1.5), ("E5", 5.5, 0.5), ("D5", 6, 1), ("C5", 7, 1),
           ("C5", 8, 1.5), ("A4", 9.5, 0.5), ("C5", 10, 1), ("F5", 11, 1),
           ("E5", 12, 3), ("C5", 15, 1)],
          [("D2", ["D3", "F3", "A3", "E4"]), ("A#1", ["A#2", "D3", "F3", "C4"]), ("F2", ["F3", "A3", "C4", "G4"]),
           ("C2", ["C3", "E3", "G3", "D4"])]),
    # the answer, home in F
    "R": ([("D5", 0, 1), ("F5", 1, 1), ("A#5", 2, 1.5), ("A5", 3.5, 0.5),
           ("G5", 4, 1.5), ("F5", 5.5, 0.5), ("E5", 6, 1), ("C5", 7, 1),
           ("F5", 8, 2), ("A5", 10, 1), ("G5", 11, 1),
           ("F5", 12, 4)],
          [("A#1", ["A#2", "D3", "F3", "C4"]), ("C2", ["C3", "E3", "G3", "D4"]), ("F2", ["F3", "A3", "C4", "E4"]),
           ("F2", ["F3", "A3", "C4", "G4"])]),
}


def up(name, k=1):
    return name[:-1] + str(int(name[-1]) + k)


def melody(sc, ch, t0, beat, ph, vel, t_end=1e9, octave=0, first=0, last=16):
    for n, b, d in THEME[ph][0]:
        if b < first or b >= last:
            continue
        t = t0 + (b - first) * beat
        if t >= t_end - 0.05:
            break
        sc.note(ch, up(n, octave) if octave else n, t, min(d * beat * 0.95, t_end - t + 0.5), vel)


def ride(sc, t0, beat, ph, t_end=1e9, first_bar=0, bars=4, ep=30, bass=46, shaker=18, strings=0, hat=0):
    """the bus's groove: bass on one and three, the electric piano on one,
    the and of two, and four; a shaker on the eighths"""
    for i in range(first_bar, first_bar + bars):
        b, tones = THEME[ph][1][i]
        tb = t0 + (i - first_bar) * 4 * beat
        if tb >= t_end - 0.05:
            break
        span = min(4 * beat, t_end - tb)
        if bass:
            sc.note(BASS, b, tb, min(1.9 * beat, span), bass)
            if tb + 2 * beat < t_end - 0.05:
                sc.note(BASS, up(b) if i % 2 else b, tb + 2 * beat, min(1.8 * beat, t_end - tb - 2 * beat), bass - 6)
        if ep:
            for k, (o, d, v) in enumerate(((0, 1.4, 0), (1.5, 0.45, -6), (3, 0.8, -3))):
                tk = tb + o * beat
                if tk < t_end - 0.05:
                    sc.chord(EP, tones, tk, d * beat, ep + v)
        if strings:
            sc.chord(STRINGS, [b, up(b)], tb, span + 0.05, strings)
            sc.note(STRINGS2, up(tones[-1]), tb, span + 0.05, strings - 6)
        for j in range(8):
            tk = tb + j * beat / 2
            if tk >= t_end - 0.05:
                break
            if shaker:
                drum(sc, SHAKER, tk, shaker + (6 if j % 2 else 0), 0.1)
            if hat and j % 2 == 1:
                drum(sc, HAT, tk, hat, 0.1)


def gliss(sc, t0, lo="F3", n=16, step=0.045, vel=54, scale=(0, 2, 4, 5, 7, 9, 11), root="F", ch=HARP):
    base = CP2.nn(lo)
    r = CP2.N[root]
    notes, p = [], base
    while len(notes) < n:
        if (p - r) % 12 in scale:
            notes.append(p)
        p += 1
    for i, m in enumerate(notes):
        sc.note(ch, m, t0 + i * step, 2.5, vel + i)


def drum(sc, note, t, vel, dur=0.3):
    sc.note(DRUM, note, t, dur, int(max(1, min(127, vel))))


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: "I had one night left to tell her..." ---------------------------------------------
    sv = c["seven"]
    sc.note(PIANO, "D1", 0.0, sv, 50)
    sc.note(PIANO, "D2", 0.0, sv, 44)
    sc.chord(STRINGS2, ["D2", "A2", "D3"], 0.0, sv + 0.3, 36)
    sc.ramp(STRINGS2, 11, 0.0, sv, 60, 112)
    arp(sc, CELESTA, ["D5", "F5", "A5", "E5", "F5", "A5"], 0.05, sv, 0.2, 32, ring=3, accent_every=6)
    sc.note(GLOCK, "A6", at("one") + 0.02, 1.2, 46)
    seq(sc, EP, 0.5, [("A4", 0, 1), ("D5", 1, 1), ("E5", 2, 1), ("F5", 3, 2)], unit=0.3, vel=34)
    pedal(sc, 0.0, sv)
    drum(sc, SUS, sv - 1.0, 20, 1.0)
    for k in range(7):
        drum(sc, SUS, sv - 0.84 + k * 0.12, 16 + 4 * k, 0.2)

    # ---- THE BUS: the question ------------------------------------------------------------------
    ni, nv = c["nights"], c["never"]
    Br = (ni - sv) / 16.0
    ride(sc, sv, Br, "Q", ep=30, bass=46, shaker=16)
    melody(sc, EP, sv, Br, "Q", 38, octave=1)
    melody(sc, CELESTA, sv + 8 * Br, Br, "Q", 22, octave=1, first=8)
    sc.chord(STRINGS2, ["D4", "A4"], sv, 8 * Br, 22)
    sc.chord(STRINGS2, ["C4", "G4"], sv + 8 * Br, 8 * Br, 24)
    drum(sc, CRASH, sv, 26, 2.0)
    sc.note(GLOCK, "C6", c["eleven"] + 0.08, 0.8, 42)
    sc.note(GLOCK, "F6", c["eleven"] + 0.3, 1.0, 38)
    for k in ("third", "window", "book"):
        sc.note(CELESTA, "A6", c[k] + 0.05, 0.6, 26)
    # the montage: four nights, a ping on each cut as the counter rolls
    q = (nv - ni) / 4
    for k, (n_, ch_) in enumerate((("A5", ["D3", "F3", "A3"]), ("C6", ["A#2", "D3", "F3"]),
                                   ("D6", ["F3", "A3", "C4"]), ("F6", ["C3", "E3", "G3"]))):
        tk = ni + k * q
        sc.note(GLOCK, n_, tk + 0.02, 0.7, 44 + 3 * k)
        sc.chord(EP, ch_, tk, q * 0.9, 32)
        sc.note(BASS, ["D2", "A#1", "F2", "C2"][k], tk, q * 0.9, 46)
        for j in range(4):
            drum(sc, SHAKER, tk + j * q / 4, 18 + 3 * j, 0.1)
    sc.ramp(STRINGS2, 11, ni, nv, 100, 114)
    sc.chord(STRINGS2, ["C4", "E4", "G4"], ni, nv - ni, 30)

    # ---- "...and I never said a word." - everything stops --------------------------------------
    no = c["noticed"]
    sc.note(STRINGS, "A#1", nv, no - nv + 0.3, 34)
    sc.note(PIANO, "A#1", nv, no - nv, 40)
    sc.note(PIANO, "D4", at("word") + 0.1, 1.2, 26)
    sc.note(PIANO, "F4", at("word") + 0.45, 1.0, 22)
    pedal(sc, nv, no)

    # ---- NOTICING: the answer, tender ---------------------------------------------------------
    jb = c["job"]
    Bn = (jb - no) / 12.0
    melody(sc, PIANO, no, Bn, "R", 40, last=12)
    for i in range(3):
        b, tones = THEME["R"][1][i]
        tb = no + 4 * i * Bn
        sc.note(PIANO, b, tb, 4 * Bn, 34)
        arp(sc, HARP, tones + [up(tones[0])], tb, tb + 4 * Bn, Bn / 2, 28, ring=4)
        sc.chord(STRINGS2, [tones[1], tones[2]], tb, 4 * Bn + 0.05, 24)
    pedal(sc, no, jb, 4 * Bn)
    st_ = c["stars"]
    for k, n_ in enumerate(["C7", "A6", "F6", "D7", "C7"]):
        sc.note(CELESTA, n_, st_ + 0.25 + k * 0.33, 0.6, 26 + (6 if k == 4 else 0))
    sc.chord(GLOCK, ["C6", "F6"], at("goodnight") + 0.05, 1.2, 40)

    # ---- THE JOB: the music thins; a clock ---------------------------------------------------------
    wr = c["wrote"]
    sc.note(CELLO, "D2", jb, wr - jb + 0.2, 50)
    sc.ramp(CELLO, 11, jb, wr, 90, 110)
    sc.chord(PIANO, ["D2", "A2", "F3"], jb + 0.05, 1.6, 38)
    sc.chord(PIANO, ["A#1", "F2", "D3"], c["city"] + 0.05, 1.6, 36)
    sc.chord(PIANO, ["G1", "D2", "A#2"], c["tomorrow"] + 0.05, wr - c["tomorrow"], 38)
    sc.chord(STRINGS2, ["D3", "A3"], jb, wr - jb, 22)
    t, i = c["tomorrow"], 0
    while t < wr - 0.1:                            # tick... tock
        sc.note(PIZZ, "A4" if i % 2 == 0 else "D4", t, 0.15, 34 + (4 if i % 2 == 0 else 0))
        t += 0.5
        i += 1
    sc.note(TIMP, "D2", end("gone") + 0.05, 1.4, 66)
    pedal(sc, jb, wr)

    # ---- HIS NOTE ------------------------------------------------------------------------------------
    h1, tr, sp = c["hi1"], c["tries"], c["stop"]
    gliss(sc, wr + 0.1, "F3", n=12, step=0.06, vel=40)
    sc.chord(STRINGS2, ["F3", "C4", "A4"], wr, h1 - wr, 26)
    sc.chord(PIANO, ["F2", "C3", "A3"], wr + 0.1, h1 - wr, 32)
    Bh = (tr - h1) / 8.0
    melody(sc, BOX, h1, Bh, "Q", 40, last=8, octave=1)
    melody(sc, EP, h1, Bh, "Q", 24, last=8)
    sc.chord(STRINGS2, ["D3", "A3", "F4"], h1, 4 * Bh, 26)
    sc.chord(STRINGS2, ["A#2", "F3", "D4"], h1 + 4 * Bh, 4 * Bh, 26)
    sc.note(BASS, "D2", h1, 4 * Bh, 36)
    sc.note(BASS, "A#1", h1 + 4 * Bh, 4 * Bh, 36)
    pedal(sc, h1, tr)
    # "It took me eleven tries." - the counter climbs, a note a try
    r0, r1 = tr + 0.05, sp - 0.3
    climb = ["F5", "G5", "A5", "A#5", "C6", "D6", "E6", "F6", "G6", "A6", "A#6"]
    for k, n_ in enumerate(climb):
        tk = r0 + k / 10 * (r1 - r0)
        sc.note(GLOCK, n_, tk + 0.01, 0.4, 34 + 2 * k)
        sc.note(PIZZ, n_[:-1] + "3", tk, 0.2, 30 + k)
    sc.chord(PIZZ, ["C3", "C4"], sp - 0.3, 0.3, 50)

    # ---- TONIGHT: her stop; he stands; she turns ----------------------------------------------------------
    hd, sd_, tu, tn, pr = c["hands"], c["stood"], c["turned"], c["turn"], c["pressed"]
    sc.note(STRINGS, "D1", sp, tu - sp, 44)
    sc.note(PIANO, "D1", sp, tu - sp, 46)
    sc.ramp(STRINGS, 11, sp, tu, 70, 120)
    t, k = sp + 0.15, 0.0
    while t < tu - 0.15:                           # a heartbeat, speeding up
        k = (t - sp) / (tu - sp)
        sc.note(TIMP, "D2", t, 0.2, 48 + 30 * k)
        sc.note(TIMP, "D2", t + 0.18, 0.2, 34 + 24 * k)
        t += 0.85 - 0.45 * k
    for j, n_ in enumerate(["D4", "D#4", "E4", "F4", "F#4", "G4", "G#4", "A4"]):
        tk = hd + j * (tu - hd) / 8
        sc.chord(TREM, [n_, up(n_)], tk, (tu - hd) / 8 + 0.02, 34 + 5 * j)
    sc.ramp(TREM, 11, hd, tu, 50, 112)
    sc.cc(TREM, 11, 0, tu + 0.01)
    sc.cc(STRINGS, 11, 0, tu + 0.01)
    sc.chord(PIANO, ["D2", "A2", "D3"], sp - 0.02 + (c["reqd"] - sp), 0.5, 40)
    # ...and she turned around first: the harp, and the stillness after
    sc.cc(STRINGS, 11, 96, tn - 0.05)
    gliss(sc, tn - 0.05, "A#3", n=14, step=0.04, vel=50, root="F")
    sc.chord(STRINGS2, ["A#3", "D4", "F4", "A4"], tn + 0.4, pr - tn, 34)
    sc.chord(CELESTA, ["D6", "F6", "A6"], tn + 0.5, 1.4, 30)
    sc.note(PIANO, "A#1", tn + 0.4, pr - tn - 0.4, 34)

    # ---- SHE PRESSED A NOTE INTO MY HAND... AND GOT OFF --------------------------------------------------
    go, h2 = c["gotoff"], c["hi2"]
    sc.chord(PIANO, ["A#1", "F2", "D3", "A3"], pr, go - pr, 38)
    seq(sc, CELESTA, pr + 0.4, [("F6", 0, 1), ("E6", 1, 1), ("D6", 2, 1), ("A5", 3, 2)], unit=0.32, vel=30)
    sc.chord(STRINGS2, ["C3", "G3", "D4"], go, h2 - go + 0.1, 28)
    sc.chord(PIANO, ["C2", "G2", "D3"], go, h2 - go, 34)
    pedal(sc, pr, h2)

    # ---- HER NOTE: the same tune --------------------------------------------------------------------------
    mn, rv, dr = c["mynote"], c["reveal"], c["doors"]
    Bh2 = (rv - 0.1 - h2) / 8.0
    melody(sc, BOX, h2, Bh2, "Q", 42, last=8, octave=1)
    melody(sc, PIANO, h2, Bh2, "Q", 34, last=8)
    sc.chord(STRINGS2, ["D3", "A3", "F4"], h2, 4 * Bh2, 28)
    sc.chord(STRINGS2, ["A#2", "F3", "D4"], h2 + 4 * Bh2, 4 * Bh2, 30)
    sc.note(BASS, "D2", h2, 4 * Bh2, 38)
    sc.note(BASS, "A#1", h2 + 4 * Bh2, 4 * Bh2, 38)
    sc.ramp(STRINGS2, 11, h2 + 4 * Bh2, rv, 100, 124)
    for k in range(8):                     # a cymbal swelling into the reveal
        drum(sc, SUS, rv - 0.95 + k * 0.12, 16 + 4 * k, 0.2)
    pedal(sc, h2, rv - 0.05, 4 * Bh2)
    # "It was my note." - F major, everything
    sc.chord(PIANO, ["F1", "F2", "C3", "F3", "A3", "C4", "F4"], rv, dr - rv, 60)
    sc.chord(STRINGS, ["F2", "C3", "F3", "A3", "C4"], rv, dr - rv + 0.1, 48)
    sc.chord(STRINGS2, ["A4", "C5", "F5"], rv, dr - rv + 0.1, 44)
    sc.note(TIMP, "F2", rv, 2.0, 100)
    sc.note(TIMP, "C2", rv + 0.7, 1.0, 66)
    drum(sc, CRASH, rv, 50, 3.0)
    sc.chord(GLOCK, ["F6", "C7"], rv + 0.02, 2.0, 58)
    sc.chord(EP, ["F4", "A4", "C5", "E5"], rv, 2.0, 44)
    sc.note(BASS, "F1", rv, dr - rv, 56)
    sc.ramp(STRINGS, 11, rv + 0.6, dr, 110, 76)
    seq(sc, CELESTA, at("Almost") + 0.1, [("C6", 0, 1), ("F6", 1, 1), ("A6", 2, 1), ("C7", 3, 2)], unit=0.2, vel=32)
    pedal(sc, rv, dr)

    # ---- THE DOORS WERE CLOSING ----------------------------------------------------------------------------
    wl, gn, jm, lp_, wt = c["well"], c["goon"], c["jumped"], c["leap"], c["waiting"]
    sc.cc(STRINGS, 11, 100, dr)
    t, i = dr, 0
    while t < wl - 0.05:
        sc.note(PIZZ, ["C3", "C4", "G3", "C4"][i % 4], t, 0.12, 50 + (8 if i % 4 == 0 else 0))
        drum(sc, HAT, t, 30 + (10 if i % 2 else 0), 0.1)
        t += 0.19
        i += 1
    sc.chord(TREM, ["G3", "C4", "E4"], dr, wl - dr, 46)
    sc.cc(TREM, 11, 100, dr)
    sc.note(BASS, "C2", dr, wl - dr, 50)
    # "Well? Go on, son." - holding the breath; a timpani roll into the jump
    sc.chord(TREM, ["G3", "C4", "F4"], wl, lp_ - wl, 38)
    sc.ramp(TREM, 11, wl, lp_, 60, 108)
    sc.note(STRINGS, "C2", wl, lp_ - wl + 0.1, 40)
    sc.ramp(STRINGS, 11, wl, lp_, 70, 116)
    sc.note(CELLO, "G2", gn, lp_ - gn, 46)
    t = gn + 0.3
    while t < lp_ - 0.05:
        k = (t - gn) / (lp_ - gn)
        sc.note(TIMP, "C2", t, 0.1, 28 + 44 * k)
        t += 0.11 - 0.05 * k
    sc.cc(TREM, 11, 0, lp_ + 0.02)
    # the leap: a glissando and a crash, and a breath before she is there
    ld = max(lp_ + 0.4, end("jumped") + 0.05)     # the landing, just after the word
    gliss(sc, ld - 0.7, "C3", n=20, step=0.035, vel=56)
    drum(sc, CRASH, ld, 54, 3.0)
    sc.note(TIMP, "C2", ld, 1.2, 88)
    sc.chord(STRINGS2, ["C4", "E4", "G4", "C5"], ld, wt - ld + 0.1, 46)
    sc.chord(PIANO, ["C2", "G2", "E3", "C4"], ld, wt - ld, 50)

    # ---- UNDER THE STREETLIGHT: the answer -------------------------------------------------------------------
    hs, tns, wk, mv = c["hers"], c["turns"], c["wink"], c["moved"]
    Bw = 0.5
    ride(sc, wt, Bw, "R", ep=34, bass=50, shaker=20, strings=40, t_end=mv)
    melody(sc, PIANO, wt, Bw, "R", 50, octave=1, t_end=mv)
    melody(sc, STRINGS2, wt, Bw, "R", 46, t_end=mv)
    sc.note(TIMP, "A#1", wt, 1.2, 70)
    drum(sc, CRASH, wt, 34, 2.0)
    sc.ramp(STRINGS, 11, wt, wt + 4, 90, 108)
    pedal(sc, wt, mv - 0.05, 4 * Bw)
    # "Took you long enough." - a little button
    bt = end("long enough") + 0.08
    sc.note(PIZZ, "G3", bt, 0.15, 56)
    sc.note(PIZZ, "C4", bt + 0.18, 0.2, 60)
    # TRY #12, the twelfth note on the climb; a wink
    sc.note(GLOCK, "C7", hs + 0.45, 1.2, 52)
    seq(sc, CELESTA, hs + 0.6, [("F6", 0, 1), ("A6", 1, 1), ("C7", 2, 2)], unit=0.12, vel=34)
    sc.note(CELESTA, "E7", wk, 0.3, 40)
    sc.note(CELESTA, "C7", wk + 0.14, 0.6, 34)
    drum(sc, TRIANGLE, wk + 0.02, 36, 1.0)

    # ---- AFTER: "I still moved." ... "so did she." ---------------------------------------------------------------
    yr, so, nw = c["year"], c["sodid"], c["now"]
    sc.cc(STRINGS, 11, 70, mv)
    sc.chord(PIANO, ["A#1", "F2", "C3", "D3"], mv + 0.05, yr - mv, 40)
    sc.chord(STRINGS2, ["D3", "F3", "C4"], mv, yr - mv + 0.1, 24)
    sc.note(PIANO, "A4", at("still") + 0.3, 1.0, 26)
    arp(sc, HARP, ["C3", "G3", "C4", "E4", "G4", "C5"], yr, so, 0.16, 32, ring=4)
    sc.chord(STRINGS2, ["C3", "G3", "E4"], yr, so - yr, 28)
    sc.note(PIANO, "C2", yr, so - yr, 36)
    sc.chord(GLOCK, ["E6", "G6"], so + 0.05, 1.2, 40)
    sc.chord(STRINGS2, ["E3", "C4", "G4", "A#4"], so, nw - so + 0.05, 36)
    sc.ramp(STRINGS2, 11, so, nw, 90, 118)
    sc.chord(PIANO, ["C2", "G2", "E3", "A#3"], so + 0.05, nw - so, 40)
    drum(sc, TRIANGLE, so + 0.05, 28, 1.0)
    gliss(sc, nw - 0.5, "F3", n=12, step=0.04, vel=48)

    # ---- NOW: the same row - the theme comes home ------------------------------------------------------------------
    ec = c["endcard"]
    Bf = (ec - nw) / 8.0
    sc.cc(STRINGS, 11, 104, nw)
    sc.cc(STRINGS2, 11, 104, nw)
    ride(sc, nw, Bf, "R", ep=36, bass=52, shaker=20, strings=44, bars=3)
    melody(sc, BOX, nw, Bf, "R", 46, octave=1, last=12)
    melody(sc, PIANO, nw, Bf, "R", 48, octave=1, last=12)
    melody(sc, STRINGS2, nw, Bf, "R", 50, last=12)
    sc.note(TIMP, "A#1", nw, 1.2, 66)
    drum(sc, CRASH, nw, 30, 2.0)
    pedal(sc, nw, ec, 4 * Bf)
    for k, n_ in enumerate(["C7", "A6", "F6", "A6", "C7", "F7"]):      # the two little figures on the glass
        sc.note(CELESTA, n_, c["samerow"] + 0.3 + k * 0.22, 0.5, 24 + 2 * k)
    # the end card: F, held, the music box on top
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "C4", "F4"], ec, dur - ec, 52)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4"], ec, dur - ec, 48)
    sc.chord(STRINGS2, ["A4", "C5", "F5"], ec, dur - ec, 42)
    sc.chord(EP, ["F3", "A3", "C4", "E4", "G4"], ec, 3.0, 34)
    sc.note(BASS, "F1", ec, dur - ec, 46)
    sc.note(TIMP, "F2", ec, 1.6, 72)
    drum(sc, SUS, ec, 30, 2.5)
    seq(sc, BOX, ec + 0.3, [("C6", 0, 1), ("A5", 1, 1), ("F5", 2, 1), ("G5", 3, 1), ("F5", 4, 3)], unit=0.42, vel=40)
    sc.chord(GLOCK, ["F6", "A6", "C7"], ec + 2.6, 2.0, 30)
    sc.ramp(STRINGS, 11, dur - 2.4, dur, 104, 20)
    sc.ramp(STRINGS2, 11, dur - 2.4, dur, 104, 20)
    pedal(sc, ec, dur)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (reveal {rv:.2f}, end card {ec:.2f}, duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
