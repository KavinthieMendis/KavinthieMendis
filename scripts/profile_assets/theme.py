"""Etheria Twilight colour tokens: every card carries its own night background."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    bg: str         # Etheria night: card background
    surface: str    # rows, terraces, ticket bodies
    ink: str        # dress cream: She-Ra dots, logos, titles
    gold: str       # costume gold: rays, plaques, VICTORY, borders
    gold_deep: str  # shading
    red: str        # cape red: accents, IN PROGRESS, ticket stubs
    red_deep: str   # cape shadow
    crystal: str    # sword gem, crystal highlights
    twilight: str   # spires, trees, secondary fills
    text: str       # body text
    muted: str      # secondary text, dotted lines, SECRET MISSION


ETHERIA = Theme(
    bg="#1c1230",
    surface="#2a1d45",
    ink="#fcf9ea",
    gold="#f0be4c",
    gold_deep="#b88026",
    red="#cf2026",
    red_deep="#9d292a",
    crystal="#cfe8f3",
    twilight="#70417f",
    text="#ece6f5",
    muted="#a99bc0",
)
