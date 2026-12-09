"""Audio mix for "The Snow Heart" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Ruth (the narrator) as recorded; Tom's three
           lines in the kitchen with a little of the room on them
  outside  a still winter night (soft wind, the hush of snow) in the yard,
           muffled from inside the car; the kitchen's fridge hum and wall
           clock; the clock in the lounge at night; the porch camera's
           electrical hum and hiss under the footage
  music    audio/score.wav, ducked under the voice
  sfx      the finger squeaking through the frost (the hook, the footage, the
           memories, Ruth's heart on his car), a swish and a thud for each of
           the hook's mornings and the counter, three alarm clocks and the
           hands that stop them, the newspaper, the manual's pages, the gift's
           lid, the coffee machine, the camera's chime, footsteps in the snow
           on the footage, the digital zoom, a deep hit on "It was Tom", the
           year cards, Tom's boots on the way to his car, the end card
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP (so the silences stay silent, and the
AAC encode stays under -1 dBTP).

usage: python3 tools/mix_snow.py toon_edit.py audio/mix.wav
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
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"
KITCHEN = "aecho=0.9:0.5:23|37:0.14|0.08,equalizer=f=200:t=q:w=1:g=1.5"


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2))
    FSFX, LSFX = os.path.join(FD, "audio", "sfx"), os.path.join(LR, "audio", "sfx")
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
        (KITCHEN, ("It's a good", 0), ("good scraper", 0)),
        (KITCHEN, ("Roads are", 0), ("Drive safe", 0)),
        (KITCHEN, ("You always", 0), ("my day", 0)),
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
    for (p0, k0), (p1, k1), g in ((("For thirty", 0), ("thirty years", 0), 2.0), (("It was Tom", 0), ("It was Tom", 0), 3.0),
                                  (("Best part", 0), ("my day", 0), 2.0), (("And for the first", 0), ("his car", 0), 2.5)):
        o0, o1 = at(p0, k0) - 0.05, end(p1, k1) + 0.15
        place_gain = env_from([(0, 1), (o0 - 0.05, 1), (o0, db(g)), (o1, db(g)), (o1 + 0.05, 1), (dur + 1, 1)], n)
        vox *= place_gain[:, None]
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))

    # ---- what each shot shows, sampled every 20 ms
    ts = np.arange(0, dur, 0.02)
    keys = ("night", "car", "kitchen", "clock", "cam")
    pts = {k: [] for k in keys}
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        st = sh.fn(t - sh.t0, t)
        rend = st["render"].__name__
        tod = st.get("tod", "morning")
        dark = tod in ("night", "blue")
        night = {"render_yard": 1.0 if dark else 0.6, "render_house": 0.8 if dark else 0.5,
                 "render_frost": 0.6, "render_lounge": 0.15, "render_cam": 0.0}.get(rend, 0.0)
        pts["night"].append((t, night))
        pts["car"].append((t, 1.0 if rend == "render_glass" else 0.0))
        pts["kitchen"].append((t, (1.0 if dark else 0.6) if rend == "render_kitchen" else 0.0))
        pts["clock"].append((t, {"render_kitchen": 0.7, "render_lounge": 1.0}.get(rend, 0.0)))
        pts["cam"].append((t, 1.0 if rend == "render_cam" else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.3)], n)

    night = loop_to(S("night.wav"), n)
    muffled = loop_to(decode(os.path.join(SFX, "night.wav"), "lowpass=f=700"), n)
    amb = night * (env["night"] * fade)[:, None] * db(-17)
    amb += muffled * env["car"][:, None] * db(-15)
    amb += loop_to(S("hum.wav"), n) * env["kitchen"][:, None] * db(-24)
    amb += loop_to(S("tick.wav"), n) * env["clock"][:, None] * db(-25)
    amb += loop_to(S("cam_hum.wav"), n) * env["cam"][:, None] * db(-21)
    mix += amb * (1 - 0.4 * np.clip(ve / 0.05, 0, 1))[:, None]      # the room steps back under a line

    # ---- music, ducked under the voice; and further where a line must cut through
    # (the hook, the alarm clocks, "It was Tom", "Thirty winters", the last line)
    wins = [(0.0, c["caught"]), (c["six"] - 0.1, c["waited"]), (c["finger"], c["thirtyq"]),
            (c["best"], c["five2"]), (c["sneak"], c["endcard"])]
    fp = [(0.0, 0.0)]
    for a_, b_ in wins:
        fp += [(max(a_ - 0.15, fp[-1][0] + 0.01), 0.0), (a_, 1.0), (b_, 1.0), (b_ + 0.15, 0.0)]
    focus = env_from(fp, n) * np.clip(ve / 0.05, 0, 1)
    extra = 1 - focus * (1 - db(-5.0))
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    depth = env_from([(0, 0.62), (c["endcard"], 0.62), (dur, 0.3)], n)
    duck = 1 - depth * np.clip(ve / 0.05, 0, 1)
    mix += mus * (duck * extra)[:, None] * db(-3.0)
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    squeak, squeak_s, crunch = S("squeak.wav"), S("squeak_s.wav"), S("crunch.wav")
    alarm, click, gurgle, mug, lid = S("alarm.wav"), S("click.wav"), S("gurgle.wav"), S("mug.wav"), S("lid.wav")
    chime, zoom, stamp = S("chime.wav"), S("zoom.wav"), S("stamp.wav")
    rustle, page, fabric = S("rustle.wav", FSFX), S("page.wav", FSFX), S("fabric.wav", FSFX)
    glint = S("glint.wav", LSFX)
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser = S("riser.wav", A2)

    def squeak_over(t0, t1, gain):
        """the finger rubbing through the frost from t0 to t1 (s)"""
        t = t0
        while t < t1 - 0.1:
            ln = min(2.3, t1 - t)
            place(fx, squeak, t, gain, length=ln)
            t += ln

    # hook: the finger, three mornings, the counter landing on #2,714
    squeak_over(0.05, c["every"] - 0.05, -14)
    third = (c["thirty"] - c["every"]) / 3
    for k in range(3):
        tc = c["every"] + k * third
        place(fx, swish, tc - 0.12, -17)
        place(fx, stamp, tc, -17)
    place(big, whoosh, c["thirty"] - 0.3, -18)
    place(big, stamp, c["thirty"] + 0.4, -14)
    place(big, boom, c["thirty"] + 0.38, -24)
    # the porch at dawn; the push-in on the heart
    place(fx, crunch, c["caught"] + 0.5, -20)
    place(fx, crunch, c["caught"] + 1.1, -22)
    place(fx, glint, c["wake"] - 0.6, -18)
    # three alarm clocks, and the hand that stops each one
    place(fx, alarm, c["wake"] + 0.02, -18, length=1.02)
    place(fx, click, c["wake"] + 1.04, -12)
    for k in ("six", "fivethirty"):
        place(fx, alarm, c[k] + 0.02, -19, length=0.74)
        place(fx, click, c[k] + 0.78, -12)
    # "Already there." - a thud each time
    place(big, stamp, c["there1"] + 0.02, -14)
    place(big, stamp, c["there2"] + 0.02, -13)
    place(fx, swish, c["there1"] - 0.12, -19)
    place(fx, swish, c["there2"] - 0.12, -18)
    # she waits up; falls asleep; wakes under a blanket
    place(fx, fabric, c["wasit"] + 0.15, -16)
    place(fx, glint, at("there it was") + 0.05, -15)
    # Tom
    place(big, stamp, at("Tom") + 0.05, -17)
    place(fx, rustle, c["practical"] + 0.15, -14)
    place(fx, page, c["manuals"] + 0.7, -15)
    place(fx, page, c["manuals"] + 1.35, -18)
    place(fx, lid, at("anniversary") + 0.3, -12)
    # the clues: the coffee machine, the mug
    place(fx, gurgle, c["coffee"] + 0.02, -14)
    place(fx, mug, c["roads"] + 0.35, -15)
    # the porch camera
    place(fx, click, c["porch"] + 0.85, -14)
    place(fx, chime, c["porch"] + 0.95, -14)
    # 05:00: footsteps in the snow on the footage, muffled; the zooms
    walk_end = c["drew"] - 0.1
    t = c["robe"] + 0.25
    i = 0
    cam_crunch = decode(os.path.join(SFX, "crunch.wav"), "lowpass=f=2500,highpass=f=300")
    while t < walk_end:
        place(fx, cam_crunch, t, -16 - (i % 2) * 2)
        t += 1 / 1.7
        i += 1
    place(fx, zoom, c["drew"] - 0.05, -14)
    place(fx, squeak_s, c["drew"] + 0.5, -22)
    # "With one finger." - the squeak through the glass, close
    squeak_over(c["finger"] + 0.02, c["wastom"] - 0.05, -13)
    # "It was Tom." - he turns, the camera zooms on his face: a hit
    for j in range(2):
        place(fx, cam_crunch, c["wastom"] + 0.2 + j / 1.7, -18)
    place(fx, riser, c["reveal"] - 1.3, -18)
    place(big, zoom, c["reveal"] - 0.4, -15)
    place(big, boom, c["reveal"] + 0.12, -18)
    place(big, stamp, c["reveal"] + 0.14, -15)
    # "Boring, practical Tom." - the newspaper; lowered on "You always smile"
    place(fx, rustle, c["boring"] + 0.75, -15)
    place(fx, rustle, c["smile"] + 0.05, -15)
    # thirty winters: a swish and a thud on each year card, a squeak each time
    place(big, whoosh, c["winters"] - 0.3, -23)
    for k in ("winters", "five2", "y2016"):
        place(fx, swish, c[k] - 0.12, -18)
        place(fx, stamp, c[k] + 0.02, -15)
        place(fx, squeak_s, c[k] + 0.2, -19)
    place(fx, stamp, c["word"] + 0.02, -16)
    place(fx, mug, c["word"] + 0.9, -18)
    # 4:30: her hand stops the alarm before it can ring
    place(fx, click, c["alarm"] + 1.15, -12)
    # Ruth's heart on his car
    squeak_over(c["sneak"] + 0.05, c["first"] - 0.05, -14)
    # Tom walks out to his car
    t = c["first"] + 0.15
    while t < c["first"] + 1.9:
        place(fx, crunch, t, -15)
        t += 1 / 1.7
    place(big, glint, c["hisheart"] + 0.1, -18)
    place(fx, glint, c["hisheart"] + 1.4, -19)
    # the end card
    place(big, whoosh, c["endcard"] - 0.25, -18)
    place(fx, glint, c["endcard"] + 0.3, -18)

    mix += fx * ((1 - 0.7 * np.clip(ve / 0.04, 0, 1)) * extra)[:, None]
    mix += big * ((1 - 0.35 * np.clip(ve / 0.04, 0, 1)) * extra)[:, None]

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
