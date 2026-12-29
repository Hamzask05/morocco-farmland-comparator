"""Download daily rain, heat and soil moisture from NASA POWER.

Source: the public NASA POWER bucket on AWS (MERRA-2 data, 0.5° x 0.625° grid).
No key is needed. Only the small chunks we use are downloaded.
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
N_TEMPS, N_LAT, N_LON = 5844, 15, 15  # size of one chunk


def indices(lat: float, lon: float) -> tuple[int, int]:
    """Nearest grid point."""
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
    # "fixedscaleoffset" filter used by the file: value = raw / 100 + 1000
    return brut.reshape(N_TEMPS, N_LAT, N_LON)[:, i % N_LAT, j % N_LON] / 100 + 1000


def serie(variable: str, lat: float, lon: float, cache: Path = Path("cache")) -> pd.Series:
    """Daily series of one variable, for example PRECTOTCORR (rain, mm/day)."""
    i, j = indices(lat, lon)
    blocs = [_bloc(variable, t, i, j, cache) for t in range(4)]
    valeurs = np.concatenate([b for b in blocs if b is not None])
    dates = ORIGINE + pd.to_timedelta(np.arange(len(valeurs)), unit="D")
    s = pd.Series(valeurs, index=dates, name=variable).astype(float)
    return s.where(s > -900).dropna().round(2)
