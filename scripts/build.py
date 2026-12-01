"""Generate every README SVG from profile.yml.

Usage: python scripts/build.py [repo_root]
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import List

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from profile_assets.braille import dot_classes, dot_grid, topmost  # noqa: E402
from profile_assets.castle import render_castle  # noqa: E402
from profile_assets.forms import render_forms  # noqa: E402
from profile_assets.hero import render_hero  # noqa: E402
from profile_assets.icons import load_icon_paths  # noqa: E402
from profile_assets.quests import render_header, render_row  # noqa: E402
from profile_assets.sword import render_sword  # noqa: E402
from profile_assets.theme import ETHERIA as THEME  # noqa: E402
from profile_assets.tickets import render_ticket  # noqa: E402
from profile_assets.woods import render_woods  # noqa: E402


def build(root: Path) -> List[Path]:
    profile = yaml.safe_load((root / "profile.yml").read_text(encoding="utf-8"))
    hero = profile["hero"]
    photo = root / hero["portrait"]
    if not photo.exists():
        raise SystemExit(f"missing {hero['portrait']}: cut She-Ra out of the still first (see profile.yml)")

    icons = load_icon_paths(root / "assets" / "icons")
    out_dir = root / "assets"
    written: List[Path] = []

    def write(name: str, svg: str) -> None:
        path = out_dir / name
        path.write_text(svg, encoding="utf-8")
        written.append(path)

    cols, rows = hero["cols"], hero["rows"]
    # dots mark the light areas: the card is Etheria night
    grid = dot_grid(photo, cols, rows, invert=False, gamma=hero["gamma"], outline=hero.get("outline", False))
    write("hero.svg", render_hero(hero, grid, dot_classes(photo, cols, rows), topmost(photo, cols, rows), THEME))
    write("sword.svg", render_sword(profile["sword"], THEME))
    write("castle.svg", render_castle(profile["castle"], icons, THEME))
    write("forms.svg", render_forms(profile["forms"], THEME))
    write("woods.svg", render_woods(THEME))
    quests = profile["quests"]
    write("quests-header.svg", render_header(quests["title"], quests["subtitle"], THEME))
    for n, row in enumerate(quests["log"], start=1):
        write(f"quest-{n}.svg", render_row(row, THEME))
    for ticket in profile["tickets"]:
        write(f"ticket-{ticket['id']}.svg", render_ticket(ticket, THEME))
    return written


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    for p in build(root):
        print(p.relative_to(root))
