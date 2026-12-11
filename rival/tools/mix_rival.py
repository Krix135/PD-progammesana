"""Audio mix for "The Rival" (numpy); every level and effect is placed from
the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Iris (the narrator) as recorded, the hook a
           touch hotter; his note, read in his voice, with a little air round
           it (a voice in her head); her graduation speech through the hall's
           PA: a band-limited speaker and the hall's slap-back
  places   the classroom between lessons; the library at night; the exam
           hall: almost nothing, the air; the graduation hall murmuring; the
           VS screens and the cards: nothing but the music
  music    audio/score.wav, ducked under the voice, and further where a line
           must cut through (the hook, "Lucky.", the results, the note, the
           speech, the last joke)
  sfx      the hook: lightning crackling down the split, a trailer hit on the
           impact, a boom and a stamp on the VS, sparks; the cards thudding in;
           the test papers slammed down, the red pen circling, the scoreboard
           blipping (hers on the left, his on the right); his chair as he
           turns; the glint of his smile; WAR: a hit and the pencil snapping;
           the papers, the quiz, the rosette swapping; the sticky notes
           slapped down and written; the library clock spinning; his chair
           scraping out, his books thudding down; the exam clock, his eraser
           rubbing out an answer; the results thudding in; confetti for the
           win; the graduation hall, his steps, the note passed and unfolded;
           a heartbeat; the speech struck out and rewritten; the mic; the
           crowd going "ooooh" and the cheer for "yes", caps whooshing up;
           a page turning; the broken lamp buzzing and sparking
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_rival.py toon_edit.py audio/mix.wav
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UG = os.path.join(HERE, "..", "..", "umbrella-girl")
PP = os.path.join(HERE, "..", "..", "paper-planes")
FD = os.path.join(HERE, "..", "..", "first-date")
LR = os.path.join(HERE, "..", "..", "lost-ring")
SH = os.path.join(HERE, "..", "..", "snow-heart")
NS = os.path.join(HERE, "..", "..", "night-shift")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"
NOTE = "aecho=0.85:0.55:45|80:0.16|0.09,equalizer=f=250:t=q:w=1:g=-1.5"
PA = "highpass=f=230,lowpass=f=6500,equalizer=f=1800:t=q:w=1:g=3,aecho=0.8:0.7:70|130|210:0.32|0.2|0.12"

# where each shot is
PLACE = {
    "class": ("s_test1", "s_test2", "s_smile", "s_tests", "s_quiz", "s_fair", "s_lucky1", "s_lucky2"),
    "lib": ("s_lib", "s_sat", "s_empty", "s_light", "s_now", "s_swears", "s_lamp"),
    "memory": ("s_four", "s_close"),
    "exam": ("s_senior", "s_exam", "s_results"),
    "hall": ("s_stakes", "s_grad", "s_pass", "s_unfold", "s_changed", "s_speech", "s_tomorrow", "s_yes"),
    "note": ("s_note",),
    "card": ("h_vs", "s_leo", "s_war", "s_beat", "s_end"),
}


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2))
    PSFX, FSFX, LSFX, SSFX, NSFX = (os.path.join(d, "audio", "sfx") for d in (PP, FD, LR, SH, NS))
    at, end, steps_ = ns["at"], ns["end"], ns["STEPS"]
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
        (NOTE, ("I only", 0), ("every night", 2), 0.35),
        (PA, ("To Leo Hart", 0), ("tomorrow", 0), 0.6),
    ]
    for filt, (p0, k0), (p1, k1), tail in lines:
        o0, o1 = at(p0, k0) - 0.1, end(p1, k1) + tail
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
    # (the note and the speech get back the level their effects take off them; the hook a little hotter)
    for (p0, k0), (p1, k1), g in ((("He was my", 0), ("four years", 0), 2.0), (("I only", 0), ("every night", 2), 7.0),
                                  (("To Leo Hart", 0), ("tomorrow", 0), 6.0), (("He said", 0), ("yes", 0), 3.0),
                                  (("That lamp", 0), ("four years", 2), 1.0)):
        o0, o1 = at(p0, k0) - 0.05, end(p1, k1) + 0.3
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
    pts = {k: [] for k in PLACE}
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        pl = where.get(sh.fn.__name__, "card")
        for k_ in PLACE:
            pts[k_].append((t, 1.0 if pl == k_ else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}

    classroom = loop_to(S("classroom.wav"), n)
    library = loop_to(S("library.wav"), n)
    library_m = loop_to(decode(os.path.join(SFX, "library.wav"), "lowpass=f=900"), n)
    hall = loop_to(S("hall.wav"), n)
    hall_far = loop_to(decode(os.path.join(SFX, "hall.wav"), "lowpass=f=1200"), n)
    room = loop_to(S("room.wav", FSFX), n)
    # the hall goes quiet when she starts speaking, and holds its breath on "tomorrow?"
    hush = env_from([(0, 1), (c["speech"] - 0.3, 1), (c["speech"] + 0.3, 0.35), (c["tomorrow"], 0.35),
                     (c["yes"] - 0.2, 0.15), (c["yes"], 1), (dur, 1)], n)
    amb = classroom * env["class"][:, None] * db(-27)
    amb += library * env["lib"][:, None] * db(-25)
    amb += library_m * env["memory"][:, None] * db(-30)
    amb += (room * db(-28) + library * db(-33)) * env["exam"][:, None]
    amb += hall * (env["hall"] * hush)[:, None] * db(-25)
    amb += hall_far * env["note"][:, None] * db(-36)
    amb_out = amb * (1 - 0.6 * np.clip(ve / 0.05, 0, 1))[:, None]
    mix += amb_out      # the place steps back under a line

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["leo"], 4), (c["tests"], c["lucky1"], 2), (at("Lucky") - 0.1, end("Lucky") + 0.1, 3),
            (c["stakes"], c["results"], 2), (c["r1"], c["beat"], 3), (c["beat"], c["grad"], 5),
            (c["changed"], c["speech"], 2),
            (c["passed"], c["note"], 3), (c["note"], c["four"], 4), (c["speech"], c["yes"], 4), (c["yes"], c["now"], 4),
            (c["lamp"], c["last"], 4)]
    fp = [(0.0, 0.0)]
    for a_, b_, d_ in wins:
        fp += [(max(a_ - 0.15, fp[-1][0] + 0.01), 0.0), (a_, d_), (b_, d_), (b_ + 0.15, 0.0)]
    focus_db = env_from(fp, n) * np.clip(ve / 0.05, 0, 1)
    extra = db(-focus_db)
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    depth = env_from([(0, 0.7), (c["endcard"], 0.7), (dur, 0.3)], n)
    duck = 1 - depth * np.clip(ve / 0.05, 0, 1)
    # (and a dip in the voice's own band while she talks, so the punch and the air stay)
    from scipy.signal import butter, sosfiltfilt
    mid = sosfiltfilt(butter(2, [250 / (SR / 2), 4500 / (SR / 2)], "band", output="sos"), mus, axis=0)
    dip = db(-5.0 * np.clip(ve / 0.05, 0, 1))
    mus = (mus - mid) + mid * dip[:, None]
    mus_out = mus * (duck * extra)[:, None] * db(-6.0)
    mix += mus_out
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    impact, crackle, zap, slam = S("impact.wav"), S("crackle.wav"), S("zap.wav"), S("paper_slam.wav")
    marker, snap, blip_hi, blip_lo = S("marker.wav"), S("snap.wav"), S("blip_hi.wav"), S("blip_lo.wav")
    scrape, books, eraser, mic = S("scrape.wav"), S("books.wav"), S("eraser.wav"), S("mic.wav")
    ooh, cheer, confetti, flicker = S("ooh.wav"), S("cheer.wav"), S("confetti.wav"), S("flicker.wav")
    slap, spin = S("slap.wav", NSFX), S("spin.wav", NSFX)
    unfold, fold = S("paper_unfold.wav", PSFX), S("paper_fold.wav", PSFX)
    pen, page, rustle, fabric, step = S("pen.wav", FSFX), S("page.wav", FSFX), S("rustle.wav", FSFX), \
        S("fabric.wav", FSFX), S("step.wav", FSFX)
    stamp, tick = S("stamp.wav", SSFX), S("tick.wav", SSFX)
    glint = S("glint.wav", LSFX)
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser, heart = S("riser.wav", A2), S("heartbeat.wav", A2)

    def pan(clip, p):
        """p -1 (left) .. 1 (right), equal power"""
        a = (p + 1) * np.pi / 4
        return np.stack([clip.mean(1) * np.cos(a) * 1.41, clip.mean(1) * np.sin(a) * 1.41], 1).astype(np.float32)

    blip_l, blip_r = pan(blip_hi, -0.6), pan(blip_lo, 0.6)

    def steps(clip, t0, t1, rate, gain, alt=2.0):
        t, i = t0, 0
        while t < t1:
            place(fx, clip, t, gain - (i % 2) * alt)
            t += 1 / rate
            i += 1

    def pen_over(t0, t1, gain):
        t = t0
        while t < t1 - 0.1:
            ln = min(2.4, t1 - t)
            place(fx, pen, t, gain, length=ln)
            t += ln

    def card(t, gain=-15):
        place(big, stamp, t, gain)

    # ---- HOOK: lightning down the split, the hit, the VS
    place(big, crackle, 0.0, -13)
    place(big, swish, 0.0, -17)
    place(big, impact, c["impact"] - 0.01, -7)
    place(big, zap, c["impact"] + 0.05, -16)
    place(big, boom, c["vs"] - 0.01, -15)
    place(big, stamp, c["vs"] + 0.02, -10)
    place(big, swish, 0.55, -21)                                       # the name plates slide in
    place(fx, crackle, at("enemy") - 0.05, -21)
    place(fx, zap, at("for four years") + 0.02, -20)
    place(fx, crackle, at("years", 0) + 0.2, -22)
    # Leo Hart: his card, his badge flipping #1 / #2
    place(big, whoosh, c["leo"] - 0.25, -19)
    card(c["leo"] + 0.02, -14)
    place(fx, swish, at("Number one") - 0.05, -21)
    place(fx, swish, at("number two") - 0.05, -21)
    # FIRST TEST: the paper lands, the score, the red pen circling
    card(c["test1"] + 0.05, -17)                                        # FRESHMAN YEAR
    place(fx, slam, c["test1"] + 0.3, -18)
    place(fx, marker, at("ninety-eight") + 0.1, -16)
    # his 99 slams down on hers
    place(big, slam, c["slam2"] + 0.08, -11)
    place(big, boom, c["slam2"] + 0.06, -19)
    place(fx, marker, at("ninety-nine") - 0.02, -18, length=0.35)
    # he turns round; the glint
    place(fx, scrape, c["turned"] + 0.15, -22, length=0.45)
    place(fx, fabric, at("turned around") + 0.05, -20)
    place(big, glint, c["glint"] - 0.02, -13)
    # WAR: the hit, the stamp, the pencil snapping in her fist
    place(big, impact, c["war"] - 0.01, -12)
    place(big, crackle, c["war"] + 0.05, -20)
    place(big, snap, c["snap"] - 0.02, -9)
    card(c["snap"] + 0.02, -16)
    # every test: the papers slamming down; the scoreboard flying
    place(big, whoosh, c["tests"] - 0.25, -20)
    for i in range(6):
        place(fx, slam, c["tests"] + 0.05 + (c["quiz"] + 0.05 - c["tests"]) * i / 6, -17 - (i % 2) * 2)
    for ts_, who in steps_:
        if c["tests"] < ts_ < c["lucky1"]:
            place(big, blip_l if who == "iris" else blip_r, ts_, -24)
        elif ts_ < c["tests"]:
            place(big, blip_r, ts_ + 0.05, -20)
    place(fx, slam, at("quiz") - 0.25, -13)
    place(fx, slam, at("quiz") + 0.05, -13)
    for i in range(4):                                                  # the rosette swapping sides
        place(fx, swish, c["fair"] + 0.33 + 0.33 * i, -22 - i)
    # "Lucky." - her sticky note slapped down, written; his one back
    place(fx, slap, c["slap1"] - 0.03, -11)
    place(big, blip_l, c["slap1"] + 0.05, -20)
    pen_over(at("Lucky") - 0.02, at("Lucky") + 0.45, -21)
    place(fx, slap, c["slap2"] - 0.03, -11)
    place(big, blip_r, c["slap2"] + 0.05, -20)
    pen_over(c["slap2"] + 0.05, c["lib"] - 0.05, -22)
    # THE LIBRARY: the clock spinning to closing time
    place(big, whoosh, c["lib"] - 0.25, -22)
    place(fx, spin, c["lib"] + 0.5, -22)
    place(fx, spin, c["lib"] + 1.5, -23)
    place(fx, page, c["lib"] + 2.4, -24)
    # he sits down: his chair, then his books
    place(fx, scrape, at("he sat") - 0.4, -15)
    place(fx, fabric, at("he sat") - 0.1, -20)
    place(fx, books, c["thud"] - 0.02, -7)
    # twenty empty tables; "the best light"
    place(big, swish, c["empty"] - 0.1, -20)
    card(at("twenty") - 0.03, -17)
    place(fx, fabric, c["light"] + 0.1, -23)
    place(fx, glint, at("best light") + 0.28, -21)
    # SENIOR YEAR. THE FINAL EXAM: the clock; his eraser rubbing out an answer
    place(big, whoosh, c["senior"] - 0.25, -19)
    card(c["senior"] + 0.05, -14)
    place(fx, loop_to(tick, int((c["results"] - c["exam"] + 0.2) * SR)), c["exam"] + 0.05, -21,
          length=c["results"] - c["exam"] - 0.1)
    place(fx, eraser, c["exam"] + 0.05, -14, length=1.0)
    card(c["stakes"] + 0.05, -16)                                       # THE WINNER GIVES
    card(at("graduation speech") - 0.03, -13)                           # THE SPEECH
    place(fx, riser, c["results"] - 1.6, -22, length=1.9)
    # the results: 99... to 98
    place(big, whoosh, c["results"] - 0.2, -20)
    place(big, boom, c["r1"] - 0.02, -13)
    place(big, stamp, c["r1"], -11)
    place(big, boom, c["r2"] - 0.02, -16)
    place(big, stamp, c["r2"], -13)
    # "I beat him": the gold card, confetti, BY 1 POINT
    place(big, impact, c["beat"] - 0.01, -17)
    place(fx, confetti, c["fist"] + 0.05, -10)
    card(at("one point") - 0.03, -11)
    place(fx, swish, c["soft"] - 0.08, -22)
    # GRADUATION DAY: the hall, her steps up to the stage
    place(big, whoosh, c["grad"] - 0.25, -20)
    card(c["grad"] + 0.05, -14)
    steps(step, at("I walked") - 0.1, at("stage") + 0.2, 2.8, -24)
    # he passes her a note; she unfolds it
    place(fx, fabric, c["passed"] + 0.15, -18)
    place(fx, rustle, c["passed"] + 0.5, -20)
    place(fx, fold, c["thought"] - 0.3, -20)
    card(at("lucky", 1) - 0.03, -19)
    place(fx, unfold, c["thought"] + 0.32, -14)
    place(big, heart, c["four"] - 0.9, -20)
    # FOUR YEARS: into the memory
    place(big, whoosh, c["four"] - 0.25, -21)
    place(fx, page, c["close"] + 0.3, -26)
    # she strikes out her speech and writes him in
    place(big, swish, c["changed"] - 0.1, -21)
    place(fx, pen, at("changed") - 0.1, -14, length=c["speech"] - 0.55 - at("changed") + 0.1)
    place(fx, pen, c["speech"] - 0.52, -16, length=0.55)
    # the speech: the mic; the crowd "ooooh"; "yes!": the cheer, the caps flying, confetti
    place(fx, mic, c["speech"] - 0.02, -15)
    place(fx, ooh, end("tomorrow") + 0.05, -11)
    ey = end("yes")
    place(big, cheer, ey + 0.02, -11, length=1.35, fade_out=0.9)
    place(fx, cheer, ey + 1.47, -24, length=1.6, fade_out=1.0)            # (a last few claps, far back)
    place(fx, confetti, ey + 0.02, -11)
    place(fx, stamp, at("yes") + 0.05, -18)
    place(fx, swish, c["toss"] - 0.05, -24)
    place(big, whoosh, ey - 0.05, -20)
    # now: side by side in the library
    place(big, whoosh, c["now"] - 0.25, -22)
    place(fx, page, c["now"] + 0.6, -22)
    place(fx, page, c["swears"] + 0.3, -24)
    # the lamp: broken, buzzing, a spark... and out
    place(big, swish, c["lamp"] - 0.1, -22)
    place(big, flicker, c["flicker"] - 0.05, -9)
    card(at("four years", 2) - 0.03, -12)
    # the end card: the VS again, with a heart
    place(big, whoosh, c["endcard"] - 0.25, -19)
    place(big, boom, c["endcard"] - 0.01, -18)
    place(big, crackle, c["endcard"], -21)
    card(c["endcard"] + 0.3, -15)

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
