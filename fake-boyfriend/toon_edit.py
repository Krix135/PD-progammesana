"""The Fake Boyfriend: a one-off 2D animated short in the style of The Umbrella Girl
and the films after it (see README.md for the list).

Every frame is drawn in code (tools/toon_fake.py, on top of the renderer, the
faces and the hands of the earlier films): no photos, no AI images.  Every cut is
cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Tess)
  HOOK      She grabs a stranger.  He's a little too good at it.
  WAITING   A blind date, a name, a sunflower.  Two o'clock.  Two thirty.
  THE GUY   "I'm waiting for someone."  "Yeah.  Me."
  THE FAKE  "Sorry I'm late, babe!"  "Hi... honey.  I got your usual."
  THE TWIST "Nothing, Tess."  She never told him her name.
  THE END   Three years later, she really is late.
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
import toon_fake as B  # noqa: E402

SS = B.SS
R_ = B.R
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


WHITE, YELLOW, RED, PINK, GOLD, BLUE, GREEN = ((255, 255, 255), (255, 214, 77), (255, 70, 90), (255, 150, 200),
                                               (255, 200, 70), (110, 170, 255), (110, 220, 140))

CUT = 0.10
K_ = dict(
    saturday="Saturday. My first", phone="All I knew", two="Two o'clock. No", nosun="No sunflower. Two", thirty="Two thirty. No", nosun2="No sunflower. Then", guy="Then this guy",
    smile="Smile, gorgeous. I'm", waiting="I'm waiting for", yeah="Yeah. Me.", no="I said no.", closer="He moved his", stood="So I stood", grab="and grabbed the", late="Sorry I'm late,",
    spoon="He dropped his", ears="His ears went", then="And then... Hi...", hi="Hi... honey.", usual="I got your", oat="Oat latte. Two", thatis="That is my", how="Him? How did",
    cafe="In a café.", wow="Wow. He was", pushy="And the pushy", saved="You saved me!", nothing="Nothing, Tess.", never="I never told", saw="Then I saw", wes="Wes? I've", forty="I've been trying",
    practiced="He'd even practiced.", sat="So I sat", imwow="Hi. I'm... wow.", years="That was three", today="And today, everyone", forme="For me. Sorry",
)
C = {k: at(v) - CUT for k, v in K_.items()}
C["late2"] = at("Sorry I'm late,", 1) - CUT
C["usual2"] = at("I got your", 1) - CUT
C["endcard"] = end("your usual.", 1) + 0.4
DURATION = round(C["endcard"] + 3.6, 2)
C["duration"] = DURATION
# moments the music and the mix listen for
C["yank"] = at("guy I saw.") - .02       # the menu goes
C["poof"] = at("Gone. You") - .06        # so does the pushy guy
C["petal"] = at("A sunflower. Wes?") - .04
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


def said(t, phrase, nth=0, amt=0.95):
    return talk(t, at(phrase, nth) - 0.04, end(phrase, nth), amt=amt)



def chip(text_fn, y=150, a_fn=None, col="#ffe8b0", edge="#d8b45a", size=50):
    """a dark rounded chip at the top"""
    def fn(cv, t):
        a = a_fn(t) if a_fn else 1.0
        if a <= 0:
            return
        txt = text_fn(t)
        w = SS.rich_width(txt, size, B.F_XBOLD) + 90
        with SS.Xf(cv, W2, y, s=lerp(1.25, 1.0, ease_out(clamp(a * 1.6)))):
            cv.drawPath(SS.rrect(-w / 2, -48, w, 96, 48), SS.fill("#0a0c18", 0.7 * a))
            cv.drawPath(SS.rrect(-w / 2, -48, w, 96, 48), SS.stroke(edge, 3, a=0.85 * a))
            SS.rich(cv, txt, -w / 2 + 45, 18, size, col, B.F_XBOLD, a=a)
    return fn


def bubble(text_, x, y, t0, t1, size=44, tail=(-1, 1)):
    """a white speech bubble in handwriting"""
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        sc = lerp(0.6, 1.0, ease_out(ramp(t, t0, t0 + 0.3)))
        lines = text_.split("\n")
        f = R_._font(B.HAND, size)
        w = max(f.measureText(ln) for ln in lines) + 70
        h = len(lines) * size * 1.25 + 40
        with SS.Xf(cv, x, y, s=sc):
            cv.drawPath(SS.rrect(-w / 2 + 6, -h / 2 + 8, w, h, 30), SS.fill("#000", 0.25 * a, blur=10))
            cv.drawPath(SS.poly([(tail[0] * 30, h / 2 - 4), (tail[0] * 80, h / 2 - 4),
                                 (tail[0] * 120 + tail[0] * 30, h / 2 + 60)]), SS.fill("#ffffff", a))
            cv.drawPath(SS.rrect(-w / 2, -h / 2, w, h, 30), SS.fill("#ffffff", a))
            for i, ln in enumerate(lines):
                B.text(cv, ln, 0, -h / 2 + 20 + size * 1.0 + i * size * 1.25, B.HAND, size, "#4a2a1a", a=a)
    return fn



WARM = (.88, .97, 1.06)
CLK2, CLK3 = (2, 0), (2, 30)


def per(who, x, y, s, **k):
    return lambda cv, t: B.person(cv, x, y, s, dict(k, who=who, t=t))


def sit(who, x, y, s, **k):
    return lambda cv, t: B.seat(cv, who, x, y, s, dict(k, t=t))


def F(fn, *a, **k):
    return lambda cv, t: fn(cv, *a, **k)


def tbl(x, y, w, floor=2100):
    return F(B.V.table, x, y, w, floor=floor)


def cup(x, y, s, **k):
    return lambda cv, t: B.V.cup(cv, x, y, s, t, **k)


def cafe(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    kw.setdefault("bg", "cafe")
    kw.setdefault("clock", CLK3 if t >= C["thirty"] else CLK2)
    return base(B.render_home, hud=hud, **kw)


def flat(t, fn, cam=None, hud=None, **kw):
    """a close-up of one thing"""
    return base(B.render_home, hud=hud, bg="plain", blur_bg=0, cam=cam or WD.Camera(540, 960, 1.0), items=[fn], **kw)


def garden(t, hud=None, **kw):
    kw.setdefault("cam", WD.Camera(540, 960, 1.0))
    return base(B.render_home, hud=hud, bg="garden", **kw)


def hidden(x, y, s, dy=0.0, **k):
    """somebody behind an upside-down menu.  dy > 0: he looks over the top"""
    return per("wes", x, y, s, sit=1, hl=(-76, 66 + dy, .1, 8), hr=(76, 66 + dy, .1, -8), over=lambda cv: B.menu(cv, x, y + (6 + dy) * s, s * 1.1), **k)


def his_table(x=850, y=850, s=.62, dy=0.0, up=0.0, **k):
    """the next table: the man behind the menu, and two cups"""
    yy = y - up * s
    return [F(B.V.chair, x, y + 400 * s, s * 1.05), lambda cv, t: B.lap(cv, "wes", x, y, s), hidden(x, yy, s, dy, **k), tbl(x, y + 400 * s, 250 * s, y + 1120 * s),
            cup(x - 90 * s, y + 405 * s, .8 * s), cup(x + 90 * s, y + 405 * s, .8 * s)]


def pals(cv, t):
    B.frank_dot(cv, t)


def duo(t, tess=None, wes=None, slide=None, flower=0.0, x0=330, x1=750, stand=True):
    """the two of them at his table: she stands with a hand on his shoulder, or sits"""
    tk = dict(dict(smile=.9, turn=.3, look=.6), **(tess or {}))
    wk = dict(dict(turn=-.3, look=-.5, hl=(-60, 372, .3, 60), hr=(70, 372, .3, -60)), **(wes or {}))
    out = [sit("wes", x1, 880, 1.25, **wk)]
    if stand:
        out.append(per("tess", x0, 690, 1.25, **dict(dict(hr=(236, 306, .15, 76), hl=(-96, 330, .2, 60)), **tk)))
    else:
        out.append(sit("tess", x0, 880, 1.25, **dict(dict(hl=(-70, 372, .3, 60), hr=(60, 372, .3, -60)), **tk)))
    out.append(tbl(560, 1392, 470))
    if slide is not None:
        out.append(cup(lerp(640, 410, slide), 1404, 1.0, hrt=1))
        out.append(cup(886, 1408, 1.0))
    if flower:
        out.append(lambda cv, tt: B.sunflower(cv, 560, 1010, .8, 4))
    return out


def hearts(x, y, t0, n=5, col="#ff5a6e"):
    def fn(cv, t):
        for i in range(n):
            u = ((t - t0) * .55 + i / n) % 1
            B.heart(cv, x + 260 * (B.hash01(i, 3) - .5) + 24 * math.sin(4 * u + i), y - 330 * u, .5 + .4 * B.hash01(i, 5), col, a=.9 * ramp(t, t0, t0 + .3) * (1 - u))
    return fn


# ================================================================= the shots
def h_hook(u, t):
    """the hook: she grabs him; his face; and then he's far too good at it"""
    n1, n2 = at("be my boyfriend...") - .06, at("and he was") - .08
    if t < n1:
        k = ease_out(ramp(t, 0, .3))
        cam = shake(move((560, 900, 1.12), (580, 880, 1.24), 0, n1, t), t, .14, 12)
        return cafe(t, cam=cam, blur_bg=6, clock=CLK3, blur_far=3.5, far=[per("guy", 90, 800, .8, turn=.5, look=.9, brow=.7, brow_up=.6, smile=-.3, hl=(-150, 250, .9, -20), hr=(150, 250, .9, 20))], items=duo(
            t, tess=dict(smile=1, mouth=.75 * bump(t, 0, .1, .9, 1.2), brow_up=.9, look=-.8, turn=-.1, tilt=5 * k), wes=dict(eyes_wide=1, brow_up=1, smile=0, mouth=.25, look=-.7, ears=ramp(t, .4, 1.2), tilt=6 * k, bounce=-16 * (1 - k)), slide=0.0))
    if t < n2:
        cam = move((540, 830, 1.5), (540, 820, 1.75), n1, n2, t)
        return cafe(t, cam=cam, blur_bg=8, clock=CLK3, items=[sit("wes", 540, 850, 1.4, eyes_wide=1, brow_up=1, mouth=.2, look=.1, ears=1, fog=.5 * ramp(t, n1, n2)), lambda cv, tt: B.steamy(cv, 540, 850, tt)])
    k = ease_io(ramp(t, at("a little too") - .1, at("good at it.") + .1))
    cam = move((580, 830, 1.12), (600, 820, 1.24), n2, C["saturday"], t)
    return cafe(t, cam=cam, blur_bg=6, clock=CLK3, tint=WARM, items=duo(t, slide=k, tess=dict(brow_up=.8, eyes_wide=.6, smile=.2, look=.8, turn=.4, lookv=.4),
                                                       wes=dict(smile=1, look=-.8, ears=.5, wink=bump(t, at("good at it.") + .1, at("good at it.") + .2, 4.7, 4.85), brow_up=.4, hl=(lerp(-40, -210, k), 378, .3, -70))))


def s_saturday(u, t):
    """Saturday: she's early, and hopeful"""
    t0, t1 = C["saturday"], C["phone"]
    b = (t - t0) * 2.2
    x = lerp(-240, 420, ease_out(ramp(t, t0 - .4, t1 - .7)))
    w = b if t < t1 - .7 else 0
    cam = move((160, 950, 1.0), (430, 930, 1.12), t0, t1, t)
    return cafe(t, cam=cam, blur_bg=2, far=[pals], items=[per("tess", x, 690, 1.12, smile=1, turn=.4, look=.7, blush=.6, brow_up=.4, walk=w, bounce=-10 * abs(math.sin(math.pi * w)), hl=(-120, 380, .3, 170), hr=(120, 200, .6, 20 + 14 * math.sin(t * 13)) if t > t1 - 1.0 else (120, 380, .3, -170))])


def s_phone(u, t):
    """what Chloe told her"""
    t0, t1 = C["phone"], C["two"]
    k1, k2 = ramp(t, at("Wes, and that") - .3, at("Wes, and that")), ramp(t, at("bring a") - .1, at("bring a") + .2)
    k3 = ramp(t, at("sunflower. Two") + .12, at("sunflower. Two") + .4)
    return flat(t, lambda cv, tt: B.phone(cv, tt, k1, k2, k3), cam=move((540, 940, .98), (540, 1080, 1.14), t0, t1, t))


def s_two(u, t):
    """two o'clock"""
    t0, t1 = C["two"], C["nosun"]
    return flat(t, lambda cv, tt: B.clock_face(cv, tt, 1, 60 - 3 * (1 - ease_out(ramp(tt, t0, t0 + .35)))), cam=move((540, 940, 1.1), (540, 930, 1.22), t0, t1, t))


def waiting(t, t0, t1, dy, look, tess):
    cam = move((560, 920, 1.12), (580, 910, 1.2), t0, t1, t)
    return cafe(t, cam=cam, blur_bg=4, items=his_table(860, 800, .66, dy=dy, look=look, turn=-.2, brow_up=.8, eyes_wide=.4) + [sit("tess", 350, 940, 1.3, **tess), tbl(350, 1470, 360), cup(480, 1480, 1.0, steam=0, full=.2)])


def s_nosun(u, t):
    """no sunflower.  (And a man with a menu)"""
    t0, t1 = C["nosun"], C["thirty"]
    q = math.sin((t - t0) * 4.2)
    return waiting(t, t0, t1, 0, 0, dict(smile=.5, look=q, turn=.5 * q, brow_up=.6, hl=(-70, 372, .3, 60), hr=(60, 372, .3, -60)))


def s_thirty(u, t):
    """two thirty"""
    t0, t1 = C["thirty"], C["nosun2"]
    return flat(t, lambda cv, tt: B.clock_face(cv, tt, 2, 30 * ease_io(ramp(tt, t0 + .02, t0 + .6))), cam=move((540, 930, 1.2), (540, 930, 1.36), t0, t1, t))


def s_nosun2(u, t):
    """still nothing.  He looks over the menu; he ducks"""
    t0, t1 = C["nosun2"], C["guy"]
    dy = 62 * bump(t, t0 + .05, t0 + .3, t0 + .85, t0 + .95)
    return waiting(t, t0, t1, dy, -.9, dict(smile=-.4, brow=.6, look=-.5, lookv=.6, turn=-.3, tilt=-9, hl=(-46, 82, .1, 18), hr=(60, 372, .3, -60)))


def bench(t, tess, guy, gx=790, tx=300, shake_=None):
    """her table, with company"""
    return [sit("tess", tx, 900, 1.25, **dict(dict(turn=.2, hl=(-70, 372, .3, 60), hr=(50, 372, .3, -60)), **tess)), sit("guy", gx, 850, 1.25, **dict(dict(turn=-.4, look=-.8, hl=(-80, 380, .3, 50), hr=(80, 380, .3, -50)), **guy)),
            tbl(540, 1410, 430), cup(330, 1424, 1.0, steam=0, full=.2)]


def s_guy(u, t):
    """then this guy sat down"""
    t0, t1 = C["guy"], C["smile"]
    k = ease_out(ramp(t, t0 + .3, t0 + .62))
    cam = shake(move((540, 940, 1.05), (560, 930, 1.12), t0, t1, t), t, t0 + .62, 16)
    return cafe(t, cam=cam, blur_bg=4, items=bench(t, dict(eyes_wide=.8 * k, brow_up=.8, look=.8, smile=.1, bounce=-20 * bump(t, t0 + .6, t0 + .66, t0 + .7, t0 + .85)), dict(smile=1, brow=-.2, hr=(120, 200, .2, 40)), gx=lerp(1500, 790, k)))


def s_smile(u, t):
    """smile, gorgeous"""
    t0, t1 = C["smile"], C["waiting"]
    return cafe(t, cam=move((540, 850, 1.3), (530, 830, 1.5), t0, t1, t), blur_bg=7, items=[
        sit("guy", 540, 860, 1.45, turn=-.3, look=-.6, smile=1, brow=-.4, brow_up=.5, tilt=-7, mouth=said(t, "Smile, gorgeous."), hr=(150, 118, .1, 200 + 160), hl=(-90, 380, .3, 40)),
        lambda cv, tt: B.V.shine(cv, 556, 912, 1.0 * bump(tt, end("Smile, gorgeous.") - .05, end("Smile, gorgeous.") + .1, t1 - .1, t1), tt)])


def s_waiting(u, t):
    """I'm waiting for someone"""
    t0, t1 = C["waiting"], C["yeah"]
    return cafe(t, cam=move((540, 860, 1.32), (540, 850, 1.4), t0, t1, t), blur_bg=7, items=[
        sit("tess", 540, 870, 1.45, smile=0, brow=-.5, look=.6, turn=.3, mouth=said(t, "I'm waiting for someone."), hl=(-60, 372, .3, 60), hr=(70, 372, .3, -60)), tbl(540, 1440, 500)])


def s_yeah(u, t):
    """yeah.  Me."""
    t0, t1, m = C["yeah"], C["no"], at("Me. I said")
    k = ease_out(ramp(t, m - .12, m + .1))
    return cafe(t, cam=pshake_cam(move((540, 850, 1.4), (540, 830, 1.6), t0, t1, t), t, m), blur_bg=7, items=[
        sit("guy", 540, 860, 1.45, turn=-.3, look=-.6, smile=1, brow=-.5, brow_up=.6 * k, tilt=-7 + 5 * k, mouth=said(t, "Yeah. Me."), hl=(lerp(-120, -56, k), lerp(380, 196, k), .1, lerp(30, 36, k)), hr=(lerp(120, 56, k), lerp(380, 196, k), .1, lerp(-30, -36, k)))])


def pshake_cam(cam, t, t0, amt=9):
    return shake(cam, t, t0, amt)


def s_no(u, t):
    """I said no.  Twice"""
    t0, t1, m = C["no"], C["closer"], at("Twice. He")
    k = ease_out(ramp(t, at("no. Twice.") - .1, at("no. Twice.") + .06))
    return cafe(t, cam=shake(move((540, 880, 1.2), (540, 870, 1.34), t0, t1, t), t, m, 12), blur_bg=6, items=[
        sit("tess", 540, 870, 1.45, smile=-.3, brow=-1, look=.5, turn=.2, tilt=4 * math.sin(16 * (t - t0)) * k, mouth=max(said(t, "I said no."), said(t, "Twice.")), hl=(-80, 372, .3, 60), hr=(lerp(70, 118, k), lerp(372, 150, k), .7 * k, lerp(-60, 0, k))), tbl(540, 1440, 500)])


def s_closer(u, t):
    """he moved his chair closer"""
    t0, t1 = C["closer"], C["stood"]
    ks = [at("moved his chair"), at("chair closer."), at("closer. So")]
    n = sum(ease_out(ramp(t, q, q + .14)) for q in ks)
    gx = 900 - 85 * n
    cam = move((560, 950, 1.0), (520, 930, 1.14), t0, t1, t)
    for q in ks:
        cam = shake(cam, t, q, 7)
    return cafe(t, cam=cam, blur_bg=4, items=bench(t, dict(brow=-.6, eyes_wide=.5 * clamp(n / 3), smile=-.3, look=.8, turn=.2, tilt=-4 * n), dict(smile=1, brow=-.3, tilt=-3 * n, hr=(90, 380, .3, -50)), gx=gx, tx=300 - 14 * n))


def s_stood(u, t):
    """she stands up, and walks to the next table"""
    t0, t1 = C["stood"], C["grab"]
    w0 = at("walked to the") - .1
    k = ease_io(ramp(t, w0, t1 + .1))
    x = lerp(130, 800, k)
    b = (t - w0) * 3 if t > w0 else 0
    cam = move((330, 940, 1.02), (900, 930, 1.12), w0, t1 + .1, t)
    up = ease_out(ramp(t, t0 + .05, t0 + .35))
    return cafe(t, cam=cam, blur_bg=3, items=[
        F(B.V.chair, 110, 1200, 1.0), sit("guy", -80, 800, 1.0, smile=.2, brow_up=.9, turn=.4, look=.8, lookv=-.3)] + his_table(1130, 800, 1.0, dy=40 * bump(t, w0, w0 + .2, t1 - .5, t1 - .35), look=-.9, eyes_wide=1, brow_up=1) + [
        tbl(-40, 1210, 210, 1920), per("tess", x, lerp(860, 730, up) - 9 * abs(math.sin(math.pi * b)), 1.0, turn=.5, look=.8, brow=-.6, smile=.2, walk=b, hl=(-120 + 40 * math.sin(math.pi * b), 370, .1, 170), hr=(120 - 40 * math.sin(math.pi * b), 370, .1, -170))])


def s_grab(u, t):
    """and grabbed the first guy I saw"""
    t0, t1, y_ = C["grab"], C["late"], C["yank"]
    k = ease_in(ramp(t, y_ - .1, y_ + .12))
    g = ease_out(ramp(t, y_ - .32, y_ - .1))
    cam = shake(move((560, 900, 1.12), (640, 880, 1.3), t0, t1, t), t, y_, 14)
    held = dict(hl=(-76, 72, .1, 8), hr=(76, 72, .1, -8))
    wk = dict(eyes_wide=1, brow_up=1, smile=0, mouth=.12 * k, look=-.8, turn=-.3, ears=.3 * k)
    items = [sit("wes", 720, 880, 1.25, **dict(wk, **(held if k < .4 else dict(hl=(-120, 120, .8, -20), hr=(120, 120, .8, 20))))), tbl(720, 1392, 340), cup(620, 1404, 1.0), cup(840, 1404, 1.0),
             lambda cv, tt: B.menu(cv, lerp(720, 1500, k), lerp(884, 300, k), 1.4, rot=120 * k),
             per("tess", 270, 690, 1.25, brow=-.4, smile=.3, turn=.5, look=.9, hr=(lerp(lerp(120, 262, g), 250, k), lerp(lerp(300, 200, g), 318, k), .5 - .3 * k, lerp(lerp(60, 80, g), 78, k)), hl=(-110, 370, .2, 170))]
    return cafe(t, cam=cam, blur_bg=4, items=items)


def s_late(u, t):
    """Sorry I'm late, babe!"""
    t0, t1 = C["late"], C["spoon"]
    k = ease_out(ramp(t, t0, t0 + .25))
    return cafe(t, cam=move((520, 880, 1.2), (520, 860, 1.36), t0, t1, t), blur_bg=6, items=duo(t, slide=0.0, tess=dict(smile=1, mouth=said(t, "Sorry I'm late, babe!"), look=.3, turn=.1, brow_up=1, tilt=6 * k, blush=.4),
                                                                                                  wes=dict(eyes_wide=1, brow_up=1, smile=-.1, look=-.6, lookv=-.4, tilt=5 * k, ears=.3)))


def s_spoon(u, t):
    """he dropped his spoon"""
    t0, t1 = C["spoon"], C["ears"]
    hit = at("spoon. His")
    f = ramp(t, t0 + .1, hit)
    y = lerp(260, 1356, f * f) if t < hit else 1356 - 170 * abs(math.sin((t - hit) * 9)) * math.exp(-(t - hit) * 5)
    rot = lerp(-30, 460, f) if t < hit else lerp(460, 450, ramp(t, hit, hit + .1))

    def fn(cv, tt):
        cv.drawRect(B.skia.Rect.MakeLTRB(-1200, -1200, 2400, 1180), SS.fill("#2f6f6c"))
        for i in range(30):
            cv.drawLine(-1200 + 120 * i, -1200, -1200 + 120 * i, 1140, SS.stroke("#245a57", 6))
        cv.drawRect(B.skia.Rect.MakeLTRB(-1200, 1140, 2400, 1186), SS.fill("#5a3a24"))
        cv.drawRect(B.skia.Rect.MakeLTRB(-1200, 1180, 2400, 3200), SS.fill("#c8985c"))
        for i in range(12):
            cv.drawLine(-1200, 1230 + 104 * i, 2400, 1230 + 104 * i, SS.stroke("#7a5030", 4, a=.4))
        cv.drawPath(B.ellipse(540, 1400, 60 + 200 * f, 16 + 10 * f), SS.fill("#1a0c04", .3 * f, blur=12))
        B.spoon(cv, 540, y, 1.7, rot)
        if tt > hit:
            for i in range(8):
                a = math.radians(200 + 20 * i)
                r = 160 + 190 * ease_out(ramp(tt, hit, hit + .25))
                cv.drawLine(540 + r * math.cos(a), 1380 + .8 * r * math.sin(a), 540 + (r + 60) * math.cos(a), 1380 + .8 * (r + 60) * math.sin(a), SS.stroke("#fff4d0", 12, a=1 - ramp(tt, hit + .1, hit + .35), cap="round"))
        # one yellow petal that nobody is looking at
        with SS.Xf(cv, 900, 1440, rot=50, s=1.2):
            cv.drawPath(B.spline([(0, -36), (13, -8), (8, 24), (-8, 24), (-13, -8)], tension=.4), SS.fill(B.SUN))
    return flat(t, fn, cam=shake(move((540, 960, 1.0), (550, 1050, 1.12), t0, t1, t), t, hit, 10))


def s_ears(u, t):
    """his ears went red"""
    t0, t1 = C["ears"], C["then"]
    k = ease_io(ramp(t, t0 + .1, at("red. And")))
    return cafe(t, cam=move((540, 850, 1.5), (540, 840, 1.8), t0, t1, t), blur_bg=8, items=[
        sit("wes", 540, 850, 1.45, eyes_wide=1, brow_up=1, look=.05, smile=-.1, ears=k, blush=k, fog=.7 * ramp(t, t1 - .7, t1 - .1)), lambda cv, tt: B.steamy(cv, 540, 850, tt, a=k)])


def s_then(u, t):
    """and then... she begs, without a word"""
    t0, t1 = C["then"], C["hi"]
    return cafe(t, cam=move((540, 860, 1.4), (540, 850, 1.55), t0, t1, t), blur_bg=7, items=[
        per("tess", 540, 860, 1.45, sit=1, smile=1, grin=.7, brow=.8, brow_up=1, look=.7, turn=.2, tilt=5, wink=bump(t, t0 + .35, t0 + .42, t0 + .62, t0 + .7), hl=(-40, 210, .1, 20), hr=(40, 210, .1, -20))])


def s_hi(u, t):
    """hi... honey"""
    t0, t1, h = C["hi"], C["usual"], at("honey. I")
    k = ease_io(ramp(t, h - .25, h + .1))
    return cafe(t, cam=move((640, 890, 1.3), (690, 870, 1.55), t0, t1, t), blur_bg=6, items=duo(t, slide=0.0, tess=dict(brow=.7, brow_up=1, smile=.9, look=.8), wes=dict(
        eyes_wide=1 - k, brow_up=1 - .5 * k, smile=k, look=-.7, ears=1 - .3 * k, mouth=max(said(t, "Hi...", amt=.6), said(t, "honey. I got", amt=.9) if t < end("honey.") else 0), fog=.6 * (1 - ramp(t, t0, t0 + .8)))))


def s_usual(u, t):
    """I got your usual"""
    t0, t1 = C["usual"], C["oat"]
    k = ease_io(ramp(t, t0 + .15, at("usual. Oat") + .1))
    return cafe(t, cam=move((600, 930, 1.12), (570, 960, 1.26), t0, t1, t), blur_bg=6, items=duo(t, slide=k, tess=dict(brow_up=.8, eyes_wide=.6 * k, smile=.4, look=.3, lookv=.8), wes=dict(
        smile=.9, look=-.7, ears=.6, mouth=said(t, "I got your usual."), hl=(lerp(-40, -210, k), 378, .3, -70))))


def s_oat(u, t):
    """an oat latte, two sugars"""
    t0, t1, m = C["oat"], C["thatis"], at("Two sugars.")

    def fn(cv, tt):
        B.B.wood(cv, "#b8804c")
        B.V.cup_top(cv, 540, 900, 250, hk=1, t=tt)
        for i in range(2):
            k = ease_in(ramp(tt, m + .24 * i - .2, m + .24 * i))
            if k > 0:
                with SS.Xf(cv, 0, 0):
                    B.sugar(cv, (420, 660)[i], lerp(700, 1330, k), 1.45, (-8, 10)[i])
    return flat(t, fn, cam=shake(move((540, 940, 1.05), (540, 1000, 1.2), t0, t1, t), t, m, 7))


def s_thatis(u, t):
    """that IS my usual"""
    t0, t1 = C["thatis"], C["how"]
    return cafe(t, cam=move((540, 860, 1.4), (540, 840, 1.7), t0, t1, t), blur_bg=7, items=[
        per("tess", 540, 860, 1.45, sit=1, smile=0, brow=.2, brow_up=1, eyes_wide=.9, look=lerp(-.2, .9, ramp(t, at("usual. Him?"), at("usual. Him?") + .2)), lookv=.3 * (1 - ramp(t, t0, t0 + .5)), tilt=5, hl=(-70, 372, .3, 60), hr=(60, 330, .3, -40)), tbl(540, 1420, 500), cup(560, 1400, 1.1, hrt=1)])


def s_how(u, t):
    """him?  How did you two meet?"""
    t0, t1 = C["how"], C["cafe"]
    return cafe(t, cam=move((540, 800, 1.2), (540, 780, 1.38), t0, t1, t), blur_bg=6, items=[
        per("guy", 540, 800, 1.45, smile=-.3, brow=-.8, brow_up=.3, look=.4 * math.sin((t - t0) * 5), tilt=-5, mouth=max(said(t, "Him? How"), said(t, "How did you two meet?")), hl=(72, 262, .1, 78), hr=(-72, 292, .1, -78))])


def s_cafe(u, t):
    """in a café"""
    t0, t1, m = C["cafe"], C["wow"], at("She walked in,") - .1
    k = ease_io(ramp(t, m, m + .5))
    return cafe(t, cam=move((640, 890, 1.28), (720, 870, 1.72), t0, t1, t), blur_bg=6 + 3 * k, tint=tuple(lerp(1, w, k) for w in WARM), items=duo(t, slide=1.0, tess=dict(look=.8, smile=.5, brow_up=.7, blush=.6 * k), wes=dict(
        smile=.7, look=-.8, lookv=-.3, brow=.4 * k, brow_up=.5, ears=.7, blush=.6, mouth=max(said(t, "In a café."), said(t, "She walked in, and I forgot how to talk.")))) + [hearts(560, 760, m)])


def s_wow(u, t):
    """wow.  He was good"""
    t0, t1 = C["wow"], C["pushy"]
    return cafe(t, cam=move((540, 860, 1.4), (540, 850, 1.6), t0, t1, t), blur_bg=8, tint=WARM, items=[
        per("tess", 540, 860, 1.45, sit=1, smile=.8, brow=.5, brow_up=.9, look=.8, turn=.4, blush=1, tilt=6, mouth=.5 * bump(t, t0 + .1, t0 + .2, t0 + .4, t0 + .5), hl=(-46, 88, .1, 24), hr=(60, 330, .3, -40))])


def s_pushy(u, t):
    """and the pushy guy?  Gone"""
    t0, t1, p = C["pushy"], C["saved"], C["poof"]
    k = ease_in(ramp(t, p - .16, p + .1))
    cam = shake(move((540, 900, 1.05), (540, 900, 1.15), t0, t1, t), t, p, 14)

    def puffs(cv, tt):
        for i in range(9):
            q = ramp(tt, p + .02 * i, p + .5 + .04 * i)
            if 0 < q < 1:
                cv.drawCircle(540 - 620 * (i / 9) * ease_out(q) + 40 * math.sin(i), 1500 - 90 * q - 40 * (i % 3), 40 + 80 * q, SS.fill("#fff6e4", .85 * (1 - q), blur=6))
        with SS.Xf(cv, 560, lerp(600, 1640, ease_in(ramp(tt, p + .1, p + .6))), rot=300 * ramp(tt, p + .1, p + .6), s=1.7):       # he left something
            for sd in (-1, 1):
                cv.drawPath(B.spline([(sd * 6, -9), (sd * 46, -12), (sd * 44, 11), (sd * 26, 17), (sd * 9, 10)], tension=.35), SS.fill("#1c1a24", ramp(tt, p, p + .05)))
            cv.drawLine(-8, -6, 8, -6, SS.stroke("#1c1a24", 5, a=ramp(tt, p, p + .05)))
    return cafe(t, cam=cam, blur_bg=2.5, far=[pals], items=([per("guy", lerp(540, -700, k), 760, 1.05, smile=-.6, brow=-.7, look=-.4, lookv=-.9 * ramp(t, t0, t0 + .5), tilt=-6 - 18 * k, face=-1, hl=(-104, 330, .1, 60), hr=(104, 330, .1, -60))] if k < 1 else []) + [puffs])


def s_saved(u, t):
    """you saved me!"""
    t0, t1 = C["saved"], C["nothing"]
    w = at("What do I")
    lau = 1 - ramp(t, w - .3, w)
    return cafe(t, cam=move((540, 920, 1.12), (500, 900, 1.26), t0, t1, t), blur_bg=6, items=duo(t, stand=False, slide=1.0, tess=dict(
        smile=1, eyes_closed=.95 * lau if lau > .5 else 0, mouth=max(said(t, "You saved me!"), said(t, "What do I owe you?")), tilt=5, blush=.4, bounce=-7 * abs(math.sin(t * 13)) * lau, look=.7, turn=.4, hl=(-20, 240, .3, 30) if lau > .5 else (-70, 372, .3, 60)),
        wes=dict(smile=1, grin=.6 * lau, look=-.8, ears=.3, bounce=-6 * abs(math.sin(t * 12 + 1)) * lau)))


def s_nothing(u, t):
    """nothing, Tess"""
    t0, t1, m = C["nothing"], C["never"], end("Nothing, Tess.") + .12
    k = ease_out(ramp(t, m, m + .15))
    return cafe(t, cam=move((540, 860, 1.36), (540, 850, 1.62), t0, t1, t), blur_bg=7, items=[
        sit("wes", 540, 860, 1.45, smile=lerp(.9, -.1, k), brow_up=lerp(.3, 1, k), eyes_wide=k, look=lerp(-.6, 0, k), turn=-.2 * (1 - k), ears=.3 + .7 * k, mouth=said(t, "Nothing, Tess."), hl=(-70, 372, .3, 60), hr=(60, 372, .3, -60)), tbl(540, 1430, 500), cup(600, 1420, 1.1)])


def s_never(u, t):
    """I never told him my name"""
    t0, t1 = C["never"], C["saw"]
    k = ease_io(ramp(t, t0, t1 - .6))
    return cafe(t, cam=move((540, 860, 1.35), (540, 835, 2.1), t0, t1, t), blur_bg=6 + 5 * k, tint=tuple(lerp(1, w, k) for w in (1.05, .95, .92)), items=[
        per("tess", 540, 860, 1.45, sit=1, smile=lerp(.6, 0, k), brow_up=1, brow=.3, eyes_wide=k, look=lerp(.6, 0, k), tilt=lerp(4, 0, k), hl=(-70, 372, .3, 60), hr=(60, 372, .3, -60)), tbl(540, 1430, 500)])


def s_saw(u, t):
    """then I saw it.  Under his chair.  A sunflower"""
    t0, t1, p = C["saw"], C["wes"], C["petal"]
    g = ease_out(ramp(t, p, p + .4))
    cam = cam_path([(t0, (540, 330, 1.5)), (t0 + .7, (540, 420, 1.45)), (p - .1, (500, 1120, 1.35)), (t1, (500, 1210, 1.62))], t)
    return flat(t, lambda cv, tt: B.under_chair(cv, tt, g), cam=cam, hud=[lambda cv, tt: cv.drawPaint(SS.fill("#fff4d0", .4 * flash(tt, p, .3)))])


def s_wes(u, t):
    """Wes?"""
    t0, t1 = C["wes"], C["forty"]
    return cafe(t, cam=move((540, 880, 1.25), (540, 870, 1.42), t0, t1, t), blur_bg=7, tint=WARM, items=[
        per("tess", 500, 860, 1.45, sit=1, smile=.5, brow=.7, brow_up=1, eyes_wide=.5, look=.6, turn=.3, blush=.6, tilt=5, mouth=said(t, "Wes? I've") if t < end("Wes?") else 0, hl=(-60, 372, .3, 60), hr=(120, 360, .1, 6), over2=lambda cv: B.sunflower(cv, 736, 880, 1.15, 10)), tbl(540, 1500, 520)])


def s_forty(u, t):
    """forty minutes: the same afternoon, from his side"""
    t0, t1, m = C["forty"], C["practiced"], at("trying to say") - .08
    line = "I've been trying to say hi for forty minutes."
    if t < m:
        return cafe(t, cam=move((540, 860, 1.4), (540, 850, 1.46), t0, m, t), blur_bg=7, items=[
            sit("wes", 540, 860, 1.45, smile=.3, brow=.9, brow_up=1, look=-.4, lookv=.4, ears=1, blush=.8, mouth=said(t, line), tilt=-4, hl=(-70, 372, .3, 60), hr=(60, 372, .3, -60)), tbl(540, 1430, 500)])
    n = (t - m) / (t1 - m)
    up = 150 * (bump(n, .06, .2, .24, .34) + bump(n, .42, .56, .6, .7) + .6 * bump(n, .78, .88, .92, .99))
    hid = up < 12
    cam = move((560, 930, 1.06), (600, 910, 1.18), m, t1, t)
    x, y, s = 700, 880, 1.2
    items = [F(B.V.chair, 210, 1060, .66), sit("tess", 210, 800, .62, look=-.5, turn=-.4, smile=-.3, brow=.5, tilt=-8, hl=(-46, 82, .1, 18), hr=(60, 372, .3, -60)), tbl(210, 1052, 170, 1490)]
    items += his_table(x, y, s) if hid else [F(B.V.chair, x, y + 400 * s, s * 1.05), lambda cv, tt: B.lap(cv, "wes", x, y - .6 * up, s), per("wes", x, y - up, s, sit=1, look=-.9, turn=-.4, brow_up=1, brow=.5, mouth=.4 * clamp(up / 150), smile=.2, ears=1, hl=(-150, 120, .7, -10), hr=(76, 330, .1, -20),
                                                                                                                    over2=lambda cv: None), tbl(x, y + 400 * s, 300), cup(x - 108, y + 494, .96), cup(x + 108, y + 494, .96)]
    return cafe(t, cam=cam, blur_bg=3.5, clock=divmod(110 + int(40 * n), 60), old=.3, items=items)


def s_practiced(u, t):
    """he'd even practised.  On a napkin"""
    t0, t1 = C["practiced"], C["sat"]

    def fn(cv, tt):
        B.B.wood(cv, "#b8804c")
        B.napkin(cv, 540, 930, 1.28, k=lerp(.35, 1.02, ramp(tt, t0, at("napkin. So") + .35)), rot=-3)
        B.V.cup_top(cv, 1010, 1560, 120, hk=1)
        with SS.Xf(cv, 180, 1600, rot=64, s=1.2):
            cv.drawPath(SS.rrect(-150, -11, 270, 22, 6), SS.fill("#2c5a9a"))
            cv.drawPath(B.poly([(120, -11), (160, 0), (120, 11)]), SS.fill("#d8dce4"))
    return flat(t, fn, cam=cam_path([(t0, (540, 860, 1.05)), (at("On a napkin."), (540, 900, 1.12)), (t1, (536, 1010, 1.2))], t))


def s_sat(u, t):
    """so I sat back down.  Hi.  I'm Tess"""
    t0, t1, m = C["sat"], C["imwow"], at("Hi. I'm Tess.")
    k = ease_out(ramp(t, m - .1, m + .2))
    y = ease_out(ramp(t, t0, t0 + .5))
    return cafe(t, cam=move((540, 930, 1.06), (520, 900, 1.24), t0, t1, t), blur_bg=6, tint=WARM, items=duo(t, stand=False, slide=1.0, flower=1, x0=300, x1=800, tess=dict(
        smile=1, look=.8, turn=.4, blush=.6, brow_up=.5, tilt=5 * k, bounce=-190 * (1 - y), mouth=max(said(t, "Hi. I'm Tess.") if t < end("I'm Tess.") else 0, 0), hr=(lerp(60, 200, k), lerp(372, 250, k), .3, lerp(-60, 70, k))),
        wes=dict(smile=.5, brow=.6, brow_up=.9, look=-.8, ears=.8, blush=.6)))


def s_imwow(u, t):
    """hi.  I'm... wow"""
    t0, t1, m = C["imwow"], C["years"], at("wow. That")
    k = ease_io(ramp(t, m - .5, m))
    return cafe(t, cam=move((540, 860, 1.36), (540, 850, 1.66), t0, t1, t), blur_bg=8, tint=WARM, items=[
        sit("wes", 540, 860, 1.45, smile=lerp(.5, 1, k), brow=.7, brow_up=1, look=-.4, turn=-.2, ears=1, blush=1, tilt=6 * k, fog=.75 * bump(t, m - .3, m, m + .7, m + 1.0), mouth=max(said(t, "Hi. I'm... wow."), 0), hl=(-70, 372, .3, 60), hr=(20, 250, .2, -30)), tbl(540, 1430, 500), hearts(540, 720, m - .1, 6)])


def s_years(u, t):
    """three years ago: they kept the napkin"""
    t0, t1 = C["years"], C["today"]
    return garden(t, arch=0, blur_bg=5, cam=move((540, 900, 1.0), (540, 930, 1.12), t0, t1, t), items=[
        lambda cv, tt: [cv.drawLine(540 + sd * 120, 300, 540 + sd * 330, 1800, SS.stroke("#a8703f", 30, cap="round")) for sd in (-1, 1)], lambda cv, tt: B.framed(cv, 540, 960, .94),
        lambda cv, tt: [B.bloom(cv, x, y, s, r) for x, y, s, r in ((150, 1410, 1.1, 0), (290, 1480, .85, 20), (930, 1400, 1.05, 10), (800, 1480, .8, 40))]], hud=[lambda cv, tt: cv.drawPaint(SS.fill("#fffaf0", .9 * flash(tt, t0, .4)))])


def guests(cv, t):
    """everyone.  Two of them brought their own coffee"""
    for who, x, y, s, k in (("elena", 1010, 800, .62, dict(turn=-.6, look=-.8, smile=.8)), ("nico", 880, 850, .66, dict(turn=-.6, look=-.8, smile=.9, outfit="green")), ("frank", 70, 800, .62, dict(turn=.6, look=.8, smile=.9)), ("dot", 210, 850, .64, dict(turn=.6, look=.8, smile=.9))):
        B.person(cv, x, y, s, dict(k, who=who, t=t, legs=1, hl=(-50, 270, .3, 40), hr=(50, 270, .3, -40)))


def s_today(u, t):
    """and today, everyone was waiting"""
    t0, t1 = C["today"], C["forme"]
    w = at("waiting. For") - .1
    k = ease_io(ramp(t, w - .3, w))
    return garden(t, blur_bg=1.2, cam=move((540, 860, 1.05), (540, 830, 1.3), t0, t1, t), items=[
        guests, per("wes", 540, 650, .8, wear="groom", smile=.6, brow_up=.8, brow=.4 * k, look=.7 * math.sin((t - t0) * 4) * (1 - k), lookv=.8 * k, ears=.4, hl=(lerp(-120, -20, k), lerp(400, 250, k), .1, lerp(170, 50, k)), hr=(66, 268, .1, -10), held=[dict(hand="r", off=104, fn=lambda cv, x, y, s: B.togo(cv, x, y, s * .8))])],
        fg=[lambda cv, tt: [B.V.back(cv, x, 1350, 1.05, i, 0) for x, i in ((40, 1), (1040, 3))]], fg_blur=5)


def s_forme(u, t):
    """for me"""
    t0, t1 = C["forme"], C["late2"]
    return garden(t, arch=0, blur_bg=7, cam=move((540, 1080, 1.05), (560, 1100, 1.16), t0, t1, t), items=[lambda cv, tt: B.running(cv, tt), lambda cv, tt: B.petals(cv, tt, 14)])


def s_late2(u, t):
    """Sorry I'm late, babe!  For real this time"""
    t0, t1 = C["late2"], C["usual2"]
    k = ease_out(ramp(t, t0, t0 + .3))
    return garden(t, arch=0, blur_bg=6, tint=(.95, 1, 1.03), cam=shake(move((540, 900, 1.12), (540, 880, 1.26), t0, t1, t), t, t0 + .25, 8), items=[
        per("tess", 540, 850, 1.4, wear="gown", smile=1, blush=1, brow_up=.9, brow=.4, tilt=6 * k, bounce=60 * (1 - k) - 7 * abs(math.sin(t * 8)), mouth=said(t, "Sorry I'm late, babe!", 1), hl=(-60, 372, .1, 20), hr=(130, 190, .7, 20 + 8 * math.sin(t * 12)),
            over2=lambda cv: [B.sunflower(cv, 540 + dx, yy, .62, r, wrap=False) for dx, yy, r in ((-190, 1190, -16), (-20, 1190, 14), (-105, 1130, 0))]), lambda cv, tt: B.petals(cv, tt, 18)])


def s_usual2(u, t):
    """I got your usual"""
    t0, t1 = C["usual2"], C["endcard"]
    k = ease_out(ramp(t, t0 + .05, t0 + .4))
    return garden(t, blur_bg=5, tint=(.95, 1, 1.03), cam=move((540, 880, 1.15), (550, 870, 1.32), t0, t1, t), items=[
        per("wes", 520, 850, 1.4, wear="groom", smile=1, blush=.8, brow=.5, brow_up=.6, look=.1, ears=.6, tilt=-5, tear=.55, mouth=said(t, "I got your usual.", 1), hl=(-120, 400, .2, 170), hr=(lerp(70, 100, k), lerp(360, 292, k), .1, 6), held=[dict(hand="r", off=132, fn=lambda cv, x, y, s: B.togo(cv, x, y, s * 1.15))]),
        lambda cv, tt: B.petals(cv, tt, 14, seed=3)])


def s_end(u, t):
    """the end card: not so fake"""
    t0 = C["endcard"]
    cam = move((540, 900, 1.16), (540, 930, 1.0), t0, t0 + 1.3, t)
    b = math.sin((t - t0) * 2.6)
    return garden(t, blur_bg=1.5, cam=cam, items=[
        hearts(540, 560, t0 + .5, 6),
        per("wes", 690, 770, .92, wear="groom", smile=1, turn=-.4, look=-.8, ears=.7, blush=.6, tilt=-6 + 2 * b, hl=(-104, 300, .1, -30), hr=(40, 306, .1, -12), held=[dict(hand="r", off=112, fn=lambda cv, x, y, s: B.togo(cv, x, y, s * .9, name="Wes"))]),
        per("tess", 390, 790, .92, wear="gown", smile=1, turn=.4, look=.8, blush=.8, eyes_closed=.95, tilt=8 + 2 * b, hr=(114, 290, .1, 40), hl=(-40, 306, .1, 12), held=[dict(hand="l", off=112, fn=lambda cv, x, y, s: B.togo(cv, x, y, s * .9))]),
        lambda cv, tt: B.petals(cv, tt, 30)])


# ================================================================= the edit
def stamp(t0, t1, text, col=YELLOW, cy=330, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


NAMES = list(K_)[:] + ["late2", "usual2", "endcard"]


def build():
    S_ = T.ToonShot
    c = C
    fns = dict(globals(), s_endcard=s_end)
    shots = [S_(0.0, c["saturday"], h_hook, h_hook.__doc__)]
    for k0, nxt in zip(NAMES, NAMES[1:] + ["duration"]):
        assert c[nxt] > c[k0], (k0, nxt)
        shots.append(S_(c[k0], c[nxt], fns["s_" + k0], fns["s_" + k0].__doc__))
    hook = dict(t1=c["saturday"] + 0.02, lines=[
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=88, spans=[("I asked a ", WHITE), ("STRANGER", YELLOW)], cx=W2, cy=190, stroke=11)),
        dict(t=-0.3, item=dict(font=B.F_XBOLD, size=88, spans=[("to be my ", WHITE), ("BOYFRIEND", PINK)], cx=W2, cy=300, stroke=11)),
        dict(t=at("a little too") - 0.05, item=dict(font=B.F_XBOLD, size=88, spans=[("He was ", WHITE), ("TOO GOOD", YELLOW)], cx=W2, cy=415, stroke=11, emoji=("👀", 84))),
    ])
    overlays = [
        stamp(at("blind date. All") - .03, c["phone"], "BLIND DATE", col=PINK, size=132, emoji=("🙈", 112)),
        stamp(c["two"] + .12, c["nosun"], "2:00", col=WHITE, size=200),
        stamp(at("sunflower. Two", 1) - .03, c["thirty"], "NO SUNFLOWER", col=YELLOW, size=104, emoji=("🌻", 96)),
        stamp(c["thirty"] + .45, c["nosun2"], "2:30", col=RED, size=200),
        stamp(at("sunflower. Then") - .03, c["guy"], "STILL NOTHING", col=WHITE, size=104, emoji=("😔", 96)),
        stamp(at("sat down. Smile,") - .03, c["smile"], "THIS GUY", col=WHITE, size=140, emoji=("🙄", 116)),
        stamp(at("someone. Yeah.") - .03, c["yeah"], "TAKEN", col=YELLOW, size=150, emoji=("🙂", 116)),
        stamp(at("Me. I said") - .03, c["no"], "UGH", col=GREEN, size=180, emoji=("🤢", 136)),
        stamp(at("no. Twice.") - .03, at("Twice. He") - .05, "NO.", col=RED, size=190),
        stamp(at("Twice. He") - .03, c["closer"], "NO. x2", col=RED, size=210),
        stamp(at("closer. So") - .03, c["stood"], "CLOSER?!", col=WHITE, size=140, emoji=("😬", 112)),
        stamp(at("late, babe! He") - .03, c["spoon"], "SORRY I'M LATE, BABE!", col=PINK, size=80, emoji=("😘", 80)),
        stamp(at("red. And") - .03, c["then"], "SO RED", col=RED, size=160, emoji=("🥵", 124)),
        stamp(c["then"] + .35, c["hi"], "PLEASE...", col=WHITE, size=130, emoji=("🙏", 110)),
        stamp(at("honey. I got") - .03, c["usual"], "HONEY?!", col=PINK, size=160, emoji=("🍯", 124)),
        stamp(at("latte. Two") - .03, at("Two sugars.") - .05, "OAT LATTE", col=WHITE, size=140, emoji=("☕", 116)),
        stamp(at("sugars. That") - .03, c["thatis"], "2 SUGARS", col=WHITE, size=150),
        stamp(at("usual. Him?") - .03, c["how"], "HOW DID HE KNOW?", col=YELLOW, size=84, emoji=("🤨", 80)),
        stamp(at("He was good. And the") - .03, c["pushy"], "HE'S GOOD", col=PINK, size=140, emoji=("😳", 116)),
        stamp(c["poof"] + .08, c["saved"], "GONE", col=WHITE, size=180, emoji=("👋", 136)),
        stamp(at("Tess. I never") - .03, c["never"], "\"TESS\"", col=WHITE, size=150),
        stamp(at("name. Then I") - .03, c["saw"], "WAIT...", col=YELLOW, size=180, emoji=("😳", 136)),
        stamp(c["petal"] + .5, c["wes"], "SUNFLOWER!", col=YELLOW, size=128, emoji=("🌻", 112)),
        stamp(at("forty minutes.") - .03, c["practiced"], "40 MINUTES", col=YELLOW, size=130, emoji=("😭", 112)),
        stamp(at("wow. That") - .03, c["years"], "WOW", col=PINK, size=200, emoji=("😍", 146)),
        stamp(at("three years ago.") - .03, c["today"], "3 YEARS LATER", col=YELLOW, size=104, emoji=("🖼️", 96)),
        stamp(at("me. Sorry") - .03, c["late2"], "RUN!", col=WHITE, size=190, emoji=("👟", 140)),
        stamp(at("late, babe! I got") - .03, c["usual2"], "SORRY I'M LATE, BABE!", col=PINK, size=80, emoji=("👰", 80)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.35, item=dict(font=B.F_XBOLD, size=98, text="The Fake Boyfriend", cx=W2, cy=215, stroke=10, fill=YELLOW)),
        dict(t=t0 + 0.7, item=dict(font=B.F_XBOLD, size=56, text="He was the real one.", cx=W2, cy=330, stroke=6, fill=WHITE, emoji=("🌻", 56))),
        dict(t=t0 + 1.2, item=dict(font=B.F_XBOLD, size=58, text="Would YOU have said hi?", cx=W2, cy=1790, stroke=7, fill=WHITE, emoji=("👇", 58))),
    ])
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=[(0.0, c["saturday"])])


EDIT = build()
