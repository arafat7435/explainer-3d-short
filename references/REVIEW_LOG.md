# Review log - every rejection on the penny short and its fix

Use the checklist below for the original bright vertical explainer. For other formats, follow the current [shot plan](SHOT_PLANNING.md) and adapt the checklist to the brief. For group scenes, check [ensemble motion](ENSEMBLE_MOTION.md) in real time. The archived boards are in `images/our_progress/`.

## Client notes
| Round | Note (client) | Fix |
|---|---|---|
| City 1 | procedural cityscape "looks worst"; wants Burj Khalifa / Empire State quality | imported landmark models - still not enough |
| City 2 | "still not a good cityscape, make it look good however" | Sketchfab textured Manhattan + own hero tower + haze/horizon copies |
| Channel | "analyse the channel, make that kind of background, keep it simple and clean" | studied 5 recent shorts; simple clean plaza + real city below |
| v2 | animation average; background flickers; graphics not good; sky changes colour; arrows/numbers unwanted; character flat; camera/animation not good; captions only, use highlights | constant sky, no overlay text, outline highlights, AgX Punchy, skin/hair shading, key/rim/fill rig, fear + puzzled acting, camera rides with the coin, smoothed street cameras |

## Reviewer round 1 (v1 board: NOT ACCEPTABLE)
1. City tile edges / floating tile / black void / melted shards → horizon copies + water + haze, frame away from edges.
2. Washed out, sky inconsistent → one gradient, warm sun, higher contrast.
3. Glow like a pink hat → small soft emissive patch.
4. Air lines like rain, out of focus → thin sharp streaks bending around the coin, keep to the end of the beat.
5. Black "no air" sky reads as render failure → (later removed entirely).
6. Character: helmet hair, painted-on shirt with logo ghost, hands through each other → plain top, separate wrists.
7. Coin unreadable at phone size → 8-12 % of frame height.
8. Pole growing out of the head → move character/camera.
9. Pen reads as a dowel, resting not stuck, plastic wood, person visible through slats → real ballpoint, tip buried, grain, splinters.
10. Hook didn't show the pinch or the height → pinch between thumb and index over the drop.
11. DOF too strong, city mush → stop down.
12. Dull grey set behind the man → sky/tower behind his head.

## Reviewer round 2 (assembled v2: NEEDS FIXES)
squeeze transitions read as render errors → fade; coin a speck at the head; dark roof blotches; coin shrinking during the
25 mph beat; landing coin reads as an orange ball; black sky with ruler horizon; clear pen invisible; air lines through coin.

## Reviewer round 3 (v3 board: NEEDS FIXES)
coin still small at f100 + sun glint → coin starts lower & scaled 2.6, glass roughness .22; glow cap + forehead smear →
small crown patch only; bounce too high/silver under motion blur → bounce ≤ one coin height; puzzled face bared teeth and
was cropped → brows up/slight open/squint, `frame_point` on head; no speed sense → shake ramp; pen highlight a stripe →
thicker shell (scale .4); green shrub "lime" → removed; air lines through coin → radius +6 mm; hair helmet → open
(needs hair cards).

## Pre-render checklist for the penny example
- [ ] Hero subject ≥ 6 % of frame height in every frame; never leaves frame (print `world_to_camera_view` per shot).
- [ ] Sky identical in every shot; no animated world nodes (`world.node_tree.animation_data` is None).
- [ ] No text, arrows or lines except captions.
- [ ] No tangents (pole/column/mullion through a head), no sun glint blob near the subject.
- [ ] Faces: lit by the rig, expression readable, no bared teeth unless fear, head fully in frame.
- [ ] Objects touching where they should (feet, pen tip, coin on hair); nothing floating, nothing intersecting.
- [ ] No tile edge, void, black square, mystery blob in any frame of any move (check first/middle/last of each move).
- [ ] Effects never pass through the subject.
- [ ] Transitions are dissolves or camera moves; no empty bands.
- [ ] Fast frames checked in a real render (motion blur), not only in `look` previews.

## Reviewer prompt (general-purpose subagent, resume it with SendMessage each round)
"You are a strict, senior 3D animation art director reviewing work in progress for a ~32 s vertical (1080x1920) short
meant to match the style of [reference] (clean, bright 3D explainers; cool blue sky; one clear subject; shallow DOF; smooth
eased camera; realistic-but-simplified characters; red glow for pain; white captions). Do NOT be polite or vague. Judge only
what you can see. Story by frame: [...]. Files: [board + full-size frames + reference boards]. Output: verdict READY / NEEDS
FIXES / NOT ACCEPTABLE; numbered problems most severe first with frame, what is wrong and a concrete fix; what works and
must stay. Under 350-600 words. Do not edit files."
