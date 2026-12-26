# The Two Coffees ☕: a one-video YouTube Short

- **The video:** `TwoCoffees.mp4` (1080×1920, 30 fps, 82.0 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Every morning at a quarter past eight an old man comes into the Copper Spoon. Same suit, same table, two coffees. One for him, and one for nobody. Nico, the young barista, figures he's lost his wife, so he stops charging him for the second cup and draws a little heart on it. And every morning the old man says the same thing: *"Wish me luck."* Then the rush comes, and Nico never sees the rest.

Until he clears the table. There's only one cup on it. **The other one is on the next table, with lipstick on it.** So the next morning he watches. The old man fixes his tie, picks up the second coffee and walks over to the old lady by the window. *"Excuse me. Is this seat taken?"* *"That depends. Who's asking?"*

*"You should marry her!"* Nico whispers. **"I did. Fifty-five years ago."** They leave the house five minutes apart, and every morning he asks her out again. *"Her saying yes was the best moment of my life. Why would I only do it once?"*

The next morning, Nico makes two coffees. **"Wish me luck."**

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`) and the films after it, most recently *The Matchmaker Dog* (`../matchmaker-dog`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage. The "photo" on the café wall is drawn too.
- **The same picture twice.** Nico asks Elena in exactly the framing Frank asks Dot, and the lines are the same, word for word.
- **The music holds back one note.** The café waltz stops one note short of home every time, until *"I did."*

| Step | Tool | Output |
|---|---|---|
| 1. Frank, Dot, Nico and Elena, the café, the cups | `tools/toon_coffee.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 40 shots, the time chips, the hook text, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), four voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_coffee.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_coffee.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_coffee.py` | `audio/mix.wav` |

`tools/toon_coffee.py` draws:

- **Frank:** brown suit, red tie with white dots, round glasses, a hat with a red band, a gold ring. **Dot:** white curls, pearl earrings, red lipstick, a red scarf with white dots. Both also as they were in 1971.
- **Nico:** a mop of curls, a pencil behind the ear, a blue apron with a copper spoon in it. **Elena:** a black bob, a yellow beret, a sketchbook. And the morning rush, from behind.
- **The Copper Spoon:** the room (the big window with the name on it, the clock, the photo, the door) in the morning, in the rain, at night and in 1971; and the bar with its menu, its shelves of cups and the coffee machine.
- **The props:** cups from the side and from above, with foam, hearts, steam and lipstick; the till receipt; the tray.
- **Their house,** with the front path, for *"five minutes apart"*.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `two-coffees/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:../blinking-lights/tools:../last-train/tools:../class-photos/tools:../broken-cookies/tools:../the-playlist/tools:../matchmaker-dog/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_coffee.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:82.04[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_coffee.py audio/sfx
python3 tools/mix_coffee.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.5 1.7 3 3.9 5.1 7.2 8.5 9.8 12.4 14.4 16.3 18.4 21.4 24.6 25.8 28.8 30.9 32 33.8 36.6 39 42 45 46 46.9 48.4 51.2 52.9 54.8 55.8 58.4 60.2 64.4 67.3 69 71.6 72.9 75.2 77.2 80.5   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart TwoCoffees.mp4
```

`tools/toon_coffee.py` uses drawings from the earlier films, which is why all their `tools` folders are on the path. The lettering uses the Inter fonts installed by `fonts-inter`.

The score borrows the helpers of `../class-photos/tools/compose_photos.py` and `../rival/tools/compose_rival.py`.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 4's door chime.
- *The Secret Santa:* the stamp, the sparkle, the slip, the printer and the pen. *The Lost Ring:* the glint and the footstep.
- *The Snow Heart:* the zoom. *The Playlist:* the clock tick. *The Wrong Number:* the pop.
- *The Last Train:* the summer morning. *The Rival:* the cheer. *The Blinking Lights:* the quiet room.

**A note on the master.** A limiter on the voice, then a soft ceiling at 0.78, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures −14.0 LUFS with a −1.7 dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB, and the music ducks a further 4–15 dB under every section. Measured in the 300–4000 Hz band, the median word of the voiceover is 18.5 dB above everything else, and no word is less than 6 dB above it.
