# VERSION: 0.1
# AUTHORS: Development
# DESCRIPTION: TorrentDosFilmes search plugin

from __future__ import annotations
from html import unescape
from html.parser import HTMLParser
from typing import Any
from urllib.error import URLError, HTTPError
from urllib.parse import urljoin, urlencode
from urllib.request import Request, urlopen
import logging
import re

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
    """Extract detail-page links from search results."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.stack: list[tuple[str, set[str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())

        if tag == "a":
            inside_post = any("post" in cls for _, cls in self.stack)
            inside_title = any("title" in cls for _, cls in self.stack)

            href = attributes.get("href")

            if inside_post and inside_title and href:
                self.links.append(href)

        self.stack.append((tag, classes))

    def handle_endtag(self, tag: str) -> None:
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                break


class DetailPageParser(HTMLParser):
    """Extract torrent information from a detail page."""

    def __init__(self) -> None:
        super().__init__()

        self.title = ""
        self.magnets: list[str] = []
        self.content_text = ""

        self.stack: list[tuple[str, set[str]]] = []
        self.capturing_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())

        if tag == "h1":
            if any(parent_tag == "article" for parent_tag, _ in self.stack):
                self.capturing_title = True

        if tag == "a":
            inside_content = any("content" in cls for _, cls in self.stack)

            href = attributes.get("href") or ""

            if inside_content and href.startswith("magnet:"):
                if href not in self.magnets:
                    self.magnets.append(href)

        self.stack.append((tag, classes))

    def handle_data(self, data: str) -> None:
        if self.capturing_title:
            self.title += data

        if any("content" in cls for _, cls in self.stack):
            self.content_text += data + " "

    def handle_endtag(self, tag: str) -> None:
        if tag == "h1":
            self.capturing_title = False

        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                break

    def get_size(self) -> str:
        match = re.search(
            r"\b\d+(?:[.,]\d+)?\s*(?:KB|MB|GB|TB)\b", self.content_text, re.IGNORECASE
        )

        return match.group(0) if match else ""

    def get_results(self) -> list[dict[str, str]]:
        title = unescape(self.title).strip()
        title = re.sub(r"\s*-\s*Download\s*$", "", title, flags=re.I)

        size = self.get_size()

        return [
            {
                "title": title,
                "magnet": magnet,
                "size": size,
            }
            for magnet in self.magnets
        ]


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
            search_html = fetch_url(search_url)
            links = parse_search_results(search_html)

            for link in links:
                details_url = urljoin(self.url, link)

                try:
                    details_html = fetch_url(details_url)

                    parser = DetailPageParser()
                    parser.feed(details_html)

                    for result in parser.get_results():
                        if not result["title"] or not result["magnet"]:
                            continue

                        prettyPrinter(
                            {
                                "link": result["magnet"],
                                "name": result["title"],
                                "size": result["size"],
                                "seeds": 0,
                                "leech": 0,
                                "engine_url": self.url,
                                "desc_link": details_url,
                                "pub_date": "",
                            }
                        )

                except (URLError, HTTPError, TimeoutError, OSError) as error:
                    logger.warning("Failed to fetch %s: %s", details_url, error)

        except (URLError, HTTPError, TimeoutError, OSError) as error:
            logger.error("Search failed: %s", error)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        torrentdosfilmes().search(sys.argv[1])
