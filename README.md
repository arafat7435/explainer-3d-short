# Explainer 3D Short

A Blender production skill for narrated vertical explainers, incident reconstructions and cinematic action. Start with a short shot plan, check a low-resolution animatic against its cues, then render the approved motion and lighting. The original penny short remains a worked example.

## Try the timing check

Run these examples from the repository root with Python 3.9 or later. Neither needs assets, credentials or Blender.

```sh
python3 templates/tools/shot_check.py examples/blocking/shots.csv --fps 30
python3 templates/tools/shot_check.py examples/blocking/ensemble.csv --fps 60 --moves examples/blocking/moves.csv
```

The first plan runs for seven seconds. The second demonstrates a three-person overlap at frame 55. See [shot planning](references/SHOT_PLANNING.md) for preview sheets and export checks, and [ensemble motion](references/ENSEMBLE_MOTION.md) for Mixamo, retargeting, foot placement, facial acting, camera coverage and sound design. Bring your own licensed assets and animation clips.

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
1. Copy this folder to `~/.codex/skills/explainer-3d-short/` for Codex or `~/.claude/skills/explainer-3d-short/` for Claude Code.
2. For the Blender example, set up Blender 5.x, MPFB with asset packs, ffmpeg and ffprobe. The Swift caption helper needs the macOS command line tools. Board generation uses Pillow.
3. Only when generating with ElevenLabs, set `ELEVENLABS_API_KEY` in the environment or in an untracked `.env.local` in the project directory.
4. Ask the assistant to use the skill and specify the subject, format and any existing audio or motion assets.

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
- Check the terms of the selected voice and sound assets for your intended use.
