"""Compose the score for "The Red Thread" as MIDI, placed on the edit's cue
times (60 BPM in the file, so one beat = one second, straight from the cues in
toon_edit.py).

One theme, the THREAD: a pentatonic line in G major (D E G A B), that rises
like something being pulled.  It is played four ways:

  the LEGEND    on the koto and a shakuhachi flute, in E minor, over a low
                drum: the old story on the scroll
  the MAGIC     on the celesta and glockenspiel, over shimmering strings: the
                thread itself, glowing
  the JOURNEY   as a light pop-orchestral groove: her walk across the city
  the MEETING   slow and full, on strings and piano: the two ends together

  hook        a celesta arpeggio and a heartbeat from the first frame; a
              "shing" when the thread tugs; strings swell into "the red
              string of fate" and land on a soft hit
  legend      koto and flute; a string rise for "stretch", a wobbly pizzicato
              "tangle", a stab and a choked cymbal when the scissors close,
              then the chord holds: it never breaks
  mine        the MAGIC theme; a glittering swell on "glowing"
  nobody      a curious pizzicato tiptoe; a whoosh as a man walks through it
  journey     a fill on "so I followed it", then the groove: street, river,
              rain (minor, the drops on pizzicato), crowds (busier), the whole
              city (the theme on strings, big) - and a dead stop
  strange     a tremolo, a low pulse; the theme upside down on the celesta;
              then two lines, his below and hers above, walking toward each
              other at half time
  later       tired, warm, slower; a bell and a held chord for the bus stop
  flashback   the theme on the music box, far away; it sighs down when the
              earphones go in
  reveal      a hit on "He was there", a heartbeat for "out of breath", a
              harp for his little finger, the theme in full on "the other end"
  his day     the groove again, mirrored; a build to HALFWAY: everything
  ending      piano and strings, the theme slow; a bloom after "Good
              morning"; celesta sparkles as the thread fades; the theme on the
              piano for "we don't need it anymore"; a light, happy version at
              the bus stop; a twinkle when the earphone cord glints; the end
              card in G

usage: python3 tools/compose_thread.py toon_edit.py OUT.mid
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "rival", "tools"))
import compose_part2 as CP2  # noqa: E402
import compose_rival as CR  # noqa: E402
from compose_part2 import Score, arp, pedal  # noqa: E402
from compose_part3 import BOX, CELESTA, PIANO, PIZZ, STRINGS, STRINGS2, TIMP, TREM  # noqa: E402
from compose_rival import (BASS, CELLO, CLAP, CRASH, DRUM, GLOCK, HARP, HAT, KICK, OHAT, RIM, SHAKER, SNARE,  # noqa
                           SUS, TOM_H, TOM_L, TOM_M, TRIANGLE, BRASS, drum, gliss, groove, line, roll, sh, timp_roll)

KOTO, FLUTE = 8, 15
CP2.PROGRAMS.update({KOTO: 107, FLUTE: 77, BRASS: 60})      # koto, shakuhachi; a french horn for the brass

# the THREAD theme: (note, beat, beats); two bars of four over G - Em - C - D, then G - Em - C - G
THEME = [("D5", 0, .5), ("E5", .5, .5), ("G5", 1, 1), ("A5", 2, .5), ("B5", 2.5, .5), ("A5", 3, 1),
         ("G5", 4, .5), ("E5", 4.5, .5), ("D5", 5, 1), ("E5", 6, .5), ("G5", 6.5, .5), ("E5", 7, 1),
         ("D5", 8, .5), ("E5", 8.5, .5), ("G5", 9, 1), ("A5", 10, .5), ("B5", 10.5, .5), ("D6", 11, 1),
         ("B5", 12, 1), ("A5", 13, .5), ("G5", 13.5, .5), ("G5", 14, 2)]
CH_T = [("G2", ["G3", "B3", "D4"]), ("E2", ["E3", "G3", "B3"]), ("C2", ["C3", "E3", "G3"]),
        ("D2", ["D3", "F#3", "A3"])]
CH_T2 = [("G2", ["G3", "B3", "D4"]), ("E2", ["E3", "G3", "B3"]), ("C2", ["C3", "E3", "G3"]),
         ("G2", ["G3", "B3", "D4"])]
CH_RAIN = [("E2", ["E3", "G3", "B3"]), ("C2", ["C3", "E3", "G3"]), ("A1", ["A2", "C3", "E3"]),
           ("B1", ["B2", "D3", "F#3"])]
# the legend, in E minor pentatonic (E G A B D)
LEG = [("E5", 0, 1), ("G5", 1, .5), ("A5", 1.5, .5), ("B5", 2, 1.5), ("A5", 3.5, .5), ("G5", 4, 1), ("E5", 5, 1),
       ("D5", 6, 2), ("E5", 8, 1), ("G5", 9, 1), ("B5", 10, 1), ("D6", 11, 1), ("B5", 12, 1), ("A5", 13, 1),
       ("E5", 14, 2)]


def chords_over(sc, ch, chords, t0, t1, span, vel, bass_ch=None, bass_vel=0, top=None):
    t, k = t0, 0
    while t < t1 - 0.05:
        b, tones = chords[k % len(chords)]
        e = min(t + span, t1)
        sc.chord(ch, tones if not top else tones + [top], t, e - t + 0.05, vel)
        if bass_ch is not None:
            sc.note(bass_ch, b, t, e - t, bass_vel)
        t += span
        k += 1


def heartbeat(sc, t0, t1, period=0.85, vel=70):
    t = t0
    while t < t1 - 0.1:
        sc.note(TIMP, "G1", t, 0.25, vel)
        sc.note(TIMP, "G1", t + 0.22, 0.25, vel - 16)
        drum(sc, KICK, t, vel - 20)
        t += period


def shimmer(sc, t, vel=40, root="G"):
    """the glow: a quick glockenspiel and celesta run up, a soft cymbal"""
    gliss(sc, t, lo="G5", n=10, step=0.035, vel=vel, scale=(0, 2, 4, 7, 9), root=root, ch=GLOCK)
    gliss(sc, t + 0.02, lo="G4", n=10, step=0.04, vel=vel - 6, scale=(0, 2, 4, 7, 9), root=root, ch=CELESTA)
    drum(sc, SUS, t, vel - 10, 1.5)


def soft_hit(sc, t, tones, vel=80, timp="G1", low="G1", crash=44):
    sc.chord(STRINGS, tones, t, 1.6, vel - 10)
    sc.chord(BRASS, [sh(x, -1) for x in tones[:3]], t, 1.2, vel - 22)
    if timp:
        sc.note(TIMP, timp, t, 1.2, vel + 8)
    if low:
        sc.chord(PIANO, [low, sh(low, 1)], t, 1.6, vel - 24)
    if crash:
        drum(sc, CRASH, t, crash, 2.0)
    drum(sc, KICK, t, 80)


def build(c, ns, path):
    at, end = ns["at"], ns["end"]
    sc = Score()
    for ch in (STRINGS, STRINGS2, TREM, CELLO, BRASS, FLUTE):
        sc.cc(ch, 11, 100, 0)
    dur = c["duration"]

    # ---- HOOK: "One morning... I could see the red string of fate." ----------------------------------------------
    h2, lg = c["hook2"], c["legend"]
    arp(sc, CELESTA, ["G5", "D6", "B5", "E6", "D6", "A5"], 0.0, lg - 0.1, 0.16, 46)       # from the first frame
    sc.chord(TREM, ["G4", "B4", "D5"], 0.0, lg, 36)
    sc.ramp(TREM, 11, 0.0, lg, 70, 118)
    heartbeat(sc, 0.02, h2 + 0.6, period=0.8, vel=76)
    shimmer(sc, c["tug"] - 0.02, vel=52)                                                 # the tug
    sc.note(HARP, "D4", c["tug"], 1.2, 60)
    line(sc, CELESTA, h2 + 0.05, THEME, 0.26, 52, first=0, last=4)                      # "I could see"
    rd = at("red")
    sc.chord(STRINGS, ["G3", "B3", "D4", "G4"], rd - 0.3, lg - rd + 0.3, 46)
    sc.ramp(STRINGS, 11, rd - 0.3, end("fate"), 60, 124)
    roll(sc, SUS, rd - 0.2, at("fate") - 0.02, 20, 64, step=0.06)
    soft_hit(sc, at("fate"), ["E4", "G4", "B4", "E5"], vel=84, timp="E2", low="E1")    # "fate": E minor, the legend's key
    sc.cc(STRINGS, 11, 100, at("fate") + 1.0)

    # ---- THE LEGEND: koto and flute in E minor ---------------------------------------------------------------------
    st = c["stretch"]
    ku = 0.42
    line(sc, KOTO, lg + 0.1, LEG, ku, 66, t_end=st, legato=0.6)
    line(sc, FLUTE, lg + 0.1 + 8 * ku, LEG, ku, 46, t_end=st - 0.1, first=8, legato=1.0, octave=-1)
    chords_over(sc, STRINGS2, [("E2", ["E3", "B3", "E4"]), ("C2", ["C3", "G3", "E4"]), ("D2", ["D3", "A3", "D4"]),
                               ("E2", ["E3", "B3", "E4"])], lg, c["mine"], 1.7, 34, bass_ch=CELLO, bass_vel=40)
    t = lg
    while t < st - 0.1:                                                               # a slow low drum
        sc.note(TIMP, "E2", t, 0.5, 58)
        drum(sc, TOM_L, t + 0.84, 40)
        t += 1.7
    # "It can stretch": a rising string line; "tangle": a wobble; "never breaks": snip - and it holds
    s0 = at("stretch")
    for i, nme in enumerate(("E4", "G4", "A4", "B4", "D5", "E5")):
        sc.note(STRINGS, nme, s0 + i * 0.1, 0.9 - i * 0.08, 50 + 4 * i)
    line(sc, KOTO, s0 + 0.7, LEG, 0.3, 58, t_end=at("tangle") - 0.05, first=0, last=4)
    tg = at("tangle")
    for i, nme in enumerate(("B4", "A#4", "B4", "C5", "B4", "A#4", "A4", "B4")):
        sc.note(PIZZ, nme, tg + i * 0.075, 0.1, 54)
    sc.note(FLUTE, "B4", tg + 0.1, 0.6, 40)
    sn = c["snip"]
    roll(sc, SNARE, at("never") - 0.1, sn - 0.02, 18, 56, step=0.05)
    sc.chord(GLOCK, ["E6", "B6"], sn, 0.3, 74)                                         # the scissors
    drum(sc, CRASH, sn, 60, 0.25)
    drum(sc, RIM, sn, 80)
    sc.note(TIMP, "E2", sn, 1.0, 90)
    sc.chord(STRINGS, ["E3", "B3", "E4", "G4", "B4"], sn + 0.12, c["mine"] - sn + 0.2, 56)   # it holds
    sc.chord(BRASS, ["E3", "B3", "E4"], sn + 0.12, c["mine"] - sn, 46)
    sc.note(KOTO, "E5", sn + 0.15, 1.2, 70)
    sc.note(KOTO, "B5", sn + 0.3, 1.2, 66)

    # ---- MINE: the MAGIC theme ---------------------------------------------------------------------------------------
    mi, nb = c["mine"], c["nobody"]
    mu = (nb - mi) / 16.0
    line(sc, CELESTA, mi + 0.05, THEME, mu, 54, t_end=nb, last=16)
    line(sc, GLOCK, mi + 0.05, THEME, mu, 30, t_end=nb, last=16)
    chords_over(sc, STRINGS2, CH_T, mi, nb, 4 * mu, 38, bass_ch=CELLO, bass_vel=44)
    arp(sc, HARP, ["G3", "D4", "G4", "B4"], mi, nb, mu / 2, 36)
    gw = c["glow"]
    shimmer(sc, gw - 0.08, vel=58)
    sc.chord(STRINGS, ["D4", "G4", "B4", "D5"], gw - 0.1, nb - gw + 0.1, 50)
    sc.ramp(STRINGS, 11, gw - 0.1, gw + 0.6, 70, 120)
    sc.cc(STRINGS, 11, 100, nb)

    # ---- NOBODY / PEOPLE WALKED THROUGH IT: a curious tiptoe -----------------------------------------------------
    so = c["so"]
    tip = ["G4", "B4", "A4", "C5", "B4", "D5", "C5", "A4"]
    t, i = nb, 0
    while t < so - 0.05:
        sc.note(PIZZ, tip[i % len(tip)], t, 0.12, 52 + (6 if i % 2 == 0 else 0))
        if i % 2 == 0:
            sc.note(PIZZ, "G2" if (i // 4) % 2 == 0 else "D2", t, 0.2, 50)
        t += 0.25
        i += 1
    sc.chord(STRINGS2, ["B3", "D4", "G4"], nb, so - nb, 26)
    sc.note(GLOCK, "B6", at("see it") + 0.05, 0.5, 34)
    wt = c["walkthru"]
    sc.chord(TREM, ["C#5", "G5"], wt - 0.2, 0.6, 30)

    # ---- SO I FOLLOWED IT: a build, then the JOURNEY groove -----------------------------------------------------
    dn = c["down"]
    sc.chord(STRINGS, ["G3", "D4", "G4"], so, dn - so, 44)
    sc.ramp(STRINGS, 11, so, dn, 70, 124)
    timp_roll(sc, "D2", so + 0.4, dn - 0.05, 50, 96, step=0.06)
    for k, tm in enumerate((TOM_H, TOM_H, TOM_M, TOM_M, TOM_L, TOM_L, SNARE, SNARE)):
        drum(sc, tm, dn - 0.5 + k * 0.06, 66 + 4 * k)
    sc.cc(STRINGS, 11, 100, dn + 0.2)
    q = 0.5                                                                            # 120 bpm
    rn, cw, ac, sg = c["rain"], c["crowds"], c["across"], c["strange"]
    drum(sc, CRASH, dn, 60, 2.0)
    groove(sc, dn, q, CH_T, rn, kick=70, clap=52, hat=36, bass=60, pno=38, pad=30)
    line(sc, STRINGS2, dn, THEME, q, 54, t_end=rn)
    line(sc, GLOCK, dn, THEME, q, 34, t_end=rn)
    drum(sc, CRASH, c["over"], 54, 2.0)                                                # the river
    gliss(sc, c["over"] - 0.3, lo="G4", n=12, step=0.03, vel=44, scale=(0, 2, 4, 7, 9), root="G")
    # the rain: E minor, the drops on pizzicato and celesta
    drum(sc, CRASH, rn, 46, 2.0)
    groove(sc, rn, q, CH_RAIN, cw, kick=62, clap=44, hat=0, shaker=30, bass=56, pno=30, pad=34)
    for i in range(int((cw - rn) / 0.125)):
        tt = rn + i * 0.125
        if (i * 7) % 5 < 2:
            sc.note(CELESTA, ["E6", "B5", "G6", "D6"][i % 4], tt, 0.1, 28)
    line(sc, FLUTE, rn, [("E5", 0, 1), ("G5", 1, .5), ("B5", 1.5, .5), ("A5", 2, 1.5)], q, 40, t_end=cw)
    # the crowds: busier, brighter
    drum(sc, CRASH, cw, 56, 2.0)
    groove(sc, cw, q * 0.75, CH_T, ac, chord_beats=2, kick=74, clap=58, hat=44, bass=62, pno=40, pad=30)
    line(sc, STRINGS2, cw, THEME, q * 0.5, 50, t_end=ac, first=8)
    # the whole city: the theme, big, and a dead stop
    drum(sc, CRASH, ac, 66, 2.5)
    sc.note(TIMP, "G2", ac, 0.8, 92)
    groove(sc, ac, q, CH_T2, sg - 0.12, kick=74, clap=58, hat=42, bass=64, pno=42, pad=0, brass_vel=50)
    line(sc, STRINGS, ac, THEME, q * 0.55, 64, t_end=sg - 0.12, first=8, legato=0.9)
    line(sc, BRASS, ac, THEME, q * 0.55, 52, t_end=sg - 0.12, first=8, octave=-1)
    sc.chord(STRINGS2, ["G3", "B3", "D4", "G4"], ac, sg - ac - 0.12, 44)
    drum(sc, CRASH, sg - 0.12, 50, 0.3)                                                # stop
    sc.chord(PIANO, ["E2", "B2"], sg - 0.12, 0.2, 60)

    # ---- STRANGE: a tremolo, a pulse; then two lines walking toward each other -----------------------------
    mv, so2, lt = c["moving"], c["someone"], c["later"]
    sc.chord(TREM, ["E4", "A#4"], sg + 0.15, mv - sg, 34)
    sc.ramp(TREM, 11, sg + 0.15, mv, 60, 110)
    sc.note(CELLO, "E2", sg + 0.1, so2 - sg, 46)
    for i, nme in enumerate(("B5", "A5", "G5", "E5", "D5")):                         # the theme, upside down
        sc.note(CELESTA, nme, at("strange") + 0.05 + i * 0.22, 0.4, 46)
    heartbeat(sc, mv, so2, period=0.6, vel=64)
    sc.chord(TREM, ["E4", "B4", "E5"], mv, so2 - mv, 40)
    sc.ramp(TREM, 11, mv, so2, 70, 120)
    for i in range(int((so2 - mv) / 0.3)):                                             # the thread sliding
        sc.note(HARP, ["E4", "G4", "B4", "D5", "E5"][i % 5], mv + i * 0.3, 0.3, 36 + i)
    # "like someone on the other end... was walking too": his line low, hers high, at half time
    sc.cc(TREM, 11, 100, so2)
    sl = c["slide"]
    sc.chord(STRINGS2, ["E3", "G3", "B3"], so2, sl - so2, 34)
    sc.note(CELESTA, "B5", so2 + 0.1, 0.8, 40)
    sc.note(CELESTA, "E6", so2 + 0.6, 0.8, 40)
    soft_hit(sc, sl + 0.2, ["G3", "B3", "D4", "G4"], vel=64, timp="G1", low="G1", crash=36)
    hq = (lt - sl - 0.2) / 12.0
    line(sc, CELLO, sl + 0.2, THEME, hq, 54, t_end=lt, octave=-2, legato=0.9)            # his
    line(sc, STRINGS2, sl + 0.2 + hq, THEME, hq, 46, t_end=lt, legato=0.9)            # hers, a beat behind
    t = sl + 0.2
    while t < lt - 0.05:
        drum(sc, KICK, t, 56)
        drum(sc, RIM, t + 2 * hq, 40)
        drum(sc, SHAKER, t + hq, 30)
        drum(sc, SHAKER, t + 3 * hq, 30)
        t += 4 * hq

    # ---- HOURS LATER: tired and warm; the bus stop --------------------------------------------------------------
    stp, ev = c["stop"], c["every"]
    chords_over(sc, PIANO, [("G2", ["G3", "B3", "D4"]), ("C2", ["C3", "E3", "G3"]), ("E2", ["E3", "G3", "B3"]),
                            ("D2", ["D3", "F#3", "A3"])], lt, stp, 0.7, 40, bass_ch=CELLO, bass_vel=38)
    pedal(sc, lt, stp, every=0.7)
    line(sc, STRINGS2, lt + 0.1, THEME, 0.4, 36, t_end=stp, first=8)
    sc.note(GLOCK, "G6", at("bus stop") + 0.05, 1.5, 48)                              # a bell for the stop
    sc.note(GLOCK, "D6", at("bus stop") + 0.3, 1.5, 40)
    sc.chord(STRINGS, ["C4", "E4", "G4", "B4"], stp, ev - stp + 0.2, 40)              # held: a question
    sc.ramp(STRINGS, 11, stp, ev, 100, 50)

    # ---- FLASHBACK: the theme on the music box, far away -------------------------------------------------------
    ep, th = c["earph"], c["there"]
    bq = (ep - ev) / 14.0
    sc.cc(STRINGS, 11, 100, ev)
    line(sc, BOX, ev + 0.1, THEME, bq, 52, t_end=ep + 1.2, legato=0.8)
    chords_over(sc, STRINGS2, CH_T, ev, ep, 4 * bq, 26)
    sc.note(CELESTA, "D6", at("good morning") + 0.05, 0.6, 40)                        # his "good morning"
    sc.note(CELESTA, "G6", at("good morning") + 0.3, 0.8, 40)
    # "I put my earphones in": the music box winds down, a sigh
    chords_over(sc, STRINGS2, [("C2", ["C3", "E3", "G3"]), ("A1", ["A2", "C3", "E3"])], ep, th - 0.3, 1.6, 26)
    ein = at("earphones in")
    for i, nme in enumerate(("B5", "A5", "G5", "E5", "D5")):
        sc.note(BOX, nme, ein + 0.2 + i * 0.3 * (1 + i * 0.15), 0.5, 46 - 4 * i)
    sc.note(CELLO, "A2", ein, th - ein, 36)

    # ---- REVEAL: "He was there." ------------------------------------------------------------------------------------
    rv = c["reveal"]
    roll(sc, SUS, rv - 0.6, rv - 0.02, 20, 70, step=0.05)
    soft_hit(sc, rv, ["E3", "G3", "B3", "E4"], vel=92, timp="E2", low="E1", crash=60)
    sc.chord(TREM, ["E4", "G4", "B4"], rv + 0.1, c["soaked"] - rv + 0.6, 40)
    heartbeat(sc, c["soaked"], c["his"], period=0.55, vel=70)                          # out of breath
    sc.note(CELLO, "C2", c["soaked"], c["his"] - c["soaked"], 44)
    sc.chord(STRINGS2, ["C3", "G3", "E4"], c["soaked"], c["his"] - c["soaked"], 34)
    hs, ad = c["his"], c["allday"]
    gliss(sc, at("little finger", 1) - 0.1, lo="G3", n=14, step=0.05, vel=46, scale=(0, 2, 4, 7, 9), root="G")
    sc.chord(STRINGS, ["D4", "G4", "B4"], hs, c["other_end"] - hs, 40)
    sc.ramp(STRINGS, 11, hs, c["other_end"], 60, 120)
    oe = c["other_end"]
    soft_hit(sc, oe - 0.05, ["G3", "B3", "D4", "G4"], vel=86, timp="G1", low="G1", crash=56)
    shimmer(sc, oe - 0.05, vel=56)
    line(sc, STRINGS, oe, THEME, 0.32, 60, t_end=ad, first=8)
    line(sc, CELESTA, oe, THEME, 0.32, 46, t_end=ad, first=8)
    sc.chord(STRINGS2, ["G3", "B3", "D4"], oe, ad - oe, 40)

    # ---- HE'D FOLLOWED IT ALL DAY: the groove, mirrored; the build to HALFWAY --------------------------------
    sd, mt, sy = c["side"], c["met"], c["says"]
    sc.cc(STRINGS, 11, 100, ad)
    drum(sc, CRASH, ad, 54, 2.0)
    groove(sc, ad, q, CH_T, mt, kick=70, clap=52, hat=38, shaker=0, bass=58, pno=36, pad=30)
    line(sc, CELLO, ad, THEME, q, 50, t_end=mt, octave=-2)                              # his side: the theme, low
    line(sc, KOTO, sd, THEME, q, 46, t_end=mt, first=8)
    hw = c["halfway"]
    sc.chord(STRINGS, ["G3", "D4", "G4", "B4"], mt, hw - mt, 46)
    sc.ramp(STRINGS, 11, mt, hw, 70, 126)
    timp_roll(sc, "D2", mt + 0.2, hw - 0.03, 50, 100, step=0.06)
    roll(sc, SUS, mt + 0.3, hw - 0.03, 20, 76, step=0.05)
    soft_hit(sc, hw, ["G3", "B3", "D4", "G4", "B4"], vel=100, timp="G1", low="G1", crash=72)   # HALFWAY
    shimmer(sc, hw, vel=62)
    sc.chord(BRASS, ["G2", "D3", "G3", "B3"], hw, sy - hw, 58)
    sc.chord(STRINGS2, ["G3", "B3", "D4", "G4"], hw, sy - hw + 0.3, 50)
    sc.ramp(BRASS, 11, sy - 0.7, sy, 100, 40)
    sc.ramp(STRINGS2, 11, sy - 0.7, sy + 0.3, 100, 60)

    # ---- "I've said good morning to you every day for a year." ------------------------------------------------
    gm, fd = c["gm"], c["fade"]
    sc.cc(STRINGS, 11, 100, sy)
    sc.cc(BRASS, 11, 100, sy + 0.5)
    sc.cc(STRINGS2, 11, 100, sy + 0.5)
    chords_over(sc, PIANO, [("C2", ["C3", "G3", "E4"]), ("G1", ["G2", "D3", "B3"]), ("A1", ["A2", "E3", "C4"]),
                            ("D2", ["D3", "A3", "F#4"])], sy, gm, 0.9, 34, bass_ch=CELLO, bass_vel=34)
    pedal(sc, sy, gm, every=0.9)
    sc.chord(STRINGS2, ["E3", "G3", "C4"], sy, gm - sy, 26)
    # "Good morning." - silence under it, then a bloom
    bl = end("Good morning", 2) + 0.05
    sc.chord(STRINGS, ["G3", "D4", "G4", "B4", "D5"], bl, fd - bl + 0.3, 52)
    sc.chord(PIANO, ["G1", "G2", "D3", "B3", "D4", "G4"], bl, fd - bl + 0.3, 48)
    gliss(sc, bl, lo="G3", n=18, step=0.04, vel=48, scale=(0, 2, 4, 7, 9), root="G")
    sc.note(BRASS, "D4", bl + 0.3, fd - bl, 38)

    # ---- THE THREAD FADED: sparkles; "we don't need it anymore": the theme on the piano ---------------------
    nd, nw, shr, ec = c["need"], c["now"], c["share"], c["endcard"]
    for i in range(16):
        sc.note(CELESTA, ["D7", "B6", "G6", "E6", "D6", "B5", "G5", "E5"][i % 8], fd + 0.1 + i * 0.11, 0.5, 44 - i)
    sc.chord(STRINGS2, ["E3", "B3", "G4"], fd, nd - fd, 34)
    sc.chord(TREM, ["B4", "E5"], fd, nd - fd, 22)
    pq = (nw - nd) / 8.0
    line(sc, PIANO, nd + 0.05, THEME, pq, 54, t_end=nw + 0.3)
    chords_over(sc, STRINGS, CH_T, nd, nw, 4 * pq, 40, bass_ch=CELLO, bass_vel=40)
    pedal(sc, nd, nw + 0.3, every=2 * pq)

    # ---- NOW: a light, happy version at the bus stop; a twinkle for the cord ------------------------------------
    drum(sc, TRIANGLE, nw, 40, 1.0)
    groove(sc, nw, q, CH_T, ec, kick=52, clap=0, hat=0, shaker=28, bass=48, pno=34, pad=26)
    line(sc, GLOCK, nw, THEME, q, 40, t_end=ec, first=8)
    line(sc, PIZZ, nw, THEME, q, 46, t_end=ec, first=8, legato=0.5)
    gl = c["glint"]
    shimmer(sc, gl, vel=50)
    sc.note(CELESTA, "D7", gl + 0.4, 0.8, 44)

    # ---- END CARD: the theme's last phrase, G major, held -----------------------------------------------------
    eq = 0.36
    sc.cc(STRINGS, 11, 100, ec)
    line(sc, STRINGS, ec + 0.05, THEME, eq, 56, first=8, last=16)
    line(sc, CELESTA, ec + 0.05, THEME, eq, 44, first=8, last=16)
    line(sc, KOTO, ec + 0.05, THEME, eq, 40, first=8, last=16)
    fin = ec + 0.05 + 6 * eq
    sc.chord(PIANO, ["G1", "G2", "D3", "B3", "D4", "G4"], fin, dur - fin, 50)
    sc.chord(STRINGS2, ["G2", "D3", "B3", "G4"], ec, dur - ec, 44)
    sc.chord(BRASS, ["G2", "D3", "G3", "B3"], fin, dur - fin, 44)
    sc.note(BASS, "G1", ec, dur - ec, 44)
    sc.note(TIMP, "G1", fin, 1.6, 66)
    drum(sc, CRASH, fin, 40, 2.5)
    sc.chord(GLOCK, ["G6", "B6", "D7"], fin + 0.5, 2.0, 30)
    sc.ramp(STRINGS, 11, dur - 2.2, dur, 100, 20)
    sc.ramp(STRINGS2, 11, dur - 2.2, dur, 100, 20)
    sc.ramp(BRASS, 11, dur - 2.4, dur, 100, 10)
    pedal(sc, ec, dur)
    length = sc.save(path)
    print(f"score {length:.1f} s -> {path}  (halfway {hw:.2f}, end card {ec:.2f}, duration {dur:.2f})")


if __name__ == "__main__":
    cues, ns = CP2.load_cues(sys.argv[1])
    build(cues, ns, sys.argv[2])
