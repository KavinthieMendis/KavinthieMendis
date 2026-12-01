import shutil
from pathlib import Path

import yaml

from build import build

REPO = Path(__file__).resolve().parents[2]
EXPECTED = ["hero", "map", "mixtape", "owls", "phases", "mischief-header", "mischief-1", "mischief-2",
            "mischief-3", "mischief-4", "ticket-linkedin", "ticket-email"]


def _fixture_repo(tmp_path):
    shutil.copy(REPO / "profile.yml", tmp_path / "profile.yml")
    shutil.copytree(REPO / "assets" / "icons", tmp_path / "assets" / "icons")
    return tmp_path


def test_build_needs_no_source_images_and_writes_every_asset_once(tmp_path):
    names = sorted(p.name for p in build(_fixture_repo(tmp_path)))
    assert names == sorted(f"{stem}.svg" for stem in EXPECTED)


def test_build_is_deterministic(tmp_path):
    root = _fixture_repo(tmp_path)
    first = {p.name: p.read_bytes() for p in build(root)}
    second = {p.name: p.read_bytes() for p in build(root)}
    assert first == second


def test_build_removes_stale_svgs(tmp_path):
    root = _fixture_repo(tmp_path)
    (root / "assets" / "castle.svg").write_text("<svg/>")
    build(root)
    assert not (root / "assets" / "castle.svg").exists()


def test_every_icon_slug_in_profile_is_vendored():
    profile = yaml.safe_load((REPO / "profile.yml").read_text(encoding="utf-8"))
    tools = [t for side in profile["mixtape"] for t in side["tools"]]
    assert len(tools) == 18
    for t in tools:
        assert ("icon" in t) != ("mono" in t), t
        if "icon" in t:
            assert (REPO / "assets" / "icons" / f"{t['icon']}.svg").exists(), t["icon"]


def test_every_vendored_icon_is_licensed():
    licences = (REPO / "assets" / "icons" / "LICENSES.md").read_text(encoding="utf-8")
    for f in (REPO / "assets" / "icons").glob("*.svg"):
        assert f.stem in licences, f.stem
