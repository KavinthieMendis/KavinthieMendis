"""Sword of Protection forms: one card per strength, each with an original icon of the form."""
from __future__ import annotations

from typing import Dict, List

from .motifs import FORMS, form_icon
from .svg import document, num, text

WIDTH = 860
CARD_W, CARD_H, GAP = 160, 214, 9
TOP = 8


def render_forms(forms: List[Dict], theme) -> str:
    """forms = [{form: shield|rope|helmet|boomerang|parachute, title, detail: [lines]}]."""
    for f in forms:
        if f["form"] not in FORMS:
            raise ValueError(f"unknown sword form: {f['form']}")
    height = TOP * 2 + CARD_H
    total = len(forms) * CARD_W + (len(forms) - 1) * GAP
    x0 = (WIDTH - total) / 2
    parts: List[str] = []
    for i, f in enumerate(forms):
        x = x0 + i * (CARD_W + GAP)
        cx = x + CARD_W / 2
        parts.append(f'<g class="card"><rect x="{num(x)}" y="{TOP}" width="{CARD_W}" height="{CARD_H}" rx="12" '
                     f'fill="{theme.bg}" stroke="{theme.gold}" stroke-opacity=".7" stroke-width="1.5"/>'
                     f'<circle cx="{num(cx)}" cy="{TOP + 50}" r="31" fill="{theme.surface}" '
                     f'stroke="{theme.crystal}" stroke-opacity=".4" stroke-dasharray="1 4" stroke-linecap="round" '
                     f'stroke-width="1.6"/>'
                     + form_icon(f["form"], cx, TOP + 50, 1.05, theme.gold)
                     + text(cx, TOP + 104, f["form"].upper(), size=10, fill=theme.red, weight="800", anchor="middle",
                            spacing=2)
                     + text(cx, TOP + 126, f["title"], size=14, fill=theme.ink, weight="800", anchor="middle")
                     + "".join(text(cx, TOP + 150 + k * 17, line, size=10.5, fill=theme.text, anchor="middle")
                               for k, line in enumerate(f["detail"]))
                     + "</g>")
    alt = "Sword of Protection forms: " + "; ".join(
        f"{f['form']}, {f['title']}: {' '.join(f['detail'])}" for f in forms)
    return document(WIDTH, height, "".join(parts), title=alt)
