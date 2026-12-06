"""Procedural sound effects for "The First Date" (no samples, no AI).

  watch_tick.wav   one tick of an old wristwatch
  stamp.wav        a soft, low thud for the DATE counter
  step.wav         one step on a gravel path
  pat.wav          a hand patting a wooden bench, once
  rustle.wav       florist's paper and a stem changing hands
  fabric.wav       a tie pulled through its knot / a sleeve moving
  pen.wav          a fountain pen writing (2.5 s of strokes)
  page.wav         one notebook page turned
  peel.wav         a magnet lifted and a photo slid off a fridge door
  creak.wav        an old park bench taking someone's weight
  lake.wav         water lapping at a lake's edge (loops)
  crickets.wav     night crickets through a window (loops)
  room.wav         a quiet room tone (loops)

usage: python3 tools/make_sfx_date.py OUT_DIR
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
from make_sfx_p2 import SR, bp, lp, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402

rng = np.random.default_rng(1201)


def grains(n, t0, t1, rate, lo=1500, hi=9000, amp=1.0, dur=(0.001, 0.004)):
    """a train of tiny clicks (gravel, paper) between t0 and t1 (s)"""
    x = np.zeros(n)
    tt = t0
    while tt < t1:
        a = int(tt * SR)
        L = int(SR * rng.uniform(*dur))
        if a + L < n:
            x[a:a + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.3, 1.0)
        tt += rng.exponential(1 / rate)
    return bp(x, lo, hi) * amp


def main(out):
    os.makedirs(out, exist_ok=True)

    # a watch tick: two tiny metallic clicks
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for t0, a in ((0.0, 1.0), (0.012, 0.45)):
        tt = t - t0
        m = tt >= 0
        x[m] += (np.sin(2 * np.pi * 4200 * tt[m]) * 0.6 + np.sin(2 * np.pi * 6900 * tt[m]) * 0.4
                 + rng.normal(0, 0.6, m.sum())) * np.exp(-tt[m] * 900) * a
    save(out, "watch_tick.wav", stereo(x, 4), peak=0.6)

    # the counter's thud
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 9)
    x += bp(rng.normal(0, 1, n), 100, 1500) * np.exp(-t * 60) * 0.5
    save(out, "stamp.wav", stereo(room(x, 0.2), 10), peak=0.8)

    # one step on gravel: a heel crunch and a roll of small stones
    n = int(0.32 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 120, 900) * np.exp(-t * 45) * 0.5
    x += grains(n, 0.0, 0.16, 900, 1200, 7000, amp=1.4) * np.exp(-t * 10)
    save(out, "step.wav", stereo(x, 6), peak=0.6)

    # a pat on the bench: a hollow, woody tap
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 190 * t) * 0.7 + np.sin(2 * np.pi * 410 * t) * 0.3) * np.exp(-t * 35)
    x += bp(rng.normal(0, 1, n), 300, 3000) * np.exp(-t * 80) * 0.6
    save(out, "pat.wav", stereo(room(x, 0.15), 8), peak=0.6)

    # florist's paper: crinkles, then the stem taken
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = grains(n, 0.0, 0.7, 300, 1500, 8000, amp=1.0) * np.clip((0.8 - t) / 0.3, 0, 1)
    x += bp(rng.normal(0, 1, n), 500, 4000) * env_ad(t, 0.05, 0.3) * 0.25
    x += bp(rng.normal(0, 1, n), 200, 2000) * np.exp(-np.abs(t - 0.85) * 25) * 0.6
    save(out, "rustle.wav", stereo(x, 14), peak=0.55)

    # fabric: a soft swish
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / 0.6, 0, 1)) ** 2
    x = bp(rng.normal(0, 1, n), 300, 3500) * env * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t))
    save(out, "fabric.wav", stereo(x, 20), peak=0.5)

    # a pen writing: bursts of scratch, one per stroke
    n = int(2.5 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    tt = 0.0
    while tt < 2.4:
        L = rng.uniform(0.06, 0.22)
        m = (t >= tt) & (t < tt + L)
        u = (t[m] - tt) / L
        x[m] += rng.normal(0, 1, m.sum()) * np.sin(np.pi * u) * rng.uniform(0.5, 1.0)
        tt += L + rng.uniform(0.02, 0.12)
    x = bp(x, 2500, 9000) + bp(x, 600, 2000) * 0.2
    save(out, "pen.wav", stereo(x, 6), peak=0.5)

    # a page turned: a lift, an airy flip and a soft landing
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    x = grains(n, 0.0, 0.1, 400, 1500, 8000, amp=0.8)
    x += bp(rng.normal(0, 1, n), 400, 5000) * np.sin(np.pi * np.clip((t - 0.05) / 0.3, 0, 1)) * 0.5
    x += bp(rng.normal(0, 1, n), 100, 1200) * np.exp(-np.abs(t - 0.36) * 40) * 0.8
    save(out, "page.wav", stereo(x, 16), peak=0.55)

    # the photo off the fridge: a magnet's click, paper sliding
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 2600 * t) * 0.4 + rng.normal(0, 0.8, n)) * np.exp(-t * 300)
    x += bp(rng.normal(0, 1, n), 700, 6000) * np.sin(np.pi * np.clip((t - 0.15) / 0.5, 0, 1)) * 0.35
    x += grains(n, 0.15, 0.6, 120, 2000, 8000, amp=0.6)
    save(out, "peel.wav", stereo(x, 10), peak=0.5)

    # the bench creaks as he sits
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    f = 180 + 90 * np.sin(2 * np.pi * 0.9 * t) + 30 * rng.normal(0, 1, n).cumsum() / np.sqrt(n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.3 + np.sin(ph * 2.01) * 0.3
    x = bp(x * env_ad(t, 0.15, 0.4), 150, 2500)
    x += bp(rng.normal(0, 1, n), 80, 600) * np.exp(-np.abs(t - 0.1) * 30) * 1.5
    save(out, "creak.wav", stereo(room(x, 0.15), 12), peak=0.5)

    # lapping water, 8 s, loopable: slow swells of low noise with little slaps
    n = int(8.0 * SR)
    t = np.arange(n) / SR
    sw = 0.5 + 0.5 * np.sin(2 * np.pi * 0.42 * t) * np.sin(2 * np.pi * 0.17 * t + 1)
    w = bp(rng.normal(0, 1, n), 150, 900) * (0.4 + 0.6 * sw)
    slaps = grains(n, 0.0, 8.0, 6, 400, 2500, amp=1.6, dur=(0.01, 0.04))
    L = w + slaps
    R = bp(rng.normal(0, 1, n), 150, 900) * (0.4 + 0.6 * np.roll(sw, SR // 2)) + np.roll(slaps, 3000)
    save(out, "lake.wav", np.stack([loopify(L), loopify(R)], 1), peak=0.5)

    # crickets, 6 s, loopable: a few insects, each a train of 4.6 kHz pulses
    n = int(6.0 * SR)
    t = np.arange(n) / SR
    chans = []
    for side in range(2):
        x = np.zeros(n)
        for k in range(3):
            f0 = 4400 + 500 * rng.random()
            rate = 0.6 + 0.5 * rng.random()
            off = rng.random()
            gate = (np.sin(2 * np.pi * 60 * t) > 0.2) * (((t * rate + off) % 1.0) < 0.28)
            x += np.sin(2 * np.pi * f0 * t) * gate * (0.5 + 0.5 * rng.random())
        chans.append(loopify(lp(x, 7000)))
    save(out, "crickets.wav", np.stack(chans, 1), peak=0.35)

    # room tone: a very quiet low hum and air
    n = int(6.0 * SR)
    t = np.arange(n) / SR
    x = lp(rng.normal(0, 1, n), 300) * 0.8 + np.sin(2 * np.pi * 50 * t) * 0.02
    save(out, "room.wav", np.stack([loopify(x), loopify(np.roll(x, 7000))], 1), peak=0.3)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
