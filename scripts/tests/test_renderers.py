import re
import xml.etree.ElementTree as ET

import numpy as np
import pytest

from profile_assets.castle import render_castle
from profile_assets.forms import render_forms
from profile_assets.hero import burst_point, fist_point, render_hero
from profile_assets.icons import Icon
from profile_assets.quests import render_header, render_row
from profile_assets.theme import ETHERIA as T
from profile_assets.tickets import render_ticket
from profile_assets.woods import render_woods

SQUARE = Icon("M0 0h24v24H0z", 24.0)
ICONS = {"sq": SQUARE}
NS = "{http://www.w3.org/2000/svg}"


def _parse(svg):
    return ET.fromstring(svg)


def _all_text(svg):
    return "".join(_parse(svg).itertext())


def _title(svg):
    return _parse(svg).find(f"{NS}title").text


HERO_CARD = {
    "title": "Kavinthie Mendis",
    "kicker": "Etheria · Great Rebellion",
    "role": "Final-year CS undergrad",
    "caption": ["For the honor of Grayskull!", "I am Kavinthie."],
}


def _hero(tip=(10, 0)):
    grid = np.zeros((104, 54), dtype=bool)   # 26 braille rows x 27 cols
    grid[0, 10] = True
    grid[60:, 20:40] = True
    classes = np.zeros_like(grid, dtype=np.uint8)
    classes[60:70, 20:40] = 2                # a red cape band
    return render_hero(HERO_CARD, grid, classes, tip, T)


def test_hero_is_a_transformation_scene_not_a_logo_wall():
    svg = _hero()
    content = _all_text(svg)
    assert "KAVINTHIE MENDIS" in content and "ETHERIA · GREAT REBELLION" in content
    assert "For the honor of Grayskull!" in content and "I am Kavinthie." in content
    assert svg.count('class="ray"') == 8
    assert 'class="rise"' not in svg                 # no logos ride the rays
    assert 'id="gem"' in svg and 'id="blade"' in svg and 'id="spires"' in svg
    assert 'id="lookee"' in svg                      # the hidden star
    assert "prefers-reduced-motion" in svg
    for colour in (T.bg, T.gold, T.ink, T.red, T.crystal):
        assert colour in svg


def test_hero_is_860_by_460():
    root = _parse(_hero())
    assert root.get("width") == "860" and root.get("height") == "460"


def test_hero_burst_sits_on_the_sword_above_the_fist():
    svg = _hero(tip=(10, 0))
    fx, fy = fist_point((10, 0))
    bx, by = burst_point((10, 0))
    assert bx == fx and by < fy
    first = re.search(r'class="ray"[^>]*d="M([\d.]+) ([\d.]+)', svg)
    assert abs(float(first.group(1)) - bx) < 40 and abs(float(first.group(2)) - by) < 40
    assert burst_point((30, 0))[0] > bx


def test_castle_has_three_plaques_and_counts_tools():
    tiers = [
        {"name": "Languages", "tools": [{"name": "A", "icon": "sq"}, {"name": "B", "icon": "sq"}]},
        {"name": "Frameworks & data", "tools": [{"name": "C", "mono": "C"}]},
        {"name": "Tools & cloud", "tools": [{"name": "D", "icon": "sq"}]},
    ]
    svg = render_castle(tiers, ICONS, T)
    content = _all_text(svg)
    for label in ("LANGUAGES", "FRAMEWORKS & DATA", "TOOLS & CLOUD", "4 TOOLS"):
        assert label in content
    assert all(n in content for n in "ABCD")
    assert "The Crystal Castle" in _title(svg)


def test_forms_draw_one_card_per_form_and_reject_unknown_forms():
    forms = [{"form": f, "title": f"T{i}", "detail": ["line one", "line two"]}
             for i, f in enumerate(("shield", "rope", "helmet", "boomerang", "parachute"))]
    svg = render_forms(forms, T)
    content = _all_text(svg)
    for word in ("SHIELD", "ROPE", "HELMET", "BOOMERANG", "PARACHUTE", "T0", "T4", "line two"):
        assert word in content
    assert svg.count('class="card"') == 5
    with pytest.raises(ValueError):
        render_forms([{"form": "laser", "title": "x", "detail": []}], T)


def test_woods_is_a_dotted_tree_line_with_sparkles():
    svg = render_woods(T)
    root = _parse(svg)
    assert root.get("width") == "860" and root.get("height") == "110"
    assert 'id="trees"' in svg and 'class="tw' in svg and "prefers-reduced-motion" in svg


def test_quest_header_and_status_stamps():
    header = render_header("Quests of the Great Rebellion", "Kavinthie Mendis · 4 quests", T)
    assert "QUESTS OF THE GREAT REBELLION" in _all_text(header)
    rows = {s: render_row({"number": 1, "title": "Dressify", "stack": "Java", "status": s}, T)
            for s in ("victory", "in progress", "secret mission")}
    assert "VICTORY" in _all_text(rows["victory"]) and T.gold in rows["victory"]
    assert "IN PROGRESS" in _all_text(rows["in progress"]) and T.red in rows["in progress"]
    assert "SECRET MISSION" in _all_text(rows["secret mission"])
    assert "stroke-dasharray" in rows["secret mission"] and "stroke-dasharray" not in rows["victory"]
    assert "Quest 01" in _all_text(rows["victory"])
    assert _title(rows["victory"]) == "Quest 01: Dressify (victory)"
    with pytest.raises(ValueError):
        render_row({"number": 1, "title": "x", "stack": "y", "status": "lost"}, T)


def test_ticket_has_wings_and_whispering_woods_stub():
    svg = render_ticket({"id": "email", "title": "Email", "detail": "send word by Kowl"}, T)
    content = _all_text(svg)
    assert "Email" in content and "send word by Kowl" in content
    assert "MEET AT" in content and "WHISPERING" in content and "WOODS" in content
    assert 'id="wings"' in svg
    root = _parse(svg)
    assert root.get("width") == "410" and root.get("height") == "150"


def test_secret_of_the_sword_card_has_two_identities():
    from profile_assets.sword import render_sword
    card = {"day": {"name": "Adora", "lines": ["Final-year CS", "at IIT"]},
            "sword": {"name": "She-Ra", "lines": ["Trainee engineer", "IFS R&D"]}}
    svg = render_sword(card, T)
    content = _all_text(svg)
    assert "BY DAY" in content and "BY THE SWORD" in content
    assert "Final-year CS" in content and "IFS R&D" in content
    assert "The Secret of the Sword" in _title(svg)


def test_hero_sparkles_stay_off_the_title_block():
    from profile_assets.hero import TITLE_BOX
    svg = _hero()
    for x, y in re.findall(r'<circle[^>]*cx="([\d.]+)" cy="([\d.]+)" r="[\d.]+" fill="#fcf9ea"', svg):
        x, y = float(x), float(y)
        assert not (TITLE_BOX[0] <= x <= TITLE_BOX[2] and TITLE_BOX[1] <= y <= TITLE_BOX[3])
