"""Captures du README (docs/captures/), une par section du site.

Le site doit tourner sur http://localhost:8000 (`just serve`), puis :

    uv run --with playwright python scripts/captures.py
    # première fois : uv run --with playwright playwright install chromium
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/"
OUT = Path("docs/captures")


def shot(page: Page, selector: str, name: str, max_h: int = 1100) -> None:
    el = page.locator(selector).first
    el.scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    box = el.bounding_box()
    assert box is not None, selector
    pad = 28  # un peu de papier autour
    page.screenshot(
        path=str(OUT / f"{name}.png"),
        clip={
            "x": box["x"] - pad,
            "y": box["y"] - pad,
            "width": box["width"] + 2 * pad,
            "height": min(box["height"], max_h) + 2 * pad,
        },
    )
    print(OUT / f"{name}.png")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1180, "height": 1400}, color_scheme="light")
        page.goto(URL)
        page.wait_for_selector("#tide canvas")
        page.wait_for_timeout(600)
        shot(page, "section.page .cover-grid", "01-couverture", 1000)
        shot(page, "#acte1 .sub", "02-acte1-maree", 1000)
        for clue in page.locator("#clues .clue").all():
            clue.click()
        shot(page, "#acte2 .attack", "03-acte2-registre", 1000)
        page.locator("#acte3 .btn", has_text="Tout remettre").click()
        shot(page, "#acte3 .scramble", "04-acte3-reglages", 1000)
        shot(page, "#rapport", "05-rapport", 1000)
        mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        mobile.goto(URL)
        mobile.wait_for_selector("#tide canvas")
        mobile.wait_for_timeout(600)
        mobile.screenshot(path=str(OUT / "06-mobile.png"))
        print(OUT / "06-mobile.png")
        browser.close()


if __name__ == "__main__":
    main()
