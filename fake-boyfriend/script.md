# The Fake Boyfriend 🙈

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **84.6 s**. One video, no parts.
- **Story:**
  - Tess waits in a café for a blind date who doesn't come. A pushy guy sits down instead, and he won't leave.
  - So she walks up to a stranger at the next table: *"Sorry I'm late, babe!"* And the stranger plays along, a little too well.
- **The twist:** *"Nothing, Tess."* She never told him her name. Under his chair is the sunflower she'd been waiting for. He's her blind date, and he'd been too nervous to say hi.
- **The line to remember:** *"I've been trying to say hi for forty minutes."*
- **Payoff:** three years later, at their wedding, she runs in late. *"Sorry I'm late, babe!" "I got your usual."*
- **Hook:** *"I asked a STRANGER to be my BOYFRIEND. He was TOO GOOD 👀"*
  - The brief's hook is spoken almost word for word, over the moment itself: her hand on his shoulder, and his ears turning red.
  - *"And he was a little too good at it"* asks the question that the film answers.
- **Holding to the end:**
  - "Too good" is asked at 0:03, gets bigger at 0:39 (her usual) and 0:53 (her name), and is answered at 0:59.
  - The twist can be seen from 0:12, so there's a reason to watch again.
  - After the twist there are three more turns: the forty minutes from his side, the napkin, and the wedding.
  - The last line is *"I got your usual"*, and the film starts with him sliding her the cup.
- **Narrator and voices:**
  - Tess tells the story. Wes and the pushy guy speak their own lines.
  - All three are Kokoro voices (free, open source, made locally). They are AI voices.
    - Tess: `af_nova` (40%), `af_bella` (35%) and `af_sky` (25%).
    - Wes: `am_liam` (50%), `am_puck` (30%) and `am_eric` (20%).
    - The pushy guy: `am_adam` (55%) and `am_fenrir` (45%).
- **Style:** the same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** the two of them under the sunflowers, with their coffees. *"The Fake Boyfriend" · "He was the real one. 🌻" · "Would YOU have said hi? 👇"*

## Voiceover

`[tess]`, `[wes]` and `[brad]` (the pushy guy) switch the voice and are not spoken.

> [tess] I asked a stranger to pretend to be my boyfriend... and he was a little too good at it.
> Saturday. My first blind date.
> All I knew was his name, Wes, and that he'd bring a sunflower.
> Two o'clock. No sunflower.
> Two thirty. No sunflower.
> Then this guy sat down.
> [brad] Smile, gorgeous.
> [tess] I'm waiting for someone.
> [brad] Yeah. Me.
> [tess] I said no. Twice. He moved his chair closer.
> So I stood up, walked to the next table, and grabbed the first guy I saw.
> Sorry I'm late, babe!
> He dropped his spoon. His ears went red. And then...
> [wes] Hi... honey. I got your usual.
> [tess] Oat latte. Two sugars. That is my usual.
> [brad] Him? How did you two meet?
> [wes] In a café. She walked in, and I forgot how to talk.
> [tess] Wow. He was good.
> And the pushy guy? Gone.
> You saved me! What do I owe you?
> [wes] Nothing, Tess.
> [tess] I never told him my name.
> Then I saw it. Under his chair. A sunflower.
> Wes?
> [wes] I've been trying to say hi for forty minutes.
> [tess] He'd even practiced. On a napkin.
> So I sat back down. Hi. I'm Tess.
> [wes] Hi. I'm... wow.
> [tess] That was three years ago.
> And today, everyone was waiting. For me.
> Sorry I'm late, babe!
> [wes] I got your usual.

The voiceover is 210 words and ends at 80.6 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices, the speeds (1.17 for Tess, 1.10 for the other two) and a pause or speed for the lines that need one.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook; the big text carries it.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–4.9 | **HOOK.** Her hand on a stranger's shoulder. His ears turn red and his glasses fog up. Then he slides her a coffee, and winks | "I asked a stranger to pretend to be my boyfriend… and he was a little too good at it." |
| 2 | 4.9–7.3 | Tess comes in, in her best dress. **BLIND DATE 🙈** | "Saturday. My first blind date." |
| 3 | 7.3–10.5 | Three texts from Chloe. The last one is a clue 🔍 | "All I knew was his name, Wes, and that he'd bring a sunflower." |
| 4 | 10.5–11.6 | **2:00** | "Two o'clock." |
| 5 | 11.6–12.9 | She waits. Behind her, a menu 🔍. **NO SUNFLOWER 🌻** | "No sunflower." |
| 6 | 12.9–13.9 | **2:30** | "Two thirty." |
| 7 | 13.9–15.3 | Somebody peeks over the menu, and ducks 🔍. **STILL NOTHING 😔** | "No sunflower." |
| 8 | 15.3–16.8 | A pink collar arrives. **THIS GUY 🙄** | "Then this guy sat down." |
| 9 | 16.8–18.0 | His teeth sparkle | (The guy) "Smile, gorgeous." |
| 10 | 18.0–19.5 | **TAKEN 🙂** | "I'm waiting for someone." |
| 11 | 19.5–21.0 | **UGH 🤢** | (The guy) "Yeah. Me." |
| 12 | 21.0–22.9 | **NO.** **NO. x2** | "I said no. Twice." |
| 13 | 22.9–24.6 | Three jerks of a chair. **CLOSER?! 😬** | "He moved his chair closer." |
| 14 | 24.6–26.6 | She goes. The guy is still talking | "So I stood up, walked to the next table…" |
| 15 | 26.6–28.5 | She pulls the menu away, and there's a face behind it | "…and grabbed the first guy I saw." |
| 16 | 28.5–30.2 | **SORRY I'M LATE, BABE! 😘** | "Sorry I'm late, babe!" |
| 17 | 30.2–31.5 | The spoon, and one yellow petal 🔍 | "He dropped his spoon." |
| 18 | 31.5–32.8 | A kettle boils. **SO RED 🥵** | "His ears went red." |
| 19 | 32.8–33.8 | A very big smile, and a wink. **PLEASE… 🙏** | "And then…" |
| 20 | 33.8–36.1 | **HONEY?! 🍯** | (Wes) "Hi… honey." |
| 21 | 36.1–37.4 | One of his two cups slides over to her 🔍 | (Wes) "I got your usual." |
| 22 | 37.4–39.6 | **OAT LATTE ☕** **2 SUGARS** | "Oat latte. Two sugars." |
| 23 | 39.6–41.3 | **HOW DID HE KNOW? 🤨** | "That is my usual." |
| 24 | 41.3–43.3 | The guy folds his arms | (The guy) "Him? How did you two meet?" |
| 25 | 43.3–46.4 | Wes stops acting 🔍 | (Wes) "In a café. She walked in, and I forgot how to talk." |
| 26 | 46.4–48.0 | **HE'S GOOD 😳** | "Wow. He was good." |
| 27 | 48.0–50.2 | A puff of smoke, and his sunglasses. Frank and Dot saw it all. **GONE 👋** | "And the pushy guy? Gone." |
| 28 | 50.2–52.5 | She sits down, laughing | "You saved me! What do I owe you?" |
| 29 | 52.5–54.3 | He says it. Then he hears it. **"TESS"** | (Wes) "Nothing, Tess." |
| 30 | 54.3–56.5 | The café goes quiet. **WAIT… 😳** | "I never told him my name." |
| 31 | 56.5–60.2 | Down his chair, to the floor. **SUNFLOWER! 🌻** | "Then I saw it. Under his chair. A sunflower." |
| 32 | 60.2–61.2 | She holds it | "Wes?" |
| 33 | 61.2–63.7 | The same afternoon from his side: he gets up, sits down, gets up, and hides. **40 MINUTES 😭** | (Wes) "I've been trying to say hi for forty minutes." |
| 34 | 63.7–66.5 | *Hi, I'm Wes. / Hello! Wes. Hi! / Hey. You're Tess? / … / JUST SAY HI!!* 🔍 | "He'd even practiced. On a napkin." |
| 35 | 66.5–69.9 | The sunflower on the table, and her hand out | "So I sat back down. Hi. I'm Tess." |
| 36 | 69.9–73.1 | His glasses fog up again. **WOW 😍** | (Wes) "Hi. I'm… wow." |
| 37 | 73.1–74.7 | The napkin, in a gold frame, in a garden. **3 YEARS LATER** | "That was three years ago." |
| 38 | 74.7–76.6 | Wes under the arch with a to-go cup, and some familiar guests 🔍 | "And today, everyone was waiting." |
| 39 | 76.6–77.7 | A wedding dress and yellow sneakers. **RUN! 👟** | "For me." |
| 40 | 77.7–79.4 | **SORRY I'M LATE, BABE! 👰** | "Sorry I'm late, babe!" |
| 41 | 79.4–81.0 | The cup says *Tess* | (Wes) "I got your usual." |
| 42 | 81.0–84.6 | **END CARD.** Petals. *"The Fake Boyfriend" · "He was the real one. 🌻" · "Would YOU have said hi? 👇"* | – |

### Hidden clues (for the pinned comment and replies)

1. **He's there the whole time.** The man behind the menu at 0:12 is Wes. At 0:14 he peeks over it, and ducks.
2. **The menu is upside down.** He isn't reading it.
3. **Two cups.** He's sitting alone with two coffees. One of them is for her.
4. **"Be nice. He's SHY."** It's the last text from Chloe. (0:10)
5. **A yellow petal** is on the floor when he drops the spoon. (0:31)
6. **Her usual.** An oat latte with two sugars isn't a lucky guess. Chloe told him.
7. **He isn't acting.** *"In a café. She walked in, and I forgot how to talk."* It had happened forty minutes ago.
8. **The clock.** It says 2:00, then 2:30. From his side, the clock starts at ten to two: he was early.
9. **The napkin** already has her name on it. Three years later it's in a gold frame.
10. **Look at the other table.** Frank and Dot from *The Two Coffees* are in the café, and at the wedding.
11. **Listen to it.** On *"I never told him my name"* the tune stops one note before the end. The missing note plays when you see the sunflower.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hook sits a little hotter |
| Ambience | The café: people and cups. It holds its breath twice, for *"Hi… honey"* and for her name. Then a garden in summer |
| Music | An original tune in G (`tools/compose_fake.py` → FluidSynth → hall reverb), placed on the word cues.<br>• the hook and the waiting: electric piano, plucked strings and a shaker<br>• **the pushy guy has his own slouching bass line, and it leaves with him**<br>• *"In a café"*: the cello, because he means it<br>• **her name: the tune stops one note short; the sunflower plays it**<br>• the wedding: all of it, with the whole orchestra |
| SFX | Procedural (`tools/make_sfx_fake.py`): a spoon, a chair dragged closer, **a kettle for his ears**, the menu, a puff of smoke, a heartbeat, sneakers, bells. The rest are reused from the earlier films (listed in `README.md`) |
| Master | `tools/mix_fake.py`: music and busy effects ducked under the voice; then a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures −14.0 LUFS, @TP@ dBTP) |

## Upload text

**Title:** I asked a stranger to be my fake boyfriend… 🙈 #shorts

**Description:**
A pushy guy wouldn't leave me alone, so I grabbed a random stranger: "Sorry I'm late, babe!" Then he said my name… and I'd never told him. 🌻
An animated short story. Would YOU have said hi? 👇
Voices are AI-generated (Kokoro text-to-speech).
#shorts #storytime #lovestory #animation #plottwist #blinddate #fakeboyfriend #shortfilm #romance #cute

**Pinned comment:** "Go back to 0:12 👀 Look at the table behind me… and that menu is UPSIDE DOWN 😭🌻 Would YOU have said hi? 👇"
