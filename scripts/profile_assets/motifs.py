"""Original motifs shared by the cards: sparkles, a five-point star, crystals, wings, sword forms.

Everything here is drawn from simple geometry: no traced show art.
"""
from __future__ import annotations

import math
from typing import Iterator, List, Tuple

from .svg import num


def lcg(seed: int) -> Iterator[float]:
    """Deterministic 0..1 stream, so every build writes the same bytes."""
    state = seed & 0x7FFFFFFF
    while True:
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        yield state / 0x7FFFFFFF


def dots(points: List[Tuple[float, float]]) -> str:
    """Path data for round dots: one zero-length segment per point (needs stroke-linecap=round)."""
    return "".join(f"M{num(x)} {num(y)}h0" for x, y in points)


def dotted_line(x1: float, y1: float, x2: float, y2: float, step: float) -> List[Tuple[float, float]]:
    n = max(1, int(math.hypot(x2 - x1, y2 - y1) // step))
    return [(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n) for i in range(n + 1)]


def sparkle_path(cx: float, cy: float, r: float) -> str:
    """Four-point twinkle: two thin diamonds crossed."""
    w = r * 0.28
    return (f"M{num(cx)} {num(cy - r)}L{num(cx + w)} {num(cy - w)}L{num(cx + r)} {num(cy)}"
            f"L{num(cx + w)} {num(cy + w)}L{num(cx)} {num(cy + r)}L{num(cx - w)} {num(cy + w)}"
            f"L{num(cx - r)} {num(cy)}L{num(cx - w)} {num(cy - w)}Z")


def sparkles(x0: float, y0: float, x1: float, y1: float, count: int, seed: int, colour: str,
             cls: str = "tw", avoid: Tuple[float, float, float, float] = (0, 0, 0, 0)) -> str:
    """Scattered sparkles and dot stars; every third one twinkles (class cls). None land inside avoid (x0, y0, x1, y1)."""
    rnd = lcg(seed)
    out: List[str] = []
    for i in range(count):
        x, y = x0 + next(rnd) * (x1 - x0), y0 + next(rnd) * (y1 - y0)
        size = 0.6 + next(rnd) * 1.2
        op = num(0.35 + next(rnd) * 0.55)
        if avoid[0] <= x <= avoid[2] and avoid[1] <= y <= avoid[3]:
            continue
        attr = f' class="{cls}" style="animation-delay:{num(i * 0.37 % 3)}s"' if i % 3 == 0 else ""
        if i % 4 == 0:
            out.append(f'<path{attr} d="{sparkle_path(x, y, size * 3.2)}" fill="{colour}" fill-opacity="{op}"/>')
        else:
            out.append(f'<circle{attr} cx="{num(x)}" cy="{num(y)}" r="{num(size)}" fill="{colour}" '
                       f'fill-opacity="{op}"/>')
    return "".join(out)


def star5(cx: float, cy: float, r: float) -> str:
    """Path data for a five-point star, point up."""
    pts = []
    for k in range(10):
        rad = r if k % 2 == 0 else r * 0.42
        a = math.radians(-90 + k * 36)
        pts.append(f"{num(cx + rad * math.cos(a))} {num(cy + rad * math.sin(a))}")
    return "M" + "L".join(pts) + "Z"


def crystal(cx: float, base: float, w: float, h: float) -> Tuple[str, str]:
    """A faceted crystal spire standing on y=base: (outline path, facet path)."""
    half = w / 2
    shoulder = base - h + w * 0.9
    tip = base - h
    outline = (f"M{num(cx - half)} {num(base)}L{num(cx - half)} {num(shoulder)}L{num(cx)} {num(tip)}"
               f"L{num(cx + half)} {num(shoulder)}L{num(cx + half)} {num(base)}Z")
    facets = (f"M{num(cx)} {num(tip)}L{num(cx - half * 0.25)} {num(shoulder + 6)}L{num(cx - half * 0.25)} {num(base)}"
              f"M{num(cx - half * 0.25)} {num(shoulder + 6)}L{num(cx + half)} {num(shoulder)}")
    return outline, facets


def wings(cx: float, cy: float, size: float, fill: str) -> str:
    """An original pair of simple feathered wings, size px wide, centred on (cx, cy)."""
    s = size / 2
    feathers = []
    for k, (reach, drop) in enumerate(((1.0, -.55), (.86, -.2), (.7, .12), (.52, .38))):
        feathers.append(f"M{num(-.08 * s)} {num(-.1 * s + k * .06 * s)}Q{num(-reach * .55 * s)} {num((drop - .25) * s)} "
                        f"{num(-reach * s)} {num(drop * s)}Q{num(-reach * .5 * s)} {num((drop + .22) * s)} "
                        f"{num(-.08 * s)} {num(.12 * s + k * .06 * s)}Z")
    left = "".join(feathers)
    return (f'<g id="wings" transform="translate({num(cx)} {num(cy)})" fill="{fill}">'
            f'<path d="{left}"/><path d="{left}" transform="scale(-1 1)"/>'
            f'<circle r="{num(s * .12)}"/></g>')


# Sword of Protection forms, each an original line icon in a 40 x 40 box centred on (0, 0).
FORMS = {
    "shield": "M0-17L14-11V1C14 9 7 15 0 18C-7 15-14 9-14 1V-11ZM0-10V11M-8-2H8",
    "rope": ("M-14 14C-8 6 6 10 8 2C10-6-4-8-2-14M-2-14L4-18M-2-14L-7-18M-2-14V-19"
             "M-14 14m-3 0a3 3 0 1 0 6 0a3 3 0 1 0-6 0"),
    "helmet": "M-15 8C-15-8-8-16 0-16C8-16 15-8 15 8H6V0H-6V8ZM0-16V-21M-15 8H15",
    "boomerang": "M-16 10L-2-14C0-17 4-17 5-14L2-10L-8 10C-10 13-14 13-16 10ZM2-10L16 2C18 4 17 8 13 8L-2-2",
    "parachute": ("M-17-2C-17-14-8-19 0-19C8-19 17-14 17-2C12-6 6-6 0-2C-6-6-12-6-17-2Z"
                  "M-17-2L-3 13M17-2L3 13M0-2V13M-4 13H4V19H-4Z"),
}


def form_icon(kind: str, cx: float, cy: float, scale: float, stroke: str) -> str:
    if kind not in FORMS:
        raise ValueError(f"unknown sword form: {kind}")
    return (f'<path transform="translate({num(cx)} {num(cy)}) scale({num(scale)})" d="{FORMS[kind]}" '
            f'fill="none" stroke="{stroke}" stroke-width="{num(2.2 / scale)}" stroke-linejoin="round" '
            f'stroke-linecap="round"/>')
