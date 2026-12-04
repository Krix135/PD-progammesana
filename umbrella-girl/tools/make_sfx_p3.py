"""Procedural sound effects for Part 3 (no samples, no AI): the bus splash,
running footsteps in puddles, chalk on a slate, a tape rewind, an old film
projector (under the flashback), an umbrella opening and rain on its nylon.

usage: python3 tools/make_sfx_p3.py OUT_DIR
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx_p2 import SR, bp, lp, save  # noqa: E402

rng = np.random.default_rng(33)


def env_ad(t, attack, decay):
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def bloops(n, count, t_spread, f_lo, f_hi, amp, seed_t0=0.0):
    """water droplets: short sines whose pitch rises fast (the 'plip' of a drop)"""
    out = np.zeros(n)
    t = np.arange(n) / SR
    for _ in range(count):
        t0 = seed_t0 + abs(rng.normal(0, t_spread))
        tt = t - t0
        m = (tt >= 0) & (tt < 0.08)
        if not m.any():
            continue
        f0 = rng.uniform(f_lo, f_hi)
        f = f0 * (1 + 2.5 * tt[m] / 0.08)
        ph = 2 * np.pi * np.cumsum(f) / SR
        out[m] += rng.uniform(0.3, 1.0) * amp * np.sin(ph) * np.exp(-tt[m] * 60)
    return out


def stereo(x, spread=40):
    return np.stack([x, np.roll(x, spread)], 1)


def main(out):
    os.makedirs(out, exist_ok=True)

    # bus splash: a wheel through the kerb puddle - whoosh of water + droplets raining down
    n = int(1.8 * SR)
    t = np.arange(n) / SR
    body = bp(rng.normal(0, 1, n), 250, 5000) * env_ad(t, 0.02, 0.22)
    hiss = bp(rng.normal(0, 1, n), 2500, 11000) * env_ad(t, 0.04, 0.35) * 0.5
    thump = np.sin(2 * np.pi * 70 * t) * env_ad(t, 0.004, 0.06) * 0.8
    patter = bp(rng.normal(0, 1, n) * (rng.random(n) < 0.03), 1500, 9000) * np.exp(-((t - 0.55) / 0.35) ** 2)
    drops = bloops(n, 60, 0.45, 500, 1800, 0.25, 0.15)
    sp = body + hiss + thump + 2.5 * patter + drops
    save(out, "splash.wav", np.stack([sp, np.roll(sp, 120) * 0.9], 1))

    # running footsteps in puddles, receding: 7 steps, each quieter and duller
    n = int(2.6 * SR)
    t = np.arange(n) / SR
    st = np.zeros(n)
    for k in range(7):
        t0 = 0.05 + k * 0.31 + rng.normal(0, 0.012)
        tt = t - t0
        m = tt >= 0
        g = 0.82 ** k
        step = np.zeros(n)
        step[m] = (np.sin(2 * np.pi * 85 * tt[m]) * np.exp(-tt[m] * 45) * 0.7 +
                   rng.normal(0, 1, m.sum()) * np.exp(-tt[m] * 28) * 0.9)
        step = bp(step, 120, 7000 * 0.75 ** k + 900)
        st += g * step
    st += bloops(n, 25, 0.6, 600, 1600, 0.12, 0.1)
    save(out, "steps.wav", stereo(st, 25), peak=0.8)

    # chalk on a slate: 3.2 s of strokes (gritty scrape + the odd squeak)
    n = int(3.2 * SR)
    t = np.arange(n) / SR
    strokes = np.clip(np.sin(2 * np.pi * 2.6 * t + 1.5 * np.sin(2 * np.pi * 0.7 * t)), 0, 1) ** 0.6
    lifts = (np.sin(2 * np.pi * 0.55 * t + 0.4) > -0.8).astype(float)
    sm = lp(strokes * lifts, 40)
    grit = bp(rng.normal(0, 1, n) + (rng.random(n) < 0.01) * rng.normal(0, 6, n), 1800, 9000)
    squeak = np.zeros(n)
    for _ in range(5):
        t0 = rng.uniform(0.2, 2.9)
        tt = t - t0
        m = (tt >= 0) & (tt < 0.12)
        f = rng.uniform(2600, 3600) * (1 + 0.05 * np.sin(2 * np.pi * 30 * tt[m]))
        squeak[m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt[m] / 0.12) * 0.25
    save(out, "chalk.wav", stereo(grit * sm + squeak * sm, 10), peak=0.6)

    # tape rewind: a warbling chirp racing upwards, over hiss, then a clunk
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    u = t / t[-1]
    f = 260 * 2 ** (3.6 * u ** 1.4) * (1 + 0.04 * np.sin(2 * np.pi * 17 * t))
    chirp = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.3 + 0.7 * u) * 0.35
    chirp += 0.18 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * u
    hiss = bp(rng.normal(0, 1, n), 1500 + 3000 * u, 6000 + 5000 * u) * (0.2 + 0.8 * u) * 0.6
    rw = (chirp + hiss) * np.minimum(1, t / 0.05)
    clunk_t = t - (t[-1] - 0.07)
    m = clunk_t >= 0
    rw[m] *= np.exp(-clunk_t[m] * 80)
    rw[m] += np.sin(2 * np.pi * 120 * clunk_t[m]) * np.exp(-clunk_t[m] * 60) * 0.8
    save(out, "rewind.wav", stereo(rw, 60), peak=0.8)

    # old projector: 24 shutter clicks a second + motor whir, 4 s loop
    n = int(4.0 * SR)
    t = np.arange(n) / SR
    clicks = np.zeros(n)
    for k in range(96):
        a = int((k / 24 + rng.normal(0, 0.0015)) * SR) % n
        L = min(300, n - a)
        clicks[a:a + L] += np.exp(-np.arange(L) / 40) * rng.uniform(0.6, 1.0)
    clicks = bp(clicks * rng.normal(0, 1, n), 600, 5000)
    whir = bp(rng.normal(0, 1, n), 300, 1400) * 0.25 + 0.15 * np.sin(2 * np.pi * 96 * t)
    pj = clicks + whir
    f = int(0.05 * SR)                      # seamless loop: crossfade the ends
    pj[:f] = pj[:f] * np.linspace(0, 1, f) + pj[-f:] * np.linspace(1, 0, f)
    save(out, "projector.wav", stereo(pj[:-f], 15), peak=0.5)

    # umbrella opening: a soft nylon 'fwump' and a click of the runner
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    fw = bp(rng.normal(0, 1, n), 150, 1500) * env_ad(t, 0.06, 0.09)
    fw += np.sin(2 * np.pi * 900 * t) * env_ad(t - 0.12, 0.001, 0.01) * (t > 0.12) * 0.5
    save(out, "umbrella_open.wav", stereo(fw, 30), peak=0.7)

    # rain drumming on an umbrella's nylon, 4 s loop
    n = int(4.0 * SR)
    taps = (rng.random(n) < 0.004) * rng.uniform(0.2, 1.0, n)
    drum = bp(taps * rng.normal(0, 1, n) * 6 + rng.normal(0, 0.15, n), 900, 5500)
    drum += lp((rng.random(n) < 0.002) * rng.normal(0, 3, n), 500) * 0.6
    f = int(0.05 * SR)
    drum[:f] = drum[:f] * np.linspace(0, 1, f) + drum[-f:] * np.linspace(1, 0, f)
    save(out, "rain_umbrella.wav", stereo(drum[:-f], 50), peak=0.6)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
