"""The Secret Santa: a one-off 2D animated short in the style of The Umbrella
Girl, The Paper Planes, The First Date, The Lost Ring, The Snow Heart, The Last
Bus, The Night Shift Notes, The Rival, The Red Thread, Grandpa's Library Book,
The Time Capsule and The Wrong Number.

Every frame is drawn in code (tools/toon_santa.py, on top of the renderer and
the faces and hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Clara, 27, third floor, the desk under the air vent)
  HOOK      five perfect presents lined up on her desk, each with a little gold
            star.  Then the Santa hat, two hands under the table, a swap: the
            slip that goes into the mustard sleeve says CLARA.  It was never luck.
  YEARS     every December the office draws names from a Santa hat.  Year one: a
            cactus ("Even YOU can't kill this one") -- her dead plants on the
            sill.  Year two: fingerless gloves -- her desk is under the vent.
            Year three: a mug with her name spelled right (KLARA, CLAIRE, KIARA,
            crossed out).  Year four: the song she always hums, on vinyl.  Year
            five: a snow globe of the office with her desk lamp on.  Every card
            signed with a little star.
  ASKING    Linda drew her in year one; Owen begged to swap.  Owen?  The quiet
            one from IT (he ducks behind his monitor).  Mark: he fixed my printer
            for it.  Priya: he gave me his parking spot.  Gary: he fixed my
            laptop, twice.  Jess: he bought my whole team donuts.
  TWIST     five years, he swapped papers every single year, just to draw her
            name.  Every ticket she filed, it was him at her desk: he saw the
            dead plants, the cold vent, heard the humming.  His monitor is
            framed in sticky notes: GIFT IDEAS.
  ENDING    this year she skips the hat and walks over to IT with a slip of her
            own: her name, and a little star.  He'd already wrapped year six.

Hidden clues, for rewatchers
  * the hook: the sleeve that takes the CLARA slip is mustard -- Owen's
    cardigan; the tree in the corner has a gold star on top
  * his badge has a little gold star sticker on it from the first shot; a jar
    of the same stickers stands on his desk; there's one on Gary's laptop
  * in the draw he's the one at the edge, looking at her, not at the hat
  * when she hums, he slows down walking past her desk
  * in the snow globe and in the night shot of the building TWO windows are
    lit on the third floor: her lamp, and the blue of the IT room
  * the yellow note on the IT door: "knock anytime :)"
"""
import json
import math
import os
import re
import sys

import engine as E
import toon as T
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, lerp, smooth

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import toon_santa as SS  # noqa: E402

R_ = SS.R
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


NUM = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6"}


def _display_words():
    """the captions: years as figures ("Year 1:", "Three." -> "3."), but "this one." stays"""
    out = []
    for i, (w, a, b) in enumerate(WORDS):
        key = re.sub(r"[^a-z]", "", w.lower())
        prev = _NW[i - 1] if i else ""
        if key in NUM and not (key == "one" and prev == "this"):
            out.append((re.sub(key, NUM[key], w, flags=re.I), a, b))
        else:
            out.append((w, a, b))
    return out


CAP_WORDS = _display_words()

CUT = 0.10
C = dict(
    swap=at("and it was never") - 0.12,
    draw=at("Every December,") - CUT,
    y1=at("Year one:") - CUT,
    card1=at("Even you") - 0.25,
    y2=at("Year two:") - CUT,
    vent=at("My desk is") - CUT,
    y3=at("Year three:") - CUT,
    y4=at("Year four:") - CUT,
    vinyl=at("on vinyl.") - 0.45,
    y5=at("Year five:") - CUT,
    lamp=at("with my desk lamp") - CUT,
    cards=at("Every card") - CUT,
    know=at("I had to know.") - CUT,
    linda=at("Year one, I drew") - CUT,
    beg=at("Owen begged") - CUT,
    owen_q=at("Owen?", 1) - CUT,
    it=at("The quiet guy") - CUT,
    mark=at("Year two.", 1) - CUT,
    mark_fb=at("He fixed my printer") - CUT,
    priya=at("Three.", 1) - CUT,
    spot=at("He gave me his") - CUT,
    gary=at("Four.", 1) - CUT,
    jess=at("Five?", 2) - CUT,
    five=at("Five years...", 1) - CUT,
    swapped=at("he swapped papers") - CUT,
    myname=at("just to draw my name.") - CUT,
    broke=at("Every time my computer") - CUT,
    plants=at("The dead plants.") - CUT,
    everything=at("He noticed everything.") - CUT,
    skip=at("So this year,") - CUT,
    walk=at("I walked over") - CUT,
    give=at("My name...", 2) - CUT,
    six=at("He'd already wrapped") - CUT,
)
C["endcard"] = end("year six.") + 0.4
DURATION = round(C["endcard"] + 3.4, 2)
C["duration"] = DURATION
C["lid1"] = at("a cactus.") - 0.05                # the reveals
C["lid2"] = at("gloves.") - 0.08
C["lid3"] = at("spelled right.") - 0.1
C["lid4"] = at("on vinyl.") - 0.1
C["lid5"] = at("a snow globe") - 0.05
C["withc"] = at("with a C.") + 0.05
C["x1"], C["x2"], C["x3"] = at("Year three:") + 0.35, at("a mug") + 0.05, at("my name spelled") + 0.0
C["hum"] = at("the song I always") + 0.1
C["shake"] = at("of our office...") - 0.2
C["duck"] = end("from IT?") - 0.2                 # he ducks behind his monitor
C["twice"] = at("Twice.")
C["gloves_on"] = at("under the air vent.") + 0.2
C["star_last"] = at("little star.") - 0.1
C["n1"], C["n2"], C["n3"] = at("The dead plants."), at("The cold vent."), at("The humming.")
C["pass"] = at("the song I always") - 0.05        # Owen walks past her desk
C["star2"] = at("and a little star.") + 0.25
C["drawer"] = at("wrapped") - 0.1
C["lookup"] = at("The quiet guy") + 0.35
CUES = C                                           # the name the music and mix scripts look for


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


def cam_lerp(a, b, k, rot=0.0, par=1.0):
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z, k=par, rot=rot)


def move(a, b, t0, t1, t, par=0.6):
    return cam_lerp(a, b, ease_io(ramp(t, t0, t1)), par=par)


def cam_path(keys, t, par=0.6):
    if t <= keys[0][0]:
        return WD.Camera(*keys[0][1], k=par)
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return cam_lerp(a, b, ease_io((t - t0) / max(1e-6, t1 - t0)), par=par)
    return WD.Camera(*keys[-1][1], k=par)


def shake(cam, t, amt):
    return WD.Camera(cam.cx + amt * math.sin(t * 37.0), cam.cy + amt * math.sin(t * 29.0 + 1.0), cam.zoom, k=cam.k,
                     rot=cam.rot)


def hit(t, t0, amt=14.0, d=0.35):
    if t < t0:
        return 0.0
    return amt * math.exp(-(t - t0) / d * 3.0)


def flash(t, t0, d=0.18, a=0.8):
    if t < t0 or t > t0 + d:
        return 0.0
    return a * (1 - (t - t0) / d) ** 2


def keyed(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return lerp(v0, v1, (t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]


def talk(t, t0, t1, rate=9.0, amt=0.4):
    """a mouth flapping while a line is spoken"""
    if t < t0 or t > t1:
        return 0.0
    return amt * abs(math.sin((t - t0) * rate)) * (0.6 + 0.4 * math.sin((t - t0) * 3.1) ** 2)


def chip(text_fn, y=230, a_fn=None, col="#ffe8b0", edge="#d8b45a", size=50):
    """a dark rounded chip at the top (YEAR 1...)"""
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


def year_chip(n, t0, t1, extra=""):
    return chip(lambda tt: "YEAR %d%s" % (n, extra), a_fn=lambda tt: bump(tt, t0, t0 + 0.15, t1 - 0.12, t1))


def star_row(t_fill, t0, t1, y=360):
    """five star slots across the top; one fills at each 'Year N'"""
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        for i in range(5):
            x = W2 + (i - 2) * 92
            k = ease_out(ramp(t, t_fill[i], t_fill[i] + 0.25)) if i < len(t_fill) else 0.0
            SS.star(cv, x, y, 36, "#0a0c18", a=0.55 * a)
            cv.drawPath(SS.B.star_path(x, y, 36, inner=0.48), SS.stroke("#d8b45a", 3, a=0.8 * a))
            if k > 0:
                SS.star(cv, x, y, 36 * lerp(1.6, 1.0, k), SS.GOLD, a=a * k, glow=0.6 * k)
    return fn


def owen_row(t_flip, t0, t1, y=360):
    """five slips across the top: a ? each, flipping to Owen as each colleague owns up"""
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        for i in range(5):
            x = W2 + (i - 2) * 112
            k = ramp(t, t_flip[i], t_flip[i] + 0.3) if i < len(t_flip) else 0.0
            sx = abs(math.cos(math.pi * k))
            with SS.Xf(cv, x, y, sx=max(0.05, sx), sy=1.0):
                cv.drawPath(SS.rrect(-46, -46, 92, 92, 18), SS.fill("#0a0c18", 0.7 * a))
                cv.drawPath(SS.rrect(-46, -46, 92, 92, 18), SS.stroke("#d8b45a", 3, a=0.8 * a))
                if k < 0.5:
                    SS.text(cv, "?", 0, 20, SS.F_XBOLD, 60, "#ffe8b0", a=a)
                else:
                    SS.owen_icon(cv, 0, 0, 36, a=a)
            SS.text(cv, "Y%d" % (i + 1), x, y + 80, SS.F_XBOLD, 28, "#ffe8b0", a=a)
    return fn


def label(text_, x_fn, y_fn, t0, t1, col="#ffe8b0", size=44, arrow="down"):
    """a floating name tag with a little arrow, pointing at someone"""
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        x, y = x_fn(t), y_fn(t) + (1 - ease_out(ramp(t, t0, t0 + 0.3))) * 30
        w = SS.rich_width(text_, size, SS.F_XBOLD) + 60
        cv.drawPath(SS.rrect(x - w / 2, y - 40, w, 80, 40), SS.fill("#0a0c18", 0.75 * a))
        cv.drawPath(SS.rrect(x - w / 2, y - 40, w, 80, 40), SS.stroke("#d8b45a", 3, a=0.85 * a))
        SS.rich(cv, text_, x - w / 2 + 30, y + 15, size, col, SS.F_XBOLD, a=a)
        if arrow == "down":
            cv.drawPath(SS.poly([(x - 16, y + 40), (x + 16, y + 40), (x, y + 64)]), SS.fill("#0a0c18", 0.75 * a))
    return fn


def office(t, hud=None, **kw):
    st = dict(tod="dusk")
    st.update(kw)
    return base(SS.render_office, hud=hud, **st)


def table(t, hud=None, **kw):
    st = dict(bg="warm")
    st.update(kw)
    return base(SS.render_table, hud=hud, **st)


def ext(t, hud=None, **kw):
    return base(SS.render_ext, hud=hud, **kw)


ALL_GIFTS = ("cactus", "gloves", "mug", "vinyl", "globe")


def clara(**kw):
    d = dict(who="clara", x=SS.CLARA_X, seated=True, y=SS.SEAT_Y, s=SS.SEAT_S, z=1590, arms="type", typing=0.0,
             smile=0.3)
    d.update(kw)
    return d


def owen(**kw):
    d = dict(who="owen", x=SS.OWEN_X, seated=True, y=SS.SEAT_Y, s=SS.SEAT_S, inside=True, arms="type", smile=0.2,
             look=-0.4)
    d.update(kw)
    return d


def stand(who, x, fy=1720, **kw):
    d = dict(who=who, x=x, fy=fy, s=0.5, z=fy)
    d.update(kw)
    return d


def happy(t, ph=0.0):
    return dict(bounce=-3 * abs(math.sin((t + ph) * 10)), eyes_closed=0.75, smile=1.0,
                mouth=0.35 + 0.2 * abs(math.sin((t + ph) * 10)))


DESK_CAM = (40, 1120, 1.35)


# ================================================================= the hook
HOOK_GIFTS = [  # (kind, x, y, s) on the hook's desk top
    ("vinyl", 290, 920, 0.9), ("globe", 800, 1060, 0.92), ("cactus", 195, 1560, 1.2), ("mug", 560, 1530, 1.05),
    ("gloves", 885, 1500, 0.72)]


def draw_gift(cv, kind, x, y, s, t, k=1.0):
    if k <= 0:
        return
    if kind == "vinyl":
        SS.vinyl(cv, x, y, s * k, out_k=0.55, spin=t * 2, rot=-6)
    elif kind == "globe":
        SS.snow_globe(cv, x, y, s * k, t=t, shake=0.25, it=1.0)
    elif kind == "cactus":
        SS.cactus(cv, x, y, s * k, t=t)
    elif kind == "mug":
        SS.name_mug(cv, x, y, s * k, steam=1.0, t=t)
    elif kind == "gloves":
        SS.knit_gloves(cv, x, y, s * k, rot=-10)


def h_gifts(u, t):
    cam = move((540, 1000, 1.0), (540, 1060, 1.1), 0.0, C["swap"], t)
    items = []
    for i, (kind, x, y, s) in enumerate(HOOK_GIFTS):
        items.append(lambda cv, tt, kind=kind, x=x, y=y, s=s, i=i: (
            draw_gift(cv, kind, x, y, s, tt),
            SS.star(cv, x + 110 * s, y - 260 * s if kind != "gloves" else y - 170 * s, 26, SS.GOLD,
                    glow=0.5 + 0.5 * math.sin(tt * 3 + i), edge=SS.GOLD_SH)))
    items.append(lambda cv, tt: SS.star_card(cv, 560, 1800, 1.0, rot=-3, lines=[], to=None, sig_k=1.0, glow=1.0,
                                             w=320, h=180))
    items.append(lambda cv, tt: SS.text(cv, "To: Clara", 500, 1790, SS.HAND_OWEN, 50, SS.INK))
    return table(t, cam=cam, table=800, items=items, bloom=0.55, key_k=0.3,
                 hud=[star_row([at("five years") + 0.05 * i for i in range(5)], 0.0, C["swap"], y=455)])


def h_swap(u, t):
    """under the table: two hands, two slips.  The one that goes into the
    mustard sleeve opens: CLARA."""
    t0 = C["swap"]
    k_in = ease_io(ramp(t, t0, t0 + 0.45))
    k_x = ease_io(ramp(t, t0 + 0.45, t0 + 0.8))
    k_out = ease_in(ramp(t, t0 + 1.45, C["draw"] + 0.1))
    lx = lerp(-160, 330, k_in) - 400 * k_out         # her (Linda's) hand, from the left
    ox = lerp(1240, 750, k_in) + 400 * k_out         # his, from the right
    hy = 1180
    pa = (lerp(lx + 130, ox - 130, k_x), hy - 90 - 90 * math.sin(math.pi * k_x))     # Linda's slip -> him
    pb = (lerp(ox - 130, lx + 130, k_x), hy - 40 + 60 * math.sin(math.pi * k_x))     # his -> her
    open_k = ease_out(ramp(t, t0 + 0.85, t0 + 1.2))
    if k_x >= 1:
        pa = (lerp(ox - 130, 540, open_k) + 400 * k_out, hy - 90 - 260 * open_k)
        pb = (lx + 130 - 400 * k_out, hy - 40)
    items = [lambda cv, tt: SS.santa_hat(cv, 540, 1700, 1.5, t=tt, papers=6)]
    fg = [lambda cv, tt: SS.paper_slip(cv, pb[0], pb[1], 0.7, rot=10, name="MARK", open_k=0.0),
          lambda cv, tt: SS.paper_slip(cv, pa[0], pa[1], lerp(0.7, 1.45, open_k), rot=lerp(-12, -4, open_k),
                                       name="CLARA", open_k=open_k, glow=open_k)]
    hands = [dict(who="linda", x=lx, y=hy, rot=100, open_k=0.4, s=1.35),
             dict(who="owen", x=ox, y=hy - 10, rot=-100, open_k=0.4, flip=True, s=1.35)]
    cam = WD.Camera(540, 1060, 1.0 + 0.04 * ramp(t, t0, C["draw"]), k=0.6)
    return table(t, cam=shake(cam, t, hit(t, t0 + 0.8, 8)), table=1400, items=items, hands=hands, fg=fg, bloom=0.5,
                 key_k=0.35, flash=flash(t, t0 + 0.85, 0.12, 0.16))


# ================================================================= every December
def s_draw(u, t):
    cam = move((1150, 1230, 0.9), (1150, 1210, 1.0), C["draw"], C["y1"], t)
    tk = ease_out(ramp(t, at("draws names") - 0.2, at("draws names") + 0.4))
    return office(t, cam=cam, hat_on_table=False, gifts=(),
                  people=[stand("priya", 680, 1760, arms="side", smile=0.5, look=0.4, turn=0.2),
                          stand("mark", 820, 1690, arms="side", smile=0.6, look=0.3),
                          stand("linda", 1180, 1700, arms="hat", k=1.0, smile=0.8, look=-0.4,
                                hat_names=None, mouth=talk(t, C["draw"], C["draw"] + 1.0, amt=0.25)),
                          stand("clara", 980, 1800, arms="paper", k=tk, paper_open=0.0, smile=0.7, look=0.4, turn=0.2,
                                paper_name="", z=1830),
                          stand("jess", 1390, 1770, arms="side", smile=0.7, look=-0.4),
                          stand("gary", 1530, 1690, arms="side", smile=0.5, look=-0.6, turn=-0.2),
                          stand("owen", 1660, 1790, arms="side", look=-1.0, lookv=0.2, turn=-0.3, smile=0.35,
                                blush=0.4, star_glint=0.6)],
                  hud=[chip(lambda tt: "DECEMBER 🎄", a_fn=lambda tt: bump(tt, C["draw"] + 0.1, C["draw"] + 0.3,
                                                                           C["y1"] - 0.15, C["y1"]))])


# ================================================================= the years
def gift_reveal(t, t_lid, year, kind, t_end, cam=None, item_s=1.0, item_y=1300, extra=(), fg=(), hud=None,
                dead=False, hands=True):
    """a present on her desk: the lid pops off at t_lid and the gift rises out of it"""
    col, rib = SS.GIFT_COLS[year]
    k = ease_out(ramp(t, t_lid, t_lid + 0.45))
    lid = ease_out(ramp(t, t_lid - 0.05, t_lid + 0.35))
    box_a = 1.0 - ramp(t, t_lid + 0.3, t_lid + 0.8)
    rise = lerp(1420, item_y, k)
    items = []
    if dead:
        items += [lambda cv, tt: SS.dead_plant(cv, 140, 1180, 0.7, seed=1),
                  lambda cv, tt: SS.dead_plant(cv, 950, 1200, 0.62, seed=2)]
    items += [lambda cv, tt: draw_gift(cv, kind, 540, rise, item_s, tt, k=lerp(0.5, 1.0, k)) if k > 0 else None,
              lambda cv, tt: SS.gift_box(cv, 540, 1500, 1.7 * (1 + 0.04 * math.sin(tt * 30) * bump(tt, t_lid - 0.3,
                                                                                                   t_lid - 0.2, t_lid - 0.1,
                                                                                                   t_lid)),
                                         col, rib, lid=lid, a=box_a, t=tt),
              lambda cv, tt: SS.sparkle_burst(cv, 540, item_y - 100, 420, ramp(tt, t_lid, t_lid + 0.8), n=14)]
    items += list(extra)
    hd = []
    if hands and t < t_lid + 0.15:
        hk = ease_io(ramp(t, t_lid - 0.6, t_lid - 0.15))
        hd = [dict(who="clara", x=lerp(80, 300, hk), y=1400, rot=110, open_k=0.6, s=0.9),
              dict(who="clara", x=lerp(1000, 780, hk), y=1400, rot=-110, open_k=0.6, flip=True, s=0.9)]
    cam = cam or WD.Camera(540, 1100, 1.0 + 0.05 * ramp(t, t_lid - 1.0, t_end), k=0.6)
    return table(t, cam=shake(cam, t, hit(t, t_lid, 9)), table=1150, items=items, hands=hd, fg=list(fg),
                 bloom=0.5 + 0.3 * flash(t, t_lid, 0.4, 1.0), key_k=0.3, hud=hud)


def s_y1(u, t):
    t0 = C["y1"]
    ck = ease_out(ramp(t, C["card1"], C["card1"] + 0.35))
    wk = ramp(t, at("Even you"), end("kill this one."))
    sk = ramp(t, end("kill this one.") - 0.1, end("kill this one.") + 0.3)
    card = [lambda cv, tt: SS.star_card(cv, 540, lerp(2300, 1500, ck), 1.85, rot=-4, lines=["Even YOU can't", "kill this one."],
                                        to="Clara —", k=wk, sig_k=sk, seed=1)] if ck > 0 else []
    cam = cam_path([(t0, (540, 1080, 1.0)), (C["card1"], (540, 1080, 1.05)), (C["y2"], (540, 1250, 1.12))], t)
    return gift_reveal(t, C["lid1"], 1, "cactus", C["y2"], cam=cam, item_s=1.1, item_y=1260, fg=card, dead=True,
                       hud=[year_chip(1, t0, C["y2"]), star_row([t0 + 0.1], t0, C["y2"])])


def s_y2(u, t):
    t0 = C["y2"]
    return gift_reveal(t, C["lid2"], 2, "gloves", C["vent"], item_s=0.95, item_y=1240,
                       hud=[year_chip(2, t0, C["vent"]), star_row([0, t0 + 0.1], t0, C["vent"])])


def s_vent(u, t):
    """her desk, right under the vent: the coat, the scarf, the shiver; on go the gloves"""
    t0 = C["vent"]
    cam = cam_path([(t0, (0, 760, 1.5)), (t0 + 0.9, (20, 1080, 1.55)), (C["y3"], (30, 1100, 1.7))], t)
    on = ramp(t, C["gloves_on"], C["gloves_on"] + 0.4)
    cl = clara(outfit="coat", arms="gloves" if on > 0 else "cold", k=on, shiver=1.0 - on, brow=0.6 * (1 - on),
               smile=lerp(0.0, 1.0, on), mouth=0.15 * (1 - on), blush=0.5, look=0.0, lookv=-0.3 * (1 - on))
    return office(t, cam=cam, vent=1.0, gifts=("cactus",), people=[cl], lamp=0.8,
                  hud=[year_chip(2, t0, C["y3"])])


def s_y3(u, t):
    """KLARA, CLAIRE, KIARA: crossed out.  Then the mug: CLARA."""
    t0 = C["y3"]
    xs = [C["x1"], C["x2"], C["x3"]]
    out_k = ease_in(ramp(t, C["lid3"], C["lid3"] + 0.4))

    def wrong(i):
        tin = xs[i] - 0.35
        k = ease_out(ramp(t, tin, tin + 0.25))
        X = [(250, 640, -8), (810, 600, 7), (540, 900, -3)][i]
        dx = [-900, 900, 0][i] * (1 - k) + [-1100, 1100, 0][i] * out_k
        dy = [0, 0, 900][i] * (1 - k) + [0, 0, 1400][i] * out_k

        def fn(cv, tt):
            if k <= 0:
                return
            x, y, r = X[0] + dx, X[1] + dy, X[2]
            if i == 0:
                SS.paper_cup(cv, x, y + 200, 1.0, "KLARA", rot=r)
            elif i == 1:
                SS.birthday_card(cv, x, y, 0.95, "CLAIRE", rot=r)
            else:
                SS.name_tag(cv, x, y, 0.95, "KIARA", rot=r)
            SS.cross_out(cv, x, y + (60 if i == 0 else 0), 120, k=ramp(tt, xs[i], xs[i] + 0.2))
        return fn

    circ = ramp(t, C["withc"], C["withc"] + 0.35)

    def c_ring(cv, tt):
        if circ <= 0:
            return
        cx, cy, r = SS.mug_c_spot(540, 1360, 1.25)
        p = SS.skia.Path()
        p.addArc(SS.skia.Rect.MakeXYWH(cx - r, cy - r, 2 * r, 2 * r), -90, 360 * circ)
        cv.drawPath(p, SS.stroke(SS.GOLD, 8, cap="round"))
    cam = cam_path([(t0, (540, 1000, 1.0)), (C["lid3"] + 0.4, (540, 1100, 1.0)), (C["withc"] - 0.2, (500, 1260, 1.7)),
                    (C["y4"], (500, 1260, 1.8))], t)
    return gift_reveal(t, C["lid3"], 3, "mug", C["y4"], cam=cam, item_s=1.25, item_y=1360, extra=[wrong(0), wrong(1), wrong(2)],
                       fg=[c_ring], hud=[year_chip(3, t0, C["y4"]), star_row([0, 0, t0 + 0.1], t0, C["lid3"] + 0.6)])


def s_hum(u, t):
    """she hums at her desk; Owen walks past and slows down"""
    t0 = C["y4"]
    cam = move((60, 1110, 1.25), (40, 1110, 1.4), t0, C["vinyl"], t)
    ox = keyed(t, [(C["pass"] - 0.7, 760), (C["hum"] + 0.1, 330), (C["vinyl"] - 0.4, 250), (C["vinyl"] + 0.3, -150)])
    slow = bump(t, C["hum"] - 0.2, C["hum"] + 0.2, C["vinyl"] - 0.5, C["vinyl"])

    def notes(cv, tt):
        for i in range(5):
            ph = (tt * 0.45 + i / 5) % 1.0
            SS.WN.music_note(cv, 60 + 60 * math.sin(ph * 6 + i) + 30 * i, 1040 - 360 * ph, 1.2,
                             a=0.9 * math.sin(math.pi * ph) * ramp(tt, t0 + 0.4, t0 + 0.8), col="#c8343c",
                             double=i % 2 == 0)
    return office(t, cam=cam, gifts=("cactus", "gloves", "mug"),
                  people=[clara(arms="chin", eyes_closed=0.85, smile=0.7, tilt=-5 + 4 * math.sin(t * 3), k=1.0,
                                mouth=0.0),
                          stand("owen", ox, 1560, s=0.48, pose="walk", ph=t * 1.3 * (1 - 0.7 * slow), legs=True,
                                look=-0.9 * slow, turn=-0.4 * slow, smile=0.5 * slow, blush=0.6 * slow,
                                arms="laptop", screen="fixed", k=1.0, z=1560)],
                  fg=[notes], hud=[year_chip(4, t0, C["vinyl"] + 0.1)])


def s_y4(u, t):
    t0 = C["vinyl"]
    return gift_reveal(t, C["lid4"], 4, "vinyl", C["y5"], item_s=1.25, item_y=1180,
                       hud=[year_chip(4, t0, C["y5"]), star_row([0, 0, 0, t0 + 0.05], t0, C["y5"])])


def s_y5(u, t):
    t0 = C["y5"]
    shake_k = bump(t, C["shake"], C["shake"] + 0.2, C["lamp"] - 0.5, C["lamp"] + 0.2)
    cam = cam_path([(t0, (540, 1000, 1.0)), (C["lid5"] + 0.6, (540, 1060, 1.05)), (C["lamp"] - 0.1, (500, 1020, 1.25)),
                    (C["lamp"] + 0.3, (455, 880, 4.5))], t)

    def globe(cv, tt):
        k = ease_out(ramp(tt, C["lid5"], C["lid5"] + 0.45))
        if k <= 0:
            return
        jig = 14 * math.sin(tt * 34) * shake_k
        SS.snow_globe(cv, 540 + jig, lerp(1500, 1330, k), lerp(0.6, 1.15, k), t=tt, shake=min(1.0, shake_k * 1.4),
                      lamp=1.0, it=0.0)
    return gift_reveal(t, C["lid5"], 5, "none", C["lamp"], cam=cam, extra=[globe],
                       hud=[year_chip(5, t0, C["lamp"]), star_row([0, 0, 0, 0, t0 + 0.1], t0, C["lamp"])])


def s_lamp(u, t):
    """the real building, at night: her lamp on -- and the IT room's blue"""
    t0 = C["lamp"]
    cam = move((460, 820, 3.2), (520, 900, 1.25), t0, C["cards"], t)
    return ext(t, cam=cam, lamp=1.0, it=1.0, flash=flash(t, t0, 0.25, 0.7), bloom=0.6)


# ================================================================= every card: a little star
CARD_LINES = [["Even YOU can't", "kill this one."], ["For the coldest", "desk in the office."], ["Clara.", "With a C."],
              ["For the humming."], ["So you can see it", "from home."]]
CARD_SPOTS = [(300, 470, -8), (790, 640, 7), (300, 900, -4), (780, 1070, 6), (540, 1330, -2)]


def s_cards(u, t):
    t0 = C["cards"]
    glow_t = [lerp(at("signed"), C["star_last"], i / 4) for i in range(5)]

    def card(i):
        def fn(cv, tt):
            k = ease_out(ramp(tt, t0 + 0.08 * i, t0 + 0.08 * i + 0.35))
            g = bump(tt, glow_t[i], glow_t[i] + 0.15, glow_t[i] + 0.5, glow_t[i] + 0.9) if i < 4 else \
                ramp(tt, glow_t[i], glow_t[i] + 0.2)
            X, Y, r = CARD_SPOTS[i]
            x = lerp(540 + (i - 2) * 120, X, k)
            y = lerp(2500, Y, k)
            SS.star_card(cv, x, y, 1.3, rot=r + (1 - k) * 12 * (i - 2), lines=CARD_LINES[i], to="Clara —", seed=i,
                         glow=g)
        return fn
    cam = cam_path([(t0, (540, 960, 1.0)), (C["star_last"] - 0.3, (540, 980, 1.04)),
                    (C["know"], (705, 1420, 2.4))], t)
    return table(t, cam=cam, table=900, items=[card(i) for i in range(5)], bloom=0.55, key_k=0.3)


# ================================================================= asking around
def s_know(u, t):
    t0 = C["know"]
    wk = ease_in(ramp(t, at("So I asked") - 0.1, C["linda"] + 0.2))
    cx = lerp(-260, -700, wk)
    cam = move((-200, 1140, 1.5), (-560, 1140, 1.35), at("So I asked") - 0.1, C["linda"], t)
    return office(t, cam=cam, gifts=ALL_GIFTS,
                  people=[stand("clara", cx, 1790, arms="paper", paper_open=0.0, k=1.0, smile=0.15, brow=0.0,
                                pose="walk" if wk > 0 else "stand", ph=t * 1.6, turn=-0.3 * ramp(t, t0 + 0.4, t0 + 0.8),
                                look=-0.6 * ramp(t, t0 + 0.4, t0 + 0.8), tilt=-4)])


def kitchen_people(t, linda_kw=None, clara_kw=None):
    lk = dict(arms="coffee", k=1.0, smile=0.6, look=0.5, turn=0.2)
    lk.update(linda_kw or {})
    ck = dict(arms="side", smile=0.2, look=-0.6, turn=-0.3)
    ck.update(clara_kw or {})
    return [stand("linda", -1180, 1720, **lk), stand("clara", -900, 1790, **ck)]


def s_linda(u, t):
    t0 = C["linda"]
    cam = move((-1060, 1150, 1.45), (-1080, 1130, 1.6), t0, C["beg"], t)
    return office(t, cam=cam, gifts=ALL_GIFTS,
                  people=kitchen_people(t, dict(mouth=talk(t, t0 + 0.1, C["beg"]))),
                  hud=[owen_row([], t0, C["five"] + 0.2)])


def s_beg(u, t):
    """year one, at the party table: Owen pleading; Linda holding up her slip -- CLARA"""
    t0 = C["beg"]
    cam = move((1150, 1140, 1.55), (1150, 1140, 1.7), t0, C["owen_q"], t)
    ok = ramp(t, t0 + 0.1, t0 + 0.5)
    return office(t, cam=cam, gifts=(), sepia=0.85, hat_on_table=True,
                  people=[stand("owen", 1000, 1740, arms="mouth", k=0.7, brow=0.8, smile=0.0, look=0.8, turn=0.2,
                                blush=0.7, bounce=-4 * abs(math.sin(t * 7))),
                          stand("linda", 1290, 1740, arms="paper", k=ok, paper_open=ok, paper_name="CLARA",
                                smile=0.8, look=-0.8, turn=-0.3, mouth=0.2)],
                  hud=[owen_row([at("Owen", 0)], C["linda"], C["five"] + 0.2),
                       chip(lambda tt: "YEAR 1 · FLASHBACK", y=530, col="#f6e8c8",
                            a_fn=lambda tt: bump(tt, t0, t0 + 0.15, C["owen_q"] - 0.1, C["owen_q"]))])


def s_owen_q(u, t):
    t0 = C["owen_q"]
    cam = move((-900, 1290, 3.0), (-900, 1290, 3.3), t0, C["it"], t)
    return office(t, cam=cam, gifts=ALL_GIFTS,
                  people=kitchen_people(t, clara_kw=dict(brow_up=0.9, mouth=0.35 * bump(t, t0, t0 + 0.1, t0 + 0.4,
                                                                                         t0 + 0.6),
                                                         look=0.0, turn=0.0, tilt=6, smile=0.0)),
                  hud=[owen_row([at("Owen", 0)], C["linda"], C["five"] + 0.2)])


def s_it(u, t):
    """the IT room: he looks up, sees her looking -- and ducks behind his monitor"""
    t0 = C["it"]
    up = ramp(t, C["lookup"], C["lookup"] + 0.2)
    duck = ease_in(ramp(t, C["duck"], C["duck"] + 0.25))
    cam = move((1850, 1010, 2.3), (1850, 1030, 2.55), t0, C["mark"], t)
    return office(t, cam=cam, gifts=ALL_GIFTS,
                  people=[owen(y=SS.SEAT_Y + 150 * duck, arms="type", typing=1.0 - up, look=-0.9 * up,
                               lookv=0.3 * up, smile=0.2, **({"blink": 0.0} if up > 0.5 else {}), brow_up=0.6 * up,
                               blush=0.9 * up, sweat=up)],
                  hud=[owen_row([at("Owen", 0)], C["linda"], C["five"] + 0.2),
                       label("OWEN · IT 🖥️", lambda tt: W2, lambda tt: 560, C["lookup"] - 0.2, C["mark"])])


def s_mark(u, t):
    t0 = C["mark"]
    cam = move((-480, 1150, 1.45), (-480, 1150, 1.58), t0, C["mark_fb"], t)
    return office(t, cam=cam, gifts=ALL_GIFTS, printing=1.0,
                  people=[stand("mark", -620, 1720, arms="side", smile=0.6, look=0.5, turn=0.2,
                                mouth=talk(t, t0 + 0.05, C["mark_fb"])),
                          stand("clara", -330, 1800, arms="side", smile=0.3, look=-0.6, turn=-0.3)],
                  hud=[owen_row([at("Owen", 0), at("Owen", 2)], C["linda"], C["five"] + 0.2)])


def s_mark_fb(u, t):
    """year two: the printer blinking red; Owen fixes it (green); Mark hands over his slip"""
    t0 = C["mark_fb"]
    cam = move((-660, 1160, 1.5), (-640, 1160, 1.6), t0, C["priya"], t)
    fixed = 1.0 if t > t0 + 0.6 else 0.0
    ok = ramp(t, t0 + 0.7, t0 + 1.1)
    return office(t, cam=cam, gifts=(), sepia=0.85, fixed=fixed, printing=0.0,
                  people=[stand("owen", -900, 1760, arms="hold", smile=0.3 + 0.5 * fixed, look=0.3, turn=0.1),
                          stand("mark", -520, 1740, arms="offer", k=ok, paper_open=0.0, smile=0.8, look=-0.8,
                                turn=-0.3)],
                  hud=[owen_row([at("Owen", 0), at("Owen", 2)], C["linda"], C["five"] + 0.2),
                       chip(lambda tt: "YEAR 2 · FLASHBACK", y=530, col="#f6e8c8",
                            a_fn=lambda tt: bump(tt, t0, t0 + 0.15, C["priya"] - 0.1, C["priya"]))])


def s_priya(u, t):
    t0 = C["priya"]
    cam = move((220, 1140, 1.45), (220, 1140, 1.6), t0, C["spot"], t)
    return office(t, cam=cam, gifts=ALL_GIFTS,
                  people=[stand("priya", 360, 1740, arms="keys", k=1.0, smile=0.7, look=-0.5, turn=-0.2,
                                mouth=talk(t, t0 + 0.05, C["spot"])),
                          stand("clara", 90, 1810, arms="side", smile=0.3, look=0.6, turn=0.3)],
                  hud=[owen_row([at("Owen", 0), at("Owen", 2), at("Three.", 1)], C["linda"], C["five"] + 0.2)])


def s_spot(u, t):
    t0 = C["spot"]
    k = ease_out(ramp(t, at("parking spot.") - 0.15, at("parking spot.") + 0.2))
    cam = WD.Camera(540, 1000, 1.0 + 0.05 * ramp(t, t0, C["gary"]), k=0.6)
    items = [lambda cv, tt: SS.parking_sign(cv, 540, 1250, 1.7, k=k)]
    fg = [lambda cv, tt: SS.snowfall(cv, (-200, -200, 1300, 2200), tt, n=90, seed=9, size=1.3)]
    return table(t, cam=shake(cam, t, hit(t, at("parking spot.") + 0.05, 10)), bg="night", items=items, fg=fg,
                 bloom=0.5, hud=[owen_row([at("Owen", 0), at("Owen", 2), at("Three.", 1)], C["linda"], C["five"] + 0.2)])


def s_gary(u, t):
    t0 = C["gary"]
    cam = move((1400, 1120, 1.45), (1400, 1120, 1.6), t0, C["jess"], t)
    two = t >= C["twice"] - 0.1
    return office(t, cam=cam, gifts=ALL_GIFTS,
                  people=[stand("gary", 1500, 1720, arms="two" if two else "laptop", k=ramp(t, C["twice"] - 0.1,
                                                                                          C["twice"] + 0.15) if two else 1.0,
                                smile=0.7, look=-0.5, turn=-0.2, mouth=talk(t, t0 + 0.05, C["jess"] - 0.3)),
                          stand("clara", 1210, 1810, arms="side", smile=0.3, look=0.6, turn=0.3)],
                  hud=[owen_row([at("Owen", 0), at("Owen", 2), at("Three.", 1), at("Four.", 1)], C["linda"],
                                C["five"] + 0.2)])


def s_jess(u, t):
    t0 = C["jess"]
    cam = move((1000, 1130, 1.45), (1010, 1130, 1.6), t0, C["five"], t)
    return office(t, cam=cam, gifts=ALL_GIFTS, hat_on_table=False,
                  people=[stand("mark", 1240, 1680, arms="side", **happy(t, 0.2)),
                          stand("jess", 1060, 1740, arms="donuts", k=1.0, smile=0.9, look=-0.4,
                                mouth=talk(t, t0 + 0.05, C["five"] - 0.3)),
                          stand("clara", 800, 1810, arms="side", smile=0.4, look=0.6, turn=0.3)],
                  hud=[owen_row([at("Owen", 0), at("Owen", 2), at("Three.", 1), at("Four.", 1), at("Five?", 2)], C["linda"],
                                C["five"] + 0.2)])


# ================================================================= five years
def s_five(u, t):
    t0 = C["five"]
    cam = move((800, 1290, 2.7), (800, 1300, 3.2), t0, C["swapped"], t)
    return office(t, cam=cam, gifts=ALL_GIFTS, hat_on_table=False,
                  people=[stand("clara", 800, 1810, arms="mouth", k=ease_out(ramp(t, t0 + 0.1, t0 + 0.5)), smile=0.0,
                                brow_up=0.8, blink=0.0, look=0.2, blush=0.6 * ramp(t, t0 + 0.4, t0 + 1.0))])


SWAPPERS = ["linda", "mark", "priya", "gary", "jess"]


def s_swaps(u, t):
    """every single year: a colleague's hand, a slip, his mustard sleeve"""
    t0, t1 = C["swapped"], C["myname"]
    seg = (t1 - t0) / 5
    i = min(4, max(0, int((t - t0) / seg)))
    v = (t - t0 - i * seg) / seg
    k_in = ease_out(ramp(v, 0.0, 0.3))
    k_x = ease_io(ramp(v, 0.3, 0.6))
    k_out = ease_in(ramp(v, 0.75, 1.0))
    lx = lerp(-160, 330, k_in) - 500 * k_out
    ox = lerp(1240, 750, k_in) + 500 * k_out
    hy = 1180
    p = (lerp(lx + 130, ox - 130, k_x) + (500 * k_out if k_x >= 1 else 0), hy - 90 - 90 * math.sin(math.pi * k_x))
    items = [lambda cv, tt: SS.santa_hat(cv, 540, 1700, 1.5, t=tt, papers=6)]
    fg = [lambda cv, tt: SS.paper_slip(cv, p[0], p[1], 0.72, rot=-10, name="CLARA", open_k=0.0)]
    hands = [dict(who=SWAPPERS[i], x=lx, y=hy, rot=100, open_k=0.4, s=1.35),
             dict(who="owen", x=ox, y=hy - 10, rot=-100, open_k=0.4, flip=True, s=1.35)]
    cam = WD.Camera(540, 1060, 1.0 + 0.08 * ramp(t, t0, t1), k=0.6)
    return table(t, cam=shake(cam, t, hit(t, t0 + i * seg + 0.45 * seg, 6)), table=1400, items=items, hands=hands,
                 fg=fg, bloom=0.5, key_k=0.35,
                 hud=[chip(lambda tt: "YEAR %d" % (min(4, max(0, int((tt - t0) / seg))) + 1), y=300)])


def s_myname(u, t):
    """five slips, one per year, all opening on the same name"""
    t0 = C["myname"]

    def slip(i):
        def fn(cv, tt):
            k = ease_out(ramp(tt, t0 + 0.1 * i, t0 + 0.1 * i + 0.3))
            o = ramp(tt, t0 + 0.35 + 0.14 * i, t0 + 0.65 + 0.14 * i)
            y = 470 + 250 * i
            x = lerp(-400, 650, k)
            SS.paper_slip(cv, x, y, 1.0, rot=(-4 if i % 2 else 4), name="CLARA", open_k=o, glow=0.6 * o)
            SS.text(cv, "YEAR %d" % (i + 1), x - 345, y + 18, SS.F_XBOLD, 50, "#ffe8b0", a=k)
        return fn
    cam = WD.Camera(540, 1000, 1.0 + 0.06 * ramp(t, t0, C["broke"]), k=0.6)
    return table(t, cam=cam, bg="warm", items=[slip(i) for i in range(5)], bloom=0.6)


def s_broke(u, t):
    """every ticket she ever filed: him at her desk"""
    t0 = C["broke"]
    cam = move((160, 1110, 1.45), (180, 1110, 1.6), t0, C["plants"], t)
    look_t = at("it was him")
    lk = ramp(t, look_t - 0.2, look_t + 0.2)
    return office(t, cam=cam, gifts=("cactus",), sepia=0.55, vent=0.6,
                  people=[clara(outfit="coat", arms="cold", shiver=0.3, look=lerp(0.0, 0.8, lk), lookv=-0.2 * lk,
                                smile=0.4 * lk, blush=0.3),
                          stand("owen", 360, 1730, arms="hold", look=lerp(-0.8, -0.4, lk), lookv=-0.5 + 0.4 * lk,
                                turn=-0.3, smile=0.3 + 0.3 * lk, blush=0.3, z=1730)],
                  hud=[chip(lambda tt: "TICKET #4471 🖥️", y=300, col="#f6e8c8",
                            a_fn=lambda tt: bump(tt, t0 + 0.1, t0 + 0.25, C["plants"] - 0.1, C["plants"]))])


def s_notes(u, t):
    """his monitor: sticky notes all round it -- GIFT IDEAS"""
    t0 = C["plants"]
    ks = (ease_out(ramp(t, C["n1"], C["n1"] + 0.3)), ease_out(ramp(t, C["n2"], C["n2"] + 0.3)),
          ease_out(ramp(t, C["n3"] + 0.35, C["n3"] + 0.65)), ease_out(ramp(t, C["n3"], C["n3"] + 0.3)))
    cam = cam_path([(t0, (540, 1170, 1.1)), (C["n3"] + 0.4, (540, 1180, 1.14)), (C["everything"], (540, 1150, 1.08))],
                   t)
    hits = sum(hit(t, x, 6) for x in (C["n1"], C["n2"], C["n3"]))
    return table(t, cam=shake(cam, t, hits), bg="it",
                 items=[lambda cv, tt: SS.monitor_notes(cv, 540, 1580, 0.96, t=tt, notes_k=ks,
                                                        title_k=ease_out(ramp(tt, t0 + 0.05, t0 + 0.4)))],
                 bloom=0.5)


def s_everything(u, t):
    """across the office: he looks at her; she looks back; both look away"""
    t0 = C["everything"]
    cam = cam_path([(t0, (1850, 1100, 1.5)), (t0 + 0.5, (1850, 1100, 1.5)), (t0 + 1.2, (60, 1110, 1.5)),
                    (C["skip"], (40, 1110, 1.6))], t)
    away = ramp(t, C["skip"] - 0.45, C["skip"] - 0.25)
    return office(t, cam=cam, gifts=ALL_GIFTS, tod="night",
                  people=[clara(arms="mug", k=1.0, look=lerp(0.9, -0.3, away), turn=lerp(0.3, -0.2, away),
                                smile=0.6 + 0.4 * away, blush=0.4 + 0.5 * away, steam=1.0),
                          owen(arms="type", typing=0.0, look=-1.0, turn=-0.3, smile=0.5, blush=0.6)])


# ================================================================= year six
def s_skip(u, t):
    t0 = C["skip"]
    cam = move((1030, 1150, 1.4), (1030, 1150, 1.55), t0, C["walk"], t)
    pk = ease_out(ramp(t, at("I skipped") - 0.1, at("I skipped") + 0.3))
    return office(t, cam=cam, gifts=ALL_GIFTS, hat_on_table=False,
                  people=[stand("linda", 1200, 1720, arms="hat", k=1.0, smile=0.6, look=-0.6, turn=-0.2,
                                brow_up=0.6 * pk),
                          stand("clara", 900, 1800, arms="paper", k=pk, paper_open=0.0, smile=0.8, look=0.5,
                                turn=0.25 + 0.15 * math.sin(t * 6) * bump(t, t0 + 0.2, t0 + 0.3, t0 + 0.9, t0 + 1.0))],
                  hud=[chip(lambda tt: "YEAR 6 🎅", a_fn=lambda tt: bump(tt, t0 + 0.05, t0 + 0.2, C["walk"] - 0.1,
                                                                          C["walk"]))])


def s_walk(u, t):
    t0 = C["walk"]
    wk = ramp(t, t0, C["give"] - 0.2)
    cx = lerp(380, 1330, wk)
    cam = WD.Camera(lerp(620, 1500, ease_io(wk)), 1150, lerp(0.95, 1.15, wk), k=0.6)
    up = ramp(t, t0 + 1.2, t0 + 1.5)
    return office(t, cam=cam, gifts=ALL_GIFTS, hat_on_table=True,
                  people=[stand("linda", 960, 1700, arms="mouth", k=0.8, smile=0.8, look=0.8, z=1700),
                          stand("jess", 1110, 1690, arms="side", smile=1.0, look=0.8, z=1690),
                          stand("mark", 1250, 1700, arms="side", smile=0.9, look=0.7, z=1700),
                          stand("priya", 820, 1690, arms="side", smile=0.9, look=0.9, z=1690),
                          stand("gary", 700, 1700, arms="side", smile=0.8, look=0.9, z=1700),
                          stand("clara", cx, 1830, arms="paper", k=1.0, paper_open=0.0, pose="walk", ph=t * 1.5,
                                smile=0.6, look=0.6, turn=0.2, z=1830),
                          owen(arms="type", typing=1.0 - up, look=-0.9 * up, brow_up=0.7 * up, blush=0.8 * up,
                               sweat=up, y=SS.SEAT_Y - 20 * up)])


def s_give(u, t):
    """her hand: the slip, open -- CLARA, and a little star"""
    t0 = C["give"]
    k = ease_out(ramp(t, t0, t0 + 0.4))
    tk = ease_io(ramp(t, C["star2"], C["six"] - 0.05))
    hx = lerp(-200, 330, k)
    sx = hx + 210
    items = [lambda cv, tt: SS.paper_slip(cv, sx, 1080, 1.35, rot=-3, name="CLARA", open_k=1.0,
                                          star_k=ramp(tt, C["star2"] - 0.35, C["star2"] + 0.25), hand=SS.HAND_CLARA,
                                          ink="#8a1a2a", glow=0.5 * ramp(tt, C["star2"], C["star2"] + 0.4))]
    hands = [dict(who="clara", x=hx, y=1260, rot=80, open_k=0.3, s=1.0),
             dict(who="owen", x=lerp(1300, 870, tk), y=1180, rot=-90, open_k=0.6, flip=True, s=1.0)]
    cam = WD.Camera(540, 1100, 1.0 + 0.08 * ramp(t, t0, C["six"]), k=0.6)
    return table(t, cam=cam, bg="it", items=items, hands=hands, bloom=0.55, key_k=0.3)


def s_six(u, t):
    """Owen: scarlet, grinning, reaching for his drawer"""
    t0 = C["six"]
    cam = move((1850, 1100, 2.3), (1880, 1130, 2.0), t0, C["drawer"], t)
    dk = ramp(t, C["drawer"] - 0.4, C["drawer"])
    return office(t, cam=cam, gifts=ALL_GIFTS, tod="night",
                  people=[owen(arms="drawer" if dk > 0 else "shy", k=dk if dk > 0 else 1.0, blush=1.0, smile=1.0,
                               look=-0.6, turn=-0.2, eyes_closed=0.5 if dk <= 0 else 0.0)])


def s_drawer(u, t):
    t0 = C["drawer"]
    k = ramp(t, t0, t0 + 0.5)
    cam = WD.Camera(540, 1430, lerp(1.22, 1.34, ramp(t, t0, C["endcard"])), k=0.6)
    return table(t, cam=cam, bg="it",
                 items=[lambda cv, tt: SS.drawer(cv, 540, 1400, 0.95, open_k=k, t=tt,
                                                 glow=ramp(tt, t0 + 0.4, t0 + 0.9)),
                        lambda cv, tt: SS.sparkle_burst(cv, 540, 1300, 500, ramp(tt, t0 + 0.45, t0 + 1.3), n=16)],
                 bloom=0.6)


def s_end(u, t):
    t0 = C["endcard"]
    cam = move((520, 880, 1.6), (540, 980, 1.0), t0, DURATION - 0.2, t)
    return ext(t, cam=cam, lamp=1.0, it=lerp(1.0, 0.0, ramp(t, t0 + 0.2, t0 + 0.8)),
               sil=ease_out(ramp(t, t0 + 0.5, t0 + 1.1)), bloom=0.6,
               exposure=lerp(1.0, 0.7, ease_io(ramp(t, t0 + 0.6, t0 + 1.6))))


# =================================================================== overlays
WHITE, YELLOW, RED, PINK, GOLD, BLUE = ((255, 255, 255), (255, 214, 77), (255, 70, 90), (255, 150, 175),
                                        (255, 200, 70), (110, 170, 255))


def stamp(t0, t1, text, col=YELLOW, cy=300, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def build():
    S_ = T.ToonShot
    c = C
    shots = [
        S_(0.0, c["swap"], h_gifts, "hook: five perfect presents, five gold stars"),
        S_(c["swap"], c["draw"], h_swap, "hook: the swap under the table -- CLARA"),
        S_(c["draw"], c["y1"], s_draw, "every December: the Santa hat"),
        S_(c["y1"], c["y2"], s_y1, "year one: a cactus; even you can't kill this one"),
        S_(c["y2"], c["vent"], s_y2, "year two: gloves"),
        S_(c["vent"], c["y3"], s_vent, "her desk under the air vent"),
        S_(c["y3"], c["y4"], s_y3, "year three: KLARA, CLAIRE, KIARA; the mug: CLARA"),
        S_(c["y4"], c["vinyl"], s_hum, "she hums; he slows down walking past"),
        S_(c["vinyl"], c["y5"], s_y4, "year four: on vinyl"),
        S_(c["y5"], c["lamp"], s_y5, "year five: the snow globe"),
        S_(c["lamp"], c["cards"], s_lamp, "the building at night: her lamp (and the IT room)"),
        S_(c["cards"], c["know"], s_cards, "five cards, five little stars"),
        S_(c["know"], c["linda"], s_know, "I had to know"),
        S_(c["linda"], c["beg"], s_linda, "Linda: year one, I drew your name"),
        S_(c["beg"], c["owen_q"], s_beg, "flashback: Owen begged me to swap"),
        S_(c["owen_q"], c["it"], s_owen_q, "Owen?"),
        S_(c["it"], c["mark"], s_it, "the quiet one from IT: he ducks"),
        S_(c["mark"], c["mark_fb"], s_mark, "Mark at the printer"),
        S_(c["mark_fb"], c["priya"], s_mark_fb, "flashback: the printer fixed"),
        S_(c["priya"], c["spot"], s_priya, "Priya and her keys"),
        S_(c["spot"], c["gary"], s_spot, "RESERVED: OWEN -> PRIYA"),
        S_(c["gary"], c["jess"], s_gary, "Gary: the laptop, twice"),
        S_(c["jess"], c["five"], s_jess, "Jess: the donuts"),
        S_(c["five"], c["swapped"], s_five, "five years..."),
        S_(c["swapped"], c["myname"], s_swaps, "every single year: the swaps"),
        S_(c["myname"], c["broke"], s_myname, "five slips: CLARA x 5"),
        S_(c["broke"], c["plants"], s_broke, "every time my computer broke: him"),
        S_(c["plants"], c["everything"], s_notes, "his monitor: GIFT IDEAS"),
        S_(c["everything"], c["skip"], s_everything, "he noticed everything"),
        S_(c["skip"], c["walk"], s_skip, "year six: she skips the hat"),
        S_(c["walk"], c["give"], s_walk, "she walks over to IT"),
        S_(c["give"], c["six"], s_give, "her name, and a little star"),
        S_(c["six"], c["drawer"], s_six, "Owen, scarlet"),
        S_(c["drawer"], c["endcard"], s_drawer, "the drawer: year six, already wrapped"),
        S_(c["endcard"], DURATION, s_end, "end card: two figures in one window"),
    ]
    hook = dict(t1=c["swap"] + 0.05, lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=62, spans=[("I got the perfect", WHITE)], cx=W2, cy=170,
                               stroke=8)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=92, spans=[("SECRET SANTA", YELLOW)], cx=W2, cy=270, stroke=10,
                               emoji=("🎁", 80))),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=78, spans=[("5 YEARS IN A ROW", WHITE)], cx=W2, cy=370,
                               stroke=9)),
    ])
    overlays = [
        dict(t0=at("and it was never") - 0.08, t1=c["draw"], anim="pop",
             item=dict(font=E.F_XBOLD, size=70, text="...and it was", cx=W2, cy=230, stroke=8, fill=WHITE)),
        stamp(at("luck.") - 0.1, c["draw"], "NEVER LUCK", col=YELLOW, cy=350, size=116, emoji=("⭐", 94)),
        dict(t0=0.0, t1=c["draw"], anim="fade", item=dict(font=E.F_SEMI, size=36, text="THE SECRET SANTA",
                                                         cx=W2, cy=80, stroke=4, fill=WHITE)),
        stamp(c["star_last"] + 0.3, c["know"], "WHO?", col=YELLOW, cy=420, size=130, emoji=("⭐", 110)),
        stamp(at("So I asked") - 0.05, c["linda"], "I ASKED AROUND", col=WHITE, cy=420, size=88, emoji=("🔍", 76)),
        stamp(c["twice"] - 0.05, c["jess"], "TWICE", col=YELLOW, cy=560, size=120, emoji=("✌️", 96)),
        stamp(at("whole team") - 0.1, c["five"], "x12", col=PINK, cy=560, size=120, emoji=("🍩", 100)),
        stamp(at("every single year...") - 0.05, c["myname"], "EVERY. SINGLE. YEAR.", col=WHITE, cy=520, size=78),
        stamp(at("draw my name.") + 0.15, c["broke"], "5 YEARS · 5 SWAPS", col=YELLOW, cy=1720, size=78),
        stamp(c["everything"] + 0.3, c["skip"], "HE NOTICED", col=YELLOW, cy=420, size=110),
        stamp(c["drawer"] + 0.45, c["endcard"], "YEAR 6", col=YELLOW, cy=420, size=140, emoji=("🎁", 110)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.4, item=dict(font=E.F_XBOLD, size=100, text="The Secret", cx=W2, cy=330, stroke=8, fill=YELLOW)),
        dict(t=t0 + 0.55, item=dict(font=E.F_XBOLD, size=100, text="Santa", cx=W2, cy=450, stroke=8, fill=YELLOW,
                                    emoji=("🎁", 86))),
        dict(t=t0 + 1.4, item=dict(font=E.F_XBOLD, size=56, text="Tag your", cx=W2, cy=1560, stroke=5, fill=WHITE)),
        dict(t=t0 + 1.55, item=dict(font=E.F_XBOLD, size=56, text="Secret Santa", cx=W2, cy=1640, stroke=5,
                                    fill=WHITE, emoji=("⭐", 54))),
    ])
    mute = [(0.0, c["draw"]),
            (c["card1"] + 0.2, c["y2"]),
            (c["myname"], c["broke"]),
            (c["plants"], c["everything"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=CAP_WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=mute)


EDIT = build()
