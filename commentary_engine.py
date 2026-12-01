
from formatter_engine import format_value


def generate_safe_commentary(evaluation):

    if not isinstance(evaluation, dict):
        return {"error": "Invalid evaluation"}

    if "error" in evaluation:
        return {"error": evaluation["error"]}

    observations = []
    recommendations = []

    limitations = list(
        evaluation.get("Warnings", [])
    )

    verified_results = evaluation.get(
        "VerifiedResults", []
    )

    for task in verified_results:

        step = task.get("Step")
        tool = task.get("Tool")
        data = task.get("Data", {})

        reference = f"[Task {step}]"

        # ==========================================
        # KPI ANALYSIS
        # ==========================================

        if tool == "get_business_kpi":

            metric = data.get("Metric")
            value = data.get("Value")

            if value is None:
                continue

            observations.append(
                f"{reference} The requested KPI "
                "was calculated for the selected scope."
            )

            if metric == "revenue":

                recommendations.append(
                    f"{reference} Compare revenue with "
                    "the previous comparable period "
                    "to assess business performance."
                )

            elif metric == "gross_profit":

                recommendations.append(
                    f"{reference} Review product-level "
                    "profitability and cost contributions."
                )

            elif metric == "profit_margin":

                recommendations.append(
                    f"{reference} Compare profit margins "
                    "across product categories and markets."
                )

            elif metric == "total_customers":

                recommendations.append(
                    f"{reference} Investigate customer "
                    "retention and repeat purchases."
                )

        # ==========================================
        # GROWTH ANALYSIS
        # ==========================================

        elif tool == "get_yoy_growth":

            growth = data.get("GrowthPercentage")

            if growth is None:

                observations.append(
                    f"{reference} Growth percentage "
                    "could not be calculated reliably."
                )

            elif growth < 0:

                observations.append(
                    f"{reference} The selected metric "
                    "declined compared with the "
                    "previous comparable period."
                )

                recommendations.append(
                    f"{reference} Investigate category, "
                    "country and product contributions "
                    "to identify contributors to the decline."
                )

            elif growth > 0:

                observations.append(
                    f"{reference} The selected metric "
                    "increased compared with the "
                    "previous comparable period."
                )

                recommendations.append(
                    f"{reference} Identify the segments "
                    "contributing to the increase."
                )

            else:

                observations.append(
                    f"{reference} The calculated growth "
                    "rate is zero at the reported precision."
                )

        # ==========================================
        # PRODUCT RANKING
        # ==========================================

        elif tool == "get_product_ranking":

            products = data.get("Products", [])
            ranking = data.get("Ranking")

            if products:

                observations.append(
                    f"{reference} Products were ranked "
                    "using the selected business metric."
                )

                if ranking == "top":

                    recommendations.append(
                        f"{reference} Review the leading "
                        "products for inventory planning "
                        "and business opportunities."
                    )

                elif ranking == "bottom":

                    recommendations.append(
                        f"{reference} Investigate lower-ranked "
                        "products before making pricing, "
                        "promotion or inventory decisions."
                    )

        # ==========================================
        # MONTHLY TREND
        # ==========================================

        elif tool == "get_monthly_trend":

            monthly_data = data.get(
                "MonthlyData", []
            )

            if monthly_data:

                observations.append(
                    f"{reference} Monthly performance "
                    "data is available for trend analysis."
                )

                recommendations.append(
                    f"{reference} Compare complete months "
                    "and investigate unusual changes. "
                    "Use multiple years before concluding "
                    "that a seasonal pattern exists."
                )

        # ==========================================
        # ROOT CAUSE ANALYSIS
        # ==========================================

        elif tool == "get_root_cause_analysis":

            if data.get("DataAvailable") is False:
                continue

            dimension = data.get(
                "Dimension", "category"
            )

            year = data.get("Year")
            previous_year = data.get("PreviousYear")

            status = data.get("Status")

            unit = data.get("Unit", "USD")

            revenue_change = data.get("RevenueChange")
            growth = data.get("GrowthPercentage")

            negative = data.get(
                "NegativeContributors", []
            )

            positive = data.get(
                "PositiveContributors", []
            )

            change_text = format_value(
                revenue_change, unit
            )

            growth_text = format_value(
                growth, "Percentage"
            )

            def segment_label(item):

                name = item.get(
                    "Segment", "Unknown segment"
                )

                key = item.get("SegmentKey")

                if dimension == "product" and key is not None:

                    return f"{name} (ProductKey: {key})"

                return str(name)

            # ------------------------------------------
            # Overall business performance
            # ------------------------------------------

            observations.append(
                f"{reference} {dimension.capitalize()} "
                f"analysis compared {year} with "
                f"{previous_year}. Net estimated revenue "
                f"change was {change_text}, with "
                f"YoY growth of {growth_text}."
            )

            if status == "Decline":

                observations.append(
                    f"{reference} Estimated revenue "
                    "declined during the selected "
                    "comparison period."
                )

            elif status == "Growth":

                observations.append(
                    f"{reference} Estimated revenue "
                    "increased during the selected "
                    "comparison period."
                )

            elif status == "No Net Change":

                observations.append(
                    f"{reference} Overall revenue "
                    "remained unchanged, although "
                    "individual segments may have changed."
                )

            # ------------------------------------------
            # Negative revenue contributors
            # ------------------------------------------

            if negative:

                largest_loss = negative[0]

                loss_name = segment_label(
                    largest_loss
                )

                loss_value = format_value(
                    largest_loss.get("RevenueChange"),
                    unit
                )

                observations.append(
                    f"{reference} The largest negative "
                    f"{dimension} contributor was "
                    f"{loss_name}, with a revenue "
                    f"change of {loss_value}."
                )

                # Category recommendations
                if dimension == "category":

                    recommendations.append(
                        f"{reference} Prioritize reviewing "
                        f"the {loss_name} category. "
                        "Investigate sales volume, "
                        "product mix and catalog pricing "
                        "before deciding corrective actions."
                    )

                # Country recommendations
                elif dimension == "country":

                    recommendations.append(
                        f"{reference} Review sales "
                        f"performance in {loss_name}. "
                        "Investigate customer purchasing "
                        "patterns, product demand and "
                        "store or channel performance."
                    )

                # Product recommendations
                elif dimension == "product":

                    recommendations.append(
                        f"{reference} Investigate "
                        f"{loss_name}. Review unit sales, "
                        "customer demand and profitability. "
                        "Check inventory and promotion "
                        "records if available."
                    )

            # ------------------------------------------
            # Positive revenue contributors
            # ------------------------------------------

            if positive:

                largest_gain = positive[0]

                gain_name = segment_label(
                    largest_gain
                )

                gain_value = format_value(
                    largest_gain.get("RevenueChange"),
                    unit
                )

                observations.append(
                    f"{reference} The largest positive "
                    f"{dimension} contributor was "
                    f"{gain_name}, with a revenue "
                    f"increase of {gain_value}."
                )

                recommendations.append(
                    f"{reference} Review the performance "
                    f"of {gain_name} to identify "
                    "potentially repeatable business "
                    "opportunities. Validate demand and "
                    "profitability before expanding."
                )

            # ------------------------------------------
            # Offsetting revenue movements
            # ------------------------------------------

            if negative and positive:

                observations.append(
                    f"{reference} Positive and negative "
                    "segment movements partially offset "
                    "each other during the comparison period."
                )

                recommendations.append(
                    f"{reference} Evaluate both declining "
                    "and growing segments before making "
                    "resource allocation decisions."
                )

            # ------------------------------------------
            # Analytical limitations
            # ------------------------------------------

            limitations.extend([

                "Revenue is estimated from recorded "
                "quantities and catalog prices.",

                "Revenue contribution analysis identifies "
                "where changes occurred, not proven "
                "business causes.",

                "Contribution percentages may exceed "
                "100% or be negative when segment "
                "movements offset each other.",

                "Only selected leading contributors "
                "are displayed.",

                "Category, country and product "
                "contributions must not be added "
                "together because they describe "
                "the same underlying revenue."

            ])

            if data.get("PartialYear") is True:

                limitations.append(
                    "The 2021 analysis compares January 1 "
                    "to February 20 in both years."
                )

            if growth is None:

                limitations.append(
                    "YoY growth is unavailable when "
                    "previous-period revenue is not positive."
                )

            if revenue_change == 0:

                limitations.append(
                    "Net contribution percentages are "
                    "undefined when total revenue "
                    "change is zero."
                )

    # ==========================================
    # EVIDENCE LIMITATIONS
    # ==========================================

    if evaluation.get("FailedTasks", 0) > 0:

        limitations.append(
            "Some analytical tasks failed. "
            "The available evidence is incomplete."
        )

    if evaluation.get("UnavailableTasks", 0) > 0:

        limitations.append(
            "Some requested results have no usable data."
        )

    if not verified_results:

        limitations.append(
            "Insufficient evidence to generate "
            "business recommendations."
        )

    # ==========================================
    # FINAL COMMENTARY
    # ==========================================

    return {

        "Status": (
            "Generated"
            if observations
            else "Insufficient Data"
        ),

        "Observations": list(
            dict.fromkeys(observations)
        ),

        "Recommendations": list(
            dict.fromkeys(recommendations)
        ),

        "Limitations": list(
            dict.fromkeys(limitations)
        ),

        "EvidenceCoverage": evaluation.get(
            "EvidenceCoverage", 0
        )
    }
