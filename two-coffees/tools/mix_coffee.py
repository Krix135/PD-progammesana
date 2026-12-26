"""Audio mix for "The Two Coffees" (numpy); every level and effect is placed from
the edit's cues and from what each shot shows.

  voice     audio/voiceover.wav: Nico (the narrator), Frank, Dot and Elena; the
            hook a touch hotter
  places    a cafe in the morning; the same cafe at two at night; a front garden
  music     audio/score.wav, ducked under the voice, and further where a line
            must cut through
  sfx       cups on saucers, the door bell, the till, milk, a steam wand, a tray
            that nearly goes, the stamps
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_coffee.py toon_edit.py audio/mix.wav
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

PLACE = {"garden": ("s_leave",), "night": ("s_night",)}                # everywhere else is the cafe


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
    o1 = end("I was so wrong.") + 0.2
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
    for a_, b_, g_ in ((at("I did.") - 0.05, end("I did."), 2.0), (at("on it. He") - 0.03, at("He always said") - .3, 4.0),
                       (at("once? I") - 0.05, at("I thought about") - .5, 2.0), (at("tray. When") - .02, at("When he came") - .15, 3.0), (at("was the best"), at("the best moment"), 4.0),
                       (at("cup. And I") - .02, at("And I drew") - .15, 6.0), (at("rest. Until") - .02, at("Until I cleared") - .15, 3.0)):
        g_env *= env_from([(0, 1), (a_ - 0.1, 1), (a_ - 0.02, db(g_)), (b_ + 0.05, db(g_)), (b_ + 0.15, 1),
                           (dur + 1, 1)], n)
    vox *= g_env[:, None]
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))
    vk = np.clip(ve / 0.05, 0, 1)

    # ---- where each shot is, sampled every 20 ms
    where = {nm: k_ for k_, names in PLACE.items() for nm in names}
    pts = {k_: [] for k_ in ("cafe", "garden", "night")}
    for t in np.arange(0, dur, 0.02):
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        for k_ in pts:
            pts[k_].append((t, 1.0 if where.get(sh.fn.__name__, "cafe") == k_ else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k_: env_from(sm(p), n) for k_, p in pts.items()}
    summer = loop_to(S("summer.wav", sfx_of("last-train")), n)
    room = loop_to(S("room.wav", sfx_of("blinking-lights"), "lowpass=f=2500"), n)
    murmur = loop_to(S("murmur.wav"), n)
    crowd = env_from([(0, 1), (c["rush"] - .1, 1), (c["rush"] + .4, db(7)), (c["clear"] - .1, db(7)), (c["clear"] + .2, db(-5)), (c["watched"], db(-5)),
                      (c["watched"] + .3, 1), (c["endcard"] - .3, 1), (c["endcard"], db(5)), (dur + 1, db(5))], n)
    amb = (room * db(-32) + murmur * (db(-33) * crowd)[:, None]) * env["cafe"][:, None]
    amb += summer * db(-29) * env["garden"][:, None] + room * db(-28) * env["night"][:, None]
    amb_out = amb * (1 - 0.5 * vk)[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["eight"], 5), (c["eight"], c["rush"], 4), (c["rush"], c["clear"], 7), (c["clear"], c["seat"], 4), (c["seat"], c["laughed"], 5),
            (c["laughed"], c["sugar"], 6), (c["sugar"], c["did"], 4), (c["did"], c["what"], 6), (c["what"], c["yes"], 5), (c["yes"], c["endcard"], 5)]
    wins += [(at(w, k) + o - .05, end(w, k) + .03, d) for w, k, o, d in (("yes was the", 0, .2, 15), ("second cup.", 0, .25, 14), ("heart on it.", 0, .3, 13),
                                                                        ("saw the rest.", 0, .15, 12), ("a tray.", 0, 0, 10), ("me luck.", 1, .1, 9),
                                                                        ("all night.", 0, .1, 9), ("same thing.", 0, .1, 8), ("do it once?", 0, .2, 9))]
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
    whoosh, swish, boom = (S(f, A1) for f in ("whoosh.wav", "swish.wav", "boom.wav"))
    A4 = os.path.join(UG, "part4", "audio")
    bell = S("door_chime.wav", A4 if os.path.exists(os.path.join(A4, "door_chime.wav")) else os.path.join(A4, "sfx"))
    sa1, sa2, steam, pour, stir, rattle, slide = (S(f + ".wav") for f in ("saucer1", "saucer2", "steam", "pour", "stir", "rattle", "slide"))
    stamp, sparkle, slip, printer, pen = (S(f + ".wav", sfx_of("secret-santa")) for f in ("stamp", "sparkle", "slip", "printer", "pen"))
    glint = S("glint.wav", sfx_of("lost-ring"))
    step = S("step.wav", sfx_of("lost-ring"))
    tick = S("tick.wav", sfx_of("the-playlist"))
    pop = S("pop.wav", sfx_of("wrong-number"))
    zoom = S("zoom.wav", sfx_of("snow-heart"))
    cheer = S("cheer.wav", sfx_of("rival"))

    def card(t, gain=-19):
        place(big, stamp, t, gain)

    def cut(t, g=-27):
        place(big, swish, t - 0.08, g)

    def steps(t0, t1, g=-24, per=.33, p=0.0):
        t = t0
        while t < t1:
            place(fx, pan(step, p), t, g)
            t += per

    # ---- HOOK: two cups; every day; alone
    for tc, w, p, g in ((c["lands"][0], sa1, -.35, -15), (c["lands"][1], sa2, .35, -14)):
        place(big, pan(w, p), tc, g)
    k = (c["alone"] - c["everyday"]) / 6
    for i in range(6):
        place(fx, tick, c["everyday"] + k * i, -19)
    place(big, whoosh, c["alone"] - .1, -28)
    cut(c["iknew"])
    place(big, zoom, c["wrong"], -24, length=.5, fade_out=.2)
    e = end("I was so wrong.") + .02
    place(big, boom, e, -17)

    # ---- a quarter past eight
    for i in range(2):
        place(fx, tick, c["eight"] + .08 + .3 * i, -16)
    place(big, bell, c["door"] - .05, -23, length=1.4, fade_out=.8)
    steps(c["door"] + .05, c["door"] + .7, -22)
    cut(c["suit"])
    card(end("Same suit,") + .01)
    card(end("same table.") + .02, -18)
    cut(c["order"])
    card(end("Two coffees, please.") + .02, -19)
    # ---- one for him, one for nobody
    cut(c["him"])
    place(fx, pan(slide, -.4), c["him"] + .05, -23)
    place(big, pan(sa1, -.3), end("One for him.") + .03, -20)
    place(fx, pan(slide, .3), at("one for nobody.") - .1, -22)
    place(big, pan(sa2, .3), end("one for nobody.") + .03, -17)
    cut(c["lost"])
    place(big, pop, at("he'd lost") - .05, -25)
    card(end("lost his wife.") + .02, -21)
    # ---- on the house, with a heart
    place(fx, printer, c["receipt"] - .02, -24, length=.6, fade_out=.15)
    place(big, pen, c["strike"], -20, length=.5, fade_out=.1)
    card(end("second cup.") + .02, -21)
    cut(c["heart"])
    place(fx, pour, c["pour"] - .1, -17)
    place(big, sparkle, end("heart on it.") + .03, -21)
    # ---- wish me luck
    cut(c["same"])
    place(big, sa1, c["same"] + .1, -27)
    place(big, glint, end("Wish me luck.") + .03, -24)
    card(end("Wish me luck.") + .02, -22)
    cut(c["luck"])
    # ---- the rush
    place(big, bell, c["rush"] - .02, -25, length=1.2, fade_out=.6)
    place(fx, steam, c["rush"] + .1, -21)
    steps(c["rush"] + .05, c["clear"] - .1, -21, .19)
    card(end("morning rush,") + .02, -20)
    cut(c["rest"], -25)
    place(fx, stir, c["rest"] + .2, -27)

    # ---- only one cup; and lipstick on the other
    cut(c["clear"])
    place(fx, rattle, c["clear"] + .1, -33, length=.5, fade_out=.2)
    card(end("Only one cup.") + .02)
    place(big, whoosh, at("on the next") - .1, -27)
    place(big, sa2, end("the next table. With") + .03, -20)
    cut(c["lipstick"], -28)
    e = end("With lipstick on it.") + .03
    place(big, boom, e, -15)
    place(big, stamp, e, -18)
    # ---- he watches
    cut(c["watched"])
    card(end("I watched.") + .02)
    cut(c["tie"])
    place(fx, slip, c["tie"] + .15, -25)
    cut(c["pick"])
    place(big, sa1, at("up the second"), -22)
    steps(c["walk"] + .05, c["seat"] - .2, -21, .35)
    cut(c["seat"], -30)
    cut(c["depends"], -30)
    place(big, glint, end("Who's asking?") + .03, -26)
    cut(c["laughed"])
    card(end("She laughed.") + .02, -21)
    cut(c["blushed"])
    card(end("He blushed.") + .02, -21)
    cut(c["tray"])
    place(big, rattle, c["wobble"], -21)
    place(big, stamp, end("dropped a tray.") + .02, -21)
    # ---- sugar
    cut(c["sugar"])
    place(fx, stir, c["sugar"] + .05, -26)
    cut(c["marry"], -28)
    card(end("marry her!") + .02, -19)

    # ---- I did.
    place(big, glint, c["ring"] + .02, -17)
    place(big, sparkle, end("Fifty-five years ago.") + .03, -21)
    place(big, stamp, end("Fifty-five years ago.") + .02, -20)
    place(big, whoosh, c["what"] - .1, -24)
    e = end("What?! We") + .02
    place(big, boom, e, -15)
    place(big, stamp, e, -19)
    # ---- five minutes apart
    cut(c["leave"])
    steps(c["leave"] + .1, c["again"] - .1, -24, .33)
    card(end("five minutes apart.") + .02, -20)
    cut(c["again"])
    card(end("me out again.") + .02, -20)
    cut(c["why"])
    place(big, whoosh, c["yes"] - .15, -27)
    place(big, sparkle, end("Her saying yes") + .03, -25)
    cut(c["once"], -31)
    place(big, sparkle, end("only do it once?") + .04, -21)

    # ---- the night; two coffees
    place(big, whoosh, c["night"] - .1, -29)
    for i in range(3):
        place(fx, tick, c["night"] + .1 + .5 * i, -17)
    place(big, pop, at("about that all"), -26)
    cut(c["made"])
    for i, tc in enumerate(c["hearts2"]):
        place(fx, pan(pour, (-.3, .3)[i]), tc - .15, -21, length=.6, fade_out=.2)
    place(big, sa1, end("two coffees. Wish") + .03, -18)
    place(big, sa2, end("two coffees. Wish") + .2, -18)
    cut(c["luck2"])
    card(end("Wish me luck.", 1) + .02, -19)
    cut(c["seat2"], -30)
    cut(c["depends2"], -30)
    e = end("Who's asking?", 1) + .03
    place(big, glint, e, -22)
    card(e, -22)
    # ---- the end
    ec = c["endcard"]
    place(big, whoosh, ec - .2, -23)
    place(big, cheer, ec + .02, -25, length=2.0, fade_out=1.2)
    for tc, g in ((.7, -18), (.9, -20), (1.6, -20)):
        card(ec + tc, g)
    place(big, pan(sa1, -.3), dur - .92, -17)                             # two coffees; and round again
    place(big, pan(sa2, .3), dur - .74, -16)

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
