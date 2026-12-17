"""Audio mix for "The Blinking Lights" (numpy); every level and effect is
placed from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Nora (the narrator), grandpa and Ben; the hook
           a touch hotter
  places   the street at night: the wind, the traffic far below; her
           apartment: the radiator ticking, a fridge in the kitchen; the
           close-ups on her desk and sill: the same, quieter and duller;
           grandpa's radio shack: a small room, a clock, and the radio's
           static
  music    audio/score.wav, ducked under the voice, and further where a line
           must cut through
  morse    his lights "beep" a soft tone (E, in the key of the score) for every
           switch-on wherever the message is the point: the hook, the night
           they start, the code she reads out, the nights she copies it down;
           grandpa's key clacks with a radio sidetone; her lamp clicks for
           every switch of her answer; at the end her own lights beep YES
  sfx      the title; READ IT; the boxes; her mug; the lights across the
           street; the clock beeping ten; NOT TWINKLING / BLINKING; MORSE
           CODE; the flashback; "A, kiddo"; the pen; every letter on the pad;
           ARE YOU LONELY TOO?; the date flipping DEC 3 .. 22; the windows
           going dark; NOBODY ANSWERED; her lamp; YES; his lights dying (a
           heartbeat in the dark), then every bulb at once; his footsteps in
           the snow; two knocks; the door; two mugs; his lines; JUST TO ASK;
           her YES; the end card
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_lights.py toon_edit.py audio/mix.wav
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
SS = os.path.join(HERE, "..", "..", "secret-santa")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"

# where each shot is
PLACE = {
    "street": ("h_lights", "s_across", "s_start", "s_notw", "s_code", "s_nights", "s_nobody", "s_hers", "s_yes",
               "s_dark", "s_burst", "s_eve", "s_end"),
    "room": ("h_face", "s_move", "s_alone", "s_pen", "s_reveal", "s_grab", "s_answer", "s_knock", "s_ben", "s_talk",
             "s_name"),
    "table": ("s_clock", "s_dec", "s_switch", "s_learned"),
    "shack": ("s_gpa", "s_kiddo", "s_key"),
}
BEEP_F = 659.25                                  # E5: in the key of the score, both halves


def beep_track(n, spans, f=BEEP_F, edge=0.006):
    """a soft sine tone for every (a, b) span"""
    x = np.zeros(n, np.float32)
    for a, b in spans:
        i0, i1 = int(a * SR), int(max(b, a + 0.06) * SR)
        if i0 >= n or i1 <= 0:
            continue
        i0, i1 = max(0, i0), min(n, i1)
        t = np.arange(i1 - i0) / SR
        L = (i1 - i0) / SR
        g = np.clip(t / edge, 0, 1) * np.clip((L - t) / edge, 0, 1)
        x[i0:i1] += (np.sin(2 * np.pi * f * t) + 0.12 * np.sin(4 * np.pi * f * t)) * g
    return np.stack([x, x], 1) * 0.5


def loop_spans(loop, t_lo, t_hi):
    out = []
    k = int((t_lo - loop.t0) // loop.period) - 1
    while loop.t0 + k * loop.period < t_hi:
        off = loop.t0 + k * loop.period
        for e in loop.els:
            a, b = e[0] + off, e[1] + off
            if t_lo <= a < t_hi:
                out.append((a, min(b, t_hi)))
        k += 1
    return out


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2))
    LSFX, HSFX, SSFX = (os.path.join(d, "audio", "sfx") for d in (LR, SH, SS))
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX: decode(os.path.join(d, name))  # noqa: E731

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), VOICE)
    vox[: min(n, len(v))] = v[:n]
    o1 = end("read it.") + 0.3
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
        pl = where.get(sh.fn.__name__, "street")
        for k_ in PLACE:
            pts[k_].append((t, 1.0 if pl == k_ else 0.0))
    sm = lambda p, w=3: [(t, float(np.mean([q[1] for q in p[max(0, i - w): i + w + 1]])))  # noqa: E731
                         for i, (t, _) in enumerate(p)]
    env = {k: env_from(sm(p), n) for k, p in pts.items()}

    outside = loop_to(S("outside.wav", SSFX), n)
    room = loop_to(S("room.wav"), n)
    room_dull = loop_to(decode(os.path.join(SFX, "room.wav"), "lowpass=f=1500"), n)
    shack = loop_to(decode(os.path.join(SFX, "shack.wav"), "lowpass=f=3000"), n)
    static = loop_to(decode(os.path.join(SFX, "static.wav"), "highpass=f=300,lowpass=f=4000"), n)
    amb = outside * db(-28) * env["street"][:, None]
    amb += room * db(-27) * env["room"][:, None]
    amb += room_dull * db(-31) * env["table"][:, None]
    amb += shack * db(-30) * env["shack"][:, None]
    amb += static * db(-31) * env["shack"][:, None]
    # the silence when his lights die: only the wind, a little louder
    still = env_from([(0, 0), (c["went_dark"], 0), (c["went_dark"] + 0.3, 1), (c["lit"] - 0.3, 1), (c["lit"], 0),
                      (dur + 1, 0)], n)
    amb += outside * db(-30) * still[:, None]
    amb_out = amb * (1 - 0.5 * np.clip(ve / 0.05, 0, 1))[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["move"], 5), (c["move"], c["clock"], 4), (c["clock"], c["code"], 5), (c["code"], c["pen"], 5),
            (c["pen"], c["reveal"], 5), (c["reveal"], c["grab"], 5), (c["grab"], c["switch"], 5),
            (c["switch"], c["eve"], 4), (c["eve"], c["thisyear"], 6), (c["thisyear"], c["endcard"], 6),
            (at("Are you lonely") - 0.1, end("lonely too?") + 0.1, 8), (at("That's an A,") - 0.1, end("kiddo.") + 0.1, 7),
            (at("Yes.") - 0.1, end("Yes.") + 0.1, 7), (at("I've been") - 0.1, end("answered.", 2) + 0.1, 8),
            (at("He learned") - 0.1, end("just to ask.") + 0.1, 9), (at("They only") - 0.1, end("one word.") + 0.1, 8),
            (at("read it.") - 0.05, end("read it.") + 0.1, 8), (at("Then every") - 0.1, at("lit up") + 0.1, 7),
            (at("lit up") + 0.14, end("at once.") + 0.1, 10), (at("This year,") - 0.1, end("window too.") + 0.1, 7)]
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
    mus_out = mus * (duck * extra)[:, None] * db(-1.0)
    mix += mus_out
    mix += vox

    # ---- the Morse: his lights' tone; grandpa's key; her lamp; her lights
    morse = np.zeros((n, 2), np.float32)
    HOOK, NIGHT, YES_LOOP = ns["HOOK"], ns["NIGHT"], ns["YES_LOOP"]
    morse += beep_track(n, loop_spans(HOOK, 0.0, c["move"] - 0.25)) * db(-36)
    morse += beep_track(n, loop_spans(NIGHT, c["blink"], c["notw"])) * db(-31)
    morse += beep_track(n, [(e[0], e[1]) for e in ns["CODE1"]]) * db(-29)
    morse += beep_track(n, loop_spans(NIGHT, c["pen"] + 0.2, c["dec"] - 0.1)) * db(-35)
    morse += beep_track(n, loop_spans(NIGHT, c["nights"], c["nobody"])) * db(-34)
    morse += beep_track(n, loop_spans(YES_LOOP, YES_LOOP.t0 - 0.01, dur - 0.4)) * db(-33)
    # grandpa's key: the radio's sidetone, through the speaker
    side = beep_track(n, [(e[0] + 0.01, e[1]) for e in ns["KEY"]], f=700.0)
    morse += side * db(-27)
    mix += morse * (1 - 0.75 * np.clip(ve / 0.05, 0, 1))[:, None]

    # ---- effects
    fx = np.zeros((n, 2), np.float32)
    big = np.zeros((n, 2), np.float32)          # effects that are not ducked under the voice
    switch, key_dn, key_up, beep = S("switch.wav"), S("key_dn.wav"), S("key_up.wav"), S("beep.wav")
    scribble, knock, door, off, on = S("scribble.wav"), S("knock.wav"), S("door.wav"), S("off.wav"), S("on.wav")
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser, heartbeat = S("riser.wav", A2), S("heartbeat.wav", A2)
    glint = S("glint.wav", LSFX)
    mug, crunch, stamp = S("mug.wav", HSFX), S("crunch.wav", HSFX), S("stamp.wav", SSFX)
    sparkle, lid, flip = S("sparkle.wav", SSFX), S("lid.wav", SSFX), S("flip.wav", SSFX)

    def card(t, gain=-15):
        place(big, stamp, t, gain)

    def cut(t, g=-23):
        place(big, swish, t - 0.08, g)

    # ---- HOOK
    place(big, glint, 0.05, -25)
    cut(c["face"], -23)
    card(3.71, -21)                                                     # ...and I was the only one
    place(big, riser, 5.55 - 1.0, -26, length=0.98)
    card(5.55, -16)                                                     # who could READ IT
    place(big, boom, 5.57, -21)

    # ---- November, alone
    place(big, whoosh, c["move"] - 0.2, -21)
    place(fx, lid, c["move"] + 0.5, -24)                                # the boxes
    place(fx, lid, c["move"] + 1.1, -27)
    cut(c["alone"], -23)
    place(fx, mug, c["alone"] + 0.35, -24, length=0.6, fade_out=0.1)
    place(big, whoosh, c["across"] - 0.2, -22)
    place(big, sparkle, at("Christmas", 1) + 0.05, -26)                 # the string of lights

    # ---- ten o'clock; they start blinking
    cut(c["clock"], -23)
    place(fx, beep, c["ten"] + 0.02, -17)
    cut(c["start"], -23)
    card(17.56, -20)                                                    # NOT TWINKLING
    place(big, glint, 17.62, -27)
    card(18.52, -14)                                                    # BLINKING
    place(big, boom, 18.54, -18)
    cut(c["code"], -23)

    # ---- the flashback: grandpa's key
    place(big, whoosh, c["gpa"] - 0.25, -20)
    place(big, glint, c["gpa"] + 0.05, -26)
    card(24.22, -15)                                                    # MORSE CODE
    cut(c["key"], -24)
    for e in ns["KEY"]:
        place(fx, key_dn, e[0], -15)
        place(fx, key_up, e[1], -17)
    cut(c["kiddo"], -24)
    place(big, glint, c["kiddo_a"] + 0.02, -21)                         # "A, kiddo."

    # ---- the pen; the letters
    place(big, whoosh, c["pen"] - 0.25, -20)
    place(fx, scribble, at("wrote") - 0.05, -20)
    cut(c["dec"], -24)
    for t_ in ns["LETTER_T"]:
        place(fx, scribble, t_ - 0.06, -23, length=0.22, fade_out=0.05)
    place(big, riser, c["reveal"] - 1.3, -24, length=1.25)
    card(36.47, -14)                                                    # ARE YOU
    place(big, boom, 36.49, -16)
    card(36.93, -15)                                                    # LONELY TOO?

    # ---- every night; nobody answered
    cut(c["nights"], -23)
    chip = ns["date_chip"]
    last = chip(c["nights"])
    for t_ in np.arange(c["nights"], c["nobody"], 0.005):
        s_ = chip(float(t_))
        if s_ != last:
            place(fx, flip, float(t_), -30, length=0.12, fade_out=0.04)
            last = s_
    cut(c["nobody"], -23)
    for j in range(5):                                                  # the windows go dark, far off
        place(fx, switch, c["nobody"] + 0.2 + (c["grab"] - 0.35 - c["nobody"] - 0.2) * j / 4, -30 - j)
    card(40.28, -17)                                                    # NOBODY ANSWERED

    # ---- Dec 23: her lamp
    place(big, whoosh, c["grab"] - 0.22, -21)
    card(c["grab"] + 0.12, -22)                                         # DEC 23
    place(fx, switch, c["grab_lamp"] - 0.05, -19)                       # off the desk, unplugged
    cut(c["answer"], -23)
    place(fx, lid, c["answer"] + 0.25, -26)                             # set down on the sill
    cut(c["switch"], -24)
    for e in ns["ANS"]:                                                 # every switch of her answer
        g = -17 if e[0] < c["hers"] else -25
        place(fx, switch, e[0] - 0.01, g)
        place(fx, switch, e[1] - 0.01, g - 3)
    cut(c["hers"], -23)

    # ---- YES; his lights die; every bulb at once
    place(big, whoosh, c["yes"] - 0.2, -20)
    card(50.18, -13)                                                    # YES
    place(big, boom, 50.2, -15)
    place(big, sparkle, 50.22, -20)
    cut(c["dark"], -23)
    place(fx, off, c["went_dark"] - 0.02, -14)
    place(big, heartbeat, c["went_dark"] + 0.35, -21, length=1.4, fade_out=0.3)
    place(big, riser, c["lit"] - 1.25, -21, length=1.22)
    place(big, on, c["lit"] - 0.03, -14)
    place(big, boom, c["lit"], -15)
    place(big, sparkle, c["lit"] + 0.05, -20)
    card(54.57, -16)                                                    # EVERY. SINGLE. BULB.

    # ---- Christmas Eve; footsteps in the snow; the knock; the door
    place(big, whoosh, c["eve"] - 0.22, -21)
    card(c["eve"] + 0.12, -22)                                          # DEC 24
    for j, t_ in enumerate((at("dark.", 1) - 0.1, at("dark.", 1) + 0.35, at("dark.", 1) + 0.8)):
        place(fx, crunch, t_, -25 - 2 * j, length=0.35, fade_out=0.1)
    cut(c["knock"], -25)
    place(big, knock, c["knock1"], -9)
    place(big, knock, c["knock2"], -8)
    card(59.06 + 0.5, -22)                                              # KNOCK KNOCK (after the knocks)
    place(fx, door, c["open"] - 0.08, -15)
    place(big, glint, c["open"] + 0.5, -24)
    place(fx, mug, at("chocolates.") - 0.05, -21, length=0.6, fade_out=0.1)
    place(fx, mug, at("chocolates.") + 0.2, -23, length=0.6, fade_out=0.1)
    card(61.17, -17)                                                    # TWO HOT CHOCOLATES

    # ---- Ben
    cut(c["talk"], -23)
    card(64.36, -17)                                                    # 2 CHRISTMASES
    card(65.68, -16)                                                    # THE FIRST ONE
    place(big, glint, 65.72, -24)
    cut(c["name"], -23)
    place(big, glint, at("Ben.") + 0.02, -23)
    cut(c["learned"], -23)
    card(69.74, -15)                                                    # JUST TO ASK

    # ---- this year: her YES; the end card
    place(big, whoosh, c["thisyear"] - 0.22, -20)
    place(big, sparkle, c["thisyear"] + 0.3, -23)
    card(74.06, -13)                                                    # YES
    place(big, boom, 74.08, -16)
    place(big, sparkle, 74.1, -19)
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
