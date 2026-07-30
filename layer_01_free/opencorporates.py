#!/usr/bin/env python3
"""
Search OpenCorporates for company records worldwide.

Access levels:
    - Web search (no auth):  unlimited but rate-limited, returns HTML
    - Free API tier:         500 calls/month with a free API key, returns JSON

To get an API key: register at https://opencorporates.com/api_accounts
Then either export OPENCORPORATES_API_KEY or add it to .env.

Usage:
    python opencorporates.py "<company name>" [--jurisdiction=us_ca]
    python opencorporates.py "OpenAI"
    python opencorporates.py "Anthropic" --jurisdiction=us_de

Output:
    Company name, jurisdiction, status, incorporation date, OC page URL.
"""
import json
import os
import sys
import urllib.request
import urllib.parse
from pathlib import Path


def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def search(name: str, jurisdiction: str = "") -> dict:
    params = {"q": name, "format": "json"}
    if jurisdiction:
        params["jurisdiction_code"] = jurisdiction
    api_key = os.environ.get("OPENCORPORATES_API_KEY")
    if api_key:
        params["api_token"] = api_key
    url = f"https://api.opencorporates.com/v0.4/companies/search?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Lead Triangulation Starter"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read())


def parse_args():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    name = sys.argv[1]
    jurisdiction = ""
    for arg in sys.argv[2:]:
        if arg.startswith("--jurisdiction="):
            jurisdiction = arg.split("=", 1)[1]
    return name, jurisdiction


def main():
    load_env()
    name, jurisdiction = parse_args()
    data = search(name, jurisdiction=jurisdiction)
    results = data.get("results", {})
    companies = results.get("companies", [])
    total = results.get("total_count", 0)

    print(f"\n{total} total companies matched '{name}'" + (f" in {jurisdiction}" if jurisdiction else ""))
    print(f"Showing first {len(companies)}:\n")

    for entry in companies[:20]:
        c = entry.get("company", {})
        print(f"  {c.get('name', '?')}")
        print(f"    jurisdiction: {c.get('jurisdiction_code', '?')} | status: {c.get('current_status', '?')}")
        print(f"    incorporated: {c.get('incorporation_date', '?')} | number: {c.get('company_number', '?')}")
        print(f"    url: {c.get('opencorporates_url', '?')}")
        print()


if __name__ == "__main__":
    main()
