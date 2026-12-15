"""Audio mix for "The Wrong Number" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Zoe (the narrator) and Leo ("Pineapple?"); the
           hook a touch hotter
  places   her room at 2 a.m.: the fridge, the air, the city far off; the
           phone close-ups: the same, quieter; the corridor in the mornings,
           with birds; the corridor at seven; the lift's hum; the building
           from outside: the city; dawn (birds) for the shower and the toast
  music    audio/score.wav, ducked under the voice, and further where a line
           must cut through
  sfx      every text: a tap for each key, a "fwip" when it goes, two soft
           notes when one comes in; the hook's flood of texts; the thumb on
           OLD JESS; NEW / OLD; emoji bubbles; NIGHT counting up; 5 MONTHS; his
           shower and his singing through the wall; the rule's three stamps;
           her phone buzzing "he wrote..."; a heartbeat; her door, his door;
           the lift's bell and doors; "On my way"... his phone buzzing; BZZZ;
           PINEAPPLE?!; ONE WALL: a thump through the wall; the text flying to
           the mast and back down next door; the shower and the singing, the
           toaster and the smoke alarm; HIM / ME; knock knock; the end card
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_wrong.py toon_edit.py audio/mix.wav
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
RT = os.path.join(HERE, "..", "..", "red-thread")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"

# where each shot is
PLACE = {
    "room": ("h_split", "s_two", "s_face1", "s_laugh", "s_m1", "s_m3", "s_ears", "s_rule", "s_then", "s_face2",
             "s_reveal", "s_sides", "s_best"),
    "phone": ("h_phone", "s_list", "s_type1", "s_reply1", "s_sorry", "s_valid", "s_next", "s_back", "s_bad", "s_ha",
              "s_falling", "s_met", "s_still"),
    "morning": ("s_m2", "s_m4"),
    "hall": ("s_door", "s_neigh2", "s_nod"),
    "lift": ("s_lift", "s_onmyway", "s_buzz", "s_buzz2", "s_pine"),
    "outside": ("s_texts",),
    "dawn": ("s_sing", "s_toast"),
    "card": ("s_end",),
}


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2, A5 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2, 5))
    LSFX, SSFX, RSFX, TSFX = (os.path.join(d, "audio", "sfx") for d in (LR, SH, RV, RT))
    at, end, ramp = ns["at"], ns["end"], ns["ramp"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX: decode(os.path.join(d, name))  # noqa: E731

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), VOICE)
    vox[: min(n, len(v))] = v[:n]
    for (p0, k0), (p1, k1), g in ((("I texted", 0), ("life.", 0), 2.5),
                                  (("Pineapple?", 1), ("Pineapple?", 1), 1.0)):
        o0, o1 = at(p0, k0) - 0.05, end(p1, k1) + 0.3
        g_env = env_from([(0, 1), (max(0.001, o0 - 0.05), 1), (max(0.002, o0), db(g)), (o1, db(g)), (o1 + 0.05, 1),
                          (dur + 1, 1)], n)
        vox *= g_env[:, None]
    # the hard "t" of "didn't." bursts out of silence and the AAC encoder overshoots it by ~5 dB: take it down
    w0, w1 = int((end("didn't.") - 0.15) * SR), int((end("didn't.") + 0.1) * SR)
    pk = w0 + int(np.argmax(np.abs(vox[w0:w1]).max(axis=1)))
    tt = (np.arange(n) - pk) / SR
    dip = 1 - (1 - db(-9)) * np.clip((tt + 0.008) / 0.004, 0, 1) * np.clip((0.03 - tt) / 0.006, 0, 1)
    vox *= dip[:, None]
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

    night = loop_to(S("night_in.wav"), n)
    night_close = loop_to(decode(os.path.join(SFX, "night_in.wav"), "lowpass=f=900"), n)
    hall = loop_to(S("hall.wav"), n)
    lift = loop_to(S("lift_hum.wav"), n)
    birds = loop_to(decode(os.path.join(A5, "birds.wav"), "highpass=f=400"), n)
    birds_far = loop_to(decode(os.path.join(A5, "birds.wav"), "highpass=f=500,lowpass=f=4000"), n)
    city = loop_to(decode(os.path.join(TSFX, "city.wav"), "lowpass=f=1200"), n)
    amb = night * db(-27) * env["room"][:, None]
    amb += night_close * db(-31) * env["phone"][:, None]
    amb += (hall * db(-29) + birds_far * db(-33)) * env["morning"][:, None]
    amb += hall * db(-28) * env["hall"][:, None]
    amb += lift * db(-23) * env["lift"][:, None]
    amb += (city * db(-26) + night * db(-32)) * env["outside"][:, None]
    amb += (night * db(-33) + birds * db(-33)) * env["dawn"][:, None]
    amb += night * db(-31) * env["card"][:, None]
    # "And his phone buzzed.": the lift falls quiet around the buzz; back for "Five months."
    qt = env_from([(0, 1), (c["bzz"] - 0.1, 1), (c["bzz"] + 0.2, 0.45), (c["reveal"], 0.45),
                   (c["reveal"] + 0.4, 1), (dur, 1)], n)
    amb *= qt[:, None]
    amb_out = amb * (1 - 0.5 * np.clip(ve / 0.05, 0, 1))[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["best"], 3), (c["best"], c["pizza"], 6), (c["pizza"], c["worries"], 3),
            (c["worries"], c["laugh"], 5), (c["laugh"], c["back"], 5), (c["back"], c["bad"], 5),
            (c["bad"], c["photos"], 4), (c["photos"], c["then"], 5), (c["then"], c["met"], 5),
            (c["falling"] - 0.1, c["face2"], 7), (c["met"], c["buzz"], 3), (c["buzz"], c["reveal"], 2),
            (c["reveal"], c["laughing"], 7), (c["laughing"], c["sides"] + 0.1, 9), (c["sides"], c["still"], 7),
            (c["still"], c["endcard"], 6), (at("life.") - 0.1, at("life.") + 0.5, 9),
            (at("made.") - 0.1, at("made.") + 0.45, 10), (at("my phone.") - 0.1, end("my phone."), 10),
            (c["every"], end("that."), 7), (c["still"] - 0.1, c["still"] + 0.5, 9)]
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
    recv, sent, taps, buzz, pop = S("recv.wav"), S("sent.wav"), S("taps.wav"), S("buzz.wav"), S("pop.wav")
    door, ding, ldoors = S("door.wav"), S("lift_ding.wav"), S("lift_doors.wav")
    toaster, smoke, knock, wallhit, route = S("toaster.wav"), S("smoke.wav"), S("knock.wav"), S("wallhit.wav"), \
        S("route.wav")
    shower_wall = decode(os.path.join(SFX, "shower.wav"), "lowpass=f=900")
    sing_wall = decode(os.path.join(SFX, "sing.wav"), "lowpass=f=800,volume=1.4")
    shower_near = decode(os.path.join(SFX, "shower.wav"), "lowpass=f=3000")
    sing_near = decode(os.path.join(SFX, "sing.wav"), "lowpass=f=2400")
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser, heartbeat = S("riser.wav", A2), S("heartbeat.wav", A2)
    glint = S("glint.wav", LSFX)
    blip = S("blip_hi.wav", RSFX)
    stamp = S("stamp.wav", SSFX)
    rng = np.random.default_rng(204)
    WN = ns["WN"]
    tap_clips = [taps[int((0.015 + 0.12 * i) * SR): int((0.015 + 0.12 * i + 0.1) * SR)] for i in range(6)]

    def card(t, gain=-15):
        place(big, stamp, t, gain)

    def typing(text, t0, t1, gain=-25):
        """a tap for each key, as the draft types on (WN.typed)"""
        last = 0
        for t in np.arange(t0, t1 + 0.02, 0.005):
            d, _ = WN.typed(text, t0, t1, t)
            k = len(d)
            if k > last:
                place(fx, tap_clips[rng.integers(0, 6)], t - 0.003, gain + rng.uniform(-2.5, 1.0))
                last = k

    def sent_(t, g=-19):
        place(fx, sent, t - 0.02, g)

    def recv_(t, g=-18):
        place(big, recv, t + 0.02, g)

    # ---- HOOK: the flood of texts; the split; "...my life."
    for i in range(10):
        tp = -1.0 + 0.24 * i
        if tp >= 0:
            (sent_ if i % 2 == 0 else recv_)(tp, -22 if i % 2 == 0 else -23)
    card(0.02, -17)
    place(big, riser, at("life.") - 1.7, -22, length=1.65)
    place(big, whoosh, c["split"] - 0.2, -18)
    for k_, t_ in enumerate((c["split"] + 0.1, c["split"] + 0.6, c["split"] + 1.1)):   # 😂 🍍 STOP 😭
        place(fx, pop, t_, -22 - k_)
    card(at("and it changed") - 0.06, -20)
    place(big, boom, at("life.") - 0.02, -13)
    card(at("life.") - 0.06, -15)

    # ---- NIGHT ONE
    place(big, whoosh, c["best"] - 0.2, -20)
    place(fx, pop, at("new number.") + 0.02, -21)                                      # NEW
    tap_t = at("thumbs") + 0.1
    place(fx, tap_clips[2], tap_t + 0.3, -14)                                           # the thumb on OLD Jess
    place(fx, pop, at("didn't.") + 0.02, -18)                                           # OLD
    place(big, swish, c["two"] - 0.08, -21)
    place(fx, blip, c["two"] + 0.05, -26)                                               # 2:04 AM
    place(big, swish, c["pizza"] - 0.08, -23)
    typing("I just ate a whole pizza. Alone. Judge me. 🍕", at("I just ate") + 0.05, c["send1"] - 0.08)
    sent_(c["send1"], -16)
    recv_(at("Not judging."), -19)
    place(big, swish, c["face1"] - 0.08, -21)
    place(big, swish, c["sorry"] - 0.08, -23)
    typing("Sorry! Wrong number 😳", c["sorry"] + 0.02, at("Sorry!") - 0.06)
    sent_(at("Sorry!"), -17)
    recv_(at("No worries."), -16)
    place(big, swish, c["laugh"] - 0.08, -22)
    place(fx, pop, at("dark.") + 0.1, -22)                                              # his 😂

    # ---- MONTHS: the rename, "On purpose", "He texted back.", the montage
    place(big, whoosh, c["next"] - 0.2, -20)
    typing("Wrong Number 📱", c["rename"] + 0.2, c["rename"] + 0.85, gain=-27)
    typing("Hi. It's me again. On purpose 🙈", at("I texted him") - 0.05, c["purpose"] - 0.08)
    sent_(c["purpose"], -19)
    recv_(at("He texted back.") + 0.05, -22)
    place(big, glint, at("He texted back.") + 0.1, -27)
    place(big, whoosh, c["every"] - 0.2, -20)
    place(fx, pop, c["every"] + 0.05, -21)
    place(fx, pop, c["every"] + 0.3, -22)
    for k_ in ("m2", "m3", "m4"):
        place(big, swish, c[k_] - 0.08, -24)
    place(fx, door, c["m2"] - 0.3, -27, length=0.6, fade_out=0.2)                         # mornings: doors, birds
    place(fx, pop, c["m3"] + 0.02, -21)
    last, lb = None, -1.0
    for t in np.arange(c["every"], c["bad"], 0.01):                                     # NIGHT counting up
        k = ns["night_count"](t)
        if last is not None and k != last and t - lb > 0.07:
            place(fx, blip, t, -32)
            lb = t
        last = k
    card(c["m4"] + 0.08, -15)                                                           # 5 MONTHS

    # ---- "Bad day." / "Tell me everything." / the neighbour / the toast
    place(big, whoosh, c["bad"] - 0.2, -22)
    sent_(at("Bad day."), -17)
    recv_(at("Tell me everything."), -21)
    place(big, swish, c["neighbor"] - 0.08, -22)
    place(fx, shower_wall, c["neighbor"] - 0.05, -24, length=c["ha"] - c["neighbor"] + 0.1, fade_out=0.2)
    place(fx, sing_wall, c["neighbor"] - 0.3, -25, length=c["ha"] - c["neighbor"] + 0.35, fade_out=0.2)
    place(fx, pop, at("Badly.") - 0.2, -21)
    place(big, swish, c["ha"] - 0.08, -22)
    tp = end("every morning.") - 0.05
    typing("Ha. Mine burns toast every morning 🍞🔥", at("Ha.") + 0.05, tp - 0.1)
    sent_(tp, -17)
    # THE RULE: three stamps; the emoji bubbles
    place(big, whoosh, c["photos"] - 0.2, -21)
    card(at("photos.") - 0.15, -14)
    place(fx, pop, at("photos.") - 0.2, -22)
    card(at("called.") - 0.15, -14)
    place(fx, pop, at("called.") - 0.2, -22)
    card(at("the rule.") - 0.05, -13)
    place(big, boom, at("the rule.") - 0.05, -19)

    # ---- "Then one night, he wrote..." the buzz, a heartbeat; "falling for a wrong number."
    place(big, whoosh, c["then"] - 0.2, -21)
    place(fx, buzz, at("wrote...") - 0.12, -17, length=0.5, fade_out=0.05)
    place(big, swish, c["falling"] - 0.08, -22)
    recv_(at("I think I'm"), -21)
    place(big, heartbeat, at("I think I'm") + 0.35, -19)
    place(fx, pop, at("a wrong number.") - 0.1, -21)                                     # ❤️ tapback
    place(big, swish, c["face2"] - 0.08, -22)
    place(big, glint, c["face2"] + 0.1, -23)

    # ---- THE DATE: the texts; her door; his door; the lift
    place(big, whoosh, c["met"] - 0.2, -21)
    sent_(at("So we finally"), -18)
    recv_(at("Saturday."), -21)
    sent_(at("corner.") - 0.1, -18)
    place(big, whoosh, c["door"] - 0.2, -21)
    place(fx, door, at("opened my") - 0.12, -13)
    place(big, swish, c["neigh2"] - 0.08, -23)
    d2 = decode(os.path.join(SFX, "door.wav"), "pan=stereo|c0=0.6*c0|c1=1.0*c1")
    place(fx, d2, at("opened his.") - 0.3, -17)
    place(big, swish, c["nod"] - 0.08, -24)
    place(big, whoosh, c["lift"] - 0.2, -21)
    place(fx, ding, c["lift"] - 0.1, -19)
    place(fx, ldoors, c["lift"] + 0.05, -17)
    place(big, swish, c["texted2"] - 0.08, -23)
    typing("On my way 😬", at("I texted, On") + 0.05, c["onmyway"] - 0.08)
    sent_(c["onmyway"], -16)
    # "And his phone buzzed."
    place(big, swish, c["buzz"] - 0.08, -23)
    place(big, buzz, c["bzz"] - 0.02, -13, length=0.48, fade_out=0.05)   # one pulse...
    card(c["bzz"] + 0.02, -16)                                                          # BZZZ
    place(big, swish, c["buzz2"] - 0.08, -24)
    place(big, buzz, end("buzzed.") - 0.02, -17, length=0.45, fade_out=0.05)  # ...and the second
    recv_(end("buzzed.") + 0.05, -21)
    place(big, swish, c["pine"] - 0.08, -24)
    card(c["say"] + 0.05, -14)                                                          # PINEAPPLE?!
    place(big, riser, c["reveal"] - 1.3, -20, length=1.28)

    # ---- THE TWIST: "Five months." "One wall."
    place(big, boom, c["reveal"] - 0.02, -15)
    place(big, whoosh, c["reveal"] - 0.2, -20)
    place(big, wallhit, c["wall"] + 0.15, -9)
    place(big, boom, c["wall"] + 0.15, -14)
    card(c["wall"] + 0.15, -13)                                                         # ONE WALL
    # the text flies to the mast and back down next door
    place(big, whoosh, c["laughing"] - 0.05, -19)
    place(fx, route, c["laughing"] + 0.5, -27)
    place(big, whoosh, c["sides"] - 0.1, -21)
    place(fx, pop, c["sides"] + 0.8, -25)
    place(fx, pop, c["sides"] + 1.2, -26)
    # the singing, the toast
    place(big, whoosh, c["sing"] - 0.2, -21)
    place(fx, shower_near, c["sing"] - 0.1, -23, length=c["toast"] - c["sing"] + 0.2, fade_out=0.25)
    place(fx, sing_near, c["sing"] - 0.25, -18, length=c["toast"] - c["sing"] + 0.3, fade_out=0.25)
    card(c["him"], -13)                                                                 # HIM
    place(big, swish, c["toast"] - 0.08, -21)
    place(fx, toaster, c["toast"] + 0.1, -17)
    place(fx, smoke, c["toast"] + 0.45, -28)
    card(c["me"], -13)                                                                  # ME
    # "He's still Wrong Number in my phone." knock knock
    place(big, whoosh, c["still"] - 0.2, -23)
    recv_(c["still"] + 0.15, -23)
    place(fx, knock, c["still"] + 0.5, -18)
    sent_(at("in my phone.") - 0.1, -18)
    place(big, swish, c["best2"] - 0.08, -22)
    place(fx, pop, c["heart"], -20)
    place(big, glint, c["heart"] + 0.1, -21)

    # ---- the end card
    ec = c["endcard"]
    place(big, whoosh, ec - 0.25, -20)
    place(big, boom, ec - 0.01, -21)
    card(ec + 0.3, -16)
    card(ec + 0.45, -18)
    place(fx, knock, ec + 2.2, -22)
    recv_(ec + 1.4, -22)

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
