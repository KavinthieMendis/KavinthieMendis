"""Skills as an original Crystal Castle: three faceted terraces (wide base, narrower middle, spire on top)."""
from __future__ import annotations

from typing import Dict, List, Tuple

from .icons import Icon, draw_logo
from .motifs import crystal, sparkles
from .svg import document, esc, num, text, text_width

WIDTH, HEIGHT = 860, 480
CX = WIDTH / 2
# (half width at the top, half width at the bottom, top y, bottom y), base terrace first
TERRACES: Tuple[Tuple[float, float, float, float], ...] = (
    (360, 395, 340, 432),
    (270, 300, 236, 324),
    (180, 205, 132, 220),
)
ICON = 26
BEVEL = 10


def _badge(cx: float, cy: float, r: float, theme) -> str:
    """A small faceted gem behind each logo."""
    pts = [(cx, cy - r), (cx + r * .87, cy - r / 2), (cx + r * .87, cy + r / 2), (cx, cy + r),
           (cx - r * .87, cy + r / 2), (cx - r * .87, cy - r / 2)]
    poly = " ".join(f"{num(x)},{num(y)}" for x, y in pts)
    return (f'<polygon points="{poly}" fill="{theme.bg}" stroke="{theme.crystal}" stroke-opacity=".55" '
            f'stroke-width="1.2"/>')


def _terrace(top_hw: float, bot_hw: float, top: float, bottom: float, theme) -> str:
    front = (f"{num(CX - bot_hw)},{num(bottom)} {num(CX - top_hw)},{num(top + BEVEL)} "
             f"{num(CX + top_hw)},{num(top + BEVEL)} {num(CX + bot_hw)},{num(bottom)}")
    bevel = (f"{num(CX - top_hw)},{num(top + BEVEL)} {num(CX - top_hw + 14)},{num(top)} "
             f"{num(CX + top_hw - 14)},{num(top)} {num(CX + top_hw)},{num(top + BEVEL)}")
    facets = []
    for k in range(1, 6):
        x = CX - top_hw + 2 * top_hw * k / 6
        xb = CX - bot_hw + 2 * bot_hw * k / 6
        facets.append(f"M{num(x)} {num(top + BEVEL)}L{num(xb)} {num(bottom)}")
    return (f'<polygon points="{front}" fill="{theme.surface}" stroke="{theme.twilight}" stroke-width="1.5"/>'
            f'<path d="{"".join(facets)}" stroke="{theme.twilight}" stroke-opacity=".5" stroke-width="1" '
            f'stroke-dasharray="1 5" stroke-linecap="round"/>'
            f'<polygon points="{bevel}" fill="{theme.twilight}" stroke="{theme.gold}" stroke-width="1.5"/>')


def render_castle(tiers: List[Dict], icons: Dict[str, Icon], theme) -> str:
    """tiers are ordered base first; each = {name, tools: [{name, icon|mono}]}."""
    parts: List[str] = [
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="14" fill="{theme.bg}" '
        f'stroke="{theme.gold}" stroke-opacity=".55"/>',
        sparkles(20, 14, WIDTH - 20, 300, 30, 85, theme.ink),
    ]
    # the spire crowning the castle
    spire = []
    for dx, w, h in ((-60, 18, 52), (60, 18, 52), (-30, 22, 80), (30, 22, 80), (0, 30, 112)):
        o, f = crystal(CX + dx, TERRACES[-1][2] + 2, w, h)
        spire.append(f'<path d="{o}" fill="{theme.twilight}" fill-opacity=".75" stroke="{theme.crystal}" '
                     f'stroke-opacity=".7" stroke-width="1.4"/><path d="{f}" fill="none" stroke="{theme.crystal}" '
                     f'stroke-opacity=".35"/>')
    parts.extend(spire)

    for tier, (top_hw, bot_hw, top, bottom) in zip(tiers, TERRACES):
        parts.append(_terrace(top_hw, bot_hw, top, bottom, theme))
        tools = tier["tools"]
        span = 2 * top_hw - 60
        step = span / len(tools)
        cy = top + BEVEL + (bottom - top - BEVEL) / 2 - 2
        for i, tool in enumerate(tools):
            x = CX - span / 2 + (i + 0.5) * step
            parts.append(_badge(x, cy - 6, 23, theme))
            parts.append(draw_logo(icons.get(tool.get("icon", "")), tool.get("mono", tool["name"][:2]),
                                   x, cy - 6, ICON if "mono" not in tool else ICON - 2, theme))
            parts.append(text(x, cy + 32, tool["name"], size=9, fill=theme.text, anchor="middle"))
        # gold plaque on the terrace's top edge
        label = tier["name"].upper()
        w = text_width(label, 10) + len(label) * 2 + 26
        parts.append(f'<rect x="{num(CX - w / 2)}" y="{num(top - 6)}" width="{num(w)}" height="20" rx="4" '
                     f'fill="{theme.gold}" stroke="{theme.gold_deep}" stroke-width="1.5"/>')
        parts.append(f'<text x="{num(CX)}" y="{num(top + 8)}" font-size="10" font-weight="800" letter-spacing="2" '
                     f'text-anchor="middle" fill="{theme.bg}">{esc(label)}</text>')

    count = sum(len(t["tools"]) for t in tiers)
    parts.append(f'<line x1="40" y1="{TERRACES[0][3]}" x2="{WIDTH - 40}" y2="{TERRACES[0][3]}" '
                 f'stroke="{theme.gold}" stroke-opacity=".6" stroke-width="2" stroke-dasharray="1 5" '
                 f'stroke-linecap="round"/>')
    parts.append(text(CX, HEIGHT - 20, f"{count} TOOLS · ONE CRYSTAL CASTLE", size=11, fill=theme.gold,
                      weight="800", anchor="middle", spacing=3))
    alt = "The Crystal Castle: " + "; ".join(
        f"{t['name']}: " + ", ".join(x["name"] for x in t["tools"]) for t in tiers)
    return document(WIDTH, HEIGHT, "".join(parts), title=alt)
