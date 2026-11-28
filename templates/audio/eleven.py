"""ElevenLabs helper for the explainer short. Run from the project folder (the one holding lines.json).

The API key is read from $ELEVENLABS_API_KEY or from a `.env.local` file in this folder or its parent
(`ELEVENLABS_API_KEY=...`). Never print it, never write it into a script, never commit it.

  python3 eleven.py voices                          list voices the key may use (free keys: premade only)
  python3 eleven.py audition "<hook line>" [ids..]   one hook line in several voices -> audio/audition/<name>.mp3 + pitch/pace
  python3 eleven.py tts <voice_id> [speed]           lines.json -> audio/vo_raw.mp3 + audio/words_raw.json (char-aligned)
  python3 eleven.py tighten                          cut pauses >0.30 s to ~0.24 s, loudnorm -> audio/vo.wav, words.json, segments.json
  python3 eleven.py stt <file>                       speech-to-text with word times (scribe_v1) -> <file>.words.json
  python3 eleven.py sfx                              generate audio/sfx/*.mp3 from SFX_PROMPTS below (edit per story)

On macOS python.org/Homebrew builds may lack CA certificates: run with SSL_CERT_FILE=/etc/ssl/cert.pem.
"""
import base64, json, os, re, subprocess, sys, uuid, urllib.error, urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io"
HERE = Path.cwd()
FPS = 30
# Premade voices that worked for this style (free plan can use premade voices only; library voices need a paid plan).
VOICES = {"liam": "TX3LPaxmHKxFdv7VOQHJ", "eric": "cjVigY5qzO86Huf0OWal", "brian": "nPczCjzI2devNBz1zQrb",
          "chris": "iP95p4xoKVk53GoZ742B", "will": "bIHbv24MWmeRgasZH58o", "adam": "pNInz6obpgDQGcFmaJgB"}
SETTINGS = {"stability": 0.45, "similarity_boost": 0.75, "style": 0.2}
SFX_PROMPTS = {   # name: (prompt, seconds)  -- one per visible event; keep them short and literal
    "whoosh": ("fast air whoosh of a small object falling past the camera from a tall building", 2.5),
    "tap": ("a single small coin lightly tapping on a person's head, soft tick", 1.2),
    "thunk": ("a ballpoint pen striking and sticking into a wooden bench, sharp wooden thunk", 1.2),
    "swoosh": ("quick soft swoosh transition sound effect", 0.6),
    "music": ("calm curious documentary background music, soft piano and light pizzicato strings, steady gentle pulse, "
              "92 bpm, loopable, no drums", 22.0),
}


def key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    for p in (HERE / ".env.local", HERE.parent / ".env.local"):
        if not k and p.exists():
            for line in p.read_text().splitlines():
                if line.startswith("ELEVENLABS_API_KEY="):
                    k = line.split("=", 1)[1].strip()
    if not k:
        sys.exit("no ELEVENLABS_API_KEY (env or .env.local)")
    return k


def call(path, body=None, headers=None, raw=False):
    h = {"xi-api-key": key(), **(headers or {})}
    if isinstance(body, dict):
        body = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    try:
        r = urllib.request.urlopen(urllib.request.Request(API + path, body, h), timeout=180).read()
        return r if raw else json.loads(r)
    except urllib.error.HTTPError as e:
        return {"error": e.code, "detail": e.read()[:300].decode(errors="replace")}


def words_from_alignment(a):
    words, cur = [], None
    for c, s, e in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
        if c.isspace():
            if cur:
                words.append(cur)
                cur = None
        elif cur is None:
            cur = {"text": c, "start": s, "end": e}
        else:
            cur["text"] += c
            cur["end"] = e
    if cur:
        words.append(cur)
    return words


def tts(voice, text, speed=1.0):
    return call(f"/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
                {"text": text, "model_id": "eleven_multilingual_v2", "voice_settings": {**SETTINGS, "speed": speed}})


def duration(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


def cmd_voices():
    v = call("/v1/voices")
    for x in v.get("voices", []):
        l = x.get("labels") or {}
        print(x["voice_id"], "|", x["name"], "|", x.get("category"), "|", l.get("gender"), l.get("age"), l.get("accent"))


def cmd_audition(line, ids):
    out = HERE / "audio" / "audition"
    out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(Path(__file__).parent))
    from pitch import stats
    for name in ids or ["liam", "eric", "brian", "chris"]:
        r = tts(VOICES.get(name, name), line)
        if "error" in r:
            print(name, r)
            continue
        f = out / f"{name}.mp3"
        f.write_bytes(base64.b64decode(r["audio_base64"]))
        d = r["alignment"]["character_end_times_seconds"][-1]
        print(f"{name}: {d:.2f}s {len(line.split()) / d:.2f} words/s pitch {stats(str(f))}")


def cmd_tts(voice, speed):
    lines = json.loads((HERE / "lines.json").read_text())
    r = tts(VOICES.get(voice, voice), " ".join(lines), speed)
    if "error" in r:
        sys.exit(str(r))
    (HERE / "audio").mkdir(exist_ok=True)
    (HERE / "audio" / "vo_raw.mp3").write_bytes(base64.b64decode(r["audio_base64"]))
    w = words_from_alignment(r["alignment"])
    (HERE / "audio" / "words_raw.json").write_text(json.dumps(w, indent=1))
    print("words", len(w), "duration", round(w[-1]["end"], 2))


def cmd_tighten(max_gap=.30, keep_before=.14, keep_after=.10):
    A = HERE / "audio"
    w = json.loads((A / "words_raw.json").read_text())
    cuts = [(w[i]["end"] + keep_before, w[i + 1]["start"] - keep_after)
            for i in range(len(w) - 1) if w[i + 1]["start"] - w[i]["end"] > max_gap]
    end = w[-1]["end"] + .35
    keep, p = [], 0.0
    for a, b in cuts:
        keep.append((p, a))
        p = b
    keep.append((p, end))
    fc = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b - a - .008:.3f}:d=0.008[s{i}];"
                 for i, (a, b) in enumerate(keep))
    fc += "".join(f"[s{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1,loudnorm=I=-12:TP=-1:LRA=7,aresample=48000"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(A / "vo_raw.mp3"), "-filter_complex", fc, str(A / "vo.wav")], check=True)
    shift = lambda t: t - sum(max(0, min(t, b) - a) for a, b in cuts)
    for x in w:
        x["start"], x["end"] = round(shift(x["start"]), 3), round(shift(x["end"]), 3)
    (A / "words.json").write_text(json.dumps(w, indent=1))
    lines = json.loads((HERE / "lines.json").read_text())
    total, segs, i = round(duration(A / "vo.wav") * FPS), [], 0
    for L in lines:
        n = len(L.split())
        segs.append({"line": L, "start": w[i]["start"], "end": w[i + n - 1]["end"]})
        i += n
    for j, s in enumerate(segs):
        s["start_frame"] = 0 if j == 0 else round(s["start"] * FPS)
        s["end_frame"] = round(segs[j + 1]["start"] * FPS) if j + 1 < len(segs) else total
        s["frames"] = s["end_frame"] - s["start_frame"]
    (A / "segments.json").write_text(json.dumps(segs, indent=1))
    print("vo.wav", round(duration(A / "vo.wav"), 2), "s,", total, "frames; pauses cut:", len(cuts))
    for s in segs:
        print(s["start_frame"], s["end_frame"], s["line"][:50])


def cmd_stt(f):
    b = uuid.uuid4().hex
    parts = [f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
             for k, v in {"model_id": "scribe_v1", "language_code": "en", "timestamps_granularity": "word"}.items()]
    parts.append(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode()
                 + Path(f).read_bytes() + b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    r = call("/v1/speech-to-text", b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={b}"})
    if "error" in r:
        sys.exit(str(r))
    Path(f + ".words.json").write_text(json.dumps(r, indent=1))
    print(r["text"])


def cmd_sfx():
    out = HERE / "audio" / "sfx"
    out.mkdir(parents=True, exist_ok=True)
    for name, (prompt, dur) in SFX_PROMPTS.items():
        r = call("/v1/sound-generation", {"text": prompt, "duration_seconds": dur, "prompt_influence": 0.5}, raw=True)
        if isinstance(r, dict):
            print(name, r)
            continue
        (out / f"{name}.mp3").write_bytes(r)
        print(name, len(r), "bytes")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"voices": lambda: cmd_voices(), "audition": lambda: cmd_audition(a[1], a[2:]),
     "tts": lambda: cmd_tts(a[1], float(a[2]) if len(a) > 2 else 1.0), "tighten": lambda: cmd_tighten(),
     "stt": lambda: cmd_stt(a[1]), "sfx": lambda: cmd_sfx()}[a[0]]()
