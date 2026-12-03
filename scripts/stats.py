"""Genera assets/stats.svg con datos de la API GraphQL de GitHub.

Uso: GITHUB_TOKEN=... python scripts/stats.py [usuario]
"""

import json
import os
import sys
import urllib.request
from collections import Counter
from pathlib import Path

from svgkit import (ACCENT, MUTED, PHOSPHOR, SUN, TEXT, esc, fonts_css, svg_doc,
                    window_defs, window_frame)

OUT = Path(__file__).resolve().parent.parent / "assets"
USER = sys.argv[1] if len(sys.argv) > 1 else "SpagnoloCarlos"
IGNORED_LANGS = {"Jupyter Notebook"}

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100, orderBy: {field: CREATED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def fetch():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("Falta GITHUB_TOKEN")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if "errors" in payload:
        sys.exit(json.dumps(payload["errors"], indent=2))
    return payload["data"]["user"]


def stats_svg(u):
    repos = u["repositories"]
    langs = Counter()
    for repo in repos["nodes"]:
        for edge in repo["languages"]["edges"]:
            if edge["node"]["name"] not in IGNORED_LANGS:
                langs[edge["node"]["name"]] += edge["size"]
    total = sum(langs.values()) or 1
    top = langs.most_common(6)
    since = u["createdAt"][:4]

    rows = [
        ("repos públicos", repos["totalCount"]),
        ("estrellas", sum(r["stargazerCount"] for r in repos["nodes"])),
        ("pull requests", u["pullRequests"]["totalCount"]),
        ("lenguaje principal", top[0][0] if top else "-"),
        ("último proyecto", repos["nodes"][0]["name"] if repos["nodes"] else "-"),
        ("en GitHub desde", since),
    ]

    W, H = 1200, 330
    left_title, right_title = "SYSTEM_STATS.LOG", "TOP_LANGS.SYS"
    bar_cells = 22

    stat_svg = "".join(
        f'<text x="44" y="{98 + i * 36}" class="vt" font-size="26" fill="{MUTED}">{esc(k)}</text>'
        f'<text x="{584 - 20}" y="{98 + i * 36}" text-anchor="end" class="vt" font-size="30" fill="{PHOSPHOR}">{esc(v)}</text>'
        f'<line x1="44" x2="{564}" y1="{106 + i * 36}" y2="{106 + i * 36}" stroke="{MUTED}" stroke-opacity="0.18" stroke-dasharray="2 4"/>'
        for i, (k, v) in enumerate(rows)
    )

    lang_svg = []
    for i, (name, size) in enumerate(top):
        pct = size / total * 100
        filled = max(1, round(pct / 100 * bar_cells))
        y = 98 + i * 36
        cells = "".join(
            f'<rect x="{784 + c * 14}" y="{y - 18}" width="11" height="20" '
            f'fill="{ACCENT if c < filled else MUTED}" fill-opacity="{1 if c < filled else 0.15}"/>'
            for c in range(bar_cells)
        )
        lang_svg.append(
            f'<text x="636" y="{y}" class="vt" font-size="26" fill="{TEXT}">{esc(name)}</text>'
            f"{cells}"
            f'<text x="{1156}" y="{y}" text-anchor="end" class="vt" font-size="26" fill="{SUN}">{pct:.1f}%</text>'
        )

    text_used = left_title + right_title + "".join(f"{k}{v}" for k, v in rows)
    text_used += "".join(n for n, _ in top) + "0123456789.%_"
    css = fonts_css(text_used)
    defs = window_defs("a", PHOSPHOR) + window_defs("b", ACCENT)
    body = f"""
{window_frame(8, 8, 576, H - 16, left_title, PHOSPHOR, "a")}
{stat_svg}
{window_frame(616, 8, 576, H - 16, right_title, ACCENT, "b")}
{"".join(lang_svg)}"""
    return svg_doc(W, H, defs, body, css, "Estadísticas de GitHub de Carlos Spagnolo")


if __name__ == "__main__":
    user = fetch()
    OUT.mkdir(exist_ok=True)
    (OUT / "stats.svg").write_text(stats_svg(user), encoding="utf-8")
    print("ok  assets/stats.svg")
