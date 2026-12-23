"""Compose the score for "The Broken Cookies" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

A little bakery waltz in F major, and it is broken in half too:

  HALF A (3/4)  C5 F5 A5 | G5 F5 E5 | D5 F5 A5 | G5 --   it stops on a question
                over F | C | Bb | C7
  HALF B        C6 A5 F5 | D6 C6 Bb5 | A5 G5 E5 | F5 --  the answer; it comes home
                over F | Bb | C7 | F

All film long only half A is played, and it is left hanging.  Half B is first
heard when she tells him about the other halves ("All winter..."); the two are
played together, whole, over the end card.

  hook       a pluck on the snap, a ping for every half; a shimmer on "why."
  november   half A on a music box over a quiet oom-pah-pah
  Oops.      everything stops; two plucked notes shrug
  flavours   three hits that climb
  plates     a circus waltz on the accordion, a ping per plate; it freezes on
             "and not drop"
  coffee     a sour little fall
  winter     the waltz, hurried along, key by key
  tomorrow   half A, slowly; it hangs
  february   a lone piano in D minor
  the jar    a tremolo climbs; the lowest note under the thud; then a music box
  share      strings; half B on "All winter"; the big chord when the halves meet
  the end    half A + half B

usage: python3 tools/compose_cookies.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("umbrella-girl", "rival", "secret-santa", "class-photos"):
    sys.path.insert(0, os.path.join(HERE, "..", "..", d, "tools"))
import compose_part2 as CP2  # noqa: E402
import compose_photos as CPH  # noqa: E402
from compose_photos import (BASS, BOX, BRASS, CELESTA, CELLO, CRASH, GLOCK, HARP, HAT, KICK, OOH, PIANO, PIZZ,  # noqa
                            SHAKER, SNARE, STRINGS, STRINGS2, SUS, TIMP, TOM_L, TREM, TRIANGLE, Score, big_hit, drum,
                            gliss, line, pad, ping, roll, sh, strum, timp_roll, tn)
from compose_rival import EP  # noqa: E402

ACC = EP                                 # the electric piano's channel plays the accordion here
CP2.PROGRAMS.update({ACC: 21})

F = ("F1", ["C3", "F3", "A3", "C4"])
Cc = ("C2", ["E3", "G3", "C4", "E4"])
C7 = ("C2", ["E3", "G3", "A#3", "E4"])
BB = ("A#1", ["D3", "F3", "A#3", "D4"])
DM = ("D2", ["D3", "F3", "A3", "D4"])
GM = ("G1", ["D3", "G3", "A#3", "D4"])
AM = ("A1", ["E3", "A3", "C4", "E4"])
HALF_A = [("C5", 0, 1), ("F5", 1, 1), ("A5", 2, 1), ("G5", 3, 1.5), ("F5", 4.5, .5), ("E5", 5, 1),
          ("D5", 6, 1), ("F5", 7, 1), ("A5", 8, 1), ("G5", 9, 3)]
HALF_B = [("C6", 0, 1), ("A5", 1, 1), ("F5", 2, 1), ("D6", 3, 1.5), ("C6", 4.5, .5), ("A#5", 5, 1),
          ("A5", 6, 1), ("G5", 7, 1), ("E5", 8, 1), ("F5", 9, 3)]
BARS_A, BARS_B = [F, Cc, BB, C7], [F, BB, C7, F]


def waltz(sc, t0, t1, u, bars, vel=1.0, pads=22, bass=PIZZ, drums=False):
    """oom-pah-pah from t0 to t1, u seconds a beat"""
    i, t = 0, t0
    while t < t1 - 0.06:
        root, tones = bars[i % len(bars)]
        e = min(t + 3 * u, t1)
        sc.note(bass, sh(root, 1), t, u * 0.8, int(44 * vel))
        for k in (1, 2):
            if t + k * u < e - 0.04:
                sc.chord(PIANO, tones[1:], t + k * u, u * 0.45, int(28 * vel))
                if drums:
                    drum(sc, HAT, t + k * u, int(24 * vel), 0.08)
        if drums:
            drum(sc, KICK, t, int(42 * vel), 0.2)
        if pads:
            sc.chord(STRINGS2, tones, t, e - t + 0.06, int(pads * vel))
        t += 3 * u
        i += 1


def shrug(sc, t, vel=40):
    """after an "Oops.": two plucked notes, down a step"""
    sc.note(PIZZ, "A4", t, 0.1, vel)
    sc.note(PIZZ, "G#4", t + 0.17, 0.16, vel - 4)
    sc.note(CELESTA, "G#5", t + 0.17, 0.4, vel - 16)


def shimmer(sc, t, vel=34, lo="C6"):
    gliss(sc, t, lo=lo, n=8, step=0.03, vel=vel, scale=(0, 2, 4, 7, 9), root="F", ch=GLOCK)
    gliss(sc, t + 0.02, lo=sh(lo, -1), n=10, step=0.03, vel=vel - 8, scale=(0, 2, 4, 7, 9), root="F", ch=HARP)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH, ACC):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK
    s0, gh = c["snap0"], c["ghost"]
    why = end("know why.")
    sc.chord(PIZZ, ["F3", "C4", "F4"], s0, 0.2, 52)
    sc.chord(PIANO, ["F1", "F2"], s0, 1.4, 44)
    pad(sc, BB, s0 + 0.1, gh - s0 - 0.1, strings=24, low=24)
    for i, tc in enumerate(c["hook_drops"]):
        ping(sc, tc, ("F4", "G4", "A4", "C5", "D5", "F5", "G5", "A5", "C6", "D6", "F6")[i], 26 + i)
        sc.note(PIZZ, ("F3", "C4", "A3")[i % 3], tc, 0.1, 28)
    pad(sc, C7, gh, why - gh + 0.05, strings=28, low=26)
    sc.ramp(STRINGS, 11, gh, why, 60, 112)
    roll(sc, SUS, gh + 0.2, why, 6, 40, step=0.04)
    pad(sc, F, why + 0.05, c["start"] - why + 0.4, strings=36, low=36, pno=34)
    sc.cc(STRINGS, 11, 92, why + 0.04)
    shimmer(sc, why + 0.06, 36)
    drum(sc, KICK, why + 0.05, 76)
    sc.ramp(STRINGS, 11, why + 0.4, c["start"] + 0.3, 92, 60)

    # ---- NOVEMBER: half A on the music box
    t0, t1 = c["start"] + 0.06, c["snap1"] - 0.1
    u = 0.29
    waltz(sc, t0, t1, u, BARS_A, vel=0.8)
    line(sc, BOX, t0, HALF_A, u, 38, t_end=t1)
    line(sc, CELESTA, t0, HALF_A, u, 24, t_end=t1)
    sc.chord(PIZZ, ["E3", "B3"], c["snap1"], 0.15, 46)
    shrug(sc, end("Oops.") + 0.08)
    a = at("It's on") - 0.05
    pad(sc, F, a, c["inside"] - a + 0.1, strings=30, low=28)
    line(sc, CELESTA, end("the house.") + 0.04, [("C6", 0, 1), ("F6", 1, 2)], 0.12, 30)

    # ---- INSIDE THE BAG: half A, whole phrase, left hanging
    t0, t1 = c["inside"] + 0.05, c["tue"]
    u = (at("Just half.") - 0.05 - t0) / 9
    waltz(sc, t0, at("Just half.") - 0.06, u, BARS_A, vel=0.85)
    line(sc, BOX, t0, HALF_A[:-1], u, 38)
    line(sc, PIZZ, t0, HALF_A[:-1], u, 26, legato=0.5)
    pad(sc, C7, at("Just half.") - 0.05, t1 - at("Just half.") + 0.05, strings=24, low=24)
    sc.note(BOX, "G5", end("Just half.") + 0.03, 0.6, 40)
    sc.note(CELESTA, "G6", end("Just half.") + 0.03, 0.6, 28)

    # ---- TUESDAY. WEDNESDAY.
    for k, (d0, sn, d1, chd) in enumerate(((c["tue"], c["snap_tue"], c["wed"], F), (c["wed"], c["snap_wed"], c["choc"],
                                                                                    BB))):
        waltz(sc, d0 + 0.05, sn - 0.05, 0.22, [chd], vel=0.8, drums=True)
        sc.chord(PIZZ, [sh(chd[0], 1), chd[1][1], chd[1][2]], sn, 0.15, 48)
        drum(sc, KICK, sn, 60)
        e = end("Broken.", 1 + k) + 0.05
        shrug(sc, e, 34)

    # ---- FLAVOURS: three hits that climb; always broken, always half
    for i, (ts, chd, bell) in enumerate(zip(c["slams"], (F, GM, AM), ("C6", "D6", "E6"))):
        CPH.slam_hit(sc, ts, chd, bell, 56 + 6 * i)
        e = (c["slams"] + [c["always"]])[i + 1]
        t, j = ts + 0.2, 0
        while t < e - 0.08:
            sc.note(PIZZ, chd[1][j % 3 + 1], t, 0.1, 30 + 2 * i)
            drum(sc, HAT, t, 22, 0.08)
            t += 0.2
            j += 1
    t0, t1 = c["always"], c["snap2"] - 0.1
    waltz(sc, t0 + 0.05, t1, 0.19, [BB, C7, F, C7], vel=0.9, drums=True)
    line(sc, GLOCK, t0 + 0.05, HALF_A, 0.19, 26, t_end=t1)
    line(sc, PIZZ, t0 + 0.05, HALF_A, 0.19, 30, t_end=t1, legato=0.6)

    # ---- OOPS again; the clumsiest baker in the world
    sc.chord(PIZZ, ["E3", "B3"], c["snap2"], 0.15, 46)
    shrug(sc, end("Oops.", 1) + 0.06)
    shrug(sc, end("Clumsy me.") + 0.03, 34)
    t0, t1 = c["thought"] + 0.05, c["plates"]
    walk = ["D3", "F3", "A3", "F3", "A#2", "D3", "F3", "D3", "C3", "E3", "G3", "E3"]
    t, i = t0, 0
    while t < t1 - 0.15:
        sc.note(PIZZ, walk[i % 12], t, 0.14, 34 + (6 if i % 4 == 0 else 0))
        t += 0.24
        i += 1
    sc.chord(STRINGS2, ["D2", "A2"], t0, t1 - t0, 22)

    # ---- SIX PLATES: a circus waltz, a ping for every plate; freeze
    t0, tm = c["plates"] + 0.05, at("and not drop")
    fr = end("same time...") + 0.03
    waltz(sc, t0, fr, 0.2, BARS_A, vel=0.95, drums=True)
    line(sc, ACC, t0, HALF_A, 0.2, 34, t_end=fr)
    for i, tc in enumerate(c["plate_pops"]):
        ping(sc, tc, ("C5", "D5", "F5", "G5", "A5", "C6")[i], 32 + 2 * i)
    sc.note(TREM, "C6", fr, end("drop a crumb.") - fr, 20)                 # the freeze
    sc.note(TREM, "B5", fr, end("drop a crumb.") - fr, 18)
    ec = end("drop a crumb.") + 0.05
    sc.note(GLOCK, "C7", ec, 0.6, 38)
    sc.note(PIZZ, "C5", ec, 0.12, 40)
    sc.note(PIZZ, "F5", ec + 0.14, 0.16, 44)

    # ---- THE COFFEE: a sour little fall
    t0 = c["coffee"]
    pad(sc, F, t0 + 0.05, at("terrible.") - t0 - 0.1, strings=24, low=22)
    tb = end("terrible.") - 0.12
    for k, nm in enumerate(("F4", "E4", "D#4", "D4", "C#4")):
        sc.note(PIZZ, nm, tb + 0.09 * k, 0.1, 42 - 2 * k)
        sc.note(ACC, sh(nm, -1), tb + 0.09 * k, 0.09, 36)

    # ---- EVERY MORNING, ALL WINTER: the waltz hurries, a step higher each time
    t0, t1 = c["every"], c["ask"]
    u, t, k = 0.14, t0 + 0.05, 0
    while t < t1 - 0.1:
        for i, nm in enumerate(("C5", "F5", "A5")):
            if t + i * u < t1 - 0.05:
                sc.note(GLOCK, tn(nm, 2 * k), t + i * u, u, 26 + 2 * k)
                sc.note(PIZZ, tn(nm, 2 * k - 12), t + i * u, u * 0.6, 36)
                drum(sc, HAT if i else KICK, t + i * u, 24 if i else 46, 0.1)
        sc.chord(STRINGS, [tn(x, 2 * k) for x in ("F3", "A3", "C4")], t, 3 * u, 26 + 2 * k)
        t += 3 * u
        k += 1

    # ---- TOMORROW: half A, slowly; it hangs
    t0, t1 = c["ask"], c["friday"]
    tt = at("Tomorrow.", 1)
    u = (tt + 0.35 - t0) / 9.0
    for i, chd in enumerate((F, Cc, BB)):
        pad(sc, chd, t0 + 3 * i * u, 3 * u, strings=30, low=28, pno=26)
    line(sc, CELESTA, t0, HALF_A[:-1], u, 30)
    line(sc, BOX, t0, HALF_A[:-1], u, 30)
    pad(sc, C7, t0 + 9 * u, t1 - t0 - 9 * u + 0.2, strings=26, low=24, pno=24)
    sc.note(CELESTA, "G5", end("Tomorrow.", 1) + 0.05, 1.2, 32)
    sc.ramp(STRINGS, 11, t0 + 9 * u, t1 + 0.2, 92, 30)

    # ---- FEBRUARY: a lone piano in D minor
    t0 = c["friday"]
    sc.chord(PIANO, ["D2", "A2"], t0 + 0.05, 2.0, 34)
    oo = end("no oops.") + 0.05
    for i, (nm, v) in enumerate((("A4", 30), ("F4", 28), ("D4", 26))):
        sc.note(PIANO, nm, t0 + 0.5 + 0.6 * i, 1.0, v)
    sc.chord(PIANO, ["D1", "D2"], oo, 1.6, 40)
    sc.cc(STRINGS, 11, 60, oo)
    ld = c["lastday"]
    sc.chord(STRINGS, ["D3", "A3", "D4"], ld, c["out"] - ld, 26)
    e = end("my last day.") + 0.05
    sc.chord(PIANO, ["A#1", "F2", "D3", "A3"], e, 1.4, 40)
    sc.note(CELLO, "A#2", e, c["out"] - e + 0.2, 44)
    sc.note(PIANO, "F5", e + 0.22, 0.9, 30)
    ot = c["out"]
    sc.note(CELLO, "G2", ot + 0.05, end("of tomorrows.") - ot, 40)
    sc.chord(STRINGS, ["G3", "A#3", "D4"], ot, c["reach"] - ot, 28)
    e = end("of tomorrows.") + 0.04
    sc.chord(PIANO, ["A1", "E3", "A3", "C#4"], e, 1.0, 32)

    # ---- THE JAR: a tremolo climbs; a thud; a music box
    t0, td, fu = c["reach"], c["thud"], c["full"]
    sc.chord(TREM, ["A3", "C#4", "E4"], t0, td - t0 - 0.3, 26)
    sc.chord(STRINGS2, ["A1", "A2"], t0, td - t0, 30)
    sc.ramp(TREM, 11, t0, td - 0.35, 40, 106)
    timp_roll(sc, "A2", td - 0.9, td - 0.1, 10, 40, step=0.07)
    drum(sc, KICK, td, 96)
    drum(sc, TOM_L, td, 80)
    sc.note(TIMP, "D2", td, 1.0, 84)
    sc.chord(PIANO, ["D1", "D2"], td, 2.2, 56)
    sc.chord(HARP, ["D3", "A3", "D4", "F4", "A4"], end("glass jar.") + 0.03, 1.2, 34)
    sc.note(CELESTA, "A5", end("glass jar.") + 0.03, 1.0, 30)
    u = 0.3
    pad(sc, BB, fu, 3 * u, strings=26, low=26)
    pad(sc, C7, fu + 3 * u, c["tags"] - fu - 3 * u, strings=28, low=28)
    line(sc, BOX, fu + 0.05, HALF_A[6:9], u, 32)
    e = end("All halves.") + 0.04
    shimmer(sc, e, 38, lo="G5")
    sc.chord(OOH, ["G4", "A#4", "E5"], e, 0.9, 30)
    drum(sc, KICK, e, 60)
    # the tags: harp, one ping a tag
    t0, t1 = c["tags"], c["oldest"]
    for i, chd in enumerate((F, DM, BB)):
        ta = t0 + i * (t1 - t0) / 3
        pad(sc, chd, ta, (t1 - t0) / 3, strings=30, low=28)
        for j, x in enumerate(chd[1] + [sh(y, 1) for y in chd[1]]):
            sc.note(HARP, x, ta + j * 0.085, 0.5, 34)
    # the oldest one: the music box, alone
    t0, a0, r0 = c["oldest"], at("Monday, November"), at("Rain.")
    pad(sc, GM, t0, a0 - t0, strings=24, low=24)
    sc.note(STRINGS2, "C2", a0, r0 - a0, 24)
    line(sc, BOX, a0, [("C5", 0, 1), ("F5", 1, 1), ("A5", 2, 1), ("G5", 3, 2)], (r0 - a0 - 0.1) / 5, 30)
    e = end("Rain.") + 0.04
    sc.chord(PIANO, ["F2", "C3", "A3", "C4"], e, 1.3, 38)
    sc.chord(BOX, ["F5", "C6"], e, 1.0, 34)
    pad(sc, F, e, c["accident"] - e + 0.1, strings=28, low=30)

    # ---- NEVER ACCIDENTS; SHARE
    t0, t1, t2 = c["accident"], c["share"], c["winter"]
    sc.cc(STRINGS, 11, 80, t0)
    pad(sc, DM, t0, t1 - t0, strings=30, low=30)
    sc.note(CELLO, "D3", t0, t1 - t0, 40)
    mid = at("to share")
    pad(sc, BB, t1, mid - t1, strings=32, low=32)
    pad(sc, C7, mid, t2 - mid, strings=34, low=34)
    sc.note(CELLO, "A#2", t1, mid - t1, 42)
    sc.note(CELLO, "C3", mid, t2 - mid, 44)
    e = end("share every one.") + 0.04
    for i, nm in enumerate(("G4", "A#4", "C5", "E5", "G5", "A#5")):
        sc.note(HARP, nm, e + 0.075 * i, 0.7, 34 + 2 * i)
    sc.chord(OOH, ["G4", "A#4", "E5"], e, t2 - e, 30)
    sc.ramp(STRINGS, 11, e, t2, 80, 108)
    roll(sc, SUS, e, t2 - 0.02, 6, 36, step=0.05)

    # ---- ALL WINTER: the other half of the tune, at last
    jn, t3 = max(c["join"], end("the other half.") + 0.05), c["last"]
    u = (jn - t2) / 9.0
    for i, chd in enumerate(BARS_B[:3]):
        pad(sc, chd, t2 + 3 * i * u, 3 * u, strings=36, low=36, cello=36)
        for j in range(3):
            sc.note(HARP, chd[1][j + 1], t2 + (3 * i + j) * u, u * 1.5, 34)
    line(sc, STRINGS, t2, HALF_B[:-1], u, 40)
    line(sc, BOX, t2, HALF_B[:-1], u, 36)
    big_hit(sc, jn, F, vel=78, crash=36, brass=False, choir=34)
    sc.chord(STRINGS, ["F3", "A3", "C4", "F4", "A4", "F5"], jn, t3 - jn + 0.3, 44)
    shimmer(sc, jn + 0.05, 36)

    # ---- ONE LAST COOKIE
    t0, t1 = c["last"], c["whole"]
    u = (t1 - t0) / 6
    pad(sc, F, t0, 3 * u, strings=26, low=26)
    pad(sc, Cc, t0 + 3 * u, 3 * u, strings=26, low=26)
    line(sc, BOX, t0, HALF_A[:6], u, 34)
    line(sc, CELESTA, t0, HALF_A[:6], u, 24)
    e = end("wasn't broken.") + 0.04
    pad(sc, BB, t1, c["so"] - t1, strings=28, low=28)
    shimmer(sc, e, 38, lo="F5")
    sc.chord(OOH, ["A#4", "D5", "F5"], e, 0.7, 28)
    s3 = c["snap3"]
    sc.chord(TREM, ["E4", "G4", "A#4"], c["so"], s3 - c["so"], 26)
    sc.chord(PIZZ, ["C3", "G3", "E4"], s3, 0.2, 54)
    drum(sc, KICK, s3, 76)
    t0, t1 = s3 + 0.12, c["clink"]
    u = (t1 - t0) / 9.0
    waltz(sc, t0, t1, u, [F, BB, C7], vel=0.9)
    line(sc, BOX, t0, HALF_B[:-1], u, 34)
    line(sc, GLOCK, t0, HALF_B[:-1], u, 22)

    # ---- OOPS.  and the end card: half A + half B
    sc.chord(PIZZ, ["F3", "C4", "F4"], c["clink"], 0.2, 50)
    ec0 = c["endcard"]
    e = end("Oops.", 3) + 0.05
    sc.chord(BRASS, ["F4", "A4", "C5"], e, 0.25, 40)
    shimmer(sc, e, 38)
    timp_roll(sc, "C2", ec0 - 0.35, ec0 - 0.03, 20, 56, step=0.05)
    big_hit(sc, ec0, F, vel=94, crash=50, choir=34)
    u = 0.15
    ta = ec0 + 0.02
    waltz(sc, ta, ta + 21 * u, u, BARS_A + BARS_B[:3], vel=1.05, drums=True)
    tune = HALF_A[:-1] + [("G5", 9, 1.5), ("A#5", 10.5, 1.5)] + [(nm, b + 12, ln) for nm, b, ln in HALF_B[:-1]]
    line(sc, STRINGS, ta, tune, u, 50)
    line(sc, ACC, ta, tune, u, 34)
    line(sc, GLOCK, ta, tune, u, 30)
    fin = ta + 21 * u
    big_hit(sc, fin, F, vel=80, crash=34, brass=False, choir=30)
    sc.chord(STRINGS, ["F3", "A3", "C4", "F4"], fin, dur - fin, 40)
    line(sc, BOX, fin, [("F5", 0, 1), ("C6", 1, 1), ("F6", 2, 2)], 0.16, 40)
    sc.ramp(STRINGS, 11, fin + 0.3, dur - 0.05, 100, 20)
    sc.ramp(OOH, 11, fin + 0.3, dur - 0.05, 100, 0)
    sc.save(path)


if __name__ == "__main__":
    CUES, NS = CP2.load_cues(sys.argv[1])
    build(CUES, NS, sys.argv[2])
    print("score ->", sys.argv[2])
