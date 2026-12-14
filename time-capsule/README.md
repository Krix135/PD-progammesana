# The Time Capsule ⏳: a one-video YouTube Short

- **The video:** `TimeCapsule.mp4` (1080×1920, 30 fps, 79.7 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

On her tenth birthday, Ivy and her best friend Theo bury a red biscuit tin under the old oak on the hill. The masking tape on the lid says *DO NOT OPEN TILL WE'RE 20!!* Pinky promise.

That winter his family moves six hundred miles away. They lose touch, and she thinks he forgot her. On her twentieth birthday she goes back alone: three steps from the oak, toward the swing. But the dirt is soft, like someone dug there before her. Inside is everything they left (her letter, his letter, their photo) and something that wasn't there before: a zip bag with a note in it for every year.

*"Age 11. You weren't here. Mom drove me nine hours. See you next year."* At 13: *"Still waiting. I grew four inches."* At 16: *"Got my license. Drove here myself."* At 19: *"One more year, Ivy."* He came back every birthday for nine years, and she never knew.

Then she opens the letter he wrote at ten: *"Dear Ivy. If you're reading this… I'm right behind you."* She turns around. He is standing by the swing with a cupcake and one candle: *"Happy birthday, Ivy."* He never missed one. So they bury a new one: open at thirty… together.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`), *The Night Shift Notes* (`../night-shift`), *The Rival* (`../rival`), *The Red Thread* (`../red-thread`) and *Grandpa's Library Book* (`../library-book`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The hill with the oak and the swing (four skies), the dig close-ups, the tin and everything in it, the notes, his letter, the trunk, the pinky promise, the cupcake, moving day, the map, Ivy at 10 and 20, Theo at 10, 11, 13, 16, 19 and 20 | `tools/toon_capsule.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 41 shots, the hook text, the year chips, the counters, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), two voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json`; then `tools/kid_voices.py` makes the young lines young | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_capsule.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_capsule.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_capsule.py` | `audio/mix.wav` |

`tools/toon_capsule.py` draws:

- **The people, growing up.** Children are drawn with a bigger head on a smaller body (`AGE_SCALE`), so the same drawing grows up across the film.
  - Ivy at ten: auburn hair in two braids with red bobbles, a yellow tee under denim dungarees with a white star. On moving day: a yellow beanie and a red coat.
  - Ivy at twenty: one braid over her shoulder, a mustard jumper, an open denim jacket.
  - Theo: a sandy mop with a cowlick and the red-and-white striped tee he never grows out of. At ten there is a plaster on his cheek. He wears a grey hoodie at 13, a navy jacket at 16 and an olive jacket at 19 and 20.
  - They are busts and full-length figures that stand, walk, kneel and sit on the swing. Their arms can wave, hold the tin, a note, a trowel or the cupcake, lower a bag, dig, cover the mouth or hold out a little finger. Ivy also has a back view.
- **The hill:** a town below, one old oak with *I + T* carved in a heart (2016), a rope swing and a fence. The skies are golden afternoon, grey with rain, bright, and dusk with the town lights coming on. Leaves fall. The trunk has a row of tally notches, one for every year he came back.
- **The dig spot**, from above: grass and leaves, a mound, then soft dirt with footprints, the hole, and soil thrown back in.
- **The tin:** a red biscuit tin with white stars. Masking tape on the lid in kids' writing: *TIME CAPSULE / DO NOT OPEN TILL WE'RE 20!! / IVY + THEO*. The new one says *OPEN AT 30 / TOGETHER! I + T*. Inside: her pink letter, his envelope (*FOR IVY / NO PEEKING!!*), a polaroid of the two of them at ten, a toy dinosaur, and nine zip bags, each tagged with an age.
- **The notes:** ruled paper in four colours, dated *Oct 14* of 2017, 2019, 2022 and 2025. Each one is written in his hand at that age, and they write themselves word by word with the voice. Underneath is a little cake doodle.
  - 11: Gochi Hand, pencil grey.
  - 13: Patrick Hand.
  - 16: Kalam.
  - 19: Caveat, the same "his" hand as in the earlier films.
- **His letter at ten:** *"Dear Ivy, / If you're reading this / I'm right behind you. / – Theo (age 10)"*, with a drawing of the oak, the swing and two stick kids with a heart, and *PINKY PROMISE!*
- **Moving day:** a winter street, his house with a SOLD sign, a MOVING & STORAGE van, and the red minivan pulling away with Theo waving from the back window. Snow.
- **The map:** a paper map, a red dashed route drawing itself from the *IVY* pin to the *THEO* pin, and the little red minivan driving along it.
- **2016** is a warm, washed home-video memory.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `time-capsule/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
mv audio/voiceover.wav audio/voiceover_raw.wav
python3 tools/kid_voices.py audio/voiceover_raw.wav audio/voiceover.wav
# music
python3 tools/compose_capsule.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:79.71[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_capsule.py audio/sfx
python3 tools/mix_capsule.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.6 3.9 5.5 7.5 9.5 12.8 14.8 16.5 21 24 26.5 30 32 34.5 37 40 43 45 48 51 54 56 58 61 63 64.5 66 68 70 73 75 78   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart TimeCapsule.mp4
```

`tools/toon_capsule.py` uses drawings from the earlier films (the faces, hair, hands, arms and legs, the close-up stage, the bokeh and the grades), so all their `tools` folders are on the path. The score borrows the helpers of `../rival/tools/compose_rival.py`. The sound effects borrow the synth helpers of `../library-book/tools/make_sfx_book.py`.

**Fonts** in `assets/fonts` (the licence files are next to them):

- Gochi Hand (Theo at ten and eleven), Patrick Hand (13) and Kalam (16) are under the SIL Open Font License.
- Coming Soon (Ivy at ten: the tape on the tin, the polaroid, her letter) is under the Apache License 2.0.

Theo at 19 and 20 writes in Caveat, the same "his" hand as in the earlier films (`../umbrella-girl/tools/toon_cafe.py`).

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 2's riser and heartbeat; Part 5's birds.
- *The Paper Planes:* the note unfolded.
- *The First Date:* the fountain pen, the peel (his envelope), the fabric, the pat and the crickets.
- *The Lost Ring:* the digging, a step in soft sand (her hand on the dirt), the keys, the glint and the tink.
- *The Snow Heart:* the stamp.
- *The Last Bus:* the rain.
- *The Rival:* the counter blip.
- *Grandpa's Library Book:* the pencil.

**A note on the master.** The loudness pass is the same as in the last few films. There is a limiter on the voice first, then a soft ceiling at 0.62, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB. The music also ducks a further 2–8 dB under these lines:

- the hook, and deepest under *"before me"*;
- 2016 and the pinky promise;
- *"A note… for every year"* and Theo's four notes;
- his letter;
- *"He was standing by the swing… with a cupcake. And one candle."*, under the big bloom of the theme;
- *"Happy birthday, Ivy."*

At *"I'm right behind you"* the ambience drops away and only a heartbeat is left until she turns.

Measured in the 300–4000 Hz band, the median word of the voiceover is 15.5 dB above everything else. The few words within a few dB are the soft tails of lines that end under a musical moment: *"swing…"* (66.5 s, the theme's bloom), *"oak."* (8.3 s) and *"me."* (4.0 s, the hit on *"before me"*).
