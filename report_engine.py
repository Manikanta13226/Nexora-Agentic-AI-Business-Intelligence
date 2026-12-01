
from formatter_engine import (
    format_kpi,
    format_growth,
    format_ranking,
    format_trend,
    format_root_cause,
    format_value
)

from commentary_engine import generate_safe_commentary


# ==========================================
# SUPPORTED ANALYTICAL FORMATTERS
# ==========================================

FORMATTERS = {
    "get_business_kpi": format_kpi,
    "get_yoy_growth": format_growth,
    "get_product_ranking": format_ranking,
    "get_monthly_trend": format_trend,
    "get_root_cause_analysis": format_root_cause
}


# ==========================================
# EXECUTIVE SUMMARY GENERATOR
# ==========================================

def generate_executive_summary(verified_results):

    if not verified_results:

        return [
            "Insufficient analytical evidence "
            "to answer the business question."
        ]

    summary = []

    diagnostic_results = [

        task.get("Data", {})

        for task in verified_results

        if task.get("Tool") == "get_root_cause_analysis"
        and task.get("Data", {}).get("DataAvailable") is True
    ]

    if diagnostic_results:

        # Avoid repeating overall revenue figures
        # across category, country and product analyses

        reported_periods = set()

        for data in diagnostic_results:

            year = data.get("Year")
            previous_year = data.get("PreviousYear")

            period = (
                year,
                previous_year,
                data.get("CurrentPeriodStart"),
                data.get("CurrentPeriodEndExclusive"),
                data.get("PreviousPeriodStart"),
                data.get("PreviousPeriodEndExclusive")
            )

            unit = data.get("Unit", "USD")

            if period not in reported_periods:

                reported_periods.add(period)

                summary.extend([

                    f"Revenue comparison: "
                    f"{year} vs {previous_year}",

                    f"Current estimated revenue: "
                    f"{format_value(data.get('CurrentRevenue'), unit)}",

                    f"Previous estimated revenue: "
                    f"{format_value(data.get('PreviousRevenue'), unit)}",

                    f"Net revenue change: "
                    f"{format_value(data.get('RevenueChange'), unit)}",

                    f"YoY growth: "
                    f"{format_value(data.get('GrowthPercentage'), 'Percentage')}",

                    f"Business performance: "
                    f"{data.get('Status')}"
                ])

                if data.get("PartialYear") is True:

                    summary.append(
                        "Comparison covers January 1 "
                        "to February 20 in both years."
                    )

            dimension = data.get(
                "Dimension", "Unknown"
            )

            negative = data.get(
                "NegativeContributors", []
            )

            positive = data.get(
                "PositiveContributors", []
            )

            summary.append(
                f"\n{dimension.capitalize()} findings:"
            )

            if negative:

                largest_loss = negative[0]

                summary.append(
                    f"- Largest negative contributor: "
                    f"{largest_loss.get('Segment')} "
                    f"({format_value(largest_loss.get('RevenueChange'), unit)})"
                )

            if positive:

                largest_gain = positive[0]

                summary.append(
                    f"- Largest positive contributor: "
                    f"{largest_gain.get('Segment')} "
                    f"({format_value(largest_gain.get('RevenueChange'), unit)})"
                )

            if not negative and not positive:

                summary.append(
                    "- No positive or negative "
                    "segment movements identified."
                )

        summary.append(
            "\nThese findings identify revenue "
            "contributors, not confirmed causal explanations."
        )

    else:

        summary.append(
            "The report presents available analytical "
            "results from the Nexora sales database."
        )

    return summary


# ==========================================
# VERIFIED BUSINESS REPORT GENERATOR
# ==========================================

def generate_verified_report(question, evaluation):

    # Input validation

    if not isinstance(question, str):
        return {"error": "Invalid question"}

    if not question.strip():
        return {"error": "Question cannot be empty"}

    if not isinstance(evaluation, dict):
        return {"error": "Invalid evaluation"}

    if "error" in evaluation:
        return {"error": evaluation["error"]}

    verified_results = evaluation.get(
        "VerifiedResults", []
    )

    coverage = evaluation.get(
        "EvidenceCoverage", 0
    )

    # Generate safe commentary

    commentary = generate_safe_commentary(
        evaluation
    )

    if "error" in commentary:
        return commentary

    # Identify diagnostic report

    is_diagnostic = any(

        task.get("Tool") == "get_root_cause_analysis"

        for task in verified_results
    )

    report_title = (

        "REVENUE DIAGNOSTIC BUSINESS REPORT"

        if is_diagnostic

        else "BUSINESS INTELLIGENCE REPORT"
    )

    # ==========================================
    # REPORT HEADER
    # ==========================================

    lines = [
        "=" * 65,
        "NEXORA GLOBAL ELECTRONICS",
        report_title,
        "=" * 65,
        "",
        f"Business Question: {question}",
        "",
        f"Evidence Status: "
        f"{evaluation.get('EvaluationStatus', 'Unknown')}",

        f"Evidence Coverage: {coverage:.2f}%",

        f"Total Tasks: "
        f"{evaluation.get('TotalTasks', 0)}",

        f"Usable Tasks: "
        f"{evaluation.get('UsableTasks', 0)}",

        f"Failed Tasks: "
        f"{evaluation.get('FailedTasks', 0)}",

        f"Unavailable Tasks: "
        f"{evaluation.get('UnavailableTasks', 0)}",

        "",

        "Evidence coverage measures usable analytical "
        "tasks, not prediction accuracy or confidence.",

        ""
    ]

    # ==========================================
    # SECTION 1: EXECUTIVE SUMMARY
    # ==========================================

    lines.extend([
        "-" * 65,
        "1. EXECUTIVE SUMMARY",
        "-" * 65
    ])

    lines.extend(
        generate_executive_summary(
            verified_results
        )
    )

    if coverage < 100:

        lines.append(
            "\nSome requested analytical evidence "
            "is missing or unavailable."
        )

    # ==========================================
    # SECTION 2: VERIFIED ANALYTICAL RESULTS
    # ==========================================

    lines.extend([
        "",
        "-" * 65,
        "2. VERIFIED ANALYTICAL RESULTS",
        "-" * 65
    ])

    formatted_tasks = 0
    formatting_errors = []

    for task in verified_results:

        step = task.get("Step")
        tool = task.get("Tool")
        data = task.get("Data", {})

        formatter = FORMATTERS.get(tool)

        if formatter is None:

            formatting_errors.append(
                f"Task {step}: Unsupported formatter."
            )

            continue

        try:

            formatted_result = formatter(data)

            lines.extend([
                "",
                f"[Task {step}]",
                formatted_result
            ])

            formatted_tasks += 1

        except Exception as error:

            formatting_errors.append(
                f"Task {step}: Formatting failed: {error}"
            )

    if formatted_tasks == 0:

        lines.append(
            "No analytical results could be displayed."
        )

    # ==========================================
    # SECTION 3: BUSINESS OBSERVATIONS
    # ==========================================

    lines.extend([
        "",
        "-" * 65,
        "3. BUSINESS OBSERVATIONS",
        "-" * 65
    ])

    observations = commentary.get(
        "Observations", []
    )

    if observations:

        for observation in observations:

            lines.append(f"- {observation}")

    else:

        lines.append(
            "No supported observations available."
        )

    # ==========================================
    # SECTION 4: BUSINESS RECOMMENDATIONS
    # ==========================================

    lines.extend([
        "",
        "-" * 65,
        "4. BUSINESS RECOMMENDATIONS",
        "-" * 65
    ])

    recommendations = commentary.get(
        "Recommendations", []
    )

    if recommendations:

        for recommendation in recommendations:

            lines.append(f"- {recommendation}")

    else:

        lines.append(
            "Insufficient evidence for recommendations."
        )

    # ==========================================
    # SECTION 5: DATA LIMITATIONS
    # ==========================================

    lines.extend([
        "",
        "-" * 65,
        "5. DATA LIMITATIONS",
        "-" * 65
    ])

    limitations = list(
        commentary.get("Limitations", [])
    )

    limitations.extend(formatting_errors)

    limitations.extend([

        "Revenue is estimated using product prices "
        "and sales quantities.",

        "Gross profit does not represent net profit.",

        "Financial values are reported in USD.",

        "Country filters refer to customer country.",

        "Historical data covers January 2016 "
        "through February 20, 2021.",

        "Recommendations are investigation suggestions, "
        "not confirmed causal explanations."
    ])

    if is_diagnostic:

        limitations.extend([

            "Diagnostic analysis identifies segments "
            "contributing to revenue changes.",

            "Category, country and product contributions "
            "must not be added together.",

            "Only selected leading contributors "
            "are included in the report.",

            "Contribution percentages can exceed 100% "
            "or be negative when segment movements "
            "offset each other."
        ])

    for limitation in dict.fromkeys(limitations):

        lines.append(f"- {limitation}")

    # ==========================================
    # SECTION 6: UNRESOLVED ANALYTICAL TASKS
    # ==========================================

    failed_tasks = evaluation.get(
        "FailedTaskDetails", []
    )

    unavailable_tasks = evaluation.get(
        "UnavailableTaskDetails", []
    )

    if failed_tasks or unavailable_tasks:

        lines.extend([
            "",
            "-" * 65,
            "6. UNRESOLVED ANALYTICAL TASKS",
            "-" * 65
        ])

        for task in failed_tasks:

            lines.append(
                f"Task {task.get('Step')}: "
                f"{task.get('Error')}"
            )

        for task in unavailable_tasks:

            lines.append(
                f"Task {task.get('Step')}: "
                f"{task.get('Reason')}"
            )

    # ==========================================
    # REPORT FOOTER
    # ==========================================

    lines.extend([
        "",
        "=" * 65,
        "END OF BUSINESS INTELLIGENCE REPORT",
        "=" * 65
    ])

    # Determine report status

    if formatted_tasks == 0:

        status = "Insufficient Data"

    elif formatting_errors or coverage < 100:

        status = "Partial Report"

    else:

        status = "Generated"

    return {

        "Status": status,

        "ReportType": (
            "Diagnostic"
            if is_diagnostic
            else "Business Intelligence"
        ),

        "EvidenceCoverage": coverage,

        "FormattedTasks": formatted_tasks,

        "FormattingErrors": formatting_errors,

        "Report": "\n".join(lines)
    }
