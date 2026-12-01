"""Generate every README SVG from profile.yml. Stale SVGs in assets/ are removed first.

Usage: python scripts/build.py [repo_root]
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import List

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from profile_assets.hero import render_hero  # noqa: E402
from profile_assets.icons import load_icon_paths  # noqa: E402
from profile_assets.map import render_map  # noqa: E402
from profile_assets.mischief import render_header, render_row  # noqa: E402
from profile_assets.mixtape import render_mixtape  # noqa: E402
from profile_assets.owls import render_owls  # noqa: E402
from profile_assets.phases import render_phases  # noqa: E402
from profile_assets.theme import MOONY as THEME  # noqa: E402
from profile_assets.tickets import render_ticket  # noqa: E402


def build(root: Path) -> List[Path]:
    profile = yaml.safe_load((root / "profile.yml").read_text(encoding="utf-8"))
    icons = load_icon_paths(root / "assets" / "icons")
    out_dir = root / "assets"
    for stale in out_dir.glob("*.svg"):
        stale.unlink()
    written: List[Path] = []

    def write(name: str, svg: str) -> None:
        path = out_dir / name
        path.write_text(svg, encoding="utf-8")
        written.append(path)

    write("hero.svg", render_hero(profile["hero"], THEME))
    write("map.svg", render_map(profile["map"], THEME))
    write("mixtape.svg", render_mixtape(profile["mixtape"], icons, THEME))
    write("owls.svg", render_owls(profile["owls"]["subjects"], profile["owls"]["candidate"], THEME))
    write("phases.svg", render_phases(THEME))
    log = profile["mischief"]
    write("mischief-header.svg", render_header(log["title"], log["subtitle"], THEME))
    for n, row in enumerate(log["log"], start=1):
        write(f"mischief-{n}.svg", render_row(row, THEME))
    for ticket in profile["tickets"]:
        write(f"ticket-{ticket['id']}.svg", render_ticket(ticket, THEME))
    return written


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    for p in build(root):
        print(p.relative_to(root))
