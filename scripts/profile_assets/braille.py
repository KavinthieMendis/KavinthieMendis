"""Turn a cut-out portrait into a braille dot grid and draw it as SVG paths."""
from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple, Union

import numpy as np
from PIL import Image, ImageFilter

from .svg import num

CELL_W = 7.0   # one braille character cell, in px
CELL_H = 14.0
DOT_X = (2.0, 5.0)                # dot column offsets inside a cell
DOT_Y = (2.0, 5.0, 8.0, 11.0)     # dot row offsets inside a cell
DOT_SIZE = 2.2                    # stroke width of a round-capped zero-length line = dot diameter


def _fit(img: Image.Image, width: int, height: int) -> Image.Image:
    """Scale img to fit inside width x height, centred horizontally, anchored to the bottom."""
    scale = min(width / img.width, height / img.height)
    w, h = max(1, round(img.width * scale)), max(1, round(img.height * scale))
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.paste(img.resize((w, h), Image.LANCZOS), ((width - w) // 2, height - h))
    return canvas


def _dither(values: np.ndarray) -> np.ndarray:
    """Floyd-Steinberg dither a 0..1 float array to booleans."""
    a = values.astype(float).copy()
    rows, cols = a.shape
    out = np.zeros_like(a, dtype=bool)
    for y in range(rows):
        for x in range(cols):
            old = a[y, x]
            new = 1.0 if old >= 0.5 else 0.0
            out[y, x] = new == 1.0
            err = old - new
            if x + 1 < cols:
                a[y, x + 1] += err * 7 / 16
            if y + 1 < rows:
                if x > 0:
                    a[y + 1, x - 1] += err * 3 / 16
                a[y + 1, x] += err * 5 / 16
                if x + 1 < cols:
                    a[y + 1, x + 1] += err * 1 / 16
    return out


def _load_fitted(image_path: Union[Path, Image.Image], cols: int, rows: int) -> Optional[Image.Image]:
    """Crop to the opaque bounding box and fit into the dot grid size (None if fully transparent)."""
    img = image_path.convert("RGBA") if isinstance(image_path, Image.Image) else Image.open(image_path).convert("RGBA")
    bbox = img.getchannel("A").getbbox()
    if bbox is None:
        return None
    return _fit(img.crop(bbox), cols * 2, rows * 4)


def topmost(image_path: Path, cols: int, rows: int) -> Tuple[int, int]:
    """Dot-grid (x, y) of the top-most opaque pixel, its middle column on ties: where a raised fist ends."""
    img = _load_fitted(image_path, cols, rows)
    if img is None:
        return (0, 0)
    solid = np.asarray(img.getchannel("A")) > 127
    ys, xs = np.nonzero(solid)
    if ys.size == 0:
        return (0, 0)
    y = int(ys.min())
    row = xs[ys == y]
    return (int(row[len(row) // 2]), y)


def dot_grid(image_path: Union[Path, Image.Image], cols: int, rows: int, *, invert: bool, gamma: float = 1.0,
             outline: bool = False) -> np.ndarray:
    """Return a bool array of shape (rows*4, cols*2); True = draw a dot.

    invert=False: dots mark light areas (for dark backgrounds).
    invert=True:  dots mark dark areas (for light backgrounds).
    Transparent pixels never get dots. outline=True also dots the silhouette edge, so dark
    hair stays visible when dots mark light areas.
    """
    img = _load_fitted(image_path, cols, rows)
    if img is None:
        return np.zeros((rows * 4, cols * 2), dtype=bool)
    alpha = np.asarray(img.getchannel("A")).astype(float) / 255.0
    gray = img.convert("L").filter(ImageFilter.UnsharpMask(radius=2, percent=160, threshold=0))
    lum = np.asarray(gray).astype(float) / 255.0
    subject = alpha > 0.5
    lo, hi = np.percentile(lum[subject], [2, 98]) if subject.any() else (0.0, 1.0)
    lum = np.clip((lum - lo) / max(hi - lo, 1e-6), 0.0, 1.0)
    value = (1.0 - lum) if invert else lum
    value = np.power(value, gamma) * alpha
    dots = _dither(value)
    if outline:
        solid = alpha > 0.5
        # outside the canvas counts as background on top/left/right; the bottom edge is a crop
        # line through the shoulders, so it counts as subject (no outline drawn along it)
        padded = np.pad(solid, 1, constant_values=False)
        padded[-1, :] = padded[-2, :]
        inner = (padded[:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, :-2] & padded[1:-1, 2:])
        dots |= solid & ~inner
    return dots


def dot_rows(grid: np.ndarray, x0: float, y0: float) -> List[str]:
    """One SVG path 'd' string per braille text row (4 dot rows). Empty rows give ''."""
    out = []
    for cell_row in range(grid.shape[0] // 4):
        parts = []
        for dy in range(4):
            y = y0 + cell_row * CELL_H + DOT_Y[dy]
            for gx in np.flatnonzero(grid[cell_row * 4 + dy]):
                x = x0 + (gx // 2) * CELL_W + DOT_X[gx % 2]
                parts.append(f"M{num(x)} {num(y)}h0")
        out.append("".join(parts))
    return out


INK, GOLD, RED = 0, 1, 2


def dot_classes(image_path: Path, cols: int, rows: int) -> np.ndarray:
    """Colour class per dot: RED for the cape, GOLD for hair, boots and belt, INK (cream) otherwise."""
    img = _load_fitted(image_path, cols, rows)
    if img is None:
        return np.zeros((rows * 4, cols * 2), dtype=np.uint8)
    hsv = np.asarray(img.convert("RGB").convert("HSV")).astype(float)
    h, s = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255
    out = np.full(h.shape, INK, dtype=np.uint8)
    # the transformation glow pushes the cape towards orange: anything that red-orange and saturated is cape
    out[(s > 0.38) & (h >= 31) & (h < 60)] = GOLD
    out[(s > 0.6) & ((h < 31) | (h >= 340))] = RED
    return out
