"""Skills as a 70s mixtape: an original cassette with spinning reels, and its J-card track list."""
from __future__ import annotations

import math
from typing import Dict, List

from .icons import Icon, draw_logo
from .motifs import stars
from .svg import document, esc, num, text

WIDTH, HEIGHT = 860, 540
BODY = (250, 22, 360, 226)          # x, y, w, h of the cassette
COLS = (44, 322, 600)
LIST_Y = 292
ROW = 26

STYLE = (
    ".reel{transform-box:fill-box;transform-origin:center;animation:spin 3.2s linear infinite}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
    ".tw{animation:tw 3s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}"
    "@media (prefers-reduced-motion:reduce){.reel,.tw{animation:none}}"
)


def _reel(cx: float, cy: float, theme) -> str:
    spokes = "".join(f"M{num(cx)} {num(cy)}L{num(cx + 13 * math.cos(math.radians(a)))} "
                     f"{num(cy + 13 * math.sin(math.radians(a)))}" for a in range(0, 360, 60))
    return (f'<g class="reel"><circle cx="{num(cx)}" cy="{num(cy)}" r="17" fill="{theme.parchment}"/>'
            f'<circle cx="{num(cx)}" cy="{num(cy)}" r="6" fill="{theme.night}"/>'
            f'<path d="{spokes}" stroke="{theme.night}" stroke-width="2.4" stroke-linecap="round"/></g>')


def _cassette(theme) -> str:
    x, y, w, h = BODY
    lx, ly, lw, lh = x + 18, y + 16, w - 36, 136
    wx, wy, ww, wh = x + 84, y + 70, w - 168, 50
    holes = "".join(f'<circle cx="{num(x + w / 2 + dx)}" cy="{num(y + h - 22)}" r="{r}" fill="{theme.night}"/>'
                    for dx, r in ((-70, 5), (-30, 3), (30, 3), (70, 5)))
    screws = "".join(f'<circle cx="{num(sx)}" cy="{num(sy)}" r="3.2" fill="{theme.muted}"/>'
                     for sx, sy in ((x + 9, y + 9), (x + w - 9, y + 9), (x + 9, y + h - 9), (x + w - 9, y + h - 9)))
    return (
        f'<g id="cassette"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{theme.night_2}" '
        f'stroke="{theme.muted}" stroke-opacity=".6" stroke-width="1.5"/>{screws}'
        f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="6" fill="{theme.parchment}"/>'
        f'<rect x="{lx}" y="{ly + lh - 30}" width="{lw}" height="10" fill="{theme.mustard}"/>'
        f'<rect x="{lx}" y="{ly + lh - 20}" width="{lw}" height="10" fill="{theme.rust}"/>'
        + text(lx + 14, ly + 26, "ALL THE YOUNG DEVS", size=17, fill=theme.ink, weight="800", spacing=1)
        + text(lx + lw - 14, ly + 44, "K.M. MIX '26", size=11, fill=theme.scarlet, weight="700", anchor="end",
               spacing=1)
        + text(lx + 14, ly + 44, "SIDE A", size=11, fill=theme.muted_ink, weight="700", spacing=2)
        + f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="10" fill="{theme.night}"/>'
        f'<path d="M{wx + 38} {wy + 42}Q{wx + ww / 2} {wy + 50} {wx + ww - 38} {wy + 42}" stroke="{theme.rust}" '
        f'stroke-width="3" fill="none"/>'
        + _reel(wx + 38, wy + wh / 2, theme) + _reel(wx + ww - 38, wy + wh / 2, theme)
        + f'<path d="M{x + 70} {y + h}L{x + 88} {y + h - 40}H{x + w - 88}L{x + w - 70} {y + h}Z" '
        f'fill="{theme.night}" fill-opacity=".55"/>{holes}</g>'
    )


def render_mixtape(sides: List[Dict], icons: Dict[str, Icon], theme) -> str:
    """sides = [{name, holds, tools: [{name, icon|mono}]}]; tracks are lettered A, B, C."""
    parts: List[str] = [
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14" fill="{theme.night}" '
        f'stroke="{theme.gold}" stroke-opacity=".5"/>',
        stars(14, 12, WIDTH - 14, 250, 40, 1972, theme.moon, avoid=(BODY[0] - 6, BODY[1] - 6,
                                                                  BODY[0] + BODY[2] + 6, BODY[1] + BODY[3] + 6)),
        _cassette(theme),
        f'<line x1="40" y1="{LIST_Y - 26}" x2="{WIDTH - 40}" y2="{LIST_Y - 26}" stroke="{theme.mustard}" '
        f'stroke-opacity=".7" stroke-width="2" stroke-dasharray="1 5" stroke-linecap="round"/>',
    ]
    for k, (side, x) in enumerate(zip(sides, COLS)):
        letter = "ABC"[k]
        parts.append(f'<text x="{x}" y="{LIST_Y}" font-size="11" font-weight="800" letter-spacing="2" '
                     f'fill="{theme.mustard}">{esc((side["name"] + " · " + side["holds"]).upper())}</text>')
        for i, tool in enumerate(side["tools"]):
            y = LIST_Y + 30 + i * ROW
            parts.append(text(x, y + 4, f"{letter}{i + 1}", size=11, fill=theme.muted, weight="700"))
            parts.append(draw_logo(icons.get(tool.get("icon", "")), tool.get("mono", tool["name"][:2]),
                                   x + 40, y, 18, theme))
            parts.append(text(x + 60, y + 5, tool["name"], size=13, fill=theme.text))
    count = sum(len(s["tools"]) for s in sides)
    parts.append(text(WIDTH / 2, HEIGHT - 18, f"{count} TRACKS · RECORDED IN COLOMBO · PLAY LOUD", size=11,
                      fill=theme.gold, weight="800", anchor="middle", spacing=3))
    alt = "The mixtape, All the Young Devs: " + "; ".join(
        f"{s['name']}, {s['holds']}: " + ", ".join(t["name"] for t in s["tools"]) for s in sides)
    return document(WIDTH, HEIGHT, "".join(parts), title=alt, style=STYLE)
