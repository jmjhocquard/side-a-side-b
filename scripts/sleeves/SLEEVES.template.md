# The record sleeves, version 3

120 invented releases ({{RECORDS}} records, {{TRACKS}} tracks) on 13 invented labels. 60 have a front cover; the other 60 are the back catalogue, known by spine and reverse side. Artist, title, label, number, year, tracks, times and credits come from one place (`scripts/sleeves/catalogue.js` and `releases.js`) and are the same on front, back, spine, centre label and inner sleeve.

This file is written by `node scripts/sleeves/make_doc.mjs`. Do not edit it by hand.

## Files

| File | Size | Holds |
|---|---|---|
| `blender/textures/side_a_atlas.png` | 8192 x 8192 | 60 fronts at 819 px, 8 posters, 2 window labels, inner sleeve, 13 seven-inch company bags and their 13 labels, 15 cards, menu, 3 flyers |
| `blender/textures/side_a_atlas_b.png` | 4096 x 4096 | 120 spines, 15 centre labels |
| `blender/textures/side_a_atlas_c.png` | 4096 x 7680 | 120 reverse sides at 512 px |
| `blender/textures/atlas_map.json` | | place of everything on the three sheets |
| `blender/textures/heroes/` and `heroes.json` | front and back 2048, inner and label 1024, spine 4096 x 66 | 12 releases for close views |

`atlas_map.json` keeps all keys of version 2. New: `company` (13 bags, order of the labels below), `companies` (name, Japanese name, genre, city), `b.label_titles` (title index of each centre label), and per title `year`, `discs`, `minutes`. Centre labels 0 to 11 show one record of labels 0 to 11, 12 shows title 3, 13 shows title 1, 14 belongs to Narrow Margin. The company bags carry the label of a seven-inch record inside the 88 mm hole, because the bag is one flat surface in the model.

Added for the shop:

| Key | Format | Meaning |
|---|---|---|
| `labels45` | 13 x `[x, y, w, h]` in pixels of sheet A, 400 x 400, same order as `company` | label of a seven-inch record: one song, 45 rpm, in the singles colours of the house. Label `k` is the one that shows in bag `k` |
| `yen` | 60 integers | price of titles 0 to 59 in yen. The Tsuribashi paper bands, the ticket on YK-113, the Yako reverse sides and the counter card for *Both Sleeves* print the same prices |
| `sticker` | 60 strings, `tl`, `tr`, `bl` or `br` | corner of the front where a price sticker of up to 5 cm hides no words. `proof.html?i=0-59&sticker=1` draws it |

## How it is printed

`bash scripts/make_atlas.sh` prints everything with headless Chrome into a staging folder, checks it, and replaces the set in `blender/textures` only if the check passes. It needs node 22 or newer, Chrome and ffmpeg. With `STAGE=folder ... --check` nothing is installed.

- `press.js` is the press: paper relief and fibres (coated, uncoated, board, brown paper, chip board, sugar paper, newsprint, washi), one film per ink, overprint, misregistration, dot screens, photocopier, rubber stamp. Each sleeve names its stock and its inks and has its own dust and wear; there is no filter laid over all of them.
- `plates.js` separates a drawing into one plate per spot ink. Full-colour sleeves are printed as offset on their stock.
- `covers_a.js` to `covers_f.js` and `covers_kept.js` hold the 60 fronts, `house.js` the reverse sides, centre labels and bags of the 13 labels, `heroes.js` the hero set, `sheet.js` the layout.
- `bash scripts/sleeves/contact.sh` makes the overview pictures in `scripts/sleeves/contact`.
- `proof.html?i=0-5&px=819&cols=3` shows any sleeve; `&what=back`, `spine`, `label`, `single`, `bag`, `poster` and `inner` show the rest.

## What the backs say

Every back has the track list, times, credits, number, year and town. A line of text comes on top of that only where the band or the label had something to say; {{PLAIN}} of the 120 have none, and their layout closes the gap. Notes are in Italian on Notte Bianca, in German on Depot 12, in Japanese on Yako and in English on the other labels.

## Hero releases

| Index | Files | Release | Number |
|---|---|---|---|
{{HEROES}}

## The 60 fronts and the back catalogue

"Kept" means the design existed in version 2 and has been separated and printed again. All others are new or redrawn for version 3. The back catalogue shares the reverse-side design of its label.

{{FRONT}}

## Where the pictures come from

No picture was downloaded, bought or made with an image generator. Drawings, textures and light effects are computed by the scripts in `scripts/sleeves`. Photographs are renders made for this project with Blender and Cycles:

| Photographs | Made by | Printed on |
|---|---|---|
| lanterns, swivel, curtain, blocks, desk (in `scripts/sleeves/photos`) | `studio.py` | TB-1415, STAIR 4, hm 23, sa 06, S9-020 |
| straps, roof, duo, crossing | `studio.py` | TB-1407, 1420, 1412, 1423 and Tsuribashi reverse sides |
| lane, street, doors, eggs, mats, cups, shed | `studio.py` | YK-110, SP 09, STAIR 7, sa 08, US-10, TB-1401, US-19; cups and shed also on reverse sides, shed on a flyer |
| bass, kit, stylus, stairs, wheel, tiles, cup | `make_photos.py`, inside the version 2 model | reverse sides, one poster |
| sea, ridges, windows, cloth, glasses | `make_photos.py`, small scenes | one poster, reverse sides, hm 24 |
| lantern | `make_photos.py` | back of TB-1420 |
| noren, canopy | `make_photos.py` | not printed any more, kept for the archived version 2 sheets |

All other photographs are in `assets/photos`. The `lanterns.jpg` there is an older print of the same scene and is not used.

People are drawn, seen from behind or in silhouette, or invented (hm 29). None is a likeness of a real person. Tide table, timetable, tickets, letters and stamps are invented and show no real company or authority; some place names in them are real (Leipzig stops, Port Chalmers, Lyttelton).

## Names

Artist and label names were compared with MusicBrainz (exact name, 24 December 2026). Names that matched a real act or label were changed: The Moth Lantern became Halogen Sleep, Gianni Luce became Renzo Fanale, the label Marginalia became Narrow Margin. Club Sandwich became Hotel Paternoster. Four one-word names were lengthened because they are too common: Relay Cabinet, Duca Minore, Inga Farrow, 北口楽団. The names now in use had no exact match. That is a check of one database, not a trademark search. City names give the labels a home; the labels are not real. Track titles were not checked.

## Type

All type is set in fonts under the SIL Open Font License 1.1; each folder in `assets/fonts` holds its licence.

| Folder | Copyright line of the licence file |
|---|---|
{{FONTS}}
