from google_sheets import get_google_sheet_data
from data_analysis import analyze_business_data
from ai_insights import generate_ai_insights
from html_report import generate_html_report
from email_report import send_email_report


def main():
    print("\n========== DAILY BUSINESS REPORT AUTOMATION ==========")

    # Step 1: Fetch Google Sheets data
    print("\nStep 1: Fetching Google Sheets data...")

    records = get_google_sheet_data()

    if not records:
        print("ERROR: No business data found. Workflow stopped.")
        return

    print(f"Successfully fetched {len(records)} records.")

    # Step 2: Analyze business data
    print("\nStep 2: Analyzing business data...")

    analysis = analyze_business_data(records)

    if not analysis:
        print("ERROR: Data analysis failed. Workflow stopped.")
        return

    print("Business data analysis completed.")

    # Step 3: Generate AI insights
    print("\nStep 3: Generating AI insights...")

    insights = generate_ai_insights(analysis, records)

    if not insights:
        print("ERROR: AI insights generation failed. Workflow stopped.")
        return

    print("AI insights generated successfully.")

    # Step 4: Generate HTML report
    print("\nStep 4: Generating HTML report...")

    report_path = generate_html_report(analysis, insights)

    if not report_path:
        print("ERROR: HTML report generation failed.")
        return

    print(f"HTML report created: {report_path}")

    # Step 5: Send report by email
    print("\nStep 5: Sending report by email...")

    email_sent = send_email_report(report_path)

    if email_sent:
        print("\nSUCCESS: Daily Business Report workflow completed!")
    else:
        print("\nERROR: Report was generated, but email delivery failed.")

    print("\n=======================================================")


if __name__ == "__main__":
    main()