
from datetime import date

from database import execute_query


DIMENSIONS = {

    "category": {
        "column": "p.Category",
        "group_by": "p.Category",
        "key_column": "NULL",
        "join": """
            INNER JOIN gold.Dim_Products p
            ON s.ProductKey = p.ProductKey
        """
    },

    "country": {
        "column": "c.Country",
        "group_by": "c.Country",
        "key_column": "NULL",
        "join": """
            INNER JOIN gold.Dim_Customers c
            ON s.CustomerKey = c.CustomerKey
        """
    },

    "product": {
        "column": "p.ProductName",
        "group_by": "p.ProductKey, p.ProductName",
        "key_column": "p.ProductKey",
        "join": """
            INNER JOIN gold.Dim_Products p
            ON s.ProductKey = p.ProductKey
        """
    }
}


def get_root_cause_analysis(
    year: int,
    dimension: str = "category",
    limit: int = 5
):

    # Input validation
    if type(year) is not int or not 2017 <= year <= 2021:
        raise ValueError("Year must be between 2017 and 2021")

    if dimension not in DIMENSIONS:
        raise ValueError("Unsupported dimension")

    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("Limit must be between 1 and 50")

    # Comparable date periods
    current_start = date(year, 1, 1)
    previous_start = date(year - 1, 1, 1)

    partial_year = year == 2021

    if partial_year:

        current_end = date(2021, 2, 21)
        previous_end = date(2020, 2, 21)

    else:

        current_end = date(year + 1, 1, 1)
        previous_end = date(year, 1, 1)

    # Dimension configuration
    config = DIMENSIONS[dimension]

    column = config["column"]
    join = config["join"]
    group_by = config["group_by"]
    key_column = config["key_column"]

    # Aggregate comparable revenue by segment
    query = f"""
        SELECT
            {key_column} AS SegmentKey,
            {column} AS Segment,

            SUM(
                CASE
                    WHEN s.OrderDate >= ?
                    AND s.OrderDate < ?
                    THEN s.RevenueUSD
                    ELSE 0
                END
            ) AS CurrentRevenue,

            SUM(
                CASE
                    WHEN s.OrderDate >= ?
                    AND s.OrderDate < ?
                    THEN s.RevenueUSD
                    ELSE 0
                END
            ) AS PreviousRevenue

        FROM gold.Fact_Sales s

        {join}

        WHERE
            (
                s.OrderDate >= ?
                AND s.OrderDate < ?
            )
            OR
            (
                s.OrderDate >= ?
                AND s.OrderDate < ?
            )

        GROUP BY {group_by}
    """

    params = (
        current_start,
        current_end,
        previous_start,
        previous_end,
        current_start,
        current_end,
        previous_start,
        previous_end
    )

    rows = execute_query(query, params)

    if not rows:

        return {
            "DataAvailable": False,
            "Year": year,
            "Dimension": dimension,
            "Contributors": []
        }

    # Calculate total revenue
    current_total = sum(
        row["CurrentRevenue"] or 0
        for row in rows
    )

    previous_total = sum(
        row["PreviousRevenue"] or 0
        for row in rows
    )

    total_change = current_total - previous_total

    growth_percentage = None

    if previous_total > 0:

        growth_percentage = round(
            total_change / previous_total * 100,
            2
        )

    contributors = []

    # Calculate individual segment contributions
    for row in rows:

        current = row["CurrentRevenue"] or 0

        previous = row["PreviousRevenue"] or 0

        change = current - previous

        segment_growth = None

        if previous > 0:

            segment_growth = round(
                change / previous * 100,
                2
            )

        contribution = None

        if total_change != 0:

            contribution = round(
                change / total_change * 100,
                2
            )

        contributors.append({

            "SegmentKey": row["SegmentKey"],

            "Segment": row["Segment"],

            "CurrentRevenue": current,

            "PreviousRevenue": previous,

            "RevenueChange": change,

            "GrowthPercentage": segment_growth,

            "ContributionPercentage": contribution

        })

    # Separate negative and positive contributors
    negative = sorted(
        [
            item for item in contributors
            if item["RevenueChange"] < 0
        ],
        key=lambda item: item["RevenueChange"]
    )

    positive = sorted(
        [
            item for item in contributors
            if item["RevenueChange"] > 0
        ],
        key=lambda item: item["RevenueChange"],
        reverse=True
    )

    # Identify overall revenue movement
    if total_change < 0:

        status = "Decline"
        ranked = negative

    elif total_change > 0:

        status = "Growth"
        ranked = positive

    else:

        status = "No Net Change"

        ranked = sorted(
            contributors,
            key=lambda item: abs(
                item["RevenueChange"]
            ),
            reverse=True
        )

    # Return analytical results
    return {

        "DataAvailable": True,

        "Year": year,

        "PreviousYear": year - 1,

        "Dimension": dimension,

        "CurrentRevenue": current_total,

        "PreviousRevenue": previous_total,

        "RevenueChange": total_change,

        "GrowthPercentage": growth_percentage,

        "Status": status,

        "PartialYear": partial_year,

        "CurrentPeriodStart": str(current_start),

        "CurrentPeriodEndExclusive": str(current_end),

        "PreviousPeriodStart": str(previous_start),

        "PreviousPeriodEndExclusive": str(previous_end),

        "Unit": "USD",

        "TotalSegments": len(contributors),

        "Contributors": ranked[:limit],

        "NegativeContributors": negative[:limit],

        "PositiveContributors": positive[:limit]

    }
