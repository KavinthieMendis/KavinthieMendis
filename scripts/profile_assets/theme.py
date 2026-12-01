"""Moony Midnight colour tokens: night cards and parchment cards, each carrying its own background."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    night: str        # night cards: hero, mixtape, moon phases
    night_2: str      # surfaces on night cards
    parchment: str    # map cards: map, O.W.L.s, mischief log, tickets
    parchment_2: str  # rows and folds on parchment
    ink: str          # map ink
    moon: str         # moon dots, logos and titles on night
    scarlet: str      # stamps, stubs, UP TO NO GOOD
    gold: str         # MISCHIEF MANAGED, plaques, lit windows
    mustard: str      # 70s accent
    rust: str         # 70s accent
    text: str         # body text on night
    muted: str        # secondary text on night
    muted_ink: str    # secondary text on parchment, UNDER THE CLOAK


MOONY = Theme(
    night="#141824",
    night_2="#222842",
    parchment="#f1e6c8",
    parchment_2="#e4d3a8",
    ink="#3a2717",
    moon="#f2ecd9",
    scarlet="#8e1b1b",
    gold="#d9a441",
    mustard="#c98a1b",
    rust="#b4532a",
    text="#ece6d6",
    muted="#8b93a7",
    muted_ink="#8a7556",
)
