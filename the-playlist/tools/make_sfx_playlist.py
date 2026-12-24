"""Synthesize the sounds of the app for "The Playlist" (numpy, no samples):

  add.wav     a song lands in the list: a soft tap and two rising notes
  tick.wav    a wall clock's second hand
  scroll.wav  a list running under a thumb, slowing down
  letter.wav  a letter leaves the list: a small bright pop with air behind it

Everything else is reused from the earlier films (see the mixer).

usage: python3 tools/make_sfx_playlist.py audio/sfx
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "broken-cookies", "tools"))
from make_sfx_cookies import SR, bp, burst, put, rng, save, tone  # noqa: E402


def add():
    buf = np.zeros(int(0.7 * SR))
    put(buf, tone(0.1, 0.018, 190, 0.7) + burst(0.1, 0.003, 800, 4500) * 0.5, 0.0)
    for t, f in ((0.03, 880.0), (0.105, 1318.5)):
        put(buf, tone(0.5, 0.11, f, 0.5) + tone(0.5, 0.06, 2 * f, 0.12), t)
    return buf


def tick():
    buf = np.zeros(int(0.12 * SR))
    put(buf, burst(0.05, 0.003, 1800, 7000) + tone(0.05, 0.008, 1250, 0.3), 0.0)
    put(buf, burst(0.04, 0.002, 900, 4000) * 0.4, 0.028)
    return buf


def scroll(dur=0.62):
    buf = np.zeros(int((dur + 0.1) * SR))
    t, gap = 0.0, 0.021
    while t < dur:
        k = 1 - t / dur
        put(buf, burst(0.02, 0.0025, 1100, 5200) + tone(0.02, 0.004, 1650, 0.25), t, 0.35 + 0.65 * k)
        t += gap
        gap *= 1.09
    return buf


def letter():
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    air = bp(rng.standard_normal(n), 1200, 6000) * np.sin(np.pi * np.clip(t / 0.26, 0, 1)) ** 2 * 0.35
    f = 620 + 900 * (1 - np.exp(-t / 0.03))
    return air + 0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.05)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn, pk in (("add", add, 0.6), ("tick", tick, 0.5), ("scroll", scroll, 0.4), ("letter", letter, 0.5)):
        save(os.path.join(out, name + ".wav"), fn(), pk)
    print("sfx ->", out)
