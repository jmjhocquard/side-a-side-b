#!/usr/bin/env bash
# Cuts the music edits from the CC BY 3.0 recordings in audio/source. Trim, fades and level only: no processing of the performance.
set -e; cd "$(dirname "$0")/.."
py() { python -X utf8 "$@" | tr -d '\r'; }          # Windows line ends would stick to the last word
# showcase: from the first note to the end of the phrase at 60.5 s
G1=$(ffmpeg -hide_banner -nostats -t 60.5 -i audio/source/04_*.mp3 -af loudnorm=I=-16:TP=-1.5:LRA=20:print_format=json -f null - 2>&1 | grep input_i | grep -oE "[-0-9.]+" | head -1)
ffmpeg -v error -y -t 60.5 -i audio/source/04_*.mp3 -af "volume=$(py -c "print(round(-16-($G1),2))")dB,alimiter=limit=0.84:level=false,afade=t=in:d=0.08,afade=t=out:st=58.2:d=2.3:curve=qsin" -ar 48000 -c:a pcm_s24le audio/showcase_mix.wav
# loop presentation: four turns of the 9 s loop, music plays through once
G2=$(ffmpeg -hide_banner -nostats -t 36 -i audio/source/01_*.mp3 -af loudnorm=I=-16:TP=-1.5:LRA=20:print_format=json -f null - 2>&1 | grep input_i | grep -oE "[-0-9.]+" | head -1)
ffmpeg -v error -y -t 36 -i audio/source/01_*.mp3 -af "volume=$(py -c "print(round(-16-($G2),2))")dB,alimiter=limit=0.84:level=false,afade=t=in:d=0.05,afade=t=out:st=32.6:d=3.4:curve=qsin" -ar 48000 -c:a pcm_s24le audio/loop_mix.wav
# walkthrough: same recording as the loop, longer cut; a little lower in the street, full level from the moment the door opens
read -r D T0 <<< "$(py -c "import json;j=json.load(open('docs/v3/walkthrough_path.json',encoding='utf8'));print(j['seconds'],j['door_open_s'])")"
G3=$(ffmpeg -hide_banner -nostats -t $D -i audio/source/01_*.mp3 -af loudnorm=I=-16:TP=-1.5:LRA=20:print_format=json -f null - 2>&1 | grep input_i | grep -oE "[-0-9.]+" | head -1)
ffmpeg -v error -y -t $D -i audio/source/01_*.mp3 -af "volume=$(py -c "print(round(-16-($G3),2))")dB,volume='if(lt(t,$T0-2),0.55,if(lt(t,$T0),0.55+0.45*(t-$T0+2)/2,1))':eval=frame,alimiter=limit=0.84:level=false,afade=t=in:d=0.3,afade=t=out:st=$(py -c "print($D-4.2)"):d=4.2:curve=qsin" -ar 48000 -c:a pcm_s24le audio/walkthrough_mix.wav
for f in audio/*_mix.wav; do echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f) $(ffmpeg -hide_banner -nostats -i $f -af loudnorm=print_format=summary -f null - 2>&1 | grep -E 'Input (Integrated|True)' | tr -s ' ' | tr '\n' ' ')"; done
