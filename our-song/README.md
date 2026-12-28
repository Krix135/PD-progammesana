# Our Song 💃: a one-video YouTube Short

- **The video:** `OurSong.mp4` (1080×1920, 30 fps, 85.8 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

It started small. His keys. His glasses. Then, what day it was. And one morning Ray looks at his wife of fifty-eight years, so politely: *"I'm sorry. Have we met?"*

So Joan puts labels on everything. Cup. Door. Me. Every morning he learns her name. *"Joan. What a pretty name."* And every night, it's gone.

Then their grandson Finn finds an old record in the attic: their wedding song, 1967. He puts the needle down. And Ray's foot starts to tap.

*"May I have this dance?"* He doesn't miss a single step. She does; she steps on his toes. And he laughs, just like he did in 1967: ***"You're leading again, Joan."***

And she isn't wearing her label.

Then the song ends. *"Thank you, miss. Have we met?"* **"Not yet. Finn? Play it again."**

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`) and the films after it, most recently *The Crosswords* (`../crosswords`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.
- **The dance is on the beat.** One beat of the waltz is 0.52 s. *"One. Two. Three."* is spoken on it, his foot taps on it, and every shoe in the dance lands on it (`waltz()` in `tools/toon_song.py`, `beat()` in `toon_edit.py`).
- **The song is original.** It's one waltz in F, written for this film. While he forgets, a piano plays it with notes missing. When the needle goes down, it's all there.

| Step | Tool | Output |
|---|---|---|
| 1. Ray, Joan and Finn, the dance, the rooms, the props | `tools/toon_song.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 47 shots, the hook text, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), three voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_song.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_song.py` | `audio/sfx/*.wav` |
| 7. Mix (the record's sound, ambience, ducking, −14 LUFS) | `tools/mix_song.py` | `audio/mix.wav` |

`tools/toon_song.py` draws:

- **Ray:** white hair combed back, a navy cardigan, tartan slippers. **Joan:** a silver bob, a coral dress with a white collar, pearl earrings, and a label. Both also on their wedding day in 1967. **Finn,** their grandson: curls and a yellow jumper.
- **The dance:** the two of them in hold with real waltz steps, a half turn and a twirl; and only their shoes, close up.
- **The living room** by day, in the evening, and with the lights of 1967 in it; **the hall** in 1967.
- **The props:** the record and its player, the labels, the fridge, the calendar, the box from the attic, and a broom in a hat.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `our-song/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:../blinking-lights/tools:../last-train/tools:../class-photos/tools:../broken-cookies/tools:../the-playlist/tools:../matchmaker-dog/tools:../two-coffees/tools:../crosswords/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_song.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:85.80[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_song.py audio/sfx
python3 tools/mix_song.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.05 1.4 2.4 3.4 5.2 6.2 7.3 8.7 11 14 15.9 17.8 18.9 20.5 22.5 24.3 25.6 29.2 31.1 34.5 35.9 37.2 39.8 42.8 46.6 49.9 51.5 54.3 57.4 60.1 61.3 62.9 65.7 68.8 71 73.4 75.8 77 79.8 84.7   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart OurSong.mp4
```

`tools/toon_song.py` uses drawings from the earlier films, which is why all their `tools` folders are on the path. The kitchen of 1967 is the one from *The Crosswords*. The lettering uses the Inter fonts installed by `fonts-inter`.

The score borrows the helpers of `../class-photos/tools/compose_photos.py` and `../rival/tools/compose_rival.py`.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom. *The Secret Santa:* the stamp, the sparkle and the drawer.
- *The Lost Ring:* the glint. *The Library Book:* the page. *The Wrong Number:* the pop. *The Crosswords:* the flick. *The First Date:* the ticking watch.
- *The Last Train:* the summer morning. *The Blinking Lights:* the quiet room. *The Rival:* the cheer.

**A note on the master.** A limiter on the voice, then a soft ceiling at 0.78, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures −14.0 LUFS, −1.7 dBTP.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB, and the music ducks a further 4–10 dB. Measured in the 300–4000 Hz band, the median word of the voiceover is 17 dB above everything else, and no word is less than 6 dB above it.
