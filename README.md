<img src="web/logo.svg" alt="" width="72">

# Morocco farmland comparator

Compare the soil, rain and heat of two places in Morocco, using more than forty years of NASA data.
The site is in French, English and Arabic.

**[Open the site](https://hamzask05.github.io/morocco-farmland-comparator/)**

**Goal:** help farmers produce more, and give a first idea to people who want to buy farmland.

- For farming: see whether the first rains are often followed by a dry spell. It rains, you sow, then
  the drought comes back: that is a "false start".
- Before buying: compare the climate and the estimated soil quality. The site replaces neither a soil
  test, nor a check of water access and of the land's papers.

![The page in English: the map, then Settat and Meknes side by side](captures/english.png)

<details>
<summary>See the page in French, in Arabic and on a phone</summary>

![The page in French](captures/french.png)

![The page in Arabic, right to left](captures/arabic.png)

<img src="captures/phone.png" alt="The page in English on a phone" width="320">

</details>

> Research prototype. Do not use it to decide on real sowing or on a purchase.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
python -m quand_semer
```

## First result (1981 to 2025 seasons)

| Area | Seasons judged | False starts | Median onset |
| --- | --- | --- | --- |
| Settat | 42 | 12 | 12 November |
| Meknes | 44 | 14 | 28 October |
| Safi | 41 | 19 | 14 November |

Onset: at least 20 mm in 3 days, between 1 October and 15 January.
False start: at least 15 dry days in a row within the next 30 days.

The onset rule (20 mm in 3 days, then 30 days watched) comes from Sivakumar, 1988, for the Sahel. It
allows no more than 7 dry days. The 15-day threshold is a choice made by this project, without a
source, and it changes everything: in Settat, 12 false starts become 28 with 10 dry days, and 6 with
20 days. It still has to be checked by an agronomist.

## Limits

- One grid square is about 55 km wide: a village can get very different rain.
- Rain comes from a model corrected by observations (MERRA-2), not from rain gauges. Compared with
  weather stations over 1991-2020 (October to May):

  | City | Station (mm) | Model (mm) | Gap |
  | --- | --- | --- | --- |
  | Casablanca | 393 | 409 | +4% |
  | Safi | 357 | 323 | -9% |
  | Taza | 522 | 477 | -9% |
  | Agadir | 224 | 247 | +11% |
  | Kénitra | 513 | 438 | -15% |
  | Rabat | 504 | 422 | -16% |
  | Meknès | 426 | 535 | +25% |
  | Marrakech | 196 | 263 | +34% |
  | Fès | 448 | 618 | +38% |
  | Oujda | 240 | 415 | +73% |
  | Errachidia | 100 | 205 | +105% |
  | Ouarzazate | 79 | 173 | +119% |

  False starts are therefore less certain where the gap is large. Settat has no station in this file.
- Soil quality comes from a global model, not from field tests. The score sees neither salt nor soil
  depth.
- No price per hectare: we found no official source that can be reused.
- The ranking of regions ignores irrigation and says nothing about prices.
- On 29 December 2026, the AWS bucket stopped at 30 November. A live service should use the NASA POWER
  API, whose stated delay is 2 to 7 days.
- The right time to sow is debated: 25 October to 25 November in Rhamna (Briak and Kebede, 2021),
  December in the favourable zone (Loudiyi et al., 2026). Both are simulations.

## Web page

Open `web/index.html` in a browser: map of Morocco (water in the soil, soil quality, rain, heat, false
starts), comparison of two places, day-by-day rain in Settat, Meknes and Safi, ranking of regions.
To recompute its data, in this order:

```bash
python web/exporter_carte.py
python web/exporter_sols.py
python web/exporter.py
```

`exporter_sols.py` only needs to run again if the soil map changes.

On the 5th of each month, `.github/workflows/monthly-update.yml` fetches the NASA data, runs the tests
and puts the site back online. A season only counts once its watched period is over, on 14 February.

All the texts of the page are in `web/langues.js`. Comments are in English; names in the code are in French.

## Sources

Data and map:

- Rain (PRECTOTCORR), maximum temperature (T2M_MAX), water in the soil (GWETROOT):
  [NASA POWER](https://power.larc.nasa.gov/), daily MERRA-2 data, fetched every month (dates on the page).
  *The data was obtained from National Aeronautics and Space Administration (NASA) Langley Research
  Center's Prediction Of Worldwide Energy Resources (POWER) project funded through the NASA Earth
  Science Division.* ([how to cite](https://power.larc.nasa.gov/docs/referencing/))
- GWETROOT covers about the first metre of soil, from 0 (dry) to 1 (saturated): [definition](https://power.larc.nasa.gov/api/system/manager/parameters/GWETROOT?community=ag&temporal=daily&metadata=true&user=DAVE).
- Soil: [SoilGrids 2.0](https://doi.org/10.5194/soil-7-217-2021), ISRIC, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). pH, organic carbon, stones and
  exchange capacity, 0 to 30 cm, median of 100 points per square.
- Soil score thresholds: van Velthuizen, Fischer and Nachtergaele (2026), [FAO and IIASA](https://doi.org/10.4060/cd8206en),
  table A4.4, written for rainfed maize. The lowest score is multiplied by the mean of the others.
  The FAO applies this rule to several separate scores. Merging four measures into one is a project choice.
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). *This adaptation was not created by the Food and Agriculture Organization of the United Nations (FAO) or the International Institute for Applied Systems Analysis (IIASA). FAO nor IIASA are responsible for the content or accuracy of this adaptation. The original English edition shall be the authoritative edition.*
- Measured rain: [official 1991-2020 normals](https://www.ncei.noaa.gov/data/oceans/archive/arc0216/0253808/1.1/data/0-data/Region-1-WMO-Normals-9120/Morocco/CSV/), WMO and NOAA.
  *WMO Member Nations (2023). WMO Climatological Standard Normals for 1991-2020 (NCEI Accession 0253808), Moroccan stations.
  NOAA National Centers for Environmental Information. Dataset. https://doi.org/10.25921/800j-vn07.* Accessed 29 December 2026.
- Water needs of wheat, 450 mm at least: [FAO](https://www.fao.org/4/s2022e/s2022e02.htm).
- Region borders: [geoBoundaries](https://www.geoboundaries.org/), from
  [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/).
  Only the region code of each square is kept. The `region` field of `web/carte.js` is therefore also under ODbL.
- Country outline: [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), public domain, Moroccan point of view version.
- Font: [Alexandria](https://fonts.google.com/specimen/Alexandria), Google Fonts, [SIL OFL 1.1](https://openfontlicense.org/).
- Logo: drawn for this project.

Photos (resized to 1200 pixels, cropped on display). Each keeps its own licence, in the screenshots too:

- `tetouan.jpg` : [Adiluss](https://commons.wikimedia.org/wiki/File:A_Valley_Between_Tetouan_and_Chefchaouen_R%C3%A9gion_of_Rif_Morocco.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `nador.jpg` : [Remass bjb](https://commons.wikimedia.org/wiki/File:Inaalla_NADOR.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `volubilis.jpg` : [Axel Rouvin](https://www.flickr.com/photos/39404234@N00/419121494), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- `gharb.jpg` : [Ramagri](https://commons.wikimedia.org/wiki/File:R%C3%A9colte_betteraves_%C3%A0_sucre.JPG), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `azilal.jpg` : [Thomas Woodtli](https://commons.wikimedia.org/wiki/File:Azilal_Province_%2827937002984%29.jpg), [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)
- `guisser.jpg` : [AnassTalai](https://commons.wikimedia.org/wiki/File:Guisser_wheet.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- `essaouira.jpg` : [Usacin](https://commons.wikimedia.org/wiki/File:Chyadma_Essaouira_Maroc.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `draa.jpg` : [Richard Allaway](https://commons.wikimedia.org/wiki/File:Kasbah,_mountain_and_agriculture_in_the_Draa_Valley_%284486157089%29.jpg), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
- `taroudant.jpg` : [Ali.toufella](https://commons.wikimedia.org/wiki/File:Agricultural_fields_in_Taroudant_Province.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

For Guisser, Nador and Chiadma, the place comes only from the photo's title or category.
Each author's name links to the original photo.

Definitions and studies:

- What changes the price of land: Agosta et al. (2025), *Land* 14(5), 978, [doi](https://doi.org/10.3390/land14050978), CC BY 4.0.
  A review of studies from several countries, with no Moroccan figures.
- Sivakumar (1988), *Agricultural and Forest Meteorology* 42, 295-305, [doi](https://doi.org/10.1016/0168-1923(88)90039-1). Rule read in
  Kouadio et al. (2026), *Frontiers in Climate*, [doi](https://doi.org/10.3389/fclim.2026.1793665), not in the original article.
- Briak and Kebede (2021), *Scientific Reports* 11, [doi](https://doi.org/10.1038/s41598-021-02668-3). Abstract read.
- Loudiyi et al. (2026), *Next Sustainability* 7, 100298, [doi](https://doi.org/10.1016/j.nxsust.2026.100298). Abstract read.

Project choices, without a source: 15 dry days, a dry day being under 1 mm, the period from 1 October to
15 January, the colour limits of the map, the words "dry" or "moist", the gaps below which two places
are called "about the same" (3 points, 10%, 1 °C, 2 out of 10, and 5 points for soil), the land score
(soil score, reduced below 450 mm of rain), the ranking of regions, and the minimum of 23 years to count
false starts on the map.

## Structure

```
src/quand_semer/donnees.py   downloads the NASA data
src/quand_semer/saison.py    onset and false start
src/quand_semer/__main__.py  summary of the three areas
web/index.html               map, comparison and rain chart
web/langues.js               texts in French, English and Arabic
web/exporter_carte.py        computes carte.js, the whole country
web/exporter_sols.py         adds soil and region to carte.js
web/regions.js               station rain and photos by region
web/exporter.py              computes campagnes.js, three cities
web/maroc.json               country outline
web/logo.svg                 logo and tab icon
.github/workflows/           monthly update of the site
tests/                       automated tests
```

Next: a model that estimates the probability of a false start, then an API.

## Author

Hamza Skali. To contact me: [LinkedIn](https://www.linkedin.com/in/hamzaskali) or [GitHub](https://github.com/Hamzask05).
