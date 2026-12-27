"""Compose the score for "The Crosswords" as MIDI, placed on the edit's cue times
(60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

One tune in D, for two.  Arthur is a cello: he plays all of it except the last
note, and stops, "stuck".  Nell is a celesta: she plays the last note, D, every
time.  In the winter the cello is gone, and her note comes in on its own.  When
she solves his last crossword, the cello plays the last note itself: he knew it
all along.  At the end Nell plays the tune and leaves the last note out, and a
glockenspiel (Poppy) puts it in.

usage: python3 tools/compose_crosswords.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("umbrella-girl", "rival", "secret-santa", "class-photos"):
    sys.path.insert(0, os.path.join(HERE, "..", "..", d, "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_photos import (BASS, BOX, BRASS, CELESTA, CELLO, GLOCK, HARP, HAT, KICK, OOH, PIANO, PIZZ,  # noqa
                            SHAKER, SNARE, STRINGS, STRINGS2, TREM, Score, big_hit, drum, gliss, pad, sh, timp_roll)
from compose_rival import EP  # noqa: E402

D = ("D2", ["F#3", "A3", "D4", "F#4"])
BM = ("B1", ["F#3", "B3", "D4", "F#4"])
GM = ("G1", ["D3", "G3", "B3", "D4"])
GMI = ("G1", ["D3", "G3", "A#3", "D4"])
A7 = ("A1", ["E3", "G3", "C#4", "E4"])
EM = ("E2", ["E3", "G3", "B3", "E4"])
FS = ("F#1", ["F#3", "A3", "C#4", "E4"])
LOOP = [D, BM, GM, A7]
# his: everything but the last note.  hers: the last note
HIS = [("F#5", 0, 1), ("E5", 1, .5), ("F#5", 1.5, .5), ("A5", 2, 2), ("G5", 4, 1), ("F#5", 5, .5), ("G5", 5.5, .5), ("E5", 6, 1.8)]
LAST = "D5"


def play(sc, notes, t0, u, ch, vel, t1=1e9, o=0):
    for nm, b, ln in notes:
        t = t0 + b * u
        if t < t1 - .05:
            sc.note(ch, sh(nm, o) if o else nm, t, min(ln * u * .96, t1 - t), vel)


def arp(sc, t0, t1, u, bars=LOOP, vel=30, ch=PIANO, bass=True, per=8):
    """broken chords, u seconds a note"""
    t, i = t0, 0
    while t < t1 - .06:
        root, tn_ = bars[(i // per) % len(bars)]
        if bass and i % per == 0:
            sc.note(ch, sh(root, 1), t, min(per * u, t1 - t), vel + 6)
        sc.note(ch, tn_[(0, 2, 1, 3, 2, 3, 1, 2)[i % 8]], t, min(2 * u, t1 - t), vel - (0 if i % 2 == 0 else 4))
        t += u
        i += 1


def waltz(sc, t0, t1, u, bars=LOOP, vel=1.0, full=False, keys=PIANO):
    t, i = t0, 0
    while t < t1 - .08:
        root, tn_ = bars[i % len(bars)]
        sc.note(BASS, sh(root, 1), t, min(1.6 * u, t1 - t), int(54 * vel))
        for k in (1, 2):
            if t + k * u < t1 - .05:
                sc.chord(keys, tn_[1:], t + k * u, min(.6 * u, t1 - t - k * u), int((34 if k == 1 else 29) * vel))
        for k, dr, v in ((0, KICK, 42 if full else 26), (1, SNARE, 20), (2, SNARE, 17), (1.66, HAT, 18), (2.66, HAT, 20)):
            if t + k * u < t1 - .03:
                drum(sc, dr, t + k * u, int(v * vel * (1.3 if full else .9)), .08)
        t += 3 * u
        i += 1


def shimmer(sc, t, vel=32, lo="D5"):
    gliss(sc, t, lo=lo, n=9, step=.032, vel=vel, scale=(0, 2, 4, 7, 9), root="D", ch=GLOCK)
    gliss(sc, t + .02, lo=sh(lo, -1), n=11, step=.03, vel=vel - 6, scale=(0, 2, 4, 7, 9), root="D", ch=HARP)


def hers(sc, t, vel=42, ln=1.2, o=0):
    for ch in (CELESTA, BOX):
        sc.note(ch, sh(LAST, o) if o else LAST, t, ln, vel)


def tiptoe(sc, t0, t1, u, vel=34, notes=("D3", "F#3", "A3", "F#3", "B2", "D3", "F#3", "D3")):
    t, i = t0, 0
    while t < t1 - .08:
        sc.note(PIZZ, notes[i % len(notes)], t, u * .6, vel + (6 if i % 4 == 0 else 0))
        t += u
        i += 1


def words(sc, starts, notes, ch=CELESTA, vel=36):
    for t, nm in zip(starts, notes):
        sc.note(ch, nm, t, .5, vel)
        sc.note(PIZZ, sh(nm, -1), t, .15, vel - 4)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH, EP):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: the tune, on a piano; a year goes by; the last one
    pad(sc, BM, .02, c["lid"], strings=20, low=24)
    play(sc, HIS, .05, .36, PIANO, 40, c["oneday"])
    shimmer(sc, c["lid"] + .55, 26)
    pad(sc, GM, c["lid"], c["oneday"] - c["lid"], strings=26, low=26, cello=28)
    t0, t1 = c["oneday"], c["last"] - .12
    for i in range(16):
        t = t0 + (t1 - t0) * i / 16
        nm = ("D4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5")[i % 8]
        sc.note(PIZZ, sh(nm, i // 8), t, .1, 34)
        sc.note(CELESTA, sh(nm, i // 8), t, .2, 22)
    pad(sc, A7, t0, t1 - t0, strings=20, low=24)
    t0, t1 = c["last"], c["secret"]
    sc.chord(TREM, ["F#4", "A4", "C#5"], t0, t1 - t0, 20)
    sc.note(STRINGS2, "F#2", t0, t1 - t0, 26)
    e = end("his secret.") + .02
    pad(sc, GMI, t1, e - t1, strings=24, low=26)
    big_hit(sc, e, BM, vel=50, crash=12, brass=False, choir=26)
    sc.note(CELLO, "E4", e, .8, 34)

    # ---- FORTY-SIX YEARS: he plays, she finishes
    t0, t1 = c["years"], c["every"]
    arp(sc, t0 + .03, t1, .15, vel=32)
    play(sc, HIS, t0 + .05, .32, CELLO, 44, t1, o=-1)
    hers(sc, t0 + .05 + 7.9 * .32, 38)
    pad(sc, D, t0, t1 - t0, strings=14, low=0)
    t0, t1 = t1, c["stuck"]
    arp(sc, t0 + .03, t1, .15, [GM, A7], vel=28)
    sc.note(CELLO, "E4", at("morning... Sweetheart?") + .3, t1 - at("morning... Sweetheart?") - .3, 38)
    t0, t1 = t1, c["finish"]                                      # stuck
    tiptoe(sc, t0 + .05, t1, .27, 30)
    play(sc, HIS[4:], at("one. So") - .55, .22, CELLO, 40, t1, o=-1)
    b = c["blank3"] + [c["without"]]
    for i, ch in enumerate((GM, A7, D)):                            # three years, the same last note
        pad(sc, ch, b[i], b[i + 1] - b[i], strings=22, low=24)
        hers(sc, end("finish it.") + .03 if i == 2 else b[i] + .5, (30, 38, 46)[i], .5, o=(0, 0, 1)[i])
    t0, t1 = c["without"], c["autumn"]
    pad(sc, GM, t0, (t1 - t0) / 2, strings=26, low=26, cello=30)
    pad(sc, D, t0 + (t1 - t0) / 2, (t1 - t0) / 2, strings=26, low=26, cello=30)
    arp(sc, t0, t1, .16, [GM, D], vel=24, bass=False)

    # ---- AUTUMN, WINTER: the cello stops
    t0, t1 = c["autumn"], c["letters"]
    arp(sc, t0 + .03, t1, .19, [BM, FS, GM], vel=30)
    play(sc, HIS[:6], t0 + .05, .4, CELLO, 38, t1, o=-1)
    t0, t1 = t1, c["winter"]
    pad(sc, GM, t0, t1 - t0, strings=20, low=24)
    for i, nm in enumerate(("A5", "B5", "D6")):
        sc.note(CELESTA, nm, end("Just writing letters.") + .04 + .12 * i, .4, 30)
    t0, t1 = t1, c["empty"]
    pad(sc, BM, t0, t1 - t0, strings=22, low=26)
    play(sc, HIS[:4], t0 + .1, .36, PIANO, 32, t1)
    sc.chord(STRINGS2, ["G1", "G2"], c["empty"], c["tea"] - c["empty"], 26)
    sc.note(PIANO, "A#4", end("an empty chair.") + .02, 1.0, 30)
    t0, t1 = c["tea"], c["desk"]
    pad(sc, BM, t0, t1 - t0, strings=16, low=20)
    play(sc, HIS[4:], t0 + .1, .3, PIANO, 28, t1)
    sc.note(CELESTA, LAST, end("cups of tea.") + .1, 1.2, 36)      # hers, on its own

    # ---- THE BOX
    t0, t1 = t1, c["label"]
    sc.chord(TREM, ["D4", "F#4", "A4"], t0, t1 - t0, 18)
    tiptoe(sc, t0 + .05, c["drawer"], .24, 30)
    pad(sc, GM, t1, c["all365"] - t1, strings=26, low=26, cello=32)
    for t, nm in ((at("Nell. One"), "F#5"), (at("day. Three"), "E5")):
        sc.note(BOX, nm, t, .8, 36)
    t0, t1 = c["all365"], c["byhand"]
    n = int((t1 - t0 - .3) / .085)
    for i in range(n):
        nm = ("D4", "E4", "F#4", "A4", "B4")[i % 5]
        sc.note(PIZZ, sh(nm, min(2, i // 10)), t0 + .1 + .085 * i, .08, 30 + i // 3)
        sc.note(HARP, sh(nm, min(2, i // 10)), t0 + .1 + .085 * i, .2, 24 + i // 3)
    pad(sc, A7, t0, t1 - t0, strings=28, low=28)
    e = end("sixty-five crosswords.") + .03
    big_hit(sc, e, D, vel=62, crash=20, brass=False, choir=32)
    pad(sc, D, c["byhand"], c["first"] - c["byhand"], strings=28, low=26, cello=34)
    play(sc, HIS[:4], c["byhand"] + .1, .3, EP, 30, c["first"])
    # ---- the first one
    t0, t1 = c["first"], c["good"]
    tiptoe(sc, t0 + .05, t1, .22, 32)
    t0, t1 = t1, c["answers"]
    st = [at("Good. Morning."), at("Morning. Gorgeous."), at("Gorgeous. The")]
    for t, u_, ch in zip(st, st[1:] + [t1], (GM, A7, D)):
        pad(sc, ch, t - .05, u_ - t, strings=24, low=24)
    words(sc, [end("Good. Morning.") - .55, end("Morning. Gorgeous.") - .5, end("Gorgeous. The") - .35], ("B5", "C#6", "D6"))
    t0, t1 = t1, c["tome"]
    for i, nm in enumerate(("F#5", "A5", "D6")):
        for ch in (CELESTA, GLOCK):
            sc.note(ch, nm, t0 + .1 + .28 * i, .6, 40 if ch == CELESTA else 26)
    pad(sc, GM, t0, t1 - t0, strings=28, low=28, cello=34)
    e = end("To me!") + .02
    pad(sc, A7, t1, e - t1, strings=28, low=26)
    big_hit(sc, e, D, vel=58, crash=20, brass=False, choir=30)
    shimmer(sc, e + .04, 30)

    # ---- A YEAR OF THEM
    u = .185
    waltz(sc, c["umbrella"] + .02, c["idid"], u, [D, GM, EM, A7], vel=.62)
    words(sc, [at("Take your umbrella."), at("your umbrella."), at("umbrella. And")], ("A5", "B5", "D6"))
    sc.note(GLOCK, "A5", end("it rained!") + .02, .3, 34)
    sc.note(GLOCK, "D6", end("it rained!") + .14, .5, 34)
    words(sc, [at("Eat the cake."), at("the cake. It"), at("cake. It")], ("B5", "C#6", "E6"))
    e = end("my birthday.") + .02
    for i, nm in enumerate(("D5", "F#5", "A5", "D6")):
        sc.note(CELESTA, nm, e + .07 * i, .4, 38)
    words(sc, [at("Wear the red"), at("the red dress."), at("red dress. Dance"), at("dress. Dance")], ("A5", "B5", "C#6", "D6"))
    words(sc, [at("Dance around the"), at("around the kitchen."), at("the kitchen. So"), at("kitchen. So")], ("B5", "C#6", "D6", "E6"))
    t0, t1 = c["idid"], c["breakfast"]
    u = .1689
    big_hit(sc, t0 + .02, D, vel=60, crash=26, brass=False)
    waltz(sc, t0 + .02, t1, u, [D, GM], vel=1.05, full=True)
    for i, nm in enumerate(("F#5", "A5", "D6", "B5", "A5", "F#5")):
        sc.note(STRINGS, nm, t0 + .02 + u * i, u * .9, 44)
        sc.note(PIZZ, nm, t0 + .02 + u * i, u * .9, 40)
    # ---- breakfast with my husband: he comes back in
    t0, t1 = c["breakfast"], c["lastone"]
    w = at("with my husband.")
    arp(sc, t0 + .03, t1, .15, [GM, D, EM, A7, BM], vel=28)
    k = (w - t0) / 2
    pad(sc, GM, t0, k, strings=26, low=26)
    pad(sc, A7, t0 + k, k, strings=28, low=26)
    pad(sc, D, w, t1 - w, strings=32, low=28, cello=0)
    sc.chord(OOH, ["A4", "D5", "F#5"], w + .2, t1 - w - .2, 30)
    play(sc, HIS[:4], w + .05, .36, CELLO, 46, t1, o=-1)

    # ---- THE LAST ONE
    t0, t1 = t1, c["never"]
    sc.chord(TREM, ["F#4", "A4", "C#5"], t0, t1 - t0, 16)
    sc.note(STRINGS2, "F#2", t0, t1 - t0, 24)
    s1, s2, s3 = at("Never. Stuck."), at("Stuck. Sweetheart."), at("Sweetheart. I")
    pad(sc, BM, s1 - .05, s2 - s1, strings=20, low=26)
    pad(sc, GM, s2 - .05, s3 - s2, strings=22, low=28)
    e = end("Stuck. Sweetheart.") + .06
    pad(sc, A7, s3 - .05, e - s3 + .05, strings=24, low=28)
    for t, nm in ((end("Never. Stuck.") + .1, "G4"), (end("Stuck.") + .1, "F#4")):
        sc.note(CELLO, nm, t, .5, 42)
    sc.note(CELLO, "E4", s3 - .25, e - s3 + .2, 40)
    big_hit(sc, e, D, vel=56, crash=16, brass=False, choir=36)      # he plays it himself
    for nm in ("D4", "D3"):
        sc.note(CELLO, nm, e, 1.1, 58)
    sc.note(PIANO, "D5", e, 1.2, 44)
    # ---- I just wanted you to sit with me: both of them
    t0, t1 = c["sitme"], c["sithere"]
    half = (t1 - t0) / 2
    pad(sc, GM, t0, half, strings=30, low=28)
    pad(sc, A7, t0 + half, half, strings=32, low=30)
    play(sc, HIS, t0 + .05, (t1 - t0) / 8, CELLO, 44, t1, o=-1)
    for i, t in enumerate(c["clips"]):                              # sit. here. love.
        nm = ("F#5", "E5", "D5")[i]
        for ch, v in ((CELESTA, 46), (BOX, 36), (PIANO, 40)):
            sc.note(ch, nm, t, .5 if i < 2 else 1.4, v)
        pad(sc, (BM, A7, D)[i], t, (.36, .36, c["morning"] - t)[i], strings=30, low=28, cello=36)
    sc.chord(OOH, ["A4", "D5", "F#5"], c["clips"][2], c["morning"] - c["clips"][2], 38)
    shimmer(sc, c["clips"][2] + .05, 28)

    # ---- THIS MORNING: she plays it now, and leaves the last note
    t0, t1 = c["morning"], c["except_"]
    arp(sc, t0 + .03, t1, .15, vel=30)
    play(sc, HIS, t0 + .05, (t1 - t0) / 8, CELESTA, 36, t1)
    t0, t1 = t1, c["poppy"]
    pad(sc, A7, t0, t1 - t0, strings=22, low=22)
    sc.note(CELESTA, "E5", end("one word.") + .03, .7, 42)
    t0, t1 = t1, c["easy"]
    tiptoe(sc, t0 + .05, t1, .24, 32)
    play(sc, HIS[4:], at("one. That's") - .3, .16, CELESTA, 38, t1)
    t0, t1 = t1, c["endcard"]
    waltz(sc, t0 + .02, t1 - .3, .19, [GM, EM, A7], vel=.8, full=True)
    for i, nm in enumerate(("E5", "F#5", "G5", "A5")):
        sc.note(GLOCK, nm, end("easy, Grandma!") - .1 + .08 * i, .1, 34)
    timp_roll(sc, "D2", t1 - .5, t1 - .02, 24, 54, step=.05)

    # ---- THE END: Poppy's note, and everybody
    ec = t1
    big_hit(sc, ec, D, vel=86, crash=42, choir=32)
    for ch, v in ((GLOCK, 54), (CELESTA, 58), (BOX, 44)):
        sc.note(ch, "D6", ec, .6, v)
    u = .29
    ta = ec + .03
    for i, ch in enumerate(LOOP):
        pad(sc, ch, ta + 2 * u * i, 2 * u, strings=30, low=30)
    arp(sc, ta, ta + 8 * u, u / 2, LOOP, vel=42, per=4)
    for ch, v, o in ((CELLO, 54, -1), (STRINGS, 44, 0), (PIANO, 44, 0), (GLOCK, 26, 0)):
        play(sc, HIS, ta, u, ch, v, o=o)
    fin = ta + 8 * u
    big_hit(sc, fin, D, vel=78, crash=30, brass=False, choir=34)
    for ch, v, nm in ((CELLO, 54, "D4"), (CELESTA, 58, "D5"), (GLOCK, 48, "D6"), (BOX, 44, "D5")):    # his, hers, Poppy's
        sc.note(ch, nm, fin, 1.3, v)
    sc.chord(STRINGS, ["F#3", "A3", "D4", "F#4"], fin, dur - fin, 38)
    sc.ramp(STRINGS, 11, fin + .3, dur - .05, 100, 20)
    sc.ramp(OOH, 11, fin + .3, dur - .05, 100, 0)
    sc.save(path)


if __name__ == "__main__":
    CUES, NS = CP2.load_cues(sys.argv[1])
    build(CUES, NS, sys.argv[2])
    print("score ->", sys.argv[2])
