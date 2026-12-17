# The Blinking Lights 💡: a one-video YouTube Short

- **The video:** `BlinkingLights.mp4` (1080×1920, 30 fps, 78.5 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Nora moves to the city in November. She has no friends there, and it's her first Christmas alone. Across the street, one window has a string of Christmas lights, and every night at ten they start blinking. Not twinkling: blinking. Short, long… short, long, short.

When she was eight, her grandpa taught her Morse code (*"Short, long. That's an A, kiddo."*). So she grabs a pen and writes it down: A, R, E. Y, O, U. L, O, N, E, L, Y. T, O, O. *Are you lonely too?* Every night it's the same question, and nobody ever answers.

On December 23rd she puts her desk lamp on the windowsill and answers: long, short, long, long. Short. Short, short, short. **Yes.** His lights go dark… then every single bulb lights up at once. On Christmas Eve his window is dark, and someone knocks on her door. It's Ben, holding two hot chocolates: *"I've been asking that question for two Christmases. You're the first one who answered."* He learned Morse code just to ask. This year there are lights in her window too, and they only say one word.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`), *The Night Shift Notes* (`../night-shift`), *The Rival* (`../rival`), *The Red Thread* (`../red-thread`), *Grandpa's Library Book* (`../library-book`), *The Time Capsule* (`../time-capsule`), *The Wrong Number* (`../wrong-number`) and *The Secret Santa* (`../secret-santa`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.
- **The lights blink real Morse code.** In the hook and on the nights, his string of lights blinks *ARE YOU LONELY TOO* on a loop with standard timing (a dash is three dots long; the gaps between elements, letters and words are one, three and seven). Where the voiceover says "short, long…", the lights (and later her lamp) switch on word by word. A decoder at the bottom of the screen draws each dot and dash and spells out the letter.

| Step | Tool | Output |
|---|---|---|
| 1. The street at night, her apartment, grandpa's radio shack, the lamp, the notepad, the people | `tools/toon_lights.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 31 shots, the Morse schedules, the decoder, the hook text, the chips (NOVEMBER, AGE 8, DEC 3…22, DEC 23, DEC 24, THIS YEAR), the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), three voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_lights.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_lights.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, the Morse tones, ducking, −14 LUFS) | `tools/mix_lights.py` | `audio/mix.wav` |

`tools/toon_lights.py` draws:

- **The people.** Each one is a full-length figure who can sit, stand, walk, talk, blush, cry a little and hold a prop.
  - Nora: long auburn waves, a cream cable-knit sweater and pink socks; a green coat on the hook by her door.
  - Ben: dark hair and stubble under a red beanie, a navy double-breasted peacoat and a red scarf, with snow on his shoulders.
  - Grandpa: grey hair, a white moustache, bushy brows, glasses, a brown cardigan and big radio headphones.
  - Nora at eight, in the flashback, with the same auburn hair.
  - Their arm poses include holding a mug, offering two mugs, writing, carrying a box, carrying the lamp, and tapping the key. Nora also has a back view, reaching up to the lamp on the sill.
- **The Morse.** The code table, a planner that turns any message into timed switch-ons, the brightness of a lamp at any moment, and a looping version for the nights.
- **The street at night:** a brick apartment building with fire escapes, lit and dark windows (curtains, lamps, the blue of a TV), snow on every sill, the skyline and the moon.
  - **His window:** the string of coloured bulbs round the frame (each bulb glows and blooms when it's on), two mugs on the sill, a printed Morse chart taped to the glass, and later a silhouette waving.
  - **Her window** across the street, seen from his side: her desk lamp on the sill and, at the end, a string of lights of her own and two silhouettes.
  - Footprints in the snow, from his door across the street to hers.
- **Her apartment:** a dark blue wall, the big window looking across the street, the radiator, an armchair with a blanket, a bookshelf (grandpa's telegraph key on top, a photo), her desk and lamp, moving boxes, a little tree, and her front door, which swings open in perspective on the hallway.
- **Grandpa's radio shack** (sepia): the radio with its glowing dial and signal meter, the brass telegraph key, a Morse chart and QSL cards on the wall, a snowy window, the desk.
- **The props:** the hot chocolates (striped and snowflake mugs, marshmallows, steam), the notepad she decodes on (dots and dashes in red, each letter under its code), the bedside clock that flips from 9:59 to 10:00, the desk lamp (a close-up with its push switch and a beam of light), the Morse chart with his pencilled practice, and the book *Morse Code for absolute beginners*.
- **The table-top inserts:** a table edge against warm Christmas bokeh, sepia bokeh or a warm hallway.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `blinking-lights/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_lights.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:78.47[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_lights.py audio/sfx
python3 tools/mix_lights.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 1 4.5 7 9.5 13 15.5 16.8 18.6 20.5 23.5 25.6 27.6 30 33 37 39 41 43 45.5 47 49 50.6 52.5 54.6 57 59.2 61 64 68 69.6 72 76.5   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart BlinkingLights.mp4
```

`tools/toon_lights.py` uses drawings from the earlier films: the faces, hair, hands, arms and legs, the walking legs, the close-up stage, the bokeh, the snowfall, the sparkle burst, the beanie and the grades. That is why all their `tools` folders are on the path. The score borrows the helpers of `../rival/tools/compose_rival.py` and `../secret-santa/tools/compose_santa.py`. The sound effects borrow the synth helpers of `../library-book/tools/make_sfx_book.py` and `../wrong-number/tools/make_sfx_wrong.py`.

**Fonts.** Nora's handwriting on the notepad is Caveat (from `../umbrella-girl/assets/fonts`) and Ben's pencil on the Morse chart is Patrick Hand (from `../time-capsule/assets`). The emoji are Noto Color Emoji, a system font (see the requirements above).

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 2's riser and heartbeat.
- *The Lost Ring:* the glint.
- *The Snow Heart:* the mug and the crunch of footsteps in snow.
- *The Secret Santa:* the snowy street at night, the sparkle, the box lid, the card flip and the stamp.

**A note on the master.** The loudness pass is the same as in the last few films. There is a limiter on the voice first, then a soft ceiling at 0.62, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures −13.9 LUFS with a −3.4 dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB. The music also ducks a further 4–10 dB under every section, and deepest under these lines:

- *"…who could read it."* and *"Are you lonely too?"*;
- grandpa's *"That's an A, kiddo."* and *"Yes."*;
- *"…lit up at once."*: the big hit's attack gets through, then everything steps back for the words;
- Ben's two lines, *"He learned Morse code just to ask."* and *"They only say one word."*

The Morse tones sit well below the voice and duck by 75% while anyone is speaking.

Measured in the 300–4000 Hz band, the median word of the voiceover is 16.5 dB above everything else. The few words within a few dB are soft endings or barely spoken words:

- *"were"* (1.6 s) in *"lights were sending"*: Kokoro runs it into *"lights"*, so its time slot is almost silent;
- *"it."* (6.0 s), *"up"* (54.8 s) and *"once."* (55.1 s): sentence endings on the two big musical hits.
