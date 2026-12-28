# VERSION: 0.1
# AUTHORS: Development
# DESCRIPTION: TorrentDosFilmes search plugin

from __future__ import annotations

import logging
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

try:
    from novaprinter import prettyPrinter
except ImportError:

    def prettyPrinter(result):
        """Development fallback for qBittorrent's result printer."""
        print("PLUGIN RESULT:", result)


logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


class SearchResultsParser(HTMLParser):
    """Extract result-page links from TorrentDosFilmes search HTML."""

    def __init__(self):
        super().__init__()
        self.links = []
        self._inside_post = False
        self._inside_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "div":
            classes = attrs.get("class", "").split()

            if "post" in classes:
                self._inside_post = True

            if "title" in classes and self._inside_post:
                self._inside_title = True

        if tag == "a" and self._inside_title:
            href = attrs.get("href")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag):
        if tag == "div":
            if self._inside_title:
                self._inside_title = False
            elif self._inside_post:
                self._inside_post = False


def fetch_url(url):
    """Fetch a page using only the Python standard library."""
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})

    with urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", errors="replace")


def parse_search_results(html):
    parser = SearchResultsParser()
    parser.feed(html)
    return parser.links


class torrentdosfilmes:

    url = "https://torrentdosfilmes-v2.xyz/"
    name = "TorrentDosFilmes"

    supported_categories = {
        "all": "0",
        "movies": "1",
        "tv": "2",
    }

    def search(self, query, category="all"):
        search_url = urljoin(self.url, "?s=" + query)

        try:
            html = fetch_url(search_url)
            links = parse_search_results(html)

            for link in links:
                details_url = urljoin(self.url, link)

                # Details-page parsing will be implemented next.
                logger.info("Found result page: %s", details_url)

        except (URLError, HTTPError, TimeoutError, OSError) as error:
            logger.error("Search failed: %s", error)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        torrentdosfilmes().search(sys.argv[1])
