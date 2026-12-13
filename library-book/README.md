# Grandpa's Library Book 📖: a one-video YouTube Short

- **The video:** `GrandpasLibraryBook.mp4` (1080×1920, 30 fps, 83.66 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

Nora finds an old copy of *Jane Eyre* on the bottom shelf of the library. Nobody has borrowed it since 1976. On page 23 someone underlined a line, and in the margin, in pencil: *"Whoever underlined this… you have good taste."* Three pages later, someone wrote back: *"Whoever wrote that… you have terrible handwriting."*

They kept going through the whole book, one of them borrowing it every week. They never signed their names: he drew a little flower, she drew a little star. On the very last page, next to *"Reader, I married him,"* he wrote: *"Saturday. The fountain in the park. I'll wear a blue scarf."* There's no answer.

Nora shows the book to her grandma, who turns the pages, goes quiet, and starts crying: *"That's your grandpa's handwriting."* The little stars were hers. Fifty years ago they fell in love in that book before they ever met. She never wrote back; she just went. Grandpa has been gone two years. So they borrow the book one last time, and Grandma finally writes back: *"Yes. Every Saturday since."* Then they put it back on the shelf for whoever finds it next.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`), *The Night Shift Notes* (`../night-shift`), *The Rival* (`../rival`) and *The Red Thread* (`../red-thread`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The book close-ups (printed pages, pencil notes, page turns, the DATE DUE card), the library, Grandma's kitchen, the lounge, the park in 1976, Nora, Grandma, Sam and June | `tools/toon_book.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 34 shots, the hook text, the PAGE and WEEK chips, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card | – |
| 4. Voiceover with word timings | Kokoro (free, local), four voices, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_book.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_book.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_book.py` | `audio/mix.wav` |

`tools/toon_book.py` draws:

- **The book, close:** an open hardback with cream pages, foxing and a gutter shadow. The printed text is real *Jane Eyre* (public domain), set justified in Crimson Pro with running heads and page numbers. Lines are underlined in pencil. The pages turn with a curl, and riffle through.
- **The pencil notes:** two hands, his (Caveat, looser and bigger) and hers (Nothing You Could Do, small and slanted). They write themselves letter by letter, with a pencil and a ghostly 1976 hand moving with the words. His doodle is a little flower and hers is a little star. Grandma's reply in 2026 is in her own hand, darker, with a real pencil.
- **The DATE DUE card:** ELMWOOD PUBLIC LIBRARY, 40 Saturdays of 1976 stamped in purple and blue (MAR 6 → DEC 4), the last one circled. Then Nora's DEC 26 2026 is stamped in red, and later JAN 2 2027.
- **The library:** tall wooden bookcases, sunbeams through high windows, a reading table with a green banker's lamp. The book glows softly on the bottom shelf. In 1976 the colours fade and the blue spines are swapped out, so the only blue left is his scarf.
- **The people:**
  - Nora: brown hair, a forest-green cardigan.
  - Grandma: white hair, glasses, a dusty-rose cardigan, her wedding ring.
  - Sam in 1976: a tan jacket and the **blue scarf**.
  - June in 1976: honey-blonde hair, a mustard top under a brown vest.
  - They are busts from the front and full-length standing and walking. Their arms can hold the book, write, turn a page, point, cover the mouth, hold a tissue or rest on the table.
- **Grandma's kitchen:** a gingham table, a teapot with steam, a window, shelves, a clock. On the fridge there is a faded photo of a young couple at a fountain (*Dec. '76*) and a shopping list with a little star.
- **The lounge:** Grandpa's empty green armchair with the blue scarf over its arm, a side table with a lamp and their photo.
- **The park, December 1976:** a stone fountain with falling water, trees, a bench and a lamp post. He waits by it with the book; she walks in from the left.
- **The 1976 look:** warm, faded film with grain, dust and a vignette. Only the scarf's blue keeps its colour.

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `library-book/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:../red-thread/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_book.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:83.66[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_book.py audio/sfx
python3 tools/mix_book.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.6 3.6 5.6 7.8 10 15 21 26 28 33 36 40 43.5 47 49 51 53 54.9 56 57 60 63 64.5 66 67.5 70 73 77 81   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart GrandpasLibraryBook.mp4
```

`tools/toon_book.py` uses drawings from the earlier films (the faces, hair, hands and arms, the full-length figures, the armchair, the split screen and the close-up stage), so all their `tools` folders are on the path. The score borrows the helpers of `../rival/tools/compose_rival.py`.

The fonts in `assets/fonts` are under the SIL Open Font License (the licence files are next to them): Crimson Pro for the printed pages, and Nothing You Could Do for June's and Grandma's hands. Sam's hand is Caveat, the same "his" hand as in the earlier films (`../umbrella-girl/tools/toon_cafe.py`).

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish and boom; Part 2's riser; Part 4's clock tick; Part 5's birds.
- *The First Date:* the room tone, a step on gravel and the fabric.
- *The Lost Ring:* the glint, the "sing" and the tink.
- *The Snow Heart:* the stamp.
- *The Night Shift Notes:* the fridge.

**A note on the master.** The loudness pass is the same as in the last few films. There is a limiter on the voice first, then a soft ceiling at 0.62, then a linear two-pass loudnorm to −14 LUFS / −2 dBTP.

While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB. The music also ducks a further 2–4 dB under these lines:

- the hook and "I found it on the bottom shelf";
- his note and her reply;
- "They kept going…";
- "Saturday…";
- Grandma's lines;
- "Fifty years ago…";
- "Grandpa's been gone two years";
- "Yes. Every Saturday since.";
- the last line.

The pencil, the pages and the stamps sit around the words rather than on them. The shelf scrape starts only as the book moves, the harp curl for his flower comes after the word *"flower."*, and the glockenspiel for her star comes after *"star."*

Measured in the 300–4000 Hz band, the median word of the voiceover is 16.3 dB above everything else. The few words within a couple of dB are the tails of ellipses (*"it…"*, *"book…"*), where the voice has already stopped. One *"they"* (59.1 s) falls in the pause after *"Fifty years ago,"*.
