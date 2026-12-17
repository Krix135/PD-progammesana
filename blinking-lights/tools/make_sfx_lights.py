"""Procedural sound effects for "The Blinking Lights" (no samples, no AI).

  switch.wav     a desk lamp's push switch: the click in, the click out (0.25 s)
  key_dn.wav     a brass telegraph key pressed: the clack on the contact (0.15 s)
  key_up.wav     the key let go: a lighter tick back on the stop (0.12 s)
  static.wav     an old radio between stations: hiss, crackle, a slow
                 whistle drifting (6 s loop)
  beep.wav       a bedside clock reaching 10:00: two soft digital beeps (0.6 s)
  scribble.wav   a ballpoint writing quick dots and dashes on a notepad (1.2 s)
  knock.wav      one knuckle rap on a wooden apartment door, heard from
                 inside (0.4 s)
  door.wav       the door opening: the latch, the hinge, the hallway air (1.3 s)
  off.wav        a string of lights going dark: a falling electric hum and a
                 click (1.0 s)
  on.wav         every bulb at once: a crackle of contacts, a rising hum, the
                 bloom (1.4 s)
  room.wav       her apartment at night: the radiator ticking and hissing, a
                 fridge hum in the next room (10 s loop)
  shack.wav      grandpa's radio shack: a small warm room, a clock ticking
                 (10 s loop)

usage: python3 tools/make_sfx_lights.py OUT_DIR
"""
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
from make_sfx_wrong import stick_slip, tone  # noqa: E402

rng = np.random.default_rng(1223)


def click(n, t0, k=1.0, amp=1.0, body=0.5):
    """a small plastic/metal click: a sharp transient and a couple of ringing modes"""
    x = flap(n, t0, amp=amp, lo=2000, hi=9000, decay=0.0025)
    x += modes(n, [1900 * k, 3300 * k, 5200 * k], [0.008, 0.005, 0.003], [0.5, 0.3, 0.2], t0=t0) * amp
    x += modes(n, [420 * k, 900 * k], [0.012, 0.008], [0.4, 0.2], t0=t0) * amp * body
    return x


def hum(t, f, a):
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.35 * np.sin(4 * np.pi * np.cumsum(f) / SR)
            + 0.15 * np.sin(6 * np.pi * np.cumsum(f) / SR)) * a


def main(out):
    os.makedirs(out, exist_ok=True)

    # the lamp switch: click in, click out
    n = int(0.25 * SR)
    x = click(n, 0.005, 1.0, 1.0, 0.7) + click(n, 0.075, 1.12, 0.55, 0.4)
    save(out, "switch.wav", stereo(room(x, 0.05), 4), peak=0.6)

    # the telegraph key: a brass clack down, a tick up
    n = int(0.15 * SR)
    x = flap(n, 0.003, amp=1.0, lo=1200, hi=8000, decay=0.003)
    x += modes(n, [2400, 3900, 6100], [0.03, 0.02, 0.012], [0.45, 0.3, 0.18], t0=0.003)        # brass ring
    x += modes(n, [180, 420], [0.02, 0.012], [0.6, 0.3], t0=0.003)                             # the wooden base
    save(out, "key_dn.wav", stereo(room(x, 0.08), 3), peak=0.6)
    n = int(0.12 * SR)
    x = flap(n, 0.002, amp=0.6, lo=2500, hi=9000, decay=0.002)
    x += modes(n, [2900, 4600], [0.015, 0.008], [0.3, 0.15], t0=0.002)
    save(out, "key_up.wav", stereo(room(x, 0.08), 3), peak=0.4)

    # radio static: hiss, crackle, a drifting whistle
    n = int(6.3 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        hiss = bp(noise(n), 400, 5000) * (0.6 + 0.4 * np.clip(lp(noise(n), 3) * 8, -1, 1))
        crack = grains(n, 0.0, 6.3, 35, lo=800, hi=6000, amp=0.9)
        whistle = np.sin(2 * np.pi * np.cumsum(1300 + 500 * np.sin(2 * np.pi * 0.16 * t + c)) / SR) * 0.03
        chans.append(loopify(hiss * 0.25 + crack + whistle, 0.3))
    save(out, "static.wav", np.stack(chans, 1), peak=0.35)

    # the clock reaching 10:00: two soft beeps
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for a in (0.0, 0.2):
        g = np.clip((t - a) / 0.004, 0, 1) * np.clip((a + 0.1 - t) / 0.006, 0, 1)
        x += (np.sign(np.sin(2 * np.pi * 2093 * t)) * 0.25 + np.sin(2 * np.pi * 2093 * t)) * g
    save(out, "beep.wav", stereo(room(lp(x, 6000), 0.08), 5), peak=0.4)

    # a ballpoint writing dots and dashes
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    a = 0.03
    for i in range(9):
        d = 0.05 if rng.uniform() < 0.5 else 0.14
        e = np.sin(np.pi * np.clip((t - a) / d, 0, 1)) ** 0.7
        x += bp(noise(n), 2200, 7000) * e * 0.35
        x += stick_slip(n, lambda tt: 300.0, 2400, 1500, 5000,
                        lambda tt, a=a, d=d: 0.25 * float(np.sin(np.pi * min(1, max(0, (tt - a) / d))))) * 0.15
        x += modes(n, [900, 2100], [0.01, 0.006], [0.15, 0.08], t0=a)                             # the tip lands
        a += d + rng.uniform(0.04, 0.09)
    save(out, "scribble.wav", stereo(x, 3), peak=0.4)

    # one knock on a wooden door
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    x = modes(n, [95, 160, 240, 410, 690], [0.09, 0.06, 0.04, 0.025, 0.015], [1.0, 0.8, 0.5, 0.3, 0.2], t0=0.004)
    x += lp(noise(n), 1800) * env_ad(t - 0.004, 0.0008, 0.012) * (t > 0.004) * 0.9           # the knuckle
    x += bp(noise(n), 2000, 5000) * env_ad(t - 0.004, 0.0005, 0.004) * (t > 0.004) * 0.3
    save(out, "knock.wav", stereo(room(x, 0.12), 6), peak=0.8)

    # the door: the latch, the hinge, the hallway air
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    latch = click(n, 0.02, 0.7, 1.0, 1.0) + click(n, 0.09, 0.62, 0.7, 1.0)
    latch += modes(n, [140, 330], [0.05, 0.03], [0.5, 0.25], t0=0.02)
    creak = stick_slip(n, lambda tt: 70 + 90 * min(1.0, max(0.0, (tt - 0.25) / 0.7)), 700, 400, 2600,
                       lambda tt: 0.5 * float(np.sin(np.pi * min(1, max(0, (tt - 0.25) / 0.8))))) * 0.35
    air = lp(noise(n), 900) * np.sin(np.pi * np.clip((t - 0.2) / 1.05, 0, 1)) * 0.25
    save(out, "door.wav", stereo(room(latch + creak + air, 0.15), 10), peak=0.6)

    # the lights going dark: a falling hum, a click
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    f = 120 * (1 - 0.55 * np.clip(t / 0.5, 0, 1))
    a = np.exp(-t / 0.22) * np.clip(t / 0.01, 0, 1)
    x = hum(t, f, a) * 0.5 + hp(noise(n), 3000) * a * 0.05
    x += click(n, 0.0, 0.8, 0.8, 0.6)
    x += lp(noise(n), 400) * env_ad(t, 0.002, 0.05) * 0.4                                     # the thump of it
    save(out, "off.wav", stereo(room(x, 0.2), 25), peak=0.6)

    # every bulb at once: contacts crackling, a rising hum, the bloom
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    crack = grains(n, 0.0, 0.18, 300, lo=1500, hi=9000, amp=1.2)
    f = 60 + 60 * np.clip(t / 0.12, 0, 1)
    a = np.clip(t / 0.05, 0, 1) * np.exp(-np.clip(t - 0.15, 0, None) / 0.4)
    x = crack + hum(t, f, a) * 0.45
    x += lp(noise(n), 300) * env_ad(t - 0.12, 0.004, 0.1) * (t > 0.12) * 0.8                 # the "fwoom"
    shimmer = np.zeros(n)
    for i in range(14):
        t0 = 0.12 + rng.uniform(0, 0.6)
        shimmer += tone(n, rng.uniform(3000, 6500), t0, 0.08) * rng.uniform(0.05, 0.15)
    x += shimmer
    save(out, "on.wav", stereo(room(x, 0.25), 30), peak=0.7)

    # her room: the radiator ticking and hissing, a fridge humming in the kitchen
    n = int(10.6 * SR)
    t = np.arange(n) / SR
    chans = []
    for c in range(2):
        air = lp(noise(n), 350) * 0.25
        fridge = (np.sin(2 * np.pi * 60 * t) * 0.6 + np.sin(2 * np.pi * 120 * t) * 0.25) * 0.04
        hissing = hp(noise(n), 3000) * 0.012 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t + c))
        ticks = np.zeros(n)
        tt = rng.uniform(0.2, 1.0)
        while tt < 10.3:
            ticks += modes(n, [1600, 2700], [0.006, 0.004], [0.1, 0.05], t0=tt) * rng.uniform(0.4, 1.0)
            tt += rng.uniform(0.6, 2.4)
        chans.append(loopify(air + fridge + hissing + lp(ticks, 5000), 0.3))
    save(out, "room.wav", np.stack(chans, 1), peak=0.3)

    # grandpa's shack: a small warm room, a clock ticking
    chans = []
    for c in range(2):
        air = lp(noise(n), 500) * 0.25
        ticks = np.zeros(n)
        for k in range(int(10.3 / 0.5)):
            ticks += modes(n, [2500, 3700] if k % 2 else [2200, 3300], [0.01, 0.006], [0.08, 0.04], t0=0.05 + 0.5 * k)
        chans.append(loopify(air + ticks, 0.3))
    save(out, "shack.wav", np.stack(chans, 1), peak=0.3)
    print("sfx ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
