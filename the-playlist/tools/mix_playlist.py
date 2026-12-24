"""Audio mix for "The Playlist" (numpy); every level and effect is placed from the
edit's cues and from what each shot shows.

  voice     audio/voiceover.wav: Cleo (the narrator), Dee, Max and Will; the hook
            a touch hotter
  places    the history room: a quiet class; the phone: the same class, further
            away; the hall; the kitchen; the bus stop: rain; the prom: a crowd
  music     audio/score.wav, ducked under the voice, and further where a line
            must cut through
  sfx       every song landing in the list, the wall clock, the scroll, every
            letter leaving the list, his notebook, the crowd, the stamps
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_playlist.py toon_edit.py audio/mix.wav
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
    "phone": ("h_hook", "s_one", "s_more", "s_every", "s_qmark", "s_scroll", "s_read", "s_spell", "s_again", "s_dirs",
              "s_reply"),
    "class": ("s_start", "s_clock", "s_good", "s_last", "s_scream", "s_who", "s_quiet", "s_turn", "s_hi", "s_word", "s_yes"),
    "hall": ("s_dee",),
    "kitchen": ("s_max",),
    "rain": ("s_dance",),
    "prom": ("s_end",),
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
    o1 = end("the pattern.") + 0.2
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
    for a_, b_, g_ in ((at("Will... you...") - 0.05, end("With me?"), 2.0), (at("Hi.") - 0.05, end("Hi."), 2.0),
                       (at("Yes.") - 0.05, end("Yes."), 2.0)):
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
    klass = loop_to(S("classroom.wav", sfx_of("rival"), "lowpass=f=3000"), n)
    hall = loop_to(S("hall.wav", sfx_of("rival")), n)
    rain = loop_to(S("rain.wav", sfx_of("broken-cookies")), n)
    amb = klass * db(-30) * env["class"][:, None] + klass * db(-37) * env["phone"][:, None]
    amb += hall * db(-27) * env["hall"][:, None] + room * db(-29) * env["kitchen"][:, None]
    amb += rain * db(-26) * env["rain"][:, None] + hall * db(-26) * env["prom"][:, None]
    amb_out = amb * (1 - 0.5 * vk)[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, end("the pattern.") + 0.02, 5), (c["start"], c["dee"], 5), (c["dee"], c["good"], 5),
            (c["good"], c["last"], 6), (c["last"], c["spell"], 4), (c["spell"], c["scream"], 5),
            (c["scream"], c["quiet"], 5), (c["quiet"], c["dirs"], 4), (c["dirs"], c["hi"], 5), (c["hi"], c["endcard"], 5),
            (at("The next day,"), c["clock"], 7), (at("four songs.") - 0.05, end("four songs.") + 0.02, 11),
            (at("the first word") - 0.05, end("the first word"), 9), (at("I screamed.") - 0.05, at("I screamed.") + 0.15, 9),
            (at("prom? With") - 0.05, at("prom? With") + 0.4, 7), (at("the bus stop.") - 0.05, end("the bus stop.") + 0.02, 9)]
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
    whoosh, swish, boom, riser = (S(f, d) for f, d in (("whoosh.wav", A1), ("swish.wav", A1), ("boom.wav", A1),
                                                       ("riser.wav", A2)))
    add, tick, scroll, letter = (S(f + ".wav") for f in ("add", "tick", "scroll", "letter"))
    stamp, sparkle, slip = (S(f, sfx_of("secret-santa")) for f in ("stamp.wav", "sparkle.wav", "slip.wav"))
    glint = S("glint.wav", sfx_of("lost-ring"))
    buzz, taps, bub = (S(f, sfx_of("wrong-number")) for f in ("buzz.wav", "taps.wav", "pop.wav"))
    zoom, cup = (S(f, sfx_of("snow-heart")) for f in ("zoom.wav", "mug.wav"))
    books, cheer = (S(f, sfx_of("rival")) for f in ("books.wav", "cheer.wav"))
    step = S("wetstep.wav", sfx_of("last-bus"))

    def card(t, gain=-17):
        place(big, stamp, t, gain)

    def cut(t, g=-24):
        place(big, swish, t - 0.08, g)

    # ---- HOOK: twenty-two songs; the letters are covered; a pattern
    for i, tc in enumerate(c["hook_rows"]):
        if tc + 0.1 > 0:
            place(fx, pan(add, 0.5 * (-1) ** i), tc + 0.1, -17, length=0.22, fade_out=0.08)
    place(big, zoom, at("then I noticed") - 0.1, -26, length=0.9, fade_out=0.3)
    for i, tc in enumerate(c["blocks"]):
        place(fx, bub, tc, -20)
    e = end("the pattern.") + 0.03
    place(big, boom, e, -12)
    place(big, stamp, e, -18)

    # ---- the first of April
    place(big, whoosh, c["start"] - 0.12, -25)
    place(big, buzz, c["ping"][0], -21, length=0.5, fade_out=0.15)
    card(end("April first.") + 0.02, -21)
    cut(c["one"])
    place(big, add, c["row1"] + 0.1, -18)
    place(big, swish, at("Added by:") - 0.1, -26)
    card(end("a guest.") + 0.02, -17)                                     # A GUEST?!
    # ---- another; and another; and another
    cut(c["more"])
    for i, tc in enumerate(c["rows3"]):
        place(big, pan(add, (-0.3, 0, 0.3)[i]), tc + 0.1, -26 if i == 0 else -21)
    cut(c["every"])
    for i, tc in enumerate(c["run"]):
        place(fx, pan(add, 0.4 * (-1) ** i), tc + 0.1, -21, length=0.24, fade_out=0.08)
    # ---- 7:59
    cut(c["clock"])
    tk = at("seven fifty-nine.") - 0.05
    k = 0
    while tk - 0.5 * k > c["clock"]:
        place(fx, tick, tk - 0.5 * k, -28 if tk - 0.5 * k < end("Always at") + 0.05 else -13)
        k += 1
    place(fx, tick, tk, -24)
    place(big, whoosh, c["ping"][1] - 0.75, -26)
    place(big, buzz, c["ping"][1], -20, length=0.5, fade_out=0.1)
    # ---- the suspects
    cut(c["dee"])
    card(end("Not me.") + 0.02, -18)
    card(end("to podcasts.") + 0.02, -21)
    cut(c["max"])
    place(fx, cup, c["max"] + 0.5, -26)
    card(end("a playlist?") + 0.02, -18)
    # ---- they're good; the bus stop
    cut(c["good"])
    place(big, sparkle, end("really good.") + 0.03, -25)
    place(big, whoosh, c["dance"] - 0.15, -23)
    t_ = c["dance"] + 0.15
    while t_ < c["last"] - 0.2:
        place(fx, step, t_, -19)                                          # her boots
        t_ += 0.5128
    # ---- the last day; "?"
    cut(c["last"])
    place(big, buzz, c["ping"][2], -20, length=0.5, fade_out=0.1)
    cut(c["qmark"], -27)
    place(big, add, c["qrow"] + 0.1, -21)
    place(big, boom, end("no name.") + 0.04, -17)
    place(big, swish, at("Just a question") - 0.12, -27)
    card(end("question mark.") + 0.02, -18)
    # ---- back up to the first song
    cut(c["scroll"], -27)
    a, b = c["scroll"] + 0.2, at("first song.") + 0.1
    for k in range(3):
        place(big, scroll, a + (b - a) * k / 3, -17)
    place(big, bub, end("first song.") + 0.02, -18)
    cut(c["read"], -28)
    place(big, riser, c["spell"] - 1.05, -27, length=1.0)
    card(end("first letters.") + 0.0, -23)
    # ---- the letters leave the list
    lt = ns["letter_time"]
    for w, (_, _, nl) in enumerate(ns["WORDPOS"]):
        for q in range(nl):
            place(big, pan(letter, 0.35 * (-1) ** q), lt(w, q), -20)
    place(big, stamp, c["words"][4] + 0.6, -16)                           # PROM?
    place(big, sparkle, end("With me?") + 0.05, -20)
    # ---- the scream, on the inside; a classroom
    ts = c["scream"]
    place(big, cheer, ts + 0.05, -19, length=at("On the inside.") - ts - 0.1, fade_out=0.12)
    place(big, whoosh, at("On the inside.") - 0.12, -27)
    card(end("history class.") + 0.02, -20)
    # ---- who?  Behind her a notebook goes up
    cut(c["who"], -27)
    place(big, slip, c["who"] + 0.52, -21)
    card(end("signed it.") + 0.0, -23)
    cut(c["again"], -28)
    for i in range(4):
        place(big, bub, at("the first word") + 0.12 * i, -33)
    we = end("again. Will.") + 0.03
    place(big, boom, we, -11)
    place(big, stamp, we, -17)
    place(big, whoosh, c["quiet"] - 0.05, -25)
    place(fx, zoom, at("He'd signed it") - 0.05, -30, length=0.6, fade_out=0.2)
    # ---- directions
    cut(c["dirs"], -27)
    for i, tc in enumerate(c["foc"]):
        place(big, swish, tc - 0.2, -25)
        place(big, bub, tc + 0.02, -22)
    e = end("If You Turn Around.")
    place(big, glint, e + 0.04, -21)
    # ---- she turns; his notebook comes down; Hi.
    place(big, whoosh, at("turned around.") - 0.1, -24)
    cut(c["hi"], -27)
    place(big, slip, c["hi"] + 0.12, -20)
    place(big, books, at("Hi.") - 0.12, -25, length=0.5, fade_out=0.2)
    # ---- three songs: Y, E, S
    cut(c["word"], -28)
    place(fx, taps, c["taps"][0], -20, length=end("of my own.") - c["taps"][0], fade_out=0.1)
    cut(c["reply"], -28)
    for i, tc in enumerate(c["yes3"]):
        place(big, add, tc + 0.1, -8.5)
        place(big, letter, tc + 0.14, -17)
    place(big, stamp, end("Yes.") + 0.02, -18)
    # ---- the prom
    ec = c["endcard"]
    place(big, whoosh, ec - 0.25, -21)
    place(big, cheer, ec + 0.02, -18, length=2.6, fade_out=1.4)
    card(ec + 0.7, -18)
    card(ec + 0.9, -20)
    card(ec + 1.6, -20)
    place(big, add, dur - 0.4, -13)                                       # and one more song goes on the list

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
