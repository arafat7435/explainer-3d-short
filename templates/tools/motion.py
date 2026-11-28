"""Per-frame screen-space camera motion (shift, zoom, roll), sharpness and colour.

usage: python -I motion.py video.mp4 out.csv
"""
import subprocess
import sys

import numpy as np

W, H = 216, 384
video, out = sys.argv[1], sys.argv[2]


def read(pix, channels, w, h):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={w}:{h}:flags=area",
         "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", pix, "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, channels)


def down(im):
    h, w = (im.shape[0] // 2) * 2, (im.shape[1] // 2) * 2
    im = im[:h, :w]
    return (im[0::2, 0::2] + im[1::2, 0::2] + im[0::2, 1::2] + im[1::2, 1::2]) / 4


def blur(im):
    im = (np.roll(im, 1, 0) + 2 * im + np.roll(im, -1, 0)) / 4
    return (np.roll(im, 1, 1) + 2 * im + np.roll(im, -1, 1)) / 4


def sample(im, x, y):
    h, w = im.shape
    x0 = np.clip(np.floor(x).astype(int), 0, w - 2)
    y0 = np.clip(np.floor(y).astype(int), 0, h - 2)
    fx, fy = np.clip(x - x0, 0, 1), np.clip(y - y0, 0, 1)
    return ((im[y0, x0] * (1 - fx) + im[y0, x0 + 1] * fx) * (1 - fy)
            + (im[y0 + 1, x0] * (1 - fx) + im[y0 + 1, x0 + 1] * fx) * fy)


def warp(p, xs, ys, cx, cy):
    tx, ty, ls, th = p
    s = np.exp(ls)
    c, sn = s * np.cos(th), s * np.sin(th)
    dx, dy = xs - cx, ys - cy
    return c * dx - sn * dy + cx + tx, sn * dx + c * dy + cy + ty


def solve(a, b, p, iters):
    """Find p so that b(warp(p, x)) == a(x). a is the earlier frame."""
    h, w = a.shape
    cx, cy = (w - 1) / 2, (h - 1) / 2
    ys, xs = np.mgrid[2:h - 2, 2:w - 2].astype(float)
    ref = a[2:h - 2, 2:w - 2]
    gy, gx = np.gradient(b)
    for _ in range(iters):
        wx, wy = warp(p, xs, ys, cx, cy)
        inside = (wx > 1) & (wx < w - 2) & (wy > 1) & (wy < h - 2)
        cur = sample(b, wx, wy)
        r = cur - ref
        r = r - np.median(r[inside]) if inside.any() else r
        ix, iy = sample(gx, wx, wy), sample(gy, wx, wy)
        rx, ry = wx - cx - p[0], wy - cy - p[1]
        J = np.stack([ix, iy, ix * rx + iy * ry, -ix * ry + iy * rx], -1)[inside]
        r = r[inside]
        if len(r) < 50:
            break
        k = max(1.4826 * np.median(np.abs(r)), 2.0)
        wt = np.clip(1 - (r / (3.5 * k)) ** 2, 0, 1) ** 2  # Tukey: ignores movers
        A = (J * wt[:, None]).T @ J
        g = (J * wt[:, None]).T @ r
        A[np.diag_indices(4)] *= 1.001
        A[np.diag_indices(4)] += 1e-6
        d = -np.linalg.solve(A, g)
        d[:2] = np.clip(d[:2], -3, 3)
        d[2:] = np.clip(d[2:], -0.04, 0.04)
        p = p + d
        if np.abs(d[:2]).max() < 0.01 and np.abs(d[2:]).max() < 0.0002:
            break
    wx, wy = warp(p, xs, ys, cx, cy)
    inside = (wx > 1) & (wx < w - 2) & (wy > 1) & (wy < h - 2)
    r = sample(b, wx, wy) - ref
    res = float(np.median(np.abs(r[inside] - np.median(r[inside])))) if inside.sum() > 50 else 999.0
    return p, res


gray = read("gray", 1, W, H)[..., 0].astype(float)
rgb = read("rgb24", 3, 54, 96).astype(float)
pyr = []
for g in gray:
    lv = [blur(g)]
    for _ in range(3):
        lv.append(blur(down(lv[-1])))
    pyr.append(lv)

rows = []
prev_p = np.zeros(4)
for i, g in enumerate(gray):
    lap = (np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1) - 4 * g)[1:-1, 1:-1]
    sharp = float(lap.var())
    c = rgb[i].reshape(-1, 3)
    mx, mn = c.max(1), c.min(1)
    sat = float(np.mean((mx - mn) / np.maximum(mx, 1)))
    luma = float(g.mean())
    mr, mg, mb = c.mean(0)
    if i == 0:
        rows.append((i, 0, 0, 1, 0, 0, 0, sharp, luma, sat, mr, mg, mb))
        continue
    best = None
    for init in (np.zeros(4), prev_p):
        p = init.copy()
        p[:2] = p[:2] / 8
        for level in (3, 2, 1, 0):
            if level != 3:
                p[:2] *= 2
            p, res = solve(pyr[i - 1][level], pyr[i][level], p, 14 if level else 10)
        if best is None or res < best[1]:
            best = (p, res)
    p, res = best
    prev_p = p if res < 14 else np.zeros(4)
    diff = float(np.mean(np.abs(g - gray[i - 1])))
    # shift as % of frame width/height, zoom as factor per frame, roll in degrees
    rows.append((i, 100 * p[0] / W, 100 * p[1] / H, np.exp(p[2]), np.degrees(p[3]), res, diff,
                 sharp, luma, sat, mr, mg, mb))

with open(out, "w") as f:
    f.write("frame,dx_pct,dy_pct,zoom,roll_deg,residual,diff,sharp,luma,sat,r,g,b\n")
    for r in rows:
        f.write(",".join([str(r[0])] + [f"{v:.4f}" for v in r[1:]]) + "\n")
print(out, len(rows), "frames")
