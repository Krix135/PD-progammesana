# The Time Capsule ⏳

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **79.7 s**. One video, no parts.
- **Story:**
  - On her tenth birthday, Ivy and her best friend Theo bury a tin under the old oak on the hill. They'll open it together on her twentieth. Pinky promise.
  - That winter his family moves six hundred miles away. They lose touch, and she thinks he forgot her.
  - On her twentieth birthday she goes back alone and digs it up.
- **The mystery:** the dirt is soft, like someone dug there before her. Inside is everything they left, and something that wasn't there before: a note for every year.
  - Age 11: *"You weren't here. Mom drove me nine hours. See you next year."*
  - 13: *"Still waiting. I grew four inches."*
  - 16: *"Got my license. Drove here myself."*
  - 19: *"One more year, Ivy."*
  - He came back every birthday. Nine years. And she never knew.
- **The twist:** his letter from when he was ten says *"Dear Ivy. If you're reading this… I'm right behind you."* She turns around. He is standing by the swing with a cupcake and one candle: *"Happy birthday, Ivy."*
- **Payoff:** he never missed one. So they bury a new one: *open at thirty… together.* Another pinky promise.
- **Hook:** *"I opened our TIME CAPSULE alone… but someone opened it BEFORE ME ⏳"*
  - Frame one is her hands lifting the lid of the tin in the ground.
  - At 2.1 s the lid is off. On top of everything are nine zip bags she has never seen, each tagged with an age.
  - At 3.6 s her face, and *BEFORE ME* hits.
- **Holding to the end:**
  - Who opened it? The hook asks in three seconds, and the answer comes a little at a time: footprints, NOT OURS, a note, then a note for every year.
  - The notes are in his own voice, getting older year by year. His handwriting grows up with him.
  - A counter and a chip every few seconds: 600 MILES, 9 NOTES, the year chips 2016 → 2017 → 2019 → 2022 → 2025 → 2026, and 9 YEARS as the notches on the oak light up one by one.
  - The last note leaves it open: *"One more year, Ivy."* Then *"And I never knew."* Then one more letter, the one he wrote at ten.
  - The reveal is a turn. The world goes quiet on *"I'm right behind you"*, a heartbeat, she turns around, and the theme finally plays in full.
- **Narrator and voices:**
  - Ivy (20) tells the story. Ivy and Theo at ten say the pinky promise. Theo reads his own notes at 11, 13, 16 and 19, and his letter at ten. Theo at twenty speaks once.
  - Both are Kokoro voices (free, open source, made locally). They are AI voices.
    - Ivy: a blend of `af_heart` (60%) and `af_bella` (40%), hushed in the hook.
    - Theo: a blend of `am_michael` (45%), `am_puck` (35%) and `am_fenrir` (20%).
  - The young lines are the same voices, raised in pitch without changing their length (`tools/kid_voices.py`), so the word timings stay exact. Theo's voice comes down year by year: ×1.32 at ten, ×1.28 at eleven, ×1.14 at thirteen, ×1.05 at sixteen, and as recorded at nineteen and twenty. Ivy at ten is ×1.2.
- **Style:**
  - The same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
  - Autumn on the hill, with leaves always falling. 2016 is a warm, washed home-video memory. Each of his visits has its own sky: bright at 11, grey rain at 13, bright at 16, dusk at 19.
  - The same drawings grow up across the film (bigger heads on smaller bodies for the kids), and Theo's striped tee is always there.
- **End card:** Ivy and Theo side by side under the oak, the swing gently moving, leaves falling. *"The Time Capsule ⏳" · "Tag the friend" · "who'd keep the promise ⭐"*

## Voiceover

`[ivy]`, `[ivy10]`, `[theo]`, `[theo10]`, `[theo11]`, `[theo13]`, `[theo16]` and `[theo19]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [ivy] [hushed] I opened our time capsule alone... but someone had opened it before me.
> On my tenth birthday, Theo and I buried a tin under the old oak.
> We'd open it together... on my twentieth.
> [theo10] Pinky promise?
> [ivy10] Pinky promise.
> [ivy] That winter, his family moved away. Six hundred miles.
> We lost touch. I thought he forgot me.
> On my twentieth birthday, I went back alone.
> Three steps from the oak, toward the swing.
> But the dirt was soft... like someone had dug there before me.
> Inside was everything we left. My letter. His letter. Our photo.
> And something that wasn't there before.
> A note... for every year.
> [theo11] Age eleven. You weren't here. Mom drove me nine hours. See you next year.
> [ivy] Age thirteen.
> [theo13] Still waiting. I grew four inches.
> [ivy] Age sixteen.
> [theo16] Got my license. Drove here myself.
> [ivy] Age nineteen.
> [theo19] One more year, Ivy.
> [ivy] He came back every birthday. Nine years.
> And I never knew.
> Then I opened his letter. The one he wrote at ten.
> [theo10] Dear Ivy. If you're reading this... I'm right behind you.
> [ivy] I turned around.
> He was standing by the swing... with a cupcake. And one candle.
> [theo] Happy birthday, Ivy.
> [ivy] He never missed one.
> So we buried a new one.
> Open at thirty... together.

The voiceover is 205 words. Spoken, it runs from 0.2 s to 75.6 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
mv audio/voiceover.wav audio/voiceover_raw.wav
python3 tools/kid_voices.py audio/voiceover_raw.wav audio/voiceover.wav
```

`audio/tts.json` sets the voices and speeds: 1.03 for Ivy, 1.0 for Ivy at ten, 0.98 for Theo at ten, 13 and 16, 1.0 at eleven, 0.94 at nineteen and 0.95 at twenty. It also sets per-sentence pauses and speeds:

- a slower hook, with a held beat after *"…before me."*;
- a quick *"Pinky promise?"* and a beat after the answer;
- *"I thought he forgot me."* slower, with a long pause;
- *"But the dirt was soft…"* and *"like someone had dug there before me."* slower;
- *"A note… for every year."* slow, with the longest pause of the first half;
- *"One more year, Ivy."* the slowest of his notes;
- *"I'm right behind you."* slow, with the longest pause of the film before *"I turned around."*;
- *"Happy birthday, Ivy."* slow, with room after it;
- *"together."* slow.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it), while each of his notes writes itself, and during his letter (the handwriting carries them).

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.1 | **HOOK.** The ground from above: a red tin in a hole, *TIME CAPSULE / DO NOT OPEN TILL WE'RE 20!!* on the tape. Her hands lift the lid. Text: ***"I opened our TIME CAPSULE" / "alone…"*** | "I opened our time capsule alone…" |
| 2 | 2.1–3.6 | The lid is off. On top of everything: zip bags she has never seen, each tagged with an age 🔍. ***"but someone opened it"*** | "…but someone had opened it…" |
| 3 | 3.6–4.7 | Ivy, 20, holding the tin, stunned. ***"BEFORE ME"*** ⏳ | "…before me." |
| 4 | 4.7–6.7 | **2016 · AGE 10.** The hill, the old oak, the swing. Ivy at ten holds the tin. Theo, with a plaster on his cheek and a trowel, grins 🔍 | "On my tenth birthday, Theo and I buried a tin…" |
| 5 | 6.7–8.6 | Two small hands lower the tin into the hole. Soil goes in over it | "…under the old oak." |
| 6 | 8.6–11.2 | The tape on the lid, close: *DO NOT OPEN TILL WE'RE 20!!* **OPEN AT 20** 🤞 | "We'd open it together… on my twentieth." |
| 7 | 11.2–12.4 | The two of them by the mound. Theo holds out his little finger | (Theo, 10) "Pinky promise?" |
| 8 | 12.4–13.7 | Two small hands, close. The little fingers hook, and a heart pops. **PROMISE** | (Ivy, 10) "Pinky promise." |
| 9 | 13.7–15.9 | **THAT WINTER.** A snowy street: his house with a SOLD sign, the moving van. The red minivan pulls away with Theo waving from the back window 🔍. Ivy waves from the pavement in a yellow beanie | "That winter, his family moved away." |
| 10 | 15.9–17.4 | A paper map. A red dashed route draws itself from the IVY pin to the THEO pin, with the little minivan driving along it. **0 → 600 MILES** | "Six hundred miles." |
| 11 | 17.4–18.4 | Ivy at ten, alone on the swing, in the rain | "We lost touch." |
| 12 | 18.4–20.1 | Ivy at twenty, close, looking down | "I thought he forgot me." |
| 13 | 20.1–22.8 | **2026 · AGE 20.** She walks up the hill with a trowel. The swing is still swinging, and there's no wind 🔍. Nine notches on the trunk 🔍 | "On my twentieth birthday, I went back alone." |
| 14 | 22.8–25.2 | Three steps from the oak toward the swing: **1**, **2**, **3** | "Three steps from the oak, toward the swing." |
| 15 | 25.2–27.7 | The ground, close. Her hand presses the dirt: it's soft. Fresh footprints, bigger than hers 🔍. **FOOTPRINTS?** | "But the dirt was soft… like someone had dug there before me." |
| 16 | 27.7–29.0 | She digs. The trowel hits the lid | |
| 17 | 29.0–30.9 | The lid comes off | "Inside was everything we left." |
| 18 | 30.9–33.4 | Her pink letter *to THEO*; his envelope, *FOR IVY / NO PEEKING!!*; the polaroid, *us! age 10* | "My letter. His letter. Our photo." |
| 19 | 33.4–35.7 | The camera pushes into the zip bags. **NOT OURS** | "And something that wasn't there before." |
| 20 | 35.7–37.8 | The bags laid out in a grid, popping in one by one: **9 NOTES** | "A note… for every year." |
| 21 | 37.8–38.8 | **2017 · AGE 11.** Bright day. Theo at eleven kneels at the spot and lowers a zip bag in. The red minivan is parked behind him 🔍 | "Age eleven." |
| 22 | 38.8–42.7 | The note, close, writing itself in his eleven-year-old hand: *"You weren't here. / Mom drove me 9 hours. / See you next year!"* | (Theo, 11) "You weren't here. Mom drove me nine hours. See you next year." |
| 23 | 42.7–43.8 | **2019 · AGE 13.** Grey rain. Theo at thirteen, in a grey hoodie, by the oak. A height mark on the trunk, *T 11*, sits well below his head, and there are three notches 🔍 | "Age thirteen." |
| 24 | 43.8–46.2 | Note 13: *"Still waiting. / I grew 4 inches."* | (Theo, 13) "Still waiting. I grew four inches." |
| 25 | 46.2–47.3 | **2022 · AGE 16.** Bright. Theo at sixteen waves, a little blue hatchback parked behind him | "Age sixteen." |
| 26 | 47.3–49.8 | Note 16: *"Got my license. / Drove here myself."* | (Theo, 16) "Got my license. Drove here myself." |
| 27 | 49.8–50.9 | **2025 · AGE 19.** Dusk, the town lights coming on. Theo at nineteen sits on the swing, waiting 🔍 | "Age nineteen." |
| 28 | 50.9–52.7 | Note 19: *"One more year, Ivy."* | (Theo, 19) "One more year, Ivy." |
| 29 | 52.7–55.5 | The trunk, close: *I + T 2016* in a heart, and under it nine notches, one for each age from 11 to 19, lighting up one by one. **9 YEARS** | "He came back every birthday. Nine years." |
| 30 | 55.5–56.9 | Ivy, close, holding the notes. A tear | "And I never knew." |
| 31 | 56.9–58.3 | His envelope opens and the letter slides out | "Then I opened his letter." |
| 32 | 58.3–59.8 | 2016: Theo at ten, holding up the letter, grinning | "The one he wrote at ten." |
| 33 | 59.8–63.9 | His letter writes itself: *"Dear Ivy, / If you're reading this / I'm right behind you. / – Theo (age 10)"*, with a drawing of the oak, the swing and two stick kids with a heart 🔍. The camera pushes in on the last line. Everything goes quiet. **RIGHT BEHIND YOU** | (Theo, 10) "Dear Ivy. If you're reading this… I'm right behind you." |
| 34 | 63.9–65.3 | Ivy, close. She turns around | "I turned around." |
| 35 | 65.3–66.9 | Over her shoulder: Theo at twenty by the swing, holding a cupcake, his striped tee under an olive jacket 🔍 | "He was standing by the swing…" |
| 36 | 66.9–69.2 | The cupcake, close, in his hands. One candle. **1 CANDLE** 🕯️ | "…with a cupcake. And one candle." |
| 37 | 69.2–71.0 | Theo, close, smiling | (Theo) "Happy birthday, Ivy." |
| 38 | 71.0–72.5 | Ivy laughing and crying, a hand to her mouth | "He never missed one." |
| 39 | 72.5–73.8 | Their hands lower a new tin into the hole: *OPEN AT 30 / TOGETHER! I + T*. **OPEN AT 30** | "So we buried a new one." |
| 40 | 73.8–76.0 | Two grown-up hands. The little fingers hook, and a heart pops | "Open at thirty… together." |
| 41 | 76.0–79.7 | **END CARD.** Ivy and Theo side by side under the oak, the swing, the leaves. *"The Time Capsule ⏳" · "Tag the friend" · "who'd keep the promise ⭐"* | |

### Hidden clues (for the pinned comment and replies)

1. **The swing.** When she walks up the hill in 2026, the swing is still swinging and slowly settling, and there's no wind (you can hear it creak). Someone had just got off it. At nineteen, that's exactly where he sat waiting.
2. **The footprints.** The soft dirt has fresh footprints in it, bigger than hers.
3. **The notches.** The trunk has a notch for every year he came back. There are none in 2016 and three at 13. When she walks up the hill in 2026 there are already nine, before she knows anything.
4. **The bags were there in the hook.** In the first three seconds, the zip bags on top of everything are each tagged with an age, 11 to 19. The whole story is on screen before she says it.
5. **The red minivan.** The car he left in on moving day is the one parked on the hill at eleven: *"Mom drove me nine hours."*
6. **The height mark.** At thirteen there's a pencil mark on the trunk, *T 11*, from two years before. It's well below his head now: *"I grew four inches."*
7. **His stripes.** The red-and-white striped tee he wore at ten is under his hoodie at 13 and his jackets at 16, 19 and 20.
8. **The date.** Every note is dated October 14: her birthday.
9. **His handwriting grows up.** Each note is in a different, older hand.
10. **The letter's drawing.** At ten he drew the oak, the swing and the two of them under a heart. He always meant to be there.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above), the young lines raised in pitch; EQ'd, compressed and limited in the mix. The hushed hook, his letter and *"Happy birthday, Ivy."* sit a little hotter |
| Ambience | The hill: a breeze in the grass, the oak's dry leaves stirring in the gusts, birds. The ground close-ups: the same breeze, far off. 2016: the hill, older and thinner. That winter: a cold wind with a thin whistle. The map: almost nothing. The swing at ten and Theo at 13: rain. Dusk at 19: crickets. All of it steps back under each line. On *"I'm right behind you"* it drops away, and it comes back as she turns |
| Music | An original score (`tools/compose_capsule.py` → FluidSynth → hall reverb), placed on the word cues. One theme, **the promise**: a music-box lullaby in D major in two halves. The **question** stops on A, open. The **answer** comes home to D, and is only heard in full once he is right behind her.<br>• hook: the music box from the first frame; tremolo strings swell; a harp as the lid comes off; it darkens to B minor at "someone" and lands with a soft low hit on "before me"<br>• 2016: the question on the music box and celesta over a rocking piano; a glitter for OPEN AT 20; it holds still for "Pinky promise?" and blooms when the little fingers hook<br>• that winter: B minor, cello and a lonely piano as the car pulls away; the map on a soft pulse; the question alone on the piano for "I thought he forgot me", left hanging<br>• 2026: a light pizzicato walk up the hill; a glockenspiel note for each of the three steps; low tremolo and timpani for the soft dirt and the digging; a harp as the lid comes off, a chime for each thing in the tin; a low sting for "wasn't there before"<br>• the notes: a celesta sparkle for "a note for every year", then the theme grows with every year: the music box at 11, strings at 13, pizzicato at 16, and at 19 the question on the strings, ending open on "One more year, Ivy"<br>• nine: a glockenspiel note for each notch as it lights, rising up the scale, and a swell on "Nine years"<br>• the letter: the music box, slow; tremolo rising under "If you're reading this…", and on "right behind you", silence: one high string harmonic<br>• him: on "I turned around" it breaks into the answer at last, on full strings and horn with a harp sweep; a twinkle for the candle; then the music box plays Happy Birthday (public domain) after his line<br>• ending: the answer's last bar lands on D exactly on "together."; the end card holds D major while the music box starts the question again (open at thirty) |
| SFX | Procedural (`tools/make_sfx_capsule.py`): a tight tin lid prised off (the squeal, the pop, the ring); the tin landing in the hole; a trowel's tip on the buried lid; zip bags crinkling; one rope-swing creak; soil thrown in over the tin; a step on grass and dry leaves; a car door across the field; the minivan pulling away in the snow; a candle flame; the hill's breeze; the winter wind. The swing creaks each time it turns, in time with the picture: at ten in the rain, as it settles in 2026, at nineteen, on the end card. Her steps follow her walk, the pencil and pens follow the handwriting word by word, each bag pops with a crinkle, and each notch has a tink. Also used: from *The Umbrella Girl*, the whoosh, swish and boom, the riser, the heartbeat and the birds; from *The Paper Planes*, the note unfolded; from *The First Date*, the fountain pen, the peel, the fabric, the pat and the crickets; from *The Lost Ring*, the digging, a step in soft sand, the keys ("Got my license"), the glint and the tink; from *The Snow Heart*, the stamps under the on-screen words; from *The Last Bus*, the rain; from *The Rival*, the counter blip; from *Grandpa's Library Book*, the pencil |
| Master | `tools/mix_capsule.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, the music's mid band dipped while someone is speaking, and further ducking under the hook, the promise, the notes, the letter, the reveal and "Happy birthday, Ivy."; then the gain set in numpy with a soft ceiling and a linear loudnorm pass. −14 LUFS integrated, −2 dBTP |

## Upload text

**Title:** I opened our time capsule alone… but someone opened it before me ⏳ #shorts

**Description:**
At 10, we buried a time capsule and promised to open it together at 20. Then he moved 600 miles away… On my 20th birthday I went back alone, and the dirt was already soft. ⏳❤️
An animated short story. Tag the friend who'd keep the promise ⭐
Voices are AI-generated (Kokoro text-to-speech).
#shorts #timecapsule #bestfriends #storytime #animation #promise #childhoodfriends #wholesome #shortfilm #birthday #friendship

**Pinned comment:** "Go back to the first 3 seconds… the zip bags are ALREADY in the tin, each one tagged with an age 👀 And when she walks up the hill, the swing is still swinging with no wind 🥺 Count the notches on the oak when she walks up: 9 🪵 (Bonus: the red minivan that drove him away is parked on the hill at 11… and he's wearing the same striped shirt in every single year ❤️)"

**AI disclosure:** when uploading, answer **Yes** to "Altered or synthetic content". The voices are AI (Kokoro text-to-speech). The pictures are hand-coded 2D animation.

**Other title ideas:**
- "We promised to open our time capsule together at 20… ⏳ #shorts"
- "He moved away at 10. Then I found 9 notes in our time capsule… ⏳ #shorts"
