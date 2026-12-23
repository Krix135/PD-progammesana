"""Synthesize the kitchen sounds for "The Broken Cookies" (numpy, no samples):

  snap.wav      a cookie breaking: a dry crack, then a spray of crumbs
  crumbs.wav    crumbs falling on wood
  land.wav      a cookie half landing on a napkin: a soft tock
  jar.wav       a heavy glass jar put down on wood: a thud, a ring, a rattle
  plate.wav     china touching china
  rain.wav      rain on a pavement and an awning (loops)

Everything else is reused from the earlier films (see the mixer).

usage: python3 tools/make_sfx_cookies.py audio/sfx
"""
import os
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
rng = np.random.default_rng(83)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo / (SR / 2), hi / (SR / 2)], "band", output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), "low", output="sos"), x)


def burst(dur, tau, lo, hi):
    n = int(dur * SR)
    return bp(rng.standard_normal(n), lo, hi) * np.exp(-np.arange(n) / (tau * SR))


def tone(dur, tau, f, a=1.0):
    t = np.arange(int(dur * SR)) / SR
    return a * np.sin(2 * np.pi * f * t) * np.exp(-t / tau)


def put(buf, x, t, g=1.0):
    i = int(t * SR)
    e = min(len(buf), i + len(x))
    if e > i:
        buf[i:e] += g * x[: e - i]


def crumbs(n_=26, dur=0.6, start=0.0):
    buf = np.zeros(int((dur + 0.1) * SR))
    for _ in range(n_):
        t = start + (dur - start) * rng.random() ** 1.7
        put(buf, burst(0.03, 0.0022 + 0.002 * rng.random(), 1500 + 1800 * rng.random(), 7500), t,
            0.12 + 0.3 * rng.random() * (1 - t / dur))
    return buf


def snap():
    buf = np.zeros(int(0.75 * SR))
    for t, g in ((0.0, 0.5), (0.011, 1.0), (0.019, 0.7), (0.034, 0.35)):
        put(buf, burst(0.06, 0.005, 900, 6500), t, g)
        put(buf, tone(0.06, 0.012, 420 - 2600 * t, 0.35), t, g)
    put(buf, crumbs(30, 0.55), 0.05, 0.8)
    return buf


def land():
    buf = np.zeros(int(0.35 * SR))
    put(buf, tone(0.12, 0.022, 210, 0.9) + burst(0.12, 0.006, 500, 3500) * 0.9, 0.0)
    put(buf, tone(0.08, 0.014, 260, 0.4) + burst(0.08, 0.004, 700, 4000) * 0.4, 0.055)
    put(buf, crumbs(7, 0.2), 0.03, 0.4)
    return buf


def jar():
    buf = np.zeros(int(1.7 * SR))
    for x, g in ((tone(0.5, 0.07, 82), 1.0), (tone(0.4, 0.05, 131), 0.6), (burst(0.5, 0.02, 90, 900), 1.2)):
        put(buf, x, 0.0, g)
    for f, a, tau in ((1310, 0.16, 0.32), (2480, 0.10, 0.22), (3390, 0.07, 0.16), (4710, 0.04, 0.1)):
        put(buf, tone(1.4, tau, f, a), 0.004)
    for k, t in enumerate((0.085, 0.15, 0.2, 0.235, 0.26)):
        for x, g in ((tone(0.2, 0.03, 1310 + 40 * k), 0.16), (tone(0.15, 0.03, 96), 0.4),
                     (burst(0.05, 0.004, 1500, 6000), 0.25)):
            put(buf, x, t, g * 0.7 ** k)
    put(buf, crumbs(34, 0.7), 0.05, 0.5)
    return buf


def plate():
    buf = np.zeros(int(0.7 * SR))
    for f, a, tau in ((2140, 0.5, 0.10), (3260, 0.35, 0.08), (4890, 0.22, 0.05), (6900, 0.1, 0.03)):
        put(buf, tone(0.6, tau, f, a), 0.0)
        put(buf, tone(0.5, tau * 0.7, f * 1.012, a * 0.4), 0.045)
    put(buf, burst(0.03, 0.002, 2000, 9000), 0.0, 0.5)
    return buf


def rain(dur=6.0):
    n = int(dur * SR)
    x = 0.5 * bp(rng.standard_normal(n), 500, 7000) + 0.5 * lp(rng.standard_normal(n), 900)
    for _ in range(420):
        t = rng.random() * (dur - 0.05)
        put(x, burst(0.03, 0.003, 700 + 1500 * rng.random(), 5000), t, 0.6 + 1.2 * rng.random())
    f = int(0.5 * SR)                    # a seamless loop
    k = np.linspace(0, 1, f)
    x[:f] = x[:f] * k + x[-f:] * (1 - k)
    return x[:-f]


def save(path, x, peak=0.7):
    x = x / (np.abs(x).max() + 1e-9) * peak
    wavfile.write(path, SR, (np.stack([x, x], axis=1) * 32767).astype(np.int16))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn, pk in (("snap", snap, 0.8), ("crumbs", crumbs, 0.4), ("land", land, 0.7), ("jar", jar, 0.8),
                         ("plate", plate, 0.5), ("rain", rain, 0.5)):
        save(os.path.join(out, name + ".wav"), fn(), pk)
    print("sfx ->", out)
