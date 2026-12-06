"""Compose the score for "The First Date" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues
in toon_edit.py).

The film has its own theme, a slow ballad in D major: four bars that rise
F# A D and settle, like someone asking a question and waiting for the answer.
It follows the story:

  hook        bright celesta and music-box arpeggios under the montage of
              first dates, a harp glissando and a warm D major chord on
              "...with the same woman"
  routine     pizzicato and piano, light on their feet; a celesta "ding" as
              his watch reaches 10:00; a walking bass down the path
  the date    the theme on piano with soft strings; it holds its breath on
              "Would you..." and blooms (harp, strings) on "but yes"
  why         the strings rise through the time-lapse, then turn minor on
              "she won't remember him"; the theme on the music box for the
              wedding photo; low, bare chords at the fridge; a lift to D major
              on "and started making her fall in love", a crescendo under
              "Every single morning"
  notebook    the theme on piano and celesta, the strings on "She held my hand"
  1,201       everything stops.  A low drone and single piano notes in B
              minor; silence on "Who?"; the theme's first notes on solo piano
              for "My husband"; G major on "but I know he'll come"; strings
              rise under "She looked at the rose... then at him", hold their
              breath on "You're late, Henry"... and land on D major with
              timpani and harp as he answers
  ending      the theme on strings for "Just for a moment, she remembered";
              the music box again for tomorrow, closing on a quiet D

usage: python3 tools/compose_date.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM, seq  # noqa: E402

HARP, FLUTE = 8, 10            # (channel 9 is the drum kit in General MIDI)
CP2.PROGRAMS.update({HARP: 46, FLUTE: 73})

# the theme: four phrases of eight beats
PHRASES = [
    [("F#4", 0, 1), ("A4", 1, 1), ("D5", 2, 2), ("C#5", 4, 1), ("B4", 5, 1), ("A4", 6, 2)],
    [("G4", 0, 1), ("B4", 1, 1), ("E5", 2, 2), ("D5", 4, 1), ("C#5", 5, 1), ("B4", 6, 2)],
    [("F#4", 0, 1), ("A4", 1, 1), ("D5", 2, 1), ("F#5", 3, 1), ("E5", 4, 2), ("D5", 6, 1), ("C#5", 7, 1)],
    [("B4", 0, 1), ("A4", 1, 1), ("G4", 2, 1), ("E4", 3, 1), ("D4", 4, 4)],
]
# two chords per phrase: (bass, upper tones)
HARMONY = [
    [("D2", ["D3", "F#3", "A3"]), ("G2", ["D3", "G3", "B3"])],
    [("E2", ["E3", "G3", "B3"]), ("A2", ["E3", "A3", "C#4"])],
    [("D2", ["D3", "F#3", "A3"]), ("B1", ["D3", "F#3", "B3"])],
    [("G2", ["D3", "G3", "B3"]), ("A2", ["E3", "A3", "C#4"])],
]
D_MAJ = ["D2", "A2", "F#3", "A3", "D4"]


def up(name, k=1):
    return name[:-1] + str(int(name[-1]) + k)


def melody(sc, ch, t0, beat, phrase, vel, t_end=1e9, octave=0):
    for i, (n, b, d) in enumerate(PHRASES[phrase]):
        t = t0 + b * beat
        if t >= t_end - 0.05:
            break
        sc.note(ch, up(n, octave) if octave else n, t, min(d * beat * 0.96, t_end - t + 0.6), vel)


def ballad(sc, t0, beat, phrase, t_end=1e9, bass_vel=50, acc_vel=34, strings=0, acc_ch=PIANO, broken=True):
    """the accompaniment under one phrase: bass + broken chord in eighths"""
    for half, (bass, tones) in enumerate(HARMONY[phrase]):
        tb = t0 + half * 4 * beat
        if tb >= t_end - 0.05:
            break
        span = min(4 * beat, t_end - tb)
        sc.note(PIANO, bass, tb, span * 0.98, bass_vel)
        if broken:
            pat = [tones[0], tones[1], tones[2], tones[1]] * 2
            for i, n in enumerate(pat):
                tk = tb + i * beat / 2
                if tk < t_end - 0.05 and i > 0:
                    sc.note(acc_ch, n, tk, beat * 0.9, acc_vel - (4 if i % 2 else 0))
        else:
            sc.chord(acc_ch, tones, tb, span * 0.95, acc_vel)
        if strings:
            sc.note(STRINGS, bass, tb, span + 0.1, strings)
            sc.note(STRINGS, up(tones[-1]), tb, span + 0.1, strings - 8)


def harp_gliss(sc, t0, lo="D3", n=17, step=0.045, vel=60, scale=(0, 2, 4, 5, 7, 9, 11), root_name="D"):
    base = CP2.nn(lo)
    root = CP2.N[root_name]
    notes = []
    p = base
    while len(notes) < n:
        if (p - root) % 12 in scale:
            notes.append(p)
        p += 1
    for i, m in enumerate(notes):
        sc.note(HARP, m, t0 + i * step, 2.5, vel + i)


def glide_up(sc, ch, t0, notes, step, vel, dur=1.2):
    for i, n in enumerate(notes):
        sc.note(ch, n, t0 + i * step, dur, vel + 2 * i)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM):
        sc.cc(ch, 11, 100, 0)

    # ---- HOOK: the montage of first dates ---------------------------------
    same = c["same"]
    ev = c["every"]
    sc.chord(STRINGS2, ["D3", "A3"], 0.0, same + 0.2, 34)
    arp(sc, CELESTA, ["D5", "F#5", "A5", "D6", "A5", "F#5"], 0.0, same, 0.16, 40, ring=2)
    arp(sc, BOX, ["A4", "D5", "F#5", "E5"], 0.04, same, 0.32, 36, ring=3)
    for t_cut in (0.0, c["h2"], c["h3"], c["h4"]):       # a bass note on each new date
        sc.note(PIANO, "D2", t_cut, 0.6, 52)
        sc.chord(PIZZ, ["D4", "A4"], t_cut, 0.3, 46)
    sc.ramp(STRINGS2, 11, 0.0, same, 70, 115)
    # "...with the same woman" - warm, held
    sc.chord(PIANO, ["G1", "G2", "D3", "B3", "D4"], same, 1.0, 62)
    sc.chord(STRINGS, ["G2", "D3", "B3", "G4"], same, ev - same, 50)
    harp_gliss(sc, same + 0.02, "D3", n=17, step=0.045, vel=58)
    land = at("woman") + 0.05
    sc.chord(PIANO, ["D2", "A2", "F#3", "A3", "D4"], land, ev - land + 0.3, 56)
    sc.note(CELESTA, "F#6", land + 0.1, 1.2, 34)
    pedal(sc, same, ev + 0.2)

    # ---- ROUTINE: light, ticking ------------------------------------------
    B = 0.5
    ex = c["excuse"]
    t = ev
    tick_end = c["walks"]
    i = 0
    while t < tick_end - 0.05:          # pizzicato "clock" in eighths
        sc.note(PIZZ, ["A4", "D5", "F#4", "D5"][i % 4], t, 0.25, 36 + (6 if i % 4 == 0 else 0))
        t += B / 2
        i += 1
    melody(sc, PIANO, ev + 2 * B, B, 0, 50, t_end=tick_end)
    for k, (bass, tones) in enumerate([("D2", ["F#3", "A3"]), ("G2", ["G3", "B3"]), ("D2", ["F#3", "A3"]),
                                       ("A2", ["E3", "C#4"])]):
        tb = ev + k * 4 * B * 0.9
        if tb < tick_end:
            sc.note(PIANO, bass, tb, 4 * B * 0.9, 44)
            sc.chord(PIANO, tones, tb + B, B * 2, 30)
    sc.note(CELESTA, "D6", c["ten"], 1.5, 56)          # 10:00
    sc.note(CELESTA, "A6", c["ten"] + 0.02, 1.5, 40)
    # the florist: a little flute turn
    seq(sc, FLUTE, c["buys"] + 0.2, [("A5", 0, 1), ("B5", 1, 1), ("A5", 2, 1), ("F#5", 3, 2)], unit=0.28, vel=44)
    # the walk: a walking bass and the theme's second phrase
    t = c["walks"]
    i = 0
    while t < ex - 0.1:
        sc.note(PIZZ, ["D3", "E3", "F#3", "A3", "B3", "A3", "F#3", "E3"][i % 8], t, 0.3, 46)
        t += 0.33
        i += 1
    melody(sc, BOX, c["walks"] + 0.1, 0.27, 1, 38, t_end=ex)
    sc.chord(STRINGS2, ["D3", "A3", "F#4"], c["walks"], ex - c["walks"], 30)

    # ---- THE DATE: the theme on piano -------------------------------------
    sc.note(PIANO, "A2", ex, c["seat"] - ex, 34)            # "Excuse me." - a hush
    sc.note(STRINGS2, "A3", ex, c["seat"] - ex + 0.2, 26)
    Bd = (c["would"] - c["seat"]) / 6.0
    t0 = c["seat"]
    melody(sc, PIANO, t0, Bd, 0, 50, t_end=c["would"])
    ballad(sc, t0, Bd, 0, t_end=c["would"], strings=34)
    pedal(sc, t0, c["would"], 2 * Bd)
    # "Would you..." - holding its breath on an A suspension
    w = c["would"]
    sc.chord(PIANO, ["A2", "D3", "E3", "A3"], w, c["go"] - w + 0.1, 36)
    sc.chord(TREM, ["A3", "D4", "E4"], w, c["go"] - w + 0.1, 30)
    sc.ramp(TREM, 11, w, c["go"], 40, 90)
    sc.cc(TREM, 11, 0, c["go"] + 0.1)
    # "...go on a date with me?"  "I don't usually do this..."
    Bg = (c["yes"] - c["go"]) / 16.0
    melody(sc, PIANO, c["go"], Bg, 1, 52)
    ballad(sc, c["go"], Bg, 1, strings=38)
    melody(sc, STRINGS2, c["go"] + 8 * Bg, Bg, 3, 44, t_end=c["yes"])
    ballad(sc, c["go"] + 8 * Bg, Bg, 3, t_end=c["yes"], strings=40)
    pedal(sc, c["go"], c["yes"], 4 * Bg)
    # "...but yes."
    yes = c["give"]
    sc.chord(PIANO, ["D1", "D2", "A2", "F#3", "A3", "D4", "F#4"], yes, c["how"] - yes + 0.4, 66)
    sc.chord(STRINGS, ["D2", "A2", "F#3", "D4", "A4"], yes, c["how"] - yes + 0.6, 50)
    sc.note(STRINGS2, "F#5", yes + 0.1, c["how"] - yes + 0.4, 40)
    harp_gliss(sc, yes + 0.02, "D3", n=19, vel=60)
    glide_up(sc, CELESTA, yes + 0.3, ["D6", "F#6", "A6"], 0.1, 40)
    pedal(sc, yes, c["how"] + 0.3)

    # ---- WHY: the time-lapse, then minor ------------------------------------
    hw, tn, wn, mr = c["how"], c["tonight"], c["wont"], c["married"]
    Bh = (tn - hw) / 8.0
    melody(sc, STRINGS2, hw, Bh, 2, 48, t_end=tn)
    ballad(sc, hw, Bh, 2, t_end=tn, strings=42)
    sc.ramp(STRINGS, 11, hw, tn, 90, 120)
    pedal(sc, hw, tn, 4 * Bh)
    # "Because by tonight..." - B minor; "she won't remember him." - G minor, bare
    sc.cc(STRINGS, 11, 90, tn)
    sc.chord(PIANO, ["B1", "B2", "F#3", "B3", "D4"], tn, wn - tn, 46)
    sc.chord(STRINGS, ["B2", "F#3", "D4"], tn, wn - tn + 0.1, 40)
    sc.chord(PIANO, ["G1", "G2", "D3", "A#3"], wn, mr - wn, 42)
    sc.chord(STRINGS, ["G2", "D3", "A#3"], wn, mr - wn + 0.1, 36)
    seq(sc, PIANO, wn + 0.4, [("D5", 0, 1), ("C5", 1, 1), ("A#4", 2, 3)], unit=0.42, vel=40)
    pedal(sc, tn, mr)
    # "They've been married fifty-five years." - the theme on the music box, far away
    ky = c["keys"]
    Bm = (ky - mr) / 8.0
    melody(sc, BOX, mr + 0.05, Bm, 0, 40, t_end=ky)
    ballad(sc, mr, Bm, 0, t_end=ky, bass_vel=40, acc_vel=26)
    pedal(sc, mr, ky, 4 * Bm)
    # the fridge: keys (Bm), names (G), him (Em)... a low note alone
    nm, hm, sp = c["names"], c["him"], c["stopped"]
    sc.chord(PIANO, ["B1", "B2", "D3", "F#3"], ky, nm - ky, 40)
    sc.note(STRINGS, "B2", ky, nm - ky + 0.1, 34)
    seq(sc, CELESTA, ky + 0.3, [("F#5", 0, 1), ("D5", 1, 1), ("B4", 2, 2)], unit=0.35, vel=30)
    sc.chord(PIANO, ["G1", "G2", "B2", "D3"], nm, hm - nm, 38)
    sc.note(STRINGS, "G2", nm, hm - nm + 0.1, 32)
    seq(sc, CELESTA, nm + 0.3, [("E5", 0, 1), ("B4", 1, 1), ("G4", 2, 2)], unit=0.35, vel=28)
    sc.chord(PIANO, ["E1", "E2"], hm, sp - hm, 44)
    sc.note(STRINGS, "E2", hm, sp - hm + 0.1, 30)
    sc.note(PIANO, "G4", hm + 0.5, 1.2, 30)
    pedal(sc, ky, sp)
    # "So Grandpa stopped trying..." - an A suspension; "...and started making her fall in love." - D, rising
    lv, sg, wr = c["love"], c["single"], c["writes"]
    sc.chord(PIANO, ["A1", "A2", "D3", "E3"], sp, lv - sp, 40)
    sc.chord(STRINGS, ["A2", "D3", "E3"], sp, lv - sp + 0.1, 36)
    seq(sc, PIANO, sp + 0.6, [("E4", 0, 1), ("F#4", 1, 1), ("A4", 2, 2)], unit=0.5, vel=40)
    pedal(sc, sp, lv)
    Bl = (sg - lv) / 8.0
    melody(sc, STRINGS2, lv, Bl, 0, 54)
    melody(sc, PIANO, lv, Bl, 0, 48, octave=1)
    ballad(sc, lv, Bl, 0, strings=44)
    harp_gliss(sc, lv + 0.02, "D3", n=15, vel=52)
    pedal(sc, lv, sg, 4 * Bl)
    # "Every single morning." - a crescendo of arpeggios over the montage
    arp(sc, PIANO, ["D3", "A3", "D4", "F#4", "A4", "D5"], sg, wr, 0.12, 42, ring=3)
    arp(sc, CELESTA, ["A5", "D6", "F#6"], sg, wr, 0.18, 34)
    sc.chord(STRINGS, ["D2", "A2", "F#3", "D4"], sg, wr - sg + 0.2, 46)
    sc.ramp(STRINGS, 11, sg, wr, 80, 125)
    sc.chord(TREM, ["A3", "D4", "F#4"], sg, wr - sg, 40)
    sc.ramp(TREM, 11, sg, wr, 40, 110)
    sc.cc(TREM, 11, 0, wr + 0.1)
    sc.cc(STRINGS, 11, 95, wr + 0.2)
    pedal(sc, sg, wr)

    # ---- NOTEBOOK: the theme, intimate ---------------------------------------
    d1, d9, hd, un = c["d1"], c["d907"], c["held"], c["until"]
    Bn = (d1 - wr) / 5.0
    sc.chord(PIANO, ["D2", "A2", "F#3"], wr, d1 - wr, 40)
    seq(sc, CELESTA, wr + 0.2, [("A5", 0, 1), ("F#5", 1, 1), ("E5", 2, 1), ("D5", 3, 2)], unit=Bn * 0.7, vel=34)
    Bn = (d9 - d1) / 8.0
    melody(sc, PIANO, d1, Bn, 0, 46)
    ballad(sc, d1, Bn, 0, bass_vel=42, acc_vel=28)
    pedal(sc, d1, d9, 4 * Bn)
    Bn = (hd - d9) / 8.0
    melody(sc, PIANO, d9, Bn, 1, 46)
    ballad(sc, d9, Bn, 1, bass_vel=42, acc_vel=28)
    pedal(sc, d9, hd, 4 * Bn)
    # "She held my hand." - the strings come in
    Bn = (un - hd) / 8.0
    melody(sc, STRINGS2, hd, Bn, 2, 52, t_end=un)
    melody(sc, PIANO, hd, Bn, 2, 44, t_end=un)
    ballad(sc, hd, Bn, 2, t_end=un, strings=44)
    pedal(sc, hd, un, 4 * Bn)

    # ---- DATE #1,201: everything stops ---------------------------------------
    gold = c["gold"]
    sc.note(STRINGS, "B1", un + 0.3, c["who"] - un - 0.3, 30)             # a low drone
    sc.cc(STRINGS, 11, 70, un + 0.2)
    for t_, n_, v_ in ((un + 1.6, "F#4", 34), (c["excuse2"] + 0.4, "D4", 30), (c["seat2"] + 0.6, "B3", 30),
                       (c["sorry"] + 0.3, "A3", 32), (c["waiting"] + 0.6, "F#3", 30), (c["waiting"] + 1.8, "G3", 26)):
        sc.note(PIANO, n_, t_, 2.2, v_)
    sc.note(PIANO, "B1", c["sorry"], c["who"] - c["sorry"], 30)
    pedal(sc, un, c["who"] - 0.1, 2.0)
    # "Who?" - silence.  "My husband." - the theme's first notes, alone, slow
    hb, cm, yr, fc, kn = c["husband"], c["comes"], c["yrose"], c["face"], c["know"]
    seq(sc, PIANO, hb + 0.15, [("F#4", 0, 1), ("A4", 1, 1), ("D5", 2, 2.5)], unit=0.55, vel=40)
    sc.note(PIANO, "D2", hb + 0.15, cm - hb, 34)
    sc.chord(STRINGS2, ["D3", "A3"], hb + 0.3, cm - hb + 0.2, 28)
    sc.chord(PIANO, ["G1", "G2", "D3", "B3"], cm, yr - cm, 34)
    seq(sc, PIANO, cm + 0.4, [("C#5", 0, 1), ("B4", 1, 1), ("A4", 2, 2)], unit=0.55, vel=36)
    sc.note(STRINGS, "G2", cm, yr - cm + 0.1, 30)
    sc.note(CELESTA, "F#5", yr + 0.6, 1.6, 30)                           # "...with a yellow rose."
    sc.note(CELESTA, "A5", yr + 0.95, 1.6, 26)
    sc.chord(PIANO, ["E2", "B2", "G3"], yr, fc - yr, 32)
    sc.chord(PIANO, ["B1", "B2", "F#3", "D4"], fc, kn - fc, 36)            # "I can't remember his face..."
    sc.note(STRINGS, "B2", fc, kn - fc + 0.1, 32)
    sc.chord(PIANO, ["G1", "G2", "D3", "B3", "D4"], kn, c["tearh"] - kn + 0.6, 42)   # "...but I know he'll come."
    sc.chord(STRINGS, ["G2", "D3", "B3"], kn, c["then"] - kn, 38)
    seq(sc, PIANO, kn + 0.6, [("B4", 0, 1), ("D5", 1, 1), ("G5", 2, 3)], unit=0.5, vel=38)
    pedal(sc, hb, c["tearh"] + 0.5, 1.6)
    # his tear; "Then... may I wait with you?" - Em to A, the strings growing
    th, sits, lk = c["then"], c["sits"], c["looked"]
    sc.chord(STRINGS2, ["E3", "G3", "B3"], c["tearh"], th - c["tearh"] + 0.1, 34)
    sc.chord(PIANO, ["E2", "B2", "G3"], th, 1.6, 36)
    sc.chord(PIANO, ["A1", "A2", "E3", "G3", "C#4"], th + 1.6, sits - th - 1.6, 40)
    sc.chord(STRINGS, ["A2", "E3", "C#4"], th + 1.6, sits - th - 1.5, 38)
    pedal(sc, th, sits)
    # he sits beside her: D/F#, very quiet
    sc.chord(PIANO, ["F#2", "D3", "A3"], sits, lk - sits, 32)
    sc.note(STRINGS, "F#2", sits, lk - sits + 0.1, 28)
    # "She looked at the rose... then at him." - the strings rise, G to A
    ah, lt, hr = c["athim"], c["late"], c["here"]
    sc.chord(STRINGS, ["G2", "D3", "B3"], lk, ah - lk + 0.05, 40)
    sc.chord(TREM, ["G3", "B3", "D4"], lk, ah - lk + 0.05, 36)
    sc.ramp(TREM, 11, lk, ah, 40, 90)
    sc.chord(PIANO, ["G1", "G2"], lk, ah - lk, 40)
    sc.chord(STRINGS, ["A2", "E3", "C#4"], ah, lt - ah + 0.05, 48)
    sc.chord(TREM, ["A3", "C#4", "E4", "G4"], ah, lt - ah + 0.05, 44)
    sc.ramp(TREM, 11, ah, lt, 90, 124)
    sc.ramp(STRINGS, 11, ah, lt, 80, 122)
    sc.chord(PIANO, ["A1", "A2"], ah, lt - ah, 46)
    glide_up(sc, CELESTA, gold, ["A5", "C#6", "E6", "A6"], 0.18, 30, dur=1.0)
    pedal(sc, lk, lt)
    # "You're late, Henry." - a breath: only a high, quiet A
    sc.cc(TREM, 11, 0, lt + 0.05)
    sc.cc(STRINGS, 11, 100, lt + 0.05)
    hen = end("late Henry") + 0.08
    sc.note(STRINGS2, "A4", lt, hen - lt + 0.1, 30)
    sc.note(CELESTA, "E6", lt + 0.3, 1.5, 24)
    # ...and home: D major, everything, as he answers
    mo = c["moment"]
    sc.chord(PIANO, ["D1", "D2", "A2", "F#3", "A3", "D4", "F#4"], hen, 2.4, 78)
    sc.chord(STRINGS, ["D2", "A2", "D3", "F#3", "A3", "D4"], hen, hr - hen + 0.2, 62)
    sc.chord(STRINGS2, ["F#4", "A4", "D5"], hen, hr - hen + 0.2, 50)
    sc.note(TIMP, "D2", hen, 1.6, 100)
    sc.note(TIMP, "A1", hen + 0.6, 0.9, 64)
    harp_gliss(sc, hen + 0.02, "D3", n=21, step=0.042, vel=64)
    pedal(sc, hen, hr)
    Bh = (mo - hr) / 8.0
    melody(sc, STRINGS2, hr, Bh, 0, 60, octave=1)
    melody(sc, PIANO, hr, Bh, 0, 54)
    ballad(sc, hr, Bh, 0, strings=56, bass_vel=54, acc_vel=36)
    pedal(sc, hr, mo, 4 * Bh)

    # ---- ending ---------------------------------------------------------------
    rm, tm, bo = c["remembered"], c["tomorrow"], c["bought"]
    dur = c["duration"]
    Be = (tm - mo) / 8.0
    melody(sc, STRINGS2, mo, Be, 2, 58, t_end=tm)
    melody(sc, PIANO, mo, Be, 2, 50, t_end=tm)
    ballad(sc, mo, Be, 2, t_end=tm, strings=52, bass_vel=50, acc_vel=34)
    pedal(sc, mo, tm, 4 * Be)
    del rm
    # "Tomorrow is date twelve hundred and two." - the music box, as in the morning
    Bt = (bo - tm) / 8.0
    melody(sc, BOX, tm + 0.05, Bt, 0, 40)
    ballad(sc, tm, Bt, 0, bass_vel=40, acc_vel=26)
    sc.chord(STRINGS, ["D3", "A3"], tm, bo - tm, 30)
    sc.ramp(STRINGS, 11, tm, tm + 0.2, 70, 70)
    pedal(sc, tm, bo, 4 * Bt)
    # "He's already bought the rose." - the theme's last phrase, home on D
    Bb = 0.62
    melody(sc, PIANO, bo, Bb, 3, 46)
    melody(sc, BOX, bo, Bb, 3, 34, octave=1)
    ballad(sc, bo, Bb, 3, bass_vel=42, acc_vel=28)
    fin = bo + 4 * Bb
    sc.chord(PIANO, ["D1", "D2", "A2", "F#3", "A3", "D4"], fin, dur - fin, 46)
    sc.chord(STRINGS, ["D2", "A2", "F#3", "D4"], fin, dur - fin, 40)
    sc.cc(STRINGS, 11, 100, fin)
    sc.ramp(STRINGS, 11, dur - 2.5, dur, 100, 20)
    sc.note(BOX, "F#6", fin + Bb, dur - fin - Bb, 36)
    sc.note(CELESTA, "A6", fin + 2 * Bb, 2.0, 28)
    harp_gliss(sc, fin + 0.05, "D4", n=12, step=0.06, vel=40)
    pedal(sc, bo, dur)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
