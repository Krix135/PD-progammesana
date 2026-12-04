"""Procedural sound effects for Part 2 (no samples, no AI): paper slide, pen
scribble, cafe door bell, heartbeat, riser, ceramic mug crash.

usage: python3 tools/make_sfx_p2.py OUT_DIR
"""
import os
import sys
import wave

import numpy as np

SR = 44100
rng = np.random.default_rng(22)


def save(out, name, x, peak=0.89):
    x = np.asarray(x, np.float32)
    if x.ndim == 1:
        x = x[:, None]
    x = x / (np.abs(x).max() + 1e-9) * peak
    pcm = (x * 32767).astype(np.int16)
    with wave.open(os.path.join(out, name), "wb") as w:
        w.setnchannels(pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def lp(x, fc):
    """one-pole low-pass (scalar or per-sample cutoff), vectorised in blocks"""
    fc = np.broadcast_to(np.asarray(fc, np.float64), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def bp(x, lo, hi):
    return lp(x, hi) - lp(x, lo)


def main(out):
    os.makedirs(out, exist_ok=True)

    # paper slide: dry rustle with a few crinkles, 0.5 s
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    env = np.minimum(1, t / 0.03) * np.exp(-t / 0.18)
    crinkle = (rng.random(n) < 0.002) * rng.normal(0, 3, n)
    save(out, "paper.wav", bp(noise + crinkle, 900, 7000) * env)

    # pen scribble loop, 2.4 s: strokes at ~7 Hz, ballpoint on paper
    n = int(2.4 * SR)
    t = np.arange(n) / SR
    strokes = 0.5 + 0.5 * np.sin(2 * np.pi * 6.8 * t + 2 * np.sin(2 * np.pi * 1.3 * t))
    gaps = (np.sin(2 * np.pi * 0.9 * t + 1) > -0.7).astype(float)
    sig = bp(rng.normal(0, 1, n), 1800, 9000) * strokes ** 2 * lp(gaps, 30)
    save(out, "pen.wav", sig, peak=0.6)

    # cafe door bell: bright inharmonic partials, struck three times
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    bell = np.zeros(n)
    for k, strike in enumerate((0.0, 0.14, 0.31)):
        tt = t - strike
        m = tt >= 0
        amp = (1.0, 0.6, 0.35)[k]
        for ratio, dec, a in ((1.0, 0.9, 1.0), (2.32, 0.6, 0.6), (4.25, 0.35, 0.4), (6.63, 0.2, 0.25)):
            f = 1980 * ratio * (1 + 0.002 * k)
            bell[m] += amp * a * np.sin(2 * np.pi * f * tt[m]) * np.exp(-tt[m] / dec)
    st = np.stack([bell, np.roll(bell, 30)], 1)
    save(out, "bell.wav", st, peak=0.7)

    # heartbeat: lub-dub, 1.0 s
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    hb = np.zeros(n)
    for start, amp in ((0.0, 1.0), (0.16, 0.7)):
        tt = t - start
        m = tt >= 0
        f = 55 + 25 * np.exp(-tt[m] * 30)
        hb[m] += amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt[m] * 14) * np.minimum(1, tt[m] / 0.004)
    save(out, "heartbeat.wav", lp(hb, 400))

    # riser: 3.0 s rising filtered noise + rising tone, cut dead at the end
    n = int(3.0 * SR)
    t = np.arange(n) / n
    noise = rng.normal(0, 1, n)
    r = bp(noise, 200 + 1500 * t ** 2, 800 + 9000 * t ** 2) * t ** 2.5
    f = 220 * 2 ** (2 * t)
    r += 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR) * t ** 3
    save(out, "riser.wav", np.stack([r, np.roll(r, 200)], 1), peak=0.8)

    # ceramic mug crash: thump + shatter noise + many short high pings + splash
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * 90 * t) * np.exp(-t * 30)
    shatter = bp(rng.normal(0, 1, n), 2500, 12000) * np.exp(-t * 9) * np.minimum(1, t / 0.002)
    pings = np.zeros(n)
    for i in range(40):
        t0 = abs(rng.normal(0, 0.12))
        f = rng.uniform(2500, 9000)
        tt = t - t0
        m = tt >= 0
        pings[m] += rng.uniform(0.2, 0.6) * np.sin(2 * np.pi * f * tt[m]) * np.exp(-tt[m] * rng.uniform(25, 60))
    splash = bp(rng.normal(0, 1, n), 300, 2500) * np.exp(-((t - 0.05) / 0.12) ** 2) * 0.6
    crash = 1.2 * thump + shatter + pings + splash
    save(out, "crash.wav", np.stack([crash, np.roll(crash, 90)], 1))
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
