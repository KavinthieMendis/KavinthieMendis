"""Section divider: nine dotted moons, new to full to new, with a paw print hiding under the full one."""
from __future__ import annotations

import math
from typing import List

from .motifs import PRINTS, dots, stars
from .svg import document, num

WIDTH, HEIGHT = 860, 110
CY = 52

STYLE = (
    ".phase{animation:wax 9s ease-in-out infinite}"
    "@keyframes wax{0%,100%{opacity:.55}50%{opacity:1}}"
    ".tw{animation:tw 3s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}"
    "@media (prefers-reduced-motion:reduce){.phase,.tw{animation:none}}"
)


def _lit(p: float, cx: float, r: float) -> List[tuple]:
    """Dots on the lit part of a moon at phase p (0 new, .5 full, 1 new); waxing lights the right side."""
    pts = []
    step = 3.6
    y = -r
    while y <= r:
        x = -r
        while x <= r:
            if x * x + y * y <= r * r:
                half = math.sqrt(max(r * r - y * y, 0))
                edge = math.cos(2 * math.pi * p) * half
                lit = x > edge if p <= .5 else x < -edge
                if lit:
                    pts.append((cx + x, CY + y))
            x += step
        y += step
    return pts


def render_phases(theme) -> str:
    parts: List[str] = [
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14" fill="{theme.night}"/>',
        stars(14, 8, WIDTH - 14, HEIGHT - 8, 30, 1978, theme.moon),
    ]
    n = 9
    for i in range(n):
        p = i / (n - 1)
        cx = 52 + i * (WIDTH - 104) / (n - 1)
        r = 26 if i == n // 2 else 19
        glow = (f'<circle cx="{num(cx)}" cy="{CY}" r="{r + 10}" fill="{theme.moon}" fill-opacity=".08"/>'
                if i == n // 2 else "")
        parts.append(f'<g class="phase" style="animation-delay:{num(i * .5)}s">{glow}'
                     f'<circle cx="{num(cx)}" cy="{CY}" r="{r}" fill="none" stroke="{theme.muted}" '
                     f'stroke-opacity=".6" stroke-width="1.4" stroke-dasharray="1 4" stroke-linecap="round"/>'
                     f'<path d="{dots(_lit(p, cx, r))}" stroke="{theme.moon}" stroke-width="2.2" '
                     f'stroke-linecap="round" fill="none"/></g>')
    # Padfoot was here
    parts.append(f'<path id="pawprint" transform="translate({num(WIDTH / 2 + 34)} {CY + 38}) rotate(20) scale(.7)" '
                 f'd="{PRINTS["dog"]}" fill="{theme.muted}" fill-opacity=".55"/>')
    return document(WIDTH, HEIGHT, "".join(parts),
                    title="Divider: nine moons drawn in dots, from new moon to full moon and back", style=STYLE)
