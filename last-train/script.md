# The Last Train on New Year's Eve 🚉

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **78.1 s**. One video, no parts.
- **Story:**
  - December 31st, 23:41. Lena runs down the stairs to Platform 4 just in time to watch the last train leave. So did he: a stranger skids in behind her with a paper bag of clementines.
  - Two strangers, one empty platform, nineteen minutes to midnight. Her phone is dead. *"Want one? I bought way too many."* They talk about everything (their worst year, what they'd wish for), but they never say their names.
  - At 23:59 they count down with the station clock. Three. Two. One. The whole city lights up. *"Happy New Year, stranger."* Then the night buses come: his goes north, hers goes south. Neither of them asks for a number; it would break the spell.
- **The twist:** one year later, at 23:59, she runs down the same stairs. The platform is empty… then someone comes running down behind her, out of breath, holding a bag of clementines. *"I didn't think you'd remember."* *"I didn't think you would either."*
- **Payoff:** three, two, one, and this time she asks his name first. *"It's Theo."* The board says the last train has DEPARTED. This year they both missed it. On purpose.
- **Hook:** *"I spent NEW YEAR'S EVE 🎆 with a STRANGER… and never got HIS NAME 🤷"*
  - Frame one is the ending: Platform 4 at midnight, two people on a bench from behind, the sky full of fireworks, a willow bursting over the skyline.
  - At 2.2 s, his face lit by the fireworks, round glasses and a striped scarf, with a name tag that says **NAME: ???**
  - The brief's hook was *"We spent New Year's with a stranger… and never got his name."* Lena tells the story on her own, so it is spoken as *"I spent New Year's Eve with a stranger… and never got his name."*
- **Holding to the end:**
  - A **clock chip** at the top of the screen keeps the story's time: DEC 31 23:41… 23:47… 23:58… 23:59, then the countdown seconds, then JAN 1 00:00 on the first firework. In year two it comes back at 23:59 and counts down again. The station clock always agrees with it.
  - The question is in the hook (*who is he?*) and is only answered 70 seconds later, on a name tag that finally says THEO.
  - Year two mirrors year one beat for beat (the stairs, the platform, the bag, the countdown, the fireworks), so every beat of the second half pays off one from the first.
- **Narrator and voices:**
  - Lena tells the story. Theo says four lines.
  - Both are Kokoro voices (free, open source, made locally). They are AI voices.
    - Lena: a blend of `af_bella` (60%) and `af_heart` (40%), hushed in the hook.
    - Theo: `am_fenrir` (50%), `am_puck` (30%) and `am_michael` (20%), a little slower.
- **Style:**
  - The same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
  - An elevated outdoor platform at night in the snow: the canopy, the station clock, an amber departure board, the city skyline across the tracks, and fireworks that light the whole scene in their colours.
  - The bench close-ups are lit by the fireworks. The night buses wait under brick railway arches. The summer platform is in daylight.
  - The phone, the bag, the clementines, the clock face, the calendar and the fruit crate are shot as table-top inserts against bokeh.
- **End card:** the bench from behind again, the two of them sitting close, the sky on fire; the camera rises and the picture dims. *"The Last Train" · "on New Year's Eve 🚉" · "Tag someone you'd" · "miss a train for 🍊"*

## Voiceover

`[lena]` and `[theo]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [lena] [hushed] I spent New Year's Eve with a stranger... and never got his name.
> December thirty-first. Eleven forty-one.
> I ran down the stairs... just in time to watch the last train leave.
> So did he.
> Two strangers. One empty platform. Nineteen minutes to midnight.
> My phone was dead. He had a bag of clementines.
> [theo] Want one? I bought way too many.
> [lena] We talked about everything. Our worst year. What we'd wish for.
> We just never said our names.
> At eleven fifty-nine, we counted down with the station clock.
> Three. Two. One.
> And the whole city lit up.
> [theo] Happy New Year, stranger.
> [lena] Then the night buses came. His went north. Mine went south.
> Neither of us asked for a number. It felt like asking would break the spell.
> All year, I thought about the stranger from Platform Four.
> Every clementine. Every empty platform.
> One year later, at eleven fifty-nine... I ran down the same stairs.
> The platform was empty.
> Then I heard someone running behind me.
> Out of breath. Holding a bag of clementines.
> [theo] I didn't think you'd remember.
> [lena] I didn't think you would either.
> Three. Two. One.
> This time, I asked his name first.
> [theo] It's Theo.
> [lena] This year, we both missed the last train. On purpose.

The voiceover is 205 words. Spoken, it runs from 0.2 s to 74.3 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 1.07 overall and 0.98 for Theo. It also sets per-sentence pauses and speeds:

- a slower hook, with a held beat after *"…and never got his name."*;
- *"Two strangers."* and *"One empty platform."* close together, with room after *"Nineteen minutes to midnight."*;
- *"We just never said our names."* a little slower;
- *"Three."*, *"Two."* and *"One."* slow and evenly spaced, so the station clock can tick on each one;
- *"It felt like asking would break the spell."* slower, with a long pause after;
- *"The platform was empty."* slow, with the longest pause in the film after it;
- Theo's *"I didn't think you'd remember."* and Lena's answer a little slower;
- *"It's Theo."* and *"On purpose."* slow, each with room after.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot, the story clock and both countdowns.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it) and during both countdowns, where the numbers are already on screen.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.2 | **HOOK.** Platform 4 at midnight from behind the bench: two people sitting close, a gold clip in her hair 🔍. The sky is full of fireworks, a gold willow first; the station clock at the top says midnight 🔍; snow. Text: ***"I spent" / "NEW YEAR'S EVE" 🎆 / "with a" / "STRANGER…"*** | "I spent New Year's Eve with a stranger…" |
| 2 | 2.2–4.0 | Theo, close, lit by the fireworks: round glasses, a pink nose, a striped scarf. His name tag says **NAME: ???** ***"…and never got" / "HIS NAME" 🤷*** | "…and never got his name." |
| 3 | 4.0–6.7 | The station clock at 23:41 and the amber board: *23:40 HARBOUR, DEPARTING*. The clock chip appears: **DEC 31 · 23:41** | "December thirty-first. Eleven forty-one." |
| 4 | 6.7–8.0 | She runs down the stairs from the footbridge | "I ran down the stairs…" |
| 5 | 8.0–10.6 | The last train pulls out, faster and faster, and its tail lights go. She is left at the edge of the platform. **THE LAST TRAIN 🚆** | "…just in time to watch the last train leave." |
| 6 | 10.6–11.8 | Theo skids in behind her, a paper bag of clementines in his arms. **SO DID HE 😳** | "So did he." |
| 7 | 11.8–15.9 | The two of them, far apart on the empty platform. **2 STRANGERS**, **1 EMPTY PLATFORM**, **19 MIN TO MIDNIGHT ⏳** | "Two strangers. One empty platform. Nineteen minutes to midnight." |
| 8 | 15.9–17.0 | Her phone: the battery red, *0%* blinking. **0% 📵** | "My phone was dead." |
| 9 | 17.0–18.8 | The paper bag, *FRESH FRUIT* 🔍; his hand comes out with a clementine. **CLEMENTINES 🍊** | "He had a bag of clementines." |
| 10 | 18.8–21.1 | He holds one out to her | (Theo) "Want one? I bought way too many." |
| 11 | 21.1–23.4 | On the bench, side by side, clementines in hand, talking. **OUR WORST YEAR 😩** | "We talked about everything. Our worst year." |
| 12 | 23.4–24.6 | Her open palm with the peeled segments; his hand takes one. **OUR WISHES ✨** | "What we'd wish for." |
| 13 | 24.6–26.5 | The two of them on the bench, a **???** over each head. **NO NAMES 🤐** | "We just never said our names." |
| 14 | 26.5–30.3 | They look up; the camera tilts up to the station clock: **23:59** | "At eleven fifty-nine, we counted down with the station clock." |
| 15 | 30.3–31.3 | The clock face. **3** | "Three." |
| 16 | 31.3–32.2 | Their faces, looking up, counting. **2** | "Two." |
| 17 | 32.2–33.1 | The clock face. **1** | "One." |
| 18 | 33.1–34.7 | **Midnight.** The whole skyline bursts into fireworks; the screen shakes and flashes; they throw their arms in the air. The chip turns to **JAN 1 · 00:00**. **HAPPY NEW YEAR! 🎆** | "And the whole city lit up." |
| 19 | 34.7–36.6 | Theo, close, lit by the fireworks. **…STRANGER 🥲** | (Theo) "Happy New Year, stranger." |
| 20 | 36.6–38.0 | The bus stop under the railway arches; the N12 pulls in | "Then the night buses came." |
| 21 | 38.0–39.0 | His bus pulls away north, him waving from the window, her waving back. **HIS: NORTH 🚌** | "His went north." |
| 22 | 39.0–40.2 | Her bus goes south, her looking back from the window. **MINE: SOUTH 🚌** | "Mine went south." |
| 23 | 40.2–44.3 | Her, through the bus window, the city's lights sliding past; a small smile on "spell". **NO NUMBERS 📵**, then **THE SPELL ✨** | "Neither of us asked for a number. It felt like asking would break the spell." |
| 24 | 44.3–47.5 | The calendar flips from January to December. Beside it is her ticket stub: *CENTRAL → HARBOUR, 31 DEC 23:40, PLATFORM 4* 🔍. **365 DAYS 📅**, then **PLATFORM 4 🚉** | "All year, I thought about the stranger from Platform Four." |
| 25 | 47.5–48.6 | A shop's crate, *CLEMENTINES £2*: her hand (a summer sleeve) takes one 🔍. **EVERY CLEMENTINE 🍊** | "Every clementine." |
| 26 | 48.6–50.3 | Platform 4 on a summer afternoon, her alone in a denim jacket | "Every empty platform." |
| 27 | 50.3–52.8 | Platform 4 at night again, snowing. The chip is back: **DEC 31 · 23:59**. **ONE YEAR LATER** | "One year later, at eleven fifty-nine…" |
| 28 | 52.8–54.5 | She runs down the same stairs | "I ran down the same stairs." |
| 29 | 54.5–56.4 | The platform, empty, and her alone on it. **EMPTY 💔** | "The platform was empty." |
| 30 | 56.4–58.6 | Someone running down the stairs behind her: Theo. She turns. **SOMEONE… 👀** | "Then I heard someone running behind me." |
| 31 | 58.6–61.5 | Theo, out of breath, his breath steaming, the *FRESH FRUIT* bag in his arms 🔍. **CLEMENTINES 🍊** | "Out of breath. Holding a bag of clementines." |
| 32 | 61.5–63.1 | On the bench, close. **HE REMEMBERED 🥹** | (Theo) "I didn't think you'd remember." |
| 33 | 63.1–64.8 | Her, smiling, a hand on her heart | "I didn't think you would either." |
| 34 | 64.8–65.8 | Face to face, looking up at the clock. **3** | "Three." |
| 35 | 65.8–66.7 | The clock face. **2** | "Two." |
| 36 | 66.7–67.6 | They look at each other instead. **1** | "One." |
| 37 | 67.6–69.9 | **Midnight again**, fireworks; she holds out her hand first. **JAN 1 · 00:00**. **WHAT'S YOUR NAME? 🙂** | "This time, I asked his name first." |
| 38 | 69.9–71.1 | He shakes it; his name tag finally says **THEO** | (Theo) "It's Theo." |
| 39 | 71.1–73.4 | The clock at midnight and the board under the fireworks: *23:40 HARBOUR, DEPARTED*. **WE MISSED IT 🚆** | "This year, we both missed the last train." |
| 40 | 73.4–78.1 | The bench from behind, the two of them sitting close, the sky on fire: the hook's shot. **ON PURPOSE 😉** Then the **END CARD**: the camera rises, the picture dims. *"The Last Train" · "on New Year's Eve 🚉" · "Tag someone you'd" · "miss a train for 🍊"* | "On purpose." |

### Hidden clues (for the pinned comment and replies)

1. **The hook is the ending.** The first shot is the last shot: the same bench from behind, the same fireworks, and the station clock above them says midnight. It isn't the night they met. It's one year later.
2. **The departure board.** Both years, the 23:40 to HARBOUR is the last train, and both years it says DEPARTED. The second time, they were there in time to catch it.
3. **Her ticket stub** sits next to the calendar all year: *31 DEC, 23:40, PLATFORM 4*. She kept it.
4. **The paper bag** says FRESH FRUIT both years. It's the same shop.
5. **The clementine crate:** one clementine is missing after her hand goes in. She's still buying them in summer.
6. **The gold clip** in her hair is there both years.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hushed hook and both midnights sit a little hotter |
| Ambience | The platform at night: the wind under the canopy, the city's low hum, a fluorescent lamp buzzing. On the bench close-ups: the same, softer. The table-top inserts: duller still. The street under the arches: the wind and the traffic far off. The bus: the diesel throb and the road. Her flat: the radiator. The summer platform: a breeze, birds, the city far away. When the platform is empty in year two there is only the wind, a little louder. All of it steps back under each line |
| Fireworks | Every shell the picture draws is heard: a boom sized by the burst's radius and panned by where it bursts, a crackle for the crackle shells and the willows, and a whistle as some rockets go up. The hook opens on one big willow. At both midnights there is a volley of a dozen shells at once, a church bell striking midnight across the city, and a crowd cheering far off |
| Music | An original score (`tools/compose_train.py` → FluidSynth → hall reverb), placed on the word cues. **A wistful waltz** in D major for piano and strings, with a station clock that ticks through it (wood block and pizzicato) and two countdowns that mirror each other. The theme has two endings: *the question* stops on A, waiting (the night they part); *home* comes home on D (the night he comes back).<br>• hook: the theme on the celesta and music box over the fireworks; a swell into a low hit on "his name."<br>• December 31st: the clock ticks over B minor<br>• the stairs: a running ostinato that stops when she reaches the platform; a swell as the train pulls away, and a low hit on "leave." for THE LAST TRAIN; a plink for "So did he."<br>• the platform: the waltz begins, with a ping for each stamp (2, 1, 19); a little fall for the dead phone; a pizzicato bounce and three pops for the clementines; the theme on the celesta under Theo<br>• talking: the waltz in full; B minor for "our worst year"; a sparkle for "what we'd wish for"; an unresolved chord on "our names."<br>• 23:59: the clock again, faster, the strings and timpani building<br>• 3 2 1: three hits that climb, then a cymbal swell into…<br>• midnight: the biggest hit of the film, in D major, with horns, choir and the theme flying over the fireworks on glockenspiel; softer for "Happy New Year, stranger."<br>• the buses: bittersweet; a harp climbs for "north" and falls for "south"<br>• the spell: the theme in B minor on the piano alone; a shimmer that dissolves on "break the spell."<br>• all year: the theme on the music box with a gentle pulse, and a ping for each stamp<br>• one year later: the clock again, the running ostinato again, then nothing for "The platform was empty." but one low note and one high one<br>• someone running: a heartbeat, then a harp and the theme in D for the clementines<br>• 3 2 1 again, a step higher, and the second midnight in E major, bigger, with the choir<br>• "It's Theo.": a hush, and one glockenspiel bell for his name<br>• on purpose: the theme comes home in E on "on purpose.", with a pizzicato wink; the end card on the music box |
| SFX | Procedural (`tools/make_sfx_train.py`): firework shells in three sizes (the thud, the crack, the echo off the city), a rocket's whistle, the crackle, a church bell for midnight, the platform at night, the platform in summer, inside the night bus, a bus pulling in and pulling away, the paper bag, a clementine segment pulled off, a dead phone's two falling tones, a cold breath. Also used: from *The Umbrella Girl*, the whoosh, swish, boom, riser and heartbeat, the station clock's minute hand, the train's door chime, the doors, the last train leaving and the running feet on the stairs; from *The Lost Ring*, the glint; from *The Secret Santa*, the snowy street, the sparkle, the calendar's pages and the stamps; from *The Blinking Lights*, her room; from *The Rival*, the crowd cheering far off; from *The Red Thread*, Theo out of breath |
| Master | `tools/mix_train.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, the music's mid band dipped while someone is speaking, and further ducking under the key lines; then the gain set in numpy with a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures −14.0 LUFS, −2.4 dBTP) |

## Upload text

**Title:** I spent New Year's Eve with a stranger… and never got his name 🚉 #shorts

**Description:**
We both missed the last train on New Year's Eve. 19 minutes to midnight, one empty platform, a bag of clementines… and we never said our names. 🍊 One year later, I went back to Platform 4. 🚉
An animated short story. Tag someone you'd miss a train for 🍊
Voices are AI-generated (Kokoro text-to-speech).
#shorts #newyearseve #newyear #storytime #animation #plottwist #shortfilm #wholesome #romance #strangers #lasttrain #fireworks

**Pinned comment:** "Go back to the first second 👀 It's not the night they met, it's the ENDING: same bench, same fireworks, one year later 🥹 And check the departure board both years… the 23:40 to Harbour DEPARTED. The second time they were there in time. They just didn't get on 🚆😉"
