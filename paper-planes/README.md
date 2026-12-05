# The Paper Planes ✈️: a one-video YouTube Short

- **The video:** `PaperPlanes.mp4` (1080×1920, 30 fps, 85.3 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Two people at windows across a courtyard send each other paper planes with little messages every morning. At the end, the camera pulls back: they're both 80, in a care home, and they've been doing it since they were 18.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`) and is built on that series' renderer.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The courtyard and the people | `tools/toon_planes.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 41 shots, the hook text, the DAY counter, the twist caption and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card. It now also takes a `set="custom"` state, which hands drawing to this project's module | – |
| 4. Voiceover with word timings | Kokoro (free, local): `af_heart` for Rose, `am_michael` for Tom, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_planes.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_planes.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_planes.py` | `audio/mix.wav` |

`tools/toon_planes.py` draws:

- **The courtyard:**
  - two old brick-and-stucco buildings (hers and his), seen from the front, from a corner looking across the yard, and through her open window;
  - sash windows that open, flower boxes, curtains, a jar of planes on her sill;
  - the WILLOW COURT · CARE HOME sign, a nurse with a wheelchair, a bench, a bird feeder, a bicycle and a washing line.
- **Light, seasons and weather:**
  - dawn, day, rain, snow, autumn, sunset and dusk light;
  - summer, spring, autumn, winter and rain trees;
  - snowfall, falling leaves, and raindrops on the glass.
- **Rose and Tom at 18 and at 80:**
  - glasses, wrinkles and white hair at 80;
  - arm poses to rest, lean on the sill, wave, throw, hold and catch.
- **Paper planes:**
  - a 3-D folded plane that turns and rolls in flight, with a trail;
  - flight paths across the courtyard.
- **The notes:**
  - paper that unfolds in two hands (young or old);
  - handwriting that writes itself on, neat or shaky;
  - doodles: a sun, a smiley, a plane, a heart and a cake;
  - a sheet being folded into a plane.
- **The wedding photo.**

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core
```

Run these from `paper-planes/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_planes.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:85.33[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_planes.py audio/sfx
python3 tools/mix_planes.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 2 4 10 26 41 60 79   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4                # ~8 min on 4 cores
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 8M -maxrate 12M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart PaperPlanes.mp4
```

The mix also uses a few sounds from *The Umbrella Girl*: Part 1's rain loop and whoosh/swish, Part 4's clock tick, and Part 5's birds.
