---
name: explainer-3d-short
description: Make a 30-40 s vertical (1080x1920, 30 fps) realistic-3D explainer short in the "Zack D. Films" style - one curious question or fact ("Can a coin dropped from a skyscraper kill you?"), a calm male narrator, big white word-group captions, semi-realistic 3D people and props in a clean bright world, one continuous gliding camera that dives from wide to macro and back, outline highlights instead of on-screen text. Built end to end by Claude with Blender (bpy, MPFB humans, Sketchfab assets), ElevenLabs voice/SFX and ffmpeg. Use when the user asks for a short "like Zack D Films", a 3D explainer/what-if short, "make the penny/coin video again", or says "use the explainer short skill".
---

# Realistic 3D explainer short (Blender + ElevenLabs + ffmpeg)

Proven on **"Can A Coin Dropped From A Skyscraper Kill You?"** (31.8 s, 954 frames, 6 shots, Liam voice), built in
`<project>/penny/` (build code `penny/build/`, renders `penny/renders/`, final `penny/penny_short.mp4`). It went through
3 strict reviewer rounds and 1 round of client notes; every lesson from those rounds is in this file and in
`references/REVIEW_LOG.md`. Read this file fully before starting, then the reference files the step table points to.

The style reference is a channel studied privately (4 shorts frame by frame + 5 recent ones + thumbnails, in `references/`).
- Those videos/frames are private study material. Never upload or publish them.
- Never copy their scripts, characters, branding or shots. Story, characters and voice are always our own.
- Never say the channel's name in a voice-over, caption or description.

## Client rules (from the user who commissioned the penny short - apply by default)
- **No on-screen text except the captions.** No "200 MPH", no labels, no arrows, no speed lines. To point at something,
  use an outline highlight on the object (see `fx.py`).
- **The sky never changes colour.** One constant bright blue for the whole film (no "dark sky = no air" tricks).
- **No flicker, no glitchy transitions.** Dissolves or camera moves only; never xfade squeeze/slide (they read as render errors).
- **Characters must not look flat**: lit with a key/rim/fill rig, expressive faces, real skin shading.
- **Camera must feel designed**: eased, subject always readable, never drifting off the subject.
- Clean, simple environment - "not AI slop". Real assets beat procedural boxes (procedural box cities were rejected twice).
- English, ~30-40 s, ElevenLabs voice the user picks after an audition.
- Run a strict reviewer subagent on test frames before every full render and on the final video.

## CurioFrame production preferences

- Aim for 35–40 seconds unless the brief specifies another length. Open on one short question and show the physical event it describes on the first spoken line.
- A supplied narration or selected voice takes priority over the audition workflow below. Time actions and caption phrases against the actual recording. Move the camera keyframes or re-render the affected passage to fix sync. Preserve natural playback speed. Confirm a voice substitution with the user before treating it as final.
- Reveal a mechanism inside the original subject. Keep the IV dressing in view as the forearm reveals the vein, or keep the earcup visible as its shell reveals the microphone and driver. Track highlights to the moving anatomy or components. Show the initiating event, the response, then its perceptible result.
- Ease the camera toward a specific visible target during each handoff. Inspect the midpoint as well as both endpoints at phone size. A move from wrist to head should follow the arm and shoulder and reach the head on the relevant word.
- Give each person a distinct silhouette and a reaction with a visible onset and release. Inspect shoulder, elbow, wrist, fingers and prop contact during reach, hold and release. Check lighting on faces and hands in the final framing.
- For CurioFrame shorts, place the existing channel wordmark on a believable object such as an IV dressing or earcup. Review its size, perspective and legibility in the encoded video.
- When the effect is audible, synchronize the demonstration with the picture. For active noise cancellation, let viewers hear the steady rumble diminish at the listener’s ear while a different cabin sound remains audible.
- Review the actual captioned export with sound. When revising a short, reuse approved frames and the supplied mix wherever possible, then check both boundaries of each replacement shot.

## Step table (read the right file before each step)
| Step | Read |
|---|---|
| Topic, script, voice, pace, captions, sound | `references/SCRIPT_VOICE_AUDIO.md` |
| Look of the channel (measured numbers) | `references/STYLE_BIBLE.md`, then `references/STYLE_MEASURED.md` for detail |
| **Current (2025-26) channel style: faster camera, follow-throughs, MetaHuman acting, emissive highlights** | `references/STUDY_SET2.md` + `references/images/set2/` - read before planning shots; the penny short matches the older, slower style |
| Shot structure of real examples, frame by frame | `references/SHOT_BY_SHOT.md`, sheets in `references/sheets/` |
| Camera moves, framing, easing, transitions | `references/CAMERA.md` |
| People: build, skin, hair, faces, acting, light rig | `references/CHARACTERS.md` |
| World: city, sky, haze, props, placement, lighting | `references/ENVIRONMENT_LIGHTING.md` |
| What reviewers/client rejected and the fixes | `references/REVIEW_LOG.md` (check it before EVERY render) |
| Images to compare against | `references/images/` (see list at the bottom) |

## Needs
- Blender 5.x (tested 5.3) with the **MPFB** extension and its asset packs (skins, clothes, hair). Blender MCP connected
  (execute code, look, Sketchfab search/import). Sketchfab enabled in the MCP; Tripo/Hyper3D generation only if the user
  has credits (both failed with "insufficient funds" on the penny short - do not plan around them).
- ffmpeg/ffprobe, yt-dlp (study only), Swift (`swiftc`, macOS) for the caption overlay and contact sheets.
- ElevenLabs key in `.env.local` (`ELEVENLABS_API_KEY=...`) in the project or its parent. Never print or commit it.
  Free keys: premade voices only, and no commercial licence - tell the user.
- Blender's bundled Python has numpy: use `/Applications/Blender.app/Contents/Resources/<ver>/python/bin/python3.13 -I`
  for analysis scripts. Add `SSL_CERT_FILE=/etc/ssl/cert.pem` when it calls HTTPS.

## Pipeline
1. **Topic + facts.** One question a viewer can picture, answered by one physical cause; hard objects beat faces/skin
   (cheaper to make look good). Fact-check with a real source and keep it in `script.md`. Ideas that suit the method:
   airplane window hole, round manhole covers, pen-cap hole, Roman arch keystone, jeans coin pocket, coin from a skyscraper.
2. **Script** (70-110 words, 30-38 s). Formula and the four transcribed reference scripts: `SCRIPT_VOICE_AUDIO.md`.
   Split into `lines.json`, one line per beat/shot (5-6 lines).
3. **Voice.** `templates/audio/eleven.py audition "<hook line>"` → measure pitch/pace, let the user pick (they picked
   **Liam**, `TX3LPaxmHKxFdv7VOQHJ`). `tts <voice>`, then `tighten` (cuts pauses > 0.30 s, loudnorm -12 LUFS) →
   `audio/vo.wav`, `words.json`, `segments.json` (frame ranges per line). Everything is timed to `words.json`.
4. **Shot plan** in `script.md`: per line → frames, picture, camera move + easing preset, what the object does, which
   word triggers it (reaction lands 0-3 frames before its word). Max ~6 shots; one place per shot.
5. **World** (`templates/blender/`): `scene_setup.py` (render, sky, sun), then import a real city/set from Sketchfab and
   place a clean hero building + plaza with `world.py`/`set_build.py` patterns, `look2.py` (city to the horizon + haze),
   `look3.py` (constant sky, grade, skin, character light rig). See `ENVIRONMENT_LIGHTING.md`.
6. **Props.** Sketchfab for recognisable real objects (penny: "Penny (Coin)" by Yanez-Designs); build simple hard props in
   code when imports are broken (the imported pen had a fully transparent barrel → rebuilt in `props.py`).
   Normalise every import: join meshes, PCA-align, centre, real-world size (penny 19 mm, pen 148 mm).
7. **People** (`people.py` → `make()`): MPFB human with game_engine rig, face shape keys, recoloured clothes, height
   normalised, feet on the ground. Pose with `rigging.py` (IK arm targets, hand orientation, finger curls).
8. **Animate** (`examples/penny/animate.py` is the full worked example): one collection + camera per shot (`SH_<shot>`,
   `CAM_<shot>`) with 8-frame handles, objects keyed every frame (linear keys, no Bezier overshoot), cameras aimed with
   `framing.frame_point()` so the subject sits exactly where you want it in frame. `shots.use("<shot>")` switches.
9. **Look checks.** `mcp look` frames strips while building; then a background render of ~20 frames across all shots
   (`render_shots.py frames`), composited with the captions, tiled into one board → **reviewer subagent** (prompt in
   `REVIEW_LOG.md`). Fix, re-render the board, repeat until the verdict has no "a normal viewer would notice" items.
10. **Render** each shot in background Blender (`render_shots.py shot <S>`), ~2-11 s/frame on an M-series Mac with EEVEE
    (about 35-45 min for 954 frames). Never render through the user's open Blender window.
11. **Edit** (`templates/edit/`): `overlay_spec.py` → `overlay.json` (caption groups), `overlay.swift` → transparent
    caption PNGs, `assemble.py` → shots joined with dissolves centred on the cuts, captions on top, grade, voice + looped
    music bed -21 dB + SFX at their frames, loudnorm -12 LUFS / -1 dBTP, H.264 CRF 16.
12. **QA + final review.** Every-6th-frame contact sheets of the MP4 → look yourself → reviewer subagent → fix → deliver
    with SendUserFile. State plainly what was not checked (you cannot listen to the audio).

## Final look values (penny short after all review rounds)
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

## Look-match loop (reuse for any "make it look like X")
1. Measure the reference first (frames every 1-3, camera motion CSV with `templates/tools/motion.py`, colours sampled).
2. Build with real assets, render a board of ~20 frames across all shots with final captions.
3. Strict reviewer subagent (general-purpose) with the board + reference boards → verdict + numbered fixes + keep list.
4. Fix, re-board, resume the SAME reviewer agent with SendMessage (it keeps context and checks its own earlier list).
5. Full render only when the reviewer has nothing a normal viewer would notice; review the final MP4 sheets again.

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
