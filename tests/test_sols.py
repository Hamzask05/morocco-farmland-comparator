import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "web"))
from exporter_sols import note_sol, region


def test_ideal_soil():
    assert note_sol({"matiere": 2, "ph": 6.5, "nutriments": 20, "cailloux": 5}) == 100


def test_lowest_score_multiplies_the_mean_of_the_others():
    # pH 8.2 scores 70 in the FAO table; carbon 0.8% scores 90
    assert note_sol({"matiere": 0.8, "ph": 8.2, "nutriments": 20, "cailloux": 5}) == pytest.approx(70 * (90 + 100 + 100) / 3 / 100)


def test_nearest_region_when_the_centre_is_at_sea():
    regions = {"ouest": [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]], "est": [[2, 0], [3, 0], [3, 1], [2, 1], [2, 0]]}
    assert region(0.5, 0.5, regions) == "ouest"
    assert region(3.2, 0.5, regions) == "est"
