"""Make the young voices young: Theo at ten and eleven, Ivy at ten, and
Theo's notes at thirteen and sixteen are the same Kokoro voices as the grown
ones, raised in pitch (and formants) without changing their length, so the
word timings stay exact.  Theo's voice comes down year by year as the notes
go on: 1.32 (ten), 1.28 (eleven), 1.14 (thirteen), 1.05 (sixteen), as recorded
at nineteen and twenty.

usage: python3 tools/kid_voices.py audio/voiceover_raw.wav audio/voiceover.wav
  (reads audio/voiceover_script.txt, audio/tts.json and audio/voiceover_words.json)
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "umbrella-girl", "tools"))
import tts_kokoro as TK  # noqa: E402

PITCH = {"theo10": 1.32, "ivy10": 1.2, "theo11": 1.28, "theo13": 1.14, "theo16": 1.05}


def read(path):
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, ch), sr


def shift(seg, sr, r):
    """pitch * r, same length"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(seg.shape[1]), "-i", "-",
                          "-af", f"asetrate={sr * r:.0f},aresample={sr},atempo={1 / r:.5f}", "-f", "f32le", "-"],
                         input=seg.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32).reshape(-1, seg.shape[1])
    out = np.zeros_like(seg)
    n = min(len(y), len(seg))
    out[:n] = y[:n]
    return out


def main(src, dst):
    audio = os.path.dirname(os.path.abspath(dst))
    cfg = json.load(open(os.path.join(audio, "tts.json")))
    ss = TK.sentences(open(os.path.join(audio, "voiceover_script.txt")).read(), speakers=set(cfg["voices"]),
                      default=cfg["default"])
    W = json.load(open(os.path.join(audio, "voiceover_words.json")))
    x, sr = read(src)
    out = x.copy()
    i = 0
    for s, who in ss:
        n = len(s.split())
        a, b = W[i][1], W[i + n - 1][2]
        i += n
        r = PITCH.get(who)
        if not r:
            continue
        i0, i1 = max(0, int((a - 0.06) * sr)), min(len(x), int((b + 0.14) * sr))
        y = shift(x[i0:i1], sr, r)
        f = int(0.02 * sr)
        ramp = np.ones(i1 - i0, np.float32)
        ramp[:f] = np.linspace(0, 1, f)
        ramp[-f:] = np.linspace(1, 0, f)
        out[i0:i1] = x[i0:i1] * (1 - ramp[:, None]) + y * ramp[:, None]
        print(f"{who:7s} x{r:.2f}  {a:6.2f}-{b:6.2f}  {s}")
    pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    with wave.open(dst, "wb") as w:
        w.setnchannels(out.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    print("->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
