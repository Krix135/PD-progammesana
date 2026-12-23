# The Broken Cookies 🍪: a one-video YouTube Short

- **The video:** `BrokenCookies.mp4` (1080×1920, 30 fps, 78.1 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

On a rainy Monday in November, Milo stops at the Corner Crumb bakery. *"Oops. This one broke. It's on the house."* Inside the bag is half a cookie. Just half. Tuesday: broken. Wednesday: broken. Chocolate chip, ginger, oatmeal: always broken, always half. He thinks Rosie is the clumsiest baker in the world, until he sees her carry six plates at the same time and not drop a crumb. The coffee is terrible. He comes every morning, all winter long, and keeps meaning to ask her out. Tomorrow.

Then, one Friday in February, there's no oops. *"Today's my last day."* Rosie reaches under the counter and puts down a big glass jar full of broken cookies. All halves, every one with a dated tag. The oldest says *Mon · Nov 3. Rain.* ***"They were never accidents. I wanted us to share every one."*** Then she gives him one last cookie, and it isn't broken. **So he breaks it in two, and gives her half. "Oops."**

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`), *The Night Shift Notes* (`../night-shift`), *The Rival* (`../rival`), *The Red Thread* (`../red-thread`), *Grandpa's Library Book* (`../library-book`), *The Time Capsule* (`../time-capsule`), *The Wrong Number* (`../wrong-number`), *The Secret Santa* (`../secret-santa`), *The Blinking Lights* (`../blinking-lights`), *The Last Train on New Year's Eve* (`../last-train`) and *The Class Photos* (`../class-photos`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.
- **Every cookie really breaks in two.** A cookie is drawn whole from a kind and a seed. The seed also decides its break line, and a half is that same drawing cut along the line. So any two halves with the same seed fit together exactly: the pair in the hook, the one in the split screen, and the last one they share.
- **The jar holds 80 halves,** one for every morning, and each has its own little tag. The same jar stands on the shelf behind Rosie and fills up through the film.

| Step | Tool | Output |
|---|---|---|
| 1. Rosie and Milo, eight kinds of cookie and their halves, the jar, the tags, the bakery from both sides of the counter, the street, the new shop | `tools/toon_cookies.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 31 shots, the date chips, the hook text, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), two voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_cookies.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_cookies.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_cookies.py` | `audio/mix.wav` |

`tools/toon_cookies.py` draws:

- **Rosie:** auburn curls piled up in a bun, a red spotted headscarf tied in a bow, flour on her cheek, a white apron with a name badge, and a different jumper from day to day.
- **Milo:** thick black hair that has never been combed, a navy coat and a mustard scarf. He is also drawn from behind.
- **Arms that reach.** The elbow is worked out from the shoulder and the hand, so they can hold, snap, carry, reach under a counter and hug a jar.
- **The cookies:** chocolate chip, double chocolate, ginger, oatmeal, pink-iced sugar, jam, powdered sugar and gingerbread men; whole, in halves, or as a dotted outline of the half that's missing.
- **The props:** crumbs, handwritten tags on red string, the paper bag, the paper cup with his name on it, and the jar with its gingham lid ("the other halves").
- **The sets:** the counter with its shelves, tiles and chalkboard menu ("sorry about the coffee"); the customers' side with the window, the door and its bell; the table top; the street in the rain; and the new shop on a summer evening.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `broken-cookies/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:../blinking-lights/tools:../last-train/tools:../class-photos/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_cookies.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:78.14[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_cookies.py audio/sfx
python3 tools/mix_cookies.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.5 2 3.6 5 7 9 11 12.3 14 16 17.8 20.5 22.5 25 28 30.3 31.8 33.5 36 38.5 41 44.4 46 48.8 51.8 54 58.8 60.5 62 65.6 67.5 69 70.3 71.8 73 76   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart BrokenCookies.mp4
```

`tools/toon_cookies.py` uses drawings from the earlier films, which is why all their `tools` folders are on the path. It borrows the faces and hands, the table-top rig, the handwriting fonts and the grades.

The score borrows the helpers of `../class-photos/tools/compose_photos.py` and `../rival/tools/compose_rival.py`.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 2's riser and pen; Part 4's door bell.
- *The Secret Santa:* the stamp, the sparkle, the slip and the rummage.
- *The Snow Heart:* the mug and the zoom. *The Lost Ring:* the glint. *The Last Bus:* the wet footsteps.
- *The Last Train:* the paper bag and the summer evening. *The Wrong Number:* the pop and the night.
- *The Blinking Lights:* the quiet room. *The Rival:* the far-off chatter.

**A note on the master.** The loudness pass is the same as in the last few films: a limiter on the voice, then a soft ceiling at 0.62, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures @LUFS@ LUFS with a @TP@ dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB. The music also ducks a further 4–12 dB under every section, and deepest under *"Today's my last day."*, *"They were never accidents. I wanted us to share every one."*, *"…the other half."* and the last *"Oops."*

Measured in the 300–4000 Hz band, the median word of the voiceover is 17.4 dB above everything else, and no word is less than 3.6 dB above it. The closest is the little *"a"* in *"put down a big glass jar"*, which the jar's thud lands on.
