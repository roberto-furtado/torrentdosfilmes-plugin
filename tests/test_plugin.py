from torrentdosfilmes import parse_search_results, torrentdosfilmes, DetailPageParser


def test_extracts_result_links():
    html = """
    <div class="post green">
        <div class="title">
            <a href="/filme-1/">Filme 1</a>
        </div>
    </div>
    <div class="post blue">
        <div class="title">
            <a href="/serie-1/">Serie 1</a>
        </div>
    </div>
    """

    results = parse_search_results(html)

    assert results == [
        "/filme-1/",
        "/serie-1/",
    ]


def test_plugin_metadata():
    plugin = torrentdosfilmes()

    assert plugin.name == "TorrentDosFilmes"
    assert plugin.url == "https://torrentdosfilmes-v2.xyz/"
    assert "all" in plugin.supported_categories


def test_extracts_detail_page():
    html = """
    <article>
        <div class="title">
            <h1>Example Movie (2025) - Download</h1>
        </div>
        <div class="content">
            <p>Tamanho: 2.5 GB</p>
            <a href="magnet:?xt=urn:btih:ABC123&dn=Example">
                Magnet
            </a>
        </div>
    </article>
    """

    parser = DetailPageParser()
    parser.feed(html)

    results = parser.get_results()

    assert len(results) == 1
    assert results[0]["title"] == "Example Movie (2025)"
    assert results[0]["magnet"].startswith("magnet:")
    assert results[0]["size"] == "2.5 GB"


def test_extracts_multiple_magnets():
    html = """
    <article>
        <h1>Example Movie</h1>
        <div class="content">
            <a href="magnet:?xt=urn:btih:AAA">First</a>
            <a href="magnet:?xt=urn:btih:BBB">Second</a>
        </div>
    </article>
    """

    parser = DetailPageParser()
    parser.feed(html)

    assert len(parser.get_results()) == 2


def test_ignores_magnets_outside_content():
    html = """
    <article>
        <h1>Example Movie</h1>
        <a href="magnet:?xt=urn:btih:AAA">Outside</a>
        <div class="content">
            <p>No magnet here</p>
        </div>
    </article>
    """

    parser = DetailPageParser()
    parser.feed(html)

    assert parser.get_results() == []
