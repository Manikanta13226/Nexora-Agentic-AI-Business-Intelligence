
import streamlit as st
import pandas as pd
import plotly.express as px

from formatter_engine import (
    format_value,
    format_scope,
    METRIC_LABELS
)


# ==========================================
# KPI VISUALIZATION
# ==========================================

def display_kpi(data):

    metric = data.get("Metric")
    label = METRIC_LABELS.get(metric, metric)

    if data.get("DataAvailable") is False:
        st.warning("No matching data found.")
        return

    value = format_value(
        data.get("Value"),
        data.get("Unit")
    )

    st.metric(label=label, value=value)

    st.caption(format_scope(data))


# ==========================================
# PRODUCT RANKING VISUALIZATION
# ==========================================

def display_ranking(data, key_prefix):

    products = data.get("Products", [])

    if not products:
        st.warning("No matching products found.")
        return

    df = pd.DataFrame(products)

    df["Value"] = pd.to_numeric(
        df["Value"]
    )

    metric = data.get("Metric")
    label = METRIC_LABELS.get(metric, metric)

    st.subheader(
        f'{data.get("Ranking", "top").title()} '
        f'Products by {label}'
    )

    fig = px.bar(
        df,
        x="Value",
        y="ProductName",
        orientation="h",
        color="Value",
        color_continuous_scale="Blues",
        labels={
            "Value": label,
            "ProductName": "Product"
        }
    )

    fig.update_yaxes(
        autorange="reversed"
    )

    fig.update_layout(
        template="plotly_white",
        coloraxis_showscale=False,
        height=max(400, len(df) * 45)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=f"{key_prefix}_ranking"
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(format_scope(data))


# ==========================================
# MONTHLY TREND VISUALIZATION
# ==========================================

def display_trend(data, key_prefix):

    monthly_data = data.get("MonthlyData", [])

    if not monthly_data:
        st.warning("No monthly data available.")
        return

    df = pd.DataFrame(monthly_data)

    df["Value"] = pd.to_numeric(
        df["Value"],
        errors="coerce"
    )

    df = df.sort_values("MonthNumber")

    metric = data.get("Metric")
    label = METRIC_LABELS.get(metric, metric)

    st.subheader(f"Monthly {label} Trend")

    fig = px.line(
        df,
        x="Month",
        y="Value",
        markers=True,
        hover_data=["PartialMonth"],
        labels={
            "Value": label,
            "Month": "Month"
        }
    )

    fig.update_traces(
        line_color="#2563eb",
        line_width=3,
        connectgaps=False
    )

    fig.update_layout(
        template="plotly_white",
        height=400
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=f"{key_prefix}_trend"
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(format_scope(data))


# ==========================================
# YOY GROWTH VISUALIZATION
# ==========================================

def display_growth(data, key_prefix):

    unit = data.get("Unit")

    current = data.get("CurrentValue")
    previous = data.get("PreviousValue")
    growth = data.get("GrowthPercentage")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        str(data.get("CurrentYear")),
        format_value(current, unit)
    )

    col2.metric(
        str(data.get("PreviousYear")),
        format_value(previous, unit)
    )

    col3.metric(
        "YoY Growth",
        format_value(growth, "Percentage")
    )

    df = pd.DataFrame({
        "Year": [
            str(data.get("PreviousYear")),
            str(data.get("CurrentYear"))
        ],
        "Value": [
            float(previous) if previous is not None else None,
            float(current) if current is not None else None
        ]
    })

    fig = px.bar(
        df,
        x="Year",
        y="Value",
        color="Year",
        text_auto=".3s",
        color_discrete_sequence=[
            "#94a3b8",
            "#2563eb"
        ]
    )

    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        height=350
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=f"{key_prefix}_growth"
    )

    scope_data = dict(data)
    scope_data["Year"] = data.get("CurrentYear")

    st.caption(format_scope(scope_data))

    if data.get("PartialYear"):

        st.info(
            "Comparing January 1 to February 20 "
            "in both years."
        )


# ==========================================
# CONTRIBUTOR CHART HELPER
# ==========================================

def display_contributors(
    contributors,
    dimension,
    title,
    color,
    chart_key
):

    st.markdown(f"#### {title}")

    if not contributors:

        st.info("No contributors identified.")
        return

    df = pd.DataFrame(contributors)

    numeric_columns = [
        "CurrentRevenue",
        "PreviousRevenue",
        "RevenueChange",
        "GrowthPercentage",
        "ContributionPercentage"
    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Use ProductKey to distinguish products
    # with identical names

    def create_label(row):

        name = str(row.get("Segment"))

        key = row.get("SegmentKey")

        if dimension == "product" and pd.notna(key):

            return f"{name} [ID: {key}]"

        return name

    df["SegmentLabel"] = df.apply(
        create_label,
        axis=1
    )

    df["ChangeLabel"] = df["RevenueChange"].apply(
        lambda value: (
            format_value(value, "USD")
            if pd.notna(value)
            else "Not available"
        )
    )

    fig = px.bar(
        df,
        x="RevenueChange",
        y="SegmentLabel",
        orientation="h",
        text="ChangeLabel",
        hover_data={
            "CurrentRevenue": ":,.2f",
            "PreviousRevenue": ":,.2f",
            "RevenueChange": ":,.2f",
            "GrowthPercentage": ":.2f",
            "ContributionPercentage": ":.2f",
            "ChangeLabel": False
        },
        labels={
            "RevenueChange": "Revenue Change (USD)",
            "SegmentLabel": dimension.capitalize(),
            "CurrentRevenue": "Current Revenue",
            "PreviousRevenue": "Previous Revenue",
            "GrowthPercentage": "YoY Growth (%)",
            "ContributionPercentage": "Share of Net Change (%)"
        }
    )

    fig.update_traces(
        marker_color=color,
        textposition="auto"
    )

    fig.update_yaxes(
        autorange="reversed",
        automargin=True
    )

    fig.update_xaxes(
        tickprefix="$",
        zeroline=True,
        zerolinecolor="#64748b"
    )

    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        height=max(350, len(df) * 45 + 100),
        margin=dict(
            l=20,
            r=30,
            t=20,
            b=40
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=chart_key
    )

    # Detailed contributor table

    table = df[[
        "SegmentLabel",
        "PreviousRevenue",
        "CurrentRevenue",
        "RevenueChange",
        "GrowthPercentage",
        "ContributionPercentage"
    ]].copy()

    table.columns = [
        dimension.capitalize(),
        "Previous Revenue ($)",
        "Current Revenue ($)",
        "Revenue Change ($)",
        "YoY Growth (%)",
        "Net Contribution (%)"
    ]

    st.dataframe(
        table,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Previous Revenue ($)": st.column_config.NumberColumn(
                format="$%.2f"
            ),
            "Current Revenue ($)": st.column_config.NumberColumn(
                format="$%.2f"
            ),
            "Revenue Change ($)": st.column_config.NumberColumn(
                format="$%.2f"
            ),
            "YoY Growth (%)": st.column_config.NumberColumn(
                format="%.2f%%"
            ),
            "Net Contribution (%)": st.column_config.NumberColumn(
                format="%.2f%%"
            )
        }
    )


# ==========================================
# ROOT CAUSE ANALYSIS VISUALIZATION
# ==========================================

def display_root_cause(data, key_prefix):

    if data.get("DataAvailable") is False:

        st.warning(
            "No diagnostic data available."
        )

        return

    dimension = data.get(
        "Dimension", "category"
    )

    year = data.get("Year")
    previous_year = data.get("PreviousYear")

    unit = data.get("Unit", "USD")

    current = data.get("CurrentRevenue")
    previous = data.get("PreviousRevenue")
    change = data.get("RevenueChange")
    growth = data.get("GrowthPercentage")

    status = data.get("Status")

    st.subheader(
        f"Revenue Diagnostic Analysis — "
        f"{dimension.capitalize()}"
    )

    st.caption(
        f"Comparison: {year} vs {previous_year} | "
        f"Segments analyzed: "
        f"{data.get('TotalSegments', 0)}"
    )

    # ==========================================
    # PERFORMANCE KPI CARDS
    # ==========================================

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        f"Revenue {year}",
        format_value(current, unit)
    )

    col2.metric(
        f"Revenue {previous_year}",
        format_value(previous, unit)
    )

    col3.metric(
        "Net Revenue Change",
        format_value(change, unit)
    )

    col4.metric(
        "YoY Growth",
        format_value(growth, "Percentage")
    )

    # ==========================================
    # BUSINESS PERFORMANCE STATUS
    # ==========================================

    if status == "Decline":

        st.error(
            "Revenue Decline Detected — "
            "review negative revenue contributors."
        )

    elif status == "Growth":

        st.success(
            "Revenue Growth Detected — "
            "review positive revenue contributors."
        )

    elif status == "No Net Change":

        st.info(
            "No net revenue change detected."
        )

    if data.get("PartialYear"):

        st.warning(
            "Partial-year comparison: January 1 "
            "to February 20 in both years."
        )

    # ==========================================
    # REVENUE COMPARISON CHART
    # ==========================================

    st.markdown("#### Revenue Comparison")

    comparison_df = pd.DataFrame({

        "Year": [
            str(previous_year),
            str(year)
        ],

        "Revenue": [
            float(previous) if previous is not None else None,
            float(current) if current is not None else None
        ]

    })

    fig = px.bar(
        comparison_df,
        x="Year",
        y="Revenue",
        color="Year",
        text_auto=".3s",
        color_discrete_sequence=[
            "#94a3b8",
            "#2563eb"
        ],
        labels={
            "Revenue": "Estimated Revenue (USD)"
        }
    )

    fig.update_yaxes(
        tickprefix="$"
    )

    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        height=350
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=f"{key_prefix}_comparison"
    )

    # ==========================================
    # NEGATIVE CONTRIBUTORS
    # ==========================================

    negative = data.get(
        "NegativeContributors", []
    )

    display_contributors(
        contributors=negative,
        dimension=dimension,
        title="Negative Revenue Contributors",
        color="#dc2626",
        chart_key=f"{key_prefix}_negative"
    )

    # ==========================================
    # POSITIVE CONTRIBUTORS
    # ==========================================

    positive = data.get(
        "PositiveContributors", []
    )

    display_contributors(
        contributors=positive,
        dimension=dimension,
        title="Positive Revenue Contributors",
        color="#16a34a",
        chart_key=f"{key_prefix}_positive"
    )

    # ==========================================
    # ANALYTICAL LIMITATIONS
    # ==========================================

    with st.expander("Understanding this analysis"):

        st.markdown(
            """
            - Revenue is estimated using catalog prices
              and recorded sales quantities.

            - Negative contributors represent segments
              with declining revenue.

            - Positive contributors represent segments
              with increasing revenue.

            - Contribution percentages may exceed 100%
              or be negative when gains and losses offset.

            - Only selected leading contributors are shown.

            - Category, country and product contributions
              must not be added together.

            - These results identify where revenue changed,
              not the proven causes of those changes.
            """
        )

        if change == 0:

            st.info(
                "Net contribution percentages are "
                "undefined when net revenue change is zero."
            )


# ==========================================
# MAIN VISUALIZATION CONTROLLER
# ==========================================

def display_visualizations(
    evaluation,
    message_id=0
):

    results = evaluation.get(
        "VerifiedResults", []
    )

    if not results:

        st.warning(
            "No usable analytical results."
        )

        return

    for index, task in enumerate(results):

        tool = task.get("Tool")
        data = task.get("Data", {})

        key_prefix = (
            f"message_{message_id}"
            f"_task_{index}"
        )

        with st.container(border=True):

            if tool == "get_business_kpi":

                display_kpi(data)

            elif tool == "get_product_ranking":

                display_ranking(
                    data, key_prefix
                )

            elif tool == "get_monthly_trend":

                display_trend(
                    data, key_prefix
                )

            elif tool == "get_yoy_growth":

                display_growth(
                    data, key_prefix
                )

            elif tool == "get_root_cause_analysis":

                display_root_cause(
                    data, key_prefix
                )

            else:

                st.info(
                    "No visualization is available "
                    "for this analytical tool."
                )

            if (
                data.get("PartialYear")
                and tool not in {
                    "get_root_cause_analysis",
                    "get_yoy_growth"
                }
            ):

                st.warning(
                    "2021 data is available only "
                    "through February 20."
                )
