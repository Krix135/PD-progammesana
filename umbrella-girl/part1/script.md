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

## Final edit: 2D animation (what is in `UmbrellaGirl_Part1.mp4`)

The video is fully 2D-animated and every frame is drawn in code. The sources are `toon_edit.py` and `tools/toon_*.py`, and no AI images or photos are used.

It looks like a cosy night-rain illustration:

- vector characters that blink, breathe, glance, smile and turn their heads, with hair moving in the wind;
- an umbrella that opens and twirls;
- camera moves with real parallax and rack focus;
- a lens bokeh effect, rain, puddle ripples, wet reflections, falling leaves, lightning and bus 14.

Cut times come from the voiceover's word timings.
**👀 marks a shot where the boy is hidden in the background.**

| # | Time (s) | Animation | Voiceover |
|---|---|---|---|
| 1 | 0.0–2.3 | **HOOK:** lightning + thunder. The camera cranes down through the rain onto the navy umbrella waiting on the bench. Hook text: *"She never noticed him… 🥺"*. 👀 He is a dark shape in the bokeh under the lamp | "Every time it rained, someone left an umbrella…" |
| 2 | 2.3–4.9 | Wide: Maya walks into the shelter and notices the umbrella. 👀 Under the iron lamp across the street | "…at my bus stop." |
| 3 | 4.9–7.8 | She picks it up and looks around. 👀 He turns away just as she looks his way | "The first time, I thought someone forgot it." |
| 4 | 7.8–11.5 | The camera glides along the umbrella in her hand to the wooden handle, then up to her puzzled face | "Navy blue. Wooden handle. No name." |
| 5 | 11.5–15.1 | Golden flash into a sunny day. She leans it on the bench and walks away | "So when the sun came out, I left it on the bench." |
| 6 | 15.1–17.8 | Time-lapse to dusk, the lamp flickers on. 👀 A ghostly blur in a denim jacket takes the umbrella | "By evening… it was gone." |
| 7 | 17.8–20.0 | Rain returns, the umbrella is back, Maya arrives and smiles. 👀 He walks away along the far pavement | "Then it rained again. And it was back." |
| 8 | 20.0–22.4 | Close-up: she smiles | "Waiting for me." |
| 9 | 22.4–24.6 | Walking under the open umbrella, autumn leaves falling. 👀 Under the lamp as she passes | "This went on all autumn." |
| 10 | 24.6–26.0 | Bus 14, door open. The driver shakes his head | "I asked the driver." |
| 11 | 26.0–27.8 | The kiosk lady shakes her head | "The lady at the kiosk." |
| 12 | 27.8–30.2 | Wide: she looks at the umbrella, puzzled. 👀 He is sitting in the café window | "Nobody ever saw who left it." |
| 13 | 30.2–33.2 | She twirls the umbrella, eyes closed, happy | "I started calling it… my umbrella." |
| 14 | 33.2–36.2 | Phone in hand, the sign blinks "14 DELAYED". 👀 Under the lamp | "Then one Tuesday, my bus was late." |
| 15 | 36.2–39.9 | Close-up: she lowers the phone and slowly turns her head. Whip pan | "And for the first time… I actually looked around." |
| 16 | 39.9–43.6 | **REVEAL:** whip-in, lightning and a sub-bass hit. The boy under the lamp, soaked, no umbrella | "Across the street stood a boy. No umbrella." |
| 17 | 43.6–45.5 | Close-up: water dripping from his hair, shivering. He meets her eyes, then looks down shyly | "Soaked to the bone." |
| 18 | 45.5–48.3 | Flashback: shots 2, 7 and 12 replayed with a red circle around him | "He'd been there every single time." |
| 19 | 48.3–50.5 | Close-up: Maya, eyes filling with tears | "I just never looked." |
| 20 | 50.5–52.8 | He gives a tiny smile, then bus 14 pulls in between them | "Then my bus pulled in between us…" |
| 21 | 52.8–55.7 | The bus pulls away. The spot under the lamp is empty | "…and when it left, so had he." |
| 22 | 55.7–60.0 | End card over the blurred empty street | — |

**End card:** "Did you spot him / in every scene? 👀" · "PART 2 ☂" · "Follow so you don't miss it"

## Sound

| Layer | What |
|---|---|
| Voice | ElevenLabs eleven_v4, voice "Belle B", take 2 |
| Rain | ElevenLabs SFX loop. It drops away when "the sun came out" and comes back with "it rained again" |
| Music | Original solo piano with strings (`tools/compose_music.py`, 72 BPM, A minor). It swells on the reveal and ends on an unresolved Gsus4 for the cliffhanger |
| SFX | Thunder on the hook and the reveal, whip whoosh and sub-bass hit on the reveal, rewind swishes on the flashback (`tools/make_sfx.py`), bus passing (ElevenLabs) |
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
