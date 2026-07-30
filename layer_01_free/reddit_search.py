#!/usr/bin/env python3
"""
Search Reddit posts by keyword.

IMPORTANT: Reddit tightened access to its public JSON endpoints in mid-2023.
Anonymous requests often return HTTP 403. This script tries two workarounds
before giving up:

    1. old.reddit.com (sometimes still responds to anonymous requests)
    2. www.reddit.com with a browser-like User-Agent

If both fail, use the official Reddit API with an OAuth token:
    https://www.reddit.com/prefs/apps
    (create a "script" app, then use the client_id + client_secret to get
     a bearer token — see praw or asyncpraw for a Python wrapper)

Use cases:
    - Find people asking for tools like the one you sell (intent capture)
    - Mine pain-point language for cold outreach + landing page copy
    - Track competitor mentions

Usage:
    python reddit_search.py "<query>" [--subreddit=name] [--sort=new|top|relevance]
    python reddit_search.py "recommend accounting software"
    python reddit_search.py "shopify apps" --subreddit=ecommerce --sort=new
"""
import json
import sys
import urllib.request
import urllib.error
import urllib.parse

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
]

HOSTS = ["old.reddit.com", "www.reddit.com"]


def build_url(host: str, query: str, subreddit: str, sort: str, limit: int) -> str:
    params = {"q": query, "sort": sort, "limit": limit, "restrict_sr": "on" if subreddit else "off"}
    if subreddit:
        subreddit = subreddit.lstrip("r/")
        return f"https://{host}/r/{subreddit}/search.json?{urllib.parse.urlencode(params)}"
    return f"https://{host}/search.json?{urllib.parse.urlencode(params)}"


def search(query: str, subreddit: str = "", sort: str = "relevance", limit: int = 25) -> dict:
    last_error = None
    for host in HOSTS:
        for ua in USER_AGENTS:
            url = build_url(host, query, subreddit, sort, limit)
            req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    return json.loads(resp.read())
            except urllib.error.HTTPError as e:
                last_error = f"HTTP {e.code} at {host}"
                continue
            except urllib.error.URLError as e:
                last_error = f"{e.reason} at {host}"
                continue

    raise SystemExit(
        f"\nAll anonymous request paths failed ({last_error}).\n\n"
        "Reddit is blocking script access. Two ways forward:\n"
        "  1. Use the official API with OAuth. Create a script app at\n"
        "     https://www.reddit.com/prefs/apps and use `praw` or `asyncpraw`.\n"
        "  2. Route through a RapidAPI Reddit endpoint (Layer 02).\n"
    )


def parse_args():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    query = sys.argv[1]
    subreddit = ""
    sort = "relevance"
    for arg in sys.argv[2:]:
        if arg.startswith("--subreddit="):
            subreddit = arg.split("=", 1)[1]
        elif arg.startswith("--sort="):
            sort = arg.split("=", 1)[1]
    return query, subreddit, sort


def main():
    query, subreddit, sort = parse_args()
    data = search(query, subreddit=subreddit, sort=sort)
    posts = data.get("data", {}).get("children", [])

    print(f"\n{len(posts)} posts matched '{query}'" + (f" in r/{subreddit}" if subreddit else "") + f" (sort={sort})\n")

    for entry in posts:
        p = entry.get("data", {})
        print(f"  {p.get('title', '?')}")
        print(f"    r/{p.get('subreddit', '?')} | {p.get('ups', 0)} upvotes | {p.get('num_comments', 0)} comments")
        print(f"    https://reddit.com{p.get('permalink', '')}")
        print()


if __name__ == "__main__":
    main()
