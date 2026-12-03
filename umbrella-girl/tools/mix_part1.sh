#!/usr/bin/env bash
# Final Part 1 audio mix: voice + rain bed + score (ducked under the voice) + SFX,
# then two-pass loudness normalisation to -14 LUFS (YouTube's playback target).
#
# usage: tools/mix_part1.sh            (run from umbrella-girl/)
# out:   part1/audio/mix_part1.wav
set -euo pipefail
A=part1/audio
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# Rain level follows the picture: full rain, dips when "the sun came out"
# (11.5 s), comes back when "it rained again" (17.8 s), fades on the end card.
RAIN_ENV="if(lt(t,11.5),1,if(lt(t,14),1-0.85*(t-11.5)/2.5,if(lt(t,17.8),0.15+0.10*(t-14)/3.8,if(lt(t,19.5),0.25+0.75*(t-17.8)/1.7,if(lt(t,58),1,1-0.7*(t-58)/2)))))"

FC="
[0:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=mono,highpass=f=85,
 equalizer=f=3200:t=q:w=1.2:g=2.5,
 acompressor=threshold=-24dB:ratio=3:attack=8:release=180:makeup=3dB,
 pan=stereo|c0=c0|c1=c0,apad=whole_dur=60,asplit=2[vox][sc];

[1:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,atrim=0:60,asetpts=N/SR/TB,
 volume=-3dB,volume='${RAIN_ENV}':eval=frame[rain];

[2:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,atrim=0:60,asetpts=N/SR/TB,
 volume=1dB,volume='1+0.7*clip((t-55.2)/0.8,0,1)':eval=frame[mus];
[mus][sc]sidechaincompress=threshold=0.03:ratio=4:attack=40:release=450:makeup=1[musd];

[3:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,volume=4dB,
 adelay=49950|49950,apad=whole_dur=60[bus];
[4:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=mono,volume=-17dB,
 pan=stereo|c0=c0|c1=c0,adelay=39600|39600,apad=whole_dur=60[whoosh];
[5:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=mono,volume=-9dB,
 pan=stereo|c0=c0|c1=c0,adelay=39950|39950,apad=whole_dur=60[boom];
[6:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=mono,volume=-19dB,
 pan=stereo|c0=c0|c1=c0,asplit=3[s1][s2][s3];
[s1]adelay=45050|45050,apad=whole_dur=60[sw1];
[s2]adelay=45980|45980,apad=whole_dur=60[sw2];
[s3]adelay=46920|46920,apad=whole_dur=60[sw3];
[7:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,asplit=2[th1][th2];
[th1]volume=-4dB,adelay=20|20,apad=whole_dur=60[thunder1];
[th2]volume=-12dB,adelay=39980|39980,apad=whole_dur=60[thunder2];

[vox][rain][musd][bus][whoosh][boom][sw1][sw2][sw3][thunder1][thunder2]amix=inputs=11:normalize=0:duration=first,
 atrim=0:60,afade=t=out:st=59.3:d=0.7,alimiter=limit=0.89:level=0[out]
"

ffmpeg -v error -y \
  -i $A/voiceover_take2.mp3 \
  -stream_loop 2 -i $A/sfx_rain_loop.mp3 \
  -i $A/score_part1.wav \
  -i $A/sfx_bus_pass.mp3 \
  -i $A/whoosh.wav -i $A/boom.wav -i $A/swish.wav -i $A/thunder.wav \
  -filter_complex "$FC" -map "[out]" -ar 44100 -c:a pcm_s24le "$TMP/premix.wav"

# two-pass loudnorm to -14 LUFS integrated, -1.5 dBTP
M=$(ffmpeg -hide_banner -nostats -i "$TMP/premix.wav" \
      -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
get() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$TMP/premix.wav" -af \
  "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true" \
  -ar 44100 -c:a pcm_s16le $A/mix_part1.wav
echo "premix: I=$(get input_i) LUFS  TP=$(get input_tp)  -> $A/mix_part1.wav"
