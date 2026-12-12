"""Audio mix for "The Red Thread" (numpy); every level and effect is placed from
the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Hana (the narrator) and Ren's one line, as
           recorded; the hushed hook a touch hotter, his line and her "Good
           morning." a little hotter too
  places   her bedroom at dawn (birds outside); the legend: only a breath of
           wind; the street in the morning; the river under the bridge; rain;
           the crossing from above (the signal ticking, the crowd, umbrellas
           in the rain); the street at dusk after the rain; the flashback:
           the same street, thinner, and once her earphones go in, muffled;
           the night (a little rain on his umbrella); the morning again
  music    audio/score.wav, ducked under the voice, and further where a line
           must cut through (the hook, the reveal, his line, "Good morning.")
  sfx      the hook: a heartbeat, the thread pulled taut (a silk string), the
           title stamps; the legend: a temple bowl, the scroll unrolling, the
           string stretching, tangling, the scissors closing on it - and it
           holds; the glow; a man walking right through it; her steps (dry,
           on the bridge, wet in the rain); the map: the pins dropping; the
           thread sliding through her fingers; the other half of the screen
           sliding in; the bus stop; the flashback rewinding, the DAY counter,
           his "good morning" bubble, her earphones clicking in; the reveal:
           a hit, thunder, his panting; the other end: the string again; the
           crossing in the rain; HALFWAY: the hit and the thread ringing; the
           thread fading into sparks; the shared earphones and the red glint
           on the cord; the heart drawn in thread on the end card
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_thread.py toon_edit.py audio/mix.wav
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
LB = os.path.join(HERE, "..", "..", "last-bus")
NS = os.path.join(HERE, "..", "..", "night-shift")
RV = os.path.join(HERE, "..", "..", "rival")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"

# where each shot is
PLACE = {
    "room": ("h_hand", "h_room", "s_mine"),
    "legend": ("s_legend", "s_stretch"),
    "street": ("s_nobody", "s_people", "s_so", "s_down", "s_strange", "s_moving"),
    "bridge": ("s_over",),
    "rain": ("s_rain", "s_there", "s_soaked"),
    "crowd": ("s_crowds", "s_allday"),
    "map": ("s_across", "s_side", "s_met"),
    "split": ("s_someone",),
    "dusk": ("s_later", "s_stop", "s_his", "s_says", "s_gm"),
    "past": ("s_every", "s_earph"),
    "night": ("s_fade",),
    "night_rain": ("s_need",),
    "morning": ("s_now", "s_share"),
    "card": ("s_end",),
}


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2, A3, A4, A5 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2, 3, 4, 5))
    PSFX, FSFX, LSFX, SSFX, BSFX, NSFX, RSFX = (os.path.join(d, "audio", "sfx") for d in (PP, FD, LR, SH, LB, NS, RV))
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX: decode(os.path.join(d, name))  # noqa: E731

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), VOICE)
    vox[: min(n, len(v))] = v[:n]
    for (p0, k0), (p1, k1), g in ((("One morning", 0), ("fate", 0), 2.0),
                                  (("I've said", 0), ("a year", 0), 1.0),
                                  (("Good morning", 2), ("Good morning", 2), 1.5)):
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

    city = loop_to(S("city.wav"), n)
    city_far = loop_to(decode(os.path.join(SFX, "city.wav"), "lowpass=f=700"), n)
    city_muff = loop_to(decode(os.path.join(SFX, "city.wav"), "lowpass=f=350"), n)
    crossing = loop_to(S("crossing.wav"), n)
    rain = loop_to(S("rain.wav", BSFX), n)
    rain_umb = loop_to(S("rain_umbrella.wav", A3), n)
    birds = loop_to(S("birds.wav", A5), n)
    birds_in = loop_to(decode(os.path.join(A5, "birds.wav"), "lowpass=f=2500"), n)
    room = loop_to(S("room.wav", FSFX), n)
    wind = loop_to(decode(os.path.join(PSFX, "wind.wav"), "lowpass=f=1200"), n)
    lake = loop_to(S("lake.wav", FSFX), n)
    night = loop_to(S("night.wav", SSFX), n)
    crickets = loop_to(S("crickets.wav", FSFX), n)
    # the flashback: once her earphones go in, the world is muffled
    ein = at("earphones in")
    muff = env_from([(0, 0), (ein - 0.05, 0), (ein + 0.25, 1), (c["there"] - 0.3, 1), (c["there"], 0), (dur, 0)], n)
    # the reveal: the rain comes in hard, then eases while he talks
    amb = (room * db(-31) + birds_in * db(-33)) * env["room"][:, None]
    amb += wind * env["legend"][:, None] * db(-34)
    amb += (city * db(-29) + birds * db(-34)) * env["street"][:, None]
    amb += (lake * db(-27) + city_far * db(-31) + birds * db(-33)) * env["bridge"][:, None]
    amb += (rain * db(-24) + city_far * db(-32)) * env["rain"][:, None]
    amb += (crossing * db(-22) + rain * db(-29)) * env["crowd"][:, None]
    amb += city_far * env["map"][:, None] * db(-38)
    amb += (city * db(-32) + rain * db(-31)) * env["split"][:, None]
    amb += (city_far * db(-28) + rain * db(-37)) * env["dusk"][:, None]
    amb += ((city_far * db(-31) + birds_in * db(-37)) * (1 - muff)[:, None]
            + city_muff * db(-33) * muff[:, None]) * env["past"][:, None]
    amb += (night * db(-28) + crickets * db(-38)) * env["night"][:, None]
    amb += (night * db(-30) + rain_umb * db(-30) + rain * db(-34)) * env["night_rain"][:, None]
    amb += (city * db(-30) + birds * db(-30)) * env["morning"][:, None]
    amb_out = amb * (1 - 0.55 * np.clip(ve / 0.05, 0, 1))[:, None]
    mix += amb_out      # the place steps back under a line

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["legend"], 3), (c["legend"], c["legend"] + 1.3, 3), (c["mine"], c["nobody"], 2), (c["strange"], c["someone"], 2), (c["there"], c["his"], 2), (c["his"], c["allday"], 5), (c["halfway"] - 0.1, c["says"], 6),
            (c["says"], c["fade"], 4), (c["need"], c["endcard"], 2)]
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
    zing, zing_lo, snip, bowl = S("zing.wav"), S("zing_lo.wav"), S("snip.wav"), S("bowl.wav")
    pant, pin = S("pant.wav"), S("pin.wav")
    impact, blip, crackle = S("impact.wav", RSFX), S("blip_hi.wav", RSFX), S("crackle.wav", RSFX)
    whoosh, swish, boom, thunder = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1), S("thunder.wav", A1)
    riser, heart = S("riser.wav", A2), S("heartbeat.wav", A2)
    splash, umb_open, rewind = S("splash.wav", A3), S("umbrella_open.wav", A3), S("rewind.wav", A3)
    unfold, pullback, plop, flutter = S("paper_unfold.wav", PSFX), S("pullback.wav", PSFX), S("plop.wav", PSFX), \
        S("flutter.wav", PSFX)
    step, rustle, fabric = S("step.wav", FSFX), S("rustle.wav", FSFX), S("fabric.wav", FSFX)
    glint, sing, tink = S("glint.wav", LSFX), S("sing.wav", LSFX), S("tink.wav", LSFX)
    stamp, click, zoom = S("stamp.wav", SSFX), S("click.wav", SSFX), S("zoom.wav", SSFX)
    wetstep, ding, pass_ = S("wetstep.wav", BSFX), S("ding.wav", BSFX), S("pass.wav", BSFX)
    zing_rev = zing_lo[::-1].copy()

    def steps(clip, t0, t1, rate, gain, alt=2.0):
        t, i = t0, 0
        while t < t1:
            place(fx, clip, t, gain - (i % 2) * alt)
            t += 1 / rate
            i += 1

    def card(t, gain=-15):
        place(big, stamp, t, gain)

    # ---- HOOK: her finger, the heartbeat; the thread pulled taut; THE RED STRING / OF FATE
    place(big, heart, 0.0, -14)
    place(big, glint, 0.05, -20)
    place(big, zing, c["tug"] - 0.03, -13)
    place(big, swish, c["tug"] - 0.05, -18)
    place(big, heart, c["tug"] + 0.35, -18)
    place(big, whoosh, c["hook2"] - 0.25, -21)
    place(fx, fabric, c["hook2"] + 0.2, -20)                              # she sits up in bed
    place(big, boom, at("red") - 0.11, -15)
    card(at("red") - 0.08, -12)
    place(big, zing_lo, at("fate") - 0.12, -15)
    card(at("fate") - 0.08, -13)
    # THE LEGEND: the temple bowl, the scroll unrolling, the ink
    place(big, bowl, c["legend"] - 0.05, -16)
    place(fx, unfold, c["legend"] + 0.05, -15)
    place(fx, flutter, c["legend"] + 0.4, -24)
    place(fx, glint, at("ties") - 0.05, -22)                              # the knot glows
    # IT CAN STRETCH / IT CAN TANGLE / ... THE SCISSORS - IT NEVER BREAKS
    place(big, swish, c["stretch"] - 0.1, -21)
    card(at("stretch") - 0.03, -16)
    place(fx, pullback, at("stretch") - 0.05, -15, length=1.1)
    card(at("tangle") - 0.03, -16)
    place(fx, rustle, at("tangle") + 0.05, -17)
    place(fx, zing_lo, at("tangle") + 0.15, -24)
    place(big, snip, c["snip"] - 0.2, -7)                                  # (the blades shut 0.18 s in)
    place(big, boom, c["snip"] - 0.02, -16)
    card(c["snip"] - 0.03, -11)
    # MINE: her little finger; the glow
    place(big, whoosh, c["mine"] - 0.25, -22)
    place(fx, zing, c["mine"] + 0.3, -21)
    place(big, zing, c["glow"] - 0.03, -19)
    place(big, sing, c["glow"] + 0.35, -21, length=0.9, fade_out=0.5)
    # NOBODY ELSE: the street; a man walks right through it
    place(big, whoosh, c["nobody"] - 0.25, -21)
    place(fx, swish, c["walkthru"] - 0.08, -15)
    place(fx, zing_lo, c["walkthru"] + 0.02, -19)
    steps(step, c["people"] + 0.2, c["walkthru"] + 0.3, 2.2, -27)          # the passers-by
    # SO I FOLLOWED IT: her coat, then her steps through the city
    place(fx, fabric, c["so"] + 0.15, -19)
    place(fx, zing, c["so"] + 0.5, -24)
    steps(step, c["down"] + 0.05, c["over"], 2.3, -21)
    card(c["down"] + 0.12, -20)                                            # 7:02 AM
    place(big, whoosh, c["over"] - 0.25, -21)
    steps(step, c["over"] + 0.1, c["rain"], 2.0, -26)                      # far off, on the bridge
    # THROUGH THE RAIN: the umbrella, wet steps
    place(big, whoosh, c["rain"] - 0.25, -21)
    place(fx, umb_open, c["rain"] + 0.02, -18)
    place(fx, rain_umb[: int(1.2 * SR)], c["rain"] + 0.05, -20, length=c["crowds"] - c["rain"] - 0.05)
    steps(wetstep, c["rain"] + 0.15, c["crowds"], 2.3, -18)
    place(fx, splash, c["rain"] + 0.55, -24)
    # THROUGH THE CROWDS (the crossing from above)
    place(big, swish, c["crowds"] - 0.1, -19)
    # ACROSS THE WHOLE CITY: the map, her pin, the line drawing out
    place(big, whoosh, c["across"] - 0.25, -19)
    place(fx, pin, c["across"] + 0.12, -18)
    place(fx, zoom, c["across"] + 0.3, -20)
    place(fx, riser, c["across"] + 0.2, -24, length=1.5)
    # BUT SOMETHING WAS STRANGE: a sting; the thread pulling through her fingers
    place(big, boom, c["strange"] - 0.02, -20)
    place(big, heart, c["strange"] + 0.6, -19)
    place(fx, zing_lo, c["moving"] + 0.15, -15)
    place(fx, zing, c["moving"] + 0.9, -22)
    place(fx, rustle, c["moving"] + 0.4, -24)
    # LIKE SOMEONE... the other half of the screen slides in
    place(big, swish, c["someone"] - 0.1, -20)
    place(big, whoosh, c["slide"] - 0.2, -17)
    place(big, boom, c["slide"] + 0.02, -18)
    place(big, zing, end("other end") + 0.05, -19)
    # HOURS LATER: dusk, tired steps; MY BUS STOP
    place(big, whoosh, c["later"] - 0.25, -21)
    card(c["later"] + 0.12, -20)                                           # 6:47 PM
    steps(step, c["later"] + 0.1, c["stop"] + 0.85, 1.3, -22)
    place(fx, pass_, c["later"] + 0.3, -27, length=2.4, fade_out=0.8)       # a car hissing past on the wet road
    card(at("bus stop") - 0.03, -13)
    place(fx, ding, at("bus stop") + 0.05, -20)
    # EVERY MORNING: the rewind into the flashback; DAY 1; his bubble; DAY 214 ... 365
    place(big, rewind, c["every"] - 0.55, -15)
    place(big, whoosh, c["every"] - 0.15, -22)
    place(fx, blip, c["every"] + 0.1, -18)
    place(fx, plop, at("good morning") - 0.05, -17)                         # his "good morning..." bubble
    place(fx, swish, c["shy"] - 0.05, -22)
    place(fx, blip, c["shy"], -19)                                          # DAY 214
    t0_, t1_ = c["earph"] - 0.9, c["earph"] + 0.3
    for i in range(18):                                                      # the counter racing to 365
        q = (i / 17) ** 0.7
        place(fx, blip, t0_ + (t1_ - t0_) * q, -24 + 4 * q)
    place(fx, fabric, ein - 0.5, -19)
    place(fx, click, ein - 0.02, -11)
    place(fx, click, ein + 0.12, -14)
    place(fx, tink, c["there"] - 0.85, -24)                                 # the red knot on his finger, a glint
    # THE REVEAL: him, soaked, the umbrella blown inside out
    place(big, riser, c["there"] - 2.2, -21, length=2.15)
    place(big, impact, c["reveal"] - 0.02, -8)
    place(big, thunder, c["reveal"] + 0.05, -15)
    card(c["reveal"] + 0.02, -10)                                            # HIM?!
    place(fx, zing_lo, c["reveal"] + 0.3, -16)
    place(fx, pant, c["soaked"] + 0.05, -16, length=c["his"] - c["soaked"] + 0.2, fade_out=0.4)
    # AND ON HIS LITTLE FINGER... THE OTHER END
    place(big, whoosh, c["his"] - 0.25, -21)
    place(fx, zing_lo, c["his"] + 0.5, -21)
    place(big, zing, c["other_end"] - 0.04, -20)
    place(big, sing, end("the other end", 1) + 0.02, -18, length=0.5, fade_out=0.3)
    place(big, boom, c["other_end"] - 0.02, -22)
    # HE'D FOLLOWED IT ALL DAY: the crossing in the rain; FROM THE OTHER SIDE: the map
    place(big, swish, c["allday"] - 0.1, -19)
    place(big, whoosh, c["side"] - 0.25, -20)
    place(fx, pin, c["side"] + 0.05, -19)
    place(fx, zoom, c["side"] + 0.4, -20)
    # WE MET EXACTLY HALFWAY: the lines join; the hit; the thread rings
    place(big, riser, c["halfway"] - 1.3, -20, length=1.25)
    place(fx, pin, c["met"] + 0.3, -15)
    place(big, impact, c["halfway"] - 0.02, -16)
    place(big, zing_lo, c["halfway"] + 0.05, -16)
    place(big, sing, end("halfway") + 0.05, -19, length=0.6, fade_out=0.4)
    card(c["halfway"] - 0.03, -11)
    # HIS LINE; HER "GOOD MORNING."; she takes an earphone out
    place(big, swish, c["says"] - 0.1, -22)
    place(fx, fabric, c["gm_out"] - 0.25, -18)
    place(fx, click, c["gm_out"] - 0.05, -15)
    place(fx, glint, end("Good morning", 2) + 0.1, -18)
    # THE THREAD FADED THAT NIGHT: it dissolves into sparks
    place(big, whoosh, c["fade"] - 0.25, -22)
    place(big, zing_rev, c["faded"] - len(zing_rev) / SR + 0.5, -15)
    place(big, glint, c["faded"] + 0.3, -17)
    card(c["faded"] - 0.03, -22)                                             # THAT NIGHT...
    # WE DON'T NEED IT: walking home under his umbrella
    place(big, swish, c["need"] - 0.1, -22)
    steps(wetstep, c["need"] + 0.1, c["now"] - 0.1, 2.4, -24)
    # NOW: the bus stop in the morning; they share her earphones; the red glint on the cord
    place(big, whoosh, c["now"] - 0.25, -22)
    place(fx, pass_, c["now"] + 0.2, -28, length=1.8, fade_out=0.8)
    place(big, swish, c["share"] - 0.1, -22)
    place(fx, fabric, c["share"] + 0.2, -21)
    place(big, glint, c["glint"] - 0.05, -19)
    place(big, zing, c["glint"] + 0.05, -21)
    # THE END CARD: the heart drawn in thread
    place(big, whoosh, c["endcard"] - 0.25, -19)
    place(big, boom, c["endcard"] - 0.01, -19)
    place(big, zing_lo, c["endcard"] + 0.2, -13)
    place(big, sing, c["endcard"] + 0.6, -18)
    card(c["endcard"] + 0.3, -15)
    place(fx, plop, c["endcard"] + 1.4, -20)
    place(fx, plop, c["endcard"] + 1.6, -21)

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
