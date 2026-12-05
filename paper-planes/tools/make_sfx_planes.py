"""Procedural sound effects for "The Paper Planes" (no samples, no AI).

  glass_tap.wav    a paper plane's nose tapping a window pane, twice
  sash_up.wav      an old wooden sash window pushed up (friction, then a thunk)
  paper_unfold.wav a folded note opened out: crinkles and a soft flap
  paper_fold.wav   a sheet folded into a plane: four creases, pressed flat
  flutter.wav      a paper plane gliding past: air and a papery flutter
  plop.wav         a paper plane landing on the ground / a sill
  wind.wav         a soft winter wind (loops)
  pullback.wav     a long airy swell for the camera pulling back
  catch.wav        paper caught in a hand: a crisp little grab

usage: python3 tools/make_sfx_planes.py OUT_DIR
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
from make_sfx_p2 import SR, bp, lp, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402

rng = np.random.default_rng(64)


def crackle(n, t0, t1, rate0, rate1, lo=1500, hi=9000, amp=1.0):
    """a train of tiny paper clicks between t0 and t1 (s), rate in clicks/s"""
    x = np.zeros(n)
    tt = t0
    while tt < t1:
        r = rate0 + (rate1 - rate0) * (tt - t0) / max(1e-6, t1 - t0)
        a = int(tt * SR)
        L = int(SR * rng.uniform(0.001, 0.004))
        if a + L < n:
            x[a:a + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.3, 1.0)
        tt += rng.exponential(1 / r)
    return bp(x, lo, hi) * amp


def main(out):
    os.makedirs(out, exist_ok=True)

    # two taps of a paper nose on glass: a dull tick with a faint glassy ring
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for t0, a in ((0.0, 1.0), (0.16, 0.55)):
        tt = t - t0
        m = tt >= 0
        ring = sum(np.sin(2 * np.pi * f * tt[m]) * g for f, g in ((2310, 0.5), (3870, 0.35), (5120, 0.2)))
        x[m] += (bp(rng.normal(0, 1, m.sum()), 800, 5000) * np.exp(-tt[m] * 160) * 1.2
                 + ring * np.exp(-tt[m] * 35) * 0.25) * a
    save(out, "glass_tap.wav", stereo(room(x, 0.15), 10), peak=0.7)

    # the sash: wood sliding in its runners, a little squeak, then it stops
    n = int(0.95 * SR)
    t = np.arange(n) / SR
    env = np.clip(t / 0.06, 0, 1) * np.clip((0.72 - t) / 0.05, 0, 1)
    rub = bp(rng.normal(0, 1, n), 180, 1400) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) * env
    sq = np.sin(2 * np.pi * np.cumsum(820 + 140 * np.sin(2 * np.pi * 2.5 * t)) / SR) * 0.05 * env * (t > 0.25)
    th = t - 0.72
    m = th >= 0
    thunk = np.zeros(n)
    thunk[m] = (np.sin(2 * np.pi * 110 * th[m]) * 0.8 + bp(rng.normal(0, 1, m.sum()), 200, 2500) * 0.6) * \
        np.exp(-th[m] * 30)
    save(out, "sash_up.wav", stereo(room(rub + sq + thunk, 0.25), 20), peak=0.65)

    # unfolding a note
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    body = bp(rng.normal(0, 1, n), 700, 5000) * env_ad(t, 0.02, 0.18) * 0.4
    flap = bp(rng.normal(0, 1, n), 120, 900) * np.exp(-np.abs(t - 0.38) * 30) * 0.7
    x = crackle(n, 0.0, 0.42, 120, 40, amp=1.2) + body + flap
    save(out, "paper_unfold.wav", stereo(x, 14), peak=0.6)

    # folding: four creases (a slide, then the crease pressed down)
    n = int(1.9 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for t0 in (0.05, 0.5, 0.95, 1.4):
        tt = t - t0
        m = (tt >= 0) & (tt < 0.42)
        x[m] += bp(rng.normal(0, 1, m.sum()), 900, 6000) * np.sin(np.pi * tt[m] / 0.42) * 0.25
        x += crackle(n, t0 + 0.22, t0 + 0.36, 300, 600, amp=0.9)
        p = (tt >= 0.3) & (tt < 0.4)
        x[p] += bp(rng.normal(0, 1, p.sum()), 150, 1200) * np.exp(-(tt[p] - 0.3) * 50) * 0.6
    save(out, "paper_fold.wav", stereo(x, 12), peak=0.6)

    # a plane gliding by: air and a fast papery flutter
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / 1.1, 0, 1)) ** 1.5
    air = bp(rng.normal(0, 1, n), 400, 3500) * env * 0.5
    flut = bp(rng.normal(0, 1, n), 1500, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)) * env * 0.25
    L = air + flut
    pan = np.linspace(-0.6, 0.6, n)
    save(out, "flutter.wav", np.stack([L * (1 - pan) / 2 + L * 0.3, L * (1 + pan) / 2 + L * 0.3], 1), peak=0.5)

    # landing: a tap and a short skid
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 300, 4000) * np.exp(-t * 60) * 0.9
    x += bp(rng.normal(0, 1, n), 1200, 7000) * np.clip((t - 0.03) / 0.02, 0, 1) * np.exp(-t * 14) * 0.25
    save(out, "plop.wav", stereo(room(x, 0.15), 8), peak=0.55)

    # winter wind, 8 s, loopable
    n = int(8.0 * SR)
    t = np.arange(n) / SR
    g = 0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t) * np.sin(2 * np.pi * 0.31 * t + 1)
    w = bp(rng.normal(0, 1, n), 250, 1800) * g
    w2 = bp(rng.normal(0, 1, n), 250, 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t + 2))
    save(out, "wind.wav", np.stack([loopify(w), loopify(w2)], 1), peak=0.5)

    # the pull-back: a long airy swell that blooms and settles
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    env = np.clip(t / 0.9, 0, 1) ** 2 * np.exp(-np.clip(t - 0.9, 0, None) * 2.2)
    sw = bp(rng.normal(0, 1, n), 300, 6000) * env * 0.6 + lp(rng.normal(0, 1, n), 200) * env * 2.0
    save(out, "pullback.wav", np.stack([room(sw, 0.3), room(np.roll(sw, 300), 0.3)], 1), peak=0.55)

    # caught: the hand closes on the paper
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    x = crackle(n, 0.0, 0.12, 400, 200, amp=1.0) + bp(rng.normal(0, 1, n), 200, 2000) * np.exp(-t * 40) * 0.5
    save(out, "catch.wav", stereo(x, 8), peak=0.55)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
