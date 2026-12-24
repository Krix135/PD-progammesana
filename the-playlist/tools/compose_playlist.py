"""Compose the score for "The Playlist" as MIDI, placed on the edit's cue times
(60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

The score hides the message the same way the playlist does.  Every song on the
list owns one note:

  W  I  L  L  | Y  O  U  | G  O  | T  O  | P  R  O  M  | W  I  T  H  | M  E  | ?
  D5 G5 B5 A5 | G5 B5 D6 | C6 B5 | A5 G5 | D5 G5 B5 D6 | E6 D6 B5 A5 | G5 A5 | F#5
  and her answer:   Y  E  S = B5 D6 G6

and that note rings whenever the song lands.  At first they are only pings.  When
she reads the first letters they are heard in order, in time, for the first time,
and they are a tune.  It stops on the "?" (F#5, on a D7).  Her three songs finish
it (B5 D6 G6, on G).  The first four notes, W I L L, are his theme: a celesta,
whenever he is about to be found out.

  hook       twenty-two notes, too quick to notice; a stop on "pattern."
  april      a lo-fi beat, electric piano, G Em C D; a ping per song
  suspects   a sneaking bass; a shrug for every "no"
  good       the beat opens up; the bus stop is the whole band
  "?"        the beat drops out: a low note, F#5
  letters    the tune
  scream     a tremolo, one chord, then nothing: history class
  who        the sneaking bass; W I L L alone; strings for him
  hi         almost nothing
  yes        B5 D6 G6, and home
  the end    the whole tune with the whole band

usage: python3 tools/compose_playlist.py toon_edit.py OUT.mid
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
CM = ("C2", ["E3", "G3", "B3", "C4"])
D7 = ("D2", ["F#3", "A3", "C4", "D4"])
BM = ("B1", ["D3", "F#3", "B3", "D4"])
LOOP = [G, EM, CM, D7]
NOTE = ["D5", "G5", "B5", "A5", "G5", "B5", "D6", "C6", "B5", "A5", "G5", "D5", "G5", "B5", "D6", "E6", "D6", "B5", "A5",
        "G5", "A5", "F#5", "B5", "D6", "G6"]
WILL = NOTE[:4]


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


def sneak(sc, t0, t1, u, vel=36, notes=("E3", "G3", "B3", "G3", "A3", "F#3", "D#3", "B2")):
    t, i = t0, 0
    while t < t1 - 0.08:
        sc.note(PIZZ, notes[i % len(notes)], t, u * 0.6, vel + (6 if i % 4 == 0 else 0))
        if i % 2:
            drum(sc, HAT, t, 18, 0.05)
        t += u
        i += 1


def shrug(sc, t, vel=42):
    for k, nm in enumerate(("B4", "A#4")):
        sc.note(PIZZ, nm, t + 0.16 * k, 0.14, vel - 4 * k)
        sc.note(EP, sh(nm, -1), t + 0.16 * k, 0.14, vel - 8)


def song(sc, i, t, vel=42):
    """song i lands: its own note"""
    ping(sc, t, NOTE[i], vel)
    sc.note(BOX, NOTE[i], t, 0.5, vel - 8)


def theme(sc, t, u, vel=34, ch=CELESTA, last=1.6):
    for i, nm in enumerate(WILL):
        sc.note(ch, nm, t + i * u, u * (last if i == 3 else 1), vel)


def shimmer(sc, t, vel=36, lo="D6"):
    gliss(sc, t, lo=lo, n=8, step=0.03, vel=vel, scale=(0, 2, 4, 7, 9), root="G", ch=GLOCK)
    gliss(sc, t + 0.02, lo=sh(lo, -1), n=10, step=0.03, vel=vel - 8, scale=(0, 2, 4, 7, 9), root="G", ch=HARP)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, OOH, EP):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: every song a note, too quick to notice; everything stops on "pattern."
    pt = at("the pattern.") - 0.05
    beat(sc, 0.06, pt - 0.05, 0.244, [G, EM, CM, D7], vel=0.95)
    for i, tc in enumerate(c["hook_rows"]):
        if tc + 0.1 >= 0.04:
            sc.note(GLOCK, NOTE[i], tc + 0.1, 0.3, 26)
            sc.note(BOX, NOTE[i], tc + 0.1, 0.3, 30)
    sc.chord(TREM, ["B3", "D#4", "F#4", "A4"], pt, c["start"] - pt + 0.1, 24)
    roll(sc, SUS, pt - 0.7, pt, 8, 38, step=0.04)
    e = end("the pattern.") + 0.03
    sc.chord(PIANO, ["B0", "B1"], e, 1.0, 52)
    drum(sc, KICK, e, 86)

    # ---- THE FIRST OF APRIL
    t0, t1 = c["start"] + 0.05, c["more"]
    u = 0.36
    pg = c["ping"][0]
    pad(sc, G, t0, pg - t0, strings=24, low=22)
    for k, nm in enumerate(("D4", "G4", "B4")):
        sc.note(EP, nm, t0 + 0.05 + 0.3 * k, 0.6, 30)
    song(sc, 0, pg, 38)
    beat(sc, c["one"] + 0.05, t1, u, [G, EM], vel=0.62)
    song(sc, 0, c["row1"] + 0.12, 46)
    shrug(sc, end("a guest.") + 0.02, 36)
    # ---- another.  and another.  and another.
    t0, t1 = c["more"], c["every"]
    beat(sc, t0 + 0.05, t1, u, [CM, D7, G], vel=0.7)
    for i, tc in enumerate(c["rows3"]):
        song(sc, i + 1, tc + 0.12, 24 if i == 0 else 36)
    # ---- every school day: they run
    t0, t1 = c["every"], c["clock"]
    beat(sc, t0 + 0.02, t1, 0.235, [G, EM, CM], vel=0.9, full=True)
    for i, tc in enumerate(c["run"]):
        song(sc, i + 4, tc + 0.1, 36)
    # ---- 7:59
    pg = c["ping"][1]
    sc.chord(STRINGS2, ["D2", "D3"], t1, pg - t1, 24)
    theme(sc, pg - 0.62, 0.15, vel=26)
    song(sc, 13, pg, 38)

    # ---- THE SUSPECTS
    for t0, a, b, t1 in ((c["dee"], at("Not me."), end("to podcasts."), c["max"]),
                         (c["max"], at("You have a"), end("a playlist?"), c["good"])):
        sneak(sc, t0 + 0.05, a - 0.1, 0.2)
        sc.chord(STRINGS2, ["E2", "B2"], t0, a - t0, 20)
        sc.chord(EP, ["E3", "G3", "B3"], a, 0.5, 24)
        shrug(sc, b + 0.03, 40)
    # ---- the worst part: they're good.  The beat opens up.
    t0, tg, t1 = c["good"], at("really good.") - 0.02, c["dance"]
    pad(sc, EM, t0, tg - t0, strings=22, low=22)
    sc.note(CELLO, "E2", t0, tg - t0, 34)
    beat(sc, tg + 0.1, t1, 0.256, [CM, D7], vel=0.95, full=True)
    t0, t1 = c["dance"], c["last"]
    u = 0.2564
    beat(sc, t0 + 0.02, t1 - 0.05, u, LOOP, vel=1.05, full=True)
    for i, (nm, b, ln) in enumerate(zip(NOTE[4:15], (0, .5, 1, 2, 3, 3.5, 4, 5, 5.5, 6, 7), (1, 1, 1.5, 1, 1, 1, 1.5, 1, 1, 1.5, 2))):
        if t0 + b * u < t1 - 0.1:
            sc.note(BRASS, sh(nm, -1), t0 + 0.02 + b * u, ln * u * 0.7, 32)
            sc.note(GLOCK, nm, t0 + 0.02 + b * u, ln * u, 26)

    # ---- THE LAST DAY: the beat thins; song 22 is one low note and an F sharp
    t0, t1 = c["last"], c["qmark"]
    pg = c["ping"][2]
    pad(sc, CM, t0, pg - t0, strings=26, low=24, pno=24)
    song(sc, 21, pg, 36)
    pad(sc, D7, pg, t1 - pg, strings=26, low=26)
    song(sc, 21, c["qrow"] + 0.12, 42)
    sc.chord(PIANO, ["D1", "D2"], c["qrow"] + 0.12, 1.8, 44)
    sc.chord(TREM, ["F#3", "A3", "C4"], t1, c["scroll"] - t1, 20)
    e = end("question mark.") + 0.03
    sc.note(CELESTA, "F#5", e, 0.8, 34)
    sc.note(CELESTA, "F#6", e, 0.8, 24)
    # ---- scrolling back: the notes run backwards
    t0, t1 = c["scroll"], c["read"]
    run = NOTE[20::-1]
    for i, nm in enumerate(run):
        sc.note(BOX, nm, t0 + 0.2 + (at("first song.") - t0 - 0.2) * i / 21, 0.14, 26)
    sc.chord(STRINGS2, ["D2", "A2"], t0, t1 - t0, 24)
    song(sc, 0, end("first song.") + 0.03, 42)
    tl = at("the first letters.")
    sc.chord(STRINGS2, ["D2", "D3"], t1, c["spell"] - t1, 26)
    roll(sc, SUS, tl, c["spell"] - 0.02, 6, 34, step=0.05)

    # ---- THE LETTERS: in order, and it's a tune
    ws, n = c["words"], [4, 3, 2, 2, 4, 6]
    chords = [G, EM, CM, D7, G, CM]
    ends = ws[1:] + [c["scream"]]
    i0 = 0
    for w, (a, b) in enumerate(zip(ws, ends)):
        ch = chords[w]
        pad(sc, ch, a - 0.02, b - a + 0.05, strings=30 + 3 * w, low=30 + 2 * w, cello=(34 + 2 * w))
        sc.chord(EP, ch[1], a, b - a, 28)
        drum(sc, KICK, a, 58 + 4 * w)
        st = min(0.16, (b - a - 0.05) / n[w])
        for q in range(n[w]):
            nm = NOTE[i0 + q]
            v = 46 + 2 * w
            sc.note(CELESTA, nm, a + q * st, 0.6, v)
            sc.note(BOX, nm, a + q * st, 0.6, v - 6)
            sc.note(STRINGS, nm, a + q * st, st * 1.1, 28 + 2 * w)
        i0 += n[w]
    pe = ws[4] + 0.62
    sc.chord(OOH, ["G4", "B4", "D5"], pe, ws[5] - pe, 34)
    shimmer(sc, pe, 34)
    e = end("With me?") + 0.04
    sc.chord(OOH, ["F#4", "A4", "D5"], e, c["scream"] - e + 0.05, 32)
    sc.note(CELESTA, "F#6", e, 0.8, 40)

    # ---- I SCREAMED: one chord, a tremolo; then a classroom
    t0, ti, tc = c["scream"], at("On the inside."), at("I was in history")
    big_hit(sc, t0 + 0.06, G, vel=74, crash=44, brass=True)
    sc.chord(TREM, ["B4", "D5", "G5", "B5"], t0 + 0.1, ti - t0 - 0.15, 40)
    timp_roll(sc, "D2", ti - 0.4, ti - 0.05, 40, 14, step=0.06)
    sc.note(TREM, "B5", ti, tc - ti - 0.05, 14)
    shrug(sc, end("history class.") + 0.03, 40)
    # ---- BUT WHO?
    t0, t1 = c["who"], c["again"]
    sneak(sc, t0 + 0.05, t1 - 0.05, 0.22, vel=34)
    sc.chord(STRINGS2, ["E2", "B2"], t0, t1 - t0, 20)
    # ---- the first word again
    t0, tw, t1 = c["again"], c["will"], c["quiet"]
    tf = at("the first word")
    sc.chord(STRINGS2, ["C2", "G2"], t0, tw - t0, 24)
    for i, nm in enumerate(WILL):
        sc.note(CELESTA, nm, tf + 0.12 * i, 0.7, 34)
    roll(sc, SUS, tw - 0.6, tw, 6, 40, step=0.04)
    we = end("again. Will.") + 0.03
    drum(sc, KICK, we, 84)
    sc.chord(PIANO, ["G1", "D2", "G2"], we, 1.4, 46)
    theme(sc, we + 0.06, 0.13, vel=46, last=4)
    pad(sc, G, we, t1 - we + 0.1, strings=28, low=30)
    # ---- the quiet boy
    t0, ts, t1 = c["quiet"], at("He'd signed it"), c["dirs"]
    pad(sc, EM, t0, ts - t0, strings=32, low=30, cello=36)
    theme(sc, t0 + 0.2, 0.34, vel=30, ch=EP)
    pad(sc, CM, ts, t1 - ts, strings=32, low=32, cello=36)
    f4 = at("the first four")
    for i, nm in enumerate(WILL):
        sc.note(CELESTA, nm, f4 + 0.1 + 0.3 * i, 0.6, 32)
    # ---- the directions: three steps up
    t0 = c["dirs"]
    sc.chord(STRINGS2, ["B1", "F#2"], t0, c["foc"][0] - t0, 26)
    sneak(sc, t0 + 0.05, c["foc"][0] - 0.1, 0.24, vel=30)
    nx = c["foc"][1:] + [c["turn"]]
    for k, (a, b, chd, i) in enumerate(zip(c["foc"], nx, (CM, D7, EM), (9, 13, 16))):
        pad(sc, chd, a - 0.05, b - a + 0.08, strings=30 + 4 * k, low=30 + 2 * k, cello=34 + 2 * k)
        song(sc, i, a - 0.06, 40)
        drum(sc, KICK, a, 50 + 8 * k)
        t = a
        while t < b - 0.1:                      # a heart under it, quicker each time
            drum(sc, KICK, t, 34 + 6 * k, 0.1)
            t += 0.5 - 0.09 * k
    # ---- so I turned around; Hi.
    t0, th = c["turn"], at("Hi.")
    sc.chord(TREM, ["A3", "C4", "F#4"], t0, c["hi"] - t0, 24)
    sc.chord(STRINGS2, ["D2", "D3"], t0, c["hi"] - t0, 28)
    sc.ramp(TREM, 11, t0, c["hi"], 60, 108)
    e = end("Hi.") + 0.05
    sc.chord(PIANO, ["G2", "D3", "B3"], e, 1.4, 34)
    theme(sc, e, 0.17, vel=34, last=3)

    # ---- three songs of her own: Y, E, S finish the tune
    t0, t1 = c["word"], c["reply"]
    pad(sc, CM, t0, 1.75, strings=26, low=26)
    pad(sc, D7, t0 + 1.75, t1 - t0 - 1.75 + 0.1, strings=30, low=30)
    for i, tc in enumerate(c["taps"]):
        sc.note(PIZZ, ("G4", "A4", "C5")[i], tc, 0.12, 34)
    for i, (tc, chd) in enumerate(zip(c["yes3"], (EM, CM, D7))):
        song(sc, 22 + i, tc + 0.12, 58 + 3 * i)
        sc.note(CELESTA, NOTE[22 + i], tc + 0.12, 0.8, 48)
        pad(sc, chd, tc + 0.1, 0.46, strings=36 + 3 * i, low=36)
        drum(sc, KICK, tc + 0.12, 66 + 6 * i)
    ey = end("Yes.") + 0.02
    sc.chord(STRINGS, ["G3", "B3", "D4", "G4"], c["yes"], ey - c["yes"], 24)
    timp_roll(sc, "D2", ey - 0.05, c["endcard"] - 0.02, 24, 60, step=0.05)

    # ---- THE PROM: the whole tune, the whole band
    ec = c["endcard"]
    big_hit(sc, ec, G, vel=94, crash=50, choir=34)
    u = 0.232
    ta = ec + 0.02
    beat(sc, ta, ta + 14 * u, u, [G, EM, CM, D7], vel=1.15, full=True)
    tune = list(zip(NOTE[:21], (0, .5, 1, 1.5, 2.5, 3, 3.5, 4.5, 5, 6, 6.5, 7.5, 8, 8.5, 9, 10, 10.5, 11, 11.5, 12.5, 13)))
    for (nm, b), nx in zip(tune, [b for _, b in tune[1:]] + [14]):
        ln = (nx - b) * u
        for ch, v, o in ((STRINGS, 50, 0), (GLOCK, 32, 0), (EP, 38, -1), (BRASS, 26, -1)):
            sc.note(ch, sh(nm, o) if o else nm, ta + b * u, ln, v)
    fin = ta + 14 * u
    big_hit(sc, fin, G, vel=84, crash=36, brass=False, choir=32)
    sc.chord(STRINGS, ["G3", "B3", "D4", "G4"], fin, dur - fin, 40)
    for i, nm in enumerate(NOTE[22:]):
        sc.note(BOX, nm, fin + 0.17 * i, 0.9, 48)
        sc.note(CELESTA, nm, fin + 0.17 * i, 0.9, 40)
    sc.ramp(STRINGS, 11, fin + 0.3, dur - 0.05, 100, 20)
    sc.ramp(OOH, 11, fin + 0.3, dur - 0.05, 100, 0)
    sc.save(path)


if __name__ == "__main__":
    CUES, NS = CP2.load_cues(sys.argv[1])
    build(CUES, NS, sys.argv[2])
    print("score ->", sys.argv[2])
