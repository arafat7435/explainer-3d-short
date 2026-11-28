# Explainer 3D Short (Claude skill)

Makes 30-40 s vertical realistic-3D explainer shorts in the style of the big 3D-explainer channels: one curious
question, a calm narrator, big white captions, semi-realistic people and props in a clean bright world, a camera that
glides from wide to macro. Built entirely by Claude with Blender, ElevenLabs and ffmpeg - no AI video generator.

Proven on **"Can A Coin Dropped From A Skyscraper Kill You?"** (31.8 s), after 3 strict reviewer rounds and client notes.

## Contents
| Path | What it is |
|---|---|
| `SKILL.md` | The pipeline, client rules, final look values, gotchas, readability traps, review loop |
| `references/STYLE_BIBLE.md` | The channel look in numbers (format, picture rules, camera, easing, colours) |
| `references/STYLE_MEASURED.md` | Full measured study of 4 shorts (openings, camera, transitions, characters, sets, light, captions, audio) |
| `references/SHOT_BY_SHOT.md` | Frame-numbered timeline of the 4 studied shorts |
| `references/CAMERA.md` | Camera principles, framing solver, the 6 penny shots, how to measure motion |
| `references/CHARACTERS.md` | MPFB build, skin/hair/light values, expression weights and timings, hands |
| `references/ENVIRONMENT_LIGHTING.md` | City recipe, sky, sun, haze, materials, object sizes and placement rules |
| `references/SCRIPT_VOICE_AUDIO.md` | Script formula with reference transcripts, voice audition, captions, SFX, mix |
| `references/REVIEW_LOG.md` | Every rejection and fix, pre-render checklist, reviewer prompt |
| `references/images/` | Reference boards, channel contact sheets, thumbnails, our progress boards, final frames |
| `references/sheets/` | Every 3rd frame of the 4 studied shorts, frame numbers burned in |
| `references/data/` | Per-frame camera motion CSVs of the 4 studied shorts |
| `templates/blender/` | Blender build modules (world, city, people, rigging, props, framing, camera presets, highlights, look passes, shot switching, background render) |
| `templates/audio/` | ElevenLabs voice audition / TTS with word times / pause tightening / STT / SFX; pitch measurement |
| `templates/edit/` | Caption groups, Swift caption overlay renderer, ffmpeg assembly with dissolves and the sound mix |
| `templates/tools/` | Motion measurement, contact sheets, comparison boards |
| `examples/penny/` | The full penny short: animate.py (all 6 shots), script, lines, word timings, caption spec |

## Install
1. Copy this folder to `~/.claude/skills/explainer-3d-short/`.
2. Install Blender 5.x + the MPFB extension with its asset packs, the Blender MCP (Sketchfab enabled), ffmpeg, Xcode
   command line tools (for `swiftc`).
3. Put `ELEVENLABS_API_KEY=...` in `.env.local` next to your project folder.
4. In Claude Code: *"Use the explainer short skill and make a short about ..."*.

## Build order inside Blender (project folder = `SHORT_ROOT`, code copied to `<project>/build/`)
```
scene_setup.py        render settings, world sky, sun
(import city tile)    Sketchfab, then ground it and clear the hero site (see ENVIRONMENT_LIGHTING.md)
set_build.py          hero tower (world.hero), plaza, curbs, neighbours
look2.py              city copies to the horizon + water + haze
people.py / props.py  cast and hero props
animate.py            per-shot collections, cameras, objects, acting, highlights (adapt from examples/penny)
fixes.py, look3.py    final look pass (constant sky, Punchy grade, skin, hair, light rig)
render_shots.py       background renders: frames for review boards, then shot by shot
```
Then `overlay_spec.py` → `overlay.swift` → `assemble.py`.

## Credits and licences
- Code and docs: free to use and change.
- Assets used in the example (credit them in the video description): "New York City. Manhattan" by truekit (CC-BY),
  "Penny (Coin)" by Yanez-Designs (CC-BY). MPFB/MakeHuman assets follow their own licences (several are CC-BY).
- Reference images are included for private style study only. Use them for the look, never for content.
- ElevenLabs free plan does not allow commercial use.
