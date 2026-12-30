
import html
import re
from pathlib import Path


def _format_number(value):
    """Format a numeric value without assuming a currency."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "N/A"

    if number.is_integer():
        return f"{number:,.0f}"
    return f"{number:,.2f}"


def _format_change(value):
    if value is None:
        return "N/A"

    try:
        number = float(value)
    except (TypeError, ValueError):
        return "N/A"

    sign = "+" if number > 0 else ""
    return f"{sign}{number:,.2f}"


def _format_percentage(value):
    if value is None:
        return "N/A"

    try:
        number = float(value)
    except (TypeError, ValueError):
        return "N/A"

    sign = "+" if number > 0 else ""
    return f"{sign}{number:.2f}%"


def _inline_markdown(text):
    """Convert basic Markdown formatting into safe HTML."""
    text = html.escape(str(text), quote=True)

    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"__(.+?)__", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"(?<!_)_([^_\n]+)_(?!_)", r"<em>\1</em>", text)

    return text


def _markdown_to_html(markdown_text):
    """Format common AI-generated Markdown content."""

    if markdown_text is None:
        return "<p>No AI insights were provided.</p>"

    lines = (
        str(markdown_text)
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .split("\n")
    )

    output = []
    paragraph = []
    list_type = None

    def close_paragraph():
        if paragraph:
            output.append(f"<p>{' '.join(paragraph)}</p>")
            paragraph.clear()

    def close_list():
        nonlocal list_type

        if list_type:
            output.append(f"</{list_type}>")
            list_type = None

    for raw_line in lines:
        line = raw_line.strip()

        if not line:
            close_paragraph()
            close_list()
            continue

        heading = re.match(r"^(#{1,3})\s+(.+)$", line)
        bullet = re.match(r"^[-*]\s+(.+)$", line)
        numbered = re.match(r"^\d+[.)]\s+(.+)$", line)

        if heading:
            close_paragraph()
            close_list()

            level = min(len(heading.group(1)) + 2, 5)

            output.append(
                f"<h{level}>"
                f"{_inline_markdown(heading.group(2))}"
                f"</h{level}>"
            )

        elif bullet or numbered:
            close_paragraph()

            wanted_type = "ul" if bullet else "ol"

            if list_type != wanted_type:
                close_list()
                output.append(f"<{wanted_type}>")
                list_type = wanted_type

            item = bullet.group(1) if bullet else numbered.group(1)

            output.append(
                f"<li>{_inline_markdown(item)}</li>"
            )

        else:
            close_list()
            paragraph.append(_inline_markdown(line))

    close_paragraph()
    close_list()

    return "\n".join(output) if output else (
        "<p>No AI insights were provided.</p>"
    )


def _comparison_rows(daily_comparison):
    """Generate Daily Performance Comparison table rows."""

    if not isinstance(daily_comparison, dict) or not daily_comparison:
        return (
            '<tr><td colspan="5" class="empty-state">'
            "Not enough daily records to compare performance."
            "</td></tr>"
        )

    rows = []

    for metric, values in daily_comparison.items():

        if not isinstance(values, dict):
            continue

        previous = _format_number(values.get("previous"))
        latest = _format_number(values.get("latest"))
        change = _format_change(values.get("change"))

        percentage = _format_percentage(
            values.get("percentage_change")
        )

        try:
            pct_value = float(values.get("percentage_change"))
        except (TypeError, ValueError):
            pct_value = None

        if pct_value is None:
            status_class = "neutral"
        elif pct_value > 0:
            status_class = "positive"
        elif pct_value < 0:
            status_class = "negative"
        else:
            status_class = "neutral"

        rows.append(
            "<tr>"
            f"<td>{html.escape(str(metric).replace('_', ' ').title())}</td>"
            f"<td>{previous}</td>"
            f"<td>{latest}</td>"
            f"<td>{change}</td>"
            f'<td><span class="change {status_class}">'
            f"{percentage}</span></td>"
            "</tr>"
        )

    if not rows:
        return (
            '<tr><td colspan="5" class="empty-state">'
            "No comparison values are available."
            "</td></tr>"
        )

    return "\n".join(rows)


def generate_html_report(analysis, ai_insights):
    """
    Generate the Daily Business Report HTML file.

    Compatible with:
        analyze_business_data(records)
        generate_ai_insights(analysis, records)

    Returns:
        str: Generated HTML report file path.
    """

    if not isinstance(analysis, dict) or not analysis:
        raise ValueError(
            "A valid, non-empty analysis dictionary is required."
        )

    required_keys = [
        "total_revenue",
        "total_orders",
        "total_expenses",
        "net_profit",
        "average_revenue_per_order",
        "average_daily_revenue",
    ]

    missing_keys = [
        key for key in required_keys if key not in analysis
    ]

    if missing_keys:
        raise KeyError(
            "Analysis is missing required key(s): "
            + ", ".join(missing_keys)
        )

    from datetime import datetime

    report_date = datetime.now().strftime("%B %d, %Y")

    # Six main KPI cards
    kpis = [
        ("Total Revenue", analysis["total_revenue"]),
        ("Total Orders", analysis["total_orders"]),
        ("Total Expenses", analysis["total_expenses"]),
        ("Net Profit", analysis["net_profit"]),
        (
            "Average Revenue / Order",
            analysis["average_revenue_per_order"],
        ),
        (
            "Average Daily Revenue",
            analysis["average_daily_revenue"],
        ),
    ]

    kpi_cards = "\n".join(
        f"""
        <article class="kpi-card">
            <p class="kpi-label">{label}</p>
            <p class="kpi-value">{_format_number(value)}</p>
        </article>
        """
        for label, value in kpis
    )

    # Total Leads displayed separately
    total_leads_html = ""

    if "total_leads" in analysis:
        total_leads_html = f"""
        <div class="leads-note">
            <span>Total Leads</span>
            <strong>
                {_format_number(analysis["total_leads"])}
            </strong>
        </div>
        """

    # Generate comparison and AI insights
    comparison_html = _comparison_rows(
        analysis.get("daily_comparison", {})
    )

    insights_html = _markdown_to_html(ai_insights)

    # Complete HTML report
    report_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Daily Business Performance Report</title>

    <style>
        :root {{
            color-scheme: light;
            --navy: #17243a;
            --blue: #315b91;
            --background: #f3f6fa;
            --surface: #ffffff;
            --text: #243247;
            --muted: #718096;
            --border: #e3e9f1;
            --green: #16845b;
            --red: #c04444;
        }}

        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            padding: 32px 16px;
            background: var(--background);
            color: var(--text);
            font-family: Arial, Helvetica, sans-serif;
            line-height: 1.6;
        }}

        .container {{
            max-width: 1100px;
            margin: 0 auto;
        }}

        .header {{
            padding: 30px 32px;
            border-radius: 16px;
            color: #ffffff;
            background: linear-gradient(
                125deg,
                #17243a,
                #315b91
            );
            box-shadow: 0 8px 24px rgba(23, 36, 58, 0.12);
        }}

        .eyebrow {{
            margin: 0 0 8px;
            color: #cbd9ed;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }}

        h1 {{
            margin: 0;
            font-size: 29px;
            line-height: 1.25;
        }}

        .header-meta {{
            margin: 10px 0 0;
            color: #e1eaf6;
            font-size: 14px;
        }}

        .section {{
            margin-top: 28px;
        }}

        .section-heading {{
            margin: 0 0 14px;
            color: var(--navy);
            font-size: 19px;
        }}

        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 14px;
        }}

        .kpi-card {{
            min-width: 0;
            padding: 20px;
            border: 1px solid var(--border);
            border-radius: 12px;
            background: var(--surface);
            box-shadow: 0 3px 12px rgba(28, 45, 70, 0.04);
        }}

        .kpi-label {{
            margin: 0 0 8px;
            color: var(--muted);
            font-size: 13px;
        }}

        .kpi-value {{
            margin: 0;
            color: var(--navy);
            font-size: 25px;
            font-weight: 700;
            overflow-wrap: anywhere;
        }}

        .table-wrap {{
            overflow-x: auto;
            border: 1px solid var(--border);
            border-radius: 12px;
            background: var(--surface);
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            min-width: 620px;
        }}

        th, td {{
            padding: 14px 16px;
            border-bottom: 1px solid var(--border);
            text-align: left;
            font-size: 13px;
        }}

        th {{
            color: #526176;
            background: #f7f9fc;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: .4px;
        }}

        tbody tr:last-child td {{
            border-bottom: 0;
        }}

        .change {{
            font-weight: 700;
        }}

        .positive {{
            color: var(--green);
        }}

        .negative {{
            color: var(--red);
        }}

        .neutral {{
            color: var(--muted);
        }}

        .empty-state {{
            color: var(--muted);
            text-align: center;
        }}

        .leads-note {{
            display: flex;
            justify-content: space-between;
            gap: 12px;
            margin-top: 14px;
            padding: 14px 18px;
            border: 1px solid var(--border);
            border-radius: 10px;
            background: var(--surface);
            color: var(--muted);
            font-size: 14px;
        }}

        .leads-note strong {{
            color: var(--navy);
        }}

        .insights {{
            padding: 22px 24px;
            border: 1px solid var(--border);
            border-radius: 12px;
            background: var(--surface);
            overflow-wrap: anywhere;
        }}

        .insights h3 {{
            margin: 18px 0 8px;
            color: var(--navy);
            font-size: 16px;
        }}

        .insights h3:first-child {{
            margin-top: 0;
        }}

        .insights p {{
            margin: 8px 0;
        }}

        .insights ul,
        .insights ol {{
            padding-left: 22px;
        }}

        .insights li {{
            margin: 5px 0;
        }}

        .insights code {{
            padding: 2px 5px;
            border-radius: 4px;
            background: #eef2f7;
            font-family: Consolas, monospace;
        }}

        .footer {{
            margin-top: 28px;
            color: var(--muted);
            font-size: 12px;
            text-align: center;
        }}

        @media (max-width: 720px) {{
            body {{
                padding: 16px 10px;
            }}

            .header {{
                padding: 24px 20px;
            }}

            h1 {{
                font-size: 23px;
            }}

            .kpi-grid {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 10px;
            }}

            .kpi-card {{
                padding: 15px;
            }}

            .kpi-value {{
                font-size: 20px;
            }}

            .insights {{
                padding: 18px;
            }}
        }}

        @media (max-width: 420px) {{
            .kpi-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>

<body>

    <main class="container">

        <header class="header">
            <p class="eyebrow">
                AR Automation and Solutions
            </p>

            <h1>Daily Business Performance Report</h1>

            <p class="header-meta">
                Report generated: {report_date}
            </p>
        </header>

        <section class="section">

            <h2 class="section-heading">
                Business Overview
            </h2>

            <div class="kpi-grid">
                {kpi_cards}
            </div>

            {total_leads_html}

        </section>

        <section class="section">

            <h2 class="section-heading">
                Daily Performance Comparison
            </h2>

            <div class="table-wrap">

                <table>

                    <thead>
                        <tr>
                            <th>Metric</th>
                            <th>Previous Day</th>
                            <th>Latest Day</th>
                            <th>Change</th>
                            <th>Change %</th>
                        </tr>
                    </thead>

                    <tbody>
                        {comparison_html}
                    </tbody>

                </table>

            </div>

        </section>

        <section class="section">

            <h2 class="section-heading">
                AI-Generated Business Insights
            </h2>

            <div class="insights">
                {insights_html}
            </div>

        </section>

        <footer class="footer">
            Automatically generated business report
            · AR Automation and Solutions
        </footer>

    </main>

</body>
</html>
"""

    # Save report inside the project's reports folder
    reports_dir = Path(__file__).resolve().parent / "reports"

    reports_dir.mkdir(parents=True, exist_ok=True)

    report_path = reports_dir / "daily_business_report.html"

    report_path.write_text(
        report_html,
        encoding="utf-8"
    )

    print(
        f"HTML report generated successfully: {report_path}"
    )

    return str(report_path)


if __name__ == "__main__":

    print(
        "This module is designed to be called by main.py "
        "with analysis and AI insights."
    )
