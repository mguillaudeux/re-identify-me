"""Planche de la DA « Encre signalétique » : la marée de l'unicité.

Chaque point est un phoque de Kerdata. Chaque colonne ajoute un attribut connu.
Un point passe au rouge dès que le phoque devient unique (ré-identifiable à coup sûr).
Les chiffres sont calculés ici, à partir de la colonie générée (graine 29).

    just planche
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from kerdata.catalog import QUASI_IDENTIFIERS
from kerdata.cli import share_text
from kerdata.population import DEFAULT_SEED, DEFAULT_SIZE, generate
from kerdata.uniqueness import class_sizes

FONTS = Path("web/fonts")  # les polices du site (OFL), lues telles quelles
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("docs/da/planche-encre-signaletique.png")
S = 3  # suréchantillonnage, pour des points parfaitement ronds
W, H = 2480, 3508

PAPER = (244, 239, 228)
INK = (42, 33, 27)
MUTED = (110, 98, 83)
LINE = (214, 203, 184)
PRUSSE = (31, 79, 122)
TAMPON = (176, 40, 31)
OCRE = (148, 99, 24)


def font(name: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), round(size * S))


SERIF = "instrument-serif-latin-400-normal.woff2"
SERIF_I = "instrument-serif-latin-400-italic.woff2"
BODY_I = "crimson-pro-latin-400-italic.woff2"
BODY = "crimson-pro-latin-400-normal.woff2"
MONO = "dm-mono-latin-400-normal.woff2"
HAND = "kalam-latin-300-normal.woff2"

img = Image.new("RGB", (W * S, H * S), PAPER)
d = ImageDraw.Draw(img, "RGBA")


def text(x: float, y: float, s: str, f: ImageFont.FreeTypeFont, fill, anchor: str = "la") -> None:
    d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)


def spaced(
    x: float, y: float, s: str, f: ImageFont.FreeTypeFont, fill, track: float, align: str = "left"
) -> None:
    """Texte en capitales espacées (letterspacing manuel)."""
    widths = [f.getlength(c) / S for c in s]
    total = sum(widths) + track * (len(s) - 1)
    cx = x - total if align == "right" else x
    for c, w in zip(s, widths, strict=True):
        text(cx, y, c, f, fill, "ls")
        cx += w + track


def line(x0: float, y0: float, x1: float, y1: float, fill, width: float = 1.0) -> None:
    d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=fill, width=max(1, round(width * S)))


def dot(cx: float, cy: float, r: float, fill) -> None:
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=fill)


def fr_pct(x: float) -> str:
    return share_text(x).replace(".", ",").replace("%", " %")


# ---------------------------------------------------------------- données
df = generate(DEFAULT_SIZE, DEFAULT_SEED)
n = len(df)
order = [a.key for a in QUASI_IDENTIFIERS]
labels = [a.label.fr for a in QUASI_IDENTIFIERS]
humans = [a.human.fr for a in QUASI_IDENTIFIERS]
sizes = np.stack([class_sizes(df, order[: k + 1]).to_numpy() for k in range(len(order))])
unique = sizes == 1
first = np.where(unique.any(axis=0), unique.argmax(axis=0), len(order))
# Rang de chaque phoque : les premiers démasqués en bas, puis par taille de foule.
texture = np.log(sizes).sum(axis=0)
rank = np.lexsort((texture, first))
pos = np.empty(n, dtype=int)
pos[rank] = np.arange(n)
shares = unique.mean(axis=1)

# ---------------------------------------------------------------- mise en page
M = 170
COLS_DOTS = 14
ROWS = math.ceil(n / COLS_DOTS)
P = 13.0
RULER_W = 120
col_w = COLS_DOTS * P
gap = (W - 2 * M - RULER_W - len(order) * col_w) / (len(order) - 1)
y_top = 930.0
y_bot = y_top + ROWS * P
x0 = M + RULER_W

# en-tête
mono_s = font(MONO, 25)
spaced(M, 214, "PLANCHE I", mono_s, OCRE, 6)
spaced(W - M, 214, "KERDATA · 2 000 SUJETS · AUCUN NOM", mono_s, OCRE, 6, "right")
line(M, 240, W - M, 240, INK, 1.4)
line(M, 248, W - M, 248, INK, 0.6)

title = font(SERIF, 262)
title_i = font(SERIF_I, 262)
# le trait d'union de la police est large : on resserre à la main
cx = M - 6
for part, f_, fill, kern in (
    ("Re", title, INK, -16),
    ("-", title, INK, -16),
    ("identify ", title, INK, 0),
    ("me!", title_i, TAMPON, 0),
):
    text(cx, 300, part, f_, fill)
    cx += f_.getlength(part) / S + kern

sub = font(BODY_I, 50)
text(M, 640, "Deux mille phoques, aucun nom. Chaque colonne ajoute un attribut,", sub, MUTED)
text(M, 698, "chaque point rouge est un phoque qu'on reconnaît à coup sûr.", sub, MUTED)

# toise
rx = M + 64
line(rx, y_top, rx, y_bot, INK, 1.2)
tick_f = font(MONO, 22)
for i in range(101):
    y = y_bot - (y_bot - y_top) * i / 100
    ln = 30 if i % 25 == 0 else (17 if i % 5 == 0 else 8)
    line(rx, y, rx + ln, y, INK if i % 5 == 0 else MUTED, 1.0 if i % 5 == 0 else 0.6)
    if i % 25 == 0:
        text(rx - 14, y, f"{i}" if i < 100 else "100", tick_f, MUTED, "rm")
spaced(rx - 14, y_top - 40, "%", tick_f, MUTED, 0, "right")

# colonnes : une marée par attribut ajouté
num_f = font(MONO, 22)
name_f = font(BODY, 33)
pct_f = font(MONO, 31)
hum_f = font(HAND, 30)
for k in range(len(order)):
    cx0 = x0 + k * (col_w + gap)
    for i in range(n):
        p = pos[i]
        r, c = divmod(p, COLS_DOTS)
        x = cx0 + (c + 0.5) * P
        y = y_bot - (r + 0.5) * P
        if unique[k, i]:
            dot(x, y, 3.7, TAMPON + (255,))
        else:
            s = sizes[k, i]
            a = 0.92 / (1 + 0.55 * math.log2(s))
            dot(x, y, 2.35, INK + (round(255 * max(a, 0.13)),))
    # lecture de la jauge
    share = shares[k]
    text(cx0, y_top - 30, fr_pct(share), pct_f, TAMPON if share > 0 else MUTED, "ls")
    # légende sous la colonne
    spaced(cx0, y_bot + 56, f"+{k + 1:02d}", num_f, OCRE, 3)
    words = labels[k].split(" ")
    lines_, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if name_f.getlength(trial) / S > col_w + gap - 14 and cur:
            lines_.append(cur)
            cur = w
        else:
            cur = trial
    lines_.append(cur)
    for j, ln_ in enumerate(lines_):
        text(cx0, y_bot + 76 + j * 38, ln_, name_f, INK)
    hum_lines, cur = [], ""
    for w in humans[k].split(" "):
        trial = (cur + " " + w).strip()
        if hum_f.getlength(trial) / S > col_w + gap - 18 and cur:
            hum_lines.append(cur)
            cur = w
        else:
            cur = trial
    hum_lines.append(cur)
    for j, hl in enumerate(hum_lines):
        text(cx0, y_bot + 168 + j * 34, hl, hum_f, MUTED)

# « chez l'humain », dans la marge de la toise
text(rx + 30, y_bot + 168, "~", font(MONO, 30), OCRE, "ra")

# annotation de l'enquêteur, au-dessus de la dernière colonne
hand = font(HAND, 46)
last_x = x0 + (len(order) - 1) * (col_w + gap) + col_w
text(last_x, 790, "plus personne n'est caché", hand, PRUSSE, "rs")
line(last_x - 12, 812, last_x - 12, 862, PRUSSE, 1.4)
line(last_x - 12, 862, last_x - 20, 850, PRUSSE, 1.4)
line(last_x - 12, 862, last_x - 4, 850, PRUSSE, 1.4)

# légende
y_leg = y_bot + 330
line(M, y_leg - 60, W - M, y_leg - 60, LINE, 1.0)
leg_f = font(BODY, 34)
dot(M + 8, y_leg, 6.5, TAMPON + (255,))
text(M + 34, y_leg, "unique : ré-identifiable à coup sûr", leg_f, INK, "lm")
lx = M + 760
for j, s in enumerate((2, 4, 16, 64, 256)):
    a = 0.92 / (1 + 0.55 * math.log2(s))
    dot(lx + j * 26, y_leg, 3.4, INK + (round(255 * max(a, 0.13)),))
text(
    lx + 5 * 26 + 14,
    y_leg,
    "caché dans une foule, d'autant plus pâle qu'elle est grande",
    leg_f,
    INK,
    "lm",
)

# pied de page
line(M, H - 196, W - M, H - 196, INK, 0.6)
line(M, H - 188, W - M, H - 188, INK, 1.4)
foot = font(MONO, 22)
spaced(M, H - 140, "ENCRE SIGNALÉTIQUE", foot, OCRE, 5)
n_txt = f"{n:,}".replace(",", " ")
spaced(
    W - M,
    H - 140,
    f"KERDATA · {n_txt} PHOQUES FICTIFS · GRAINE {DEFAULT_SEED}",
    foot,
    MUTED,
    4,
    "right",
)

img = img.resize((W, H), Image.Resampling.LANCZOS)
OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT, optimize=True)
print(OUT, " · ".join(f"{lab} {fr_pct(s)}" for lab, s in zip(labels, shares, strict=True)))
