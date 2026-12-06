# The First Date 💐: a one-video YouTube Short

- **The video:** `FirstDate.mp4` (1080×1920, 30 fps, 103.0 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Every morning at ten, an old man puts on his best suit, buys one yellow rose and asks the woman on the bench by the lake out on a first date. She always says yes. It's their 1,200th first date: she has dementia, and by tonight she won't remember him. Then, on date #1,201, she tells him she's waiting for her husband…

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`) and *The Paper Planes* (`../paper-planes`), and is built on their renderer and drawings.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The park, the rooms and the people | `tools/toon_date.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 54 shots, the hook text, the DATE counter, the red DATE #1,201, and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card; `set="custom"` hands drawing to `tools/toon_date.py` | – |
| 4. Voiceover with word timings | Kokoro (free, local): `af_bella` for Lily, `bm_george` for Henry and `bf_emma` for Ellie (British, via the new per-speaker `langs` in `../umbrella-girl/tools/tts_kokoro.py`) and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_date.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_date.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_date.py` | `audio/mix.wav` |

`tools/toon_date.py` draws:

- **The lake park:**
  - the cast-iron bench with "H + E 1971" carved in its back, seen wide, as a two-shot and in close-ups;
  - the lake with ducks, the path, the lamp post, and trees for every season;
  - morning, summer, spring, autumn, winter, golden-hour, dusk and grey light;
  - falling snow, leaves and blossom, clouds, sun rays, a time-lapse sun.
- **Henry and Ellie at 80, full-length:**
  - standing, walking and seated poses;
  - arm poses: tying a tie, offering the rose, smelling it, patting the bench, hands in the lap;
  - winter coats and hats, tears that well up and a drop that runs down his cheek.
- **The rooms:**
  - the hall mirror, with Henry's reflection, the wedding photo and the note tucked in its frame;
  - Ellie's sitting room in the evening: armchair, lamp, side table, the rose in a glass and the photo on the wall;
  - his windowsill at night: moon, curtains, the notebook, his watch, the rose and the suit hanging ready.
- **The close-ups:**
  - an old wristwatch that ticks to 10:00;
  - old hands (with sleeves for each outfit) passing a long-stemmed rose: florist to Henry, Henry to Ellie;
  - the fridge door: sticky notes, magnets, polaroids with labels, and his photo coming off it in his hand;
  - his notebook: handwriting that writes itself on, page turns, a pressed rose, a heart, a tear smudge;
  - her hands in her lap with the ring, and her hand finding his on the bench.
- **The 1971 wedding photo:** a faded colour print of young Henry and Ellie, with yellow roses.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core
```

Run these from `first-date/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_date.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:102.98[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_date.py audio/sfx
python3 tools/mix_date.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 2 7 25 55 76 86 92 99   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4                     # see the note below
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 8M -maxrate 12M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart FirstDate.mp4
```

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom, and Part 5's birds.
- *The Paper Planes:* the wind, the catch and the pull-back.

**A note on ffmpeg's `vibrato` filter.** The mix ages Henry's and Ellie's lines with `vibrato`. That filter reads its delay line before it has filled it, so the first few milliseconds of its output can be garbage. Here it gave peaks of over 10,000 that changed with nothing more than the input file's path string. `mix_date.py` runs it over 0.3 s of padded silence and trims that off before the next filter.
