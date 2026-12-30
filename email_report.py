
import os
import ssl
import smtplib

from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv


# Load environment variables
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)


def send_email_report(report_file):
    """
    Send HTML business report through Gmail SMTP.
    """

    gmail_address = os.getenv("GMAIL_ADDRESS")
    app_password = os.getenv("GMAIL_APP_PASSWORD")
    recipient = os.getenv("REPORT_RECIPIENT")

    # Check email configuration
    if not gmail_address or not app_password or not recipient:
        raise RuntimeError(
            "Gmail configuration missing. Check your .env file."
        )

    # Check HTML report file
    report_path = Path(report_file)

    if not report_path.is_file():
        raise FileNotFoundError(
            f"HTML report not found: {report_path}"
        )

    # Read HTML report
    html_content = report_path.read_text(encoding="utf-8")

    # Create email
    message = EmailMessage()

    message["From"] = gmail_address
    message["To"] = recipient
    message["Subject"] = "Daily Business Performance Report"

    message.set_content(
        "Hello,\n\n"
        "Please find attached the latest Daily Business Report.\n\n"
        "Regards,\n"
        "AR Automation and Solutions"
    )

    # Attach HTML report
    message.add_attachment(
        html_content,
        subtype="html",
        filename=report_path.name
    )

    try:
        # Connect securely to Gmail SMTP
        context = ssl.create_default_context()

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465,
            context=context
        ) as server:

            server.login(gmail_address, app_password)

            server.send_message(message)

        print("Email sent successfully!")
        print(f"Recipient: {recipient}")
        print(f"Attachment: {report_path.name}")

        return True

    except Exception as error:
        print("Email sending failed!")
        print(f"Error type: {type(error).__name__}")
        print(f"Error details: {error}")

        return False


# Independent email test
if __name__ == "__main__":

    reports_dir = Path(__file__).parent / "reports"

    report_file = reports_dir / "daily_business_report.html"

    send_email_report(report_file)
