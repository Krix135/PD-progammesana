# The Playlist 🎵

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **80.8 s**. One video, no parts.
- **Story:**
  - April first. One new song in Cleo's playlist. *Added by guest.* Then another, and another: one every school day, always at 7:59.
  - It isn't Dee. It isn't Max. And the songs are really good. By week three she's dancing at the bus stop.
  - On the last day of April the new song has no name. Just a question mark.
- **The twist:** the first letters of the songs spell **WILL YOU GO TO PROM? WITH ME?**
- **The second twist:** nobody signed it. Except he did: the first word is his name. The first four songs are **W, I, L, L**, and three more songs say where to look: *Two Rows Behind. Over Your Shoulder. If You Turn Around.*
- **Payoff:** she doesn't say a word. She adds three songs of her own: **Y, E, S.**
- **Hook:** *"Someone kept adding songs to my PLAYLIST 🎵 …then I noticed the PATTERN 👀"*
  - Songs are already dropping into the list on the first frame. Twenty-two of them go by in two seconds. On "pattern", yellow "?" blocks cover the first letters: that's where to look, but not what it says.
  - The brief's hook, word for word.
- **Holding to the end:**
  - The viewer can try to crack it. The list is on screen from the start, and the hook says where the answer is.
  - The question is answered at 0:45, and at once there's a new one: *but who?* That one is answered by the same letters.
  - Two suspects, two jokes, a dance, a scream in the wrong place. Something new every 1 to 4 seconds.
  - The last word comes in his own code. The last sound is one more song landing in the list, which is how the film starts, so the loop closes.
- **Narrator and voices:**
  - Cleo tells the story. Dee, Max and Will speak their own lines.
  - All four are Kokoro voices (free, open source, made locally). They are AI voices.
    - Cleo: a blend of `af_bella` (40%), `af_sarah` (35%) and `af_nova` (25%).
    - Dee: `af_kore` (50%), `af_jessica` (30%) and `af_nicole` (20%).
    - Max: `af_sky` (60%) and `am_puck` (40%).
    - Will: `am_liam` (60%) and `am_echo` (40%).
- **Style:** the same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** the prom, the two of them sharing one pair of earbuds. *"The Playlist" 🎵 · "22 songs. 1 question. 3 songs back." · "What does your playlist spell? 👇"*

## Voiceover

`[cleo]`, `[dee]`, `[max]` and `[will]` switch the voice and are not spoken.

> [cleo] Someone kept adding songs to my playlist... then I noticed the pattern.
> It started on April first. One new song. Added by: a guest.
> The next day, there was another one. And another. And another.
> One new song, every single school day. Always at seven fifty-nine.
> I asked my best friend.
> [dee] Not me. I only listen to podcasts.
> [cleo] I asked my little brother.
> [max] You have a playlist?
> [cleo] The worst part? The songs were really good.
> By week three, I was dancing at the bus stop.
> Then, on the last day of April, the new song had no name. Just a question mark.
> So I scrolled back up to the very first song.
> And I read only the first letters.
> Will... you... go... to... prom? With me?
> I screamed. On the inside. I was in history class.
> But who? Nobody had signed it.
> Then I read the first word again. Will.
> The quiet boy from history. He'd signed it with the first four songs.
> And three of the songs were directions.
> Two Rows Behind. Over Your Shoulder. If You Turn Around.
> So I turned around.
> [will] Hi.
> [cleo] I didn't say a word. I just added three songs of my own.
> Yes.

The voiceover is 199 words. Spoken, it runs from 0.17 s to 76.0 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices, the speeds (1.09 for Cleo, 1.08 for Dee, 1.1 for Max, 0.92 for Will) and a pause or speed for the lines that need one. The longest pause comes before the last word: three songs land in it.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot, song and letter.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook and while the letters fly; the big text carries both.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–4.6 | **HOOK.** Songs drop into a playlist, one after another, 22 of them 🔍. Then "?" blocks cover the first letters. Text: ***"Someone kept adding songs" / "to my PLAYLIST" 🎵 / "…then I noticed" / "the PATTERN" 👀*** | "Someone kept adding songs to my playlist… then I noticed the pattern." |
| 2 | 4.6–6.4 | History class. Cleo by the window; her phone buzzes. Two rows behind her, out of focus, a boy with his phone out 🔍. The prom poster on the wall 🔍. **WED · APRIL 1**, **APRIL FOOLS? 🤔** | "It started on April first." |
| 3 | 6.4–9.4 | *Window Seat* slides into the empty list. Closer: *added by guest · Apr 1 · 7:59*. **DAY 1**, **A GUEST?! 👤** | "One new song. Added by: a guest." |
| 4 | 9.4–13.1 | *Ink on Your Sleeve. Late Bus Home. Loud in the Library.* 🔍 **DAY 2, 3, 4** | "The next day, there was another one. And another. And another." |
| 5 | 13.1–15.6 | Ten more run down the screen. **DAY 5 … 14**, **EVERY SCHOOL DAY 📚** | "One new song, every single school day." |
| 6 | 15.6–17.5 | The classroom clock ticks over to 7:59. Her phone buzzes; the boy behind her looks up 🔍. **7:59 ⏰** | "Always at seven fifty-nine." |
| 7 | 17.5–22.1 | Dee, by the lockers. **SUSPECT #1: DEE**, **NOPE ❌**, **PODCASTS 🎙️** | "I asked my best friend." (Dee) "Not me. I only listen to podcasts." |
| 8 | 22.1–25.2 | Max, over his cereal. **SUSPECT #2: MAX**, **ALSO NOPE ❌** | "I asked my little brother." (Max) "You have a playlist?" |
| 9 | 25.2–28.0 | Her face, before and after the chorus. Behind her, he's smiling 🔍. **REALLY GOOD 🔥** | "The worst part? The songs were really good." |
| 10 | 28.0–30.7 | Rain. She dances at the bus stop in a yellow raincoat 🔍. **WEEK 3**, **DANCING 💃** | "By week three, I was dancing at the bus stop." |
| 11 | 30.7–32.4 | 7:59 again. He's worried this time. **THU · APRIL 30** | "Then, on the last day of April…" |
| 12 | 32.4–36.1 | Song 22 slides in: *?* **DAY 22**, **NO NAME**, **JUST A "?"** | "…the new song had no name. Just a question mark." |
| 13 | 36.1–38.6 | Three swipes of her thumb, back up to the top. **SONG #1 ⬆️** | "So I scrolled back up to the very first song." |
| 14 | 38.6–41.0 | Everything goes dim except the first letters. **FIRST LETTERS 👀** | "And I read only the first letters." |
| 15 | 41.0–46.6 | The letters light up and fly out of the list, one word at a time: ***WILL YOU / GO TO / PROM? / WITH ME?*** | "Will… you… go… to… prom? With me?" |
| 16 | 46.6–50.5 | Her face doesn't move. A bubble: *AAAAAAAH!* The camera pulls back: class is on. **HISTORY CLASS 🤐** | "I screamed. On the inside. I was in history class." |
| 17 | 50.5–53.1 | She looks left, she looks right. Behind her a notebook goes up, with a name on it 🔍. **BUT WHO? 🕵️**, **NO SIGNATURE 🤷‍♀️** | "But who? Nobody had signed it." |
| 18 | 53.1–56.3 | The first four rows light up. **WILL. 😳** | "Then I read the first word again. Will." |
| 19 | 56.3–60.2 | The focus slides past her shoulder to the boy two rows back. His notebook: *HISTORY, Will*. **W · I · L · L ✍️** | "The quiet boy from history. He'd signed it with the first four songs." |
| 20 | 60.2–66.3 | Three titles light up, and a seating map draws where each one points. **DIRECTIONS 🧭** | "And three of the songs were directions. Two Rows Behind. Over Your Shoulder. If You Turn Around." |
| 21 | 66.3–67.8 | She turns around | "So I turned around." |
| 22 | 67.8–69.9 | The notebook comes down. He waves | (Will) "Hi." |
| 23 | 69.9–73.6 | She turns back and types. Behind her, he waits. **3 SONGS 🎵** | "I didn't say a word. I just added three songs of my own." |
| 24 | 73.6–75.3 | His phone. *You Could've Just Asked. Everyone's Looking. Save Me a Dance.* ***Y E S*** | – |
| 25 | 75.3–76.5 | They both laugh. **YES! ❤️** | "Yes." |
| 26 | 76.5–80.8 | **END CARD.** The prom: one pair of earbuds for two. *"The Playlist" 🎵 · "22 songs. 1 question. 3 songs back." · "What does your playlist spell? 👇"* | – |

### Hidden clues (for the pinned comment and replies)

1. **He signed it on day 4.** By 0:13 the first four songs are on the screen, and they spell his name.
2. **He's there the whole time.** Will sits over her shoulder in the very first classroom shot, and his phone is out every time a song lands in class.
3. **His notebook gives him away.** When she asks "But who?", he hides behind it, and it has his name on it, a few seconds before she works it out.
4. **The songs are about her.** She has the window seat (song 1), and the yellow raincoat (song 5).
5. **The prom poster** is on the wall on April first, and next to Dee's locker.
6. **22 weekdays.** April 2026 really has exactly 22: 21 letters and a question mark.
7. **She answers two minutes later.** All his songs say 7:59. Hers say 8:01.
8. **Listen to it.** Every song has its own note. When the letters light up in order, the notes make a tune, and Y, E, S finish it.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hook, the message, *"Hi."* and *"Yes."* sit a little hotter |
| Ambience | The history room: a quiet class, and the same class further away whenever we're in the phone. The lockers: a school hall. The kitchen: a quiet room. The bus stop: rain. The prom: a crowd |
| Music | An original score (`tools/compose_playlist.py` → FluidSynth → hall reverb), placed on the word cues. **The message is in the music too.**<br>• every song owns one note, and it rings when the song lands<br>• a lo-fi beat with an electric piano; for each suspect a sneaking bass and a shrug<br>• the bus stop: the whole band<br>• "?": the beat drops out, and an F sharp hangs<br>• **the letters: all 21 notes in order, and they're a tune**<br>• W, I, L, L (D, G, B, A) is his theme<br>• **Y, E, S (B, D, G) finish the tune**, and the prom plays all of it |
| SFX | Procedural (`tools/make_sfx_playlist.py`): a song landing, the clock, the scroll, a letter leaving the list. The rest are reused from the earlier films (listed in `README.md`) |
| Master | `tools/mix_playlist.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, and further under the key lines; then a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures −14.1 LUFS, −3.2 dBTP) |

## Upload text

**Title:** Someone kept adding songs to my playlist… then I noticed the pattern 🎵 #shorts

**Description:**
One new song. Every single school day. Always at 7:59. Nobody would admit it… until I read ONLY the first letters. 👀🎵
An animated short story. What does your playlist spell? 👇
All songs and artists are made up. Voices are AI-generated (Kokoro text-to-speech).
#shorts #playlist #prom #storytime #animation #plottwist #shortfilm #promposal #highschool #wholesome #lovestory

**Pinned comment:** "Pause at 0:13 👀 He'd already signed it on day 4. And look who's over her shoulder in the very first classroom shot… 🎵 What does YOUR playlist spell? 👇"
