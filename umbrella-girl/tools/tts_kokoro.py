"""Voiceover with Kokoro (open-source TTS, Apache-2.0), run locally on the CPU.

The script is spoken sentence by sentence and the sentences are placed with
pauses chosen for the story (longer after "..." and before a twist).  Because
we place every sentence ourselves, sentence starts are exact; word times
inside a sentence come from the speech pauses found in the audio (commas)
and the words' phoneme counts.

Model files (not in the repo, ~350 MB):
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
  pip install kokoro-onnx soundfile

usage: python3 tools/tts_kokoro.py MODEL_DIR part2/audio/voiceover_script.txt part2/audio
  -> voiceover.wav (44.1 kHz) + voiceover_words.json ([word, start, end])

Per-part settings: if a `tts.json` sits next to the script it overrides the
defaults below: {"voices": {"leo": "am_fenrir", "maya": "af_heart"},
"default": "leo", "speed": 0.95, "speeds": {"maya": 0.88}, "lead_in": 0.3,
"pause": {...}, "override": {sentence: {speed, pause}}} (see part3/audio/tts.json).
Optional "langs": {"henry": "en-gb"} sets a speaker's phonemizer language
(British voices sound right with "en-gb"; the default is "en-us").
A voice may also be a blend of Kokoro voices, "am_michael:0.6+am_onyx:0.4"
(their style vectors are mixed by weight).
A speaker tag such as [maya] in the script switches the voice from there on;
any other [tag] is a delivery note and is not spoken.
"""
import json
import os
import re
import sys

import numpy as np

VOICE = "af_heart"
SPEED = 0.92
SR_OUT = 44100

# pause after a sentence, by how it ends (seconds)
PAUSE = {"...": 0.55, "?": 0.5, ".": 0.42, ":": 0.22, "!": 0.45}
# per-sentence overrides: speed, extra pause after
OVERRIDE = {
    "I left him three words...": dict(speed=0.88),
    "and he wrote back.": dict(pause=0.75),
    "Every single time.": dict(pause=0.6),
    "and he was gone.": dict(pause=0.75),
    "I only have one umbrella.": dict(pause=0.8),
    "Then his last note said...": dict(pause=0.6),
    "You still don't remember me...": dict(speed=0.86, pause=0.45),
    "do you?": dict(speed=0.85, pause=0.85),
    "No him.": dict(speed=0.86, pause=0.7),
    "and the boy behind the counter...": dict(speed=0.9, pause=0.65),
    "was him.": dict(speed=0.82),
}


def sentences(text, speakers=(), default=None):
    """split the script into spoken sentences (keeping the end punctuation);
    returns [(sentence, speaker)]"""
    out = []
    who = default
    for line in text.strip().splitlines():
        for tag in re.findall(r"\[([^\]]*)\]", line):
            if tag.strip().lower() in speakers:
                who = tag.strip().lower()
        line = re.sub(r"\[[^\]]*\]", "", line).replace('"', "").strip()
        parts = re.findall(r".+?(?:\.\.\.|[.?!:](?=\s|$)|$)", line)
        out += [(p.strip(), who) for p in parts if p.strip()]
    return out


def speech_segments(x, sr, thr_db=-38, min_gap=0.07):
    """(start, end) of speech runs separated by pauses longer than min_gap"""
    hop = int(sr * 0.01)
    fr = np.sqrt(np.array([np.mean(x[i:i + hop] ** 2) for i in range(0, len(x) - hop, hop)]) + 1e-12)
    db = 20 * np.log10(fr / (fr.max() + 1e-9))
    on = db > thr_db
    segs, start, gap = [], None, 0
    for i, v in enumerate(on):
        if v:
            if start is None:
                start = i
            gap = 0
        elif start is not None:
            gap += 1
            if gap * 0.01 >= min_gap:
                segs.append((start * 0.01, (i - gap + 1) * 0.01))
                start, gap = None, 0
    if start is not None:
        segs.append((start * 0.01, len(on) * 0.01))
    return segs


def trim(x, sr, thr_db=-42):
    segs = speech_segments(x, sr, thr_db, min_gap=0.3)
    if not segs:
        return x
    a = max(0, int((segs[0][0] - 0.02) * sr))
    b = min(len(x), int((segs[-1][1] + 0.06) * sr))
    return x[a:b]


def word_times(words, phon, segs, dur):
    """distribute a sentence's words over its speech segments"""
    clauses, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if w.endswith(",") and i < len(words) - 1:
            clauses.append(cur)
            cur = []
    clauses.append(cur)
    if len(segs) != len(clauses):
        segs = [(segs[0][0], segs[-1][1])] if segs else [(0.0, dur)]
        clauses = [list(range(len(words)))]
    out = [None] * len(words)
    for (a, b), idx in zip(segs, clauses):
        wts = np.array([0.6 + phon[i] for i in idx], float)
        edges = a + (b - a) * np.concatenate([[0], np.cumsum(wts) / wts.sum()])
        for k, i in enumerate(idx):
            out[i] = (edges[k], edges[k + 1] - 0.02)
    return out


def voice_style(k, voice):
    """a Kokoro voice name, or a weighted blend "a:0.6+b:0.4" of voices"""
    if "+" not in voice:
        return voice
    parts = [(v.split(":")[0], float(v.split(":")[1]) if ":" in v else 1.0) for v in voice.split("+")]
    tot = sum(w for _, w in parts)
    return sum(k.get_voice_style(v) * (w / tot) for v, w in parts).astype(np.float32)


def main(model_dir, script_path, out_dir):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(model_dir, "kokoro-v1.0.onnx"), os.path.join(model_dir, "voices-v1.0.bin"))
    text = open(script_path).read()
    cfg_path = os.path.join(os.path.dirname(os.path.abspath(script_path)), "tts.json")
    cfg = json.load(open(cfg_path)) if os.path.exists(cfg_path) else {}
    voices = cfg.get("voices", {})
    speed0 = cfg.get("speed", SPEED)
    pause_tab = dict(PAUSE, **cfg.get("pause", {}))
    overrides = cfg.get("override", OVERRIDE)
    t = cfg.get("lead_in", 0.25)
    sr = 24000
    pieces, words_out = [], []
    for s, who in sentences(text, voices, cfg.get("default")):
        o = overrides.get(s, {})
        voice = voice_style(k, voices.get(who, VOICE))
        sp = o.get("speed", cfg.get("speeds", {}).get(who, speed0))
        lang = cfg.get("langs", {}).get(who, "en-us")
        x, sr = k.create(s, voice=voice, speed=sp, lang=lang, trim=False)
        x = trim(x.astype(np.float32), sr)
        dur = len(x) / sr
        words = s.split()
        phon = [len(k.tokenizer.phonemize(re.sub(r"[^\w' ]", "", w), "en-us")) or 1 for w in words]
        segs = speech_segments(x, sr)
        for w, (a, b) in zip(words, word_times(words, phon, segs, dur)):
            words_out.append([w, round(t + a, 3), round(t + b, 3)])
        pieces.append((t, x))
        end = next((p for p in pause_tab if s.endswith(p)), ".")
        t += dur + o.get("pause", pause_tab[end])
        print(f"{t:6.2f}  {who or '':5s} {s}")
    total = int((t + 0.3) * sr)
    out = np.zeros(total, np.float32)
    for t0, x in pieces:
        a = int(t0 * sr)
        out[a:a + len(x)] += x
    out = out / (np.abs(out).max() + 1e-9) * 0.89
    tmp = os.path.join(out_dir, "voiceover_24k.wav")
    sf.write(tmp, out, sr)
    os.system(f'ffmpeg -v error -y -i "{tmp}" -af aresample={SR_OUT}:resampler=soxr '
              f'-c:a pcm_s16le "{os.path.join(out_dir, "voiceover.wav")}"')
    os.remove(tmp)
    with open(os.path.join(out_dir, "voiceover_words.json"), "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(w) for w in words_out) + "\n]\n")
    print(len(words_out), "words, voice ends at", words_out[-1][2], "s")


if __name__ == "__main__":
    main(*sys.argv[1:4])
