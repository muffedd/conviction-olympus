"""Plain-language and bonus-language output."""

from __future__ import annotations

import unittest

import offline  # noqa: F401

from conviction.explain import build


class ExplainOutput(unittest.TestCase):
    def test_hindi_disclosures_are_included(self):
        outputs = {
            "as_of": "2027-02-26",
            "horizon_days": 20,
            "forecasts": [],
            "portfolio": {
                "holdings": [],
                "cash_weight": 1.0,
                "estimated_max_drawdown_horizon": 0.0,
            },
        }
        md = build(outputs)["explain_md"]
        self.assertIn("हिंदी में", md)
        self.assertIn("निवेश की सलाह नहीं", md)


if __name__ == "__main__":
    unittest.main()