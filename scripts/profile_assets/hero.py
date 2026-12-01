"""'Up to no good': a dotted full moon over a castle hill, five trails of footprints crossing it, map style."""
from __future__ import annotations

from typing import Dict, List, Tuple

from .braille import CELL_H, CELL_W, DOT_SIZE, dot_grid, dot_rows
from .motifs import banner, moon_image, stars, trail
from .svg import document, num, text

WIDTH, HEIGHT = 860, 460
MOON_X0, MOON_Y0 = 52, 34
TITLE_BOX = (430.0, 26.0, 850.0, 200.0)
CASTLE_X, CASTLE_GROUND = 690.0, 318.0

# (name, print, start, control, end, steps, scale, colour key)
TRAILS: Tuple[Tuple, ...] = (
    ("Kavinthie", "shoe", (40, 356), (300, 340), (560, 352), 10, 1.2, "gold"),
    ("Moony", "wolf", (110, 382), (280, 372), (470, 380), 8, 1.15, "moon"),
    ("Padfoot", "dog", (24, 408), (200, 418), (380, 404), 8, 1.2, "moon"),
    ("Prongs", "stag", (170, 434), (360, 424), (540, 432), 8, 1.15, "moon"),
    ("Wormtail", "rat", (30, 446), (110, 442), (190, 446), 7, 1.0, "moon"),
)

STYLE = (
    ".a{opacity:0;animation:in .5s ease-out forwards}"
    ".glow{animation:glow 4s ease-in-out infinite}"
    ".tw{animation:tw 3s ease-in-out infinite}"
    ".step{opacity:0;animation:step 7s linear infinite}"
    ".lit{animation:lit 3.4s ease-in-out infinite}"
    "@keyframes in{to{opacity:1}}"
    "@keyframes glow{0%,100%{opacity:.7}50%{opacity:1}}"
    "@keyframes tw{50%{opacity:.15}}"
    "@keyframes step{0%{opacity:0}4%{opacity:.9}60%{opacity:.9}75%,100%{opacity:0}}"
    "@keyframes lit{0%,100%{opacity:1}50%{opacity:.45}}"
    "@media (prefers-reduced-motion:reduce){.a{animation:none;opacity:1}.glow,.tw,.lit{animation:none}"
    ".step{animation:none;opacity:.8}}"
)


def _hill(theme) -> str:
    top = (f"M0 352C160 334 330 326 520 330C600 320 640 300 {num(CASTLE_X)} {num(CASTLE_GROUND)}"
           f"C760 322 820 330 {WIDTH} 336")
    return (f'<path d="{top}L{WIDTH} {HEIGHT}L0 {HEIGHT}Z" fill="{theme.night_2}"/>'
            f'<path d="{top}" fill="none" stroke="{theme.muted}" stroke-opacity=".7" stroke-width="2" '
            f'stroke-dasharray="1 5" stroke-linecap="round"/>')


def _castle(theme) -> str:
    """An original castle silhouette: towers with pointed roofs, a crenellated wall, lit windows."""
    g = CASTLE_GROUND
    towers = ((616, 18, 50, 22), (650, 22, 72, 28), (690, 26, 86, 34), (732, 20, 66, 26), (768, 16, 46, 20))
    body, windows = [], []
    for x, w, h, roof in towers:
        body.append(f"M{x - w / 2} {g}V{g - h}L{x} {g - h - roof}L{x + w / 2} {g - h}V{g}Z")
        for k in range(1, max(2, int(h // 26))):
            windows.append(f"M{num(x - 2)} {num(g - h + k * 22)}h4v6h-4Z")
    wall = f"M598 {g}V{g - 30}"
    for i, x in enumerate(range(598, 784, 8)):
        wall += f"H{x + 8}V{g - 30 - (5 if i % 2 == 0 else 0)}"
    body.append(wall + f"V{g}Z")
    return (f'<g id="castle"><path d="{"".join(body)}" fill="{theme.night}" stroke="{theme.muted}" '
            f'stroke-opacity=".8" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<path class="lit" d="{"".join(windows)}" fill="{theme.gold}"/>'
            f'<path d="M682 {g}v-14a8 8 0 0 1 16 0v14Z" fill="{theme.gold}" fill-opacity=".35"/></g>')


def render_hero(card: Dict, theme) -> str:
    """card = {kicker, title, role, caption: [line, line], moon: {cols, rows, gamma}}."""
    m = card["moon"]
    grid = dot_grid(moon_image(max(m["cols"] * 2, m["rows"] * 4) * 4), m["cols"], m["rows"], invert=False,
                    gamma=m["gamma"])
    mw, mh = m["cols"] * CELL_W, m["rows"] * CELL_H
    mcx, mcy = MOON_X0 + mw / 2, MOON_Y0 + mh / 2
    parts: List[str] = [
        f'<defs><radialGradient id="halo"><stop offset=".45" stop-color="{theme.moon}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{theme.moon}" stop-opacity="0"/></radialGradient></defs>',
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14" fill="{theme.night}" '
        f'stroke="{theme.gold}" stroke-opacity=".5"/>',
        f'<clipPath id="card"><rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14"/></clipPath>',
        '<g clip-path="url(#card)">',
        stars(14, 10, WIDTH - 14, 300, 70, 1971, theme.moon, avoid=TITLE_BOX),
        f'<circle class="glow" cx="{num(mcx)}" cy="{num(mcy)}" r="{num(mw * .82)}" fill="url(#halo)"/>',
    ]
    rows = dot_rows(grid, MOON_X0, MOON_Y0)
    band = "".join(f'<path class="a" style="animation-delay:{num(i * .05)}s" d="{d}"/>' for i, d in enumerate(rows) if d)
    parts.append(f'<g id="moon" stroke="{theme.moon}" stroke-width="{num(DOT_SIZE)}" stroke-linecap="round" '
                 f'fill="none">{band}</g>')
    parts.append(_castle(theme))
    parts.append(_hill(theme))

    labels = []
    for k, (name, kind, p0, p1, p2, steps, scale, colour) in enumerate(TRAILS):
        svg, (lx, ly) = trail(kind, p0, p1, p2, steps, scale, getattr(theme, colour), delay0=k * .35)
        parts.append(svg)
        labels.append(banner(lx + 16, ly, name, fill=theme.parchment, ink=theme.ink, size=10))
    parts.extend(labels)
    parts.append("</g>")

    right = WIDTH - 36
    parts.append(text(right, 50, card["kicker"].upper(), size=10, fill=theme.gold, weight="700", anchor="end",
                      spacing=1.6))
    parts.append(text(right, 90, card["title"].upper(), size=30, fill=theme.moon, weight="800", anchor="end",
                      spacing=2))
    parts.append(text(right, 116, card["role"], size=13, fill=theme.mustard, anchor="end", weight="700"))
    for k, line in enumerate(card["caption"]):
        parts.append(text(right, 156 + k * 24, line, size=17, fill=theme.text, anchor="end", italic=True))

    alt = (f"{card['title']}: a full moon drawn in dots over a castle on a hill, and five trails of footprints "
           f"crossing the grass, labelled like a map: " + ", ".join(t[0] for t in TRAILS) + ". "
           + " ".join(card["caption"]))
    return document(WIDTH, HEIGHT, "".join(parts), title=alt, style=STYLE)
