// Pluie mesurée d'octobre à mai aux stations météo, en mm, normales officielles 1991-2020 :
// https://www.ncei.noaa.gov/data/oceans/archive/arc0216/0253808/1.1/data/0-data/Region-1-WMO-Normals-9120/Morocco/CSV/
const STATIONS = {
  "Agadir": 224, "Casablanca": 393, "Errachidia": 100, "Fès": 448, "Kénitra": 513, "Marrakech": 196,
  "Meknès": 426, "Ouarzazate": 79, "Oujda": 240, "Rabat": 504, "Safi": 357, "Taza": 522,
};
// Photos sous licence Creative Commons, réduites à 1200 pixels et recadrées à l'affichage. Rien trouvé de sûr pour les trois autres régions.
const PHOTOS = {
  "MA-01": { fichier: "photos/tetouan.jpg", auteur: "Adiluss", licence: "CC BY-SA 4.0", texte: "https://creativecommons.org/licenses/by-sa/4.0/",
    page: "https://commons.wikimedia.org/wiki/File:A_Valley_Between_Tetouan_and_Chefchaouen_R%C3%A9gion_of_Rif_Morocco.jpg",
    lieu: { fr: "Vallée entre Tétouan et Chefchaouen", en: "Valley between Tetouan and Chefchaouen", ar: "وادٍ بين تطوان وشفشاون" } },
  "MA-02": { fichier: "photos/nador.jpg", auteur: "Remass bjb", licence: "CC BY-SA 4.0", texte: "https://creativecommons.org/licenses/by-sa/4.0/",
    page: "https://commons.wikimedia.org/wiki/File:Inaalla_NADOR.jpg",
    lieu: { fr: "Champs près de Nador", en: "Fields near Nador", ar: "حقول قرب الناظور" } },
  "MA-03": { fichier: "photos/volubilis.jpg", auteur: "Axel Rouvin", licence: "CC BY 2.0", texte: "https://creativecommons.org/licenses/by/2.0/",
    page: "https://www.flickr.com/photos/39404234@N00/419121494",
    lieu: { fr: "Champs près de Volubilis", en: "Fields near Volubilis", ar: "حقول قرب وليلي" } },
  "MA-04": { fichier: "photos/gharb.jpg", auteur: "Ramagri", licence: "CC BY-SA 4.0", texte: "https://creativecommons.org/licenses/by-sa/4.0/",
    page: "https://commons.wikimedia.org/wiki/File:R%C3%A9colte_betteraves_%C3%A0_sucre.JPG",
    lieu: { fr: "Récolte de betteraves dans le Gharb", en: "Sugar beet harvest in the Gharb", ar: "جني الشمندر السكري في الغرب" } },
  "MA-05": { fichier: "photos/azilal.jpg", auteur: "Thomas Woodtli", licence: "CC BY-SA 2.0", texte: "https://creativecommons.org/licenses/by-sa/2.0/",
    page: "https://commons.wikimedia.org/wiki/File:Azilal_Province_(27937002984).jpg",
    lieu: { fr: "Province d'Azilal", en: "Azilal province", ar: "إقليم أزيلال" } },
  "MA-06": { fichier: "photos/guisser.jpg", auteur: "AnassTalai", licence: "CC BY-SA 3.0", texte: "https://creativecommons.org/licenses/by-sa/3.0/",
    page: "https://commons.wikimedia.org/wiki/File:Guisser_wheet.jpg",
    lieu: { fr: "Blé à Guisser, près de Settat", en: "Wheat in Guisser, near Settat", ar: "قمح في كيسر، قرب سطات" } },
  "MA-07": { fichier: "photos/essaouira.jpg", auteur: "Usacin", licence: "CC BY-SA 4.0", texte: "https://creativecommons.org/licenses/by-sa/4.0/",
    page: "https://commons.wikimedia.org/wiki/File:Chyadma_Essaouira_Maroc.jpg",
    lieu: { fr: "Champ à Chiadma, près d'Essaouira", en: "Field in Chiadma, near Essaouira", ar: "حقل في الشياظمة، قرب الصويرة" } },
  "MA-08": { fichier: "photos/draa.jpg", auteur: "Richard Allaway", licence: "CC BY 2.0", texte: "https://creativecommons.org/licenses/by/2.0/",
    page: "https://commons.wikimedia.org/wiki/File:Kasbah,_mountain_and_agriculture_in_the_Draa_Valley_(4486157089).jpg",
    lieu: { fr: "Vallée du Drâa", en: "Draa valley", ar: "وادي درعة" } },
  "MA-09": { fichier: "photos/taroudant.jpg", auteur: "Ali.toufella", licence: "CC BY-SA 4.0", texte: "https://creativecommons.org/licenses/by-sa/4.0/",
    page: "https://commons.wikimedia.org/wiki/File:Agricultural_fields_in_Taroudant_Province.jpg",
    lieu: { fr: "Champs dans la province de Taroudant", en: "Fields in Taroudant province", ar: "حقول في إقليم تارودانت" } },
};
