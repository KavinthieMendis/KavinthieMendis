"""Section divider: the Whispering Woods as a dotted tree line, sparkles drifting up through it."""
from __future__ import annotations

import math
from typing import List

from .motifs import dots, lcg, sparkle_path
from .svg import document, num

WIDTH, HEIGHT = 860, 110
GROUND = 96

STYLE = (
    ".tw{animation:drift 5s ease-in-out infinite}"
    "@keyframes drift{0%{transform:translateY(0);opacity:0}30%{opacity:1}100%{transform:translateY(-26px);opacity:0}}"
    "@media (prefers-reduced-motion:reduce){.tw{animation:none;opacity:1}}"
)


def _canopy(cx: float, cy: float, r: float, seed: int) -> List[tuple]:
    """Dots filling a lumpy round canopy."""
    rnd = lcg(seed)
    pts = []
    y = cy - r
    row = 0
    while y <= cy + r * .7:
        x = cx - r + (row % 2) * 2.5
        while x <= cx + r:
            wob = r * (0.86 + 0.14 * math.sin((x - cx) * .3 + seed))
            if (x - cx) ** 2 + ((y - cy) * 1.15) ** 2 <= wob ** 2 and next(rnd) > .3:
                pts.append((x, y))
            x += 6
        y += 5.5
        row += 1
    return pts


def render_woods(theme) -> str:
    rnd = lcg(1987)
    far, near, trunks = [], [], []
    x = 8.0
    k = 0
    while x < WIDTH:
        r = 18 + next(rnd) * 18
        layer = near if k % 2 else far
        cy = GROUND - 20 - r * .6 - (0 if k % 2 else 10)
        layer.extend(_canopy(x, cy, r, k + 3))
        trunks.append(f"M{num(x)} {num(cy + r * .6)}V{GROUND}")
        x += r * 1.5 + next(rnd) * 14
        k += 1
    parts = [
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14" fill="{theme.bg}"/>',
        f'<clipPath id="woods"><rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14"/></clipPath>',
        '<g clip-path="url(#woods)" id="trees">',
        f'<path d="{"".join(trunks)}" stroke="{theme.twilight}" stroke-width="2.4" stroke-dasharray="1 4" '
        f'stroke-linecap="round"/>',
        f'<path d="{dots(far)}" stroke="{theme.twilight}" stroke-width="2.4" stroke-linecap="round" fill="none"/>',
        f'<path d="{dots(near)}" stroke="#8d5a9c" stroke-width="2.4" stroke-linecap="round" fill="none"/>',
        f'<line x1="0" y1="{GROUND}" x2="{WIDTH}" y2="{GROUND}" stroke="{theme.gold}" stroke-opacity=".6" '
        f'stroke-width="2" stroke-dasharray="1 5" stroke-linecap="round"/>',
    ]
    for i in range(14):
        sx, sy = 30 + next(rnd) * (WIDTH - 60), 26 + next(rnd) * 56
        parts.append(f'<path class="tw" style="animation-delay:{num(i * .37 % 5)}s" '
                     f'd="{sparkle_path(sx, sy, 3 + next(rnd) * 3)}" fill="{theme.gold}"/>')
    parts.append("</g>")
    return document(WIDTH, HEIGHT, "".join(parts),
                    title="Divider: the Whispering Woods, a dotted tree line with sparkles drifting up", style=STYLE)
