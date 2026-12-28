from torrentdosfilmes import (
    parse_search_results,
    torrentdosfilmes,
)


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
