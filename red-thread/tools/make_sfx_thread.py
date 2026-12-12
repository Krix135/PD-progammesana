"""Procedural sound effects for "The Red Thread" (no samples, no AI).

  zing.wav      the thread pulled taut: a plucked silk string with a glassy
                shimmer on top (1.8 s)
  zing_lo.wav   the same string an octave down, slower: the thread pulsing
                when the two ends meet (2.6 s)
  snip.wav      scissors closing on the thread - and the thread not breaking:
                the blades' scrape, the snap shut, a metallic ring (1.4 s)
  bowl.wav      a temple singing bowl for the old legend (5 s)
  pant.wav      running out of breath: quick in-out breaths slowing down
                (3.2 s)
  city.wav      a city morning: distant traffic, a car or two passing, a far
                horn (10 s loop)
  crossing.wav  a busy crossing: crowd murmur, many footsteps and the
                pedestrian signal ticking (10 s loop)
  pin.wav       a map pin dropping into place (0.4 s)

usage: python3 tools/make_sfx_thread.py OUT_DIR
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

rng = np.random.default_rng(3650)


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


def pluck(n, f0, decay, bright=0.5):
    """Karplus-Strong: a plucked string (a burst of noise in a tuned delay)"""
    L = int(round(SR / f0))
    buf = lp(noise(L), 2000 + 9000 * bright)
    y = np.zeros(n)
    g = np.exp(np.log(0.001) / (decay * f0))
    for i in range(n):
        v = buf[i % L]
        y[i] = v
        buf[i % L] = g * 0.5 * (v + buf[(i + 1) % L])
    return y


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
    for _ in range(k):
        f0 = rng.uniform(lo, hi)
        band = bp(noise(n), f0, f0 * 2.6)
        syl = 0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(*rate) * t + rng.uniform(0, 6))
        phrase = np.clip(lp(noise(n), 0.6) * 40, 0, 1) ** 1.5
        x += band * syl * phrase
    return lp(x, 2600)


def shimmer(n, t0, notes, gap=0.05, amp=0.25, decay=0.5):
    """a run of tiny glassy pings (sparkles off the thread)"""
    t = np.arange(n) / SR
    x = np.zeros(n)
    for i, f in enumerate(notes):
        tt = t - (t0 + i * gap)
        m = tt >= 0
        x[m] += amp * np.sin(2 * np.pi * f * tt[m]) * np.exp(-tt[m] / decay) * (0.6 + 0.4 * rng.random())
        x[m] += amp * 0.3 * np.sin(2 * np.pi * f * 2.76 * tt[m]) * np.exp(-tt[m] / (decay * 0.4))
    return x


def footsteps(n, rate, amp=1.0, lo=150, hi=2500):
    """many soft shoe steps on pavement: a heel thud and a scuff"""
    x = np.zeros(n)
    tt = rng.uniform(0, 0.1)
    while tt < n / SR:
        a = int(tt * SR)
        L = int(SR * rng.uniform(0.04, 0.08))
        if a + L < n:
            e = np.exp(-np.arange(L) / (L / 5))
            x[a:a + L] += bp(noise(L), lo, hi) * e * rng.uniform(0.2, 1.0)
        tt += rng.exponential(1 / rate)
    return x * amp


def car_pass(n, t0, dur, amp=1.0, lo=60, hi=1800):
    """one car going by: tyre roar that swells and fades, brighter as it nears"""
    t = np.arange(n) / SR
    u = (t - t0) / dur
    env = np.exp(-((u - 0.5) / 0.22) ** 2) * ((u > 0) & (u < 1))
    x = lp(noise(n), hi) * env
    x = hp(x, lo) + 0.6 * lp(noise(n), 300) * env
    eng = np.sin(2 * np.pi * np.cumsum(70 + 30 * np.clip(u, 0, 1)) / SR) * env * 0.25
    return (x + eng) * amp


def main(out):
    os.makedirs(out, exist_ok=True)

    # zing: the silk string - E6 pluck, a fifth above, a ring of sparkles
    n = int(1.8 * SR)
    t = np.arange(n) / SR
    s = pluck(n, 659.3, 1.2, 0.7) + 0.45 * pluck(n, 987.8, 0.8, 0.6)
    s += 0.6 * np.sin(2 * np.pi * 1318.5 * t) * env_ad(t, 0.004, 0.45)
    s += shimmer(n, 0.03, [2637, 3136, 3520, 3951, 4699], gap=0.045, amp=0.18, decay=0.35)
    s += 0.25 * hp(noise(n), 6000) * env_ad(t, 0.001, 0.02)
    s = room(s, 0.35)
    save(out, "zing.wav", stereo(s, 23))

    # zing_lo: the thread pulsing when the ends meet
    n = int(2.6 * SR)
    t = np.arange(n) / SR
    s = pluck(n, 329.6, 2.0, 0.5) + 0.5 * pluck(n, 493.9, 1.6, 0.5) + 0.35 * pluck(n, 659.3, 1.2, 0.6)
    s *= 1 + 0.25 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.4, 0, 1)
    s += shimmer(n, 0.08, [1976, 2349, 2637, 3136, 3951, 4699], gap=0.07, amp=0.12, decay=0.6)
    s = room(s, 0.45)
    save(out, "zing_lo.wav", stereo(s, 31))

    # snip: the blades slide (scrape), snap shut, ring - the thread holds
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    s = bp(noise(n), 3000, 9000) * np.clip((t - 0.0) / 0.16, 0, 1) * (t < 0.18) * 0.35
    s *= 1 + 0.6 * np.sin(2 * np.pi * 90 * t)
    snap = np.zeros(n)
    a = int(0.18 * SR)
    L = int(0.012 * SR)
    snap[a:a + L] = noise(L) * np.exp(-np.arange(L) / (L / 4))
    s += bp(snap, 1500, 12000) * 1.4
    s += modes(n, [2210, 3480, 5130, 7020], [0.35, 0.25, 0.15, 0.08], [0.5, 0.35, 0.25, 0.12], t0=0.18)
    # and the thread hums back: a soft low pluck after
    s += 0.5 * np.concatenate([np.zeros(int(0.22 * SR)), pluck(n - int(0.22 * SR), 440.0, 0.7, 0.4)])
    s = room(s, 0.3)
    save(out, "snip.wav", stereo(s, 17))

    # bowl: a temple singing bowl, beating partials
    n = int(5.0 * SR)
    t = np.arange(n) / SR
    s = modes(n, [262.0, 264.2, 706.0, 709.5, 1320.0, 2080.0],
              [2.8, 2.6, 1.6, 1.5, 0.8, 0.4], [1.0, 0.8, 0.5, 0.4, 0.25, 0.12])
    s += 0.15 * lp(noise(n), 900) * env_ad(t, 0.002, 0.02)
    s *= np.clip((5.0 - t) / 0.3, 0, 1)
    save(out, "bowl.wav", stereo(room(s, 0.4), 41))

    # pant: breaths - quick at first, slowing down
    n = int(3.2 * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    tt, k = 0.0, 0
    while tt < 3.0:
        per = 0.34 + 0.12 * tt
        ins = k % 2 == 0
        L = int(per * (0.42 if ins else 0.55) * SR)
        a = int(tt * SR)
        if a + L >= n:
            break
        u = np.arange(L) / L
        e = np.sin(np.pi * u) ** (1.4 if ins else 0.9)
        lo, hi = (900, 3600) if ins else (500, 2400)
        b = bp(noise(L), lo, hi) * e * (0.55 if ins else 1.0)
        if not ins:  # a tiny voice in the out-breath
            b += 0.12 * np.sin(2 * np.pi * np.cumsum(np.full(L, 240 - 30 * u)) / SR) * e
        s[a:a + L] += b * (1.0 - 0.15 * tt / 3.0)
        tt += per * (0.45 if ins else 0.55)
        k += 1
    s = lp(s, 4500)
    save(out, "pant.wav", stereo(room(s, 0.15), 9))

    # city: traffic rumble, a few cars, a far horn (10 s loop)
    n = int(10.5 * SR)
    t = np.arange(n) / SR
    s = lp(noise(n), 220) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * t)) * 2.0
    s += lp(hp(noise(n), 200), 900) * 0.25
    for t0, d, amp in [(0.6, 3.2, 0.6), (3.9, 2.6, 0.45), (6.6, 3.0, 0.55), (8.4, 2.0, 0.3)]:
        s += car_pass(n, t0, d, amp)
    hn = (t > 5.1) & (t < 5.45)
    s += 0.08 * hn * np.sign(np.sin(2 * np.pi * 415 * t)) * np.sin(np.pi * np.clip((t - 5.1) / 0.35, 0, 1))
    s = lp(s, 3500)
    s += grains(n, 0, 10.5, 2.0, 2500, 7000, 0.15, (0.002, 0.006))  # odd distant clinks
    L = loopify(s, 0.05)
    save(out, "city.wav", np.stack([L, np.roll(L, 3100)], 1))

    # crossing: crowd, many steps, the signal ticking (10 s loop)
    n = int(10.5 * SR)
    t = np.arange(n) / SR
    s = murmur(n, 9) * 0.9
    s += footsteps(n, 14.0, 1.1)
    tick = np.zeros(n)
    for k in range(int(10.5 / 0.5)):
        a = int((0.05 + k * 0.5) * SR)
        L = int(0.03 * SR)
        if a + L < n:
            tt = np.arange(L) / SR
            tick[a:a + L] += np.sin(2 * np.pi * 2350 * tt) * np.exp(-tt / 0.008)
    s += tick * 0.35
    s += lp(noise(n), 200) * 0.8
    L = loopify(s, 0.05)
    save(out, "crossing.wav", np.stack([L, np.roll(L, 2700)], 1))

    # pin: a soft drop and a click into place
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    f = 900 * np.exp(-t / 0.05) + 380
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(t, 0.002, 0.07)
    s += modes(n, [1900, 2870], [0.05, 0.03], [0.4, 0.2], t0=0.05)
    save(out, "pin.wav", stereo(s, 11))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "audio", "sfx"))
