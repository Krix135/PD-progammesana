"""Synthesize the dogs for "The Matchmaker Dog" (numpy, no samples):

  bark1.wav  bark2.wav   Olive's two barks (the second one a little higher)
  yip.wav                Waffles, further away
  pant.wav               a happy dog breathing (loops)
  gallop.wav             four paws on grass, at full speed (loops)
  bounce.wav             a rubber ball landing: three bounces
  squeak.wav             the ball in a dog's mouth
  hammer.wav             a hammer on a picket
  pat.wav                a shovel patting earth
  sink.wav               a fence going down into the ground
  tock.wav               something small arrives on paper

Everything else is reused from the earlier films (see the mixer).

usage: python3 tools/make_sfx_dog.py audio/sfx
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "broken-cookies", "tools"))
from make_sfx_cookies import SR, bp, burst, lp, put, rng, save, tone  # noqa: E402


def bark(f0=330.0, dur=0.2, rough=0.5):
    """a glottal buzz that jumps up and falls, through an opening and closing mouth"""
    n = int((dur + 0.12) * SR)
    t = np.arange(n) / SR
    u = np.clip(t / dur, 0, 1)
    f = f0 * (0.72 + 0.75 * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** 0.8 - 0.22 * u)
    f *= 1 + 0.035 * np.interp(t, np.arange(0, dur + 0.2, 0.006), rng.standard_normal(len(np.arange(0, dur + 0.2, 0.006))))
    ph = 2 * np.pi * np.cumsum(f) / SR
    src = sum(np.sin(k * ph + 0.7 * k) / k ** 0.85 for k in range(1, 15))
    src = src * (1 + rough * 0.6 * np.sin(ph / 2)) + rough * 2.2 * rng.standard_normal(n)
    mouth = np.sin(np.pi * np.clip(u, 0, 1)) ** 0.6
    a, b = bp(src, 380, 800), bp(src, 850, 1500)
    c, d = bp(src, 1900, 3200), lp(src, 420)
    x = 0.9 * a + 1.5 * b * mouth + 0.8 * c * mouth + 0.35 * d
    env = np.clip(t / 0.007, 0, 1) * np.where(u < 0.45, 1, np.exp(-(u - 0.45) * 5.2)) * np.clip((dur + 0.1 - t) / 0.05, 0, 1)
    return np.tanh(1.3 * x * env / (np.abs(x * env).max() + 1e-9))


def pant(n_=6, per=0.29):
    buf = np.zeros(int(n_ * per * SR))
    for i in range(n_):
        for off, lo, hi, g in ((0.0, 900, 3600, 1.0), (per * 0.5, 1500, 5200, 0.55)):
            m = int(0.13 * SR)
            put(buf, bp(rng.standard_normal(m), lo, hi) * np.sin(np.pi * np.arange(m) / m) ** 1.5, i * per + off, g)
    return buf


def gallop(n_=4, per=0.36):
    buf = np.zeros(int(n_ * per * SR))
    for i in range(n_):
        for off, g in ((0.0, 0.7), (0.05, 1.0), (0.13, 0.8), (0.18, 0.6)):
            x = tone(0.08, 0.016, 105 + 30 * rng.random(), 0.9) + burst(0.08, 0.012, 500, 3000) * 0.5
            put(buf, x, i * per + off, g * (0.85 + 0.3 * rng.random()))
    return buf


def bounce():
    buf = np.zeros(int(0.8 * SR))
    for t, g in ((0.0, 1.0), (0.3, 0.45), (0.46, 0.2)):
        n = int(0.16 * SR)
        k = np.arange(n) / SR
        f = 150 + 190 * np.exp(-k / 0.012)
        put(buf, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k / 0.035) + 0.4 * burst(0.16, 0.004, 700, 3500), t, g)
    return buf


def squeak():
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    f = 1250 + 700 * np.sin(np.pi * t / 0.2) ** 2
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.sin(np.pi * t / 0.22) ** 0.7


def hammer():
    return tone(0.22, 0.03, 240, 0.8) + tone(0.22, 0.045, 1730, 0.22) + burst(0.22, 0.006, 900, 6000)


def pat():
    return tone(0.25, 0.04, 88, 1.0) + burst(0.25, 0.03, 250, 1800) * 0.5


def sink():
    n = int(0.62 * SR)
    t = np.arange(n) / SR
    r = lp(rng.standard_normal(n), 260) * 3 + bp(rng.standard_normal(n), 300, 1500) * 0.25 * (1 + np.sin(2 * np.pi * 27 * t))
    x = r * np.clip(t / 0.06, 0, 1) * np.clip((0.56 - t) / 0.1, 0, 1)
    put(x, tone(0.12, 0.03, 85, 1.0), 0.48, 1.4)
    return x


def tock():
    return tone(0.12, 0.014, 520, 0.8) + burst(0.12, 0.004, 900, 5000) * 0.6


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, x, pk in (("bark1", bark(330), 0.8), ("bark2", bark(372, 0.22), 0.8), ("yip", bark(520, 0.13, 0.3), 0.6), ("pant", pant(), 0.4),
                        ("gallop", gallop(), 0.6), ("bounce", bounce(), 0.7), ("squeak", squeak(), 0.4), ("hammer", hammer(), 0.6),
                        ("pat", pat(), 0.7), ("sink", sink(), 0.7), ("tock", tock(), 0.5)):
        save(os.path.join(out, name + ".wav"), x, pk)
    print("sfx ->", out)
