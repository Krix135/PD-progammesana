# The Crosswords ✏️: a one-video YouTube Short

- **The video:** `Crosswords.mp4` (1080×1920, 30 fps, 83.8 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Every morning, for forty-six years, Arthur does the newspaper crossword. And every morning he looks up and says: *"Sweetheart? I'm stuck on the last one."* So Nell sits down and finishes it.

His last autumn, he's always at his desk. *"Just writing letters."* Then comes winter, and an empty chair. She still makes two cups of tea.

Until she opens his desk. There's a box in it: **For Nell. One a day.** Three hundred and sixty-five crosswords, all by hand, and in every one the answers are a message to her. *Good. Morning. Gorgeous.* He tells her to take her umbrella, to eat the cake, to wear the red dress. For a whole year, she has breakfast with her husband.

Then, the last one. **Never. Stuck. Sweetheart.** And on the back: *"I just wanted you to sit with me."*

This morning, Nell does the whole crossword. Except for one word. *"Poppy? I'm stuck on the last one."*

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`) and the films after it, most recently *The Two Coffees* (`../two-coffees`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.
- **Every crossword works.** The film has ten puzzles, and `python3 tools/toon_crosswords.py` checks them: every crossing agrees, there are no stray letters, and Arthur's messages read in the order of the numbers. (The wide shots of all 365 reuse the five from the story.)
- **The music is a tune for two.** Arthur (a cello) plays all of it except the last note. Nell (a celesta) plays the last note.

| Step | Tool | Output |
|---|---|---|
| 1. Arthur, Nell and Poppy, the kitchen, the study, the puzzles | `tools/toon_crosswords.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 37 shots, the year and day chips, the hook text, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), three voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_crosswords.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_crosswords.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_crosswords.py` | `audio/mix.wav` |

`tools/toon_crosswords.py` draws:

- **Arthur:** round gold glasses, a white moustache, a green cardigan with two pens in the pocket. **Nell:** a silver bun, pearl earrings, a purple cardigan; and a red dress. Both also as they were in 1979 and 2001. **Poppy,** their granddaughter: ginger pigtails and freckles.
- **The puzzles:** ten grids, the newspaper, Arthur's handwritten cards, a hand that writes them letter by letter, and three torn-out clippings.
- **The kitchen** in 1979, in 2001 and today, with the garden outside in every season; **his study,** with the desk and its drawer; **the street** in the rain.
- **The props:** his mug (A) and hers (N), from the side and from above; the box; the chair with his cardigan on it; the birthday cake; the umbrella.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `crosswords/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:../blinking-lights/tools:../last-train/tools:../class-photos/tools:../broken-cookies/tools:../the-playlist/tools:../matchmaker-dog/tools:../two-coffees/tools:tools
# check the puzzles
python3 tools/toon_crosswords.py
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_crosswords.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:83.77[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_crosswords.py audio/sfx
python3 tools/mix_crosswords.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0 1.6 2.6 4 5 6.3 7.5 8.4 10.5 12.4 13.9 16.6 19.2 21.5 24 26.1 27.8 29.5 31.6 33.6 35.7 38.1 39.9 41.5 44.4 46.6 47.9 49.2 50.5 51.7 53.2 54.6 56.4 57.8 60.4 62.6 66 68.7 70.4 72.4 74.2 76.5 79.1 82.7   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart Crosswords.mp4
```

`tools/toon_crosswords.py` uses drawings from the earlier films, which is why all their `tools` folders are on the path. The lettering uses the Inter fonts installed by `fonts-inter`.

The score borrows the helpers of `../class-photos/tools/compose_photos.py` and `../rival/tools/compose_rival.py`.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 3's umbrella opening and the rain on it.
- *The Secret Santa:* the stamp, the sparkle and the drawer. *The Lost Ring:* the glint. *The Snow Heart:* the mug.
- *The Library Book:* the page and the riffle. *The Wrong Number:* the pop. *The First Date:* the ticking watch.
- *The Last Train:* the summer morning. *The Time Capsule:* the winter wind. *The Blinking Lights:* the quiet room. *The Rival:* the cheer.

**A note on the master.** A limiter on the voice, then a soft ceiling at 0.78, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures @LUFS@ LUFS with a @TP@ dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB, and the music ducks a further 4–6 dB under every section. Measured in the 300–4000 Hz band, the median word of the voiceover is 18.5 dB above everything else, and no word is less than 6 dB above it.
