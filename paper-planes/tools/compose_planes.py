"""Compose the score for "The Paper Planes" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues
in toon_edit.py).

The film has its own theme: a little waltz in F major on a music box, whose
first bar rises (F A C | F) and then glides down step by step, like a paper
plane.  It follows the story:

  hook        a music-box arpeggio at dawn; a warm Bb swell on "for sixty-two
              years"; a celesta glide up when the old hand catches the plane
  1964        the waltz on pizzicato and music box (DAY 1, "Good morning",
              the boy on the third floor); a playful folding figure; the music
              stops for her throw, a flute flutters up... and slides down,
              a timpani "plop" when her plane hits the yard; "Sharper wings.
              Try again tomorrow." over Gm - C - F with a celesta wink
  every day   the flute takes the theme ("Every morning... another plane")
  worst day   D minor piano alone; Bb under "You look sad today"; a held
              breath on "The next one said:"; the theme's first bar on the
              music box for "Smile for me"; F major, strings, on "So I did"
  seasons     one chord per word (Rain Dm, Snow Bb, Birthdays F, Bad days C),
              then a crescendo under "Every single morning..." that lands on
              F major with a harp glissando on "a plane."
  nothing     everything stops.  A low drone, single piano notes while she
              waits; a fragile celesta at sunset; the theme's first bar on
              solo piano under "Sorry I'm late..." left hanging on D minor
  twist       the 1964 music box for "We were eighteen", strings rising; the
              whole orchestra on "now" as the camera pulls back; the theme on
              strings and piano for "Married fifty-nine years"; the music box
              alone again for "just like when we were eighteen"
  ending      the theme's third phrase, warm; a suspended chord on "It took me
              sixty-two years..." and, when her plane reaches his hand, F
              major with a harp glissando; the theme's last phrase over the
              end card, ending on a high music-box F

usage: python3 tools/compose_planes.py toon_edit.py OUT.mid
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

# the theme: four 3/4 phrases of four bars (12 beats each), with their chords
PHRASES = [
    [("F4", 0, 1), ("A4", 1, 1), ("C5", 2, 1), ("F5", 3, 2), ("E5", 5, 1), ("D5", 6, 1), ("C5", 7, 1),
     ("A#4", 8, 1), ("A4", 9, 3)],
    [("G4", 0, 1), ("A#4", 1, 1), ("D5", 2, 1), ("G5", 3, 2), ("F5", 5, 1), ("E5", 6, 1), ("D5", 7, 1),
     ("C5", 8, 1), ("C5", 9, 3)],
    [("F4", 0, 1), ("A4", 1, 1), ("C5", 2, 1), ("F5", 3, 2), ("G5", 5, 1), ("A5", 6, 1), ("G5", 7, 1),
     ("F5", 8, 1), ("D5", 9, 3)],
    [("A#4", 0, 1), ("A4", 1, 1), ("G4", 2, 1), ("C5", 3, 2), ("E4", 5, 1), ("F4", 6, 6)],
]
HARMONY = [
    [("F2", ["F3", "A3", "C4"]), ("D2", ["F3", "A3", "D4"]), ("A#1", ["F3", "A#3", "D4"]), ("F2", ["F3", "A3", "C4"])],
    [("G2", ["G3", "A#3", "D4"]), ("G2", ["G3", "A#3", "D4"]), ("C2", ["G3", "C4", "E4"]), ("C2", ["G3", "A#3", "E4"])],
    [("F2", ["F3", "A3", "C4"]), ("F2", ["F3", "A3", "C4"]), ("D2", ["F3", "A3", "D4"]), ("A#1", ["F3", "A#3", "D4"])],
    [("G2", ["G3", "A#3", "D4"]), ("C2", ["G3", "A#3", "E4"]), ("F2", ["F3", "A3", "C4"]), ("F2", ["F3", "A3", "C4"])],
]


def up(name, k=1):
    return name[:-1] + str(int(name[-1]) + k)


def melody(sc, ch, t0, beat, phrase, vel, t_end=1e9, vel_ramp=0):
    for i, (n, b, d) in enumerate(PHRASES[phrase]):
        t = t0 + b * beat
        if t >= t_end - 0.05:
            break
        sc.note(ch, n, t, min(d * beat * 0.96, t_end - t + 0.6), vel + vel_ramp * i / len(PHRASES[phrase]))


def waltz(sc, t0, beat, phrase, t_end=1e9, bass_ch=PIANO, acc_ch=PIZZ, bass_vel=52, acc_vel=40, strings=0):
    """oom-pah-pah under one phrase (or part of one, up to t_end)"""
    for bar, (bass, tones) in enumerate(HARMONY[phrase]):
        tb = t0 + bar * 3 * beat
        if tb >= t_end - 0.05:
            break
        sc.note(bass_ch, bass, tb, min(3 * beat, t_end - tb) * 0.95, bass_vel)
        for k in (1, 2):
            tk = tb + k * beat
            if tk < t_end - 0.05:
                sc.chord(acc_ch, tones if acc_ch != PIZZ else [up(x) for x in tones[1:]], tk, beat * 0.5, acc_vel)
        if strings:
            sc.note(STRINGS, bass, tb, min(3 * beat, t_end - tb) + 0.1, strings)
            sc.note(STRINGS, up(tones[-1]), tb, min(3 * beat, t_end - tb) + 0.1, strings - 8)


def glide_up(sc, ch, t0, notes, step, vel, dur=1.2):
    for i, n in enumerate(notes):
        sc.note(ch, n, t0 + i * step, dur, vel + 2 * i)


def harp_gliss(sc, t0, lo="F3", n=15, step=0.045, vel=60, scale=(0, 2, 4, 5, 7, 9, 11)):
    base = CP2.nn(lo)
    root = base % 12
    notes = []
    p = base
    while len(notes) < n:
        if (p - root) % 12 in scale:
            notes.append(p)
        p += 1
    for i, m in enumerate(notes):
        sc.note(HARP, m, t0 + i * step, 2.5, vel + i)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM):
        sc.cc(ch, 11, 100, 0)

    # ---- HOOK: a music box at dawn ---------------------------------------
    first = c["first"]
    swell = at("for sixty-two") - 0.05
    sc.chord(STRINGS2, ["F3", "C4"], 0.0, swell + 0.2, 34)
    sc.note(STRINGS2, "A4", 0.3, swell, 26)
    arp(sc, BOX, ["F4", "A4", "C5", "E5", "C5", "A4"], 0.05, swell, 0.3, 42, ring=3)
    sc.note(PIANO, "F2", 0.0, swell, 40)
    pedal(sc, 0.0, swell)
    # "...for sixty-two years" - a warm swell to Bb, then home to F as the hand closes
    sc.chord(PIANO, ["A#1", "A#2", "F3", "A3", "D4"], swell, 1.2, 66)
    sc.chord(STRINGS, ["A#2", "F3", "D4"], swell, 1.3, 50)
    sc.ramp(STRINGS, 11, swell, swell + 0.9, 60, 115)
    land = c["catch"] + 0.85
    glide_up(sc, CELESTA, land - 0.35, ["C5", "D5", "F5", "A5", "C6"], 0.07, 46)
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "F4"], land + 0.1, first - land + 0.4, 62)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4"], land + 0.1, first - land + 0.5, 46)
    sc.cc(STRINGS, 11, 100, first + 0.4)
    pedal(sc, swell, first + 0.3)

    # ---- 1964: the waltz --------------------------------------------------
    B = 0.68
    t0 = first
    sc.note(CELESTA, "C6", c["hit"], 0.6, 52)                 # the tap on the glass
    sc.note(CELESTA, "F6", c["hit"] + 0.12, 0.8, 44)
    waltz(sc, t0, B, 0, acc_vel=36, bass_vel=46)
    melody(sc, BOX, t0, B, 0, 40)
    sc.note(CELESTA, "A5", at("Good morning") + 0.05, 1.2, 46)  # "Good morning."
    sc.note(CELESTA, "F6", at("Good morning") + 0.25, 1.2, 40)
    t1 = t0 + 12 * B
    waltz(sc, t1, B, 1, t_end=c["fail"], acc_vel=36, bass_vel=46)
    melody(sc, BOX, t1, B, 1, 38, t_end=c["fold"])
    # folding: quick paper-light pizzicato creases
    t = c["fold"] + 0.1
    for i, n in enumerate(["C5", "A4", "F4", "A4", "C5", "D5", "C5", "A4", "A#4", "C5", "D5", "E5"]):
        if t > c["fail"] - 0.1:
            break
        sc.note(PIZZ, n, t, 0.2, 44)
        t += 0.155
    # her throw: the flute flutters up... and slides down, plop
    throw = c["fail"] + 0.1
    glide_up(sc, FLUTE, throw, ["F5", "G5", "A5", "C6"], 0.09, 40, dur=0.14)
    slide = throw + 0.55
    for i, n in enumerate(["C6", "B5", "A#5", "A5", "G#5", "G5", "F#5", "F5", "E5", "D#5", "D5", "C#5", "C5"]):
        sc.note(FLUTE, n, slide + i * 0.05, 0.08, 38 - i)
    plop = c["fail"] + 1.2
    sc.note(TIMP, "F2", plop, 0.4, 54)
    sc.note(PIZZ, "F3", plop, 0.3, 48)
    sc.note(PIZZ, "C3", plop + 0.18, 0.3, 40)
    # "Sharper wings. Try again tomorrow." - Gm, C, F with a wink
    n2, ev = c["note2"], c["every"]
    sc.note(PIANO, "G2", n2, 1.4, 44)
    sc.chord(PIZZ, ["A#3", "D4"], n2 + B, 0.3, 36)
    sc.chord(PIZZ, ["A#3", "D4"], n2 + 2 * B, 0.3, 34)
    tc = at("Try again")
    sc.note(PIANO, "C2", tc, 1.3, 46)
    sc.chord(PIZZ, ["A#3", "E4"], tc + B, 0.3, 36)
    sc.chord(PIZZ, ["A#3", "E4"], tc + 2 * B, 0.3, 34)
    sc.note(CELESTA, "E6", at("tomorrow") + 0.4, 0.8, 44)
    sc.note(CELESTA, "G6", at("tomorrow") + 0.52, 1.0, 40)
    sc.note(PIANO, "F2", ev - 0.3, 0.5, 40)

    # ---- every day: the flute takes the theme ----------------------------
    wk = c["worst"]
    Bf = (wk - ev) / 4.4
    waltz(sc, ev, Bf, 2, t_end=wk, acc_vel=40, bass_vel=50, strings=36)
    melody(sc, FLUTE, ev, Bf, 2, 40, t_end=wk)
    arp(sc, BOX, ["F5", "A5", "C6"], at("another plane"), wk, 0.12, 30, ring=2)

    # ---- worst day ---------------------------------------------------------
    sad, nxt, sm, did, rn = c["sad"], c["nxt"], c["smile"], c["did"], c["rain"]
    sc.chord(PIANO, ["D2", "D3"], wk, sad - wk + 0.3, 46)
    seq(sc, PIANO, wk + 0.4, [("F4", 0, 1), ("E4", 1, 1), ("D4", 2, 2), ("A3", 4, 2)], unit=0.6, vel=40)
    sc.note(STRINGS2, "D3", wk, sad - wk + 0.3, 30)
    pedal(sc, wk, sad)
    sc.chord(PIANO, ["A#1", "A#2", "F3", "D4"], sad, nxt - sad + 0.2, 44)
    sc.chord(STRINGS, ["A#2", "D4"], sad, nxt - sad + 0.3, 36)
    seq(sc, PIANO, sad + 0.5, [("F4", 0, 1), ("D4", 1, 2)], unit=0.55, vel=36)
    pedal(sc, sad, nxt)
    # "The next one said:" - a held breath
    sc.chord(TREM, ["C3", "F3", "G3"], nxt, sm - nxt + 0.1, 30)
    sc.ramp(TREM, 11, nxt, sm, 50, 100)
    sc.note(PIANO, "C2", nxt, sm - nxt + 0.2, 40)
    # "Smile for me." - the theme's first bar on the music box
    sc.chord(PIANO, ["F2", "C3", "A3"], sm, did - sm + 0.2, 42)
    seq(sc, BOX, sm + 0.05, [("F4", 0, 1), ("A4", 1, 1), ("C5", 2, 1), ("F5", 3, 2)], unit=0.36, vel=40)
    pedal(sc, sm, did)
    # "So I did." - warm
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "C4", "F4"], at("did") - 0.1, rn - at("did") + 0.3, 58)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4"], did, rn - did + 0.3, 44)
    sc.ramp(STRINGS, 11, did, at("did"), 60, 112)
    sc.note(STRINGS2, "A5", at("did"), rn - at("did") + 0.3, 30)
    glide_up(sc, CELESTA, at("did") + 0.1, ["A5", "C6", "F6"], 0.1, 40)
    pedal(sc, did, rn)
    sc.cc(STRINGS, 11, 100, rn + 0.4)

    # ---- seasons: one chord per word, then the build ---------------------
    sn, bd, bad, sg, ap, nothing = c["snow"], c["bday"], c["bad"], c["single"], c["aplane"], c["nothing"]
    segs = [(rn, "D2", ["D4", "F4", "A4"]), (sn, "A#1", ["D4", "F4", "A#4"]), (bd, "F2", ["F4", "A4", "C5"]),
            (bad, "C2", ["E4", "G4", "C5"])]
    Bs = 0.4
    for i, (ts, bass, tones) in enumerate(segs):
        te = segs[i + 1][0] if i + 1 < len(segs) else sg
        sc.note(PIANO, bass, ts, te - ts + 0.1, 54)
        sc.note(STRINGS, bass, ts, te - ts + 0.15, 44)
        sc.note(STRINGS, tones[-1], ts, te - ts + 0.15, 38)
        t = ts
        k = 0
        while t < te - 0.05:
            if k % 3:
                sc.chord(PIZZ, tones[:2], t, 0.2, 44)
            t += Bs
            k += 1
        arp(sc, BOX, tones + [up(tones[0])], ts, te, 0.1, 34, ring=2)
        pedal(sc, ts, te)
    # "Every single morning..." builds: Dm - Bb - C under a tremolo crescendo and a timpani roll
    build_segs = [(sg, "D2", ["D3", "A3", "F4"]), (sg + (ap - sg) / 3, "A#1", ["D3", "A#3", "F4"]),
                  (sg + 2 * (ap - sg) / 3, "C2", ["C3", "G3", "E4"])]
    for i, (ts, bass, tones) in enumerate(build_segs):
        te = build_segs[i + 1][0] if i + 1 < len(build_segs) else ap
        sc.note(PIANO, bass, ts, te - ts + 0.05, 56 + 6 * i)
        sc.chord(TREM, tones, ts, te - ts + 0.05, 42 + 6 * i)
        arp(sc, BOX, [up(x) for x in tones], ts, te, 0.09, 30 + 3 * i, ring=2)
    sc.ramp(TREM, 11, sg, ap, 40, 125)
    t = sg + 0.3
    while t < ap - 0.05:
        sc.note(TIMP, "C2", t, 0.1, 40 + int(60 * (t - sg) / (ap - sg)))
        t += 0.11
    sc.cc(TREM, 11, 0, ap + 0.05)
    # "...a plane." - F major, harp glissando, a long ring that stops dead for "nothing"
    sc.note(PIANO, "C2", ap, end("a plane") - ap + 0.1, 50)
    sc.chord(TREM, ["C3", "G3", "E4"], ap, end("a plane") - ap + 0.05, 40)
    ap = end("a plane") + 0.02
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "F4", "A4"], ap + 0.1, nothing - ap - 0.1, 70)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4", "C5"], ap + 0.1, nothing - ap - 0.15, 54)
    sc.note(STRINGS2, "F5", ap + 0.1, nothing - ap - 0.15, 38)
    sc.note(TIMP, "F2", ap + 0.1, 1.0, 80)
    harp_gliss(sc, ap + 0.1, "F3", n=17, step=0.05, vel=56)
    seq(sc, BOX, ap + 0.5, [("C6", 0, 1), ("A5", 1, 1), ("F5", 2, 2)], unit=0.3, vel=40)
    pedal(sc, ap, nothing - 0.1)

    # ---- nothing: it all stops -------------------------------------------
    wt, ss, sh, so = c["waited"], c["sunset"], c["shaking"], c["sorry"]
    sc.note(STRINGS2, "D2", nothing + 0.6, wt - nothing + 0.2, 26)
    sc.note(PIANO, "A4", at("nothing") + 0.1, 2.0, 34)
    sc.note(PIANO, "D3", at("nothing") + 0.1, 2.0, 28)
    # waiting: single notes, slow, the light crossing the sky
    for i, (n, dt) in enumerate((("F4", 0.2), ("E4", 0.95), ("D4", 1.7))):
        sc.note(PIANO, n, wt + dt, 1.6, 34)
    sc.note(STRINGS2, "A#2", wt, ss - wt + 0.2, 28)
    pedal(sc, wt, ss)
    # sunset: a fragile celesta, Bb to Gm
    sc.chord(PIANO, ["A#1", "F2", "D3"], ss, sh - ss, 36)
    sc.chord(STRINGS, ["A#2", "F3", "D4"], ss, sh - ss + 0.2, 32)
    t = ss + 0.4
    for i, n in enumerate(["F5", "D5", "C5", "A#4", "C5", "D5", "C5", "A4"]):
        sc.note(CELESTA, n, t, 0.8, 38)
        t += 0.42 + 0.06 * ((i * 7) % 3 - 1)   # not quite steady
    pedal(sc, ss, sh)
    sc.chord(PIANO, ["G1", "D2", "A#2"], sh, so - sh, 36)
    sc.chord(STRINGS, ["G2", "D3", "A#3"], sh, so - sh + 0.2, 30)
    sc.note(TREM, "D4", sh, so - sh + 0.2, 26)
    pedal(sc, sh, so)
    # "Sorry I'm late..." - the theme's first bar on solo piano, left on D minor
    e18 = c["eighteen"]
    Bp = 0.95
    sc.note(PIANO, "F2", so, 3 * Bp, 34)
    sc.chord(PIANO, ["A2", "C3"], so + Bp, 2 * Bp, 28)
    seq(sc, PIANO, so + 0.1, [("F4", 0, 1), ("A4", 1, 1), ("C5", 2, 1), ("F5", 3, 2), ("E5", 5, 2)], unit=Bp, vel=42)
    sc.chord(PIANO, ["D2", "A2", "F3"], so + 3 * Bp, e18 - so - 3 * Bp + 0.1, 32)
    sc.note(STRINGS2, "D3", so + 3 * Bp, e18 - so - 3 * Bp + 0.3, 26)
    pedal(sc, so, so + 3 * Bp)
    pedal(sc, so + 3 * Bp, e18)

    # ---- the twist ----------------------------------------------------------
    e80, mar, nev, ag, jl = c["eighty"], c["married"], c["never"], c["again"], c["justlike"]
    # "We were eighteen when it started." - the 1964 music box; strings rising
    melody(sc, BOX, e18 + 0.05, 0.6, 0, 42, t_end=e80)
    sc.chord(STRINGS, ["F2", "C3", "A3"], e18, e80 - e18 + 0.2, 34)
    sc.ramp(STRINGS, 11, e18, e80 + 0.6, 50, 110)
    # "We're eighty now." - the whole orchestra as the camera pulls back
    now = end("eighty now") + 0.03     # just after the word, as the pull-back gets going
    sc.chord(PIANO, ["C2", "G2", "E3"], e80, now - e80, 40)
    sc.chord(TREM, ["C3", "G3", "C4", "E4"], e80, now - e80 + 0.05, 46)
    sc.ramp(TREM, 11, e80, now, 50, 120)
    sc.cc(TREM, 11, 0, now + 0.1)
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "C4", "F4", "A4"], now, mar - now + 0.2, 76)
    sc.chord(STRINGS, ["F2", "C3", "F3", "A3", "C4", "F4"], now, mar - now + 0.4, 62)
    sc.chord(STRINGS2, ["A4", "C5", "F5"], now, mar - now + 0.4, 46)
    sc.note(TIMP, "F2", now, 1.4, 96)
    sc.note(TIMP, "C2", now + 0.5, 0.8, 60)
    harp_gliss(sc, now + 0.05, "F3", n=19, step=0.045, vel=62)
    pedal(sc, now, mar)
    # "Married fifty-nine years..." - the theme on strings and piano
    Bm = (jl - mar) / 9.0
    waltz(sc, mar, Bm, 0, t_end=jl, acc_ch=PIANO, bass_vel=50, acc_vel=34, strings=48)
    melody(sc, STRINGS2, mar, Bm, 0, 58, t_end=jl)
    melody(sc, PIANO, mar, Bm, 0, 46, t_end=jl)
    pedal(sc, mar, jl, 3 * Bm)
    # "...just like when we were eighteen." - the music box alone again
    sd = c["sends"]
    Bj = (sd - jl) / 6.2
    arp(sc, PIZZ, ["A4", "C5"], jl + Bj, sd, Bj * 3, 30)
    sc.note(PIANO, "F2", jl, sd - jl, 30)
    seq(sc, BOX, jl + 0.05, [("F5", 0, 2), ("E5", 2, 1), ("D5", 3, 1), ("C5", 4, 1), ("A#4", 5, 1)], unit=Bj,
        vel=38)
    pedal(sc, jl, sd)

    # ---- ending -------------------------------------------------------------
    tk, mk = c["took"], c["makeit"]
    Be = (tk - sd) / 12.0
    waltz(sc, sd, Be, 2, t_end=tk, acc_ch=PIANO, bass_vel=50, acc_vel=34, strings=46)
    melody(sc, STRINGS2, sd, Be, 2, 54, t_end=tk)
    melody(sc, BOX, sd, Be, 2, 36, t_end=tk)
    pedal(sc, sd, tk, 3 * Be)
    # "It took me sixty-two years..." - suspended, holding
    arrive = end("make it now") + 0.02    # resolve right after her last word, on her smile
    sc.chord(PIANO, ["C2", "G2", "A#2", "F3"], tk, arrive - tk, 46)
    sc.chord(TREM, ["C3", "F3", "G3", "A#3"], tk, arrive - tk + 0.05, 34)
    sc.ramp(TREM, 11, tk, arrive, 50, 100)
    sc.cc(TREM, 11, 0, arrive + 0.1)
    sc.note(STRINGS, "C2", tk, arrive - tk + 0.1, 46)
    pedal(sc, tk, arrive)
    # "...but mine make it now." - home: F major, harp, celesta; the theme's last phrase
    dur = c["duration"]
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "F4"], arrive, 2.2, 74)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4", "A4"], arrive, dur - arrive, 56)
    sc.ramp(STRINGS, 11, dur - 2.5, dur, 100, 20)
    sc.note(STRINGS2, "C5", arrive, dur - arrive, 40)
    sc.note(TIMP, "F2", arrive, 1.2, 84)
    harp_gliss(sc, arrive + 0.02, "F3", n=19, step=0.045, vel=60)
    glide_up(sc, CELESTA, arrive + 0.2, ["F5", "A5", "C6", "F6"], 0.09, 44)
    Bl = 0.55
    tl = arrive + 0.9
    melody(sc, BOX, tl, Bl, 3, 46)
    melody(sc, PIANO, tl, Bl, 3, 40)
    waltz(sc, tl, Bl, 3, acc_ch=PIANO, bass_vel=44, acc_vel=30)
    fin = tl + 6 * Bl
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "C4"], fin, dur - fin, 44)
    sc.note(BOX, "F6", fin + Bl, dur - fin - Bl, 40)
    sc.note(CELESTA, "A6", fin + Bl + 0.15, 2.0, 30)
    pedal(sc, tl, dur)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
