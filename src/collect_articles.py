"""Week 1, Step 3: collect help-centre articles we are allowed to reuse.

Sources
  1. NHS website, services pages   - Open Government Licence v3.0
  2. MedlinePlus, medical tests    - public domain (US National Library of Medicine)

Run a small trial first, then the full collection:
    python src/collect_articles.py --limit 5
    python src/collect_articles.py

Output: data/raw/articles_raw.csv and data/raw/skipped_pages.csv
Downloaded pages are kept in data/raw/html, so a second run does not download them again.
"""
import argparse
import hashlib
import re
import time
from collections import deque
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
HTML = RAW / "html"

# Say honestly who is asking. Do not pretend to be a browser.
HEADERS = {"User-Agent": "hospital-support-rag student project (github.com/akshaykale3-ai)"}
DELAY_SECONDS = 1.5  # wait between downloads so we do not load the websites

# The sections our 20 questions need come first, so they are never cut off by the target.
NHS_START = [
    "https://www.nhs.uk/nhs-services/gps/",
    "https://www.nhs.uk/nhs-services/hospitals/",
    "https://www.nhs.uk/nhs-services/hospitals/going-into-hospital/",
    "https://www.nhs.uk/nhs-services/urgent-and-emergency-care-services/",
    "https://www.nhs.uk/nhs-services/visiting-or-moving-to-england/",
    "https://www.nhs.uk/nhs-services/",
    "https://www.nhs.uk/using-the-nhs/about-the-nhs/",
    "https://www.nhs.uk/tests-and-treatments/nhs-health-check/",
]
# Only pages under these addresses are followed.
NHS_ALLOWED = (
    "https://www.nhs.uk/nhs-services/",
    "https://www.nhs.uk/using-the-nhs/",
    "https://www.nhs.uk/tests-and-treatments/nhs-health-check/",
)
MEDLINE_INDEX = "https://medlineplus.gov/lab-tests/"

NHS_LICENCE = "Open Government Licence v3.0"
MEDLINE_LICENCE = "Public domain (MedlinePlus, National Library of Medicine)"

# Tests that usually appear in a hospital health checkup are collected first.
CHECKUP_WORDS = (
    "how-to", "what-you-need", "fasting", "blood-glucose", "a1c", "cholesterol", "triglycerides",
    "blood-count", "metabolic-panel", "liver-function", "creatinine", "bun-", "urinalysis",
    "thyroid", "tsh", "vitamin", "iron", "calcium", "uric-acid", "electrocardiogram",
    "echocardiogra", "stress-test", "bone-density", "mammogra", "pap", "psa", "blood-pressure",
)

# Everything after one of these headings is links or references, not article text.
STOP_HEADINGS = (
    "references", "related medical tests", "related health topics", "related services",
    "related information", "more in ",
)
REVIEWED = re.compile(r"Page last reviewed:\s*(\d{1,2} \w+ \d{4})")

session = requests.Session()
session.headers.update(HEADERS)
robots = {}


def allowed_by_robots(url):
    """Read the website's robots.txt once, then ask it about each address."""
    host = urlparse(url).netloc
    if host not in robots:
        response = session.get(f"https://{host}/robots.txt", timeout=30)
        response.raise_for_status()
        rules = RobotFileParser()
        rules.parse(response.text.splitlines())
        robots[host] = rules
    return robots[host].can_fetch(HEADERS["User-Agent"], url)


def download(url):
    """Return (final_url, html). Uses the saved copy when there is one."""
    HTML.mkdir(parents=True, exist_ok=True)
    saved = HTML / (hashlib.md5(url.encode()).hexdigest() + ".html")
    if saved.exists():
        final_url, html = saved.read_text(encoding="utf-8").split("\n", 1)
        return final_url, html
    if not allowed_by_robots(url):
        raise PermissionError("robots.txt does not allow this page")
    time.sleep(DELAY_SECONDS)
    response = session.get(url, timeout=30)
    response.raise_for_status()
    html = response.content.decode("utf-8", errors="replace")
    saved.write_text(response.url + "\n" + html, encoding="utf-8")
    return response.url, html


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


def main_part(soup):
    """The article area of the page, without menus, buttons and side boxes."""
    part = soup.select_one("main, [role=main]") or soup.select_one("article") or soup.body
    for tag in part.select("nav, aside, script, style, noscript, form, button, svg, figure, footer"):
        tag.decompose()
    return part


def read_article(html):
    """Return title, text, last reviewed date and whether the page is only a menu of links."""
    soup = BeautifulSoup(html, "html.parser")
    part = main_part(soup)
    heading = part.find("h1") or soup.find("h1")
    title = tidy(heading.get_text(" ")) if heading else ""
    reviewed = REVIEWED.search(tidy(part.get_text(" ")))

    # Put a space around each block, so words do not join together.
    for tag in part.find_all("br"):
        tag.replace_with(" ")
    for tag in part.find_all(["p", "li", "ul", "ol", "div", "td", "th"]):
        tag.insert(0, " ")
        tag.append(" ")

    # Headings that are links are cards that lead to other pages.
    link_headings = sum(1 for h in part.find_all(["h2", "h3"]) if h.find("a") or h.find_parent("a"))
    lines, link_lines = [], 0
    for tag in part.find_all(["h2", "h3", "h4", "summary", "p", "li", "tr"]):
        if tag.find_parent(["li", "tr", "summary"]):
            continue  # already included in the parent
        text = tidy(tag.get_text(""))
        if not text:
            continue
        if tag.name in ("h2", "h3", "h4", "summary"):
            if text.lower().startswith(STOP_HEADINGS):
                break
            lines.append(("## " if tag.name == "h2" else "### ") + text)
        elif tag.name == "tr":
            lines.append(" | ".join(tidy(c.get_text(" ")) for c in tag.find_all(["td", "th"])))
        elif tag.name == "li":
            lines.append("- " + text)
        else:
            lines.append(text)
        link = tag.find("a")
        if link and tidy(link.get_text(" ")) == text:
            link_lines += 1  # the whole line is only a link
    is_menu = not lines or link_headings >= 3 or link_lines / len(lines) >= 0.5
    return title, "\n".join(lines), reviewed.group(1) if reviewed else "", is_menu


def links_in(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    for a in main_part(soup).find_all("a", href=True):
        yield urljoin(base_url, a["href"]).split("#")[0].split("?")[0]


def category_for(url):
    """Match a page to one of the five chatbot categories, using its address."""
    if "medlineplus.gov" in url or "nhs-health-check" in url:
        return "Health checkups"
    if "urgent-and-emergency" in url:
        return "Emergency"
    if "visiting-or-moving-to-england" in url:
        return "International patients"
    if any(w in url for w in ("/gps/", "book-an-appointment", "referral", "waiting-times", "/dentists/")):
        return "Appointments"
    return "General"


def section_for(url):
    """Site section taken from the address, e.g. 'hospitals > going into hospital'."""
    parts = [p for p in urlparse(url).path.split("/") if p]
    return " > ".join(p.replace("-", " ") for p in parts[1:-1]) or parts[0].replace("-", " ")


def add_page(url, source, licence, rows, skipped):
    """Download one page and store it. Returns (final_url, html) or None."""
    try:
        final_url, html = download(url)
    except Exception as error:
        skipped.append({"url": url, "reason": str(error)[:150]})
        print("  skipped:", url, "-", str(error)[:80])
        return None
    if any(row["source_url"] == final_url for row in rows):
        return final_url, html
    title, text, reviewed, is_menu = read_article(html)
    if is_menu:
        # A page that is only a list of links has no answer in it.
        skipped.append({"url": final_url, "reason": "menu page, mostly links"})
    else:
        rows.append({
            "title": title, "category": category_for(final_url), "section": section_for(final_url),
            "text": text, "source_url": final_url, "source": source, "licence": licence,
            "last_reviewed": reviewed, "collected_date": date.today().isoformat(),
        })
        print(f"{len(rows):4d}  {title[:70]}")
    return final_url, html


def collect_nhs(limit):
    rows, skipped, queue, seen = [], [], deque(NHS_START), set(NHS_START)
    while queue and len(rows) < limit:
        page = add_page(queue.popleft(), "NHS website", NHS_LICENCE, rows, skipped)
        if page is None or not page[0].startswith(NHS_ALLOWED):
            continue
        for link in links_in(page[1], page[0]):
            link = link.rstrip("/") + "/"
            if link.startswith(NHS_ALLOWED) and link not in seen:
                seen.add(link)
                queue.append(link)
    # A redirect can lead outside the allowed addresses. Drop those pages.
    rows = [r for r in rows if r["source_url"].startswith(NHS_ALLOWED)]
    return rows, skipped


def choose_tests(urls, how_many):
    """Checkup tests first, then an even spread of the other tests."""
    first = [u for u in urls if any(w in u for w in CHECKUP_WORDS)]
    rest = [u for u in urls if u not in first]
    missing = max(0, how_many - len(first))
    step = max(1, len(rest) // missing) if missing else 1
    return (first + rest[::step])[:how_many]


def collect_medlineplus(how_many):
    rows, skipped = [], []
    final_url, html = download(MEDLINE_INDEX)
    urls = sorted({u for u in links_in(html, final_url)
                   if re.fullmatch(r"https://medlineplus\.gov/lab-tests/[^/]+/", u)})
    print(f"MedlinePlus lists {len(urls)} tests, collecting {min(how_many, len(urls))}")
    for url in choose_tests(urls, how_many):
        add_page(url, "MedlinePlus", MEDLINE_LICENCE, rows, skipped)
    return rows, skipped


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=150, help="total articles wanted")
    parser.add_argument("--limit", type=int, help="trial run: this many from each source")
    args = parser.parse_args()

    nhs_rows, nhs_skipped = collect_nhs(args.limit or args.target)
    tests_wanted = args.limit or max(50, args.target - len(nhs_rows))
    med_rows, med_skipped = collect_medlineplus(tests_wanted)

    RAW.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(nhs_rows + med_rows)
    table.to_csv(RAW / "articles_raw.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(nhs_skipped + med_skipped, columns=["url", "reason"]).to_csv(
        RAW / "skipped_pages.csv", index=False, encoding="utf-8-sig")
    print(f"\nSaved {len(table)} articles: {len(nhs_rows)} NHS, {len(med_rows)} MedlinePlus")


if __name__ == "__main__":
    main()
