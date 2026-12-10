"""Audio mix for "The Last Bus" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Sam (the narrator) as recorded; the two notes
           read with a little air round them (an inner voice); the driver's
           "Well? Go on, son." with the bus's small metal room on it
  places   inside the bus: the engine's throb, the road, rain on the roof
           (the rain closer at the window); the street: rain, and the bus
           ticking over at the stop; his room and hers: the rain outside,
           muffled, and the room's hush
  music    audio/score.wav, ducked under the voice
  sfx      paper rustling in his hands, the bus going by, the doors' hiss,
           her footsteps on the wet pavement, pages, a thud for each counter
           and card, the finger squeaking stars on the fogged glass, the
           phone buzzing, a marker circling the 15th, the pen, eleven
           crumpled tries, the STOP button and its bell, the note pressed
           into his hand and unfolded, a hit on "It was my note", the door
           beeps, the jump and the splash, the bus pulling away, a glint for
           the driver's wink, the bus pulling in a year later, her suitcase,
           the doodle on the glass, the bus driving off at the end
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_bus.py toon_edit.py audio/mix.wav
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UG = os.path.join(HERE, "..", "..", "umbrella-girl")
FD = os.path.join(HERE, "..", "..", "first-date")
LR = os.path.join(HERE, "..", "..", "lost-ring")
PPL = os.path.join(HERE, "..", "..", "paper-planes")
SH = os.path.join(HERE, "..", "..", "snow-heart")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"
NOTE = "aecho=0.85:0.55:45|80:0.16|0.09,equalizer=f=250:t=q:w=1:g=-1.5"
BUSROOM = "aecho=0.9:0.5:17|29:0.15|0.09,equalizer=f=180:t=q:w=1:g=1.5"

# where each shot is
PLACE = {
    "bus": ("h_hands", "h_bus", "s_third", "s_window", "s_book", "s_sat", "fn", "s_never", "s_noticed",
            "s_goodnight", "s_stop", "s_hands", "s_stood", "s_turned", "s_pressed", "s_hi2", "s_compare", "s_well",
            "s_goon", "s_turns", "s_now"),
    "glass": ("s_stars", "s_samerow"),
    "street": ("s_seven", "s_eleven", "s_every", "s_gotoff", "s_doors", "s_jumped", "s_waiting", "s_enough",
               "s_year", "s_sodid", "s_end"),
    "room": ("s_job", "s_city", "s_tomorrow", "s_wrote", "s_hi1", "s_tries", "s_hers", "s_moved"),
}


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2, A3, A5 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2, 3, 5))
    FSFX, LSFX = os.path.join(FD, "audio", "sfx"), os.path.join(LR, "audio", "sfx")
    PSFX, SSFX = os.path.join(PPL, "audio", "sfx"), os.path.join(SH, "audio", "sfx")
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
        (NOTE, ("Hi", 0), ("for seven months", 1)),
        (NOTE, ("Hi", 1), ("for seven months", 2)),
        (BUSROOM, ("Well", 0), ("son", 0)),
    ]
    for filt, (p0, k0), (p1, k1) in lines:
        o0, o1 = at(p0, k0) - 0.1, end(p1, k1) + 0.35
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
    for (p0, k0), (p1, k1), g in ((("I had", 0), ("tell her", 0), 2.0), (("It was my note", 0), ("word for word", 0), 2.0),
                                  (("Took you", 0), ("long enough", 0), 1.5), (("Now we", 0), ("same row", 0), 2.0),
                                  (("Hi", 0), ("for seven months", 1), 2.0), (("Hi", 1), ("for seven months", 2), 2.5),
                                  (("She was waiting", 0), ("streetlight", 0), 1.5)):
        o0, o1 = at(p0, k0) - 0.05, end(p1, k1) + 0.15
        g_env = env_from([(0, 1), (o0 - 0.05, 1), (o0, db(g)), (o1, db(g)), (o1 + 0.05, 1), (dur + 1, 1)], n)
        vox *= g_env[:, None]
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))

    # ---- where each shot is, sampled every 20 ms
    where = {}
    for k_, names in PLACE.items():
        for nm in names:
            where[nm] = k_
    ts = np.arange(0, dur, 0.02)
    keys = ("bus", "glass", "street", "room", "idle")
    pts = {k: [] for k in keys}
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        pl = where.get(sh.fn.__name__, "bus")
        for k_ in ("bus", "glass", "street", "room"):
            pts[k_].append((t, 1.0 if pl == k_ else 0.0))
        # the bus standing at a stop, heard from the street
        st = sh.fn(t - sh.t0, t)
        bus = st.get("bus") if pl == "street" else None
        standing = bus is not None and not bus.get("travel")
        pts["idle"].append((t, 1.0 if standing else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.25)], n)
    # the bus waits at Willow Lane while he reads her note: the engine idling
    idle_in = env_from([(0, 0), (c["hi2"] - 0.1, 0), (c["hi2"], 1), (c["goon"] + 1.6, 1), (c["goon"] + 1.8, 0),
                        (dur, 0)], n)

    rain = loop_to(S("rain.wav"), n)
    rain_m = loop_to(decode(os.path.join(SFX, "rain.wav"), "lowpass=f=900"), n)
    bus_int = loop_to(S("bus_int.wav"), n)
    bus_idle = loop_to(decode(os.path.join(SFX, "bus_int.wav"), "lowpass=f=260"), n)
    idle = loop_to(S("idle.wav"), n)
    amb = bus_int * (env["bus"] * (1 - idle_in) + env["glass"] * 0.8)[:, None] * db(-22)
    amb += bus_idle * (env["bus"] * idle_in)[:, None] * db(-22)
    amb += rain_m * (env["bus"] * 0.7 + env["glass"] * 1.2)[:, None] * db(-24)
    amb += rain * (env["street"] * fade)[:, None] * db(-19)
    amb += idle * (env["idle"] * fade)[:, None] * db(-21)
    amb += rain_m * env["room"][:, None] * db(-25)
    amb += loop_to(S("room.wav", FSFX), n) * env["room"][:, None] * db(-28)
    amb_out = amb * (1 - 0.62 * np.clip(ve / 0.05, 0, 1))[:, None]
    mix += amb_out      # the place steps back under a line

    # ---- music, ducked under the voice; and further where a line must cut through
    # (the hook, the two notes, "It was my note", "Took you long enough", the last line)
    wins = [(0.0, c["seven"], 5), (c["nights"], c["never"], 4), (c["hi1"], c["tries"], 8), (c["stood"], c["pressed"], 7),
            (c["hi2"], c["mynote"], 8), (c["mynote"], c["doors"], 7), (c["doors"], c["well"], 6),
            (c["well"], c["waiting"], 8), (c["enough"], c["hers"], 5), (c["now"], c["endcard"], 5)]
    fp = [(0.0, 0.0)]
    for a_, b_, d_ in wins:
        fp += [(max(a_ - 0.15, fp[-1][0] + 0.01), 0.0), (a_, d_), (b_, d_), (b_ + 0.15, 0.0)]
    focus_db = env_from(fp, n) * np.clip(ve / 0.05, 0, 1)
    extra = db(-focus_db)
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    depth = env_from([(0, 0.7), (c["endcard"], 0.7), (dur, 0.3)], n)
    duck = 1 - depth * np.clip(ve / 0.05, 0, 1)
    mus_out = mus * (duck * extra)[:, None] * db(-6.0)
    mix += mus_out
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    ding, press, crumple, toss = S("ding.wav"), S("press.wav"), S("crumple.wav"), S("toss.wav")
    buzz, beeps, hiss, thunk = S("buzz.wav"), S("beeps.wav"), S("hiss.wav"), S("thunk.wav")
    pull, pss, wstep, land = S("pull_away.wav"), S("pass.wav"), S("wetstep.wav"), S("land.wav")
    rustle, page, fabric, pen = S("rustle.wav", FSFX), S("page.wav", FSFX), S("fabric.wav", FSFX), S("pen.wav", FSFX)
    stamp, squeak, squeak_s, click = S("stamp.wav", SSFX), S("squeak.wav", SSFX), S("squeak_s.wav", SSFX), \
        S("click.wav", SSFX)
    unfold = S("paper_unfold.wav", PSFX)
    glint = S("glint.wav", LSFX)
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser = S("riser.wav", A2)
    brake, case = decode(os.path.join(A5, "air_brake.wav")), decode(os.path.join(A5, "suitcase_roll.wav"))

    def squeak_over(t0, t1, gain):
        t = t0
        while t < t1 - 0.1:
            ln = min(2.3, t1 - t)
            place(fx, squeak, t, gain, length=ln)
            t += ln

    def steps(t0, t1, rate, gain, alt=2.0):
        t, i = t0, 0
        while t < t1:
            place(fx, wstep, t, gain - (i % 2) * alt)
            t += 1 / rate
            i += 1

    # hook: the note shaking in his hands; into the bus
    place(fx, rustle, 0.1, -17)
    place(fx, swish, 1.15 - 0.15, -20)
    # the last bus going by; 11:40; she gets on at the library
    place(big, whoosh, c["seven"] - 0.3, -20)
    place(fx, pss, c["seven"] + 0.1, -26)
    place(fx, stamp, c["eleven"] + 0.05, -17)
    place(fx, hiss, c["every"] + 0.0, -16)
    steps(c["every"] + 0.35, c["every"] + 2.1, 1.6, -22)
    place(fx, wstep, c["every"] + 2.15, -16)
    place(fx, page, c["third"] + 0.3, -19)
    place(fx, stamp, c["third"] + 0.05, -18)
    place(fx, stamp, c["sat"] + 0.05, -18)
    place(fx, page, c["book"] + 0.6, -25)
    # the montage: a swish on each night; the counter lands on 212
    q = (c["never"] - c["nights"]) / 4
    for k in range(4):
        place(fx, swish, c["nights"] + k * q - 0.1, -20)
    tn_ = max(c["never"] - 0.2, end("nights", 0) + 0.02)
    place(big, stamp, tn_, -15)
    place(big, boom, tn_ - 0.02, -27)
    # stars on the fogged window: the finger squeaking through
    squeak_over(c["stars"] + 0.25, c["stars"] + 1.95, -19)
    place(fx, squeak_s, c["stars"] - 0.05, -20)
    # the job: the phone buzzing, accepted
    place(fx, buzz, c["job"] + 0.02, -18)
    place(fx, click, c["job"] + 0.55, -13)
    # moving day: the marker circling the 15th, "1 NIGHT LEFT"
    place(fx, pen, c["tomorrow"] + 0.35, -27, length=0.6)
    place(fx, stamp, c["tomorrow"] + 0.72, -19)
    place(fx, boom, c["tomorrow"] + 0.7, -26)
    # writing the note
    place(fx, pen, c["wrote"] + 0.3, -21, length=1.2)
    t = c["hi1"] + 0.1
    while t < c["tries"] - 0.2:
        place(fx, pen, t, -27, length=min(2.4, c["tries"] - 0.2 - t))
        t += 2.4
    # eleven tries: crumple, toss
    for i in range(11):
        tb = c["tries"] + 0.12 * i
        if i % 3 == 0:
            place(fx, crumple, tb - 0.2, -17 - (i % 2) * 2, length=0.5)
        place(fx, toss, tb + 0.3, -16 - (i % 3) * 2)
    place(big, stamp, c["stop"] - 0.3, -15)
    # her stop: the button, the bell
    td_ = max(c["reqd"], end("next", 0) + 0.03)
    place(fx, press, td_ - 0.06, -12)
    place(big, ding, td_, -13)
    # his hands; he stands; she turns round
    place(fx, rustle, c["hands"] + 0.1, -16)
    place(fx, fabric, c["stood"] + 0.05, -15)
    place(fx, wstep, c["stood"] + 0.6, -22)
    place(fx, swish, c["turn"] - 0.1, -22)
    place(fx, fabric, c["turn"] - 0.05, -18)
    # the note pressed into his hand; she gets off
    place(fx, rustle, c["pressed"] + 0.55, -15, length=0.8)
    place(fx, hiss, c["gotoff"] - 0.25, -17)
    steps(c["gotoff"] + 0.05, c["gotoff"] + 1.2, 1.7, -25)
    # her note: unfolded; the hit
    place(fx, unfold, c["hi2"] + 0.0, -12)
    place(fx, riser, c["reveal"] - 1.3, -19)
    place(big, boom, c["reveal"] + 0.02, -17)
    place(big, stamp, c["reveal"] + 0.04, -15)
    place(big, stamp, c["almost"] + 0.12, -16)
    # the doors closing: beeps, then the hiss
    place(fx, beeps, c["doors"] + 0.05, -19)
    place(fx, hiss, c["doors"] + 0.35, -22)
    # the jump: a whoosh, the landing in a puddle; behind him the doors shut and the bus goes
    place(fx, whoosh, c["leap"] - 0.25, -22)
    place(big, land, max(c["jumped"] + 0.76, end("jumped", 0) + 0.03), -13)
    place(fx, hiss, c["jumped"] + 0.9, -17)
    place(fx, thunk, c["jumped"] + 1.3, -16)
    place(fx, pull, c["jumped"] + 1.1, -14)
    # he walks to her under the streetlight
    steps(c["waiting"] + 0.1, c["waiting"] + 1.8, 1.5, -27)
    # TRY #12 - her room, her balls of paper
    place(fx, crumple, c["hers"] + 0.05, -23, length=0.5)
    place(fx, stamp, c["hers"] + 0.47, -20)
    # the wink
    place(big, glint, c["wink"] - 0.02, -14)
    # a year later: the bus pulls in; the doors; her suitcase
    place(big, whoosh, c["year"] - 0.3, -21)
    place(fx, pss, c["year"] - 0.8, -22, length=2.0)
    place(fx, brake, c["year"] + 0.55, -20)
    place(fx, stamp, c["year"] + 0.07, -18)
    place(fx, hiss, c["sodid"] - 0.05, -17)
    place(fx, case, c["sodid"] + 0.35, -15, length=1.4)
    # now: the same row; the doodle on the glass
    place(fx, swish, c["now"] - 0.12, -20)
    squeak_over(c["samerow"] + 0.15, c["samerow"] + 1.45, -16)
    # the end: the bus drives off into the rain
    place(big, whoosh, c["endcard"] - 0.25, -19)
    place(fx, pull, c["endcard"] - 0.1, -15)
    place(fx, glint, c["endcard"] + 0.3, -19)

    mix += fx * ((1 - 0.7 * np.clip(ve / 0.04, 0, 1)) * extra)[:, None]
    mix += big * ((1 - 0.35 * np.clip(ve / 0.04, 0, 1)) * extra)[:, None]

    if os.environ.get("STEMS"):          # for checking the voice stays on top
        np.save(os.environ["STEMS"] + "_vox.npy", vox[: int(dur * SR)])
        np.save(os.environ["STEMS"] + "_bed.npy", (mix - vox)[: int(dur * SR)])
        np.save(os.environ["STEMS"] + "_amb.npy", amb_out[: int(dur * SR)])
        np.save(os.environ["STEMS"] + "_mus.npy", mus_out[: int(dur * SR)])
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
