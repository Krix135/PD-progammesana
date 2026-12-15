"""Procedural sound effects for "The Wrong Number" (no samples, no AI).

  recv.wav       a text arriving: two soft glassy notes (0.6 s)
  sent.wav       a text going out: a quick airy "fwip" up (0.35 s)
  taps.wav       six keyboard taps, one every 0.12 s, each a little
                 different (the mix cuts one out per key) (0.8 s)
  buzz.wav       a phone vibrating in a hand: two pulses of the motor,
                 the case rattling (1.1 s)
  pop.wav        an emoji bubble popping up: a round little bloop (0.25 s)
  door.wav       an apartment door: the handle, the latch, the hinge's creak,
                 the air (1.2 s)
  lift_ding.wav  the lift arriving: one soft bell (1.8 s)
  lift_doors.wav the lift doors sliding: the motor, the rollers, the stop (1.3 s)
  lift_hum.wav   inside the lift: the motor's hum, the air, a cable's
                 creak (8 s loop)
  toaster.wav    a toaster popping: the spring, the clack, the toast (0.7 s)
  smoke.wav      a smoke alarm going off: three sharp beeps (1.1 s)
  shower.wav     a shower running: the spray, the drops, the tray (8 s loop)
  sing.wav       a man singing in the shower, badly: "la, la, LAAA, oh
                 yeah" sliding past every note (a formant voice) (4.6 s)
  knock.wav      knock knock, on a wall (0.8 s)
  wallhit.wav    ONE WALL: a deep thump through a wall, the plaster
                 rattling (1.4 s)
  route.wav      a text flying up to the mast and down to the next flat:
                 a chirp up, a ping, a chirp down (1.6 s)
  night_in.wav   a flat at 2 a.m.: the fridge, the air, the city far
                 off through the window (12 s loop)
  hall.wav       the corridor: the ventilation, the building, the street
                 far below (10 s loop)

usage: python3 tools/make_sfx_wrong.py OUT_DIR
"""
import math
import os
import sys

import numpy as np
from scipy.signal import lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "library-book", "tools"))
from make_sfx_p2 import SR, save  # noqa: E402
from make_sfx_p3 import bloops, env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402
from make_sfx_book import bp, flap, grains, hp, lp, modes, noise  # noqa: E402

rng = np.random.default_rng(204)


def tone(n, f, t0=0.0, decay=0.3, attack=0.002, partials=((1, 1.0, 1.0),)):
    """a struck tone: (ratio, amp, decay factor) partials"""
    t = np.arange(n) / SR - t0
    m = t >= 0
    x = np.zeros(n)
    for r, a, dk in partials:
        x[m] += a * np.sin(2 * np.pi * f * r * t[m]) * np.exp(-t[m] / (decay * dk))
    return x * np.clip(t / attack, 0, 1) * m


def chirp(n, f0, f1, t0, t1, amp=1.0, curve=1.0):
    t = np.arange(n) / SR
    u = np.clip((t - t0) / (t1 - t0), 0, 1) ** curve
    f = f0 + (f1 - f0) * u
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = ((t >= t0) & (t <= t1)) * np.sin(np.pi * np.clip((t - t0) / (t1 - t0), 0, 1)) ** 0.6
    return np.sin(ph) * e * amp


def stick_slip(n, rate_fn, fc, q_lo, q_hi, amp_fn):
    x = np.zeros(n)
    t = 0.0
    while t < n / SR - 0.01:
        a = int(t * SR)
        x[a] += amp_fn(t) * rng.uniform(0.6, 1.0)
        t += 1.0 / max(20.0, rate_fn(t)) * rng.uniform(0.93, 1.07)
    return bp(x, q_lo, q_hi) * 3 + bp(x, fc * 0.9, fc * 1.1) * 2


def reson(x, f, bw):
    """a two-pole resonator (one formant)"""
    r = math.exp(-math.pi * bw / SR)
    a = [1.0, -2 * r * math.cos(2 * math.pi * f / SR), r * r]
    return lfilter([1 - r], a, x)


VOWELS = {"a": [(760, 90, 1.0), (1180, 110, 0.5), (2600, 160, 0.18)],
          "o": [(520, 80, 1.0), (880, 100, 0.55), (2500, 160, 0.12)],
          "e": [(420, 80, 1.0), (1950, 120, 0.4), (2700, 160, 0.2)],
          "u": [(330, 70, 1.0), (800, 90, 0.35), (2300, 160, 0.08)]}


def voice(notes):
    """a formant voice singing (vowel, f0 start, f0 target, t0, t1, loud): it
    scoops up into each note and never quite lands on it"""
    total = max(n[4] for n in notes) + 0.4
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for vw, fa, fb, t0, t1, loud in notes:
        m = (t >= t0 - 0.02) & (t < t1 + 0.12)
        tt = t[m] - t0
        L = t1 - t0
        scoop = fa + (fb - fa) * (1 - np.exp(-np.clip(tt, 0, None) / 0.09))
        vib = 1 + 0.012 * np.sin(2 * np.pi * 5.2 * tt) * np.clip((tt - 0.25) / 0.2, 0, 1)
        sag = 1 - 0.025 * np.clip((tt - L * 0.6) / (L * 0.4 + 1e-3), 0, 1)        # going flat at the end
        f0 = scoop * vib * sag
        ph = np.cumsum(f0) / SR
        src = 2 * (ph % 1.0) - 1                                                   # a buzzy saw: the vocal folds
        src = lp(src, 3500) + 0.04 * noise(m.sum())                                 # + breath
        env = np.clip(tt / 0.06, 0, 1) * np.clip((L + 0.1 - tt) / 0.12, 0, 1)
        if loud > 1.0:                                                             # the big note cracks
            env *= 1 + 0.25 * np.sin(2 * np.pi * 9 * tt) * (tt > L * 0.5)
        y = sum(reson(src, f, bw) * a for f, bw, a in VOWELS[vw])
        seg = np.zeros(n)
        seg[m] = y * env * loud
        out += seg
    return out


def main(out):
    os.makedirs(out, exist_ok=True)

    # a text arriving: two soft glassy notes
    n = int(0.6 * SR)
    glass = ((1, 1.0, 1.0), (2.76, 0.35, 0.4), (5.4, 0.12, 0.2))
    x = tone(n, 1568, 0.0, 0.22, partials=glass) + tone(n, 2093, 0.085, 0.3, partials=glass) * 0.9
    save(out, "recv.wav", stereo(room(x, 0.08), 6), peak=0.6)

    # a text going out: fwip
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    air = np.zeros(n)
    for i in range(8):                                    # a band of air sweeping up
        lo = 700 * 1.35 ** i
        seg = bp(noise(n), lo, lo * 1.5) * np.exp(-((t - 0.02 - 0.014 * i) / 0.025) ** 2)
        air += seg
    x = air * 0.6 + chirp(n, 520, 1500, 0.01, 0.13, 0.35, curve=0.7)
    save(out, "sent.wav", stereo(x, 8), peak=0.55)

    # keyboard taps: six, a little different each
    n = int(0.8 * SR)
    x = np.zeros(n)
    for i in range(6):
        t0 = 0.02 + 0.12 * i
        k = rng.uniform(0.9, 1.15)
        x += modes(n, [2300 * k, 3900 * k, 6100 * k], [0.004, 0.003, 0.002], [0.6, 0.35, 0.2], t0=t0)
        x += modes(n, [190 * k, 420 * k], [0.012, 0.006], [0.5, 0.2], t0=t0)        # the glass under the thumb
    save(out, "taps.wav", stereo(x, 4), peak=0.6)

    # the phone buzzing in a hand: two pulses
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    f = 165 + 6 * np.sin(2 * np.pi * 3 * t)
    motor = np.sin(2 * np.pi * np.cumsum(f) / SR)
    motor = np.sign(motor) * np.abs(motor) ** 0.5                           # the off-centre weight: buzzy
    gate = np.zeros(n)
    for a, b in ((0.02, 0.42), (0.6, 1.0)):
        gate += np.clip((t - a) / 0.02, 0, 1) * np.clip((b - t) / 0.03, 0, 1)
    rattle = bp(noise(n), 1500, 5000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * f / 2 * t))) * 0.3
    x = (lp(motor, 1200) + rattle) * gate
    save(out, "buzz.wav", stereo(x, 3), peak=0.7)

    # an emoji popping up: bloop
    n = int(0.25 * SR)
    x = chirp(n, 380, 980, 0.0, 0.06, 1.0, curve=0.5) * np.exp(-np.arange(n) / SR / 0.05)
    x += modes(n, [1900], [0.01], [0.15])
    save(out, "pop.wav", stereo(x, 5), peak=0.55)

    # an apartment door: the handle, the latch, the hinge, the air
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    handle = modes(n, [1800, 2900, 4400], [0.02, 0.015, 0.01], [0.5, 0.35, 0.2], t0=0.03)
    latch = modes(n, [1200, 2100, 3500], [0.03, 0.02, 0.012], [0.8, 0.5, 0.3], t0=0.16)
    latch += lp(noise(n), 900) * env_ad(np.clip(t - 0.16, 0, None), 0.002, 0.02) * (t >= 0.16) * 0.6
    creak = stick_slip(n, lambda tt: 90 + 110 * math.sin(math.pi * min(1, max(0, (tt - 0.25) / 0.7))), 700, 300,
                       2000, lambda tt: 0.6 * math.sin(math.pi * min(1, max(0, (tt - 0.25) / 0.7))))
    whoosh = lp(noise(n), 400) * np.sin(np.pi * np.clip((t - 0.25) / 0.8, 0, 1)) * 0.6
    save(out, "door.wav", stereo(room(handle + latch + lp(creak, 3000) * 0.35 + whoosh, 0.15), 9), peak=0.65)

    # the lift arriving: one soft bell
    n = int(1.8 * SR)
    bell = ((1, 1.0, 1.0), (2.0, 0.4, 0.6), (2.98, 0.25, 0.4), (4.2, 0.12, 0.25), (5.4, 0.06, 0.15))
    x = tone(n, 988, 0.0, 0.9, partials=bell)
    save(out, "lift_ding.wav", stereo(room(x, 0.2), 10), peak=0.6)

    # the lift doors sliding
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    slide = np.sin(np.pi * np.clip((t - 0.05) / 0.95, 0, 1))
    rumble = lp(noise(n), 260) * slide * 1.4
    rollers = bp(noise(n), 800, 2500) * slide * 0.12 * (1 + 0.5 * np.sin(2 * np.pi * 23 * t))
    whine = np.sin(2 * np.pi * np.cumsum(240 + 60 * slide) / SR) * slide * 0.08
    stop = modes(n, [140, 330, 820], [0.06, 0.04, 0.02], [0.7, 0.4, 0.2], t0=1.0)
    save(out, "lift_doors.wav", stereo(rumble + rollers + whine + stop, 14), peak=0.6)

    # inside the lift: the motor's hum, the air, a cable creaking now and then
    n = int(8.4 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        hum = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f, a in ((60, 0.5), (120, 0.35), (180, 0.12),
                                                                                  (300, 0.05)))
        air = lp(noise(n), 500) * 0.5 + bp(noise(n), 2000, 6000) * 0.02
        cr = np.zeros(n)
        for t0 in (2.1 + c * 0.2, 5.8):
            cr += stick_slip(n, lambda tt: 60.0, 600, 300, 1500,
                             lambda tt, t0=t0: 0.25 * math.sin(math.pi * min(1, max(0, (tt - t0) / 0.5))))
        chans.append(loopify(hum * 0.5 + air + lp(cr, 2000) * 0.2, 0.3))
    save(out, "lift_hum.wav", np.stack(chans, 1), peak=0.4)

    # a toaster popping
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    spring = np.sin(2 * np.pi * np.cumsum(330 + 40 * np.exp(-t / 0.05) * np.sin(2 * np.pi * 30 * t)) / SR)
    spring *= env_ad(t, 0.002, 0.12) * 0.4
    clack = modes(n, [900, 1700, 2600, 4100], [0.05, 0.03, 0.02, 0.01], [0.9, 0.6, 0.4, 0.2], t0=0.002)
    toast = flap(n, 0.06, amp=0.5, lo=400, hi=3000, decay=0.02) + flap(n, 0.32, amp=0.3, lo=300, hi=2500, decay=0.02)
    save(out, "toaster.wav", stereo(room(spring + clack + toast, 0.12), 7), peak=0.65)

    # the smoke alarm: three sharp beeps
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    gate = np.zeros(n)
    for i in range(3):
        a = 0.01 + 0.36 * i
        gate += np.clip((t - a) / 0.004, 0, 1) * np.clip((a + 0.22 - t) / 0.004, 0, 1)
    sq = np.sign(np.sin(2 * np.pi * 3150 * t)) * 0.6 + np.sin(2 * np.pi * 3150 * t) * 0.4
    save(out, "smoke.wav", stereo(room(lp(sq, 7000) * gate, 0.25), 11), peak=0.5)

    # the shower: the spray, the drops, the tray
    n = int(8.4 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        fl = 0.8 + 0.2 * np.clip(lp(noise(n), 2) * 12, -1, 1)
        spray = (hp(noise(n), 1200) * 0.5 + bp(noise(n), 300, 1200) * 0.35) * fl
        drops = bloops(n, 260, 8.4, 900, 3200, 0.25)
        tray = lp(noise(n), 160) * 0.5
        chans.append(loopify(spray + drops + tray, 0.3))
    save(out, "shower.wav", np.stack(chans, 1), peak=0.45)

    # him, singing in the shower: la, la, LAAA, oh yeah -- missing every note
    g3, a3, b3, d4 = 196.0, 220.0, 247.0, 293.7
    flat = 2 ** (-45 / 1200)                                     # most of a quarter-tone flat
    notes = [("a", g3 * 0.94, g3 * flat, 0.05, 0.42, 0.8),
             ("a", a3 * 0.92, a3 * flat, 0.5, 0.86, 0.8),
             ("a", b3 * 0.9, d4 * 1.04, 0.95, 2.05, 1.25),       # the big note: overshoots, cracks
             ("o", b3 * 1.05, b3 * flat, 2.2, 2.75, 0.9),
             ("e", a3, a3 * flat, 2.82, 3.15, 0.8),
             ("a", g3 * 1.06, g3 * 0.86, 3.2, 4.15, 0.95)]        # ...and slides off the end
    x = voice(notes)
    save(out, "sing.wav", stereo(room(x, 0.35, times=(0.017, 0.029, 0.041, 0.058, 0.077)), 13), peak=0.6)

    # knock knock, on a wall
    n = int(0.8 * SR)
    x = np.zeros(n)
    for t0, g in ((0.02, 1.0), (0.24, 0.85)):
        x += modes(n, [95, 150, 240, 410, 690], [0.06, 0.05, 0.035, 0.02, 0.012], [1.0, 0.7, 0.5, 0.35, 0.2],
                   t0=t0) * g
        x += flap(n, t0, amp=0.25 * g, lo=600, hi=3000, decay=0.006)
    save(out, "knock.wav", stereo(room(x, 0.1), 6), peak=0.7)

    # ONE WALL: a deep thump through the wall, the plaster rattling
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * np.cumsum(38 + 50 * np.exp(-t / 0.06)) / SR) * env_ad(t, 0.003, 0.35)
    board = modes(n, [110, 170, 260, 390], [0.12, 0.09, 0.06, 0.04], [0.7, 0.5, 0.35, 0.2], t0=0.002)
    dust = grains(n, 0.05, 0.9, 140, lo=1500, hi=7000, amp=0.25) * np.exp(-t / 0.3)
    save(out, "wallhit.wav", stereo(thump * 1.4 + board + dust, 10), peak=0.8)

    # a text flying up to the mast and down to the next flat
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    up = chirp(n, 700, 2600, 0.0, 0.62, 0.35, curve=1.6)
    down = chirp(n, 2600, 900, 0.82, 1.45, 0.3, curve=0.6)
    ping = tone(n, 3136, 0.66, 0.18, partials=((1, 1.0, 1.0), (2.76, 0.2, 0.3)))
    air = bp(noise(n), 1500, 7000) * (np.sin(np.pi * np.clip(t / 0.62, 0, 1)) +
                                      np.sin(np.pi * np.clip((t - 0.82) / 0.63, 0, 1))) * 0.08
    save(out, "route.wav", np.stack([up + ping * 0.4 + down * 0.5 + air, up * 0.5 + ping * 0.4 + down + air], 1),
         peak=0.55)

    # a flat at 2 a.m.: the fridge, the air, the city far off through the window
    n = int(12.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        fridge = (np.sin(2 * np.pi * 50 * t) * 0.3 + np.sin(2 * np.pi * 100 * t + c) * 0.2) * 0.25
        air = lp(noise(n), 700) * 0.35 + hp(noise(n), 4000) * 0.01
        city = lp(noise(n), 180) * (0.6 + 0.4 * np.clip(lp(noise(n), 0.3) * 30, -1, 1))
        car = lp(noise(n), 900) * np.exp(-((t - (4.0 + 3.5 * c)) / 1.1) ** 2) * 0.5       # one car, far below
        chans.append(loopify(fridge + air + city * 0.8 + car, 0.3))
    save(out, "night_in.wav", np.stack(chans, 1), peak=0.4)

    # the corridor: the ventilation, the building, the street far below
    n = int(10.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        vent = lp(noise(n), 900) * 0.4 + bp(noise(n), 200, 600) * 0.2
        hum = np.sin(2 * np.pi * 120 * t) * 0.03 + np.sin(2 * np.pi * 240 * t + c) * 0.01
        street = lp(noise(n), 250) * (0.5 + 0.5 * np.clip(lp(noise(n), 0.4) * 25, -1, 1)) * 0.5
        chans.append(loopify(vent + hum + street, 0.3))
    save(out, "hall.wav", np.stack(chans, 1), peak=0.4)
    print("sfx ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
