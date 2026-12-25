"""Audio mix for "The Matchmaker Dog" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice     audio/voiceover.wav: Penny (the narrator) and Jonah; the hook a touch
            hotter
  places    two gardens on a summer afternoon; his book; the party
  music     audio/score.wav, ducked under the voice, and further where a line
            must cut through
  sfx       two dogs (barks, paws, breath), one red ball, a hammer, a shovel, a
            bush, a lock, a fence going away, the stamps
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_dog.py toon_edit.py audio/mix.wav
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

PLACE = {"plan": ("s_plan",), "party": ("s_end",)}                     # everywhere else is the garden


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
    o1 = end("find out why.") + 0.2
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
    for a_, b_, g_ in ((at("Good girl, Olive.") - 0.05, end("Good girl, Olive."), 1.0),
                       (at("same house...") + 0.3, end("same house..."), 3.0),
                       (at("tied to it.") + 0.38, end("tied to it."), 5.0),
                       (at("I trained her.") - 0.05, end("I trained her."), 2.0),
                       (at("Good girl, Olive.", 1) - 0.05, end("Good girl, Olive.", 1), 2.0)):
        g_env *= env_from([(0, 1), (a_ - 0.1, 1), (a_ - 0.02, db(g_)), (b_ + 0.05, db(g_)), (b_ + 0.15, 1),
                           (dur + 1, 1)], n)
    vox *= g_env[:, None]
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))
    vk = np.clip(ve / 0.05, 0, 1)

    # ---- where each shot is, sampled every 20 ms
    where = {nm: k_ for k_, names in PLACE.items() for nm in names}
    pts = {k_: [] for k_ in ("garden", "plan", "party")}
    for t in np.arange(0, dur, 0.02):
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        for k_ in pts:
            pts[k_].append((t, 1.0 if where.get(sh.fn.__name__, "garden") == k_ else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k_: env_from(sm(p), n) for k_, p in pts.items()}
    summer = loop_to(S("summer.wav", sfx_of("last-train")), n)
    breeze = loop_to(S("breeze.wav", sfx_of("time-capsule")), n)
    room = loop_to(S("room.wav", sfx_of("blinking-lights"), "lowpass=f=2500"), n)
    hall = loop_to(S("hall.wav", sfx_of("rival")), n)
    amb = (summer * db(-31) + breeze * db(-31)) * env["garden"][:, None]
    amb += room * db(-30) * env["plan"][:, None] + (hall * db(-27) + summer * db(-33)) * env["party"][:, None]
    amb_out = amb * (1 - 0.5 * vk)[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["waffles"], 5), (c["waffles"], c["day1"], 5), (c["day1"], c["ball"], 5), (c["ball"], c["bush"], 4),
            (c["bush"], c["run"], 4), (c["run"], c["whisper"], 7), (c["whisper"], c["accident"], 4), (c["accident"], c["angry"], 5),
            (c["angry"], c["nofence"], 4), (c["nofence"], c["endcard"], 5),
            (at("same house...") - 0.05, end("same house...") + 0.02, 9), (at("by my gate.") - 0.05, end("by my gate.") + 0.02, 9),
            (at("after her.") - 0.05, end("after her.") + 0.02, 11), (at("tied to it.") - 0.05, end("tied to it.") + 0.03, 13)]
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
    late = env_from([(0, 1), (c["endcard"] - 0.7, 1), (c["endcard"] - 0.3, db(-3.5)), (dur + 1, db(-3.5))], n)  # the band at the end
    mus_out = mus * (duck * extra * late)[:, None] * db(1.0)
    mix += mus_out
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    whoosh, swish, boom, riser = (S(f, d) for f, d in (("whoosh.wav", A1), ("swish.wav", A1), ("boom.wav", A1),
                                                       ("riser.wav", A2)))
    bark1, bark2, yip, bounce, squeak, hammer, pat, sink, tock = (S(f + ".wav") for f in (
        "bark1", "bark2", "yip", "bounce", "squeak", "hammer", "pat", "sink", "tock"))
    pant, gallop = (loop_to(S(f + ".wav"), 12 * SR) for f in ("pant", "gallop"))
    stamp, sparkle, slip = (S(f, sfx_of("secret-santa")) for f in ("stamp.wav", "sparkle.wav", "slip.wav"))
    glint, clink = (S(f, sfx_of("lost-ring")) for f in ("glint.wav", "clink.wav"))
    tick = S("tick.wav", sfx_of("the-playlist"))
    zoom, cup, squeak_g = (S(f, sfx_of("snow-heart")) for f in ("zoom.wav", "mug.wav", "squeak.wav"))
    cheer, books = (S(f, sfx_of("rival")) for f in ("cheer.wav", "books.wav"))
    leaves, creak = (S(f, sfx_of("time-capsule")) for f in ("leafstep.wav", "creak.wav"))

    def card(t, gain=-18):
        place(big, stamp, t, gain)

    def cut(t, g=-25):
        place(big, swish, t - 0.08, g)

    def run(t0, t1, g, p=0.0):
        place(fx, pan(gallop, p), t0, g, length=t1 - t0, fade_out=0.12)

    # ---- HOOK: paws; the same house; forty-seven days
    run(0.02, c["count"], -17)
    place(fx, pant, 0.02, -24, length=c["house"], fade_out=0.1)
    place(big, whoosh, c["house"] - 0.12, -26)
    for i in range(9):
        place(fx, tock, c["count"] + 0.05 + (c["count_end"] - c["count"]) * i / 9, -24 + 0.4 * i)
    e = end("find out why.") + 0.03
    place(big, bark1, e, -21)
    place(big, bark2, e + 0.17, -20)

    # ---- Waffles
    place(big, whoosh, c["waffles"] - 0.1, -26)
    place(fx, pant, c["waffles"], -22, length=c["five"] - c["waffles"], fade_out=0.1)
    card(end("This is Waffles.") + 0.0, -21)
    cut(c["five"])
    f5 = at("five o'clock, he")
    place(fx, tick, c["five"] + 0.1, -24)
    k = 0
    while f5 - 0.45 * k > c["five"] + 0.15:
        place(fx, tick, f5 - 0.45 * k, -20)
        k += 1
    v = c["vanish"]
    place(big, whoosh, v - 0.02, -17)
    run(v, c["nextdoor"] + 0.1, -14, 0.4)
    card(end("he vanished.") + 0.02, -21)
    # ---- next door
    cut(c["nextdoor"])
    place(fx, pant, end("I found him"), -26, length=0.9, fade_out=0.2)
    place(big, yip, end("next door.") + 0.08, -27)
    card(end("next door.") + 0.02, -22)
    place(big, sparkle, end("the cute neighbor's") + 0.0, -31)
    place(big, sparkle, end("neighbor's yard.") + 0.02, -24)
    cut(c["yours"])
    place(fx, pant, c["yours"], -29, length=1.6, fade_out=0.3)
    # ---- sorry; sorry; coffee
    cut(c["day1"])
    card(end("I said sorry.") + 0.02, -20)
    cut(c["day2"])
    card(end("sorry again.") + 0.02, -20)
    cut(c["day9"])
    place(big, cup, end("a coffee waiting") + 0.02, -27)
    place(big, clink, end("waiting for me.") + 0.04, -20)

    # ---- the fence; the holes; and he still gets out
    cut(c["fix"])
    for i, tc in enumerate(c["nails"]):
        place(fx, pan(hammer, 0.3), tc, -13 if i else -17)
    cut(c["holes"])
    for tc in c["pats"]:
        place(fx, pat, tc, -15)
    cut(c["still"])
    run(c["still"] + 0.1, c["ball"] - 0.1, -19, 0.3)
    place(big, creak, end("got out.") + 0.0, -29, length=0.4, fade_out=0.15)
    card(end("got out.") + 0.02, -19)
    # ---- a red ball, three times
    for tc in (c["ball"], at("time, there") - 0.05, at("there was a") - 0.05):
        place(fx, bounce, tc + 0.02, -17)
        cut(tc, -29)
    card(end("red ball by") + 0.02, -26)
    cut(c["notours"])
    place(big, squeak, end("a red ball. So") + 0.06, -19)

    # ---- day forty-seven
    cut(c["bush"])
    place(big, leaves, c["bush"] + 0.05, -20)
    place(big, leaves, end("I hid") + 0.0, -24)
    card(end("the bushes.") + 0.02, -20)
    cut(c["olive"], -29)
    e = end("Five o'clock. The") + 0.05
    for k in range(2):
        place(big, tick, e + 0.35 * k, -15)
    place(fx, leaves, at("walked up") - 0.05, -29)
    card(end("dog, Olive,") + 0.0, -24)
    cut(c["drop"], -29)
    place(big, bounce, c["land"], -14)
    cut(c["bark"], -29)
    place(big, bark1, c["barks"][0], -14)
    place(big, bark2, c["barks"][1], -13)
    place(big, whoosh, c["run"] - 0.02, -25)
    run(c["run"], c["whisper"], -16)
    card(end("after her.") + 0.0, -20)
    # ---- the whisper; the bush stands up
    place(big, leaves, c["whisper"] + 0.02, -24)
    place(big, zoom, end("a whisper.") + 0.02, -24, length=0.5, fade_out=0.2)
    cut(c["good"], -30)
    card(end("Good girl, Olive.") + 0.02, -18)
    place(big, leaves, c["rise"] - 0.1, -23)
    e = end("I stood up.") + 0.03
    place(big, boom, e, -14)
    place(big, leaves, e + 0.02, -19)
    cut(c["explain"], -29)
    card(end("I can explain.") + 0.02, -17)
    # ---- one accident, forty-six lessons
    cut(c["accident"])
    place(fx, bounce, c["accident"] + 0.15, -20)
    place(fx, yip, end("first time") + 0.0, -27)
    card(end("an accident.") + 0.02, -19)
    cut(c["trained"])
    t_, k = c["trained"] + 0.1, 0
    while t_ < end("forty-six...") + 0.25:
        place(fx, tock, t_, -25)
        t_ += 0.13
        k += 1
    e = end("I trained her.") + 0.03
    place(big, boom, e, -14)
    place(big, stamp, e, -17)
    cut(c["what"], -28)
    # ---- the plan
    place(big, slip, c["plan"] - 0.08, -24)
    for i, tc in enumerate(c["steps"]):
        place(big, tock, tc + 0.1, -21)
    place(big, glint, end("come and get him.") + 0.03, -23)

    # ---- angry; um; the lock
    cut(c["angry"], -28)
    card(end("been angry.") + 0.02, -19)
    card(end("admit something") + 0.0, -31)
    cut(c["lock"], -28)
    place(big, squeak_g, c["lock"] + 0.03, -30, length=0.5, fade_out=0.2)
    place(big, clink, end("has a lock.") + 0.03, -14)
    card(end("has a lock.") + 0.06, -21)
    e = end("on day three.") + 0.03
    place(big, stamp, e, -19)
    place(big, sparkle, e + 0.05, -23)
    # ---- no fence
    cut(c["nofence"], -28)
    place(big, sink, c["sink"] + 0.02, -19)
    place(big, sparkle, end("fence anymore. But") + 0.04, -23)
    run(c["sink"] + 0.4, c["brings"], -24)
    cut(c["brings"], -28)
    place(big, squeak, end("the red ball. There") + 0.03, -22)
    cut(c["ring"], -30)
    r_ = end("was a ring") + 0.02
    place(big, glint, r_, -23)
    place(big, sparkle, end("tied to it.") + 0.04, -18)
    e = end("Good girl, Olive.", 1) + 0.03
    place(big, bark1, e + 0.0, -19)
    place(big, bark2, e + 0.17, -18)
    # ---- the party
    ec = c["endcard"]
    place(big, whoosh, ec - 0.2, -22)
    place(big, cheer, ec + 0.02, -19, length=2.6, fade_out=1.4)
    for tc, g in ((0.7, -18), (0.9, -20), (1.6, -20)):
        card(ec + tc, g)
    place(big, squeak, ec + 2.62, -20)                                    # she has the ball again
    place(big, bark1, dur - 0.72, -17)                                    # and she calls him
    place(big, bark2, dur - 0.42, -16)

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
    ceil = 0.78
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
