# The Night Shift Notes 🌙

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **81.6 s**. One video, no parts.
- **Story:** Mia is a day nurse (7am–7pm). Theo is a night nurse (7pm–7am). They share locker 117: top shelf hers, bottom shelf his. They miss each other by twenty minutes every single day. It starts with a sticky note: *"Sorry, I borrowed your good pen. – Night guy"*. She writes back: *"Keep it. Also, bed six steals pudding. – Day girl"*.
- **A year of notes:** Notes, snacks, terrible jokes. He leaves her coffee, always still warm. She leaves him clementines with little faces. After the worst shift of her life she writes one word, *"Rough."*, and the next morning he has written back: *"You did everything right. Eat something. I'm proud of you."* She doesn't know his face, only his handwriting. Once she stays late to meet him, but a code is called, and by the time she gets back he's gone.
- **The twist:** 364 notes. Then one morning there is only one, and it says ***"Look up."*** He is standing right there with two coffees and a DAY SHIFT sticker on his badge. He swapped to her shift just to meet her.
- **Payoff:** *"Hi. I'm the night guy."* / *"You're taller than your handwriting."*
- **Last line:** *"Now we work the same shift… and we still leave notes. On our fridge."* The last shot of the fridge pushes in on the note at the top: "Look up."
- **Hook:** *"We shared a locker for a YEAR… but never met 🌙"*
  - The film opens on the inside of the locker door, covered in notes.
  - Then the split screen: the same locker by day (her) and by night (him), each reaching for a note.
- **Holding to the end:** The film keeps three open questions:
  1. Who is he? (We never see his face until 1:01.)
  2. Will they ever meet? (The one time she tries, a code is called.)
  3. Why is there only one note?

  The NOTE # counter rolls to 40 at 0:25 and to **#364** at 0:55. The last note is found at 0:57, "Look up." (NOTE #365) at 0:59, and the reveal lands at 1:01. The badge, the rota and his "Hi" keep it going to the end.
- **Narrator and voices:**
  - Mia (27) tells the story herself and reads her notes. Theo (29) reads his notes and says one line.
  - Both are Kokoro voices (free, open source, made locally). They are AI voices.
    - Mia: `af_heart`, warm and a little wry.
    - Theo: a blend of `am_michael` (55%) and `am_puck` (45%), soft and a little shy.
  - In the mix, the notes are read with a little air round them, like a voice in her head.
- **Style:** The same 2D look as *The Umbrella Girl*, *The Paper Planes*, *The First Date*, *The Lost Ring*, *The Snow Heart* and *The Last Bus*. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** *"The Night Shift Notes 🌙" · "Tag the person you'd leave notes for ☀️"*

## Voiceover

`[mia]` and `[theo]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [mia] [quietly] We shared a locker for a whole year... and never met.
> I work days. He works nights.
> We missed each other by twenty minutes. Every single day.
> Locker one-seventeen. Top shelf, mine. Bottom shelf, his.
> It started with a sticky note.
> [theo] [reading] Sorry, I borrowed your good pen. Night guy.
> [mia] So I wrote back.
> [reading] Keep it. Also, bed six steals pudding. Day girl.
> After that... it was every day.
> Notes. Snacks. Terrible jokes.
> He left me coffee. Still warm.
> I left him clementines with little faces.
> After the worst shift of my life, I wrote one word. Rough.
> The next morning...
> [theo] [reading, gentle] You did everything right. Eat something. I'm proud of you.
> [mia] I didn't know his face. Only his handwriting.
> Once, I stayed late to meet him. Then a code was called.
> By the time I got back... he was gone.
> Three hundred and sixty-four notes.
> Then, one morning, there was only one.
> [theo] [reading] Look up.
> [mia] He was standing right there. Two coffees.
> And a day shift badge.
> He'd swapped to my shift... just to meet me.
> [theo] [shy] Hi. I'm the night guy.
> [mia] [laughing] You're taller than your handwriting.
> Now we work the same shift...
> and we still leave notes. On our fridge.

The voiceover is 198 words. Spoken, it runs from 0.2 s to 77.3 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 0.99 for Mia and 0.93 for Theo. It also sets per-sentence pauses and speeds:

- a slow hook, with a held breath after *"…and never met."*;
- short, clipped *"Notes. Snacks. Terrible jokes."*;
- the notes read slower, *"I'm proud of you."* slowest of all;
- *"Rough."* on its own, with a beat after it;
- the longest pause of the film after *"Look up."*;
- *"…just to meet me."* and the last line given room.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it) and while the notes are read (the notes are written on screen as they're read).

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–1.8 | **HOOK.** The inside of a locker door covered in hundreds of sticky notes, blue and yellow 🔍 in the middle: "Look up." Text: *"We shared a locker"* · "THE NIGHT SHIFT NOTES" | "We shared a locker…" |
| 2 | 1.8–3.6 | Split screen: locker 117 by day, Mia reaching for a note; by night, Theo doing the same. Text: *"for a YEAR"* · *"…but never met 🌙"* | "…for a whole year… and never met." |
| 3 | 3.6–4.7 | The ward by day: Mia at the nurses' station, stethoscope on. **7AM – 7PM ☀️** | "I work days." |
| 4 | 4.7–6.1 | The ward at night, from behind: Theo at the desk by the monitor's glow. **7PM – 7AM 🌙** | "He works nights." |
| 5 | 6.1–9.7 | The locker room: Theo walks out through the STAFF ONLY door; the clock's hands spin twenty minutes on (**+20 MIN**), the window goes from night to morning, and Mia walks in | "We missed each other by twenty minutes. Every single day." |
| 6 | 9.7–11.3 | Locker 117 🔍 a sun and a moon on its name card. **LOCKER 117** | "Locker one-seventeen." |
| 7 | 11.3–14.1 | The door swings open: the top shelf lights up (**HERS ☀️**), then the bottom (**HIS 🌙**) | "Top shelf, mine. Bottom shelf, his." |
| 8 | 14.1–16.0 | On her shelf: a small blue sticky note | "It started with a sticky note." |
| 9 | 16.0–19.3 | His note, written as it's read: *"Sorry, I borrowed your good pen. – Night guy 🌙"* | (Theo, reading) "Sorry, I borrowed your good pen…" |
| 10 | 19.3–20.5 | Her hand writing back with the pen | "So I wrote back." |
| 11 | 20.5–24.5 | Her note: *"Keep it. Also, bed six steals pudding. – Day girl ☀️"*, with a pudding doodle | (Mia, reading) "Keep it…" |
| 12 | 24.5–26.8 | The door filling with notes. The **NOTE #** counter rolls to #40 | "After that… it was every day." |
| 13 | 26.8–27.5 | Her shelf: *"ha! good one"*, *"coffee?"* | "Notes." |
| 14 | 27.5–28.3 | His shelf: a granola bar, a pudding, *"for your break"* | "Snacks." |
| 15 | 28.3–29.8 | His joke: *"Why did the nurse bring a red pen? To draw blood."* Her reply slides in: *"0/10. (laughed)"* | "Terrible jokes." |
| 16 | 29.8–32.1 | A paper coffee cup on her shelf with a moon on it, steaming 🔍; her hand reaches for it | "He left me coffee. Still warm." |
| 17 | 32.1–34.9 | Three clementines with faces (a smile, a sleepy one, a wink) and *"vitamin C!"* | "I left him clementines with little faces." |
| 18 | 34.9–37.9 | Evening. Mia on the bench, her face in her hands 🔍 on the rota board behind her, a SHIFT SWAP REQUEST with a little moon | "After the worst shift of my life, I wrote one word." |
| 19 | 37.9–39.2 | *"Rough."* written hard, then torn off the pad | "Rough." |
| 20 | 39.2–40.5 | The next morning, the locker opens: a note, a coffee, and a clementine with a heart | "The next morning…" |
| 21 | 40.5–44.9 | His note: *"You did everything right. Eat something. I'm proud of you."* with a heart | (Theo, reading) "You did everything right…" |
| 22 | 44.9–46.2 | Mia holding the blue note to her chest, teary, smiling | "I didn't know his face." |
| 23 | 46.2–47.9 | Close on the door: only his notes, his handwriting | "Only his handwriting." |
| 24 | 47.9–50.0 | Evening. Mia waits on the bench, watching the clock. **7:12 PM** | "Once, I stayed late to meet him." |
| 25 | 50.0–51.6 | **CODE BLUE.** The red light sweeps the room and she runs out | "Then a code was called." |
| 26 | 51.6–54.4 | Night, 8:41. She comes back to an empty room 🔍 but on the bench, a coffee with a moon on it, still steaming | "By the time I got back… he was gone." |
| 27 | 54.4–56.8 | The door fills up. The counter rolls to **#364** | "Three hundred and sixty-four notes." |
| 28 | 56.8–59.3 | From inside the locker: the door opens, Mia looks in, and one note is lying on the shelf. **NOTE #364** | "Then, one morning, there was only one." |
| 29 | 59.3–60.2 | The note: ***"Look up."*** **NOTE #365** | (Theo, reading) "Look up." |
| 30 | 60.2–60.8 | Her eyes come up off the note | — |
| 31 | 60.8–62.4 | Over her shoulder: Theo, for the first time, leaning on locker 119 and smiling | "He was standing right there." |
| 32 | 62.4–63.5 | Closer: two coffees, a sun on one and a moon on the other | "Two coffees." |
| 33 | 63.5–65.2 | His badge: THEO K., RN · WARD 4B. A **DAY SHIFT** sticker slaps on | "And a day shift badge." |
| 34 | 65.2–66.8 | The rota: his magnet slides from NIGHTS into the slot under hers, and a heart appears | "He'd swapped to my shift…" |
| 35 | 66.8–68.4 | Mia, her hands over her mouth, eyes wet | "…just to meet me." |
| 36 | 68.4–70.8 | Theo, a hand on the back of his neck, blushing | "Hi. I'm the night guy." *(Theo)* |
| 37 | 70.8–72.9 | Mia laughing | "You're taller than your handwriting." |
| 38 | 72.9–74.8 | Sunrise at CITY GENERAL: the two of them walk in through the staff entrance, holding hands | "Now we work the same shift…" |
| 39 | 74.8–77.9 | Their fridge, covered in notes 🔍 a photo of the two of them that says "day 1"; the camera pushes in on the note at the top: "Look up." | "…and we still leave notes. On our fridge." |
| 40 | 77.9–81.6 | Locker 117 at night as the lights go down. **End card:** "The Night Shift Notes 🌙" · "Tag the person you'd leave notes for ☀️" | — |

### Hidden clues (for the pinned comment and replies)

1. **"Look up." was there from the start.** In the very first shot, in the middle of the 364 notes on the door, one blue note already says "Look up."
2. **The coffee is always still warm.** He waited until the very last minute before he left, every day.
3. **The night of the code.** When she gets back to the empty room, there is a coffee on the bench, still steaming. He was there.
4. **The swap request.** From her worst shift on, a SHIFT SWAP REQUEST with a little moon on it is pinned to the corner of the rota board. He'd been planning it for months.
5. **Sun and moon.** Locker 117's name card has a sun and a moon from the very first shot. His cup has a moon; the two he brings at the end have a sun and a moon. She wears a sun pin, he wears a moon pin.
6. **Day 1.** The photo on their fridge says "day 1": the morning he looked up.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above), EQ'd, compressed and limited in the mix. The notes read aloud have a little air round them, like a voice in her head |
| Ambience | The locker room: the strip lights' hum and the air vents, with the ward murmuring through the wall by day (the hum stronger at night). The ward by day: people talking, two monitors, a trolley; by night: the vents and one slow monitor. Inside the locker: the room, muffled. Outside: birds. Their kitchen: the fridge humming and birds through the window. All of it steps back under each line |
| Music | An original score (`tools/compose_night.py` → FluidSynth → hall reverb), placed on the word cues. Its theme is a warm, slightly shy tune in G major. It is asked on the music box (G – E minor – C – D, ending open on D) while they only know each other's handwriting, and answered (C – D – G) when he is standing right there. Day is the music box, celesta and pizzicato; night is low piano and cello:<br>• hook: the theme's first bar on the celesta over a low G; a bright chime on "a whole year", a low E minor for "never met"<br>• days and nights: a glockenspiel G major for days, the cello and the piano's low E minor for nights<br>• twenty minutes: a pizzicato clock ticking, a harp sweep as the hands spin<br>• locker 117: the theme on the music box over pizzicato bass, piano and a shaker; a high ping for HERS, a low one for HIS<br>• the notes: the theme, soft, under each note as it is read<br>• a year: the groove opens up with strings; pings on Notes / Snacks / Jokes and a little "ba-dum" after the joke; a warm chord for "still warm"; a pizzicato skip for the clementines<br>• "Rough.": everything stops but a low cello and one piano note<br>• the next morning: a harp, then the answer on the piano, tender, under "I'm proud of you"<br>• the late night: a clock ticking; the code: staccato tremolo strings and timpani; then one sad chord for "he was gone"<br>• 364: the theme climbing on the glockenspiel with the counter, the strings swelling… a hush, tremolo, the celesta asking<br>• "Look up.": near silence, one music-box note<br>• the reveal: G major, everything (piano, strings, timpani, cymbal), with the answer on the strings and music box; a ping for the DAY SHIFT sticker, a harp for the rota, a pizzicato button after "taller than your handwriting"<br>• after: the theme comes home in G for the same shift and the fridge, closing on a held G |
| SFX | Procedural (`tools/make_sfx_night.py`: the locker room's hum, the ward by day and night, the fridge, the locker's latch and hinge and its clang, the swing door, trainers squeaking on lino, a monitor beep, the code alarm, a paper cup, a sticky note pressed on, the sticker slap, the rota's magnet clicking and sliding, a granola wrapper, the clock spinning, the lights switching off). Also used: the peel, pat, pen, page, rustle, fabric, footsteps and room tone from *The First Date*; the thud and clock tick from *The Snow Heart*; the glint from *The Lost Ring*; the automatic doors from *The Last Bus*; and from *The Umbrella Girl* the whoosh, swish and boom (Part 1), the riser and heartbeat (Part 2) and the birds (Part 5) |
| Master | `tools/mix_night.py`: ambience automated from where each shot is and the time of day; music and busy effects ducked under the voice (further under the hook, the notes, the code, "Look up.", the reveal, the swap, "Hi" and the last line); then the gain set in numpy with a soft ceiling and a linear loudnorm pass, so the silences stay silent. −14 LUFS integrated, −2 dBTP |

## Upload text

**Title:** We shared a locker for a year but never met… 🌙 #shorts

**Description:**
A day-shift nurse and a night-shift nurse shared locker 117 for a whole year and never met. They left each other notes, snacks and terrible jokes… until the last note said "Look up." ☀️🌙
An animated short story. Tag the person you'd leave notes for.
#shorts #lovestory #storytime #animation #nurse #nightshift #romance #shortfilm #wholesome #emotional

**Pinned comment:** "Pause the very first shot… "Look up." is ALREADY on the door, right in the middle of all the notes 👀 And the night of the code, when she came back to the empty room, there was a warm coffee waiting on the bench ☕🌙 He never missed a day. Who would you leave notes for? 💌"

**Other title ideas:**
- "364 notes from a nurse I'd never met. The last one said "Look up." 🌙 #shorts"
- "He worked nights. I worked days. For a year we only had notes ☀️🌙 #shorts"
