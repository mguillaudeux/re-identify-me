# Encre signalétique

> La direction artistique de *Re-identify me!* : la tendresse du croquis à l'encre de seiche, la froideur de la fiche de police.

## Le manifeste

**L'idée.** Tout part de la fiche signalétique : un carton réglé où l'on écrit, d'une écriture appliquée, ce qui fait qu'un être est lui-même et pas un autre. L'idée tient entre deux pôles. D'un côté, la douceur de l'encre de seiche, le croquis fait à la main, le carnet d'un naturaliste. De l'autre, la précision un peu inquiétante de la mesure : la règle graduée, la case numérotée, le tampon. Chaque page doit donner l'impression d'avoir été relevée à la main, case après case, par quelqu'un de patient qui ne laisse rien au hasard. On doit sentir les heures de soin méticuleux, pas un gabarit.

**L'espace.** C'est le papier qui respire. Les grands vides sont crème et calmes. La densité ne vient que par accumulation de petites marques identiques : des points, des graduations, des lignes de registre. Une foule devient lisible parce qu'elle est rangée. Les blocs s'alignent sur une grille stricte, comme les colonnes d'un registre, et chaque marge est réglée avec le soin d'un maître d'atelier.

**La matière.** Le trait est fin et sec : un filet d'encre, jamais un aplat épais. Une gradation fine (une marque tous les 1 %, une plus longue tous les 5 %) borde les zones de données comme une toise. Les cartes sont des fiches cartonnées, avec un numéro de dossier dans le coin. Les illustrations restent des croquis à l'encre sur papier ancien, sans ombre portée numérique ni dégradé brillant. La texture vient de la répétition, pas d'un filtre.

**La couleur.** La couleur est rare et elle code. *L'encre de seiche* (brun-noir) porte la donnée brute et le texte. *Le bleu de Prusse* est le regard de l'enquêteur : ce que l'on sait, ce que l'on clique, ce qui avance. *Le rouge tampon* veut dire une seule chose, partout : **démasqué**, ou unique, ou en danger. *L'ocre* sert aux étiquettes et aux numéros de dossier. Il n'y a pas d'autre couleur. Le soir, le papier devient nuit de seiche et les encres s'éclaircissent sans changer de sens.

**L'échelle et le rythme.** Il y a des milliers de petites marques régulières : une par phoque, une par graduation, une par ligne. Et quelques gestes amples : un titre à l'empattement fin et très grand, un tampon rouge, une annotation manuscrite qui tient en trois mots. C'est le contraste entre la patience des petites marques et la rareté des grands gestes qui donne le ton.

**La typographie et la hiérarchie.** On voit d'abord la forme d'ensemble (la marée rouge qui monte), puis les relations (cette colonne contre celle d'à côté), puis le détail (la valeur exacte, en chasse fixe). Le texte est rare, essentiel, posé comme une étiquette sur un bocal de muséum. Le résultat doit avoir l'air du travail d'un expert au sommet de son art, refait jusqu'à ce qu'il n'y ait plus rien à enlever.

## Application

### Couleurs (variables CSS, `web/style.css`)

| Rôle | Clair | Sombre | Sens |
| --- | --- | --- | --- |
| `--bg` papier | `#efe9dd` | `#14110e` | le bureau |
| `--sheet` fiche | `#fbf8f1` | `#1e1915` | la page |
| `--inset` encart | `#f3eee3` | `#27211c` | encarts, cartes écartées |
| `--line` filet | `#ddd3c1` | `#3b332b` | filets et graduations |
| `--ink` encre de seiche | `#2a211b` | `#ece3d3` | texte, donnée brute |
| `--muted` | `#6e6253` | `#a8998a` | texte secondaire |
| `--accent` bleu de Prusse | `#1f4f7a` | `#8db6dc` | l'enquêteur : savoir, action, objectif atteint |
| `--danger` rouge tampon | `#b0281f` | `#ef7d70` | **démasqué / unique / en danger**, rien d'autre |
| `--rust` ocre | `#946318` | `#d6a95c` | étiquettes, numéros de dossier |

### Polices (OFL, auto-hébergées dans `web/fonts/`)

Le site parle de vie privée : il ne charge rien depuis un serveur tiers.

| Police | Rôle |
| --- | --- |
| Instrument Serif | grands titres, noms des actes, le « me! » en italique |
| Crimson Pro | texte courant |
| DM Mono | étiquettes, numéros de dossier, chiffres (tabulaires) |
| Kalam | la voix de l'inspecteur Poulpe et les annotations, 2 ou 3 lignes au plus |

### Motifs

- **La toise** : un filet gradué (`.ruler`) sépare les sections, une marque fine tous les 1 %, une longue tous les 5 %.
- **La fiche** : chaque phoque de l'acte I est une fiche réglée, avec son numéro de dossier (`N° 0385`) en ocre dans le coin.
- **Le tampon** : le verdict, et toute ré-identification réussie, prend la forme d'un tampon rouge légèrement incliné.
- **La marée** : quand on montre l'unicité de toute la colonie, chaque phoque est un point. Ceux qui restent cachés dans la foule sont à l'encre, et ceux qui deviennent uniques passent au rouge. La planche `docs/da/planche-encre-signaletique.png` en est la référence.

### Ce qu'on s'interdit

- Pas de dégradé, pas d'ombre lourde, pas d'animation décorative.
- Pas de vert, de violet ou de couleur « pour faire joli ». Une couleur qui n'a pas de sens n'entre pas.
- Pas de rouge pour autre chose que *démasqué*.
