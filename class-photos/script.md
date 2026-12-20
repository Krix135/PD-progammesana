# The Class Photos 📸

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **76.1 s**. One video, no parts.
- **Story:**
  - June's first class photo, age six: crooked bangs, two missing teeth. Right next to her stands a boy she's never even talked to, Eli.
  - At seven, there he is again. Eight. Nine. Ten. New classrooms, new haircuts, same boy, always on her left. At twelve her friends call him her photo boyfriend. At fourteen, braces and the worst haircut of her life, and he's still there.
  - At sixteen she stands at the very end of the row, on purpose. When the photo comes back, he's right next to her. Again. She decides it's the world's weirdest coincidence.
- **The twist:** at graduation, after the last class photo, old Mr. Hale, who took every single one, pulls her aside. *"Twelve years, that boy has asked me the same thing. Please, put me next to June."* Every single year. Since he was six.
- **Payoff:** she finds Eli outside in his cap and gown. *"I was too shy to talk to you. So I made sure I was in every picture."* So for the last photo she asks Mr. Hale for a favor too: just the two of them. This time, she was the one who asked.
- **Hook:** *"The same boy was next to me in EVERY CLASS PHOTO… 📸"*
  - Frame one is the corkboard with all 13 class photos. In the first 3 seconds a red marker circle lands round the same boy in every photo, one after another, as the camera pulls back to the whole wall.
  - At 3.4 s, over the whole wall: **12 YEARS 😳**
  - The brief's hook was *"The same boy was next to me in EVERY class photo…"*. June says it word for word, then adds *"…for twelve years."*
- **Holding to the end:**
  - An **age chip** at the top of the screen counts up through her school years: AGE 6 · 2014, AGE 7 · 2015 … AGE 18 · 2026. The whisper montage counts Eli's ages: ELI · AGE 6, 10, 14, 17.
  - The question is in the hook (*why is he always there?*) and the answer only comes 45 seconds later, from the one person who was there every time: the photographer.
  - Every year raises the stakes: the slams (7, 8, 9, 10), the montage, the photo-boyfriend teasing, the braces, then the test (she hides at the end of the row), then AGAIN.
  - The last photo pays off the first: the same camera, the same flash, the same wall. Only this time there are two people in the photo, and she's the one looking at him.
- **Narrator and voices:**
  - June tells the story. Mr. Hale and Eli each say one line.
  - All three are Kokoro voices (free, open source, made locally). They are AI voices.
    - June: a blend of `af_heart` (50%), `af_kore` (30%) and `af_sky` (20%), hushed in the hook.
    - Mr. Hale: `bm_george` (70%) and `bm_lewis` (30%), British English, slower.
    - Eli: `am_puck` (50%), `am_liam` (30%) and `am_eric` (20%).
- **Style:**
  - The same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
  - 13 class photos of a class of 19 kids, everyone ageing a year in each, against a mottled studio backdrop with a letter board.
  - Mr. Hale's viewfinder, the prints slamming onto a wooden table, a four-photo grid, the corkboard wall, the graduation gym, the school steps, and outside in the sun by the brick wall and the oak tree.
- **End card:** the whole wall again, the last photo pinned on with a pink heart round it. The picture dims. *"The Class Photos" 📸 · "12 years. 13 photos. 1 boy." · "Tag the person who's" · "in all your photos 👀"*

## Voiceover

`[june]`, `[hale]` and `[eli]` switch the voice. The other bracketed tags are delivery notes and are not spoken. The script says "Mister" so that Kokoro doesn't end the sentence at "Mr."

> [june] [hushed] The same boy was next to me in every class photo... for twelve years.
> The first one, I was six. Crooked bangs. Two missing teeth.
> And right next to me, a boy I'd never even talked to. Eli.
> At seven, there he was again.
> Eight. Nine. Ten.
> New classrooms. New haircuts. Same boy. Always on my left.
> At twelve, my friends called him my photo boyfriend.
> At fourteen, I had braces and the worst haircut of my life. He was still there.
> At sixteen, I stood at the very end of the row. On purpose.
> When the photo came back... he was right next to me. Again.
> I thought it was the world's weirdest coincidence.
> Then came graduation. The last class photo.
> Old Mister Hale had taken every single one.
> After the flash, he pulled me aside.
> [hale] Twelve years, that boy has asked me the same thing. Please, put me next to June.
> [june] Every single year. Since he was six.
> I found Eli outside, in his cap and gown.
> [eli] I was too shy to talk to you. So I made sure I was in every picture.
> [june] So for the last photo, I asked Mister Hale for a favor too.
> Just the two of us. This time, I was the one who asked.

The voiceover is 212 words. Spoken, it runs from 0.3 s to 71.7 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 1.04 overall, 0.93 for Mr. Hale and 1.0 for Eli. It also sets per-sentence pauses and speeds:

- a slower hook, with a held beat after *"…for twelve years."*;
- a beat after *"Eli."*, so his name lands;
- *"Eight."*, *"Nine."* and *"Ten."* evenly spaced, so each print can slam down on its number;
- *"New classrooms. New haircuts. Same boy."* close together;
- *"Again."* a little slower, with a long pause after;
- room after *"…the world's weirdest coincidence."* and *"…he pulled me aside."*;
- Mr. Hale's *"Please, put me next to June."* slower, with the longest pause in the film after it;
- *"Since he was six."* and *"This time, I was the one who asked."* a little slower.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot, every slam, every circle and every flash.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook; the hook text carries it.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–4.9 | **HOOK.** The corkboard: a red marker circle lands round the same boy in every class photo, one after another, as the camera pulls back to the whole wall of 13. Text: ***"The same boy was next to me" / "in" / "EVERY" / "CLASS PHOTO…" 📸***, then **12 YEARS 😳** | "The same boy was next to me in every class photo… for twelve years." |
| 2 | 4.9–6.5 | Age 6, through Mr. Hale's viewfinder (ISO 200, 1/125, F8): the class of 2014. **AGE 6 · 2014**. The flash | "The first one, I was six." |
| 3 | 6.5–8.8 | June at six, close: crooked zigzag bangs, a star clip, a gap-toothed grin. **CROOKED BANGS**, **2 MISSING TEETH 🦷** | "Crooked bangs. Two missing teeth." |
| 4 | 8.8–11.8 | The camera slides along the row to the boy beside her, in a green vest, looking at her 🔍. **NEVER TALKED 🤐** | "And right next to me, a boy I'd never even talked to." |
| 5 | 11.8–12.9 | Eli at six, close, with a gap-toothed grin. Label: **ELI** | "Eli." |
| 6 | 12.9–14.7 | Age 7: the print slams onto the table; a red circle round the boy beside her. **AGAIN 👀** | "At seven, there he was again." |
| 7–9 | 14.7–17.0 | Ages 8, 9 and 10: three more prints slam down on top, one on each number. **8**, **9**, **10** | "Eight. Nine. Ten." |
| 10 | 17.0–21.6 | A grid of four photos (ages 7 to 10), zoomed in on the two of them. A red circle round him in every one: **SAME BOY 🔴**. Then yellow arrows: **ALWAYS ON MY LEFT 👉** 🔍 | "New classrooms. New haircuts. Same boy. Always on my left." |
| 11 | 21.6–24.7 | Age 12, on the table: her friends' pink gel pen draws a heart round them both and writes "photo bf". **PHOTO BOYFRIEND 💕** | "At twelve, my friends called him my photo boyfriend." |
| 12 | 24.7–28.5 | Age 14, close: a choppy haircut, a braces grin. **BRACES 😬**, **WORST HAIRCUT EVER** | "At fourteen, I had braces and the worst haircut of my life." |
| 13 | 28.5–29.8 | The camera slides over: Eli at 14, a big mop of curls, a green hoodie, still beside her. **STILL THERE 🙂** | "He was still there." |
| 14 | 29.8–32.4 | Age 16, the viewfinder: June at the very end of the back row, nobody on her right… **THE VERY END 👈** | "At sixteen, I stood at the very end of the row." |
| 15 | 32.4–33.5 | June at 16 in front of the backdrop, arms folded, pleased with herself. **ON PURPOSE 😏** | "On purpose." |
| 16 | 33.5–36.5 | The school's envelope, *CLASS PHOTO 2024*, opens and the print slides out | "When the photo came back… he was right next to me." |
| 17 | 36.5–37.7 | The print: a red circle round the boy right next to her, at the end of the row. **AGAIN. 😳** | "Again." |
| 18 | 37.7–40.6 | June in the corridor by the lockers, shrugging. **COINCIDENCE? 🤔** | "I thought it was the world's weirdest coincidence." |
| 19 | 40.6–43.7 | Graduation, the viewfinder: the whole class in gowns and caps against a maroon backdrop. **GRADUATION 🎓**, **THE LAST PHOTO 📸** | "Then came graduation. The last class photo." |
| 20 | 43.7–46.4 | Mr. Hale behind his camera on its tripod. **MR. HALE**. The year chip ticks from 2014 to 2026 with a little flash for every year, and his hair goes white 🔍. **EVERY SINGLE ONE 📸** | "Old Mister Hale had taken every single one." |
| 21 | 46.4–48.9 | The flash. Then Mr. Hale beckons June aside. **PULLED ME ASIDE 🤫** | "After the flash, he pulled me aside." |
| 22 | 48.9–49.7 | Mr. Hale, close, in the gym. **12 YEARS 🗓️** | (Hale) "Twelve years…" |
| 23–26 | 49.7–55.0 | The same moment, four times, in four years: Eli at 6, 10, 14 and 17 whispering to Mr. Hale, his hair a little greyer each time 🔍. At 17 Eli is taller than him. **ELI · AGE 6 / 10 / 14 / 17**. **HE ASKED 🤫**, then a speech bubble: *"please put me next to June"* | (Hale) "…that boy has asked me the same thing. Please, put me next to June." |
| 27 | 55.0–56.3 | The wall again, a red circle in every photo. **EVERY. SINGLE. YEAR.** | "Every single year." |
| 28 | 56.3–57.9 | The camera dives into the first photo, the age 6 one: the little boy in the green vest, looking at her. **SINCE HE WAS 6** | "Since he was six." |
| 29 | 57.9–60.5 | Outside in the sun, by the brick wall: Eli in his cap and gown, and she walks in. **ELI 🎓** | "I found Eli outside, in his cap and gown." |
| 30 | 60.5–62.3 | Eli, close, a hand up to his cap, shy. **TOO SHY 🙈** | (Eli) "I was too shy to talk to you." |
| 31 | 62.3–63.6 | Eli, close, a small smile, blushing | (Eli) "So I made sure I was in every picture." |
| 32 | 63.6–64.9 | June, close, blushing, a hand on her heart. **EVERY PICTURE 📸** | (the same line) |
| 33 | 64.9–68.5 | On the school steps June asks Mr. Hale, pointing at his camera; he nods, smiling. **A FAVOR 🤞** | "So for the last photo, I asked Mister Hale for a favor too." |
| 34 | 68.5–69.8 | The viewfinder, outside: just the two of them, by the oak tree. She turns to look at him 🔍. The flash. **JUST THE TWO OF US** | "Just the two of us." |
| 35 | 69.8–76.1 | The last print drops onto the wall and is pinned up beside the other 13: *JUNE + ELI · 2026*. A pink heart is drawn round it. **I ASKED ❤️** Then the **END CARD**: the camera pulls back to the whole wall, the picture dims. *"The Class Photos" 📸 · "12 years. 13 photos. 1 boy." · "Tag the person who's" · "in all your photos 👀"* | "This time, I was the one who asked." |

### Hidden clues (for the pinned comment and replies)

1. **Eli is looking at her in every photo.** In all 13 class photos everyone looks at the camera except Eli, who is turned towards June. You can see it from the first close-up at age six.
2. **The last photo is reversed.** In the photo she asked for, Eli finally looks at the camera, and June is the one looking at him.
3. **Always on her left.** In every photo he stands on her left, which is the right of the picture. At sixteen she took the very end of the back row, and he was simply in the next spot along.
4. **He always wears green**: the vest at six, the dinosaur tee, the hoodies, the polo, the plaid shirt, even the tie under his gown. It's how you can find him on the wall before the circles do.
5. **Mr. Hale's hair.** It goes from grey to white across the "every single one" counter, and in the whisper montage it is greyer when Eli is 6 than when he is 17.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hushed hook, *"Again."*, *"Since he was six."* and the last line sit a little hotter |
| Ambience | The corkboard and the prints: a quiet room. The photo shoots when she's small: a classroom of kids chattering. The corridor: the same, far off, with an echo. The graduation gym: a hall full of people; after the flash it falls away while he pulls her aside. The whispers: the gym, softer. Outside after the ceremony: a summer breeze and birds. All of it steps back under each line |
| Music | An original score (`tools/compose_photos.py` → FluidSynth → hall reverb), placed on the word cues. **A growing-up theme** in G major that starts on a music box when she's six and grows up with her, until the whole orchestra plays it for the last photo.<br>• hook: a ping for every circled photo, climbing; strings and choir swelling into a hit on "twelve years."<br>• age 6: the theme on the music box and celesta; a plink for the missing teeth; a bell and a held chord for "Eli."<br>• 7 8 9 10: four hits that climb (G, A minor, B minor, C) with a ticking pulse between them<br>• the montage: a light pop groove; it stops dead for "Same boy."; an "ooh" from the choir for "photo boyfriend"<br>• braces: a sheepish tiptoe, then a comic pizzicato fall for the worst haircut; warm again for "He was still there."<br>• sixteen: a sneaky pizzicato walk in E minor; a wink on "On purpose."<br>• the envelope: tremolo strings climb; a hush; a hit on "Again."<br>• coincidence: a shrugging pizzicato and a question-mark chord; a riser<br>• graduation: a brass fanfare; then a ping for every year Mr. Hale took the photo, climbing<br>• the flash: a hit, then everything falls away to one high note<br>• the reveal: the theme on the piano alone, in E minor; a music-box ping for each whisper (6, 10, 14, 17); the strings come in on "Please"<br>• "Since he was six.": the big landing, just after "six."<br>• outside: the theme in full on celesta, music box and strings; a sparkle for "every picture"<br>• the favor: a playful pizzicato pulse, a wink<br>• the last photo: a riser into the flash and the biggest hit of the film, the theme flying on the glockenspiel; a ping for the pin, a sparkle for the heart; the end card on the music box |
| SFX | Procedural (`tools/make_sfx_photos.py`): a camera shutter, a flash charging, and the flash firing. Also used: from *The Rival*, a marker squeak for every red circle, the prints slamming down, the classroom, the graduation crowd, the giggles and the cheer; from *The Umbrella Girl*, the whoosh, swish, boom, riser and pen; from *The Secret Santa*, the envelope and the photo sliding out, the sparkle and the stamps; from *The Blinking Lights*, the quiet room; from *The Last Train*, the summer afternoon; from *The Lost Ring*, the glint; from *The Red Thread*, the pin; from *The Snow Heart*, the zoom; from *The Wrong Number*, the speech bubble's pop. Every flash in the picture is heard: the whine, the shutter, the pop. Mr. Hale's 12 years are 13 shutter clicks |
| Master | `tools/mix_photos.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, the music's mid band dipped while someone is speaking, and further ducking under the key lines; then the gain set in numpy with a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures −14.0 LUFS, −1.8 dBTP) |

## Upload text

**Title:** The same boy was next to me in EVERY class photo… 📸 #shorts

**Description:**
For 12 years, the same boy stood next to me in every single class photo. I thought it was a coincidence… until graduation day, when the photographer told me the truth. 📸
An animated short story. Tag the person who's in all your photos 👀
Voices are AI-generated (Kokoro text-to-speech).
#shorts #classphoto #graduation #storytime #animation #plottwist #shortfilm #wholesome #romance #childhoodfriends #schoolmemories #lovestory

**Pinned comment:** "Go back and look at the class photos 👀 Everyone is looking at the camera… except Eli. He's looking at HER. In every single one, since he was 6 🥹 And in the last photo, the one she asked for, it's reversed: he finally looks at the camera, and she's the one looking at him ❤️"
