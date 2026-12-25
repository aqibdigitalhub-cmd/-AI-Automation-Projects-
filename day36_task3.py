import pandas as pd
import random

# Make results reproducible
random.seed(42)

# Fake client names
clients = [
    "Client 01", "Client 02", "Client 03",
    "Client 04", "Client 05", "Client 06",
    "Client 07", "Client 08", "Client 09",
    "Client 10"
]

services = [
    "AI Chatbot",
    "Workflow Automation",
    "Lead Generation",
    "Data Automation"
]

records = []

for i in range(50):

    record = {
        "Client": random.choice(clients),
        "Service": random.choice(services),
        "Date": pd.Timestamp("2026-01-01")
                + pd.Timedelta(days=random.randint(0, 364)),
        "Revenue": random.randint(100, 1500)
    }

    records.append(record)

# Create DataFrame
df = pd.DataFrame(records)

# Save CSV file
df.to_csv("client_records.csv", index=False)

print("50 Client Records Created Successfully!")

print(df.head(10))

print("\nTotal Records:", len(df))

# Read client records

df = pd.read_csv("client_records.csv")

# Convert Date column into datetime
df["Date"] = pd.to_datetime(df["Date"])

print("\nClient Data Loaded Successfully!")

total_revenue = df["Revenue"].sum()

print("\nTotal Business Revenue:")
print(total_revenue)

top_clients = (
    df.groupby("Client")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
)

print("\nTop 5 Clients by Revenue:")
print(top_clients)

df["Month"] = df["Date"].dt.to_period("M")

monthly_summary = (
    df.groupby("Month")["Revenue"]
    .sum()
)

print("\nMonthly Revenue Summary:")
print(monthly_summary)

# Export Pandas data to CSV for Google Sheets
df.to_csv("business_report.csv", index=False, encoding="utf-8-sig")

print("Business report CSV file created successfully!")