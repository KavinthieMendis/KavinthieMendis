"""Projects as quests of the Great Rebellion: a header card plus one row card per quest."""
from __future__ import annotations

from typing import Dict, List

from .motifs import sparkle_path
from .svg import document, num, text, text_width

WIDTH = 860
ROW_H = 64
COL_NO, COL_TITLE, COL_STACK, COL_RIGHT = 28, 128, 412, WIDTH - 30
STATUSES = ("victory", "in progress", "secret mission")


def render_header(title: str, subtitle: str, theme) -> str:
    h = 140
    parts = [
        f'<rect x="1" y="1" width="{WIDTH - 2}" height="{h - 2}" rx="14" fill="{theme.bg}" '
        f'stroke="{theme.gold}" stroke-opacity=".55"/>',
        text(COL_NO, 40, "BRIGHT MOON · QUEST LOG", size=11, fill=theme.red, weight="800", spacing=3),
        text(COL_NO, 74, title.upper(), size=26, fill=theme.ink, weight="800", spacing=1),
        text(COL_NO, 96, subtitle, size=13, fill=theme.muted),
        text(COL_NO, h - 14, "QUEST", size=10, fill=theme.muted, spacing=2),
        text(COL_TITLE, h - 14, "MISSION", size=10, fill=theme.muted, spacing=2),
        text(COL_STACK, h - 14, "WEAPONS", size=10, fill=theme.muted, spacing=2),
        text(COL_RIGHT, h - 14, "STATUS", size=10, fill=theme.muted, anchor="end", spacing=2),
    ]
    return document(WIDTH, h, "".join(parts), title=f"{title}: {subtitle}")


def render_row(quest: Dict, theme) -> str:
    """quest = {number, title, stack, status}; status is victory, in progress or secret mission."""
    status = quest["status"]
    if status not in STATUSES:
        raise ValueError(f"unknown quest status: {status}")
    colour = {"victory": theme.gold, "in progress": theme.red, "secret mission": theme.muted}[status]
    mid = ROW_H / 2
    label = status.upper()
    parts: List[str] = [
        f'<rect x="1" y="3" width="{WIDTH - 2}" height="{ROW_H - 6}" rx="10" fill="{theme.surface}" '
        f'stroke="{theme.gold}" stroke-opacity=".3"/>',
        text(COL_NO, mid + 5, f"Quest {quest['number']:02d}", size=13, fill=theme.muted, weight="700"),
        text(COL_TITLE, mid + 6, quest["title"], size=17, fill=theme.ink, weight="800"),
        text(COL_STACK, mid + 5, quest["stack"], size=13, fill=theme.text),
    ]
    stamp_w = text_width(label, 12) + 24 + len(label) * 2
    sx = COL_RIGHT - stamp_w
    dash = ' stroke-dasharray="5 3"' if status == "secret mission" else ""
    parts.append(
        f'<g transform="rotate(-4 {num(sx + stamp_w / 2)} {num(mid)})">'
        f'<rect x="{num(sx)}" y="{num(mid - 14)}" width="{num(stamp_w)}" height="28" rx="4" fill="none" '
        f'stroke="{colour}" stroke-width="2"{dash}/>'
        + text(sx + stamp_w / 2, mid + 5, label, size=12, fill=colour, weight="800", anchor="middle", spacing=2)
        + "</g>"
    )
    parts.append(f'<path d="{sparkle_path(sx - 16, mid, 7)}" fill="{colour}"/>')
    title = f"Quest {quest['number']:02d}: {quest['title']} ({status})"
    return document(WIDTH, ROW_H, "".join(parts), title=title)
