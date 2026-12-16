---
name: explainer-3d-short
description: Plan, build and revise original Blender 3D explainer shorts, anatomy and engineering cutaways, incident reconstructions and cinematic character or fight scenes. Use for CurioFrame or Zack D Films style requests, the penny example, narration sync, Mixamo retargeting, ensemble blocking and shot review.
---

# 3D explainers and cinematic scenes

Start with the requested deliverable. A script, a test shot, a finished film and a repair each need a different amount of work. Preserve the requested runtime, language, aspect ratio, sound and approved material. Use reference media to study timing, lighting and staging. Keep study material private and create original shots, characters and scripts.

## Choose the workflow

- **Narrated explainer.** Default to a 35–40 second English vertical short, 1080×1920 at 30 fps. Open on a short question and show the event on the first spoken line. Use a consistent bright outdoor sky for this look, expressive people, shaped light and captions as the only overlay. Use a tracked highlight for emphasis.
- **Mechanism or incident.** Establish the real object and scale, show the cause changing it, then show the consequence. Keep a landmark in frame through a cutaway. Verify the model, sequence and measurements. State uncertainty when the evidence is disputed. End on the outcome the hook promised.
- **Cinematic action.** Use the requested running time and composition. When the brief is purely visual, let the actors, environment, music and effects carry the story. Follow [ensemble motion](references/ENSEMBLE_MOTION.md) for Mixamo, full-body retargeting, simultaneous action, reactions, camera coverage and sound. Leave room for a whole movement to read.
- **Revision.** Identify the faulty frames and preserve accepted sections. Adjust animation and camera keys around the cue, render the affected range with handles and check both joins. Preserve the playback speed and approved sound.

## Production order

1. **Lock the story and sound.** For factual work keep sources in the project. Use a supplied voice track first. Remove requested slates or spoken edits before extracting word times. For generated speech use the chosen voice, audition when needed and confirm any substitution. Skip voice setup for silent or score-only scenes.
2. **Plan before Blender code.** Follow [shot planning](references/SHOT_PLANNING.md). Write a small table or CSV with duration, one visible change, camera move, exact cue frame and a readable end pose for every beat. Run [shot_check.py](templates/tools/shot_check.py) with the project rate to print timings and select preview frames. A continuous camera move can cover several beats.
3. **Block and inspect.** Render a low-resolution animatic and contact sheet from the plan before fine detail. Check the start, approach, cue, hold and final frame at thumbnail size. Play at delivery speed with actual sound and any captions. Fix competing actions, sliding feet, hidden subjects, camera lag and late reveals here. One readable event can involve several moving actors.
4. **Develop the look.** Test the widest view, closest detail and hardest crossing through the actual lens. Use real scale, articulated parts and intact materials. Separate foreground, action and background by depth, value and light. Ground assets with shadows and environmental reflections. Protect detail on skin, eyes, fabric and metal. Reject broken imports and visible tile edges.
5. **Animate.** Match gaze, weight shift and expression to the cause. Check shoulders, elbows, wrists, fingers, feet and props through reach, contact and release. Ease camera handoffs toward a visible target. Inspect the midpoint and first sharp landing. Treat fast short-form camera measurements as diagnostic hints. Hold a wider view when the performers already supply the motion.
6. **Review before full render.** Check a moving sample at final shutter and lighting through the fastest move, strongest reaction and longest effect. Include a transition and the busiest group crossing. Review the boards and clips against the plan. When available and authorized, use an independent reviewer and recheck the fixes with the same reviewer. Otherwise run the review directly. Resolve visible errors before rendering the full sequence.
7. **Render and edit.** Use background jobs with separate shot outputs. Keep consistent frame numbering across animation, edit, captions and SFX. Use a clean cut, matched motion or compatible dissolve. Layer continuous ambience, motivated effects and music around the main sound. Place transients on visible events and let the final picture and sound resolve.
8. **Verify the export.** Check the encoded video at speed with sound, compare the cue sheets and scrub suspect intervals. Verify dimensions, frame rate, decoded count, timestamps and audio duration. Recheck all repaired joins. Give the user the finished file, relevant credits and any remaining limitations. Distinguish automated checks, sampled review and full playback.

## CurioFrame production preferences

- Keep captions concise and clear of faces, relevant hands and moving parts. For CurioFrame branding, place the existing wordmark on a plausible surface and check its perspective and legibility after encoding.
- Keep the original subject recognizable through a reveal. A dressing can remain visible as the forearm reveals the vein. The earcup can stay in view while its shell reveals the microphone and driver. Attach the highlights to the moving geometry.
- For audible effects, demonstrate the change in the mix. For example, let the steady rumble fade at the listener’s ear while a different cabin sound remains audible.
- For a fast narrated short, review stretches longer than 1–1.5 seconds without a visible change. A reveal, silhouette change or expression can carry a beat without a cut. For action, judge group geography and continuity at normal speed.

## Step table (read the right file before each step)
| Step | Read |
|---|---|
| Shot plan, preview sheets, causal reveals and edit checks | [Shot planning](references/SHOT_PLANNING.md) |
| Mixamo, ensemble action, expressions, contacts and sound design | [Ensemble motion](references/ENSEMBLE_MOTION.md) |
| Topic, script, voice, pace, captions, sound | `references/SCRIPT_VOICE_AUDIO.md` |
| Look of the channel (measured numbers) | `references/STYLE_BIBLE.md`, then `references/STYLE_MEASURED.md` for detail |
| Additional short-form camera and acting examples | `references/STUDY_SET2.md` + `references/images/set2/` |
| Shot structure of real examples, frame by frame | `references/SHOT_BY_SHOT.md`, sheets in `references/sheets/` |
| Camera moves, framing, easing, transitions | `references/CAMERA.md` |
| People: build, skin, hair, faces, acting, light rig | `references/CHARACTERS.md` |
| World: city, sky, haze, props, placement, lighting | `references/ENVIRONMENT_LIGHTING.md` |
| What reviewers/client rejected and the fixes | `references/REVIEW_LOG.md` for the narrated example |
| Images to compare against | `references/images/` (see list at the bottom) |

## Tools and worked example

- The [penny example](examples/penny/) runs 954 frames across six shots at 30 fps. Its shot names, paths, fps, dimensions, mix and frame ranges are project settings. Adapt those values together before reusing the templates. Keep render handles outside the edit intervals.
- Use Blender in the background with [scene templates](templates/blender/) for layout and rendering. MPFB and its asset packs support the supplied character example. Use Blender MCP or available asset libraries when useful. Verify asset access and credits before relying on a service. Preserve pivots and armatures during import.
- [eleven.py](templates/audio/eleven.py) supports auditions, generation and alignment. Keep keys in the environment or an untracked local file. [Edit templates](templates/edit/) include a Swift caption renderer for macOS and an ffmpeg assembly example. Use ffprobe for export checks.
- [Blocking examples](examples/blocking/) cover a narrated reveal and an ensemble scene. The plan checker uses Python 3.9+. Boards need Pillow. [motion.py](templates/tools/motion.py) uses NumPy and a portrait sampling grid. Adapt its grid to the delivery shape for landscape footage.

## Archived look values (penny short after all review rounds)
- **Render:** EEVEE, 1080x1920, 30 fps, motion blur shutter 0.5, raytracing on, TAA 32, AgX view + **"AgX - Punchy"**
  look, exposure -0.15. Light post grade in ffmpeg `eq=contrast=1.08:saturation=1.18` (skip if Punchy already applied).
- **Sky (world shader):** camera sees a vertical gradient horizon `#8fd0f7` → zenith `#1f8fe6`; what lights the scene is
  a paler mix (62 % toward `#e8eef2`) so faces are not blue. Constant for the whole film.
- **Sun:** energy 5.5, angle 1.2°, colour `#ffe7c6`, direction (.42, .62, -.66) (front-left, ~41° high).
- **Distance haze** in the city material: mix to `#9fd6f7`, starting 700 m, full at +2600 m, max 55 %. Gives the
  aerial-perspective depth the reference has; without it a photogrammetry city looks like a model on a table.
- **Hero glass** roughness 0.22-0.25 (lower values put a hard white sun blob on the facade that steals attention).
- **Characters:** MPFB skin group: colorMixIn (1, .42, .32) at .10, Roughness .36, Contrast .22, SSS strength .45, pore
  strength .35, subdivision render level 2. Hair roughness .62, specular .35, no coat (shiny = plastic helmet).
  Light rig around the head: Key area 120 W warm `#ffe0bd` front-left-high, Rim 140 W cool `#e6f4ff` behind, Fill 25 W,
  all with cutoff 6 m so they only touch the person.
- **Highlight:** inverted-hull outline (`fx.glow`), yellow `#ffc70d`, 3 layers, fades in/out over 6 f, on the word that
  names the object. Thickness scale .14 for a coin, .4 for a pen (thin meshes need thicker shells).
- **Captions:** Verdana Bold 66 px, white, 9 px dark stroke + soft shadow, centred at y = 1500 of 1920, 1-3 words per
  card, hard swaps on the word, numbers as digits ("around 200", "about 50 feet"). Nothing else on screen.
- **Audio:** voice -12 LUFS integrated, music bed -21 dB under it, SFX -18..+12 dB by event, true peak -1 dB.

## Gotchas (each one cost time on the penny short)
- **Procedural box cities look cheap** no matter how many window shaders you add - two client rejections. Use a real
  textured city (Sketchfab "New York City. Manhattan" by truekit, CC-BY, 336k faces) and fake the horizon with instanced
  copies of the tile + water plane + haze.
- **Photogrammetry tiles float**: find ground height by ray-casting a grid, move the tile so streets sit at z = 0, and cut
  a hole for your own set by deleting faces inside a rectangle (bmesh) rather than boolean.
- **Camera aim solvers must use the true lens**: for a vertical frame with sensor_fit AUTO, the sensor width maps to the
  HEIGHT. A wrong FOV made the first solver turn the camera the wrong way. Use `framing.py` (Newton on yaw/pitch with
  the exact projection).
- **Gaussian-smoothing a camera that follows an accelerating object makes it lag** (blur of t² adds σ²·a) - the coin
  left the frame. Only smooth cameras of static scenes (`smooth_cam` on the street shots); falling shots are already
  analytic and object-locked.
- **Background flicker** in photogrammetry cities is texture shimmer from sub-pixel camera motion; more TAA samples did
  not change it (measured). Keep the camera solidly locked to its subject and avoid crawling detail at the frame edge.
- **Animated node values on the world** live on `world.node_tree.animation_data`, not `world.animation_data`. Clearing
  the wrong one left the "black sky" keys in place for a whole render.
- **MPFB in 5.3** is `bl_ext.user_default.mpfb` (not `blender_org`); expression targets are in
  `extensions/user_default/mpfb/data/targets/expression/units/`. Asset packs live in `extensions/.user/user_default/mpfb/data/`.
- **Poses drift between rebuilds** if a function reads the current pose: set pinch/hand poses from fixed numbers
  (`PINCH` in animate.py) every build.
- **Background render picks up the saved .blend at the start of each shot**: if you fix things while a multi-shot render
  runs, only the shots that had already started need re-rendering. Keep each shot a separate Blender process.
- Array modifier offset property is `constant_offset_displace` (not `_displacement`).
- `look` previews at 8 samples hide motion blur; a frame that looks right there can be a smear in the final render
  (the coin bounce). Check fast frames in a real render.
- `xfade` squeeze/slide transitions left empty bands that reviewers called render errors - use `fade` (8-12 f).
- Blender MCP calls block while Blender renders a preview; keep `look` sizes ≤ 900 px.

## Readability traps the reviewer caught (check every shot)
- Subject smaller than ~6 % of frame height = invisible on a phone (coin as a 10 px speck). Push in / longer lens.
- A pole, column or mullion lined up with a head reads as "mounted on a stick" - move the camera.
- A translucent red dome on hair reads as a hat/wound - impact glow must be a small soft patch on the crown only.
- A coin seen face-on with soft light reads as an orange ball - tilt it 30-45° so the rim shows.
- Pure black sky with a ruler-straight horizon reads as a missing sky.
- Clear/white props on a pale floor vanish - give the hero prop a saturated colour (the pen became blue).
- A single green blob in a planter reads as a lime - remove or use a real planter.
- Air/streak effects that pass through the subject look broken - route them around its silhouette.
- Teeth bared = fear; "puzzled" is brows up + slight open mouth + squint, no teeth.
- Half a head cropped at the frame edge during a reaction - frame the face in the upper middle with `frame_point`.
- Dark square props seen from above (soil, vents) read as holes/blotches.

## Images (references/images/)
- `reference_style/`: openings of 4 reference shorts, key frames per short, transitions frame by frame, gunshot/hit and
  arrow/scream actions, backdrop grid, caption close-up.
- `channel_study/`: contact sheets of 5 recent channel shorts (NYC, skydivers, revolving door, bullet) and a thumbnail
  wall showing the character look (realistic stylised humans, big expressive faces, saturated cyan backdrops); plus the
  frame the client sent when calling our v2 "too flat".
- `our_progress/`: v1 board (rejected: broken tile edges, washed out, pink-hat glow, rain-like air lines), v2 board and
  full-video sheets, v3 after client notes (constant sky, expressive faces, captions only).
- `final_frames/`: chosen frames from the penny short to match next time.
- `../sheets/`: every 3rd frame of the 4 studied shorts with frame numbers.
