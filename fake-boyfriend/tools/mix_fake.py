"""Audio mix for "The Fake Boyfriend" (numpy); every level and effect is placed from the
edit's cues and from what each shot shows.

  voice     audio/voiceover.wav: Tess (the narrator), Wes and the pushy guy; the hook a
            touch hotter
  places    the cafe (people, cups), one very quiet moment, a garden
  music     audio/score.wav, ducked under the voice
  sfx       the spoon, the chair, the kettle that is his ears, a menu, sneakers, bells
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_fake.py toon_edit.py audio/mix.wav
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

LIFT = ((4.46, 4.56, 5), (23.98, 24.33, 3), (58.86, 59.1, 3))
VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"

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
    o1 = end("good at it.") + 0.15
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
    for a_, b_, g_ in LIFT:                # words that need lifting: (from, to, dB)
        g_env *= env_from([(0, 1), (a_ - 0.1, 1), (a_ - 0.02, db(g_)), (b_ + 0.05, db(g_)), (b_ + 0.15, 1), (dur + 1, 1)], n)
    vox *= g_env[:, None]
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))
    vk = np.clip(ve / 0.05, 0, 1)

    # ---- the cafe; it holds its breath when he says her name; the garden
    cafe = env_from([(0, 1), (c["phone"] - .05, 1), (c["phone"] + .1, .25), (c["two"] - .1, .25), (c["two"], 1), (c["spoon"] - .05, 1), (c["spoon"] + .1, .15), (c["usual"], .15), (c["usual"] + .5, 1),
                     (c["never"] - .2, 1), (c["never"] + .1, .1), (c["petal"], .1), (c["petal"] + 1, .7), (c["years"] - .1, .7), (c["years"] + .1, 0), (dur + 1, 0)], n)
    out_ = env_from([(0, 0), (c["years"] - .1, 0), (c["years"] + .1, 1), (dur + 1, 1)], n)
    murmur = loop_to(S("murmur.wav", sfx_of("two-coffees")), n)
    summer = loop_to(S("summer.wav", sfx_of("last-train")), n)
    amb = murmur * db(-29) * cafe[:, None] + summer * db(-26) * out_[:, None]
    amb_out = amb * (1 - 0.5 * vk)[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["saturday"], 7), (c["saturday"], c["guy"], 5), (c["guy"], c["stood"], 5), (c["stood"], c["spoon"], 7), (c["spoon"], c["cafe"], 5), (c["cafe"], c["nothing"], 7),
            (c["nothing"], c["sat"], 5), (c["sat"], c["years"], 6), (c["years"], c["endcard"], 8.5)]
    focus_db = np.zeros(n, np.float32)
    for a_, b_, d_ in wins:
        focus_db = np.maximum(focus_db, env_from([(0, 0), (max(0.001, a_ - 0.15), 0), (max(0.002, a_), d_), (b_, d_),
                                                  (b_ + 0.15, 0), (dur + 1, 0)], n))
    focus_db *= vk
    extra = db(-focus_db)
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    from scipy.signal import butter, sosfiltfilt
    depth = env_from([(0, 0.7), (c["endcard"], 0.7), (dur, 0.3)], n)
    duck = 1 - depth * vk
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
    spoon, chair, kettle, yank, poof, heart, run, bells = (S(f + ".wav") for f in ("spoon", "chair", "kettle", "yank", "poof", "heart", "run", "bells"))
    steps = [S(f"step{i}.wav", sfx_of("our-song")) for i in (1, 2, 3)]
    stamp, sparkle = (S(f + ".wav", sfx_of("secret-santa")) for f in ("stamp", "sparkle"))
    saucer1, saucer2, slide, stir = (S(f + ".wav", sfx_of("two-coffees")) for f in ("saucer1", "saucer2", "slide", "stir"))
    glint = S("glint.wav", sfx_of("lost-ring"))
    pop, recv = (S(f + ".wav", sfx_of("wrong-number")) for f in ("pop", "recv"))
    tick = S("watch_tick.wav", sfx_of("first-date"))
    pencil = S("pencil.wav", sfx_of("library-book"))
    cheer = S("cheer.wav", sfx_of("rival"))
    door = S("door.wav", sfx_of("blinking-lights"))
    flick = S("flick.wav", sfx_of("crosswords"))

    def card(t, gain=-21):
        place(big, stamp, t, gain)

    def cut(t, g=-30):
        place(big, swish, t - 0.08, g)

    def walk(t0, t1, u, g=-17):
        i = 0
        while t0 + i * u < t1:
            place(big, pan(steps[1 + i % 2], (-.25, .25)[i % 2]), t0 + i * u, g)
            i += 1

    # ---- HOOK
    n1, n2 = at("be my boyfriend...") - .06, at("and he was") - .08
    place(big, whoosh, .0, -24)
    place(big, boom, .14, -18)
    place(big, saucer2, .16, -19)
    place(big, kettle, n1 - .55, -25)
    cut(n2, -27)
    place(big, slide, at("a little too") - .05, -17)
    place(big, saucer1, at("good at it.") + .02, -25)
    card(at("a little too") - .02, -21)
    place(big, glint, end("good at it.") + .02, -23)
    # ---- waiting
    cut(c["saturday"])
    place(big, door, c["saturday"] - .02, -24)
    walk(c["saturday"] + .1, c["phone"] - .75, .227, -20)
    card(at("blind date. All"), -22)
    cut(c["phone"])
    place(big, recv, at("Wes, and that") - .34, -23)
    place(big, recv, at("bring a") - .1, -19)
    place(big, recv, at("sunflower. Two") + .14, -20)
    for a, b in (("two", "nosun"), ("thirty", "nosun2")):
        cut(c[a])
        place(big, tick, c[a] + .05, -13, length=1.0, fade_out=.2)
        card(c[a] + (.14 if a == "two" else .47), -20)
        cut(c[b], -32)
    card(at("sunflower. Two", 1), -23)
    place(big, flick, c["nosun2"] + .9, -24)          # he ducks
    card(at("sunflower. Then"), -23)
    # ---- the guy
    cut(c["guy"])
    place(big, chair, c["guy"] + .36, -13)
    place(big, saucer1, c["guy"] + .64, -21)
    card(at("sat down. Smile,"), -21)
    cut(c["smile"])
    place(big, glint, end("Smile, gorgeous."), -19)
    cut(c["waiting"])
    card(at("someone. Yeah."), -23)
    cut(c["yeah"])
    card(at("Me. I said"), -20)
    cut(c["no"])
    card(at("no. Twice."), -18)
    card(at("Twice. He"), -16)
    place(big, boom, at("Twice. He"), -21)
    for i, k in enumerate((at("moved his chair"), at("chair closer."), at("closer. So"))):
        place(big, pan(chair, .3 - .2 * i), k - .1, (-16, -19, -19)[i])
    card(at("closer. So"), -22)
    place(big, chair, c["stood"] + .06, -19)
    walk(at("walked to the") - .08, c["late"] - 1.2, .333, -14)
    place(big, whoosh, c["yank"] - .2, -24)
    place(big, yank, c["yank"] - .1, -13)
    # ---- the fake
    cut(c["late"], -27)
    card(at("late, babe! He"), -20)
    place(big, whoosh, c["spoon"] + .05, -29)
    place(big, spoon, at("spoon. His") - .0, -9)
    place(big, kettle, c["ears"] + .02, -20)
    card(at("red. And"), -22)
    card(c["then"] + .37, -24)
    place(big, pop, c["then"] + .4, -21)
    cut(c["hi"], -32)
    card(at("honey. I got"), -20)
    place(big, slide, c["usual"] + .15, -15)
    place(big, saucer1, at("usual. Oat") + .1, -19)
    cut(c["oat"])
    card(at("latte. Two"), -23)
    for i in range(2):
        place(big, saucer2, at("Two sugars.") + .24 * i, -19)
    card(at("sugars. That"), -23)
    cut(c["thatis"], -31)
    card(at("usual. Him?"), -21)
    place(big, pop, at("usual. Him?") + .05, -20)
    cut(c["how"])
    cut(c["cafe"], -31)
    place(big, sparkle, at("She walked in,"), -27)
    card(at("He was good. And the"), -23)
    cut(c["pushy"])
    place(big, whoosh, c["poof"] - .18, -19)
    place(big, poof, c["poof"], -11)
    place(big, flick, c["poof"] + .6, -16)
    place(big, saucer2, c["poof"] + .62, -24)
    card(c["poof"] + .1, -21)
    cut(c["saved"], -31)
    # ---- the twist
    cut(c["nothing"], -32)
    card(at("Tess. I never"), -23)
    for i in range(4):
        place(big, heart, c["never"] + .2 + .5 * i, -11 + i)
    card(at("name. Then I"), -22)
    place(big, whoosh, c["saw"] + .5, -27)
    place(big, sparkle, c["petal"] + .02, -19)
    card(c["petal"] + .52, -21)
    cut(c["wes"], -32)
    m = at("trying to say") - .08
    ln = c["practiced"] - m
    place(big, whoosh, m - .1, -28)
    for a in (.08, .44, .79):                          # up
        place(big, chair, m + a * ln, -22)
    for a in (.34, .7, .985):                          # and down
        place(big, flick, m + a * ln, -18)
    card(at("forty minutes."), -21)
    cut(c["practiced"], -31)
    place(big, pencil, c["practiced"] + .1, -17, length=2.2, fade_out=.2)
    cut(c["sat"], -31)
    place(big, chair, c["sat"] + .2, -23)
    card(at("wow. That"), -21)
    place(big, sparkle, at("wow. That"), -23)
    # ---- three years later
    place(big, whoosh, c["years"] - .15, -23)
    card(at("three years ago."), -22)
    place(big, bells, c["today"], -21)
    place(big, run, c["forme"] + .02, -11)
    card(at("me. Sorry"), -21)
    cut(c["late2"], -27)
    card(at("late, babe! I got"), -21)
    place(big, cheer, c["late2"] + .3, -33, length=1.5, fade_out=.8)
    cut(c["usual2"], -32)
    ec = c["endcard"]
    place(big, whoosh, ec - .2, -24)
    place(big, cheer, ec + .02, -26, length=3.0, fade_out=1.4)
    place(big, bells, ec + .1, -25)
    for tc, g in ((.35, -19), (.7, -21), (1.2, -21)):
        card(ec + tc, g)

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
