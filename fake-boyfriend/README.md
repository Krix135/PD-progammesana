# The Fake Boyfriend 🙈: a one-video YouTube Short

- **The video:** `FakeBoyfriend.mp4` (1080×1920, 30 fps, 84.6 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Tess is waiting in a café for her first blind date. All she knows is his name, Wes, and that he'll bring a sunflower. Two o'clock: no sunflower. Two thirty: no sunflower. Then a pushy guy sits down, and he won't take no for an answer. Twice.

So she walks to the next table and grabs the first guy she sees. *"Sorry I'm late, babe!"*

He drops his spoon. His ears go red. And then: *"Hi… honey. I got your usual."*

It really is her usual. He's very good at this. The pushy guy leaves, and she asks what she owes him. ***"Nothing, Tess."***

She never told him her name. And under his chair, there's a sunflower.

*"I've been trying to say hi for forty minutes."*

Three years later, everyone is waiting for her in a garden. **"Sorry I'm late, babe!" "I got your usual."**

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`) and the films after it, most recently *Our Song* (`../our-song`). It is built on their renderer, faces and hands, and it takes place in the café of *The Two Coffees* (`../two-coffees`).

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.
- **The twist is in the picture from 0:12.** The man behind the upside-down menu is Wes, in every wide shot of her waiting.
- **The music keeps the secret too.** The tune is original, eight bars in G. On *"I never told him my name"* it stops one note short of its end. The missing note is the sunflower.

| Step | Tool | Output |
|---|---|---|
| 1. Tess, Wes and the pushy guy, the props, the garden | `tools/toon_fake.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 42 shots, the hook text, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), three voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_fake.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_fake.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience, ducking, −14 LUFS) | `tools/mix_fake.py` | `audio/mix.wav` |

`tools/toon_fake.py` draws:

- **Tess:** a curly puff, a yellow hairband, gold hoops and a violet polka-dot dress. **Wes:** round glasses, a rust cardigan, and ears that go red. **The pushy guy:** a popped pink collar, a gold chain, and sunglasses on his head. Tess and Wes also on their wedding day.
- **The props:** the sunflower, the upside-down menu, the napkin, the phone, the spoon, two sugars, the to-go cups and a pair of yellow sneakers.
- **The garden** with an arch of sunflowers.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `fake-boyfriend/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:../blinking-lights/tools:../last-train/tools:../class-photos/tools:../broken-cookies/tools:../the-playlist/tools:../matchmaker-dog/tools:../two-coffees/tools:../crosswords/tools:../our-song/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_fake.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:84.60[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_fake.py audio/sfx
python3 tools/mix_fake.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.05 2.5 4.6 6.8 10.4 12.2 14.4 16.6 20.5 22.4 24.4 26.4 27.8 29.3 31.2 32.5 35.3 36.9 39.1 40.6 42.6 45.9 48.8 49.5 52 53.4 56.3 58 59.6 60.6 62.2 63.1 66.2 69.3 72.2 74.4 76.3 77.1 78.9 80.4 83.6   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart FakeBoyfriend.mp4
```

`tools/toon_fake.py` uses drawings from the earlier films, which is why all their `tools` folders are on the path. The café, and Frank and Dot in it, are from *The Two Coffees*. The lettering uses the Inter fonts installed by `fonts-inter`.

The score borrows the helpers of `../class-photos/tools/compose_photos.py` and `../rival/tools/compose_rival.py`.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom. *The Secret Santa:* the stamp and the sparkle.
- *The Two Coffees:* the café murmur, the saucers and the sliding cup. *Our Song:* the footsteps. *The Wrong Number:* the message and the pop.
- *The Lost Ring:* the glint. *The First Date:* the ticking watch. *The Library Book:* the pencil. *The Crosswords:* the flick. *The Blinking Lights:* the door.
- *The Last Train:* the summer garden. *The Rival:* the cheer.

**A note on the master.** A limiter on the voice, then a soft ceiling at 0.78, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures −14.0 LUFS, @TP@ dBTP.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB, and the music ducks a further 5–8.5 dB. Measured in the 300–4000 Hz band, the median word of the voiceover is 15 dB above everything else.
