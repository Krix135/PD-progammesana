"""Audio mix for "The Class Photos" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice     audio/voiceover.wav: June (the narrator), Mr. Hale and Eli; the
            hook a touch hotter
  places    the corkboard and the prints: a quiet room; the photo shoots when
            she is small: a classroom of kids; the school corridor; the
            graduation gym: a crowd; the whispers: the gym, softer; outside
            after the ceremony: a breeze and birds
  music     audio/score.wav, ducked under the voice, and further where a line
            must cut through
  sfx       a marker squeak for every red circle; the camera (the flash
            charging, the shutter, the pop); the prints slamming down; the pink
            pen; the giggles; the envelope; AGAIN; the crowd at graduation; a
            shutter for every year Mr. Hale took the photo; the pin; the heart;
            the stamps; the end card
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_photos.py toon_edit.py audio/mix.wav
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

# where each shot is (the slams and the whispers are placed by time below)
PLACE = {
    "room": ("h_wall", "s_seven", "s_grid", "s_twelve", "s_envelope", "s_again", "s_every", "s_since", "s_final"),
    "class": ("s_six", "s_bangs", "s_next", "s_eli", "s_fourteen", "s_still", "s_sixteen", "s_purpose"),
    "hall": ("s_coinc",),
    "gym": ("s_grad", "s_hale", "s_flash", "s_hale_talk"),
    "outside": ("s_outside", "s_shy", "s_made", "s_react", "s_favor", "s_two"),
}


def pan(clip, p):
    a = (p + 1) * np.pi / 4
    return clip * np.array([np.cos(a), np.sin(a)], np.float32) * np.sqrt(2)


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    L = ns["L"]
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
    o1 = end("years.") + 0.3
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
    for a_, b_, g_ in ((c["again"] - 0.2, end("Again.", 1), 1.5), (at("Every single year.") - 0.1, end("six.", 1), 1.5),
                       (at("This time,") - 0.1, end("asked.", 1), 2.0), (at("asked.", 1) - 0.03, end("asked.", 1), 2.5)):
        g_env *= env_from([(0, 1), (a_ - 0.1, 1), (a_ - 0.02, db(g_)), (b_ + 0.05, db(g_)), (b_ + 0.15, 1),
                           (dur + 1, 1)], n)
    vox *= g_env[:, None]
    assert np.abs(vox).max() < 2.0, f"voice peak {np.abs(vox).max():.1f}: a filter blew up"
    ve = follower(vox.mean(axis=1))
    vk = np.clip(ve / 0.05, 0, 1)

    # ---- where each shot is, sampled every 20 ms
    where = {}
    for k_, names in PLACE.items():
        for nm in names:
            where[nm] = k_
    ts = np.arange(0, dur, 0.02)
    pts = {k: [] for k in list(PLACE) + ["whisper"]}
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        if sh.fn.__name__ == "fn":
            pl = "room" if t < c["grid"] else "whisper"
        else:
            pl = where.get(sh.fn.__name__, "room")
        for k_ in pts:
            pts[k_].append((t, 1.0 if pl == k_ else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}

    room = loop_to(S("room.wav", sfx_of("blinking-lights"), "lowpass=f=2500"), n)
    kids = loop_to(S("classroom.wav", sfx_of("rival"), "lowpass=f=4000"), n)
    hall = loop_to(S("hall.wav", sfx_of("rival")), n)
    hall_soft = loop_to(S("hall.wav", sfx_of("rival"), "lowpass=f=1500"), n)
    corridor = loop_to(S("classroom.wav", sfx_of("rival"), "lowpass=f=1800,aecho=0.8:0.5:90|170:0.3|0.2"), n)
    birds = loop_to(S("summer.wav", sfx_of("last-train")), n)
    amb = room * db(-31) * env["room"][:, None]
    amb += kids * db(-29) * env["class"][:, None]
    amb += corridor * db(-31) * env["hall"][:, None]
    amb += hall * db(-26) * env["gym"][:, None]
    amb += hall_soft * db(-31) * env["whisper"][:, None]
    amb += birds * db(-25) * env["outside"][:, None]
    # the hush after the flash: the gym falls away while he pulls her aside
    hush = env_from([(0, 1), (c["flash18"] + 0.3, 1), (c["flash18"] + 0.9, 0.35), (dur + 1, 0.35)], n)
    amb *= np.where(np.arange(n) / SR > c["flash18"], hush, 1.0)[:, None]
    amb_out = amb * (1 - 0.5 * vk)[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, end("years.") + 0.1, 5), (c["six"], c["seven"], 4), (c["seven"], c["grid"], 4),
            (c["grid"], c["fourteen"], 5), (c["fourteen"], c["envelope"], 4), (c["envelope"], c["grad"], 5),
            (at("Again.", 1) - 0.1, end("Again.", 1) + 0.1, 7),
            (c["grad"], c["hale_talk"], 4),
            (at("Twelve years,", 1) - 0.1, end("June.") + 0.1, 7),
            (at("Every single year.") - 0.1, end("six.", 1) + 0.1, 7),
            (c["outside"], c["favor"], 5), (at("I was too shy") - 0.1, end("every picture.") + 0.1, 7),
            (c["favor"], c["final"], 5), (at("This time,") - 0.1, end("asked.", 1) + 0.1, 8),
            (at("two of us.") - 0.05, end("two of us.") + 0.02, 8), (at("asked.", 1) - 0.08, end("asked.", 1) + 0.1, 12)]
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
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser, pen = S("riser.wav", A2), S("pen.wav", A2)
    shutter, whine, pop = S("shutter.wav"), S("flash_whine.wav"), S("flash_pop.wav")
    marker, slam = S("marker.wav", sfx_of("rival")), S("paper_slam.wav", sfx_of("rival"))
    ooh, cheer = S("ooh.wav", sfx_of("rival")), S("cheer.wav", sfx_of("rival"), "lowpass=f=3500")
    glint = S("glint.wav", sfx_of("lost-ring"))
    stamp, sparkle, slip, rummage = (S(f, sfx_of("secret-santa")) for f in
                                     ("stamp.wav", "sparkle.wav", "slip.wav", "rummage.wav"))
    pin = S("pin.wav", sfx_of("red-thread"))
    zoom = S("zoom.wav", sfx_of("snow-heart"))
    bub = S("pop.wav", sfx_of("wrong-number"))

    def card(t, gain=-15):
        place(big, stamp, t, gain)

    def cut(t, g=-23):
        place(big, swish, t - 0.08, g)

    def squeak(t, p=0.0, g=-22, length=0.3):
        place(fx, pan(marker, p), t, g, length=length)

    def snap(t, g=-14, flash=True, charge=True, p=0.0):
        """the camera: the flash charging, the shutter, the pop"""
        if charge:
            place(fx, pan(whine, p), t - 1.12, g - 18, length=1.1)
        place(big, pan(shutter, p), t - 0.06, g)
        if flash:
            place(big, pan(pop, p), t, g - 2)

    def slot_pan(age, final=False):
        x = L.slot_of(age, final=final)[0]
        return float(np.clip((x - 540) / 600, -0.7, 0.7))

    # ---- HOOK: the wall; a circle round the same boy in every photo
    place(big, shutter, 0.0, -18)
    for i, tc in enumerate(c["circles_hook"]):
        squeak(tc - 0.02, slot_pan(6 + i), -24 + 0.3 * i, length=0.19)
    card(at("twelve years.") - 0.05, -14)                                 # 12 YEARS
    place(big, boom, at("twelve years."), -18)

    # ---- age 6
    place(big, whoosh, c["six"] - 0.22, -21)
    snap(c["flash6"], -14)
    cut(c["bangs"], -24)
    card(at("Crooked") - 0.02, -18)                                       # CROOKED BANGS
    card(at("Two missing") - 0.02, -18)                                   # 2 MISSING TEETH
    cut(c["next"], -24)
    card(at("never even") - 0.05, -18)                                    # NEVER TALKED
    cut(c["eli"], -24)
    place(big, glint, c["name"] + 0.02, -21)                              # Eli.

    # ---- 7 8 9 10: the prints slam down
    for i, ts_ in enumerate(c["slams"]):
        place(big, slam, ts_ - 0.03, -14 - i * 0.5)
        if i == 0:
            place(big, whoosh, ts_ - 0.25, -22)
        else:
            card(ts_ + 0.25, -17)                                         # 8 / 9 / 10
    card(at("again.") - 0.02, -16)                                        # AGAIN
    squeak(c["circle7"], 0.1, -20, length=0.38)

    # ---- the grid: new classrooms, new haircuts, same boy
    place(big, whoosh, c["grid"] - 0.22, -20)
    sb = at("Same boy.", 1)
    for k_, p_ in enumerate((-0.4, 0.4, -0.4, 0.4)):
        squeak(sb + 0.05 * k_, p_, -22, length=0.3)
    card(sb - 0.02, -15)                                                  # SAME BOY
    card(at("Always on") - 0.02, -18)                                     # ALWAYS ON MY LEFT
    place(big, whoosh, at("Always on") - 0.1, -26)

    # ---- 12: the pink pen
    cut(c["twelve"], -23)
    hk0, hk1 = at("my friends") - 0.1, at("photo boyfriend.") - 0.1
    place(fx, pen, hk0, -20, length=hk1 - hk0, fade_out=0.1)              # the heart
    place(fx, pen, hk1 - 0.05, -21, length=c["fourteen"] - 0.3 - hk1)      # "photo bf"
    place(fx, pan(ooh, 0.2), at("photo boyfriend.") + 0.15, -20)          # the giggles
    card(at("photo boyfriend.") - 0.05, -16)                              # PHOTO BOYFRIEND

    # ---- 14: braces; the worst haircut; still there
    cut(c["fourteen"], -23)
    snap(c["fourteen"] + 0.05, -19, charge=False, flash=False)
    card(at("braces") - 0.02, -17)                                        # BRACES
    card(at("worst haircut") - 0.05, -17)                                 # WORST HAIRCUT EVER
    cut(c["still"], -24)
    card(at("still there.") - 0.05, -18)                                  # STILL THERE

    # ---- 16: the end of the row, on purpose
    cut(c["sixteen"], -23)
    card(at("the very end") - 0.05, -18)                                  # THE VERY END
    cut(c["purpose"], -24)
    card(at("On purpose.") - 0.02, -15)                                   # ON PURPOSE
    place(big, sparkle, at("purpose.") + 0.1, -24)

    # ---- the envelope; AGAIN.
    env_ = c["envelope"]
    place(big, whoosh, env_ - 0.22, -21)
    place(fx, rummage, env_ + 0.1, -18, length=0.5, fade_out=0.15)        # the flap
    place(fx, slip, env_ + 0.45, -16)                                     # the photo slides out
    place(big, riser, c["again"] - 0.9, -26, length=0.88)
    ag = c["again"]
    card(ag - 0.02, -13)                                                  # AGAIN.
    place(big, boom, ag, -16)
    squeak(ag + 0.02, 0.0, -18, length=0.4)

    # ---- coincidence; graduation
    cut(c["coinc"], -23)
    card(at("coincidence.") - 0.1, -18)                                   # COINCIDENCE?
    gr = c["grad"]
    place(big, whoosh, gr - 0.22, -20)
    gh = c["grad_hit"]
    card(gh - 0.02, -14)                                                  # GRADUATION
    place(big, boom, gh, -17)
    place(fx, cheer, gh + 0.05, -20, length=2.6, fade_out=1.4)
    card(at("The last class") - 0.02, -18)                                # THE LAST PHOTO

    # ---- Mr. Hale: a shutter for every year he took the photo
    cut(c["hale"], -23)
    ht, tb = at("had taken"), end("every single one.") + 0.2
    for i in range(13):
        ty = ht + (tb - ht) * i / 12
        place(fx, pan(shutter, 0.3 * np.sin(i * 1.7)), ty - 0.06, -22 + 0.25 * i)
    card(at("every single one.") - 0.05, -17)                             # EVERY SINGLE ONE

    # ---- the last class photo: the flash; he pulls her aside
    f18 = c["flash18"]
    snap(f18, -12)
    cut(c["flash"] + 0.02, -26)
    card(at("pulled me") - 0.05, -18)                                     # PULLED ME ASIDE

    # ---- "Twelve years, that boy has asked me the same thing."
    cut(c["hale_talk"], -24)
    card(at("Twelve years,", 1) + 0.1, -16)                               # 12 YEARS
    for w in ("w6", "w10", "w14", "w17"):
        cut(c[w], -24)
    card(at("asked me") - 0.02, -17)                                      # HE ASKED
    place(fx, bub, c["please"] - 0.03, -22)                               # the speech bubble

    # ---- every single year; since he was six
    place(big, whoosh, c["every"] - 0.22, -21)
    card(at("Every single year.") - 0.02, -16)                            # EVERY. SINGLE. YEAR.
    place(big, zoom, c["since"] + 0.02, -20, length=1.0, fade_out=0.3)   # into the first photo
    card(at("Since he was six.") + 0.1, -16)                              # SINCE HE WAS 6
    place(big, glint, end("six.", 1) + 0.04, -20)

    # ---- outside; too shy; every picture
    place(big, whoosh, c["outside"] - 0.22, -21)
    card(at("cap and gown.") - 0.05, -17)                                 # ELI
    cut(c["shy"], -24)
    card(at("too shy") - 0.02, -17)                                       # TOO SHY
    cut(c["made"], -24)
    cut(c["react"], -24)
    card(at("every picture.") - 0.05, -16)                                # EVERY PICTURE
    place(big, sparkle, end("every picture.") - 0.1, -23)

    # ---- the favor; the last photo
    cut(c["favor"], -23)
    card(at("a favor") - 0.05, -16)                                       # A FAVOR
    cut(c["two"], -23)
    card(at("two of us.") - 0.05, -17)                                    # JUST THE TWO OF US
    ff = max(c["flash_final"], end("two of us.") + 0.04)                  # just after "us."
    place(big, riser, ff - 0.9, -27, length=0.86)
    snap(ff + 0.04, -12)
    place(big, boom, ff + 0.02, -18)
    place(fx, slip, c["final"] + 0.05, -27)                               # the print drops in...
    place(big, pin, c["pin"] - 0.02, -19)                                 # ...and is pinned up
    squeak(c["heart"], 0.15, -26, length=0.45)                            # the heart
    place(big, sparkle, end("asked.", 1) + 0.05, -22)
    card(at("who asked.") - 0.25, -14)                                    # I ASKED

    # ---- end card
    ec = c["endcard"]
    place(big, whoosh, ec - 0.25, -22)
    card(ec + 0.4, -16)
    card(ec + 0.55, -18)
    place(big, glint, ec + 1.0, -22)
    card(ec + 1.4, -20)
    card(ec + 1.55, -21)
    place(big, shutter, dur - 0.45, -20)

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
