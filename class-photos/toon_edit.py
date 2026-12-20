"""The Class Photos: a one-off 2D animated short in the style of The Umbrella
Girl, The Paper Planes, The First Date, The Lost Ring, The Snow Heart, The
Last Bus, The Night Shift Notes, The Rival, The Red Thread, Grandpa's Library
Book, The Time Capsule, The Wrong Number, The Secret Santa, The Blinking
Lights and The Last Train on New Year's Eve.

Every frame is drawn in code (tools/toon_photos.py, on top of the renderer,
the faces, hands and hair of the earlier films and the graduation gowns of The
Rival): no photos, no AI images.  Every cut is cued by a word of the voiceover
(`at("some phrase")`, looked up in audio/voiceover_words.json), so a new
recording re-times the film.  An AGE chip at the top keeps the story's year.

Story (told by June, 18, on graduation day)
  HOOK      All thirteen class photos on a corkboard, a red pen circle round the
            same boy in every one.  "The same boy was next to me in every class
            photo... for twelve years."
  SIX       The first photo, through Mr. Hale's camera: crooked home-cut bangs,
            two missing teeth.  Right next to her, a boy she's never talked to:
            Eli.
  7-10      Seven, eight, nine, ten: the prints land on the table one after
            another, and he is always there.  New classrooms, new haircuts, the
            same boy, always on her left.
  TWELVE    Her friends draw a pink heart round the two of them: "photo bf".
  FOURTEEN  Braces and the worst haircut of her life.  He was still there.
  SIXTEEN   She stands at the very end of the back row, on purpose.  When the
            photo comes back, he's right next to her.  Again.  The world's
            weirdest coincidence.
  GRADUATION The last class photo.  Old Mr. Hale took every single one.  After
            the flash he pulls her aside: "Twelve years, that boy has asked me
            the same thing.  Please, put me next to June."  (Eli at 6, 10, 14
            and 17 -- taller than Mr. Hale by then -- whispering to him.)
  OUTSIDE   Eli in his cap and gown: "I was too shy to talk to you.  So I made
            sure I was in every picture."
  ENDING    For the last photo she asks Mr. Hale for a favor too: just the two
            of them.  This time she asked.  The fourteenth photo goes up on the
            wall, with a heart instead of a circle.

Hidden clues, for rewatchers
  * in every class photo everybody looks at the camera except Eli: he is
    looking at her (from age six)
  * at sixteen she picked the end of the back row and he still ended up next
    to her: he asked Mr. Hale, again
  * Mr. Hale's hair gets whiter photo by photo
  * in the last photo it's the other way round: Eli looks at the camera and
    she looks at him
"""
import json
import math
import os
import re
import sys

import engine as E
import toon as T
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, lerp, smooth  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import toon_photos as L  # noqa: E402

SS = L.SS
R_ = L.R
W2 = 540

# ----------------------------------------------------------------- word cues
with open(os.path.join(HERE, "audio", "voiceover_words.json")) as _f:
    WORDS = [tuple(w) for w in json.load(_f)]


def _n(w):
    return re.sub(r"[^a-z0-9'-]", "", w.lower().replace("’", "'"))


_NW = [_n(w[0]) for w in WORDS]


def _find(phrase, nth=0):
    toks = [_n(x) for x in phrase.split()]
    hits = [i for i in range(len(_NW) - len(toks) + 1) if _NW[i:i + len(toks)] == toks]
    if len(hits) <= nth:
        raise KeyError(f"phrase not in the voiceover: {phrase!r}")
    return hits[nth], len(toks)


def at(phrase, nth=0):
    i, _ = _find(phrase, nth)
    return WORDS[i][1]


def end(phrase, nth=0):
    i, n = _find(phrase, nth)
    return WORDS[i + n - 1][2]


CUT = 0.10
C = dict(
    six=at("The first one,") - CUT,
    bangs=at("Crooked bangs.") - CUT,
    next=at("And right next") - CUT,
    eli=at("Eli.", 0) - 0.15,
    seven=at("At seven,") - CUT,
    eight=at("Eight.") - CUT,
    nine=at("Nine.") - CUT,
    ten=at("Ten.") - CUT,
    grid=at("New classrooms.") - CUT,
    twelve=at("At twelve,") - CUT,
    fourteen=at("At fourteen,") - CUT,
    still=at("He was still") - CUT,
    sixteen=at("At sixteen,") - CUT,
    purpose=at("On purpose.") - CUT,
    envelope=at("When the photo") - CUT,
    again=at("he was right") - CUT,
    coinc=at("I thought it") - CUT,
    grad=at("Then came graduation.") - CUT,
    hale=at("Old Mister Hale") - CUT,
    flash=at("After the flash,") - CUT,
    hale_talk=at("Twelve years, that") - CUT,
    w6=at("that boy has") - CUT,
    w10=at("asked me the") - 0.05,
    w14=at("the same thing.") - 0.05,
    w17=at("Please, put me") - CUT,
    every=at("Every single year.") - CUT,
    since=at("Since he was six.") - CUT,
    outside=at("I found Eli") - CUT,
    shy=at("I was too shy") - CUT,
    made=at("So I made sure") - CUT,
    react=at("every picture.") - 0.2,
    favor=at("So for the last") - CUT,
    two=at("Just the two") - CUT,
    final=at("This time,") - CUT,
)
C["endcard"] = end("who asked.") + 0.4
DURATION = round(C["endcard"] + 4.0, 2)
C["duration"] = DURATION
# moments the music and the mix listen for
C["flash6"] = end("I was six.") - 0.02
C["flash18"] = at("flash,") + 0.05
C["flash_final"] = end("two of us.") - 0.02
C["circles_hook"] = [0.55 + 0.2 * i for i in range(13)]
C["slams"] = [C["seven"] + 0.05, C["eight"] + 0.05, C["nine"] + 0.05, C["ten"] + 0.05]
C["circle7"] = at("again.") - 0.05
C["again"] = at("Again.", 1)
C["teeth"] = at("Two missing")
C["name"] = at("Eli.", 0)
C["grad_hit"] = at("graduation.")
C["please"] = at("Please, put me")
C["pin"] = C["final"] + 0.5
C["heart"] = at("who asked.") - 0.2
CUES = C


# ================================================================= helpers
def base(render, hud=None, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.4)
    if hud:
        st.update(render=R_.render_hud, inner=render, hud=hud)
    st.update(kw)
    return st


def ramp(u, a, b):
    return clamp((u - a) / max(1e-6, b - a))


def bump(u, a, b, c, d):
    return ramp(u, a, b) * (1 - ramp(u, c, d))


def cam_lerp(a, b, k, par=1.0):
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z, k=par)


def move(a, b, t0, t1, t, par=1.0):
    return cam_lerp(a, b, ease_io(ramp(t, t0, t1)), par=par)


def cam_path(keys, t, par=1.0):
    if t <= keys[0][0]:
        return WD.Camera(*keys[0][1], k=par)
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return cam_lerp(a, b, ease_io((t - t0) / max(1e-6, t1 - t0)), par=par)
    return WD.Camera(*keys[-1][1], k=par)


def pc_lerp(a, b, k):
    return (lerp(a[0], b[0], k), lerp(a[1], b[1], k), math.exp(lerp(math.log(a[2]), math.log(b[2]), k)))


def pc_move(a, b, t0, t1, t, ease=ease_io):
    return pc_lerp(a, b, ease(ramp(t, t0, t1)))


def pc_path(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return pc_lerp(a, b, ease_io((t - t0) / max(1e-6, t1 - t0)))
    return keys[-1][1]


def pshake(pc, t, t0, amt=10.0, d=0.35):
    if t < t0:
        return pc
    e = amt * math.exp(-(t - t0) / d * 3.0) / pc[2]
    return (pc[0] + e * math.sin(t * 61), pc[1] + e * math.sin(t * 47 + 1), pc[2])


def shake(cam, t, t0, amt=14.0, d=0.35):
    if t < t0:
        return cam
    e = amt * math.exp(-(t - t0) / d * 3.0)
    return WD.Camera(cam.cx + e * math.sin(t * 61), cam.cy + e * math.sin(t * 47 + 1), cam.zoom, k=cam.k)


def flash(t, t0, d=0.35, a=1.0):
    if t < t0 or t > t0 + d:
        return 0.0
    return a * (1 - (t - t0) / d) ** 2


def talk(t, t0, t1, rate=9.0, amt=0.4):
    if t < t0 or t > t1:
        return 0.0
    return amt * abs(math.sin((t - t0) * rate)) * (0.6 + 0.4 * math.sin((t - t0) * 3.1) ** 2)


def said(t, phrase, nth=0, amt=0.4):
    return talk(t, at(phrase, nth) - 0.04, end(phrase, nth), amt=amt)


def face_of(age, who, june_at=None, dy=0.0):
    d = L.kid_at(age, who, june_at)
    return (d["x"], d["y"] + dy)


def pscreen(px, py, pc):
    return (L.W / 2 + (px - pc[0]) * pc[2], L.H / 2 + (py - pc[1]) * pc[2])


def chip(text_fn, y=150, a_fn=None, col="#ffe8b0", edge="#d8b45a", size=50):
    """a dark rounded chip at the top"""
    def fn(cv, t):
        a = a_fn(t) if a_fn else 1.0
        if a <= 0:
            return
        txt = text_fn(t)
        w = SS.rich_width(txt, size, SS.F_XBOLD) + 90
        with SS.Xf(cv, W2, y, s=lerp(1.25, 1.0, ease_out(clamp(a * 1.6)))):
            cv.drawPath(SS.rrect(-w / 2, -48, w, 96, 48), SS.fill("#0a0c18", 0.7 * a))
            cv.drawPath(SS.rrect(-w / 2, -48, w, 96, 48), SS.stroke(edge, 3, a=0.85 * a))
            SS.rich(cv, txt, -w / 2 + 45, 18, size, col, SS.F_XBOLD, a=a)
    return fn


def age_chip(age, t0, t1):
    yr = L.YEAR0 + age - 6
    return chip(lambda tt: "AGE %d  ·  %d" % (age, yr), a_fn=lambda tt: bump(tt, t0, t0 + 0.15, t1 - 0.1, t1 + 0.05))


def year_chip(t0, t1, y0, y1, ta, tb):
    """a year counter that ticks from y0 to y1 between ta and tb"""
    def txt(tt):
        k = ramp(tt, ta, tb)
        return "%d" % int(round(lerp(y0, y1, k)))
    return chip(txt, a_fn=lambda tt: bump(tt, t0, t0 + 0.15, t1 - 0.1, t1 + 0.05), size=56)


def label(text_, x, y, t0, t1, size=48, col="#ffe8b0", edge="#d8b45a"):
    """a name-tag bubble pointing down at someone"""
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        xx, yy0 = x(t) if callable(x) else x, y(t) if callable(y) else y
        yy = yy0 + (1 - ease_out(ramp(t, t0, t0 + 0.3))) * 30
        sc = lerp(1.4, 1.0, ease_out(ramp(t, t0, t0 + 0.25)))
        w = SS.rich_width(text_, size, SS.F_XBOLD) + 60
        with SS.Xf(cv, xx, yy, s=sc):
            cv.drawPath(SS.rrect(-w / 2, -42, w, 84, 42), SS.fill("#0a0c18", 0.78 * a))
            cv.drawPath(SS.rrect(-w / 2, -42, w, 84, 42), SS.stroke(edge, 3, a=0.85 * a))
            SS.rich(cv, text_, -w / 2 + 30, 16, size, col, SS.F_XBOLD, a=a)
            cv.drawPath(SS.poly([(-16, 42), (16, 42), (0, 66)]), SS.fill("#0a0c18", 0.78 * a))
    return fn


def bubble(text_, x, y, t0, t1, size=44, tail=(-1, 1)):
    """a white speech bubble in a kid's handwriting"""
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        sc = lerp(0.6, 1.0, ease_out(ramp(t, t0, t0 + 0.3)))
        lines = text_.split("\n")
        f = R_._font(L.TEEN_HAND, size)
        w = max(f.measureText(ln) for ln in lines) + 70
        h = len(lines) * size * 1.25 + 40
        with SS.Xf(cv, x, y, s=sc):
            cv.drawPath(SS.rrect(-w / 2 + 6, -h / 2 + 8, w, h, 30), SS.fill("#000", 0.25 * a, blur=10))
            cv.drawPath(SS.poly([(tail[0] * 30, h / 2 - 4), (tail[0] * 80, h / 2 - 4),
                                 (tail[0] * 120 + tail[0] * 30, h / 2 + 60)]), SS.fill("#ffffff", a))
            cv.drawPath(SS.rrect(-w / 2, -h / 2, w, h, 30), SS.fill("#ffffff", a))
            for i, ln in enumerate(lines):
                L.text(cv, ln, 0, -h / 2 + 20 + size * 1.0 + i * size * 1.25, L.TEEN_HAND, size, "#2a3550", a=a)
    return fn


# ----------------------------------------------------------------- sets
def wall(t, hud=None, **kw):
    return base(L.render_wall, hud=hud, **kw)


def shoot(t, hud=None, **kw):
    return base(L.render_shoot, hud=hud, **kw)


def talk_set(t, hud=None, **kw):
    return base(L.render_talk, hud=hud, **kw)


def table(t, hud=None, **kw):
    return base(L.render_table, hud=hud, **kw)


def grid(t, hud=None, **kw):
    return base(L.render_grid, hud=hud, **kw)


def wall_cam_on(age, zoom, who="eli"):
    """a wall camera centred on someone's face in a print on the wall"""
    x, y, rot = L.slot_of(age)
    d = L.kid_at(age, who)
    sc = L.SLOT_W / L.PW
    dx, dy = (d["x"] - L.PW / 2) * sc, (d["y"] - L.PH / 2) * sc
    r = math.radians(rot)
    return (x + dx * math.cos(r) - dy * math.sin(r), y + dx * math.sin(r) + dy * math.cos(r), zoom)


def circles_until(t, times, ages=L.AGES, d=0.3):
    return {a: ease_out(ramp(t, tt, tt + d)) for a, tt in zip(ages, times)}


# ================================================================= the shots
def h_wall(u, t):
    """the hook: the corkboard, a red circle round the same boy in every photo"""
    c0 = wall_cam_on(6, 3.0)
    cam = cam_path([(0.0, c0), (0.35, c0), (3.2, (540, 1000, 1.0)), (C["six"], (540, 980, 1.04))], t)
    return wall(t, cam=cam, circles=circles_until(t, C["circles_hook"]))


def s_six(u, t):
    """the first one: age six, through Mr. Hale's camera; the flash"""
    t0, t1 = C["six"], C["bangs"]
    j = face_of(6, "june")
    pc = pc_move((600, 470, 1.05), (j[0] + 60, j[1] + 40, 1.6), t0, C["flash6"], t)
    return shoot(t, hud=[age_chip(6, t0, C["seven"])], age=6, pcam=pc, ui=1.0, focus="june",
                 focus_t=t0 + 0.4, flash=flash(t, C["flash6"]))


def s_bangs(u, t):
    """crooked bangs, two missing teeth: June at six, close"""
    t0, t1 = C["bangs"], C["next"]
    j = face_of(6, "june")
    pc = pc_path([(t0, (j[0], j[1] - 20, 5.0)), (C["teeth"] - 0.1, (j[0], j[1] - 10, 6.2)),
                  (t1, (j[0] + 6, j[1] + 26, 8.0))], t)

    def ex(d, st):
        if d["who"] == "june":
            st.update(grin=lerp(0.6, 1.0, ease_out(ramp(t, C["teeth"], C["teeth"] + 0.3))), t=t)
        return st
    sp = []
    if t > C["teeth"] + 0.25:
        x, y = pscreen(j[0], j[1] + 44 * 0.79 * L.photo_scale(6), pc)

        def spark(cv, tt, x=x, y=y):
            for k in range(3):
                R_.star4(cv, x + 70 * math.cos(k * 2.1 + tt * 3), y - 40 + 50 * math.sin(k * 2.1 + tt * 3), 16,
                         "#ffffff", a=0.8)
        sp.append(spark)
    return shoot(t, hud=[age_chip(6, C["six"], C["seven"])] + sp, age=6, pcam=pc, extra=ex)


def s_next(u, t):
    """right next to her: a boy she'd never even talked to (he's looking at her)"""
    t0, t1 = C["next"], C["eli"]
    j, e = face_of(6, "june"), face_of(6, "eli")
    pc = pc_path([(t0, (j[0] + 20, j[1] + 20, 4.2)), (t0 + 1.0, (e[0] - 10, e[1] + 30, 4.2)),
                  (t1, (e[0], e[1] + 20, 4.8))], t)
    return shoot(t, hud=[age_chip(6, C["six"], C["seven"])], age=6, pcam=pc)


def s_eli(u, t):
    """Eli."""
    t0, t1 = C["eli"], C["seven"]
    e = face_of(6, "eli")
    pc = pc_move((e[0], e[1] + 20, 4.8), (e[0], e[1] + 10, 5.6), t0, t1, t)
    x, y = pscreen(e[0], e[1] - 130, pc)
    return shoot(t, hud=[age_chip(6, C["six"], C["seven"]), label("ELI", x, max(y - 40, 360), C["name"] - 0.02,
                                                                 t1 + 0.2, size=64)], age=6, pcam=pc)


def _pile(t, top_age, t_land, under=()):
    """prints landing on the table: the older ones underneath, cached"""
    prints = []
    for i, a in enumerate(under):
        prints.append(dict(age=a, x=540 + 30 * math.sin(a * 2.3), y=900 + 20 * math.cos(a * 1.7), w=900,
                           rot=(L.hash01(a, 3) - 0.5) * 14))
    k = ease_out(ramp(t, t_land - 0.22, t_land))
    rot = lerp(-18, (L.hash01(top_age, 3) - 0.5) * 8, k)
    prints.append(dict(age=top_age, x=540, y=lerp(-400, 900, k), w=900 * lerp(1.15, 1.0, k), rot=rot,
                       shadow=lerp(2.0, 1.0, k)))
    return prints


def s_seven(u, t):
    """at seven, there he was again"""
    t0, t1 = C["seven"], C["eight"]
    tl = C["slams"][0] + 0.2
    pr = _pile(t, 7, tl)
    pr[-1].update(mode="vector", circle=ease_out(ramp(t, C["circle7"], C["circle7"] + 0.35)), circle_w=12)
    e = face_of(7, "eli")
    sc = 900 / L.PW
    ex, ey = 540 + (e[0] - L.PW / 2) * sc, 900 + (e[1] - L.PH / 2) * sc
    cam = shake(move((540, 900, 1.0), (ex - 60, ey + 40, 2.1), tl + 0.15, C["circle7"], t), t, tl, 18)
    return table(t, hud=[age_chip(7, t0, t1)], cam=cam, prints=pr)


def _slam(age, t0, t1, tl, under):
    def fn(u, t):
        pr = _pile(t, age, tl, under)
        pr[-1].update(circle=ease_out(ramp(t, tl + 0.12, tl + 0.4)), circle_w=22)
        cam = shake(WD.Camera(540, 900, 1.0 + 0.04 * ramp(t, tl, t1)), t, tl, 18)
        return table(t, hud=[age_chip(age, t0, t1)], cam=cam, prints=pr)
    return fn


s_eight = _slam(8, C["eight"], C["nine"], C["slams"][1] + 0.12, (7,))
s_nine = _slam(9, C["nine"], C["ten"], C["slams"][2] + 0.12, (7, 8))
s_ten = _slam(10, C["ten"], C["grid"], C["slams"][3] + 0.12, (7, 8, 9))


def s_grid(u, t):
    """new classrooms, new haircuts; same boy; always on my left"""
    return grid(t, t0=C["grid"], circle_t=at("Same boy.", 1) - 0.02, left_t=at("Always on") - 0.02)


def s_twelve(u, t):
    """at twelve: her friends' pink pen: a heart and 'photo bf'"""
    t0, t1 = C["twelve"], C["fourteen"]
    j, e = face_of(12, "june"), face_of(12, "eli")
    cx, cy = (j[0] + e[0]) / 2, (j[1] + e[1]) / 2
    sc = 1000 / L.PW
    hk = ramp(t, at("my friends") - 0.1, at("photo boyfriend.") - 0.1)
    wk = ramp(t, at("photo boyfriend.") - 0.15, t1 - 0.3)

    def doodle(cv, cx=cx, cy=cy):
        L.heart_doodle(cv, cx, cy + 14, 1.25, hk, w=9)
        L.hand_text(cv, "photo bf", cx + 210, cy - 150, 66, k=wk, rot=-10)
        if wk >= 1:
            R_.heart(cv, cx + 360, cy - 190, 0.45, col=L.PINK_INK)
    # the pen follows the drawing
    if hk < 1:
        u_ = hk * 2 * math.pi
        hx = 16 * math.sin(u_) ** 3
        hy = -(13 * math.cos(u_) - 5 * math.cos(2 * u_) - 2 * math.cos(3 * u_) - math.cos(4 * u_))
        px, py = cx + hx * 12.5, cy + 14 + hy * 12.5
    else:
        px, py = cx + 210 + lerp(-130, 130, wk), cy - 150 - 22 * lerp(-130, 130, wk) / 130
    PX, PY = 540 + (px - L.PW / 2) * sc, 900 + (py - L.PH / 2) * sc
    gx, gy = 540 + (cx - L.PW / 2) * sc, 900 + (cy - L.PH / 2) * sc
    cam = move((gx, gy + 20, 1.35), (gx, gy - 30, 1.7), t0, t1, t)
    return table(t, hud=[age_chip(12, t0, t1)], cam=cam,
                 prints=[dict(age=12, x=540, y=900, w=1000, mode="vector", overlay=doodle)],
                 items=[lambda cv, tt: L.gel_pen(cv, PX, PY, 1.0, rot=-30 + 6 * math.sin(tt * 9))])


def s_fourteen(u, t):
    """fourteen: braces and the worst haircut of her life"""
    t0, t1 = C["fourteen"], C["still"]
    j = face_of(14, "june")
    tb = at("braces")
    pc = pc_path([(t0, (600, 470, 1.15)), (tb - 0.3, (j[0], j[1] + 30, 3.4)), (at("worst haircut"), (j[0], j[1], 4.6)),
                  (t1, (j[0], j[1] - 30, 5.6))], t)

    def ex(d, st):
        if d["who"] == "june":
            st.update(grin=lerp(0.55, 1.0, ease_out(ramp(t, tb, tb + 0.3))), t=t, blush=0.4)
        return st
    return shoot(t, hud=[age_chip(14, t0, at("At sixteen,") - 0.1)], age=14, pcam=pc, extra=ex,
                 ui=1.0 - ramp(t, tb - 0.5, tb - 0.1), live=True)


def s_still(u, t):
    """he was still there"""
    t0, t1 = C["still"], C["sixteen"]
    j, e = face_of(14, "june"), face_of(14, "eli")
    pc = pc_move((j[0] + 40, j[1], 4.2), (e[0], e[1] + 20, 3.6), t0, t0 + 0.6, t)
    return shoot(t, hud=[age_chip(14, C["fourteen"], t1)], age=14, pcam=pc)


def s_sixteen(u, t):
    """sixteen: the very end of the back row, on purpose: nobody next to her"""
    t0, t1 = C["sixteen"], C["purpose"]
    j = face_of(16, "june")
    pc = pc_path([(t0, (600, 470, 1.1)), (at("the very end") - 0.1, (600, 470, 1.1)),
                  (t1, (j[0] + 140, j[1] + 120, 2.2))], t)
    return shoot(t, hud=[age_chip(16, t0, C["again"] + 1.0)], age=16, pcam=pc, ui=1.0, hide=("eli",),
                 focus="june", focus_t=at("row.") - 0.1)


def s_purpose(u, t):
    """on purpose: arms folded, a smirk (in front of the studio backdrop)"""
    t0, t1 = C["purpose"], C["envelope"]
    cam = move((540, 900, 1.0), (540, 870, 1.08), t0, t1, t)
    return talk_set(t, hud=[age_chip(16, C["sixteen"], C["again"] + 1.0)], bg="backdrop", bg_blur=6, cam=cam,
                    people=[dict(who="june", age=16, x=540, y=760, s=2.0, arms="cross",
                                 k=ease_out(ramp(t, t0, t0 + 0.3)), smile=0.55, turn=0.12, look=0.5, brow_up=0.6,
                                 tilt=-7)])


def s_envelope(u, t):
    """when the photo came back: the envelope, the print sliding out"""
    t0, t1 = C["envelope"], C["again"] - 0.65
    ok = ramp(t, t0 + 0.1, t0 + 0.5)
    sk = ease_io(ramp(t, t0 + 0.45, at("he was right") - 0.05))
    py = lerp(1080, 560, sk)
    cam = move((540, 960, 1.0), (540, 800, 1.12), t0, t1, t)
    return table(t, hud=[age_chip(16, C["sixteen"], C["again"] + 1.0)], cam=cam,
                 items=[lambda cv, tt: L.envelope(cv, 540, 1150, 1.2, open_k=ok, part="back", label="MAPLE HILL SCHOOL\nCLASS PHOTO 2024"),
                        lambda cv, tt: L.print_card(cv, 540, py, 820, 16, rot=-2, mode="cache"),
                        lambda cv, tt: L.envelope(cv, 540, 1150, 1.2, open_k=ok, part="front", label="MAPLE HILL SCHOOL\nCLASS PHOTO 2024")])


def s_again(u, t):
    """he was right next to me.  Again."""
    t0, t1 = C["again"] - 0.65, C["coinc"]
    j, e = face_of(16, "june"), face_of(16, "eli")
    pc = pc_path([(t0, (600, 470, 0.9)), (t0 + 0.9, ((j[0] + e[0]) / 2, j[1] + 60, 2.6)),
                  (t1, ((j[0] + e[0]) / 2 + 40, j[1] + 40, 3.1))], t)
    pc = pshake(pc, t, C["again"], 16)
    ck = ease_out(ramp(t, C["again"] - 0.05, C["again"] + 0.35))
    return shoot(t, hud=[age_chip(16, C["sixteen"], C["again"] + 1.0)], age=16, pcam=pc, live=False, ring=ck,
                 circle_w=10)


def s_coinc(u, t):
    """the world's weirdest coincidence: June at sixteen, in the corridor"""
    t0, t1 = C["coinc"], C["grad"]
    cam = move((540, 960, 1.0), (540, 900, 1.1), t0, t1, t)
    return talk_set(t, bg="hall", cam=cam, people=[
        dict(who="june", age=16, x=540, y=760, s=1.9, arms="shrug", k=ease_out(ramp(t, at("weirdest") - 0.4,
                                                                                    at("weirdest"))),
             smile=0.35, mouth=said(t, "I thought it was the world's weirdest coincidence.", amt=0.0),
             brow_up=0.7, tilt=-8, look=-0.4, lookv=-0.3)])


def s_grad(u, t):
    """then came graduation: the last class photo"""
    t0, t1 = C["grad"], C["hale"]
    pc = pc_path([(t0, (600, 470, 1.0)), (at("The last class") - 0.1, (600, 470, 1.08)),
                  (t1, (face_of(18, "june")[0] + 70, face_of(18, "june")[1] + 50, 1.8))], t)
    pc = pshake(pc, t, C["grad_hit"], 10)
    return shoot(t, hud=[age_chip(18, at("The last class") - 0.05, C["flash"] + 2.0)], age=18, pcam=pc, ui=1.0,
                 focus="june", focus_t=at("The last class") + 0.4)


def hale_cam(t, t0, flash_at=None, hk=1.0, s=1.55, y=760, talk_=0.0, smile=0.85):
    fl = flash(t, flash_at, d=0.4) if flash_at else 0.0
    return dict(people=[dict(who="hale", x=540, y=y, s=s, smile=smile, mouth=talk_, arms="camera",
                             cam_hands=(192, 380), hale_k=hk, look=0.0, lookv=0.2)],
                fg=[lambda cv, tt: L.big_camera(cv, 540, y + 540 * s / 1.55, 1.2 * s / 1.55, flash=fl)])


def s_hale(u, t):
    """old Mister Hale had taken every single one (his hair whitening, the years ticking)"""
    t0, t1 = C["hale"], C["flash"]
    ta, tb = at("every single one.") - 0.6, end("every single one.") + 0.2
    hk = 1.0 if t < at("had taken") else ramp(t, at("had taken"), tb)   # 2014 (greyer) -> 2026 (white)
    cam = move((540, 900, 1.0), (540, 840, 1.12), t0, t1, t)
    # a little flash on every year as the counter ticks
    yrs = [lerp(at("had taken"), tb, i / 12) for i in range(13)]
    fl = max([flash(t, y_, d=0.09, a=0.22) for y_ in yrs] + [0.0]) if t >= at("had taken") else 0.0
    st = hale_cam(t, t0, hk=hk)
    st["fg"] = [lambda cv, tt: L.big_camera(cv, 540, 1300, 1.2, flash=fl)]
    hud = [label("MR. HALE", 540, 340, at("Mister Hale") - 0.05, at("had taken") + 0.1, size=60),
           year_chip(at("had taken") - 0.05, t1 + 0.05, 2014, 2026, at("had taken"), tb)]
    return talk_set(t, hud=hud, bg="gym", cam=cam, flash=fl * 0.35, **st)


def s_flash(u, t):
    """after the flash, he pulled me aside"""
    t0, t1 = C["flash"], C["hale_talk"]
    fa = C["flash18"]
    if t < fa + 0.12:
        st = hale_cam(t, t0, flash_at=fa)
        cam = move((540, 900, 1.12), (540, 880, 1.2), t0, fa, t)
        return talk_set(t, bg="gym", cam=cam, flash=flash(t, fa, d=0.5, a=1.2), **st)
    bk = ramp(t, at("pulled me") - 0.2, at("aside.") + 0.1)
    cam = move((540, 940, 1.05), (560, 900, 1.12), fa, t1, t)
    return talk_set(t, bg="gym", bg_x=-80, cam=cam, flash=flash(t, fa, d=0.6, a=1.2), people=[
        dict(who="june", age=18, x=320, y=860, s=1.4, cap=True, smile=0.5, turn=0.35, look=1.0, brow_up=0.4,
             tilt=4, t_off=1.0),
        dict(who="hale", x=770, y=760, s=1.45, arms="beckon", k=bk, smile=0.6, turn=-0.3, look=-1.0, tilt=-6)])


def s_hale_talk(u, t):
    """Mr. Hale: twelve years"""
    t0, t1 = C["hale_talk"], C["w6"]
    cam = move((540, 900, 1.0), (540, 880, 1.06), t0, t1, t)
    return talk_set(t, bg="gym", bg_x=-80, bg_blur=14, cam=cam, people=[
        dict(who="hale", x=540, y=820, s=2.2, smile=0.55, mouth=said(t, "Twelve years,", 1), turn=-0.1, look=-0.3,
             brow_up=0.3, arms="side")])


def _whisper(age, hk, ey, s_e=1.45, hy=700, look_up=True, yr=2014, t0=0.0, t1=0.0, bub=None):
    def fn(u, t):
        cam = move((540, 960, 1.0), (540, 940, 1.06), t0, t1, t)
        up = -0.7 if look_up else 0.5
        ppl = [dict(who="hale", x=730, y=hy, s=1.45, hale_k=hk, smile=0.7, tilt=-8 if look_up else 6,
                    turn=-0.3, look=-1.0, lookv=-up, arms="side"),
               dict(who="eli", age=age, x=360, y=ey, s=s_e, arms="whisper", k=ease_out(ramp(t, t0, t0 + 0.25)),
                    turn=0.3, look=1.0, lookv=up, tilt=8 if look_up else -6, smile=0.3, blush=0.5,
                    mouth=talk(t, t0 + 0.1, t1, amt=0.25))]
        hud = [chip(lambda tt: "ELI · AGE %d" % age, a_fn=lambda tt: bump(tt, t0, t0 + 0.1, t1 - 0.05, t1 + 0.05), size=56)]
        if bub:
            hud.append(bub)
        return talk_set(t, bg="gym", bg_x=60, bg_blur=12, cam=cam, people=ppl, hud=hud)
    return fn


s_w6 = _whisper(6, 0.0, 1180, yr=2014, t0=C["w6"], t1=C["w10"])
s_w10 = _whisper(10, 0.35, 1040, yr=2018, t0=C["w10"], t1=C["w14"])
s_w14 = _whisper(14, 0.65, 860, yr=2022, t0=C["w14"], t1=C["w17"])
s_w17 = _whisper(17, 0.92, 560, hy=760, look_up=False, yr=2025, t0=C["w17"], t1=C["every"],
                 bub=bubble("please put me\nnext to June", 560, 300, C["please"] - 0.05, C["every"] + 0.1, size=66,
                            tail=(-1, 1)))


def s_every(u, t):
    """every single year: the wall again, every circle"""
    t0, t1 = C["every"], C["since"]
    cam = move((540, 980, 1.0), (540, 960, 1.06), t0, t1, t)
    return wall(t, cam=cam, circles={a: 1.0 for a in L.AGES})


def s_since(u, t):
    """since he was six: into the first photo -- he's looking at her"""
    t0, t1 = C["since"], C["outside"]
    c1 = wall_cam_on(6, 4.2)
    cam = move((540, 960, 1.06), c1, t0, t0 + 1.0, t)
    return wall(t, cam=cam, circles={a: 1.0 for a in L.AGES})


def s_outside(u, t):
    """I found Eli outside, in his cap and gown"""
    t0, t1 = C["outside"], C["shy"]
    jx = lerp(-260, 300, ease_out(ramp(t, t0 + 0.3, t0 + 1.4)))
    cam = move((540, 960, 1.0), (560, 920, 1.1), t0, t1, t)
    seen = ramp(t, t0 + 1.0, t0 + 1.4)
    return talk_set(t, bg="steps", bg_blur=8, cam=cam, people=[
        dict(who="eli", age=18, x=760, y=800, s=1.5, cap=True, smile=lerp(0.2, 0.7, seen), turn=lerp(0.1, -0.3, seen),
             look=lerp(0.3, -1.0, seen), lookv=lerp(0.4, 0.0, seen), arms="side"),
        dict(who="june", age=18, x=jx, y=880, s=1.5, cap=True, smile=0.5, turn=0.4, look=1.0, t_off=1.0)])


def s_shy(u, t):
    """I was too shy to talk to you"""
    t0, t1 = C["shy"], C["made"]
    cam = move((540, 900, 1.0), (540, 870, 1.08), t0, t1, t)
    return talk_set(t, bg="steps", bg_blur=14, bg_x=-60, cam=cam, people=[
        dict(who="eli", age=18, x=540, y=820, s=2.15, cap=True, arms="shy", k=ease_out(ramp(t, t0, t0 + 0.3)),
             smile=0.45, blush=0.7, look=-0.3, lookv=0.6, tilt=-6,
             mouth=said(t, "I was too shy to talk to you.", amt=0.35))])


def s_made(u, t):
    """so I made sure I was in every picture"""
    t0, t1 = C["made"], C["react"]
    cam = move((540, 870, 1.08), (540, 860, 1.14), t0, t1, t)
    return talk_set(t, bg="steps", bg_blur=14, bg_x=-60, cam=cam, people=[
        dict(who="eli", age=18, x=540, y=820, s=2.15, cap=True, arms="side", smile=0.75, blush=0.6, look=-0.6,
             lookv=0.0, tilt=4, mouth=said(t, "So I made sure I was in every picture.", amt=0.35))])


def s_react(u, t):
    """June: a tear, a smile"""
    t0, t1 = C["react"], C["favor"]
    cam = move((540, 880, 1.06), (540, 860, 1.12), t0, t1, t)
    return talk_set(t, bg="steps", bg_blur=14, bg_x=80, cam=cam, people=[
        dict(who="june", age=18, x=540, y=820, s=2.15, cap=True, arms="heart", k=ease_out(ramp(t, t0, t0 + 0.4)),
             smile=0.8, tear=0.8, drop=ramp(t, t0 + 0.2, t1), look=1.0, lookv=-0.1, brow=0.4, blush=0.5)])


def s_favor(u, t):
    """for the last photo, she asked Mr. Hale for a favor too"""
    t0, t1 = C["favor"], C["two"]
    cam = move((540, 960, 1.0), (560, 920, 1.08), t0, t1, t)
    nod = 4 * math.sin((t - at("favor too.")) * 9) * bump(t, at("favor too."), at("favor too.") + 0.1,
                                                          t1 - 0.3, t1)
    return talk_set(t, bg="steps", bg_blur=9, bg_x=120, cam=cam, people=[
        dict(who="june", age=18, x=320, y=860, s=1.45, cap=True, arms="point", point_dir=1,
             k=ease_out(ramp(t, at("I asked Mister") - 0.2, at("I asked Mister") + 0.2)), smile=0.7, turn=0.4,
             look=1.0, mouth=said(t, "So for the last photo, I asked Mister Hale for a favor too.", amt=0.3)),
        dict(who="hale", x=780, y=760, s=1.45, smile=lerp(0.5, 1.0, ramp(t, at("favor too."), at("favor too.") + 0.3)),
             turn=-0.3, look=-1.0, tilt=-6 + nod, arms="side", strap=True)])


def s_two(u, t):
    """just the two of us: the camera's view, the flash"""
    t0, t1 = C["two"], C["final"]
    pc = pc_move((600, 420, 1.0), (600, 380, 1.35), t0, C["flash_final"], t)
    return shoot(t, scene="final", pcam=pc, ui=1.0, june_k=lerp(0.0, 1.0, ramp(t, t0 + 0.2, t0 + 0.7)),
                 flash=flash(t, C["flash_final"], d=0.5, a=1.2))


def s_final(u, t):
    """this time, I was the one who asked: the last photo goes up on the wall"""
    t0 = C["final"]
    tp = C["pin"]
    fx, fy, _ = L.slot_of("final", final=True)
    cam = cam_path([(t0, (fx, fy - 40, 2.6)), (C["heart"] + 0.4, (fx - 40, fy - 60, 2.2)),
                    (C["endcard"] + 0.4, (540, 1040, 1.15)), (DURATION, (540, 980, 1.0))], t)
    fk = ramp(t, t0 - 0.1, tp + 0.05)                    # the print drops in and lands on the pin
    return wall(t, cam=cam, circles={a: 1.0 for a in L.AGES}, final=max(0.001, fk),
                heart=ramp(t, C["heart"], C["heart"] + 0.7),
                dim_end=0.42 * ease_io(ramp(t, C["endcard"] + 0.2, C["endcard"] + 1.0)),
                flash=flash(t, t0, d=0.4, a=0.8))


# =================================================================== overlays
WHITE, YELLOW, RED, PINK, GOLD, BLUE, GREEN = ((255, 255, 255), (255, 214, 77), (255, 70, 90), (255, 150, 200),
                                               (255, 200, 70), (110, 170, 255), (110, 220, 140))


def stamp(t0, t1, text, col=YELLOW, cy=330, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    shots = [
        S_(0.0, c["six"], h_wall, "hook: the wall of class photos, a red circle round the same boy in every one"),
        S_(c["six"], c["bangs"], s_six, "age 6 through Mr. Hale's camera; flash"),
        S_(c["bangs"], c["next"], s_bangs, "crooked bangs, two missing teeth"),
        S_(c["next"], c["eli"], s_next, "right next to her: a boy she's never talked to"),
        S_(c["eli"], c["seven"], s_eli, "Eli"),
        S_(c["seven"], c["eight"], s_seven, "age 7: the print lands; there he was again"),
        S_(c["eight"], c["nine"], s_eight, "age 8"),
        S_(c["nine"], c["ten"], s_nine, "age 9"),
        S_(c["ten"], c["grid"], s_ten, "age 10"),
        S_(c["grid"], c["twelve"], s_grid, "new classrooms, new haircuts, same boy, always on my left"),
        S_(c["twelve"], c["fourteen"], s_twelve, "age 12: the pink heart, photo bf"),
        S_(c["fourteen"], c["still"], s_fourteen, "age 14: braces, the worst haircut"),
        S_(c["still"], c["sixteen"], s_still, "he was still there"),
        S_(c["sixteen"], c["purpose"], s_sixteen, "age 16: the very end of the back row"),
        S_(c["purpose"], c["envelope"], s_purpose, "on purpose"),
        S_(c["envelope"], c["again"], s_envelope, "the photo comes back"),
        S_(c["again"], c["coinc"], s_again, "he was right next to her. Again."),
        S_(c["coinc"], c["grad"], s_coinc, "the world's weirdest coincidence"),
        S_(c["grad"], c["hale"], s_grad, "graduation: the last class photo"),
        S_(c["hale"], c["flash"], s_hale, "old Mr. Hale took every single one"),
        S_(c["flash"], c["hale_talk"], s_flash, "the flash; he pulls her aside"),
        S_(c["hale_talk"], c["w6"], s_hale_talk, "Mr. Hale: twelve years"),
        S_(c["w6"], c["w10"], s_w6, "Eli at six whispering to Mr. Hale"),
        S_(c["w10"], c["w14"], s_w10, "Eli at ten"),
        S_(c["w14"], c["w17"], s_w14, "Eli at fourteen"),
        S_(c["w17"], c["every"], s_w17, "Eli at seventeen, taller than Mr. Hale: please put me next to June"),
        S_(c["every"], c["since"], s_every, "every single year: the wall"),
        S_(c["since"], c["outside"], s_since, "since he was six: into the first photo"),
        S_(c["outside"], c["shy"], s_outside, "Eli outside in his cap and gown"),
        S_(c["shy"], c["made"], s_shy, "I was too shy to talk to you"),
        S_(c["made"], c["react"], s_made, "so I made sure I was in every picture"),
        S_(c["react"], c["favor"], s_react, "June: a tear, a smile"),
        S_(c["favor"], c["two"], s_favor, "she asks Mr. Hale for a favor"),
        S_(c["two"], c["final"], s_two, "just the two of them: the flash"),
        S_(c["final"], DURATION, s_final, "the last photo goes up on the wall; end card"),
    ]
    hook = dict(t1=c["six"] + 0.02, lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=60, spans=[("The same boy was next to me", WHITE)], cx=W2,
                               cy=170, stroke=8)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=60, spans=[("in", WHITE)], cx=W2, cy=255, stroke=8)),
        dict(t=at("every class") - 0.1, item=dict(font=E.F_XBOLD, size=100, spans=[("EVERY", YELLOW)], cx=W2, cy=360,
                                                   stroke=10)),
        dict(t=at("class photo...") - 0.05, item=dict(font=E.F_XBOLD, size=88, spans=[("CLASS PHOTO...", YELLOW)],
                                                       cx=W2, cy=465, stroke=10, emoji=("📸", 76))),
    ])
    overlays = [
        stamp(at("twelve years.") - 0.05, c["six"], "12 YEARS", col=RED, cy=1560, size=150, emoji=("😳", 110)),
        stamp(at("Crooked") - 0.02, at("Two missing") - 0.05, "CROOKED BANGS", col=WHITE, cy=330, size=92,
              emoji=("✂️", 80)),
        stamp(at("Two missing") - 0.02, c["next"], "2 MISSING TEETH", col=YELLOW, cy=330, size=88, emoji=("🦷", 78)),
        stamp(at("never even") - 0.05, c["eli"] + 0.02, "NEVER TALKED", col=WHITE, cy=330, size=96, emoji=("🤐", 80)),
        stamp(at("again.") - 0.02, c["eight"], "AGAIN", col=YELLOW, cy=330, size=120, emoji=("👀", 96)),
        stamp(c["slams"][1] + 0.25, c["nine"], "8", col=WHITE, cy=330, size=200, anim="pop"),
        stamp(c["slams"][2] + 0.25, c["ten"], "9", col=WHITE, cy=330, size=200, anim="pop"),
        stamp(c["slams"][3] + 0.25, c["grid"], "10", col=WHITE, cy=330, size=200, anim="pop"),
        stamp(at("Same boy.", 1) - 0.02, at("Always on"), "SAME BOY", col=RED, cy=960, size=120, emoji=("🔴", 90)),
        stamp(at("Always on") - 0.02, c["twelve"], "ALWAYS ON MY LEFT", col=YELLOW, cy=960, size=80, emoji=("👉", 72)),
        stamp(at("photo boyfriend.") - 0.05, c["fourteen"], "PHOTO BOYFRIEND", col=PINK, cy=330, size=90,
              emoji=("💕", 78)),
        stamp(at("braces") - 0.02, at("worst haircut") - 0.1, "BRACES", col=WHITE, cy=330, size=110, emoji=("😬", 90)),
        stamp(at("worst haircut") - 0.05, c["still"], "WORST HAIRCUT EVER", col=YELLOW, cy=330, size=82,
              emoji=("💇", 72)),
        stamp(at("still there.") - 0.05, c["sixteen"], "STILL THERE", col=WHITE, cy=330, size=110, emoji=("🙂", 90)),
        stamp(at("the very end") - 0.05, c["purpose"], "THE VERY END", col=WHITE, cy=330, size=104, emoji=("👈", 86)),
        stamp(at("On purpose.") - 0.02, c["envelope"], "ON PURPOSE", col=YELLOW, cy=330, size=118, emoji=("😏", 96)),
        stamp(c["again"] - 0.02, c["coinc"], "AGAIN.", col=RED, cy=330, size=150, emoji=("😳", 110)),
        stamp(at("coincidence.") - 0.1, c["grad"], "COINCIDENCE?", col=WHITE, cy=330, size=100, emoji=("🤔", 86)),
        stamp(c["grad_hit"] - 0.02, at("The last class"), "GRADUATION", col=YELLOW, cy=330, size=110, emoji=("🎓", 90)),
        stamp(at("The last class") - 0.02, c["hale"], "THE LAST PHOTO", col=WHITE, cy=330, size=100, emoji=("📸", 86)),
        stamp(at("every single one.") - 0.05, c["flash"], "EVERY SINGLE ONE", col=YELLOW, cy=330, size=88,
              emoji=("📷", 76)),
        stamp(at("pulled me") - 0.05, c["hale_talk"], "PULLED ME ASIDE", col=WHITE, cy=330, size=92, emoji=("🤫", 78)),
        stamp(at("Twelve years,", 1) + 0.1, c["w6"], "12 YEARS", col=YELLOW, cy=330, size=130, emoji=("🗓️", 100)),
        stamp(at("asked me") - 0.02, c["please"] - 0.05, "HE ASKED", col=WHITE, cy=330, size=110, emoji=("🤫", 90)),
        stamp(at("Every single year.") - 0.02, c["since"], "EVERY. SINGLE. YEAR.", col=YELLOW, cy=330, size=84,
              emoji=("🥹", 74)),
        stamp(at("Since he was six.") + 0.1, c["outside"], "SINCE HE WAS 6", col=WHITE, cy=330, size=96,
              emoji=("😭", 84)),
        stamp(at("cap and gown.") - 0.05, c["shy"], "ELI", col=GREEN, cy=330, size=130, emoji=("🎓", 100)),
        stamp(at("too shy") - 0.02, c["made"], "TOO SHY", col=WHITE, cy=330, size=120, emoji=("🙈", 96)),
        stamp(at("every picture.") - 0.05, c["favor"], "EVERY PICTURE", col=YELLOW, cy=330, size=96, emoji=("📸", 82)),
        stamp(at("a favor") - 0.05, c["two"], "A FAVOR", col=YELLOW, cy=330, size=120, emoji=("🤞", 96)),
        stamp(at("two of us.") - 0.05, c["final"] + 0.1, "JUST THE TWO OF US", col=WHITE, cy=330, size=80,
              emoji=("💛", 72)),
        stamp(at("who asked.") - 0.25, c["endcard"], "I ASKED", col=YELLOW, cy=330, size=130, emoji=("❤️", 100)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.4, item=dict(font=E.F_XBOLD, size=104, text="The Class Photos", cx=W2, cy=330, stroke=8,
                                   fill=YELLOW, emoji=("📸", 90))),
        dict(t=t0 + 0.55, item=dict(font=E.F_XBOLD, size=60, text="12 years. 13 photos. 1 boy.", cx=W2, cy=440,
                                    stroke=6, fill=WHITE)),
        dict(t=t0 + 1.4, item=dict(font=E.F_XBOLD, size=56, text="Tag the person who's", cx=W2, cy=1560, stroke=5,
                                   fill=WHITE)),
        dict(t=t0 + 1.55, item=dict(font=E.F_XBOLD, size=56, text="in all your photos", cx=W2, cy=1640, stroke=5,
                                    fill=WHITE, emoji=("👀", 54))),
    ])
    mute = [(0.0, c["six"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=mute)


EDIT = build()
