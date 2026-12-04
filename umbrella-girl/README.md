# The Umbrella Girl ☂️: YouTube Shorts romance series

- **Part 1, "Every Time It Rained":** `part1/UmbrellaGirl_Part1.mp4` (1080×1920, 30 fps, 60 s, ready to upload)
  - Script, shot list, upload text: `part1/script.md`
- **Part 2, "The Note":** `part2/UmbrellaGirl_Part2.mp4` (1080×1920, 30 fps, 60 s, ready to upload)
  - Script, shot list, hidden clues, upload text: `part2/script.md`
- **Part 3, "It Was Never My Umbrella" (his side):** `part3/UmbrellaGirl_Part3.mp4` (1080×1920, 30 fps, 77.7 s, ready to upload)
  - Script, shot list, hidden clues, upload text: `part3/script.md`
- **Part 4, "Why She Forgot" (her side):** `part4/UmbrellaGirl_Part4.mp4` (1080×1920, 30 fps, 88.4 s, ready to upload)
  - Script, shot list, hidden clues, upload text: `part4/script.md`
- **Part 5, "The Last Rain" (the finale):** `part5/UmbrellaGirl_Part5.mp4` (1080×1920, 30 fps, 94.4 s, ready to upload)
  - Script, shot list, hidden clues, upload text: `part5/script.md`
- **The whole series, part by part:** `SERIES.md`

## How Part 1 was made

Part 1 is a **2D animated short**. Every frame is drawn in code with vector graphics (Skia), so no AI images, photos or stock footage are in the picture.

| Step | Tool | Output |
|---|---|---|
| 1. Characters (Maya, the boy, the driver and kiosk-lady silhouettes) | `tools/toon_chars.py`: vector puppets with blinking, breathing, eye direction, smile, head turn, hair sway, walk cycle, wet drips and an umbrella that opens | – |
| 2. The street set | `tools/toon_world.py`: café, iron lamp, autumn tree, buildings, wet road with reflections, bus shelter, bus 14, kiosk; night, day and dusk lighting | – |
| 3. Renderer | `tools/toon.py`: layered parallax camera, depth of field with bokeh, rain, lighting, bloom, grain, captions, hook text, end card | – |
| 4. Shot list | `part1/toon_edit.py`: 24 shots timed to the voiceover's word timings | – |
| 5. Voiceover with word timings | ElevenLabs eleven_v4, voice "Belle B" | `part1/audio/voiceover_take2.mp3`, `…_words.json` |
| 6. Rain and bus SFX | ElevenLabs sound effects | `part1/audio/sfx_*.mp3` |
| 7. Music | `tools/compose_music.py` → FluidSynth (FluidR3 GM) → hall reverb | `part1/audio/score_part1.mid` / `.wav` |
| 8. Thunder, whoosh, boom, swish, reverb IR | `tools/make_sfx.py` | `part1/audio/*.wav` |
| 9. Mix (ducking, −14 LUFS) | `tools/mix_part1.sh` | `part1/audio/mix_part1.wav` |

`tools/engine.py` also holds the shared rain, caption and grain code.

There is also an alternative photoreal version (`part1/edit.py`, built with `tools/prep.py` and `tools/segment.py`). It animates AI-generated stills and is not the one to upload.

### Rebuild Part 1 (Linux)

Requirements:

```bash
pip install numpy opencv-python pillow skia-python mido
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core
```

Commands, run from `umbrella-girl/`:

```bash
# music + sfx (only if the wavs are missing)
python3 tools/compose_music.py part1/audio/score_part1.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F part1/audio/score_part1_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 part1/audio/score_part1.mid
python3 tools/make_sfx.py part1/audio
# then add the hall reverb to the score (command below)

# mix, preview, render, mux
tools/mix_part1.sh
python3 tools/toon.py still part1/toon_edit.py 41.0 /tmp/check.png          # one frame
python3 tools/toon.py sheet part1/toon_edit.py /tmp/sheet.jpg 1 5 12 20 41 52  # contact sheet
python3 tools/toon.py video part1/toon_edit.py part1/out/toon_noaudio.mp4     # ~10 min on 4 cores
ffmpeg -i part1/out/toon_noaudio.mp4 -i part1/audio/mix_part1.wav -map 0:v -map 1:a \
    -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k \
    -movflags +faststart part1/UmbrellaGirl_Part1.mp4
```

Hall reverb on the score:

```bash
ffmpeg -i part1/audio/score_part1_dry.wav -i part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=60,lowpass=f=12000,atrim=0:62,afade=t=out:st=59.2:d=2.6[o]" \
 -map "[o]" -ar 44100 part1/audio/score_part1.wav
```

## How Part 2 was made

Part 2 is built the same way and reuses the characters, the street and the renderer.

| Step | Tool |
|---|---|
| New sets: note close-ups with handwriting that writes itself on, the carved umbrella handle, inside Café Lumen, the boy as barista (back and front view, mug), the café's A-frame chalkboard sign | `tools/toon_cafe.py` (handwriting fonts in `assets/fonts`, SIL OFL) |
| Characters: apron, wet hair for Maya, blush, raised brows | `tools/toon_chars.py` |
| Shot list (30 shots, including a "PREVIOUSLY" recap made of real Part 1 shots) | `part2/toon_edit.py` |
| Voiceover with word timings: Kokoro (open-source TTS, Apache-2.0, voice `af_heart`), run locally on the CPU. It is an AI voice, and a different one from Part 1's narrator | `tools/tts_kokoro.py` → `part2/audio/voiceover.wav`, `…_words.json` |
| Word cues: every cut is `at("phrase")` in the voiceover, so the edit re-times itself to any recording | `part2/audio/voiceover_words.json` (`…_provisional.json` is the fallback when there is no recording) |
| Music placed on those cues | `tools/compose_part2.py` |
| Sound effects: paper, pen, door bell, heartbeat, riser, mug crash | `tools/make_sfx_p2.py` |
| Mix (rain follows each shot and is muffled inside the café; ducking; −14 LUFS) | `tools/mix_part2.py` |

### Build Part 2

Run these from `umbrella-girl/`.

1. **Voiceover.** The committed `part2/audio/voiceover.wav` and `voiceover_words.json` came from Kokoro:

   ```bash
   pip install kokoro-onnx soundfile
   # model files (~350 MB) from github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0):
   #   kokoro-v1.0.onnx, voices-v1.0.bin  -> put both in MODEL_DIR
   python3 tools/tts_kokoro.py MODEL_DIR part2/audio/voiceover_script.txt part2/audio
   ```

   To use another voice (ElevenLabs, or your own recording), replace both files. The words file is `[word, start, end]`, and every shot re-times itself.
2. Run the build:

```bash
export PYTHONPATH=tools
python3 tools/compose_part2.py part2/toon_edit.py part2/audio/score_part2.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F part2/audio/score_part2_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 part2/audio/score_part2.mid
ffmpeg -y -i part2/audio/score_part2_dry.wav -i part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:64[o]" \
 -map "[o]" -ar 44100 part2/audio/score_part2.wav
python3 tools/make_sfx_p2.py part2/audio
python3 tools/mix_part2.py part2/toon_edit.py part2/audio/mix_part2.wav
python3 tools/toon.py sheet part2/toon_edit.py /tmp/sheet.jpg 1 5 20 28 47 55   # check frames
python3 tools/toon.py video part2/toon_edit.py part2/out/toon_noaudio.mp4       # ~10 min on 4 cores
ffmpeg -i part2/out/toon_noaudio.mp4 -i part2/audio/mix_part2.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 8M -maxrate 12M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart part2/UmbrellaGirl_Part2.mp4
```

## How Part 3 was made

Part 3 reuses everything above and adds:

| Step | Tool |
|---|---|
| Characters: Maya seen from behind (walking, running, holding her umbrella, scarf flying); the boy holding an open umbrella or a closed one like a cane; a train ticket in his apron pocket | `tools/toon_chars.py`, `tools/toon_cafe.py` |
| Sets and props: the chalkboard he writes, an umbrella held over him from off-screen, the one-way train ticket, bus 14's splash | `tools/toon_cafe.py`, `part3/toon_edit.py` |
| The "past" look for the 1-year-ago flashback: warm faded film, glow, gate weave, dust and scratches | `tools/toon.py` (`grade="past"`) |
| Shot list: 42 shots, with a slow-motion hook, a recap made of real Part 1 and Part 2 shots, the flashback, the twist and the ticket | `part3/toon_edit.py` |
| Voiceover in two voices: Kokoro `am_fenrir` (Leo) and `af_heart` (Maya), switched per line with `[leo]` / `[maya]` tags; speeds and pauses in `part3/audio/tts.json` | `tools/tts_kokoro.py` → `part3/audio/voiceover.wav`, `…_words.json` |
| Music on the word cues | `tools/compose_part3.py` |
| Sound effects: splash, footsteps in puddles, chalk, tape rewind, film projector, umbrella opening, rain on nylon | `tools/make_sfx_p3.py` |
| Mix: rain follows each shot; the umbrella patter and the projector are automated from the edit; ducking; −14 LUFS | `tools/mix_part3.py` |

**Renderer fix in Part 3.** `toon_gfx.to_bgra_float` now reads premultiplied pixels. Before, faint light-coloured soft edges were blown up to full brightness (a thin glow around blurred shapes). Parts 1 and 2 were rendered before the fix; re-rendering them now gives almost the same picture without those halos.

### Build Part 3

Run these from `umbrella-girl/`.

```bash
export PYTHONPATH=tools
# voiceover (only to re-record; reads part3/audio/tts.json)
python3 tools/tts_kokoro.py MODEL_DIR part3/audio/voiceover_script.txt part3/audio
# music
python3 tools/compose_part3.py part3/toon_edit.py part3/audio/score_part3.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F part3/audio/score_part3_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 part3/audio/score_part3.mid
ffmpeg -y -i part3/audio/score_part3_dry.wav -i part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:80[o]" \
 -map "[o]" -ar 44100 part3/audio/score_part3.wav
# sound effects + mix
python3 tools/make_sfx_p3.py part3/audio
python3 tools/mix_part3.py part3/toon_edit.py part3/audio/mix_part3.wav
# picture
python3 tools/toon.py sheet part3/toon_edit.py /tmp/sheet.jpg 1 17 23 31 60 71   # check frames
python3 tools/toon.py video part3/toon_edit.py part3/out/toon_noaudio.mp4       # ~15 min on 4 cores
ffmpeg -i part3/out/toon_noaudio.mp4 -i part3/audio/mix_part3.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 8M -maxrate 12M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart part3/UmbrellaGirl_Part3.mp4
```

## How Part 4 was made

Part 4 reuses everything above and adds:

| Step | Tool |
|---|---|
| A new set, the train station: platform 3 under a canopy, a 4-car train with lit windows, seat numbers, passengers and sliding doors with warning lights, her dad (a hat-and-coat silhouette waving in the doorway), the station clock, the departure board, the PLATFORM 3 sign, lamps, pillars, a wet floor with reflections; night and morning lighting | `tools/toon_station.py` (`render_station`) |
| Looking down the line: the tracks in one-point perspective with the train's tail lights going away | `tools/toon_station.py` (`render_tracks`) |
| Props: the M carving itself into the handle, the wiped café sign, a torn ticket | `tools/toon_cafe.py`, `tools/toon_station.py` |
| Shot list: 50 shots, with a hook that flips Part 3's flashback, a recap of real Parts 1–3 shots, her side of the storm night, the countdown and the race to the train | `part4/toon_edit.py` |
| Voiceover: Kokoro `af_heart` (Maya) and `bm_george` (her dad), switched with `[maya]` / `[dad]` tags; the station announcer is `bf_emma` | `tools/tts_kokoro.py` → `part4/audio/voiceover.wav`, `…_words.json`, `part4/audio/announce/*` |
| Music on the word cues | `tools/compose_part4.py` |
| Sound effects: the train idling and pulling out, the door chime and doors, the station clock, the tiled hall, running on the platform, a tear, the announcement chime | `tools/make_sfx_p4.py` |
| Mix: rain, station ambience and the idling train automated from the edit; the announcer through a tannoy filter; music and busy effects ducked under the voice; −14 LUFS | `tools/mix_part4.py` |

### Build Part 4

Run these from `umbrella-girl/`.

```bash
export PYTHONPATH=tools
# voiceover (only to re-record; reads the tts.json next to each script)
python3 tools/tts_kokoro.py MODEL_DIR part4/audio/voiceover_script.txt part4/audio
python3 tools/tts_kokoro.py MODEL_DIR part4/audio/announce/night/voiceover_script.txt part4/audio/announce/night
python3 tools/tts_kokoro.py MODEL_DIR part4/audio/announce/friday/voiceover_script.txt part4/audio/announce/friday
# music
python3 tools/compose_part4.py part4/toon_edit.py part4/audio/score_part4.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F part4/audio/score_part4_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 part4/audio/score_part4.mid
ffmpeg -y -i part4/audio/score_part4_dry.wav -i part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:90[o]" \
 -map "[o]" -ar 44100 part4/audio/score_part4.wav
# sound effects + mix
python3 tools/make_sfx_p4.py part4/audio
python3 tools/mix_part4.py part4/toon_edit.py part4/audio/mix_part4.wav
# picture
python3 tools/toon.py sheet part4/toon_edit.py /tmp/sheet.jpg 3 22 25 44 72 80 84   # check frames
python3 tools/toon.py video part4/toon_edit.py part4/out/toon_noaudio.mp4          # ~20 min on 4 cores
ffmpeg -i part4/out/toon_noaudio.mp4 -i part4/audio/mix_part4.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 8M -maxrate 12M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart part4/UmbrellaGirl_Part4.mp4
```

## How Part 5 was made

Part 5 reuses everything above and adds:

| Step | Tool |
|---|---|
| Leo from behind (backpack, hood, her umbrella with the note, the torn half-ticket), his suitcase (it tilts onto its wheels when he walks), an umbrella held in from off-frame, and the ticket tearing in half between two thumbs | `tools/toon_finale.py` |
| Shot list: 46 shots. Part 4's last shot is re-framed for the hook, the recap uses real Parts 1–4 shots, then his side of Friday morning, her side at the bus stop, and the ending | `part5/toon_edit.py` |
| Voiceover: Kokoro `am_fenrir` (Leo) and `af_heart` (Maya), switched with `[leo]` / `[maya]` tags; her dad's line is reused from Part 4's recording | `tools/tts_kokoro.py` → `part5/audio/voiceover.wav`, `…_words.json` |
| Music on the word cues; Part 1's theme resolves to C major on the last line | `tools/compose_part5.py` |
| Sound effects: the ticket ripping, the suitcase rolling, bus 14's air brakes, birds after the rain | `tools/make_sfx_p5.py` |
| Mix: rain, station and umbrella patter automated from the edit; Part 4's announcer and her dad's voice brought back; music and busy effects ducked under the voices; −14 LUFS | `tools/mix_part5.py` |

### Build Part 5

Run these from `umbrella-girl/`.

```bash
export PYTHONPATH=tools
# voiceover (only to re-record; reads part5/audio/tts.json)
python3 tools/tts_kokoro.py MODEL_DIR part5/audio/voiceover_script.txt part5/audio
# music
python3 tools/compose_part5.py part5/toon_edit.py part5/audio/score_part5.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F part5/audio/score_part5_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 part5/audio/score_part5.mid
ffmpeg -y -i part5/audio/score_part5_dry.wav -i part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:96[o]" \
 -map "[o]" -ar 44100 part5/audio/score_part5.wav
# sound effects + mix
python3 tools/make_sfx_p5.py part5/audio
python3 tools/mix_part5.py part5/toon_edit.py part5/audio/mix_part5.wav
# picture
python3 tools/toon.py sheet part5/toon_edit.py /tmp/sheet.jpg 3 21 40 45 62 71 75 84 92   # check frames
python3 tools/toon.py video part5/toon_edit.py part5/out/toon_noaudio.mp4                # ~20 min on 4 cores
ffmpeg -i part5/out/toon_noaudio.mp4 -i part5/audio/mix_part5.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 8M -maxrate 12M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart part5/UmbrellaGirl_Part5.mp4
```
