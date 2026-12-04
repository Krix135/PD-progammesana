"""Compose the Part 2 score as MIDI, placed on the edit's cue times.

The MIDI runs at 60 BPM so one beat is one second: every note is placed in
seconds, straight from part2/toon_edit.py's CUES, so the music follows the
picture (and re-times itself with the voiceover).

  hook      soft piano motif over a low A; a music-box sparkle when he writes back
  recap     Part 1's theme on music box + strings ("previously")
  notes     warm C major: piano + pizzicato pulse, a celesta ping on every note
  last note everything drops out to one low string note
  3 days    sparse, sad piano (Am F Dm E), a low hit on each DAY
  day 4     strings swell, piano pulse speeds up, into...
  "was him" full chord hit, then silence for the falling mug, then an
            unresolved Esus4 under the end card (cliffhanger for Part 3)

usage: python3 tools/compose_part2.py part2/toon_edit.py OUT.mid
"""
import os
import sys

import mido

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TPB = 480
N = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
PIANO, BOX, CELESTA, PIZZ, STRINGS, STRINGS2 = 0, 1, 2, 3, 4, 5
PROGRAMS = {PIANO: 0, BOX: 10, CELESTA: 8, PIZZ: 45, STRINGS: 49, STRINGS2: 48}


def nn(name):
    return 12 * (int(name[-1]) + 1) + N[name[:-1]]


def load_cues(edit_path):
    import toon
    sys.path.insert(0, os.path.dirname(os.path.abspath(edit_path)))
    ns = {"__file__": os.path.abspath(edit_path), "__name__": "toon_edit"}
    with open(edit_path) as f:
        exec(compile(f.read(), edit_path, "exec"), ns)
    return ns["CUES"], ns


class Score:
    def __init__(self):
        self.ev = []

    def note(self, ch, name, t, dur, vel):
        n = nn(name) if isinstance(name, str) else name
        a = int(max(t, 0) * TPB)
        b = int(max(t + dur, t + 0.05) * TPB)
        self.ev.append((a, 1, mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, int(vel))))))
        self.ev.append((b, 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))

    def chord(self, ch, names, t, dur, vel):
        for x in names:
            self.note(ch, x, t, dur, vel)

    def cc(self, ch, ctl, val, t):
        self.ev.append((int(max(t, 0) * TPB), 2, mido.Message("control_change", channel=ch, control=ctl,
                                                               value=int(max(0, min(127, val))))))

    def ramp(self, ch, ctl, t0, t1, v0, v1, steps=24):
        for i in range(steps + 1):
            u = i / steps
            self.cc(ch, ctl, v0 + (v1 - v0) * u, t0 + (t1 - t0) * u)

    def save(self, path):
        mid = mido.MidiFile(ticks_per_beat=TPB)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(60)))
        for ch, prog in PROGRAMS.items():
            tr.append(mido.Message("program_change", channel=ch, program=prog))
            tr.append(mido.Message("control_change", channel=ch, control=91, value=100 if ch != PIZZ else 70))
            tr.append(mido.Message("control_change", channel=ch, control=7, value=100))
        self.ev.sort(key=lambda e: (e[0], e[1]))
        last = 0
        for tick, _, msg in self.ev:
            tr.append(msg.copy(time=tick - last))
            last = tick
        mid.save(path)
        return mid.length


def arp(sc, ch, tones, t0, t1, step, vel, ring=3.0, accent_every=4):
    t, i = t0, 0
    while t < t1 - 0.02:
        sc.note(ch, tones[i % len(tones)], t, min(step * ring, t1 - t + 0.4), vel + (5 if i % accent_every == 0 else 0))
        t += step
        i += 1


def pedal(sc, t0, t1, every=None):
    """sustain pedal on the piano, re-pressed every `every` seconds"""
    every = every or (t1 - t0)
    t = t0
    while t < t1 - 0.05:
        sc.cc(PIANO, 64, 127, t + 0.01)
        sc.cc(PIANO, 64, 0, min(t + every, t1) - 0.03)
        t += every


def build(c, ns, path):
    sc = Score()
    Q = 60 / 72.0           # a quarter note at 72 BPM (Part 1's tempo), in seconds
    E8 = Q / 2

    # ---- HOOK -------------------------------------------------------------
    sc.note(STRINGS, "A2", 0.0, c["recap"] + 0.4, 46)
    sc.note(STRINGS, "E3", 0.0, c["recap"] + 0.4, 38)
    pedal(sc, 0, c["recap"])
    for t, n, v in ((0.25, "E5", 46), (0.25 + Q * 1.5, "F5", 40), (0.25 + Q * 2, "A5", 50)):
        sc.note(PIANO, n, t, 1.6, v)
    hr = c["hook_reply"]
    for i, n in enumerate(["C6", "E6", "G6", "C7"]):
        sc.note(BOX, n, hr + 0.08 + i * 0.09, 1.4, 70 - i * 6)
    sc.chord(PIANO, ["F3", "C4", "A4"], hr + 0.1, c["recap"] - hr + 0.3, 44)

    # ---- RECAP: Part 1's theme, music box + strings ------------------------
    r0, r1 = c["recap"], c["tie"]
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
        bpq = seg / 4   # four "beats" per segment
        for n, b, d in melody[k]:
            sc.note(PIANO, n, t0 + b * bpq, d * bpq * 0.97, 48)
    pedal(sc, r0, r1, seg)
    # riser into "NOW"
    sc.ramp(STRINGS2, 11, r1 - 1.6, r1, 20, 110)
    sc.chord(STRINGS2, ["E3", "B3", "E4"], r1 - 1.6, 1.7, 70)

    # ---- THE NOTES: warm C major -------------------------------------------
    n0, n1 = c["tie"], c["last"]
    prog = [("C3", ["C4", "G4", "E5", "G4"]), ("G2", ["B3", "G4", "D5", "G4"]),
            ("A2", ["A3", "E4", "C5", "E4"]), ("F2", ["F3", "C4", "A4", "C4"])]
    bar = 4 * Q
    t, k = n0, 0
    while t < n1 - 0.2:
        bass, tones = prog[k % 4]
        dur = min(bar, n1 - t)
        sc.note(PIANO, bass, t, dur, 52)
        arp(sc, PIANO, tones, t, t + dur, E8, 42, ring=2.5)
        if t > c["answer"]:   # pizzicato pulse once he has answered
            for j in range(int(dur / Q + 0.01)):
                sc.note(PIZZ, tones[0], t + j * Q, Q * 0.5, 54 if j % 2 == 0 else 44)
        if t > c["week"] - 0.1:
            sc.note(STRINGS, tones[1], t, dur + 0.2, 40)
        t += bar
        k += 1
    pedal(sc, n0, n1, bar)
    # celesta pings: each note appears / he answers
    pings = [c["who"] + 0.1, at(ns, "was back") - 0.2, c["reply"] + 0.1, c["why"] + 0.1, c["one"] + 0.1]
    pings += list(ns["_week_times"]()[0])
    for i, tp in enumerate(sorted(pings)):
        sc.note(CELESTA, ["E6", "G6", "C7", "D6", "A6", "G6", "E6", "C7", "B6"][i % 9], tp, 1.2, 62)
    # melody over the reply (he likes the way she smiles)
    rp = c["reply"]
    for n, b, d, v in (("E5", 0, 1.5, 56), ("G5", 1.5, 0.5, 52), ("C6", 2, 2, 60), ("B5", 4, 1, 54),
                       ("A5", 5, 1, 50), ("G5", 6, 2, 56)):
        sc.note(PIANO, n, rp + b * Q, d * Q * 0.97, v)

    # ---- THE LAST NOTE: drop out -------------------------------------------
    l0 = c["last"]
    sc.note(STRINGS, "A1", l0, c["day1"] - l0 + 0.6, 58)
    sc.note(STRINGS2, "E5", c["still"], c["day1"] - c["still"] + 0.3, 34)
    for tp, n in ((c["still"] + 0.2, "C5"), (c["still"] + 1.5, "B4"), (c["doyou"] + 0.05, "D#5")):
        sc.note(PIANO, n, tp, 1.6, 40)
    pedal(sc, l0, c["day1"])

    # ---- THREE DAYS: sparse and sad ----------------------------------------
    days = [("day1", "A1", ["A3", "C4", "E4"]), ("day2", "F1", ["F3", "A3", "C4"]),
            ("day3", "D2", ["D3", "F3", "A3"]), ("nohim", "E1", ["E3", "G#3", "B3"])]
    for i, (key, bass, ch) in enumerate(days):
        t0 = c[key]
        t1 = c[days[i + 1][0]] if i < 3 else c["day4"]
        sc.note(PIANO, bass, t0, t1 - t0, 70)
        sc.note(PIANO, nn(bass) + 12, t0, t1 - t0, 60)
        sc.chord(PIANO, ch, t0 + Q, t1 - t0 - Q, 40)
        sc.note(STRINGS, ch[0], t0, t1 - t0 + 0.2, 42)
        pedal(sc, t0, t1)
    for tp, n in ((c["day1"] + 0.6, "E5"), (c["day1"] + 1.4, "C5"), (c["day2"] + 0.4, "A4"),
                  (c["day3"] + 0.3, "F5"), (c["nohim"] + 0.3, "E5"), (c["nohim"] + 0.8, "D5")):
        sc.note(PIANO, n, tp, 1.4, 46)

    # ---- DAY 4 + inside the cafe: build-up ----------------------------------
    d0, h = c["day4"], c["him"]
    prog = [("A1", ["A3", "E4", "A4", "C5"]), ("F1", ["F3", "C4", "F4", "A4"]),
            ("G1", ["G3", "D4", "G4", "B4"]), ("E1", ["E3", "B3", "E4", "G#4"])]
    seg = (h - d0) / 4
    for k, (bass, tones) in enumerate(prog):
        t0 = d0 + k * seg
        sc.note(PIANO, bass, t0, seg, 64 + 4 * k)
        step = [E8, E8, E8 / 1.5, E8 / 2][k]
        arp(sc, PIANO, tones, t0, t0 + seg, step, 46 + 5 * k, ring=1.5)
        sc.chord(STRINGS, [tones[0], tones[2]], t0, seg + 0.05, 50 + 8 * k)
        sc.chord(STRINGS2, [nn(tones[1]) + 12], t0, seg + 0.05, 40 + 10 * k)
    pedal(sc, d0, h, seg)
    sc.ramp(STRINGS, 11, d0, h, 70, 127)
    sc.ramp(STRINGS2, 11, d0, h, 50, 127)
    sc.cc(STRINGS, 11, 127, h + 0.01)

    # ---- "...was him." -----------------------------------------------------
    sc.chord(PIANO, ["F1", "F2", "C3", "A3", "C4", "F4", "A4", "C5"], h + 0.1, 2.0, 92)
    sc.chord(STRINGS, ["F2", "C3", "A3", "F4", "C5"], h + 0.1, c["drop"] - h - 0.1, 92)
    sc.chord(STRINGS2, ["A4", "C5", "F5"], h + 0.1, c["drop"] - h - 0.1, 70)
    sc.cc(PIANO, 64, 127, h + 0.11)
    sc.cc(PIANO, 64, 0, c["drop"] - 0.05)
    # the falling mug: a thin high harmonic only
    sc.note(STRINGS2, "E6", c["drop"], c["crash"] - c["drop"] + 0.2, 40)

    # ---- end card: unresolved Esus4 ----------------------------------------
    e0, e1 = c["endcard"] - 0.1, c["duration"]
    sc.note(STRINGS, "E2", e0, e1 - e0, 52)
    sc.chord(STRINGS, ["B3", "E4", "A4"], e0, e1 - e0, 44)
    for i, n in enumerate(["E5", "A5", "B5", "E6"]):
        sc.note(PIANO, n, e0 + 0.2 + i * Q, e1 - e0 - i * Q, 50 - i * 4)
    sc.cc(PIANO, 64, 127, e0 + 0.05)
    length = sc.save(path)
    print("saved", path, "length", round(length, 2), "s")


def at(ns, phrase):
    return ns["at"](phrase)


if __name__ == "__main__":
    cues, ns = load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
