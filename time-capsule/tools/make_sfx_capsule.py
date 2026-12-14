"""Procedural sound effects for "The Time Capsule" (no samples, no AI).

  tin_lid.wav    a tight biscuit-tin lid prised off: fingertips on the rim,
                 the thin steel squealing as it gives, the pop, the ring (1.4 s)
  tin_thud.wav   the tin landing in the bottom of a hole: earth, a hollow
                 bonk, the things inside shifting (0.9 s)
  clonk.wav      a trowel's tip hitting the buried lid (0.6 s)
  crinkle.wav    zip bags of notes picked up and squashed: crisp plastic (1.0 s)
  creak.wav      a rope swing on an oak branch: one creak as it turns (0.7 s)
  soil.wav       handfuls of soil thrown in over a tin: clods, grit, the odd
                 tick on the lid (1.3 s)
  leafstep.wav   one step on grass and dry fallen leaves (0.45 s)
  car_door.wav   a car door shut across a field (0.7 s)
  car_away.wav   a minivan pulling away down a snowy street: the engine
                 picking up, tyres on snow, fading off (5.5 s)
  flame.wav      a candle flame catching the air: a soft breath and a
                 flicker (0.9 s)
  breeze.wav     the hill in autumn: a breeze in the grass, the oak's dry
                 leaves stirring in the gusts (12 s loop)
  winter.wav     a cold street in December: wind with a thin whistle, the
                 hush of snow (10 s loop)

usage: python3 tools/make_sfx_capsule.py OUT_DIR
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "library-book", "tools"))
from make_sfx_p2 import SR, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402
from make_sfx_book import bp, flap, grains, hp, lp, modes, noise  # noqa: E402

rng = np.random.default_rng(2016)

TIN = ([620, 1010, 1490, 2240, 3170, 4410], [0.09, 0.07, 0.05, 0.035, 0.025, 0.015], [0.5, 0.8, 0.6, 0.45, 0.3, 0.18])


def stick_slip(n, rate_fn, fc, q_lo, q_hi, amp_fn):
    """a friction squeal: a train of tiny slips at a wandering rate, each one
    ringing a band of the object"""
    x = np.zeros(n)
    t = 0.0
    while t < n / SR - 0.01:
        a = int(t * SR)
        x[a] += amp_fn(t) * rng.uniform(0.6, 1.0)
        t += 1.0 / max(20.0, rate_fn(t)) * rng.uniform(0.93, 1.07)
    return bp(x, q_lo, q_hi) * 3 + bp(x, fc * 0.9, fc * 1.1) * 2


def main(out):
    os.makedirs(out, exist_ok=True)

    # the lid: fingertips on the rim, the squeal as the seal gives, the pop, the steel ringing
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    grip = bp(noise(n), 1500, 6000) * env_ad(t, 0.02, 0.12) * 0.25
    squeal = stick_slip(n, lambda tt: 140 + 260 * min(1.0, tt / 0.7), 1500, 700, 3200,
                        lambda tt: np.clip((tt - 0.12) / 0.2, 0, 1) * (1 if tt < 0.74 else 0))
    pop = modes(n, *TIN, t0=0.74) * 1.3
    pop += flap(n, 0.74, amp=0.8, lo=300, hi=5000, decay=0.01)
    pop += modes(n, [180, 310], [0.04, 0.03], [0.6, 0.3], t0=0.742)                # the air in the tin
    wob = modes(n, [690, 1050], [0.18, 0.12], [0.25, 0.15], t0=0.8) * (1 + 0.5 * np.sin(2 * np.pi * 7 * t))
    save(out, "tin_lid.wav", stereo(room(grip + squeal * 0.35 + pop + wob, 0.12), 9), peak=0.7)

    # the tin landing in the hole: earth first, then the hollow bonk, then the contents shifting
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    earth = lp(noise(n), 260) * env_ad(t, 0.003, 0.05) * 3.0
    bonk = modes(n, [240, 420, 690, 1010], [0.06, 0.05, 0.04, 0.03], [0.9, 0.6, 0.5, 0.3], t0=0.004)
    ring = modes(n, *TIN, t0=0.004) * 0.25
    rattle = grains(n, 0.03, 0.24, 90, lo=800, hi=5000, amp=0.5) * np.exp(-t / 0.15)
    grit = grains(n, 0.01, 0.4, 260, lo=1500, hi=8000, amp=0.25) * np.exp(-t / 0.2)
    save(out, "tin_thud.wav", stereo(earth + bonk + ring + rattle + grit, 8), peak=0.75)

    # a trowel's tip on the buried lid
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    x = modes(n, [880, 1370, 2150, 3300], [0.08, 0.06, 0.04, 0.02], [0.7, 0.6, 0.4, 0.2], t0=0.002)
    x += modes(n, [2600, 4100, 5900], [0.02, 0.012, 0.008], [0.4, 0.3, 0.15], t0=0.002)   # the trowel's blade
    x += lp(noise(n), 500) * env_ad(t, 0.002, 0.03) * 1.2                                # dirt on the lid
    save(out, "clonk.wav", stereo(room(x, 0.1), 6), peak=0.7)

    # zip bags: picked up, squashed, crinkling
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for c0, c1, r in ((0.02, 0.3, 700), (0.35, 0.62, 500), (0.66, 0.9, 350)):
        e = np.clip((t - c0) / 0.03, 0, 1) * np.clip((c1 - t) / 0.06, 0, 1)
        x += grains(n, c0, c1, r, lo=2500, hi=12000, amp=1.0, dur=(0.0006, 0.002)) * e
        x += bp(noise(n), 3000, 9000) * e * 0.08
    x += flap(n, 0.36, amp=0.25, lo=600, hi=4000, decay=0.03)
    save(out, "crinkle.wav", stereo(x, 11), peak=0.55)

    # the rope swing: one creak as it turns (rope fibres and the bark under them)
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    rate = lambda tt: 70 + 120 * np.sin(np.pi * np.clip(tt / 0.55, 0, 1))  # noqa: E731
    amp = lambda tt: np.sin(np.pi * np.clip(tt / 0.55, 0, 1)) ** 0.7       # noqa: E731
    x = stick_slip(n, rate, 900, 350, 2400, amp)
    x += stick_slip(n, lambda tt: rate(tt) * 1.5, 1600, 900, 3500, lambda tt: amp(tt) * 0.4)
    save(out, "creak.wav", stereo(room(lp(x, 4000), 0.15), 7), peak=0.5)

    # soil thrown in over the tin: a clump, grit raining down, the odd tick on the lid
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for c0 in (0.02, 0.55):
        x += lp(noise(n), 350) * env_ad(np.clip(t - c0, 0, None), 0.004, 0.06) * (t >= c0) * 2.2
        x += grains(n, c0 + 0.01, c0 + 0.45, 500, lo=900, hi=7000, amp=0.8) * np.exp(-np.clip(t - c0, 0, None) / 0.2)
        for _ in range(3):
            x += modes(n, [880, 1370, 2150], [0.03, 0.02, 0.015], [0.12, 0.08, 0.05], t0=c0 + rng.uniform(0.02, 0.3))
    save(out, "soil.wav", stereo(x, 10), peak=0.6)

    # a step on grass and dry leaves
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    heel = lp(noise(n), 220) * env_ad(t, 0.004, 0.03) * 1.6
    leaves = grains(n, 0.01, 0.2, 900, lo=1500, hi=10000, amp=1.0, dur=(0.0008, 0.003)) * np.exp(-t / 0.09)
    grass = bp(noise(n), 1200, 6000) * env_ad(t, 0.01, 0.07) * 0.25
    save(out, "leafstep.wav", stereo(heel + leaves + grass, 6), peak=0.5)

    # a car door, across the field
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    x = modes(n, [70, 120, 190, 310], [0.09, 0.06, 0.04, 0.03], [1.0, 0.6, 0.4, 0.2], t0=0.01)
    x += modes(n, [1900, 3100], [0.012, 0.008], [0.25, 0.15], t0=0.012)                  # the latch
    x += lp(noise(n), 900) * env_ad(t, 0.002, 0.02) * 0.6
    save(out, "car_door.wav", stereo(room(lp(x, 2500), 0.12, times=(0.045, 0.07, 0.1, 0.14, 0.19)), 12), peak=0.6)

    # the minivan pulling away in the snow
    n = int(5.5 * SR)
    t = np.arange(n) / SR
    go = np.clip((t - 0.4) / 3.0, 0, 1)
    f0 = 26 + 26 * go ** 0.8 - 6 * np.clip((t - 2.4) / 0.25, 0, 1) * np.clip((3.2 - t) / 0.3, 0, 1)  # a gear change
    ph = 2 * np.pi * np.cumsum(f0) / SR
    eng = sum(np.sin(k * ph + rng.uniform(0, 6)) / k ** 0.7 for k in range(1, 9))
    eng = lp(eng * (1 + 0.3 * lp(noise(n), 20) * 4), 900)
    tyres = bp(noise(n), 300, 2500) * (0.2 + go) * 0.5 + grains(n, 0.4, 5.5, 300, lo=1500, hi=7000, amp=0.4) * go
    away = np.exp(-np.clip(t - 1.0, 0, None) / 1.4)
    x = (eng * 1.1 + tyres) * away * np.clip(t / 0.1, 0, 1)
    pan = np.clip((t - 0.5) / 4.0, 0, 1)                       # it drives off to the right
    st = np.stack([x * (1 - 0.6 * pan), x * (0.4 + 0.6 * pan)], 1)
    save(out, "car_away.wav", st, peak=0.6)

    # the candle catching the air
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    breath = (lp(noise(n), 500) * 1.2 + bp(noise(n), 500, 2500) * 0.4) * env_ad(t, 0.06, 0.2)
    flick = grains(n, 0.05, 0.6, 40, lo=1500, hi=6000, amp=0.5) * np.exp(-t / 0.4)
    save(out, "flame.wav", stereo(breath + flick, 9), peak=0.45)

    # the hill: a breeze in the grass, the oak's leaves stirring in the gusts
    n = int(12.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        gust = 0.55 + 0.45 * np.clip(lp(noise(n), 0.6) * 25, -1, 1)
        wind = lp(noise(n), 380) * 0.9 * gust + bp(noise(n), 400, 1400) * 0.12 * gust ** 2
        lv = grains(n, 0, 12.6, 1400, lo=2500, hi=11000, amp=0.5, dur=(0.0006, 0.002))
        lv = lv * np.clip(gust - 0.45, 0, None) ** 1.5 * 2.5
        chans.append(loopify(wind + lv, 0.3))
    save(out, "breeze.wav", np.stack(chans, 1), peak=0.4)

    # a cold street: wind with a thin whistle, the hush of snow
    n = int(10.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        gust = 0.6 + 0.4 * np.clip(lp(noise(n), 0.5) * 25, -1, 1)
        x = lp(noise(n), 300) * gust + bp(noise(n), 300, 1200) * 0.15 * gust
        fw = 620 + 140 * np.sin(2 * np.pi * 0.09 * t + c) + 80 * lp(noise(n), 1) * 10
        whistle = np.sin(2 * np.pi * np.cumsum(fw) / SR) * np.clip(gust - 0.7, 0, None) * 0.12
        hush = hp(noise(n), 5000) * 0.008
        chans.append(loopify(x + whistle + hush, 0.3))
    save(out, "winter.wav", np.stack(chans, 1), peak=0.4)
    print("sfx ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
