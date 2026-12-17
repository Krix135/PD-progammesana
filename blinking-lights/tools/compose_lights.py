"""Compose the score for "The Blinking Lights" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

A wintry piano score: lonely in A minor until she answers, warm in C major
after.  Celesta, glockenspiel, music box, harp, strings, a little choir.

THE MORSE IS MUSIC.  Every time his lights switch on, the celesta plays a
note (a dot is a tap, a dash rings), one pitch per letter, so the message
"sings" -- in the hook, the night he starts, the code she reads out, and
the notepad letters, which climb a scale one by one.

TWO THEMES, one shape:

  "are you lonely too?"  E5 C5 D5 E5 A4 | G5 E5 D5 E5      - stops on E, asking
  "yes"                  E5 C5 D5 E5 G5 | A5 G5 E5 C5      - comes home on C

  hook        the Morse ticker over a cold A minor pad; a swell into "read it."
  alone       the lonely theme on the piano, slowly
  across      a celesta twinkle for the string of lights
  ten o'clock pizzicato ticking; a ding on ten
  blinking    the ticker starts; a glock twinkle for "Not twinkling." that
              stops dead; three stabs on the three flashes of "Blinking."
  the code    the five elements as notes over a tremolo
  grandpa     the music box plays the YES theme (she learned to answer
              before anyone asked); a ding on "A, kiddo."
  the letters a pizzicato pulse; every letter on the notepad a step up the
              scale; a held breath, then "Are you lonely too?" lands on a
              low A with the lonely theme
  nobody      one falling note per window going dark
  Dec 23      the key turns to C major: a heartbeat pulse, strings rising
  her answer  -.-- . ... as the YES theme on piano and celesta, one note per
              switch of her lamp; a high suspended chord on "Yes."
  dark        a minor iv for "His lights went dark." -- then nothing
  every bulb  a riser, and the biggest hit of the film in C, choir and
              sleigh bells, the YES theme flying over it on the glockenspiel
  Christmas Eve  quiet again, a question; the music stops for the knock
  Ben         the door opens on a harp and strings; two pings for two mugs;
              the YES theme on the piano under his lines
  the end     her lights answer YES on the celesta while the theme comes home

usage: python3 tools/compose_lights.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "rival", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "secret-santa", "tools"))
import compose_part2 as CP2  # noqa: E402
import compose_santa as CS  # noqa: E402  (programs: choir ooh, horn, music box)
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM  # noqa: E402
from compose_rival import (BRASS, CELLO, CRASH, GLOCK, HARP, KICK, SUS, TRIANGLE, drum, gliss,  # noqa: E402
                           line, roll, sh, timp_roll)

OOH, JINGLE, strum = CS.OOH, CS.JINGLE, CS.strum
CP2.PROGRAMS.update({BOX: 10, OOH: 53, BRASS: 60, CELLO: 42, HARP: 46, GLOCK: 9})

# the two themes (note, beat, length)
TL = [("E5", 0, 1), ("C5", 1, .5), ("D5", 1.5, .5), ("E5", 2, 1), ("A4", 3, 1),
      ("G5", 4, 1), ("E5", 5, .5), ("D5", 5.5, .5), ("E5", 6, 2)]
TY = [("E5", 0, 1), ("C5", 1, .5), ("D5", 1.5, .5), ("E5", 2, 1), ("G5", 3, 1),
      ("A5", 4, 1), ("G5", 5, .5), ("E5", 5.5, .5), ("C5", 6, 2)]
# her answer, -.-- . ... : one note per switch
YES_NOTES = ["E5", "C5", "D5", "E5", "G5", "E5", "D5", "C5"]
# "ARE YOU LONELY TOO": one pitch per letter for the celesta ticker
ASK_NOTES = ["E6", "C6", "D6", "E6", "A5", "C6", "G6", "E6", "D6", "E6", "C6", "D6", "E6", "D6", "B5"]
# the notepad: every letter a step up
CLIMB = ["A4", "B4", "C5", "D5", "E5", "F5", "G5", "A5", "B5", "C6", "D6", "E6", "F6", "G6", "A6"]

AM9 = ("A1", ["G3", "C4", "E4", "B4"])
AM7 = ("A1", ["G3", "A3", "C4", "E4"])
FMA9 = ("F1", ["A3", "C4", "E4", "G4"])
CMA7 = ("C2", ["G3", "B3", "E4", "G4"])
DM9 = ("D2", ["F3", "A3", "C4", "E4"])
E7S = ("E1", ["A3", "B3", "D4", "E4"])
E7 = ("E1", ["G#3", "B3", "D4", "E4"])
CADD9 = ("C2", ["G3", "C4", "D4", "E4"])
GSUS = ("G1", ["G3", "C4", "D4", "F4"])
G6 = ("G1", ["G3", "B3", "D4", "E4"])
FMIN = ("F1", ["G#3", "C4", "F4"])
LONE = [AM9, FMA9, CMA7, E7S]
WARM = [FMA9, CADD9, AM7, G6]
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


def prog(sc, chords, t0, t1, beat, **kw):
    """chords one after another, `beat` seconds each, until t1"""
    t, k = t0, 0
    while t < t1 - 0.05:
        d = min(beat, t1 - t)
        pad(sc, chords[k % len(chords)], t, d, **kw)
        t += beat
        k += 1


def broken(sc, chords, t0, t1, beat, step, vel, ch=PIANO, up=True):
    """a broken-chord accompaniment: root, then the tones, eighth by eighth"""
    t, k = t0, 0
    while t < t1 - 0.05:
        root, tones = chords[k % len(chords)]
        seq = [sh(root, 1)] + (tones if up else tones[::-1]) + tones[1:3]
        j, tt = 0, t
        while tt < min(t + beat, t1) - 0.03:
            sc.note(ch, seq[j % len(seq)], tt, min(step * 3, t1 - tt + 0.3), vel + (6 if j == 0 else 0))
            j += 1
            tt += step
        t += beat
        k += 1


def morse(sc, els, off, t_lo, t_hi, pitch, vel=32, ch=CELESTA, dbl=GLOCK, dvel=16):
    """one note per switch-on: dots tap, dashes ring"""
    for i, e in enumerate(els):
        a, b, li, kind = e[0], e[1], e[2], e[3]
        t = a + off
        if t < t_lo or t >= t_hi:
            continue
        p = pitch(i, li)
        d = max(0.14, (b - a) * 1.15) if kind == "-" else 0.16
        sc.note(ch, p, t, d, vel + (5 if kind == "-" else 0))
        if dbl is not None:
            sc.note(dbl, p, t + 0.005, 0.2, dvel + (3 if kind == "-" else 0))


def morse_loop(sc, loop, t_lo, t_hi, pitch, **kw):
    k = int((t_lo - loop.t0) // loop.period) - 1
    while loop.t0 + k * loop.period < t_hi:
        morse(sc, loop.els, loop.t0 + k * loop.period, t_lo, t_hi, pitch, **kw)
        k += 1


def sparkle(sc, t, vel=36, lo="C6"):
    gliss(sc, t, lo=lo, n=8, step=0.03, vel=vel, scale=PENTA, root="C", ch=GLOCK)
    gliss(sc, t + 0.02, lo=sh(lo, -1), n=10, step=0.03, vel=vel - 8, scale=PENTA, root="C", ch=HARP)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    HOOK, NIGHT, YES_LOOP = ns["HOOK"], ns["NIGHT"], ns["YES_LOOP"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]
    ask = (lambda i, li: ASK_NOTES[li % len(ASK_NOTES)])

    # ---- HOOK: the ticker over a cold pad; a swell into "read it." ---------------------------------------------------
    move, read = c["move"], at("read it.")
    pad(sc, AM9, 0.0, 3.1, strings=24, low=28)
    pad(sc, FMA9, 3.1, read - 3.1, strings=24, low=28)
    sc.chord(PIANO, ["A1", "A2"], 0.0, 3.0, 38)
    morse_loop(sc, HOOK, 0.0, move - 0.3, ask, vel=30, dvel=18)
    gliss(sc, at("message...") + 0.05, lo="E5", n=8, step=0.05, vel=26, scale=PENTA, root="C", ch=HARP)
    sc.ramp(STRINGS, 11, at("and I was") - 0.2, read, 70, 112)
    roll(sc, SUS, at("who could") - 0.3, read - 0.02, 8, 44, step=0.04)
    timp_roll(sc, "E2", read - 0.5, read - 0.03, 18, 52, step=0.05)
    sc.chord(PIANO, ["A0", "A1", "E2"], read, move - read + 0.6, 52)                       # "read it."
    sc.note(TIMP, "A1", read, 1.0, 76)
    drum(sc, KICK, read, 70)
    drum(sc, CRASH, read, 40, 1.6)
    sc.chord(STRINGS, ["A3", "C4", "E4", "B4"], read, move - read + 0.3, 38)
    sc.chord(GLOCK, ["E6", "B6"], read + 0.02, 1.2, 32)
    sc.ramp(STRINGS, 11, move - 0.4, move + 0.3, 112, 60)

    # ---- ALONE: the lonely theme on the piano, slowly -----------------------------------------------------------------
    across = c["across"]
    u = (across - move - 0.5) / 8.0
    sc.cc(STRINGS, 11, 64, move + 0.4)
    line(sc, PIANO, move + 0.15, TL, u, 48, t_end=across - 0.05, legato=1.0)
    for i, chd in enumerate([AM9, FMA9, CMA7, E7S]):
        t_ = move + 0.15 + 2 * u * i
        sc.chord(PIANO, [chd[0], sh(chd[0], 1)], t_, 2 * u, 36)
        strum(sc, PIANO, chd[1][:3], t_ + 0.3, 2 * u - 0.3, 26, gap=0.12)
        pad(sc, chd, t_, 2 * u, strings=26, low=28)
    pedal(sc, move + 0.1, across, every=2 * u)
    sc.note(CELESTA, "E6", at("alone.") + 0.1, 1.2, 22)                                 # "alone."

    # ---- ACROSS THE STREET: a celesta twinkle for the string of lights --------------------------------------------------
    clock = c["clock"]
    pad(sc, FMA9, across, 1.8, strings=30, low=28)
    pad(sc, CMA7, across + 1.8, clock - across - 1.8, strings=30, low=28)
    broken(sc, [FMA9, CMA7], across + 0.05, clock - 0.1, 1.8, 0.3, 24, ch=CELESTA)
    gliss(sc, at("Christmas", 1) + 0.05, lo="C6", n=10, step=0.035, vel=30, scale=PENTA, root="C", ch=GLOCK)
    gliss(sc, at("Christmas", 1) + 0.07, lo="C5", n=10, step=0.035, vel=24, scale=PENTA, root="C", ch=HARP)

    # ---- TEN O'CLOCK: ticking pizzicato; a ding on ten ----------------------------------------------------------------
    ten, start, blink, notw = c["ten"], c["start"], c["blink"], c["notw"]
    t_ = clock + 0.05
    i = 0
    while t_ < ten - 0.1:
        sc.note(PIZZ, "E5" if i % 2 == 0 else "B4", t_, 0.15, 40)
        t_ += 0.4
        i += 1
    sc.chord(STRINGS, ["E4", "A4", "B4"], clock, ten - clock, 30)
    sc.chord(GLOCK, ["A5", "E6"], ten + 0.02, 1.0, 38)
    drum(sc, TRIANGLE, ten + 0.02, 30, 0.8)
    pad(sc, AM9, ten, notw - ten, strings=30, low=30)
    morse_loop(sc, NIGHT, blink, notw, ask, vel=36, dvel=20)

    # ---- NOT TWINKLING: a glock twinkle that stops dead; three stabs on BLINKING ---------------------------------------
    blk = c["blinking"]
    tw = [0.0, 0.11, 0.19, 0.33, 0.41, 0.52, 0.6, 0.74, 0.8]
    for j, d in enumerate(tw):
        sc.note(GLOCK, ["C6", "G6", "E6", "A6", "D6", "G6", "C7", "E6", "A6"][j], notw + 0.12 + d, 0.3, 22)
    sc.chord(STRINGS, ["C4", "E4", "G4", "A4"], notw, blk - notw - 0.2, 26)
    for j, (a, b) in enumerate(ns["BLINKING"]):
        v = 52 + 6 * j
        sc.chord(PIANO, ["A0", "A1", "E2"], a + 0.02, 0.35, v)
        sc.chord(CELESTA, ["A5", "E6"], a + 0.02, 0.3, 40)
        sc.chord(PIZZ, ["A2", "E3", "A3"], a + 0.02, 0.2, v - 6)
        drum(sc, KICK, a + 0.02, 70 + 6 * j)
        if j == 0:
            sc.note(TIMP, "A1", a + 0.02, 0.6, 74)

    # ---- THE CODE: five elements, one note each, over a tremolo ------------------------------------------------------
    code, gpa = c["code"], c["gpa"]
    sc.chord(TREM, ["E4", "A4", "B4"], code, gpa - code, 26)
    sc.cc(TREM, 11, 70, code)
    sc.ramp(TREM, 11, code, gpa - 0.3, 70, 100)
    sc.chord(STRINGS2, ["A1", "E2"], code, gpa - code, 30)
    morse(sc, ns["CODE1"], 0.0, code, gpa, lambda i, li: ["E6", "C6"][li], vel=40, dvel=24)
    sc.ramp(TREM, 11, gpa - 0.3, gpa, 100, 0)

    # ---- GRANDPA: the music box plays the YES theme; "That's an A, kiddo." ---------------------------------------------
    key, kiddo, kiddo_a, pen = c["key"], c["kiddo"], c["kiddo_a"], c["pen"]
    ub = 0.42
    line(sc, BOX, gpa + 0.25, TY, ub, 44, t_end=key)
    line(sc, BOX, kiddo - 0.1, TY, ub, 42, t_end=pen - 0.05)
    sc.chord(BOX, ["C5", "G5"], gpa + 0.25, 1.0, 30)
    for chd, t_, d in ((FMA9, gpa, 1.7), (CADD9, gpa + 1.7, key - gpa - 1.7), (FMA9, key, kiddo - key),
                       (CADD9, kiddo, pen - kiddo)):
        sc.chord(STRINGS, chd[1], t_, d + 0.05, 24)
        sc.note(CELLO, sh(chd[0], 1), t_, d, 26)
    sc.chord(GLOCK, ["A5", "A6"], kiddo_a + 0.02, 1.2, 40)                               # "A"
    drum(sc, TRIANGLE, kiddo_a + 0.02, 34, 1.0)
    sc.chord(HARP, ["A4", "C#5", "E5", "A5"], kiddo_a + 0.04, 1.2, 30)

    # ---- THE PEN: back in A minor; a pulse; the ticker ------------------------------------------------------------------
    dec, reveal = c["dec"], c["reveal"]
    sc.chord(PIANO, ["A1", "A2"], pen, dec - pen, 40)
    pad(sc, AM9, pen, dec - pen, strings=26, low=0)
    morse_loop(sc, NIGHT, pen + 0.2, dec - 0.1, ask, vel=30, dvel=14)
    t_ = pen + 0.6
    while t_ < reveal - 0.45:
        k = (t_ - pen) / (reveal - pen)
        root = "A2" if t_ < dec + 1.4 else ("F2" if t_ < dec + 2.6 else ("C3" if t_ < dec + 3.6 else "E2"))
        sc.note(PIZZ, root, t_, 0.15, 30 + 22 * k)
        sc.note(PIZZ, sh(root, 1), t_ + 0.15, 0.12, 22 + 18 * k)
        t_ += 0.3

    # ---- THE LETTERS: every letter on the notepad a step up ----------------------------------------------------------------
    letter_t = ns["LETTER_T"]
    for j, t_ in enumerate(letter_t):
        nm = CLIMB[j]
        sc.note(GLOCK, nm if j < 10 else sh(nm, -1), t_ + 0.01, 0.5, 30 + j)
        sc.note(CELESTA, nm, t_ + 0.01, 0.5, 30 + j)
    for chd, a, b in ((AM9, dec, dec + 1.4), (FMA9, dec + 1.4, dec + 2.6), (CMA7, dec + 2.6, dec + 3.6),
                      (E7, dec + 3.6, reveal - 0.2)):
        sc.chord(STRINGS, chd[1], a, b - a + 0.05, 34)
        sc.chord(STRINGS2, [sh(chd[0], 1), sh(chd[0], 2)], a, b - a + 0.05, 32)
    sc.ramp(STRINGS, 11, dec, reveal - 0.3, 60, 112)
    sc.ramp(STRINGS2, 11, dec, reveal - 0.3, 60, 110)
    timp_roll(sc, "E2", reveal - 1.1, reveal - 0.32, 18, 64, step=0.05)
    roll(sc, SUS, reveal - 1.2, reveal - 0.3, 8, 50, step=0.04)
    sc.ramp(STRINGS, 11, reveal - 0.3, reveal - 0.22, 112, 0)                            # a held breath
    sc.ramp(STRINGS2, 11, reveal - 0.3, reveal - 0.22, 110, 0)

    # ---- "ARE YOU LONELY TOO?": a low A; the lonely theme ------------------------------------------------------------
    nights, nobody = c["nights"], c["nobody"]
    sc.cc(STRINGS, 11, 96, reveal - 0.05)
    sc.cc(STRINGS2, 11, 96, reveal - 0.05)
    sc.chord(PIANO, ["A0", "A1", "E2", "A2"], reveal, nights - reveal + 0.4, 62)
    sc.note(TIMP, "A1", reveal, 1.2, 84)
    drum(sc, KICK, reveal, 84)
    drum(sc, CRASH, reveal, 46, 2.0)
    sc.chord(STRINGS, ["A3", "C4", "E4", "B4"], reveal, nights - reveal, 48)
    sc.chord(STRINGS2, ["A1", "A2"], reveal, nights - reveal, 44)
    sc.chord(OOH, ["A4", "C5", "E5"], reveal + 0.05, nights - reveal - 0.1, 34)
    sc.ramp(OOH, 11, nights - 0.6, nights, 100, 0)
    ul = 0.44
    line(sc, PIANO, reveal + 0.1, TL, ul, 54, t_end=nobody + 0.3, legato=1.0)
    line(sc, CELESTA, reveal + 0.1, TL, ul, 24, t_end=nights)
    pedal(sc, reveal, nobody, every=2 * ul)
    pad(sc, FMA9, nights, 0.9, strings=36, low=34)
    pad(sc, CMA7, nights + 0.9, nobody - nights - 0.9, strings=36, low=34)
    morse_loop(sc, NIGHT, nights, nobody, ask, vel=26, dvel=12)

    # ---- NOBODY ANSWERED: one falling note per window going dark -----------------------------------------------------------
    grab = c["grab"]
    pad(sc, DM9, nobody, 1.0, strings=32, low=32)
    pad(sc, E7S, nobody + 1.0, grab - nobody - 1.0, strings=28, low=30)
    for j, nm in enumerate(["E5", "D5", "C5", "B4", "A4"]):
        t_ = nobody + 0.2 + (grab - 0.35 - nobody - 0.2) * j / 4
        sc.note(PIANO, nm, t_, 0.9, 44 - 2 * j)
        sc.note(PIANO, sh(nm, -1), t_, 0.9, 30)
    sc.ramp(STRINGS, 11, grab - 0.8, grab, 96, 50)

    # ---- DEC 23: C major; a heartbeat; the strings rise -------------------------------------------------------------------
    answer, switch = c["answer"], c["switch"]
    for chd, a, b in ((CADD9, grab, grab + 1.2), (AM7, grab + 1.2, c["grab_lamp"]),
                      (FMA9, c["grab_lamp"], answer), (GSUS, answer, switch)):
        pad(sc, chd, a, b - a, strings=34, low=34)
    broken(sc, [CADD9, AM7, FMA9, FMA9], grab + 0.05, answer, 1.2, 0.3, 30)
    sc.ramp(STRINGS, 11, grab, switch - 0.1, 50, 108)
    t_ = grab + 0.3
    while t_ < switch - 0.2:                                                               # the heartbeat
        drum(sc, KICK, t_, 46 + 20 * (t_ - grab) / (switch - grab), 0.2)
        drum(sc, KICK, t_ + 0.22, 30 + 14 * (t_ - grab) / (switch - grab), 0.2)
        t_ += 0.9
    sc.chord(TREM, ["G4", "C5", "D5"], answer, switch - answer, 30)
    sc.cc(TREM, 11, 60, answer)
    sc.ramp(TREM, 11, answer, switch, 60, 110)
    timp_roll(sc, "G1", switch - 0.7, switch - 0.03, 16, 56, step=0.05)

    # ---- HER ANSWER: -.-- . ... -- the YES theme, one note per switch of her lamp ------------------------------------------
    hers, yes = c["hers"], c["yes"]
    sc.ramp(TREM, 11, switch, switch + 0.4, 110, 0)
    pad(sc, FMA9, switch, hers - switch, strings=38, low=36, cello=30)
    pad(sc, GSUS, hers, yes - hers, strings=40, low=38, cello=32)
    ans = ns["ANS"]
    for j, e in enumerate(ans):
        a, b, kind = e[0], e[1], e[3]
        nm = YES_NOTES[j]
        sc.note(PIANO, nm, a + 0.01, 0.8 if kind == "-" else 0.45, 58)
        sc.note(PIANO, sh(nm, -1), a + 0.01, 0.8 if kind == "-" else 0.45, 40)
        sc.note(CELESTA, sh(nm, 1), a + 0.01, 0.4, 36)
    sc.ramp(STRINGS, 11, switch, yes, 70, 110)

    # ---- "Yes." -- high and suspended; "His lights went dark." -- the minor iv, then nothing -----------------------------
    dark, went, burst, lit = c["dark"], c["went_dark"], c["burst"], c["lit"]
    ty = at("Yes.")
    sc.chord(STRINGS, ["C5", "D5", "G5", "C6"], ty, dark - ty + 0.3, 50)
    sc.chord(STRINGS2, ["C2", "G2", "C3"], ty, dark - ty + 0.3, 42)
    sc.chord(PIANO, ["C2", "G2", "D4", "G4", "C5"], ty, dark - ty + 0.2, 50)
    sc.chord(GLOCK, ["G6", "C7", "D7"], ty + 0.02, 1.4, 40)
    sc.chord(CELESTA, ["G5", "C6", "D6"], ty + 0.02, 1.2, 34)
    drum(sc, SUS, ty, 40, 1.6)
    drum(sc, TRIANGLE, ty, 38, 1.2)
    sc.chord(OOH, ["G4", "C5", "D5"], ty + 0.05, dark - ty, 36)
    sc.ramp(OOH, 11, dark - 0.3, dark + 0.3, 100, 0)
    sc.chord(STRINGS, ["G#4", "C5", "F5"], dark, went - dark + 0.1, 40)                       # minor iv
    sc.chord(STRINGS2, ["F1", "C2", "F2"], dark, went - dark + 0.1, 38)
    sc.chord(PIANO, ["F1", "F2", "G#3", "C4"], dark, went - dark + 0.1, 42)
    sc.ramp(STRINGS, 11, went - 0.25, went + 0.05, 110, 0)
    sc.ramp(STRINGS2, 11, went - 0.25, went + 0.05, 100, 0)
    sc.note(PIANO, "C1", went, 1.4, 34)                                                     # ...nothing

    # ---- EVERY SINGLE BULB: a riser; the biggest hit; the YES theme flying -------------------------------------------------
    eve = c["eve"]
    sc.cc(STRINGS, 11, 40, burst - 0.05)
    sc.cc(STRINGS2, 11, 40, burst - 0.05)
    sc.chord(STRINGS, ["G3", "D4", "G4", "B4"], burst, lit - burst, 40)
    sc.chord(STRINGS2, ["G1", "G2"], burst, lit - burst, 40)
    sc.ramp(STRINGS, 11, burst, lit - 0.05, 40, 120)
    sc.ramp(STRINGS2, 11, burst, lit - 0.05, 40, 118)
    timp_roll(sc, "G1", burst + 0.2, lit - 0.03, 14, 84, step=0.05)
    roll(sc, SUS, burst, lit - 0.03, 6, 64, step=0.035)
    gliss(sc, lit - 0.62, lo="C4", n=18, step=0.033, vel=34, scale=PENTA, root="C", ch=HARP)
    CS.bells_shake(sc, lit - 0.6, lit - 0.02, 10, 40)
    # HIT
    drum(sc, KICK, lit, 112)
    drum(sc, CRASH, lit, 64, 2.6)
    sc.note(TIMP, "C2", lit, 1.4, 104)
    sc.chord(PIANO, ["C1", "C2", "G2", "E3"], lit, eve - lit + 0.4, 70)
    sc.chord(STRINGS, ["C4", "E4", "G4", "C5"], lit, eve - lit + 0.2, 48)
    sc.chord(STRINGS2, ["C2", "G2", "C3"], lit, eve - lit + 0.2, 54)
    sc.chord(BRASS, ["C3", "G3", "E4", "G4"], lit + 0.02, 0.28, 56)
    sc.chord(OOH, ["G4", "C5", "E5"], lit + 0.04, eve - lit, 28)
    sc.ramp(STRINGS, 11, lit + 0.15, lit + 0.45, 120, 70)
    sc.ramp(STRINGS2, 11, lit + 0.2, lit + 0.6, 118, 86)
    sc.chord(GLOCK, ["C6", "E6", "G6", "C7"], lit + 0.03, 1.6, 48)
    sparkle(sc, lit + 0.05, 44)
    CS.bells_shake(sc, lit, eve - 0.2, 46, 18)
    uy = (eve - lit - 0.2) / 8.0
    line(sc, GLOCK, lit + 0.05, TY, uy, 30, octave=1)
    line(sc, CELESTA, lit + 0.05, TY, uy, 32, octave=1)
    sc.ramp(BRASS, 11, eve - 0.5, eve + 0.1, 100, 0)
    sc.ramp(OOH, 11, eve - 0.6, eve + 0.1, 100, 0)
    sc.ramp(STRINGS, 11, eve - 0.5, eve + 0.1, 70, 50)
    sc.ramp(STRINGS2, 11, eve - 0.5, eve + 0.1, 86, 50)

    # ---- CHRISTMAS EVE: quiet again, a question; nothing for the knock ----------------------------------------------------
    knock, k1, k2, ben = c["knock"], c["knock1"], c["knock2"], c["ben"]
    sc.cc(BRASS, 11, 100, knock)
    sc.cc(OOH, 11, 100, knock)
    pad(sc, AM7, eve, 1.3, strings=30, low=30)
    pad(sc, FMA9, eve + 1.3, 1.0, strings=30, low=30)
    pad(sc, E7S, eve + 2.3, knock - eve - 2.3 + 0.4, strings=28, low=28)
    for j, nm in enumerate(["E6", "C6", "D6", "E6", "A5"]):                          # the question, on celesta
        sc.note(CELESTA, nm, eve + 0.15 + 0.45 * j, 0.4, 30)
    sc.note(PIANO, "E5", at("dark.", 1) + 0.05, 1.0, 36)
    sc.note(PIANO, "B4", at("dark.", 1) + 0.05, 1.0, 30)
    sc.ramp(STRINGS, 11, knock - 0.2, knock + 0.4, 50, 0)
    sc.ramp(STRINGS2, 11, knock - 0.2, knock + 0.4, 50, 0)
    sc.note(PIZZ, "E4", k2 + 0.5, 0.2, 44)                                                    # who...?
    sc.note(PIZZ, "B4", k2 + 0.72, 0.3, 48)

    # ---- BEN: the door opens on harp and strings; two pings for two mugs --------------------------------------------------
    talk, offer, name, learned, thisyear = c["talk"], c["offer"], c["name"], c["learned"], c["thisyear"]
    op = c["open"]
    sc.cc(STRINGS, 11, 60, op - 0.05)
    sc.cc(STRINGS2, 11, 60, op - 0.05)
    gliss(sc, op, lo="C4", n=16, step=0.035, vel=34, scale=PENTA, root="C", ch=HARP)
    pad(sc, FMA9, op, 1.2, strings=44, low=40, cello=36)
    pad(sc, CADD9, op + 1.2, talk - op - 1.2, strings=42, low=38, cello=34)
    sc.ramp(STRINGS, 11, op, op + 0.8, 60, 100)
    sc.ramp(STRINGS2, 11, op, op + 0.8, 60, 100)
    sc.chord(CELESTA, ["C6", "G6"], op + 0.6, 0.8, 30)
    t2 = at("two") + 0.02
    sc.note(GLOCK, "E6", t2, 0.6, 40)                                                       # two
    sc.note(GLOCK, "G6", at("chocolates.") + 0.1, 0.8, 42)                                 # hot chocolates
    drum(sc, TRIANGLE, at("chocolates.") + 0.1, 30, 0.8)

    # ---- HIS LINES: the YES theme on the piano; "You're the first one who answered." ----------------------------------------
    bt = 0.3
    broken(sc, [FMA9, CADD9, AM7, G6], talk, offer, 4 * bt * 1.0, bt, 28)
    pad(sc, FMA9, talk, 1.2, strings=34, low=32)
    pad(sc, CADD9, talk + 1.2, 1.2, strings=34, low=32)
    pad(sc, AM7, talk + 2.4, offer - talk - 2.4, strings=34, low=32)
    line(sc, PIANO, talk + 0.05, TY, 0.36, 44, t_end=offer - 0.05)
    tc = at("Christmases.")
    sc.note(GLOCK, "C6", at("two", 1) + 0.02, 0.5, 30)
    sc.note(GLOCK, "E6", tc + 0.02, 0.6, 32)
    pad(sc, FMA9, offer, 0.9, strings=40, low=36, cello=32)
    pad(sc, G6, offer + 0.9, name - offer - 0.9, strings=42, low=38, cello=34)
    broken(sc, [FMA9, G6], offer, name - 0.05, 0.9, bt, 30)
    sc.ramp(STRINGS, 11, offer, at("answered.", 2) + 0.2, 70, 112)
    sparkle(sc, at("answered.", 2) + 0.05, 34)

    # ---- HIS NAME IS BEN; HE LEARNED MORSE CODE JUST TO ASK --------------------------------------------------------------
    pad(sc, CADD9, name, learned - name, strings=44, low=40, cello=36, pno=40)
    sc.ramp(STRINGS, 11, name, name + 0.4, 112, 90)
    sc.chord(GLOCK, ["C6", "G6"], at("Ben.") + 0.02, 1.0, 36)
    drum(sc, TRIANGLE, at("Ben.") + 0.02, 32, 1.0)
    pad(sc, AM7, learned, 0.9, strings=44, low=42, cello=38)
    pad(sc, FMA9, learned + 0.9, 0.9, strings=46, low=42, cello=40)
    pad(sc, GSUS, learned + 1.8, thisyear - learned - 1.8, strings=48, low=44, cello=42)
    line(sc, PIANO, learned + 0.05, TY, 0.27, 50, first=4, t_end=thisyear)
    sc.ramp(STRINGS, 11, learned, thisyear - 0.1, 80, 104)
    sc.chord(BRASS, ["F3", "C4"], learned + 0.9, 0.9, 26)
    sc.chord(BRASS, ["G3", "D4"], learned + 1.8, thisyear - learned - 1.8, 28)
    timp_roll(sc, "G1", thisyear - 0.6, thisyear - 0.03, 18, 60, step=0.05)
    sc.ramp(BRASS, 11, thisyear - 0.2, thisyear + 0.6, 100, 0)

    # ---- THIS YEAR: her lights answer YES on the celesta; the theme comes home ---------------------------------------------
    word, ec = c["word"], c["endcard"]
    sc.cc(BRASS, 11, 100, ec)
    sc.chord(STRINGS, ["C4", "E4", "G4", "D5"], thisyear, word - thisyear, 46)
    sc.ramp(STRINGS, 11, thisyear, thisyear + 0.6, 118, 84)
    sc.chord(STRINGS2, ["C2", "G2"], thisyear, word - thisyear, 40)
    drum(sc, CRASH, thisyear, 34, 1.8)
    sc.note(TIMP, "C2", thisyear, 0.8, 64)
    pad(sc, CADD9, thisyear, 1.4, strings=0, low=0, cello=34)
    pad(sc, FMA9, thisyear + 1.4, 1.4, strings=0, low=0, cello=34)
    pad(sc, CADD9, thisyear + 2.8, word - thisyear - 2.8, strings=0, low=0, cello=34)
    broken(sc, [CADD9, FMA9, CADD9], thisyear + 0.05, word, 1.4, 0.35, 28)
    yesp = (lambda i, li: sh(YES_NOTES[i % 8], 1))
    morse_loop(sc, YES_LOOP, YES_LOOP.t0 - 0.01, dur - 0.6, yesp, vel=44, dvel=26)
    # "one word." -- home
    hit_t = word
    drum(sc, KICK, hit_t, 80)
    drum(sc, CRASH, hit_t, 50, 2.4)
    sc.note(TIMP, "C2", hit_t, 1.2, 80)
    sc.chord(PIANO, ["C1", "C2", "G2", "E3", "D4"], hit_t, dur - hit_t, 54)
    sc.chord(STRINGS, ["C4", "E4", "G4", "D5", "E5"], hit_t, dur - hit_t, 52)
    sc.chord(STRINGS2, ["C2", "G2", "C3"], hit_t, dur - hit_t, 46)
    sc.chord(OOH, ["E4", "G4", "C5"], hit_t + 0.05, dur - hit_t - 0.4, 40)
    sc.chord(BRASS, ["C3", "G3", "E4"], hit_t + 0.03, 2.2, 38)
    sparkle(sc, hit_t + 0.05, 36)
    CS.bells_shake(sc, hit_t, hit_t + 1.4, 34, 10)
    pedal(sc, hit_t, dur)
    line(sc, PIANO, ec + 0.2, TY, 0.36, 40, first=4)
    sc.ramp(BRASS, 11, hit_t + 0.8, hit_t + 2.2, 100, 0)
    sc.ramp(STRINGS, 11, dur - 2.6, dur, 84, 16)
    sc.ramp(STRINGS2, 11, dur - 2.6, dur, 100, 16)
    sc.ramp(OOH, 11, dur - 2.6, dur - 0.3, 100, 0)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (read {read:.2f}, reveal {reveal:.2f}, yes {ty:.2f}, "
          f"lit {lit:.2f}, open {op:.2f}, word {word:.2f}, duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
