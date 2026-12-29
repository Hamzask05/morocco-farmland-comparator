"""Define the onset of the rains and the "false start".

The thresholds are working assumptions, still to be checked by an agronomist.
"""
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Regle:
    debut: str = "10-01"  # first day we consider sowing (month-day)
    fin: str = "01-15"  # last possible day
    pluie_mm: float = 20.0  # total rain that triggers sowing...
    sur_jours: int = 3  # ...over this many days
    jour_sec_mm: float = 1.0  # below this, the day counts as dry
    sec_jours: int = 15  # length of dry spell that threatens seedlings
    horizon: int = 30  # period watched after the trigger


def campagnes_finies(fin: pd.Timestamp, regle: Regle = Regle()) -> range:
    """Seasons whose whole watched period is known on day `fin`, since 1981."""
    surveillee = pd.Timestamp(f"{fin.year}-{regle.fin}") + pd.Timedelta(days=regle.horizon)
    return range(1981, fin.year if fin >= surveillee else fin.year - 1)


def declencheurs(pluie: pd.Series, annee: int, regle: Regle = Regle()) -> pd.DatetimeIndex:
    """Days of season `annee` when the rain rule is met.

    Only uses rain already known on the day itself.
    """
    cumul = pluie.rolling(regle.sur_jours).sum()
    fenetre = cumul[f"{annee}-{regle.debut}" : f"{annee + 1}-{regle.fin}"]
    return fenetre.index[fenetre >= regle.pluie_mm]


def plus_longue_seche(pluie: pd.Series, jour: pd.Timestamp, regle: Regle = Regle()) -> int | None:
    """Longest run of dry days after `jour`, or None if data is missing."""
    suite = pluie[jour + pd.Timedelta(days=1) : jour + pd.Timedelta(days=regle.horizon)]
    if len(suite) < regle.horizon:
        return None
    plus_long = courant = 0
    for mm in suite:
        courant = courant + 1 if mm < regle.jour_sec_mm else 0
        plus_long = max(plus_long, courant)
    return plus_long


def bilan(pluie: pd.Series, annees: range, regle: Regle = Regle()) -> pd.DataFrame:
    """One row per season: first trigger and false start, if any."""
    lignes = []
    for annee in annees:
        jours = declencheurs(pluie, annee, regle)
        if len(jours) == 0:
            lignes.append({"campagne": annee, "depart": None, "seche": None, "faux_depart": None})
            continue
        seche = plus_longue_seche(pluie, jours[0], regle)
        faux = None if seche is None else seche >= regle.sec_jours
        lignes.append({"campagne": annee, "depart": jours[0], "seche": seche, "faux_depart": faux})
    return pd.DataFrame(lignes).set_index("campagne")
