# The Lost Ring 💍: a one-video YouTube Short

- **The video:** `LostRing.mp4` (1080×1920, 30 fps, 106.4 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

An old man searches the same beach every morning with a metal detector, and the teenagers on the promenade laugh at him. One morning one of them asks him what he's looking for: the ring his wife lost in the waves on their honeymoon, forty years ago. Then a storm strips the beach down to the old sand, and his detector starts to sing…

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`) and *The First Date* (`../first-date`), and is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The beach, the sea wall, the promenade and the people | `tools/toon_ring.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 60 shots, the hook text, the DAY counter, the red DAY #14,732, and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card; `set="custom"` hands drawing to `tools/toon_ring.py` | – |
| 4. Voiceover with word timings | Kokoro (free, local): `af_heart` for the narrator, `am_michael` for Walter, `af_bella` for Annie and `am_puck` for the teenager, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_ring.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_ring.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_ring.py` | `audio/mix.wav` |

`tools/toon_ring.py` draws:

- **The beach, looking out to sea:**
  - the headland and its red-and-white lighthouse (with a turning beam at night), the sea with its swell and sun glitter, breaking waves and swash, wet and dry sand, a wooden groyne, gulls;
  - dawn, morning, summer, golden-hour, grey, rain, winter (snow on the sand) and storm light;
  - the storm at night (huge breakers, rain, lightning) and the morning after it, with the beach scoured to dark old sand, wrack and driftwood;
  - 1986: striped umbrellas, towels and swimmers waist-deep in the waves.
- **The sea wall**, seen from the promenade over the coping, with the beach below; **the promenade**, seen from the sand: pastel houses, lamp posts, the railing, the stone wall with its lifebuoy.
- **Walter at 80:** a waxed jacket over a cable-knit jumper, a flat cap, a white beard, headphones; standing, walking and kneeling; arm poses for sweeping the detector, digging, a hand on his heart and waving; the ring on a chain on his chest; tears; and from behind (walking, standing, sitting on the wall).
- **His metal detector** (shaft, armrest, control box, coil) and sand scoop.
- **The young:** the narrator and her two friends at the railing (hoodies, a backwards cap, a phone; laughing, pointing, filming, quiet), the narrator from behind on the wall; Annie and young Walter in 1986.
- **Annie at 60-something** from behind on the wall (white curls, red cardigan), her thermos and the two enamel mugs (her red one, his blue one), and the flowers.
- **The close-ups:**
  - the coil sweeping over dry sand and over the old sand (pebbles, broken shells);
  - the detector's meter: a needle and a row of LEDs that climb to the red;
  - finds in his open palm (a rusty bottle cap, coins, car keys) and his bucket of forty years of them;
  - two old hands digging, sand flying; the ring in the sand, brushed clear;
  - the ring held up against the rising sun; the engraving inside the band ("W & A · Forever") turning into view;
  - her ring at his finger beside his own, then sliding down a chain between his hands;
  - 1986: her hand in the surf as the ring slips off and sinks;
  - the mugs on the sea wall's coping, steaming, and then just hers, cold, with flowers;
  - the sky after the storm, with gulls.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `lost-ring/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_ring.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:106.41[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_ring.py audio/sfx
python3 tools/mix_ring.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 3 10 34 38 62 70 76 80 89 103   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart LostRing.mp4
```

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's thunder, rain, whoosh, swish and boom, and Part 2's riser.
- *The Paper Planes:* the wind.

**A note on the master.** The narrator's voice has sharp peaks, so `mix_ring.py` puts a limiter on it before anything else. The soft ceiling is a little lower than in *The First Date* (0.62 rather than 0.70), so that the true peak stays under −2 dBTP. That keeps ffmpeg's loudnorm in its linear mode, which only changes the gain and leaves the quiet moments quiet.
