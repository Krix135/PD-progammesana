"""Compose the score for "The Two Coffees" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

A little cafe waltz in G.  Its tune is a question: it climbs D G A B, comes down
again, and stops on the leading tone (F#) without going home.  It does that all
through the film, because nobody has told Nico the answer yet.  The missing last
note, G, is played for the first time right after "I did."  From then on a cello
asks (Frank) and a celesta answers (Dot); in the last scene a plucked string asks
(Nico) and a glockenspiel answers (Elena), and the end card is the whole band
playing it all the way home.

usage: python3 tools/compose_coffee.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("umbrella-girl", "rival", "secret-santa", "class-photos"):
    sys.path.insert(0, os.path.join(HERE, "..", "..", d, "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_photos import (BASS, BOX, BRASS, CELESTA, CELLO, GLOCK, HARP, HAT, KICK, OOH, PIANO, PIZZ,  # noqa
                            SHAKER, SNARE, STRINGS, STRINGS2, SUS, TREM, Score, big_hit, drum, gliss, pad, ping,
                            roll, sh, timp_roll)
from compose_rival import EP  # noqa: E402

G = ("G1", ["D3", "G3", "B3", "D4"])
EM = ("E1", ["E3", "G3", "B3", "D4"])
AM = ("A1", ["E3", "G3", "C4", "E4"])
D7 = ("D2", ["D3", "F#3", "A3", "C4"])
CM = ("C2", ["E3", "G3", "B3", "E4"])
CMI = ("C2", ["D#3", "G3", "A3", "D#4"])
LOOP = [G, EM, AM, D7]
# twelve beats: the question, and its almost-answer; it stops one note from home
ASK = [("D5", 0, 1), ("G5", 1, 1), ("A5", 2, 1), ("B5", 3, 3)]
REPLY = [("C6", 6, 1), ("B5", 7, 1), ("A5", 8, 1), ("F#5", 9, 3)]
TUNE = ASK + REPLY


def waltz(sc, t0, t1, u, bars=LOOP, vel=1.0, keys=PIANO, brushes=True, full=False):
    """oom-pah-pah, u seconds a beat"""
    t, i = t0, 0
    while t < t1 - 0.08:
        root, tones = bars[i % len(bars)]
        e = min(t + 3 * u, t1)
        sc.note(BASS, sh(root, 1), t, min(1.6 * u, e - t), int(52 * vel))
        for k in (1, 2):
            if t + k * u < e - 0.05:
                sc.chord(keys, tones[1:], t + k * u, min(.6 * u, e - t - k * u), int((32 if k == 1 else 28) * vel))
        if brushes:
            for k, d, v in ((0, KICK, 44 if full else 30), (1, SNARE, 20), (2, SNARE, 17), (1.66, HAT, 18), (2.66, HAT, 20)):
                if t + k * u < e - 0.03:
                    drum(sc, d, t + k * u, int(v * vel * (1.3 if full else 1)), 0.08)
            if full:
                for k in range(3):
                    if t + k * u < e - 0.03:
                        drum(sc, SHAKER, t + k * u, int(26 * vel), .06)
        t += 3 * u
        i += 1


def play(sc, notes, t0, u, ch, vel, t1=1e9, o=0, b0=0):
    for nm, b, ln in notes:
        t = t0 + (b - b0) * u
        if b >= b0 and t < t1 - 0.05:
            sc.note(ch, sh(nm, o) if o else nm, t, min(ln * u * .95, t1 - t), vel)


def home(sc, t, vel=44, chs=(CELESTA, BOX), o=0, ln=1.2):
    """the last note"""
    for ch in chs:
        sc.note(ch, sh("G5", o) if o else "G5", t, ln, vel)


def shimmer(sc, t, vel=34, lo="G5"):
    gliss(sc, t, lo=lo, n=9, step=.032, vel=vel, scale=(0, 2, 4, 7, 9), root="G", ch=GLOCK)
    gliss(sc, t + .02, lo=sh(lo, -1), n=11, step=.03, vel=vel - 6, scale=(0, 2, 4, 7, 9), root="G", ch=HARP)


def tiptoe(sc, t0, t1, u, vel=36, notes=("E3", "G3", "B3", "G3", "A3", "F#3", "D#3", "B2")):
    t, i = t0, 0
    while t < t1 - .08:
        sc.note(PIZZ, notes[i % len(notes)], t, u * .6, vel + (6 if i % 4 == 0 else 0))
        t += u
        i += 1


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH, EP):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: the waltz; every day a chord; then alone, one piano
    t1 = c["everyday"]
    u = .30
    waltz(sc, .05, t1, u, [G], vel=1.0)
    play(sc, ASK, .05, u, PIANO, 44, t1)
    play(sc, ASK, .05, u, CELESTA, 24, t1)
    t0, t1 = t1, c["alone"]
    k = (t1 - t0) / 6
    for i, nm in enumerate(("B4", "D5", "G5", "A5", "B5", "D6")):
        sc.note(PIZZ, nm, t0 + k * i, .12, 38)
        sc.note(CELESTA, nm, t0 + k * i, .3, 26)
        drum(sc, HAT, t0 + k * i, 26, .05)
    pad(sc, EM, t0, t1 - t0, strings=20, low=22)
    t0, t1 = t1, c["iknew"]
    pad(sc, CMI, t0, t1 - t0, strings=26, low=24, cello=28)
    play(sc, [("G5", 0, 1), ("D#5", 1, 1), ("D5", 2, 3)], t0 + .1, .36, PIANO, 34, t1)
    t0, t1 = t1, c["wrong"]
    tiptoe(sc, t0 + .05, t1, .2, 34)
    e = c["wrong"] + .05
    sc.chord(TREM, ["F#4", "A4", "C5"], t1, end("I was so wrong.") - t1, 22)
    e = end("I was so wrong.") + .02
    sc.chord(PIANO, ["D2", "D3", "F#3", "C4"], e, .4, 50)
    drum(sc, KICK, e, 66)

    # ---- EVERY MORNING
    t0, t1 = c["eight"], c["order"]
    sc.note(CELESTA, "D5", t0 + .1, .5, 26)
    d = c["door"]
    u = .29
    waltz(sc, d + .05, t1, u, LOOP, vel=.72)
    play(sc, TUNE, d + .05, u, PIANO, 36, t1)
    t0, t1 = t1, c["him"]
    waltz(sc, t0 + .04, t1, .29, [CM, D7], vel=.6)
    for i, nm in enumerate(("A5", "B5")):                       # two (coffees)
        sc.note(PIZZ, nm, end("Two coffees, please.") + .02 + .13 * i, .15, 44)
        sc.note(CELESTA, nm, end("Two coffees, please.") + .02 + .13 * i, .3, 34)
    # ---- for nobody
    t0, t1 = t1, c["receipt"]
    b = at("And one for") - .1
    pad(sc, G, t0, b - t0, strings=22, low=22)
    sc.note(PIANO, "B4", end("One for him.") - .05, .6, 34)
    pad(sc, CMI, b, c["lost"] - b, strings=26, low=26, cello=26)
    sc.note(PIANO, "D#4", end("one for nobody.") + .02, .9, 38)
    pad(sc, EM, c["lost"], t1 - c["lost"], strings=26, low=26, cello=30)
    play(sc, [("B4", 0, 1), ("A4", 1, 1), ("G4", 2, 2)], c["lost"] + .1, .4, PIANO, 32, t1)
    # ---- the second cup's free; a heart
    t0, t1 = t1, c["same"]
    u = .27
    waltz(sc, t0 + .03, c["heart"], u, [AM, D7, G], vel=.62)
    play(sc, REPLY, t0 + .03, u, CELESTA, 26, c["heart"], b0=6)
    pad(sc, CM, c["heart"], t1 - c["heart"], strings=28, low=26, cello=30)
    play(sc, ASK, c["heart"] + .1, .24, EP, 32, t1)
    shimmer(sc, end("heart on it.") + .02, 32)
    # ---- wish me luck
    t0, t1 = t1, c["luck"]
    w = at("Wish me luck.") - .06
    waltz(sc, t0 + .03, w, .28, [G, D7], vel=.6)
    pad(sc, D7, w, t1 - w, strings=20, low=22)
    e = end("Wish me luck.") + .03
    play(sc, [("D5", 0, .5), ("G5", .5, .5), ("A5", 1, .5), ("B5", 1.5, 2)], e, .22, CELESTA, 38)
    t0, t1 = t1, c["rush"]
    tiptoe(sc, t0 + .05, t1, .24, 32)
    for i, nm in enumerate(("C#5", "D5")):
        sc.note(PIZZ, nm, end("With what?") + .03 + .15 * i, .14, 42)
    # ---- the rush
    t0, t1 = t1, c["clear"]
    waltz(sc, t0 + .02, t1, .155, [EM, AM, D7, G], vel=.95, full=True)
    play(sc, TUNE, t0 + .02, .155, PIZZ, 38, t1)
    play(sc, TUNE, t0 + .02, .155, GLOCK, 20, t1)

    # ---- THE CLUE
    t0, t1 = t1, c["lipstick"]
    sc.chord(STRINGS2, ["E2", "B2"], t0, t1 - t0, 24)
    tiptoe(sc, t0 + .05, end("Only one cup.") - .1, .23, 34)
    sc.note(CELESTA, "B5", end("Only one cup.") + .03, .8, 34)
    tiptoe(sc, c["other"] + .05, end("the next table. With") - .1, .23, 34)
    sc.note(CELESTA, "B5", end("the next table. With") + .02, .3, 32)
    sc.note(CELESTA, "D6", end("the next table. With") + .17, .6, 34)
    t0, t1 = t1, c["watched"]
    e = end("With lipstick on it.") + .04
    sc.chord(TREM, ["D#4", "F#4", "A4"], t0, e - t0, 20)
    big_hit(sc, e, ("B0", ["D#3", "F#3", "A3", "B3"]), vel=54, crash=16, brass=True)
    # ---- he watches
    t0, t1 = t1, c["seat"]
    tiptoe(sc, t0 + .05, c["tie"], .21, 36)
    sc.chord(STRINGS2, ["E2", "B2"], t0, c["tie"] - t0, 22)
    waltz(sc, c["tie"] + .03, t1, .29, [G, EM, AM, D7, G, D7], vel=.62)
    play(sc, TUNE, c["tie"] + .03, .29, CELLO, 40, c["walk"], o=-1)
    pad(sc, CM, c["walk"], at("old lady by") - c["walk"], strings=22, low=0)
    pad(sc, D7, at("old lady by"), t1 - at("old lady by"), strings=26, low=0, cello=28)
    # ---- is this seat taken?   that depends.
    t0, t1 = t1, c["depends"]
    q = at("Is this seat")
    pad(sc, G, t0, q - t0, strings=20, low=22)
    pad(sc, EM, q, t1 - q, strings=20, low=22)
    play(sc, ASK[:3], end("Excuse me.") - .12, .13, CELLO, 34, o=-1)
    sc.note(CELLO, "B4", end("Is this seat taken?") + .03, .7, 44)
    t0, t1 = t1, c["laughed"]
    pad(sc, AM, t0, at("Who's asking?") - t0, strings=20, low=22)
    pad(sc, D7, at("Who's asking?"), t1 - at("Who's asking?"), strings=22, low=22)
    play(sc, [("C6", 0, 1), ("B5", 1, 1), ("A5", 2, 1)], end("That depends.") + .02, .12, CELESTA, 34)
    e = end("Who's asking?") + .03
    sc.note(CELESTA, "F#5", e, .7, 44)
    sc.note(BOX, "F#5", e, .7, 34)
    # ---- she laughed, he blushed, I nearly dropped a tray
    t0, t1 = t1, c["sugar"]
    u = .19
    waltz(sc, t0 + .02, c["tray"], u, [G, CM], vel=.85, full=True)
    play(sc, TUNE, t0 + .02, u, PIZZ, 40, c["tray"])
    w = c["wobble"]
    for i in range(10):
        sc.note(PIZZ, ("B4", "C5")[i % 2], w + .05 + .075 * i, .06, 44 - 2 * i)
    sc.chord(TREM, ["F#4", "A4", "C5"], c["tray"], t1 - c["tray"], 18)
    # ---- a whisper
    t0, t1 = t1, c["did"]
    tiptoe(sc, t0 + .05, c["marry"], .22, 32)
    waltz(sc, c["marry"] + .02, end("marry her!"), .2, [AM, D7], vel=.6)
    sc.note(CELESTA, "F#5", end("marry her!") + .03, .5, 38)

    # ---- I DID.  the tune gets home
    t0, t1 = t1, c["years"]
    sc.note(STRINGS2, "D2", t0, c["ring"] - t0, 22)
    e = c["ring"]
    pad(sc, G, e, c["years"] + 1.0 - e, strings=36, low=34, cello=40)
    home(sc, e, 54, (CELESTA, BOX, PIANO))
    sc.note(CELLO, "G3", e, 1.2, 44)
    shimmer(sc, e + .1, 30)
    e2 = end("Fifty-five years ago.") + .03
    pad(sc, CM, c["years"] + 1.0, e2 - c["years"] - 1.0, strings=30, low=30, cello=34)
    big_hit(sc, e2, G, vel=56, crash=20, brass=False, choir=30)
    # ---- what?!
    e = end("What?! We") + .03
    sc.chord(BRASS, ["F#3", "A3", "C4", "D#4"], e, .25, 44)
    sc.chord(PIANO, ["D2", "D3", "A3", "C4"], e, .3, 56)
    drum(sc, KICK, e, 74)
    # ---- five minutes apart
    t0, t1 = c["leave"], c["again"]
    u = .27
    waltz(sc, t0 + .03, t1, u, LOOP, vel=.62)
    play(sc, TUNE, t0 + .03, u, PIZZ, 34, t1)
    t0, t1 = t1, c["why"]
    waltz(sc, t0 + .03, t1, .3, [G, EM, AM, D7], vel=.6)
    play(sc, ASK, t0 + .03, .3, CELLO, 38, t1, o=-1)
    play(sc, REPLY, t0 + .03, .3, CELESTA, 34, t1)
    pad(sc, G, t0, t1 - t0, strings=18, low=0)
    sc.chord(STRINGS2, ["A1", "E2"], t1, c["yes"] - t1, 24)
    sc.note(CELESTA, "F#5", end("But why?") + .03, .5, 30)
    # ---- 1971
    t0, t1 = c["yes"], c["once"]
    y = end("Her saying yes") + .02
    pad(sc, AM, t0, y - t0, strings=24, low=26)
    home(sc, y, 34, (CELESTA, BOX))
    u = (t1 - y) / 9
    waltz(sc, y, t1, u, [G, CM, D7], vel=.6, keys=EP)
    play(sc, ASK, y, u, STRINGS, 30, t1)
    pad(sc, G, y, 3 * u, strings=0, low=28, cello=34)
    shimmer(sc, end("of my life.") + .02, 28)
    # ---- why would I only do it once?
    t0, t1 = t1, c["night"]
    e = end("Why would I only do it once?") + .03
    half = (e - t0) / 2
    pad(sc, CM, t0, half, strings=32, low=30, cello=36)
    pad(sc, D7, t0 + half, half, strings=36, low=32, cello=38)
    play(sc, [("C6", 0, 1), ("B5", 1, 1), ("A5", 2, 1), ("F#5", 3, 1)], t0 + .1, half * 2 / 4.2, EP, 28)
    big_hit(sc, e, G, vel=58, crash=18, brass=False, choir=36)
    home(sc, e, 48, (CELESTA, BOX, HARP))

    # ---- THE NIGHT; two coffees
    t0, t1 = t1, c["made"]
    pad(sc, EM, t0, t1 - t0, strings=22, low=24)
    play(sc, ASK, t0 + .1, .34, BOX, 34, t1)
    t0, t1 = t1, c["luck2"]
    h = c["hearts2"]
    sc.chord(TREM, ["A3", "C4", "E4"], t0, h[0] - t0, 18)
    waltz(sc, h[0], t1, .3, [AM, D7], vel=.75)
    for i, nm in enumerate(("A5", "B5")):
        for ch in (CELESTA, PIZZ):
            sc.note(ch, nm, end("two coffees. Wish") + .02 + .14 * i, .3, 42)
    t0, t1 = t1, c["seat2"]
    pad(sc, D7, t0, t1 - t0, strings=24, low=26)
    play(sc, [("D5", 0, .5), ("G5", .5, .5), ("A5", 1, .5), ("B5", 1.5, 2)], end("Wish me luck.", 1) + .03, .16, CELESTA, 40)
    # ---- is this seat taken?
    t0, t1 = t1, c["depends2"]
    q = at("Is this seat", 1)
    pad(sc, G, t0, q - t0, strings=22, low=24)
    pad(sc, EM, q, t1 - q, strings=24, low=24)
    play(sc, ASK[:3], end("Excuse me.", 1) - .1, .12, PIZZ, 40)
    sc.note(PIZZ, "B5", end("Is this seat taken?", 1) + .03, .4, 48)
    sc.note(PIANO, "B4", end("Is this seat taken?", 1) + .03, .6, 36)
    t0, t1 = t1, c["endcard"]
    wa = at("Who's asking?", 1)
    e = end("Who's asking?", 1) + .03
    pad(sc, AM, t0, wa - t0, strings=26, low=26)
    pad(sc, D7, wa, t1 - wa, strings=32, low=30, cello=36)
    play(sc, [("C6", 0, 1), ("B5", 1, 1), ("A5", 2, 1)], end("That depends.", 1) + .02, .12, GLOCK, 32)
    sc.note(GLOCK, "F#5", e, .4, 44)
    sc.note(CELESTA, "F#5", e, .4, 46)
    timp_roll(sc, "D2", e, t1 - .02, 24, 56, step=.05)

    # ---- THE END: all the way home
    ec = c["endcard"]
    big_hit(sc, ec, G, vel=90, crash=46, choir=34)
    home(sc, ec, 60, (CELESTA, GLOCK, BOX), ln=.5)
    u = .232
    ta = ec + .02
    waltz(sc, ta, ta + 12 * u, u, LOOP, vel=1.2, full=True)
    for ch, vv, o in ((STRINGS, 52, 0), (GLOCK, 32, 0), (PIANO, 46, 0), (BRASS, 28, -1), (PIZZ, 38, 0)):
        play(sc, TUNE, ta, u, ch, vv, o=o)
    fin = ta + 12 * u
    big_hit(sc, fin, G, vel=84, crash=34, brass=False, choir=32)
    home(sc, fin, 62, (CELESTA, BOX, GLOCK, PIANO), ln=1.4)
    sc.chord(STRINGS, ["G3", "B3", "D4", "G4"], fin, dur - fin, 40)
    for i, nm in enumerate(("D6", "G6")):                       # two coffees
        sc.note(CELESTA, nm, fin + .5 + .15 * i, .5, 44)
    sc.ramp(STRINGS, 11, fin + .3, dur - .05, 100, 20)
    sc.ramp(OOH, 11, fin + .3, dur - .05, 100, 0)
    sc.save(path)


if __name__ == "__main__":
    CUES, NS = CP2.load_cues(sys.argv[1])
    build(CUES, NS, sys.argv[2])
    print("score ->", sys.argv[2])
