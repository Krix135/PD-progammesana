# The Two Coffees ☕

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **82.0 s**. One video, no parts.
- **Story:**
  - Every morning an old man orders two coffees and sits alone. The young barista thinks he's lost his wife, so the second cup is free, with a little heart on it.
  - *"Wish me luck,"* the old man says, every time. Then the rush comes, and Nico never sees the rest.
- **The clue:** one day there's only one cup on his table. The other is on the next table, with lipstick on it.
- **The twist:** Nico watches him ask the old lady by the window if the seat is taken, and whispers: *"You should marry her!"* — ***"I did. Fifty-five years ago."*** They leave the house five minutes apart, so he can ask her out again every morning.
- **The line to remember:** *"Her saying yes was the best moment of my life. Why would I only do it once?"*
- **Payoff:** the next morning Nico makes two coffees. There's a girl with a yellow beret he's never dared to talk to. Same question. Same answer.
- **Hook:** *"He ordered 2 COFFEES EVERY DAY but always sat ALONE"*
  - Both cups land on the table in the first second. The brief's hook, word for word.
  - *"I thought I knew why. I was so wrong."* opens the question the rest of the film answers.
- **Holding to the end:**
  - A small mystery on top of the big one: *"Wish me luck."* With what?
  - The lipstick comes at 0:31, *"I did"* at 0:52, the reason at 1:03 and Nico's own try at 1:12. Something new every 1 to 3.5 seconds.
  - The last sound is two cups landing, and the film starts with two cups landing, so the loop closes.
- **Narrator and voices:**
  - Nico tells the story. Frank, Dot and Elena speak their own lines.
  - All four are Kokoro voices (free, open source, made locally). They are AI voices.
    - Nico: `am_puck` (55%), `am_michael` (30%) and `am_liam` (15%).
    - Frank: `am_onyx` (55%) and `bm_george` (45%).
    - Dot: `bf_emma` (55%) and `af_sarah` (45%).
    - Elena: `af_bella` (50%) and `af_heart` (50%).
- **Style:** the same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** two tables, four coffees. *"The Two Coffees" · "55 years. Still asking. ☕" · "Who would YOU ask again? 👇"*

## Voiceover

`[nico]`, `[frank]`, `[dot]` and `[elena]` switch the voice and are not spoken.

> [nico] He ordered two coffees every day... but always sat alone.
> I thought I knew why. I was so wrong.
> Every morning. Eight fifteen. Same suit, same table.
> [frank] Two coffees, please.
> [nico] One for him. And one for nobody.
> I figured he'd lost his wife.
> So I stopped charging him for the second cup. And I drew a little heart on it.
> He always said the same thing.
> [frank] Wish me luck.
> [nico] Luck? With what?
> But then came the morning rush, and I never saw the rest.
> Until I cleared his table. Only one cup.
> The other one was on the next table. With lipstick on it.
> So the next morning, I watched.
> He fixed his tie. He picked up the second coffee.
> And he walked over to the old lady by the window.
> [frank] Excuse me. Is this seat taken?
> [dot] That depends. Who's asking?
> [nico] She laughed. He blushed. I nearly dropped a tray.
> When he came back for sugar, I whispered. You should marry her!
> [frank] I did. Fifty-five years ago.
> [nico] What?!
> [dot] We leave the house five minutes apart. And every morning, he asks me out again.
> [nico] But why?
> [frank] Her saying yes was the best moment of my life. Why would I only do it once?
> [nico] I thought about that all night.
> And the next morning... I made two coffees.
> Wish me luck.
> Excuse me. Is this seat taken?
> [elena] That depends. Who's asking?

The voiceover is 229 words. Spoken, it runs from 0.17 s to 77.4 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices, the speeds (1.21 for Nico, 1.08 for Frank, 1.05 for Dot, 1.07 for Elena) and a pause or speed for the lines that need one. *"I did."* and *"Fifty-five years ago."* are the slowest lines in the film.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot, cup and heart.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook; the big text carries it.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–5.5 | **HOOK.** Two cups land in front of Frank. Behind him, the photo 🔍 and the lady at the next table 🔍. MON to SAT, sun and rain, the same picture. An empty chair. Nico, feeling sorry for him; then Nico, finding out | "He ordered two coffees every day… but always sat alone. I thought I knew why. I was so wrong." |
| 2 | 5.5–7.2 | The clock and the photo. **8:15 AM**: he comes in and tips his hat; there's a ring 🔍. In the back, a girl in a yellow beret, drawing 🔍 | "Every morning. Eight fifteen." |
| 3 | 7.2–8.7 | **SAME SUIT 👔**, **SAME TABLE 🪑**. Dot is already at hers 🔍 | "Same suit, same table." |
| 4 | 8.7–10.5 | Two fingers. **TWO COFFEES ☕** | (Frank) "Two coffees, please." |
| 5 | 10.5–12.9 | One cup slides to him, the other to an empty chair. **NOBODY 💔** | "One for him. And one for nobody." |
| 6 | 12.9–14.6 | What Nico thinks. The menu: *advice, free* 🔍. **POOR GUY 😢** | "I figured he'd lost his wife." |
| 7 | 14.6–16.8 | The receipt: the second $2.50 crossed out, *on me ♥* | "So I stopped charging him for the second cup." |
| 8 | 16.8–18.6 | Milk into coffee. **A LITTLE HEART 🤍** | "And I drew a little heart on it." |
| 9 | 18.6–21.8 | Two cups, one heart, one wink; Dot is watching over his shoulder 🔍. **LUCK? 😉** | "He always said the same thing." (Frank) "Wish me luck." |
| 10 | 21.8–23.5 | Nico has no idea | "Luck? With what?" |
| 11 | 23.5–24.9 | The queue, from behind, with a yellow beret in the middle. Nico is blushing 🔍. **RUSH HOUR 🏃** | "But then came the morning rush…" |
| 12 | 24.9–26.4 | Frank sets off with the cup, and the crowd closes in front of him 🔍 | "…and I never saw the rest." |
| 13 | 26.4–29.1 | Five past nine. Nico and a tray. **ONLY ONE 🤔** | "Until I cleared his table. Only one cup." |
| 14 | 29.1–30.9 | The next table. **NEXT TABLE 👉** | "The other one was on the next table." |
| 15 | 30.9–32.5 | **LIPSTICK?! 💋** | "With lipstick on it." |
| 16 | 32.5–34.2 | Curls, then eyes, over the counter. **SPY MODE 🕵️** | "So the next morning, I watched." |
| 17 | 34.2–35.4 | The tie | "He fixed his tie." |
| 18 | 35.4–36.9 | The cup with the heart | "He picked up the second coffee." |
| 19 | 36.9–39.3 | Across the café | "And he walked over to the old lady by the window." |
| 20 | 39.3–42.7 | He stands, she sits | (Frank) "Excuse me. Is this seat taken?" |
| 21 | 42.7–45.3 | One eyebrow | (Dot) "That depends. Who's asking?" |
| 22 | 45.3–46.1 | **SHE LAUGHED 😂** | "She laughed." |
| 23 | 46.1–47.0 | **HE BLUSHED 😊** | "He blushed." |
| 24 | 47.0–48.5 | Four cups on a tray, all in the air. **WHOA 😳** | "I nearly dropped a tray." |
| 25 | 48.5–50.4 | At the sugar. Dot has her coffee now | "When he came back for sugar, I whispered." |
| 26 | 50.4–51.7 | **MARRY HER! 💍** | "You should marry her!" |
| 27 | 51.7–53.1 | His hand, and the ring. **I DID. 😌** | (Frank) "I did." |
| 28 | 53.1–55.4 | The photo on the wall: the two of them, two coffees, *June 1971*. **55 YEARS AGO ❤️** | (Frank) "Fifty-five years ago." |
| 29 | 55.4–56.5 | **WHAT?! 🤯** | "What?!" |
| 30 | 56.5–58.6 | Their house. 8:05: Dot leaves. 8:10: Frank, in his hat. **5 MIN APART 🤫** | (Dot) "We leave the house five minutes apart." |
| 31 | 58.6–61.1 | Hand in hand on the table, two rings. **EVERY MORNING 🥹** | (Dot) "And every morning, he asks me out again." |
| 32 | 61.1–62.1 | Nico | "But why?" |
| 33 | 62.1–65.1 | **1971 💛** The same café, the same scarf, the same tie. *Yes!* | (Frank) "Her saying yes was the best moment of my life." |
| 34 | 65.1–67.6 | He looks at her. **ONLY ONCE? ❤️** | (Frank) "Why would I only do it once?" |
| 35 | 67.6–69.3 | Ten past two. An empty café, one cup, and a yellow beret in a thought bubble | "I thought about that all night." |
| 36 | 69.3–72.0 | Two cups, two hearts. **TWO COFFEES ☕** | "And the next morning… I made two coffees." |
| 37 | 72.0–73.2 | Frank winks. **MY TURN 😅** | "Wish me luck." |
| 38 | 73.2–75.6 | The same picture as shot 20. Behind them, two old people are watching. In her sketchbook: a head of curls 🔍 | "Excuse me. Is this seat taken?" |
| 39 | 75.6–77.8 | One eyebrow. **WHO'S ASKING? 😏** | (Elena) "That depends. Who's asking?" |
| 40 | 77.8–82.0 | **END CARD.** Two tables, four coffees. *"The Two Coffees" · "55 years. Still asking. ☕" · "Who would YOU ask again? 👇"* Two cups land | – |

### Hidden clues (for the pinned comment and replies)

1. **She's there from the very first frame.** The old lady at the next table is in the hook, and in almost every shot of him alone.
2. **His tie and her scarf** are the same red with the same white dots.
3. **The photo on the wall** behind him is the two of them, June 1971. It's in the first frame too.
4. **The ring.** It's on his finger when he tips his hat at 0:07.
5. **Frank carries two cups, but only one has a heart on it.** It's always hers.
6. **The yellow beret.** Elena is in the back at 0:06, and in the queue at 0:24. That's why Nico never saw the rest.
7. **What she's drawing.** Look at her sketchbook at 1:15: a head of curls.
8. **The menu.** Coffee 2.50, two coffees 5.00, advice: free.
9. **Listen to it.** The waltz stops one note short of the end every time, until he says *"I did."*

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hook and *"I did"* sit a little hotter |
| Ambience | A café full of people (louder in the rush, quieter after it), a front garden, an empty café at night |
| Music | An original score (`tools/compose_coffee.py` → FluidSynth → hall reverb), placed on the word cues.<br>• a café waltz for piano, bass and brushes<br>• **its tune is a question that stops one note from home; the missing note comes with *"I did"***<br>• Frank asks on a cello, Dot answers on a celesta<br>• Nico asks on plucked strings, Elena answers on a glockenspiel<br>• the end: the whole band, all the way home |
| SFX | Procedural (`tools/make_sfx_coffee.py`): cups and saucers, milk, steam, a spoon, the tray, the murmur of the café. The rest are reused from the earlier films (listed in `README.md`) |
| Master | `tools/mix_coffee.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, and further under the key lines; then a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures −14.0 LUFS, −1.7 dBTP) |

## Upload text

**Title:** He ordered two coffees every day… but always sat alone ☕ #shorts

**Description:**
Every morning at 8:15, the same old man ordered two coffees and sat alone. I thought I knew why. I was so wrong. ☕☕
An animated short story. Who would YOU ask again? 👇
Voices are AI-generated (Kokoro text-to-speech).
#shorts #storytime #lovestory #animation #plottwist #shortfilm #wholesome #coffee #truelove #oldcouple

**Pinned comment:** "Go back to the very first second 👀 She was there the whole time. Now look at his tie… and her scarf ❤️ And who's in the photo on the wall? Who would YOU ask again? 👇"
