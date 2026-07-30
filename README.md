# Lead Triangulation Starter

A working scaffold for finding leads in industries where Google Maps isn't the source of truth: e-commerce, SaaS, DTC brands, agencies, creators, B2B services.

Every script here is runnable out of the box. Three layers, in order of cost:

1. **Layer 01** — free public data, no auth, no keys, no accounts
2. **Layer 02** — RapidAPI marketplace, cheap per-endpoint, most with a free tier
3. **Layer 03** — direct scraping, for anything the above two don't cover

Start with Layer 01. Only reach for Layer 02 when you hit a specific gap.

---

## Quickstart

### 1. Install Python 3.9+

If you don't have it: [python.org/downloads](https://www.python.org/downloads/). Any version 3.9 or newer works.

### 2. Clone this repo

```bash
git clone https://github.com/<your-account>/lead-triangulation-starter.git
cd lead-triangulation-starter
```

### 3. Install the (very small) dependencies

Layer 01 is stdlib-only. Layer 02 needs `requests`. Layer 03 needs `requests` and optionally `playwright`.

```bash
pip install -r requirements.txt
```

### 4. Run your first script

Pull the full product catalog from any Shopify store. No auth, no key:

```bash
python layer_01_free/shopify_products.py allbirds.com
```

You'll get back the store's SKUs, prices, and vendor tags. That's it, that's Layer 01.

---

## The three-layer stack

### Layer 01: Free public data

| Script | What it pulls | Uses |
|---|---|---|
| `shopify_products.py` | Full product catalog for any Shopify store | DTC brand discovery + catalog analysis |
| `sec_edgar.py` | SEC filings by keyword or company | Public company research, pre-IPO detection |
| `opencorporates.py` | Global corporate registry records | Entity verification, officer lookup |
| `reddit_search.py` | Reddit posts by keyword | Pain-point mining, intent capture |
| `github_org.py` | GitHub org signals: repos, hiring, activity | SaaS company qualification, tech-stack proof |
| `crtsh_subdomains.py` | Subdomains via SSL certificate logs | Staging + dev environment discovery |

All of these need zero setup. Just `python <script>.py <argument>`.

### Layer 02: RapidAPI marketplace

Each script in this folder is a wrapper around a single RapidAPI endpoint. To use them:

1. Sign up at [rapidapi.com](https://rapidapi.com) (free)
2. Subscribe to the specific API you want (each has its own free tier of 50 to 500 requests/month)
3. Copy your key into `.env` (see `.env.example`)

| Script | API | Free tier | Uses |
|---|---|---|---|
| `shopify_stores_info.py` | Shopify Stores Info | Yes | Enrich a Shopify domain with store details |
| `email_finder.py` | Email Finder | Yes | Find an email by name + domain |
| `email_verifier.py` | Email Verifier | Yes | Validate an email before sending |

Important: a RapidAPI subscription is per-API, not account-wide. Subscribing to one API doesn't unlock others.

### Layer 03: Direct scraping

For anything Layers 01 and 02 don't cover.

| Script | Tool | Best for |
|---|---|---|
| `basic_scraper.py` | requests + BeautifulSoup | Static HTML pages |
| `stealth_scraper.py` | Playwright | JS-rendered pages, moderate bot defense |

For heavy anti-bot targets (LinkedIn, Instagram profile pages), skip direct scraping and use a RapidAPI wrapper. It handles the anti-bot work.

---

## The pipeline pattern

Every lead-gen flow is three steps:

1. **Discovery** — pick one source from Layer 01 that maps to your industry
2. **Qualification** — cross-reference with one or two signal sources (ad spend, tech stack, hiring, revenue proxies)
3. **Contact** — email finder → email verifier

The `examples/dtc_pipeline.py` script wires all three together for a Shopify DTC use case. Read it. Copy it. Change the inputs to fit your industry.

---

## What to skip

- **Paid enrichment tools** you don't actually need. If Layer 01 covers 80% of the data, question whether the last 20% is worth $100 a month.
- **Direct LinkedIn profile scraping**. LinkedIn defends hard. Use a RapidAPI wrapper instead.
- **Any tool that requires its own paid plan on top of what's free here.** The free stack is bigger than most people realize.

---

## Verify before scaling

Every free-tier quota mentioned here needs re-verification before you build a pipeline against it at volume. Providers change limits without notice. Quick test: hit each endpoint ten times, watch the response headers for `X-RateLimit-*`, log the actual ceiling, then wire the automation.

---

## License

MIT. Use it however you want.
