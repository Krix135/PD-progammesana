# The Last Bus 🚌

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **80.7 s**. One video, no parts.
- **Story:** For seven months, Sam took the last bus home, the 11:40. Every night the same girl got on at the library: third row, window seat, always a book. He sat two rows back for 212 nights and never said a word. But he noticed things: the tiny stars she drew on the fogged-up window, the goodnight she always said to the driver.
- **The last night:** He gets a job in another city. Tomorrow he'll be gone. So he writes her a note: *"Hi. I'm the guy two rows back. I've wanted to say hello for seven months."* It takes him eleven tries.
- **The twist:** Her stop is next. His hands are shaking. He stands up… and **she turns round first**, presses a note into his hand and gets off. Hers says: *"Hi. I'm the girl in the third row. I've wanted to say hello for seven months."* It's his note, almost word for word.
- **Payoff:**
  - The doors are closing. The driver looks up into his mirror: *"Well? Go on, son."* Sam jumps.
  - She's waiting under the streetlight: *"Took you long enough."*
  - Hers took twelve tries. Turns out the driver told her he was moving (a wink in the mirror).
- **Last line:** *"I still moved. A year later… so did she. Now we take the last bus home… in the same row."* On the fogged window: two little people holding hands.
- **Hook:** *"I had ONE NIGHT left to tell her… 💌"*
  - The film opens on his shaking hands round a folded note: *"for the girl in the third row, window seat ☆"*.
  - Then the bus at night: her in the third row with a book, him two rows back with the note.
- **Holding to the end:** The film keeps three open questions:
  1. Will he give her the note?
  2. What does she think of him? (She never looks round… or does she?)
  3. He's leaving tomorrow: what happens next?

  The NIGHT counter rolls from #1 to **#212** at 0:14. Tonight starts at 0:24 with **1 NIGHT LEFT** and a TRY counter (to 11). The twist lands at 0:41 ("she turned around first") and the reveal at 0:51 (THE SAME NOTE). The jump and her answer keep it going to the end.
- **Narrator and voices:**
  - Sam (25) tells the story himself. Ellie reads her note and says one line. The driver says "Well? Go on, son."
  - All three are Kokoro voices (free, open source, made locally). They are AI voices.
    - Sam: a blend of `am_fenrir` (60%) and `am_puck` (40%), soft and a little shy.
    - Ellie: `af_bella`.
    - The driver: `bm_george` (British English), older and warm.
  - In the mix, the two notes are read with a little air round them, like a voice in your head. The driver's line has the bus's small metal room on it.
- **Style:** The same 2D look as *The Umbrella Girl*, *The Paper Planes*, *The First Date*, *The Lost Ring* and *The Snow Heart*. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** *"The Last Bus" · "Tag the person you'd write a note to 💌"*

## Voiceover

`[nar]`, `[her]` and `[drv]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [nar] [quietly] I had one night left to tell her...
> For seven months, I took the last bus home. The eleven forty.
> And every night, she got on at the library.
> Third row. Window seat. Always a book.
> I sat two rows back. Two hundred and twelve nights...
> and I never said a word.
> But I noticed things.
> She drew tiny stars on the foggy window.
> She always said goodnight to the driver.
> Then I got a job... in another city.
> Tomorrow, I'd be gone.
> So I wrote her a note.
> [reading] Hi. I'm the guy two rows back. I've wanted to say hello for seven months.
> It took me eleven tries.
> Her stop was next. My hands were shaking.
> I stood up...
> and she turned around first.
> She pressed a note into my hand... and got off.
> [her] [reading, shy] Hi. I'm the girl in the third row. I've wanted to say hello for seven months.
> [nar] It was my note. Almost word for word.
> The doors were closing.
> [drv] Well? Go on, son.
> [nar] So I jumped.
> She was waiting under the streetlight.
> [her] [teasing] Took you long enough.
> [nar] Hers took twelve tries.
> Turns out, the driver told her I was moving.
> I still moved. A year later... so did she.
> Now we take the last bus home... in the same row.

The voiceover is 213 words. Spoken, it runs from 0.2 s to 75.6 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 0.94 for Sam and 0.9 for Ellie and the driver. It also sets per-sentence pauses and speeds:

- a slow hook, with a held breath after *"tell her…"*;
- short, clipped *"Third row. Window seat. Always a book."*;
- both notes read slowly, with a beat after *"Hi."* and after *"…for seven months."*;
- a beat after *"I stood up…"* before *"and she turned around first."*;
- the last line slower, with *"in the same row."* given room.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it) and while the two notes are read (the notes are written on screen as they're read).

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–1.2 | **HOOK.** His hands round a folded note, shaking. On it: *"for the girl in the third row, window seat ☆"*. Text: *"I had ONE NIGHT"* · "THE LAST BUS" | "I had one night left…" |
| 2 | 1.2–2.4 | Inside the night bus: her in the third row with a book, him two rows back with the note in his hands 🔍 her book is upside down, and its title is HOW TO SAY HELLO. Text: *"…left to tell her… 💌"* | "…to tell her…" |
| 3 | 2.4–4.9 | The N7 night bus crossing the city in the rain, the two of them in its lit windows | "For seven months, I took the last bus home." |
| 4 | 4.9–6.4 | The timetable at the stop: the **11:40 PM LAST BUS** highlighted. **11:40 PM** | "The eleven forty." |
| 5 | 6.4–8.9 | The library stop in the rain: the doors hiss open and she walks to the bus in her mustard raincoat; Sam is in the window | "And every night, she got on at the library." |
| 6 | 8.9–9.8 | She sits in the third row and opens her book. **ROW 3** | "Third row." |
| 7 | 9.8–10.8 | Closer: the window seat, the glass fogged up | "Window seat." |
| 8 | 10.8–12.2 | Close on her, turning a page, smiling | "Always a book." |
| 9 | 12.2–13.6 | Over his shoulder from row 5: the back of her head two rows ahead. **ROW 5** | "I sat two rows back." |
| 10–13 | 13.6–15.4 | Four nights, cut fast: night 1; a snowy night; she draws a star on the glass; night 212, she's dozing. The **NIGHT #** counter rolls to **#212** | "Two hundred and twelve nights…" |
| 14 | 15.4–17.2 | Sam, close: he opens his mouth… and looks down | "…and I never said a word." |
| 15 | 17.2–18.6 | Ellie turns to the window 🔍 she's looking at his reflection, and she smiles and blushes | "But I noticed things." |
| 16 | 18.6–21.1 | The fogged window, close: her fingertip draws a star among the little stars | "She drew tiny stars on the foggy window." |
| 17 | 21.1–23.6 | The front of the bus: she waves goodnight to the driver and he smiles back. NEXT STOP: LIBRARY RD 🔍 | "She always said goodnight to the driver." |
| 18 | 23.6–24.9 | His phone: *Offer – Welcome aboard! Location: CHICAGO.* Accepted | "Then I got a job…" |
| 19 | 24.9–26.1 | His room, full of moving boxes | "…in another city." |
| 20 | 26.1–27.9 | The calendar: November, the 15th circled, MOVING DAY. **1 NIGHT LEFT** | "Tomorrow, I'd be gone." |
| 21 | 27.9–29.4 | Sam at his desk under the lamp, writing | "So I wrote her a note." |
| 22 | 29.4–34.7 | His note, written as he reads it: *"Hi. I'm the guy two rows back. I've wanted to say hello for seven months. I'm moving tomorrow. Coffee before I go? – Sam (row 5)"* | (reading) "Hi. I'm the guy two rows back…" |
| 23 | 34.7–36.7 | Balls of crumpled paper drop round his desk. The **TRY #** counter rolls to **#11** | "It took me eleven tries." |
| 24 | 36.7–38.1 | The dot-matrix sign: NEXT STOP: WILLOW LANE. Her finger presses the red STOP button: **STOP REQUESTED**, and the bell | "Her stop was next." |
| 25 | 38.1–39.6 | His hands round the note, shaking | "My hands were shaking." |
| 26 | 39.6–40.8 | He stands up into the aisle, the note in his hand | "I stood up…" |
| 27 | 40.8–42.7 | From behind him: she stands… and turns round first, holding out a note | "…and she turned around first." |
| 28 | 42.7–44.6 | Her hand presses a small folded note (*"row 5"*) into his open hand | "She pressed a note into my hand…" |
| 29 | 44.6–45.8 | Willow Lane: she steps off into the rain; Sam is in the doorway | "…and got off." |
| 30 | 45.8–51.4 | Her note, unfolded, written as she reads it: *"Hi. I'm the girl in the third row. I've wanted to say hello for seven months. I heard you're moving. Coffee before you go? – Ellie (row 3)"* 🔍 | (Ellie, reading) "Hi. I'm the girl in the third row…" |
| 31 | 51.4–54.6 | His note slides in beside hers, and a highlighter marks the lines that match. **THE SAME NOTE.** | "It was my note. Almost word for word." |
| 32 | 54.6–56.1 | From the street: the door light blinking, Sam in the doorway reading, Ellie on the pavement | "The doors were closing." |
| 33 | 56.1–57.1 | The driver's eyes in the mirror, eyebrows up | "Well?" *(driver)* |
| 34 | 57.1–58.9 | The driver turns round in his seat | "Go on, son." *(driver)* |
| 35 | 58.9–60.3 | Sam jumps from the closing doors and lands in a puddle; the bus pulls away | "So I jumped." |
| 36 | 60.3–62.4 | Under the streetlight in the rain: Ellie waiting, Sam walking up to her | "She was waiting under the streetlight." |
| 37 | 62.4–63.9 | Ellie, close, teasing | "Took you long enough." *(Ellie)* |
| 38 | 63.9–65.8 | Her room: Ellie at her desk among crumpled paper. **TRY #12** | "Hers took twelve tries." |
| 39 | 65.8–68.8 | The driver's eyes in the mirror… and a wink | "Turns out, the driver told her I was moving." |
| 40 | 68.8–70.1 | His room, empty 🔍 the corkboard keeps one thing, an N7 ticket, 23:40 | "I still moved." |
| 41 | 70.1–71.2 | **1 YEAR LATER.** A new city, the CORNER CAFE: Sam waits at a stop as a bus pulls in | "A year later…" |
| 42 | 71.2–72.6 | Ellie steps off with a suitcase and walks to him | "…so did she." |
| 43 | 72.6–74.6 | A red bus at night: the two of them side by side in the same row, her head tilted towards his, HOW TO SAY HELLO in her hands | "Now we take the last bus home…" |
| 44 | 74.6–76.3 | The fogged window: a fingertip draws two little people holding hands, and a heart | "…in the same row." |
| 45 | 76.3–80.7 | The bus drives off into the rainy night with the two of them in the window. **End card:** "The Last Bus" · "Tag the person you'd write a note to 💌" | — |

### Hidden clues (for the pinned comment and replies)

1. **Her book is upside down.** In the very first bus shot (the last night), she's holding her book upside down: she isn't reading at all. The title is HOW TO SAY HELLO.
2. **She was watching too.** On "But I noticed things", she turns to the window, looks at his reflection, and smiles.
3. **The goodnight.** She says goodnight to the driver every night. Her note says *"I heard you're moving."* Who told her?
4. **The stars.** The tiny stars on the window, the gold star clip in her hair and the stars on her note are all hers.
5. **Row 5 and row 3.** He signs his note "Sam (row 5)"; she signs hers "Ellie (row 3)". The little note she presses into his hand already says "row 5".
6. **The ticket.** When his room is empty, the corkboard keeps just one thing: an N7 ticket, 23:40.
7. **TRY #12.** He wrote eleven drafts. She wrote twelve.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above), EQ'd, compressed and limited in the mix. The two notes have a little air round them; the driver's line has the bus's small metal room on it |
| Ambience | Inside the bus: the engine's throb, the road and the rain on the roof (the rain closer at the window). On the street: rain, and the bus ticking over at the stop. In the two bedrooms: the rain outside, muffled, and the room's hush. All of it steps back under each line |
| Music | An original score (`tools/compose_bus.py` → FluidSynth → hall reverb), placed on the word cues. Its theme is a slow late-night tune on an electric piano over a soft bass and a shaker, like the rhythm of a bus at night. It is a question in D minor (D minor – B flat – F – C) while he says nothing, and an answer in F major (B flat – C – F) when she's waiting under the streetlight:<br>• hook: a celesta figure in D minor over a low D, swelling into the groove<br>• the bus: the theme on the electric piano; a glockenspiel ping on "eleven forty" and on each montage cut<br>• "never said a word": everything stops but one low note<br>• noticing: the answer, tender, on piano and harp; celesta for the stars; a chime for "goodnight"<br>• the job: the music thins to a cello and a pizzicato clock<br>• his note: the theme on the music box as it is read; eleven glockenspiel notes climbing with the TRY counter<br>• tonight: a low pedal, a heartbeat on the timpani, tremolo strings climbing as he stands… cut to silence; a harp glissando as she turns round first<br>• her note: **the same tune on the music box** (both notes say the same thing), then the full F major chord, timpani and cymbal on "It was my note"<br>• the doors: staccato pizzicato and a ticking hi-hat; a timpani roll under "Well? Go on, son"; a glissando and a crash for the jump<br>• the streetlight: the answer, the whole band; the twelfth note of the climb for TRY #12; a celesta wink<br>• after: the piano alone for "I still moved"; a harp for "a year later"; the theme comes home in F for the same row |
| SFX | Procedural (`tools/make_sfx_bus.py`: the bus inside and idling, the rain, the STOP button and its bell, paper crumpled and tossed, the phone buzzing, the door beeps, hiss and thunk, the bus going by and pulling away, footsteps on wet pavement, the landing in a puddle), plus the frost squeak, click and thud from *The Snow Heart*, the rustle, page, fabric and pen from *The First Date*, the paper unfold from *The Paper Planes*, the glint from *The Lost Ring*, and from *The Umbrella Girl* the whoosh, swish and boom (Part 1), the riser (Part 2) and the air brake and suitcase (Part 5) |
| Master | `tools/mix_bus.py`: ambience automated from where each shot is; music and busy effects ducked under the voice (further under the hook, the two notes, the reveal, the jump and the last line); then the gain set in numpy with a soft ceiling and a linear loudnorm pass, so the silences stay silent. −14 LUFS integrated, −2 dBTP |

## Upload text

**Title:** I had one night left to tell her… 🚌💌 #shorts

**Description:**
For seven months, I took the last bus home. Every night she sat two rows in front of me, and I never said a word. On my last night before moving away, I finally wrote her a note… but she turned around first. 🚌💌
An animated short story. Tag the person you'd write a note to.
#shorts #lovestory #storytime #animation #crush #romance #lastbus #shortfilm #wholesome #emotional

**Pinned comment:** "Go back to the first bus shot… her book is UPSIDE DOWN 👀📖 She was never reading. (Look at the title.) And she said goodnight to the driver every single night… guess who told her he was moving 😉🚌 Who would you write a note to? 💌"

**Other title ideas:**
- "212 nights on the same bus. I never said a word. Then she turned around first 🚌 #shorts"
- "I wrote her a note on my last night… she handed me hers first 💌 #shorts"
