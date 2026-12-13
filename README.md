# Graffiti

**Download:** [railroadermods.com/mod/graffiti](https://railroadermods.com/mod/graffiti) (virus-scanned releases), or install and keep it updated with the [Switchyard mod manager](https://github.com/jamesplotts/switchyard).

Download: https://github.com/jamesplotts/graffiti/releases

Overlays authentic freight train graffiti onto **every car in Railroader 0.6** — without changing the car's livery, paint scheme, or custom colors. Works seamlessly over vanilla liveries, Rio Grande Liveries, and modded rolling stock.

## Features

- **1,200 Unique Graffiti Overlays** across **10 authentic railcar art categories** (headlined by the elevated-weight **Real-World Freight Wave**):
  - **End-to-Ends (267)**: massive full-car-length ground-reach freight strips sitting flush on the car's bottom sill and climbing to realistic standing spray-reach height — headlined by *SNOOK • Great Horned Owl • HOOT*, *Screaming Possum*, *CLANK & Grey Timber Wolf*, *1930s Hobo Cat • GUMBO*, *Roaring Grizzly • KODIAK*, *SORRY I'M LATE BOSS (Crossing)*, *Wise Chimp*, *La Catrina Hopper*, *KRAZ Writer*, plus 52 raw weathered multi-writer layered yard overlaps (faded chrome throwies + matte straight-letters + yard tags) and classic freight walls.
  - **Wholecars (82)**: full-height sill-to-eave panoramic murals covering the entire side of the car — headlined by **MAN IN BLACK** (outlaw country tribute), **ACE OF SPADES** (outlaw rock tribute), **OZZY Rock Legend Gondola Tribute**, **RAGE & Roaring Dragon**, 29 towering ICHABOD-style skull-topped architectural wholecars, and 49 scenic productions.
  - **Yard Scribbles, Crew Tags & Street Emblems (290)**: small independent markings scattered organically in upper corners, above reach lines, near ladders, and across car sides — featuring raw gritty yard tags (`SNOOK`, `GUMBO`, `POSSUM`, `CLANK`, `LAYUP '99`, `BENCHED`, `NEED COFFEE`, `BAMC DB`, `CYFI`), street emblems, yard dates, area codes, milepost stamps, and wax-chalk hobo signs.
  - **Wildstyle & Straight-Letters (116)**: raw matte North American straight-letters with vertical rain-streak weathering plus interlocking 3D wildstyle burners.
  - **Throw-Ups & Chrome Backjumps (130)**: raw weathered silver-chrome & flat matte backjump throwies, dusty hollow outlines, and candy bubble throw-ups.
  - **Rollers & Blockbusters (78)**: giant gritty house-paint roller block letters & straight-letters with roller stipple and vertical runs.
  - **Characters, Skulls & Cartoons (60)**: freight characters, mascots, skulls, cats, rats, ravens, sharks, ghosts, aliens, and vintage *Kilroy Was Here*.
  - **Hobo Monikers & Markal Streaks (82)**: raw minimalist grease-pencil streaks (`WESTBOUND RAIN`, `STILL ROLLIN'`, `NO SLEEP TILL OMAHA`, route & date notations) plus classic 1940s–1980s wax-chalk boxcar folk art.
  - **Crossing Jokes, Tags & Slogans (69)**: 24 deadpan real-world railroad crossing jokes & sarcastic postcards (*"SORRY I'M LATE BOSS — TRAIN WAS STUCK"*, *"IF YOU CAN READ THIS YOU'RE LATE FOR WORK"*, *"STUCK AT THIS CROSSING SINCE '98"*, *"EMPTY INSIDE JUST LIKE ME"*, *"DO NOT HUMP — TOO LATE"*) plus dripping handstyles and yard collages.
  - **Stencils & Railroad Buff Patches (26)**: authentic weathered primer "buff" patches rolled over older graffiti with fresh defiant re-tags painted right back over them, plus industrial spray stencils.
- **Drop-In Custom Overlays Folder (Use Your Own Artwork!)**:
  - Drop transparent `.png` files into `Documents/Railroader/GraffitiCustom/` (auto-created on first run, survives mod updates; `Mods/Graffiti/Custom/` is also scanned) and click **Reload Custom** inside the Graffiti window — zero JSON editing and no restart required!
  - Subfolders control scaling & placement automatically:
    - `End-to-Ends/` — full-car-length ground-reach strips (`~3.5:1–4.5:1`, e.g. `1600×420`, flush to the bottom edge)
    - `Wholecars/` — full-height sill-to-eave murals (`~2.8:1–3.5:1`, e.g. `1600×520`, flush to the bottom edge)
    - `Burners/` — mid-size pieces, wildstyle, throw-ups, rollers & characters (`~2:1`, e.g. `1024×480`)
    - `Monikers/` — secondary chalk monikers & side accents (`~1.5:1–2:1`, e.g. `720×440`)
    - `Scribbles/` — small corner crew tags & street symbols (`~1.3:1–1.8:1`, e.g. `380×240`, scattered up to 5 per side with subtle tilt)
  - Image tips: use **PNG with transparent background** (`.jpg` also loads for opaque full-panel banners), leave **6–10 px of transparent padding** on left/right/top edges (flush `~2 px` bottom for ground-reach/wholecars), and keep width `<= 2048 px`.
  - Toggle **Include Custom Overlays in Auto & Randomize** or **Custom Only (Skip Built-In Overlays)** under Settings.
- **Independent Coverage Percentage Sliders**:
  - **Cars With Main Graffiti (`0%–100%`)**: dial exactly what percentage of eligible cars receive main pieces, wholecars, or end-to-ends.
  - **Cars With Yard Scribbles (`0%–100%`)** + **Max Scribbles Per Side (`0–5`)**: rolled independently so both painted cars and otherwise-clean cars can accumulate authentic scattered yard scribbles.
- **Every Car in the Game (90 Vanilla Cars + Modded Cars)**:
  - Pre-measured 3D side panel layouts for all 90 vanilla cars plus automatic mesh-bounds fallback for third-party modded rolling stock.
- **Fast Search & Browsing Across All 1,200+ Overlays**:
  - Filter by style category, type in **Search Name** (e.g. `Man in Black`, `Ace of Spades`, `Ozzy`, `Possum`, `Owl`, `Grizzly`, `Gumbo`, `Late Boss`), cycle live with `< Prev` / `Next >`, re-roll or clear scribbles per car, copy right-to-left, and tag/clean entire coupled consists in one click.
- **Compact & Fast**:
  - All 1,200 built-in transparent overlays are optimized indexed PNG8+Alpha (~68 MB total) and lazy-loaded on demand; unused scribble projector slots create zero GameObjects.
- **Save & Multiplayer Persistence**:
  - Per-car graffiti, manual scribbles, and world Auto/Manual settings persist in Railroader's key-value store and sync in multiplayer.

## Install

Requires **Preferences > Features > Experimental > Allow Unsafe DLL Mods**. Unzip into `Documents/Railroader/Mods`, restart, and enable **Graffiti** under Mods.

## Changelog

### 0.4.1 (2026-12-12)

- The Auto / Manual Settings tab now ends with a pointer to RailroaderMods.com for other mods.
