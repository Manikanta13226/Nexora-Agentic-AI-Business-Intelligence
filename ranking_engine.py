
from database import execute_query
from datetime import date
from typing import Optional

# Approved ranking calculations
RANKING_METRICS = {
    "revenue": "SUM(s.RevenueUSD)",
    "gross_profit": "SUM(s.GrossProfitUSD)",
    "units_sold": "SUM(s.Quantity)",
    "total_orders": "COUNT(DISTINCT s.OrderNumber)"
}


def get_product_ranking(
    metric: str = "revenue",
    limit: int = 5,
    ranking: str = "top",
    year: Optional[int] = None,
    country: Optional[str] = None,
    category: Optional[str] = None
):
    """
    Rank products with recorded sales.

    Args:
        metric: revenue, gross_profit,
            units_sold or total_orders.
        limit: Number of products from 1 to 50.
        ranking: top or bottom.
        year: Sales year from 2016 to 2021.
        country: Customer country.
        category: Product category.
    """

    # Validate metric
    if not isinstance(metric, str):
        return {"error": "Invalid metric"}

    metric = metric.strip().lower()

    if metric not in RANKING_METRICS:
        return {
            "error": "Unsupported ranking metric",
            "AvailableMetrics": list(
                RANKING_METRICS.keys()
            )
        }

    # Normalize ranking limit
    if isinstance(limit, str):
        limit = limit.strip()

        if not limit.isascii() or not limit.isdigit():
            return {"error": "Invalid limit"}

        limit = int(limit)

    if type(limit) is not int or not 1 <= limit <= 50:
        return {
            "error": "Limit must be between 1 and 50"
        }

    # Validate ranking direction
    if not isinstance(ranking, str):
        return {"error": "Invalid ranking"}

    ranking = ranking.strip().lower()

    if ranking not in ["top", "bottom"]:
        return {
            "error": "Ranking must be top or bottom"
        }

    # Select approved SQL expressions
    expression = RANKING_METRICS[metric]

    direction = (
        "DESC" if ranking == "top" else "ASC"
    )

    query = f"""
        SELECT TOP (?)
            p.ProductKey,
            p.ProductName,
            {expression} AS MetricValue

        FROM gold.Fact_Sales s

        INNER JOIN gold.Dim_Products p
            ON s.ProductKey = p.ProductKey

        INNER JOIN gold.Dim_Customers c
            ON s.CustomerKey = c.CustomerKey

        WHERE 1 = 1
    """

    params = [limit]

    # Year filter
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

    # Category filter
    if category is not None:

        if not isinstance(category, str) or not category.strip():
            return {"error": "Invalid category"}

        category = category.strip()

        query += " AND p.Category = ?"
        params.append(category)

    # Group and rank products
    query += f"""
        GROUP BY
            p.ProductKey,
            p.ProductName

        ORDER BY
            MetricValue {direction},
            p.ProductKey ASC
    """

    results = execute_query(
        query,
        tuple(params)
    )

    # Assign ranking positions
    products = []

    for position, row in enumerate(results, start=1):

        products.append({
            "Rank": position,
            "ProductKey": row["ProductKey"],
            "ProductName": row["ProductName"],
            "Value": row["MetricValue"]
        })

    unit = (
        "USD"
        if metric in ["revenue", "gross_profit"]
        else "Count"
    )

    return {
        "Metric": metric,
        "Ranking": ranking,
        "RequestedLimit": limit,
        "ReturnedProducts": len(products),
        "Year": year,
        "CustomerCountry": country,
        "Category": category,
        "Unit": unit,
        "DataAvailable": len(products) > 0,
        "PartialYear": year == 2021,
        "Products": products
    }
