"""Check an edit plan and optionally make frame-accurate review sheets.

Python 3.9+. Plan and motion checks need only the standard library.
Video checks use ffprobe. Boards use Pillow and, for video input, ffmpeg.
"""
import argparse
import csv
import json
import subprocess
from collections import Counter
from fractions import Fraction
from pathlib import Path


def read_rows(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != columns.split():
            raise ValueError(f"{path} needs columns {columns.replace(' ', ',')}")
        for row in reader:
            if None in row or not all(v and v.strip() for v in row.values()):
                raise ValueError(f"{path}:{reader.line_num} missing or extra value")
            yield {k: v.strip() for k, v in row.items()}


def plan(path, fps):
    end, seen, shots = 0, set(), []
    for r in read_rows(path, "shot start end cue hold cue_text action camera"):
        name = r["shot"]
        a, b, cue, hold = (int(r[k]) for k in ("start", "end", "cue", "hold"))
        if name in seen or a != end or not a <= cue <= hold < b:
            raise ValueError(f"{name}: need unique shot, start={end} and start <= cue <= hold < end")
        seen.add(name)
        end = b
        # Approach halfway to the cue. Short beats can share a tile.
        frames = [a, (a + cue) // 2, cue, hold, b - 1]
        shots.append((name, frames))
        print(f"{name}  {(b-a)/fps:.3f}s  f{cue} {r['cue_text']}  "
              f"{b-hold}f settle  |  {r['action']}  |  {r['camera']}")
    if not shots:
        raise ValueError("Empty shot list")
    print(f"{end} frames at {fps} fps, {end/fps:.3f}s")
    return end, shots


def motions(path, length, shots):
    events, sources = [], set()
    for r in read_rows(path, "actor start end role source"):
        a, b = int(r["start"]), int(r["end"])
        if not 0 <= a < b <= length:
            raise ValueError(f"{r['actor']}: invalid motion interval [{a},{b})")
        if r["source"] != "-":
            sources.add(r["source"])
        if r["role"] == "incoming":
            events.extend([(a, 1, r["actor"]), (b, -1, r["actor"])])
    print(f"{len(sources)} distinct source IDs listed")
    # Process departures before arrivals. A blended pair on one rig counts once.
    active, pos = Counter(), 0
    events.sort()
    for name, frames in shots:
        best, first = 0, None
        for f in range(frames[0], frames[-1] + 1):
            while pos < len(events) and events[pos][0] == f:
                _, change, actor = events[pos]
                active[actor] += change
                if not active[actor]:
                    del active[actor]
                pos += 1
            if len(active) > best:
                best, first = len(active), f
        print(f"{name}  peak incoming actors {best}" + (f" at f{first}" if best else ""))


def check_video(video, length, fps, audio):
    cmd = ["ffprobe", "-v", "error", "-of", "json"]

    def probe(*args):
        return json.loads(subprocess.check_output(cmd + list(args) + [str(video)]))

    streams = probe("-show_streams")["streams"]
    v = next(s for s in streams if s["codec_type"] == "video")
    a = next((s for s in streams if s["codec_type"] == "audio"), None)
    if Fraction(v["avg_frame_rate"]) != fps:
        raise ValueError(f"Video reports {v['avg_frame_rate']} fps, expected {fps}")
    if audio:
        if not a:
            raise ValueError("Missing audio stream")
        if "start_time" not in a or "duration" not in a or "start_time" not in v:
            raise ValueError("Cannot verify audio timing from stream metadata")
        offset = float(a["start_time"]) - float(v["start_time"])
        drift = float(a["duration"]) - length / fps
        for field, diff in (("start", offset), ("duration", drift), ("end", offset + drift)):
            if abs(diff) > 1 / fps + 1e-6:
                raise ValueError(f"Audio {field} differs by more than one frame")
    frames = probe("-select_streams", "v:0", "-show_frames",
                   "-show_entries", "frame=best_effort_timestamp")["frames"]
    if len(frames) != length:
        raise ValueError(f"Decoded {len(frames)} frames, expected {length}")
    tick = Fraction(v["time_base"])
    base = int(frames[0]["best_effort_timestamp"])
    previous = -1
    for i, frame in enumerate(frames):
        time = (int(frame["best_effort_timestamp"]) - base) * tick
        if time <= previous or abs(time - Fraction(i, fps)) > min(tick, Fraction(1, 2*fps)):
            raise ValueError(f"Unexpected timestamp at frame {i}")
        previous = time
    print(f"Video timing OK, {v['width']}x{v['height']}, {len(frames)} frames")
    if audio:
        print("Audio stream start, duration and end OK. Listen for perceptual sync separately.")


def board(args, shots, indices):
    from PIL import Image, ImageDraw
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        paths = {i: args.stills / f"f{i:04d}.png" for i in indices} if args.stills else {}
        if args.video:
            select = "+".join(f"eq(n\\,{f})" for f in indices)
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(args.video),
                            "-map", "0:v:0", "-vf", f"select={select},scale=288:288:force_original_aspect_ratio=decrease",
                            "-fps_mode", "passthrough", "-start_number", "0", f"{tmp}/%06d.png"], check=True)
            paths = {f: Path(tmp) / f"{i:06d}.png" for i, f in enumerate(indices)}
        with Image.open(paths[0]) as first:
            w, h = (288, 174) if first.width >= first.height else (171, 288)
        args.board.mkdir(exist_ok=True, parents=True)
        for page, offset in enumerate(range(0, len(shots), 5), 1):
            rows = shots[offset:offset+5]
            sheet = Image.new("RGB", ((w+6)*5, (h+28)*len(rows)), "#10171e")
            pen = ImageDraw.Draw(sheet)
            for y, (shot, frames) in enumerate(rows):
                for x, (label, f) in enumerate(zip(("start", "approach", "cue", "hold", "last"), frames)):
                    left, top = x*(w+6), y*(h+28)
                    with Image.open(paths[f]) as img:
                        img.thumbnail((w, h))
                        sheet.paste(img, (left+(w-img.width)//2, top+(h-img.height)//2))
                    pen.text((left+5, top+h+5), f"{shot[:9]}  {label}  {f}",
                             fill="#ffcb65" if x == 2 else "white")
            dest = args.board / f"beats-{page:03d}.jpg"
            sheet.save(dest, quality=93)
            print(dest)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path)
    p.add_argument("--fps", type=int, required=True, help="integer delivery frame rate")
    p.add_argument("--moves", type=Path, help="optional motion ledger CSV")
    p.add_argument("--frames", type=Path, help="write the sample frame numbers to a text file")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--video", type=Path)
    src.add_argument("--stills", type=Path)
    p.add_argument("--board", type=Path, help="output directory for JPEG sheets")
    p.add_argument("--audio", action="store_true", help="require audio with matching start and duration")
    args = p.parse_args()
    if args.fps < 1 or (args.audio and not args.video) or (args.stills and not args.board):
        p.error("Use positive fps, --audio with --video, and --stills with --board")
    if args.board and not (args.video or args.stills):
        p.error("--board needs --video or --stills")
    try:
        length, shots = plan(args.plan, args.fps)
        indices = sorted({i for _, frames in shots for i in frames})
        if args.moves:
            motions(args.moves, length, shots)
        if args.frames:
            if args.frames.resolve() in {p.resolve() for p in (args.plan, args.moves, args.video) if p}:
                p.error("Frame list output must differ from input files")
            args.frames.write_text(" ".join(map(str, indices)) + "\n", encoding="utf-8")
        if args.video:
            check_video(args.video, length, args.fps, args.audio)
        if args.board:
            board(args, shots, indices)
    except (ValueError, KeyError, StopIteration, OSError, ImportError, subprocess.CalledProcessError, ZeroDivisionError) as exc:
        p.error(str(exc) or "No matching video stream")


if __name__ == "__main__":
    main()
