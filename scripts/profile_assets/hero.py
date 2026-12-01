"""'For the honor of Grayskull': She-Ra in braille dots raising the sword into a starburst over Etheria."""
from __future__ import annotations

import math
from typing import Dict, List, Tuple

import numpy as np

from .braille import CELL_H, CELL_W, DOT_SIZE, DOT_X, DOT_Y, GOLD, INK, RED, dot_rows
from .motifs import crystal, dots, lcg, sparkle_path, sparkles, star5
from .svg import document, num, text

WIDTH, HEIGHT = 860, 460
ROWS = 26           # braille rows of the figure (profile.yml must match)
X0 = 196            # left edge of the figure grid
FOOT = 10           # gap under the boots
BLADE = 46          # sword blade length above the fist
TITLE_BOX = (470.0, 32.0, 850.0, 196.0)   # keep sparkles off the text
RAY_ANGLES = (0, 45, 90, 135, 180, 225, 270, 315)
RAY_LONG, RAY_SHORT = 300.0, 180.0

STYLE = (
    ".a{opacity:0;animation:in .5s ease-out forwards}"
    ".ray{animation:pulse 2.6s ease-in-out infinite}"
    ".glow{transform-box:fill-box;transform-origin:center;animation:glow 2.6s ease-in-out infinite}"
    "#gem{animation:gem 1.6s ease-in-out infinite}"
    ".tw{animation:tw 3s ease-in-out infinite}"
    "@keyframes in{to{opacity:1}}"
    "@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}"
    "@keyframes glow{0%,100%{transform:scale(.85);opacity:.75}50%{transform:scale(1.1);opacity:1}}"
    "@keyframes gem{0%,100%{opacity:.7}50%{opacity:1}}"
    "@keyframes tw{50%{opacity:.15}}"
    "@media (prefers-reduced-motion:reduce){.a{animation:none;opacity:1}.ray,.glow,#gem,.tw{animation:none}}"
)


def _y0(rows: int = ROWS) -> float:
    return HEIGHT - FOOT - rows * CELL_H


def dot_xy(gx: int, gy: int, x0: float, y0: float) -> Tuple[float, float]:
    """Pixel centre of dot (gx, gy) in a braille grid drawn at (x0, y0)."""
    return x0 + (gx // 2) * CELL_W + DOT_X[gx % 2], y0 + (gy // 4) * CELL_H + DOT_Y[gy % 4]


def fist_point(tip: Tuple[int, int], rows: int = ROWS) -> Tuple[float, float]:
    """Pixel position of the raised fist, from braille.topmost()."""
    return dot_xy(tip[0], tip[1], X0, _y0(rows))


def burst_point(tip: Tuple[int, int], rows: int = ROWS) -> Tuple[float, float]:
    """Centre of the starburst: the tip of the sword blade, straight above the fist."""
    fx, fy = fist_point(tip, rows)
    return fx, fy - BLADE


def _rays(bx: float, by: float, theme) -> List[str]:
    """Eight dotted rays; the gap between dots grows outward, so each ray thins as it travels."""
    out = []
    for i, deg in enumerate(RAY_ANGLES):
        a = math.radians(deg)
        length = RAY_LONG if i % 2 == 0 else RAY_SHORT
        pts = []
        d = 16.0
        while d <= length:
            pts.append((bx + d * math.cos(a), by + d * math.sin(a)))
            d += 5.0 + 9.0 * d / length
        out.append(f'<path class="ray" style="animation-delay:{num(i * 0.18)}s" d="{dots(pts)}" '
                   f'stroke="{theme.gold}" stroke-width="2.8" stroke-linecap="round" fill="none"/>')
    return out


# crystal clusters along the bottom: (centre x, scale); small ones stay low behind She-Ra
CLUSTERS = ((34, .55), (112, .8), (215, .3), (300, .32), (395, .45), (482, .7), (575, .95), (662, .6),
            (748, 1.15), (834, .7))


def _cluster(cx: float, base: float, scale: float) -> List[Tuple[str, str, float, float]]:
    """A crystal cluster: a tall centre spire and leaning side spires. Returns (outline, facets, tip x, tip y)."""
    out = []
    for lean, w, h in ((-30, 14, 52), (30, 13, 46), (-14, 18, 80), (16, 17, 70), (0, 24, 112)):
        o, f = crystal(0, 0, w * scale, h * scale)
        rot = f"translate({num(cx)} {num(base)}) rotate({lean})"
        a = math.radians(lean)
        tip = (cx + h * scale * math.sin(a), base - h * scale * math.cos(a))
        out.append((f'<path transform="{rot}" d="{o}"/>', f'<path transform="{rot}" d="{f}"/>', *tip))
    return out


def _spires(theme) -> Tuple[str, Tuple[float, float]]:
    """An original crystal skyline; returns (svg, tip of the tallest spire of the 3rd cluster from the right)."""
    outlines, facets, tips = [], [], []
    base = HEIGHT + 4
    for cx, scale in CLUSTERS:
        spires = _cluster(cx, base, scale)
        outlines += [o for o, _, _, _ in spires]
        facets += [f for _, f, _, _ in spires]
        tips.append(spires[-1][2:])
    svg = (f'<g id="spires"><g fill="{theme.twilight}" fill-opacity=".5" stroke="{theme.crystal}" '
           f'stroke-opacity=".6" stroke-width="1.6" stroke-dasharray="1 4" stroke-linecap="round" '
           f'stroke-linejoin="round">{"".join(outlines)}</g>'
           f'<g fill="none" stroke="{theme.crystal}" stroke-opacity=".28" stroke-width="1">{"".join(facets)}</g></g>')
    return svg, tips[-3]


def render_hero(card: Dict, grid: np.ndarray, classes: np.ndarray, tip: Tuple[int, int], theme) -> str:
    """card = {title, kicker, role, caption: [line, line]}; grid/classes from braille; tip from topmost()."""
    rows = grid.shape[0] // 4
    y0 = _y0(rows)
    fx, fy = fist_point(tip, rows)
    bx, by = burst_point(tip, rows)
    parts: List[str] = [
        '<defs><radialGradient id="burst"><stop offset="0" stop-color="#fffbe8"/>'
        f'<stop offset=".25" stop-color="#fde2aa" stop-opacity=".9"/><stop offset=".6" stop-color="{theme.gold}" '
        f'stop-opacity=".28"/><stop offset="1" stop-color="{theme.gold}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{theme.bg}"/>'
        f'<stop offset="1" stop-color="#2b1a45"/></linearGradient></defs>',
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14" fill="url(#sky)" '
        f'stroke="{theme.gold}" stroke-opacity=".55"/>',
        f'<clipPath id="card"><rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14"/></clipPath>',
        '<g clip-path="url(#card)">',
        sparkles(16, 12, WIDTH - 16, 300, 46, 7, theme.ink, avoid=TITLE_BOX),
        sparkles(380, 180, WIDTH - 20, 360, 10, 23, theme.crystal),
    ]

    # two small moons over Etheria
    parts.append(f'<circle cx="760" cy="252" r="22" fill="{theme.crystal}" fill-opacity=".14"/>'
                 f'<circle cx="752" cy="246" r="20" fill="url(#sky)"/>'
                 f'<circle cx="806" cy="222" r="7" fill="{theme.crystal}" fill-opacity=".22"/>')

    # the starburst: glow, eight dotted rays, thin glints between them
    parts.append(f'<circle class="glow" cx="{num(bx)}" cy="{num(by)}" r="110" fill="url(#burst)"/>')
    glints = []
    for deg in range(0, 360, 45):
        a = math.radians(deg + 22.5)
        glints.append(f"M{num(bx + 18 * math.cos(a))} {num(by + 18 * math.sin(a))}"
                      f"L{num(bx + 70 * math.cos(a))} {num(by + 70 * math.sin(a))}")
    parts.append(f'<path d="{"".join(glints)}" stroke="#fde2aa" stroke-opacity=".5" stroke-width="1" fill="none"/>')
    parts.extend(_rays(bx, by, theme))

    spires, (sx, sy) = _spires(theme)
    parts.append(spires)
    # Loo-Kee was here
    parts.append(f'<path id="lookee" d="{star5(sx, sy - 4, 2.6)}" fill="{theme.gold}" fill-opacity=".9"/>')

    # She-Ra, row by row: cream dress and skin, gold hair and boots, red cape
    colours = {INK: theme.ink, GOLD: theme.gold, RED: theme.red}
    for i in range(rows):
        band = []
        for cls, colour in colours.items():
            d = dot_rows(grid[i * 4:(i + 1) * 4] & (classes[i * 4:(i + 1) * 4] == cls), X0, y0 + i * CELL_H)[0]
            if d:
                band.append(f'<path d="{d}" stroke="{colour}"/>')
        if band:
            parts.append(f'<g class="a" style="animation-delay:{num(i * 0.04)}s" stroke-width="{num(DOT_SIZE)}" '
                         f'stroke-linecap="round" fill="none">{"".join(band)}</g>')

    # the Sword of Protection: dotted blade, gold guard, crystal gem in the hilt
    blade = [(fx, y) for y in np.arange(fy - 10, by - 1, -4.0)]
    parts.append(f'<path id="blade" d="{dots(blade)}" stroke="{theme.crystal}" stroke-width="2.6" '
                 f'stroke-linecap="round" fill="none"/>')
    parts.append(f'<path d="M{num(fx - 11)} {num(fy - 7)}H{num(fx + 11)}" stroke="{theme.gold}" stroke-width="3" '
                 f'stroke-linecap="round"/>')
    parts.append(f'<g id="gem"><circle cx="{num(fx)}" cy="{num(fy - 7)}" r="7" fill="{theme.crystal}" '
                 f'fill-opacity=".35"/><path d="{sparkle_path(fx, fy - 7, 4.4)}" fill="{theme.crystal}"/></g>')
    parts.append("</g>")

    # title block, top right
    right = WIDTH - 36
    parts.append(text(right, 54, card["kicker"].upper(), size=11, fill=theme.red, weight="800", anchor="end",
                      spacing=3))
    parts.append(text(right, 92, card["title"].upper(), size=30, fill=theme.ink, weight="800", anchor="end",
                      spacing=2))
    parts.append(text(right, 118, card["role"], size=13, fill=theme.gold, anchor="end", weight="700"))
    for k, line in enumerate(card["caption"]):
        parts.append(text(right, 160 + k * 24, line, size=17, fill=theme.text, anchor="end", italic=True))

    alt = (f"{card['title']}: She-Ra, drawn in dots, raises the Sword of Protection into a golden starburst "
           f"over the crystal spires of Etheria. {' '.join(card['caption'])}")
    return document(WIDTH, HEIGHT, "".join(parts), title=alt, style=STYLE)
