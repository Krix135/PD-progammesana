# The Matchmaker Dog 🐶: a one-video YouTube Short

- **The video:** `MatchmakerDog.mp4` (1080×1920, 30 fps, 80.5 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Every day at five o'clock Penny's dog Waffles vanishes, and every day she finds him next door, in the cute neighbor's yard. Day one, she says sorry. Day two, she says sorry again. By day nine there's a coffee waiting. She fixes the fence, she fills in the holes, and Waffles *still* gets out. And every time, there's a red ball by her gate. *They don't own a red ball.*

On day forty-seven she hides in the bushes. The neighbor's dog, Olive, walks up to the gate, drops a red ball and barks twice, and Waffles runs straight after her. Then a whisper: *"Good girl, Olive."* The first time was an accident. **The other forty-six, he trained her: "To invite him over. So you'd have to come and get him."** She should be angry. But she has to admit something too: **that gate has a lock, and she stopped using it on day three.**

There's no fence anymore. But last night, at five o'clock, Olive brought her the red ball. **There was a ring tied to it.**

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`) and the films after it, most recently *The Playlist* (`../the-playlist`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.
- **The first dogs in the series.** Waffles and Olive are drawn from the side (standing, trotting, galloping, play-bowing), from the front and, for Waffles, from behind.
- **The music gives it away.** Olive barks twice, and the score has a two-note figure in the same rhythm. It rings whenever the red ball turns up. It's also the first two notes of Waffles's tune.

| Step | Tool | Output |
|---|---|---|
| 1. The dogs, Penny and Jonah, the two gardens with the fence and its gate, the bush, the lock, his plan, the party | `tools/toon_dogs.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 35 shots, the day chips, the hook text, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), two voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_dog.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_dog.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_dog.py` | `audio/mix.wav` |

`tools/toon_dogs.py` draws:

- **Waffles:** golden, short legs, one ear up and one ear down, a waffle on his tag. **Olive:** black and white, one ear up, an olive on her tag.
- **Penny:** honey-blonde hair, freckles, a green spotted bandana, overalls. **Jonah:** short coils, a neat beard and, from the second day on, a treat pouch.
- **The gardens:** one set seen from both sides. From her side, his blue house is behind the fence; from his side, her yellow house. The gate opens, the lock can be locked or hanging open, and the whole fence can sink into the ground.
- **The close-ups:** the grass by the gate, the open lock with its cobweb and spider, the red ball with and without the ring, and a page of his dog training book with THE PLAN on it.
- **The party:** both houses, fairy lights, no fence, two dogs in bow ties.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `matchmaker-dog/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:../blinking-lights/tools:../last-train/tools:../class-photos/tools:../broken-cookies/tools:../the-playlist/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_dog.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:80.54[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_dog.py audio/sfx
python3 tools/mix_dog.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.8 2.2 3.4 6.6 8.8 11 12.5 14 16.4 18.3 20.8 22.3 24.9 28 29.6 33 36.2 38.7 40.6 42 44 46.1 47.3 48.2 50.8 52 53.4 56.6 58.6 60 62.6 64.2 66 67.9 71.8 74.2 75.6 79   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart MatchmakerDog.mp4
```

`tools/toon_dogs.py` uses drawings from the earlier films, which is why all their `tools` folders are on the path. The lettering uses the Inter fonts installed by `fonts-inter`.

The score borrows the helpers of `../class-photos/tools/compose_photos.py` and `../rival/tools/compose_rival.py`.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom.
- *The Secret Santa:* the stamp, the sparkle and the slip. *The Lost Ring:* the glint and the clink.
- *The Snow Heart:* the zoom, the mug and the squeak. *The Playlist:* the clock tick.
- *The Time Capsule:* the breeze, the leaves and the creak. *The Last Train:* the summer afternoon.
- *The Rival:* the hall and the cheer. *The Blinking Lights:* the quiet room.

**A note on the master.** A limiter on the voice, then a soft ceiling at 0.78, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures @@LUFS@@ LUFS with a @@TP@@ dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB, and the music ducks a further 4–13 dB under every section. Measured in the 300–4000 Hz band, the median word of the voiceover is 18.5 dB above everything else, and no word is less than 5.3 dB above it.
