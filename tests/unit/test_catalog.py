from __future__ import annotations

import pytest

from kerdata.catalog import COATS, MARKS, NAMES_F, NAMES_M, QUASI_IDENTIFIERS, SIDES, ZONES


def test_mark_probabilities_sum_to_one() -> None:
    assert sum(p for _, p in MARKS.values()) == pytest.approx(1.0)


def test_coat_weights_are_valid() -> None:
    assert sum(f for _, f, _ in COATS.values()) == pytest.approx(1.0)
    assert sum(m for _, _, m in COATS.values()) == pytest.approx(1.0)


def test_every_zone_has_a_side() -> None:
    assert set(SIDES) == set(ZONES)
    assert set(SIDES.values()) == {"large", "abri"}


def test_names_are_unique_per_sex_and_include_gwen() -> None:
    for names in (NAMES_F, NAMES_M):
        assert len(names) == len(set(names))
    assert len(NAMES_F) == len(NAMES_M)  # un seul tirage d'indice pour les deux listes
    assert not set(NAMES_F) & set(NAMES_M)
    assert "Gwen" in NAMES_F


def test_every_question_is_bilingual_with_a_human_equivalent() -> None:
    keys = [a.key for a in QUASI_IDENTIFIERS]
    assert len(keys) == len(set(keys))
    for a in QUASI_IDENTIFIERS:
        for label in (a.label, a.question, a.human):
            assert label.fr and label.en
