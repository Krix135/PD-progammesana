# The Umbrella Girl ☂️: YouTube Shorts romance series

- **Part 1, "Every Time It Rained":** `part1/UmbrellaGirl_Part1.mp4` (1080×1920, 30 fps, 60 s, ready to upload)
  - Script, shot list, upload text: `part1/script.md`
- **Part 2, "The Note":** `part2/UmbrellaGirl_Part2.mp4` (1080×1920, 30 fps, 60 s, ready to upload)
  - Script, shot list, hidden clues, upload text: `part2/script.md`
- **Plan for Parts 3–4:** `SERIES.md`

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

## Making Part 3 (and later parts)

1. **Script.** Write it from `SERIES.md`: about 150 words of voiceover, which is roughly 55 s.
2. **Voiceover.** Part 2 uses Kokoro `af_heart` (free, local), so Part 3 should use it too: `python3 tools/tts_kokoro.py MODEL_DIR partN/audio/voiceover_script.txt partN/audio`. Tune the pauses in its `OVERRIDE` table.
   - ElevenLabs "Belle B" (Part 1's voice) also works when there are enough credits; ask for word timestamps and save them as `partN/audio/voiceover_words.json` in the same `[word, start, end]` format.
   - If you want no AI anywhere, record your own voice instead and get the word timings with any forced-aligner (for example `whisperx`).
3. **New sets and props.** Café Lumen's interior, the note close-ups and the barista already exist in `tools/toon_cafe.py`. Add new places as `draw_*` / `render_*` functions there or in `tools/toon_world.py`; the characters in `tools/toon_chars.py` are reused as they are.
4. **Edit.** Copy `part2/toon_edit.py` to `partN/toon_edit.py` (it cues every cut to words with `at("phrase")`, and can reuse Part 1 and 2 shots for a recap). Each shot is a small function `fn(u, t)` that returns:
   - the camera `(x, y, zoom)`;
   - time of day, rain and focus;
   - the characters' positions and poses (`turn`, `look`, `smile`, `blink`, `arms`, `step`…).
5. **Music.** Copy `tools/compose_part2.py`, change the chords and melody, and put the swell where the twist lands.
6. **Mix and render** with the commands above.
