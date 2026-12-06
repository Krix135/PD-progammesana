"""Audio mix for "The First Date" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Lily (narrating) as recorded; Henry's and
           Ellie's lines aged: a little lower, a slow tremor, a softer top
           (deeper on Henry's "Then... may I wait with you?" and "I'm here
           now, love", where he's crying)
  outside  the lake lapping and birds in the park (none on the grey day, a
           cold wind instead); a quiet room tone indoors; crickets at night;
           everything quieter on close-ups
  music    audio/score.wav, ducked under the voice
  sfx      whooshes between the hook's first dates and a thud for each DATE,
           the watch ticking to 10:00, the tie, the florist's paper, gravel
           steps down the path, her hand patting the bench, the rose taken,
           the fridge photo coming down, the pen, the notebook's pages, the
           red DATE #1,201, the bench as he sits beside her
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP (so the silences stay silent, and the
AAC encode stays under -1 dBTP).

usage: python3 tools/mix_date.py toon_edit.py audio/mix.wav
"""
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UG = os.path.join(HERE, "..", "..", "umbrella-girl")
PPL = os.path.join(HERE, "..", "..", "paper-planes")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB"


def aged(rate, trem, top, hp):
    # ffmpeg's vibrato reads its delay line before filling it, so its first milliseconds can be
    # garbage (it changed with nothing but the input path). Run it over 0.3 s of padded silence and
    # cut that off before the filters that follow.
    return (f"equalizer=f=2800:t=q:w=1:g=-2,asetrate=44100*{rate},aresample=44100,atempo={1 / rate:.5f},"
            f"adelay=300:all=1,vibrato=f=5.2:d={trem},atrim=start=0.3,asetpts=PTS-STARTPTS,"
            f"highpass=f={hp},lowpass=f={top}")


HENRY = aged(0.95, 0.08, 6000, 95)
HENRY_CRY = aged(0.95, 0.16, 5600, 95)
ELLIE = aged(0.97, 0.06, 7000, 120)


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A5 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 5))
    PSFX = os.path.join(PPL, "audio", "sfx")
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX: decode(os.path.join(d, name))  # noqa: E731

    # ---- voice: Henry's and Ellie's lines aged
    vox = np.zeros((n, 2), np.float32)
    src = os.path.join(A, "voiceover.wav")
    v = decode(src, VOICE)
    vox[: min(n, len(v))] = v[:n]
    lines = [
        (HENRY, ("Excuse me", 0), ("seat taken", 0)),
        (ELLIE, ("It is now", 0), ("It is now", 0)),
        (HENRY, ("Would you", 0), ("date with me", 0)),
        (ELLIE, ("I don't usually", 0), ("but yes", 0)),
        (HENRY, ("Date one", 0), ("held my hand", 0)),
        (HENRY, ("Excuse me", 1), ("seat taken", 1)),
        (ELLIE, ("I'm sorry", 0), ("for someone", 0)),
        (HENRY, ("Who", 0), ("Who", 0)),
        (ELLIE, ("My husband", 0), ("he'll come", 0)),
        (HENRY_CRY, ("Then may", 0), ("wait with you", 0)),
        (ELLIE, ("You're late", 0), ("late Henry", 0)),
        (HENRY_CRY, ("I'm here now", 0), ("now love", 0)),
    ]
    for filt, (p0, k0), (p1, k1) in lines:
        o0, o1 = at(p0, k0) - 0.1, end(p1, k1) + 0.3
        a, b = int(o0 * SR), int(o1 * SR)
        for _try in range(3):       # ffmpeg's biquads now and then blow up on a cut; decode again if so
            seg = decode(src, f"atrim={o0}:{o1},asetpts=PTS-STARTPTS,{VOICE},{filt}")
            if np.abs(seg).max() < 1.5:
                break
            print(f"  re-decoding {p0!r}: peak {np.abs(seg).max():.1f}")
        f = int(0.02 * SR)
        seg[:f] *= np.linspace(0, 1, f)[:, None]
        seg[-f:] *= np.linspace(1, 0, f)[:, None]
        vox[a:b] = 0
        place(vox, seg[: b - a], o0)
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))

    # ---- what each shot shows, sampled every 20 ms
    ts = np.arange(0, dur, 0.02)
    keys = ("lake", "birds", "wind", "close", "room", "night")
    pts = {k: [] for k in keys}
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        st = sh.fn(t - sh.t0, t)
        rend = st.get("render").__name__ if st.get("render") else ""
        tod = st.get("tod", "morning")
        tod0 = tod if isinstance(tod, (str, dict)) else (tod[0] if tod[2] < 0.5 else tod[1])
        outdoor = rend in ("render_park", "render_lake")
        close = rend == "render_close"
        bird = 1.0 if (outdoor or (close and tod0 in ("summer", "spring", "golden"))) and tod0 not in (
            "grey", "night", "dusk", "winter") else 0.0
        if isinstance(tod, tuple) and tod[0] == "grey":
            bird = clampf(tod[2] * 1.5 - 0.5)
        pts["lake"].append((t, 1.0 if outdoor else (0.4 if close and tod0 in ("grey", "golden", "spring", "summer")
                                                     else 0.0)))
        pts["birds"].append((t, bird * (0.5 if close else 1.0)))
        pts["wind"].append((t, st.get("wind", 0.0) + (0.5 if st.get("season") == "winter" else 0.0)))
        pts["close"].append((t, 1.0 if close else 0.0))
        pts["room"].append((t, 1.0 if rend == "render_room" or (close and tod0 == "dusk") else 0.0))
        pts["night"].append((t, 1.0 if st.get("room") == "sill" else 0.0))
    sm = lambda p, w=5: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}
    near = 1 - 0.4 * env["close"]
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.3)], n)

    mix += loop_to(S("lake.wav"), n) * (env["lake"] * near * fade)[:, None] * db(-17)
    mix += loop_to(S("birds.wav", A5), n) * (env["birds"] * near * fade)[:, None] * db(-17)
    mix += loop_to(S("wind.wav", PSFX), n) * (np.clip(env["wind"], 0, 1.2) * near)[:, None] * db(-13)
    mix += loop_to(S("room.wav"), n) * env["room"][:, None] * db(-24)
    mix += loop_to(S("crickets.wav"), n) * (env["night"] * fade)[:, None] * db(-22)

    # ---- music, ducked under the voice
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    depth = env_from([(0, 0.7), (c["endcard"], 0.7), (dur, 0.3)], n)
    duck = 1 - depth * np.clip(ve / 0.05, 0, 1)
    mix += mus * duck[:, None] * db(-3.0)
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    tick, stamp, step, pat = S("watch_tick.wav"), S("stamp.wav"), S("step.wav"), S("pat.wav")
    rustle, fabric, pen, page = S("rustle.wav"), S("fabric.wav"), S("pen.wav"), S("page.wav")
    peel, creak = S("peel.wav"), S("creak.wav")
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    catch, pull = S("catch.wav", PSFX), S("pullback.wav", PSFX)

    # hook: a swish into each new first date, a thud as each DATE lands
    place(fx, stamp, 0.05, -12)
    for k in ("h2", "h3", "h4"):
        place(fx, swish, c[k] - 0.12, -15)
        place(fx, stamp, c[k], -15)
    place(mix, whoosh, c["same"] - 0.3, -18)
    place(fx, stamp, c["same"] - 0.05, -12)
    # 9:59:5x -> 10:00
    tk = c["ten"]
    k = 0
    while tk - k * 0.24 > c["every"]:
        place(mix, tick, tk - k * 0.24, -16 if k else -10)
        k += 1
    for j in range(1, 3):
        place(mix, tick, tk + j * 0.24, -18)
    place(fx, fabric, c["suit"] + 0.15, -14)
    place(fx, fabric, c["suit"] + 0.75, -17)
    place(fx, rustle, c["buys"] + 0.1, -11)
    place(mix, catch, c["buys"] + 1.3, -14)
    # the walk down the path (1.9 steps a second)
    t = c["walks"] + 0.05
    i = 0
    while t < c["excuse"] - 0.1:
        place(fx, step, t, -13 - (i % 2) * 2)
        t += 1 / 1.9
        i += 1
    # "It is now." - two pats on the bench
    for j in range(3):
        place(fx, pat, c["now"] + 0.25 + j * math.pi / 7, -10 - 3 * j)
    place(fx, fabric, c["go"] + 0.2, -18)
    place(mix, catch, c["give"] + 0.05, -11)
    place(mix, pull, c["how"] + 0.05, -14)
    place(mix, swish, c["married"] - 0.12, -20)
    # the photo comes off the fridge
    place(fx, peel, c["stopped"] + 1.2, -9)
    place(fx, fabric, c["stopped"] + 0.1, -18)
    # every single morning
    for dt in (0.0, 0.58, 1.16):
        place(fx, swish, c["single"] + dt - 0.1, -16)
    place(mix, whoosh, c["writes"] - 0.25, -20)
    # the notebook
    place(fx, pen, c["writes"] + 0.05, -13, length=c["d1"] - c["writes"] - 0.1)
    place(fx, page, c["d907"] - 0.42, -10)
    for j in range(4):
        place(fx, page, c["d907"] + j * 0.2, -12 - j)
    place(fx, fabric, c["held"] + 0.2, -16)
    # DATE #1,201: the music stops; a deep hit
    place(mix, boom, at("Until date") + 0.02, -12)
    place(fx, stamp, at("Until date") + 0.05, -8)
    t = c["until"] + 0.2
    i = 0
    while t < c["excuse2"] - 0.1:
        place(fx, step, t, -14 - (i % 2) * 2)
        t += 1 / 1.6
        i += 1
    place(fx, creak, c["sits"] - 0.35, -11)
    place(fx, fabric, c["sits"] - 0.3, -16)
    place(fx, fabric, c["moment"] + 0.1, -17)
    place(fx, page, c["bought"] - 0.62, -11)
    place(fx, stamp, at("two") + 0.05, -14)
    place(mix, whoosh, c["endcard"] - 0.25, -18)

    mix += fx * (1 - 0.75 * np.clip(ve / 0.04, 0, 1))[:, None]

    if os.environ.get("STEMS"):          # for checking the voice stays on top
        np.save(os.environ["STEMS"] + "_vox.npy", vox[: int(dur * SR)])
        np.save(os.environ["STEMS"] + "_bed.npy", (mix - vox)[: int(dur * SR)])
    # gain to -14 LUFS here, a soft ceiling for the few peaks, then a linear loudnorm pass
    # (if the peaks are left for loudnorm it falls back to its dynamic mode and flattens the
    # silences this film leans on)
    mix = mix[: int(dur * SR)]
    with tempfile.TemporaryDirectory() as tmp:
        mix.astype(np.float32).tofile(os.path.join(tmp, "m.f32"))
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2",
                            "-i", os.path.join(tmp, "m.f32"), "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    i0 = float(r[r.rindex("I:"):].split()[1])
    mix = mix * db(-14.0 - i0)
    ceil = 0.70
    hot = np.abs(mix) > ceil * 0.6
    mix = np.where(hot, np.sign(mix) * (ceil * 0.6 + ceil * 0.4 * np.tanh((np.abs(mix) - ceil * 0.6) / (ceil * 0.4))),
                   mix).astype(np.float32)
    print(f"raw {i0:.2f} LUFS, gain {-14.0 - i0:+.1f} dB, {hot.mean() * 100:.3f}% of samples in the knee")
    with tempfile.TemporaryDirectory() as tmp:
        pre = os.path.join(tmp, "premix.wav")
        mix.astype(np.float32).tofile(os.path.join(tmp, "raw.f32"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i",
                        os.path.join(tmp, "raw.f32"), "-c:a", "pcm_s24le", pre], check=True)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", pre, "-af",
                            "loudnorm=I=-14:TP=-2:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        m = json.loads(r[r.rindex("{"): r.rindex("}") + 1])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af",
                        f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
                        f"offset={m['target_offset']}:linear=true", "-ar", str(SR), "-c:a", "pcm_s16le", out_path],
                       check=True)
    print(f"premix I={m['input_i']} LUFS TP={m['input_tp']} -> {out_path} ({dur:.2f} s)")


def clampf(x):
    return max(0.0, min(1.0, x))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
