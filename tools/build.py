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

# (id, title in the menu and on the page, one line under the title)
SECTIONS = [
    ("finance", "Personal Finance", "Taxes, credit, loans and investing, practiced hands-on."),
    ("marketing", "Marketing", "Products, customers, and how a company is organized."),
    ("programming", "Programming", "For Intro to Computer Programming: coding practice, projects and student work."),
    ("extras", "Extras", "Tools for every classroom, and sites for GMC clubs and teams."),
]
# older section keys in PROJECTS, folded into the four above
ALIAS = {"business": "marketing", "cs": "programming", "classroom": "extras", "gmc": "extras"}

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


def section_of(p):
    return ALIAS.get(p[1], p[1])


def credit(repo):
    if repo not in CREDITS:
        return ""
    pre, name, url = CREDITS[repo]
    return f'\n          <p class="credit">{escape(pre)}<a href="{url}">{escape(name)}</a>.</p>'


def card(p, no):
    repo, _, title, blurb, url, _lang = p
    href = escape(live(url))
    return f"""        <li class="card">
          <div class="art"><img src="img/{repo}.jpg" alt="" width="800" height="500" loading="lazy" decoding="async"></div>
          <div class="card-top"><h3><a href="{href}">{escape(title)}</a></h3><span class="no" aria-hidden="true">{no:02d}</span></div>
          <p>{escape(blurb)}</p>{credit(repo)}
          <p class="url">{escape(address(url))}</p>
        </li>"""


def build():
    n = len(PROJECTS)
    ordered = [p for k, _, _ in SECTIONS for p in PROJECTS if section_of(p) == k]
    links = "\n".join(f'          <li><a href="#{k}">{escape(t)}</a></li>' for k, t, _ in SECTIONS)
    menu = "\n".join(f'        <li><a href="#{k}">{escape(t)} <span>{sum(section_of(p) == k for p in PROJECTS)}</span></a></li>' for k, t, _ in SECTIONS)
    sections, no = [], 0
    for key, title, lede in SECTIONS:
        items = [p for p in PROJECTS if section_of(p) == key]
        cards = []
        for p in items:
            no += 1
            cards.append(card(p, no))
        sections.append(f"""    <section class="set" id="{key}" aria-labelledby="h-{key}">
      <header class="set-head">
        <h2 id="h-{key}">{escape(title)}</h2>
        <p>{escape(lede)}</p>
        <span class="count">{len(items)} apps</span>
      </header>
      <ol class="binder" start="{no - len(items) + 1}">
{chr(10).join(cards)}
      </ol>
    </section>""")

    ld = {
        "@context": "https://schema.org", "@type": "CollectionPage",
        "name": "Coach W — web apps for Greer Middle College", "url": SITE + "/",
        "mainEntity": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": live(p[4]), "name": p[2]} for i, p in enumerate(ordered)]},
    }
    desc = f"Custom web apps for GMC students: {n} lessons, tools and sites Coach W built for classes, clubs and teams at Greer Middle College."

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>Coach W · Lessons students play</title>
  <meta name="description" content="{escape(desc)}">
  <link rel="canonical" href="{SITE}/">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Coach W · Lessons students play">
  <meta property="og:description" content="{escape(desc)}">
  <meta property="og:url" content="{SITE}/">
  <meta property="og:image" content="{SITE}/img/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#0c140b">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23232e1f'/%3E%3Ctext x='16' y='23.5' font-family='Arial Narrow,Arial,sans-serif' font-size='21' font-weight='800' fill='%23d4af37' text-anchor='middle'%3EW%3C/text%3E%3C/svg%3E">
  <link rel="preload" href="fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="img/hero/land-still-0.webp" as="image" media="(min-aspect-ratio: 9/10)">
  <link rel="preload" href="img/hero/port-still-0.webp" as="image" media="(max-aspect-ratio: 9/10)">
  <link rel="stylesheet" href="css/site.css">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
  <header class="hero" id="hero">
    <picture class="still">
      <source media="(prefers-reduced-motion: reduce) and (max-aspect-ratio: 9/10)" srcset="img/hero/port-still-final.webp">
      <source media="(prefers-reduced-motion: reduce)" srcset="img/hero/land-still-final.webp">
      <source media="(max-aspect-ratio: 9/10)" srcset="img/hero/port-still-0.webp">
      <img src="img/hero/land-still-0.webp" alt="" width="3072" height="2048" fetchpriority="high">
    </picture>
    <div class="fx" id="photo"></div>
    <div class="fx" id="paint"></div>
    <div class="fx" id="card"></div>
    <div class="fx" id="rays"></div>
    <div class="fx" id="fade"></div>
    <div class="ui">
      <nav class="top" aria-label="Main">
        <a class="mark" href="/">Coach W</a>
        <ul class="links">
{links}
        </ul>
        <button class="menu-btn" type="button" aria-haspopup="dialog" aria-controls="menu">Menu</button>
      </nav>
      <div class="lockup">
        <h1>Lessons<br>students<br><em>play</em></h1>
        <a class="badge" href="#finance"><span>See the apps</span></a>
      </div>
      <p class="caps"><span>Custom web apps for GMC students</span><span>Greer Middle College</span></p>
    </div>
    <div class="fx" id="grain"></div>
  </header>
  <dialog id="menu" class="menu" aria-label="Menu">
    <div class="menu-in">
      <div class="top"><span class="mark">Coach W</span><button class="menu-close" type="button">Close</button></div>
      <ol>
{menu}
      </ol>
    </div>
  </dialog>
  <main>
{chr(10).join(sections)}
  </main>
  <footer>
    <span class="mark">Coach W</span>
    <span>Greer Middle College · Updated {date.today().strftime('%B %Y')}</span>
  </footer>
  <script type="module" src="js/site.js"></script>
  <script type="module" src="js/hero.js"></script>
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
