# Layer 01: Free public data

Zero auth, zero cost, hit with the Python standard library.

| Script | What it pulls | Example |
|---|---|---|
| `shopify_products.py` | Full product catalog for any Shopify store | `python shopify_products.py allbirds.com` |
| `sec_edgar.py` | SEC filings by keyword | `python sec_edgar.py "climate tech" --forms=S-1` |
| `opencorporates.py` | Global corporate registry (free key optional) | `python opencorporates.py "Anthropic"` |
| `reddit_search.py` | Reddit posts by keyword (see note below) | `python reddit_search.py "recommend accounting software"` |
| `github_org.py` | GitHub org signals: repos, activity, hiring | `python github_org.py vercel` |
| `crtsh_subdomains.py` | Subdomains via SSL cert logs | `python crtsh_subdomains.py openai.com` |

## A note on Reddit

Reddit tightened access to its public JSON endpoints in mid-2023. Anonymous
scripts often get HTTP 403. `reddit_search.py` tries two workaround paths and
exits with clear instructions if both fail. For reliable access, register a
free "script" app at https://www.reddit.com/prefs/apps and use `praw` — it
takes about 5 minutes and unlocks the real API.

## Optional environment variables

None are required. Two speed things up:

- `GITHUB_TOKEN` raises `github_org.py` from 60 req/hr to 5,000 req/hr.
- `OPENCORPORATES_API_KEY` unlocks the JSON API (500 req/mo free tier).

Copy `../.env.example` to `../.env` and fill in what you have.

## What's not here (but you can add)

- **Facebook Ads Library** — the UI is public but scraping it needs a headless browser (see `../layer_03_scraping/stealth_scraper.py`).
- **Google Ads Transparency Center** — same, headless browser needed.
- **USPTO trademark search** — public search UI at tmsearch.uspto.gov; scrape via Layer 03.
- **Job boards (LinkedIn Jobs, Wellfound, YC Work at a Startup)** — public URLs, scrape via Layer 03 with the Playwright example.

If you build wrappers for any of these, add them to this folder.
