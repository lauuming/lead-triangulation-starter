#!/usr/bin/env python3
"""
Search SEC EDGAR full-text index for filings by keyword, company name, or ticker.

Free JSON API, no auth. Every filing from every public and soon-to-IPO US company.

Use cases:
    - 10-K reveals annual cash position, revenue, risks
    - S-1 reveals pre-IPO companies (great early-stage lead signal)
    - Form 4 reveals insider stock moves (a growth signal or a warning)
    - 8-K reveals material events (acquisitions, exec changes)

Usage:
    python sec_edgar.py "<search term>"
    python sec_edgar.py "artificial intelligence"
    python sec_edgar.py "climate tech" --forms=S-1
    python sec_edgar.py Tesla --forms=10-K

Note: SEC requests a User-Agent with contact info. Set SEC_USER_AGENT in .env
to override the default ("Lead Research contact@example.com").
"""
import json
import os
import sys
import urllib.request
import urllib.parse

DEFAULT_UA = "Lead Research contact@example.com"


def search(term: str, forms: str = "") -> dict:
    ua = os.environ.get("SEC_USER_AGENT", DEFAULT_UA)
    params = {"q": term}
    if forms:
        params["forms"] = forms
    url = f"https://efts.sec.gov/LATEST/search-index?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read())


def parse_args():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    term = sys.argv[1]
    forms = ""
    for arg in sys.argv[2:]:
        if arg.startswith("--forms="):
            forms = arg.split("=", 1)[1]
    return term, forms


def main():
    term, forms = parse_args()
    data = search(term, forms=forms)
    hits = data.get("hits", {}).get("hits", [])
    total = data.get("hits", {}).get("total", {}).get("value", 0)

    print(f"\n{total} total filings matched '{term}'" + (f" (form={forms})" if forms else ""))
    print(f"Showing first {len(hits)}:\n")

    for h in hits[:20]:
        src = h.get("_source", {})
        names = src.get("display_names", ["?"])
        print(f"  {names[0]}")
        print(f"    form: {src.get('form', '?')} | filed: {src.get('file_date', '?')}")
        adsh = src.get("adsh", "").replace("-", "")
        cik = (src.get("ciks") or ["?"])[0]
        if adsh and cik:
            print(f"    url: https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh}/{src.get('adsh', '')}-index.htm")
        print()


if __name__ == "__main__":
    main()
