"""'The Marauder's Map': a folded parchment with ink rooms and one trail of footprints through them."""
from __future__ import annotations

from typing import Dict, List

from .motifs import banner, trail
from .svg import SERIF, document, num, text

WIDTH, HEIGHT = 860, 300
ROOM_W, ROOM_Y, ROOM_H = 196, 96, 150

STYLE = (
    ".step{opacity:0;animation:step 8s linear infinite}"
    "@keyframes step{0%{opacity:0}3%{opacity:.85}65%{opacity:.85}80%,100%{opacity:0}}"
    "@media (prefers-reduced-motion:reduce){.step{animation:none;opacity:.85}}"
)


def parchment(width: int, height: int, theme) -> str:
    """Parchment card with an inner shade and two fold creases."""
    folds = "".join(f'<line x1="{num(width * k / 3)}" y1="6" x2="{num(width * k / 3)}" y2="{height - 6}" '
                    f'stroke="{theme.ink}" stroke-opacity=".12" stroke-width="1.5"/>' for k in (1, 2))
    return (f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="{theme.parchment}" '
            f'stroke="{theme.ink}" stroke-opacity=".5"/>'
            f'<rect x="7" y="7" width="{width - 14}" height="{height - 14}" rx="10" fill="none" '
            f'stroke="{theme.parchment_2}" stroke-width="6"/>' + folds)


def render_map(card: Dict, theme) -> str:
    """card = {title, stops: [{room, note}], banner}."""
    stops = card["stops"]
    gap = (WIDTH - 2 * 44 - len(stops) * ROOM_W) / max(len(stops) - 1, 1)
    xs = [44 + i * (ROOM_W + gap) for i in range(len(stops))]
    mid = ROOM_Y + ROOM_H / 2
    parts: List[str] = [parchment(WIDTH, HEIGHT, theme),
                        text(WIDTH / 2, 38, "Messrs Moony, Wormtail, Padfoot and Prongs are proud to present",
                             size=12, fill=theme.muted_ink, anchor="middle", italic=True),
                        text(WIDTH / 2, 68, card["title"].upper(), size=22, fill=theme.ink, weight="700",
                             anchor="middle", spacing=2)]
    # corridors between the rooms: double ink lines
    for a, b in zip(xs, xs[1:]):
        x1, x2 = a + ROOM_W, b
        parts.append(f'<path d="M{num(x1)} {num(mid - 16)}H{num(x2)}M{num(x1)} {num(mid + 16)}H{num(x2)}" '
                     f'stroke="{theme.ink}" stroke-width="1.6"/>')
    for x, stop in zip(xs, stops):
        half = ROOM_H / 2 - 16
        walls = (f"M{num(x)} {num(ROOM_Y + half)}V{num(ROOM_Y)}H{num(x + ROOM_W)}V{num(ROOM_Y + half)}"
                 f"M{num(x + ROOM_W)} {num(ROOM_Y + half + 32)}V{num(ROOM_Y + ROOM_H)}H{num(x)}"
                 f"V{num(ROOM_Y + half + 32)}")
        stairs = "".join(f"M{num(x + ROOM_W - 34 + k * 6)} {num(ROOM_Y + ROOM_H - 6)}v-22" for k in range(5))
        parts.append(f'<g class="room"><rect x="{num(x)}" y="{ROOM_Y}" width="{ROOM_W}" height="{ROOM_H}" '
                     f'fill="{theme.parchment_2}" fill-opacity=".45"/>'
                     f'<path d="{walls}" fill="none" stroke="{theme.ink}" stroke-width="1.8"/>'
                     f'<path d="{stairs}" stroke="{theme.ink}" stroke-opacity=".35" stroke-width="1.2"/>'
                     + text(x + ROOM_W / 2, ROOM_Y + 26, stop["room"], size=15, fill=theme.ink, weight="700",
                            anchor="middle")
                     + text(x + ROOM_W / 2, ROOM_Y + 46, stop["note"], size=12, fill=theme.muted_ink,
                            anchor="middle", italic=True)
                     + "</g>")
    start = (xs[0] + 20, mid + 34)
    end = (xs[-1] + ROOM_W / 2 - 30, mid + 30)
    steps, last = trail("shoe", start, ((start[0] + end[0]) / 2, mid - 30), end, 22, 1.3, theme.ink)
    parts.append(steps)
    parts.append(banner(last[0] + 14, last[1] - 4, card["banner"], fill=theme.parchment, ink=theme.ink, size=11))
    alt = (f"{card['title']}, drawn as a parchment map: footprints walk through "
           + ", then ".join(f"{s['room']} ({s['note']})" for s in stops) + f", ending at {card['banner']}.")
    return document(WIDTH, HEIGHT, "".join(parts), title=alt, style=STYLE, font=SERIF)
