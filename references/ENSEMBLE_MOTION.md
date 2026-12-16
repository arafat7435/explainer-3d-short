# Character motion and ensemble scenes

Use for original cinematic scenes, sports and fictional action. Start with [shot planning](SHOT_PLANNING.md). Agree on the duration, aspect ratio, cast, setting, sound and emotional endpoint from the brief. A two-minute widescreen scene can use 60 fps when the motion and render budget justify it. A narrated vertical short can stay at 30 fps.

## Choose performances before counting clips

- Give the lead, rival and supporting cast different silhouettes, proportions, fabrics and movement rhythms. Check identification in a small, muted wide frame. Avoid identical faces or clothing on neighboring extras.
- Inventory available recordings by function. Include entrances, locomotion, turns, evasions, reactions, balance changes, falls, recoveries and quiet breathing. For Mixamo, inspect the motion on the target character. A dedicated dodge, a changing guard and a recovered stance can do more for variety than another repeated gesture.
- If the user requests 20+ distinct clips, track the actual source takes in the final edit. Count a mirrored, trimmed, renamed or rate-converted take once. Separate recordings, custom keys and repeated uses. State what was actually available and used. Keep the source assets and account information out of a shared skill.
- Before committing to the full cast, test one demanding transition on the lead and on a differently proportioned character. Check the fast turn, planted foot, hand contact and final silhouette in a moving render.

## Retarget without breaking the body

1. Inspect units, rest poses, axes, source rate and root displacement. Map pelvis, spine, collarbones, limbs, hands, feet and head. Compare target and source rest orientations bone by bone. Apply rest-relative rotations in the corresponding parent space. Preserve the target's bone lengths.
2. Choose a single owner for ground travel. Either retain scaled root travel or extract it and drive a scene path. Adding a second path to an already traveling clip causes skating. Preserve the pelvis rise, weight transfer and turns. Resample source time at delivery fps. A one-second 30 fps take still lasts one second at 60 fps.
3. Match the support foot, pelvis direction, velocity and center of mass where clips meet. Align quaternion signs before interpolation. Blend compatible poses across a short overlap. Protect sharp cues and contacts from smoothing. Insert a transition take when the body would have to teleport between poses.
4. Check world-space heel and toe motion through each plant. Pin the weight-bearing contact, allow natural pivots, then release on lift. Correct the root and solve the leg with IK when needed. Check knees, elbows, wrist roll and finger placement on intermediate frames. Never stretch an arm to hide a missed mark.
5. Animate the face independently. Give the eyes a target before the head follows. Key anticipation, a readable peak and release across brows, eyelids, jaw, shoulders and breath. Let the expression carry through a cut. A confident smile fading into uncertainty should have a specific cause on screen.

## Make the group move together

- Map the ground plane, direction of travel, entrances, exits and visible obstacles in a wide view. Establish the lead's path across the location. Carry screen direction and positions between shots. A character who leaves the frame still needs a plausible next position.
- Give each supporting actor an active interval and a consequence. For a 3–4 person rush, overlap the actual incoming motion with small offsets. Vary distances, levels and recovery lengths. Stagger the readable reactions so the viewer follows one shared event. Avoid a circle of frozen extras, simultaneous clone poses and repeated resets to idle.
- Give the hero a continuous path through the group. Alternate movement, evasions, brief stillness and visible effort. Review contacts from the render camera and a second angle. Check for floating feet, body crossings, mesh collisions, reactions before the cause, or a foreground torso hiding the lead.
- Change the dramatic situation between groups. Let an open space narrow, reverse who has momentum, or isolate the rival. Give the final exchange a different rhythm and a visible consequence. Allow time for the last reaction and sound tail.

## Keep a motion ledger

Use [moves.csv](../examples/blocking/moves.csv) with the planned beat ranges. After animation, regenerate rows from the clips that contribute to the edit. Each row records actor ID, global start and exclusive end, role and canonical source ID. Use `-` for custom motion, and use the same source ID for all derivatives. Use `incoming` only for the active approach, excluding standby and recovery.

```sh
python3 templates/tools/shot_check.py shots.csv --fps 60 --moves moves.csv
```

The checker counts distinct listed source IDs and reports the peak number of different incoming actors and the first frame of that peak per shot. Two blended clips on one rig count as one actor. A peak that lasts a single frame can still feel sequential. Inspect the interval in motion, including the turn into it and the recovery. The tool cannot infer visibility, performance quality or source identity from pixels.

## Camera, lighting and sound

| Viewer problem | First change to try |
|---|---|
| Cannot see who moved | Widen until the lead, incoming silhouettes and planted feet read. Keep the fastest shared beat in this view. |
| Foreground hides the lead | Check projected head and torso positions through the crossing. Offset the camera laterally or change its height before changing the cut. |
| Camera seems to chase the performer | Track a stable torso or group center. Lead the travel slightly, then settle on the cue. Preserve action through the cut. Reserve a short POV for a change of perspective, then re-establish geography. |
| Movement feels repetitive | Compare adjacent silhouette sequences without sound. Change the take, path, cadence or response. Let a longer take play when the cast supplies the motion. |
| Skin or clothing disappears | Separate value groups with a motivated key, controlled fill and edge light. Inspect hands against the background, eye detail under the brow, contact shadows and highlights in motion. |
| Every event sounds the same | Keep a continuous location bed. Place footsteps on plants, cloth on motion, a passing sound on a miss and a distinct transient on visible contact. Vary layers and dynamics. Leave space for breath, silence and the final decay. |

For a repair, recheck both edit boundaries at full speed. Scrub the occlusion, contact and recovery frame by frame. Record the remaining limitations, including reused designs or subtle sliding, when they affect the result.
