"""Turn the profile photo into ASCII frames of a bust that turns 360 degrees.

The photo is a single front view, so the bust is modelled as a stack of
horizontal slices. Each slice is a circle whose width comes from the photo's
silhouette. The photo is wrapped on the front half of every circle and a hair /
sweater texture on the back half, then the stack is rotated around a vertical
axis and sampled back into characters.

Run once (or whenever the photo changes):
    python scripts/portrait.py data/avatar.jpg data/portrait.json [preview.png]
"""
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROWS, COLS = 27, 48          # character grid
CROP = (30, 40, 450, 432)    # x0, y0, x1, y1 in the 460x460 avatar
FRAMES = 36                  # 10 degrees per frame
AXIS_X = 228                 # vertical rotation axis (centre of the neck)
NECK_Y = 330                 # rows above this are head (hair on the back)
FONT_CANDIDATES = ["consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc"]
CHARSET = " .'`,:;!|ijl1tfJjkmwpgqH%NM@#"


def load_font(size=20):
    for name in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def ramp_by_ink(font):
    """Sort the charset by how much ink each glyph really puts on screen."""
    scores = []
    for ch in dict.fromkeys(CHARSET):
        img = Image.new("L", (24, 32), 0)
        ImageDraw.Draw(img).text((2, 2), ch, fill=255, font=font)
        scores.append((np.asarray(img).mean(), ch))
    scores.sort()
    lo, hi = scores[0][0], scores[-1][0]
    return [((s - lo) / (hi - lo), c) for s, c in scores]


def silhouette(rgb):
    """Per-row (left, right) extent of the person: dark (hair/sweater) or saturated (skin)."""
    mx, mn = rgb.max(2), rgb.min(2)
    sat = (mx - mn) / (mx + 1e-6)
    mask = (mx < 0.36) | (sat > 0.26)
    mask[:, :60] &= np.arange(mask.shape[0])[:, None] > 380   # ignore walls on the left
    mask[:, 420:] &= np.arange(mask.shape[0])[:, None] > 380  # and the sign on the right
    m = Image.fromarray((mask * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MedianFilter(7))
    mask = np.asarray(m) > 127
    h = mask.shape[0]
    ext = np.full((h, 2), np.nan)
    for y in range(h):
        xs = np.nonzero(mask[y])[0]
        if len(xs) > 6:
            ext[y] = xs.min(), xs.max()
    # smooth the outline so the slices do not jitter
    for k in range(2):
        col = ext[:, k]
        good = ~np.isnan(col)
        sm = np.convolve(np.where(good, col, 0), np.ones(9), "same") / np.maximum(
            np.convolve(good.astype(float), np.ones(9), "same"), 1e-6)
        ext[:, k] = np.where(good, sm, np.nan)
    return ext


def render_frames(path):
    img = Image.open(path).convert("RGB")
    rgb = np.asarray(img).astype(float) / 255
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    # local contrast + edges so eyes, nose and mouth survive at 48 columns
    blur = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))) / 255
    detail = np.clip(lum + 0.9 * (lum - blur), 0, 1)
    ext = silhouette(rgb)

    x0, y0, x1, y1 = CROP
    cell_w, cell_h = (x1 - x0) / COLS, (y1 - y0) / ROWS
    sub = [(-1 / 3, -1 / 3), (1 / 3, -1 / 3), (0, 0), (-1 / 3, 1 / 3), (1 / 3, 1 / 3)]
    frames = []
    for f in range(FRAMES):
        theta = 2 * math.pi * f / FRAMES
        grid = np.full((ROWS, COLS), np.nan)
        for r in range(ROWS):
            for c in range(COLS):
                acc, n = 0.0, 0
                for dx, dy in sub:
                    sy = int(np.clip(y0 + (r + 0.5 + dy) * cell_h, 0, 459))
                    sx = x0 + (c + 0.5 + dx) * cell_w
                    L, R = ext[sy]
                    if np.isnan(L):
                        continue
                    cx, rr = (L + R) / 2, (R - L) / 2
                    centre = AXIS_X + (cx - AXIS_X) * math.cos(theta)
                    u = (sx - centre) / rr
                    if abs(u) > 1:
                        continue
                    view = math.asin(u)
                    lon = (view - theta + math.pi) % (2 * math.pi) - math.pi
                    shade = 0.55 + 0.45 * math.cos(view)
                    if abs(lon) <= math.pi / 2:
                        px = int(np.clip(cx + rr * math.sin(lon), 0, 459))
                        v = detail[sy, px]
                    else:  # back half: reuse real hair / sweater texture from the photo
                        back = math.sin(lon - math.copysign(math.pi, lon))
                        if sy < NECK_Y:   # tile a patch of real hair (x 140-320, y 70-125)
                            px = int(230 + back * 88)
                            ty = 70 + int(sy - 40) % 55
                        else:             # tile the sweater
                            px = int(np.clip(cx + rr * back * 0.9, 0, 459))
                            ty = 400 + int(sy - NECK_Y) % 50
                        v = 0.05 + 0.35 * detail[ty, px]   # mostly dark, keeps a little strand texture
                    acc += v * shade
                    n += 1
                if n >= 2:
                    grid[r, c] = acc / n
        frames.append(grid)
    return frames


def to_ascii(frames, ramp, invert):
    allv = np.concatenate([g[~np.isnan(g)] for g in frames])
    lo, hi = np.percentile(allv, 2), np.percentile(allv, 98)
    levels = np.array([s for s, _ in ramp])
    chars = [ch for _, ch in ramp]
    out = []
    for g in frames:
        lines = []
        for row in g:
            line = ""
            for v in row:
                if np.isnan(v):
                    line += " "
                    continue
                t = np.clip((v - lo) / (hi - lo), 0, 1)
                ink = 1 - t if invert else t
                ink = 0.06 + 0.94 * ink ** 1.25          # keep the silhouette readable
                line += chars[int(np.abs(levels - ink).argmin())]
            lines.append(line.rstrip())
        out.append(lines)
    return out


def preview(frames, out_png, font):
    picks = [0, 4, 9, 14, 18, 27]
    cw, ch = 11, 21
    W = COLS * cw + 20
    H = ROWS * ch + 20
    sheet = Image.new("RGB", (W * len(picks), H * 2), "white")
    d = ImageDraw.Draw(sheet)
    for mi, (mode, bg, fg) in enumerate([("dark", "#0d1117", "#c9d1d9"), ("light", "#ffffff", "#24292f")]):
        for i, p in enumerate(picks):
            d.rectangle([i * W, mi * H, (i + 1) * W, (mi + 1) * H], fill=bg)
            for r, line in enumerate(frames[p]):
                d.text((i * W + 10, mi * H + 10 + r * ch), line, fill=fg, font=font)
    sheet.save(out_png)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    font = load_font(20)
    ramp = ramp_by_ink(font)
    grids = render_frames(src)
    data = {
        "rows": ROWS,
        "cols": COLS,
        # dark areas (hair, sweater, eyes) get dense glyphs in both themes,
        # the same convention as classic neofetch-style portraits
        "frames": to_ascii(grids, ramp, invert=True),
    }
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)
    if len(sys.argv) > 3:
        preview(data["frames"], sys.argv[3], load_font(18))


if __name__ == "__main__":
    main()
