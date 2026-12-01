"""Contact links as train tickets for Platform 9¾: parchment body, scarlet stub."""
from __future__ import annotations

from typing import Dict

from .svg import SERIF, document, text

WIDTH, HEIGHT = 410, 150
PERF_X = 300
NOTCH_R = 11


def render_ticket(ticket: Dict, theme) -> str:
    """ticket = {id, title, detail}."""
    tid = ticket["id"]
    stub_cx = (PERF_X + WIDTH) / 2
    body = (
        f'<defs><mask id="m-{tid}"><rect width="{WIDTH}" height="{HEIGHT}" fill="#fff"/>'
        f'<circle cx="{PERF_X}" cy="4" r="{NOTCH_R}" fill="#000"/>'
        f'<circle cx="{PERF_X}" cy="{HEIGHT - 4}" r="{NOTCH_R}" fill="#000"/></mask>'
        f'<clipPath id="c-{tid}"><rect x="4" y="4" width="{WIDTH - 8}" height="{HEIGHT - 8}" rx="12"/></clipPath></defs>'
        f'<g mask="url(#m-{tid})">'
        f'<rect x="4" y="4" width="{WIDTH - 8}" height="{HEIGHT - 8}" rx="12" fill="{theme.parchment}"/>'
        f'<g clip-path="url(#c-{tid})"><rect x="{PERF_X}" y="4" width="{WIDTH - PERF_X}" height="{HEIGHT - 8}" '
        f'fill="{theme.scarlet}"/></g>'
        f'<rect x="4" y="4" width="{WIDTH - 8}" height="{HEIGHT - 8}" rx="12" fill="none" stroke="{theme.ink}" '
        f'stroke-opacity=".6" stroke-width="1.5"/>'
        f'<line x1="{PERF_X}" y1="{4 + NOTCH_R}" x2="{PERF_X}" y2="{HEIGHT - 4 - NOTCH_R}" stroke="{theme.parchment}" '
        f'stroke-width="1.5" stroke-dasharray="4 5"/></g>'
        + text(28, 38, "KING'S CROSS · ONE WAY", size=11, fill=theme.scarlet, weight="700", spacing=2)
        + text(28, 80, ticket["title"], size=28, fill=theme.ink, weight="700")
        + text(28, 104, ticket["detail"], size=14, fill=theme.ink, italic=True)
        + text(28, 130, "ALL THE YOUNG DUDES WELCOME", size=9, fill=theme.muted_ink, spacing=1.5)
        + text(stub_cx, 52, "PLATFORM", size=10, fill=theme.parchment, weight="700", anchor="middle", spacing=2)
        + text(stub_cx, 94, "9¾", size=38, fill=theme.gold, weight="700", anchor="middle")
        + text(stub_cx, 120, "11 O'CLOCK", size=10, fill=theme.parchment, weight="700", anchor="middle", spacing=2)
    )
    return document(WIDTH, HEIGHT, body, title=f"Platform 9¾: {ticket['title']}, {ticket['detail']}", font=SERIF)
