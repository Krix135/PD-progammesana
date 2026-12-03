"""Procedural sound design: hall impulse response, whoosh, sub boom, swish.

usage: python3 make_sfx.py OUT_DIR
"""
import os
import sys
import wave

import numpy as np

SR = 44100
OUT = sys.argv[1]
rng = np.random.default_rng(5)


def save(name, x):
    x = np.asarray(x, np.float32)
    if x.ndim == 1:
        x = x[:, None]
    x = x / (np.abs(x).max() + 1e-9) * 0.89
    pcm = (x * 32767).astype(np.int16)
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def onepole_lp(x, cutoff):
    """time-varying one-pole low-pass; cutoff is an array (Hz) or scalar."""
    c = np.broadcast_to(np.asarray(cutoff, np.float64), x.shape)
    a = np.exp(-2 * np.pi * c / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


# hall impulse response (stereo, RT60 ~ 2.8 s, darker tail)
n = int(3.2 * SR)
t = np.arange(n) / SR
env = np.exp(-6.9 * t / 2.8)
ir = []
for ch in range(2):
    noise = rng.normal(0, 1, n)
    lp = onepole_lp(noise, 9000 * np.exp(-t * 1.1) + 600)
    x = lp * env
    x[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    ir.append(x)
save("ir_hall.wav", np.stack(ir, 1))

# whoosh (whip pan): band-limited noise sweeping up then down, 0.6 s
n = int(0.6 * SR)
t = np.arange(n) / n
noise = rng.normal(0, 1, n)
cut = 300 + 5200 * np.sin(np.pi * t) ** 2
w = onepole_lp(noise, cut) - onepole_lp(noise, cut * 0.25)
w *= np.sin(np.pi * t) ** 1.6
save("whoosh.wav", w)

# sub boom (reveal): pitch-dropping sine + soft noise thump, 2.2 s
n = int(2.2 * SR)
t = np.arange(n) / SR
f = 58 * np.exp(-t * 0.6) + 34
ph = 2 * np.pi * np.cumsum(f) / SR
boom = np.sin(ph) * np.exp(-t * 2.2) * np.minimum(1, t / 0.008)
boom += 0.25 * onepole_lp(rng.normal(0, 1, n), 180) * np.exp(-t * 9)
save("boom.wav", boom)

# reverse swish (flashback "rewind"): rising filtered noise, 0.45 s
n = int(0.45 * SR)
t = np.arange(n) / n
noise = rng.normal(0, 1, n)
s = onepole_lp(noise, 400 + 7000 * t ** 2) - onepole_lp(noise, 150 + 900 * t ** 2)
s *= t ** 2.2 * (1 - np.clip((t - 0.93) / 0.07, 0, 1))
save("swish.wav", s)

# thunder (hook + reveal lightning): sharp crack, then a long rolling rumble, 4 s stereo
n = int(4.0 * SR)
t = np.arange(n) / SR
crack = rng.normal(0, 1, n) * np.exp(-t / 0.05) * (t < 0.4)
crack = onepole_lp(crack, 6000) - onepole_lp(crack, 700)
ch = []
for c in range(2):
    brown = np.cumsum(rng.normal(0, 1, n))
    brown -= onepole_lp(brown, 15)
    rumble = onepole_lp(brown, 220)
    mod = onepole_lp(rng.normal(0, 1, n), 3.0)
    mod = 0.55 + 0.45 * mod / (np.abs(mod).max() + 1e-9)
    env = np.minimum(1, t / 0.08) * np.exp(-t / 1.3)
    r = rumble / (np.abs(rumble).max() + 1e-9) * env * mod
    ch.append(0.9 * r + 0.55 * crack / (np.abs(crack).max() + 1e-9))
save("thunder.wav", np.stack(ch, 1))
print("ok")
