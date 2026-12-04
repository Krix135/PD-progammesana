"""Procedural sound effects for Part 4 (no samples, no AI): the station.

  train_hum.wav     an electric train idling at the platform (4 s loop)
  train_depart.wav  the train pulling out: inverter whine stepping up, wheel
                    clacks speeding up, a rumble that fades away (9 s)
  door_chime.wav    the three-note door chime, then warning beeps (2.4 s)
  doors_close.wav   pneumatic hiss, the leaves sliding, the thud (1.3 s)
  clock_tick.wav    one tick of the big station clock; clock_clunk.wav: the
                    minute hand jumping
  station_amb.wav   a big tiled hall: low murmur and distant noise (6 s loop)
  run_tiles.wav     running footsteps on a wet tiled platform (3 s)
  drop.wav          a single tear landing on wood
  pa_chime.wav      the two-note "attention" chime before an announcement

usage: python3 tools/make_sfx_p4.py OUT_DIR
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx_p2 import SR, bp, lp, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402

rng = np.random.default_rng(44)


def tone(f, n, decay, partials=((1, 1.0), (2.76, 0.4), (5.4, 0.2))):
    """struck bell/chime tone"""
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (decay / k ** 0.5)) for k, a in partials)
    return x * np.minimum(1, t / 0.003)


def loopify(x, f=0.05):
    m = int(f * SR)
    x = x.copy()
    x[:m] = x[:m] * np.linspace(0, 1, m) + x[-m:] * np.linspace(1, 0, m)
    return x[:-m]


def room(x, k=0.35, times=(0.031, 0.047, 0.071, 0.093, 0.13)):
    """cheap tiled-hall reverb: a few decaying comb echoes"""
    y = x.copy()
    for i, d in enumerate(times):
        dn = int(d * SR)
        g = k * 0.8 ** i
        z = np.zeros_like(x)
        z[dn:] = x[:-dn] * g
        y += lp(z, 3500 - i * 400)
    return y


def main(out):
    os.makedirs(out, exist_ok=True)

    # idling train: mains hum + compressor chug + fan hiss
    n = int(4.0 * SR)
    t = np.arange(n) / SR
    hum = 0.35 * np.sin(2 * np.pi * 50 * t) + 0.2 * np.sin(2 * np.pi * 100 * t) + 0.08 * np.sin(2 * np.pi * 150 * t)
    chug = lp(rng.normal(0, 1, n), 180) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.0 * t)) * 2.0
    fan = bp(rng.normal(0, 1, n), 800, 4000) * 0.12
    save(out, "train_hum.wav", stereo(loopify(hum + chug + fan), 80), peak=0.5)

    # departure: whine stepping up, clacks speeding up, rumble fading
    n = int(9.0 * SR)
    t = np.arange(n) / SR
    speed = np.clip(t / 6.0, 0, 1) ** 1.3
    f = 180 + 900 * speed + 60 * np.floor(speed * 6) / 6
    whine = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18 + np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * 0.07
    rumble = lp(rng.normal(0, 1, n), 120 + 200 * speed) * (0.5 + 1.5 * speed) * 2.2
    clack = np.zeros(n)
    pos, tt = 0.0, 0.0
    while tt < 9.0:
        v = np.clip(tt / 6.0, 0, 1) ** 1.3
        gap = 1.2 / max(0.15, v * 8)
        for d in (0.0, 0.11 / max(0.4, v * 2)):
            a = int((tt + d) * SR)
            if a < n - 4000:
                L = 3000
                clack[a:a + L] += bp(rng.normal(0, 1, L), 300, 3000) * np.exp(-np.arange(L) / 300) * 0.9
                clack[a:a + L] += np.sin(2 * np.pi * 90 * np.arange(L) / SR) * np.exp(-np.arange(L) / 500) * 0.6
        tt += gap
    away = np.clip(1.25 - t / 7.0, 0, 1) ** 1.5
    dep = (whine + rumble + clack * 0.8) * np.minimum(1, t / 0.3) * away
    save(out, "train_depart.wav", np.stack([dep, np.roll(dep, 60) * 0.92], 1), peak=0.85)

    # door chime (three falling notes) and the warning beeps
    n = int(2.4 * SR)
    ch = np.zeros(n)
    for k, (fq, t0) in enumerate(((1175, 0.0), (988, 0.28), (784, 0.56))):
        a = int(t0 * SR)
        ch[a:] += tone(fq, n - a, 0.9)[: n - a] * 0.5
    for k in range(5):
        a = int((1.0 + k * 0.28) * SR)
        L = int(0.14 * SR)
        tt = np.arange(L) / SR
        ch[a:a + L] += np.sin(2 * np.pi * 2900 * tt) * np.sin(np.pi * tt / tt[-1]) * 0.25
    save(out, "door_chime.wav", stereo(room(ch, 0.3), 30), peak=0.6)

    # doors closing: hiss, slide, thud
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    hiss = bp(rng.normal(0, 1, n), 2500, 9000) * env_ad(t, 0.02, 0.25) * 0.6
    slide = bp(rng.normal(0, 1, n), 200, 1500) * (t < 0.75) * np.sin(np.pi * np.clip(t / 0.75, 0, 1)) * 0.5
    thud_t = t - 0.75
    m = thud_t >= 0
    thud = np.zeros(n)
    thud[m] = (np.sin(2 * np.pi * 62 * thud_t[m]) * np.exp(-thud_t[m] * 22) +
               bp(rng.normal(0, 1, m.sum()), 100, 2000) * np.exp(-thud_t[m] * 40) * 0.6)
    save(out, "doors_close.wav", stereo(room(hiss + slide + thud * 1.4, 0.3), 25), peak=0.8)

    # clock tick and the minute hand's clunk
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    tick = bp(rng.normal(0, 1, n), 1500, 7000) * np.exp(-t * 300) + np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120) * 0.3
    save(out, "clock_tick.wav", stereo(room(tick, 0.4), 10), peak=0.6)
    clunk = (np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30) + bp(rng.normal(0, 1, n), 300, 3000) * np.exp(-t * 60) * 0.7
             + np.sin(2 * np.pi * 1300 * t) * np.exp(-t * 50) * 0.3)
    save(out, "clock_clunk.wav", stereo(room(clunk, 0.45), 10), peak=0.8)

    # a big tiled hall: murmur + distant noise
    n = int(6.0 * SR)
    t = np.arange(n) / SR
    murmur = bp(rng.normal(0, 1, n), 200, 900) * (0.6 + 0.4 * lp(rng.normal(0, 1, n), 2) * 8)
    far = bp(rng.normal(0, 1, n), 60, 300) * 0.8
    amb = room(murmur * 0.5 + far, 0.5)
    save(out, "station_amb.wav", stereo(loopify(amb), 200), peak=0.4)

    # running on a hard wet platform: 9 steps, ~3 a second, with slaps and splashes
    n = int(3.2 * SR)
    t = np.arange(n) / SR
    st = np.zeros(n)
    for k in range(9):
        t0 = 0.05 + k * 0.32 + rng.normal(0, 0.01)
        tt = t - t0
        m = tt >= 0
        step = np.zeros(n)
        step[m] = (np.sin(2 * np.pi * 110 * tt[m]) * np.exp(-tt[m] * 60) * 0.6 +
                   rng.normal(0, 1, m.sum()) * np.exp(-tt[m] * 70) * 0.8 +
                   bp(rng.normal(0, 1, m.sum()), 2000, 8000) * np.exp(-tt[m] * 25) * 0.25)
        st += bp(step, 90, 9000)
    save(out, "run_tiles.wav", stereo(room(st, 0.35), 20), peak=0.8)

    # one tear on wood: a tiny plip and tap
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    f = 900 * (1 + 2.0 * np.clip(t / 0.05, 0, 1))
    drop = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 70) * 0.6 + bp(rng.normal(0, 1, n), 2000, 8000) * np.exp(-t * 200) * 0.4
    save(out, "drop.wav", stereo(drop, 5), peak=0.6)

    # PA attention chime
    n = int(1.6 * SR)
    pa = np.zeros(n)
    for fq, t0 in ((659, 0.0), (523, 0.35)):
        a = int(t0 * SR)
        pa[a:] += tone(fq, n - a, 0.7, ((1, 1.0), (2.0, 0.25), (3.0, 0.1)))[: n - a] * 0.5
    save(out, "pa_chime.wav", stereo(room(bp(pa, 300, 4000), 0.5), 40), peak=0.6)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
