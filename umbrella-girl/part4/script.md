# The Umbrella Girl ☂️, Part 4: "Why She Forgot" (her side)

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **88.4 s**. Shorts can run up to 3 minutes; her side and the Friday race to the train need the room.
- **Narrator:** Maya, in the first person. Her dad speaks two lines, and a station announcer is heard twice in the background.
  - The voices are Kokoro (free, open source, made locally): `af_heart` for Maya (her voice since Part 2), `bm_george` for her dad, `bf_emma` for the announcer.
  - They are AI voices.
- **Made for new viewers too:**
  - The hook replays Part 3's most talked-about moment (she "ran off laughing") and then flips it: from the front, she was crying.
  - Then Maya says *"If you're new:"* over a 14-second **PREVIOUSLY ⏪** recap made of real shots from Parts 1, 2 and 3.
- **Sets up Part 5 (the finale):**
  - Seat 14 is empty. A torn ticket lies at her feet: FRI 07:40, SEAT 14. He never got on.
  - End card: *"So where is Leo? 😳 · FINAL PART ☂"*.

## Voiceover

`[maya]` and `[dad]` switch the voice; the other bracketed tags are delivery notes and are not spoken.

> [maya] [quietly] He said I ran off laughing... I wasn't laughing.
> If you're new: every time it rained, a boy left an umbrella at my bus stop.
> His name is Leo. A year ago, in a storm, a girl gave him that umbrella.
> It was me.
> And on Friday, he's leaving. For good.
> [pause] But that's his side. This is mine.
> That night, I'd just come from the station.
> My dad was getting on the nine-forty train.
> [dad] [warmly] Keep it dry for me, kiddo. I'll be back for your birthday.
> [maya] He'd carved an M in the handle, so I'd never lose it.
> He never came back.
> I walked to my bus stop, crying. I didn't want his umbrella anymore.
> There was a boy there. Soaked. Shaking.
> I didn't even look at his face. I pushed the umbrella into his hands... and ran, so he wouldn't see me cry.
> I never saw him. That's why I didn't remember.
> [shaky] And for a whole year... he's been giving my dad's umbrella back to me.
> [pause] Now someone I love is getting on a train. Again.
> Wednesday. I tied one last note to the handle. "Don't get on that train."
> Thursday. The note was still there.
> And the café sign was wiped clean.
> Friday. Seven thirty-eight. I hadn't been to that station in a year.
> I ran.
> Platform three. Seat fourteen.
> [breathless] The doors were closing...
> [whispering] and seat fourteen... was empty.

That is 231 words; spoken, they run from 0.3 s to 83.8 s. The text is in `audio/voiceover_script.txt`.

**The station announcer** (two short clips in `audio/announce/`, mixed in through a tannoy filter with a hall echo):

- night: *"The nine-forty to Riverton is now departing from platform three."*
- Friday: *"Platform three. The seven-forty to Riverton is about to depart. Please stand clear of the doors."*

**Recording:**

```bash
python3 tools/tts_kokoro.py MODEL_DIR part4/audio/voiceover_script.txt part4/audio
python3 tools/tts_kokoro.py MODEL_DIR part4/audio/announce/night/voiceover_script.txt part4/audio/announce/night
python3 tools/tts_kokoro.py MODEL_DIR part4/audio/announce/friday/voiceover_script.txt part4/audio/announce/friday
```

`audio/tts.json` sets the voices, the speeds (0.97 for Maya, 0.92 for her dad) and per-sentence overrides: slower with long pauses on "I wasn't laughing.", "He never came back.", "…back to me." and "Again."; faster and breathless for "I ran. Platform three. Seat fourteen."; a slow whisper for "…was empty."

As in Parts 2 and 3, the edit is **cued by the words** (`at("phrase")`). A new recording, with its `[word, start, end]` file, re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut. 🔍 marks a hidden clue. The 1-year-ago scenes use the warm faded film look from Part 3 (gate weave, dust, scratches); the recap uses the soft "memory" look.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.2 | **HOOK.** Part 3's flashback: the yellow scarf running off into the storm. On-screen text: *"She didn't forget him…"* · "THE UMBRELLA GIRL · PART 4 · HER SIDE" | "He said I ran off laughing…" |
| 2 | 2.2–4.3 | The same moment from the front, in the rain: she is crying. Text: *"…she never **SAW** him 💔"* | "I wasn't laughing." |
| 3–10 | 4.3–18.3 | **PREVIOUSLY ⏪.** Real shots from Parts 1–3: the umbrella on the bench, him leaving it, "Hi. I'm Leo.", the storm, the girl with the umbrella, "It was me", the ticket (FRI 07:40), "For good." | "If you're new: … For good." |
| 11 | 18.3–19.6 | Today at her bus stop, the umbrella in her hands | "But that's his side." |
| 12 | 19.6–21.0 | She looks up, straight at us. **HER SIDE 💛**. A whip pan into the past | "This is mine." |
| 13 | 21.0–23.4 | **1 YEAR AGO.** Platform 3 at night in a storm. The 21:40 to Riverton, lit carriages, the station clock at 21:38, the departure board | "That night, I'd just come from the station." |
| 14 | 23.4–26.2 | Over her shoulder: her dad turns in the lit train doorway, suitcase in hand | "My dad was getting on the nine-forty train." |
| 15 | 26.2–28.5 | Her dad, a hat-and-coat silhouette against the warm carriage, waving | "Keep it dry for me, kiddo." *(dad)* |
| 16 | 28.5–30.8 | Her face, looking up at him, trying not to cry | "I'll be back for your birthday." *(dad)* |
| 17 | 30.8–34.1 | The umbrella handle: the **M** carves itself into the wood as she says it | "He'd carved an M in the handle, so I'd never lose it." |
| 18 | 34.1–35.9 | Down the line: she stands on the empty platform with the closed umbrella; the tail lights shrink into the rain | "He never came back." |
| 19 | 35.9–38.1 | She walks to the bus stop in the storm, crying | "I walked to my bus stop, crying." |
| 20 | 38.1–40.2 | She lets the umbrella tip away and the rain hits her | "I didn't want his umbrella anymore." |
| 21 | 40.2–41.5 | What she saw through the tears: a blur in the shelter | "There was a boy there." |
| 22 | 41.5–42.4 | Closer: his hoodie soaked through, head down | "Soaked." |
| 23 | 42.4–43.5 | His arms wrapped round himself, trembling | "Shaking." |
| 24 | 43.5–45.3 | Her face, eyes down; his wet back in front of us | "I didn't even look at his face." |
| 25 | 45.3–47.5 | She pushes the umbrella into his hands and steps back into the rain | "I pushed the umbrella into his hands…" |
| 26 | 47.5–49.9 | She runs; Part 3's shot again, now we know why | "…and ran, so he wouldn't see me cry." |
| 27 | 49.9–51.2 | Part 3's flashback: the boy under her umbrella, and she is gone | "I never saw him." |
| 28 | 51.2–53.2 | Today: she opens her eyes | "That's why I didn't remember." |
| 29–30 | 53.2–56.2 | Memories: the umbrella waiting on the bench at dawn (Part 2), her picking it up (Part 1) | "And for a whole year… he's been giving…" |
| 31 | 56.2–58.0 | The handle today; a tear lands on the **M** | "…my dad's umbrella back to me." |
| 32 | 58.0–59.1 | Leo behind the rainy café window | "Now someone I love…" |
| 33 | 59.1–60.6 | His ticket: FRI 07:40 | "…is getting on a train." |
| 34 | 60.6–61.8 | A year ago: the train doors slam on her dad | "Again." |
| 35 | 61.8–62.8 | **WEDNESDAY.** Dusk: the umbrella back on the bench, in the rain | "Wednesday." |
| 36 | 62.8–65.1 | She reaches down and ties one last note to the handle | "I tied one last note to the handle." |
| 37 | 65.1–66.8 | The note writes itself on as she says it: *"Don't get on that train."* | "Don't get on that train." |
| 38 | 66.8–67.7 | **THURSDAY.** Dawn: the umbrella and her note, still on the bench | "Thursday." |
| 39 | 67.7–69.2 | The note, unread and soaked through | "The note was still there." |
| 40 | 69.2–71.7 | Café Lumen's A-frame sign, wiped. 🔍 One small line is left in the bottom corner | "And the café sign was wiped clean." |
| 41 | 71.7–72.6 | **FRIDAY.** Platform 3 in the morning rain: the 07:40 waiting with its doors open | "Friday." |
| 42 | 72.6–74.0 | The station clock; the minute hand jumps to **07:38** | "Seven thirty-eight." |
| 43 | 74.0–76.3 | She stops dead at the top of the platform | "I hadn't been to that station in a year." |
| 44 | 76.3–77.2 | Tracking with her as she runs along the train | "I ran." |
| 45 | 77.2–78.2 | She runs under the PLATFORM 3 sign | "Platform three." |
| 46 | 78.2–79.5 | The seat numbers going past: 12, 13… | "Seat fourteen." |
| 47 | 79.5–81.0 | The warning light blinks; the doors slide shut in front of her | "The doors were closing…" |
| 48 | 81.0–82.8 | Through the glass: seat 14 | "…and seat fourteen…" |
| 49 | 82.8–84.6 | The train pulls out past her; 14 goes by, empty. 🔍 Something lies on the platform at her feet | "…was empty." |
| 50 | 84.6–88.4 | **End card:** *"So where is Leo? 😳"* · **FINAL PART ☂** · "Follow so you don't miss it" | — |

### Hidden clues (for the pinned comment and replies)

1. **The torn ticket.** In the last shot, a ticket torn in half lies on the platform at her feet: FRI 07:40 · SEAT 14. It is Leo's. He came to the station… and never got on.
2. **The wiped sign isn't quite clean.** In the bottom corner of Café Lumen's sign there is still one small chalk line: *"see you when it rains"*, an umbrella doodle and **"– L"**.
3. **Same platform, same train.** Her dad's 21:40 and Leo's 07:40 both leave from platform 3 for Riverton, and the clock shows two minutes to go both times (21:38 and 07:38).
4. **The "M".** In Part 3 it looked like M for Maya. It is, but her dad carved it so she would never lose the umbrella. It has been on the handle since Part 2.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro `af_heart` (Maya) and `bm_george` (her dad), EQ'd and compressed in the mix |
| Announcer | Kokoro `bf_emma` through a tannoy filter (band-pass, compression, a long hall echo), after a two-note station chime; kept low and ducked under Maya |
| Rain | Part 1's rain loop, following each shot. It is muffled inside the café and quieter under the station canopy |
| Station | A big tiled hall and a train idling at the platform, automated from the edit (only while a train is standing there); an old projector under the 1-year-ago flashback |
| Music | An original score (`tools/compose_part4.py` → FluidSynth → hall reverb), placed on the word cues:<br>• a playful run that collapses into D minor on "I wasn't laughing"<br>• Part 1's theme for the recap, a warm F on "It was me", tremolo on "Friday"<br>• D minor at the night station, F/C with celesta for her dad, a music-box ping on "M"<br>• the music drops out on "He never came back"<br>• storm piano at the bus stop, hits on "Soaked" and "Shaking", a falling pizzicato run as she runs<br>• the theme returns on "…back to me"<br>• a tremolo build and a low hit on "Again"<br>• a ticking pizzicato ostinato for the countdown, one chord per day<br>• heartbeat timpani for Friday, a driving ostinato and timpani roll up to the doors, a hit when they shut<br>• one high string note on "seat fourteen…", and an unresolved Bbmaj7♯11 on "was empty" |
| SFX | All procedural (`tools/make_sfx_p4.py`, plus Part 1–3 sounds):<br>• thunder on every lightning flash<br>• tape rewinds into the recap and into the past<br>• the knife scratching the M<br>• the night train pulling away<br>• footsteps through puddles, and running on the wet tiled platform<br>• heartbeats<br>• the door chime and warning beeps; the doors' hiss, slide and slam<br>• the station clock ticking, and the minute hand's clunk at 07:38<br>• the 07:40 pulling out: inverter whine, wheel clacks speeding up, rumble fading<br>• a single tear on the handle<br>• low booms on the big moments |
| Master | `tools/mix_part4.py`: music and busy effects ducked under the voice (deeper in the hook and the Friday climax), −14 LUFS integrated, −1.5 dBTP |

## Upload text

**Title:** She didn't forget him… she never SAW him 💔☂️ (Part 4) #shorts

**Description:**
He thought she ran off laughing that night in the storm. She was crying. 💔 Her dad had just left on the 9:40 train… and never came back. Now Leo is leaving on a train too. Friday, 07:40, platform 3, seat 14. She ran. ☂️😭
Parts 1–3 are on my channel ☂️ · FINAL PART coming soon. Follow so you don't miss it!
#shorts #lovestory #romance #storytime #rain #umbrella #shortfilm #plottwist #animation

**Pinned comment:** "Pause on the last shot… what's lying on the platform at her feet? 👀🎫 And look at the bottom corner of the café sign ☂️"

**Other title ideas:**
- "Why she forgot the boy with the umbrella 🥺☂️ (Part 4) #shorts"
- "Seat 14 was empty… 😳 (Part 4) #shorts"
