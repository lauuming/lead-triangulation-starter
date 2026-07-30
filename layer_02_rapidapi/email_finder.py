#!/usr/bin/env python3
"""
Find an email address by first name, last name, and company domain.

Wraps a RapidAPI email-finder endpoint. The specific top-rated provider on
RapidAPI changes; search "Email Finder" in the marketplace, subscribe to the
free tier, and update the CONFIG block below with your endpoint.

Requires:
    RAPIDAPI_KEY in .env

Usage:
    python email_finder.py <first> <last> <domain>
    python email_finder.py Elon Musk tesla.com
"""
import json
import os
import sys
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path


# ============================================================
# CONFIG — update these from the RapidAPI page of the
# email-finder API you subscribe to.
# ============================================================
API_HOST = "email-finder-endpoint.p.rapidapi.com"
API_ENDPOINT = "/api/v1/email-finder"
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


def find_email(first: str, last: str, domain: str) -> dict:
    api_key = os.environ.get("RAPIDAPI_KEY")
    if not api_key:
        raise SystemExit("Set RAPIDAPI_KEY in .env (see .env.example).")

    params = {"first_name": first, "last_name": last, "domain": domain}
    url = f"https://{API_HOST}{API_ENDPOINT}?{urllib.parse.urlencode(params)}"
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
        raise SystemExit(f"HTTP {e.code}: {body}\n\nCheck API_HOST/API_ENDPOINT in this file.")


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    load_env()
    data = find_email(sys.argv[1], sys.argv[2], sys.argv[3])
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
