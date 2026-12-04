# The Umbrella Girl ☂️, Part 5 (the finale): "The Last Rain"

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **94.4 s**. Shorts can run up to 3 minutes; the finale needs both sides of Friday morning and the ending.
- **Narrators:** Leo tells his side (Friday morning, the station), then Maya tells hers (the bus stop). They speak to each other for the first time at the end. Her dad's line from Part 4 comes back once, far away.
  - The voices are Kokoro (free, open source, made locally): `am_fenrir` for Leo (his voice since Part 3), `af_heart` for Maya (since Part 2).
  - They are AI voices.
- **Made for new viewers too:**
  - The hook re-frames Part 4's last shot: the train pulls out, seat 14 is empty, Maya is alone on the platform, and then the camera pulls back to show Leo standing right behind her.
  - Then Leo says *"If you're new:"* over a 15-second **PREVIOUSLY ⏪** recap made of real shots from Parts 1–4.
- **The ending:** No cliffhanger. The rain stops falling on her, she turns around and finally sees him, and Part 1's music resolves for the first time on the last line. End card: *"The Umbrella Girl · THE END ☂ · Watched all 5? 💛 Comment ☂"*.

## Voiceover

`[leo]` and `[maya]` switch the voice; the other bracketed tags are delivery notes and are not spoken.

> [leo] [quietly] Seat fourteen was empty... because I was standing right behind her.
> If you're new: every time it rained, I left an umbrella at her bus stop.
> It was hers. She gave it to me in a storm, a year ago...
> [maya] the night my dad got on a train... and never came back.
> [leo] And today, I had a ticket. Seat fourteen.
> [pause] Six fifty this morning. Her umbrella was on the bench... with a note.
> "Don't get on that train."
> I didn't even know her name. Just one letter. M.
> I thought she just felt sorry for me. So I went anyway.
> Seven thirty-eight. The doors were open. I almost got on.
> Then I heard someone running.
> A yellow scarf ran right past me.
> She didn't see me. She never does.
> So I tore my ticket in half.
> The doors closed... and I was three steps behind her.
> But before I could say a word... she ran. Just like a year ago.
> [pause] This time, I knew where she was going.
> [maya] I went back to the only place I knew.
> For the first time... there was no umbrella on the bench.
> Bus fourteen came. I didn't get on.
> I just stood there in the rain... like he did, a year ago.
> [pause] And then the rain stopped falling on me.
> [leo] [softly] I think this is yours.
> [maya] [shaky] It's you.
> [leo] Hi. I'm Leo.
> [maya] I'm Maya.
> [leo] [smiling] M...
> *(her dad, from Part 4, far away: "Keep it dry for me, kiddo.")*
> [maya] Every time it rained, someone left me an umbrella.
> This time... I stayed to find out who.

That is 246 words; spoken, they run from 0.3 s to 88.7 s. The text is in `audio/voiceover_script.txt`. Her dad's line is not re-recorded: the mix takes it from `part4/audio/voiceover.wav` (26.3–28.3 s) and plays it through a thin, echoing "memory" filter.

**Recording:**

```bash
python3 tools/tts_kokoro.py MODEL_DIR part5/audio/voiceover_script.txt part5/audio
```

`audio/tts.json` sets the voices, the speeds (0.95 for Leo, 0.97 for Maya) and per-sentence overrides: a quiet hook; long pauses after "...behind her.", "...on the bench." and "...a year ago."; faster for "Then I heard someone running. A yellow scarf ran right past me."; a soft, slow "I think this is yours."; and a 2.7 s pause after "M..." to leave room for her dad's line.

As in Parts 2–4, the edit is **cued by the words** (`at("phrase")`). A new recording, with its `[word, start, end]` file, re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut. 🔍 marks a hidden clue. The recap uses the soft "memory" look; the 1-year-ago flashbacks use the warm faded film look from Parts 3 and 4.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.1 | **HOOK.** Part 4's last shot: the 07:40 pulls out, seat 14 goes by empty, Maya alone on platform 3. Text: *"Seat 14 was empty…"* · "THE UMBRELLA GIRL · FINAL PART" | "Seat fourteen was empty…" |
| 2 | 2.1–5.0 | The camera pulls back and racks focus: Leo is in the foreground, from behind, with his suitcase and her umbrella. 🔍 Her note is still tied to the handle. Text: *"…because he was **RIGHT THERE** 😭"* | "…because I was standing right behind her." |
| 3–10 | 5.0–20.0 | **PREVIOUSLY ⏪.** Real shots from Parts 1–4: the umbrella on the bench, him leaving it, it was hers, the storm, her dad in the train doorway, the tail lights going away, the ticket, seat 14 | "If you're new: … Seat fourteen." |
| 11 | 20.0–23.4 | **FRIDAY 06:50.** Dawn at the bus stop: Leo with his suitcase; her umbrella on the bench | "Six fifty this morning. Her umbrella was on the bench…" |
| 12 | 23.4–24.5 | Closer: a note tied to the handle | "…with a note." |
| 13 | 24.5–26.2 | The note, damp, the ink starting to run: *"Don't get on that train."* | "Don't get on that train." |
| 14 | 26.2–27.8 | Leo reading it | "I didn't even know her name." |
| 15 | 27.8–30.2 | The handle: the **M** | "Just one letter. M." |
| 16 | 30.2–32.3 | His face: he thinks she's only being kind | "I thought she just felt sorry for me." |
| 17 | 32.3–33.8 | He takes the umbrella and walks off with his suitcase; the bench is empty | "So I went anyway." |
| 18 | 33.8–35.2 | Part 4's station clock: the minute hand jumps to **07:38** | "Seven thirty-eight." |
| 19 | 35.2–36.5 | The 07:40 at platform 3, doors open; Leo in front of car 2 | "The doors were open." |
| 20 | 36.5–38.2 | He steps toward the door | "I almost got on." |
| 21 | 38.2–39.8 | Close: he turns his head | "Then I heard someone running." |
| 22 | 39.8–42.1 | A yellow scarf blurs right past him in the foreground | "A yellow scarf ran right past me." |
| 23 | 42.1–44.7 | His face as she runs on down the train | "She didn't see me. She never does." |
| 24 | 44.7–46.9 | Insert: his hands tear the ticket in half (FRI 07:40 · SEAT 14) | "So I tore my ticket in half." |
| 25 | 46.9–48.3 | Part 4's doors closing; now we know he isn't inside | "The doors closed…" |
| 26 | 48.3–50.4 | The train pulls out: Maya on the platform, Leo three steps behind her | "…and I was three steps behind her." |
| 27 | 50.4–52.2 | Over his shoulder: she's right there | "But before I could say a word…" |
| 28 | 52.2–53.2 | She turns and runs off down the platform | "…she ran." |
| 29 | 53.2–54.9 | Part 3's flashback: she runs off into the storm | "Just like a year ago." |
| 30 | 54.9–57.5 | Leo on the empty platform looks down at her umbrella… and up | "This time, I knew where she was going." |
| 31 | 57.5–59.8 | **HER SIDE.** She walks into the bus shelter in the rain | "I went back to the only place I knew." |
| 32 | 59.8–63.4 | The bench: for the first time, nothing on it | "For the first time… there was no umbrella on the bench." |
| 33 | 63.4–64.8 | Bus 14 pulls in beside her | "Bus fourteen came." |
| 34 | 64.8–66.2 | She doesn't move. It leaves | "I didn't get on." |
| 35 | 66.2–67.9 | She stands in the rain, soaked | "I just stood there in the rain…" |
| 36 | 67.9–70.1 | Part 3's flashback: him, soaked, at this same stop a year ago | "…like he did, a year ago." |
| 37 | 70.1–72.8 | Close on her: a navy umbrella comes over her from behind, and the rain stops | "And then the rain stopped falling on me." |
| 38 | 72.8–74.7 | She turns toward the voice | "I think this is yours." *(Leo)* |
| 39 | 74.7–76.1 | Over her shoulder: Leo, holding her umbrella over both of them. Text: *"She finally SAW him 🥺"* | "It's you." |
| 40 | 76.1–78.1 | Leo, smiling | "Hi. I'm Leo." |
| 41 | 78.1–79.4 | Maya, laughing and crying at once | "I'm Maya." |
| 42 | 79.4–80.5 | Leo: he finally knows what the M stands for | "M…" |
| 43 | 80.5–82.7 | The handle, dry under the umbrella: the M | *(her dad: "Keep it dry for me, kiddo.")* |
| 44 | 82.7–86.1 | Two people, one umbrella; she leans in | "Every time it rained, someone left me an umbrella." |
| 45 | 86.1–89.8 | Crane up over the street: the rain thins out and the day brightens | "This time… I stayed to find out who." |
| 46 | 89.8–94.4 | **End card:** "The Umbrella Girl" · **THE END ☂** · "Watched all 5? 💛" · "Comment ☂" | — |

### Hidden clues (for the pinned comment and replies)

1. **He had already read it.** In the very first shot, the umbrella in Leo's hand still has her note tied to the handle: *"Don't get on that train."* He read it at dawn, before he got to the station.
2. **The other half.** In Part 4 a torn ticket lay on the platform at her feet. In this hook Leo is holding the other half.
3. **"M".** All Leo ever knew about her was the letter on the handle. Her dad carved it (Part 4); he says it out loud once he knows her name, and her dad's voice answers.
4. **Same stop, other way round.** She stands soaked at the exact spot where he stood a year ago (Part 3), and this time he holds the umbrella over her, the way she once did for him.
5. **Fourteen.** Bus 14 leaves without her, and seat 14 left without him.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro `am_fenrir` (Leo) and `af_heart` (Maya), EQ'd and compressed in the mix; her dad's line taken from Part 4's recording and played through a thin, echoing "memory" filter |
| Announcer | Part 4's Friday announcement (*"Platform three. The seven-forty to Riverton is about to depart…"*), heard again from Leo's side of the platform, through the tannoy filter and ducked under him |
| Rain | Part 1's rain loop, following each shot. It is softer under the station canopy. Once the umbrella comes over her, the open rain drops and Part 3's rain-on-the-umbrella patter takes over; in the last shot it thins out to nothing and two birds start up |
| Station | The tiled hall and the 07:40 idling at the platform (only while it stands there), then pulling out; an old projector under the flashbacks |
| Music | An original score (`tools/compose_part5.py` → FluidSynth → hall reverb), placed on the word cues:<br>• Part 4's unresolved last chord hangs over the empty seat, then a riser lifts to F major on "right behind her"<br>• Part 1's theme for the recap; D minor under her dad; a low hit on "Seat fourteen."<br>• slow piano at dawn, Part 4's music-box motif on "Don't get on that train", a celesta ping on the "M"<br>• the clock: heartbeat timpani, a ticking pizzicato, a tremolo rising until the doors; a celesta shimmer as the yellow scarf runs past; piano alone on "She never does"<br>• a driving ostinato from "So I tore my ticket": F major at the rip, and **C major when the doors shut** (Part 4's doors landed on A minor)<br>• Part 4's falling pizzicato run on "she ran"; on "This time, I knew where she was going" the same run goes up<br>• storm piano at the bus stop; it drops away on "no umbrella"; strings build while she stands in the rain<br>• the build cuts out when the rain stops falling on her: a high C major chord and celesta<br>• the theme's first notes on "I think this is yours", a swell on "It's you", light pizzicato on "Hi. I'm Leo", a music-box "M", her dad's F major and celesta under his voice<br>• Part 1's theme one last time (Am, F, G…) and, for the first time in the series, it resolves: C major on "find out who", with the music box finishing the melody under THE END |
| SFX | All procedural (`tools/make_sfx_p5.py`, plus Parts 1–4 sounds):<br>• the train pulling out in the hook; rewinds and swishes in the recap<br>• the note's paper; the suitcase's wheels on wet paving<br>• the station clock's clunk at 07:38; her running steps on the tiles<br>• the door chime; the ticket ripping in half; the doors' hiss and slam<br>• the 07:40 leaving without him<br>• bus 14 pulling up (brake squeal, air hiss) and pulling away<br>• the swish of the umbrella coming over her; heartbeats on "It's you"<br>• birds when the rain stops |
| Master | `tools/mix_part5.py`: music and busy effects ducked under the voice (deeper on the hook, the ticket and doors, the bus-stop build and the last line), −14 LUFS integrated, −1.5 dBTP |

## Upload text

**Title:** Seat 14 was empty… because he was RIGHT behind her 😭☂️ (Final Part) #shorts

**Description:**
He tore his ticket in half. She ran to the only place she knew. And for the first time, the rain stopped falling on her. ☂️💛 The final part of The Umbrella Girl.
Watch Parts 1–4 on my channel ☂️ (playlist: The Umbrella Girl)
#shorts #lovestory #romance #storytime #rain #umbrella #shortfilm #happyending #animation

**Pinned comment:** "Pause the very first shot… what's still tied to the umbrella in his hand? 👀 He read it before he ever got to the station. Thank you for watching all 5 parts 💛 Comment ☂ if you were here since Part 1!"

**Other title ideas:**
- "He was RIGHT THERE the whole time 😭☂️ (Part 5, FINAL) #shorts"
- "The rain stopped falling on her… 🥺☂️ (The Umbrella Girl, FINAL PART) #shorts"
