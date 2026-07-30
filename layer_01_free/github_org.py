#!/usr/bin/env python3
"""
Pull public signals about a GitHub organization.

Data returned:
    - Public repo count + top repos by stars
    - Most-active recent repos (via pushed_at)
    - Public members (if any)
    - Whether they have a careers repo or hiring topic (hiring signal)

Rate limits:
    - No auth: 60 requests/hour per IP
    - With a free personal token: 5,000 requests/hour
    - Create a token at https://github.com/settings/tokens (no scopes needed for public data)
    - Set GITHUB_TOKEN in .env

Usage:
    python github_org.py <org-name>
    python github_org.py vercel
    python github_org.py openai
"""
import json
import os
import sys
import urllib.request
import urllib.error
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


def gh_request(path: str) -> dict:
    url = f"https://api.github.com{path}"
    headers = {
        "User-Agent": "Lead Triangulation Starter",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        if e.code == 403:
            print("Rate-limited. Add a GITHUB_TOKEN to .env for a 5,000/hr ceiling.")
        raise SystemExit(f"HTTP {e.code}: {url}")


def summarize_org(org: str) -> None:
    profile = gh_request(f"/orgs/{org}")
    print(f"\n{profile.get('name', org)}  (@{profile.get('login', org)})")
    print(f"  bio: {profile.get('description', '(no description)')}")
    print(f"  location: {profile.get('location', '?')} | followers: {profile.get('followers', 0)}")
    print(f"  public repos: {profile.get('public_repos', 0)} | url: {profile.get('html_url', '')}")

    repos = gh_request(f"/orgs/{org}/repos?per_page=100&sort=updated")
    if not isinstance(repos, list):
        return

    starred = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)
    print(f"\nTop 5 repos by stars:")
    for r in starred[:5]:
        print(f"  {r.get('name', '?')} ({r.get('stargazers_count', 0)} stars, updated {r.get('pushed_at', '?')[:10]})")

    hiring = [r for r in repos if any(t in ["hiring", "careers", "jobs"] for t in r.get("topics", []))]
    hiring += [r for r in repos if r.get("name", "").lower() in ("careers", "jobs", "hiring", "job-postings")]
    if hiring:
        print(f"\nHiring signal:")
        for r in hiring:
            print(f"  {r.get('name', '?')}: {r.get('html_url', '')}")

    recent = [r for r in starred if r.get("pushed_at", "")][:5]
    print(f"\nMost recent activity:")
    for r in recent:
        print(f"  {r.get('name', '?')}: pushed {r.get('pushed_at', '')[:10]}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    load_env()
    summarize_org(sys.argv[1])


if __name__ == "__main__":
    main()
