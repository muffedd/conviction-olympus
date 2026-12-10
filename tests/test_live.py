"""Offline tests for the live NSE adapter with mocked HTTP."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from unittest.mock import patch

import offline  # noqa: F401

from conviction.live import LiveAdapter, load_live
from conviction.live_fetch import FIVE, MIN_ROWS

LIVE_FOUR = FIVE[:4]

RSS_SAMPLE = b"""<?xml version="1.0"?>
<rss><channel><item>
  <title>Reliance Q3 update</title>
  <link>https://example.com/a</link>
  <pubDate>Mon, 02 Feb 2026 10:00:00 GMT</pubDate>
  <description>Stub headline</description>
  <source url="https://reuters.com">Reuters</source>
</item></channel></rss>"""

CHART = """
{{
  "chart": {{
    "result": [{{
      "meta": {{"currency": "INR", "symbol": "{symbol}"}},
      "timestamp": {stamps},
      "indicators": {{"quote": [{{
        "close": {closes},
        "open": {closes},
        "high": {closes},
        "low": {closes},
        "volume": {volumes}
      }}]}}
    }}]
  }}
}}
"""


def _chart_bytes(symbol: str = "RELIANCE.NS", rows: int = 70) -> bytes:
    base = 1_700_000_000
    stamps = [base + i * 86_400 for i in range(rows)]
    closes = [2500.0 + (i % 10) for i in range(rows)]
    volumes = [1_000_000] * rows
    return CHART.format(
        symbol=symbol,
        stamps=json.dumps(stamps),
        closes=json.dumps(closes),
        volumes=json.dumps(volumes),
    ).encode()


def _mock_get(url: str, **_kwargs):
    if "finance/chart" in url:
        sym = "^NSEI" if "NSEI" in url.upper() else "STUB.NS"
        return 200, _chart_bytes(sym)
    if "news.google.com" in url:
        return 200, RSS_SAMPLE
    raise AssertionError(f"unexpected fetch in test: {url}")


class LiveAdapterOffline(unittest.TestCase):
    def setUp(self):
        self.cache = tempfile.mkdtemp(prefix="conviction-live-")

    @patch("conviction.live.time.sleep")
    @patch("conviction.live._get", side_effect=_mock_get)
    def test_fetch_builds_cache_and_validate_passes(self, _get, _sleep):
        adapter = load_live(cache_root=self.cache, refresh=True, symbols=LIVE_FOUR)
        adapter.validate()
        self.assertIn("RELIANCE", adapter.companies())
        self.assertGreaterEqual(len(adapter.index()), MIN_ROWS)
        manifest = adapter.manifest()
        self.assertEqual(manifest["name"], "live-nse")
        docs = adapter.docs()
        self.assertTrue(any(d.kind == "news" for d in docs))
        self.assertTrue(any(d.kind == "macro" for d in docs))
        self.assertTrue(os.path.exists(os.path.join(adapter._dir, "meta.json")))

    @patch("conviction.live.time.sleep")
    @patch("conviction.live._get", side_effect=_mock_get)
    def test_offline_reuses_cache_without_network(self, _get, _sleep):
        first = load_live(cache_root=self.cache, refresh=True, symbols=LIVE_FOUR)
        first.validate()
        cached_dir = first._dir
        with patch("conviction.live._get", side_effect=AssertionError("must not fetch")):
            second = LiveAdapter(cache_root=self.cache, offline=True, symbols=LIVE_FOUR)
        self.assertEqual(second._dir, cached_dir)
        second.validate()
        self.assertEqual(len(second.companies()), 4)

    def test_unknown_ticker_is_warned(self):
        adapter = LiveAdapter(cache_root=self.cache, symbols=("NOTICKER", "RELIANCE"))
        self.assertTrue(any("not in the live universe" in w for w in adapter.warnings))


if __name__ == "__main__":
    unittest.main()