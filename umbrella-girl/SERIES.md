# The Umbrella Girl ☂️: series plan (5 parts)

Each part is a Short narrated in the first person, about 60–80 s long (Shorts can now run up to 3 minutes). Each one has:

- **a hook** in the first 2 seconds that works without the earlier parts;
- **a "PREVIOUSLY ⏪" recap** built from real shots of the earlier parts, for new viewers;
- **one hidden clue** that rewards a rewatch;
- **one twist** in the last 15 seconds;
- **one cliffhanger** on the end card (except the finale).

Keep the characters, wardrobe, the navy umbrella with its wooden handle and carved "M", bus 14, the iron lamp, Café Lumen and the yellow end card the same in every part. That keeps the series instantly recognisable in the feed.

**Voices** (all free except Part 1):

| Part | Narrator | Voice |
|---|---|---|
| 1 | Maya | ElevenLabs "Belle B" |
| 2 | Maya | Kokoro `af_heart` (open source, made locally with `tools/tts_kokoro.py`) |
| 3 | Leo (Maya speaks two lines) | Kokoro `am_fenrir` for Leo, `af_heart` for Maya, chosen per line with `[leo]` / `[maya]` tags (`part3/audio/tts.json`) |
| 4 | Maya (her dad speaks two lines) | Kokoro `af_heart` for Maya, `bm_george` for her dad, `bf_emma` for the station announcer (`part4/audio/tts.json`) |
| 5 | both | `af_heart` + `am_fenrir` |

---

## Part 1: "Every Time It Rained" ✅ (done)

- **Story:** An umbrella appears at Maya's bus stop every time it rains. One day her bus is late, she finally looks across the street, and there he is, soaked. He had been there every time. The bus passes and he is gone.
- **Hidden clue:** He is hidden in 8 shots before the reveal: in the bokeh, under the lamp, turning away, as a time-lapse blur taking the umbrella, walking off in the rain, and in the café window.
- **Cliffhanger:** "Did you spot him in every scene? · PART 2"

## Part 2: "The Note" ✅ (done)

- **Story:** She ties a note to the handle (*"Who are you?"*) and he writes back. They write all week, until his last note: ***"You still don't remember me… do you?"*** Three rainy days with no umbrella, no notes and no him. On DAY 4 she runs into Café Lumen.
- **Twist:** The barista turns around. It's **him**, hair still wet. He drops the mug.
- **Hidden clues:** the café's chalkboard sign is in his handwriting; the blur that brings the umbrella back wears the café apron; he watches from the café window; a small **"M" is carved into the umbrella handle**.
- **Cliffhanger:** *"Why would she remember him? 🤔 · PART 3"*

## Part 3: "It Was Never My Umbrella" ✅ (done, his side, 78 s)

- **Hook:** The mug from Part 2 falls in slow motion and smashes. *"She thinks I started this… She has no idea."* On screen: *"He wasn't giving her an umbrella… he was giving it BACK 😳"*.
- **Story:**
  - One year ago, on the worst night of his life, he arrives in a new city. He is soaked, and bus 14 drives past and drenches him.
  - A girl in a yellow scarf holds her umbrella over him, pushes it into his hands and runs off "laughing" into the rain. He never sees her face; he only has the scarf and the **"M"** carved in the handle.
  - He comes back to that stop every day, but she never does. He takes the job at the café across the street, chalks the sign and waits.
  - Months later it rains, and there she is in the yellow scarf. She doesn't remember him, so every time it rains he gives the umbrella back.
- **Twist:** *"It was never my umbrella. It was always hers."* Maya: *"That night in the storm… that was you?"* *"Hi. I'm Leo."*
- **Hidden clues:**
  - The flashback girl has Maya's tote bag and boots.
  - The ticket is already in his apron pocket in the café shots, before it is shown.
  - It says SEAT 14.
  - The "– L" he chalks is the one on Part 2's menu.
- **Cliffhanger:** A one-way train ticket in his apron: **FRI 07:40, NO RETURN**. *"What I didn't tell her… is that on Friday, I'm leaving. For good."* End card: *"Will she let him go? 💔 · PART 4"*

## Part 4: "Why She Forgot" ✅ (done, her side, 88 s)

- **Hook:** Part 3's flashback of her running off "laughing", then the same moment from the front: she is crying. *"He said I ran off laughing… I wasn't laughing."* On screen: *"She didn't forget him… she never SAW him 💔"*.
- **Previously (14 s):** the umbrella on the bench, "Hi. I'm Leo.", the storm, the girl with the umbrella, "It was me", the ticket, "For good."
- **Story:**
  - One year ago, platform 3 at night: her dad gets on the 21:40 to Riverton. *"Keep it dry for me, kiddo. I'll be back for your birthday."* He had carved an **M** in the umbrella handle so she would never lose it. He never came back.
  - She walks to the bus stop crying, doesn't want his umbrella anymore, pushes it into a soaked boy's hands without looking at his face, and runs so he won't see her cry. *"I never saw him. That's why I didn't remember. And for a whole year… he's been giving my dad's umbrella back to me."*
  - Now someone she loves is getting on a train. Again. WEDNESDAY: one last note on the handle, *"Don't get on that train."* THURSDAY: the note is still there, unread, and the café sign has been wiped clean.
- **Twist:** FRIDAY, 07:38. The station she hasn't been to in a year. She runs: platform 3, seat 14… the doors close, the train pulls out, and **seat 14 is empty**.
- **Hidden clues:**
  - A torn ticket lies on the platform at her feet in the last shot: FRI 07:40, SEAT 14. He came to the station and never got on.
  - The wiped café sign still has one small line in the corner: *"see you when it rains"* and "– L".
  - Her dad's train and Leo's train: same platform, same destination, two minutes to go on the clock both times.
- **Cliffhanger:** End card: *"So where is Leo? 😳 · FINAL PART ☂"*

## Part 5: "The Last Rain" (finale, both voices)

Part 4 decided how the finale starts: Leo tore his ticket and stayed, and the only message he left is *"see you when it rains – L"*.

- **Hook (Leo):** *"Seat fourteen was empty… because I was standing right behind her."* On screen: *"He was RIGHT THERE 😭"*.
- **Previously (≈12 s):** the umbrella on the bench, *"It was always hers"*, *"I wasn't laughing"*, the doors closing, the empty seat.
- **Story:**
  - Leo's side of Friday morning. At dawn he passes the bus stop with his suitcase. Her note is still on the umbrella; the rain has made the ink run, but he can read it: *"Don't get on that train."* (That is why it was "still there" on Thursday: he hadn't been back since he wiped the sign.)
  - At the station he tears his ticket in half on platform 3. She runs past him without seeing him, again, all the way to seat 14. By the time he reaches her, the train has gone and so has she.
  - Maya goes back to the bus stop. It starts to rain, the last rain of the autumn. For the first time there is no umbrella on the bench. She lets bus 14 leave without her and stands in the rain, soaked, like he was a year ago.
- **Twist / payoff:** The rain stops falling on her. Someone is holding the navy umbrella with the "M" over her head, exactly as she did for him. This time she turns around and sees his face. Leo: *"I came back to that stop every day for a year. I wasn't going to stop now."* Maya: *"Hi, Leo."*
- **Hidden clue:** On the café sign behind them, the chalk line in the corner has changed to *"see you every time it rains"*. The bus that leaves without her shows "NOT IN SERVICE".
- **Final line (Maya):** *"Every time it rained, someone left me an umbrella. This time, I stayed to find out who."*
- **Ending:** They walk off together under one umbrella. End card: *"The Umbrella Girl · THE END ☂️ · Comment ☂️ if you watched all 5"*.

---

## Growth tips for the series

- Post the parts **3–5 days apart**. Put "Part 1 ↓" in each new description and link the earlier parts in the pinned comment.
- Add every part to a **"The Umbrella Girl" playlist**, and set it as the "related video" for each Short.
- Reply to comments that guess the hidden clue. That keeps the comment section growing, and comments are what push a Short.
- Reuse the opening title card style ("THE UMBRELLA GIRL · PART N") and the yellow end card. Consistency is what makes people recognise a series in the feed.
