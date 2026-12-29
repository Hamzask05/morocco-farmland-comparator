"""Télécharge la pluie et l'humidité du sol journalières de NASA POWER.

Source : bucket public de NASA POWER sur AWS (données MERRA-2, grille 0,5° x 0,625°).
Aucune clé n'est nécessaire. Seuls les petits blocs utiles sont téléchargés.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from numcodecs import Blosc

URL = (
    "https://nasa-power.s3.us-west-2.amazonaws.com/merra2/temporal/"
    "power_merra2_daily_temporal_lst.zarr"
)
ORIGINE = pd.Timestamp("1980-12-31")
N_TEMPS, N_LAT, N_LON = 5844, 15, 15  # taille d'un bloc


def indices(lat: float, lon: float) -> tuple[int, int]:
    """Point de grille le plus proche."""
    return round((lat + 90) / 0.5), round((lon + 180) / 0.625)


def _bloc(variable: str, t: int, i: int, j: int, cache: Path) -> np.ndarray | None:
    nom = f"{variable}.{t}.{i // N_LAT}.{j // N_LON}"
    fichier = cache / nom
    if not fichier.exists():
        r = requests.get(f"{URL}/{variable}/{t}.{i // N_LAT}.{j // N_LON}", timeout=60)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        cache.mkdir(parents=True, exist_ok=True)
        fichier.write_bytes(r.content)
    brut = np.frombuffer(Blosc().decode(fichier.read_bytes()), dtype="<f4")
    # Filtre "fixedscaleoffset" du fichier : valeur = brut / 100 + 1000
    return brut.reshape(N_TEMPS, N_LAT, N_LON)[:, i % N_LAT, j % N_LON] / 100 + 1000


def serie(variable: str, lat: float, lon: float, cache: Path = Path("cache")) -> pd.Series:
    """Série journalière d'une variable, par exemple PRECTOTCORR (pluie, mm/jour)."""
    i, j = indices(lat, lon)
    blocs = [_bloc(variable, t, i, j, cache) for t in range(4)]
    valeurs = np.concatenate([b for b in blocs if b is not None])
    dates = ORIGINE + pd.to_timedelta(np.arange(len(valeurs)), unit="D")
    s = pd.Series(valeurs, index=dates, name=variable).astype(float)
    return s.where(s > -900).dropna().round(2)
