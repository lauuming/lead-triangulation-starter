# Layer 02: RapidAPI marketplace

RapidAPI is a marketplace with thousands of small APIs. Each has its own free tier (typically 50 to 500 requests per month), so you can use several without ever paying.

## One-time setup

1. Sign up at [rapidapi.com](https://rapidapi.com) (free)
2. Copy your key from the dashboard
3. Add it to `.env` at the repo root as `RAPIDAPI_KEY=...`
4. For each script below, visit the linked API page on RapidAPI and click **Subscribe** on the free plan

Important: a subscription is per-API, not account-wide. Subscribing to one API doesn't unlock others.

## Scripts

| Script | API to subscribe to | Free tier |
|---|---|---|
| `shopify_stores_info.py` | [Shopify Stores Info](https://rapidapi.com/hub) — search "Shopify Stores Info" | ~50 req/mo |
| `email_finder.py` | Email Finder (search RapidAPI for the current top-rated one) | ~50-100 req/mo |
| `email_verifier.py` | Email Verifier (search RapidAPI for current top-rated) | ~50-100 req/mo |

The specific API providers on RapidAPI shift regularly. Rather than hard-coding one that may disappear, each script points at a search query. Pick the current top-rated one and paste the endpoint URL into the config block at the top of the script.

## The value pattern

The reason to use RapidAPI over building your own scraper: the provider handles anti-bot for you. For sources like LinkedIn or Instagram where direct scraping is unreliable, a RapidAPI wrapper is worth $0-$10/month to skip the arms race.
