# The Class Photos 📸: a one-video YouTube Short

- **The video:** `ClassPhotos.mp4` (1080×1920, 30 fps, 76.1 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

June's first class photo was taken when she was six: crooked bangs, two missing teeth. Right next to her stood a boy she'd never even talked to, Eli. At seven, there he was again. Eight. Nine. Ten. New classrooms, new haircuts, same boy, always on her left. At twelve her friends called him her photo boyfriend. At fourteen she had braces and the worst haircut of her life, and he was still there. At sixteen she stood at the very end of the row, on purpose. When the photo came back, he was right next to her. Again.

She thought it was the world's weirdest coincidence. Then came graduation and the last class photo. Old Mr. Hale had taken every single one, and after the flash he pulled her aside. *"Twelve years, that boy has asked me the same thing. Please, put me next to June."* Every single year, since he was six. She found Eli outside in his cap and gown. *"I was too shy to talk to you. So I made sure I was in every picture."* **So for the last photo, she asked Mr. Hale for a favor too. Just the two of them. This time, she was the one who asked.**

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`), *The Night Shift Notes* (`../night-shift`), *The Rival* (`../rival`), *The Red Thread* (`../red-thread`), *Grandpa's Library Book* (`../library-book`), *The Time Capsule* (`../time-capsule`), *The Wrong Number* (`../wrong-number`), *The Secret Santa* (`../secret-santa`), *The Blinking Lights* (`../blinking-lights`) and *The Last Train on New Year's Eve* (`../last-train`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.
- **The class photos are real layouts.** Each of the 13 photos (ages 6 to 18, 2014 to 2026) is a full class of 19 kids in three rows. Each has its own backdrop colour and a letter board (MAPLE HILL / year). June stands somewhere different every year, and Eli is always the next kid along. Every kid grows a year older in every photo: face shape, height, hair and clothes all change. The same photos are drawn in Mr. Hale's viewfinder, as prints on the table, in the grid and pinned on the corkboard.
- **A red circle for every photo.** The marker circles round Eli are drawn with the photo, and each one is heard (a marker squeak) where it is drawn.

| Step | Tool | Output |
|---|---|---|
| 1. June, Eli and Mr. Hale at every age, the 13 class photos, the corkboard wall, the viewfinder, the prints, the envelope, the gym, the school steps, the corridor | `tools/toon_photos.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 35 shots, the age chips, the hook text, the stamps, the circles and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), three voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_photos.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_photos.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_photos.py` | `audio/mix.wav` |

`tools/toon_photos.py` draws:

- **The people at every age.** Each one can stand in a class photo or full-length, talk, smile, blush and look anywhere.
  - June from 6 to 18:
    - At 6, crooked zigzag bangs with a star clip, two missing teeth and a red pinafore.
    - At 7 to 10, pigtails with red bobbles. At 11 to 13, a ponytail and a yellow headband. At 14, a choppy home haircut and braces. At 15 and 16, growing it out. At 17 and 18, long waves.
    - A different outfit every year: a striped tee, a pink heart jumper, a purple hoodie, a denim jacket, a grey hoodie, a cream jumper. At 18, a graduation gown and cap.
  - Eli from 6 to 18: tight black curls that become a big mop at 14 and a fade with curls on top from 15, glasses from 9 to 13, and **always something green** (a vest, a dinosaur tee, a hoodie, a polo, a plaid shirt), then the gown. He grows from the smallest kid in the row to taller than Mr. Hale.
  - Mr. Hale, the school photographer: round glasses, a white moustache, a brown waistcoat, a red bow tie and a camera strap. His hair goes from grey (2014) to white (2026).
  - The classmates: seeded from a palette, each with their own hair (braids, puffs, bobs, curls, buzz cuts, mops) and clothes, and each one ageing year by year.
  - Big close-up grins with teeth (the gap, the braces), whispering, beckoning, arms folded, and holding a camera.
- **The class photo:** the mottled backdrop, a different colour every year (maroon for graduation), three rows, the letter board, one kid blinking, and Eli always turned towards June. It can be drawn live (the kids fidget) or still.
- **The viewfinder:** corner brackets, the rule of thirds, a focus box, ISO 200, 1/125, F8, the battery and REC.
- **The prints:** a white border and a caption (MAPLE HILL SCHOOL · year), with a gloss and a shadow. A red circle can be drawn round any face. The last photo is taken outside, in front of the school's brick wall and an oak tree (JUNE + ELI · 2026).
- **The corkboard wall:** 13 prints pinned in a grid with coloured pins, plus the last photo pinned on at the end with a pink heart drawn round it.
- **The sets:** the graduation gym (CONGRATS CLASS OF 2026), the school steps, the corridor with blue lockers, the photo backdrop, a wooden table, and Mr. Hale's big camera on its tripod with its flash.
- **The props:** the school's envelope (MAPLE HILL SCHOOL · CLASS PHOTO 2024) and her friends' pink gel pen with its handwriting ("photo bf").

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `class-photos/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:../secret-santa/tools:../blinking-lights/tools:../last-train/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_photos.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:76.14[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_photos.py audio/sfx
python3 tools/mix_photos.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 1 3 5.5 7 10 12.3 13.5 15 16.5 19.6 23 26 29 31 33 35 37 39 42 45 47.5 49.2 50 51.6 53.3 55.5 57 59 61 63 64 66 69 70.3 71.4 74   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart ClassPhotos.mp4
```

`tools/toon_photos.py` uses drawings from the earlier films, which is why all their `tools` folders are on the path. It borrows:

- the faces, hands and arms;
- the kids' hair and clothes of *The Time Capsule*, *The Secret Santa*, *The Rival* and *The Night Shift Notes*;
- the graduation gowns and caps of *The Rival*;
- Grandpa from *The Blinking Lights* (as Mr. Hale);
- the table-top rig of *The Secret Santa*, the handwriting fonts, and the grades.

Two state keys are kept private to this film. The renderer (`toon.py`) and *The Rival*'s set tail (`_finish`) both read `"darken"`, and they read it in opposite ways. So the wall dims through its own `dim_end` key, and the shoot's red circle is called `ring` (because `toon.py` reads `"circle"`).

The score borrows the helpers of `../rival/tools/compose_rival.py` and `../secret-santa/tools/compose_santa.py`.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 2's riser and pen.
- *The Rival:* the marker squeak (every red circle), the paper slam (the prints landing), the classroom, the hall full of people (the graduation gym), the "ooh" (the giggles at "photo boyfriend") and the cheer.
- *The Secret Santa:* the stamp, the sparkle, the slip (the photo out of the envelope) and the rummage (the envelope's flap).
- *The Blinking Lights:* a quiet room (the corkboard).
- *The Last Train:* the summer afternoon (birds, outside after the ceremony).
- *The Lost Ring:* the glint.
- *The Red Thread:* the pin.
- *The Snow Heart:* the zoom (into the first photo).
- *The Wrong Number:* the pop (the speech bubble).

**A note on the master.** The loudness pass is the same as in the last few films. There is a limiter on the voice first, then a soft ceiling at 0.62, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures −14.0 LUFS with a −1.8 dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB. The music also ducks a further 4–8 dB under every section, and deepest under these lines:

- *"Again."*;
- Mr. Hale's *"Twelve years, that boy has asked me the same thing. Please, put me next to June."*;
- *"Every single year. Since he was six."*. The big swell peaks just after *"six."*, not on it.
- Eli's *"I was too shy to talk to you. So I made sure I was in every picture."*;
- *"Just the two of us."* and *"This time, I was the one who asked."* The last flash's hit lands just after *"us."*, and the voice is 2 dB hotter over the last line.

Measured in the 300–4000 Hz band, the median word of the voiceover is 16.4 dB above everything else. The few words within a few dB are these:

- *"us."* (69.5 s) and *"asked."* (71.5 s): soft, breathy endings. Kokoro's time slot for each runs on past the voice into the music;
- *"six."* (6.1 s): the shutter of the first class photo clicks on the end of the word;
- *"This"* (69.9 s): the tail of the last flash's hit.
