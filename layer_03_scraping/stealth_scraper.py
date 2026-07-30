#!/usr/bin/env python3
"""
Headless-browser scraper for JS-rendered pages and moderate bot defense.

Requires:
    pip install playwright
    playwright install chromium

Usage:
    python stealth_scraper.py <url> [--wait=selector] [--screenshot]
    python stealth_scraper.py https://producthunt.com
    python stealth_scraper.py https://example.com --wait=".loaded" --screenshot

Output:
    Rendered page title + rendered HTML length. Optional screenshot at output/<slug>.png.
"""
import sys
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    raise SystemExit(
        "Install Playwright:\n"
        "  pip install playwright\n"
        "  playwright install chromium"
    )


def parse_args():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    url = sys.argv[1]
    wait_selector = None
    screenshot = False
    for arg in sys.argv[2:]:
        if arg.startswith("--wait="):
            wait_selector = arg.split("=", 1)[1]
        elif arg == "--screenshot":
            screenshot = True
    return url, wait_selector, screenshot


def slugify(url: str) -> str:
    return url.replace("https://", "").replace("http://", "").replace("/", "_").rstrip("_")


def main():
    url, wait_selector, screenshot = parse_args()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1440, "height": 900},
        )
        page = context.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=30000)

        if wait_selector:
            page.wait_for_selector(wait_selector, timeout=10000)
        else:
            page.wait_for_load_state("networkidle", timeout=15000)

        title = page.title()
        html = page.content()

        print(f"\ntitle: {title}")
        print(f"html length: {len(html):,} bytes\n")

        if screenshot:
            out_dir = Path("output")
            out_dir.mkdir(exist_ok=True)
            path = out_dir / f"{slugify(url)}.png"
            page.screenshot(path=str(path), full_page=True)
            print(f"screenshot: {path}")

        browser.close()


if __name__ == "__main__":
    main()
