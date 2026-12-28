"""Audio mix for "Our Song" (numpy); every level and effect is placed from the
edit's cues and from what each shot shows.

  voice     audio/voiceover.wav: Joan (the narrator), Ray and Finn; the hook a touch
            hotter
  places    the living room (birds by day, a clock in the evening)
  music     audio/score.wav, ducked under the voice.  When it comes from the record
            it sounds like one (a narrow band, a little drive, crackle); it opens up
            when he dances, and closes again at the end of the song
  sfx       the needle, shoes on the beat, labels, keys, a broom, the stamps
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_song.py toon_edit.py audio/mix.wav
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
    o1 = end("Watch his feet.") + 0.2
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
    for a_, b_, g_ in ((37.15, 37.5, 1.5), (48.35, 48.53, 2.0), (52.55, 52.72, 1.0), (74.6, 74.72, 1.5), (53.3, 53.45, 2.0), (55.97, 56.3, 2.0), (61.76, 61.9, 2.5), (71.56, 71.75, 2.0), (62.36, 62.44, 4.0), (72.4, 72.5, 2.5), (73.44, 73.75, 2.5)):                # words that need lifting: (from, to, dB)
        g_env *= env_from([(0, 1), (a_ - 0.1, 1), (a_ - 0.02, db(g_)), (b_ + 0.05, db(g_)), (b_ + 0.15, 1),
                           (dur + 1, 1)], n)
    vox *= g_env[:, None]
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))
    vk = np.clip(ve / 0.05, 0, 1)

    # ---- the room: birds until Finn puts the needle down, then an evening
    day = env_from([(0, 0), (c["keysin"] - .05, 0), (c["keysin"] + .1, 1), (c["gone"] - .1, 1), (c["gone"] + .1, 0), (c["grandson"] - .1, 0), (c["grandson"] + .1, 1),
                    (c["y67"] - .1, 1), (c["y67"] + .1, 0), (c["always"] - .1, 0), (c["always"] + .1, 1), (c["needle"] - .1, 1), (c["needle"] + .1, 0), (dur + 1, 0)], n)
    summer = loop_to(S("summer.wav", sfx_of("last-train")), n)
    room = loop_to(S("room.wav", sfx_of("blinking-lights"), "lowpass=f=2500"), n)
    clock = loop_to(S("watch_tick.wav", sfx_of("first-date")), n)
    tick = env_from([(0, 0), (c["gone"], 0), (c["gone"] + .1, 1), (c["grandson"], 1), (c["grandson"] + .1, 0), (c["thank"] - .1, 0), (c["thank"], 1), (c["playit"], 1),
                     (c["playit"] + .3, 0), (dur + 1, 0)], n)
    crackle = loop_to(S("crackle.wav"), n)
    rec = env_from([(0, 0), (c["drop1"], 0), (c["drop1"] + .02, 1), (c["keysin"] - .1, 1), (c["keysin"], 0), (c["drop2"], 0), (c["drop2"] + .02, 1), (c["danced"], 1),
                    (c["danced"] + .8, .35), (c["ended"], .35), (c["ended"] + .6, 1), (c["thank"] - .1, 1), (c["thank"] + .3, 0), (c["endcard"], 0), (c["endcard"] + .1, .4), (dur + 1, .6)], n)
    amb = (summer * db(-31) + room * db(-34)) * day[:, None] + room * db(-31) * (1 - day)[:, None] + clock * db(-29) * tick[:, None] + crackle * db(-25) * rec[:, None]
    amb_out = amb * (1 - 0.5 * vk)[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["keysin"], 6.5), (c["keysin"], c["met"], 4), (c["met"], c["grandson"], 4), (c["grandson"], c["y67"], 5), (c["y67"], c["always"], 7),
            (c["always"], c["foot"], 4), (c["foot"], c["danced"], 9.5), (c["danced"], c["ended"], 10.5), (c["ended"], c["endcard"], 6)]
    focus_db = np.zeros(n, np.float32)
    for a_, b_, d_ in wins:
        focus_db = np.maximum(focus_db, env_from([(0, 0), (max(0.001, a_ - 0.15), 0), (max(0.002, a_), d_), (b_, d_),
                                                  (b_ + 0.15, 0), (dur + 1, 0)], n))
    focus_db *= vk
    extra = db(-focus_db)
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    from scipy.signal import butter, sosfiltfilt
    old = env_from([(0, 1), (at("but not this.") - .1, 1), (at("but not this.") + .1, 0), (c["bar0"] - .1, 0), (c["bar0"], 1), (c["danced"] - .5, 1), (c["danced"] + .15, 0),
                    (c["ended"], 0), (c["ended"] + .7, 1), (c["thank"], 1), (c["thank"] + .1, 0), (dur + 1, 0)], n)
    band = sosfiltfilt(butter(2, [260 / (SR / 2), 3600 / (SR / 2)], "band", output="sos"), mus, axis=0)
    band = np.tanh(band * 3.2) / 1.9
    mus = (mus * (1 - old)[:, None] + band * old[:, None]).astype(np.float32)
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
    needle, runout, sweep, flutter, ouch = (S(f + ".wav") for f in ("needle", "runout", "sweep", "flutter", "ouch"))
    steps = [S(f"step{i}.wav") for i in (1, 2, 3)]
    stamp, sparkle, drawer = (S(f + ".wav", sfx_of("secret-santa")) for f in ("stamp", "sparkle", "drawer"))
    glint = S("glint.wav", sfx_of("lost-ring"))
    pop = S("pop.wav", sfx_of("wrong-number"))
    mug = S("mug.wav", sfx_of("snow-heart"))
    page = S("page.wav", sfx_of("library-book"))
    flick = S("flick.wav", sfx_of("crosswords"))
    cheer = S("cheer.wav", sfx_of("rival"))
    U = ns["U"]

    def card(t, gain=-20):
        place(big, stamp, t, gain)

    def cut(t, g=-28):
        place(big, swish, t - 0.08, g)

    def feet(t0, t1, first, g=-19, b=big, u=U):
        """a shoe on every beat, the one a little louder"""
        i = 0
        while first + i * u < t1 - .02:
            t = first + i * u
            if t >= t0 - .02:
                place(b, pan(steps[(0, 2, 1)[i % 3]], (-.25, .25, 0)[i % 3]), t, g - (0 if i % 3 == 0 else 3.5))
            i += 1

    # ---- HOOK
    place(big, needle, c["drop1"], -9)
    n1, n2 = .92, at("but not this.") - .08
    place(big, whoosh, n2 - .05, -30)
    place(big, sparkle, n2 + .1, -27)
    cut(c["watch"], -27)
    card(c["watch"] + .06, -21)
    feet(c["watch"], c["keysin"], c["watch"], -16)

    # ---- it started small
    cut(c["keysin"], -30)
    place(big, drawer, c["keys"] - .05, -20)
    place(big, glint, c["keys"] + .15, -22)
    card(at("keys. His"), -20)
    cut(c["specs"])
    place(big, pop, at("glasses. Then,") + .1, -20)
    cut(c["day"])
    for i in range(5):
        place(big, pop, c["day"] + .1 + .2 * i, -27)
    cut(c["polite"], -31)
    e = end("Have we met?") + .03
    place(big, boom, e, -17)
    card(at("met? We'd") + .12, -23)
    cut(c["years58"], -30)
    card(at("fifty-eight years."), -21)
    # ---- the labels
    cut(c["labels"], -30)
    place(big, flick, c["labels"] + .55, -19)
    for k in ("cup", "door", "me"):
        place(big, stamp, c[k] + .08, -15)
        place(big, flick, c[k] + .06, -19)
    cut(c["pretty"], -31)
    card(at("pretty name."), -23)
    cut(c["learned"], -31)
    for i in range(3):
        place(fx, page, c["learned"] + .5 * i, -26)
    place(big, whoosh, c["gone"] - .1, -31)
    for i in range(4):
        place(big, glint, c["gone"] + .5 + .22 * i, -31)
    card(at("gone. I told"), -22)
    cut(c["fine"], -31)
    place(big, boom, end("I wasn't.") + .03, -21)
    # ---- the record
    cut(c["grandson"], -28)
    place(big, drawer, c["grandson"] + .35, -24)
    place(big, page, c["grandson"] + .7, -22)
    cut(c["whats"])
    place(big, sparkle, at("song. Nineteen"), -26)
    card(at("song. Nineteen"), -22)
    place(big, whoosh, c["y67"] - .1, -26)
    place(big, cheer, c["y67"] + .05, -33, length=1.3, fade_out=.6)
    cut(c["couldnt"])
    for i, d_ in enumerate((0, .21, .5, .62, .92)):
        place(big, steps[i % 3], c["couldnt"] + .08 + d_, -15)
    card(at("dance. So he"), -21)
    cut(c["broom"])
    feet(c["broom"], c["onday"], c["broom"], -18)
    for i in range(3):
        place(big, pan(sweep, (-.3, .3, 0)[i]), c["broom"] + .1 + .95 * i, -23)
    card(at("broom. And on"), -20)
    cut(c["onday"])
    place(big, cheer, c["onday"] + .1, -34, length=2.6, fade_out=1.0)
    cut(c["leading"], -26)
    card(at("leading! I always"), -20)
    cut(c["always"], -31)
    # ---- the needle; the foot
    cut(c["needle"], -30)
    place(big, needle, c["drop2"], -8)
    t = at("tap.") - .02
    one = ns["ONE"]
    place(big, steps[0], t, -15)
    for i in range(6):
        place(big, steps[0 if i % 3 == 0 else 1], one + i * U, -11 if i % 3 == 0 else -14)
    cut(c["stood"], -30)
    place(fx, page, c["stood"] + .1, -27)
    cut(c["hand"], -30)
    place(big, glint, c["hand"] + .6, -27)
    card(at("dance? And he"), -22)
    # ---- the dance: shoes on the beat, all the way
    b0 = c["bar0"]
    place(big, whoosh, c["danced"] - .2, -23)
    place(big, sparkle, c["danced"] + .1, -21)
    feet(c["danced"], c["step"], b0, -23)
    place(big, flutter, c["fall"], -14)
    feet(c["step"], c["turn"], b0, -14)
    card(at("step. Every turn."), -22)
    place(big, whoosh, c["turn"] + .15, -22)
    card(at("turn. He didn't"), -22)
    feet(c["single"], c["ouch"] - .3, b0, -22)
    place(big, whoosh, at("miss a single") - .15, -26)
    place(big, cheer, at("miss a single"), -34, length=1.2, fade_out=.6)
    place(big, ouch, c["ouch"] + .04, -13)
    card(c["ouch"] + .03, -20)
    cut(c["joan"], -30)
    place(big, boom, at("Joan. And I") + .05, -19)
    card(at("Joan. And I"), -23)
    place(big, glint, at("Joan. And I") + .15, -23)
    place(big, flick, at("my label. For") - .1, -19)
    card(at("label. For") + .08, -21)
    place(big, sparkle, at("I had my"), -23)
    # ---- the end of the song
    place(big, runout, c["end_of_song"] + .35, -17, length=c["playit"] - c["end_of_song"] - .3, fade_out=1.2)
    cut(c["thank"], -32)
    cut(c["notyet"], -32)
    place(big, sparkle, end("Not yet.") + .02, -26)
    card(at("yet. Finn?"), -23)
    cut(at("Play it again."), -28)
    card(at("it again."), -20)
    ec = c["endcard"]
    place(big, needle, ec - .2, -12)
    place(big, whoosh, ec - .2, -24)
    place(big, cheer, ec + .02, -32, length=1.6, fade_out=1.0)
    for tc, g in ((.4, -19), (.7, -21), (1.2, -21)):
        card(ec + tc, g)
    feet(ec, dur - .4, ec, -23)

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
