"""Audio mix for "The Time Capsule" (numpy); every level and effect is placed
from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Ivy (the narrator), Ivy and Theo at ten, Theo's
           notes at 11, 13, 16 and 19, Theo now; the hushed hook a touch
           hotter, and his letter ("Dear Ivy... I'm right behind you.") too
  places   the hill now: a breeze in the grass, the oak's leaves, birds; the
           ground close-ups: the same breeze, far off; 2016: the hill, softer
           and older; THAT WINTER: a cold street; the map: almost nothing;
           the rain on the hill (the swing at ten, Theo at 13); dusk at 19:
           crickets; the end card
  music    audio/score.wav, ducked under the voice, and further where a line
           must cut through (the hook, the promise, the notes, the letter,
           "Happy birthday, Ivy.")
  sfx      the hook: the lid prised off, the zip bags, BEFORE ME; 2016: the
           tin into the hole, the soil, OPEN AT 20, the pinkies hooking;
           THAT WINTER: a car door, the minivan pulling away; the map: the
           route drawn, the pins; the swing creaking; 2026: her steps, the
           swing still settling (no wind), 1 2 3, her hand on soft dirt, the
           footprints, the dig, the trowel on the lid, the lid; her letter,
           his envelope, the photo; NOT OURS; nine bags popping in; each year:
           a car door, a bag lowered, keys, the rain, the crickets, the note
           unfolded and written; the nine notches; 9 YEARS; his envelope
           opened; his pencil; right behind you: everything drops out but a
           heartbeat; the turn; the candle; a new tin into the ground; the
           pinkies again; the end card
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_capsule.py toon_edit.py audio/mix.wav
"""
import json
import math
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
LB = os.path.join(HERE, "..", "..", "last-bus")
RV = os.path.join(HERE, "..", "..", "rival")
BK = os.path.join(HERE, "..", "..", "library-book")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"

# where each shot is
PLACE = {
    "hill": ("h_face", "s_thought", "s_back", "s_steps", "s_never", "s_turn", "s_standing", "s_happy", "s_missed",
             "s_y11", "s_y16"),
    "close": ("h_open", "h_bags", "s_dirt", "s_dig", "s_inside", "s_items", "s_something", "s_note", "s_n11",
              "s_n13", "s_n16", "s_n19", "s_nine", "s_opened", "s_letter", "s_cupcake", "s_new", "s_thirty"),
    "past": ("s_tenth", "s_buried", "s_wed", "s_pinky", "s_pinky2", "s_wrote"),
    "street": ("s_winter",),
    "map": ("s_miles",),
    "rain_old": ("s_lost",),
    "rain": ("s_y13",),
    "dusk": ("s_y19",),
    "card": ("s_end",),
}


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2, A5 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2, 5))
    PSFX, FSFX, LSFX, SSFX, BSFX, RSFX, KSFX = (os.path.join(d, "audio", "sfx") for d in (PP, FD, LR, SH, LB, RV, BK))
    at, end, ramp, ease_io = ns["at"], ns["end"], ns["ramp"], ns["ease_io"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX: decode(os.path.join(d, name))  # noqa: E731

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), VOICE)
    vox[: min(n, len(v))] = v[:n]
    for (p0, k0), (p1, k1), g in ((("I opened", 0), ("before me.", 0), 1.5),
                                  (("Dear Ivy.", 0), ("behind you.", 0), 1.0),
                                  (("Happy birthday,", 0), ("Ivy.", 2), 0.8)):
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

    breeze = loop_to(S("breeze.wav"), n)
    breeze_far = loop_to(decode(os.path.join(SFX, "breeze.wav"), "lowpass=f=1200"), n)
    breeze_old = loop_to(decode(os.path.join(SFX, "breeze.wav"), "highpass=f=180,lowpass=f=4000"), n)
    birds = loop_to(decode(os.path.join(A5, "birds.wav"), "highpass=f=400"), n)
    birds_old = loop_to(decode(os.path.join(A5, "birds.wav"), "highpass=f=500,lowpass=f=5000"), n)
    winter = loop_to(S("winter.wav"), n)
    winter_far = loop_to(decode(os.path.join(SFX, "winter.wav"), "lowpass=f=600"), n)
    rain = loop_to(decode(os.path.join(BSFX, "rain.wav"), "highpass=f=250"), n)
    rain_old = loop_to(decode(os.path.join(BSFX, "rain.wav"), "highpass=f=300,lowpass=f=4500"), n)
    crickets = loop_to(S("crickets.wav", FSFX), n)
    amb = (breeze * db(-25) + birds * db(-34)) * env["hill"][:, None]
    amb += (breeze_far * db(-29) + birds * db(-40)) * env["close"][:, None]
    amb += (breeze_old * db(-29) + birds_old * db(-35)) * env["past"][:, None]
    amb += winter * db(-24) * env["street"][:, None]
    amb += winter_far * db(-35) * env["map"][:, None]
    amb += (rain_old * db(-27) + breeze_old * db(-33)) * env["rain_old"][:, None]
    amb += (rain * db(-26) + breeze * db(-31)) * env["rain"][:, None]
    amb += (crickets * db(-29) + breeze * db(-32)) * env["dusk"][:, None]
    amb += (breeze * db(-29) + birds * db(-37)) * env["card"][:, None]
    # "I'm right behind you.": the world drops away, and comes back as she turns
    qt = env_from([(0, 1), (c["behind"] - 0.1, 1), (c["behind"] + 0.5, 0.2), (c["whip"], 0.2),
                   (c["whip"] + 0.7, 1), (dur, 1)], n)
    amb *= qt[:, None]
    amb_out = amb * (1 - 0.5 * np.clip(ve / 0.05, 0, 1))[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["face"], 3), (c["face"], c["tenth"], 6), (c["tenth"], c["pinky"], 5), (c["pinky"], c["winter"], 3),
            (c["winter"], c["back"], 2), (c["back"], c["note"], 2), (c["note"], c["n11"], 4),
            (c["n11"], c["y13"], 3), (c["y13"], c["n13"], 2), (c["n13"], c["y16"], 3), (c["y16"], c["n16"], 2),
            (c["n16"], c["y19"], 3), (c["y19"], c["n19"], 2), (c["n19"], c["nine"], 3), (c["nine"], c["letter"], 2),
            (c["letter"], c["turn"], 4), (c["turn"], c["standing"], 2), (c["standing"], c["happy"], 8),
            (c["happy"], c["missed"], 4),
            (c["missed"], c["endcard"], 2)]
    focus_db = np.zeros(n, np.float32)
    for a_, b_, d_ in wins:                      # (windows may touch: take the deepest)
        focus_db = np.maximum(focus_db, env_from([(0, 0), (max(0.001, a_ - 0.15), 0), (a_, d_), (b_, d_),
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
    mus_out = mus * (duck * extra)[:, None] * db(-1.0)
    mix += mus_out
    mix += vox

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    tin_lid, tin_thud, clonk, crinkle = S("tin_lid.wav"), S("tin_thud.wav"), S("clonk.wav"), S("crinkle.wav")
    creak, soil, leafstep, car_door = S("creak.wav"), S("soil.wav"), S("leafstep.wav"), S("car_door.wav")
    car_away, flame = S("car_away.wav"), S("flame.wav")
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser, heartbeat = S("riser.wav", A2), S("heartbeat.wav", A2)
    glint, tink, keys = S("glint.wav", LSFX), S("tink.wav", LSFX), S("keys.wav", LSFX)
    dig, sand = S("dig.wav", LSFX), S("step.wav", LSFX)
    unfold, peel, fabric, pat = S("paper_unfold.wav", PSFX), S("peel.wav", FSFX), S("fabric.wav", FSFX), \
        S("pat.wav", FSFX)
    pen = decode(os.path.join(FSFX, "pen.wav"), "highpass=f=600")
    pencil = S("pencil.wav", KSFX)
    blip = S("blip_hi.wav", RSFX)
    stamp = S("stamp.wav", SSFX)
    rng = np.random.default_rng(10)

    def card(t, gain=-15):
        place(big, stamp, t, gain)

    def write(spans, gain=-19, clip=None):
        """a pencil or a pen, for each (t0, t1) the hand is writing"""
        clip = pencil if clip is None else clip
        for t0, t1 in spans:
            L = t1 - t0
            if L < 0.05:
                continue
            off = int(rng.uniform(0, max(0.01, len(clip) / SR - L - 0.05)) * SR)
            seg = clip[off:]
            if len(seg) / SR < L + 0.04:                 # a long line: loop the clip
                seg = loop_to(clip, int((L + 0.1) * SR))
            place(fx, seg, t0, gain, length=L + 0.04)

    def creaks(angle, t0, t1, g0=-22, d=0.012):
        """one creak each time the swing turns (where its angle stops and goes back)"""
        prev, prev_v = angle(t0), 0.0
        for t in np.arange(t0 + d, t1, d):
            a = angle(t)
            vv = a - prev
            if prev_v != 0 and np.sign(vv) != np.sign(prev_v):
                amp = min(1.0, abs(a) / 9.0)
                if amp > 0.15:
                    place(fx, creak, t - 0.18, g0 + 20 * math.log10(max(amp, 0.05)))
            prev, prev_v = a, vv if vv != 0 else prev_v

    # ---- HOOK: the lid prised off, the zip bags, BEFORE ME
    place(fx, tin_lid, c["lid"] - 0.2, -12)
    place(fx, fabric, 0.05, -26)
    place(big, swish, c["bags"] - 0.08, -20)
    place(fx, crinkle, c["bags"] + 0.04, -13)
    place(big, riser, c["hit"] - 1.65, -22, length=1.62)
    place(big, swish, c["face"] - 0.06, -21)
    place(big, boom, c["hit"] - 0.02, -13)
    card(c["hit"], -15)

    # ---- 2016: the oak, the tin into the hole, the soil, OPEN AT 20, the pinkies
    place(big, whoosh, c["tenth"] - 0.22, -19)
    place(big, glint, c["tenth"] + 0.05, -26)
    place(big, swish, c["buried"] - 0.08, -23)
    place(fx, tin_thud, c["drop"] + 0.42, -14)
    place(fx, soil, c["drop"] + 0.58, -15)
    place(big, swish, c["wed"] - 0.08, -23)
    card(c["wed"] + 0.15, -15)                                                  # OPEN AT 20
    place(big, swish, c["pinky"] - 0.08, -23)
    place(fx, fabric, c["pinky"] + 0.1, -22)                                    # his hand comes up
    place(big, swish, c["pinky2"] - 0.06, -22)
    place(fx, tink, c["link"] - 0.02, -16)                                      # the little fingers hook
    place(big, glint, c["link"] + 0.1, -21)
    card(c["link"] + 0.05, -16)                                                 # PROMISE

    # ---- THAT WINTER: the van door; the minivan pulls away; the map
    place(big, whoosh, c["winter"] - 0.22, -20)
    place(fx, car_door, c["winter"] + 0.45, -19)
    place(fx, car_away, c["drive"] - 0.4, -13)
    place(big, swish, c["miles"] - 0.08, -22)
    place(fx, pat, c["miles"] + 0.1, -22)                                       # pin A
    write([(c["miles"] + 0.12, c["lost"] - 0.2)], -23, clip=pen)                # the route
    place(fx, pat, c["lost"] - 0.2, -20)                                        # pin B
    for i in range(6):                                                          # the counter running up
        place(fx, blip, c["miles"] + 0.15 + i * (c["lost"] - c["miles"] - 0.35) / 6, -33 - (i % 2))
    # alone on the swing, in the rain
    place(big, whoosh, c["lost"] - 0.22, -23)
    creaks(lambda tt: 7 * math.sin((tt - c["lost"]) * 1.6), c["lost"], c["thought"], g0=-19)
    place(big, swish, c["thought"] - 0.08, -24)

    # ---- 2026: back alone; the swing still settling (no wind); 1, 2, 3
    place(big, whoosh, c["back"] - 0.22, -20)
    sw = ns["swing_settle"](c["back"] - 1.5)
    creaks(sw, c["back"], c["dirt"], g0=-17)
    walk_x = ns["walk_x"]
    last = None
    for t in np.arange(c["back"], c["steps"], 0.01):
        x = walk_x(1150, 760, c["back"], c["steps"] + 0.4, t)
        k = int(((1150 - x) / (880 * 0.42)) * 2)
        if last is not None and k != last:
            place(fx, leafstep, t, -19 - (k % 2) * 2)
        last = k
    for s_ in ("step1", "step2", "step3"):
        place(fx, leafstep, c[s_] + 0.08, -15)
        place(fx, leafstep, c[s_] + 0.3, -17)
        card(c[s_], -14)
    # the soft dirt; FOOTPRINTS?; the dig; the trowel on the lid; the lid
    place(big, whoosh, c["dirt"] - 0.22, -21)
    place(fx, sand, c["touch"] + 0.05, -12)
    place(fx, sand, c["touch"] + 0.25, -18)
    place(big, heartbeat, c["prints"] + 0.1, -15)
    card(c["prints"] + 0.2, -16)                                                # FOOTPRINTS?
    t_dig = c["dug"] + 1.1
    place(big, swish, t_dig - 0.06, -24)
    place(fx, dig, t_dig, -12, length=c["inside"] - t_dig - 0.15, fade_out=0.1)
    place(fx, clonk, c["inside"] - 0.22, -12)
    place(fx, tin_lid, c["inside"] - 0.3, -10)
    # her letter, his letter, the photo
    place(big, swish, c["my"] - 0.06, -22)
    place(fx, unfold, c["my"] + 0.05, -16)
    place(big, swish, c["his"] - 0.06, -22)
    place(fx, peel, c["his"] + 0.02, -19)
    place(big, swish, c["photo"] - 0.06, -22)
    place(big, glint, c["photo"] + 0.1, -23)
    # something that wasn't there before: NOT OURS; nine bags pop in
    place(big, swish, c["something"] - 0.08, -23)
    place(fx, crinkle, c["something"] + 0.25, -17, length=0.6)
    place(big, boom, c["wasnt"] - 0.02, -16)
    card(c["wasnt"] + 0.05, -14)                                                # NOT OURS
    place(big, whoosh, c["note"] - 0.22, -22)
    last = 0
    for t in np.arange(c["spread"], c["y11"], 0.01):
        nn = int(9 * ease_io(ramp(t, c["spread"], c["y11"] - 0.15)) + 0.5)
        if nn > last:
            off = int(rng.uniform(0, 0.6) * SR)
            place(fx, crinkle[off:], t, -18 - (nn % 2) * 2, length=0.16, fade_out=0.06)
            place(fx, blip, t + 0.01, -30)
            last = nn

    # ---- the years: each visit, then the note
    place(big, whoosh, c["y11"] - 0.22, -21)
    place(fx, car_door, c["y11"] + 0.1, -24)
    place(fx, crinkle, c["y11"] + 0.4, -22, length=0.55)                       # the bag lowered in
    place(big, whoosh, c["y13"] - 0.22, -21)
    place(big, whoosh, c["y16"] - 0.22, -21)
    place(fx, car_door, c["y16"] + 0.02, -23)
    place(fx, keys, c["y16"] + 0.25, -19)                                       # GOT MY LICENSE
    place(big, whoosh, c["y19"] - 0.22, -21)
    creaks(lambda tt: 4 * math.sin(1.4 * (tt - c["y19"])), c["y19"], c["n19"], g0=-20)
    sent_span = ns["sent_span"]
    for age, t0, sents, clip, g in (
            (11, c["n11"], [("You weren't", "here."), ("Mom drove", "hours."), ("See you", "year.")], pencil, -18),
            (13, c["n13"], [("Still", "waiting."), ("I grew", "inches.")], pen, -21),
            (16, c["n16"], [("Got my", "license."), ("Drove here", "myself.")], pen, -21),
            (19, c["n19"], [("One more", "Ivy.")], pen, -21)):
        place(big, swish, t0 - 0.06, -23)
        place(fx, unfold, t0 + 0.02, -19)
        write([sent_span(a_, b_) for a_, b_ in sents], g, clip=clip)

    # ---- nine notches; 9 YEARS; "And I never knew."
    place(big, whoosh, c["nine"] - 0.22, -21)
    last = 0
    for t in np.arange(c["count"], c["nine_w"] + 0.5, 0.01):
        k = int(9.4 * ramp(t, c["count"], c["nine_w"] + 0.4))
        if k > last and k <= 9:
            place(fx, tink, t, -27 + k * 0.5)
            last = k
    place(big, boom, c["nine_w"] - 0.02, -14)
    card(c["nine_w"] + 0.02, -14)
    place(big, swish, c["never"] - 0.08, -25)
    place(fx, pat, c["tear"] + 0.95, -30)                                       # the tear on the paper

    # ---- his envelope; the one he wrote at ten; his pencil; RIGHT BEHIND YOU
    place(big, swish, c["opened"] - 0.08, -23)
    place(fx, peel, c["env"] - 0.02, -15)
    place(fx, unfold, c["env"] + 0.5, -18)
    place(big, whoosh, c["wrote"] - 0.22, -21)
    place(big, glint, c["wrote"] + 0.05, -26)
    place(big, swish, c["letter"] - 0.08, -23)
    write([sent_span("Dear", "Ivy."), sent_span("If you're", "this..."), sent_span("I'm right", "you.")], -17)
    place(big, heartbeat, c["behind"] + 0.55, -13)
    place(big, heartbeat, c["behind"] + 1.4, -15)
    # she turns around
    place(big, whoosh, c["whip"] - 0.2, -14)
    place(fx, fabric, c["whip"] + 0.02, -17)
    place(fx, leafstep, c["whip"] + 0.15, -20)
    # him, by the swing; a cupcake; one candle
    place(big, glint, c["standing"] + 0.15, -21)
    place(big, swish, c["cupcake"] - 0.06, -24)
    place(fx, flame, c["cupcake"] + 0.1, -18)
    place(fx, flame, c["one"] + 0.05, -21)
    card(c["one"] + 0.2, -15)                                                   # 1 CANDLE
    place(big, swish, c["happy"] - 0.08, -26)
    place(big, swish, c["missed"] - 0.08, -26)

    # ---- a new one: into the ground; the soil; OPEN AT 30; the pinkies again
    place(big, whoosh, c["new"] - 0.22, -22)
    card(c["lower"] + 0.2, -15)                                                 # OPEN AT 30
    place(fx, tin_thud, c["lower"] + 0.36, -12)
    place(fx, soil, c["lower"] + 0.48, -16, length=0.55, fade_out=0.15)
    place(big, swish, c["thirty"] - 0.06, -22)
    place(fx, tink, c["link2"] + 0.2, -16)
    place(big, glint, c["link2"] + 0.3, -20)

    # ---- the end card
    place(big, whoosh, c["endcard"] - 0.25, -20)
    place(big, boom, c["endcard"] - 0.01, -21)
    card(c["endcard"] + 0.3, -16)
    card(c["endcard"] + 0.45, -18)
    creaks(lambda tt: 3 * math.sin(tt), c["endcard"], dur - 0.3, g0=-22)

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
