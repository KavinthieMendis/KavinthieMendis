"""'Ride with the Rebellion' passes for the contact links: night body, cape-red stub with wings."""
from __future__ import annotations

from typing import Dict

from .motifs import wings
from .svg import document, text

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
        f'<rect x="4" y="4" width="{WIDTH - 8}" height="{HEIGHT - 8}" rx="12" fill="{theme.bg}"/>'
        f'<g clip-path="url(#c-{tid})"><rect x="{PERF_X}" y="4" width="{WIDTH - PERF_X}" height="{HEIGHT - 8}" '
        f'fill="{theme.red}"/></g>'
        f'<rect x="4" y="4" width="{WIDTH - 8}" height="{HEIGHT - 8}" rx="12" fill="none" stroke="{theme.gold}" '
        f'stroke-width="1.5"/>'
        f'<line x1="{PERF_X}" y1="{4 + NOTCH_R}" x2="{PERF_X}" y2="{HEIGHT - 4 - NOTCH_R}" stroke="{theme.ink}" '
        f'stroke-width="1.5" stroke-dasharray="4 5"/></g>'
        + wings(stub_cx, 38, 62, theme.ink)
        + text(28, 38, "RIDE WITH THE REBELLION", size=11, fill=theme.gold, weight="800", spacing=2)
        + text(28, 80, ticket["title"], size=28, fill=theme.ink, weight="800")
        + text(28, 104, ticket["detail"], size=13, fill=theme.text)
        + text(28, 130, "BRIGHT MOON · ALL REBELS WELCOME", size=9, fill=theme.muted, spacing=1)
        + text(stub_cx, 82, "MEET AT", size=10, fill=theme.ink, weight="700", anchor="middle", spacing=2)
        + text(stub_cx, 104, "WHISPERING", size=13, fill=theme.ink, weight="800", anchor="middle", spacing=1)
        + text(stub_cx, 122, "WOODS", size=11, fill=theme.ink, weight="700", anchor="middle", spacing=3)
    )
    return document(WIDTH, HEIGHT, body, title=f"Ride with the Rebellion: {ticket['title']}, {ticket['detail']}")
