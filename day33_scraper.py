import requests
from bs4 import BeautifulSoup
import csv

# Website URL
url = "https://books.toscrape.com/"

try:
    # Get website data
    response = requests.get(url, timeout=20)
    response.raise_for_status()

    response.encoding = "utf-8"

    # Parse HTML
    soup = BeautifulSoup(response.text, "html.parser")

    # Find all books
    books = soup.find_all("article", class_="product_pod")

    # Store extracted data
    book_data = []

    for book in books:

        title = book.h3.a.get("title")

        price = book.find(
            "p", class_="price_color"
        ).get_text(strip=True)

        book_data.append({
            "Book Title": title,
            "Price": price
        })

    # Save data to CSV
    with open(
        "books_data.csv",
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["Book Title", "Price"]
        )

        writer.writeheader()
        writer.writerows(book_data)

    print(f"Total books extracted: {len(book_data)}")
    print("Data successfully saved to books_data.csv")

except requests.exceptions.RequestException as error:
    print("Website request failed:", error)

except OSError as error:
    print("File saving failed:", error)