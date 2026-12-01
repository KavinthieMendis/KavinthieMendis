"""Strengths as an O.W.L. results slip: subject, strength, the CV line behind it, a wax seal. No grades."""
from __future__ import annotations

from typing import Dict, List

from .map import parchment
from .motifs import seal
from .svg import SERIF, document, num, text

WIDTH = 860
TOP = 118
ROW = 50
COL_SUBJECT, COL_STRENGTH, COL_EVIDENCE = 34, 316, 470


def render_owls(subjects: List[Dict], candidate: str, theme) -> str:
    """subjects = [{subject, strength, evidence}]."""
    height = TOP + len(subjects) * ROW + 26
    parts: List[str] = [
        parchment(WIDTH, height, theme),
        text(COL_SUBJECT, 46, "ORDINARY WIZARDING LEVELS", size=22, fill=theme.ink, weight="700", spacing=2),
        text(COL_SUBJECT, 70, f"Results slip · Candidate: {candidate}", size=13, fill=theme.muted_ink, italic=True),
        text(COL_SUBJECT, TOP - 12, "SUBJECT", size=10, fill=theme.muted_ink, spacing=2),
        text(COL_STRENGTH, TOP - 12, "STRENGTH", size=10, fill=theme.muted_ink, spacing=2),
        text(COL_EVIDENCE, TOP - 12, "EVIDENCE", size=10, fill=theme.muted_ink, spacing=2),
        f'<line x1="28" y1="{TOP - 4}" x2="{WIDTH - 28}" y2="{TOP - 4}" stroke="{theme.ink}" stroke-width="1.4"/>',
        seal(WIDTH - 70, 52, 26, theme.scarlet, "M", theme.parchment, cls="crest"),
    ]
    for i, s in enumerate(subjects):
        y = TOP + i * ROW + ROW / 2
        parts.append(text(COL_SUBJECT, y + 5, s["subject"], size=15, fill=theme.ink, weight="700"))
        parts.append(text(COL_STRENGTH, y + 5, s["strength"], size=14, fill=theme.scarlet, italic=True))
        parts.append(text(COL_EVIDENCE, y + 5, s["evidence"], size=13, fill=theme.ink))
        parts.append(seal(WIDTH - 46, y, 12, theme.scarlet, "M", theme.parchment))
        parts.append(f'<line x1="28" y1="{num(y + ROW / 2)}" x2="{WIDTH - 28}" y2="{num(y + ROW / 2)}" '
                     f'stroke="{theme.ink}" stroke-opacity=".3" stroke-dasharray="2 4"/>')
    alt = f"Ordinary Wizarding Levels for {candidate}: " + "; ".join(
        f"{s['subject']}, {s['strength']}: {s['evidence']}" for s in subjects)
    return document(WIDTH, height, "".join(parts), title=alt, font=SERIF)
