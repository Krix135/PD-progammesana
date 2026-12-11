# The Rival 🏆: a one-video YouTube Short

- **The video:** `TheRival.mp4` (1080×1920, 30 fps, 77.1 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

For four years Iris Bell and Leo Hart fight to be number one in their class: every test, every quiz, every science fair, "Lucky." notes back and forth. Every night she studies in the library until it closes, and every night he sits at her table, though there are twenty empty ones (*"This one has the best light."*). In the final exam she beats him by one point, 99 to 98, and wins the graduation speech. On the stage he passes her a note. She thinks it says "Lucky." It says: *"I only studied so hard so I'd have a reason to sit next to you in the library every night."* She changes her speech: *"To Leo Hart. My rival. Same table tomorrow?"* He said yes. He still swears it was for the light. That lamp was broken for four years.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`) and *The Night Shift Notes* (`../night-shift`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The VS screens, the fighter cards, the classroom, the library, the exam hall, the graduation stage, the test papers and notes, and the two students | `tools/toon_rival.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 34 shots, the hook text, the IRIS vs LEO scoreboard, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card; `set="custom"` hands drawing to `tools/toon_rival.py` | – |
| 4. Voiceover with word timings | Kokoro (free, local): a blend of `af_bella` and `af_heart` for Iris, and of `am_fenrir` and `am_michael` for Leo, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_rival.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_rival.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_rival.py` | `audio/mix.wav` |

`tools/toon_rival.py` draws:

- **The VS screen:** a fighting-game split, red for her and blue for him, with speed lines and halftone, a jagged lightning seam with sparks, a gold **VS** that slams in, name plates (IRIS BELL · RANK #1, LEO HART · RANK #1), and, at the end, a heart where the VS was.
- **The fighter cards:** a full-colour card behind one of them (red, blue, gold, a red-hot "rage" card with flames, or a quiet ink-blue one), a rank badge that flips between #1 and #2, and confetti.
- **The classroom:** a chalkboard (BIOLOGY 101 · TEST RESULTS), a wall clock, rows of desks with students from behind and from the front, chairs, and a desk close in front of the camera with her test on it. His desk is the one in front of hers.
- **The library at night:** tall bookshelves, a big window with the moon and the city, a QUIET PLEASE sign, a clock that can run fast, long tables with green pendant lamps and light cones, book stacks. Their lamp is the only dark one, with an **OUT OF ORDER** tag ("since 2022" in the last shot). There are three views: across their table, a wide shot of the whole empty room, and from the side.
- **The exam hall and the graduation stage:** curtains, the CLASS OF 2026 banner, a podium with a star, a mic, a spotlight, rows of graduates in caps and gowns from behind or facing the camera, and caps flying.
- **Iris and Leo (18):**
  - Iris: a red jumper, a long auburn ponytail with a red scrunchie. Leo: a white shirt, a navy vest and a striped tie, swept-up brown hair. In caps, gowns, stoles and medals at graduation.
  - Busts from the front and from behind, angry (brows down, gritted teeth), smug, winking, laughing, crying, blushing; full length, walking on stage.
  - Their arms: crossed, chin on a fist, a finger up, a fist pump, snapping a pencil, cheering, gripping the podium, a hand on the back of his neck, writing, reading.
- **The close-ups:**
  - test papers with names, ticks and crosses, scores in red ink circled, A and A+ grades and a gold star; on his final exam the last answer rubbed out;
  - the sticky notes ("Lucky." in her pink with an angry face; "Lucky. ;)" in his blue with a little lamp), written in time with the words;
  - the science fair boards (VOLCANO 2.0 and SOLAR CAR) and a 1st-place rosette that swaps between them;
  - the FINAL RANKING sheet (1. IRIS BELL 99, 2. LEO HART 98);
  - his hand in a gown sleeve passing her a folded note marked "Iris", and the note unfolding and writing itself as he reads it, signed "– Leo" with a lamp;
  - her speech card, struck through in red and rewritten: "To Leo Hart. My rival. Same table tomorrow?";
  - the broken lamp, flickering and sparking.
- **The scoreboard:** IRIS vs LEO, red against blue, pulsing whenever someone scores, with a label (EVERY TEST, TIED, FINAL EXAM, IRIS WINS).

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `rival/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_rival.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:77.1[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_rival.py audio/sfx
python3 tools/mix_rival.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.2 1.5 10.6 14.95 20.6 28.5 30 38.5 40.6 50 61.5 65.3 72.8   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart TheRival.mp4
```

`tools/toon_rival.py` uses drawings from the earlier films (the faces, hands, arms and legs, the notes and the close-up stage), so all their `tools` folders are on the path.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom, and Part 2's riser and heartbeat.
- *The Paper Planes:* the paper folding and unfolding.
- *The First Date:* the pen, the page, the rustle, the fabric, the footsteps and the room tone.
- *The Snow Heart:* the thud and the clock ticking.
- *The Lost Ring:* the glint.
- *The Night Shift Notes:* the sticky-note slap and the clock spinning.

**A note on the master.** The ceiling and the loudness pass are the same as in the last few films: a limiter on the voice first, then a soft ceiling at 0.62 and a linear two-pass loudnorm to −14 LUFS / −2 dBTP. This score is punchier than the earlier ones (drums, brass, orchestral hits), so two more things keep the voice on top:

- while someone is speaking, the music's 250–4500 Hz band dips a further 5 dB, so the hits keep their low end and their cymbals but not the voice's band;
- the music ducks a further 2–5 dB under the hook, the montage, "Lucky.", the results, the note, the speech and the last joke.

Measured in the 300–4000 Hz band, every word of the voiceover is at least 1 dB above everything else, and the median word is 14 dB above. His note has an echo on it and the speech goes through the hall's PA; both take level off, so they get it back (+7 and +6 dB).
