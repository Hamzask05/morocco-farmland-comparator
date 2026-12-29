# Comparateur de terres agricoles au Maroc

Comparez le sol, la pluie et la chaleur de deux endroits au Maroc, à partir de plus de
quarante ans de données de la NASA. En français, anglais et arabe.

**[Voir le site](https://hamzask05.github.io/morocco-farmland-comparator/)**

**Objectif :** aider les agriculteurs à mieux produire, et donner une première idée à ceux qui
veulent acheter un terrain agricole.

- Pour cultiver : voir si les premières pluies sont souvent suivies d'une sécheresse. Il pleut, on
  sème, puis la sécheresse revient : c'est un « faux départ ».
- Avant d'acheter : comparer le climat et la qualité estimée du sol. Le site ne
  remplace ni l'analyse du sol, ni la vérification de l'accès à l'eau et des papiers du terrain.

![La page en français : la carte, puis Settat et Meknès côte à côte](captures/francais.png)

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
- Les pluies viennent d'un modèle corrigé par des observations (MERRA-2), pas de pluviomètres. Comparé aux
  stations météo sur 1991-2020 (octobre à mai) :

  | Ville | Station (mm) | Modèle (mm) | Écart |
  | --- | --- | --- | --- |
  | Casablanca | 393 | 409 | +4 % |
  | Safi | 357 | 323 | -9 % |
  | Taza | 522 | 477 | -9 % |
  | Agadir | 224 | 247 | +11 % |
  | Kénitra | 513 | 438 | -15 % |
  | Rabat | 504 | 422 | -16 % |
  | Meknès | 426 | 535 | +25 % |
  | Marrakech | 196 | 263 | +34 % |
  | Fès | 448 | 618 | +38 % |
  | Oujda | 240 | 415 | +73 % |
  | Errachidia | 100 | 205 | +105 % |
  | Ouarzazate | 79 | 173 | +119 % |

  Les faux départs sont donc moins sûrs là où l'écart est grand. Settat n'a pas de station dans ce fichier.
- La qualité du sol vient d'un modèle mondial, pas d'analyses de terrain. La note ne voit ni le sel, ni
  la profondeur du sol.
- Pas de prix à l'hectare : nous n'avons trouvé aucune source officielle et réutilisable.
- Le classement des régions ne tient pas compte de l'irrigation et ne dit rien des prix.
- Le bucket AWS s'arrêtait au 30 novembre 2026 le 29 décembre. Pour le service en direct, utiliser
  l'API NASA POWER, dont le retard annoncé est de 2 à 7 jours.
- Le bon moment pour semer fait débat : du 25 octobre au 25 novembre à Rhamna (Briak et Kebede,
  2021), en décembre dans la zone favorable (Loudiyi et al., 2026). Ce sont des simulations.

## Page web

Ouvrir `web/index.html` dans un navigateur : carte du Maroc (eau dans le sol, qualité du sol, pluie,
chaleur, faux départs), comparaison de deux endroits, pluie jour par jour à Settat, Meknès et
Safi, classement des régions. Pour recalculer ses données, dans cet ordre :

```bash
python web/exporter_carte.py
python web/exporter_sols.py
python web/exporter.py
```

`exporter_sols.py` n'est à relancer que si la carte des sols change.

Le 5 de chaque mois, `.github/workflows/mise-a-jour.yml` reprend les données de la NASA, lance les tests et
remet le site en ligne. Une campagne n'est comptée qu'une fois sa période surveillée finie, le 14 février.

La page est en français, anglais et arabe. Tous ses textes sont dans `web/langues.js`.

## Sources

Données et carte :

- Pluie (PRECTOTCORR), température maximale (T2M_MAX), eau dans le sol (GWETROOT) :
  [NASA POWER](https://power.larc.nasa.gov/), données MERRA-2 quotidiennes, consultées chaque mois (dates sur la page).
  *The data was obtained from National Aeronautics and Space Administration (NASA) Langley Research
  Center's Prediction Of Worldwide Energy Resources (POWER) project funded through the NASA Earth
  Science Division.* ([comment citer](https://power.larc.nasa.gov/docs/referencing/))
- GWETROOT couvre environ le premier mètre du sol, de 0 (sec) à 1 (saturé) : [définition](https://power.larc.nasa.gov/api/system/manager/parameters/GWETROOT?community=ag&temporal=daily&metadata=true&user=DAVE).
- Sol : [SoilGrids 2.0](https://doi.org/10.5194/soil-7-217-2021), ISRIC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). pH, carbone organique, cailloux et
  capacité d'échange, de 0 à 30 cm, médiane de 100 points par case.
- Seuils de la note du sol : van Velthuizen, Fischer et Nachtergaele (2026), [FAO et IIASA](https://doi.org/10.4060/cd8206en),
  tableau A4.4, écrit pour le maïs sans irrigation. La note la plus basse est multipliée par la moyenne des autres.
  La FAO applique cette règle à plusieurs notes séparées. Réunir quatre mesures dans une seule est un choix du projet.
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). *This adaptation was not created by the Food and Agriculture Organization of the United Nations (FAO) or the International Institute for Applied Systems Analysis (IIASA). FAO nor IIASA are responsible for the content or accuracy of this adaptation. The original English edition shall be the authoritative edition.*
- Pluie mesurée : [normales officielles 1991-2020](https://www.ncei.noaa.gov/data/oceans/archive/arc0216/0253808/1.1/data/0-data/Region-1-WMO-Normals-9120/Morocco/CSV/), OMM et NOAA.
  *WMO Member Nations (2023). WMO Climatological Standard Normals for 1991-2020 (NCEI Accession 0253808), stations du Maroc.
  NOAA National Centers for Environmental Information. Dataset. https://doi.org/10.25921/800j-vn07.* Consulté le 29 décembre 2026.
- Besoin en eau du blé, 450 mm au minimum : [FAO](https://www.fao.org/4/s2022e/s2022e02.htm).
- Limites des régions : [geoBoundaries](https://www.geoboundaries.org/), d'après les
  [contributeurs d'OpenStreetMap](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).
  Seul le code de région de chaque case est gardé. Cette colonne `region` de `web/carte.js` est donc aussi sous ODbL.
- Contour du pays : [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), domaine public, version suivant le point de vue marocain.
- Police de la page : [Alexandria](https://fonts.google.com/specimen/Alexandria), Google Fonts, [SIL OFL 1.1](https://openfontlicense.org/).

Photos (réduites à 1200 pixels, recadrées à l'affichage). Chacune garde sa licence, aussi dans les captures d'écran :

- `tetouan.jpg` : [Adiluss](https://commons.wikimedia.org/wiki/File:A_Valley_Between_Tetouan_and_Chefchaouen_R%C3%A9gion_of_Rif_Morocco.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `nador.jpg` : [Remass bjb](https://commons.wikimedia.org/wiki/File:Inaalla_NADOR.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `volubilis.jpg` : [Axel Rouvin](https://www.flickr.com/photos/39404234@N00/419121494), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- `gharb.jpg` : [Ramagri](https://commons.wikimedia.org/wiki/File:R%C3%A9colte_betteraves_%C3%A0_sucre.JPG), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `azilal.jpg` : [Thomas Woodtli](https://commons.wikimedia.org/wiki/File:Azilal_Province_%2827937002984%29.jpg), [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)
- `guisser.jpg` : [AnassTalai](https://commons.wikimedia.org/wiki/File:Guisser_wheet.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- `essaouira.jpg` : [Usacin](https://commons.wikimedia.org/wiki/File:Chyadma_Essaouira_Maroc.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `draa.jpg` : [Richard Allaway](https://commons.wikimedia.org/wiki/File:Kasbah,_mountain_and_agriculture_in_the_Draa_Valley_%284486157089%29.jpg), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- `taroudant.jpg` : [Ali.toufella](https://commons.wikimedia.org/wiki/File:Agricultural_fields_in_Taroudant_Province.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

Pour Guisser, Nador et Chiadma, le lieu vient seulement du titre ou de la catégorie de la photo.
Le nom de l'auteur mène à la photo d'origine.

Définitions et études :

- Ce qui fait changer le prix d'une terre : Agosta et al. (2025), *Land* 14(5), 978, [doi](https://doi.org/10.3390/land14050978), CC BY 4.0.
  Synthèse d'études de plusieurs pays, sans chiffre marocain.
- Sivakumar (1988), *Agricultural and Forest Meteorology* 42, 295-305, [doi](https://doi.org/10.1016/0168-1923(88)90039-1). Règle lue dans
  Kouadio et al. (2026), *Frontiers in Climate*, [doi](https://doi.org/10.3389/fclim.2026.1793665), pas dans l'article d'origine.
- Briak et Kebede (2021), *Scientific Reports* 11, [doi](https://doi.org/10.1038/s41598-021-02668-3). Résumé lu.
- Loudiyi et al. (2026), *Next Sustainability* 7, 100298, [doi](https://doi.org/10.1016/j.nxsust.2026.100298). Résumé lu.

Choix du projet, sans source : 15 jours secs, un jour sec à moins de 1 mm, la période du 1er octobre
au 15 janvier, les limites des couleurs de la carte, les mots « sec » ou « humide » et les écarts en dessous desquels
deux endroits sont dits « à peu près pareils » (3 points, 10 %, 1 °C, 2 sur 10, et 5 points pour le sol). La « note de la terre » (note du sol, réduite sous 450 mm de pluie)
et le classement des régions sont aussi des choix du
projet, comme le minimum de 23 années pour compter les faux départs sur la carte.

## Structure

```
src/quand_semer/donnees.py   télécharge les données NASA
src/quand_semer/saison.py    départ et faux départ
src/quand_semer/__main__.py  bilan des trois zones
web/index.html               carte et graphique des pluies
web/langues.js               textes en français, anglais, arabe
web/exporter_carte.py        calcule carte.js, tout le Maroc
web/exporter_sols.py         ajoute sol et région à carte.js
web/regions.js               pluie des stations et photos par région
web/exporter.py              calcule campagnes.js, trois villes
web/maroc.json               contour du pays
.github/workflows/           mise à jour mensuelle du site
tests/                       tests automatiques
```

À venir : un modèle qui estime la probabilité d'un faux départ, puis une API.

## Auteur

Hamza Skali. Pour me contacter : [LinkedIn](https://www.linkedin.com/in/hamzaskali) ou [GitHub](https://github.com/Hamzask05).
