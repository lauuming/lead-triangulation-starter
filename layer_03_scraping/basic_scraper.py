#!/usr/bin/env python3
"""
Fetch and parse any static webpage.

Uses requests + BeautifulSoup. For JS-rendered pages use stealth_scraper.py.

Usage:
    python basic_scraper.py <url> [--selector="css selector"]
    python basic_scraper.py https://example.com
    python basic_scraper.py https://news.ycombinator.com --selector=".titleline > a"

Output:
    Page title + top-level H1s. If --selector is passed, all matching elements' text.
"""
import sys

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    raise SystemExit("Install dependencies: pip install requests beautifulsoup4")


USER_AGENT = "Mozilla/5.0 (Lead Triangulation Starter; +github.com/lead-triangulation-starter)"


def fetch(url: str) -> str:
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    resp.raise_for_status()
    return resp.text


def parse_args():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    url = sys.argv[1]
    selector = None
    for arg in sys.argv[2:]:
        if arg.startswith("--selector="):
            selector = arg.split("=", 1)[1]
    return url, selector


def main():
    url, selector = parse_args()
    html = fetch(url)
    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.string.strip() if soup.title and soup.title.string else "(no title)"
    print(f"\ntitle: {title}\n")

    if selector:
        matches = soup.select(selector)
        print(f"{len(matches)} matches for '{selector}':\n")
        for m in matches[:50]:
            text = " ".join(m.get_text().split())
            print(f"  {text}")
    else:
        h1s = soup.find_all("h1")
        print(f"{len(h1s)} H1 headings:")
        for h in h1s[:20]:
            print(f"  {' '.join(h.get_text().split())}")


if __name__ == "__main__":
    main()
