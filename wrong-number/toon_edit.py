"""The Wrong Number: a one-off 2D animated short in the style of The Umbrella
Girl, The Paper Planes, The First Date, The Lost Ring, The Snow Heart, The Last
Bus, The Night Shift Notes, The Rival, The Red Thread, Grandpa's Library Book
and The Time Capsule.

Every frame is drawn in code (tools/toon_wrong.py, on top of the renderer and
the faces and hands of the earlier films): no photos, no AI images.  Every cut
is cued by a word of the voiceover (`at("some phrase")`, looked up in
audio/voiceover_words.json), so a new recording re-times the film.

Story (told by Zoe, 24, apartment 4B)
  HOOK      a text thread racing by at 2 a.m., "Wrong Number" at the top.
            Then a split screen: her, laughing at her phone in the dark; a
            stranger on the other side of the line, a silhouette with glasses.
  NIGHT 1   her best friend Jess got a new number; her thumbs didn't.  At two
            in the morning she texts the old one: "I just ate a whole pizza.
            Alone. Judge me."  A stranger: "Not judging. But I need to know the
            toppings."  "Sorry! Wrong number."  "No worries. For the record...
            pineapple is valid."  She laughs out loud, alone, in the dark.
  MONTHS    the next night she renames him Wrong Number and texts him on
            purpose.  He calls her Pineapple.  Every night, for five months
            (NIGHT 150), while every morning she nods at her neighbour in the
            hallway: him with wet hair and a towel, her with burnt toast.  She
            tells Wrong Number her neighbour sings in the shower, badly; he says
            his burns toast every morning.  No photos, no calls: the rule.
            Then: "I think I'm falling for a wrong number."
  MEET      Saturday, seven, the café on the corner.  She opens her door; her
            neighbour opens his.  They nod.  Same lift, not a word.  She texts
            "On my way" -- and his phone buzzes.  "Pineapple?"
  TWIST     five months, one wall: the split-screen line was the wall between
            4B and 4C all along.  Every text went out to the mast on the hill
            and came back in two metres away.  The bad singing: him.  The burnt
            toast: her.
  ENDING    he's still Wrong Number in her phone.  Best mistake she ever made.

Hidden clues, for rewatchers
  * the moon: in every night shot her window shows the left half of a big
    full moon and his the right half -- the same moon, cut by one wall
  * the split-screen line is exactly where the wall is; the clocks on both
    nightstands say 2:04
  * the stranger in the dark wears glasses (the phone glints in them) and a
    green hoodie (his sleeves on the phone); the neighbour in the hallway wears
    glasses too, his hair wet from the shower
  * she complains about the singing while the music notes drift in from his
    side; she always holds toast in the hallway
  * the café on the corner is on the ground floor of their own building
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
import toon_wrong as WN  # noqa: E402

R_ = WN.R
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


NUM = {"two": "2", "seven": "7", "five": "5"}


def _display_words():
    """the captions: numbers as figures ("at 2 in the morning", "5 months.")"""
    out = []
    for w, a, b in WORDS:
        key = w.lower()
        if key in NUM:
            rep = NUM[key]
            out.append((rep, a, b))
        else:
            out.append((w, a, b))
    return out


CAP_WORDS = _display_words()

CUT = 0.10
C = dict(
    split=at("and it changed") - 0.05,
    best=at("My best") - CUT,
    two=at("So at two") - CUT,
    pizza=at("I just ate") - CUT,
    reply1=at("Not judging.") - 0.09,
    face1=at("But I need") - CUT,
    sorry=at("Sorry!") - 0.35,
    worries=at("No worries.") - 0.4,
    laugh=at("I laughed") - CUT,
    next=at("The next night...") - CUT,
    back=at("He texted back.") - CUT,
    every=at("And every night") - CUT,
    bad=at("Bad day.") - CUT,
    neighbor=at("My neighbor sings") - CUT,
    ha=at("Ha.") - CUT,
    photos=at("We never sent") - CUT,
    then=at("Then one night,") - CUT,
    falling=at("I think I'm") - 0.25,
    face2=at("a wrong number.") - 0.05,
    met=at("So we finally") - CUT,
    door=at("I opened my door...") - CUT,
    neigh2=at("and my neighbor opened") - CUT,
    nod=at("We nodded.") - CUT,
    lift=at("Same elevator.") - CUT,
    texted2=at("I texted, On") - CUT,
    buzz=at("And his phone") - CUT,
    pine=at("Pineapple?", 1) - 0.12,
    five2=at("Five months.", 1) - CUT,
    laughing=at("We'd been") - CUT,
    sides=at("on opposite sides") - CUT,
    sing=at("The bad singing?") - CUT,
    toast=at("The burnt toast?") - CUT,
    still=at("He's still") - CUT,
    best2=at("Best mistake") - CUT,
)
C["endcard"] = end("made.") + 0.45
DURATION = round(C["endcard"] + 3.7, 2)
C["duration"] = DURATION
C["m2"] = C["every"] + 0.5                          # the montage: night / morning / night / morning
C["m3"] = C["every"] + 0.95
C["m4"] = at("For five months.") - 0.1
C["face1b"] = at("toppings.") + 0.05
C["buzz2"] = at("buzzed.")                         # cut to his phone: the banner
C["send1"] = end("Judge me.") - 0.15               # her first text goes
C["dots1"] = C["send1"] + 0.25
C["rename"] = at("The next") + 0.05
C["purpose"] = end("on purpose.") - 0.25
C["onmyway"] = end("On my way.") - 0.05
C["bzz"] = at("And his phone") + 0.3               # the buzz (the sound and the shake)
C["say"] = at("Pineapple?", 1)                     # he says it
C["wall"] = at("One wall.")                        # the line becomes the wall
C["reveal"] = at("Five months.", 1)                # his face comes up
C["him"] = at("Him.", 1)
C["me"] = at("Me.", 2)
C["heart"] = at("mistake") + 0.1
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


def cam_path(keys, t, par=1.0):
    """keys [(t, (cx, cy, zoom))]: eased moves between them"""
    if t <= keys[0][0]:
        return WD.Camera(*keys[0][1], k=par)
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return cam_lerp(a, b, ease_io((t - t0) / max(1e-6, t1 - t0)), par=par)
    return WD.Camera(*keys[-1][1], k=par)


def move(a, b, t0, t1, t, par=0.6):
    return cam_lerp(a, b, ease_io(ramp(t, t0, t1)), par=par)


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


def chip(text_fn, y=250, a_fn=None, col="#ffe8b0", edge="#d8b45a"):
    """a dark rounded chip at the top (a clock / night counter)"""
    def fn(cv, t):
        a = a_fn(t) if a_fn else 1.0
        if a <= 0:
            return
        txt = text_fn(t)
        w = 70 + 30 * len(txt)
        with WN.Xf(cv, W2, y):
            cv.drawPath(WN.rrect(-w / 2, -46, w, 92, 46), WN.fill("#0a0c18", 0.66 * a))
            cv.drawPath(WN.rrect(-w / 2, -46, w, 92, 46), WN.stroke(edge, 3, a=0.8 * a))
            R_.text(cv, txt, 0, 18, WN.F_XBOLD, 52, col, a=a)
    return fn


FY_BED = WN.MATTRESS_Y - 440 * WN.BED_S          # their faces, sitting up in bed
FY_STAND = WN.FLOOR_Y - 30 - 1030 * WN.BED_S       # standing on floor 4


def zoe(**kw):
    d = dict(who="zoe", x=WN.HER_X, y=FY_BED, s=WN.BED_S, arms="phone", phone_y=250, bed=True, glow=1.0, lookv=0.6,
             look=0.0, smile=0.3)
    d.update(kw)
    return d


def leo(**kw):
    d = dict(who="leo", x=WN.HIS_X, y=FY_BED, s=WN.BED_S, arms="phone", phone_y=250, bed=True, glow=1.0, lookv=0.6,
             look=0.0, smile=0.3)
    d.update(kw)
    return d


def laughing(t, ph=0.0):
    """a giggle: the shoulders bounce, eyes squeeze"""
    return dict(bounce=-3 * abs(math.sin((t + ph) * 11)), eyes_closed=0.8, smile=1.0, mouth=0.45 + 0.2 * abs(
        math.sin((t + ph) * 11)))


def clock_chip(t0, t1):
    return chip(lambda tt: "2:04 AM", y=200, a_fn=lambda tt: bump(tt, t0, t0 + 0.2, t1 - 0.15, t1))


def night_chip(t0, t1, fixed=None, y=200):
    return chip(lambda tt: "NIGHT %d" % (fixed if fixed else night_count(tt)), y=y, col="#cfe0ff", edge="#7a9ad8",
                a_fn=lambda tt: bump(tt, t0, t0 + 0.15, t1 - 0.15, t1))


def night_count(t):
    return int(round(keyed(t, [(C["every"], 3), (C["m2"], 30), (C["m3"], 61), (C["m4"], 120),
                               (at("months.") + 0.1, 150)])))


def rooms(t, **kw):
    st = dict(sky="night", wall=0.0, sil=1.0, fairy=1.0)
    st.update(kw)
    return base(WN.render_rooms, **st)


# ================================================================= the threads
# (pop time, entry, typing dots from) -- shared by her phone and his
def _thread():
    c = C
    return [
        (-9.0, dict(sep="Today 2:04 AM"), None),
        (c["send1"], dict(me=True, txt="I just ate a whole pizza. Alone. Judge me. 🍕"), None),
        (at("Not judging."), dict(txt="Not judging. But I need to know the toppings. 🤔"), c["dots1"]),
        (at("Sorry!"), dict(me=True, txt="Sorry! Wrong number 😳"), None),
        (at("No worries."), dict(txt="No worries. For the record... pineapple is valid 🍍", react="😂",
                                 react_t=at("I laughed")), at("No worries.") - 0.45),
        (c["rename"] + 0.3, dict(sep="Tue 11:52 PM"), None),
        (c["purpose"], dict(me=True, txt="Hi. It's me again. On purpose 🙈"), None),
        (at("He texted back.") + 0.05, dict(txt="Hey, Pineapple 🍍"), at("He texted back.") - 0.2),
        (at("Bad day.") - 0.3, dict(sep="Mar 3, 12:40 AM"), None),
        (at("Bad day."), dict(me=True, txt="Bad day."), None),
        (at("Tell me everything."), dict(txt="Tell me everything."), at("Tell me everything.") - 0.4),
        (at("My neighbor sings"), dict(me=True, txt="My neighbor sings in the shower. Badly. 🎤😩"), None),
        (end("every morning.") - 0.05, dict(txt="Ha. Mine burns toast every morning 🍞🔥"), None),
        (at("Then one night,") + 0.2, dict(sep="Fri 2:11 AM"), None),
        (at("I think I'm"), dict(txt="I think I'm falling for a wrong number.", react="❤️",
                                 react_t=at("a wrong number.") - 0.1, hl_t=at("I think I'm") + 0.3),
         at("he wrote...")),
        (at("So we finally"), dict(me=True, txt="Then let's meet 🙈"), None),
        (at("Saturday."), dict(txt="Saturday. 7pm. The café on the corner ☕"), at("Saturday.") - 0.45),
        (at("corner.") - 0.1, dict(me=True, txt="It's a date 😳"), None),
        (at("I texted, On") - 0.1, dict(sep="Sat 6:58 PM"), None),
        (c["onmyway"], dict(me=True, txt="On my way 😬"), None),
    ]


THREAD = _thread()


def thread_at(t, his=False, since=-99.0):
    """the conversation as it stands at time t (his=True: his phone, so 'me'
    flips).  Messages popped before `since` are left out"""
    out = []
    pops = [(tp, m) for tp, m, _ in THREAD if tp <= t and tp >= since]
    for tp, m in pops:
        e = dict(m)
        e["k"] = ramp(t, tp, tp + 0.35) if tp > -5 else 1.0
        if not m.get("sep"):
            e["me"] = m.get("me", False) != his
        if m.get("react") and t >= m["react_t"]:
            e["react_k"] = ramp(t, m["react_t"], m["react_t"] + 0.25)
        else:
            e.pop("react", None)
        if m.get("hl_t"):
            e["hl"] = bump(t, m["hl_t"], m["hl_t"] + 0.3, m["hl_t"] + 1.6, m["hl_t"] + 2.2)
        out.append((tp, e))
    msgs = [(tp, e) for tp, e in out if not e.get("sep")]
    if msgs and msgs[-1][1]["me"]:          # the last text is ours: Delivered (until a reply comes)
        tp, e = msgs[-1]
        e["receipt"] = "Delivered"
        e["rk"] = ramp(t, tp + 0.3, tp + 0.5)
    out = [e for _, e in out]
    for tp, m, dots in THREAD:              # the typing dots of a reply on its way
        if dots is not None and dots <= t < tp and tp >= since:
            out.append(dict(typing=True, k=ramp(t, dots, dots + 0.2)))
    return out


def her_phone(t, since=-99.0, **kw):
    ph = dict(theme="light", name="Wrong Number 📱", avatar="📱", clock="2:04", msgs=thread_at(t, since=since),
              avatar_cols=("#9aa4b8", "#6a7488"))
    ph.update(kw)
    return ph


def his_phone(t, since=-99.0, **kw):
    ph = dict(theme="dark", name="Pineapple 🍍", avatar="🍍", clock="1:12", msgs=thread_at(t, his=True, since=since),
              avatar_cols=("#ffd65a", "#f0a020"))
    ph.update(kw)
    return ph


def typing_state(text, t0, t1, t, kb=1.0):
    """the draft, the key under the thumb and where the thumb is"""
    d, key = WN.typed(text, t0, t1, t)
    tap = None
    if key is not None:
        tap = WN.key_pos(key, kb)
        tap = (tap[0] + 6 * math.sin(t * 40), tap[1])
    return dict(draft=d, key=key if key and key.isalpha() else None), tap


def phone_shot(t, ph, cam=None, who="zoe", bg="her", tap=None, **kw):
    return base(WN.render_phone, phone=ph, who=who, bg=bg, tap=tap, cam=cam or WD.Camera(540, 960, 1.0, k=0.3),
                **kw)


# ================================================================= HOOK
HOOK_MSGS = ["you up? 🌙", "always 😄", "STOP 😂😂", "pineapple is valid 🍍", "goodnight, wrong number",
             "night, pineapple 🍍", "tell me everything", "😂😂😂", "same time tomorrow?", "always."]


def h_phone(u, t):
    msgs = []
    for i, txt in enumerate(HOOK_MSGS):
        tp = -1.0 + 0.24 * i
        if tp <= t:
            msgs.append(dict(txt=txt, me=i % 2 == 0, k=ramp(t, tp, tp + 0.22)))
    ph = dict(theme="light", name="Wrong Number 📱", avatar="📱", clock="2:04", msgs=msgs,
              avatar_cols=("#9aa4b8", "#6a7488"))
    cam = WD.Camera(540, lerp(980, 1040, ramp(t, 0, C["split"])), lerp(1.0, 1.12, ease_in(ramp(t, 0, C["split"]))),
                    k=0.3)
    return phone_shot(t, ph, cam=cam, y=1130, s=1.16, bloom=0.5)


def h_split(u, t):
    k = ramp(t, C["split"], C["best"])
    cam = cam_lerp((540, 980, 1.55), (540, 990, 1.85), ease_out(k))
    cam = shake(cam, t, hit(t, at("life."), 10))
    return rooms(t, cam=cam, people=[zoe(arms="laugh", laugh_k=1.0, **laughing(t)),
                                     leo(arms="laugh", laugh_k=1.0, **laughing(t, 0.4))],
                 pops=[dict(who="zoe", txt="😂", k=ramp(t, C["split"] + 0.1, C["split"] + 0.9)),
                       dict(who="leo", txt="🍍", k=ramp(t, C["split"] + 0.6, C["split"] + 1.4)),
                       dict(who="zoe", txt="STOP 😭", k=ramp(t, C["split"] + 1.1, C["best"] + 0.2))],
                 flash=flash(t, at("life."), 0.12, 0.25), bloom=0.55)


# ================================================================= NIGHT 1
def s_list(u, t):
    new_k = ramp(t, at("new number."), at("new number.") + 0.25)
    old_k = ramp(t, at("didn't."), at("didn't.") + 0.2)
    tap_t = at("thumbs") + 0.1
    tk = ease_io(ramp(t, tap_t, tap_t + 0.3))
    tap = (lerp(205, 30, tk), lerp(540, -130, tk)) if tk > 0 else None
    rows = [dict(name="Jess NEW ✨", av="J", cols=("#7ad08a", "#3aa85a"), prev="NEW NUMBER!! save it 💛📱",
                 when="9:41 PM", dot=True, tag="NEW" if new_k > 0 else None, tag_col="#34c759", tag_a=new_k,
                 sel=0.0),
            dict(name="Jess 💛", av="J", cols=("#f7b267", "#f4845f"), prev="see u tmrw!! 💛", when="Yesterday",
                 tag="OLD" if old_k > 0 else None, tag_a=old_k, sel=0.9 * ramp(t, tap_t + 0.3, tap_t + 0.4)),
            dict(name="Mom 🌷", av="M", cols=("#c8a0e8", "#9a6ad0"), prev="call me when you're up", when="Mon"),
            dict(name="Work 🙃", av="W", cols=("#8ab0e0", "#5a80c0"), prev="Reminder: meeting moved to 9",
                 when="Sun"),
            dict(name="Maya", av="M", cols=("#f0a0a0", "#d06a6a"), prev="lol yes", when="Sat")]
    ph = dict(mode="list", theme="light", clock="2:03", rows=rows)
    cam = move((540, 900, 1.05), (540, 760, 1.32), C["best"], C["two"], t, par=0.3)
    return phone_shot(t, ph, cam=cam, tap=tap, y=1060, s=1.2, bloom=0.45)


def s_two(u, t):
    cam = move((380, 1010, 1.7), (390, 1000, 2.3), C["two"], C["pizza"], t)
    typing = t > at("texted her old") - 0.1
    return rooms(t, cam=cam, people=[zoe(smile=0.15, lookv=0.75 if typing else 0.4, look=0.0 if typing else -0.3,
                                         turn=0.0, brow_up=0.0), leo(glow=0.6)],
                 pizza=(WN.HER_X - 30, 1176, 0.46, 0), hud=[clock_chip(C["two"], C["pizza"])])


def s_type1(u, t):
    txt = "I just ate a whole pizza. Alone. Judge me. 🍕"
    ts, tap = typing_state(txt, at("I just ate") + 0.05, C["send1"] - 0.08, t)
    sent = t >= C["send1"]
    ph = her_phone(t, name="Jess 💛", avatar="J", avatar_cols=("#f7b267", "#f4845f"), kb=1.0,
                   **({} if sent else ts))
    cam = move((540, 1020, 1.08), (540, 1080, 1.2), C["pizza"], C["reply1"], t, par=0.3)
    return phone_shot(t, ph, cam=cam, tap=None if sent else tap, y=960, s=1.3)


def s_reply1(u, t):
    ph = her_phone(t, name="Jess 💛", avatar="J", avatar_cols=("#f7b267", "#f4845f"), kb=0.0)
    cam = move((540, 1000, 1.12), (540, 980, 1.26), C["reply1"], C["face1"], t, par=0.3)
    cam = shake(cam, t, hit(t, at("Not judging."), 5))
    return phone_shot(t, ph, cam=cam, y=960, s=1.3)


def s_face1(u, t):
    k = ease_out(ramp(t, C["face1"], C["face1"] + 0.3))
    cam = move((400, 990, 2.7), (400, 985, 3.0), C["face1"], C["sorry"], t)
    return rooms(t, cam=cam, people=[zoe(brow_up=0.9 * k, mouth=0.45 * k, smile=-0.2, lookv=lerp(0.6, 0.1, k),
                                         look=0.0, blush=0.4 * k)],
                 pizza=(WN.HER_X - 30, 1176, 0.46, 0))


def s_sorry(u, t):
    txt = "Sorry! Wrong number 😳"
    ts, tap = typing_state(txt, C["sorry"] + 0.02, at("Sorry!") - 0.06, t)
    sent = t >= at("Sorry!")
    ph = her_phone(t, name="Jess 💛", avatar="J", avatar_cols=("#f7b267", "#f4845f"), kb=1.0 - ramp(t, at("Sorry!") + 0.6,
                                                                                                      at("Sorry!") + 0.9),
                   **({} if sent else ts))
    cam = move((540, 1000, 1.12), (540, 1000, 1.2), C["sorry"], C["worries"], t, par=0.3)
    return phone_shot(t, ph, cam=cam, tap=None if sent else tap, y=960, s=1.3)


def s_valid(u, t):
    ph = her_phone(t, name="Jess 💛", avatar="J", avatar_cols=("#f7b267", "#f4845f"), kb=0.0)
    cam = cam_path([(C["worries"], (540, 1000, 1.1)), (at("No worries.") + 0.4, (540, 1260, 1.28)),
                    (C["laugh"], (540, 1280, 1.36))], t, par=0.3)
    return phone_shot(t, ph, cam=cam, y=960, s=1.3, bloom=0.5)


def s_laugh(u, t):
    cam = cam_path([(C["laugh"], (400, 990, 2.6)), (at("In the dark.") - 0.25, (420, 995, 2.4)),
                    (C["next"], (540, 1000, 1.6))], t)
    dark = ramp(t, at("In the dark.") - 0.2, at("In the dark.") + 0.4)
    return rooms(t, cam=cam, people=[zoe(arms="laugh", laugh_k=ease_out(ramp(t, C["laugh"], C["laugh"] + 0.3)),
                                         **laughing(t)),
                                     leo(arms="laugh", laugh_k=1.0, **laughing(t, 0.3))],
                 pops=[dict(who="leo", txt="😂", k=ramp(t, at("dark.") + 0.1, C["next"] + 0.3))],
                 pizza=(WN.HER_X - 30, 1176, 0.46, 0), exposure=lerp(1.0, 0.94, dark))


# ================================================================= MONTHS
def s_next(u, t):
    r0 = C["rename"]
    name = "Wrong Number 📱"
    nk = ramp(t, r0 + 0.2, r0 + 0.85)
    chars = list(name)
    editing = r0 <= t < r0 + 1.0
    ne = "".join(chars[:int(round(len(chars) * nk))]) if editing else None
    named = t >= r0 + 1.0
    txt = "Hi. It's me again. On purpose 🙈"
    ts, tap = typing_state(txt, at("I texted him") - 0.05, C["purpose"] - 0.08, t)
    sent = t >= C["purpose"]
    typing = t >= at("I texted him") - 0.05 and not sent
    ph = her_phone(t, name=name if named else "Jess 💛", avatar="📱" if named else "J",
                   avatar_cols=("#9aa4b8", "#6a7488") if named else ("#f7b267", "#f4845f"), name_edit=ne,
                   kb=1.0 if (typing or editing) else 0.0,
                   clock="11:52", since=C["rename"], **(ts if typing else {}))
    cam = move((540, 600, 1.35), (540, 1000, 1.1), C["next"] + 0.6, at("I texted him"), t, par=0.3)
    return phone_shot(t, ph, cam=cam, tap=tap if typing else None, y=960, s=1.3,
                      hud=[night_chip(C["next"], at("I texted him") - 0.15, fixed=2)])   # (above the phone)


def s_back(u, t):
    ph = her_phone(t, clock="11:53", since=C["rename"])
    cam = move((540, 1060, 1.15), (540, 1100, 1.25), C["back"], C["every"], t, par=0.3)
    cam = shake(cam, t, hit(t, at("He texted back.") + 0.05, 5))
    return phone_shot(t, ph, cam=cam, y=960, s=1.3, bloom=0.5)


def s_m1(u, t):
    cam = move((540, 990, 1.7), (540, 990, 1.85), C["every"], C["m2"], t)
    return rooms(t, cam=cam, people=[zoe(**laughing(t)), leo(**laughing(t, 0.2))],
                 pops=[dict(who="zoe", txt="🌙", k=ramp(t, C["every"], C["every"] + 0.5), fade=False),
                       dict(who="leo", txt="😄", k=ramp(t, C["every"] + 0.25, C["every"] + 0.75), fade=False)],
                 hud=[night_chip(C["every"], C["bad"])])


def _hall_morning(t, season, cam):
    return base(WN.render_hall, season=season, cam=cam, open_b=1.0, open_c=1.0, hud=[night_chip(C["every"], C["bad"])],
                people=[dict(who="zoe", x=WN.DOOR_B, arms="toast", k=1.0, smile=0.4, turn=0.35, look=0.7,
                             tilt=4 * math.sin(t * 5)),
                        dict(who="leo", outfit="tee", wet=1.0, x=WN.DOOR_C, arms="nod_wave", k=1.0, smile=0.4,
                             turn=-0.35, look=-0.7, lookv=0.15 + 0.15 * math.sin(t * 6))])


def s_m2(u, t):
    return _hall_morning(t, "autumn", move((450, 1130, 1.2), (450, 1130, 1.28), C["m2"], C["m3"], t))


def s_m3(u, t):
    cam = move((540, 990, 1.85), (540, 990, 1.7), C["m3"], C["m4"], t)
    return rooms(t, cam=cam, people=[zoe(arms="laugh", laugh_k=1.0, **laughing(t)), leo(**laughing(t, 0.5))],
                 pops=[dict(who="leo", txt="😂", k=ramp(t, C["m3"], C["m3"] + 0.5), fade=False)],
                 hud=[night_chip(C["every"], C["bad"])])


def s_m4(u, t):
    season = "winter" if t < C["m4"] + 0.45 else "spring"
    return _hall_morning(t, season, move((450, 1130, 1.2), (460, 1130, 1.32), C["m4"], C["bad"], t))


def s_bad(u, t):
    ph = her_phone(t, clock="12:40", since=at("Bad day.") - 0.31)
    cam = move((540, 1270, 1.32), (540, 1340, 1.44), C["bad"], C["neighbor"], t, par=0.3)
    return phone_shot(t, ph, cam=cam, y=960, s=1.3)


def s_ears(u, t):
    k = ease_out(ramp(t, C["neighbor"], C["neighbor"] + 0.4))
    cam = move((360, 990, 1.95), (380, 990, 1.75), C["neighbor"], C["ha"], t)
    return rooms(t, cam=cam, lamp=1.0, notes=1.0, shower=1.0,
                 people=[zoe(arms="ears", k=k, eyes_closed=0.85, smile=-0.6, glow=0.0, bounce=0.0,
                             tilt=6 * math.sin(t * 3))],
                 pops=[dict(who="zoe", txt="🎤😩", k=ramp(t, at("Badly.") - 0.2, at("Badly.") + 0.5), fade=False)])


def s_ha(u, t):
    txt = "Ha. Mine burns toast every morning 🍞🔥"
    tp = end("every morning.") - 0.05
    ts, tap = typing_state(txt, at("Ha.") + 0.05, tp - 0.1, t)
    sent = t >= tp
    ph = his_phone(t, since=at("Bad day.") - 0.31, kb=1.0 - ramp(t, tp + 0.2, tp + 0.5), **({} if sent else ts))
    cam = move((540, 1000, 1.12), (540, 1000, 1.2), C["ha"], C["photos"], t, par=0.3)
    return phone_shot(t, ph, cam=cam, who="leo", bg="his", tap=None if sent else tap, y=960, s=1.3)


def s_rule(u, t):
    cam = move((540, 995, 1.6), (540, 995, 1.9), C["photos"], C["then"], t)
    return rooms(t, cam=cam, people=[zoe(smile=0.4), leo(smile=0.4)],
                 pops=[dict(who="zoe", txt="📷❌", k=ramp(t, at("photos.") - 0.2, at("We never called.")), fade=False),
                       dict(who="leo", txt="📞❌", k=ramp(t, at("called.") - 0.2, at("That was")), fade=False)])


def s_then(u, t):
    cam = move((400, 1000, 2.6), (400, 995, 3.0), C["then"], C["falling"], t)
    bz = bump(t, at("wrote...") - 0.1, at("wrote...") + 0.05, at("wrote...") + 0.35, at("wrote...") + 0.5)
    return rooms(t, cam=cam, people=[zoe(buzz=bz, smile=0.5, lookv=0.7)], fairy=1.0)


def s_falling(u, t):
    ph = her_phone(t, clock="2:11", since=at("Then one night,"))
    cam = move((540, 1250, 1.32), (540, 1330, 1.44), C["falling"], C["face2"], t, par=0.3)
    return phone_shot(t, ph, cam=cam, y=960, s=1.3, bloom=0.55)


def s_face2(u, t):
    k = ease_out(ramp(t, C["face2"], C["face2"] + 0.35))
    cam = move((400, 990, 2.8), (400, 985, 3.1), C["face2"], C["met"], t)
    return rooms(t, cam=cam, people=[zoe(arms="mouth", k=k, brow_up=0.7, smile=0.6, eyes_closed=0.0, lookv=0.2,
                                         blush=0.7 * k, glow=0.5)], fairy=1.0, lamp=1.0)


def s_met(u, t):
    ph = her_phone(t, clock="2:13", since=at("Then one night,"))
    cam = cam_path([(C["met"], (540, 1100, 1.15)), (at("Saturday.") + 0.4, (540, 1180, 1.25)),
                    (C["door"], (540, 1220, 1.3))], t, par=0.3)
    return phone_shot(t, ph, cam=cam, y=960, s=1.3)


# ================================================================= MEET
def _hall_people(t, zk, lk, zoe_kw=None, leo_kw=None):
    """zk / lk: how far each has stepped out (0 inside the door .. 1 out)"""
    ppl = []
    if zk is not None:
        z = dict(who="zoe", outfit="dress", x=WN.DOOR_B + 6, fy=WN.HALL_FLOOR + lerp(-4, 26, zk), s=lerp(0.4, 0.42, zk),
                 arms="side", smile=0.3, inside=zk < 0.5)
        z.update(zoe_kw or {})
        ppl.append(z)
    if lk is not None:
        lp = dict(who="leo", outfit="shirt", x=WN.DOOR_C - 6, fy=WN.HALL_FLOOR + lerp(-4, 26, lk),
                  s=lerp(0.4, 0.42, lk), arms="flower", k=1.0, smile=0.3, inside=lk < 0.5)
        lp.update(leo_kw or {})
        ppl.append(lp)
    return ppl


def s_door(u, t):
    ob = ease_io(ramp(t, at("opened my") - 0.1, at("door...") + 0.1))
    zk = ramp(t, at("door...") - 0.05, C["neigh2"] + 0.2)
    cam = move((390, 1150, 1.75), (430, 1150, 1.6), C["door"], C["neigh2"], t)
    return base(WN.render_hall, season="spring", dusk=True, cam=cam, open_b=ob, open_c=0.0,
                people=_hall_people(t, zk if ob > 0.3 else None, None,
                                    zoe_kw=dict(turn=0.15, look=0.3, lookv=0.3)))


def s_neigh2(u, t):
    oc = ease_io(ramp(t, at("opened his.") - 0.25, at("his.") + 0.15))
    lk = ramp(t, at("his.") - 0.05, C["nod"] + 0.1)
    cam = move((470, 1150, 1.55), (540, 1150, 1.4), C["neigh2"], C["nod"], t)
    zl = ease_io(ramp(t, at("opened his.") - 0.1, at("opened his.") + 0.3))
    return base(WN.render_hall, season="spring", cam=cam, open_b=1.0, open_c=oc,
                people=_hall_people(t, 1.0, lk if oc > 0.3 else None,
                                    zoe_kw=dict(turn=lerp(0.15, 0.4, zl), look=lerp(0.3, 0.9, zl), lookv=0.1),
                                    leo_kw=dict(turn=-0.3, look=-0.8)))


def s_nod(u, t):
    n = bump(t, at("nodded.") - 0.15, at("nodded.") + 0.05, at("nodded.") + 0.2, at("nodded.") + 0.45)
    cam = move((540, 1130, 1.45), (540, 1120, 1.55), C["nod"], C["lift"], t)
    return base(WN.render_hall, season="spring", cam=cam, open_b=1.0, open_c=1.0, lift_txt="4",
                people=_hall_people(t, 1.0, 1.0,
                                    zoe_kw=dict(turn=0.4, look=0.9, lookv=0.1 + 0.6 * n, smile=0.35, tilt=3 * n),
                                    leo_kw=dict(turn=-0.4, look=-0.9, lookv=0.1 + 0.6 * n, smile=0.35, tilt=-3 * n)))


def _lift(t, cam, zoe_kw=None, leo_kw=None, floor=None):
    z = dict(who="zoe", outfit="dress", x=380, fy=1780, s=0.95, arms="phone", phone_y=300, lookv=0.1, look=0.0,
             smile=0.0)
    z.update(zoe_kw or {})
    lp = dict(who="leo", outfit="shirt", x=720, fy=1780, s=0.95, arms="flower", k=1.0, lookv=0.0, look=0.0, smile=0.0)
    lp.update(leo_kw or {})
    fl = floor or str(4 - int(clamp((t - C["lift"]) / 1.6) * 2.99))
    return base(WN.render_lift, cam=cam, floor=fl, people=[z, lp])


def s_lift(u, t):
    g = bump(t, at("Not a word.") - 0.1, at("Not a word.") + 0.1, at("word.") + 0.05, at("word.") + 0.3)
    cam = move((540, 900, 1.05), (540, 880, 1.15), C["lift"], C["texted2"], t)
    return _lift(t, cam, zoe_kw=dict(look=0.8 * g, turn=0.15 * g),
                 leo_kw=dict(look=-0.6 * bump(t, C["lift"] + 0.3, C["lift"] + 0.5, C["lift"] + 0.9, C["lift"] + 1.1)))


def s_onmyway(u, t):
    txt = "On my way 😬"
    ts, tap = typing_state(txt, at("I texted, On") + 0.05, C["onmyway"] - 0.08, t)
    sent = t >= C["onmyway"]
    ph = her_phone(t, clock="6:58", since=at("I texted, On") - 0.11, kb=1.0, **({} if sent else ts))
    cam = move((540, 1000, 1.15), (540, 1010, 1.22), C["texted2"], C["buzz"], t, par=0.3)
    return phone_shot(t, ph, cam=cam, bg="lift", tap=None if sent else tap, y=960, s=1.3, outfit="dress")


def s_buzz(u, t):
    bz = 1.0 if t >= C["bzz"] else 0.0
    cam = move((620, 1000, 1.25), (660, 1060, 1.5), C["buzz"], C["buzz2"], t)
    cam = shake(cam, t, hit(t, C["bzz"], 6))
    return _lift(t, cam, floor="2", zoe_kw=dict(look=0.0, lookv=0.6, arms="phone"),
                 leo_kw=dict(arms="phone_low", phone_y=420, buzz=bz, lookv=0.6 * ramp(t, C["bzz"] + 0.1, C["bzz"] + 0.3),
                             look=0.0))


def s_buzz2(u, t):
    bk = ramp(t, C["buzz2"], C["buzz2"] + 0.35)
    ph = his_phone(t, since=at("So we finally"), clock="6:58", banner=("Pineapple 🍍", "On my way 😬", bk))
    cam = move((540, 700, 1.15), (540, 640, 1.3), C["buzz2"], C["pine"], t, par=0.3)
    return phone_shot(t, ph, cam=cam, who="leo", bg="lift", y=960, s=1.3, outfit="shirt",
                      buzz=bump(t, C["buzz2"], C["buzz2"] + 0.05, C["buzz2"] + 0.4, C["buzz2"] + 0.5))


def s_pine(u, t):
    say = bump(t, C["say"], C["say"] + 0.1, end("Pineapple?", 1) - 0.1, end("Pineapple?", 1))
    lk = ease_out(ramp(t, C["pine"], C["pine"] + 0.3))
    zk = ease_io(ramp(t, end("Pineapple?", 1) - 0.2, end("Pineapple?", 1) + 0.25))
    cam = cam_path([(C["pine"], (550, 820, 1.25)), (C["say"] + 0.05, (550, 800, 1.5)),
                    (C["five2"], (550, 790, 1.62))], t)
    cam = shake(cam, t, hit(t, end("Pineapple?", 1) - 0.05, 10))
    return _lift(t, cam, floor="1",
                 zoe_kw=dict(arms="phone", lookv=lerp(0.6, 0.0, zk), look=lerp(0.0, 0.9, zk), turn=0.35 * zk,
                             brow_up=0.95 * zk, mouth=0.5 * zk, smile=0.0),
                 leo_kw=dict(arms="phone_show", k=1.0, show_msg="On my way 😬", show_name="Pineapple 🍍",
                             turn=-0.35 * lk, look=-0.9 * lk, lookv=0.0, brow_up=0.6, mouth=0.15 + 0.45 * say,
                             smile=0.2))


# ================================================================= TWIST
def s_reveal(u, t):
    sil = 1 - ease_io(ramp(t, C["reveal"], C["reveal"] + 0.7))
    wall = ease_in(ramp(t, C["wall"] - 0.05, C["wall"] + 0.25))
    cam = cam_path([(C["five2"], (540, 990, 2.3)), (C["wall"] - 0.05, (540, 990, 2.0)),
                    (C["laughing"], (540, 1000, 1.35))], t)
    cam = shake(cam, t, hit(t, C["wall"] + 0.2, 14))
    return rooms(t, cam=cam, wall=wall, sil=sil, people=[zoe(smile=0.6), leo(smile=0.6)],
                 flash=flash(t, C["wall"] + 0.2, 0.15, 0.3), bloom=0.5)


def s_texts(u, t):
    cam = cam_path([(C["laughing"], (540, 1000, 1.35)), (C["laughing"] + 0.9, (620, 980, 0.36)),
                    (C["sides"], (620, 980, 0.34))], t)
    u1 = ramp(t, C["laughing"] + 0.5, C["sides"] - 0.15)
    return rooms(t, cam=cam, wall=1.0, sil=0.0, people=[zoe(**laughing(t)), leo(**laughing(t, 0.3))],
                 route=u1, route_txt="😂", tower_pulse=bump(t, C["laughing"] + 0.6, C["laughing"] + 0.9,
                                                           C["sides"] - 0.4, C["sides"]))


def s_sides(u, t):
    cam = cam_path([(C["sides"], (620, 980, 0.34)), (C["sides"] + 1.0, (540, 990, 1.45)),
                    (C["sing"], (540, 990, 1.6))], t)
    return rooms(t, cam=cam, wall=1.0, sil=0.0,
                 people=[zoe(arms="laugh", laugh_k=1.0, **laughing(t)), leo(arms="laugh", laugh_k=1.0, **laughing(t, 0.3))],
                 pops=[dict(who="zoe", txt="😂", k=ramp(t, C["sides"] + 0.8, C["sides"] + 1.6)),
                       dict(who="leo", txt="😂", k=ramp(t, C["sides"] + 1.2, C["sing"]))])


def s_sing(u, t):
    cam = move((935, 960, 0.76), (960, 960, 0.82), C["sing"], C["toast"], t)
    cam = shake(cam, t, hit(t, C["him"], 6))
    return rooms(t, cam=cam, sky="dawn", lights=1.0, wall=1.0, sil=0.0, fairy=0.3, shower=1.0, notes=1.0,
                 people=[zoe(arms="ears", k=1.0, eyes_closed=0.85, smile=-0.6, glow=0.0, tilt=5 * math.sin(t * 3))])


def s_toast(u, t):
    cam = move((260, 950, 0.7), (250, 950, 0.78), C["toast"], C["still"], t)
    cam = shake(cam, t, hit(t, C["me"], 6))
    return rooms(t, cam=cam, sky="dawn", lights=1.0, wall=1.0, sil=0.0, fairy=0.3, kitchen=1.0,
                 smoke=ramp(t, C["toast"], C["toast"] + 0.5), toast_up=ramp(t, C["toast"] + 0.1, C["toast"] + 0.3),
                 people=[dict(who="zoe", x=-170, y=FY_STAND, s=WN.BED_S, legs=True, arms="mouth", k=1.0,
                              turn=-0.45, look=-0.6, brow_up=0.7, smile=-0.2),
                         dict(who="leo", outfit="tee", towel=True, wet=0.6, x=760, y=FY_STAND, s=WN.BED_S, legs=True,
                              arms="wave", k=1.0, turn=-0.3, look=-0.6, eyes_closed=0.7, smile=-0.3)])


def s_still(u, t):
    msgs = [dict(sep="Today 2:04 AM"),
            dict(txt="pizza tonight? 🍕"),
            dict(txt="only if pineapple 🍍", me=True),
            dict(txt="knock knock 😏", k=ramp(t, C["still"] + 0.15, C["still"] + 0.5)),
            dict(txt="door's open 🍕🍍", me=True, k=ramp(t, at("in my phone.") - 0.1, at("in my phone.") + 0.25),
                 receipt="Read", rk=ramp(t, at("my phone.") + 0.3, at("my phone.") + 0.5))]
    msgs = [m for m in msgs if m.get("k", 1.0) > 0]
    ph = dict(theme="light", name="Wrong Number 📱❤️", avatar_img=WN.selfie_avatar, clock="2:04", msgs=msgs)
    cam = cam_path([(C["still"], (540, 420, 1.5)), (C["still"] + 0.8, (540, 440, 1.45)),
                    (at("in my phone."), (540, 1180, 1.25)), (C["best2"], (540, 1200, 1.3))], t, par=0.3)
    return phone_shot(t, ph, cam=cam, y=960, s=1.3, bloom=0.5)


def s_best(u, t):
    cam = move((460, 990, 2.0), (470, 1000, 1.6), C["best2"], C["endcard"], t)
    hk = ease_out(ramp(t, C["heart"], C["heart"] + 0.6))
    return rooms(t, cam=cam, wall=1.0, sil=0.0, lamp=0.7, heart=hk,
                 people=[dict(who="zoe", x=360, y=FY_BED, s=WN.BED_S, arms="laugh", laugh_hand="down", phone_y=250,
                              glow=0.6, turn=0.3, look=0.6, **laughing(t)),
                         dict(who="leo", x=468, y=FY_BED - 6, s=WN.BED_S, arms="side", turn=-0.3, look=-0.6,
                              bed=(250.0, 516.0), duvet="hers", **laughing(t, 0.3))],
                 pizza=(410, 1186, 0.55, 3), bloom=0.55)


def s_end(u, t):
    cam = move((470, 1000, 1.6), (560, 1300, 0.42), C["endcard"], DURATION - 0.3, t)
    return rooms(t, cam=cam, wall=1.0, sil=0.0, lamp=0.7, heart=1.0,
                 people=[dict(who="zoe", x=360, y=FY_BED, s=WN.BED_S, arms="laugh", laugh_hand="down", phone_y=250,
                              glow=0.6, turn=0.3, look=0.6, smile=1.0),
                         dict(who="leo", x=468, y=FY_BED - 6, s=WN.BED_S, arms="side", turn=-0.3, look=-0.6, smile=1.0,
                              bed=(250.0, 516.0), duvet="hers")],
                 pizza=(410, 1186, 0.55, 3),
                 exposure=lerp(1.0, 0.6, ease_io(ramp(t, C["endcard"] + 0.4, C["endcard"] + 1.2))), bloom=0.5)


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
        S_(0.0, c["split"], h_phone, "hook: a thread racing by, Wrong Number"),
        S_(c["split"], c["best"], h_split, "hook: the split screen, laughing"),
        S_(c["best"], c["two"], s_list, "the new number, the old one"),
        S_(c["two"], c["pizza"], s_two, "2 a.m., her room, the pizza box"),
        S_(c["pizza"], c["reply1"], s_type1, "I just ate a whole pizza"),
        S_(c["reply1"], c["face1"], s_reply1, "not judging"),
        S_(c["face1"], c["sorry"], s_face1, "oh no: her face"),
        S_(c["sorry"], c["worries"], s_sorry, "sorry! wrong number"),
        S_(c["worries"], c["laugh"], s_valid, "pineapple is valid"),
        S_(c["laugh"], c["next"], s_laugh, "she laughs; so does he"),
        S_(c["next"], c["back"], s_next, "renamed: Wrong Number; on purpose"),
        S_(c["back"], c["every"], s_back, "Hey, Pineapple"),
        S_(c["every"], c["m2"], s_m1, "montage: night"),
        S_(c["m2"], c["m3"], s_m2, "montage: the hallway, autumn"),
        S_(c["m3"], c["m4"], s_m3, "montage: night"),
        S_(c["m4"], c["bad"], s_m4, "montage: the hallway, winter -> spring"),
        S_(c["bad"], c["neighbor"], s_bad, "bad day / tell me everything"),
        S_(c["neighbor"], c["ha"], s_ears, "my neighbor sings"),
        S_(c["ha"], c["photos"], s_ha, "his phone: mine burns toast"),
        S_(c["photos"], c["then"], s_rule, "the rule"),
        S_(c["then"], c["falling"], s_then, "then one night"),
        S_(c["falling"], c["face2"], s_falling, "falling for a wrong number"),
        S_(c["face2"], c["met"], s_face2, "her face"),
        S_(c["met"], c["door"], s_met, "saturday, 7, the café"),
        S_(c["door"], c["neigh2"], s_door, "she opens her door"),
        S_(c["neigh2"], c["nod"], s_neigh2, "he opens his"),
        S_(c["nod"], c["lift"], s_nod, "they nod"),
        S_(c["lift"], c["texted2"], s_lift, "the lift: not a word"),
        S_(c["texted2"], c["buzz"], s_onmyway, "on my way"),
        S_(c["buzz"], c["buzz2"], s_buzz, "his phone buzzes"),
        S_(c["buzz2"], c["pine"], s_buzz2, "his phone: Pineapple, on my way"),
        S_(c["pine"], c["five2"], s_pine, "Pineapple?"),
        S_(c["five2"], c["laughing"], s_reveal, "five months, one wall"),
        S_(c["laughing"], c["sides"], s_texts, "the long way round: the mast"),
        S_(c["sides"], c["sing"], s_sides, "opposite sides of the same wall"),
        S_(c["sing"], c["toast"], s_sing, "the bad singing: him"),
        S_(c["toast"], c["still"], s_toast, "the burnt toast: me"),
        S_(c["still"], c["best2"], s_still, "still Wrong Number in my phone"),
        S_(c["best2"], c["endcard"], s_best, "best mistake"),
        S_(c["endcard"], DURATION, s_end, "end card"),
    ]
    hook = dict(t1=c["best"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=66, spans=[("I texted the", WHITE)], cx=W2, cy=200, stroke=8)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=104, spans=[("WRONG NUMBER", YELLOW)], cx=W2, cy=310, stroke=10,
                               emoji=("📱", 90))),
        dict(t=at("and it changed") - 0.08, item=dict(font=E.F_XBOLD, size=70, spans=[("...and it changed", WHITE)],
                                                      cx=W2, cy=1560, stroke=8)),
        dict(t=at("life.") - 0.08, item=dict(font=E.F_XBOLD, size=104, spans=[("MY LIFE", YELLOW)], cx=W2, cy=1670,
                                             stroke=10, emoji=("💬", 88))),
    ])
    overlays = [
        dict(t0=0.0, t1=c["best"], anim="fade", item=dict(font=E.F_SEMI, size=36, text="THE WRONG NUMBER",
                                                         cx=W2, cy=100, stroke=4, fill=WHITE)),
        stamp(c["m4"] + 0.08, c["bad"], "5 MONTHS", col=YELLOW, cy=420, size=130),
        stamp(at("photos.") - 0.15, at("We never called.") - 0.02, "NO PHOTOS", col=WHITE, cy=360, size=104,
              emoji=("📵", 86)),
        stamp(at("called.") - 0.15, at("That was") - 0.02, "NO CALLS", col=WHITE, cy=360, size=104, emoji=("📵", 86)),
        stamp(at("the rule.") - 0.05, c["then"], "THE RULE", col=YELLOW, cy=360, size=120),
        stamp(c["bzz"] + 0.02, c["buzz2"], "BZZZ", col=WHITE, cy=420, size=120),
        stamp(c["say"] + 0.05, c["five2"], "PINEAPPLE?!", col=YELLOW, cy=360, size=108, emoji=("🍍", 92)),
        stamp(c["reveal"] + 0.05, c["wall"] - 0.05, "5 MONTHS...", col=WHITE, cy=360, size=110, anim="fade"),
        stamp(c["wall"] + 0.15, c["laughing"], "ONE WALL", col=YELLOW, cy=360, size=140),
        stamp(c["him"], c["toast"], "HIM", col=YELLOW, cy=330, size=130, emoji=("🎤", 100)),
        stamp(c["me"], c["still"], "ME", col=YELLOW, cy=330, size=130, emoji=("🍞", 100)),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=104, text="The Wrong", cx=W2, cy=380, stroke=8, fill=YELLOW)),
        dict(t=t0 + 0.45, item=dict(font=E.F_XBOLD, size=104, text="Number", cx=W2, cy=500, stroke=8,
                                    fill=YELLOW, emoji=("📱", 88))),
        dict(t=t0 + 1.4, item=dict(font=E.F_XBOLD, size=58, text="Tag someone you'd", cx=W2, cy=1540, stroke=5,
                                   fill=WHITE)),
        dict(t=t0 + 1.6, item=dict(font=E.F_XBOLD, size=58, text="text at 2 a.m.", cx=W2, cy=1620, stroke=5,
                                   fill=WHITE, emoji=("💬", 56))),
    ])
    mute = [(0.0, c["best"]),
            (c["pizza"], c["face1"]),
            (c["sorry"], c["laugh"]),
            (c["next"], c["every"]),
            (c["bad"], c["neighbor"]),
            (c["ha"], c["photos"]),
            (c["falling"], c["face2"]),
            (c["met"], c["door"]),
            (c["texted2"], c["buzz"]),
            (c["buzz2"], c["laughing"]),
            (c["still"], c["best2"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=CAP_WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1440, overlays=overlays, caption_mute=mute)


EDIT = build()
