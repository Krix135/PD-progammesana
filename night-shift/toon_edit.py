"""The Night Shift Notes: a one-off 2D animated short in the style of The
Umbrella Girl, The Paper Planes, The First Date, The Lost Ring, The Snow Heart
and The Last Bus.

Every frame is drawn in code (tools/toon_night.py, on top of the renderer and
the faces and hands of the earlier films): no photos, no AI images.  Every
cut is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Mia, 27, a day nurse)
  HOOK      the inside of a locker door covered in hundreds of sticky notes;
            the same locker by day (her) and by night (him), side by side.
            "We shared a locker for a whole year... and never met."
  THE SWAP  she works 7am-7pm, he works 7pm-7am; every morning he leaves
            twenty minutes before she arrives.  Locker 117: top shelf hers,
            bottom shelf his.  His first note: "Sorry, I borrowed your good
            pen. - Night guy".  Hers: "Keep it. Also, bed six steals pudding.
            - Day girl".
  A YEAR    notes, snacks, terrible jokes; his coffee (still warm), her
            clementines with faces.  After the worst shift of her life she
            writes one word: "Rough."  The next morning: "You did everything
            right. Eat something. I'm proud of you."  She only knows his
            handwriting.  Once she stays late to meet him, a code is called,
            and by the time she's back he's gone.
  THE LAST  364 notes.  Then one morning, only one: "Look up."  He's standing
            right there, two coffees (a sun and a moon on them), a DAY SHIFT
            sticker on his badge: he swapped to her shift to meet her.
            "Hi. I'm the night guy."  "You're taller than your handwriting."
  AFTER     the same shift now, walking in together; the notes go on their
            fridge.

Hidden clues, for rewatchers
  * the first shot: in the middle of the 364 notes, already, "Look up."
  * the coffee is always still warm: he waited until the last minute, every
    day, before he left
  * the cup he leaves her has a moon on it; the two he brings at the end have
    a moon and a sun
  * the rota board: from "Rough." on, a SHIFT SWAP REQUEST with a little moon
    on it is pinned in its corner
  * locker 117's name card is a sun and a moon from the very first shot
  * the photo on their fridge says "day 1"
"""
import json
import math
import os
import re
import sys

import engine as E
import toon as T
import toon_snow as S
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, lerp, smooth

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import toon_night as N  # noqa: E402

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
    days=at("I work days") - CUT,
    nights=at("He works") - CUT,
    missed=at("We missed") - CUT,
    locker=at("Locker one-seventeen") - CUT,
    shelves=at("Top shelf") - CUT,
    sticky=at("It started") - CUT,
    n1=at("Sorry") - 0.15,
    wrote=at("So I wrote") - CUT,
    h1=at("Keep it") - 0.15,
    every=at("After that") - CUT,
    notes=at("Notes") - CUT,
    snacks=at("Snacks") - CUT,
    jokes=at("Terrible") - CUT,
    coffee=at("He left me") - CUT,
    clem=at("I left him") - CUT,
    worst=at("After the worst") - CUT,
    rough=at("Rough") - 0.25,
    morning=at("The next morning") - CUT,
    proud=at("You did") - 0.15,
    face=at("I didn't") - CUT,
    hand=at("Only his") - CUT,
    late=at("Once") - CUT,
    code=at("Then a code") - CUT,
    gone=at("By the time") - CUT,
    n364=at("Three hundred") - CUT,
    one=at("Then, one morning") - CUT,
    lookup=at("Look up") - 0.12,
    there=at("He was standing") - CUT,
    coffees=at("Two coffees") - CUT,
    badge=at("And a day") - CUT,
    swapped=at("He'd swapped") - CUT,
    meet=at("just to meet") - CUT,
    hi=at("Hi") - 0.12,
    taller=at("You're taller") - CUT,
    now=at("Now we") - CUT,
    fridge=at("and we still") - CUT,
)
C["eyes"] = C["lookup"] + 0.95                   # her eyes come up off the note
C["last"] = end("our fridge") + 0.25
C["endcard"] = C["last"] + 0.35
DURATION = round(C["endcard"] + 3.7, 2)
C["duration"] = DURATION
C["split"] = 1.75                                # the hook's day | night split
C["reveal"] = C["there"]                         # his face, for the first time
C["hit"] = C["reveal"]
C["pop"] = at("Look up") + 0.02
C["slap"] = at("day shift") + 0.25               # the DAY SHIFT sticker goes on
C["alarm"] = at("code") + 0.05
CUES = C                                         # the name the music and mix scripts look for


# ================================================================= helpers
def base(render, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.35)
    st.update(kw)
    return st


def lockers(**kw):
    return base(N.render_lockers, **kw)


def pov(**kw):
    return base(N.render_pov, **kw)


def ward(**kw):
    return base(N.render_ward, **kw)


def outside(**kw):
    return base(N.render_outside, **kw)


def fridge(**kw):
    return base(N.render_fridge, **kw)


def closeup(**kw):
    return base(S.render_closeup, **kw)


def ramp(u, a, b):
    return clamp((u - a) / max(1e-6, b - a))


def bump(u, a, b, c, d):
    return ramp(u, a, b) * (1 - ramp(u, c, d))


def cam_lerp(a, b, k):
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), k))
    return WD.Camera(lerp(a[0], b[0], k), lerp(a[1], b[1], k), z)


def shake(cam, t, amt):
    return WD.Camera(cam.cx + amt * math.sin(t * 37.0), cam.cy + amt * math.sin(t * 29.0 + 1.0), cam.zoom)


def talk(t, amt=0.5, who=None):
    for w, a, b in WORDS:
        if a <= t < b:
            return 0.12 + amt * abs(math.sin((t - a) * 13.0))
        if a > t:
            break
    return 0.0


def dur(a, b):
    return C[b] - C[a]


def sync_progress(lines, first, t, after_cps=26.0):
    """how many characters of `lines` are written at time t, so the ink keeps
    pace with the voice reading them (the voiced words start at WORDS[first]);
    a newline costs one character, as in toon_cafe.handwriting"""
    toks = " ".join(lines).split()
    offs = []
    pos = 0
    for li, ln in enumerate(lines):
        for m in re.finditer(r"\S+", ln):
            offs.append((pos + m.start(), pos + m.end()))
        pos += len(ln) + 1
    total = pos
    keys = []
    for j in range(len(toks)):
        if first + j >= len(WORDS) or _n(WORDS[first + j][0]) != _n(toks[j]):
            break
        a, b = WORDS[first + j][1], WORDS[first + j][2]
        keys.append((a, offs[j][0]))
        keys.append((b, offs[j][1]))
    if not keys:
        return total
    if t <= keys[0][0]:
        return 0.0
    for (t0, c0), (t1, c1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return lerp(c0, c1, (t - t0) / max(1e-6, t1 - t0))
    tl, cl = keys[-1]
    return min(total, cl + (t - tl) * after_cps)


def idx(phrase, nth=0):
    return _find(phrase, nth)[0]


# ----------------------------------------------------------------- the people
X117 = N.lx(117) + N.LW / 2          # the middle of locker 117
HANDLE = (N.lx(117) + N.LW - 26, N.LTOP + 590)


def mia(**kw):
    d = dict(who="mia", x=X117 + 40, view="back", arms="side")
    d.update(kw)
    return d


def theo(**kw):
    d = dict(who="theo", x=X117, view="back", arms="side")
    d.update(kw)
    return d


def reach_hand(p, world):
    """the 'reach' hand position, in figure units, for a back-view figure p
    reaching to a world point"""
    sc = p.get("s", N.FIG_S)
    face_y = p.get("feet", N.FEET_Y) - 1030 * sc
    return ((world[0] - p["x"]) / sc, (world[1] - face_y) / sc)


SHELF = dict(top=[dict(kind="mug", x=34), dict(kind="cream", x=62)],
             bot=[dict(kind="beanie", x=44), dict(kind="thermos", x=118)])


def inside(top=(), bot=(), glow=None):
    d = dict(top_items=list(SHELF["top"]) + list(top), bot_items=list(SHELF["bot"]) + list(bot))
    if glow:
        d["glow"] = glow
    return d


def shelf_y(which):
    return N.LTOP + (N.SHELF_TOP if which == "top" else N.SHELF_BOT)


def hand_item(x, y, rot, s=0.22, who="mia", curl=0.2, view="back", side=1):
    P = N.MIA if who == "mia" else N.THEO
    sl, sl_sh = (P["cardi"], P["coat_sh"]) if who == "mia" else (P["uni"], P["uni_sh"])

    def fn(cv, t):
        import toon_planes as PP
        PP.big_hand(cv, x, y, s, rot, P, view=view, side=side, sleeve=sl, sleeve_sh=sl_sh, curl=curl, thumb=0.3)
    return fn


# ================================================================= HOOK
def h_collage(u, t):
    k = u / C["split"]
    return closeup(items=[N.collage_item(x=540, y=980, sc=0.6, n=364, look_up=True)], bg=("#3a4450", "#161b22"),
                   cam=WD.Camera(540, lerp(980, 900, ease_out(k)), lerp(1.0, 1.32, ease_out(k))),
                   amb=(1.0, 0.98, 0.95), key_k=0.3, key_at=(300, 300))


def h_split(u, t):
    k = u / (C["days"] - C["split"])
    z = lerp(0.86, 0.94, k)
    pm = dict(who="mia", x=X117 + 150, view="back", arms="reach", side=-1, k=1.0, peek=-0.3)
    pm["hand"] = reach_hand(pm, (X117 + 40, N.LTOP + 400 + 10 * math.sin(t * 2)))
    pt = dict(who="theo", x=X117 + 150, view="back", arms="reach", side=-1, k=1.0, peek=-0.3)
    pt["hand"] = reach_hand(pt, (X117 + 40, N.LTOP + 430))
    left = lockers(tod="day", people=[pm], extra=[_note_on_door("hers")],
                   cam=WD.Camera(X117 + 80 + 270 / z, 900, z))
    right = lockers(tod="night", people=[pt], extra=[_note_on_door("his")],
                    cam=WD.Camera(X117 + 80 - 270 / z, 900, z))
    return base(N.render_split, left=left, right=right, split=ramp(u, 0.0, 0.45), tilt=0.1)


def _note_on_door(who):
    def fn(cv, t):
        N.sticky_small(cv, X117 + 20, N.LTOP + 400, 0.42, who=who, rot=-6 if who == "hers" else 5)
    return fn


# ================================================================= THE SWAP
def s_days(u, t):
    k = u / dur("days", "nights")
    return ward(tod="day", people=[dict(who="mia", x=560, y=880, s=1.15, arms="steth", smile=0.6, look=-0.1,
                                        lookv=0.1)],
                cam=cam_lerp((560, 980, 1.25), (560, 960, 1.38), ease_out(k)))


def s_nights(u, t):
    k = u / dur("nights", "missed")
    return ward(tod="night", view="behind", people=[dict(who="theo", back=True, x=400, y=1120, s=1.05, arms="front",
                                                         peek=0.25 * math.sin(t * 0.6))],
                cam=cam_lerp((520, 980, 1.0), (540, 960, 1.08), ease_out(k)))


def s_missed(u, t):
    d = dur("missed", "locker")
    k = u / d
    people = []
    # he leaves (back to us, walking to the door)...
    if u < 1.45:
        x = lerp(X117, N.DOOR_X[0] + 120, ease_in(ramp(u, 0.0, 1.45)))
        people.append(theo(x=x, pose="walk", ph=u * 1.5, arms="side", bag=True))
    # ...twenty minutes go by on the clock...
    spin = ramp(u, 1.3, 2.2)
    mins = 2 + 20 * ease_io(spin)
    # ...and she comes in
    if u > 2.1:
        x = lerp(N.DOOR_X[0] + 140, X117 - 60, ease_out(ramp(u, 2.1, d)))
        people.append(mia(x=x, view="front", pose="walk", ph=u * 1.5, arms="side", smile=0.4, look=0.4))
    door = max(bump(u, 0.75, 1.0, 1.4, 1.65), bump(u, 1.95, 2.15, 2.6, 2.9))
    tod = "night" if u < 1.5 else ("dawn" if u < 2.0 else "morning")
    return lockers(tod=tod, people=people, room_door=door, clock=(7, mins),
                   cam=cam_lerp((280, 960, 0.86), (300, 940, 0.92), ease_io(k)))


def s_locker(u, t):
    k = u / dur("locker", "shelves")
    return lockers(tod="morning", door=0.0, cam=cam_lerp((X117, 820, 2.0), (X117, 780, 2.9), ease_out(k)))


def s_shelves(u, t):
    d = dur("shelves", "sticky")
    k = u / d
    door = ease_io(ramp(u, 0.0, 0.55))
    tb = at("Bottom shelf") - C["shelves"]
    top_g = bump(u, 0.15, 0.5, tb - 0.2, tb + 0.1)
    bot_g = ramp(u, tb - 0.05, tb + 0.3)
    glow = (N.SHELF_TOP, top_g) if top_g >= bot_g else (N.SHELF_BOT, bot_g)
    a = (X117, 960, 1.9)
    b = (X117, shelf_y("top") - 40, 3.3)
    c = (X117, shelf_y("bot") - 40, 3.3)
    if u < tb:
        cam = cam_lerp(a, b, ease_io(ramp(u, 0.25, 1.0)))
    else:
        cam = cam_lerp(b, c, ease_io(ramp(u, tb, tb + 0.6)))
    return lockers(tod="morning", door=door, inside=inside(glow=glow), cam=cam)


def s_sticky(u, t):
    k = u / dur("sticky", "n1")
    note = dict(kind="sticky", x=96, who="his", h=46, s=0.44, rot=-6, lift=0.4,
                lines=["Sorry, I", "borrowed", "your pen"])
    return lockers(tod="morning", door=1.0, inside=inside(top=[note]),
                   cam=cam_lerp((X117 + 10, shelf_y("top") + 10, 4.2), (X117 + 22, shelf_y("top") - 10, 6.2),
                                ease_io(k)))


N1 = ["Sorry, I borrowed", "your good pen."]
H1 = ["Keep it.", "Also, bed six", "steals pudding."]
N2 = ["You did everything", "right. Eat something.", "I'm proud of you."]
JOKE = ["Why did the nurse", "bring a red pen?", "To draw blood."]


def s_n1(u, t):
    k = u / dur("n1", "wrote")
    pr = sync_progress(N1, idx("Sorry"), t)
    return closeup(items=[N.sticky_item(x=540, y=930, sc=1.18, who="his", lines=N1, progress=pr, doodle="pen",
                                        rot=-2, size=96)],
                   bg=("#56677a", "#262d38"), cam=WD.Camera(540, 940, lerp(1.0, 1.08, ease_out(k))),
                   amb=(1.0, 1.0, 1.0), key_k=0.25)


def s_wrote(u, t):
    k = u / dur("wrote", "h1")
    pr = lerp(0, 8.5, ease_io(ramp(u, 0.15, dur("wrote", "h1") + 0.2)))
    return closeup(items=[N.writing_item(540, 930, 1.18, H1, pr, who="hers", rot=2, size=90)],
                   bg=("#56677a", "#262d38"), cam=WD.Camera(560, 900, lerp(1.0, 1.06, k)), key_k=0.25)


def s_h1(u, t):
    k = u / dur("h1", "every")
    pr = sync_progress(H1, idx("Keep it"), t)
    return closeup(items=[N.sticky_item(x=540, y=930, sc=1.18, who="hers", lines=H1, progress=pr, doodle="pudding",
                                        rot=2, size=90)],
                   bg=("#56677a", "#262d38"), cam=WD.Camera(540, 940, lerp(1.0, 1.08, ease_out(k))), key_k=0.25)


# ================================================================= A YEAR
def notes_at(t):
    """how many notes are up on the door at time t (the counter's number)"""
    if t < C["every"]:
        return 2
    if t < C["n364"]:
        return int(round(lerp(2, 40, ease_in(ramp(t, C["every"] + 0.1, C["notes"] - 0.15)))))
    return int(round(lerp(40, 364, ease_io(ramp(t, C["n364"] + 0.05, C["one"] - 0.5)))))


def s_every(u, t):
    k = u / dur("every", "notes")
    n = notes_at(t)
    frac = (lerp(2, 40, ease_in(ramp(t, C["every"] + 0.1, C["notes"] - 0.15))) % 1.0)
    return closeup(items=[N.collage_item(x=540, y=960, sc=lerp(0.8, 0.64, ease_io(k)), n=n, pop=(n - 1, frac + 0.3))],
                   bg=("#3a4450", "#161b22"), cam=WD.Camera(540, 900, 1.0), amb=(1.0, 0.98, 0.95), key_k=0.3)


def s_notes(u, t):
    k = u / dur("notes", "snacks")
    top = [dict(kind="sticky", x=78, who="his", h=46, s=0.44, rot=-6, lines=["ha!", "good one"]),
           dict(kind="sticky", x=116, who="hers", h=40, s=0.4, rot=7, lines=["coffee?"])]
    return lockers(tod="day", door=1.0, inside=inside(top=top),
                   cam=cam_lerp((X117 + 20, shelf_y("top") + 10, 5.0), (X117 + 30, shelf_y("top") + 5, 5.6), k))


def s_snacks(u, t):
    k = u / dur("snacks", "jokes")
    bot = [dict(kind="granola", x=40), dict(kind="pudding", x=82),
           dict(kind="sticky", x=120, who="hers", h=40, s=0.4, rot=-8, lines=["for", "your", "break"])]
    return lockers(tod="day", door=1.0, inside=dict(top_items=SHELF["top"], bot_items=bot),
                   cam=cam_lerp((X117 - 10, shelf_y("bot") + 10, 5.0), (X117, shelf_y("bot") + 5, 5.6), k))


def s_jokes(u, t):
    k = u / dur("jokes", "coffee")
    rep = ease_out(ramp(u, 0.75, 1.0))
    items = [N.sticky_item(x=520, y=860, sc=1.0, who="his", lines=JOKE, size=78, rot=-3)]
    if rep > 0:
        items.append(N.sticky_item(x=lerp(900, 760, rep), y=lerp(1700, 1450, rep), sc=0.62, who="hers",
                                   lines=["0/10.", "(laughed)"], size=96, rot=8, sign=False, alpha=clamp(rep * 2)))
    return closeup(items=items, bg=("#56677a", "#262d38"), cam=WD.Camera(560, 1000, lerp(1.0, 1.06, k)), key_k=0.25)


def s_coffee(u, t):
    d = dur("coffee", "clem")
    k = u / d
    ts = at("Still warm") - C["coffee"]
    top = [dict(kind="coffee", x=100, doodle="moon", steam=1.0)]
    reach = ease_io(ramp(u, ts - 0.2, ts + 0.6))
    hx = lerp(X117 + 120, X117 + 74, reach)
    hy = lerp(shelf_y("top") + 140, shelf_y("top") - 10, reach)
    return lockers(tod="morning", door=1.0, inside=inside(top=top),
                   extra=[hand_item(hx, hy, lerp(-30, -50, reach), s=0.2, curl=lerp(0.1, 0.45, reach))],
                   cam=cam_lerp((X117 + 18, shelf_y("top") + 6, 5.2), (X117 + 22, shelf_y("top") + 4, 6.4),
                                ease_out(k)))


def s_clem(u, t):
    k = u / dur("clem", "worst")
    bot = [dict(kind="clementine", x=40, face="smile"), dict(kind="clementine", x=76, face="sleepy", rot=-8),
           dict(kind="clementine", x=112, face="wink", rot=6)]
    note = [dict(kind="sticky", x=126, who="hers", h=96, s=0.36, rot=8, lines=["vitamin", "C!"])]
    return lockers(tod="day", door=1.0, inside=dict(top_items=SHELF["top"], bot_items=bot + note),
                   cam=cam_lerp((X117 - 22, shelf_y("bot") + 6, 5.6), (X117 + 26, shelf_y("bot") + 2, 6.0),
                                ease_io(k)))


def s_worst(u, t):
    k = u / dur("worst", "rough")
    return lockers(tod="evening", bench_behind=True, bench_y=1530, form=True,
                   people=[dict(who="mia", x=560, pose="sit", feet=1780, s=0.9, arms="facepalm", k=1.0,
                                eyes_closed=1.0, view="front", bounce=1.5 * math.sin(t * 6) * ramp(u, 1.0, 1.6))],
                   bg_blur=2.0, cam=cam_lerp((560, 1150, 1.15), (560, 1120, 1.45), ease_out(k)))


def s_rough(u, t):
    k = u / dur("rough", "morning")
    pr = lerp(0, 7, ease_io(ramp(u, 0.1, 0.95)))
    return closeup(items=[N.writing_item(540, 930, 1.18, ["Rough."], pr, who="hers", rot=1, size=170, sign=False,
                                         hand_s=1.7)] +
                   ([N.sticky_item(x=540, y=930, sc=1.18, who="hers", lines=["Rough."], size=170, sign=False, rot=1,
                                   tear=ease_out(ramp(u, 0.85, 1.15)))] if u > 0.85 else []),
                   bg=("#3a4352", "#1a1f28"), cam=WD.Camera(540, 920, lerp(1.0, 1.12, ease_in(k))), key_k=0.15,
                   amb=(0.85, 0.86, 0.95))


def s_morning(u, t):
    k = u / dur("morning", "proud")
    door = ease_io(ramp(u, 0.0, 0.7))
    top = [dict(kind="sticky", x=76, who="his", h=48, s=0.46, rot=-4, lines=["You did", "everything", "right."]),
           dict(kind="clementine", x=118, face="heart"), dict(kind="coffee", x=40, doodle="moon")]
    return lockers(tod="morning", door=door, inside=dict(top_items=top, bot_items=SHELF["bot"],
                                                         glow=(N.SHELF_TOP, ramp(u, 0.4, 1.0))),
                   cam=cam_lerp((X117, 820, 2.2), (X117 + 10, shelf_y("top") + 10, 4.6), ease_io(ramp(u, 0.2, 1.3))))


def s_proud(u, t):
    k = u / dur("proud", "face")
    pr = sync_progress(N2, idx("You did"), t)
    return closeup(items=[N.sticky_item(x=540, y=930, sc=1.18, who="his", lines=N2, progress=pr, size=74,
                                        doodle="heart", rot=-2)],
                   bg=("#56677a", "#262d38"), cam=WD.Camera(540, 940, lerp(1.0, 1.1, ease_out(k))), key_k=0.25,
                   amb=(1.02, 1.0, 0.96))


def s_face(u, t):
    k = u / dur("face", "hand")
    return lockers(tod="morning", form=True,
                   people=[dict(who="mia", x=X117, feet=1720, s=1.0, view="front", arms="chest", k=ramp(u, 0, 0.6),
                                lookv=0.45, look=0.1, smile=0.35, tear=0.7,
                                note_col="#a6d4f6")],
                   bench=False, bg_blur=3.5, cam=cam_lerp((X117, 790, 2.3), (X117, 760, 2.55), ease_out(k)))


def s_hand(u, t):
    k = u / dur("hand", "late")
    return closeup(items=[N.collage_item(x=540, y=960, sc=1.35, n=120, only="his")], bg=("#3a4450", "#161b22"),
                   cam=WD.Camera(540, lerp(700, 1150, ease_io(k)), 1.0), amb=(1.0, 0.98, 0.95), key_k=0.3)


def s_late(u, t):
    k = u / dur("late", "code")
    mins = 10 + 3 * k
    return lockers(tod="evening", bench_behind=True, bench_y=1530, form=True, clock=(7, mins),
                   people=[dict(who="mia", x=640, pose="sit", feet=1780, s=0.9, arms="lap", turn=-0.5, look=-0.8,
                                lookv=0.0, smile=0.15)],
                   cam=cam_lerp((360, 1000, 0.95), (380, 980, 1.02), ease_out(k)))


def s_code(u, t):
    k = u / dur("code", "gone")
    ta = C["alarm"] - C["code"]
    run = ramp(u, ta + 0.25, dur("code", "gone"))
    if u < ta + 0.25:
        p = dict(who="mia", x=640, pose="sit", feet=1780, s=0.9, arms="lap", turn=-0.2, look=-0.2, brow_up=1.0,
                 mouth=0.5 * ramp(u, ta, ta + 0.2), lookv=-0.4)
    else:
        p = dict(who="mia", x=lerp(560, N.DOOR_X[0] + 160, ease_in(run)), pose="walk", ph=u * 2.6, feet=1640,
                 s=0.9, arms="side", view="back")
    st = lockers(tod="evening", bench_behind=True, bench_y=1530, form=True, clock=(7, 14), people=[p],
                 room_door=ramp(u, ta + 0.6, ta + 1.0), code=ramp(u, ta - 0.05, ta + 0.1),
                 cam=shake(WD.Camera(380, 1000, 1.02), t, 4.0 * ramp(u, ta, ta + 0.2)))
    return st


def s_gone(u, t):
    d = dur("gone", "n364")
    k = u / d
    tg = at("he was gone") - C["gone"]
    people = []
    if u < tg + 0.3:
        x = lerp(N.DOOR_X[0] + 140, 300, ease_out(ramp(u, 0.0, tg)))
        people.append(mia(x=x, view="front", pose="walk" if u < tg - 0.1 else "stand", ph=u * 1.4, arms="side",
                          look=0.6, lookv=0.3, brow=0.3, feet=1610))
    items = [dict(kind="coffee", x=820, doodle="moon", steam=1.0, s=0.9)]
    cam = cam_lerp((360, 1000, 0.95), (820, 1560, 3.2), ease_io(ramp(u, tg - 0.15, d)))
    return lockers(tod="night", bench_y=1700, bench_items=items, form=True, clock=(8, 41), people=people,
                   room_door=bump(u, -0.1, 0.0, 0.5, 0.9), cam=cam)


# ================================================================= THE LAST NOTE
def s_364(u, t):
    k = u / dur("n364", "one")
    n = notes_at(t)
    return closeup(items=[N.collage_item(x=540, y=960, sc=lerp(0.9, 0.6, ease_io(k)), n=n)], bg=("#3a4450", "#161b22"),
                   cam=WD.Camera(540, 960, 1.0), amb=(1.0, 0.98, 0.95), key_k=0.3)


def s_one(u, t):
    k = u / dur("one", "lookup")
    op = ramp(u, 0.15, 1.0)
    return pov(open=op, note=dict(lines=["Look up."]),
               person=dict(who="mia", x=540, y=780, s=1.6, lookv=0.75, look=0.05, brow=0.25 * ramp(u, 1.4, 2.0),
                           smile=0.1, arms="none"),
               cam=WD.Camera(540, 960, lerp(1.0, 1.06, ease_out(k))))


def s_lookup(u, t):
    k = u / dur("lookup", "eyes")
    return closeup(items=[N.sticky_item(x=540, y=940, sc=1.18, who="his", lines=["Look up."], size=170,
                                        sign=False, rot=-2)],
                   bg=("#56677a", "#262d38"), cam=WD.Camera(540, 920, lerp(1.0, 1.25, ease_out(k))), key_k=0.25)


def s_eyes(u, t):
    k = u / dur("eyes", "there")
    up = ease_out(ramp(u, 0.0, 0.35))
    return pov(open=1.0, note=None,
               person=dict(who="mia", x=540, y=780, s=1.6, lookv=lerp(0.7, -0.35, up), look=lerp(0.05, 0.35, up),
                           brow_up=up, mouth=0.3 * up, arms="sticky", k=1.0, note_col="#a6d4f6"),
               cam=WD.Camera(540, 800, lerp(1.25, 1.35, k)))


REVEAL_THEO = dict(who="theo", x=N.lx(119) + 30, view="front", pose="lean", arms="coffees", day_badge=True,
                   smile=0.55, look=-0.55, lookv=0.1, turn=-0.25)


def s_there(u, t):
    k = u / dur("there", "coffees")
    m = dict(who="mia", x=X117 + 40, view="back", arms="none", s=1.25, feet=1830, peek=0.6 * ease_out(ramp(u, 0.3, 1.0)))
    th = dict(REVEAL_THEO, smile=lerp(0.4, 0.7, ramp(u, 0.6, 1.4)))
    return lockers(tod="morning", door=1.0, inside=inside(), people=[th, m], bench=False,
                   cam=cam_lerp((640, 900, 1.3), (N.lx(119) + 20, 830, 2.05), ease_io(ramp(u, 0.0, 1.2))))


def s_coffees(u, t):
    k = u / dur("coffees", "badge")
    face_y = N.FEET_Y - 1030 * N.FIG_S
    return lockers(tod="morning", door=1.0, inside=inside(), people=[REVEAL_THEO], bench=False, bg_blur=3.0,
                   cam=cam_lerp((REVEAL_THEO["x"], face_y + 300, 2.9), (REVEAL_THEO["x"], face_y + 310, 3.3),
                                ease_out(k)))


def s_badge(u, t):
    k = u / dur("badge", "swapped")
    ks = ramp(t, C["slap"] - 0.05, C["slap"] + 0.3)
    return closeup(items=[N.badge_item(ks, cy=720)], bg=("#25395f", "#182846"),
                   cam=WD.Camera(560, 900, lerp(1.0, 1.08, ease_out(k))), amb=(1.02, 1.0, 0.97), key_k=0.25,
                   key_at=(300, 300))


def s_swapped(u, t):
    k = u / dur("swapped", "meet")
    mv = ramp(u, 0.15, dur("swapped", "meet") - 0.15)
    return lockers(tod="morning", rota=mv, form=True, bench=False,
                   cam=cam_lerp((830, 280, 2.6), (800, 270, 2.95), ease_out(k)))


def s_meet(u, t):
    k = u / dur("meet", "hi")
    return lockers(tod="morning", door=1.0, inside=inside(), bench=False, bg_blur=3.5,
                   people=[dict(who="mia", x=X117 - 40, feet=1720, s=1.0, view="front", arms="mouth",
                                k=ramp(u, 0.0, 0.5), turn=0.35, look=0.6, lookv=-0.1, tear=0.8, smile=0.4,
                                brow_up=0.6)],
                   cam=cam_lerp((X117 - 40, 780, 2.4), (X117 - 40, 760, 2.7), ease_out(k)))


def s_hi(u, t):
    k = u / dur("hi", "taller")
    th = dict(REVEAL_THEO, arms="neck", k=ramp(u, 0.0, 0.5), smile=0.6, blush=0.6, mouth=talk(t, 0.55),
              look=lerp(-0.2, -0.6, ramp(u, 0.6, 1.2)), lookv=lerp(0.25, 0.0, ramp(u, 0.6, 1.2)), pose="stand")
    face_y = N.FEET_Y - 1030 * N.FIG_S
    return lockers(tod="morning", door=1.0, inside=inside(), people=[th], bench=False, bg_blur=3.5,
                   cam=cam_lerp((th["x"], face_y + 140, 2.5), (th["x"], face_y + 130, 2.75), ease_out(k)))


def s_taller(u, t):
    k = u / dur("taller", "now")
    return lockers(tod="morning", door=1.0, inside=inside(), bench=False, bg_blur=3.5,
                   people=[dict(who="mia", x=X117 - 40, feet=1720, s=1.0, view="front", arms="mouth1",
                                k=ramp(u, 1.1, 1.6), turn=0.35, look=0.6, lookv=-0.15, smile=1.0, mouth=talk(t, 0.6),
                                eyes_closed=0.55 * ramp(u, 1.2, 1.5), tilt=-4 * ramp(u, 1.2, 1.6), blush=0.5)],
                   cam=cam_lerp((X117 - 40, 770, 2.5), (X117 - 40, 760, 2.65), ease_out(k)))


# ================================================================= AFTER
def s_now(u, t):
    k = u / dur("now", "fridge")
    y = lerp(1950, 1700, ease_out(k))
    sc = lerp(0.5, 0.42, k)
    return outside(tod="morning", sun=lerp(0.35, 0.5, k), door=ramp(u, 1.2, 1.8),
                   people=[dict(who="mia", x=lerp(300, 250, k), feet=y, view="back", arms="hold", side=1, pose="walk",
                                ph=u * 1.3, s=sc),
                           dict(who="theo", x=lerp(300, 250, k) + 150 * sc / 0.45, feet=y, view="back", arms="hold",
                                side=-1, pose="walk", ph=u * 1.3 + 0.5, s=sc * 1.05)],
                   cam=cam_lerp((480, 1150, 1.0), (420, 1150, 1.12), ease_io(k)))


def s_fridge(u, t):
    k = u / (C["endcard"] - C["fridge"])
    return fridge(n=len(N.FRIDGE_NOTES), cam=cam_lerp((560, 1000, 0.95), (550, 640, 1.9), ease_io(ramp(u, 0.3, 3.0))))


def s_end(u, t):
    k = u / (DURATION - C["endcard"])
    st = lockers(tod="night", door=0.0, cam=cam_lerp((X117, 790, 2.5), (X117, 800, 2.3), ease_io(k)))
    st["darken"] = lerp(1.0, 0.45, ease_io(clamp(u / 0.8)))
    return st


# =================================================================== overlays
WHITE, YELLOW, RED, PINK, BLUE = (255, 255, 255), (255, 214, 77), (255, 92, 80), (255, 120, 150), (140, 200, 255)


def stamp(t0, t1, text, col=YELLOW, cy=300, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def roll(t0, t1, fn, fmt, cy=1430, size=88, col=YELLOW):
    out = []
    fps = 30
    steps = max(1, int(round((t1 - t0) * fps)))
    last = None
    for i in range(steps):
        ta = t0 + i / fps
        n = fn(ta)
        if out and n == last:
            out[-1]["t1"] = ta + 1 / fps
            continue
        out.append(dict(t0=ta, t1=ta + 1 / fps, anim="cut", out=0.01,
                        item=dict(font=E.F_XBOLD, size=size, text=fmt.format(n), cx=W2, cy=cy, stroke=7, fill=col)))
        last = n
    return out


def build():
    S_ = T.ToonShot
    c = C
    shots = [
        S_(0.0, c["split"], h_collage, "hook: the door covered in notes"),
        S_(c["split"], c["days"], h_split, "hook: the same locker, day | night"),
        S_(c["days"], c["nights"], s_days, "I work days"),
        S_(c["nights"], c["missed"], s_nights, "he works nights"),
        S_(c["missed"], c["locker"], s_missed, "twenty minutes"),
        S_(c["locker"], c["shelves"], s_locker, "locker 117"),
        S_(c["shelves"], c["sticky"], s_shelves, "top shelf, bottom shelf"),
        S_(c["sticky"], c["n1"], s_sticky, "a sticky note"),
        S_(c["n1"], c["wrote"], s_n1, "his first note"),
        S_(c["wrote"], c["h1"], s_wrote, "so I wrote back"),
        S_(c["h1"], c["every"], s_h1, "her first note"),
        S_(c["every"], c["notes"], s_every, "every day"),
        S_(c["notes"], c["snacks"], s_notes, "notes"),
        S_(c["snacks"], c["jokes"], s_snacks, "snacks"),
        S_(c["jokes"], c["coffee"], s_jokes, "terrible jokes"),
        S_(c["coffee"], c["clem"], s_coffee, "coffee, still warm"),
        S_(c["clem"], c["worst"], s_clem, "clementines with faces"),
        S_(c["worst"], c["rough"], s_worst, "the worst shift"),
        S_(c["rough"], c["morning"], s_rough, "rough."),
        S_(c["morning"], c["proud"], s_morning, "the next morning"),
        S_(c["proud"], c["face"], s_proud, "I'm proud of you"),
        S_(c["face"], c["hand"], s_face, "I didn't know his face"),
        S_(c["hand"], c["late"], s_hand, "only his handwriting"),
        S_(c["late"], c["code"], s_late, "I stayed late"),
        S_(c["code"], c["gone"], s_code, "a code"),
        S_(c["gone"], c["n364"], s_gone, "he was gone"),
        S_(c["n364"], c["one"], s_364, "364 notes"),
        S_(c["one"], c["lookup"], s_one, "only one"),
        S_(c["lookup"], c["eyes"], s_lookup, "look up."),
        S_(c["eyes"], c["there"], s_eyes, "she looks up"),
        S_(c["there"], c["coffees"], s_there, "he was standing right there"),
        S_(c["coffees"], c["badge"], s_coffees, "two coffees"),
        S_(c["badge"], c["swapped"], s_badge, "a day shift badge"),
        S_(c["swapped"], c["meet"], s_swapped, "he swapped"),
        S_(c["meet"], c["hi"], s_meet, "just to meet me"),
        S_(c["hi"], c["taller"], s_hi, "hi, I'm the night guy"),
        S_(c["taller"], c["now"], s_taller, "taller than your handwriting"),
        S_(c["now"], c["fridge"], s_now, "the same shift"),
        S_(c["fridge"], c["endcard"], s_fridge, "notes on the fridge"),
        S_(c["endcard"], DURATION, s_end, "end card"),
    ]
    hook = dict(t1=c["days"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=80, spans=[("We shared a locker", WHITE)], cx=W2, cy=300,
                               stroke=8)),
        dict(t=at("for a whole") - 0.05, item=dict(font=E.F_XBOLD, size=88, spans=[("for a ", WHITE), ("YEAR", YELLOW)],
                                                   cx=W2, cy=400, stroke=8)),
        dict(t=at("and never") - 0.05, item=dict(font=E.F_XBOLD, size=76, spans=[("...but never met", WHITE)],
                                                 cx=W2, cy=500, stroke=8, emoji=("🌙", 64))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["days"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE NIGHT SHIFT NOTES", cx=W2,
                                                         cy=196, stroke=4, fill=WHITE)),
        stamp(c["days"] + 0.05, c["nights"], "7AM - 7PM", col=YELLOW, cy=300, size=92, emoji=("☀️", 80)),
        stamp(c["nights"] + 0.05, c["missed"], "7PM - 7AM", col=BLUE, cy=300, size=92, emoji=("🌙", 80)),
        stamp(c["missed"] + 1.35, c["missed"] + 2.6, "+20 MIN", col=WHITE, cy=600, size=96),
        stamp(c["locker"] + 0.05, c["shelves"], "LOCKER 117", col=YELLOW, cy=300, size=92),
        stamp(at("Top shelf") + 0.05, at("Bottom shelf") - 0.05, "HERS", col=YELLOW, cy=300, size=92, emoji=("☀️", 76)),
        stamp(at("Bottom shelf") + 0.05, c["sticky"], "HIS", col=BLUE, cy=300, size=92, emoji=("🌙", 76)),
        *roll(c["every"] + 0.05, c["notes"], notes_at, "NOTE #{}"),
        *roll(c["n364"] + 0.05, c["one"] - 0.15, notes_at, "NOTE #{}"),
        stamp(c["one"] - 0.15, c["one"] + 0.9, "NOTE #364", cy=1430, size=88, anim="cut"),
        stamp(c["lookup"] + 0.05, c["eyes"], "NOTE #365", col=YELLOW, cy=1600, size=88),
        stamp(c["late"] + 0.05, c["code"], "7:12 PM", col=WHITE, cy=300, size=88),
        stamp(c["alarm"], c["gone"], "CODE BLUE", col=RED, cy=300, size=100),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=96, text="The Night Shift", cx=W2, cy=600, stroke=8,
                                   fill=YELLOW)),
        dict(t=t0 + 0.45, item=dict(font=E.F_XBOLD, size=96, text="Notes", cx=W2, cy=700, stroke=8, fill=YELLOW,
                                    emoji=("🌙", 80))),
        dict(t=t0 + 1.2, item=dict(font=E.F_XBOLD, size=56, text="Tag the person you'd", cx=W2, cy=1180,
                                   stroke=5, fill=WHITE)),
        dict(t=t0 + 1.35, item=dict(font=E.F_XBOLD, size=56, text="leave notes for", cx=W2, cy=1254,
                                    stroke=5, fill=WHITE, emoji=("☀️", 54))),
    ])
    mute = [(0.0, c["days"]), (c["n1"], c["wrote"]), (c["h1"], c["every"]), (c["proud"], c["face"]),
            (c["lookup"], c["there"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays, caption_mute=mute)
