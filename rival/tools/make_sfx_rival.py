"""Procedural sound effects for "The Rival" (no samples, no AI).

  impact.wav     a trailer hit: a sub drop, a body thump, a burst of air and
                 a long rumbling tail (2.5 s)
  crackle.wav    electricity: lightning crackling along the split (0.9 s)
  zap.wav        a short spark (0.25 s)
  paper_slam.wav a test paper slammed down on a desk
  marker.wav     a red pen circling a score: a felt-tip squeak (0.6 s)
  snap.wav       a pencil snapping in a fist: the crack, wood splinters
  blip_hi.wav    a point on the scoreboard (hers), and blip_lo.wav (his)
  classroom.wav  a classroom between lessons: chatter, chairs, a pen
                 clicking (10 s loop)
  library.wav    a library at night: a big quiet room, the air, now and then
                 a page turning far off (10 s loop)
  scrape.wav     a chair pulled out on a wooden floor (0.7 s)
  books.wav      a stack of books dropped on a table
  eraser.wav     an eraser rubbing out an answer (1.2 s)
  hall.wav       the graduation hall: a big crowd murmuring (10 s loop)
  mic.wav        a microphone tapped: a thump through the PA
  ooh.wav        a crowd going "ooooh" (1.4 s)
  cheer.wav      the crowd cheering and clapping (4 s)
  confetti.wav   a confetti popper: the pop, paper fluttering down (1.8 s)
  flicker.wav    a broken lamp trying to come on: the ballast buzzing on and
                 off, a tick and a spark (1.4 s)

usage: python3 tools/make_sfx_rival.py OUT_DIR
"""
import os
import sys

import numpy as np
from scipy.signal import butter, lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
from make_sfx_p2 import SR, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402

rng = np.random.default_rng(9899)


def lp(x, fc, order=2):
    b, a = butter(order, min(fc, SR / 2 - 100) / (SR / 2), "low")
    return lfilter(b, a, x)


def hp(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "high")
    return lfilter(b, a, x)


def bp(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], "band")
    return lfilter(b, a, x)


def noise(n):
    return rng.normal(0, 1, n)


def grains(n, t0, t1, rate, lo=1500, hi=9000, amp=1.0, dur=(0.001, 0.004)):
    """a train of tiny clicks between t0 and t1 (s)"""
    x = np.zeros(n)
    tt = t0
    while tt < t1:
        a = int(tt * SR)
        L = max(2, int(SR * rng.uniform(*dur)))
        if a + L < n:
            x[a:a + L] += noise(L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.3, 1.0)
        tt += rng.exponential(1 / rate)
    return bp(x, lo, hi) * amp


def modes(n, freqs, decays, amps, t0=0.0):
    """a struck object: a few inharmonic partials"""
    t = np.arange(n) / SR - t0
    x = np.zeros(n)
    m = t >= 0
    for f, d, a in zip(freqs, decays, amps):
        x[m] += a * np.sin(2 * np.pi * f * t[m] + rng.uniform(0, 6)) * np.exp(-t[m] / d)
    return x * np.clip(t / 0.0015, 0, 1)


def murmur(n, k, lo=300, hi=900, rate=(3.0, 5.5)):
    """people talking: formant-ish bands that come and go at syllable rate"""
    t = np.arange(n) / SR
    x = np.zeros(n)
    for j in range(k):
        f0 = rng.uniform(lo, hi)
        band = bp(noise(n), f0, f0 * 2.6)
        syl = 0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(*rate) * t + rng.uniform(0, 6))
        phrase = np.clip(lp(noise(n), 0.6) * 40, 0, 1) ** 1.5
        x += band * syl * phrase
    return lp(x, 2600)


def voice(n, t, f0, formants, vib=5.0):
    """one voice singing a vowel: a pulse train through a few formant bands"""
    ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.012 * np.sin(2 * np.pi * vib * t + rng.uniform(0, 6)))) / SR
    src = sum(np.sin(k * ph) / k for k in range(1, 30))
    src = src + noise(n) * 0.15
    return sum(bp(src, f * 0.85, f * 1.15) * a for f, a in formants)


def claps(n, t0, t1, rate, amp=1.0):
    """applause: many hands, each clap a short bright burst"""
    x = np.zeros(n)
    tt = t0
    while tt < t1:
        a = int(tt * SR)
        L = int(SR * rng.uniform(0.006, 0.014))
        if a + L < n:
            f = rng.uniform(900, 2400)
            x[a:a + L] += bp(noise(L), f * 0.6, f * 1.8) * np.exp(-np.arange(L) / (L / 4)) * rng.uniform(0.3, 1)
        tt += rng.exponential(1 / rate)
    return x * amp


def main(out):
    os.makedirs(out, exist_ok=True)

    # ---- the trailer hit
    n = int(2.6 * SR)
    t = np.arange(n) / SR
    f = 34 + 48 * np.exp(-t * 9)                                     # the sub dropping
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6) * (1 - np.exp(-t * 300))
    body = modes(n, [62, 95, 140], [0.35, 0.2, 0.12], [0.6, 0.4, 0.25])
    air = lp(noise(n), 3000) * np.exp(-t * 28) * 0.9 + bp(noise(n), 3000, 12000) * np.exp(-t * 60) * 0.35
    tail = lp(noise(n), 220) * np.exp(-t * 1.5) * 0.7 * (1 - np.exp(-t * 8))
    x = sub * 1.2 + body + air + tail
    save(out, "impact.wav", stereo(room(x, 0.35, times=(0.06, 0.09, 0.13, 0.19, 0.27)), 18), peak=0.9)

    # ---- electricity: the lightning crackling along the split
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        x = grains(n, 0.0, 0.8, 900, 1500, 12000, amp=1.0, dur=(0.0003, 0.002))
        x += grains(n, 0.0, 0.6, 160, 300, 4000, amp=1.2, dur=(0.002, 0.008))
        hum = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.12 + np.sin(2 * np.pi * 60 * t) * 0.1
        x = (x + bp(hum, 100, 3000)) * env_ad(t, 0.005, 0.35)
        chans.append(x)
    save(out, "crackle.wav", np.stack(chans, 1), peak=0.6)
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    x = grains(n, 0.0, 0.08, 1500, 2000, 12000, dur=(0.0003, 0.0015)) * np.exp(-t * 25)
    x += bp(noise(n), 300, 2500) * np.exp(-t * 80) * 0.6
    save(out, "zap.wav", stereo(x, 4), peak=0.5)

    # ---- a test paper slammed down on a desk
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    x = lp(noise(n), 1800) * np.exp(-t * 70) * 1.0                   # the air the paper pushes out
    x += modes(n, [120, 210, 340, 520], [0.09, 0.06, 0.04, 0.025], [0.8, 0.5, 0.3, 0.15])   # the desk
    x += bp(noise(n), 2500, 9000) * np.exp(-t * 140) * 0.5             # the paper's edge
    save(out, "paper_slam.wav", stereo(room(x, 0.25), 8), peak=0.7)

    # ---- a red felt-tip circling: a squeaky loop
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    f = 1500 + 500 * np.sin(2 * np.pi * 2.2 * t) + 120 * np.sin(2 * np.pi * 37 * t)
    sq = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 11 * t)))
    x = sq * 0.25 + bp(noise(n), 2000, 7000) * 0.3
    x *= np.sin(np.pi * np.clip(t / 0.58, 0, 1)) ** 0.5
    save(out, "marker.wav", stereo(room(x, 0.12), 3), peak=0.35)

    # ---- a pencil snapping
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    x = hp(noise(n), 800) * np.exp(-t * 400) * 1.2                     # the crack
    x += modes(n, [1350, 2100, 3300, 4700], [0.03, 0.02, 0.012, 0.008], [0.5, 0.35, 0.2, 0.12])   # the wood
    x += grains(n, 0.01, 0.12, 700, 1500, 9000, amp=0.5, dur=(0.0005, 0.003))   # splinters
    x += modes(n, [900, 1600], [0.02, 0.012], [0.2, 0.1], t0=0.04)    # the second half giving way
    save(out, "snap.wav", stereo(room(x, 0.2), 4), peak=0.75)

    # ---- the scoreboard's points
    for name, f0 in (("blip_hi.wav", 1568), ("blip_lo.wav", 1175)):
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        x = (np.sin(2 * np.pi * f0 * t) + 0.3 * np.sin(2 * np.pi * 2 * f0 * t)) * env_ad(t, 0.002, 0.03)
        x += hp(noise(n), 4000) * np.exp(-t * 600) * 0.2
        save(out, name, np.stack([x, x], 1), peak=0.35)

    # ---- the classroom between lessons (10 s loop)
    n = int(10.0 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        x = murmur(n, 6, 280, 1000, (3.5, 6.0)) * 1.4 + lp(noise(n), 300) * 0.25
        for t0 in (2.1 + sd * 0.3, 7.4 - sd * 0.2):                           # a chair shifting
            tq = np.clip(t - t0, 0, None)
            fr = 300 + 200 * np.clip(tq / 0.3, 0, 1)
            sc = np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR)) * env_ad(tq, 0.03, 0.12) * (t > t0)
            x += bp(sc, 300, 2500) * 0.08
        for t0 in (4.0, 4.25, 8.8):                                           # a pen clicking
            x += modes(n, [3800, 6100], [0.004, 0.003], [0.08, 0.04], t0=t0 + sd * 0.01)
        chans.append(loopify(x, 0.12))
    save(out, "classroom.wav", np.stack(chans, 1), peak=0.4)

    # ---- the library at night (10 s loop)
    chans = []
    for sd in (0, 1):
        x = lp(noise(n), 260) * 1.0 + bp(noise(n), 500, 1800) * 0.05
        x += 0.02 * np.sin(2 * np.pi * 50 * t + sd)
        for t0 in (3.3, 8.1):                                                  # a page turning far off
            tq = np.clip(t - t0, 0, None)
            x += grains(n, t0, t0 + 0.25, 600, 1500, 7000, amp=0.15, dur=(0.0008, 0.004)) * \
                env_ad(tq, 0.05, 0.12)
        chans.append(loopify(x, 0.12))
    save(out, "library.wav", np.stack(chans, 1), peak=0.3)

    # ---- a chair pulled out on a wooden floor
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    fr = 160 + 120 * np.sin(np.pi * np.clip(t / 0.5, 0, 1)) + 25 * np.sin(2 * np.pi * 31 * t)
    st = np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR))
    x = bp(st, 200, 3000) * np.sin(np.pi * np.clip(t / 0.5, 0, 1)) * 0.3
    x += lp(noise(n), 400) * np.sin(np.pi * np.clip(t / 0.5, 0, 1)) * 0.3
    x += modes(n, [140, 260], [0.08, 0.05], [0.3, 0.15], t0=0.52)            # the legs landing
    save(out, "scrape.wav", stereo(room(x, 0.3), 6), peak=0.45)

    # ---- a stack of books dropped on a table
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = modes(n, [85, 150, 230, 410], [0.12, 0.08, 0.06, 0.03], [1.0, 0.6, 0.35, 0.15])
    x += lp(noise(n), 900) * np.exp(-t * 45) * 0.9
    x += modes(n, [95, 180], [0.08, 0.05], [0.4, 0.2], t0=0.05)               # the second book
    x += bp(noise(n), 1200, 6000) * np.exp(-np.clip(t - 0.06, 0, None) * 50) * (t > 0.06) * 0.25   # pages flap
    save(out, "books.wav", stereo(room(x, 0.35, times=(0.05, 0.08, 0.12, 0.17, 0.24)), 8), peak=0.8)

    # ---- an eraser rubbing
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    rub = np.abs(np.sin(2 * np.pi * 4.2 * t)) ** 1.5
    x = bp(noise(n), 400, 2500) * rub * 0.6 + bp(noise(n), 2500, 6000) * rub * 0.15
    x *= np.sin(np.pi * np.clip(t / 1.15, 0, 1)) ** 0.4
    save(out, "eraser.wav", stereo(room(x, 0.12), 3), peak=0.35)

    # ---- the graduation hall: a big crowd murmuring (10 s loop)
    n = int(10.0 * SR)
    chans = []
    for sd in (0, 1):
        x = murmur(n, 12, 250, 1100, (3.0, 6.0)) * 1.2 + lp(noise(n), 350) * 0.4
        chans.append(loopify(room(x, 0.5, times=(0.05, 0.08, 0.13, 0.19, 0.28)), 0.12))
    save(out, "hall.wav", np.stack(chans, 1), peak=0.4)

    # ---- a microphone tapped
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 18) + lp(noise(n), 1200) * np.exp(-t * 60) * 0.5
    save(out, "mic.wav", stereo(room(x, 0.5, times=(0.07, 0.11, 0.16, 0.23, 0.31)), 4), peak=0.5)

    # ---- the crowd: "ooooh"
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        x = np.zeros(n)
        for k in range(22):
            base = rng.choice([rng.uniform(110, 160), rng.uniform(200, 290)])
            rise = 1 + 0.35 * np.clip((t - rng.uniform(0.1, 0.3)) / 0.7, 0, 1) ** 1.5
            fall = 1 - 0.12 * np.clip((t - 1.0) / 0.5, 0, 1)
            env = np.clip((t - rng.uniform(0, 0.15)) / 0.25, 0, 1) * np.clip((1.55 - t) / 0.4, 0, 1)
            x += voice(n, t, base * rise * fall, [(330, 1.0), (850, 0.35), (2400, 0.05)]) * env * rng.uniform(0.5, 1)
        chans.append(lp(x, 3000))
    save(out, "ooh.wav", np.stack([room(c_, 0.45, times=(0.05, 0.09, 0.14, 0.2, 0.29)) for c_ in chans], 1),
         peak=0.5)

    # ---- the crowd cheering and clapping
    n = int(4.2 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        x = claps(n, 0.05, 4.0, 600, 1.0) * np.clip(t / 0.15, 0, 1) * np.clip((4.1 - t) / 1.8, 0, 1)
        y = np.zeros(n)
        for k in range(18):                                               # "yeah!" / "woo!"
            t0 = rng.uniform(0.0, 1.6)
            d = rng.uniform(0.5, 1.3)
            tq = np.clip(t - t0, 0, None)
            base = rng.choice([rng.uniform(180, 260), rng.uniform(300, 480)])
            f0 = base * (1 + 0.3 * np.sin(np.pi * np.clip(tq / d, 0, 1)))
            env = np.clip(tq / 0.06, 0, 1) * np.clip((d - tq) / 0.25, 0, 1) * (t > t0)
            fm = [(700, 1.0), (1150, 0.6), (2600, 0.12)] if k % 2 else [(320, 1.0), (800, 0.5), (2300, 0.08)]
            y += voice(n, t, f0, fm, vib=6.0) * env * rng.uniform(0.4, 1)
        x += lp(y, 3500) * 0.8 + murmur(n, 6, 300, 1100, (4, 7)) * 0.3 * np.clip((4.1 - t) / 2.0, 0, 1)
        chans.append(room(x, 0.5, times=(0.05, 0.09, 0.14, 0.2, 0.29)))
    save(out, "cheer.wav", np.stack(chans, 1), peak=0.6)

    # ---- a confetti popper
    n = int(1.8 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        x = lp(noise(n), 4000) * np.exp(-t * 90) * 1.0 + np.sin(2 * np.pi * (180 + 200 * np.exp(-t * 50)) * t) * \
            np.exp(-t * 30) * 0.6
        x += grains(n, 0.08, 1.7, 160, 3000, 12000, amp=0.35, dur=(0.001, 0.004)) * np.exp(-t * 1.2)   # flutter
        chans.append(x)
    save(out, "confetti.wav", np.stack(chans, 1), peak=0.55)

    # ---- the broken lamp trying to come on
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    on = np.zeros(n)
    for a_, b_ in ((0.05, 0.12), (0.2, 0.24), (0.33, 0.52), (0.6, 0.64), (0.78, 0.83)):
        on += ((t >= a_) & (t < b_)).astype(float)
    on = lp(on, 300)
    buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.4 + np.sin(2 * np.pi * 240 * t) * 0.3
    x = bp(buzz, 120, 4000) * on
    for t0 in (0.05, 0.33, 0.78):
        x += modes(n, [4200, 6900], [0.004, 0.003], [0.3, 0.15], t0=t0)       # the starter ticking
    x += grains(n, 0.83, 0.9, 2500, 2000, 12000, amp=0.5, dur=(0.0003, 0.0015))   # ...a spark, and out
    save(out, "flicker.wav", stereo(room(x, 0.2), 5), peak=0.45)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
