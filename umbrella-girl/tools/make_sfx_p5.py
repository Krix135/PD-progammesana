"""Procedural sound effects for Part 5 (no samples, no AI).

  ticket_rip.wav     a train ticket torn slowly in half: fibres crackling as
                     the tear runs down the card, then the halves snap apart
                     (1.0 s, matching the tear in the picture)
  suitcase_roll.wav  a small suitcase rolled over wet paving: the wheels'
                     rumble and a click at every joint (2.6 s)
  air_brake.wav      a city bus pulling up: brake squeal and the air hiss (1.6 s)
  birds.wav          two small birds starting up again as the rain stops (7 s)

usage: python3 tools/make_sfx_p5.py OUT_DIR
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx_p2 import SR, bp, lp, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import room  # noqa: E402

rng = np.random.default_rng(55)


def main(out):
    os.makedirs(out, exist_ok=True)

    # the ticket: a dense train of tiny fibre clicks, getting denser as the tear
    # speeds up, over a papery body; then the snap as the halves come apart
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    clicks = np.zeros(n)
    tt = 0.02
    while tt < 0.56:
        rate = 90 + 420 * (tt / 0.56) ** 1.5           # clicks per second
        a = int(tt * SR)
        L = int(SR * rng.uniform(0.0015, 0.004))
        if a + L < n:
            clicks[a:a + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.4, 1.0)
        tt += rng.exponential(1 / rate)
    body = bp(rng.normal(0, 1, n), 600, 3200) * np.clip((t - 0.02) / 0.05, 0, 1) * (t < 0.58) * \
        (0.35 + 0.45 * t / 0.56)
    snap_t = t - 0.58
    m = snap_t >= 0
    snap = np.zeros(n)
    snap[m] = bp(rng.normal(0, 1, m.sum()), 900, 7000) * np.exp(-snap_t[m] * 45) * 1.6
    flutter = np.zeros(n)
    m2 = (t > 0.6) & (t < 0.85)
    flutter[m2] = bp(rng.normal(0, 1, m2.sum()), 300, 1500) * np.sin(np.pi * (t[m2] - 0.6) / 0.25) * 0.25
    rip = bp(clicks, 1200, 9000) * 1.4 + body + snap + flutter
    save(out, "ticket_rip.wav", stereo(rip, 12), peak=0.8)

    # the suitcase: two small wheels on wet slabs
    n = int(2.6 * SR)
    t = np.arange(n) / SR
    env = np.clip(t / 0.15, 0, 1) * np.clip((2.6 - t) / 0.4, 0, 1)
    rumble = lp(rng.normal(0, 1, n), 140) * (0.8 + 0.2 * np.sin(2 * np.pi * 11 * t)) * 3.0
    grit = bp(rng.normal(0, 1, n), 1500, 6000) * 0.08
    wet = bp(rng.normal(0, 1, n), 3000, 9000) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
    joints = np.zeros(n)
    tt = 0.12
    while tt < 2.5:
        for d in (0.0, 0.035):                          # front wheel, back wheel
            a = int((tt + d) * SR)
            L = 1600
            if a + L < n:
                k = np.arange(L)
                joints[a:a + L] += (np.sin(2 * np.pi * 160 * k / SR) * np.exp(-k / 220) * 0.7
                                    + bp(rng.normal(0, 1, L), 400, 4000) * np.exp(-k / 120) * 0.5)
        tt += rng.uniform(0.26, 0.34)
    save(out, "suitcase_roll.wav", stereo((rumble + grit + wet + joints) * env, 25), peak=0.7)

    # a bus pulling up: brake squeal, then the air hiss
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    f = 1450 + 90 * np.sin(2 * np.pi * 5 * t)
    squeal = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR)) * \
        np.clip(t / 0.08, 0, 1) * np.clip((0.55 - t) / 0.15, 0, 1) * 0.18
    ht = t - 0.5
    m = ht >= 0
    hiss = np.zeros(n)
    hiss[m] = bp(rng.normal(0, 1, m.sum()), 2000, 10000) * env_ad(ht[m], 0.01, 0.35) * 0.9
    thump = np.zeros(n)
    thump[m] = np.sin(2 * np.pi * 55 * ht[m]) * np.exp(-ht[m] * 12) * 0.5
    save(out, "air_brake.wav", stereo(room(squeal + hiss + thump, 0.2), 30), peak=0.7)

    # two birds, one each side, chirping in short phrases, sparse at first
    n = int(7.0 * SR)
    L, R = np.zeros(n), np.zeros(n)
    for side, base, t0, gap in ((L, 3600, 0.4, 1.3), (R, 4300, 1.1, 1.0)):
        tt = t0
        while tt < 6.4:
            for k in range(int(rng.integers(2, 5))):
                d = rng.uniform(0.05, 0.09)
                m = int(d * SR)
                a = int((tt + k * (d + 0.035)) * SR)
                if a + m >= n:
                    break
                x = np.arange(m) / m
                f = base * (1 + 0.35 * np.sin(np.pi * x) * rng.choice([1, -1])) + 500 * x
                side[a:a + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x) ** 2 * \
                    (0.6 + 0.4 * np.sin(2 * np.pi * 70 * x))
            tt += gap * rng.uniform(0.7, 1.4)
            gap *= 0.9
    birds = np.stack([lp(L + 0.25 * R, 7000), lp(R + 0.25 * L, 7000)], 1)
    birds = np.stack([room(birds[:, 0], 0.25), room(birds[:, 1], 0.25)], 1)
    save(out, "birds.wav", birds, peak=0.5)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
