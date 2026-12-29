import numpy as np
import pandas as pd

from quand_semer.donnees import indices
from quand_semer.saison import bilan, campagnes_finies, declencheurs, plus_longue_seche


def pluie(evenements: dict[str, float]) -> pd.Series:
    s = pd.Series(0.0, index=pd.date_range("2000-09-01", "2001-03-31"))
    for jour, mm in evenements.items():
        s[jour] = mm
    return s


def test_faux_depart():
    b = bilan(pluie({"2000-10-10": 25}), range(2000, 2001)).loc[2000]
    assert b.depart == pd.Timestamp("2000-10-10")
    assert b.seche == 30 and b.faux_depart


def test_vrai_depart():
    regulier = {str(d.date()): 5 for d in pd.date_range("2000-10-12", "2000-11-20", freq="7D")}
    b = bilan(pluie({"2000-10-10": 25, **regulier}), range(2000, 2001)).loc[2000]
    assert b.seche == 6 and not b.faux_depart


def test_limite_quinze_jours_secs():
    s = pluie({"2000-10-10": 25, "2000-10-26": 5, "2000-11-05": 5})
    assert plus_longue_seche(s, pd.Timestamp("2000-10-10")) == 15
    assert bilan(s, range(2000, 2001)).loc[2000].faux_depart


def test_pluie_de_septembre_ignoree():
    assert len(declencheurs(pluie({"2000-09-20": 40}), 2000)) == 0


def test_donnees_manquantes_sans_verdict():
    s = pluie({"2000-10-10": 25})[:"2000-10-20"]
    assert plus_longue_seche(s, pd.Timestamp("2000-10-10")) is None


def test_le_declenchement_ne_regarde_pas_le_futur():
    s = pluie({"2000-10-10": 25})
    modifie = s.copy()
    modifie["2000-10-11":] = np.random.default_rng(0).uniform(0, 30, len(s["2000-10-11":]))
    assert declencheurs(s, 2000)[0] == declencheurs(modifie, 2000)[0]


def test_campagne_comptee_seulement_quand_elle_est_finie():
    # surveillance jusqu'au 14 février : 15 janvier + 30 jours
    assert campagnes_finies(pd.Timestamp("2027-02-13"))[-1] == 2025
    assert campagnes_finies(pd.Timestamp("2027-02-14"))[-1] == 2026


def test_point_de_grille():
    assert indices(33.0, -7.62) == (246, 276)
