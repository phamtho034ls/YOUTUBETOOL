from __future__ import annotations

import unittest

from src.domain.services.scoring_domain_service import is_gold_niche


class TestScoringDomainService(unittest.TestCase):
    def test_is_gold_niche_true_on_threshold(self) -> None:
        self.assertTrue(is_gold_niche(score=0.62, stability_index=0.60, competition_index=0.45))

    def test_is_gold_niche_false_when_competition_too_high(self) -> None:
        self.assertFalse(is_gold_niche(score=0.8, stability_index=0.8, competition_index=0.8))


if __name__ == "__main__":
    unittest.main()
