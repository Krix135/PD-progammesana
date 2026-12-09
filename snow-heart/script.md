# The Snow Heart ❄️

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **83.2 s**. One video, no parts.
- **Story:** Every winter morning for thirty years, Ruth has found a heart drawn in the frost on her car's driver's window. She has never caught who does it. She set her alarm for six (it was already there), then half past five (already there), then sat up all night by the window and fell asleep at four… and there it was.
- **Why she never suspected him:** her husband Tom is *practical*. He labels the jars. He reads instruction manuals for fun. For their anniversary he gave her an ice scraper. *"It's a good scraper."* He's always up before her, coffee made, cheeks all red. *"Roads are icy. Drive safe."*
- **The turn:** This winter their son put a camera on the porch. At 05:00 someone in a dressing gown walks out to her car and draws a heart with one finger. He turns round. The digital zoom lands on his face. **It was Tom.**
- **Payoff:** *"Tom… thirty years?"* He lowers his newspaper: *"You always smile when you see it. Best part of my day."* Thirty winters (1996, 2006, 2016), five in the morning, and he never said a word.
- **Last line:** *"The next morning, I set my alarm for four thirty. And for the first time in thirty years… there was a heart on his car."* At five he finds it, looks up, and she waves from the bedroom window.
- **Hook:** *"Someone draws a ❤️ heart on my car… EVERY winter morning ❄️ …for 30 YEARS."*
  - The film opens from inside the car: a finger draws the heart on the frosted glass, and behind the frost there is only a dark shape.
  - Three mornings are cut on the beat (snowy, pink dawn, bright), each with a heart on the same window.
  - A HEART counter rolls from #1 to **#2,714**.
- **Holding to the end:** The film keeps three open questions:
  1. Who is it?
  2. How do they always get there first?
  3. What will she do when she knows?

  The answer is in plain sight from 0:23 (Tom), but the film tells you he's the last person it could be. The clues pile up from 0:35 (up before her, cheeks red, glasses steamed). The porch camera footage runs from 0:47 and the reveal lands at 0:54. The ending turns the story round: this time *she* draws the heart.
- **Narrator and voices:**
  - Ruth (58) tells the story herself, and Tom speaks his own three lines.
  - Both are Kokoro voices (free, open source, made locally). They are AI voices.
    - Ruth: `af_heart`.
    - Tom: a blend of `am_michael` (60%) and `am_onyx` (40%), for an older, lower, drier voice.
  - In the mix, Tom's lines have a little of the kitchen on them.
- **Style:** The same 2D look as *The Umbrella Girl*, *The Paper Planes*, *The First Date* and *The Lost Ring*. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** *"The Snow Heart" · "Tag someone who'd wake up at 5 AM for you ❤️"*

## Voiceover

`[nar]` and `[tom]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [nar] [quietly] Someone draws a heart on my car... every winter morning.
> For thirty years.
> And I've never caught them.
> Always on the driver's window. Always before I wake up.
> I tried everything.
> Alarm at six. Already there.
> Five thirty. Already there.
> One night I waited up by the window. I fell asleep at four...
> and there it was.
> I never suspected my husband, Tom.
> Tom is... practical.
> He reads instruction manuals. For fun.
> For our anniversary, he gave me an ice scraper.
> [tom] It's a good scraper.
> [nar] Every morning he's up before me. Coffee made. Cheeks all red.
> [tom] Roads are icy. Drive safe.
> [nar] Then this winter, our son put a camera on the porch.
> Five in the morning. Someone in a bathrobe walked out to my car...
> and drew a heart. With one finger.
> It was Tom.
> Boring, practical Tom.
> Tom... thirty years?
> [tom] [caught, shy] You always smile when you see it.
> Best part of my day.
> [nar] Thirty winters. Five in the morning. And he never said a word.
> The next morning, I set my alarm for four thirty.
> And for the first time in thirty years... there was a heart on his car.

The voiceover is 190 words. Spoken, it runs from 0.2 s to 78.1 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 0.95 for Ruth and 0.88 for Tom. (`tts_kokoro.py` now takes a weighted blend of voices, as in `am_michael:0.6+am_onyx:0.4`.) It also sets per-sentence pauses and speeds:

- a slow hook, with a held breath after *"every winter morning."*;
- quick, clipped *"Alarm at six. Already there. Five thirty. Already there."*;
- a beat after *"Tom is…"* before *"practical."*;
- 0.75 s after *"It was Tom."*, said slower, for the zoom;
- Tom slow and shy on *"You always smile when you see it. Best part of my day."*

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it).

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.2 | **HOOK.** From the driver's seat at night: the frosted window, the neighbours' Christmas lights blurred behind it, and a dark shape outside. A fingertip pressed to the glass draws a heart; the lights shine sharp through the line. The HEART counter starts rolling. Text: *"Someone draws a heart on my car…"* · "THE SNOW HEART" | "Someone draws a heart on my car…" |
| 2–4 | 2.2–3.8 | Three mornings cut on the beat (snowy, pink dawn, bright): her red hatchback in the drive, a heart on the driver's window every time. Text: ***"EVERY winter morning ❄️"*** | "…every winter morning." |
| 5 | 3.8–5.4 | Close on the window from outside: the heart wiped in the frost. The counter lands on **HEART #2,714**. Text: *"…for 30 YEARS"* | "For thirty years." |
| 6 | 5.4–7.3 | Ruth on the porch in her dressing gown, mug in hand, looking up and down the street | "And I've never caught them." |
| 7–8 | 7.3–11.1 | The yard in the morning sun, pushing in on her driver's window and its heart 🔍 the path from the porch to her driver's door is freshly shovelled: no footprints, ever; then her alarm clock at **7:00**, ringing, and her hand comes down on it | "Always on the driver's window. Always before I wake up." |
| 9 | 11.1–12.7 | Ruth in the lounge armchair at night, binoculars up | "I tried everything." |
| 10–11 | 12.7–15.0 | The alarm at **6:00** · the yard at blue dawn: already there | "Alarm at six. Already there." |
| 12–13 | 15.0–17.2 | The alarm at **5:30** · the yard at night: already there | "Five thirty. Already there." |
| 14 | 17.2–19.6 | Ruth in the armchair by the window at night, the lounge clock ticking on | "One night I waited up by the window." |
| 15 | 19.6–21.3 | She's asleep, the clock at four | "I fell asleep at four…" |
| 16 | 21.3–23.0 | Morning: she wakes 🔍 under a tartan blanket someone put over her; out of the window, the heart is on her car | "…and there it was." |
| 17 | 23.0–25.5 | The kitchen: Tom at the counter with his coffee. **TOM** | "I never suspected my husband, Tom." |
| 18 | 25.5–27.6 | A pan past the labelled jars to Tom behind his newspaper, eyes over the top 🔍 the headline: ICY ROADS AHEAD | "Tom is… practical." |
| 19 | 27.6–29.5 | Tom in the armchair, reading a manual | "He reads instruction manuals." |
| 20 | 29.5–30.6 | The manual's cover: TOASTER OWNER'S MANUAL · 148 pages | "For fun." |
| 21 | 30.6–33.7 | The anniversary present: the lid comes off, and inside is an ice scraper. The card: *"Happy Anniversary. It has a brush too. – Tom"* | "For our anniversary, he gave me an ice scraper." |
| 22 | 33.7–35.7 | Tom holds the scraper up, proud | "It's a good scraper." *(Tom)* |
| 23 | 35.7–37.7 | The kitchen before dawn, Tom already up, mug in hand 🔍 through the hall doorway behind him, his coat and scarf, just hung up | "Every morning he's up before me." |
| 24 | 37.7–38.7 | The coffee machine, the pot full and steaming | "Coffee made." |
| 25 | 38.7–40.1 | Tom close 🔍 cheeks red from the cold, glasses steamed up | "Cheeks all red." |
| 26 | 40.1–43.6 | Tom holds out her mug | "Roads are icy. Drive safe." *(Tom)* |
| 27 | 43.6–45.3 | The house in falling snow, Christmas lights along the gutter | "Then this winter, our son put a camera on the porch." |
| 28 | 45.3–46.9 | Close: a hand fixes a camera by the front door; its light comes on | (…"camera on the porch.") |
| 29 | 46.9–48.3 | **PORCH CAM**, night vision, 12/03/2026 **05:00:00**: the empty yard, the two cars | "Five in the morning." |
| 30 | 48.3–51.0 | A figure in a dressing gown walks down the shovelled path to her car | "Someone in a bathrobe walked out to my car…" |
| 31 | 51.0–52.2 | Digital zoom 2.6×: he raises a hand to her window | "…and drew a heart." |
| 32 | 52.2–53.9 | From inside her car: the fingertip on the frost, finishing the heart | "With one finger." |
| 33 | 53.9–55.6 | The footage: he turns from the car and looks up at the camera. The zoom punches in to 5×, pixelated, on his face: Tom's glasses | "It was Tom." |
| 34 | 55.6–58.0 | Ruth looks up from her phone at the kitchen counter; Tom behind his newspaper | "Boring, practical Tom." |
| 35 | 58.0–60.6 | Ruth, phone in her hands | "Tom… thirty years?" |
| 36 | 60.6–63.1 | Tom lowers the newspaper, caught, shy | "You always smile when you see it." *(Tom)* |
| 37 | 63.1–64.7 | Tom, close, smiling | "Best part of my day." *(Tom)* |
| 38 | 64.7–65.6 | Ruth, a hand on her heart, eyes wet | — |
| 39 | 65.6–66.8 | **WINTER 1996.** Through her car's frosted window: young Tom (32) drawing a heart | "Thirty winters." |
| 40 | 66.8–67.5 | **2006.** Tom at 42, the same window | "Five in the morning." |
| 41 | 67.5–68.2 | **2016.** Tom at 52 | (…"morning.") |
| 42 | 68.2–70.4 | **THIS MORNING.** The kitchen at 5:10: Tom at the table in his dressing gown, both hands round a mug 🔍 his gloves drying on the radiator | "And he never said a word." |
| 43 | 70.4–71.8 | The alarm at **4:30**, and her hand switches it off before it can ring 🔍 his glasses on the nightstand: he's still asleep | "The next morning, I set my alarm for four thirty." |
| 44 | 71.8–74.0 | From inside **his** silver estate: Ruth in her coat and bobble hat, smiling, drawing a heart on his window with a gloved finger | (…"four thirty.") |
| 45 | 74.0–76.3 | Five o'clock: Tom in his dressing gown walks out to his car… and stops | "And for the first time in thirty years…" |
| 46 | 76.3–78.3 | Through her heart on his window: Tom's face, surprised, then smiling, eyes wet, looking up at the house | "…there was a heart on his car." |
| 47 | 78.3–83.2 | The house at dawn: Ruth waves from the bedroom window, and Tom, by his car, puts a hand on his heart and waves back. **End card:** "The Snow Heart" · "Tag someone who'd wake up at 5 AM for you ❤️" | — |

### Hidden clues (for the pinned comment and replies)

1. **No footprints, ever.** The path from the porch to her driver's door is freshly shovelled in every yard shot. Whoever draws the heart clears the path first.
2. **The blanket.** The night she fell asleep at four, she woke up under a tartan blanket she didn't bring.
3. **Cheeks all red.** Tom's cheeks are red from the cold and his glasses are steamed up, as if he'd just come in from outside. His coat and scarf are hanging in the hall before the sun is up.
4. **The gloves.** His gloves are drying on the radiator in the kitchen.
5. **ICY ROADS AHEAD.** He really does read the paper.
6. **The ice scraper.** For their anniversary he gave her the thing he uses every morning, after he's drawn the heart.
7. **His glasses on the nightstand at 4:30.** He's still asleep when she goes out.
8. **The cars change, the heart doesn't.** In the memories her car is a different colour each time (blue in 1996, maroon in 2006, white in 2016). The heart on the window is always the same.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro `af_heart` (Ruth) and a blend of `am_michael` and `am_onyx` (Tom), EQ'd, compressed and limited in the mix. Tom's three lines have a little of the kitchen on them |
| Ambience | A still winter night (soft wind, the hush of snowfall) in the yard, muffled from inside the car; the fridge hum and the wall clock in the kitchen; the clock in the lounge at night; the porch camera's electrical hum and hiss under the footage. All of it steps back a little under each line |
| Music | An original score (`tools/compose_snow.py` → FluidSynth → hall reverb), placed on the word cues. Its theme is a slow winter waltz in D major, a lullaby. While Ruth doesn't know who it is, the theme is heard in B minor (a question); when she finds out, it comes home to D:<br>• hook: a celesta and harp ostinato in B minor; sleigh bells and a glockenspiel ping on each morning; a timpani hit as the counter lands on #2,714<br>• the hunt: the theme in B minor on pizzicato and celesta over a ticking wood block; the alarm clocks cut it off; a sour chord and a timpani stroke for each "Already there"<br>• the vigil: a music-box lullaby as she falls asleep; a harp glissando and a D major chime for "and there it was"<br>• Tom: a deadpan bassoon over plodding pizzicato; everything stops for the ice scraper; a two-note bassoon button after "It's a good scraper"<br>• the clues: the theme, tender, on piano, stopping on an open A chord, a question<br>• the porch camera: a low drone, high tremolo and a heartbeat that quickens as he walks out; a rising tremolo as he draws; a cymbal roll… and the full D major chord on "It was Tom"<br>• "Best part of my day": the theme on piano, the strings joining<br>• thirty winters: the theme on music box and flute over a harp waltz<br>• the end: pizzicato on tiptoe as she sneaks out; the strings climb… and the whole theme in D major, sleigh bells and all, for the heart on his car |
| SFX | All procedural (`tools/make_sfx_snow.py`, plus the rustle, page and fabric from *The First Date*, the glint from *The Lost Ring*, and the whoosh, swish, boom and riser from *The Umbrella Girl*):<br>• a fingertip squeaking through the frost (the hook, "With one finger", the memories, her heart on his car)<br>• a swish and a thud for each morning, the counter and each year card<br>• three alarm clocks and the click as each one is stopped<br>• the blanket, the newspaper, the manual's pages, the gift box's lid<br>• the coffee machine, the mug<br>• the porch camera's click and chime; footsteps in the snow on the footage; the digital zoom; a deep hit on "It was Tom"<br>• his boots crunching out to his car; a glint on the heart |
| Master | `tools/mix_snow.py`: ambience automated from what each shot shows; music and busy effects ducked under the voice (deeper under the hook, the alarms, the reveal and the last line); then the gain set in numpy with a soft ceiling and a linear loudnorm pass, so the silences stay silent. −14 LUFS integrated, −2 dBTP |

## Upload text

**Title:** Someone draws a heart on my car every winter morning… ❄️❤️ #shorts

**Description:**
For 30 years, someone has drawn a heart in the frost on my car window. Every single winter morning. I tried everything to catch them… then our son put a camera on the porch. ❄️❤️
An animated short story. Tag someone who'd wake up at 5 AM for you.
#shorts #lovestory #storytime #animation #marriage #oldcouple #truelove #winter #wholesome #shortfilm #emotional

**Pinned comment:** "Look at the path from the porch to her car… it's shovelled clean in every single shot. Zero footprints, for 30 years 👀❄️ And who put the blanket on her the night she fell asleep at 4? 🥹 Who would wake up at 5 AM for you? ❤️"

**Other title ideas:**
- "She tried for 30 years to catch who draws the heart on her car. Then the porch camera caught him ❄️ #shorts"
- "Her 'boring, practical' husband had a secret for 30 winters… ❤️ #shorts"
