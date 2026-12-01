
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import datetime
from importlib import import_module

from visualization_engine import display_visualizations
from context_memory import ContextMemory
from kpi_engine import get_business_kpi
from root_cause_engine import get_root_cause_analysis
from formatter_engine import format_value
from database import execute_query


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Nexora | Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

agent = import_module("28_complete_agent")
run_complete_agent = agent.run_complete_agent


# ==========================================
# PROFESSIONAL UI STYLING
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #f4f7fc;
    color: #14263d;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}

[data-testid="stSidebar"] {
    background-color: #10263d;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #ffffff;
}

[data-testid="stMetric"] {
    background-color: #ffffff;
    border: 1px solid #e1e7ef;
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 2px 6px rgba(15,23,42,0.04);
}

[data-testid="stMetricValue"] {
    color: #10263d;
    font-weight: 700;
    font-size: 27px;
}

[data-testid="stChatMessage"] {
    background-color: #ffffff;
    border: 1px solid #e1e7ef;
    border-radius: 12px;
    padding: 15px;
}

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}

.stDownloadButton > button {
    background-color: #10263d;
    color: white;
    border: none;
    border-radius: 8px;
}

h1, h2, h3 {
    color: #10263d;
}

.nexora-banner {
    background: linear-gradient(
        120deg,
        #10263d,
        #1d4ed8
    );
    color: white;
    padding: 28px;
    border-radius: 14px;
    margin-bottom: 22px;
}

.nexora-banner h2 {
    color: white !important;
    margin: 0;
}

.nexora-banner p {
    color: #dbeafe;
    margin-top: 8px;
    margin-bottom: 0;
}

.nexora-footer {
    text-align: center;
    color: #64748b;
    font-size: 12px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "context_memory" not in st.session_state:
    st.session_state.context_memory = ContextMemory()

if "reports" not in st.session_state:
    st.session_state.reports = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if "diagnostic_result" not in st.session_state:
    st.session_state.diagnostic_result = None


# ==========================================
# DATA LOADING AND CACHING
# ==========================================

@st.cache_data(ttl=300, show_spinner=False)
def load_overview(year=None):

    metrics = [
        "revenue",
        "gross_profit",
        "profit_margin",
        "total_orders",
        "units_sold",
        "total_customers",
        "total_cost",
        "average_order_value"
    ]

    results = {}

    for metric in metrics:

        results[metric] = get_business_kpi(
            metric=metric,
            year=year
        )

    return results


@st.cache_data(ttl=300, show_spinner=False)
def load_yearly_revenue():

    query = """
        SELECT
            YEAR(OrderDate) AS SalesYear,
            SUM(RevenueUSD) AS Revenue
        FROM gold.Fact_Sales
        GROUP BY YEAR(OrderDate)
        ORDER BY YEAR(OrderDate)
    """

    return execute_query(query)


@st.cache_data(ttl=300, show_spinner=False)
def load_category_revenue(year=None):

    query = """
        SELECT
            p.Category,
            SUM(s.RevenueUSD) AS Revenue
        FROM gold.Fact_Sales s
        INNER JOIN gold.Dim_Products p
            ON s.ProductKey = p.ProductKey
    """

    params = ()

    if year is not None:

        query += """
            WHERE YEAR(s.OrderDate) = ?
        """

        params = (year,)

    query += """
        GROUP BY p.Category
        ORDER BY Revenue DESC
    """

    return execute_query(query, params)


# ==========================================
# REPORT STORAGE
# ==========================================

def save_report(question, result):

    if "error" in result:
        return

    report = result.get("Report")

    if not report:
        return

    st.session_state.reports.append({

        "Question": question,

        "CreatedAt": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

        "Status": result.get("Status"),

        "EvidenceCoverage": result.get(
            "EvidenceCoverage", 0
        ),

        "Report": report
    })


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.title("NEXORA")

    st.caption("GLOBAL ELECTRONICS")

    st.divider()

    st.markdown("### Workspace")

    page = st.radio(

        "Navigation",

        [
            "Executive Overview",
            "AI Business Assistant",
            "Revenue Diagnostics",
            "Business Reports",
            "About Platform"
        ],

        label_visibility="collapsed",

        key="navigation"
    )

    st.divider()

    st.markdown("### Technology")

    st.write("SQL Server Data Warehouse")
    st.write("Ollama · Llama 3.2")
    st.write("Hybrid Agentic AI")
    st.write("Medallion Architecture")

    st.divider()

    st.markdown("### Analytical Context")

    context = (
        st.session_state
        .context_memory
        .get_context()
    )

    if context:

        for key, value in context.items():

            label = key.replace(
                "_", " "
            ).title()

            st.write(f"**{label}:** {value}")

    else:

        st.caption("No active analytical context.")

    st.divider()

    if st.button(
        "Clear Conversation",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.session_state.pending_question = None

        st.session_state.context_memory.clear()

        st.rerun()

    st.caption(
        "Historical data: Jan 2016 – Feb 2021"
    )

    st.caption("Nexora Intelligence v1.0")


# ==========================================
# PAGE HEADER
# ==========================================

def page_header(title, description):

    st.title(title)
    st.caption(description)
    st.divider()


# ==========================================
# AI RESULT RENDERER
# ==========================================

def render_result(result, message_id):

    if "error" in result:

        st.error(
            "The analytical request could not be completed."
        )

        st.caption(str(result["error"]))

        return

    plan = result.get("Plan", {})

    route = plan.get(
        "PlanningRoute", "Unknown"
    )

    planning_time = plan.get(
        "PlanningTimeSeconds"
    )

    route_label = {

        "FAST_PATH": "Fast Path",

        "LLM_PLANNER": "Hybrid Planner",

        "DETERMINISTIC": "Rule Based"

    }.get(route, route)

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Evidence Coverage",
        f'{result.get("EvidenceCoverage", 0)}%'
    )

    col2.metric(
        "Analytical Tasks",
        result.get("FormattedTasks", 0)
    )

    col3.metric(
        "Execution Time",
        f'{result.get("ExecutionTimeSeconds", 0)}s'
    )

    col4.metric(
        "Planning Time",
        f"{planning_time:.3f}s"
        if planning_time is not None
        else "N/A"
    )

    col5.metric(
        "Processing Route",
        route_label
    )

    if route == "FAST_PATH":

        st.success(
            "Processed without LLM inference."
        )

    elif route == "LLM_PLANNER":

        st.info(
            "Processed through the hybrid analytical planner."
        )

    st.caption(
        "Evidence coverage measures usable tasks, "
        "not AI prediction accuracy."
    )

    display_visualizations(

        result.get("Evaluation", {}),

        message_id=message_id
    )

    with st.expander("Detailed Business Report"):

        st.text(
            result.get("Report", "")
        )

    with st.expander("AI Analytical Plan"):

        st.json(plan)

    with st.expander("SQL Tool Results"):

        st.json(
            result.get("Execution", {}),
            expanded=False
        )

    st.download_button(

        label="Download Business Report",

        data=result.get("Report", ""),

        file_name=f"Nexora_Report_{message_id}.txt",

        mime="text/plain",

        key=f"download_{message_id}"
    )


# ==========================================
# PAGE 1: EXECUTIVE OVERVIEW
# ==========================================

def executive_overview():

    page_header(

        "Executive Overview",

        "Enterprise sales, revenue and profitability intelligence"
    )

    st.markdown("""
    <div class="nexora-banner">
        <h2>Business Performance Intelligence</h2>
        <p>
            Transform historical sales data into
            measurable business insights.
        </p>
    </div>
    """, unsafe_allow_html=True)

    filter_col, refresh_col = st.columns([4, 1])

    with filter_col:

        selected_year = st.selectbox(

            "Select reporting year",

            [
                "All Years",
                2016, 2017, 2018,
                2019, 2020, 2021
            ]
        )

    with refresh_col:

        st.write("")

        if st.button(
            "Refresh Data",
            use_container_width=True
        ):

            st.cache_data.clear()
            st.rerun()

    year = (
        None
        if selected_year == "All Years"
        else selected_year
    )

    if year == 2021:

        st.warning(
            "2021 data is available only "
            "through February 20."
        )

    try:

        with st.spinner(
            "Loading business performance..."
        ):

            results = load_overview(year)

        metric_layout = [

            ("revenue", "Estimated Revenue"),

            ("gross_profit", "Gross Profit"),

            ("profit_margin", "Profit Margin"),

            ("total_orders", "Total Orders"),

            ("units_sold", "Units Sold"),

            ("total_customers", "Customers"),

            ("total_cost", "Total Product Cost"),

            ("average_order_value", "Average Order Value")
        ]

        for start in range(0, 8, 4):

            columns = st.columns(4)

            for col, item in zip(
                columns,
                metric_layout[start:start + 4]
            ):

                metric, label = item

                data = results[metric]

                col.metric(

                    label,

                    format_value(
                        data.get("Value"),
                        data.get("Unit")
                    )
                )

        st.divider()

        left, right = st.columns([1.2, 1])

        with left:

            st.subheader(
                "Historical Revenue Performance"
            )

            rows = load_yearly_revenue()

            df = pd.DataFrame(rows)

            if not df.empty:

                df["Revenue"] = pd.to_numeric(
                    df["Revenue"]
                )

                df["SalesYear"] = (
                    df["SalesYear"].astype(str)
                )

                df["Coverage"] = df[
                    "SalesYear"
                ].apply(

                    lambda value:

                    "Partial Year"

                    if value == "2021"

                    else "Full Year"
                )

                fig = px.bar(

                    df,

                    x="SalesYear",

                    y="Revenue",

                    color="Coverage",

                    text_auto=".3s",

                    color_discrete_map={

                        "Full Year": "#2563eb",

                        "Partial Year": "#94a3b8"
                    },

                    labels={

                        "SalesYear": "Year",

                        "Revenue": "Revenue (USD)"
                    }
                )

                fig.update_layout(

                    template="plotly_white",

                    height=400,

                    legend_title_text=""
                )

                st.plotly_chart(

                    fig,

                    use_container_width=True,

                    key="overview_yearly_revenue"
                )

                st.caption(
                    "All years shown for historical context. "
                    "2021 is an incomplete year."
                )

        with right:

            st.subheader(
                "Revenue by Product Category"
            )

            rows = load_category_revenue(year)

            df = pd.DataFrame(rows)

            if not df.empty:

                df["Revenue"] = pd.to_numeric(
                    df["Revenue"]
                )

                fig = px.bar(

                    df,

                    x="Revenue",

                    y="Category",

                    orientation="h",

                    color="Revenue",

                    color_continuous_scale="Blues",

                    text_auto=".3s"
                )

                fig.update_yaxes(
                    autorange="reversed"
                )

                fig.update_layout(

                    template="plotly_white",

                    height=400,

                    coloraxis_showscale=False
                )

                st.plotly_chart(

                    fig,

                    use_container_width=True,

                    key="overview_category_revenue"
                )

        st.info(
            "Revenue is estimated from catalog prices "
            "and recorded quantities. "
            "All financial values are in USD."
        )

    except Exception as error:

        st.error(
            "Unable to load the SQL Server dashboard."
        )

        st.caption(str(error))


# ==========================================
# PAGE 2: AI BUSINESS ASSISTANT
# ==========================================

def ai_business_assistant():

    page_header(

        "AI Business Assistant",

        "Ask questions, analyze business performance "
        "and generate evidence-based reports"
    )

    if not st.session_state.messages:

        st.markdown("""
        <div class="nexora-banner">
            <h2>Welcome to Nexora AI</h2>
            <p>
                Your intelligent business analytics assistant.
                Ask a question in natural language.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.subheader("Suggested Questions")

        questions = [

            "What is the total sales revenue?",

            "What is the gross profit?",

            "Show the top 5 products by revenue.",

            "Analyze monthly revenue trends in 2020.",

            "Why did revenue decline in 2020?",

            "Which countries contributed to revenue decline in 2020?"
        ]

        columns = st.columns(2)

        for index, example in enumerate(questions):

            with columns[index % 2]:

                if st.button(

                    example,

                    key=f"example_{index}",

                    use_container_width=True
                ):

                    st.session_state.pending_question = example

                    st.rerun()

    # Display conversation history

    for index, message in enumerate(
        st.session_state.messages
    ):

        with st.chat_message(message["role"]):

            if message["role"] == "assistant":

                if "result" in message:

                    render_result(
                        message["result"],
                        index
                    )

                else:

                    st.text(message["content"])

            else:

                st.text(message["content"])

    # Read typed or suggested question

    typed_question = st.chat_input(

        "Ask a business question...",

        key="nexora_chat_input"
    )

    question = (

        typed_question

        or st.session_state.pending_question
    )

    if not question:

        return

    st.session_state.pending_question = None

    st.session_state.messages.append({

        "role": "user",

        "content": question
    })

    with st.chat_message("user"):

        st.text(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "Analyzing business data..."
        ):

            try:

                context = (
                    st.session_state
                    .context_memory
                    .get_context()
                )

                result = run_complete_agent(

                    question,

                    verbose=False,

                    context=context
                )

                if "error" not in result:

                    st.session_state.context_memory.update(
                        result
                    )

                    save_report(question, result)

            except Exception as error:

                result = {
                    "error": str(error)
                }

    st.session_state.messages.append({

        "role": "assistant",

        "content": result.get(

            "Report",

            result.get("error", "")
        ),

        "result": result
    })

    # Refresh sidebar context and conversation

    st.rerun()


# ==========================================
# PAGE 3: REVENUE DIAGNOSTICS
# ==========================================

def revenue_diagnostics():

    page_header(

        "Revenue Diagnostics",

        "Investigate category, country and product "
        "contributions to revenue changes"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        year = st.selectbox(

            "Comparison Year",

            [2017, 2018, 2019, 2020, 2021],

            index=3
        )

    with col2:

        dimension = st.selectbox(

            "Analysis Dimension",

            ["category", "country", "product"],

            format_func=str.title
        )

    with col3:

        limit = st.selectbox(

            "Number of Contributors",

            [5, 10, 15, 20]
        )

    if st.button(

        "Run Diagnostic Analysis",

        type="primary",

        use_container_width=True
    ):

        with st.spinner(
            "Analyzing revenue contributions..."
        ):

            try:

                data = get_root_cause_analysis(

                    year=year,

                    dimension=dimension,

                    limit=limit
                )

                st.session_state.diagnostic_result = {

                    "Year": year,

                    "Dimension": dimension,

                    "Limit": limit,

                    "Data": data
                }

            except Exception as error:

                st.session_state.diagnostic_result = None

                st.error(
                    "Diagnostic analysis failed."
                )

                st.caption(str(error))

    saved = st.session_state.diagnostic_result

    if saved is None:

        st.info(
            "Select your analysis settings "
            "and run the diagnostic engine."
        )

        return

    if (

        saved["Year"] != year

        or saved["Dimension"] != dimension

        or saved["Limit"] != limit
    ):

        st.info(
            "Settings have changed. "
            "Run the analysis to refresh results."
        )

        return

    data = saved["Data"]

    if data.get("DataAvailable") is False:

        st.warning(
            "No diagnostic data is available."
        )

        return

    evaluation = {

        "VerifiedResults": [

            {

                "Step": 1,

                "Tool": "get_root_cause_analysis",

                "Data": data
            }
        ]
    }

    display_visualizations(

        evaluation,

        message_id="diagnostics"
    )

    st.caption(
        "Diagnostic charts use the direct SQL "
        "analytics engine without LLM inference."
    )

    from formatter_engine import format_root_cause

    report_text = format_root_cause(data)

    with st.expander("Diagnostic Report"):

        st.text(report_text)

    st.download_button(

        "Download Diagnostic Report",

        data=report_text,

        file_name=(
            f"Nexora_Diagnostics_{year}_{dimension}.txt"
        ),

        mime="text/plain",

        key="diagnostic_download"
    )


# ==========================================
# PAGE 4: BUSINESS REPORTS
# ==========================================

def business_reports():

    page_header(

        "Business Reports",

        "Review and download generated AI analytical reports"
    )

    reports = st.session_state.reports

    col1, col2 = st.columns(2)

    col1.metric(
        "Generated Reports",
        len(reports)
    )

    col2.metric(

        "Complete Reports",

        sum(

            report.get("Status") == "Generated"

            for report in reports
        )
    )

    if not reports:

        st.info(
            "No reports generated in this session. "
            "Use the AI Business Assistant to create one."
        )

        return

    if st.button("Clear Report History"):

        st.session_state.reports = []

        st.rerun()

    for index in reversed(range(len(reports))):

        report = reports[index]

        with st.container(border=True):

            st.subheader(report["Question"])

            st.caption(

                f'{report["CreatedAt"]} | '

                f'Status: {report["Status"]} | '

                f'Evidence: {report["EvidenceCoverage"]}%'
            )

            with st.expander("View Business Report"):

                st.text(report["Report"])

            st.download_button(

                "Download Report",

                data=report["Report"],

                file_name=f"Nexora_Report_{index + 1}.txt",

                mime="text/plain",

                key=f"saved_report_{index}"
            )

    st.caption(
        "Reports are stored in the current "
        "Streamlit session. Download them for "
        "permanent storage."
    )


# ==========================================
# PAGE 5: ABOUT PLATFORM
# ==========================================

def about_platform():

    page_header(

        "About Nexora Intelligence",

        "Agentic AI-Powered Sales and Business Intelligence Platform"
    )

    st.markdown("""
    <div class="nexora-banner">
        <h2>NEXORA INTELLIGENCE v1.0</h2>
        <p>
            Combining data engineering, business intelligence
            and Agentic AI.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Business Problem")

    st.write(

        "Traditional dashboards require business users "
        "to manually explore reports and interpret data. "
        "Nexora enables users to ask business questions "
        "and receive analytical results, charts and "
        "evidence-based recommendations."
    )

    st.subheader("System Architecture")

    st.code("""
Business User
     |
Streamlit Application
     |
Hybrid Query Router
     |
Fast Path / AI Planner
     |
Analytical Tool Executor
     |
SQL Server Gold Layer
     |
Evidence Evaluator
     |
Report and Visualization Engine
     |
Business Insights
    """, language="text")

    st.subheader("Technology Stack")

    technology = pd.DataFrame({

        "Technology": [

            "SQL Server",

            "Python",

            "Ollama",

            "Llama 3.2",

            "Streamlit",

            "Plotly",

            "Power BI",

            "Pandas",

            "PyODBC"
        ],

        "Purpose": [

            "Enterprise data warehouse",

            "Analytics and AI orchestration",

            "Local LLM runtime",

            "Natural language planning",

            "Web application interface",

            "Interactive visualizations",

            "Separate business reporting dashboard",

            "Data processing",

            "Database connectivity"
        ]
    })

    st.dataframe(

        technology,

        hide_index=True,

        use_container_width=True
    )

    st.subheader("Analytical Capabilities")

    st.markdown("""
    - Descriptive KPI analytics
    - Product performance ranking
    - Year-over-year growth analysis
    - Monthly trend analysis
    - Revenue contribution diagnostics
    - Conversational analytical memory
    - Hybrid AI planning
    - Evidence-based business recommendations
    - Downloadable analytical reports
    """)

    st.subheader("Project Information")

    st.write(
        "Developer: Ammuturi Manikanta"
    )

    st.write(
        "Project: Nexora Global Electronics"
    )

    st.write(
        "Version: 1.0"
    )

    st.write(
        "Data coverage: January 2016 – February 2021"
    )

    st.subheader("Future Enhancements")

    st.markdown("""
    - Automated anomaly detection
    - Retrieval-Augmented Generation (RAG)
    - Cloud-hosted database and AI services
    - Role-based authentication
    - Persistent report storage
    """)


# ==========================================
# APPLICATION ROUTER
# ==========================================

if page == "Executive Overview":

    executive_overview()

elif page == "AI Business Assistant":

    ai_business_assistant()

elif page == "Revenue Diagnostics":

    revenue_diagnostics()

elif page == "Business Reports":

    business_reports()

elif page == "About Platform":

    about_platform()


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="nexora-footer">
    NEXORA GLOBAL ELECTRONICS |
    Agentic AI Business Intelligence |
    Version 1.0
</div>
""", unsafe_allow_html=True)
