"""Synthesize the small sounds of "The Crosswords" (numpy, no samples):

  scratch1..3.wav   one pencil letter on paper
  flick.wav         a card turned over
  lid.wav           the lid coming off a wooden box
  pour.wav          tea into a mug, the note rising as it fills
  scrape.wav        a kitchen chair pulled up

Everything else is reused from the earlier films (see the mixer).

usage: python3 tools/make_sfx_crosswords.py audio/sfx
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "broken-cookies", "tools"))
from make_sfx_cookies import SR, bp, burst, lp, put, rng, save, tone  # noqa: E402


def scratch(strokes):
    x = np.zeros(int((.07 * len(strokes) + .08) * SR))
    for i, (d, f) in enumerate(strokes):
        n = int(d * SR)
        t = np.arange(n) / SR
        g = np.sin(np.pi * t / d) ** .6 * (1 + .5 * np.sin(2 * np.pi * (60 + 20 * i) * t))
        put(x, bp(rng.standard_normal(n), f, f * 2.6) * g, .065 * i, 1.0 - .15 * (i % 2))
    return x


def flick(d=.34):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 900, 5200) * np.sin(np.pi * t / d) ** 1.6 * (1 + .6 * np.sin(2 * np.pi * 27 * t))
    put(x, burst(.08, .012, 300, 2600), d - .1, 1.1)
    return x


def lid():
    x = np.zeros(int(.75 * SR))
    n = int(.4 * SR)
    t = np.arange(n) / SR
    put(x, bp(rng.standard_normal(n), 260, 1300) * np.sin(np.pi * t / .4) * (1 + .7 * np.sin(2 * np.pi * 38 * t)), 0, .5)
    put(x, tone(.2, .035, 190, 1.0) + tone(.2, .02, 430, .5) + burst(.2, .006, 500, 3000) * .5, .38, .9)
    return x


def pour(d=1.3):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for _ in range(120):
        at_ = rng.random() * (d - .1)
        f = 380 + 520 * at_ / d + 260 * rng.random()
        k = int(.05 * SR)
        kk = np.arange(k) / SR
        put(x, np.sin(2 * np.pi * (f * kk + 2200 * kk ** 2)) * np.exp(-kk / .013), at_, .3 + .5 * rng.random())
    return (x + .5 * bp(rng.standard_normal(n), 450, 2000)) * np.clip(t / .08, 0, 1) * np.clip((d - t) / .25, 0, 1)


def scrape(d=.5):
    n = int(d * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(150 + 40 * np.sin(2 * np.pi * 3 * t) + 8 * lp(rng.standard_normal(n), 30) * 40) / SR
    return (lp(np.sign(np.sin(ph)), 1400) * .5 + bp(rng.standard_normal(n), 300, 1500)) * np.sin(np.pi * t / d) ** .7


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, x, pk in (("scratch1", scratch([(.06, 1800), (.05, 2200)]), .5), ("scratch2", scratch([(.05, 2000), (.06, 1700), (.04, 2400)]), .5),
                        ("scratch3", scratch([(.08, 1900)]), .5), ("flick", flick(), .5), ("lid", lid(), .6), ("pour", pour(), .5), ("scrape", scrape(), .45)):
        save(os.path.join(out, name + ".wav"), x, pk)
    print("sfx ->", out)
