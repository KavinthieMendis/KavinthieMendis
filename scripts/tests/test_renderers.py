import re
import xml.etree.ElementTree as ET

import pytest

from profile_assets.hero import TRAILS, render_hero
from profile_assets.icons import Icon
from profile_assets.map import render_map
from profile_assets.mischief import render_header, render_row
from profile_assets.mixtape import render_mixtape
from profile_assets.motifs import moon_image
from profile_assets.owls import render_owls
from profile_assets.phases import render_phases
from profile_assets.theme import MOONY as T
from profile_assets.tickets import render_ticket

SQUARE = Icon("M0 0h24v24H0z", 24.0)
ICONS = {"sq": SQUARE}
NS = "{http://www.w3.org/2000/svg}"


def _parse(svg):
    return ET.fromstring(svg)


def _all_text(svg):
    return "".join(_parse(svg).itertext())


def _title(svg):
    return _parse(svg).find(f"{NS}title").text


def _size(svg):
    root = _parse(svg)
    return root.get("width"), root.get("height")


HERO = {
    "kicker": "Messrs Moony, Wormtail, Padfoot & Prongs present",
    "title": "Kavinthie Mendis",
    "role": "Final-year CS undergrad",
    "caption": ["Up to no good since 2023.", "I am Kavinthie."],
    "moon": {"cols": 20, "rows": 10, "gamma": 1.0},
}


def test_moon_image_is_a_deterministic_disc():
    a, b = moon_image(64), moon_image(64)
    assert a.tobytes() == b.tobytes()
    assert a.getpixel((0, 0))[3] == 0 and a.getpixel((32, 32))[3] == 255


def test_hero_is_a_moonlit_night_with_five_trails():
    svg = render_hero(HERO, T)
    _parse(svg)
    content = _all_text(svg)
    assert _size(svg) == ("860", "460")
    assert "KAVINTHIE MENDIS" in content and "MESSRS MOONY, WORMTAIL, PADFOOT & PRONGS PRESENT" in content
    assert "Up to no good since 2023." in content and "I am Kavinthie." in content
    assert 'id="moon"' in svg and 'id="castle"' in svg
    for name in ("Moony", "Padfoot", "Prongs", "Wormtail", "Kavinthie"):
        assert name in content
    assert len(TRAILS) == 5 and svg.count('class="step"') >= 5 * 6
    assert "prefers-reduced-motion" in svg
    assert 'class="rise"' not in svg            # no logo wall in the hero


def test_map_traces_the_path_through_rooms():
    card = {"title": "The path of Kavinthie Mendis",
            "stops": [{"room": "IIT", "note": "2023"}, {"room": "IFS R&D", "note": "2025 to 2026"},
                      {"room": "Final year", "note": "now"}],
            "banner": "Kavinthie Mendis"}
    svg = render_map(card, T)
    _parse(svg)       # R&D escaped
    content = _all_text(svg)
    assert "IFS R&D" in content and "Final year" in content and "Kavinthie Mendis" in content
    assert "THE PATH OF KAVINTHIE MENDIS" in content
    assert svg.count('class="room"') == 3 and 'class="step"' in svg
    assert "Georgia" in svg and T.parchment in svg


def test_mixtape_has_spinning_reels_and_numbered_tracks():
    sides = [
        {"name": "Side A", "holds": "Languages", "tools": [{"name": "Java", "icon": "sq"}, {"name": "Go", "icon": "sq"}]},
        {"name": "Side B", "holds": "Frameworks & data", "tools": [{"name": "JavaFX", "mono": "FX"}]},
        {"name": "Bonus", "holds": "Tools & cloud", "tools": [{"name": "Figma", "icon": "sq"}]},
    ]
    svg = render_mixtape(sides, ICONS, T)
    _parse(svg)
    content = _all_text(svg)
    assert "ALL THE YOUNG DEVS" in content
    for label in ("A1", "A2", "B1", "C1", "Java", "Go", "JavaFX", "Figma", "FRAMEWORKS & DATA"):
        assert label in content
    assert svg.count('class="reel"') == 2 and "@keyframes spin" in svg
    assert "4 TRACKS" in content


def test_owls_list_subjects_with_seals_and_no_grades():
    subjects = [{"subject": "Potions", "strength": "Integration", "evidence": "PL/SQL, Forms, Go & React"}]
    svg = render_owls(subjects, "Kavinthie Mendis", T)
    content = _all_text(svg)
    assert "ORDINARY WIZARDING LEVELS" in content and "Potions" in content and "Integration" in content
    assert "Kavinthie Mendis" in content
    assert svg.count('class="seal"') == 1
    for grade in ("Outstanding", "Exceeds Expectations", "Acceptable"):
        assert grade not in content


def test_phases_hide_a_paw_print():
    svg = render_phases(T)
    assert _size(svg) == ("860", "110")
    assert svg.count('class="phase"') == 9 and 'id="pawprint"' in svg
    assert "prefers-reduced-motion" in svg


def test_mischief_header_and_stamps():
    header = render_header("The Mischief Log", "Kavinthie Mendis · 4 entries", T)
    assert "THE MISCHIEF LOG" in _all_text(header)
    rows = {s: render_row({"number": 1, "title": "Dressify", "stack": "Java", "status": s}, T)
            for s in ("mischief managed", "up to no good", "under the cloak")}
    assert "MISCHIEF MANAGED" in _all_text(rows["mischief managed"]) and T.gold in rows["mischief managed"]
    assert "UP TO NO GOOD" in _all_text(rows["up to no good"]) and T.scarlet in rows["up to no good"]
    assert "UNDER THE CLOAK" in _all_text(rows["under the cloak"])
    assert "stroke-dasharray" in rows["under the cloak"]
    assert "No. 01" in _all_text(rows["up to no good"])
    assert _title(rows["up to no good"]) == "Mischief No. 01: Dressify (up to no good)"
    with pytest.raises(ValueError):
        render_row({"number": 1, "title": "x", "stack": "y", "status": "expelled"}, T)


def test_ticket_is_a_platform_nine_and_three_quarters_ticket():
    svg = render_ticket({"id": "email", "title": "Email", "detail": "send an owl"}, T)
    content = _all_text(svg)
    assert "Email" in content and "send an owl" in content
    assert "9¾" in content and "PLATFORM" in content and "ALL THE YOUNG DUDES WELCOME" in content
    assert _size(svg) == ("410", "150")
    assert re.search(r"Platform", _title(svg))
