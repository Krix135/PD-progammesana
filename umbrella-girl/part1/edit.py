"""Part 1 edit: "Every Time It Rained" (shot list, captions, end card).

Times follow the voiceover (audio/voiceover_take2.mp3) word timings.
Source pixel coordinates refer to the 1152x2048 portraits in images/.
"""
import json
import os

import engine as E

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "images")

BOY_A = (1097, 757)   # hidden boy, right sidewalk under the lamp (maya_boyA)
BOY_B = (337, 748)    # hidden boy, left of the bus (mayaflip_boyB)


def src(img, plate=None, mask=None):
    return E.Source(E.load_rgbf(os.path.join(IMG, img)),
                    E.load_rgbf(os.path.join(IMG, plate)) if plate else None,
                    E.load_maskf(os.path.join(IMG, mask)) if mask else None)


def build():
    sources = {
        "maya": src("maya_boyA.png", "plate_maya_boyA.png", "mask_maya.png"),
        "maya_clean": src("ref_maya.png", "plate_maya.png", "mask_maya.png"),
        "mayaflip": src("mayaflip_boyB.png", "plate_mayaflip_boyB.png", "mask_mayaflip.png"),
        "boy": src("boy_flip.png", "plate_boy_flip.png", "mask_boy_flip.png"),
    }
    S = E.Shot
    shots = [
        # 1  "Every time it rained, someone left an umbrella..."  (boy A hidden, far right)
        S(0.00, 2.30, "maya", (576, 1024, 2048), (600, 980, 1850), parallax=0.45, rain=(1.0, 1.0), seed=1),
        # 2  "...at my bus stop."  street + bus, boy A at the right edge
        S(2.30, 4.85, "maya", (910, 760, 860), (905, 750, 780), rain=(1.1, 1.1), seed=2),
        # 3  "The first time, I thought someone forgot it."  tilt up scarf -> face
        S(4.85, 7.80, "maya", (560, 1350, 1300), (520, 900, 1300), parallax=0.5, rain=(0.9, 0.9), seed=3),
        # 4  "Navy blue. Wooden handle. No name."
        S(7.80, 11.50, "maya", (480, 700, 1000), (470, 640, 760), parallax=0.5, rain=(0.7, 0.7), seed=4),
        # 5  "So when the sun came out, I left it on the bench."  rain stops, warm light
        S(11.50, 15.10, "maya", (955, 420, 760), (950, 380, 700), rain=(0.8, 0.0), grade="golden",
          exposure=(1.0, 1.22), seed=5),
        # 6  "By evening... it was gone."  the lamp (his spot), dusk
        S(15.10, 17.80, "boy", (916, 420, 840), (938, 380, 760), rain=(0.2, 0.3), grade="dusk",
          exposure=(0.95, 0.95), seed=6),
        # 7  "Then it rained again. And it was back."  another day (boy B hidden)
        S(17.80, 20.00, "mayaflip", (576, 1024, 2048), (560, 980, 1800), parallax=0.45,
          rain=(0.3, 1.3), seed=7),
        # 8  "Waiting for me."
        S(20.00, 22.35, "mayaflip", (682, 600, 700), (682, 590, 620), parallax=0.4, rain=(0.6, 0.6), seed=8),
        # 9  "This went on all autumn. I asked the driver."  bus, soft; boy A half at edge
        S(22.35, 25.95, "maya", (955, 720, 560), (965, 715, 500), rain=(1.2, 1.2), seed=9),
        # 10 "The lady at the kiosk. Nobody ever saw who left it."
        S(25.95, 30.20, "maya", (660, 1000, 1500), (700, 960, 1420), parallax=0.5, rain=(1.0, 1.0), seed=10),
        # 11 "I started calling it... my umbrella."
        S(30.20, 33.20, "maya", (470, 600, 640), (500, 820, 1150), ease="out", parallax=0.5,
          rain=(0.8, 0.8), seed=11),
        # 12 "Then one Tuesday, my bus was late... I actually looked around."  pan to the street, whip
        S(33.20, 39.90, "maya", (480, 700, 900), (905, 760, 860), parallax=0.5, rain=(1.0, 1.0),
          whip_out=0.35, seed=12),
        # 13 "Across the street stood a boy. No umbrella."  REVEAL
        S(39.90, 43.60, "boy", (576, 1024, 2048), (560, 960, 1750), parallax=0.5, rain=(1.3, 1.3),
          whip_in=0.3, seed=13),
        # 14 "Soaked to the bone."
        S(43.60, 45.50, "boy", (470, 720, 900), (465, 700, 780), parallax=0.4, rain=(1.1, 1.1), seed=14),
        # 15 "He'd been there every single time."  flashback: circle him in earlier shots
        S(45.50, 46.43, "maya", (600, 980, 1850), (938, 780, 760), ease="out", grade="flash",
          rain=(0.6, 0.6), handheld=0.3, flash_in=0.14, seed=1,
          circle=dict(pos=BOY_A, r=50, t=45.80)),
        S(46.43, 47.37, "mayaflip", (560, 980, 1800), (420, 780, 640), ease="out", grade="flash",
          rain=(0.6, 0.6), handheld=0.3, flash_in=0.14, seed=7,
          circle=dict(pos=BOY_B, r=58, t=46.72)),
        S(47.37, 48.30, "maya", (910, 760, 860), (994, 760, 600), ease="out", grade="flash",
          rain=(0.6, 0.6), handheld=0.3, flash_in=0.14, seed=9,
          circle=dict(pos=BOY_A, r=48, t=47.62)),
        # 16 "I just never looked."
        S(48.30, 50.50, "maya", (470, 580, 680), (470, 575, 600), parallax=0.4, rain=(0.6, 0.6),
          exposure=(1.0, 1.05), seed=16),
        # 17 "Then my bus pulled in between us..."  him by the lamp, bus passes
        S(50.50, 52.75, "boy", (720, 1000, 1500), (730, 980, 1400), parallax=0.5, rain=(1.2, 1.2), seed=17),
        # 18 "...and when it left, so had he."  same street as shot 2, boy gone
        S(52.75, 55.70, "maya_clean", (905, 750, 800), (903, 748, 750), ease="linear", rain=(1.1, 1.1), seed=19),
        # end card background
        S(55.70, 56.50, "maya_clean", (903, 748, 750), (902, 747, 735), ease="linear", rain=(1.1, 1.0),
          darken=(1.0, 0.4), blur=(0.0, 9.0), seed=19),
        S(56.50, 60.00, "maya_clean", (902, 747, 735), (900, 745, 700), ease="linear", rain=(1.0, 1.0),
          darken=(0.4, 0.4), blur=(9.0, 9.0), seed=19),
    ]
    with open(os.path.join(HERE, "audio", "voiceover_take2_words.json")) as f:
        words = [tuple(w) for w in json.load(f)]

    white, yellow = (255, 255, 255), (255, 214, 77)
    end_card = dict(t0=55.7, lines=[
        dict(t=55.95, item=dict(font=E.F_XBOLD, size=84, text="Did you spot him", cx=E.W / 2, cy=690,
                                stroke=6, fill=white)),
        dict(t=56.10, item=dict(font=E.F_XBOLD, size=84, text="in every scene?", cx=E.W / 2, cy=795,
                                stroke=6, fill=white, emoji=("\U0001F440", 84))),
        dict(t=56.70, item=dict(font=E.F_XBOLD, size=150, text="PART 2", cx=E.W / 2, cy=1040,
                                stroke=8, fill=yellow, emoji=("☂", 130))),
        dict(t=57.20, item=dict(font=E.F_SEMI, size=50, text="Follow so you don't miss it", cx=E.W / 2,
                                cy=1195, stroke=4, fill=white)),
    ])
    return E.Edit(duration=60.0, shots=shots, sources=sources, words=words, caption_until=55.6,
                  title=dict(text="THE UMBRELLA GIRL  ·  PART 1", t1=3.0), end_card=end_card,
                  bus_wipe=dict(t0=52.30, t1=53.20, switch=52.75))
