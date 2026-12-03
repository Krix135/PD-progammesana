# The Umbrella Girl ☂️: YouTube Shorts romance series

- **Part 1, "Every Time It Rained":** `part1/UmbrellaGirl_Part1.mp4` (1080×1920, 30 fps, 60 s, ready to upload)
- **Script, shot list, upload text:** `part1/script.md`
- **Plan for Parts 2–4:** `SERIES.md`

## How Part 1 was made

| Step | Tool | Output |
|---|---|---|
| 1. Character portraits (Maya, the boy) | ElevenLabs Flows, image model | `part1/images/ref_*.png` |
| 2. Person masks | `tools/segment.py` (U²-Net human-seg ONNX) | `part1/images/mask_*.png` |
| 3. Background plates + hidden boy composited into her street | `tools/prep.py` | `plate_*.png`, `maya_boyA.png`, `mayaflip_boyB.png` |
| 4. Voiceover with word timings | ElevenLabs eleven_v4, voice "Belle B" | `part1/audio/voiceover_take2.mp3`, `…_words.json` |
| 5. Rain and bus SFX | ElevenLabs sound effects | `part1/audio/sfx_*.mp3` |
| 6. Music | `tools/compose_music.py` → FluidSynth (FluidR3 GM) → hall reverb | `part1/audio/score_part1.mid` / `.wav` |
| 7. Whoosh, boom, swish, reverb IR | `tools/make_sfx.py` | `part1/audio/*.wav` |
| 8. Mix (ducking, −14 LUFS) | `tools/mix_part1.sh` | `part1/audio/mix_part1.wav` |
| 9. Picture: camera moves, parallax, rain, grade, captions, end card | `tools/engine.py` + `part1/edit.py` | `part1/UmbrellaGirl_Part1.mp4` |

The picture is made from AI photoreal stills, not AI video. The engine adds the movement:

- 2.5D parallax: the person moves separately from the background;
- handheld camera drift and whip pans;
- two layers of rendered rain, lit by the scene;
- bloom, colour grades, film grain;
- a bus that sweeps through the frame.

### Rebuild Part 1 (Linux)

Requirements:

```bash
pip install numpy opencv-python pillow onnxruntime mido
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core
```

Commands, run from `umbrella-girl/`. The first two steps are only needed if the derived images or wavs are missing.

```bash
# 1. derived images (needs u2net_human_seg.onnx from the rembg releases)
python3 tools/segment.py u2net_human_seg.onnx part1/images/ref_maya.png part1/images/mask_maya.png
python3 tools/segment.py u2net_human_seg.onnx part1/images/ref_boy.png  part1/images/mask_boy.png
python3 tools/prep.py part1/images

# 2. music + sfx
python3 tools/compose_music.py part1/audio/score_part1.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F part1/audio/score_part1_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 part1/audio/score_part1.mid
python3 tools/make_sfx.py part1/audio
# then add the hall reverb to the score (command below)

# 3. mix, render, mux
tools/mix_part1.sh
python3 tools/engine.py still part1/edit.py 41.0 /tmp/check.png     # preview one frame
python3 tools/engine.py video part1/edit.py part1/out/video_noaudio.mp4
ffmpeg -i part1/out/video_noaudio.mp4 -i part1/audio/mix_part1.wav -map 0:v -map 1:a \
    -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k \
    -movflags +faststart part1/UmbrellaGirl_Part1.mp4
```

Hall reverb on the score:

```bash
ffmpeg -i part1/audio/score_part1_dry.wav -i part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=60,lowpass=f=12000,atrim=0:62,afade=t=out:st=59.2:d=2.6[o]" \
 -map "[o]" -ar 44100 part1/audio/score_part1.wav
```

## Making Part 2 (and later parts)

1. **Write the script** from `SERIES.md`: about 150 words of voiceover, which is roughly 55 s.
2. **Images.** Generate the new stills in the same ElevenLabs flow, using `ref_maya.png` and `ref_boy.png` as reference images so the faces stay the same.
   - The free plan allows only a few images per day, so do this over a couple of days or on a paid plan.
   - The flow already has 11 Part 1 scene prompts (nodes **S01–S11**: empty stop, sunny bench, boy behind tree, the reveal over her shoulder, and so on) wired to the references. Run them any time for extra B-roll.
3. **Voiceover.** Use the same voice ("Belle B", eleven_v4) and ask for word timestamps. Save them as `partN/audio/voiceover_words.json` in the same `[word, start, end]` format.
4. **Edit.** Copy `part1/edit.py` to `partN/edit.py` and change three things:
   - the sources;
   - the shot list: times come from the word timings, cameras are `(centre_x, centre_y, crop_height)` in source pixels;
   - the end card.

   `tools/engine.py` doesn't change.
5. **Music.** Copy `tools/compose_music.py`, change the chord list and melody, and put the swell where the twist lands.
6. **Mix and render** as above.

### Real moving video (optional, paid plan)

On a paid ElevenLabs plan, any still can be connected to a video node (e.g. Kling or Seedance image-to-video) for 5–10 s clips with real motion. Examples: rain running down the glass, her hair moving, the bus pulling in. The flow is at https://elevenlabs.io/app/flows/eSIoUprMzmexsygUDrxl.

To use the clips, drop them into the edit in place of the stills. The captions, music and mix pipeline stay the same.
