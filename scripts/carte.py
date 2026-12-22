"""La carte marine de Kerdata (DA « Carte marine », docs/da/carte-marine.md).

Deux versions, écrites directement dans web/index.html pour qu'elles prennent les polices
et les couleurs du site (thème sombre compris) :
- la couverture, entre <!--CARTE--> et <!--/CARTE--> ;
- la carte de l'acte II, entre <!--POINT--> et <!--/POINT--> : recadrée sur l'île, avec les
  relèvements prêts à s'allumer et l'emplacement de chaque lieu de repos (data-anchors), où
  web/app.js pose un point par ligne du registre.
Tout est déterministe : relancer le script redonne la même carte.

    just carte
"""

from __future__ import annotations

import json
import math
import random
import re
from pathlib import Path

from kerdata.catalog import SIDES, ZONES
from kerdata.population import DEFAULT_SIZE

INDEX = Path(__file__).resolve().parent.parent / "web" / "index.html"
W, H = 1000, 780
FRAME = 30  # le filet gradué de la carte

Pt = tuple[float, float]


def blob(
    cx: float,
    cy: float,
    r: float,
    amps: list[float],
    phase: list[float],
    sx: float = 1.0,
    n: int = 180,
) -> list[Pt]:
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        rr = r * (
            1
            + sum(
                a * math.sin((k + 1) * t + p)
                for k, (a, p) in enumerate(zip(amps, phase, strict=True))
            )
        )
        pts.append((cx + rr * math.cos(t) * sx, cy + rr * math.sin(t)))
    return pts


def path(pts: list[Pt]) -> str:
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"


def inside(x: float, y: float, pts: list[Pt]) -> bool:
    ins = False
    j = len(pts) - 1
    for i in range(len(pts)):
        (xi, yi), (xj, yj) = pts[i], pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            ins = not ins
        j = i
    return ins


def seg_dist(p: Pt, a: Pt, b: Pt) -> float:
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def bi(fr: str, en: str) -> str:
    return f'<tspan class="fr">{fr}</tspan><tspan class="en">{en}</tspan>'


def zone(key: str) -> tuple[str, str]:
    lab = ZONES[key][0]
    return lab.fr, lab.en


def cover_extras(
    out: list[str],
    keep_out: list[tuple[float, float, float, float]],
    ix: float,
    iy: float,
    iw: float,
    ih: float,
) -> None:
    """Rose des vents et cartouche de la couverture."""
    rx, ry, rr = ix + iw - 86, iy + 90, 50
    keep_out.append((rx - 70, ry - 75, 140, 140))
    ticks = []
    for k in range(32):
        a = 2 * math.pi * k / 32
        ln = rr if k % 8 == 0 else (rr * 0.68 if k % 4 == 0 else rr * 0.42)
        ticks.append(f"M{rx:.1f},{ry:.1f}l{math.sin(a) * ln:.1f},{-math.cos(a) * ln:.1f}")
    out.append(f'<path class="rose" d="{"".join(ticks)}"/>')
    out.append(f'<circle class="rose" cx="{rx}" cy="{ry}" r="{rr * 0.84:.1f}" fill="none"/>')
    out.append(f'<text class="t-land" x="{rx}" y="{ry - rr - 8}" font-size="15">N</text>')

    # cartouche
    kx, ky, kw, kh = ix + 18, iy + ih - 100, 300, 82
    keep_out.append((kx - 10, ky - 10, kw + 20, kh + 20))
    out.append(f'<rect class="cart" x="{kx}" y="{ky}" width="{kw}" height="{kh}"/>')
    out.append(
        f'<rect class="cart-in" x="{kx + 4}" y="{ky + 4}" width="{kw - 8}" height="{kh - 8}"/>'
    )
    n_fr = f"{DEFAULT_SIZE:,}".replace(",", "\u202f")
    n_en = f"{DEFAULT_SIZE:,}"
    out.append(
        f'<text class="t-island" x="{kx + kw / 2}" y="{ky + 30}" font-size="20">KERDATA</text>'
    )
    out.append(
        f'<text class="t-water" x="{kx + kw / 2}" y="{ky + 52}" font-size="14" '
        'text-anchor="middle">'
        f"{bi(f'et ses abords · {n_fr} phoques', f'and approaches · {n_en} seals')}</text>"
    )
    out.append(
        f'<text class="t-mono" x="{kx + kw / 2}" y="{ky + 70}" text-anchor="middle">'
        f"{bi('SONDES EN MÈTRES · 1:10 000', 'SOUNDINGS IN METRES · 1:10,000')}</text>"
    )


# Un phoque gris couché, de profil (100 × 37), pour la carte et les photos.
SEAL = (
    "M2,15 C3,11 7,8 12,8 C16,8 19,10 22,11.5 C30,13 46,17.5 60,19 C70,20 79,19 86,16.5 "
    "L95,8.5 C96.5,7.4 97.8,8.6 96.8,10 L91.5,17 L99,16 C100.5,16 100.6,17.6 99.2,18.2 L89,22 "
    "C80,29 64,34 46,34.5 C32,35 20,32 14,28 C9.5,25 7,21.5 5.5,18.5 C4,18 2.4,17 2,15 Z"
    "M30,33 C32,36.5 37,37.5 41,35.6 C38.5,34.8 36,33.8 35,33 Z"
)


def seal(x: float, y: float, scale: float, cls: str = "seal", flip: bool = False) -> str:
    """Un phoque posé avec son coin haut-gauche en (x, y)."""
    sx = -scale if flip else scale
    dx = x + (100 * scale if flip else 0)
    tr = f"translate({dx:.1f},{y:.1f}) scale({sx},{scale})"
    return f'<path class="{cls}" transform="{tr}" d="{SEAL}"/>'


def spots(rng: random.Random, w: float, h: float, n: int) -> str:
    """Le motif du pelage : des taches sombres irrégulières."""
    parts = []
    for _ in range(n):
        cx, cy = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.uniform(2.5, 8)
        pts = blob(cx, cy, r, [0.3, 0.18, 0.1], [rng.uniform(0, 6) for _ in range(3)], n=24)
        parts.append(path(pts))
    return "".join(parts)


# Les photos de Gwen publiées par le soigneur, épinglées sur la carte de l'acte II.
# (colonne de l'indice, coin haut-gauche, rotation, légende FR, légende EN)
PHOTOS = [
    ("zone", (96.0, 214.0), -4.0, "Îlot du Nord", "North islet"),
    ("coat", (646.0, 152.0), 3.0, "gris clair", "light grey"),
    ("mark", (640.0, 580.0), -2.5, "tache blanche", "white patch"),
    ("age", (100.0, 420.0), 2.5, "déjà 6 ans !", "6 already!"),
]
PW, PH = 150.0, 132.0  # le tirage, marge comprise


def photo(col: str, x: float, y: float, rot: float, fr: str, en: str) -> str:
    r = random.Random(f"photo-{col}")
    iw_, ih_ = PW - 16, 92.0
    pic: list[str] = [
        f'<clipPath id="ph-{col}"><rect width="{iw_}" height="{ih_}"/></clipPath>',
        f'<g clip-path="url(#ph-{col})">',
    ]
    if col == "zone":  # Gwen sur son rocher
        rock = blob(66, 74, 34, [0.12, 0.08, 0.05], [1, 2, 3], sx=1.6)
        pic += [
            f'<rect class="ph-sky" width="{iw_}" height="{ih_}"/>',
            f'<rect class="ph-sea" y="{ih_ * 0.55}" width="{iw_}" height="{ih_}"/>',
            f'<path class="ph-rock" d="{path(rock)}"/>',
            seal(34, 34, 0.62, "ph-seal"),
        ]
    elif col in ("coat", "mark"):  # gros plan sur le pelage
        pic += [
            f'<rect class="ph-coat" width="{iw_}" height="{ih_}"/>',
            f'<path class="ph-spot" d="{spots(r, iw_, ih_, 26)}"/>',
        ]
        if col == "mark":
            patch = blob(70, 46, 15, [0.25, 0.15, 0.08], [0.4, 1.3, 2.2], sx=1.3)
            pic += [
                f'<path class="ph-patch" d="{path(patch)}"/>',
                '<ellipse class="ph-circle" cx="70" cy="46" rx="30" ry="24"/>',
            ]
    else:  # vue de loin, sur la grève, avec un chapeau de fête
        pic += [
            f'<rect class="ph-sea" width="{iw_}" height="{ih_}"/>',
            f'<path class="ph-sand" d="M0,{ih_ * 0.5} C40,{ih_ * 0.44} 90,{ih_ * 0.56} '
            f"{iw_},{ih_ * 0.48} "
            f'L{iw_},{ih_} L0,{ih_} Z"/>',
            seal(52, 56, 0.34, "ph-seal"),
            '<path class="ph-hat" d="M53.5,58.5 l3.5,-10 l4,8.5 z"/>',
        ]
    pic.append("</g>")
    return (
        f'<g class="photo" data-col="{col}" transform="translate({x:.0f},{y:.0f}) rotate({rot})">'
        f'<rect class="ph-frame" width="{PW}" height="{PH}"/>'
        f'<rect class="ph-tape" x="{PW / 2 - 22}" y="-8" width="44" height="15"/>'
        f'<g transform="translate(8,8)">{"".join(pic)}</g>'
        f'<text class="t-photo" x="{PW / 2}" y="{PH - 12}" text-anchor="middle">{bi(fr, en)}</text>'
        "</g>"
    )


# Où dorment les phoques de chaque lieu : (centre x, centre y, demi-axe x, demi-axe y).
ANCHORS: dict[str, tuple[float, float, float, float]] = {
    "ilot": (305, 207, 52, 34),
    "roches": (640, 324, 44, 15),
    "greve": (610, 505, 64, 15),
    "phare": (352, 405, 26, 30),
    "chenal": (452, 290, 32, 15),
    "recif": (470, 668, 70, 16),
    "anse": (455, 598, 36, 12),
    "port": (714, 494, 20, 16),
}
POINT_BOX = (80.0, 128.0, 740.0, 604.0)  # cadre de la carte de l'acte II


def build(kind: str = "cover") -> str:
    point = kind == "point"
    rng = random.Random(29)
    cx, cy = 540, 430
    amps = [0.15, 0.11, 0.07, 0.05, 0.035, 0.025, 0.018]
    ph = [rng.uniform(0, 2 * math.pi) for _ in amps]
    island = blob(cx, cy, 165, amps, ph, sx=1.3)
    shore = blob(cx, cy, 200, amps, ph, sx=1.3)
    islet_c = (305.0, 205.0)
    islet = blob(*islet_c, 30, [0.2, 0.12, 0.06], [rng.uniform(0, 6) for _ in range(3)], sx=1.3)

    # les amers et le point
    lighthouse = (318.0, 455.0)  # Pointe du phare, côté large
    semaphore = (712.0, 305.0)  # Roches plates
    jetty = (735.0, 560.0)  # Petit port
    uid = "point" if point else "carte"

    if point:
        ix, iy, iw, ih = POINT_BOX
        anchors = json.dumps({k: list(v) for k, v in ANCHORS.items()}, separators=(",", ":"))
        out: list[str] = [
            f'<svg class="chart chart-point" id="point-chart" '
            f'viewBox="{ix - 20:.0f} {iy - 28:.0f} {iw + 40:.0f} {ih + 44:.0f}" role="img" '
            f"aria-labelledby=\"point-t\" data-anchors='{anchors}' "
            f'data-fix="{islet_c[0]:.0f},{islet_c[1]:.0f}">',
            '<title id="point-t">Le point : chaque ligne du registre encore possible, '
            "placée là où le phoque fait la sieste / Each register row still possible</title>",
        ]
    else:
        ix, iy, iw, ih = FRAME, FRAME, W - 2 * FRAME, H - 2 * FRAME
        out = [
            f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-labelledby="carte-t">',
            '<title id="carte-t">Carte marine de l\'île de Kerdata et de ses abords / '
            "Nautical chart of Kerdata island</title>",
        ]
    out.append(f'<rect class="s1" x="{ix}" y="{iy}" width="{iw}" height="{ih}"/>')
    out.append(
        f'<clipPath id="{uid}-clip"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}"/></clipPath>'
    )
    out.append(f'<g clip-path="url(#{uid}-clip)">')
    for scale, cls in ((2.3, "s2"), (1.75, "s3")):
        out.append(
            f'<path class="{cls}" d="'
            f'{path(blob(cx, cy, 165 * scale, [a * 0.6 for a in amps], ph, sx=1.3))}"/>'
        )
    for scale in (2.3, 1.75, 1.38):
        out.append(
            f'<path class="iso" d="'
            f'{path(blob(cx, cy, 165 * scale, [a * 0.75 for a in amps], ph, sx=1.3))}"/>'
        )
    out.append(f'<path class="iso" d="{path(blob(*islet_c, 62, [0.12, 0.08], [1, 2], sx=1.3))}"/>')
    out.append(f'<path class="strand" d="{path(shore)}"/>')
    out.append(f'<path class="land" d="{path(island)}"/>')
    out.append(f'<path class="land" d="{path(islet)}"/>')
    labels_xy = [(cx - 70, cy + 205), (430, 700), (360, 318), (cx + 40, cy + 118)]
    for _ in range(4):  # roches qui découvrent, loin des noms
        while True:
            rx, ry = cx + rng.uniform(-430, 430), cy + rng.uniform(-330, 330)
            if (
                not inside(rx, ry, shore)
                and math.hypot(rx - islet_c[0], ry - islet_c[1]) > 90
                and all(math.hypot(rx - lx, ry - ly) > 110 for lx, ly in labels_xy)
            ):
                break
        rk = blob(
            rx, ry, rng.uniform(7, 15), [0.25, 0.15, 0.08], [rng.uniform(0, 6) for _ in range(3)]
        )
        out.append(f'<path class="land" d="{path(rk)}"/>')

    keep_out: list[tuple[float, float, float, float]] = []
    if point:
        out.append('<g class="dots"></g>')
        keep_out += [
            (x - a - 10, y - b - 10, 2 * a + 20, 2 * b + 20) for x, y, a, b in ANCHORS.values()
        ]

    # récif sud : un semis de croix
    for _ in range(14):
        rx, ry = 470 + rng.uniform(-90, 90), 668 + rng.uniform(-28, 22)
        if inside(rx, ry, shore):
            continue
        out.append(
            f'<path class="rock" d="M{rx - 4:.1f},{ry - 4:.1f}l8,8'
            f'M{rx - 4:.1f},{ry + 4:.1f}l8,-8"/>'
        )

    # toponymie : capitales droites pour la terre, italique pour l'eau
    def land_label(x: float, y: float, fr: str, en: str, size: int = 15) -> None:
        out.append(
            f'<text class="t-land" x="{x:.0f}" y="{y:.0f}" font-size="{size}">{bi(fr, en)}</text>'
        )
        keep_out.append((x - 110, y - 22, 220, 30))

    def water_label(
        x: float, y: float, fr: str, en: str, size: int = 17, anchor: str = "middle"
    ) -> None:
        out.append(
            f'<text class="t-water" x="{x:.0f}" y="{y:.0f}" font-size="{size}" '
            f'text-anchor="{anchor}">'
            f"{bi(fr, en)}</text>"
        )
        keep_out.append((x - 100, y - 20, 200, 28))

    out.append(f'<text class="t-island" x="{cx + 10}" y="{cy + 8}" font-size="44">KERDATA</text>')
    keep_out.append((cx - 160, cy - 40, 340, 60))
    land_label(islet_c[0], islet_c[1] - 44, *zone("ilot"), size=14)
    land_label(lighthouse[0] + 92, lighthouse[1] + 5, *zone("phare"), size=13)
    land_label(semaphore[0] - 70, semaphore[1] - 8, *zone("roches"), size=13)
    land_label(jetty[0] - 58, jetty[1] - 22, *zone("port"), size=13)
    land_label(cx + 40, cy + 118, *zone("greve"), size=13)
    water_label(cx - 70, cy + 205, *zone("anse"), size=16)
    water_label(560, 712, *zone("recif"), size=16)
    water_label(360, 318, *zone("chenal"), size=17)
    if point:
        water_label(ix + 30, iy + ih - 26, "Mer d'Iroise", "Iroise Sea", size=30, anchor="start")
        keep_out.append((ix + 10, iy + ih - 64, 300, 50))
    else:
        water_label(ix + 40, iy + 66, "Mer d'Iroise", "Iroise Sea", size=34, anchor="start")
    keep_out.append((ix + 20, iy + 30, 320, 52))
    # côtés de l'île (c'est la généralisation de l'acte III)
    sides = {s for s in SIDES.values()}
    assert sides == {"large", "abri"}
    if not point:
        out.append(
            f'<text class="t-side" x="{ix + 50}" y="{cy + 40}">'
            f"{bi('côté large', 'seaward side')}</text>"
        )
        out.append(
            f'<text class="t-side" x="{ix + iw - 50}" y="{cy + 40}" text-anchor="end">'
            f"{bi('côté abri', 'sheltered side')}</text>"
        )
        keep_out.append((ix + 40, cy + 20, 140, 30))
        keep_out.append((ix + iw - 190, cy + 20, 150, 30))

    # rose des vents et cartouche : seulement sur la couverture
    if not point:
        cover_extras(out, keep_out, ix, iy, iw, ih)

    lines: list[tuple[Pt, Pt]] = []
    if point:
        # les photos de Gwen, épinglées ; la photo géolocalisée pointe l'Îlot du Nord
        zx, zy = PHOTOS[0][1]
        pin_x, pin_y = islet_c[0] - 6, islet_c[1] - 6
        lines.append(((zx + PW, zy + 40), (pin_x, pin_y)))
        for col, (px, py), rot, fr, en in PHOTOS:
            keep_out.append((px - 14, py - 14, PW + 28, PH + 28))
            if col == "zone":
                out.append(
                    f'<g class="photo" data-col="zone"><path class="ph-lead" '
                    f'd="M{zx + PW - 4:.0f},{zy + 40:.0f}L{pin_x:.0f},{pin_y:.0f}"/>'
                    f'<path class="ph-pin" transform="translate({pin_x:.0f},{pin_y:.0f})" '
                    'd="M0,0 C-7,-9 -9,-14 -9,-18 A9,9 0 1 1 9,-18 C9,-14 7,-9 0,0 Z"/>'
                    f'<circle class="ph-pin-in" cx="{pin_x:.0f}" cy="{pin_y - 18:.0f}" '
                    'r="3.4"/></g>'
                )
            out.append(photo(col, px, py, rot, fr, en))
    else:
        # la vie de l'île : des phoques au repos, le phare, la cabane du soigneur
        island_seals = (
            (276, 192, 0.4, False),
            (292, 212, 0.34, True),
            (622, 326, 0.4, True),
            (662, 314, 0.34, False),
            (566, 494, 0.4, False),
            (614, 508, 0.36, True),
            (418, 652, 0.34, False),
        )
        for x, y, sc, fl in island_seals:
            out.append(seal(x, y, sc, "seal", fl))
        lx, ly = lighthouse
        out.append(f'<circle class="light" cx="{lx}" cy="{ly}" r="5"/>')
        out.append(f'<circle class="light-ring" cx="{lx}" cy="{ly}" r="10"/>')
        out.append(
            f'<text class="t-light" x="{lx - 16}" y="{ly + 4}" text-anchor="end">Fl(2) 10s</text>'
        )
        hx, hy = jetty[0] - 40, jetty[1] - 52
        out.append(f'<path class="hut" d="M{hx - 7},{hy}v-8l7,-6l7,6v8z"/>')
        out.append(
            f'<text class="t-hut" x="{hx - 28}" y="{hy - 20}" text-anchor="middle">'
            f"{bi('cabane du soigneur', 'keeper&#8217;s hut')}</text>"
        )
        keep_out += [(lx - 90, ly - 14, 110, 26), (hx - 70, hy - 36, 140, 40)]

    # sondes : en italique dans l'eau, à l'écart du reste
    placed = 0
    tries = 0
    while placed < (24 if point else 58) and tries < 4000:
        tries += 1
        sx, sy = rng.uniform(ix + 20, ix + iw - 40), rng.uniform(iy + 24, iy + ih - 14)
        if inside(sx, sy, shore) or math.hypot(sx - islet_c[0], sy - islet_c[1]) < 80:
            continue
        if any(
            kx_ <= sx <= kx_ + kw_ and ky_ <= sy <= ky_ + kh_ for kx_, ky_, kw_, kh_ in keep_out
        ):
            continue
        if any(seg_dist((sx, sy), a, b) < 18 for a, b in lines):
            continue
        d = math.hypot((sx - cx) / 1.3, sy - cy)
        depth = max(1, int((d - 170) / 16)) + rng.randint(0, 3)
        out.append(
            f'<text class="t-sound" x="{sx:.0f}" y="{sy:.0f}">{depth}'
            f'<tspan dy="4" font-size="9">{rng.randint(0, 9)}</tspan></text>'
        )
        keep_out.append((sx - 30, sy - 22, 64, 32))
        placed += 1
    out.append("</g>")

    # filet gradué : barres alternées et minutes d'arc
    out.append(f'<rect class="neat" x="{ix}" y="{iy}" width="{iw}" height="{ih}"/>')
    bars = []
    for i in range(30):
        if i % 2:
            continue
        x = ix + iw * i / 30
        bars.append(f"M{x:.1f},{iy - 6}h{iw / 30:.1f}v6h{-iw / 30:.1f}z")
        bars.append(f"M{x:.1f},{iy + ih}h{iw / 30:.1f}v6h{-iw / 30:.1f}z")
    for j in range(24):
        if j % 2:
            continue
        y = iy + ih * j / 24
        bars.append(f"M{ix - 6},{y:.1f}h6v{ih / 24:.1f}h-6z")
        bars.append(f"M{ix + iw},{y:.1f}h6v{ih / 24:.1f}h-6z")
    out.append(f'<path class="bars" d="{"".join(bars)}"/>')
    out.append(
        f'<rect class="neat-out" x="{ix - 6}" y="{iy - 6}" width="{iw + 12}" height="{ih + 12}"/>'
    )
    for i, lab in ((0, "4°52′ O"), (15, "4°51′"), (30, "4°50′ O")):
        anchor = "start" if i == 0 else ("end" if i == 30 else "middle")
        out.append(
            f'<text class="t-mono" x="{ix + iw * i / 30:.0f}" y="{iy - 12}" '
            f'text-anchor="{anchor}">{lab}</text>'
        )
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    html = INDEX.read_text(encoding="utf-8")
    for mark, kind in (("CARTE", "cover"), ("POINT", "point")):
        svg = build(kind)
        html, n = re.subn(
            rf"<!--{mark}-->.*?<!--/{mark}-->",
            lambda _, m=mark, v=svg: f"<!--{m}-->\n{v}\n<!--/{m}-->",
            html,
            flags=re.S,
        )
        if n != 1:
            raise SystemExit(
                f"index.html doit contenir un seul bloc <!--{mark}--> … <!--/{mark}-->"
            )
        print(f"→ {kind} : {len(svg) // 1024} Ko")
    INDEX.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
