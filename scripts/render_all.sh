#!/usr/bin/env bash
# Final renders, one GPU job after the other, all from one saved scene. Stop it at any time: started again, it skips what exists.
#   bash scripts/render_all.sh [stills|loop|doors|showcase|walkthrough ...]        no argument: everything
set -uo pipefail; cd "$(dirname "$0")/.."
BL="${BLENDER:-blender}"; F=animation/frames; Q='SHOT|RENDERED|FRAMES|FAIL|Error|Traceback'
run() { "$BL" -b "$1" --python-exit-code 1 "${@:2}" 2>&1 | { grep -aE "$Q" || true; } | { grep -v CUEW || true; } || { echo "== STOPPED: $1"; exit 1; }; }
for k in ${@:-stills loop doors showcase walkthrough}; do echo "== $k $(date +%H:%M:%S)"; case $k in
  stills) RESUME=1 run blender/side_a.blend -P scripts/view.py -- renders 192 1 ALL $(for c in Hero Section Side_B_Section Street Street_Corner Entrance Rear Shop Hall Ledges Loft Loft_Listener; do echo $c:night; done);;
  loop) CAMERA=CAM_Loop run blender/side_a.blend -P scripts/render_frames.py -- $F/loop 1920 1080 96 1 216;;
  doors) run blender/side_a_doors.blend -P scripts/render_frames.py -- $F/doors 1280 720 48;;
  showcase) run blender/side_a_showcase.blend -P scripts/render_frames.py -- $F/showcase 1920 1080 48;;
  walkthrough) run blender/side_a_walkthrough.blend -P scripts/render_frames.py -- $F/walkthrough 1600 900 32;;
esac; done; echo "== done $(date +%H:%M:%S)"
