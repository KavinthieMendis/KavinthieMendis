"""Load vendored logo SVGs and draw one: the logo if vendored, otherwise a monogram medallion."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, NamedTuple, Optional

from .svg import esc, num
from .theme import Theme

_PATH_RE = re.compile(r'<path[^>]*\sd="([^"]+)"')
_VIEWBOX_RE = re.compile(r'viewBox="0 0 ([\d.]+) [\d.]+"')


class Icon(NamedTuple):
    d: str        # every <path d> in the file, joined
    box: float    # viewBox width (Simple Icons 24, Devicon 128)


def load_icon_paths(icon_dir: Path) -> Dict[str, Icon]:
    """Map slug -> Icon for every <slug>.svg in icon_dir."""
    out = {}
    for f in sorted(icon_dir.glob("*.svg")):
        src = f.read_text(encoding="utf-8")
        paths = _PATH_RE.findall(src)
        if paths:
            box = _VIEWBOX_RE.search(src)
            out[f.stem] = Icon("".join(paths), float(box.group(1)) if box else 24.0)
    return out


def draw_logo(icon: Optional[Icon], mono: str, cx: float, cy: float, size: float, theme: Theme,
              cls: str = "", style: str = "", fill: str = "") -> str:
    """Logo (or monogram) centred on (cx, cy), size px square, in fill (default: moon)."""
    colour = fill or theme.moon
    extra = (f' class="{cls}"' if cls else "") + (f' style="{style}"' if style else "")
    if icon:
        scale = size / icon.box
        return (
            f'<g{extra}><path transform="translate({num(cx - size / 2)} {num(cy - size / 2)}) scale({num(scale)})" '
            f'd="{icon.d}" fill="{colour}"/></g>'
        )
    r = size / 2
    return (
        f'<g{extra}><circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r - 1)}" fill="none" stroke="{colour}" '
        f'stroke-width="2"/><text x="{num(cx)}" y="{num(cy + size * 0.16)}" font-size="{num(size * 0.42)}" '
        f'font-weight="700" text-anchor="middle" fill="{colour}">{esc(mono)}</text></g>'
    )
