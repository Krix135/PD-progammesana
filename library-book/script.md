# Grandpa's Library Book 📖

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **83.66 s**. One video, no parts.
- **Story:**
  - Nora borrows an old copy of *Jane Eyre* from the bottom shelf. Nobody has borrowed it since 1976.
  - In the margins she finds pencil notes written back and forth between two strangers. One borrowed it each week and wrote, the other borrowed it the next week and wrote back. They did this for the whole book, for a whole year.
  - They never signed their names. He drew a little flower and she drew a little star.
- **The cliffhanger:** on the very last page, next to *"Reader, I married him,"* he wrote: *"Saturday. The fountain in the park. I'll wear a blue scarf."* There's no answer.
- **The twist:**
  - Nora shows the book to her grandma. She turns the pages, goes quiet, and starts crying: *"That's your grandpa's handwriting."*
  - The little stars were hers. Fifty years ago they fell in love in that book, before they ever met. *"I never wrote back. I just… went."*
- **Payoff:**
  - Grandpa has been gone two years. They borrow the book one last time, and Grandma finally writes back under his note: *"Yes. Every Saturday since."*
  - They put it back on the shelf, *"for whoever finds it next."*
- **Hook:** *"Someone left LOVE NOTES in a library book… 50 YEARS AGO 📖"*
  - Frame one is a margin, close. A pencil writes *"I wonder what you look like"* with a little flower. A second pencil answers below it: *"Like someone who reads too slow"* with a star.
  - At 2.6 s the camera pulls back off the page.
  - At 3.3 s the DATE DUE card appears, and the last stamp, **1976**, thumps down on *"ago."*
- **Holding to the end:**
  - The two voices of the notes are heard, so the viewer roots for them from the first exchange (*"Rude. But fair."*).
  - The WEEK counter races from 1 to 40 as the stamps fill the card.
  - The last note is a date, a place and a scarf, and then: NO ANSWER. Did she go?
  - The fridge photo and the star on the shopping list are in Grandma's kitchen before anyone says a word.
  - The answer comes in two steps: *"were hers"*, then the park in 1976.
  - The last beat is Grandma's reply, fifty years late, in her own hand.
- **Narrator and voices:**
  - Nora tells the story. Sam and June read their own notes. Grandma speaks twice.
  - All four are Kokoro voices (free, open source, made locally). They are AI voices.
    - Nora: a blend of `af_heart` (60%) and `af_kore` (40%), hushed in the hook.
    - Sam: a blend of `am_puck` (60%) and `am_michael` (40%), a little slower.
    - June: a blend of `bf_emma` (60%) and `bf_isabella` (40%), British.
    - Grandma: `bf_emma` at 0.84 speed. Young June and Grandma share the same voice.
- **Style:**
  - The same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
  - The printed pages are real *Jane Eyre* (1847, public domain).
  - 1976 is warm, faded film with grain and dust. The only colour that stays bright is the blue of his scarf, so the eye finds it everywhere: in 1976, on the fridge photo and over Grandpa's armchair.
- **End card:** the library shelf, the book glowing softly in its place. *"Grandpa's Library Book 📖" · "Tag someone" · "who'd write back ✏️"*

## Voiceover

`[nora]`, `[sam]`, `[june]` and `[gran]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [nora] [hushed] Someone left love notes in a library book... fifty years ago.
> I found it on the bottom shelf.
> Nobody had borrowed it since nineteen seventy-six.
> On page twenty-three, someone had underlined a line.
> And in the margin, in pencil...
> [sam] Whoever underlined this... you have good taste.
> [nora] Three pages later, someone wrote back.
> [june] Whoever wrote that... you have terrible handwriting.
> [sam] Rude. But fair.
> [nora] They kept going. The whole book.
> Every week, one of them borrowed it... and wrote back.
> They never signed their names. He drew a little flower. She drew a little star.
> And on the very last page, next to the line, Reader, I married him...
> [sam] Saturday. The fountain in the park. I'll wear a blue scarf.
> [nora] That was it. No answer.
> I had to know if she went.
> So I showed it to my grandma.
> She turned the pages... and went quiet.
> Then she started crying.
> [gran] [crying] That's your grandpa's handwriting.
> [nora] And the little stars...
> were hers.
> Fifty years ago, they fell in love in this book... before they ever met.
> [gran] I never wrote back. I just... went.
> [nora] Grandpa's been gone two years.
> So we borrowed the book one last time...
> and Grandma finally wrote back.
> [gran] [soft] Yes. Every Saturday since.
> [nora] Then we put it back on the shelf...
> for whoever finds it next.

The voiceover is 214 words. Spoken, it runs from 0.2 s to 79.6 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 1.03 for Nora, 0.98 for Sam, 1.0 for June and 0.84 for Grandma. It also sets per-sentence pauses and speeds:

- a slower hook, with a held beat after *"…fifty years ago."*;
- *"Rude."* quick, then a beat after *"But fair."*;
- Sam's last note slow, with the longest pause of the first half after *"I'll wear a blue scarf."*;
- *"No answer."* slower;
- *"Then she started crying."* followed by a long pause before Grandma speaks;
- *"were hers."* slowest of Nora's lines;
- *"I just…"* with a beat before *"went."*;
- *"Yes. Every Saturday since."* with room after it.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it) and while the notes are being written (the handwriting carries them): his first note, her reply and "Rude. But fair.", "Saturday…" and Grandma's reply.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–3.3 | **HOOK.** A margin on page 113, close. A pencil writes *"I wonder what you look like"* 🌼 and a second pencil answers *"Like someone who reads too slow"* ⭐. The camera pulls back off the page. Text: ***"Someone left LOVE NOTES" / "in a library book…"*** | "Someone left love notes in a library book…" |
| 2 | 3.3–4.2 | The DATE DUE card, close. The last stamp lands with a thump: DEC 4 1976. ***"50 YEARS AGO"*** 📖 | "…fifty years ago." |
| 3 | 4.2–6.0 | The library, from the top of the bookcase down to the bottom shelf. One old green spine glows: *JANE EYRE*. Her hand eases it out | "I found it on the bottom shelf." |
| 4 | 6.0–7.3 | Nora hugging the book. She blows the dust off the top | "Nobody had borrowed it…" |
| 5 | 7.3–9.2 | The card, close. 40 stamps, all 1976; the last one is circled. **LAST BORROWED: 1976**. Then her own date is stamped in red: DEC 26 2026 🔍 | "…since nineteen seventy-six." |
| 6 | 9.2–12.5 | The book opens and a page turns to **PAGE 23**. A line is underlined in pencil: *"I can do without one bit of love or kindness; but I cannot live so"* 🔍 | "On page twenty-three, someone had underlined a line." |
| 7 | 12.5–17.4 | **IN PENCIL…** In the margin, a ghostly 1976 hand writes: *"Whoever underlined this… you have good taste."* 🌼 | "And in the margin, in pencil… / Whoever underlined this… you have good taste." |
| 8 | 17.4–19.6 | Two pages turn: **PAGE 26** | "Three pages later, someone wrote back." |
| 9 | 19.6–25.1 | Her hand, smaller and slanted: *"Whoever wrote that… you have terrible handwriting."* ⭐ Under it, his: *"Rude. But fair."* 🌼 | "Whoever wrote that… you have terrible handwriting. / Rude. But fair." |
| 10 | 25.1–27.1 | The pages riffle by, every margin full of notes in both hands 🔍 | "They kept going. The whole book." |
| 11 | 27.1–30.1 | The DATE DUE card fills up, stamp after stamp, faster and faster: **WEEK 1** → **WEEK 40**. Every date is a Saturday 🔍 | "Every week, one of them borrowed it… and wrote back." |
| 12 | 30.1–34.4 | A note pair, close: *"Favourite line?"* / *"Ch. 34. 'Rather be happy than dignified'"*. The flower draws itself: **HIM** 🌼. Then the star: **HER** ⭐ | "They never signed their names. He drew a little flower. She drew a little star." |
| 13 | 34.4–38.2 | A riffle to **THE LAST PAGE**: *CHAPTER XXXVIII. Conclusion.* *"Reader, I married him."* is underlined | "And on the very last page, next to the line, Reader, I married him…" |
| 14 | 38.2–42.5 | His last note writes itself: *"Saturday. The fountain in the park. I'll wear a blue scarf."* 🌼 | (Sam) "Saturday. The fountain in the park. I'll wear a blue scarf." |
| 15 | 42.5–44.7 | The camera slides down the empty margin below it. The light dims. **NO ANSWER.** | "That was it. No answer." |
| 16 | 44.7–46.2 | Nora at the library table, lowering the book, thinking | "I had to know if she went." |
| 17 | 46.2–48.1 | Grandma's kitchen. Grandma and Nora at the gingham table, a teapot steaming. Nora slides the book across. On the fridge, a photo and a shopping list 🔍 | "So I showed it to my grandma." |
| 18 | 48.1–49.5 | The book, close. Grandma's hand turns a page | "She turned the pages…" |
| 19 | 49.5–50.8 | Grandma, close. She stops smiling | "…and went quiet." |
| 20 | 50.8–52.5 | Grandma, closer. A tear; a hand to her mouth | "Then she started crying." |
| 21 | 52.5–53.9 | Page 23. Her finger traces his first note | (Grandma) "That's your grandpa's handwriting." |
| 22 | 53.9–55.3 | The fridge photo, close: a young couple at a fountain, *Dec. '76*. He wears a blue scarf. **THE BLUE SCARF** | |
| 23 | 55.3–56.6 | Her star in the margin, glowing | "And the little stars…" |
| 24 | 56.6–58.1 | The shopping list on the fridge: milk, eggs, tea bags, lemons, biscuits… and a little star ⭐. **IT WAS GRANDMA** | "…were hers." |
| 25 | 58.1–62.3 | 1976, split screen. Top: **SATURDAY**: Sam at the library table in his blue scarf, writing. Bottom: **THE NEXT SATURDAY**: June at the same table, writing back | "Fifty years ago, they fell in love in this book… before they ever met." |
| 26 | 62.3–64.0 | **DEC 11, 1976.** The park in winter. Sam waits by the fountain with the book, looking around | (Grandma) "I never wrote back." |
| 27 | 64.0–65.2 | June walks in from the left | (Grandma) "I just…" |
| 28 | 65.2–66.8 | He turns, sees her, and waves | (Grandma) "…went." |
| 29 | 66.8–68.8 | The lounge today. Grandpa's empty armchair, the blue scarf over its arm, their photo on the side table | "Grandpa's been gone two years." |
| 30 | 68.8–69.7 | The library. Grandma hugs the book, wearing the blue scarf 🔍; Nora beside her | "So we borrowed the book one last time…" |
| 31 | 69.7–70.9 | The card: a new stamp lands in red under Nora's, JAN 2 2027 🔍 | |
| 32 | 70.9–76.3 | The last page. Grandma's hand, with a real pencil, writes under his note: *"Yes. Every Saturday since."* ⭐ | "…and Grandma finally wrote back. / (Grandma) Yes. Every Saturday since." |
| 33 | 76.3–80.1 | The bottom shelf. Grandma's hand, with her wedding ring, slides the book back into its place 🔍 | "Then we put it back on the shelf… for whoever finds it next." |
| 34 | 80.1–83.7 | **END CARD.** The shelf, the book glowing softly. *"Grandpa's Library Book 📖" · "Tag someone" · "who'd write back ✏️"* | |

### Hidden clues (for the pinned comment and replies)

1. **Every stamp is a Saturday.** All 40 dates on the DATE DUE card, MAR 6 to DEC 4 1976, are Saturdays. The meeting, DEC 11, is the very next Saturday. Nora's two stamps, DEC 26 2026 and JAN 2 2027, are Saturdays too: *"Every Saturday since."*
2. **She started it.** The line on page 23 (*"I can do without one bit of love or kindness; but I cannot live so"*) is underlined in *her* pencil. His first note answers her underline, not the other way round. The underline in the hook (*"I am no bird; and no net ensnares me"*) is hers too.
3. **It's on the fridge the whole time.** The photo of the couple at the fountain and the shopping list with a little star are on Grandma's fridge from her very first shot, before the book is even open.
4. **The blue scarf.** In 1976 every colour fades except the scarf's blue, and even the blue books on the library shelves are gone. Today the same scarf hangs over Grandpa's armchair, and when they borrow the book one last time, Grandma is wearing it.
5. **The same voice.** Young June and Grandma are read by the same voice.
6. **The notes in between** (pause during the riffle):
   - *"Chapter 5 made me cry"* / *"Me too. Don't tell anyone"*
   - *"Rochester is the worst"* / *"I'll be better"*
   - *"Do you read anything else?"* / *"Only this. Every week."*
7. **Her ring.** It's on her hand as she slides the book back onto the shelf.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above), EQ'd, compressed and limited in the mix. The hushed hook and Grandma's lines sit a little hotter |
| Ambience | The book close-ups: the library's quiet air, far back. The library: the big quiet room, the air, a far step, a page somewhere, a whisper. Grandma's kitchen: the room, the fridge humming, a wall clock ticking (as she goes quiet, only the clock is left). 1976: the same library, older and thinner. The park, December 1976: the fountain and the birds, a little faded. The lounge: the room and the clock, louder. All of it steps back under each line |
| Music | An original score (`tools/compose_book.py` → FluidSynth → hall reverb), placed on the word cues. One theme, **the notes**: a waltz in F major in two halves, like two people writing back and forth. The **question** (his) stops on C, open; the **answer** (hers) comes home to F.<br>• hook: piano and celesta from the first frame. The question is on the celesta as he writes, and the answer is on the music box as she replies. Tremolo strings swell into "fifty years ago", landing as a soft hit in D minor as 1976 thumps down<br>• library: a curious pizzicato tiptoe, a glitter for the dust, a low thump for her stamp<br>• page 23: a harp for the page, a held chord, tremolo for "in pencil…"<br>• the notes: the question on the clarinet under his voice, the answer on the flute under hers; two pizzicato notes for "Rude. But fair."<br>• the whole book: the waltz, with clarinet and flute trading halves over harp and pizzicato; a harp curl after "flower", a twinkle after "star"<br>• the last page: it slows, and strings swell into "Reader, I married him". Then "Saturday…" is the question alone on the piano, left hanging on C<br>• no answer: the chord just hangs and stops<br>• Grandma: a quiet piano pulse; it thins to one note as she goes quiet; a cello as she cries<br>• reveal: a bloom on "your grandpa's handwriting", stars twinkling, "were hers" on the glockenspiel<br>• fifty years: the question on strings; then the answer on the piano, landing on F exactly on her "went."<br>• gone: D minor, the cello alone<br>• one last time: a thump for the stamp, rising into "finally wrote back"<br>• yes: the answer, full and warm, on strings, piano and horn<br>• put back: the question again on the music box, for the next reader<br>• end card: the answer's last bar, F major, held |
| SFX | Procedural (`tools/make_sfx_book.py`): a pencil writing (graphite on old paper, strokes and lifts), an old page turning, pages riffling, a tight book eased off a shelf, a hardback set down, blowing the dust off, a library date stamp (ratchet, thunk, spring), the card slid out of its pocket, a park fountain, a library by day. The pencil follows the handwriting word by word, and every stamp on the card gets its own thunk. Also used: from *The Umbrella Girl*, the whoosh, swish and boom, the riser, the clock tick and the birds; from *The First Date*, the room tone, a step on gravel (her steps to the fountain) and the fabric (he turns); from *The Lost Ring*, the glint, the "sing" and the tink; from *The Snow Heart*, the stamps under the on-screen words; from *The Night Shift Notes*, the fridge |
| Master | `tools/mix_book.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, the music's mid band dipped while someone is speaking, and further ducking under the hook, the notes, "Saturday…", Grandma's lines and the ending; then the gain set in numpy with a soft ceiling and a linear loudnorm pass. −14 LUFS integrated, −2 dBTP |

## Upload text

**Title:** Someone left love notes in a library book… 50 years ago 📖 #shorts

**Description:**
She borrowed an old library book and found pencil notes in the margins, written back and forth between two strangers… so she showed it to her grandma. 📖❤️
An animated short story. Tag someone who'd write back ✏️
Voices are AI-generated (Kokoro text-to-speech).
#shorts #librarybook #lovestory #storytime #animation #grandparents #lovenotes #wholesome #shortfilm #janeeyre #romance

**Pinned comment:** "Look at the DATE DUE card… every single stamp is a SATURDAY 🥺 And who underlined that line on page 23 first? Not him. HER ⭐ Grandma started it all 👀 (Bonus: the photo of the fountain is on her fridge from her very first shot… and her shopping list still ends with a little star ⭐ Now watch what she wears to the library at the end 🧣💙)"

**AI disclosure:** when uploading, answer **Yes** to "Altered or synthetic content". The voices are AI (Kokoro text-to-speech). The pictures are hand-coded 2D animation.

**Other title ideas:**
- "My grandma cried when she saw the notes in this library book… 📖 #shorts"
- "Two strangers wrote back and forth in a library book for a whole year… 📖 #shorts"
