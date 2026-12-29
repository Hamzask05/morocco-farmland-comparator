"""Ajoute à la carte la qualité du sol et la région : python web/exporter_sols.py

À lancer après exporter_carte.py.
Sol : SoilGrids 2.0 (ISRIC, CC BY 4.0), modèle à 250 m, ici 100 points par case.
Note du sol : seuils de la FAO (GAEZ v5, 2026, tableau A4.4, maïs sans irrigation) et sa règle
« la note la plus basse, multipliée par la moyenne des autres ».
Régions : geoBoundaries, d'après OpenStreetMap (ODbL).
"""
import io
import json
from pathlib import Path

import numpy as np
import requests
import tifffile

DOSSIER = Path(__file__).parent
WCS = ("https://maps.isric.org/mapserv?map=/map/{v}.map&SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage"
       "&COVERAGEID={v}_{p}_mean&FORMAT=image/tiff&SUBSET=long({o},{e})&SUBSET=lat({s},{n})"
       "&SUBSETTINGCRS=http://www.opengis.net/def/crs/EPSG/0/4326"
       "&OUTPUTCRS=http://www.opengis.net/def/crs/EPSG/0/4326&SCALESIZE=long(280),lat(330)")
REGIONS = ("https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc"
           "/gbOpen/MAR/ADM1/geoBoundaries-MAR-ADM1_simplified.geojson")
OUEST, SUD, PAS_LON, PAS_LAT = -17.8125, 20.25, 0.625, 0.5  # 28 x 33 cases de la grille NASA
PROFONDEURS = {"0-5cm": 5, "5-15cm": 10, "15-30cm": 15}  # poids : épaisseur de la couche

# valeur mesurée -> note sur 100 (tableau A4.4)
SEUILS = {
    "matiere": ([0, 0.5, 0.8, 1.2], [50, 70, 90, 100]),  # carbone organique, % du poids
    "ph": ([5.0, 5.1, 5.2, 5.35, 5.5, 5.8, 7.0, 7.8, 8.2, 8.5, 8.55, 8.6],
           [10, 30, 50, 70, 90, 100, 100, 90, 70, 50, 30, 10]),
    "nutriments": ([0, 2, 4, 8], [50, 70, 90, 100]),  # capacité d'échange, cmol/kg
    "cailloux": ([15, 35, 55, 65, 70, 75], [100, 90, 70, 50, 30, 10]),  # % du volume
}
COUCHES = {"matiere": ("soc", 100), "ph": ("phh2o", 10), "nutriments": ("cec", 10), "cailloux": ("cfvo", 10)}


def note_sol(valeurs: dict) -> float:
    """La note la plus basse, multipliée par la moyenne des autres (sur 100)."""
    notes = sorted(float(np.interp(valeurs[k], *SEUILS[k])) for k in SEUILS)
    return notes[0] * np.mean(notes[1:]) / 100


def telecharger(url: str) -> bytes:
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    return r.content


def couche(nom: str, diviseur: int) -> np.ndarray:
    """Moyenne de 0 à 30 cm, sur la grille 330 x 280 (nord en haut) ; vide = pas de sol."""
    total = 0
    for p, epaisseur in PROFONDEURS.items():
        url = WCS.format(v=nom, p=p, o=OUEST, e=OUEST + 28 * PAS_LON, s=SUD, n=SUD + 33 * PAS_LAT)
        image = tifffile.imread(io.BytesIO(telecharger(url))).astype(float)
        image[(image <= 0) if nom != "cfvo" else (image < 0)] = np.nan
        total = total + image * epaisseur / 30
    return total / diviseur


def dedans(lon: float, lat: float, contour: list) -> bool:
    croise = False
    for (x1, y1), (x2, y2) in zip(contour, contour[1:] + contour[:1]):
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            croise = not croise
    return croise


def region(lon: float, lat: float, regions: dict) -> str:
    """Région qui contient le centre de la case, sinon celle dont le bord est le plus proche."""
    for code, contour in regions.items():
        if dedans(lon, lat, contour):
            return code
    return min(regions, key=lambda c: min((x - lon) ** 2 + (y - lat) ** 2 for x, y in regions[c]))


if __name__ == "__main__":
    fichier = DOSSIER / "carte.js"
    carte = json.loads(fichier.read_text(encoding="utf-8").removeprefix("const CARTE = ").rstrip(";\n"))
    images = {k: couche(*v) for k, v in COUCHES.items()}
    regions = {f["properties"]["shapeISO"]: f["geometry"]["coordinates"][0]
               for f in json.loads(telecharger(REGIONS))["features"]}
    for c in carte["cases"]:
        x = round((c["lon"] - PAS_LON / 2 - OUEST) / PAS_LON) * 10
        y = 330 - round((c["lat"] + PAS_LAT / 2 - SUD) / PAS_LAT) * 10
        points = {k: i[y:y + 10, x:x + 10] for k, i in images.items()}
        if any(np.isnan(p).all() for p in points.values()):
            c |= dict.fromkeys([*COUCHES, "qualite"])  # SoilGrids ne donne rien ici
        else:
            valeurs = {k: float(np.nanmedian(p)) for k, p in points.items()}
            c |= {k: round(v, 1) for k, v in valeurs.items()} | {"qualite": round(note_sol(valeurs))}
        c["region"] = region(c["lon"], c["lat"], regions)
    fichier.write_text(f"const CARTE = {json.dumps(carte, separators=(',', ':'))};\n", encoding="utf-8")
    print(len(carte["cases"]), "cases")
