# Style bible (measured)

Sources: 4 shorts studied frame by frame (3,762 frames at 29.97 fps, camera motion measured on every frame;
`STYLE_MEASURED.md`, `SHOT_BY_SHOT.md`, `data/*.csv`), 5 recent channel shorts at 1.5 fps (`images/channel_study/`),
and a thumbnail wall the client sent. Numbers are from 1296x2304 source files; percentages are of frame size.

## Format
- 9:16, 30 fps (29.97), 29-36 s for explainers, no intro/logo/outro, first frame is already the best picture.
- Sound from frame 0, captions on screen within 4 frames. Loudness -12 LUFS integrated, LRA 1.2-2.0 LU, peaks hot.
- Narration 147-156 words/min (~2.5 words/s incl. pauses), pauses never longer than ~0.3 s.

## The picture in ten rules
1. Frame 0 is already the strongest image (wound + needle, gun POV, syringe + opening skin, face in coffin).
2. Something moves within 5 frames.
3. No hard cuts. One continuous take, or 2-5 takes joined by short transitions on "But / And / So".
4. The camera is the main performer: dives from wide to macro (6-30x scale) and back.
5. All moves eased (presets below). Holds only while something must be read.
6. One subject, centre / upper-middle of frame; captions band stays below it (centre of captions at 78 % height).
7. Show the inside: cutaway skin, soil cross-section, see-through force rings.
8. One visible change at a time (stitch appears, swelling grows, blood blob, lid swings).
9. Characters barely act: blink, head tilt, open mouth, a tug. Expression = one smooth blend, then hold.
10. End on the payoff; process explainers return to the opening framing (seamless loop).

## Look
- **Characters**: realistic proportions, simplified surfaces (not cartoon, not photoreal). Thumbnails show big
  expressive faces (wide eyes, open mouths, raised brows), skin with warm SSS and clear specular, strong rim light,
  saturated clothes (red tie, purple shirt, green sweater) against cyan/blue backdrops. Hair has real strand texture.
- **Backgrounds**: quiet and cool so skin/wood/copper/blood pop. Flat cyan gradient (`#53b9ff`→`#aae3ff`), studio sky +
  pale floor (`#61a5f2`→`#86b9ef`), or a simple real set (graveyard, coffin, soil cross-section). Only what the
  sentence needs.
- **Light**: one warm key from upper front-left, the far side falls dark; soft shadows; glossy wet highlights on organic
  material; bright fill inside "windows" (coffin, cutaway). Contrast is high, saturation high (0.4-0.7).
- **Depth**: shallow DOF on close work (rear leg, macro bullet), sharp in wide/cross-section shots, aerial haze on cities.
- **Effects**: red glow at the point of pain/impact, expanding red rings for force, sparks, glowing flattened bullet,
  tracer streak, cutaway window that opens/closes, blood blob growth, time-lapse changes. In channel shorts: muzzle
  flashes, speed lines, dust puffs - but our client bans any overlay text/graphics, so effects stay in-world.
- **Captions**: Verdana Bold look-alike, white, thin dark edge + soft shadow, 1-4 words (mostly 2-3), ~0.85 s per card,
  hard swaps, no highlight colour, no emoji.

## Camera (measured)
| | Stitches | Armor | Veins | Graves |
|---|---|---|---|---|
| Median speed (% frame/f) | 0.31 | 0.78 | 0.41 | 0.65 |
| Still / gentle / moving / whip | 14/54/31/2 % | 0/45/40/16 % | 3/61/35/0 % | 16/31/41/13 % |
| Takes | 1 | 5 | 1 (loops) | 3 |

Easing presets (share of the move done at 10 %, 20 % ... 90 % of its time) - in `templates/blender/zd_camera.py`:
| Preset | Curve | Use |
|---|---|---|
| steady_push | 12 23 35 48 60 72 83 92 98 | opening push-in, slow approach |
| dive | 4 10 23 42 62 74 85 94 99 | dive into detail, slow-fast-slow |
| reveal_pullback | 26 44 58 69 77 84 89 94 97 | jump away then long settle |
| long_settle | 17 42 59 72 82 89 93 96 98 | payoff pull-back to the opening framing |
| into_transition | 5 9 17 25 35 44 57 71 85 | keeps accelerating into a cut/transition |
| whip | 3 8 21 39 49 72 91 99 100 | 10-15 f whip with motion blur |

Transitions: card flip 14-16 f, cross-dissolve 12 f (match the subject position), spin blur ~24 f (~70° roll), zoom/roll
blur dissolve ~30 f, whip blur ~10 f. Captions stay sharp on top.

## Colours sampled (include lighting)
Sky `#53b9ff`/`#61a5f2`/`#6fbbff`; skin `#e4a07f`/`#ecd3b5`; fresh blood `#fb3701`; vein `#034ab5`; artery `#df0223`;
copper/brass `#c7a47b`; soil `#281006`; steel `#697172`; wood `#a28b79`.
