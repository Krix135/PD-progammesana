# The Broken Cookies 🍪

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **78.1 s**. One video, no parts.
- **Story:**
  - A rainy Monday in November, the Corner Crumb bakery. *"Oops. This one broke. It's on the house."* In the bag: half a cookie. Tuesday, broken. Wednesday, broken. Always broken, always half.
  - Milo thinks Rosie is the clumsiest baker in the world. But once, she carried six plates at the same time and didn't drop a crumb.
  - The coffee is terrible and he goes every morning, all winter long. He keeps meaning to ask her out. Tomorrow. Tomorrow.
  - One Friday in February there's no oops. *"Today's my last day."* He's out of tomorrows.
- **The twist:** she puts a big glass jar on the counter. It's full of the other halves, each with a dated tag. The oldest: *Mon · Nov 3. Rain.* *"They were never accidents. I wanted us to share every one."*
- **Payoff:** she gives him one last cookie, and this one isn't broken. So he breaks it in two and gives her half. *"Oops."*
- **Hook:** *"Every cookie she gave me was BROKEN 🍪 …now I know why."*
  - A cookie snaps in the first quarter of a second, and a hand takes one half away. Eleven more halves drop onto the table. Then the missing halves light up as dotted outlines: where are they?
  - The brief's hook, word for word.
- **Holding to the end:**
  - The hook shows the question (the missing halves) and the answer only comes 45 seconds later, in a jar.
  - The *oops* is a running joke that changes each time: a joke, a habit, then its absence is the bad news ("there was no oops"), and the last word of the film is his.
  - The six plates plant the doubt halfway: she isn't clumsy at all.
  - Something new every 1 to 4 seconds: a new flavour, a change of weather, a counter running up to MORNING 80.
  - The last sound is a cookie snapping, which is also the first, so the loop starts over.
- **Narrator and voices:**
  - Milo tells the story. Rosie speaks her own lines.
  - Both are Kokoro voices (free, open source, made locally). They are AI voices.
    - Milo: a blend of `am_michael` (50%), `am_puck` (30%) and `am_fenrir` (20%).
    - Rosie: `af_heart` (50%), `af_bella` (40%) and `af_nicole` (10%).
- **Style:** the same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** a summer evening and a new shop, *The Other Half*, with the two of them and the jar in the window. *"The Broken Cookies" 🍪 · "80 mornings. 80 other halves." · "Who gets your other half? 👇"*

## Voiceover

`[milo]` and `[rosie]` switch the voice and are not spoken.

> [milo] [hushed] Every cookie she gave me was broken... now I know why.
> It started on a rainy Monday in November.
> [rosie] Oops. This one broke. It's on the house.
> [milo] Inside the bag was half a cookie. Just half.
> Tuesday. Broken. Wednesday. Broken.
> Chocolate chip. Ginger. Oatmeal. Always broken. Always half.
> [rosie] Oops. Clumsy me.
> [milo] I thought she was the clumsiest baker in the world.
> But once, I saw her carry six plates at the same time... and not drop a crumb.
> The coffee was terrible. I went every morning, all winter long.
> I kept meaning to ask her out. Tomorrow, I'd say. Tomorrow.
> Then, one Friday in February... there was no oops.
> [rosie] Today's my last day.
> [milo] I was out of tomorrows.
> She reached under the counter, and put down a big glass jar.
> It was full of broken cookies. All halves.
> Every half had a tag, with a date on it.
> The oldest one said: Monday, November third. Rain.
> [rosie] They were never accidents. I wanted us to share every one.
> [milo] All winter, she'd been keeping the other half.
> Then she gave me one last cookie. It wasn't broken.
> So I broke it in two, and gave her half.
> Oops.

The voiceover is 196 words. Spoken, it runs from 0.15 s to 73.1 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices, the speeds (1.04 for Milo, 1.0 for Rosie) and a pause or speed for the lines that need one. The long pauses come after *"…now I know why."*, *"Today's my last day."*, *"Rain."*, *"I wanted us to share every one."* and, longest of all, *"…the other half."*, where the two halves meet on screen.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot, snap and stamp.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook; the hook text carries it.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–4.1 | **HOOK.** A cookie snaps in two and a hand takes the right half 🔍. Eleven more halves drop onto the table, then the missing halves glow as dotted outlines. Text: ***"Every cookie she gave me" / "was BROKEN" 🍪 / "…now I know why."*** | "Every cookie she gave me was broken… now I know why." |
| 2 | 4.1–6.2 | A wet street. Milo runs for the bakery, seen from behind. **MONDAY · NOV 3** | "It started on a rainy Monday in November." |
| 3 | 6.2–9.8 | Rosie at the counter; the cookie snaps in her hands, one half goes down behind the counter 🔍, the other comes to him. An empty jar on the shelf 🔍. **OOPS. 🫢**, **ON THE HOUSE 🍪** | (Rosie) "Oops. This one broke. It's on the house." |
| 4 | 9.8–12.9 | From above: half a cookie slides out of the paper bag onto a napkin. **JUST HALF 🤨** | "Inside the bag was half a cookie. Just half." |
| 5–6 | 12.9–16.4 | Snap, snap: double chocolate on Tuesday, jam on Wednesday. **BROKEN**, **BROKEN** | "Tuesday. Broken. Wednesday. Broken." |
| 7 | 16.4–19.1 | Three halves slam down, one on each word. **CHOCOLATE CHIP**, **GINGER**, **OATMEAL** | "Chocolate chip. Ginger. Oatmeal." |
| 8 | 19.1–21.2 | The camera pulls back: seven halves. **ALWAYS BROKEN**, **ALWAYS HALF 🌗** | "Always broken. Always half." |
| 9 | 21.2–23.6 | December. Even the gingerbread man. **OOPS. 🫢**, **CLUMSY ME 🙈** | (Rosie) "Oops. Clumsy me." |
| 10 | 23.6–26.2 | Milo with half a gingerbread man. **CLUMSIEST BAKER EVER 😅** | "I thought she was the clumsiest baker in the world." |
| 11 | 26.2–30.9 | Rosie balances six plates, three on each hand, perfectly still. **6 PLATES 👀**, **0 CRUMBS 🤔** | "But once, I saw her carry six plates at the same time… and not drop a crumb." |
| 12 | 30.9–32.4 | He sips the coffee. His face says it. **TERRIBLE 🤢** | "The coffee was terrible." |
| 13 | 32.4–34.6 | MORNING 1 runs up to MORNING 80: rain, snow, sun, a new half every time. **ALL WINTER LONG ❄️** | "I went every morning, all winter long." |
| 14 | 34.6–37.8 | Milo tries: *"Would you maybe like to…"* His nerve goes: *"…pass me a napkin?"* | "I kept meaning to ask her out. Tomorrow, I'd say." |
| 15 | 37.8–39.1 | Rosie, after he's gone: her smile fades and she looks round at the jar, nearly full 🔍. **TOMORROW…** | "Tomorrow." |
| 16 | 39.1–42.5 | Rosie, no flour on her cheek, hands folded. The shelf behind her is empty 🔍. **FRIDAY · FEB 27**, **NO OOPS** | "Then, one Friday in February… there was no oops." |
| 17 | 42.5–44.6 | Close. **HER LAST DAY 💔** | (Rosie) "Today's my last day." |
| 18 | 44.6–46.4 | Milo; it's raining again. **OUT OF TOMORROWS** | "I was out of tomorrows." |
| 19 | 46.4–50.0 | She ducks under the counter, and a big jar lands on it with a thud. Label: *the other halves* | "She reached under the counter, and put down a big glass jar." |
| 20 | 50.0–52.9 | Into the jar. **ALL HALVES 😳** | "It was full of broken cookies. All halves." |
| 21 | 52.9–55.1 | The halves and their tags 🔍: *Tue · Nov 4, He came back!* · *Wed · Dec 24, He wore a tie.* · *Tue · Jan 20, Bad day. Extra big.* · *Fri · Feb 13, Almost told him.* | "Every half had a tag, with a date on it." |
| 22 | 55.1–59.2 | The first half and its tag. The writing appears as he reads it: *Mon · Nov 3 / Rain.* **THE OLDEST ONE** | "The oldest one said: Monday, November third. Rain." |
| 23 | 59.2–60.9 | Rosie behind the jar. **NEVER ACCIDENTS 🥹** | (Rosie) "They were never accidents." |
| 24 | 60.9–63.3 | The two of them in close-up, the jar between them | (Rosie) "I wanted us to share every one." |
| 25 | 63.3–66.3 | A split screen torn like a cookie: his mornings, her nights, half a cookie each. The halves slide across the tear and fit. **THE OTHER HALF ❤️** | "All winter, she'd been keeping the other half." |
| 26 | 66.3–68.2 | She lifts one last cookie | "Then she gave me one last cookie." |
| 27 | 68.2–69.7 | From above: it's whole. **NOT BROKEN 🍪** | "It wasn't broken." |
| 28 | 69.7–70.9 | Milo snaps it | "So I broke it in two…" |
| 29 | 70.9–72.0 | On the napkin, he slides her half across | "…and gave her half." |
| 30 | 72.0–73.7 | The two halves clink like glasses; they both laugh. **OOPS. ❤️** | "Oops." |
| 31 | 73.7–78.1 | **END CARD.** A summer evening, a new shop: *The Other Half* 🔍, the two of them and the jar in the window. *"The Broken Cookies" 🍪 · "80 mornings. 80 other halves." · "Who gets your other half? 👇"* | – |

### Hidden clues (for the pinned comment and replies)

1. **The jar was there all along.** It stands on the shelf behind Rosie on the very first morning, empty, and it fills up all winter. On her last day the shelf is bare.
2. **He always gets the left half.** The jar holds only right halves.
3. **It's the same cookie.** The cookie that snaps in the hook, the half on the oldest tag and the cookie on the new shop's sign all break along the same line.
4. **The hand in the first second** has a teal sleeve. It's the jumper Rosie wears that first Monday, and again on her last day.
5. **The tags match.** The half tagged *Tue · Nov 4* is the double chocolate from "Tuesday. Broken.", and the one tagged *Dec 24* is the other half of the gingerbread man.
6. **The menu knows.** Under the coffee, the chalkboard says *(sorry about the coffee)*.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hook, Rosie's two big lines and the last *"Oops."* sit a little hotter |
| Ambience | The street: rain. The bakery: a quiet room, soft chatter, rain on the window on the first morning. On her last day the chatter is gone and the rain is back. Her nights: a low hum. The new shop: a summer evening |
| Music | An original score (`tools/compose_cookies.py` → FluidSynth → hall reverb), placed on the word cues. **A little bakery waltz in F major that is broken in half too.**<br>• all film long only the first half of the tune is played, and it stops on a question<br>• every "Oops." stops the band, and two plucked notes shrug<br>• the flavours: three hits that climb. The plates: a circus waltz on the accordion, frozen on "and not drop"<br>• the coffee: a sour little fall. The mornings: the waltz hurries, a step higher each time<br>• February: a lone piano in D minor. The jar: a tremolo climbs into the thud, then a music box<br>• **"All winter, she'd been keeping the other half": the second half of the tune, for the first time**, landing as the two halves meet<br>• the end card: both halves, whole |
| SFX | Procedural (`tools/make_sfx_cookies.py`): the snap, crumbs, a half landing, the jar, china, rain. The rest are reused from the earlier films (listed in `README.md`) |
| Master | `tools/mix_cookies.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, and further under the key lines; then a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures @LUFS@ LUFS, @TP@ dBTP) |

## Upload text

**Title:** Every cookie she gave me was broken… now I know why 🍪 #shorts

**Description:**
The girl at the bakery "accidentally" broke my cookie every single morning. I thought she was just clumsy… until her last day, when she put a jar on the counter. 🍪
An animated short story. Who gets your other half? 👇
Voices are AI-generated (Kokoro text-to-speech).
#shorts #cookies #bakery #storytime #animation #plottwist #shortfilm #wholesome #romance #lovestory #sweet

**Pinned comment:** "Watch the shelf behind her 👀 The jar is there from the very first morning, empty… and it fills up all winter. On her last day, it's gone 🥹 And the cookie that breaks in the first second is the SAME one on the shop sign at the end 🍪❤️"
