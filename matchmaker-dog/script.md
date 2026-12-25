# The Matchmaker Dog 🐶

- **Format:** YouTube Short, 9:16, 1080×1920, 30 fps, **80.5 s**. One video, no parts.
- **Story:**
  - Every day at five, Waffles vanishes. Every day, Penny finds him in the cute neighbor's yard and has to go and get him.
  - Sorry. Sorry again. By day nine there's a coffee waiting.
  - She fixes the fence and fills in the holes. He still gets out. And there's always a red ball by her gate. It isn't theirs.
- **The twist:** on day forty-seven she hides in the bushes and sees it. The neighbor's dog drops the ball, barks twice, and Waffles runs. *"The first time was an accident. The other forty-six… I trained her. To invite him over. So you'd have to come and get him."*
- **The second twist:** *"That gate has a lock. I stopped using it on day three."*
- **Payoff:** there's no fence anymore, and Olive still brings the red ball at five o'clock. There's a ring tied to it. *"Good girl, Olive."*
- **Hook:** *"My dog kept running away to the SAME HOUSE… 47 DAYS to find out why"*
  - Waffles is already at full gallop on the first frame, with Penny reaching after him. The brief's hook, word for word.
  - The counter runs from DAY 1 to DAY 47 with both dogs side by side. The ball is already in Olive's mouth.
- **Holding to the end:**
  - The hook makes a promise with a number on it: day 47. The viewer can count towards it.
  - The red ball is a small mystery of its own, and it's answered on screen, not told.
  - His confession comes at 0:53, hers at 1:06, and the ring at 1:13. Each one tops the last. Something new every 1 to 4 seconds.
  - The last sound is Olive barking twice, and the film starts with Waffles running, so the loop closes: she calls, he runs.
- **Narrator and voices:**
  - Penny tells the story. Jonah speaks his own lines.
  - Both are Kokoro voices (free, open source, made locally). They are AI voices.
    - Penny: a blend of `af_heart` (45%), `af_nova` (35%) and `af_sky` (20%).
    - Jonah: `am_michael` (45%), `am_eric` (35%) and `am_fenrir` (20%).
- **Style:** the same 2D look as the earlier films. Every frame is drawn in code (vector graphics, Skia). There are no photos, AI images or stock footage.
- **End card:** a summer evening, fairy lights, both houses and no fence, the dogs in bow ties. *"The Matchmaker Dog" · "46 invitations. 1 proposal. 🐶" · "Who was YOUR matchmaker? 👇"*

## Voiceover

`[penny]` and `[jonah]` switch the voice and are not spoken.

> [penny] My dog kept running away to the same house... it took me forty-seven days to find out why.
> This is Waffles. Every day, at five o'clock, he vanished.
> And every day, I found him next door. In the cute neighbor's yard.
> [jonah] I think this one's yours.
> [penny] Day one, I said sorry. Day two, I said sorry again. By day nine, he had a coffee waiting for me.
> I fixed the fence. I filled in the holes. Waffles still got out.
> And every time, there was a red ball by my gate. We don't own a red ball.
> So on day forty-seven, I hid in the bushes.
> Five o'clock. The neighbor's dog, Olive, walked up to my gate. She dropped a red ball. She barked twice. And Waffles ran straight after her.
> Then I heard a whisper.
> [jonah] Good girl, Olive.
> [penny] I stood up.
> [jonah] I can explain. The first time was an accident. The other forty-six... I trained her.
> [penny] To do what?
> [jonah] To invite him over. So you'd have to come and get him.
> [penny] I should have been angry. But I had to admit something too.
> That gate has a lock. I stopped using it on day three.
> There's no fence anymore. But last night, at five o'clock, Olive brought me the red ball.
> There was a ring tied to it.
> Good girl, Olive.

The voiceover is 222 words. Spoken, it runs from 0.18 s to 75.8 s. The text is in `audio/voiceover_script.txt`.

**Recording:**

```bash
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
```

`audio/tts.json` sets the voices, the speeds (1.1 for Penny, 1.03 for Jonah) and a pause or speed for the lines that need one. The longest pause in the middle comes after *"She barked twice."*: two barks land in it.

As in the earlier films, the edit is **cued by the words** (`at("phrase")`). A new recording with its `[word, start, end]` file re-times every shot, bark and ball.

## Shots (2D animation, every frame drawn in code)

Times are from the final cut.

- 🔍 marks a hidden clue.
- The captions stay off during the hook; the big text carries it.

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–5.5 | **HOOK.** Waffles gallops across the garden, Penny reaching after him; through the gate 🔍, to the blue house. Then both dogs, side by side, while the days run up: **DAY 1 … DAY 47**. Olive has a red ball 🔍 | "My dog kept running away to the same house… it took me forty-seven days to find out why." |
| 2 | 5.5–6.9 | Waffles. **WAFFLES 🧇** | "This is Waffles." |
| 3 | 6.9–9.3 | 4:59. 5:00: his ear goes up, and there's only dust. **GONE 💨** | "Every day, at five o'clock, he vanished." |
| 4 | 9.3–11.5 | Hands on her hips. Through the gate: Waffles, Olive and the ball 🔍. **NEXT DOOR 🙄** | "And every day, I found him next door." |
| 5 | 11.5–13.2 | Jonah, waving, in a shower of hearts. **CUTE NEIGHBOR 😳** | "In the cute neighbor's yard." |
| 6 | 13.2–15.0 | He holds Waffles up over the fence | (Jonah) "I think this one's yours." |
| 7 | 15.0–16.7 | **DAY 1**, the gate is locked 🔍. **SORRY! 🙏** | "Day one, I said sorry." |
| 8 | 16.7–18.8 | **DAY 2.** He's brought one mug, and a bag over his shoulder 🔍. **SORRY AGAIN! 😅** | "Day two, I said sorry again." |
| 9 | 18.8–21.3 | **DAY 9.** Two mugs. The lock is hanging open 🔍. **COFFEE ☕** | "By day nine, he had a coffee waiting for me." |
| 10 | 21.3–22.7 | She hammers. Four nails | "I fixed the fence." |
| 11 | 22.7–24.2 | A shovel, a hole, no hole | "I filled in the holes." |
| 12 | 24.2–25.8 | Behind her, Waffles trots out through the open gate 🔍. **STILL GOT OUT 🤦‍♀️** | "Waffles still got out." |
| 13 | 25.8–28.7 | A red ball in the grass; another day, a red ball; another day, a red ball. **A RED BALL 🔴** | "And every time, there was a red ball by my gate." |
| 14 | 28.7–30.6 | She holds it up. Waffles looks away 🔍. **NOT OURS 🤨** | "We don't own a red ball." |
| 15 | 30.6–33.2 | **DAY 47.** A bush. The bush has eyes. **UNDERCOVER 🌿** | "So on day forty-seven, I hid in the bushes." |
| 16 | 33.2–37.3 | 5:00. Olive's head sails along behind the fence, ball first, and stops in the gate. **OLIVE 👀** | "Five o'clock. The neighbor's dog, Olive, walked up to my gate." |
| 17 | 37.3–38.9 | She drops it | "She dropped a red ball." |
| 18 | 38.9–40.8 | ***WOOF! WOOF!*** | "She barked twice." |
| 19 | 40.8–42.9 | Two dogs, full speed. **AND HE'S GONE 💨** | "And Waffles ran straight after her." |
| 20 | 42.9–44.5 | The bush listens. *psst…* | "Then I heard a whisper." |
| 21 | 44.5–46.3 | His side of the fence: a treat for Olive, and a bandana over the pickets behind them. **GOOD GIRL?! 😲** | (Jonah) "Good girl, Olive." |
| 22 | 46.3–47.6 | She stands up. His smile goes | "I stood up." |
| 23 | 47.6–49.1 | Hands up. **BUSTED 🫣** | (Jonah) "I can explain." |
| 24 | 49.1–51.1 | **DAY 1**: two dogs, one ball. **1 ACCIDENT 🤷‍♂️** | "The first time was an accident." |
| 25 | 51.1–54.2 | **LESSON 1 … LESSON 46** and a book, *Dog Training for Love* 🔍. **HE TRAINED HER 😱** | "The other forty-six… I trained her." |
| 26 | 54.2–55.4 | Arms crossed, leaves in her hair | "To do what?" |
| 27 | 55.4–59.1 | **THE PLAN**: Olive → the ball → Waffles → HER → *coffee?* | (Jonah) "To invite him over. So you'd have to come and get him." |
| 28 | 59.1–62.8 | She's angry. She isn't. She's blushing. **ANGRY 😤**, **UM… 😳** | "I should have been angry. But I had to admit something too." |
| 29 | 62.8–66.3 | The lock, hanging open. A cobweb grows on it, with a spider. **A LOCK 🔒**, **SINCE DAY 3 😇** | "That gate has a lock. I stopped using it on day three." |
| 30 | 66.3–66.9 | His face | – |
| 31 | 66.9–70.2 | The two of them, and the fence goes down into the ground. Waffles runs by. **NO FENCE ❤️** | "There's no fence anymore. But last night, at five o'clock…" |
| 32 | 70.2–72.0 | Olive, with the red ball | "…Olive brought me the red ball." |
| 33 | 72.0–74.4 | **A RING 💍** | "There was a ring tied to it." |
| 34 | 74.4–76.2 | Jonah holds it up to her. Olive is very pleased with herself. **GOOD GIRL ❤️** | "Good girl, Olive." |
| 35 | 76.2–80.5 | **END CARD.** Fairy lights, confetti, bow ties. *"The Matchmaker Dog" · "46 invitations. 1 proposal. 🐶" · "Who was YOUR matchmaker? 👇"* Olive picks up the ball, and barks twice | – |

### Hidden clues (for the pinned comment and replies)

1. **Watch the lock.** On days 1 and 2 the gate is locked. By day 9 the lock is hanging open, and it never closes again.
2. **The gate is wide open** behind her while she's proud of her fence.
3. **The ball was there from the start.** Olive is holding it in the hook, and again the first time Penny finds Waffles next door (0:10).
4. **The orange book** on his porch, from the very first frame, is the same orange as *Dog Training for Love*.
5. **The bag.** On day 1 he doesn't have one. From day 2 there's a strap over his shoulder: it's the treat pouch. The first time really was an accident.
6. **47 − 1 = 46.** One accident and forty-six lessons.
7. **Waffles knows.** Ask him about the red ball and he looks the other way.
8. **Listen to it.** Two notes, in the rhythm of Olive's two barks, play every time the red ball turns up, long before she barks. They're also the first two notes of Waffles's tune.

## Sound

| Layer | What |
|---|---|
| Voice | Kokoro voices (see above); EQ'd, compressed and limited in the mix. The hook, *"I trained her"* and the last line sit a little hotter |
| Ambience | A summer afternoon and a breeze in the gardens; a quiet room for his plan; a crowd at the party |
| Music | An original score (`tools/compose_dog.py` → FluidSynth → hall reverb), placed on the word cues.<br>• Waffles's tune on plucked strings, at a gallop whenever he runs<br>• **the invitation: two notes (C, F), in the rhythm of two barks, whenever there's a red ball**<br>• the cute neighbor gets a harp and a choir<br>• the bushes: a sneaking bass, then silence for the two barks<br>• the plan: the notes go up, one per step<br>• the lock: Waffles's tune on a music box, slowly<br>• the end: the invitation, and the whole band |
| SFX | Procedural (`tools/make_sfx_dog.py`): barks, panting, paws, the ball, the hammer, the shovel, the fence. The rest are reused from the earlier films (listed in `README.md`) |
| Master | `tools/mix_dog.py`: ambience automated from where each shot is; music and busy effects ducked under the voice, and further under the key lines; then a soft ceiling and a linear loudnorm pass. −14 LUFS integrated (the MP4 measures @@LUFS@@ LUFS, @@TP@@ dBTP) |

## Upload text

**Title:** My dog kept running away to the same house… 🐶 #shorts

**Description:**
Every day at 5 o'clock, my dog escaped to the cute neighbor's yard. I fixed the fence. I filled in the holes. It took me 47 days to find out why. 🔴🐾
An animated short story. Who was YOUR matchmaker? 👇
Voices are AI-generated (Kokoro text-to-speech).
#shorts #dog #dogsofyoutube #storytime #animation #plottwist #shortfilm #lovestory #wholesome #neighbor

**Pinned comment:** "Go back and watch the LOCK on the gate 🔒👀 Day 1… Day 2… Day 9. And look what's in Olive's mouth at 0:10 🔴 Who was YOUR matchmaker? 👇"
