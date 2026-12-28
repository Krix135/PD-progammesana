"""Synthesize the small sounds of "Our Song" (numpy, no samples):

  needle.wav     a needle going into a groove
  crackle.wav    six seconds of an old record
  runout.wav     the end of the record, going round
  step1..3.wav   a slipper on a rug, a shoe on wood
  sweep.wav      a broom that is being danced with
  flutter.wav    a paper label coming off
  ouch.wav       a heel on a toe

Everything else is reused from the earlier films (see the mixer).

usage: python3 tools/make_sfx_song.py audio/sfx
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


def crackle(d=6.0, per_s=26):
    n = int(d * SR)
    x = .05 * bp(rng.standard_normal(n), 300, 5000)
    for _ in range(int(per_s * d)):
        t = rng.random() * (d - .02)
        a = rng.random() ** 4
        put(x, burst(.012, .0012 + .0015 * rng.random(), 900, 7000), t, .15 + 1.3 * a)
    k = int(.05 * SR)
    x[:k] *= np.linspace(0, 1, k)
    x[-k:] *= np.linspace(1, 0, k)
    return x


def needle():
    x = np.zeros(int(.7 * SR))
    put(x, mix(tone(.18, .03, 88, 1.0), tone(.12, .012, 210, .5), burst(.1, .004, 700, 4500) * .7), .01, 1.0)
    put(x, burst(.08, .006, 500, 3000), .13, .45)
    put(x, crackle(.6, 40), .06, .5)
    return x


def runout():
    x = crackle(5.4, 14) * .8
    for i in range(4):
        put(x, mix(tone(.1, .02, 70, .8), burst(.05, .004, 400, 2500) * .6), .25 + 1.3 * i, .8)
    return x


def step(f, br):
    x = np.zeros(int(.22 * SR))
    put(x, mix(tone(.12, .018, f, .9), burst(.12, .01, 200, br)), .005, 1.0)
    put(x, burst(.09, .012, 250, br * .8), .055, .35)
    return x


def sweep(d=.5):
    n = int(d * SR)
    t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 1400, 6500) * np.sin(np.pi * t / d) ** 1.5 * (1 + .4 * np.sin(2 * np.pi * 40 * t))


def flutter(d=.8):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 1500, 6000) * np.clip(np.sin(2 * np.pi * 9 * t), 0, 1) ** 2 * np.exp(-t / .5) * .7
    put(x, bp(rng.standard_normal(int(.12 * SR)), 2200, 8000) * np.linspace(.2, 1, int(.12 * SR)), 0, 1.0)     # the tape letting go
    return x


def ouch():
    x = np.zeros(int(.45 * SR))
    put(x, mix(tone(.2, .04, 120, 1.0), burst(.15, .01, 300, 1800)), 0, 1.0)
    n = int(.3 * SR)
    t = np.arange(n) / SR
    put(x, np.sin(2 * np.pi * np.cumsum(520 - 700 * t) / SR) * np.exp(-t / .09), .03, .4)
    return x


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, x, pk in (("needle", needle(), .7), ("crackle", crackle(), .5), ("runout", runout(), .5), ("step1", step(95, 900), .5), ("step2", step(110, 1200), .5),
                        ("step3", step(150, 2600), .5), ("sweep", sweep(), .45), ("flutter", flutter(), .5), ("ouch", ouch(), .6)):
        save(os.path.join(out, name + ".wav"), x, pk)
    print("sfx ->", out)
