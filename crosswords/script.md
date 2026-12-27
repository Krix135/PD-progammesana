# The Crosswords ✏️

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **83.8 s**. One video, no parts.
- **Story:**
  - Every morning, for forty-six years, Arthur does the newspaper crossword and gets stuck on the last word. Nell sits down and finishes it.
  - After he's gone, she finds a box in his desk: 365 crosswords he made for her, one for each day of the next year. In every one, the answers are a message.
- **The twist:** the last one says ***Never. Stuck. Sweetheart.*** And on the back: *"I just wanted you to sit with me."*
- **The line to remember:** *"For a whole year, I had breakfast with my husband."*
- **Payoff:** this morning Nell can do the whole crossword on her own. She leaves one word. *"Poppy? I'm stuck on the last one."*
- **Hook:** *"After he died, I found a BOX of CROSSWORDS for me"*
  - The box is there in the first frame, with her name on it. The brief's hook, almost word for word.
  - *"And the last one… gave away his secret."* opens the question the rest of the film answers.
- **Holding to the end:**
  - The secret is promised at 0:05 and told at 1:03.
  - In between, there's a new message every few seconds, filled in letter by letter, so you can solve along.
  - The words he "couldn't get" are shown at 0:18 and pay off at 1:09. Poppy turns the tears into a smile at 1:17.
  - The film ends with a box lid, and starts with the box, so the loop closes.
- **Narrator and voices:**
  - Nell tells the story. Arthur and Poppy speak their own lines.
  - All three are Kokoro voices (free, open source, made locally). They are AI voices.
    - Nell: `bf_isabella` (55%), `bf_emma` (25%) and `af_heart` (20%).
    - Arthur: `bm_george` (60%) and `bm_lewis` (40%).
    - Poppy: `af_sky` (60%) and `af_bella` (40%).
- **Style:** the same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** Poppy in his chair, writing the last word. *"The Crosswords" · "He was never stuck. ✏️" · "Who would YOU get stuck for? 👇"*

## Voiceover

`[nell]`, `[arthur]` and `[poppy]` switch the voice and are not spoken.

> [nell] After he died, I found a box of crosswords he made for me.
> One for every day of the next year.
> And the last one... gave away his secret.
> Every morning, for forty-six years, Arthur did the crossword.
> And every morning...
> [arthur] Sweetheart? I'm stuck on the last one.
> [nell] So I'd sit down, and I'd finish it.
> [arthur] What would I do without you?
> [nell] His last autumn, he was always at his desk.
> [arthur] Just writing letters.
> [nell] Then came winter. And an empty chair.
> I still made two cups of tea.
> Until I opened his desk.
> For Nell. One a day.
> Three hundred and sixty-five crosswords. All by hand.
> So I did the first one.
> Good. Morning. Gorgeous.
> The answers were a message. To me!
> Take your umbrella. And it rained!
> Eat the cake. It was my birthday.
> Wear the red dress. Dance around the kitchen. So I did.
> For a whole year, I had breakfast with my husband.
> Then, the last one.
> Never. Stuck. Sweetheart.
> [arthur] I just wanted you to sit with me.
> [nell] This morning, I did the whole crossword. Except for one word.
> Poppy? I'm stuck on the last one.
> [poppy] That's easy, Grandma! Move over!

The voiceover is 194 words. Spoken, it runs from 0.17 s to 79.4 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices, the speeds (1.11 for Nell, 1.05 for Arthur, 1.13 for Poppy) and a pause or speed for the lines that need one. *"Never. Stuck. Sweetheart."* and *"I just wanted you to sit with me."* are the slowest lines in the film, and the longest pause comes after them.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot, and every letter she writes.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook; the big text carries it.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–8.8 | **HOOK.** A box, *For Nell, one a day*. The lid comes off. A year of crosswords flies past, **365 DAYS 📅**. The last one, *Day 365*, with its clues 🔍. Nell, in tears. **HIS SECRET 🤫** | "After he died, I found a box of crosswords he made for me. One for every day of the next year. And the last one… gave away his secret." |
| 2 | 8.8–11.1 | Breakfast in **1979**, **2001** and **TODAY**: the same table, the same two mugs 🔍. **46 YEARS ❤️** | "Every morning, for forty-six years…" |
| 3 | 11.1–12.8 | Arthur, pen in hand | "…Arthur did the crossword." |
| 4 | 12.8–14.3 | The newspaper, full but for one word: *Nil, in tennis (4)* 🔍 | "And every morning…" |
| 5 | 14.3–17.5 | A hand on his chin, and then a little smile 🔍. **STUCK? 🤔** | (Arthur) "Sweetheart? I'm stuck on the last one." |
| 6 | 17.5–19.9 | Her hand writes the last word in **1979**, **2001** and **2025** 🔍 | "So I'd sit down, and I'd finish it." |
| 7 | 19.9–22.1 | The two of them | (Arthur) "What would I do without you?" |
| 8 | 22.1–24.7 | The study, in autumn. Look at the papers 🔍 | "His last autumn, he was always at his desk." |
| 9 | 24.7–26.6 | Caught. **LETTERS? ✍️** | (Arthur) "Just writing letters." |
| 10 | 26.6–28.2 | Snow in the garden | "Then came winter." |
| 11 | 28.2–30.0 | His cardigan on his chair, with the pens still in the pocket | "And an empty chair." |
| 12 | 30.0–32.3 | She pushes his mug to his place | "I still made two cups of tea." |
| 13 | 32.3–34.1 | The drawer opens. There's a box in it | "Until I opened his desk." |
| 14 | 34.1–36.4 | The label | "For Nell. One a day." |
| 15 | 36.4–38.8 | Day 1, and then all of them. **365 ✏️** | "Three hundred and sixty-five crosswords." |
| 16 | 38.8–40.3 | Nell with the first one. **BY HAND 🥹** | "All by hand." |
| 17 | 40.3–41.9 | Breakfast, next to his chair | "So I did the first one." |
| 18 | 41.9–45.4 | *Day 1*, letter by letter. The clue for GORGEOUS is *You* 🔍 | "Good. Morning. Gorgeous." |
| 19 | 45.4–47.0 | The three words light up. **A MESSAGE 💌** | "The answers were a message." |
| 20 | 47.0–48.2 | **GORGEOUS?! 🥰** | "To me!" |
| 21 | 48.2–49.5 | *Day 72.* The clue: *It's April, love* | "Take your umbrella." |
| 22 | 49.5–50.9 | Everybody is soaked but her. **HE KNEW ☔** | "And it rained!" |
| 23 | 50.9–52.0 | *Day 140* | "Eat the cake." |
| 24 | 52.0–53.6 | Cake, a fork, and Poppy 🔍. **MY BIRTHDAY 🎂** | "It was my birthday." |
| 25 | 53.6–55.0 | *Day 265.* The clue: *Back of the wardrobe* | "Wear the red dress." |
| 26 | 55.0–56.9 | *Day 266.* The clue for KITCHEN: *Best floor in town* | "Dance around the kitchen." |
| 27 | 56.9–58.1 | The red dress, and slippers. **SO I DID 💃** | "So I did." |
| 28 | 58.1–61.3 | Day 2 to **DAY 364**: spring, summer, autumn, snow. And there he is, next to her | "For a whole year, I had breakfast with my husband." |
| 29 | 61.3–63.1 | One card left in the box | "Then, the last one." |
| 30 | 63.1–67.2 | *Day 365*, letter by letter. The clue for STUCK: *What I said I was*. Then her face | "Never. Stuck. Sweetheart." |
| 31 | 67.2–69.4 | The card turns over, and there's his handwriting | (Arthur) "I just wanted you to sit with me." |
| 32 | 69.4–70.8 | Three clippings, 1979, 2001, 2025: **SIT · HERE · LOVE** | – |
| 33 | 70.8–73.1 | Spring again | "This morning, I did the whole crossword." |
| 34 | 73.1–74.7 | One word left: *S _ _* 🔍. **ONE WORD 😏** | "Except for one word." |
| 35 | 74.7–77.2 | The same picture as shot 5 🔍. **STUCK? 😏** | "Poppy? I'm stuck on the last one." |
| 36 | 77.2–79.9 | Poppy. **MOVE OVER! 😂** | (Poppy) "That's easy, Grandma! Move over!" |
| 37 | 79.9–83.8 | **END CARD.** Poppy in his chair, in his cardigan 🔍, writing the last word. *"The Crosswords" · "He was never stuck. ✏️" · "Who would YOU get stuck for? 👇"* | – |

### Hidden clues (for the pinned comment and replies)

1. **The three words he "couldn't get".** Pause between 0:18 and 0:20: SIT in 1979, HERE in 2001, LOVE in 2025. *Sit here, love.*
2. **"Just writing letters."** He was. Look at the papers on his desk at 0:23: they're crosswords.
3. **He's not even a good liar.** The clue he's stuck on at 0:13 is *Nil, in tennis*. It's LOVE.
4. **The secret is in the hook.** The clues on the last card are there at 0:06: *Not once. What I said I was. You.*
5. **The clue for SWEETHEART and for GORGEOUS** is the same: *You*.
6. **The word she leaves for Poppy** at 1:14 starts with S and has three letters. It's SIT, the first word he ever left for her.
7. **The same picture twice.** Nell gets stuck at 1:14 exactly the way he did at 0:14.
8. **Two mugs, A and N.** Forty-six years, the same two. At the end, Poppy has the A, his chair and his cardigan.
9. **The puzzles are real.** Every crossword in the film works. Try them.
10. **Listen to it.** The cello never plays the last note of the tune; the little bells do. Until *"Sweetheart."*

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hook sits a little hotter |
| Ambience | The kitchen with birds outside; the same kitchen with the winter wind; his study and its clock; rain on an umbrella |
| Music | An original score (`tools/compose_crosswords.py` → FluidSynth → hall reverb), placed on the word cues.<br>• **a tune for two: Arthur (a cello) plays all of it but the last note, and Nell (a celesta) plays that**<br>• in the winter the cello stops, and her note comes on its own<br>• the red dress gets a waltz<br>• on *"Sweetheart"* the cello plays the last note itself<br>• the end: Nell leaves the last note out, and a glockenspiel, Poppy, puts it in |
| SFX | Procedural (`tools/make_sfx_crosswords.py`): **one pencil scratch for every letter she writes**, cards, the lid of the box, tea, a chair. The rest are reused from the earlier films (listed in `README.md`) |
| Master | `tools/mix_crosswords.py`: ambience automated from where each shot is; music and busy effects ducked under the voice; then a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures @LUFS@ LUFS, @TP@ dBTP) |

## Upload text

**Title:** After he died, I found a box of crosswords he made for me… ✏️ #shorts

**Description:**
For 46 years, he got stuck on the last word of the crossword, and I finished it. Then I found the box in his desk. 365 crosswords. One for every day without him. ✏️❤️
An animated short story. Who would YOU get stuck for? 👇
Voices are AI-generated (Kokoro text-to-speech).
#shorts #storytime #lovestory #animation #plottwist #shortfilm #emotional #crossword #truelove #oldcouple

**Pinned comment:** "Pause between 0:18 and 0:20 👀 Read the three words he was \"stuck\" on, one after the other ❤️ And look at what's on his desk when he says he's \"just writing letters\"… Who would YOU get stuck for? 👇"
