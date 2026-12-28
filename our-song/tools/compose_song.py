"""Compose the score for "Our Song" as MIDI, placed on the edit's cue times (60 BPM
in the file, so one beat = one second, straight from the cues in toon_edit.py).

One waltz in F, written for this film: Ray and Joan's record.  U seconds a beat.
The hook has four seconds of it.  While he forgets, a piano plays it with notes
missing, more of them every time, until there is one left.  When Finn puts the
needle down it is all there: bar 1 is "One. Two. Three.", bar 6 is "danced" (and
the orchestra), and the last chord is "ended".

usage: python3 tools/compose_song.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("umbrella-girl", "rival", "secret-santa", "class-photos"):
    sys.path.insert(0, os.path.join(HERE, "..", "..", d, "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_photos import (BASS, BOX, BRASS, CELESTA, CELLO, GLOCK, HARP, HAT, KICK, OOH, PIANO, PIZZ,  # noqa
                            SNARE, STRINGS, STRINGS2, TREM, Score, big_hit, drum, gliss, pad, sh, timp_roll)
from compose_rival import EP  # noqa: E402

F = ("F2", ["F3", "A3", "C4", "F4"])
DM = ("D2", ["F3", "A3", "D4", "F4"])
GM = ("G2", ["G3", "A#3", "D4", "G4"])
BB = ("A#1", ["F3", "A#3", "D4", "F4"])
BBM = ("A#1", ["F3", "A#3", "C#4", "F4"])
C7 = ("C2", ["E3", "A#3", "C4", "G4"])
AM = ("A1", ["E3", "A3", "C4", "E4"])
# the tune: 12 bars and home.  (note, beat, length)
TUNE = [[("A4", 0, 1.5), ("A#4", 1.5, .5), ("C5", 2, 1)], [("F5", 0, 2), ("A5", 2, 1)], [("G5", 0, 1.5), ("F5", 1.5, .5), ("D5", 2, 1)], [("C5", 0, 3)],
        [("A#4", 0, 1.5), ("C5", 1.5, .5), ("D5", 2, 1)], [("G5", 0, 2), ("A#5", 2, 1)], [("A5", 0, 1), ("G5", 1, 1), ("E5", 2, 1)], [("F5", 0, 2), ("G5", 2, 1)],
        [("A5", 0, 2), ("F5", 2, 1)], [("D6", 0, 2), ("C6", 2, 1)], [("A#5", 0, 1), ("A5", 1, 1), ("G5", 2, 1)], [("E5", 0, 1.5), ("F5", 1.5, .5), ("G5", 2, 1)]]
CH = [F, DM, GM, C7, GM, C7, C7, F, DM, BB, GM, C7]
TURN = [[("G4", 0, 1), ("A4", 1, 1), ("A#4", 2, 1)], [("C5", 0, 2), ("G4", 2, 1)]]      # two bars of waiting, before he dances


def tune(sc, bars, t0, u, ch, vel, t1=1e9, o=0, holes=()):
    """holes: the (bar, note) he has forgotten"""
    for i, bar in enumerate(bars):
        for j, (nm, b, ln) in enumerate(bar):
            t = t0 + (3 * i + b) * u
            if (i, j) not in holes and .2 < t < t1 - .05:
                sc.note(ch, sh(nm, o) if o else nm, t, min(ln * u * .97, t1 - t), vel + (4 if b == 0 else 0))


def oompah(sc, chords, t0, u, vel=1.0, t1=1e9, keys=PIANO, drums=True):
    for i, (root, tn) in enumerate(chords):
        t = t0 + 3 * i * u
        if t > t1 - .08:
            break
        if t > 0:
            sc.note(BASS, root, t, min(1.7 * u, t1 - t), int(56 * vel))
            sc.note(PIZZ, sh(root, 1), t, .3, int(44 * vel))
        for k in (1, 2):
            if .2 < t + k * u < t1 - .05:
                sc.chord(keys, tn[1:], t + k * u, min(.55 * u, t1 - t - k * u), int((36 if k == 1 else 30) * vel))
                if drums:
                    drum(sc, HAT, t + k * u, int(24 * vel), .08)
        if drums and t > 0:
            drum(sc, KICK, t, int(34 * vel), .1)


def tiptoe(sc, t0, t1, u, notes, vel=34):
    t, i = t0, 0
    while t < t1 - .08:
        sc.note(PIZZ, notes[i % len(notes)], t, u * .6, vel + (6 if i % 3 == 0 else 0))
        t += u
        i += 1


def shimmer(sc, t, vel=32, lo="F5"):
    gliss(sc, t, lo=lo, n=9, step=.032, vel=vel, scale=(0, 2, 4, 7, 9), root="F", ch=GLOCK)
    gliss(sc, t + .02, lo=sh(lo, -1), n=11, step=.03, vel=vel - 6, scale=(0, 2, 4, 7, 9), root="F", ch=HARP)


def build(c, ns, path):
    at, end, U = ns["at"], ns["end"], ns["U"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH, EP):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: four seconds of it.  "Watch" is a one
    w = c["watch"]
    tune(sc, TUNE[:1], w - 6 * U + .002, U, STRINGS, 40, w)
    for ch, v, o in ((STRINGS, 44, 0), (CELLO, 40, -1), (PIANO, 38, 0)):
        tune(sc, TUNE[1:3], w - 3 * U, U, ch, v, c["keysin"], o=o)
    oompah(sc, [F, DM, GM], w - 6 * U + .002, U, .8, c["keysin"])
    pad(sc, DM, w - 3 * U, 3 * U, strings=24, low=24)
    pad(sc, GM, w, c["keysin"] - w, strings=26, low=26)

    # ---- IT STARTED SMALL: pizzicato, and small question marks
    t0, t1 = c["keysin"], c["polite"]
    tiptoe(sc, t0 + .05, t1, .26, ("F3", "A3", "C4", "D3", "F3", "A3", "G2", "D3", "G3"), 32)
    for k, nm in (("keys", ("C5", "C#5")), ("specs", ("D5", "D#5")), ("day", ("E5", "F5"))):
        for i, n_ in enumerate(nm):
            sc.note(CELESTA, n_, c[k] + .52 + .16 * i, .3, 36)
    tune(sc, TUNE[:1], t0 + .1, .3, PIANO, 32, c["keys"])
    t0, t1 = c["polite"], c["met"]
    pad(sc, BB, t0, (t1 - t0) / 2, strings=20, low=24)
    pad(sc, C7, t0 + (t1 - t0) / 2, (t1 - t0) / 2, strings=20, low=24)
    tune(sc, TUNE[4:6], t0 + .1, .42, PIANO, 32, t1, holes={(1, 1)})
    e = end("Have we met?") + .03
    sc.chord(TREM, ["A3", "C4", "E4"], t1, e - t1, 16)
    sc.chord(STRINGS2, ["D2", "D3"], t1, e - t1, 22)
    big_hit(sc, e, DM, vel=46, crash=10, brass=False, choir=22)
    sc.note(PIANO, "A4", e + .02, 1.2, 38)
    t0, t1 = c["years58"], c["labels"]
    pad(sc, BB, t0, t1 - t0, strings=26, low=26, cello=30)
    tune(sc, TUNE[:2], t0 + .1, .34, CELLO, 38, t1, o=-1)

    # ---- LABELS: the tune with holes
    t0, t1 = c["labels"], c["pretty"]
    tiptoe(sc, t0 + .05, c["cup"], .26, ("G3", "A#3", "D4", "C3", "G3", "A#3"), 30)
    tune(sc, TUNE[4:5], t0 + .1, .42, PIANO, 32, c["cup"])
    for k, nm in (("cup", "C5"), ("door", "E5"), ("me", "A5")):
        for ch, v in ((BOX, 40), (PIZZ, 38), (PIANO, 30)):
            sc.note(ch, nm if ch != PIZZ else sh(nm, -1), c[k] + .1, .5, v)
    pad(sc, F, c["me"], t1 - c["me"], strings=20, low=22, cello=26)
    t0, t1 = t1, c["learned"]
    pad(sc, DM, t0, (t1 - t0) / 2, strings=20, low=22)
    pad(sc, BB, t0 + (t1 - t0) / 2, (t1 - t0) / 2, strings=22, low=22)
    tune(sc, TUNE[:2], t0 + .1, .4, CELESTA, 34, t1, holes={(0, 1)})
    t0, t1 = t1, c["gone"]
    tune(sc, TUNE[:2], t0 + .05, .26, PIANO, 32, t1, holes={(0, 1), (1, 1)})
    pad(sc, GM, t0, t1 - t0, strings=18, low=20)
    t0, t1 = t1, c["fine"]
    sc.chord(STRINGS2, ["D2", "A2"], t0, t1 - t0, 24)
    for i, nm in enumerate(("F5", "C5", "A#4", "A4")):              # the letters
        sc.note(BOX, nm, t0 + .45 + .22 * i, .7, 38 - 5 * i)
    t0, t1 = t1, c["wasnt"]
    pad(sc, BB, t0, t1 - t0, strings=18, low=20)
    tune(sc, TUNE[2:3], t0 + .1, .42, PIANO, 32, t1, holes={(0, 1)})
    sc.note(PIANO, "C5", end("I wasn't.") + .03, 1.2, 36)          # the one note left
    sc.chord(STRINGS2, ["A1", "A2"], t1, c["grandson"] - t1, 22)

    # ---- THE RECORD
    t0, t1 = c["grandson"], c["song"]
    tiptoe(sc, t0 + .05, t1, .24, ("F3", "C4", "A3", "D3", "A3", "F3", "G3", "D4", "A#3"), 32)
    shimmer(sc, end("an old record.") + .02, 26)
    t0, t1 = t1, c["y67"]
    pad(sc, C7, t0, t1 - t0, strings=24, low=24)
    tune(sc, TUNE[:1], t0 + .06, .34, CELESTA, 42, t1)
    t0, t1 = t1, c["couldnt"]                                       # 1967
    big_hit(sc, t0 + .02, F, vel=56, crash=22, brass=False)
    oompah(sc, [F, DM], t0 + .02, .3, 1.0, t1)
    tune(sc, TUNE[1:3], t0 + .02, .3, STRINGS, 44, t1)
    t0, t1 = t1, c["broom"]                                         # two left feet
    for i, (nm, d_) in enumerate((("F3", 0), ("F#3", .21), ("C4", .5), ("B3", .62), ("E3", .92))):
        sc.note(PIZZ, nm, t0 + .08 + d_, .15, 44)
        sc.note(BASS, sh(nm, -1), t0 + .08 + d_, .15, 40)
    t0, t1 = t1, c["onday"]                                         # with a broom, on the beat
    oompah(sc, [F, DM], t0, U, .85, t1, drums=False)
    tune(sc, TUNE[:2], t0, U, PIZZ, 44, t1)
    tune(sc, TUNE[:2], t0, U, BOX, 30, t1)
    t0, t1 = t1, c["leading"]
    pad(sc, C7, t0, t1 - t0, strings=32, low=28)
    timp_roll(sc, "C2", t1 - .5, t1 - .02, 18, 44, step=.05)
    t0, t1 = t1, c["always"]
    oompah(sc, [F, DM, GM], t0 + .02, .26, 1.0, t1)
    tune(sc, TUNE[:3], t0 + .02, .26, STRINGS, 36, t1)
    t0, t1 = t1, c["needle"]
    pad(sc, BB, t0, t1 - t0, strings=26, low=24, cello=34)
    tune(sc, TUNE[3:4], t0 + .1, .3, CELLO, 38, t1, o=-1)
    sc.chord(TREM, ["E4", "G4", "A#4"], c["needle"], c["drop2"] - c["needle"] - .1, 16)

    # ---- THE SONG: bars 0-5 on the record
    b0 = c["bar0"]
    bar = lambda i: b0 + 3 * U * i  # noqa: E731
    intro, ich = TUNE[:4] + TURN, [F, DM, GM, C7, GM, C7]
    oompah(sc, ich, b0, U, .95)
    tune(sc, intro, b0, U, STRINGS, 46)
    tune(sc, intro, b0, U, PIANO, 34)
    for i in (4, 5):                    # his hand out: everyone waits
        sc.chord(STRINGS2, ich[i][1][:3], bar(i), 3 * U, 26 + 6 * (i - 4))
    gliss(sc, bar(6) - .5, lo="C4", n=14, step=.034, vel=34, scale=(0, 2, 4, 5, 7, 9, 10), root="C", ch=HARP)
    # ---- bars 6-17: all of it
    big_hit(sc, bar(6), F, vel=82, crash=40, choir=30)
    oompah(sc, CH, bar(6), U, 1.25)
    for i, ch_ in enumerate(CH):
        pad(sc, ch_, bar(6 + i), 3 * U, strings=30, low=30)
        g = bar(6 + i)                  # a harp, in quavers
        for k in range(6):
            sc.note(HARP, sh(ch_[1][(0, 1, 2, 3, 2, 1)[k]], 1), g + k * U / 2, U * .6, 26)
    for ch, v, o in ((STRINGS, 60, 0), (CELLO, 54, -1), (OOH, 30, 0)):
        tune(sc, TUNE, bar(6), U, ch, v, o=o)
    tune(sc, TUNE[8:], bar(14), U, GLOCK, 24)
    for t, nm in ((at("Joan. And I") + .1, ("C6", "F6", "A6")), (at("I had my") + .1, ("D6", "F6", "A#6"))):
        for i, n_ in enumerate(nm):
            sc.note(CELESTA, n_, t + .1 * i, .8, 44)
    # ---- and home: the last chord is "ended"
    sc.chord(STRINGS, ["F4", "A4", "C5", "F5"], bar(18), .62, 46)
    sc.chord(PIANO, ["F3", "A3", "C4", "F4"], bar(18), .62, 46)
    for ch, nm, v in ((BASS, "F2", 52), (CELLO, "F3", 48), (HARP, "F5", 40)):
        sc.note(ch, nm, bar(18), .62, v)

    # ---- AGAIN
    t0 = c["thank"]
    sc.chord(STRINGS2, ["D2", "D3"], t0, c["notyet"] - t0, 18)
    sc.note(PIANO, "A4", end("Thank you, miss.") + .03, 1.0, 32)
    sc.note(PIANO, "D5", end("Have we met?", 1) + .03, 1.0, 36)
    t0, t1 = c["notyet"], c["playit"]
    pad(sc, BB, t0, t1 - t0, strings=26, low=26, cello=34)
    tune(sc, TUNE[:1], end("Not yet.") - .2, .3, PIANO, 40, t1)
    t0, ec = t1, c["endcard"]
    pad(sc, C7, t0, ec - t0, strings=30, low=28)
    gliss(sc, ec - .55, lo="C4", n=14, step=.036, vel=36, scale=(0, 2, 4, 5, 7, 9, 10), root="C", ch=HARP)
    timp_roll(sc, "C2", ec - .55, ec - .03, 20, 50, step=.05)

    # ---- THE END
    big_hit(sc, ec, F, vel=86, crash=42, choir=32)
    for i, ch_ in enumerate((F, C7)):
        pad(sc, ch_, ec + 3 * U * i, 3 * U, strings=32, low=30)
    oompah(sc, [F, C7], ec, U, 1.3)
    last = [TUNE[0], [("F5", 0, 1), ("E5", 1, 1), ("G5", 2, 1)]]
    for ch, v, o in ((STRINGS, 58, 0), (CELLO, 54, -1), (PIANO, 44, 0), (GLOCK, 28, 0)):
        tune(sc, last, ec, U, ch, v, o=o)
    fin = ec + 6 * U
    big_hit(sc, fin, F, vel=70, crash=24, brass=False, choir=28)
    sc.chord(STRINGS, ["A3", "C4", "F4", "A4"], fin, dur - fin, 40)
    sc.save(path)


if __name__ == "__main__":
    CUES, NS = CP2.load_cues(sys.argv[1])
    build(CUES, NS, sys.argv[2])
    print("score ->", sys.argv[2])
