
import re


METRIC_PATTERNS = {
    "revenue": [
        "revenue",
        "sales revenue",
        "total sales revenue",
        "total revenue",
        "overall revenue",
        "overall sales revenue"
    ],

    "gross_profit": [
        "gross profit",
        "total gross profit"
    ],

    "profit_margin": [
        "profit margin",
        "gross profit margin"
    ],

    "total_cost": [
        "total cost",
        "total product cost"
    ],

    "total_orders": [
        "total orders",
        "total number of orders",
        "number of orders"
    ],

    "total_customers": [
        "total customers",
        "total number of customers",
        "number of customers"
    ],

    "units_sold": [
        "units sold",
        "total units sold"
    ],

    "average_order_value": [
        "average order value",
        "aov"
    ]
}


def create_fast_plan(question):

    if not isinstance(question, str):
        return None

    # Normalize question

    text = question.lower().strip()

    text = text.rstrip("?.")

    text = re.sub(r"\s+", " ", text)

    # Remove common question prefixes

    text = re.sub(
        r"^(what is|what was|show me|"
        r"calculate|give me|tell me)\s+",
        "",
        text
    )

    text = re.sub(r"^the\s+", "", text)

    # Extract optional year

    year = None

    year_match = re.search(
        r"\s+in\s+(20\d{2})$",
        text
    )

    if year_match:

        year = int(year_match.group(1))

        if year < 2016 or year > 2021:
            return None

        text = text[:year_match.start()].strip()

    # Identify exact supported metric

    metric = None

    for metric_name, patterns in METRIC_PATTERNS.items():

        if text in patterns:

            metric = metric_name

            break

    # Unsupported question goes to LLM

    if metric is None:
        return None

    arguments = {
        "metric": metric
    }

    if year is not None:

        arguments["year"] = year

    # Generate analytical plan

    return {
        "objective": question,
        "tasks": [
            {
                "step": 1,
                "description": (
                    f"Calculate {metric}"
                ),
                "tool": "get_business_kpi",
                "arguments": arguments
            }
        ]
    }
