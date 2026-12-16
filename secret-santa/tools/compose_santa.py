"""Compose the score for "The Secret Santa" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

A festive lo-fi song in D: celesta and glockenspiel, sleigh bells, a warm
electric piano, round bass, pizzicato, strings -- and a choir "ooh" for the
song she always hums.

THE STAR (her song, and his signature): one theme in two halves.

  A   D6 F#6 A6 . | B6 A6 F#6 . | G6 F#6 E6 D6 | E6 . . .   - it stops on E, waiting
  B   D6 F#6 A6 . | B6 D7 C#7 . | B6 A6 F#6 E6 | D6 . . .   - it comes home

  hook        the A half on celesta over a sleigh-bell shimmer; five glock
              pings for the five stars; the music holds its breath on "...and
              it was" and lands a hit on "luck."  A tiptoe of pizzicato for the
              swap under the table.
  the draw    sleigh bells and a pizzicato intro for the Santa hat
  five years  the groove; each lid pops with a sparkle; a shiver for the cold
              vent; three "bonk"s for KLARA, CLAIRE, KIARA and a ding for the
              C; the groove drops out and the choir hums the theme for "the
              song I always hum", back in on the record; a glockenspiel tremolo
              for the snow globe and a warm swell for "my desk lamp on"
  the cards   five stars, one note each; a question chord for WHO?
  asking      a sneaky detective walk in B minor (pizzicato bass, rim,
              shaker) under the interviews; every "Owen" flips with a ping;
              the flashbacks on the music box; a stop for "Owen?" and a
              little shy celesta for the quiet guy from IT, a bloop when he
              ducks; two stabs for "Twice."; a ta-da for the donuts
  the twist   a drop on "Five years..."; five hits building for the five swaps;
              the slips open in a run of sparkles on "just to draw my name"
  he noticed  the A half slowly on the piano with strings; three soft notes
              for the plants, the vent, the humming; strings rising into "He
              noticed everything."
  year six    the groove and bells back; a walking pizzicato to IT; a held
              suspension on "My name..." and the star on "and a little star";
              the B half resolves on D for "He'd already wrapped year six" --
              crash, bells, everything
  end card    the A half on celesta one last time, held D

usage: python3 tools/compose_santa.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "rival", "tools"))
import compose_part2 as CP2  # noqa: E402
import compose_rival as CR  # noqa: E402,F401
from compose_part2 import Score, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM  # noqa: E402
from compose_rival import (BASS, BRASS, CELLO, CRASH, EP, GLOCK, HARP, HAT, KICK, OHAT, RIM, SHAKER,  # noqa: E402
                           SNARE, SUS, TRIANGLE, drum, gliss, line, roll, sh, timp_roll)

OOH = 15
JINGLE = 83                                                  # GM percussion: jingle bell
CP2.PROGRAMS.update({OOH: 53, BRASS: 60, BASS: 33, EP: 4, BOX: 10})   # voice oohs, horn, finger bass, e-piano

TA = [("D6", 0, .5), ("F#6", .5, .5), ("A6", 1, 1), ("B6", 2, .5), ("A6", 2.5, .5), ("F#6", 3, 1),
      ("G6", 4, .5), ("F#6", 4.5, .5), ("E6", 5, .5), ("D6", 5.5, .5), ("E6", 6, 2)]
TB = [("D6", 0, .5), ("F#6", .5, .5), ("A6", 1, 1), ("B6", 2, .5), ("D7", 2.5, .5), ("C#7", 3, 1),
      ("B6", 4, .5), ("A6", 4.5, .5), ("F#6", 5, .5), ("E6", 5.5, .5), ("D6", 6, 2)]
DMA7 = ("D2", ["C#4", "D4", "F#4", "A4"])
BM9 = ("B1", ["A3", "C#4", "D4", "F#4"])
GMA9 = ("G1", ["F#3", "A3", "B3", "D4"])
A7S = ("A1", ["G3", "B3", "D4", "E4"])
A7 = ("A1", ["G3", "C#4", "E4", "F#4"])
EM9 = ("E2", ["D4", "F#4", "G4", "B4"])
DADD = ("D2", ["E4", "F#4", "A4", "D5"])
PROG = [DMA7 + (2,), BM9 + (2,), GMA9 + (2,), A7S + (1,), A7 + (1,)]
PROG_B = [DMA7 + (2,), BM9 + (2,), EM9 + (1,), A7 + (1,), DADD + (2,)]
# the detective walk in B minor
BMIN = ("B1", ["D4", "F#4", "A4"])
GMAJ = ("G1", ["D4", "G4", "B4"])
EMIN = ("E2", ["E4", "G4", "B4"])
FS7 = ("F#1", ["E4", "A#4", "C#5"])
WALK = [BMIN + (2,), GMAJ + (2,), EMIN + (2,), FS7 + (2,)]
PENTA = (0, 2, 4, 7, 9)


def strum(sc, ch, tones, t, dur, vel, gap=0.014):
    for i, x in enumerate(tones):
        sc.note(ch, x, t + gap * i, max(0.08, dur - gap * i), vel - 2 * i)


def groove(sc, t0, q, prog, t_end, kick=54, snare=40, hat=24, bass=54, ep=34, swing=0.12, pad=0, rim=0,
           bells=0, drums_from=None):
    """festive lo-fi: e-piano and bass follow `prog` (root, tones, beats);
    swung hats, sleigh bells on the off-beats"""
    t, k = t0, 0
    while t < t_end - 0.05:
        root, tones, beats = prog[k % len(prog)]
        e = min(t + beats * q, t_end)
        if ep:
            strum(sc, EP, tones, t, e - t - 0.04, ep)
        if bass:
            sc.note(BASS, root, t, min(q * 0.9, e - t), bass)
            if beats >= 2 and t + 1.5 * q < e - 0.05:
                sc.note(BASS, sh(root, 1), t + 1.5 * q + swing * q, q * 0.4, bass - 12)
        if pad:
            sc.chord(STRINGS2, [sh(x, -1) for x in tones[:3]], t, e - t + 0.05, pad)
        t = e
        k += 1
    j = 0
    d0 = drums_from if drums_from is not None else t0
    while True:
        tk = t0 + j * q / 2 + (swing * q if j % 2 else 0)
        if tk >= t_end - 0.03:
            break
        if tk >= d0 - 0.01:
            pos = j % 8
            if kick and pos in (0, 3):
                drum(sc, KICK, tk, kick - (10 if pos == 3 else 0), 0.2)
            if snare and pos in (2, 6):
                drum(sc, SNARE, tk, snare, 0.2)
            if rim and pos in (2, 6):
                drum(sc, RIM, tk, rim, 0.1)
            if hat:
                drum(sc, HAT, tk, hat + (5 if j % 2 == 0 else 0), 0.08)
            if bells:
                drum(sc, JINGLE, tk, bells + (6 if j % 2 else 0), 0.1)
        j += 1


def walk(sc, t0, q, t_end, vel=50, rim=30, shaker=18, cel=0):
    """the detective walk: a pizzicato bass line in B minor, rim and shaker"""
    lines = {"B1": ["B2", "D3", "F#3", "D3"], "G1": ["G2", "B2", "D3", "B2"], "E2": ["E2", "G2", "B2", "G2"],
             "F#1": ["F#2", "A#2", "C#3", "E3"]}
    t, k = t0, 0
    while t < t_end - 0.05:
        root, tones, beats = WALK[k % len(WALK)]
        for i, nm in enumerate(lines[root]):
            tt = t + i * q * beats / 4
            if tt >= t_end - 0.05:
                break
            sc.note(PIZZ, nm, tt, q * 0.4, vel - (6 if i % 2 else 0))
            if i % 2 == 0:
                sc.note(BASS, sh(nm, -1), tt, q * 0.45, vel - 4)
        sc.chord(STRINGS2, [sh(x, -1) for x in tones], t, min(beats * q, t_end - t), 26)
        if cel and k % 2 == 1:
            sc.note(CELESTA, sh(tones[-1], 1), t + 0.5 * q, q * 0.5, cel)
        t += beats * q
        k += 1
    j = 0
    while True:
        tk = t0 + j * q / 2
        if tk >= t_end - 0.03:
            break
        if rim and j % 4 == 2:
            drum(sc, RIM, tk, rim, 0.06)
        if shaker:
            drum(sc, SHAKER, tk, shaker + (4 if j % 2 == 0 else 0), 0.05)
        j += 1


def hold(sc, chord, t, dur, ep=34, bass=50, pad=0):
    root, tones = chord[:2]
    if ep:
        strum(sc, EP, tones, t, dur, ep)
    if bass:
        sc.note(BASS, root, t, dur, bass)
    if pad:
        sc.chord(STRINGS2, [sh(x, -1) for x in tones[:3]], t, dur + 0.1, pad)


def stab(sc, chord, t, vel=56, crash=0):
    root, tones = chord[:2]
    strum(sc, EP, tones, t, 0.35, vel, gap=0.006)
    sc.note(BASS, root, t, 0.35, vel + 4)
    sc.chord(PIZZ, [sh(x, -1) for x in tones[:3]], t, 0.2, vel - 6)
    drum(sc, KICK, t, vel + 20)
    drum(sc, SNARE, t, vel - 6)
    if crash:
        drum(sc, CRASH, t, crash, 1.2)


def sparkle(sc, t, vel=36, lo="D6"):
    gliss(sc, t, lo=lo, n=8, step=0.03, vel=vel, scale=PENTA, root="D", ch=GLOCK)
    gliss(sc, t + 0.02, lo=sh(lo, -1), n=10, step=0.03, vel=vel - 8, scale=PENTA, root="D", ch=HARP)


def bells_shake(sc, t0, t1, v0=20, v1=40, step=0.05):
    n = max(1, int((t1 - t0) / step))
    for i in range(n):
        drum(sc, JINGLE, t0 + i * step, v0 + (v1 - v0) * i / max(1, n - 1), 0.08)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]
    q = 0.6

    # ---- HOOK: five perfect presents; "...and it was never luck." ------------------------------------------------------------
    swap, draw, luck = c["swap"], c["draw"], at("luck.")
    andw = at("and it was never")
    hold(sc, DMA7, 0.0, 1.6, ep=36, bass=0, pad=34)
    hold(sc, GMA9, 1.6, andw - 1.6, ep=34, bass=0, pad=34)
    bells_shake(sc, 0.0, 0.9, 14, 34)
    line(sc, CELESTA, 0.08, TA, 0.3, 44, last=4)
    line(sc, GLOCK, 0.08, TA, 0.3, 22, last=4)
    for i in range(5):                                                                    # five stars
        t_ = at("five years") + 0.05 * i
        sc.note(GLOCK, ["D6", "F#6", "A6", "B6", "D7"][i], t_, 0.6, 34 + 3 * i)
    sc.note(BASS, "G1", 1.6, andw - 1.6, 44)
    # "...and it was" -- the music holds its breath; tiptoe pizz for the swap
    sc.chord(TREM, ["A#4", "D5", "E5"], andw, luck - andw, 30)
    sc.cc(TREM, 11, 60, andw)
    sc.ramp(TREM, 11, andw, luck - 0.02, 60, 110)
    for i, nm in enumerate(["D4", "F4", "A#4", "D5"]):
        sc.note(PIZZ, nm, swap + 0.1 + i * 0.22, 0.15, 46)
    timp_roll(sc, "A1", luck - 0.45, luck - 0.03, 20, 60, step=0.05)
    drum(sc, KICK, luck, 104)                                                              # LUCK
    drum(sc, CRASH, luck, 58, 1.6)
    sc.note(TIMP, "D2", luck, 1.0, 92)
    sc.chord(PIANO, ["D1", "D2", "A2"], luck, draw - luck + 0.3, 60)
    sc.chord(STRINGS, ["D4", "F#4", "A4", "D5"], luck, draw - luck, 50)
    sc.chord(BRASS, ["D3", "A3", "F#4"], luck + 0.02, draw - luck - 0.2, 46)
    sc.chord(GLOCK, ["A6", "D7", "F#7"], luck + 0.03, 1.2, 40)
    sc.ramp(STRINGS, 11, draw - 0.4, draw + 0.2, 100, 40)
    gliss(sc, draw - 0.35, lo="D5", n=10, step=0.032, vel=34, scale=PENTA, root="D", ch=CELESTA)

    # ---- THE DRAW: "Every December, my office draws names from a Santa hat." -------------------------------------------
    y1 = c["y1"]
    sc.cc(STRINGS, 11, 100, draw + 0.3)
    groove(sc, draw, q, [GMA9 + (2,), A7S + (2,)], y1, kick=0, snare=0, hat=0, bass=46, ep=32, bells=26)
    t = draw + 0.05
    for i, nm in enumerate(["D5", "F#5", "A5", "B5", "A5", "F#5", "G5", "A5", "B5", "C#6", "D6", "E6"]):
        if t >= y1 - 0.2:
            break
        sc.note(PIZZ, nm, t, 0.2, 30 + i)
        t += q / 2
    roll(sc, SNARE, y1 - 0.4, y1 - 0.03, 12, 40, step=0.05)

    # ---- FIVE YEARS: the groove; a sparkle on every lid ----------------------------------------------------------------
    cards = c["cards"]
    hum_t, vinyl = c["hum"], c["vinyl"]
    groove(sc, y1, q, PROG, hum_t - 0.15, kick=54, snare=40, hat=24, bass=54, ep=32, bells=22, pad=26)
    tq = y1
    while tq < hum_t - 0.3:                                                    # the star theme on celesta
        line(sc, CELESTA, tq, TA, q, 36, t_end=hum_t - 0.2)
        tq += 8 * q
    for k_ in (1, 2, 3, 4, 5):
        lid = c["lid%d" % k_]
        sparkle(sc, lid, 28)
        drum(sc, TRIANGLE, lid, 30, 0.8)
    for k_ in ("y1", "y2", "y3", "y4", "y5"):                                   # the year chip: a ding
        sc.note(GLOCK, "A6", c[k_] + 0.02, 0.5, 30)
    # "Even you can't kill this one." -- a cheeky pizz
    sc.note(PIZZ, "A4", end("kill this one.") + 0.02, 0.2, 48)
    sc.note(PIZZ, "D5", end("kill this one.") + 0.16, 0.3, 50)
    # the vent: a shiver
    vt = c["vent"]
    sc.chord(TREM, ["E6", "F6"], vt + 0.1, 1.2, 26)
    sc.cc(TREM, 11, 100, vt)
    for i in range(10):
        sc.note(CELESTA, "E6" if i % 2 else "F6", vt + 0.1 + i * 0.06, 0.06, 26)
    # KLARA, CLAIRE, KIARA: bonk, bonk, bonk; then a ding for the C
    for x_ in (c["x1"], c["x2"], c["x3"]):
        sc.note(PIZZ, "C#3", x_ + 0.02, 0.3, 58)
        sc.note(BASS, "C#2", x_ + 0.02, 0.25, 46)
    sc.chord(GLOCK, ["F#6", "A6", "D7"], c["withc"], 1.0, 44)
    drum(sc, TRIANGLE, c["withc"], 50, 1.0)
    # "the song I always hum" -- the groove drops out; the choir hums the theme
    hold(sc, DMA7, hum_t - 0.15, vinyl - hum_t + 0.4, ep=28, bass=40)
    line(sc, OOH, hum_t - 0.05, TA, 0.36, 44, last=4, legato=1.0)
    sc.ramp(OOH, 11, vinyl + 0.2, vinyl + 0.9, 100, 0)
    # "...on vinyl." -- back in, like the record dropped
    lid4, y5, lamp = c["lid4"], c["y5"], c["lamp"]
    sc.cc(OOH, 11, 100, cards)
    gliss(sc, lid4 - 0.25, lo="A4", n=6, step=0.04, vel=30, scale=PENTA, root="D", ch=PIZZ)
    groove(sc, lid4, q, PROG, cards - 0.05, kick=56, snare=42, hat=26, bass=56, ep=34, bells=26, pad=30)
    line(sc, CELESTA, lid4, TA, q, 38, t_end=lamp - 0.1)
    line(sc, OOH, lid4, TA, q, 30, t_end=y5, legato=1.0)
    # the snow globe: a glock tremolo; "my desk lamp on": a warm swell
    shake_t = c["shake"]
    for i in range(14):
        sc.note(GLOCK, ["D7", "A6"][i % 2], shake_t + i * 0.05, 0.05, 22 + i)
    sc.chord(STRINGS, ["D4", "F#4", "A4", "C#5"], lamp, cards - lamp, 36)
    sc.chord(BRASS, ["D3", "A3", "F#4"], lamp + 0.05, cards - lamp - 0.1, 28)
    sc.chord(GLOCK, ["F#6", "A6", "C#7"], lamp + 0.05, 1.4, 34)
    sc.ramp(STRINGS, 11, lamp - 0.2, lamp + 0.6, 50, 100)

    # ---- EVERY CARD: five stars, one note each; WHO? ------------------------------------------------------------------
    know, linda = c["know"], c["linda"]
    star_last = c["star_last"]
    hold(sc, GMA9, cards, 1.2, ep=30, bass=44, pad=30)
    hold(sc, A7S, cards + 1.2, star_last - cards - 1.2, ep=28, bass=40, pad=28)
    for i in range(5):
        t_ = at("signed") + (star_last - at("signed")) * i / 4
        sc.note(CELESTA, ["D6", "F#6", "A6", "B6", "D7"][i], t_, 0.8, 38 + 2 * i)
        sc.note(GLOCK, ["D6", "F#6", "A6", "B6", "D7"][i], t_ + 0.01, 0.8, 22 + 2 * i)
    sc.chord(STRINGS, ["G3", "C4", "D4", "F4"], star_last + 0.3, know - star_last + 0.3, 40)          # WHO?
    sc.chord(PIANO, ["G1", "D2", "C4", "F4"], star_last + 0.3, know - star_last + 0.4, 44)
    sc.note(TIMP, "G1", star_last + 0.3, 0.8, 56)
    drum(sc, SUS, star_last + 0.3, 40, 1.4)

    # ---- I HAD TO KNOW: the detective walk -------------------------------------------------------------------------------
    qw = 0.42
    beg, owen_q, it_t, duck = c["beg"], c["owen_q"], c["it"], c["duck"]
    mark, mark_fb, priya, gary, twice, jess, five = (c["mark"], c["mark_fb"], c["priya"], c["gary"], c["twice"],
                                                      c["jess"], c["five"])
    walk(sc, know + 0.1, qw, owen_q - 0.05, vel=48, rim=28, shaker=16, cel=30)
    sc.chord(BOX, ["B5", "D6", "F#6"], beg, 0.5, 40)                                               # flashback
    line(sc, BOX, beg + 0.1, TA, 0.28, 40, last=4)
    # "Owen?" -- a stop; a little rising "huh?"
    sc.note(PIZZ, "F#4", owen_q + 0.05, 0.2, 50)
    sc.note(PIZZ, "B4", owen_q + 0.25, 0.4, 54)
    sc.chord(STRINGS, ["B3", "E4", "F#4"], owen_q, it_t - owen_q + 0.2, 34)
    # the quiet guy from IT: a shy celesta; a bloop when he ducks
    for i, nm in enumerate(["F#6", "E6", "D6", "E6", "F#6", "D6"]):
        sc.note(CELESTA, nm, it_t + 0.1 + i * 0.2, 0.25, 34)
    sc.chord(EP, ["D4", "F#4", "A4", "B4"], it_t, mark - it_t, 26)
    for i, nm in enumerate(["B5", "F#5", "D5", "B4"]):
        sc.note(GLOCK, nm, duck + i * 0.045, 0.2, 34 - 2 * i)
    # Year two... five: the walk again, a ping for every Owen
    walk(sc, mark, qw, five - 0.05, vel=48, rim=30, shaker=18, cel=22)
    sc.chord(BOX, ["B5", "D6", "F#6"], mark_fb, 0.5, 38)
    line(sc, BOX, mark_fb + 0.1, TA, 0.28, 38, first=4, last=8)
    for t_ in (at("Owen", 0), at("Owen", 2), at("Three.", 1), at("Four.", 1), at("Five?", 2)):
        sc.chord(GLOCK, ["D6", "A6"], t_ + 0.02, 0.6, 40)
        drum(sc, KICK, t_ + 0.02, 70)
        drum(sc, TRIANGLE, t_ + 0.02, 34, 0.6)
    # "Twice." -- two stabs; the donuts -- ta-da
    stab(sc, FS7 + (1,), twice, 54)
    stab(sc, FS7 + (1,), twice + 0.22, 58)
    don = at("whole team")
    for i, nm in enumerate(["D5", "F#5", "A5", "D6"]):
        sc.note(PIZZ, nm, don + 0.6 + i * 0.09, 0.2, 50)
    sc.chord(GLOCK, ["D6", "F#6", "A6"], don + 0.95, 0.8, 40)
    drum(sc, TRIANGLE, don + 0.95, 40, 0.8)

    # ---- THE TWIST: "Five years... he swapped papers every single year..." --------------------------------------------
    swapped, myname, broke = c["swapped"], c["myname"], c["broke"]
    roll(sc, SUS, five - 0.6, five - 0.02, 8, 44, step=0.04)
    drum(sc, KICK, five, 96)
    drum(sc, CRASH, five, 50, 2.0)
    sc.note(TIMP, "B1", five, 1.0, 80)
    sc.chord(PIANO, ["B0", "B1", "F#2"], five, swapped - five + 0.2, 56)
    sc.chord(STRINGS, ["B3", "D4", "F#4", "A4"], five, swapped - five, 44)
    sc.chord(STRINGS2, ["B1", "F#2", "B2"], five, myname - five, 40)
    seg = (myname - swapped) / 5
    roots = ["B1", "G1", "E2", "F#1", "A1"]
    for i in range(5):                                                                    # five swaps
        t_ = swapped + i * seg + 0.45 * seg
        drum(sc, KICK, t_, 76 + 6 * i)
        drum(sc, SNARE, t_, 40 + 6 * i)
        sc.note(TIMP, roots[i], t_, 0.5, 64 + 6 * i)
        sc.note(BASS, roots[i], swapped + i * seg, seg, 52 + 3 * i)
        sc.chord(BRASS, [sh(roots[i], 1), sh(roots[i], 2)], swapped + i * seg, seg * 0.9, 32 + 4 * i)
        sc.note(GLOCK, ["D6", "F#6", "A6", "B6", "D7"][i], t_ + 0.01, 0.4, 34 + 3 * i)
    sc.chord(STRINGS, ["D4", "F#4", "A4"], swapped, myname - swapped, 40)
    sc.ramp(STRINGS, 11, swapped, myname, 60, 110)
    timp_roll(sc, "A1", myname - 0.5, myname - 0.03, 24, 74, step=0.05)
    # "just to draw my name." -- the slips open: sparkles
    drum(sc, CRASH, myname, 64, 2.0)
    drum(sc, KICK, myname, 100)
    sc.note(TIMP, "D2", myname, 1.0, 90)
    sc.chord(PIANO, ["D1", "D2", "A2", "F#3"], myname, broke - myname, 56)
    sc.chord(STRINGS, ["D4", "F#4", "A4", "D5"], myname, broke - myname + 0.3, 56)
    sc.chord(BRASS, ["D3", "A3", "F#4"], myname + 0.03, broke - myname - 0.2, 44)
    sc.note(BASS, "D2", myname, broke - myname, 56)
    for i in range(5):
        t_ = myname + 0.35 + 0.14 * i
        sc.note(GLOCK, ["D6", "F#6", "A6", "D7", "F#7"][i], t_, 0.6, 38 + 2 * i)
        sc.note(CELESTA, ["D6", "F#6", "A6", "D7", "F#7"][i], t_, 0.6, 30)
    bells_shake(sc, myname + 0.3, myname + 1.2, 30, 14)
    sc.ramp(STRINGS, 11, broke - 0.6, broke, 110, 50)

    # ---- HE NOTICED: the theme on the piano, slow ------------------------------------------------------------------------
    plants, ev, skip = c["plants"], c["everything"], c["skip"]
    qs = (plants - broke) / 5.0
    sc.cc(STRINGS, 11, 70, broke)
    line(sc, PIANO, broke + 0.05, TA, qs, 46, last=6)
    for i, (ch_, beats) in enumerate([(DMA7, 2), (BM9, 2), (GMA9, 1)]):
        t_ = broke + sum((2, 2, 1)[:i]) * qs
        sc.chord(PIANO, [ch_[0], sh(ch_[0], 1)] + ch_[1][1:], t_, beats * qs, 34)
        sc.chord(STRINGS2, [sh(x, -1) for x in ch_[1][:3]], t_, beats * qs + 0.05, 30)
    # the three notes, the plants, the vent, the humming
    for t_, nm in ((c["n1"], "F#6"), (c["n2"], "A6"), (c["n3"], "D7")):
        sc.note(GLOCK, nm, t_ + 0.02, 1.0, 38)
        sc.note(CELESTA, nm, t_ + 0.02, 1.0, 34)
    hold(sc, GMA9, plants, ev - plants, ep=30, bass=46, pad=34)
    line(sc, STRINGS, plants, TA, (ev - plants) / 4, 40, first=4, octave=-1, legato=1.0)
    sc.ramp(STRINGS, 11, plants, ev, 70, 110)
    # "He noticed everything."
    sc.chord(STRINGS, ["D4", "F#4", "A4", "C#5"], ev, skip - ev + 0.2, 54)
    sc.chord(PIANO, ["D1", "A1", "F#3", "C#4", "E4"], ev, skip - ev + 0.3, 48)
    sc.note(BASS, "D2", ev, skip - ev, 50)
    sc.chord(GLOCK, ["A6", "C#7", "F#7"], ev + 0.03, 1.2, 32)
    sc.ramp(STRINGS, 11, skip - 0.4, skip + 0.2, 110, 60)

    # ---- YEAR SIX: the groove and bells back; to IT; "My name... and a little star." ----------------------------------
    walk_t, give, star2, six, drawer = c["walk"], c["give"], c["star2"], c["six"], c["drawer"]
    groove(sc, skip, q, PROG, walk_t, kick=50, snare=38, hat=24, bass=52, ep=32, bells=24, pad=30,
           drums_from=skip + 2 * q)
    line(sc, CELESTA, skip, TA, q, 28, t_end=walk_t)
    # walking to IT: a rising pizzicato walk, the bells louder
    steps_ = ["D4", "E4", "F#4", "G4", "A4", "B4", "C#5", "D5", "E5", "F#5", "G5", "A5"]
    nst = int((give - walk_t) / (q / 2))
    for i in range(nst):
        sc.note(PIZZ, steps_[min(i, len(steps_) - 1)], walk_t + i * q / 2, 0.2, 40 + i)
    groove(sc, walk_t, q, [GMA9 + (2,), A7S + (2,)], give - 0.05, kick=56, snare=42, hat=28, bass=54, ep=32,
           bells=30, pad=34)
    roll(sc, SNARE, give - 0.6, give - 0.03, 14, 50, step=0.05)
    # "My name..." -- a held suspension; "and a little star" -- the star
    sc.chord(STRINGS, ["E4", "A4", "B4", "D5"], give, six - give, 46)
    sc.chord(STRINGS2, ["A1", "E2", "A2"], give, six - give, 40)
    sc.chord(EP, ["G3", "B3", "D4", "E4"], give, star2 - give, 30)
    sc.note(BASS, "A1", give, six - give, 48)
    sc.ramp(STRINGS, 11, give, six, 60, 100)
    sparkle(sc, star2 - 0.05, 42, lo="A6")
    drum(sc, TRIANGLE, star2, 46, 1.2)
    sc.chord(GLOCK, ["E6", "A6", "D7"], star2, 1.2, 40)
    # "He'd already wrapped year six." -- the B half home on D
    qb = (drawer - six) / 1.0
    line(sc, CELESTA, six, TB, 0.24, 46, last=4)
    line(sc, GLOCK, six, TB, 0.24, 28, last=4)
    roll(sc, SUS, six, drawer - 0.02, 10, 50, step=0.04)
    gliss(sc, drawer - 0.32, lo="D4", n=12, step=0.026, vel=40, scale=PENTA, root="D")
    hit_t = end("year six.") + 0.03
    drum(sc, KICK, hit_t, 108)
    drum(sc, CRASH, hit_t, 66, 2.4)
    sc.note(TIMP, "D2", hit_t, 1.4, 96)
    hold(sc, DADD, hit_t, dur - hit_t, ep=44, bass=62, pad=46)
    sc.chord(PIANO, ["D1", "D2", "A3", "D4", "F#4"], hit_t, dur - hit_t, 50)
    sc.chord(STRINGS, ["D4", "F#4", "A4", "D5"], hit_t, dur - hit_t, 56)
    sc.chord(BRASS, ["D3", "A3", "F#4", "A4"], hit_t + 0.02, 2.4, 48)
    sc.chord(GLOCK, ["D6", "F#6", "A6", "D7"], hit_t + 0.03, 1.8, 44)
    line(sc, CELESTA, hit_t, TB, 0.3, 44, first=4, last=8)
    bells_shake(sc, hit_t, hit_t + 1.6, 44, 16)
    sc.cc(STRINGS, 11, 100, hit_t)
    pedal(sc, hit_t, dur)

    # ---- END CARD: the star once more -----------------------------------------------------------------------------------
    ec = c["endcard"]
    line(sc, CELESTA, ec + 0.6, TA, 0.36, 36, last=4)
    sc.chord(CELESTA, ["D6", "A6"], ec + 0.6 + 4 * 0.36 + 0.1, 1.6, 30)
    sc.chord(GLOCK, ["D6", "A6"], ec + 0.6 + 4 * 0.36 + 0.1, 1.6, 22)
    for i in range(6):
        drum(sc, JINGLE, ec + 0.6 + i * 0.18, 22 - 2 * i, 0.08)
    sc.ramp(STRINGS, 11, dur - 2.6, dur, 100, 20)
    sc.ramp(STRINGS2, 11, dur - 2.6, dur, 100, 20)
    sc.ramp(EP, 11, dur - 2.2, dur, 100, 30)
    sc.ramp(BRASS, 11, hit_t + 1.0, hit_t + 2.4, 100, 0)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (luck {luck:.2f}, five {five:.2f}, myname {myname:.2f}, "
          f"six {hit_t:.2f}, end card {ec:.2f}, duration {dur:.2f}, qb {qb:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
