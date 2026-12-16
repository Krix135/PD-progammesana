# The Secret Santa 🎁: a one-video YouTube Short

- **The video:** `SecretSanta.mp4` (1080×1920, 30 fps, 78.1 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Every December, Clara's office draws names from a Santa hat, and for five years in a row her Secret Santa gets it perfectly right. A cactus (*"Even YOU can't kill this one."*), because every plant on her windowsill is dead. Gloves, because her desk is right under the air vent. A mug with her name spelled right, *Clara, with a C*. The song she always hums, on vinyl. A snow globe of the office with her desk lamp on. Every card is signed with just a little star.

She has to know, so she asks around. Linda drew her name in year one, and Owen, the quiet guy from IT, begged her to swap. Mark swapped in year two (Owen fixed his printer), Priya in year three (his parking spot), Gary in year four (his laptop, twice) and Jess in year five (donuts for her whole team). He swapped papers every single year, just to draw her name.

Every time her computer broke, it was him at her desk. The dead plants, the cold vent, the humming: he noticed everything. So this year she skips the hat and walks over to IT with a slip of her own: her name, and a little star. He'd already wrapped year six.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`), *The Night Shift Notes* (`../night-shift`), *The Rival* (`../rival`), *The Red Thread* (`../red-thread`), *Grandpa's Library Book* (`../library-book`), *The Time Capsule* (`../time-capsule`) and *The Wrong Number* (`../wrong-number`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The office at Christmas, the IT room, the building at night, the gifts and cards, the Santa hat and slips, the seven people | `tools/toon_santa.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 35 shots, the hook text, the star row, the Owen tracker, the YEAR and TICKET chips, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), six voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_santa.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_santa.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_santa.py` | `audio/mix.wav` |

`tools/toon_santa.py` draws:

- **The people.** Each one is a full-length figure who can sit at a desk or stand, walk, talk, blush, sweat and hold a prop.
  - Clara: a black bob with a clip and a red turtleneck. Under the vent she wears a camel coat and a plaid scarf.
  - Owen: dark-blond curls, freckles, a mustard cardigan over a tee, a headset round his neck, and a lanyard badge with a little gold star sticker.
  - Linda: a grey bob, red cat-eye glasses on a chain, a plum cardigan, pearls and a holly brooch.
  - Mark: bald, with a box beard, a white shirt and a green Christmas-tree tie.
  - Priya: a long braid over her shoulder, a navy blazer and gold hoops.
  - Gary: bald with grey sides, a white moustache, bushy brows, glasses and an argyle vest.
  - Jess: an afro puff with a green band and a red Christmas jumper with a knitted tree.
  - Their arm poses include holding the Santa hat, offering a slip, a mug, a coffee, shivering, a hand on the chin, hands to the mouth, pointing, shrugging, a V for "twice", keys, a laptop, a donut box, typing, scratching his curls and opening a drawer.
- **The office:**
  - big windows on a snowy city at dusk or night, fairy lights, a Christmas tree with a gold star and presents underneath;
  - a party table with a red cloth, the Santa hat and star cookies;
  - a kitchenette with a coffee machine and a *XMAS PARTY FRI 4PM* notice, and the printer;
  - Clara's desk under the air vent (with cold air streaming down), her lamp, her dead plants on the windowsill, and her five gifts collecting on the desk year by year;
  - the glass-walled IT room: a frosted *IT · HELP DESK* band, a sticky note *"knock anytime :)"* on the door, two monitors, a server rack, cables, a *404* mug, a jar of star stickers and a poster, *HAVE YOU TRIED TURNING IT OFF AND ON?*
- **The gifts:** five boxes with ribbons and tags whose lids pop off; a cactus in a pot; red knitted gloves; a mug that says CLARA; the record *Snowlight* in its sleeve; a snow globe of the office building with its third-floor windows lit.
- **The wrong names:** a coffee cup that says *KLARA*, a birthday card to *CLAIRE*, a name tag *KIARA*, and a red cross that strikes each one out.
- **The cards:** a little card in Owen's handwriting (Patrick Hand), written on letter by letter and signed with a hand-drawn star.
- **The Santa hat** full of folded slips, and the **slips** themselves, which unfold to show a name in his writing or hers (Kalam).
- **The evidence:** the printer blinking red and then green; the *RESERVED · OWEN* parking sign in the snow with a *PRIYA* sticky note; Gary's laptop with *All fixed!* and a star sticker; a box of a dozen donuts; his monitor with the ticket queue (every ticket hers), framed in the GIFT IDEAS sticky notes; and his desk drawer with the year-six present inside.
- **The table-top inserts:** a table edge against warm, cool or IT-blue bokeh, with arms reaching in from off screen in each person's sleeve.
- **The building at night:** *NORTHWIND & CO.*, a wreath over the door, two lit trees and snow. On the third floor her desk lamp and the IT room's blue are lit; at the end, two silhouettes and a star.
- **Extras:** a sparkle burst for every reveal, and a little round Owen icon for the tracker.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `secret-santa/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:../library-book/tools:../time-capsule/tools:../wrong-number/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_santa.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:78.12[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_santa.py audio/sfx
python3 tools/mix_santa.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 1 4.2 7 10.2 13.6 15.5 17.6 19.7 22 24.9 26.8 29 31.6 34.2 36 37.4 38.6 40 41.5 43.8 46.6 49.4 51 53 54.6 56.9 59.3 62.2 64.8 66.2 68 70 71.8 73.2 74.2 76.5   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart SecretSanta.mp4
```

`tools/toon_santa.py` uses drawings from the earlier films: the faces, hair, hands, arms and legs, the walking legs, the close-up stage, the bokeh, the stars, the doodled star, the music notes and the grades. That is why all their `tools` folders are on the path. The score borrows the helpers of `../rival/tools/compose_rival.py`. The sound effects borrow the synth helpers of `../library-book/tools/make_sfx_book.py` and `../wrong-number/tools/make_sfx_wrong.py`.

**Fonts.** Owen's handwriting is Patrick Hand and Clara's is Kalam (both from `../time-capsule/assets`). The emoji are Noto Color Emoji, a system font (see the requirements above).

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 2's riser.
- *The Lost Ring:* the glint.
- *The Rival:* the marker and the crowd's "ooh".

**A note on the master.** The loudness pass is the same as in the last few films. There is a limiter on the voice first, then a soft ceiling at 0.62, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP. The finished MP4 measures −14.0 LUFS with a −2.6 dBTP true peak.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB. The music also ducks a further 4–9 dB under these lines:

- the hook, and deepest under *"…never luck."*;
- *"Every December, my office draws names…"*;
- the interviews, and deepest under *"Owen? The quiet guy from IT?"*;
- *"…just to draw my name."*;
- *"So this year, I skipped the hat"* to the end, and deepest under *"He'd already wrapped year six."*

The big musical hit and the YEAR 6 boom land just after *"six."*, not on it, so the last word stays clear.

Measured in the 300–4000 Hz band, the median word of the voiceover is 17.8 dB above everything else. The few words within a few dB are soft endings or barely spoken words:

- *"my"* (6.3 s) in *"Every December, my office"*: Kokoro almost swallows it, and the music under it is very quiet;
- *"hat."* (67.2 s), *"right."* (18.6 s), *"on."* (27.4 s) and *"it."* (42.0 s): sentence endings that fade under a musical moment.
