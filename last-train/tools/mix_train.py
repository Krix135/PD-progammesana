"""Audio mix for "The Last Train on New Year's Eve" (numpy); every level and
effect is placed from the edit's cues and from what each shot shows.

  voice     audio/voiceover.wav: Lena (the narrator) and Theo; the hook a
            touch hotter
  places    the open platform at night: the wind under the canopy, the city's
            hum, a lamp buzzing; the close-ups on the bench: the same, softer;
            the inserts: duller still; the street: the wind, traffic far off;
            the bus: the diesel and the road; her flat: the radiator; the
            platform in summer: a breeze and birds
  music     audio/score.wav, ducked under the voice, and further where a line
            must cut through
  fireworks every shell the picture shows is heard: the rocket going up (for
            some), the boom (its size and side from the burst's radius and x),
            the crackle for the crackle shells; a bell striking midnight and a
            city cheering far off, both years
  sfx       the hook stamps; the station clock's minute hand; her feet on the
            stairs; the door chime, the doors, the last train leaving; THE LAST
            TRAIN; his feet; the stamps; the dead phone; the bag; the peel; the
            countdown; the buses in and away; the calendar's pages; the stairs
            again; EMPTY; someone running; out of breath; the countdown again;
            THEO; ON PURPOSE; the end card
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_train.py toon_edit.py audio/mix.wav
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

# where each shot is
PLACE = {
    "platform": ("h_bench", "s_stairs", "s_leave", "s_sodid", "s_wide", "s_want", "s_clock", "s_lit", "s_later",
                 "s_stairs2", "s_empty", "s_heard", "s_breath", "s_end"),
    "close": ("h_face", "s_talk", "s_names", "s_two", "s_happy", "s_remember", "s_either", "s_three2", "s_one2",
              "s_first", "s_theo"),
    "table": ("s_dec", "s_phone", "s_bag", "s_hands", "s_three", "s_one", "s_two2", "s_board"),
    "street": ("s_buses", "s_north", "s_south"),
    "bus": ("s_window",),
    "home": ("s_year",),
    "summer": ("s_clem", "s_summer"),
}


def pan(clip, p):
    """p -1 (left) .. +1 (right), equal power"""
    a = (p + 1) * np.pi / 4
    return clip * np.array([np.cos(a), np.sin(a)], np.float32) * np.sqrt(2)


def h01(*k):
    """a stable pseudo-random number in [0, 1) from a few integers"""
    v = 0
    for x in k:
        v = (v * 1103515245 + int(x) * 2654435761 + 12345) & 0x7FFFFFFF
    return (v % 10007) / 10007.0


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2, A4 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2, 4))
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
    o1 = end("name.") + 0.3
    g_env = env_from([(0, db(2.0)), (o1, db(2.0)), (o1 + 0.1, 1), (dur + 1, 1)], n)
    for a_, b_, g_ in ((at("I ran"), end("leave."), 1.5), (c["midnight"], end("lit up."), 2.0),
                       (c["midnight2"], end("first."), 2.0)):        # a little hotter over the big moments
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
    pts = {k: [] for k in PLACE}
    for t in ts:
        sh = next((s for s in edit.shots if s.t0 <= t < s.t1), edit.shots[-1])
        pl = where.get(sh.fn.__name__, "platform")
        for k_ in PLACE:
            pts[k_].append((t, 1.0 if pl == k_ else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}

    plat = loop_to(S("platform.wav"), n)
    plat_soft = loop_to(S("platform.wav", f="lowpass=f=2500"), n)
    plat_dull = loop_to(S("platform.wav", f="lowpass=f=1400"), n)
    street = loop_to(S("outside.wav", sfx_of("secret-santa")), n)
    ride = loop_to(S("bus_ride.wav", f="lowpass=f=2200"), n)
    home = loop_to(S("room.wav", sfx_of("blinking-lights"), "lowpass=f=2500"), n)
    summer = loop_to(S("summer.wav"), n)
    amb = plat * db(-25) * env["platform"][:, None]
    amb += plat_soft * db(-27) * env["close"][:, None]
    amb += plat_dull * db(-30) * env["table"][:, None]
    amb += street * db(-27) * env["street"][:, None]
    amb += ride * db(-23) * env["bus"][:, None]
    amb += home * db(-31) * env["home"][:, None]
    amb += summer * db(-25) * env["summer"][:, None]
    # the empty platform: only the wind, a little louder
    still = env_from([(0, 0), (c["empty"], 0), (c["empty"] + 0.3, 1), (c["heard"] - 0.2, 1), (c["heard"] + 0.4, 0),
                      (dur + 1, 0)], n)
    amb += plat * db(-28) * still[:, None]
    amb_out = amb * (1 - 0.5 * vk)[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, end("name.") + 0.1, 5), (c["dec"], c["stairs"], 4), (c["stairs"], c["wide"], 5),
            (c["wide"], c["talk"], 4), (c["talk"], c["clock"], 4), (c["clock"], c["n3"], 5),
            (at("And the whole") - 0.05, at("the whole"), 7), (at("the whole"), end("lit up.") + 0.1, 10), (at("Happy") - 0.1, end("stranger.", 1) + 0.1, 8),
            (c["buses"], c["year"], 4), (c["year"], c["later"], 5), (c["later"], c["empty"], 6),
            (at("I ran down the same") - 0.1, end("same stairs.") + 0.1, 8), (at("just in time") - 0.1, end("leave.") + 0.1, 8),
            (at("I ran") - 0.2, end("stairs...") + 0.1, 7), (at("Holding") - 0.1, end("clementines.", 1) + 0.1, 8), (at("What we'd") - 0.1, end("wish for.") + 0.1, 7),
            (at("Three. Two.") - 0.05, end("One. And") - 0.2, 6), (at("Three. Two.", 1) - 0.05, end("One. This") - 0.2, 6),
            (at("This time,") - 0.05, at("time,") + 0.1, 9),
            (c["empty"], c["remember"], 4), (at("Want one?") - 0.1, end("many.") + 0.1, 7),
            (at("I didn't think you'd") - 0.1, end("either.") + 0.1, 8),
            (at("This time,") - 0.1, end("first.") + 0.1, 8), (at("It's Theo.") - 0.1, end("Theo.") + 0.1, 9),
            (at("This year,") - 0.1, end("On purpose.") + 0.1, 7)]
    focus_db = np.zeros(n, np.float32)
    for a_, b_, d_ in wins:                      # (windows may touch: take the deepest)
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

    # ---- fireworks: every shell the picture shows
    fw = np.zeros((n, 2), np.float32)
    booms = [S(f"fw_boom{k}.wav") for k in (1, 2, 3)]
    whistle, crackle = S("fw_whistle.wav"), S("fw_crackle.wav")
    bong = S("bong.wav")
    cheer = S("cheer.wav", sfx_of("rival"), "lowpass=f=1800,highpass=f=200,aecho=0.8:0.6:120|260:0.35|0.25")
    shells = [(b, 0) for b in ns["FW_HOOK"]] + [(b, 1) for b in ns["FW1"]] + [(b, 2) for b in ns["FW2"]]
    vol_end = {0: c["dec"] + 0.3, 1: c["buses"] + 0.4, 2: dur + 1}
    for i, (b, yr) in enumerate(shells):
        t0, r, x = b["t0"], b["r"], b["x"]
        if t0 > vol_end[yr]:
            continue
        p = float(np.clip((x - 540) / 700, -0.85, 0.85))
        k = 0 if r < 280 else (1 if r < 350 else 2)
        g = -24 + 7 * np.log2(max(0.5, r / 300))
        if yr == 0 and t0 < 0.2:
            g, k = -15, 2                                                       # the hook opens on a big one
        place(fw, pan(booms[k], p), t0 - 0.01, g)
        if t0 > 0.85 and h01(i, yr, 7) < 0.45:
            place(fw, pan(whistle, p * 0.7), t0 - 0.8, -31 + 3 * h01(i, 2))
        if b.get("kind") == "crackle":
            place(fw, pan(crackle, p), t0 + 0.12, -27)
        elif b.get("kind") == "willow" and h01(i, yr, 3) < 0.5:
            place(fw, pan(crackle, p), t0 + 0.3, -33)
    mix += fw * (1 - 0.55 * vk)[:, None]

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser, heartbeat = S("riser.wav", A2), S("heartbeat.wav", A2)
    clunk, chime, doors = S("clock_clunk.wav", A4), S("door_chime.wav", A4), S("doors_close.wav", A4)
    depart, run = S("train_depart.wav", A4), S("run_tiles.wav", A4)
    glint = S("glint.wav", sfx_of("lost-ring"))
    stamp, sparkle, flip = (S(f, sfx_of("secret-santa")) for f in ("stamp.wav", "sparkle.wav", "flip.wav"))
    pant = S("pant.wav", sfx_of("red-thread"))
    bag, peel, dead, puff = S("bag.wav"), S("peel.wav"), S("dead.wav"), S("puff.wav")
    bus_in, bus_away = S("bus_in.wav"), S("bus_away.wav")

    def card(t, gain=-15):
        place(big, stamp, t, gain)

    def cut(t, g=-23):
        place(big, swish, t - 0.08, g)

    # ---- HOOK
    cut(c["face"], -23)
    place(big, glint, c["face"] + 0.25, -26)                            # NAME: ???
    card(at("his name.") - 0.05, -16)                                   # HIS NAME
    place(big, boom, at("name."), -19)

    # ---- December 31st, 23:41; the stairs; the last train
    place(big, whoosh, c["dec"] - 0.22, -20)
    place(fx, clunk, c["dec"] + 0.35, -16)                              # the minute hand
    place(big, whoosh, c["stairs"] - 0.2, -22)
    place(fx, run, c["stairs"] + 0.02, -16, length=1.4, fade_out=0.25)   # her feet on the stairs
    place(fx, pan(chime, -0.4), c["stairs"] + 0.1, -25)                 # the doors about to close...
    place(fx, pan(doors, -0.4), c["leave"] - 0.45, -20)
    place(fx, pan(depart, -0.3), c["leave"] - 0.25, -15, length=3.1, fade_out=1.7)
    cut(c["leave"], -24)
    place(big, riser, at("last train leave.") - 0.9, -27, length=0.88)
    card(at("last train leave.") - 0.05, -13)                           # THE LAST TRAIN
    place(big, boom, end("leave.") + 0.02, -17)
    cut(c["sodid"], -23)
    place(fx, pan(run, 0.4), c["sodid"] - 0.1, -19, length=0.7, fade_out=0.2)   # his feet; he skids in
    place(fx, pan(bag, 0.4), c["sodid"] + 0.45, -26)
    card(at("So did he.") + 0.05, -17)                                  # SO DID HE

    # ---- two strangers, one empty platform
    cut(c["wide"], -24)
    card(at("Two strangers.") - 0.02, -19)
    card(at("One empty") - 0.02, -19)
    card(at("Nineteen") - 0.02, -18)
    place(fx, puff, c["wide"] + 0.9, -26)
    cut(c["phone"], -23)
    card(at("phone was") - 0.05, -16)                                   # 0%
    place(fx, dead, end("dead.") + 0.01, -19, length=0.4)
    cut(c["bag"], -23)
    place(fx, bag, c["bag"] + 0.15, -17)                                # his hand goes in for one
    card(at("clementines.") - 0.05, -17)                                # CLEMENTINES
    place(big, glint, at("clementines.") + 0.1, -26)
    cut(c["want"], -23)
    place(fx, pan(bag, 0.3), c["want"] + 0.25, -25)

    # ---- talking; the wishes; no names
    cut(c["talk"], -24)
    card(at("Our worst") - 0.05, -19)                                   # OUR WORST YEAR
    cut(c["hands"], -23)
    place(fx, peel, c["hands"] + 0.25, -17)                             # a segment pulled off
    place(fx, peel, c["hands"] + 0.62, -21)
    card(at("wish for.") - 0.1, -18)                                    # OUR WISHES
    place(big, sparkle, at("wish for.") - 0.05, -25)
    cut(c["names"], -23)
    place(big, glint, c["names"] + 0.25, -25)                           # ??? / ???
    card(at("never said") - 0.05, -16)                                  # NO NAMES

    # ---- 23:59: the station clock; 3 2 1; midnight
    place(big, whoosh, c["clock"] - 0.22, -21)
    place(fx, clunk, at("fifty-nine,") + 0.05, -15)                     # the minute hand: 23:59
    for t_ in (c["n3"], c["n2"], c["n1"]):
        card(t_ - 0.02, -13)
        place(big, boom, t_, -19)
        place(fx, clunk, t_ + 0.02, -22)
    for t_ in (c["two"], c["one"]):
        cut(t_, -25)
    mid = c["midnight"]
    place(big, riser, mid - 0.86, -21, length=0.84)
    place(big, boom, mid, -13)
    place(big, bong, mid + 0.02, -14)
    place(big, sparkle, mid + 0.05, -20)
    card(mid + 0.02, -14)                                               # HAPPY NEW YEAR!
    place(fx, cheer, mid + 0.35, -19, length=3.0, fade_out=1.2)
    cut(c["happy"], -24)
    card(at("stranger.", 1) - 0.05, -19)                                # ...STRANGER

    # ---- the night buses
    place(big, whoosh, c["buses"] - 0.2, -22)
    place(fx, pan(bus_in, -0.3), c["buses"] - 0.1, -14)
    cut(c["north"], -24)
    place(fx, pan(bus_away, 0.45), c["north"] + 0.05, -14, fade_out=0.6)
    card(at("His went") + 0.05, -17)                                    # HIS: NORTH
    cut(c["south"], -24)
    place(fx, pan(bus_away, -0.45), c["south"] + 0.05, -15, fade_out=0.6)
    card(at("Mine went") + 0.05, -17)                                   # MINE: SOUTH
    cut(c["window"], -24)
    card(at("asked for") - 0.05, -18)                                   # NO NUMBERS
    card(at("break the spell.") - 0.05, -17)                            # THE SPELL
    place(big, sparkle, at("break the spell.") + 0.1, -22)

    # ---- all year
    place(big, whoosh, c["year"] - 0.22, -21)
    card(c["year"] + 0.1, -18)                                          # 365 DAYS
    t0, t1 = c["year"] + 0.15, c["clem"] - 0.35
    ease = lambda u: u * u * (3 - 2 * u)  # noqa: E731
    last = 0
    for t_ in np.arange(t0, t1, 0.005):                                 # the calendar's pages
        kk = int(11.0 * ease(min(1.0, max(0.0, (t_ - t0) / (t1 - t0)))) + 1e-6)
        if kk != last:
            place(fx, flip, float(t_) - 0.03, -21 - (2 if kk % 2 else 0), length=0.2, fade_out=0.05)
            last = kk
    card(at("Platform Four.") - 0.05, -17)                              # PLATFORM 4
    cut(c["clem"], -23)
    card(at("Every clementine.") + 0.1, -18)
    place(fx, bag, c["clem"] + 0.5, -27)
    cut(c["summer"], -23)

    # ---- one year later
    place(big, whoosh, c["later"] - 0.22, -20)
    card(at("One year later,") - 0.02, -15)                             # ONE YEAR LATER
    place(big, boom, at("One year later,"), -20)
    place(fx, clunk, at("fifty-nine...", 1) + 0.05, -15)                # 23:59 again
    cut(c["stairs2"], -23)
    place(fx, run, c["stairs2"] + 0.02, -15, length=1.7, fade_out=0.3)
    cut(c["empty"], -25)
    card(at("was empty.") - 0.05, -15)                                  # EMPTY
    place(big, boom, at("was empty.") - 0.03, -21)
    place(fx, puff, at("was empty.") + 0.6, -24)
    place(big, heartbeat, c["heard"] - 0.1, -24, length=1.2, fade_out=0.3)
    cut(c["heard"], -24)
    place(fx, pan(run, -0.5), c["heard"] + 0.05, -24, length=1.0, fade_out=0.2)      # someone, far off...
    place(fx, pan(run, -0.3), c["heard"] + 0.9, -17, length=1.5, fade_out=0.3)       # ...coming closer
    card(at("running behind") - 0.05, -16)                              # SOMEONE...
    cut(c["breath"], -24)
    place(fx, pan(pant, 0.2), c["breath"] + 0.05, -22, length=1.6, fade_out=0.6)       # out of breath
    place(fx, pan(bag, 0.2), at("Holding") + 0.05, -27)
    card(at("clementines.", 1) - 0.05, -15)                             # CLEMENTINES
    place(big, sparkle, at("clementines.", 1) + 0.05, -20)
    place(big, glint, at("clementines.", 1) + 0.1, -23)

    # ---- he remembered; 3 2 1 again; midnight again
    cut(c["remember"], -24)
    card(at("remember.") - 0.05, -16)                                   # HE REMEMBERED
    cut(c["either"], -24)
    for t_ in (c["m3"], c["m2"], c["m1"]):
        card(t_ - 0.02, -13)
        place(big, boom, t_, -18)
        place(fx, clunk, t_ + 0.02, -22)
    for t_ in (c["three2"], c["two2"], c["one2"]):
        cut(t_, -25)
    mid2 = c["midnight2"]
    place(big, riser, mid2 - 0.86, -20, length=0.84)
    place(big, boom, mid2, -12)
    place(big, bong, mid2 + 0.02, -13)
    place(big, sparkle, mid2 + 0.05, -19)
    place(fx, cheer, mid2 + 0.35, -19, length=3.2, fade_out=1.2)
    cut(c["first"], -24)
    card(at("asked his") - 0.05, -18)                                   # WHAT'S YOUR NAME?
    cut(c["theo"], -25)
    place(big, glint, at("Theo.") + 0.02, -19)                          # THEO
    card(at("Theo.") + 0.05, -20)

    # ---- this year: the board; on purpose; the end card
    place(big, whoosh, c["board"] - 0.22, -21)
    card(c["missed"] - 0.05, -16)                                       # WE MISSED IT
    place(big, whoosh, c["purpose"] - 0.22, -21)
    card(at("On purpose.") - 0.03, -13)                                 # ON PURPOSE
    place(big, boom, at("On purpose.") - 0.01, -18)
    place(big, sparkle, at("purpose.") + 0.05, -20)
    ec = c["endcard"]
    place(big, whoosh, ec - 0.25, -21)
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
