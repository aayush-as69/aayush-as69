"""Build assets/languages.svg from the language bytes of the owner's public, non-fork repos."""
import json, os, sys, urllib.request
from collections import Counter
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "aayush-as69")
SKIP_REPOS = {USER}                       # the profile repo itself
SKIP_LANGS = {"Dockerfile", "Procfile", "Makefile", "Mako"}
COLORS = {"Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "HTML": "#e34c26",
          "CSS": "#663399", "Shell": "#89e051", "SQL": "#e38c00", "Kotlin": "#A97BFF", "Java": "#b07219",
          "C": "#555555", "C++": "#f34b7d", "Go": "#00ADD8", "Rust": "#dea584", "Jupyter Notebook": "#DA5B0B"}
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "languages.svg")


def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}", headers={
        "Accept": "application/vnd.github+json", "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def collect():
    totals, page = Counter(), 1
    while True:
        repos = api(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        if not repos:
            return totals
        for r in repos:
            if not r["fork"] and not r["private"] and r["name"] not in SKIP_REPOS:
                totals.update(api(f"/repos/{USER}/{r['name']}/languages"))
        page += 1


def render(totals, top=6):
    totals = Counter({k: v for k, v in totals.items() if k not in SKIP_LANGS})
    total = sum(totals.values()) or 1
    items = [(k, v / total * 100) for k, v in totals.most_common(top)]
    rest = 100 - sum(p for _, p in items)
    if rest >= 0.1:
        items.append(("Other", rest))
    W, X0, BW = 467, 25, 417
    bar, x = [], X0
    for name, pct in items:
        w = BW * pct / 100
        bar.append(f'<rect x="{x:.2f}" y="55" width="{w:.2f}" height="8" fill="{COLORS.get(name, "#8b949e")}"/>')
        x += w
    legend = []
    for i, (name, pct) in enumerate(items):
        cx, cy = X0 + (i % 2) * 210, 98 + (i // 2) * 26
        legend.append(f'<circle cx="{cx + 5}" cy="{cy - 5}" r="5" fill="{COLORS.get(name, "#8b949e")}"/>'
                      f'<text x="{cx + 18}" y="{cy}" class="l">{escape(name)} <tspan class="p">{pct:.1f}%</tspan></text>')
    H = 98 + ((len(items) + 1) // 2) * 26 + 6
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Most used languages: {escape(', '.join(f'{n} {p:.1f}%' for n, p in items))}">
<style>.t{{font:600 18px 'Segoe UI',Ubuntu,'Helvetica Neue',sans-serif;fill:#70a5fd}}.l{{font:400 12px 'Segoe UI',Ubuntu,'Helvetica Neue',sans-serif;fill:#38bdae}}.p{{fill:#a9b1d6}}</style>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="4.5" fill="#1a1b27"/>
<text x="{X0}" y="35" class="t">Most Used Languages</text>
<clipPath id="b"><rect x="{X0}" y="55" width="{BW}" height="8" rx="4"/></clipPath>
<g clip-path="url(#b)">{''.join(bar)}</g>
{''.join(legend)}
</svg>
'''


if __name__ == "__main__":
    if len(sys.argv) > 1:                 # local use: language JSON files instead of the API
        totals = Counter()
        for f in sys.argv[1:]:
            totals.update(json.load(open(f)))
    else:
        totals = collect()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(render(totals))
    print("wrote", os.path.normpath(OUT))
