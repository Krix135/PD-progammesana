# The Red Thread 🧵

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **74.95 s**. One video, no parts.
- **Story:** one morning Hana wakes up and can see the red string of fate: a glowing red thread tied in a tiny bow to her little finger. Nobody else can see it, and people walk right through it. She follows it down her street, over the river, through the rain, through the crowds, across the whole city.
- **The legend:** the film tells it on an old scroll, the old man under the moon tying two people together. An invisible red thread ties you to the one you're meant to find. *It can stretch. It can tangle. But it never breaks.* (The red thread of fate is an old East Asian legend, free to use.)
- **The turn:** the thread keeps moving, *"like someone on the other end… was walking too."* Split screen: her in the sun, and on the other side of the city, in the rain, a yellow umbrella walking toward her.
- **The twist:** hours later it leads her to her own bus stop. Every morning the same shy boy said good morning there, and every morning she put her earphones in. He's there: soaked, out of breath, his umbrella blown inside out, and on his little finger… the other end. He'd followed it all day from the other side of the city. They met exactly halfway: 6.3 km each.
- **Payoff:** *"I've said good morning to you… every day for a year."* She takes her earphones out. *"Good morning."*
- **Last line:** *"The thread faded that night. We don't need it anymore. Now we wait for the bus together… and we share my earphones."*
- **Hook:** *"One morning I could see THE RED STRING OF FATE… 🧵"*
  - Frame one is her little finger, close, with the glowing red bow on it, and a heartbeat. At 0.6 s the thread tugs hard with a twang.
  - At 1.3 s she sits up in bed and the thread runs out of her window across the city. "THE RED STRING" and "OF FATE" stamp in red on the words.
- **Holding to the end:**
  - The question is set up at once (where does it go?), and a distance spool counts up all the way across the city (0.4 km… 6.1 km).
  - At 29 s the thread starts moving on its own: someone is on the other end. The split screen shows a yellow umbrella but not who's under it.
  - The bus stop flashback (the shy boy she ignored) comes *before* the reveal, so the viewer guesses a moment before she sees him.
  - The map pays off the distance spool: 6.3 km HER, 6.3 km HIM. HALFWAY.
  - The earphones are set up in the flashback and paid off in the very last line.
- **Narrator and voices:**
  - Hana tells the story herself. Ren says one line.
  - Both are Kokoro voices (free, open source, made locally). They are AI voices.
    - Hana: a blend of `af_heart` (60%) and `af_nicole` (40%), soft and a little hushed, as if telling a secret.
    - Ren: a blend of `am_michael` (50%), `am_puck` (30%) and `am_fenrir` (20%), slower and shy.
- **Style:** the same 2D look as *The Umbrella Girl*, *The Paper Planes*, *The First Date*, *The Lost Ring*, *The Snow Heart*, *The Last Bus*, *The Night Shift Notes* and *The Rival*. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage. The red thread is the only saturated red in the film, so the eye follows it everywhere: through morning, rain, crowds, dusk and night.
- **End card:** the two of them sharing her earphones, and a heart drawn around them in red thread. *"The Red Thread 🧵" · "Tag the one" · "on the other end ❤️"*

## Voiceover

`[hana]` and `[ren]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [hana] [hushed] One morning... I could see the red string of fate.
> They say an invisible red thread ties you to the one you're meant to find.
> It can stretch. It can tangle. But it never breaks.
> Mine was tied to my little finger. And it was glowing.
> Nobody else could see it.
> People walked right through it.
> So I followed it.
> Down my street. Over the river.
> Through the rain. Through the crowds.
> Across the whole city.
> But something was strange.
> The thread kept moving...
> like someone on the other end... was walking too.
> Hours later, it led me somewhere I knew.
> My bus stop.
> Every morning, the same shy boy said good morning.
> And every morning... I put my earphones in.
> He was there. Soaked. Out of breath.
> And on his little finger... the other end.
> He'd followed it all day. From the other side of the city.
> We met exactly halfway.
> [ren] [shy] I've said good morning to you... every day for a year.
> [hana] [soft] Good morning.
> The thread faded that night.
> We don't need it anymore.
> Now we wait for the bus together...
> and we share my earphones.

The voiceover is 187 words. Spoken, it runs from 0.2 s to 70.7 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 0.98 for Hana and 0.92 for Ren. It also sets per-sentence pauses and speeds:

- a slow, hushed hook, with a beat after *"…the red string of fate."*;
- *"It can stretch. It can tangle."* quick, then *"But it never breaks."* slower, with a held beat;
- the journey (*"Down my street. Over the river. Through the rain. Through the crowds."*) in short, even steps, with a longer beat after *"Across the whole city."*;
- *"The thread kept moving… like someone on the other end… was walking too."* slowing down, with the longest pause of the first half after it;
- *"…the other end."* slowest of all;
- Ren's line slow, and room after it before *"Good morning."*

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it) and on the HALFWAY stamp.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–1.3 | **HOOK.** Her little finger, close, a glowing red thread tied to it in a bow, at dawn. It tugs hard. Text: *"One morning I could see"* | "One morning…" |
| 2 | 1.3–3.7 | Her bedroom at dawn. Hana sits up in bed in her pyjamas, little finger raised; the thread runs out of the window across the city. The clock says 6:12. ***"THE RED STRING"*** · ***"OF FATE"*** 🧵 | "I could see the red string of fate." |
| 3 | 3.7–8.7 | An old scroll unrolls: ink mountains, the moon, the old man under it. A red thread draws itself between two little figures. **AN OLD LEGEND** | "They say an invisible red thread ties you to the one you're meant to find." |
| 4 | 8.7–12.6 | The two figures pull apart and the thread stretches; it tangles into loops; scissors close on it… and it holds, glowing. **IT CAN STRETCH** · **IT CAN TANGLE** · **IT NEVER BREAKS** | "It can stretch. It can tangle. But it never breaks." |
| 5 | 12.6–16.5 | Her hand, close, the bow on her little finger, her room blurred behind. The thread flares | "Mine was tied to my little finger. And it was glowing." |
| 6 | 16.5–18.1 | The street in the morning. Passers-by walk past without a glance | "Nobody else could see it." |
| 7 | 18.1–20.1 | A man walks right through the thread. It wobbles and settles | "People walked right through it." |
| 8 | 20.1–21.5 | Hana in her coat, earphones in, little finger out, sets off after it | "So I followed it." |
| 9 | 21.5–22.8 | Down her street. **7:02 AM**. The spool: 0.4 km | "Down my street." |
| 10 | 22.8–24.0 | A stone bridge over the river, the thread out ahead of her | "Over the river." |
| 11 | 24.0–25.0 | The rain, under a clear umbrella, her pinky out from under it | "Through the rain." |
| 12 | 25.0–26.3 | A crossing from straight above: umbrellas everywhere, the thread weaving through | "Through the crowds." |
| 13 | 26.3–28.1 | The city as a map: her path drawn in red from her pin, over the river, across the city | "Across the whole city." |
| 14 | 28.1–29.7 | Hana holds up her little finger and frowns: the thread twitches | "But something was strange." |
| 15 | 29.7–31.5 | Close: the thread sliding through her fingers, pulled from the other end | "The thread kept moving…" |
| 16 | 31.5–35.1 | Split screen: her side of the city in the sun on top; the bottom slides in, the other side of the city in the rain 🔍 a yellow umbrella, walking toward her. The thread runs across the seam | "like someone on the other end… was walking too." |
| 17 | 35.1–37.7 | Dusk, tired, 6.1 km. **6:47 PM** | "Hours later, it led me somewhere I knew." |
| 18 | 37.7–39.2 | Her bus stop 🔍 stop number 365, and the ad on the shelter: FIND YOUR PERSON. The thread runs on behind it. **MY BUS STOP 🚏** | "My bus stop." |
| 19 | 39.2–42.5 | Flashback, faded colours: **DAY 1**. The shy boy next to her, a hand on the back of his neck 🔍 glances at his little finger, then says *"good morning…"* in a bubble. She's on her phone | "Every morning, the same shy boy said good morning." |
| 20 | 42.5–45.9 | Close: she puts her earphones in. His smile falls. DAY 214 → **DAY 365** 🔍 for a moment a red bow glints on his little finger | "And every morning… I put my earphones in." |
| 21 | 45.9–47.0 | Him, at the bus stop, in the rain: soaked, umbrella blown inside out, the thread running from her finger to his. **HIM?!** | "He was there." |
| 22 | 47.0–49.0 | Close: soaked, hair dripping, panting | "Soaked. Out of breath." |
| 23 | 49.0–52.2 | His hand rises into frame: the bow on his little finger. Her hand comes in; the thread between them pulses | "And on his little finger… the other end." |
| 24 | 52.2–54.0 | From above: his yellow umbrella crossing the city in the rain | "He'd followed it all day." |
| 25 | 54.0–56.0 | The map: his path drawn from his pin, on the other side of the city | "From the other side of the city." |
| 26 | 56.0–58.4 | Both lines meet at the bus stop: **6.3 km HER · 6.3 km HIM**. **HALFWAY ❤️** | "We met exactly halfway." |
| 27 | 58.4–61.8 | Ren, shy, a hand on the back of his neck | (Ren) "I've said good morning to you… every day for a year." |
| 28 | 61.8–63.4 | Hana takes an earphone out and smiles | "Good morning." |
| 29 | 63.4–65.2 | Night: their hands, the thread dissolving into sparks that float up. **THAT NIGHT…** | "The thread faded that night." |
| 30 | 65.2–67.1 | Walking home side by side in the light rain, under his umbrella | "We don't need it anymore." |
| 31 | 67.1–69.2 | The bus stop in the morning, side by side, one earphone each | "Now we wait for the bus together…" |
| 32 | 69.2–71.3 | Close: the white cord of the shared earphones between them 🔍 a red glint runs along it | "and we share my earphones." |
| 33 | 71.3–75.0 | **End card:** the same shot, a heart drawn around them in red thread. "The Red Thread 🧵" · "Tag the one" · "on the other end ❤️" | — |

### Hidden clues (for the pinned comment and replies)

1. **The bus stop is number 365.** He said good morning for a year: 365 days.
2. **He knew.** In the flashback, on DAY 1, he glances at his little finger before he says good morning. On DAY 365 his finger glints red for a moment.
3. **The yellow umbrella.** On the split screen, the umbrella on the other side of the city is his; it's the same one, blown inside out, when he arrives.
4. **FIND YOUR PERSON.** The lit ad on the bus shelter, the board the thread runs behind.
5. **The last shot.** The white earphone cord between them glints red, once.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above), EQ'd, compressed and limited in the mix. The hushed hook, Ren's line and her "Good morning." sit a little hotter |
| Ambience | Her bedroom at dawn, birds outside. The legend: only a breath of wind. The street in the morning: traffic far off, cars passing, birds. The river under the bridge. Rain (on her clear umbrella, and on his on the way home). The crossing from above: the crowd, many footsteps, the signal ticking, the rain. The street at dusk after the rain. The flashback: the same street, thinner, and once her earphones go in, muffled. The night. The morning again. The maps and the end card have only the music. All of it steps back under each line |
| Music | An original score (`tools/compose_thread.py` → FluidSynth → hall reverb), placed on the word cues. One theme, the **thread**: a pentatonic line in G major that rises like something being pulled, played four ways: the **legend** on koto and shakuhachi flute in E minor over a low drum; the **magic** on celesta and glockenspiel over shimmering strings; the **journey** as a light pop-orchestral groove; the **meeting** slow and full on strings and piano.<br>• hook: a celesta arpeggio and a heartbeat from the first frame, a "shing" when the thread tugs, strings swelling into "the red string of fate"<br>• legend: koto and flute; a string rise for "stretch", a wobbly pizzicato "tangle", a stab and a choked cymbal when the scissors close, then the chord holds<br>• mine: the magic theme, a glittering swell on "glowing"; a curious pizzicato tiptoe for "nobody else"<br>• journey: a fill on "so I followed it", then the groove through the street, the river, the rain (minor, with pizzicato drops), the crowds and the whole city (the theme on strings, big), and a dead stop<br>• strange: a tremolo and a low pulse, the theme upside down on the celesta, then two lines, his below and hers above, walking toward each other<br>• later: tired and warm; a bell and a held chord for the bus stop<br>• flashback: the theme on a music box, far away; it sighs down when the earphones go in<br>• reveal: a hit on "He was there", a heartbeat for "out of breath", a harp for his little finger, the theme in full on "the other end"<br>• his day: the groove again, mirrored, building to HALFWAY: everything<br>• ending: piano and strings, the theme slow; a bloom after "Good morning", celesta sparkles as the thread fades, a light happy version at the bus stop, a twinkle on the earphone cord, the end card in G |
| SFX | Procedural (`tools/make_sfx_thread.py`): the thread pulled taut (a plucked silk string with a glassy shimmer) and its lower ring when the ends meet; scissors closing on the thread, which holds; a temple singing bowl for the legend; panting; the city in the morning; the crossing from above; a map pin dropping. Also used: from *The Umbrella Girl*, the whoosh, swish, boom and thunder, the riser and heartbeat, the rain on an umbrella, the splash, the umbrella opening, the rewind into the flashback and the birds; from *The Paper Planes*, the scroll unrolling, the flutter, the pull-back (the thread stretching), the plop and the wind; from *The First Date*, the footsteps, the rustle, the fabric, the room tone, the lake and the crickets; from *The Lost Ring*, the glint, the "sing" and the tink; from *The Snow Heart*, the stamps, the earphone click, the zoom and the night; from *The Last Bus*, the rain, the wet footsteps, the ding and a car hissing past; from *The Rival*, the trailer hit on the reveal and HALFWAY, and the blips of the DAY counter |
| Master | `tools/mix_thread.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, the music's mid band dipped while someone is speaking, and further ducking under the hook, the reveal, "the other end", HALFWAY, his line and "Good morning."; then the gain set in numpy with a soft ceiling and a linear loudnorm pass. −14 LUFS integrated, −2 dBTP |

## Upload text

**Title:** One morning I could see the red string of fate… 🧵 #shorts

**Description:**
She followed a glowing red thread across the whole city… and it led to the shy boy she ignored every morning at the bus stop. 🧵❤️
An animated short story, inspired by the old legend of the red thread of fate. Tag the one on the other end ❤️
#shorts #redstringoffate #redthread #lovestory #storytime #animation #romance #soulmates #fate #shortfilm #wholesome

**Pinned comment:** "Look at the bus stop number… 365. He said good morning for 365 days 🥺 And in the flashback, watch his little finger: he looks at it BEFORE he says good morning, and on DAY 365 it glints red 🧵 He knew all along 👀 (Bonus: the ad on the bus shelter says FIND YOUR PERSON… and watch the earphone cord in the last shot ❤️)"

**Other title ideas:**
- "I followed a red thread across the whole city… it led to HIM 🧵 #shorts"
- "The shy boy I ignored every morning was on the other end of my red thread 🧵 #shorts"
