"""Les chiffres écrits dans le README, la DA et le site sortent des données calculées."""

from __future__ import annotations

import re
from pathlib import Path

from kerdata.cli import report, share_text
from kerdata.population import DEFAULT_SEED, DEFAULT_SIZE

ROOT = Path(__file__).resolve().parents[2]
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCES = (ROOT / "SOURCES.md").read_text(encoding="utf-8")
INDEX = (ROOT / "web" / "index.html").read_text(encoding="utf-8")


def test_readme_curve_is_kerdata_report() -> None:
    """Le bloc `just report` du README est exactement la sortie de `kerdata report`."""
    block = re.search(r"\$ just report\n(.*?)```", README, re.S)
    assert block is not None
    expected = report(DEFAULT_SIZE, DEFAULT_SEED).split("\n", 2)[2]
    assert block.group(1).strip() == expected.strip()


def test_colony_size_matches() -> None:
    assert f"{DEFAULT_SIZE:,}".replace(",", " ") in README  # « 2 000 phoques »
    assert f"{DEFAULT_SIZE:,}" in README  # « 2,000 seals »


def test_cited_figures_are_sourced_and_match_the_site() -> None:
    """Les chiffres humains cités dans le README sont dans SOURCES.md et sur le site."""
    for fig in ("87", "99,98"):
        assert f"{fig} %" in README
        assert f"{fig} %" in SOURCES
        assert f"{fig}&#8239;%" in INDEX


def test_share_text_rounds_like_the_site() -> None:
    """Arrondi au demi supérieur, comme `toLocaleString` dans le navigateur."""
    assert share_text(0.7225) == "72.3%"
    assert share_text(0.8935) == "89.4%"
    assert share_text(0.0) == "0.0%"
    assert share_text(1.0) == "100.0%"


def test_da_palette_is_the_site_palette() -> None:
    """Chaque couleur de la DA écrite dans docs/da/ est bien une variable du site."""
    da = (ROOT / "docs" / "da" / "carte-marine.md").read_text(encoding="utf-8")
    css = (ROOT / "web" / "style.css").read_text(encoding="utf-8").lower()
    rows = re.findall(r"^\| `(--[a-z-]+)`[^|]*\| `(#[0-9a-f]{6})` \| `(#[0-9a-f]{6})` \|", da, re.M)
    assert len(rows) >= 9
    for var, light, dark in rows:
        assert f"{var}: {light}" in css, (var, light)
        assert f"{var}: {dark}" in css, (var, dark)


def test_cover_chart_is_up_to_date() -> None:
    """La carte de la couverture est celle que produit scripts/carte.py (relancer `just carte`)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("carte", ROOT / "scripts" / "carte.py")
    assert spec and spec.loader
    carte = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(carte)
    block = re.search(r"<!--CARTE-->\n(.*?)\n<!--/CARTE-->", INDEX, re.S)
    assert block is not None
    assert block.group(1) == carte.build()
    assert f"{DEFAULT_SIZE:,}" in block.group(1)  # « 2,000 seals » dans le cartouche
    point = re.search(r"<!--POINT-->\n(.*?)\n<!--/POINT-->", INDEX, re.S)
    assert point is not None
    assert point.group(1) == carte.build("point")
    for key in carte.ANCHORS:  # chaque lieu de repos a sa place sur la carte de l'acte II
        assert f'"{key}":' in point.group(1)
