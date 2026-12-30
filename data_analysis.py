
def analyze_business_data(records):
    """
    Analyze business data received from Google Sheets.
    """

    if not records:
        print("No business data available!")
        return {}

    try:
        total_revenue = sum(
            float(row["Revenue"]) for row in records
        )

        total_orders = sum(
            int(row["Orders"]) for row in records
        )

        total_expenses = sum(
            float(row["Expenses"]) for row in records
        )

        total_leads = sum(
            int(row["Leads"]) for row in records
        )

        net_profit = total_revenue - total_expenses

        average_revenue_per_order = (
            total_revenue / total_orders
            if total_orders > 0 else 0
        )

        average_daily_revenue = (
            total_revenue / len(records)
        )

        # Compare latest day with previous day
        daily_comparison = {}

        if len(records) >= 2:
            latest = records[-1]
            previous = records[-2]

            for metric in ["Revenue", "Orders", "Expenses", "Leads"]:
                old_value = float(previous[metric])
                new_value = float(latest[metric])

                change = new_value - old_value

                percentage = (
                    (change / old_value) * 100
                    if old_value != 0 else None
                )

                daily_comparison[metric] = {
                    "previous": old_value,
                    "latest": new_value,
                    "change": change,
                    "percentage_change": percentage
                }

        analysis = {
            "total_revenue": total_revenue,
            "total_orders": total_orders,
            "total_expenses": total_expenses,
            "total_leads": total_leads,
            "net_profit": net_profit,
            "average_revenue_per_order": average_revenue_per_order,
            "average_daily_revenue": average_daily_revenue,
            "daily_comparison": daily_comparison
        }

        return analysis

    except (ValueError, TypeError, KeyError) as error:
        print(f"Data analysis error: {error}")
        return {}


def display_analysis(analysis):
    """Display business analysis in the terminal."""

    if not analysis:
        print("Analysis could not be generated.")
        return

    print("\n========== BUSINESS ANALYSIS ==========")

    print(f"Total Revenue: {analysis['total_revenue']:.2f}")
    print(f"Total Orders: {analysis['total_orders']}")
    print(f"Total Expenses: {analysis['total_expenses']:.2f}")
    print(f"Total Leads: {analysis['total_leads']}")
    print(f"Net Profit: {analysis['net_profit']:.2f}")

    print(
        f"Average Revenue per Order: "
        f"{analysis['average_revenue_per_order']:.2f}"
    )

    print(
        f"Average Daily Revenue: "
        f"{analysis['average_daily_revenue']:.2f}"
    )

    print("\n--- Daily Performance Comparison ---")

    for metric, values in analysis["daily_comparison"].items():
        print(
            f"{metric}: {values['previous']} -> "
            f"{values['latest']}"
        )

        if values["percentage_change"] is not None:
            print(
                f"Change: {values['percentage_change']:.2f}%"
            )

    print("======================================")

if __name__ == "__main__":

    from google_sheets import get_google_sheet_data

    # Fetch data from Google Sheets
    records = get_google_sheet_data()

    # Analyze business data
    analysis = analyze_business_data(records)

    # Display results
    display_analysis(analysis)
