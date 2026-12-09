"""Compose the score for "The Snow Heart" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues
in toon_edit.py).

The film has its own theme: a slow winter waltz in D major, a lullaby
someone could hum while scraping a windscreen.  While Ruth doesn't know who
draws the hearts, it's heard in B minor (a question); when she finds out, it
comes home to D.

  hook        a celesta and harp ostinato in B minor, a low B under the
              finger drawing; a sleigh-bell shake and a glockenspiel ping on
              each of the three mornings; a timpani hit and a low chord on
              "for thirty years" as the counter lands on #2,714
  detective   the theme in B minor on pizzicato and celesta, a wood-block
              clock ticking under it; the alarm clocks cut it off; a sour
              chord and a timpani stroke for each "Already there"
  the vigil   a music-box lullaby, slow, as she falls asleep in the
              armchair; a harp glissando and a D major chime for "and there
              it was"
  Tom         a deadpan bassoon over a plodding pizzicato (instruction
              manuals, for fun); everything stops for the ice scraper; a
              two-note bassoon button after "It's a good scraper"
  the clues   the theme, tender, on piano (up before her, coffee made,
              cheeks all red, "Drive safe") - it stops on an open A chord,
              a question
  porch cam   a pulse returns; at five in the morning only a low drone, high
              tremolo and a slow heartbeat, faster as someone walks out; a
              rising tremolo as the heart is drawn, a cymbal swell... and
              the full D major chord on "It was Tom"
  "best part" the theme on piano, the strings joining on "Best part of my
              day"
  30 winters  the theme on the music box over a harp waltz, a ping on every
              year
  the end     pizzicato on tiptoe as Ruth sneaks out at 4:30; the strings
              climb through "for the first time in thirty years"... and the
              whole theme in D major, sleigh bells and all, for the heart on
              his car, closing on D

usage: python3 tools/compose_snow.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM, seq  # noqa: E402

HARP, DRUM, FLUTE, CELLO, BASSOON, GLOCK = 8, 9, 10, 11, 12, 13     # (channel 9 is the GM drum kit)
CP2.PROGRAMS.update({HARP: 46, FLUTE: 73, CELLO: 42, BASSOON: 70, GLOCK: 9})
JINGLE, WOOD_HI, WOOD_LO, TRIANGLE, CRASH, SUS = 83, 76, 77, 81, 49, 57

# the theme: two phrases of four 3/4 bars (12 beats each)
THEME = {
    "A": ([("F#5", 0, 2), ("E5", 2, 1), ("D5", 3, 2), ("A4", 5, 1), ("B4", 6, 1), ("D5", 7, 1), ("G5", 8, 1),
           ("F#5", 9, 3)],
          [("D2", ["D3", "F#3", "A3"]), ("B1", ["B2", "D3", "F#3"]), ("G1", ["G2", "B2", "D3"]),
           ("D2", ["D3", "F#3", "A3"])]),
    "B": ([("E5", 0, 2), ("D5", 2, 1), ("C#5", 3, 2), ("A4", 5, 1), ("B4", 6, 1), ("C#5", 7, 1), ("E5", 8, 1),
           ("D5", 9, 3)],
          [("E2", ["E3", "G3", "B3"]), ("A1", ["A2", "C#3", "E3"]), ("A1", ["G2", "A2", "C#3"]),
           ("D2", ["D3", "F#3", "A3"])]),
    # ...in B minor, the question
    "a": ([("D5", 0, 2), ("C#5", 2, 1), ("B4", 3, 2), ("F#4", 5, 1), ("G4", 6, 1), ("B4", 7, 1), ("E5", 8, 1),
           ("C#5", 9, 3)],
          [("B1", ["B2", "D3", "F#3"]), ("B1", ["B2", "D3", "F#3"]), ("E2", ["E3", "G3", "B3"]),
           ("F#1", ["F#2", "A#2", "C#3"])]),
    "b": ([("D5", 0, 2), ("C#5", 2, 1), ("B4", 3, 2), ("F#4", 5, 1), ("G4", 6, 1), ("A#4", 7, 1), ("C#5", 8, 1),
           ("B4", 9, 3)],
          [("B1", ["B2", "D3", "F#3"]), ("G1", ["G2", "B2", "D3"]), ("F#1", ["F#2", "A#2", "C#3"]),
           ("B1", ["B2", "D3", "F#3"])]),
}


def up(name, k=1):
    return name[:-1] + str(int(name[-1]) + k)


def melody(sc, ch, t0, beat, ph, vel, t_end=1e9, octave=0, first=0, last=12):
    for n, b, d in THEME[ph][0]:
        if b < first or b >= last:
            continue
        t = t0 + (b - first) * beat
        if t >= t_end - 0.05:
            break
        sc.note(ch, up(n, octave) if octave else n, t, min(d * beat * 0.96, t_end - t + 0.6), vel)


def waltz(sc, t0, beat, ph, t_end=1e9, bass_vel=46, acc_vel=30, acc_ch=PIANO, strings=0, bass_ch=PIANO,
          first_bar=0, bars=4):
    """the accompaniment: a bass note on one, the chord on two and three"""
    for i in range(first_bar, first_bar + bars):
        bass, tones = THEME[ph][1][i]
        tb = t0 + (i - first_bar) * 3 * beat
        if tb >= t_end - 0.05:
            break
        span = min(3 * beat, t_end - tb)
        sc.note(bass_ch, bass, tb, span * 0.98, bass_vel)
        for k in (1, 2):
            tk = tb + k * beat
            if tk < t_end - 0.05:
                sc.chord(acc_ch, tones, tk, beat * 0.8, acc_vel - (3 if k == 2 else 0))
        if strings:
            sc.note(STRINGS, bass, tb, span + 0.1, strings)
            sc.note(STRINGS, up(tones[-1]), tb, span + 0.1, strings - 8)


def harp_wash(sc, t0, beat, ph, t_end=1e9, vel=34, bars=4, first_bar=0):
    """broken chords on the harp, six to a bar"""
    for i in range(first_bar, first_bar + bars):
        bass, tones = THEME[ph][1][i]
        tb = t0 + (i - first_bar) * 3 * beat
        pat = [tones[0], tones[1], tones[2], up(tones[0]), tones[2], tones[1]]
        for j, n in enumerate(pat):
            tk = tb + j * beat / 2
            if tk < t_end - 0.05:
                sc.note(HARP, up(n), tk, beat * 1.5, vel - (3 if j % 2 else 0))


def gliss(sc, t0, lo="D3", n=17, step=0.045, vel=56, scale=(0, 2, 4, 5, 7, 9, 11), root="D", ch=HARP):
    base = CP2.nn(lo)
    r = CP2.N[root]
    notes, p = [], base
    while len(notes) < n:
        if (p - r) % 12 in scale:
            notes.append(p)
        p += 1
    for i, m in enumerate(notes):
        sc.note(ch, m, t0 + i * step, 2.5, vel + i)


def drum(sc, note, t, vel, dur=0.3):
    sc.note(DRUM, note, t, dur, vel)


def jingle(sc, t, vel=50, n=6, step=0.05):
    for i in range(n):
        drum(sc, JINGLE, t + i * step, vel - 4 * i)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: a finger, three mornings, thirty years -----------------------------------
    ev, th, cg = c["every"], c["thirty"], c["caught"]
    sc.chord(STRINGS2, ["B1", "F#2", "B2"], 0.0, th + 0.3, 40)
    sc.ramp(STRINGS2, 11, 0.0, th, 60, 116)
    arp(sc, CELESTA, ["B4", "D5", "F#5", "B5", "F#5", "D5"], 0.0, th, 0.18, 34, ring=3, accent_every=6)
    arp(sc, HARP, ["B2", "F#3", "B3", "D4"], 0.09, th, 0.36, 36, ring=3)
    sc.note(PIANO, "B1", 0.0, ev, 52)
    seq(sc, PIANO, 0.35, [("D5", 0, 2), ("C#5", 2, 1), ("B4", 3, 2)], unit=0.34, vel=44)
    pedal(sc, 0.0, th)
    for t_cut, n_ in ((ev, "G1"), (c["every"] + (th - ev) / 3, "E2"), (c["every"] + 2 * (th - ev) / 3, "F#1")):
        jingle(sc, t_cut - 0.04, 46)
        sc.note(GLOCK, "F#6", t_cut, 0.8, 52)
        sc.chord(PIZZ, [n_, up(n_)], t_cut, 0.4, 52)
        sc.note(PIANO, n_, t_cut, 0.9, 50)
    # "...for thirty years." the counter lands: a low G chord, timpani, a soft crash
    hit = th + 0.4
    sc.chord(PIANO, ["G0", "G1", "D2", "B2"], hit, cg - hit + 0.6, 60)
    sc.chord(STRINGS, ["G1", "D2", "G2", "B2", "D3"], th, cg - th + 0.4, 56)
    sc.note(TIMP, "G1", hit, 1.6, 82)
    drum(sc, SUS, hit, 40, 2.0)
    sc.note(GLOCK, "D6", hit + 0.02, 1.2, 50)
    seq(sc, CELESTA, hit + 0.25, [("B5", 0, 1), ("D6", 1, 1), ("F#6", 2, 2)], unit=0.3, vel=36)
    pedal(sc, th, cg)

    # ---- DETECTIVE: the theme in B minor, a ticking clock ------------------------------------
    six, t1_, f30, t2_, wt = c["six"], c["there1"], c["fivethirty"], c["there2"], c["waited"]
    Bd = 0.42
    melody(sc, CELESTA, cg, Bd, "a", 44, t_end=six)
    melody(sc, PIZZ, cg, Bd, "a", 40, t_end=six, octave=-1)
    waltz(sc, cg, Bd, "a", t_end=six, bass_vel=44, acc_vel=26, acc_ch=PIZZ, bass_ch=PIZZ)
    if cg + 12 * Bd < six:
        melody(sc, CELESTA, cg + 12 * Bd, Bd, "b", 46, t_end=six)
        waltz(sc, cg + 12 * Bd, Bd, "b", t_end=six, bass_vel=44, acc_vel=26, acc_ch=PIZZ, bass_ch=PIZZ)
    sc.chord(STRINGS2, ["B2", "F#3"], cg, six - cg, 26)
    t, i = cg, 0
    while t < wt - 0.1:                       # tick... tock
        drum(sc, WOOD_HI if i % 2 == 0 else WOOD_LO, t, 30 if t < six else 38, 0.1)
        t += Bd
        i += 1
    # the alarms; "Already there." - a sour chord and a timpani stroke, twice
    for t_, v in ((t1_, 0), (t2_, 10)):
        sc.chord(TREM, ["B2", "C3", "F#3"], t_, 1.0, 48 + v)
        sc.chord(PIANO, ["B0", "B1", "C3"], t_, 1.0, 58 + v)
        sc.note(TIMP, "B1", t_, 1.2, 80 + v)
    sc.cc(TREM, 11, 100, t1_)
    sc.note(STRINGS2, "F#4", six, t1_ - six, 24)
    sc.note(STRINGS2, "G4", f30, t2_ - f30, 26)
    sc.note(CELESTA, "C6", at("there", 0) + 0.3, 0.8, 30)

    # ---- THE VIGIL: a lullaby on the music box --------------------------------------------------
    asl, wi, hu = c["asleep"], c["wasit"], c["husband"]
    sc.chord(STRINGS, ["B1", "F#2", "D3"], wt, wi - wt + 0.2, 34)
    sc.ramp(STRINGS, 11, wt, wi, 90, 60)
    Bv = (wi - wt) / 12.0
    melody(sc, BOX, wt + 0.1, Bv, "a", 30, octave=1)
    melody(sc, PIANO, asl, Bv * 0.9, "b", 26, t_end=wi)
    sc.note(PIANO, "B1", wt, asl - wt, 30)
    sc.note(PIANO, "G1", asl, wi - asl, 28)
    pedal(sc, wt, wi)
    # "...and there it was." - morning: a harp glissando and a D major chime
    gliss(sc, wi - 0.55, "D3", n=14, step=0.04, vel=46)
    sc.chord(GLOCK, ["D6", "F#6", "A6"], at("there it was") + 0.05, 1.4, 50)
    sc.chord(STRINGS2, ["D4", "F#4", "A4"], wi, hu - wi + 0.1, 34)
    sc.chord(PIANO, ["D2", "A2", "F#3"], wi, hu - wi, 40)
    jingle(sc, at("there it was") + 0.05, 34, n=5)
    pedal(sc, wi, hu)

    # ---- TOM: practical ----------------------------------------------------------------------------
    pr, mn, fu, an, gd, ub = c["practical"], c["manuals"], c["fun"], c["anniv"], c["good"], c["upbefore"]
    tom_t = at("Tom") + 0.05
    sc.chord(STRINGS2, ["D3", "A3"], hu, tom_t - hu, 24)
    sc.note(BASSOON, "D3", tom_t, 0.3, 66)
    sc.note(BASSOON, "A2", tom_t + 0.34, 0.5, 62)
    sc.note(PIZZ, "D2", tom_t, 0.3, 54)
    # a plodding bassoon over pizzicato: oom-pah, very sensible
    Bp = 0.38
    scraper = at("ice scraper") - 0.05
    tune = ["D3", "E3", "F#3", "G3", "A3", "A3", "B3", "A3", "G3", "F#3", "E3", "E3",
            "E3", "F#3", "G3", "A3", "B3", "B3", "C#4", "B3", "A3", "G3", "F#3", "D3"]
    t, i = pr, 0
    while t < scraper - 0.05:
        sc.note(PIZZ, ["D2", "A2"][i % 2] if (i // 8) % 2 == 0 else ["A1", "E2"][i % 2], t, 0.25, 44)
        if t >= at("He reads") - 0.05:
            sc.note(BASSOON, tune[i % len(tune)], t, Bp * 0.55, 44 + (6 if i % 2 == 0 else 0))
        if i % 2 == 1:
            sc.chord(PIZZ, ["F#3", "A3"] if (i // 8) % 2 == 0 else ["E3", "G3"], t, 0.2, 32)
        t += Bp
        i += 1
    # "For fun." - a little upward flourish on the celesta
    seq(sc, CELESTA, at("For fun") + 0.35, [("A5", 0, 1), ("D6", 1, 1)], unit=0.12, vel=36)
    drum(sc, TRIANGLE, at("For fun") + 0.6, 30)
    # "...an ice scraper." - nothing; then one deadpan low note and a triangle
    sc.note(BASSOON, "D2", scraper + 0.6, 0.6, 58)
    drum(sc, TRIANGLE, scraper + 0.62, 40, 1.0)
    # "It's a good scraper." - the button
    bt = end("good scraper") + 0.1
    sc.note(BASSOON, "A2", bt, 0.22, 64)
    sc.note(BASSOON, "D2", bt + 0.3, 0.5, 66)
    sc.chord(PIZZ, ["D2", "D3"], bt + 0.3, 0.4, 54)

    # ---- THE CLUES: the theme, tender ----------------------------------------------------------------
    son = c["son"]
    Bc = (son - ub) / 18.0
    melody(sc, PIANO, ub, Bc, "A", 42)
    waltz(sc, ub, Bc, "A", acc_vel=24, bass_vel=36)
    melody(sc, PIANO, ub + 12 * Bc, Bc, "B", 44, last=6, t_end=son)
    waltz(sc, ub + 12 * Bc, Bc, "B", acc_vel=24, bass_vel=36, bars=2, t_end=son)
    sc.chord(STRINGS2, ["D3", "A3", "F#4"], ub, 12 * Bc, 24)
    sc.chord(STRINGS2, ["E3", "B3", "G4"], ub + 12 * Bc, 3 * Bc, 30)
    sc.chord(STRINGS2, ["A2", "E3", "C#4", "A4"], ub + 15 * Bc, son - ub - 15 * Bc + 0.3, 34)
    sc.note(CELESTA, "A6", c["cheeks"] + 0.3, 1.0, 28)
    sc.note(CELESTA, "F#6", c["cheeks"] + 0.55, 1.0, 24)
    pedal(sc, ub, son, 3 * Bc)

    # ---- THE PORCH CAMERA -----------------------------------------------------------------------------------
    po, fv, rb, dr, fi, wtm, rv, bo = (c["porch"], c["five"], c["robe"], c["drew"], c["finger"], c["wastom"],
                                       c["reveal"], c["boring"])
    t, i = son, 0
    while t < fv - 0.05:                 # a determined pulse
        sc.note(PIZZ, ["B1", "B2", "F#2", "B2"][i % 4], t, 0.2, 46)
        if i % 4 == 0:
            sc.chord(PIANO, ["B2", "D3", "F#3"], t, 0.3, 30)
        t += 0.3
        i += 1
    sc.chord(STRINGS2, ["B2", "F#3", "D4"], son, fv - son, 28)
    sc.note(GLOCK, "B6", po + 0.4, 0.6, 32)
    # 05:00 - a low drone, high tremolo, a slow heartbeat
    sc.chord(STRINGS, ["B0", "B1", "F#2"], fv, rv - fv, 42)
    sc.chord(TREM, ["F#5", "B5"], fv, dr - fv, 30)
    sc.ramp(TREM, 11, fv, dr, 40, 80)
    t = fv + 0.3
    while t < wtm - 0.1:
        k = (t - fv) / (wtm - fv)
        sc.note(TIMP, "B1", t, 0.2, 50 + 24 * k)
        sc.note(TIMP, "B1", t + 0.2, 0.2, 36 + 20 * k)
        t += 0.95 - 0.45 * k
    # he draws: the tremolo climbs, a celesta traces the heart
    for k, n_ in enumerate(["B3", "C4", "C#4", "D4", "D#4", "E4"]):
        tk = dr + k * (wtm - dr) / 6
        sc.chord(TREM, [n_, up(n_)], tk, (wtm - dr) / 6 + 0.02, 40 + 5 * k)
    sc.ramp(TREM, 11, dr, rv, 70, 124)
    seq(sc, CELESTA, fi + 0.1, [("D6", 0, 1), ("C#6", 1, 1), ("B5", 2, 1), ("F#5", 3, 1), ("G5", 4, 1),
                                ("B5", 5, 1), ("E6", 6, 1), ("C#6", 7, 2)], unit=0.18, vel=34)
    drum(sc, SUS, rv - 1.4, 26, 1.4)
    for k in range(10):          # a cymbal roll swelling into the reveal
        drum(sc, SUS, rv - 1.2 + k * 0.12, 22 + 5 * k, 0.2)
    sc.cc(TREM, 11, 0, rv + 0.02)
    # "It was Tom." - D major, everything
    sc.chord(PIANO, ["D1", "D2", "A2", "D3", "F#3", "A3", "D4"], rv, bo - rv + 1.0, 74)
    sc.chord(STRINGS, ["D2", "A2", "D3", "F#3", "A3", "D4"], rv, c["thirtyq"] - rv, 58)
    sc.chord(STRINGS2, ["F#4", "A4", "D5", "F#5"], rv, c["thirtyq"] - rv, 54)
    sc.note(TIMP, "D2", rv, 2.0, 102)
    sc.note(TIMP, "A1", rv + 0.75, 1.0, 70)
    drum(sc, CRASH, rv, 48, 3.0)
    sc.chord(GLOCK, ["D6", "A6"], rv + 0.02, 2.0, 60)
    jingle(sc, rv, 52, n=8)
    sc.ramp(STRINGS, 11, rv + 0.5, c["thirtyq"], 110, 70)
    pedal(sc, rv, c["thirtyq"])
    # "Boring, practical Tom." - the bassoon's tune, slowly, warmly, on the cello
    seq(sc, CELLO, bo + 0.2, [("D3", 0, 1), ("E3", 1, 1), ("F#3", 2, 1), ("A3", 3, 3)], unit=0.42, vel=48)

    # ---- "TOM... THIRTY YEARS?" / "BEST PART OF MY DAY" ---------------------------------------------------
    tq, smi, be, rc, wn = c["thirtyq"], c["smile"], c["best"], c["react"], c["winters"]
    sc.chord(STRINGS2, ["B3", "D4", "F#4"], tq, smi - tq, 30)
    sc.chord(PIANO, ["G1", "D2", "B2"], tq, smi - tq, 34)
    sc.note(CELESTA, "F#6", at("thirty years", 1) + 0.2, 1.0, 26)
    Bs = (wn - smi) / 12.0
    melody(sc, PIANO, smi, Bs, "A", 46)
    waltz(sc, smi, Bs, "A", acc_vel=26, bass_vel=38)
    sc.chord(STRINGS, ["G2", "D3", "B3"], be, wn - be + 0.1, 40)
    sc.chord(STRINGS2, ["D4", "G4", "B4"], be, rc - be, 40)
    sc.ramp(STRINGS, 11, be, rc, 80, 100)
    melody(sc, STRINGS2, be, Bs, "A", 50, t_end=wn, first=int((be - smi) / Bs) + 1,
           last=12)
    pedal(sc, smi, wn, 3 * Bs)

    # ---- THIRTY WINTERS: the music box over a harp waltz --------------------------------------------------
    al = c["alarm"]
    Bw = (al - wn) / 12.0
    melody(sc, BOX, wn, Bw, "B", 46, octave=1)
    melody(sc, FLUTE, wn, Bw, "B", 40)
    harp_wash(sc, wn, Bw, "B", vel=36)
    waltz(sc, wn, Bw, "B", acc_vel=0, bass_vel=36, strings=36)
    for t_ in (wn, c["five2"], c["y2016"]):
        sc.note(GLOCK, "A6", t_ + 0.02, 1.0, 40)
        drum(sc, TRIANGLE, t_ + 0.02, 26)
    pedal(sc, wn, al, 3 * Bw)

    # ---- THE NEXT MORNING: on tiptoe --------------------------------------------------------------------------
    sn, fs, hh, la, ec = c["sneak"], c["first"], c["hisheart"], c["last"], c["endcard"]
    sc.chord(STRINGS2, ["D4", "A4"], al, fs - al, 24)
    t, i = al + 0.2, 0
    tip = ["D4", "F#4", "A4", "F#4", "E4", "G4", "B4", "G4"]
    while t < fs - 0.1:
        sc.note(PIZZ, tip[i % 8], t, 0.15, 40 + (6 if i % 4 == 0 else 0))
        if i % 4 == 0:
            sc.note(PIZZ, ["D2", "E2"][(i // 8) % 2], t, 0.3, 46)
        t += 0.25
        i += 1
    sc.note(CELESTA, "D6", at("four thirty") + 0.25, 0.6, 32)
    sc.note(CELESTA, "A6", at("four thirty") + 0.45, 0.6, 28)
    # "And for the first time in thirty years..." - the strings climb
    sc.chord(STRINGS, ["G2", "D3", "B3"], fs, (hh - fs) / 2 + 0.05, 44)
    sc.chord(STRINGS, ["A2", "E3", "C#4", "G4"], fs + (hh - fs) / 2, (hh - fs) / 2 + 0.05, 50)
    sc.ramp(STRINGS, 11, fs, hh, 70, 104)
    sc.chord(TREM, ["A4", "C#5", "E5"], fs + 0.6, hh - fs - 0.6, 36)
    sc.ramp(TREM, 11, fs + 0.6, hh, 40, 90)
    sc.cc(TREM, 11, 0, hh + 0.02)
    sc.chord(PIANO, ["A1", "A2"], fs, hh - fs, 40)
    pedal(sc, fs, hh)
    gliss(sc, hh - 0.75, "D3", n=18, step=0.042, vel=56)

    # ---- "...there was a heart on his car." - the theme, home ---------------------------------------------------
    Bf = 0.43
    sc.cc(STRINGS, 11, 108, hh)
    melody(sc, STRINGS2, hh, Bf, "A", 54)
    melody(sc, PIANO, hh, Bf, "A", 50, octave=1)
    melody(sc, BOX, hh, Bf, "A", 40, octave=1)
    waltz(sc, hh, Bf, "A", strings=46, acc_vel=30, bass_vel=50)
    harp_wash(sc, hh, Bf, "A", vel=38)
    sc.note(TIMP, "D2", hh, 1.4, 84)
    drum(sc, CRASH, hh, 36, 2.0)
    jingle(sc, hh, 42, n=8)
    for k in range(4):
        jingle(sc, hh + 3 * Bf * k + 3 * Bf, 34, n=4)
    pedal(sc, hh, hh + 12 * Bf, 3 * Bf)
    fin = hh + 12 * Bf
    sc.chord(PIANO, ["D1", "D2", "A2", "F#3", "A3", "D4"], fin, dur - fin, 50)
    sc.chord(STRINGS, ["D2", "A2", "F#3", "D4"], fin, dur - fin, 48)
    sc.chord(STRINGS2, ["F#4", "A4", "D5"], fin, dur - fin, 40)
    sc.ramp(STRINGS, 11, dur - 2.2, dur, 108, 20)
    sc.ramp(STRINGS2, 11, dur - 2.2, dur, 100, 20)
    seq(sc, BOX, fin + 0.2, [("A5", 0, 1), ("D6", 1, 1), ("F#6", 2, 1), ("A6", 3, 3)], unit=0.36, vel=38)
    sc.chord(GLOCK, ["D6", "F#6", "A6"], fin + 1.5, 2.0, 30)
    drum(sc, TRIANGLE, fin + 1.5, 26)
    pedal(sc, fin, dur)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (wave {c['wave']:.2f}, end card {ec:.2f}, last word {la:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
