"""Compose the score for "The Lost Ring" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues
in toon_edit.py).

The film has its own theme: a slow, rocking tune in A minor, like waves
coming in and going out.  It asks a question and never answers it (each
statement ends on an open E major chord) until the ring is found, when it
finally comes home to C major.

  hook        rolling piano and harp arpeggios under the four seasons, a
              pizzicato tick on every cut (the DAY counter), a swell and a
              low A on "for forty years"
  routine     the theme on piano, light pizzicato footsteps
  teenagers   staccato pizzicato, playful; it stops dead for "Not yet."
  finds       a celesta "ding" on every find; a bare minor chord on "But
              never..." and the theme's unanswered last phrase
  1986        the theme in C major on flute, music box and strings, bright and
              swaying... cut off as the ring slips (a falling celesta);
              tremolo for "it's gone!"; the theme on piano for "I promise"
  ever since  a driving piano ostinato and rising strings through every
              summer, every winter, every single morning
  Annie       warm strings in F major for the coffee on the sea wall; then
              almost nothing: a low note, and one slow music-box phrase for
              the coffee that stopped coming
  storm       tremolo, timpani rolls, a crash on the lightning
  the find    tremolo rising with the meter, a heartbeat on the timpani, a
              held high note on "started to sing"; low strings driving as he
              digs... and C major, everything, on "It was still there"
  payoff      the theme on the music box (as in 1986) for the engraving; on
              strings, resolved at last, for the sky and "Found it, Annie";
              the music box again for the coffee, closing on C

usage: python3 tools/compose_ring.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM, seq  # noqa: E402

HARP, FLUTE, CELLO = 8, 10, 11          # (channel 9 is the drum kit in General MIDI)
CP2.PROGRAMS.update({HARP: 46, FLUTE: 73, CELLO: 42})

# the theme: four phrases of eight beats, A minor, ending open on E
MINOR = [
    [("E4", 0, 1), ("A4", 1, 1), ("C5", 2, 2), ("B4", 4, 1), ("A4", 5, 1), ("E4", 6, 2)],
    [("F4", 0, 1), ("A4", 1, 1), ("D5", 2, 2), ("C5", 4, 1), ("B4", 5, 1), ("G4", 6, 2)],
    [("E4", 0, 1), ("A4", 1, 1), ("C5", 2, 1), ("E5", 3, 1), ("D5", 4, 2), ("C5", 6, 1), ("B4", 7, 1)],
    [("A4", 0, 1), ("G4", 1, 1), ("F4", 2, 1), ("D4", 3, 1), ("E4", 4, 4)],
]
MINOR_H = [
    [("A2", ["A3", "C4", "E4"]), ("F2", ["F3", "A3", "C4"])],
    [("D2", ["D3", "F3", "A3"]), ("G2", ["D3", "G3", "B3"])],
    [("A2", ["A3", "C4", "E4"]), ("G2", ["G3", "B3", "D4"])],
    [("F2", ["F3", "A3", "C4"]), ("E2", ["E3", "G#3", "B3"])],
]
# ...and in C major, coming home
MAJOR = [
    [("G4", 0, 1), ("C5", 1, 1), ("E5", 2, 2), ("D5", 4, 1), ("C5", 5, 1), ("G4", 6, 2)],
    [("A4", 0, 1), ("C5", 1, 1), ("F5", 2, 2), ("E5", 4, 1), ("D5", 5, 1), ("C5", 6, 2)],
    [("G4", 0, 1), ("C5", 1, 1), ("E5", 2, 1), ("G5", 3, 1), ("F5", 4, 2), ("E5", 6, 1), ("D5", 7, 1)],
    [("F5", 0, 1), ("E5", 1, 1), ("D5", 2, 1), ("B4", 3, 1), ("C5", 4, 4)],
]
MAJOR_H = [
    [("C2", ["C3", "E3", "G3"]), ("A1", ["A2", "C3", "E3"])],
    [("F2", ["F3", "A3", "C4"]), ("G2", ["G3", "B3", "D4"])],
    [("C2", ["C3", "E3", "G3"]), ("F2", ["F3", "A3", "C4"])],
    [("G2", ["G3", "B3", "D4"]), ("C2", ["C3", "E3", "G3"])],
]


def up(name, k=1):
    return name[:-1] + str(int(name[-1]) + k)


def melody(sc, ch, t0, beat, phrase, vel, t_end=1e9, octave=0, major=False):
    for n, b, d in (MAJOR if major else MINOR)[phrase]:
        t = t0 + b * beat
        if t >= t_end - 0.05:
            break
        sc.note(ch, up(n, octave) if octave else n, t, min(d * beat * 0.96, t_end - t + 0.6), vel)


def rock(sc, t0, beat, phrase, t_end=1e9, bass_vel=48, acc_vel=32, strings=0, acc_ch=PIANO, major=False):
    """the accompaniment under one phrase: a bass note and a rocking broken
    chord (up and back, like a wave) in eighths"""
    for half, (bass, tones) in enumerate((MAJOR_H if major else MINOR_H)[phrase]):
        tb = t0 + half * 4 * beat
        if tb >= t_end - 0.05:
            break
        span = min(4 * beat, t_end - tb)
        sc.note(PIANO, bass, tb, span * 0.98, bass_vel)
        pat = [tones[0], tones[1], tones[2], up(tones[0]), tones[2], tones[1], tones[2], tones[1]]
        for i, n in enumerate(pat):
            tk = tb + i * beat / 2
            if tk < t_end - 0.05 and i > 0:
                sc.note(acc_ch, n, tk, beat * 0.9, acc_vel - (4 if i % 2 else 0))
        if strings:
            sc.note(STRINGS, bass, tb, span + 0.1, strings)
            sc.note(STRINGS, up(tones[-1]), tb, span + 0.1, strings - 8)


def harp_gliss(sc, t0, lo="A2", n=17, step=0.045, vel=60, scale=(0, 2, 3, 5, 7, 8, 10), root_name="A"):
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


C_MAJ_SCALE = (0, 2, 4, 5, 7, 9, 11)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO):
        sc.cc(ch, 11, 100, 0)

    # ---- HOOK: four seasons, forty years ------------------------------------
    fo, ev = c["forty"], c["every"]
    sc.chord(STRINGS2, ["A2", "E3", "A3"], 0.0, fo + 0.3, 36)
    sc.ramp(STRINGS2, 11, 0.0, fo, 70, 118)
    arp(sc, PIANO, ["A2", "E3", "A3", "C4", "E4", "C4", "A3", "E3"], 0.0, fo, 0.14, 40, ring=3)
    arp(sc, HARP, ["E5", "A5", "C6", "E6"], 0.07, fo, 0.28, 34, ring=2)
    for t_cut, n in ((0.0, "A1"), (c["h2"], "F1"), (c["h3"], "D2"), (c["h4"], "E2")):
        sc.note(PIANO, n, t_cut, 0.8, 56)
        sc.chord(PIZZ, ["A4", "E5"], t_cut, 0.3, 50)
    pedal(sc, 0.0, fo, 0.55)
    # "...for forty years."  low A, strings open, the theme's first notes high
    sc.chord(PIANO, ["A0", "A1", "E2", "A2"], fo, ev - fo + 0.4, 66)
    sc.chord(STRINGS, ["A1", "E2", "A2", "C3", "E3"], fo, ev - fo + 0.3, 54)
    sc.note(TIMP, "A1", fo, 1.4, 70)
    seq(sc, CELESTA, fo + 0.2, [("E5", 0, 1), ("A5", 1, 1), ("C6", 2, 2)], unit=0.38, vel=40)
    harp_gliss(sc, at("years") + 0.05, "A2", n=15, step=0.05, vel=50)
    pedal(sc, fo, ev + 0.3)

    # ---- ROUTINE: the theme on piano, footsteps --------------------------------
    la = c["laugh"]
    B = (la - ev) / 16.0
    melody(sc, PIANO, ev, B, 0, 50)
    rock(sc, ev, B, 0, acc_vel=28)
    melody(sc, PIANO, ev + 8 * B, B, 1, 48)
    rock(sc, ev + 8 * B, B, 1, acc_vel=28, t_end=la)
    pedal(sc, ev, la, 4 * B)
    t, i = ev, 0
    while t < la - 0.1:
        sc.note(PIZZ, ["A3", "E3"][i % 2], t, 0.25, 34)
        t += 2 * B
        i += 1
    sc.chord(STRINGS2, ["A3", "E4"], ev, la - ev, 26)

    # ---- THE TEENAGERS: staccato, laughing --------------------------------------
    ny, fd = c["notyet"], c["found"]
    t, i = la, 0
    pat = ["A4", "C5", "E5", "C5", "B4", "D5", "E5", "D5"]
    while t < ny - 0.05:
        sc.note(PIZZ, pat[i % 8], t, 0.18, 44 + (8 if i % 4 == 0 else 0))
        if i % 4 == 0:
            sc.note(PIZZ, ["A2", "G2", "F2", "E2"][(i // 4) % 4], t, 0.3, 50)
        t += 0.2
        i += 1
    for t_, n_ in ((la, "A3"), (c["one"], "F3"), (c["grandpa"], "D3")):
        sc.chord(PIANO, [n_, up(n_)], t_, 0.4, 40)
    sc.note(CELESTA, "E6", at("Grandpa") + 0.1, 0.6, 34)
    # "Not yet." - everything stops: a held E and one low A
    sc.note(STRINGS2, "E4", ny, fd - ny + 0.1, 30)
    sc.note(PIANO, "A2", ny + 0.05, fd - ny, 36)
    sc.note(PIANO, "E4", at("yet") + 0.2, 1.0, 28)

    # ---- THE FINDS ---------------------------------------------------------------
    nv, th, ak = c["never"], c["thing"], c["asked"]
    t, i = fd, 0
    while t < nv - 0.05:          # a walking pizzicato
        sc.note(PIZZ, ["A2", "C3", "E3", "G3", "F3", "E3", "D3", "C3"][i % 8], t, 0.3, 40)
        t += 0.32
        i += 1
    sc.chord(STRINGS2, ["A3", "C4", "E4"], fd, nv - fd, 28)
    for t_, notes in ((at("found something") + 0.6, ["E6"]), (at("Bottle") + 0.35, ["A6"]),
                      (at("Coins") + 0.15, ["C6", "C7"]), (at("keys") + 0.05, ["E6", "B6"])):
        for j, n_ in enumerate(notes):
            sc.note(CELESTA, n_, t_ + 0.06 * j, 1.0, 46)
    # "But never..." - a bare minor chord; "...the thing he was looking for." - the unanswered phrase
    sc.chord(PIANO, ["D2", "A2", "D3", "F3"], nv, th - nv + 0.2, 42)
    sc.chord(STRINGS, ["D2", "A2", "F3"], nv, th - nv + 0.1, 36)
    Bt = (ak - th) / 8.0
    melody(sc, CELLO, th, Bt, 3, 50)
    sc.chord(PIANO, ["F2", "C3", "A3"], th, 4 * Bt, 34)
    sc.chord(PIANO, ["E2", "B2", "G#3"], th + 4 * Bt, 4 * Bt + 0.3, 36)
    pedal(sc, nv, ak)

    # ---- "WHAT ARE YOU LOOKING FOR?" -----------------------------------------------
    rg, wf, hn, y86 = c["ring"], c["wife"], c["honey"], c["y1986"]
    Ba = (rg - ak) / 8.0
    melody(sc, PIANO, ak, Ba, 0, 40)
    sc.note(PIANO, "A2", ak, 4 * Ba, 32)
    sc.note(PIANO, "F2", ak + 4 * Ba, 4 * Ba, 32)
    pedal(sc, ak, rg, 4 * Ba)
    # "A ring." - a shimmer
    sc.chord(CELESTA, ["E6", "A6"], rg + 0.3, 1.4, 40)
    harp_gliss(sc, rg + 0.25, "E4", n=8, step=0.06, vel=40)
    sc.chord(STRINGS2, ["A3", "E4", "C5"], rg, wf - rg + 0.1, 30)
    # "My wife lost it here... on our honeymoon." - the strings take the theme
    Bw = (y86 - wf) / 16.0
    melody(sc, STRINGS2, wf, Bw, 1, 46)
    rock(sc, wf, Bw, 1, strings=36, acc_vel=28)
    melody(sc, STRINGS2, wf + 8 * Bw, Bw, 2, 50)
    rock(sc, wf + 8 * Bw, Bw, 2, strings=40, acc_vel=30, t_end=y86)
    sc.ramp(STRINGS, 11, hn, y86, 90, 124)
    pedal(sc, wf, y86, 4 * Bw)
    harp_gliss(sc, y86 - 0.75, "C3", n=17, step=0.044, vel=56, scale=C_MAJ_SCALE, root_name="C")

    # ---- 1986: the theme in C major, bright ----------------------------------------
    wv, sl, gn, hy, pr, sn = c["waves"], c["slipped"], c["gone"], c["hey"], c["promise"], c["since"]
    sc.cc(STRINGS, 11, 100, y86)
    B6 = (sl - y86) / 16.0
    melody(sc, FLUTE, y86, B6, 0, 56)
    melody(sc, BOX, y86, B6, 0, 38, octave=1)
    rock(sc, y86, B6, 0, strings=40, acc_vel=34, major=True, acc_ch=HARP)
    melody(sc, FLUTE, y86 + 8 * B6, B6, 1, 58)
    rock(sc, y86 + 8 * B6, B6, 1, strings=42, acc_vel=34, major=True, acc_ch=HARP, t_end=sl)
    t, i = y86, 0
    while t < sl - 0.1:
        sc.note(PIZZ, ["C3", "G3"][i % 2], t, 0.25, 40)
        t += B6
        i += 1
    sc.chord(PIANO, ["C2", "C3"], y86, 0.9, 52)
    pedal(sc, y86, sl, 4 * B6)
    # ...it slips off her finger: the music stops, a celesta falls
    sc.cc(STRINGS, 11, 40, sl + 0.05)
    for j, n_ in enumerate(["E6", "C6", "A5", "E5", "C5"]):
        sc.note(CELESTA, n_, at("slipped") + 0.25 + 0.16 * j, 0.9, 42 - 4 * j)
    sc.note(STRINGS2, "B3", at("finger") - 0.2, gn - at("finger") + 0.3, 26)
    # "Walter... it's gone!" - tremolo, A minor, low
    sc.cc(STRINGS, 11, 100, gn)
    sc.chord(TREM, ["A2", "E3", "A3", "C4"], gn, hy - gn + 0.1, 46)
    sc.ramp(TREM, 11, gn, hy, 70, 110)
    sc.chord(PIANO, ["A1", "A2"], gn, hy - gn, 48)
    sc.cc(TREM, 11, 0, hy + 0.1)
    # "Hey. I'll find it.  I promise." - the theme, tender, ending on F (hope)
    Bh = (sn - hy) / 16.0
    melody(sc, PIANO, hy, Bh, 0, 46)
    rock(sc, hy, Bh, 0, strings=34, acc_vel=28)
    melody(sc, PIANO, hy + 8 * Bh, Bh, 1, 48)
    rock(sc, hy + 8 * Bh, Bh, 1, strings=38, acc_vel=28, t_end=sn)
    sc.chord(STRINGS2, ["F3", "A3", "C4", "F4"], at("I promise") + 0.1, sn - at("I promise") + 0.2, 40)
    sc.note(CELESTA, "C6", at("I promise") + 0.4, 1.2, 36)
    pedal(sc, hy, sn, 4 * Bh)

    # ---- EVER SINCE: a driving ostinato, building ------------------------------------
    sm, wi, sg, cf = c["summer"], c["winter"], c["single"], c["coffee"]
    E8 = 0.17
    t, i = sn, 0
    prog = [("A2", ["A3", "C4", "E4"]), ("F2", ["F3", "A3", "C4"]), ("C2", ["C3", "E3", "G3"]),
            ("G2", ["G3", "B3", "D4"])]
    seg = (cf - sn) / 4.0
    for k, (bass, tones) in enumerate(prog):
        tb = sn + k * seg
        sc.note(PIANO, bass, tb, seg, 54 + 4 * k)
        sc.note(PIANO, up(bass, -1), tb, seg, 44 + 4 * k)
        sc.chord(STRINGS, [bass, tones[0], tones[2]], tb, seg + 0.05, 40 + 6 * k)
        t = tb
        j = 0
        while t < tb + seg - 0.05:
            sc.note(PIANO, (tones + [up(tones[0])])[[0, 1, 2, 3, 2, 1][j % 6]], t, E8 * 1.5, 36 + 3 * k)
            t += E8
            j += 1
    sc.ramp(STRINGS, 11, sn, cf, 80, 126)
    sc.chord(TREM, ["E4", "A4"], sg, cf - sg, 40)
    sc.ramp(TREM, 11, sg, cf, 50, 120)
    sc.cc(TREM, 11, 0, cf + 0.05)
    for t_ in (sm, wi, sg):
        sc.note(TIMP, "A1", t_, 0.8, 70)
        sc.chord(PIZZ, ["A4", "E5"], t_, 0.3, 54)
    melody(sc, STRINGS2, sn + 0.1, (sg - sn) / 8.0, 2, 54)
    pedal(sc, sn, cf, seg)

    # ---- ANNIE: warm, F major ---------------------------------------------------------
    sw, spg, stp, an, st = c["seawall"], c["spring"], c["stopped"], c["anyway"], c["storm"]
    sc.cc(STRINGS, 11, 100, cf)
    Bc = (spg - cf) / 16.0
    melody(sc, STRINGS2, cf, Bc, 1, 52, major=True)
    melody(sc, PIANO, cf, Bc, 1, 46, major=True)
    rock(sc, cf, Bc, 1, strings=44, acc_vel=32, major=True)
    melody(sc, STRINGS2, cf + 8 * Bc, Bc, 0, 50, major=True, t_end=spg)
    rock(sc, cf + 8 * Bc, Bc, 2, strings=42, acc_vel=30, major=True, t_end=spg)
    sc.note(CELESTA, "C6", sw + 0.3, 1.2, 34)
    sc.note(CELESTA, "G6", sw + 0.5, 1.2, 28)
    pedal(sc, cf, spg, 4 * Bc)
    # "Then last spring..." - the floor drops out: a low D, alone
    sc.note(STRINGS, "D2", spg, stp - spg + 0.3, 36)
    sc.note(PIANO, "D1", spg + 0.05, 2.5, 40)
    sc.ramp(STRINGS, 11, spg + 0.4, stp + 0.5, 100, 60)
    # "...the coffee stopped coming." - one slow phrase on the music box, far away
    seq(sc, BOX, stp + 0.5, [("E5", 0, 1), ("A5", 1, 1), ("C6", 2, 2), ("B5", 4, 1), ("A5", 5, 3)], unit=0.36, vel=36)
    sc.chord(PIANO, ["A1", "E2", "C3"], stp + 0.4, an - stp, 30)
    pedal(sc, spg, an)
    # "He kept looking anyway." - a slow pulse, minor
    sc.cc(STRINGS, 11, 90, an)
    for k in range(int((st - an) / 0.55)):
        sc.note(PIANO, "A2" if k % 2 == 0 else "E2", an + 0.55 * k, 0.5, 38)
    sc.chord(STRINGS2, ["A3", "C4"], an, st - an + 0.1, 30)
    melody(sc, CELLO, an + 0.1, (st - an) / 8.0, 3, 46, t_end=st)

    # ---- THE STORM ------------------------------------------------------------------------
    bm, osd, d2, sng, fc, kn, dg, still = (c["bymorning"], c["oldsand"], c["det2"], c["sing"], c["face"], c["knees"],
                                           c["dug"], c["still"])
    sc.chord(TREM, ["A1", "A2", "D#3", "A3"], st, bm - st, 54)
    sc.ramp(TREM, 11, st, c["bolt"], 70, 127)
    sc.cc(TREM, 11, 0, bm + 0.05)
    t = st
    while t < bm - 0.2:                  # a timpani roll
        sc.note(TIMP, "A1", t, 0.1, 50 + 30 * (t - st) / (bm - st))
        t += 0.09
    sc.chord(PIANO, ["A0", "A1", "D#2", "A2"], c["bolt"], 1.6, 96)
    sc.note(TIMP, "D2", c["bolt"], 1.0, 110)
    sc.chord(STRINGS, ["A1", "D#2", "A2"], c["bolt"], bm - c["bolt"], 60)
    # "By morning..." - quiet: a high, thin chord; a low note under the red DAY
    sc.cc(STRINGS, 11, 70, bm)
    sc.chord(STRINGS2, ["E5", "A5"], bm, d2 - bm, 26)
    sc.chord(PIANO, ["A1", "A2"], at("By morning") + 0.1, 2.0, 44)
    sc.note(TIMP, "A1", at("By morning") + 0.1, 1.2, 56)
    seq(sc, CELESTA, osd + 0.3, [("E6", 0, 1), ("B5", 1, 1), ("A5", 2, 2)], unit=0.4, vel=28)
    pedal(sc, bm, d2)
    # "And his detector..." - tremolo rising with the meter, a heartbeat
    for k, n_ in enumerate(["E3", "F3", "F#3", "G3", "G#3"]):
        tk = d2 + k * (sng - d2) / 5
        sc.chord(TREM, [n_, up(n_)], tk, (sng - d2) / 5 + 0.02, 40 + 6 * k)
    sc.ramp(TREM, 11, d2, sng, 60, 120)
    t = d2
    while t < fc:
        sc.note(TIMP, "A1", t, 0.2, 56)
        sc.note(TIMP, "A1", t + 0.22, 0.2, 40)
        t += 0.75 if t < sng else 0.55
    # "...started to sing." - a held high note over everything
    sc.chord(TREM, ["G#3", "B3", "E4", "G#4"], sng, fc - sng + 0.05, 64)
    sc.chord(STRINGS2, ["E5", "G#5"], sng, kn - sng + 0.1, 46)
    sc.cc(TREM, 11, 0, fc + 0.05)
    sc.note(STRINGS2, "B5", fc, kn - fc + 0.2, 40)
    # he drops to his knees and digs: low strings, driving
    sc.cc(STRINGS, 11, 100, kn)
    t, i = kn, 0
    while t < still - 0.05:
        sc.note(STRINGS, ["E2", "E2", "E3", "E2"][i % 4], t, 0.16, 54 + 2 * i // 4)
        sc.note(PIANO, ["E1", "E2"][i % 2], t, 0.15, 40 + i // 2)
        t += 0.18
        i += 1
    sc.chord(TREM, ["E3", "G#3", "B3", "D4"], dg, still - dg, 50)
    sc.ramp(TREM, 11, dg, still, 60, 127)
    sc.cc(TREM, 11, 0, still + 0.02)
    for t_ in (kn + 0.4, dg):
        sc.note(TIMP, "E2", t_, 0.5, 90)
    harp_gliss(sc, still - 0.85, "E3", n=18, step=0.045, vel=58, scale=C_MAJ_SCALE, root_name="C")

    # ---- "IT WAS STILL THERE." - home, at last: C major ----------------------------------
    ins, wa, fi, ch_, hr, lu, spv, smd, ann, sry = (c["inside"], c["wa"], c["finger"], c["chain"], c["heart"],
                                                    c["lookup"], c["skypov"], c["smiled"], c["annie"], c["sorry"])
    sc.chord(PIANO, ["C1", "C2", "G2", "C3", "E3", "G3", "C4", "E4"], still, ins - still + 0.5, 84)
    sc.chord(STRINGS, ["C2", "G2", "C3", "E3", "G3", "C4"], still, ins - still + 0.3, 66)
    sc.chord(STRINGS2, ["E4", "G4", "C5", "E5"], still, ins - still + 0.3, 56)
    sc.note(TIMP, "C2", still, 2.0, 110)
    sc.note(TIMP, "G1", still + 0.7, 1.0, 70)
    glide_t = still + 0.4
    for j, n_ in enumerate(["C6", "E6", "G6", "C7"]):
        sc.note(CELESTA, n_, glide_t + 0.14 * j, 1.6, 46 + 2 * j)
    pedal(sc, still, ins)
    # "Inside, it said..." - the music box from 1986
    Bi = (fi - ins) / 12.0
    sc.cc(STRINGS, 11, 85, ins)
    melody(sc, BOX, ins + 0.1, Bi, 0, 42, major=True, octave=1)
    melody(sc, PIANO, ins + 0.1, Bi, 0, 38, major=True)
    rock(sc, ins, Bi, 0, acc_vel=26, major=True)
    # "W and A.  Forever." - the strings take it, warm
    Bwa = (fi - wa) / 8.0
    melody(sc, STRINGS2, wa, Bwa, 1, 50, major=True)
    sc.chord(STRINGS, ["F2", "C3", "A3"], wa, 4 * Bwa, 44)
    sc.chord(STRINGS, ["G2", "D3", "B3"], wa + 4 * Bwa, 4 * Bwa + 0.1, 46)
    sc.chord(PIANO, ["F2", "C3", "A3"], wa, 4 * Bwa, 38)
    sc.chord(PIANO, ["G2", "D3", "B3"], wa + 4 * Bwa, 4 * Bwa, 40)
    sc.note(CELESTA, "E6", at("Forever") + 0.2, 1.6, 38)
    pedal(sc, ins, fi, 4 * Bwa)

    # ---- THE CHAIN -----------------------------------------------------------------------
    Bf = (hr - fi) / 16.0
    melody(sc, PIANO, fi, Bf, 2, 48, major=True)
    rock(sc, fi, Bf, 2, strings=40, acc_vel=30, major=True)
    melody(sc, PIANO, fi + 8 * Bf, Bf, 3, 50, major=True)
    rock(sc, fi + 8 * Bf, Bf, 0, strings=44, acc_vel=30, major=True, t_end=hr)
    sc.note(CELESTA, "G6", at("chain") + 0.3, 1.0, 32)
    pedal(sc, fi, hr, 4 * Bf)
    # "...right by his heart." - the strings swell
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4"], hr, lu - hr + 0.1, 50)
    sc.chord(STRINGS2, ["A4", "C5"], hr, lu - hr + 0.1, 44)
    sc.ramp(STRINGS, 11, hr, lu, 90, 118)
    sc.chord(PIANO, ["F1", "F2", "C3", "A3"], hr, lu - hr, 48)
    seq(sc, PIANO, hr + 0.4, [("A4", 0, 1), ("C5", 1, 1), ("F5", 2, 2)], unit=0.4, vel=42)
    pedal(sc, hr, lu)

    # ---- THE SKY: the theme, whole, answered -----------------------------------------------
    sc.cc(STRINGS, 11, 105, lu)
    Bs = (ann - lu) / 16.0
    melody(sc, STRINGS2, lu, Bs, 0, 60, major=True)
    melody(sc, PIANO, lu, Bs, 0, 52, major=True, octave=1)
    rock(sc, lu, Bs, 0, strings=54, acc_vel=36, bass_vel=56, major=True)
    melody(sc, STRINGS2, lu + 8 * Bs, Bs, 2, 64, major=True)
    melody(sc, PIANO, lu + 8 * Bs, Bs, 2, 54, major=True, octave=1)
    rock(sc, lu + 8 * Bs, Bs, 2, strings=58, acc_vel=36, bass_vel=56, major=True, t_end=ann)
    harp_gliss(sc, spv + 0.02, "C3", n=19, step=0.042, vel=56, scale=C_MAJ_SCALE, root_name="C")
    harp_gliss(sc, smd + 0.3, "C4", n=12, step=0.05, vel=48, scale=C_MAJ_SCALE, root_name="C")
    sc.note(TIMP, "C2", smd + 0.3, 1.2, 64)
    pedal(sc, lu, ann, 4 * Bs)
    # "Found it, Annie." - the strings hold; "Sorry it took so long." - the last phrase, home
    sc.chord(STRINGS, ["A1", "E2", "C3", "A3"], ann, sry - ann + 0.1, 46)
    sc.chord(STRINGS2, ["C5", "E5"], ann, sry - ann + 0.1, 40)
    sc.chord(PIANO, ["A1", "A2", "E3", "C4"], ann, sry - ann, 42)
    sc.note(CELESTA, "E6", at("Annie") + 0.3, 1.4, 34)
    pedal(sc, ann, sry)
    Br = (c["never2"] - sry) / 8.0
    melody(sc, STRINGS2, sry, Br, 3, 56, major=True)
    melody(sc, PIANO, sry, Br, 3, 48, major=True)
    rock(sc, sry, Br, 3, strings=48, acc_vel=32, major=True)
    pedal(sc, sry, c["never2"], 4 * Br)

    # ---- AFTER ------------------------------------------------------------------------------
    nv2, now = c["never2"], c["now"]
    dur = c["duration"]
    Bn = (now - nv2) / 8.0
    melody(sc, PIANO, nv2, Bn, 1, 40, major=True)
    sc.chord(PIANO, ["F2", "C3"], nv2, 4 * Bn, 32)
    sc.chord(PIANO, ["G2", "D3"], nv2 + 4 * Bn, 4 * Bn, 32)
    sc.chord(STRINGS, ["F2", "C3", "A3"], nv2, now - nv2 + 0.1, 32)
    pedal(sc, nv2, now, 4 * Bn)
    # "Now every morning... I bring him his coffee." - the music box and the strings, home on C
    Bo = (c["endcard"] - now) / 8.0
    melody(sc, BOX, now + 0.1, Bo, 0, 40, major=True, octave=1)
    melody(sc, STRINGS2, now + 0.1, Bo, 0, 44, major=True)
    rock(sc, now, Bo, 0, strings=40, acc_vel=28, major=True)
    pedal(sc, now, c["endcard"], 4 * Bo)
    ec = c["endcard"]
    Be = 0.62
    melody(sc, PIANO, ec, Be, 3, 46, major=True)
    melody(sc, BOX, ec, Be, 3, 34, major=True, octave=1)
    fin = ec + 4 * Be
    sc.chord(PIANO, ["G1", "G2", "D3", "B3"], ec, 4 * Be, 38)
    sc.chord(PIANO, ["C1", "C2", "G2", "E3", "G3", "C4"], fin, dur - fin, 48)
    sc.chord(STRINGS, ["C2", "G2", "E3", "C4"], ec, dur - ec, 42)
    sc.cc(STRINGS, 11, 100, ec)
    sc.ramp(STRINGS, 11, dur - 2.5, dur, 100, 20)
    sc.note(BOX, "E6", fin + Be, dur - fin - Be, 36)
    sc.note(CELESTA, "G6", fin + 2 * Be, 2.0, 28)
    harp_gliss(sc, fin + 0.05, "C4", n=12, step=0.06, vel=40, scale=C_MAJ_SCALE, root_name="C")
    pedal(sc, ec, dur)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
