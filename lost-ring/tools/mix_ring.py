"""Audio mix for "The Lost Ring" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: the narrator as recorded; old Walter's lines
           aged (a little lower, a slow tremor, a softer top; more tremor
           when he's crying on "Found it, Annie"); the teenager's shout from
           the promenade with a slap of echo off the sea wall; the 1986 lines
           with a faint echo, like a memory
  outside  the surf (louder on the sand, softer from the wall and the
           promenade, quieter on close-ups), gulls on fine days, wind in
           winter and the rain, the rain itself, the storm sea and thunder
  music    audio/score.wav, ducked under the voice
  sfx      a swish into each of the hook's seasons and a thud for each DAY,
           the detector's beeps (one for every find, then faster and faster
           until it sings), coins, keys and a bottle cap in his palm, the
           splash and the ring dropping into the sea in 1986, the thermos
           and the mugs on the wall, lightning, the red DAY #14,732, his knees
           hitting the sand, digging, the ring's glint, the chain, the coffee
           at the end
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP (so the silences stay silent, and the
AAC encode stays under -1 dBTP).

usage: python3 tools/mix_ring.py toon_edit.py audio/mix.wav
"""
import json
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

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"


def aged(rate, trem, top, hp):
    # ffmpeg's vibrato reads its delay line before filling it, so its first milliseconds can be
    # garbage.  Run it over 0.3 s of padded silence and cut that off before the filters that follow.
    return (f"equalizer=f=2800:t=q:w=1:g=-2,asetrate=44100*{rate},aresample=44100,atempo={1 / rate:.5f},"
            f"adelay=300:all=1,vibrato=f=5.2:d={trem},atrim=start=0.3,asetpts=PTS-STARTPTS,"
            f"highpass=f={hp},lowpass=f={top}")


WALTER = aged(0.95, 0.08, 6200, 90)
WALTER_CRY = aged(0.95, 0.17, 5600, 90)
SHOUT = "aecho=0.85:0.6:140:0.22,highpass=f=140"
MEMORY = "aecho=0.85:0.7:55|110:0.2|0.12,lowpass=f=9500"


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2))
    PSFX = os.path.join(PPL, "audio", "sfx")
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX: decode(os.path.join(d, name))  # noqa: E731

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    src = os.path.join(A, "voiceover.wav")
    v = decode(src, VOICE)
    vox[: min(n, len(v))] = v[:n]
    lines = [
        (SHOUT, ("Found any", 0), ("Grandpa", 0)),
        (WALTER, ("Not yet", 0), ("Not yet", 0)),
        (WALTER, ("A ring", 0), ("honeymoon", 0)),
        (MEMORY, ("Walter", 0), ("it's gone", 0)),
        (MEMORY, ("Hey", 0), ("I promise", 0)),
        (WALTER_CRY, ("Found it Annie", 0), ("so long", 0)),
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
    keys = ("surf", "storm", "gulls", "wind", "rain", "close")
    pts = {k: [] for k in keys}
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        st = sh.fn(t - sh.t0, t)
        rend = st["render"].__name__
        tod = st.get("tod", "morning")
        close = rend == "render_close"
        storm = st.get("storm", 0.0)
        sky = rend == "render_close" and st.get("bg_fn") is not None and "sky" in getattr(st["bg_fn"], "__qualname__", "")
        surf = {"render_beach": 1.0, "render_wall": 0.7, "render_prom": 0.5, "render_close": 0.55}[rend]
        if storm > 0:
            surf = 0.0
        fine = tod in ("dawn", "morning", "summer", "golden", "after") and storm == 0
        pts["surf"].append((t, surf))
        pts["storm"].append((t, storm))
        pts["gulls"].append((t, (1.0 if fine else 0.0) * (0.5 if close and not sky else 1.0)))
        pts["wind"].append((t, (0.7 if tod in ("winter", "grey", "rain") else 0.0) + storm * 1.2))
        pts["rain"].append((t, max(st.get("rain", 0.0), 0.0)))
        pts["close"].append((t, 1.0 if close else 0.0))
    sm = lambda p, w=4: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}
    near = 1 - 0.45 * env["close"]
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.3)], n)

    amb = loop_to(S("surf.wav"), n) * (env["surf"] * near * fade)[:, None] * db(-15)
    amb += loop_to(S("surf_storm.wav"), n) * env["storm"][:, None] * db(-12)
    amb += loop_to(S("gulls.wav"), n) * (env["gulls"] * near * fade)[:, None] * db(-21)
    amb += loop_to(S("wind.wav", PSFX), n) * (np.clip(env["wind"], 0, 1.4) * near)[:, None] * db(-14)
    amb += loop_to(decode(os.path.join(A1, "sfx_rain_loop.mp3")), n) * (env["rain"] * near)[:, None] * db(-13)
    mix += amb * (1 - 0.45 * np.clip(ve / 0.05, 0, 1))[:, None]      # the outdoors steps back under a line

    # ---- music, ducked under the voice
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    depth = env_from([(0, 0.65), (c["endcard"], 0.65), (dur, 0.3)], n)
    duck = 1 - depth * np.clip(ve / 0.05, 0, 1)
    mix += mus * duck[:, None] * db(-3.0)
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    stamp, beep, find, sing = S("stamp.wav"), S("beep.wav"), S("find.wav"), S("sing.wav")
    step, scoop, dig = S("step.wav"), S("scoop.wav"), S("dig.wav")
    clink, keys_, tink, glint, chain = S("clink.wav"), S("keys.wav"), S("tink.wav"), S("glint.wav"), S("chain.wav")
    mug, pour, splash, plop = S("mug.wav"), S("pour.wav"), S("splash.wav"), S("plop.wav")
    whoosh, swish, boom, thunder = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1), S("thunder.wav", A1)
    riser = S("riser.wav", A2)

    # hook: a swish into each season, a thud as each DAY lands, a deep one on 14,610
    place(fx, stamp, 0.05, -13)
    for k in ("h2", "h3", "h4"):
        place(fx, swish, c[k] - 0.12, -17)
        place(fx, stamp, c[k], -16)
    place(big, whoosh, c["forty"] - 0.3, -18)
    place(big, stamp, c["forty"] + 0.4, -9)
    place(fx, beep, 0.6, -20)
    place(fx, beep, 1.9, -22)
    # routine
    place(fx, stamp, at("six") - 0.05, -14)
    for j in range(3):
        place(fx, step, c["every"] + 0.4 + j * 0.55, -22)
    for tt in (c["detector"] + 0.5, c["detector"] + 1.3):
        place(fx, beep, tt, -19)
    # the finds
    place(fx, find, c["found"] + 0.62, -13)
    place(fx, tink, c["caps"] + 0.4, -10)
    place(fx, find, c["caps"] + 0.05, -20)
    place(fx, clink, c["coins"] + 0.3, -10)
    place(fx, keys_, c["keys"] + 0.3, -10)
    place(fx, clink, c["never"] + 0.15, -18)
    place(fx, keys_, c["never"] + 0.3, -20)
    place(fx, glint, at("ring") + 0.25, -16)
    # into 1986
    place(fx, riser, c["y1986"] - 1.3, -19)
    place(big, whoosh, c["y1986"] - 0.35, -18)
    for tt in (c["y1986"] + 0.6, c["waves"] + 0.25, c["waves"] + 0.95, c["waves"] + 1.4):
        place(fx, splash, tt, -14)
    place(fx, glint, c["slipped"] + 0.3, -12)
    place(big, plop, c["slipped"] + 0.25 + 0.74 * 1.4, -9)
    place(fx, stamp, at("I promise") + 0.1, -12)
    # back to now; the counter rolls
    place(big, whoosh, c["since"] - 0.3, -15)
    for k in ("summer", "winter", "single"):
        place(fx, swish, c[k] - 0.12, -17)
    for dt in (0.6, 1.2):
        place(fx, swish, c["single"] + dt - 0.12, -18)
    # Annie: the thermos and the mugs
    place(fx, pour, c["coffee"] + 0.2, -13)
    place(fx, mug, c["seawall"] + 0.25, -11)
    place(fx, mug, c["seawall"] + 0.7, -14)
    # the storm
    place(big, thunder, c["bolt"] - 0.05, -12)
    place(big, thunder, c["bolt"] + 1.08, -17)
    place(big, boom, c["bolt"], -16)
    # the morning after: the red DAY
    place(big, boom, at("By morning") + 0.03, -13)
    place(fx, stamp, at("By morning") + 0.05, -9)
    for j in range(3):
        place(fx, step, c["bymorning"] + 0.5 + j * 0.62, -22)
    place(fx, beep, c["oldsand"] + 0.6, -19)
    place(fx, beep, c["oldsand"] + 1.4, -18)
    # the detector: beeps closer and closer, then it sings
    t, gap = c["det2"] + 0.1, 0.55
    while t < at("sing") - 0.1:
        place(big, beep, t, -17 + 4 * (t - c["det2"]) / (c["sing"] - c["det2"]))
        t += gap
        gap = max(0.12, gap * 0.8)
    place(big, sing, at("sing") - 0.1, -12, fade_out=0.5, length=c["knees"] - at("sing") + 0.3)
    # his knees in the sand; digging
    place(big, stamp, c["knees"] + 0.4, -10)
    place(fx, scoop, c["knees"] + 0.5, -16)
    place(fx, dig, c["dug"] + 0.05, -10)
    t = c["dug"] + 0.3
    while t < c["still"] - 0.3:
        place(fx, scoop, t, -15)
        t += 0.62
    # it was still there
    place(big, glint, c["still"] + 0.3, -13)
    place(fx, glint, c["inside"] + 0.6, -14)
    place(fx, glint, at("Forever") + 0.1, -16)
    place(fx, chain, c["chain"] + 0.2, -10)
    place(fx, glint, c["heart"] + 0.5, -18)
    # the coffee
    place(fx, pour, c["now"] + 0.3, -15)
    place(fx, mug, at("I bring") + 0.95, -12)
    place(big, whoosh, c["endcard"] - 0.25, -18)

    mix += fx * (1 - 0.75 * np.clip(ve / 0.04, 0, 1))[:, None]
    mix += big * (1 - 0.35 * np.clip(ve / 0.04, 0, 1))[:, None]

    if os.environ.get("STEMS"):          # for checking the voice stays on top
        np.save(os.environ["STEMS"] + "_vox.npy", vox[: int(dur * SR)])
        np.save(os.environ["STEMS"] + "_bed.npy", (mix - vox)[: int(dur * SR)])
    # gain to -14 LUFS here, a soft ceiling for the few peaks, then a linear loudnorm pass
    mix = mix[: int(dur * SR)]
    with tempfile.TemporaryDirectory() as tmp:
        mix.astype(np.float32).tofile(os.path.join(tmp, "m.f32"))
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2",
                            "-i", os.path.join(tmp, "m.f32"), "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    i0 = float(r[r.rindex("I:"):].split()[1])
    mix = mix * db(-14.0 - i0)
    ceil = 0.62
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


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
