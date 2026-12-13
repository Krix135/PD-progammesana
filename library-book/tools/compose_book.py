"""Compose the score for "Grandpa's Library Book" as MIDI, placed on the edit's
cue times (60 BPM in the file, so one beat = one second, straight from the cues
in toon_edit.py).

One theme, THE NOTES: a waltz in F major in two halves, a question and an
answer, like two people writing back and forth.

  the QUESTION  (his)  A Bb C | F . E | D C Bb | C . .   - it stops on C, open
  the ANSWER    (hers) A Bb C | A . G | F E G  | F . .   - it comes home to F

  hook       piano and celesta from the first frame, the question on the
             celesta; tremolo strings swell into "fifty years ago" and a soft
             hit in D minor as 1976 thumps down
  library    a curious pizzicato tiptoe; a glitter when she blows the dust
             off; a low thump for her own stamp
  page 23    a harp for the page, a held chord; tremolo for "in pencil"
  his note   the question on the clarinet, under his voice
  her reply  the answer on the flute; two pizzicato notes for "Rude. But fair."
  the book   the waltz: clarinet and flute trading the halves, harp and pizz
             under them; a harp curl for his flower, a twinkle for her star
  last page  it slows; strings swell into "Reader, I married him"; then his
             "Saturday..." as the question alone on the piano, left on C
  no answer  the chord just hangs, and stops
  grandma    a quiet piano pulse; the music thins to one note as she goes
             quiet; a cello as she cries
  reveal     a bloom on "your grandpa's handwriting"; the stars twinkle;
             "were hers" on the glockenspiel
  fifty      the question on strings for "they fell in love in this book";
             then the answer on the piano, landing on F exactly on "went."
  gone       D minor, the cello alone
  last time  a soft thump for the stamp; it rises into "finally wrote back"
  yes        the answer, full and warm: strings, piano, horn
  put back   the question again on the music box, for the next reader
  end card   the answer's last bar: F major, held

usage: python3 tools/compose_book.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "rival", "tools"))
import compose_part2 as CP2  # noqa: E402
import compose_rival as CR  # noqa: E402,F401
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM  # noqa: E402
from compose_rival import (BASS, CELLO, CRASH, GLOCK, HARP, KICK, SUS, TRIANGLE, BRASS,  # noqa: E402
                           drum, gliss, line, roll, sh, timp_roll)

CLAR, FLUTE = 8, 15
CP2.PROGRAMS.update({CLAR: 71, FLUTE: 73, BRASS: 60})     # clarinet (his), flute (hers), a french horn

# THE NOTES: (note, beat, beats) in 3/4
Q = [("A4", 0, 1.5), ("A#4", 1.5, .5), ("C5", 2, 1), ("F5", 3, 2), ("E5", 5, 1),
     ("D5", 6, 1), ("C5", 7, 1), ("A#4", 8, 1), ("C5", 9, 3)]
A = [("A4", 0, 1.5), ("A#4", 1.5, .5), ("C5", 2, 1), ("A5", 3, 2), ("G5", 5, 1),
     ("F5", 6, 1), ("E5", 7, 1), ("G5", 8, 1), ("F5", 9, 3)]
QA = Q + [(n, b + 12, d) for n, b, d in A]
CH_Q = [("F2", ["F3", "A3", "C4"]), ("A#1", ["A#2", "D3", "F3"]), ("G1", ["G2", "A#2", "D3"]),
        ("C2", ["C3", "E3", "G3", "A#3"])]
CH_A = [("F2", ["F3", "A3", "C4"]), ("D2", ["D3", "F3", "A3"]), ("C2", ["C3", "E3", "G3", "A#3"]),
        ("F2", ["F3", "A3", "C4"])]
CH_QA = CH_Q + CH_A


def chords_over(sc, ch, chords, t0, t1, span, vel, bass_ch=None, bass_vel=0):
    t, k = t0, 0
    while t < t1 - 0.05:
        b, tones = chords[k % len(chords)]
        e = min(t + span, t1)
        sc.chord(ch, tones, t, e - t + 0.05, vel)
        if bass_ch is not None:
            sc.note(bass_ch, b, t, e - t, bass_vel)
        t += span
        k += 1


def waltz(sc, t0, unit, chords, t_end, vel=36, bass_vel=44, ch=PIANO, harp=0, pizz=0):
    """oom-pah-pah: the bass on one, the chord on two and three; one chord a bar"""
    t, k = t0, 0
    while t < t_end - 0.05:
        b, tones = chords[k % len(chords)]
        sc.note(ch, b, t, unit * 0.9, bass_vel)
        if pizz:
            sc.note(PIZZ, b, t, 0.2, pizz)
        for o in (1, 2):
            tk = t + o * unit
            if tk < t_end - 0.03:
                sc.chord(ch, tones, tk, unit * 0.7, vel - (3 if o == 2 else 0))
                if harp:
                    sc.note(HARP, tones[(o + k) % len(tones)], tk, 0.8, harp)
        t += 3 * unit
        k += 1


def shimmer(sc, t, vel=40):
    gliss(sc, t, lo="F5", n=10, step=0.035, vel=vel, scale=(0, 2, 4, 7, 9), root="F", ch=GLOCK)
    gliss(sc, t + 0.02, lo="F4", n=10, step=0.04, vel=vel - 6, scale=(0, 2, 4, 7, 9), root="F", ch=CELESTA)
    drum(sc, SUS, t, vel - 12, 1.5)


def bloom(sc, t, tones, vel=60, low="F1", timp="F2", dur=2.4, crash=0):
    """a soft swell: strings, a low piano, a timpani touch - no stab"""
    sc.chord(STRINGS, tones, t, dur, vel)
    sc.chord(BRASS, [sh(x, -1) for x in tones[:3]], t + 0.05, dur * 0.8, vel - 24)
    if low:
        sc.chord(PIANO, [low, sh(low, 1)], t, dur, vel - 16)
    if timp:
        sc.note(TIMP, timp, t, 1.2, vel + 4)
    if crash:
        drum(sc, SUS, t, crash, 2.0)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, FLUTE, CLAR):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: "Someone left love notes in a library book... fifty years ago." ----------------------------------
    th, fd = c["hook_thump"], c["found"]
    arp(sc, PIANO, ["F3", "C4", "G4", "A4", "C5", "G4"], 0.0, th - 0.05, 0.19, 34)     # from the first frame
    pedal(sc, 0.0, th - 0.05)
    line(sc, CELESTA, 0.05, Q, 0.2, 44, t_end=c["hook_b"] + 0.1, last=9)               # his note writing...
    line(sc, BOX, c["hook_b"], A, 0.2, 38, t_end=c["hook_pull"] + 0.3, last=9)          # ...her reply
    sc.chord(TREM, ["F4", "A4", "C5"], 0.0, th, 30)
    sc.ramp(TREM, 11, 0.0, th, 60, 120)
    sc.note(CELLO, "F2", 0.0, c["hook_card"] - 0.05, 36)
    sc.chord(STRINGS2, ["D3", "A3", "D4"], c["hook_card"] - 0.25, th - c["hook_card"] + 0.25, 40)
    roll(sc, SUS, c["hook_pull"], th - 0.02, 18, 66, step=0.05)
    timp_roll(sc, "D2", c["hook_card"] - 0.2, th - 0.03, 40, 80, step=0.06)
    bloom(sc, th, ["D4", "F4", "A4", "D5"], vel=78, low="D1", timp="D2", dur=fd - th + 0.15, crash=48)   # 1976
    drum(sc, KICK, th, 80)
    sc.chord(STRINGS2, ["D3", "A3", "F4"], th, fd - th, 42)
    sc.cc(TREM, 11, 100, th + 0.2)
    sc.ramp(STRINGS, 11, fd - 0.45, fd + 0.1, 100, 40)
    sc.ramp(STRINGS2, 11, fd - 0.45, fd + 0.1, 100, 40)

    # ---- THE LIBRARY: a curious tiptoe; dust; the stamps ----------------------------------------------------------
    pg = c["page"]
    sc.cc(STRINGS, 11, 100, fd + 0.7)
    sc.cc(STRINGS2, 11, 100, fd + 0.15)
    tip = ["C5", "A4", "A#4", "D5", "C5", "F5", "E5", "C5"]
    t, i = fd + 0.1, 0
    while t < pg - 0.15:
        sc.note(PIZZ, tip[i % len(tip)], t, 0.12, 40 + (5 if i % 2 == 0 else 0))
        if i % 2 == 0:
            sc.note(PIZZ, "F2" if (i // 4) % 2 == 0 else "C2", t, 0.2, 40)
        t += 0.3
        i += 1
    chords_over(sc, STRINGS2, [("F2", ["F3", "A3", "C4"]), ("A#1", ["F3", "A#3", "D4"]),
                               ("F2", ["F3", "A3", "C4"]), ("C2", ["E3", "G3", "C4"])],
                fd, pg, 1.2, 24, bass_ch=CELLO, bass_vel=30)
    sc.note(HARP, "C5", c["reach"], 1.0, 34)
    sc.note(HARP, "F5", c["reach"] + 0.12, 1.0, 30)
    shimmer(sc, c["puff"] + 0.05, vel=44)                                              # the dust
    sc.note(GLOCK, "A6", c["circle"] + 0.1, 0.6, 34)                                   # the last date, circled
    sc.note(TIMP, "F2", c["slam1"], 0.6, 62)                                           # her own stamp
    sc.note(PIZZ, "F2", c["slam1"], 0.3, 56)

    # ---- PAGE 23: the flip, a held chord, "in pencil..." -----------------------------------------------------------
    mg, s1 = c["margin"], c["sam1"]
    gliss(sc, c["flip23"], lo="C4", n=10, step=0.035, vel=40, scale=(0, 2, 4, 5, 7, 9, 11), root="F")
    sc.chord(STRINGS2, ["A#2", "F3", "A#3", "D4"], pg + 0.1, mg - pg, 28)
    sc.note(CELLO, "A#1", pg + 0.1, mg - pg, 30)
    sc.note(CELESTA, "D6", c["underline"] + 0.1, 0.5, 36)
    sc.note(CELESTA, "F6", c["underline"] + 0.4, 0.8, 34)
    sc.chord(TREM, ["C4", "E4", "G4", "A#4"], mg, s1 - mg + 0.2, 30)                   # in pencil...
    sc.ramp(TREM, 11, mg, s1, 60, 116)
    sc.note(CELLO, "C2", mg, s1 - mg, 34)
    sc.cc(TREM, 11, 100, s1 + 0.4)

    # ---- HIS NOTE: the question on the clarinet ---------------------------------------------------------------------
    th3, j1, rd = c["three"], c["june1"], c["rude"]
    u1 = (th3 - s1 - 0.2) / 12.0
    line(sc, CLAR, s1 + 0.1, Q, u1, 44, t_end=th3 + 0.4, legato=0.92)
    waltz(sc, s1 + 0.1, u1, CH_Q, th3, vel=24, bass_vel=30, harp=26)
    # "Three pages later, someone wrote back": a harp for the flip, a held C
    gliss(sc, c["flipA"] - 0.1, lo="C4", n=12, step=0.03, vel=42, scale=(0, 2, 4, 5, 7, 9, 11), root="F")
    sc.chord(STRINGS2, ["C3", "G3", "A#3", "E4"], th3, j1 - th3, 30)
    sc.note(CELLO, "C2", th3, j1 - th3, 32)
    # ---- HER REPLY: the answer on the flute -------------------------------------------------------------------------
    u2 = (rd - j1 - 0.15) / 12.0
    line(sc, FLUTE, j1 + 0.05, A, u2, 44, t_end=rd + 0.4, legato=0.92)
    waltz(sc, j1 + 0.05, u2, CH_A, rd, vel=24, bass_vel=30, harp=26)
    # "Rude." ... "But fair."
    sc.note(PIZZ, "C5", end("Rude.") + 0.08, 0.15, 56)
    sc.note(PIZZ, "F4", end("Rude.") + 0.24, 0.15, 52)
    fr = end("fair.")
    sc.note(PIZZ, "A4", fr + 0.06, 0.15, 50)
    sc.note(PIZZ, "F5", fr + 0.2, 0.2, 54)

    # ---- THE WHOLE BOOK: the waltz, his and hers trading ------------------------------------------------------------
    kp, wk, sg, ls = c["kept"], c["week"], c["signed"], c["last"]
    wu = 0.42                                                                          # a lilting waltz
    drum(sc, TRIANGLE, kp, 34, 1.0)
    t0 = kp + 0.05
    waltz(sc, t0, wu, CH_QA, ls - 0.3, vel=26, bass_vel=36, harp=26, pizz=30)
    # his half on the clarinet, her half on the flute, over and over
    t, k = t0, 0
    while t < ls - 0.4:
        ch, half, v = (CLAR, Q, 42) if k % 2 == 0 else (FLUTE, A, 40)
        line(sc, ch, t, half, wu, v, t_end=ls - 0.3)
        line(sc, CELESTA, t + wu * 3, half, wu, 22, t_end=ls - 0.3, first=3, last=6)
        t += 12 * wu
        k += 1
    sc.chord(STRINGS2, ["F3", "A3", "C4"], kp, ls - kp, 22)
    sc.ramp(STRINGS2, 11, sg, ls, 100, 70)
    # "He drew a little flower" / "She drew a little star"
    gliss(sc, end("flower.") + 0.04, lo="F4", n=8, step=0.05, vel=46, scale=(0, 2, 4, 7, 9), root="F")
    sc.note(GLOCK, "C7", end("star.") + 0.03, 0.8, 52)
    sc.note(GLOCK, "F7", end("star.") + 0.18, 1.2, 44)
    drum(sc, TRIANGLE, end("star.") + 0.03, 30, 1.2)

    # ---- THE LAST PAGE: it slows; "Reader, I married him..." --------------------------------------------------------
    mr, sat, tht = c["married"], c["saturday"], c["that"]
    sc.cc(STRINGS2, 11, 100, ls)
    chords_over(sc, STRINGS2, [("A#1", ["A#2", "F3", "D4"]), ("G1", ["G2", "D3", "A#3"])], ls, mr, (mr - ls) / 2,
                32, bass_ch=CELLO, bass_vel=36)
    sc.note(HARP, "F4", ls + 0.05, 1.2, 36)
    sc.note(HARP, "A4", ls + 0.5, 1.2, 34)
    sc.note(HARP, "D5", ls + 0.95, 1.2, 32)
    sc.chord(STRINGS, ["A3", "C4", "F4", "A4"], mr - 0.2, sat - mr + 0.4, 44)          # married him
    sc.ramp(STRINGS, 11, mr - 0.2, sat - 0.3, 50, 112)
    sc.ramp(STRINGS, 11, sat - 0.3, sat + 0.5, 112, 60)
    sc.note(CELLO, "F2", mr - 0.2, sat - mr, 40)
    sc.note(CELESTA, "A5", at("married") + 0.05, 0.6, 38)
    sc.note(CELESTA, "C6", at("married") + 0.3, 0.6, 36)
    sc.note(CELESTA, "F6", at("him...") + 0.1, 1.0, 36)
    # "Saturday. The fountain in the park. I'll wear a blue scarf.": the question alone, left on C
    sc.cc(STRINGS, 11, 100, sat + 0.6)
    us = (tht - sat - 0.5) / 12.0
    line(sc, PIANO, sat + 0.2, Q, us, 50, t_end=tht + 1.0, legato=1.0)
    chords_over(sc, PIANO, CH_Q, sat + 0.2, tht + 0.2, 3 * us, 26)
    pedal(sc, sat + 0.2, tht + 1.2, every=3 * us)
    sc.chord(STRINGS2, ["F3", "A3", "C4"], sat + 0.2, tht - sat, 22)
    sc.chord(STRINGS2, ["C3", "E3", "G3", "A#3"], sat + 0.2 + 9 * us, tht - sat - 9 * us + 0.6, 26)

    # ---- "That was it. No answer." The chord hangs, and stops ------------------------------------------------------
    na, kn = c["noans"], c["know"]
    sc.ramp(STRINGS2, 11, tht, na + 0.3, 100, 0)
    sc.note(PIANO, "C2", na + 0.05, kn - na, 28)                                       # one low note
    sc.cc(STRINGS2, 11, 100, kn)

    # ---- "I had to know if she went. So I showed it to my grandma." A quiet pulse ---------------------------------
    sh_, tu, qu = c["showed"], c["turned"], c["quiet"]
    prog = [("F2", ["F3", "A3", "C4"]), ("C2", ["E3", "G3", "C4"]), ("D2", ["D3", "F3", "A3"]),
            ("A#1", ["D3", "F3", "A#3"])]
    t, k = kn + 0.05, 0
    while t < tu - 0.05:
        b, tones = prog[(k // 4) % len(prog)]
        sc.chord(PIANO, tones[1:], t, 0.3, 26 + (4 if k % 4 == 0 else 0))
        if k % 4 == 0:
            sc.note(PIANO, b, t, 1.2, 30)
        t += 0.3
        k += 1
    chords_over(sc, STRINGS2, [(b, tones) for b, tones in prog], kn, tu, 1.2, 22, bass_ch=CELLO, bass_vel=28)
    gliss(sc, c["slide"], lo="C4", n=8, step=0.05, vel=34, scale=(0, 2, 4, 5, 7, 9, 11), root="F")
    # "She turned the pages... and went quiet": thinning to one note
    sc.chord(STRINGS2, ["F3", "C4", "A4"], tu, qu - tu + 0.3, 26)
    sc.ramp(STRINGS2, 11, qu - 0.6, qu + 0.4, 100, 0)
    line(sc, BOX, tu + 0.15, Q, 0.32, 30, t_end=qu, last=6)
    sc.note(TREM, "C6", qu, c["crying"] - qu + 0.2, 18)
    sc.cc(STRINGS2, 11, 100, c["crying"])

    # ---- "Then she started crying." The cello -----------------------------------------------------------------------
    cr, gp = c["crying"], c["grandpa"]
    for nme, b, d in (("A3", 0, 1), ("G3", 0.5, 0.5), ("F3", 1.0, 0.5), ("E3", 1.5, 0.5)):
        sc.note(CELLO, nme, cr + 0.2 + b * 1.0, d * 1.0 + 0.1, 44)
    sc.chord(STRINGS2, ["D3", "F3", "A3"], cr, gp - cr + 0.2, 26)

    # ---- "That's your grandpa's handwriting." A bloom ---------------------------------------------------------------
    ph, sts, hs, ff = c["photo"], c["stars"], c["hers"], c["fifty"]
    gw = at("grandpa's") - 0.05
    bloom(sc, gw, ["F3", "A3", "C4", "F4"], vel=54, low="F1", timp=None, dur=ph - gw + 0.6, crash=36)
    sc.ramp(STRINGS, 11, gw, gw + 0.8, 60, 104)
    sc.chord(STRINGS2, ["F3", "C4", "A4"], gw, ff - gw, 30)
    sc.note(CELLO, "F2", gw, sts - gw, 36)
    arp(sc, HARP, ["F3", "C4", "F4", "A4"], ph, sts, 0.25, 30)
    sc.note(CELLO, "D2", sts, ff - sts, 34)
    # "And the little stars... were hers."
    for i, nme in enumerate(("C7", "A6", "F6", "C7", "A6")):
        sc.note(CELESTA, nme, sts + 0.15 + i * 0.22, 0.5, 34 - 2 * i)
    sc.chord(GLOCK, ["F6", "C7"], hs + 0.2, 1.4, 50)
    drum(sc, TRIANGLE, hs + 0.2, 36, 1.5)
    line(sc, CELESTA, hs + 0.25, A, 0.12, 40, t_end=ff, first=3, last=12)

    # ---- "Fifty years ago, they fell in love in this book..." the question, on strings -----------------------------
    nv, wn, gn = c["never"], c["went"], c["gone"]
    uf = (nv - ff - 0.1) / 12.0
    bloom(sc, ff, ["F3", "A3", "C4"], vel=48, low="F1", timp="F2", dur=1.2, crash=0)
    line(sc, STRINGS, ff + 0.05, Q, uf, 52, t_end=nv + 0.3, legato=1.0)
    line(sc, CELLO, ff + 0.05, Q, uf, 46, t_end=nv + 0.3, octave=-1, legato=1.0)
    waltz(sc, ff + 0.05, uf, CH_Q, nv, vel=30, bass_vel=40, harp=32)
    pedal(sc, ff, nv, every=3 * uf)
    sc.chord(STRINGS2, ["F3", "A3", "C4"], ff, nv - ff, 34)
    sc.ramp(STRINGS2, 11, nv - 1.2, nv, 100, 50)
    # "I never wrote back. I just... went." the answer on the piano, home to F on "went."
    wword = at("went.", 2)
    ua = 0.27
    a0 = max(nv + 0.15, wword - 9 * ua)
    sc.cc(STRINGS2, 11, 100, nv + 0.2)
    line(sc, PIANO, a0, A, ua, 44, t_end=gn + 0.6, legato=1.0)
    chords_over(sc, PIANO, CH_A, a0, gn, 3 * ua, 22)
    pedal(sc, a0, gn + 0.2, every=3 * ua)
    sc.chord(STRINGS2, ["F3", "A3", "C4", "F4"], wword, gn - wword + 0.3, 36)          # "went."
    sc.note(CELLO, "F2", wword, gn - wword + 0.2, 38)
    sc.note(HARP, "F5", wword + 0.05, 1.5, 40)
    sc.note(HARP, "C6", wword + 0.2, 1.5, 36)

    # ---- "Grandpa's been gone two years." D minor, the cello alone -----------------------------------------------
    bw, s2, fn, ys = c["borrowed"], c["slam2"], c["fin"], c["yes"]
    for nme, b, d in (("D3", 0, 1), ("F3", 1, 0.5), ("E3", 1.5, 0.5), ("D3", 2, 1.2)):
        sc.note(CELLO, nme, gn + 0.15 + b * 0.62, d * 0.62 + 0.1, 42)
    sc.chord(STRINGS2, ["D3", "A3", "D4"], gn, bw - gn + 0.2, 24)
    sc.note(PIANO, "D2", gn + 0.05, bw - gn, 26)
    # "So we borrowed the book one last time..." rising
    chords_over(sc, STRINGS2, [("A#1", ["A#2", "F3", "D4"]), ("C2", ["C3", "G3", "E4"])], bw, fn, (fn - bw) / 2, 28,
                bass_ch=CELLO, bass_vel=34)
    sc.note(TIMP, "F2", s2, 0.6, 60)                                                   # the stamp
    sc.note(PIZZ, "C3", s2, 0.3, 50)
    # "and Grandma finally wrote back."
    sc.chord(TREM, ["C4", "E4", "G4", "A#4"], fn, ys - fn, 24)
    sc.ramp(TREM, 11, fn, ys - 0.05, 60, 100)
    arp(sc, HARP, ["C4", "G4", "A#4", "E5"], fn, ys - 0.1, 0.18, 30)
    roll(sc, SUS, ys - 1.2, ys - 0.02, 16, 56, step=0.05)
    sc.note(CELLO, "C2", fn, ys - fn, 40)

    # ---- "Yes. Every Saturday since." the answer, full and warm ----------------------------------------------------
    pt, ec = c["put"], c["endcard"]
    sc.cc(TREM, 11, 100, ys + 0.3)
    bloom(sc, ys, ["F3", "A3", "C4", "F4"], vel=62, low="F1", timp="F2", dur=1.6, crash=40)
    uy = (pt - ys - 0.1) / 12.0
    line(sc, STRINGS, ys + 0.05, A, uy, 62, t_end=pt + 0.4, legato=1.0)
    line(sc, BRASS, ys + 0.05 + 3 * uy, A, uy, 40, t_end=pt + 0.4, first=3, octave=-1, legato=1.0)
    line(sc, CELESTA, ys + 0.05, A, uy, 34, t_end=pt + 0.4)
    waltz(sc, ys + 0.05, uy, CH_A, pt, vel=34, bass_vel=44, harp=34)
    pedal(sc, ys, pt, every=3 * uy)
    sc.chord(STRINGS2, ["F3", "A3", "C4", "F4"], ys, pt - ys + 0.3, 38)
    sc.note(CELLO, "F2", ys, pt - ys, 40)

    # ---- "Then we put it back on the shelf... for whoever finds it next." the question again --------------------
    up = (ec - pt - 0.3) / 12.0
    line(sc, BOX, pt + 0.1, Q, up, 40, t_end=ec + 0.3, legato=1.0)
    chords_over(sc, STRINGS2, CH_Q, pt, ec, 3 * up, 26, bass_ch=CELLO, bass_vel=30)
    sc.note(GLOCK, "C7", c["push"] + 0.45, 0.8, 30)

    # ---- END CARD: the answer's last bar, F major, held ---------------------------------------------------------
    eq = 0.42
    sc.cc(STRINGS, 11, 100, ec)
    line(sc, STRINGS, ec + 0.05, A, eq, 56, first=6, last=12)
    line(sc, CELESTA, ec + 0.05, A, eq, 42, first=6, last=12)
    line(sc, FLUTE, ec + 0.05, A, eq, 40, first=6, last=12)
    fin = ec + 0.05 + 3 * eq
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "C4", "F4"], fin, dur - fin, 46)
    sc.chord(STRINGS2, ["F2", "C3", "A3", "F4"], ec, dur - ec, 40)
    sc.chord(BRASS, ["F2", "C3", "F3", "A3"], fin, dur - fin, 38)
    sc.note(BASS, "F1", ec, dur - ec, 40)
    sc.note(TIMP, "F2", fin, 1.6, 56)
    drum(sc, SUS, fin, 36, 2.5)
    sc.chord(GLOCK, ["F6", "A6", "C7"], fin + 0.5, 2.0, 28)
    sc.ramp(STRINGS, 11, dur - 2.2, dur, 100, 20)
    sc.ramp(STRINGS2, 11, dur - 2.2, dur, 100, 20)
    sc.ramp(BRASS, 11, dur - 2.4, dur, 100, 10)
    pedal(sc, ec, dur)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (yes {ys:.2f}, end card {ec:.2f}, duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
