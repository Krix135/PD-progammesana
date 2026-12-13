"""Procedural sound effects for "Grandpa's Library Book" (no samples, no AI).

  pencil.wav    a pencil writing in a margin: graphite on old paper, strokes
                and little lifts between letters and words (4 s)
  riffle.wav    pages riffled through under a thumb (1.2 s)
  page.wav      one page of an old book turned: the slide, the crackle, the
                flap as it lands (0.8 s)
  shelf.wav     a tight book eased off a shelf: cloth scraping on wood, a
                soft knock as it comes free (0.8 s)
  book.wav      a hardback set down on a wooden table (0.6 s)
  blow.wav      blowing the dust off the top of a book (1.1 s)
  datestamp.wav a library date stamp: the ratchet, the thunk on the card, the
                spring coming back (0.6 s)
  slip.wav      the due card slid out of its paper pocket (0.45 s)
  fountain.wav  a park fountain: water falling into a basin (10 s loop)
  library.wav   a library by day: the big quiet room, the air, a far step, a
                page somewhere, a whisper (12 s loop)

usage: python3 tools/make_sfx_book.py OUT_DIR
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

rng = np.random.default_rng(1976)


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


def flap(n, t0, amp=1.0, lo=500, hi=6000, decay=0.025):
    """one sheet of paper slapping past"""
    t = np.arange(n) / SR - t0
    m = t >= 0
    x = np.zeros(n)
    x[m] = noise(m.sum()) * np.exp(-t[m] / decay) * np.clip(t[m] / 0.002, 0, 1)
    return bp(x, lo, hi) * amp


def pencil(n):
    """strokes of graphite: a toothy hiss whose pressure rises and falls"""
    t = np.arange(n) / SR
    press = np.zeros(n)
    tt = 0.05
    while tt < n / SR - 0.2:
        word = rng.integers(2, 6)                     # a word: a few strokes close together
        for _ in range(word):
            L = rng.uniform(0.07, 0.22)
            a, b = int(tt * SR), int(min(tt + L, n / SR) * SR)
            u = np.linspace(0, 1, b - a)
            press[a:b] = np.maximum(press[a:b], np.sin(np.pi * u) ** 0.6 * rng.uniform(0.55, 1.0))
            tt += L + rng.uniform(0.01, 0.05)
        tt += rng.uniform(0.12, 0.3)                  # the lift between words
    press = lp(press, 60)
    tooth = 0.6 + 0.4 * np.abs(lp(noise(n), 900)) / 0.2      # the paper's grain
    hiss = bp(noise(n), 2200, 9000) * 0.7 + bp(noise(n), 700, 2200) * 0.45
    x = hiss * press * np.clip(tooth, 0, 2.5)
    x += grains(n, 0, n / SR, 260, lo=2500, hi=10000, amp=0.5) * (press > 0.3)
    # a tiny tap where each word starts
    starts = np.flatnonzero((press[1:] > 0.15) & (press[:-1] <= 0.15))
    for s in starts:
        x += modes(n, [1700, 3100], [0.006, 0.004], [0.25, 0.12], t0=s / SR)
    return lp(x, 8500) * np.clip(t / 0.01, 0, 1)


def main(out):
    os.makedirs(out, exist_ok=True)

    # pencil: 4 s of writing
    n = int(4.0 * SR)
    save(out, "pencil.wav", stereo(pencil(n), 5), peak=0.5)

    # riffle: the flaps speed up, then slow, over a little air
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    k = 22
    for i in range(k):
        u = i / (k - 1)
        tt = 0.04 + 0.95 * (u - 0.35 * np.sin(np.pi * u) * u)
        x += flap(n, tt, amp=rng.uniform(0.5, 1.0) * (0.6 + 0.4 * np.sin(np.pi * u)),
                  lo=rng.uniform(400, 900), hi=rng.uniform(4500, 8000), decay=rng.uniform(0.015, 0.03))
    air = bp(noise(n), 300, 2500) * np.sin(np.pi * np.clip(t / 1.1, 0, 1)) * 0.12
    save(out, "riffle.wav", stereo(x + air, 9), peak=0.6)

    # one old page: a slide, a crackle, the flap as it lands
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    slide = bp(noise(n), 900, 7000) * np.exp(-((t - 0.22) / 0.12) ** 2) * 0.35
    crack = grains(n, 0.08, 0.42, 120, lo=2500, hi=11000, amp=0.8)
    land = flap(n, 0.43, amp=0.9, lo=180, hi=2500, decay=0.04) + flap(n, 0.435, amp=0.4, lo=1500, hi=7000)
    save(out, "page.wav", stereo(room(slide + crack + land, 0.12), 8), peak=0.6)

    # a tight book eased off the shelf: stick-slip scrape, then the knock as it comes free
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    stick = np.clip(lp(noise(n), 45) * 8 + 0.4, 0, 1.4)
    scrape = (bp(noise(n), 350, 2800) * 0.8 + bp(noise(n), 2800, 7000) * 0.25) * stick
    scrape *= np.clip(t / 0.05, 0, 1) * np.clip((0.5 - t) / 0.06, 0, 1)
    knock = modes(n, [140, 230, 410, 690], [0.05, 0.04, 0.025, 0.015], [0.7, 0.5, 0.3, 0.15], t0=0.5)
    knock += flap(n, 0.5, amp=0.25, lo=200, hi=2000, decay=0.02)
    save(out, "shelf.wav", stereo(room(scrape * 0.6 + knock, 0.15), 10), peak=0.6)

    # a hardback set down on a table
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    body = modes(n, [95, 160, 260, 420], [0.07, 0.05, 0.03, 0.02], [1.0, 0.6, 0.35, 0.2], t0=0.01)
    cover = flap(n, 0.008, amp=0.5, lo=400, hi=4500, decay=0.012)
    save(out, "book.wav", stereo(room(body + cover, 0.2), 10), peak=0.7)

    # blowing the dust off: a breath "fffhh" and a fine puff of dust
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    breath_env = np.clip(t / 0.06, 0, 1) * np.exp(-np.clip(t - 0.25, 0, None) / 0.22)
    breath = (bp(noise(n), 500, 1600) * 0.7 + bp(noise(n), 1600, 4200) * 0.5) * breath_env
    dust = grains(n, 0.08, 0.7, 500, lo=4000, hi=12000, amp=0.25) * np.exp(-t / 0.35)
    save(out, "blow.wav", stereo(breath + dust, 14), peak=0.55)

    # the date stamp: ratchet, thunk on the card, spring back
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    x = modes(n, [2400, 3900], [0.008, 0.005], [0.35, 0.2], t0=0.0)          # the band clicking over
    x += modes(n, [2100, 3500], [0.008, 0.005], [0.3, 0.18], t0=0.028)
    x += modes(n, [85, 150, 240, 380], [0.08, 0.05, 0.03, 0.02], [1.0, 0.7, 0.4, 0.2], t0=0.07)   # thunk
    x += flap(n, 0.07, amp=0.55, lo=300, hi=3500, decay=0.015)                # rubber on card
    x += modes(n, [1800, 2900, 4300], [0.02, 0.012, 0.008], [0.2, 0.12, 0.06], t0=0.27)   # the spring back
    save(out, "datestamp.wav", stereo(room(x, 0.2), 10), peak=0.8)

    # the card slid out of its pocket
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    x = bp(noise(n), 1500, 8000) * np.sin(np.pi * np.clip(t / 0.4, 0, 1)) ** 1.5
    x += grains(n, 0.05, 0.38, 80, lo=3000, hi=10000, amp=0.4)
    save(out, "slip.wav", stereo(x, 7), peak=0.45)

    # a park fountain: falling water, the basin's churn, droplets
    n = int(10.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        fall = bp(noise(n), 500, 7000) * (0.75 + 0.25 * lp(noise(n), 3) * 6)
        churn = lp(noise(n), 400) * 1.2 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.37 * t + c))
        drops = np.zeros(n)
        for _ in range(int(10.6 * 90)):
            t0 = rng.uniform(0, 10.6)
            a = int(t0 * SR)
            L = int(SR * 0.03)
            if a + L >= n:
                continue
            tt = np.arange(L) / SR
            f = rng.uniform(700, 2600)
            drops[a:a + L] += np.sin(2 * np.pi * (f * tt + f * 6 * tt * tt)) * np.exp(-tt / 0.008) * \
                rng.uniform(0.1, 0.5)
        chans.append(loopify(fall * 0.35 + churn * 0.4 + drops * 0.5, 0.3))
    save(out, "fountain.wav", np.stack(chans, 1), peak=0.4)

    # a library by day
    n = int(12.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        air = lp(noise(n), 300) * 0.6 + bp(noise(n), 300, 1500) * 0.08
        hum = (np.sin(2 * np.pi * 60 * t) * 0.03 + np.sin(2 * np.pi * 120 * t + c) * 0.015)
        far = np.zeros(n)
        for t0 in (1.2 + c * 0.3, 1.8 + c * 0.3, 2.4 + c * 0.3, 3.0 + c * 0.3):       # a few far steps
            far += lp(flap(n, t0, amp=0.25, lo=120, hi=900, decay=0.03), 900)
        far += lp(flap(n, 6.3 + c * 0.1, amp=0.3, lo=500, hi=4000, decay=0.05), 3000)   # a page somewhere
        far += lp(grains(n, 6.1 + c * 0.1, 6.5, 60, lo=2500, hi=8000, amp=0.15), 4000)
        whisper = bp(noise(n), 1500, 5000) * np.clip(np.sin(2 * np.pi * 3.8 * t) * 0.5 + 0.5, 0, 1) * \
            np.exp(-((t - 9.2 - c * 0.05) / 0.6) ** 2) * 0.05
        x = air + hum + room(far, 0.5, times=(0.05, 0.09, 0.14, 0.2, 0.28)) + whisper
        chans.append(loopify(x, 0.3))
    save(out, "library.wav", np.stack(chans, 1), peak=0.35)
    print("sfx ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
