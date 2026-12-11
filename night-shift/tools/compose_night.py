"""Compose the score for "The Night Shift Notes" as MIDI, placed on the edit's
cue times (60 BPM in the file, so one beat = one second, straight from the
cues in toon_edit.py).

The film has its own theme, warm and a little shy, in G major: a sticky-note
tune that is asked on the music box (G - Em - C - D, ending open on D) while
they only know each other's handwriting, and answered (C - D - G) when he is
standing right there.  Day is the music box, the celesta and the pizzicato;
night is the piano's low notes and the cello.

  hook        the theme's first bar on the celesta over a low G; a sun-bright
              chime on "a whole year", a low E minor for "never met"
  days/nights a glockenspiel G major for "days", the cello and the piano's
              low E minor for "nights"
  20 minutes  a pizzicato clock ticking; a harp sweep as the hands spin
  the locker  the theme starts on the music box: pizzicato bass, piano
              chords, a shaker; a high ping for HERS, a low one for HIS
  the notes   the theme goes on softly under the notes as they are read
  a year      the groove opens up with the strings; pings on Notes / Snacks
              / Jokes; a warm chord for "still warm"; a pizzicato skip for the
              clementines
  rough       everything stops: the cello on a low E, one piano note
  morning     a harp, and the answer on the piano, tender, under "I'm proud
              of you"
  stayed late a clock ticking, waiting; the code: staccato strings and
              timpani; then one sad chord for "he was gone"
  364         the theme climbing on the glockenspiel with the counter, the
              strings swelling... a hush, tremolo, the celesta asking
  look up     near silence: one music-box note
  the reveal  G major, everything: piano, strings, timpani, cymbal; the answer
              on the strings and the music box; a ping for the DAY SHIFT
              sticker, a harp for the rota; a little pizzicato button after
              "taller than your handwriting"
  after       the theme comes home in G for the same shift and the fridge,
              closing on G

usage: python3 tools/compose_night.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
import compose_part2 as CP2  # noqa: E402
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM, seq  # noqa: E402

EP, DRUM, BASS, HARP, GLOCK, CELLO = 8, 9, 10, 11, 12, 13     # (channel 9 is the GM drum kit)
CP2.PROGRAMS.update({EP: 4, BASS: 32, HARP: 46, GLOCK: 9, CELLO: 42})
SHAKER, HAT, TRIANGLE, CRASH, SUS, RIM = 82, 42, 81, 49, 57, 37

THEME = {
    # the question: G - Em - C - D, ending open
    "Q": ([("B4", 0, 1), ("D5", 1, 1), ("G5", 2, 1.5), ("F#5", 3.5, 0.5),
           ("E5", 4, 1), ("D5", 5, 1), ("B4", 6, 2),
           ("C5", 8, 1), ("E5", 9, 1), ("D5", 10, 1.5), ("B4", 11.5, 0.5),
           ("A4", 12, 3), ("D5", 15, 1)],
          [("G2", ["G3", "B3", "D4", "A4"]), ("E2", ["E3", "G3", "B3", "D4"]), ("C2", ["C3", "E3", "G3", "D4"]),
           ("D2", ["D3", "F#3", "A3", "E4"])]),
    # the answer, home in G
    "R": ([("E5", 0, 1), ("G5", 1, 1), ("C6", 2, 1.5), ("B5", 3.5, 0.5),
           ("A5", 4, 1.5), ("G5", 5.5, 0.5), ("F#5", 6, 1), ("D5", 7, 1),
           ("G5", 8, 2), ("B5", 10, 1), ("A5", 11, 1),
           ("G5", 12, 4)],
          [("C2", ["C3", "E3", "G3", "D4"]), ("D2", ["D3", "F#3", "A3", "E4"]), ("G2", ["G3", "B3", "D4", "F#4"]),
           ("G2", ["G3", "B3", "D4", "A4"])]),
}


def up(name, k=1):
    return name[:-1] + str(int(name[-1]) + k)


def melody(sc, ch, t0, beat, ph, vel, t_end=1e9, octave=0, first=0, last=16):
    for n, b, d in THEME[ph][0]:
        if b < first or b >= last:
            continue
        t = t0 + (b - first) * beat
        if t >= t_end - 0.05:
            break
        sc.note(ch, up(n, octave) if octave else n, t, min(d * beat * 0.95, t_end - t + 0.5), vel)


def drum(sc, note, t, vel, dur=0.3):
    sc.note(DRUM, note, t, dur, int(max(1, min(127, vel))))


def groove(sc, t0, beat, ph, t_end=1e9, first_bar=0, bars=4, pno=30, bass=44, shaker=16, strings=0, hat=0):
    """pizzicato bass on one and three, piano chords on the off-beats, a shaker"""
    for i in range(first_bar, first_bar + bars):
        b, tones = THEME[ph][1][i % 4]
        tb = t0 + (i - first_bar) * 4 * beat
        if tb >= t_end - 0.05:
            break
        span = min(4 * beat, t_end - tb)
        if bass:
            sc.note(PIZZ, b, tb, 0.4, bass)
            sc.note(BASS, b, tb, min(1.8 * beat, span), bass - 8)
            if tb + 2 * beat < t_end - 0.05:
                sc.note(PIZZ, up(b), tb + 2 * beat, 0.4, bass - 6)
        if pno:
            for o, d, v in ((0.5, 0.4, -4), (1.5, 0.4, -6), (2.5, 0.4, -4), (3.5, 0.4, -8)):
                tk = tb + o * beat
                if tk < t_end - 0.05:
                    sc.chord(PIANO, tones[1:], tk, d * beat, pno + v)
        if strings:
            sc.chord(STRINGS, [b, up(b)], tb, span + 0.05, strings)
            sc.note(STRINGS2, up(tones[-1]), tb, span + 0.05, strings - 6)
        for j in range(8):
            tk = tb + j * beat / 2
            if tk >= t_end - 0.05:
                break
            if shaker:
                drum(sc, SHAKER, tk, shaker + (6 if j % 2 else 0), 0.1)
            if hat and j % 2 == 1:
                drum(sc, HAT, tk, hat, 0.1)


def gliss(sc, t0, lo="G3", n=16, step=0.045, vel=54, scale=(0, 2, 4, 5, 7, 9, 11), root="G", ch=HARP):
    base = CP2.nn(lo)
    r = CP2.N[root]
    notes, p = [], base
    while len(notes) < n:
        if (p - r) % 12 in scale:
            notes.append(p)
        p += 1
    for i, m in enumerate(notes):
        sc.note(ch, m, t0 + i * step, 2.5, vel + i)


def tick(sc, t0, t1, step=0.5, vel=32, hi="D5", lo="A4", ch=PIZZ):
    t, i = t0, 0
    while t < t1 - 0.05:
        sc.note(ch, hi if i % 2 == 0 else lo, t, 0.12, vel + (4 if i % 2 == 0 else 0))
        t += step
        i += 1


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: "We shared a locker for a whole year... and never met." -------------------------------
    dy = c["days"]
    sc.note(PIANO, "G1", 0.0, 2.6, 44)
    sc.note(PIANO, "D2", 0.0, 2.6, 36)
    sc.chord(STRINGS2, ["G2", "D3", "B3"], 0.0, dy + 0.2, 30)
    sc.ramp(STRINGS2, 11, 0.0, dy, 70, 110)
    seq(sc, CELESTA, 0.1, [("B5", 0, 1), ("D6", 1, 1), ("G6", 2, 1.5), ("F#6", 3.5, 0.5), ("E6", 4, 1), ("D6", 5, 1),
                           ("B5", 6, 2)], unit=0.26, vel=34)
    sc.chord(GLOCK, ["G6", "D7"], at("whole year") + 0.05, 1.4, 40)
    drum(sc, TRIANGLE, at("whole year") + 0.05, 26, 1.0)
    nm = at("never met")
    sc.chord(PIANO, ["E1", "E2", "B2", "G3"], nm, dy - nm + 0.2, 42)
    sc.chord(CELLO, ["E2", "B2"], nm, dy - nm + 0.2, 40)
    sc.note(CELESTA, "B6", end("never met") + 0.1, 0.8, 26)
    pedal(sc, 0.0, dy)
    for k in range(6):
        drum(sc, SUS, dy - 0.72 + k * 0.12, 14 + 4 * k, 0.2)

    # ---- I work days. He works nights. ---------------------------------------------------------------
    nt, ms = c["nights"], c["missed"]
    sc.chord(GLOCK, ["G5", "B5", "D6"], dy + 0.05, 1.2, 46)
    sc.chord(PIZZ, ["G2", "D3", "B3", "G4"], dy + 0.05, 0.4, 54)
    sc.chord(PIANO, ["G2", "D3", "B3", "D4"], dy + 0.05, nt - dy, 40)
    sc.chord(STRINGS2, ["B3", "D4", "G4"], dy, nt - dy, 30)
    drum(sc, TRIANGLE, dy + 0.05, 30, 1.0)
    sc.chord(PIANO, ["E1", "E2", "B2"], nt + 0.05, ms - nt, 44)
    sc.note(CELLO, "E2", nt, ms - nt + 0.1, 48)
    sc.chord(STRINGS2, ["G3", "B3", "E4"], nt, ms - nt, 26)
    seq(sc, CELESTA, nt + 0.3, [("E6", 0, 1), ("G6", 1, 1), ("B6", 2, 2)], unit=0.3, vel=26)
    pedal(sc, dy, ms)

    # ---- "We missed each other by twenty minutes. Every single day." ---------------------------------
    lk = c["locker"]
    tick(sc, ms, lk, step=0.5, vel=30)
    sc.chord(PIANO, ["C2", "G2", "E3"], ms + 0.05, 1.9, 36)
    sc.chord(PIANO, ["D2", "A2", "F#3"], ms + 2.0, 1.6, 36)
    sc.chord(STRINGS2, ["C3", "G3", "E4"], ms, 2.0, 24)
    sc.chord(STRINGS2, ["D3", "A3", "F#4"], ms + 2.0, lk - ms - 2.0, 26)
    gliss(sc, ms + 1.3, "D4", n=16, step=0.05, vel=34)           # the clock's hands spinning
    sc.chord(GLOCK, ["D6", "A6"], ms + 2.2, 1.0, 36)              # ...and she's in
    sc.note(BASS, "C2", ms, 2.0, 36)
    sc.note(BASS, "D2", ms + 2.0, lk - ms - 2.0, 38)
    pedal(sc, ms, lk)

    # ---- LOCKER 117: the theme begins ----------------------------------------------------------------
    n1 = c["n1"]
    B1 = (n1 - lk) / 16.0
    groove(sc, lk, B1, "Q", pno=28, bass=46, shaker=14)
    melody(sc, BOX, lk, B1, "Q", 40, octave=1)
    melody(sc, CELESTA, lk, B1, "Q", 20, octave=1)
    sc.chord(STRINGS2, ["B3", "D4"], lk, 8 * B1, 20)
    sc.chord(STRINGS2, ["C4", "E4"], lk + 8 * B1, 8 * B1, 22)
    drum(sc, SUS, lk, 22, 1.5)
    sc.note(GLOCK, "B6", at("Top shelf") + 0.08, 0.9, 44)          # HERS
    sc.note(CELESTA, "G4", at("Bottom shelf") + 0.08, 1.2, 44)     # HIS
    sc.note(PIANO, "G2", at("Bottom shelf") + 0.08, 1.0, 36)
    sc.chord(GLOCK, ["D6", "G6"], at("sticky note") + 0.05, 0.8, 36)

    # ---- THE FIRST NOTES (read): the theme, soft ------------------------------------------------------
    ev = c["every"]
    B2 = (ev - n1) / 32.0
    melody(sc, BOX, n1, B2 * 2, "Q", 34, octave=1)
    for i in range(4):
        b, tones = THEME["Q"][1][i]
        tb = n1 + 4 * i * 2 * B2
        sc.note(PIANO, b, tb, 8 * B2, 32)
        arp(sc, HARP, tones, tb, tb + 8 * B2, B2, 22, ring=4)
        sc.chord(STRINGS2, tones[1:3], tb, 8 * B2 + 0.05, 20)
    sc.chord(PIZZ, ["G3", "D4"], end("Night guy") + 0.05, 0.3, 44)            # signed, his
    sc.note(CELESTA, "D7", end("Day girl") + 0.05, 0.6, 34)                  # signed, hers
    gliss(sc, c["wrote"] + 0.05, "G4", n=8, step=0.05, vel=30)
    pedal(sc, n1, ev, 8 * B2)

    # ---- A YEAR: every day ----------------------------------------------------------------------------
    wo = c["worst"]
    B3 = (wo - ev) / 40.0          # ten bars of the groove, the theme twice and a half
    groove(sc, ev, B3, "Q", pno=32, bass=50, shaker=18, strings=30, bars=8, t_end=wo)
    melody(sc, BOX, ev, B3, "Q", 44, octave=1, t_end=wo)
    melody(sc, PIANO, ev + 16 * B3, B3, "Q", 38, octave=1, t_end=wo)
    melody(sc, STRINGS2, ev + 32 * B3, B3, "R", 36, t_end=wo, last=8)
    drum(sc, CRASH, ev, 28, 2.0)
    for k in ("notes", "snacks", "jokes"):
        sc.note(GLOCK, {"notes": "D6", "snacks": "G6", "jokes": "B6"}[k], c[k] + 0.06, 0.6, 46)
    bt = end("Terrible jokes") + 0.1
    sc.note(PIZZ, "D3", bt, 0.15, 50)                                       # ba-dum
    sc.note(PIZZ, "G2", bt + 0.2, 0.2, 54)
    drum(sc, CRASH, bt + 0.2, 26, 1.0)
    sc.chord(STRINGS2, ["G4", "B4", "D5"], at("Still warm"), 1.6, 34)
    sc.chord(EP, ["G3", "B3", "D4", "F#4"], at("Still warm"), 1.6, 30)
    for k, n_ in enumerate(["G5", "A5", "B5", "D6", "B5", "G6"]):             # clementines with little faces
        sc.note(PIZZ, n_, at("little faces") + k * 0.12, 0.15, 42 + 2 * k)
    pedal(sc, ev, wo, 4 * B3)

    # ---- THE WORST SHIFT: "Rough." ---------------------------------------------------------------------
    mo = c["morning"]
    sc.note(CELLO, "E2", wo, mo - wo + 0.2, 50)
    sc.ramp(CELLO, 11, wo, mo, 80, 108)
    sc.chord(PIANO, ["E1", "B1", "G2"], wo + 0.05, 2.6, 40)
    sc.chord(STRINGS2, ["E3", "G3", "B3"], wo, mo - wo, 22)
    sc.note(PIANO, "B4", at("one word") + 0.2, 1.4, 22)
    rg = at("Rough")
    sc.chord(PIANO, ["C2", "G2", "E3"], rg + 0.1, mo - rg, 34)
    sc.note(PIANO, "E4", rg + 0.55, 1.2, 20)
    pedal(sc, wo, mo)

    # ---- THE NEXT MORNING: the answer, tender ------------------------------------------------------------
    fc = c["face"]
    gliss(sc, mo + 0.05, "G3", n=14, step=0.05, vel=36)
    sc.chord(STRINGS2, ["G3", "B3", "D4"], mo, c["proud"] - mo, 26)
    sc.note(PIANO, "G1", mo + 0.05, c["proud"] - mo, 34)
    pr = c["proud"]
    Bp = (c["hand"] - pr) / 16.0
    melody(sc, PIANO, pr, Bp, "R", 40, last=16)
    for i in range(4):
        b, tones = THEME["R"][1][i]
        tb = pr + 4 * i * Bp
        sc.note(PIANO, b, tb, 4 * Bp, 30)
        arp(sc, HARP, tones, tb, tb + 4 * Bp, Bp / 2, 24, ring=4)
        sc.chord(STRINGS2, tones[1:3], tb, 4 * Bp + 0.05, 26)
        sc.note(CELLO, b, tb, 4 * Bp, 34)
    sc.chord(CELESTA, ["G6", "B6", "D7"], at("proud of you") + 0.3, 1.2, 26)
    pedal(sc, mo, c["hand"], 4 * Bp)
    hd, lt = c["hand"], c["late"]
    sc.chord(STRINGS2, ["G3", "D4", "B4"], hd, lt - hd, 24)
    sc.note(PIANO, "G1", hd, lt - hd, 30)
    seq(sc, CELESTA, hd + 0.2, [("D6", 0, 1), ("B5", 1, 1), ("G5", 2, 1), ("A5", 3, 2)], unit=0.3, vel=24)
    pedal(sc, hd, lt)

    # ---- ONCE, I STAYED LATE... A CODE... HE WAS GONE -----------------------------------------------------
    cd, al, gn, n3 = c["code"], c["alarm"], c["gone"], c["n364"]
    tick(sc, lt, al, step=0.5, vel=28)
    sc.chord(PIANO, ["C2", "G2", "E3", "A3"], lt + 0.05, al - lt, 32)
    sc.chord(STRINGS2, ["E3", "A3", "C4"], lt, al - lt, 24)
    sc.ramp(STRINGS2, 11, lt, al, 90, 110)
    # the code: everything jumps
    sc.note(TIMP, "D2", al, 0.6, 90)
    sc.chord(PIANO, ["D1", "D2", "A2"], al, 0.8, 60)
    t, i = al + 0.15, 0
    while t < gn - 0.1:
        sc.chord(TREM, ["D3", "A3", "D4"] if i % 4 < 2 else ["D#3", "A3", "D#4"], t, 0.17, 54)
        t += 0.19
        i += 1
    sc.cc(TREM, 11, 104, al)
    sc.ramp(TREM, 11, gn - 0.4, gn, 104, 0)
    for k in range(4):
        sc.note(TIMP, "D2", al + 0.4 + k * 0.38, 0.2, 60 - 6 * k)
    # "By the time I got back... he was gone."
    sc.cc(TREM, 11, 100, gn + 0.05)
    sc.chord(PIANO, ["A1", "E2", "C3"], gn + 0.05, 1.6, 36)
    hg = at("he was gone")
    sc.chord(PIANO, ["E1", "B1", "G2", "D3"], hg + 0.05, n3 - hg, 40)
    sc.chord(STRINGS2, ["G3", "B3", "D4"], hg, n3 - hg, 26)
    sc.note(CELLO, "E2", hg, n3 - hg, 40)
    sc.note(CELESTA, "B5", end("was gone") + 0.3, 1.0, 20)
    pedal(sc, gn, n3)

    # ---- 364 NOTES: the climb ------------------------------------------------------------------------------
    on, lu = c["one"], c["lookup"]
    climb = ["G5", "A5", "B5", "C6", "D6", "E6", "F#6", "G6", "A6", "B6", "D7"]
    r0, r1 = n3 + 0.05, on - 0.5
    for k, n_ in enumerate(climb):
        tk = r0 + k / (len(climb) - 1) * (r1 - r0)
        sc.note(GLOCK, n_, tk, 0.4, 34 + 2 * k)
        sc.note(PIZZ, n_[:-1] + "3", tk, 0.2, 32 + k)
    sc.chord(STRINGS, ["G2", "D3"], n3, on - n3, 36)
    sc.ramp(STRINGS, 11, n3, on, 60, 116)
    sc.chord(STRINGS2, ["B3", "D4", "G4"], n3, on - n3, 32)
    sc.ramp(STRINGS2, 11, n3, on, 70, 118)
    sc.note(BASS, "G1", n3, on - n3, 40)
    for k in range(8):
        drum(sc, SUS, on - 0.96 + k * 0.12, 14 + 5 * k, 0.2)
    sc.note(TIMP, "D2", on - 0.4, 0.3, 50)
    # "Then, one morning, there was only one." - a hush
    sc.cc(STRINGS, 11, 0, on)
    sc.cc(STRINGS2, 11, 90, on)
    sc.chord(TREM, ["D4", "A4", "E5"], on, lu - on + 0.2, 30)
    sc.cc(TREM, 11, 90, on)
    sc.ramp(TREM, 11, on, lu, 90, 70)
    seq(sc, CELESTA, on + 0.4, [("A5", 0, 1), ("D6", 1, 1), ("E6", 2, 2)], unit=0.4, vel=26)
    sc.note(PIANO, "D2", on + 0.05, lu - on, 30)
    pedal(sc, on, lu)

    # ---- "Look up." - one note ---------------------------------------------------------------------------------
    th = c["there"]
    sc.cc(TREM, 11, 0, lu + 0.05)
    sc.note(BOX, "D6", c["pop"] + 0.05, 1.6, 44)
    sc.note(CELESTA, "A6", c["pop"] + 0.05, 1.4, 24)
    for k in range(6):                    # a breath in, into the reveal
        drum(sc, SUS, th - 0.72 + k * 0.12, 12 + 5 * k, 0.2)

    # ---- HE WAS STANDING RIGHT THERE: G major, everything ----------------------------------------------------
    hi, ta, nw = c["hi"], c["taller"], c["now"]
    sc.cc(STRINGS, 11, 108, th - 0.01)
    sc.cc(STRINGS2, 11, 108, th - 0.01)
    sc.chord(PIANO, ["G1", "G2", "D3", "G3", "B3", "D4", "G4"], th, 1.8, 60)
    sc.chord(STRINGS, ["G2", "D3", "G3", "B3", "D4"], th, c["coffees"] - th + 0.1, 46)
    sc.note(TIMP, "G2", th, 2.0, 96)
    sc.note(TIMP, "D2", th + 0.7, 1.0, 60)
    drum(sc, CRASH, th, 46, 3.0)
    sc.chord(GLOCK, ["G6", "D7"], th + 0.02, 2.0, 52)
    sc.note(BASS, "G1", th, c["coffees"] - th, 52)
    Bv = (hi - th) / 32.0
    melody(sc, STRINGS2, th, Bv * 2, "R", 48)
    melody(sc, BOX, th + 0.0, Bv * 2, "R", 40, octave=1)
    groove(sc, c["coffees"], Bv * 2, "R", pno=30, bass=46, shaker=16, strings=30, bars=3, first_bar=1, t_end=hi)
    sc.note(GLOCK, "B6", c["slap"] + 0.02, 0.8, 54)                        # the DAY SHIFT sticker
    drum(sc, TRIANGLE, c["slap"] + 0.02, 34, 1.0)
    gliss(sc, c["swapped"] + 0.2, "G4", n=12, step=0.08, vel=34)           # the magnet moving across
    sc.chord(CELESTA, ["G6", "B6", "D7"], c["meet"] + 0.3, 1.2, 30)
    pedal(sc, th, hi, 4 * Bv)
    # "Hi. I'm the night guy." - shy and small; "You're taller than your handwriting." - a laugh
    sc.chord(PIANO, ["C3", "E3", "G3"], hi + 0.05, 0.8, 30)
    sc.chord(PIANO, ["D3", "F#3", "A3"], hi + 0.85, ta - hi - 0.85, 30)
    sc.note(BASS, "C2", hi, 0.8, 36)
    sc.note(BASS, "D2", hi + 0.85, ta - hi - 0.85, 36)
    for k, n_ in enumerate(["D5", "E5", "F#5", "A5"]):
        sc.note(PIZZ, n_, at("night guy", 1) + 0.25 + k * 0.14, 0.15, 36 + 2 * k)
    sc.chord(PIANO, ["G2", "D3", "B3"], ta + 0.05, nw - ta, 32)
    sc.chord(STRINGS2, ["B3", "D4", "G4"], ta, nw - ta, 26)
    bt = end("your handwriting") + 0.12
    sc.note(PIZZ, "D4", bt, 0.15, 50)
    sc.note(PIZZ, "G3", bt + 0.18, 0.2, 54)
    sc.note(GLOCK, "G6", bt + 0.18, 0.8, 34)
    pedal(sc, hi, nw)

    # ---- NOW: the same shift - the theme comes home ----------------------------------------------------------
    ec = c["endcard"]
    Bf = (ec - nw) / 20.0
    sc.cc(STRINGS, 11, 104, nw)
    sc.cc(STRINGS2, 11, 104, nw)
    groove(sc, nw, Bf, "R", pno=34, bass=50, shaker=18, strings=40, bars=5, t_end=ec)
    melody(sc, BOX, nw, Bf, "R", 46, octave=1, t_end=ec)
    melody(sc, PIANO, nw, Bf, "R", 44, octave=1, t_end=ec)
    melody(sc, STRINGS2, nw + 16 * Bf, Bf, "Q", 40, t_end=ec, last=4)
    sc.note(TIMP, "C2", nw, 1.2, 60)
    drum(sc, CRASH, nw, 30, 2.0)
    pedal(sc, nw, ec, 4 * Bf)
    sc.chord(GLOCK, ["D6", "G6"], at("our fridge") + 0.1, 1.0, 34)
    # the end card: G, held, the music box on top
    sc.chord(PIANO, ["G1", "G2", "D3", "B3", "D4", "G4"], ec, dur - ec, 50)
    sc.chord(STRINGS, ["G2", "D3", "B3", "G4"], ec, dur - ec, 46)
    sc.chord(STRINGS2, ["B4", "D5", "G5"], ec, dur - ec, 40)
    sc.chord(EP, ["G3", "B3", "D4", "F#4", "A4"], ec, 3.0, 32)
    sc.note(BASS, "G1", ec, dur - ec, 44)
    sc.note(TIMP, "G2", ec, 1.6, 70)
    drum(sc, SUS, ec, 28, 2.5)
    seq(sc, BOX, ec + 0.3, [("D6", 0, 1), ("B5", 1, 1), ("G5", 2, 1), ("A5", 3, 1), ("G5", 4, 3)], unit=0.42, vel=40)
    sc.chord(GLOCK, ["G6", "B6", "D7"], ec + 2.6, 2.0, 28)
    sc.ramp(STRINGS, 11, dur - 2.2, dur, 104, 20)
    sc.ramp(STRINGS2, 11, dur - 2.2, dur, 104, 20)
    pedal(sc, ec, dur)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (reveal {th:.2f}, end card {ec:.2f}, duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
