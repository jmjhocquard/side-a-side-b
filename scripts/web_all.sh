#!/usr/bin/env bash
# The browser version from the model to the finished folder "site".   bash scripts/web_all.sh [samples per texel]
# BLENDER = path of blender 5.3, NODE_PATH_WEB = folder whose node_modules holds @gltf-transform/{core,extensions,functions} and meshoptimizer, WORK = folder for the large intermediate files
set -euo pipefail; cd "$(dirname "$0")/.."; SPP=${1:-512}; BL=${BLENDER:-blender}; PY=${BLENDER_PYTHON:-python}; WORK=${WORK:-build_web}; mkdir -p "$WORK" site/data; one() { "$BL" -b "$@" 2>&1 | grep -aE "^(WEB|LOOK|NAV|SCENE)|Error|line [0-9]+" | cut -c1-300; }
SIDE_A_LOD=web SIDE_A_OUT=web_lod.blend one --factory-startup -P scripts/build.py
one blender/web_lod.blend -P scripts/web_bake.py -- "$WORK" "$SPP"; one blender/web_lod.blend -P scripts/web_look.py -- "$WORK" 256; one blender/web_lod.blend -P scripts/web_nav.py -- site/data/walk.json; one blender/web_lod.blend -P scripts/web_cut.py -- "$WORK"
rm -f site/data/*.glb site/data/*.webp; "$PY" -X utf8 scripts/web_pack.py "$WORK" site/data; node scripts/web_compress.mjs site/data; python -X utf8 scripts/make_site.py
