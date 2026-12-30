"""Step 3, part 1: look at one official page before writing the full downloader."""

import requests
from bs4 import BeautifulSoup

URL = "https://www.rtb.ie/renting/rights-responsibilities/security-deposits/"

# 1. Download the page, like a browser does.
response = requests.get(URL, timeout=20, headers={"User-Agent": "TenQue/0.1 (learning project)"})
print("Status code:", response.status_code)  # 200 means OK

# 2. Turn the raw HTML into something we can search.
soup = BeautifulSoup(response.text, "html.parser")
print("Page title:", soup.title.get_text(strip=True))

# 3. Look for the tags that usually hold the main text.
for tag in ["main", "article"]:
    found = soup.find(tag)
    print(f"<{tag}> found:", found is not None)

# 4. Look ONLY inside <article>, so menus and footers are skipped.
article = soup.find("article")

print("\n--- First headings (inside <article>) ---")
for h in article.find_all(["h1", "h2", "h3"])[:8]:
    print("-", h.get_text(strip=True))

print("\n--- First paragraphs (inside <article>) ---")
for p in article.find_all("p")[:5]:
    print("-", p.get_text(strip=True)[:150])

# 5. How much text is in the article in total?
text = article.get_text(separator="\n", strip=True)
print("\nTotal characters in <article>:", len(text))

# 6. Is all the content in ONE <article>, or split across several?
articles = soup.find_all("article")
print("\nNumber of <article> tags:", len(articles))
for i, a in enumerate(articles, 1):
    first_heading = a.find(["h1", "h2", "h3"])
    title = first_heading.get_text(strip=True) if first_heading else "(no heading)"
    print(f"  article {i}: {len(a.get_text(strip=True))} characters, heading: {title}")

main_text = soup.find("main").get_text(separator="\n", strip=True)
print("Total characters in <main>:", len(main_text))
