"""Part 2 audio mix, done in numpy so every level follows the picture.

  voice    part2/audio/voiceover.wav|mp3 (if it exists): EQ + compression
  rain     Part 1's rain loop; its level follows each shot's rain amount, and
           it is muffled (low-passed) while we are inside the cafe
  music    part2/audio/score_part2.wav, ducked under the voice
  sfx      thunder, paper, pen, swish, bus, whoosh, heartbeat, thud, door bell,
           riser, sub boom, mug crash - all placed on the edit's CUES
then a two-pass loudness normalisation to -14 LUFS / -1.5 dBTP.

usage: python3 tools/mix_part2.py part2/toon_edit.py part2/audio/mix_part2.wav
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SR = 44100


def decode(path, filt=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if filt:
        cmd += ["-af", filt]
    cmd += ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


def place(buf, clip, t, gain_db=0.0, fade_out=None, length=None):
    a = int(t * SR)
    if a >= len(buf):
        return
    c = clip * db(gain_db)
    if length is not None:
        c = c[: int(length * SR)].copy()
        f = min(len(c), int(0.04 * SR))
        if f > 0:
            c[-f:] *= np.linspace(1, 0, f)[:, None]
            c[:f] *= np.linspace(0, 1, f)[:, None]
    if fade_out:
        f = min(len(c), int(fade_out * SR))
        c[-f:] *= np.linspace(1, 0, f)[:, None]
    if a < 0:
        c = c[-a:]
        a = 0
    b = min(len(buf), a + len(c))
    buf[a:b] += c[: b - a]


def env_from(points, n):
    """points [(t, value)] -> per-sample envelope"""
    ts = np.array([p[0] for p in points])
    vs = np.array([p[1] for p in points])
    return np.interp(np.arange(n) / SR, ts, vs).astype(np.float32)


def follower(x, attack=0.01, release=0.25):
    """smoothed amplitude envelope of a mono signal (for ducking)"""
    hop = 441
    frames = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), hop)) / hop)
    out = np.zeros_like(frames)
    acc = 0.0
    for i, v in enumerate(frames):
        k = 1 - np.exp(-hop / SR / (attack if v > acc else release))
        acc += (v - acc) * k
        out[i] = acc
    return np.interp(np.arange(len(x)), np.arange(len(frames)) * hop, out).astype(np.float32)


def main(edit_path, out_path):
    import compose_part2 as CP
    c, ns = CP.load_cues(edit_path)
    edit = ns["build"]()
    A = os.path.join(os.path.dirname(os.path.abspath(edit_path)), "audio")
    A1 = os.path.join(os.path.dirname(os.path.abspath(edit_path)), "..", "part1", "audio")
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    for name in ("voiceover.wav", "voiceover.mp3"):
        p = os.path.join(A, name)
        if os.path.exists(p):
            v = decode(p, "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,"
                          "acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB")
            vox[: min(n, len(v))] = v[:n]
            print("voice:", name)
            break
    else:
        print("voice: none yet (music + sound only)")

    # ---- per-shot automation sampled from the edit
    ts = np.arange(0, dur, 0.05)
    rain_pts, inside_pts = [], []
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        st = sh.fn(t - sh.t0, t)
        r = st.get("rain", 1.0) + 0.5 * st.get("rain_front", 0.0)
        if st.get("grade") == "memory":
            r *= 0.55
        inside = 1.0 if st.get("set") == "cafe" else 0.0
        rain_pts.append((t, min(r, 1.6)))
        inside_pts.append((t, inside))
    sm = lambda pts: [(t, float(np.mean([p[1] for p in pts[max(0, i - 3): i + 4]]))) for i, (t, _) in enumerate(pts)]  # noqa: E731
    rain_env = env_from(sm(rain_pts), n)
    inside_env = env_from(sm(inside_pts), n)
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.35)], n)

    rain = decode(os.path.join(A1, "sfx_rain_loop.mp3"))
    rain = np.tile(rain, (int(np.ceil(n / len(rain))) + 1, 1))[:n]
    muff = decode(os.path.join(A1, "sfx_rain_loop.mp3"), "lowpass=f=520,lowpass=f=520")
    muff = np.tile(muff, (int(np.ceil(n / len(muff))) + 1, 1))[:n]
    g = (rain_env / 1.2)[:, None] * fade[:, None]
    mix += rain * g * (1 - inside_env[:, None]) * db(-5)
    mix += muff * g * inside_env[:, None] * db(-3)

    # ---- music, ducked under the voice
    mus = decode(os.path.join(A, "score_part2.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    ve = follower(vox.mean(axis=1))
    duck = 1 - 0.5 * np.clip(ve / 0.05, 0, 1)
    mix += mus * duck[:, None] * db(1.5)
    mix += vox

    # ---- sound effects on the cues
    S = lambda name, d=A: decode(os.path.join(d, name))  # noqa: E731
    thunder, swish, whoosh, boom = S("thunder.wav", A1), S("swish.wav", A1), S("whoosh.wav", A1), S("boom.wav", A1)
    bus = S("sfx_bus_pass.mp3", A1)
    paper, pen, bell, heart, riser, crash = (S(x) for x in ("paper.wav", "pen.wav", "bell.wav", "heartbeat.wav",
                                                             "riser.wav", "crash.wav"))
    place(mix, thunder, 0.05, -4)
    # paper: his reply slides in, the week of notes, the last note
    place(mix, paper, c["hook_reply"] + 0.08, -6)
    for t0 in ns["_week_times"]()[0]:
        place(mix, paper, t0, -9)
    place(mix, paper, c["last"] + 0.2, -9)
    # pen writing while each note is written
    writes = [(0.05, 1.25), (at("Who are you"), end("Who are you")),
              (at("Someone who likes"), end("smile at the rain")), (at("Why are you always"), end("always soaked")),
              (at("I only have one"), end("one umbrella")), (at("You still don't"), end("remember me"))]
    for a, b in writes:
        place(mix, pen, a, -17, length=max(0.3, b - a + 0.15))
    # recap: rewind swish, red-circle swishes, the bus
    place(mix, swish, c["recap"] - 0.35, -8)
    seg = (c["r6"] - c["r5"]) / 3
    for k in range(3):
        place(mix, swish, c["r5"] + k * seg - 0.3, -14)
    place(mix, bus, c["r6"] - 0.5, -7, length=c["tie"] - c["r6"] + 0.3)
    place(mix, whoosh, c["tie"] - 0.3, -10)
    # the last note + three days: heartbeat, a low thud on every DAY
    for k in range(3):
        place(mix, heart, c["still"] + 0.2 + k * 1.0, -5)
    for key in ("day1", "day2", "day3", "nohim"):
        place(mix, heart, c[key] + 0.15, -7)
    for key in ("day1", "day2", "day3", "day4"):
        place(mix, boom, c[key], -17)
    # day 4: the cafe door bell, then the build-up and the hit
    d0, d1 = c["day4"], c["inside"]
    arrive = d0 + 0.68 * (d1 - d0)
    place(mix, bell, arrive, -9)
    place(mix, riser, c["him"] - 3.0, -7)
    place(mix, whoosh, c["him"] - 0.15, -11)
    place(mix, boom, c["him"] + 0.08, -2)
    place(mix, thunder, c["him"] + 0.12, -10)
    place(mix, crash, c["crash"], -1)

    # gentle bus-style limiter before loudness normalisation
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
