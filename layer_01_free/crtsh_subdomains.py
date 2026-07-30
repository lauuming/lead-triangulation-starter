#!/usr/bin/env python3
"""
Find all subdomains for a target domain via SSL certificate transparency logs.

crt.sh is a public service that indexes every SSL certificate ever issued.
Since companies request certificates for internal subdomains too, this often
reveals staging environments, admin panels, and dev servers — strong signals
of active engineering work.

No auth. Rate-limited by crt.sh (be polite, no more than a few requests/second).

Usage:
    python crtsh_subdomains.py <domain>
    python crtsh_subdomains.py openai.com
    python crtsh_subdomains.py shopify.com

Output:
    Deduplicated list of subdomains found in cert logs.
"""
import json
import sys
import urllib.request
import urllib.parse


def fetch_subdomains(domain: str) -> set:
    url = f"https://crt.sh/?q={urllib.parse.quote(domain)}&output=json"
    req = urllib.request.Request(url, headers={"User-Agent": "Lead Triangulation Starter"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())

    subs = set()
    for entry in data:
        name = entry.get("name_value", "")
        for line in name.split("\n"):
            line = line.strip().lower().lstrip("*.")
            if line and line.endswith(domain.lower()):
                subs.add(line)
    return subs


def categorize(subs: set) -> dict:
    buckets = {
        "prod": [],
        "staging_dev": [],
        "internal_admin": [],
        "other": [],
    }
    staging_keywords = ("staging", "stage", "dev", "test", "qa", "preview", "sandbox", "beta")
    internal_keywords = ("admin", "internal", "vpn", "portal", "corp", "office", "ops")

    for s in sorted(subs):
        low = s.lower()
        if any(k in low for k in staging_keywords):
            buckets["staging_dev"].append(s)
        elif any(k in low for k in internal_keywords):
            buckets["internal_admin"].append(s)
        elif s == "www." + s.split(".", 1)[-1] or "." not in s.replace("." + s.split(".")[-2] + "." + s.split(".")[-1], ""):
            buckets["prod"].append(s)
        else:
            buckets["other"].append(s)
    return buckets


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    domain = sys.argv[1].lower().replace("https://", "").replace("http://", "").strip("/")
    print(f"\nFetching cert logs for {domain}...")
    subs = fetch_subdomains(domain)
    print(f"Found {len(subs)} unique subdomains.\n")

    buckets = categorize(subs)
    for label, items in buckets.items():
        if not items:
            continue
        print(f"[{label}] ({len(items)})")
        for s in items[:30]:
            print(f"  {s}")
        if len(items) > 30:
            print(f"  ... and {len(items) - 30} more")
        print()


if __name__ == "__main__":
    main()
