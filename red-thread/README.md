# The Red Thread 🧵: a one-video YouTube Short

- **The video:** `TheRedThread.mp4` (1080×1920, 30 fps, 74.95 s, ready to upload)
- **Script, shot list, hidden clues, upload text:** `script.md`

One morning Hana wakes up and can see the red string of fate: a glowing red thread tied in a tiny bow to her little finger. It comes from the old East Asian legend: an invisible red thread ties you to the one you're meant to find. It can stretch, it can tangle, but it never breaks. Nobody else can see it, and people walk right through it.

She follows it down her street, over the river, through the rain, through the crowds and across the whole city. But the thread keeps moving, as if someone on the other end is walking too. Hours later it leads her to her own bus stop. Every morning the same shy boy there said good morning, and every morning she put her earphones in.

He's there, soaked and out of breath, with the other end on his little finger. He followed it all day from the other side of the city, and they met exactly halfway. *"I've said good morning to you… every day for a year."* She takes her earphones out: *"Good morning."* The thread fades that night; they don't need it anymore. Now they wait for the bus together and share her earphones.

## How it was made

It is a **2D animated short** in the style of *The Umbrella Girl* (`../umbrella-girl`), *The Paper Planes* (`../paper-planes`), *The First Date* (`../first-date`), *The Lost Ring* (`../lost-ring`), *The Snow Heart* (`../snow-heart`), *The Last Bus* (`../last-bus`), *The Night Shift Notes* (`../night-shift`) and *The Rival* (`../rival`). It is built on their renderer, faces and hands.

- Every frame is drawn in code with vector graphics (Skia).
- There are no photos, AI images or stock footage.

| Step | Tool | Output |
|---|---|---|
| 1. The thread, the bedroom, the legend scroll, the city street (morning, rain, dusk, night), the bridge, the crossing from above, the map, the bus stop, the hand close-ups, Hana and Ren | `tools/toon_thread.py`, drawings that are new for this film (see the list below) | – |
| 2. Shot list | `toon_edit.py`: 33 shots, the hook text, the distance counter, the DAY counter, the stamps and the end card, all cued by the voiceover's words (`at("phrase")`) | – |
| 3. Renderer | `../umbrella-girl/tools/toon.py`: camera, depth of field, grades, captions, hook text, end card; `set="custom"` hands drawing to `tools/toon_thread.py` | – |
| 4. Voiceover with word timings | Kokoro (free, local): a blend of `af_heart` and `af_nicole` for Hana, and of `am_michael`, `am_puck` and `am_fenrir` for Ren, via `../umbrella-girl/tools/tts_kokoro.py` and `audio/tts.json` | `audio/voiceover.wav`, `audio/voiceover_words.json` |
| 5. Music | `tools/compose_thread.py` → FluidSynth (FluidR3 GM) → hall reverb | `audio/score.mid`, `audio/score.wav` |
| 6. Sound effects (procedural) | `tools/make_sfx_thread.py` | `audio/sfx/*.wav` |
| 7. Mix (ambience automated from the shots, ducking, −14 LUFS) | `tools/mix_thread.py` | `audio/mix.wav` |

`tools/toon_thread.py` draws:

- **The thread:** a glowing red line with a soft halo, a bright core and sparks, tied to a little finger in a tiny bow. It sags, sways, tugs, pulses, slides through her fingers and, at the end, dissolves into sparks.
- **Hana and Ren:**
  - Hana: long straight black hair with a blunt fringe, a camel coat over a cream knit, white wired earphones; pale blue pyjamas in the first shots.
  - Ren: soft messy black hair over his brows (dripping when he's soaked), an olive parka over an oatmeal hoodie, a yellow umbrella (blown inside out when he arrives).
  - Busts from the front and from behind, full length standing and walking. Their arms: a little finger held up, following the thread, holding an umbrella (a clear one for her, with the pinky out), a phone, earphones going in and out, a hand on the back of his neck, hands in pockets.
  - Passers-by with their own coats, hair and umbrellas.
- **Her bedroom at dawn:** the window with the city behind it, curtains, wallpaper, a shelf and a poster, the bed with a heart-print duvet, a bedside clock (6:12), her phone and earphones, a shaft of light.
- **The legend:** an old scroll on a red wooden roller: ink mountains, the moon, the old man under the moon with his staff, two little figures tied by the thread. It stretches, tangles into loops, and a pair of scissors closes on it, but it holds and glows. A red seal in the corner.
- **The city from the side:** shop fronts with awnings and signs (BAKERY, CAFE, BOOKS, FLOWERS, RAMEN, LAUNDRY, TEA…), lit windows, a far skyline, trees, street lamps, people walking both ways, wet reflections. Morning, rain, dusk and night. **The bus stop:** a shelter with a bench, the stop sign **365**, and a lit ad: **FIND YOUR PERSON**.
- **The bridge:** a stone bridge with arches over the river, the railing in front of her, another bridge far off, birds, the water reflecting it all.
- **The crossing from above:** zebra stripes, a crowd under umbrellas seen from straight above, the thread weaving through.
- **The map:** the city as a map with the river, parks and roads; her path and then his drawn in red from their pins (HER, HIM) to the bus stop; distance chips (6.3 km HER, 6.3 km HIM).
- **The split screen:** her side of the city in the sun on top, his in the rain below, the thread running across the seam.
- **The close-ups:** her hand and his with the bow on the little finger; two hands with the thread between them; the white cord of the shared earphones between his ear and hers.
- **The HUD:** a little spool with the distance she has walked (0.4 km… 6.1 km) and a DAY counter in the flashback (DAY 1 → 214 → 365).

## Build

Requirements are the same as *The Umbrella Girl* (see `../umbrella-girl/README.md`):

```bash
pip install numpy opencv-python pillow skia-python mido scipy
apt-get install ffmpeg fluidsynth fluid-soundfont-gm fonts-noto-color-emoji fonts-inter fonts-dejavu-core fonts-liberation
```

Run these from `red-thread/`:

```bash
export PYTHONPATH=../umbrella-girl/tools:../paper-planes/tools:../first-date/tools:../lost-ring/tools:../snow-heart/tools:../last-bus/tools:../night-shift/tools:../rival/tools:tools
# voiceover (only to re-record; reads audio/tts.json)
python3 ../umbrella-girl/tools/tts_kokoro.py MODEL_DIR audio/voiceover_script.txt audio
# music
python3 tools/compose_thread.py toon_edit.py audio/score.mid
fluidsynth -ni -q -g 0.7 -r 44100 -F audio/score_dry.wav \
    /usr/share/sounds/sf2/FluidR3_GM.sf2 audio/score.mid
ffmpeg -y -i audio/score_dry.wav -i ../umbrella-girl/part1/audio/ir_hall.wav -filter_complex \
 "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[d];[d]asplit[a][b];[b][1:a]afir=dry=10:wet=10[w];[a][w]amix=inputs=2:weights='1 0.55':normalize=0,highpass=f=50,lowpass=f=12000,atrim=0:74.95[o]" \
 -map "[o]" -ar 44100 audio/score.wav
# sound effects + mix
python3 tools/make_sfx_thread.py audio/sfx
python3 tools/mix_thread.py toon_edit.py audio/mix.wav
# picture
python3 ../umbrella-girl/tools/toon.py sheet toon_edit.py /tmp/sheet.jpg 0.3 2.5 6 11 14 19 24 25.5 27 33 38.5 40 44 46.3 51 57.5 60 62.5 64.5 70.5 73   # check frames
python3 ../umbrella-girl/tools/toon.py video toon_edit.py out/toon_noaudio.mp4
ffmpeg -i out/toon_noaudio.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 \
    -preset slow -b:v 7M -maxrate 10M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    -movflags +faststart TheRedThread.mp4
```

`tools/toon_thread.py` uses drawings from the earlier films (the faces, hands, arms and legs, the hair and the close-up stage), so all their `tools` folders are on the path. The score borrows the drum and groove helpers of `../rival/tools/compose_rival.py`.

The mix also uses a few sounds from the earlier films:

- *The Umbrella Girl:* Part 1's whoosh, swish, boom and thunder; Part 2's riser and heartbeat; Part 3's rain on an umbrella, the splash, the umbrella opening and the rewind; Part 5's birds.
- *The Paper Planes:* the paper unfolding, the flutter, the pull-back, the plop and the wind.
- *The First Date:* the footsteps, the rustle, the fabric, the room tone, the lake and the crickets.
- *The Lost Ring:* the glint, the "sing" and the tink.
- *The Snow Heart:* the stamp, the click, the zoom and the night.
- *The Last Bus:* the rain, the wet footsteps, the ding and a car passing.
- *The Rival:* the trailer hit and the blips.

**A note on the master.** The ceiling and the loudness pass are the same as in the last few films: a limiter on the voice first, then a soft ceiling at 0.62 and a linear two-pass loudnorm to −14 LUFS / −2 dBTP. While someone is speaking, the music's 250–4500 Hz band dips a further 5 dB, and the music ducks a further 2–6 dB under the hook, the legend's first line, "glowing", the strange part, the reveal, "the other end", HALFWAY, his line and "Good morning.", and the ending. The thread's own sounds (the twang, the shimmer) are kept off the words that matter, or come just after them.

Measured in the 300–4000 Hz band, the median word of the voiceover is 10.6 dB above everything else. The few words within a couple of dB are on the big hits: *"halfway."* lands on the HALFWAY hit (with the word stamped huge on screen), and the red glint on *"earphones."* in the last line. One *"the"* (6.7 s) is barely voiced in the recording itself.
