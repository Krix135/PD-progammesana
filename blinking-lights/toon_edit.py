"""The Blinking Lights: a one-off 2D animated short in the style of The Umbrella
Girl, The Paper Planes, The First Date, The Lost Ring, The Snow Heart, The Last
Bus, The Night Shift Notes, The Rival, The Red Thread, Grandpa's Library Book,
The Time Capsule, The Wrong Number and The Secret Santa.

Every frame is drawn in code (tools/toon_lights.py, on top of the renderer and
the faces and hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.  The lights
blink real Morse code: the hook and the nights blink ARE YOU LONELY TOO on a
loop with standard timing; "short, long" in the voiceover switch them (and her
lamp) word by word; a decoder at the bottom of the screen spells out each
letter as it's blinked.

Story (told by Nora, 26, her first Christmas alone in a new city)
  HOOK      out of her window: the string of lights across the street, blinking.
            The decoder catches A, R, E, Y, O ... she's the only one who can read it.
  ALONE     November: moving boxes.  No friends.  One mug.
  LIGHTS    one window across the street has a string of Christmas lights.  At
            ten every night (the clock flips to 10:00) they start blinking.  Not
            twinkling: blinking.  Short, long... short, long, short.
  GRANDPA   when she was eight her grandpa, a radio ham, taught her Morse code
            (sepia): short, long -- "That's an A, kiddo."
  DECODE    she grabs a pen: A, R, E.  Y, O, U.  L, O, N, E, L, Y.  T, O, O.
            Are you lonely too?  Every night the same question; the other
            windows go dark one by one; nobody ever answered.
  ANSWER    December 23rd: her desk lamp on the sill.  Long, short, long, long.
            Short.  Short, short, short.  YES.  His lights go dark... then every
            single bulb lights up at once, and a silhouette waves.
  EVE       Christmas Eve, his window is dark; footprints cross the snow.  A
            knock.  Ben, two hot chocolates, snow on his beanie: "I've been
            asking that question for two Christmases.  You're the first one who
            answered."  He learned Morse code just to ask.
  ENDING    this year there are lights in her window too.  They blink one word:
            YES (-.-- . ...).

Hidden clues, for rewatchers
  * the hook's lights really blink ARE YOU LONELY TOO (the decoder shows it)
  * two mugs on his windowsill every night: he always meant to bring her one
  * a printed Morse chart is taped to his window: he's a beginner
  * grandpa's telegraph key is on her bookshelf from the start
  * on Christmas Eve, footprints lead from his door across the street
  * her answer and her lights at the end are real Morse too: -.-- . ...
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
import toon_lights as L  # noqa: E402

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
    face=at("and I was the only") - 0.10,
    move=at("I moved") - CUT,
    alone=at("No friends.") - CUT,
    across=at("Across the street,") - CUT,
    clock=at("Every night at") - CUT,
    start=at("they started") - 0.05,
    notw=at("Not twinkling.") - CUT,
    code=at("Short, long...") - CUT,
    gpa=at("When I was eight,") - CUT,
    key=at("Short, long.", 2) - CUT,
    kiddo=at("That's an A,") - CUT,
    pen=at("So I grabbed a pen") - CUT,
    dec=at("A, R, E.") - CUT,
    reveal=at("Are you lonely too?") - CUT,
    nights=at("Every night, the same") - CUT,
    nobody=at("Nobody ever") - CUT,
    grab=at("So on December") - CUT,
    answer=at("and answered.", 0) - CUT,
    switch=at("Long, short, long, long.") - CUT,
    hers=at("Short, short, short.", 1) - CUT,
    yes=at("Yes.") - CUT,
    dark=at("His lights went") - CUT,
    burst=at("Then every single") - CUT,
    eve=at("On Christmas Eve,") - CUT,
    knock=at("Then someone knocked") - CUT,
    ben=at("He was holding") - CUT,
    talk=at("I've been asking") - CUT,
    name=at("His name is") - CUT,
    learned=at("He learned") - CUT,
    thisyear=at("This year,") - CUT,
)
C["endcard"] = end("one word.") + 0.4
DURATION = round(C["endcard"] + 3.4, 2)
C["duration"] = DURATION
C["ten"] = at("ten,")
C["blink"] = at("blinking.", 0) - 0.05            # the lights start
C["blinking"] = at("Blinking.", 1)
C["read"] = at("read it.")
C["kiddo_a"] = at("A, kiddo.")                  # "That's an A"
C["grab_lamp"] = at("grabbed my desk")
C["press"] = at("answered.", 1) + 0.1             # her hand to the switch
C["went_dark"] = at("dark.", 0) - 0.15
C["lit"] = at("lit up") - 0.06
C["knock1"], C["knock2"] = at("knocked") + 0.02, at("knocked") + 0.32
C["open"] = C["ben"] + 0.05
C["offer"] = at("You're the first")
C["word"] = at("one word.")
CUES = C                                           # the name the music and mix scripts look for


# ================================================================= morse schedules
def spoken_els(t0, t1, dot=0.18, dash_max=0.48):
    """the 'short' / 'long' words between t0 and t1, as lamp switchings"""
    ws = [(w, a, b) for (w, a, b) in WORDS if t0 <= a <= t1 and _n(w) in ("short", "long")]
    out = []
    for i, (w, a, b) in enumerate(ws):
        e = "." if _n(w) == "short" else "-"
        nxt = ws[i + 1][1] if i + 1 < len(ws) else a + 1.0
        d = dot if e == "." else min(dash_max, nxt - a - 0.09)
        out.append((a - 0.03, a - 0.03 + d, 0, e))
    return out


def grouped(els, sizes):
    out, k = [], 0
    for gi, n in enumerate(sizes):
        for e in els[k:k + n]:
            out.append((e[0], e[1], gi, e[3]))
        k += n
    return out


CODE1 = grouped(spoken_els(C["code"], C["gpa"]), (2, 3))                 # A R
KEY = grouped(spoken_els(C["key"], C["kiddo"]), (2,))                     # A
ANS = grouped(spoken_els(C["switch"], C["yes"] + 0.2), (4, 1, 3))         # Y E S
HOOK = L.Loop("ARE YOU LONELY TOO", 0.12, t0=-0.08)
NIGHT = L.Loop("ARE YOU LONELY TOO", 0.13, t0=C["blink"])
YES_LOOP = L.Loop("YES", 0.17, t0=C["thisyear"] + 0.4, rest=1.2)
BLINKING = [(C["blinking"] - 0.02, C["blinking"] + 0.26), (C["blinking"] + 0.42, C["blinking"] + 0.72),
            (C["blinking"] + 0.86, C["blinking"] + 1.1)]


def night_lights(t):
    return NIGHT(t) if t >= C["blink"] else 0.0


def lev_of(els):
    return lambda t: L.level(els, t)


# ================================================================= helpers
def base(render, hud=None, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.45)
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


def talk(t, t0, t1, rate=9.0, amt=0.4):
    if t < t0 or t > t1:
        return 0.0
    return amt * abs(math.sin((t - t0) * rate)) * (0.6 + 0.4 * math.sin((t - t0) * 3.1) ** 2)


def chip(text_fn, y=230, a_fn=None, col="#ffe8b0", edge="#d8b45a", size=50):
    """a dark rounded chip at the top (NOVEMBER, 10:00 PM, DEC 23...)"""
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


def timed_chip(txt, t0, t1, **kw):
    return chip(lambda tt: txt, a_fn=lambda tt: bump(tt, t0, t0 + 0.15, t1 - 0.12, t1), **kw)


# ----------------------------------------------------------------- the Morse decoder
DOT_W, DASH_W, EL_GAP, GR_GAP = 28.0, 74.0, 16.0, 60.0


def decoder(els, letters, t0, t1, y=1390, delay=0.28, loop=None, show_letters=True):
    """the HUD: every dot / dash pops in as it is blinked, glowing while the
    light is on; the letter appears over its group once it's complete.
    els [(a, b, group, '.'|'-')], letters [str] (one per group); loop: a
    L.Loop (then els / letters come from it, and time wraps)"""
    if loop is not None:
        els = loop.els
        letters = [ch for ch, a, b in loop.letters]

    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.12, t1)
        if a <= 0:
            return
        tt = t
        if loop is not None:
            tt = -1.0 if t < loop.t0 else (t - loop.t0) % loop.period
        vis = [e for e in els if e[0] <= tt]
        gends = {}
        for e in els:
            gends[e[2]] = max(gends.get(e[2], 0.0), e[1])
        groups = sorted({e[2] for e in vis})
        # layout
        xs, widths = {}, {}
        x = 0.0
        for gi in groups:
            ge = [e for e in vis if e[2] == gi]
            w = sum(DOT_W if e[3] == "." else DASH_W for e in ge) + EL_GAP * (len(ge) - 1)
            xs[gi], widths[gi] = x, w
            x += w + GR_GAP
        total = max(0.0, x - GR_GAP)
        off = W2 - total / 2
        if total > 900:
            off = 1010 - total
        pw = max(300.0, min(1000.0, total + 100))
        cv.drawPath(SS.rrect(W2 - pw / 2, y - 140, pw, 190, 36), SS.fill("#06081a", 0.6 * a))
        cv.drawPath(SS.rrect(W2 - pw / 2, y - 140, pw, 190, 36), SS.stroke("#ffe08a", 2.5, a=0.5 * a))
        cv.save()
        cv.clipRect(L.skia.Rect.MakeLTRB(W2 - pw / 2 + 6, y - 150, W2 + pw / 2 - 6, y + 60))
        for gi in groups:
            ge = [e for e in vis if e[2] == gi]
            ex = off + xs[gi]
            for j, e in enumerate(ge):
                k = ease_out(clamp((tt - e[0]) / 0.12))
                on = L.level([e], tt)
                col = L.BULBS[(gi * 3 + j) % len(L.BULBS)]
                w = DOT_W if e[3] == "." else DASH_W
                sc = lerp(1.6, 1.0, k) * (1 + 0.15 * on)
                with SS.Xf(cv, ex + w / 2, y, s=sc):
                    if on > 0.05:
                        cv.drawPath(SS.rrect(-w / 2 - 10, -24, w + 20, 48, 24), SS.fill(col, 0.5 * on * a, blur=12))
                    cv.drawPath(SS.rrect(-w / 2, -14, w, 28, 14), SS.fill(L.mix("#f4f0e4", col, on), a * k))
                ex += w + EL_GAP
            if show_letters and gi < len(letters) and tt >= gends[gi] + delay:
                lk = ease_out(clamp((tt - gends[gi] - delay) / 0.2))
                cx = off + xs[gi] + widths[gi] / 2
                with SS.Xf(cv, cx, y - 62, s=lerp(1.8, 1.0, lk)):
                    SS.text(cv, letters[gi], 0, 0, SS.F_XBOLD, 68, "#ffe066", a=a * lk, outline="#1a1206", ow=6)
        cv.restore()
    return fn


def typed_line(chars, y=330, size=92, t1=1e9, col="#ffe066"):
    """[(char, t)] -> the decoded message typing itself out at the top"""
    def fn(cv, t):
        if t > t1:
            return
        shown = "".join(ch for ch, tc in chars if tc <= t)
        if not shown:
            return
        a = 1 - ramp(t, t1 - 0.12, t1)
        f = R_._font(SS.F_XBOLD, size)
        w = f.measureText(shown)
        x = W2 - w / 2
        cv.drawPath(SS.rrect(W2 - w / 2 - 40, y - size * 0.95, w + 80, size * 1.3, 30), SS.fill("#06081a", 0.55 * a))
        last = chars[[i for i, (ch, tc) in enumerate(chars) if tc <= t][-1]][1]
        for i, ch in enumerate(shown):
            cw = f.measureText(ch)
            pop = 1.0 if i < len(shown) - 1 else ease_out(clamp((t - last) / 0.15))
            with SS.Xf(cv, x + cw / 2, y - size * 0.3, s=lerp(1.6, 1.0, pop)):
                SS.text(cv, ch, 0, size * 0.3, SS.F_XBOLD, size, col, a=a, outline="#1a1206", ow=7)
            x += cw
    return fn


# ----------------------------------------------------------------- sets
def street(t, hud=None, **kw):
    return base(L.render_street, hud=hud, **kw)


def room(t, hud=None, **kw):
    return base(L.render_room, hud=hud, **kw)


def radio(t, hud=None, **kw):
    return base(L.render_radio, hud=hud, **kw)


def table(t, hud=None, **kw):
    st = dict(bg="xmas")
    st.update(kw)
    return base(L.render_table, hud=hud, **st)


def nora(**kw):
    d = dict(who="nora", seated=True, s=L.SEAT_S, z=2)
    d.update(kw)
    return d


def ben(**kw):
    d = dict(who="ben", x=2440, s=0.6, snow=1.0)
    d.update(kw)
    return d


def gpa(**kw):
    d = dict(who="grandpa", x=640, y=930, s=0.56, bot=640, arms="tap")
    d.update(kw)
    return d


def little(**kw):
    d = dict(kid=True, x=330, y=1010, s=0.62, bot=720)
    d.update(kw)
    return d


KEY_COL = "#ff9aa6"
HOOK_HUD = decoder(None, None, -1.0, C["move"], loop=HOOK, y=1580)


# ================================================================= the shots
def h_lights(u, t):
    """the hook: out of her window, the string of lights blinking across the street"""
    cam = cam_path([(0.0, (540, 830, 0.8)), (C["face"], (540, 760, 1.5))], t)
    return street(t, hud=[HOOK_HUD], cam=cam, his=HOOK, frame=1.0, mugs=1, tw=t)


def h_face(u, t):
    """her face in the dark, the light blinking on it: only she can read it"""
    cam = move((1090, 1010, 2.45), (1090, 1000, 2.75), C["face"], C["move"], t)
    lev = HOOK(t)
    return room(t, hud=[HOOK_HUD], cam=cam, his=HOOK, key=KEY_COL, key_k=0.55 * lev,
                people=[nora(arms="write", look=-0.75, turn=-0.45, smile=0.25 * ramp(t, C["read"], C["read"] + 0.3),
                             brow=0.2)])


def s_move(u, t):
    t0 = C["move"]
    cam = move((1240, 990, 1.25), (1240, 1000, 1.38), t0, C["alone"], t)
    return room(t, hud=[timed_chip("NOVEMBER", t0, C["alone"])], cam=cam, his=0.0, lamp=1.0, boxes=3,
                people=[nora(seated=False, x=1240, fy=1545, s=0.62, arms="carton", look=-0.3, turn=-0.15, k=1.0,
                             smile=0.1)])


def s_alone(u, t):
    t0 = C["alone"]
    cam = move((760, 990, 0.72), (1090, 1000, 1.55), t0, C["across"] + 0.2, t)
    sad = ramp(t, at("alone."), at("alone.") + 0.4)
    return room(t, hud=[timed_chip("1st CHRISTMAS · ALONE", at("My first") - 0.05, C["across"], size=44)],
                cam=cam, his=0.0, lamp=0.6, boxes=2,
                people=[nora(arms="cocoa", look=-0.2, lookv=0.5, turn=-0.25, brow=0.4 * sad, steam=0.6,
                             eyes_closed=0.25 * sad)])


def s_across(u, t):
    t0 = C["across"]
    cam = cam_path([(t0, (540, 980, 0.62)), (at("one window"), (540, 900, 0.72)), (C["clock"], (540, 760, 1.3))], t)
    return street(t, cam=cam, his=1.0, tw_k=0.15, frame=1.0, mugs=1)


def s_clock(u, t):
    t0 = C["ten"]
    k = ease_out(ramp(t, t0, t0 + 0.2))
    txt = "9:59" if t < t0 else "10:00"
    sc = 1.35 * (1 + 0.12 * (1 - k) * (t >= t0))
    return table(t, cam=WD.Camera(540, 960, 1.0), bg="xmas",
                 items=[lambda cv, tt: L.alarm_clock(cv, 540, 980, sc * 1.45, txt, glow=1.0)],
                 bloom=0.6, flash=flash(t, t0, 0.15, 0.12))


def s_start(u, t):
    cam = move((540, 750, 1.55), (540, 750, 1.8), C["start"], C["notw"], t)
    return street(t, cam=cam, his=night_lights)


def s_notw(u, t):
    cam = move((540, 745, 2.0), (540, 745, 2.25), C["notw"], C["code"], t)
    if t < C["blinking"] - 0.05:
        return street(t, cam=cam, his=0.8, tw_k=1.0)
    return street(t, cam=shake(cam, t, hit(t, C["blinking"], 5)), his=lambda tt: L.level(BLINKING, tt))


CODE_HUD = decoder(CODE1, ["A", "R"], C["code"], C["gpa"])


def s_code(u, t):
    cam = move((540, 745, 1.85), (540, 745, 2.1), C["code"], C["gpa"], t)
    return street(t, hud=[CODE_HUD], cam=cam, his=lev_of(CODE1))


def s_gpa(u, t):
    t0 = C["gpa"]
    cam = move((470, 1060, 1.45), (500, 1040, 1.7), t0, C["key"], t)
    pr = L.Loop("SOS", 0.12, t0=t0 + 0.3)(t)
    return radio(t, hud=[timed_chip("AGE 8", t0 + 0.15, C["key"])], cam=cam, signal=pr, press=pr,
                 people=[gpa(press=pr, look=-0.5, smile=0.6, turn=-0.1),
                         little(look=0.7, smile=0.9, lookv=-0.2)])


KEY_HUD = decoder(KEY, ["A"], C["key"], C["pen"], delay=10.0)
KEY_A = decoder(KEY, ["A"], C["kiddo_a"] - 0.02, C["pen"], delay=-10.0)


def s_key(u, t):
    lev = L.level(KEY, t)
    cam = move((560, 1180, 1.0), (560, 1170, 1.12), C["key"], C["kiddo"], t)
    return table(t, hud=[KEY_HUD], cam=cam, bg="sepia", sepia=0.85,
                 items=[lambda cv, tt: L.telegraph_key(cv, 500, 1320, 2.1, press=lev)],
                 hands=[dict(who="grandpa", x=760, y=1050 + 34 * lev, rot=-150, s=1.0, open_k=0.15, flip=True)],
                 key_k=0.25)


def s_kiddo(u, t):
    t0 = C["kiddo"]
    cam = move((470, 1010, 1.75), (480, 1020, 1.95), t0, C["pen"], t)
    m = talk(t, at("That's"), end("kiddo."))
    return radio(t, hud=[KEY_HUD, KEY_A], cam=cam, signal=0.2, press=0.0,
                 people=[gpa(look=-0.9, turn=-0.35, smile=0.9, mouth=m, press=0.0),
                         little(look=0.8, lookv=-0.4, smile=1.0, mouth=0.25 * ramp(t, C["kiddo_a"], C["kiddo_a"] + 0.2))])


def s_pen(u, t):
    t0 = C["pen"]
    cam = move((1090, 1030, 1.7), (1090, 1010, 2.05), t0, C["dec"], t)
    lev = night_lights(t)
    return room(t, cam=cam, his=night_lights, key=KEY_COL, key_k=0.5 * lev,
                people=[nora(arms="write", k=ramp(t, at("grabbed") - 0.1, at("grabbed") + 0.3),
                             scribble=ramp(t, at("wrote"), at("wrote") + 0.2), look=-0.75, turn=-0.45, brow=0.3)])


MSG = ["ARE", "YOU", "LONELY", "TOO?"]
_letter_words = [w for w in WORDS if C["dec"] <= w[1] < C["reveal"]]
LETTER_T = [w[1] for w in _letter_words]          # A R E Y O U L O N E L Y T O O
TYPED = []
_i = 0
for _w in MSG:
    for _ch in _w:
        if _ch == "?":
            TYPED.append(("?", C["reveal"] - 0.25))
        else:
            TYPED.append((_ch, LETTER_T[_i]))
            _i += 1
    TYPED.append((" ", TYPED[-1][1] + 0.01))


def s_dec(u, t):
    """the notepad: dots, dashes, and the letters under them"""
    rows, i = [], 0
    pen = None
    for r, w in enumerate(MSG):
        row = []
        for ch in w:
            if ch == "?":
                tl = C["reveal"] - 0.25
            else:
                tl = LETTER_T[i]
                i += 1
            ck = ramp(t, tl - 0.3, tl - 0.04)
            lk = ramp(t, tl, tl + 0.22)
            row.append((L.MORSE[ch], ch, ck, lk))
            if tl - 0.3 <= t < tl + 0.2:
                pen = (r, len(row) - 1, w)
        rows.append(row)
    cy = keyed_y(t)
    cam = WD.Camera(540, cy, 1.08, k=0.6)
    items = [lambda cv, tt: L.notepad(cv, 540, 1000, 1.25, rot=-2, rows=rows, title="10:00 pm")]
    return table(t, hud=[typed_line(TYPED, t1=C["reveal"] + 0.02)], cam=cam, bg="xmas", items=items, bloom=0.5)


def keyed_y(t):
    ks = [(C["dec"], 860.0), (LETTER_T[3], 900.0), (LETTER_T[6], 1060.0), (LETTER_T[12], 1200.0),
          (C["reveal"], 1240.0)]
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t0 <= t <= t1:
            return lerp(v0, v1, ease_io((t - t0) / max(1e-6, t1 - t0)))
    return ks[-1][1]


def s_reveal(u, t):
    t0 = C["reveal"]
    cam = move((1090, 990, 2.55), (1090, 985, 2.85), t0, C["nights"], t)
    lev = night_lights(t)
    return room(t, cam=cam, his=night_lights, key=KEY_COL, key_k=0.55 * lev,
                people=[nora(arms="heart", k=ramp(t, t0 + 0.2, t0 + 0.7), look=-0.7, turn=-0.4, brow=0.5,
                             tear=0.5 * ramp(t, t0 + 0.6, t0 + 1.4), smile=0.1)])


def date_chip(t):
    t0, t1 = C["nights"], C["nobody"]
    d = int(round(lerp(3, 22, ease_in(ramp(t, t0 + 0.1, t1 - 0.2)))))
    return "DEC %d" % d


def s_nights(u, t):
    t0 = C["nights"]
    cam = move((540, 790, 1.15), (540, 770, 1.32), t0, C["nobody"], t)
    return street(t, hud=[chip(date_chip, a_fn=lambda tt: bump(tt, t0, t0 + 0.15, C["nobody"] - 0.1, C["nobody"]))],
                  cam=cam, his=night_lights, frame=1.0, mugs=1, moon=True)


def s_nobody(u, t):
    t0 = C["nobody"]
    cam = move((540, 820, 1.35), (540, 900, 0.66), t0, C["grab"], t)
    return street(t, cam=cam, his=night_lights, others=lerp(1.0, 0.0, ramp(t, t0 + 0.15, C["grab"] - 0.3)))


def s_grab(u, t):
    t0 = C["grab"]
    g = C["grab_lamp"]
    lift = ramp(t, g - 0.1, g + 0.35)
    walk = ramp(t, g + 0.5, C["answer"] + 0.1)
    x = lerp(70, 300, ease_io(walk))
    cam = move((60, 990, 1.05), (300, 985, 1.15), t0, C["answer"], t)
    walking = 0.02 < walk < 0.98
    p = nora(seated=False, x=x, fy=1545, s=0.62, arms="lamp" if lift > 0 else "side", k=lift if lift > 0 else 1.0,
             look=0.6, turn=0.35 if walking else 0.2, pose="walk" if walking else "stand", ph=t * 1.5,
             brow=0.3, smile=0.2 * lift)
    return room(t, hud=[timed_chip("DEC 23", t0 + 0.1, C["answer"])], cam=cam, his=night_lights,
                lamp=1.0 if lift <= 0 else 0.0, lamp_pos="desk" if lift <= 0 else "none", people=[p])


def s_answer(u, t):
    t0 = C["answer"]
    cam = move((600, 960, 1.25), (640, 980, 1.42), t0, C["switch"], t)
    return room(t, cam=cam, his=night_lights, lamp=0.0, lamp_pos="sill",
                people=[dict(who="nora", back=True, x=620, s=0.62, legs=True,
                             reach=ramp(t, C["press"] - 0.3, C["press"] + 0.25), reach_xy=(270, 520))])


ANS_HUD = decoder(ANS, ["Y", "E", "S"], C["switch"], C["yes"] + 0.05, y=1640)
HER = lev_of(ANS)


def s_switch(u, t):
    """her finger on the lamp's switch: long, short, long, long. short."""
    lev = HER(t)
    cam = move((560, 1000, 1.0), (560, 980, 1.08), C["switch"], C["hers"], t)

    def finger(cv, tt):
        bx, by_ = 430 + 56 * 2.4, 1380 - 22 * 2.4
        L.S.point_hand(cv, bx + 4, by_ - 14 + 10 * HER(tt), 2.1, 215, L.NORA, press=HER(tt))
    return table(t, hud=[ANS_HUD], cam=cam, bg="xmas", key_k=0.0,
                 items=[lambda cv, tt: L.big_lamp(cv, 430, 1380, 2.4, on=HER(tt), beam=1.0), finger],
                 bloom=0.7, exposure=lerp(0.8, 1.05, lev))


def s_hers(u, t):
    cam = move((540, 760, 1.5), (540, 760, 1.7), C["hers"], C["yes"], t)
    return street(t, hud=[ANS_HUD], cam=cam, side="hers", her=HER, her_room=0.1)


def s_yes(u, t):
    t0 = C["yes"]
    cam = move((540, 800, 1.2), (540, 780, 1.3), t0, C["dark"], t)
    return street(t, cam=shake(cam, t, hit(t, at("Yes."), 6)), his=night_lights, frame=1.0, mugs=1, lamp_sill=1.0,
                  her=1.0, flash=flash(t, at("Yes."), 0.2, 0.18))


def s_dark(u, t):
    t0 = C["dark"]
    cam = move((540, 770, 1.3), (540, 755, 1.75), t0, C["burst"], t)
    off = C["went_dark"]
    return street(t, cam=cam, his=lambda tt: night_lights(tt) if tt < off else 0.0, frame=1.0, mugs=1, lamp_sill=1.0,
                  her=1.0, others=0.0, exposure=lerp(1.0, 0.85, ramp(t, off, off + 0.6)))


def s_burst(u, t):
    t0 = C["lit"]
    k = ramp(t, t0, t0 + 0.12)
    cam = move((540, 755, 1.75), (540, 760, 1.95), C["burst"], t0, t)
    if t >= t0:
        cam = move((540, 760, 2.15), (540, 770, 1.6), t0, C["eve"], t)
        cam = shake(cam, t, hit(t, t0, 10))

    def burst(cv, tt):
        sc = cam.zoom
        x, y = cam.to_screen(1.0, 540, 740)
        SS.sparkle_burst(cv, x, y, 520, ramp(tt, t0 + 0.05, t0 + 1.1), n=18, seed=3)
    return street(t, hud=[burst], cam=cam, his=k, extra=k, sil=ramp(t, t0 + 0.4, t0 + 0.8), frame=1.0, mugs=1,
                  lamp_sill=1.0, her=1.0, others=0.0, flash=flash(t, t0, 0.3, 0.45), bloom=0.75)


def s_eve(u, t):
    t0 = C["eve"]
    cam = cam_path([(t0, (540, 760, 1.55)), (at("dark.", 1) - 0.3, (540, 775, 1.45)), (C["knock"] - 0.2, (620, 1560, 0.9))], t)
    return street(t, hud=[timed_chip("DEC 24 · CHRISTMAS EVE", t0 + 0.05, C["knock"], size=44)], cam=cam, his=0.0,
                  others=0.3, frame=1.0, mugs=1, foot=ramp(t, at("dark.", 1) - 0.2, C["knock"] - 0.1))


def knock_k(t):
    return max(math.exp(-max(0.0, t - C["knock1"]) * 14) * (t >= C["knock1"]),
               math.exp(-max(0.0, t - C["knock2"]) * 14) * (t >= C["knock2"]))


def s_knock(u, t):
    t0 = C["knock"]
    cam = move((2440, 1000, 1.15), (2440, 990, 1.4), t0, C["ben"], t)
    kk = knock_k(t)
    return room(t, cam=shake(cam, t, 6 * kk), knock=kk, peep=ramp(t, C["knock1"], C["knock1"] + 0.3), his=0.0,
                key_k=0.0)


def s_ben(u, t):
    t0 = C["open"]
    door = ramp(t, t0, t0 + 0.7)
    cam = move((2440, 980, 1.4), (2440, 900, 2.05), t0 + 0.3, C["talk"], t)
    return room(t, cam=cam, door=door, his=0.0, key_k=0.0,
                hall=[ben(arms="cocoa2", smile=lerp(0.3, 0.9, ramp(t, t0 + 0.6, t0 + 1.2)), look=-0.1, blush=0.3,
                          brow=-0.1)])


def s_talk(u, t):
    t0 = C["talk"]
    cam = move((2440, 870, 2.5), (2440, 860, 2.85), t0, C["name"], t)
    m = max(talk(t, at("I've"), end("Christmases.")), talk(t, at("You're"), end("answered.", 2)))
    return room(t, cam=cam, door=1.0, his=0.0, key_k=0.0,
                hall=[ben(arms="cocoa2", offer=ramp(t, C["offer"], C["offer"] + 0.6), mouth=m,
                          smile=0.6 + 0.3 * ramp(t, C["offer"], C["offer"] + 0.5), blush=0.5, look=-0.05,
                          brow=-0.2, tilt=-3)])


def label(text_, x, y, t0, t1, size=48):
    def fn(cv, t):
        a = bump(t, t0, t0 + 0.2, t1 - 0.15, t1)
        if a <= 0:
            return
        yy = y + (1 - ease_out(ramp(t, t0, t0 + 0.3))) * 30
        w = SS.rich_width(text_, size, SS.F_XBOLD) + 60
        cv.drawPath(SS.rrect(x - w / 2, yy - 42, w, 84, 42), SS.fill("#0a0c18", 0.75 * a))
        cv.drawPath(SS.rrect(x - w / 2, yy - 42, w, 84, 42), SS.stroke("#d8b45a", 3, a=0.85 * a))
        SS.rich(cv, text_, x - w / 2 + 30, yy + 16, size, "#ffe8b0", SS.F_XBOLD, a=a)
        cv.drawPath(SS.poly([(x - 16, yy + 42), (x + 16, yy + 42), (x, yy + 66)]), SS.fill("#0a0c18", 0.75 * a))
    return fn


def s_name(u, t):
    t0 = C["name"]
    cam = move((560, 960, 1.3), (560, 950, 1.42), t0, C["learned"], t)
    bx, by_ = cam.to_screen(1.0, 720, 760)
    return room(t, hud=[label("BEN", bx, by_ - 80, at("Ben.") - 0.1, C["learned"])], cam=cam, his=0.0, extra=1.0,
                lamp=1.0, lamp_pos="sill", mugs=0, key_k=0.0,
                people=[nora(seated=False, x=400, fy=1545, s=0.62, arms="cocoa", turn=0.35, look=0.8, smile=0.8,
                             blush=0.5, mug_col="#c8343c", mug_pat="flake"),
                        dict(who="ben", x=730, fy=1545, s=0.62, legs=True, arms="cocoa", turn=-0.35, look=-0.8,
                             smile=0.9, blush=0.4, beanie=False, z=1)])


def s_learned(u, t):
    t0 = C["learned"]
    cam = move((560, 1000, 1.0), (560, 960, 1.12), t0, C["thisyear"], t)
    return table(t, cam=cam, bg="hall",
                 items=[lambda cv, tt: L.morse_book(cv, 290, 1500, 0.72, rot=9),
                        lambda cv, tt: L.morse_chart(cv, 600, 900, 1.12, rot=-3, notes=1.0)],
                 key_k=0.25)


YES_HUD = decoder(None, None, C["thisyear"] + 0.3, C["endcard"] + 1.2, loop=YES_LOOP, y=1390)


def s_end(u, t):
    t0 = C["thisyear"]
    cam = cam_path([(t0, (540, 770, 1.65)), (C["word"], (540, 800, 1.15)), (DURATION, (540, 920, 0.8))], t)
    return street(t, hud=[YES_HUD, timed_chip("THIS YEAR", t0 + 0.05, at("They only"))], cam=cam, side="hers",
                  her=0.0, her_room=0.75, her_string=1.0, her_lights=YES_LOOP, sil2=ramp(t, t0 + 0.3, t0 + 0.9),
                  exposure=lerp(1.0, 0.8, ease_io(ramp(t, C["endcard"] + 0.3, C["endcard"] + 1.4))))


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
        S_(0.0, c["face"], h_lights, "hook: across the street, a string of lights blinking Morse"),
        S_(c["face"], c["move"], h_face, "hook: her face in the blinking light; only she can read it"),
        S_(c["move"], c["alone"], s_move, "November: moving boxes"),
        S_(c["alone"], c["across"], s_alone, "no friends; one mug; first Christmas alone"),
        S_(c["across"], c["clock"], s_across, "across the street: one window, a string of lights"),
        S_(c["clock"], c["start"], s_clock, "the clock: 9:59 -> 10:00"),
        S_(c["start"], c["notw"], s_start, "the lights start blinking"),
        S_(c["notw"], c["code"], s_notw, "not twinkling: blinking"),
        S_(c["code"], c["gpa"], s_code, "short, long... short, long, short"),
        S_(c["gpa"], c["key"], s_gpa, "flashback: grandpa's radio shack, her at eight"),
        S_(c["key"], c["kiddo"], s_key, "the key: short, long"),
        S_(c["kiddo"], c["pen"], s_kiddo, "that's an A, kiddo"),
        S_(c["pen"], c["dec"], s_pen, "she grabs a pen"),
        S_(c["dec"], c["reveal"], s_dec, "the notepad: A R E  Y O U  L O N E L Y  T O O"),
        S_(c["reveal"], c["nights"], s_reveal, "are you lonely too?"),
        S_(c["nights"], c["nobody"], s_nights, "every night the same question: DEC 3 .. 22"),
        S_(c["nobody"], c["grab"], s_nobody, "nobody answered: the other windows go dark"),
        S_(c["grab"], c["answer"], s_grab, "Dec 23: she grabs her desk lamp"),
        S_(c["answer"], c["switch"], s_answer, "the lamp on the sill; she reaches for the switch"),
        S_(c["switch"], c["hers"], s_switch, "her finger on the switch: -.-- ."),
        S_(c["hers"], c["yes"], s_hers, "her window from his side: ..."),
        S_(c["yes"], c["dark"], s_yes, "YES"),
        S_(c["dark"], c["burst"], s_dark, "his lights went dark"),
        S_(c["burst"], c["eve"], s_burst, "then every single bulb at once; he waves"),
        S_(c["eve"], c["knock"], s_eve, "Christmas Eve: his window dark; footprints in the snow"),
        S_(c["knock"], c["ben"], s_knock, "a knock at her door"),
        S_(c["ben"], c["talk"], s_ben, "Ben, two hot chocolates"),
        S_(c["talk"], c["name"], s_talk, "two Christmases; you're the first who answered"),
        S_(c["name"], c["learned"], s_name, "his name is Ben"),
        S_(c["learned"], c["thisyear"], s_learned, "he learned Morse code just to ask"),
        S_(c["thisyear"], DURATION, s_end, "this year her window blinks YES; end card"),
    ]
    hook = dict(t1=c["face"] + 0.05, lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=62, spans=[("My neighbor's", WHITE)], cx=W2, cy=170, stroke=8)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=88, spans=[("CHRISTMAS LIGHTS", YELLOW)], cx=W2, cy=270,
                               stroke=10, emoji=("💡", 76))),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=62, spans=[("were sending me", WHITE)], cx=W2, cy=370, stroke=8)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=88, spans=[("a SECRET MESSAGE", YELLOW)], cx=W2, cy=470,
                               stroke=10, emoji=("🤫", 76))),
    ])
    overlays = [
        dict(t0=at("and I was the only") - 0.05, t1=c["move"], anim="pop",
             item=dict(font=E.F_XBOLD, size=62, text="...and I was the only one", cx=W2, cy=230, stroke=8,
                       fill=WHITE)),
        stamp(at("read it.") - 0.1, c["move"], "who could READ IT", col=YELLOW, cy=350, size=88, emoji=("👀", 76)),
        dict(t0=0.0, t1=c["move"], anim="fade", item=dict(font=E.F_SEMI, size=36, text="THE BLINKING LIGHTS",
                                                         cx=W2, cy=80, stroke=4, fill=WHITE)),
        stamp(c["notw"] + 0.1, c["blinking"] - 0.08, "NOT TWINKLING", col=WHITE, cy=380, size=92, anim="pop"),
        stamp(c["blinking"] - 0.04, c["code"], "BLINKING", col=YELLOW, cy=380, size=120, emoji=("💡", 100)),
        stamp(at("Morse code.") - 0.05, c["key"], "MORSE CODE", col=YELLOW, cy=420, size=104, emoji=("📻", 88)),
        stamp(c["reveal"] + 0.05, c["nights"], "ARE YOU", col=WHITE, cy=300, size=104),
        stamp(at("lonely too?") - 0.02, c["nights"], "LONELY TOO?", col=YELLOW, cy=420, size=116, emoji=("🥺", 96)),
        stamp(at("Nobody ever") + 0.2, c["grab"], "NOBODY ANSWERED", col=WHITE, cy=380, size=86),
        stamp(at("Yes.") - 0.04, c["dark"], "YES", col=YELLOW, cy=420, size=200, emoji=("💡", 150)),
        stamp(c["lit"] + 0.1, c["eve"], "EVERY. SINGLE. BULB.", col=YELLOW, cy=380, size=70),
        stamp(c["knock1"] - 0.02, c["ben"], "KNOCK KNOCK", col=WHITE, cy=420, size=104, emoji=("🚪", 88)),
        stamp(at("two hot") - 0.05, c["talk"], "TWO HOT CHOCOLATES", col=YELLOW, cy=380, size=80, emoji=("☕", 72)),
        stamp(at("two Christmases.") - 0.05, at("You're the first"), "2 CHRISTMASES", col=WHITE, cy=330, size=90,
              emoji=("🎄", 80)),
        stamp(at("the first one") + 0.1, c["name"], "THE FIRST ONE", col=YELLOW, cy=330, size=96, emoji=("❤️", 80)),
        stamp(at("just to ask.") - 0.05, c["thisyear"], "JUST TO ASK", col=YELLOW, cy=300, size=104, emoji=("🥹", 88)),
        stamp(c["word"] - 0.05, c["endcard"], "YES", col=YELLOW, cy=420, size=200, emoji=("💡", 150)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.4, item=dict(font=E.F_XBOLD, size=100, text="The Blinking", cx=W2, cy=330, stroke=8,
                                   fill=YELLOW)),
        dict(t=t0 + 0.55, item=dict(font=E.F_XBOLD, size=100, text="Lights", cx=W2, cy=450, stroke=8, fill=YELLOW,
                                    emoji=("💡", 86))),
        dict(t=t0 + 1.4, item=dict(font=E.F_XBOLD, size=56, text="Tag someone who'd", cx=W2, cy=1560, stroke=5,
                                   fill=WHITE)),
        dict(t=t0 + 1.55, item=dict(font=E.F_XBOLD, size=56, text="blink back", cx=W2, cy=1640, stroke=5,
                                    fill=WHITE, emoji=("✨", 54))),
    ])
    mute = [(0.0, c["move"]),
            (c["notw"], c["code"]),
            (c["dec"], c["reveal"]),
            (c["reveal"], c["nights"]),
            (c["switch"], c["yes"]),
            (at("Yes."), c["dark"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1600, overlays=overlays, caption_mute=mute)


EDIT = build()
