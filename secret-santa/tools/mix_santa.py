"""Audio mix for "The Secret Santa" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Clara (the narrator), Linda, Mark, Priya, Gary
           and Jess; the hook a touch hotter
  places   the office: the air conditioning, keyboards far off, a phone in
           another room; the table-top inserts: the same, quieter and
           duller; the flashbacks: further away still; the office at night:
           only the air; outside: the wind, the traffic far below
  music    audio/score.wav, ducked under the voice, and further where a line
           must cut through
  sfx      the hook's sparkle and the five stars; the rummage in the Santa hat
           and the slip that opens on CLARA; NEVER LUCK; every gift: the lid,
           the sparkle; the card turning over and his pen drawing the star; the
           vent's cold gust; KLARA / CLAIRE / KIARA struck out, a glint for the
           C; the needle drop and the crackle of the record; the snow globe;
           the five cards; WHO?; the stamps; every "Owen" flipping over; the
           printer, then "fixed"; her keys; the laptop's beep; the donut box;
           the five swaps; the five slips; his typing at her desk; the sticky
           notes slapped on; the office going "ooh" as she walks to IT; the
           star drawn on her slip; his drawer; the end card
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_santa.py toon_edit.py audio/mix.wav
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UG = os.path.join(HERE, "..", "..", "umbrella-girl")
LR = os.path.join(HERE, "..", "..", "lost-ring")
SH = os.path.join(HERE, "..", "..", "snow-heart")
RV = os.path.join(HERE, "..", "..", "rival")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"

# where each shot is
PLACE = {
    "office": ("s_draw", "s_vent", "s_hum", "s_know", "s_linda", "s_owen_q", "s_it", "s_mark", "s_priya", "s_gary",
               "s_jess", "s_five", "s_skip", "s_walk", "s_six"),
    "table": ("h_gifts", "h_swap", "s_y1", "s_y2", "s_y3", "s_y4", "s_y5", "s_cards", "s_swaps", "s_myname",
              "s_notes", "s_give", "s_drawer"),
    "flash": ("s_beg", "s_mark_fb", "s_broke"),
    "night": ("s_everything",),
    "outside": ("s_lamp", "s_spot", "s_end"),
}


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2))
    LSFX, SSFX, RSFX = (os.path.join(d, "audio", "sfx") for d in (LR, SH, RV))
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX: decode(os.path.join(d, name))  # noqa: E731

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), VOICE)
    vox[: min(n, len(v))] = v[:n]
    o0, o1 = 0.0, end("never luck.") + 0.3
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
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
        pl = where.get(sh.fn.__name__, "outside")
        for k_ in PLACE:
            pts[k_].append((t, 1.0 if pl == k_ else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}

    office = loop_to(S("office.wav"), n)
    office_dull = loop_to(decode(os.path.join(SFX, "office.wav"), "lowpass=f=1500"), n)
    office_far = loop_to(decode(os.path.join(SFX, "office.wav"), "lowpass=f=700"), n)
    outside = loop_to(S("outside.wav"), n)
    amb = office * db(-30) * env["office"][:, None]
    amb += office_dull * db(-34) * env["table"][:, None]
    amb += office_far * db(-33) * env["flash"][:, None]
    amb += office_far * db(-35) * env["night"][:, None]
    amb += outside * db(-27) * env["outside"][:, None]
    # the record: crackle under the vinyl reveal
    crackle = loop_to(S("crackle.wav"), n)
    cr_env = env_from([(0, 0), (c["lid4"] + 0.45, 0), (c["lid4"] + 0.6, 1), (c["y5"] - 0.1, 1), (c["y5"] + 0.1, 0),
                       (dur + 1, 0)], n)
    amb += crackle * db(-30) * cr_env[:, None]
    amb_out = amb * (1 - 0.5 * np.clip(ve / 0.05, 0, 1))[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["draw"], 4), (c["draw"], c["y1"], 5), (c["y1"], c["cards"], 5), (c["cards"], c["know"], 5),
            (c["know"], c["five"], 7), (c["five"], c["broke"], 6), (c["broke"], c["skip"], 5),
            (c["skip"], c["six"], 8), (c["six"], c["endcard"], 7), (c["draw"], c["draw"] + 1.6, 8),
            (at("luck.") - 0.1, end("never luck.") + 0.1, 9), (c["owen_q"], end("from IT?") + 0.1, 8),
            (at("just to draw") - 0.1, end("draw my name.") + 0.1, 9),
            (at("He'd already") - 0.1, end("year six.") + 0.1, 9)]
    focus_db = np.zeros(n, np.float32)
    for a_, b_, d_ in wins:                      # (windows may touch: take the deepest)
        focus_db = np.maximum(focus_db, env_from([(0, 0), (max(0.001, a_ - 0.15), 0), (max(0.002, a_), d_), (b_, d_),
                                                  (b_ + 0.15, 0), (dur + 1, 0)], n))
    focus_db *= np.clip(ve / 0.05, 0, 1)
    extra = db(-focus_db)
    mus = decode(os.path.join(A, "score.wav"))[:n]
    mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    depth = env_from([(0, 0.7), (c["endcard"], 0.7), (dur, 0.3)], n)
    duck = 1 - depth * np.clip(ve / 0.05, 0, 1)
    from scipy.signal import butter, sosfiltfilt
    mid = sosfiltfilt(butter(2, [250 / (SR / 2), 4500 / (SR / 2)], "band", output="sos"), mus, axis=0)
    dip = db(-5.0 * np.clip(ve / 0.05, 0, 1))
    mus = (mus - mid) + mid * dip[:, None]
    mus_out = mus * (duck * extra)[:, None] * db(-3.5)
    mix += mus_out
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    slip, rummage, lid, sparkle = S("slip.wav"), S("rummage.wav"), S("lid.wav"), S("sparkle.wav")
    swoosh, flip, stamp, pen = S("swoosh.wav"), S("flip.wav"), S("stamp.wav"), S("pen.wav")
    printer, ok, keys, typing = S("printer.wav"), S("ok.wav"), S("keys.wav"), S("typing.wav")
    needle, globe, drawer, shiver = S("needle.wav"), S("globe.wav"), S("drawer.wav"), S("shiver.wav")
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser = S("riser.wav", A2)
    glint = S("glint.wav", LSFX)
    ooh = S("ooh.wav", RSFX)
    marker = S("marker.wav", RSFX)

    def card(t, gain=-15):
        place(big, stamp, t, gain)

    def cut(t, g=-23):
        place(big, swish, t - 0.08, g)

    # ---- HOOK: five perfect presents; the swap; NEVER LUCK
    place(big, sparkle, 0.02, -24)
    place(big, glint, at("five years") + 0.05, -24)
    card(at("five years") - 0.06, -19)
    place(big, whoosh, c["swap"] - 0.2, -21)
    place(fx, rummage, c["swap"] - 0.05, -23)
    place(fx, slip, c["swap"] + 0.55, -18)
    place(big, glint, c["swap"] + 0.95, -24)
    place(big, riser, at("luck.") - 1.0, -24, length=0.98)
    card(at("luck.") - 0.12, -14)
    place(big, boom, at("luck.") - 0.03, -15)

    # ---- the draw
    place(big, whoosh, c["draw"] - 0.2, -21)
    place(fx, rummage, c["draw"] + 1.2, -25)
    place(fx, slip, c["draw"] + 2.3, -24)

    # ---- five years: every lid, every sparkle
    for k_ in (1, 2, 3, 4, 5):
        y_ = c["y%d" % k_]
        cut(y_, -22)
        card(y_ + 0.05, -22)                                          # the year chip
        place(fx, lid, c["lid%d" % k_] - 0.02, -17)
        place(big, sparkle, c["lid%d" % k_] + 0.05, -25)
    place(fx, flip, c["card1"] - 0.05, -21)                            # the card turns up
    place(fx, pen, end("kill this one.") - 0.08, -24)                   # ...and his star
    cut(c["vent"], -22)
    place(fx, shiver, c["vent"] + 0.05, -20)
    for x_ in (c["x1"], c["x2"], c["x3"]):                              # KLARA, CLAIRE, KIARA
        place(fx, swoosh, x_ - 0.45, -27)
        place(fx, marker, x_ - 0.02, -21, length=0.3, fade_out=0.06)
    place(fx, swoosh, c["lid3"] + 0.02, -22)                             # ...all three gone
    place(big, glint, c["withc"] + 0.02, -24)                            # with a C
    cut(c["vinyl"], -22)
    place(fx, needle, c["lid4"] + 0.45, -20)
    place(fx, globe, c["shake"], -17)
    place(big, whoosh, c["lamp"] - 0.2, -21)
    place(big, glint, c["lamp"] + 0.4, -21)

    # ---- the cards; WHO?
    cut(c["cards"], -22)
    for i in range(5):
        place(fx, flip, c["cards"] + 0.08 * i, -24 - i)
    for i in range(5):
        place(big, glint, at("signed") + (c["star_last"] - at("signed")) * i / 4, -27 + i)
    card(c["star_last"] + 0.28, -14)
    place(big, boom, c["star_last"] + 0.28, -20)

    # ---- asking around
    place(big, whoosh, c["know"] - 0.2, -22)
    card(at("So I asked") - 0.07, -16)
    cut(c["linda"], -22)
    owens = (at("Owen", 0), at("Owen", 2), at("Three.", 1), at("Four.", 1), at("Five?", 2))
    for t_ in owens:
        place(fx, flip, t_ + 0.01, -18)
    place(big, whoosh, c["beg"] - 0.2, -22)                              # flashback
    place(big, swish, c["owen_q"] - 0.08, -21)
    place(big, whoosh, c["it"] - 0.2, -22)
    place(fx, typing, c["it"] + 0.02, -27, length=c["lookup"] - c["it"] + 0.05, fade_out=0.05)
    place(fx, swoosh, c["duck"], -21)                                    # he ducks
    cut(c["mark"], -22)
    place(fx, printer, c["mark"] + 0.1, -26, length=c["mark_fb"] - c["mark"] - 0.1, fade_out=0.2)
    place(big, whoosh, c["mark_fb"] - 0.2, -22)
    place(fx, ok, c["mark_fb"] + 0.6, -19)
    cut(c["priya"], -22)
    place(fx, keys, c["priya"] + 0.35, -21)
    place(big, whoosh, c["spot"] - 0.2, -22)
    cut(c["gary"], -22)
    place(fx, ok, c["gary"] + 0.7, -21)
    card(c["twice"] - 0.07, -14)
    cut(c["jess"], -22)
    place(fx, lid, c["jess"] + 0.45, -21)
    card(at("whole team") - 0.12, -15)

    # ---- the twist
    place(big, whoosh, c["five"] - 0.2, -20)
    place(big, boom, c["five"] - 0.02, -17)
    seg = (c["myname"] - c["swapped"]) / 5
    for i in range(5):
        place(big, swish, c["swapped"] + i * seg - 0.06, -25)
        place(fx, slip, c["swapped"] + i * seg + 0.3 * seg, -21 + i * 0.5, length=0.45, fade_out=0.1)
    card(at("every single year...") - 0.07, -15)
    place(big, riser, c["myname"] - 1.3, -22, length=1.28)
    place(big, whoosh, c["myname"] - 0.2, -20)
    for i in range(5):
        place(fx, flip, c["myname"] + 0.35 + 0.14 * i, -22)
    place(big, sparkle, c["myname"] + 0.4, -20)
    card(at("draw my name.") + 0.13, -14)
    place(big, boom, at("draw my name.") + 0.13, -18)

    # ---- he noticed
    place(big, whoosh, c["broke"] - 0.2, -22)
    card(c["broke"] + 0.08, -22)                                         # TICKET #4471
    place(fx, typing, c["broke"] + 0.3, -25, length=1.5, fade_out=0.2)
    place(fx, ok, at("it was him") + 0.1, -24)
    cut(c["plants"], -22)
    card(c["plants"] + 0.05, -22)                                        # GIFT IDEAS
    for t_ in (c["n1"], c["n2"], c["n3"], c["n3"] + 0.35):               # the sticky notes, slapped on
        card(t_ + 0.02, -17)
    place(big, whoosh, c["everything"] - 0.2, -22)
    card(c["everything"] + 0.28, -15)
    place(big, swish, c["everything"] + 0.5, -26)

    # ---- year six
    place(big, whoosh, c["skip"] - 0.2, -21)
    place(fx, rummage, c["skip"] + 0.3, -24)
    place(fx, slip, c["skip"] + 1.3, -19)
    card(c["skip"] + 0.05, -20)                                          # YEAR 6
    cut(c["walk"], -22)
    place(fx, ooh, c["walk"] + 0.9, -24, length=1.8, fade_out=0.4)       # the office goes "ooh"
    place(big, whoosh, c["give"] - 0.2, -21)
    place(fx, slip, c["give"] + 0.05, -19)
    place(fx, pen, c["star2"] - 0.55, -20)
    place(big, sparkle, c["star2"] - 0.02, -20)
    cut(c["six"], -22)
    place(big, riser, c["drawer"] - 0.9, -24, length=0.88)
    place(fx, drawer, c["drawer"] - 0.02, -18)
    six_e = end("year six.")
    place(big, sparkle, six_e + 0.02, -18)                              # YEAR 6: after the word
    card(six_e + 0.01, -15)
    place(big, boom, six_e + 0.01, -16)

    # ---- the end card
    ec = c["endcard"]
    place(big, whoosh, ec - 0.25, -20)
    card(ec + 0.4, -16)
    card(ec + 0.55, -18)
    place(big, glint, ec + 1.0, -22)
    card(ec + 1.4, -20)
    card(ec + 1.55, -21)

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
