# Style guide

Frame numbers start at 0. Seconds = frame ÷ 29.97. V1 stitches, V2 armor, V3 veins, V4 grave bells.

## 1. How each video starts

![First two seconds of each video](images/reference_style/openings_first_2s.jpg)

| | Frame 0 | First change | By about 2 s | Why it holds attention |
|---|---|---|---|---|
| V1 | Side view of a walking leg with an open gash; needle and thread already at the wound | Push-in is already running; first stitch about f8 | About 5 stitches in, leg about 1.5× larger | A wound plus a process that has already begun |
| V2 | First-person hand and pistol on blue sky; target only a sliver at the right edge | Muzzle flash f4 | Camera swings and the armoured man is revealed (f24–60) | You do not yet see what is being shot |
| V3 | Bruised arm with a large syringe crossing the frame; a small hole already starting in the skin | The hole widens over f1–20, showing the anatomy | Camera diving into the hole from about f20 | The skin opening is impossible in real life |
| V4 | Extreme close-up of a man's face, palm pressed toward the lens | Camera rolls about 80° in f5–12 with a small bounce | Pulled back to a man in a coffin surrounded by soil (f40–60); sky and gravestone about f85 | Claustrophobia first, explanation second |

Shared recipe:
- Strongest image on frame 0, with movement visible within 5 frames.
- Captions are on screen within the first 4 frames in V2–V4, and sound runs from the start.
- The full situation is revealed within 1–3 s, not all at once.
- The subject sits in the upper-middle of the frame; the caption band stays below it.

## 2. Camera

### Amount of movement

| | Typical speed (median, % of frame per frame) | Nearly still | Gentle | Moving | Whip |
|---|---|---|---|---|---|
| V1 | 0.31 | 14% | 54% | 31% | 2% |
| V2 | 0.78 | 0% | 45% | 40% | 16% |
| V3 | 0.41 | 3% | 61% | 35% | 0% |
| V4 | 0.65 | 16% | 31% | 41% | 13% |

Calm biology explainers (V1, V3) glide. Action and story videos (V2, V4) alternate glides with whips.

### Move types seen

| Move | Example | Length | Size |
|---|---|---|---|
| Opening push | V1 f1–130 | 4.3 s | ≈2× closer, about 1.23× per second at first |
| Dive into detail | V3 f1–180 | 6 s | ≈8–13× |
| Reveal pull-back | V4 f30–160 | 4.3 s | ≈7× out |
| Payoff pull-back to the opening framing | V1 f716–927 | 7 s | ≈14× out, with about 10° of slow roll |
| Cross-section reveal | V4 f612–780 | 5.6 s | ≈30× out |
| Push that accelerates into a transition | V4 f206–316 | 3.6 s | ≈3× |
| Travel along an object | V4 f853–900 down the pipe | 1.6 s | 1.7 frame heights |
| Whip | V4 f942–956 up the pipe | 0.5 s | 1.6 frame heights, peak 18% per frame |
| Snap roll | V4 f5–12 | 0.27 s | ≈80°, peak 21° per frame |
| Fly past a foreground object | V2 f640–664, past the bow | 0.8 s | speed ramps from 1% to 11% per frame |
| Follow a projectile | V2 f60–180 and f771–858 | 3–4 s | slow-motion macro tracking |

### Easing (share of the move done at 10, 20 … 90% of its time)

| Preset | Curve | Feel |
|---|---|---|
| Steady push | 12 23 35 48 60 72 83 92 98 | almost linear, soft stop |
| Dive | 4 10 23 42 62 74 85 94 99 | slow, fast middle, slow |
| Reveal pull-back | 26 44 58 69 77 84 89 94 97 | jumps away, long settle |
| Long settle | 17 42 59 72 82 89 93 96 98 | quick getaway, very long tail |
| Into transition | 5 9 17 25 35 44 57 71 85 | keeps accelerating |
| Whip | 3 8 21 39 49 72 91 99 100 | slow wind-up, hard stop |

These are built into `templates/blender/zd_camera.py`.

### Holds

The camera locks or nearly locks only when something in the scene must be read:
- V1 f134–279 (4.8 s): thread pulled tight and snipped.
- V4 f902–941: the hand tugs the string.
- V4 f956–1060: the bell rings.

### Lens and focus (by eye)

- Shallow depth of field in close work (V1 rear leg, V2 bullet macro). Wide cross-sections are sharp throughout.
- V4 cross-sections look nearly flat, like a long lens viewed square-on. V2's first-person and archer shots have wider perspective.
- Motion blur on every fast move.
- Video is rendered or delivered at a true 29.97 fps: no repeating-frame pattern from a lower frame rate.

## 3. Transitions

![Four transitions frame by frame](images/reference_style/transitions.jpg)

| Type | Where | Frames | How it behaves |
|---|---|---|---|
| Card flip | V2 f184–197, V4 f317–332 | 14–16 | The picture turns on its vertical axis, edge-on halfway, black behind |
| Cross-dissolve | V2 f321–332 | 12 | Chain mail becomes plate on the same man in nearly the same place |
| Spin blur | V2 f574–598 | about 24 | About 70° of roll, peak speed in the middle, dissolve hidden inside the blur |
| Zoom/roll blur dissolve | V4 f581–612 | about 30 | Scratched lid becomes the rope knot, about 90° of roll |
| Whip blur | V2 f765–775 | about 10 | Man to bullet |

Captions stay sharp and still on top of every transition. Transitions fall on the script's turns (the "But", "And", "So" lines).

## 4. Character design

![Armor video key frames](images/reference_style/keyframes_2_armor.jpg)

| Character | Face and body | Clothing |
|---|---|---|
| Test subject (V2) | Realistic adult proportions, short dark-brown swept-back hair, goatee and moustache, grey-blue eyes, smooth ruddy skin | Black fitted trousers, bare feet; swaps strapped steel vest, chain-mail tunic, plate with pauldrons and arm guards |
| Knight (V2) | Hidden | Full plate, flat-topped helmet, large shield carrying the channel name |
| Archer (V2) | Slim figure, deep hood, face covered | Layered dark-grey leather, bracers, strapped boots, worn wooden longbow |
| Buried man (V4) | Clean-shaven, brown parted hair made of strands, very pale smooth skin, dark eyes | Black suit, white shirt, orange tie |
| Runner (V1) | Only legs: tanned skin with pores, fine hair, uneven redness | Grey shorts with stitched seams, light blue ankle sock, white leather sneaker |
| Patient arm (V3) | Light smooth skin, faint raised veins, relaxed hand | None |
| Skeleton (V4) | Ivory anatomical skeleton | None |

Design rules:
- Realistic proportions with simplified surfaces. Not cartoon, not photo-real.
- Detail goes where the camera goes: skin pores in V1's macro, individual chain-mail rings in V2.
- Silhouettes read by value: dark clothing against pale sky or blue lining.
- One accent per character (the orange tie).
- Neutral expression until the story hits the person.
- The channel brands its props. Use your own mark if you want one.

## 5. Character and object movement

![Gunshot and mace hit](images/reference_style/actions_gunshot_and_hit.jpg)
![Arrow release and scream](images/reference_style/actions_arrow_and_scream.jpg)

| Action | Frames | Timing |
|---|---|---|
| Walking pose (V1) | start and end | Leg almost frozen mid-stride; the rear leg drifts slightly |
| Gunshot (V2) | f4–14 | Pink flash about 10 f; hand and gun barely recoil |
| Blink (V2) | f51–53 | Half shut, shut, half open: about 3 f |
| Sword slash (V2) | f198–320 | One slow-motion swing over about 4 s; the target stands still, hands on hips |
| Mace hit (V2) | f351–400 | Weapon arrives at about f383; head tilts back and mouth opens over about 15 f, starting just before contact |
| Bow shot (V2) | f598–648 | Draw settles and holds about 1.2 s; release takes only a few frames |
| Scream (V2) | f676–762 | Jaw opens and eyes shut over about 24 f, then held |
| Needle (V3) | f80–196, out f276–296 | Slow steady slide in; quicker withdrawal |
| Hands on the lid (V4) | f0–115 | Slow pushes, then almost still |
| Coffin lid (V4) | f336–372 | Swings off in about 20 f, eases to rest over about 16 more |
| String tug (V4) | f900–940 | One cycle about 19 f |
| Bell (V4) | f956–1060 | Pendulum with a 60 f (2 s) period at full swing from the start |

Movement rules: one action at a time, slow motion for violence, each expression is a single smooth blend then a hold, and no lip sync was seen (the narrator is never on screen).

## 6. Environments and backgrounds

| Video | Set | Notes |
|---|---|---|
| V1 | None | Smooth blue radial gradient, lightest through the middle and lower frame |
| V2 | Studio sky and floor | Deeper blue above, pale below; floor only shows through soft shadows; wooden cross-braced armor stands |
| V3 | Flat backdrop | Cyan gradient with a faint white square grid, about 37 px spacing at 1080 wide. It stays fixed on screen while the camera zooms |
| V4 | Coffin interior | Light-blue ribbed lining, small pillow, pale wood rim |
| V4 | Soil cross-section | Dirt wall with pebbles fills the frame, darkened edges, thin grass line, clear sky, stone cross |
| V4 | Graveyard | Grey stone-block wall, grass blades, wooden coffin and lid |
| V4 | Bell rig | Two wooden posts, spoked pulley, rope, grey pipe, tarnished brass bell |

![The V3 backdrop grid at three zoom levels](images/reference_style/backdrop_grid.jpg)

Backgrounds are quiet and cool so skin, wood, blood and brass stand out. Sets contain only what the sentence needs.

## 7. Lighting (judged by eye)

| Video | Key | Shadows and finish |
|---|---|---|
| V1 | Warm, from upper left and front | Right side of the leg falls very dark; stitches and scissors cast shadows down-right; darkened corners in macro |
| V2 | Bright soft studio light, cool-neutral | Soft floor shadows; strong reflections and slight bloom on steel |
| V3 | High contrast, saturated | Wet glossy highlights on vessels and nodes; crisp shadows |
| V4 coffin | Strong fill inside the box | Face close to white; soil around it stays dark, so the coffin reads as a window |
| V4 outdoors | Single hard sun plus blue sky | Deep grass shadows, bright brass glints |

## 8. Colour (sampled from the compressed video, so lighting is included)

| Video | Colours |
|---|---|
| V1 | Sky `#53b9ff` top, `#aae3ff` middle, `#90d1ff` bottom; skin `#e4a07f` / `#c98c6c`; shorts `#aaa7b7` / `#7a7a8c`; fresh blood `#fb3701` / `#7d2615` |
| V2 | Sky `#61a5f2` → `#86b9ef`; floor `#81aedd`; steel `#697172`; stand wood `#908077` / `#554f4e` |
| V3 | Backdrop `#31abdb` → `#88cbee`; vein `#034ab5` / `#153699`; artery `#df0223`; tendon pink `#ecb396` / `#da8e70` |
| V4 | Sky `#6fbbff`; soil `#281006`; grass `#1b2802`; coffin wood `#a28b79`; brass `#c7a47b` / `#7c5c3f`; face `#ecd3b5` |

## 9. Visual explanation devices

| Device | Where |
|---|---|
| Parts appear one after another | V1 stitches, about one per 9 f (f8–93) |
| Time-lapse change on the same object | V1 swelling f300–345, pus f400–555, bleeding f585–630, clot f660–730, scar f771–860 |
| Cutaway window in skin | V3 opens f0–20, closes f713–734 and leaves a bruise |
| Growing blob | V3 blood f408–560 |
| Red glow at the hurt point | V2 f383 onward, arrows f663 and f705, bullet f790 and f843 |
| Expanding red rings for spread force | V2 f396–575 |
| Glowing, flattening projectile | V2 f162–183 |
| Sparks | V2 f290–318 |
| Tracer streak | V2 f775–870 |
| Cross-section of the ground | V4 coffin, pipe and bell in one picture |

## 10. Captions

![Caption close-up](images/reference_style/caption_closeup.jpg)

- Present in V2, V3 and V4.
- Font matches **Verdana Bold**: about 67 px at 1080 px wide.
- White, thin dark edge and soft shadow, centred, middle of the text at about **78%** of frame height.
- 1–4 words per card, mostly 2–3. Average card about 0.8–0.9 s.
- Cards swap instantly: no pop, no highlight colour, no emoji.

## 11. Audio and script pace

| | V1 | V2 | V3 | V4 |
|---|---|---|---|---|
| Loudness (LUFS) | −12.0 | −11.8 | −12.0 | −12.3 |
| Loudness range (LU) | 1.6 | 1.2 | 2.0 | 1.8 |
| True peak (dBFS) | +1.4 | +0.4 | +1.4 | +1.8 |
| Narration pace (words/min, from captions) | not measured | ≈156 | ≈147 | ≈152 |

- Sound is continuous: no gap longer than 0.15 s below −35 dB until the last 0.15–0.4 s.
- Very compressed and loud. Peaks go over 0 dB; aim for −1 dB in yours.
- Script shape in V2–V4: open on a situation put to the viewer, turn with "But", resolve with "So" or a consequence, answer or payoff in the final line. About 70–90 words.

## 12. What differs between them

| | Process explainer (V1, V3) | Test / what-if (V2) | History story (V4) |
|---|---|---|---|
| Structure | One object, one continuous dive in and out | Several demonstrations on a studio floor | Three places joined by one idea |
| Transitions | None | Four | Two, plus camera travel |
| Ending | Returns to the start framing | Wide shot of the result | Locked shot of the ringing bell |
