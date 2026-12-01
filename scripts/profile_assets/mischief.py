"""Projects as the Mischief Log: a parchment header plus one row per entry, each with a stamp."""
from __future__ import annotations

from typing import Dict, List

from .map import parchment
from .motifs import PRINTS
from .svg import SERIF, document, num, text, text_width

WIDTH = 860
ROW_H = 64
COL_NO, COL_TITLE, COL_STACK, COL_RIGHT = 28, 112, 392, WIDTH - 28
STATUSES = ("mischief managed", "up to no good", "under the cloak")


def render_header(title: str, subtitle: str, theme) -> str:
    h = 140
    parts = [
        parchment(WIDTH, h, theme),
        text(COL_NO, 40, "HOGWARTS · CARETAKER'S RECORDS, CONFISCATED", size=11, fill=theme.scarlet, weight="700",
             spacing=2),
        text(COL_NO, 74, title.upper(), size=26, fill=theme.ink, weight="700", spacing=2),
        text(COL_NO, 96, subtitle, size=13, fill=theme.muted_ink, italic=True),
        text(COL_NO, h - 16, "NO.", size=10, fill=theme.muted_ink, spacing=2),
        text(COL_TITLE, h - 16, "MISCHIEF", size=10, fill=theme.muted_ink, spacing=2),
        text(COL_STACK, h - 16, "TOOLS OF THE TRADE", size=10, fill=theme.muted_ink, spacing=2),
        text(COL_RIGHT, h - 16, "STATUS", size=10, fill=theme.muted_ink, anchor="end", spacing=2),
    ]
    return document(WIDTH, h, "".join(parts), title=f"{title}: {subtitle}", font=SERIF)


def render_row(entry: Dict, theme) -> str:
    """entry = {number, title, stack, status}; status is one of STATUSES."""
    status = entry["status"]
    if status not in STATUSES:
        raise ValueError(f"unknown mischief status: {status}")
    mid = ROW_H / 2
    label = status.upper()
    parts: List[str] = [
        f'<rect x="1" y="3" width="{WIDTH - 2}" height="{ROW_H - 6}" rx="10" fill="{theme.parchment}" '
        f'stroke="{theme.ink}" stroke-opacity=".35"/>',
        text(COL_NO, mid + 5, f"No. {entry['number']:02d}", size=13, fill=theme.muted_ink, weight="700"),
        text(COL_TITLE, mid + 6, entry["title"], size=18, fill=theme.ink, weight="700"),
        text(COL_STACK, mid + 5, entry["stack"], size=13, fill=theme.ink, italic=True),
    ]
    stamp_w = text_width(label, 11) + 22 + len(label) * 1.5
    sx = COL_RIGHT - stamp_w
    if status == "mischief managed":
        box = f'fill="{theme.gold}" stroke="{theme.ink}" stroke-width="1.2"'
        colour = theme.ink
    elif status == "up to no good":
        box = f'fill="none" stroke="{theme.scarlet}" stroke-width="2"'
        colour = theme.scarlet
    else:
        box = f'fill="none" stroke="{theme.muted_ink}" stroke-width="2" stroke-dasharray="5 3"'
        colour = theme.muted_ink
    parts.append(
        f'<g transform="rotate(-3 {num(sx + stamp_w / 2)} {num(mid)})">'
        f'<rect x="{num(sx)}" y="{num(mid - 13)}" width="{num(stamp_w)}" height="26" rx="3" {box}/>'
        + text(sx + stamp_w / 2, mid + 4, label, size=11, fill=colour, weight="700", anchor="middle", spacing=1.5)
        + "</g>"
    )
    for k, dy in enumerate((-5, 5)):
        parts.append(f'<path transform="translate({num(sx - 26 + k * 9)} {num(mid + dy)}) rotate(90) scale(.8)" '
                     f'd="{PRINTS["shoe"]}" fill="{theme.ink}" fill-opacity=".45"/>')
    title = f"Mischief No. {entry['number']:02d}: {entry['title']} ({status})"
    return document(WIDTH, ROW_H, "".join(parts), title=title, font=SERIF)
