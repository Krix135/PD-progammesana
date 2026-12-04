"""Provisional word timings for a voiceover script, before the real recording exists.

Lets the animation be cut and previewed against the script.  When the real
voiceover arrives, replace the json with real word timings (from the TTS
service's timestamps or a forced aligner) and every shot re-times itself,
because the edit is cued by phrases, not by fixed seconds.

usage: python3 tools/provisional_timing.py SCRIPT.txt OUT.json
"""
import json
import re
import sys


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 1
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith("le") and n > 1:
        n -= 1
    return max(1, n)


def timings(text, rate=1.0, start=0.2):
    # rate 1.0 is calibrated on Part 1 (Belle B, eleven_v4): 132 words -> 55.4 s
    t = start
    out = []
    for line in text.strip().splitlines():
        line = re.sub(r"\[[^\]]*\]", "", line).strip()
        for raw in line.split():
            d = (0.10 + 0.125 * syllables(raw)) / rate
            out.append([raw, round(t, 3), round(t + d, 3)])
            t += d + 0.05
            if raw.endswith("...") or raw.endswith('..."') or raw.endswith("…"):
                t += 0.58 / rate
            elif raw.rstrip('"').endswith((".", "?", "!")):
                t += 0.39 / rate
            elif raw.endswith((",", ":", ";")):
                t += 0.18 / rate
        t += 0.2 / rate
    return out


if __name__ == "__main__":
    words = timings(open(sys.argv[1]).read())
    with open(sys.argv[2], "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(w) for w in words) + "\n]\n")
    print(len(words), "words, ends at", words[-1][2], "s")
