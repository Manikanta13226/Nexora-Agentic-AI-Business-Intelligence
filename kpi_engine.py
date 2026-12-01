
from database import execute_query
from datetime import date
from typing import Optional


# Approved business KPI calculations
KPI_MAP = {

    "revenue": "SUM(s.RevenueUSD)",

    "total_cost": "SUM(s.CostUSD)",

    "gross_profit": "SUM(s.GrossProfitUSD)",

    "profit_margin": """
        ROUND(
            100.0 * SUM(s.GrossProfitUSD)
            / NULLIF(SUM(s.RevenueUSD), 0),
            2
        )
    """,

    "total_orders": """
        COUNT(DISTINCT s.OrderNumber)
    """,

    "total_customers": """
        COUNT(DISTINCT s.CustomerKey)
    """,

    "units_sold": "SUM(s.Quantity)",

    "average_order_value": """
        ROUND(
            SUM(s.RevenueUSD)
            / NULLIF(COUNT(DISTINCT s.OrderNumber), 0),
            2
        )
    """
}


def get_business_kpi(
    metric: str,
    year: Optional[int] = None,
    country: Optional[str] = None,
    category: Optional[str] = None
):
    """
    Retrieve a business KPI with optional filters.

    Args:
        metric: revenue, total_cost, gross_profit,
            profit_margin, total_orders,
            total_customers, units_sold,
            or average_order_value.
        year: Sales year between 2016 and 2021.
        country: Customer country.
        category: Product category.
    """

    # Validate KPI name
    if not isinstance(metric, str):
        return {"error": "Invalid metric"}

    metric = metric.strip().lower()

    if metric not in KPI_MAP:
        return {
            "error": "Unsupported KPI",
            "AvailableMetrics": list(KPI_MAP.keys())
        }

    # Select approved SQL expression
    expression = KPI_MAP[metric]

    query = f"""
        SELECT
            {expression} AS KPIValue,
            COUNT_BIG(*) AS MatchingRows

        FROM gold.Fact_Sales s

        INNER JOIN gold.Dim_Customers c
            ON s.CustomerKey = c.CustomerKey

        INNER JOIN gold.Dim_Products p
            ON s.ProductKey = p.ProductKey

        WHERE 1 = 1
    """

    params = []

    # Year normalization and validation
    if year is not None:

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

        query += """
            AND s.OrderDate >= ?
            AND s.OrderDate < ?
        """

        params.extend([
            date(year, 1, 1),
            date(year + 1, 1, 1)
        ])

    # Customer country filter
    if country is not None:

        if not isinstance(country, str) or not country.strip():
            return {"error": "Invalid country"}

        country = country.strip()

        query += " AND c.Country = ?"
        params.append(country)

    # Product category filter
    if category is not None:

        if not isinstance(category, str) or not category.strip():
            return {"error": "Invalid category"}

        category = category.strip()

        query += " AND p.Category = ?"
        params.append(category)

    # Execute SQL query
    result = execute_query(
        query,
        tuple(params)
    )[0]

    # Determine KPI unit
    if metric == "profit_margin":
        unit = "Percentage"

    elif metric in [
        "total_orders",
        "total_customers",
        "units_sold"
    ]:
        unit = "Count"

    else:
        unit = "USD"

    # Return structured result
    return {
        "Metric": metric,
        "Year": year,
        "CustomerCountry": country,
        "Category": category,
        "Value": result["KPIValue"],
        "Unit": unit,
        "MatchingRows": result["MatchingRows"],
        "DataAvailable": result["MatchingRows"] > 0,
        "PartialYear": year == 2021
    }
