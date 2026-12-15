import time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "https://books.toscrape.com/catalogue/page-{}.html"
HEADERS = {"User-Agent": "EducationalCodeAlphaScraper/1.0 (student project)"}

def scrape_page(page, session):
    url = BASE.format(page)
    response = session.get(url, headers=HEADERS, timeout=25)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    records = []
    for card in soup.select("article.product_pod"):
        title = card.select_one("h3 a")
        price = card.select_one(".price_color")
        stock = card.select_one(".availability")
        rating = card.select_one("p.star-rating")
        records.append({
            "title": title.get("title", "").strip() if title else "",
            "price_text": price.get_text(strip=True) if price else "",
            "availability": stock.get_text(" ", strip=True) if stock else "",
            "rating": rating.get("class", ["", ""])[1] if rating and len(rating.get("class", [])) > 1 else "",
            "product_url": urljoin(url, title.get("href", "")) if title else "",
            "source_page": page,
        })
    return records

def main():
    all_records=[]
    with requests.Session() as session:
        for page in range(1, 6):
            try:
                rows=scrape_page(page, session)
                all_records.extend(rows)
                print(f"Page {page}: {len(rows)} records")
            except requests.RequestException as exc:
                print(f"Page {page} failed: {exc}")
    if not all_records:
        raise SystemExit("No records downloaded. Check internet access and retry.")
    df=pd.DataFrame(all_records).drop_duplicates(subset=["product_url"])
    df.to_csv("scraped_books.csv", index=False)
    print(f"Saved {len(df)} records to scraped_books.csv")

if __name__ == "__main__":
    main()
