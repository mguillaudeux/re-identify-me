# Sources

## Les données du jeu

| Donnée | Origine | Conditions |
| --- | --- | --- |
| La colonie de Kerdata (2 000 phoques, attributs, secrets) | **Fictive.** Générée par le paquet `kerdata` (`src/kerdata/population.py`), graine 29. Aucune donnée réelle. | MIT, comme le reste du code |
| La courbe d'unicité, le test de Gwen, les réglages de l'acte III | Calculés à partir de cette colonie (`src/kerdata/uniqueness.py`, `web/app.js`) | MIT |

Tous les chiffres sur Kerdata affichés dans le README, sur la carte de la couverture et sur le site sont recalculés à partir de la colonie. `tests/unit/test_readme.py` vérifie que le README dit la même chose que `kerdata report`.

## Les chiffres cités sur les humains

On ne les recalcule pas : on les cite, avec leur source.

| Chiffre | Ce qu'il dit | Source |
| --- | --- | --- |
| 87 % | part des Américains uniques avec code postal (5 chiffres), sexe et date de naissance, d'après le recensement de 1990 | L. Sweeney, *Simple Demographics Often Identify People Uniquely*, Carnegie Mellon University, Data Privacy Working Paper 3, 2000. [PDF](https://dataprivacylab.org/projects/identifiability/paper1.pdf) |
| 99,98 % | part des Américains correctement ré-identifiés dans n'importe quel jeu de données avec 15 attributs démographiques | L. Rocher, J. M. Hendrickx, Y.-A. de Montjoye, *Estimating the success of re-identifications in incomplete datasets using generative models*, Nature Communications 10, 3069 (2019). [Article](https://www.nature.com/articles/s41467-019-10933-3) (CC BY 4.0) |
| Massachusetts (1997), Netflix (2008) | les deux ré-identifications historiques racontées à l'acte II | Sweeney (2000), ci-dessus ; A. Narayanan, V. Shmatikov, *Robust De-anonymization of Large Sparse Datasets*, IEEE S&P 2008. [arXiv](https://arxiv.org/abs/cs/0610105) |
| Les trois questions (individualisation, corrélation, inférence) | les critères du rapport final | Groupe de travail « Article 29 » (aujourd'hui CEPD), *Avis 05/2014 sur les techniques d'anonymisation*, WP216. [PDF](https://ec.europa.eu/justice/article-29/documentation/opinion-recommendation/files/2014/wp216_en.pdf) |
| Données pseudonymisées = données personnelles | | RGPD, considérant 26 et article 4(5). [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2016/679/oj) |

## Polices

Toutes sous licence SIL Open Font License 1.1, auto-hébergées dans `web/fonts/` (sous-ensemble latin, paquets [Fontsource](https://fontsource.org) 5.3.0). Les licences sont à côté des fichiers (`web/fonts/OFL-*.txt`).

| Police | Auteurs |
| --- | --- |
| Arsenal SC | Andrij Shevchenko (The Arsenal Project Authors) |
| Lora | Cyreal |
| IBM Plex Mono | IBM |
| Kalam | Indian Type Foundry |

## Illustrations

`web/assets/pieuvre.webp` et `pieuvre-tete.webp` : croquis à l'encre de l'inspecteur Poulpe, **générés par IA** à la demande de Morgan Guillaudeux. Ils ne représentent aucun personnage ni aucune œuvre existants. Le site le signale dans son colophon.

La carte de Kerdata (couverture) est dessinée par `scripts/carte.py` : île, sondes et coordonnées sont inventées. La planche d'ambiance `docs/da/planche-carte-marine.png` aussi, sauf la marée des 2 000 phoques, calculée à partir de la colonie.
