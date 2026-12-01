
from database import execute_query
from datetime import date
from typing import Optional
from calendar import month_name


TREND_METRICS = {
    "revenue": "SUM(s.RevenueUSD)",
    "total_cost": "SUM(s.CostUSD)",
    "gross_profit": "SUM(s.GrossProfitUSD)",
    "total_orders": "COUNT(DISTINCT s.OrderNumber)",
    "total_customers": "COUNT(DISTINCT s.CustomerKey)",
    "units_sold": "SUM(s.Quantity)"
}


def get_monthly_trend(
    year: int,
    metric: str = "revenue",
    country: Optional[str] = None,
    category: Optional[str] = None
):
    """
    Analyze monthly business performance.

    Args:
        year: Sales year from 2016 to 2021.
        metric: Business metric to analyze.
        country: Customer country filter.
        category: Product category filter.
    """

    # Validate metric
    if not isinstance(metric, str):
        return {"error": "Invalid metric"}

    metric = metric.strip().lower()

    if metric not in TREND_METRICS:
        return {
            "error": "Unsupported trend metric",
            "AvailableMetrics": list(
                TREND_METRICS.keys()
            )
        }

    # Normalize year
    if isinstance(year, str):

        year = year.strip()

        if not year.isascii() or not year.isdigit():
            return {"error": "Invalid year"}

        year = int(year)

    if type(year) is not int:
        return {"error": "Year must be an integer"}

    if not 2016 <= year <= 2021:
        return {
            "error": "Year must be between 2016 and 2021"
        }

    expression = TREND_METRICS[metric]

    start_date = date(year, 1, 1)

    if year == 2021:
        end_date = date(2021, 2, 21)
    else:
        end_date = date(year + 1, 1, 1)

    query = f"""
        SELECT
            MONTH(s.OrderDate) AS MonthNumber,
            {expression} AS MetricValue

        FROM gold.Fact_Sales s

        INNER JOIN gold.Dim_Customers c
            ON s.CustomerKey = c.CustomerKey

        INNER JOIN gold.Dim_Products p
            ON s.ProductKey = p.ProductKey

        WHERE s.OrderDate >= ?
          AND s.OrderDate < ?
    """

    params = [start_date, end_date]

    # Country filter
    if country is not None:

        if not isinstance(country, str) or not country.strip():
            return {"error": "Invalid country"}

        country = country.strip()

        query += " AND c.Country = ?"

        params.append(country)

    # Category filter
    if category is not None:

        if not isinstance(category, str) or not category.strip():
            return {"error": "Invalid category"}

        category = category.strip()

        query += " AND p.Category = ?"

        params.append(category)

    query += """
        GROUP BY MONTH(s.OrderDate)

        ORDER BY MonthNumber ASC
    """

    results = execute_query(
        query,
        tuple(params)
    )

    if not results:
        return {
            "error": "No matching monthly data found"
        }

    # Convert SQL results into month lookup
    month_values = {
        row["MonthNumber"]: row["MetricValue"]
        for row in results
    }

    monthly_data = []

    previous_value = None

    last_month = 2 if year == 2021 else 12

    # Calculate month-over-month growth
    for month in range(1, last_month + 1):

        value = month_values.get(month)

        is_partial = (
            year == 2021 and month == 2
        )

        mom_growth = None

        if (
            value is not None
            and previous_value is not None
            and previous_value > 0
            and not is_partial
        ):

            mom_growth = round(
                (
                    (value - previous_value)
                    / previous_value
                ) * 100,
                2
            )

        monthly_data.append({
            "MonthNumber": month,
            "Month": month_name[month],
            "Value": value,
            "MoMGrowth": mom_growth,
            "PartialMonth": is_partial
        })

        previous_value = value

    # Exclude incomplete and missing months
    complete_months = [
        row for row in monthly_data
        if row["Value"] is not None
        and not row["PartialMonth"]
    ]

    if complete_months:

        best_month = max(
            complete_months,
            key=lambda row: row["Value"]
        )

        lowest_month = min(
            complete_months,
            key=lambda row: row["Value"]
        )

    else:

        best_month = None

        lowest_month = None

    unit = (
        "USD"
        if metric in [
            "revenue",
            "total_cost",
            "gross_profit"
        ]
        else "Count"
    )

    return {
        "Metric": metric,
        "Year": year,
        "CustomerCountry": country,
        "Category": category,
        "Unit": unit,
        "PartialYear": year == 2021,
        "BestMonth": best_month,
        "LowestMonth": lowest_month,
        "MonthlyData": monthly_data
    }
