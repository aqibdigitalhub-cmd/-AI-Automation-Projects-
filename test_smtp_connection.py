import os
import csv
import smtplib
from pathlib import Path
from dotenv import load_dotenv
from email.message import EmailMessage

# Load Gmail credentials
folder = Path(__file__).parent
load_dotenv(folder / ".env")

email_address = os.getenv("EMAIL_ADDRESS")
email_password = os.getenv("EMAIL_PASSWORD")

if not email_address or not email_password:
    raise ValueError("Gmail credentials not found!")

# Read clients from CSV
csv_path = folder / "clients.csv"

with open(csv_path, "r", newline="") as file:
    reader = csv.DictReader(file)
    clients = list(reader)

print(f"Total clients found: {len(clients)}")

# Connect using SSL on port 465
with smtplib.SMTP_SSL(
    "smtp.gmail.com", 465, timeout=20
) as server:

    server.login(email_address, email_password)

    print("Gmail login successful!")

    for client in clients:

        message = EmailMessage()
        message["Subject"] = "Python Automation Test"
        message["From"] = email_address
        message["To"] = client["email"]

        message.set_content(
            f"Hello {client['name']},\n\n"
            "This email was sent automatically using Python."
        )

        server.send_message(message)

        print(
            f"Email sent successfully to {client['name']}"
        )

print("All emails have been processed!")