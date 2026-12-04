"""Compose the Part 4 score as MIDI, placed on the edit's cue times (60 BPM,
so one beat = one second, straight from part4/toon_edit.py's CUES).

  hook        Part 3's playful "ran off laughing" pizzicato run... which falls
              apart on "I wasn't laughing": a low D minor chord and a minor
              music-box motif
  recap       Part 1's theme on music box + strings; a warm swell on "It was
              me", a tremolo drone on "Friday"
  now         a single piano chord; a riser into the past
  1 year ago  the station: slow D minor piano + strings; warm F major and
              celesta under her dad ("Keep it dry for me, kiddo"); a music-box
              ping on the carved "M"; everything drops away on "He never came
              back"
  bus stop    the storm piano (Dm Bb Gm A), two low hits on "Soaked. Shaking.";
              strings build as she pushes the umbrella on him; a pizzicato run
              going DOWN as she runs (Part 3's run, upside down)
  the turn    "I never saw him": piano alone; F major on "That's why I didn't
              remember"; Part 1's theme returns, tenderly, and swells on
              "...my dad's umbrella back to me"
  again       a tremolo drone, then a hit on "Again." and silence
  this week   a ticking pizzicato ostinato (A minor), one chord per day,
              ending on an unresolved E
  Friday      heartbeat timpani, rising tremolo; "I ran": a driving ostinato
              that builds to a hit when the doors shut; a single high string
              note on "seat fourteen..."; an unresolved Bbmaj7#11 on "was
              empty" and under the end card

usage: python3 tools/compose_part4.py part4/toon_edit.py OUT.mid
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_part2 as CP2  # noqa: E402
from compose_part2 import Score, arp, nn, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM, chords, seq  # noqa: E402

load_cues = CP2.load_cues
THEME = [("A2", ["A4", "C5", "E5", "C5"]), ("F2", ["F4", "A4", "C5", "A4"]),
         ("C3", ["G4", "C5", "E5", "C5"]), ("G2", ["G4", "B4", "D5", "B4"])]
MELODY = [[("E5", 0, 1.5), ("F5", 1.5, 0.5), ("A5", 2, 2)], [("G5", 0, 2), ("E5", 2, 1), ("D5", 3, 1)],
          [("C5", 0, 1.5), ("D5", 1.5, 0.5), ("E5", 2, 2)], [("D5", 0, 3), ("B4", 3, 1)]]


def theme(sc, t0, t1, box_vel=44, mel_vel=48, str_vel=44):
    seg = (t1 - t0) / 4
    for k, (bass, tones) in enumerate(THEME):
        s = t0 + k * seg
        sc.note(STRINGS, bass, s, seg + 0.3, str_vel)
        sc.note(STRINGS, tones[0][:-1] + "3", s, seg + 0.3, str_vel - 8)
        arp(sc, BOX, tones, s, s + seg, seg / 8, box_vel, ring=2)
        seq(sc, PIANO, s, MELODY[k], unit=seg / 4, vel=mel_vel)
    pedal(sc, t0, t1, seg)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    Q = 60 / 72.0
    E8 = Q / 2
    for ch in (STRINGS, STRINGS2, TREM):
        sc.cc(ch, 11, 100, 0)

    # ---- HOOK -----------------------------------------------------------------
    w, r0 = c["wasnt"], c["recap"]
    ro = at("ran off")
    for i, n in enumerate(["F4", "G4", "A4", "C5", "D5", "F5", "A5"]):
        sc.note(PIZZ, n, ro + i * 0.085, 0.3, 50 + 2 * i)
    lg = at("laughing")
    for i in range(8):
        sc.note(CELESTA, "C6" if i % 2 == 0 else "D6", lg + i * 0.065, 0.12, 52 - 2 * i)
    sc.chord(STRINGS2, ["F3", "C4", "A4"], 0.1, w - 0.1, 44)
    arp(sc, PIANO, ["F4", "A4", "C5", "F5"], 0.2, w - 0.15, E8 / 1.5, 34, ring=1.0)
    # "I wasn't laughing." - it falls apart
    sc.chord(PIANO, ["D1", "D2", "A2", "F3"], w + 0.08, r0 - w + 0.4, 88)
    sc.note(TIMP, "D2", w + 0.08, 1.4, 100)
    sc.chord(STRINGS, ["D2", "A2", "F3"], w + 0.08, r0 - w + 0.3, 58)
    sc.cc(PIANO, 64, 127, w + 0.09)
    sc.cc(PIANO, 64, 0, r0 - 0.05)
    seq(sc, BOX, at("laughing", 1) + 0.25, [("F6", 0, 1, 64), ("E6", 0.3, 1, 58), ("D6", 0.6, 1, 60),
                                           ("A5", 0.95, 1.4, 62)])

    # ---- RECAP: Part 1's theme -------------------------------------------------
    me, fr, gd, side = c["me"], c["friday"], c["good"], c["side"]
    theme(sc, r0, me)
    sc.chord(STRINGS2, ["F3", "C4", "A4"], me, fr - me + 0.1, 60)                 # "It was me."
    sc.chord(PIANO, ["F2", "C3", "A3", "F4"], me + 0.05, fr - me, 56)
    for i, n in enumerate(["C6", "F6", "A6"]):
        sc.note(CELESTA, n, me + 0.1 + i * 0.12, 1.4, 58)
    pedal(sc, me, fr)
    sc.note(STRINGS, "D1", fr, side - fr + 0.2, 54)                              # "...on Friday"
    sc.chord(TREM, ["D4", "D#4"], fr, gd - fr + 0.3, 46)
    sc.ramp(TREM, 11, fr, gd, 35, 90)
    sc.cc(TREM, 11, 0, gd + 0.35)
    sc.note(PIANO, "D1", fr + 0.05, 1.8, 70)
    sc.note(PIANO, "D2", gd + 0.05, side - gd, 58)                               # "For good."
    sc.note(PIANO, "A4", gd + 0.3, side - gd, 38)
    sc.cc(TREM, 11, 100, side)

    # ---- NOW: "But that's his side. This is mine." ------------------------------
    mi, ni = c["mine"], c["night"]
    sc.chord(PIANO, ["A2", "E3", "C4", "E4"], side + 0.1, mi - side, 50)
    sc.chord(STRINGS, ["A2", "E3"], side, mi - side + 0.2, 40)
    pedal(sc, side, mi)
    sc.note(BOX, "E6", at("mine") + 0.05, 1.5, 62)
    sc.note(BOX, "A5", at("mine") + 0.3, 1.4, 52)
    sc.cc(STRINGS2, 11, 20, mi)
    sc.ramp(STRINGS2, 11, mi, ni, 20, 120)
    sc.chord(STRINGS2, ["D3", "A3", "D4", "F4"], mi, ni - mi + 0.05, 70)

    # ---- 1 YEAR AGO: the station ----------------------------------------------
    sc.cc(STRINGS2, 11, 100, ni + 0.06)
    dad, kp, bk, cv, nv = c["dad"], c["keep"], c["back"], c["carved"], c["never"]
    chords(sc, [(ni, "D2", ["D3", "F3", "A3", "D4"]), (dad, "A#1", ["A#2", "D3", "F3", "A#3"])], kp,
           bass_vel=58, chord_vel=34)
    seq(sc, PIANO, 0, [("A4", ni + 0.6, 1.0, 44), ("F4", ni + 1.4, 0.8, 40), ("D5", dad + 0.4, 1.2, 44),
                       ("C5", dad + 1.6, 0.8, 40)])
    sc.note(TIMP, "D2", ni + 0.05, 1.0, 60)
    # her dad: warm F major + celesta
    chords(sc, [(kp, "F2", ["F3", "C4", "F4", "A4"]), (bk, "C2", ["E3", "C4", "G4", "C5"]),
                (bk + (cv - bk) * 0.55, "A1", ["A2", "E3", "A3", "C#4"])], cv, strings=False, arp_step=E8,
           arp_vel=36)
    sc.chord(STRINGS2, ["F3", "C4", "A4"], kp, bk - kp + 0.2, 56)
    sc.chord(STRINGS2, ["E3", "C4", "G4"], bk, cv - bk + 0.1, 52)
    sc.note(STRINGS, "F2", kp, bk - kp, 46)
    sc.note(STRINGS, "C2", bk, cv - bk, 44)
    for i, n in enumerate(["C6", "F6", "A6", "C7"]):
        sc.note(CELESTA, n, at("kiddo") + 0.05 + i * 0.12, 1.4, 56 - 3 * i)
    seq(sc, BOX, at("birthday") + 0.1, [("G5", 0, 1.0, 50), ("E5", 0.4, 1.0, 46), ("C6", 0.8, 1.6, 52)])
    # "He'd carved an M in the handle, so I'd never lose it."
    m = at("M")
    chords(sc, [(cv, "D2", ["D3", "A3", "D4", "F4"]), (at("so I'd never") - 0.05, "A#1", ["A#2", "F3", "A#3", "D4"])],
           nv, bass_vel=52, chord_vel=32)
    sc.chord(BOX, ["A5", "D6", "F6"], m - 0.05, 2.0, 66)
    sc.note(CELESTA, "A6", m - 0.05, 1.6, 56)
    # "He never came back." - everything drops but a low D and one high A
    wk = c["walked"]
    sc.note(STRINGS, "D1", nv, wk - nv + 0.3, 52)
    sc.note(STRINGS2, "A5", nv + 0.3, wk - nv, 34)
    sc.note(PIANO, "D1", nv + 0.05, wk - nv, 64)
    sc.note(PIANO, "A5", at("came back") + 0.1, wk - nv, 36)
    sc.note(TIMP, "D2", nv + 0.05, 1.2, 64)

    # ---- the bus stop: the storm ------------------------------------------------
    wa, by, so, sh, lk, pu, rn, sw = (c["want"], c["boy"], c["soaked"], c["shaking"], c["look"], c["pushed"],
                                      c["ran"], c["saw"])
    chords(sc, [(wk, "D2", ["D3", "F3", "A3"]), (wk + (wa - wk) / 2, "A#1", ["A#2", "D3", "F3"]),
                (wa, "G1", ["G2", "A#2", "D3"]), (wa + (by - wa) / 2, "A1", ["A2", "C#3", "E3"])], by,
           bass_vel=60, chord_vel=36, arp_step=E8, arp_vel=36)
    seq(sc, PIANO, 0, [("A4", wk + 0.3, 0.8, 44), ("F4", wk + 1.0, 0.6, 40), ("D5", wa + 0.2, 0.9, 44),
                       ("C#5", wa + 1.1, 0.8, 40)])
    # "There was a boy there. Soaked. Shaking."
    sc.note(STRINGS, "D2", by, lk - by + 0.2, 44)
    sc.chord(STRINGS2, ["D4", "E4"], by, so - by, 38)
    sc.chord(PIANO, ["D1", "A1", "D2"], at("Soaked") - 0.02, 0.9, 74)
    sc.note(TIMP, "D2", at("Soaked") - 0.02, 0.8, 80)
    sc.chord(PIANO, ["C#1", "A1", "C#2"], at("Shaking") - 0.02, 1.0, 76)
    sc.note(TIMP, "A1", at("Shaking") - 0.02, 0.9, 84)
    # "I didn't even look at his face. I pushed the umbrella into his hands..." - strings build
    chords(sc, [(lk, "G1", ["G2", "D3", "A#3", "D4"]), (pu, "A#1", ["A#2", "F3", "A#3", "D4"]),
                (at("into his hands"), "A1", ["A2", "E3", "A3", "C#4"])], rn, strings=False, arp_step=E8 / 1.5,
           arp_vel=38)
    sc.cc(STRINGS2, 11, 40, lk)
    sc.ramp(STRINGS2, 11, lk, rn, 40, 120)
    sc.chord(STRINGS2, ["D4", "A4", "D5"], lk, rn - lk + 0.1, 64)
    sc.chord(STRINGS, ["G2", "D3"], lk, pu - lk, 48)
    sc.chord(STRINGS, ["A2", "E3"], pu, rn - pu + 0.1, 54)
    # "...and ran, so he wouldn't see me cry." - Part 3's run, going down, in D minor
    for i, n in enumerate(["A5", "F5", "E5", "D5", "C5", "A4", "F4", "D4"]):
        sc.note(PIZZ, n, at("and ran so") + 0.15 + i * 0.09, 0.3, 58 - 2 * i)
    sc.cc(STRINGS2, 11, 100, rn + 0.05)
    chords(sc, [(rn, "D2", ["D3", "A3", "D4", "F4"]), (at("so he wouldn't"), "A#1", ["A#2", "F3", "A#3", "D4"])],
           at("cry") + 0.05, bass_vel=60, chord_vel=40, arp_step=E8 / 2, arp_vel=40)
    sc.note(TIMP, "D2", at("cry"), 1.2, 74)

    # ---- the turn: "I never saw him. That's why I didn't remember." ---------------
    wy, yr, gv, now = c["why"], c["year"], c["giving"], c["now"]
    sc.note(PIANO, "D2", sw + 0.05, wy - sw + 0.1, 52)
    seq(sc, PIANO, 0, [("A4", sw + 0.25, 0.9, 40), ("F4", sw + 0.75, 0.9, 36), ("D4", sw + 1.2, 0.8, 34)])
    pedal(sc, sw, wy)
    sc.chord(PIANO, ["F2", "C3", "G3", "A3", "E4"], wy + 0.05, yr - wy, 52)
    sc.chord(STRINGS, ["F2", "C3", "A3"], wy, yr - wy + 0.2, 46)
    sc.note(BOX, "G5", at("remember") + 0.1, 1.4, 54)
    pedal(sc, wy, yr)
    # "And for a whole year... he's been giving my dad's umbrella back to me." - the theme, tenderly
    theme(sc, yr, now, box_vel=46, mel_vel=50, str_vel=46)
    sc.ramp(STRINGS2, 11, gv, at("back to me"), 50, 120)
    sc.chord(STRINGS2, ["C4", "E4", "G4"], gv, at("back to me") - gv, 54)
    bt = at("back to me")
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4"], bt, now - bt + 0.2, 64)
    sc.chord(STRINGS2, ["A4", "C5", "F5"], bt, now - bt + 0.1, 56)
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "F4"], bt, now - bt, 64)
    for i, n in enumerate(["F6", "A6", "C7", "F7"]):
        sc.note(CELESTA, n, bt + 0.05 + i * 0.12, 1.5, 58 - 3 * i)
    pedal(sc, bt, now)

    # ---- "Now someone I love is getting on a train. Again." -----------------------
    tr, ag, wed = c["train"], c["again"], c["wed"]
    sc.note(STRINGS, "D1", now, ag - now + 0.2, 52)
    sc.note(STRINGS, "A1", now, ag - now + 0.2, 42)
    sc.chord(PIANO, ["D2", "A2", "F3"], now + 0.05, ag - now, 48)
    sc.chord(TREM, ["A3", "A#3"], tr, ag - tr + 0.1, 44)
    sc.ramp(TREM, 11, tr, ag, 40, 110)
    sc.cc(TREM, 11, 0, ag + 0.15)
    pedal(sc, now, ag)
    a = at("Again")
    sc.chord(PIANO, ["D0", "D1", "A1", "D2", "D#2"], a, 1.6, 100)
    sc.note(TIMP, "D2", a, 1.4, 120)
    sc.cc(PIANO, 64, 127, a + 0.01)
    sc.cc(PIANO, 64, 0, wed - 0.1)

    # ---- this week: a ticking ostinato, one chord per day ------------------------
    sc.cc(TREM, 11, 100, wed)
    th, fri = c["thu"], c["fri"]
    days = [(wed, "A1", ["A3", "C4", "E4"]), (c["dont"], "F1", ["F3", "A3", "C4"]), (th, "D2", ["D3", "F3", "A3"]),
            (c["sign"], "E1", ["E3", "G#3", "B3"])]
    for i, (t0, bass, tones) in enumerate(days):
        t1 = days[i + 1][0] if i + 1 < len(days) else fri
        sc.note(PIANO, bass, t0 + 0.02, t1 - t0, 54)
        sc.chord(STRINGS, [nn(bass) + 12, tones[1]], t0, t1 - t0 + 0.1, 40)
        sc.chord(PIANO, tones, t0 + 0.3, t1 - t0 - 0.3, 34)
        pedal(sc, t0, t1)
    n = int((fri - wed) / 0.5)
    for j in range(n):   # tick... tock
        sc.note(PIZZ, "E5" if j % 2 == 0 else "A4", wed + j * 0.5, 0.15, 40 if j % 2 == 0 else 32)
    seq(sc, BOX, at("Don't get on") + 0.1, [("C6", 0, 0.6, 52), ("B5", 0.3, 0.6, 48), ("A5", 0.6, 1.2, 52)])
    sc.note(STRINGS2, "B4", c["sign"], fri - c["sign"] + 0.1, 40)

    # ---- FRIDAY ------------------------------------------------------------------
    ck, hd, ir, pl, se, dr, s14, em, ec, dur = (c["clock"], c["hadnt"], c["iran"], c["plat"], c["seat"], c["doors"],
                                                c["s14"], c["empty"], c["endcard"], c["duration"])
    shut = c["shut"]
    sc.note(STRINGS, "A1", fri, ir - fri, 50)
    sc.note(PIANO, "A1", fri + 0.02, 1.5, 70)
    sc.note(TIMP, "A1", fri + 0.02, 1.0, 84)
    t = fri + 0.6
    k = 0
    while t < ir:   # heartbeat, getting faster
        sc.note(TIMP, "A1", t, 0.2, 70 + k * 2)
        sc.note(TIMP, "A1", t + 0.22, 0.2, 52 + k * 2)
        t += max(0.62, 0.95 - k * 0.05)
        k += 1
    sc.chord(TREM, ["E4", "F4"], hd, ir - hd, 46)
    sc.ramp(TREM, 11, hd, ir, 40, 115)
    sc.note(STRINGS2, "E5", ck + 0.4, hd - ck, 36)
    # "I ran." - a driving ostinato that builds until the doors shut
    sc.cc(TREM, 11, 0, ir + 0.05)
    run = [(ir, "A1", ["A3", "C4", "E4", "A4"]), (pl, "F1", ["F3", "A3", "C4", "F4"]),
           (se, "D2", ["D3", "F3", "A3", "D4"]), (dr, "E1", ["E3", "G#3", "B3", "E4"])]
    for i, (t0, bass, tones) in enumerate(run):
        t1 = run[i + 1][0] if i + 1 < len(run) else shut
        sc.note(PIANO, bass, t0, t1 - t0 + 0.05, 66 + 4 * i)
        sc.note(PIANO, nn(bass) + 12, t0, t1 - t0 + 0.05, 58 + 4 * i)
        arp(sc, PIANO, tones, t0, t1, E8 / 2, 44 + 4 * i, ring=1.0)
        sc.chord(STRINGS, [nn(bass) + 12, tones[1], tones[3]], t0, t1 - t0 + 0.05, 56 + 6 * i)
        sc.note(STRINGS2, nn(tones[3]) + 12, t0, t1 - t0 + 0.05, 50 + 6 * i)
        x = t0
        while x < t1 - 0.05:
            sc.note(PIZZ, nn(bass) + 24, x, 0.12, 50 + 4 * i)
            x += E8 / 2
    sc.ramp(STRINGS, 11, ir, shut, 80, 127)
    sc.ramp(STRINGS2, 11, ir, shut, 70, 127)
    sc.note(TIMP, "E2", dr + 0.1, 0.4, 90)
    t = dr + 0.6
    while t < shut - 0.1:   # timpani roll into the doors
        sc.note(TIMP, "E2", t, 0.1, 70 + int(40 * (t - dr) / (shut - dr)))
        t += 0.11
    # the doors shut
    sc.chord(PIANO, ["A0", "A1", "E2", "A2", "C3"], shut, 1.2, 104)
    sc.note(TIMP, "A1", shut, 1.0, 124)
    sc.cc(STRINGS, 11, 100, shut + 0.05)
    sc.cc(STRINGS2, 11, 100, shut + 0.05)
    # "and seat fourteen..." - one high string note, hanging
    sc.note(STRINGS2, "E6", s14 + 0.1, em - s14 + 0.2, 52)
    sc.note(STRINGS2, "A5", s14 + 0.4, em - s14, 36)
    sc.note(STRINGS, "A1", s14, em - s14 + 0.3, 40)
    # "...was empty." / end card: unresolved Bbmaj7#11
    e0 = at("was empty") + 0.1
    sc.note(STRINGS, "A#1", e0, dur - e0, 58)
    sc.chord(STRINGS, ["F3", "A3", "D4"], e0, dur - e0, 44)
    sc.note(STRINGS2, "E5", e0 + 0.4, dur - e0 - 0.4, 38)
    for i, n_ in enumerate(["A#2", "F3", "A3", "D4", "E4", "A4"]):
        sc.note(PIANO, n_, e0 + 0.1 + i * 0.3, dur - e0 - i * 0.3, 54 - 3 * i)
    sc.cc(PIANO, 64, 127, e0 + 0.05)
    sc.note(BOX, "E6", ec + 1.0, 2.0, 50)
    sc.note(BOX, "A5", ec + 1.4, 2.0, 44)
    length = sc.save(path)
    print("saved", path, "length", round(length, 2), "s")


if __name__ == "__main__":
    cues, ns = load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
