"""'The Secret of the Sword': two identities side by side, split by a dotted Sword of Protection."""
from __future__ import annotations

from typing import Dict, List

from .motifs import dots, sparkle_path
from .svg import document, num, text

WIDTH, HEIGHT = 860, 176
MID = WIDTH / 2

STYLE = ("#gem2{animation:gem 1.6s ease-in-out infinite}@keyframes gem{0%,100%{opacity:.6}50%{opacity:1}}"
         "@media (prefers-reduced-motion:reduce){#gem2{animation:none}}")


def _side(x: float, anchor: str, label: str, colour: str, side: Dict, theme) -> List[str]:
    out = [text(x, 42, label, size=11, fill=colour, weight="800", anchor=anchor, spacing=3),
           text(x, 72, side["name"], size=21, fill=theme.ink, weight="800", anchor=anchor)]
    for k, line in enumerate(side["lines"]):
        out.append(text(x, 100 + k * 21, line, size=13, fill=theme.text, anchor=anchor))
    return out


def render_sword(card: Dict, theme) -> str:
    """card = {day: {name, lines}, sword: {name, lines}}."""
    parts: List[str] = [
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14" fill="{theme.bg}" '
        f'stroke="{theme.gold}" stroke-opacity=".55"/>',
        f'<rect x="{MID}" y="2" width="{MID - 3}" height="{HEIGHT - 4}" rx="12" fill="{theme.surface}"/>',
    ]
    # the sword standing point down between the two halves
    blade = [(MID, y) for y in range(56, HEIGHT - 14, 5)]
    parts.append(f'<path d="{dots(blade)}" stroke="{theme.crystal}" stroke-width="2.6" stroke-linecap="round" '
                 f'fill="none"/>')
    parts.append(f'<path d="M{MID - 16} 46H{MID + 16}M{MID} 22V46" stroke="{theme.gold}" stroke-width="3.2" '
                 f'stroke-linecap="round"/>')
    parts.append(f'<g id="gem2"><circle cx="{MID}" cy="46" r="8" fill="{theme.crystal}" fill-opacity=".3"/>'
                 f'<path d="{sparkle_path(MID, 46, 5)}" fill="{theme.crystal}"/></g>')
    parts += _side(36, "", "BY DAY", theme.gold, card["day"], theme)
    parts += _side(MID + 36, "", "BY THE SWORD", theme.red, card["sword"], theme)
    alt = ("The Secret of the Sword. By day: " + ", ".join(card["day"]["lines"]) + ". By the sword: "
           + ", ".join(card["sword"]["lines"]) + ".")
    return document(WIDTH, HEIGHT, "".join(parts), title=alt, style=STYLE)
