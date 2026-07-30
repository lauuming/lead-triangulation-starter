#!/usr/bin/env python3
"""
Verify an email address is deliverable before sending.

Always run finder output through verifier before adding to a send list.
Sending to invalid mailboxes destroys sender reputation fast.

Wraps a RapidAPI email-verifier endpoint. Search "Email Verifier" on RapidAPI,
subscribe to the free tier, update CONFIG below.

Requires:
    RAPIDAPI_KEY in .env

Usage:
    python email_verifier.py <email>
    python email_verifier.py elon@tesla.com
"""
import json
import os
import sys
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path


# ============================================================
# CONFIG — update from your subscribed API's RapidAPI page.
# ============================================================
API_HOST = "email-verifier7.p.rapidapi.com"
API_ENDPOINT = "/api/verify"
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


def verify_email(email: str) -> dict:
    api_key = os.environ.get("RAPIDAPI_KEY")
    if not api_key:
        raise SystemExit("Set RAPIDAPI_KEY in .env (see .env.example).")

    url = f"https://{API_HOST}{API_ENDPOINT}?{urllib.parse.urlencode({'email': email})}"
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
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    load_env()
    data = verify_email(sys.argv[1])
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
