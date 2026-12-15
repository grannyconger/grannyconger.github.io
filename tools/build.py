#!/usr/bin/env python3
"""Builds index.html, sitemap.xml and robots.txt for coachw.club.

To add a project: add a line to PROJECTS, drop an 800px-wide screenshot at
img/<repo>.jpg, then run:  python3 tools/build.py
"""
from datetime import date
from html import escape
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://coachw.club"
GH = "https://github.com/grannyconger"

SECTIONS = [
    ("finance", "Personal finance", "Taxes, credit, loans and markets, taught by doing."),
    ("business", "Marketing & entrepreneurship", "Tools for marketing class and young founders."),
    ("cs", "Computer science", "Practice and showcases from Intro to Computer Programming."),
    ("classroom", "Classroom tools", "Small things that make a school day run smoother."),
    ("gmc", "Around GMC", "Clubs, teams and schedules for the Greer Middle College community."),
    ("personal", "Side projects", "Built for friends, family and the weekend."),
]

# (repo, section, title, blurb, live URL or None, language)
PROJECTS = [
    ("1040", "finance", "Tax Return Practice", "Fill out a practice Form 1040 from real-looking W-2s and check your work.", "/1040/", "JavaScript"),
    ("taxes", "finance", "Your First 1040", "A guided tour of where every number on a first tax return comes from.", "/taxes/", "HTML"),
    ("credit-creatures", "finance", "Credit Creatures", "Raise a fantasy creature through its credit life, from first card to good standing.", "/credit-creatures/", "JavaScript"),
    ("credit-quest", "finance", "Credit Quest", "Pick a character and make the choices that shape a credit score.", "/credit-quest/", "JavaScript"),
    ("roll", "finance", "Roll with the Market", "A live, full-screen classroom system for a personal finance lesson.", "/roll/", "JavaScript"),
    ("itg", "finance", "Invest, Trade, or Bet?", "A lesson on telling investing apart from trading and gambling.", "/itg/", "JavaScript"),
    ("stax", "finance", "$tax Hall of Fame", "Leaderboard and record book for the class stock market game.", "/stax/", "JavaScript"),
    ("loans", "finance", "Auto Loan Practice", "One-sitting practice comparing auto loan offers and payments.", "/loans/", "HTML"),
    ("mortgage-rate-explorer", "finance", "Mortgage Rate Explorer", "55 years of U.S. mortgage rates in a beginner-friendly interactive chart.", "https://mortgage-rate-explorer.vercel.app", "JavaScript"),
    ("home-region-quiz", "finance", "Young Pro Homebase Finder", "A quiz that matches a young professional's priorities to a place to live.", "/home-region-quiz/", "HTML"),
    ("markadex", "business", "Markadex Cards", "Students build their own baseball-style card while working through a marketing checklist.", "/markadex/", "HTML"),
    ("trendhunt", "business", "Trend Score Calculator", "Score product trends on demand, production and competition.", "/trendhunt/", "HTML"),
    ("orgcharts", "business", "Organization Charts", "Interactive org charts of real local organizations for marketing class.", "/orgcharts/", "HTML"),
    ("surveys", "business", "Student Survey Hub", "Mission-based survey assignments for GMC Marketing students.", "/surveys/", "HTML"),
    ("clemson", "business", "Launchpad Camp", "Landing page for a free high school entrepreneurship camp at Clemson.", "/clemson/", "HTML"),
    ("icp", "cs", "ICP Course Site", "Upload an App Lab export and get a score and corrections in seconds.", "/icp/", "HTML"),
    ("codereps", "cs", "CodeReps", "Classroom coding practice, one rep at a time.", "https://codereps-navy.vercel.app", "TypeScript"),
    ("cyoa", "cs", "Choose Your Own Adventure", "A gallery of original adventure stories built by programming students.", "/cyoa/", "HTML"),
    ("flippy-do", "cs", "Flippy Do", "Flip bits to practice converting between binary and decimal.", "/flippy-do/", "HTML"),
    ("mood-meter", "classroom", "Mood Meter", "Students check in by energy and pleasantness at the start of class.", "https://mood-meter-ruby.vercel.app", "JavaScript"),
    ("vocab-strats", "classroom", "Vocabulary Strategies Toolkit", "Twelve strategies for teaching vocabulary, with a quick finder.", "https://vocab-strats.vercel.app", "HTML"),
    ("SLC-fall2026", "classroom", "Student-Led Conferences", "Live schedule and agenda display for fall conferences.", "/SLC-fall2026/", "HTML"),
    ("bots", "gmc", "GMC Robotics", "Teams, FAQ, season calendar and event countdowns for the robotics club.", "/bots/", "JavaScript"),
    ("sports", "gmc", "GMC Athletics", "The 2026–27 athletics schedule on a single page.", "/sports/", "HTML"),
    ("athletics", "gmc", "Blazers Athletics Calendar", "A month-by-month calendar for every Blazers team.", "/athletics/", "HTML"),
    ("rungmc", "gmc", "GMC Running Stats", "Cross country and track times, records and leaderboards.", "/rungmc/", "JavaScript"),
    ("teamquiz", "gmc", "Pit Crew Planner", "Game-day schedule and crew sign-in for GMC sports.", "http://pitcrew.club/", "HTML"),
    ("music", "personal", "Listening History", "Spotify listening yearbooks for friends.", "/music/", "Python"),
    ("spin-the-gym", "personal", "Spin the Gym", "An offline workout app that spins up your next superset.", "/spin-the-gym/", "TypeScript"),
    ("chs", "personal", "Rock the Block", "An offline mobile itinerary for a group trip.", "/chs/", "HTML"),
    ("road-trip", "personal", "Denver → Greenville", "A road trip planner with legs, stops and totals at a glance.", "/road-trip/", "HTML"),
    ("meal", "personal", "Mother's Day Meal", "A cooking timeline for a big family dinner.", "/meal/", "HTML"),
    ("todolist", "personal", "Today's List", "A simple checklist that saves as you go.", "/todolist/", "HTML"),
]

LANG_COLORS = {"JavaScript": "#c9a227", "TypeScript": "#3178c6", "HTML": "#d4572a", "Python": "#3a6f9f"}


def live(url):
    return SITE + url if url.startswith("/") else url


def card(p):
    repo, _, title, blurb, url, lang = p
    href = live(url)
    host = href.split("//", 1)[1].rstrip("/")
    return f"""      <article class="card">
        <a class="shot" href="{escape(href)}" tabindex="-1" aria-hidden="true">
          <img src="img/{repo}.jpg" alt="" width="800" height="500" loading="lazy" decoding="async">
        </a>
        <div class="body">
          <h3><a href="{escape(href)}">{escape(title)}</a></h3>
          <p>{escape(blurb)}</p>
          <div class="meta">
            <span class="host">{escape(host)}</span>
            <span class="lang"><i style="background:{LANG_COLORS.get(lang, '#888')}"></i>{lang}</span>
            <a class="code" href="{GH}/{repo}" aria-label="Source code for {escape(title)} on GitHub">Code</a>
          </div>
        </div>
      </article>"""


def build():
    n = len(PROJECTS)
    nav = "\n".join(f'      <a href="#{k}">{escape(t)} <span>{sum(p[1] == k for p in PROJECTS)}</span></a>' for k, t, _ in SECTIONS)
    sections = []
    for key, title, lede in SECTIONS:
        cards = "\n".join(card(p) for p in PROJECTS if p[1] == key)
        sections.append(f"""    <section id="{key}">
      <header class="sec-head"><h2>{escape(title)}</h2><p>{escape(lede)}</p></header>
      <div class="grid">
{cards}
      </div>
    </section>""")

    ld = {
        "@context": "https://schema.org", "@type": "CollectionPage",
        "name": "Coach W — projects", "url": SITE + "/",
        "mainEntity": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": live(p[4]), "name": p[2]} for i, p in enumerate(PROJECTS)]},
    }
    desc = f"{n} classroom apps, games and tools for personal finance, marketing and computer science, built by Coach W at Greer Middle College. All open source."

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Coach W</title>
  <meta name="description" content="{escape(desc)}">
  <link rel="canonical" href="{SITE}/">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Coach W — classroom apps and projects">
  <meta property="og:description" content="{escape(desc)}">
  <meta property="og:url" content="{SITE}/">
  <meta property="og:image" content="{SITE}/img/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#1f2a1b">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%231f2a1b'/%3E%3Ctext x='16' y='23' font-family='Georgia,serif' font-size='20' font-weight='700' fill='%23d4af37' text-anchor='middle'%3EW%3C/text%3E%3C/svg%3E">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,650&family=Instrument+Sans:wght@400;500;600&display=swap" rel="stylesheet">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  <style>
    :root {{
      --ink: #1d2419; --muted: #5d6657; --paper: #f5f1e8; --card: #fffdf8;
      --line: #e2dccd; --green: #1f2a1b; --gold: #d4af37; --gold-ink: #8a6d12;
      --serif: "Fraunces", Georgia, serif; --sans: "Instrument Sans", system-ui, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; scroll-padding-top: 72px; }}
    body {{ margin: 0; background: var(--paper); color: var(--ink); font: 16px/1.5 var(--sans); -webkit-font-smoothing: antialiased; }}
    a {{ color: inherit; }}
    .wrap {{ max-width: 1180px; margin: 0 auto; padding: 0 24px; }}

    .hero {{ background: var(--green); color: #efe9d8; padding: 72px 0 64px; }}
    .eyebrow {{ font-size: 13px; font-weight: 600; letter-spacing: .14em; text-transform: uppercase; color: var(--gold); margin: 0 0 20px; }}
    h1 {{ font: 650 clamp(40px, 6.4vw, 76px)/1.02 var(--serif); letter-spacing: -.02em; margin: 0; max-width: 15ch; text-wrap: balance; }}
    h1 em {{ font-style: normal; color: var(--gold); }}
    .lede {{ font-size: 19px; line-height: 1.55; color: #c9c3b1; max-width: 58ch; margin: 24px 0 0; }}
    .hero-links {{ display: flex; gap: 12px; flex-wrap: wrap; margin-top: 32px; }}
    .btn {{ display: inline-flex; align-items: center; gap: 8px; height: 44px; padding: 0 18px; border-radius: 999px; font-weight: 600; font-size: 15px; text-decoration: none; }}
    .btn.primary {{ background: var(--gold); color: var(--green); }}
    .btn.ghost {{ border: 1px solid #4a5743; color: #efe9d8; }}
    .btn:hover {{ filter: brightness(1.08); }}

    nav.cats {{ position: sticky; top: 0; z-index: 5; background: color-mix(in srgb, var(--paper) 92%, transparent); backdrop-filter: blur(8px); border-bottom: 1px solid var(--line); }}
    nav.cats .wrap {{ display: flex; gap: 6px; overflow-x: auto; padding-top: 12px; padding-bottom: 12px; scrollbar-width: none; }}
    nav.cats a {{ flex: none; text-decoration: none; font-size: 14px; font-weight: 500; padding: 7px 14px; border-radius: 999px; color: var(--muted); }}
    nav.cats a span {{ color: #a39d8c; margin-left: 2px; }}
    nav.cats a:hover {{ background: #ebe5d6; color: var(--ink); }}

    section {{ padding: 56px 0 8px; }}
    .sec-head {{ display: flex; align-items: baseline; gap: 16px; flex-wrap: wrap; border-top: 2px solid var(--ink); padding-top: 14px; margin-bottom: 28px; }}
    h2 {{ font: 650 30px/1.1 var(--serif); letter-spacing: -.01em; margin: 0; }}
    .sec-head p {{ margin: 0; color: var(--muted); }}

    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 24px; }}
    .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px; overflow: hidden; display: flex; flex-direction: column;
             box-shadow: 0 1px 2px rgb(31 42 27 / .04), 0 4px 16px -8px rgb(31 42 27 / .12); transition: transform .2s cubic-bezier(.2,.8,.2,1), box-shadow .2s; }}
    .card:hover {{ transform: translateY(-3px); box-shadow: 0 2px 4px rgb(31 42 27 / .05), 0 14px 32px -12px rgb(31 42 27 / .25); }}
    .shot {{ display: block; aspect-ratio: 16 / 10; overflow: hidden; border-bottom: 1px solid var(--line); background: #ece6d8; }}
    .shot img {{ width: 100%; height: 100%; object-fit: cover; object-position: top; display: block; transition: transform .4s cubic-bezier(.2,.8,.2,1); }}
    .card:hover .shot img {{ transform: scale(1.03); }}
    .body {{ padding: 18px 20px 16px; display: flex; flex-direction: column; flex: 1; }}
    h3 {{ font: 600 19px/1.25 var(--sans); margin: 0 0 6px; }}
    h3 a {{ text-decoration: none; }}
    h3 a:hover {{ text-decoration: underline; text-underline-offset: 3px; }}
    .body p {{ margin: 0 0 16px; color: var(--muted); font-size: 15px; }}
    .meta {{ margin-top: auto; display: flex; align-items: center; gap: 14px; font-size: 13px; color: var(--muted); }}
    .host {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }}
    .lang {{ display: inline-flex; align-items: center; gap: 6px; flex: none; }}
    .lang i {{ width: 9px; height: 9px; border-radius: 50%; }}
    .code {{ margin-left: auto; flex: none; font-weight: 600; color: var(--gold-ink); text-decoration: none; padding: 6px 10px; margin-right: -10px; border-radius: 8px; }}
    .code:hover {{ background: #f3ecd6; }}
    a:focus-visible {{ outline: 2px solid var(--gold-ink); outline-offset: 2px; border-radius: 6px; }}

    footer {{ margin-top: 72px; padding: 32px 0 48px; border-top: 1px solid var(--line); color: var(--muted); font-size: 14px; }}
    footer .wrap {{ display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; }}
    @media (max-width: 560px) {{ .hero {{ padding: 48px 0 44px; }} .lede {{ font-size: 17px; }} .grid {{ grid-template-columns: 1fr; }} }}
    @media (prefers-reduced-motion: reduce) {{ *, html {{ transition: none !important; scroll-behavior: auto; }} }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="wrap">
      <p class="eyebrow">coachw.club · {n} projects</p>
      <h1>Things I've built for the <em>classroom</em> and beyond.</h1>
      <p class="lede">Lessons, games and tools for personal finance, marketing and computer science at Greer Middle College, plus a few side projects. Every one is open source.</p>
      <div class="hero-links">
        <a class="btn primary" href="#finance">See the projects</a>
        <a class="btn ghost" href="{GH}">GitHub @grannyconger</a>
      </div>
    </div>
  </header>
  <nav class="cats" aria-label="Project categories">
    <div class="wrap">
{nav}
    </div>
  </nav>
  <main class="wrap">
{chr(10).join(sections)}
  </main>
  <footer>
    <div class="wrap">
      <span>© {date.today().year} Coach W · Hosted on GitHub Pages</span>
      <a href="{GH}">github.com/grannyconger</a>
    </div>
  </footer>
</body>
</html>
"""
    (ROOT / "index.html").write_text(html)

    today = date.today().isoformat()
    urls = [SITE + "/"] + [live(p[4]) for p in PROJECTS if p[4].startswith("/")]
    sm = "\n".join(f"  <url><loc>{escape(u)}</loc><lastmod>{today}</lastmod></url>" for u in urls)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}\n</urlset>\n')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"built {n} projects, {len(urls)} sitemap urls")


if __name__ == "__main__":
    build()
