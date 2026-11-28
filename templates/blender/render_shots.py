"""Background render. Usage:
  Blender -b penny.blend --python build/render_shots.py -- frames <out_dir> <f1> <f2> ...    (stills, each with its own shot)
  Blender -b penny.blend --python build/render_shots.py -- shot <S1A|...> <out_dir> [step]     (whole shot incl. handles)
"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots as S
import animate as A

argv = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.image_settings.color_depth = '8'
sc.render.use_persistent_data = True


def shot_of(f):
    for s, (a, b) in A.SHOTS.items():
        if a <= f < b:
            return s
    return "S5"


def render(f, path):
    sc.frame_set(f)
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {path} {time.time() - t:.1f}s", flush=True)


if argv[0] == "frames":
    out = argv[1]
    os.makedirs(out, exist_ok=True)
    for f in map(int, argv[2:]):
        S.use(shot_of(f))
        render(f, os.path.join(out, f"f{f:04d}.png"))
elif argv[0] == "shot":
    s, out = argv[1], argv[2]
    step = int(argv[3]) if len(argv) > 3 else 1
    os.makedirs(out, exist_ok=True)
    S.use(s)
    a, b = A.rng_f(s)
    for f in range(a, b + 1, step):
        p = os.path.join(out, f"{f:04d}.png")
        if os.path.exists(p):
            continue
        render(f, p)
