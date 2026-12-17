# The Blinking Lights 💡

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **78.5 s**. One video, no parts.
- **Story:**
  - Nora moves to the city in November. No friends; her first Christmas alone.
  - Across the street, one window has a string of Christmas lights. Every night at ten they start blinking. Not twinkling: blinking. Short, long… short, long, short.
  - When she was eight, her grandpa taught her Morse code. So she writes it down: *ARE YOU LONELY TOO?* Every night, the same question. Nobody ever answers.
- **The twist:** on December 23rd she puts her desk lamp on the windowsill and blinks back: long, short, long, long. Short. Short, short, short. **YES.**
- **Payoff:** his lights go dark… then every single bulb lights up at once. On Christmas Eve his window is dark, and someone knocks on her door: Ben, with two hot chocolates. *"I've been asking that question for two Christmases. You're the first one who answered."* He learned Morse code just to ask. This year there are lights in her window too. They only say one word.
- **Hook:** *"My neighbor's CHRISTMAS LIGHTS 💡 were sending me a SECRET MESSAGE 🤫"*
  - Frame one is his window across the street, the string of lights already blinking, and a decoder at the bottom of the screen catching the letters: A… R… E…
  - At 3.7 s, her face in the dark, lit in pink and gold by the blinking. *"…and I was the only one / who could READ IT 👀"*
  - The lights really blink *ARE YOU LONELY TOO* in Morse, so the hook rewards anyone who pauses it.
- **Holding to the end:**
  - The **decoder** turns every blink into a dot or a dash and spells the letter. It runs in the hook, under "short, long…", in grandpa's flashback, on the notepad and under her answer, so the viewer learns to read along.
  - The question is held back: the notepad fills letter by letter (A R E · Y O U · L O N E L Y · T O O) before the line is said.
  - After the answer, the beats keep coming: YES, his lights going dark, every bulb at once, Christmas Eve's dark window and the footprints, the knock, Ben, his two lines, his name, the chart he practised on, and her own lights blinking YES at the end.
- **Narrator and voices:**
  - Nora tells the story. Grandpa says one line in the flashback; Ben says two at her door.
  - All three are Kokoro voices (free, open source, made locally). They are AI voices.
    - Nora: a blend of `af_aoede` (50%), `af_heart` (30%) and `af_nicole` (20%), hushed in the hook.
    - Grandpa: `am_onyx` (70%) and `am_echo` (30%), a little slower.
    - Ben: `am_liam` (60%) and `am_michael` (40%).
- **Style:**
  - The same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
  - A snowy city street at night, seen across from her window: a brick building with fire escapes, warm and dark windows, and one window with a string of coloured bulbs.
  - Her apartment is dark blue and lamp-lit. Grandpa's radio shack is sepia.
  - The clock, the notepad, the lamp switch and the Morse chart are shot as table-top inserts against warm bokeh.
- **End card:** her building at night, her window strung with lights blinking YES, two silhouettes inside; the picture dims. *"The Blinking Lights 💡" · "Tag someone who'd" · "blink back ✨"*

## Voiceover

`[nora]`, `[grandpa]` and `[ben]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [nora] [hushed] My neighbor's Christmas lights were sending me a secret message... and I was the only one who could read it.
> I moved to the city in November. No friends. My first Christmas alone.
> Across the street, one window had a string of Christmas lights.
> Every night at ten, they started blinking.
> Not twinkling. Blinking. Short, long... short, long, short.
> When I was eight, my grandpa taught me Morse code.
> [grandpa] Short, long. That's an A, kiddo.
> [nora] So I grabbed a pen... and wrote it down.
> A, R, E. Y, O, U. L, O, N, E, L, Y. T, O, O.
> Are you lonely too?
> Every night, the same question. Nobody ever answered.
> So on December twenty-third, I grabbed my desk lamp... and answered.
> Long, short, long, long. Short. Short, short, short.
> Yes.
> His lights went dark.
> Then every single bulb lit up at once.
> On Christmas Eve, his window was dark.
> Then someone knocked on my door.
> He was holding two hot chocolates.
> [ben] I've been asking that question for two Christmases. You're the first one who answered.
> [nora] His name is Ben. He learned Morse code just to ask.
> This year, there are lights in my window too. They only say one word.

The voiceover is 201 words. Spoken, it runs from 0.2 s to 74.7 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 1.03 overall, 0.95 for grandpa and 0.98 for Ben. It also sets per-sentence pauses and speeds:

- a slower hook, with a held beat after *"…who could read it."*;
- *"No friends."* clipped, *"My first Christmas alone."* slower, with room after it;
- *"Not twinkling."* and *"Blinking."* close together;
- the Morse read slowly and evenly (*"Short, long…"*, *"Long, short, long, long."*), so the lights can switch on each word;
- the letters speeding up word by word (A, R, E is the slowest; L, O, N, E, L, Y the fastest), then a long pause before *"Are you lonely too?"*, which is slow;
- *"Yes."* slow, with a long pause after, and another long pause after *"His lights went dark."*;
- *"You're the first one who answered."* a little slower.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot, and the Morse that follows the words ("short, long…") re-times with it.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it), while the decoder spells "short, long…" over the street, over the notepad and the question, and under her answer and the *"Yes."*, where the words are already on screen.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–3.7 | **HOOK.** His window across the street at night, snow falling, a string of coloured bulbs round the frame blinking. Two mugs on his sill 🔍, a paper taped to his glass 🔍. The decoder at the bottom catches A, R, E 🔍. Text: ***"My neighbor's" / "CHRISTMAS LIGHTS" 💡 / "were sending me" / "a SECRET MESSAGE" 🤫*** | "My neighbor's Christmas lights were sending me a secret message…" |
| 2 | 3.7–6.5 | Nora in her armchair in the dark, pen and notepad in her hands, her face lit pink and gold every time his lights come on. She smiles on "read it". The decoder keeps spelling. ***"…and I was the only one" / "who could READ IT" 👀*** | "…and I was the only one who could read it." |
| 3 | 6.5–8.5 | Her new apartment, carrying a box marked BOOKS. Grandpa's brass telegraph key sits on top of her bookshelf 🔍. **NOVEMBER** | "I moved to the city in November." |
| 4 | 8.5–11.4 | She sits alone in the armchair by the big window with a hot chocolate, and closes her eyes on "alone". **1st CHRISTMAS · ALONE** | "No friends. My first Christmas alone." |
| 5 | 11.4–15.0 | Out of her window: the building across the street, and one window with a string of Christmas lights | "Across the street, one window had a string of Christmas lights." |
| 6 | 15.0–16.2 | Her bedside clock: **9:59** flips to **10:00** | "Every night at ten," |
| 7 | 16.2–17.5 | His window: the lights start blinking | "…they started blinking." |
| 8 | 17.5–19.4 | **NOT TWINKLING**, then the lights flash three times, hard. **BLINKING 💡** | "Not twinkling. Blinking." |
| 9 | 19.4–22.2 | His window again. The lights switch on with each word she says; the decoder draws the dots and dashes and spells A, R | "Short, long… short, long, short." |
| 10 | 22.2–25.1 | Sepia, **AGE 8**: grandpa's radio shack. Little Nora beside him at the desk, the radio glowing. **MORSE CODE 📻** | "When I was eight, my grandpa taught me Morse code." |
| 11 | 25.1–26.6 | Close on the brass key: his finger taps short, long. The decoder draws • — | (Grandpa) "Short, long." |
| 12 | 26.6–29.1 | Grandpa and little Nora; the decoder spells **A** | (Grandpa) "That's an A, kiddo." |
| 13 | 29.1–31.6 | Back in the armchair, she grabs a pen and a notepad and writes, his lights blinking behind her | "So I grabbed a pen… and wrote it down." |
| 14 | 31.6–36.4 | The notepad, *10:00 pm*: dots and dashes in red, each letter written under its code as she says it. The title fills in at the top: ARE YOU LONELY TOO? | "A, R, E. Y, O, U. L, O, N, E, L, Y. T, O, O." |
| 15 | 36.4–38.2 | Nora, close, hand on her heart, a tear. ***"ARE YOU" / "LONELY TOO?" 🥺*** | "Are you lonely too?" |
| 16 | 38.2–40.0 | His window under the moon, blinking; the date chip counts **DEC 3 → DEC 22** | "Every night, the same question." |
| 17 | 40.0–41.7 | The camera pulls back: every other window on his building goes dark, one by one. Only his still blinks. **NOBODY ANSWERED** | "Nobody ever answered." |
| 18 | 41.7–44.9 | **DEC 23.** She stands up, takes the desk lamp off her desk and carries it to the window | "So on December twenty-third, I grabbed my desk lamp…" |
| 19 | 44.9–46.1 | From behind: she reaches up to the lamp on the sill | "…and answered." |
| 20 | 46.1–48.5 | Close on the lamp: her finger presses the switch, the beam flashes. The decoder draws — • — — · • and spells Y, E | "Long, short, long, long. Short." |
| 21 | 48.5–50.1 | Her window, seen from his side of the street: the lamp blinks • • • and the decoder spells S | "Short, short, short." |
| 22 | 50.1–51.4 | From her window: her lamp on the sill in the foreground, his window across the street. **YES 💡** | "Yes." |
| 23 | 51.4–53.2 | His lights go dark. The street dims | "His lights went dark." |
| 24 | 53.2–55.8 | Every bulb at once, in a burst of sparkles, and a silhouette in his window waving. **EVERY. SINGLE. BULB.** | "Then every single bulb lit up at once." |
| 25 | 55.8–58.3 | **DEC 24 · CHRISTMAS EVE.** His window is dark. The camera tilts down: fresh footprints in the snow cross the street from his door to hers 🔍 | "On Christmas Eve, his window was dark." |
| 26 | 58.3–60.3 | Her front door, from inside. Two knocks. **KNOCK KNOCK 🚪** | "Then someone knocked on my door." |
| 27 | 60.3–62.6 | The door swings open on the hallway: Ben, snow on his red beanie and his shoulders, holding two hot chocolates. **TWO HOT CHOCOLATES ☕** | "He was holding two hot chocolates." |
| 28 | 62.6–67.5 | Ben, close, blushing, holding the mugs out to her. **2 CHRISTMASES 🎄**, then **THE FIRST ONE ❤️** | (Ben) "I've been asking that question for two Christmases. You're the first one who answered." |
| 29 | 67.5–68.7 | The two of them by her window, mugs in hand. **BEN** | "His name is Ben." |
| 30 | 68.7–70.8 | His Morse chart, taped up, with *ARE YOU LONELY TOO?* practised in pencil and *practice!!* 🔍, and the book *Morse Code for absolute beginners*. **JUST TO ASK 🥹** | "He learned Morse code just to ask." |
| 31 | 70.8–78.5 | **THIS YEAR.** Her building at night: her window strung with lights, two silhouettes inside. Her lights blink YES on a loop and the decoder spells it. **YES 💡** on *"one word."* Then the **END CARD**: the camera pulls back, the picture dims. *"The Blinking Lights 💡" · "Tag someone who'd" · "blink back ✨"* | "This year, there are lights in my window too. They only say one word." |

### Hidden clues (for the pinned comment and replies)

1. **The hook really is Morse.** The lights in the first five seconds blink *ARE YOU LONELY TOO* with real Morse timing. Pause it and the decoder at the bottom spells it out.
2. **Two mugs on his windowsill.** From the very first frame there are two mugs on his sill, every night. He was always planning to bring her one.
3. **The paper taped to his window** is a printed Morse chart. He's a beginner; he learned it just to ask.
4. **Grandpa's telegraph key** is on top of her bookshelf from the first shot of her apartment.
5. **The footprints.** On Christmas Eve, his window is dark because he's already on his way: the fresh footprints in the snow go from his door to hers.
6. **His practice.** On the chart he's written *ARE YOU LONELY TOO?* in pencil, and *practice!!*
7. **Her answer is real Morse too:** — • — — (Y), • (E), • • • (S). At the end her own lights blink it on a loop.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hushed hook sits a little hotter |
| Ambience | The street at night: the wind and the traffic far below. Her apartment: the radiator ticking and hissing, a fridge humming in the kitchen. The table-top inserts: the same, quieter and duller. Grandpa's shack: a small warm room, a clock ticking, and the radio's static. When his lights die there is only the wind. All of it steps back under each line |
| Morse | His lights "beep" a soft tone (an E, in the key of the score) for every switch-on wherever the message is the point: the hook, the night they start, the code she reads out, the nights she copies it down. Grandpa's key clacks down and up with a radio sidetone. Her lamp's switch clicks for every element of her answer. At the end, her own lights beep YES |
| Music | An original score (`tools/compose_lights.py` → FluidSynth → hall reverb), placed on the word cues. A wintry piano score: lonely in A minor until she answers, warm in C major after; celesta, glockenspiel, music box, harp, strings and a little choir. **The Morse is music:** every time his lights switch on, the celesta plays a note (a dot taps, a dash rings), one pitch per letter, so the message sings. Two themes, one shape: *"are you lonely too?"* stops on E, asking; *"yes"* comes home on C.<br>• hook: the Morse on celesta over a cold A minor pad; a swell into a low hit on "read it."<br>• alone: the lonely theme on the piano, slowly<br>• across the street: a celesta twinkle for the string of lights<br>• ten o'clock: pizzicato ticking, and a ding on "ten"<br>• blinking: the Morse starts; a glockenspiel twinkle for "Not twinkling." that stops dead; three stabs on the three flashes of "Blinking."<br>• the code: the five elements as notes over a tremolo<br>• grandpa: the music box plays the *yes* theme (she learned how to answer long before anyone asked); a ding on "A, kiddo."<br>• the letters: a pizzicato pulse; every letter on the notepad a step up the scale; a held breath, then "Are you lonely too?" lands on a low A with the lonely theme and the choir<br>• nobody answered: one falling piano note for each window going dark<br>• December 23rd: the key turns to C major; a heartbeat pulse, the strings rising<br>• her answer: — • — — • • • • as the *yes* theme on piano and celesta, one note per switch of her lamp; a high suspended chord on "Yes."<br>• dark: a minor chord for "His lights went dark.", then nothing<br>• every bulb: a riser, and the biggest hit of the film in C, with choir and sleigh bells and the *yes* theme flying over it on the glockenspiel<br>• Christmas Eve: quiet again, the question on the celesta; the music stops for the knock<br>• Ben: the door opens on a harp and strings; two pings for two mugs; the *yes* theme on the piano under his lines<br>• the end: her lights blink YES on the celesta while the theme comes home, and a last chord on "one word." |
| SFX | Procedural (`tools/make_sfx_lights.py`): a desk lamp's push switch; a telegraph key down and up; radio static; a bedside clock's two beeps at 10:00; a ballpoint writing dots and dashes; a knock on a wooden door; the door opening (latch, hinge, hallway air); a string of lights dying (a falling hum and a click); every bulb at once (contacts crackling, a rising hum, the bloom); her room; grandpa's shack. Also used: from *The Umbrella Girl*, the whoosh, swish and boom, the riser and the heartbeat in the dark; from *The Lost Ring*, the glint; from *The Snow Heart*, the mugs and the footsteps in the snow; from *The Secret Santa*, the snowy street, the sparkle, the moving box, the date flipping and the stamps |
| Master | `tools/mix_lights.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, the music's mid band dipped while someone is speaking, and further ducking under the key lines; then the gain set in numpy with a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures −13.9 LUFS, −3.4 dBTP) |

## Upload text

**Title:** My neighbor's Christmas lights were sending me a secret message… 💡 #shorts

**Description:**
Every night at 10, the Christmas lights across the street blinked the same pattern. Not twinkling. BLINKING. 💡 It was Morse code… and it was asking me a question. 🥺
An animated short story. Tag someone who'd blink back ✨
Voices are AI-generated (Kokoro text-to-speech).
#shorts #christmas #morsecode #christmaslights #storytime #animation #plottwist #shortfilm #wholesome #romance #christmasstory #neighbors

**Pinned comment:** "Pause the first 3 seconds 👀 The lights are blinking REAL Morse code: ARE YOU LONELY TOO 💡 And look at his windowsill… TWO mugs, every single night ☕☕ He was always planning to bring her one. (Bonus: on Christmas Eve, follow the footprints in the snow 👣)"

**AI disclosure:** when uploading, answer **Yes** to "Altered or synthetic content". The voices are AI (Kokoro text-to-speech). The pictures are hand-coded 2D animation.

**Other title ideas:**
- "The lights across the street were blinking Morse code 💡 #shorts"
- "I answered my neighbor's Christmas lights with my desk lamp 💡 #shorts"
