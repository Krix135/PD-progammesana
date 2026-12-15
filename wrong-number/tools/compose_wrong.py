"""Compose the score for "The Wrong Number" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

A lo-fi love song in F: an electric piano, a soft swung beat, a round bass,
vibraphone, and his nylon guitar (the one on his bedroom wall) for the tune.

THE TEXT: one theme in two halves, starting on the two notes of a text
arriving (C, A: "ding-dong").

  A   C6 A5 . C6 | D6 C6 A5 . | F5 G5 A5 C6 | . A5 G5 .     - it stops on G, waiting
  B   C6 A5 . C6 | D6 F6 E6 . | D6 C6 A5 G5 | . F5 . .      - it comes home to F

  hook        a quick beat under the flood of texts, every hi-hat a message;
              the split screen drops in the bass; a hit on "life."
  night one   the groove, sleepy; a "bwomp" for "My thumbs didn't."; a ding
              at 2 a.m.; the beat stops dead when she hits send, and picks
              up when he answers; a sliding "uh-oh" when she sees the name;
              strings and the first half of A on the vibes for "No worries";
              a giggle on the pizzicato; just the piano "in the dark"
  months      the groove again; a cheeky "ta-da" for "On purpose"; "He texted
              back." and the montage goes double-time with A on the guitar
  bad day     the piano alone; strings for "Tell me everything"
  neighbours  an oom-pah under the shower; a sour note on "Badly."; the groove
              back for his toast; three stops for the rule (photos, calls,
              THE RULE)
  falling     tremolo rising under "he wrote..."; strings and a harp for
              "falling for a wrong number", the two text notes on "wrong
              number"
  the date    a nervous pizzicato clock; a note up for Saturday, seven, the
              café; it stops at her door; "dun... dun" for his; two plinks
              for the nods
  the lift    lift music: a quiet vibraphone bossa... cut dead by his phone
              buzzing; one high harmonic; "Pineapple?"
  the twist   a reversed swell into "Five months."; the big hit on "One wall.";
              then the whole theme, A and B, on guitar and strings with the
              beat, stabs on "Him." and "Me.", thinning out for "He's still
              Wrong Number in my phone", landing on F exactly on "made."
  end card    F held; the vibes play the text notes one last time

usage: python3 tools/compose_wrong.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "rival", "tools"))
import compose_part2 as CP2  # noqa: E402
import compose_rival as CR  # noqa: E402,F401
from compose_part2 import Score, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM  # noqa: E402
from compose_rival import (BASS, BRASS, CELLO, CRASH, EP, GLOCK, HARP, HAT, KICK, OHAT, RIM, SHAKER,  # noqa: E402
                           SNARE, SUS, drum, gliss, line, roll, sh, timp_roll)

VIBES, GTR = BOX, 15
CP2.PROGRAMS.update({VIBES: 11, GTR: 24, BRASS: 60, BASS: 33, EP: 4})   # vibraphone, nylon guitar, horn

# THE TEXT (note, beat, beats)
TA = [("C6", 0, .5), ("A5", .5, 1), ("C6", 1.5, .5), ("D6", 2, .5), ("C6", 2.5, .5), ("A5", 3, 1),
      ("F5", 4, .5), ("G5", 4.5, .5), ("A5", 5, .5), ("C6", 5.5, 1), ("A5", 6.5, .5), ("G5", 7, 1)]
TB = [("C6", 0, .5), ("A5", .5, 1), ("C6", 1.5, .5), ("D6", 2, .5), ("F6", 2.5, .5), ("E6", 3, 1),
      ("D6", 4, .5), ("C6", 4.5, .5), ("A5", 5, .5), ("G5", 5.5, 1), ("F5", 6.5, 1.5)]
BBM7 = ("A#1", ["D4", "F4", "A4", "C5"])
AM7 = ("A1", ["C4", "E4", "G4", "A4"])
GM9 = ("G1", ["A#3", "D4", "F4", "A4"])
C9 = ("C2", ["A#3", "D4", "E4", "G4"])
FMA9 = ("F1", ["E4", "G4", "A4", "C5"])
DM7 = ("D2", ["C4", "D4", "F4", "A4"])
PROG = [BBM7 + (2,), AM7 + (2,), GM9 + (2,), C9 + (2,)]
PROG_B = [BBM7 + (2,), AM7 + (2,), GM9 + (1,), C9 + (1,), FMA9 + (2,)]
# lift music: a little bossa in F
BOSSA = [("F1", ["E4", "A4", "C5"], 2), ("G1", ["F4", "A#4", "D5"], 1), ("C2", ["E4", "A#4", "D5"], 1)]
FIFTH = {"F1": "C2", "G1": "D2", "C2": "G1"}


def strum(sc, ch, tones, t, dur, vel, gap=0.014):
    for i, x in enumerate(tones):
        sc.note(ch, x, t + gap * i, max(0.08, dur - gap * i), vel - 2 * i)


def lofi(sc, t0, q, prog, t_end, kick=56, snare=42, hat=26, bass=54, ep=34, swing=0.1, pad=0, rim=0, shaker=0,
         drums_from=None):
    """a lo-fi groove: the electric piano and the bass follow `prog` (root,
    tones, beats); swung hi-hats, kick on 1 and the and of 2, snare on 2 and 4"""
    t, k = t0, 0
    while t < t_end - 0.05:
        root, tones, beats = prog[k % len(prog)]
        e = min(t + beats * q, t_end)
        if ep:
            strum(sc, EP, tones, t, e - t - 0.04, ep)
        if bass:
            sc.note(BASS, root, t, min(q * 0.9, e - t), bass)
            if beats >= 2 and t + 1.5 * q < e - 0.05:
                sc.note(BASS, sh(root, 1), t + 1.5 * q + swing * q, q * 0.4, bass - 12)
        if pad:
            sc.chord(STRINGS2, [sh(x, -1) for x in tones[:3]], t, e - t + 0.05, pad)
        t = e
        k += 1
    j = 0
    d0 = drums_from if drums_from is not None else t0
    while True:
        tk = t0 + j * q / 2 + (swing * q if j % 2 else 0)
        if tk >= t_end - 0.03:
            break
        if tk >= d0 - 0.01:
            pos = j % 8
            if kick and pos in (0, 3):
                drum(sc, KICK, tk, kick - (10 if pos == 3 else 0), 0.2)
            if snare and pos in (2, 6):
                drum(sc, SNARE, tk, snare, 0.2)
            if rim and pos in (2, 6):
                drum(sc, RIM, tk, rim, 0.1)
            if hat:
                drum(sc, HAT, tk, hat + (5 if j % 2 == 0 else 0), 0.08)
            if shaker:
                drum(sc, SHAKER, tk, shaker, 0.08)
        j += 1


def hold(sc, chord, t, dur, ep=34, bass=50, pad=0):
    root, tones = chord[:2]
    if ep:
        strum(sc, EP, tones, t, dur, ep)
    if bass:
        sc.note(BASS, root, t, dur, bass)
    if pad:
        sc.chord(STRINGS2, [sh(x, -1) for x in tones[:3]], t, dur + 0.1, pad)


def stab(sc, chord, t, vel=56, crash=0):
    root, tones = chord[:2]
    strum(sc, EP, tones, t, 0.35, vel, gap=0.006)
    sc.note(BASS, root, t, 0.35, vel + 4)
    sc.chord(PIZZ, [sh(x, -1) for x in tones[:3]], t, 0.2, vel - 6)
    drum(sc, KICK, t, vel + 20)
    drum(sc, SNARE, t, vel - 6)
    if crash:
        drum(sc, CRASH, t, crash, 1.2)


def sparkle(sc, t, vel=36):
    gliss(sc, t, lo="F5", n=8, step=0.03, vel=vel, scale=(0, 2, 4, 7, 9), root="F", ch=GLOCK)
    gliss(sc, t + 0.02, lo="F4", n=10, step=0.03, vel=vel - 8, scale=(0, 2, 4, 7, 9), root="F", ch=HARP)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]
    q = 0.7

    # ---- HOOK: the flood of texts; the split screen; "life." -----------------------------------------------------------
    life, best = at("life."), c["best"]
    qh = 0.48
    hold(sc, BBM7, 0.0, 2 * qh, ep=38, bass=0)
    hold(sc, AM7, 2 * qh, c["split"] - 2 * qh, ep=36, bass=0)
    t = 0.0
    i = 0
    flood = ["F5", "A5", "C6", "A5", "D6", "C6", "E6", "C6"]
    while t < c["split"] - 0.05:                                     # every hi-hat a message
        drum(sc, HAT, t, 30 + (6 if i % 2 == 0 else 0), 0.08)
        if i % 4 == 0:
            drum(sc, KICK, t, 48)
        sc.note(VIBES, flood[i % len(flood)], t, 0.3, 34 + i)
        t += 0.24
        i += 1
    lofi(sc, c["split"], qh, [GM9 + (1,), C9 + (1,)], life, kick=66, snare=0, hat=34, bass=62, ep=40, swing=0.0)
    roll(sc, SNARE, life - 0.6, life - 0.02, 18, 58, step=0.06)
    gliss(sc, life - 0.4, lo="C5", n=10, step=0.035, vel=40, scale=(0, 2, 4, 7, 9), root="F", ch=VIBES)
    hold(sc, FMA9, life, best - life + 0.6, ep=56, bass=70, pad=46)                      # "...my life."
    sc.chord(STRINGS, ["F4", "A4", "C5", "E5"], life, best - life + 0.4, 50)
    drum(sc, KICK, life, 100)
    drum(sc, CRASH, life, 60, 2.0)
    sc.chord(GLOCK, ["C6", "F6", "A6"], life + 0.03, 1.2, 40)
    line(sc, VIBES, life + 0.05, TA, 0.2, 40, last=2)                                     # ding-dong
    sc.ramp(STRINGS, 11, best - 0.3, best + 0.3, 100, 30)

    # ---- NIGHT ONE: "My best friend got a new number..." -------------------------------------------------------------------
    send1, reply1, face1 = c["send1"], c["reply1"], c["face1"]
    lofi(sc, best, q, PROG, send1 - 0.03, kick=50, snare=0, hat=24, bass=50, ep=32, rim=34, drums_from=best + 2.8)
    sc.cc(STRINGS, 11, 100, best + 0.5)
    for k_ in range(3):                                                                  # the text notes, softly
        line(sc, VIBES, best + 0.05 + k_ * 8 * q, TA, q, 30, last=2, t_end=send1 - 0.1)
    sc.note(PIZZ, "A3", at("didn't.") + 0.05, 0.25, 50)                                    # bwomp
    sc.note(PIZZ, "G#3", at("didn't.") + 0.3, 0.4, 46)
    sc.note(GLOCK, "C7", c["two"] + 0.1, 0.8, 40)                                           # 2:04 AM
    sc.note(GLOCK, "F6", c["two"] + 0.28, 0.8, 34)
    sc.note(VIBES, "C6", c["dots1"], 0.6, 24)                                               # ... (dots)
    lofi(sc, reply1, q, [GM9 + (1,), C9 + (1,)], face1, kick=50, snare=0, hat=24, bass=52, ep=32, rim=34)
    for i, nm in enumerate(["E5", "D#5", "D5", "C#5"]):                                     # uh-oh
        sc.note(EP, nm, face1 + 0.05 + i * 0.16, 0.3 if i < 3 else 0.9, 44 - 2 * i)
    sc.note(PIZZ, "F2", face1 + 0.05, 0.3, 50)
    sc.note(PIZZ, "E2", face1 + 0.7, 0.5, 46)
    sc.note(VIBES, "A5", at("Sorry!") + 0.02, 0.4, 32)                                       # sent

    # ---- "No worries. For the record... pineapple is valid" -----------------------------------------------------------------
    wo, la = c["worries"], c["laugh"]
    for k_, ch_ in enumerate([BBM7, AM7, GM9, C9]):
        hold(sc, ch_, wo + k_ * 1.0, 1.0, ep=30, bass=44, pad=30 + 2 * k_)
    line(sc, VIBES, at("No worries.") + 0.05, TA, 0.42, 34, last=4)
    valid = end("valid.")
    sparkle(sc, valid - 0.25, 38)
    sc.note(GLOCK, "F6", valid - 0.05, 0.8, 38)

    # ---- "I laughed so hard. Alone. In the dark." ------------------------------------------------------------------------
    alone, dark, nxt = at("Alone."), at("In the dark."), c["next"]
    lofi(sc, la, q, [FMA9 + (2,), DM7 + (2,)], alone, kick=48, snare=0, hat=24, bass=50, ep=32, rim=32)
    for i in range(8):                                                                    # a giggle
        sc.note(PIZZ, "C5" if i % 2 == 0 else "A4", la + 0.1 + i * 0.12, 0.1, 44 - i * 2)
    hold(sc, GM9, alone, dark - alone, ep=30, bass=40)
    hold(sc, ("G1", ["A#3", "D4", "F4"]), dark, nxt - dark, ep=26, bass=36)
    sc.note(VIBES, "D5", dark + 0.4, 1.2, 22)

    # ---- THE NEXT NIGHT: the groove again; "On purpose" ------------------------------------------------------------------------
    back = c["back"]
    lofi(sc, nxt, q, PROG, back - 0.03, kick=52, snare=40, hat=26, bass=54, ep=34, drums_from=nxt + 1.4)
    line(sc, VIBES, nxt + 0.05, TA, q, 30, last=4, t_end=back - 0.1)
    pp = end("purpose.") + 0.02
    sc.note(PIZZ, "C5", pp, 0.15, 48)                                                          # ta-
    sc.note(PIZZ, "F5", pp + 0.17, 0.3, 52)                                                    # -da
    sc.note(GLOCK, "F6", pp + 0.17, 0.6, 36)

    # ---- "He texted back." the montage, double-time; A on the guitar --------------------------------------------------------------
    bad = c["bad"]
    qm = (bad - back - 0.05) / 8.0
    drum(sc, CRASH, back, 50, 1.4)
    lofi(sc, back, qm, PROG, bad - 0.02, kick=62, snare=48, hat=30, bass=58, ep=38, swing=0.05, pad=34, shaker=22)
    line(sc, GTR, back + 0.02, TA, qm, 62, t_end=bad - 0.05)
    line(sc, VIBES, back + 0.02, TA, qm, 30, t_end=bad - 0.05, octave=0)
    for k_ in ("m2", "m3", "m4"):
        drum(sc, OHAT, c[k_], 34, 0.3)
    drum(sc, CRASH, c["m4"], 46, 1.2)
    roll(sc, SNARE, bad - 0.45, bad - 0.05, 20, 46, step=0.05)

    # ---- "Bad day." the piano alone; "Tell me everything." -----------------------------------------------------------------------
    nb = c["neighbor"]
    tell = at("Tell me everything.")
    hold(sc, DM7, bad, tell - bad, ep=30, bass=40)
    hold(sc, BBM7, tell, nb - tell, ep=32, bass=42, pad=30)
    sc.note(VIBES, "A5", tell + 0.1, 0.8, 26)
    sc.note(VIBES, "F5", tell + 0.5, 1.0, 24)

    # ---- "My neighbor sings in the shower. Badly." an oom-pah; a sour note --------------------------------------------------------
    ha = c["ha"]
    t = nb + 0.05
    i = 0
    while t < ha - 0.1:
        sc.note(PIZZ, ["F2", "A3", "C3", "A3"][i % 4], t, 0.15, 40 - 4 * (i % 2))
        t += 0.35
        i += 1
    sc.chord(VIBES, ["E5", "F5"], at("Badly.") + 0.05, 0.6, 38)                                  # sour
    sc.note(EP, "B3", at("Badly.") + 0.05, 0.6, 30)

    # ---- "Ha. Mine burns toast every morning." the groove; THE RULE --------------------------------------------------------------
    ph = c["photos"]
    lofi(sc, ha, q, PROG, ph - 0.03, kick=50, snare=38, hat=24, bass=52, ep=32, drums_from=ha + 0.7)
    sc.note(GLOCK, "C7", end("every morning.") + 0.05, 0.6, 34)                                 # ding (the toaster)
    th = c["then"]
    for word, chord in (("photos.", BBM7), ("called.", AM7), ("rule.", DM7)):
        stab(sc, chord, end(word) + 0.02, 54, crash=36 if word == "rule." else 0)     # right after each word
    t = ph
    while t < th - 0.05:
        drum(sc, HAT, t, 22, 0.06)
        t += q / 2

    # ---- "Then one night, he wrote..." ---------------------------------------------------------------------------------------------
    fa, f2, met = c["falling"], c["face2"], c["met"]
    sc.chord(TREM, ["A#3", "D4", "E4", "G4"], th, fa - th, 30)
    sc.ramp(TREM, 11, th, fa - 0.1, 50, 118)
    sc.note(CELLO, "C2", th, fa - th, 34)
    timp_roll(sc, "C2", th + 0.3, at("wrote...") - 0.05, 18, 46, step=0.07)
    sc.cc(TREM, 11, 100, fa + 0.2)
    # "I think I'm falling for a wrong number." strings, a harp; the text notes on "wrong number"
    gw = end("wrote...") + 0.02                                                                  # in the gap
    gliss(sc, gw, lo="F3", n=14, step=max(0.012, (at("I think I'm") - gw - 0.04) / 14), vel=44,
          scale=(0, 2, 4, 7, 9), root="F")
    sc.chord(STRINGS, ["D4", "F4", "A4", "C5"], fa, f2 - fa + 0.1, 46)
    sc.chord(STRINGS2, ["A#2", "F3", "A#3"], fa, f2 - fa + 0.1, 40)
    sc.note(BASS, "A#1", fa, f2 - fa, 46)
    strum(sc, EP, BBM7[1], fa, f2 - fa, 34)
    wn = at("a wrong number.")
    sc.note(VIBES, "C6", wn + 0.15, 0.4, 44)
    sc.note(VIBES, "A5", wn + 0.4, 0.9, 42)
    hold(sc, FMA9, f2, met - f2 + 0.1, ep=38, bass=50, pad=40)                                   # she blushes
    sc.chord(STRINGS, ["C5", "E5", "A5"], f2, met - f2 + 0.1, 44)
    sparkle(sc, f2 + 0.05, 34)

    # ---- THE DATE: a nervous clock; Saturday, seven, the café; her door; his -----------------------------------------------------------
    door, n2, nod, lift = c["door"], c["neigh2"], c["nod"], c["lift"]
    qd = 0.6
    lofi(sc, met, qd, PROG, door + 0.6, kick=50, snare=36, hat=26, bass=52, ep=32, drums_from=met + 1.2)
    t = met
    i = 0
    while t < door + 0.55:                                                                       # tick, tock
        sc.note(PIZZ, "C6" if i % 2 == 0 else "G5", t, 0.08, 30 + (4 if i % 2 == 0 else 0))
        t += qd / 2
        i += 1
    for w, nm in (("Saturday.", "C6"), ("Seven", "D6"), ("The café", "F6")):
        sc.note(GLOCK, nm, at(w) + 0.05, 0.6, 38)
    od = at("door...")
    hold(sc, BBM7, door + 0.6, n2 - door - 0.6 + 0.1, ep=26, bass=0, pad=28)                     # the door opens...
    sc.note(VIBES, "C6", od + 0.1, 0.8, 26)
    his = at("his.")
    sc.note(PIZZ, "F2", his + 0.05, 0.3, 56)                                                     # dun...
    sc.note(PIZZ, "E2", his + 0.42, 0.5, 52)                                                     # ...dun
    sc.note(BASS, "E1", his + 0.42, 0.5, 40)
    nd = at("nodded.")
    sc.note(PIZZ, "C5", nd - 0.05, 0.1, 40)                                                      # nod
    sc.note(PIZZ, "C5", nd + 0.22, 0.1, 36)                                                      # nod

    # ---- THE LIFT: lift music, cut dead by his phone -------------------------------------------------------------------------------
    bzz = c["bzz"]
    ql = 0.55
    t, k = lift + 0.25, 0
    while t < bzz - 0.02:
        root, tones, beats = BOSSA[k % len(BOSSA)]
        e = min(t + beats * ql, bzz - 0.01)
        sc.chord(VIBES, tones, t, e - t, 26)
        sc.note(BASS, root, t, min(ql * 0.8, e - t), 38)
        if beats >= 2 and t + 1.5 * ql < e:
            sc.note(BASS, FIFTH[root], t + 1.5 * ql, ql * 0.4, 32)
        t = e
        k += 1
    t = lift + 0.25
    i = 0
    while t < bzz - 0.02:                                                                         # clave on the rim
        if i % 16 in (0, 3, 6, 10, 12):
            drum(sc, RIM, t, 30, 0.06)
        drum(sc, SHAKER, t, 18, 0.05)
        t += ql / 4
        i += 1
    line(sc, CELESTA, lift + 0.25, TA, ql, 24, t_end=bzz - 0.02, legato=0.8)                       # the tune, as muzak
    # silence; one high harmonic; "Pineapple?"
    pine, rv, wall, lau = c["pine"], c["reveal"], c["wall"], c["laughing"]
    sc.note(STRINGS, "A6", c["buzz2"] + 0.1, pine - c["buzz2"] + 0.8, 22)
    sc.cc(STRINGS, 11, 100, c["buzz2"])
    roll(sc, SUS, end("Pineapple?", 1) + 0.05, rv - 0.03, 8, 52, step=0.04)                       # swell in

    # ---- THE TWIST: "Five months." "One wall." ---------------------------------------------------------------------------------------
    sc.chord(STRINGS, ["A#3", "D4", "F4", "A4"], rv, wall - rv, 52)
    sc.chord(STRINGS2, ["A#1", "F2", "A#2"], rv, wall - rv, 48)
    sc.chord(PIANO, ["A#0", "A#1"], rv, wall - rv, 50)
    sc.note(TIMP, "A#1", rv, 1.0, 64)
    timp_roll(sc, "C2", wall - 0.5, wall - 0.03, 24, 70, step=0.05)
    drum(sc, KICK, wall, 110)
    drum(sc, CRASH, wall, 70, 2.0)
    sc.note(TIMP, "F1", wall, 1.2, 96)
    sc.chord(PIANO, ["F0", "F1", "C2"], wall, lau - wall + 0.4, 64)
    sc.chord(STRINGS, ["F3", "C4", "F4", "A4", "C5"], wall, lau - wall + 0.1, 64)
    sc.chord(BRASS, ["F3", "C4", "A4"], wall + 0.03, lau - wall, 50)
    sc.note(BASS, "F1", wall, lau - wall, 66)
    sc.chord(GLOCK, ["F6", "A6", "C7"], wall + 0.05, 1.2, 44)

    # ---- the whole theme: A then B, landing on F on "made." -------------------------------------------------------------------------
    made, him, me, still, b2 = at("made."), c["him"], c["me"], c["still"], c["best2"]
    qr = (made - lau) / 14.5
    tb = lau + 8 * qr
    lofi(sc, lau, qr, PROG, tb, kick=64, snare=50, hat=30, bass=60, ep=38, pad=40, swing=0.08)
    lofi(sc, tb, qr, PROG_B, made, kick=0, snare=0, hat=0, bass=56, ep=36, pad=38, swing=0.08)
    lofi(sc, tb, qr, PROG_B, still, kick=60, snare=46, hat=28, bass=0, ep=0, swing=0.08)
    lofi(sc, tb, qr, PROG_B, made, kick=0, snare=0, hat=22, rim=30, bass=0, ep=0, swing=0.08,
         drums_from=still)                                                       # thinner for "still Wrong Number"
    line(sc, GTR, lau, TA, qr, 66, legato=0.9)
    line(sc, GTR, tb, TB, qr, 64, legato=0.9, t_end=made + 0.05, last=6.5)
    line(sc, VIBES, lau, TA, qr, 30)
    line(sc, VIBES, tb, TB, qr, 30, last=6.5)
    line(sc, STRINGS, lau + 4 * qr, TA, qr, 36, first=4, octave=-1, legato=1.0)
    line(sc, STRINGS, tb, TB, qr, 40, octave=-1, legato=1.0, last=6.5)
    drum(sc, CRASH, lau, 48, 1.6)
    for t_, ch_ in ((him, C9), (me, AM7)):                                                       # Him. / Me.
        stab(sc, ch_, t_ + 0.02, 60, crash=30)
        sc.note(TIMP, "C2" if t_ == him else "A1", t_ + 0.02, 0.6, 70)
    sparkle(sc, c["heart"], 34)
    gliss(sc, made - 0.35, lo="C4", n=12, step=0.028, vel=40, scale=(0, 2, 4, 7, 9), root="F")
    # "made.": F
    hold(sc, FMA9, made, dur - made, ep=44, bass=58, pad=44)
    sc.chord(STRINGS, ["F4", "A4", "C5", "E5"], made, dur - made, 48)
    sc.chord(PIANO, ["F1", "C2", "A3", "E4", "G4"], made, dur - made, 44)
    sc.note(GTR, "F5", made, 1.6, 60)
    sc.chord(GLOCK, ["C6", "F6", "A6"], made + 0.05, 1.6, 36)
    drum(sc, CRASH, made, 40, 2.0)
    drum(sc, KICK, made, 70)
    pedal(sc, made, dur)

    # ---- END CARD: the text notes one last time ---------------------------------------------------------------------------------------
    ec = c["endcard"]
    line(sc, VIBES, ec + 0.3, TA, 0.42, 36, last=4)
    sc.chord(VIBES, ["F5", "C6"], ec + 0.3 + 4 * 0.42 + 0.2, 1.8, 32)
    sc.ramp(STRINGS, 11, dur - 2.4, dur, 100, 20)
    sc.ramp(STRINGS2, 11, dur - 2.4, dur, 100, 20)
    sc.ramp(EP, 11, dur - 2.0, dur, 100, 30)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (wall {wall:.2f}, theme q {qr:.3f}, made {made:.2f}, "
          f"end card {ec:.2f}, duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
