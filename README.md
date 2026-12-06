# Graffiti

Overlays authentic freight train graffiti onto **every car in Railroader 0.6** — without changing the car's livery, paint scheme, or custom colors. Works seamlessly over vanilla liveries, Rio Grande Liveries, and modded rolling stock.

## Features

- **1,000 Unique Graffiti Overlays** across **10 authentic railcar art categories**:
  - **End-to-Ends (209)**: massive full-car-length ground-reach freight strips that sit flush on the car's bottom sill and climb to realistic standing spray-reach height (leaving the upper livery & reporting marks peeking above!) — including the *Wise Chimp & Chrome Tags Mural*, *La Catrina Sugar-Skull Hopper*, *KRAZ & Spray Writer*, razor-chiseled gothic-metal black-on-white pieces, crowned skulls flanked by Fraktur Blackletter tattoo scrolls over blazing flames, heavy slab-serif flame-top banners, stepped cinderblock brick walls, puffy cloud bands, splash waves, giant roller runs, 1950s–60s hobo chalk walls, bombed yard tag walls, and buffed-over boxcar strips.
  - **Wholecars (80)**: full-height sill-to-eave panoramic murals covering the entire side of the car — featuring the **OZZY Rock Legend Gondola Tribute**, **RAGE & Roaring Dragon**, 29 towering ICHABOD-style skull-topped architectural wholecars, and 49 scenic themed wholecar productions.
  - **Yard Scribbles, Crew Tags & Street Emblems (250)**: small independent markings scattered organically in upper corners, above reach lines, near ladders, and across car sides (inspired by unrelated corner crew tags like `BAMC DB` & `CYFI`) — featuring fictional freight-crew initials, street crowns, stars, tridents, skulls & crossbones, flaming 8-balls, rolling dice, corner spiderwebs, all-seeing eyes, winged rail wheels, yard dates, area codes, milepost stamps, mini slogans, and wax-chalk hobo signs.
  - **Wildstyle & Burners (100)**: interlocking 3D wildstyle pieces with arrows, shines, drips, and forcefields across 24 palettes.
  - **Throw-Ups & Chrome Throwies (100)**: metallic horizon-chrome bubble throw-ups, vibrant two-tone/striped/sparkle bubbles, and quick spray-painted hollow dusties.
  - **Rollers & Blockbusters (70)**: giant tall gritty house-paint roller lettering with realistic roller stipple and vertical runs.
  - **Characters, Skulls & Cartoons (60)**: anatomical skulls, crowned & sugar skulls, alley cats, yard rats, ravens, sharks, ghosts, aliens, robots, spray-can mascots, winged wheels, and vintage *Kilroy Was Here*.
  - **Hobo Monikers & Chalk Streaks (60)**: 1940s–1980s Markal wax-chalk boxcar folk art in the tradition of Bozo Texino, Colossus of Roads, and Herby, plus classic American hobo trail code symbols.
  - **Handstyle Tags, Slogans & Yard Collages (45)**: dripping fat-cap & mop handstyles, classic rail slogans, and multi-writer yard tag collages.
  - **Stencils & Railroad Buff Patches (26)**: authentic weathered primer "buff" patches rolled over older graffiti with fresh defiant re-tags painted right back over them, plus industrial spray stencils.
- **Independent Coverage Percentage Sliders**:
  - **Cars With Main Graffiti (`0%–100%`)**: dial exactly what percentage of eligible cars receive main pieces, wholecars, or end-to-ends.
  - **Cars With Yard Scribbles (`0%–100%`)** + **Max Scribbles Per Side (`0–5`)**: rolled independently so both painted cars (like corner crew tags next to a mural) AND otherwise-clean cars can accumulate authentic scattered yard scribbles!
- **Every Car in the Game (90 Vanilla Cars + Modded Cars)**:
  - Pre-measured 3D side panel layouts for all 90 vanilla cars plus automatic mesh-bounds fallback for third-party modded rolling stock.
- **Fast Search & Browsing Across All 1,000 Overlays**:
  - Filter by style category, type in **Search Name** (e.g. `Ozzy`, `Chimp`, `Catrina`, `Skull`, `BAMC`), cycle live with `< Prev` / `Next >`, re-roll or clear scribbles per car, copy right-to-left, and tag/clean entire coupled consists in one click.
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
- **Compact & Fast**:
  - All 1,000 transparent overlays are optimized indexed PNG8+Alpha (~49 MB total) and lazy-loaded on demand; unused scribble projector slots create zero GameObjects.
- **Save & Multiplayer Persistence**:
  - Per-car graffiti, manual scribbles, and world Auto/Manual settings persist in Railroader's key-value store and sync in multiplayer.

## Install

Requires **Preferences > Features > Experimental > Allow Unsafe DLL Mods**. Unzip into `Documents/Railroader/Mods`, restart, and enable **Graffiti** under Mods.
