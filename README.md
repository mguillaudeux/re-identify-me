# 🐙 Re-identify me!

**▶ Jouer / Play : [mguillaudeux.github.io/re-identify-me](https://mguillaudeux.github.io/re-identify-me)**

> **Laisse-moi te montrer pourquoi retirer ton nom ne suffit pas à te rendre anonyme.** Un jeu d'enquête en trois actes sur une colonie de phoques (fictive).
> *Let me show you why removing your name isn't enough to make you anonymous. A three-act investigation game on a (fictional) seal colony.*

<p align="center"><img src="docs/captures/01-couverture.png" width="720" alt="La couverture du jeu : le titre, l'inspecteur Poulpe et la carte marine de Kerdata"></p>

## L'histoire

Sur l'île de Kerdata, le soigneur tient le registre de ses 2 000 phoques : lieu de repos, âge, pelage, signe particulier… et le petit secret de chacun. Pour le partager avec des scientifiques, il enlève les noms. « Comme ça, c'est anonyme. » L'inspecteur Poulpe a des doutes.

| Acte | Ce que tu fais | Question du CEPD |
| --- | --- | --- |
| I · **Qui est-ce ?** | Le jeu de société, version registre : une fiche = un phoque, une question = un attribut. Puis la marée de l'unicité sur toute la colonie. | Individualisation |
| II · **Le test du registre** | Le registre pseudonymisé résiste-t-il à 4 informations publiées sur les réseaux sociaux à propos de Gwen, la chouchoute du soigneur ? Chaque indice trace un relèvement sur la carte, jusqu'au point. | Corrélation |
| III · **À toi de protéger** | Une mission en 3 objectifs : plus aucun phoque unique, le secret de Gwen à l'abri, et 2 questions sur 3 des scientifiques encore justes. Bonus : les données synthétiques. | Inférence |
| **Le rapport** | L'inspecteur Poulpe rassemble tes preuves, une par question du CEPD (avis 05/2014). | |

Les phoques remplacent les humains exprès : un thème léger, sans risque de stéréotype, avec des attributs qui ont tous un équivalent humain (lieu de repos → adresse, mois de naissance → date de naissance, pelage → couleur des cheveux…).

### Acte I · la marée de l'unicité

Un point par phoque. On ajoute les attributs un à un, et un phoque passe au rouge dès qu'il devient unique, c'est-à-dire reconnaissable à coup sûr.

<p align="center"><img src="docs/captures/02-acte1-maree.png" width="720" alt="Neuf colonnes de 2 000 points ; le rouge monte à mesure qu'on ajoute des attributs"></p>

```
$ just report
+ Lieu de repos          0.0%
+ Sexe                   0.0%
+ Âge                    4.5%  ██
+ Mois de naissance     37.9%  ███████████████
+ Pelage                72.3%  █████████████████████████████
+ Signe particulier     89.4%  ████████████████████████████████████
+ Caractère             97.7%  ███████████████████████████████████████
+ Poids                 99.9%  ████████████████████████████████████████
+ Taille               100.0%  ████████████████████████████████████████
```

Chez les humains, c'est pareil : 87 % des Américains sont uniques avec leur code postal, leur sexe et leur date de naissance (Sweeney, 2000), et 99,98 % seraient ré-identifiés avec 15 attributs démographiques (Rocher, Hendrickx & de Montjoye, 2019).

### Acte II · le test du registre

<p align="center"><img src="docs/captures/03-acte2-registre.png" width="720" alt="Quatre indices publics sur Gwen tracent trois relèvements et une zone sur la carte, et réduisent le registre de 2 000 lignes à une seule"></p>

### Acte III · à toi de protéger

<p align="center"><img src="docs/captures/04-acte3-reglages.png" width="720" alt="Les réglages de généralisation et de k-anonymat, et leurs effets sur le risque et l'utilité"></p>

### Le rapport

<p align="center"><img src="docs/captures/05-rapport.png" width="720" alt="Le rapport de l'inspecteur Poulpe : verdict NON, une preuve par question du CEPD"></p>

## La direction artistique : « Carte marine »

Kerdata est dessinée comme une carte du SHOM, annotée à la main par l'inspecteur. En navigation, on fait le point en croisant des relèvements ; ré-identifier quelqu'un, c'est croiser des attributs jusqu'à ce qu'il ne reste qu'un point. La terre est en capitales, l'eau en italique, les chiffres en chasse fixe, et le magenta des cartes veut dire une seule chose : *démasqué*. Le site a un thème clair et un thème « carte de nuit », et ne charge rien depuis un serveur tiers (polices auto-hébergées). Tout est décrit dans [`docs/da/carte-marine.md`](docs/da/carte-marine.md).

<p align="center"><img src="docs/da/planche-carte-marine.png" width="720" alt="Planche d'ambiance de la DA Carte marine : l'île de Kerdata, trois relèvements qui se croisent, la palette et la typographie"></p>

## Les données

| Source | Ce qu'on en fait | Conditions |
| --- | --- | --- |
| La colonie de Kerdata, générée par `kerdata` (graine 29) | tout le jeu | fictive, MIT |
| Sweeney (2000), Rocher et al. (2019), Narayanan & Shmatikov (2008) | chiffres cités dans les encarts « Et chez les humains ? » | cités, avec lien |
| Avis 05/2014 du G29 (aujourd'hui CEPD), RGPD | les trois questions du rapport | textes officiels, cités |
| Arsenal SC, Lora, IBM Plex Mono, Kalam | les polices du site | SIL OFL 1.1 |

Le détail, avec les références complètes, est dans [`SOURCES.md`](SOURCES.md). Les chiffres sur Kerdata écrits ici sont vérifiés par `just check` (`tests/unit/test_readme.py`).

## Lancer en local

Prérequis : [uv](https://docs.astral.sh/uv/) et [just](https://just.systems).

```bash
just setup              # uv sync
just report             # courbe d'unicité dans le terminal
just generate           # web/data/kerdata.json (taille et graine : just generate 3000 42)
just serve              # http://localhost:8000
just check              # ruff + mypy --strict + pytest (couverture)
just test-unit          # ou just test-integration
just carte              # redessine la carte de Kerdata de la couverture
just captures           # refait les captures du README (avec just serve lancé)
just bundle             # tout le jeu dans un seul fichier HTML (dist/)
just notebook           # JupyterLab
```

Tout est déterministe : même graine, même colonie.

```
src/kerdata/
  catalog.py      lieux, pelages, signes, secrets… (bilingue)
  population.py   génération de la colonie (attributs corrélés)
  uniqueness.py   classes d'équivalence, unicité, k-anonymat, généralisations
  synthesis.py    un synthétiseur volontairement naïf + colonie témoin
  scenario.py     le choix de Gwen pour l'acte II
  export.py       JSON colonne pour l'appli web
  cli.py          `kerdata generate` / `kerdata report`
tests/              unitaires et de bout en bout
notebooks/          le carnet d'exploration
scripts/            bundle, carte de la couverture, captures
web/                appli statique (HTML/CSS/JS sans dépendance, polices dans web/fonts/)
docs/da/            la direction artistique
```

## English

Kerdata's keeper wants to share the register of his 2,000 seals with scientists, so he removes the names. In three acts you recognise a seal from a few attributes (Guess Who) and watch the "uniqueness tide" rise across the whole colony, test whether the pseudonymised register survives four public clues about Gwen found on social media, then become the keeper and protect the register with generalisation, suppression, k-anonymity and synthetic data, while keeping it useful. Inspector Octo's final report maps your evidence to the three EDPB criteria (Opinion 05/2014). The whole site is bilingual (FR/EN toggle), with light and dark themes.

## Crédits

- Idée, textes et code : [Morgan Guillaudeux](https://mguillaudeux.github.io), avec Claude.
- Travaux cités : Latanya Sweeney ; Luc Rocher, Julien Hendrickx et Yves-Alexandre de Montjoye ; Arvind Narayanan et Vitaly Shmatikov ; le groupe de travail « Article 29 ».
- Polices : Arsenal SC (Andrij Shevchenko), Lora (Cyreal), IBM Plex Mono (IBM), Kalam (Indian Type Foundry), toutes sous SIL OFL 1.1.
- Illustrations (l'inspecteur Poulpe) : générées par IA, à la demande de Morgan Guillaudeux. La carte de Kerdata est dessinée par `scripts/carte.py`.

---

Kerdata et ses phoques sont fictifs. Aucune donnée réelle n'a été maltraitée. · Code sous licence MIT
