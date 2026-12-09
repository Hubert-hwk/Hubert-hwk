"""Generate self-hosted Bento SVG stats and language cards from GitHub GraphQL API."""

from __future__ import annotations

import html
import json
import os
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_OWNER", "Hubert-hwk")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
    }
  }
}
"""


def fetch_github_stats() -> dict:
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN is required")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Hubert-hwk-profile-stats",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload:
        raise RuntimeError(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def render_stats_svg(stars: int, commits: int, prs: int, repos: int) -> str:
    return f"""<svg width="412" height="165" viewBox="0 0 412 165" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="412" y2="165" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0F172A" />
      <stop offset="100%" stop-color="#111827" />
    </linearGradient>
    <radialGradient id="glow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(380 20) scale(170 110)">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.16" />
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0" />
    </radialGradient>
  </defs>
  <style>
    .s {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif; }}
    .m {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }}
  </style>
  <rect x="1" y="1" width="410" height="163" rx="14" fill="url(#bg)" />
  <rect x="1" y="1" width="410" height="163" rx="14" fill="url(#glow)" />
  <rect x="1" y="1" width="410" height="163" rx="14" stroke="#1E293B" stroke-width="1.2" />

  <text x="22" y="34" class="s" font-size="14" font-weight="700" fill="#F8FAFC">GitHub Overview</text>
  <text x="390" y="34" text-anchor="end" class="m" font-size="11" fill="#64748B">@{html.escape(USERNAME)}</text>
  <line x1="22" y1="46" x2="390" y2="46" stroke="#1E293B" stroke-width="1" />

  <!-- Row 1: Stars & Commits -->
  <rect x="22" y="60" width="176" height="40" rx="9" fill="#0B1120" stroke="#1E293B" />
  <path d="M40 73l2.2 4.5 5 .7-3.6 3.5.8 5-4.4-2.3-4.4 2.3.8-5-3.6-3.5 5-.7L40 73z" fill="#FBBF24" />
  <text x="58" y="77" class="s" font-size="11" fill="#94A3B8">Total Stars</text>
  <text x="58" y="92" class="m" font-size="14" font-weight="700" fill="#F8FAFC">{stars}</text>

  <rect x="214" y="60" width="176" height="40" rx="9" fill="#0B1120" stroke="#1E293B" />
  <circle cx="232" cy="80" r="4.5" stroke="#38BDF8" stroke-width="2" />
  <line x1="223" y1="80" x2="227.5" y2="80" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" />
  <line x1="236.5" y1="80" x2="241" y2="80" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" />
  <text x="250" y="77" class="s" font-size="11" fill="#94A3B8">Commits (1Y)</text>
  <text x="250" y="92" class="m" font-size="14" font-weight="700" fill="#F8FAFC">{commits}</text>

  <!-- Row 2: PRs & Public Repos -->
  <rect x="22" y="109" width="176" height="40" rx="9" fill="#0B1120" stroke="#1E293B" />
  <circle cx="36" cy="123" r="2.5" stroke="#34D399" stroke-width="1.8" />
  <circle cx="36" cy="135" r="2.5" stroke="#34D399" stroke-width="1.8" />
  <circle cx="44" cy="135" r="2.5" stroke="#34D399" stroke-width="1.8" />
  <path d="M36 125.5v7M44 132.5v-5a2 2 0 0 0-2-2h-2.5" stroke="#34D399" stroke-width="1.6" stroke-linecap="round" />
  <text x="58" y="126" class="s" font-size="11" fill="#94A3B8">Pull Requests</text>
  <text x="58" y="141" class="m" font-size="14" font-weight="700" fill="#F8FAFC">{prs}</text>

  <rect x="214" y="109" width="176" height="40" rx="9" fill="#0B1120" stroke="#1E293B" />
  <rect x="225" y="121" width="14" height="16" rx="2.5" stroke="#A78BFA" stroke-width="1.8" />
  <line x1="229" y1="126" x2="235" y2="126" stroke="#A78BFA" stroke-width="1.6" stroke-linecap="round" />
  <line x1="229" y1="131" x2="235" y2="131" stroke="#A78BFA" stroke-width="1.6" stroke-linecap="round" />
  <text x="250" y="126" class="s" font-size="11" fill="#94A3B8">Public Repos</text>
  <text x="250" y="141" class="m" font-size="14" font-weight="700" fill="#F8FAFC">{repos}</text>
</svg>
"""


def render_langs_svg(langs: list[tuple[str, str, float]]) -> str:
    bar_width = 368
    x_cursor = 22.0
    bar_segments = []
    for i, (_, color, pct) in enumerate(langs):
        seg_w = max(4.0, bar_width * pct / 100.0)
        if i == len(langs) - 1:
            seg_w = max(2.0, 22.0 + bar_width - x_cursor)
        bar_segments.append(
            f'<rect x="{x_cursor:.1f}" y="60" width="{seg_w:.1f}" height="10" fill="{html.escape(color)}" />'
        )
        x_cursor += seg_w

    legend_items = []
    for idx, (name, color, pct) in enumerate(langs[:6]):
        col = idx % 2
        row = idx // 2
        lx = 22 + col * 190
        ly = 95 + row * 22
        legend_items.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{html.escape(color)}" />'
            f'<text x="{lx + 16}" y="{ly}" class="s" font-size="12" fill="#E2E8F0">{html.escape(name)}</text>'
            f'<text x="{lx + 174}" y="{ly}" text-anchor="end" class="m" font-size="11.5" fill="#94A3B8">{pct:.1f}%</text>'
        )

    return f"""<svg width="412" height="165" viewBox="0 0 412 165" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="412" y2="165" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0F172A" />
      <stop offset="100%" stop-color="#111827" />
    </linearGradient>
    <radialGradient id="glow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(380 20) scale(170 110)">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="0.16" />
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0" />
    </radialGradient>
    <clipPath id="barClip">
      <rect x="22" y="60" width="368" height="10" rx="5" />
    </clipPath>
  </defs>
  <style>
    .s {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif; }}
    .m {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }}
  </style>
  <rect x="1" y="1" width="410" height="163" rx="14" fill="url(#bg)" />
  <rect x="1" y="1" width="410" height="163" rx="14" fill="url(#glow)" />
  <rect x="1" y="1" width="410" height="163" rx="14" stroke="#1E293B" stroke-width="1.2" />

  <text x="22" y="34" class="s" font-size="14" font-weight="700" fill="#F8FAFC">Top Languages</text>
  <text x="390" y="34" text-anchor="end" class="m" font-size="11" fill="#64748B">by codebase size</text>
  <line x1="22" y1="46" x2="390" y2="46" stroke="#1E293B" stroke-width="1" />

  <g clip-path="url(#barClip)">
    {"".join(bar_segments)}
  </g>

  {"".join(legend_items)}
</svg>
"""


def main() -> None:
    user = fetch_github_stats()
    repos = user["repositories"]
    nodes = repos["nodes"]
    stars = sum(n["stargazerCount"] for n in nodes)

    contrib = user["contributionsCollection"]
    commits = contrib["totalCommitContributions"] + contrib["restrictedContributionsCount"]
    prs = contrib["totalPullRequestContributions"]
    repo_count = repos["totalCount"]

    lang_totals: dict[str, list] = {}
    for node in nodes:
        for edge in node["languages"]["edges"]:
            name = edge["node"]["name"]
            color = edge["node"]["color"] or "#64748B"
            size = edge["size"]
            if name not in lang_totals:
                lang_totals[name] = [color, 0]
            lang_totals[name][1] += size

    sorted_langs = sorted(lang_totals.items(), key=lambda x: x[1][1], reverse=True)[:6]
    total_bytes = sum(item[1][1] for item in sorted_langs) or 1
    langs_pct = [(name, color, size * 100.0 / total_bytes) for name, (color, size) in sorted_langs]

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / "stats.svg").write_text(render_stats_svg(stars, commits, prs, repo_count), encoding="utf-8")
    (ASSETS_DIR / "langs.svg").write_text(render_langs_svg(langs_pct), encoding="utf-8")
    print(f"Generated stats.svg (stars={stars}, commits={commits}, prs={prs}, repos={repo_count}) and langs.svg")


if __name__ == "__main__":
    main()
