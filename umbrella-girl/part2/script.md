# The Umbrella Girl ☂️, Part 2: "The Note"

- **Format:** YouTube Short, 9:16, 1080×1920, about 60 s
- **Narrator:** Maya, in the first person, soft and intimate. The voice is Kokoro `af_heart`, a free open-source AI voice made locally; it is not the same voice as Part 1
- **Made for new viewers too:** the hook works without Part 1, and a 13-second "PREVIOUSLY" recap, built from real Part 1 shots, explains the story before anything new happens.
- **Sets up Part 3:** his last note says *"You still don't remember me… do you?"* and the end card asks *"Why would she remember him?"*

## Voiceover

The bracketed tags are delivery directions and are not spoken.

> [whispering] I left him three words... [excited] and he wrote back.
> [softly] If you're new: every time it rained, someone left an umbrella at my bus stop.
> It was a boy across the street. Soaked. Every single time.
> Then my bus came... and he was gone.
> So I tied a note to the handle. "Who are you?"
> The next morning, the umbrella was back... with an answer.
> [tenderly] "Someone who likes the way you smile at the rain."
> We wrote all week. "Why are you always soaked?" "I only have one umbrella."
> [pause] Then his last note said... [quietly] "You still don't remember me... do you?"
> After that, three rainy days. No umbrella. No notes. No him.
> On the fourth day, I ran into the café across the street...
> [breathless] and the boy behind the counter... was him.

That is 131 words; spoken, it runs from 0.25 s to 53.3 s. The text is also in `audio/voiceover_script.txt`.

**Recording:** `tools/tts_kokoro.py` speaks the script one sentence at a time with Kokoro (`af_heart`, speed 0.92, slower on the last note and on "was him") and places each sentence with a pause chosen for the story. Because it places the sentences itself, every sentence start is exact; word times inside a sentence are estimated from the pauses in the audio and each word's length. Output: `audio/voiceover.wav` and `audio/voiceover_words.json`.

The edit is **cued by these words**, not by fixed seconds: every cut is `at("some phrase")` in `toon_edit.py`. To swap in another voice (ElevenLabs, or your own), replace `voiceover.wav` and `voiceover_words.json` (format `[word, start, end]`) and every shot re-times itself.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut, and 🔍 marks a hidden clue.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.3 | **HOOK.** Lightning and thunder. A note tied to the wooden umbrella handle with red string; *"Who are you?"* is written in her handwriting. On-screen text: *"She left him a note… 💌"* · "THE UMBRELLA GIRL · PART 2". 🔍 A small **"M" is carved into the handle** | "I left him three words…" |
| 2 | 2.3–4.1 | His reply (a lined notebook page) slides in over hers and starts writing itself. Text: *"…and he wrote back 😳"* | "…and he wrote back." |
| 3 | 4.1–17.6 | **PREVIOUSLY ⏪.** A washed-out recap of real Part 1 shots: the umbrella on the bench, Maya finding it, the soaked boy under the lamp, the red-circle flashback, bus 14 pulling in, the empty spot | "If you're new: every time it rained… Then my bus came… and he was gone." |
| 4 | 17.6–19.8 | **NOW ☔.** A grey rainy morning. Maya ties a note to the umbrella on the bench | "So I tied a note to the handle." |
| 5 | 19.8–21.1 | Close-up of the note as "Who are you?" writes itself on, word by word | "Who are you?" |
| 6 | 21.1–24.0 | Time-lapse from night to morning. Her note is gone, a blur passes the bench, and the umbrella is back with a new note. 🔍 **The blur wears a café apron.** 🔍 The café's chalkboard sign across the street is in **his handwriting** | "The next morning, the umbrella was back…" |
| 7 | 24.0–25.3 | Maya arrives and sees the new note: surprise, then a smile | "…with an answer." |
| 8 | 25.3–26.9 | His note writes on in neat blue ink, with a little umbrella doodle | "Someone who likes the way you smile…" |
| 9 | 26.9–28.3 | Close-up: she blushes and smiles | "…at the rain." |
| 10 | 28.3–29.9 | Notes pile up, one a day (MON, TUE, WED, THU): *"Do you like the rain?" / "Only at this bus stop." / "What's your name?" / "Guess."* | "We wrote all week." |
| 11 | 29.9–31.7 | Her note writes on | "Why are you always soaked?" |
| 12 | 31.7–34.0 | His note, with the umbrella doodle | "I only have one umbrella." |
| 13 | 34.0–38.3 | The music drops out and a heartbeat starts. A darker note slides in slowly: *"You still don't remember me…"* | "Then his last note said… You still don't remember me…" |
| 14 | 38.3–39.9 | Close-up: she looks up from the note, searching across the street | "…do you?" |
| 15 | 39.9–42.1 | **DAY 1.** Heavy rain, and the bench is empty. 🔍 He is in the café window, in his apron | "After that, three rainy days." |
| 16 | 42.1–43.5 | **DAY 2.** The empty bench at dusk | "No umbrella." |
| 17 | 43.5–44.8 | **DAY 3.** She is soaked and alone at night | "No notes." |
| 18 | 44.8–46.2 | The empty spot under the iron lamp. 🔍 **He is watching from the café window**, next to the chalkboard sign | "No him." |
| 19 | 46.2–50.1 | **DAY 4.** She runs across the street to Café Lumen. The door opens and the bell rings | "On the fourth day, I ran into the café across the street…" |
| 20 | 50.1–52.4 | Inside, warm light. The barista has his back to us. The chalkboard menu says "rainy-day cocoa ☂ · made with love – L" | "…and the boy behind the counter…" |
| 21 | 52.4–54.0 | **TWIST.** He turns around and it's him, hair still wet. Lightning, then a full orchestral hit | "…was him." |
| 22 | 54.0–54.8 | Her face, eyes filling with tears | — |
| 23 | 54.8–56.1 | In slow motion the mug slips from his hands and smashes behind the counter | — |
| 24 | 56.1–60.0 | **End card:** *"Why would she remember him? 🤔"* · **PART 3 ☂** · "Follow so you don't miss it" | — |

### Hidden clues (for the pinned comment and replies)

1. **The handwriting.** The chalkboard sign outside Café Lumen is in every street shot, and it is written in the same hand as his notes, with the same umbrella doodle. The menu inside is signed "– L".
2. **The apron.** The blur that brings the umbrella back at dawn is wearing the café's apron.
3. **The window.** During "DAY 1" and "No him." he is watching her from the café window.
4. **The "M".** A small M is carved into the umbrella's wooden handle and is visible in every note close-up. It pays off in Part 3: the umbrella was hers all along.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro `af_heart` (open-source TTS), EQ'd and compressed in the mix |
| Rain | Part 1's rain loop. Its level follows each shot, and it is muffled while we are inside the café |
| Music | An original score (`tools/compose_part2.py` → FluidSynth → hall reverb), placed on the word cues:<br>• a soft hook, with a music-box sparkle on "he wrote back"<br>• Part 1's theme on music box for the recap<br>• warm C major with pizzicato and celesta pings for the notes<br>• a drop-out to a single low note for the last note<br>• sparse sad piano for the three days<br>• a string swell into the twist<br>• a full chord hit on "was him", then silence while the mug falls<br>• an unresolved Esus4 under the end card |
| SFX | All procedural (`tools/make_sfx_p2.py`): paper slides, pen scribbles while notes write themselves, rewind swishes, heartbeats, a low thud on every DAY, the café door bell, a riser, a sub boom on the twist and the mug crash. Thunder, whoosh, swish and the bus are reused from Part 1 |
| Master | `tools/mix_part2.py`: music ducked under the voice, −14 LUFS integrated, −1.5 dBTP |

## Upload text

**Title:** She left him a note… he wrote back 😳☂️ (Part 2) #shorts

**Description:**
Every time it rained, a stranger left her his umbrella. So this time, she left him a note… and he wrote back. 💌 But why does he think she should remember him? 👀
Part 1 is on my channel ☂️ · Part 3 coming soon. Follow so you don't miss it!
#shorts #lovestory #romance #storytime #rain #umbrella #shortfilm #crush #animation

**Pinned comment:** "Pause on the café's chalkboard sign… whose handwriting is that? 👀☂️ (and did anyone notice the little 'M' on the umbrella?)"

**Other title ideas:**
- "He only had one umbrella… and he gave it to her 🥺☂️ #shorts"
- "The boy who left her an umbrella finally wrote back 💌 #shorts"
