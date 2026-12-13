"""Audio mix for "Grandpa's Library Book" (numpy); every level and effect is
placed from the edit's cues and from what each shot shows.

  voice    audio/voiceover.wav: Nora (the narrator), Sam's and June's notes and
           Grandma, as recorded; the hushed hook a touch hotter, and Grandma's
           lines (crying, then "Yes. Every Saturday since.") a little hotter
  places   the book close-ups: the library's quiet air, far back; the library
           itself; Grandma's kitchen (the room, the fridge, the clock); 1976:
           the same library, older and softer; the park: the fountain and
           birds, a little faded; the lounge (only the clock); home again
  music    audio/score.wav, ducked under the voice, and further where a line
           must cut through (the hook, the notes, "Saturday...", Grandma)
  sfx      the hook: two pencils writing back and forth, the camera pulling
           off the page, the DATE DUE card and 1976 stamping down; the shelf:
           the book eased out, the dust blown off, the card slid from its
           pocket, her own date stamped; page 23: the page, the underline; the
           notes: the pencil, word by word; the riffle through the book; every
           week: the date stamps, faster and faster; his flower, her star; the
           last page; NO ANSWER; the kitchen: the book slid across the table,
           her page turning; the reveal; 1976 on both halves of the screen;
           the park: her steps, his scarf as he turns; the lounge; the last
           stamp; Grandma's pencil; the book pushed back onto the shelf
then the gain to -14 LUFS, a soft ceiling for the few peaks, and a linear
two-pass loudnorm to -14 LUFS / -2 dBTP.

usage: python3 tools/mix_book.py toon_edit.py audio/mix.wav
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
RV = os.path.join(HERE, "..", "..", "rival")
sys.path.insert(0, os.path.join(UG, "tools"))
from mix_part2 import SR, db, decode, env_from, follower, place  # noqa: E402
from mix_part3 import loop_to  # noqa: E402

VOICE = "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,alimiter=limit=0.12:attack=3:release=60:level=false"

# where each shot is
PLACE = {
    "book": ("h_notes", "h_card", "s_card", "s_page", "s_margin", "s_three", "s_whoever2", "s_kept", "s_week",
             "s_signed", "s_last", "s_saturday", "s_that", "s_card2"),
    "library": ("s_found", "s_nobody", "s_know", "s_borrowed", "s_put"),
    "kitchen": ("s_showed", "s_turned", "s_quiet", "s_crying", "s_grandpa", "s_photo", "s_stars", "s_hers",
                "s_finally"),
    "lib76": ("s_fifty",),
    "park": ("s_never", "s_just", "s_went"),
    "lounge": ("s_gone",),
    "card": ("s_end",),
}


def main(edit_path, out_path):
    import compose_part2 as CP2
    c, ns = CP2.load_cues(edit_path)
    edit = ns["build"]()
    here = os.path.dirname(os.path.abspath(edit_path))
    A, SFX = os.path.join(here, "audio"), os.path.join(here, "audio", "sfx")
    A1, A2, A4, A5 = (os.path.join(UG, f"part{k}", "audio") for k in (1, 2, 4, 5))
    PSFX, FSFX, LSFX, SSFX, NSFX, RSFX = (os.path.join(d, "audio", "sfx") for d in (PP, FD, LR, SH, NS, RV))
    at, end = ns["at"], ns["end"]
    dur = edit.duration
    n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    S = lambda name, d=SFX: decode(os.path.join(d, name))  # noqa: E731

    # ---- voice
    vox = np.zeros((n, 2), np.float32)
    v = decode(os.path.join(A, "voiceover.wav"), VOICE)
    vox[: min(n, len(v))] = v[:n]
    for (p0, k0), (p1, k1), g in ((("Someone left", 0), ("ago.", 0), 1.5),
                                  (("That's your", 0), ("handwriting.", 1), 1.5),
                                  (("I never wrote", 0), ("went.", 2), 1.0),
                                  (("Yes.", 0), ("since.", 1), 1.5)):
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

    lib = loop_to(S("library.wav"), n)
    lib_far = loop_to(decode(os.path.join(SFX, "library.wav"), "lowpass=f=900"), n)
    lib_old = loop_to(decode(os.path.join(SFX, "library.wav"), "highpass=f=200,lowpass=f=3000"), n)
    fountain = loop_to(S("fountain.wav"), n)
    fountain_old = loop_to(decode(os.path.join(SFX, "fountain.wav"), "highpass=f=150,lowpass=f=4500"), n)
    birds_old = loop_to(decode(os.path.join(A5, "birds.wav"), "highpass=f=300,lowpass=f=5000"), n)
    room = loop_to(S("room.wav", FSFX), n)
    fridge = loop_to(decode(os.path.join(NSFX, "fridge.wav"), "lowpass=f=1500"), n)
    # a wall clock: tick, tock, once a second
    tick = decode(os.path.join(A4, "clock_tick.wav"))
    clock = np.zeros((n, 2), np.float32)
    for i in range(int(dur)):
        place(clock, tick, i + 0.37, 0.0 if i % 2 == 0 else -3.0)
    clock = clock * 0.5
    amb = (lib_far * db(-33)) * env["book"][:, None]
    amb += lib * db(-27) * env["library"][:, None]
    amb += (room * db(-30) + fridge * db(-36) + clock * db(-25)) * env["kitchen"][:, None]
    amb += lib_old * db(-31) * env["lib76"][:, None]
    amb += (fountain_old * db(-25) + birds_old * db(-33)) * env["park"][:, None]
    amb += (room * db(-31) + clock * db(-21)) * env["lounge"][:, None]
    amb += lib * db(-34) * env["card"][:, None]
    # "She turned the pages... and went quiet": only the clock is left
    qt = env_from([(0, 1), (c["quiet"] - 0.1, 1), (c["quiet"] + 0.3, 0.55), (c["crying"] + 0.5, 0.55),
                   (c["grandpa"], 1), (dur, 1)], n)
    amb *= qt[:, None]
    amb_out = amb * (1 - 0.5 * np.clip(ve / 0.05, 0, 1))[:, None]
    mix += amb_out

    # ---- music, ducked under the voice; and further where a line must cut through
    wins = [(0.0, c["found"], 3), (c["found"], c["page"], 2), (c["sam1"], c["three"], 3), (c["june1"], c["kept"], 2),
            (c["kept"], c["signed"], 2), (c["fifty"], c["never"], 3), (c["fin"], c["yes"], 2),
            (c["saturday"], c["that"], 3), (c["grandpa"], c["photo"], 4), (c["stars"], c["fifty"], 2),
            (c["never"], c["gone"], 3), (c["gone"], c["borrowed"], 2), (c["yes"], c["put"], 4),
            (c["put"], c["endcard"], 3)]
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
    pencil, riffle, page, shelf = S("pencil.wav"), S("riffle.wav"), S("page.wav"), S("shelf.wav")
    book, blow, dstamp, slip = S("book.wav"), S("blow.wav"), S("datestamp.wav"), S("slip.wav")
    pencil_old = decode(os.path.join(SFX, "pencil.wav"), "highpass=f=400,lowpass=f=5000")
    whoosh, swish, boom = S("whoosh.wav", A1), S("swish.wav", A1), S("boom.wav", A1)
    riser = S("riser.wav", A2)
    glint, sing, tink = S("glint.wav", LSFX), S("sing.wav", LSFX), S("tink.wav", LSFX)
    stamp = S("stamp.wav", SSFX)
    step, fabric = S("step.wav", FSFX), S("fabric.wav", FSFX)
    rng = np.random.default_rng(23)

    def card(t, gain=-15):
        place(big, stamp, t, gain)

    def write(spans, gain=-17, clip=None, buf=None):
        """the pencil, for each (t0, t1) the hand is writing"""
        clip = pencil if clip is None else clip
        for t0, t1 in spans:
            L = t1 - t0
            if L < 0.05:
                continue
            off = int(rng.uniform(0, max(0.01, len(clip) / SR - L - 0.05)) * SR)
            place(fx if buf is None else buf, clip[off:], t0, gain, length=L + 0.04)

    def spans_of(progress, t0, t1, step_=0.01):
        """where a progress function is moving: [(a, b)]"""
        out, a, prev = [], None, progress(t0)
        for t in np.arange(t0 + step_, t1, step_):
            p = progress(t)
            moving = p > prev + 1e-6
            if moving and a is None:
                a = t - step_
            if not moving and a is not None:
                out.append((a, t))
                a = None
            prev = p
        if a is not None:
            out.append((a, t1))
        return out

    # ---- HOOK: two pencils writing back and forth; the pull; DATE DUE; 1976 stamps down
    write([(0.12, 0.62), (0.68, 1.22)], -13)                                   # his
    write([(c["hook_b"], 1.75), (1.8, 2.12), (2.16, 2.42)], -14)               # hers
    place(big, riser, c["hook_thump"] - 2.0, -22, length=1.98)
    place(big, whoosh, c["hook_pull"] - 0.2, -20)
    place(big, swish, c["hook_card"] - 0.08, -19)
    place(fx, slip, c["hook_card"] + 0.02, -22)
    place(big, dstamp, c["hook_thump"] - 0.07, -7)                             # 1976
    place(big, boom, c["hook_thump"] - 0.02, -14)
    card(c["hook_thump"], -16)

    # ---- THE BOTTOM SHELF: the book eased out; the dust; the card; her stamp
    place(big, whoosh, c["found"] - 0.22, -21)
    place(fx, shelf, c["reach"] + 0.47, -12)                                   # (the book moves at 5.7 s)
    place(fx, fabric, c["reach"] - 0.25, -24)
    place(big, swish, c["nobody"] - 0.08, -24)
    place(fx, blow, c["puff"] - 0.22, -13)
    place(fx, glint, c["puff"] + 0.15, -27)
    place(big, swish, c["card"] - 0.08, -24)
    place(fx, page, c["card"] - 0.05, -22)                                     # the cover opens
    place(fx, slip, c["card"] + 0.15, -17)                                     # the card out of its pocket
    write([(c["circle"], c["circle"] + 0.45)], -18)                            # 1976, circled
    card(c["circle"] + 0.05, -17)                                              # LAST BORROWED: 1976
    place(big, dstamp, c["slam1"] - 0.08, -9)                                  # her own date
    place(big, boom, c["slam1"] - 0.02, -22)

    # ---- PAGE 23: the page, the underline, "in pencil..."
    place(big, swish, c["page"] - 0.08, -23)
    place(fx, page, c["flip23"] - 0.1, -12)
    write([(c["underline"], c["underline"] + 1.05)], -21)
    card(at("pencil...") - 0.03, -19)
    # HIS NOTE
    write([(c["sam1"], at("underlined", 1) + 0.15), (at("underlined", 1) + 0.18, at("this...") + 0.4),
           (at("have", 0) - 0.2, at("have", 0) + 0.15), (at("good") - 0.05, at("taste.") + 0.35)], -17)
    write([(at("taste.") + 0.4, at("taste.") + 0.75)], -20)                    # his flower

    # ---- THREE PAGES LATER: two pages; HER REPLY; "Rude. But fair."
    place(big, whoosh, c["three"] - 0.22, -23)
    place(fx, page, c["flipA"] - 0.1, -13)
    place(fx, page, c["flipA"] + 0.45, -15)
    write([(c["june1"], at("wrote", 1) + 0.3), (at("wrote", 1) + 0.33, at("you", 1) + 0.3),
           (at("terrible") - 0.05, at("terrible") + 0.45), (at("handwriting.") - 0.05, at("handwriting.") + 0.65)],
          -17)
    write([(at("handwriting.") + 0.65, at("handwriting.") + 0.95)], -20)       # her star
    write([(c["rude"], c["rude"] + 0.5), (at("But") - 0.05, at("fair.") + 0.4)], -17)

    # ---- THEY KEPT GOING: the riffle; EVERY WEEK: the stamps, faster and faster
    kt0, kt1 = c["kept"] + 0.1, c["week"] - 0.05
    nk = len(ns["KEPT"]) - 1
    for i in range(nk):
        place(fx, page, kt0 + (i + 0.12) * (kt1 - kt0) / nk - 0.05, -17 - (i % 3))
    place(fx, riffle, kt0 + 0.2, -22)
    ramp, ease_in = ns["ramp"], ns["ease_in"]
    last_n, last_t, k = 0, -1.0, 0
    for t in np.arange(c["week"] + 0.1, c["signed"], 0.005):
        nn_ = int(40 * ease_in(ramp(t, c["week"] + 0.1, c["signed"] - 0.35)) ** 0.8)
        if nn_ > last_n:
            if t - last_t >= 0.065:
                gap = t - last_t
                place(fx, dstamp, t - 0.07, -12 - 6 * float(np.clip((0.4 - gap) / 0.3, 0, 1)) - (k % 2))
                last_t, k = t, k + 1
            last_n = nn_
    place(big, swish, c["signed"] - 0.08, -23)
    # a flower (his), a star (hers)
    write([(c["flower"], c["flower"] + 0.55)], -15)
    card(c["flower"] + 0.1, -17)                                                # HIM
    write([(c["starpt"], c["starpt"] + 0.5)], -15)
    card(c["starpt"] + 0.1, -17)                                                # HER
    place(fx, tink, c["starpt"] + 0.45, -22)

    # ---- THE LAST PAGE: the riffle there; the underline; "Saturday..."
    place(big, whoosh, c["last"] - 0.22, -22)
    place(fx, riffle, c["last"] + 0.02, -15, length=1.1)
    place(fx, page, c["last"] + 0.85, -17)
    write([(c["married"], c["married"] + 0.9)], -21)
    sam_last = ns["sam_last_progress"]
    write(spans_of(sam_last, c["saturday"], c["that"]), -17)
    write([(at("scarf.") + 0.45, at("scarf.") + 0.8)], -20)
    # NO ANSWER.
    place(big, boom, c["noans"] - 0.02, -21)
    card(c["noans"], -14)

    # ---- I HAD TO KNOW: the library table; THE KITCHEN: the book slid across to her; her page
    place(big, whoosh, c["know"] - 0.22, -23)
    place(fx, book, at("know") + 0.3, -22)                                     # she lowers the book
    place(big, whoosh, c["showed"] - 0.22, -23)
    place(fx, shelf, c["slide"] - 0.02, -19, length=0.55, fade_out=0.15)       # slid across the table
    place(fx, book, c["slide"] + 0.72, -24)
    place(big, swish, c["turned"] - 0.08, -24)
    place(fx, page, c["turned"] + 0.2, -12)
    place(fx, fabric, c["quiet"] + 0.2, -27)
    # THAT'S YOUR GRANDPA'S HANDWRITING: her finger along the words
    place(big, swish, c["grandpa"] - 0.08, -24)
    place(fx, slip, c["grandpa"] + 0.35, -24, length=0.4)
    place(fx, slip, c["grandpa"] + 0.75, -26, length=0.4)
    # THE BLUE SCARF on the fridge; the little stars; WERE HERS
    place(big, whoosh, c["photo"] - 0.22, -22)
    card(c["photo"] + 0.25, -16)
    place(big, glint, c["photo"] + 0.3, -20)
    place(big, swish, c["stars"] - 0.08, -24)
    place(fx, tink, c["stars"] + 0.35, -22)
    place(fx, tink, c["stars"] + 0.6, -25)
    place(big, boom, c["hers"] - 0.02, -20)
    place(big, sing, end("hers.") + 0.04, -19, length=1.2, fade_out=0.6)
    card(c["hers"] + 0.25, -17)                                                 # IT WAS GRANDMA

    # ---- 1976: both halves of the screen, both writing
    place(big, riser, c["fifty"] - 1.3, -25, length=1.28)
    place(big, whoosh, c["fifty"] - 0.22, -20)
    write([(c["fifty"] + 0.1, c["split"] - 0.1)], -23, clip=pencil_old)
    place(big, swish, c["split"] - 0.05, -19)
    write([(c["split"] + 0.6, c["never"] - 0.2)], -24, clip=pencil_old)

    # ---- THE PARK, DEC 11 1976: he waits; her steps; he turns
    place(big, whoosh, c["never"] - 0.22, -21)
    t, i = c["just"] + 0.15, 0
    while t < c["went"] + 0.25:
        place(fx, step, t, -20 - (i % 2) * 2)
        t += 440 * 0.5 / 150.0 / 2
        i += 1
    place(fx, fabric, c["turnto"] + 0.02, -17)
    place(big, glint, c["turnto"] + 0.55, -23)

    # ---- GONE TWO YEARS: the lounge; ONE LAST TIME: the library, the stamp
    place(big, whoosh, c["gone"] - 0.25, -24)
    place(big, whoosh, c["borrowed"] - 0.22, -22)
    place(fx, book, c["borrowed"] + 0.35, -19)
    place(big, swish, c["card2"] - 0.08, -22)
    place(big, dstamp, c["slam2"] - 0.08, -9)
    place(big, boom, c["slam2"] - 0.02, -23)

    # ---- GRANDMA FINALLY WROTE BACK
    place(big, swish, c["fin"] - 0.08, -23)
    write(spans_of(ns["gran_progress"], c["fin"], c["put"]), -15)

    # ---- BACK ON THE SHELF: the book pushed in; the glow; the end card
    place(big, whoosh, c["put"] - 0.22, -22)
    place(fx, shelf[: int(0.5 * SR)][::-1].copy(), c["push"] + 0.2, -16, length=0.5)
    place(fx, book, c["push"] + 1.15, -18)
    place(big, glint, c["push"] + 1.7, -22)
    place(big, whoosh, c["endcard"] - 0.25, -21)
    place(big, boom, c["endcard"] - 0.01, -21)
    card(c["endcard"] + 0.3, -16)
    card(c["endcard"] + 0.45, -18)
    write([(c["endcard"] + 1.6, c["endcard"] + 2.1)], -18)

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
