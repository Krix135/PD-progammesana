# The Rival 🏆

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **77.1 s**. One video, no parts.
- **Story:** Iris Bell and Leo Hart fight to be number one in their class for four years: number one or number two, depending on the week. On the first test of freshman year she gets 98 and he gets 99, then he turns around and smiles at her. That means war. Every test, every quiz, every science fair. When she wins she leaves him a note, *"Lucky."*, and when he wins she gets one back.
- **The library:** every night she studies in the library until it closes, and every night he sits at her table. There are twenty empty tables. *"This one has the best light."*
- **The final:** senior year, the final exam, and the winner gives the graduation speech. 99 to 98: she beats him by one point.
- **The twist:** on the stage he passes her a note. She thinks it says "Lucky." It says: ***"I only studied so hard so I'd have a reason to sit next to you in the library every night."*** Four years, he wasn't fighting her. He was just trying to stay close.
- **Payoff:** she changes her speech: *"To Leo Hart. My rival. Same table tomorrow?"* He said yes.
- **Last line:** *"Now we sit at that table… side by side. He still swears it was for the light. That lamp was broken for four years."*
- **Hook:** *"He was my BIGGEST ENEMY for 4 years… 😤"*
  - The film opens mid-fight, on a fighting-game VS screen: her on red, him on blue, both already on screen in the first frame, lightning crackling down the split.
  - A trailer hit lands at 0.2 s and the gold **VS** slams in at 0.4 s. Both are RANK #1.
  - "BIGGEST ENEMY" lands in red on the word, the camera punches in, she grits her teeth, and he winks.
- **Holding to the end:**
  - The **IRIS vs LEO** scoreboard runs all the way through: 0–1 after the first test, racing through the montage, and **63–63, TIED** going into the final exam.
  - The results come in one line at a time: *"Ninety-nine…"* (but whose?) *"…to ninety-eight."*
  - The note is folded until 47 s, and the first guess is "Lucky."
  - The lamp joke is held back to the very last line.
- **Narrator and voices:**
  - Iris (18) tells the story herself. Leo (18) says one line and reads his note.
  - Both are Kokoro voices (free, open source, made locally). They are AI voices.
    - Iris: a blend of `af_bella` (70%) and `af_heart` (30%), bright and a little fierce.
    - Leo: a blend of `am_fenrir` (50%) and `am_michael` (50%), smug in the library and soft in the note.
  - In the mix, his note is read with a little air round it, like a voice in her head, and her speech goes through the hall's PA.
- **Style:** The same 2D look as *The Umbrella Girl*, *The Paper Planes*, *The First Date*, *The Lost Ring*, *The Snow Heart*, *The Last Bus* and *The Night Shift Notes*. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage. This one is cut faster and harder than the others: fighting-game cards, stamps, a scoreboard and camera shakes for the rivalry, then soft and slow for the note.
- **End card:** the VS screen again, with a heart where the VS was. *"The Rival 🏆" · "Tag your rival 👀" · "(you know who it is)"*

## Voiceover

`[iris]`, `[leo]` and `[speech]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [iris] [intense] He was my biggest enemy... for four years.
> Leo Hart. Number one... or number two, depending on the week.
> First test, freshman year. I got a ninety-eight.
> He got a ninety-nine.
> He turned around... and smiled at me.
> That meant war.
> Every test. Every quiz. Every science fair.
> When I won, I left him a note. Lucky.
> When he won, I got one back.
> Every night, I studied in the library until it closed.
> And every night, he sat at my table.
> There were twenty empty tables.
> [leo] [smug] This one has the best light.
> [iris] Senior year. The final exam.
> The winner gives the graduation speech.
> Ninety-nine... to ninety-eight.
> I beat him by one point.
> Graduation day. I walked up to the stage.
> He passed me a note. I thought it said lucky.
> [leo] [reading, soft] I only studied so hard so I'd have a reason to sit next to you in the library every night.
> [iris] Four years... he wasn't fighting me.
> He was just trying to stay close.
> So I changed my speech.
> [speech] To Leo Hart. My rival. Same table tomorrow?
> He said yes.
> Now we sit at that table... side by side.
> He still swears it was for the light.
> [laughing] That lamp was broken for four years.

The voiceover is 204 words. Spoken, it runs from 0.2 s to 72.8 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 1.02 for Iris and 0.96 for Leo. It also sets per-sentence pauses and speeds:

- a slightly slower hook, with a beat after *"…for four years."*;
- *"That meant war."* slower, with a held beat after it;
- *"Every test. Every quiz. Every science fair."* fast and clipped;
- *"This one has the best light."* slow and smug;
- *"Ninety-nine…"* slowest of all, then a long beat before *"…to ninety-eight."*;
- the note read slowly, with the longest pause of the film after it;
- *"Same table tomorrow?"* given room before *"He said yes."*

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it) and while his note is read (the note writes itself on screen as he reads it).

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.9 | **HOOK.** The VS screen: Iris on red and Leo on blue, arms crossed, lightning down the split. A trailer hit, and a gold **VS** slams in. Name plates: IRIS BELL · RANK #1 and LEO HART · RANK #1. Text: *"He was my"* · ***"BIGGEST ENEMY"*** · *"for 4 years… 😤"* | "He was my biggest enemy… for four years." |
| 2 | 2.9–7.1 | Leo on a blue card, smug. His rank badge flips #1 → #2 → #1. **LEO HART · THE RIVAL** | "Leo Hart. Number one… or number two, depending on the week." |
| 3 | 7.1–10.2 | Her BIOLOGY – TEST 1 lands on the desk: **98**, circled in red, an A. **FRESHMAN YEAR** | "First test, freshman year. I got a ninety-eight." |
| 4 | 10.2–11.8 | His paper slams down on top of hers: **99**, A+, a gold star. The scoreboard appears: IRIS 0 vs 1 LEO | "He got a ninety-nine." |
| 5 | 11.8–14.3 | The classroom. Leo, at the desk in front of hers 🔍, turns around and smiles. A glint | "He turned around… and smiled at me." |
| 6 | 14.3–15.5 | Iris on a red-hot card, flames, gritted teeth. She snaps her pencil in her fist. **WAR.** | "That meant war." |
| 7 | 15.5–16.4 | Test papers slamming down one after another, hers and his. The scoreboard races. **EVERY TEST** | "Every test." |
| 8 | 16.4–17.3 | Two POP QUIZ papers slam down: 10/10 and 10/10 | "Every quiz." |
| 9 | 17.3–18.8 | The science fair: VOLCANO 2.0 against SOLAR CAR. The 1st-place rosette flies back and forth between them | "Every science fair." |
| 10 | 18.8–21.6 | Her pink sticky note slaps onto his 97: *"Lucky."*, with an angry face | "When I won, I left him a note. Lucky." |
| 11 | 21.6–23.6 | His blue one on her 96: *"Lucky. ;)"* 🔍 with a little lamp doodle | "When he won, I got one back." |
| 12 | 23.6–26.9 | The library at night. Iris alone at a long table; the clock runs on to closing time and the moon crosses the window 🔍 the lamp over their table is dark, with an OUT OF ORDER tag | "Every night, I studied in the library until it closed." |
| 13 | 26.9–29.2 | Leo slides into the other seat at her table and drops his books on it. Her glare | "And every night, he sat at my table." |
| 14 | 29.2–31.1 | Wide: the whole library, empty, every lamp lit but theirs. **20 EMPTY TABLES 👀** | "There were twenty empty tables." |
| 15 | 31.1–33.0 | Leo, arms crossed, smug, under the dark lamp | (Leo) "This one has the best light." |
| 16 | 33.0–33.9 | The exam hall, rows of desks. **SENIOR YEAR** | "Senior year." |
| 17 | 33.9–35.2 | His FINAL EXAM 🔍 his pencil's eraser rubbing out his last answer. Scoreboard: **63 – 63 · TIED** | "The final exam." |
| 18 | 35.2–37.4 | The graduation stage, a spotlight on the podium. **THE WINNER GIVES** · **THE SPEECH 🎤** | "The winner gives the graduation speech." |
| 19 | 37.4–40.3 | FINAL RANKING · CLASS OF 2026: **1. IRIS BELL 99**… then **2. LEO HART 98** | "Ninety-nine… to ninety-eight." |
| 20 | 40.3–42.2 | Iris on a gold card, fist up, confetti. **IRIS WINS** · **BY 1 POINT 🏆**. Then Leo, on a quiet card 🔍 not upset at all: smiling at her | "I beat him by one point." |
| 21 | 42.2–45.0 | The stage: Iris, in cap and gown, walks up to the podium. **GRADUATION DAY 🎓** | "Graduation day. I walked up to the stage." |
| 22 | 45.0–46.3 | His hand, in a gown sleeve, passes her a folded note marked "Iris" | "He passed me a note." |
| 23 | 46.3–47.8 | The note unfolding. ***"Lucky."?*** | "I thought it said lucky." |
| 24 | 47.8–54.3 | The note writes itself as he reads it, signed "– Leo" 🔍 with the same little lamp | (Leo, reading) "I only studied so hard so I'd have a reason to sit next to you in the library every night." |
| 25 | 54.3–56.8 | Sepia: the two of them at the library table, years ago | "Four years… he wasn't fighting me." |
| 26 | 56.8–58.8 | Sepia: he edges his chair closer while she isn't looking | "He was just trying to stay close." |
| 27 | 58.8–60.6 | Her speech card: the old ending struck through in red, and *"To Leo Hart."* written in | "So I changed my speech." |
| 28 | 60.6–62.8 | Iris at the podium, through the PA | "To Leo Hart. My rival." |
| 29 | 62.8–64.6 | The whole hall turns round to look at Leo | "Same table tomorrow?" |
| 30 | 64.6–65.9 | The caps go up, confetti. **YES! 💛** | "He said yes." |
| 31 | 65.9–68.8 | Back in the library, side by side at the same table | "Now we sit at that table… side by side." |
| 32 | 68.8–70.8 | Leo, one finger up, making his case | "He still swears it was for the light." |
| 33 | 70.8–73.4 | The lamp: OUT OF ORDER, *since 2022*. It flickers, sparks, and goes out. **4 YEARS. 😂** | (laughing) "That lamp was broken for four years." |
| 34 | 73.4–77.1 | **End card:** the VS screen again, the two of them, a heart where the VS was. "The Rival 🏆" · "Tag your rival 👀" · "(you know who it is)" | — |

### Hidden clues (for the pinned comment and replies)

1. **The lamp was always broken.** In every library shot, the lamp over their table is the only dark one, and it has an OUT OF ORDER tag. "The best light" was never about the light. In the last shot the tag says *since 2022*.
2. **The lamp doodle.** His "Lucky. ;)" note has a little lamp drawn on it, and so does the note he passes her at graduation.
3. **The final exam.** He rubs out his last answer. She won by one point… 👀
4. **His face when he loses.** When she wins, he isn't upset. He's smiling at her.
5. **The desk in front.** In the classroom, his desk is the one right in front of hers.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above), EQ'd, compressed and limited in the mix. His note has a little air round it, like a voice in her head. Her speech goes through the hall's PA: a band-limited speaker and the hall's slap-back |
| Ambience | The classroom between lessons: chatter, a chair shifting, a pen clicking. The library at night: a big quiet room, the air, now and then a page turning far off (muffled in the sepia memories). The exam hall: almost nothing. The graduation hall: a big crowd murmuring, which goes quiet when she starts speaking and holds its breath on "tomorrow?". The VS screens and cards have only the music. All of it steps back under each line |
| Music | An original score (`tools/compose_rival.py` → FluidSynth → hall reverb), placed on the word cues. Two themes are made of the same notes: the **rivalry**, a duel riff in D minor (D minor – B♭ – C – A) on brass and pizzicato over drums, and the **note**, the riff's opening notes turned slow and tender in F major (the relative major). At the end the duel riff comes back in F major too: the same fight, side by side.<br>• hook: a timpani and snare roll from the very first frame, orchestral hits on the impact and the VS, low strings driving in eighths, brass swelling on "biggest enemy", a cymbal roll and a tom fill into…<br>• Leo Hart: the rivalry groove (kick, clap, hats, bass, piano stabs), the riff on brass and pizzicato; glockenspiel pings for #1 and #2<br>• the first test: the groove thins to a clock; a ding for 98; a brass stab as his 99 slams down, and a "wah-wah"; a sneaky pizzicato as he turns, a "ting" on his smile, a swell into…<br>• WAR: hits, timpani, a tom fill, then the montage: the riff in double time; a stop-time with a "nyah-nyah" on the celesta for "Lucky."<br>• the library: a night clock, harp and celesta; a pizzicato tiptoe as he sits down and a bonk for the books; a suspicious "hmm" on the cello for the twenty empty tables, an off-kilter twinkle for "the best light"<br>• senior year: the clock speeds up, the cellos climb, the brass on "the winner gives the speech", a drum roll into the results: a stab for 99, a lower one for 98, then D major: the riff as a fanfare. It falls away to one soft chord on his smile<br>• graduation: a short processional in F<br>• the note: the note theme on the piano with harp and strings; the memories on the music box<br>• the speech: a hush, held under the PA; a suspension on "tomorrow?"<br>• yes: F major, everything; a brass "ta-daa" and a harp for the caps in the air<br>• now: the duel riff in F major, light; it stops dead for the lamp, a sad little descent, a button on "four years"; the end card in F |
| SFX | Procedural (`tools/make_sfx_rival.py`: a trailer hit, lightning crackle and sparks, a test paper slammed down, a red pen circling, a pencil snapping, the scoreboard's blips (hers on the left, his on the right), the classroom, the library at night, a chair scraping, a stack of books dropped, an eraser rubbing, the graduation hall, a mic tap, a crowd "ooooh", a cheer with applause, a confetti popper, the broken lamp buzzing and sparking). Also used: the paper folding and unfolding from *The Paper Planes*; the pen, page, rustle, fabric, footsteps and room tone from *The First Date*; the thud and clock tick from *The Snow Heart*; the glint from *The Lost Ring*; the sticky-note slap and the clock spinning from *The Night Shift Notes*; and from *The Umbrella Girl* the whoosh, swish and boom (Part 1) and the riser and heartbeat (Part 2) |
| Master | `tools/mix_rival.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, the music's mid band dipped while someone is speaking, and further ducking under the hook, the montage, "Lucky.", the results, the note, the speech and the last joke; then the gain set in numpy with a soft ceiling and a linear loudnorm pass. −14 LUFS integrated, −2 dBTP |

## Upload text

**Title:** He was my biggest enemy for 4 years… 🏆 #shorts

**Description:**
Four years. Every test, every quiz, every science fair. She beat him by ONE point… then he passed her a note. 📝🏆
An animated short story. Tag your rival 👀
#shorts #lovestory #storytime #animation #rivals #enemiestolovers #school #graduation #romance #shortfilm #wholesome

**Pinned comment:** "Pause any library shot… the lamp over their table has an OUT OF ORDER tag 💡 "The best light" was never about the light 😭 Look at the little lamp he draws on his notes too… and in the final exam he RUBS OUT his last answer. She won by one point. Did he lose on purpose? 👀"

**Other title ideas:**
- "She beat him by ONE point… then he passed her a note 📝 #shorts"
- "We fought for #1 for 4 years. His last note changed everything 🏆 #shorts"
