"""Audio mix for "The Night Shift Notes" (numpy); every level and effect is
placed from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Mia (the narrator) as recorded; the notes,
           read in his voice or hers, with a little air round them (a voice in
           her head)
  places   the locker room: the strip lights' hum and the vents, the ward
           murmuring beyond the wall by day; the ward by day and by night;
           inside the locker (the room, muffled); the close-ups: a quiet room;
           outside the hospital in the morning: birds; their kitchen: the
           fridge, birds through the window
  music    audio/score.wav, ducked under the voice
  sfx      a thud for each card; his trainers going out and hers coming in,
           the swing door, the clock spinning twenty minutes on; the locker's
           latch and hinge; the sticky notes, pressed on and peeled off; her
           pen writing back; the notes piling up on the door; the granola
           wrapper; a paper cup; the clementines set down; "Rough." pressed
           hard into the pad; the clock waiting at 7:12; the code alarm, her
           running out; the 364 notes; the last locker door from inside; a
           heartbeat when she looks up; the reveal; the DAY SHIFT sticker
           slapped on; his magnet sliding across the rota; the automatic
           doors; a magnet on the fridge; the lights going off at the end
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_night.py toon_edit.py audio/mix.wav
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
SH = os.path.join(HERE, "..", "..", "snow-heart")
LB = os.path.join(HERE, "..", "..", "last-bus")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"
NOTE = "aecho=0.85:0.55:45|80:0.16|0.09,equalizer=f=250:t=q:w=1:g=-1.5"

# where each shot is
PLACE = {
    "lockers": ("h_split", "s_missed", "s_locker", "s_shelves", "s_sticky", "s_notes", "s_snacks", "s_coffee",
                "s_clem", "s_worst", "s_morning", "s_face", "s_late", "s_code", "s_gone", "s_there", "s_coffees",
                "s_swapped", "s_meet", "s_hi", "s_taller", "s_end"),
    "ward": ("s_days", "s_nights"),
    "close": ("h_collage", "s_n1", "s_wrote", "s_h1", "s_every", "s_jokes", "s_rough", "s_proud", "s_hand", "s_364",
              "s_lookup", "s_badge"),
    "pov": ("s_one", "s_eyes"),
    "outside": ("s_now",),
    "kitchen": ("s_fridge",),
}
DAYLIGHT = {"day": 1.0, "morning": 1.0, "dawn": 0.3, "evening": 0.5, "night": 0.0}


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2, A4, A5 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2, 4, 5))
    FSFX, LSFX, SSFX = os.path.join(FD, "audio", "sfx"), os.path.join(LR, "audio", "sfx"), os.path.join(SH, "audio",
                                                                                                         "sfx")
    BSFX = os.path.join(LB, "audio", "sfx")
    at, end, notes_at = ns["at"], ns["end"], ns["notes_at"]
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
        (NOTE, ("Sorry", 0), ("Night guy", 0)),
        (NOTE, ("Keep it", 0), ("Day girl", 0)),
        (NOTE, ("You did", 0), ("proud of you", 0)),
        (NOTE, ("Look up", 0), ("Look up", 0)),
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
    # (the notes get back the level the echo takes off them, and a little more)
    for (p0, k0), (p1, k1), g in ((("We shared", 0), ("never met", 0), 2.0), (("Sorry", 0), ("Night guy", 0), 7.0),
                                  (("Keep it", 0), ("Day girl", 0), 7.0), (("You did", 0), ("proud of you", 0), 7.0),
                                  (("Look up", 0), ("Look up", 0), 8.0), (("He was standing", 0), ("right there", 0), 1.5),
                                  (("He'd swapped", 0), ("meet me", 0), 2.0), (("Hi", 0), ("night guy", 1), 1.5),
                                  (("You're taller", 0), ("your handwriting", 0), 1.5),
                                  (("and we still", 0), ("our fridge", 0), 2.0)):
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
    keys = tuple(PLACE) + ("daylight",)
    pts = {k: [] for k in keys}
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        pl = where.get(sh.fn.__name__, "close")
        for k_ in PLACE:
            pts[k_].append((t, 1.0 if pl == k_ else 0.0))
        st = sh.fn(t - sh.t0, t)
        pts["daylight"].append((t, DAYLIGHT.get(st.get("tod"), 0.5)))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}
    day = env["daylight"]
    fade = env_from([(0, 1), (c["endcard"] + 0.5, 1), (dur, 0.3)], n)

    lockers = loop_to(S("lockers.wav"), n)
    lockers_m = loop_to(decode(os.path.join(SFX, "lockers.wav"), "lowpass=f=700"), n)
    ward = loop_to(S("ward.wav"), n)
    ward_far = loop_to(decode(os.path.join(SFX, "ward.wav"), "lowpass=f=1100"), n)
    ward_n = loop_to(S("ward_night.wav"), n)
    birds = loop_to(S("birds.wav", A5), n)
    birds_m = loop_to(decode(os.path.join(A5, "birds.wav"), "lowpass=f=2500"), n)
    room = loop_to(S("room.wav", FSFX), n)
    fridge = loop_to(S("fridge.wav"), n)
    amb = lockers * (env["lockers"] * (0.75 + 0.3 * (1 - day)) * fade)[:, None] * db(-25)
    amb += ward_far * (env["lockers"] * day)[:, None] * db(-31)               # the ward, through the wall
    amb += ward * (env["ward"] * day)[:, None] * db(-21)
    amb += ward_n * (env["ward"] * (1 - day))[:, None] * db(-22)
    amb += (room * db(-29) + lockers_m * db(-31)) * env["close"][:, None]
    amb += lockers_m * env["pov"][:, None] * db(-24)
    amb += birds * env["outside"][:, None] * db(-22)
    amb += (fridge * db(-25) + birds_m * db(-33)) * env["kitchen"][:, None]
    amb_out = amb * (1 - 0.6 * np.clip(ve / 0.05, 0, 1))[:, None]
    mix += amb_out      # the place steps back under a line

    # ---- music, ducked under the voice; and further where a line must cut through
    # (the hook, the notes, the code, "Look up.", the reveal, the swap, "Hi", the last line)
    wins = [(0.0, c["days"], 5), (c["n1"], c["wrote"], 4), (c["h1"], c["every"], 4), (c["proud"], c["face"], 4),
            (c["code"], c["gone"], 7), (c["lookup"], c["eyes"], 3), (c["there"], c["badge"], 6),
            (c["swapped"], c["hi"], 5), (c["hi"], c["now"], 6), (c["now"], c["fridge"], 5), (c["fridge"], c["endcard"], 5)]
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
    l_open, l_shut, swing, shoe = S("locker_open.wav"), S("locker_shut.wav"), S("swing.wav"), S("shoe.wav")
    code, cup, tap, slap = S("code.wav"), S("cup.wav"), S("tap.wav"), S("slap.wav")
    magnet, slide, wrapper, spin, lights = S("magnet.wav"), S("slide.wav"), S("wrapper.wav"), S("spin.wav"), \
        S("lights.wav")
    peel, pat, pen, page = S("peel.wav", FSFX), S("pat.wav", FSFX), S("pen.wav", FSFX), S("page.wav", FSFX)
    rustle, fabric, step = S("rustle.wav", FSFX), S("fabric.wav", FSFX), S("step.wav", FSFX)
    stamp, tick = S("stamp.wav", SSFX), S("tick.wav", SSFX)
    glint = S("glint.wav", LSFX)
    hiss = S("hiss.wav", BSFX)
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser, heart = S("riser.wav", A2), S("heartbeat.wav", A2)

    def steps(clip, t0, t1, rate, gain, alt=2.0, fall=0.0):
        t, i = t0, 0
        while t < t1:
            place(fx, clip, t, gain - (i % 2) * alt - fall * (t - t0) / max(t1 - t0, 1e-3))
            t += 1 / rate
            i += 1

    def pen_over(t0, t1, gain):
        t = t0
        while t < t1 - 0.1:
            ln = min(2.4, t1 - t)
            place(fx, pen, t, gain, length=ln)
            t += ln

    def piling(t0, t1, gain, gap=0.07):
        """a tap for each note that goes up on the door while the counter rolls"""
        last_n, last_t, t, i = notes_at(t0), -1.0, t0, 0
        while t < t1:
            k = notes_at(t)
            if k != last_n and t - last_t >= gap:
                place(fx, tap if i % 3 else pat, t, gain - (i % 2) * 2.5)
                last_t, i = t, i + 1
            last_n = k
            t += 1 / 120

    def card(t, gain=-16):
        place(big, stamp, t, gain)

    # hook: the door covered in notes; the same locker, day | night
    place(fx, rustle, 0.05, -19)
    place(fx, swish, c["split"] - 0.15, -19)
    place(fx, tap, c["split"] + 0.55, -21)
    place(fx, tap, c["split"] + 0.7, -23)
    card(at("for a whole") - 0.03, -19)
    card(at("and never") - 0.03, -20)
    # I work days. He works nights.
    place(fx, stamp, c["days"] + 0.05, -16)
    place(fx, boom, c["days"] + 0.03, -31)
    place(fx, stamp, c["nights"] + 0.05, -16)
    place(fx, boom, c["nights"] + 0.03, -30)
    # twenty minutes: he goes, the door swings, the clock spins, she comes in
    m = c["missed"]
    steps(shoe, m + 0.1, m + 1.35, 2.6, -26, fall=4)
    place(fx, swing, m + 0.78, -20)
    place(fx, spin, m + 1.28, -21)
    card(m + 1.35, -16)
    place(fx, swing, m + 1.97, -20)
    steps(shoe, m + 2.25, c["locker"] + 0.3, 2.6, -25)
    # locker 117: its latch and hinge; HERS / HIS
    place(fx, stamp, c["locker"] + 0.05, -16)
    place(fx, l_open, c["shelves"] - 0.02, -13)
    place(fx, stamp, at("Top shelf") + 0.05, -19)
    place(fx, stamp, at("Bottom shelf") + 0.05, -19)
    # it started with a sticky note; he writes, she writes back
    place(fx, peel, c["sticky"] + 0.25, -20)
    place(fx, page, c["n1"] + 0.0, -24)
    pen_over(c["wrote"] + 0.15, c["h1"] - 0.05, -21)
    place(fx, tap, c["h1"] + 0.02, -18)
    # every day: the notes piling up on the door
    place(fx, swish, c["every"] - 0.12, -20)
    piling(c["every"] + 0.1, c["notes"], -21)
    place(fx, tap, c["notes"] + 0.15, -21)
    place(fx, wrapper, c["snacks"] + 0.1, -18)
    place(fx, page, c["jokes"] + 0.0, -24)
    place(fx, swish, c["jokes"] + 0.68, -22)
    place(fx, tap, c["jokes"] + 0.95, -18)
    # coffee, still warm: her fingers round the cup
    ts_ = at("Still warm") - c["coffee"]
    place(fx, fabric, c["coffee"] + ts_ - 0.2, -24)
    place(fx, cup, c["coffee"] + ts_ + 0.5, -17)
    # clementines with little faces
    for k in range(3):
        place(fx, pat, c["clem"] + 0.12 + 0.2 * k, -21 - k)
    # the worst shift; "Rough." pressed hard into the pad, torn off
    place(fx, fabric, c["worst"] + 0.1, -18)
    place(fx, pen, c["rough"] + 0.1, -16, length=0.85)
    place(fx, peel, c["rough"] + 0.82, -16, length=0.6)
    # the next morning: the locker, something waiting
    place(fx, l_open, c["morning"] - 0.02, -14)
    place(fx, glint, c["morning"] + 0.45, -23)
    place(fx, page, c["proud"] + 0.0, -25)
    place(fx, fabric, c["face"] + 0.05, -20)
    place(fx, rustle, c["hand"] + 0.1, -26)
    # she stayed late: the clock; the code
    card(c["late"] + 0.05, -17)
    place(fx, loop_to(tick, int((c["alarm"] - c["late"] + 0.2) * SR)), c["late"] + 0.1, -21,
          length=c["alarm"] - c["late"] - 0.05)
    place(fx, boom, c["alarm"] - 0.01, -16)
    place(fx, stamp, c["alarm"], -14)
    place(fx, code, c["alarm"] + 0.02, -14, length=c["gone"] - c["alarm"] + 0.6)
    place(fx, fabric, c["alarm"] + 0.2, -18)
    steps(shoe, c["alarm"] + 0.32, c["gone"] - 0.05, 4.2, -23)
    place(fx, swing, c["alarm"] + 0.6, -19)
    # by the time she got back
    tg = at("he was gone") - c["gone"]
    place(fx, swing, c["gone"] + 0.0, -21)
    steps(shoe, c["gone"] + 0.2, c["gone"] + tg - 0.1, 2.2, -26)
    # 364 notes; only one
    place(big, whoosh, c["n364"] - 0.25, -21)
    piling(c["n364"] + 0.05, c["one"] - 0.5, -22, gap=0.055)
    place(fx, riser, c["one"] - 2.2, -23, length=2.2)
    card(c["one"] - 0.15, -16)
    place(fx, l_open, c["one"] + 0.12, -14)
    # "Look up."
    place(fx, page, c["lookup"] + 0.04, -28)
    place(fx, stamp, c["lookup"] + 0.05, -22)
    place(big, heart, c["eyes"] + 0.05, -15)
    place(fx, fabric, c["eyes"] + 0.0, -24)
    # he was standing right there
    place(big, whoosh, c["there"] - 0.32, -20)
    place(big, boom, c["there"] - 0.04, -19)
    place(fx, glint, c["there"] + 0.7, -21)
    place(fx, cup, c["coffees"] + 0.2, -24)
    # the DAY SHIFT sticker; his magnet slides into her row
    place(fx, swish, c["badge"] - 0.1, -21)
    place(fx, slap, c["slap"] - 0.02, -11)
    ln = c["meet"] - c["swapped"] - 0.3
    place(fx, slide, c["swapped"] + 0.15, -20, length=ln)
    place(fx, magnet, c["meet"] - 0.15, -13)
    place(fx, fabric, c["meet"] + 0.05, -20)
    place(fx, fabric, c["hi"] + 0.1, -24)
    # now: out through the doors together; the fridge
    place(big, whoosh, c["now"] - 0.25, -22)
    steps(step, c["now"] + 0.1, c["fridge"] - 0.1, 2.6, -26)
    steps(step, c["now"] + 0.29, c["fridge"] - 0.1, 2.6, -28)
    place(fx, hiss, c["now"] + 1.15, -22)
    place(fx, magnet, c["fridge"] + 0.2, -18)
    place(fx, glint, c["fridge"] + 2.4, -22)
    # the end: locker 117 at night, the lights going off
    place(big, whoosh, c["endcard"] - 0.25, -22)
    place(fx, lights, c["endcard"] + 0.05, -16)
    place(fx, glint, c["endcard"] + 0.45, -21)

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
