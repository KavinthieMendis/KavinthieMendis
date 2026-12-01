from profile_assets.theme import MOONY


def test_moony_midnight_tokens():
    assert MOONY.night == "#141824" and MOONY.parchment == "#f1e6c8" and MOONY.ink == "#3a2717"
    assert MOONY.scarlet == "#8e1b1b" and MOONY.gold == "#d9a441" and MOONY.moon == "#f2ecd9"
