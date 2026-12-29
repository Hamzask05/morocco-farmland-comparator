# Comparateur de terres agricoles au Maroc

Comparez l'eau dans le sol, la pluie et la chaleur de deux endroits au Maroc, à partir de plus de
quarante ans de données de la NASA. En français, anglais et arabe.

**Objectif :** aider les agriculteurs à mieux produire, et donner une première idée du climat à ceux
qui veulent acheter un terrain agricole.

- Pour cultiver : voir si les premières pluies sont souvent suivies d'une sécheresse. Il pleut, on
  sème, puis la sécheresse revient : c'est un « faux départ ».
- Avant d'acheter : comparer le climat de deux endroits. Le site ne remplace ni l'analyse du sol, ni
  la vérification de l'accès à l'eau et des papiers du terrain.

![La page en français : comparaison de Settat et Meknès](captures/francais.png)

<details>
<summary>Voir la page en anglais, en arabe et sur téléphone</summary>

![La page en anglais](captures/anglais.png)

![La page en arabe, de droite à gauche](captures/arabe.png)

<img src="captures/telephone.png" alt="La page en arabe sur téléphone" width="320">

</details>

> Prototype de recherche. Ne pas l'utiliser pour décider d'un vrai semis ou d'un achat.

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

La règle de départ (20 mm en 3 jours, puis 30 jours surveillés) vient de Sivakumar, 1988, pour le
Sahel. Elle n'accepte pas plus de 7 jours secs. Le seuil de 15 jours est un choix du projet, sans
source, et il change tout : à Settat, on passe de 12 faux départs à 28 avec 10 jours secs, et à 6
avec 20 jours. Il faut donc le faire valider par un agronome.

## Limites

- Une case de la grille mesure environ 55 km : un village peut recevoir une pluie très différente.
- Les pluies viennent d'un modèle corrigé par des observations (MERRA-2), pas de pluviomètres.
- Le bucket AWS s'arrêtait au 30 novembre 2026 le 29 décembre. Pour le service en direct, utiliser
  l'API NASA POWER, dont le retard annoncé est de 2 à 7 jours.
- Le bon moment pour semer fait débat : du 25 octobre au 25 novembre à Rhamna (Briak et Kebede,
  2021), en décembre dans la zone favorable (Loudiyi et al., 2026). Ce sont des simulations.

## Page web

Ouvrir `web/index.html` dans un navigateur : comparaison de deux endroits, carte du Maroc (eau dans
le sol, pluie, chaleur, faux départs) et pluie jour par jour à Settat, Meknès et Safi. Pour recalculer ses données :

```bash
python web/exporter_carte.py
python web/exporter.py
```

La page est en français, anglais et arabe. Tous ses textes sont dans `web/langues.js`.

## Sources

Données et carte :

- Pluie (PRECTOTCORR), température maximale (T2M_MAX), eau dans le sol (GWETROOT) :
  [NASA POWER](https://power.larc.nasa.gov/), données MERRA-2 quotidiennes consultées le 29 décembre 2026.
  *The data was obtained from National Aeronautics and Space Administration (NASA) Langley Research
  Center's Prediction Of Worldwide Energy Resources (POWER) project funded through the NASA Earth
  Science Division.* ([comment citer](https://power.larc.nasa.gov/docs/referencing/))
- GWETROOT couvre environ le premier mètre du sol, de 0 (sec) à 1 (saturé) : [définition](https://power.larc.nasa.gov/api/system/manager/parameters/GWETROOT?community=ag&temporal=daily&metadata=true&user=DAVE).
- Contour du pays : [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), domaine public, version suivant le point de vue marocain.
- Police de la page : [Alexandria](https://fonts.google.com/specimen/Alexandria), Google Fonts.

Définitions et études :

- Sivakumar (1988), *Agricultural and Forest Meteorology* 42, 295-305, [doi](https://doi.org/10.1016/0168-1923(88)90039-1). Règle lue dans
  Kouakou et al. (2026), *Frontiers in Climate*, [doi](https://doi.org/10.3389/fclim.2026.1793665), pas dans l'article d'origine.
- Briak et Kebede (2021), *Scientific Reports* 11, [doi](https://doi.org/10.1038/s41598-021-02668-3). Résumé lu.
- Loudiyi et al. (2026), *Next Sustainability* 7, 100298, [doi](https://doi.org/10.1016/j.nxsust.2026.100298). Résumé lu.

Choix du projet, sans source : 15 jours secs, un jour sec à moins de 1 mm, la période du 1er octobre
au 15 janvier, les limites des couleurs de la carte, les mots « sec » ou « humide » et les écarts en dessous desquels
deux endroits sont dits « à peu près pareils » (3 points, 10 %, 1 °C, 2 sur 10).

## Structure

```
src/quand_semer/donnees.py   télécharge les données NASA
src/quand_semer/saison.py    départ et faux départ
src/quand_semer/__main__.py  bilan des trois zones
web/index.html               carte et graphique des pluies
web/langues.js               textes en français, anglais, arabe
web/exporter_carte.py        calcule carte.js, tout le Maroc
web/exporter.py              calcule campagnes.js, trois villes
web/maroc.json               contour du pays
tests/                       tests automatiques
```

À venir : un modèle qui estime la probabilité d'un faux départ, puis une API.
