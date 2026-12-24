# The Playlist 🎵: a one-video YouTube Short

- **The video:** `ThePlaylist.mp4` (1080×1920, 30 fps, 80.8 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

On the first of April, one new song turns up in Cleo's playlist. *Added by guest.* The next day there's another, and another: one song every single school day, always at 7:59. It isn't her best friend (*"I only listen to podcasts"*). It isn't her little brother (*"You have a playlist?"*). The worst part is that the songs are really good.

On the last day of April the new song has no name, just a question mark. So she scrolls back up to the first song and reads only the first letters. ***WILL YOU GO TO PROM? WITH ME?*** But who? Nobody signed it. Then she reads the first word again: **WILL**. The quiet boy from history signed it with the first four songs, and three of the others are directions: *Two Rows Behind. Over Your Shoulder. If You Turn Around.* She turns around. *"Hi."* **She doesn't say a word. She adds three songs of her own: Y, E, S.**

## The 25 songs

All the titles and artists were invented for this film, and so was the music app.

| | Song | | Song | | Song |
|---|---|---|---|---|---|
| **W** | Window Seat | **T** | Two Rows Behind | **H** | Hello, Finally |
| **I** | Ink on Your Sleeve | **O** | Out of Tune | **M** | Middle of the Dance Floor |
| **L** | Late Bus Home | **P** | Paper Airplane Club | **E** | Every Slow Song |
| **L** | Loud in the Library | **R** | Rooftop Bicycles | **?** | ? |
| **Y** | Yellow Raincoat Girl | **O** | Over Your Shoulder | | *and her answer:* |
| **O** | Orange Peel Moon | **M** | Mostly Shy | **Y** | You Could've Just Asked |
| **U** | Umbrella for Two | **W** | Waiting by the Gym | **E** | Everyone's Looking |
| **G** | Good Morning, Stranger | **I** | If You Turn Around | **S** | Save Me a Dance |
| **O** | Only on Tuesdays | **T** | Third Time Lucky | | |

"Will you go to prom?" is only 15 letters, too few for a month of songs. April 2026 has 22 weekdays, and "will you go to prom with me" plus a question mark is exactly 22. The code checks the spelling every time it runs (an `assert` in `tools/toon_playlist.py`).

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`) and the films after it, most recently *The Class Photos* (`../class-photos`) and *The Broken Cookies* (`../broken-cookies`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.
- **The list is real.** The phone draws the same `SONGS` list in every shot, with each song's date and cover, so the message can be read off the screen at any point in the film.
- **The letters really leave the list.** Each big letter starts its flight at the row it comes from.
- **The music carries the message too.** Every song owns one note, which rings whenever that song lands. When the first letters are read in order, the notes are heard in order for the first time, and they are a tune. Her three songs finish it.

| Step | Tool | Output |
|---|---|---|
| 1. Cleo, Will and Dee, the playlist app with its 25 covers, the history room in three depths, the lockers, the kitchen, the bus stop, the prom, the seating map | `tools/toon_playlist.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 26 shots, the day chips, the hook text, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), four voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_playlist.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_playlist.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_playlist.py` | `audio/mix.wav` |

`tools/toon_playlist.py` draws:

- **Cleo:** long braids with gold beads, mint headphones, a different top for each day, and a yellow raincoat. **Will:** sandy hair with a cowlick, round glasses, freckles, red headphones round his neck. **Dee:** a teal hijab. **Max** is the child from *The Class Photos*, with Cleo's skin tone.
- **The app:** a scrolling list where every row can arrive, glow or go dim, and every first letter can light up or hide behind a "?" block.
- **The history room,** seen from the front in three layers (back wall, Will's row, Cleo). The focus can move from her to him.
- **The other sets:** the lockers, a kitchen with a bowl of cereal, a bus shelter in the rain, the prom with its disco ball, and the seating map for the three directions.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `the-playlist/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:../blinking-lights/tools:../last-train/tools:../class-photos/tools:../broken-cookies/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_playlist.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:80.77[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_playlist.py audio/sfx
python3 tools/mix_playlist.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.8 3.8 5.2 7 9 11 13 15 16.2 17.4 19.4 21.4 24.4 26 27.4 29.8 32 33.6 35.6 37.6 40.4 42.5 44.9 46 48 50 52.4 55.4 57.4 59.2 63 64.4 66 67.2 68.5 71 74.4 75.1 76 79   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart ThePlaylist.mp4
```

`tools/toon_playlist.py` uses drawings from the earlier films, which is why all their `tools` folders are on the path. The lettering uses the Inter fonts installed by `fonts-inter`.

The score borrows the helpers of `../class-photos/tools/compose_photos.py` and `../rival/tools/compose_rival.py`.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 2's riser.
- *The Secret Santa:* the stamp, the sparkle and the slip. *The Lost Ring:* the glint.
- *The Wrong Number:* the buzz, the typing and the pop. *The Snow Heart:* the zoom and the mug.
- *The Rival:* the classroom, the hall, the books and the cheer. *The Last Bus:* the wet footsteps.
- *The Broken Cookies:* the rain. *The Blinking Lights:* the quiet room.

**A note on the master.** The loudness pass is the same as in the last few films: a limiter on the voice, then a soft ceiling at 0.62, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures −14.1 LUFS with a −3.2 dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB, and the music ducks a further 4–11 dB under every section. Measured in the 300–4000 Hz band, the median word of the voiceover is 18.2 dB above everything else, and no word is less than 2.4 dB above it. The closest is *"one"* in *"there was another one"*, which the second song's ping lands on.
