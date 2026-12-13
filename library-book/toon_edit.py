"""Grandpa's Library Book: a one-off 2D animated short in the style of The
Umbrella Girl, The Paper Planes, The First Date, The Lost Ring, The Snow Heart,
The Last Bus, The Night Shift Notes, The Rival and The Red Thread.

Every frame is drawn in code (tools/toon_book.py, on top of the renderer and
the faces and hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Nora, 16)
  HOOK      pencil notes writing themselves in the margin of an old book, in
            two hands; the DATE DUE card: 1976.
  FOUND     the bottom shelf of the library: an old green copy of Jane Eyre.
            Nobody had borrowed it since 1976.
  NOTES     page 23: an underlined line, and in the margin, in pencil: "Whoever
            underlined this... you have good taste."  Three pages later:
            "Whoever wrote that... you have terrible handwriting."  "Rude. But
            fair."  They kept going, the whole book, every week.  He drew a
            little flower; she drew a little star.  On the last page, next to
            "Reader, I married him": "Saturday. The fountain in the park. I'll
            wear a blue scarf."  No answer.
  GRANDMA   Nora shows it to her grandma, who turns the pages, goes quiet, and
            cries: "That's your grandpa's handwriting."  And the little stars
            were hers: they fell in love in this book before they ever met.
            1976: he waits at the fountain in a blue scarf; she just... went.
  ENDING    his empty armchair, the scarf over its arm.  They borrow the book
            one last time and Grandma finally writes back: "Yes. Every Saturday
            since."  They put it back on the shelf for whoever finds it next.

Hidden clues, for rewatchers
  * the photo on Grandma's fridge (in the kitchen shot, before she cries): a
    young couple at a fountain, Dec. '76, him in a blue scarf
  * Grandma's shopping list on the fridge ends with a little star, and it is
    in the same handwriting as the star notes
  * Grandma and June (the star notes) have the same grey-blue eyes and the same
    English accent
  * every stamp on the DATE DUE card is a Saturday; the last one is Dec 4 1976,
    the Saturday before the fountain
  * in the 1976 scenes everything is faded except the blue scarf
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
import toon_book as K  # noqa: E402

R_ = K.R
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


def _display_words():
    """the captions: numbers as figures ("1976", "23")"""
    out = []
    i = 0
    while i < len(WORDS):
        w, a, b = WORDS[i]
        if _n(w) == "nineteen" and i + 1 < len(WORDS) and _n(WORDS[i + 1][0]).startswith("seventy-six"):
            out.append(("1976.", a, WORDS[i + 1][2]))
            i += 2
            continue
        if _n(w) == "twenty-three":
            out.append(("23,", a, b))
            i += 1
            continue
        out.append((w, a, b))
        i += 1
    return out


CAP_WORDS = _display_words()

CUT = 0.10
C = dict(
    found=at("I found") - CUT,
    nobody=at("Nobody") - CUT,
    card=at("since") - 0.12,
    page=at("On page") - CUT,
    margin=at("And in the margin") - CUT,
    three=at("Three pages") - CUT,
    whoever2=at("Whoever", 1) - 0.3,
    kept=at("They kept") - CUT,
    week=at("Every week") - CUT,
    signed=at("They never") - CUT,
    star=at("She drew") - 0.12,
    last=at("And on the very") - CUT,
    saturday=at("Saturday.") - 0.3,
    that=at("That was it") - CUT,
    know=at("I had to know") - CUT,
    showed=at("So I showed") - CUT,
    turned=at("She turned") - CUT,
    quiet=at("and went quiet") - CUT,
    crying=at("Then she started") - CUT,
    grandpa=at("That's your") - CUT,
    photo=at("handwriting.", 1) - 0.05,
    stars=at("And the little stars") - CUT,
    hers=at("were hers") - 0.22,
    fifty=at("Fifty years ago,", 1) - CUT,
    never=at("I never wrote") - CUT,
    just=at("I just") - CUT,
    went=at("went.", 2) - 0.18,
    gone=at("Grandpa's been") - CUT,
    borrowed=at("So we borrowed") - CUT,
    card2=at("one last time") - 0.35,
    fin=at("and Grandma finally") - CUT,
    put=at("Then we put") - CUT,
)
C["endcard"] = end("next.", 1) + 0.45
DURATION = round(C["endcard"] + 3.6, 2)
C["duration"] = DURATION
C["hook_b"] = 1.42                                # the hook: her reply starts
C["hook_pull"] = 2.55                             # the camera pulls back off the page
C["hook_card"] = 3.28                             # the DATE DUE card
C["hook_thump"] = at("ago.") + 0.02               # 1976 thumps down
C["reach"] = at("bottom") - 0.05                  # her hand reaches the book
C["puff"] = C["nobody"] + 0.35                    # she blows the dust off
C["circle"] = at("nineteen") - 0.05               # the last stamp, circled
C["slam1"] = at("seventy-six.") + 0.6             # her own stamp, 2026
C["flip23"] = C["page"] + 0.15
C["underline"] = at("underlined") - 0.05
C["sam1"] = at("Whoever") - 0.02
C["flipA"] = at("pages") + 0.05
C["june1"] = at("Whoever", 1) + 0.02
C["rude"] = at("Rude.") - 0.05
C["flower"] = at("flower.") - 0.25
C["starpt"] = at("star.") - 0.25
C["married"] = at("Reader,") - 0.05
C["noans"] = at("No answer.") - 0.05
C["slide"] = at("showed") + 0.1
C["tears"] = at("crying.") - 0.15
C["match"] = C["hers"]
C["split"] = at("fell") - 0.25
C["turnto"] = at("went.", 2) + 0.05
C["slam2"] = at("last time") + 0.02
C["yes"] = at("Yes.") - 0.1
C["since"] = at("Every Saturday") - 0.05
C["push"] = C["put"] + 0.15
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


def cam_lerp(a, b, k, rot=0.0, par=1.0):
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z, k=par, rot=rot)


def cam_path(keys, t, par=1.0):
    """keys [(t, (cx, cy, zoom))]: eased moves between them"""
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
    """piecewise-linear value through keys [(t, v)]"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return lerp(v0, v1, (t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]


def dur(a, b):
    return C[b] - C[a]


def chars(lines):
    return K.CF.chars(lines)


def write_keys(lines, spans):
    """progress keys for a note: spans [(t0, t1)] -- one per line, written
    in that window (the pen rests between them)"""
    keys = []
    n = 0
    for li, (t0, t1) in enumerate(spans):
        keys.append((t0, n))
        n += len(lines[li]) + 1
        keys.append((t1, n))
    return keys


BOOK = (540.0, 960.0)          # the gutter, in the book shots' world
RX = BOOK[0] + K.PAGE_W - K.TXT_OUT + 26      # where notes start in a right page's margin
LX = BOOK[0] - K.PAGE_W + 26                  # ... and in a left page's
TOP = BOOK[1] - K.PAGE_H / 2


def under_y(spec, text):
    """page-local y of the line where `text` starts"""
    full = "\n".join(spec.get("paras", ()))
    s0 = full.find(text)
    for (w, x0, x1, y, c0, c1) in K.layout_page(spec):
        if c1 > s0:
            return y
    return 400.0


def pair(num, idx, y0=250, pa=1e9, pb=1e9, da=1.0, db=1.0, gap=80):
    """a note and its reply (MONTAGE[idx]) in page num's outer margin"""
    a_lines, a_who, b_lines, b_who = K.MONTAGE[idx]
    x = K.margin_x(num)
    sa = 38 if a_who == "sam" else 33
    n1 = K.note(a_lines, a_who, x, y0, progress=pa, doodle_k=da, name=a_who)
    n2 = K.note(b_lines, b_who, x + 6, y0 + len(a_lines) * sa * 1.12 + gap, progress=pb, doodle_k=db, name=b_who)
    return [n1, n2]


def mpage(num):
    """a page somewhere in the middle of the book: printed text and a note pair"""
    return K.page(num, notes=pair(num, (num // 2 + num) % len(K.MONTAGE), y0=230 + 60 * (num % 3)))


def spread_of(left_num):
    return mpage(left_num), mpage(left_num + 1)


def book(left, right, flip=0.0, nxt=None, stack=(7, 7)):
    return K.book_item(left, right, BOOK[0], BOOK[1], flip=flip, nxt=nxt, stack=stack)


def riffle(t, t0, t1, nums, stack=(7, 7)):
    """flip through spreads (nums: their left page numbers) between t0 and t1"""
    n = len(nums) - 1
    x = clamp((t - t0) / max(1e-6, t1 - t0)) * n
    i = min(int(x), n)
    f = x - i
    if i >= n:
        return book(*spread_of(nums[n]), stack=stack)
    f = ramp(f, 0.12, 1.0)
    return book(*spread_of(nums[i]), flip=f, nxt=spread_of(nums[i + 1]), stack=stack)


def chip(text_fn, y=250, a_fn=None, col="#ffe8b0", edge="#d8b45a"):
    """a dark rounded chip at the top (a page / week counter)"""
    def fn(cv, t):
        a = a_fn(t) if a_fn else 1.0
        if a <= 0:
            return
        txt = text_fn(t)
        w = 70 + 30 * len(txt)
        with K.Xf(cv, W2, y):
            cv.drawPath(K.rrect(-w / 2, -46, w, 92, 46), K.fill("#120c08", 0.62 * a))
            cv.drawPath(K.rrect(-w / 2, -46, w, 92, 46), K.stroke(edge, 3, a=0.8 * a))
            R_.text(cv, txt, 0, 18, K.F_XBOLD, 52, col, a=a)
    return fn


def nora(**kw):
    d = dict(who="nora")
    d.update(kw)
    return d


def gran(**kw):
    d = dict(who="gran", glasses=True)
    d.update(kw)
    return d


# ================================================================= HOOK
HOOK_L, HOOK_R = 112, 113


def hook_spread(t):
    a_lines, b_lines = K.MONTAGE[4][0], K.MONTAGE[4][2]
    pa = keyed(t, write_keys(a_lines, [(0.12, 0.62), (0.68, 1.22)]))
    da = ramp(t, 1.22, 1.38)
    pb = keyed(t, write_keys(b_lines, [(C["hook_b"], 1.75), (1.8, 2.12), (2.16, 2.42)]))
    db = ramp(t, 2.42, 2.55)
    right = K.page(HOOK_R, notes=pair(HOOK_R, 4, y0=250, pa=pa, pb=pb, da=da, db=db),
                   under=[dict(text="I am no bird; and no net ensnares me", k=1.0, who="june")])
    left = K.page(HOOK_L, notes=pair(HOOK_L, 0, y0=300) + pair(HOOK_L, 2, y0=800))
    return left, right


def h_notes(u, t):
    """frame one: pencil notes writing themselves in the margin, two hands"""
    left, right = hook_spread(t)
    cam = cam_path([(0.0, (RX + 120, TOP + 300, 2.35)), (1.2, (RX + 125, TOP + 318, 2.25)),
                    (C["hook_pull"], (RX + 130, TOP + 345, 2.1)), (C["hook_card"], (BOOK[0], BOOK[1], 0.7))], t)
    pull = ramp(t, C["hook_pull"], C["hook_card"])
    return base(K.render_book, cam=cam, items=[book(left, right, stack=(10, 9))],
                hands=[K.write_hand("sam", ghost=1.0, s=0.62, name="sam"),
                       K.write_hand("june", ghost=1.0, s=0.62, name="june")],
                bloom=0.45, exposure=lerp(0.92, 1.0, pull), whip=14 * bump(t, C["hook_pull"], C["hook_pull"] + 0.1,
                                                                            C["hook_card"] - 0.25, C["hook_card"]))


def due_item(n=40.0, extra=(), slam=None, hl=None, x=540, y=900, s=1.25, rot=3.0):
    def fn(cv, t):
        K.due_card(cv, x, y, s, rot, n=n, extra=extra, slam=slam, hl=hl, t=t)
    return fn


NEW1 = ("DEC 26 2026", "#c8302a")
NEW2 = ("JAN 2 2027", "#c8302a")


def h_card(u, t):
    th = C["hook_thump"]
    hl = (39, ease_out(ramp(t, th, th + 0.45)))
    cam = cam_lerp((540, 1180, 1.9), (540, 1260, 2.2), ease_io(ramp(t, C["hook_card"], C["found"])))
    cam = shake(cam, t, hit(t, th, 12))
    return base(K.render_book, cam=cam, items=[due_item(n=lerp(39.0, 40.0, ramp(t, th - 0.12, th)), hl=hl)],
                flash=flash(t, th, 0.12, 0.25), bloom=0.45)


# ================================================================= FOUND
def s_found(u, t):
    d = dur("found", "nobody")
    cam = cam_path([(C["found"], (540, -560, 0.72)), (C["found"] + 0.15, (540, -560, 0.72)),
                    (C["reach"] + 0.2, (560, 1500, 1.45)), (C["nobody"], (560, 1520, 1.6))], t)
    k = ramp(t, C["reach"] - 0.05, C["nobody"] + 0.25) * 0.75
    return base(K.render_library, cam=cam, our_glow=bump(t, C["reach"] - 0.5, C["reach"], C["nobody"], C["nobody"] + 1),
                our_k=max(0.0, (k - 0.35) / 0.65) * 0.5, hands=[K.pull_hand(k)], bloom=0.5)


def dust_puff(t0, x, y):
    def fn(cv, t):
        k = t - t0
        if k <= 0 or k > 1.6:
            return
        for i in range(26):
            ang = -math.pi / 2 + (K.hash01(i, 5) - 0.5) * 2.2
            r = (40 + 220 * K.hash01(i, 6)) * ease_out(clamp(k / 1.2))
            px, py = x + math.cos(ang) * r, y + math.sin(ang) * r * 0.6 - 30 * k
            cv.drawCircle(px, py, 8 + 22 * K.hash01(i, 7) * k, K.fill("#f6ead0", 0.35 * (1 - k / 1.6), blur=8))
    return fn


def s_nobody(u, t):
    cam = cam_lerp((540, 1000, 1.25), (540, 1040, 1.45), ease_io(ramp(t, C["nobody"], C["card"])))
    blow = bump(t, C["puff"] - 0.2, C["puff"], C["puff"] + 0.5, C["puff"] + 0.8)
    return base(K.render_library, cam=cam, bg_blur=4.0,
                people=[nora(x=540, y=930, s=1.15, arms="hug", look=0.1, lookv=0.55, mouth=0.5 * blow,
                             brow_up=0.4, bot=900, smile=0.2 * (1 - blow))],
                extra=[dust_puff(C["puff"], 520, 1150)], bloom=0.45)


def s_card(u, t):
    hl = (39, ease_out(ramp(t, C["circle"], C["circle"] + 0.5)))
    sl = ramp(t, C["slam1"] - 0.25, C["slam1"] + 0.25)
    cam = cam_path([(C["card"], (540, 1000, 1.25)), (C["circle"] + 0.1, (640, 1300, 2.1)),
                    (C["slam1"] - 0.3, (640, 1330, 2.2)), (C["page"], (560, 1200, 1.6))], t)
    cam = shake(cam, t, hit(t, C["slam1"], 16))
    return base(K.render_book, cam=cam, items=[due_item(n=40, extra=[NEW1], slam=(0, sl), hl=hl)],
                flash=flash(t, C["slam1"], 0.12, 0.2), bloom=0.45)


# ================================================================= PAGE 23
def p23(t, sam_p=1e9, sam_d=1.0, under_k=1.0):
    spec = K.page(23, under=[dict(text="I can do without one bit of love or kindness; but I cannot live so",
                                  k=under_k, who="june")])
    y = under_y(spec, "I can do without")
    spec["notes"] = [K.note(K.N_SAM1, "sam", K.margin_x(23), y - 40, progress=sam_p, doodle_k=sam_d, name="sam")]
    return spec, y


def s_page(u, t):
    f = ramp(t, C["flip23"], C["flip23"] + 0.55)
    uk = ramp(t, C["underline"], C["underline"] + 1.1)
    right, y = p23(t, sam_p=0, sam_d=0, under_k=uk)
    left = K.page(22)
    items = [book(K.page(20), K.page(21), flip=f, nxt=(left, right), stack=(2, 14))] if f < 1 else \
        [book(left, right, stack=(2, 14))]
    cam = cam_path([(C["page"], (BOOK[0], BOOK[1], 0.66)), (C["flip23"] + 0.6, (BOOK[0] + 300, BOOK[1], 0.9)),
                    (C["underline"] - 0.1, (BOOK[0] + 390, TOP + y, 1.55)),
                    (C["margin"], (BOOK[0] + 420, TOP + y, 1.6))], t)
    hud = [chip(lambda tt: "PAGE 23", a_fn=lambda tt: ramp(tt, C["flip23"] + 0.4, C["flip23"] + 0.6) *
                (1 - ramp(tt, C["margin"] - 0.2, C["margin"])))]
    return base(K.render_book, hud=hud, cam=cam, items=items, bloom=0.4)


def s_margin(u, t):
    keys = write_keys(K.N_SAM1, [(C["sam1"], at("underlined", 1) + 0.15), (at("underlined", 1) + 0.15, at("this...") + 0.4),
                                 (at("have", 0) - 0.2, at("have", 0) + 0.15),
                                 (at("good") - 0.05, at("taste.") + 0.35)])
    sp = keyed(t, keys)
    sd = ramp(t, at("taste.") + 0.4, at("taste.") + 0.75)
    right, y = p23(t, sam_p=sp, sam_d=sd)
    cam = cam_path([(C["margin"], (BOOK[0] + 420, TOP + y, 1.6)), (C["sam1"] - 0.2, (RX + 150, TOP + y + 30, 1.85)),
                    (C["three"], (RX + 150, TOP + y + 70, 1.9))], t)
    return base(K.render_book, cam=cam, items=[book(K.page(22), right, stack=(2, 14))],
                hands=[K.write_hand("sam", ghost=1.0, s=0.6, name="sam")], bloom=0.4)


# ================================================================= THREE PAGES LATER
def p26(t, june_p=1e9, june_d=1.0, rude_p=1e9, rude_d=1.0):
    spec = K.page(26)
    n1 = K.note(K.N_JUNE1, "june", K.margin_x(26), 300, progress=june_p, doodle_k=june_d, name="june")
    n2 = K.note(K.N_SAM2, "sam", K.margin_x(26) + 30, 300 + 4 * 33 * 1.12 + 90, progress=rude_p, doodle_k=rude_d,
                name="sam")
    spec["notes"] = [n1, n2]
    return spec


def s_three(u, t):
    f1 = ramp(t, C["flipA"], C["flipA"] + 0.5)
    f2 = ramp(t, C["flipA"] + 0.55, C["flipA"] + 1.05)
    r23, _ = p23(t)
    l26 = p26(t, june_p=0, june_d=0, rude_p=0, rude_d=0)
    if f1 < 1:
        items = [book(K.page(22), r23, flip=f1, nxt=(K.page(24), K.page(25)), stack=(2, 14))]
    elif f2 < 1:
        items = [book(K.page(24), K.page(25), flip=f2, nxt=(l26, K.page(27)), stack=(3, 13))]
    else:
        items = [book(l26, K.page(27), stack=(3, 13))]
    cam = cam_path([(C["three"], (RX + 150, TOP + 420, 1.9)), (C["flipA"] - 0.1, (BOOK[0], BOOK[1], 0.8)),
                    (C["flipA"] + 1.1, (BOOK[0], BOOK[1], 0.8)), (C["whoever2"], (LX + 130, TOP + 420, 1.7))], t)
    pg = 23 if t < C["flipA"] + 0.25 else (24 if t < C["flipA"] + 0.5 else (25 if t < C["flipA"] + 0.8 else 26))
    hud = [chip(lambda tt: f"PAGE {pg}", a_fn=lambda tt: ramp(tt, C["three"] + 0.3, C["three"] + 0.5))]
    return base(K.render_book, hud=hud, cam=cam, items=items, bloom=0.4)


def s_whoever2(u, t):
    jk = write_keys(K.N_JUNE1, [(C["june1"], at("wrote", 1) + 0.3), (at("wrote", 1) + 0.3, at("you", 1) + 0.3),
                                (at("terrible") - 0.05, at("terrible") + 0.45),
                                (at("handwriting.") - 0.05, at("handwriting.") + 0.65)])
    jp = keyed(t, jk)
    jd = ramp(t, at("handwriting.") + 0.65, at("handwriting.") + 0.95)
    rk = write_keys(K.N_SAM2, [(C["rude"], C["rude"] + 0.5), (at("But") - 0.05, at("fair.") + 0.4)])
    rp = keyed(t, rk)
    rd = ramp(t, at("fair.") + 0.4, at("fair.") + 0.7)
    spec = p26(t, jp, jd, rp, rd)
    cam = cam_path([(C["whoever2"], (LX + 130, TOP + 420, 1.7)), (C["june1"] + 0.3, (LX + 140, TOP + 440, 1.85)),
                    (C["rude"] - 0.3, (LX + 140, TOP + 470, 1.85)), (C["rude"], (LX + 150, TOP + 560, 1.95)),
                    (C["kept"], (LX + 150, TOP + 600, 1.95))], t)
    return base(K.render_book, cam=cam, items=[book(spec, K.page(27), stack=(3, 13))],
                hands=[K.write_hand("june", ghost=1.0, s=0.62, name="june"),
                       K.write_hand("sam", ghost=1.0, s=0.62, name="sam")], bloom=0.4)


# ================================================================= THE WHOLE BOOK
KEPT = [26, 34, 48, 64, 88, 112, 150, 196, 240, 288, 330]


def s_kept(u, t):
    it = riffle(t, C["kept"] + 0.1, C["week"] - 0.05, KEPT, stack=(6, 8))
    x = clamp((t - C["kept"] - 0.1) / (C["week"] - C["kept"] - 0.15)) * (len(KEPT) - 1)
    pg = KEPT[min(int(x + 0.6), len(KEPT) - 1)]
    cam = cam_lerp((BOOK[0], BOOK[1], 0.8), (BOOK[0], BOOK[1] - 40, 0.9), ease_io(ramp(t, C["kept"], C["week"])))
    hud = [chip(lambda tt: f"PAGE {pg}")]
    return base(K.render_book, hud=hud, cam=cam, items=[it], bloom=0.4)


def s_week(u, t):
    n = 40 * ease_in(ramp(t, C["week"] + 0.1, C["signed"] - 0.35)) ** 0.8
    cam = cam_lerp((540, 640, 1.55), (540, 980, 1.35), ease_io(ramp(t, C["week"] + 0.2, C["signed"])))
    cam = shake(cam, t, 2.5 * (1 if C["week"] + 0.1 < t < C["signed"] - 0.35 else 0) * math.sin(t * 50))
    hud = [chip(lambda tt: f"WEEK {max(1, int(math.ceil(n)))}", y=180)]
    return base(K.render_book, hud=hud, cam=cam, items=[due_item(n=n, extra=(), y=980, s=1.2, rot=2)],
                bloom=0.4)


# ================================================================= A FLOWER, A STAR
SIGN_L = 150


def s_signed(u, t):
    num = SIGN_L + 1
    a_lines, b_lines = K.MONTAGE[1][0], K.MONTAGE[1][2]
    da = ease_out(ramp(t, C["flower"], C["flower"] + 0.55))
    db = ease_out(ramp(t, C["starpt"], C["starpt"] + 0.5))
    notes = pair(num, 1, y0=320, da=da, db=db, gap=110)
    spec = K.page(num, notes=notes)
    fx = RX + notes[0]["doodle"][1]
    ya = TOP + 320 + notes[0]["doodle"][2]
    yb = TOP + notes[1]["y"] + notes[1]["doodle"][2]
    cam = cam_path([(C["signed"], (RX + 140, TOP + 380, 1.6)), (C["flower"] - 0.4, (fx - 40, ya, 2.6)),
                    (C["star"] - 0.05, (fx - 40, ya + 20, 2.7)), (C["star"] + 0.35, (fx - 30, yb, 2.6)),
                    (C["last"], (fx - 30, yb + 10, 2.7))], t)

    return base(K.render_book, cam=cam, items=[book(K.page(SIGN_L), spec, stack=(8, 6))],
                hands=[K.write_hand("sam", ghost=1.0, s=0.5, name="sam"), K.write_hand("june", ghost=1.0, s=0.5,
                                                                                         name="june")],
                bloom=0.45)


# ================================================================= THE LAST PAGE
LAST_NUMS = [330, 380, 410, 436, K.LAST - 1]


def last_spec(t, sam_p=1e9, sam_d=1.0, under_k=1.0, gran_p=None, gran_d=0.0):
    notes = [K.note(K.N_SAM_LAST, "sam", K.margin_x(K.LAST), 330, progress=sam_p, doodle_k=sam_d, name="sam")]
    if gran_p is not None:
        notes.append(K.note(K.N_GRAN, "gran", K.margin_x(K.LAST) + 24, 700, size=36, rot=1.5, progress=gran_p,
                            doodle_k=gran_d, name="gran"))
    return K.last_page(notes=notes, under_k=under_k)


def s_last(u, t):
    t1 = C["last"] + 1.1
    if t < t1:
        it = riffle(t, C["last"] + 0.05, t1, LAST_NUMS, stack=(10, 4))
        # the last spread arrives without notes yet
        if t >= t1 - 0.02:
            it = book(K.page(K.LAST - 1), last_spec(t, sam_p=0, sam_d=0, under_k=0), stack=(14, 1))
    else:
        uk = ramp(t, C["married"], C["married"] + 0.9)
        it = book(K.page(K.LAST - 1), last_spec(t, sam_p=0, sam_d=0, under_k=uk), stack=(14, 1))
    line_y = TOP + K.TXT_TOP + K.TEXT_SIZE + 150
    cam = cam_path([(C["last"], (BOOK[0], BOOK[1], 0.8)), (t1, (BOOK[0], BOOK[1], 0.8)),
                    (C["married"] - 0.15, (BOOK[0] + 330, line_y, 1.5)),
                    (C["saturday"], (BOOK[0] + 420, line_y + 60, 1.55))], t)
    hud = [chip(lambda tt: "THE LAST PAGE", a_fn=lambda tt: bump(tt, t1 - 0.1, t1 + 0.1, C["married"] - 0.3,
                                                                  C["married"]))]
    return base(K.render_book, hud=hud, cam=cam, items=[it], bloom=0.4)


def sam_last_progress(t):
    keys = write_keys(K.N_SAM_LAST, [(at("Saturday.") - 0.02, at("Saturday.") + 0.5),
                                     (at("fountain") - 0.1, at("park.") - 0.1), (at("park.") - 0.1, at("park.") + 0.4),
                                     (at("I'll") - 0.05, at("blue") - 0.05),
                                     (at("blue") - 0.05, at("scarf.") + 0.45)])
    return keyed(t, keys)


def s_saturday(u, t):
    sp = sam_last_progress(t)
    sd = ramp(t, at("scarf.") + 0.45, at("scarf.") + 0.8)
    spec = last_spec(t, sam_p=sp, sam_d=sd)
    cam = cam_path([(C["saturday"], (RX + 140, TOP + 330, 1.75)), (at("fountain") - 0.2, (RX + 150, TOP + 380, 1.9)),
                    (at("I'll") - 0.2, (RX + 150, TOP + 470, 1.9)), (C["that"], (RX + 150, TOP + 500, 1.9))], t)
    return base(K.render_book, cam=cam, items=[book(K.page(K.LAST - 1), spec, stack=(14, 1))],
                hands=[K.write_hand("sam", ghost=1.0, s=0.6, name="sam")], bloom=0.4)


def s_that(u, t):
    spec = last_spec(t)
    cam = cam_path([(C["that"], (RX + 150, TOP + 500, 1.9)), (C["noans"] - 0.1, (RX + 150, TOP + 820, 2.0)),
                    (C["know"], (RX + 150, TOP + 860, 2.1))], t)
    return base(K.render_book, cam=cam, items=[book(K.page(K.LAST - 1), spec, stack=(14, 1))], bloom=0.35,
                light=lerp(1.0, 0.7, ramp(t, C["noans"], C["know"])))


# ================================================================= NORA, GRANDMA
def s_know(u, t):
    lower = ease_io(ramp(t, at("know") - 0.1, at("know") + 0.45))
    cam = cam_lerp((540, 1000, 1.0), (540, 980, 1.18), ease_io(ramp(t, C["know"], C["showed"])), par=0.5)
    return base(K.render_library, view="table", cam=cam, lamp_x=880,
                people=[nora(x=540, y=lerp(1010, 1000, lower), s=1.2, arms="book", book_y=lerp(250, 360, lower),
                             look=lerp(0.0, 0.0, lower), lookv=lerp(0.65, 0.0, lower), brow=0.3 * lower,
                             brow_up=0.4 * (1 - lower), smile=0.15 * lower, table_y=440)],
                bloom=0.4)


def table_book_item(x_fn, s=1.3, y=1560):
    def fn(cv, t):
        K.table_book(cv, x_fn(t), y, s)
    return fn


def teapot_item(cv, t):
    K.teapot(cv, 930, 1500, 0.85, steam=1.0, t=t)


def kitchen_people(t, gran_kw=None, nora_kw=None):
    g = gran(x=540, y=1030, s=1.15, arms="table", table_y=440, look=0.0, lookv=0.6, bot=900)
    g.update(gran_kw or {})
    n = nora(x=880, y=1050, s=1.1, turn=-0.4, look=-0.55, lookv=0.3, arms="none", bot=900, smile=0.3)
    n.update(nora_kw or {})
    return [g, n]


def s_showed(u, t):
    k = ease_io(ramp(t, C["slide"], C["slide"] + 0.8))
    cam = cam_lerp((470, 1000, 0.95), (520, 1040, 1.08), ease_io(ramp(t, C["showed"], C["turned"])), par=0.6)
    ppl = kitchen_people(t, gran_kw=dict(arms="lap" if k < 0.95 else "table", lookv=lerp(0.1, 0.6, k),
                                         look=lerp(0.4, 0.0, k), smile=lerp(0.6, 0.35, k), brow_up=0.3 * k),
                         nora_kw=dict(look=-0.6, lookv=lerp(0.4, 0.2, k)))
    return base(K.render_kitchen, cam=cam, people=ppl, items=[table_book_item(lambda tt: lerp(860, 560, k)), teapot_item],
                bloom=0.4)


def s_turned(u, t):
    f = ramp(t, C["turned"] + 0.25, C["turned"] + 1.1)
    cam = cam_lerp((BOOK[0], BOOK[1] + 60, 0.78), (BOOK[0], BOOK[1] + 80, 0.86), ease_io(ramp(t, C["turned"], C["quiet"])))
    it = book(*spread_of(64), flip=f, nxt=spread_of(66), stack=(6, 8)) if f < 1 else book(*spread_of(66), stack=(6, 8))
    return base(K.render_book, cam=cam, items=[it],
                hands=[K.turn_hand("gran", lambda tt: f if f < 1 else None)], bloom=0.4)


def s_quiet(u, t):
    k = ease_io(ramp(t, C["quiet"] + 0.15, C["crying"]))
    cam = cam_lerp((540, 1010, 1.75), (540, 1000, 1.95), ease_io(ramp(t, C["quiet"], C["crying"])), par=0.6)
    ppl = [gran(x=540, y=1030, s=1.15, arms="table", table_y=440, lookv=lerp(0.6, 0.45, k), smile=lerp(0.35, -0.05, k),
                brow_up=lerp(0.2, 0.75, k), mouth=0.15 * k, bot=900, blink=0.0)]
    return base(K.render_kitchen, cam=cam, people=ppl, items=[table_book_item(lambda tt: 560)], bg_blur=4.0, bloom=0.4)


def s_crying(u, t):
    tk = ease_io(ramp(t, C["tears"] - 0.4, C["tears"] + 0.3))
    hk = ease_io(ramp(t, C["tears"], C["tears"] + 0.6))
    cam = cam_lerp((540, 1050, 1.45), (540, 1020, 1.6), ease_io(ramp(t, C["crying"], C["grandpa"])), par=0.6)
    ppl = [gran(x=540, y=1030, s=1.15, arms="mouth", k=hk, lookv=0.2, look=0.1, tear=0.95 * tk,
                drop=ramp(t, C["tears"] + 0.2, C["grandpa"] + 0.3), brow_up=0.9, brow=0.3 * tk, mouth=0.25 * tk,
                sob=0.6 * tk, eyes_closed=0.25 * tk, bot=900)]
    return base(K.render_kitchen, cam=cam, people=ppl, items=[table_book_item(lambda tt: 560)], bg_blur=4.0, bloom=0.45)


def s_grandpa(u, t):
    right, y = p23(t)
    nx = RX
    trace = ramp(t, C["grandpa"] + 0.3, C["photo"] - 0.1)
    pt = (nx + lerp(10, 230, trace), TOP + y - 40 + 34 + 42.6 * 1 + 6 * math.sin(trace * 9))
    cam = cam_lerp((RX + 110, TOP + y + 20, 1.7), (RX + 130, TOP + y + 40, 1.85), ease_io(ramp(t, C["grandpa"], C["photo"])))
    return base(K.render_book, cam=cam, items=[book(K.page(22), right, stack=(2, 14))],
                hands=[K.point_hand("gran", lambda tt: pt, s=0.9, rot=-30)], bloom=0.4, light=0.9)


def s_photo(u, t):
    px, py = K.PHOTO_AT
    cam = cam_lerp((px + 60, py + 120, 1.8), (px, py - 20, 3.6), ease_io(ramp(t, C["photo"], C["stars"] - 0.1)), par=0.0)
    return base(K.render_kitchen, cam=cam, table=None, people=[], bloom=0.45)


def s_stars(u, t):
    spec = p26(t)
    n1 = spec["notes"][0]
    dd = n1["doodle"]
    sx, sy = LX + dd[1], TOP + n1["y"] + dd[2]
    glow = ramp(t, C["stars"] + 0.3, C["stars"] + 0.8)
    spec["marks"] = [lambda cv, tt: cv.drawCircle(n1["x"] + dd[1], n1["y"] + dd[2], 46,
                                                  K.fill("#fff0a0", 0.3 * glow, blur=16))]
    cam = cam_lerp((sx, sy, 2.2), (sx, sy, 3.2), ease_io(ramp(t, C["stars"], C["hers"])))
    return base(K.render_book, cam=cam, items=[book(spec, K.page(27), stack=(3, 13))], bloom=0.5)


def s_hers(u, t):
    lx, ly = K.LIST_AT
    sx, sy = lx + 150 + 0.0, ly + 236
    k = ease_io(ramp(t, C["hers"] + 0.35, C["fifty"]))
    cam = cam_lerp((sx, sy, 3.2), (lx + 100, ly + 150, 2.3), k, par=0.0)
    return base(K.render_kitchen, cam=cam, table=None, people=[], fridge=dict(star_k=1.0, hl=1.0 - 0.5 * k),
                bloom=0.5, flash=flash(t, C["hers"], 0.15, 0.3))


# ================================================================= 1976
def lib76(who, t, smile=0.3, look=0.0, writing=1.0):
    p = dict(who=who, x=540, y=1000, s=1.2, arms="write", table_y=440, lookv=0.6, look=look, smile=smile,
             writing=writing)
    return dict(render=K.render_library, view="table", era="1976", past=1.0,
                cam=WD.Camera(540, 1000, 1.0, k=0.5), people=[p],
                items=[lambda cv, tt: K.table_book(cv, 560, 1560, 1.3)], lamp_x=880)


def s_fifty(u, t):
    k = ease_io(ramp(t, C["split"], C["split"] + 0.6))
    top = lib76("sam", t, smile=0.35)
    bot = lib76("june", t, smile=0.45)
    lab = [chip(lambda tt: "SATURDAY", y=120, a_fn=lambda tt: ramp(tt, C["fifty"] + 0.2, C["fifty"] + 0.4)),
           chip(lambda tt: "THE NEXT SATURDAY", y=1080, a_fn=lambda tt: ramp(tt, C["split"] + 0.5, C["split"] + 0.7))]
    return base(K.T.render_split, hud=lab, top=top, bottom=bot, k=k, crop=(470, 700), seam_y=960, bloom=0.45)


def park_cam(a, b, t0, t1, t):
    return cam_lerp(a, b, ease_io(ramp(t, t0, t1)), par=0.6)


def s_never(u, t):
    cam = park_cam((560, 1160, 1.3), (620, 1110, 1.42), C["never"], C["just"], t)
    lk = math.sin((t - C["never"]) * 2.2)
    return base(K.render_park, past=1.0, cam=cam,
                people=[dict(who="sam", x=760, y=900, s=0.55, arms="hello", k=0.0, look=0.6 * lk, lookv=0.1,
                             hold_book=True, smile=0.1)], bloom=0.45)


def s_just(u, t):
    v = 150.0
    x = 120 + v * (t - C["just"])
    ph = ((t - C["just"]) * v / (440 * 0.5)) % 1.0
    cam = park_cam((420, 1160, 1.25), (500, 1160, 1.3), C["just"], C["went"], t)
    return base(K.render_park, past=1.0, cam=cam,
                people=[dict(who="sam", x=760, y=900, s=0.55, arms="hello", k=0.0, look=0.5, turn=0.4, lookv=0.0),
                        dict(who="june", x=x, y=960, s=0.5, pose="walk", ph=ph, arms="hug", smile=0.4, look=0.4)],
                bloom=0.45)


def s_went(u, t):
    k = ease_out(ramp(t, C["turnto"], C["turnto"] + 0.5))
    w = ease_out(ramp(t, C["turnto"] + 0.5, C["turnto"] + 0.9))
    cam = park_cam((540, 900, 1.0), (560, 880, 1.08), C["went"], C["gone"], t)
    return base(K.render_park, past=1.0, cam=cam, bg_blur=8.0,
                people=[dict(who="june", view="front", x=300, y=920, s=1.2, turn=0.45, look=0.6, smile=0.6 + 0.3 * k,
                             arms="hug", bot=900, blush=0.4),
                        dict(who="sam", view="front", x=800, y=900, s=1.25, turn=lerp(0.5, -0.5, k),
                             look=lerp(0.6, -0.65, k), smile=lerp(0.0, 1.0, k), brow_up=0.6 * k, arms="hello", k=w,
                             hold_book=True, bot=900)],
                bloom=0.5)


# ================================================================= NOW
def s_gone(u, t):
    cam = cam_lerp((540, 1160, 1.0), (470, 1280, 1.35), ease_io(ramp(t, C["gone"], C["borrowed"])))
    return base(K.render_lounge, cam=cam, bloom=0.45, light=0.9)


def s_borrowed(u, t):
    cam = cam_lerp((560, 1160, 0.95), (560, 1120, 1.05), ease_io(ramp(t, C["borrowed"], C["card2"])))
    return base(K.render_library, cam=cam, bg_blur=2.5,
                people=[gran(x=420, y=1030, s=1.1, scarf=True, arms="hug", smile=0.55, look=0.45, turn=0.2, bot=1000),
                        nora(x=760, y=1060, s=1.05, smile=0.6, look=-0.5, turn=-0.3, arms="none", bot=1000)],
                bloom=0.45)


def s_card2(u, t):
    sl = ramp(t, C["slam2"] - 0.25, C["slam2"] + 0.25)
    cam = cam_lerp((640, 1300, 2.0), (650, 1340, 2.15), ease_io(ramp(t, C["card2"], C["fin"])))
    cam = shake(cam, t, hit(t, C["slam2"], 16))
    return base(K.render_book, cam=cam, items=[due_item(n=40, extra=[NEW1, NEW2], slam=(1, sl))],
                flash=flash(t, C["slam2"], 0.12, 0.2), bloom=0.45)


def gran_progress(t):
    keys = write_keys(K.N_GRAN, [(C["yes"] - 0.25, C["yes"] + 0.45), (C["since"], C["since"] + 0.4),
                                 (C["since"] + 0.45, at("since.", 1) + 0.1), (at("since.", 1) + 0.1, at("since.", 1) + 0.6)])
    return keyed(t, keys)


def s_finally(u, t):
    gp = gran_progress(t)
    t_done = at("since.", 1) + 0.6
    gd = ramp(t, t_done, t_done + 0.35)
    spec = last_spec(t, gran_p=gp, gran_d=gd)
    total = K.CF.chars(K.N_GRAN)

    def hands(cv, tt, pens, cam):
        pen = pens.get("gran") or pens.get("gran_at")
        if pen is None:
            return
        x, y = pen
        if gp <= 0:              # the pencil comes in to the start of her note
            k = ease_out(ramp(tt, C["fin"] + 0.3, C["yes"] - 0.35))
            x, y = x + (1 - k) * 520, y + (1 - k) * 760
        if gd >= 1:              # done: it lifts away
            k = ease_in(ramp(tt, t_done + 0.6, t_done + 1.1))
            x, y = x + k * 520, y + k * 760
        K.writing_hand(cv, (x, y), "gran", tt, s=0.62 * cam.zoom, moving=0 < gp < total)
    cam = cam_path([(C["fin"], (RX + 120, TOP + 470, 1.55)), (C["yes"] - 0.4, (RX + 140, TOP + 700, 1.95)),
                    (C["since"], (RX + 150, TOP + 760, 1.95)), (C["put"], (RX + 150, TOP + 800, 2.0))], t)
    return base(K.render_book, cam=cam, items=[book(K.page(K.LAST - 1), spec, stack=(14, 1))], hands=[hands],
                bloom=0.45)


def s_put(u, t, final=False):
    k = 1 - ease_io(ramp(t, C["push"], C["push"] + 1.2))          # the book slides back in
    hand_k = 0.35 + 0.65 * k
    away = ease_in(ramp(t, C["push"] + 1.25, C["push"] + 1.8))
    glow = ramp(t, C["push"] + 1.6, C["push"] + 2.6)
    cam = cam_path([(C["put"], (560, 1520, 1.6)), (C["push"] + 1.3, (560, 1520, 1.6)),
                    (C["endcard"], (560, 1180, 0.95)), (DURATION, (560, 900, 0.8))], t)

    def hand(cv, tt, cam_):
        if away >= 1:
            return
        fn = K.pull_hand(hand_k, "gran")
        cv.save()
        cv.translate(0, 900 * away * cam_.zoom)
        fn(cv, tt, cam_)
        cv.restore()
    return base(K.render_library, cam=cam, our_k=0.5 * max(0.0, (hand_k - 0.35) / 0.65), our_glow=glow,
                hands=[hand], bloom=0.5)


def s_end(u, t):
    return s_put(u, t, final=True)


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
        S_(0.0, c["hook_card"], h_notes, "hook: pencil notes writing themselves"),
        S_(c["hook_card"], c["found"], h_card, "hook: DATE DUE 1976"),
        S_(c["found"], c["nobody"], s_found, "the bottom shelf"),
        S_(c["nobody"], c["card"], s_nobody, "Nora, the dust"),
        S_(c["card"], c["page"], s_card, "nobody since 1976; her stamp"),
        S_(c["page"], c["margin"], s_page, "page 23, the underline"),
        S_(c["margin"], c["three"], s_margin, "his note"),
        S_(c["three"], c["whoever2"], s_three, "three pages later"),
        S_(c["whoever2"], c["kept"], s_whoever2, "her note, rude but fair"),
        S_(c["kept"], c["week"], s_kept, "the whole book"),
        S_(c["week"], c["signed"], s_week, "every week"),
        S_(c["signed"], c["last"], s_signed, "a flower, a star"),
        S_(c["last"], c["saturday"], s_last, "the last page"),
        S_(c["saturday"], c["that"], s_saturday, "saturday, the fountain, a blue scarf"),
        S_(c["that"], c["know"], s_that, "no answer"),
        S_(c["know"], c["showed"], s_know, "I had to know"),
        S_(c["showed"], c["turned"], s_showed, "grandma's kitchen"),
        S_(c["turned"], c["quiet"], s_turned, "she turned the pages"),
        S_(c["quiet"], c["crying"], s_quiet, "she went quiet"),
        S_(c["crying"], c["grandpa"], s_crying, "she cried"),
        S_(c["grandpa"], c["photo"], s_grandpa, "your grandpa's handwriting"),
        S_(c["photo"], c["stars"], s_photo, "the photo on the fridge"),
        S_(c["stars"], c["hers"], s_stars, "the little stars"),
        S_(c["hers"], c["fifty"], s_hers, "were hers"),
        S_(c["fifty"], c["never"], s_fifty, "1976, the same table"),
        S_(c["never"], c["just"], s_never, "he waits at the fountain"),
        S_(c["just"], c["went"], s_just, "she just went"),
        S_(c["went"], c["gone"], s_went, "they meet"),
        S_(c["gone"], c["borrowed"], s_gone, "his armchair"),
        S_(c["borrowed"], c["card2"], s_borrowed, "one last time"),
        S_(c["card2"], c["fin"], s_card2, "the stamp"),
        S_(c["fin"], c["put"], s_finally, "grandma writes back"),
        S_(c["put"], c["endcard"], s_put, "back on the shelf"),
        S_(c["endcard"], DURATION, s_end, "end card"),
    ]
    hook = dict(t1=c["found"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=76, spans=[("Someone left ", WHITE), ("LOVE NOTES", PINK)],
                               cx=W2, cy=300, stroke=8)),
        dict(t=at("in a library") - 0.1, item=dict(font=E.F_XBOLD, size=76, spans=[("in a library book...", WHITE)],
                                                   cx=W2, cy=400, stroke=8)),
        dict(t=at("fifty") - 0.1, item=dict(font=E.F_XBOLD, size=118, spans=[("50 YEARS AGO", YELLOW)], cx=W2,
                                            cy=530, stroke=10, emoji=("📖", 92))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["found"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="GRANDPA'S LIBRARY BOOK",
                                                          cx=W2, cy=196, stroke=4, fill=WHITE)),
        stamp(c["circle"] + 0.05, c["page"] - 0.05, "LAST BORROWED: 1976", col=YELLOW, cy=300, size=72),
        stamp(at("pencil...") - 0.05, c["sam1"] - 0.1, "IN PENCIL...", col=WHITE, cy=300, size=80, anim="fade"),
        stamp(c["flower"] + 0.1, c["star"], "HIM", col=PINK, cy=300, size=110, emoji=("🌼", 92)),
        stamp(c["starpt"] + 0.1, c["last"], "HER", col=YELLOW, cy=300, size=110, emoji=("⭐", 92)),
        stamp(c["noans"], c["know"], "NO ANSWER.", col=WHITE, cy=330, size=110),
        stamp(c["photo"] + 0.25, c["stars"], "THE BLUE SCARF", col=BLUE, cy=330, size=96),
        stamp(c["hers"] + 0.25, c["fifty"], "IT WAS GRANDMA", col=YELLOW, cy=300, size=100, emoji=("⭐", 84)),
        stamp(c["never"] + 0.15, c["went"], "DEC 11, 1976", col=WHITE, cy=300, size=72, anim="fade"),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=96, text="Grandpa's", cx=W2, cy=380, stroke=8, fill=YELLOW)),
        dict(t=t0 + 0.45, item=dict(font=E.F_XBOLD, size=96, text="Library Book", cx=W2, cy=490, stroke=8,
                                    fill=YELLOW, emoji=("📖", 84))),
        dict(t=t0 + 1.4, item=dict(font=E.F_XBOLD, size=58, text="Tag someone", cx=W2, cy=1540, stroke=5,
                                   fill=WHITE)),
        dict(t=t0 + 1.6, item=dict(font=E.F_XBOLD, size=58, text="who'd write back", cx=W2, cy=1620, stroke=5,
                                   fill=WHITE, emoji=("✏️", 56))),
    ])
    mute = [(0.0, c["found"]),
            (c["sam1"] - 0.1, c["three"]),
            (c["june1"] - 0.1, c["kept"]),
            (at("Saturday.") - 0.1, c["that"]),
            (c["yes"] - 0.1, c["put"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=CAP_WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1440, overlays=overlays, caption_mute=mute)
