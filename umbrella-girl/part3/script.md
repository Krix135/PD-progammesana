# The Umbrella Girl ☂️, Part 3: "It Was Never My Umbrella" (his side)

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **77.7 s**. Shorts can run up to 3 minutes, and the flashback needs the room.
- **Narrator:** Leo, the boy, in the first person. Maya speaks two lines.
  - The voices are Kokoro (free, open source, made locally): `am_fenrir` for Leo and `af_heart` for Maya, which is Maya's voice from Part 2.
  - They are AI voices.
- **Made for new viewers too:**
  - The hook (a mug smashing in slow motion) needs no context.
  - Then Leo says *"If you're new:"* over a 10-second **PREVIOUSLY ⏪** recap made of real Part 1 and Part 2 shots.
- **Sets up Parts 4–5:**
  - A one-way train ticket: Friday 07:40, NO RETURN. *"On Friday, I'm leaving. For good."*
  - End card: *"Will she let him go? 💔 · PART 4"*. Part 4 is Maya's side of the storm night (see `../SERIES.md`).

## Voiceover

`[leo]` and `[maya]` switch the voice; the other bracketed tags are delivery notes and are not spoken.

> [leo] [quietly] She thinks I started this... She has no idea.
> If you're new: every time it rained, I left an umbrella at her bus stop.
> She left me a note. I wrote back.
> Then she ran into my café... and found me.
> But this didn't start with me. It started one year ago.
> Worst day of my life. New city. Soaked. Bus fourteen didn't even stop.
> Then someone held an umbrella over me.
> A girl in a yellow scarf. She pushed it into my hands... and ran off, laughing, into the rain.
> I never saw her face. Just the scarf... and one letter, carved in the handle. M.
> I came back to that stop every day. She never did.
> So I took a job at the café across the street... and waited.
> Months later, it rained. And there it was... the yellow scarf.
> She didn't remember me. And I didn't know how to tell her.
> So every time it rained... I gave it back.
> [firmly] It was never my umbrella. It was always hers.
> [maya] [shaky, tearful] That night in the storm... that was you?
> [leo] [softly] Hi. I'm Leo.
> [pause] What I didn't tell her... is that on Friday, I'm leaving. For good.

That is 196 words; spoken, they run from 0.3 s to 73.3 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 tools/tts_kokoro.py MODEL_DIR part3/audio/voiceover_script.txt part3/audio
```

`tools/tts_kokoro.py` reads `audio/tts.json` from next to the script. That file sets:
- the voice for each speaker tag;
- the speed (0.95 for Leo, 0.88 for Maya);
- the pause after each kind of punctuation;
- per-sentence overrides: slower and with longer pauses on "M.", "It was always hers.", "I'm Leo." and "For good.".

As in Part 2, the edit is **cued by the words** (`at("phrase")`). A new recording, with its `[word, start, end]` file, re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut. 🔍 marks a hidden clue. The 1-year-ago flashback uses a warm, faded film look with gate weave, dust and scratches.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.2 | **HOOK.** Part 2's last moment in slow motion: the mug slips from his hands and smashes; freeze frame. On-screen text: *"He wasn't giving her / an umbrella… ☂"* · "THE UMBRELLA GIRL · PART 3 · HIS SIDE" | "She thinks I started this…" |
| 2 | 2.2–3.9 | The umbrella's wooden handle at night, lit by lightning, with the carved **M**. Text: *"…he was giving it **BACK** 😳"* | "She has no idea." |
| 3–9 | 3.9–14.6 | **PREVIOUSLY ⏪.** Real shots from Parts 1 and 2: the umbrella on the bench, him leaving it, the dawn blur, her note, his reply, her run to the café, "it's him" | "If you're new: … and found me." |
| 10 | 14.6–16.5 | **NOW.** Behind the counter, he can't move. 🔍 A ticket sticks out of his apron pocket | "But this didn't start with me." |
| 11 | 16.5–18.5 | A rewind whip into a storm. **1 YEAR AGO** stamp. The empty bus stop, a boy alone, lightning | "It started one year ago." |
| 12 | 18.5–20.0 | Close-up: head down, shivering | "Worst day of my life." |
| 13 | 20.0–21.0 | His point of view: a street he doesn't know, in the storm | "New city." |
| 14 | 21.0–22.0 | Extreme close-up: water running down his face | "Soaked." |
| 15 | 22.0–24.2 | Bus 14 roars past without stopping and throws a wall of puddle water over him | "Bus fourteen didn't even stop." |
| 16 | 24.2–27.0 | The rain stops falling on him: an umbrella has moved over his head, held by a hand in a coat sleeve with a yellow scarf tail | "Then someone held an umbrella over me." |
| 17 | 27.0–28.8 | Over her shoulder: a girl seen only from behind, the yellow scarf, sharing her umbrella. 🔍 **Maya's tote bag and boots** | "A girl in a yellow scarf." |
| 18 | 28.8–30.7 | She pushes the umbrella into his hands and steps back into the rain | "She pushed it into my hands…" |
| 19 | 30.7–33.0 | She runs off across the street, scarf flying; he stands holding her umbrella | "…and ran off, laughing, into the rain." |
| 20 | 33.0–34.6 | Close-up under the umbrella: he stares after her and slowly smiles | "I never saw her face." |
| 21 | 34.6–36.1 | Far away under the street lamp, the yellow scarf, then only rain | "Just the scarf…" |
| 22 | 36.1–39.4 | The handle; push in on the carved **M** with a flash of lightning | "…and one letter, carved in the handle. M." |
| 23 | 39.4–41.7 | Time-lapse at the stop: day, dusk, night, rain, day. He holds the closed umbrella and waits | "I came back to that stop every day." |
| 24 | 41.7–43.1 | Alone at night, leaves falling | "She never did." |
| 25 | 43.1–46.2 | His hand chalks the café's sign: "Rainy-day cocoa", an umbrella doodle, 🔍 **"– L"** | "So I took a job at the café across the street…" |
| 26 | 46.2–47.5 | Across the street, he waits in the café window; the stop is empty | "…and waited." |
| 27 | 47.5–49.1 | **THIS AUTUMN 🍂.** The rain comes back | "Months later, it rained." |
| 28 | 49.1–50.5 | A girl walks into the shelter with no umbrella | "And there it was…" |
| 29 | 50.5–52.1 | Close on her: Maya, the yellow scarf | "…the yellow scarf." |
| 30 | 52.1–53.6 | Him behind the rainy café window, a mug in his hands | "She didn't remember me." |
| 31 | 53.6–55.6 | He looks down at her umbrella | "And I didn't know how to tell her." |
| 32 | 55.6–57.5 | Dawn: in his apron, he leans her umbrella on the bench and goes | "So every time it rained…" |
| 33 | 57.5–59.1 | Part 1 again, from his side: she picks it up | "I gave it back." |
| 34 | 59.1–60.9 | **TWIST.** The handle on the café counter. **NOW ☕** | "It was never my umbrella." |
| 35 | 60.9–62.9 | Maya looks down at it… and it lands | "It was always hers." |
| 36 | 62.9–64.7 | Her memory, in flashes: the soaked boy under her umbrella | "That night in the storm…" *(Maya)* |
| 37 | 64.7–66.3 | Her eyes fill with tears | "…that was you?" *(Maya)* |
| 38 | 66.3–68.8 | He smiles for the first time. 🔍 The ticket is still in his pocket | "Hi. I'm Leo." |
| 39 | 68.8–70.4 | Close on the apron pocket and the ticket | "What I didn't tell her…" |
| 40 | 70.4–72.5 | The ticket: CITY RAIL · ONE WAY · **FRI 07:40** · PLATFORM 3 · 🔍 **SEAT 14** · NO RETURN | "…is that on Friday, I'm leaving." |
| 41 | 72.5–74.0 | His face; the smile is gone | "For good." |
| 42 | 74.0–77.7 | **End card:** *"Will she let him go? 💔"* · **PART 4 ☂** · "Follow so you don't miss it" | — |

### Hidden clues (for the pinned comment and replies)

1. **Her tote bag and boots.** The girl in the flashback is seen only from behind, but she carries Maya's tote bag and wears her boots, not just the scarf.
2. **The "M".** It has been on the handle since Part 2. M is for Maya: it was her umbrella all along.
3. **The ticket.** It is already sticking out of his apron pocket in the "NOW" shot and when he says "I'm Leo", before it is shown.
4. **SEAT 14.** His seat on the train has the same number as her bus.
5. **"– L".** He chalks the café sign in the flashback. That is the "– L" on the menu in Part 2, and in this part he finally says his name.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro `am_fenrir` (Leo) and `af_heart` (Maya), EQ'd and compressed in the mix |
| Rain | Part 1's rain loop, following each shot. It is muffled inside the café, and it drums on the umbrella's nylon while she holds it over him (and in her memory of it) |
| Film | An old projector purrs under the whole 1-year-ago flashback |
| Music | An original score (`tools/compose_part3.py` → FluidSynth → hall reverb), placed on the word cues:<br>• a drone and a rising string harmonic while the mug falls, and a hit on the smash<br>• Part 1's theme on music box for the recap<br>• D minor storm piano, with a stinger when the bus drenches him<br>• a warm F major swell and celesta when the umbrella covers him<br>• a playful pizzicato run as she runs off<br>• a music-box ping on "M."<br>• a patient ostinato while he waits, lighter for the café job<br>• Part 1's theme returning and building "this autumn"<br>• a full hit on "It was never my umbrella", landing on "…hers"<br>• a warm chord and music box on "Leo"<br>• a low drone and tremolo strings for the ticket<br>• an unresolved Bbmaj7♯11 under the end card |
| SFX | All procedural (`tools/make_sfx_p3.py`, plus Part 1 and 2 sounds):<br>• the slow-motion mug crash (Part 2's, pitched down)<br>• thunder on every lightning flash<br>• tape rewinds into the recap and into the past<br>• bus 14 and the splash<br>• the umbrella opening<br>• her footsteps running through puddles<br>• chalk on the slate<br>• time-lapse swishes<br>• heartbeats<br>• the ticket<br>• low booms on the big moments |
| Master | `tools/mix_part3.py`: music ducked under the voice, −14 LUFS integrated, −1.5 dBTP |

## Upload text

**Title:** He wasn't giving her an umbrella… he was giving it BACK 😳☂️ (Part 3) #shorts

**Description:**
Every time it rained, he left her an umbrella. But one year ago, on the worst night of his life, a girl in a yellow scarf gave it to him first… 😳☂️ And now he's leaving on Friday. 💔
Parts 1 & 2 are on my channel ☂️ · Part 4 coming soon. Follow so you don't miss it!
#shorts #lovestory #romance #storytime #rain #umbrella #shortfilm #plottwist #animation

**Pinned comment:** "Look at the girl in the flashback… whose tote bag is that? 👀 And check his apron pocket when he says 'I'm Leo' 🎫☂️"

**Other title ideas:**
- "It was never his umbrella… 🥺☂️ (Part 3) #shorts"
- "The boy with the umbrella finally tells his side 😳 #shorts"
