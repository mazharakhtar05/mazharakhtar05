#!/usr/bin/env python3
"""Fetch live GitHub contributions (2024-2026), repos, stars, pinned items, and latest commit."""

import json
import os
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "mazharakhtar05")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path("data/contributions.json")

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
    y2024: contributionsCollection(from: "2024-01-01T00:00:00Z", to: "2024-12-31T23:59:59Z") {
      contributionCalendar { totalContributions }
    }
    y2025: contributionsCollection(from: "2025-01-01T00:00:00Z", to: "2025-12-31T23:59:59Z") {
      contributionCalendar { totalContributions }
    }
    y2026: contributionsCollection(from: "2026-01-01T00:00:00Z", to: "2026-12-31T23:59:59Z") {
      contributionCalendar { totalContributions }
    }
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER, first: 100, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        stargazerCount
        forkCount
        url
        pushedAt
        primaryLanguage {
          name
          color
        }
        defaultBranchRef {
          target {
            ... on Commit {
              messageHeadline
              committedDate
            }
          }
        }
      }
    }
    pinnedItems(first: 4, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          description
          stargazerCount
          forkCount
          url
          primaryLanguage {
            name
            color
          }
        }
      }
    }
  }
}
"""


def main() -> None:
    if not TOKEN:
        raise SystemExit("GITHUB_TOKEN is required to fetch GitHub data.")

    payload = json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "readme-cards-updater",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))

    if "errors" in raw:
        raise SystemExit(f"GitHub GraphQL errors: {raw['errors']}")

    user = raw["data"]["user"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    repos = user["repositories"]
    repo_nodes = repos["nodes"] or []
    total_stars = sum(r.get("stargazerCount", 0) for r in repo_nodes)

    pinned = [p for p in (user["pinnedItems"]["nodes"] or []) if p]
    seen_names = {p["name"] for p in pinned}
    for r in repo_nodes:
        if len(pinned) >= 4:
            break
        if r["name"] not in seen_names and r["name"] != USERNAME:
            pinned.append(r)
            seen_names.add(r["name"])

    latest_commit = {
        "repo": USERNAME,
        "url": f"https://github.com/{USERNAME}",
        "message": "Shipping ML & Data pipelines",
        "date": "",
    }
    for r in repo_nodes:
        ref = r.get("defaultBranchRef") or {}
        tgt = ref.get("target") or {}
        if tgt.get("messageHeadline"):
            latest_commit = {
                "repo": r["name"],
                "url": r.get("url", f"https://github.com/{USERNAME}/{r['name']}"),
                "message": tgt["messageHeadline"],
                "date": (tgt.get("committedDate") or "")[:10],
            }
            break

    out = {
        "totalContributions": calendar["totalContributions"],
        "weeks": calendar["weeks"],
        "yearly": {
            "2024": user["y2024"]["contributionCalendar"]["totalContributions"],
            "2025": user["y2025"]["contributionCalendar"]["totalContributions"],
            "2026": user["y2026"]["contributionCalendar"]["totalContributions"],
        },
        "repoCount": repos["totalCount"],
        "totalStars": total_stars,
        "pinned": pinned[:4],
        "latestCommit": latest_commit,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Saved live data: {out['totalContributions']} contributions, {out['repoCount']} repos, {total_stars} stars")


if __name__ == "__main__":
    main()
