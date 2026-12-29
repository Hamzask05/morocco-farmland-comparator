"""Définit le départ des pluies et le « faux départ ».

Les seuils sont des hypothèses de travail, à faire valider par un agronome.
"""
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Regle:
    debut: str = "10-01"  # premier jour où l'on envisage de semer (mois-jour)
    fin: str = "01-15"  # dernier jour possible
    pluie_mm: float = 20.0  # pluie cumulée qui déclenche le semis...
    sur_jours: int = 3  # ...sur ce nombre de jours
    jour_sec_mm: float = 1.0  # en dessous, le jour compte comme sec
    sec_jours: int = 15  # durée de sécheresse qui menace les semis
    horizon: int = 30  # période surveillée après le déclenchement


def campagnes_finies(fin: pd.Timestamp, regle: Regle = Regle()) -> range:
    """Campagnes dont toute la période surveillée est connue au jour `fin`, depuis 1981."""
    surveillee = pd.Timestamp(f"{fin.year}-{regle.fin}") + pd.Timedelta(days=regle.horizon)
    return range(1981, fin.year if fin >= surveillee else fin.year - 1)


def declencheurs(pluie: pd.Series, annee: int, regle: Regle = Regle()) -> pd.DatetimeIndex:
    """Jours de la campagne `annee` où la règle de pluie est remplie.

    N'utilise que la pluie connue à la date considérée.
    """
    cumul = pluie.rolling(regle.sur_jours).sum()
    fenetre = cumul[f"{annee}-{regle.debut}" : f"{annee + 1}-{regle.fin}"]
    return fenetre.index[fenetre >= regle.pluie_mm]


def plus_longue_seche(pluie: pd.Series, jour: pd.Timestamp, regle: Regle = Regle()) -> int | None:
    """Plus longue suite de jours secs après `jour`, ou None si les données manquent."""
    suite = pluie[jour + pd.Timedelta(days=1) : jour + pd.Timedelta(days=regle.horizon)]
    if len(suite) < regle.horizon:
        return None
    plus_long = courant = 0
    for mm in suite:
        courant = courant + 1 if mm < regle.jour_sec_mm else 0
        plus_long = max(plus_long, courant)
    return plus_long


def bilan(pluie: pd.Series, annees: range, regle: Regle = Regle()) -> pd.DataFrame:
    """Une ligne par campagne : premier déclenchement et faux départ éventuel."""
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
