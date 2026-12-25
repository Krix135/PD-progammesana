"""Compose the score for "The Matchmaker Dog" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

Olive barks twice.  The score has a two-note figure in the same rhythm, C5 F5:
the invitation.  It rings whenever the red ball turns up, from the first day, a
long time before anybody knows what it means.  It is also the first two notes of
Waffles's tune (C F C A C | D F D C ...), which he runs to all through the film;
so when he runs after her he is only finishing her sentence.

  hook       the tune, at a gallop; a climb up to forty-seven
  every day  a clock; he's gone; next door the tune slows down and gets a harp
  sorry      a small groove; coffee: electric piano
  the clue   the invitation, three times
  day 47     a sneaking bass; two barks, nothing else; the tune at a gallop
  trained    everything stops, then one hit
  the plan   the tune's notes, one per step, going up
  the lock   the tune on a music box, slow
  the end    no fence: strings; the invitation; the whole band

usage: python3 tools/compose_dog.py toon_edit.py OUT.mid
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

F = ("F1", ["F3", "A3", "C4", "F4"])
BB = ("A#1", ["F3", "A#3", "D4", "F4"])
GM = ("G1", ["D3", "G3", "A#3", "D4"])
C7 = ("C2", ["E3", "G3", "A#3", "C4"])
DM = ("D2", ["D3", "F3", "A3", "D4"])
LOOP = [F, BB, GM, C7]
TUNE = [("C5", 0, .5), ("F5", .5, 1), ("C5", 1.5, .5), ("A4", 2, 1), ("C5", 3, 1),
        ("D5", 4, .5), ("F5", 4.5, 1), ("D5", 5.5, .5), ("C5", 6, 2),
        ("A#4", 8, .5), ("D5", 8.5, 1), ("A#4", 9.5, .5), ("A4", 10, 1), ("F4", 11, 1),
        ("G4", 12, 1), ("A4", 13, .5), ("A#4", 13.5, .5), ("C5", 14, 2)]


def beat(sc, t0, t1, u, bars, vel=1.0, keys=EP, full=False, bass=BASS):
    """a lo-fi beat, u seconds a beat, a chord every four beats"""
    t, i = t0, 0
    while t < t1 - 0.08:
        root, tones = bars[i % len(bars)]
        e = min(t + 4 * u, t1)
        for k, ln in ((0, 1.4), (1.5, .5), (2.5, 1.2)):
            if t + k * u < e - 0.05:
                sc.note(bass, sh(root, 1), t + k * u, min(ln * u, e - t - k * u), int(50 * vel))
        for k in (0.0, 1.5, 3.0):
            if t + k * u < e - 0.05:
                sc.chord(keys, tones, t + k * u, min(1.1 * u, e - t - k * u), int((32 if k == 0 else 26) * vel))
        for k in range(8):
            tt = t + k * u / 2 + (0.03 if k % 2 else 0)
            if tt < e - 0.03:
                drum(sc, HAT, tt, int((24 if k % 2 else 32) * vel), 0.06)
                if full:
                    drum(sc, SHAKER, tt, int(26 * vel), 0.06)
        for k, d, v in ((0, KICK, 62), (2.5, KICK, 50), (1, SNARE, 34), (3, SNARE, 36)):
            if t + k * u < e - 0.03:
                drum(sc, d, t + k * u, int(v * vel * (1.15 if full else 1)), 0.12)
        t += 4 * u
        i += 1


def sneak(sc, t0, t1, u, vel=36, notes=("D3", "F3", "A3", "F3", "G3", "E3", "C#3", "A2")):
    t, i = t0, 0
    while t < t1 - 0.08:
        sc.note(PIZZ, notes[i % len(notes)], t, u * 0.6, vel + (6 if i % 4 == 0 else 0))
        if i % 2:
            drum(sc, HAT, t, 18, 0.05)
        t += u
        i += 1


def shrug(sc, t, vel=42):
    for k, nm in enumerate(("A4", "G#4")):
        sc.note(PIZZ, nm, t + 0.16 * k, 0.14, vel - 4 * k)
        sc.note(EP, sh(nm, -1), t + 0.16 * k, 0.14, vel - 8)


def tune(sc, t0, t1, u, ch, vel, b0=0, o=0):
    """the tune from beat b0, until t1"""
    for nm, b, ln in TUNE:
        t = t0 + (b - b0) * u
        if b >= b0 and t < t1 - 0.05:
            sc.note(ch, sh(nm, o) if o else nm, t, min(ln * u * 0.92, t1 - t), vel)


def invite(sc, t, vel=40, gap=0.17, chs=(CELESTA, PIZZ)):
    """two notes, the way she barks"""
    for ch in chs:
        sc.note(ch, "C5", t, 0.2, vel)
        sc.note(ch, "F5", t + gap, 0.5, vel + 3)


def shimmer(sc, t, vel=36, lo="C6"):
    gliss(sc, t, lo=lo, n=8, step=0.03, vel=vel, scale=(0, 2, 4, 7, 9), root="F", ch=GLOCK)
    gliss(sc, t + 0.02, lo=sh(lo, -1), n=10, step=0.03, vel=vel - 8, scale=(0, 2, 4, 7, 9), root="F", ch=HARP)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH, EP):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: at a gallop; then forty-seven days, going up
    t1 = c["count"]
    u = 0.21
    beat(sc, 0.05, t1, u, [F, BB, F, C7], vel=0.95, full=True)
    tune(sc, 0.05, t1, u, PIZZ, 48)
    tune(sc, 0.05, t1, u, GLOCK, 28)
    scale = ["F4", "G4", "A4", "A#4", "C5", "D5", "E5", "F5", "G5", "A5", "A#5", "C6"]
    for i, nm in enumerate(scale):
        t = t1 + 0.05 + (c["count_end"] - t1) * i / len(scale)
        sc.note(PIZZ, nm, t, 0.09, 30 + i)
        sc.note(CELESTA, nm, t, 0.12, 22 + i)
    pad(sc, C7, t1, c["count_end"] - t1 + 0.1, strings=20, low=24)
    e = end("find out why.") + 0.03
    sc.chord(TREM, ["E4", "G4", "A#4"], c["count_end"], e - c["count_end"], 20)
    invite(sc, e, 44)
    drum(sc, KICK, e, 60)
    drum(sc, KICK, e + 0.17, 66)

    # ---- WAFFLES
    t0, t1 = c["waffles"], c["five"]
    beat(sc, t0 + 0.04, t1, 0.235, [F], vel=0.62)
    tune(sc, t0 + 0.04, t1, 0.235, PIZZ, 40)
    # ---- five o'clock: a clock; and he's gone
    v = c["vanish"]
    sc.chord(STRINGS2, ["C2", "G2"], t1, v - t1, 24)
    for k in range(int((v - 0.1 - t1) / 0.25)):
        sc.note(PIZZ, ("C4", "G3")[k % 2], t1 + 0.05 + 0.25 * k, 0.12, 30)
    gliss(sc, v + 0.02, lo="C5", n=12, step=0.022, vel=34, scale=(0, 2, 4, 5, 7, 9, 11), root="F", ch=GLOCK)
    beat(sc, v + 0.04, c["nextdoor"], 0.13, [F], vel=0.7, full=True)
    # ---- next door
    t0, t1 = c["nextdoor"], c["cute"]
    u = (t1 - t0) / 8
    beat(sc, t0 + 0.02, t1, u, [F, BB], vel=0.6)
    tune(sc, t0 + 0.02, t1, u, PIZZ, 36)
    invite(sc, end("next door.") + 0.02, 30, chs=(CELESTA,))
    # ---- the cute neighbor: a harp and a choir, obviously
    t0, t1 = c["cute"], c["yours"]
    pad(sc, BB, t0, t1 - t0, strings=34, low=28, cello=34)
    sc.chord(OOH, ["D5", "F5", "A#5"], t0 + 0.1, t1 - t0 - 0.1, 26)
    gliss(sc, t0 + 0.02, lo="F4", n=14, step=0.03, vel=34, scale=(0, 2, 4, 7, 9), root="F", ch=HARP)
    shimmer(sc, end("neighbor's yard.") - 0.02, 28)
    # ---- "I think this one's yours."
    pad(sc, F, t1, c["day1"] - t1, strings=24, low=24)
    tune(sc, t1 + 0.1, c["day1"], 0.42, EP, 28)
    # ---- sorry; sorry again; coffee
    t0, t1 = c["day1"], c["day9"]
    beat(sc, t0 + 0.03, c["day2"], 0.29, [DM], vel=0.6)
    shrug(sc, end("I said sorry.") + 0.02, 36)
    beat(sc, c["day2"] + 0.03, t1, 0.29, [GM, C7], vel=0.68)
    shrug(sc, end("sorry again.") + 0.02, 38)
    t0, t1 = t1, c["fix"]
    beat(sc, t0 + 0.03, t1, 0.31, [F, BB], vel=0.78)
    tune(sc, t0 + 0.03, t1, 0.31, EP, 34)
    pad(sc, F, t0, 1.24, strings=22, low=0)
    pad(sc, BB, t0 + 1.24, t1 - t0 - 1.24, strings=26, low=0)

    # ---- THE CLUE: work, work, work; he still gets out
    t0, t1 = c["fix"], c["still"]
    beat(sc, t0 + 0.02, t1, 0.18, [DM, GM, DM, C7], vel=0.8)
    t0, t1 = t1, c["ball"]
    g = end("got out.") + 0.02
    sneak(sc, t0 + 0.05, g - 0.08, 0.16, vel=34, notes=("F3", "A3", "C4", "D4", "F4", "D4", "C4", "A3"))
    shrug(sc, g, 46)
    # ---- a red ball, a red ball, a red ball
    t0, t1 = c["ball"], c["notours"]
    sc.chord(TREM, ["D4", "F4", "A4"], t0, t1 - t0, 16)
    sc.chord(STRINGS2, ["D2", "A2"], t0, t1 - t0, 24)
    invite(sc, t0 + 0.05, 26)
    invite(sc, at("time, there") - 0.05, 28)
    invite(sc, end("there was a") + 0.02, 30)
    invite(sc, end("red ball by") + 0.02, 34)
    sneak(sc, t1 + 0.05, end("a red ball. So") - 0.02, 0.2, vel=32)
    shrug(sc, end("a red ball. So") + 0.03, 42)

    # ---- DAY FORTY-SEVEN
    t0, t1 = c["bush"], c["drop"]
    sneak(sc, t0 + 0.05, t1 - 0.1, 0.21, vel=36)
    sc.chord(STRINGS2, ["D2", "A2"], t0, c["olive"] - t0, 22)
    sc.chord(STRINGS2, ["G1", "D2"], c["olive"], t1 - c["olive"], 24)
    ol = end("dog, Olive,") + 0.03
    sc.note(CELESTA, "F5", ol, 0.5, 28)
    sc.note(CELESTA, "C5", ol + 0.17, 0.5, 26)
    sc.chord(TREM, ["E4", "G4", "A#4"], t1, c["bark"] - t1, 18)
    sc.chord(TREM, ["F4", "A4", "B4"], c["bark"], c["barks"][0] - 0.1 - c["bark"], 20)
    for i, (tb, nm) in enumerate(zip(c["barks"], ("C5", "F5"))):
        for ch, vv in ((BRASS, 40), (PIZZ, 56), (GLOCK, 34)):
            sc.note(ch, nm, tb + 0.03, 0.16, vv + 4 * i)
        drum(sc, KICK, tb, 70)
    t0, t1 = c["run"], c["whisper"]
    u = (t1 - t0) / 8
    beat(sc, t0 + 0.02, t1, u / 1.0, [F, BB], vel=1.0, full=True)
    tune(sc, t0 + 0.02, t1, u, PIZZ, 46, b0=0)
    tune(sc, t0 + 0.02, t1, u, BRASS, 26, o=-1)
    # ---- a whisper; "Good girl, Olive."
    t0, t1 = t1, c["good"]
    sc.chord(TREM, ["A4", "C5", "E5"], t0, t1 - t0, 16)
    sc.note(CELLO, "A2", t0, t1 - t0, 28)
    pad(sc, GM, t1, c["stood"] - t1, strings=22, low=22)
    invite(sc, end("Good girl, Olive.") + 0.05, 36)
    # ---- I stood up.
    e = end("I stood up.") + 0.03
    sc.chord(TREM, ["C#4", "E4", "G4", "A#4"], c["stood"], e - c["stood"], 24)
    drum(sc, KICK, e, 86)
    sc.chord(PIANO, ["A0", "A1"], e, 1.0, 54)
    sc.chord(BRASS, ["A2", "E3", "A#3"], e, 0.3, 30)
    shrug(sc, end("I can explain.") + 0.03, 44)
    # ---- the first time; the other forty-six
    t0, t1 = c["accident"], c["trained"]
    beat(sc, t0 + 0.03, t1, 0.25, [F, BB], vel=0.55)
    tune(sc, t0 + 0.03, t1, 0.25, EP, 26)
    e = end("I trained her.") + 0.03
    t0, tr = t1, at("I trained her.") - 0.06
    for i in range(int((tr - t0) / 0.13)):
        sc.note(PIZZ, ("C5", "F5")[i % 2], t0 + 0.04 + 0.13 * i, 0.09, 24 + i)
    sc.chord(STRINGS2, ["C2", "G2"], t0, tr - t0, 24)
    big_hit(sc, e, F, vel=62, crash=26, brass=True)
    pad(sc, DM, c["what"], c["plan"] - c["what"], strings=18, low=20)
    # ---- the plan: a step, a note
    t0, t1 = c["plan"], c["angry"]
    st = c["steps"] + [t1]
    for i, (nm, chd) in enumerate(zip(("C5", "D5", "F5", "A5", "C6"), (F, F, BB, GM, C7))):
        a, b = st[i], st[i + 1]
        pad(sc, chd, a, b - a, strings=26 + 3 * i, low=26 + 2 * i, cello=28 + 2 * i)
        for ch, vv in ((CELESTA, 40), (EP, 34), (PIZZ, 36)):
            sc.note(ch, nm, a + 0.1, 0.5, vv + 2 * i)
        drum(sc, KICK, a + 0.05, 42 + 5 * i)
    shimmer(sc, end("come and get him.") + 0.02, 32)

    # ---- angry; well
    t0, tb, t1 = t1, at("But I had") - 0.06, c["lock"]
    sc.chord(STRINGS2, ["D2", "D3"], t0, tb - t0, 34)
    sc.note(CELLO, "D2", t0, tb - t0, 36)
    sneak(sc, t0 + 0.05, tb - 0.1, 0.25, vel=36)
    pad(sc, BB, tb, t1 - tb, strings=26, low=24)
    tune(sc, tb + 0.05, t1, 0.4, EP, 28, b0=8)
    # ---- the lock, on a music box
    t0, t1 = t1, c["nofence"]
    ts = at("I stopped using") - 0.05
    pad(sc, GM, t0, ts - t0, strings=22, low=24)
    invite(sc, end("has a lock.") + 0.03, 40, chs=(BOX, CELESTA))
    pad(sc, C7, ts, c["react"] - ts, strings=26, low=26)
    tune(sc, ts + 0.02, c["react"], 0.42, BOX, 34)
    e = end("on day three.") + 0.03
    big_hit(sc, e, F, vel=56, crash=20, brass=False, choir=26)
    shimmer(sc, e + 0.04, 32)

    # ---- NO FENCE
    t0, t1 = t1, c["brings"]
    s = c["sink"]
    pad(sc, F, t0, s - t0, strings=30, low=28, cello=34)
    beat(sc, s + 0.05, t1, 0.27, [F, BB, C7], vel=0.85, full=True)
    tune(sc, s + 0.05, t1, 0.27, STRINGS, 34)
    tune(sc, s + 0.05, t1, 0.27, EP, 28)
    # ---- the invitation, once more; and a ring
    t0, t1 = t1, c["ring"]
    invite(sc, t0 + 0.06, 28)
    pad(sc, BB, t0, t1 - t0, strings=32, low=30, cello=34)
    invite(sc, end("the red ball. There") + 0.02, 44, chs=(CELESTA, BOX))
    t0, t1 = t1, c["good2"]
    r_ = end("was a ring") + 0.03
    pad(sc, GM, t0, r_ - t0, strings=30, low=28)
    pad(sc, C7, r_, t1 - r_, strings=30, low=32, cello=34)
    sc.chord(OOH, ["E5", "G5", "C6"], r_, at("to it.") - r_, 24)
    shimmer(sc, r_, 40)
    e = end("Good girl, Olive.", 1) + 0.03
    sc.chord(STRINGS, ["E3", "G3", "A#3", "C4"], t1, e - t1, 28)
    sc.note(STRINGS2, "C2", t1, e - t1, 30)
    invite(sc, e, 58, chs=(CELESTA, PIZZ, GLOCK))
    timp_roll(sc, "C2", e, c["endcard"] - 0.02, 26, 60, step=0.05)

    # ---- THE END: she calls, he runs, everybody plays
    ec = c["endcard"]
    big_hit(sc, ec, F, vel=94, crash=50, choir=34)
    u = 0.228
    ta = ec + 0.02
    beat(sc, ta, ta + 14 * u, u, LOOP, vel=1.15, full=True)
    for ch, vv, o in ((STRINGS, 52, 0), (GLOCK, 32, 0), (EP, 38, -1), (BRASS, 30, -1), (PIZZ, 40, 0)):
        tune(sc, ta, ta + 14 * u, u, ch, vv, o=o)
    fin = ta + 14 * u
    big_hit(sc, fin, F, vel=84, crash=36, brass=False, choir=32)
    sc.chord(STRINGS, ["F3", "A3", "C4", "F4"], fin, dur - fin, 40)
    invite(sc, fin + 0.36, 50, chs=(CELESTA, BOX, GLOCK))
    sc.ramp(STRINGS, 11, fin + 0.3, dur - 0.05, 100, 20)
    sc.ramp(OOH, 11, fin + 0.3, dur - 0.05, 100, 0)
    sc.save(path)


if __name__ == "__main__":
    CUES, NS = CP2.load_cues(sys.argv[1])
    build(CUES, NS, sys.argv[2])
    print("score ->", sys.argv[2])
