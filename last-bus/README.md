# The Last Bus 🚌: a one-video YouTube Short

- **The video:** `LastBus.mp4` (1080×1920, 30 fps, 80.7 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

For seven months, Sam took the last bus home, and every night the same girl sat in the third row with a book. He sat two rows back for 212 nights and never said a word. Tonight is his last night before he moves away, so he finally writes her a note. But before he can hand it over, she turns round and gives him hers first, and hers says the same thing his does.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`) and *The Snow Heart* (`../snow-heart`), and is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The bus inside and out, the streets, the two bedrooms, the notes and the people | `tools/toon_bus.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 45 shots, the hook text, the NIGHT and TRY counters, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card; `set="custom"` hands drawing to `tools/toon_bus.py` | – |
| 4. Voiceover with word timings | Kokoro (free, local): a blend of `am_fenrir` and `am_puck` for Sam, `af_bella` for Ellie and `bm_george` for the driver, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_bus.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_bus.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_bus.py` | `audio/mix.wav` |

`tools/toon_bus.py` draws:

- **Inside the night bus**, in real perspective (a pinhole camera that can look to the front or the rear):
  - rows of seats in blue moquette with a woven pattern, the side-facing benches by the door, yellow poles with red STOP buttons, the ceiling light strips, ad cards and the floor;
  - the windows: the city's lights streaming past in their own blurred layer (street lamps, windows, neon, car lights, tower blocks), rain beads, fog on the glass, and the little stars she draws in it;
  - the front: the driver's cab, the wheel, the dashboard lights, the interior mirror and the dot-matrix sign (NEXT STOP / STOP REQUESTED);
  - a sweep of streetlight across the inside as the bus passes each lamp, and a little sway;
  - a second, red bus for "a year later".
- **The window, close up:** the fogged glass with a fingertip drawing stars (and, at the end, two little people holding hands and a heart), the clear line through the fog showing the lights outside.
- **The street at night in the rain:** the library and its stop and shelter (READ MORE), Willow Lane with its houses, trees and a streetlight, a new city with the CORNER CAFE, and the open road. Wet reflections, rain, splashes.
- **The bus from outside:** lit windows with people in them, the door that opens and closes, the route sign (N7 WILLOW LANE), headlight beams and wheel arches.
- **The two bedrooms:**
  - his: moving boxes, the desk lamp, the corkboard with the N7 ticket, the crumpled tries; empty at the end;
  - hers: fairy lights, a bookshelf, a plant, her twelve tries.
- **Sam (25), Ellie (24) and the driver (60s):**
  - Sam in a green hoodie with headphones round his neck and glasses; Ellie with a copper bob, a gold star clip, a mustard raincoat and a burgundy scarf; the driver with a white beard and a navy uniform.
  - Busts from the front and from behind, and full length, standing, walking, jumping and stepping up into the bus, with a suitcase.
  - Their arms: on the lap, a book (and a page turning, and upside down), drawing on the glass, the note held and shaking, reading, waving, holding a pole, writing, a phone.
- **The close-ups:**
  - his note (torn notebook paper) and hers (cream card with stars), written stroke by stroke in time with the words as they're read, and side by side with the matching lines highlighted;
  - his hands round the folded note; her hand pressing a note into his;
  - the timetable with the 11:40 LAST BUS, the job offer on his phone, the calendar with MOVING DAY, the pen writing;
  - the dot-matrix sign and the red STOP button being pressed;
  - the driver's eyes in the mirror: eyebrows up, and a wink.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `last-bus/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_bus.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:80.73[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_bus.py audio/sfx
python3 tools/mix_bus.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 1 2 9 19 37 41.5 52 61 73 78   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart LastBus.mp4
```

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom, Part 2's riser, and Part 5's air brake and suitcase.
- *The First Date:* the paper rustle, the page turn, the fabric and the pen.
- *The Paper Planes:* the paper unfolding.
- *The Lost Ring:* the glint.
- *The Snow Heart:* the fingertip squeaking on glass, the click and the thud.

**A note on the master.** The ceiling and the loudness pass are the same as in *The Snow Heart*: a limiter on the voice first, then a soft ceiling at 0.62 and a linear two-pass loudnorm to −14 LUFS / −2 dBTP, so the quiet moments stay quiet. Where a line has to cut through (the hook, the two notes, the reveal, the jump, "Took you long enough" and the last line), the music and effects duck a further 4–8 dB while someone is speaking.
