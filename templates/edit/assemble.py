"""Assemble the final short once renders/S1A..S5 are complete:  python3 build/assemble.py
Joins the six shots with transitions centred on the cuts, overlays captions/readouts, grades, mixes voice + music + SFX."""
import os, subprocess

ROOT = os.environ.get("SHORT_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS, END, HANDLE = 30, 954, 8
SHOTS = [("S1A", 0, 76), ("S1B", 76, 173), ("S2", 173, 392), ("S3", 392, 693), ("S4", 693, 786), ("S5", 786, END)]
TRANS = {76: ("fade", 8), 173: ("fade", 12), 392: ("zoomin", 12), 693: ("fade", 8), 786: ("fade", 12)}

inputs, filt = [], []
for i, (s, a, b) in enumerate(SHOTS):
    t_in = TRANS[a][1] // 2 if a in TRANS else 0
    t_out = TRANS[b][1] // 2 if b in TRANS else 0
    first, last = a - t_in, min(b + t_out, END) - 1
    inputs += ["-framerate", str(FPS), "-start_number", str(first), "-i", f"{ROOT}/renders/{s}/%04d.png"]
    filt.append(f"[{i}:v]trim=end_frame={last - first + 1},setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
prev = "v0"
for i, (s, a, b) in enumerate(SHOTS[1:], 1):
    kind, n = TRANS[a]
    filt.append(f"[{prev}][v{i}]xfade=transition={kind}:duration={n / FPS:.4f}:offset={(a - n // 2) / FPS:.4f}[x{i}]")
    prev = f"x{i}"
k = len(SHOTS)
inputs += ["-framerate", str(FPS), "-start_number", "0", "-i", f"{ROOT}/renders/overlay/%04d.png"]
filt.append(f"[{prev}]eq=contrast=1.08:saturation=1.18[g];[g][{k}:v]overlay=format=auto,format=yuv420p[vout]")

# audio: voice, looped music bed under it, sound effects at their frames (file, frame, gain dB)
SFX = [("coin_release", 11, 12), ("fall_whoosh", 16, -8), ("flip", 166, -14), ("vacuum_drain", 188, -6), ("speed_rise", 262, -16),
       ("flip", 385, -14), ("air_flutter", 400, -4), ("air_flutter", 520, -6), ("flip", 688, -16), ("coin_tap", 725, 10),
       ("flip", 779, -14), ("pen_drop", 862, -18), ("pen_thunk", 904, 0)]
a0 = k + 1
inputs += ["-i", f"{ROOT}/audio/vo_liam_final.wav", "-i", f"{ROOT}/audio/sfx/music.mp3", "-i", f"{ROOT}/audio/sfx/music.mp3"]
filt.append(f"[{a0 + 1}:a]atrim=0:19.6[m1];[{a0 + 2}:a]atrim=0:19.6[m2];[m1][m2]acrossfade=d=1.5,atrim=0:{END / FPS:.3f},volume=-21dB[music]")
mix = ["[vo]", "[music]"]
filt.append(f"[{a0}:a]aresample=48000,apad=whole_dur={END / FPS:.3f}[vo]")
for j, (name, f, g) in enumerate(SFX):
    idx = a0 + 3 + j
    inputs += ["-i", f"{ROOT}/audio/sfx/{name}.mp3"]
    ms = int(f / FPS * 1000)
    filt.append(f"[{idx}:a]aresample=48000,volume={g}dB,adelay={ms}|{ms}[s{j}]")
    mix.append(f"[s{j}]")
filt.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,atrim=0:{END / FPS:.3f},loudnorm=I=-12:TP=-1:LRA=7[aout]")
out = f"{ROOT}/penny_short.mp4"
cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[vout]", "-map", "[aout]",
       "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print("wrote", out)
