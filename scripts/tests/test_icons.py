from profile_assets.icons import Icon, draw_logo, load_icon_paths
from profile_assets.theme import ETHERIA


def test_load_reads_viewbox_and_joins_all_paths(tmp_path):
    (tmp_path / "a.svg").write_text('<svg viewBox="0 0 24 24"><path d="M0 0h1"/><path d="M2 2h1"/></svg>')
    (tmp_path / "b.svg").write_text('<svg viewBox="0 0 128 128"><path fill="x" d="M0 0h9"/></svg>')
    icons = load_icon_paths(tmp_path)
    assert icons["a"] == Icon("M0 0h1M2 2h1", 24.0)
    assert icons["b"] == Icon("M0 0h9", 128.0)


def test_draw_logo_scales_by_viewbox_and_falls_back_to_monogram():
    big = draw_logo(Icon("M0 0h9", 128.0), "PW", 50, 50, 32, ETHERIA)
    assert "scale(0.25)" in big and ETHERIA.ink in big
    mono = draw_logo(None, "FX", 10, 10, 24, ETHERIA)
    assert "<circle" in mono and ">FX<" in mono
    gold = draw_logo(None, "Tk", 10, 10, 24, ETHERIA, fill=ETHERIA.gold)
    assert ETHERIA.gold in gold
