"""Procedural sound effects for "The Last Bus" (no samples, no AI).

  bus_int.wav    inside a night bus on the move: the diesel's low throb, tyre
                 and road rumble, a loose panel rattling now and then, rain
                 drumming on the roof (10 s loop)
  rain.wav       rain on a street at night: the hiss, drips off things, a
                 gutter running (10 s loop)
  idle.wav       a bus standing at a stop, engine ticking over (6 s loop)
  ding.wav       the STOP button's bell: one bright electronic "bing"
  press.wav      the button pressed (a plastic click)
  crumple.wav    a sheet of notebook paper crushed into a ball (0.9 s)
  toss.wav       the ball landing on the floor
  buzz.wav       a phone vibrating twice on a desk (1.1 s)
  beeps.wav      the doors' warning beeps (3 short beeps, 1.0 s)
  hiss.wav       the doors: a burst of air and the leaves sliding (1.0 s)
  thunk.wav      the doors meeting
  pull_away.wav  the bus pulling away: the engine revving up and moving off,
                 receding into the rain (4.5 s)
  pass.wav       a bus going by in the rain, left to right (3.5 s)
  wetstep.wav    one footstep on wet pavement: the heel, a little splash
  land.wav       two feet landing in a puddle after a jump (0.9 s)

usage: python3 tools/make_sfx_bus.py OUT_DIR
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
from make_sfx_p2 import SR, bp, lp, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402

rng = np.random.default_rng(2340)


def grains(n, t0, t1, rate, lo=1500, hi=9000, amp=1.0, dur=(0.001, 0.004)):
    """a train of tiny clicks between t0 and t1 (s)"""
    x = np.zeros(n)
    tt = t0
    while tt < t1:
        a = int(tt * SR)
        L = max(2, int(SR * rng.uniform(*dur)))
        if a + L < n:
            x[a:a + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.3, 1.0)
        tt += rng.exponential(1 / rate)
    return bp(x, lo, hi) * amp


def drops(n, rate, lo=1800, hi=5200, amp=1.0):
    """single drops: short sine 'plips' whose pitch rises"""
    x = np.zeros(n)
    tt = rng.exponential(1 / rate)
    while tt < n / SR - 0.06:
        a = int(tt * SR)
        L = int(0.05 * SR)
        u = np.arange(L) / SR
        f = rng.uniform(lo, hi) * (1 + 4 * u)
        x[a:a + L] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 90) * rng.uniform(0.2, 1.0)
        tt += rng.exponential(1 / rate)
    return x * amp


def engine(n, f0, throb=1.0):
    """a diesel's low, uneven throb: pulses at the firing rate"""
    t = np.arange(n) / SR
    f = f0 * (1 + 0.01 * np.sin(2 * np.pi * 0.3 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * 0.6 + np.sin(2 * ph + 0.3) * 0.35 + np.sin(3 * ph + 1.1) * 0.2 + np.sin(0.5 * ph) * 0.3 * throb
    x *= 0.75 + 0.25 * np.sign(np.sin(ph * 0.5))           # the uneven firing
    return lp(x, 400)


def main(out):
    os.makedirs(out, exist_ok=True)

    # inside the bus, moving: 10 s loop
    n = int(10.0 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        x = engine(n, 31.0 + sd * 0.4) * 0.9
        x += lp(rng.normal(0, 1, n), 160) * 2.2                     # tyres on wet tarmac
        x += bp(rng.normal(0, 1, n), 300, 1200) * 0.10 * (0.7 + 0.3 * np.sin(2 * np.pi * t / 3.3 + sd))
        x += bp(rng.normal(0, 1, n), 2500, 9000) * 0.05             # the rain's hiss through the shell
        x += grains(n, 0.0, 10.0, 70, 1500, 6000, amp=0.35, dur=(0.002, 0.008))   # rain on the roof
        # a loose panel: little rattles when the road is rough
        for t0 in (1.3, 4.1, 4.4, 7.6, 8.9):
            x += grains(n, t0 + 0.05 * sd, t0 + 0.25, 90, 900, 4000, amp=0.7, dur=(0.003, 0.01))
        chans.append(loopify(x, 0.12))
    save(out, "bus_int.wav", np.stack(chans, 1), peak=0.5)

    # rain on a street at night: 10 s loop
    chans = []
    for sd in (0, 1):
        x = bp(rng.normal(0, 1, n), 1200, 9000) * 0.45
        x += bp(rng.normal(0, 1, n), 250, 1200) * 0.25 * (0.8 + 0.2 * np.sin(2 * np.pi * t / 5.0 + sd))
        x += grains(n, 0.0, 10.0, 500, 2000, 9000, amp=0.5, dur=(0.0008, 0.003))
        x += drops(n, 3.0, amp=0.25)
        x += bp(rng.normal(0, 1, n), 400, 1600) * 0.10 * (0.6 + 0.4 * lp(rng.normal(0, 1, n), 2) * 30).clip(0, 2)
        chans.append(loopify(x, 0.12))
    save(out, "rain.wav", np.stack(chans, 1), peak=0.45)

    # a bus standing at the stop: 6 s loop
    n = int(6.0 * SR)
    x = engine(n, 24.0, 1.4) * 1.0 + lp(rng.normal(0, 1, n), 120) * 0.6
    x += bp(rng.normal(0, 1, n), 1500, 5000) * 0.02
    save(out, "idle.wav", np.stack([loopify(x), loopify(np.roll(x, 900))], 1), peak=0.45)

    # the STOP bell: a bright electronic bing (two partials, a little beat)
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 1572 * t) + 0.25 * np.sin(2 * np.pi * 3136 * t)
         * np.exp(-t * 6)) * np.exp(-t * 2.8) * np.clip(t / 0.004, 0, 1)
    save(out, "ding.wav", stereo(room(x, 0.25), 6), peak=0.6)
    n = int(0.1 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 1200, 6000) * np.exp(-t * 260) + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 150) * 0.3
    save(out, "press.wav", stereo(x, 2), peak=0.4)

    # paper crushed into a ball: bursts of crackle, denser and drier as it tightens
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for t0, t1, r in ((0.0, 0.22, 900), (0.26, 0.5, 1400), (0.55, 0.78, 2200)):
        x += grains(n, t0, t1, r, 1200, 9000, amp=1.0, dur=(0.001, 0.006)) * env_ad(np.clip(t - t0, 0, None), 0.02, 0.2)
    x += bp(rng.normal(0, 1, n), 400, 2500) * env_ad(t, 0.05, 0.4) * 0.18
    save(out, "crumple.wav", stereo(room(x, 0.12), 8), peak=0.5)
    # ...and the ball landing on the floor
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 300, 3000) * np.exp(-t * 60) + grains(n, 0.01, 0.06, 900, 2000, 8000, amp=0.6)
    save(out, "toss.wav", stereo(room(x, 0.15), 6), peak=0.4)

    # the phone vibrating on a wooden desk: bzzz... bzzz
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    gate = ((t % 0.55) < 0.32).astype(float)
    gate = lp(gate, 80)
    x = np.sign(np.sin(2 * np.pi * 165 * t)) * 0.5 + np.sin(2 * np.pi * 330 * t) * 0.3
    x = bp(x, 120, 2500) * gate + bp(rng.normal(0, 1, n), 800, 3000) * gate * 0.15
    save(out, "buzz.wav", stereo(room(x, 0.15), 4), peak=0.4)

    # the doors' warning beeps
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k in range(3):
        u = t - k * 0.3
        m = (u >= 0) & (u < 0.16)
        x[m] += (np.sin(2 * np.pi * 2093 * u[m]) * 0.7 + np.sign(np.sin(2 * np.pi * 2093 * u[m])) * 0.2) * \
            np.clip(u[m] / 0.004, 0, 1) * np.clip((0.16 - u[m]) / 0.01, 0, 1)
    save(out, "beeps.wav", stereo(room(lp(x, 6000), 0.2), 3), peak=0.4)

    # the doors: a burst of air, the leaves sliding on their rails
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 1500, 9000) * env_ad(t, 0.01, 0.18) * 0.9
    x += bp(rng.normal(0, 1, n), 150, 900) * env_ad(np.clip(t - 0.1, 0, None), 0.08, 0.35) * 0.5 * (t > 0.1)
    x += grains(n, 0.12, 0.7, 120, 600, 3000, amp=0.4, dur=(0.004, 0.012))
    save(out, "hiss.wav", stereo(room(x, 0.2), 10), peak=0.5)
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 14) + bp(rng.normal(0, 1, n), 200, 3000) \
        * np.exp(-t * 80) * 0.6
    save(out, "thunk.wav", stereo(room(x, 0.2), 8), peak=0.6)

    # the bus pulling away: revs up, gears in, rolls off into the rain
    n = int(4.5 * SR)
    t = np.arange(n) / SR
    f = 24 + 26 * np.clip(t / 1.4, 0, 1) - 8 * np.clip((t - 1.5) / 0.3, 0, 1) + 12 * np.clip((t - 1.8) / 2.0, 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) * 0.6 + np.sin(2 * ph) * 0.35 + np.sin(3 * ph) * 0.2) * (0.75 + 0.25 * np.sign(np.sin(ph * 0.5)))
    x = lp(x, 500) + lp(rng.normal(0, 1, n), 200) * 1.2 * np.clip(t / 2.0, 0, 1)
    x += bp(rng.normal(0, 1, n), 1500, 8000) * env_ad(t, 0.02, 0.3) * 0.3   # the brakes letting go
    far = np.clip(1 - (t - 1.6) / 2.9, 0.05, 1) ** 1.6
    x = x * env_ad(t, 0.15, 99) * far
    save(out, "pull_away.wav", stereo(x, 30), peak=0.6)

    # a bus going by, left to right
    n = int(3.5 * SR)
    t = np.arange(n) / SR
    near = np.exp(-((t - 1.6) / 0.8) ** 2)
    f = 36 * (1 + 0.06 * np.tanh((1.6 - t) * 2))                          # a touch of doppler
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = lp(np.sin(ph) * 0.6 + np.sin(2 * ph) * 0.35 + np.sin(3 * ph) * 0.2, 500)
    x += lp(rng.normal(0, 1, n), 300) * 1.4 + bp(rng.normal(0, 1, n), 1500, 7000) * 0.35   # tyres in the wet
    x *= 0.15 + 0.85 * near
    pan = np.clip((t - 0.2) / 2.8, 0, 1)
    L, R = x * np.cos(pan * np.pi / 2), x * np.sin(pan * np.pi / 2)
    save(out, "pass.wav", np.stack([L, R], 1), peak=0.6)

    # a footstep on wet pavement
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 60, 500) * np.exp(-t * 45) * 0.9
    x += grains(n, 0.01, 0.12, 1500, 1500, 8000, amp=0.9, dur=(0.0008, 0.003)) * np.exp(-t * 20)
    x += drops(n, 30, 1500, 3500, amp=0.15)
    save(out, "wetstep.wav", stereo(x, 6), peak=0.5)
    # landing in a puddle
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (60 + 50 * np.exp(-t * 30)) * t) * np.exp(-t * 16) * 0.8
    x += bp(rng.normal(0, 1, n), 80, 700) * np.exp(-t * 30) * 0.8
    x += grains(n, 0.01, 0.35, 2200, 1200, 9000, amp=1.2, dur=(0.0008, 0.004)) * np.exp(-t * 7)
    x += drops(n, 40, 1200, 3800, amp=0.3) * np.exp(-t * 3)
    save(out, "land.wav", stereo(room(x, 0.15), 12), peak=0.6)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
