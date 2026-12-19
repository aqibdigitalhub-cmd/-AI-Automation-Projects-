
import requests
from bs4 import BeautifulSoup
import csv
import json
from pathlib import Path

# File locations
folder = Path(__file__).parent
baseline_file = folder / "previous_prices.json"
csv_file = folder / "books_data.csv"

# Website URL
url = "https://books.toscrape.com/"

# Paste your NEW private Make.com webhook URL here
MAKE_WEBHOOK_URL = "TEST"


def main():

    # Get website data
    response = requests.get(url, timeout=45)
    response.raise_for_status()
    response.encoding = response.apparent_encoding

    # Parse HTML
    soup = BeautifulSoup(response.text, "html.parser")

    # Find all books
    books = soup.find_all(
        "article", class_="product_pod"
    )

    current_prices = {}

    # Extract book titles and prices
    for book in books:

        title = book.h3.a.get("title")

        price_element = book.find(
            "p", class_="price_color"
        )

        if not title or price_element is None:
            continue

        price = price_element.get_text(strip=True)

        current_prices[title] = price

    # Check if books were found
    if not current_prices:
        print("No books found. Please check the website.")
        return

    # Save latest data to CSV
    with open(
        csv_file,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(["Book Title", "Price"])

        for title, price in current_prices.items():
            writer.writerow([title, price])

    print(f"Total books extracted: {len(current_prices)}")

    # Load previous prices
    first_check = not baseline_file.exists()

    if first_check:
        previous_prices = {}

    else:
        with open(
            baseline_file,
            "r",
            encoding="utf-8"
        ) as file:

            previous_prices = json.load(file)

        if not isinstance(previous_prices, dict):
            raise ValueError("Previous price data is invalid.")

    # First execution
    if first_check:

        previous_prices = current_prices.copy()

        print("First check: Previous price record created.")

    else:

        changes = []

        # Compare previous and current prices
        for title, new_price in current_prices.items():

            old_price = previous_prices.get(title)

            if old_price is not None and old_price != new_price:

                changes.append(
                    (title, old_price, new_price)
                )

        # Handle price changes
        if changes:

            print("\nPRICE CHANGES DETECTED!\n")

            for title, old, new in changes:

                print(f"{title}: {old} -> {new}")

                # Check webhook URL
                if MAKE_WEBHOOK_URL == "PASTE_NEW_MAKE_WEBHOOK_URL_HERE":
                    print("Webhook URL is not configured.")
                    print("Previous price record kept for retry.")
                    continue

                # Prepare webhook data
                payload = {
                    "book_title": title,
                    "old_price": old,
                    "new_price": new
                }

                # Send data to Make.com
                try:

                    webhook_response = requests.post(
                        MAKE_WEBHOOK_URL,
                        json=payload,
                        timeout=20
                    )

                    webhook_response.raise_for_status()

                    print("Webhook sent to Make successfully.")

                    # Update price only after successful delivery
                    previous_prices[title] = new

                except requests.exceptions.RequestException as error:

                    print("Webhook delivery failed:", error)
                    print("This price change will be retried.")

        else:

            print("No price changes detected.")

        # Add any newly discovered books
        for title, price in current_prices.items():

            if title not in previous_prices:
                previous_prices[title] = price

    # Save updated previous prices
    with open(
        baseline_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            previous_prices,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nTotal books monitored: {len(current_prices)}")
    print("Latest prices saved successfully.")
    print("Price monitoring completed.")


if __name__ == "__main__":

    try:
        main()

    except requests.exceptions.RequestException as error:
        print("Website request failed:", error)

    except (OSError, json.JSONDecodeError, ValueError) as error:
        print("File or data error:", error)
