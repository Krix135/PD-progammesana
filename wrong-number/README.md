# The Wrong Number 📱: a one-video YouTube Short

- **The video:** `WrongNumber.mp4` (1080×1920, 30 fps, 79.6 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Zoe's best friend got a new number. Her thumbs didn't. At two in the morning she texts the old one: *"I just ate a whole pizza. Alone. Judge me."* A stranger answers: *"Not judging. But I need to know the toppings."* *"Sorry! Wrong number."* *"No worries. For the record… pineapple is valid."* She laughs out loud, alone, in the dark.

The next night she texts him on purpose. She saves him as *Wrong Number*; he calls her *Pineapple*. They talk every night for five months. She tells him her neighbour sings in the shower, badly. He tells her his burns toast every morning. They never send photos and never call. That's the rule. Then one night he writes: *"I think I'm falling for a wrong number."*

They finally meet: Saturday, seven o'clock, the café on the corner. She opens her door, and her neighbour opens his. They nod. Same lift, not a word. She texts *"On my way"*… and his phone buzzes. *"Pineapple?"*

Five months. One wall. They'd been laughing at each other's texts on opposite sides of the same wall. The bad singing? Him. The burnt toast? Her. He's still *Wrong Number* in her phone. Best mistake she ever made.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`), *The Night Shift Notes* (`../night-shift`), *The Rival* (`../rival`), *The Red Thread* (`../red-thread`), *Grandpa's Library Book* (`../library-book`) and *The Time Capsule* (`../time-capsule`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The two flats in cross-section and the wall between them, the building at night, the hallway and the lift, the phone and everything on it, Zoe and Leo | `tools/toon_wrong.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 40 shots, the hook text, the clock and NIGHT chips, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), two voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_wrong.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_wrong.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_wrong.py` | `audio/mix.wav` |

`tools/toon_wrong.py` draws:

- **The people.**
  - Zoe (4B): brown skin, a messy dark bun with a pink scrunchie and curtain bangs, a lilac sweatshirt with a little moon on it. For the date she wears a teal wrap dress with a pendant and gold shoes.
  - Leo (4C): black wavy hair and glasses, a green hoodie at night. In the mornings he wears a grey tee with a towel round his neck and wet, flattened hair. For the date he wears a navy shirt and chinos and carries a sunflower.
  - They sit up in bed with their phones, laugh until their shoulders shake, cover their ears, nod, wave, hold toast, show a phone or hold it low while it buzzes. There are full-length figures for the hallway and the lift.
- **The phone**, drawn like a real messaging app, in light (hers) and dark (his):
  - the contact list with NEW and OLD tags;
  - the thread, with bubbles that pop in, *Delivered* and *Read*, typing dots, tapback reactions and a glow on the line that matters;
  - the keyboard, with a key popping up under the thumb as each letter is typed, and the contact name being renamed letter by letter;
  - a notification banner;
  - emoji in the text (Noto Color Emoji);
  - two thumbs holding it, and his phone at an angle in the lift.
- **The building in cross-section:** two flats side by side on the fourth floor, with a white split-screen line that becomes the real wall.
  - Her flat has a kitchenette with a red toaster, fairy lights, a mirror, a print, a nightstand lamp and a rug.
  - His flat has blinds, a guitar on the wall, a desk with a monitor, records, a plant, a clock at 2:04, and a tiled shower behind a curtain.
  - Around them are the other flats, a roof, a lobby, and a café on the ground floor with a striped awning, *CAFÉ ON THE CORNER ☕*.
  - Outside: a night city, a water tower and a phone mast on the hill, and one big moon, half in each window.
  - The light is lit per frame: phone glow, lamps and fairy lights on a night ambience, and his side kept a silhouette until the reveal.
- **The hallway:** doors 4B (pink inside, a heart, a *hello* mat) and 4C (blue inside, a *hey* mat), sconces, a plant, the lift with its floor display, and a window at the end that shows the season: autumn, winter, spring.
- **The lift:** a one-point-perspective car with a button panel counting down from 4 to 1.
- **Extras:** an open pizza box with slices, a selfie avatar of the two of them, and the route a text takes from her phone up to the mast and back down next door.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `wrong-number/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_wrong.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:79.62[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_wrong.py audio/sfx
python3 tools/mix_wrong.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.6 2.5 5 8 11 13.6 15 17 20 23 26 28 29.4 30.8 32.8 35 38 41 43 44.8 46 49 52 53.5 54.7 56 58 59.3 60 61 63 65 67 69 71 73 74.6 78   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart WrongNumber.mp4
```

`tools/toon_wrong.py` uses drawings from the earlier films: the faces, hair, hands, arms and legs, the bedroom pieces, the close-up stage, the bokeh and the grades. That is why all their `tools` folders are on the path. The score borrows the helpers of `../rival/tools/compose_rival.py`. The sound effects borrow the synth helpers of `../library-book/tools/make_sfx_book.py`.

**Fonts.** The phone uses Inter and the emoji are Noto Color Emoji. Both are system fonts (see the requirements above).

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 2's riser and heartbeat; Part 5's birds.
- *The Lost Ring:* the glint.
- *The Snow Heart:* the stamp.
- *The Rival:* the counter blip.
- *The Red Thread:* the city.

**A note on the master.** The loudness pass is the same as in the last few films. There is a limiter on the voice first, then a soft ceiling at 0.62, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP.

The hard *t* at the end of *"didn't."* (6.5 s) comes out of silence, and the AAC encoder overshot it by about 5 dB. The mix takes that one plosive down 9 dB for 30 ms. The finished MP4 measures −13.9 LUFS with a −3.7 dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB. The music also ducks a further 3–10 dB under these lines:

- the hook, and deepest under *"…my life."*;
- *"My best friend got a new number…"*;
- *"No worries… pineapple is valid"*;
- the montage line;
- *"Then one night… I think I'm falling for a wrong number."*;
- *"Five months. One wall."*;
- *"We'd been laughing at each other's texts…"*, where it is deepest of all, under the theme's big entrance;
- *"He's still Wrong Number in my phone."* and *"Best mistake I ever made."*

On *"And his phone buzzed."* the lift's hum drops to about half. It comes back on *"Five months."*

Measured in the 300–4000 Hz band, the median word of the voiceover is 14.1 dB above everything else. The few words within a few dB are soft line endings under a musical moment:

- *"texts…"* (65.6 s): its trailing *s* is mostly above the measured band, as the theme comes in;
- *"that."* (29.8 s): the montage;
- *"He's"* (72.1 s): just after the stab on *"Me."*
