"""Compose the score for "The Fake Boyfriend" as MIDI, placed on the edit's cue times
(60 BPM in the file, so one beat = one second, straight from the cues in toon_edit.py).

One light tune in G, eight bars, written for this film.  It bounces while she waits,
slouches when the pushy guy sits down, and stops one note short of the end on "I never
told him my name".  The missing G is the sunflower.  The wedding gets all of it.

usage: python3 tools/compose_fake.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("umbrella-girl", "rival", "secret-santa", "class-photos"):
    sys.path.insert(0, os.path.join(HERE, "..", "..", d, "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_photos import (AM, BASS, BM, BOX, BRASS, C, CELESTA, CELLO, D7, EM, G, GLOCK, HARP, HAT, KICK, OOH, PIANO, PIZZ,  # noqa
                            SNARE, STRINGS, STRINGS2, TREM, Score, big_hit, drum, gliss, pad, sh, timp_roll)
from compose_rival import EP, RIM, SHAKER  # noqa: E402

TUNE = [[("D5", 0, .5), ("E5", .5, .5), ("G5", 1, 1), ("B5", 2.5, .5), ("A5", 3, 1)], [("G5", 0, .5), ("E5", .5, .5), ("D5", 1, 2.5)],
        [("E5", 0, .5), ("G5", .5, .5), ("C6", 1, 1), ("B5", 2.5, .5), ("A5", 3, 1)], [("F#5", 0, 1), ("A5", 1, 1), ("D5", 2, 2)],
        [("D5", 0, .5), ("E5", .5, .5), ("G5", 1, 1), ("B5", 2.5, .5), ("A5", 3, 1)], [("G5", 0, .5), ("A5", .5, .5), ("B5", 1, 2.5)],
        [("C6", 0, 1), ("B5", 1, .5), ("A5", 1.5, .5), ("G5", 2, 1), ("E5", 3, 1)], [("A5", 0, 1), ("F#5", 1, 1), ("G5", 2, 2)]]
CH = [G, EM, C, D7, G, EM, C, D7]


def tune(sc, bars, t0, u, ch, vel, t1=1e9, o=0, skip=0):
    """bars: which bars of the tune; skip: leave out so many notes at the end"""
    ns = [(nm, t0 + (4 * i + b) * u, ln * u) for i, k in enumerate(bars) for nm, b, ln in TUNE[k]]
    for nm, t, ln in ns[: len(ns) - skip]:
        if .2 < t < t1 - .05:
            sc.note(ch, sh(nm, o) if o else nm, t, min(ln * .95, t1 - t), vel)


def comp(sc, bars, t0, u, vel=1.0, t1=1e9, drums=True, keys=EP):
    """bass on one and three, chords on two and four, a shaker"""
    for i, k in enumerate(bars):
        root, tn = CH[k]
        for b in range(4):
            t = t0 + (4 * i + b) * u
            if t < .2 or t > t1 - .06:
                continue
            if b % 2 == 0:
                sc.note(BASS, root if b == 0 else sh(tn[0], -1), t, min(1.2 * u, t1 - t), int(54 * vel))
            else:
                sc.chord(keys, tn[1:], t, min(.5 * u, t1 - t), int(38 * vel))
            if drums:
                drum(sc, SHAKER, t, int(26 * vel), .08)
                drum(sc, SHAKER, t + u / 2, int(18 * vel), .08)
                drum(sc, KICK if b % 2 == 0 else RIM, t, int(34 * vel), .1)


def tiptoe(sc, t0, t1, u, notes, vel=34):
    t, i = t0, 0
    while t < t1 - .08:
        sc.note(PIZZ, notes[i % len(notes)], t, u * .6, vel + (6 if i % 4 == 0 else 0))
        t += u
        i += 1


def shimmer(sc, t, vel=32, lo="G5"):
    gliss(sc, t, lo=lo, n=9, step=.032, vel=vel, scale=(0, 2, 4, 7, 9), root="G", ch=GLOCK)
    gliss(sc, t + .02, lo=sh(lo, -1), n=11, step=.03, vel=vel - 6, scale=(0, 2, 4, 7, 9), root="G", ch=HARP)


def slouch(sc, t0, t1, u=.3):
    """his music: he thinks he's very smooth"""
    line = ("E2", None, "G2", "A2", "A#2", None, "A2", "G2")
    t, i = t0, 0
    while t < t1 - .08:
        nm = line[i % 8]
        if nm:
            sc.note(BASS, nm, t, u * .8, 58)
            sc.note(PIZZ, sh(nm, 1), t, u * .5, 34)
        if i % 2:
            drum(sc, RIM, t, 30, .1)
        if i % 8 == 5:
            sc.chord(BRASS, ["E3", "A#3", "D4"], t, .14, 34)
        t += u
        i += 1


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH, EP):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: straight in
    n1, n2, t1 = at("be my boyfriend...") - .06, at("and he was") - .08, c["saturday"]
    big_hit(sc, .14, G, vel=70, crash=34, brass=False)
    comp(sc, [0, 1], .14, .27, 1.1, n1)
    tune(sc, [0, 1], .14, .27, PIZZ, 48, n1)
    tune(sc, [0, 1], .14, .27, EP, 40, n1)
    sc.chord(TREM, ["F#4", "A4", "C5"], n1, n2 - n1 - .05, 20)
    comp(sc, [6, 7], n2, .25, 1.1, t1)
    tune(sc, [6, 7], n2, .25, STRINGS, 38, t1)
    tune(sc, [6, 7], n2, .25, EP, 40, t1)

    # ---- SATURDAY: all of it is still possible
    t0, t1 = c["saturday"], c["phone"]
    comp(sc, [0, 1], t0 + .05, .3, 1.0, t1)
    tune(sc, [0, 1], t0 + .05, .3, EP, 40, t1)
    tune(sc, [0, 1], t0 + .05, .3, GLOCK, 22, t1)
    t0, t1 = t1, c["two"]
    comp(sc, [2, 3, 4], t0 + .05, .31, .9, t1, drums=False)
    tune(sc, [2, 3, 4], t0 + .05, .31, CELESTA, 34, t1)
    shimmer(sc, at("sunflower. Two") + .05, 26)
    # ---- two o'clock, two thirty: the tune gets shorter
    for a, b, bars, d_ in (("two", "nosun", [0], ("B4", "A#4")), ("thirty", "nosun2", [0], ("A4", "G#4"))):
        t0 = c[a]
        for i in range(4):
            sc.note(BOX, ("D5", "G5")[i % 2], t0 + .1 + .26 * i, .2, 34)
            sc.note(PIZZ, ("G3", "D3")[i % 2], t0 + .1 + .26 * i, .2, 34)
        t0 = c[b]
        tune(sc, [1], t0 + .05, .24, PIZZ, 38, t0 + 1.0)
        for i, nm in enumerate(d_):         # oh
            sc.note(CELLO, sh(nm, -1), t0 + .55 + .3 * i, .32, 36)
        sc.note(BASS, "E2", t0 + .05, .5, 44)

    # ---- THE GUY
    slouch(sc, c["guy"] + .1, c["waiting"])
    e = end("Smile, gorgeous.") + .02
    sc.note(GLOCK, "B6", e, .5, 34)
    pad(sc, EM, c["waiting"], c["yeah"] - c["waiting"], strings=18, low=20)
    slouch(sc, c["yeah"] + .05, at("Me. I said") - .05)
    sc.chord(BRASS, ["E3", "A#3", "D4"], at("Me. I said") + .02, .3, 42)
    for k, nm in ((at("no. Twice."), ["E3", "B3", "E4"]), (at("Twice. He"), ["F3", "C4", "F4"])):
        sc.chord(PIANO, nm, k, .25, 52)
        sc.chord(PIZZ, nm, k, .25, 48)
    for i, k in enumerate((at("moved his chair"), at("chair closer."), at("closer. So"))):
        nm = ("E3", "F3", "F#3")[i]
        sc.chord(STRINGS2, [nm, sh(nm, 1)], k, .22, 36 + 6 * i)
        sc.note(BASS, sh(nm, -1), k, .2, 52)
    # ---- she gets up
    t0, t1, y = c["stood"], c["late"], c["yank"]
    tiptoe(sc, t0 + .05, y - .1, .2, ("E3", "B3", "G3", "B3", "F3", "C4", "A3", "C4", "F#3", "C4", "A3", "D4"), 38)
    sc.chord(TREM, ["D4", "F#4", "A4"], c["grab"], y - c["grab"], 22)
    timp_roll(sc, "D2", c["grab"] + .3, y - .02, 16, 44, step=.05)
    big_hit(sc, y + .04, D7, vel=60, crash=22, brass=False)
    # ---- SORRY I'M LATE, BABE!
    t0, t1 = c["late"], c["spoon"]
    big_hit(sc, t0 + .06, G, vel=64, crash=26, brass=False)
    comp(sc, [0, 1], t0 + .06, .27, 1.1, t1)
    tune(sc, [0, 1], t0 + .06, .27, STRINGS, 40, t1)
    tune(sc, [0, 1], t0 + .06, .27, PIZZ, 44, t1)
    # the spoon falls into nothing; his ears are a kettle
    t0, t1 = c["ears"], c["then"]
    for i in range(6):
        sc.chord(TREM, [("D4", "D#4", "E4", "F4", "F#4", "G4")[i], ("A4", "A#4", "B4", "C5", "C#5", "D5")[i]], t0 + (t1 - t0) * i / 6, (t1 - t0) / 6, 16 + 3 * i)
    sc.note(CELESTA, "E5", end("And then...") + .05, .5, 34)
    # ---- hi... honey
    sc.note(PIZZ, "D4", end("Hi...") + .12, .2, 40)
    sc.note(PIZZ, "E4", end("Hi...") + .36, .2, 40)
    sc.note(PIZZ, "G4", end("Hi...") + .6, .2, 42)
    shimmer(sc, end("honey.") + .05, 26)
    t0, t1 = c["usual"], c["thatis"]
    comp(sc, [4, 5, 6], t0 + .05, .3, .9, t1)
    tune(sc, [4, 5, 6], t0 + .05, .3, EP, 38, t1)
    tune(sc, [4, 5, 6], t0 + .05, .3, PIZZ, 32, t1)
    t0, t1 = t1, c["how"]                   # how did he know?
    sc.chord(TREM, ["E4", "G4", "A#4"], t0, t1 - t0, 16)
    sc.note(CELESTA, "A#5", end("my usual.") + .05, .5, 36)
    sc.note(CELESTA, "E5", end("my usual.") + .25, .6, 32)
    slouch(sc, c["how"] + .05, c["cafe"])
    # ---- in a cafe
    t0, t1, m = c["cafe"], c["pushy"], at("She walked in,") - .1
    sc.chord(STRINGS2, ["D3", "A3"], t0, m - t0, 22)
    for i, ch_ in enumerate((C, G, AM, D7)):
        a = m + .82 * i
        if a < c["wow"]:
            pad(sc, ch_, a, min(.86, c["wow"] - a), strings=30, low=28, cello=28)
            for k in range(4):
                sc.note(HARP, sh(ch_[1][k % 4], 1), a + .2 * k, .4, 26)
    tune(sc, [6, 7], m, .41, CELLO, 40, c["wow"], o=-1)
    pad(sc, G, c["wow"], t1 - c["wow"], strings=26, low=24)
    tune(sc, [1], c["wow"] + .5, .26, EP, 38, t1)
    # ---- and the pushy guy?
    slouch(sc, c["pushy"] + .05, c["poof"] - .1, .28)
    gliss(sc, c["poof"] - .05, lo="G3", n=12, step=.028, vel=36, scale=(0, 2, 4, 5, 7, 9, 11), root="G", ch=HARP)
    big_hit(sc, c["poof"] + .3, G, vel=50, crash=16, brass=False)
    t0, t1 = c["saved"], c["nothing"]
    comp(sc, [4, 5, 6], t0 + .05, .27, 1.05, t1)
    tune(sc, [4, 5, 6], t0 + .05, .27, STRINGS, 34, t1)
    tune(sc, [4, 5, 6], t0 + .05, .27, EP, 38, t1)
    # ---- "Nothing, Tess."  Two notes of the last bar, and no third
    t0, t1 = c["nothing"], c["never"]
    pad(sc, D7, t0, t1 - t0, strings=20, low=20)
    sc.note(EP, "A5", end("Nothing, Tess.") + .06, .5, 40)
    sc.note(EP, "F#5", end("Nothing, Tess.") + .4, 1.4, 40)
    t0, t1 = t1, c["saw"]
    sc.chord(STRINGS2, ["D2", "D3"], t0, t1 - t0, 24)
    sc.chord(TREM, ["F#4", "C5"], t0, t1 - t0, 16)
    for i in range(4):                      # a heart
        drum(sc, KICK, t0 + .2 + .5 * i, 44, .1)
        drum(sc, KICK, t0 + .34 + .5 * i, 32, .1)
    t0, p = t1, c["petal"]
    sc.chord(TREM, ["F#4", "A4", "C5"], t0, p - t0 - .1, 20)
    tiptoe(sc, t0 + .1, p - .3, .26, ("D3", "F#3", "A3", "C4"), 32)
    big_hit(sc, p + .02, G, vel=70, crash=26, brass=False, choir=28)
    for ch, nm, v in ((EP, "G5", 52), (CELESTA, "G5", 46), (GLOCK, "G6", 34), (STRINGS, "G5", 44)):      # there it is
        sc.note(ch, nm, p + .02, 1.5, v)
    shimmer(sc, p + .1, 30)
    # ---- Wes?
    t0, t1 = c["wes"], c["forty"]
    pad(sc, C, t0, t1 - t0, strings=26, low=24, cello=28)
    m = at("trying to say") - .08
    pad(sc, AM, t1, m - t1, strings=22, low=22)
    tune(sc, [0], t1 + .06, .2, PIANO, 34, m)
    t0, t1 = m, c["practiced"]                      # up, down, up, down
    ln = (t1 - t0) / 12
    for i, nm in enumerate(("D3", "F#3", "A3", "D4", "A3", "D3", "E3", "G#3", "B3", "E4", "B3", "E3")):
        sc.note(PIZZ, nm, t0 + ln * i, ln * .7, 46)
        sc.note(BOX, sh(nm, 1), t0 + ln * i, ln * .7, 28)
    t0, t1 = t1, c["sat"]
    for i, ch_ in enumerate((EM, C)):
        pad(sc, ch_, t0 + (t1 - t0) / 2 * i, (t1 - t0) / 2, strings=22, low=22)
    tune(sc, [4, 5], t0 + .06, .34, CELESTA, 38, t1)
    tune(sc, [4, 5], t0 + .06, .34, PIANO, 28, t1)
    # ---- hi.  I'm Tess
    t0, t1 = c["sat"], c["years"]
    for i, ch_ in enumerate((G, EM, C, D7)):
        a = t0 + (t1 - t0) / 4 * i
        pad(sc, ch_, a, (t1 - t0) / 4, strings=26, low=24, cello=30)
        for k in range(6):
            sc.note(HARP, sh(ch_[1][(0, 1, 2, 3, 2, 1)[k]], 1), a + (t1 - t0) / 24 * k, .5, 24)
    tune(sc, [4, 5, 6], t0 + .06, .41, EP, 40, at("wow. That") - .1)
    shimmer(sc, at("wow. That") + .02, 32)
    # ---- three years
    t0, t1 = c["years"], c["today"]
    big_hit(sc, t0 + .04, G, vel=62, crash=26, brass=False, choir=24)
    comp(sc, [0, 1], t0 + .04, .25, 1.0, t1)
    tune(sc, [0, 1], t0 + .04, .25, STRINGS, 40, t1)
    t0, t1 = t1, c["forme"]
    pad(sc, C, t0, (t1 - t0) / 2, strings=30, low=26, cello=30)
    pad(sc, D7, t0 + (t1 - t0) / 2, (t1 - t0) / 2, strings=32, low=28, cello=30)
    for i, nm in enumerate(("G4", "B4", "D5", "G5")):                       # church bells, nearly
        sc.note(GLOCK, nm, t0 + .1 + .4 * i, .8, 34)
    t0, t1 = t1, c["late2"]
    tiptoe(sc, t0 + .02, t1, .1, ("D4", "E4", "F#4", "A4", "G4", "A4", "B4", "C5"), 40)
    timp_roll(sc, "D2", t0 + .2, t1 - .02, 20, 54, step=.05)
    # ---- SORRY I'M LATE, BABE!
    t0, t1 = t1, c["usual2"]
    big_hit(sc, t0 + .05, G, vel=74, crash=34, choir=26)
    comp(sc, [0, 1], t0 + .05, .25, 1.2, t1)
    for ch, v in ((STRINGS, 42), (EP, 40)):
        tune(sc, [0, 1], t0 + .05, .25, ch, v, t1)
    t0, ec = t1, c["endcard"]
    pad(sc, C, t0, (ec - t0) / 2, strings=30, low=28, cello=34)
    pad(sc, D7, t0 + (ec - t0) / 2, (ec - t0) / 2, strings=34, low=30, cello=34)
    gliss(sc, ec - .5, lo="D4", n=13, step=.036, vel=36, scale=(0, 2, 4, 5, 7, 9, 10), root="D", ch=HARP)

    # ---- THE END: the last four bars, and the last note
    u = (dur - ec - 1.0) / 14
    big_hit(sc, ec, G, vel=88, crash=42, choir=32)
    comp(sc, [4, 5, 6, 7], ec, u, 1.3, ec + 14 * u)
    for ch, v, o in ((STRINGS, 58, 0), (CELLO, 50, -1), (EP, 46, 0), (GLOCK, 26, 0)):
        tune(sc, [4, 5, 6, 7], ec, u, ch, v, o=o, skip=1)
    fin = ec + 14 * u
    big_hit(sc, fin, G, vel=78, crash=30, brass=False, choir=30)
    for ch, nm, v in ((EP, "G5", 54), (STRINGS, "G5", 56), (GLOCK, "G6", 36)):
        sc.note(ch, nm, fin, dur - fin, v)
    sc.save(path)


if __name__ == "__main__":
    CUES, NS = CP2.load_cues(sys.argv[1])
    build(CUES, NS, sys.argv[2])
    print("score ->", sys.argv[2])
