"""Prépare les données de la page web : python web/exporter.py

La règle du faux départ reste dans saison.py : ici, on ne fait que mettre en forme.
"""
import json
from pathlib import Path

import pandas as pd

from quand_semer.__main__ import ZONES
from quand_semer.donnees import serie
from quand_semer.saison import Regle, bilan, campagnes_finies

DOSSIER = Path(__file__).parent


def debut_seche(pluie: pd.Series, depart: pd.Timestamp, longueur: int, regle: Regle) -> pd.Timestamp:
    """Premier jour de la plus longue suite de jours secs après le départ."""
    suite = pluie[depart + pd.Timedelta(days=1) : depart + pd.Timedelta(days=regle.horizon)]
    secs = (suite < regle.jour_sec_mm).rolling(longueur).sum()
    return secs.index[secs == longueur][0] - pd.Timedelta(days=longueur - 1)


def campagnes(pluie: pd.Series, regle: Regle = Regle()) -> list[dict]:
    lignes = []
    for annee, b in bilan(pluie, campagnes_finies(pluie.index[-1], regle), regle).iterrows():
        origine = pd.Timestamp(f"{annee}-{regle.debut}")
        fin = pd.Timestamp(f"{annee + 1}-{regle.fin}") + pd.Timedelta(days=regle.horizon)
        ligne = {"annee": annee, "pluie": pluie[origine:fin].round(1).tolist()}
        if pd.notna(b.depart):
            ligne["depart"] = (b.depart - origine).days
        if pd.notna(b.seche):
            ligne["seche"] = int(b.seche)
            ligne["faux"] = bool(b.faux_depart)
            if b.seche > 0:
                ligne["debut_seche"] = (debut_seche(pluie, b.depart, int(b.seche), regle) - origine).days
        lignes.append(ligne)
    return lignes


if __name__ == "__main__":
    zones = {nom: campagnes(serie("PRECTOTCORR", *point)) for nom, point in ZONES.items()}
    texte = json.dumps(zones, ensure_ascii=False, separators=(",", ":"))
    (DOSSIER / "campagnes.js").write_text(f"const ZONES = {texte};\n", encoding="utf-8")
    for nom, lignes in zones.items():
        print(nom, ":", sum(l.get("faux", False) for l in lignes), "faux départs")
