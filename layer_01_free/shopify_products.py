#!/usr/bin/env python3
"""
Pull the full product catalog from any Shopify storefront.

Every Shopify store exposes /products.json publicly — no auth required.
Returns SKUs, titles, prices, variants, vendor tags, and inventory hints.

This is the highest-signal DTC brand discovery tactic in the entire stack.

Usage:
    python shopify_products.py <domain>
    python shopify_products.py allbirds.com
    python shopify_products.py www.gymshark.com

Output:
    Total product count + first 10 products (title, vendor, price range).
    Full JSON dump written to output/<domain>-products.json
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

USER_AGENT = "Mozilla/5.0 (Lead Triangulation Starter; +github.com/lead-triangulation-starter)"


def fetch_products(domain: str, limit: int = 250, page: int = 1) -> dict:
    if not domain.startswith("http"):
        domain = f"https://{domain}"
    domain = domain.rstrip("/")
    url = f"{domain}/products.json?limit={limit}&page={page}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise SystemExit(f"Not a Shopify store, or /products.json is disabled: {domain}")
        raise SystemExit(f"HTTP {e.code} fetching {url}")
    except urllib.error.URLError as e:
        raise SystemExit(f"Could not reach {url}: {e.reason}")


def fetch_all_products(domain: str) -> list:
    all_products = []
    page = 1
    while True:
        data = fetch_products(domain, page=page)
        products = data.get("products", [])
        if not products:
            break
        all_products.extend(products)
        if len(products) < 250:
            break
        page += 1
        if page > 20:
            print(f"Stopping at 20 pages ({len(all_products)} products) to protect against runaway.")
            break
    return all_products


def summarize(products: list) -> None:
    print(f"\nFound {len(products)} products.\n")
    for p in products[:10]:
        variants = p.get("variants", [])
        prices = [float(v.get("price", 0)) for v in variants if v.get("price")]
        price_range = f"${min(prices):.2f} to ${max(prices):.2f}" if prices else "no price"
        print(f"  {p.get('title', '?')}")
        print(f"    vendor: {p.get('vendor', '?')} | {len(variants)} variants | {price_range}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    domain = sys.argv[1]
    products = fetch_all_products(domain)
    summarize(products)

    out_dir = Path("output")
    out_dir.mkdir(exist_ok=True)
    slug = domain.replace("https://", "").replace("http://", "").replace("/", "_")
    out_path = out_dir / f"{slug}-products.json"
    out_path.write_text(json.dumps(products, indent=2))
    print(f"\nFull dump written to {out_path}")


if __name__ == "__main__":
    main()
