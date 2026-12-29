"""Prépare la carte : python web/exporter_carte.py

Pour chaque case de la grille NASA qui touche le Maroc : faux départs passés, pluie,
chaleur du printemps et humidité du sol. La qualité du sol et la région, qui ne changent pas
chaque mois, sont reprises de l'ancien carte.js (voir exporter_sols.py).
Contour : Natural Earth (domaine public), version « point de vue marocain ».
"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from quand_semer.donnees import serie
from quand_semer.saison import bilan, campagnes_finies

DOSSIER = Path(__file__).parent
PAS_LAT, PAS_LON = 0.5, 0.625
SAISON = [10, 11, 12, 1, 2, 3, 4, 5]
JOURS_SAISON = 243.25  # d'octobre à mai


def dedans(lon: float, lat: float, contours: list) -> bool:
    """Le point est-il dans le pays ? (on compte les bords croisés vers l'est)"""
    croise = False
    for contour in contours:
        for (x1, y1), (x2, y2) in zip(contour, contour[1:] + contour[:1]):
            if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
                croise = not croise
    return croise


def cases(contours: list) -> list[tuple[float, float]]:
    """Centres (lat, lon) des cases dont au moins un point testé est dans le pays."""
    essais = np.linspace(-0.5, 0.5, 5)
    trouvees = []
    for lat in np.arange(20.5, 36.5, PAS_LAT):
        for lon in np.arange(-17.5, -0.5, PAS_LON):
            if any(dedans(lon + a * PAS_LON, lat + b * PAS_LAT, contours) for a in essais for b in essais):
                trouvees.append((float(lat), float(lon)))
    return trouvees


def moyenne(s: pd.Series, mois: list[int]) -> float:
    """Moyenne des jours de ces mois, sur les campagnes complètes (octobre à mai)."""
    fin = s.index[-1]
    derniere = fin.year if (fin.month, fin.day) >= (5, 31) else fin.year - 1
    s = s["1981-10-01":f"{derniere}-05-31"]
    return float(s[s.index.month.isin(mois)].mean())


def resume(lat: float, lon: float) -> dict:
    pluie = serie("PRECTOTCORR", lat, lon)
    b = bilan(pluie, campagnes_finies(pluie.index[-1]))
    juges = b.faux_depart.dropna()
    jours = sorted((d - d.replace(year=c, month=10, day=1)).days for c, d in b.depart.dropna().items())
    return {
        "lat": lat,
        "lon": lon,
        "faux": int(juges.sum()),
        "juges": len(juges),
        "median": jours[len(jours) // 2] if jours else None,
        "pluie": round(moyenne(pluie, SAISON) * JOURS_SAISON),
        "chaleur": round(moyenne(serie("T2M_MAX", lat, lon), [3, 4, 5]), 1),
        "sol": round(moyenne(serie("GWETROOT", lat, lon), SAISON) * 100),
    }


if __name__ == "__main__":
    contours = json.loads((DOSSIER / "maroc.json").read_text())
    points = cases(contours)
    for lat, lon in points[::8]:  # remplit le cache avant de paralléliser
        for variable in ("PRECTOTCORR", "T2M_MAX", "GWETROOT"):
            serie(variable, lat, lon)
    with ThreadPoolExecutor(8) as groupe:
        nouvelles = list(groupe.map(lambda p: resume(*p), points))
    fichier = DOSSIER / "carte.js"
    anciennes = {}
    if fichier.exists():
        texte = fichier.read_text(encoding="utf-8").removeprefix("const CARTE = ").rstrip(";\n")
        anciennes = {(c["lat"], c["lon"]): c for c in json.loads(texte)["cases"]}
    carte = {
        "fin": str(serie("PRECTOTCORR", *points[0]).index[-1].date()),  # dernier jour de données
        "lu": str(pd.Timestamp.today().date()),  # jour où elles ont été téléchargées
        "contours": contours,
        "cases": [anciennes.get((c["lat"], c["lon"]), {}) | c for c in nouvelles],
    }
    texte = json.dumps(carte, separators=(",", ":"))
    fichier.write_text(f"const CARTE = {texte};\n", encoding="utf-8")
    print(len(carte["cases"]), "cases")
