"""Offline tests for live fetch parsers and trust scoring (no network)."""

from __future__ import annotations

import json
import unittest

import offline  # noqa: F401

from conviction import live_fetch as lf


class ChartParsing(unittest.TestCase):
    def test_swap_host_rotates_yahoo_chart_hosts(self):
        url = "https://query1.finance.yahoo.com/v8/finance/chart/RELIANCE.NS"
        swapped = lf._swap_host(url)
        self.assertIn("query2.finance.yahoo.com", swapped)

    def test_chart_rows_skips_null_closes_and_returns_meta(self):
        payload = json.dumps(
            {
                "chart": {
                    "result": [
                        {
                            "meta": {"currency": "INR", "symbol": "RELIANCE.NS"},
                            "timestamp": [1_700_000_000, 1_700_086_400],
                            "indicators": {
                                "quote": [
                                    {
                                        "close": [2500.0, None],
                                        "open": [2480.0, 2490.0],
                                        "high": [2510.0, 2495.0],
                                        "low": [2470.0, 2485.0],
                                        "volume": [1_000_000, 900_000],
                                    }
                                ]
                            },
                        }
                    ]
                }
            }
        ).encode()
        rows, meta = lf._chart_rows(payload)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["close"], 2500.0)
        self.assertEqual(meta["currency"], "INR")
        parsed = lf._prices_parser(payload)
        self.assertEqual(len(parsed["rows"]), 1)


class RssParsing(unittest.TestCase):
    SAMPLE = b"""<?xml version="1.0"?>
    <rss><channel><item>
      <title>Test headline</title>
      <link>https://example.com/a</link>
      <pubDate>Mon, 02 Feb 2026 10:00:00 GMT</pubDate>
      <description>Snippet &amp; detail</description>
      <source url="https://reuters.com">Reuters</source>
    </item></channel></rss>"""

    def test_rss_strips_markup_and_limits_items(self):
        items = lf._rss_items(self.SAMPLE, 2)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Test headline")
        self.assertIn("Snippet", items[0]["summary"])
        self.assertNotIn("<p>", items[0]["summary"])
        news = lf._news_parser(self.SAMPLE)
        self.assertEqual(news["items"][0]["source"], "Reuters")


class Reliability(unittest.TestCase):
    def test_known_publishers_score_high_or_mid(self):
        self.assertGreaterEqual(lf._reliability("Reuters"), 0.85)
        self.assertGreaterEqual(lf._reliability("Zerodha"), 0.65)
        self.assertLess(lf._reliability("random blog"), 0.5)


if __name__ == "__main__":
    unittest.main()