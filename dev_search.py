#!/usr/bin/env python3
"""Development driver for the TorrentDosFilmes qBittorrent plugin."""

from __future__ import annotations

import argparse
import json
import logging
import re
from pathlib import Path
from typing import Any
from urllib.error import URLError

import torrentdosfilmes as plugin

ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "tests" / "fixtures"

results: list[dict[str, Any]] = []


def fixture_fetcher(url: str) -> str:
    """Serve saved HTML instead of making network requests."""

    if "?s=" in url or "/search/" in url:
        return (FIXTURES / "search.html").read_text(encoding="utf-8")

    details_html = (FIXTURES / "details.html").read_text(encoding="utf-8")

    canonical = re.search(
        r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)',
        details_html,
        re.IGNORECASE,
    )

    if canonical and url.rstrip("/") == canonical.group(1).rstrip("/"):
        return details_html

    raise URLError(f"No local fixture available for detail page: {url}")


def capture_result(result: dict[str, Any]) -> None:
    """Capture results instead of sending them to qBittorrent."""

    results.append(result)


def print_result(index: int, result: dict[str, Any]) -> None:
    print(f"\n{'=' * 65}")
    print(f"Result #{index}")
    print(f"{'=' * 65}")
    print(f"Title:       {result.get('name', '')}")
    print(f"Size:        {result.get('size') or 'Unknown'}")
    print(f"Seeders:     {result.get('seeds', 0)}")
    print(f"Leechers:    {result.get('leech', 0)}")
    print(f"Details:     {result.get('desc_link', '')}")
    print(f"Magnet:      {result.get('link', '')}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Test the TorrentDosFilmes search plugin."
    )

    parser.add_argument("query", help="Search query")
    parser.add_argument(
        "--fixtures",
        action="store_true",
        help="Use saved HTML fixtures instead of the live website",
    )
    parser.add_argument(
        "--search-only",
        action="store_true",
        help="Show search results without fetching detail pages",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Maximum number of detail pages to inspect (0 = unlimited)",
    )
    parser.add_argument(
        "--json",
        metavar="FILE",
        help="Save extracted results to a JSON file",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    # Replace the network function and qBittorrent output function.
    if args.fixtures:
        plugin.fetch_url = fixture_fetcher

    plugin.prettyPrinter = capture_result

    # Search-only mode exercises the actual search HTML parser.
    search_url = plugin.urljoin(
        plugin.torrentdosfilmes.url,
        "?" + plugin.urlencode({"s": args.query}),
    )

    try:
        search_html = plugin.fetch_url(search_url)
    except (URLError, TimeoutError, OSError) as error:
        print(f"Search failed: {error}")
        return 1

    links = plugin.parse_search_results(search_html)

    if args.limit > 0:
        links = links[: args.limit]

    print(f"\nQuery: {args.query}")
    print(f"Mode: {'fixtures' if args.fixtures else 'live'}")
    print(f"Search results found: {len(links)}")

    if args.search_only:
        for index, link in enumerate(links, 1):
            print(f"\n{index}. {link}")
        return 0

    original_parse = plugin.parse_search_results

    def limited_parse(html: str) -> list[str]:
        links = original_parse(html)
        return links[: args.limit] if args.limit > 0 else links

    plugin.parse_search_results = limited_parse

    # Reuse the plugin's real search implementation.
    # The fetcher returns the same search HTML already inspected above.
    # The plugin will process the result links and emit captured results.
    plugin.torrentdosfilmes().search(args.query)

    print(f"\nExtracted torrents: {len(results)}")

    for index, result in enumerate(results, 1):
        print_result(index, result)

    if args.json:
        output = Path(args.json)
        output.write_text(
            json.dumps(results, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"\nJSON saved to: {output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
