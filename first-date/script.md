# The First Date 💐

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **103.0 s**. One video, no parts.
- **Story:** Every morning at ten, an old man named Henry puts on his best suit, buys one yellow rose and walks to the bench by the lake. He asks the woman sitting there, Ellie, out on a first date, and she says yes. He has done this 1,200 times.
- **Why:**
  - Ellie has dementia. They've been married fifty-five years, and by tonight she won't remember him.
  - So he stopped trying to make her remember, and started making her fall in love with him again, every single morning.
  - He writes every date down in a notebook.
- **The turn:** On date #1,201 she says no: *"I'm sorry… I'm waiting for someone. My husband. He comes every morning at ten… with a yellow rose. I can't remember his face… but I know he'll come."* He asks if he may wait with her.
- **Payoff:** She looks at the rose, then at him, and the grey day turns gold: *"You're late, Henry."* / *"I'm here now, love."* Just for a moment, she remembered.
- **Last line:** *"Tomorrow is date twelve hundred and two. He's already bought the rose."*
- **Hook:** *"My grandpa has been on 1,200 first dates… with the same woman 😳"*
  - Four seasons and four first dates are cut on the beat, all on the same bench with the same rose.
  - A DATE counter jumps #1 → #212 → #540 → #1,200.
- **Holding to the end:** The film keeps three open questions:
  1. How can it be a first date every time?
  2. What happens when she says no?
  3. Will she remember him?

  The red **DATE #1,201** stamp, with the music cutting out, tells the viewer that the date that breaks the pattern has come. The last answer, "You're late, Henry", lands at 1:25.
- **Narrators:**
  - Lily, their granddaughter, tells the story.
  - Henry and Ellie speak their own lines, aged in the mix.
  - All three are Kokoro voices (free, open source, made locally): `af_bella` for Lily, `bm_george` for Henry and `bf_emma` for Ellie. They are AI voices.
- **Style:** The same 2D look as *The Umbrella Girl* and *The Paper Planes*. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** *"The First Date" · "Send this to someone you'd ask out 1,200 times 💛"*

## Voiceover

`[lily]`, `[henry]` and `[ellie]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [lily] [quietly] My grandpa has been on twelve hundred first dates...
> with the same woman.
> Every morning at ten, he puts on his best suit, buys one yellow rose... and walks to the bench by the lake.
> [henry] Excuse me. Is this seat taken?
> [ellie] [playful] It is now.
> [henry] Would you... go on a date with me?
> [ellie] I don't usually do this... but yes.
> [lily] So how can it be a first date... every time?
> Because by tonight... she won't remember him.
> They've been married fifty-five years. First she forgot her keys... then our names... then him.
> So Grandpa stopped trying to make her remember... and started making her fall in love. Every single morning.
> He writes down every date.
> [henry] Date one. She said yes.
> Date nine hundred and seven. She held my hand.
> [lily] Until date twelve hundred and one.
> [henry] Excuse me. Is this seat taken?
> [ellie] I'm sorry... I'm waiting for someone.
> [henry] [softly] Who?
> [ellie] My husband. He comes every morning at ten... with a yellow rose.
> I can't remember his face... but I know he'll come.
> [henry] [shaky] Then... may I wait with you?
> [lily] She looked at the rose... then at him.
> [ellie] [softly] You're late, Henry.
> [henry] [crying, smiling] I'm here now, love.
> [lily] Just for a moment... she remembered.
> Tomorrow is date twelve hundred and two. He's already bought the rose.

The voiceover is 208 words. Spoken, it runs from 0.3 s to 97.3 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and their accents: Henry and Ellie are British (`en-gb`) through the new per-speaker `langs` map in `tts_kokoro.py`. The speeds are 0.95 for Lily and 0.9 for Henry and Ellie. It also sets per-sentence pauses and speeds:

- a slow hook with a held breath after *"…with the same woman."*;
- a slow, falling *"she won't remember him"*, then *"then him."* left hanging;
- 1.0 s of silence after *"Until date twelve hundred and one."*;
- 1.5 s after *"but I know he'll come."*, which is where his tear falls;
- 1.3 s after *"may I wait with you?"*, while he sits down beside her;
- slow, quiet delivery for *"You're late, Henry."* and *"I'm here now, love."*

In the mix, Henry's and Ellie's lines are aged: a little lower, a slow tremor and a softer top end. Henry's last two lines get a deeper tremor, because he is crying.

As in *The Umbrella Girl*, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it) and over the notebook pages, so the handwriting is read once.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1–4 | 0.0–3.5 | **HOOK.** Four first dates cut on the beat, all on the same bench by the lake with the same yellow rose: summer, winter (coat, hat and snow), autumn (falling leaves) and spring (blossom). Henry offers the rose each time and Ellie lights up. A DATE counter stamps **#1 → #212 → #540** and rolls to **#1,200**. Text: *"My grandpa has been on"* · ***"1,200 FIRST DATES"*** · "THE FIRST DATE" 🔍 the bench has "H + E 1971" carved by his shoulder | "My grandpa has been on twelve hundred first dates…" |
| 5 | 3.5–5.3 | Close on Ellie, eyes closed, smelling the rose; she opens them, smiling. Text: *"…with the SAME woman 😳"* | "…with the same woman." |
| 6 | 5.3–6.7 | An old wristwatch ticks 9:59:5x… to **10:00** | "Every morning at ten," |
| 7 | 6.7–8.2 | The hall mirror: Henry straightens his tie, then smiles. 🔍 In the mirror's frame: their 1971 wedding photo and a note in his writing, *"Bench by the lake. 10 o'clock. Yellow rose."* | "he puts on his best suit," |
| 8 | 8.2–9.9 | The florist's hand passes one yellow rose to his | "buys one yellow rose…" |
| 9 | 9.9–12.1 | The lake. He walks down the path toward the bench, where a woman is sitting | "and walks to the bench by the lake." |
| 10–11 | 12.1–15.7 | **The first date (#1,200).** He stands by the bench, hands behind his back, and asks | "Excuse me. Is this seat taken?" *(Henry)* |
| 12 | 15.7–17.3 | Ellie pats the bench beside her | "It is now." *(Ellie)* |
| 13–14 | 17.3–20.9 | Sitting now; he holds out the rose | "Would you… go on a date with me?" *(Henry)* |
| 15 | 20.9–22.8 | She looks down shyly, then up, blushing | "I don't usually do this…" *(Ellie)* |
| 16 | 22.8–24.5 | Close: his hand gives the rose and hers takes it | "…but yes." *(Ellie)* |
| 17 | 24.5–27.6 | A time-lapse over the lake: the sun sinks, the day goes gold, then dusk, and the lamp comes on. The two of them still sit together | "So how can it be a first date… every time?" |
| 18–19 | 27.6–31.2 | Evening. Ellie alone in her armchair by a lamp. The rose is in a glass on the side table and she looks at it, lost. 🔍 The wedding photo hangs on her wall | "Because by tonight… she won't remember him." |
| 20 | 31.2–33.5 | Their wedding photo, June 1971 🔍 her bouquet is yellow roses | "They've been married fifty-five years." |
| 21 | 33.5–35.2 | The fridge door: *"KEYS are in the blue bowl by the door"* | "First she forgot her keys…" |
| 22 | 35.2–36.5 | Down the door: photos labelled *"LILY - granddaughter"* and *"DAVID - your son"* | "…then our names…" |
| 23 | 36.5–38.0 | A photo of Henry: *"HENRY - your husband ♥"* | "…then him." |
| 24 | 38.0–40.7 | His hand takes his own photo down off the fridge | "So Grandpa stopped trying to make her remember…" |
| 25 | 40.7–42.8 | Spring on the bench: she smells the rose and smiles at him | "…and started making her fall in love." |
| 26–28 | 42.8–44.5 | Three seasons, one per beat (winter, autumn, summer). The counter races from DATE #2 to #1,200 | "Every single morning." |
| 29 | 44.5–46.4 | Lamplight. His old hand writes in a notebook: *"Date 1,200. She said my suit was very smart."* | "He writes down every date." |
| 30 | 46.4–49.4 | The first page: *"Date 1. She said yes."* with a pressed yellow rose | "Date one. She said yes." *(Henry)* |
| 31 | 49.4–52.2 | Pages flip: 43, 212 🔍, 388, 560… to *"Date 907. She held my hand ♥"* | "Date nine hundred and seven." *(Henry)* |
| 32 | 52.2–54.4 | Close on the bench: her hand slides into his and squeezes | "She held my hand." *(Henry)* |
| 33 | 54.4–57.4 | **DATE #1,201** (red). The music stops. A grey, windy day; he walks down the same path with the same rose | "Until date twelve hundred and one." |
| 34–35 | 57.4–61.0 | The same question, the same smile from him; she barely looks up | "Excuse me. Is this seat taken?" *(Henry)* |
| 36–37 | 61.0–64.8 | Close on Ellie, polite; she looks away down the path | "I'm sorry… I'm waiting for someone." *(Ellie)* |
| 38 | 64.8–66.3 | Henry; his smile falls | "Who?" *(Henry)* |
| 39 | 66.3–67.8 | Ellie, smiling, almost shy | "My husband." *(Ellie)* |
| 40 | 67.8–70.1 | Henry, close; his eyes fill | "He comes every morning at ten…" *(Ellie)* |
| 41 | 70.1–72.1 | The yellow rose, trembling in his hand | "…with a yellow rose." *(Ellie)* |
| 42 | 72.1–74.2 | Her hands in her lap; her wedding ring glints | "I can't remember his face…" *(Ellie)* |
| 43 | 74.2–76.0 | Ellie, sure of it, looking down the path | "…but I know he'll come." *(Ellie)* |
| 44 | 76.0–77.2 | Silence. Henry, closer still: a tear runs down his cheek | — |
| 45 | 77.2–80.3 | He swallows and smiles | "Then… may I wait with you?" *(Henry)* |
| 46 | 80.3–81.2 | Wide: he sits beside her on the bench, rose in hand; the bench creaks | — |
| 47 | 81.2–82.9 | She looks at the rose… and the grey starts to warm | "She looked at the rose…" |
| 48 | 82.9–84.8 | …then up at him. Her eyes widen and fill | "…then at him." |
| 49 | 84.8–87.3 | **THE PAYOFF.** Gold light floods the lake; she smiles through tears | "You're late, Henry." *(Ellie)* |
| 50 | 87.3–90.2 | Henry, crying and smiling | "I'm here now, love." *(Henry)* |
| 51 | 90.2–91.6 | Golden close-up: her hand on his | "Just for a moment…" |
| 52 | 91.6–93.4 | Wide over the golden lake: she leans her head on his shoulder | "…she remembered." |
| 53 | 93.4–95.9 | The notebook: *"Date 1,201. She remembered."*, the ink smudged by a tear. The page turns to a blank one: *"Date 1,202"* (counter **DATE #1,202**) | "Tomorrow is date twelve hundred and two." |
| 54 | 95.9–103.0 | Night. His windowsill: the notebook, his watch, and a new yellow rose in a glass; his suit hangs ready. **End card:** "The First Date" · "Send this to someone you'd ask out 1,200 times 💛" | "He's already bought the rose." |

### Hidden clues (for the pinned comment and replies)

1. **The plan was on his mirror all along.** Pause at 0:07. The note tucked in the hall mirror's frame, in his handwriting, says *"Bench by the lake. 10 o'clock. Yellow rose."* It's exactly what she is waiting for on date #1,201.
2. **The yellow roses were always theirs.** In the 1971 wedding photo (on his mirror, on her wall and at 0:31), her bouquet is yellow roses. That's why a yellow rose is the one thing she remembers.
3. **It's carved in the bench.** "H + E 1971" is carved into the bench by his shoulder in every park shot.
4. **Date 212.** In the notebook flip-through: *"Rain. She shared her umbrella."*
5. **She knows him without knowing it.** On the grey day she looks down the path for her husband with his yellow rose, while he stands right beside her holding one.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro `af_bella` (Lily), `bm_george` (Henry) and `bf_emma` (Ellie), EQ'd and compressed in the mix. Henry's and Ellie's lines are aged (a little lower, a slow tremor, a softer top), with a deeper tremor on his crying lines |
| Outside | The lake lapping and birds in the park; on the grey day the birds go quiet and a cold wind comes in, and they return as the light turns gold. A quiet room tone indoors and crickets at night. All of it is quieter on the close-ups |
| Music | An original score (`tools/compose_date.py` → FluidSynth → hall reverb), placed on the word cues. Its theme is a slow ballad in D major, whose first phrase rises F# A D like a question waiting for an answer:<br>• hook: celesta and music-box arpeggios under the montage, then a harp glissando and a warm D major chord on "…with the same woman"<br>• routine: pizzicato and piano; a celesta "ding" as the watch reaches 10:00; a walking bass down the path<br>• the date: the theme on piano with soft strings; it holds its breath on "Would you…" and blooms (harp, strings) on "but yes"<br>• why: the strings rise through the time-lapse, then turn minor on "she won't remember him"; the music box for the wedding photo; low, bare chords at the fridge; a lift to D major on "fall in love" and a crescendo under "Every single morning"<br>• notebook: the theme on piano and celesta, with strings on "She held my hand"<br>• 1,201: everything stops with a deep hit. Then a low drone and single piano notes in B minor; silence on "Who?"; the theme's first notes on solo piano for "My husband"; G major on "but I know he'll come"; strings rising under "She looked at the rose… then at him", holding their breath on "You're late, Henry"… and landing on D major with timpani and harp as he answers<br>• ending: the theme on strings for "Just for a moment, she remembered", then the music box again for tomorrow, closing on a quiet D |
| SFX | All procedural (`tools/make_sfx_date.py`, plus a few sounds from *The Umbrella Girl* and *The Paper Planes*):<br>• whooshes between the hook's dates and a thud for each DATE stamp<br>• the watch ticking to 10:00 and his tie<br>• the florist's paper<br>• gravel steps down the path<br>• her hand patting the bench<br>• the rose taken<br>• the photo coming off the fridge<br>• the pen and the notebook's pages<br>• a deep hit under the red DATE #1,201<br>• the bench creaking as he sits beside her |
| Master | `tools/mix_date.py`: ambience automated from what each shot shows; music and busy effects ducked under the voice; then the gain set in numpy with a soft ceiling and a linear loudnorm pass, so the silences stay silent. −14 LUFS integrated, −1.5 dBTP |

## Upload text

**Title:** My grandpa has been on 1,200 first dates… with the same woman 💐 #shorts

**Description:**
Every morning at ten, he puts on his best suit, buys one yellow rose and asks the same woman on a first date. She always says yes. Then came date #1,201… 💛
An animated short story. Send it to someone you'd ask out 1,200 times.
#shorts #lovestory #storytime #animation #dementia #alzheimers #oldcouple #truelove #grandparents #wholesome #shortfilm

**Pinned comment:** "Pause at 0:07 and read the note on his mirror 👀 'Bench by the lake. 10 o'clock. Yellow rose.' And look at her bouquet in the wedding photo… it's yellow roses 💐 That's why it's the one thing she never forgot. Who would you ask out 1,200 times? 💛"

**Other title ideas:**
- "She forgets him every night. So every morning he asks her out again 💐 #shorts"
- "Date #1,201 was different… 😭💛 #shorts"
