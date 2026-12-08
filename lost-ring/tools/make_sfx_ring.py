"""Procedural sound effects for "The Lost Ring" (no samples, no AI).

  surf.wav         waves breaking on a sandy beach and running up it (loops)
  surf_storm.wav   a storm sea: a roar with heavy breakers (loops)
  gulls.wav        a few herring gulls calling, near and far (6 s)
  beep.wav         the detector's short beep over a small find
  find.wav         a stronger, rising double beep (a bottle cap, a coin)
  sing.wav         the detector going wild: a tone climbing and warbling (3 s)
  hum.wav          the detector's quiet threshold hum (loops)
  step.wav         one step in soft sand
  scoop.wav        a scoop of sand dug out and thrown
  dig.wav          two hands digging fast in wet sand (2.4 s)
  clink.wav        coins dropped onto a palm
  keys.wav         a bunch of car keys jingling
  tink.wav         a tiny metallic tick (a bottle cap)
  glint.wav        a high bell-like shimmer (the ring catching the light)
  chain.wav        a fine chain running through fingers
  mug.wav          an enamel mug set down on stone
  pour.wav         coffee poured from a thermos (1.6 s)
  splash.wav       a hand splashing the sea (1986)
  plop.wav         something small dropping into water
  stamp.wav        a soft, low thud for the DAY counter

usage: python3 tools/make_sfx_ring.py OUT_DIR
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
from make_sfx_p2 import SR, bp, lp, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402

rng = np.random.default_rng(1986)


def grains(n, t0, t1, rate, lo=1500, hi=9000, amp=1.0, dur=(0.001, 0.004)):
    """a train of tiny clicks (sand, gravel, foam) between t0 and t1 (s)"""
    x = np.zeros(n)
    tt = t0
    while tt < t1:
        a = int(tt * SR)
        L = max(2, int(SR * rng.uniform(*dur)))
        if a + L < n:
            x[a:a + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.3, 1.0)
        tt += rng.exponential(1 / rate)
    return bp(x, lo, hi) * amp


def wave_bed(n, period, crash_lo, crash_hi, seed_shift=0, heavy=False):
    """one channel of surf: each wave swells, breaks (a burst of broadband
    noise) and runs up the sand as a fizzing wash that dies away"""
    t = np.arange(n) / SR
    x = lp(rng.normal(0, 1, n), 250) * 0.5          # the sea's constant low rumble
    tt = 0.3 + seed_shift
    while tt < n / SR:
        a = rng.uniform(0.7, 1.0)
        u = t - tt
        swell = np.exp(-((u + 0.8) / 0.7) ** 2) * 0.6
        up_ = np.maximum(u, 0)
        crash = np.where(u >= 0, np.exp(-up_ * (3.5 if not heavy else 2.0)) * (1 - np.exp(-up_ * 60)), 0)
        wash = np.where(u >= 0.3, np.exp(-(u - 0.3) * 0.9) * np.clip((u - 0.3) * 3, 0, 1), 0)
        noise = rng.normal(0, 1, n)
        x += bp(noise, 200, 1200) * swell * a
        x += bp(noise, crash_lo, crash_hi) * crash * a * (1.6 if heavy else 1.0)
        x += grains(n, tt + 0.3, min(n / SR, tt + period), 900, 2500, 9000, amp=0.9) * wash * a
        tt += period * rng.uniform(0.85, 1.15)
    return x


def gull_call(dur=0.5, f0=1500.0):
    """one 'kee-ow': a harsh, gliding cry"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    f = f0 * (1.0 + 0.25 * np.sin(np.pi * np.clip(u * 1.4, 0, 1))) * (1 - 0.35 * u ** 2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 7))
    x *= 1 + 0.4 * np.sin(2 * np.pi * 38 * t)
    return bp(x * env_ad(t, 0.03, dur * 0.6), 700, 6000)


def tone(f, n, decay, partials=((1, 1.0),)):
    t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * decay * k ** 0.5) for k, a in partials)


def main(out):
    os.makedirs(out, exist_ok=True)

    # the sea, 12 s loops
    n = int(12.0 * SR)
    L = wave_bed(n, 5.5, 400, 5000)
    R = wave_bed(n, 5.5, 400, 5000, seed_shift=1.6)
    save(out, "surf.wav", np.stack([loopify(L, 0.08), loopify(R, 0.08)], 1), peak=0.5)
    L = wave_bed(n, 3.0, 150, 3500, heavy=True) + lp(rng.normal(0, 1, n), 120) * 1.5
    R = wave_bed(n, 3.0, 150, 3500, seed_shift=1.1, heavy=True) + lp(rng.normal(0, 1, n), 120) * 1.5
    save(out, "surf_storm.wav", np.stack([loopify(L, 0.08), loopify(R, 0.08)], 1), peak=0.6)

    # gulls: a few calls, some near, some far
    n = int(6.0 * SR)
    st = np.zeros((n, 2))
    for t0, f0, d, a, pan in ((0.3, 1500, 0.5, 1.0, 0.3), (0.95, 1450, 0.35, 0.7, 0.3), (1.35, 1480, 0.3, 0.5, 0.3),
                              (2.8, 1750, 0.45, 0.35, -0.6), (3.3, 1700, 0.3, 0.25, -0.6), (4.6, 1300, 0.6, 0.5, 0.0)):
        g = gull_call(d, f0) * a
        if a < 0.5:
            g = lp(g, 3000)
        i = int(t0 * SR)
        st[i:i + len(g), 0] += g * (1 - pan) * 0.7
        st[i:i + len(g), 1] += g * (1 + pan) * 0.7
    save(out, "gulls.wav", st, peak=0.45)

    # detector beeps
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1150 * t) * np.clip(t / 0.005, 0, 1) * np.clip((0.12 - t) / 0.01, 0, 1)
    save(out, "beep.wav", stereo(x, 2), peak=0.4)
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for t0, f in ((0.0, 1100), (0.2, 1500)):
        u = t - t0
        m = (u >= 0) & (u < 0.16)
        x[m] += np.sin(2 * np.pi * f * u[m]) * np.clip(u[m] / 0.005, 0, 1) * np.clip((0.16 - u[m]) / 0.01, 0, 1)
    save(out, "find.wav", stereo(x, 2), peak=0.45)
    # the detector singing: it climbs and warbles, faster and higher
    n = int(3.0 * SR)
    t = np.arange(n) / SR
    f = 700 + 1300 * np.clip(t / 1.2, 0, 1) ** 1.5 + 80 * np.sin(2 * np.pi * (6 + 10 * np.clip(t / 1.5, 0, 1)) * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * np.sign(np.sin(ph))
    x *= np.clip(t / 0.02, 0, 1) * np.clip((3.0 - t) / 0.4, 0, 1)
    save(out, "sing.wav", stereo(lp(x, 6000), 3), peak=0.45)
    n = int(4.0 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 220 * t) * 0.5 + np.sin(2 * np.pi * 440 * t) * 0.15
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 3 * t)
    save(out, "hum.wav", np.stack([loopify(x), loopify(x)], 1), peak=0.15)

    # sand: a step, a scoop, digging
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 150, 1200) * np.exp(-t * 30) * 0.6
    x += grains(n, 0.0, 0.18, 1500, 1500, 7000, amp=0.9) * np.exp(-t * 14)
    save(out, "step.wav", stereo(x, 6), peak=0.45)
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 120, 900) * np.exp(-np.abs(t - 0.08) * 30) * 0.9      # hands into the sand
    x += grains(n, 0.05, 0.25, 1200, 800, 5000, amp=0.7)
    x += grains(n, 0.35, 0.65, 800, 1500, 8000, amp=0.7) * np.exp(-np.abs(t - 0.45) * 6)   # it lands
    save(out, "scoop.wav", stereo(x, 10), peak=0.5)
    n = int(2.4 * SR)
    x = np.zeros(n)
    for k in range(7):
        t0 = 0.05 + k * 0.33 + rng.uniform(-0.03, 0.03)
        a = int(t0 * SR)
        s1 = bp(rng.normal(0, 1, int(0.3 * SR)), 100, 1500) * np.exp(-np.arange(int(0.3 * SR)) / SR * 18)
        x[a:a + len(s1)] += s1 * rng.uniform(0.6, 1.0)
    x += grains(n, 0.0, 2.4, 600, 1500, 7000, amp=0.5)
    save(out, "dig.wav", stereo(x, 12), peak=0.5)

    # metal: coins, keys, a bottle cap
    def clinks(n, times, f_lo, f_hi, decay):
        x = np.zeros(n)
        for t0 in times:
            a = int(t0 * SR)
            f = rng.uniform(f_lo, f_hi)
            m = n - a
            x[a:] += tone(f, m, decay, ((1, 1.0), (2.76, 0.5), (5.4, 0.25))) * rng.uniform(0.5, 1.0)
        return x
    n = int(1.0 * SR)
    x = clinks(n, [0.0, 0.07, 0.15, 0.19, 0.3], 2800, 4200, 9)
    save(out, "clink.wav", stereo(room(x, 0.1), 6), peak=0.45)
    x = clinks(n, sorted(rng.uniform(0.0, 0.5, 14)), 3000, 6500, 14)
    save(out, "keys.wav", stereo(room(x, 0.1), 10), peak=0.45)
    n = int(0.4 * SR)
    x = clinks(n, [0.0, 0.05], 5000, 6500, 40)
    save(out, "tink.wav", stereo(x, 4), peak=0.4)

    # the ring catching the light: a high, glassy shimmer
    n = int(2.0 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, (f, d) in enumerate(((2637, 0.0), (3136, 0.06), (3951, 0.12), (5274, 0.2))):
        u = t - d
        m = u >= 0
        x[m] += np.sin(2 * np.pi * f * u[m]) * np.exp(-u[m] * 3.0) * (0.8 - 0.12 * k)
    x *= 1 + 0.15 * np.sin(2 * np.pi * 7 * t)
    save(out, "glint.wav", stereo(room(x, 0.3), 30), peak=0.35)

    # a fine chain running through fingers
    n = int(1.4 * SR)
    x = clinks(n, sorted(rng.uniform(0.0, 1.0, 40)), 4500, 8000, 60)
    x *= np.exp(-np.arange(n) / SR * 1.5)
    save(out, "chain.wav", stereo(x, 8), peak=0.35)

    # an enamel mug set down on stone
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    x = tone(820, n, 25, ((1, 1.0), (2.3, 0.6), (3.9, 0.3))) * 0.5
    x += bp(rng.normal(0, 1, n), 200, 3000) * np.exp(-t * 90)
    save(out, "mug.wav", stereo(room(x, 0.15), 6), peak=0.5)

    # coffee poured from a thermos: a gurgling stream, the pitch rising as the mug fills
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 400, 3000) * 0.4
    f = 300 + 500 * t / 1.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    x += np.sin(ph) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t)) * 0.3
    x += grains(n, 0.0, 1.5, 120, 600, 3000, amp=0.8, dur=(0.004, 0.012))
    x *= env_ad(t, 0.08, 1.4) * np.clip((1.6 - t) / 0.15, 0, 1)
    save(out, "pour.wav", stereo(x, 8), peak=0.45)

    # a splash: a slap and a spray of droplets
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 200, 2500) * np.exp(-t * 25)
    x += grains(n, 0.02, 0.6, 700, 1200, 7000, amp=1.2, dur=(0.003, 0.01)) * np.exp(-t * 4)
    save(out, "splash.wav", stereo(x, 14), peak=0.5)
    # a small 'plop'
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 900 + 1200 * np.clip(t / 0.05, 0, 1)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) + bp(rng.normal(0, 1, n), 800, 4000) * np.exp(-t * 60) * 0.4
    save(out, "plop.wav", stereo(x, 4), peak=0.4)

    # the counter's thud
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 9)
    x += bp(rng.normal(0, 1, n), 100, 1500) * np.exp(-t * 60) * 0.5
    save(out, "stamp.wav", stereo(room(x, 0.2), 10), peak=0.8)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
