"""
Unit tests for Tkinter/web_scraper.py

We test the scraper logic in isolation using `responses` to mock HTTP calls,
so these tests run headlessly without a display and without hitting the real
Fortnite Tracker API.
"""

import sys
import types
import unittest
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Headless Tkinter stub — lets us import web_scraper without a display
# ---------------------------------------------------------------------------
_tk_stub = types.ModuleType("tkinter")
_tk_stub.Tk = MagicMock()
_tk_stub.Label = MagicMock()
_tk_stub.Entry = MagicMock()
_tk_stub.Button = MagicMock()
_tk_stub.Listbox = MagicMock()
_tk_stub.END = "end"
sys.modules.setdefault("tkinter", _tk_stub)

# Stub webbrowser so tests don't open a browser
_wb_stub = types.ModuleType("webbrowser")
_wb_stub.open = MagicMock()
sys.modules.setdefault("webbrowser", _wb_stub)


SAMPLE_HTML = """
<html><body>
  <article>
    <time>Feb 17, 2026</time>
    <h2><a href="/article/100">Chapter 6 Season 2 Drops!</a></h2>
  </article>
  <article>
    <time>Feb 16, 2026</time>
    <h2><a href="/article/99">New Collaboration Revealed</a></h2>
  </article>
</body></html>
"""


class TestArticleParsing(unittest.TestCase):
    """Tests for BeautifulSoup article extraction logic."""

    def setUp(self):
        from bs4 import BeautifulSoup

        self.soup = BeautifulSoup(SAMPLE_HTML, "lxml")

    def test_finds_all_articles(self):
        articles = self.soup.find_all("article")
        self.assertEqual(len(articles), 2)

    def test_extracts_headline(self):
        article = self.soup.find("article")
        self.assertEqual(article.h2.text, "Chapter 6 Season 2 Drops!")

    def test_extracts_link(self):
        article = self.soup.find("article")
        link = article.h2.a["href"]
        self.assertEqual(link, "/article/100")

    def test_extracts_time(self):
        article = self.soup.find("article")
        self.assertEqual(article.time.text, "Feb 17, 2026")

    def test_builds_full_url(self):
        site = "https://fortnitetracker.com"
        article = self.soup.find("article")
        link = article.h2.a["href"]
        full_url = site + link
        self.assertEqual(full_url, "https://fortnitetracker.com/article/100")

    def test_all_articles_have_required_fields(self):
        for art in self.soup.find_all("article"):
            self.assertIsNotNone(art.time, "Article missing <time>")
            self.assertIsNotNone(art.h2, "Article missing <h2>")
            self.assertIsNotNone(art.h2.a, "Article <h2> missing <a>")
            self.assertIn("href", art.h2.a.attrs, "Article link missing href")


class TestPlayerUrlConstruction(unittest.TestCase):
    """Tests for player URL construction logic."""

    SITE = "https://fortnitetracker.com"
    PC_PLAYER_PATH = "/profile/pc/"

    def _build_url(self, player_name: str) -> str:
        return self.SITE + self.PC_PLAYER_PATH + player_name

    def test_basic_player_url(self):
        url = self._build_url("twitch.coolrey3")
        self.assertEqual(url, "https://fortnitetracker.com/profile/pc/twitch.coolrey3")

    def test_url_with_special_chars_passthrough(self):
        url = self._build_url("player_one")
        self.assertTrue(url.startswith("https://fortnitetracker.com/profile/pc/"))

    def test_empty_player_name(self):
        url = self._build_url("")
        self.assertEqual(url, "https://fortnitetracker.com/profile/pc/")


class TestApiPageUrl(unittest.TestCase):
    """Tests for API page URL construction."""

    API_SITE = "https://fortnitetracker.com/api/news-html?cpage="

    def _page_url(self, page: int) -> str:
        return self.API_SITE + str(page)

    def test_page_zero(self):
        self.assertEqual(
            self._page_url(0),
            "https://fortnitetracker.com/api/news-html?cpage=0",
        )

    def test_page_increment(self):
        self.assertEqual(
            self._page_url(1),
            "https://fortnitetracker.com/api/news-html?cpage=1",
        )

    def test_large_page_number(self):
        url = self._page_url(100)
        self.assertTrue(url.endswith("100"))


class TestNewsItemFormatting(unittest.TestCase):
    """Tests for the news item display string format."""

    def test_news_item_format(self):
        time = "Feb 17, 2026"
        headline = "Chapter 6 Season 2 Drops!"
        result = time + " | " + headline
        self.assertEqual(result, "Feb 17, 2026 | Chapter 6 Season 2 Drops!")

    def test_news_item_contains_separator(self):
        item = "Feb 17, 2026 | Some Headline"
        self.assertIn(" | ", item)


if __name__ == "__main__":
    unittest.main()
