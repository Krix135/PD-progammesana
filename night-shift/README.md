# The Night Shift Notes 🌙: a one-video YouTube Short

- **The video:** `NightShiftNotes.mp4` (1080×1920, 30 fps, 81.6 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Mia is a day nurse and Theo is a night nurse. For a whole year they share locker 117 but never meet: every morning he leaves twenty minutes before she arrives. So they leave each other notes and snacks: his coffee, still warm; her clementines with little faces; and after her worst shift, *"I'm proud of you."* After 364 notes there is only one left in the locker: *"Look up."* He is standing right there with two coffees and a DAY SHIFT sticker on his badge. He swapped to her shift just to meet her.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`) and *The Last Bus* (`../last-bus`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The locker room, the locker inside and out, the ward, the hospital, the kitchen, the notes and the two nurses | `tools/toon_night.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 40 shots, the hook text, the NOTE # counter, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card; `set="custom"` hands drawing to `tools/toon_night.py` | – |
| 4. Voiceover with word timings | Kokoro (free, local): `af_heart` for Mia and a blend of `am_michael` and `am_puck` for Theo, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_night.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_night.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_night.py` | `audio/mix.wav` |

`tools/toon_night.py` draws:

- **The staff locker room:**
  - a row of tall steel lockers with vents, number plates and name cards; locker 117 has a little sun and moon on its card, and stickers;
  - the door opening in perspective to show the inside: two shelves with masking-tape labels (DAY on top, NIGHT below), a rail with a lanyard, spare trainers, and a warm glow on whichever shelf the story is about;
  - what's on the shelves: mugs, hand cream, a thermos, a beanie, sticky notes, paper coffee cups with steam, clementines with faces, pudding, a granola bar, chocolate, a pen;
  - the STAFF ONLY swing door, a wall clock whose hands can spin, a high window that shows the time of day (day, morning, dawn, evening, night), strip lights that flicker at night, a hand-washing poster, a bench (in front or behind) with things on it;
  - the shift rota board, with DAY and NIGHT names on magnets; his magnet slides from NIGHTS into the slot under hers, and a heart appears. A SHIFT SWAP REQUEST form with a little moon is pinned in its corner;
  - the CODE BLUE light: the room dims and a red beacon sweeps round.
- **Inside the locker (POV):** looking out from the shelf as the door swings open, the room blurred behind, Mia looking in, and the last note lying in the foreground.
- **The ward:**
  - by day, from the front: the NURSES' STATION counter, the WARD 4B sign, a clock, BED 6's curtain, a window with the sun and clouds;
  - by night, from behind: the desk, the monitor's glow and the lamp, the moon and the city in the window.
- **Outside the hospital** (CITY GENERAL): the STAFF ENTRANCE with its sliding doors, trees, a lamp post and the path, the sun coming up.
- **Their kitchen fridge:** eight notes held on with magnets, "Look up." at the top; a photo of the two of them that says "day 1", with a sun and a moon magnet; two mugs (a sun and a moon) on the counter.
- **Mia (27) and Theo (29):**
  - Mia in light blue scrubs and a mustard cardigan, a dark bun with a pen stuck in it, a stethoscope and a sun pin; Theo in navy scrubs over a grey top, dark curls and stubble, a moon pin. Both wear ID badges.
  - Busts from the front and from behind, and full length: standing, walking, sitting on the bench, leaning on the lockers.
  - Their arms: a stethoscope, reaching into the locker, holding a note to her chest, hands over her mouth, face in her hands, two coffees, a shy hand on the back of his neck, holding hands.
- **The close-ups:**
  - the sticky notes (blue for him, yellow for her), written stroke by stroke in time with the words as they're read, signed "Night guy" with a moon or "Day girl" with a sun, with little doodles (a pen, a pudding, a heart);
  - her hand writing back with a pen; "Rough." written hard, then torn off the pad;
  - the inside of the locker door covered in notes, from 2 to 364, with "Look up." in the middle from the very first shot;
  - his ID badge (THEO K., RN · WARD 4B) and the DAY SHIFT sticker slapping onto it.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `night-shift/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_night.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:81.59[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_night.py audio/sfx
python3 tools/mix_night.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 1 2.5 8 16 30 38 51 58 61 69 76   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart NightShiftNotes.mp4
```

`tools/toon_night.py` uses drawings from the earlier films (the faces, hands, arms and legs, and the close-up stage), so all their `tools` folders are on the path.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom, Part 2's riser and heartbeat, and Part 5's birds.
- *The First Date:* the sticky-note peel, the pat, the pen, the page, the rustle, the fabric, the footsteps and the room tone.
- *The Snow Heart:* the thud and the clock ticking.
- *The Lost Ring:* the glint.
- *The Last Bus:* the automatic doors' hiss.

**A note on the master.** The ceiling and the loudness pass are the same as in *The Snow Heart* and *The Last Bus*: a limiter on the voice first, then a soft ceiling at 0.62 and a linear two-pass loudnorm to −14 LUFS / −2 dBTP, so the quiet moments stay quiet. The notes read aloud have an echo on them, which takes about 6 dB off, so they get that back. Where a line has to cut through (the hook, the notes, the code, "Look up.", the reveal, the swap, "Hi", and the last line), the music and effects duck a further 3–7 dB while someone is speaking.
