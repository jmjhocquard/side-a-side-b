# SIDE A / SIDE B

A Japanese record shop with a listening loft above it and a small jazz bar in the basement, drawn at human scale and built in Blender 5.3 from Python scripts.

![The whole house, cut along the right-hand wall](site/stills/Hero.webp)

**See it: https://jmjhocquard.github.io/side-a-side-b/** The browser version lets you turn the house, cut it at any height, walk through every floor by day or night and open the record covers.

This is **version 3**. Versions 1 and 2 were rebuilt because people could not have used them; they are kept in the folder `archive/` of the project, which is not part of the public repository. Apart from the two pictures below, nothing in this README, in `renders/`, `animation/`, `exports/` or `site/` shows an older version.

| Version 1, archived | Version 2, archived | Version 3, current |
|---|---|---|
| ![](docs/versions/v1_hero.png) | ![](docs/versions/v2_hero.png) | ![](site/stills/Hero_s.webp) |
| shop box without a usable basement | 7.0 x 4.5 m inside, bar and stairs too narrow | 9.6 x 16.0 m inside, every way drawn around people |

## The house

| Level | What is there |
|---|---|
| **SIDE A**, 0.00 m | Record shop: two browser islands with 1.45 m and 1.70 m aisles, listening bar at the street window with one low place, singles corner, checkout with a low part, stock room, delivery door to the lane |
| **Listening loft**, +3.10 m | Two loudspeakers, sofa, tatami platform, headphone desk, view down into the shop |
| **SIDE B**, -3.45 m | Bar with a 1.29 m work aisle, banquette and tables for 20, standing room for 14, stage of 4.68 x 3.00 m, selector's desk, washroom, accessible WC, green room, sunken court with the second way out |

All floors share one stair core beside the street door, so the bar can open while the shop is closed. A platform lift joins SIDE A and SIDE B.

| | |
|---|---|
| ![Shop](site/stills/Shop_s.webp) | ![Loft](site/stills/Loft_Listener_s.webp) |
| ![SIDE B](site/stills/Venue_s.webp) | ![Bar](site/stills/Bar_s.webp) |

Plans, sections and circulation drawings are in [`docs/v3/drawings`](docs/v3/drawings). The figures and their sources are in [`docs/v3/DESIGN.md`](docs/v3/DESIGN.md), the 120 releases in [`docs/v3/SLEEVES.md`](docs/v3/SLEEVES.md), the reviews and what was corrected in [`docs/v3/REVIEWS.md`](docs/v3/REVIEWS.md).

## What was checked, and what was not

- `scripts/check_plan.py` checks the drawing: clear widths, door swings, stairs, reach, sight lines, hand figures for the seven main members. Result: [`docs/v3/plan_check.json`](docs/v3/plan_check.json).
- `scripts/walk_test.py` moves solid bodies of six sizes and a wheelchair through the finished model along 27 routes in steps of 4 cm, with all doors moving, the furniture as drawn, in use, and set for a concert. Nothing that stands in the way is left out. Result: [`docs/v3/walk_test.json`](docs/v3/walk_test.json).
- `scripts/clash_check.py` looks for things that cut into each other, `scripts/verify_glb.py` opens the exported GLB again (all eleven GLB files also pass the [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator) 2.0.0-dev.3.10 without an error or a warning; it does not look inside the parts packed with Meshopt or Draco), `scripts/web/test.mjs` uses the web page in Chromium, Firefox and WebKit, `scripts/web/test_edges.mjs` checks what happens with lost files, lost graphics, an old browser, the keyboard, touch and small screens, and `scripts/web/test_devices.mjs` makes the whole visit on six phone and tablet screens and plays every film: picture, sound, jumping, end. Results for the public page: [`docs/v3/web_test.json`](docs/v3/web_test.json). Phones and tablets were simulated, not tested as real devices, and WebKit on Windows is not Safari on an iPhone.

**It is a design for a model, not a certified building.** No engineer or authority has checked it. The lift does not reach the loft. The stage has steps and no ramp. The sizes were compared with published planning figures; that is not proof that they meet a building code.

## Files

| Path | Contents |
|---|---|
| `blender/side_a.blend` | The scene, with numbered collections and packed artwork |
| `blender/side_a_walkthrough.blend`, `_showcase.blend`, `_doors.blend` | The same scene with the cameras of each film; not in the release, `scripts/make_*.py` makes each one from `side_a.blend` in a few minutes |
| `renders/` | Every still camera by day, the house, the street and the rooms with daylight also by night (`*_night.png`) |
| `animation/` | `showcase.mp4` (one minute, music), `walkthrough.mp4` (one walk through all floors; still to be rendered, not in the release yet), `loop.mp4` (9 s, seamless, silent), `loop_music.mp4`, `doors.mp4` |
| `exports/` | `side_a_side_b.glb` and a Draco-compressed copy, with one looping clip |
| `site/` | The browser version, ready to be served as static files |
| `docs/v3/` | Plans, sections, checks, reviews, sleeve list |
| `audio/source/` | The original recordings with their licence; `scripts/make_audio.sh` cuts them for the films |
| `scripts/` | Everything needed to make all of the above |

`blender/`, `renders/`, `animation/` and `exports/` are too large for the repository. Their contents are attached to its [release](https://github.com/jmjhocquard/side-a-side-b/releases): the scene, both GLB files, the films, `stills.zip` with every picture in full size, and `print_sheets.zip`, to be unpacked in `blender/` (it brings its own folder `textures`).

The folders with pictures, models and film frames carry the revision of the scene they were made from (`revision.txt`), and the scripts refuse to mix revisions. The page names it in its last line.

## Build it again

Blender 5.3, ffmpeg, Inkscape and Python 3 with NumPy are needed; for the browser version also Node 22 with `@gltf-transform/core`, `@gltf-transform/extensions`, `@gltf-transform/functions` and `meshoptimizer`.

```bash
bash scripts/drawings.sh                                             # checks the plan and draws the sheets
blender -b --factory-startup -P scripts/build.py                     # blender/side_a.blend, about 90 s
blender -b blender/side_a.blend -P scripts/walk_test.py -- docs/v3/walk_test.json
for f in walkthrough showcase doors; do blender -b blender/side_a.blend -P scripts/make_$f.py; done
BLENDER=blender bash scripts/render_all.sh                           # stills and film frames, several hours on one GPU
bash scripts/make_audio.sh; blender -b blender/side_a_walkthrough.blend -P scripts/make_titles.py; bash scripts/make_films.sh
BLENDER=blender BLENDER_PYTHON=... NODE_PATH_WEB=... bash scripts/web_all.sh      # the browser version in site/
blender -b blender/web_lod.blend -P scripts/export_glb.py; blender -b --factory-startup -P scripts/verify_glb.py
node scripts/web/serve.mjs site 8123                                 # look at it on http://127.0.0.1:8123
node scripts/web/poster.mjs http://127.0.0.1:8123/ site/media        # start picture, needs Playwright in NODE_PATH_WEB
node scripts/web/test_edges.mjs http://127.0.0.1:8123/ firefox       # or chromium, webkit
node scripts/web/test_devices.mjs http://127.0.0.1:8123/ OUT firefox   # phones, tablets, films
```

The covers are printed separately by `scripts/make_atlas.sh` (needs Chrome); the finished sheets are in `print_sheets.zip`.

`scripts/plan.py` holds every measurement. The drawings, the model, the walk test and the captions of the films all read it.

## How the browser version works

The page does not light the house. Cycles does that once for day and once for night (`scripts/web_bake.py`); large surfaces get light maps, small parts carry their light at the corners. A light map is stored as a grey picture: brightness on top, tint below it at half the size, and a small strip with the fine steps that eight bits lose. Compressed as a colour picture, light on strongly coloured walls turned grainy. The page mixes the two, adds wood grain, tiles and reflections in one shader and ends in the same AgX transform as the renders. The places where a visitor can walk are computed from the finished model (`scripts/web_nav.py`), and the solid parts of a wall that is cut open come from its cross-section (`scripts/web_cut.py`). The page loads nothing from other servers and stores nothing.

What the exports leave out: the procedural materials become plain colours in the GLB, and lights are not included. In the browser version glass does not bend light and lamps do not cast new shadows when a door moves.

## Music

*Balada a la Esllingtraytonhorn* and *Lovers Again* by the **Leandro Perpiñán Quartet** (2012): Leandro Perpiñán, tenor saxophone and compositions; Carlos Bermudo, guitar; Javier Delgado, double bass; Nacho Megina, drums. [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), from [Jamendo](https://www.jamendo.com/album/109284/leandro-perpinan-quartet) through the [Internet Archive](https://archive.org/details/jamendo-109284). Cut to length, faded and levelled only.

## Credits and licences

House, furniture, covers, signs and films are original. All bands, labels, titles and events are invented. The photographs on the covers are renders of 3D scenes made for this project. Typefaces are used under the SIL Open Font License; each one lies with its licence in `assets/fonts`, except Noto Sans CJK, which comes with Blender; its licence is there too. three.js, meshoptimizer and glTF Transform are under the MIT licence.

The program code of the page is under the MIT licence; the building, the covers, the pictures and the files that make them are not free to reuse, see [LICENSE](LICENSE) and [LICENSE-ARTWORK.md](LICENSE-ARTWORK.md).
