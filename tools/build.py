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
    ("finance", "Personal Finance", "Taxes, credit, loans and investing, practiced hands-on."),
    ("business", "Marketing", "Activities for marketing lessons."),
    ("cs", "Intro to Computer Programming", "Coding practice, projects and student work."),
    ("classroom", "Every classroom", "Tools for any class, and a reference for teachers."),
    ("gmc", "Around GMC", "Sites for GMC clubs and teams."),
]

HERO = "stax"  # big preview in the header; screenshot at img/hero.jpg

# Taglines: what students do, and what it teaches. The section title names the class.
# (repo, section, title, tagline, live URL, language)
PROJECTS = [
    ("1040", "finance", "Tax Return Practice", "Students complete a practice Form 1040 from sample W-2s and check their work, learning how wages, deductions and withholding turn into a refund or a bill.", "/1040/", "JavaScript"),
    ("taxes", "finance", "Your First 1040", "Students trace where every number on a first tax return comes from, from paycheck to final line.", "/taxes/", "HTML"),
    ("credit-creatures", "finance", "Credit Creatures", "A gamified simulation: students raise a creature through its credit life and watch each money choice move its credit score.", "/credit-creatures/", "JavaScript"),
    ("credit-quest", "finance", "Credit Quest", "Students answer scenario-based quiz questions and see how each decision builds or damages a credit score.", "/credit-quest/", "JavaScript"),
    ("roll", "finance", "Roll with the Market", "Students play a live dice market game, choosing IN or OUT each round, then defend their choices with claim, evidence and reasoning.", "/roll/", "JavaScript"),
    ("itg", "finance", "Invest, Trade, or Bet?", "Students sort money scenarios into investing, trading or gambling and explain the difference using claim, evidence and reasoning.", "/itg/", "JavaScript"),
    ("stax", "finance", "$tax Hall of Fame", "The class record book for BuildYourStax.com, where students build investment portfolios and compete for the best returns.", "/stax/", "JavaScript"),
    ("loans", "finance", "Auto Loan Practice", "Students run 36 auto loan offers through an amortization calculator to see how rate and term change the monthly payment and total interest.", "/loans/", "HTML"),
    ("mortgage-rate-explorer", "finance", "Mortgage Rate Explorer", "Students explore 55 years of U.S. mortgage rates on an interactive graph and calculator to see how timing changes the cost of a home.", "https://mortgage-rate-explorer.vercel.app", "JavaScript"),
    ("markadex", "business", "Markadex Cards", "Students build a baseball-style card for a real product, scouting its problem, offer, customer and sales stats.", "/markadex/", "HTML"),
    ("orgcharts", "business", "Organization Charts", "Interactive org charts for a marketing lesson on how organizations are structured and who does what.", "/orgcharts/", "HTML"),
    ("icp", "cs", "ICP Course Site", "Students build App Lab projects from a mockup and checklist, then upload them and get a score and corrections in seconds.", "/icp/", "HTML"),
    ("cyoa", "cs", "Choose Your Own Adventure", "Students write branching adventure stories and build them into interactive web pages with HTML.", "/cyoa/", "HTML"),
    ("flippy-do", "cs", "Flippy Do", "Students flip bits to convert between binary and decimal and see how computers store numbers.", "/flippy-do/", "HTML"),
    ("mood-meter", "classroom", "Mood Meter", "Students in any class check in by naming how they feel by energy and pleasantness, building emotional literacy.", "https://mood-meter-ruby.vercel.app", "JavaScript"),
    ("vocab-strats", "classroom", "Vocabulary Strategies Toolkit", "A quick reference for teachers: twelve strategies for teaching vocabulary in any subject.", "https://vocab-strats.vercel.app", "HTML"),
    ("SLC-fall2026", "classroom", "Student-Led Conferences", "A live schedule and agenda display for conference days, as students lead conversations about their own progress.", "/SLC-fall2026/", "HTML"),
    ("bots", "gmc", "GMC Robotics", "Team pages, a season calendar and event countdowns for the robotics club.", "/bots/", "JavaScript"),
    ("rungmc", "gmc", "GMC Running Stats", "Times, records and leaderboards for the cross country and track teams.", "/rungmc/", "JavaScript"),
    ("teamquiz", "gmc", "Pit Crew Planner", "Game-day schedules and crew sign-in for the Pit Crew club.", "http://pitcrew.club/", "HTML"),
    ("chs", "gmc", "Rock the Block", "An offline itinerary for the swim team’s weekend away: schedule, heats, seating and directions.", "/chs/", "HTML"),
]

# Credit owed to others, shown under the tagline: repo -> (text before link, link text, url)
CREDITS = {
    "mood-meter": ("Based on the Mood Meter from the ", "Yale Center for Emotional Intelligence", "https://www.ycei.org/"),
}

def live(url):
    return SITE + url if url.startswith("/") else url


def address(url):
    return live(url).split("//", 1)[1].rstrip("/")


def card(p, featured=False):
    repo, _, title, blurb, url, _lang = p
    href = escape(live(url))
    return f"""      <article class="card{' feat' if featured else ''}">
        <a class="frame" href="{href}" tabindex="-1" aria-hidden="true">
          <span class="addr">{escape(address(url))}</span>
          <img src="img/{repo}{'-lg' if featured else ''}.jpg" alt="" width="{1200 if featured else 800}" height="{750 if featured else 500}" loading="lazy" decoding="async">
        </a>
        <h3><a href="{href}">{escape(title)}</a></h3>
        <p>{escape(blurb)}</p>{credit(repo)}
      </article>"""


def credit(repo):
    if repo not in CREDITS:
        return ""
    pre, name, url = CREDITS[repo]
    return f'\n        <p class="credit">{escape(pre)}<a href="{url}">{escape(name)}</a>.</p>'


def build():
    n = len(PROJECTS)
    hero = next(p for p in PROJECTS if p[0] == HERO)
    nav = "\n".join(f'      <a href="#{k}">{escape(t)} <span>{sum(p[1] == k for p in PROJECTS)}</span></a>' for k, t, _ in SECTIONS)
    sections = []
    for key, title, lede in SECTIONS:
        items = [p for p in PROJECTS if p[1] == key]
        cards = "\n".join(card(p, featured=(i == 0 and len(items) >= 3)) for i, p in enumerate(items))
        sections.append(f"""    <section id="{key}">
      <h2>{escape(title)}</h2>
      <p class="lede">{escape(lede)}</p>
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
    desc = f"{n} web apps built by Coach W for classes, clubs and teams at Greer Middle College: personal finance, marketing, computer science and more."

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Coach W</title>
  <meta name="description" content="{escape(desc)}">
  <link rel="canonical" href="{SITE}/">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Coach W — {n} web apps for Greer Middle College">
  <meta property="og:description" content="{escape(desc)}">
  <meta property="og:url" content="{SITE}/">
  <meta property="og:image" content="{SITE}/img/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#232e1f">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23232e1f'/%3E%3Ctext x='16' y='23.5' font-family='Arial Narrow,Arial,sans-serif' font-size='21' font-weight='800' fill='%23d4af37' text-anchor='middle'%3EW%3C/text%3E%3C/svg%3E">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&display=swap" rel="stylesheet">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  <style>
    :root {{
      --green: #232e1f; --green-2: #2c3927; --gold: #d4af37;
      --page: #f5f7f2; --raised: #e9ece5; --line: rgb(28 35 26 / .1);
      --ink: #1c231a; --ink-2: #4b5447; --ink-3: #5f675b;
      --on-green: #eef0e8; --on-green-2: #b9c0b1;
      --ease: cubic-bezier(.32, .72, 0, 1);
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-padding-top: 64px; }}
    body {{ margin: 0; background: var(--page); color: var(--ink); font: 400 16px/1.5 Archivo, system-ui, sans-serif; -webkit-font-smoothing: antialiased; }}
    a {{ color: inherit; }}
    a:focus-visible {{ outline: 2px solid var(--gold); outline-offset: 3px; border-radius: 4px; }}
    .wrap {{ max-width: 1200px; margin: 0 auto; padding: 0 32px; }}
    .vh {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }}

    /* header: the count is the headline, one real app is the picture */
    .hero {{ background: var(--green); color: var(--on-green); padding-top: 40px; margin-bottom: 200px; display: flow-root; }}
    .brand {{ font-weight: 600; font-size: 17px; color: var(--gold); margin: 0 0 56px; }}
    .intro {{ display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 0 48px; align-items: end; margin-bottom: 56px; }}
    .count {{ font-size: clamp(120px, 17vw, 216px); line-height: .78; font-weight: 850; font-stretch: 70%; letter-spacing: -.02em; color: var(--gold); }}
    h1 {{ margin: 0; font-weight: 500; font-size: 24px; line-height: 1.35; max-width: 30ch; text-wrap: balance; }}
    .hero-shot {{ display: block; margin-bottom: -160px; text-decoration: none; border-radius: 10px; overflow: hidden; background: var(--green-2);
                  box-shadow: 0 0 0 1px rgb(255 255 255 / .1), 0 2px 2px rgb(10 16 8 / .08), 0 4px 4px rgb(10 16 8 / .08), 0 8px 8px rgb(10 16 8 / .08), 0 16px 16px rgb(10 16 8 / .08), 0 32px 32px rgb(10 16 8 / .08); }}
    .hero-shot .addr {{ background: var(--green-2); color: var(--on-green-2); }}
    .hero-shot img {{ display: block; width: 100%; aspect-ratio: 12 / 5; height: auto; object-fit: cover; object-position: top; }}

    nav.cats {{ position: sticky; top: 0; z-index: 5; background: rgb(245 247 242 / .94); backdrop-filter: blur(8px); }}
    nav.cats .wrap {{ display: flex; gap: 4px; overflow-x: auto; padding-top: 10px; padding-bottom: 10px; scrollbar-width: none; }}
    nav.cats a {{ flex: none; text-decoration: none; font-size: 14px; font-weight: 500; padding: 6px 12px; border-radius: 6px; color: var(--ink-2); transition: background-color .15s ease; }}
    nav.cats a span {{ color: var(--ink-3); font-variant-numeric: tabular-nums; }}

    section {{ padding-top: 72px; }}
    h2 {{ margin: 0; font-size: clamp(32px, 4vw, 44px); line-height: 1.05; font-weight: 800; font-stretch: 75%; letter-spacing: -.01em; }}
    .lede {{ margin: 8px 0 32px; color: var(--ink-2); font-size: 17px; text-wrap: pretty; }}

    .grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 48px 32px; grid-auto-flow: row dense; }}
    .card {{ display: flex; flex-direction: column; min-width: 0; }}
    .feat {{ grid-column: 1 / -1; display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 1fr); grid-template-rows: auto auto auto 1fr; column-gap: 32px; }}
    .feat .frame {{ grid-row: 1 / span 4; }}
    .feat h3 {{ margin-top: 28px; font-size: 32px; line-height: 1.1; font-weight: 800; font-stretch: 75%; letter-spacing: -.01em; }}
    .feat p {{ font-size: 17px; margin-top: 4px; }}
    .frame {{ text-decoration: none; display: flex; flex-direction: column; border-radius: 10px; overflow: hidden; background: #fff; box-shadow: 0 0 0 1px var(--line); transition: box-shadow .15s ease; }}
    .addr {{ display: block; padding: 6px 12px; font-size: 12px; line-height: 16px; color: var(--ink-3); background: var(--raised); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .frame img {{ display: block; width: 100%; aspect-ratio: 16 / 10; height: auto; object-fit: cover; object-position: top left; }}
    h3 {{ margin: 16px 0 4px; font-size: 19px; line-height: 1.3; font-weight: 600; }}
    h3 a {{ text-decoration: none; }}
    .card .credit {{ margin-top: 8px; font-size: 13px; color: var(--ink-3); }}
    .card .credit a {{ text-underline-offset: 2px; }}
    .card p {{ margin: 0; color: var(--ink-2); font-size: 15px; text-wrap: pretty; }}

    @media (hover: hover) and (pointer: fine) {{
      nav.cats a:hover {{ background: var(--raised); color: var(--ink); }}
      .card:hover .frame {{ box-shadow: 0 0 0 1px rgb(28 35 26 / .35); }}
      h3 a:hover {{ text-decoration: underline; text-underline-offset: 3px; }}
    }}

    footer {{ margin-top: 112px; padding: 32px 0 48px; color: var(--ink-3); font-size: 14px; }}
    footer .wrap {{ display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; }}

    @media (max-width: 960px) {{
      .intro {{ grid-template-columns: 1fr; gap: 24px; }}
      .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .feat {{ display: flex; }}
      .feat h3 {{ margin-top: 16px; font-size: 26px; }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 20px; }}
      .hero {{ padding-top: 28px; margin-bottom: 128px; }}
      .brand {{ margin-bottom: 32px; }}
      .intro {{ margin-bottom: 40px; }}
      h1 {{ font-size: 20px; }}
      .hero-shot {{ margin-bottom: -96px; }}
      .hero-shot img {{ aspect-ratio: 16 / 10; }}
      .grid {{ grid-template-columns: 1fr; gap: 40px; }}
      .feat h3 {{ font-size: 24px; }}
      section {{ padding-top: 56px; }}
    }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="wrap">
      <p class="brand">Coach W</p>
      <div class="intro">
        <span class="count" aria-hidden="true">{n}</span>
        <div>
          <h1><span class="vh">{n} </span>web apps I’ve built for classes, clubs and teams at Greer Middle College.</h1>
        </div>
      </div>
      <a class="hero-shot" href="{escape(live(hero[4]))}" aria-label="Open {escape(hero[2])}">
        <span class="addr">{escape(address(hero[4]))}</span>
        <img src="img/hero.jpg" alt="{escape(hero[2])}: {escape(hero[3])}" width="1200" height="600">
      </a>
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
      <span>Coach W, Greer Middle College. Updated {date.today().strftime('%B %Y')}.</span>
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
