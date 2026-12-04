"""Compose the Part 5 (finale) score as MIDI, placed on the edit's cue times
(60 BPM, so one beat = one second, straight from part5/toon_edit.py's CUES).

  hook        Part 4's last chord (Bbmaj7#11) is still hanging over the empty
              seat... a riser on "because", and it lifts to F major on "right
              behind her"
  recap       Part 1's theme; D minor under "the night my dad got on a train";
              a tremolo and a low hit on "Seat fourteen."
  dawn        slow A minor piano; music box on the note ("Don't get on that
              train." - Part 4's motif); a celesta ping on the "M"; a low A
              on "So I went anyway."
  07:38       the clock: a hit, heartbeat timpani, a ticking pizzicato,
              rising tremolo; a celesta shimmer when the yellow scarf runs
              past; piano alone on "She never does."
  the tear    a driving ostinato from "So I tore my ticket" that lands on F
              major at the rip and C MAJOR when the doors shut (Part 4's doors
              landed on A minor: this time he is on the right side of them)
  she runs    Part 4's falling pizzicato run on "she ran"; on "This time, I
              knew where she was going" the same run goes UP
  bus stop    the storm piano (Dm Bb Gm A); everything drops on "no umbrella";
              strings build on "I just stood there in the rain"
  the umbrella   the build cuts out when the rain stops falling on her: a high
              C major string chord and celesta; the theme's first notes on
              "I think this is yours"; a swell on "It's you"; light pizzicato
              on "Hi. I'm Leo"; a music-box "M"; her dad's F major and celesta
              under his voice from Part 4
  last line   Part 1's theme one last time (Am F G...) and, for the first time
              in the series, it resolves: C major on "find out who", ringing
              under THE END

usage: python3 tools/compose_part5.py part5/toon_edit.py OUT.mid
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_part2 as CP2  # noqa: E402
from compose_part2 import Score, arp, nn, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM, chords, seq  # noqa: E402
from compose_part4 import theme  # noqa: E402

load_cues = CP2.load_cues


def run_notes(sc, t0, notes, step, v0, dv=-2):
    for i, n in enumerate(notes):
        sc.note(PIZZ, n, t0 + i * step, 0.3, v0 + dv * i)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    Q = 60 / 72.0
    E8 = Q / 2
    for ch in (STRINGS, STRINGS2, TREM):
        sc.cc(ch, 11, 100, 0)

    # ---- HOOK: "Seat fourteen was empty... because I was standing right behind her." ----
    bc, r0 = c["because"], c["recap"]
    sc.note(STRINGS, "A#1", 0.0, bc + 0.1, 54)
    sc.chord(STRINGS, ["F3", "A3", "D4"], 0.0, bc + 0.1, 42)
    sc.note(STRINGS2, "E5", 0.0, bc, 38)
    for i, n_ in enumerate(["A#2", "F3", "A3", "D4", "E4"]):
        sc.note(PIANO, n_, 0.05 + i * 0.28, bc - i * 0.28, 50 - 3 * i)
    sc.cc(PIANO, 64, 127, 0.02)
    sc.cc(PIANO, 64, 0, bc - 0.02)
    # "because..." - a riser
    hit = at("right behind her") + 0.15
    sc.chord(TREM, ["C4", "D4"], bc, hit - bc, 46)
    sc.ramp(TREM, 11, bc, hit, 35, 120)
    sc.cc(TREM, 11, 0, hit + 0.05)
    sc.note(STRINGS, "C2", bc, hit - bc + 0.1, 50)
    sc.note(TIMP, "C2", bc + 0.05, 0.6, 60)
    t = bc + 0.5
    while t < hit - 0.1:
        sc.note(TIMP, "C2", t, 0.1, 50 + int(50 * (t - bc) / (hit - bc)))
        t += 0.12
    # "...right behind her." - it lifts to F major
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "F4", "G4"], hit, r0 - hit + 0.3, 88)
    sc.note(TIMP, "F2", hit, 1.2, 108)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4"], hit, r0 - hit + 0.2, 66)
    sc.chord(STRINGS2, ["A4", "C5", "F5"], hit, r0 - hit + 0.1, 60)
    for i, n_ in enumerate(["C6", "F6", "A6", "C7", "F7"]):
        sc.note(CELESTA, n_, hit + 0.05 + i * 0.1, 1.4, 62 - 3 * i)
    sc.cc(PIANO, 64, 127, hit + 0.01)
    sc.cc(PIANO, 64, 0, r0 - 0.05)

    # ---- RECAP: Part 1's theme ----------------------------------------------------
    rd, rn, rt, rs, ff = c["r_dad"], c["r_never"], c["r_today"], c["r_s14"], c["fifty"]
    theme(sc, r0, rd, box_vel=44, mel_vel=46, str_vel=44)
    # "...the night my dad got on a train..." - D minor, Part 4's station
    chords(sc, [(rd, "D2", ["D3", "F3", "A3", "D4"]), (rd + (rn - rd) / 2, "A#1", ["A#2", "D3", "F3", "A#3"])], rn,
           bass_vel=56, chord_vel=34)
    sc.note(CELESTA, "A5", at("my dad") + 0.1, 1.2, 44)
    # "...and never came back." - drops to a low D and one high A
    sc.note(STRINGS, "D1", rn, rt - rn + 0.2, 50)
    sc.note(STRINGS2, "A5", rn + 0.2, rt - rn, 32)
    sc.note(PIANO, "D1", rn + 0.05, rt - rn, 60)
    # "And today, I had a ticket." - tremolo; "Seat fourteen." - a low hit
    sc.chord(TREM, ["E4", "F4"], rt, rs - rt + 0.1, 44)
    sc.ramp(TREM, 11, rt, rs, 40, 105)
    sc.cc(TREM, 11, 0, rs + 0.15)
    sc.note(STRINGS, "A1", rt, rs - rt + 0.1, 46)
    sc.note(PIANO, "A1", at("ticket") + 0.05, 1.2, 54)
    s14 = at("Seat fourteen", 1)
    sc.chord(PIANO, ["A0", "A1", "E2", "A2"], s14, ff - s14, 90)
    sc.note(TIMP, "A1", s14, 1.2, 112)
    sc.note(STRINGS2, "E6", s14 + 0.2, ff - s14, 34)
    sc.cc(PIANO, 64, 127, s14 + 0.01)
    sc.cc(PIANO, 64, 0, ff - 0.05)

    # ---- DAWN: "Six fifty this morning. Her umbrella was on the bench... with a note." --
    sc.cc(TREM, 11, 100, ff)
    nt, dn, nm, lt, so, an, ck = (c["note"], c["dont"], c["name"], c["letter"], c["sorry"], c["anyway"],
                                  c["clock"])
    chords(sc, [(ff, "A1", ["A3", "B3", "C4", "E4"]), (ff + (nt - ff) * 0.55, "F1", ["F3", "A3", "C4", "E4"])], dn,
           strings=False, arp_step=E8 * 1.5, arp_vel=34, bass_vel=50)
    sc.note(STRINGS, "A2", ff, nt - ff + 0.2, 36)
    sc.note(STRINGS2, "E5", ff + 0.6, dn - ff, 28)
    seq(sc, BOX, at("with a note") + 0.15, [("E6", 0, 0.8, 50), ("C6", 0.25, 1.0, 44)])
    # "Don't get on that train." - Part 4's music-box motif
    sc.chord(STRINGS, ["D2", "A2", "F3"], dn, nm - dn + 0.2, 40)
    sc.note(PIANO, "D2", dn + 0.02, nm - dn, 50)
    seq(sc, BOX, at("Don't get on") + 0.1, [("C6", 0, 0.6, 54), ("B5", 0.3, 0.6, 50), ("A5", 0.6, 1.2, 54)])
    # "I didn't even know her name. Just one letter. M."
    chords(sc, [(nm, "F1", ["F3", "A3", "C4", "E4"]), (lt, "C2", ["E3", "G3", "C4", "D4"])], so, bass_vel=46,
           chord_vel=30)
    m = at("M")
    sc.chord(BOX, ["A5", "C6", "E6"], m - 0.03, 1.8, 62)
    sc.note(CELESTA, "A6", m - 0.03, 1.5, 52)
    # "I thought she just felt sorry for me. So I went anyway."
    chords(sc, [(so, "D2", ["D3", "F3", "A3", "C4"]), (an, "A#1", ["A#2", "D3", "F3", "A3"])], end("anyway") + 0.05,
           bass_vel=50, chord_vel=32)
    aw = end("anyway") + 0.05
    sc.chord(PIANO, ["E1", "E2", "B2", "E3"], aw, ck - aw + 0.1, 70)
    sc.note(TIMP, "E2", aw, 1.0, 84)
    sc.chord(STRINGS, ["E2", "B2"], aw, ck - aw + 0.2, 50)

    # ---- 07:38 ------------------------------------------------------------------------
    op, al, hd, sf, se, tr = c["open"], c["almost"], c["heard"], c["scarf"], c["see"], c["tore"]
    clunk = ck + 0.45
    sc.chord(PIANO, ["A0", "A1", "E2"], clunk, 1.6, 84)
    sc.note(TIMP, "A1", clunk, 1.0, 104)
    sc.note(STRINGS, "A1", ck, hd - ck + 0.2, 52)
    t, k = clunk + 0.7, 0
    while t < hd - 0.1:   # heartbeat
        sc.note(TIMP, "A1", t, 0.2, 66 + k * 3)
        sc.note(TIMP, "A1", t + 0.22, 0.2, 50 + k * 3)
        t += max(0.6, 0.9 - k * 0.06)
        k += 1
    j = 0
    t = clunk + 0.5
    while t < hd:         # tick... tock
        sc.note(PIZZ, "E5" if j % 2 == 0 else "A4", t, 0.15, 40 if j % 2 == 0 else 32)
        t += 0.5
        j += 1
    sc.chord(TREM, ["E4", "F4"], op, hd - op, 44)
    sc.ramp(TREM, 11, op, hd, 40, 118)
    sc.cc(TREM, 11, 0, hd + 0.05)
    sc.note(STRINGS2, "E5", al, hd - al, 40)
    sc.note(STRINGS2, "F5", at("almost got on") + 0.2, hd - at("almost got on") - 0.2, 44)
    # "Then I heard someone running." - footsteps in the pizzicato
    sc.cc(TREM, 11, 100, hd + 0.1)
    run_notes(sc, at("running") - 0.1, ["A4", "C5", "A4", "D5", "A4", "E5"], 0.16, 46, 2)
    sc.note(STRINGS, "A1", hd, sf - hd, 46)
    sc.note(STRINGS2, "E5", hd, sf - hd, 36)
    # "A yellow scarf ran right past me." - her shimmer
    sc.chord(STRINGS2, ["C5", "E5", "A5"], sf, se - sf + 0.1, 48)
    sc.chord(STRINGS, ["F2", "C3", "A3"], sf, se - sf + 0.1, 46)
    for i, n_ in enumerate(["E5", "A5", "C6", "E6", "A6", "C7", "E7"]):
        sc.note(CELESTA, n_, sf + 0.1 + i * 0.07, 1.0, 58 - 2 * i)
    sc.chord(PIANO, ["F2", "C3", "G3", "A3", "E4"], sf + 0.05, se - sf, 48)
    pedal(sc, sf, se)
    # "She didn't see me. She never does." - piano alone
    nd = at("never does")
    sc.chord(PIANO, ["F2", "C3", "E3", "A3"], se + 0.05, nd - se, 40)
    sc.note(PIANO, "E5", se + 0.4, 1.0, 36)
    sc.note(PIANO, "C5", se + 1.0, 0.8, 32)
    sc.chord(PIANO, ["D2", "A2", "F3"], nd, tr - nd + 0.1, 40)
    sc.note(PIANO, "A4", nd + 0.3, tr - nd, 32)
    pedal(sc, se, tr)

    # ---- THE TEAR: "So I tore my ticket in half. The doors closed..." -----------------
    tear, shut, cl, st, bf, rn2, yr, kn, bk = (c["tear"], c["shut"], c["closed"], c["steps"], c["before"],
                                               c["ran"], c["year"], c["knew"], c["back"])
    drive = [(tr, "A1", ["A3", "C4", "E4", "A4"]), (tear, "F1", ["F3", "A3", "C4", "F4"]),
             (cl, "G1", ["G3", "B3", "D4", "G4"])]
    for i, (t0, bass, tones) in enumerate(drive):
        t1 = drive[i + 1][0] if i + 1 < len(drive) else shut
        sc.note(PIANO, bass, t0, t1 - t0 + 0.05, 64 + 6 * i)
        sc.note(PIANO, nn(bass) + 12, t0, t1 - t0 + 0.05, 58 + 6 * i)
        arp(sc, PIANO, tones, t0, t1, E8 / 2, 44 + 5 * i, ring=1.0)
        sc.chord(STRINGS, [nn(bass) + 12, tones[1], tones[3]], t0, t1 - t0 + 0.05, 56 + 8 * i)
        sc.note(STRINGS2, nn(tones[3]) + 12, t0, t1 - t0 + 0.05, 52 + 8 * i)
        x = t0
        while x < t1 - 0.05:
            sc.note(PIZZ, nn(bass) + 24, x, 0.12, 50 + 5 * i)
            x += E8 / 2
    sc.ramp(STRINGS, 11, tr, shut, 80, 127)
    sc.ramp(STRINGS2, 11, tr, shut, 70, 127)
    # the rip: F major
    sc.chord(PIANO, ["F1", "F2", "C3", "F3"], tear, 0.8, 92)
    sc.note(TIMP, "F2", tear, 0.8, 104)
    for i, n_ in enumerate(["F6", "A6", "C7"]):
        sc.note(CELESTA, n_, tear + 0.05 + i * 0.08, 0.9, 56)
    t = cl + 0.15
    while t < shut - 0.08:   # timpani roll into the doors
        sc.note(TIMP, "G2", t, 0.1, 70 + int(40 * (t - cl) / (shut - cl)))
        t += 0.1
    # the doors shut... and he's on the platform: C MAJOR
    sc.chord(PIANO, ["C1", "C2", "G2", "C3", "E3", "G3"], shut, 1.6, 94)
    sc.note(TIMP, "C2", shut, 1.2, 112)
    sc.cc(STRINGS, 11, 100, shut + 0.05)
    sc.cc(STRINGS2, 11, 100, shut + 0.05)
    sc.chord(STRINGS, ["C2", "G2", "E3", "C4"], shut, bf - shut + 0.2, 66)
    sc.chord(STRINGS2, ["E4", "G4", "C5", "E5"], shut + 0.05, bf - shut, 56)
    for i, n_ in enumerate(["C6", "E6", "G6", "C7"]):
        sc.note(CELESTA, n_, at("three steps") + 0.1 + i * 0.12, 1.4, 54 - 3 * i)
    sc.cc(PIANO, 64, 127, shut + 0.01)
    sc.cc(PIANO, 64, 0, bf - 0.05)
    # "But before I could say a word..." - suspended
    sc.chord(STRINGS, ["D2", "A2"], bf, rn2 - bf + 0.1, 50)
    sc.chord(STRINGS2, ["D4", "G4", "A4"], bf, rn2 - bf, 44)
    sc.chord(TREM, ["G4", "A4"], at("say a word"), rn2 - at("say a word"), 40)
    sc.ramp(TREM, 11, at("say a word"), rn2, 40, 110)
    sc.cc(TREM, 11, 0, rn2 + 0.1)
    sc.chord(PIANO, ["D2", "A2", "D3", "G3"], bf + 0.05, rn2 - bf, 44)
    # "...she ran." - Part 4's run, going down
    run_notes(sc, at("she ran") + 0.1, ["A5", "F5", "E5", "D5", "C5", "A4", "F4", "D4"], 0.09, 58)
    sc.cc(TREM, 11, 100, rn2 + 0.2)
    chords(sc, [(rn2, "D2", ["D3", "A3", "D4", "F4"])], yr, bass_vel=58, chord_vel=38, arp_step=E8 / 2,
           arp_vel=38)
    # "Just like a year ago." - the past: a hollow D and the falling music box
    sc.note(STRINGS, "D1", yr, kn - yr + 0.1, 46)
    sc.note(STRINGS2, "A4", yr, kn - yr, 30)
    seq(sc, BOX, yr + 0.3, [("F6", 0, 0.8, 50), ("E6", 0.3, 0.8, 46), ("D6", 0.6, 0.8, 46), ("A5", 0.95, 1.2, 48)])
    # "This time, I knew where she was going." - the run goes UP; strings lift into her side
    run_notes(sc, at("knew") + 0.05, ["D4", "F4", "A4", "C5", "D5", "F5", "A5", "D6"], 0.09, 44, 3)
    sc.chord(PIANO, ["A#1", "A#2", "F3", "D4"], kn + 0.05, at("going") - kn, 52)
    sc.chord(STRINGS, ["A#1", "F2", "D3"], kn, bk - kn + 0.1, 50)
    sc.cc(STRINGS2, 11, 40, kn)
    sc.ramp(STRINGS2, 11, kn, bk, 40, 115)
    sc.chord(STRINGS2, ["D4", "F4", "A#4"], kn, at("going") - kn, 50)
    sc.chord(STRINGS2, ["C#4", "E4", "A4"], at("going"), bk - at("going") + 0.05, 56)
    sc.chord(PIANO, ["A1", "A2", "E3", "C#4"], at("going"), bk - at("going"), 56)
    pedal(sc, kn, bk)

    # ---- HER SIDE: the bus stop ----------------------------------------------------------
    sc.cc(STRINGS2, 11, 100, bk + 0.05)
    fs, bs, dd, sd, lk, sp = c["first"], c["bus"], c["didnt"], c["stood"], c["like"], c["stopped"]
    chords(sc, [(bk, "D2", ["D3", "F3", "A3"]), (bk + (fs - bk) / 2, "A#1", ["A#2", "D3", "F3"])], fs,
           bass_vel=54, chord_vel=32, arp_step=E8, arp_vel=32)
    seq(sc, PIANO, 0, [("A4", bk + 0.3, 0.8, 40), ("F4", bk + 1.0, 0.6, 36), ("D5", bk + 1.5, 0.8, 38)])
    # "For the first time... there was no umbrella on the bench." - it all drops away;
    # the theme on a music box, and it stops
    sc.note(STRINGS2, "A5", fs, bs - fs, 28)
    sc.note(STRINGS, "D2", fs, bs - fs + 0.1, 38)
    seq(sc, BOX, fs + 0.3, [("E5", 0, 1.5, 44), ("F5", 1.5, 0.5, 40), ("A5", 2, 1.6, 44)], unit=0.4)
    nu = at("no umbrella")
    sc.note(PIANO, "D1", nu, bs - nu, 56)
    sc.note(PIANO, "D2", nu, bs - nu, 44)
    # "Bus fourteen came. I didn't get on."
    chords(sc, [(bs, "G1", ["G2", "A#2", "D3", "G3"]), (dd, "A1", ["A2", "C#3", "E3", "A3"])], sd, bass_vel=56,
           chord_vel=36)
    sc.note(TIMP, "A1", at("didn't get on") + 0.05, 0.9, 70)
    # "I just stood there in the rain... like he did, a year ago." - strings build
    sc.cc(STRINGS2, 11, 40, sd)
    sc.ramp(STRINGS2, 11, sd, sp, 40, 120)
    sc.ramp(STRINGS, 11, sd, sp, 70, 120)
    sc.chord(STRINGS2, ["D4", "F4", "A4", "D5"], sd, lk - sd + 0.05, 56)
    sc.chord(STRINGS2, ["D4", "G4", "A#4", "D5"], lk, sp - lk, 62)
    sc.chord(STRINGS, ["D2", "A2"], sd, lk - sd, 54)
    sc.chord(STRINGS, ["G1", "D2"], lk, sp - lk, 58)
    chords(sc, [(sd, "D2", ["D3", "A3", "D4", "F4"]), (lk, "G1", ["G2", "D3", "A#3", "D4"]),
                (at("a year ago", 2) - 0.1, "A1", ["A2", "E3", "A3", "C#4"])], sp, strings=False,
           arp_step=E8 / 2, arp_vel=40, bass_vel=58)
    t = at("a year ago", 2)
    while t < sp - 0.1:
        sc.note(TIMP, "A1", t, 0.1, 60 + int(40 * (t - at("a year ago", 2)) / max(0.1, sp - at("a year ago", 2))))
        t += 0.11

    # ---- THE UMBRELLA ---------------------------------------------------------------------
    hv, yo, you, hi, my, mm, dad, ev, ts, ec, dur = (c["held"], c["yours"], c["you"], c["hi"], c["maya"], c["m"],
                                                    c["dad"], c["every"], c["this"], c["endcard"], c["duration"])
    sc.cc(STRINGS, 11, 100, sp)
    sc.cc(STRINGS2, 11, 100, sp)
    # "And then the rain stopped falling on me." - the build cuts; a high C major and celesta
    sc.chord(STRINGS2, ["C5", "E5", "G5", "D6"], hv, yo - hv + 0.3, 40)
    sc.note(STRINGS, "C2", hv + 0.2, yo - hv + 0.2, 36)
    for i, n_ in enumerate(["G6", "C7", "D7", "E7", "G7"]):
        sc.note(CELESTA, n_, hv + 0.05 + i * 0.11, 1.6, 52 - 3 * i)
    sc.chord(PIANO, ["C3", "G3", "D4", "E4"], at("falling on me") + 0.1, yo - at("falling on me"), 36)
    pedal(sc, hv, yo)
    # "I think this is yours." - the theme's first notes, tenderly, in F
    sc.chord(STRINGS, ["F2", "C3", "A3"], yo, you - yo + 0.2, 42)
    sc.chord(PIANO, ["F2", "C3", "A3"], yo + 0.05, you - yo, 38)
    seq(sc, PIANO, at("yours") + 0.15, [("E5", 0, 0.5, 44), ("F5", 0.45, 0.2, 40), ("A5", 0.65, 0.9, 46)])
    pedal(sc, yo, you)
    # "It's you." - a swell
    sc.chord(STRINGS, ["C2", "G2", "E3", "C4"], you, hi - you + 0.2, 54)
    sc.chord(STRINGS2, ["E4", "G4", "C5"], you, hi - you + 0.1, 50)
    sc.cc(STRINGS2, 11, 50, you)
    sc.ramp(STRINGS2, 11, you, you + 0.9, 50, 115)
    sc.chord(PIANO, ["C2", "G2", "E3", "G3", "C4"], you + 0.05, hi - you, 50)
    sc.note(TIMP, "C2", you + 0.05, 1.0, 58)
    pedal(sc, you, hi)
    # "Hi. I'm Leo." - light pizzicato; "I'm Maya." - warm
    sc.cc(STRINGS2, 11, 100, hi)
    sc.chord(STRINGS, ["F2", "C3", "A3"], hi, my - hi + 0.1, 42)
    run_notes(sc, at("I'm Leo") - 0.05, ["C5", "F5", "A5", "C6"], 0.12, 44, 1)
    sc.chord(PIANO, ["F2", "C3", "A3"], hi + 0.05, my - hi, 34)
    sc.chord(STRINGS, ["A1", "E2", "C3"], my, mm - my + 0.1, 44)
    sc.chord(STRINGS2, ["E4", "A4", "C5"], my, mm - my, 40)
    sc.chord(PIANO, ["A1", "E2", "C3", "E3", "B3"], my + 0.05, mm - my, 40)
    pedal(sc, hi, mm)
    # "M..." - the music-box M from Part 4, this time in major
    m2 = at("M", 1)
    sc.chord(BOX, ["C6", "E6", "A6"], m2, 1.6, 60)
    sc.note(CELESTA, "E7", m2 + 0.1, 1.4, 46)
    sc.chord(STRINGS, ["F2", "C3", "A3"], mm, dad - mm + 0.1, 40)
    # her dad, from Part 4: "Keep it dry for me, kiddo." - his F major and celesta, very soft
    sc.chord(STRINGS2, ["F3", "C4", "A4"], dad - 0.3, ev - dad + 0.3, 40)
    sc.note(STRINGS, "F2", dad - 0.3, ev - dad + 0.4, 40)
    arp(sc, PIANO, ["F3", "A3", "C4", "F4"], dad - 0.2, ev - 0.1, E8, 28, ring=1.5)
    for i, n_ in enumerate(["C6", "F6", "A6", "C7"]):
        sc.note(CELESTA, n_, dad + 1.9 + i * 0.13, 1.4, 42 - 2 * i)
    pedal(sc, dad - 0.2, ev)

    # ---- LAST LINE: Part 1's theme... and it resolves --------------------------------------
    sl = at("someone left me")
    tt = at("This time", 1)
    sy = at("stayed")
    who = at("who")
    last = [(ev, "A1", ["A3", "C4", "E4"]), (sl, "F1", ["F3", "A3", "C4"]), (tt, "G1", ["G3", "B3", "D4"]),
            (sy, "G1", ["G3", "C4", "D4"]), (who, "C2", ["G3", "C4", "E4"])]
    for i, (t0, bass, tones) in enumerate(last):
        t1 = last[i + 1][0] if i + 1 < len(last) else dur
        sc.note(PIANO, bass, t0, t1 - t0 + 0.1, 52 + 3 * i)
        sc.note(PIANO, nn(bass) + 12, t0, t1 - t0 + 0.1, 44 + 3 * i)
        sc.note(STRINGS, bass, t0, t1 - t0 + 0.15, 50 + 4 * i)
        sc.chord(STRINGS, [nn(bass) + 12, tones[1]], t0, t1 - t0 + 0.15, 42 + 4 * i)
        sc.chord(STRINGS2, [nn(x) + 12 for x in tones], t0, t1 - t0 + 0.1, 40 + 4 * i)
        if i < 4:
            arp(sc, BOX, [nn(x) + 12 for x in tones] + [nn(tones[1]) + 12], t0, t1, E8 / 2, 38, ring=1.5)
        pedal(sc, t0, t1)
    sc.ramp(STRINGS, 11, ev, who, 80, 120)
    sc.ramp(STRINGS2, 11, ev, who, 70, 120)
    seq(sc, PIANO, 0, [("E5", ev + 0.05, 0.6, 46), ("F5", ev + 0.65, 0.25, 42), ("A5", ev + 0.9, sl - ev - 0.9, 48),
                       ("G5", sl + 0.05, 0.8, 46), ("E5", sl + 0.85, 0.5, 42), ("D5", sl + 1.35, tt - sl - 1.35, 44),
                       ("D5", tt + 0.05, 0.8, 44), ("B4", tt + 0.85, sy - tt - 0.85, 42),
                       ("C5", sy + 0.05, who - sy - 0.05, 44), ("B4", who - 0.3, 0.3, 40)])
    # "...find out who." - C major, at last
    sc.chord(PIANO, ["C1", "C2", "G2", "C3", "E3", "G3", "C4", "E5"], who + 0.02, dur - who, 66)
    sc.note(TIMP, "C2", who + 0.02, 1.4, 70)
    sc.chord(STRINGS2, ["E5", "G5", "C6"], who, dur - who, 52)
    for i, n_ in enumerate(["G6", "C7", "E7", "G7"]):
        sc.note(CELESTA, n_, who + 0.1 + i * 0.14, 2.0, 50 - 3 * i)
    sc.ramp(STRINGS, 11, ec + 1.5, dur, 120, 30)
    sc.ramp(STRINGS2, 11, ec + 1.5, dur, 120, 30)
    # THE END: the music box finishes the melody the whole series left hanging
    seq(sc, BOX, ec + 0.7, [("E6", 0, 1.0, 50), ("D6", 0.9, 1.0, 46), ("C6", 1.8, 2.4, 52)])
    sc.note(BOX, "G5", ec + 2.5, 2.0, 36)
    length = sc.save(path)
    print("saved", path, "length", round(length, 2), "s")


if __name__ == "__main__":
    cues, ns = load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
