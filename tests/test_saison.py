import numpy as np
import pandas as pd

from quand_semer.donnees import indices
from quand_semer.saison import bilan, campagnes_finies, declencheurs, plus_longue_seche


def pluie(evenements: dict[str, float]) -> pd.Series:
    s = pd.Series(0.0, index=pd.date_range("2000-09-01", "2001-03-31"))
    for jour, mm in evenements.items():
        s[jour] = mm
    return s


def test_false_start():
    b = bilan(pluie({"2000-10-10": 25}), range(2000, 2001)).loc[2000]
    assert b.depart == pd.Timestamp("2000-10-10")
    assert b.seche == 30 and b.faux_depart


def test_true_start():
    regulier = {str(d.date()): 5 for d in pd.date_range("2000-10-12", "2000-11-20", freq="7D")}
    b = bilan(pluie({"2000-10-10": 25, **regulier}), range(2000, 2001)).loc[2000]
    assert b.seche == 6 and not b.faux_depart


def test_fifteen_dry_days_is_the_limit():
    s = pluie({"2000-10-10": 25, "2000-10-26": 5, "2000-11-05": 5})
    assert plus_longue_seche(s, pd.Timestamp("2000-10-10")) == 15
    assert bilan(s, range(2000, 2001)).loc[2000].faux_depart


def test_september_rain_is_ignored():
    assert len(declencheurs(pluie({"2000-09-20": 40}), 2000)) == 0


def test_missing_data_gives_no_verdict():
    s = pluie({"2000-10-10": 25})[:"2000-10-20"]
    assert plus_longue_seche(s, pd.Timestamp("2000-10-10")) is None


def test_trigger_never_looks_at_the_future():
    s = pluie({"2000-10-10": 25})
    modifie = s.copy()
    modifie["2000-10-11":] = np.random.default_rng(0).uniform(0, 30, len(s["2000-10-11":]))
    assert declencheurs(s, 2000)[0] == declencheurs(modifie, 2000)[0]


def test_season_counts_only_once_finished():
    # watched until 14 February: 15 January + 30 days
    assert campagnes_finies(pd.Timestamp("2027-02-13"))[-1] == 2025
    assert campagnes_finies(pd.Timestamp("2027-02-14"))[-1] == 2026


def test_grid_point():
    assert indices(33.0, -7.62) == (246, 276)
