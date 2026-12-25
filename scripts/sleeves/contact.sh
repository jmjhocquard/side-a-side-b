#!/usr/bin/env bash
# Contact sheets of the installed print set, for looking at: scripts/sleeves/contact/*.jpg.   bash scripts/sleeves/contact.sh   (ffmpeg)
set -euo pipefail
cd "$(dirname "$0")/../.."; T=blender/textures; O=scripts/sleeves/contact; H=$T/heroes; mkdir -p "$O"; FF="ffmpeg -v error -nostdin -y"; Q="-frames:v 1 -q:v 3 -pix_fmt yuvj444p"
$FF -i $T/side_a_atlas.png -vf "crop=8190:4914:0:0,scale=4000:-1:flags=area" $Q "$O/1_fronts.jpg"                                   # titles 0 to 59, ten in a row
$FF -i $T/side_a_atlas_c.png -vf "scale=2560:-1:flags=area" $Q "$O/2_backs.jpg"                                                      # titles 0 to 119, eight in a row
$FF -i $T/side_a_atlas.png -vf "crop=8192:3272:0:4920,scale=4000:-1:flags=area" $Q "$O/3_posters_bags_cards.jpg"
$FF -i $T/side_a_atlas_b.png -vf "scale=3000:-1:flags=area" $Q "$O/4_spines_labels.jpg"
$FF -i $T/side_a_atlas.png -vf "crop=8190:4914:0:0,scale=640:384:flags=area,scale=2560:-1:flags=neighbor" $Q "$O/5_fronts_64px.jpg"   # as small as they get in the wide view, enlarged four times
S=($(ls $H/*_front.jpg | sed 's/_front.jpg//')); I=(); F=""; n=0
for s in "${S[@]}"; do for p in front back inner label; do I+=(-i "${s}_$p.jpg"); F+="[$n]scale=480:480:flags=area[v$n];"; n=$((n + 1)); done; done
for r in 0 1 2 3 4 5; do for k in 0 1 2 3 4 5 6 7; do F+="[v$((r * 8 + k))]"; done; F+="hstack=8[r$r];"; done
$FF "${I[@]}" -filter_complex "${F}[r0][r1][r2][r3][r4][r5]vstack=6" $Q "$O/6_heroes.jpg"; ls -la "$O"
