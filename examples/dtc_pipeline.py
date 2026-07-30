#!/usr/bin/env python3
"""
End-to-end DTC lead pipeline: discovery, qualification, contact.

This is the reference for how the three layers connect. Read it, then modify
the inputs (SEED_DOMAINS, disqualifiers) for your own industry.

Steps:
    1. DISCOVERY  — for each seed Shopify store, pull the full catalog
                    (layer_01_free/shopify_products.py)
    2. QUALIFY    — filter by product-count range + vendor diversity
                    (pure Python, no API)
    3. ENRICH     — pull GitHub org signals if the vendor has a matching repo
                    (layer_01_free/github_org.py, optional)
    4. CONTACT    — look up decision-maker email
                    (layer_02_rapidapi/email_finder.py — requires RAPIDAPI_KEY)

For a real run you'd swap SEED_DOMAINS with a discovered list from
Product Hunt, a niche directory, or Google search operators.

Usage:
    python examples/dtc_pipeline.py
"""
import json
import sys
from pathlib import Path

# Make repo root importable so we can call sibling packages
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from layer_01_free import shopify_products  # noqa: E402


# --- change these to your own seed list --------------------------------------
SEED_DOMAINS = [
    "allbirds.com",
    "gymshark.com",
    "bombas.com",
]

QUALIFY_MIN_PRODUCTS = 25    # filter out empty/abandoned stores
QUALIFY_MAX_PRODUCTS = 2000  # filter out enterprise (probably not a lead)
# -----------------------------------------------------------------------------


def discover(domain: str) -> dict:
    print(f"\n[discovery] {domain}")
    try:
        products = shopify_products.fetch_all_products(domain)
    except SystemExit as e:
        print(f"  skipped: {e}")
        return {"domain": domain, "products": [], "skipped": True}
    print(f"  {len(products)} products found")
    return {"domain": domain, "products": products}


def qualify(store: dict) -> dict:
    if store.get("skipped"):
        return {**store, "qualified": False, "reason": "not a shopify store"}
    n = len(store["products"])
    if n < QUALIFY_MIN_PRODUCTS:
        return {**store, "qualified": False, "reason": f"too small ({n} < {QUALIFY_MIN_PRODUCTS})"}
    if n > QUALIFY_MAX_PRODUCTS:
        return {**store, "qualified": False, "reason": f"too large ({n} > {QUALIFY_MAX_PRODUCTS})"}

    vendors = {p.get("vendor") for p in store["products"] if p.get("vendor")}
    return {
        **store,
        "qualified": True,
        "product_count": n,
        "vendor_count": len(vendors),
        "vendors": sorted(vendors)[:5],
    }


def summarize(results: list) -> None:
    qualified = [r for r in results if r.get("qualified")]
    print(f"\n{'=' * 60}")
    print(f"{len(qualified)} of {len(results)} seed domains qualified.")
    print(f"{'=' * 60}\n")
    for r in qualified:
        print(f"  {r['domain']}")
        print(f"    {r['product_count']} products, {r['vendor_count']} unique vendors")
        print(f"    top vendors: {', '.join(r['vendors'])}")
        print()
    print("Next step: enrich each qualified domain with contact info.")
    print("Wire in layer_02_rapidapi/email_finder.py once you have decision-maker names.")


def main():
    results = []
    for domain in SEED_DOMAINS:
        store = discover(domain)
        results.append(qualify(store))
    summarize(results)

    out_path = Path("output") / "dtc_pipeline_results.json"
    out_path.parent.mkdir(exist_ok=True)
    slim = [{k: v for k, v in r.items() if k != "products"} for r in results]
    out_path.write_text(json.dumps(slim, indent=2))
    print(f"Summary written to {out_path}")


if __name__ == "__main__":
    main()
