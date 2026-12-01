"""Original motifs shared by the cards: stars, a generated moon, footprints, map banners, wax seals.

Everything here is simple geometry or generated in code: no traced film, book or fan art.
"""
from __future__ import annotations

import math
from typing import Iterator, List, Tuple

import numpy as np
from PIL import Image

from .svg import esc, num

Point = Tuple[float, float]


def lcg(seed: int) -> Iterator[float]:
    """Deterministic 0..1 stream, so every build writes the same bytes."""
    state = seed & 0x7FFFFFFF
    while True:
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        yield state / 0x7FFFFFFF


def dots(points: List[Point]) -> str:
    """Path data for round dots: one zero-length segment per point (needs stroke-linecap=round)."""
    return "".join(f"M{num(x)} {num(y)}h0" for x, y in points)


def sparkle_path(cx: float, cy: float, r: float) -> str:
    """Four-point twinkle: two thin diamonds crossed."""
    w = r * 0.28
    return (f"M{num(cx)} {num(cy - r)}L{num(cx + w)} {num(cy - w)}L{num(cx + r)} {num(cy)}"
            f"L{num(cx + w)} {num(cy + w)}L{num(cx)} {num(cy + r)}L{num(cx - w)} {num(cy + w)}"
            f"L{num(cx - r)} {num(cy)}L{num(cx - w)} {num(cy - w)}Z")


def stars(x0: float, y0: float, x1: float, y1: float, count: int, seed: int, colour: str,
          cls: str = "tw", avoid: Tuple[float, float, float, float] = (0, 0, 0, 0)) -> str:
    """Scattered dot stars and a few twinkles; every third one twinkles (class cls). None inside avoid."""
    rnd = lcg(seed)
    out: List[str] = []
    for i in range(count):
        x, y = x0 + next(rnd) * (x1 - x0), y0 + next(rnd) * (y1 - y0)
        size = 0.5 + next(rnd) * 1.1
        op = num(0.3 + next(rnd) * 0.6)
        if avoid[0] <= x <= avoid[2] and avoid[1] <= y <= avoid[3]:
            continue
        attr = f' class="{cls}" style="animation-delay:{num(i * 0.37 % 3)}s"' if i % 3 == 0 else ""
        if i % 5 == 0:
            out.append(f'<path{attr} d="{sparkle_path(x, y, size * 3)}" fill="{colour}" fill-opacity="{op}"/>')
        else:
            out.append(f'<circle{attr} cx="{num(x)}" cy="{num(y)}" r="{num(size)}" fill="{colour}" '
                       f'fill-opacity="{op}"/>')
    return "".join(out)


def moon_image(size: int) -> Image.Image:
    """A full moon generated in code: a lit disc with darker seas, a few bright craters, soft limb."""
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    c = (size - 1) / 2
    r = size / 2 - 0.5
    nx, ny = (xx - c) / r, (yy - c) / r
    d2 = nx ** 2 + ny ** 2
    disc = d2 <= 1.0
    lum = 0.9 - 0.18 * d2                                  # limb darkening
    # dark seas: soft blobs at fixed places (x, y, radius, depth), unit-disc coordinates
    for bx, by, br, depth in ((-.28, -.3, .32, .34), (.1, -.42, .22, .3), (.3, -.08, .26, .32),
                              (-.4, .12, .26, .26), (.05, .1, .18, .22), (.42, .3, .16, .2), (-.12, .42, .14, .16)):
        lum -= depth * np.exp(-((nx - bx) ** 2 + (ny - by) ** 2) / (2 * (br / 1.6) ** 2))
    # bright craters with a darker rim
    for cx, cy, cr in ((-.18, .62, .1), (.55, -.5, .07), (-.62, -.12, .06), (.22, .55, .05)):
        dist = np.sqrt((nx - cx) ** 2 + (ny - cy) ** 2)
        lum += 0.25 * np.exp(-(dist / cr) ** 2) - 0.12 * np.exp(-((dist - cr) / (cr * .35)) ** 2)
    lum = np.clip(lum, 0, 1)
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = (lum * 255).astype(np.uint8)
    rgba[..., 3] = np.where(disc, 255, 0)
    return Image.fromarray(rgba)


# ---- footprints: one print centred on (0, 0), toes pointing up (-y), about 12 px long --------------

def _ell(cx: float, cy: float, rx: float, ry: float) -> str:
    return (f"M{num(cx - rx)} {num(cy)}a{num(rx)} {num(ry)} 0 1 0 {num(2 * rx)} 0"
            f"a{num(rx)} {num(ry)} 0 1 0 {num(-2 * rx)} 0Z")


PRINTS = {
    # wolf: long oval toes, the middle two ahead, a triangular pad
    "wolf": (_ell(-3.4, -3.2, 1.3, 1.9) + _ell(-1.1, -5.6, 1.3, 2) + _ell(1.1, -5.6, 1.3, 2)
             + _ell(3.4, -3.2, 1.3, 1.9) + "M-3.6 2.6Q0-1.6 3.6 2.6Q3.2 5 0 5Q-3.2 5-3.6 2.6Z"),
    # big dog: rounder, wider toes, rounder pad
    "dog": (_ell(-4, -2.4, 1.8, 2) + _ell(-1.4, -5.4, 1.7, 2) + _ell(1.4, -5.4, 1.7, 2)
            + _ell(4, -2.4, 1.8, 2) + _ell(0, 2.6, 3.8, 3)),
    # stag: a cloven hoof, two curved halves
    "stag": ("M-.6-6Q-3.4-5-3.4 1Q-3.3 5-.6 5Z" "M.6-6Q3.4-5 3.4 1Q3.3 5 .6 5Z"),
    # rat: a tiny palm and five thin toes
    "rat": (_ell(0, 1, 1.5, 1.8) + "".join(_ell(1.9 * math.sin(a), 1 - 3 * math.cos(a), .45, .45)
                                          for a in (-1.2, -.6, 0, .6, 1.2))),
    # Kavinthie: a shoe sole and heel
    "shoe": _ell(0, -2.6, 2.4, 3.6) + _ell(0, 3.8, 2, 1.9),
}


def _bezier(p0: Point, p1: Point, p2: Point, t: float) -> Tuple[Point, float]:
    """Point and heading (radians) of a quadratic bezier at t."""
    x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
    y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
    dx = 2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
    dy = 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
    return (x, y), math.atan2(dy, dx)


def trail(kind: str, p0: Point, p1: Point, p2: Point, steps: int, scale: float, fill: str,
          delay0: float = 0.0, gait: float = 4.0) -> Tuple[str, Point]:
    """Footprints along a curve, alternating left and right; each has class 'step' and a staggered delay.

    Returns (svg, position of the last print)."""
    out = []
    last = p2
    for i in range(steps):
        (x, y), heading = _bezier(p0, p1, p2, (i + .5) / steps)
        side = gait * scale * (1 if i % 2 else -1)
        x += side * math.cos(heading + math.pi / 2)
        y += side * math.sin(heading + math.pi / 2)
        deg = math.degrees(heading) + 90          # prints point up at 0 degrees
        out.append(f'<path class="step" style="animation-delay:{num(delay0 + i * .22)}s" '
                   f'transform="translate({num(x)} {num(y)}) rotate({num(deg)}) scale({num(scale)})" '
                   f'd="{PRINTS[kind]}" fill="{fill}"/>')
        last = (x, y)
    return "".join(out), last


def banner(x: float, y: float, label: str, *, fill: str, ink: str, size: float = 11, anchor_left: bool = True) -> str:
    """A map-style name label: a little scroll with folded ends, text in italic serif."""
    w = len(label) * size * 0.52 + 16
    x0 = x if anchor_left else x - w
    h = size + 8
    return (f'<g class="banner"><path d="M{num(x0 - 6)} {num(y - h / 2 + 3)}h8v{num(h)}h-8l3-{num(h / 2)}Z'
            f'M{num(x0 + w + 6)} {num(y - h / 2 + 3)}h-8v{num(h)}h8l-3-{num(h / 2)}Z" fill="{ink}" fill-opacity=".55"/>'
            f'<rect x="{num(x0)}" y="{num(y - h / 2)}" width="{num(w)}" height="{num(h)}" fill="{fill}" '
            f'stroke="{ink}" stroke-width="1"/>'
            f'<text x="{num(x0 + w / 2)}" y="{num(y + size * .36)}" font-family="Georgia, \'Times New Roman\', serif" '
            f'font-style="italic" font-size="{num(size)}" text-anchor="middle" fill="{ink}">{esc(label)}</text></g>')


def seal(cx: float, cy: float, r: float, colour: str, letter: str, ink: str, cls: str = "seal") -> str:
    """A wax seal: scalloped disc, inner ring, one letter."""
    pts = []
    for k in range(48):
        a = 2 * math.pi * k / 48
        rr = r * (1 + .07 * math.sin(a * 12))
        pts.append(f"{num(cx + rr * math.cos(a))} {num(cy + rr * math.sin(a))}")
    return (f'<g class="{cls}"><path d="M{"L".join(pts)}Z" fill="{colour}"/>'
            f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r * .68)}" fill="none" stroke="{ink}" '
            f'stroke-opacity=".45" stroke-width="1.2"/>'
            f'<text x="{num(cx)}" y="{num(cy + r * .33)}" font-family="Georgia, \'Times New Roman\', serif" '
            f'font-size="{num(r * .95)}" font-weight="700" text-anchor="middle" fill="{ink}" fill-opacity=".6">'
            f'{esc(letter)}</text></g>')
