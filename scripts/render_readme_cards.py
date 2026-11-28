#!/usr/bin/env python3
"""Render animated SVG cards and sync README.md links for @mazharakhtar05.

Usage:
  python scripts/render_readme_cards.py
  STATIC=1 python scripts/render_readme_cards.py   # End-state frame for screenshots
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
from collections import defaultdict
from pathlib import Path

STATIC = os.environ.get("STATIC", "0") == "1"
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "contributions.json"
CARDS_DIR = ROOT / "cards"
README_PATH = ROOT / "README.md"

CHART_STYLE = os.environ.get("CHART_STYLE", "bar")

PROFILE = {
    "username": "mazharakhtar05",
    "first_name": "Mazhar",
    "last_name": "Akhtar",
    "handle": "@mazharakhtar05",
    "since": "SINCE 2024",
    "tagline": "Python • Machine Learning • Data Analysis",
    "status": "Lucknow, IN • Pandas, NumPy, Matplotlib & SQL",
    "linkedin": "https://www.linkedin.com/in/mazharakhtaransari",
    "stack_groups": [
        ("LANGUAGES & DATA", "#2563EB", ["Python", "SQL", "Pandas", "NumPy", "Matplotlib", "MySQL"]),
        ("ML & DEEP LEARNING", "#DC2626", ["PyTorch", "Scikit-Learn", "XGBoost", "Vision Transformers", "CNN / BiLSTM", "NLP / TF-IDF"]),
        ("WORKFLOW & TOOLS", "#D97706", ["Jupyter Notebook", "Git", "GitHub"]),
    ],
    "fallback_repos": [
        {
            "name": "ai-internship-allocation-system",
            "url": "https://github.com/mazharakhtar05/ai-internship-allocation-system",
            "description": "Full-stack ML-based internship allocation & matching platform.",
            "primaryLanguage": {"name": "Python", "color": "#2563EB"},
            "stargazerCount": 0,
            "forkCount": 2,
        },
        {
            "name": "crime-analysis-ml-sql-pipeline",
            "url": "https://github.com/mazharakhtar05/crime-analysis-ml-sql-pipeline",
            "description": "Full-stack crime analytics pipeline with Python, XGBoost & MySQL.",
            "primaryLanguage": {"name": "Jupyter Notebook", "color": "#DC2626"},
            "stargazerCount": 0,
            "forkCount": 0,
        },
        {
            "name": "dual-path-deepfake-detection",
            "url": "https://github.com/mazharakhtar05/dual-path-deepfake-detection",
            "description": "Hybrid CNN + BiLSTM deepfake detection with ASCII structural features.",
            "primaryLanguage": {"name": "Jupyter Notebook", "color": "#D97706"},
            "stargazerCount": 0,
            "forkCount": 0,
        },
        {
            "name": "skin-cancer-classification-vit",
            "url": "https://github.com/mazharakhtar05/skin-cancer-classification-vit",
            "description": "Multi-class skin cancer classification using Vision Transformers.",
            "primaryLanguage": {"name": "Jupyter Notebook", "color": "#2563EB"},
            "stargazerCount": 0,
            "forkCount": 1,
        },
    ],
}

PALETTE = {
    "paper": "#FAF8F5",
    "card": "#FFFFFF",
    "ink": "#141413",
    "muted": "#6B6963",
    "border": "#E5E0D8",
    "blue": "#2563EB",
    "blue_soft": "#DBEAFE",
    "red": "#DC2626",
    "red_soft": "#FEE2E2",
    "amber": "#D97706",
    "amber_soft": "#FEF3C7",
    "heat": ["#F1EFEA", "#BFDBFE", "#60A5FA", "#2563EB", "#1E3A8A"],
}

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

ASCII_PORTRAIT = [
    "                           ..::::...                  ",
    "                    .:-+*#%%@@@%@@@%%#=::             ",
    "               .-+#%%@@@@@@@@@@@@@@@@@@*--            ",
    "             .-#@@@@@@@@@@@@@@@@@@@@@@@@%%#+:         ",
    "             +@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@*:       ",
    "            =@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@-       ",
    "           :@@@@@@@@@@@@@@@@@@@%%##***#@@%@@@+        ",
    "           .%@@@@@@@@@@@@##****##%##**+*%@%+:         ",
    "           .@@@@#####%@@*==+++*#%#%@@%+=#*            ",
    "           .@@@@#=+#*=**========+=+*+==::             ",
    "            @@@@@*==+==+======--:::-+===:.            ",
    "            -%@@@@%++==+=========-==+##*+             ",
    "              =%@%+===+++========+*##*+=:             ",
    "                -+===+++**********+++#*.              ",
    "               =====+++++++**##%%%@%##+               ",
    "               =+=+===++++++****+%#                   ",
    "                -*++++=+++*****#@%.                   ",
    "                 :==++==+*****##*:.::                 ",
    "            ..:::...:-==++==++-  :::...               ",
    "            ......... .-=====:  .                     ",
    "                        .-=-. .                       ",
    "                          -                           ",
]


def load_data() -> dict:
    if DATA_PATH.exists():
        return json.loads(DATA_PATH.read_text(encoding="utf-8"))

    today = dt.date(2026, 11, 28)
    start = today - dt.timedelta(days=52 * 7 - 1)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    weeks = []
    total = 0
    for w in range(52):
        days = []
        for d in range(7):
            cur = start + dt.timedelta(days=w * 7 + d)
            if cur.month in (10, 11) and (w + d) % 2 == 0:
                cnt, lvl = (6, "THIRD_QUARTILE") if d % 3 == 0 else (3, "SECOND_QUARTILE")
            elif 4 <= cur.month <= 9 and (w * 5 + d) % 7 == 0:
                cnt, lvl = (4, "SECOND_QUARTILE")
            else:
                cnt, lvl = (0, "NONE")
            total += cnt
            days.append({"date": cur.isoformat(), "contributionCount": cnt, "contributionLevel": lvl})
        weeks.append({"contributionDays": days})
    return {
        "totalContributions": total,
        "weeks": weeks,
        "yearly": {"2024": 48, "2025": 112, "2026": total},
        "repoCount": 6,
        "totalStars": 3,
        "pinned": PROFILE["fallback_repos"],
        "latestCommit": {
            "repo": "ai-internship-allocation-system",
            "url": "https://github.com/mazharakhtar05/ai-internship-allocation-system",
            "message": "Refine ML matching pipeline & evaluation metrics",
            "date": "2026-11-28",
        },
    }


def compute_metrics(data: dict) -> dict:
    all_days = []
    for week in data.get("weeks", []):
        all_days.extend(week.get("contributionDays", []))

    total = data.get("totalContributions", sum(d["contributionCount"] for d in all_days))
    active_days = sum(1 for d in all_days if d["contributionCount"] > 0)

    cur_streak = 0
    for d in reversed(all_days):
        if d["contributionCount"] > 0:
            cur_streak += 1
        elif cur_streak > 0:
            break

    best_day = max(all_days, key=lambda d: d["contributionCount"], default={"date": "-", "contributionCount": 0})

    weekday_totals = defaultdict(int)
    monthly = defaultdict(int)
    for d in all_days:
        monthly[d["date"][:7]] += d["contributionCount"]
        try:
            wd = dt.date.fromisoformat(d["date"]).strftime("%A")
            weekday_totals[wd] += d["contributionCount"]
        except ValueError:
            pass

    peak_weekday = max(weekday_totals.items(), key=lambda x: x[1], default=("Saturday", 0))[0]
    sorted_months = sorted(monthly.items())[-12:]
    return {
        "total": total,
        "active_days": active_days,
        "streak": cur_streak,
        "best_day": best_day,
        "peak_weekday": peak_weekday,
        "months": sorted_months,
        "yearly": data.get("yearly", {"2024": 0, "2025": 0, "2026": total}),
        "repo_count": data.get("repoCount", 6),
        "total_stars": data.get("totalStars", 3),
        "pinned": data.get("pinned", PROFILE["fallback_repos"]),
        "latest_commit": data.get(
            "latestCommit",
            {
                "repo": PROFILE["username"],
                "url": f"https://github.com/{PROFILE['username']}",
                "message": "Update README",
                "date": "",
            },
        ),
    }


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def truncate(text: str, limit: int = 54) -> str:
    text = (text or "").strip()
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def shared_css(extra: str = "") -> str:
    anim_off = """
      @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
          animation: none !important;
          transition: none !important;
          opacity: 1 !important;
          transform: none !important;
        }
      }
    """
    static_off = (
        """
      *, *::before, *::after {
        animation: none !important;
        opacity: 1 !important;
        transform: none !important;
      }
    """
        if STATIC
        else ""
    )
    return f"""
    <style>
      .serif {{ font-family: Georgia, 'Times New Roman', serif; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
      {extra}
      {anim_off}
      {static_off}
    </style>
    """


def render_hero() -> str:
    w, h = 840, 240
    ascii_rows = []
    for idx, line in enumerate(ASCII_PORTRAIT):
        delay = idx * 22
        y = 36 + idx * 8.0
        cls = "ascii-row" if not STATIC else ""
        style = f'style="animation-delay:{delay}ms"' if not STATIC else ""
        ascii_rows.append(
            f'<text x="580" y="{y:.1f}" class="mono {cls}" {style} xml:space="preserve" font-size="6.8" fill="{PALETTE["ink"]}">{esc(line)}</text>'
        )

    shine_anim = (
        ""
        if STATIC
        else '<animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="2 0" dur="4.5s" repeatCount="indefinite" />'
    )

    css = """
      @keyframes riseIn {
        from { opacity: 0; transform: translateY(14px); }
        to { opacity: 1; transform: translateY(0); }
      }
      @keyframes typeRow {
        from { opacity: 0; }
        to { opacity: 1; }
      }
      @keyframes pulseDot {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.45); opacity: 0.45; }
      }
      @keyframes spinSlow {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
      }
      .rise-1 { opacity: 0; animation: riseIn 0.6s cubic-bezier(.2,.8,.2,1) 0.1s forwards; }
      .rise-2 { opacity: 0; animation: riseIn 0.6s cubic-bezier(.2,.8,.2,1) 0.25s forwards; }
      .rise-3 { opacity: 0; animation: riseIn 0.6s cubic-bezier(.2,.8,.2,1) 0.4s forwards; }
      .ascii-row { opacity: 0; animation: typeRow 0.14s ease-out forwards; }
      .dot-pulse { transform-box: fill-box; transform-origin: center; animation: pulseDot 2.2s ease-in-out infinite; }
      .stamp-spin { transform-box: fill-box; transform-origin: center; animation: spinSlow 24s linear infinite; }
    """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  {shared_css(css)}
  <defs>
    <linearGradient id="shineGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PALETTE['blue']}" />
      <stop offset="45%" stop-color="{PALETTE['blue']}" />
      <stop offset="50%" stop-color="#93C5FD" />
      <stop offset="55%" stop-color="{PALETTE['blue']}" />
      <stop offset="100%" stop-color="{PALETTE['blue']}" />
      {shine_anim}
    </linearGradient>
    <pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="{PALETTE['border']}" />
    </pattern>
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{PALETTE['paper']}" stroke="{PALETTE['border']}" stroke-width="1.5" />
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#dots)" opacity="0.6" />

  <g class="rise-1">
    <rect x="36" y="34" width="146" height="26" rx="13" fill="{PALETTE['card']}" stroke="{PALETTE['border']}" />
    <circle cx="52" cy="47" r="4" fill="{PALETTE['blue']}" class="dot-pulse" />
    <text x="64" y="51" class="mono" font-size="11.5" font-weight="600" fill="{PALETTE['ink']}">{esc(PROFILE['handle'])}</text>
    <rect x="190" y="34" width="94" height="26" rx="13" fill="{PALETTE['blue_soft']}" />
    <text x="237" y="51" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="{PALETTE['blue']}">{esc(PROFILE['since'])}</text>
  </g>

  <g class="rise-2">
    <text x="36" y="114" class="serif" font-size="52" font-weight="700"><tspan fill="{PALETTE['ink']}">{esc(PROFILE['first_name'])} </tspan><tspan fill="url(#shineGrad)">{esc(PROFILE['last_name'])}</tspan></text>
  </g>

  <g class="rise-3">
    <text x="36" y="152" class="sans" font-size="16" fill="{PALETTE['muted']}">{esc(PROFILE['tagline'])}</text>
    <line x1="36" y1="176" x2="536" y2="176" stroke="{PALETTE['border']}" stroke-width="1" />
    <circle cx="42" cy="200" r="4.5" fill="#16A34A" class="dot-pulse" />
    <text x="56" y="204" class="sans" font-size="13" font-weight="500" fill="{PALETTE['ink']}">{esc(PROFILE['status'])}</text>
  </g>

  <g transform="translate(502, 52)">
    <circle cx="0" cy="0" r="24" stroke="{PALETTE['border']}" stroke-width="1.2" stroke-dasharray="3 3" class="stamp-spin" />
    <text x="0" y="-3" text-anchor="middle" class="mono" font-size="7.5" font-weight="700" fill="{PALETTE['muted']}">EST.</text>
    <text x="0" y="7" text-anchor="middle" class="mono" font-size="8.5" font-weight="700" fill="{PALETTE['ink']}">2024</text>
  </g>

  <rect x="562" y="18" width="250" height="204" rx="12" fill="{PALETTE['card']}" stroke="{PALETTE['border']}" stroke-width="1.2" />
  {"".join(ascii_rows)}
</svg>"""


def render_now(metrics: dict) -> str:
    w, h = 840, 48
    lc = metrics["latest_commit"]
    repo = truncate(lc.get("repo", "mazharakhtar05"), 26)
    msg = truncate(lc.get("message", "Shipping ML & Data pipelines"), 46)
    date_str = lc.get("date", "")
    css = """
      @keyframes pulseLive {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.5); opacity: 0.4; }
      }
      .live-dot { transform-box: fill-box; transform-origin: center; animation: pulseLive 1.8s ease-in-out infinite; }
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  {shared_css(css)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{PALETTE['card']}" stroke="{PALETTE['border']}" stroke-width="1.5" />
  <circle cx="24" cy="24" r="4.5" fill="#16A34A" class="live-dot" />
  <text x="38" y="28" class="mono" font-size="11" font-weight="700" fill="{PALETTE['muted']}">NOW SHIPPING</text>
  <text x="142" y="28" class="mono" font-size="11.5" font-weight="700" fill="{PALETTE['blue']}">{esc(repo)}</text>
  <text x="355" y="28" class="sans" font-size="12.5" fill="{PALETTE['ink']}">{esc(msg)}</text>
  <text x="{w-20}" y="28" text-anchor="end" class="mono" font-size="11" fill="{PALETTE['muted']}">{esc(date_str)}</text>
</svg>"""


def render_city(data: dict) -> str:
    w, h = 840, 235
    weeks = data.get("weeks", [])[-52:]
    cols = []
    for i in range(0, len(weeks), 2):
        pair = weeks[i : i + 2]
        col_days = []
        for d_idx in range(7):
            c = sum(wk["contributionDays"][d_idx]["contributionCount"] for wk in pair if d_idx < len(wk["contributionDays"]))
            col_days.append(c)
        cols.append(col_days)

    max_c = max((c for col in cols for c in col), default=1) or 1
    dx, dy = 11.0, 5.5
    ox, oy = 115.0, 118.0

    buildings = []
    for ci, col in enumerate(cols):
        delay = 350 + ci * 30
        cls = "bldg" if not STATIC else ""
        style = f'style="animation-delay:{delay}ms"' if not STATIC else ""
        for ri, cnt in enumerate(col):
            bx = ox + (ci - ri) * dx + ci * 12.0
            by = oy + (ci + ri) * dy - ci * 2.2
            bh = 4.0 if cnt == 0 else min(58.0, 10.0 + (cnt / max_c) * 48.0)

            if cnt == 0:
                top_c, left_c, right_c = "#F1EFEA", "#E5E0D8", "#D6D1C7"
            elif cnt >= max_c * 0.75:
                top_c, left_c, right_c = "#60A5FA", "#2563EB", "#1E3A8A"
            elif cnt >= max_c * 0.4:
                top_c, left_c, right_c = "#93C5FD", "#3B82F6", "#1D4ED8"
            else:
                top_c, left_c, right_c = "#DBEAFE", "#93C5FD", "#60A5FA"

            ty = by - bh
            p_top = f"{bx:.1f},{ty - dy:.1f} {bx + dx:.1f},{ty:.1f} {bx:.1f},{ty + dy:.1f} {bx - dx:.1f},{ty:.1f}"
            p_left = f"{bx - dx:.1f},{ty:.1f} {bx:.1f},{ty + dy:.1f} {bx:.1f},{by + dy:.1f} {bx - dx:.1f},{by:.1f}"
            p_right = f"{bx:.1f},{ty + dy:.1f} {bx + dx:.1f},{ty:.1f} {bx + dx:.1f},{by:.1f} {bx:.1f},{by + dy:.1f}"

            accent_roof = f'<circle cx="{bx:.1f}" cy="{ty:.1f}" r="1.8" fill="{PALETTE["amber"]}" />' if cnt >= max_c * 0.85 else ""
            buildings.append(
                f'<g class="{cls}" {style}>'
                f'<polygon points="{p_left}" fill="{left_c}" stroke="{PALETTE["paper"]}" stroke-width="0.4" />'
                f'<polygon points="{p_right}" fill="{right_c}" stroke="{PALETTE["paper"]}" stroke-width="0.4" />'
                f'<polygon points="{p_top}" fill="{top_c}" stroke="{PALETTE["paper"]}" stroke-width="0.4" />'
                f"{accent_roof}"
                f"</g>"
            )

    css = """
      @keyframes riseCity {
        0% { opacity: 0; transform: translateY(16px); }
        100% { opacity: 1; transform: translateY(0); }
      }
      .bldg { opacity: 0; animation: riseCity 0.45s cubic-bezier(.2,.8,.2,1) forwards; }
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  {shared_css(css)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{PALETTE['paper']}" stroke="{PALETTE['border']}" stroke-width="1.5" />
  <text x="36" y="32" class="mono" font-size="11.5" font-weight="600" fill="{PALETTE['muted']}">CONTRIBUTION SKYLINE • 3D ISOMETRIC CITY</text>
  <text x="{w-36}" y="32" text-anchor="end" class="mono" font-size="10.5" fill="{PALETTE['blue']}">HEIGHT = COMMIT INTENSITY</text>
  {"".join(buildings)}
</svg>"""


def render_activity(metrics: dict) -> str:
    w, h = 840, 232
    months = metrics["months"]
    max_val = max((v for _, v in months), default=1) or 1
    best_ym, best_val = max(months, key=lambda x: x[1], default=("", 0))

    chart_x, chart_y, chart_h = 36, 178, 106
    bar_w, bar_gap = 28, 14

    shapes = []
    pts = []
    for idx, (ym, val) in enumerate(months):
        bh = max(6, int((val / max_val) * chart_h)) if val > 0 else 4
        bx = chart_x + idx * (bar_w + bar_gap)
        cx = bx + bar_w / 2
        by = chart_y - bh
        pts.append((cx, by, ym, val))
        is_best = ym == best_ym and val > 0
        fill = PALETTE["blue"] if is_best else "#D6D1C7"
        delay = 800 + idx * 50
        cls = "bar" if not STATIC else ""
        style = f'style="animation-delay:{delay}ms"' if not STATIC else ""
        month_lbl = dt.datetime.strptime(ym, "%Y-%m").strftime("%b")

        if CHART_STYLE == "lollipop":
            shapes.append(f'<line x1="{cx:.1f}" y1="{chart_y}" x2="{cx:.1f}" y2="{by}" stroke="{fill}" stroke-width="3" class="{cls}" {style} />')
            shapes.append(f'<circle cx="{cx:.1f}" cy="{by}" r="{6 if is_best else 4.5}" fill="{fill}" />')
        elif CHART_STYLE == "bar":
            shapes.append(f'<rect x="{bx}" y="{by}" width="{bar_w}" height="{bh}" rx="6" fill="{fill}" class="{cls}" {style} />')

        shapes.append(f'<text x="{cx:.1f}" y="196" text-anchor="middle" class="mono" font-size="10.5" fill="{PALETTE["muted"]}">{month_lbl}</text>')
        if is_best:
            pop_cls = "pop-num" if not STATIC else ""
            shapes.append(f'<text x="{cx:.1f}" y="{by - 10}" text-anchor="middle" class="mono {pop_cls}" font-size="11.5" font-weight="700" fill="{PALETTE["blue"]}">{val}</text>')

    if CHART_STYLE == "area" and pts:
        line_d = " ".join(f"{'M' if i == 0 else 'L'} {x:.1f} {y:.1f}" for i, (x, y, _, _) in enumerate(pts))
        area_d = f"{line_d} L {pts[-1][0]:.1f} {chart_y} L {pts[0][0]:.1f} {chart_y} Z"
        shapes.insert(0, f'<path d="{area_d}" fill="{PALETTE["blue_soft"]}" opacity="0.7" />')
        shapes.insert(1, f'<path d="{line_d}" stroke="{PALETTE["blue"]}" stroke-width="2.5" fill="none" />')
        for x, y, ym, val in pts:
            shapes.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{5 if ym == best_ym else 3.5}" fill="{PALETTE["blue"]}" />')

    css = """
      @keyframes growBar {
        from { transform: scaleY(0); opacity: 0.2; }
        to { transform: scaleY(1); opacity: 1; }
      }
      @keyframes popNum {
        0% { opacity: 0; transform: translateY(6px); }
        100% { opacity: 1; transform: translateY(0); }
      }
      .bar { transform-box: fill-box; transform-origin: bottom; transform: scaleY(0); animation: growBar 0.55s cubic-bezier(.2,.8,.2,1) forwards; }
      .pop-num { opacity: 0; animation: popNum 0.4s ease-out 1.5s forwards; }
    """

    stats_x = 576
    yr = metrics["yearly"]
    best_date = metrics["best_day"]["date"]
    best_cnt = metrics["best_day"]["contributionCount"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  {shared_css(css)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{PALETTE['paper']}" stroke="{PALETTE['border']}" stroke-width="1.5" />
  <text x="36" y="34" class="mono" font-size="11.5" font-weight="600" fill="{PALETTE['muted']}">MONTHLY CADENCE</text>
  {"".join(shapes)}

  <line x1="552" y1="26" x2="552" y2="206" stroke="{PALETTE['border']}" stroke-width="1" />
  <text x="{stats_x}" y="34" class="mono" font-size="11.5" font-weight="600" fill="{PALETTE['muted']}">2024 → 2026 JOURNEY</text>

  <text x="{stats_x}" y="72" class="serif" font-size="32" font-weight="700" fill="{PALETTE['ink']}">{metrics['total']}</text>
  <text x="{stats_x}" y="89" class="sans" font-size="11.5" fill="{PALETTE['muted']}">Contributions (last 12m)</text>

  <text x="{stats_x}" y="126" class="serif" font-size="24" font-weight="700" fill="{PALETTE['blue']}">{metrics['streak']}d</text>
  <text x="{stats_x}" y="142" class="sans" font-size="11" fill="{PALETTE['muted']}">Current streak</text>

  <text x="{stats_x + 120}" y="126" class="serif" font-size="24" font-weight="700" fill="{PALETTE['ink']}">{metrics['active_days']}d</text>
  <text x="{stats_x + 120}" y="142" class="sans" font-size="11" fill="{PALETTE['muted']}">Active days</text>

  <text x="{stats_x}" y="170" class="mono" font-size="10.5" fill="{PALETTE['muted']}">2024: {yr.get('2024', 0)}  •  2025: {yr.get('2025', 0)}  •  2026: {yr.get('2026', 0)}</text>
  <text x="{stats_x}" y="190" class="mono" font-size="10.5" fill="{PALETTE['ink']}">Peak: {esc(metrics['peak_weekday'])} • {esc(best_date)} ({best_cnt})</text>
</svg>"""


def render_tile(title: str, subtitle: str, count: int, accent: str, soft: str, delay_ms: int) -> str:
    w, h = 270, 170
    steps = 12
    frames = []
    if STATIC:
        frames.append(f'<text x="24" y="110" class="serif" font-size="46" font-weight="700" fill="{PALETTE["ink"]}">{count}</text>')
    else:
        for i in range(steps + 1):
            val = round(count * (i / steps))
            begin = (delay_ms + 300 + i * 42) / 1000.0
            dur = "0.05s" if i < steps else "9999s"
            frames.append(
                f'<text x="24" y="110" class="serif" font-size="46" font-weight="700" fill="{PALETTE["ink"]}" visibility="hidden">'
                f'<set attributeName="visibility" to="visible" begin="{begin:.3f}s" dur="{dur}" />'
                f"{val}</text>"
            )

    css = f"""
      @keyframes swingTile {{
        0% {{ opacity: 0; transform: translateY(22px) rotate(-2.5deg); }}
        70% {{ opacity: 1; transform: translateY(-4px) rotate(0.6deg); }}
        100% {{ opacity: 1; transform: translateY(0) rotate(0deg); }}
      }}
      @keyframes ringPulse {{
        0%, 100% {{ transform: scale(1); opacity: 0.7; }}
        50% {{ transform: scale(1.4); opacity: 0.15; }}
      }}
      @keyframes nudgeArrow {{
        0%, 100% {{ transform: translateX(0); }}
        50% {{ transform: translateX(4px); }}
      }}
      .tile {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: swingTile 0.65s cubic-bezier(.2,.8,.2,1) {delay_ms}ms forwards; }}
      .ring {{ transform-box: fill-box; transform-origin: center; animation: ringPulse 2.8s ease-in-out infinite; }}
      .arrow {{ animation: nudgeArrow 2s ease-in-out infinite; }}
    """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  {shared_css(css)}
  <g class="tile">
    <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{PALETTE['card']}" stroke="{PALETTE['border']}" stroke-width="1.5" />
    <rect x="1" y="1" width="{w-2}" height="8" rx="4" fill="{accent}" />
    <rect x="24" y="26" width="88" height="24" rx="12" fill="{soft}" />
    <text x="68" y="42" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{accent}">{esc(title)}</text>
    <circle cx="236" cy="38" r="9" stroke="{accent}" stroke-width="1.5" class="ring" />
    <circle cx="236" cy="38" r="3.5" fill="{accent}" />
    {"".join(frames)}
    <text x="24" y="142" class="sans" font-size="13" fill="{PALETTE['muted']}">{esc(subtitle)}</text>
    <text x="236" y="142" text-anchor="end" class="sans arrow" font-size="16" font-weight="700" fill="{accent}">&#8594;</text>
  </g>
</svg>"""


def render_stack() -> str:
    w, h = 840, 178
    rows_svg = []
    y_base = 56
    for g_idx, (group_name, color, items) in enumerate(PROFILE["stack_groups"]):
        y = y_base + g_idx * 40
        rows_svg.append(f'<text x="36" y="{y + 18}" class="mono" font-size="10.5" font-weight="700" fill="{color}">{esc(group_name)}</text>')
        x_cursor = 200.0
        for i_idx, label in enumerate(items):
            pw = len(label) * 7.2 + 24
            delay = 1550 + (g_idx * 5 + i_idx) * 45
            cls = "pill" if not STATIC else ""
            style = f'style="animation-delay:{delay}ms"' if not STATIC else ""
            rows_svg.append(
                f'<g class="{cls}" {style}>'
                f'<rect x="{x_cursor:.1f}" y="{y}" width="{pw:.1f}" height="26" rx="13" fill="{PALETTE["card"]}" stroke="{PALETTE["border"]}" />'
                f'<circle cx="{x_cursor + 12:.1f}" cy="{y + 13}" r="3.2" fill="{color}" />'
                f'<text x="{x_cursor + 21:.1f}" y="{y + 17}" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE["ink"]}">{esc(label)}</text>'
                f"</g>"
            )
            x_cursor += pw + 8

    css = """
      @keyframes popPill {
        from { opacity: 0; transform: translateY(6px); }
        to { opacity: 1; transform: translateY(0); }
      }
      .pill { opacity: 0; animation: popPill 0.4s ease-out forwards; }
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  {shared_css(css)}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{PALETTE['paper']}" stroke="{PALETTE['border']}" stroke-width="1.5" />
  <text x="36" y="32" class="mono" font-size="11.5" font-weight="600" fill="{PALETTE['muted']}">HANDS-ON TECHNOLOGIES &amp; TOOLKIT</text>
  {"".join(rows_svg)}
</svg>"""


def render_repo_card(repo: dict, delay_ms: int) -> str:
    w, h = 412, 134
    lang = (repo.get("primaryLanguage") or {}).get("name", "Python")
    lang_color = (repo.get("primaryLanguage") or {}).get("color") or PALETTE["blue"]
    stars = repo.get("stargazerCount", 0)
    forks = repo.get("forkCount", 0)
    desc = truncate(repo.get("description") or "Machine learning & data science repository.", 54)
    name = truncate(repo.get("name", "project"), 32)

    css = f"""
      @keyframes fadeCard {{
        from {{ opacity: 0; transform: translateY(10px); }}
        to {{ opacity: 1; transform: translateY(0); }}
      }}
      .card {{ opacity: 0; animation: fadeCard 0.55s ease-out {delay_ms}ms forwards; }}
    """
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  {shared_css(css)}
  <g class="card">
    <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{PALETTE['paper']}" stroke="{PALETTE['border']}" stroke-width="1.5" />
    <text x="20" y="38" class="serif" font-size="19" font-weight="700" fill="{PALETTE['ink']}">{esc(name)}</text>
    <text x="20" y="66" class="sans" font-size="12.5" fill="{PALETTE['muted']}">{esc(desc)}</text>
    <line x1="20" y1="88" x2="{w-20}" y2="88" stroke="{PALETTE['border']}" stroke-width="1" />
    <circle cx="26" cy="110" r="4.5" fill="{lang_color}" />
    <text x="38" y="114" class="mono" font-size="11" fill="{PALETTE['ink']}">{esc(lang)}</text>
    <text x="{w-20}" y="114" text-anchor="end" class="mono" font-size="11" fill="{PALETTE['muted']}">★ {stars}  •  ⑂ {forks}</text>
  </g>
</svg>"""


def render_connect() -> str:
    w, h = 840, 62
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  {shared_css()}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{PALETTE['paper']}" stroke="{PALETTE['border']}" stroke-width="1.5" />
  <text x="28" y="36" class="mono" font-size="11.5" font-weight="700" fill="{PALETTE['muted']}">CONNECT</text>
  <rect x="112" y="17" width="196" height="28" rx="14" fill="{PALETTE['card']}" stroke="{PALETTE['border']}" />
  <circle cx="128" cy="31" r="4" fill="{PALETTE['blue']}" />
  <text x="140" y="35" class="mono" font-size="11" font-weight="600" fill="{PALETTE['ink']}">in/mazharakhtaransari</text>
  <rect x="320" y="17" width="236" height="28" rx="14" fill="{PALETTE['card']}" stroke="{PALETTE['border']}" />
  <circle cx="336" cy="31" r="4" fill="{PALETTE['red']}" />
  <text x="348" y="35" class="mono" font-size="11" font-weight="600" fill="{PALETTE['ink']}">mazharakhtar679@gmail.com</text>
  <text x="{w-28}" y="35" text-anchor="end" class="mono" font-size="11" font-weight="600" fill="{PALETTE['amber']}">Open to ML &amp; Data Roles →</text>
</svg>"""


def write_readme(metrics: dict) -> None:
    u = PROFILE["username"]
    lc_url = metrics["latest_commit"].get("url") or f"https://github.com/{u}?tab=repositories"
    repos = metrics["pinned"][:4]
    repo_rows = []
    for i in range(0, len(repos), 2):
        pair = repos[i : i + 2]
        imgs = []
        for j, r in enumerate(pair, start=i + 1):
            r_url = r.get("url") or f"https://github.com/{u}/{r.get('name', '')}"
            imgs.append(f'<a href="{esc(r_url)}"><img src="./cards/repo-{j}.svg" width="49%" alt="{esc(r.get("name", "Repository"))}" /></a>')
        repo_rows.append(f'<p align="center">\n  ' + "\n  ".join(imgs) + "\n</p>")

    content = f"""<p align="center">
  <a href="https://github.com/{u}">
    <img src="./cards/hero.svg" width="100%" alt="Mazhar Akhtar — @{u}" />
  </a>
</p>

<p align="center">
  <a href="{esc(lc_url)}">
    <img src="./cards/now.svg" width="100%" alt="Now Shipping — Latest Commit" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/{u}?tab=overview">
    <img src="./cards/city.svg" width="100%" alt="3D Isometric Contribution Skyline" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/{u}?tab=overview">
    <img src="./cards/activity.svg" width="100%" alt="Monthly contribution cadence and 2024-2026 journey" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/{u}?tab=repositories"><img src="./cards/build.svg" width="32.5%" alt="Public Repositories" /></a>
  <a href="https://github.com/{u}?tab=stars"><img src="./cards/brand.svg" width="32.5%" alt="Stars Earned" /></a>
  <a href="https://github.com/{u}?tab=overview"><img src="./cards/learn.svg" width="32.5%" alt="Active Days" /></a>
</p>

<p align="center">
  <a href="https://github.com/{u}?tab=repositories">
    <img src="./cards/stack.svg" width="100%" alt="Hands-on Technologies and Toolkit" />
  </a>
</p>

{chr(10).join(repo_rows)}

<p align="center">
  <a href="{PROFILE['linkedin']}">
    <img src="./cards/connect.svg" width="100%" alt="Connect with Mazhar Akhtar" />
  </a>
</p>
"""
    README_PATH.write_text(content, encoding="utf-8")


def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    data = load_data()
    metrics = compute_metrics(data)

    (CARDS_DIR / "hero.svg").write_text(render_hero(), encoding="utf-8")
    (CARDS_DIR / "now.svg").write_text(render_now(metrics), encoding="utf-8")
    (CARDS_DIR / "city.svg").write_text(render_city(data), encoding="utf-8")
    (CARDS_DIR / "activity.svg").write_text(render_activity(metrics), encoding="utf-8")
    (CARDS_DIR / "stack.svg").write_text(render_stack(), encoding="utf-8")
    (CARDS_DIR / "connect.svg").write_text(render_connect(), encoding="utf-8")

    tiles = [
        ("REPOS", "Public repositories", metrics["repo_count"], PALETTE["blue"], PALETTE["blue_soft"], 1200),
        ("STARS", "Stars earned", metrics["total_stars"], PALETTE["red"], PALETTE["red_soft"], 1350),
        ("ACTIVE", "Active days (12m)", metrics["active_days"], PALETTE["amber"], PALETTE["amber_soft"], 1500),
    ]
    for fname, (title, sub, cnt, acc, soft, dly) in zip(["build.svg", "brand.svg", "learn.svg"], tiles):
        (CARDS_DIR / fname).write_text(render_tile(title, sub, cnt, acc, soft, dly), encoding="utf-8")

    for idx, repo in enumerate(metrics["pinned"][:4], start=1):
        (CARDS_DIR / f"repo-{idx}.svg").write_text(render_repo_card(repo, 1750 + idx * 100), encoding="utf-8")

    write_readme(metrics)
    print(f"Rendered 13 SVG cards + synced README.md in {ROOT} (CHART_STYLE={CHART_STYLE}, STATIC={int(STATIC)})")


if __name__ == "__main__":
    main()
