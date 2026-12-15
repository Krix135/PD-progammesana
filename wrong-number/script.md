# The Wrong Number 📱

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **79.6 s**. One video, no parts.
- **Story:**
  - Zoe's best friend got a new number. Her thumbs didn't. At two in the morning she texts the old one.
  - A stranger replies kindly (*"pineapple is valid"*), and they talk every night for five months. No photos, no calls: the rule.
  - Then he writes *"I think I'm falling for a wrong number."* So they finally meet: Saturday, seven, the café on the corner.
- **The twist:** she opens her door, and her neighbour opens his. Same lift, not a word. She texts *"On my way"*… and his phone buzzes. *"Pineapple?"* He lives in the flat right next to hers. They'd been laughing at each other's texts on opposite sides of the same wall.
- **Payoff:** the bad singing in the shower? Him. The burnt toast every morning? Her. He's still *Wrong Number* in her phone. Best mistake she ever made.
- **Hook:** *"I texted the WRONG NUMBER 📱 …and it changed MY LIFE 💬"*
  - Frame one is a text thread racing by at 2:04 a.m., with *Wrong Number* at the top.
  - At 1.7 s it splits: her laughing at her phone in the dark, and a stranger on the other side of a white line, in silhouette.
  - On *"life."* it hits.
- **Holding to the end:**
  - Who is he? The split screen asks in two seconds. The white line between them is the answer, and it sits there the whole film.
  - The texts are on screen as she types them, key by key, so the viewer reads along.
  - A chip every few seconds: 2:04 AM, NIGHT 2, a NIGHT counter racing 3 → 30 → 61 → 120 → 150, 5 MONTHS, NO PHOTOS, NO CALLS, THE RULE.
  - The date is a slow-motion near-miss: her door, his door, a nod, the lift, *"On my way"*… BZZZ.
  - After the reveal the payoffs keep coming: the camera pulls out to show the text's long way round, up to the mast and back down two metres away. Then HIM, ME, *"still Wrong Number in my phone"*.
- **Narrator and voices:**
  - Zoe tells the story and reads her own texts. Leo reads his texts and says *"Pineapple?"* in the lift.
  - Both are Kokoro voices (free, open source, made locally). They are AI voices.
    - Zoe: a blend of `af_bella` (60%), `af_heart` (25%) and `af_nicole` (15%), hushed in the hook.
    - Leo: a blend of `am_michael` (50%), `am_fenrir` (30%) and `am_puck` (20%).
- **Style:**
  - The same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
  - Night is a deep blue lit by phone glow, fairy lights and one lamp. Her side is warm pink, and his is blue and stays a silhouette until the wall appears.
  - The phone is drawn like a real messaging app, light for her and dark for him.
  - The hallway window shows the seasons going by, and dawn comes up for the last payoffs.
- **End card:** the two of them in her bed with the pizza box and a heart, as the camera pulls out to the whole building at night. *"The Wrong Number 📱" · "Tag someone you'd" · "text at 2 a.m. 💬"*

## Voiceover

`[zoe]` and `[leo]` switch the voice. The other bracketed tags are delivery notes and are not spoken.

> [zoe] [hushed] I texted the wrong number... and it changed my life.
> My best friend got a new number. My thumbs didn't.
> So at two in the morning, I texted her old one.
> I just ate a whole pizza. Alone. Judge me.
> [leo] Not judging. But I need to know the toppings.
> [zoe] Sorry! Wrong number.
> [leo] No worries. For the record... pineapple is valid.
> [zoe] I laughed out loud. Alone. In the dark.
> The next night... I texted him on purpose.
> He texted back. And every night after that.
> For five months.
> Bad day.
> [leo] Tell me everything.
> [zoe] My neighbor sings in the shower. Badly.
> [leo] Ha. Mine burns toast every morning.
> [zoe] We never sent photos. We never called. That was the rule.
> Then one night, he wrote...
> [leo] I think I'm falling for a wrong number.
> [zoe] So we finally met. Saturday. Seven o'clock. The café on the corner.
> I opened my door... and my neighbor opened his.
> We nodded. Same elevator. Not a word.
> I texted, On my way.
> And his phone buzzed.
> [leo] Pineapple?
> [zoe] Five months. One wall.
> We'd been laughing at each other's texts... on opposite sides of the same wall.
> The bad singing? Him. The burnt toast? Me.
> He's still Wrong Number in my phone.
> Best mistake I ever made.

The voiceover is 205 words. Spoken, it runs from 0.2 s to 75.5 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices and speeds: 1.03 for Zoe and 0.98 for Leo. It also sets per-sentence pauses and speeds:

- a slower hook, with a held beat after *"…my life."*;
- *"I just ate a whole pizza."* quick, and a beat after *"Judge me."*;
- room after *"pineapple is valid."* and *"In the dark."*;
- *"For five months."* slower;
- *"I think I'm falling for a wrong number."* slow, with a long pause after;
- quick, clipped facts for the date and the lift (*"Saturday. Seven o'clock."*, *"We nodded. Same elevator."*);
- *"And his phone buzzed."* slower, with a long pause, and *"Pineapple?"* slower still;
- *"One wall."* slow;
- *"Best mistake I ever made."* slow.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook (the hook text carries it) and whenever the line is on the phone screen as a text. Captions are also off from his phone's banner to the reveal, where the stamps carry it.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–1.7 | **HOOK.** Her phone at 2:04, a thread with *Wrong Number* racing by: *you up? 🌙 / always 😄 / STOP 😂😂 / pineapple is valid 🍍 / goodnight, wrong number…*. Text: ***"I texted the" / "WRONG NUMBER" 📱*** | "I texted the wrong number…" |
| 2 | 1.7–3.7 | Split screen: Zoe laughing at her phone in bed, pink and warm; on the other side of a white line, a stranger in the dark, the phone glinting in his glasses 🔍. Half a moon in each window 🔍. ***"…and it changed" / "MY LIFE" 💬*** | "…and it changed my life." |
| 3 | 3.7–6.9 | Her contact list: *Jess NEW ✨ "NEW NUMBER!! save it 💛📱"* above *Jess 💛*. **NEW**, then her thumb lands on the old one. **OLD** | "My best friend got a new number. My thumbs didn't." |
| 4 | 6.9–9.9 | Her room at 2:04 a.m., a pizza box on the duvet. **2:04 AM** 🔍 | "So at two in the morning, I texted her old one." |
| 5 | 9.9–13.2 | She types to *Jess 💛*, key by key: *"I just ate a whole pizza. Alone. Judge me. 🍕"* Sent | "I just ate a whole pizza. Alone. Judge me." |
| 6 | 13.2–14.2 | Typing dots, then: *"Not judging. But I need to know the toppings. 🤔"* | (Leo) "Not judging. But I need to know the toppings." |
| 7 | 14.2–16.0 | Her face, close: oh no | |
| 8 | 16.0–17.7 | *"Sorry! Wrong number 😳"* | "Sorry! Wrong number." |
| 9 | 17.7–21.7 | *"No worries. For the record... pineapple is valid 🍍"* | (Leo) "No worries. For the record… pineapple is valid." |
| 10 | 21.7–24.8 | She laughs at her phone. The camera pulls back, and on his side of the line the silhouette is laughing too 🔍 | "I laughed out loud. Alone. In the dark." |
| 11 | 24.8–27.6 | **NIGHT 2.** 11:52 p.m. She renames *Jess 💛* to *Wrong Number 📱*, letter by letter, then types: *"Hi. It's me again. On purpose 🙈"* | "The next night… I texted him on purpose." |
| 12 | 27.6–28.7 | *"Hey, Pineapple 🍍"* | "He texted back." |
| 13 | 28.7–29.2 | Montage. Both laughing in the dark. **NIGHT 3 → 30** | "And every night after that." |
| 14 | 29.2–29.6 | The hallway in the morning, autumn in the window: she steps out of 4B with toast 🔍, he steps out of 4C with wet hair and a towel round his neck 🔍. They nod | |
| 15 | 29.6–30.1 | Night again, laughing. **NIGHT 61** | |
| 16 | 30.1–31.5 | The hallway again, winter and then spring in the window. **NIGHT 120 → 150. 5 MONTHS** | "For five months." |
| 17 | 31.5–33.8 | Her phone, 12:40 a.m.: *"Bad day."* / *"Tell me everything."* | "Bad day." / (Leo) "Tell me everything." |
| 18 | 33.8–36.3 | She covers her ears in bed. Music notes drift in over the line from his side 🔍. 🎤😩 | "My neighbor sings in the shower. Badly." |
| 19 | 36.3–39.1 | His phone (dark), his thumbs typing: *"Ha. Mine burns toast every morning 🍞🔥"* | (Leo) "Ha. Mine burns toast every morning." |
| 20 | 39.1–42.6 | Both in bed, 📷❌ and 📞❌ over their heads. **NO PHOTOS 📵 · NO CALLS 📵 · THE RULE** | "We never sent photos. We never called. That was the rule." |
| 21 | 42.6–44.0 | Her face, close. Her phone buzzes | "Then one night, he wrote…" |
| 22 | 44.0–45.4 | *"I think I'm falling for a wrong number."* It glows. She hearts it ❤️ | (Leo) "I think I'm falling for a wrong number." |
| 23 | 45.4–46.7 | Her hand to her mouth, blushing | |
| 24 | 46.7–51.3 | *"Then let's meet 🙈"* / *"Saturday. 7pm. The café on the corner ☕"* / *"It's a date 😳"* | "So we finally met. Saturday. Seven o'clock. The café on the corner." |
| 25 | 51.3–52.5 | The hallway at dusk. Door 4B opens and Zoe steps out in a teal dress | "I opened my door…" |
| 26 | 52.5–54.3 | Door 4C opens. Leo steps out in a navy shirt, with a sunflower 🔍 | "…and my neighbor opened his." |
| 27 | 54.3–55.1 | They nod, politely | "We nodded." |
| 28 | 55.1–57.2 | The lift, the floors counting down. Side by side, not looking | "Same elevator. Not a word." |
| 29 | 57.2–58.8 | Her phone: *"On my way 😬"*. Sent | "I texted, On my way." |
| 30 | 58.8–59.6 | The lift. The phone in his hand buzzes. **BZZZ** | "And his phone buzzed." |
| 31 | 59.6–60.5 | His phone: a banner, *Pineapple 🍍: On my way 😬* | |
| 32 | 60.5–61.8 | He turns and holds his phone up to her. **PINEAPPLE?! 🍍** She turns, eyes wide | (Leo) "Pineapple?" |
| 33 | 61.8–63.9 | Back to the split screen, both in bed, but his side lights up and the white line thickens into a real wall. **5 MONTHS… · ONE WALL** | "Five months. One wall." |
| 34 | 63.9–66.1 | The camera pulls out to the whole building at night. A 😂 flies from her phone up to the mast on the hill and back down to his, two metres away 🔍 | "We'd been laughing at each other's texts…" |
| 35 | 66.1–68.5 | Back in to the two of them laughing on either side of the wall | "…on opposite sides of the same wall." |
| 36 | 68.5–70.1 | Dawn. He sings in the shower, she covers her ears next door. **HIM 🎤** | "The bad singing? Him." |
| 37 | 70.1–72.0 | Her toaster pops and smokes; next door, in his towel, he winces and waves. **ME 🍞** | "The burnt toast? Me." |
| 38 | 72.0–73.8 | Her phone: *Wrong Number 📱❤️*, now with a selfie of the two of them. *"knock knock 😏"* / *"door's open 🍕🍍"* | "He's still Wrong Number in my phone." |
| 39 | 73.8–75.9 | Both in her bed with the pizza box, laughing at one phone. A heart | "Best mistake I ever made." |
| 40 | 75.9–79.6 | **END CARD.** The two of them in her bed with the pizza box and the heart. The camera pulls out to the whole building at night and the picture dims. *"The Wrong Number 📱" · "Tag someone you'd" · "text at 2 a.m. 💬"* | |

### Hidden clues (for the pinned comment and replies)

1. **The moon.** In every night shot her window shows the left half of a big full moon and his shows the right half. It's the same moon, cut by one wall.
2. **The split-screen line** sits exactly where the wall is. At *"One wall."* it just thickens into the wall that was always there.
3. **2:04.** Her phone, her clock chip and the clock on his nightstand all say 2:04. They're texting at the same minute, in the same building.
4. **His glasses and his hoodie.** The stranger in the dark wears glasses (his phone glints in them) and a green hoodie. The neighbour in the hallway wears the same glasses.
5. **The mornings.** Every morning in the hallway his hair is wet and there's a towel round his neck: the shower singer. And she's always holding toast: the toast burner.
6. **The music notes** drift into her room from his side of the line while she complains about the singing.
7. **The sunflower** he brings to the date. He was always going to the café to meet her.
8. **The café on the corner** is on the ground floor of their own building. You can see the awning in the wide shots.
9. **The long way round.** Every text went out to the mast on the hill and came back in two metres from where it started.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hushed hook and *"Pineapple?"* sit a little hotter |
| Ambience | Her flat at 2 a.m.: the fridge, the air, the city far off through the window. The phone close-ups: the same, closer and quieter. The hallway mornings: the corridor's ventilation and birds outside. The hallway at seven. The lift's hum, which drops away around the buzz. The building from outside: the city. Dawn: birds. All of it steps back under each line |
| Music | An original score (`tools/compose_wrong.py` → FluidSynth → hall reverb), placed on the word cues. A lo-fi love song in F: electric piano, a soft swung beat, a round bass, vibraphone, and his nylon guitar (the one on his bedroom wall) for the tune. One theme, **the text**, starting on the two notes of a text arriving. Its first half stops on G, waiting; the second half comes home to F.<br>• hook: a quick beat under the flood of texts, with every hi-hat a message; the split screen drops in the bass; a hit on "life."<br>• night one: the groove, sleepy; a "bwomp" for "My thumbs didn't."; a ding at 2 a.m.; the beat stops dead when she hits send and picks up when he answers; a sliding "uh-oh" when she sees the name; strings and the first half of the theme on the vibes for "No worries"; a pizzicato giggle; just the piano "in the dark"<br>• the months: the groove again; a cheeky "ta-da" after "On purpose"; on "He texted back." the montage goes double-time with the theme on the guitar<br>• bad day: the piano alone, then strings for "Tell me everything"<br>• the neighbours: an oom-pah under the shower and a sour note on "Badly."; the groove back for his toast; three stops for the rule, each right after its word<br>• falling: tremolo rising under "he wrote…"; a harp in the breath before "I think I'm falling", strings under it, and the two text notes on "wrong number"<br>• the date: a nervous pizzicato clock, with a note up for Saturday, seven and the café; it stops at her door; "dun… dun" for his; two plinks for the nods<br>• the lift: quiet lift music, a vibraphone bossa playing the theme… cut dead by his phone buzzing; one high harmonic; "Pineapple?"<br>• the twist: a cymbal swell into "Five months."; the big hit on "One wall."; then the whole theme on guitar and strings with the beat, with stabs on "Him." and "Me.", thinning out for "He's still Wrong Number in my phone" and landing on F exactly on "made."<br>• end card: F held, and the vibes play the text notes one last time |
| SFX | Procedural (`tools/make_sfx_wrong.py`): a text arriving (two soft glassy notes); a text going out (a quick airy *fwip*); keyboard taps, one for every letter as it types on screen; a phone vibrating in a hand; emoji bubbles popping; an apartment door (the handle, the latch, the hinge); the lift's bell, its doors and its hum; a toaster popping; a smoke alarm; a shower running; **a man singing in the shower, badly**, sliding past every note (a formant voice), heard muffled through the wall and then in the open at dawn; knock knock on a wall; the thump of ONE WALL; the text flying up to the mast and down next door; a flat at 2 a.m.; the corridor. *"And his phone buzzed"*: one pulse on "phone", the second right after "buzzed." Also used: from *The Umbrella Girl*, the whoosh, swish and boom, the riser, the heartbeat and the birds; from *The Lost Ring*, the glint; from *The Snow Heart*, the stamps under the on-screen words; from *The Rival*, the counter blip under NIGHT; from *The Red Thread*, the city |
| Master | `tools/mix_wrong.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, the music's mid band dipped while someone is speaking, and further ducking under the hook, the falling line, the reveal and the last lines; then the gain set in numpy with a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures −13.9 LUFS, −3.7 dBTP) |

## Upload text

**Title:** I texted the wrong number… and it changed my life 📱 #shorts

**Description:**
My best friend got a new number. My thumbs didn't. 📱 A stranger replied… and we texted every night for 5 months. No photos. No calls. Then we finally met. 🍍❤️
An animated short story. Tag someone you'd text at 2 a.m. 💬
Voices are AI-generated (Kokoro text-to-speech).
#shorts #wrongnumber #texting #lovestory #storytime #animation #neighbors #plottwist #shortfilm #wholesome #romance

**Pinned comment:** "Rewatch the first night… her window has the LEFT half of the moon and his has the RIGHT half 🌕 Same moon. One wall. The split-screen line is exactly where the wall is 👀 And every morning in the hallway his hair is wet from the shower 🎤 while she's holding toast 🍞 (Bonus: both clocks say 2:04, and the café on the corner is on the ground floor of their own building ☕)"

**AI disclosure:** when uploading, answer **Yes** to "Altered or synthetic content". The voices are AI (Kokoro text-to-speech). The pictures are hand-coded 2D animation.

**Other title ideas:**
- "A stranger answered my wrong-number text… for 5 months 📱 #shorts"
- "We texted every night for 5 months. He lived next door 🍍 #shorts"
