"""Procedural sound effects for "The Snow Heart" (no samples, no AI).

  night.wav      a still winter night: a faint, soft wind and the hush of
                 snow falling (loops)
  crunch.wav     one footstep in fresh snow (a compressing squeak-crunch)
  squeak.wav     a fingertip drawing through frost on glass: a rubbing squeak
                 that follows the stroke (2.4 s)
  squeak_s.wav   a short squeak (a dab of the finger)
  alarm.wav      a bedside digital alarm: four quick beeps, twice (1.6 s)
  click.wav      the alarm's button pressed
  tick.wav       a kitchen wall clock: tick... tock (2 s, loops)
  hum.wav        the kitchen at night: a fridge hum (loops)
  gurgle.wav     a filter coffee machine finishing: gurgles and a hiss (2 s)
  mug.wav        a mug set down on a wooden table
  lid.wav        a gift box's lid lifted off, the tissue rustling
  chime.wav      the porch camera pairing: a friendly two-note chime
  cam_hum.wav    playback of the porch camera footage: an electrical hum
                 with hiss (loops)
  zoom.wav       a short digital 'whirr' as the footage zooms in
  stamp.wav      a soft, low thud for the counter and the year cards

usage: python3 tools/make_sfx_snow.py OUT_DIR
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
from make_sfx_p2 import SR, bp, lp, save  # noqa: E402
from make_sfx_p3 import env_ad, stereo  # noqa: E402
from make_sfx_p4 import loopify, room  # noqa: E402

rng = np.random.default_rng(1996)


def grains(n, t0, t1, rate, lo=1500, hi=9000, amp=1.0, dur=(0.001, 0.004)):
    """a train of tiny clicks between t0 and t1 (s)"""
    x = np.zeros(n)
    tt = t0
    while tt < t1:
        a = int(tt * SR)
        L = max(2, int(SR * rng.uniform(*dur)))
        if a + L < n:
            x[a:a + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.3, 1.0)
        tt += rng.exponential(1 / rate)
    return bp(x, lo, hi) * amp


def tone(f, n, decay, partials=((1, 1.0),)):
    t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * decay * k ** 0.5) for k, a in partials)


def squeak(dur, seed_f=900.0, wobble=1.0):
    """stick-slip friction of skin on cold glass: a buzzy tone whose pitch
    wanders with the pressure, broken into little bursts"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    press = 0.6 + 0.4 * np.sin(2 * np.pi * 0.9 * t + 0.4) * wobble + 0.15 * lp(rng.normal(0, 1, n), 6) * 20
    f = seed_f * (0.75 + 0.5 * np.clip(press, 0.2, 1.4))
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1                    # stick-slip is a sawtooth-ish wave
    x = saw * 0.6 + np.sin(2 * ph) * 0.25 + np.sin(3 * ph) * 0.12
    gate = (lp(rng.normal(0, 1, n), 14) > -0.02).astype(float)  # it catches and slips
    gate = lp(gate, 60)
    x = bp(x * (0.4 + 0.6 * gate), 600, 7000)
    x += bp(rng.normal(0, 1, n), 2000, 9000) * 0.12              # the frost crumbling
    x *= np.clip(t / 0.03, 0, 1) * np.clip((dur - t) / 0.08, 0, 1)
    return x


def main(out):
    os.makedirs(out, exist_ok=True)

    # the night: soft wind gusts and the hush of snowfall, 12 s loop
    n = int(12.0 * SR)
    t = np.arange(n) / SR
    chans = []
    for sd in (0, 1):
        g = 0.55 + 0.45 * np.sin(2 * np.pi * t / 6.0 + sd * 1.3) * np.sin(2 * np.pi * t / 4.0 + 0.7)
        w = bp(rng.normal(0, 1, n), 180, 900) * g * 0.8
        w += bp(rng.normal(0, 1, n), 2500, 8000) * 0.08            # the hush of snow
        w += lp(rng.normal(0, 1, n), 90) * 1.2
        chans.append(loopify(w, 0.1))
    save(out, "night.wav", np.stack(chans, 1), peak=0.4)

    # a footstep in snow: the heel's soft thump, then the squeaky crunch of compacting flakes
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 80, 600) * np.exp(-t * 35) * 0.8
    x += grains(n, 0.02, 0.24, 2600, 900, 6000, amp=1.1) * np.exp(-np.abs(t - 0.1) * 16)
    x += np.sin(2 * np.pi * (1300 + 500 * t) * t) * np.exp(-((t - 0.12) / 0.05) ** 2) * 0.06
    save(out, "crunch.wav", stereo(x, 6), peak=0.5)

    # the finger drawing the heart: one long rub, and a dab
    x = squeak(2.4, 880)
    save(out, "squeak.wav", stereo(room(x, 0.12), 8), peak=0.45)
    x = squeak(0.35, 1000, 0.3)
    save(out, "squeak_s.wav", stereo(x, 8), peak=0.4)

    # the alarm: beep-beep-beep-beep ... beep-beep-beep-beep
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for grp in (0.0, 0.8):
        for k in range(4):
            u = t - grp - k * 0.12
            m = (u >= 0) & (u < 0.07)
            x[m] += np.sign(np.sin(2 * np.pi * 2900 * u[m])) * 0.5 + np.sin(2 * np.pi * 2900 * u[m]) * 0.5
    save(out, "alarm.wav", stereo(lp(x, 7000), 3), peak=0.4)
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 1500, 6000) * np.exp(-t * 300) + tone(2400, n, 120) * 0.3
    save(out, "click.wav", stereo(x, 2), peak=0.4)

    # the kitchen clock: tick (bright) ... tock (duller), one a second
    n = int(2.0 * SR)
    x = np.zeros(n)
    for k, (f, d) in enumerate(((3200, 260), (2300, 300))):
        a = int(k * SR)
        m = int(0.05 * SR)
        x[a:a + m] += (tone(f, m, d, ((1, 1.0), (2.3, 0.4))) + bp(rng.normal(0, 1, m), 2000, 8000)
                       * np.exp(-np.arange(m) / SR * 500) * 0.6)
    save(out, "tick.wav", stereo(room(x, 0.15), 4), peak=0.35)
    # the fridge hum
    n = int(6.0 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 50 * t) * 0.5 + np.sin(2 * np.pi * 100 * t) * 0.25 + np.sin(2 * np.pi * 150 * t) * 0.1
    x += lp(rng.normal(0, 1, n), 400) * 0.6
    save(out, "hum.wav", np.stack([loopify(x), loopify(np.roll(x, 300))], 1), peak=0.2)

    # the coffee machine finishing: gurgles, then a steamy hiss
    n = int(2.0 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    tt = 0.05
    while tt < 1.5:
        a = int(tt * SR)
        L = int(rng.uniform(0.03, 0.09) * SR)
        u = np.arange(L) / SR
        f = rng.uniform(180, 420) * (1 + 3 * u)
        x[a:a + L] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 30) * rng.uniform(0.4, 1.0)
        tt += rng.exponential(0.09)
    x += bp(rng.normal(0, 1, n), 3000, 9000) * env_ad(t, 0.4, 1.8) * 0.25
    save(out, "gurgle.wav", stereo(room(x, 0.2), 10), peak=0.4)

    # a mug set down on a wooden table
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = tone(310, n, 40, ((1, 1.0), (2.1, 0.5), (3.3, 0.2))) * 0.6 + tone(1250, n, 60) * 0.25
    x += bp(rng.normal(0, 1, n), 200, 2500) * np.exp(-t * 120)
    save(out, "mug.wav", stereo(room(x, 0.15), 6), peak=0.5)

    # the gift: a cardboard lid sliding up, a pop of air, tissue paper
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = bp(rng.normal(0, 1, n), 300, 2500) * env_ad(t, 0.15, 0.25) * 0.5
    x += lp(rng.normal(0, 1, n), 200) * np.exp(-((t - 0.32) / 0.03) ** 2) * 2.0
    x += grains(n, 0.35, 1.1, 260, 1500, 8000, amp=1.0, dur=(0.004, 0.02)) * np.exp(-(t - 0.35).clip(0) * 2.5)
    save(out, "lid.wav", stereo(x, 12), peak=0.45)

    # the porch camera pairing: a friendly two-note chime
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for t0, f in ((0.0, 1319), (0.16, 1760)):
        u = t - t0
        m = u >= 0
        x[m] += np.sin(2 * np.pi * f * u[m]) * np.exp(-u[m] * 5) + 0.3 * np.sin(4 * np.pi * f * u[m]) * np.exp(-u[m] * 9)
    save(out, "chime.wav", stereo(room(x, 0.2), 20), peak=0.4)

    # the footage: an electrical hum with hiss, 4 s loop
    n = int(4.0 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 60 * t) * 0.3 + np.sign(np.sin(2 * np.pi * 120 * t)) * 0.04
    x += bp(rng.normal(0, 1, n), 1500, 10000) * 0.5
    x += grains(n, 0.0, 4.0, 18, 2000, 9000, amp=2.0)              # crackle
    save(out, "cam_hum.wav", np.stack([loopify(x), loopify(np.roll(x, 500))], 1), peak=0.25)
    # the digital zoom
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    f = 500 + 1400 * t / 0.6
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + bp(rng.normal(0, 1, n), 2000, 6000) * 0.3
    x *= env_ad(t, 0.05, 0.5)
    save(out, "zoom.wav", stereo(lp(x, 5000), 4), peak=0.3)

    # the counter's thud
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 9)
    x += bp(rng.normal(0, 1, n), 100, 1500) * np.exp(-t * 60) * 0.5
    save(out, "stamp.wav", stereo(room(x, 0.2), 10), peak=0.8)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
