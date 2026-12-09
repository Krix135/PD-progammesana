"""The Snow Heart: a one-off 2D animated short in the style of The Umbrella
Girl, The Paper Planes, The First Date and The Lost Ring.

Every frame is drawn in code (tools/toon_snow.py, on top of the Umbrella Girl
renderer and the people from the earlier films): no photos, no AI images.
Every cut is cued by a word of the voiceover (`at("some phrase")`, looked up
in audio/voiceover_words.json), so a new recording re-times the whole film.

Story (told by Ruth, 58)
  HOOK      from inside her car, through the frosted driver's window: a
            finger draws a heart; a dark shape behind the frost.  Three
            mornings, three hearts.  The HEART counter flies to #2,714.
            "Someone draws a heart on my car... every winter morning.  For
            thirty years.  And I've never caught them."
  THE HUNT  always on the driver's window, always before she wakes.  She
            tried everything: binoculars; the alarm at six (already there);
            at half past five (already there); a night up by the window
            (she falls asleep at four... and there it was).
  TOM       she never suspected her husband.  Tom is... practical: labelled
            jars, a toaster manual read for fun, an ice scraper for their
            anniversary ("It's a good scraper.").  Every morning he's up
            before her, coffee made, cheeks all red.  "Roads are icy.  Drive
            safe."
  THE CAMERA their son puts a camera on the porch.  05:00:00: someone in a
            dressing gown walks out to her car and draws a heart with one
            finger.  He turns.  The digital zoom.  It was Tom.
  KITCHEN   boring, practical Tom, behind his newspaper.  "Tom... thirty
            years?"  "You always smile when you see it.  Best part of my day."
  30 WINTERS through the frost: Tom at 32 (1996), 42 (2006), 52 (2016), and
            this morning at the kitchen table at ten past five, his gloves
            drying on the radiator.  "And he never said a word."
  PAYOFF    her alarm at 4:30.  She draws a heart on HIS car.  At five he
            finds it, looks up: she waves from the bedroom window.

Hidden clues, for rewatchers
  * the path from the porch to her driver's door is always freshly shovelled:
    no footprints, ever (Tom shovels it, every morning)
  * someone put a tartan blanket over her the night she fell asleep at four
  * his gloves drying on the radiator, his coat and scarf in the hall before
    dawn; his cheeks red, his glasses steamed up
  * the newspaper's headline: ICY ROADS AHEAD (he really does read it)
"""
import json
import math
import os
import re

import engine as E
import toon as T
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
    every=at("every winter") - CUT,
    thirty=at("For thirty") - CUT,
    caught=at("And I've") - CUT,
    always=at("Always on") - CUT,
    wake=at("Always before") - CUT,
    tried=at("I tried") - CUT,
    six=at("Alarm at") - CUT,
    there1=at("Already there") - CUT,
    fivethirty=at("Five thirty") - CUT,
    there2=at("Already there", 1) - CUT,
    waited=at("One night") - CUT,
    asleep=at("I fell") - CUT,
    wasit=at("and there it was") - CUT,
    husband=at("I never suspected") - CUT,
    practical=at("Tom is") - CUT,
    manuals=at("He reads") - CUT,
    fun=at("For fun") - CUT,
    anniv=at("For our") - CUT,
    good=at("It's a good") - CUT,
    upbefore=at("Every morning he's") - CUT,
    coffee=at("Coffee made") - CUT,
    cheeks=at("Cheeks") - CUT,
    roads=at("Roads are") - CUT,
    son=at("Then this winter") - CUT,
    porch=at("camera on the porch") - 0.15,
    five=at("Five in the") - CUT,
    robe=at("Someone in a") - CUT,
    drew=at("and drew") - CUT,
    finger=at("With one") - CUT,
    wastom=at("It was Tom") - CUT,
    boring=at("Boring") - CUT,
    thirtyq=at("Tom thirty") - CUT,
    smile=at("You always") - CUT,
    best=at("Best part") - CUT,
    react=end("my day") - 0.05,
    winters=at("Thirty winters") - CUT,
    five2=at("Five in the", 1) - CUT,
    y2016=at("Five in the", 1) + 0.62,
    word=at("And he never") - CUT,
    alarm=at("The next morning") - CUT,
    sneak=at("my alarm") - 0.05,
    first=at("And for the first") - CUT,
    hisheart=at("there was a heart") - CUT,
)
C["last"] = end("his car") + 0.2
C["wave"] = C["last"] + 0.2
C["endcard"] = C["last"] + 0.7
DURATION = round(C["endcard"] + 4.4, 2)
C["duration"] = DURATION
CUES = C                                     # the name the music and mix scripts look for
C["reveal"] = WORDS[_find("It was Tom")[0] + 2][1]   # "It was Tom.": the zoom lands
C["hit"] = C["reveal"]


# ================================================================= helpers
def base(render, **kw):
    st = dict(set="custom", render=render, grade="none", bloom=0.35)
    st.update(kw)
    return st


def yard(**kw):
    return base(S.render_yard, **kw)


def glass(**kw):
    return base(S.render_glass, **kw)


def frost(**kw):
    return base(S.render_frost, **kw)


def kitchen(**kw):
    return base(S.render_kitchen, **kw)


def lounge(**kw):
    return base(S.render_lounge, **kw)


def house(**kw):
    return base(S.render_house, **kw)


def closeup(**kw):
    return base(S.render_closeup, **kw)


def camf(**kw):
    return base(S.render_cam, **kw)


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


def focus(depth, x, y, zoom):
    """a camera that puts world point (x, y) of a layer at `depth` in the
    middle of the frame, that layer magnified `zoom` times"""
    return WD.Camera(W2 + (x - W2) / depth, 960 + (y - 960) / depth, zoom ** (1 / depth))


WIN = (361, 1215)            # her driver's window in the yard (depth S.D_CAR)


def tom(**kw):
    d = dict(who="tom", outfit="cardigan", x=540, y=820, s=1.0)
    d.update(kw)
    return d


def ruth(**kw):
    d = dict(who="ruth", outfit="cardigan", x=540, y=820, s=1.0)
    d.update(kw)
    return d


def drawer(**kw):
    """someone outside the car drawing on the glass (render_glass)"""
    d = dict(who="tom", outfit="robe", arms="draw", x=530, y=760, s=2.3, hand_s=1.25, lookv=0.25, look=0.05)
    d.update(kw)
    return d


# ================================================================= HOOK
def h_draw(u, t):
    k = u / C["every"]
    return glass(tod="night", heart=lerp(0.18, 0.92, ease_io(k)), snowfall=0.5, zoom=1.0,
                 who=drawer(sil=0.93, x=lerp(700, 712, k), y=700, s=2.05), frost=1.0, wob=2.5, inner_light=0.12,
                 backlight=BACK_HOOK, bokeh=xmas_bokeh(t))


BACK = [(600, 560, 300, "#ffc478", 0.85)]
BACK_HOOK = [(720, 520, 190, "#ffc478", 0.8)]      # the porch light right behind their head


def xmas_bokeh(t):
    """the neighbours' Christmas lights and the street lamp beyond the glass:
    soft blobs through the frost, sharp little lights through the heart"""
    cols = ["#ff5a4a", "#ffd24a", "#5ac8ff", "#6aff7a", "#ff8a2a"]
    out = [(900, 400, 140, "#ffd9a0", 0.6)]
    for strand, (y0, sag, x0, x1, n) in enumerate([(560, 70, 40, 1040, 18), (820, 60, 60, 1000, 16),
                                                  (1100, 50, 90, 990, 14)]):
        for i in range(n):
            u = i / (n - 1)
            tw = 0.7 + 0.3 * math.sin(t * 2.6 + i * 1.7 + strand)
            out.append((lerp(x0, x1, u), y0 + sag * 4 * u * (1 - u), 21, cols[(i + strand * 2) % 5], 0.95 * tw))
    out += [(230, 860, 60, "#ffcf7a", 0.35), (900, 900, 70, "#ffcf7a", 0.3)]
    return out


def h_morning(i):
    tods = ["snowy", "dawn", "morning"]

    def fn(u, t):
        k = u / (dur("every", "thirty") / 3)
        a = [(430, 1180, 1.25), (330, 1240, 1.6), (360, 1220, 2.0)][i]
        b = [(440, 1190, 1.35), (345, 1235, 1.75), (362, 1218, 2.3)][i]
        return yard(tod=tods[i], heart=1.0, snowfall=0.8 if i == 0 else 0.0, sun=(880, 260, 40) if i == 2 else None,
                    cam=focus(S.D_CAR, *cam_xy(a, b, k), lerp(a[2], b[2], k)), porch=0.0, lamp=0.0)
    return fn


def cam_xy(a, b, k):
    return lerp(a[0], b[0], k), lerp(a[1], b[1], k)


def h_thirty(u, t):
    k = u / dur("thirty", "caught")
    return frost(tod="morning", heart=1.0, cam=cam_lerp((540, 900, 1.0), (540, 880, 1.16), ease_out(k)),
                 sparkle=1.0)


def s_caught(u, t):
    k = u / dur("caught", "always")
    look = math.sin(u * 2.6) * 0.8
    return house(tod="blue", porch=1.0, lights=1.0, bed=0.0, snowfall=0.3,
                 cam=focus(0.6, 518, 1222, lerp(5.2, 5.6, k)),
                 porch_people=[ruth(outfit="robe", x=516, y=1206, s=0.2, arms="mug", mug_col="#c94c4c",
                                    turn=look * 0.6, look=look, lookv=0.1, brow=0.4, smile=0.0)])


# ================================================================= THE HUNT
def s_always(u, t):
    k = u / dur("always", "wake")
    return yard(tod="morning", heart=1.0, sun=(880, 260, 40), porch=0.0, lamp=0.0,
                cam=focus(S.D_CAR, lerp(520, 380, ease_io(k)), lerp(1080, 1215, ease_io(k)),
                          lerp(1.05, 2.6, ease_io(k))))


def s_wake(u, t):
    k = u / dur("wake", "tried")
    return closeup(items=[S.alarm_item("7:00", ring=1.0 - ramp(u, 1.0, 1.1), hand_k=ramp(u, 0.6, 1.05))],
                   bg=("#3a4a6a", "#141a28"), cam=WD.Camera(540, 1000, lerp(1.0, 1.08, k)),
                   amb=(0.85, 0.85, 0.95), key_k=0.2)


def s_tried(u, t):
    k = u / dur("tried", "six")
    return lounge(tod="night", clock=(1, 10), lamp=0.6,
                  ruth=ruth(outfit="robe", x=330, y=1050, s=0.85, bot=520, arms="binoculars",
                            k=ease_out(ramp(u, 0.1, 0.5)), turn=0.45, look=0.5, brow=0.3),
                  cam=cam_lerp((520, 1060, 1.35), (480, 1080, 1.6), ease_io(k)))


def alarm_shot(text, hand=True):
    def fn(u, t):
        return closeup(items=[S.alarm_item(text, ring=1.0 if u < 0.75 else 0.0, hand_k=ramp(u, 0.45, 0.8) if hand else 0)],
                       bg=("#1a2440", "#07090f"), cam=WD.Camera(540, 1080, lerp(1.25, 1.4, u)),
                       amb=(0.8, 0.8, 0.95), key_k=0.15)
    return fn


def there_shot(tod, snow):
    def fn(u, t):
        k = clamp(u / 1.0)
        z = lerp(1.0, 2.7, ease_out(ramp(u, 0.12, 0.42)))
        cam = focus(S.D_CAR, lerp(520, WIN[0], ease_out(ramp(u, 0.12, 0.42))),
                    lerp(1060, WIN[1], ease_out(ramp(u, 0.12, 0.42))), z)
        return yard(tod=tod, heart=1.0, snowfall=snow, porch=1.0, cam=shake(cam, t, 4 * bump(u, 0.12, 0.2, 0.3, 0.5)))
    return fn


def s_waited(u, t):
    k = u / dur("waited", "asleep")
    # the clock runs from eleven to half past three
    mins = lerp(23 * 60, 27 * 60 + 30, ease_in(k))
    return lounge(tod="night", clock=(int(mins // 60) % 12, mins % 60), lamp=1.0, snowfall=0.4,
                  ruth=ruth(outfit="robe", x=330, y=1050, s=0.85, bot=520, arms="mug", mug_col="#4a7ab0", mug_y=280,
                            turn=0.45, look=0.55, lookv=-0.05, eyes_closed=0.25 * k),
                  cam=cam_lerp((540, 980, 1.1), (520, 1000, 1.25), k))


def s_asleep(u, t):
    k = u / dur("asleep", "wasit")
    z = ease_io(ramp(u, 0.6, 1.5))
    return lounge(tod="night", clock=(4, 0), lamp=0.8, snowfall=0.4,
                  ruth=ruth(outfit="robe", x=330, y=1050 + 10 * z, s=0.85, bot=520, arms="rest",
                            turn=lerp(0.45, 0.1, z), look=lerp(0.5, 0.0, z), eyes_closed=lerp(0.4, 1.0, ramp(u, 0.2, 0.9)),
                            tilt=lerp(0, 14, z)),
                  cam=cam_lerp((420, 1080, 1.7), (380, 1090, 1.9), k))


def s_wasit(u, t):
    k = u / dur("wasit", "husband")
    wake = ramp(u, 0.25, 0.55)
    return lounge(tod="morning", clock=(7, 5), lamp=0.0, heart=1.0, blanket=1.0,
                  ruth=ruth(outfit="robe", x=330, y=1050 + 10 * (1 - wake), s=0.85, bot=520, arms="rest",
                            eyes_closed=1.0 - wake, tilt=lerp(14, 0, wake), turn=lerp(0.1, 0.6, wake),
                            look=lerp(0, 0.8, wake), brow_up=0.7 * wake, mouth=0.35 * wake),
                  cam=cam_lerp((520, 1040, 1.3), (560, 980, 1.4), ease_io(k)))


# ================================================================= TOM
def s_husband(u, t):
    k = u / dur("husband", "practical")
    return kitchen(view="counter", tod="blue", coffee=0.8,
                   people=[tom(arms="mug", mug_col="#3f6fa8", x=520, y=780, s=0.92, look=0.0, lookv=0.1,
                               smile=0.1, steam=1.0)],
                   table=1150, cam=cam_lerp((540, 900, 1.3), (530, 860, 1.45), ease_io(k)), bg_blur=4.0)


def s_practical(u, t):
    k = u / dur("practical", "manuals")
    return kitchen(view="window", tod="morning", clock=(8, 10),
                   people=[tom(arms="paper", k=0.5, x=700, y=840, s=0.95, look=-0.1, lookv=0.4)],
                   table=1260, cam=cam_lerp((1050, 700, 1.9), (700, 880, 1.25), ease_io(ramp(k, 0.1, 0.8))),
                   bg_blur=3.0)


def s_manuals(u, t):
    k = u / dur("manuals", "fun")
    return lounge(tod="morning", clock=(10, 20), lamp=0.0,
                  ruth=tom(outfit="cardigan", arms="manual", x=330, y=1050, s=0.85, bot=520, lookv=0.55, look=0.05,
                           smile=0.35 + 0.15 * math.sin(t * 3), book_y=300),
                  cam=cam_lerp((360, 1200, 1.75), (350, 1180, 2.0), k))


def s_fun(u, t):
    k = u / dur("fun", "anniv")
    return closeup(items=[lambda cv, tt: S.manual_cover(cv, 540, 980, 2.2, rot=-4)],
                   bg=("#b8c4cc", "#8a9aa6"), cam=WD.Camera(540, 960, lerp(1.0, 1.1, k)), key_k=0.3)


def s_anniv(u, t):
    k = u / dur("anniv", "good")
    lid = ease_io(ramp(t, at("anniversary") + 0.3, at("ice") + 0.05))
    return closeup(items=[S.gift_item(lid=lid)], cam=cam_lerp((540, 900, 1.05), (520, 1000, 1.2), ease_io(k)),
                   key_k=0.3, key_at=(300, 200))


def s_good(u, t):
    k = u / dur("good", "upbefore")
    return kitchen(view="window", tod="morning", clock=(8, 10),
                   people=[tom(arms="scraper", k=ease_out(ramp(u, 0.0, 0.5)), x=600, y=820, s=0.95, smile=0.55,
                               mouth=talk(t, 0.35), lookv=0.0, look=0.0, brow_up=0.3 * math.sin(t * 3) ** 2)],
                   table=1240, cam=cam_lerp((600, 900, 1.35), (600, 880, 1.45), k), bg_blur=4.0)


def s_upbefore(u, t):
    k = u / dur("upbefore", "coffee")
    return kitchen(view="counter", tod="night", coffee=1.0, wet=1.0, lamp=0.6,
                   people=[tom(arms="mug", mug_col="#3f6fa8", x=430, y=800, s=0.85, cold=1.0, fog=0.4,
                               turn=0.2, look=0.4, lookv=0.1, smile=0.2)],
                   table=1130, cam=cam_lerp((640, 900, 1.2), (600, 900, 1.3), k), bg_blur=2.0)


def s_coffee(u, t):
    k = u / dur("coffee", "cheeks")
    return kitchen(view="counter", tod="night", coffee=1.0, lamp=0.6, steam=1.0,
                   cam=focus(0.85, 560, 800, lerp(2.3, 2.5, k)), bg_blur=0.5)


def s_cheeks(u, t):
    k = u / dur("cheeks", "roads")
    return kitchen(view="counter", tod="night", coffee=1.0, wet=1.0, lamp=0.6,
                   people=[tom(arms="rest", x=540, y=800, s=0.95, cold=1.3, fog=lerp(0.9, 0.1, ease_io(ramp(u, 0.2, 1.2))),
                               smile=0.3, look=0.0, lookv=0.05, blush=0.6)],
                   table=1240, cam=cam_lerp((540, 830, 2.2), (540, 820, 2.5), k), bg_blur=5.0)


def s_roads(u, t):
    k = u / dur("roads", "son")
    return kitchen(view="counter", tod="night", coffee=0.6, wet=1.0, lamp=0.6,
                   people=[tom(arms="offer", k=ease_io(ramp(u, 0.1, 0.8)), mug_col="#3f6fa8", x=520, y=800, s=0.95,
                               cold=0.8, smile=0.25, mouth=talk(t, 0.3), lookv=0.05)],
                   table=1240, cam=cam_lerp((540, 880, 1.45), (540, 860, 1.6), k), bg_blur=4.0)


# ================================================================= THE CAMERA
def s_son(u, t):
    k = u / dur("son", "porch")
    return house(tod="snowy", porch=0.0, lights=0.3, snowfall=0.6, cars=True,
                 cam=cam_lerp((540, 1000, 1.0), (600, 1150, 1.6), ease_io(k)))


def s_porch(u, t):
    k = u / dur("porch", "five")
    return closeup(items=[S.porchcam_item(on=ramp(u, 0.45, 0.55), hand_k=1 - ramp(u, 0.6, 1.2))],
                   cam=WD.Camera(560, 940, lerp(1.0, 1.1, k)), amb=(0.95, 0.96, 1.0), key_k=0.2, snowfall=0.4)


FOOT_CAM = WD.Camera(540, 1150, 0.85)
TOM_AT = 395     # where he stands at her driver's door (clear of his own car's tyre)


def foot_state(**kw):
    d = dict(tod="night", snowfall=0.45, porch=1.0, cam=FOOT_CAM, path=True)
    d.update(kw)
    return d


def tom_walk_out(u0, total):
    """the dressing gown, from the porch (bottom of frame) to her driver's door"""
    k = clamp(u0 / total)
    d = lerp(1 / 0.72, 1 / 0.34, k)          # distance from the camera
    sc = 1 / d
    w = (d - 1 / 0.72) / (1 / 0.34 - 1 / 0.72)
    x = lerp(560, TOM_AT, w)
    feet = lerp(2450, 1495, (sc - 0.72) / (0.34 - 0.72))
    return dict(xy=(x, feet - 1030 * sc), s=sc, view="back", pose="walk", phase=u0 * 1.7)


def s_five(u, t):
    return camf(yard=foot_state(heart=0.0), clock=(4, 59, 59), t0=C["five"] - 0.3)


def s_robe(u, t):
    tm = tom_walk_out(u, dur("robe", "drew"))
    return camf(yard=foot_state(heart=0.0, tom=tm), clock=(4, 59, 59), t0=C["five"] - 0.3)


def s_drew(u, t):
    k = u / dur("drew", "finger")
    tm = dict(xy=(TOM_AT, 1495 - 1030 * 0.34), s=0.34, view="back", arm="draw", k=clamp(k * 1.15))
    fx, fy = FOOT_CAM.to_screen(S.D_CAR, TOM_AT, 1495 - 1030 * 0.34)
    return camf(yard=foot_state(heart=0.0, tom=tm), clock=(4, 59, 59), t0=C["five"] - 0.3,
                zoom=(fx, fy + 60, lerp(2.4, 2.7, k)))


def s_finger(u, t):
    k = u / dur("finger", "wastom")
    return glass(tod="night", heart=lerp(0.55, 1.0, ease_io(ramp(k, 0.0, 0.85))), snowfall=0.4,
                 who=drawer(sil=0.85, x=700, y=700, s=2.05), frost=1.0, wob=2.5, inner_light=0.12, grade="none",
                 backlight=BACK_HOOK, bokeh=xmas_bokeh(t))


def s_wastom(u, t):
    k = u / dur("wastom", "boring")
    # he turns from the car and walks back towards the porch, looks up at the camera
    w = ease_io(ramp(u, 0.0, 0.9))
    sc = lerp(0.34, 0.5, w)
    feet = lerp(1495, 1830, w)
    x = lerp(TOM_AT, 470, w)
    tm = dict(xy=(x, feet - 1030 * sc), s=sc, view="front", pose="walk" if w < 1 else "stand", phase=u * 1.7,
              lookv=-0.55 * ramp(u, 0.6, 0.9), look=0.0, smile=0.15, cold=1.0)
    fx, fy = FOOT_CAM.to_screen(S.D_CAR, x, feet - 1030 * sc)
    z = lerp(1.0, 5.0, ease_io(ramp(t, C["reveal"] - 0.35, C["reveal"] + 0.15)))
    zoom = (fx, fy - 10, z) if z > 1.02 else None
    return camf(yard=foot_state(heart=1.0, tom=tm), clock=(4, 59, 59), t0=C["five"] - 0.3, zoom=zoom,
                pix=1.0 if z > 3 else 0.0)


# ================================================================= KITCHEN
def s_boring(u, t):
    k = u / dur("boring", "thirtyq")
    if u < 0.75:   # Ruth looks up from her phone
        return kitchen(view="counter", tod="morning", coffee=0.5, wet=1.0,
                       people=[ruth(outfit="cardigan", arms="phone", screen=S.phone_screen_feed(), x=540, y=820, s=1.0,
                                    lookv=lerp(0.7, -0.05, ease_io(ramp(u, 0.15, 0.55))), look=0.0, brow_up=0.5,
                                    mouth=0.25)],
                       table=1250, cam=WD.Camera(540, 860, 1.5), bg_blur=6.0)
    return kitchen(view="window", tod="morning", clock=(7, 15), wet=1.0,
                   people=[tom(arms="paper", k=0.5, x=600, y=840, s=0.95, cold=1.0, lookv=0.45, look=0.0)],
                   table=1260, cam=cam_lerp((600, 900, 1.3), (600, 880, 1.42), k), bg_blur=3.5)


def s_thirtyq(u, t):
    k = u / dur("thirtyq", "smile")
    return kitchen(view="counter", tod="morning", coffee=0.5,
                   people=[ruth(outfit="cardigan", arms="phone", screen=S.phone_screen_feed(), x=540, y=820, s=1.0,
                                lookv=-0.02, look=0.0, brow=0.6, tear=lerp(0.2, 0.75, k), mouth=talk(t, 0.25),
                                smile=0.1)],
                   table=1250, cam=cam_lerp((540, 840, 1.6), (540, 820, 1.85), k), bg_blur=6.0)


def s_smile(u, t):
    k = u / dur("smile", "best")
    lower = ease_io(ramp(u, 0.0, 0.9))
    shy = bump(u, 0.9, 1.2, 1.7, 2.1)
    return kitchen(view="window", tod="morning", clock=(7, 16), wet=1.0,
                   people=[tom(arms="paper", k=lerp(0.5, 1.0, lower), x=600, y=840, s=0.95, cold=1.0, blush=0.8,
                               lookv=lerp(0.4, 0.0, lower) + 0.4 * shy, look=-0.3 * shy, smile=0.35 + 0.2 * shy,
                               mouth=talk(t, 0.28), brow=0.3)],
                   table=1260, cam=cam_lerp((600, 900, 1.45), (600, 860, 1.75), ease_io(k)), bg_blur=4.0)


def s_best(u, t):
    k = u / dur("best", "react")
    return kitchen(view="window", tod="morning", clock=(7, 16), wet=1.0,
                   people=[tom(arms="paper", k=1.0, x=600, y=840, s=0.95, cold=1.0, blush=0.7, lookv=0.0,
                               smile=0.65, mouth=talk(t, 0.25), brow=0.25)],
                   table=1260, cam=cam_lerp((600, 840, 2.0), (600, 830, 2.25), k), bg_blur=5.0)


def s_react(u, t):
    k = u / dur("react", "winters")
    return kitchen(view="counter", tod="morning", coffee=0.5,
                   people=[ruth(outfit="cardigan", arms="heart", x=540, y=820, s=1.0, lookv=0.0, brow=0.6,
                                tear=1.0, drop=ramp(u, 0.2, 1.1), smile=0.55)],
                   table=1250, cam=cam_lerp((540, 840, 1.7), (540, 830, 1.85), k), bg_blur=6.0)


# ================================================================= THIRTY WINTERS
def winter(age, door, hseed):
    def fn(u, t):
        L = {32: dur("winters", "five2"), 42: C["y2016"] - C["five2"], 52: C["word"] - C["y2016"]}[age]
        k = u / L
        return glass(tod="night", grade="past", heart=lerp(0.3, 1.0, ease_io(k)), snowfall=0.5, door=door,
                     who=drawer(age=age, outfit="coat", sil=0.0, smile=0.55, lookv=0.3, x=530, y=780, s=2.25),
                     who_key_at=(360, 380), who_key_k=0.9, frost=0.42, wob=3.0, hseed=hseed, inner_light=0.2)
    return fn


def s_word(u, t):
    k = u / dur("word", "alarm")
    return kitchen(view="window", tod="night", clock=(5, 10), wet=1.0, lamp=0.15,
                   inside=(0.45, 0.5, 0.68),
                   people=[tom(outfit="robe", arms="mug", mug_col="#3f6fa8", x=600, y=840, s=0.95, cold=1.3,
                               smile=0.45, lookv=0.45, look=-0.1, steam=1.0)],
                   table=1260, cam=cam_lerp((560, 900, 1.45), (590, 870, 1.7), ease_io(k)), bg_blur=3.0)


# ================================================================= PAYOFF
def s_alarm(u, t):
    k = u / (C["sneak"] - C["alarm"])
    return closeup(items=[S.alarm_item("4:30", ring=0.0, hand_k=ramp(u, 0.75, 1.15), glasses=True)],
                   bg=("#141c34", "#05070c"), cam=WD.Camera(540, 1060, lerp(1.1, 1.3, k)),
                   amb=(0.7, 0.72, 0.9), key_k=0.1)


def s_sneak(u, t):
    k = u / (C["first"] - C["sneak"])
    return glass(tod="night", heart=lerp(0.05, 0.75, ease_io(k)), snowfall=0.45, door=S.CAR_HIS,
                 who=drawer(who="ruth", outfit="coat", hat=True, sil=0.0, smile=0.75, lookv=0.3, x=530, y=780, s=2.25,
                            glove="#c9566a"),
                 who_key="#ffd9a0", who_key_at=(260, 300), who_key_k=0.8, frost=0.45, wob=4.0, hseed=5,
                 inner="#1d2026", inner_light=0.2)


def s_first(u, t):
    k = u / dur("first", "hisheart")
    w = ease_io(ramp(u, 0.0, 1.9))
    sc = lerp(0.62, 0.42, w)
    feet = lerp(2400, 1250, w)
    x = lerp(760, 700, w)
    tm = dict(xy=(x, feet - 1030 * sc), s=sc, view="back", pose="walk" if w < 0.98 else "stand", phase=u * 1.7,
              tilt=-4 * ramp(u, 1.9, 2.2))
    return yard(tod="night", heart=0.0, his_heart=1.0, snowfall=0.4, porch=1.0, tom=tm,
                cam=cam_lerp((600, 1080, 1.05), (640, 1120, 1.3), ease_io(k)))


def s_hisheart(u, t):
    k = u / (C["wave"] - C["hisheart"])
    smile = ease_io(ramp(u, 0.5, 1.4))
    up = ease_io(ramp(u, 1.3, 1.9))
    return glass(tod="night", heart=1.0, snowfall=0.4, door=S.CAR_HIS, wob=4.0, hseed=5,
                 who=dict(who="tom", outfit="robe", arms="rest", x=540, y=880, s=2.35, cold=1.0,
                          brow_up=0.7 * (1 - smile) + 0.2, mouth=0.3 * (1 - smile), smile=0.95 * smile,
                          lookv=lerp(0.1, -0.7, up), look=lerp(0.0, -0.25, up), tear=0.6 * smile, blush=0.5 * smile),
                 who_key_at=(300, 300), who_key_k=0.8, frost=0.4, inner="#1d2026", inner_light=0.22,
                 zoom=lerp(1.0, 1.05, k))


def s_wave(u, t):
    k = u / (DURATION - C["wave"])
    st = house(tod="night", bed=1.0, porch=1.0, snowfall=0.55,
               ruth=ruth(outfit="coat", hat=True, x=330, y=1000, s=0.45, arms="wave", smile=0.85),
               tom=dict(xy=(560, 1200), s=0.3, view="back", arm="heart" if u < 1.2 else "wave", tilt=-3),
               cam=cam_lerp((480, 1080, 1.45), (540, 960, 1.0), ease_io(clamp(k * 1.3))))
    if t > C["endcard"]:
        st["darken"] = lerp(1.0, 0.55, ease_io(clamp((t - C["endcard"]) / 0.8)))
    return st


# =================================================================== overlays
WHITE, YELLOW, RED, PINK = (255, 255, 255), (255, 214, 77), (255, 92, 80), (255, 120, 150)


def stamp(t0, t1, text, col=YELLOW, cy=300, size=96, anim="stamp"):
    return dict(t0=t0, t1=t1, anim=anim, out=0.2,
                item=dict(font=E.F_XBOLD, size=size, text=text, cx=W2, cy=cy, stroke=7, fill=col))


def heart_roll(t0, t1, n0, n1, ease=smooth, cy=1430, size=88, col=YELLOW):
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
                        item=dict(font=E.F_XBOLD, size=size, text=f"HEART #{n:,}", cx=W2, cy=cy, stroke=7, fill=col)))
        last = n
    return out


def build():
    S_ = T.ToonShot
    c = C
    third = dur("every", "thirty") / 3
    shots = [
        S_(0.0, c["every"], h_draw, "hook: a finger draws a heart"),
        S_(c["every"], c["every"] + third, h_morning(0), "hook: snowy morning"),
        S_(c["every"] + third, c["every"] + 2 * third, h_morning(1), "hook: pink morning"),
        S_(c["every"] + 2 * third, c["thirty"], h_morning(2), "hook: bright morning"),
        S_(c["thirty"], c["caught"], h_thirty, "hook: for thirty years"),
        S_(c["caught"], c["always"], s_caught, "never caught them"),
        S_(c["always"], c["wake"], s_always, "always on the driver's window"),
        S_(c["wake"], c["tried"], s_wake, "before I wake up"),
        S_(c["tried"], c["six"], s_tried, "I tried everything"),
        S_(c["six"], c["there1"], alarm_shot("6:00"), "alarm at six"),
        S_(c["there1"], c["fivethirty"], there_shot("blue", 0.3), "already there"),
        S_(c["fivethirty"], c["there2"], alarm_shot("5:30"), "five thirty"),
        S_(c["there2"], c["waited"], there_shot("night", 0.6), "already there"),
        S_(c["waited"], c["asleep"], s_waited, "waited up by the window"),
        S_(c["asleep"], c["wasit"], s_asleep, "fell asleep at four"),
        S_(c["wasit"], c["husband"], s_wasit, "and there it was"),
        S_(c["husband"], c["practical"], s_husband, "my husband, Tom"),
        S_(c["practical"], c["manuals"], s_practical, "Tom is practical"),
        S_(c["manuals"], c["fun"], s_manuals, "instruction manuals"),
        S_(c["fun"], c["anniv"], s_fun, "for fun"),
        S_(c["anniv"], c["good"], s_anniv, "an ice scraper"),
        S_(c["good"], c["upbefore"], s_good, "it's a good scraper"),
        S_(c["upbefore"], c["coffee"], s_upbefore, "up before me"),
        S_(c["coffee"], c["cheeks"], s_coffee, "coffee made"),
        S_(c["cheeks"], c["roads"], s_cheeks, "cheeks all red"),
        S_(c["roads"], c["son"], s_roads, "roads are icy, drive safe"),
        S_(c["son"], c["porch"], s_son, "our son"),
        S_(c["porch"], c["five"], s_porch, "a camera on the porch"),
        S_(c["five"], c["robe"], s_five, "05:00:00"),
        S_(c["robe"], c["drew"], s_robe, "someone in a bathrobe"),
        S_(c["drew"], c["finger"], s_drew, "drew a heart"),
        S_(c["finger"], c["wastom"], s_finger, "with one finger"),
        S_(c["wastom"], c["boring"], s_wastom, "it was Tom"),
        S_(c["boring"], c["thirtyq"], s_boring, "boring, practical Tom"),
        S_(c["thirtyq"], c["smile"], s_thirtyq, "Tom... thirty years?"),
        S_(c["smile"], c["best"], s_smile, "you always smile"),
        S_(c["best"], c["react"], s_best, "best part of my day"),
        S_(c["react"], c["winters"], s_react, "her"),
        S_(c["winters"], c["five2"], winter(32, "#2f5f8f", 1), "1996"),
        S_(c["five2"], c["y2016"], winter(42, "#6d2a35", 2), "2006"),
        S_(c["y2016"], c["word"], winter(52, "#e4e1da", 3), "2016"),
        S_(c["word"], c["alarm"], s_word, "he never said a word"),
        S_(c["alarm"], c["sneak"], s_alarm, "4:30"),
        S_(c["sneak"], c["first"], s_sneak, "a heart on his car"),
        S_(c["first"], c["hisheart"], s_first, "five o'clock"),
        S_(c["hisheart"], c["wave"], s_hisheart, "his face"),
        S_(c["wave"], DURATION, s_wave, "the window + end card"),
    ]
    hook = dict(t1=c["caught"], lines=[
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=72, spans=[("Someone draws a ", WHITE), ("heart", PINK)],
                               cx=W2, cy=300, stroke=8)),
        dict(t=-0.3, item=dict(font=E.F_XBOLD, size=72, spans=[("on my car...", WHITE)], cx=W2, cy=388, stroke=8)),
        dict(t=at("every") - 0.05, item=dict(font=E.F_XBOLD, size=64,
                                             spans=[("EVERY", YELLOW), (" winter morning", WHITE)],
                                             cx=W2, cy=490, stroke=7, emoji=("❄️", 58))),
        dict(t=at("thirty") - 0.05, item=dict(font=E.F_XBOLD, size=68,
                                              spans=[("...for ", WHITE), ("30 YEARS", YELLOW)],
                                              cx=W2, cy=596, stroke=7)),
    ])
    overlays = [
        dict(t0=0.0, t1=c["caught"], anim="fade", item=dict(font=E.F_SEMI, size=40, text="THE SNOW HEART", cx=W2,
                                                           cy=196, stroke=4, fill=WHITE)),
        *heart_roll(0.05, c["thirty"] + 0.4, 1, 2714, ease=lambda x: ease_out(x) ** 0.8),
        stamp(c["thirty"] + 0.4, c["caught"], "HEART #2,714", cy=1430, size=88, anim="cut"),
        stamp(at("Tom") + 0.05, c["practical"], "TOM", col=YELLOW, cy=300, size=92),
        stamp(c["winters"] + 0.08, c["five2"], "WINTER 1996", col=WHITE, cy=300, size=84),
        stamp(c["five2"] + 0.05, c["y2016"], "2006", col=WHITE, cy=300, size=84),
        stamp(c["y2016"] + 0.05, c["word"], "2016", col=WHITE, cy=300, size=84),
        stamp(c["word"] + 0.1, c["alarm"], "THIS MORNING", col=WHITE, cy=300, size=72),
    ]
    t0 = c["endcard"]
    end_card = dict(t0=t0, lines=[
        dict(t=t0 + 0.3, item=dict(font=E.F_XBOLD, size=108, text="The Snow Heart", cx=W2, cy=640, stroke=8,
                                   fill=YELLOW)),
        dict(t=t0 + 1.2, item=dict(font=E.F_XBOLD, size=56, text="Tag someone who'd wake up", cx=W2, cy=820,
                                   stroke=5, fill=WHITE)),
        dict(t=t0 + 1.35, item=dict(font=E.F_XBOLD, size=56, text="at 5 AM for you", cx=W2, cy=894,
                                    stroke=5, fill=WHITE, emoji=("❤️", 54))),
    ])
    mute = [(0.0, c["caught"])]
    return T.ToonEdit(duration=DURATION, shots=shots, words=WORDS, caption_until=c["endcard"] - 0.05, hook=hook,
                      end_card=end_card, caption_y=1290, overlays=overlays, caption_mute=mute)
