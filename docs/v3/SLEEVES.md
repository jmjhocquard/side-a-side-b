# The record sleeves, version 3

120 invented releases (144 records, 810 tracks) on 13 invented labels. 60 have a front cover; the other 60 are the back catalogue, known by spine and reverse side. Artist, title, label, number, year, tracks, times and credits come from one place (`scripts/sleeves/catalogue.js` and `releases.js`) and are the same on front, back, spine, centre label and inner sleeve.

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

Every back has the track list, times, credits, number, year and town. A line of text comes on top of that only where the band or the label had something to say; 39 of the 120 have none, and their layout closes the gap. Notes are in Italian on Notte Bianca, in German on Depot 12, in Japanese on Yako and in English on the other labels.

## Hero releases

| Index | Files | Release | Number |
|---|---|---|---|
| 3 | `lantern-street` | Kido Quartet, *Lantern Street* | TB-1415 |
| 5 | `left-hand-only` | Noriko Hama, *Left Hand Only* | TB-1410 |
| 7 | `water-for-the-long-table` | Josephine Adair, *Water for the Long Table* | OG-04 |
| 13 | `estuary-tables` | Hollis Fen, *Estuary Tables* | lt 18 |
| 15 | `voltage-diary` | Ada Brink, *Voltage Diary* | SP 03 |
| 18 | `secondo-piano` | Duca Minore, *Secondo Piano* | NB 95 |
| 25 | `points-failure` | Night Tram, *Points Failure* | D12.04 |
| 30 | `boiling-point-dub` | King Kettle, *Boiling Point Dub* | S9-017 |
| 35 | `deposit-not-returned` | Grey Tenants, *Deposit Not Returned* | STAIR 2 |
| 40 | `no-vacancy-glow` | Pale Motel, *No Vacancy Glow* | hm 29 |
| 43 | `both-sleeves` | Cardigan Weather, *Both Sleeves* | sa 05 |
| 51 | `natsu-no-kippu` | マリン通り, *夏の切符* | YK-113 |

## The 60 fronts and the back catalogue

"Kept" means the design existed in version 2 and has been separated and printed again. All others are new or redrawn for version 3. The back catalogue shares the reverse-side design of its label.

### Tsuribashi 吊橋, Tokyo (`jazz`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 0 | TB-1401 | Asano Trio | Second Cup | 2014 | 1 | 38 | Two coffee cups seen from above, blue duotone, paper band. Photograph [cups] |  |
| 1 | TB-1407 | Kido Quartet | The Last Train Is Also a Song | 2016 | 1 | 39 | Swaying straps in the last train, red duotone, yellow band. Photograph [straps] |  |
| 2 | TB-1412 | Asano / Lind | Duo at Side B | 2018 | 1 | 37 | Double bass leaning on an upright piano, black and white, green band. Photograph [duo] |  |
| 3 | TB-1415 | Kido Quartet | Lantern Street | 2019 | 2 | 61 | A row of paper lanterns with the name of the street, amber duotone. Photograph [lanterns] | hero |
| 4 | TB-1420 | Asano Trio | Rain on Tiles | 2021 | 1 | 37 | Wet roof tiles, blue duotone, drawn rain. Photograph [roof] |  |
| 5 | TB-1410 | Noriko Hama | Left Hand Only | 2017 | 1 | 34 | A left hand in one brush line on washi, red seal. Drawn | hero |
| 6 | TB-1423 | Tobari Octet | Rain or Shine | 2022 | 1 | 41 | Eight people and seven umbrellas on a crossing, one yellow overprint, silver band. Photograph [crossing] |  |

Back catalogue: 60 *Ashtray Waltz*, Asano Trio, TB-1403, 2015; 61 *Platform Seven*, Kido Quartet, TB-1404, 2015; 62 *Eight Coats*, Tobari Octet, TB-1409, 2017; 63 *Borrowed Piano*, Noriko Hama, TB-1417, 2020; 64 *Second Night*, Asano / Lind, TB-1418, 2020.

### Open Gate Cooperative, Detroit (`spiritual`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 7 | OG-04 | Josephine Adair | Water for the Long Table | 1975 | 1 | 39 | Twelve pairs of hands at one table, two-colour woodcut. Drawn cut by cut | hero |
| 8 | OG-07 | Morning Council | Eleven Breaths | 1977 | 2 | 69 | Eleven strips of a pieced quilt with hand stitches and a sewn label. Computed cloth |  |
| 9 | OG-01 | The Ferris Quintet | Take the Stairs | 1974 | 1 | 40 | The title runs down a stairwell seen from the top, five heads on the landings. Drawn, letterpress |  |
| 10 | OG-05 | The Ferris Quintet | Five Past Nine | 1975 | 1 | 40 | A clock with two wood-type numerals; the hands overprint. Drawn, letterpress |  |
| 11 | OG-06 | Miles Overduin | Blue Receipt | 1976 | 1 | 40 | The track list as a guest check: blue form, handwriting, a violet register total. Drawn |  |

Back catalogue: 65 *Carry the Chairs*, Josephine Adair, OG-02, 1974; 66 *First Light Committee*, Morning Council, OG-03, 1975; 67 *Rent Party Hymn*, The Ferris Quintet, OG-09, 1978; 68 *Keys in the Soup*, Miles Overduin, OG-10, 1978; 69 *Salt and Candle*, Cora Whitlock, OG-11, 1979.

### Low Tide Editions, Whitstable (`ambient`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 12 | lt 03 | Komorebi System | Low Canopy | 2009 | 1 | 45 | Fern and beech leaves as a sun print with brushed edges. Drawn, computed exposure |  |
| 13 | lt 18 | Hollis Fen | Estuary Tables | 2014 | 2 | 78 | A month of tide tables, one high water marked. Numbers computed for an invented place | hero |
| 14 | lt 24 | Inga Farrow | Snow Day Loops | 2017 | 1 | 43 | Blind embossing: boots, a dog and one bird cross the snow. Computed relief |  |

Back catalogue: 70 *Harbour Light*, Inga Farrow, lt 05, 2010; 71 *Moss Index*, Komorebi System, lt 09, 2011; 72 *A Room With Rain*, Dot Garden, lt 13, 2012; 73 *Saltmarsh, Walking*, Hollis Fen, lt 15, 2013; 74 *Long Shade*, Dot Garden, lt 20, 2015; 75 *Pond, Late*, Komorebi System, lt 27, 2018.

### Signal Pantry, Malmö (`electronic`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 15 | SP 03 | Ada Brink | Voltage Diary | 1998 | 1 | 43 | A filled-in patch sheet for an invented synthesiser, punched for a ring binder. Drawn, ball pen | hero |
| 16 | SP 06 | Tone Cupboard | Eleven Doors | 2001 | 1 | 45 | Eleven die-cut doors that open one after the other over an inner sleeve. Drawn |  |
| 17 | SP 09 | Masato Ebina | Tape Shrinkage | 2004 | 1 | 37 | A shopping street stretched like a slipping tape, brown on pink. Photograph [street] |  |

Back catalogue: 76 *Cutlery Drawer*, Tone Cupboard, SP 01, 1997; 77 *Fridge, Humming*, Ada Brink, SP 02, 1997; 78 *Wow and Flutter*, Masato Ebina, SP 05, 2000; 79 *Wednesday Oscillator*, Ada Brink, SP 07, 2002; 80 *Shelf Life*, Tone Cupboard, SP 08, 2003; 81 *Splice*, Masato Ebina, SP 11, 2006.

### Notte Bianca, Rimini (`house`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 18 | NB 95 | Duca Minore | Secondo Piano | 1989 | 2 | 54 | Floor plan of a flat with the dance steps of twenty-seven guests. Drawn | hero |
| 19 | NB 90 | Renzo Fanale | Motorino a Mezzanotte | 1987 | 1 | 25 | A moped lamp lights only the title. Drawn, sprayed grain |  |
| 20 | NB 77 | Marisol & the Lights | Stay for the Sunrise | 1983 | 1 | 26 | Empty tables from above at first light, two people left. Drawn | kept |
| 21 | NB 92 | Hotel Paternoster | Cha Cha Elevator | 1988 | 1 | 33 | Couples dance in the cabins of a paternoster lift. Drawn, spot colours |  |
| 22 | NB 88 | Duca Minore | Piano Nobile | 1986 | 1 | 25 | The front of a house as one octave: white keys are the wall, black keys the shutters, one is open. Drawn |  |
| 23 | NB 97 | Big Ladle | Gravy Train | 1990 | 2 | 41 | A dinner plate from above; the gravy is a railway that ends at a tomato. Drawn, three spot colours |  |

Back catalogue: 82 *Terrazza*, Duca Minore, NB 75, 1982; 83 *Pool Towel*, Hotel Paternoster, NB 79, 1984; 84 *Taxi Perfume*, Marisol & the Lights, NB 86, 1985; 85 *Gelato alle Tre*, Renzo Fanale, NB 93, 1988.

### Depot 12, Leipzig (`techno`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 24 | D12.09 | Relay Cabinet | Normally Open | 1996 | 1 | 24 | Plain black disco bag worn by a record, with an orange circuit sticker. Computed wear |  |
| 25 | D12.04 | Night Tram | Points Failure | 1994 | 1 | 27 | A departure board with struck services in orange. Set type | hero |
| 26 | D12.02 | Night Tram | Terminus | 1993 | 1 | 27 | Large 02 on grey board with an orange notice. Set type | kept |
| 27 | D12.01 | Night Tram | Overhead Wire | 1993 | 1 | 25 | Fifteen wires, one of them live. Drawn | kept |
| 28 | D12.08 | Relay Cabinet | Contact / Coil | 1995 | 2 | 29 | Two columns of bars, open against closed. Drawn | kept |
| 29 | D12.11 | Night Tram | Quiet Car | 1997 | 1 | 26 | Seat cloth of a tram, woven with speech bubbles that say nothing, and an enamel plate. Computed weave |  |

Back catalogue: 86 *Latch*, Relay Cabinet, D12.03, 1994; 87 *Rail Grinder*, Night Tram, D12.06, 1995; 88 *Kleingeld*, Kasse 4, D12.07, 1995; 89 *Pfand*, Kasse 4, D12.10, 1996.

### Substation Nine, Bristol (`dub`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 30 | S9-017 | King Kettle | Boiling Point Dub | 1980 | 1 | 30 | Sign-painted bubble letters and a kettle on brown paper. Drawn, brush inks | hero |
| 31 | S9-014 | Substation Allstars | Fuse Box | 1979 | 1 | 30 | One wood-type line printed nine times without new ink. Letterpress |  |
| 32 | S9-020 | Substation Allstars | Nine Versions | 1981 | 1 | 34 | A mixing desk in two colours, nine channels named on marker tape. Photograph [desk] |  |
| 33 | S9-004 | Kissaten Dub | Dark Roast | 1977 | 2 | 38 | Cup rings on grey-brown chip board, rubber stamps, the character for "strong". Drawn, computed stains |  |
| 34 | S9-015 | Sento Club | Tile Echo | 1979 | 1 | 33 | Bath-house tiles that thin out like an echo. Drawn | kept |

Back catalogue: 90 *Second Pour*, Kissaten Dub, S9-006, 1977; 91 *Cold Plunge*, Sento Club, S9-011, 1978; 92 *Spring Tank Street*, Substation Allstars, S9-013, 1979; 93 *Lid Off*, King Kettle, S9-022, 1982.

### Cold Stair, Leeds (`postpunk`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 35 | STAIR 2 | Grey Tenants | Deposit Not Returned | 1980 | 1 | 25 | A typed letter to a landlord, photocopied and stamped. Set type, photocopier | hero |
| 36 | STAIR 7 | The Handrails | Lift Out of Order | 1981 | 1 | 22 | A notice taped to a steel lift door. Photograph [doors], colour |  |
| 37 | STAIR 4 | Concrete Swim | Exit Interview | 1980 | 1 | 21 | An empty swivel chair behind a desk, coarse halftone on pink. Photograph [swivel] |  |
| 38 | STAIR 6 | Grey Tenants | Minor Works | 1981 | 2 | 29 | A staircase drawing with title block. Drawn | kept |

Back catalogue: 94 *Shallow End*, Concrete Swim, STAIR 3, 1980; 95 *Boiler Room Minutes*, Grey Tenants, STAIR 5, 1981; 96 *Mind Your Head*, The Handrails, STAIR 8, 1982; 97 *Rising*, Damp Course, STAIR 10, 1982; 98 *Verruca Sock*, Concrete Swim, STAIR 11, 1983.

### Hush Mitten, Reading (`shoegaze`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 39 | hm 23 | Halogen Sleep | Slow Shutter | 1991 | 1 | 40 | One kitchen in an eight-second exposure: the chair keeps still, the curtain does not. Photograph [curtain], colour, white border |  |
| 40 | hm 29 | Pale Motel | No Vacancy Glow | 1992 | 1 | 42 | A sleeping face in four coarse screens. Invented face, drawn as tone and separated | hero |
| 41 | hm 24 | Pale Motel | Sugarglass | 1991 | 1 | 33 | Glasses in evening sun, double exposed. Photograph [glasses] | kept |
| 42 | hm 27 | Halogen Sleep | Every Window at Once | 1992 | 1 | 43 | One building exposed seven times on one frame. Computed light |  |

Back catalogue: 99 *Ice Bucket*, Pale Motel, hm 26, 1991; 100 *Dimmer*, Halogen Sleep, hm 32, 1993; 101 *Long Exit Ramp*, Pale Motel, hm 34, 1994; 102 *Warm Bulb, Cold Room*, Halogen Sleep, hm 36, 1994.

### Soft Address, Ghent (`dreampop`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 43 | sa 05 | Cardigan Weather | Both Sleeves | 1987 | 2 | 45 | The sleeve is a knitted jumper; the band name is sewn on. Every stitch computed from a chart | hero |
| 44 | sa 08 | Softboiled | Egg Timer | 1988 | 1 | 33 | Eggs, an egg cup and a sand timer on lilac satin. Photograph [eggs], colour |  |
| 45 | sa 06 | Lido Hours | Swim Team | 1987 | 1 | 35 | Eight starting blocks at an empty pool, lettering made of lane lines. Photograph [blocks], three spot colours |  |

Back catalogue: 103 *Toast Soldiers*, Softboiled, sa 02, 1986; 104 *Loose Button*, Cardigan Weather, sa 03, 1986; 105 *Towel on the Rail*, Lido Hours, sa 04, 1987; 106 *Four Minutes*, Softboiled, sa 10, 1989; 107 *Wash Cold*, Cardigan Weather, sa 11, 1990.

### Umbrella Stand, Dunedin (`indie`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 46 | US-10 | The Spare Keys | Under the Mat | 1998 | 1 | 37 | Twelve doormats, flash photographs on a grey album page. Photographs [mats], colour |  |
| 47 | US-13 | Postcard Club | Wrong Address | 2000 | 1 | 37 | A postcard forwarded four times. Drawn, ball pen and stickers |  |
| 48 | US-11 | Good Dog Theo | Long Walk, Short Lead | 1999 | 2 | 31 | A dog and far too much lead. Drawn, silk screen | kept |
| 49 | US-08 | Salt Radio | Kelp | 1997 | 1 | 35 | A nature print: one kelp plant inked and pressed on newsprint, the title stamped. Computed ink |  |
| 50 | US-19 | The Spare Keys | Bike Shed | 2003 | 1 | 33 | Bicycle against corrugated iron, green duotone, painted letters. Photograph [shed] |  |

Back catalogue: 108 *Every Stick*, Good Dog Theo, US-03, 1995; 109 *Spare Batteries*, Salt Radio, US-07, 1996; 110 *Wish You Were Louder*, Postcard Club, US-16, 2001; 111 *Someone Else’s Kettle*, The Spare Keys, US-21, 2004.

### Yako 夜行, Yokohama (`citypop`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 51 | YK-113 | マリン通り | 夏の切符 | 1982 | 1 | 37 | A clipped child ticket to the sea, one way. Set type on security paper | hero |
| 52 | YK-118 | 真夜中冷房 | 製氷機 | 1983 | 1 | 36 | A hotel corridor with an ice machine at the end. Drawn, airbrush |  |
| 53 | YK-110 | 港の灯 | 帰り道 | 1982 | 2 | 39 | Walking home under the wires, blue print. Photograph [lane] |  |
| 54 | YK-104 | 北口楽団 | 雨 | 1981 | 1 | 36 | One umbrella in vertical rain on washi. Drawn | kept |

Back catalogue: 112 *始発*, 港の灯, YK-107, 1981; 113 *回転扉*, 電気茶会, YK-115, 1983; 114 *最終フェリー*, マリン通り, YK-120, 1984; 115 *非常階段*, 真夜中冷房, YK-123, 1985.

### Narrow Margin, Lisbon (`experimental`)

| No. | Number | Artist | Title | Year | LPs | Min | Front | |
|---|---|---|---|---|---|---|---|---|
| 55 | m/04 | Quiet Office | Radiator Pieces | 2006 | 1 | 39 | A rubbing of a cast-iron radiator, taped title. Computed graphite |  |
| 56 | m/07 | Paper Motor | Staple | 2008 | 1 | 40 | Grey board, one fold, two staples, one orange line. Computed relief |  |
| 57 | m/11 | Index Cards | Errata | 2011 | 1 | 35 | A list of corrections, itself corrected. Set type, red pencil | kept |
| 58 | m/08 | Index Cards | Score for Nine Chairs | 2009 | 2 | 61 | Graphic score with a line for each chair. Drawn | kept |
| 59 | m/05 | Paper Motor | Bone Folder | 2007 | 1 | 37 | A bone folder has rubbed its own shape into mustard sugar paper. Computed burnish |  |

Back catalogue: 116 *See Also*, Index Cards, m/01, 2004; 117 *Extractor Fan*, Quiet Office, m/06, 2008; 118 *Guillotine*, Paper Motor, m/12, 2012; 119 *Blank Side*, Index Cards, m/13, 2013.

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
| abrilfatface | Copyright (c) 2011, TypeTogether (www.type-together.com) |
| anton | Copyright 2020 The Anton Project Authors (https://github.com/googlefonts/AntonFont.git) |
| archivo | Copyright 2020 The Archivo Project Authors (https://github.com/Omnibus-Type/Archivo) |
| bevan (new) | Copyright 2016 The Bevan Project Authors (https://github.com/googlefonts/BevanFont) |
| bodonimoda (new) | Copyright 2020 The Bodoni Moda Project Authors (https://github.com/indestructible-type/Bodoni) |
| bowlbyone | Copyright (c) 2011 by vernon adams (vern@newtypography.co.uk) |
| caveat | Copyright 2014 The Caveat Project Authors (https://github.com/googlefonts/caveat) |
| chango (new) | Copyright (c) 2011 Fontstage (info@fontstage.com), with Reserved Font Names, 'Chango' |
| courierprime (new) | Copyright 2015 The Courier Prime Project Authors (https://github.com/quoteunquoteapps/CourierPrime). |
| delagothicone | Copyright 2020 The Dela Gothic Project Authors (https://github.com/syakuzen/DelaGothic) |
| dmserifdisplay | Copyright 2014-2018 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'. All Rights Reserved. Source is a trademark of Adobe in the Uni... |
| dotgothic16 (new) | Copyright 2020 The DotGothic16 Project Authors (https://github.com/fontworks-fonts/DotGothic16) |
| fraunces | Copyright 2018 The Fraunces Project Authors (https://github.com/undercasetype/Fraunces) |
| ibmplexsanscondensed (new) | Copyright © 2017 IBM Corp. with Reserved Font Name "Plex" |
| jost | Copyright 2020 The Jost Project Authors (https://github.com/indestructible-type) |
| kaushanscript (new) | Copyright (c) 2011, Pablo Impallari (www.impallari.com, impallari@gmail.com) |
| limelight | Copyright (c) 2011 by Sorkin Type Co (www.sorkintype.com) |
| monoton (new) | Copyright (c) 2011 by vernon adams (vern@newtypography.co.uk) |
| nanumpenscript (new) | Copyright (c) 2010, NHN Corporation (http://www.nhncorp.com) |
| newsreader (new) | Copyright 2020 The Newsreader Project Authors (http://github.com/productiontype/Newsreader) |
| reeniebeanie (new) | Copyright (c) 2010, James Grieshaber (james@typeco.com) |
| rocknrollone (new) | Copyright 2020 The RocknRoll Project Authors (https://github.com/fontworks-fonts/RocknRoll) |
| spacegrotesk | Copyright 2020 The Space Grotesk Project Authors (https://github.com/floriankarsten/space-grotesk) |
| spacemono | Copyright 2016 The Space Mono Project Authors (https://github.com/googlefonts/spacemono) |
| unicaone | Copyright 2012 The Unica One Project Authors (https://github.com/etunni/unica) |
| yomogi | Copyright 2020 The Yomogi Project Authors (https://github.com/satsuyako/YomogiFont), all rights reserved. |
| yujisyuku (new) | Copyright 2021 The Yuji Project Authors (https://github.com/Kinutafontfactory/Yuji) |
| zenkakugothicnew | Copyright 2022 The Zen Kaku Gothic Project Authors (https://github.com/googlefonts/zen-kakugothic) |
| zenoldmincho | Copyright 2021 The Zen Old Mincho Project Authors (https://github.com/googlefonts/zen-oldmincho) |
