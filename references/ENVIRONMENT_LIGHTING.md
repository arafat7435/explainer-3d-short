# Environment, objects and lighting

## What the channel does (study)
Simple, clean, bright: a flat cyan gradient, a studio sky with a pale floor, or one small real set (graveyard, coffin,
soil cross-section, a cutaway). For city stories (NYC magma, skydivers) it uses textured aerial cities with haze and a
clear blue sky. Sets hold only what the sentence needs. See `images/channel_study/sheet_*.jpg`.

## What we learned the hard way
| Attempt | Result |
|---|---|
| Procedural box city (window shader on boxes, random heights) | "looks worst" - rejected twice by the client |
| Landmark imports (Burj Khalifa, tower pack) placed on a procedural layout | still read as a toy city |
| Sketchfab textured city "New York City. Manhattan" (truekit, CC-BY) + our own clean hero tower + plaza | accepted |
| AI generation (Tripo, Hyper3D Rodin) | both returned "insufficient funds" - check credits first, never plan around them |

## City recipe (`templates/blender/look2.py`, `set_build.py`, `world.py`)
1. Import the tile at real size (2600 m long). Ray-cast a 25 m grid to find ground height; move the tile so streets are
   at z = 0 (they were at -260 m).
2. Rotate/translate the tile so a street grid lines up with your hero site; look at it top-down orthographic first.
3. Delete the tile's faces inside your site rectangle (bmesh, by face centre) - no booleans on 300k faces.
4. Build the hero: curtain-wall tower (mullions/spandrels as array modifiers, glass with per-panel colour variation,
   roughness .22), recessed lobby with warm interior, sky terrace with glass balustrade + steel handrail at 405 m.
5. Plaza slab, sidewalks, curbs, lane dashes, a zebra crossing; neighbours on the cleared block as simple rounded boxes
   (bevel modifier) with window shaders - they are only seen out of focus.
6. **Horizon**: 6 instanced copies of the tile around it (rotated 180° on alternate sides) + a 30 km water plane
   (`#2a4b60`, roughness .12, noise bump) that reads as rivers between them.
7. **Haze** added to the city material: emission mix toward `#9fd6f7` by camera distance (start 700 m, full at +2600 m,
   max 55 %). This is what makes the aerial shots look real and not like a model on a table.
8. Keep every camera from seeing a tile edge; check the extreme frames of every move.

## Sky and light (`scene_setup.py`, `look3.py`)
- World: gradient by view direction, horizon `#8fd0f7` → zenith `#1f8fe6` (pow .45). Camera rays see it; lighting rays
  see a 62 % mix toward `#e8eef2` (stops blue faces). Constant through the whole film (client rule).
- Sun: energy 5.5, angle 1.2°, `#ffe7c6`, from front-left ~41° up. Hard enough for crisp shadows, warm against the blue.
- Characters get their own key/rim/fill area lights with a 6 m cutoff (see CHARACTERS.md).
- View: AgX + "AgX - Punchy", exposure -0.15. EEVEE raytracing on, TAA 32, motion blur 0.5.
- Never animate the sky to tell the story; tell it with the subject (camera, object motion, highlight).

## Objects and placement rules
- Real-world sizes: penny 19.05 mm (thickness x2.4 so it reads), pen 148 mm, bench seat 0.4675 m high, people 1.79-1.80 m.
- Imports: join meshes, apply transforms, PCA-align the main axis, centre at the bbox middle, then scale.
  Check materials: the Sketchfab pen's barrel was fully transparent (alpha .43) → rebuilt in code.
- Hero props get a saturated colour that separates from the background (blue pen, copper penny with metallic 1,
  roughness .3). Clear/white props on pale ground disappear.
- For a reading close-up a hero object may be scaled up (coin 2.1-2.6x in the street shots) - viewers accept it, an
  invisible object they don't.
- Contact: objects that land must touch (pen tip buried 3.4 cm into a slat; coin bounce stays within one coin-height of
  the hair). Add small consequences (wood splinters with gravity, a settling wobble of ~0.16 rad decaying over 6 f).
- Effects live in 3D and sit on the subject's focus plane: air streaks are thin (0.35 mm) emissive dashes on stream lines
  that bulge around the coin's rim (radius ≥ coin radius + 6 mm); impact glow is a small soft emissive patch.
- Remove anything that reads as a blotch from above (soil squares, vents) or as a mystery object (green blob).

## Materials quick list
| Surface | Build |
|---|---|
| Curtain glass | dark blue-grey `#16222e`→`#2b3d4f` per panel (white-noise on floor/bay cell), roughness .22-.25, spec .62 |
| Aluminium | `#c7ccd1`, metallic .85, roughness .3 |
| Paving | light beige, tiled grooves (tile 0.9-2.4 m), noise bump .35 |
| Wood bench | wave texture bands along the slat, `#c08a56`/`#93623a`, distortion 14, bump .08 |
| Copper coin | Sketchfab texture multiplied by `#e0875c` at .85, metallic 1, roughness .32 |
| Water | `#0e4a5e`→`#17627a`, roughness .04-.12, noise bump |
