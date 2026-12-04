"""Part 5 (finale) audio mix (numpy), every level and effect placed from the edit.

  voice    part5/audio/voiceover.wav (Leo + Maya): EQ + compression; her dad's
           line from Part 4 ("Keep it dry for me, kiddo.") comes back after
           "M...", far away, through a memory filter and a long echo
  PA       Part 4's Friday announcement, heard again from Leo's side of the
           platform: a tannoy in a big hall, low and ducked under him
  rain     Part 1's rain loop, following each shot's rain amount; quieter under
           the station canopy; once the umbrella comes over her, the open rain
           drops and Part 3's rain-on-the-umbrella patter takes over; it all
           fades out with the last rain, and the birds come back
  station  the tiled hall, the 07:40 idling, then pulling out
  music    part5/audio/score_part5.wav, ducked under the voice
  sfx      the train leaving in the hook, rewinds and swishes in the recap, the
           note's paper, the suitcase, the station clock, her running steps,
           the door chime, the ticket ripping, the doors, bus 14 pulling up and
           leaving, the umbrella coming over her
then a two-pass loudness normalisation to -14 LUFS / -1.5 dBTP.

usage: python3 tools/mix_part5.py part5/toon_edit.py part5/audio/mix_part5.wav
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
from mix_part4 import TANNOY  # noqa: E402

# her dad, a year ago, from far away: thin, soft, with a long echo
MEMORY = ("highpass=f=260,lowpass=f=3600,equalizer=f=1200:t=q:w=1:g=3,"
          "aecho=0.8:0.6:140|290|470:0.35|0.22|0.12,afade=t=in:d=0.15")


def main(edit_path, out_path):
    import compose_part5 as CP
    c, ns = CP.load_cues(edit_path)
    edit = ns["build"]()
    P4C = ns["P4C"]
    here = os.path.dirname(os.path.abspath(edit_path))
    A = os.path.join(here, "audio")
    A1, A2, A3, A4 = (os.path.join(here, "..", f"part{k}", "audio") for k in (1, 2, 3, 4))
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)

    # ---- voice (+ her dad's line from Part 4, which the music ducks under too)
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,"
                                                 "acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB")
    vox[: min(n, len(v))] = v[:n]
    dad = decode(os.path.join(A4, "voiceover.wav"),
                 "atrim=26.22:28.45,asetpts=PTS-STARTPTS,highpass=f=85,"
                 "acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB," + MEMORY)
    place(vox, dad, c["dad"], -3.5, fade_out=0.6)
    ve = follower(vox.mean(axis=1))

    # ---- per-shot automation sampled from the edit
    ts = np.arange(0, dur, 0.02)
    rain_pts, inside_pts, past_pts, hall_pts, idle_pts, mem_pts = [], [], [], [], [], []
    flashes = []
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        st = sh.fn(t - sh.t0, t)
        kind, light, grade = st.get("set", "stop"), st.get("light"), st.get("grade")
        inside = kind == "cafe" or (kind == "note" and light == "cafe")
        hall = kind in ("station", "tracks", "insert") or (kind == "note" and light == "night" and grade == "past")
        r = st.get("rain", 1.0) + 0.5 * st.get("rain_front", 0.0)
        if inside:
            r = max(r, 0.9)
        if kind == "insert":
            r = 1.0                        # the ticket, on the platform
        if sh.label == "keep it dry":
            r = 1.4                        # the handle insert, still under the umbrella in the rain
        if kind in ("station", "insert"):
            r *= 0.75                      # under the canopy
        if grade == "memory":
            r *= 0.55
        tr = st.get("train") if kind == "station" else None
        idle = 1.0 if isinstance(tr, dict) and tr.get("speed", 0) == 0 else 0.0
        if kind == "insert":
            idle = 1.0
        rain_pts.append((t, min(r, 1.6)))
        inside_pts.append((t, 1.0 if inside else 0.0))
        past_pts.append((t, 1.0 if grade == "past" else 0.0))
        hall_pts.append((t, 1.0 if hall else 0.0))
        idle_pts.append((t, idle))
        mem_pts.append((t, 1.0 if grade == "memory" else 0.0))
        flashes.append(st.get("lightning", 0.0) or 0.0)
    sm = lambda pts, w=8: [(t, float(np.mean([p[1] for p in pts[max(0, i - w): i + w + 1]])))  # noqa: E731
                           for i, (t, _) in enumerate(pts)]
    rain_env = env_from(sm(rain_pts), n)
    inside_env = env_from(sm(inside_pts), n)
    past_env = env_from(sm(past_pts), n)
    hall_env = env_from(sm(hall_pts, 4), n)
    idle_env = env_from(sm(idle_pts, 4), n)
    mem_env = env_from(sm(mem_pts, 4), n)
    held = c["held"]
    under = env_from([(0, 0), (held, 0), (held + 0.35, 1), (dur, 1)], n)
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.35)], n)

    rain = loop_to(decode(os.path.join(A1, "sfx_rain_loop.mp3")), n)
    muff = loop_to(decode(os.path.join(A1, "sfx_rain_loop.mp3"), "lowpass=f=520,lowpass=f=520"), n)
    nylon = loop_to(decode(os.path.join(A3, "rain_umbrella.wav")), n)
    g = (rain_env / 1.2)[:, None] * fade[:, None]
    open_g = (1 - 0.55 * under)[:, None]
    mix += rain * g * (1 - inside_env[:, None]) * open_g * db(-5)
    mix += muff * g * inside_env[:, None] * db(-3)
    mix += nylon * g * under[:, None] * db(-9)

    # the station: tiled hall + the 07:40 idling at the platform; the projector under the flashbacks
    mix += loop_to(decode(os.path.join(A4, "station_amb.wav")), n) * (hall_env * fade)[:, None] * \
        (1 - 0.4 * mem_env)[:, None] * db(-17)
    mix += loop_to(decode(os.path.join(A4, "train_hum.wav")), n) * (idle_env * hall_env)[:, None] * \
        (1 - 0.5 * mem_env)[:, None] * db(-15)
    mix += loop_to(decode(os.path.join(A3, "projector.wav")), n) * past_env[:, None] * db(-23)

    # ---- Part 4's Friday announcement, from Leo's side of the platform
    pa = np.zeros((n, 2), np.float32)
    S = lambda name, d=A: decode(os.path.join(d, name))  # noqa: E731
    friday = decode(os.path.join(A4, "announce", "friday", "voiceover.wav"), TANNOY)
    place(pa, S("pa_chime.wav", A4), c["clock"] + 0.9, -5)
    place(pa, friday, c["clock"] + 1.8, 0, fade_out=0.8, length=c["see"] - c["clock"] - 1.6)
    mix += pa * (1 - 0.45 * np.clip(ve / 0.05, 0, 1))[:, None] * db(-9)

    # ---- music, ducked under the voice (deeper where the score is busiest)
    mus = decode(os.path.join(A, "score_part5.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    depth = env_from([(0, 0.62), (c["because"], 0.62), (c["because"] + 0.3, 0.78), (c["recap"] + 0.4, 0.62),
                      (c["anyway"], 0.62), (c["anyway"] + 0.2, 0.72), (c["clock"] + 0.3, 0.62),
                      (c["heard"], 0.62), (c["heard"] + 0.2, 0.72), (c["see"], 0.72), (c["see"] + 0.2, 0.62),
                      (c["tore"] - 0.2, 0.62), (c["tore"], 0.76), (c["ran"], 0.76), (c["ran"] + 0.3, 0.62),
                      (c["stood"], 0.62), (c["stood"] + 0.3, 0.72), (c["stopped"], 0.76), (c["stopped"] + 0.5, 0.6),
                      (c["every"] - 0.2, 0.6), (c["every"], 0.72), (c["endcard"], 0.72), (dur, 0.5)], n)
    duck = 1 - depth * np.clip(ve / 0.05, 0, 1)
    mix += mus * duck[:, None] * db(1.5)
    mix += vox

    # ---- sound effects on the cues; the long/busy ones go on a bus that dips under the voice
    fx = np.zeros((n, 2), np.float32)
    thunder, swish, whoosh, boom = S("thunder.wav", A1), S("swish.wav", A1), S("whoosh.wav", A1), S("boom.wav", A1)
    buspass = S("sfx_bus_pass.mp3", A1)
    paper, heart, riser = S("paper.wav", A2), S("heartbeat.wav", A2), S("riser.wav", A2)
    rewind, steps = S("rewind.wav", A3), S("steps.wav", A3)
    depart, dchime, dclose = S("train_depart.wav", A4), S("door_chime.wav", A4), S("doors_close.wav", A4)
    tick, clunk, run, drop = S("clock_tick.wav", A4), S("clock_clunk.wav", A4), S("run_tiles.wav", A4), \
        S("drop.wav", A4)
    rip, case, brake, birds = S("ticket_rip.wav"), S("suitcase_roll.wav"), S("air_brake.wav"), S("birds.wav")

    # thunder after every lightning flash in the picture (one per storm burst)
    last = -9.0
    for i in range(1, len(ts)):
        if flashes[i] > 0.45 and flashes[i - 1] <= 0.45 and ts[i] - last > 2.5:
            last = ts[i]
            place(fx, thunder, ts[i] + 0.12, -9 if past_pts[i][1] else -12)

    # ---- hook: the 07:40 is already pulling out (Part 4's last seconds); the reveal
    off = ns["H_TP0"] - (P4C["go"] - 0.2)
    place(fx, depart[int(off * SR):], 0.0, -14, fade_out=1.5, length=c["recap"] + 0.2)
    place(mix, riser, at("right behind her") + 0.15 - 2.0, -15)
    place(mix, boom, at("right behind her") + 0.15, -7)
    place(mix, heart, at("right behind her") + 0.7, -11)

    # ---- recap: rewind, a swish on every cut
    place(fx, rewind, c["recap"] - 0.75, -8, length=0.9)
    for key in ("r_left", "r_hers", "r_gave", "r_dad", "r_never", "r_today", "r_s14"):
        place(mix, swish, c[key] - 0.3, -15)
    place(fx, depart[int(2.6 * SR):], c["r_never"] - 0.5, -14, fade_out=1.0, length=c["r_today"] - c["r_never"] + 0.4)
    place(mix, paper, at("I had a ticket") + 0.3, -14)
    place(mix, boom, at("Seat fourteen", 1) - 0.02, -8)
    place(fx, depart[int(1.0 * SR):], c["r_s14"], -15, fade_out=0.8, length=c["fifty"] - c["r_s14"])

    # ---- dawn: the note, the M, the suitcase
    place(mix, boom, at("Six fifty") - 0.02, -12)
    place(mix, paper, c["note"] + 0.25, -10)
    place(mix, paper, c["dont"] + 0.1, -15)
    place(mix, drop, at("M") + 0.35, -14)
    place(fx, case, c["anyway"] + 0.25, -9)
    place(fx, steps, c["anyway"] + 0.2, -15, length=2.5)

    # ---- 07:38: the station clock; the announcement (above); her running steps
    place(mix, tick, c["clock"] - 0.05, -16)
    place(mix, clunk, c["clock"] + 0.45, -6)
    place(mix, heart, c["almost"] + 0.4, -12)
    place(fx, run, at("running") - 0.3, -12)
    place(mix, swish, c["scarf"] + 0.25, -9)
    place(fx, run, c["scarf"] + 0.15, -9)
    # the tear, the door chime, the doors
    place(fx, dchime, c["shut"] - 2.09, -12)
    place(mix, rip, c["tear"] - 0.02, -9)
    place(fx, dclose, c["shut"] - 0.75, -2)
    place(mix, boom, c["shut"], -8)
    # the 07:40 leaves without him: it starts to move 0.3 s into "three steps"
    go = c["steps"] + 0.3
    place(fx, depart, go - 0.2, -10, fade_out=0.8, length=c["year"] - go + 0.5)
    place(mix, heart, at("say a word") + 0.1, -12)
    place(fx, run, c["ran"] + 0.12, -9)
    # "Just like a year ago." - Part 3: she runs off in the storm
    place(fx, rewind, c["year"] - 0.6, -12, length=0.7)
    place(fx, steps, c["year"] + 0.1, -9)
    place(mix, swish, c["knew"] - 0.2, -14)

    # ---- the bus stop
    place(fx, steps, c["back"] + 0.1, -11, length=2.4)
    place(mix, boom, at("no umbrella") - 0.02, -12)
    t_in, t_out = c["bus"] - 0.3, at("didn't get on") + 0.45
    place(fx, buspass, t_in + 1.1 - 2.6, -7, fade_out=0.5, length=2.9)
    place(fx, brake, t_in + 0.6, -8)
    place(fx, dclose, t_out - 1.2, -16)
    place(fx, buspass[int(2.3 * SR):], t_out + 0.1, -8, fade_out=0.8)
    place(mix, boom, at("I didn't get on") - 0.02, -13)
    place(fx, rewind, c["like"] - 0.6, -13, length=0.7)

    # ---- the umbrella
    place(mix, swish, held - 0.25, -11)
    place(mix, riser, held - 2.2, -17)
    place(mix, heart, at("It's you") + 0.15, -12)
    place(mix, heart, at("It's you") + 0.95, -15)
    place(mix, drop, at("M", 1) + 0.25, -15)
    # the rain stops; the birds come back
    place(mix, birds, c["this"] + 2.0, -14, fade_out=1.5, length=dur - c["this"] - 2.0)
    place(mix, whoosh, c["endcard"] - 0.25, -16)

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
