"""Compose the Part 3 score as MIDI, placed on the edit's cue times (60 BPM,
so one beat = one second, straight from part3/toon_edit.py's CUES).

  hook        low drone + a rising string harmonic while the mug falls in slow
              motion; a hit on the smash; a minor music-box motif ("no idea")
  recap       Part 1's theme on music box + strings, riser into NOW
  1 year ago  D minor piano in the storm (Dm Bb Gm A), a stinger when bus 14
              splashes him; a warm F major swell + celesta when someone holds
              an umbrella over him; a playful pizzicato run when she runs off
              laughing; a music-box ping on the carved "M"
  waiting     a patient A minor ostinato (the days at the stop); lighter, with
              pizzicato, when he takes the cafe job; one held note on "waited"
  this autumn Part 1's theme returns and builds (arps speed up, strings swell)
  twist       full F major hit on "It was never my umbrella", landing on C on
              "...hers"; soft piano under Maya; a warm chord + music box on "Leo"
  cliffhanger drop to a low drone; tremolo strings on the ticket; an
              unresolved Bbmaj7#11 under the end card (to be continued)

usage: python3 tools/compose_part3.py part3/toon_edit.py OUT.mid
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_part2 as CP2  # noqa: E402
from compose_part2 import Score, arp, nn, pedal  # noqa: E402

PIANO, BOX, CELESTA, PIZZ, STRINGS, STRINGS2, TIMP, TREM = 0, 1, 2, 3, 4, 5, 6, 7
CP2.PROGRAMS.update({TIMP: 47, TREM: 44})       # + timpani, tremolo strings
load_cues = CP2.load_cues


def seq(sc, ch, t0, notes, unit=1.0, vel=50):
    """notes: [(name, beat, beats[, vel])] placed from t0, `unit` seconds per beat"""
    for x in notes:
        n, b, d = x[:3]
        sc.note(ch, n, t0 + b * unit, d * unit * 0.97, x[3] if len(x) > 3 else vel)


def chords(sc, segs, t_end, bass_vel=58, chord_vel=38, strings=True, arp_step=None, arp_vel=40):
    """segs: [(t, bass, [chord tones])]; each lasts until the next (or t_end)"""
    for i, (t0, bass, tones) in enumerate(segs):
        t1 = segs[i + 1][0] if i + 1 < len(segs) else t_end
        sc.note(PIANO, bass, t0, t1 - t0 + 0.1, bass_vel)
        if arp_step:
            arp(sc, PIANO, tones, t0, t1, arp_step, arp_vel, ring=2.0)
        else:
            sc.chord(PIANO, tones, t0 + 0.25, t1 - t0 - 0.2, chord_vel)
        if strings:
            sc.note(STRINGS, bass, t0, t1 - t0 + 0.15, 40)
            sc.note(STRINGS, tones[-1], t0, t1 - t0 + 0.15, 32)
        pedal(sc, t0, t1)


def build(c, ns, path):
    at = ns["at"]
    sc = Score()
    Q = 60 / 72.0
    E8 = Q / 2
    for ch in (STRINGS, STRINGS2, TREM):
        sc.cc(ch, 11, 100, 0)

    # ---- HOOK: the mug falls in slow motion, smashes, freezes ---------------
    cr, ni, r0 = c["crash"], c["no_idea"], c["recap"]
    sc.note(STRINGS, "A1", 0.0, r0 + 0.3, 52)
    sc.note(STRINGS, "E2", 0.0, r0 + 0.3, 44)
    sc.note(STRINGS2, "E6", 0.0, cr + 0.05, 60)
    sc.note(STRINGS2, "D#6", 0.0, cr + 0.05, 40)
    sc.ramp(STRINGS2, 11, 0.0, cr, 25, 120, steps=30)
    sc.cc(STRINGS2, 11, 100, cr + 0.1)
    sc.chord(PIANO, ["A0", "A1", "E2", "A2"], cr, 2.2, 96)
    sc.note(TIMP, "A2", cr, 1.6, 120)
    sc.cc(PIANO, 64, 127, cr + 0.01)
    sc.cc(PIANO, 64, 0, r0 - 0.05)
    # "She has no idea." - a minor music-box motif in the lightning
    seq(sc, BOX, ni + 0.1, [("E6", 0, 1, 70), ("C6", 0.32, 1, 62), ("A5", 0.64, 1.4, 66),
                            ("B5", 1.15, 0.6, 54)])
    sc.chord(STRINGS2, ["A3", "C4", "E4"], ni, r0 - ni + 0.3, 42)

    # ---- RECAP: Part 1's theme ---------------------------------------------
    r1 = c["now"]
    prog = [("A2", ["A4", "C5", "E5", "C5"]), ("F2", ["F4", "A4", "C5", "A4"]),
            ("C3", ["G4", "C5", "E5", "C5"]), ("G2", ["G4", "B4", "D5", "B4"])]
    seg = (r1 - r0) / 4
    melody = [[("E5", 0, 1.5), ("F5", 1.5, 0.5), ("A5", 2, 2)], [("G5", 0, 2), ("E5", 2, 1), ("D5", 3, 1)],
              [("C5", 0, 1.5), ("D5", 1.5, 0.5), ("E5", 2, 2)], [("D5", 0, 3), ("B4", 3, 1)]]
    for k, (bass, tones) in enumerate(prog):
        t0 = r0 + k * seg
        sc.note(STRINGS, bass, t0, seg + 0.3, 44)
        sc.note(STRINGS, tones[0][:-1] + "3", t0, seg + 0.3, 36)
        arp(sc, BOX, tones, t0, t0 + seg, seg / 8, 44, ring=2)
        seq(sc, PIANO, t0, melody[k], unit=seg / 4, vel=48)
    pedal(sc, r0, r1, seg)
    sc.cc(STRINGS2, 11, 20, r1 - 1.6)
    sc.ramp(STRINGS2, 11, r1 - 1.6, r1, 20, 110)
    sc.chord(STRINGS2, ["E3", "B3", "E4"], r1 - 1.6, 1.7, 70)

    # ---- NOW: "But this didn't start with me." -----------------------------
    sc.cc(STRINGS2, 11, 100, r1 + 0.05)
    sc.chord(STRINGS, ["A2", "E3"], r1, c["ago"] - r1, 42)
    sc.chord(STRINGS2, ["B3", "E4"], r1, c["ago"] - r1 - 0.3, 34)
    seq(sc, PIANO, r1 + 0.2, [("E5", 0, 1.2, 42), ("B4", 0.9, 1.0, 36)])
    pedal(sc, r1, c["ago"])

    # ---- 1 YEAR AGO: the storm (D minor) -----------------------------------
    ago, bus = c["ago"], c["bus"]
    hit = at("didn't even stop") + 0.07          # the bus hits the puddle
    chords(sc, [(ago + 0.6, "D2", ["D3", "F3", "A3"]), (c["worst"], "A#1", ["A#2", "D3", "F3"]),
                (c["city"], "G1", ["G2", "A#2", "D3"]), (c["soaked"], "A1", ["A2", "C#3", "E3"]),
                (bus, "D2", ["D3", "F3", "A3"])], c["someone"], bass_vel=62, chord_vel=36)
    seq(sc, PIANO, 0, [("A4", c["worst"] + 0.25, 0.8, 46), ("F4", c["worst"] + 0.9, 0.6, 40),
                       ("D5", c["city"] + 0.2, 0.7, 44), ("C#5", c["soaked"] + 0.15, 0.8, 42),
                       ("E4", c["soaked"] + 0.6, 0.5, 36)])
    sc.chord(PIANO, ["D1", "A1", "D2"], hit, 1.4, 92)
    sc.note(TIMP, "D2", hit, 1.2, 112)

    # someone holds an umbrella over him: warm F major swell + celesta
    held = at("held")
    sc.cc(STRINGS2, 11, 20, held - 0.7)
    sc.ramp(STRINGS2, 11, held - 0.7, held + 1.2, 20, 112)
    sc.chord(STRINGS2, ["F3", "C4", "A4"], held - 0.7, c["girl"] - held + 0.9, 66)
    sc.chord(STRINGS, ["F2", "C3"], held - 0.2, c["girl"] - held + 0.4, 50)
    for i, n in enumerate(["C6", "F6", "A6", "C7", "F7"]):
        sc.note(CELESTA, n, held + 0.05 + i * 0.11, 1.6, 66 - i * 4)
    chords(sc, [(held, "F2", ["F3", "C4", "F4", "A4"]), (c["girl"], "C2", ["E3", "C4", "G4", "C5"]),
                (c["girl"] + (c["pushed"] - c["girl"]) / 2, "D2", ["D3", "A3", "D4", "F4"]),
                (c["pushed"], "A#1", ["A#2", "F3", "A#3", "D4"])], c["ran"], strings=False,
           arp_step=E8, arp_vel=40)
    seq(sc, BOX, c["girl"] + 0.1, [("A5", 0, 1.0, 50), ("G5", 1.0, 0.5, 46), ("F5", 1.5, 0.5, 46),
                                   ("E5", 2.0, 1.5, 50), ("D5", 3.6, 1.0, 44), ("F5", 4.6, 1.2, 48)], unit=Q)
    sc.note(STRINGS, "F2", c["girl"], c["ran"] - c["girl"], 44)
    # "...and ran off, laughing, into the rain." - a playful run
    ro = at("ran off")
    for i, n in enumerate(["F4", "G4", "A4", "C5", "D5", "F5", "A5"]):
        sc.note(PIZZ, n, ro + i * 0.085, 0.3, 50 + 2 * i)
    lg = at("laughing")
    for i in range(8):
        sc.note(CELESTA, "C6" if i % 2 == 0 else "D6", lg + i * 0.065, 0.12, 54 - 2 * i)
    for i, n in enumerate(["F6", "D6", "C6", "A5", "G5", "F5"]):
        sc.note(BOX, n, at("into the rain") + i * 0.1, 0.8, 50 - 3 * i)
    chords(sc, [(ro, "F2", ["F3", "A3", "C4", "F4"])], c["never"], strings=False, arp_step=E8 / 1.5, arp_vel=38)

    # "I never saw her face." ... the scarf ... "M."
    chords(sc, [(c["never"], "D2", ["D3", "A3", "E4", "F4"]), (c["scarf"], "A#1", ["A#2", "F3", "D4"]),
                (c["letter"], "G1", ["G2", "D3", "A#3"]), (at("M") - 0.05, "A1", ["A2", "E3", "A3", "C#4"])],
           c["came"], bass_vel=54, chord_vel=32)
    seq(sc, PIANO, 0, [("A4", c["never"] + 0.4, 1.0, 40), ("F4", c["never"] + 1.2, 0.8, 36),
                       ("D5", c["scarf"] + 0.3, 1.2, 40), ("A#4", c["letter"] + 0.4, 1.4, 36)])
    m = at("M")
    sc.chord(BOX, ["A5", "D6", "F6"], m - 0.05, 2.0, 66)
    sc.note(CELESTA, "A6", m - 0.05, 1.6, 56)

    # ---- WAITING: a patient ostinato ---------------------------------------
    ca, nd, job, wt, mo = c["came"], c["never_did"], c["job"], c["waited"], c["months"]
    half = (nd - ca) / 2
    chords(sc, [(ca, "A1", ["A3", "E4", "A4", "C5"]), (ca + half, "F1", ["F3", "C4", "F4", "A4"])], nd,
           strings=False, arp_step=E8 / 1.5, arp_vel=38)
    sc.note(STRINGS, "A2", ca, nd - ca, 40)
    # "She never did." - everything stops but a low D and a high A
    sc.note(PIANO, "D2", nd, job - nd, 56)
    sc.note(PIANO, "A5", nd + 0.35, job - nd - 0.3, 38)
    sc.note(STRINGS, "D2", nd, job - nd, 36)
    pedal(sc, nd, job)
    # the cafe job: lighter, with a pizzicato pulse
    jh = (wt - job) / 2
    chords(sc, [(job, "C2", ["C4", "G4", "C5", "E5"]), (job + jh, "G1", ["B3", "G4", "B4", "D5"])], wt,
           strings=False, arp_step=E8, arp_vel=36)
    for j in range(int((wt - job) / Q)):
        sc.note(PIZZ, ["C4", "G3"][j % 2] if job + j * Q < job + jh else ["G3", "D4"][j % 2], job + j * Q,
                Q * 0.5, 46)
    # "...and waited."
    sc.note(STRINGS, "A2", wt, mo - wt + 0.2, 40)
    sc.note(STRINGS2, "E5", wt, mo - wt + 0.1, 32)
    sc.note(PIANO, "E5", wt + 0.2, 1.2, 34)

    # ---- THIS AUTUMN: the theme returns and builds -------------------------
    tw = c["twist"]
    autumn = [(mo, "A1", ["A3", "C4", "E4", "A4"]), (c["there"], "F1", ["F3", "A3", "C4", "F4"]),
              (c["yellow"], "C2", ["G3", "C4", "E4", "G4"]), (c["remember"], "G1", ["G3", "B3", "D4", "G4"]),
              (c["tell"], "A1", ["A3", "C4", "E4", "A4"]), (c["every"], "F1", ["F3", "A3", "C4", "F4"]),
              (c["gave"], "G1", ["G3", "B3", "D4", "G4"])]
    for i, (t0, bass, tones) in enumerate(autumn):
        t1 = autumn[i + 1][0] if i + 1 < len(autumn) else tw
        step = E8 if i < 5 else E8 / 2
        sc.note(PIANO, bass, t0, t1 - t0 + 0.1, 58 + 2 * i)
        sc.note(PIANO, nn(bass) + 12, t0, t1 - t0 + 0.1, 50 + 2 * i)
        arp(sc, PIANO, tones, t0, t1, step, 38 + 3 * i, ring=2.0)
        sc.chord(STRINGS, [nn(bass) + 12, tones[2]], t0, t1 - t0 + 0.1, 40 + 5 * i)
        if i >= 3:
            sc.note(STRINGS2, nn(tones[1]) + 12, t0, t1 - t0 + 0.1, 40 + 8 * (i - 3))
        pedal(sc, t0, t1)
    for k, (key, ph) in enumerate((("months", 0), ("yellow", 2), ("tell", 1), ("every", 3))):
        t0 = c[key] + 0.15
        nxt = {"months": "there", "yellow": "remember", "tell": "every", "every": "gave"}[key]
        seq(sc, PIANO, t0, melody[ph], unit=(c[nxt] - t0) / 4, vel=52 + 3 * k)
    sc.note(CELESTA, "E6", at("the yellow scarf") - 0.02, 1.2, 60)
    sc.note(CELESTA, "B6", at("the yellow scarf") + 0.2, 1.0, 50)
    sc.ramp(STRINGS, 11, c["every"], tw, 80, 127)
    sc.ramp(STRINGS2, 11, c["every"], tw, 70, 127)
    sc.chord(STRINGS2, ["D5", "G5"], c["gave"], tw - c["gave"] + 0.05, 62)

    # ---- TWIST: "It was never my umbrella. It was always hers." ------------
    hers = at("hers")
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "C4", "F4", "A4", "C5"], tw + 0.1, 2.2, 84)
    sc.note(TIMP, "F2", tw + 0.1, 1.6, 120)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4", "C5"], tw + 0.1, hers - tw - 0.6, 68)
    sc.chord(STRINGS2, ["A4", "C5", "F5"], tw + 0.1, hers - tw - 0.6, 56)
    sc.cc(PIANO, 64, 127, tw + 0.11)
    sc.cc(PIANO, 64, 0, hers - 0.6)
    al = at("always") - 0.1
    sc.chord(STRINGS, ["G2", "D3", "B3", "G4"], al, hers - al, 62)
    sc.chord(PIANO, ["G2", "D3", "B3"], al, hers - al, 56)
    sc.chord(STRINGS, ["C2", "G2", "E3", "C4", "G4"], hers, c["storm"] - hers + 0.4, 66)
    sc.chord(STRINGS2, ["E4", "G4", "C5"], hers, c["storm"] - hers + 0.2, 52)
    sc.chord(PIANO, ["C2", "C3", "G3", "E4", "C5"], hers, c["storm"] - hers, 66)
    for i, n in enumerate(["G6", "C7", "E7"]):
        sc.note(CELESTA, n, hers + 0.05 + i * 0.12, 1.5, 60)
    pedal(sc, hers, c["storm"])
    sc.ramp(STRINGS, 11, hers + 0.3, c["storm"] + 0.3, 127, 70)
    sc.ramp(STRINGS2, 11, hers + 0.3, c["storm"] + 0.3, 127, 70)

    # ---- Maya: "That night in the storm... that was you?" ------------------
    st, yo, hi = c["storm"], c["you"], c["hi"]
    chords(sc, [(st, "D2", ["D3", "A3", "D4", "F4"]), (st + (yo - st) / 2, "A#1", ["A#2", "F3", "A#3", "D4"]),
                (yo, "F2", ["F3", "C4", "F4", "A4"]), (yo + (hi - yo) / 2, "C2", ["E3", "C4", "E4", "G4"])], hi,
           strings=False, arp_step=E8, arp_vel=34)
    sc.note(STRINGS, "D2", st, hi - st, 38)
    seq(sc, PIANO, 0, [("A5", st + 0.3, 0.8, 40), ("F5", st + 1.0, 0.7, 36), ("C6", yo + 0.2, 0.8, 40),
                       ("A5", yo + 0.8, 0.8, 36)])

    # ---- "Hi. I'm Leo." -----------------------------------------------------
    leo, dn = at("Leo"), c["didnt"]
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4"], hi, dn - hi + 0.2, 56)
    sc.chord(PIANO, ["F2", "F3", "C4", "A4"], hi + 0.05, dn - hi, 50)
    pedal(sc, hi, dn)
    for i, n in enumerate(["F6", "A6", "C7", "F7"]):
        sc.note(BOX, n, leo - 0.05 + i * 0.14, 1.6, 64 - 3 * i)

    # ---- the ticket: drop to a low drone, tremolo ---------------------------
    fr, gd, ec, dur = c["friday"], c["good"], c["endcard"], c["duration"]
    sc.cc(STRINGS, 11, 100, dn)
    sc.note(STRINGS, "D1", dn + 0.05, ec - dn + 0.2, 56)
    sc.note(STRINGS, "A1", dn + 0.05, ec - dn + 0.2, 44)
    sc.note(PIANO, "D1", fr, 1.8, 74)
    sc.chord(TREM, ["D4", "D#4"], fr, gd - fr + 0.4, 50)
    sc.ramp(TREM, 11, fr, gd, 35, 90)
    sc.cc(TREM, 11, 0, gd + 0.45)
    sc.note(TIMP, "D2", fr + 0.05, 1.0, 70)
    # "For good."
    sc.note(PIANO, "D2", gd + 0.05, ec - gd, 60)
    sc.note(PIANO, "A4", gd + 0.3, ec - gd, 40)
    pedal(sc, fr, ec)

    # ---- end card: unresolved Bbmaj7#11 --------------------------------------
    e0 = ec - 0.05
    sc.note(STRINGS, "A#1", e0, dur - e0, 54)
    sc.chord(STRINGS, ["F3", "A3", "D4"], e0, dur - e0, 42)
    sc.note(STRINGS2, "E5", e0 + 0.3, dur - e0 - 0.3, 36)
    for i, n in enumerate(["A#2", "F3", "A3", "D4", "E4", "A4"]):
        sc.note(PIANO, n, e0 + 0.1 + i * 0.3, dur - e0 - i * 0.3, 52 - 3 * i)
    sc.cc(PIANO, 64, 127, e0 + 0.05)
    length = sc.save(path)
    print("saved", path, "length", round(length, 2), "s")


if __name__ == "__main__":
    cues, ns = load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
