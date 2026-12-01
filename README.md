<div align="center">

# NEXORA GLOBAL ELECTRONICS
### Agentic AI-Powered Sales & Business Intelligence Platform

**From traditional dashboards to conversational business intelligence**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=for-the-badge)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)

![Version](https://img.shields.io/badge/Version-1.0-blue) ![Deployment](https://img.shields.io/badge/Deployment-Local%20Demo-orange)

</div>

## 1. Project Overview

Nexora Global Electronics is a fictional electronics retail business used to demonstrate an end-to-end analytics solution. The project combines data engineering, Power BI reporting and Agentic AI to help business stakeholders understand sales performance, profitability, customer purchasing patterns and revenue changes.

The first phase developed a six-page Power BI dashboard supported by a SQL Server data warehouse. The second phase extends the same data foundation with a natural-language AI assistant that selects approved analytical tools, executes queries, evaluates usable evidence and produces interactive charts and business reports.

[Explore the original Power BI project](https://github.com/Manikanta13226/Nexora-Global-Electronics-Sales-Performance-Revenue-Analytics)

## 2. Business Problems

| Business challenge | Business impact | Proposed solution |
|---|---|---|
| Sales data spread across multiple datasets | Difficult to establish consistent reporting | Centralized SQL Server warehouse |
| Manual dashboard exploration | Business users spend time locating answers | Natural-language analytics assistant |
| Limited visibility into declining revenue | Difficult to prioritize investigation | Category, country and product contribution analysis |
| Unclear product profitability | Difficult to prioritize product portfolios | Revenue, cost, margin and ranking analytics |
| Repeated analytical requests | Analysts must repeat similar reporting work | Reusable analytical tools and automated report generation |
| Incomplete historical periods | Misleading year-over-year comparisons | Comparable-period analysis and partial-year warnings |

## 3. Business Performance at a Glance

Historical dataset: January 2016 – February 20, 2021. Financial values are in USD.

| KPI | Overall result |
|---|---:|
| Estimated sales revenue | $55,755,479.59 |
| Gross profit | $32,662,688.38 |
| Total product cost | $23,092,791.21 |
| Gross profit margin | 58.58% |
| Distinct orders | 26,326 |
| Purchasing customers | 11,887 |
| Units sold | 197,757 |
| Average order value | $2,117.89 |

Revenue is estimated using catalog unit prices and recorded quantities. Gross profit excludes operating expenses and is not net profit.

## 4. Data Engineering Foundation

| Dataset | Records |
|---|---:|
| Sales | 62,884 |
| Customers | 15,266 |
| Products | 2,517 |
| Stores | 67 |
| Exchange rates | 11,215 |
| **Total source records** | **91,949** |

```mermaid
flowchart LR
    A[Five source datasets] --> B[Bronze: Raw data]
    B --> C[Silver: Cleaning and validation]
    C --> D[Gold: Business-ready views]
    D --> E[Power BI dashboards]
    D --> F[Agentic AI analytics]
```

The Bronze layer preserves source records. Silver standardizes data types, validates keys and handles missing values according to business context. Gold exposes reusable analytical views for consistent reporting.

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FACT_SALES : CustomerKey
    DIM_PRODUCTS ||--o{ FACT_SALES : ProductKey
    DIM_STORES ||--o{ FACT_SALES : StoreKey
    DIM_DATE ||--o{ FACT_SALES : OrderDate
```

Conceptual star schema showing the primary analytical dimensions. The fact grain is one order line item.

## 5. Phase I — Traditional Power BI Dashboard

The original solution provides six interactive report pages for management and operational stakeholders.

| Report page | Business purpose |
|---|---|
| Executive Overview | Monitor overall performance and strategic KPIs |
| Sales & Revenue | Explore revenue trends, growth, orders and channel performance |
| Product & Profitability | Compare product categories, brands, costs and margins |
| Customer Intelligence | Understand purchasing behavior, geography and customer segments |
| Store & Channel | Compare physical stores and online channel performance |
| Delivery & Operations | Analyze available delivery lead times and missing delivery records |

<!-- Add your actual screenshots by uploading them to assets/ and uncommenting the following lines. -->
<!-- ![Executive Overview](assets/powerbi-executive-overview.png) -->
<!-- ![Sales and Revenue](assets/powerbi-sales-revenue.png) -->
<!-- ![Product Profitability](assets/powerbi-product-profitability.png) -->
<!-- ![Customer Intelligence](assets/powerbi-customer-intelligence.png) -->
<!-- ![Store and Channel](assets/powerbi-store-channel.png) -->
<!-- ![Delivery and Operations](assets/powerbi-delivery-operations.png) -->

### Why extend the dashboard?

Power BI is effective for visual exploration and recurring reporting. However, users still need to select filters, navigate pages and interpret charts. The AI extension complements Power BI by allowing users to request specific analyses in natural language without manually navigating the report.

## 6. Phase II — Agentic AI Business Intelligence

The Streamlit application provides five workspaces:

| Workspace | Functionality |
|---|---|
| Executive Overview | Eight dynamic KPIs, year selection and revenue charts |
| AI Business Assistant | Natural-language questions, contextual follow-ups, interactive charts and reports |
| Revenue Diagnostics | Direct SQL-based category, country and product contribution analysis |
| Business Reports | Review and download session-generated reports |
| About Platform | Business context, architecture and technology documentation |

<!-- ![AI Executive Overview](assets/ai-executive-overview.png) -->
<!-- ![AI Business Assistant](assets/ai-business-assistant.png) -->
<!-- ![Revenue Diagnostics](assets/ai-revenue-diagnostics.png) -->
<!-- ![Business Reports](assets/ai-business-reports.png) -->

## 7. Previous Solution vs Current Solution

| Capability | Power BI | Agentic AI extension |
|---|---|---|
| User interaction | Slicers, filters and visual exploration | Natural-language questions and structured controls |
| Reporting | Predefined interactive pages | Question-specific analytical results |
| Revenue diagnostics | Manual visual investigation | Ranked positive and negative contributors |
| Follow-up analysis | Change report filters | Session-based analytical context |
| Recommendations | User interprets findings | Rule-based recommendations from verified results |
| Data source | SQL Server Gold layer | Same SQL Server Gold layer |

The two solutions are complementary. The AI assistant does not directly control the Power BI report; both consume the shared warehouse.

## 8. System Architecture

```mermaid
flowchart TD
    U[Business user] --> UI[Streamlit application]
    UI --> R[Hybrid query router]
    R --> F[Deterministic fast path]
    R --> P[Hybrid planner / Ollama Llama 3.2]
    M[Session analytical context] --> P
    F --> X[Approved tool executor]
    P --> X
    X --> K[KPI / Ranking / Growth / Trend / Diagnostics]
    K --> DB[(SQL Server Gold views)]
    DB --> K
    K --> V[Evidence evaluator]
    V --> REP[Deterministic report and commentary]
    REP --> UI
    V --> CH[Plotly visualizations]
    CH --> UI
    DB --> BI[Power BI reporting]
```

### How the agent works

1. The user submits a business question.
2. The router handles supported simple KPI questions through a deterministic fast path; more complex requests use the hybrid planner.
3. The planner selects approved tools and structured arguments rather than generating unrestricted SQL.
4. The executor runs parameterized analytical queries against SQL Server.
5. The evaluator identifies usable results, failed tasks and data-coverage limitations.
6. The report engine formats verified tool outputs and produces rule-based observations and recommendations.
7. Streamlit presents interactive charts, downloadable reports and session-based follow-up context.

Evidence coverage measures the proportion of usable analytical tasks, not AI accuracy or statistical confidence.

## 9. Analytical Capabilities

| Tool | Example question |
|---|---|
| KPI engine | What is the total sales revenue? |
| Product ranking | Show the top five products by revenue. |
| YoY growth | What was revenue growth in 2020? |
| Monthly trend | Analyze monthly revenue trends in 2020. |
| Revenue diagnostics | Which countries contributed to revenue decline in 2020? |
| Context memory | What about gross profit? |

### Example business investigation

**Question:** Why did revenue decline in 2020?

```mermaid
flowchart TD
    Q[Revenue decline question] --> P[Create analytical plan]
    P --> A[Category contribution]
    P --> B[Customer country contribution]
    P --> C[Product contribution]
    A --> D[Evaluate SQL results]
    B --> D
    C --> D
    D --> E[Rank gains and losses]
    E --> F[Business report and investigation recommendations]
```

The agent compares current and prior-period revenue, ranks declining and growing segments, and recommends areas for further investigation. For example, it can suggest reviewing sales volume, product mix and demand in declining categories. These are investigation priorities, not proof of causation. Contributions across dimensions must not be added together.

## 10. Business Value

- **Management:** Consistent executive KPIs and faster access to targeted performance analysis.
- **Sales teams:** Identify high-performing products and declining revenue segments.
- **Marketing teams:** Explore customer geography and prioritize further market investigation.
- **Finance teams:** Review estimated revenue, product costs and gross margins.
- **Data analysts:** Reuse analytical tools and generate structured reports instead of repeatedly writing similar queries.

These are intended benefits; production adoption and measured business impact have not been established.

## 11. Technology Stack

| Technology | Role |
|---|---|
| SQL Server | Medallion data warehouse and analytical views |
| Power BI, Power Query, DAX | Traditional reporting and data modeling |
| Python, Pandas | Data processing and agent orchestration |
| Ollama, Llama 3.2 3B | Local language model and analytical planning |
| PyODBC | SQL Server connectivity |
| Streamlit | Interactive web application |
| Plotly | Dynamic analytical charts |
| Git / GitHub | Version control and source distribution |

## 12. Project Structure

```text
Nexora-Agentic-AI/
├── app.py
├── 28_complete_agent.py
├── database.py
├── kpi_engine.py
├── ranking_engine.py
├── growth_engine.py
├── trend_engine.py
├── root_cause_engine.py
├── fast_path_engine.py
├── query_router.py
├── planner_engine.py
├── executor_engine.py
├── evaluator_engine.py
├── context_memory.py
├── formatter_engine.py
├── commentary_engine.py
├── report_engine.py
├── visualization_engine.py
├── .streamlit/
│   └── config.toml
├── requirements.txt
├── .gitignore
└── README.md
```

## 13. Local Installation

Prerequisites: Python, SQL Server with the Nexora Gold views, Microsoft ODBC Driver 18 for SQL Server, and Ollama.

```bash
git clone https://github.com/Manikanta13226/Nexora-Agentic-AI-Business-Intelligence.git
cd Nexora-Agentic-AI-Business-Intelligence
python -m venv venv
```

Windows CMD:

```cmd
venv\Scripts\activate
python -m pip install -r requirements.txt
ollama pull llama3.2:3b
```

Configure `database.py` for your SQL Server instance and database. The original local configuration uses `GlobalElectronicsDB` and Windows integrated authentication. The warehouse must be provisioned separately using the original data warehouse project; source code alone does not create the database. Review dependencies for compatibility with your host. Start Ollama if it is not already running.

```cmd
python -m streamlit run app.py
```

Open `http://localhost:8501`.

## 14. Security, Limitations and Deployment

- The agent uses approved analytical tools and parameterized filters; it does not accept arbitrary SQL from users.
- Database permissions must be restricted to read-only access before external deployment.
- Authentication and HTTPS are required before remote access. Do not expose SQL Server or Ollama directly to the internet.
- The dataset ends on February 20, 2021; partial-year growth comparisons use comparable periods.
- Revenue contributions are descriptive, not causal. Delivery records do not establish promised delivery dates.
- Reports and analytical context are session-based, not permanently stored.
- Version 1.0 targets a local demonstration. Public cloud deployment is pending.

## 15. Future Enhancements

- Automated anomaly detection and proactive alerts
- RAG integration with business requirements and KPI documentation
- Persistent report storage and role-based access
- Cloud-hosted database and AI runtime
- Authenticated remote access and portfolio integration

## 16. Developer

**Ammuturi Manikanta** — Data Analytics & Business Intelligence

[![GitHub](https://img.shields.io/badge/GitHub-Manikanta13226-181717?style=for-the-badge&logo=github)](https://github.com/Manikanta13226)

---

<div align="center">

**NEXORA INTELLIGENCE v1.0**

Turning business data into accessible, evidence-based insights.

</div>
