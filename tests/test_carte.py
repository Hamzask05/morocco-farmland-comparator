"""Check the published file: a failed update must not replace the site."""
import json
from pathlib import Path


def test_map_is_complete_and_plausible():
    texte = (Path(__file__).parents[1] / "web" / "carte.js").read_text(encoding="utf-8")
    carte = json.loads(texte.removeprefix("const CARTE = ").rstrip(";\n"))
    assert carte["fin"] < carte["lu"]
    assert len(carte["cases"]) == 260
    for c in carte["cases"]:
        assert c["region"].startswith("MA-") and "qualite" in c  # kept from the previous map
        assert 0 <= c["faux"] <= c["juges"] and 0 <= c["sol"] <= 100
        assert 0 <= c["pluie"] < 1500 and 5 < c["chaleur"] < 45
