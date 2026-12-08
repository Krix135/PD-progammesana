# The Lost Ring 💍

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **106.4 s**. One video, no parts.
- **Story:** An old man, Walter, searches the same beach every morning at six with a metal detector. The teenagers on the promenade laugh at him: *"Found any treasure yet, Grandpa?"* *"Not yet."* Every day he finds something (bottle caps, coins, somebody's car keys), but never the thing he's looking for.
- **Why:** It's a ring. His wife Annie lost it in the waves here on their honeymoon in 1986, and he promised her he'd find it. For forty years she brought him coffee on the sea wall while he searched. Then last spring the coffee stopped coming. He kept looking anyway.
- **The turn:** A storm strips the beach down to the old sand, and his detector starts to sing. He digs with his bare hands. It was still there. Inside: *"W & A · Forever."*
- **Payoff:** He doesn't put it on his finger. He puts it on a chain by his heart, looks up at the sky and smiles: *"Found it, Annie. Sorry it took so long."*
- **Last line:** *"We never laughed at him again. Now every morning… I bring him his coffee."* The mug she brings him is Annie's red one.
- **Hook:** *"He searched the same beach EVERY DAY for 40 YEARS… for ONE ring 💍"*
  - Four seasons are cut on the beat: dawn, snow, rain and golden hour. Walter is on the same beach, with the same detector, every time.
  - A DAY counter rolls from #1 to **#14,610**.
- **Holding to the end:** The film keeps three open questions:
  1. What is he looking for?
  2. Why does it matter so much?
  3. Will he ever find it?

  The ring is named at 0:28. The 1986 memory explains it. The music empties out when the coffee stops coming, and the storm and the red **DAY #14,732** stamp say that the day has come. The detector "sings" at 1:09, and the find lands at 1:15.
- **Narrators:**
  - One of the teenagers who used to laugh at him tells the story.
  - Walter, Annie, young Walter and the teenager speak their own lines.
  - All of them are Kokoro voices (free, open source, made locally): `af_heart` for the narrator, `am_michael` for Walter (old and young), `af_bella` for Annie and `am_puck` for the teenager. They are AI voices.
  - In the mix, old Walter's lines are aged and the 1986 lines have a faint echo, like a memory.
- **Style:** The same 2D look as *The Umbrella Girl*, *The Paper Planes* and *The First Date*. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** *"The Lost Ring" · "Send this to someone who'd search 40 years for you 💛"*

## Voiceover

`[nar]`, `[teen]`, `[walter]`, `[annie]` and `[young]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [nar] [quietly] He searched the same beach every day... for forty years.
> Every morning at six. Same old jacket. Same metal detector.
> We used to laugh at him.
> I was one of them.
> [teen] Found any treasure yet, Grandpa?
> [walter] Not yet.
> [nar] Every day he found something. Bottle caps. Coins. Somebody's car keys.
> But never... the thing he was looking for.
> One morning, I asked him what it was.
> [walter] A ring.
> My wife lost it here... on our honeymoon.
> [nar] Nineteen eighty-six. They were playing in the waves... and it slipped off her finger.
> [annie] Walter... it's gone!
> [young] Hey. I'll find it. I promise.
> [nar] He'd been looking ever since.
> Every summer. Every winter. Every single morning.
> And every morning, she brought him coffee on the sea wall.
> Then last spring... the coffee stopped coming.
> He kept looking anyway.
> Then came the storm.
> By morning, the waves had stripped the beach... right down to the old sand.
> And his detector... started to sing.
> He dropped to his knees and dug with his bare hands.
> It was still there.
> Inside, it said... "W and A. Forever."
> He didn't put it on his finger.
> He put it on a chain... right by his heart.
> Then he looked up at the sky... and smiled.
> [walter] [crying, smiling] Found it, Annie.
> Sorry it took so long.
> [nar] We never laughed at him again.
> Now every morning... I bring him his coffee.

The voiceover is 226 words. Spoken, it runs from 0.3 s to 100.7 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 0.95 for the narrator, 0.84 for old Walter, 0.92 for young Walter, 0.98 for Annie and 1.05 for the teenager. It also sets per-sentence pauses and speeds:

- a slow hook, with a held breath after *"every day…"*;
- 1.1 s of near-silence after *"the coffee stopped coming."*, said slower;
- a long pause after *"Then came the storm."*, for the lightning;
- 1.6 s after *"started to sing."*, while the detector screams and his face changes;
- slow, broken delivery for *"Found it, Annie. Sorry it took so long."*

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it) and over the engraving, so "W & A · Forever" is read on the ring itself.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1–4 | 0.0–2.5 | **HOOK.** Four seasons cut on the beat, all on the same beach with the same lighthouse on the headland: dawn (he walks the waterline with his detector, headphones on), snow, rain and golden hour. A DAY counter rolls **#1 → #14,610**. Text: *"He searched the same beach"* · ***"EVERY DAY for 40 YEARS"*** · "THE LOST RING" | "He searched the same beach every day…" |
| 5 | 2.5–4.4 | Golden light; the camera pushes in on his face as he watches the sand. Counter lands on **DAY #14,610**. Text: *"…for ONE ring 💍"* | "…for forty years." |
| 6 | 4.4–6.1 | From the sea wall at dawn: an empty beach, one tiny figure at the waterline. **6:00 AM** | "Every morning at six." |
| 7 | 6.1–7.5 | Tilt up from his boots: the old waxed jacket, cap and headphones | "Same old jacket." |
| 8 | 7.5–9.4 | Close: the coil sweeps low over the sand, beeping faintly | "Same metal detector." |
| 9 | 9.4–11.2 | The promenade: three teenagers at the railing laughing and filming, while he walks past below them, out of focus | "We used to laugh at him." |
| 10 | 11.2–13.0 | Push in on the girl in the yellow hoodie, laughing; the laugh fades a little | "I was one of them." |
| 11 | 13.0–15.1 | The boy in the red cap shouts down, phone up | "Found any treasure yet, Grandpa?" *(teen)* |
| 12 | 15.1–16.7 | Walter looks up at them, smiles, and goes back to the sand | "Not yet." *(Walter)* |
| 13 | 16.7–18.5 | The detector's meter: the needle jumps and the LEDs flicker | "Every day he found something." |
| 14–16 | 18.5–22.4 | His open palm, one find at a time: a rusty bottle cap, two coins, somebody's car keys | "Bottle caps. Coins. Somebody's car keys." |
| 17 | 22.4–23.5 | His bucket: forty years of caps, coins, nails and keys | "But never…" |
| 18 | 23.5–25.5 | Wide: a small figure alone at the waterline | "…the thing he was looking for." |
| 19 | 25.5–28.2 | The narrator (yellow hoodie) stands beside him on the sand and asks; he stops sweeping and turns to her | "One morning, I asked him what it was." |
| 20 | 28.2–29.6 | Walter, close | "A ring." *(Walter)* |
| 21 | 29.6–31.7 | He turns to the sea; his eyes fill | "My wife lost it here…" *(Walter)* |
| 22 | 31.7–33.6 | Over his shoulder, out to sea, pushing in… into a white flash | "…on our honeymoon." *(Walter)* |
| 23 | 33.6–35.3 | **1986** (warm, faded film). The same beach: striped umbrellas, swimmers, and two young people in the waves. **SUMMER 1986** 🔍 the same lighthouse | "Nineteen eighty-six." |
| 24 | 35.3–37.0 | Annie and young Walter splash each other, laughing | "They were playing in the waves…" |
| 25 | 37.0–38.9 | Close: her hand in the surf; the ring slides off her finger, glints once, and is gone under the foam | "…and it slipped off her finger." |
| 26 | 38.9–41.1 | Annie, looking at her bare hand, about to cry | "Walter… it's gone!" *(Annie)* |
| 27 | 41.1–43.2 | Young Walter takes her by the shoulders | "Hey. I'll find it." *(young Walter)* |
| 28 | 43.2–45.1 | The two of them; she smiles through tears. **DAY #1** | "I promise." *(young Walter)* |
| 29 | 45.1–46.9 | A flash, and a match cut to old Walter on the same beach at dawn; the counter starts rolling | "He'd been looking ever since." |
| 30–34 | 46.9–50.8 | Summer crowds, then snow, then rain, grey and dawn, one per beat. The counter races to **#14,610** | "Every summer. Every winter. Every single morning." |
| 35 | 50.8–52.6 | The sea wall at dawn: Annie (white curls, red cardigan) sits on the coping with a thermos and two mugs. Down on the beach he waves up at her | "And every morning, she brought him coffee…" |
| 36 | 52.6–54.3 | Close: the thermos, her red mug and his blue one, steaming | "…on the sea wall." |
| 37 | 54.3–55.9 | The same wall, the same framing, a grey day. She's gone. 🔍 Where she sat: a small bunch of flowers and her red mug | "Then last spring…" |
| 38 | 55.9–58.5 | Close: her red mug, empty and cold, and the flowers | "…the coffee stopped coming." |
| 39 | 58.5–60.7 | Rain. He walks the beach alone, head down | "He kept looking anyway." |
| 40 | 60.7–63.1 | **THE STORM.** Night, huge breakers, lashing rain, the lighthouse beam; lightning strikes on "storm" | "Then came the storm." |
| 41 | 63.1–65.8 | The morning after: the beach scoured to dark old sand, wrack and driftwood, a low sun. He walks in. **DAY #14,732** (red) | "By morning, the waves had stripped the beach…" |
| 42 | 65.8–67.7 | The coil over the dark old sand, pebbles and broken shells | "…right down to the old sand." |
| 43 | 67.7–69.1 | The meter: the needle climbs and the beeps come faster and faster | "And his detector…" |
| 44 | 69.1–70.5 | The needle hits the red, and every LED lights up | "…started to sing." |
| 45 | 70.5–71.7 | His face: brows up, mouth open | — |
| 46 | 71.7–73.1 | He falls to his knees in the sand | "He dropped to his knees…" |
| 47 | 73.1–75.3 | From above: two old hands clawing at the wet sand, sand flying 🔍 his own wedding ring is still on his left hand | "…and dug with his bare hands." |
| 48 | 75.3–77.3 | **THE FIND.** A fingertip brushes the sand away: a gold ring, glinting | "It was still there." |
| 49 | 77.3–78.8 | He holds it up against the rising sun, with the sun right in the middle of it | "Inside, it said…" |
| 50 | 78.8–82.0 | Inside the band, the engraving turns into view: ***W & A · Forever*** | "W and A. Forever." |
| 51 | 82.0–83.7 | Her ring comes up to his ring finger, next to his own ring… and stops | "He didn't put it on his finger." |
| 52 | 83.7–85.2 | His hands hold a thin chain; the ring slides down it | "He put it on a chain…" |
| 53 | 85.2–87.1 | Walter, the ring on the chain on his chest, his hand over it | "…right by his heart." |
| 54 | 87.1–88.0 | He looks up | "Then he looked up…" |
| 55 | 88.0–89.0 | His point of view: the sky after the storm, sun breaking through, gulls | "…at the sky…" |
| 56 | 89.0–90.8 | He smiles, eyes wet | "…and smiled." |
| 57 | 90.8–92.6 | Closer: a tear runs down | "Found it, Annie." *(Walter)* |
| 58 | 92.6–95.6 | From behind: one old man at the edge of the sea, looking up into the light | "Sorry it took so long." *(Walter)* |
| 59 | 95.6–97.7 | The teenagers at the railing: no phones, no laughing. The narrator's eyes are wet | "We never laughed at him again." |
| 60 | 97.7–106.4 | The sea wall at sunrise, from behind: the narrator and Walter sit side by side on the coping. She hands him a steaming mug 🔍 Annie's red one. **End card:** "The Lost Ring" · "Send this to someone who'd search 40 years for you 💛" | "Now every morning… I bring him his coffee." |

### Hidden clues (for the pinned comment and replies)

1. **It's the same beach.** The red-and-white lighthouse on the headland is in every beach shot, including 1986.
2. **The flowers came first.** On the empty sea wall (0:54), a small bunch of flowers and her red mug sit where Annie used to sit, before the close-up shows why the coffee stopped.
3. **He never took his own ring off.** His wedding ring is on his left hand in every close-up (the digging, the find, the chain). Hers goes on the chain, not next to his.
4. **The red mug.** The mug the narrator hands him at the end is Annie's.
5. **Day 14,732.** Forty years is 14,610 days. The storm came 122 days after the fortieth anniversary of the day she lost it.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro `af_heart` (narrator), `am_michael` (Walter, old and young), `af_bella` (Annie) and `am_puck` (the teenager), EQ'd, compressed and limited in the mix:<br>• old Walter's lines are aged (a little lower, a slow tremor, a softer top), with a deeper tremor on "Found it, Annie"<br>• the teenager's shout has a slap of echo off the sea wall<br>• the 1986 lines have a faint echo, like a memory |
| Outside | The surf (louder on the sand, softer from the wall and the promenade, quieter on the close-ups), gulls on fine days, wind in the snow and the rain, the rain itself, and a storm sea with thunder. All of it steps back a little under each line |
| Music | An original score (`tools/compose_ring.py` → FluidSynth → hall reverb), placed on the word cues. Its theme is a slow, rocking tune in A minor, like waves coming in and going out. It asks a question and never answers it (each statement ends on an open E major chord), until the ring is found and it finally comes home to C major:<br>• hook: rolling piano and harp arpeggios, a pizzicato tick on every cut, a low A and a swell on "for forty years"<br>• routine: the theme on piano over pizzicato footsteps<br>• the teenagers: playful staccato pizzicato, which stops dead for "Not yet."<br>• the finds: a celesta "ding" for each one, a bare minor chord on "But never…", and the theme's unanswered last phrase on cello<br>• 1986: the theme in C major on flute, music box and harp, bright and swaying… cut off as the ring slips (a falling celesta); tremolo for "it's gone!"; the theme on piano for "I promise"<br>• ever since: a driving piano ostinato and rising strings through every summer, every winter, every single morning<br>• Annie: warm strings for the coffee on the sea wall; then almost nothing, a low note and one slow music-box phrase for the coffee that stopped coming<br>• the storm: tremolo and a timpani roll, with a crash on the lightning<br>• the find: tremolo climbing with the meter and a heartbeat on the timpani; a held high note on "started to sing"; low strings driving as he digs… and C major, everything, on "It was still there"<br>• payoff: the music box from 1986 for the engraving; the whole theme on strings, resolved at last, for the sky and "Found it, Annie"; the music box again for the coffee, closing on C |
| SFX | All procedural (`tools/make_sfx_ring.py`, plus the thunder, rain, whoosh, swish and boom from *The Umbrella Girl*, its riser, and the wind from *The Paper Planes*):<br>• a swish into each season and a thud for each DAY stamp<br>• the detector's beeps: one for each find, then faster and faster until it sings<br>• a bottle cap, coins and keys in his palm<br>• the splash and the ring dropping into the sea in 1986<br>• the thermos pouring and the mugs set down on the wall<br>• thunder and lightning; a deep hit under the red DAY #14,732<br>• his knees hitting the sand, digging, the ring's glint, the chain<br>• the coffee at the end |
| Master | `tools/mix_ring.py`: ambience automated from what each shot shows; music and busy effects ducked under the voice; then the gain set in numpy with a soft ceiling and a linear loudnorm pass, so the silences stay silent. −14 LUFS integrated, −2 dBTP |

## Upload text

**Title:** He searched the same beach every day for 40 years… 💍 #shorts

**Description:**
Every morning at six, an old man searched the same beach with a metal detector. We laughed at him. Then one morning I asked him what he was looking for… 💛
An animated short story. Send it to someone who'd search 40 years for you.
#shorts #lovestory #storytime #animation #metaldetecting #oldcouple #truelove #grandparents #wholesome #shortfilm #emotional

**Pinned comment:** "Look at the sea wall at 0:54… the flowers were there before you knew why the coffee stopped 💐 And did you notice he never took his own ring off? He put hers on a chain, right by his heart 💍 Who would you search 40 years for? 💛"

**Other title ideas:**
- "We laughed at the old man with the metal detector. Then he told us what he was looking for 💍 #shorts"
- "Day #14,732: his detector finally started to sing… 😭💍 #shorts"
