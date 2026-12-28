from pathlib import Path
from bs4 import BeautifulSoup

FIXTURES = Path(__file__).parent / "fixtures"


def test_real_search_html():
    html = (FIXTURES / "search.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")

    posts = soup.select(".post")

    assert posts, "No search results found"

    print(f"\nFound {len(posts)} search results:")

    for post in posts:
        link = post.select_one("div.title > a")
        if link:
            print(f"  [{post.get('class')}] {link.get_text(strip=True)}")
            print(f"    {link.get('href')}")


def test_real_detail_html():
    html = (FIXTURES / "details.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")

    article = soup.find("article")
    assert article is not None

    print("\nDetail page:")

    title = article.select_one(".title h1")
    print("Title:", title.get_text(strip=True) if title else None)

    content = article.select_one(".content")
    assert content is not None

    for magnet in content.select('a[href^="magnet:"]'):
        print("Magnet:", magnet["href"])

    print("Content preview:")
    print(content.get_text(" ", strip=True)[:1000])
