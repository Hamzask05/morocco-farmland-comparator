"""Print a summary of past seasons: python -m quand_semer"""
from .donnees import serie
from .saison import bilan, campagnes_finies

ZONES = {"Settat": (33.0, -7.62), "Meknès": (33.9, -5.55), "Safi": (32.3, -9.24)}

if __name__ == "__main__":
    for nom, (lat, lon) in ZONES.items():
        pluie = serie("PRECTOTCORR", lat, lon)
        b = bilan(pluie, campagnes_finies(pluie.index[-1]))
        juges = b.faux_depart.dropna()
        departs = sorted((d - d.replace(month=10, day=1, year=c)).days for c, d in b.depart.dropna().items())
        print(
            f"{nom}: {len(b)} seasons, {b.depart.isna().sum()} without an onset, "
            f"{int(juges.sum())} false starts out of {len(juges)}; "
            f"median onset {departs[len(departs) // 2]} days after 1 October"
        )
