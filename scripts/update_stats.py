#!/usr/bin/env python3
"""Battle log — a self-hosted contribution graph + stats panel for a GitHub profile README.

Run by the `Update battle log` GitHub Action (see .github/workflows/update-stats.yml).
No third-party service: it asks GitHub's own GraphQL API and writes assets/battle-log.svg.

  env:  GH_TOKEN (or GITHUB_TOKEN)   LOGIN (profile username)
  usage: python scripts/update_stats.py [output.svg]
"""
import datetime as dt
import html
import json
import math
import os
import sys
import urllib.request

BG = "#0D1117"; PANEL = "#0B1418"; LINE = "#164040"; DEEP = "#0F2626"
TEAL = "#00C9A7"; TEAL2 = "#00A388"; TEAL3 = "#0A7A68"; TEAL4 = "#135A50"
SOFT = "#88DDCC"; TEXT = "#CFEFE8"; BODY = "#8FB8B0"; DIM = "#5C7C7A"; WHITE = "#E6FFFA"
ROSE = "#F28FAD"
FONT = "'JetBrains Mono','SF Mono','Fira Code',Consolas,'DejaVu Sans Mono',monospace"
JP = "'Noto Sans JP','Noto Sans CJK JP','Hiragino Kaku Gothic ProN','Yu Gothic','Meiryo',sans-serif"
RAMP = ["#101C20", "#0F4F47", TEAL3, TEAL2, TEAL]
LANG_COLORS = [TEAL, TEAL2, TEAL3, ROSE, TEAL4]
E = html.escape

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      nodes { languages(first: 6, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
  }
}
"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "battle-log"},
    )
    with urllib.request.urlopen(req, timeout=40) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    u = payload["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["date"], d["contributionCount"], d["weekday"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    return {"weeks": weeks, "total": cal["totalContributions"], "langs": top,
            "updated": dt.date.today().isoformat(), "login": login}


def stats(weeks):
    days = [d for w in weeks for d in w]
    today = dt.date.today().isoformat()
    days = [d for d in days if d[0] <= today]
    longest = run = 0
    for _, c, _ in days:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    cur = 0
    for i in range(len(days) - 1, -1, -1):
        if days[i][1] > 0:
            cur += 1
        elif i == len(days) - 1:
            continue  # today may still be empty
        else:
            break
    best = max(days, key=lambda d: d[1]) if days else ("", 0, 0)
    active = sum(1 for d in days if d[1] > 0)
    return {"current": cur, "longest": longest, "best": best, "active": active, "span": len(days)}


def render(data=None):
    W, H = 1000, 404
    pad = 28
    placeholder = data is None
    weeks = data["weeks"] if data else []
    ncol = 53
    pitch = (W - 2 * pad) / ncol
    cell = pitch - 3.2
    gx, gy = pad, 76
    cells, months = "", ""
    s = stats(weeks) if data else None
    mx = max([d[1] for w in weeks for d in w] + [1])
    best_date = s["best"][0] if s else None

    def level(c):
        return 0 if c == 0 else min(4, 1 + int(3 * (c - 1) / max(mx - 1, 1)) + (1 if c > 0 and mx == 1 else 0)) if mx > 1 else 4

    if data:
        offset = ncol - len(weeks)
        last_month, last_label_col = None, -99
        for wi, w in enumerate(weeks):
            col = wi + max(offset, 0)
            for date, c, wd in w:
                x = gx + col * pitch
                y = gy + wd * pitch
                lv = level(c)
                extra = f' stroke="{ROSE}" stroke-width="1.6"' if date == best_date and c > 0 else ""
                delay = (col * 0.012)
                cells += (f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3" fill="{RAMP[lv]}"{extra} opacity="0">'
                          f'<title>{date}: {c} contribution{"s" if c != 1 else ""}</title>'
                          f'<animate attributeName="opacity" from="0" to="1" dur="0.35s" begin="{delay:.2f}s" fill="freeze"/></rect>')
            m = dt.date.fromisoformat(w[0][0]).strftime("%b").upper()
            if m != last_month and col - last_label_col >= 3:
                months += f'<text x="{gx + col * pitch:.1f}" y="{gy - 12}" font-size="10" fill="{DIM}" letter-spacing="1.5">{m}</text>'
                last_month, last_label_col = m, col
            elif last_month is None:
                last_month = m
    else:
        for col in range(ncol):
            for row in range(7):
                cells += (f'<rect x="{gx + col * pitch:.1f}" y="{gy + row * pitch:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3" fill="{RAMP[0]}"/>')
        cells += (f'<g><rect x="{W/2-250}" y="{gy+36}" width="500" height="54" rx="8" fill="{BG}" stroke="{ROSE}" stroke-opacity="0.7"/>'
                  f'<text x="{W/2}" y="{gy+59}" font-size="13" fill="{ROSE}" text-anchor="middle" letter-spacing="2">AWAITING FIRST SYNC</text>'
                  f'<text x="{W/2}" y="{gy+78}" font-size="11" fill="{BODY}" text-anchor="middle">Actions tab → “Update battle log” → Run workflow</text></g>')

    # legend
    lx = W - pad - 5 * 17 - 80
    ly = gy + 7 * pitch + 6
    legend = f'<text x="{lx}" y="{ly+10}" font-size="10" fill="{DIM}">LESS</text>'
    for i in range(5):
        legend += f'<rect x="{lx + 38 + i * 17}" y="{ly}" width="13" height="13" rx="3" fill="{RAMP[i]}"/>'
    legend += f'<text x="{lx + 38 + 5 * 17 + 4}" y="{ly+10}" font-size="10" fill="{DIM}">MORE</text>'

    # tiles
    tiles = [
        ("TOTAL · LAST YEAR", f'{data["total"]:,}' if data else "—", "contributions"),
        ("CURRENT STREAK", f'{s["current"]}' if s else "—", "days in a row"),
        ("LONGEST STREAK", f'{s["longest"]}' if s else "—", "days"),
        ("BEST DAY", f'{s["best"][1]}' if s else "—", s["best"][0] if s else "peak output"),
        ("ACTIVE DAYS", f'{round(100 * s["active"] / max(s["span"], 1))}%' if s else "—", "of the last year"),
    ]
    tw = (W - 2 * pad - 4 * 14) / 5
    ty = ly + 34
    tl = ""
    for i, (lab, val, sub) in enumerate(tiles):
        x = pad + i * (tw + 14)
        hot = i == 3
        tl += (f'<polygon points="{x+12:.1f},{ty} {x+tw:.1f},{ty} {x+tw-12:.1f},{ty+78} {x:.1f},{ty+78}" fill="{DEEP}" stroke="{ROSE if hot else LINE}" stroke-opacity="{0.8 if hot else 1}"/>'
               f'<text x="{x+22:.1f}" y="{ty+22}" font-size="9.5" fill="{DIM}" letter-spacing="2">{lab}</text>'
               f'<text x="{x+22:.1f}" y="{ty+54}" font-size="28" font-weight="800" fill="{ROSE if hot else TEAL}">{E(val)}</text>'
               f'<text x="{x+22:.1f}" y="{ty+69}" font-size="10" fill="{BODY}">{E(sub)}</text>')

    # language bar
    by = ty + 78 + 28
    lang = f'<text x="{pad}" y="{by}" font-size="10" fill="{DIM}" letter-spacing="2">TOP LANGUAGES · PUBLIC REPOS</text>'
    if data and data["langs"]:
        tot = sum(sz for _, sz in data["langs"]) or 1
        x = pad
        full = W - 2 * pad
        for i, (name, sz) in enumerate(data["langs"]):
            wseg = full * sz / tot
            lang += f'<polygon points="{x+6:.1f},{by+10} {x+wseg:.1f},{by+10} {x+wseg-6:.1f},{by+22} {x:.1f},{by+22}" fill="{LANG_COLORS[i % 5]}"/>'
            lang += f'<text x="{x+2:.1f}" y="{by+40}" font-size="10.5" fill="{TEXT}">{E(name)} <tspan fill="{DIM}">{100*sz/tot:.0f}%</tspan></text>'
            x += wseg
    else:
        lang += f'<rect x="{pad}" y="{by+10}" width="{W-2*pad}" height="12" rx="3" fill="{DEEP}"/>'

    status = f'UPDATED {data["updated"]}' if data else "WAITING FOR DATA"
    body = f"""
    <path d="M0.5 28 L28 0.5 H{W-0.5} V{H-28} L{W-28} {H-0.5} H0.5 Z" fill="{PANEL}" stroke="{LINE}"/>
    <path d="M0.5 28 L28 0.5 H120" stroke="{TEAL}" stroke-width="2"/>
    <text x="{pad}" y="34" font-size="13" font-weight="700" fill="{TEAL}" letter-spacing="4">BATTLE LOG</text>
    <text x="{pad+150}" y="34" font-size="13" fill="{ROSE}" font-family="{JP}">戦績</text>
    <text x="{W-pad}" y="34" font-size="10.5" fill="{DIM}" text-anchor="end" letter-spacing="2">{status}</text>
    {months}{cells}{legend}{tl}{lang}
    """
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" '
            f'role="img" aria-label="GitHub contribution heatmap and stats" font-family="{FONT}"><title>Battle log — contributions</title>'
            f'<rect width="{W}" height="{H}" fill="{BG}"/>{body}</svg>')


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/battle-log.svg"
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    login = os.environ.get("LOGIN") or os.environ.get("GITHUB_REPOSITORY_OWNER")
    if not token or not login:
        raise SystemExit("Set GH_TOKEN and LOGIN (or run inside GitHub Actions).")
    data = fetch(login, token)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(data))
    print(f"wrote {out}: {data['total']} contributions, {len(data['weeks'])} weeks")


if __name__ == "__main__":
    main()
