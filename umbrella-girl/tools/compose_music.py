"""Compose the Part 1 piano score as MIDI (72 BPM, 18 bars = 60 s).

The arc follows the edit: sparse intro -> gentle story -> suspense while she
looks around -> fuller reveal at 40.0 s -> thin out for the bus -> an
unresolved Gsus4 on the end card (cliffhanger for Part 2).

usage: python3 compose_music.py OUT.mid
"""
import sys

import mido

BPM = 72
TPB = 480
BAR = 4 * TPB

N = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def note(name):
    """'A4' -> 69"""
    return 12 * (int(name[-1]) + 1) + N[name[:-1]]


CHORDS = [  # (bass, arpeggio tones low->high)
    ("A2", ["A3", "E4", "C5", "E4"]),   # 1  Am   intro
    ("F2", ["F3", "C4", "A4", "C4"]),   # 2  F
    ("C3", ["C4", "G4", "E5", "G4"]),   # 3  C
    ("G2", ["G3", "D4", "B4", "D4"]),   # 4  G
    ("F2", ["F3", "C4", "E5", "C4"]),   # 5  Fmaj7  (sun came out)
    ("C3", ["C4", "G4", "E5", "G4"]),   # 6  C      (rained again)
    ("A2", ["A3", "E4", "C5", "E4"]),   # 7  Am
    ("F2", ["F3", "C4", "A4", "C4"]),   # 8  F
    ("C3", ["C4", "G4", "E5", "G4"]),   # 9  C
    ("G2", ["G3", "D4", "C5", "D4"]),   # 10 Gsus4 -> G
    ("D3", ["D4", "A4", "F5", "A4"]),   # 11 Dm     (bus was late)
    ("E2", ["E3", "B3", "G#4", "B3"]),  # 12 E      (looked around - suspense)
    ("F2", ["F3", "C4", "A4", "C4"]),   # 13 F      REVEAL 40.0 s
    ("G2", ["G3", "D4", "B4", "D4"]),   # 14 G
    ("A2", ["A3", "E4", "C5", "E4"]),   # 15 Am     (every single time)
    ("F2", ["F3", "C4", "A4", "C4"]),   # 16 F      (bus pulls in)
    ("C3", ["C4", "G4", "E5", "G4"]),   # 17 C      (so had he)
    ("G2", ["G3", "C4", "D4", "G4"]),   # 18 Gsus4  end card, unresolved
]

MELODY = {  # bar -> [(beat_offset, note, beats, velocity)]
    5: [(0, "E5", 1.5, 52), (1.5, "F5", 0.5, 48), (2, "A5", 2, 56)],
    6: [(0, "G5", 2, 54), (2, "E5", 1, 48), (3, "D5", 1, 46)],
    7: [(0, "C5", 1.5, 50), (1.5, "D5", 0.5, 46), (2, "E5", 2, 52)],
    8: [(0, "F5", 1, 52), (1, "E5", 1, 48), (2, "C5", 2, 48)],
    9: [(0, "E5", 2, 52), (2, "G5", 2, 56)],
    10: [(0, "D5", 3, 50), (3, "B4", 1, 44)],
    12: [(0, "B5", 1, 34), (1, "B5", 1, 30), (2, "B5", 1, 36), (3, "B5", 1, 40)],
    13: [(0, "A5", 1.5, 72), (1.5, "G5", 0.5, 64), (2, "F5", 1, 66), (3, "E5", 1, 62)],
    14: [(0, "D5", 1.5, 64), (1.5, "E5", 0.5, 60), (2, "G5", 2, 70)],
    15: [(0, "C6", 2, 74), (2, "B5", 1, 66), (3, "A5", 1, 62)],
    16: [(0, "A5", 4, 50)],
    17: [(0, "G5", 2, 40), (2, "E5", 2, 36)],
    18: [(0, "D5", 4, 38)],
}


def build(path):
    mid = mido.MidiFile(ticks_per_beat=TPB)
    events = []  # (tick, msg)

    def add(ch, n, start, dur, vel):
        events.append((int(start), mido.Message("note_on", channel=ch, note=n, velocity=int(vel))))
        events.append((int(start + dur), mido.Message("note_off", channel=ch, note=n, velocity=0)))

    for b, (bass, arp) in enumerate(CHORDS, start=1):
        t0 = (b - 1) * BAR
        # dynamics per section
        if b <= 4:
            base, step, every = 38, TPB, 1          # quarter-note arpeggio, soft
        elif b <= 10:
            base, step, every = 44, TPB // 2, 1     # eighths
        elif b <= 12:
            base, step, every = 40, TPB, 2          # sparse, suspense
        elif b <= 15:
            base, step, every = 52, TPB // 2, 1     # full, reveal
        elif b == 16:
            base, step, every = 40, TPB, 2
        else:
            base, step, every = 34, TPB, 2
        # left hand: bass (+ octave in the reveal)
        add(0, note(bass), t0, BAR * 0.98, base + 10)
        if 13 <= b <= 15:
            add(0, note(bass) - 12, t0, BAR * 0.98, base + 4)
        # broken-chord arpeggio, notes ring (pedal)
        k = 0
        for i, tick in enumerate(range(0, BAR, step)):
            if i % every:
                continue
            n = note(arp[k % len(arp)])
            k += 1
            accent = 6 if tick % TPB == 0 else 0
            add(0, n, t0 + tick, min(BAR - tick, 3 * step), base + accent - (i % 3))
        # melody
        for off, nm, beats, vel in MELODY.get(b, []):
            add(0, note(nm), t0 + off * TPB, beats * TPB * 0.97, vel)
            if 13 <= b <= 15:   # octave doubling at the emotional peak
                add(0, note(nm) - 12, t0 + off * TPB, beats * TPB * 0.97, vel - 16)
        # strings pad from bar 9, swelling into the reveal
        if 9 <= b <= 17:
            pv = {9: 26, 10: 30, 11: 36, 12: 44, 13: 58, 14: 60, 15: 64, 16: 46, 17: 32}[b]
            for tn in {arp[0], arp[1], arp[2]}:
                add(1, note(tn), t0, BAR * 0.99, pv)

    # sustain pedal on the piano, changed every bar
    for b in range(18):
        events.append((b * BAR + 2, mido.Message("control_change", channel=0, control=64, value=127)))
        events.append((b * BAR + BAR - 6, mido.Message("control_change", channel=0, control=64, value=0)))

    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM)))
    tr.append(mido.Message("program_change", channel=0, program=0))    # acoustic grand
    tr.append(mido.Message("program_change", channel=1, program=49))   # slow strings
    tr.append(mido.Message("control_change", channel=1, control=7, value=70))
    tr.append(mido.Message("control_change", channel=0, control=91, value=90))  # reverb send
    tr.append(mido.Message("control_change", channel=1, control=91, value=110))
    events.sort(key=lambda e: (e[0], 0 if e[1].type == "note_off" else 1))
    last = 0
    for tick, msg in events:
        tr.append(msg.copy(time=tick - last))
        last = tick
    mid.save(path)
    print("saved", path, "length", round(mid.length, 2), "s")


if __name__ == "__main__":
    build(sys.argv[1])
