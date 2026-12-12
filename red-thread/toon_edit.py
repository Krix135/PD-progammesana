"""The Red Thread: a one-off 2D animated short in the style of The Umbrella
Girl, The Paper Planes, The First Date, The Lost Ring, The Snow Heart, The Last
Bus, The Night Shift Notes and The Rival.

Every frame is drawn in code (tools/toon_thread.py, on top of the renderer and
the faces and hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Hana)
  HOOK      a little finger with a glowing red thread tied to it in a bow.
            "One morning... I could see the red string of fate."  She sits up
            in bed; the thread runs out of her window and across the city.
  LEGEND    an old scroll: the old man under the moon ties two people together
            with an invisible red thread.  It can stretch, it can tangle (the
            scissors close on it), but it never breaks.
  JOURNEY   nobody else can see it; people walk right through it.  She follows
            it: down her street, over the river, through the rain, through the
            crowds, across the whole city.  The distance counts up.
  STRANGE   the thread keeps moving, as if someone on the other end is walking
            too.  Split screen: her, and a yellow umbrella on the other side of
            the city, walking toward each other.
  THE STOP  hours later: her own bus stop.  Every morning the same shy boy
            said good morning, and every morning she put her earphones in.
  REVEAL    he's there: soaked, out of breath, his umbrella blown inside out,
            the other end on his little finger.  He'd followed it all day from
            the other side of the city.  The map: 6.3 km each.  Halfway.
  ENDING    "I've said good morning to you every day for a year."  She takes
            her earphones out: "Good morning."  The thread fades that night.
            Now they wait for the bus together and share her earphones.

Hidden clues, for rewatchers
  * the bus stop is number 365: he said good morning for 365 days
  * in the flashback he looks at his little finger before he says good
    morning (DAY 1, and on DAY 365 his finger glints red for a moment)
  * the yellow umbrella on the other side of the split screen is his
  * the ad on the bus shelter, the board the thread runs behind: FIND YOUR
    PERSON
  * the last shot: the white cord of the shared earphones glints red
"""
import json
import math
import os
import re
import sys

import numpy as np

import engine as E
import toon as T
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, lerp, smooth

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import toon_thread as TT  # noqa: E402

R_ = TT.R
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
    hook2=at("I could see") - CUT,
    legend=at("They say") - CUT,
    stretch=at("It can stretch") - CUT,
    mine=at("Mine was") - CUT,
    nobody=at("Nobody else") - CUT,
    people=at("People walked") - CUT,
    so=at("So I followed") - CUT,
    down=at("Down my street") - CUT,
    over=at("Over the river") - CUT,
    rain=at("Through the rain") - CUT,
    crowds=at("Through the crowds") - CUT,
    across=at("Across the whole") - CUT,
    strange=at("But something") - CUT,
    moving=at("The thread kept") - CUT,
    someone=at("like someone") - CUT,
    later=at("Hours later") - CUT,
    stop=at("My bus stop") - CUT,
    every=at("Every morning, the") - CUT,
    shy=at("shy boy") - 0.25,
    earph=at("And every morning") - CUT,
    there=at("He was there") - CUT,
    soaked=at("Soaked") - CUT,
    his=at("And on his") - CUT,
    allday=at("He'd followed") - CUT,
    side=at("From the other side") - CUT,
    met=at("We met") - CUT,
    says=at("I've said") - CUT,
    gm=at("Good morning", 2) - 0.18,
    fade=at("The thread faded") - CUT,
    need=at("We don't need") - CUT,
    now=at("Now we wait") - CUT,
    share=at("and we share") - CUT,
)
C["last"] = end("earphones", 1) + 0.25
C["endcard"] = C["last"] + 0.35
DURATION = round(C["endcard"] + 3.7, 2)
C["duration"] = DURATION
C["tug"] = 0.62                                   # the hook: the thread tugs at her finger
C["glow"] = at("glowing") + 0.05                  # the thread flares
C["snip"] = at("never") + 0.78                    # the scissors close: it holds
C["walkthru"] = at("through it") - 0.05           # a man walks right through it
C["slide"] = at("other end") - 0.2                # the other half slides in
C["reveal"] = at("He was there") + 0.02           # him
C["other_end"] = at("the other end", 1) + 0.1     # the two ends, together
C["halfway"] = at("halfway")                      # HALFWAY
C["gm_out"] = at("Good morning", 2) - 0.12        # the earphone comes out
C["faded"] = at("faded")
C["glint"] = at("earphones", 1) + 0.15           # the white cord glints red
CUES = C                                          # the name the music and mix scripts look for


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


def cam_lerp(a, b, k, rot=0.0):
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z, rot=rot)


def shake(cam, t, amt):
    return WD.Camera(cam.cx + amt * math.sin(t * 37.0), cam.cy + amt * math.sin(t * 29.0 + 1.0), cam.zoom, rot=cam.rot)


def hit(t, t0, amt=14.0, d=0.35):
    if t < t0:
        return 0.0
    return amt * math.exp(-(t - t0) / d * 3.0)


def flash(t, t0, d=0.18, a=0.8):
    if t < t0 or t > t0 + d:
        return 0.0
    return a * (1 - (t - t0) / d) ** 2


def talk(t, amt=0.5, a0=None, a1=None):
    for w, a, b in WORDS:
        if a0 is not None and (a < a0 or a > a1):
            continue
        if a <= t < b:
            return 0.12 + amt * abs(math.sin((t - a) * 13.0))
        if a > t:
            break
    return 0.0


def dur(a, b):
    return C[b] - C[a]


def hana(**kw):
    d = dict(who="hana", name="hana")
    d.update(kw)
    return d


def ren(**kw):
    d = dict(who="ren", name="ren")
    d.update(kw)
    return d


def extra(seed, **kw):
    d = dict(who="extra", seed=seed)
    d.update(kw)
    return d


PJ = dict(coat="#a8bfe0", coat_sh="#869fc8", coat_hi="#c6d6ee", jumper="#a8bfe0", jumper_sh="#869fc8",
          jumper_hi="#c6d6ee", knit="#f6f2ea", knit_sh="#ddd6ca")              # her pyjamas


def walking(x0, v, u, s):
    """x and step phase of someone walking at v px/s"""
    x = x0 + v * u
    return x, (abs(v) * u / (440 * s)) % 1.0


def to_edge(a, t, side=1, dy=-40, sag=50, wig=4, w=5, seed=0, **kw):
    """the thread from a off the edge of the frame"""
    e = (TT.W + 140 if side > 0 else -140, a[1] + dy)
    d = dict(pts=TT.thread_pts(a, e, sag=sag, t=t, wig=wig, seed=seed), w=w)
    d.update(kw)
    return d


def pinky_of(an, name):
    p = an.get(name) or {}
    return p.get("pinky")


# ----------------------------------------------------------------- the distance chip
KM = [("down", 0.0), ("over", 0.5), ("rain", 1.6), ("crowds", 2.5), ("across", 3.3), ("strange", 5.0),
      ("moving", 5.1), ("someone", 5.2), ("later", 5.5), ("stop", 6.1), ("every", 6.3)]


def km_at(t):
    pts = [(C[k], v) for k, v in KM]
    if t <= pts[0][0]:
        return 0.0
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return lerp(v0, v1, smooth((t - t0) / (t1 - t0)))
    return pts[-1][1]


def km_hud(alpha=1.0, y=250):
    def fn(cv, t):
        a = alpha(t) if callable(alpha) else alpha
        TT.km_chip(cv, W2, y, km_at(t), a=a * clamp((t - C["down"]) / 0.25), t=t)
    return [fn]


def day_hud(day_fn, y=250, a=1.0):
    def fn(cv, t):
        d = int(day_fn(t))
        txt = f"DAY {d}"
        with TT.Xf(cv, W2, y):
            w = 70 + 34 * len(txt)
            cv.drawPath(TT.rrect(-w / 2, -50, w, 100, 50), TT.fill("#0c0a12", 0.6 * a))
            cv.drawPath(TT.rrect(-w / 2, -50, w, 100, 50), TT.stroke("#ffd890", 3, a=0.8 * a))
            R_.text(cv, txt, 0, 20, TT.F_XBOLD, 58, "#ffe8b0", a=a)
    return [fn]


# ================================================================= HOOK
def h_hand(u, t):
    """frame one: her little finger, the thread glowing; it tugs"""
    tug = hit(t, C["tug"], 1.0, 0.4)
    k = ease_out(ramp(u, 0.0, 1.2))

    def thr(an, tt):
        a = an.get("hana")
        e = (1180 + 40 * tug, 160 - 60 * tug)
        return [dict(pts=TT.thread_pts(a, e, sag=lerp(140, 40, tug), t=tt, wig=4 + 26 * tug), w=7,
                     pulse=0.6 + 0.6 * tug, glow=1.2)]
    return base(TT.render_hands, bg="dawn", exposure=0.8, bloom=0.7,
                hands=[dict(who="hana", x=470 + 30 * tug, y=lerp(1560, 1500, k) - 20 * tug, s=lerp(2.5, 2.3, k),
                            rot=lerp(4, 9, k) + 6 * tug, curls=(1, 1, 1, 0))],
                thread=thr)


def h_room(u, t):
    d = dur("hook2", "legend")
    k = ease_out(ramp(u, 0.0, 0.5))

    def thr(an, cam, tt):
        a = pinky_of(an, "hana")
        if not a:
            return []
        wpt = cam.to_screen(1.0, 900, 640)
        far = cam.to_screen(0.6, 1150, 760)
        return [dict(pts=TT.thread_pts(a, wpt, sag=-40, t=tt, wig=4), w=5, glow=1.1),
                dict(pts=TT.thread_pts(wpt, far, sag=20, t=tt, wig=2), w=3, sparks=0.4)]
    return base(TT.render_room, light=lerp(0.6, 1.0, u / d), clock="6:12",
                hana=hana(x=360, y=860, s=1.05, arms="pinky", k=k, look=0.55, lookv=-0.35, brow_up=0.9, mouth=0.3,
                          pal_over=PJ, hand_rot=-6),
                thread=thr, cam=cam_lerp((540, 960, 1.0), (520, 900, 1.12), ease_io(u / d)), bloom=0.55)


# ================================================================= LEGEND
def s_legend(u, t):
    d = dur("legend", "stretch")
    dk = ease_io(ramp(t, at("invisible") - 0.1, end("find") - 0.1))
    cam = cam_lerp((690, 640, 1.7), (540, 960, 1.0), ease_io(ramp(u, 0.0, 2.6)))
    return base(TT.render_scroll, draw=dk, apart=0.0, glow=0.7, cam=cam, bloom=0.5)


def s_stretch(u, t):
    d = dur("stretch", "mine")
    ap = ramp(t, at("stretch") - 0.05, at("stretch") + 0.7)
    tg = ramp(t, at("tangle") - 0.1, at("tangle") + 0.5)
    sn = ramp(t, at("never") - 0.15, at("never") + 1.15)
    holds = bump(t, C["snip"], C["snip"] + 0.1, C["snip"] + 0.4, C["snip"] + 1.0)
    cam = cam_lerp((540, 960, 1.0), (560, 1040, 1.22), ease_io(ramp(u, 0.0, d)))
    cam = shake(cam, t, hit(t, C["snip"], 10))
    return base(TT.render_scroll, draw=1.0, apart=ap, tangle=tg, snip=sn, glow=0.7 + 0.8 * holds, pulse=holds,
                cam=cam, bloom=0.5, flash=flash(t, C["snip"], 0.15, 0.25))


# ================================================================= MINE
def s_mine(u, t):
    rise = ease_out(ramp(u, 0.0, 0.8))
    gl = ramp(t, C["glow"] - 0.05, C["glow"] + 0.25)
    pul = hit(t, C["glow"], 1.0, 0.8)
    room = TT.render_room(None, dict(light=1.0, phone=False, hana=None, cam=WD.Camera(560, 900, 1.3)), t)
    import cv2
    bg = cv2.GaussianBlur(room, (0, 0), 24) * 0.8

    def thr(an, tt):
        a = an.get("hana")
        return [dict(pts=TT.thread_pts(a, (1220, 180), sag=120, t=tt, wig=5), w=lerp(6, 8, gl),
                     glow=lerp(0.6, 1.5, gl), pulse=pul, sparks=lerp(0.5, 1.6, gl))]
    return base(TT.render_hands, bg=bg, bloom=lerp(0.45, 0.85, gl),
                hands=[dict(who="hana", x=470, y=lerp(2300, 1480, rise), s=lerp(2.2, 2.4, ramp(u, 0, 3.8)), rot=7,
                            curls=(1, 1, 1, 0), pal_over=PJ)],
                thread=thr, flash=flash(t, C["glow"], 0.25, 0.3))


# ================================================================= THE JOURNEY
def street(tod, cx, cy, z, people, thread=None, rot=0.0, **kw):
    return base(TT.render_street, tod=tod, cam=WD.Camera(cx, cy, z, rot=rot), people=people, thread=thread, **kw)


def s_nobody(u, t):
    d = dur("nobody", "people")
    x1, ph1 = walking(980, -170, u, 0.56)
    x2, ph2 = walking(560, 150, u, 0.52)
    x3, ph3 = walking(1150, -230, u, 0.62)

    def thr(an, cam, tt):
        a = pinky_of(an, "hana")
        return [to_edge(a, tt, dy=-30, sag=70)] if a else []
    return street("morning", 560, 1130, 1.18,
                  [hana(x=360, y=1660, s=0.62, pose="stand", arms="pinky", k=1.0, look=0.5, lookv=-0.3,
                        earphones=(-1, 1), brow_up=0.4),
                   extra(1, x=x1, y=1520, s=0.55, ph=ph1, turn=-0.4, arms="side"),
                   extra(4, x=x2, y=1560, s=0.56, ph=ph2, turn=0.4, arms="side"),
                   extra(6, x=x3, y=1760, s=0.66, ph=ph3, turn=-0.4, arms="side", view="back")],
                  thread=thr, trees=(80, 1300), lamps=(900,), bloom=0.45)


def s_people(u, t):
    """a man walks right through it"""
    d = dur("people", "so")
    x1, ph1 = walking(1010, -380, u, 0.7)
    x2, ph2 = walking(300, 200, u, 0.62)
    hits = []

    def thr(an, cam, tt):
        a = pinky_of(an, "hana")
        if not a:
            return []
        g = to_edge(a, tt, dy=-10, sag=30)
        # where the man crosses it: a ripple and a few sparks
        mx = cam.to_screen(1.0, x1, 0)[0]
        pts = []
        for (px, py) in g["pts"]:
            k = math.exp(-((px - mx) / 70) ** 2)
            pts.append((px, py + 18 * k * math.sin(tt * 30)))
        g["pts"] = pts
        g["pulse"] = 0.4 * math.exp(-((mx - 640) / 220) ** 2)
        return [g]
    return street("morning", 560, 1050, 1.45,
                  [hana(x=330, y=1690, s=0.66, pose="stand", arms="pinky", k=1.0, side=1, look=0.6, lookv=-0.1,
                        earphones=(-1, 1), brow_up=0.8, mouth=0.25),
                   extra(2, x=x2, y=1540, s=0.6, ph=ph2, turn=0.5, arms="side"),
                   extra(7, x=x1, y=1700, s=0.68, ph=ph1, turn=-0.5, arms="side")],
                  thread=thr, trees=(1100,), bloom=0.45)


def s_so(u, t):
    d = dur("so", "down")
    bg = TT.render_street(None, dict(tod="morning", cam=WD.Camera(560, 900, 1.6), seed=1), t)

    def thr(an, tt):
        a = pinky_of(an, "hana")
        return [to_edge(a, tt, dy=-80, sag=40, w=6)] if a else []
    return base(TT.render_portrait, bg=bg, bg_blur=14,
                people=[hana(x=lerp(470, 430, ease_io(u / d)), y=760, s=lerp(1.55, 1.7, ease_io(u / d)),
                             arms="follow", reach=ease_out(ramp(u, 0.0, 0.5)), side=1, turn=0.35, look=0.7,
                             brow=-0.15, smile=0.2, earphones=(-1, 1), wind=0.4)],
                thread=thr, key_k=0.25, key_at=(900, 300), bloom=0.45)


def hero_walk(u, x0, v, s, **kw):
    x, ph = walking(x0, v, u, s)
    return hana(x=x, ph=ph, s=s, pose="walk", arms="follow", side=1, turn=0.5, look=0.6, earphones=(-1, 1), **kw), x


def s_down(u, t):
    h, x = hero_walk(u, 400, 300, 0.6, smile=0.15)
    e1, p1 = walking(x + 900, -140, u, 0.55)
    e2, p2 = walking(x - 500, 120, u, 0.5)

    def thr(an, cam, tt):
        a = pinky_of(an, "hana")
        return [to_edge(a, tt, dy=-50, sag=60)] if a else []
    return street("morning", x + 150, 1150, 1.2,
                  [h, extra(3, x=e1, y=1520, s=0.55, ph=p1, turn=-0.4, arms="side"),
                   extra(5, x=e2, y=1500, s=0.5, ph=p2, turn=0.4, arms="side")],
                  thread=thr, trees=(200, 1500), lamps=(800,), hud=km_hud(), bloom=0.45)


def s_over(u, t):
    d = dur("over", "rain")
    x, ph = walking(300, 170, u, 0.3)

    def thr(an, cam, tt):
        a = pinky_of(an, "hana")
        return [to_edge(a, tt, dy=-60, sag=30, w=4)] if a else []
    return base(TT.render_bridge, tod="morning",
                people=[hana(x=x, ph=ph, s=0.3, pose="walk", arms="follow", side=1, turn=0.5, earphones=(-1, 1)),
                        extra(2, x=x + 520 - 80 * u, s=0.28, vx=0, ph=(u * 1.3) % 1, turn=-0.4, arms="side")],
                cam=cam_lerp((x + 120, 1000, 1.35), (x + 120, 980, 1.42), ease_io(u / d)), thread=thr,
                hud=km_hud(), bloom=0.45)


def s_rain(u, t):
    h, x = hero_walk(u, 400, 380, 0.62, smile=0.0, brow=-0.1)
    h["arms"] = "umbrella"
    h["pinky_out"] = True
    h["umbrella"] = dict(clear=True, tilt=8)
    e1, p1 = walking(x + 800, -160, u, 0.55)
    e2, p2 = walking(x - 400, 140, u, 0.52)

    def thr(an, cam, tt):
        a = pinky_of(an, "hana")
        return [to_edge(a, tt, dy=-40, sag=50)] if a else []
    return street("rain", x + 170, 1130, 1.25,
                  [h, extra(1, x=e1, y=1510, s=0.55, ph=p1, turn=-0.4, umb=TT.UMB_COLS[0]),
                   extra(6, x=e2, y=1540, s=0.52, ph=p2, turn=0.4, umb=TT.UMB_COLS[3])],
                  thread=thr, lamps=(600, 1600), hud=km_hud(), bloom=0.45)


def s_crowds(u, t):
    d = dur("crowds", "across")
    hx, hy = 520 + 10 * u, 1250 - 150 * u

    def thr(an, cam, tt):
        a = pinky_of(an, "hana")
        if not a:
            return []
        pts = []
        for k in range(60):
            q = k / 59
            pts.append((a[0] + 260 * q + 70 * math.sin(q * 7 + tt * 2) * q, lerp(a[1], -150, q)))
        return [dict(pts=pts, w=5)]
    return base(TT.render_crowd, heroes=[dict(who="hana", x0=520, y0=1250, vx=10, vy=-150, clear=True,
                                              umb=("#ffffff", "#ffffff"))],
                lt=u, cam=WD.Camera(hx, hy - 150, lerp(1.45, 1.3, u / d), rot=lerp(-8, 6, ease_io(u / d))),
                thread=thr, hud=km_hud(), bloom=0.45)


def s_across(u, t):
    d = dur("across", "strange")
    k = ease_io(ramp(u, 0.1, d - 0.3))
    cam = cam_lerp((240, 1380, 1.9), (520, 1020, 1.0), ease_io(ramp(u, 0.0, d - 0.2)))
    return base(TT.render_map, her=0.86 * k, him=0.0, pins={"home": 1.0}, cam=cam, hud=km_hud(), bloom=0.4)


# ================================================================= STRANGE
def s_strange(u, t):
    d = dur("strange", "moving")
    bg = TT.render_street(None, dict(tod="morning", cam=WD.Camera(1800, 900, 1.6), seed=3,
                                     tod_over=dict(sky=["#9ab8d8", "#f0d0b0", "#ffd8a8"])), t)
    tw = bump(t, at("strange") - 0.2, at("strange"), at("strange") + 0.3, at("strange") + 0.9)

    def thr(an, tt):
        a = pinky_of(an, "hana")
        return [to_edge(a, tt, dy=-160, sag=60, wig=4 + 30 * tw, w=6)] if a else []
    return base(TT.render_portrait, bg=bg, bg_blur=14,
                people=[hana(x=470, y=800, s=lerp(1.6, 1.75, ease_io(u / d)), arms="pinky", k=1.0, look=0.55,
                             lookv=-0.4, brow=-0.3, tilt=5, earphones=(-1, 1), hand_y=20)],
                thread=thr, key_k=0.25, bloom=0.45, hud=km_hud(0.9))


def s_moving(u, t):
    """the thread slides through her fingers: someone on the other end is walking"""
    d = dur("moving", "someone")
    bg = TT.render_street(None, dict(tod="morning", cam=WD.Camera(1400, 1000, 1.8), seed=3), t)
    import cv2
    bg = cv2.GaussianBlur(bg, (0, 0), 20) * 0.9
    pull = ease_io(ramp(u, 0.0, d))

    def thr(an, tt):
        a = an.get("hana")
        e = (1250, lerp(260, 900, pull) + 40 * math.sin(tt * 3))
        g = dict(pts=TT.thread_pts(a, e, sag=lerp(140, 20, pull), t=tt, wig=6), w=7, glow=1.2, sparks=1.5)
        return [g]
    return base(TT.render_hands, bg=bg, bloom=0.6,
                hands=[dict(who="hana", x=430 + 40 * pull + 8 * math.sin(t * 9) * pull, y=1500, s=2.3,
                            rot=lerp(6, 22, pull), curls=(1, 1, 1, 0))],
                thread=thr, hud=km_hud(0.9))


def s_someone(u, t):
    """split screen: her, and a yellow umbrella on the other side of town"""
    k = ease_out(ramp(t, C["slide"], C["slide"] + 0.45))
    hx, hph = walking(300, 240, u, 0.62)
    rx, rph = walking(1400, -240, u, 0.62)
    top = base(TT.render_street, tod="morning", cam=WD.Camera(hx + 160, 1150, 1.15), seed=0,
               people=[hana(x=hx, ph=hph, s=0.62, pose="walk", arms="follow", side=1, turn=0.5, look=0.6,
                            earphones=(-1, 1), brow=-0.05)], trees=(500,), lamps=())
    bot = base(TT.render_street, tod="rain", cam=WD.Camera(rx - 260, 1150, 1.15), seed=7,
               people=[ren(x=rx, ph=rph, s=0.62, pose="walk", view="back", arms="follow", side=-1,
                           umb_too=dict(tilt=10, shaft=300))], lamps=(rx - 900,))
    return base(TT.render_split, top=top, bottom=bot, k=k, crop=(560, 520), link_keys=("hana", "ren"),
                solo_thread="hana", seam_x=540, hud=km_hud(lambda tt: 1 - k), bloom=0.45)


# ================================================================= THE BUS STOP
STOP_X = 1500.0


def s_later(u, t):
    d = dur("later", "stop")
    h, x = hero_walk(u, 300, 170, 0.62, smile=0.0, mouth=0.15 + 0.1 * abs(math.sin(t * 3)), breath=0.4)

    def thr(an, cam, tt):
        a = pinky_of(an, "hana")
        return [to_edge(a, tt, dy=-30, sag=40)] if a else []
    return street("dusk", x + 160, 1130, 1.2, [h], thread=thr, trees=(700,), lamps=(1200,), hud=km_hud(),
                  seed=4, bloom=0.5)


def s_stop(u, t):
    d = dur("stop", "every")
    k = ease_io(ramp(u, 0.0, 1.0))
    hx = lerp(980, 1060, ease_out(ramp(u, 0.0, 0.6)))
    _, ph = walking(980, 120, min(u, 0.6), 0.62)
    cx = lerp(1150, STOP_X + 330, k)

    def thr(an, cam, tt):
        a = pinky_of(an, "hana")
        if not a:
            return []
        e = cam.to_screen(1.0, STOP_X + 470, 1150)
        return [dict(pts=TT.thread_pts(a, e, sag=60, t=tt, wig=3), w=5, pulse=0.3)]
    return street("dusk", cx, 1100, lerp(1.2, 1.3, k),
                  [hana(x=hx, y=1660, s=0.62, pose="walk" if u < 0.6 else "stand", ph=ph, arms="follow", side=1,
                        turn=0.5, look=0.6, earphones=(-1, 1), brow_up=0.5)],
                  thread=thr, stop=STOP_X, stop_sign="365", lamps=(STOP_X - 300,),
                  over_thread=[lambda cv, tt, cam: TT.ad_panel(cv, tt, cam, STOP_X)], seed=4,
                  hud=km_hud(lambda tt: 1 - ramp(tt, C["every"] - 0.4, C["every"])), bloom=0.5)


# ================================================================= FLASHBACK: EVERY MORNING
def day_of(t):
    a, b = C["every"], C["shy"]
    if t < b:
        return 1
    c0, c1 = C["earph"] - 0.9, C["earph"]
    if t < c0:
        return 214
    return int(lerp(214, 365, smooth(ramp(t, c0, c1 + 0.3))))


def bubble(text, x, y, k, tail=-1):
    def fn(cv, t, cam=None):
        if k <= 0:
            return
        s = ease_out(clamp(k))
        with TT.Xf(cv, x, y, s=s):
            w = 40 + 30 * len(text)
            cv.drawPath(TT.rrect(-w / 2, -60, w, 110, 50), TT.fill("#ffffff", 0.96))
            cv.drawPath(TT.poly([(tail * 30, 40), (tail * 80, 100), (tail * 70, 40)]), TT.fill("#ffffff", 0.96))
            R_.text(cv, text, 0, 14, TT.F_XBOLD, 50, "#2a2a3a")
    return fn


def s_every(u, t):
    d = dur("every", "earph")
    cam = cam_lerp((STOP_X + 300, 1120, 1.2), (STOP_X + 380, 1040, 1.5), ease_io(ramp(u, 0.3, d)))
    look_pinky = bump(t, C["every"] + 0.2, C["every"] + 0.5, C["shy"] - 0.3, C["shy"])
    gm = at("good morning") - 0.05
    gk = ramp(t, gm - 0.1, gm + 0.2) * (1 - ramp(t, C["earph"] - 0.3, C["earph"]))
    rd = ren(x=STOP_X + 330, y=1640, s=0.62, pose="stand",
             arms="pinky" if look_pinky > 0.01 else "neck", k=look_pinky if look_pinky > 0.01 else 1.0, bow=False,
             look=-0.3 if look_pinky < 0.5 else 0.2, lookv=0.6 * look_pinky + 0.1, smile=0.35, blush=0.7,
             mouth=talk(t, 0.4, gm, gm + 1.2), turn=-0.3)
    hd = hana(x=STOP_X + 70, y=1650, s=0.62, pose="stand", arms="phone", k=1.0, earphones=(-1, 1), lookv=0.6,
              look=0.1, turn=0.1)
    return street("flash", cam.cx, cam.cy, cam.zoom, [hd, rd], stop=STOP_X, stop_sign="365",
                  grade="past", bloom=0.5,
                  over_thread=[lambda cv, tt, cm: bubble("good morning...", *cm.to_screen(1.0, STOP_X + 420, 860),
                                                         gk, tail=-1)(cv, tt)],
                  hud=day_hud(day_of))


def s_earph(u, t):
    d = dur("earph", "there")
    bg = TT.render_street(None, dict(tod="flash", stop=STOP_X, cam=WD.Camera(STOP_X + 200, 900, 1.6)), t)
    put = ease_io(ramp(t, at("earphones in") - 0.4, at("earphones in") + 0.1))
    fall = ease_io(ramp(t, at("earphones in") - 0.1, at("earphones in") + 0.9))
    glint = bump(t, C["there"] - 0.9, C["there"] - 0.75, C["there"] - 0.6, C["there"] - 0.45)
    out = [lambda cv, tt, an: (TT.bow_knot(cv, *an["ren"]["pinky"], 0.7, 0, a=glint)
                               if glint > 0 and an.get("ren", {}).get("pinky") else None)]
    return base(TT.render_portrait, bg=bg, bg_blur=12, grade="past", bloom=0.5,
                people=[hana(x=330, y=820, s=1.3, arms="phone_out", k=1 - put, earphones=(-1, 1) if put > 0.5 else (-1,),
                             look=-0.5, lookv=0.3, turn=-0.25, smile=0.0),
                        ren(x=790, y=800, s=1.3, arms="pinky" if fall > 0.6 else "side", k=ramp(fall, 0.6, 1.0),
                            bow=False, smile=lerp(0.5, 0.0, fall), lookv=lerp(0.0, 0.7, fall), look=-0.4 * (1 - fall),
                            brow_up=0.6 * fall, turn=-0.2, blush=0.3, hand_y=60)],
                extra_fg=out, hud=day_hud(day_of))


# ================================================================= REVEAL
def s_there(u, t):
    d = dur("there", "soaked")
    k = ease_out(ramp(u, 0.0, 0.5))
    cam = cam_lerp((STOP_X + 250, 1060, 1.45), (STOP_X + 260, 1080, 1.3), k)
    cam = shake(cam, t, hit(t, C["reveal"], 6))

    def thr(an, cam_, tt):
        a, b = pinky_of(an, "hana"), pinky_of(an, "ren")
        if not (a and b):
            return []
        return [dict(pts=TT.thread_pts(a, b, sag=50, t=tt, wig=2), w=6, pulse=0.8, glow=1.3, sparks=1.4)]
    return street("dusk", cam.cx, cam.cy, cam.zoom,
                  [hana(x=STOP_X + 40, y=1700, s=0.66, pose="stand", view="back", arms="follow", side=1, peek=0.4,
                        earphones=True),
                   ren(x=STOP_X + 560, y=1640, s=0.62, pose="stand", arms="umbrella", pinky_out=True, wet=1.0,
                       breath=1.0, mouth=0.3 + 0.15 * abs(math.sin(t * 7)), look=-0.5, brow_up=0.7, blush=0.6,
                       umbrella=dict(inverted=True, tilt=-10, shaft=330))],
                  thread=thr, stop=STOP_X, stop_sign="365", rain=0.5, tod_over=dict(wet=0.8), seed=4,
                  flash=flash(t, C["reveal"], 0.2, 0.35), bloom=0.6)


def s_soaked(u, t):
    d = dur("soaked", "his")
    bg = TT.render_street(None, dict(tod="dusk", stop=STOP_X, rain=0.0, seed=4, tod_over=dict(wet=0.8),
                                     cam=WD.Camera(STOP_X + 100, 900, 1.6)), t)
    pant = abs(math.sin(t * 6.5))
    return base(TT.render_portrait, bg=bg, bg_blur=14, rain=0.7,
                people=[ren(x=540, y=780, s=lerp(1.7, 1.95, ease_io(u / d)), arms="side", wet=1.0, breath=1.0,
                            mouth=0.25 + 0.2 * pant, look=-0.25, lookv=-0.1, brow_up=0.6, blush=0.7, sweat=1.0)],
                key_k=0.3, key_at=(200, 400), key="#ffb080", bloom=0.5)


def s_his(u, t):
    """his little finger: the other end"""
    d = dur("his", "allday")
    rise = ease_out(ramp(u, 0.0, 0.8))
    her = ease_out(ramp(t, at("the other end", 1) - 0.4, at("the other end", 1) + 0.4))
    pul = hit(t, C["other_end"], 1.0, 0.7)

    def thr(an, tt):
        a, b = an.get("ren"), an.get("hana")
        e = b if her > 0.05 else (1300, 700)
        return [dict(pts=TT.thread_pts(a, e, sag=lerp(120, 40, her), t=tt, wig=4), w=7, glow=1.2 + 0.6 * pul,
                     pulse=pul, sparks=1.4)]
    hands = [dict(who="ren", x=lerp(360, 300, her), y=lerp(2300, 1450, rise), s=2.2, rot=lerp(8, 34, her),
                  curls=(1, 1, 1, 0))]
    if her > 0.01:
        hands.append(dict(who="hana", x=lerp(1500, 850, her), y=1330, s=2.2, rot=-34, side=-1, curls=(1, 1, 1, 0)))
    return base(TT.render_hands, bg="dusk", hands=hands, thread=thr, bloom=0.6,
                flash=flash(t, C["other_end"], 0.2, 0.3))


def s_allday(u, t):
    d = dur("allday", "side")
    hx, hy = 560, 600 + 150 * u

    def thr(an, cam, tt):
        a = pinky_of(an, "ren")
        if not a:
            return []
        pts = [(a[0] - 220 * q + 60 * math.sin(q * 7 + tt * 2) * q, lerp(a[1], TT.H + 150, q))
               for q in [k / 59 for k in range(60)]]
        return [dict(pts=pts, w=5)]
    return base(TT.render_crowd, heroes=[dict(who="ren", x0=560, y0=600, vx=0, vy=150, umb=(TT.UMB, TT.UMB_SH))],
                lt=u, cam=WD.Camera(hx, hy + 150, lerp(1.35, 1.5, u / d), rot=lerp(6, -6, ease_io(u / d))),
                thread=thr, bloom=0.45, seed=5)


def s_side(u, t):
    d = dur("side", "met")
    k = ease_io(ramp(u, 0.1, d - 0.1))
    cam = cam_lerp((900, 480, 1.8), (560, 900, 1.0), ease_io(ramp(u, 0.0, d - 0.1)))
    return base(TT.render_map, her=0.86, him=0.86 * k, pins={"home": 1.0, "his": 1.0}, cam=cam, bloom=0.4)


def s_met(u, t):
    d = dur("met", "says")
    k = ease_io(ramp(u, 0.0, 0.7))
    mt = ramp(t, C["halfway"] - 0.1, C["halfway"] + 1.0)
    cam = cam_lerp((560, 900, 1.0), (540, 960, 1.2), ease_io(ramp(u, 0.5, d)))
    ch = ease_out(ramp(u, 0.1, 0.4))

    def chips(cv, tt):
        TT.km_chip(cv, 280, 1700, lerp(5.4, 6.3, k), a=ch, t=tt, label="km HER")
        TT.km_chip(cv, 800, 1700, lerp(5.4, 6.3, k), a=ch, t=tt, label="km HIM")
    return base(TT.render_map, her=lerp(0.86, 1.0, k), him=lerp(0.86, 1.0, k), meet=mt,
                pins={"home": 1.0, "his": 1.0, "stop": 1.0}, cam=cam, hud=[chips], bloom=0.45,
                flash=flash(t, C["halfway"], 0.18, 0.25))


# ================================================================= GOOD MORNING
def stop_bg(t, tod="dusk", cx=STOP_X + 200, z=1.6, **kw):
    return TT.render_street(None, dict(tod=tod, stop=STOP_X, stop_sign="365", seed=4, cam=WD.Camera(cx, 900, z),
                                       **kw), t)


def s_says(u, t):
    d = dur("says", "gm")
    up = ease_io(ramp(t, at("every day for") - 0.2, at("every day for") + 0.3))
    a0, a1 = at("I've said"), end("a year")
    return base(TT.render_portrait, bg=stop_bg(t, tod_over=dict(wet=0.8)), bg_blur=14,
                people=[ren(x=540, y=800, s=lerp(1.75, 1.95, ease_io(u / d)), arms="neck", k=ease_out(ramp(u, 0.1, 0.6)),
                            wet=0.6, blush=1.0, smile=lerp(0.15, 0.45, up), lookv=lerp(0.5, 0.0, up),
                            look=lerp(-0.1, -0.35, up), tilt=lerp(-3, -6, up), mouth=talk(t, 0.4, a0, a1),
                            brow_up=0.4)],
                key_k=0.3, key_at=(150, 400), key="#ffb080", bloom=0.5)


def s_gm(u, t):
    d = dur("gm", "fade")
    out = ease_io(ramp(t, C["gm_out"] - 0.25, C["gm_out"] + 0.2))
    down = ramp(t, C["gm_out"] + 0.5, C["gm_out"] + 0.9)
    a0, a1 = at("Good morning", 2), end("Good morning", 2)
    return base(TT.render_portrait, bg=stop_bg(t, cx=STOP_X - 100, tod_over=dict(wet=0.8)), bg_blur=14,
                people=[hana(x=540, y=800, s=lerp(1.75, 1.9, ease_io(u / d)),
                             arms="phone_out" if down < 1 else "side", k=out,
                             earphones=(-1, 1) if out < 0.4 else (-1,), smile=lerp(0.3, 0.8, out), blush=0.6,
                             look=-0.35, lookv=0.0, tilt=4 * out, mouth=talk(t, 0.35, a0, a1))],
                key_k=0.35, key_at=(950, 400), key="#ffc090", bloom=0.55)


# ================================================================= THE THREAD FADES
def sparkle_rise(k, an_key=("hana", "ren")):
    def fn(cv, t, an):
        if k <= 0:
            return
        a = an.get(an_key[0])
        b = an.get(an_key[1])
        if not (a and b):
            return
        for i in range(60):
            q = TT.hash01(i, 7)
            x0 = lerp(a[0], b[0], q)
            y0 = lerp(a[1], b[1], q) + 40 * math.sin(q * math.pi)
            ph = clamp(k * 1.4 - TT.hash01(i, 8) * 0.4)
            if ph <= 0 or ph >= 1:
                continue
            x = x0 + 40 * math.sin(i + t * 2) * ph
            y = y0 - 600 * ph * (0.5 + TT.hash01(i, 9))
            r = (3 + 4 * TT.hash01(i, 10)) * (1 - ph)
            cv.drawCircle(x, y, r * 3, TT.fill(TT.THREAD_GLOW, 0.3 * (1 - ph), blur=r * 2))
            cv.drawCircle(x, y, r, TT.fill("#ffe0e0", 0.9 * (1 - ph)))
    return fn


def s_fade(u, t):
    d = dur("fade", "need")
    fk = ease_io(ramp(t, at("faded") - 0.1, end("night") + 0.2))
    hook = ease_out(ramp(u, 0.0, 0.6))

    def thr(an, tt):
        a, b = an.get("ren"), an.get("hana")
        if not (a and b) or fk >= 1:
            return []
        return [dict(pts=TT.thread_pts(a, b, sag=30, t=tt, wig=2), w=6, a=1 - fk, glow=1.2, sparks=1.0 - fk)]
    return base(TT.render_hands, bg="night",
                hands=[dict(who="ren", x=lerp(260, 330, hook), y=1300, s=2.0, rot=58, curls=(1, 1, 1, 0),
                            bow_a=1 - fk),
                       dict(who="hana", x=lerp(840, 770, hook), y=1210, s=2.0, rot=-60, side=-1, curls=(1, 1, 1, 0),
                            bow_a=1 - fk)],
                thread=thr, extra_fg=[sparkle_rise(fk)], bloom=0.6)


def s_need(u, t):
    d = dur("need", "now")
    x, ph = walking(800, 160, u, 0.62)

    def lean(cv, tt, cam):
        pass
    return street("night", x + 180, 1120, 1.25,
                  [hana(x=x, ph=ph, s=0.62, pose="walk", arms="side", turn=0.45, look=0.6, smile=0.8, tilt=5, blush=0.4),
                   ren(x=x + 250, ph=(ph + 0.05) % 1, s=0.64, pose="walk", arms="umbrella", turn=-0.35, look=-0.5,
                       smile=0.8, blush=0.6, wet=0.5, umbrella=dict(tilt=-14, shaft=400))],
                  lamps=(700, 1500), rain=0.35, seed=6, bloom=0.55)


def s_now(u, t):
    d = dur("now", "share")
    cam = cam_lerp((STOP_X + 330, 1100, 1.3), (STOP_X + 330, 1060, 1.42), ease_io(u / d))
    return street("morning", cam.cx, cam.cy, cam.zoom,
                  [hana(x=STOP_X + 230, y=1640, s=0.62, pose="stand", arms="side", turn=0.35, look=0.5, smile=0.8,
                        tilt=6, earphones=(1,)),
                   ren(x=STOP_X + 450, y=1630, s=0.63, pose="stand", arms="pocket", turn=-0.3, look=-0.5, smile=0.75,
                       blush=0.5, earphones=(-1,))],
                  stop=STOP_X, stop_sign="365", lamps=(), bloom=0.5)


def cord(an, t, glint):
    """the white cord of the shared earphones, between her right ear and his left"""
    def fn(cv, tt, an):
        a, b = an.get("hana_ear"), an.get("ren_ear")
        if not (a and b):
            return
        pts = TT.thread_pts(a, b, sag=260, t=tt, n=50)
        p = TT.skia.Path()
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        cv.drawPath(p, TT.stroke("#f6f6f4", 4.5))
        if glint > 0:      # a red shimmer runs along it, once
            j = int(clamp(glint) * (len(pts) - 1))
            x, y = pts[j]
            cv.drawCircle(x, y, 26, TT.fill(TT.THREAD_GLOW, 0.5 * (1 - abs(glint - 0.5) * 1.4), blur=12))
            cv.drawCircle(x, y, 6, TT.fill("#ffd0d0", 0.9))
    return fn


def s_share(u, t, final=False):
    d = dur("share", "endcard") if not final else 3.7
    bg = stop_bg(t, tod="morning", cx=STOP_X + 330, z=1.7)
    gl = ramp(t, C["glint"], C["glint"] + 0.9)
    hx, hy, hs = 360, 880, 1.25
    rx, ry, rs = 740, 860, 1.25

    def rot_about(px, py, cx, cy, deg):
        a = math.radians(deg)
        dx, dy = px - cx, py - cy
        return (cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a))

    def ears(cv, tt, an):      # the buds, where bust() draws them (the head tilts about the neck)
        an["hana_ear"] = rot_about(hx + (56 + 0.3 * 6) * hs, hy + 16 * hs, hx + 0.3 * 10 * 0.5 * hs, hy + 60 * hs, 7)
        an["ren_ear"] = rot_about(rx - (56 + 0.3 * 6) * rs, ry + 16 * rs, rx - 0.3 * 10 * 0.5 * rs, ry + 60 * rs, -3)
    return base(TT.render_portrait, bg=bg, bg_blur=12,
                people=[hana(x=hx, y=hy, s=hs, arms="side", earphones=(1,), phones_into=False, turn=0.3, look=0.4,
                             smile=0.85, tilt=7, blush=0.5),
                        ren(x=rx, y=ry, s=rs, arms="pocket", earphones=(-1,), phones_into=True, turn=-0.3,
                            look=-0.45, smile=0.8,
                            blush=0.7, tilt=-3)],
                extra_fg=[ears, cord(None, t, gl)], key_k=0.3, key_at=(900, 300), bloom=0.5)


def s_end(u, t):
    st = s_share(u + dur("share", "endcard"), t, final=True)
    st["exposure"] = lerp(1.0, 0.5, ease_io(clamp(u / 0.8)))
    hk = ease_io(ramp(u, 0.2, 1.6))

    def heart(cv, tt, an):
        if hk <= 0:
            return
        pts = []
        n = 120
        for i in range(int(n * hk) + 1):
            a = i / n * 2 * math.pi
            x = 16 * math.sin(a) ** 3
            y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
            pts.append((540 + x * 22, 980 + y * 22))
        if len(pts) > 1:
            TT.thread(cv, pts, t=tt, w=6, glow=1.2, sparks=0.8)
    st["extra_fg"] = st["extra_fg"] + [heart]
    return st


# =================================================================== overlays
WHITE, YELLOW, RED, PINK, GOLD = (255, 255, 255), (255, 214, 77), (255, 70, 90), (255, 150, 175), (255, 200, 70)


def stamp(t0, t1, text, col=YELLOW, cy=300, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    shots = [
        S_(0.0, c["hook2"], h_hand, "hook: her little finger, the thread"),
        S_(c["hook2"], c["legend"], h_room, "hook: she sits up in bed"),
        S_(c["legend"], c["stretch"], s_legend, "the legend"),
        S_(c["stretch"], c["mine"], s_stretch, "it can stretch, tangle, never breaks"),
        S_(c["mine"], c["nobody"], s_mine, "mine was tied to my little finger"),
        S_(c["nobody"], c["people"], s_nobody, "nobody else could see it"),
        S_(c["people"], c["so"], s_people, "people walked right through it"),
        S_(c["so"], c["down"], s_so, "so I followed it"),
        S_(c["down"], c["over"], s_down, "down my street"),
        S_(c["over"], c["rain"], s_over, "over the river"),
        S_(c["rain"], c["crowds"], s_rain, "through the rain"),
        S_(c["crowds"], c["across"], s_crowds, "through the crowds"),
        S_(c["across"], c["strange"], s_across, "across the whole city"),
        S_(c["strange"], c["moving"], s_strange, "something was strange"),
        S_(c["moving"], c["someone"], s_moving, "the thread kept moving"),
        S_(c["someone"], c["later"], s_someone, "someone on the other end was walking too"),
        S_(c["later"], c["stop"], s_later, "hours later"),
        S_(c["stop"], c["every"], s_stop, "my bus stop"),
        S_(c["every"], c["earph"], s_every, "every morning, good morning"),
        S_(c["earph"], c["there"], s_earph, "I put my earphones in"),
        S_(c["there"], c["soaked"], s_there, "he was there"),
        S_(c["soaked"], c["his"], s_soaked, "soaked, out of breath"),
        S_(c["his"], c["allday"], s_his, "the other end"),
        S_(c["allday"], c["side"], s_allday, "he'd followed it all day"),
        S_(c["side"], c["met"], s_side, "from the other side of the city"),
        S_(c["met"], c["says"], s_met, "halfway"),
        S_(c["says"], c["gm"], s_says, "every day for a year"),
        S_(c["gm"], c["fade"], s_gm, "good morning"),
        S_(c["fade"], c["need"], s_fade, "the thread faded"),
        S_(c["need"], c["now"], s_need, "we don't need it anymore"),
        S_(c["now"], c["share"], s_now, "the bus, together"),
        S_(c["share"], c["endcard"], s_share, "we share my earphones"),
        S_(c["endcard"], DURATION, s_end, "end card"),
    ]
    hook = dict(t1=c["legend"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=80, spans=[("One morning I could see", WHITE)], cx=W2, cy=300,
                               stroke=8)),
        dict(t=at("red") - 0.1, item=dict(font=E.F_XBOLD, size=104, spans=[("THE RED STRING", RED)], cx=W2, cy=420,
                                          stroke=10)),
        dict(t=at("fate") - 0.1, item=dict(font=E.F_XBOLD, size=104, spans=[("OF FATE", RED)], cx=W2, cy=535,
                                           stroke=10, emoji=("🧵", 86))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["legend"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE RED THREAD", cx=W2,
                                                           cy=196, stroke=4, fill=WHITE)),
        stamp(c["legend"] + 0.1, c["stretch"] - 0.1, "AN OLD LEGEND", col=GOLD, cy=210, size=72, anim="fade"),
        stamp(at("stretch") - 0.05, at("tangle") - 0.1, "IT CAN STRETCH", col=WHITE, cy=210, size=80),
        stamp(at("tangle") - 0.05, at("never") - 0.1, "IT CAN TANGLE", col=WHITE, cy=210, size=80),
        stamp(c["snip"] - 0.05, c["mine"], "IT NEVER BREAKS", col=RED, cy=210, size=88),
        stamp(c["down"] + 0.1, c["over"], "7:02 AM", col=WHITE, cy=380, size=72, anim="fade"),
        stamp(c["later"] + 0.1, c["stop"], "6:47 PM", col=WHITE, cy=380, size=72, anim="fade"),
        stamp(at("bus stop") - 0.05, c["every"], "MY BUS STOP", col=YELLOW, cy=330, size=92, emoji=("🚏", 80)),
        stamp(c["reveal"], c["soaked"], "HIM?!", col=RED, cy=330, size=150),
        stamp(C["halfway"] - 0.05, c["says"], "HALFWAY", col=RED, cy=300, size=140, emoji=("❤️", 110)),
        stamp(C["faded"] - 0.05, c["need"], "THAT NIGHT...", col=WHITE, cy=330, size=80, anim="fade"),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=104, text="The Red Thread", cx=W2, cy=420, stroke=8,
                                   fill=RED, emoji=("🧵", 86))),
        dict(t=t0 + 1.4, item=dict(font=E.F_XBOLD, size=58, text="Tag the one", cx=W2, cy=1540, stroke=5,
                                   fill=WHITE)),
        dict(t=t0 + 1.6, item=dict(font=E.F_XBOLD, size=58, text="on the other end", cx=W2, cy=1620, stroke=5,
                                   fill=WHITE, emoji=("❤️", 56))),
    ])
    mute = [(0.0, c["legend"]), (C["halfway"] - 0.05, C["halfway"] + 0.6)]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays, caption_mute=mute)

