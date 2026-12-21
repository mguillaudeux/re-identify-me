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
    tower = (112.0, 392.0)  # tourelle, au large
    fix = islet_c
    bearings = [
        (lighthouse, "âge", "age", "age"),
        (semaphore, "pelage", "coat", "coat"),
        (tower, "signe", "mark", "mark"),
    ]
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
        ax_, ay_, rx_, ry_ = ANCHORS["ilot"]
        out.append(
            f'<ellipse class="zone-hl" data-col="zone" cx="{ax_}" cy="{ay_}" '
            f'rx="{rx_ + 14}" ry="{ry_ + 12}"/>'
        )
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

    # relèvements
    # relèvements
    lines = []
    for (ax, ay), fr, en, col in bearings:
        ang = math.atan2(fix[1] - ay, fix[0] - ax)
        reach = 64 if point else 34
        ex, ey = fix[0] + math.cos(ang) * reach, fix[1] + math.sin(ang) * reach
        lines.append(((ax, ay), (ex, ey)))
        if point:
            out.append(f'<g class="brg" data-col="{col}">')
        out.append(f'<path class="bearing" d="M{ax:.1f},{ay:.1f}L{ex:.1f},{ey:.1f}"/>')
        out.append(f'<path class="amer" d="M{ax:.1f},{ay - 11:.1f}l-7,15h14z"/>')
        mx, my = ax + (fix[0] - ax) * 0.55, ay + (fix[1] - ay) * 0.55
        deg = math.degrees(ang)
        if deg > 90 or deg < -90:
            deg += 180
        out.append(
            f'<text class="t-bear" transform="translate({mx:.1f},{my:.1f}) '
            f'rotate({deg:.1f})" y="-7" '
            f'text-anchor="middle">{bi(fr.upper(), en.upper())}</text>'
        )
        if point:
            out.append("</g>")
    if not point:
        out.append(f'<circle class="fix" cx="{fix[0]}" cy="{fix[1]}" r="15"/>')
        out.append(f'<circle class="fix-dot" cx="{fix[0]}" cy="{fix[1]}" r="3.5"/>')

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
