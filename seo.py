"""Search pages for jacksonholecalendar.com.

build.py calls write_all(). It writes one page per program, one per provider and one
per topic, plus sitemap.xml, robots.txt, site.css and 404.html. It also returns the
plain-text listing and the head tags that build.py drops into the two main pages.
"""
import datetime, html, json, re, urllib.parse

BASE = "https://jacksonholecalendar.com"
KIND = {"registration": "Sign-up date", "club": "Club or class", "camp": "Camp", "noschool": "School calendar"}
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
DOW = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
TOWNS = ["Teton Village", "Wilson", "Kelly", "Moose", "Alta", "Victor", "Driggs", "Jackson"]
TOPIC_TITLE = {
    "Academics": "Academic clubs and classes for kids in Jackson Hole",
    "Arts": "Art classes for kids in Jackson Hole",
    "Financial aid": "Kids' programs in Jackson Hole with financial aid",
    "Free": "Free kids' programs in Jackson Hole",
    "Homeschool": "Homeschool classes in Jackson Hole",
    "Music and dance": "Music and dance classes for kids in Jackson Hole",
    "School-day care": "No-school day camps and afterschool care in Jackson Hole",
    "Sports and outdoors": "Sports and outdoor programs for kids in Jackson Hole",
    "STEM": "STEM and robotics programs for kids in Jackson Hole",
    "Test prep and college": "SAT, ACT and college prep in Jackson Hole",
    "YES scholarship": "Kids' programs in Jackson Hole that take One22 YES scholarships",
}
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect x='3' y='6' width='26' height='23' rx='4' fill='%23fffaf0' stroke='%231f5c4a' stroke-width='2.5'/%3E"
           "%3Cpath d='M3 13h26' stroke='%231f5c4a' stroke-width='2.5'/%3E"
           "%3Cpath d='M9 26l5-8 3 4 2-2.5 4 6.5z' fill='%23a3341f'/%3E%3C/svg%3E")


def h(s):
    return html.escape(str(s), quote=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def d(s):
    return datetime.date.fromisoformat(s)


def long(s):
    x = d(s)
    return f"{DOW[x.weekday()]}, {MON[x.month - 1]} {x.day}, {x.year}"


def mid(s):
    x = d(s)
    return f"{MON[x.month - 1]} {x.day}, {x.year}"


def clock(at):
    hh, mm = map(int, at.split(":"))
    return f"{(hh + 11) % 12 + 1}:{mm:02d} {'AM' if hh < 12 else 'PM'}"


def dates(e):
    if e.get("end") and e["end"] != e["start"]:
        return f"{mid(e['start'])} through {mid(e['end'])}"
    return long(e["start"]) + (f" at {clock(e['at'])}" if e.get("at") else "")


def kind_label(e):
    if e["cat"] != "registration": return KIND[e["cat"]]
    return {"opens": "Sign-up opens", "closes": "Sign-up deadline"}.get(e.get("reg"), "Sign-up date")


def summary(e):
    """One or two plain sentences. This is what a search result shows."""
    if e["cat"] == "noschool":
        return f"{e['title']} is on the Teton County School District calendar for {dates(e)}. See what kids' camps and programs run in Jackson Hole that day."
    who = f", for {e['ages'][0].lower() + e['ages'][1:]}" if e.get("ages") else ""
    teen = e.get("gmin") is not None and e["gmin"] >= 9
    if e["cat"] == "registration":
        s = f"{e['title']} on {dates(e)}. The program is from {e['provider']} in Jackson Hole, Wyoming{who}."
    else:
        word = "camp" if e["cat"] == "camp" else "program"
        lead = f"a {word} for teens" if teen else f"a kids' {word}"
        s = f"{e['title']} is {lead} from {e['provider']} in Jackson Hole, Wyoming{who}. It runs {dates(e)}."
    if e.get("cost"): s += f" Cost: {e['cost']}."
    return s


def gcal(e):
    span = e["cat"] in ("camp", "noschool")
    title = ("Starts: " if e["cat"] == "club" and e.get("end") else "") + e["title"]
    if e["cat"] != "noschool": title += f" ({e['provider']})"
    c = lambda s: s.replace("-", "")
    if e.get("at"):
        hh, mm = map(int, e["at"].split(":"))
        m2 = hh * 60 + mm + 30
        when = f"{c(e['start'])}T{hh:02d}{mm:02d}00/{c(e['start'])}T{m2 // 60:02d}{m2 % 60:02d}00"
    else:
        last = d(e["end"]) if (span and e.get("end")) else d(e["start"])
        when = f"{c(e['start'])}/{(last + datetime.timedelta(days=1)).strftime('%Y%m%d')}"
    det = [x for x in (e.get("when"), e.get("note")) if x]
    det.append("Details and sign-up: " + (e.get("signup_url") or e["url"]))
    det.append("From jacksonholecalendar.com/kids. Please confirm dates on the program's page.")
    q = {"action": "TEMPLATE", "text": title, "dates": when, "details": "\n".join(det)}
    if e.get("at"): q["ctz"] = "America/Denver"
    if e.get("location"): q["location"] = e["location"]
    return "https://calendar.google.com/calendar/render?" + urllib.parse.urlencode(q)


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


def head_tags(title, desc, path, kind="website", extra=""):
    """Tags shared by every page. path is the page's address on the site, such as /kids/."""
    url = BASE + path
    return "\n".join([
        f"<title>{h(title)}</title>",
        f'<meta name="description" content="{h(desc)}">',
        f'<link rel="canonical" href="{url}">',
        f'<link rel="icon" href="{FAVICON}">',
        f'<meta property="og:site_name" content="Jackson Hole Calendar">',
        f'<meta property="og:type" content="{kind}">',
        f'<meta property="og:title" content="{h(title)}">',
        f'<meta property="og:description" content="{h(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{BASE}/og.png">',
        '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        extra,
    ])


def crumbs(items):
    return ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p} for i, (n, p) in enumerate(items)]})


def event_ld(e):
    if e["cat"] not in ("club", "camp"): return ""
    loc = e.get("location") or e["provider"]
    town = next((t for t in TOWNS if t in loc), "Jackson")
    o = {"@context": "https://schema.org", "@type": "Event", "name": e["title"], "startDate": e["start"],
         "endDate": e.get("end") or e["start"],
         "eventStatus": "https://schema.org/EventScheduled",
         "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
         "location": {"@type": "Place", "name": loc, "address": {"@type": "PostalAddress", "streetAddress": loc,
                      "addressLocality": town, "addressRegion": "ID" if town in ("Victor", "Driggs") else "WY", "addressCountry": "US"}},
         "organizer": {"@type": "Organization", "name": e["provider"], "url": e["url"]},
         "description": summary(e), "url": f"{BASE}/kids/p/{e['id']}/"}
    if e.get("cost", "").strip().lower() == "free":
        o["isAccessibleForFree"] = True
        o["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "USD", "url": e.get("signup_url") or e["url"],
                       "availability": "https://schema.org/InStock"}
    return ld(o)


def shell(head, trail, body, checked):
    nav = " &rsaquo; ".join(f'<a href="{p}">{h(n)}</a>' for n, p in trail)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{head}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Alfa+Slab+One&family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=Zilla+Slab:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">
</head>
<body class="page">
<header class="bar"><div class="wrap"><a class="brand" href="/">Jackson Hole Calendar</a><nav aria-label="You are here">{nav}</nav></div></header>
<main class="wrap">
{body}
  <footer>
    <p>Every listing comes from the program's own website and links back to it. Dates change, so please confirm on the program's page before you plan around one.</p>
    <p>This page was last checked on {mid(checked)}.</p>
  </footer>
</main>
</body>
</html>
"""


def card(e):
    """A short linked line for lists on provider and topic pages."""
    bits = [dates(e)] + [e[k] for k in ("ages", "cost") if e.get(k)]
    return (f'<li class="ev" data-cat="{kind_cat(e)}"><div class="body"><span class="kind">{h(kind_label(e))}</span>'
            f'<h3><a href="/kids/p/{e["id"]}/">{h(e["title"])}</a></h3><span class="prov">{h(e["provider"])}</span>'
            f'<p class="when">{h(". ".join(bits))}.</p></div></li>')


def kind_cat(e):
    return "deadline" if e["cat"] == "registration" and e.get("reg") != "opens" else e["cat"]


def program_page(e, evs, checked):
    path = f"/kids/p/{e['id']}/"
    org = f"/kids/org/{slug(e['provider'])}/"
    title = f"{e['title']}, {mid(e['start'])} | {e['provider']} | Jackson Hole Calendar"
    if e["cat"] == "noschool": title = f"{e['title']}, {mid(e['start'])} | Teton County schools | Jackson Hole Calendar"
    trail = [("Kids' Programs", "/kids/")] + ([(e["provider"], org)] if e["cat"] != "noschool" else [])
    head = head_tags(title, summary(e), path, "article",
                     event_ld(e) + crumbs([("Jackson Hole Calendar", "/")] + trail + [(e["title"], path)]))
    rows = [("Dates", dates(e))]
    if e.get("when"): rows.append(("Days and times", e["when"]))
    if e.get("ages"): rows.append(("Ages", e["ages"]))
    if e.get("cost"): rows.append(("Cost", e["cost"]))
    if e.get("location"): rows.append(("Where", e["location"]))
    if e.get("signup"): rows.append(("How to sign up", e["signup"]))
    facts = "".join(f"<dt>{h(k)}</dt><dd>{h(v)}</dd>" for k, v in rows)
    help_ = ""
    if e.get("yes"):
        help_ += '<p class="helpline">This program takes <a href="https://one22jh.org/get-help/youth-enrichment-scholarships/">One22 YES scholarships</a>.</p>'
    if e.get("aid"):
        help_ += f'<p class="helpline">This provider offers its own <a href="{h(e.get("aid_url") or e["url"])}">financial aid</a>.</p>'
    acts = f'<a class="btn" href="{h(e.get("signup_url") or e["url"])}">{"District calendar" if e["cat"] == "noschool" else "Sign up" if e.get("signup_url") else "Details and sign-up"}</a>'
    if e.get("signup_url"): acts += f'<a class="btn ghost" href="{h(e["url"])}">Details</a>'
    acts += f'<a class="btn ghost" href="{h(gcal(e))}">Add to Google Calendar</a><a class="btn ghost" href="/kids/e/{e["id"]}.ics">Apple or Outlook</a>'
    today = datetime.date.today().isoformat()
    more = [x for x in evs if x["provider"] == e["provider"] and x["id"] != e["id"] and x["cat"] != "noschool" and (x.get("end") or x["start"]) >= today][:8]
    more_html = ""
    if more and e["cat"] != "noschool":
        more_html = (f'<section><h2>More from {h(e["provider"])}</h2><ul class="list">' + "".join(card(x) for x in more)
                     + f'</ul><p class="sub"><a href="{org}">See every listing from {h(e["provider"])}.</a></p></section>')
    tags = [t for t in e.get("tags", []) if t in TOPIC_TITLE]
    tag_html = ('<p class="sub">Topics: ' + ", ".join(f'<a href="/kids/topic/{slug(t)}/">{h(t)}</a>' for t in tags) + ".</p>") if tags else ""
    prov = "" if e["cat"] == "noschool" else f'<p class="prov"><a href="{org}">{h(e["provider"])}</a></p>'
    body = f"""  <article class="prog" data-cat="{kind_cat(e)}">
    <span class="kind">{h(kind_label(e))}</span>
    <h1>{h(e["title"])}</h1>
    {prov}
    <p class="lede">{h(summary(e))}</p>
    <dl class="facts2">{facts}</dl>
    {f'<p class="note">{h(e["note"])}</p>' if e.get("note") else ''}
    {help_}
    <div class="btns">{acts}</div>
    {tag_html}
  </article>
{more_html}
  <p class="sub"><a href="/kids/">See the full kids' calendar for Jackson Hole.</a></p>"""
    return shell(head, trail, body, checked)


def list_page(title, intro, path, trail, items, checked, extra_ld=""):
    head = head_tags(title + " | Jackson Hole Calendar", intro, path, "website",
                     extra_ld + crumbs([("Jackson Hole Calendar", "/")] + trail + [(title, path)])
                     + ld({"@context": "https://schema.org", "@type": "ItemList", "name": title, "itemListElement": [
                         {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/kids/p/{x['id']}/", "name": x["title"]} for i, x in enumerate(items)]}))
    lst = ('<ul class="list">' + "".join(card(x) for x in items) + "</ul>") if items else '<p class="empty">Nothing is posted here right now. We check again on every crawl.</p>'
    body = f"""  <h1>{h(title)}</h1>
  <p class="lede">{h(intro)}</p>
{lst}
  <p class="sub"><a href="/kids/">See the full kids' calendar for Jackson Hole, with filters by grade and topic.</a></p>"""
    return shell(head, trail, body, checked)


def static_list(evs):
    """Plain links to every upcoming listing. Search engines read this before the script runs."""
    out = ['<ul class="static">']
    for e in evs:
        bits = [dates(e)] + [e[k] for k in ("ages", "cost") if e.get(k)]
        prov = "" if e["cat"] == "noschool" else f", {h(e['provider'])}"
        out.append(f'<li><a href="p/{e["id"]}/">{h(e["title"])}</a>{prov}. {h(". ".join(bits))}.</li>')
    out.append("</ul>")
    return "\n".join(out)


PAGE_CSS = """
body.page h1{font-family:var(--display);font-weight:700;font-size:clamp(1.7rem,5vw,2.5rem);line-height:1.15;text-shadow:none;margin:6px 0 4px;letter-spacing:0}
.bar{background:var(--sign);color:var(--sign-ink);padding:12px 0;font-size:.93rem}
.bar .wrap{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline}
.bar a{color:inherit;text-underline-offset:3px}
.bar .brand{font-family:var(--poster);font-size:1.15rem;text-decoration:none;letter-spacing:.01em}
main.wrap{padding-top:26px}
.prog{--c:var(--club)} .prog[data-cat="registration"]{--c:var(--reg)} .prog[data-cat="deadline"]{--c:var(--dead)} .prog[data-cat="camp"]{--c:var(--camp)} .prog[data-cat="noschool"]{--c:var(--noschool)}
.prog .prov{font-size:1.05rem;margin:0}
.facts2{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;margin:20px 0;padding:16px;background:var(--surface);border:1px solid var(--line);border-left:6px solid var(--c);border-radius:6px}
.facts2 dt{font-weight:700;color:var(--muted);font-size:.93rem}
.facts2 dd{margin:0}
.helpline{margin:8px 0 0;font-weight:700}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 10px}
.btns .btn{font-weight:700;font-size:.95rem;text-decoration:none;border-radius:6px;padding:9px 14px;background:var(--c);color:var(--surface);border:2px solid var(--c)}
.btns .btn.ghost{background:transparent;color:var(--c)}
body.page section{margin-top:34px}
body.page .list .ev{grid-template-columns:1fr}
body.page .list h3 a{text-underline-offset:3px}
.static{margin:0;padding-left:20px;display:grid;gap:6px;font-size:.95rem}
h3 a.t,a.pv{color:inherit;text-decoration:none} h3 a.t:hover,a.pv:hover{text-decoration:underline}
"""


def write_all(site, data, evs, style):
    kids = site / "kids"
    checked = data.get("checked") or datetime.date.today().isoformat()
    today = datetime.date.today().isoformat()
    up = [e for e in evs if (e.get("end") or e["start"]) >= today]
    (site / "site.css").write_text(style + PAGE_CSS, encoding="utf-8")
    urls = [("/", "1.0"), ("/kids/", "1.0")]

    made = set()
    for e in evs:
        p = kids / "p" / e["id"]
        p.mkdir(parents=True, exist_ok=True)
        (p / "index.html").write_text(program_page(e, evs, checked), encoding="utf-8")
        made.add(e["id"])
        if (e.get("end") or e["start"]) >= today: urls.append((f"/kids/p/{e['id']}/", "0.7"))
    if (kids / "p").exists():
        for p in (kids / "p").iterdir():
            if p.is_dir() and p.name not in made:
                for f in p.iterdir(): f.unlink()
                p.rmdir()

    provs = sorted({e["provider"] for e in evs if e["cat"] != "noschool"})
    for name in provs:
        items = [e for e in up if e["provider"] == name]
        path = f"/kids/org/{slug(name)}/"
        n = len(items)
        intro = (f"{name} has {n} {'listing' if n == 1 else 'listings'} on the Jackson Hole kids' calendar right now. "
                 "Each one shows the dates, ages, cost and how to sign up.")
        home = next((e["url"] for e in evs if e["provider"] == name), None)
        org_ld = ld({"@context": "https://schema.org", "@type": "Organization", "name": name, "url": home,
                     "address": {"@type": "PostalAddress", "addressLocality": "Jackson", "addressRegion": "WY", "addressCountry": "US"}})
        p = kids / "org" / slug(name)
        p.mkdir(parents=True, exist_ok=True)
        (p / "index.html").write_text(list_page(f"{name}: kids' programs and sign-up dates", intro, path,
                                                [("Kids' Programs", "/kids/")], items, checked, org_ld), encoding="utf-8")
        urls.append((path, "0.8"))

    for t, title in TOPIC_TITLE.items():
        items = [e for e in up if t in e.get("tags", []) and kind_cat(e) != "deadline"]
        path = f"/kids/topic/{slug(t)}/"
        n = len(items)
        intro = (f"Here {'is' if n == 1 else 'are'} {n} {'listing' if n == 1 else 'listings'} in Jackson, Wyoming, with dates, ages, cost and sign-up links. "
                 "The list is checked against each program's own website.")
        p = kids / "topic" / slug(t)
        p.mkdir(parents=True, exist_ok=True)
        (p / "index.html").write_text(list_page(title, intro, path, [("Kids' Programs", "/kids/")], items, checked), encoding="utf-8")
        urls.append((path, "0.8"))

    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{BASE}{u}</loc><lastmod>{checked}</lastmod><priority>{pr}</priority></url>" for u, pr in urls]
    sm.append("</urlset>")
    (site / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (site / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    nf = shell(head_tags("Page not found | Jackson Hole Calendar", "This page is not on the Jackson Hole Calendar.", "/404.html",
                         extra='<meta name="robots" content="noindex">'),
               [("Kids' Programs", "/kids/")],
               '  <h1>That page is not here.</h1>\n  <p class="lede">The program may have ended, or the address may have changed. <a href="/kids/">The full kids\' calendar</a> has everything that is posted now.</p>', checked)
    (site / "404.html").write_text(nf, encoding="utf-8")

    n_club = sum(1 for e in up if e["cat"] in ("club", "camp"))
    kids_head = head_tags(
        "Kids' Clubs, Camps and Classes in Jackson Hole, Wyoming | Jackson Hole Calendar",
        f"{n_club} afterschool clubs, classes and camps for kids in Jackson, Wyoming, with sign-up dates and no-school days. Filter by grade and topic, and add any of them to your own calendar.",
        "/kids/", "website",
        crumbs([("Jackson Hole Calendar", "/"), ("Kids' Programs", "/kids/")])
        + ld({"@context": "https://schema.org", "@type": "ItemList", "name": "Kids' programs in Jackson Hole", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/kids/p/{x['id']}/", "name": x["title"]} for i, x in enumerate(up)]}))
    home_head = head_tags(
        "Jackson Hole Calendar: Kids' Programs, Camps and Sign-Up Dates in Jackson, Wyoming",
        "One calendar for kids' clubs, camps, classes, sign-up dates and no-school days in Jackson Hole, Wyoming. Subscribe to only the parts you care about.",
        "/", "website",
        ld({"@context": "https://schema.org", "@type": "WebSite", "name": "Jackson Hole Calendar", "url": BASE + "/"}))
    links = ('<p class="sub seo-links">Browse by topic: ' + ", ".join(f'<a href="topic/{slug(t)}/">{h(t)}</a>' for t in TOPIC_TITLE)
             + '.</p>\n<p class="sub seo-links">Browse by provider: ' + ", ".join(f'<a href="org/{slug(n)}/">{h(n)}</a>' for n in provs) + ".</p>")
    return {"kids_head": kids_head, "home_head": home_head, "static": static_list(up), "links": links,
            "pages": len(made) + len(provs) + len(TOPIC_TITLE)}
