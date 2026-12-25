#!/usr/bin/env bash
# Frames to films: overlay for the walk, doors played forwards and back, music, credits. H.264, 24 fps, yuv420p.
#   bash scripts/make_films.sh [loop doors showcase walkthrough]
set -euo pipefail; cd "$(dirname "$0")/.."
py() { python -X utf8 "$@" | tr -d '\r'; }          # Windows line ends would stick to the last word
F=animation/frames; T=animation/titles; FD=assets/fonts/zenkakugothicnew; IN="/c/Program Files/Inkscape/bin/inkscape"
V="-c:v libx264 -preset slow -pix_fmt yuv420p -r 24 -movflags +faststart -color_primaries bt709 -color_trc bt709 -colorspace bt709"; A="-c:a aac -b:a 256k"
need() { [ "$(n "$1")" = "$2" ] || { echo "FAIL $1: $(n "$1") frames, expected $2"; exit 1; }; }
n() { find "$F/$1" -name 'f_*.jpg' ! -name '*_tmp.jpg' | wc -l; }
RGB="scale=in_range=full:in_color_matrix=bt601,format=gbrp"; YUV="scale=out_range=tv:out_color_matrix=bt709,format=yuv420p"      # JPEG in, BT.709 video out
for k in ${*:-loop doors showcase walkthrough}; do case $k in
  loop) need loop 216
    ffmpeg -v error -y -framerate 24 -i $F/loop/f_%04d.jpg -an -vf "$RGB,$YUV" $V -crf 15 animation/loop.mp4
    ffmpeg -v error -y -stream_loop 3 -i animation/loop.mp4 -i audio/loop_mix.wav -t 36 -vf "ass=$T/loop_music.ass:fontsdir=$FD" $V -crf 17 $A animation/loop_music.mp4;;
  doors) need doors 240      # each shot: open 40, hold 20, close 40, rest 8 = 108 frames
    py -c "
import os
for i in range(6):
    a = [i * 40 + k for k in range(1, 41)]
    for f in a + [a[-1]] * 20 + a[::-1] + [a[0]] * 8: print(f\"file '{os.path.abspath('$F/doors').replace(chr(92), '/')}/f_{f:04d}.jpg'\nduration 0.0416667\")" > $T/doors.txt
    ffmpeg -v error -y -f concat -safe 0 -i $T/doors.txt -frames:v 648 -vf "fps=24,$RGB,ass=$T/doors.ass:fontsdir=$FD,$YUV" -an $V -crf 17 animation/doors.mp4;;
  showcase) need showcase 1453
    ffmpeg -v error -y -framerate 24 -i $F/showcase/f_%04d.jpg -i audio/showcase_mix.wav -t 60.5 -vf "$RGB,fade=t=in:d=0.5,fade=t=out:st=58.6:d=1.9,ass=$T/showcase.ass:fontsdir=$FD,$YUV" $V -crf 17 $A animation/showcase.mp4;;
  walkthrough) N=$(py -c "import json;print(json.load(open('docs/v3/walkthrough_path.json',encoding='utf8'))['frames'])"); need walkthrough "$N"
    for l in loft sidea sideb; do "$IN" animation/titles/key/key_$l.svg --export-type=png --export-width=1344 --export-filename=$T/key_$l.png >/dev/null 2>&1; done
    py scripts/walk_filter.py $T $FD > $T/walk.filter
    ffmpeg -v error -y -framerate 24 -i $F/walkthrough/f_%04d.jpg -loop 1 -framerate 24 -i $T/key_loft.png -loop 1 -framerate 24 -i $T/key_sidea.png -loop 1 -framerate 24 -i $T/key_sideb.png -i audio/walkthrough_mix.wav \
      -filter_complex "$(cat $T/walk.filter)" -map "[out]" -map 4:a -frames:v "$N" $V -crf 17 $A animation/walkthrough.mp4;;
esac; echo "FILM $k $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 animation/$k.mp4)"; done
