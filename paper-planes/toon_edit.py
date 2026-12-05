"""The Paper Planes: a one-off 2D animated short in the style of The Umbrella Girl.

Every frame is drawn in code (tools/toon_planes.py, on top of the Umbrella
Girl renderer): no photos, no AI images.  Every cut is cued by a word of the
voiceover (`at("some phrase")`, looked up in audio/voiceover_words.json), so
a new recording re-times the whole film.

Story
  HOOK      a paper plane glides across a courtyard at dawn into a window, and
            an old hand with a wedding ring catches it.  "He sent me a paper
            plane every morning... for sixty-two years."
  1964      DAY 1: a plane taps her window.  "Good morning." The boy across
            the courtyard, third floor - she doesn't even know his name.  Her
            first plane nosedives into the yard.  DAY 2: "Sharper wings. Try
            again tomorrow."
  EVERY DAY her worst day (rain, the window stays shut): "You look sad today."
            "Smile for me." - so she does.  Rain, snow, birthdays, bad days:
            the DAY counter rolls on to 22,644.
  NOTHING   DAY 22,645: no plane.  She waits all day.  At sunset one wobbly
            plane: "Sorry I'm late. My hands aren't what they used to be."
            The hands holding the note are old.
  TWIST     "We were eighteen when it started. We're eighty now." - the same
            window, the same girl, at eighty; the camera pulls back: WILLOW
            COURT, a care home.  Married fifty-nine years; their rooms are
            across a courtyard again.  He still sends a plane every morning;
            she still sends one back - and hers make it now.

Hidden clues, for rewatchers
  * the hand that catches the plane in the very first shot is old and wears
    a wedding ring
  * the jar on her sill: one plane in it at the start, full at the end
  * from DAY 22,645 on, her room is the care home's (plain walls, new curtains)
"""
import json
import math
import os
import re

import engine as E
import toon as T
import toon_planes as PP
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, fill, lerp, smooth

HERE = os.path.dirname(os.path.abspath(__file__))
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
    wide=at("plane every") + 0.2,
    catch=at("for sixty-two") - 0.12,
    first=at("The first one") - CUT,
    note1=at("Good morning") - CUT,
    pov=at("He lived") - CUT,
    name=at("I didn't even know") - CUT,
    fold=at("So I folded") - CUT,
    fail=at("It didn't make") - CUT,
    note2=at("Sharper wings") - CUT,
    every=at("Every morning", 1) - CUT,
    every_b=at("another plane") - CUT,
    worst=at("On my worst") - CUT,
    sad=at("You look sad") - CUT,
    nxt=at("The next one") - CUT,
    smile=at("Smile for me") - CUT,
    did=at("So I did") - CUT,
    rain=at("Rain") - CUT,
    snow=at("Snow") - CUT,
    bday=at("Birthdays") - CUT,
    bad=at("Bad days") - CUT,
    single=at("Every single") - CUT,
    aplane=at("a plane") - CUT,
    nothing=at("Then one morning") - CUT,
    waited=at("I waited") - CUT,
    sunset=at("At sunset") - CUT,
    shaking=at("The writing") - CUT,
    sorry=at("Sorry I'm late") - CUT,
    eighteen=at("We were eighteen") - CUT,
    eighty=at("We're eighty") - CUT,
    married=at("Married") - CUT,
    never=at("He never missed") - CUT,
    again=at("Now our rooms") - CUT,
    justlike=at("just like when") - CUT,
    sends=at("So every morning") - CUT,
    andevery=at("And every morning") - CUT,
    sendback=at("I send one back") - CUT,
    took=at("It took me") - CUT,
    makeit=at("but mine make") - CUT,
)
C["last"] = end("make it now") + 0.15
C["endcard"] = C["last"] + 0.95
DURATION = round(C["endcard"] + 4.7, 2)
C["duration"] = DURATION
CUES = C                                       # the name the music and mix scripts look for
C["hit"] = at("hit") - 0.05                    # the first plane taps her window
C["tap2"] = at("didn't even open") + 0.35       # the plane in the rain
C["release_t"] = at("sends me") - 0.1           # old Tom lets go
C["release_r"] = at("send one back") + 0.15     # old Rose lets go
C["arrive"] = at("make it now") + 0.05              # her plane reaches his hand

DAWN, DAY_, RAIN, SNOW, SUNSET = "dawn", "day", "rain", "snow", "sunset"
YOUNG, NOW = "young", "now"
HIS_SILL = PP.corner_point("his", PP.HERO[0], PP.HERO[1] + 110)
HER_SILL = PP.corner_point("hers", PP.HERO[0], PP.HERO[1] + 110)
HIS_HAND = PP.corner_point("his", PP.HERO[0] + 30, PP.HERO[1] + 60)
HER_HAND = PP.corner_point("hers", PP.HERO[0] - 30, PP.HERO[1] + 60)


# ================================================================= state helpers
def base(render, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.35)
    st.update(kw)
    return st


def corner(**kw):
    return base(PP.render_corner, **kw)


def facade(**kw):
    return base(PP.render_facade, **kw)


def pov(**kw):
    return base(PP.render_pov, **kw)


def insert(**kw):
    return base(PP.render_insert, **kw)


def rose(age=0.0, **pose):
    return dict(who="rose", age=age, **pose)


def tom(age=0.0, **pose):
    return dict(who="tom", age=age, **pose)


def face_cam(zoom=5.2, dy=40, dx=0, bld=None):
    return WD.Camera(PP.FACE[0] + dx, PP.FACE[1] + dy, zoom)


def cam_lerp(a, b, k):
    """(cx, cy, zoom) -> (cx, cy, zoom), zoom interpolated in log space"""
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z)


def ramp(u, a, b):
    return clamp((u - a) / max(1e-6, b - a))


def wide_cam(z=1.0, cx=540, cy=1000):
    return WD.Camera(cx, cy, z)


def track_cam(pl, z, follow=0.7, base=(540, 980)):
    """a camera that leans toward the plane, so it stays big in frame"""
    return WD.Camera(lerp(base[0], pl["x"], follow), lerp(base[1], pl["y"], follow), z)


def fly(u, p0, p1, trail=0.28, **kw):
    """a flight in the corner view (world coordinates) as a plane dict, with
    the dotted trail of where it has just been"""
    pl = PP.flight(u, p0, p1, **kw)
    if trail:
        pts = []
        for i in range(12, 0, -1):
            v = u - trail * i / 12
            if v >= 0:
                q = PP.flight(v, p0, p1, **kw)
                pts.append((q["x"], q["y"]))
        pts.append((pl["x"], pl["y"]))
        pl["trail"] = pts
    return pl


def blend(a, b, k):
    return (a, b, clamp(k))


# =================================================================== HOOK
def h_chase(u, t):
    # a chase camera: the plane stays near the middle of the frame while the
    # courtyard slides past behind it (from his window toward hers)
    k = u / (C["wide"])
    cx = lerp(HIS_SILL[0] - 60, lerp(HIS_SILL[0], HER_SILL[0], 0.45), ease_io(k))
    cy = lerp(HIS_SILL[1] - 60, HIS_SILL[1] - 140, k)
    pl = dict(x=560 + 20 * math.sin(t * 2.2), y=980 + 26 * math.sin(t * 1.7 + 1), s=520,
              fwd=(-1, -0.45, 0.06 + 0.05 * math.sin(t * 1.7)), roll=-12 + 8 * math.sin(t * 1.4))
    return corner(tod=DAWN, era=NOW, season="autumn", cam=WD.Camera(cx, cy, 2.3), planes=[(pl, None)],
                  rose=None, tom=None, open_rose=1.0, open_tom=1.0, sun=(540, 470, 36, "#ffd59a"), care=False,
                  blur=0.0)


def h_wide(u, t):
    k = (t - C["wide"]) / (C["catch"] - C["wide"])
    v = lerp(0.42, 1.0, k)
    pl = fly(v, HIS_HAND, HER_SILL, arc=-170, s0=100, s1=90)
    return corner(tod=DAWN, era=NOW, season="autumn", cam=track_cam(pl, lerp(1.45, 1.6, k), 0.45),
                  planes=[(pl, 1.0)] if v < 0.99 else [], rose=None, tom=None, care=False,
                  sun=(540, 470, 36, "#ffd59a"))


def h_catch(u, t):
    P = PP._pal("rose", 1.0)
    land = 0.95
    v = clamp(u / land)
    x = lerp(1160, 600, ease_out(v))
    y = lerp(240, 905, v) - 160 * math.sin(math.pi * v) * 0.6
    sz = lerp(150, 320, v)
    curl = 0.6 * ease_io(ramp(u, land - 0.1, land + 0.55))

    def item(cv, tt):
        PP.big_hand(cv, 610, 1420, 1.75, -10, P, age=1.0, side=1, view="palm", ring=True, curl=curl * 0.75,
                    spread=0.5, thumb=curl, sleeve="#ad4c50", sleeve_sh="#86383c")
        if v < 1.0:
            PP.draw_plane(cv, x, y, sz, fwd=(-0.8, -0.5 * (1 - v), -0.25), roll=-10 + 14 * v)
        else:
            PP.draw_plane(cv, 600, 905 + 6 * math.sin(u * 3), 320, fwd=(-0.75, 0.15, -0.05), roll=8)
    return insert(tod=DAWN, items=[item], bg=("#f0a77c", "#4b3437"), bokeh=26, seed=4,
                  cam=WD.Camera(540, 960 + 20 * u, 1.0 + 0.03 * u))


# =================================================================== 1964
def s_first(u, t):
    hit = C["hit"] - C["first"]
    # the plane comes in from the right and taps the glass, then slides down to the sill
    gx, gy = 840, 1300
    if u < hit:
        k = u / hit
        x, y = lerp(1500, gx, k), lerp(1000, gy, ease_in(k)) - 60 * math.sin(math.pi * k)
        pl = dict(x=x, y=y, s=lerp(110, 72, k), fwd=(-1, 0.5 * (1 - k), -0.15), roll=-6)
    else:
        k = clamp((u - hit) / 0.45)
        x, y = gx + 18 * k, lerp(gy, 1402, ease_in(k))
        pl = dict(x=x, y=y, s=72, fwd=(-0.9, 0.2, lerp(-0.1, -0.02, k)), roll=lerp(-6, 18, k))
    looked = ramp(u, hit + 0.1, hit + 0.35)
    opened = ease_io(ramp(u, hit + 1.0, hit + 1.75))
    who = rose(0.0, arms="rest", lookv=lerp(0.6, -0.05, looked), look=lerp(-0.1, 0.45, looked),
               brow_up=0.7 * looked * (1 - opened), smile=lerp(0.0, 0.45, opened), mouth=0.25 * looked * (1 - opened))
    if opened > 0.3:
        who["arms"] = "sill"
    cam = WD.Camera(760, 1300, lerp(3.6, 3.9, u / 3))
    return facade(bld="hers", tod=DAWN, era=YOUNG, cam=cam, who=who, open=opened, planes=[(pl, 1.0)],
                  sun=None, ground=False)


def note_insert(u, t, lines, style="his", doodle=None, P=None, age=0.0, tod=DAWN, bg=None, unfold_t=0.45,
                reveal_cps=16.0, reveal_t0=0.35, shaky=0.0, wet=0.0, sign=None, rain=0.0, zoom=None, size=82,
                top=230, sleeve=None, cam=None, rot=-3.0):
    P = P or PP._pal("rose", age)
    sleeve = sleeve or (P["cloth"], P["cloth_sh"])
    uf = ease_out(clamp(u / unfold_t))
    reveal = max(0.0, (u - reveal_t0) * reveal_cps)
    st = dict(lines=lines, style=style, doodle=doodle, unfold=uf, reveal=reveal, shaky=shaky, wet=wet, size=size,
              top=top, sign=sign if reveal > sum(len(x) + 1 for x in lines) else None, rot=rot)
    if doodle and reveal < sum(len(x) + 1 for x in lines):
        st["doodle"] = None

    def back(cv, tt):
        PP.note_hands(cv, 540, 900, 760, 1000, P, age, layer="back", sleeve=sleeve[0], sleeve_sh=sleeve[1], rot=rot)

    def paper(cv, tt):
        PP.note(cv, 540, 900, 760, 1000, st)

    def front(cv, tt):
        PP.note_hands(cv, 540, 900, 760, 1000, P, age, layer="front", sleeve=sleeve[0], sleeve_sh=sleeve[1],
                      rot=rot)
    cam = cam or WD.Camera(540, 930 - 10 * u, (zoom or 1.0) + 0.012 * u)
    return insert(tod=tod, items=[back, paper, front], bg=bg or ("#7a5240", "#2c1e1a"), bokeh=18, seed=7,
                  cam=cam, rain=rain, rain_front=0.0)


def s_note1(u, t):
    return note_insert(u, t, ["Good morning"], doodle="sun", reveal_cps=22, reveal_t0=0.3, top=300, size=96)


def s_pov(u, t):
    k = (t - C["pov"]) / (C["name"] - C["pov"])
    return pov(tod=DAWN, era=YOUNG, push=ease_io(clamp(k * 1.15)) * 0.62, open=1.0, jar_n=1, open_tom=1.0,
               tom=tom(0.0, arms="wave", smile=0.75, look=-0.2), sun=(860, 300, 40, "#ffd59a"),
               cam=WD.Camera(540, 960, 1.0 + 0.02 * k))


def s_name(u, t):
    k = (t - C["name"]) / (C["fold"] - C["name"])
    return facade(bld="hers", tod=(DAWN, DAY_, 0.4), era=YOUNG, cam=face_cam(lerp(5.0, 5.7, k), 40), open=1.0,
                  who=rose(0.0, arms="chin", look=0.55, lookv=-0.1, smile=0.3 + 0.1 * k, blush=0.6), ground=False)


def fold_insert(u, t, k, age=0.0, tod=DAY_):
    P = PP._pal("rose", age)

    def item(cv, tt):
        import skia
        cv.drawRect(skia.Rect.MakeLTRB(-200, 1250, 1300, 2200), fill("#6e4a33"))
        for i in range(7):
            cv.drawLine(-200, 1290 + i * 120, 1300, 1310 + i * 120, PP.stroke("#5a3a28", 3, a=0.5))
        pin = PP.fold_sheet(cv, 540, 860, 560, 780, k, paper=PP.PAPER)
        PP.big_hand(cv, 230, 1250, 1.05, 18, P, age=age, side=-1, view="back", ring=age > 0.5,
                    sleeve=P["cloth"], sleeve_sh=P["cloth_sh"], curl=0.15)
        if pin:
            wob = 6 * math.sin(tt * 11) * age
            PP.big_hand(cv, pin[0] + 70 + wob, pin[1] + 210, 1.0, -16, P, age=age, side=1, view="back", curl=0.35,
                        sleeve=P["cloth"], sleeve_sh=P["cloth_sh"])
    return insert(tod=tod, items=[item], bg=("#8a6248", "#4a3424"), bokeh=8, seed=2,
                  cam=WD.Camera(540, 1000, 1.02 + 0.02 * u))


def s_fold(u, t):
    return fold_insert(u, t, clamp(u / (C["fail"] - C["fold"] - 0.1)) * 0.999)


def s_fail(u, t):
    k = clamp(u / 1.35)
    pl = fly(k, HER_HAND, HIS_SILL, arc=-120, s0=90, s1=100, dive=1.35)
    pl["y"] = min(pl["y"], 1760)
    if pl["y"] >= 1760:
        pl["fwd"] = (1, 0.2, -0.02)
        pl["roll"] = 20
    who_r = rose(0.0, arms="throw", k=clamp(0.55 + u * 1.2), smile=0.3, look=0.4)
    who_t = tom(0.0, arms="rest", smile=0.5 * ramp(u, 1.0, 1.4), look=0.0)
    return corner(tod=DAY_, era=YOUNG, cam=track_cam(pl, 1.9, 0.75, base=(300, 1000)), rose=who_r, tom=who_t,
                  planes=[(pl, 1.0)], sun=None)


def s_note2(u, t):
    return note_insert(u, t, ["Sharper wings.", "Try again", "tomorrow :)"], doodle="plane", reveal_cps=17,
                       reveal_t0=0.15, top=250, size=84, tod=DAY_, bg=("#86644c", "#2f2520"))


def s_every_a(u, t):
    """from her window: he throws, the plane comes straight at us"""
    k_throw = clamp(u / 0.65)
    rel = 0.65 * 0.55
    hand = PP.pov_point(PP.FACE[0] + 40, PP.FACE[1] - 10, 0.35)
    planes = []
    if u > rel:
        v = clamp((u - rel) / 0.85)
        x = lerp(hand[0], 820, ease_in(v))
        y = lerp(hand[1], 1350, ease_in(v)) - 120 * math.sin(math.pi * v)
        planes.append((dict(x=x, y=y, s=lerp(24, 640, ease_in(v) ** 1.6), fwd=(0.25, -1, 0.1), roll=8), None))
    return pov(tod=DAY_, era=YOUNG, push=0.35, open=1.0, jar_n=4,
               tom=tom(0.0, arms="throw", k=k_throw, smile=0.6, holding=_plane_in_hand), planes=planes, sun=None)


def s_every_b(u, t):
    k = (t - C["every_b"]) / (C["worst"] - C["every_b"])
    pl = fly(clamp(k * 1.1), HIS_HAND, HER_SILL, arc=-200, s0=100, s1=90)
    return corner(tod=DAY_, era=YOUNG, cam=track_cam(pl, lerp(1.3, 1.4, k), 0.35),
                  rose=rose(0.0, arms="wave", smile=0.6), tom=tom(0.0, arms="rest", smile=0.6),
                  planes=[(pl, 1.0)] if k < 0.9 else [])


def s_worst(u, t):
    tap = C["tap2"] - C["worst"]
    gx, gy = 700, 1290
    planes = []
    if u < tap:
        k = clamp((u - (tap - 1.0)) / 1.0)
        if k > 0:
            planes.append((dict(x=lerp(1450, gx, k), y=lerp(1050, gy, ease_in(k)), s=lerp(110, 72, k),
                                fwd=(-1, 0.5 * (1 - k), -0.15), roll=-6), 1.0))
    else:
        k = clamp((u - tap) / 0.45)
        planes.append((dict(x=gx + 14 * k, y=lerp(gy, 1402, ease_in(k)), s=72, fwd=(-0.9, 0.2, -0.05),
                            roll=lerp(-6, 16, k)), 1.0))
    looked = ramp(u, tap + 0.5, tap + 0.9)
    who = rose(0.0, arms="rest", lookv=lerp(0.65, 0.1, looked), look=lerp(0.1, 0.3, looked), smile=-0.35,
               brow=-0.6, tear=0.4)
    return facade(bld="hers", tod=RAIN, era=YOUNG, cam=face_cam(lerp(4.6, 5.0, u / 3.3), 30), who=who, open=0.0,
                  drops=1.0, rain=0.75, planes=planes, ground=False, wet=1.0)


def s_sad(u, t):
    return note_insert(u, t, ["You look", "sad today."], tod=RAIN, bg=("#55606c", "#1d2229"), wet=0.6,
                       reveal_cps=18, reveal_t0=0.1, top=300, size=96, rain=0.5)


def s_next(u, t):
    """from inside, through her closed, wet window: another plane comes at the glass"""
    d = C["smile"] - C["nxt"]
    k = clamp(u / (d - 0.15))
    hand = PP.pov_point(PP.FACE[0] + 40, PP.FACE[1] + 10, 0.25)
    x = lerp(hand[0], 560, ease_in(k))
    y = lerp(hand[1], 1080, ease_in(k)) - 90 * math.sin(math.pi * k)
    pl = dict(x=x, y=y, s=lerp(22, 360, ease_in(k) ** 1.5), fwd=(0.1, -1, 0.15), roll=-6)
    return pov(tod=RAIN, era=YOUNG, push=0.25, open=0.0, drops=1.0, jar_n=9, rain=0.7,
               tom=tom(0.0, arms="rest", smile=0.2, look=0.0), planes=[(pl, 1.0)], far_blur=2.0, season="rain")


def s_smile(u, t):
    return note_insert(u, t, ["Smile", "for me"], doodle="smile", tod=RAIN, bg=("#5d6672", "#23272e"), wet=0.4,
                       reveal_cps=14, reveal_t0=0.1, top=300, size=110, rain=0.3)


def s_did(u, t):
    d = C["rain"] - C["did"]
    k = u / d
    sm = ease_io(ramp(t, at("did") - 0.35, at("did") + 0.2))
    return facade(bld="hers", tod=(RAIN, DAY_, ease_io(k)), era=YOUNG, cam=face_cam(lerp(5.6, 5.2, k), 40),
                  who=rose(0.0, arms="sill", smile=lerp(-0.2, 0.95, sm), tear=0.6 * (1 - 0.5 * sm), look=0.5,
                           lookv=-0.05, blush=0.5 * sm), open=ease_io(clamp(k * 2.5)), drops=1 - k,
                  rain=lerp(0.6, 0.05, k), ground=False)


# =================================================================== seasons
def montage_corner(k, tod, season="summer", era=YOUNG, snow=0.0, rain=0.0, leaves=0.0, zoom=1.15, u0=0.15,
                   u1=0.95, who=True, **kw):
    pl = fly(lerp(u0, u1, k), HIS_HAND, HER_SILL, arc=-200, s0=100, s1=90)
    st = corner(tod=tod, era=era, season=season, snow=snow, snowfall=snow, rain=rain, leaves=leaves,
                cam=track_cam(pl, zoom + 0.2 + 0.05 * k, 0.3), planes=[(pl, 1.0)],
                rose=rose(0.0, arms="sill", smile=0.5) if who else None,
                tom=tom(0.0, arms="rest", smile=0.5) if who else None, washing=rain == 0 and snow == 0,
                drops=rain)
    st.update(kw)
    return st


def s_rain(u, t):
    k = u / (C["snow"] - C["rain"])
    return montage_corner(k, RAIN, season="rain", rain=0.8, who=False, open_rose=0.0, open_tom=0.0)


def s_snow(u, t):
    k = u / (C["bday"] - C["snow"])
    return montage_corner(k, SNOW, season="winter", snow=1.0, who=False, open_rose=0.0, open_tom=0.0)


def s_bday(u, t):
    return note_insert(u, t, ["Happy birthday,", "Rose!"], doodle="cake", tod=DAY_, bg=("#9a6a52", "#3a2620"),
                       reveal_cps=34, reveal_t0=0.05, unfold_t=0.25, top=280, size=92, sign="T.")


def s_bad(u, t):
    """a bad day: her window shut, the lamp on, a plane waiting on the sill"""
    pl = dict(x=860, y=1400, s=72, fwd=(-0.9, 0.2, -0.02), roll=16)
    return facade(bld="hers", tod=("autumn", "dusk", 0.6), era=YOUNG, cam=face_cam(lerp(2.8, 3.1, u), 10, 40),
                  who=None, open=0.0, curtain=0.85, lamp=1.0, planes=[(pl, 1.0)], leaves=0.9, ground=False,
                  season="autumn")


SINGLE = [  # (tod, season, snow, rain, leaves)
    (DAWN, "summer", 0, 0, 0), (SNOW, "winter", 1.0, 0, 0), ("autumn", "autumn", 0, 0, 0.8),
    (DAY_, "spring", 0, 0, 0), (RAIN, "rain", 0, 0.7, 0),
]


def s_single(u, t):
    d = C["aplane"] - C["single"]
    n = len(SINGLE)
    i = min(n - 1, int(u / d * n))
    k = (u / d * n) - i
    tod, season, snow, rain, leaves = SINGLE[i]
    return montage_corner(k, tod, season=season, snow=snow, rain=rain, leaves=leaves, who=False,
                          zoom=1.1 + 0.08 * (i % 2), u0=0.2 + 0.1 * i % 0.3, u1=0.75 + 0.1 * (i % 2),
                          open_rose=1.0 if not (snow or rain) else 0.0, open_tom=1.0 if not (snow or rain) else 0.0)


def s_aplane(u, t):
    """one plane, gliding slowly across a dawn sky"""
    d = C["nothing"] - C["aplane"]
    k = u / d

    def item(cv, tt):
        PP.draw_plane(cv, lerp(900, 260, k), 900 + 60 * math.sin(k * 3.0), 520,
                      fwd=(-1, -0.25, 0.05 * math.sin(k * 6)), roll=-10 + 12 * math.sin(k * 4))

    def bg(cv, tt):
        P = PP.palette(DAWN)
        P.update(sky_top="#b4585a", sky_bot="#f6b77c")
        PP.sky(cv, P, tt * 3, rect=(0, 0, 1080, 1920), sun=(300, 1250, 70, "#ffe0a8"), clouds=1.0, seed=3)
    return insert(tod=DAWN, items=[item], bg=("#b4585a", "#f6b77c"), bokeh=10, seed=11, bg_fn=bg, bg_blur=3)


# =================================================================== nothing
def s_nothing(u, t):
    k = u / (C["waited"] - C["nothing"])
    return pov(tod=DAWN, era=NOW, push=lerp(0.25, 0.5, ease_io(k)), open=1.0, jar_n=22, tom=None, dark_tom=True,
               sun=(860, 300, 40, "#ffd59a"), sill_props=["plant", "jar"])


def s_waited(u, t):
    d = C["sunset"] - C["waited"]
    k = u / d
    if k < 0.5:
        tod = (DAWN, DAY_, ease_io(k * 2))
    else:
        tod = (DAY_, SUNSET, ease_io(k * 2 - 1))
    sx = lerp(200, 900, k)
    sy = 600 - 380 * math.sin(math.pi * k)
    return pov(tod=tod, era=NOW, push=0.5, open=1.0, jar_n=22, tom=None, dark_tom=True, tw=t * 14,
               sun=(sx, sy, 40, "#ffe3b0"), sill_props=["plant", "jar"])


def s_sunset(u, t):
    d = C["shaking"] - C["sunset"]
    k = u / d
    out = 0.45
    planes = []
    hand = PP.pov_point(PP.FACE[0] + 10, PP.FACE[1] + 40, 0.5)
    if k > out:
        v = (k - out) / (1 - out)
        x = lerp(hand[0], 380, ease_in(v)) + 70 * math.sin(v * 9) * (1 - v)
        y = lerp(hand[1], 1300, ease_in(v)) - 140 * math.sin(math.pi * v) + 40 * math.sin(v * 13)
        planes.append((dict(x=x, y=y, s=lerp(26, 560, ease_in(v) ** 1.7), fwd=(-0.2, -1, 0.1 * math.sin(v * 11)),
                            roll=22 * math.sin(v * 10)), None))
    return pov(tod=SUNSET, era=NOW, push=0.5, open=1.0, jar_n=22, tom=None, dark_tom=False, open_tom=1.0,
               lamp_his=1.0, sun=(250, 520, 60, "#ffb070"), planes=planes, sill_props=["plant", "jar"])


OLD_SLEEVE = ("#ad4c50", "#86383c")
SORRY = ["Sorry I'm late.", "My hands aren't", "what they used", "to be."]


def s_shaking(u, t):
    return note_insert(u, t, SORRY, P=PP._pal("rose", 1.0), age=1.0, tod=SUNSET, bg=("#c2553f", "#3a1d1c"),
                       shaky=1.0, reveal_cps=26, reveal_t0=0.55, top=230, size=78, sleeve=OLD_SLEEVE)


def s_sorry(u, t):
    u2 = u + (C["sorry"] - C["shaking"])
    k = u / (C["eighteen"] - C["sorry"])
    cam = cam_lerp((540, 930, 1.0), (640, 1180, 1.55), ease_io(clamp(k * 1.1)))
    return note_insert(u2, t, SORRY, P=PP._pal("rose", 1.0), age=1.0, tod=SUNSET, bg=("#c2553f", "#3a1d1c"),
                       shaky=1.0, reveal_cps=26, reveal_t0=0.55, top=230, size=78, sleeve=OLD_SLEEVE, cam=cam)


# =================================================================== twist
def s_eighteen(u, t):
    d = C["eighty"] - C["eighteen"]
    if u < d * 0.5:
        return facade(bld="hers", tod=DAWN, era=YOUNG, cam=face_cam(5.4, 40), open=1.0, grade="memory",
                      who=rose(0.0, arms="wave", smile=0.85, look=0.3), ground=False)
    return facade(bld="his", tod=DAWN, era=YOUNG, cam=face_cam(5.4, 40), open=1.0, grade="memory",
                  who=tom(0.0, arms="wave", smile=0.85, look=-0.3), ground=False)


def s_eighty(u, t):
    pull = ease_io(ramp(t, at("now") - 0.05, C["married"] - 0.05))
    cam = cam_lerp((PP.FACE[0], PP.FACE[1] + 40, 5.4), (760, 1540, 0.58), pull)
    return facade(bld="hers", tod=DAWN, era=NOW, cam=cam, open=1.0,
                  who=rose(1.0, arms="wave", smile=0.85, look=0.3, tear=0.35), walk=1.0,
                  chair_x=PP.HERO[0] - 200 + 60 * u, care=True)


def s_married(u, t):
    k = u / (C["never"] - C["married"])

    def item(cv, tt):
        PP.photo_frame(cv, 540, 900, 2.05, rot=-4)
    return insert(tod=DAWN, items=[item], bg=("#c9a27a", "#5a4030"), bokeh=16, seed=5,
                  cam=WD.Camera(540, 920, lerp(1.0, 1.12, k)))


def s_never(u, t):
    k = u / (C["again"] - C["never"])
    return facade(bld="his", tod=DAWN, era=NOW, cam=face_cam(lerp(5.0, 5.5, k), 40), open=1.0,
                  who=tom(1.0, arms="wave", smile=0.9, look=-0.3), ground=False)


def s_again(u, t):
    k = (t - C["again"]) / (C["justlike"] - C["again"])
    return corner(tod=DAWN, era=NOW, season="autumn", cam=wide_cam(lerp(1.35, 1.12, ease_io(k)), 540, 1080),
                  rose=rose(1.0, arms="wave", smile=0.8), tom=tom(1.0, arms="wave", smile=0.8),
                  sun=(540, 470, 36, "#ffd59a"), leaves=0.3, chair_x=760 - 40 * k, walk=1.0)


def s_justlike(u, t):
    k = (t - C["justlike"]) / (C["sends"] - C["justlike"])
    return corner(tod=DAWN, era=YOUNG, season="summer", cam=wide_cam(lerp(1.12, 1.05, k), 540, 1080),
                  rose=rose(0.0, arms="wave", smile=0.8), tom=tom(0.0, arms="wave", smile=0.8),
                  sun=(540, 470, 36, "#ffd59a"), grade="memory")


def s_sends(u, t):
    rel = C["release_t"] - C["sends"]
    kt = clamp((u - rel + 0.33) / 0.6)       # the throw releases at k = 0.55, i.e. at `rel`
    planes = []
    hand = (PP.FACE[0] + 30, PP.FACE[1] + 15)
    if u > rel:
        v = clamp((u - rel) / 1.6)
        planes.append((dict(x=lerp(hand[0], hand[0] - 520, ease_in(v)), y=lerp(hand[1], hand[1] - 80, v)
                            - 40 * math.sin(math.pi * v), s=lerp(34, 140, ease_in(v)),
                            fwd=(-1, -0.6, 0.1), roll=-10), 1.0))
    who = tom(1.0, arms="throw" if u > rel - 0.4 else "hold", k=kt, smile=0.75, look=-0.2,
              holding=_plane_in_hand if kt < 0.55 else None)
    return facade(bld="his", tod=DAWN, era=NOW, cam=face_cam(lerp(4.4, 4.0, u / 3), 30, -40), open=1.0, who=who,
                  planes=planes, ground=False)


def _plane_in_hand(cv, x, y):
    """a folded plane held in the hand (called by the bust code, facade units)"""
    PP.draw_plane(cv, x, y - 6, 34, fwd=(-1, -0.4, 0.1), roll=-10)


def s_andevery(u, t):
    d = C["sendback"] - C["andevery"]
    return fold_insert(u, t, lerp(0.3, 0.999, clamp(u / (d - 0.05))), age=1.0, tod=DAWN)


def s_sendback(u, t):
    rel = C["release_r"] - C["sendback"]
    kt = clamp((u - rel + 0.33) / 0.6)
    planes = []
    hand = (PP.FACE[0] + 30, PP.FACE[1] + 15)
    if u > rel:
        v = clamp((u - rel) / 1.6)
        planes.append((dict(x=lerp(hand[0], hand[0] + 560, ease_in(v)), y=lerp(hand[1], hand[1] - 90, v)
                            - 50 * math.sin(math.pi * v), s=lerp(34, 150, ease_in(v)),
                            fwd=(1, -0.6, 0.12), roll=10), 1.0))
    who = rose(1.0, arms="throw" if u > rel - 0.4 else "hold", k=kt, smile=0.7, look=0.4,
               holding=_plane_in_hand if kt < 0.55 else None)
    return facade(bld="hers", tod=DAWN, era=NOW, cam=face_cam(lerp(4.4, 4.0, u / 2.5), 30, 40), open=1.0, who=who,
                  planes=planes, ground=False)


def s_took(u, t):
    d = C["makeit"] - C["took"]
    k = u / d
    pl = fly(lerp(0.05, 0.8, k), HER_HAND, HIS_SILL, arc=-230, s0=90, s1=100)
    return corner(tod=DAWN, era=NOW, season="autumn", cam=track_cam(pl, lerp(1.5, 1.7, k), 0.55),
                  rose=rose(1.0, arms="sill", smile=0.8), tom=tom(1.0, arms="catch", k=0.3, smile=0.7),
                  planes=[(pl, 1.0)], sun=(540, 470, 36, "#ffd59a"), leaves=0.25, care=True, walk=1.0)


def s_makeit(u, t):
    arr = C["arrive"] - C["makeit"]
    kc = ease_io(ramp(u, arr - 0.5, arr + 0.1))
    hand = (PP.FACE[0] + 56, PP.FACE[1] - 5)
    planes = []
    if u < arr:
        v = clamp(u / arr)
        planes.append((dict(x=lerp(hand[0] - 420, hand[0], ease_out(v)), y=lerp(hand[1] - 60, hand[1], v)
                            - 30 * math.sin(math.pi * v), s=lerp(70, 36, v), fwd=(1, 0.5, -0.05), roll=8), 1.0))
    who = tom(1.0, arms="catch", k=kc, smile=lerp(0.5, 1.0, ramp(u, arr, arr + 0.4)), look=lerp(-0.6, -0.2, kc),
              holding=_plane_in_hand_caught if u >= arr else None)
    return facade(bld="his", tod=DAWN, era=NOW, cam=face_cam(lerp(4.3, 4.6, u / 2), 20, 30), open=1.0, who=who,
                  planes=planes, ground=False)


def _plane_in_hand_caught(cv, x, y):
    PP.draw_plane(cv, x - 4, y - 10, 34, fwd=(1, 0.3, 0.05), roll=10)


def s_last(u, t):
    return facade(bld="hers", tod=DAWN, era=NOW, cam=face_cam(lerp(5.0, 5.3, u), 40), open=1.0,
                  who=rose(1.0, arms="sill", smile=1.0, look=0.5, blush=0.4), ground=False)


def s_end(u, t):
    k = u / (DURATION - C["endcard"])
    pl = fly(clamp(k * 0.9 + 0.05), HIS_HAND, HER_SILL, arc=-200, s0=100, s1=90)
    st = corner(tod=DAWN, era=NOW, season="autumn", cam=wide_cam(lerp(1.2, 1.0, ease_out(k)), 540, 1000),
                rose=rose(1.0, arms="sill", smile=0.8), tom=tom(1.0, arms="wave", smile=0.8),
                planes=[(pl, 1.0)] if k < 0.95 else [], sun=(540, 470, 36, "#ffd59a"), leaves=0.25)
    st["darken"] = lerp(1.0, 0.55, ease_io(clamp(u / 0.8)))
    return st


# =================================================================== overlays
WHITE, YELLOW, RED = (255, 255, 255), (255, 214, 77), (255, 92, 80)


def day_stamp(t0, t1, n, col=YELLOW, cy=300, size=96, anim="stamp"):
    return dict(t0=t0, t1=t1, anim=anim, out=0.2,
                item=dict(font=E.F_XBOLD, size=size, text=f"DAY {n:,}", cx=W2, cy=cy, stroke=7, fill=col))


def day_roll(t0, t1, n0, n1, ease=smooth, cy=300, size=96, col=YELLOW):
    out = []
    fps = 30
    steps = max(1, int(round((t1 - t0) * fps)))
    last = None
    for i in range(steps):
        ta = t0 + i / fps
        n = int(round(lerp(n0, n1, ease(i / max(1, steps - 1)))))
        if out and n == last:
            out[-1]["t1"] = ta + 1 / fps
            continue
        out.append(dict(t0=ta, t1=ta + 1 / fps, anim="cut", out=0.01,
                        item=dict(font=E.F_XBOLD, size=size, text=f"DAY {n:,}", cx=W2, cy=cy, stroke=7, fill=col)))
        last = n
    return out


def build():
    S = T.ToonShot
    c = C
    shots = [
        S(0.0, c["wide"], h_chase, "hook: chase"),
        S(c["wide"], c["catch"], h_wide, "hook: across the yard"),
        S(c["catch"], c["first"], h_catch, "hook: an old hand catches it"),
        S(c["first"], c["note1"], s_first, "day 1: tap on the glass"),
        S(c["note1"], c["pov"], s_note1, "Good morning"),
        S(c["pov"], c["name"], s_pov, "third floor"),
        S(c["name"], c["fold"], s_name, "didn't know his name"),
        S(c["fold"], c["fail"], s_fold, "folding one back"),
        S(c["fail"], c["note2"], s_fail, "it didn't make it"),
        S(c["note2"], c["every"], s_note2, "sharper wings"),
        S(c["every"], c["every_b"], s_every_a, "every morning: he throws"),
        S(c["every_b"], c["worst"], s_every_b, "another plane"),
        S(c["worst"], c["sad"], s_worst, "worst day"),
        S(c["sad"], c["nxt"], s_sad, "you look sad today"),
        S(c["nxt"], c["smile"], s_next, "the next one"),
        S(c["smile"], c["did"], s_smile, "smile for me"),
        S(c["did"], c["rain"], s_did, "so I did"),
        S(c["rain"], c["snow"], s_rain, "rain"),
        S(c["snow"], c["bday"], s_snow, "snow"),
        S(c["bday"], c["bad"], s_bday, "birthdays"),
        S(c["bad"], c["single"], s_bad, "bad days"),
        S(c["single"], c["aplane"], s_single, "every single morning"),
        S(c["aplane"], c["nothing"], s_aplane, "a plane"),
        S(c["nothing"], c["waited"], s_nothing, "DAY 22,645: nothing"),
        S(c["waited"], c["sunset"], s_waited, "waited all day"),
        S(c["sunset"], c["shaking"], s_sunset, "at sunset"),
        S(c["shaking"], c["sorry"], s_shaking, "the writing was shaking"),
        S(c["sorry"], c["eighteen"], s_sorry, "sorry I'm late"),
        S(c["eighteen"], c["eighty"], s_eighteen, "we were eighteen"),
        S(c["eighty"], c["married"], s_eighty, "we're eighty now"),
        S(c["married"], c["never"], s_married, "married 59 years"),
        S(c["never"], c["again"], s_never, "never missed a morning"),
        S(c["again"], c["justlike"], s_again, "across a courtyard again"),
        S(c["justlike"], c["sends"], s_justlike, "just like at eighteen"),
        S(c["sends"], c["andevery"], s_sends, "he still sends one"),
        S(c["andevery"], c["sendback"], s_andevery, "and every morning"),
        S(c["sendback"], c["took"], s_sendback, "I send one back"),
        S(c["took"], c["makeit"], s_took, "sixty-two years"),
        S(c["makeit"], c["last"], s_makeit, "mine make it now"),
        S(c["last"], c["endcard"], s_last, "her smile"),
        S(c["endcard"], DURATION, s_end, "end card"),
    ]
    hook = dict(t1=c["first"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=70, spans=[("He sent me a paper plane", WHITE)], cx=W2, cy=330,
                               stroke=7)),
        dict(t=at("every morning") - 0.05, item=dict(font=E.F_XBOLD, size=70, spans=[("every morning…", WHITE)],
                                                     cx=W2, cy=420, stroke=7)),
        dict(t=at("for sixty-two") + 0.05, item=dict(font=E.F_XBOLD, size=92, spans=[("…for 62 YEARS", YELLOW)],
                                                     cx=W2, cy=540, stroke=8, emoji=("\u2708", 84))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["first"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE PAPER PLANES",
                                                          cx=W2, cy=196, stroke=4, fill=WHITE)),
        day_stamp(c["hit"] + 0.15, c["note1"] + 0.6, 1),
        day_stamp(c["note2"] + 0.1, c["every"] + 0.1, 2),
        *day_roll(c["every_b"] + 0.05, c["worst"], 3, 140),
        day_stamp(c["worst"] + 0.1, c["sad"], 211, size=80),
        day_stamp(c["rain"] + 0.02, c["snow"], 389, size=80, anim="cut"),
        day_stamp(c["snow"], c["bday"], 1288, size=80, anim="cut"),
        day_stamp(c["bday"], c["bad"], 2191, size=80, anim="cut"),
        day_stamp(c["bad"], c["single"], 5117, size=80, anim="cut"),
        *day_roll(c["single"], c["nothing"] - 0.25, 5118, 22644, ease=lambda x: ease_out(x) ** 0.8, size=80),
        day_stamp(at("Then one morning") + 0.05, c["waited"] + 0.2, 22645, col=RED, size=100),
        dict(t0=at("now") + 0.55, t1=c["married"] + 0.2, anim="pop", out=0.25,
             item=dict(font=E.F_XBOLD, size=64, text="Same window. 62 years later.", cx=W2, cy=300, stroke=6,
                       fill=YELLOW)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=104, text="The Paper Planes", cx=W2, cy=700, stroke=8,
                                   fill=YELLOW)),
        dict(t=t0 + 0.55, item=dict(font=E.F_XBOLD, size=96, text="", cx=W2, cy=830, stroke=0, fill=WHITE,
                                    emoji=("\u2708", 110))),
        dict(t=t0 + 1.3, item=dict(font=E.F_XBOLD, size=56, text="Send this to someone", cx=W2, cy=1000, stroke=5,
                                   fill=WHITE)),
        dict(t=t0 + 1.45, item=dict(font=E.F_XBOLD, size=56, text="you'd fold one for", cx=W2, cy=1074, stroke=5,
                                    fill=WHITE, emoji=("\U0001F49B", 52))),
    ])
    mute = [(0.0, c["first"]), (c["note1"], c["pov"]), (c["note2"], c["every"]), (c["sad"], c["nxt"]), (c["smile"], c["did"]),
            (c["bday"], c["bad"]), (c["shaking"], c["eighteen"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays, caption_mute=mute)
