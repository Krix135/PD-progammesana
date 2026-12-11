"""Compose the score for "The Rival" as MIDI, placed on the edit's cue times
(60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

Two themes, made of the same notes:

  the RIVALRY   a duel riff in D minor (Dm - Bb - C - A), on brass and
                pizzicato over drums: the fight, the scoreboard, the war
  the NOTE      the same opening notes turned to F major, the relative
                major (F - Dm - Bb - C), slow, on the piano: what he really
                meant.  At the end the duel riff comes back in F major too:
                the same fight, side by side.

  hook        a timpani roll from the first frame, two orchestral hits on the
              impact and the VS, low strings driving in eighths, brass
              swelling on "biggest enemy", a cymbal roll into...
  Leo Hart    the rivalry groove: kick, clap, hats, bass, the riff on brass
  first test  the groove thins to a clock; a ding for 98; a brass stab for
              his 99 slamming down; a sneaky pizzicato as he turns; a "ting"
              on his smile; a swell into...
  WAR         hits, timpani, a tom fill, and the montage: the riff in double
              time over the scoreboard; a stop-time for "Lucky."
  library     a night clock, harp and celesta; a pizzicato tiptoe as he sits
              down, a bonk for the books; a suspicious "hmm" for the twenty
              empty tables, a twinkle for "the best light"
  senior year the clock speeds up, the strings climb, the brass on "the
              winner gives the speech", a drum roll into the results: a stab
              for 99, a lower one for 98, then D major: the riff as a
              fanfare.  It falls away to one soft chord for his smile.
  graduation  a short processional in F
  the note    the NOTE theme on the piano with harp and strings, under his
              voice; the flashback on the music box
  the speech  a hush, held under the PA; a suspension on "tomorrow?"
  yes         F major, everything; a harp for the caps in the air
  now         the duel riff in F major, light; it stops dead for the lamp,
              a sad little descent, and a button on "four years"; the end
              card in F

usage: python3 tools/compose_rival.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM, seq  # noqa: E402

EP, DRUM, BASS, HARP, GLOCK, CELLO, BRASS, HIT = 8, 9, 10, 11, 12, 13, 14, 15   # (channel 9 is the GM drum kit)
CP2.PROGRAMS.update({EP: 4, BASS: 33, HARP: 46, GLOCK: 9, CELLO: 42, BRASS: 61, HIT: 55})
KICK, SNARE, CLAP, HAT, OHAT, CRASH, SUS, RIM = 36, 38, 39, 42, 46, 49, 57, 37
TOM_L, TOM_M, TOM_H, SHAKER, TRIANGLE, TAMB = 41, 45, 48, 82, 81, 54

# the duel riff: (note, beat, beats) - one bar per chord
RIFF_MIN = [("D5", 0, .5), ("D5", .5, .5), ("F5", 1, .5), ("D5", 1.5, .5), ("A5", 2, .75), ("G5", 2.75, .25),
            ("F5", 3, .5), ("E5", 3.5, .5),
            ("D5", 4, .5), ("D5", 4.5, .5), ("F5", 5, .5), ("D5", 5.5, .5), ("A#5", 6, .75), ("A5", 6.75, .25),
            ("G5", 7, .5), ("F5", 7.5, .5),
            ("E5", 8, .5), ("E5", 8.5, .5), ("G5", 9, .5), ("E5", 9.5, .5), ("C6", 10, .75), ("A#5", 10.75, .25),
            ("A5", 11, .5), ("G5", 11.5, .5),
            ("A5", 12, .5), ("C#6", 12.5, .5), ("E6", 13, 1), ("C#6", 14, .5), ("A5", 14.5, .5), ("E5", 15, 1)]
CH_MIN = [("D2", ["D3", "F3", "A3", "D4"]), ("A#1", ["A#2", "D3", "F3", "A#3"]), ("C2", ["C3", "E3", "G3", "C4"]),
          ("A1", ["A2", "C#3", "E3", "A3"])]
RIFF_MAJ = [("F5", 0, .5), ("F5", .5, .5), ("A5", 1, .5), ("F5", 1.5, .5), ("C6", 2, .75), ("A#5", 2.75, .25),
            ("A5", 3, .5), ("G5", 3.5, .5),
            ("F5", 4, .5), ("F5", 4.5, .5), ("A#5", 5, .5), ("F5", 5.5, .5), ("D6", 6, .75), ("C6", 6.75, .25),
            ("A#5", 7, .5), ("A5", 7.5, .5),
            ("E5", 8, .5), ("E5", 8.5, .5), ("G5", 9, .5), ("E5", 9.5, .5), ("C6", 10, .75), ("A#5", 10.75, .25),
            ("A5", 11, .5), ("G5", 11.5, .5),
            ("A5", 12, .5), ("C6", 12.5, .5), ("F6", 13, 1), ("C6", 14, .5), ("A5", 14.5, .5), ("F5", 15, 1)]
CH_MAJ = [("F2", ["F3", "A3", "C4", "F4"]), ("A#1", ["A#2", "D3", "F3", "A#3"]), ("C2", ["C3", "E3", "G3", "A#3"]),
          ("F2", ["F3", "A3", "C4", "F4"])]
# the NOTE theme: the riff's first notes, slow, in F major
NOTE_Q = [("A4", 0, 1), ("C5", 1, 1), ("F5", 2, 1.5), ("E5", 3.5, .5), ("D5", 4, 1), ("C5", 5, 1), ("A4", 6, 2),
          ("A#4", 8, 1), ("D5", 9, 1), ("C5", 10, 1.5), ("A#4", 11.5, .5), ("A4", 12, 2), ("G4", 14, 2)]
NOTE_R = [("A4", 0, 1), ("C5", 1, 1), ("F5", 2, 1.5), ("G5", 3.5, .5), ("A5", 4, 1.5), ("G5", 5.5, .5),
          ("F5", 6, 1), ("D5", 7, 1), ("C5", 8, 2), ("A#4", 10, 1), ("G4", 11, 1), ("F4", 12, 4)]
CH_NOTE = [("F2", ["F3", "A3", "C4", "E4"]), ("D2", ["D3", "F3", "A3", "C4"]), ("A#1", ["A#2", "D3", "F3", "C4"]),
           ("C2", ["C3", "E3", "G3", "D4"])]


def sh(name, k):
    """shift a note name by k octaves"""
    return name[:-1] + str(int(name[-1]) + k)


def drum(sc, note, t, vel, dur=0.3):
    sc.note(DRUM, note, t, dur, int(max(1, min(127, vel))))


def line(sc, ch, t0, notes, unit, vel, t_end=1e9, octave=0, first=0, last=99, legato=0.95):
    for n, b, d in notes:
        if b < first or b >= last:
            continue
        t = t0 + (b - first) * unit
        if t >= t_end - 0.04:
            break
        sc.note(ch, sh(n, octave) if octave else n, t, max(0.06, min(d * unit * legato, t_end - t)), vel)


def roll(sc, note, t0, t1, v0, v1, step=0.06):
    t, n = t0, max(1, int((t1 - t0) / step))
    for i in range(n):
        drum(sc, note, t0 + i * step, v0 + (v1 - v0) * i / max(1, n - 1), 0.1)


def timp_roll(sc, name, t0, t1, v0, v1, step=0.07):
    n = max(1, int((t1 - t0) / step))
    for i in range(n):
        sc.note(TIMP, name, t0 + i * step, 0.12, v0 + (v1 - v0) * i / max(1, n - 1))


def hit(sc, t, tones, vel=96, brass=None, timp="D2", crash=46, kick=True, low="D1"):
    """an orchestral hit: the stab, brass, timpani, low piano, cymbal"""
    sc.chord(HIT, tones, t, 0.5, vel)
    sc.chord(BRASS, brass or [sh(x, -1) for x in tones], t, 0.45, vel - 14)
    if timp:
        sc.note(TIMP, timp, t, 0.9, min(127, vel + 14))
    if low:
        sc.chord(PIANO, [low, sh(low, 1)], t, 1.2, vel - 30)
    if crash:
        drum(sc, CRASH, t, crash, 1.5)
    if kick:
        drum(sc, KICK, t, 100)
        drum(sc, TOM_L, t, 80)


def groove(sc, t0, q, chords, t_end, chord_beats=4, riff=None, riff_unit=None, riff_vel=0, riff_oct=0,
           brass_vel=0, kick=70, clap=56, hat=36, shaker=0, bass=60, pno=40, pad=0, first=0):
    """a pop-orchestral groove: q = one quarter; one chord every `chord_beats` quarters"""
    span = chord_beats * q
    k = first
    tb = t0
    while tb < t_end - 0.05:
        b, tones = chords[k % len(chords)]
        e = min(tb + span, t_end)
        # bass: driving eighths, the octave on the off-beats
        t, i = tb, 0
        while t < e - 0.03 and bass:
            nm = b if i % 4 != 3 else sh(b, 1)
            sc.note(BASS, nm, t, q * 0.45, bass - (6 if i % 2 else 0))
            if i % 2 == 0:
                sc.note(PIZZ, sh(b, 1), t, 0.2, bass - 14)
            t += q / 2
            i += 1
        # piano stabs on 1, the and of 2, and 4
        for o in (0, 1.5, 3) if chord_beats >= 4 else (0, 1):
            tk = tb + o * q
            if tk < e - 0.03 and pno:
                sc.chord(PIANO, tones, tk, q * 0.4, pno - (4 if o else 0))
        if pad:
            sc.chord(STRINGS2, tones[1:], tb, e - tb + 0.05, pad)
        if brass_vel and chord_beats >= 4:
            sc.chord(BRASS, [sh(x, 1) for x in tones[1:3]], tb, min(q * 0.9, e - tb), brass_vel)
        tb += span
        k += 1
    # drums, in bars of four quarters
    tb = t0
    while tb < t_end - 0.05:
        for j in range(16):                       # sixteenths
            tk = tb + j * q / 4
            if tk >= t_end - 0.03:
                break
            if kick and j in (0, 6, 8, 11):
                drum(sc, KICK, tk, kick - (8 if j in (6, 11) else 0), 0.2)
            if clap and j in (4, 12):
                drum(sc, CLAP, tk, clap, 0.2)
                drum(sc, SNARE, tk, clap - 16, 0.2)
            if hat and j % 2 == 0:
                drum(sc, OHAT if j == 14 else HAT, tk, hat + (6 if j % 4 == 0 else 0), 0.1)
            if shaker:
                drum(sc, SHAKER, tk, shaker + (6 if j % 2 else 0), 0.08)
        tb += 4 * q
    if riff and riff_vel:
        line(sc, PIZZ, t0, riff, riff_unit or q, riff_vel, t_end=t_end, octave=riff_oct, legato=0.6,
             first=first * chord_beats)
        line(sc, BRASS, t0, riff, riff_unit or q, riff_vel - 8, t_end=t_end, octave=riff_oct - 1, legato=0.85,
             first=first * chord_beats)


def tick(sc, t0, t1, step=0.5, vel=32, hi="A5", lo="E5", ch=PIZZ):
    t, i = t0, 0
    while t < t1 - 0.04:
        sc.note(ch, hi if i % 2 == 0 else lo, t, 0.1, vel + (4 if i % 2 == 0 else 0))
        t += step
        i += 1


def gliss(sc, t0, lo="F3", n=16, step=0.045, vel=50, scale=(0, 2, 4, 5, 7, 9, 11), root="F", ch=HARP):
    base = CP2.nn(lo)
    r = CP2.N[root]
    notes, p = [], base
    while len(notes) < n:
        if (p - r) % 12 in scale:
            notes.append(p)
        p += 1
    for i, m in enumerate(notes):
        sc.note(ch, m, t0 + i * step, 2.0, vel + i)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: "He was my biggest enemy... for four years." ------------------------------------------
    im, vs, le = c["impact"], c["vs"], c["leo"]
    timp_roll(sc, "D2", 0.0, im - 0.02, 70, 104, step=0.045)          # sound from the very first frame
    roll(sc, SNARE, 0.0, im - 0.02, 50, 90, step=0.045)
    sc.chord(BRASS, ["D3", "A3"], 0.0, im, 50)
    sc.ramp(BRASS, 11, 0.0, im, 70, 120)
    hit(sc, im, ["D4", "F4", "A4", "D5"], vel=104, low="D1")
    sc.cc(BRASS, 11, 100, im + 0.3)
    hit(sc, vs, ["F4", "A4", "D5", "F5"], vel=100, timp="A1", low="A0")
    # low strings driving in eighths, the timpani on the beat, toms
    e8 = (le - vs) / 16.0
    for i in range(16):
        t = vs + 0.2 + i * e8
        if t >= le - 0.08:
            break
        b = "D2" if i < 9 else ("A#1" if i < 12 else "A1")
        sc.note(CELLO, sh(b, 1), t, e8 * 0.8, 70 + (8 if i % 2 == 0 else 0))
        sc.note(BASS, b, t, e8 * 0.8, 62)
        if i % 4 == 0:
            sc.note(TIMP, "D2" if i < 9 else "A1", t, 0.4, 84)
            drum(sc, KICK, t, 82)
        if i % 4 == 2:
            drum(sc, TOM_M, t, 60)
        drum(sc, HAT, t, 30 + (6 if i % 2 == 0 else 0), 0.08)
    sc.chord(TREM, ["D5", "F5", "A5"], vs + 0.1, le - vs - 0.1, 40)
    sc.ramp(TREM, 11, vs + 0.1, le, 60, 112)
    bg = at("biggest")
    sc.chord(BRASS, ["D3", "F3", "A3", "D4"], bg, 0.95, 58)                # "biggest enemy"
    sc.ramp(BRASS, 11, bg, bg + 0.9, 70, 118)
    fy = at("for four years")
    sc.cc(BRASS, 11, 90, fy - 0.02)
    sc.chord(BRASS, ["A#2", "D3", "F3", "A#3"], fy, 0.5, 60)
    sc.chord(BRASS, ["A2", "C#3", "E3", "A3"], fy + 0.5, le - fy - 0.5, 64)
    sc.ramp(BRASS, 11, fy + 0.5, le, 90, 124)
    roll(sc, SUS, fy + 0.3, le, 20, 70, step=0.06)
    for k, tm in enumerate((TOM_H, TOM_H, TOM_M, TOM_M, TOM_L, TOM_L)):
        drum(sc, tm, le - 0.42 + k * 0.07, 70 + 5 * k)
    sc.cc(BRASS, 11, 100, le - 0.01)

    # ---- LEO HART: the rivalry groove -------------------------------------------------------------------
    t1 = c["test1"]
    q = (t1 - le) / 8.0                                                    # two bars
    drum(sc, CRASH, le, 56, 2.0)
    sc.note(TIMP, "D2", le, 0.8, 90)
    groove(sc, le, q, CH_MIN, t1, riff=RIFF_MIN, riff_vel=56, brass_vel=0, kick=74, clap=58, hat=38, bass=62,
           pno=40, pad=28)
    sc.note(GLOCK, "A6", at("Number one") + 0.05, 0.6, 50)                # #1
    sc.note(GLOCK, "A5", at("number two") + 0.05, 0.6, 44)                # #2
    sc.note(GLOCK, "D6", at("depending") + 0.2, 0.5, 34)

    # ---- FIRST TEST: the groove thins to a clock --------------------------------------------------------
    s2 = c["slam2"]
    groove(sc, t1, q, CH_MIN, s2, first=2, kick=50, clap=0, hat=30, bass=50, pno=0, pad=26)
    tick(sc, t1, s2 - 0.1, step=q, vel=30)
    n98 = at("ninety-eight")
    sc.chord(GLOCK, ["E6", "A6"], n98 + 0.1, 0.8, 46)                     # 98... a ding
    sc.chord(CELESTA, ["C#6", "E6", "A6"], n98 + 0.45, 0.7, 30)           # the red A
    # his 99 slams down
    hit(sc, s2 + 0.08, ["A#2", "D3", "F3", "A#3"], vel=82, timp="A#1", low="A#0")
    tu = c["turned"]
    sc.chord(TREM, ["A#3", "D4", "E4"], s2 + 0.1, tu - s2, 40)
    sc.ramp(TREM, 11, s2 + 0.1, tu, 100, 60)
    sc.note(BRASS, "A#2", at("ninety-nine") + 0.05, 0.7, 54)
    sc.note(BRASS, "A2", at("ninety-nine") + 0.75, 0.6, 50)               # wah-wah... (his grin)

    # ---- HE TURNED AROUND... AND SMILED: a sneaky pizzicato, a "ting" --------------------------------------
    gl, wa = c["glint"], c["war"]
    tip = [("D3", 0, 1), ("F3", 1, 1), ("A3", 2, 1), ("G#3", 3, 1), ("A3", 4, 1), ("C4", 5, 1),
           ("D4", 6, 1), ("A3", 7, 1)]
    line(sc, PIZZ, tu + 0.05, tip, (gl - tu) / 8.0, 48, legato=0.4)
    sc.chord(STRINGS2, ["D3", "A3"], tu, gl - tu, 26)
    sc.chord(GLOCK, ["A6", "E7"], gl, 1.0, 60)
    drum(sc, TRIANGLE, gl, 54, 1.2)
    # the swell into WAR
    sc.chord(STRINGS, ["D3", "A3", "D4", "F4"], gl, wa - gl, 50)
    sc.ramp(STRINGS, 11, gl, wa, 40, 120)
    timp_roll(sc, "A1", gl + 0.2, wa - 0.02, 50, 100)
    roll(sc, SUS, gl + 0.1, wa, 16, 74)

    # ---- THAT MEANT WAR -----------------------------------------------------------------------------------
    sn, ts = c["snap"], c["tests"]
    hit(sc, wa, ["D3", "F3", "A3", "D4"], vel=96, low="D1")
    sc.cc(STRINGS, 11, 0, wa + 0.05)
    sc.chord(BRASS, ["D2", "A2", "D3", "F3", "A3"], wa + 0.05, ts - wa - 0.05, 62)
    sc.ramp(BRASS, 11, wa + 0.05, ts, 110, 70)
    sc.chord(TREM, ["D4", "F4", "A4"], wa, ts - wa, 50)
    sc.cc(TREM, 11, 104, wa)
    drum(sc, CRASH, sn, 50, 1.2)
    sc.note(TIMP, "D2", sn, 0.4, 96)
    toms = [TOM_H, TOM_H, TOM_M, TOM_M, TOM_L, TOM_L, TOM_L, TOM_L]
    for k, tm in enumerate(toms):
        drum(sc, tm, ts - 0.48 + k * 0.06, 66 + 5 * k)

    # ---- EVERY TEST. EVERY QUIZ. EVERY SCIENCE FAIR: the riff in double time -----------------------------
    s1 = c["slap1"]
    qm = (s1 - ts) / 8.0                                                    # two bars; a chord every half bar
    drum(sc, CRASH, ts, 60, 2.0)
    sc.note(TIMP, "D2", ts, 0.6, 96)
    sc.cc(TREM, 11, 0, ts)
    groove(sc, ts, qm, CH_MIN, s1, chord_beats=2, riff=RIFF_MIN, riff_unit=qm / 2, riff_vel=60, kick=80,
           clap=64, hat=40, shaker=22, bass=66, pno=42, pad=34)
    sc.chord(BRASS, ["D3", "F3", "A3"], at("Every quiz") + 0.02, 0.25, 58)
    sc.chord(BRASS, ["E3", "G3", "C4"], at("Every science") + 0.02, 0.25, 60)
    sc.cc(STRINGS, 11, 96, ts)
    sc.chord(STRINGS, ["D4", "F4", "A4"], ts, s1 - ts, 34)
    sc.ramp(STRINGS, 11, ts, s1, 80, 116)

    # "Lucky." - a stop-time
    l2 = c["lucky2"]
    sc.note(TIMP, "A1", s1, 0.5, 74)
    sc.note(PIZZ, "A2", s1, 0.3, 56)
    drum(sc, RIM, s1, 64)
    sc.cc(STRINGS, 11, 0, s1 + 0.02)
    lk = at("Lucky")
    seq(sc, CELESTA, lk + 0.45, [("A5", 0, 1), ("F5", 1, 1.5)], unit=0.17, vel=44)   # nyah-nyah
    sc.note(PIZZ, "D3", lk + 0.45, 0.2, 54)
    # "When he won, I got one back." - the groove again, then his slap
    s2b = c["slap2"]
    groove(sc, l2, qm, CH_MIN, s2b, chord_beats=2, first=2, riff=RIFF_MIN, riff_unit=qm / 2, riff_vel=56,
           kick=76, clap=60, hat=38, shaker=20, bass=62, pno=40, pad=30)
    sc.note(TIMP, "A#1", s2b, 0.5, 74)
    drum(sc, KICK, s2b, 80)
    drum(sc, RIM, s2b, 64)
    sc.note(PIZZ, "A2", s2b + 0.3, 0.3, 50)

    # ---- THE LIBRARY: a night clock ------------------------------------------------------------------------
    lb, sat, th, em, lt, sr = c["lib"], c["sat"], c["thud"], c["empty"], c["light"], c["senior"]
    tick(sc, lb, sat, step=0.5, vel=26, hi="D6", lo="A5")
    sc.chord(STRINGS2, ["D3", "A3", "F4"], lb, sat - lb, 38)
    sc.note(BASS, "D2", lb, sat - lb, 40)
    for i, (b, tones) in enumerate([("D2", ["D3", "F3", "A3", "E4"]), ("A#1", ["A#2", "D3", "F3", "C4"])]):
        tb = lb + i * (sat - lb) / 2
        arp(sc, HARP, tones, tb, tb + (sat - lb) / 2, 0.25, 32, ring=4)
    line(sc, CELESTA, lb + 0.25, RIFF_MIN, 0.38, 34, t_end=at("closed"), last=8, legato=0.8)
    sc.chord(PIANO, ["D1", "A1", "F2"], at("closed") + 0.05, sat - at("closed"), 34)
    pedal(sc, lb, sat)
    # "And every night, he sat at my table." - a tiptoe, then the books land
    walk = [("D3", 0, 1), ("E3", 1, 1), ("F3", 2, 1), ("G3", 3, 1), ("A3", 4, 1), ("A#3", 5, 1), ("C#4", 6, 1),
            ("D4", 7, 1)]
    line(sc, PIZZ, sat + 0.05, walk, (th - sat - 0.1) / 8.0, 50, legato=0.4)
    sc.note(BASS, "A1", sat, th - sat, 40)
    sc.note(TIMP, "D2", th, 0.6, 100)
    sc.chord(PIANO, ["D1", "D2"], th, 0.8, 60)
    sc.note(PIZZ, "D2", th, 0.3, 66)
    sc.chord(STRINGS2, ["F3", "A3", "D4"], th + 0.1, em - th - 0.1, 26)
    # "There were twenty empty tables." - hmm...
    sc.note(CELLO, "D3", em + 0.1, at("empty tables") - em + 0.1, 54)
    sc.note(CELLO, "C#3", at("empty tables") + 0.2, lt - at("empty tables") - 0.2, 54)
    sc.chord(TREM, ["E4", "A#4"], em, lt - em, 30)
    sc.cc(TREM, 11, 80, em)
    for k, n_ in enumerate(["A5", "A5", "A5"]):
        sc.note(CELESTA, n_, at("twenty") + 0.05 + k * 0.18, 0.12, 28 + 4 * k)
    # "This one has the best light." - smug, and a twinkle (the lamp is broken)
    sc.cc(TREM, 11, 0, lt)
    sc.chord(EP, ["D3", "F3", "A3", "C4"], lt + 0.05, sr - lt, 34)
    sc.note(BASS, "D2", lt, sr - lt, 40)
    line(sc, PIZZ, lt + 0.1, [("A4", 0, 1), ("F4", 1, 1), ("D4", 2, 1)], 0.24, 38, legato=0.4)
    li = at("best light") + 0.3
    sc.chord(GLOCK, ["A#5", "D6", "F#6"], li, 1.0, 50)                     # augmented: something's off
    gliss(sc, li, "F5", n=8, step=0.04, vel=30, scale=(0, 2, 4, 6, 8, 10), root="F")

    # ---- SENIOR YEAR. THE FINAL EXAM: the clock speeds up ------------------------------------------------
    ex, sk, rs = c["exam"], c["stakes"], c["results"]
    hit(sc, sr, ["D4", "A4", "D5"], vel=80, timp="D2", crash=40, kick=True, low="D1")
    tick(sc, sr + 0.4, sk, step=0.5, vel=34, hi="A5", lo="E5")
    tick(sc, sk, rs, step=0.25, vel=38, hi="A5", lo="E5")
    sc.chord(STRINGS, ["D2", "A2", "D3"], sr, rs - sr, 40)
    sc.ramp(STRINGS, 11, sr, rs, 60, 118)
    t, i = ex, 0
    while t < rs - 0.05:                                                     # cellos climbing in eighths
        n_ = ["D3", "D3", "D#3", "D#3", "E3", "E3", "F3", "F3", "F#3", "F#3", "G3", "G3", "G#3", "G#3",
              "A3", "A3"][min(15, int((t - ex) / (rs - ex) * 16))]
        sc.note(CELLO, n_, t, 0.14, 56 + i % 2 * 8)
        t += 0.25
        i += 1
    for k in range(int((rs - ex) / 0.5)):
        drum(sc, KICK, ex + k * 0.5, 50 + 2 * k)
    wn = at("The winner")
    sc.chord(BRASS, ["A#2", "D3", "F3", "A#3"], wn, 0.75, 50)
    sc.chord(BRASS, ["C3", "E3", "G3", "C4"], wn + 0.75, 0.75, 54)
    sc.chord(BRASS, ["A2", "C#3", "E3", "A3"], wn + 1.5, rs - wn - 1.5, 58)
    sc.ramp(BRASS, 11, wn + 1.5, rs, 84, 114)
    roll(sc, SNARE, rs - 1.0, c["r1"], 30, 96, step=0.05)                  # the drum roll
    timp_roll(sc, "A1", rs - 0.6, c["r1"] - 0.02, 60, 106)

    # ---- NINETY-NINE... TO NINETY-EIGHT -----------------------------------------------------------------------
    r1, r2, bt, so, gr = c["r1"], c["r2"], c["beat"], c["soft"], c["grad"]
    sc.cc(STRINGS, 11, 0, r1 - 0.01)
    sc.cc(BRASS, 11, 100, r1 - 0.01)
    hit(sc, r1, ["A3", "C#4", "E4", "A4"], vel=100, timp="A1", low="A0")
    sc.chord(TREM, ["A3", "E4", "A4"], r1 + 0.1, bt - r1 - 0.1, 40)
    sc.cc(TREM, 11, 70, r1)
    sc.ramp(TREM, 11, r1 + 0.2, r2, 70, 100)
    roll(sc, SUS, r2 - 0.7, r2, 14, 50)
    hit(sc, r2, ["A#3", "D4", "F4", "A#4"], vel=90, timp="A#1", low="A#0", crash=30)
    sc.ramp(TREM, 11, r2, bt, 100, 120)
    roll(sc, SNARE, r2 + 0.3, bt, 30, 90, step=0.05)
    # "I beat him" - D major: the riff as a fanfare
    sc.cc(TREM, 11, 0, bt)
    hit(sc, bt, ["D3", "F#3", "A3", "D4"], vel=100, timp="D2", low="D1", crash=64)
    drum(sc, SUS, bt, 50, 2.0)
    fan = [("D5", 0, .5), ("D5", .5, .5), ("F#5", 1, .5), ("A5", 1.5, .5), ("D6", 2, 1.5), ("A5", 3.5, .5),
           ("B5", 4, 1), ("A5", 5, 1)]
    line(sc, BRASS, bt + 0.1, fan, (so - bt - 0.1) / 6.0, 58, octave=-1, legato=0.9)
    line(sc, STRINGS2, bt + 0.1, fan, (so - bt - 0.1) / 6.0, 44, legato=0.95)
    sc.chord(STRINGS, ["D3", "A3", "D4", "F#4"], bt, so - bt, 56)
    sc.cc(STRINGS, 11, 110, bt)
    sc.chord(GLOCK, ["D6", "F#6", "A6"], bt + 0.05, 1.2, 50)
    groove(sc, bt, (so - bt) / 4.0, [("D2", ["D3", "F#3", "A3", "D4"])], so, kick=80, clap=62, hat=40, bass=64,
           pno=44)
    # his soft smile - one tender chord
    sc.cc(STRINGS, 11, 0, so)
    sc.chord(PIANO, ["F2", "C3", "A3", "E4"], so + 0.02, gr - so + 0.1, 40)
    sc.chord(STRINGS2, ["A3", "C4", "E4"], so, gr - so, 30)
    sc.note(CELESTA, "E6", so + 0.1, 0.5, 34)
    sc.note(CELESTA, "C6", so + 0.25, 0.5, 30)
    pedal(sc, so, gr)

    # ---- GRADUATION DAY: a short processional in F ----------------------------------------------------------
    ps = c["passed"]
    qg = (ps - gr) / 6.0
    sc.cc(STRINGS, 11, 104, gr)
    pomp = [("C4", 0, .5), ("F4", .5, .5), ("A4", 1, .5), ("C5", 1.5, 1.5), ("A#4", 3, .5), ("A4", 3.5, .5),
            ("G4", 4, .5), ("A4", 4.5, 1.5)]
    line(sc, BRASS, gr, pomp, qg, 70, legato=0.92)
    line(sc, STRINGS2, gr, pomp, qg, 48, octave=1, legato=0.95)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4"], gr, 3 * qg, 46)
    sc.chord(STRINGS, ["C3", "G3", "E4"], gr + 3 * qg, ps - gr - 3 * qg, 46)
    sc.ramp(STRINGS, 11, gr + 4 * qg, ps, 104, 50)
    for k in range(6):
        sc.note(TIMP, "F2" if k % 2 == 0 else "C2", gr + k * qg, 0.4, 80 - 4 * k)
        drum(sc, SNARE, gr + k * qg, 46, 0.1)
        drum(sc, SNARE, gr + k * qg + qg * 0.66, 30, 0.1)
    drum(sc, CRASH, gr, 50, 2.0)
    sc.chord(PIANO, ["F1", "F2", "C3", "A3"], gr, 3 * qg, 46)
    sc.chord(PIANO, ["C2", "G2", "E3"], gr + 3 * qg, ps - gr - 3 * qg, 42)
    sc.chord(GLOCK, ["F6", "A6", "C7"], gr + 1.5 * qg, 1.2, 40)
    pedal(sc, gr, ps, 3 * qg)

    # ---- HE PASSED ME A NOTE. "I thought it said lucky." ------------------------------------------------------
    nt = c["note"]
    sc.cc(STRINGS, 11, 0, ps)
    sc.chord(STRINGS2, ["C4", "F4", "A4"], ps, nt - ps - 0.2, 24)
    arp(sc, HARP, ["F3", "C4", "E4", "A4"], ps + 0.05, c["thought"], 0.3, 26, ring=4)
    sc.note(BASS, "F2", ps, nt - ps - 0.2, 36)
    lk2 = at("lucky", 1)
    seq(sc, CELESTA, lk2 + 0.35, [("A5", 0, 1), ("F5", 1, 1.5)], unit=0.17, vel=30)   # the old "Lucky"
    sc.note(PIZZ, "D3", lk2 + 0.35, 0.2, 36)

    # ---- HIS NOTE: the NOTE theme on the piano ---------------------------------------------------------------
    fo = c["four"]
    qn = (fo - nt) / 8.0
    line(sc, PIANO, nt, NOTE_Q, qn, 58, last=8, legato=1.0)
    for i in range(2):
        b, tones = CH_NOTE[i]
        tb = nt + i * 4 * qn
        sc.note(PIANO, sh(b, 0), tb, 4 * qn, 42)
        arp(sc, HARP, tones, tb, tb + 4 * qn, qn / 2, 30, ring=4)
        sc.chord(STRINGS2, tones[1:3], tb, 4 * qn + 0.05, 36)
        sc.note(CELLO, sh(b, 1), tb, 4 * qn, 40)
    sc.ramp(STRINGS2, 11, nt, fo, 90, 108)
    sc.chord(CELESTA, ["A5", "C6", "F6"], end("every night", 2) + 0.15, 1.0, 26)
    pedal(sc, nt, fo, 4 * qn)

    # ---- FOUR YEARS... the flashback on the music box -------------------------------------------------------
    ch_ = c["changed"]
    qf = (ch_ - fo) / 8.0
    line(sc, BOX, fo, NOTE_Q, qf, 54, first=8, last=16, octave=1)
    line(sc, CELESTA, fo, NOTE_Q, qf, 22, first=8, last=16, octave=1)
    for i in range(2):
        b, tones = CH_NOTE[2 + i]
        tb = fo + i * 4 * qf
        sc.note(PIANO, b, tb, 4 * qf, 40)
        sc.chord(PIANO, tones[1:], tb + qf, 3 * qf, 32)
        arp(sc, HARP, tones, tb, tb + 4 * qf, qf / 2, 28, ring=4)
        sc.chord(STRINGS2, tones[1:3], tb, 4 * qf + 0.05, 36)
    pedal(sc, fo, ch_, 4 * qf)
    # "So I changed my speech." - rising
    sp = c["speech"]
    sc.chord(STRINGS, ["F3", "C4", "F4", "A4"], ch_, sp - ch_ + 0.2, 40)
    sc.ramp(STRINGS, 11, ch_, sp, 50, 92)
    gliss(sc, ch_ + 0.6, "F3", n=16, step=0.06, vel=26)
    timp_roll(sc, "C2", sp - 0.8, sp - 0.05, 30, 70)

    # ---- THE SPEECH: a hush, held under the PA ------------------------------------------------------------------
    tm, ye = c["tomorrow"], c["yes"]
    sc.ramp(STRINGS, 11, sp, sp + 0.6, 110, 60)
    sc.chord(STRINGS2, ["F3", "A3", "C4", "F4"], sp, tm - sp, 28)
    sc.chord(EP, ["F3", "A3", "C4", "E4"], sp + 0.05, 1.6, 30)
    sc.note(BASS, "F2", sp, tm - sp, 36)
    sc.note(PIZZ, "D4", at("My rival") + 0.1, 0.2, 40)                      # (a wink: the duel riff's first note)
    sc.note(PIZZ, "D4", at("My rival") + 0.25, 0.2, 36)
    # "Same table tomorrow?" - suspended
    sc.cc(STRINGS, 11, 0, tm)
    sc.chord(STRINGS2, ["A#3", "C4", "F4"], tm, ye - tm, 34)
    sc.chord(TREM, ["C5", "F5", "G5"], at("tomorrow") + 0.2, ye - at("tomorrow") - 0.2, 30)
    sc.cc(TREM, 11, 60, tm)
    sc.ramp(TREM, 11, at("tomorrow") + 0.2, ye, 60, 110)
    roll(sc, SUS, ye - 0.9, ye, 10, 66)

    # ---- HE SAID YES: F major, everything ------------------------------------------------------------------
    to, nw = c["toss"], c["now"]
    sc.cc(TREM, 11, 0, ye)
    sc.cc(STRINGS, 11, 112, ye - 0.01)
    hit(sc, ye, ["F3", "A3", "C4", "F4"], vel=100, timp="F2", low="F1", crash=56)
    sc.chord(STRINGS, ["F2", "C3", "F3", "A3", "C4"], ye, nw - ye + 0.1, 44)
    sc.chord(PIANO, ["F1", "F2", "C3", "F3", "A3", "C4"], ye, nw - ye, 42)
    sc.note(BASS, "F1", ye, nw - ye, 50)
    ey = end("yes") + 0.02
    line(sc, BRASS, ey, [("C4", 0, 1), ("F4", 1, 2)], 0.13, 70)              # ta-daa, after the word
    gliss(sc, ey, "F4", n=12, step=0.03, vel=46)                             # the caps in the air
    sc.chord(GLOCK, ["F6", "A6", "C7"], ey + 0.05, 1.2, 48)
    drum(sc, SUS, ey, 34, 1.5)
    pedal(sc, ye, nw)

    # ---- NOW: the duel riff in F major, side by side ------------------------------------------------------------
    sw, la, fl, last, ec = c["swears"], c["lamp"], c["flicker"], c["last"], c["endcard"]
    qw = (la - nw) / 8.0
    sc.cc(STRINGS, 11, 0, nw)
    drum(sc, CRASH, nw, 40, 1.5)
    groove(sc, nw, qw, CH_MAJ, la, chord_beats=2, riff=RIFF_MAJ, riff_unit=qw / 2, riff_vel=48, kick=60,
           clap=46, hat=32, shaker=20, bass=54, pno=38, pad=30)
    sc.chord(GLOCK, ["C6", "F6"], at("side by side") + 0.05, 0.8, 36)
    # "That lamp was broken..." - it stops dead; a sad little descent
    sad = [("A4", 0, 1), ("G#4", 1, 1), ("G4", 2, 1), ("F#4", 3, 2.5)]
    line(sc, BRASS, la + 0.15, sad, 0.26, 46, legato=0.9)
    line(sc, CELESTA, la + 0.15, sad, 0.26, 24, octave=1)
    sc.chord(STRINGS2, ["D3", "F3", "A3"], la, last - la, 22)
    fyr = at("four years", 2)
    sc.note(PIZZ, "C4", fyr + 0.05, 0.2, 44)
    sc.note(PIZZ, "C4", fyr + 0.3, 0.2, 46)
    # the button
    sc.note(PIZZ, "C4", last, 0.15, 60)
    sc.note(PIZZ, "F3", last + 0.17, 0.25, 66)
    drum(sc, CRASH, last + 0.17, 50, 1.5)
    drum(sc, KICK, last + 0.17, 80)
    sc.note(TIMP, "F2", last + 0.17, 0.6, 80)

    # ---- THE END CARD: F, the riff's last bar, held ---------------------------------------------------------------
    qe = 0.3
    sc.cc(STRINGS, 11, 100, ec)
    sc.cc(BRASS, 11, 100, ec)
    line(sc, BRASS, ec + 0.05, RIFF_MAJ, qe, 62, first=12, last=16, octave=-1)
    line(sc, STRINGS2, ec + 0.05, RIFF_MAJ, qe, 46, first=12, last=16)
    line(sc, GLOCK, ec + 0.05, RIFF_MAJ, qe, 34, first=12, last=16)
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "C4", "F4"], ec + 0.05, dur - ec, 50)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4"], ec, dur - ec, 48)
    sc.chord(BRASS, ["F2", "C3", "F3", "A3"], ec + 4 * qe, dur - ec - 4 * qe, 54)
    sc.note(BASS, "F1", ec, dur - ec, 48)
    sc.note(TIMP, "F2", ec + 4 * qe, 1.6, 76)
    drum(sc, CRASH, ec + 4 * qe, 50, 2.5)
    sc.chord(GLOCK, ["F6", "A6", "C7"], ec + 4 * qe + 0.6, 2.0, 30)
    sc.ramp(STRINGS, 11, dur - 2.2, dur, 100, 20)
    sc.ramp(BRASS, 11, dur - 2.4, dur, 100, 10)
    pedal(sc, ec, dur)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (yes {ye:.2f}, end card {ec:.2f}, duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
