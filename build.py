#!/usr/bin/env python3
"""Build jacksonholecalendar.com from data/events.json.

Outputs docs/index.html (home), docs/kids/index.html, docs/kids/feeds/*.ics, docs/kids/e/<id>.ics, docs/CNAME. GitHub Pages serves the docs folder.
Run: python3 build.py
"""
import json, os, re, datetime, pathlib, sys
import seo

ROOT = pathlib.Path(__file__).parent
SITE = ROOT / "docs"
KIDS = SITE / "kids"
DOMAIN = "jacksonholecalendar.com"

VTZ = """BEGIN:VTIMEZONE
TZID:America/Denver
BEGIN:DAYLIGHT
TZOFFSETFROM:-0700
TZOFFSETTO:-0600
TZNAME:MDT
DTSTART:19700308T020000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:-0600
TZOFFSETTO:-0700
TZNAME:MST
DTSTART:19701101T020000
RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU
END:STANDARD
END:VTIMEZONE""".splitlines()

FEEDS = {
    "all": ("Jackson Hole Calendar: Everything", None),
    "registration": ("Jackson Hole Calendar: Sign-up opens", "opens"),
    "deadlines": ("Jackson Hole Calendar: Sign-up deadlines", "deadline"),
    "clubs": ("Jackson Hole Calendar: Clubs and classes", "club"),
    "camps": ("Jackson Hole Calendar: Camps", "camp"),
    "no-school": ("Jackson Hole Calendar: No-school days", "noschool"),
}

def esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

def fold(line):
    b = line.encode("utf-8")
    if len(b) <= 75:
        return [line]
    out, cur = [], b""
    for ch in line:
        cb = ch.encode("utf-8")
        limit = 75 if not out else 74
        if len(cur) + len(cb) > limit:
            out.append(cur.decode("utf-8"))
            cur = b""
        cur += cb
    out.append(cur.decode("utf-8"))
    return [out[0]] + [" " + x for x in out[1:]]

def d(s):
    return datetime.date.fromisoformat(s)

def short(s):
    x = d(s)
    return f"{x.strftime('%b')}. {x.day}"

def vevent(e, stamp):
    span = e["cat"] in ("camp", "noschool")
    title = ("Starts: " if e["cat"] == "club" and e.get("end") else "") + e["title"]
    if e["cat"] != "noschool":
        title += f" ({e['provider']})"
    det = []
    if e["cat"] == "club" and e.get("end"):
        det.append(f"Runs {short(e['start'])} through {short(e['end'])}.")
    for k in ("when",):
        if e.get(k): det.append(e[k])
    if e.get("ages"): det.append(e["ages"] + ".")
    if e.get("cost"): det.append("Cost: " + e["cost"] + ".")
    if e.get("note"): det.append(e["note"])
    if e.get("signup"): det.append("Sign-up: " + e["signup"] + ".")
    if e.get("yes"): det.append("This program takes One22 YES scholarships.")
    if e.get("aid"): det.append("This provider offers its own financial aid.")
    det.append("Details and sign-up: " + (e.get("signup_url") or e["url"]))
    det.append("From jacksonholecalendar.com/kids. Please confirm dates on the program's page.")
    L = ["BEGIN:VEVENT", f"UID:{e['id']}@{DOMAIN}", f"DTSTAMP:{stamp}"]
    if e.get("at"):
        hh, mm = map(int, e["at"].split(":"))
        st = datetime.datetime.combine(d(e["start"]), datetime.time(hh, mm))
        en = st + datetime.timedelta(minutes=30)
        L.append("DTSTART;TZID=America/Denver:" + st.strftime("%Y%m%dT%H%M%S"))
        L.append("DTEND;TZID=America/Denver:" + en.strftime("%Y%m%dT%H%M%S"))
    else:
        last = d(e["end"]) if (span and e.get("end")) else d(e["start"])
        L.append("DTSTART;VALUE=DATE:" + d(e["start"]).strftime("%Y%m%d"))
        L.append("DTEND;VALUE=DATE:" + (last + datetime.timedelta(days=1)).strftime("%Y%m%d"))
    L.append("SUMMARY:" + esc(title))
    L.append("DESCRIPTION:" + esc("\n".join(det)))
    if e.get("location"): L.append("LOCATION:" + esc(e["location"]))
    L.append("URL:" + e["url"])
    L.append("TRANSP:TRANSPARENT")
    L.append("END:VEVENT")
    return L

def vcal(name, events, stamp):
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//{DOMAIN}//Kids Programs//EN", "CALSCALE:GREGORIAN",
         "METHOD:PUBLISH", "X-WR-CALNAME:" + esc(name), "X-WR-TIMEZONE:America/Denver",
         "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"]
    if any(e.get("at") for e in events):
        L += VTZ
    for e in events:
        L += vevent(e, stamp)
    L.append("END:VCALENDAR")
    out = []
    for l in L:
        out += fold(l)
    return "\r\n".join(out) + "\r\n"

TOPICS = ["Academics", "Arts", "Financial aid", "Free", "Homeschool", "Music and dance", "School-day care",
          "Sports and outdoors", "STEM", "Test prep and college", "YES scholarship"]
GRADES = list(range(-1, 13))

def tslug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def gslug(g):
    return "any" if g is None else "pk" if g == -1 else "k" if g == 0 else str(g)

def gname(g):
    if g == -1: return "Pre-K"
    if g == 0: return "Kindergarten"
    return f"{g}{'st' if g == 1 else 'nd' if g == 2 else 'rd' if g == 3 else 'th'} grade"

def filtered(evs, g, t):
    """Match the page's Grade and Topic filters. No-school days have their own feed."""
    out = []
    for e in evs:
        if e["cat"] == "noschool": continue
        if kind(e) == "deadline": continue
        if g is not None and e.get("gmin") is not None and not (e["gmin"] <= g <= e["gmax"]): continue
        if t is not None and t not in e.get("tags", []): continue
        out.append(e)
    return out

def kind(e):
    """Sign-up dates split in two: the day sign-up opens, and every other sign-up date."""
    if e["cat"] != "registration": return e["cat"]
    return "opens" if e.get("reg") == "opens" else "deadline"

def validate(data):
    ids, errs = set(), []
    for e in data["events"]:
        if e["id"] in ids: errs.append("duplicate id " + e["id"])
        ids.add(e["id"])
        for k in ("cat", "title", "provider", "start", "url"):
            if not e.get(k): errs.append(f"{e['id']}: missing {k}")
        if e["cat"] not in ("registration", "club", "camp", "noschool"): errs.append(f"{e['id']}: bad cat")
        if e["cat"] == "registration" and e.get("reg") not in ("opens", "closes", "other"): errs.append(f"{e['id']}: registration needs reg = opens, closes or other")
        try:
            s = d(e["start"])
            if e.get("end") and d(e["end"]) < s: errs.append(f"{e['id']}: end before start")
        except ValueError as x:
            errs.append(f"{e['id']}: {x}")
        if not e["url"].startswith("https://"): errs.append(f"{e['id']}: url")
    if errs:
        sys.exit("DATA ERRORS:\n" + "\n".join(errs))

def main():
    data = json.loads((ROOT / "data" / "events.json").read_text(encoding="utf-8"))
    validate(data)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (KIDS / "feeds").mkdir(parents=True, exist_ok=True)
    (KIDS / "e").mkdir(parents=True, exist_ok=True)
    evs = sorted(data["events"], key=lambda e: (e["start"], e.get("at", "")))
    for slug, (name, cat) in FEEDS.items():
        sel = [e for e in evs if cat is None or kind(e) == cat]
        (KIDS / "feeds" / f"{slug}.ics").write_text(vcal(name, sel, stamp), encoding="utf-8", newline="")
    fdir = KIDS / "feeds" / "f"
    fdir.mkdir(parents=True, exist_ok=True)
    made = set()
    for g in [None] + GRADES:
        for t in [None] + TOPICS:
            if g is None and t is None: continue
            name = "JH Kids: " + ", ".join(x for x in (gname(g) if g is not None else "", t or "") if x)
            p = fdir / f"g{gslug(g)}-t{tslug(t) if t else 'any'}.ics"
            p.write_text(vcal(name, filtered(evs, g, t), stamp), encoding="utf-8", newline="")
            made.add(p.name)
    for p in fdir.glob("*.ics"):
        if p.name not in made: p.unlink()
    keep = set()
    for e in evs:
        p = KIDS / "e" / f"{e['id']}.ics"
        p.write_text(vcal("Jackson Hole Calendar", [e], stamp), encoding="utf-8", newline="")
        keep.add(p.name)
    for p in (KIDS / "e").glob("*.ics"):
        if p.name not in keep: p.unlink()
    (KIDS / "one22_logo.png").write_bytes((ROOT / "one22_logo.png").read_bytes())
    style = (ROOT / "style.css").read_text(encoding="utf-8")
    hero = (ROOT / "hero.svg").read_text(encoding="utf-8")
    sky = (ROOT / "sky.js").read_text(encoding="utf-8")
    scene = lambda n: (ROOT / f"scene_{n}.svg").read_text(encoding="utf-8")
    fill = lambda s, n: s.replace("__STYLE__", style).replace("__HERO__", hero.replace("__SCENE__", scene(n))).replace("__SKY__", sky)
    meta = seo.write_all(SITE, data, evs, style)
    if (ROOT / "og.png").exists(): (SITE / "og.png").write_bytes((ROOT / "og.png").read_bytes())
    html = fill((ROOT / "template.html").read_text(encoding="utf-8"), "kids")
    html = html.replace("__HEAD__", meta["kids_head"]).replace("__STATIC__", meta["static"]).replace("__LINKS__", meta["links"])
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    (KIDS / "index.html").write_text(html.replace("__DATA__", payload), encoding="utf-8")
    slim = [{k: e[k] for k in ("cat", "reg", "title", "provider", "start", "end") if k in e} for e in evs]
    home = fill((ROOT / "home_template.html").read_text(encoding="utf-8"), "home")
    home = home.replace("__HEAD__", meta["home_head"])
    (SITE / "index.html").write_text(home.replace("__DATA__", json.dumps(slim, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")), encoding="utf-8")
    (SITE / "CNAME").write_text(DOMAIN + "\n")
    print(f"built {len(evs)} events, {len(FEEDS)} feeds, {len(made)} filter feeds, {meta['pages']} search pages")

if __name__ == "__main__":
    main()
