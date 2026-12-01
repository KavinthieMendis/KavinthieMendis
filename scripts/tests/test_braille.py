import numpy as np
from PIL import Image

from profile_assets.braille import CELL_H, CELL_W, DOT_X, DOT_Y, dot_grid, dot_rows, topmost


def _png(tmp_path, rgba, size=(40, 40)):
    path = tmp_path / "p.png"
    Image.new("RGBA", size, rgba).save(path)
    return path


def test_transparent_image_has_no_dots(tmp_path):
    grid = dot_grid(_png(tmp_path, (255, 255, 255, 0)), 10, 5, invert=False)
    assert grid.shape == (20, 20)
    assert not grid.any()


def test_white_subject_gives_dots_for_dark_card_and_none_when_inverted(tmp_path):
    path = tmp_path / "half.png"
    img = Image.new("RGBA", (40, 40), (0, 0, 0, 255))
    img.paste((255, 255, 255, 255), (0, 0, 20, 40))
    img.save(path)
    light = dot_grid(path, 10, 5, invert=False)
    dark = dot_grid(path, 10, 5, invert=True)
    assert light[:, :8].all() and not light[:, 12:].any()
    assert dark[:, 12:].all() and not dark[:, :8].any()


def test_outline_marks_silhouette_edge_but_not_the_feet(tmp_path):
    path = tmp_path / "black.png"
    Image.new("RGBA", (40, 40), (0, 0, 0, 255)).save(path)
    edged = dot_grid(path, 10, 5, invert=False, outline=True)
    assert edged[0].all() and edged[:, 0].all() and edged[:, -1].all()
    assert not edged[-1, 5] and not edged[5, 5]


def test_dot_rows_positions_follow_braille_cells():
    grid = np.zeros((8, 4), dtype=bool)
    grid[0, 0] = True
    grid[7, 3] = True
    rows = dot_rows(grid, 10, 20)
    assert rows[0] == f"M{10 + DOT_X[0]:g} {20 + DOT_Y[0]:g}h0"
    assert rows[1] == f"M{10 + CELL_W + DOT_X[1]:g} {20 + CELL_H + DOT_Y[3]:g}h0"


def test_topmost_finds_the_raised_fist(tmp_path):
    # body block, with a thin arm raised above it on the left
    path = tmp_path / "pose.png"
    img = Image.new("RGBA", (40, 60), (0, 0, 0, 0))
    img.paste((240, 230, 200, 255), (10, 20, 34, 60))   # body
    img.paste((240, 230, 200, 255), (12, 0, 16, 20))    # arm, fist at the very top
    img.save(path)
    gx, gy = topmost(path, 20, 15)
    grid = dot_grid(path, 20, 15, invert=False)
    assert gy == 0 or not grid[:gy].any()
    assert gx < grid.shape[1] / 2      # the arm is on the left of the body


def test_topmost_of_empty_image_is_origin(tmp_path):
    assert topmost(_png(tmp_path, (0, 0, 0, 0)), 10, 5) == (0, 0)


def test_dot_classes_split_cape_red_hair_gold_and_dress_cream(tmp_path):
    from profile_assets.braille import GOLD, INK, RED, dot_classes
    path = tmp_path / "c.png"
    img = Image.new("RGBA", (30, 10), (0, 0, 0, 255))
    img.paste((207, 32, 38, 255), (0, 0, 10, 10))      # cape red
    img.paste((240, 190, 76, 255), (10, 0, 20, 10))    # costume gold
    img.paste((252, 249, 234, 255), (20, 0, 30, 10))   # dress cream
    img.save(path)
    c = dot_classes(path, 15, 5)
    assert c[10, 3] == RED and c[10, 15] == GOLD and c[10, 26] == INK


def test_dot_grid_accepts_a_pil_image():
    img = Image.new("RGBA", (40, 40), (0, 0, 0, 255))
    img.paste((255, 255, 255, 255), (0, 0, 20, 40))
    grid = dot_grid(img, 10, 5, invert=False)
    assert grid[:, :8].all() and not grid[:, 12:].any()
