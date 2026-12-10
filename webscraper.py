
import requests
from bs4 import BeautifulSoup
import json
import time
from urllib.parse import urljoin

# Website settings
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StudentWebScraper/1.0)"
}

# Fetch webpage
def get_page(url):
    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=15
        )
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")

    except requests.exceptions.RequestException as error:
        print("Error fetching webpage:", error)
        return None


# Scrape quotes
def scrape_quotes(url):
    quotes_data = []
    current_url = url
    page_count = 0

    while current_url and page_count < 5:
        print("Scraping:", current_url)

        soup = get_page(current_url)

        if soup is None:
            break

        quotes = soup.find_all("div", class_="quote")

        for quote in quotes:
            text = quote.find("span", class_="text")
            author = quote.find("small", class_="author")
            tags = quote.find_all("a", class_="tag")

            if text and author:
                quotes_data.append({
                    "quote": text.get_text(strip=True),
                    "author": author.get_text(strip=True),
                    "tags": [
                        tag.get_text(strip=True)
                        for tag in tags
                    ],
                    "source": current_url
                })

        # Find next page
        next_page = soup.find("li", class_="next")

        if next_page and next_page.find("a"):
            next_url = next_page.find("a")["href"]
            current_url = urljoin(current_url, next_url)
        else:
            current_url = None

        page_count += 1

        if current_url:
            time.sleep(2)

    return quotes_data


# Scrape headlines
def scrape_headlines(url):
    soup = get_page(url)

    if soup is None:
        return []

    headlines_data = []

    # Extract heading tags
    for heading in soup.find_all(["h1", "h2", "h3"]):
        headline = heading.get_text(" ", strip=True)

        if headline:
            headlines_data.append({
                "headline": headline,
                "tag": heading.name,
                "source": url
            })

    return headlines_data


# Save data in JSON format
def save_json(data, filename):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("JSON file saved:", filename)


# Save data in TXT format
def save_text(data, filename, mode):
    with open(filename, "w", encoding="utf-8") as file:

        for item in data:
            if mode == "quotes":
                file.write(item["quote"] + "\n")
                file.write("Author: " + item["author"] + "\n")
                file.write("Tags: " + ", ".join(item["tags"]) + "\n")
            else:
                file.write(item["headline"] + "\n")

            file.write("-" * 50 + "\n")

    print("Text file saved:", filename)


# Main program
def main():

    print("=" * 45)
    print("   WEB SCRAPER FOR HEADLINES & QUOTES")
    print("=" * 45)

    print("\n1. Scrape Quotes")
    print("2. Scrape Headlines")

    choice = input("\nEnter your choice (1/2): ")

    if choice == "1":
        url = "https://quotes.toscrape.com/"
        mode = "quotes"

        print("\nScraping quotes...")

        data = scrape_quotes(url)

    elif choice == "2":
        url = input("\nEnter a public webpage URL: ").strip()

        if not url.startswith(("http://", "https://")):
            print("Please enter a valid HTTP/HTTPS URL.")
            return

        mode = "headlines"

        print("\nScraping headlines...")

        data = scrape_headlines(url)

    else:
        print("Invalid choice!")
        return

    # Display results
    print("\nTotal records found:", len(data))

    if not data:
        print("No data found. Check the website or its HTML structure.")
        return

    print("\nScraped Results:\n")

    for index, item in enumerate(data, start=1):
        if mode == "quotes":
            print(index, item["quote"])
            print("Author:", item["author"])
        else:
            print(index, item["headline"])

        print("-" * 40)

    # Save results
    save_json(data, mode + ".json")
    save_text(data, mode + ".txt", mode)

    print("\nScraping completed successfully!")


if __name__ == "__main__":
    main()
