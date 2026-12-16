# From a sound cue to a readable shot

## Decide what the audience should see

Before scene code, preview the opening, the hardest transition and the ending on paper. State the question the first image raises and the physical change the last image resolves. If the brief asks for a script first, deliver the script at that stage. Plan the timing again once the approved recording arrives.

- **Narrated short.** Listen through the actual take. Mark cue words on an edited copy, preserving the original. Remove spoken production notes when requested. Recompute timestamps after trimming. Use the same time origin for the camera, caption cards and sound. If a word falls at 1.20 s in a 30 fps edit, aim for the reveal at frame 36. Start the camera move early enough to arrive in focus.
- **Music or action scene.** Mark the visible changes first. Name an audible cue such as a footfall, a breath or the music dropping out. Use a visual marker for silence. Skip TTS and captions unless the brief needs them.
- **Long take.** A row can cover one beat of a continuous move. Match the outgoing pose, velocity, lens, lighting and screen direction to the next row. There is no implied cut. Use a few settled frames after the key pose when the action allows. Keep breathing, eye motion and background motion alive.

## Make the plan executable

Copy [shots.csv](../examples/blocking/shots.csv) for a narrated example or [ensemble.csv](../examples/blocking/ensemble.csv) for action. Each example covers a few seconds. Use **zero-based global frames** at the output rate. Intervals include the start and exclude the end, as in Python. The first row starts at zero and the next starts at the previous end. Leave render handles outside these intervals. In a one-based Blender scene, map edit frame 0 to scene frame 1 on both render and review.

| Field | Decision |
|---|---|
| shot | Unique short ID for this beat |
| start, end | Duration is (end − start) divided by fps |
| cue, cue_text | Frame and word, sound or action that must read on that frame |
| hold | First frame of the readable payoff or exit pose. A moving handoff can use the final frame. |
| action | One visible change. Several people can cause it together. |
| camera | Starting composition, move and landing target, or a motivated lock |

Plan in seconds and round absolute cue times once. Summing rounded durations causes drift. Record the first sharp arrival frame and the point of fastest camera travel separately when useful. Keep any aspect ratio, timing and fps specified in the brief. The included checker supports positive integer rates and constant-rate timelines.

Run from the skill root with Python 3.9 or later. Plan and motion checks need only the standard library. Contact sheets use Pillow. Checking an encoded preview also uses ffprobe, and making a sheet from video uses ffmpeg.

```sh
python3 templates/tools/shot_check.py examples/blocking/shots.csv --fps 30 --frames samples.txt
python3 templates/tools/shot_check.py examples/blocking/ensemble.csv --fps 60 --moves examples/blocking/moves.csv
```

The first prints the shot durations, cue frames and settles, and writes the sample frame numbers. The second reports five source IDs and a peak of three incoming actors at frame 55. The examples use illustrative IDs. See [ensemble motion](ENSEMBLE_MOTION.md) for how to produce a real ledger.

## Check the rough cut before detail work

1. Block the camera and main silhouettes with simple materials. Set render resolution to about 25–40% in a working scene. Keep the delivery aspect ratio, lens, frame rate, action timing and actual captions or sound. Use a fresh preview directory so cached full renders cannot mask a change.
2. Render the sample indices in `samples.txt` from that plan. The supplied [Blender stills helper](../templates/blender/render_shots.py) accepts them as individual arguments after `-- frames review/stills` once its shot map and scene are adapted. It writes `f0000.png`, `f0001.png` and so on. With another renderer, match those names. Alternatively render the entire low-resolution animatic and pass it directly to the checker.
3. Run the applicable commands below with your own plan, rate and paths. Use a fresh board directory per revision. Each row shows start, approach, cue, hold and last frame. The highlighted label marks the cue. The approach sample is halfway from start to cue. Inspect extra frames around a fast transition or crossing.
4. Look at the thumbnails in order without reading the narration. Can you identify the subject, see what changed, and follow the result? Then play the animatic with sound at normal speed. If a reveal is late, move its keys. If two details compete, separate their peaks or simplify the background. Repair a hidden contact by changing blocking or camera angle. Repeat the failed passage before spending time on materials or facial detail.

```sh
python3 templates/tools/shot_check.py shots.csv --fps 30 --stills review/stills --board review/blocking
python3 templates/tools/shot_check.py shots.csv --fps 30 --video animatic.mp4 --board review/animatic --audio
python3 templates/tools/shot_check.py shots.csv --fps 30 --video final.mp4 --board review/final --audio
ffmpeg -nostdin -v error -xerror -i final.mp4 -map 0:v:0 -map '0:a:0?' -f null -
```

The video check measures decoded frame count and timestamp spacing. With `--audio` it requires the first audio stream to begin and end within a frame of the planned video, subject to container metadata. Omit the flag for silent previews. Decode errors, missing audio and off-by-one cuts deserve a fix. Matching timestamps alone cannot verify acting, duplicated pictures, or perceived sound sync. Watch and listen separately. If only samples were reviewed, describe that scope accurately.

## Design a causal reveal

- **Inside a body or product.** Pick a surface landmark and keep it visible as a local mask reveals the inner geometry. Bind the reveal and highlights to the same moving rig. Show the change entering, traveling, causing a response and resolving back on the outside. Inspect halfway for floating anatomy, hollow dark holes, interpenetration and text hiding the cue.
- **Airflow or another invisible process.** Orient the viewer on the intact object. Follow one path through the cutaway, then separate the branches using consistent color, spacing and direction. For a turbofan, keep the inlet rim visible when the bypass stream separates from the core. Show the turbine and shaft moving together before returning to the aircraft's motion. Introduce one relationship at a time.
- **Incident reconstruction.** Verify the specific model, markings, geography, sequence and reported measurements. Distinguish a proposed cause from an observed event. Represent changes in height or speed through consistent ground scale, horizon, cloud layers or a motivated instrument when permitted. Show wheel rotation, compression, settling and rollout across touchdown. Give the outcome its own readable beat.
- **Visual continuity.** Check imported parts at the closest planned distance. Preserve separate pivots and rigged pieces. Replace broken glazing, missing surfaces and toy-like geometry before animation. Ground assets against a contact shadow. Balance foreground detail, atmospheric distance, scale cues, reflections and light direction across camera moves.

## Revise a short passage

Keep a record of accepted frame ranges, fps, lens, materials, sound mix and render settings. Rebuild the faulty interval with handles. Compare the last frames before it, the entry, the cue, the exit and the first frames after it. Verify the frame count and audio position after replacing it. Update any preview images affected by the change. Preserve earlier exports until the new one passes.
