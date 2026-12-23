"""Audio mix for "The Broken Cookies" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice     audio/voiceover.wav: Milo (the narrator) and Rosie; the hook a touch
            hotter
  places    the bakery: a quiet room and soft chatter; the wooden top: just the
            room; the street: rain; her nights: a dark hum; the new shop: a
            summer evening
  music     audio/score.wav, ducked under the voice, and further where a line
            must cut through
  sfx       the snap of every cookie, crumbs, the halves landing, the door bell,
            the paper bag, china, the jar on the counter, the pen on the tag,
            the stamps
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_cookies.py toon_edit.py audio/mix.wav
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
UG = os.path.join(ROOT, "umbrella-girl")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"

PLACE = {
    "room": ("h_hook", "s_inside", "s_flavors", "s_always", "s_tags", "s_oldest", "s_share", "s_whole", "s_gave"),
    "shop": ("s_oops1", "s_tue", "s_wed", "s_oops2", "s_thought", "s_plates", "s_coffee", "s_every", "s_ask",
             "s_tomorrow", "s_friday", "s_lastday", "s_out", "s_reach", "s_full", "s_accident", "s_last", "s_so",
             "s_oops4"),
    "rain": ("s_start",),
    "night": ("s_winter",),
    "summer": ("s_end",),
}


def pan(clip, p):
    a = (p + 1) * np.pi / 4
    return clip * np.array([np.cos(a), np.sin(a)], np.float32) * np.sqrt(2)


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2))
    sfx_of = lambda film: os.path.join(ROOT, film, "audio", "sfx")  # noqa: E731
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX, f=None: decode(os.path.join(d, name), f)  # noqa: E731

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), VOICE)
    vox[: min(n, len(v))] = v[:n]
    o1 = end("know why.") + 0.2
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
    for a_, b_, g_ in ((at("Today's my last") - 0.1, end("last day."), 1.5),
                       (at("They were never") - 0.1, end("share every one."), 1.5),
                       (at("other half.") + 0.2, end("other half."), 5.0),
                       (at("Oops.", 3) - 0.05, end("Oops.", 3), 2.0)):
        g_env *= env_from([(0, 1), (a_ - 0.1, 1), (a_ - 0.02, db(g_)), (b_ + 0.05, db(g_)), (b_ + 0.15, 1),
                           (dur + 1, 1)], n)
    vox *= g_env[:, None]
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))
    vk = np.clip(ve / 0.05, 0, 1)

    # ---- where each shot is, sampled every 20 ms
    where = {nm: k_ for k_, names in PLACE.items() for nm in names}
    pts = {k_: [] for k_ in PLACE}
    for t in np.arange(0, dur, 0.02):
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        for k_ in pts:
            pts[k_].append((t, 1.0 if where[sh.fn.__name__] == k_ else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k_: env_from(sm(p), n) for k_, p in pts.items()}
    room = loop_to(S("room.wav", sfx_of("blinking-lights"), "lowpass=f=2500"), n)
    chat = loop_to(S("hall.wav", sfx_of("rival"), "lowpass=f=1600"), n)
    rain = loop_to(S("rain.wav"), n)
    night = loop_to(S("night_in.wav", sfx_of("wrong-number")), n)
    summer = loop_to(S("summer.wav", sfx_of("last-train")), n)
    # on her last day the shop is empty: the chatter is gone
    busy = env_from([(0, 1), (c["friday"] - 0.1, 1), (c["friday"] + 0.4, 0.0), (dur + 1, 0.0)], n)
    # rain on the shop windows: the first morning, and when he's out of tomorrows
    wet = env_from([(0, 0), (c["start"], 0), (c["start"] + 0.05, 1), (c["inside"] - 0.05, 1), (c["inside"] + 0.1, 0),
                    (c["friday"], 0), (c["friday"] + 0.5, 1), (c["full"], 0.8), (c["tags"], 0), (dur + 1, 0)], n)
    amb = room * db(-31) * np.maximum(env["room"], env["shop"])[:, None]
    amb += chat * db(-35) * (env["shop"] * busy)[:, None]
    amb += rain * db(-25) * env["rain"][:, None]
    amb += rain * db(-35) * (wet * (1 - env["rain"]))[:, None]
    amb += night * db(-29) * env["night"][:, None]
    amb += summer * db(-24) * env["summer"][:, None]
    amb_out = amb * (1 - 0.5 * vk)[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, end("know why.") + 0.02, 5), (c["start"], c["tue"], 4), (c["tue"], c["oops2"], 5),
            (c["oops2"], c["ask"], 5), (c["ask"], c["friday"], 4), (c["friday"], c["reach"], 4),
            (at("Today's my last") - 0.1, end("last day.") + 0.05, 7), (c["reach"], c["tags"], 5),
            (c["tags"], c["accident"], 4), (at("They were never") - 0.1, end("share every one.") + 0.02, 7),
            (c["winter"], c["last"], 5), (c["last"], c["endcard"], 5),
            (at("other half.") - 0.05, end("other half.") + 0.01, 12),
            (at("last cookie.") - 0.05, end("last cookie.") + 0.02, 8),
            (at("It started") - 0.05, at("started") + 0.1, 8), (at("Then she") - 0.05, end("Then she"), 8),
            (at("her half.") - 0.05, end("her half.") + 0.02, 8), (at("Oops.", 3) - 0.08, end("Oops.", 3) + 0.02, 8)]
    focus_db = np.zeros(n, np.float32)
    for a_, b_, d_ in wins:
        focus_db = np.maximum(focus_db, env_from([(0, 0), (max(0.001, a_ - 0.15), 0), (max(0.002, a_), d_), (b_, d_),
                                                  (b_ + 0.15, 0), (dur + 1, 0)], n))
    focus_db *= vk
    extra = db(-focus_db)
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    depth = env_from([(0, 0.7), (c["endcard"], 0.7), (dur, 0.3)], n)
    duck = 1 - depth * vk
    from scipy.signal import butter, sosfiltfilt
    mid = sosfiltfilt(butter(2, [250 / (SR / 2), 4500 / (SR / 2)], "band", output="sos"), mus, axis=0)
    dip = db(-5.0 * vk)
    mus = (mus - mid) + mid * dip[:, None]
    mus_out = mus * (duck * extra)[:, None] * db(1.0)
    mix += mus_out
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    whoosh, swish, boom, riser, pen = (S(f, d) for f, d in (("whoosh.wav", A1), ("swish.wav", A1), ("boom.wav", A1),
                                                            ("riser.wav", A2), ("pen.wav", A2)))
    chime = S("door_chime.wav", os.path.join(UG, "part4", "audio"))
    snap, crumbs, land, jar, plate = (S(f + ".wav") for f in ("snap", "crumbs", "land", "jar", "plate"))
    stamp, sparkle, slip, rummage = (S(f, sfx_of("secret-santa")) for f in
                                     ("stamp.wav", "sparkle.wav", "slip.wav", "rummage.wav"))
    glint = S("glint.wav", sfx_of("lost-ring"))
    bag_ = S("bag.wav", sfx_of("last-train"))
    bub = S("pop.wav", sfx_of("wrong-number"))
    cupdown = S("mug.wav", sfx_of("snow-heart"))
    step = S("wetstep.wav", sfx_of("last-bus"))
    zoom = S("zoom.wav", sfx_of("snow-heart"))

    def card(t, gain=-17):
        place(big, stamp, t, gain)

    def cut(t, g=-24):
        place(big, swish, t - 0.08, g)

    # ---- HOOK: snap; a table of halves; the missing ones
    place(big, snap, c["snap0"], -9)
    place(big, whoosh, c["snap0"] + 0.12, -24)
    for i, tc in enumerate(c["hook_drops"]):
        place(fx, pan(land, (-0.5, 0, 0.5)[i % 3]), tc, -15 + 0.2 * i)
    place(big, zoom, c["ghost"] - 0.05, -25, length=0.9, fade_out=0.3)
    place(big, sparkle, end("know why.") + 0.08, -22)

    # ---- November: the street, the door, "Oops."
    place(big, whoosh, c["start"] - 0.2, -23)
    for k in range(5):
        place(fx, pan(step, -0.2 + 0.1 * k), c["start"] + 0.12 + 0.42 * k, -22)
    place(big, chime, c["oops1"] - 0.25, -20, length=1.4, fade_out=0.6)
    place(big, snap, c["snap1"], -14)
    card(at("Oops.") + 0.02, -20)
    place(fx, crumbs, end("Oops.") + 0.1, -24)
    card(end("the house.") - 0.05, -19)                                   # ON THE HOUSE
    # ---- inside the bag
    cut(c["inside"])
    place(fx, rummage, c["inside"] + 0.02, -22, length=0.45, fade_out=0.15)
    place(big, bag_, c["inside"] + 0.05, -21, length=0.7, fade_out=0.2)
    place(big, slip, c["slide"], -20)
    place(big, land, c["slide"] + 0.3, -13)
    card(end("Just half.") + 0.02, -17)                                   # JUST HALF
    # ---- Tuesday, Wednesday
    for k, (a_, sn) in enumerate(((c["tue"], c["snap_tue"]), (c["wed"], c["snap_wed"]))):
        cut(a_)
        place(big, pan(snap, 0.15 * (-1) ** k), sn, -14)
        card(end("Broken.", 1 + k) + 0.02, -17)
    # ---- the flavours
    for i, ts_ in enumerate(c["slams"]):
        place(big, land, ts_ - 0.02, -11)
        card(ts_, -21)
    place(big, whoosh, c["always"] - 0.05, -24)
    for i in range(4):
        place(fx, pan(land, (-0.5, -0.5, 0.5, 0.5)[i]), c["always"] + 0.4 + 0.14 * i, -15)
    card(end("Always half.") + 0.02, -17)                                 # ALWAYS HALF
    # ---- Oops, again; the clumsiest baker
    cut(c["oops2"])
    place(big, snap, c["snap2"], -14)
    card(at("Clumsy me.") + 0.0, -21)
    cut(c["thought"])
    for k in range(4):
        place(fx, crumbs, c["thought"] + 0.35 + 0.57 * k, -30, length=0.2)          # chewing
    card(end("clumsiest baker") + 0.02, -21)
    # ---- six plates; not a crumb
    cut(c["plates"])
    for i, tc in enumerate(c["plate_pops"]):
        place(fx, pan(plate, (-0.6, 0.6)[i % 2]), tc, -17 + 0.5 * i)
    card(end("six plates") + 0.02, -20)
    e = end("drop a crumb.")
    place(big, plate, e + 0.06, -19)
    place(big, glint, e + 0.1, -23)
    # ---- terrible coffee; every morning
    cut(c["coffee"])
    place(big, cupdown, end("terrible.") + 0.02, -18)
    card(end("terrible.") + 0.0, -18)
    place(big, whoosh, c["every"] - 0.15, -23)
    for k in range(7):
        t_ = c["every"] + 0.05 + (c["ask"] - 0.35 - c["every"] - 0.05) * k / 7
        place(fx, pan(chime, 0.4 * (-1) ** k), t_, -29, length=0.3, fade_out=0.12)
        place(fx, snap, t_ + 0.05, -24, length=0.2, fade_out=0.05)
    # ---- tomorrow
    cut(c["ask"])
    place(big, bub, c["ask"] + 0.47, -22)
    place(big, bub, at("Tomorrow,") - 0.04, -23)
    cut(c["tomorrow"], -26)
    # ---- February
    place(big, chime, c["friday"] - 0.1, -25, length=1.2, fade_out=0.6)
    place(big, boom, end("no oops.") + 0.05, -21)
    cut(c["lastday"], -29)
    place(big, boom, end("last day.") + 0.06, -18)                        # HER LAST DAY
    cut(c["out"], -28)
    # ---- the jar
    td = c["thud"]
    place(fx, rummage, c["reach"] + 0.5, -23, length=0.7, fade_out=0.2)
    place(big, riser, td - 1.0, -29, length=0.95)
    place(big, jar, td, -6.5)
    cut(c["full"], -27)
    place(fx, crumbs, c["full"] + 0.3, -27)
    place(big, whoosh, end("All halves.") - 0.02, -24)
    card(end("All halves.") + 0.03, -17)                                  # ALL HALVES
    cut(c["tags"], -26)
    for i in range(4):
        place(fx, pan(slip, (-0.4, 0.4)[i % 2]), c["tags"] + 0.25 + 0.5 * i, -25)
    cut(c["oldest"], -26)
    a0, b0 = at("Monday, November"), end("November third.")
    place(fx, pen, a0, -20, length=b0 - a0, fade_out=0.08)                # MON - NOV 3
    place(fx, pen, at("Rain."), -20, length=0.36, fade_out=0.08)
    place(big, S("rain.wav"), end("Rain.") - 0.05, -25, length=1.0, fade_out=0.6)   # she remembers it
    # ---- never accidents; share; the other half
    cut(c["accident"], -27)
    card(end("never accidents.") + 0.02, -21)
    cut(c["share"], -30)
    place(big, sparkle, end("share every one.") + 0.06, -25)
    place(big, whoosh, c["winter"] - 0.18, -24)
    jn = max(c["join"], end("the other half.") + 0.04)
    place(big, land, jn, -13)
    place(big, glint, jn + 0.03, -19)
    card(jn + 0.05, -19)
    # ---- one last cookie
    cut(c["last"], -26)
    cut(c["whole"], -27)
    place(big, glint, end("wasn't broken.") + 0.04, -19)
    cut(c["so"], -27)
    place(big, snap, c["snap3"], -9)
    cut(c["gave"], -27)
    place(fx, slip, c["gave"] + 0.1, -22)
    place(big, plate, c["clink"] + 0.0, -25)
    place(big, land, c["clink"], -15)
    card(end("Oops.", 3) + 0.03, -18)
    place(big, crumbs, end("Oops.", 3) + 0.05, -22)
    # ---- end card: the new shop
    ec = c["endcard"]
    place(big, whoosh, ec - 0.25, -21)
    place(big, chime, ec + 0.15, -19, length=1.8, fade_out=0.8)
    card(ec + 0.7, -18)
    card(ec + 0.9, -20)
    card(ec + 1.6, -20)
    place(big, snap, dur - 0.55, -17)                                     # and round it goes again

    mix += fx * ((1 - 0.6 * np.clip(ve / 0.04, 0, 1)) * extra)[:, None]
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
