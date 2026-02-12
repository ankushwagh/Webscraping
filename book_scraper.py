import requests
from bs4 import BeautifulSoup
import csv
from typing import List, Dict

BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}
RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

def fetch_page(url: str) -> str:
    """
    Fetch webpage content.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Failed to fetch {url} : {e}")
        return ""


def parse_books(html: str) -> List[Dict]:
    """
    Parse HTML and extract book data.
    """
    soup = BeautifulSoup(html, "html.parser")
    books = []

    book_elements = soup.select("article.product_pod")

    for book in book_elements:
        try:
            title = book.h3.a.get("title", "").strip()
            price = book.select_one(".price_color")
            price = price.text.replace('Â£',"").strip() if price else ""

            availability_tag = book.select_one(".availability")
            availability = availability_tag.text.strip() if availability_tag else ""

            # Rating
            rating_tag = book.select_one("p.star-rating")
            rating_classes = rating_tag.get("class", []) if rating_tag else []
            rating_word = rating_classes[1] if len(rating_classes) > 1 else None
            rating = RATING_MAP.get(rating_word, 0)

            books.append({
                "Title": title,
                "Price": price,
                "Availability": availability,
                "Rating": rating
            })
        except Exception as e:
            print(f"[WARNING] Failed to parse a book item: {e}")

    return books


def save_to_csv(data: List[Dict], filename: str):
    """
    Save scraped data to CSV file.
    """
    try:
        with open(filename, mode="w", newline="", encoding="utf-8") as f:
            fieldnames = ["Title", "Price", "Availability", "Rating"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerows(data)

        print(f"[SUCCESS] Data saved to {filename}")
    except Exception as e:
        print(f"[ERROR] Failed to save CSV: {e}")


def scrape_multiple_pages(pages: int = 5) -> List[Dict]:
    """
    Scrape multiple pages (first 5 pages).
    """
    all_books = []

    for page in range(1, pages + 1):
        url = BASE_URL.format(page)
        print(f"[INFO] Scraping page {page}: {url}")

        html = fetch_page(url)
        if not html:
            print(f"[WARNING] Skipping page {page}")
            continue

        books = parse_books(html)
        print(f"[INFO] Found {len(books)} books on page {page}")
        all_books.extend(books)

    return all_books


def main():
    print("[INFO] Starting scraper for first 5 pages...")

    all_books = scrape_multiple_pages(pages=5)
    save_to_csv(all_books, "books.csv")

    print(f"[INFO] Total books scraped from 5 pages: {len(all_books)}")


if __name__ == "__main__":
    main()
