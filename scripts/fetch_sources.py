"""Step 3: download each official page and save its main content as sections."""

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup

SOURCES_FILE = Path("data/sources/sources.json")
OUTPUT_DIR = Path("data/sources/pages")
HEADERS = {"User-Agent": "TenQue/0.1 (learning project)"}


def extract_sections(soup):
    """Return a list of {heading, text} sections from the page."""
    sections = []

    # Most RTB pages split their content into several <article> tags.
    for article in soup.find_all("article"):
        heading_tag = article.find(["h1", "h2", "h3"])
        heading = heading_tag.get_text(strip=True) if heading_tag else ""
        text = article.get_text(separator="\n", strip=True)
        if text:
            sections.append({"heading": heading, "text": text})

    # Fallback: if a page has no <article> tags, take the whole <main>.
    if not sections:
        main = soup.find("main")
        if main:
            sections.append({"heading": "", "text": main.get_text(separator="\n", strip=True)})

    return sections


def fetch_one(source):
    """Download one page, extract its sections and save them as JSON."""
    response = requests.get(source["url"], timeout=20, headers=HEADERS)
    response.raise_for_status()  # stop with an error if the page failed (e.g. 404)

    soup = BeautifulSoup(response.text, "html.parser")
    page = {
        "id": source["id"],
        "url": source["url"],
        "final_url": response.url,  # where we ended up after any redirect
        "title": soup.title.get_text(strip=True) if soup.title else "",
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sections": extract_sections(soup),
    }

    out_file = OUTPUT_DIR / f"{source['id']}.json"
    out_file.write_text(json.dumps(page, indent=2, ensure_ascii=False))
    return page


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sources = json.loads(SOURCES_FILE.read_text())

    for source in sources:
        try:
            page = fetch_one(source)
            chars = sum(len(s["text"]) for s in page["sections"])
            print(f"OK    {source['id']}: {len(page['sections'])} sections, {chars} characters")
        except Exception as error:
            print(f"FAIL  {source['id']}: {error}")
        time.sleep(1)  # be polite: wait 1 second between requests


if __name__ == "__main__":
    main()
