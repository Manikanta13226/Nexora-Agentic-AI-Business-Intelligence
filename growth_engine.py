
from database import execute_query
from datetime import date
from typing import Optional


GROWTH_METRICS = {
    "revenue": "SUM(s.RevenueUSD)",
    "total_cost": "SUM(s.CostUSD)",
    "gross_profit": "SUM(s.GrossProfitUSD)",
    "total_orders": "COUNT(DISTINCT s.OrderNumber)",
    "total_customers": "COUNT(DISTINCT s.CustomerKey)",
    "units_sold": "SUM(s.Quantity)"
}


def get_yoy_growth(
    year: int,
    metric: str = "revenue",
    country: Optional[str] = None,
    category: Optional[str] = None
):
    """
    Calculate year-over-year business growth
    using comparable reporting periods.
    """

    # Validate metric
    if not isinstance(metric, str):
        return {"error": "Invalid metric"}

    metric = metric.strip().lower()

    if metric not in GROWTH_METRICS:
        return {
            "error": "Unsupported growth metric",
            "AvailableMetrics": list(
                GROWTH_METRICS.keys()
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

    if not 2017 <= year <= 2021:
        return {
            "error": "YoY year must be between 2017 and 2021"
        }

    previous_year = year - 1

    # Define comparable periods
    current_start = date(year, 1, 1)
    previous_start = date(previous_year, 1, 1)

    if year == 2021:

        current_end = date(2021, 2, 21)
        previous_end = date(2020, 2, 21)

    else:

        current_end = date(year + 1, 1, 1)
        previous_end = date(year, 1, 1)

    expression = GROWTH_METRICS[metric]

    query = f"""
        SELECT
            {expression} AS MetricValue,
            COUNT_BIG(*) AS MatchingRows

        FROM gold.Fact_Sales s

        INNER JOIN gold.Dim_Customers c
            ON s.CustomerKey = c.CustomerKey

        INNER JOIN gold.Dim_Products p
            ON s.ProductKey = p.ProductKey

        WHERE s.OrderDate >= ?
          AND s.OrderDate < ?
    """

    filter_params = []

    # Country filter
    if country is not None:

        if not isinstance(country, str) or not country.strip():
            return {"error": "Invalid country"}

        country = country.strip()

        query += " AND c.Country = ?"
        filter_params.append(country)

    # Category filter
    if category is not None:

        if not isinstance(category, str) or not category.strip():
            return {"error": "Invalid category"}

        category = category.strip()

        query += " AND p.Category = ?"
        filter_params.append(category)

    # Current period
    current_result = execute_query(
        query,
        tuple([
            current_start,
            current_end
        ] + filter_params)
    )[0]

    # Previous period
    previous_result = execute_query(
        query,
        tuple([
            previous_start,
            previous_end
        ] + filter_params)
    )[0]

    current_value = current_result["MetricValue"]

    previous_value = previous_result["MetricValue"]

    # Validate data availability
    if (
        current_result["MatchingRows"] == 0
        or previous_result["MatchingRows"] == 0
        or current_value is None
        or previous_value is None
    ):
        return {
            "error": "Insufficient data for period comparison"
        }

    difference = current_value - previous_value

    # Avoid undefined or misleading growth rates
    if previous_value <= 0:

        growth = None
        status = "Growth rate undefined"

    else:

        growth = round(
            (difference / previous_value) * 100,
            2
        )

        if difference > 0:
            status = "Growth"

        elif difference < 0:
            status = "Decline"

        else:
            status = "No Change"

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
        "CurrentYear": year,
        "PreviousYear": previous_year,
        "CurrentValue": current_value,
        "PreviousValue": previous_value,
        "Difference": difference,
        "GrowthPercentage": growth,
        "Status": status,
        "CustomerCountry": country,
        "Category": category,
        "Unit": unit,
        "PartialYear": year == 2021,
        "CurrentPeriodStart": str(current_start),
        "CurrentPeriodEndExclusive": str(current_end),
        "PreviousPeriodStart": str(previous_start),
        "PreviousPeriodEndExclusive": str(previous_end)
    }
