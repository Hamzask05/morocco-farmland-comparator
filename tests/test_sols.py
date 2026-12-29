import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "web"))
from exporter_sols import note_sol, region


def test_sol_ideal():
    assert note_sol({"matiere": 2, "ph": 6.5, "nutriments": 20, "cailloux": 5}) == 100


def test_la_plus_basse_multiplie_la_moyenne_des_autres():
    # pH 8,2 : note 70 dans le tableau de la FAO ; carbone 0,8 % : 90
    assert note_sol({"matiere": 0.8, "ph": 8.2, "nutriments": 20, "cailloux": 5}) == pytest.approx(70 * (90 + 100 + 100) / 3 / 100)


def test_region_voisine_si_le_centre_est_en_mer():
    regions = {"ouest": [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]], "est": [[2, 0], [3, 0], [3, 1], [2, 1], [2, 0]]}
    assert region(0.5, 0.5, regions) == "ouest"
    assert region(3.2, 0.5, regions) == "est"
