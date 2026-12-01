import shutil
from pathlib import Path

import pytest
import yaml
from PIL import Image

from build import build

REPO = Path(__file__).resolve().parents[2]
EXPECTED = ["hero", "sword", "castle", "forms", "woods", "quests-header", "quest-1", "quest-2", "quest-3", "quest-4",
            "ticket-linkedin", "ticket-email"]


def _fixture_repo(tmp_path, with_portrait=True):
    shutil.copy(REPO / "profile.yml", tmp_path / "profile.yml")
    shutil.copytree(REPO / "assets" / "icons", tmp_path / "assets" / "icons")
    (tmp_path / "assets" / "src").mkdir()
    if with_portrait:
        img = Image.new("RGBA", (40, 80), (0, 0, 0, 0))
        img.paste((240, 230, 200, 255), (10, 30, 30, 80))
        img.paste((240, 230, 200, 255), (12, 0, 16, 30))   # raised arm
        img.save(tmp_path / "assets" / "src" / "she-ra-cutout.png")
    return tmp_path


def test_build_writes_every_asset_once(tmp_path):
    names = sorted(p.name for p in build(_fixture_repo(tmp_path)))
    assert names == sorted(f"{stem}.svg" for stem in EXPECTED)


def test_build_is_deterministic(tmp_path):
    root = _fixture_repo(tmp_path)
    first = {p.name: p.read_bytes() for p in build(root)}
    second = {p.name: p.read_bytes() for p in build(root)}
    assert first == second


def test_missing_portrait_fails_clearly_and_writes_nothing(tmp_path):
    root = _fixture_repo(tmp_path, with_portrait=False)
    with pytest.raises(SystemExit) as err:
        build(root)
    assert "she-ra-cutout.png" in str(err.value)
    assert not list((root / "assets").glob("*.svg"))


def test_every_icon_slug_in_profile_is_vendored():
    profile = yaml.safe_load((REPO / "profile.yml").read_text(encoding="utf-8"))
    tools = [t for tier in profile["castle"] for t in tier["tools"]]
    assert "burst" not in profile["hero"]          # the hero is pure She-Ra, no logos
    for t in tools:
        assert ("icon" in t) != ("mono" in t), t
        if "icon" in t:
            assert (REPO / "assets" / "icons" / f"{t['icon']}.svg").exists(), t["icon"]


def test_every_vendored_icon_is_licensed():
    licences = (REPO / "assets" / "icons" / "LICENSES.md").read_text(encoding="utf-8")
    for f in (REPO / "assets" / "icons").glob("*.svg"):
        assert f.stem in licences, f.stem
