
import gspread
from pathlib import Path

# Project configuration
CREDENTIALS_FILE = Path(__file__).parent / "credentials.json"

# Google Spreadsheet ID
SPREADSHEET_ID = "148K_4NT0T3FLdKJ8huEGkjq_jDBSHt6jsz1xcXtdHac"


def get_google_sheet_data():
    """Connect to Google Sheets and read business data."""

    try:
        # Authenticate using service account
        client = gspread.service_account(
            filename=str(CREDENTIALS_FILE)
        )

        # Open spreadsheet using its ID
        spreadsheet = client.open_by_key(SPREADSHEET_ID)

        # Open the first worksheet
        worksheet = spreadsheet.sheet1

        # Read all records as dictionaries
        records = worksheet.get_all_records()

        print("Google Sheets connected successfully!")
        print(f"Total records fetched: {len(records)}")

        return records

    except Exception as error:
        print(f"Google Sheets connection failed: {error}")
        return []


if __name__ == "__main__":
    data = get_google_sheet_data()

    for record in data:
        print(record)
