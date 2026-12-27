"""Audio mix for "The Crosswords" (numpy); every level and effect is placed from
the edit's cues and from what each shot shows.

  voice     audio/voiceover.wav: Nell (the narrator), Arthur and Poppy; the hook a
            touch hotter
  places    the kitchen with the garden outside (birds, or nothing at all in the
            snow), his study with its clock, a street in the rain
  music     audio/score.wav, ducked under the voice, and further where a line
            must cut through
  sfx       a pencil that writes one scratch per letter, cards, the box, a drawer,
            tea, chairs, rain on an umbrella, the stamps
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_crosswords.py toon_edit.py audio/mix.wav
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

PLACE = {"rain": ("s_rained",), "study": ("s_autumn", "s_letters", "s_desk", "s_label", "s_all365", "s_byhand", "h_hook"),
         "snow": ("s_winter", "s_empty", "s_tea", "s_first", "s_good", "s_answers", "s_tome", "s_lastone", "s_never", "s_sitme", "s_sithere")}
# everywhere else is the kitchen in good weather



def pan(clip, p):
    a = (p + 1) * np.pi / 4
    return clip * np.array([np.cos(a), np.sin(a)], np.float32) * np.sqrt(2)


def lerp_(a, b, k):
    return a + (b - a) * k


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
    o1 = end("his secret.") + 0.2
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
    for a_, b_, g_ in ():                # words that need lifting: (from, to, dB)
        g_env *= env_from([(0, 1), (a_ - 0.1, 1), (a_ - 0.02, db(g_)), (b_ + 0.05, db(g_)), (b_ + 0.15, 1),
                           (dur + 1, 1)], n)
    vox *= g_env[:, None]
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))
    vk = np.clip(ve / 0.05, 0, 1)

    # ---- where each shot is, sampled every 20 ms
    where = {nm: k_ for k_, names in PLACE.items() for nm in names}
    pts = {k_: [] for k_ in ("home", "rain", "study", "snow")}
    for t in np.arange(0, dur, 0.02):
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        for k_ in pts:
            pts[k_].append((t, 1.0 if where.get(sh.fn.__name__, "home") == k_ else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k_: env_from(sm(p), n) for k_, p in pts.items()}
    summer = loop_to(S("summer.wav", sfx_of("last-train")), n)
    room = loop_to(S("room.wav", sfx_of("blinking-lights"), "lowpass=f=2500"), n)
    wind = loop_to(S("winter.wav", sfx_of("time-capsule"), "lowpass=f=1800"), n)
    clock = loop_to(S("watch_tick.wav", sfx_of("first-date")), n)
    wet = loop_to(S("rain_umbrella.wav", os.path.join(UG, "part3", "audio")), n)
    amb = (summer * db(-31) + room * db(-34)) * env["home"][:, None] + (wind * db(-33) + room * db(-31)) * env["snow"][:, None]
    amb += (room * db(-29) + clock * db(-30)) * env["study"][:, None] + wet * db(-24) * env["rain"][:, None]
    amb_out = amb * (1 - 0.5 * vk)[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["years"], 5), (c["years"], c["autumn"], 5), (c["autumn"], c["desk"], 4), (c["desk"], c["good"], 5), (c["good"], c["umbrella"], 5),
            (c["umbrella"], c["breakfast"], 6), (c["breakfast"], c["lastone"], 5), (c["lastone"], c["morning"], 5), (c["morning"], c["endcard"], 5)]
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
    scr = [S(f"scratch{i}.wav") for i in (1, 2, 3)]
    flick, lid, pour, scrape = (S(f + ".wav") for f in ("flick", "lid", "pour", "scrape"))
    stamp, sparkle, drawer = (S(f + ".wav", sfx_of("secret-santa")) for f in ("stamp", "sparkle", "drawer"))
    glint = S("glint.wav", sfx_of("lost-ring"))
    pop = S("pop.wav", sfx_of("wrong-number"))
    mug = S("mug.wav", sfx_of("snow-heart"))
    riffle = S("riffle.wav", sfx_of("library-book"))
    page = S("page.wav", sfx_of("library-book"))
    brolly = S("umbrella_open.wav", os.path.join(UG, "part3", "audio"))
    cheer = S("cheer.wav", sfx_of("rival"))

    def card(t, gain=-20):
        place(big, stamp, t, gain)

    def cut(t, g=-28):
        place(big, swish, t - 0.08, g)

    def write(t, d, n_, g=-15, b=fx):
        """one scratch a letter"""
        for i in range(n_):
            place(b, pan(scr[i % 3], .15), t + d * i / n_, g - 1.5 * (i % 2))

    # ---- HOOK
    place(big, pan(mug, -.2), .02, -26)
    place(big, lid, c["lid"], -13)
    place(big, sparkle, c["lid"] + .55, -25)
    k = (c["last"] - .12 - c["oneday"]) / 16
    for i in range(16):
        place(fx, pan(flick, -.4 if i % 2 else .4), c["oneday"] + k * i, -21)
    card(end("the next year.") + .02, -22)
    place(big, whoosh, c["last"] - .1, -28)
    e = end("his secret.") + .02
    cut(c["secret"], -30)
    place(big, boom, e, -17)

    # ---- forty-six years
    t0, t1 = c["years"], c["arthur"]
    for i in range(3):
        place(big, pop if i else page, lerp_(t0, t1, i / 3), -23)
    card(end("forty-six years,") + .02, -21)
    cut(c["arthur"])
    write(c["arthur"] + .3, 1.2, 8, -19)
    cut(c["every"], -30)
    place(fx, page, c["every"], -24)
    place(big, glint, c["every"] + .75, -28)
    cut(c["stuck"])
    card(end("I'm stuck on") + .02, -23)
    b3 = c["blank3"] + [c["without"]]
    place(fx, scrape, c["finish"] - .12, -25)
    for i, n_ in enumerate((3, 4, 4)):
        cut(b3[i], -27)
        write(b3[i] + .06, .38, n_, -18)
    cut(c["without"])
    place(fx, mug, c["without"] + .3, -27)
    # ---- autumn; winter
    cut(c["autumn"], -30)
    write(c["autumn"] + .3, 1.9, 12, -19)
    cut(c["letters"], -30)
    place(fx, page, c["letters"] + .05, -22)
    card(end("Just writing letters.") + .04, -25)
    place(big, whoosh, c["winter"] - .1, -32)
    place(fx, pour, c["tea"] + .1, -24)
    place(big, mug, end("cups of tea.") + .1, -24)
    # ---- the box
    cut(c["desk"], -31)
    place(big, drawer, c["drawer"], -17)
    cut(c["label"], -30)
    cut(c["all365"], -30)
    for i in range(3):
        place(fx, riffle, c["all365"] + .2 + .7 * i, -22)
    e = end("sixty-five crosswords.") + .03
    place(big, boom, e, -19)
    card(e, -20)
    cut(c["byhand"], -31)
    card(end("All by hand.") + .02, -24)
    # ---- the first one
    cut(c["first"])
    write(c["first"] + .4, .9, 6, -20)
    cut(c["good"], -30)
    for w, d, n_ in (("Good. Morning.", .45, 4), ("Morning. Gorgeous.", .6, 7), ("Gorgeous. The", .65, 8)):
        write(at(w) - .05, d, n_, -13)
    for i in range(3):
        place(big, glint, c["answers"] + .1 + .28 * i, -27)
    card(end("were a message.") + .02, -22)
    cut(c["tome"], -28)
    e = end("To me!") + .02
    place(big, sparkle, e, -21)
    card(e, -22)
    # ---- a year of them
    for k0, ws in (("umbrella", (("Take your umbrella.", .25, 4), ("your umbrella.", .2, 4), ("umbrella. And", .45, 8))),
                   ("cake", (("Eat the cake.", .22, 3), ("the cake. It", .2, 3), ("cake. It", .35, 4))),
                   ("dress", (("Wear the red", .24, 4), ("the red dress.", .16, 3), ("red dress. Dance", .2, 3), ("dress. Dance", .35, 5))),
                   ("dance", (("Dance around the", .28, 5), ("around the kitchen.", .3, 6), ("the kitchen. So", .14, 3), ("kitchen. So", .34, 7)))):
        place(fx, flick, c[k0] - .05, -20)
        for w, d, n_ in ws:
            write(at(w) - .05, d, n_, -17)
    place(big, brolly, c["rained"] - .02, -20)
    card(end("it rained!") + .02, -21)
    cut(c["birthday"])
    card(end("my birthday.") + .02, -21)
    place(big, whoosh, c["idid"] - .1, -26)
    card(end("So I did. For") + .02, -21)
    cut(c["breakfast"], -31)
    w = at("with my husband.")
    for i in range(8):
        place(fx, page, c["breakfast"] + (w - c["breakfast"]) * i / 8, -27)
    place(big, sparkle, w + .3, -27)

    # ---- the last one
    place(big, whoosh, c["lastone"] - .1, -31)
    place(fx, lid, c["lastone"] + .05, -24)
    for w, d, n_ in (("Never. Stuck.", .5, 5), ("Stuck. Sweetheart.", .5, 5), ("Sweetheart. I", .62, 10)):
        write(at(w) - .05, d, n_, -12)
    place(big, boom, end("Stuck. Sweetheart.") + .06, -18)
    place(big, flick, c["sitme"] + .02, -18)
    for i, tc in enumerate(c["clips"]):
        place(big, stamp, tc + .06, -20)
        place(big, glint, tc + .1, -26)
    # ---- this morning
    cut(c["morning"], -31)
    write(c["morning"] + .3, 1.6, 10, -20)
    cut(c["except_"], -30)
    place(big, glint, c["except_"] + .9, -26)
    card(end("one word.") + .02, -23)
    cut(c["poppy"])
    card(end("I'm stuck on", 1) + .02, -23)
    cut(c["easy"], -26)
    place(fx, scrape, at("Move over!") - .05, -21)
    card(end("Move over!") + .02, -20)
    # ---- the end
    ec = c["endcard"]
    place(big, whoosh, ec - .2, -23)
    place(big, cheer, ec + .02, -30, length=1.6, fade_out=1.0)
    for tc, g in ((.6, -19), (.9, -21), (1.5, -21)):
        card(ec + tc, g)
    write(ec + .9, .75, 3, -13, big)                                       # Poppy's three letters
    place(big, lid, dur - .62, -20)                                      # and round again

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
