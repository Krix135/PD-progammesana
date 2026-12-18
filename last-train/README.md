# The Last Train on New Year's Eve 🚉: a one-video YouTube Short

- **The video:** `LastTrain.mp4` (1080×1920, 30 fps, 78.1 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

It's December 31st, 23:41. Lena runs down the stairs to Platform 4 just in time to watch the last train leave. So does a stranger: he skids in behind her with a paper bag of clementines. Two strangers, one empty platform, nineteen minutes to midnight. Her phone is dead. *"Want one? I bought way too many."*

On the bench they talk about everything: their worst year, what they'd wish for. They never say their names. At 23:59 they count down with the station clock (three, two, one) and the whole city lights up. *"Happy New Year, stranger."* Then the night buses come. His goes north and hers goes south, and neither of them asks for a number, because asking would break the spell.

All year she thinks about the stranger from Platform 4: every clementine, every empty platform. **One year later, at 23:59,** she runs down the same stairs. The platform is empty… then someone comes running down behind her, out of breath, holding a bag of clementines. *"I didn't think you'd remember."* *"I didn't think you would either."* Three, two, one. This time she asks his name first. *"It's Theo."* This year they both missed the last train. On purpose.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`), *The Night Shift Notes* (`../night-shift`), *The Rival* (`../rival`), *The Red Thread* (`../red-thread`), *Grandpa's Library Book* (`../library-book`), *The Time Capsule* (`../time-capsule`), *The Wrong Number* (`../wrong-number`), *The Secret Santa* (`../secret-santa`) and *The Blinking Lights* (`../blinking-lights`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.
- **The story's clock is real.** A digital chip at the top of the screen keeps the story's time: DEC 31 23:41, then 23:59, then the countdown seconds :57, :58, :59, and JAN 1 00:00 on the first firework. The station clock on the platform always agrees with it. In year two the clock comes back at 23:59 and counts down again.
- **Every firework is heard where it is seen.** The mix reads the same list of shells the picture draws. Each one gets a boom sized by its radius and panned by its position, the crackle shells crackle, and some rockets whistle up first.

| Step | Tool | Output |
|---|---|---|
| 1. Platform 4 (night and summer), the bench close-ups, the street under the arches, the night buses, the bus window, the inserts, the fireworks, the people | `tools/toon_train.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 40 shots, the story clock, the hook text, the name tags, the stamps, the countdowns and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), two voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_train.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_train.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, the fireworks from the picture's shells, ducking, −14 LUFS) | `tools/mix_train.py` | `audio/mix.wav` |

`tools/toon_train.py` draws:

- **The people.** Each one is a full-length figure who can stand, sit on the bench, run, talk, blush and hold a prop. Both have a back view, for the bench from behind.
  - Lena, 27, straight from a party: dark wavy hair with a deep side parting and a gold clip, gold hoops, a long black coat over a gold sequin top that sparkles, and a gold chain. In summer, a denim jacket.
  - Theo, 28: messy sandy hair, big round glasses (they fog up), a pink nose from the cold, a forest-green duffle coat with toggles and a hood, an oatmeal jumper, and a mustard-and-navy striped scarf.
  - Their arm poses include carrying the bag of clementines, offering one, peeling one, holding a dead phone, reaching out a hand, running, and cheering with both arms up.
- **Platform 4**, an elevated outdoor platform at night:
  - the city skyline across the tracks, with a TV mast and its red light;
  - the canopy with icicles and lamps, the columns, snow on the floor, lamp pools, and the light the fireworks throw;
  - the station clock, the amber departure board (DEPARTED blinks red), the PLATFORM 4 sign, the bench, a bin and a vending machine;
  - the stairs down from the footbridge, with a tiled stairwell and a red EXIT sign;
  - the last train (from *The Umbrella Girl*), leaving with motion blur;
  - and the same platform on a summer afternoon.
- **The bench close-ups:** the reverse angle onto the bench, the platform out of focus behind them, the fireworks lighting their faces, their breath in the cold.
- **The street:** the bus stop under the brick railway arches (CENTRAL · PLATFORM 4), lit shops, a lamp post, and the two night buses, N12 NORTH and S9 SOUTH, with snow on the roof and a passenger at the window. The bus is the one from *The Last Bus*, mirrored for the southbound one.
- **The bus window:** Lena through the window of the southbound bus, the city's lights sliding past.
- **The fireworks:** rockets with sparks, then peonies, willows, rings, palms and crackle. There is a midnight volley of a dozen shells over the whole skyline, and each burst lights the scene in its colour.
- **The props:**
  - the paper bag (FRESH FRUIT) and the clementines: whole, peeled, and in segments, with a peel spiral;
  - her phone at 0%, its battery blinking red;
  - the calendar, which flips from January to December;
  - her ticket stub (CENTRAL → HARBOUR, 31 DEC, 23:40, PLATFORM 4);
  - a shop's crate of CLEMENTINES £2;
  - name tags ("NAME: ???", then THEO).

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `last-train/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:../blinking-lights/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_train.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:78.14[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_train.py audio/sfx
python3 tools/mix_train.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 1 3 5 7.4 9 11 13 16.4 18 20 22 24 25.5 28 30.8 31.7 32.6 34 35.6 37.2 38.5 39.6 42 46 48 49.4 51.5 53.6 55.4 57.5 60 62.3 64 65.3 66.2 67.1 68.7 70.5 72.3 76   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart LastTrain.mp4
```

`tools/toon_train.py` uses drawings from the earlier films. That is why all their `tools` folders are on the path. It borrows:

- the faces, hair, hands, arms and legs;
- the table-top rig and bokeh of *The Secret Santa*;
- the train of *The Umbrella Girl* (`toon_station.py`) and the night bus of *The Last Bus*;
- the snowfall, the glasses and the grades.

The score borrows the helpers of `../rival/tools/compose_rival.py` and `../secret-santa/tools/compose_santa.py`. The sound effects borrow the synth helpers of `../library-book/tools/make_sfx_book.py`.

**Fonts.** The board and the clock chip use the monospace font of *The Secret Santa*. The emoji are Noto Color Emoji, a system font (see the requirements above).

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:*
  - Part 1's whoosh, swish and boom;
  - Part 2's riser and heartbeat;
  - Part 4's station-clock minute hand, train door chime, doors closing, departing train and running footsteps.
- *The Lost Ring:* the glint.
- *The Secret Santa:* the snowy street at night, the sparkle, the card flip (the calendar's pages) and the stamp.
- *The Blinking Lights:* her room at night.
- *The Rival:* the crowd cheering (here far off, filtered, with an echo off the city).
- *The Red Thread:* running out of breath.

**A note on the master.** The loudness pass is the same as in the last few films. There is a limiter on the voice first, then a soft ceiling at 0.62, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures −14.0 LUFS with a −2.4 dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB. The music also ducks a further 4–10 dB under every section, and deepest under these lines:

- *"…the last train leave."* and *"I ran down the same stairs."*;
- *"And the whole city lit up."* and *"This time, I asked his name first."* The midnight hit's attack gets through, then everything steps back for the words. The voice is also 2 dB hotter over both midnights.
- Theo's lines: *"Want one?…"*, *"Happy New Year, stranger."*, *"I didn't think you'd remember."* and *"It's Theo."*

Measured in the 300–4000 Hz band, the median word of the voiceover is 14.9 dB above everything else. The few words within a few dB are these:

- *"we"* (27.8 s) in *"fifty-nine, we counted"*: Kokoro runs it into *"fifty-nine"*, so its time slot is almost silent;
- *"clementines."* (60.5 s): it lands on the warm swell when he arrives with the bag;
- *"train."* (73.0 s): the theme climbing home into *"On purpose."*
