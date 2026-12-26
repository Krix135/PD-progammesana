"""Synthesize the cafe for "The Two Coffees" (numpy, no samples):

  saucer1.wav  saucer2.wav   a cup and saucer landing on a wooden table
  steam.wav                  the steam wand
  pour.wav                   milk into coffee
  stir.wav                   a spoon going round in a cup
  rattle.wav                 four cups on a wobbling tray
  slide.wav                  a saucer pushed across a table
  murmur.wav                 a cafe full of people, no words (loops)

Everything else is reused from the earlier films (see the mixer).

usage: python3 tools/make_sfx_coffee.py audio/sfx
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "broken-cookies", "tools"))
from make_sfx_cookies import SR, bp, burst, lp, put, rng, save, tone  # noqa: E402


def ting(f0, dur=0.4, d=0.09):
    """china: a few inharmonic partials"""
    return sum(tone(dur, d / (1 + .5 * i), f0 * r, g) for i, (r, g) in enumerate(((1, .6), (2.32, .4), (3.87, .25), (5.1, .12))))


def saucer(f0):
    x = np.zeros(int(0.55 * SR))
    put(x, tone(0.2, 0.03, 130, 1.0) + burst(0.2, 0.008, 400, 3000) * .5, 0.0, 1.0)
    put(x, ting(f0), 0.004, 0.5)
    put(x, ting(f0 * 1.13, .3, .05), 0.055, 0.28)
    put(x, ting(f0 * 1.07, .25, .04), 0.1, 0.14)
    return x


def steam(dur=1.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 2600, 9000) + .5 * bp(rng.standard_normal(n), 900, 2200) * (1 + .7 * np.sin(2 * np.pi * 31 * t + 3 * np.sin(9 * t)))
    return x * np.clip(t / .06, 0, 1) * np.clip((dur - t) / .4, 0, 1)


def pour(dur=1.1):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for _ in range(90):
        f = 420 + 500 * rng.random()
        k = int(.05 * SR)
        kk = np.arange(k) / SR
        put(x, np.sin(2 * np.pi * (f * kk + 2600 * kk ** 2)) * np.exp(-kk / .012), rng.random() * (dur - .1), .3 + .5 * rng.random())
    return (x + .5 * bp(rng.standard_normal(n), 500, 2200)) * np.clip(t / .08, 0, 1) * np.clip((dur - t) / .2, 0, 1)


def stir(n_=4, per=0.27):
    x = np.zeros(int((n_ * per + .3) * SR))
    for i in range(n_):
        put(x, ting(1900 + 160 * (i % 2), .25, .045), i * per, .8)
        put(x, ting(2250, .2, .03), i * per + .13, .4)
    return x


def rattle(dur=1.1):
    x = np.zeros(int((dur + .3) * SR))
    t = 0.0
    while t < dur:
        put(x, ting(1300 + 1500 * rng.random(), .2, .03), t, (.4 + .6 * rng.random()) * (1 - .6 * t / dur))
        t += .03 + .05 * rng.random()
    return x


def slide(dur=.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 300, 1500) * (1 + .5 * np.sin(2 * np.pi * 43 * t)) * np.sin(np.pi * t / dur) ** .8


def murmur(dur=9.0, voices=16):
    """voices through closed doors: buzzes with moving formants, low-passed until no word is left"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for v in range(voices):
        f0 = 95 + 130 * rng.random()
        grid = np.arange(0, dur + .3, .13)
        f = f0 * (1 + .1 * np.interp(t, grid, rng.standard_normal(len(grid))))
        ph = 2 * np.pi * np.cumsum(f) / SR
        src = sum(np.sin(k * ph) / k for k in range(1, 9))
        syl = np.clip(np.interp(t, grid, rng.random(len(grid)) * 1.7 - .45), 0, 1)
        long_ = np.arange(0, dur + 1.5, 1.1)
        syl *= np.clip(np.interp(t, long_, rng.random(len(long_)) * 2 - .5), 0, 1)
        out += bp(src * syl, 250 + 120 * rng.random(), 900 + 500 * rng.random()) * (.5 + rng.random())
    out = lp(out, 1500)
    k = int(.6 * SR)                    # a loop without a seam
    w = np.linspace(0, 1, k)
    out[:k] = out[:k] * w + out[-k:] * (1 - w)
    return out[:-k]


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, x, pk in (("saucer1", saucer(1480), .7), ("saucer2", saucer(1740), .7), ("steam", steam(), .5), ("pour", pour(), .5),
                        ("stir", stir(), .5), ("rattle", rattle(), .6), ("slide", slide(), .5), ("murmur", murmur(), .5)):
        save(os.path.join(out, name + ".wav"), x, pk)
    print("sfx ->", out)
