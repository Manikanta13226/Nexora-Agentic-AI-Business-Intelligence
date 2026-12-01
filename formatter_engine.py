
from decimal import Decimal


METRIC_LABELS = {
    "revenue": "Estimated Sales Revenue",
    "total_cost": "Total Product Cost",
    "gross_profit": "Gross Profit",
    "profit_margin": "Gross Profit Margin",
    "total_orders": "Total Orders",
    "total_customers": "Purchasing Customers",
    "units_sold": "Units Sold",
    "average_order_value": "Average Order Value"
}


def format_value(value, unit):

    if value is None:
        return "Not available"

    number = Decimal(str(value))

    if unit == "USD":
        return f"${number:,.2f}"

    if unit == "Percentage":
        return f"{number:,.2f}%"

    if unit == "Count":
        return f"{number:,.0f}"

    return f"{number:,}"


def format_scope(data):

    scope = []

    year = data.get("Year")

    if year is not None:
        scope.append(str(year))

    country = data.get("CustomerCountry")

    if country:
        scope.append(f"Customer country: {country}")

    category = data.get("Category")

    if category:
        scope.append(f"Category: {category}")

    if not scope:
        return "Entire dataset"

    return " | ".join(scope)


def format_kpi(data):

    metric = data.get("Metric")

    label = METRIC_LABELS.get(metric, metric)

    value = format_value(
        data.get("Value"),
        data.get("Unit")
    )

    if data.get("DataAvailable") is False:
        value = "No matching data"

    lines = [
        f"{label}: {value}",
        f"Scope: {format_scope(data)}"
    ]

    if data.get("PartialYear") is True:

        lines.append(
            "Warning: 2021 data is available "
            "only through February 20."
        )

    return "\n".join(lines)

def format_growth(data):

    metric = data.get("Metric")
    label = METRIC_LABELS.get(metric, metric)
    unit = data.get("Unit")

    scope_data = dict(data)
    scope_data["Year"] = data.get("CurrentYear")

    lines = [
        f"{label} — Year-over-Year Analysis",
        f"Scope: {format_scope(scope_data)}",

        f"Current year: {data.get('CurrentYear')}",

        f"Current value: "
        f"{format_value(data.get('CurrentValue'), unit)}",

        f"Previous year: {data.get('PreviousYear')}",

        f"Previous value: "
        f"{format_value(data.get('PreviousValue'), unit)}",

        f"Difference: "
        f"{format_value(data.get('Difference'), unit)}",

        f"YoY growth: "
        f"{format_value(data.get('GrowthPercentage'), 'Percentage')}",

        f"Status: {data.get('Status')}"
    ]

    if data.get("PartialYear") is True:

        lines.append(
            "Warning: Comparing January 1 to "
            "February 20 in both years."
        )

    return "\n".join(lines)


def format_ranking(data):

    metric = data.get("Metric")
    label = METRIC_LABELS.get(metric, metric)
    unit = data.get("Unit")

    ranking = str(
        data.get("Ranking", "top")
    ).capitalize()

    products = data.get("Products", [])

    lines = [
        f"{ranking} Product Ranking — {label}",
        f"Scope: {format_scope(data)}",
        f"Products returned: {len(products)}"
    ]

    if not products:

        lines.append("No matching product data.")

    else:

        for product in products:

            rank = product.get("Rank")
            name = product.get("ProductName")

            value = format_value(
                product.get("Value"),
                unit
            )

            lines.append(
                f"{rank}. {name}: {value}"
            )

    lines.append(
        "Ranking includes products with "
        "recorded sales only."
    )

    if data.get("PartialYear") is True:

        lines.append(
            "Warning: 2021 data is available "
            "only through February 20."
        )

    return "\n".join(lines)

def format_trend(data):

    metric = data.get("Metric")
    label = METRIC_LABELS.get(metric, metric)
    unit = data.get("Unit")

    lines = [
        f"Monthly Trend — {label}",
        f"Scope: {format_scope(data)}"
    ]

    monthly_data = data.get("MonthlyData", [])

    if not monthly_data:

        lines.append("No monthly data available.")

    for month in monthly_data:

        name = month.get("Month")

        value = format_value(
            month.get("Value"),
            unit
        )

        growth = format_value(
            month.get("MoMGrowth"),
            "Percentage"
        )

        line = (
            f"{name}: {value} | "
            f"MoM Growth: {growth}"
        )

        if month.get("PartialMonth") is True:

            line += " (Incomplete month)"

        lines.append(line)

    best = data.get("BestMonth")

    if isinstance(best, dict):

        lines.append(
            f"Best complete month: "
            f"{best.get('Month')} — "
            f"{format_value(best.get('Value'), unit)}"
        )

    lowest = data.get("LowestMonth")

    if isinstance(lowest, dict):

        lines.append(
            f"Lowest complete month: "
            f"{lowest.get('Month')} — "
            f"{format_value(lowest.get('Value'), unit)}"
        )

    if data.get("PartialYear") is True:

        lines.append(
            "Warning: 2021 data is available "
            "only through February 20."
        )

    return "\n".join(lines)


# ==========================================
# ROOT CAUSE ANALYSIS FORMATTER
# ==========================================

def format_root_cause(data):

    year = data.get("Year")
    previous_year = data.get("PreviousYear")

    dimension = data.get(
        "Dimension", "category"
    ).capitalize()

    status = data.get("Status")

    unit = data.get("Unit", "USD")

    if data.get("DataAvailable") is False:

        return (
            f"Revenue Diagnostic Analysis — {dimension}\n"
            "No matching data available."
        )

    lines = [
        "=" * 60,

        f"REVENUE DIAGNOSTIC ANALYSIS — {dimension.upper()}",

        "=" * 60,

        f"Comparison: {year} vs {previous_year}",

        f"Analysis dimension: {dimension}",

        "",

        "1. REVENUE PERFORMANCE",

        f"Current revenue: "
        f"{format_value(data.get('CurrentRevenue'), unit)}",

        f"Previous revenue: "
        f"{format_value(data.get('PreviousRevenue'), unit)}",

        f"Net revenue change: "
        f"{format_value(data.get('RevenueChange'), unit)}",

        f"YoY growth: "
        f"{format_value(data.get('GrowthPercentage'), 'Percentage')}",

        f"Performance status: {status}",

        f"Total segments analyzed: "
        f"{data.get('TotalSegments', 0)}",

        "",

        "2. NEGATIVE REVENUE CONTRIBUTORS"
    ]

    negative = data.get(
        "NegativeContributors", []
    )

    positive = data.get(
        "PositiveContributors", []
    )

    def format_contributor(index, item):

        segment = item.get("Segment")
        segment_key = item.get("SegmentKey")

        if segment_key is not None:

            segment = (
                f"{segment} "
                f"(ProductKey: {segment_key})"
            )

        current = format_value(
            item.get("CurrentRevenue"),
            unit
        )

        previous = format_value(
            item.get("PreviousRevenue"),
            unit
        )

        change = format_value(
            item.get("RevenueChange"),
            unit
        )

        growth = format_value(
            item.get("GrowthPercentage"),
            "Percentage"
        )

        contribution = format_value(
            item.get("ContributionPercentage"),
            "Percentage"
        )

        return [
            "",
            f"{index}. {segment}",
            f"   Current revenue: {current}",
            f"   Previous revenue: {previous}",
            f"   Revenue change: {change}",
            f"   YoY growth: {growth}",
            f"   Share of net change: {contribution}"
        ]

    # Negative contributors
    if not negative:

        lines.append(
            "No negative revenue contributors identified."
        )

    else:

        for index, item in enumerate(
            negative, start=1
        ):

            lines.extend(
                format_contributor(index, item)
            )

    # Positive contributors
    lines.extend([
        "",
        "3. POSITIVE REVENUE CONTRIBUTORS"
    ])

    if not positive:

        lines.append(
            "No positive revenue contributors identified."
        )

    else:

        for index, item in enumerate(
            positive, start=1
        ):

            lines.extend(
                format_contributor(index, item)
            )

    # Business interpretation
    lines.extend([
        "",
        "4. BUSINESS INTERPRETATION"
    ])

    if status == "Decline":

        lines.append(
            "Overall estimated revenue decreased "
            "compared with the previous period."
        )

        if negative:

            largest_loss = negative[0]

            lines.append(
                f"Largest negative contributor: "
                f"{largest_loss.get('Segment')} "
                f"with a revenue change of "
                f"{format_value(largest_loss.get('RevenueChange'), unit)}."
            )

    elif status == "Growth":

        lines.append(
            "Overall estimated revenue increased "
            "compared with the previous period."
        )

        if positive:

            largest_gain = positive[0]

            lines.append(
                f"Largest positive contributor: "
                f"{largest_gain.get('Segment')} "
                f"with a revenue change of "
                f"{format_value(largest_gain.get('RevenueChange'), unit)}."
            )

    elif status == "No Net Change":

        lines.append(
            "Overall revenue remained unchanged. "
            "Individual segments may still show "
            "positive and negative changes."
        )

    # Analytical limitations
    lines.extend([
        "",
        "5. ANALYTICAL LIMITATIONS",

        "- Revenue is estimated using recorded "
        "quantities and catalog prices.",

        "- Revenue contributors identify where "
        "changes occurred, not their proven causes.",

        "- Contribution percentages are calculated "
        "relative to the net revenue change.",

        "- Contribution percentages may be negative "
        "or exceed 100% when gains and losses offset "
        "each other.",

        "- Contribution percentages are unavailable "
        "when the net revenue change is zero.",

        "- Only the selected top contributors "
        "are displayed.",

        "- Category, country and product contributions "
        "must not be added together because they "
        "represent different views of the same revenue."
    ])

    if data.get("GrowthPercentage") is None:

        lines.append(
            "- YoY growth is unavailable because "
            "the previous revenue is not positive."
        )

    if data.get("PartialYear") is True:

        lines.append(
            "- Partial-year comparison: January 1 "
            "to February 20 in both years."
        )

    return "\n".join(lines)
