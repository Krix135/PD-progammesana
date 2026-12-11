"""Procedural sound effects for "The Night Shift Notes" (no samples, no AI).

  lockers.wav     the staff locker room: the strip lights' hum and buzz, the
                  air vents (10 s loop)
  ward.wav        a ward by day: people talking far off, two monitors beeping,
                  a trolley going by (12 s loop)
  ward_night.wav  the same ward at night: the vents, one slow monitor (12 s loop)
  fridge.wav      a kitchen fridge humming (8 s loop)
  locker_open.wav a metal locker: the latch lifting, the hinge, the door's
                  thin steel wobbling as it swings (1.0 s)
  locker_shut.wav the locker closing: a clang and the latch catching
  swing.wav       the STAFF ONLY door swinging: air, a hinge, the rubber stop
  shoe.wav        a nurse's trainer on lino: a heel and a squeak
  beep.wav        one monitor beep
  code.wav        the code alarm: urgent three-beep bursts (2.2 s)
  cup.wav         a paper coffee cup set down on a shelf
  tap.wav         a sticky note pressed onto the door
  slap.wav        a sticker slapped onto a badge
  magnet.wav      a magnet clicking onto a whiteboard
  slide.wav       a magnet slid across the whiteboard (1.2 s)
  wrapper.wav     a granola bar's wrapper crinkling (0.6 s)
  spin.wav        a clock's hands spinning: fast ticks speeding up and slowing
                  down (1.0 s)
  lights.wav      the strip lights switched off: a clunk, the tubes ticking

usage: python3 tools/make_sfx_night.py OUT_DIR
"""
import os
import sys

import numpy as np
from scipy.signal import butter, lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
from make_sfx_p2 import SR, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402

rng = np.random.default_rng(3650)


def lp(x, fc, order=2):
    b, a = butter(order, min(fc, SR / 2 - 100) / (SR / 2), "low")
    return lfilter(b, a, x)


def hp(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "high")
    return lfilter(b, a, x)


def bp(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], "band")
    return lfilter(b, a, x)


def noise(n):
    return rng.normal(0, 1, n)


def grains(n, t0, t1, rate, lo=1500, hi=9000, amp=1.0, dur=(0.001, 0.004)):
    """a train of tiny clicks between t0 and t1 (s)"""
    x = np.zeros(n)
    tt = t0
    while tt < t1:
        a = int(tt * SR)
        L = max(2, int(SR * rng.uniform(*dur)))
        if a + L < n:
            x[a:a + L] += noise(L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.3, 1.0)
        tt += rng.exponential(1 / rate)
    return bp(x, lo, hi) * amp


def modes(n, freqs, decays, amps, t0=0.0):
    """a struck metal object: a few inharmonic partials"""
    t = np.arange(n) / SR - t0
    x = np.zeros(n)
    m = t >= 0
    for f, d, a in zip(freqs, decays, amps):
        x[m] += a * np.sin(2 * np.pi * f * t[m] + rng.uniform(0, 6)) * np.exp(-t[m] / d)
    return x * np.clip(t / 0.0015, 0, 1)


def beep_tone(n, f, t0, dur, a=1.0):
    t = np.arange(n) / SR - t0
    m = (t >= 0) & (t < dur)
    x = np.zeros(n)
    x[m] = (np.sin(2 * np.pi * f * t[m]) + 0.15 * np.sin(2 * np.pi * 2 * f * t[m])) * a * \
        np.clip(t[m] / 0.004, 0, 1) * np.clip((dur - t[m]) / 0.012, 0, 1)
    return x


def murmur(n, k):
    """people talking far down a corridor: formant-ish bands that come and go at syllable rate"""
    t = np.arange(n) / SR
    x = np.zeros(n)
    for j in range(k):
        f0 = rng.uniform(300, 900)
        band = bp(noise(n), f0, f0 * 2.6)
        syl = 0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(3.0, 5.5) * t + rng.uniform(0, 6))
        phrase = np.clip(lp(noise(n), 0.6) * 40, 0, 1) ** 1.5
        x += band * syl * phrase
    return lp(x, 2200)


def main(out):
    os.makedirs(out, exist_ok=True)

    # ---- the locker room: strip lights and the vents (10 s loop)
    n = int(10.0 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        hum = sum(a * np.sin(2 * np.pi * f * t + sd * 0.4 + i) for i, (f, a) in
                  enumerate(((100, 1.0), (200, 0.45), (300, 0.25), (400, 0.12), (600, 0.06))))
        buzz = hp(np.sign(np.sin(2 * np.pi * 100 * t)) * 0.08, 2000) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.17 * t))
        vent = lp(noise(n), 500) * 0.9 + bp(noise(n), 800, 3000) * 0.12
        x = hum * 0.11 + buzz * 0.5 + vent
        chans.append(loopify(x, 0.1))
    save(out, "lockers.wav", np.stack(chans, 1), peak=0.4)

    # ---- the ward by day (12 s loop)
    n = int(12.0 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        x = murmur(n, 4) * 1.6 + lp(noise(n), 400) * 0.5
        for k in range(int(12 / 1.05)):                                  # a monitor, steady
            x += beep_tone(n, 1046 if sd == 0 else 1046, 0.3 + k * 1.05, 0.09, 0.05 if sd == 0 else 0.025)
        for k in range(int(12 / 0.82)):                                  # another, faster, further away
            x += beep_tone(n, 880, 0.6 + k * 0.82, 0.07, 0.012 if sd == 0 else 0.025)
        # a trolley going by: rattling wheels and something clinking on top
        tr = np.exp(-((t - 6.5) / 1.4) ** 2) * (0.6 + 0.4 * sd if sd else 0.8)
        x += (grains(n, 4.5, 8.5, 260, 400, 3000, amp=0.5, dur=(0.002, 0.01)) + lp(noise(n), 300) * 0.4) * tr
        x += modes(n, [2400, 3700], [0.05, 0.03], [0.04, 0.02], t0=6.2) + modes(n, [2500, 3900], [0.05, 0.03],
                                                                               [0.03, 0.02], t0=6.9)
        chans.append(loopify(x, 0.12))
    save(out, "ward.wav", np.stack(chans, 1), peak=0.4)

    # ---- the ward at night: the vents, a slow monitor (12 s loop)
    chans = []
    for sd in (0, 1):
        x = lp(noise(n), 350) * 1.0 + bp(noise(n), 600, 2000) * 0.06
        x += 0.03 * np.sin(2 * np.pi * 100 * t + sd)
        for k in range(int(12 / 1.5)):
            x += beep_tone(n, 988, 0.5 + k * 1.5, 0.11, 0.08 if sd == 0 else 0.05)
        chans.append(loopify(x, 0.12))
    save(out, "ward_night.wav", np.stack(chans, 1), peak=0.35)

    # ---- a kitchen fridge (8 s loop)
    n = int(8.0 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        x = (np.sin(2 * np.pi * 50 * t) * 0.5 + np.sin(2 * np.pi * 100 * t + 0.4) * 0.35 + np.sin(2 * np.pi * 150 * t)
             * 0.12) * (0.9 + 0.1 * np.sin(2 * np.pi * 0.23 * t + sd))
        x = x * 0.5 + lp(noise(n), 250) * 0.6 + bp(noise(n), 1500, 5000) * 0.015
        chans.append(loopify(x, 0.1))
    save(out, "fridge.wav", np.stack(chans, 1), peak=0.35)

    # ---- the locker opening: the latch, the hinge, the door's thin steel
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = bp(noise(n), 2000, 9000) * np.exp(-t * 300) * 0.8                          # the latch lifting
    x += modes(n, [1850, 2900, 4300], [0.03, 0.02, 0.015], [0.35, 0.2, 0.1], t0=0.0)
    x += bp(noise(n), 1200, 6000) * np.exp(-np.clip(t - 0.07, 0, None) * 260) * (t > 0.07) * 0.6  # it lets go
    # the hinge: a short dry creak
    f = 380 + 160 * np.clip((t - 0.12) / 0.4, 0, 1) + 30 * np.sin(2 * np.pi * 23 * t)
    cr = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env_ad(np.clip(t - 0.12, 0, None), 0.05, 0.18) * (t > 0.12)
    x += bp(cr, 500, 3500) * 0.22
    # the thin door wobbling as it swings
    x += modes(n, [180, 260, 410, 620], [0.25, 0.2, 0.15, 0.1], [0.25, 0.18, 0.1, 0.06], t0=0.1) * \
        (1 + 0.4 * np.sin(2 * np.pi * 9 * t))
    save(out, "locker_open.wav", stereo(room(x, 0.25), 10), peak=0.55)
    # ...and shutting
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = modes(n, [210, 340, 520, 980, 1620, 2750], [0.3, 0.22, 0.15, 0.1, 0.06, 0.04],
              [0.6, 0.45, 0.3, 0.25, 0.15, 0.08])
    x += lp(noise(n), 1200) * np.exp(-t * 70) * 0.9
    x += modes(n, [2300, 3600], [0.02, 0.015], [0.3, 0.15], t0=0.06) + bp(noise(n), 2500, 9000) * \
        np.exp(-np.clip(t - 0.06, 0, None) * 400) * (t > 0.06) * 0.5               # the latch catching
    save(out, "locker_shut.wav", stereo(room(x, 0.3), 12), peak=0.6)

    # ---- the swing door: air, a squeak of the hinge, the rubber bumper
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    x = bp(noise(n), 200, 1800) * np.sin(np.pi * np.clip(t / 0.7, 0, 1)) ** 2 * 0.35
    f = 700 + 250 * np.sin(np.pi * np.clip(t / 0.35, 0, 1))
    x += np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, 0.04, 0.12) * 0.05
    x += (np.sin(2 * np.pi * (80 + 40 * np.exp(-(t - 0.55) * 40)) * t) * 0.7 + lp(noise(n), 600) * 0.6) * \
        np.exp(-np.clip(t - 0.55, 0, None) * 22) * (t > 0.55)
    save(out, "swing.wav", stereo(room(x, 0.35), 14), peak=0.5)

    # ---- a trainer on lino: the heel, then a little squeak
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    x = lp(noise(n), 700) * np.exp(-t * 60) * 0.8
    tq = np.clip(t - 0.04, 0, None)
    f = 1700 + 900 * np.clip(tq / 0.06, 0, 1)
    x += np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(tq, 0.008, 0.03) * (t > 0.04) * 0.18
    save(out, "shoe.wav", stereo(room(x, 0.3), 6), peak=0.5)

    # ---- a monitor beep; the code alarm
    n = int(0.4 * SR)
    save(out, "beep.wav", stereo(room(beep_tone(n, 988, 0.0, 0.12), 0.3), 5), peak=0.5)
    n = int(2.2 * SR)
    x = np.zeros(n)
    for b in range(4):
        for k in range(3):
            x += beep_tone(n, 1175, 0.02 + b * 0.55 + k * 0.13, 0.09)
        x += beep_tone(n, 880, 0.02 + b * 0.55 + 0.39, 0.09) * 0.8
    x = np.sign(x) * np.abs(x) ** 0.8                                   # a little harsher, like a speaker
    save(out, "code.wav", stereo(room(x, 0.45, times=(0.05, 0.083, 0.12, 0.17, 0.23)), 20), peak=0.55)

    # ---- a paper cup set down
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    x = bp(noise(n), 250, 2500) * np.exp(-t * 90) * 0.8 + np.sin(2 * np.pi * 520 * t) * np.exp(-t * 60) * 0.3
    x += bp(noise(n), 400, 1500) * env_ad(np.clip(t - 0.02, 0, None), 0.02, 0.06) * 0.15   # the coffee moving
    save(out, "cup.wav", stereo(room(x, 0.2), 6), peak=0.45)

    # ---- a sticky note pressed on; a sticker slapped on
    n = int(0.2 * SR)
    t = np.arange(n) / SR
    x = bp(noise(n), 700, 6000) * np.exp(-t * 160) + lp(noise(n), 500) * np.exp(-t * 90) * 0.5
    save(out, "tap.wav", stereo(room(x, 0.15), 4), peak=0.4)
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    x = lp(noise(n), 2500) * np.exp(-t * 110) + np.sin(2 * np.pi * (140 + 80 * np.exp(-t * 60)) * t) * \
        np.exp(-t * 35) * 0.7
    x += grains(n, 0.03, 0.12, 400, 2000, 8000, amp=0.4, dur=(0.0005, 0.002))   # the backing peeling off
    save(out, "slap.wav", stereo(room(x, 0.25), 6), peak=0.55)

    # ---- the magnets on the whiteboard
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    x = bp(noise(n), 2500, 9000) * np.exp(-t * 500) + modes(n, [3100, 4700], [0.02, 0.012], [0.25, 0.1])
    x += lp(noise(n), 900) * np.exp(-t * 120) * 0.4
    save(out, "magnet.wav", stereo(room(x, 0.15), 3), peak=0.45)
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    fr = bp(noise(n), 600, 4000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 13 * t))) * 0.5
    sq = np.sin(2 * np.pi * np.cumsum(1300 + 200 * np.sin(2 * np.pi * 1.3 * t)) / SR) * 0.05
    x = (fr + sq) * np.sin(np.pi * np.clip(t / 1.15, 0, 1)) ** 0.6
    save(out, "slide.wav", stereo(x, 4), peak=0.35)

    # ---- a wrapper crinkling
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for t0, t1, r in ((0.0, 0.18, 1500), (0.24, 0.42, 1100)):
        x += grains(n, t0, t1, r, 2500, 11000, amp=1.0, dur=(0.0005, 0.003)) * env_ad(np.clip(t - t0, 0, None),
                                                                                         0.02, 0.15)
    save(out, "wrapper.wav", stereo(room(x, 0.12), 5), peak=0.4)

    # ---- a clock's hands spinning: ticks speeding up, then slowing down
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    tt = 0.0
    while tt < 0.95:
        rate = 6 + 34 * np.sin(np.pi * tt / 0.95) ** 2
        x += modes(n, [3200, 5100], [0.006, 0.004], [0.5, 0.25], t0=tt)
        tt += 1 / rate
    x += bp(noise(n), 1500, 6000) * np.sin(np.pi * t) ** 2 * 0.05               # the whirr
    save(out, "spin.wav", stereo(room(x, 0.2), 4), peak=0.4)

    # ---- the lights going off: a big switch, the tubes ticking as they die
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = lp(noise(n), 1800) * np.exp(-t * 120) + modes(n, [900, 1700], [0.02, 0.01], [0.3, 0.15])
    for t0 in (0.12, 0.2, 0.33):
        x += modes(n, [5200, 7400], [0.004, 0.003], [0.15, 0.08], t0=t0)
    hum = np.sin(2 * np.pi * 100 * t) * 0.12 * np.exp(-t * 6) * (1 - np.exp(-t * 200))
    save(out, "lights.wav", stereo(room(x + hum, 0.3), 8), peak=0.5)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
