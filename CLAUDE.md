# CLAUDE.md

Context for Claude Code sessions in this repo. Auto-loaded at session start.

## What this is

A three-layer scaffold for finding leads outside of Google Maps: e-commerce, SaaS, DTC, agencies, creators, B2B services. Every script runs standalone. Nothing here needs a database. Nothing here needs an account except Layer 02 (RapidAPI).

Human-facing overview: see `README.md`.

## The three layers (mental model)

Ascending cost. Never reach for a higher layer until the lower one has actually failed on a specific gap.

- **Layer 01** — free public data. Stdlib only. No auth. No cost. First-line for everything.
- **Layer 02** — RapidAPI marketplace. Per-endpoint free tiers of 50 to 500 req/month. Reach for when Layer 01 doesn't cover the data or when the target has anti-bot defense a naive scraper can't beat.
- **Layer 03** — direct scraping via `requests` + BeautifulSoup or Playwright. Last resort. Slower, brittler, ToS-adjacent.

## How to add a new source

1. Decide which layer it belongs to. Cheapest that works, always.
2. Create `layer_XX_.../<source_name>.py`.
3. Match the existing file conventions (below).
4. Add a row to that layer's `README.md` table.
5. Smoke-test it before committing: `python layer_XX_.../<source_name>.py <sample-arg>`. If it doesn't return real data end-to-end, don't commit it.

## File conventions (match these when writing new code)

- **Docstring at the top**, formatted like the existing scripts: purpose, requirements, usage, output. The docstring doubles as CLI help (it prints when required args are missing).
- **`load_env()` helper** if any env vars are needed. Copy from `layer_01_free/opencorporates.py`.
- **`parse_args()` for CLI**. Don't reach for `argparse` unless the arg shape is complex. Existing scripts stay minimal.
- **`main()` guarded by `if __name__ == "__main__":`**.
- **`urllib.request` over `requests`** for Layer 01. Keeps that layer zero-dep so the friend can run it right after `git clone` without `pip install`.
- **Every network call has a `timeout=`**. No unbounded blocking.
- **Handle HTTP 403 / 429 gracefully** with a message that tells the user what to do next. See `layer_01_free/reddit_search.py` for the two-host, two-user-agent fallback pattern.

## Safety rules

- **Never commit `.env`**. `.gitignore` excludes it. Verify before push.
- **API keys go in `.env` only.** Read via `os.environ.get()`. Never hardcode. Never `print` them.
- **Before adding a new external dependency**, ask if stdlib can do it. It usually can.
- **If asked to scrape a defended target** (LinkedIn profile pages, Instagram feeds, Facebook internals), route through Layer 02 (RapidAPI wrapper) instead. Don't build another cat-and-mouse scraper — it will break in a week.

## Testing

No test framework here on purpose. To verify a script works:

1. Run it against a real target: `python <script>.py <sample-arg>`
2. Confirm you got real data back, not just exit code 0. Exit 0 with empty output is a silent fail.
3. If it needs an API key, note that in the docstring under **Requires:**.

## The end-to-end example

`examples/dtc_pipeline.py` shows how Layers 01 and 02 connect. Read it before writing any new orchestration code. Copy that pattern for other verticals (SaaS, agencies, creators, B2B services).

## What NOT to do

- Add a database. Not needed. Write results to `output/` as JSON.
- Add a queue system, a scheduler, or a web UI. This is a scaffold, not a platform.
- Combine multiple sources into a shared helper module. Duplication across scripts is fine — it keeps each script self-contained and readable in isolation.
- Add TypeScript, Node, or any non-Python tooling. Python 3.9+ is the entire runtime story.
