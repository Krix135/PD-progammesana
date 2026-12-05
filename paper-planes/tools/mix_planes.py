"""Audio mix for "The Paper Planes" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav (Rose, and Tom reading his notes): EQ and
           compression.  His last note ("Sorry I'm late. My hands aren't what
           they used to be.") is the same voice, aged: a little lower, with a
           slow tremor and the top end softened
  outside  birds in the courtyard at dawn and by day (sparse on the morning
           with no plane), rain that follows each shot's rain, a winter wind
           under the snow; quieter on the close-ups of the notes
  music    audio/score.wav, ducked under the voice
  sfx      planes gliding past, the tap on the glass, her plane landing in the
           yard, the sash window, notes unfolding, a plane being folded, the
           clock while she waits all day, the camera pulling back, his hand
           catching her plane
then a two-pass loudness normalisation to -14 LUFS / -1.5 dBTP.

usage: python3 tools/mix_planes.py toon_edit.py audio/mix.wav
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UG = os.path.join(HERE, "..", "..", "umbrella-girl")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

# Tom at eighty: the same voice, a semitone lower, a slow tremor, a softer top.
# (The EQ goes first: placed after the vibrato, ffmpeg's biquad blew up on the
# segment's first sample and left a loud click.)
OLD = ("equalizer=f=2600:t=q:w=1:g=-2,asetrate=44100*0.94,aresample=44100,atempo=1/0.94,"
       "vibrato=f=5.2:d=0.12,highpass=f=110,lowpass=f=5200")
VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB"


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2, A4, A5 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2, 4, 5))
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX: decode(os.path.join(d, name))  # noqa: E731

    # ---- voice; his last note aged
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), VOICE)
    vox[: min(n, len(v))] = v[:n]
    o0, o1 = at("Sorry I'm late") - 0.12, end("used to be") + 0.35
    a, b = int(o0 * SR), int(o1 * SR)
    seg = decode(os.path.join(A, "voiceover.wav"), f"atrim={o0}:{o1},asetpts=PTS-STARTPTS,{VOICE},{OLD}")
    vox[a:b] = 0
    seg[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
    place(vox, seg, o0, 0.5, fade_out=0.25)
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))

    # ---- what each shot shows, sampled every 20 ms
    ts = np.arange(0, dur, 0.02)
    pts = {k: [] for k in ("rain", "birds", "wind", "close", "mem")}
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        st = sh.fn(t - sh.t0, t)
        rend = st.get("render").__name__ if st.get("render") else ""
        tod = st.get("tod", "dawn")
        tod0 = tod if isinstance(tod, str) else tod[0]
        close = rend == "render_insert"
        rain = st.get("rain", 0.0) + 0.6 * st.get("rain_front", 0.0)
        if tod0 == "rain" and close:
            rain = max(rain, 0.5)
        snow = max(st.get("snow", 0.0), st.get("snowfall", 0.0))
        bird = 1.0 if (tod0 in ("dawn", "day", "autumn") and rain < 0.1 and snow < 0.1) else 0.0
        if sh.label.startswith("DAY 22,645") or sh.label.startswith("waited"):
            bird = 0.35
        pts["rain"].append((t, rain))
        pts["birds"].append((t, bird))
        pts["wind"].append((t, snow))
        pts["close"].append((t, 1.0 if close else 0.0))
        pts["mem"].append((t, 1.0 if st.get("grade") == "memory" else 0.0))
    sm = lambda p, w=6: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}
    near = (1 - 0.45 * env["close"]) * (1 - 0.5 * env["mem"])
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.4)], n)

    rain = loop_to(decode(os.path.join(A1, "sfx_rain_loop.mp3")), n)
    mix += rain * (np.clip(env["rain"], 0, 1.2) * near)[:, None] * db(-8)
    birds = loop_to(S("birds.wav", A5), n)
    mix += birds * (env["birds"] * near * fade)[:, None] * db(-15)
    mix += loop_to(S("wind.wav"), n) * (env["wind"] * near)[:, None] * db(-13)

    # ---- music, ducked under the voice
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    depth = env_from([(0, 0.72), (c["endcard"], 0.72), (dur, 0.3)], n)
    duck = 1 - depth * np.clip(ve / 0.05, 0, 1)
    mix += mus * duck[:, None] * db(-3.0)
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    flutter, tap, plop, sash = S("flutter.wav"), S("glass_tap.wav"), S("plop.wav"), S("sash_up.wav")
    unfold, fold, pull, catch = S("paper_unfold.wav"), S("paper_fold.wav"), S("pullback.wav"), S("catch.wav")
    whoosh, swish = S("whoosh.wav", A1), S("swish.wav", A1)
    tick = S("clock_tick.wav", A4)

    def first_time(label, test, step=0.02):
        sh = next(s for s in edit.shots if s.label == label)
        t = sh.t0
        while t < sh.t1:
            if test(sh.fn(t - sh.t0, t)):
                return t
            t += step
        return None

    # hook: the chase, the glide in, the catch
    place(fx, flutter, 0.05, -7)
    place(fx, flutter, 0.75, -10)
    place(fx, flutter, c["wide"] + 0.05, -12)
    place(fx, flutter, c["catch"] + 0.1, -9)
    place(mix, catch, c["catch"] + 0.95, -10)
    # DAY 1: a plane at her window
    place(fx, flutter, c["hit"] - 0.9, -11)
    place(mix, tap, c["hit"], -8)
    place(fx, plop, c["hit"] + 0.42, -14)
    place(fx, sash, c["hit"] + 1.0, -9)
    place(fx, unfold, c["note1"] + 0.02, -8)
    # folding one back; it nosedives into the yard
    place(mix, fold, c["fold"] + 0.05, -8)
    place(fx, flutter, c["fail"] + 0.1, -10)
    hit_ground = first_time("it didn't make it", lambda st: st["planes"][0][0]["y"] >= 1760) or c["fail"] + 1.2
    place(fx, plop, hit_ground, -11)
    place(fx, unfold, c["note2"] + 0.02, -8)
    # every morning: a plane straight at us, one across the yard
    place(fx, flutter, c["every"] + 0.45, -11)
    place(fx, flutter, c["every_b"] + 0.1, -12)
    # the worst day: a tap on the wet glass
    place(fx, flutter, c["tap2"] - 0.95, -16)
    place(mix, tap, c["tap2"], -8)
    place(fx, plop, c["tap2"] + 0.42, -16)
    place(fx, unfold, c["sad"] + 0.02, -9)
    place(fx, flutter, c["nxt"] + 0.2, -12)
    place(fx, tap, c["smile"] - 0.17, -8)
    place(fx, unfold, c["smile"] + 0.02, -13)
    place(fx, sash, c["did"] + 0.05, -11)
    # seasons
    for k, g in (("rain", -13), ("snow", -13), ("single", -14)):
        place(fx, flutter, c[k] + 0.05, g)
    place(fx, unfold, c["bday"] + 0.0, -10)
    place(fx, swish, c["bday"] - 0.15, -16)
    sg = c["single"]
    for i in range(5):
        place(fx, swish, sg + i * (c["aplane"] - sg) / 5 - 0.12, -17)
    place(fx, flutter, c["aplane"] + 0.1, -9)
    place(fx, flutter, c["aplane"] + 0.85, -13)
    # nothing; the clock while she waits all day
    place(mix, tick, c["waited"] - 0.1, -14, fade_out=0.5, length=c["sunset"] - c["waited"] + 0.2)
    out = first_time("at sunset", lambda st: bool(st["planes"])) or c["sunset"] + 1.0
    place(fx, flutter, out + 0.2, -9)
    place(fx, flutter, out + 0.8, -7)
    place(fx, unfold, c["shaking"] + 0.02, -8)
    # the twist
    place(mix, whoosh, c["eighteen"] - 0.25, -17)
    place(fx, pull, at("now") - 0.25, -9)
    place(fx, swish, c["married"] - 0.15, -18)
    # the ending: he throws, she folds and throws, he catches
    place(fx, flutter, c["release_t"] + 0.05, -10)
    place(mix, fold, c["andevery"] + 0.02, -9, length=c["sendback"] - c["andevery"])
    place(fx, flutter, c["release_r"] + 0.05, -10)
    place(fx, flutter, c["took"] + 0.1, -12)
    place(fx, flutter, c["took"] + 1.0, -13)
    place(fx, flutter, c["arrive"] - 0.75, -11)
    place(mix, catch, c["arrive"], -7)
    place(mix, whoosh, c["endcard"] - 0.25, -16)

    mix += fx * (1 - 0.8 * np.clip(ve / 0.04, 0, 1))[:, None]

    if os.environ.get("STEMS"):          # for checking the voice stays on top
        np.save(os.environ["STEMS"] + "_vox.npy", vox[: int(dur * SR)])
        np.save(os.environ["STEMS"] + "_bed.npy", (mix - vox)[: int(dur * SR)])
    # soft limiter, then two-pass loudness normalisation
    mix = np.tanh(mix * 1.1) / 1.1
    with tempfile.TemporaryDirectory() as tmp:
        pre = os.path.join(tmp, "premix.wav")
        mix[: int(dur * SR)].astype(np.float32).tofile(os.path.join(tmp, "raw.f32"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i",
                        os.path.join(tmp, "raw.f32"), "-c:a", "pcm_s24le", pre], check=True)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", pre, "-af",
                            "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        m = json.loads(r[r.rindex("{"): r.rindex("}") + 1])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af",
                        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
                        f"offset={m['target_offset']}:linear=true", "-ar", str(SR), "-c:a", "pcm_s16le", out_path],
                       check=True)
    print(f"premix I={m['input_i']} LUFS TP={m['input_tp']} -> {out_path} ({dur:.2f} s)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
