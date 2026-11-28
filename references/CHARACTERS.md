# Characters

Target (see `images/channel_study/channel_thumbnails_character_look.jpg` and `images/reference_style/keyframes_*`):
realistic adult proportions with simplified, clean surfaces; expressive faces that push expressions further than real
life; warm skin with subsurface glow and a clear specular; one saturated accent per character (tie, shirt); strong rim
light separating them from a bright background. The client called our v2 man "very flat" (`user_note_our_v2_frame_too_flat.jpg`):
flat lighting, neutral face, waxy uniform skin, helmet hair. Fixes below took him to an accepted v3.

## Build (MPFB, `templates/blender/people.py`)
```python
import people as P, common as C
P.make("Walker", skin="young_caucasian_male", hair="short02", hair_col=C.srgb("#2a1a10"),
       clothes=[("male_casualsuit02", None), ("shoes02", None)], age=.42, height=1.79)
```
- game_engine rig, high-poly eyes, eyebrow001, eyelashes01, teeth/tongue, ENHANCED_SSS skin; clothes list = MPFB assets,
  tint None keeps the texture, a colour recolours by luminance (detail kept).
- Face shape keys built from MPFB expression units: open, smile, frown, press, brow_up, brow_dn, brow_in, wide_eyes,
  squint, blink (on body + brows/lashes/teeth so they follow).
- Height normalised, soles at z = 0 (stored as `rig["z0"]`; add it back when you move the rig).
- One outfit only: MPFB "casualsuit" garments already include a top - adding a polo on top doubles layers.
- Printed logos on MPFB shirts read as branding: make the top a plain knit (`fixes.plain_top`).

## Making them not flat (the values that passed review)
| Item | Value |
|---|---|
| Skin group | colorMixIn (1, .42, .32) strength .10, Roughness .36, Contrast .22, Brightness -.02, Clearcoat .18, Pore strength .35, SSS strength .45 |
| Subdivision | render level 2 on body + clothes |
| Hair | roughness .62, specular .35, no coat (shiny hair = plastic helmet); darken the texture gain so strands read |
| Light rig | Key area 120 W `#ffe0bd`, 1 m disk, at head + (1.2, -1.6, 1.0); Rim 140 W `#e6f4ff`, .8 m, at head + (-1.0, 1.4, .7); Fill 25 W, 2 m, at head + (-1.4, -1.2, -.3); cutoff distance 6 m |
| Grade | AgX Punchy, exposure -0.15 |
| Known limit | MPFB hair is a mesh cap; reviewer still calls it "rubber helmet". Next time: hair cards / particle hair at hairline and crown, or a Sketchfab hair asset |

## Acting (shape-key weights, slider max 2; one smooth blend, then hold)
| Beat | Frames (penny) | Keys |
|---|---|---|
| Idle on phone | always | head down: neck_01 x .38, head x .12; breathing on spine_02 every 6 f (±.012 rad, 3.6 s period); blinks every 3-4 s, 5 f (0/1/0 at 0/2/5) |
| Notices danger, looks up | 98 → 128 | neck .38 → -.14, head .12 → -.19 over 24 f; brows/eyes start at 112 |
| Fear | 124-178 | brow_up 1.6, brow_in 1.5, wide_eyes 1.5, open .45, frown .5 (open ≥ .8 looks like screaming - too much) |
| Back to idle | 215 | everything 0, head back down |
| Wince on tap | 727 → 737 | blink 1, squint 1.0, brow_in .8-1.0, press .6-.8; head dips: neck .38 → .47 in 3 f |
| Puzzled look up | 743 → 770 | brow_up 1.5, brow_in .5, open .1, squint .3 (NO teeth); neck → -.09, head → -.2 |

Rules: every reaction lands 0-3 frames before its word; no lip sync (narrator is off-screen); expressions change as one
blend of 6-20 f; hands never pass through each other (separate IK wrist targets ~10 cm apart for a phone grip).

## Hands (pinch a coin)
`rigging.py`: IK on lowerarm (chain 2) to a wrist empty + elbow pole empty, `hand_follow` copies a world rotation from
`hand_world_quat(fingers_dir, palm_normal)`. Pinch found by grid search so thumb-tip to index-tip ≈ 17 mm; store the
numbers (`PINCH = dict(i1=.3, i2=.9, t1=.2, ts=.1, t2=.6)`, curls middle/ring/pinky ≈ 1.0-1.25 rad) and set them from
those numbers every build. Coin sits between the tips, its face normal along the thumb-index axis, nudged 3.5 mm out of
the palm. Release: index straightens to .08, thumb swings back, in 6 frames; wrist lifts 12 mm just before.

## Placement
- Characters never stand in front of mullions/poles (tangents); give them clean background (sky/tower) behind the head.
- Contact: feet on z = 0 of the plaza slab top; check with a side view (`mcp look angles`).
- Keep extra people (the dropper) only in the shots they appear in (`shots.ONLY`).
