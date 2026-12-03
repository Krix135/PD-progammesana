# The Umbrella Girl ☂️ — Part 1: "Every Time It Rained"

**Format:** YouTube Short, 9:16, 1080×1920, ~60 s
**Narrator:** Maya, first person, soft and intimate voice
**Hidden clue:** The shy boy (grey hoodie, denim jacket, soaking wet) is in the background of every rainy shot. On a first watch nobody notices him. The reveal at the end makes people rewatch to find him.

## Characters (keep these the same in every part)

| | Look |
|---|---|
| **Maya** (narrator) | 20, shoulder-length wavy dark-brown hair, freckles, camel wool coat, cream knit sweater, **mustard-yellow scarf**, canvas tote |
| **The boy** (name unknown in Part 1) | 21, messy black hair, **grey hoodie under a dark-blue denim jacket**, black backpack, always soaked, no umbrella |
| **The umbrella** | Navy blue, curved **light-wood handle** |
| **Location** | Glass bus shelter, **bus 14**, tree-lined autumn street. A small café with warm lights across the road and an old black iron street lamp |

## Voiceover (as recorded, take 2, 55.3 s)

> [softly] Every time it rained, someone left an umbrella at my bus stop.
> The first time, I thought someone forgot it. Navy blue. Wooden handle. No name.
> So when the sun came out, I left it on the bench. By evening... it was gone.
> Then it rained again. And it was back. [smiling] Waiting for me.
> This went on all autumn. I asked the driver. The lady at the kiosk. Nobody ever saw who left it.
> I started calling it... my umbrella.
> Then one Tuesday, my bus was late. And for the first time... I actually looked around.
> [quietly] Across the street stood a boy. No umbrella. Soaked to the bone.
> [emotional] He'd been there every single time. I just never looked.
> [pause] Then my bus pulled in between us... and when it left, so had he.

(The bracketed tags are delivery directions for the eleven_v4 voice and are not spoken.)

## Final edit (what is in `UmbrellaGirl_Part1.mp4`)

Cut times come from the voiceover's word timings (`audio/voiceover_take2_words.json`), and the exact camera moves are in `edit.py`.
**👀 marks a shot where the boy is hidden in the background.**

| # | Time (s) | Picture | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.3 | Wide: Maya in the glass shelter, rain. 👀 He is a tiny blurred figure under the street lamp, far right | "Every time it rained, someone left an umbrella…" |
| 2 | 2.3–4.9 | The street and bus 14 behind the glass. 👀 Same spot, right edge | "…at my bus stop." |
| 3 | 4.9–7.8 | Tilt up from the yellow scarf to her face | "The first time, I thought someone forgot it." |
| 4 | 7.8–11.5 | Slow push-in on her face | "Navy blue. Wooden handle. No name." |
| 5 | 11.5–15.1 | Rain stops, warm golden light through the trees | "So when the sun came out, I left it on the bench." |
| 6 | 15.1–17.8 | Dusk: the old iron lamp (his spot) | "By evening… it was gone." |
| 7 | 17.8–20.0 | Another rainy day (mirrored angle), rain builds. 👀 He is on the left of the bus | "Then it rained again. And it was back." |
| 8 | 20.0–22.4 | Close-up, she smiles | "Waiting for me." |
| 9 | 22.4–26.0 | Bus 14 in the rain. 👀 Half of him at the frame edge | "This went on all autumn. I asked the driver." |
| 10 | 26.0–30.2 | Medium shot in the shelter. 👀 Edge of frame | "The lady at the kiosk. Nobody ever saw who left it." |
| 11 | 30.2–33.2 | Close-up pulling back | "I started calling it… my umbrella." |
| 12 | 33.2–39.9 | Slow pan from her face to the street, then a whip pan | "Then one Tuesday, my bus was late. And for the first time… I actually looked around." |
| 13 | 39.9–43.6 | **REVEAL.** Whip in on the boy, soaked, by the lamp (sub-bass hit) | "Across the street stood a boy. No umbrella." |
| 14 | 43.6–45.5 | Close-up of him, drenched | "Soaked to the bone." |
| 15 | 45.5–48.3 | Flashback: shots 1, 7 and 9 again with a red circle around him (rewind swishes) | "He'd been there every single time." |
| 16 | 48.3–50.5 | Close-up of Maya | "I just never looked." |
| 17 | 50.5–52.8 | Him by the lamp; bus 14 sweeps between them | "Then my bus pulled in between us…" |
| 18 | 52.8–55.7 | Same street as shot 2. He's gone | "…and when it left, so had he." |
| 19 | 55.7–60.0 | End card over the blurred empty street | — |

**End card:** "Did you spot him / in every scene? 👀" · "PART 2 ☂" · "Follow so you don't miss it"
**Title card (0–3 s):** "THE UMBRELLA GIRL · PART 1"

## Sound

| Layer | What |
|---|---|
| Voice | ElevenLabs eleven_v4, voice "Belle B", take 2 |
| Rain | ElevenLabs SFX loop. It drops away when "the sun came out" and comes back with "it rained again" |
| Music | Original solo piano with strings (`tools/compose_music.py`, 72 BPM, A minor). It swells on the reveal and ends on an unresolved Gsus4 for the cliffhanger |
| SFX | Whip whoosh and sub-bass hit on the reveal, rewind swishes on the flashback, bus passing (ElevenLabs) |
| Master | Music ducked under the voice; −14 LUFS integrated, −1.5 dBTP (`tools/mix_part1.sh`) |

## On-screen captions
Burned-in, one short phrase at a time (≤19 characters per line), centred in the lower third inside the Shorts safe zone. The word being spoken lights up yellow.

## Title, description and tags

**Title:** He gave her his umbrella every time it rained… she never noticed 🥺☂️ #shorts

**Description:**
Every time it rained, an umbrella was waiting at her bus stop. She never knew who left it… until the day her bus was late. 👀 Did you spot him in every scene?
Part 2 coming soon. Follow so you don't miss it ☂️
#shorts #lovestory #romance #storytime #rain #umbrella #shortfilm #crush #wholesome

**Pinned comment:** "Rewatch it and count how many times you see him 👀☂️ (Part 2 is coming…)"
