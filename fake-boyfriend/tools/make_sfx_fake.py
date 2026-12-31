"""Synthesize the small sounds of "The Fake Boyfriend" (numpy, no samples):

  spoon.wav     a spoon on a wooden floor
  chair.wav     a chair dragged closer, in one rude jerk
  kettle.wav    his ears
  yank.wav      a menu leaving somebody's hands
  poof.wav      a pushy guy leaving a cafe
  heart.wav     one heartbeat
  run.wav       sneakers on a garden path
  bells.wav     wedding bells, a long way off

Everything else is reused from the earlier films (see the mixer).

usage: python3 tools/make_sfx_fake.py audio/sfx
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "broken-cookies", "tools"))
from make_sfx_cookies import SR, bp, burst, lp, put, rng, save, tone  # noqa: E402


def mix(*xs):
    out = np.zeros(max(len(x) for x in xs))
    for x in xs:
        out[:len(x)] += x
    return out


def ting(f0, dur=.5, d=.11):
    return mix(*[tone(dur, d / (1 + .5 * i), f0 * r, g) for i, (r, g) in enumerate(((1, .6), (2.71, .5), (5.2, .3), (8.4, .14)))])


def spoon():
    x = np.zeros(int(1.0 * SR))
    for t, g, f in ((0, 1, 1720), (.17, .6, 1810), (.29, .42, 1690), (.37, .3, 1850), (.43, .2, 1760), (.47, .13, 1800)):
        put(x, mix(ting(f), burst(.05, .004, 500, 5000) * .6, tone(.1, .015, 180, .5)), t, g)
    return x


def chair(d=.24):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 210 + 90 * t / d
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    x = bp(saw + .7 * rng.standard_normal(n), 250, 2600) * np.sin(np.pi * t / d) ** .6
    y = np.zeros(int((d + .12) * SR))
    put(y, x, 0, 1.0)
    put(y, mix(tone(.1, .02, 120, 1.0), burst(.08, .006, 300, 2500)) * 1.2, d - .02, .8)
    return y


def kettle(d=1.25):
    n = int(d * SR)
    t = np.arange(n) / SR
    k = np.clip(t / d, 0, 1)
    f = 900 + 1500 * k ** 1.5 + 25 * np.sin(2 * np.pi * 17 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + .35 * np.sin(2 * ph)) * k ** 1.4 * .7 + bp(rng.standard_normal(n), 2500, 9000) * k * .5
    return x * np.clip((d - t) / .06, 0, 1)


def yank():
    n = int(.34 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for lo, hi, a, b in ((500, 2500, 0, .5), (1500, 6000, .25, 1)):
        k = t / t[-1]
        x += bp(rng.standard_normal(n), lo, hi) * np.clip(np.sin(np.pi * np.clip((k - a) / (b - a), 0, 1)), 0, 1)
    put(x, burst(.04, .003, 1500, 8000), .02, 1.3)
    return x


def poof():
    n = int(.7 * SR)
    t = np.arange(n) / SR
    x = lp(rng.standard_normal(n), 1600) * np.exp(-t / .13) * np.clip(t / .008, 0, 1) * 2
    return mix(x, tone(.3, .06, 95, .9), bp(rng.standard_normal(n), 1500, 6000) * np.exp(-t / .22) * .25)


def heart():
    x = np.zeros(int(.5 * SR))
    put(x, mix(tone(.2, .05, 58, 1.0), tone(.1, .02, 110, .5)), .0, 1.0)
    put(x, mix(tone(.2, .045, 52, 1.0), tone(.1, .02, 96, .4)), .17, .7)
    return x


def run(d=1.0, rate=3.4):
    x = np.zeros(int((d + .15) * SR))
    i = 0
    while i / rate < d:
        put(x, mix(tone(.08, .014, 105 + 12 * (i % 2), .9), burst(.09, .012, 700, 4200) * .8), i / rate, 1.0)
        i += 1
    n = len(x)
    t = np.arange(n) / SR
    return x + .22 * bp(rng.standard_normal(n), 1800, 6500) * (.5 + .5 * np.sin(2 * np.pi * rate * t)) ** 2


def bells(d=3.2):
    x = np.zeros(int(d * SR))
    for i, f in enumerate((784, 659, 587, 392, 587, 784)):
        put(x, mix(*[tone(1.9, .8 / (1 + .6 * j), f * r, g) for j, (r, g) in enumerate(((.5, .4), (1, .8), (1.19, .35), (2.0, .3), (2.74, .14)))]), .02 + .36 * i, .8)
    return lp(x, 3200)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, x, pk in (("spoon", spoon(), .6), ("chair", chair(), .6), ("kettle", kettle(), .4), ("yank", yank(), .5), ("poof", poof(), .6), ("heart", heart(), .7),
                        ("run", run(), .5), ("bells", bells(), .5)):
        save(os.path.join(out, name + ".wav"), x, pk)
    print("sfx ->", out)
