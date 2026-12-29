# Quand semer ?

Repérer les faux départs de la pluie au Maroc : il pleut, on sème, puis la sécheresse revient.

> Prototype de recherche. Ne pas l'utiliser pour décider d'un vrai semis.

## Lancer

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
python -m quand_semer
```

## Premier résultat (campagnes 1981 à 2025)

| Zone | Campagnes jugées | Faux départs | Départ médian |
| --- | --- | --- | --- |
| Settat | 42 | 12 | 12 novembre |
| Meknès | 44 | 14 | 28 octobre |
| Safi | 41 | 19 | 14 novembre |

Départ : au moins 20 mm en 3 jours, entre le 1er octobre et le 15 janvier.
Faux départ : au moins 15 jours secs de suite dans les 30 jours suivants.

Ces seuils sont des hypothèses. À Settat, on passe de 12 faux départs à 28 avec 10 jours secs,
et à 6 avec 20 jours. Il faut donc les faire valider par un agronome.

## Limites

- Une case de la grille mesure environ 55 km : un village peut recevoir une pluie très différente.
- Les pluies viennent d'un modèle corrigé par des observations (MERRA-2), pas de pluviomètres.
- Le bucket AWS s'arrêtait au 30 novembre 2026 le 29 décembre. Pour le service en direct, utiliser
  l'API NASA POWER, dont le retard annoncé est de 2 à 7 jours.
- Le bon moment pour semer fait débat : une étude trouve de meilleurs rendements simulés fin octobre
  et fin novembre à Rhamna (https://www.nature.com/articles/s41598-021-02668-3), une autre en
  décembre dans la zone favorable (https://orbi.uliege.be/handle/2268/343565).

## Page web

Ouvrir `web/index.html` dans un navigateur : carte du Maroc (eau dans le sol, pluie, chaleur,
faux départs) et pluie jour par jour à Settat, Meknès et Safi. Pour recalculer ses données :

```bash
python web/exporter_carte.py
python web/exporter.py
```

## Sources

- Pluie, température et eau dans le sol : [NASA POWER](https://power.larc.nasa.gov/), données MERRA-2.
- Contour du pays : [Natural Earth](https://www.naturalearthdata.com/), domaine public, version
  suivant le point de vue marocain.

## Structure

```
src/quand_semer/donnees.py   télécharge les données NASA
src/quand_semer/saison.py    départ et faux départ
src/quand_semer/__main__.py  bilan des trois zones
web/index.html               carte et graphique des pluies
web/exporter_carte.py        calcule carte.js, tout le Maroc
web/exporter.py              calcule campagnes.js, trois villes
web/maroc.json               contour du pays
tests/                       tests automatiques
```

À venir : un modèle qui estime la probabilité d'un faux départ, puis une API.
