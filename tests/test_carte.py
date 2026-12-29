"""Contrôle le fichier publié : une mise à jour ratée ne doit pas remplacer le site."""
import json
from pathlib import Path


def test_carte_complete_et_plausible():
    texte = (Path(__file__).parents[1] / "web" / "carte.js").read_text(encoding="utf-8")
    carte = json.loads(texte.removeprefix("const CARTE = ").rstrip(";\n"))
    assert carte["fin"] < carte["lu"]
    assert len(carte["cases"]) == 260
    for c in carte["cases"]:
        assert c["region"].startswith("MA-") and "qualite" in c  # repris de l'ancienne carte
        assert 0 <= c["faux"] <= c["juges"] and 0 <= c["sol"] <= 100
        assert 0 <= c["pluie"] < 1500 and 5 < c["chaleur"] < 45
