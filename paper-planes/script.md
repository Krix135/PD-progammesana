# The Paper Planes ✈️

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **85.3 s**. One video, no parts.
- **Story:** Two people at windows across a courtyard send each other paper planes with little messages every morning: *"Good morning"*, *"You look sad today"*, *"Smile for me."*
- **Twist:** The camera pulls back. They're both 80, in a care home, and they have been doing this since they were 18.
- **Hook:** *"He sent me a paper plane every morning… for sixty-two years."* The first shot is today's plane: it glides across the courtyard at dawn and an old hand with a wedding ring catches it.
- **Narrators:**
  - Rose tells the story.
  - Tom only ever speaks through his notes: young for the first ones, and old for the late one.
  - The voices are Kokoro (free, open source, made locally): `af_heart` for Rose and `am_michael` for Tom.
  - They are AI voices.
- **Style:** The same 2D look as *The Umbrella Girl*: every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** *"The Paper Planes ✈ · Send this to someone you'd fold one for 💛"*

## Voiceover

`[rose]`, `[tom]` and `[tomold]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [rose] [quietly] He sent me a paper plane every morning... for sixty-two years.
> The first one hit my window when I was eighteen.
> [tom] Good morning.
> [rose] He lived across the courtyard. Third floor. I didn't even know his name.
> So I folded one back... It didn't make it.
> [tom] Sharper wings. Try again tomorrow.
> [rose] Every morning... another plane.
> On my worst day, I didn't even open the window.
> [tom] You look sad today.
> [rose] The next one said:
> [tom] Smile for me.
> [rose] [softly] So I did.
> Rain. Snow. Birthdays. Bad days. Every single morning... a plane.
> [pause] Then one morning... nothing.
> I waited by the window all day.
> At sunset, one plane came. The writing was shaking.
> [tomold] Sorry I'm late. My hands aren't what they used to be.
> [rose] [pause] We were eighteen when it started.
> We're eighty now.
> Married fifty-nine years. He never missed a morning.
> Now our rooms are across a courtyard again... just like when we were eighteen.
> So every morning, he still sends me a plane.
> And every morning... I send one back.
> [smiling] It took me sixty-two years... but mine make it now.

The voiceover is 176 words. Spoken, it runs from 0.3 s to 79.5 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and the speeds: 0.94 for Rose, 0.9 for young Tom and 0.78 for old Tom. It also sets per-sentence pauses and speeds:

- a slow, quiet hook with a long breath after *"…sixty-two years."*;
- quick single words for *"Rain. Snow. Birthdays. Bad days."*;
- a slow *"Then one morning… nothing."*;
- 1.5 s of silence after his late note;
- 1.0 s after *"We're eighty now."* for the pull-back.

In the mix, old Tom's line is aged further: a little lower, a slow tremor and a softer top end.

As in *The Umbrella Girl*, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- Memories of 1964 use the warm, soft "memory" look.
- The white notes are close-ups of the paper in her hands. The words write themselves on as she reads them; the captions stay off there so the note is read once.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–1.6 | **HOOK.** Dawn, autumn. A chase camera rides along behind a big paper plane across a courtyard between two old buildings. Text: *"He sent me a paper plane"* · "THE PAPER PLANES" | "He sent me a paper plane" |
| 2 | 1.6–2.6 | Wider: the plane glides across the yard toward an open window. Text: *"every morning…"* 🔍 the sign by the door: WILLOW COURT · CARE HOME | "every morning…" |
| 3 | 2.6–4.9 | Close: an old hand with a wedding ring (🔍 her red cardigan sleeve) catches it. Text: *"…for 62 YEARS ✈"* | "…for sixty-two years." |
| 4 | 4.9–7.8 | **DAY 1.** Rose at 18 at her window. A plane taps the glass and slides onto the sill; she looks up, surprised, and pushes the sash up | "The first one hit my window when I was eighteen." |
| 5 | 7.8–9.3 | The note unfolds in her hands: *"Good morning"* with a little sun | "Good morning." *(Tom)* |
| 6 | 9.3–12.3 | Her view across the courtyard: the camera pushes in on a boy waving from the third floor. 🔍 One plane in the jar on her sill | "He lived across the courtyard. Third floor." |
| 7 | 12.3–14.3 | Rose, chin on her hand, blushing | "I didn't even know his name." |
| 8 | 14.3–16.2 | Her hands fold a plane, crease by crease | "So I folded one back…" |
| 9 | 16.2–18.0 | She throws it… and it nosedives into the yard by the bicycle | "It didn't make it." |
| 10 | 18.0–21.4 | **DAY 2.** His note: *"Sharper wings. Try again tomorrow :)"* with a plane doodle | "Sharper wings. Try again tomorrow." *(Tom)* |
| 11 | 21.4–22.5 | Her view: his next plane comes straight at the camera. 🔍 Four in the jar now | "Every morning…" |
| 12 | 22.5–24.0 | Across the yard: they wave to each other while the counter rolls from DAY 3 to 140 | "…another plane." |
| 13 | 24.0–27.4 | **DAY 211.** Rain. She stays behind the shut, streaming window; a plane taps the wet glass | "On my worst day, I didn't even open the window." |
| 14 | 27.4–29.3 | A rain-spotted note: *"You look sad today."* | "You look sad today." *(Tom)* |
| 15 | 29.3–30.7 | Her view through the rain: a boy at the window opposite, and the next plane already coming. 🔍 Nine in the jar | "The next one said:" |
| 16 | 30.7–32.4 | The note: *"Smile for me"* with a smiley | "Smile for me." *(Tom)* |
| 17 | 32.4–34.0 | The rain clears and she smiles at the window | "So I did." |
| 18–21 | 34.0–37.3 | **Montage**, one word per shot, with the counter jumping: rain (DAY 389), snow (DAY 1,288), a note *"Happy birthday, Rose!"* with a cake (DAY 2,191), a bad day (DAY 5,117) | "Rain. Snow. Birthdays. Bad days." |
| 22 | 37.3–38.8 | Seasons flicker past the courtyard while the counter races to DAY 22,644 | "Every single morning…" |
| 23 | 38.8–40.5 | One plane, big, against a pink sky | "…a plane." |
| 24 | 40.5–43.9 | **DAY 22,645** (red). Her view at dawn: his window is dark. No plane. 🔍 The jar is full | "Then one morning… nothing." |
| 25 | 43.9–46.4 | The same view from dawn to sunset; a clock ticks | "I waited by the window all day." |
| 26 | 46.4–48.5 | Sunset. His window lights up, and one wobbly plane comes | "At sunset, one plane came." |
| 27–28 | 48.5–56.8 | The note, in shaky, uneven letters: *"Sorry I'm late. My hands aren't what they used to be."* The camera drifts down to the hands holding it: they are old | "The writing was shaking. / Sorry I'm late. My hands aren't what they used to be." *(old Tom)* |
| 29 | 56.8–58.9 | Memory: Rose at 18 waving, then Tom at 18 waving back | "We were eighteen when it started." |
| 30 | 58.9–60.9 | **THE TWIST.** The same window, the same wave: Rose at 80, glasses and white hair. The camera pulls all the way back: the WILLOW COURT CARE HOME sign, a nurse pushing a wheelchair. Text: *"Same window. 62 years later."* | "We're eighty now." |
| 31 | 60.9–62.7 | Their wedding photo in a silver frame | "Married fifty-nine years." |
| 32 | 62.7–64.7 | Tom at 80, waving from his window | "He never missed a morning." |
| 33 | 64.7–67.3 | The courtyard: both of them at their windows, waving | "Now our rooms are across a courtyard again…" |
| 34 | 67.3–69.5 | The same shot in 1964, summer | "…just like when we were eighteen." |
| 35 | 69.5–72.4 | Tom throws today's plane | "So every morning, he still sends me a plane." |
| 36 | 72.4–73.9 | Her old hands fold one | "And every morning…" |
| 37 | 73.9–76.3 | Rose throws it back | "I send one back." |
| 38 | 76.3–78.2 | It sails across the whole courtyard… | "It took me sixty-two years…" |
| 39 | 78.2–79.7 | …and lands in his hand. He smiles | "…but mine make it now." |
| 40 | 79.7–80.6 | Rose at her window, smiling | — |
| 41 | 80.6–85.3 | **End card** over the courtyard as his next plane sets off: "The Paper Planes" ✈ · "Send this to someone you'd fold one for 💛" | — |

### Hidden clues (for the pinned comment and replies)

1. **The ending is the beginning.** The hand in the first shot is old and wears a wedding ring, and the sleeve is the red cardigan Rose wears at 80. The hook is the morning she is telling the story from.
2. **It was a care home all along.** Pause at 0:02. The sign over the door in the courtyard already says WILLOW COURT · CARE HOME.
3. **She kept every one.** Look at the jar on her windowsill: one plane on day 1, then four, then nine… and it is full on the morning no plane came.
4. **Who was late.** The shaky note at sunset is held by old hands: the first sign that the story isn't in 1964 any more.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro `af_heart` (Rose) and `am_michael` (Tom), EQ'd and compressed in the mix; Tom's late note is the same voice aged (a semitone lower, a slow tremor, softer top) |
| Outside | Birds in the courtyard at dawn and by day (only a few on the morning with no plane); rain that follows each shot's rain; a winter wind under the snow. All of it is quieter on the close-ups of the notes and in the memories |
| Music | An original score (`tools/compose_planes.py` → FluidSynth → hall reverb), placed on the word cues. Its theme is a little F-major waltz on a music box, whose first bar rises and then glides down like a paper plane:<br>• hook: a music-box arpeggio at dawn, a warm swell on "for sixty-two years", a celesta glide up as the old hand catches the plane<br>• 1964: the waltz on pizzicato and music box; the music stops for her throw, a flute flutters up… and slides down, and a soft timpani "plop" lands her plane in the yard; "Sharper wings" gets a celesta wink<br>• every day: the flute takes the theme<br>• worst day: D minor piano alone; a held breath on "The next one said:"; the music box on "Smile for me"; strings in F major on "So I did"<br>• seasons: one chord per word, then a crescendo under "Every single morning…" that lands on a harp glissando on "a plane."<br>• nothing: everything stops. A low drone, single piano notes while she waits, a fragile celesta at sunset, the theme on solo piano under "Sorry I'm late…", left hanging on D minor<br>• the twist: the 1964 music box for "We were eighteen", strings rising, and the whole orchestra on "now" as the camera pulls back; the theme on strings and piano for "Married fifty-nine years"; the music box alone again for "just like when we were eighteen"<br>• the ending: a suspended chord on "It took me sixty-two years…", F major with a harp glissando the moment her plane reaches his hand, and the last phrase over the end card, ending on a high music-box F |
| SFX | All procedural (`tools/make_sfx_planes.py`, plus a few Umbrella Girl sounds):<br>• planes gliding past<br>• the paper nose tapping the glass<br>• the old sash window going up<br>• notes unfolding and a plane being folded<br>• her first plane landing in the yard<br>• a clock while she waits all day<br>• an airy swell for the pull-back<br>• the crisp little grab when he catches her plane |
| Master | `tools/mix_planes.py`: ambience automated from what each shot shows; music and busy effects ducked under the voice; −14 LUFS integrated, −1.5 dBTP |

## Upload text

**Title:** He sent me a paper plane every morning for 62 years… ✈️💛 #shorts

**Description:**
Every morning, a paper plane flew across the courtyard to her window. "Good morning." "You look sad today." "Smile for me." Then one morning… nothing. ✈️💛
An animated short story. Send it to someone you'd fold a plane for.
#shorts #lovestory #romance #storytime #paperplane #animation #wholesome #oldcouple #truelove #shortfilm

**Pinned comment:** "Pause at 0:02 and read the sign by the door 👀 It was a care home from the very first second. And watch the jar on her windowsill: she kept every single plane ✈️ Who would you fold one for? 💛"

**Other title ideas:**
- "She waited all day for his paper plane… then the camera pulled back 😭✈️ #shorts"
- "62 years of paper planes across one courtyard ✈️💛 #shorts"
