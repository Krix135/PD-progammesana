# The Secret Santa 🎁

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **78.1 s**. One video, no parts.
- **Story:**
  - Every December, Clara's office draws names from a Santa hat. For five years in a row she gets the perfect gift from someone anonymous:
    - a cactus (*"Even YOU can't kill this one."*), because every plant on her windowsill is dead;
    - fingerless gloves, because her desk is right under the air vent;
    - a mug with her name spelled right (*Clara, with a C*);
    - the song she always hums, on vinyl;
    - a snow globe of the office with her desk lamp on.
  - Every card is signed with just a little star.
- **The twist:** she asks around. Linda drew her in year one, and Owen, the quiet guy from IT, begged her to swap. Mark swapped in year two (Owen fixed his printer), Priya in year three (Owen's parking spot), Gary in year four (his laptop, twice) and Jess in year five (donuts for her whole team). He swapped papers every single year, just to draw her name.
- **Payoff:** every time her computer broke, it was him at her desk. He saw the dead plants, felt the cold vent, heard the humming. His monitor is framed in sticky notes: GIFT IDEAS. This year she skips the hat and walks over to IT with a slip of her own: her name, and a little star. He'd already wrapped year six.
- **Hook:** *"I got the perfect SECRET SANTA 🎁 5 YEARS IN A ROW… and it was NEVER LUCK ⭐"*
  - Frame one is all five presents on a table, each with a glowing gold star, and five empty stars that fill on *"five years"*.
  - At 3.6 s the camera drops under the table: two hands swap folded slips over the Santa hat, and the one going into a mustard sleeve opens on **CLARA**.
  - On *"luck."* it hits.
- **Holding to the end:**
  - A **star row** fills one star per year through the gifts. Then a **tracker** of five "?" cards flips, one by one, to Owen's face as each colleague confesses (Y1 to Y5).
  - Each gift is a small reveal: the lid pops, the present rises out in a burst of sparkles, and the next one is already waiting.
  - Every witness has a prop: the printer blinking red, the RESERVED OWEN sign in the snow, the laptop with *All fixed!*, the donut box.
  - After the twist the payoffs keep coming: five swaps in two seconds, five slips opening on the same name, TICKET #4471, the GIFT IDEAS notes, her walk to IT, the star on her slip and the drawer.
- **Narrator and voices:**
  - Clara tells the story. Linda, Mark, Priya, Gary and Jess each say their own line.
  - All six are Kokoro voices (free, open source, made locally). They are AI voices.
    - Clara: a blend of `af_heart` (50%), `af_kore` (30%) and `af_sky` (20%), hushed in the hook.
    - Linda: `af_sarah` (70%) and `af_alloy` (30%).
    - Mark: `am_adam` (60%) and `am_eric` (40%).
    - Priya: `af_nova` (60%) and `af_jessica` (40%).
    - Gary: `am_santa`.
    - Jess: `af_sky` (60%) and `af_river` (40%).
- **Style:**
  - The same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
  - A warm December office at dusk: snow outside, a city skyline in the big windows, fairy lights, a Christmas tree with a gold star, a party table with a red cloth, and a glass-walled IT room in the corner.
  - The gifts and cards are shot as table-top inserts against warm bokeh.
  - The flashbacks are sepia, and the last scenes move to night.
- **End card:** the office building at night in the snow. The IT room's light goes out; in her window, two silhouettes and a star. *"The Secret Santa 🎁" · "Tag your" · "Secret Santa ⭐"*

## Voiceover

`[clara]`, `[linda]`, `[mark]`, `[priya]`, `[gary]` and `[jess]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [clara] [hushed] I got the perfect Secret Santa gift five years in a row... and it was never luck.
> Every December, my office draws names from a Santa hat.
> Year one: a cactus. Even you can't kill this one.
> Year two: gloves. My desk is right under the air vent.
> Year three: a mug with my name spelled right. Clara, with a C.
> Year four: the song I always hum... on vinyl.
> Year five: a snow globe of our office... with my desk lamp on.
> Every card was signed with just a little star.
> I had to know. So I asked around.
> [linda] Year one, I drew your name. Owen begged me to swap.
> [clara] Owen? The quiet guy from IT?
> [mark] Year two. Owen. He fixed my printer for it.
> [priya] Three. He gave me his parking spot.
> [gary] Four. He fixed my laptop. Twice.
> [jess] Five? He bought my whole team donuts.
> [clara] Five years... he swapped papers every single year... just to draw my name.
> Every time my computer broke... it was him at my desk.
> The dead plants. The cold vent. The humming.
> He noticed everything.
> So this year, I skipped the hat.
> I walked over to IT with a paper of my own.
> My name... and a little star.
> He'd already wrapped year six.

The voiceover is 210 words. Spoken, it runs from 0.2 s to 74.3 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 1.04 overall, 1.02 for Linda and 0.98 for Gary. It also sets per-sentence pauses and speeds:

- a slower hook, with a held beat after *"…never luck."*;
- each year read as a quick label and a gift (*"Year one:"* → *"a cactus."*), with room after each payoff line;
- *"Every card was signed with just a little star."* slower, with a long pause after;
- the five witnesses clipped and quick (*"Three."*, *"Four."*, *"Twice."*);
- *"Five years… he swapped papers every single year… just to draw my name."* slowing down, with a long pause after;
- *"He noticed everything."* slow;
- *"and a little star."* slow, with a long pause, before *"He'd already wrapped year six."*

The IT guy was first called Eli, but Kokoro reads that name as "ih-lee", so he became Owen.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it), while the first card is on screen, while the five slips open on CLARA, and over the GIFT IDEAS notes, where the words are already on screen.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–3.6 | **HOOK.** Five presents on a table, each with a glowing gold star: the *Snowlight* record, the snow globe, the cactus, the CLARA mug, the red gloves, and a card *"To: Clara ⭐"*. Text: ***"I got the perfect" / "SECRET SANTA" 🎁 / "5 YEARS IN A ROW"***; five stars fill on *"five years"* | "I got the perfect Secret Santa gift five years in a row…" |
| 2 | 3.6–5.5 | Under the table: a plum sleeve and a mustard sleeve 🔍 swap folded slips over the Santa hat. The one in the mustard hand opens: **CLARA**. ***"…and it was" / "NEVER LUCK" ⭐*** | "…and it was never luck." |
| 3 | 5.5–9.0 | The office party by the tree with the gold star 🔍. Linda holds the Santa hat; Priya, Mark, Clara, Jess and Gary crowd round. At the edge, Owen looks at Clara, not at the hat 🔍. **DECEMBER 🎄** | "Every December, my office draws names from a Santa hat." |
| 4 | 9.0–12.4 | **YEAR 1.** A green box on her desk, dead plants on the sill 🔍. The lid pops and a cactus rises out. The card: *"Clara — Even YOU can't kill this one."*, then the little star is drawn | "Year one: a cactus. Even you can't kill this one." |
| 5 | 12.4–14.0 | **YEAR 2.** A red box: red knitted gloves | "Year two: gloves." |
| 6 | 14.0–16.3 | Her desk, right under the air vent, cold air streaming down. She sits in her coat and scarf, shivering, and the gloves go on | "My desk is right under the air vent." |
| 7 | 16.3–20.3 | **YEAR 3.** A coffee cup that says *KLARA*, a birthday card to *CLAIRE*, a name tag *KIARA*: each one crossed out, then thrown away. Out of a blue box: a mug, **CLARA**, and a gold ring drawn round the C | "Year three: a mug with my name spelled right. Clara, with a C." |
| 8 | 20.3–22.3 | **YEAR 4.** She hums at her desk with her eyes shut, red music notes drifting up. Behind her, Owen walks past with a laptop and slows down, blushing 🔍 | "Year four: the song I always hum…" |
| 9 | 22.3–23.7 | A purple box: the record, *Snowlight*, sliding out of its sleeve | "…on vinyl." |
| 10 | 23.7–26.3 | **YEAR 5.** A snow globe of the office building, *FLOOR 3*. It shakes, the snow swirls, and the camera pushes in to the lit window | "Year five: a snow globe of our office…" |
| 11 | 26.3–27.9 | The real building at night, in the snow. On the third floor, her window is lit by her desk lamp, and next to it is the blue of the IT room 🔍 | "…with my desk lamp on." |
| 12 | 27.9–30.7 | Five cards fanned on the table, one per year, each signed with a little star that lights up in turn. Push in on the last star. **WHO? ⭐** | "Every card was signed with just a little star." |
| 13 | 30.7–33.2 | She walks off with a card in her hand. **I ASKED AROUND 🔍** | "I had to know. So I asked around." |
| 14 | 33.2–34.9 | The kitchenette: Linda with her coffee. The tracker appears: five "?" cards, Y1 to Y5 | (Linda) "Year one, I drew your name." |
| 15 | 34.9–36.6 | Sepia, **YEAR 1 · FLASHBACK**: Owen pleading by the tree, Linda holding the CLARA slip. The first card flips to Owen | (Linda) "Owen begged me to swap." |
| 16 | 36.6–37.3 | Clara, close: eyebrows up | "Owen?" |
| 17 | 37.3–39.1 | The IT room. Owen is typing; he looks up, sees her looking, goes red and ducks behind his monitor. **OWEN · IT 🖥️** | "The quiet guy from IT?" |
| 18 | 39.1–40.6 | Mark by the printer. The second card flips | (Mark) "Year two. Owen." |
| 19 | 40.6–42.4 | Sepia, **YEAR 2 · FLASHBACK**: the printer blinks red; Owen fixes it and it goes green; Mark hands over his slip | (Mark) "He fixed my printer for it." |
| 20 | 42.4–43.2 | Priya at Clara's desk. The third card flips | (Priya) "Three." |
| 21 | 43.2–45.2 | The car park in the snow: a sign, **RESERVED · OWEN**. A sticky note slaps over his name: *PRIYA* | (Priya) "He gave me his parking spot." |
| 22 | 45.2–48.8 | Gary holds up his laptop: *All fixed!* ✅, and a star sticker on the bezel 🔍. Then two fingers. **TWICE ✌️** | (Gary) "Four. He fixed my laptop. Twice." |
| 23 | 48.8–52.2 | Jess with a box of DONUTS. The last card flips: five Owens. **x12 🍩** | (Jess) "Five? He bought my whole team donuts." |
| 24 | 52.2–53.2 | Clara by the tree, both hands over her mouth | "Five years…" |
| 25 | 53.2–55.5 | Five swaps in a row over the Santa hat, one per year: a different colleague's sleeve each time, always the same mustard one. **YEAR 1 → 5. EVERY. SINGLE. YEAR.** | "…he swapped papers every single year…" |
| 26 | 55.5–57.4 | Five slips, YEAR 1 to YEAR 5, opening one after another: CLARA, CLARA, CLARA, CLARA, CLARA. **5 YEARS · 5 SWAPS** | "…just to draw my name." |
| 27 | 57.4–60.9 | Sepia: Clara at her desk in her coat; Owen standing at her desk with a laptop. **TICKET #4471 🖥️** | "Every time my computer broke… it was him at my desk." |
| 28 | 60.9–63.9 | His monitor: the ticket queue, every ticket hers 🔍, framed in sticky notes: **GIFT IDEAS** ⭐. *kills every plant 🌵*, *always cold :( 🧤*, *hums the same song 🎵*, *Clara. WITH a C ☕*, one note on each line | "The dead plants. The cold vent. The humming." |
| 29 | 63.9–65.6 | Night. Across the office, from Owen at his desk to Clara at hers. **HE NOTICED** | "He noticed everything." |
| 30 | 65.6–67.5 | Linda offers her the Santa hat. Clara holds up a slip of her own. **YEAR 6 🎅** | "So this year, I skipped the hat." |
| 31 | 67.5–70.3 | She walks across the office to the IT room, and the whole office watches. Owen sweats | "I walked over to IT with a paper of my own." |
| 32 | 70.3–72.7 | Her hand holds out the open slip: **CLARA**, in her handwriting. A little star is drawn next to it. His hand reaches in | "My name… and a little star." |
| 33 | 72.7–73.4 | Owen, scarlet, grinning, scratching his curls | "He'd already…" |
| 34 | 73.4–74.7 | His desk drawer slides open: a wrapped present, tag *year 6*, sparkling. **YEAR 6 🎁** | "…wrapped year six." |
| 35 | 74.7–78.1 | **END CARD.** The building at night in the snow. The IT light goes out; in her window, two silhouettes and a star. The picture dims. *"The Secret Santa 🎁" · "Tag your" · "Secret Santa ⭐"* | |

### Hidden clues (for the pinned comment and replies)

1. **The mustard sleeve.** In the very first swap under the table, the slip that says CLARA goes into a mustard sleeve. Owen wears a mustard cardigan in every shot.
2. **The little gold star.** Owen's badge has a gold star sticker on it from the first time you see him. A jar of the same stickers sits on his desk, and there's one on Gary's laptop.
3. **The draw.** At the party table everyone watches the hat, except Owen, who's at the edge looking at Clara.
4. **The humming.** When she hums at her desk, the guy walking past slows down. It's Owen.
5. **Two lights on the third floor.** In the snow globe and in the night shot of the building, two windows are lit on her floor: her desk lamp, and the blue of the IT room next to it.
6. **The dead plants on her windowsill** in the year-one shot are the reason for the cactus.
7. **His ticket queue.** Every ticket on his monitor says *Clara · 3F*, including *"Printer?? (not mine)"* and *"Mouse is cold. Is that IT?"*
8. **The note on the IT door:** *"knock anytime :)"*. It's there every time you see the IT room.
9. **The office tree** has a gold star on top, the same star as on every card.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hushed hook sits a little hotter |
| Ambience | The office: the air conditioning, keyboards far off, a phone ringing in another room. The table-top inserts: the same, quieter and duller. The sepia flashbacks: further away still. The office at night: only the air. Outside: the wind and the traffic far below. Vinyl crackle under the record. All of it steps back under each line |
| Music | An original score (`tools/compose_santa.py` → FluidSynth → hall reverb), placed on the word cues. A festive lo-fi song in D: celesta and glockenspiel, sleigh bells, a warm electric piano, a round bass, pizzicato and strings, and a choir *ooh* for the song she always hums. One theme, **the star** (her song, and his signature). Its first half stops on E, waiting; the second half comes home to D.<br>• hook: the first half on celesta over a sleigh-bell shimmer; five glock pings for the five stars; the music holds its breath on "…and it was" and lands a hit on "luck."; a pizzicato tiptoe for the swap under the table<br>• the draw: sleigh bells and a pizzicato run up to the first gift<br>• five years: the groove, with the theme on celesta; a sparkle on every lid; a shiver for the cold vent; three low "bonk"s for KLARA, CLAIRE and KIARA, and a ding for the C; the groove drops out and the choir hums the theme for "the song I always hum", then comes back in on the record; a glockenspiel tremolo for the snow globe and a warm swell for "my desk lamp on"<br>• the cards: five stars, one note each; a question chord for WHO?<br>• asking around: a sneaky detective walk in B minor (pizzicato bass, rim, shaker) under the interviews; a ping every time a card flips to Owen; the flashbacks on the music box; a stop for "Owen?", a shy little celesta for the quiet guy from IT and a bloop when he ducks; two stabs for "Twice."; a ta-da for the donuts<br>• the twist: a drop on "Five years…"; five hits building, one per swap; the slips open in a run of sparkles on "just to draw my name"<br>• he noticed: the theme slowly on the piano with strings; three soft notes for the plants, the vent and the humming; strings rising into "He noticed everything."<br>• year six: the groove and the bells come back; a walking pizzicato all the way to IT; a held suspension on "My name…" and the star on "and a little star"; the second half of the theme resolves on D right after "year six.", with the crash, the bells and everything<br>• end card: the first half on celesta one last time, over a held D |
| SFX | Procedural (`tools/make_sfx_santa.py`): a paper slip picked out and unfolded; a hand rummaging in the Santa hat; a gift box lid popping off; a sparkle (a shower of tiny glassy tones); a whoosh; a card flipping; a stamp's soft thump; a felt-tip drawing a star; an office printer; a happy "fixed" beep; keys jingling; keyboard typing; a record needle dropping and the vinyl crackle; a snow globe shaken; a desk drawer on its runners; a gust of cold air from the vent; the office; a snowy street at night. Also used: from *The Umbrella Girl*, the whoosh, swish and boom, and the riser; from *The Lost Ring*, the glint; from *The Rival*, the marker that strikes out the wrong names, and the "ooh" of the office as she walks to IT |
| Master | `tools/mix_santa.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, the music's mid band dipped while someone is speaking, and further ducking under the hook, the interviews, the twist and the last lines; then the gain set in numpy with a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures −14.0 LUFS, −2.6 dBTP) |

## Upload text

**Title:** I got the perfect Secret Santa gift 5 years in a row… 🎁 #shorts

**Description:**
A cactus I couldn't kill. Gloves for my freezing desk. A mug with my name spelled RIGHT. 🎁 For 5 years my Secret Santa was perfect… and it was never luck. ⭐
An animated short story. Tag your Secret Santa 🎅
Voices are AI-generated (Kokoro text-to-speech).
#shorts #secretsanta #christmas #officelove #storytime #animation #plottwist #shortfilm #wholesome #romance #christmasstory

**Pinned comment:** "Rewatch the first 5 seconds… the slip that says CLARA goes into a MUSTARD sleeve 🧥 Owen wears that cardigan in every shot 👀 And his badge has a little gold star sticker on it from the start ⭐ (Bonus: in the snow globe, TWO windows are lit on her floor: her lamp… and the IT room 💡)"

**AI disclosure:** when uploading, answer **Yes** to "Altered or synthetic content". The voices are AI (Kokoro text-to-speech). The pictures are hand-coded 2D animation.

**Other title ideas:**
- "My Secret Santa was perfect for 5 years. Then I found out why 🎁 #shorts"
- "The quiet IT guy rigged Secret Santa for 5 years ⭐ #shorts"
