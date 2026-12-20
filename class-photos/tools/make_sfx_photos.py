"""Synthesize the camera sounds for "The Class Photos" (numpy, no samples):

  shutter.wav      a camera shutter: the mirror up, the curtain, the mirror down
  flash_whine.wav  a flash charging: a thin rising whine
  flash_pop.wav    the flash firing: a bright pop and a soft thump

Everything else is reused from the earlier films (see the mixer).

usage: python3 tools/make_sfx_photos.py audio/sfx
"""
import os
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
rng = np.random.default_rng(2026)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo / (SR / 2), hi / (SR / 2)], "band", output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), "low", output="sos"), x)


def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def click(dur, tau, lo, hi, thump_f=0.0, thump_a=0.0):
    n = int(dur * SR)
    x = bp(rng.standard_normal(n), lo, hi) * env_exp(n, tau)
    if thump_f:
        t = np.arange(n) / SR
        x += thump_a * np.sin(2 * np.pi * thump_f * t) * env_exp(n, tau * 2.5)
    return x


def place(buf, x, t):
    i = int(t * SR)
    e = min(len(buf), i + len(x))
    buf[i:e] += x[: e - i]


def shutter():
    buf = np.zeros(int(0.32 * SR))
    place(buf, click(0.05, 0.004, 1800, 7000, 180, 0.5), 0.0)           # the mirror up
    place(buf, 0.5 * click(0.03, 0.002, 3000, 9000), 0.018)             # the curtain
    place(buf, 0.8 * click(0.06, 0.006, 1200, 5200, 140, 0.6), 0.075)   # the mirror down
    place(buf, 0.18 * click(0.12, 0.03, 2500, 6000), 0.08)              # a little rattle
    return buf


def flash_whine():
    dur = 1.1
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 2600 + 5200 * (t / dur) ** 0.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    a = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.08) * (0.4 + 0.6 * t / dur)
    return 0.22 * (np.sin(ph) + 0.25 * np.sin(2 * ph)) * a


def flash_pop():
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    pop = bp(rng.standard_normal(n), 900, 9000) * env_exp(n, 0.012)
    thump = np.sin(2 * np.pi * (90 + 60 * np.exp(-t / 0.03)) * t) * env_exp(n, 0.06)
    tail = lp(rng.standard_normal(n), 3000) * env_exp(n, 0.12) * 0.08
    return pop + 0.7 * thump + tail


def save(path, x, peak=0.7):
    x = x / (np.abs(x).max() + 1e-9) * peak
    st = np.stack([x, x], axis=1)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    save(os.path.join(out, "shutter.wav"), shutter())
    save(os.path.join(out, "flash_whine.wav"), flash_whine(), 0.5)
    save(os.path.join(out, "flash_pop.wav"), flash_pop())
    print("sfx ->", out)
