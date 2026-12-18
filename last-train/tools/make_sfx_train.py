"""Procedural sound effects for "The Last Train on New Year's Eve" (no
samples, no AI).

  fw_boom1..3.wav  a firework shell bursting over the city, heard from a
                   station a mile off: the thud, the crack, the echo coming
                   back off the buildings (2.4 s; three sizes)
  fw_whistle.wav   a rocket going up: a hiss that climbs, a thin whistle (0.8 s)
  fw_crackle.wav   the glitter after a crackle shell: a shower of tiny pops
                   that thins out (2.4 s)
  bong.wav         a big church bell far across the city striking midnight (5 s)
  platform.wav     an open-air platform at night in winter: the wind under the
                   canopy, the city's low hum, a fluorescent lamp buzzing
                   (10 s loop)
  summer.wav       the same platform on a summer afternoon: a light breeze,
                   birds, the city far off (10 s loop)
  bus_ride.wav     inside a night bus: the diesel's low throb, the road under
                   the tyres, a rattle now and then (10 s loop)
  bus_away.wav     a bus pulling away from the stop: the air brake released, the
                   engine revving, moving off into the distance (3.5 s)
  bus_in.wav       a bus pulling in: the engine coming closer, the air brakes
                   squealing, the hiss (2.2 s)
  bag.wav          a paper bag of fruit: a hand going in, the paper crinkling
                   (0.8 s)
  peel.wav         a clementine segment pulled off: a soft, wet tear (0.5 s)
  dead.wav         a phone with no battery: two falling tones, then nothing
                   (0.7 s)
  puff.wav         a cold breath let out (0.6 s)

usage: python3 tools/make_sfx_train.py OUT_DIR
"""
import os
import sys

import numpy as np
from scipy.signal import butter, lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "library-book", "tools"))
from make_sfx_p2 import SR, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_book import bp, grains, hp, lp, modes, noise  # noqa: E402

rng = np.random.default_rng(3112)


def loopify(x, f=0.3):
    m = int(f * SR)
    x = x.copy()
    x[:m] = x[:m] * np.linspace(0, 1, m) + x[-m:] * np.linspace(1, 0, m)
    return x[:-m]


def echo(x, k=0.4, times=(0.11, 0.23, 0.37, 0.52, 0.71), fc=2500):
    """the sound coming back off buildings: a few late, dark echoes"""
    y = x.copy()
    for i, d in enumerate(times):
        dn = int(d * SR)
        z = np.zeros_like(x)
        z[dn:] = x[:-dn] * k * 0.75 ** i
        y += lp(z, fc - i * 300)
    return y


def verb(x, k=0.35, times=(0.031, 0.047, 0.071, 0.093, 0.13), fc=3500):
    y = x.copy()
    for i, d in enumerate(times):
        dn = int(d * SR)
        z = np.zeros_like(x)
        z[dn:] = x[:-dn] * k * 0.8 ** i
        y += lp(z, fc - i * 400)
    return y


def boom(size):
    """one firework shell, far off"""
    n = int(2.4 * SR)
    t = np.arange(n) / SR
    t0 = 0.01
    tt = np.clip(t - t0, 0, None)
    f = 46 + 60 * np.exp(-tt / 0.05)                                         # the thud: a falling low sine
    thud = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(tt, 0.004, 0.22 * size) * (t > t0)
    body = lp(noise(n), 400) * env_ad(tt, 0.003, 0.16 * size) * (t > t0) * 0.6
    crack = bp(noise(n), 900, 5000) * env_ad(tt, 0.0005, 0.018) * (t > t0) * 0.5     # the crack (far: soft)
    x = thud * 1.0 + body + crack
    x = lp(x, 3000)
    x = echo(x, 0.42, fc=1800)
    return x


def main(out):
    os.makedirs(out, exist_ok=True)

    # ---- fireworks: three sizes of shell; the rocket; the crackle ----------------------------------------------------
    for k, size in ((1, 0.8), (2, 1.0), (3, 1.35)):
        x = boom(size)
        chans = [x, np.roll(echo(x * 0.6, 0.3, times=(0.13, 0.29, 0.44, 0.63), fc=1500), 300) + x * 0.6]
        save(out, f"fw_boom{k}.wav", np.stack(chans, 1), peak=0.8)

    n = int(0.8 * SR)
    t = np.arange(n) / SR
    g = np.clip(t / 0.05, 0, 1) * np.clip((0.78 - t) / 0.12, 0, 1)
    fc = 900 + 2600 * (t / 0.8) ** 0.7
    hiss = np.zeros(n)
    for a, b in ((0, n // 2), (n // 2, n)):                                  # a climbing band of noise
        mid = float(fc[(a + b) // 2])
        hiss[a:b] = bp(noise(n), mid * 0.7, mid * 1.4)[a:b]
    whistle = np.sin(2 * np.pi * np.cumsum(2200 + 900 * t / 0.8) / SR) * 0.08
    x = (hiss * 0.5 + whistle) * g
    save(out, "fw_whistle.wav", stereo(verb(x, 0.3), 12), peak=0.5)

    n = int(2.4 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        x = np.zeros(n)
        for j in range(24):                                                  # rate falling off over time
            a = 0.05 + j * 0.09
            x += grains(n, a, a + 0.09, 260 * np.exp(-a / 0.9), lo=1500, hi=9000, amp=1.0, dur=(0.0008, 0.003))
        x *= np.exp(-t / 1.1)
        chans.append(verb(x, 0.35))
    save(out, "fw_crackle.wav", np.stack(chans, 1), peak=0.5)

    # ---- the midnight bell ------------------------------------------------------------------------------------------------
    n = int(5.0 * SR)
    t = np.arange(n) / SR
    f0 = 98.0
    parts = [(0.5, 0.5, 3.6), (1.0, 1.0, 2.6), (1.19, 0.6, 2.0), (1.5, 0.45, 1.6), (2.0, 0.5, 1.3), (2.51, 0.3, 0.9),
             (2.66, 0.25, 0.8), (3.01, 0.2, 0.6), (4.07, 0.12, 0.4)]
    x = np.zeros(n)
    for r, a, d in parts:
        x += a * np.sin(2 * np.pi * f0 * r * t + rng.uniform(0, 6)) * np.exp(-t / d)
    x += bp(noise(n), 300, 3000) * env_ad(t, 0.001, 0.02) * 0.4                     # the clapper
    x *= np.clip(t / 0.004, 0, 1)
    x = lp(x, 2400)
    x = echo(x, 0.35, times=(0.19, 0.41, 0.66), fc=1600)
    save(out, "bong.wav", stereo(x, 900), peak=0.7)

    # ---- the platform at night: wind under the canopy, the city's hum, a lamp buzzing -------------------------------------
    n = int(10.3 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        gust = 0.55 + 0.45 * np.sin(2 * np.pi * (0.11 * t + 0.3 * c)) * np.sin(2 * np.pi * 0.047 * t + c)
        wind = bp(noise(n), 120, 900) * gust * 0.5
        whine = bp(noise(n), 1100, 1600) * np.clip(gust - 0.6, 0, 1) * 0.4             # the wind in the canopy
        city = lp(noise(n), 160) * 0.8
        buzz = sum(np.sin(2 * np.pi * 100 * k * t) / k ** 1.5 for k in range(1, 7)) * 0.012
        x = wind + whine + city + buzz
        chans.append(loopify(x))
    save(out, "platform.wav", np.stack(chans, 1), peak=0.35)

    # ---- the platform in summer: a breeze, birds, the city far off ----------------------------------------------------
    chans = []
    for c in range(2):
        breeze = bp(noise(n), 200, 1800) * (0.5 + 0.3 * np.sin(2 * np.pi * 0.09 * t + c)) * 0.25
        city = lp(noise(n), 200) * 0.5
        birds = np.zeros(n)
        tt = 0.3 + 0.4 * c
        while tt < 9.6:
            f1 = rng.uniform(2800, 4600)
            for j in range(int(rng.integers(2, 5))):                              # a little phrase of chirps
                a = tt + j * rng.uniform(0.09, 0.14)
                d = rng.uniform(0.04, 0.08)
                m = (t >= a) & (t < a + d)
                u = (t[m] - a) / d
                f = f1 * (1 + 0.35 * np.sin(np.pi * u)) * (0.92 if j % 2 else 1.0)
                birds[m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 2 * rng.uniform(0.3, 0.8)
            tt += rng.uniform(0.9, 2.2)
        x = breeze + city + birds * 0.08
        chans.append(loopify(x))
    save(out, "summer.wav", np.stack(chans, 1), peak=0.35)

    # ---- inside the night bus ----------------------------------------------------------------------------------------------
    chans = []
    for c in range(2):
        throb = np.sin(2 * np.pi * 34 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 8.5 * t)) * 0.5
        throb += np.sin(2 * np.pi * 68 * t + 0.4) * 0.2
        road = lp(noise(n), 320) * 0.9 + bp(noise(n), 400, 1400) * 0.12
        rattle = grains(n, 0.0, 10.3, 6, lo=1800, hi=6000, amp=0.5, dur=(0.002, 0.006))
        x = throb + road + rattle
        chans.append(loopify(x))
    save(out, "bus_ride.wav", np.stack(chans, 1), peak=0.4)

    # ---- a bus pulling away: the brake released, the engine revving, off into the distance ---------------------------------
    n = int(3.5 * SR)
    t = np.arange(n) / SR
    rel = hp(noise(n), 1500) * env_ad(t - 0.02, 0.01, 0.12) * (t > 0.02) * 0.6         # pshh
    rpm = 28 + 30 * np.clip((t - 0.25) / 1.2, 0, 1) ** 0.8 - 10 * np.clip((t - 1.6) / 0.25, 0, 1) \
        + 12 * np.clip((t - 1.85) / 1.0, 0, 1)
    ph = 2 * np.pi * np.cumsum(rpm) / SR
    eng = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph + 1)) * (0.6 + 0.4 * np.sin(4 * ph))
    eng += bp(noise(n), 80, 600) * 0.4
    away = np.clip((t - 0.2) / 0.5, 0, 1) * np.exp(-np.clip(t - 1.4, 0, None) / 1.0)
    x = rel + lp(eng * away, 900) * 0.7
    save(out, "bus_away.wav", stereo(verb(x, 0.25), 20), peak=0.6)

    # ---- a bus pulling in: closer, the brakes squeal, the hiss ---------------------------------------------------------------
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    rpm = 36 - 12 * np.clip(t / 1.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(rpm) / SR
    eng = (np.sin(ph) + 0.5 * np.sin(2 * ph)) * (0.6 + 0.4 * np.sin(4 * ph)) + bp(noise(n), 80, 600) * 0.4
    near = np.clip(t / 1.0, 0, 1) ** 1.5 * np.clip((2.1 - t) / 0.6, 0, 1)
    sq = np.sin(2 * np.pi * np.cumsum(2400 + 120 * np.sin(2 * np.pi * 9 * t)) / SR) \
        * np.clip((t - 0.9) / 0.1, 0, 1) * np.clip((1.45 - t) / 0.15, 0, 1) * 0.05           # the brakes
    hs = hp(noise(n), 1800) * env_ad(t - 1.5, 0.01, 0.25) * (t > 1.5) * 0.5               # pshhh
    x = lp(eng * near, 900) * 0.6 + sq + hs
    save(out, "bus_in.wav", stereo(verb(x, 0.25), 20), peak=0.6)

    # ---- the paper bag: a hand going in, the paper crinkling ---------------------------------------------------------------
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a, d, amp in ((0.02, 0.14, 1.0), (0.2, 0.1, 0.7), (0.34, 0.16, 0.9), (0.55, 0.12, 0.5)):
        e = np.sin(np.pi * np.clip((t - a) / d, 0, 1)) ** 0.8
        x += bp(noise(n), 1200, 7000) * e * 0.25 * amp
        x += grains(n, a, a + d, 220, lo=1500, hi=8000, amp=0.9 * amp)
    x += modes(n, [180, 330], [0.03, 0.02], [0.25, 0.12], t0=0.36)                       # the fruit knocks
    save(out, "bag.wav", stereo(verb(x, 0.15), 6), peak=0.45)

    # ---- a segment pulled off: a soft, wet tear ---------------------------------------------------------------------------
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    e = np.sin(np.pi * np.clip((t - 0.03) / 0.22, 0, 1)) ** 1.2
    x = bp(noise(n), 1500, 6000) * e * 0.25
    x += grains(n, 0.04, 0.25, 900, lo=2500, hi=9000, amp=0.6, dur=(0.0004, 0.0015))     # the pith fibres
    x += bp(noise(n), 3000, 9000) * env_ad(t - 0.26, 0.002, 0.03) * (t > 0.26) * 0.3      # the last bit lets go
    save(out, "peel.wav", stereo(x, 4), peak=0.35)

    # ---- a dead phone: two falling tones ------------------------------------------------------------------------------------
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a, f in ((0.0, 880.0), (0.2, 587.3)):
        gg = np.clip((t - a) / 0.006, 0, 1) * np.clip((a + 0.16 - t) / 0.03, 0, 1)
        x += (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * gg
    gg = np.clip((t - 0.4) / 0.01, 0, 1) * np.clip((0.66 - t) / 0.1, 0, 1)
    x += np.sin(2 * np.pi * np.cumsum(440 - 260 * np.clip((t - 0.4) / 0.25, 0, 1)) / SR) * gg * 0.5    # ...off
    save(out, "dead.wav", stereo(verb(lp(x, 5000), 0.1), 3), peak=0.4)

    # ---- a cold breath let out ---------------------------------------------------------------------------------------------
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    e = np.clip(t / 0.06, 0, 1) * np.exp(-np.clip(t - 0.06, 0, None) / 0.2)
    x = bp(noise(n), 500, 3500) * e
    save(out, "puff.wav", stereo(x, 8), peak=0.3)


if __name__ == "__main__":
    main(sys.argv[1])
