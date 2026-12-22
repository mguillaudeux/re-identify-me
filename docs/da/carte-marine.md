# Carte marine

> La direction artistique de *Re-identify me!* : Kerdata dessinée comme une carte du SHOM, annotée à la main par l'inspecteur Poulpe.

Elle remplace « Encre signalétique » (novembre 2026), qui partait de la fiche de police et oubliait l'île : la mer, le vent et le granit n'existaient que dans les croquis.

## L'idée

En navigation, on fait le point en croisant deux ou trois relèvements pris sur des amers : le bateau est là où les lignes se coupent. Ré-identifier quelqu'un, c'est la même opération. Chaque attribut connu est une ligne, et la personne est à l'intersection. La carte porte ce raisonnement : à l'acte II, chaque photo de Gwen resserre le registre jusqu'à un seul point sur l'île. La couverture, elle, reste une illustration (relecture de Morgan, décembre 2026 : ne pas dévoiler l'acte II dès la première carte).

Le reste suit les conventions des cartes, parce qu'elles sont belles et qu'elles codent déjà l'information. Beaucoup d'eau vide, des sondes en italique qui donnent la texture, un filet gradué qui cadre chaque feuille, et l'écriture à la main de l'inspecteur par-dessus, comme un navigateur qui trace sa route au crayon.

## Les règles

**La couleur code, elle ne décore pas.** L'encre porte la donnée et le trait. Les bleus de profondeur sont l'eau, donc le vide et le fond. L'ocre d'estran est la terre. Le bleu de Prusse est l'enquêteur : ce qu'on sait, ce qu'on clique, ce qui avance, et l'écriture du Poulpe. Le **magenta** des cartes, celui des feux et des dangers, veut dire une seule chose : **démasqué** (unique, ré-identifié, en danger). Aucune autre couleur n'entre.

**La typo suit la carte.** La terre est en capitales droites (Arsenal SC) : noms de lieux, titres d'actes, l'île. L'eau est en italique (Lora) : la mer, les chenaux, les titres de section, les sondes. Les chiffres et les étiquettes sont en chasse fixe (IBM Plex Mono). L'inspecteur écrit à la main (Kalam), deux ou trois lignes au plus.

**Le filet gradué remplace la toise.** Chaque feuille est encadrée d'un filet noir et porte la barre alternée des cartes en haut et en bas. Les sections sont séparées par la même barre, en plus fin.

**On voit d'abord la forme, puis les relations, puis le détail.** L'île et ses courbes de niveau, puis les photos épinglées et les points qui disparaissent, puis la sonde ou le pourcentage exact.

## Couleurs (variables CSS, `web/style.css`)

| Rôle | Clair | Sombre | Sens |
| --- | --- | --- | --- |
| `--bg` la mer autour | `#dce9ee` | `#0b151b` | le fond de la page, carte de nuit en sombre |
| `--sheet` papier de carte | `#f3efe2` | `#13212a` | la feuille |
| `--inset` encart | `#ebe5d2` | `#1a2b35` | encarts, bulles |
| `--line` filet | `#cfc6ad` | `#2d4351` | filets fins |
| `--ink` encre | `#1b2a33` | `#e6e1d3` | texte, donnée, trait |
| `--muted` | `#56666e` | `#93a6af` | texte secondaire, sondes |
| `--accent` bleu de Prusse | `#1f4f7a` | `#8fbde0` | l'enquêteur : savoir, action, objectif atteint |
| `--danger` magenta | `#b51f7c` | `#f27bbd` | **démasqué / unique / en danger**, rien d'autre |
| `--rust` brun d'estran | `#7d5a1c` | `#d2a85e` | étiquettes, numéros d'acte |
| `--sea-1` petits fonds | `#e4eef1` | `#102631` | l'eau de la carte |
| `--sea-2` | `#d3e4eb` | `#15303d` | premier palier de profondeur |
| `--sea-3` | `#bed7e1` | `#1c3c4b` | second palier |
| `--land` estran | `#e7d5a7` | `#4a4130` | la terre |

## Polices (OFL, auto-hébergées dans `web/fonts/`)

| Police | Rôle |
| --- | --- |
| Arsenal SC | la terre : titres, noms de lieux, numéros d'acte, en capitales espacées |
| Lora | le texte courant, et l'eau en italique : titres de section, mer, sondes |
| IBM Plex Mono | chiffres, étiquettes, pseudonymes du registre |
| Kalam | la voix de l'inspecteur Poulpe |

## Motifs

- **La carte de Kerdata** (couverture) : générée par `scripts/carte.py` et écrite dans `web/index.html`, pour qu'elle prenne les polices et le thème sombre du site. C'est une illustration : des phoques au repos, le phare, la cabane du soigneur. Elle ne dévoile rien de l'enquête.
- **Le point** (acte II) : la même carte, recadrée sur l'île (`scripts/carte.py`, version « point »). Chaque ligne du registre encore possible est un point posé là où le phoque fait la sieste. Chaque photo de Gwen qu'on ajoute s'épingle sur la carte comme sur un tableau d'enquête ; la photo géolocalisée pointe l'Îlot du Nord. Quand il ne reste qu'une ligne, elle passe en magenta avec son pseudonyme.
- **Le phoque** : une silhouette de phoque gris couché (`SEAL` dans `scripts/carte.py`), utilisée sur la carte et dans les photos.
- **Le filet gradué** : `.page::before` et `.page::after`, la barre alternée des cartes.
- **La marée des 2 000 phoques** : un point par phoque, en magenta dès qu'il devient unique.
- **Les notes du Poulpe** : à la main, en bleu, avec un filet bleu à gauche.
- La planche d'ambiance `docs/da/planche-carte-marine.png` sert de référence. L'île, les sondes et les coordonnées y sont inventées pour l'image ; seule la marée des 2 000 phoques vient de la colonie (graine 29).

## Ce qu'on s'interdit

- Pas de dégradé, pas d'ombre lourde, pas d'animation décorative, pas de vagues dessinées pour faire joli.
- Pas de magenta pour autre chose que *démasqué*.
- Pas de rose des vents ni de filet en dehors des cartes et des feuilles : ces motifs restent rares pour garder leur sens.
