#!/usr/bin/env python3
"""Generates cohesive dual-theme (dark & light) SVGs for Aashif Shadin's GitHub profile README.

Aesthetic: Midnight Obsidian & Moonlight Cyan — restrained modern neon with subtle anime HUD accents.
Supports `--fetch` to refresh live GitHub & LeetCode telemetry with safe offline fallback.
"""

import argparse
import html
import json
import math
import os
import re
import textwrap
import urllib.request
from collections import defaultdict
from datetime import datetime

E = html.escape

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, 'SF Mono', Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "canvas": "#0D1117",
        "card": "#11161F",
        "surface": "#161E2B",
        "chip": "#1A2332",
        "border": "#222C3D",
        "border_hi": "#1E5166",
        "accent": "#22D3EE",       # Electric Ice-Cyan (primary neon)
        "accent_soft": "#0E7490",
        "accent_dim": "#164E63",
        "indigo": "#818CF8",       # Moonlight Indigo (secondary accent)
        "indigo_dim": "#312E81",
        "gold": "#F59E0B",         # Straw-Hat Amber (micro-accent < 3%)
        "text": "#E6EDF3",
        "body": "#9BA7B8",
        "muted": "#64748B",
        "track": "#1C2536",
        "glow_op": "0.35",
        "wm_op": "0.055",
    },
    "light": {
        "canvas": "#FFFFFF",
        "card": "#F6F8FA",
        "surface": "#EEF2F6",
        "chip": "#E6ECF2",
        "border": "#D0D7DE",
        "border_hi": "#67E8F9",
        "accent": "#0891B2",
        "accent_soft": "#0E7490",
        "accent_dim": "#BAE6FD",
        "indigo": "#4F46E5",
        "indigo_dim": "#C7D2FE",
        "gold": "#D97706",
        "text": "#1F2328",
        "body": "#57606A",
        "muted": "#8C959F",
        "track": "#DFE5EC",
        "glow_op": "0.14",
        "wm_op": "0.06",
    },
}

DEFAULT_METRICS = {
    "username": "Aashif786",
    "lc_user": "Aashif_AK",
    "contributions": 615,
    "active_days": 91,
    "total_days": 366,
    "best_streak": 5,
    "current_streak": 1,
    "best_day_count": 33,
    "best_day_date": "2026-10-14",
    "public_repos": 22,
    "weekday": {"Mon": 114, "Tue": 89, "Wed": 112, "Thu": 159, "Fri": 111, "Sat": 22, "Sun": 8},
    "languages": [
        ("TypeScript", 72.6),
        ("Python", 11.8),
        ("Jupyter", 10.1),
        ("Java", 1.3),
        ("JavaScript", 1.2),
        ("Other", 3.0),
    ],
    "lc_total": 296,
    "lc_easy": 212,
    "lc_med": 75,
    "lc_hard": 9,
    "lc_rank": 539884,
}


def fetch_live_metrics(base: dict) -> dict:
    """Fetch public GitHub contributions, repo languages, and LeetCode stats with fallback."""
    m = dict(base)
    try:
        req = urllib.request.Request(
            f"https://github.com/users/{m['username']}/contributions",
            headers={"User-Agent": "Aashif786-Profile-Generator"},
        )
        page = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", "ignore")
        tips = dict(re.findall(r'for="([^"]+)"[^>]*>([^<]+)<', page))
        days = []
        for cell in re.finditer(r"<td\b([^>]+)>", page):
            attrs = cell.group(1)
            dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', attrs)
            im = re.search(r'id="([^"]+)"', attrs)
            if dm and im:
                tip = tips.get(im.group(1), "")
                cm = re.search(r"(\d+)\s+contribution", tip)
                days.append((dm.group(1), int(cm.group(1)) if cm else 0))
        if days:
            days.sort()
            wd = defaultdict(int)
            best = run = cur = 0
            for dt, cnt in days:
                wd[datetime.strptime(dt, "%Y-%m-%d").strftime("%a")] += cnt
                if cnt > 0:
                    run += 1
                    best = max(best, run)
                else:
                    run = 0
            for dt, cnt in reversed(days):
                if cnt > 0:
                    cur += 1
                elif cur > 0 or dt < days[-1][0]:
                    break
            best_dt, best_cnt = max(days, key=lambda x: x[1])
            m["total_days"] = len(days)
            m["contributions"] = sum(c for _, c in days)
            m["active_days"] = sum(1 for _, c in days if c > 0)
            m["best_streak"] = best
            m["current_streak"] = cur
            m["best_day_date"] = best_dt
            m["best_day_count"] = best_cnt
            m["weekday"] = {d: wd.get(d, 0) for d in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")}
    except Exception:
        pass

    try:
        headers = {"User-Agent": "Aashif786-Profile-Generator"}
        tok = os.environ.get("GITHUB_TOKEN")
        if tok:
            headers["Authorization"] = f"Bearer {tok}"
        req = urllib.request.Request(
            f"https://api.github.com/users/{m['username']}/repos?per_page=100&type=owner",
            headers=headers,
        )
        repos = json.loads(urllib.request.urlopen(req, timeout=10).read())
        own = [r for r in repos if not r.get("fork")]
        m["public_repos"] = len(own)
        totals = defaultdict(int)
        for r in own:
            lurl = r.get("languages_url")
            if not lurl:
                continue
            try:
                lreq = urllib.request.Request(lurl, headers=headers)
                d = json.loads(urllib.request.urlopen(lreq, timeout=8).read())
                for k, v in d.items():
                    label = "Jupyter" if k == "Jupyter Notebook" else k
                    totals[label] += v
            except Exception:
                pass
        if totals:
            total_b = sum(totals.values())
            sorted_l = sorted(totals.items(), key=lambda x: -x[1])
            top5 = [(k, round(v * 100.0 / total_b, 1)) for k, v in sorted_l[:5]]
            rest = round(max(0.0, 100.0 - sum(p for _, p in top5)), 1)
            if rest > 0.2:
                top5.append(("Other", rest))
            m["languages"] = top5
    except Exception:
        pass

    try:
        payload = json.dumps({
            "query": "query($u:String!){matchedUser(username:$u){submitStats{acSubmissionNum{difficulty count}} profile{ranking}}}",
            "variables": {"u": m["lc_user"]},
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://leetcode.com/graphql",
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
        )
        lc = json.loads(urllib.request.urlopen(req, timeout=10).read())
        user = lc.get("data", {}).get("matchedUser")
        if user:
            counts = {x["difficulty"]: x["count"] for x in user["submitStats"]["acSubmissionNum"]}
            m["lc_total"] = counts.get("All", m["lc_total"])
            m["lc_easy"] = counts.get("Easy", m["lc_easy"])
            m["lc_med"] = counts.get("Medium", m["lc_med"])
            m["lc_hard"] = counts.get("Hard", m["lc_hard"])
            m["lc_rank"] = user.get("profile", {}).get("ranking", m["lc_rank"])
    except Exception:
        pass

    return m


def wrap_lines(text: str, width: int, x: float, y: float, lh: float, size: float, fill: str, extra: str = "") -> tuple[str, int]:
    wrapped = textwrap.wrap(text, width)
    out = [
        f'<text x="{x}" y="{y + i * lh}" font-size="{size}" fill="{fill}" {extra}>{E(ln)}</text>'
        for i, ln in enumerate(wrapped)
    ]
    return "".join(out), len(wrapped)


def write_svg(out_dir: str, stem: str, mode: str, w: int, h: int, body: str, title: str, defs: str = "", css: str = ""):
    t = THEMES[mode]
    shared_defs = f"""
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.6" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="softglow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="7" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="neonLine" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="0.35" stop-color="{t['accent']}" stop-opacity="0.9"/>
      <stop offset="0.7" stop-color="{t['indigo']}" stop-opacity="0.85"/>
      <stop offset="1" stop-color="{t['indigo']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="cyanIndigo" x1="0" x2="1" y1="0" y2="1">
      <stop offset="0" stop-color="{t['accent']}"/>
      <stop offset="1" stop-color="{t['indigo']}"/>
    </linearGradient>
    {defs}
    """
    base_css = f"""
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
    @keyframes floatY {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
    @keyframes drift {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-180px); }} }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes scanline {{ 0% {{ transform: translateY(-10px); }} 100% {{ transform: translateY({h + 10}px); }} }}
    {css}
    """
    svg_doc = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'fill="none" role="img" aria-label="{E(title)}">'
        f"<title>{E(title)}</title>"
        f"<defs>{shared_defs}</defs>"
        f"<style>{base_css}</style>"
        f"{body}</svg>"
    )
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, f"{stem}-{mode}.svg"), "w", encoding="utf-8") as f:
        f.write(svg_doc)


# ───────────────────────── 1. HERO BANNER ─────────────────────────
def make_hero(out_dir: str, mode: str):
    t = THEMES[mode]
    w, h = 1000, 290

    # Sine waves for the cyber-ocean horizon on the right & bottom
    def wave_path(y_base: float, amp: float, period: float, phase: float) -> str:
        pts = []
        for x in range(360, w + period + 20, 12):
            y = y_base + amp * math.sin((x + phase) * 2 * math.pi / period)
            pts.append(f"{'M' if not pts else 'L'}{x} {y:.1f}")
        return " ".join(pts)

    w1 = wave_path(228, 7, 180, 0)
    w2 = wave_path(244, 5.5, 130, 50)
    w3 = wave_path(260, 4, 95, 25)

    # Crescent moon & anime horizon silhouette (straw-hat wanderer / katana deck)
    moon_cx, moon_cy = 835, 92
    sparks = [
        (690, 74, 1.8, "0s", t["accent"]),
        (745, 132, 1.4, "0.9s", t["indigo"]),
        (910, 62, 2.0, "1.6s", t["gold"]),
        (940, 148, 1.5, "0.4s", t["accent"]),
        (652, 168, 1.3, "1.2s", t["indigo"]),
        (882, 178, 1.6, "2.1s", t["accent"]),
    ]
    sparks_svg = "".join(
        f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{sc}" style="animation: pulse 3.2s ease-in-out {sd} infinite"/>'
        for sx, sy, sr, sd, sc in sparks
    )

    # Subtle anime HUD radar + Straw-Hat wanderer silhouette overlooking the Grand Line cyber-sea
    anime_scene = f"""
    <g clip-path="url(#heroClip)">
      <!-- Atmospheric Moonlight Glow -->
      <circle cx="{moon_cx}" cy="{moon_cy}" r="135" fill="url(#moonGlow)"/>
      <!-- Crescent Moon -->
      <circle cx="{moon_cx}" cy="{moon_cy}" r="36" fill="{t['indigo']}" fill-opacity="0.16" stroke="{t['indigo']}" stroke-opacity="0.45" stroke-width="1"/>
      <path d="M{moon_cx-6} {moon_cy-26} A26 26 0 1 0 {moon_cx+22} {moon_cy+14} A21 21 0 1 1 {moon_cx-6} {moon_cy-26} Z"
            fill="{t['text']}" fill-opacity="0.88" filter="url(#glow)"/>
      <!-- Orbital Telemetry Rings -->
      <circle cx="{moon_cx}" cy="{moon_cy}" r="62" stroke="{t['accent']}" stroke-opacity="0.18" stroke-dasharray="3 6">
        <animateTransform attributeName="transform" type="rotate" from="0 {moon_cx} {moon_cy}" to="360 {moon_cx} {moon_cy}" dur="42s" repeatCount="indefinite"/>
      </circle>
      <circle cx="{moon_cx}" cy="{moon_cy}" r="94" stroke="{t['indigo']}" stroke-opacity="0.14" stroke-dasharray="1 8">
        <animateTransform attributeName="transform" type="rotate" from="360 {moon_cx} {moon_cy}" to="0 {moon_cx} {moon_cy}" dur="58s" repeatCount="indefinite"/>
      </circle>
      {sparks_svg}

      <!-- Minimalist Katana Slash Accent across Horizon -->
      <path d="M560 205 L965 162" stroke="url(#slashGrad)" stroke-width="1.5" stroke-linecap="round"/>

      <!-- Animated Cyber-Ocean Waves (Grand Line) -->
      <path d="{w1}" stroke="{t['indigo']}" stroke-opacity="0.32" stroke-width="1.4" fill="none">
        <animateTransform attributeName="transform" type="translate" values="0 0;-180 0" dur="14s" repeatCount="indefinite"/>
      </path>
      <path d="{w2}" stroke="{t['accent']}" stroke-opacity="0.48" stroke-width="1.6" fill="none">
        <animateTransform attributeName="transform" type="translate" values="0 0;-130 0" dur="10s" repeatCount="indefinite"/>
      </path>
      <path d="{w3}" stroke="{t['accent']}" stroke-opacity="0.24" stroke-width="1.2" fill="none">
        <animateTransform attributeName="transform" type="translate" values="0 0;-95 0" dur="7.5s" repeatCount="indefinite"/>
      </path>

      <!-- Minimalist Anime Silhouette (Straw-Hat Wanderer on Cliff/Prow) -->
      <g transform="translate(725, 148)">
        <!-- Cliff/Deck silhouette -->
        <path d="M-38 82 L18 52 L64 56 L105 82 Z" fill="{t['surface']}" stroke="{t['border_hi']}" stroke-opacity="0.5"/>
        <!-- Character cloak & stance -->
        <path d="M18 54 L22 25 L34 25 L39 54 Z" fill="{t['card']}" stroke="{t['accent']}" stroke-opacity="0.7" stroke-width="1.2"/>
        <!-- Flowing scarf/cape -->
        <path d="M22 27 Q6 31 -6 26 Q8 36 22 33 Z" fill="{t['indigo']}" fill-opacity="0.65">
          <animate attributeName="d" values="M22 27 Q6 31 -6 26 Q8 36 22 33 Z;M22 27 Q5 24 -8 30 Q9 34 22 33 Z;M22 27 Q6 31 -6 26 Q8 36 22 33 Z" dur="3.6s" repeatCount="indefinite"/>
        </path>
        <!-- Head -->
        <circle cx="28" cy="18" r="6" fill="{t['card']}" stroke="{t['text']}" stroke-opacity="0.75" stroke-width="1.1"/>
        <!-- Iconic Straw Hat Brim & Ribbon -->
        <ellipse cx="28" cy="14" rx="15" ry="3.2" fill="{t['card']}" stroke="{t['gold']}" stroke-width="1.3"/>
        <path d="M20 13 Q28 3 36 13" fill="{t['card']}" stroke="{t['gold']}" stroke-width="1.2"/>
        <path d="M21.5 12.2 Q28 10.2 34.5 12.2" stroke="{t['gold']}" stroke-width="1.6"/>
        <!-- Subtle Katana Hilt on Back -->
        <line x1="16" y1="20" x2="38" y2="43" stroke="{t['accent']}" stroke-width="1.4" stroke-opacity="0.85"/>
      </g>
    </g>
    """

    defs = f"""
    <clipPath id="heroClip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16"/></clipPath>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="{t['muted']}" fill-opacity="0.22"/>
    </pattern>
    <radialGradient id="moonGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="{t['glow_op']}"/>
      <stop offset="0.55" stop-color="{t['indigo']}" stop-opacity="0.10"/>
      <stop offset="1" stop-color="{t['card']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="slashGrad" x1="0" x2="1">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="0.55" stop-color="{t['accent']}" stop-opacity="0.7"/>
      <stop offset="1" stop-color="{t['gold']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="typeClip">
      <rect x="48" y="200" width="0" height="26">
        <animate attributeName="width" from="0" to="395" dur="1.8s" begin="0.3s" fill="freeze"/>
      </rect>
    </clipPath>
    """

    body = f"""
    <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t['card']}" stroke="{t['border']}"/>
    <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="15.5" fill="url(#dots)" opacity="0.65"/>
    {anime_scene}

    <!-- Subtle Corner HUD Brackets -->
    <g stroke="{t['accent']}" stroke-opacity="0.55" stroke-width="1.5" stroke-linecap="round">
      <path d="M18 34 V18 H34"/>
      <path d="M{w-34} 18 H{w-18} V34"/>
    </g>

    <!-- Left Typography & Live Status -->
    <text x="48" y="54" class="mono" font-size="12" fill="{t['muted']}" letter-spacing="1.2">~/aashif-shadin <tspan fill="{t['accent']}">$</tspan> whoami --grand-line</text>

    <!-- Live Status Pill -->
    <rect x="48" y="70" width="328" height="26" rx="13" fill="{t['surface']}" stroke="{t['border_hi']}" stroke-opacity="0.85"/>
    <circle cx="65" cy="83" r="3.8" fill="{t['accent']}" style="animation: pulse 2s ease-in-out infinite"/>
    <text x="77" y="87" class="mono" font-size="10.5" fill="{t['text']}" letter-spacing="0.8">OPEN TO INTERNSHIPS  ·  COIMBATORE, IN</text>

    <!-- Main Name -->
    <text x="46" y="146" class="sans" font-size="52" font-weight="800" fill="{t['text']}" letter-spacing="-0.5">Aashif Shadin<tspan class="mono" font-size="16" font-weight="600" fill="{t['accent']}" dx="8" filter="url(#glow)">.dev</tspan></text>

    <!-- Subtitle -->
    <text x="48" y="178" class="mono" font-size="13" fill="{t['body']}" letter-spacing="2">AI ENGINEER  ·  FULL STACK  ·  DATA SCIENTIST</text>

    <!-- Animated Typing Tagline -->
    <text x="48" y="218" class="mono" font-size="15" fill="{t['text']}" clip-path="url(#typeClip)"><tspan fill="{t['accent']}">&gt;</tspan> Engineering systems that think &amp; ship.</text>
    <rect x="427" y="203" width="8" height="17" rx="1.5" fill="{t['accent']}" style="animation: blink 1.1s infinite"/>

    <!-- Subtle Kanji Watermark (Bottom Left) -->
    <text x="48" y="258" class="mono" font-size="10.5" fill="{t['muted']}" letter-spacing="1.5">B.TECH AI &amp; DATA SCIENCE  ·  無限の可能性</text>

    <!-- Bottom Neon Rim Light -->
    <rect x="40" y="{h-2}" width="{w-80}" height="2" fill="url(#neonLine)"/>
    """
    write_svg(out_dir, "hero", mode, w, h, body, "Aashif Shadin — AI Engineer, Full Stack Developer, Data Scientist", defs=defs)


# ───────────────────────── 2. SOCIAL PILLS ─────────────────────────
SOCIALS = [
    ("github", "GitHub", 118, "M8 1C4.13 1 1 4.13 1 8c0 3.09 2.01 5.72 4.79 6.65.35.06.48-.15.48-.34v-1.2c-1.95.42-2.36-.94-2.36-.94-.32-.81-.78-1.03-.78-1.03-.64-.43.05-.42.05-.42.7.05 1.07.72 1.07.72.63 1.07 1.64.76 2.04.58.06-.45.24-.76.44-.94-1.56-.18-3.2-.78-3.2-3.47 0-.77.27-1.39.72-1.88-.07-.18-.31-.89.07-1.86 0 0 .59-.19 1.93.72a6.7 6.7 0 0 1 3.52 0c1.34-.91 1.93-.72 1.93-.72.38.97.14 1.68.07 1.86.45.49.72 1.11.72 1.88 0 2.7-1.64 3.29-3.21 3.46.25.22.48.64.48 1.3v1.92c0 .19.13.41.48.34A7.01 7.01 0 0 0 15 8c0-3.87-3.13-7-7-7z"),
    ("linkedin", "LinkedIn", 126, "M3.5 2A1.5 1.5 0 1 0 3.5 5 1.5 1.5 0 1 0 3.5 2zM2.2 6.5h2.6V14H2.2V6.5zM6.8 6.5h2.5v1.05h.04c.35-.66 1.2-1.35 2.47-1.35 2.64 0 3.13 1.74 3.13 4V14h-2.6v-3.35c0-.8-.02-1.83-1.12-1.83-1.12 0-1.29.87-1.29 1.77V14H6.8V6.5z"),
    ("leetcode", "LeetCode", 132, "M10.4 2.2 5.2 7.4a2.9 2.9 0 0 0 0 4.1l1.9 1.9a2.9 2.9 0 0 0 4.1 0l1.9-1.9M6.2 10.2h6.8"),
    ("email", "Email", 112, "M2 4.2A1.2 1.2 0 0 1 3.2 3h9.6A1.2 1.2 0 0 1 14 4.2v7.6a1.2 1.2 0 0 1-1.2 1.2H3.2A1.2 1.2 0 0 1 2 11.8V4.2zm.7.2L8 8.3l5.3-3.9"),
    ("instagram", "@sleepyy_zoro", 162, "M4.8 2h6.4A2.8 2.8 0 0 1 14 4.8v6.4a2.8 2.8 0 0 1-2.8 2.8H4.8A2.8 2.8 0 0 1 2 11.2V4.8A2.8 2.8 0 0 1 4.8 2zm3.2 3.1a2.9 2.9 0 1 0 0 5.8 2.9 2.9 0 0 0 0-5.8zm3.7-.9a.7.7 0 1 0 0 1.4.7.7 0 0 0 0-1.4z"),
]


def make_socials(out_dir: str, mode: str):
    t = THEMES[mode]
    h = 38
    for key, label, w, icon_path in SOCIALS:
        stroke_only = key in ("leetcode", "email", "instagram")
        ico = (
            f'<path d="{icon_path}" stroke="{t["accent"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
            if stroke_only
            else f'<path d="{icon_path}" fill="{t["accent"]}"/>'
        )
        body = f"""
        <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="{t['card']}" stroke="{t['border']}"/>
        <g transform="translate(13, 11)">{ico}</g>
        <text x="36" y="23.5" class="sans" font-size="13" font-weight="600" fill="{t['text']}">{E(label)}</text>
        <path d="M{w-21} 23 L{w-14} 16 M{w-19} 16 H{w-14} V21" stroke="{t['muted']}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
        """
        write_svg(out_dir, f"pill-{key}", mode, w, h, body, label)


# ───────────────────────── 3. DOSSIER & PIPELINE BENTO ─────────────────────────
def make_dossier(out_dir: str, mode: str):
    t = THEMES[mode]
    w, h = 1000, 260
    lw, rw, gap = 580, 404, 16
    rx = lw + gap

    pillars = [
        ("01", "FRAME", "Problem & data before the model"),
        ("02", "ARCHITECT", "APIs, agents & clean interfaces"),
        ("03", "EXPLAIN", "SHAP clarity & measurable trust"),
    ]
    pillar_svg = ""
    pw = 172
    for i, (num, title, desc) in enumerate(pillars):
        px = 26 + i * (pw + 10)
        d_lines, _ = wrap_lines(desc, 22, px + 12, 206, 15, 11, t["body"])
        pillar_svg += f"""
        <rect x="{px}" y="156" width="{pw}" height="78" rx="10" fill="{t['surface']}" stroke="{t['border']}"/>
        <text x="{px+12}" y="177" class="mono" font-size="10.5" font-weight="700" fill="{t['accent']}">{num} // {title}</text>
        {d_lines}
        """

    # Right Panel: Live Intelligence Pipeline
    nodes = [
        ("INGEST & FEATURES", "raw data · signal encoding", False),
        ("MODEL / AGENTIC CORE", "train · reason · orchestrate", True),
        ("EXPLAINABILITY (XAI)", "SHAP attribution · validation", False),
        ("FASTAPI · REACT UI", "serve · interact · decide", True),
    ]
    pipe_svg = ""
    ny0, nh, ngap = 66, 36, 10
    line_x = rx + 42
    pipe_svg += f'<line x1="{line_x}" y1="{ny0+18}" x2="{line_x}" y2="{ny0 + 3*(nh+ngap) + 18}" stroke="{t["border_hi"]}" stroke-width="1.5" stroke-dasharray="3 4"/>'
    pipe_svg += (
        f'<circle cx="{line_x}" r="3.5" fill="{t["accent"]}" filter="url(#glow)">'
        f'<animate attributeName="cy" values="{ny0+18};{ny0 + 3*(nh+ngap) + 18};{ny0+18}" dur="4.4s" repeatCount="indefinite"/>'
        f"</circle>"
    )
    for i, (title, sub, hi) in enumerate(nodes):
        ny = ny0 + i * (nh + ngap)
        pipe_svg += f"""
        <rect x="{rx+58}" y="{ny}" width="{rw-84}" height="{nh}" rx="9" fill="{t['surface']}" stroke="{t['border_hi'] if hi else t['border']}"/>
        <circle cx="{line_x}" cy="{ny+18}" r="5.5" fill="{t['card']}" stroke="{t['accent'] if hi else t['indigo']}" stroke-width="1.8"/>
        <text x="{rx+74}" y="{ny+15.5}" class="mono" font-size="11" font-weight="700" fill="{t['text']}">{E(title)}</text>
        <text x="{rx+74}" y="{ny+29.5}" class="sans" font-size="10.5" fill="{t['muted']}">{E(sub)}</text>
        <text x="{rx+rw-38}" y="{ny+22}" class="mono" font-size="10" fill="{t['accent'] if hi else t['muted']}" text-anchor="end">0{i+1}</text>
        """

    bio_lines, _ = wrap_lines(
        "AI & Data Science undergraduate engineering intelligent agents, explainable ML pipelines, and full-stack software that holds up in production.",
        68, 26, 86, 20, 13.5, t["body"], 'class="sans"'
    )

    body = f"""
    <!-- Left Card: Profile Dossier & Craft Pillars -->
    <rect x="0.5" y="0.5" width="{lw-1}" height="{h-1}" rx="14" fill="{t['card']}" stroke="{t['border']}"/>
    <path d="M0.5 34 V14 Q0.5 0.5 14 0.5 H78" stroke="{t['accent']}" stroke-width="1.8"/>
    <text x="26" y="34" class="mono" font-size="11" font-weight="700" fill="{t['accent']}" letter-spacing="2">DOSSIER // ABOUT</text>
    <text x="{lw-24}" y="34" class="mono" font-size="10.5" fill="{t['muted']}" text-anchor="end">TA · EN · HI · UR · ML</text>

    <text x="26" y="61" class="sans" font-size="18" font-weight="700" fill="{t['text']}">Aashif Shadin K N</text>
    {bio_lines}
    {pillar_svg}

    <!-- Right Card: Engineering Pipeline -->
    <rect x="{rx+0.5}" y="0.5" width="{rw-1}" height="{h-1}" rx="14" fill="{t['card']}" stroke="{t['border']}"/>
    <path d="M{rx+rw-0.5} 34 V14 Q{rx+rw-0.5} 0.5 {rx+rw-14} 0.5 H{rx+rw-78}" stroke="{t['indigo']}" stroke-width="1.8"/>
    <text x="{rx+24}" y="34" class="mono" font-size="11" font-weight="700" fill="{t['indigo']}" letter-spacing="2">SYSTEM PIPELINE</text>
    <text x="{rx+rw-24}" y="34" class="mono" font-size="10.5" fill="{t['muted']}" text-anchor="end">DATA → DECISION</text>
    {pipe_svg}
    """
    write_svg(out_dir, "dossier", mode, w, h, body, "About Aashif Shadin & Engineering Pipeline")


# ───────────────────────── 4. LUFFY QUOTE CENTERPIECE ─────────────────────────
def make_quote(out_dir: str, mode: str):
    t = THEMES[mode]
    w, h = 1000, 144

    # Straw Hat vector emblem + Log Pose star on the right
    hat_x, hat_y = 878, 72
    emblem = f"""
    <g transform="translate({hat_x},{hat_y})" style="animation: floatY 5s ease-in-out infinite">
      <circle r="48" fill="url(#hatGlow)"/>
      <circle r="40" stroke="{t['border_hi']}" stroke-dasharray="2 5" stroke-opacity="0.7"/>
      <circle r="31" stroke="{t['gold']}" stroke-opacity="0.3"/>
      <!-- Straw Hat Vector -->
      <ellipse cx="0" cy="7" rx="28" ry="6.8" fill="{t['surface']}" stroke="{t['gold']}" stroke-width="1.8"/>
      <path d="M-15 5 Q0 -19 15 5" fill="{t['surface']}" stroke="{t['gold']}" stroke-width="1.8"/>
      <!-- Iconic Red/Amber Ribbon -->
      <path d="M-13.5 2.5 Q0 -1.5 13.5 2.5" stroke="{t['gold']}" stroke-width="3.2" stroke-linecap="round"/>
      <!-- North Star / Grand Line Spark -->
      <path d="M0 -28 L2 -22 L8 -20 L2 -18 L0 -12 L-2 -18 L-8 -20 L-2 -22 Z" fill="{t['accent']}" filter="url(#glow)" opacity="0.9"/>
    </g>
    """

    defs = f"""
    <linearGradient id="quoteBar" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0" stop-color="{t['accent']}"/>
      <stop offset="0.55" stop-color="{t['indigo']}"/>
      <stop offset="1" stop-color="{t['gold']}"/>
    </linearGradient>
    <radialGradient id="hatGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{t['gold']}" stop-opacity="0.18"/>
      <stop offset="0.6" stop-color="{t['accent']}" stop-opacity="0.08"/>
      <stop offset="1" stop-color="{t['card']}" stop-opacity="0"/>
    </radialGradient>
    """

    body = f"""
    <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{t['card']}" stroke="{t['border']}"/>
    <rect x="18" y="24" width="3.5" height="{h-48}" rx="2" fill="url(#quoteBar)"/>

    <!-- Ultra-subtle Japanese Anime Watermark -->
    <text x="740" y="96" class="sans" font-size="44" font-weight="800" fill="{t['text']}" fill-opacity="{t['wm_op']}" text-anchor="end" letter-spacing="4">無限の可能性</text>

    <text x="42" y="42" class="mono" font-size="10.5" fill="{t['accent']}" letter-spacing="2.2">CHAPTER // GRAND LINE MINDSET</text>
    <text x="42" y="82" class="sans" font-size="22.5" font-weight="700" fill="{t['text']}" letter-spacing="-0.2">&#8220;As long as you&#8217;re alive, there are infinite chances.&#8221;</text>
    <text x="42" y="112" class="mono" font-size="12" fill="{t['gold']}" letter-spacing="1.6">— MONKEY D. LUFFY <tspan fill="{t['muted']}"> · ONE PIECE</tspan></text>

    {emblem}
    """
    write_svg(out_dir, "quote", mode, w, h, body, "As long as you're alive, there are infinite chances — Monkey D. Luffy", defs=defs)


# ───────────────────────── 5. PROJECT BENTO CARDS ─────────────────────────
PROJECTS = [
    (
        "01",
        "AGENTIC AI · FULL STACK",
        "Recruitment Intelligence System",
        "Enterprise hiring platform with AI candidate ranking, resume evaluation, and agentic role workflows.",
        ["React", "FastAPI", "PostgreSQL", "Agentic AI"],
        "orbit",
        "project-1",
    ),
    (
        "02",
        "LLM TOOLING · DEV PRODUCTIVITY",
        "AI Coding Assistant",
        "Developer support engine pairing LLMs, vector search, and code analysis for contextual debugging.",
        ["Python", "FastAPI", "LLM APIs", "Vector Search"],
        "terminal",
        "project-2",
    ),
    (
        "03",
        "MACHINE LEARNING · FORECASTING",
        "Agricultural Price Prediction",
        "Commodity price forecasting system built with feature engineering, time-series signals, and ML modeling.",
        ["Python", "Pandas", "Scikit-Learn", "Matplotlib"],
        "wave",
        "project-3",
    ),
    (
        "04",
        "EXPLAINABLE AI · RISK ANALYTICS",
        "Flood Probability — XAI",
        "Interpretable flood risk prediction replacing black-box ML with SHAP-driven feature transparency.",
        ["Python", "Scikit-Learn", "SHAP", "XAI"],
        "radar",
        "project-4",
    ),
]


def project_glyph(kind: str, t: dict) -> str:
    cx, cy = 434, 152
    if kind == "orbit":
        return f"""
        <g transform="translate({cx},{cy})">
          <circle r="28" stroke="{t['accent']}" stroke-opacity="0.22" stroke-dasharray="3 4">
            <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="18s" repeatCount="indefinite"/>
          </circle>
          <circle r="15" stroke="{t['indigo']}" stroke-opacity="0.45"/>
          <circle cx="28" cy="0" r="3" fill="{t['accent']}" filter="url(#glow)">
            <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="18s" repeatCount="indefinite"/>
          </circle>
          <circle r="4" fill="{t['accent']}"/>
        </g>"""
    if kind == "terminal":
        return f"""
        <g transform="translate({cx-28},{cy-22})">
          <rect width="56" height="42" rx="7" fill="{t['surface']}" stroke="{t['border_hi']}"/>
          <path d="M12 16 L19 21 L12 26" stroke="{t['accent']}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <rect x="24" y="23" width="12" height="2.4" rx="1" fill="{t['indigo']}" style="animation: blink 1.1s infinite"/>
        </g>"""
    if kind == "wave":
        return f"""
        <g transform="translate({cx-32},{cy-18})">
          <rect width="64" height="40" rx="7" fill="{t['surface']}" stroke="{t['border']}"/>
          <path d="M8 28 Q18 10 28 22 T48 12 L56 14" stroke="{t['accent']}" stroke-width="2" fill="none" stroke-linecap="round"/>
          <circle cx="48" cy="12" r="3" fill="{t['gold']}" style="animation: pulse 2.2s infinite"/>
        </g>"""
    return f"""
    <g transform="translate({cx},{cy})">
      <circle r="26" stroke="{t['border_hi']}"/>
      <circle r="16" stroke="{t['indigo']}" stroke-opacity="0.45"/>
      <circle r="4" fill="{t['accent']}"/>
      <circle r="4" stroke="{t['accent']}" fill="none">
        <animate attributeName="r" values="4;25;4" dur="3.4s" repeatCount="indefinite"/>
        <animate attributeName="stroke-opacity" values="0.8;0;0.8" dur="3.4s" repeatCount="indefinite"/>
      </circle>
    </g>"""


def make_projects(out_dir: str, mode: str):
    t = THEMES[mode]
    w, h = 492, 212
    for idx, cat, title, desc, tags, glyph, stem in PROJECTS:
        desc_svg, _ = wrap_lines(desc, 48, 24, 98, 18, 12.5, t["body"], 'class="sans"')
        # Tag pills
        tx = 24
        tags_svg = ""
        for tg in tags:
            tw = len(tg) * 6.5 + 20
            tags_svg += (
                f'<rect x="{tx}" y="160" width="{tw:.0f}" height="24" rx="12" fill="{t["surface"]}" stroke="{t["border"]}"/>'
                f'<text x="{tx + tw/2:.0f}" y="175.5" class="mono" font-size="10.5" fill="{t["body"]}" text-anchor="middle">{E(tg)}</text>'
            )
            tx += tw + 8

        accent_col = t["accent"] if int(idx) % 2 == 1 else t["indigo"]
        body = f"""
        <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{t['card']}" stroke="{t['border']}"/>
        <!-- Top corner trace -->
        <path d="M0.5 34 V14 Q0.5 0.5 14 0.5 H72" stroke="{accent_col}" stroke-width="1.8"/>
        <!-- Eyebrow & Arrow -->
        <text x="24" y="34" class="mono" font-size="10.5" font-weight="700" fill="{accent_col}" letter-spacing="1.8">QUEST {idx} // {E(cat)}</text>
        <path d="M{w-34} 34 L{w-22} 22 M{w-30} 22 H{w-22} V30" stroke="{accent_col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>

        <!-- Title & Description -->
        <text x="24" y="68" class="sans" font-size="18.5" font-weight="700" fill="{t['text']}">{E(title)}</text>
        {desc_svg}

        <!-- Anime HUD Micro-glyph -->
        {project_glyph(glyph, t)}

        <!-- Tech Pills -->
        {tags_svg}
        """
        write_svg(out_dir, stem, mode, w, h, body, f"{title} — view repository")


# ───────────────────────── 6. TELEMETRY & RHYTHM (pedrocatalao-inspired) ─────────────────────────
def make_telemetry(out_dir: str, mode: str, m: dict):
    t = THEMES[mode]
    w, h = 1000, 266
    lw, rw, gap = 492, 492, 16
    rx = lw + gap

    # Left Card: GitHub Summary Ring + LeetCode Breakdown
    active_pct = (m["active_days"] / max(1, m["total_days"])) * 100.0
    ring_r = 34
    ring_c = 2 * math.pi * ring_r
    ring_dash = ring_c * (active_pct / 100.0)
    cx, cy = 76, 102

    stats_cells = [
        ("12M COMMITS", str(m["contributions"]), t["accent"]),
        ("OWN REPOS", str(m["public_repos"]), t["text"]),
        ("BEST STREAK", f"{m['best_streak']}d", t["indigo"]),
        ("PEAK DAY", f"{m['best_day_count']}", t["gold"]),
    ]
    cells_svg = ""
    for i, (lbl, val, col) in enumerate(stats_cells):
        col_x = 148 + (i % 2) * 165
        row_y = 66 + (i // 2) * 48
        cells_svg += f"""
        <text x="{col_x}" y="{row_y}" class="mono" font-size="10" fill="{t['muted']}" letter-spacing="1.2">{lbl}</text>
        <text x="{col_x}" y="{row_y+22}" class="sans" font-size="20" font-weight="700" fill="{col}">{E(val)}</text>
        """

    # LeetCode horizontal stacked progress bar
    lc_tot = max(1, m["lc_total"])
    bar_w = lw - 48
    w_easy = bar_w * m["lc_easy"] / lc_tot
    w_med = bar_w * m["lc_med"] / lc_tot
    w_hard = bar_w - w_easy - w_med

    left_card = f"""
    <rect x="0.5" y="0.5" width="{lw-1}" height="{h-1}" rx="14" fill="{t['card']}" stroke="{t['border']}"/>
    <text x="24" y="34" class="mono" font-size="11" font-weight="700" fill="{t['accent']}" letter-spacing="2">TELEMETRY // GITHUB &amp; LEETCODE</text>
    <text x="{lw-24}" y="34" class="mono" font-size="10.5" fill="{t['muted']}" text-anchor="end">@{E(m['username'])}</text>

    <!-- Active Days Ring (pedrocatalao style) -->
    <circle cx="{cx}" cy="{cy}" r="{ring_r}" stroke="{t['track']}" stroke-width="7" fill="none"/>
    <circle cx="{cx}" cy="{cy}" r="{ring_r}" stroke="{t['accent']}" stroke-width="7" fill="none"
            stroke-linecap="round" stroke-dasharray="{ring_dash:.1f} {ring_c:.1f}"
            transform="rotate(-90 {cx} {cy})"/>
    <text x="{cx}" y="{cy+4}" class="sans" font-size="14" font-weight="700" fill="{t['text']}" text-anchor="middle">{active_pct:.0f}%</text>
    <text x="{cx}" y="{cy+52}" class="mono" font-size="9.5" fill="{t['muted']}" text-anchor="middle">ACTIVE DAYS</text>

    {cells_svg}

    <line x1="24" y1="166" x2="{lw-24}" y2="166" stroke="{t['border']}"/>

    <!-- LeetCode Matrix -->
    <text x="24" y="192" class="mono" font-size="10.5" font-weight="700" fill="{t['text']}" letter-spacing="1.2">LEETCODE <tspan fill="{t['muted']}">· {E(m['lc_user'])}</tspan></text>
    <text x="{lw-24}" y="192" class="mono" font-size="11" font-weight="700" fill="{t['accent']}" text-anchor="end">{m['lc_total']} SOLVED</text>

    <rect x="24" y="206" width="{w_easy:.1f}" height="8" rx="4" fill="{t['accent']}"/>
    <rect x="{24 + w_easy + 2:.1f}" y="206" width="{max(2, w_med - 2):.1f}" height="8" rx="4" fill="{t['indigo']}"/>
    <rect x="{24 + w_easy + w_med + 2:.1f}" y="206" width="{max(4, w_hard - 2):.1f}" height="8" rx="4" fill="{t['gold']}"/>

    <text x="24" y="236" class="mono" font-size="10.5" fill="{t['body']}">
      <tspan fill="{t['accent']}">●</tspan> Easy {m['lc_easy']}   
      <tspan fill="{t['indigo']}">●</tspan> Med {m['lc_med']}   
      <tspan fill="{t['gold']}">●</tspan> Hard {m['lc_hard']}
    </text>
    <text x="{lw-24}" y="236" class="mono" font-size="10" fill="{t['muted']}" text-anchor="end">Rank #{m['lc_rank']:,}</text>
    """

    # Right Card: Weekly Contribution Rhythm + Language Spectrum
    days_order = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
    wd_vals = [m["weekday"].get(d, 0) for d in days_order]
    wd_max = max(wd_vals) or 1
    wd_tot = sum(wd_vals) or 1
    wkday_pct = round(sum(wd_vals[:5]) * 100.0 / wd_tot)
    peak_day = days_order[wd_vals.index(max(wd_vals))]

    bars_svg = ""
    bx0, bstep, bw_bar, max_bh, base_y = 28, 64, 34, 62, 134
    for i, (day, val) in enumerate(zip(days_order, wd_vals)):
        bh = max(4, (val / wd_max) * max_bh)
        bx = bx0 + i * bstep
        by = base_y - bh
        is_peak = day == peak_day
        fill_c = t["accent"] if is_peak else (t["indigo"] if val >= wd_max * 0.55 else t["track"])
        bars_svg += (
            f'<rect x="{bx}" y="{by:.1f}" width="{bw_bar}" height="{bh:.1f}" rx="5" fill="{fill_c}"/>'
            f'<text x="{bx + bw_bar/2}" y="{by-6:.1f}" class="mono" font-size="9.5" fill="{t["text"] if is_peak else t["muted"]}" text-anchor="middle">{val}</text>'
            f'<text x="{bx + bw_bar/2}" y="{base_y+16}" class="mono" font-size="10" fill="{t["accent"] if is_peak else t["body"]}" text-anchor="middle">{day}</text>'
        )

    # Language stacked bar
    lang_colors = [t["accent"], t["indigo"], "#38BDF8", t["gold"], "#64748B", t["track"]]
    lx = 24
    lbar_w = rw - 48
    lbar_svg = ""
    legend_svg = ""
    leg_x = 24
    for i, (lname, pct) in enumerate(m["languages"]):
        col = lang_colors[i % len(lang_colors)]
        seg_w = max(3, lbar_w * (pct / 100.0) - 2)
        lbar_svg += f'<rect x="{lx:.1f}" y="206" width="{seg_w:.1f}" height="8" rx="4" fill="{col}"/>'
        lx += seg_w + 2
        if i < 4:
            item_txt = f"{lname} {pct:.1f}%"
            legend_svg += f'<circle cx="{leg_x+4}" cy="232" r="3.5" fill="{col}"/><text x="{leg_x+12}" y="236" class="mono" font-size="10.5" fill="{t["body"]}">{E(item_txt)}</text>'
            leg_x += len(item_txt) * 6.4 + 22

    right_card = f"""
    <rect x="{rx+0.5}" y="0.5" width="{rw-1}" height="{h-1}" rx="14" fill="{t['card']}" stroke="{t['border']}"/>
    <text x="{rx+24}" y="34" class="mono" font-size="11" font-weight="700" fill="{t['indigo']}" letter-spacing="2">WEEKLY RHYTHM</text>
    <text x="{rx+rw-24}" y="34" class="mono" font-size="10.5" fill="{t['muted']}" text-anchor="end">{wkday_pct}% WEEKDAYS · PEAK {peak_day.upper()}</text>

    <g transform="translate({rx}, 0)">
      {bars_svg}
      <line x1="24" y1="166" x2="{rw-24}" y2="166" stroke="{t['border']}"/>
      <text x="24" y="192" class="mono" font-size="10.5" font-weight="700" fill="{t['text']}" letter-spacing="1.2">LANGUAGE SPECTRUM <tspan fill="{t['muted']}">· BY REPO BYTES</tspan></text>
      {lbar_svg}
      {legend_svg}
    </g>
    """
    write_svg(out_dir, "telemetry", mode, w, h, left_card + right_card, "GitHub Telemetry, LeetCode Stats, Weekly Rhythm & Language Mix")


# ───────────────────────── 7. TOOLBOX BENTO (MarieLynneBlock-inspired) ─────────────────────────
TOOLBOX = [
    ("LANGUAGES", ["Python", "TypeScript", "Java", "SQL", "JavaScript", "C / C++"]),
    ("AI & AGENTS", ["LangChain", "OpenAI API", "PyTorch", "TensorFlow", "Scikit-Learn", "SHAP / XAI"]),
    ("FULL STACK", ["FastAPI", "React", "Next.js", "Node.js", "REST APIs", "Tailwind"]),
    ("DATA SCIENCE", ["Pandas", "NumPy", "Jupyter", "Matplotlib", "Seaborn", "Power BI"]),
    ("DATABASES", ["PostgreSQL", "MySQL", "Redis", "Vector DBs"]),
    ("INFRA & DEV", ["Docker", "Git & GitHub", "Linux", "Postman", "VS Code"]),
]


def make_toolbox(out_dir: str, mode: str):
    t = THEMES[mode]
    w, h = 1000, 268
    cw, ch, gx, gy = 322, 114, 17, 16

    cards = ""
    for idx, (cat, items) in enumerate(TOOLBOX):
        col = idx % 3
        row = idx // 3
        x = col * (cw + gx)
        y = 14 + row * (ch + gy)
        dot_c = t["accent"] if idx % 2 == 0 else t["indigo"]

        # Place chips cleanly in 2 rows inside the card
        px, py = x + 18, y + 46
        chips = ""
        for it in items:
            iw = len(it) * 6.5 + 20
            if px + iw > x + cw - 16:
                px = x + 18
                py += 29
            chips += (
                f'<rect x="{px:.0f}" y="{py}" width="{iw:.0f}" height="23" rx="6" fill="{t["surface"]}" stroke="{t["border"]}"/>'
                f'<text x="{px + iw/2:.0f}" y="{py+15}" class="mono" font-size="10.5" fill="{t["text"]}" text-anchor="middle">{E(it)}</text>'
            )
            px += iw + 7

        cards += f"""
        <rect x="{x+0.5}" y="{y+0.5}" width="{cw-1}" height="{ch-1}" rx="12" fill="{t['card']}" stroke="{t['border']}"/>
        <circle cx="{x+22}" cy="{y+24}" r="3.5" fill="{dot_c}"/>
        <text x="{x+34}" y="{y+28}" class="mono" font-size="11" font-weight="700" fill="{t['body']}" letter-spacing="1.8">{E(cat)}</text>
        <text x="{x+cw-18}" y="{y+28}" class="mono" font-size="10" fill="{t['muted']}" text-anchor="end">{len(items):02d}</text>
        {chips}
        """

    write_svg(out_dir, "toolbox", mode, w, h, cards, "Tech Stack & Engineering Toolbox")


# ───────────────────────── 8. FOOTER HORIZON ─────────────────────────
def make_footer(out_dir: str, mode: str):
    t = THEMES[mode]
    w, h = 1000, 140

    def wave(y0: float, amp: float, per: int, op: float, dur: float) -> str:
        pts = []
        for x in range(-per, w + per * 2 + 1, 14):
            y = y0 + amp * math.sin(x * 2 * math.pi / per)
            pts.append(f"{'M' if not pts else 'L'}{x} {y:.1f}")
        pts.append(f"L{w + per*2} {h} L{-per} {h} Z")
        return (
            f'<path d="{" ".join(pts)}" fill="{t["accent"]}" fill-opacity="{op}">'
            f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-per} 0" dur="{dur}s" repeatCount="indefinite"/>'
            f"</path>"
        )

    defs = f'<clipPath id="footClip"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14"/></clipPath>'
    body = f"""
    <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{t['card']}" stroke="{t['border']}"/>
    <g clip-path="url(#footClip)">
      {wave(104, 6, 320, 0.06, 15)}
      {wave(114, 5, 220, 0.09, 10)}
      {wave(124, 3.5, 150, 0.13, 7)}
    </g>
    <rect x="60" y="0.5" width="{w-120}" height="1.8" fill="url(#neonLine)"/>

    <!-- Tiny Glowing Compass Star -->
    <path d="M500 22 L502.8 30 L511 32.8 L502.8 35.6 L500 43.6 L497.2 35.6 L489 32.8 L497.2 30 Z"
          fill="{t['accent']}" filter="url(#glow)" style="animation: pulse 3.5s infinite"/>

    <text x="500" y="68" class="sans" font-size="16" font-weight="600" fill="{t['text']}" text-anchor="middle" letter-spacing="0.4">
      Think. Build. Solve. <tspan fill="{t['accent']}">·</tspan> Set sail and ship things that matter.
    </text>
    <text x="500" y="92" class="mono" font-size="11" fill="{t['muted']}" text-anchor="middle" letter-spacing="1.4">
      AASHIF SHADIN K N  ·  COIMBATORE, INDIA  ·  GITHUB.COM/AASHIF786
    </text>
    """
    write_svg(out_dir, "footer", mode, w, h, body, "Footer — Think. Build. Solve.", defs=defs)


def generate_all(out_dir: str, do_fetch: bool):
    metrics = fetch_live_metrics(DEFAULT_METRICS) if do_fetch else dict(DEFAULT_METRICS)
    for mode in ("dark", "light"):
        make_hero(out_dir, mode)
        make_socials(out_dir, mode)
        make_dossier(out_dir, mode)
        make_quote(out_dir, mode)
        make_projects(out_dir, mode)
        make_telemetry(out_dir, mode, metrics)
        make_toolbox(out_dir, mode)
        make_footer(out_dir, mode)
    print(f"Generated dark & light SVG assets in '{out_dir}/' (live_fetch={do_fetch})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate Aashif786 profile README SVGs.")
    parser.add_argument("--out", default="assets", help="Output directory for SVGs")
    parser.add_argument("--fetch", action="store_true", help="Fetch live GitHub & LeetCode metrics")
    args = parser.parse_args()
    generate_all(args.out, args.fetch)
