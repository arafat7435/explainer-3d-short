# Camera

## Principles (reference + what the client/reviewer demanded)
1. **The subject is locked in frame.** Decide where it sits (u, v in 0..1, v up) per frame and solve the rotation with
   `framing.frame_point(cam, eye, point, u, v)`. Never aim with a hand-guessed look-at offset on a moving subject -
   the coin drifted out of frame three times that way.
2. **Size on a phone.** Hero object ≥ 6 % of frame height (coin 8-12 % in macro shots). If it is smaller, push in or go
   longer; do not rely on the caption to tell the viewer what to look at.
3. **Every move is eased** (presets in `STYLE_BIBLE.md` / `zd_camera.py`, or `smooth`/`smoother` ramps). No linear
   starts or stops, no 2-3 frame snaps.
4. **Holds creep or lock deliberately.** Lock only for an emotional beat or a read (tap on the head, pen stuck in wood).
   Otherwise keep a slow push (0.15-0.35 %/f) or slow orbit (≈20° over the shot).
5. **Falling/moving subject → camera rides with it** at a fixed offset; the world rushes past. Speed is shown by the
   world's motion blur, by the camera tipping down, and by buffeting shake that grows with speed (≤0.9° amplitude,
   two summed sines per axis, ramped in over ~3 s). No speed lines or numbers.
6. **Low angle on people with the subject coming from above**, so tower + sky sit behind them (S1B). Eye-level close-up
   for reactions (S4). Face in the upper middle; never crop half a head.
7. **Avoid tangents**: no pole/column/mullion lined up with a head or the hero object; no sun glint blob near the subject.
8. **Transitions**: dissolves of 8-12 f centred on the cut (shots rendered with 8-frame handles so both sides exist), or
   a real camera move/whip. Squeeze/slide/wipe xfades are banned (they look like render errors).
9. **Depth of field**: f/2-2.8 on faces and macro close-ups, f/4-5.6 when the background must stay readable (the city
   below a falling coin), f/7 when effects lines must stay sharp. Focus distance keyed every frame to the subject.

## Tools
- `templates/blender/framing.py`
  - `frame_point(cam, eye, point, u, v, roll)` - Newton solve on yaw/pitch using the exact projection (sensor_fit AUTO:
    for a vertical frame the sensor width maps to the frame height - the bug that broke the first solver).
- `templates/blender/zd_camera.py`
  - `CURVES`, `progress(curve, t)` (monotone cubic through measured points), `move(cam, focus, f0, f1, dist0, dist1,
    curve)` keys location + DOF in log-distance space (big dives feel even), `setup_render()`.
- `examples/penny/animate.py`
  - `key_cam`, `linearize` (per-frame keys must be LINEAR), `smooth_cam` (Gaussian on position / forward / up;
    use only on cameras of static scenes - on a camera following an accelerating object it lags by σ²·a/2 and the object
    leaves frame), `q_from`, `tumble` (coin orientation).

## The six penny shots (what worked)
| Shot | Frames | Move | Notes |
|---|---|---|---|
| S1A hook | 0-76 | push-in on pinch 0-14, then rides down beside the falling coin; v .74 → .64 | coin at upper middle, city far below, DOF f/4.5 |
| S1B threat | 76-173 | low angle under the man, dive preset push + 20° slow orbit; locks from 140 | coin comes from above toward his upturned face |
| S2 no air | 173-392 | slow 50° orbit around the frozen coin with the skyline, then rides the fall, tipping down to the city, shake ramps in | camera ON the building side so the background is skyline, not facade |
| S3 air | 392-693 | close macro orbit beside the fluttering coin, rises 10 cm to show the flat face; distance .14-.19 m | f/7 so the air lines stay sharp |
| S4 tap | 693-786 | three-quarter on the man looking down at his phone, slight push; after the tap pushes to a close-up of the puzzled face | `frame_point` on head centre (u .46→.5, v .6→.58) |
| S5 pen | 786-954 | rides down beside the point-first pen, swings 55° round to the front of the bench as it lands, slow push on the hold | lock after impact, last 1.5 s caption-free hold |

## Measuring your camera against the reference
`python3 -I templates/tools/motion.py video.mp4 out.csv` (Blender's python) → per-frame shift %, zoom, roll, sharpness,
colour. Compare with `references/data/*.csv`. A smooth move shows small, steady second differences; a jittery solver
shows sign-flipping values.
