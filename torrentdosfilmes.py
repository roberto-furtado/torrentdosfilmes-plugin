# VERSION: 0.1
# AUTHORS: Development
# DESCRIPTION: TorrentDosFilmes search plugin

from __future__ import annotations

import logging
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin, urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

try:
    import novaprinter  # type: ignore[import-not-found]
except ImportError:
    novaprinter = None  # type: ignore[assignment]


def prettyPrinter(result: dict[str, Any]) -> None:
    if novaprinter is None:
        print("PLUGIN RESULT:", result)
        return

    novaprinter.prettyPrinter(result)  # type: ignore[union-attr]


logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


class SearchResultsParser(HTMLParser):
    """Extract result-page links from TorrentDosFilmes search HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self._inside_post = False
        self._inside_title = False
        self._div_depth = 0
        self._title_depth = 0
        self._post_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)

        if tag == "div":
            self._div_depth += 1
            classes = (attributes.get("class") or "").split()

            if "post" in classes:
                self._inside_post = True
                self._post_depth = self._div_depth

            if "title" in classes and self._inside_post:
                self._inside_title = True
                self._title_depth = self._div_depth

        if tag == "a" and self._inside_title:
            href = attributes.get("href")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag: str) -> None:
        if tag == "div":
            if self._inside_title and self._div_depth == self._title_depth:
                self._inside_title = False

            if self._inside_post and self._div_depth == self._post_depth:
                self._inside_post = False

            self._div_depth = max(0, self._div_depth - 1)


def fetch_url(url: str) -> str:
    """Fetch a page using only the Python standard library."""

    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})

    with urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", errors="replace")


def parse_search_results(html: str) -> list[str]:
    parser = SearchResultsParser()
    parser.feed(html)
    return parser.links


class torrentdosfilmes:

    url = "https://torrentdosfilmes-v2.xyz/"
    name = "TorrentDosFilmes"

    supported_categories: dict[str, str] = {
        "all": "0",
        "movies": "1",
        "tv": "2",
    }

    def search(self, query: str, category: str = "all") -> None:

        search_url = urljoin(self.url, "?" + urlencode({"s": query}))

        try:
            html = fetch_url(search_url)
            links = parse_search_results(html)

            for link in links:
                details_url = urljoin(self.url, link)

                logger.info("Found result page: %s", details_url)

                # Details-page parsing will be implemented next.

        except (URLError, HTTPError, TimeoutError, OSError) as error:
            logger.error("Search failed: %s", error)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        torrentdosfilmes().search(sys.argv[1])
