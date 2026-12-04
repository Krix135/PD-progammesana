"""Part 4 audio mix (numpy), every level and effect placed from the edit.

  voice    part4/audio/voiceover.wav (Maya + her dad): EQ + compression
  PA       the station announcer (part4/audio/announce/*): band-passed like a
           tannoy, with a long hall echo, low and ducked under Maya
  rain     Part 1's rain loop, following each shot's rain amount; muffled
           inside the cafe; quieter under the station canopy
  station  a big tiled hall, a train idling at the platform, the projector
           purring under the 1-year-ago flashback
  music    part4/audio/score_part4.wav, ducked under the voice
  sfx      thunder on every lightning flash, tape rewinds, the night train
           leaving, her running steps, the door chime, the doors slamming,
           the station clock, the Friday train pulling out with seat 14 empty
then a two-pass loudness normalisation to -14 LUFS / -1.5 dBTP.

usage: python3 tools/mix_part4.py part4/toon_edit.py part4/audio/mix_part4.wav
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

TANNOY = ("highpass=f=420,lowpass=f=3400,equalizer=f=1800:t=q:w=1:g=6,"
          "acompressor=threshold=-20dB:ratio=4:attack=5:release=120,"
          "aecho=0.8:0.7:90|180|330|520:0.45|0.32|0.22|0.14")


def main(edit_path, out_path):
    import compose_part4 as CP
    c, ns = CP.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A = os.path.join(here, "audio")
    A1 = os.path.join(here, "..", "part1", "audio")
    A2 = os.path.join(here, "..", "part2", "audio")
    A3 = os.path.join(here, "..", "part3", "audio")
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,"
                                                 "acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB")
    vox[: min(n, len(v))] = v[:n]
    ve = follower(vox.mean(axis=1))

    # ---- per-shot automation sampled from the edit
    ts = np.arange(0, dur, 0.02)
    rain_pts, inside_pts, past_pts, hall_pts, idle_pts = [], [], [], [], []
    flashes = []
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        st = sh.fn(t - sh.t0, t)
        kind, light = st.get("set"), st.get("light")
        inside = kind == "cafe" or (kind == "note" and light == "cafe")
        hall = kind in ("station", "tracks") or (kind == "note" and light == "night" and st.get("grade") == "past")
        r = st.get("rain", 1.0) + 0.5 * st.get("rain_front", 0.0)
        if inside:
            r = max(r, 0.9)
        if kind == "station":
            r *= 0.75                      # under the canopy
        if st.get("grade") == "memory":
            r *= 0.55
        tr = st.get("train") if kind == "station" else None
        idle = 1.0 if isinstance(tr, dict) and tr.get("speed", 0) == 0 else 0.0
        if kind == "note" and hall:
            idle = 0.6
        rain_pts.append((t, min(r, 1.6)))
        inside_pts.append((t, 1.0 if inside else 0.0))
        past_pts.append((t, 1.0 if st.get("grade") == "past" else 0.0))
        hall_pts.append((t, 1.0 if hall else 0.0))
        idle_pts.append((t, idle))
        flashes.append(st.get("lightning", 0.0) or 0.0)
    sm = lambda pts, w=8: [(t, float(np.mean([p[1] for p in pts[max(0, i - w): i + w + 1]])))  # noqa: E731
                           for i, (t, _) in enumerate(pts)]
    rain_env = env_from(sm(rain_pts), n)
    inside_env = env_from(sm(inside_pts), n)
    past_env = env_from(sm(past_pts), n)
    hall_env = env_from(sm(hall_pts, 4), n)
    idle_env = env_from(sm(idle_pts, 4), n)
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.35)], n)

    rain = loop_to(decode(os.path.join(A1, "sfx_rain_loop.mp3")), n)
    muff = loop_to(decode(os.path.join(A1, "sfx_rain_loop.mp3"), "lowpass=f=520,lowpass=f=520"), n)
    g = (rain_env / 1.2)[:, None] * fade[:, None]
    mix += rain * g * (1 - inside_env[:, None]) * db(-5)
    mix += muff * g * inside_env[:, None] * db(-3)

    # the station: tiled hall + the train idling at the platform
    mix += loop_to(decode(os.path.join(A, "station_amb.wav")), n) * (hall_env * fade)[:, None] * db(-17)
    mix += loop_to(decode(os.path.join(A, "train_hum.wav")), n) * (idle_env * hall_env)[:, None] * db(-15)
    # the old projector under the flashback
    mix += loop_to(decode(os.path.join(A3, "projector.wav")), n) * past_env[:, None] * db(-23)

    # ---- the station announcer: a tannoy in a big hall, ducked under Maya
    pa = np.zeros((n, 2), np.float32)
    S = lambda name, d=A: decode(os.path.join(d, name))  # noqa: E731
    chime = S("pa_chime.wav")
    night = decode(os.path.join(A, "announce", "night", "voiceover.wav"), TANNOY)
    friday = decode(os.path.join(A, "announce", "friday", "voiceover.wav"), TANNOY)
    place(pa, chime, at("That night") - 0.45, -6)
    place(pa, night, at("That night") + 0.45, 0)
    place(pa, chime, end("thirty-eight") + 0.02, -5)
    place(pa, friday, at("I hadn't") + 0.2, 0)
    mix += pa * (1 - 0.45 * np.clip(ve / 0.05, 0, 1))[:, None] * db(-8)

    # ---- music, ducked under the voice
    mus = decode(os.path.join(A, "score_part4.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    # deeper ducking where the score is busiest (the hook hit, "Again", the Friday run to the doors)
    depth = env_from([(0, 0.62), (c["recap"], 0.62), (c["recap"] + 0.3, 0.5), (c["again"] - 0.2, 0.5),
                      (c["again"], 0.62), (c["wed"], 0.62), (c["wed"] + 0.3, 0.5), (c["iran"] - 0.3, 0.5),
                      (c["iran"], 0.66), (c["endcard"], 0.66), (dur, 0.5)], n)
    duck = 1 - depth * np.clip(ve / 0.05, 0, 1)
    mix += mus * duck[:, None] * db(1.5)
    mix += vox

    # ---- sound effects on the cues; the long/busy ones go on a bus that dips under the voice
    fx = np.zeros((n, 2), np.float32)
    thunder, swish, whoosh, boom = S("thunder.wav", A1), S("swish.wav", A1), S("whoosh.wav", A1), S("boom.wav", A1)
    paper, heart, riser = S("paper.wav", A2), S("heartbeat.wav", A2), S("riser.wav", A2)
    rewind, steps, chalk, uopen = (S(x, A3) for x in ("rewind.wav", "steps.wav", "chalk.wav", "umbrella_open.wav"))
    carve = decode(os.path.join(A3, "chalk.wav"), "highpass=f=1800,asetrate=44100*1.35,aresample=44100")
    depart, dchime, dclose = S("train_depart.wav"), S("door_chime.wav"), S("doors_close.wav")
    tick, clunk, run, drop = S("clock_tick.wav"), S("clock_clunk.wav"), S("run_tiles.wav"), S("drop.wav")

    # thunder after every lightning flash in the picture (one per storm burst)
    last = -9.0
    for i in range(1, len(ts)):
        if flashes[i] > 0.45 and flashes[i - 1] <= 0.45 and ts[i] - last > 2.5:
            last = ts[i]
            place(fx, thunder, ts[i] + 0.12, -9 if past_pts[i][1] else -12)

    # hook: she runs off in the rain; the hit on "I wasn't laughing"
    place(fx, steps, 0.0, -9)
    place(mix, boom, c["wasnt"] + 0.05, -5)
    place(fx, thunder, c["wasnt"] + 0.1, -11, fade_out=1.0, length=c["recap"] - c["wasnt"] + 0.1)
    place(mix, heart, c["wasnt"] + 0.6, -10)
    # recap: rewind, a swish on every cut
    place(fx, rewind, end("laughing", 1), -9, length=at("If you're new") - end("laughing", 1))
    for key in ("r2", "leo", "ago", "girl", "me", "friday", "good"):
        place(mix, swish, c[key] - 0.3, -15)
    place(mix, boom, at("It was me") - 0.02, -13)
    place(mix, boom, at("For good") - 0.02, -14)
    place(mix, whoosh, c["side"] - 0.5, -17)
    # "This is mine." - into her past: rewind, the stamp
    place(fx, rewind, c["night"] - 0.95, -7)
    place(mix, boom, at("That night") - 0.05, -9)
    # her dad, the M carved in the handle
    place(mix, heart, c["back"] + 0.4, -15)
    place(mix, carve, at("carved") + 0.05, -15, length=end("M") - at("carved") + 0.1)
    place(mix, drop, end("M") + 0.3, -12)
    # "He never came back." - the 9:40 pulls out and is gone
    place(fx, depart[int(2.6 * SR):], c["never"] - 0.9, -10, fade_out=1.6, length=4.6)
    place(mix, boom, at("He never came") - 0.02, -8)
    # the bus stop: her umbrella shoved into his hands, then she runs
    place(mix, heart, c["soaked"] + 0.05, -9)
    place(mix, heart, c["shaking"] + 0.05, -8)
    place(mix, swish, at("pushed") - 0.1, -11)
    place(mix, uopen, at("pushed") + 0.15, -14)
    place(fx, steps, at("and ran so") - 0.1, -6)
    place(mix, boom, at("never saw") - 0.02, -12)
    # the turn: "he's been giving my dad's umbrella back to me"
    place(mix, riser, c["umb_back"] - 2.5, -14)
    place(mix, drop, c["umb_back"] + 0.55, -9)
    # "Again." - the doors slam on the memory
    place(mix, dclose, end("Again") + 0.05 - 0.75, -5)
    place(mix, boom, end("Again") + 0.04, -6)
    # the countdown
    place(mix, boom, at("Wednesday") - 0.02, -12)
    place(mix, paper, at("I tied") + 0.1, -10)
    place(mix, boom, at("Thursday") - 0.02, -12)
    place(mix, paper, at("still there") - 0.1, -14)
    place(mix, chalk[::-1].copy(), at("wiped") - 0.15, -9, length=0.9)
    place(mix, swish, at("wiped"), -12)
    place(mix, boom, at("Friday", 1) - 0.02, -7)
    # the station clock: seconds, then the minute hand jumps to 07:38
    t = c["fri"] + 0.3
    while t < c["hadnt"] + 0.2:
        place(mix, tick, t, -15 if abs(t - c["click"]) > 0.3 else -30)
        t += 0.5
    place(mix, clunk, c["click"], -6)
    # she runs; the doors; the 07:40 leaves; seat 14 is empty
    place(fx, run, c["iran"] + 0.05, -5)
    for k in range(5):
        place(mix, heart, c["plat"] + 0.2 + 0.72 * k, -11 + k)
    place(fx, dchime, c["doors"] - 0.6, -8)
    place(fx, dclose, c["shut"] - 0.75, -2)
    place(mix, boom, c["shut"], -9)
    place(fx, depart, c["go"] - 0.2, -6, fade_out=2.5)
    place(mix, boom, at("was empty") - 0.02, -8)
    place(mix, whoosh, c["endcard"] - 0.25, -12)

    mix += fx * (1 - 0.7 * np.clip(ve / 0.04, 0, 1))[:, None]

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
