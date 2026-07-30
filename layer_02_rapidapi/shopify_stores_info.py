#!/usr/bin/env python3
"""
Enrich a Shopify domain with store-level details (name, contact, tech signals).

Wraps a RapidAPI Shopify-Stores-Info endpoint. Search the RapidAPI marketplace
for the current top-rated "Shopify Stores Info" API, subscribe to its free tier,
and update the CONFIG block below with the specific endpoint URL and host header.

Requires:
    RAPIDAPI_KEY in .env

Usage:
    python shopify_stores_info.py <domain>
    python shopify_stores_info.py allbirds.com
"""
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path


# ============================================================
# CONFIG — update these two values from the RapidAPI page for
# the specific "Shopify Stores Info" API you subscribe to.
# ============================================================
API_HOST = "shopify-stores-info.p.rapidapi.com"
API_ENDPOINT = "/shopify/stores/info"
# ============================================================


def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def fetch_store_info(domain: str) -> dict:
    api_key = os.environ.get("RAPIDAPI_KEY")
    if not api_key:
        raise SystemExit("Set RAPIDAPI_KEY in .env (see .env.example).")

    url = f"https://{API_HOST}{API_ENDPOINT}?domain={domain}"
    headers = {
        "x-rapidapi-key": api_key,
        "x-rapidapi-host": API_HOST,
    }
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        raise SystemExit(f"HTTP {e.code}: {body}\n\nCheck API_HOST/API_ENDPOINT in this file — they may need updating for the specific API you subscribed to.")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    load_env()
    data = fetch_store_info(sys.argv[1])
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
