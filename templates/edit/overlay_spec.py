"""Builds overlay.json: caption cards from Liam's word timings + the on-screen speed / height readouts."""
import os
import json, re

ROOT = os.environ.get("SHORT_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS, END = 30, 954
words = json.load(open(f"{ROOT}/audio/words_liam.json"))
data = json.load(open(f"{ROOT}/build/overlay_data.json"))

# ---- caption cards: hand-grouped into natural 1-3 word phrases (word index ranges), numbers as digits
GROUPS = [(0, 2), (3, 4), (5, 7), (8, 10), (11, 13), (14, 15), (16, 17), (18, 19), (20, 21), (22, 24), (25, 27), (28, 29),
          (30, 31), (32, 33), (34, 35), (36, 37), (38, 40), (41, 43, "around 200"), (44, 46), (47, 49), (50, 51), (52, 53),
          (54, 56), (57, 59), (60, 61), (62, 63), (64, 65), (66, 68, "about 50 feet"), (69, 70), (71, 73, "at roughly 25"),
          (74, 76), (77, 79), (80, 81), (82, 83), (84, 86), (87, 88), (89, 90), (91, 93), (94, 96), (97, 98), (99, 100),
          (101, 102), (103, 104), (105, 106), (107, 108)]
assert sum(g[1] - g[0] + 1 for g in GROUPS) == len(words) and all(GROUPS[i][1] + 1 == GROUPS[i + 1][0] for i in range(len(GROUPS) - 1))
spec = {"captions": [], "readouts": []}
for k, g in enumerate(GROUPS):
    c = words[g[0]:g[1] + 1]
    start = round(c[0]["start"] * FPS)
    end = round(words[GROUPS[k + 1][0]]["start"] * FPS) if k + 1 < len(GROUPS) else round(c[-1]["end"] * FPS) + 2
    text = g[2] if len(g) > 2 else " ".join(x["text"] for x in c)
    text = text.rstrip(",.")
    spec["captions"].append({"text": text, "start": max(0, start - 1), "end": end - 1})

# client note: no on-screen text besides captions (objects get an outline highlight in 3D instead)
spec["readouts"] = []
spec["speed"] = []
spec["end"] = END
json.dump(spec, open(f"{ROOT}/build/overlay.json", "w"), indent=1)
for c in spec["captions"]:
    print(c["start"], c["end"], c["text"])
print(len(spec["captions"]), "cards")
