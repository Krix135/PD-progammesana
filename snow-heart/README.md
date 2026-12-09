# The Snow Heart ❄️: a one-video YouTube Short

- **The video:** `SnowHeart.mp4` (1080×1920, 30 fps, 83.2 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Every winter morning for thirty years, Ruth has found a heart drawn in the frost on her car window, and she has never caught who does it. Alarms at six and half past five, a night up by the window: it's always there first. She never suspected her husband Tom, who is far too boring and practical to be romantic. Then their son puts a camera on the porch…

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`) and *The Lost Ring* (`../lost-ring`), and is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The yard, the car window, the house, the kitchen, the lounge and the people | `tools/toon_snow.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 47 shots, the hook text, the HEART counter, the TOM stamp, the year cards and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card; `set="custom"` hands drawing to `tools/toon_snow.py` | – |
| 4. Voiceover with word timings | Kokoro (free, local): `af_heart` for Ruth and a blend of `am_michael` and `am_onyx` for Tom, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_snow.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_snow.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_snow.py` | `audio/mix.wav` |

`tools/toon_snow.py` draws:

- **The yard in winter:** the neighbours' houses with Christmas lights, snowy pines, a street lamp, the fence, the shovelled path, and two cars, her red hatchback and his silver estate (snow on the roofs, frost on the glass, a heart wiped in it). It comes in night, blue hour, pink dawn, snowy and bright-morning light.
- **The car window from inside:** the frosted glass is composited in numpy.
  - The view outside is blurred through a frost texture of noise, fronds and sparkle.
  - The heart's line shows the outside sharp, with a wet rim.
  - The fingertip pressed to the glass stays sharp through the frost.
  - The person outside can be a dark, backlit shape or lit and smiling.
  - The door card, pillars and roof lining frame it.
- **The frost from outside:** a close-up of the driver's window, with the door's paint, snow on the roof and the handle.
- **The house:** the wreath, the porch light and the porch camera, icicles, Christmas lights along the gutter, and the bedroom window with Ruth in it.
- **The kitchen:**
  - The window side has café curtains, the radiator with his gloves drying on it, labelled jars and the clock.
  - The counter side has cabinets, tiles, the coffee machine, the toaster with its sticky note, and the hall doorway with his coat and scarf.
- **The lounge:** the armchair by the window, a side lamp, the binoculars, the clock and the tartan blanket.
- **Ruth at 58 and Tom at 61:**
  - Clothes: her dressing gown, cardigan, coat and bobble hat; his cardigan and checked shirt, his tartan dressing gown and his boots.
  - Their arms: a mug, offering a mug, a newspaper (up, eyes over the top, lowered), a manual, the ice scraper, a phone, binoculars, a hand on the heart, a wave, and a finger drawing on glass.
  - Tom full length, from the front and from behind, standing, walking, drawing and waving.
  - Tom at 32, 42 and 52 for the memories.
  - Cold faces (red cheeks and nose) and steamed-up glasses.
- **The close-ups:**
  - a bedside alarm clock with seven-segment digits and a hand coming down on it;
  - the gift box and its card;
  - the TOASTER OWNER'S MANUAL;
  - the porch camera being fixed by the door;
  - the coffee machine.
- **The porch camera footage:** night vision, grey-green, low resolution, noise, barrel distortion, scanlines, the timestamp, PORCH CAM and REC, and a digital zoom that pixelates as it punches in.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `snow-heart/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_snow.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:83.22[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_snow.py audio/sfx
python3 tools/mix_snow.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 1 3 5 24 54.5 66 77 80   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart SnowHeart.mp4
```

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom, and Part 2's riser.
- *The First Date:* the paper rustle, the page turn and the fabric.
- *The Lost Ring:* the glint.

**A note on the master.** The ceiling and the loudness pass are the same as in *The Lost Ring*: a limiter on the voice first, then a soft ceiling at 0.62 and a linear two-pass loudnorm to −14 LUFS / −2 dBTP, so the quiet moments stay quiet. Where a line has to cut through (the hook, the alarm clocks, "It was Tom", "Thirty winters" and the last line), the music and effects duck a further 5 dB while Ruth or Tom is speaking.
