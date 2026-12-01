"""Rules for everything that ends up on the public profile."""
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from profile_assets.svg import CHAR_W

REPO = Path(__file__).resolve().parents[2]
NS = "{http://www.w3.org/2000/svg}"
PHONE = re.compile(r"\+94|\b0?7\d[ -]?\d{3}[ -]?\d{4}\b|\b7\d{8}\b")
PRIVATE = ("Rajeiha", "Bandara", "principal@", "Musaeus", "NIC", "Colombo 7")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def _readme():
    return (REPO / "README.md").read_text(encoding="utf-8")


def _svgs():
    return sorted((REPO / "assets").glob("*.svg"))


def _public_text():
    yield "README.md", _readme()
    yield "profile.yml", (REPO / "profile.yml").read_text(encoding="utf-8")
    for svg in _svgs():
        yield svg.name, svg.read_text(encoding="utf-8")


def _tracked():
    out = subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True, check=True)
    return out.stdout.splitlines()


def test_no_em_dashes_anywhere_public():
    for name, body in _public_text():
        assert "—" not in body, name


def test_no_phone_number_or_private_details():
    for name, body in _public_text():
        assert not PHONE.search(body), name
        for word in PRIVATE:
            assert word not in body, (name, word)


def test_no_stills_cv_or_working_docs_tracked():
    tracked = _tracked()
    assert not [f for f in tracked if f.startswith(("assets/src/", "docs/"))]
    assert not [f for f in tracked if f.lower().endswith((".pdf", ".docx", ".jpg", ".jpeg", ".png", ".webp"))]
    assert not [f for f in tracked if "MASTER_PROMPT" in f]


def test_every_svg_parses_and_has_a_title():
    for svg in _svgs():
        root = ET.fromstring(svg.read_text(encoding="utf-8"))
        assert root.find(f"{NS}title") is not None, svg.name


def test_text_stays_inside_each_svg():
    """Monospace estimate of every text line's extent must sit inside the viewBox."""
    for svg in _svgs():
        root = ET.fromstring(svg.read_text(encoding="utf-8"))
        width = float(root.get("width"))
        for t in root.iter(f"{NS}text"):
            if t.get("x") is None:
                continue       # textPath labels
            value = "".join(t.itertext())
            size = float(t.get("font-size"))
            w = len(value) * (size * CHAR_W + float(t.get("letter-spacing") or 0))
            x = float(t.get("x"))
            left = {"middle": x - w / 2, "end": x - w}.get(t.get("text-anchor"), x)
            assert left >= 4 and left + w <= width - 4, (svg.name, value)


def test_readme_uses_every_asset_and_only_existing_ones():
    readme = _readme()
    used = set(re.findall(r'src="(assets/[^"]+)"', readme))
    on_disk = {f"assets/{p.name}" for p in _svgs()}
    assert used == on_disk


def test_readme_headings_have_no_emoji_and_anchors_resolve():
    readme = _readme()
    headings = re.findall(r"^#{1,6} (.+)$", readme, flags=re.M)
    assert headings
    slugs = set()
    for h in headings:
        assert not EMOJI.search(h), h
        slugs.add(re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-"))
    for anchor in re.findall(r'href="#([^"]+)"|\]\(#([^)]+)\)', readme):
        target = anchor[0] or anchor[1]
        assert target in slugs, target


def test_linked_images_have_no_inner_whitespace():
    for m in re.finditer(r"<a [^>]*>(.*?)</a>", _readme(), flags=re.S):
        inner = m.group(1)
        if "<img" in inner:
            assert inner.startswith("<img") and inner.endswith(">"), inner


def test_details_summary_is_the_oath_and_reveals_the_paw_print():
    readme = _readme()
    summary = re.search(r"<summary>(.*?)</summary>", readme, flags=re.S).group(1)
    assert "<img" not in summary and "<picture" not in summary
    assert "I solemnly swear that I am up to no good" in summary
    phases = (REPO / "assets" / "phases.svg").read_text(encoding="utf-8")
    assert 'id="pawprint"' in phases
    reveal = readme.split("</summary>")[1].split("</details>")[0]
    assert "paw print" in reveal and "Mischief managed" in reveal


def test_no_she_ra_leftovers():
    for name, body in _public_text():
        for word in ("She-Ra", "Grayskull", "Etheria", "Rebellion"):
            assert word not in body, (name, word)


def test_no_github_phone_in_alt_and_every_image_has_alt():
    for tag in re.findall(r"<img [^>]*>", _readme()):
        assert 'alt="' in tag, tag
