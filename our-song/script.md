# Our Song 💃

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **85.8 s**. One video, no parts.
- **Story:**
  - Ray is losing his memory. After fifty-eight years, he forgets his wife's name. Joan puts a label on everything, and one on herself. Every morning he reads it, and every night it's gone.
  - Then their grandson finds the record they danced to at their wedding.
- **The twist:** the needle goes down, and Ray stands up and asks her to dance, without missing a single step. And then he says *"You're leading again, **Joan**."* And she isn't wearing her label.
- **The line to remember:** *"For three minutes, I had my husband back."*
- **Payoff:** the song ends, and he's gone again. *"Thank you, miss. Have we met?" "Not yet. Finn? Play it again."*
- **Hook:** *"He forgot my NAME… but not THIS"*
  - The brief's hook, word for word, on a needle drop. The film starts with a sound.
  - *"Watch his feet."* gives you a job, and hides the twist in plain sight: her label is on the rug.
- **Holding to the end:**
  - "This" is asked at 0:01 and answered at 0:57.
  - The first half gets sadder every few seconds, with a joke or a picture each time. *"You're leading!"* is set up at 0:42 and pays off at 1:06.
  - After the big moment there are two more turns: the song ends, and *"Not yet."*
  - The last words are *"Play it again"*, and the film starts with the needle going down, so the loop closes: he forgets, and it plays again.
- **Narrator and voices:**
  - Joan tells the story. Ray and Finn speak their own lines.
  - All three are Kokoro voices (free, open source, made locally). They are AI voices.
    - Joan: `af_kore` (40%), `af_sarah` (35%) and `af_heart` (25%).
    - Ray: `am_michael` (60%) and `am_onyx` (40%).
    - Finn: `af_sky` (60%) and `am_puck` (40%).
- **Style:** the same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** the two of them, dancing. *"Our Song" · "Some things you don't forget. 💃" · "What's YOUR song? 👇"*

## Voiceover

`[joan]`, `[ray]` and `[finn]` switch the voice and are not spoken.

> [joan] He forgot my name... but not this.
> Watch his feet.
> It started small. His keys. His glasses. Then, what day it was.
> And one morning, he looked at me, so politely.
> [ray] I'm sorry. Have we met?
> [joan] We'd been married fifty-eight years.
> So I put labels on everything. Cup. Door. Me.
> [ray] Joan. What a pretty name.
> [joan] Every morning, he learned it. And every night, it was gone.
> I told everyone I was fine. I wasn't.
> Then our grandson found an old record.
> [finn] Grandma? What's this one?
> [joan] Our wedding song. Nineteen sixty-seven.
> Ray couldn't dance. So he practiced for months. With a broom.
> And on the day...
> [ray] Joan! You're leading!
> [joan] I always did.
> So Finn put the needle down.
> And Ray's foot started to tap.
> One. Two. Three. One. Two. Three.
> He stood up. He held out his hand.
> [ray] May I have this dance?
> [joan] And he danced.
> Every step. Every turn. He didn't miss a single one.
> But I did. I stepped on his toes.
> [ray] You're leading again, Joan.
> [joan] Joan. And I wasn't wearing my label.
> For three minutes, I had my husband back.
> Then the song ended.
> [ray] Thank you, miss. Have we met?
> [joan] Not yet.
> Finn? Play it again.

The voiceover is 198 words. Spoken, it runs from 0.17 s to 81.9 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices, the speeds (1.10 for Joan, 1.04 for Ray, 1.15 for Finn) and a pause or speed for the lines that need one. *"One. Two. Three."* is six one-word lines, timed to the waltz: 0.52 s a beat. The longest pause comes after *"And he danced."*, for the music.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook; the big text carries it.
- Some rows are more than one shot.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–0.9 | **HOOK.** A needle drops. The first frame has her name in it 🔍 | "He forgot…" |
| 2 | 0.9–1.6 | Ray, in his chair. Nothing there | "…my name…" |
| 3 | 1.6–2.8 | The same man, on his feet, with his hand out | "…but not this." |
| 4 | 2.8–4.3 | Tartan slippers and red shoes. And something on the rug 🔍. **WATCH HIS FEET 👀** | "Watch his feet." |
| 5 | 4.3–5.6 | He's lost something | "It started small." |
| 6 | 5.6–6.5 | Between the milk and the juice. **THE FRIDGE?! 🔑** | "His keys." |
| 7 | 6.5–7.6 | **ON HIS HEAD 👓** | "His glasses." |
| 8 | 7.6–9.1 | 13 May 🔍, and a lot of question marks | "Then, what day it was." |
| 9 | 9.1–11.7 | He looks up, and smiles, like at a stranger | "And one morning, he looked at me, so politely." |
| 10 | 11.7–14.4 | Ray. Then her face. **MY HUSBAND 💔** | (Ray) "I'm sorry. Have we met?" |
| 11 | 14.4–16.5 | The wedding photo 🔍. **58 YEARS 💍** | "We'd been married fifty-eight years." |
| 12 | 16.5–18.4 | The lamp, the window, the fern, the music | "So I put labels on everything." |
| 13 | 18.4–20.7 | Cup. Door. And Joan, with one on her dress | "Cup. Door. Me." |
| 14 | 20.7–23.2 | He reads it. **PRETTY NAME 🥹** | (Ray) "Joan. What a pretty name." |
| 15 | 23.2–24.8 | Autumn, winter and spring go past the window | "Every morning, he learned it." |
| 16 | 24.8–26.6 | Her label. The letters leave, one by one. **GONE 🌙** | "And every night, it was gone." |
| 17 | 26.6–28.3 | A wave, and a smile | "I told everyone I was fine." |
| 18 | 28.3–29.6 | Her hand over the label | "I wasn't." |
| 19 | 29.6–31.7 | Finn, a box from the attic, and dust | "Then our grandson found an old record." |
| 20 | 31.7–33.7 | *For Joan* | (Finn) "Grandma? What's this one?" |
| 21 | 33.7–34.9 | **OUR SONG 🎵** | "Our wedding song." |
| 22 | 34.9–36.4 | **1967** | "Nineteen sixty-seven." |
| 23 | 36.4–37.6 | **TWO LEFT FEET 😬** | "Ray couldn't dance." |
| 24 | 37.6–40.3 | Winter, spring, summer. Then the camera finds his partner. **WITH A BROOM 🧹** | "So he practiced for months. With a broom." |
| 25 | 40.3–43.4 | The first dance. She's off, he follows 🔍. **YOU'RE LEADING! 😂** | "And on the day…" (Ray) "Joan! You're leading!" |
| 26 | 43.4–44.8 | Joan, now | "I always did." |
| 27 | 44.8–47.0 | Finn's hand, and the needle | "So Finn put the needle down." |
| 28 | 47.0–52.0 | One slipper. **1 · 2 · 3.** Then his face wakes up | "And Ray's foot started to tap. One. Two. Three. One. Two. Three." |
| 29 | 52.0–54.7 | He gets up, and holds out his hand. The lights of 1967 start to come on 🔍 | "He stood up. He held out his hand." |
| 30 | 54.7–56.8 | She takes it. **MAY I? 🥹** | (Ray) "May I have this dance?" |
| 31 | 56.8–59.3 | The orchestra. They turn, and her label falls off 🔍 | "And he danced." |
| 32 | 59.3–61.7 | **EVERY STEP 👣** **EVERY TURN 💫** | "Every step. Every turn." |
| 33 | 61.7–63.4 | Today, and 1967: the same step on the same beat | "He didn't miss a single one." |
| 34 | 63.4–66.0 | **OUCH 😅** | "But I did. I stepped on his toes." |
| 35 | 66.0–68.3 | He laughs | (Ray) "You're leading again, Joan." |
| 36 | 68.3–69.1 | **JOAN?! 😳** | "Joan." |
| 37 | 69.1–71.5 | Her hand goes to her dress. The label is on the rug. **NO LABEL 🥹** | "And I wasn't wearing my label." |
| 38 | 71.5–74.3 | Eyes closed, and they're twenty again | "For three minutes, I had my husband back." |
| 39 | 74.3–76.1 | The lights go out. The record keeps going round | "Then the song ended." |
| 40 | 76.1–78.9 | So polite | (Ray) "Thank you, miss. Have we met?" |
| 41 | 78.9–80.2 | **NOT YET ❤️** | "Not yet." |
| 42 | 80.2–82.2 | Finn is already on his way. **AGAIN! 🎵** | "Finn? Play it again." |
| 43 | 82.2–85.8 | **END CARD.** They dance, and Finn claps along. *"Our Song" · "Some things you don't forget. 💃" · "What's YOUR song? 👇"* | – |

### Hidden clues (for the pinned comment and replies)

1. **Her label is on the floor at 0:03.** *"Watch his feet"* is a trick: look at the rug. That's the moment he says her name.
2. **It falls off at 0:58**, while they turn. Nobody in the film notices.
3. **"Joan" is the first word on the screen.** The record says *For Joan · Our Song · 13 May 1967*.
4. **The day he can't work out is 13 May.** It's their wedding anniversary. (0:08)
5. **The wedding photo is the same dance.** The same hold, the same sides. It's on the wall in almost every scene.
6. **"You're leading!"** He says it in 1967 at 0:42, and again at 1:06.
7. **The lights.** When the song starts, the lights of the hall in 1967 come on in their living room. When it ends, they go out.
8. **His feet and the broom.** The steps he practises at 0:38 are the steps he dances at 0:59. She's the one who was never any good at them.
9. **Listen to it.** The sad piano in the first half *is* their song, with notes missing. More of them every time, until there's only one. When the needle goes down, they're all back.
10. **"Thank you, miss."** It's what he'd have said to her the first time, too.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hook sits a little hotter |
| Ambience | The living room: birds by day, a clock in the evening, and the crackle of the record whenever it plays |
| Music | An original waltz in F (`tools/compose_song.py` → FluidSynth → hall reverb), placed on the word cues.<br>• the hook: four seconds of it, from the record<br>• **while he forgets, a piano plays it with notes missing**<br>• 1967: the whole band; the broom gets it on pizzicato strings<br>• **the needle goes down, and it starts on an old record; on *"danced"* it opens into a full orchestra**<br>• the last chord is on *"ended"* |
| SFX | Procedural (`tools/make_sfx_song.py`): the needle, the crackle, the end of the record going round, **a shoe on every beat**, a broom, the label coming off, a heel on a toe. The rest are reused from the earlier films (listed in `README.md`) |
| Master | `tools/mix_song.py`: the record's narrow sound, which opens when he dances; music and busy effects ducked under the voice; then a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures −14.0 LUFS, −1.7 dBTP) |

## Upload text

**Title:** He forgot my name… but not this 💃 #shorts

**Description:**
After 58 years, he looked at me and asked: "Have we met?" Then our grandson found our wedding song. 🎵❤️
An animated short story. What's YOUR song? 👇
Voices are AI-generated (Kokoro text-to-speech).
#shorts #storytime #lovestory #animation #plottwist #shortfilm #emotional #truelove #oldcouple #weddingsong

**Pinned comment:** "Go back to 0:03 👀 I told you to watch his feet… but look at the RUG ❤️ And the date he couldn't remember? Check the record. What's YOUR song? 👇"
