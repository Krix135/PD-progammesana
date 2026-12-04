"""Part 3 audio mix (numpy), every level and effect placed from the edit.

  voice    part3/audio/voiceover.wav (Leo + Maya): EQ + compression
  rain     Part 1's rain loop, following each shot's rain amount; muffled
           inside the cafe; rain drumming on the umbrella while she holds it
           over him (and in Maya's memory of it)
  film     an old projector purring under the 1-year-ago flashback
  music    part3/audio/score_part3.wav, ducked under the voice
  sfx      slow-motion mug crash, thunder on every lightning flash, tape
           rewind into the recap and into the past, bus 14 + the splash,
           an umbrella opening, her running footsteps, chalk, time-lapse
           swishes, heartbeats, the ticket, booms on the big moments
then a two-pass loudness normalisation to -14 LUFS / -1.5 dBTP.

usage: python3 tools/mix_part3.py part3/toon_edit.py part3/audio/mix_part3.wav
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402


def loop_to(x, n):
    return np.tile(x, (int(np.ceil(n / len(x))) + 1, 1))[:n]


def main(edit_path, out_path):
    import compose_part3 as CP
    c, ns = CP.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A = os.path.join(here, "audio")
    A1 = os.path.join(here, "..", "part1", "audio")
    A2 = os.path.join(here, "..", "part2", "audio")
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,"
                                                 "acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB")
    vox[: min(n, len(v))] = v[:n]

    # ---- per-shot automation sampled from the edit
    ts = np.arange(0, dur, 0.05)
    rain_pts, inside_pts, past_pts = [], [], []
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        st = sh.fn(t - sh.t0, t)
        inside = st.get("set") == "cafe" or (st.get("set") == "note" and st.get("light") == "cafe")
        r = st.get("rain", 1.0) + 0.5 * st.get("rain_front", 0.0)
        if inside:
            r = max(r, 0.9)
        if st.get("grade") == "memory":
            r *= 0.55
        rain_pts.append((t, min(r, 1.6)))
        inside_pts.append((t, 1.0 if inside else 0.0))
        past_pts.append((t, 1.0 if st.get("grade") == "past" else 0.0))
    sm = lambda pts: [(t, float(np.mean([p[1] for p in pts[max(0, i - 3): i + 4]]))) for i, (t, _) in enumerate(pts)]  # noqa: E731
    rain_env = env_from(sm(rain_pts), n)
    inside_env = env_from(sm(inside_pts), n)
    past_env = env_from(sm(past_pts), n)
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.35)], n)

    rain = loop_to(decode(os.path.join(A1, "sfx_rain_loop.mp3")), n)
    muff = loop_to(decode(os.path.join(A1, "sfx_rain_loop.mp3"), "lowpass=f=520,lowpass=f=520"), n)
    g = (rain_env / 1.2)[:, None] * fade[:, None]
    mix += rain * g * (1 - inside_env[:, None]) * db(-5)
    mix += muff * g * inside_env[:, None] * db(-3)

    # rain on the umbrella's nylon: from "held" until she is gone, and in Maya's memory
    held = at("held")
    um_env = env_from([(0, 0), (held - 0.05, 0), (held + 0.3, 1), (c["never"] - 0.2, 1), (c["never"], 0.6),
                       (c["scarf"] - 0.1, 0.6), (c["scarf"] + 0.1, 0), (c["storm"], 0), (c["storm"] + 0.2, 0.7),
                       (c["you"] - 0.1, 0.7), (c["you"] + 0.1, 0), (dur, 0)], n)
    mix += loop_to(decode(os.path.join(A, "rain_umbrella.wav")), n) * um_env[:, None] * db(-11)

    # the old projector under the flashback
    mix += loop_to(decode(os.path.join(A, "projector.wav")), n) * past_env[:, None] * db(-23)

    # ---- music, ducked under the voice
    mus = decode(os.path.join(A, "score_part3.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    ve = follower(vox.mean(axis=1))
    duck = 1 - 0.5 * np.clip(ve / 0.05, 0, 1)
    mix += mus * duck[:, None] * db(1.5)
    mix += vox

    # ---- sound effects on the cues
    S = lambda name, d=A: decode(os.path.join(d, name))  # noqa: E731
    thunder, swish, whoosh, boom = S("thunder.wav", A1), S("swish.wav", A1), S("whoosh.wav", A1), S("boom.wav", A1)
    bus = S("sfx_bus_pass.mp3", A1)
    paper, heart, riser = S("paper.wav", A2), S("heartbeat.wav", A2), S("riser.wav", A2)
    slow_crash = decode(os.path.join(A2, "crash.wav"), "asetrate=44100*0.55,aresample=44100")
    rewind, splash, steps, chalk, uopen = (S(x) for x in ("rewind.wav", "splash.wav", "steps.wav", "chalk.wav",
                                                          "umbrella_open.wav"))
    rev_whoosh = whoosh[::-1].copy()

    # hook: the mug falls in slow motion, smashes, freezes; lightning on the handle
    cr = c["crash"]
    place(mix, rev_whoosh, cr - len(rev_whoosh) / SR, -8)
    place(mix, slow_crash, cr, -1)
    place(mix, boom, cr, -3)
    place(mix, heart, cr + 0.5, -6)
    place(mix, thunder, c["no_idea"] + 0.05, -5)
    # recap: rewind, a swish on every cut
    place(mix, rewind, c["recap"] - 1.0, -7)
    for key in ("r2", "r3", "r4", "r5", "r6", "r7"):
        place(mix, swish, c[key] - 0.3, -15)
    place(mix, whoosh, c["now"] - 0.3, -10)
    # into the past: rewind, the stamp, the storm
    place(mix, rewind, c["ago"] - 0.95, -6)
    place(mix, boom, at("one year ago") - 0.05, -10)
    place(mix, thunder, end("one year ago") + 0.05, -6)
    place(mix, thunder, c["city"] + 0.5, -9)
    # bus 14 roars past and drenches him
    hit = at("didn't even stop") + 0.07
    place(mix, bus[int(1.4 * SR):], hit - 1.4, -3, length=3.0)
    place(mix, splash, hit - 0.05, -1)
    place(mix, boom, hit, -12)
    # someone holds an umbrella over him; she runs off laughing
    place(mix, uopen, held - 0.12, -8)
    place(mix, steps, at("ran off") - 0.1, -7)
    place(mix, thunder, c["ran"] + 1.2, -14)
    # the handle: "M."
    place(mix, swish, c["letter"] - 0.25, -14)
    place(mix, thunder, at("M") - 0.1, -13)
    # the time-lapse at the stop, the chalkboard
    span = (c["never_did"] - c["came"]) / 5
    for k in range(1, 5):
        place(mix, swish, c["came"] + k * span - 0.25, -16)
    t0, t1 = c["job"] + 0.15, c["waited"] - 0.55
    place(mix, chalk, t0, -10, length=t1 - t0 + 0.2)
    # this autumn: her, again
    place(mix, boom, c["months"], -15)
    place(mix, heart, c["there"] + 0.3, -11)
    place(mix, heart, at("the yellow scarf") + 0.1, -10)
    place(mix, heart, at("the yellow scarf") + 1.05, -13)
    # the twist
    tw = c["twist"]
    place(mix, riser, tw - 3.0, -8)
    place(mix, whoosh, tw - 0.15, -10)
    place(mix, boom, tw + 0.08, -4)
    place(mix, thunder, tw + 0.12, -15)
    place(mix, boom, at("hers") - 0.02, -11)
    # Maya's memory of the storm: thunder on the flashes
    place(mix, thunder, c["storm"], -9)
    place(mix, thunder, c["you"] - 0.1, -14)
    # the ticket: heartbeat, paper, low booms
    for k in range(6):
        place(mix, heart, c["didnt"] + 0.3 + k * 0.95, -9 - 1.5 * k)
    place(mix, paper, c["didnt"] + 0.15, -12)
    place(mix, paper, c["friday"] + 0.1, -11)
    place(mix, boom, c["friday"] + 0.05, -14)
    place(mix, boom, c["good"] + 0.05, -15)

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
