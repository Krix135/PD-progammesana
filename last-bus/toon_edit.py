"""The Last Bus: a one-off 2D animated short in the style of The Umbrella Girl,
The Paper Planes, The First Date, The Lost Ring and The Snow Heart.

Every frame is drawn in code (tools/toon_bus.py, on top of the Umbrella Girl
renderer and the faces and hands of the earlier films): no photos, no AI
images.  Every cut is cued by a word of the voiceover (`at("some phrase")`,
looked up in audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Sam, 25)
  HOOK      his shaking hands round a folded note ("for the girl in the third
            row, window seat"); the bus at night: her in the third row with a
            book, him two rows back.  "I had one night left to tell her..."
  THE BUS   seven months of the 11:40, the last bus home.  She gets on at the
            library.  Third row, window seat, always a book.  He sits two
            rows back: 212 nights, and he never says a word.  He notices
            things: the tiny stars she draws on the fogged-up window, the
            goodnight she always says to the driver.
  THE NOTE  a job in another city; the calendar: MOVING DAY.  He writes her a
            note ("Hi. I'm the guy two rows back...").  Eleven tries.
  TONIGHT   NEXT STOP: WILLOW LANE / STOP REQUESTED.  His hands shake.  He
            stands up... and she turns round first, presses a note into his
            hand and gets off.  Hers: "Hi. I'm the girl in the third row.
            I've wanted to say hello for seven months."  The two notes side by
            side: the same note.
  THE JUMP  the doors are closing; the driver's eyes in the mirror ("Well?"),
            he turns round: "Go on, son."  Sam jumps.  She's waiting under the
            streetlight: "Took you long enough."  Hers took twelve tries; the
            driver told her he was moving (a wink in the mirror).
  AFTER     he still moved; a year later, so did she.  Now they ride the last
            bus home in the same row; on the fogged window, two little
            people holding hands.

Hidden clues, for rewatchers
  * in the hook (the last night) her book is upside down: she isn't reading
    at all.  Its title: HOW TO SAY HELLO
  * she glances at his reflection in the window and smiles ("But I noticed
    things"), months before the end
  * she says goodnight to the driver every night: he's the one who told
    her Sam was moving (her note: "I heard you're moving")
  * her stars: the gold star clip in her hair, the stars on her note
  * his corkboard keeps just one thing: an N7 ticket, 23:40
"""
import json
import math
import os
import re

import engine as E
import toon as T
import toon_bus as B
import toon_snow as S
import toon_world as WD
from toon_gfx import clamp, ease_in, ease_io, ease_out, lerp, smooth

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
    seven=at("For seven") - CUT,
    eleven=at("The eleven") - CUT,
    every=at("And every") - CUT,
    third=at("Third row") - CUT,
    window=at("Window seat") - CUT,
    book=at("Always a book") - CUT,
    sat=at("I sat") - CUT,
    nights=at("Two hundred") - CUT,
    never=at("and I never") - CUT,
    noticed=at("But I noticed") - CUT,
    stars=at("She drew") - CUT,
    goodnight=at("She always") - CUT,
    job=at("Then I got") - CUT,
    city=at("in another") - CUT,
    tomorrow=at("Tomorrow") - CUT,
    wrote=at("So I wrote") - CUT,
    hi1=at("Hi") - 0.15,
    tries=at("It took me") - CUT,
    stop=at("Her stop") - CUT,
    hands=at("My hands") - CUT,
    stood=at("I stood") - CUT,
    turned=at("and she turned") - CUT,
    pressed=at("She pressed") - CUT,
    gotoff=at("and got off") - CUT,
    hi2=at("Hi", 1) - 0.25,
    mynote=at("It was my") - CUT,
    almost=at("Almost") - CUT,
    doors=at("The doors") - CUT,
    well=at("Well") - CUT,
    goon=at("Go on") - CUT,
    jumped=at("So I jumped") - CUT,
    waiting=at("She was waiting") - CUT,
    enough=at("Took you") - CUT,
    hers=at("Hers took") - CUT,
    turns=at("Turns out") - CUT,
    moved=at("I still") - CUT,
    year=at("A year") - CUT,
    sodid=at("so did she") - CUT,
    now=at("Now we") - CUT,
    samerow=at("in the same") - CUT,
)
C["last"] = end("same row") + 0.25
C["endcard"] = C["last"] + 0.5
DURATION = round(C["endcard"] + 4.4, 2)
C["duration"] = DURATION
C["reqd"] = at("next") + 0.1                    # STOP REQUESTED lights up
C["turn"] = at("turned") + 0.05                 # she turns round
C["leap"] = at("jumped") - 0.1                  # he jumps
C["reveal"] = at("It was my") + 0.05            # the two notes side by side
C["hit"] = C["reveal"]
C["wink"] = at("driver told") + 0.1
CUES = C                                        # the name the music and mix scripts look for


# ================================================================= helpers
def base(render, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.35)
    st.update(kw)
    return st


def bus(**kw):
    return base(B.render_bus, **kw)


def win(**kw):
    return base(B.render_window, **kw)


def street(**kw):
    return base(B.render_street, **kw)


def room(**kw):
    return base(B.render_room, **kw)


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


def talk(t, amt=0.5):
    for w, a, b in WORDS:
        if a <= t < b:
            return 0.12 + amt * abs(math.sin((t - a) * 13.0))
        if a > t:
            break
    return 0.0


def dur(a, b):
    return C[b] - C[a]


def sync_progress(lines, first, t, after_cps=26.0):
    """how many characters of `lines` are written at time t, so the pen keeps
    pace with the voice reading them (the voiced words start at WORDS[first])"""
    toks = " ".join(lines).split()
    offs = []
    pos = 0
    for li, ln in enumerate(lines):
        for m in re.finditer(r"\S+", ln):
            offs.append((pos + m.start(), pos + m.end()))
        pos += len(ln)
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


# ----------------------------------------------------------------- the people, in the bus
ELL_AT = B.seat_at(3, 1, "win")
SAM_AT = B.seat_at(5, 1, "aisle")
FOG = {1: [(B.row_z(3) - 70, B.row_z(3) + 98, 1.0)]}


def star_marks(z0=None, last=False):
    zc = B.row_z(3)
    marks = [(1, -150, zc - 40, 4.5, 1.0), (1, -128, zc - 10, 3.0, 1.0), (1, -168, zc + 20, 3.5, 1.0),
             (1, -140, zc + 52, 4.0, 1.0), (1, -118, zc + 74, 2.6, 1.0)]
    return marks


def ellie(**kw):
    d = dict(who="ellie", at=ELL_AT, arms="book", book=B.BOOKS[0], turn=-0.15, look=-0.1, lookv=0.6)
    d.update(kw)
    return d


def sam(**kw):
    d = dict(who="sam", at=SAM_AT, arms="lap", look=-0.5, lookv=0.1, turn=-0.15)
    d.update(kw)
    return d


REAR_BOTH = (330, 1000, 1.85)       # a camera over the rear view that frames them both
V_REAR = B.View()


def rear_cam(a, b, k):
    return cam_lerp(a, b, k)


def screen_of(V, at_):
    return V.P(*at_)


# ================================================================= HOOK
def h_hands(u, t):
    k = u / 1.15
    return closeup(items=[bokeh_bg(7), B.hands_note_item(x=540, y=1060, shake=0.7)], bg=("#1c2440", "#090c16"),
                   cam=WD.Camera(540, 1000, lerp(1.0, 1.1, ease_out(k))), amb=(0.95, 0.95, 1.0), key_k=0.25,
                   key_at=(760, 400))


def bokeh_bg(seed, warm=True):
    cols = ["#fff0c8", "#ffd690", "#9ac8ff", "#ff9a6a", "#fff6e0"]

    def fn(cv, t):
        from toon_gfx import fill, hash01
        for i in range(16):
            x = 1080 * hash01(seed, i, 1)
            y = 1920 * hash01(seed, i, 2)
            r = 50 + 110 * hash01(seed, i, 3)
            cv.drawCircle(x, y, r, fill(cols[i % 5], 0.12 + 0.1 * hash01(seed, i, 4), blur=r * 0.3))
    return fn


def h_bus(u, t):
    k = u / (C["seven"] - 1.15)
    return bus(people=[ellie(book=B.BOOKS[4], upside=True, look=0.2, lookv=0.4, smile=0.05),
                       sam(arms="note", shake=0.6, look=-0.7, lookv=0.0, brow=0.4)],
               fog=FOG, stars=star_marks(), cam=rear_cam((330, 1010, 1.55), (330, 1010, 1.95), ease_out(k)))


# ================================================================= THE BUS
def s_seven(u, t):
    k = u / dur("seven", "eleven")
    x = lerp(250, 1650, k)
    return street(place="road", bus=dict(x=x, travel=x, beam=1.0,
                                         inside=[dict(who="ellie", dx=520, s=0.15, look=-0.3),
                                                 dict(who="sam", dx=700, s=0.15, look=-0.6)]),
                  road_scroll=0.0, cam=cam_lerp((540, 1260, 1.15), (620, 1260, 1.2), k))


def s_eleven(u, t):
    k = u / dur("eleven", "every")
    return closeup(items=[B.timetable_item()], bg=("#22304e", "#0a0d16"), cam=WD.Camera(540, 1000, lerp(1.05, 1.18, k)),
                   amb=(0.9, 0.92, 1.0), key_k=0.2, rain_amt=1.0)


def s_every(u, t):
    k = u / dur("every", "third")
    door = ease_out(ramp(u, 0.0, 0.5))
    x = lerp(380, 905, ease_io(ramp(u, 0.25, 2.3)))
    step = ramp(u, 2.0, 2.4)
    return street(place="library", stop="shelter", stop_x=20,
                  bus=dict(x=1150, door=door, inside=[dict(who="sam", dx=700, s=0.15, look=-0.8, lookv=0.3)]),
                  people=[dict(who="ellie", x=x, feet=B.WALK_Y - 40 * step, view="back", arms="none",
                               pose="walk" if step < 0.5 else "step", ph=u * 1.6)],
                  cam=cam_lerp((560, 1540, 1.85), (800, 1590, 2.25), ease_io(k)))


def s_third(u, t):
    k = u / dur("third", "window")
    return bus(people=[ellie(book=B.BOOKS[0], page=bump(u, 0.3, 0.5, 0.5, 0.7))], fog=FOG, stars=star_marks(),
               cam=rear_cam((420, 1080, 1.05), (380, 1060, 1.25), ease_out(k)))


def s_window(u, t):
    k = u / dur("window", "book")
    return bus(people=[ellie(book=B.BOOKS[0], turn=-0.45, look=-0.9, lookv=0.2, smile=0.2)], fog=FOG,
               stars=star_marks(), cam=rear_cam((230, 1000, 2.3), (215, 1010, 2.6), ease_out(k)))


def s_book(u, t):
    k = u / dur("book", "sat")
    return bus(people=[ellie(book=B.BOOKS[0], page=ramp(u, 0.6, 1.0), smile=0.35, lookv=0.8)], fog=FOG,
               stars=star_marks(), cam=rear_cam((210, 1060, 3.1), (210, 1075, 3.4), ease_out(k)))


V_OTS = B.View(x=80, y=-185, z=B.row_z(5) + 70, d=-1)


def s_sat(u, t):
    k = u / dur("sat", "nights")
    return bus(view=V_OTS, people=[ellie(book=B.BOOKS[0]), sam(peek=0.3)], fog=FOG, stars=star_marks(),
               cam=rear_cam((440, 1290, 1.45), (450, 1280, 1.6), ease_out(k)))


MONTAGE = [  # night, book, weather, her, him
    (1, 0, "clear", dict(), dict(look=-0.7)),
    (58, 1, "snow", dict(turn=-0.4, look=-0.9, lookv=0.2), dict(look=-0.7, smile=0.2)),
    (143, 2, "clear", dict(arms="draw", side=-1, tip=(-250, 20), turn=-0.6, look=-1.0, lookv=-0.3), dict(look=-0.6,
                                                                                                       smile=0.4)),
    (212, 3, "clear", dict(tilt=-14, eyes_closed=1.0, arms="lap"), dict(look=-0.7, smile=0.25)),
]


def montage(i):
    def fn(u, t):
        night, bk, weather, her, him = MONTAGE[i]
        e = ellie(book=B.BOOKS[bk], **her)
        s = sam(**him)
        a = [(330, 1010, 1.8), (320, 1000, 1.9), (340, 1010, 1.85), (330, 1000, 1.95)][i]
        return bus(people=[e, s], fog=FOG, stars=star_marks(), weather=weather, rain=0.0 if weather == "snow" else 0.6,
                   cam=rear_cam(a, (a[0], a[1], a[2] * 1.06), u / 0.5), seed=i + 1)
    return fn


def s_never(u, t):
    k = u / dur("never", "noticed")
    op = bump(u, 0.15, 0.35, 0.75, 0.95)
    down = ease_io(ramp(u, 0.9, 1.3))
    return bus(people=[ellie(book=B.BOOKS[3]), sam(look=lerp(-0.7, -0.2, down), lookv=lerp(0.0, 0.9, down),
                                                  mouth=0.35 * op, brow=0.5 * down, turn=-0.2)],
               fog=FOG, stars=star_marks(), seat_cut={4: (1,)},
               cam=rear_cam((428, 1060, 3.4), (428, 1050, 3.7), ease_out(k)))


def s_noticed(u, t):
    k = u / dur("noticed", "stars")
    sm = ease_io(ramp(u, 0.5, 1.1))
    return bus(people=[ellie(book=B.BOOKS[3], turn=-0.55, look=-1.0, lookv=-0.1, smile=0.45 * sm, blush=0.3 * sm),
                       sam(look=-0.7)], fog=FOG, stars=star_marks(),
               cam=rear_cam((200, 1010, 3.0), (190, 1010, 3.3), ease_out(k)))


def s_stars(u, t):
    k = u / dur("stars", "goodnight")
    dk = ease_io(ramp(u, 0.25, 1.9))
    marks = [dict(x=250, y=640, size=70, k=1.0), dict(x=780, y=520, size=46, k=1.0), dict(x=330, y=1260, size=56, k=1.0),
             dict(x=830, y=1180, size=40, k=1.0), dict(x=560, y=880, size=120, k=dk, w=26)]
    return win(marks=marks, hand=4 if u < 2.2 else None, fog=1.0, rain=0.7,
               cam=WD.Camera(540, 940, lerp(1.0, 1.08, ease_out(k))))


V_FRONT = B.View(x=10, y=-150, z=500, d=-1)
V_GN = B.View(x=-5, y=-158, z=290, d=-1)


def s_goodnight(u, t):
    k = u / dur("goodnight", "job")
    wave = ease_out(ramp(u, 0.3, 0.7))
    nod = math.sin(ramp(u, 0.8, 1.6) * math.pi)
    return bus(view=V_GN, next_stop="NEXT STOP: LIBRARY RD",
               people=[dict(who="ellie", at=(52, -165, 160), full=True, arms="wave", side=-1, k=wave, peek=-0.5)],
               driver=dict(facing=True, turn=0.55, look=0.7, lookv=-0.2, smile=0.7 * ramp(u, 0.6, 1.0),
                           tilt=6 * nod),
               fog=FOG, cam=rear_cam((580, 900, 1.1), (585, 890, 1.2), ease_out(k)), speed=150.0)


# ================================================================= THE NOTE
def s_job(u, t):
    k = u / dur("job", "city")
    return closeup(items=[bokeh_bg(3), B.phone_item(ramp(u, 0.5, 0.7) if u > 0.5 else 0.0)],
                   bg=("#1a2440", "#07090f"), cam=WD.Camera(540, 1000, lerp(1.0, 1.12, ease_out(k))), amb=(1, 1, 1),
                   key_k=0.1)


def s_city(u, t):
    k = u / dur("city", "tomorrow")
    return room(room="his", person=dict(who="sam", x=540, y=930, s=0.95, arms="none", look=0.3, lookv=-0.4,
                                        brow=0.5), balls=0, lamp=0.8,
                cam=cam_lerp((520, 1100, 1.05), (560, 1080, 1.18), ease_io(k)))


def s_tomorrow(u, t):
    k = u / dur("tomorrow", "wrote")
    return closeup(items=[B.calendar_item(ramp(u, 0.35, 1.0))], bg=("#3d4a66", "#1d2436"),
                   cam=WD.Camera(lerp(540, 660, ease_io(k)), lerp(1000, 1040, ease_io(k)), lerp(1.05, 1.5, ease_io(k))),
                   amb=(0.92, 0.9, 0.95), key_k=0.3, key_at=(900, 300))


def s_wrote(u, t):
    k = u / dur("wrote", "hi1")
    return room(room="his", person=dict(who="sam", x=540, y=930, s=0.95, arms="write", lookv=0.8, look=0.1,
                                        brow=0.3), balls=2, sheet={}, lamp=1.0,
                cam=cam_lerp((540, 1100, 1.2), (560, 1060, 1.65), ease_io(k)))


HI1 = _find("Hi")[0]
HI2 = _find("Hi", 1)[0]


def s_hi1(u, t):
    k = u / dur("hi1", "tries")
    prog = sync_progress(B.HIS_LINES, HI1, t)
    return closeup(items=[B.note_writing_item(560, 1000, 1.2, prog, t)], bg=("#5a4632", "#241a12"),
                   cam=WD.Camera(lerp(520, 560, k), lerp(880, 1060, ease_io(k)), lerp(1.25, 1.35, k)),
                   amb=(1.0, 0.96, 0.9), key_k=0.35, key_at=(880, 300))


def s_tries(u, t):
    k = u / dur("tries", "stop")
    n = 11
    bt = {i: (u - 0.12 * i) / 0.3 for i in range(n)}
    return room(room="his", person=dict(who="sam", x=540, y=930, s=0.95, arms="write", writing=1.8, lookv=0.8,
                                        brow=0.6, mouth=0.15), balls=n, ball_t=bt, sheet={}, lamp=1.0,
                cam=cam_lerp((540, 1300, 1.15), (540, 1320, 1.25), ease_io(k)))


# ================================================================= TONIGHT
def s_stop(u, t):
    k = u / dur("stop", "hands")
    tr = C["reqd"] - C["stop"]
    req = 1.0 if u >= tr else 0.0
    push = bump(u, tr - 0.3, tr - 0.05, tr + 0.15, tr + 0.45)
    return closeup(items=[B.led_item(req=req, push=push)], bg=("#2a2e36", "#0d0f14"),
                   cam=WD.Camera(540, 1060, lerp(1.0, 1.1, ease_out(k))), amb=(0.95, 0.95, 1.0), key_k=0.2,
                   key_at=(540, 700))


def s_hands(u, t):
    k = u / dur("hands", "stood")
    return closeup(items=[bokeh_bg(9), B.hands_note_item(x=540, y=1080, shake=1.3)], bg=("#1c2440", "#090c16"),
                   cam=shake(WD.Camera(540, 1040, lerp(1.15, 1.3, ease_out(k))), t, 2.0), amb=(0.95, 0.95, 1.0),
                   key_k=0.25, key_at=(760, 400))


def s_stood(u, t):
    k = u / dur("stood", "turned")
    r = ease_io(ramp(u, 0.0, 0.7))
    x = lerp(52, 34, r)
    if r < 0.35:
        him = sam(at=(x, lerp(-122, -136, r / 0.35), SAM_AT[2]), arms="note", shake=1.0, look=-0.5, lookv=0.0)
    else:
        him = sam(at=(x, lerp(-140, -165, (r - 0.35) / 0.65), SAM_AT[2] - 10), full=True, arms="note", shake=1.0,
                  look=-0.4, lookv=0.2, brow=0.4)
    return bus(people=[ellie(book=B.BOOKS[4], upside=True, look=0.3, lookv=0.3), him], fog=FOG, stars=star_marks(),
               seat_cut={4: (1,)}, cam=rear_cam((440, 990, 2.8), (450, 950, 3.1), ease_out(k)), speed=500.0)


V_TURN = B.View(x=115, y=-160, z=B.row_z(5) + 120, d=-1)


def s_turned(u, t):
    k = u / dur("turned", "pressed")
    tt = C["turn"] - C["turned"]
    turned = u >= tt
    up = ease_out(ramp(u, 0.0, tt))
    her = dict(who="ellie", at=(10, lerp(-140, -165, up), B.row_z(3) - 4), full=up > 0.5, view="back",
               arms="none")
    if turned:
        v = ease_out(ramp(u, tt, tt + 0.5))
        her = dict(who="ellie", at=(10, -165, B.row_z(3) - 4), full=True, facing=True, arms="give", k=ramp(u, tt + 0.2,
                                                                                                         tt + 0.9),
                   turn=lerp(-0.8, 0.05, v), look=lerp(-0.6, 0.15, v), lookv=-0.2, smile=0.5 * v, blush=0.6 * v)
    him = dict(who="sam", at=(20, -165, B.row_z(5) - 6), full=True, view="back", arms="pole", side=-1, pole_x=-170,
               pole_y=40, peek=0.2)
    return bus(view=V_TURN, people=[her, him], fog=FOG, stars=star_marks(), speed=300.0,
               cam=rear_cam((262, 1010, 2.6), (262, 1000, 3.0), ease_out(k)))


def s_pressed(u, t):
    k = u / dur("pressed", "gotoff")
    return closeup(items=[bokeh_bg(11), B.give_item(ramp(u, 0.0, 1.6))], bg=("#20283f", "#0a0d18"),
                   cam=WD.Camera(540, 1000, lerp(1.0, 1.1, ease_out(k))), amb=(1, 0.98, 0.96), key_k=0.25,
                   key_at=(700, 300))


WILLOW_BUS = 1320
DOOR_X = WILLOW_BUS - 185


def sam_in_door(**kw):
    d = dict(who="sam", dx=185, full=True, s=0.2, y=B.BUS_Y - 46 - 1030 * 0.2, arms="note", look=-0.6)
    d.update(kw)
    return d


def s_gotoff(u, t):
    k = u / dur("gotoff", "hi2")
    w = ease_io(ramp(u, 0.0, 1.3))
    return street(place="willow", light=330, light_dir=1, light_h=640, stop="sign", stop_x=1000,
                  bus=dict(x=WILLOW_BUS, door=1.0, inside=[sam_in_door()]),
                  people=[dict(who="ellie", x=lerp(DOOR_X - 60, 560, w), feet=B.WALK_Y, pose="walk", ph=u * 1.6,
                               arms="none", turn=-0.3, look=-0.4, smile=0.3)],
                  cam=cam_lerp((900, 1520, 1.85), (760, 1520, 1.95), ease_io(k)))


def s_hi2(u, t):
    k = u / dur("hi2", "mynote")
    prog = sync_progress(B.HER_LINES, HI2, t, after_cps=60.0)
    uf = ease_out(ramp(u, 0.0, 0.55))
    return closeup(items=[bokeh_bg(5), B.note_page_item(x=540, y=980, sc=1.28, who="hers", progress=prog, unfold=uf,
                                                        rot=-2)],
                   bg=("#2a2f48", "#0d1020"), cam=WD.Camera(540, lerp(900, 1050, ease_io(k)), lerp(1.12, 1.22, k)),
                   amb=(1.0, 0.98, 0.95), key_k=0.3, key_at=(760, 300))


def s_compare(u, t):
    u2 = t - C["mynote"]
    slide = ease_out(ramp(u2, 0.0, 0.45))
    hl = {}
    for j, li in enumerate((0, 2, 3, 5)):
        hl[li] = ramp(u2, 0.55 + 0.32 * j, 0.85 + 0.32 * j)
    his = B.note_page_item(x=lerp(-500, 285, slide), y=930, sc=0.7, who="his", rot=-4, hl=hl)
    hers = B.note_page_item(x=lerp(540, 800, slide), y=lerp(980, 1010, slide), sc=lerp(1.28, 0.7, slide), who="hers",
                            rot=lerp(-2, 3, slide), hl=hl)
    zoom = lerp(1.0, 1.06, ease_out(clamp(u2 / 3.2)))
    return closeup(items=[bokeh_bg(5), hers, his], bg=("#2a2f48", "#0d1020"), cam=WD.Camera(540, 980, zoom),
                   amb=(1.0, 0.98, 0.95), key_k=0.3, key_at=(760, 300))


# ================================================================= THE JUMP
def s_doors(u, t):
    k = u / dur("doors", "well")
    door = lerp(1.0, 0.4, ease_io(ramp(u, 0.1, 1.3)))
    blink = 1.0 if (u * 2.5) % 1.0 < 0.5 else 0.0
    return street(place="willow", light=330, light_dir=1, light_h=640, stop="sign", stop_x=1000,
                  bus=dict(x=WILLOW_BUS, door=door, inside=[sam_in_door(arms="read", note_col="#f7ead2", look=-0.7,
                                                                       lookv=0.1, brow=0.5)]),
                  people=[dict(who="ellie", x=470, feet=B.WALK_Y, arms="none", turn=0.4, look=0.8, lookv=-0.1,
                               smile=0.2)],
                  front=[door_light(blink)], cam=cam_lerp((1020, 1380, 2.0), (1060, 1380, 2.3), ease_io(k)))


def door_light(on):
    def fn(cv, t):
        from toon_gfx import fill
        x, y = WILLOW_BUS - 185, B.BUS_Y - 380
        cv.drawCircle(x, y, 9, fill("#ff8a2a" if on else "#5a3a20"))
        if on:
            cv.drawCircle(x, y, 30, fill("#ff8a2a", 0.4, blur=10))
    return fn


def s_well(u, t):
    k = u / dur("well", "goon")
    return closeup(items=[B.mirror_item("raise")], bg=("#1a2440", "#07090f"),
                   cam=WD.Camera(540, 940, lerp(1.1, 1.22, ease_out(k))), amb=(0.95, 0.95, 1.0), key_k=0.15)


V_DRV = B.View(x=-30, y=-150, z=420, d=-1)


def s_goon(u, t):
    k = u / dur("goon", "jumped")
    nod = math.sin(ramp(u, 0.6, 1.4) * math.pi * 2) * ramp(u, 0.6, 0.8)
    return bus(view=V_DRV, speed=0.0, sway=0.2,
               driver=dict(facing=True, turn=0.35, look=0.15, lookv=0.0, smile=0.75, brow_up=0.4,
                           mouth=talk(t, 0.5), tilt=8 * nod),
               fog=FOG, cam=rear_cam((446, 1030, 4.2), (446, 1030, 4.6), ease_out(k)))


def s_jumped(u, t):
    k = u / dur("jumped", "waiting")
    j = ease_io(ramp(u, 0.1, 0.75))
    land = ramp(u, 0.75, 0.9)
    door = 1.0 if u < 0.9 else lerp(1.0, 0.0, ease_io(ramp(u, 0.9, 1.3)))
    pull = ease_in(ramp(u, 1.1, 1.4))
    x = lerp(DOOR_X - 10, DOOR_X - 220, j)
    feet = lerp(B.BUS_Y - 46, B.WALK_Y, j) - math.sin(math.pi * j) * 160
    inside = []
    people = [dict(who="ellie", x=470, feet=B.WALK_Y, arms="none", turn=0.4, look=0.8, smile=0.6 * land, brow_up=0.5)]
    if u < 0.1:
        inside = [sam_in_door()]
    else:
        people.append(dict(who="sam", x=x, feet=feet, pose="jump" if j < 0.98 else "stand", jk=j, arms="none",
                           look=-0.6, lookv=0.2, smile=0.3 * land))
    return street(place="willow", light=330, light_dir=1, light_h=640, stop="sign", stop_x=1000,
                  bus=dict(x=WILLOW_BUS + 300 * pull, door=door, inside=inside, travel=300 * pull),
                  people=people, cam=shake(cam_lerp((900, 1430, 1.7), (800, 1460, 1.75), ease_io(k)), t,
                                           6 * bump(u, 0.74, 0.78, 0.82, 0.95)))


def s_waiting(u, t):
    k = u / dur("waiting", "enough")
    w = ease_io(ramp(u, 0.0, 1.8))
    return street(place="willow", light=330, light_dir=1, light_h=640, stop="sign", stop_x=1000,
                  people=[dict(who="ellie", x=470, feet=B.WALK_Y, arms="none", turn=0.2, look=0.4, lookv=-0.1,
                               smile=0.7, blush=0.4),
                          dict(who="sam", x=lerp(900, 640, w), feet=B.WALK_Y + 30, view="back", pose="walk" if w < 0.97
                               else "stand", ph=u * 1.5, arms="note", peek=-0.4)],
                  cam=cam_lerp((600, 1500, 1.6), (500, 1480, 1.9), ease_io(k)))


def s_enough(u, t):
    k = u / dur("enough", "hers")
    return street(place="willow", light=330, light_dir=1, light_h=640, stop="sign", stop_x=1000, bg_blur=6.0,
                  people=[dict(who="ellie", x=470, feet=B.WALK_Y, arms="none", turn=0.25, look=0.3, lookv=-0.25,
                               smile=0.75, brow_up=0.6, mouth=talk(t, 0.45), tilt=-4)],
                  cam=cam_lerp((470, 1545, 4.4), (470, 1540, 4.8), ease_out(k)))


def s_hers(u, t):
    k = u / dur("hers", "turns")
    return room(room="hers", person=dict(who="ellie", x=540, y=930, s=0.95, arms="write", writing=1.2, lookv=0.8,
                                         brow=0.4, smile=0.15), balls=12, sheet={}, lamp=1.0,
                cam=cam_lerp((540, 1300, 1.15), (540, 1200, 1.3), ease_io(k)))


def s_turns(u, t):
    k = u / dur("turns", "moved")
    return closeup(items=[B.mirror_item("wink", t0=C["wink"] - 0.35)], bg=("#1a2440", "#07090f"),
                   cam=WD.Camera(540, 940, lerp(1.05, 1.3, ease_io(k))), amb=(0.95, 0.95, 1.0), key_k=0.15)


# ================================================================= AFTER
def s_moved(u, t):
    k = u / dur("moved", "year")
    return room(room="his", person=None, empty=True, balls=0, lamp=0.0,
                cam=cam_lerp((480, 1150, 1.1), (620, 1150, 1.15), ease_io(k)))


def s_year(u, t):
    k = u / dur("year", "sodid")
    x = lerp(150, 1150, ease_out(ramp(u, 0.0, 1.1)))
    return street(place="city2", light=300, rain=0.4,
                  bus=dict(x=x, travel=x, door=0.0, route="22  LAKE STREET"),
                  people=[dict(who="sam", x=560, feet=B.WALK_Y, arms="none", turn=0.4, look=0.7, lookv=-0.1)],
                  cam=cam_lerp((700, 1480, 1.45), (660, 1490, 1.55), ease_io(k)))


def s_sodid(u, t):
    k = u / dur("sodid", "now")
    door = ease_out(ramp(u, 0.0, 0.3))
    w = ease_io(ramp(u, 0.2, 1.3))
    meet = ease_io(ramp(u, 0.6, 1.3))
    return street(place="city2", light=300, rain=0.4,
                  bus=dict(x=1150, door=door, route="22  LAKE STREET"),
                  people=[dict(who="sam", x=560, feet=B.WALK_Y, arms="none", turn=0.4, look=0.8, smile=0.8 * meet),
                          dict(who="ellie", x=lerp(1150 - 185, 700, w), feet=B.WALK_Y, pose="walk" if w < 0.98 else
                               "stand", ph=u * 1.6, suitcase=True, arms="none", turn=-0.4, look=-0.8, smile=0.8)],
                  cam=cam_lerp((760, 1500, 1.7), (640, 1500, 1.9), ease_io(k)))


NEW_ELL = B.seat_at(3, 1, "win")
NEW_SAM = B.seat_at(3, 1, "aisle")


def s_now(u, t):
    k = u / dur("now", "samerow")
    e = dict(who="ellie", at=(NEW_ELL[0], -116, NEW_ELL[2]), arms="book", book=B.BOOKS[4], tilt=12, turn=0.3,
             look=0.2, lookv=0.6, smile=0.6, eyes_closed=0.0)
    s = dict(who="sam", at=(NEW_SAM[0] - 2, -124, NEW_SAM[2]), arms="lap", turn=-0.2, look=-0.4, lookv=0.5,
             smile=0.7)
    return bus(bus="new", people=[e, s], fog=FOG, stars=star_marks(),
               cam=rear_cam((250, 1010, 2.3), (250, 1000, 2.7), ease_io(k)))


def s_samerow(u, t):
    k = u / (C["endcard"] - C["samerow"])
    dk = ease_io(ramp(u, 0.1, 1.4))
    marks = [dict(x=250, y=640, size=70, k=1.0), dict(x=800, y=500, size=46, k=1.0), dict(x=840, y=1180, size=40, k=1.0),
             dict(x=540, y=980, size=150, k=dk, kind="two", w=24)]
    return win(marks=marks, hand=3 if u < 1.5 else None, fog=1.0, rain=0.5, hand_s=1.4,
               cam=WD.Camera(540, 900, lerp(1.0, 1.06, ease_out(k))))


def s_end(u, t):
    k = u / (DURATION - C["endcard"])
    x = lerp(700, 1500, ease_in(clamp(k * 1.1)))
    st = street(place="road", rain=0.6,
                bus=dict(x=x, travel=x, inside=[dict(who="ellie", dx=520, s=0.15, tilt=10, smile=0.6),
                                                dict(who="sam", dx=545, s=0.15, smile=0.6, turn=-0.2)]),
                cam=cam_lerp((540, 1280, 1.2), (560, 1260, 1.12), ease_io(k)))
    st["darken"] = lerp(1.0, 0.5, ease_io(clamp(u / 0.8)))
    return st


# =================================================================== overlays
WHITE, YELLOW, RED, PINK = (255, 255, 255), (255, 214, 77), (255, 92, 80), (255, 120, 150)


def stamp(t0, t1, text, col=YELLOW, cy=300, size=96, anim="stamp", emoji=None):
    item = dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col)
    if emoji:
        item["emoji"] = emoji
    return dict(t0=t0, t1=t1, anim=anim, out=0.2, item=item)


def roll(t0, t1, n0, n1, fmt, ease=smooth, cy=1430, size=88, col=YELLOW):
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
                        item=dict(font=E.F_XBOLD, size=size, text=fmt.format(n), cx=W2, cy=cy, stroke=7, fill=col)))
        last = n
    return out


def build():
    S_ = T.ToonShot
    c = C
    q = dur("nights", "never") / 4
    shots = [
        S_(0.0, 1.15, h_hands, "hook: his hands, the note"),
        S_(1.15, c["seven"], h_bus, "hook: the bus, her, him"),
        S_(c["seven"], c["eleven"], s_seven, "the last bus home"),
        S_(c["eleven"], c["every"], s_eleven, "11:40"),
        S_(c["every"], c["third"], s_every, "she gets on at the library"),
        S_(c["third"], c["window"], s_third, "third row"),
        S_(c["window"], c["book"], s_window, "window seat"),
        S_(c["book"], c["sat"], s_book, "always a book"),
        S_(c["sat"], c["nights"], s_sat, "two rows back"),
        S_(c["nights"], c["nights"] + q, montage(0), "night 1"),
        S_(c["nights"] + q, c["nights"] + 2 * q, montage(1), "night 58"),
        S_(c["nights"] + 2 * q, c["nights"] + 3 * q, montage(2), "night 143"),
        S_(c["nights"] + 3 * q, c["never"], montage(3), "night 212"),
        S_(c["never"], c["noticed"], s_never, "never said a word"),
        S_(c["noticed"], c["stars"], s_noticed, "I noticed things"),
        S_(c["stars"], c["goodnight"], s_stars, "stars on the window"),
        S_(c["goodnight"], c["job"], s_goodnight, "goodnight to the driver"),
        S_(c["job"], c["city"], s_job, "the job"),
        S_(c["city"], c["tomorrow"], s_city, "another city"),
        S_(c["tomorrow"], c["wrote"], s_tomorrow, "moving day"),
        S_(c["wrote"], c["hi1"], s_wrote, "so I wrote her a note"),
        S_(c["hi1"], c["tries"], s_hi1, "his note"),
        S_(c["tries"], c["stop"], s_tries, "eleven tries"),
        S_(c["stop"], c["hands"], s_stop, "stop requested"),
        S_(c["hands"], c["stood"], s_hands, "my hands were shaking"),
        S_(c["stood"], c["turned"], s_stood, "I stood up"),
        S_(c["turned"], c["pressed"], s_turned, "she turned around first"),
        S_(c["pressed"], c["gotoff"], s_pressed, "a note into my hand"),
        S_(c["gotoff"], c["hi2"], s_gotoff, "and got off"),
        S_(c["hi2"], c["mynote"], s_hi2, "her note"),
        S_(c["mynote"], c["doors"], s_compare, "the same note"),
        S_(c["doors"], c["well"], s_doors, "the doors were closing"),
        S_(c["well"], c["goon"], s_well, "well?"),
        S_(c["goon"], c["jumped"], s_goon, "go on, son"),
        S_(c["jumped"], c["waiting"], s_jumped, "so I jumped"),
        S_(c["waiting"], c["enough"], s_waiting, "under the streetlight"),
        S_(c["enough"], c["hers"], s_enough, "took you long enough"),
        S_(c["hers"], c["turns"], s_hers, "twelve tries"),
        S_(c["turns"], c["moved"], s_turns, "the driver told her"),
        S_(c["moved"], c["year"], s_moved, "I still moved"),
        S_(c["year"], c["sodid"], s_year, "a year later"),
        S_(c["sodid"], c["now"], s_sodid, "so did she"),
        S_(c["now"], c["samerow"], s_now, "the same row"),
        S_(c["samerow"], c["endcard"], s_samerow, "two little people"),
        S_(c["endcard"], DURATION, s_end, "end card"),
    ]
    hook = dict(t1=c["seven"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=84, spans=[("I had ", WHITE), ("ONE NIGHT", YELLOW)],
                               cx=W2, cy=300, stroke=8)),
        dict(t=at("left") - 0.05, item=dict(font=E.F_XBOLD, size=76, spans=[("left to tell her...", WHITE)],
                                            cx=W2, cy=396, stroke=8, emoji=("💌", 66))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["seven"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE LAST BUS", cx=W2,
                                                          cy=196, stroke=4, fill=WHITE)),
        stamp(c["eleven"] + 0.05, c["every"], "11:40 PM", col=WHITE, cy=300, size=84),
        stamp(c["third"] + 0.05, c["sat"], "ROW 3", col=YELLOW, cy=300, size=92),
        stamp(c["sat"] + 0.05, c["nights"], "ROW 5", col=YELLOW, cy=300, size=92),
        *roll(c["nights"] + 0.02, c["never"] - 0.2, 1, 212, "NIGHT #{}", ease=lambda x: ease_in(x) ** 0.8),
        stamp(c["never"] - 0.2, c["never"] + 0.6, "NIGHT #212", cy=1430, size=88, anim="cut"),
        stamp(c["tomorrow"] + 0.7, c["wrote"], "1 NIGHT LEFT", col=RED, cy=1600, size=96),
        *roll(c["tries"] + 0.05, c["stop"] - 0.3, 1, 11, "TRY #{}", ease=lambda x: x, cy=300, size=92),
        stamp(c["stop"] - 0.3, c["stop"], "TRY #11", cy=300, size=92, anim="cut"),
        stamp(c["almost"] + 0.1, c["doors"], "THE SAME NOTE.", col=YELLOW, cy=300, size=88),
        stamp(c["hers"] + 0.45, c["turns"], "TRY #12", col=PINK, cy=300, size=92),
        stamp(c["year"] + 0.05, c["now"] - 0.1, "1 YEAR LATER", col=WHITE, cy=300, size=84),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=112, text="The Last Bus", cx=W2, cy=640, stroke=8,
                                   fill=YELLOW)),
        dict(t=t0 + 1.2, item=dict(font=E.F_XBOLD, size=56, text="Tag the person you'd", cx=W2, cy=820,
                                   stroke=5, fill=WHITE)),
        dict(t=t0 + 1.35, item=dict(font=E.F_XBOLD, size=56, text="write a note to", cx=W2, cy=894,
                                    stroke=5, fill=WHITE, emoji=("💌", 54))),
    ])
    mute = [(0.0, c["seven"]), (c["hi1"], c["tries"]), (c["hi2"], c["mynote"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays, caption_mute=mute)
