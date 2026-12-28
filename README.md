# TorrentDosFilmes – qBittorrent Search Plugin

A standalone Python search plugin for qBittorrent, designed to search TorrentDosFilmes directly from qBittorrent's integrated Search tab.

The goal is to provide native qBittorrent search functionality without requiring external services such as Prowlarr, databases, Redis or a separate scraper application.

## Project Goals

* Standalone Python plugin (`torrentdosfilmes.py`).
* No dependency on the original dfindexer application.
* No external services.
* Minimal runtime dependencies, preferably Python standard library only.
* Direct search against TorrentDosFilmes.
* Extract torrent names, magnet links and available metadata.
* Compatible with qBittorrent's search plugin interface.

## Architecture

```text
qBittorrent Search
       |
       v
torrentdosfilmes.py
       |
       +-- Build search URL
       |
       +-- Fetch search results
       |
       +-- Extract detail-page URLs
       |
       +-- Fetch detail pages
       |
       +-- Extract torrent metadata
       |
       +-- Extract magnet links
       |
       v
qBittorrent prettyPrinter()
       |
       v
Search results displayed in qBittorrent

```

The plugin communicates directly with the website using HTTP requests.

## Target Website

* **Name:** TorrentDosFilmes
* **URL:** [https://torrentdosfilmes-v2.xyz/](https://torrentdosfilmes-v2.xyz/)
* **Search endpoint:** `?s=SEARCH_QUERY`

The website's HTML structure is based on the original dfindexer implementation.

## Project Structure

```text
torrentdosfilmes-plugin/
├── torrentdosfilmes.py
├── requirements.txt
├── pytest.ini
├── README.md
└── tests/
    ├── __init__.py
    ├── test_plugin.py
    ├── test_live.py
    └── fixtures/
        ├── search.html
        └── details.html

```

> **Note:** The fixture files and live test are planned development assets. Add them as the integration tests are implemented.

## Development Environment

### Requirements

* Python 3.10 or newer for development.
* pip
* pytest

The plugin itself is intended to use Python standard-library modules. qBittorrent provides its own novaprinter module at runtime.

### Create virtual environment

Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate

```

Windows:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1

```

### Install development dependencies

```bash
pip install -r requirements.txt

```

`requirements.txt`:

```text
pytest>=8.0

```

### Run tests

```bash
python -m pytest -v

```

## Current Implementation

### 1. HTTP requests

The plugin uses Python's standard-library HTTP functionality:

* `urllib.request.Request`
* `urllib.request.urlopen`
* `urllib.parse.urljoin`
* `urllib.parse.urlencode`

A browser-like User-Agent is configured for requests.

### 2. Search results extraction

The search page parser looks for:

```html
<div class="post">
    <div class="title">
        <a href="/movie-example/">Movie Example</a>
    </div>
</div>

```

The extracted detail-page URLs are resolved against the website's base URL.

### 3. Detail-page extraction

The detail parser currently looks for:

* `article h1`: torrent title.
* `article .content`: torrent information.
* `a[href^="magnet:"]`: direct magnet links.

### 4. Extracted information

The current parser returns:

```python
{
    "title": "Example Movie",
    "magnet": "magnet:?xt=urn:btih:...",
    "size": "2.5 GB"
}

```

Multiple magnets on the same detail page are supported by the current parser.

### 5. qBittorrent result format

Results are sent through `prettyPrinter()` using this structure:

```python
{
    "link": magnet_link,
    "name": title,
    "size": size,
    "seeds": 0,
    "leech": 0,
    "engine_url": website_url,
    "desc_link": details_url,
    "pub_date": ""
}

```

Seeders and leechers are currently set to zero because their extraction has not yet been implemented.

The development environment provides a fallback printer when qBittorrent's novaprinter module is unavailable.

## Testing Strategy

There are two separate testing levels.

### Unit tests

Unit tests use synthetic HTML to validate parser behavior.

They do not access TorrentDosFilmes.

Current coverage:

* Search-result link extraction.
* Plugin metadata.
* Detail-page title extraction.
* Direct magnet extraction.
* Multiple magnet extraction.
* Ignoring magnets outside the content container.

Run:

```bash
python -m pytest -v

```

### Live integration tests

Live tests must make actual HTTP requests to TorrentDosFilmes.

They should validate:

* Website accessibility.
* Search endpoint behavior.
* Search-result HTML structure.
* Detail-page HTML structure.
* Magnet extraction from real pages.

Live tests should be marked with `@pytest.mark.live`.

Run:

```bash
python -m pytest -v -m live -s

```

Live tests are not a substitute for unit tests. Both are necessary.

### HTML fixtures

Real website HTML should be saved in:

```text
tests/fixtures/search.html
tests/fixtures/details.html

```

These fixtures allow parser tests to run without internet access.

When the website changes its HTML structure, update the fixtures and adjust the parser accordingly.

## Installation in qBittorrent

The final plugin must be installed through qBittorrent's Search plugin interface.

Typical workflow:

1. Open qBittorrent.
2. Open the Search tab.
3. Open Search plugins.
4. Install the Python plugin file.
5. Enable TorrentDosFilmes.
6. Search for a title.

The exact installation location and Python runtime depend on the qBittorrent installation and operating system.

Official documentation:

[https://github.com/qbittorrent/search-plugins/wiki/How-to-write-a-search-plugin](https://github.com/qbittorrent/search-plugins/wiki/How-to-write-a-search-plugin)

## Development Roadmap

### Phase 1 – Basic search

* Standalone Python project.
* Development environment.
* Unit testing setup.
* Search-result parser.
* Detail-page parser.
* Direct magnet extraction.
* Validate against actual website HTML.

### Phase 2 – Complete scraper functionality

* Implement protected-link resolution.
* Support all relevant magnet-link formats.
* Extract original and translated titles.
* Extract release year.
* Extract torrent size accurately.
* Extract publication date.
* Extract seeders and leechers if available.
* Handle multiple releases and duplicate magnets.
* Improve HTTP error handling.

### Phase 3 – qBittorrent integration

* Verify plugin metadata and class naming.
* Verify qBittorrent's expected method signature.
* Validate `prettyPrinter()` output.
* Test installation in qBittorrent.
* Test actual searches through the Search tab.

### Phase 4 – Stability

* Add request timeouts.
* Add sensible rate limiting.
* Improve logging.
* Handle website downtime gracefully.
* Test against Python versions supported by target qBittorrent installations.

## Design Principles

This project intentionally avoids unnecessary infrastructure.

The final deliverable should remain:

```text
torrentdosfilmes.py

```

No separate server, database, Redis, Prowlarr or dfindexer installation should be required.

Development dependencies and test files must remain separate from the final plugin.

## License and Attribution

The original scraper implementation was developed by DFlexy:

[https://github.com/DFlexy](https://github.com/DFlexy)

The dfindexer implementation is being used as a reference for the website-specific parsing logic.

Review the original repository's license and applicable attribution requirements before redistributing adapted code.

Project status: Early development. Unit tests pass using synthetic HTML. Real website integration and qBittorrent compatibility have not yet been verified.
