"""Procedural sound effects for "The Secret Santa" (no samples, no AI).

  slip.wav       a paper slip: picked out of the hat, a crinkle, unfolded
                 with a snap (0.7 s)
  rummage.wav    a hand rummaging through folded slips in a felt hat (1.2 s)
  lid.wav        a gift box lid popping off: the cardboard "thup", the
                 ribbon's swish (0.5 s)
  sparkle.wav    a magic shimmer: a shower of tiny glassy tones (1.3 s)
  swoosh.wav     a soft whoosh for the cuts (0.5 s)
  flip.wav       a card flipping over: a quick flick and a tap (0.25 s)
  stamp.wav      a soft thump under the big words (0.35 s)
  pen.wav        a felt-tip drawing a little star: five squeaky strokes (0.8 s)
  printer.wav    an office printer: the motor, the rollers, a page out (2.2 s)
  ok.wav         a computer's happy two-tone "fixed" beep (0.45 s)
  keys.wav       a bunch of keys jingling into a hand (0.8 s)
  typing.wav     a burst of keyboard typing (1.6 s)
  needle.wav     a record needle dropping: the thump and the first crackle (0.8 s)
  crackle.wav    vinyl crackle and hiss (6 s loop)
  globe.wav      a snow globe shaken: the water sloshing, the glitter (1.3 s)
  drawer.wav     a desk drawer sliding open on its runners, the stop (1.0 s)
  shiver.wav     a gust of cold air from the vent (1.4 s)
  office.wav     the office: the air conditioning, keyboards far off, a
                 phone in another room (10 s loop)
  outside.wav    a snowy night street: the wind, the traffic far below (10 s loop)

usage: python3 tools/make_sfx_santa.py OUT_DIR
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "library-book", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "wrong-number", "tools"))
from make_sfx_p2 import SR, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402
from make_sfx_book import bp, flap, grains, hp, lp, modes, noise  # noqa: E402
from make_sfx_wrong import chirp, stick_slip, tone  # noqa: E402

rng = np.random.default_rng(1225)


def crinkle(n, t0, t1, rate, amp=1.0, lo=1800, hi=9000):
    """paper crinkling: clusters of tiny crackles"""
    x = grains(n, t0, t1, rate, lo=lo, hi=hi, amp=amp)
    t = np.arange(n) / SR
    body = bp(noise(n), 600, 3000) * np.sin(np.pi * np.clip((t - t0) / max(1e-3, t1 - t0), 0, 1)) * 0.12 * amp
    return x + body


def main(out):
    os.makedirs(out, exist_ok=True)

    # a slip: out of the hat, crinkle, unfold, snap
    n = int(0.7 * SR)
    x = crinkle(n, 0.02, 0.32, 260, 0.8) + flap(n, 0.38, amp=0.7, lo=700, hi=6000, decay=0.03)
    x += flap(n, 0.45, amp=0.45, lo=1500, hi=8000, decay=0.012)
    save(out, "slip.wav", stereo(room(x, 0.06), 6), peak=0.6)

    # rummaging in the hat
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = crinkle(n, 0.0, 1.15, 420, 0.6, lo=1500, hi=7000)
    x += lp(noise(n), 500) * np.sin(np.pi * np.clip(t / 1.15, 0, 1)) * 0.25     # the felt
    for t0 in (0.18, 0.5, 0.86):
        x += flap(n, t0, amp=0.35, lo=800, hi=5000, decay=0.02)
    save(out, "rummage.wav", stereo(x, 9), peak=0.5)

    # a box lid popping off
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    thup = np.sin(2 * np.pi * np.cumsum(140 + 260 * np.exp(-t / 0.012)) / SR) * env_ad(t, 0.001, 0.05)
    card = modes(n, [320, 610, 980, 1500], [0.03, 0.02, 0.015, 0.01], [0.6, 0.4, 0.25, 0.12], t0=0.002)
    swish = bp(noise(n), 2000, 8000) * np.exp(-((t - 0.12) / 0.06) ** 2) * 0.25
    save(out, "lid.wav", stereo(room(thup * 1.2 + card + swish, 0.08), 7), peak=0.65)

    # sparkle: a shower of tiny glassy tones, falling and fading
    n = int(1.3 * SR)
    x = np.zeros(n)
    glass = ((1, 1.0, 1.0), (2.76, 0.3, 0.4))
    scale = [1174.7, 1318.5, 1480.0, 1760.0, 1975.5, 2349.3, 2637.0, 2960.0, 3520.0]
    for i in range(22):
        t0 = 0.6 * (i / 22) ** 1.3 + rng.uniform(0, 0.03)
        f = scale[int(rng.integers(0, len(scale)))]
        x += tone(n, f, t0, rng.uniform(0.12, 0.3), partials=glass) * (1 - 0.6 * i / 22) * rng.uniform(0.5, 1.0)
    x += hp(noise(n), 6000) * np.exp(-np.arange(n) / SR / 0.25) * 0.05
    left, right = x.copy(), np.roll(x, 90)
    save(out, "sparkle.wav", np.stack([left, right], 1), peak=0.5)

    # a whoosh
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / 0.45, 0, 1)) ** 2
    x = np.zeros(n)
    for i in range(6):
        lo = 300 * 1.5 ** i
        x += bp(noise(n), lo, lo * 1.6) * np.exp(-((t - 0.12 - 0.04 * i) / 0.09) ** 2) * (1 - i * 0.1)
    save(out, "swoosh.wav", stereo(x * env, 30), peak=0.5)

    # a card flipping: a flick and a tap
    n = int(0.25 * SR)
    x = flap(n, 0.0, amp=0.8, lo=1200, hi=8000, decay=0.015) + modes(n, [900, 1800], [0.02, 0.01], [0.4, 0.2],
                                                                     t0=0.06)
    save(out, "flip.wav", stereo(x, 5), peak=0.5)

    # stamp: a soft thump
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(60 + 90 * np.exp(-t / 0.02)) / SR) * env_ad(t, 0.002, 0.09)
    x += lp(noise(n), 1200) * env_ad(t, 0.001, 0.02) * 0.3
    save(out, "stamp.wav", stereo(x, 4), peak=0.7)

    # a felt-tip drawing a star: five strokes
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for i in range(5):
        a = 0.03 + 0.14 * i
        e = np.sin(np.pi * np.clip((t - a) / 0.12, 0, 1))
        x += bp(noise(n), 2500 + 300 * i, 6000) * e * 0.4
        x += stick_slip(n, lambda tt: 240.0, 1800, 1200, 4000,
                        lambda tt, a=a: 0.25 * math.sin(math.pi * min(1, max(0, (tt - a) / 0.12)))) * 0.2
    save(out, "pen.wav", stereo(x, 3), peak=0.4)

    # the printer: motor, rollers, a page out
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    run = np.clip(t / 0.1, 0, 1) * np.clip((2.0 - t) / 0.15, 0, 1)
    motor = np.sin(2 * np.pi * np.cumsum(180 + 40 * np.sin(2 * np.pi * 2.2 * t)) / SR) * 0.25
    motor += np.sin(2 * np.pi * np.cumsum(360 + 80 * np.sin(2 * np.pi * 2.2 * t)) / SR) * 0.1
    rollers = bp(noise(n), 400, 2000) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t)) * 0.25
    head = np.zeros(n)
    for i in range(6):                                                 # the print head going back and forth
        a = 0.2 + 0.28 * i
        head += bp(noise(n), 1500, 4000) * np.exp(-((t - a) / 0.06) ** 2) * 0.3
    page = flap(n, 1.85, amp=0.7, lo=600, hi=6000, decay=0.05)
    clunk = modes(n, [180, 420, 900], [0.05, 0.03, 0.015], [0.6, 0.3, 0.15], t0=0.02)
    save(out, "printer.wav", stereo(room((motor + rollers + head) * run + page + clunk, 0.12), 11), peak=0.55)

    # "fixed": a happy two-tone beep
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f, a in ((1318.5, 0.0), (1975.5, 0.13)):
        g = np.clip((t - a) / 0.005, 0, 1) * np.clip((a + 0.11 - t) / 0.01, 0, 1)
        x += (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(2 * np.pi * 2 * f * t)) * g
    save(out, "ok.wav", stereo(room(x, 0.1), 6), peak=0.45)

    # keys: a jingle into a hand
    n = int(0.8 * SR)
    x = np.zeros(n)
    for i in range(9):
        t0 = 0.02 + 0.32 * (i / 9) ** 0.8 + rng.uniform(0, 0.02)
        k = rng.uniform(0.85, 1.25)
        x += modes(n, [3100 * k, 4700 * k, 6900 * k, 8800 * k], [0.06, 0.05, 0.03, 0.02],
                   [0.5, 0.4, 0.25, 0.15], t0=t0) * rng.uniform(0.4, 1.0)
    x += lp(noise(n), 600) * env_ad(np.arange(n) / SR - 0.4, 0.002, 0.04) * (np.arange(n) / SR > 0.4) * 0.5
    save(out, "keys.wav", stereo(room(x, 0.06), 8), peak=0.5)

    # typing
    n = int(1.6 * SR)
    x = np.zeros(n)
    t0 = 0.02
    while t0 < 1.5:
        k = rng.uniform(0.9, 1.15)
        x += modes(n, [1700 * k, 2900 * k, 4500 * k], [0.008, 0.006, 0.004], [0.6, 0.35, 0.2], t0=t0)
        x += modes(n, [160 * k, 330 * k], [0.02, 0.01], [0.35, 0.15], t0=t0)
        t0 += rng.uniform(0.07, 0.16) if rng.uniform() > 0.12 else 0.3
    save(out, "typing.wav", stereo(x, 4), peak=0.45)

    # needle drop and the crackle loop
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(45 + 40 * np.exp(-t / 0.03)) / SR) * env_ad(t, 0.002, 0.12)
    x += grains(n, 0.05, 0.8, 30, lo=1500, hi=9000, amp=0.5) + hp(noise(n), 3000) * 0.02 * (t > 0.05)
    save(out, "needle.wav", stereo(x, 3), peak=0.55)
    n = int(6.3 * SR)
    chans = []
    for c in range(2):
        cr = grains(n, 0.0, 6.3, 22, lo=1200, hi=10000, amp=0.6)
        pops = grains(n, 0.0, 6.3, 1.2, lo=300, hi=3000, amp=1.0, dur=(0.002, 0.006))
        hiss = hp(noise(n), 4000) * 0.03 + lp(noise(n), 200) * 0.05
        rumble = np.sin(2 * np.pi * 0.555 * np.arange(n) / SR) * 0.0                     # 33 rpm: silent here
        chans.append(loopify(cr + pops + hiss + rumble, 0.3))
    save(out, "crackle.wav", np.stack(chans, 1), peak=0.35)

    # the snow globe: slosh and glitter
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    slosh = np.zeros(n)
    for a in (0.0, 0.22, 0.44):
        slosh += lp(noise(n), 700) * np.sin(np.pi * np.clip((t - a) / 0.25, 0, 1)) ** 2
    glitter = np.zeros(n)
    for i in range(18):
        t0 = rng.uniform(0.1, 1.0)
        glitter += tone(n, rng.uniform(4000, 7500), t0, 0.05) * rng.uniform(0.1, 0.25)
    glass = modes(n, [2100, 3400], [0.1, 0.06], [0.15, 0.08], t0=0.01)
    save(out, "globe.wav", stereo(slosh * 0.6 + glitter + glass, 12), peak=0.5)

    # the drawer: the runners, the stop
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    slide = np.sin(np.pi * np.clip((t - 0.02) / 0.6, 0, 1))
    runners = bp(noise(n), 300, 1600) * slide * (1 + 0.4 * np.sin(2 * np.pi * 31 * t)) * 0.5
    balls = grains(n, 0.05, 0.6, 90, lo=2000, hi=6000, amp=0.25)
    stop = modes(n, [150, 380, 760, 1300], [0.08, 0.05, 0.03, 0.02], [0.8, 0.5, 0.3, 0.15], t0=0.62)
    things = modes(n, [2600, 3900], [0.05, 0.03], [0.2, 0.1], t0=0.64)                 # pens rolling inside
    save(out, "drawer.wav", stereo(room(runners + balls + stop + things, 0.1), 8), peak=0.6)

    # a gust of cold air from the vent
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    g = np.sin(np.pi * np.clip(t / 1.35, 0, 1)) ** 1.5
    x = (bp(noise(n), 300, 1200) * 0.6 + hp(noise(n), 2500) * 0.15) * g
    x += np.sin(2 * np.pi * np.cumsum(900 + 300 * g) / SR) * 0.02 * g                   # the grille whistles
    save(out, "shiver.wav", stereo(x, 40), peak=0.45)

    # the office: the air conditioning, keyboards far off, a phone in another room
    n = int(10.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        hvac = lp(noise(n), 600) * 0.5 + bp(noise(n), 150, 400) * 0.2
        hum = np.sin(2 * np.pi * 120 * t) * 0.02
        keys = np.zeros(n)
        t0 = rng.uniform(0, 0.5)
        while t0 < 10.4:
            keys += modes(n, [1800, 3000], [0.006, 0.004], [0.12, 0.06], t0=t0)
            t0 += rng.uniform(0.08, 0.2) if rng.uniform() > 0.1 else rng.uniform(0.8, 2.0)
        ring = np.zeros(n)
        if c == 0:
            for a in (4.2, 4.6):
                gt = (t > a) & (t < a + 0.3)
                ring += np.sin(2 * np.pi * 900 * t) * np.sin(2 * np.pi * 18 * t) * gt * 0.05
        chans.append(loopify(hvac + hum + lp(keys, 4000) * 0.6 + lp(ring, 3000), 0.3))
    save(out, "office.wav", np.stack(chans, 1), peak=0.35)

    # a snowy night street
    n = int(10.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        gust = 0.6 + 0.4 * np.clip(lp(noise(n), 0.5) * 30, -1, 1)
        wind = bp(noise(n), 200, 900) * gust * 0.5 + hp(noise(n), 3000) * 0.02 * gust
        traffic = lp(noise(n), 160) * 0.5
        car = lp(noise(n), 700) * np.exp(-((t - (3.0 + 4.0 * c)) / 1.3) ** 2) * 0.4
        chans.append(loopify(wind + traffic + car, 0.3))
    save(out, "outside.wav", np.stack(chans, 1), peak=0.35)
    print("sfx ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
