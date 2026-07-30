# Layer 03: Direct scraping

For anything Layers 01 and 02 don't cover.

## Two scripts, two use cases

| Script | Uses | When to reach for it |
|---|---|---|
| `basic_scraper.py` | `requests` + `beautifulsoup4` | Static HTML pages, no JS render needed |
| `stealth_scraper.py` | Playwright (headless Chromium) | JS-rendered pages, moderate bot defense |

## Rule of thumb

1. Try the target URL with `basic_scraper.py` first — it's 100x faster.
2. If the response is missing the data you want (usually because the site renders content client-side), switch to `stealth_scraper.py`.
3. If Playwright still gets blocked or challenged, the target is defended enough that a RapidAPI wrapper (Layer 02) is worth paying for.

## Playwright setup

The stealth scraper needs Playwright installed separately:

```bash
pip install playwright
playwright install chromium
```

Only do this if you actually need it.

## Ethics + legal

Scraping sits in a grey zone. Rules of thumb:
- Respect `robots.txt` — read it before scraping (`https://<site>/robots.txt`).
- Rate-limit yourself. 1 request/second is safe. 10/second gets you blocked.
- Public data (no login required, no paywall) is legally safer to scrape than private data.
- Never scrape behind a login you don't own.
- If a site has a public API, use it instead of scraping.

None of the above is legal advice. High-volume commercial scraping deserves a lawyer.
