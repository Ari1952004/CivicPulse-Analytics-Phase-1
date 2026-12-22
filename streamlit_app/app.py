
import streamlit as st
import os
import duckdb
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------------------------
# GLOBAL PLOTLY CHART SETTINGS
# ---------------------------------

import plotly.io as pio

pio.templates["professional"] = pio.templates["plotly_white"]

pio.templates["professional"].layout.update(
    {
        "font": {
    "family": "Arial, sans-serif",
    "size": 14,
    "color": "#14243A"
},
"title": {
    "font": {
        "size": 20,
        "color": "#14243A"
    },
    "x": 0.02,
    "xanchor": "left"
},
"xaxis": {
    "title_font": {
        "size": 15,
        "color": "#14243A"
    },
    "tickfont": {
        "size": 13,
        "color": "#14243A"
    },
    "showgrid": False
},
"yaxis": {
    "title_font": {
        "size": 15,
        "color": "#14243A"
    },
    "tickfont": {
        "size": 13,
        "color": "#14243A"
    },
    "gridcolor": "#CBD5E1"
}
    }
)

pio.templates.default = "professional"

# ---------------------------------
# GLOBAL CHART THEME
# ---------------------------------

px.defaults.template = "plotly_white"

px.defaults.color_discrete_sequence = [
    "#14B8A6",
    "#3B82F6",
    "#F59E0B",
    "#8B5CF6",
    "#EF4444",
    "#64748B"
]

pio.templates["plotly_white"].layout.update(
    margin=dict(
        l=70,
        r=30,
        t=65,
        b=75
    )
    
)

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="CivicPulse Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------------------------
# PROFESSIONAL CIVICPULSE THEME
# ---------------------------------

st.markdown("""
<style>

/* GLOBAL APPLICATION */

.stApp {
    background: #F4F7FB;
    color: #14243A;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

/* MAIN CONTENT */

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 3.5rem;
    padding-left: 3rem;
    padding-right: 3rem;
    max-width: 1550px;
}

/* DASHBOARD SPACING */

div[data-testid="stVerticalBlock"] {
    gap: 1.1rem;
}

div[data-testid="stHorizontalBlock"] {
    gap: 1rem;
}

.stApp hr {
    margin-top: 22px;
    margin-bottom: 22px;
    border-color: #E2E8F0;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #14243A;
    border-right: 1px solid #243B55;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.8rem;
}

[data-testid="stSidebar"] hr {
    border-color: #3B5875;
    margin: 16px 0;
}

[data-testid="stSidebar"] label {
    font-size: 13px !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] div[role="radiogroup"] label {
    padding: 11px 12px;
    border-radius: 9px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #243B55;
}


/* SIDEBAR BRANDING */

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #CBD5E1;
    font-size: 12px;
    letter-spacing: 1px;
}

/* SIDEBAR BRANDING CARD */

[data-testid="stSidebar"] .sidebar-brand {
    background: linear-gradient(135deg, #243B55, #14243A);
    border: 1px solid #3B5875;
    border-radius: 12px;
    padding: 18px 14px;
    margin-bottom: 18px;
}

[data-testid="stSidebar"] .sidebar-brand .brand-name {
    color: #5EEAD4;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
}

[data-testid="stSidebar"] .sidebar-brand .brand-title {
    color: #FFFFFF;
    font-size: 21px;
    font-weight: 800;
    margin-top: 5px;
}

/* GLOBAL FILTERS DESIGN */

[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
    font-size: 17px !important;
    font-weight: 750 !important;
    padding-top: 10px;
    padding-bottom: 8px;
}

[data-testid="stSidebar"] label {
    color: #CBD5E1 !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #243B55 !important;
    border: 1px solid #3B5875 !important;
    border-radius: 8px !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #FFFFFF !important;
}


[data-testid="stSidebar"] [data-testid="stDateInput"] input {
    background-color: #243B55 !important;
    border: 1px solid #3B5875 !important;
    border-radius: 8px !important;
}

/* DATE PICKER - OVERRIDE */

[data-testid="stSidebar"] [data-testid="stDateInput"] input,
[data-testid="stSidebar"] [data-testid="stDateInput"] [data-baseweb="input"] input {
    background: #EAF2F8 !important;
    color: #14243A !important;
    -webkit-text-fill-color: #14243A !important;
    font-weight: 700 !important;
    opacity: 1 !important;
    border: 1px solid #14B8A6 !important;
    border-radius: 8px !important;
}

[data-testid="stSidebar"] [data-testid="stDateInput"] button {
    background: #243B55 !important;
}

[data-testid="stSidebar"] [data-testid="stDateInput"] button svg {
    color: #5EEAD4 !important;
    fill: #5EEAD4 !important;
}

/* DATE INPUT - FINAL STYLING */

[data-testid="stSidebar"] [data-testid="stDateInput"] input {
    background-color: #EAF2F8 !important;
    color: #14243A !important;
    -webkit-text-fill-color: #14243A !important;
    opacity: 1 !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    border: 1px solid #94A3B8 !important;
    border-radius: 8px !important;
}

[data-testid="stSidebar"] [data-testid="stDateInput"] button {
    background-color: #243B55 !important;
    border: 1px solid #3B5875 !important;
    border-radius: 7px !important;
}

[data-testid="stSidebar"] [data-testid="stDateInput"] button svg {
    color: #5EEAD4 !important;
    fill: #5EEAD4 !important;
    stroke: #5EEAD4 !important;
}

/* DATE INPUT PLACEHOLDER */
[data-testid="stSidebar"] [data-testid="stDateInput"] input::placeholder {
    color: #64748B !important;
    opacity: 1 !important;
}


/* SIDEBAR RADIO MENU */

[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 8px;
}

[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 10px 12px;
    transition: all 0.2s ease;
}

/* SIDEBAR MENU SPACING */

[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 10px !important;
    padding-top: 8px;
}

[data-testid="stSidebar"] div[role="radiogroup"] label {
    min-height: 42px;
    display: flex;
    align-items: center;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #243B55 !important;
    border-color: #3B5875 !important;
    transform: translateX(3px);
}

/* HOVER EFFECT */

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #243B55;
    border-color: #3B5875;
}

/* RADIO TEXT */

[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: #E2E8F0 !important;
    font-size: 13px !important;
    font-weight: 600;
}

/* RADIO BUTTON ACCENT */

[data-testid="stSidebar"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] {
    color: #FFFFFF;
}

/* SELECTED SIDEBAR MENU */
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: #0F766E !important;
    border: 1px solid #14B8A6 !important;
    border-radius: 9px;
}

/* SELECTED MENU TEXT */
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
    color: #FFFFFF !important;
    font-weight: 750 !important;
}


[data-testid="stSidebar"] {
    background: #14243A;
    border-right: 1px solid #243B55;
}

[data-testid="stSidebar"] * {
    color: #F8FAFC;
}

[data-testid="stSidebar"] h1 {
    font-size: 25px;
    font-weight: 800;
}

[data-testid="stSidebar"] hr {
    border-color: #334B65;
}

/* PAGE HEADINGS */

.main h1 {
    color: #14243A !important;
    font-size: 32px !important;
    font-weight: 800 !important;
    letter-spacing: -0.8px;
    margin-bottom: 8px;
}

.main h2 {
    color: #14243A !important;
    font-size: 23px !important;
    font-weight: 750 !important;
    margin-top: 25px;
    margin-bottom: 15px;
}

.main h3 {
    color: #243B55 !important;
    font-size: 18px !important;
    font-weight: 700 !important;
}

.main [data-testid="stCaptionContainer"] {
    color: #64748B !important;
    font-size: 13px !important;
}

/* SECTION HEADING DESIGN */

.stApp h2,
.stApp h3 {
    color: #14243A !important;
    letter-spacing: -0.3px;
}

.stApp h2 {
    font-size: 22px !important;
    font-weight: 750 !important;
    margin-top: 24px;
    margin-bottom: 14px;
}

.stApp h3 {
    font-size: 17px !important;
    font-weight: 700 !important;
    margin-top: 18px;
    margin-bottom: 10px;
}

/* CUSTOM DASHBOARD HEADER */

.main-title {
    color: #14243A;
    font-size: 34px;
    font-weight: 800;
    letter-spacing: -1px;
    line-height: 1.25;
    margin-bottom: 8px;
}

.subtitle {
    color: #64748B;
    font-size: 15px;
    font-weight: 500;
    letter-spacing: 0.2px;
    line-height: 1.5;
    margin-bottom: 22px;
}

/* KPI CARDS */

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 4px solid #14B8A6;
    padding: 22px 20px;
    border-radius: 14px;
    box-shadow: 0 4px 14px rgba(20, 36, 58, 0.06);
    transition: all 0.25s ease;
}

div[data-testid="stMetric"]:hover {
    border-top-color: #0F766E;
    box-shadow: 0 8px 22px rgba(20, 36, 58, 0.12);
    transform: translateY(-3px);
}

div[data-testid="stMetricLabel"] {
    color: #64748B;
    font-size: 13px;
    font-weight: 650;
}

div[data-testid="stMetricValue"] {
    color: #14243A;
    font-size: 29px;
    font-weight: 800;
}

div[data-testid="stMetricDelta"] {
    font-size: 12px;
    font-weight: 600;
}

/* KPI CARD SPACING */
div[data-testid="stMetric"] {
    min-height: 125px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}


/* KPI LABEL */
div[data-testid="stMetricLabel"] {
    letter-spacing: 0.3px;
    line-height: 1.5;
}

/* KPI VALUE */
div[data-testid="stMetricValue"] {
    letter-spacing: -0.8px;
    line-height: 1.3;
}



/* CHART CONTAINERS */

.js-plotly-plot .plotly .main-svg {
    border-radius: 10px;
}

.js-plotly-plot .gtitle {
    font-family: 'Inter', 'Segoe UI', sans-serif !important;
    font-weight: 700 !important;
    fill: #14243A !important;
}

/* CHART AXIS LABELS */

.js-plotly-plot .xtick text {
    font-family: 'Arial', sans-serif !important;
    fill: #14243A !important;
    font-size: 11px !important;
    font-weight: 700 !important;
}

.js-plotly-plot .ytick text {
    font-family: 'Arial', sans-serif !important;
    fill: #14243A !important;
    font-size: 13px !important;
    font-weight: 700 !important;
}

.js-plotly-plot .legend text {
    font-family: 'Inter', 'Segoe UI', sans-serif !important;
    fill: #243B55 !important;
}


/* DATA TABLES */

div[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 4px 14px rgba(20, 36, 58, 0.05);
}

div[data-testid="stDataFrame"] [role="grid"] {
    border: none;
}

/* BUTTONS */

.stDownloadButton button,
.stButton button {
    background: linear-gradient(135deg, #0F766E, #14B8A6);
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
    font-size: 14px;
    font-weight: 700;
    box-shadow: 0 3px 10px rgba(20, 184, 166, 0.18);
    transition: all 0.25s ease;
}

.stDownloadButton button:hover,
.stButton button:hover {
    background: linear-gradient(135deg, #115E59, #0F9488);
    color: #FFFFFF;
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(20, 184, 166, 0.25);
    border: none;
}

/* INPUTS */

div[data-baseweb="select"] > div {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 9px;
    transition: all 0.2s ease;
}

div[data-baseweb="select"] > div:hover {
    border-color: #14B8A6;
}

div[data-baseweb="input"] > div {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 9px;
}

div[data-baseweb="input"] > div:focus-within {
    border-color: #14B8A6;
    box-shadow: 0 0 0 2px rgba(20, 184, 166, 0.12);
}

/* ALERTS */

div[data-testid="stAlert"] {
    border-radius: 12px;
    padding: 14px 18px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 3px 10px rgba(20, 36, 58, 0.04);
}

div[data-testid="stAlert"] p {
    font-size: 13px;
    font-weight: 550;
    line-height: 1.6;
}

/* DIVIDERS */

hr {
    border-color: #E2E8F0;
}

/* FOOTER SPACE */

footer {
    visibility: hidden;
}

/* DATE INPUT - STREAMLIT 1.68.0 */

[data-testid="stSidebar"] .st-key-global_request_date [data-testid="stDateInputField"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
}

[data-testid="stSidebar"] .st-key-global_request_date [data-testid="stDateInputField"] * {
    color: #14243A !important;
    -webkit-text-fill-color: #14243A !important;
    font-weight: 700 !important;
}

[data-testid="stSidebar"] .st-key-global_request_date [data-testid="stDateInputField"] button {
    background-color: #243B55 !important;
}

/* SECTION HEADING POLISH */

[data-testid="stMain"] h2 {
    color: #243B55 !important;
    font-size: 21px !important;
    font-weight: 750 !important;
    letter-spacing: -0.3px;
    margin-top: 24px;
    margin-bottom: 16px;
}

/* CHART AXIS TITLES */

.js-plotly-plot .xtitle,
.js-plotly-plot .ytitle {
    fill: #14243A !important;
    font-family: Arial, sans-serif !important;
    font-size: 15px !important;
    font-weight: 700 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------
# DATABASE CONNECTION
# ---------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

try:
    DEMO_MODE = str(
        st.secrets.get("DEMO_MODE", "false")
    ).lower() == "true"
except Exception:
    DEMO_MODE = False

if DEMO_MODE:
    DB_PATH = PROJECT_ROOT / "data" / "analytics_demo.duckdb"
else:
    DB_PATH = (
        PROJECT_ROOT
        / "Loaded 12 moths of data"
        / "database"
        / "analytics.duckdb"
    )

@st.cache_resource
def get_connection():
    return duckdb.connect(str(DB_PATH), read_only=True)

@st.cache_data(ttl=300)
def load_data():
    con = get_connection()

    data = con.execute(
        "SELECT * FROM monthly_data"
    ).fetchdf()

    return data

# ---------------------------------
# SIDEBAR
# ---------------------------------


st.sidebar.title("🏢 CivicPulse")
st.sidebar.caption("SERVICE ANALYTICS PLATFORM")

st.sidebar.divider()

st.sidebar.subheader("Dashboard Navigation")

pages = [
    "Executive Summary",
    "Weekly Request Position",
    "Volume & Backlog",
    "Completion Time",
    "Contract Compliance",
    "Emergencies",
    "Penalty Exposure & Cap",
    "What Drives Exposure",
    "On-Hold Analysis",
    "Monthly Site Statement",
    "Breach Explorer",
    "Data Quality & Reconciliation"
]

selected_page = st.sidebar.radio(
    "Select Dashboard",
    pages,
    index=0
)

if selected_page not in [
    "Executive Summary",
    "Monthly Site Statement",
    "Weekly Request Position",
    "Volume & Backlog",
    "Completion Time",
    "Contract Compliance",
    "Emergencies",
    "Penalty Exposure & Cap",
    "What Drives Exposure",
    "On-Hold Analysis",
    "Breach Explorer",
    "Data Quality & Reconciliation"
]:
    st.title(selected_page)
    st.info("This dashboard page is under development.")
    st.caption("Data integration and visualizations will be added in upcoming steps.")
    st.stop()


# MONTHLY SITE STATEMENT PAGE

if selected_page == "Monthly Site Statement":

    st.markdown(
    '<div class="main-title">Monthly Site Statement</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Monthly service request performance by site'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    # Load available months and sites
    statement_df = con.execute("""
        SELECT *
        FROM monthly_data
    """).fetchdf()

    statement_df.columns = statement_df.columns.str.strip()

    statement_df["RAISED_ON"] = pd.to_datetime(
        statement_df["RAISED_ON"],
        errors="coerce",
        dayfirst=True
    )

    statement_df["MONTH"] = (
        statement_df["RAISED_ON"].dt.strftime("%b %Y")
    )

    statement_df["IS_COMPLETED"] = (
        statement_df["STATUS"]
        .astype(str)
        .str.upper()
        .str.contains("COMPLETED")
    )

    # Filters
    col1, col2 = st.columns(2)

    with col1:
        selected_month = st.selectbox(
            "Select Month",
            sorted(statement_df["MONTH"].dropna().unique())
        )

    with col2:
        available_sites = sorted(
            statement_df["SITE"].dropna().unique()
        )

        selected_site = st.selectbox(
            "Select Site",
            ["All Sites"] + available_sites
        )

    # Apply filters
    filtered_statement = statement_df[
        statement_df["MONTH"] == selected_month
    ]

    if selected_site != "All Sites":
        filtered_statement = filtered_statement[
            filtered_statement["SITE"] == selected_site
        ]

    # Calculate KPIs
    total_requests = len(filtered_statement)

    completed_requests = int(
        filtered_statement["IS_COMPLETED"].sum()
    )

    pending_requests = total_requests - completed_requests

    completion_rate = (
        completed_requests / total_requests * 100
        if total_requests > 0 else 0
    )

    # KPI Cards
    st.subheader("Monthly Performance")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Requests", f"{total_requests:,}")
    k2.metric("Completed", f"{completed_requests:,}")
    k3.metric("Pending", f"{pending_requests:,}")
    k4.metric("Completion Rate", f"{completion_rate:.1f}%")

    
    # DETAILED STATEMENT

    st.subheader("Site-wise Monthly Statement")

    site_statement = (
        filtered_statement.groupby("SITE")
        .agg(
            total_requests=("SITE", "count"),
            completed_requests=("IS_COMPLETED", "sum")
        )
        .reset_index()
    )

    site_statement["pending_requests"] = (
        site_statement["total_requests"]
        - site_statement["completed_requests"]
    )

    site_statement["completion_rate"] = (
        site_statement["completed_requests"]
        / site_statement["total_requests"] * 100
    ).round(1)

    # SITE-WISE PERFORMANCE BAR CHART

    st.subheader("Site-wise Request Performance")

    chart_data = site_statement.melt(
        id_vars="SITE",
        value_vars=[
            "total_requests",
            "completed_requests",
            "pending_requests"
        ],
        var_name="Request Type",
        value_name="Request Count"
    )

    fig = px.bar(
        chart_data,
        x="SITE",
        y="Request Count",
        color="Request Type",
        barmode="group",
        title=f"Site Performance - {selected_month}",
        color_discrete_map={
            "total_requests": "#14243A",
            "completed_requests": "#14B8A6",
            "pending_requests": "#F59E0B"
        },
        template="plotly_white",
        text_auto=True
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(
            family="Arial",
            size=11,
            color="#14243A"
        ),
        cliponaxis=False,
        marker_line_width=0
    )

    fig.update_layout(
        height=520,
        bargap=0.22,
        bargroupgap=0.08,
        title=dict(
            font=dict(size=20, color="#14243A", family="Arial"),
            x=0.02
        ),
        xaxis=dict(
            title="Site",
            tickangle=-45,
            tickfont=dict(size=11, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Request Count",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            gridcolor="#E2E8F0",
            rangemode="tozero"
        ),
        legend=dict(
            title="Request Type",
            orientation="v",
            x=1.02,
            y=1,
            font=dict(size=11, color="#14243A")
        ),
        margin=dict(
            l=70,
            r=190,
            t=80,
            b=110
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="monthly_site_performance_chart"
    )

    # STATEMENT TABLE

    st.subheader("Detailed Site Statement")

    st.dataframe(
        site_statement,
        width="stretch",
        hide_index=True
    )

     # DOWNLOAD MONTHLY SITE STATEMENT

    csv_data = site_statement.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Monthly Statement (CSV)",
        data=csv_data,
        file_name=f"Monthly_Site_Statement_{selected_month.replace(' ', '_')}.csv",
        mime="text/csv"
    )

    st.stop()

    # WEEKLY REQUEST POSITION PAGE

if selected_page == "Weekly Request Position":

    st.markdown(
    '<div class="main-title">Weekly Request Position</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Weekly service request performance overview'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    weekly_df = con.execute("""
        SELECT *
        FROM monthly_data
    """).fetchdf()

    weekly_df.columns = weekly_df.columns.str.strip()

    weekly_df["RAISED_ON"] = pd.to_datetime(
        weekly_df["RAISED_ON"],
        errors="coerce",
        dayfirst=True
    )

    weekly_df = weekly_df.dropna(subset=["RAISED_ON"])

    # Create week start date
    weekly_df["WEEK_START"] = (
    weekly_df["RAISED_ON"]
    - pd.to_timedelta(
        weekly_df["RAISED_ON"].dt.day_of_week,
        unit="D"
    )
).dt.normalize()

    weekly_df["IS_COMPLETED"] = (
        weekly_df["STATUS"]
        .astype(str)
        .str.upper()
        .str.contains("COMPLETED")
    )

    # WEEK FILTER
    available_weeks = sorted(weekly_df["WEEK_START"].unique())

    selected_week = st.selectbox(
        "Select Week",
        available_weeks,
        format_func=lambda x: pd.Timestamp(x).strftime("%d %b %Y")
    )

    filtered_week = weekly_df[
        weekly_df["WEEK_START"] == selected_week
    ]

    # WEEKLY KPIs
    total_requests = len(filtered_week)
    completed_requests = int(filtered_week["IS_COMPLETED"].sum())
    pending_requests = total_requests - completed_requests

    completion_rate = (
        completed_requests / total_requests * 100
        if total_requests > 0 else 0
    )

    st.subheader("Weekly Performance")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Requests", f"{total_requests:,}")
    k2.metric("Completed", f"{completed_requests:,}")
    k3.metric("Pending", f"{pending_requests:,}")
    k4.metric("Completion Rate", f"{completion_rate:.1f}%")

        # WEEKLY REQUEST TREND

    st.subheader("Weekly Request Trend")

    weekly_trend = (
        weekly_df.groupby("WEEK_START")
        .agg(
            total_requests=("WEEK_START", "count"),
            completed_requests=("IS_COMPLETED", "sum")
        )
        .reset_index()
    )

    weekly_trend["pending_requests"] = (
        weekly_trend["total_requests"]
        - weekly_trend["completed_requests"]
    )

    
    fig = px.line(
        weekly_trend,
        x="WEEK_START",
        y=["total_requests", "completed_requests", "pending_requests"],
        markers=True,
        title="Week-wise Request Volume",
        labels={
            "WEEK_START": "Week Starting",
            "value": "Request Count",
            "variable": "Request Type"
        },
        color_discrete_map={
            "total_requests": "#172B4D",
            "completed_requests": "#0F766E",
            "pending_requests": "#F59E0B"
        },
        template="plotly_white"
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(
            size=8,
            line=dict(color="#FFFFFF", width=1.5)
        ),
        cliponaxis=False,
        hovertemplate=(
            "<b>%{x|%d %b %Y}</b><br>"
            "%{fullData.name}: %{y:,}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=520,
        margin=dict(
            l=75,
            r=200,
            t=90,
            b=75
        ),

        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",

        font=dict(
            family="Arial",
            size=13,
            color="#172B4D"
        ),

        title=dict(
            font=dict(size=19, color="#172B4D"),
            x=0.02
        ),

        # REQUEST TYPE - RIGHT SIDE
        legend=dict(
            title="Request Type",
            orientation="v",
            x=1.02,
            y=1,
            xanchor="left",
            yanchor="top",
            font=dict(size=12),
            bgcolor="#FFFFFF",
            borderwidth=0
        ),

        xaxis=dict(
            title="Week Starting",
            showgrid=False,
            tickfont=dict(size=11, color="#172B4D"),
            automargin=True
        ),

        yaxis=dict(
            title="Request Count",
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=False,
            range=[
                0,
                weekly_trend[
                    ["total_requests", "completed_requests", "pending_requests"]
                ].max().max() * 1.20
            ]
        ),

        hoverlabel=dict(
            bgcolor="#172B4D",
            font=dict(color="#FFFFFF")
        )
    )
    st.plotly_chart(fig, width="stretch")


        # SITE-WISE WEEKLY PERFORMANCE

    st.subheader("Site-wise Weekly Performance")

    site_weekly = (
        filtered_week.groupby("SITE")
        .agg(
            total_requests=("SITE", "count"),
            completed_requests=("IS_COMPLETED", "sum")
        )
        .reset_index()
    )

    site_weekly["pending_requests"] = (
        site_weekly["total_requests"]
        - site_weekly["completed_requests"]
    )

    site_weekly = site_weekly.sort_values(
        "total_requests",
        ascending=False
    ).head(10)

    site_weekly_chart = site_weekly.melt(
        id_vars="SITE",
        value_vars=[
            "total_requests",
            "completed_requests",
            "pending_requests"
        ],
        var_name="Request Type",
        value_name="Request Count"
    )

    
    fig = px.bar(
        site_weekly_chart,
        x="SITE",
        y="Request Count",
        color="Request Type",
        barmode="group",
        title="Top 10 Sites - Weekly Performance",
        color_discrete_map={
            "total_requests": "#172B4D",
            "completed_requests": "#0F766E",
            "pending_requests": "#F59E0B"
        },
        template="plotly_white"
    )

    fig.update_traces(
        marker_line_width=0,
        opacity=0.92,
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Request Type: %{fullData.name}<br>"
            "Requests: %{y:,}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=480,
        bargap=0.25,
        bargroupgap=0.10,
        margin=dict(l=65, r=190, t=85, b=100),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=13,
            color="#172B4D"
        ),
        title=dict(
            font=dict(size=19, color="#172B4D"),
            x=0.02
        ),
        legend=dict(
            title="Request Type",
            orientation="v",
            x=1.02,
            y=1,
            xanchor="left",
            yanchor="top",
            font=dict(size=11)
        ),
        xaxis=dict(
            title="Site",
            tickangle=-30,
            tickfont=dict(size=11, color="#172B4D"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Request Count",
            tickfont=dict(size=12, color="#172B4D"),
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=False
        )
    )

    st.plotly_chart(fig, width="stretch")


        # WEEKLY REQUEST DETAILS TABLE

    st.subheader("Weekly Request Details")

    display_columns = [
        "REQ_NO",
        "RAISED_ON",
        "COMPLETED_ON",
        "SITE",
        "CATEGORY",
        "STATUS",
        "PRIORITY"
    ]

    available_columns = [
        col for col in display_columns
        if col in filtered_week.columns
    ]

    weekly_details = filtered_week[available_columns].copy()

    weekly_details = weekly_details.sort_values(
        "RAISED_ON",
        ascending=False
    )

    st.dataframe(
        weekly_details,
        width="stretch",
        hide_index=True
    )

        # DOWNLOAD WEEKLY REPORT

    csv_data = weekly_details.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Weekly Report (CSV)",
        data=csv_data,
        file_name=f"Weekly_Request_Report_{pd.Timestamp(selected_week).strftime('%Y_%m_%d')}.csv",
        mime="text/csv"
    )

    st.caption(
        f"Total records displayed: {len(weekly_details):,}"
    )

    st.stop()

    # VOLUME & BACKLOG PAGE

if selected_page == "Volume & Backlog":

    st.markdown(
    '<div class="main-title">Volume & Backlog</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Service request volume and pending backlog analysis'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    volume_df = con.execute("""
        SELECT *
        FROM monthly_data
    """).fetchdf()

    volume_df.columns = volume_df.columns.str.strip()

    volume_df["RAISED_ON"] = pd.to_datetime(
        volume_df["RAISED_ON"],
        errors="coerce",
        dayfirst=True
    )

    volume_df = volume_df.dropna(subset=["RAISED_ON"])

    volume_df["MONTH"] = (
        volume_df["RAISED_ON"].dt.to_period("M").astype(str)
    )

    volume_df["IS_COMPLETED"] = (
        volume_df["STATUS"]
        .astype(str)
        .str.upper()
        .str.contains("COMPLETED")
    )

    volume_df["IS_PENDING"] = ~volume_df["IS_COMPLETED"]

    # FILTERS

    col1, col2 = st.columns(2)

    with col1:
        available_months = sorted(volume_df["MONTH"].unique())

        selected_month = st.selectbox(
            "Select Month",
            ["All Months"] + available_months
        )

    with col2:
        available_sites = sorted(
            volume_df["SITE"].dropna().unique()
        )

        selected_site = st.selectbox(
            "Select Site",
            ["All Sites"] + available_sites
        )

    filtered_volume = volume_df.copy()

    if selected_month != "All Months":
        filtered_volume = filtered_volume[
            filtered_volume["MONTH"] == selected_month
        ]

    if selected_site != "All Sites":
        filtered_volume = filtered_volume[
            filtered_volume["SITE"] == selected_site
        ]

    # KPI CALCULATIONS

    total_requests = len(filtered_volume)

    completed_requests = int(
        filtered_volume["IS_COMPLETED"].sum()
    )

    pending_requests = int(
        filtered_volume["IS_PENDING"].sum()
    )

    backlog_rate = (
        pending_requests / total_requests * 100
        if total_requests > 0 else 0
    )

    # KPI CARDS

    st.subheader("Volume & Backlog Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Requests", f"{total_requests:,}")
    k2.metric("Completed Requests", f"{completed_requests:,}")
    k3.metric("Pending Backlog", f"{pending_requests:,}")
    k4.metric("Backlog Rate", f"{backlog_rate:.1f}%")

        # MONTHLY REQUEST VOLUME TREND

    st.subheader("Monthly Request Volume Trend")

    monthly_trend = (
        filtered_volume.groupby("MONTH")
        .agg(
            total_requests=("MONTH", "count"),
            completed_requests=("IS_COMPLETED", "sum"),
            pending_requests=("IS_PENDING", "sum")
        )
        .reset_index()
    )

    monthly_trend = monthly_trend.sort_values("MONTH")

    monthly_trend_chart = monthly_trend.melt(
        id_vars="MONTH",
        value_vars=[
            "total_requests",
            "completed_requests",
            "pending_requests"
        ],
        var_name="Request Type",
        value_name="Request Count"
    )

    fig = px.line(
        monthly_trend_chart,
        x="MONTH",
        y="Request Count",
        color="Request Type",
        markers=True,
        title="Monthly Requests, Completed & Pending",
        color_discrete_map={
            "total_requests": "#172B4D",
            "completed_requests": "#0F766E",
            "pending_requests": "#F59E0B"
        },
        template="plotly_white"
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(
            size=9,
            line=dict(color="#FFFFFF", width=1.5)
        ),
        cliponaxis=False,
        hovertemplate=(
            "<b>%{x}</b><br>"
            "%{fullData.name}: %{y:,}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=480,
        margin=dict(l=70, r=200, t=85, b=75),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=13,
            color="#172B4D"
        ),
        title=dict(
            font=dict(size=19, color="#172B4D"),
            x=0.02
        ),
        legend=dict(
            title="Request Type",
            orientation="v",
            x=1.02,
            y=1,
            xanchor="left",
            yanchor="top",
            font=dict(size=11),
            bgcolor="#FFFFFF"
        ),
        xaxis=dict(
            title="Month",
            showgrid=False,
            tickfont=dict(size=11, color="#172B4D"),
            automargin=True
        ),
        yaxis=dict(
            title="Request Count",
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=False,
            rangemode="tozero",
            automargin=True
        ),
        hoverlabel=dict(
            bgcolor="#172B4D",
            font=dict(color="#FFFFFF")
        )
    )


    st.plotly_chart(fig, width="stretch")

        # SITE-WISE BACKLOG ANALYSIS

    st.subheader("Site-wise Backlog Analysis")

    site_backlog = (
        filtered_volume.groupby("SITE")
        .agg(
            total_requests=("SITE", "count"),
            completed_requests=("IS_COMPLETED", "sum"),
            pending_requests=("IS_PENDING", "sum")
        )
        .reset_index()
    )

    site_backlog = site_backlog.sort_values(
        "pending_requests",
        ascending=False
    ).head(10)

    site_backlog_chart = site_backlog.melt(
        id_vars="SITE",
        value_vars=[
            "completed_requests",
            "pending_requests"
        ],
        var_name="Request Status",
        value_name="Request Count"
    )

    
    fig = px.bar(
        site_backlog_chart,
        x="SITE",
        y="Request Count",
        color="Request Status",
        barmode="group",
        title="Top 10 Sites by Pending Backlog",
        color_discrete_map={
            "completed_requests": "#0F766E",
            "pending_requests": "#F59E0B"
        },
        text="Request Count",
        template="plotly_white"
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(
            family="Arial",
            size=11,
            color="#172B4D"
        ),
        marker_line_width=0,
        cliponaxis=False
    )

    fig.update_layout(
        height=480,
        bargap=0.25,
        bargroupgap=0.10,
        margin=dict(l=65, r=190, t=85, b=100),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=13,
            color="#172B4D"
        ),
        title=dict(
            font=dict(size=19, color="#172B4D"),
            x=0.02
        ),
        legend=dict(
            title="Request Status",
            orientation="v",
            x=1.02,
            y=1,
            xanchor="left",
            yanchor="top"
        ),
        xaxis=dict(
            title="Site",
            tickangle=-30,
            tickfont=dict(size=11, color="#172B4D"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Request Count",
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=False
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="site_pending_backlog_chart"
    )


        # BACKLOG DETAILS TABLE

    st.subheader("Detailed Backlog Report")

    backlog_details = (
        filtered_volume.groupby("SITE")
        .agg(
            total_requests=("SITE", "count"),
            completed_requests=("IS_COMPLETED", "sum"),
            pending_requests=("IS_PENDING", "sum")
        )
        .reset_index()
    )

    backlog_details["backlog_rate"] = (
        backlog_details["pending_requests"]
        / backlog_details["total_requests"] * 100
    ).round(1)

    backlog_details = backlog_details.sort_values(
        "pending_requests",
        ascending=False
    )

    st.dataframe(
        backlog_details,
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Total sites displayed: {len(backlog_details):,}"
    )

        # DOWNLOAD BACKLOG REPORT

    csv_data = backlog_details.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Backlog Report (CSV)",
        data=csv_data,
        file_name="Volume_Backlog_Report.csv",
        mime="text/csv"
    )

    st.stop()

    # COMPLETION TIME PAGE

if selected_page == "Completion Time":

    st.markdown(
    '<div class="main-title">Completion Time Analysis</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Analyse service request completion duration'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    completion_df = con.execute("""
        SELECT *
        FROM monthly_data
    """).fetchdf()

    completion_df.columns = completion_df.columns.str.strip()

    completion_df["RAISED_ON"] = pd.to_datetime(
        completion_df["RAISED_ON"],
        errors="coerce",
        dayfirst=True
    )

    completion_df["COMPLETED_ON"] = pd.to_datetime(
        completion_df["COMPLETED_ON"],
        errors="coerce",
        dayfirst=True
    )

    # KEEP VALID COMPLETED REQUESTS

    completion_df = completion_df[
        completion_df["COMPLETED_ON"].notna()
        & completion_df["RAISED_ON"].notna()
    ].copy()

    completion_df["COMPLETION_DAYS"] = (
        completion_df["COMPLETED_ON"]
        - completion_df["RAISED_ON"]
    ).dt.total_seconds() / 86400

    completion_df = completion_df[
        completion_df["COMPLETION_DAYS"] >= 0
    ].copy()

    # FILTERS

    col1, col2 = st.columns(2)

    with col1:
        available_sites = sorted(
            completion_df["SITE"].dropna().unique()
        )

        selected_site = st.selectbox(
            "Select Site",
            ["All Sites"] + available_sites
        )

    with col2:
        available_categories = sorted(
            completion_df["CATEGORY"].dropna().unique()
        )

        selected_category = st.selectbox(
            "Select Category",
            ["All Categories"] + available_categories
        )

    filtered_completion = completion_df.copy()

    if selected_site != "All Sites":
        filtered_completion = filtered_completion[
            filtered_completion["SITE"] == selected_site
        ]

    if selected_category != "All Categories":
        filtered_completion = filtered_completion[
            filtered_completion["CATEGORY"] == selected_category
        ]

    # KPI CALCULATIONS

    total_completed = len(filtered_completion)

    avg_days = (
        filtered_completion["COMPLETION_DAYS"].mean()
        if total_completed > 0 else 0
    )

    median_days = (
        filtered_completion["COMPLETION_DAYS"].median()
        if total_completed > 0 else 0
    )

    max_days = (
        filtered_completion["COMPLETION_DAYS"].max()
        if total_completed > 0 else 0
    )

    # KPI CARDS

    st.subheader("Completion Time Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Completed Requests", f"{total_completed:,}")
    k2.metric("Average Completion", f"{avg_days:.1f} days")
    k3.metric("Median Completion", f"{median_days:.1f} days")
    k4.metric("Maximum Completion", f"{max_days:.1f} days")

        # COMPLETION TIME DISTRIBUTION

    st.subheader("Completion Time Distribution")

    
    fig = px.histogram(
        filtered_completion,
        x="COMPLETION_DAYS",
        nbins=30,
        title="Distribution of Request Completion Days",
        labels={
            "COMPLETION_DAYS": "Completion Time (Days)",
            "count": "Number of Requests"
        },
        color_discrete_sequence=["#0F766E"],
        template="plotly_white"
    )

    fig.update_traces(
        marker=dict(
            line=dict(
                color="#FFFFFF",
                width=1
            )
        ),
        opacity=0.88,
        hovertemplate=(
            "Completion Days: %{x}<br>"
            "Number of Requests: %{y:,}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=440,
        margin=dict(l=70, r=35, t=75, b=70),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=13,
            color="#172B4D"
        ),
        title=dict(
            font=dict(size=19, color="#172B4D"),
            x=0.02
        ),
        xaxis=dict(
            title="Completion Time (Days)",
            showgrid=False,
            tickfont=dict(size=11, color="#172B4D"),
            automargin=True
        ),
        yaxis=dict(
            title="Number of Requests",
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=False
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="completion_days_histogram"
    )

        # SITE-WISE AVERAGE COMPLETION TIME

    
    st.subheader("Site-wise Average Completion Time")

    site_completion = (
        filtered_completion.groupby("SITE")
        .agg(
            avg_completion_days=("COMPLETION_DAYS", "mean"),
            total_completed=("COMPLETION_DAYS", "count")
        )
        .reset_index()
    )

    site_completion["avg_completion_days"] = (
        site_completion["avg_completion_days"].round(1)
    )

    site_completion = site_completion.sort_values(
        "avg_completion_days",
        ascending=False
    ).head(10)

    fig = px.bar(
        site_completion,
        x="SITE",
        y="avg_completion_days",
        hover_data=["total_completed"],
        title="Top 10 Sites by Average Completion Time",
        labels={
            "SITE": "Site",
            "avg_completion_days": "Average Completion (Days)",
            "total_completed": "Completed Requests"
        },
        color="avg_completion_days",
        color_continuous_scale=["#14B8A6", "#14243A"],
        text="avg_completion_days",
        template="plotly_white"
    )

    fig.update_traces(
        texttemplate="%{text:.1f}",
        textposition="outside",
        textfont=dict(size=12, color="#172B4D"),
        marker_line_color="#FFFFFF",
        marker_line_width=1,
        cliponaxis=False,
        hovertemplate=(
            "Site: %{x}<br>"
            "Average Completion: %{y:.1f} days<br>"
            "Completed Requests: %{customdata[0]:,}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=460,
        margin=dict(l=70, r=35, t=75, b=90),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="Arial", size=13, color="#172B4D"),
        title=dict(font=dict(size=19, color="#172B4D"), x=0.02),
        coloraxis_showscale=False,
        xaxis=dict(
            title="Site",
            tickangle=-30,
            tickfont=dict(size=11, color="#172B4D"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Average Completion (Days)",
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=False
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="site_avg_completion_chart"
    )

    # COMPLETION TIME DETAILS TABLE

    st.subheader("Detailed Completion Time Report")

    completion_details = filtered_completion[
        [
            "REQ_NO",
            "SITE",
            "CATEGORY",
            "PRIORITY",
            "RAISED_ON",
            "COMPLETED_ON",
            "COMPLETION_DAYS"
        ]
    ].copy()

    completion_details["COMPLETION_DAYS"] = (
        completion_details["COMPLETION_DAYS"].round(2)
    )

    completion_details = completion_details.sort_values(
        "COMPLETION_DAYS",
        ascending=False
    )

    st.dataframe(
        completion_details,
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Total completed requests displayed: {len(completion_details):,}"
    )

    # DOWNLOAD COMPLETION TIME REPORT

    csv_data = completion_details.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Completion Report (CSV)",
        data=csv_data,
        file_name="Completion_Time_Report.csv",
        mime="text/csv"
    )

    st.stop()

# CONTRACT COMPLIANCE PAGE

if selected_page == "Contract Compliance":

    st.markdown(
    '<div class="main-title">Contract Compliance</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Site-wise contract performance overview'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    contract_df = con.execute("""
        SELECT *
        FROM monthly_data
    """).fetchdf()

    contract_df.columns = contract_df.columns.str.strip()

    # FILTERS

    col1, col2 = st.columns(2)

    with col1:
        available_sites = sorted(
            contract_df["SITE"].dropna().unique()
        )

        selected_site = st.selectbox(
            "Select Site",
            ["All Sites"] + available_sites
        )

    with col2:
        available_categories = sorted(
            contract_df["CATEGORY"].dropna().unique()
        )

        selected_category = st.selectbox(
            "Select Category",
            ["All Categories"] + available_categories
        )

    filtered_contract = contract_df.copy()

    if selected_site != "All Sites":
        filtered_contract = filtered_contract[
            filtered_contract["SITE"] == selected_site
        ]

    if selected_category != "All Categories":
        filtered_contract = filtered_contract[
            filtered_contract["CATEGORY"] == selected_category
        ]

    # OPERATIONAL OVERVIEW

    total_requests = len(filtered_contract)

    completed_requests = (
        filtered_contract["STATUS"]
        .astype(str)
        .str.upper()
        .str.contains("COMPLETED")
        .sum()
    )

    pending_requests = total_requests - completed_requests

    completion_rate = (
        completed_requests / total_requests * 100
        if total_requests > 0 else 0
    )

    st.subheader("Contract Performance Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Requests", f"{total_requests:,}")
    k2.metric("Completed", f"{completed_requests:,}")
    k3.metric("Pending", f"{pending_requests:,}")
    k4.metric("Completion Rate", f"{completion_rate:.1f}%")

    st.warning(
        "Official SLA compliance and breach calculations "
        "will be added after contract rules and SLA targets are confirmed."
    )

        # SITE-WISE CONTRACT PERFORMANCE

    st.subheader("Site-wise Contract Performance")

    filtered_contract["IS_COMPLETED"] = (
        filtered_contract["STATUS"]
        .astype(str)
        .str.upper()
        .str.contains("COMPLETED")
    )

    site_contract = (
        filtered_contract.groupby("SITE")
        .agg(
            total_requests=("SITE", "count"),
            completed_requests=("IS_COMPLETED", "sum")
        )
        .reset_index()
    )

    site_contract["pending_requests"] = (
        site_contract["total_requests"]
        - site_contract["completed_requests"]
    )

    site_contract = site_contract.sort_values(
        "total_requests",
        ascending=False
    ).head(10)

    contract_chart_data = site_contract.melt(
        id_vars="SITE",
        value_vars=[
            "total_requests",
            "completed_requests",
            "pending_requests"
        ],
        var_name="Request Type",
        value_name="Request Count"
    )

    fig = px.bar(
        contract_chart_data,
        x="SITE",
        y="Request Count",
        color="Request Type",
        barmode="group",
        title="Top 10 Sites - Contract Performance",
        color_discrete_map={
            "total_requests": "#14243A",
            "completed_requests": "#14B8A6",
            "pending_requests": "#F59E0B"
        },
        text="Request Count",
        template="plotly_white"
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(
            size=11,
            color="#14243A",
            family="Arial"
        ),
        cliponaxis=False,
        marker_line_width=0
    )

    fig.update_layout(
        height=500,
        bargap=0.22,
        bargroupgap=0.08,
        title=dict(
            font=dict(size=20, color="#14243A", family="Arial"),
            x=0.02
        ),
        xaxis=dict(
            title="Site",
            tickfont=dict(size=11, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            showgrid=False
        ),
        yaxis=dict(
            title="Request Count",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            gridcolor="#E2E8F0",
            rangemode="tozero"
        ),
        legend=dict(
            title="Request Type",
            orientation="v",
            x=1.02,
            y=1,
            font=dict(size=11, color="#14243A")
        ),
        margin=dict(l=60, r=190, t=75, b=80),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="contract_performance_chart"
    )

        # CONTRACT PERFORMANCE DETAILS TABLE

    st.subheader("Detailed Site Performance")

    contract_details = site_contract.copy()

    contract_details["completion_rate"] = (
        contract_details["completed_requests"]
        / contract_details["total_requests"] * 100
    ).round(1)

    contract_details = contract_details.rename(columns={
        "SITE": "Site",
        "total_requests": "Total Requests",
        "completed_requests": "Completed Requests",
        "pending_requests": "Pending Requests",
        "completion_rate": "Completion Rate (%)"
    })

    st.dataframe(
        contract_details,
        width="stretch",
        hide_index=True
    )

        # DOWNLOAD CONTRACT PERFORMANCE REPORT

    csv_data = contract_details.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Contract Performance Report (CSV)",
        data=csv_data,
        file_name="Contract_Performance_Report.csv",
        mime="text/csv"
    )

    st.stop()

    # EMERGENCIES PAGE

if selected_page == "Emergencies":

    st.markdown(
    '<div class="main-title">Emergency Request Analysis</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Priority-based service request monitoring'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    emergency_df = con.execute("""
        SELECT *
        FROM monthly_data
    """).fetchdf()

    emergency_df.columns = emergency_df.columns.str.strip()

    # CLEAN PRIORITY VALUES

    emergency_df["PRIORITY"] = (
        emergency_df["PRIORITY"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    # PROVISIONAL EMERGENCY FLAG
    # P1 is used as an indicator until official rules are confirmed.

    emergency_df["IS_EMERGENCY_INDICATOR"] = (
        emergency_df["PRIORITY"] == "P1"
    )

    emergency_df["IS_COMPLETED"] = (
        emergency_df["STATUS"]
        .astype(str)
        .str.upper()
        .str.contains("COMPLETED")
    )

    # FILTERS

    col1, col2 = st.columns(2)

    with col1:
        available_sites = sorted(
            emergency_df["SITE"].dropna().unique()
        )

        selected_site = st.selectbox(
            "Select Site",
            ["All Sites"] + available_sites
        )

    with col2:
        available_priorities = sorted(
            emergency_df["PRIORITY"].dropna().unique()
        )

        selected_priority = st.selectbox(
            "Select Priority",
            ["All Priorities"] + available_priorities
        )

    filtered_emergency = emergency_df[
        emergency_df["IS_EMERGENCY_INDICATOR"]
    ].copy()

    if selected_site != "All Sites":
        filtered_emergency = filtered_emergency[
            filtered_emergency["SITE"] == selected_site
        ]

    if selected_priority != "All Priorities":
        filtered_emergency = filtered_emergency[
            filtered_emergency["PRIORITY"] == selected_priority
        ]

    # KPI CALCULATIONS

    total_emergencies = len(filtered_emergency)

    completed_emergencies = int(
        filtered_emergency["IS_COMPLETED"].sum()
    )

    pending_emergencies = (
        total_emergencies - completed_emergencies
    )

    completion_rate = (
        completed_emergencies / total_emergencies * 100
        if total_emergencies > 0 else 0
    )

    # KPI CARDS

    st.subheader("Emergency Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("P1 Requests", f"{total_emergencies:,}")
    k2.metric("Completed", f"{completed_emergencies:,}")
    k3.metric("Pending", f"{pending_emergencies:,}")
    k4.metric("Completion Rate", f"{completion_rate:.1f}%")

    st.warning(
        "P1 is currently used as a provisional emergency indicator. "
        "Official emergency classification is pending confirmation."
    )

        # MONTHLY EMERGENCY TREND

    st.subheader("Monthly Emergency Trend")

    filtered_emergency["RAISED_ON"] = pd.to_datetime(
        filtered_emergency["RAISED_ON"],
        errors="coerce",
        dayfirst=True
    )

    emergency_trend = filtered_emergency.dropna(
        subset=["RAISED_ON"]
    ).copy()

    emergency_trend["MONTH"] = (
        emergency_trend["RAISED_ON"].dt.to_period("M").astype(str)
    )

    monthly_emergency = (
        emergency_trend.groupby("MONTH")
        .size()
        .reset_index(name="Emergency Requests")
        .sort_values("MONTH")
    )

    fig = px.line(
        monthly_emergency,
        x="MONTH",
        y="Emergency Requests",
        markers=True,
        title="Month-wise P1 Request Trend",
        color_discrete_sequence=["#14B8A6"],
        text="Emergency Requests",
        template="plotly_white"
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(
            size=10,
            color="#14B8A6",
            line=dict(width=2, color="#14243A")
        ),
        textposition="top center",
        textfont=dict(
            size=11,
            color="#14243A",
            family="Arial"
        ),
        cliponaxis=False,
        hovertemplate=(
            "Month: %{x}<br>"
            "P1 Requests: %{y:,}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=460,
        title=dict(
            font=dict(size=20, color="#14243A", family="Arial"),
            x=0.02
        ),
        xaxis=dict(
            title="Month",
            tickfont=dict(size=11, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            showgrid=False
        ),
        yaxis=dict(
            title="Emergency Requests",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            gridcolor="#E2E8F0",
            rangemode="tozero"
        ),
        margin=dict(l=60, r=40, t=75, b=65),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="monthly_p1_emergency_trend"
    )

        # SITE-WISE EMERGENCY ANALYSIS

    st.subheader("Site-wise Emergency Analysis")

    site_emergency = (
        filtered_emergency.groupby("SITE")
        .agg(
            total_emergencies=("SITE", "count"),
            completed_emergencies=("IS_COMPLETED", "sum")
        )
        .reset_index()
    )

    site_emergency["pending_emergencies"] = (
        site_emergency["total_emergencies"]
        - site_emergency["completed_emergencies"]
    )

    site_emergency = site_emergency.sort_values(
        "total_emergencies",
        ascending=False
    ).head(10)

    emergency_chart_data = site_emergency.melt(
        id_vars="SITE",
        value_vars=[
            "completed_emergencies",
            "pending_emergencies"
        ],
        var_name="Request Status",
        value_name="Request Count"
    )

    fig = px.bar(
        emergency_chart_data,
        x="SITE",
        y="Request Count",
        color="Request Status",
        barmode="group",
        title="Top 10 Sites - P1 Request Analysis",
        color_discrete_map={
            "completed_emergencies": "#14B8A6",
            "pending_emergencies": "#F59E0B"
        },
        text="Request Count",
        template="plotly_white"
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(
            size=11,
            color="#14243A",
            family="Arial"
        ),
        cliponaxis=False,
        marker_line_width=0
    )

    fig.update_layout(
        height=500,
        bargap=0.22,
        bargroupgap=0.08,
        title=dict(
            font=dict(size=20, color="#14243A", family="Arial"),
            x=0.02
        ),
        xaxis=dict(
            title="Site",
            tickangle=-45,
            tickfont=dict(size=11, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Request Count",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            gridcolor="#E2E8F0",
            rangemode="tozero"
        ),
        legend=dict(
            title="Request Status",
            orientation="v",
            x=1.02,
            y=1,
            font=dict(size=11, color="#14243A")
        ),
        margin=dict(l=60, r=190, t=75, b=80),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="top_sites_p1_analysis"
    )


    # PROVISIONAL P1 EMERGENCY DETAILS TABLE

    st.subheader("Provisional P1 Emergency Indicator Details")

    emergency_display_columns = [
        "REQ_NO",
        "RAISED_ON",
        "COMPLETED_ON",
        "SITE",
        "CATEGORY",
        "PRIORITY",
        "STATUS"
    ]

    available_emergency_columns = [
        col for col in emergency_display_columns
        if col in filtered_emergency.columns
    ]

    emergency_details = filtered_emergency[
        available_emergency_columns
    ].copy()

    emergency_details = emergency_details.sort_values(
        "RAISED_ON",
        ascending=False
    )

    st.dataframe(
        emergency_details,
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Total P1-indicator records displayed: {len(emergency_details):,}"
    )


    # DOWNLOAD EMERGENCY REPORT

    csv_data = emergency_details.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download Emergency Report (CSV)",
        data=csv_data,
        file_name="Emergency_P1_Indicator_Report.csv",
        mime="text/csv"
    )

    st.stop()


# ---------------------------------
# PENALTY EXPOSURE & CAP PAGE
# ---------------------------------

if selected_page == "Penalty Exposure & Cap":

    st.markdown(
    '<div class="main-title">Penalty Exposure & Cap</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Operational overview for potential penalty assessment'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    penalty_df = con.execute("""
        SELECT *
        FROM monthly_data
    """).fetchdf()

    penalty_df.columns = penalty_df.columns.str.strip()

    # CLEAN DATA

    penalty_df["STATUS"] = (
        penalty_df["STATUS"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    penalty_df["PRIORITY"] = (
        penalty_df["PRIORITY"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    # FILTERS

    col1, col2 = st.columns(2)

    with col1:
        available_sites = sorted(
            penalty_df["SITE"].dropna().unique()
        )

        selected_site = st.selectbox(
            "Select Site",
            ["All Sites"] + available_sites,
            key="penalty_site"
        )

    with col2:
        available_categories = sorted(
            penalty_df["CATEGORY"].dropna().unique()
        )

        selected_category = st.selectbox(
            "Select Category",
            ["All Categories"] + available_categories,
            key="penalty_category"
        )

    filtered_penalty = penalty_df.copy()

    if selected_site != "All Sites":
        filtered_penalty = filtered_penalty[
            filtered_penalty["SITE"] == selected_site
        ]

    if selected_category != "All Categories":
        filtered_penalty = filtered_penalty[
            filtered_penalty["CATEGORY"] == selected_category
        ]

    # OPERATIONAL INDICATORS

    total_requests = len(filtered_penalty)

    completed_requests = (
        filtered_penalty["STATUS"]
        .str.contains("COMPLETED", regex=False)
        .sum()
    )

    pending_requests = (
        total_requests - completed_requests
    )

    p1_requests = (
        filtered_penalty["PRIORITY"] == "P1"
    ).sum()

    # KPI CARDS

    st.subheader("Penalty Assessment Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Requests", f"{total_requests:,}")
    k2.metric("Completed Requests", f"{completed_requests:,}")
    k3.metric("Pending Requests", f"{pending_requests:,}")
    k4.metric("P1 Priority Requests", f"{p1_requests:,}")

    st.warning(
        "Penalty amount and cap are not calculated because "
        "official penalty rates, breach conditions and cap rules "
        "are awaiting confirmation."
    )

    st.info(
        "The metrics above are operational indicators only. "
        "They do not represent confirmed penalty exposure."
    )


    # REQUEST STATUS ANALYSIS

    st.subheader("Request Status Analysis")

    status_analysis = (
        filtered_penalty["STATUS"]
        .fillna("UNKNOWN")
        .replace("", "UNKNOWN")
        .value_counts()
        .reset_index()
    )

    status_analysis.columns = [
        "Request Status",
        "Request Count"
    ]

    if not status_analysis.empty:

        fig = px.bar(
            status_analysis,
            x="Request Status",
            y="Request Count",
            color="Request Status",
            title="Request Distribution by Status",
            color_discrete_sequence=[
                "#14243A",
                "#14B8A6",
                "#F59E0B",
                "#64748B"
            ],
            text="Request Count",
            template="plotly_white"
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(
                size=12,
                color="#14243A",
                family="Arial"
            ),
            cliponaxis=False,
            marker_line_width=0
        )

        fig.update_layout(
            height=460,
            showlegend=False,
            title=dict(
                font=dict(size=20, color="#14243A", family="Arial"),
                x=0.02
            ),
            xaxis=dict(
                title="Request Status",
                tickfont=dict(size=12, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                showgrid=False,
                automargin=True
            ),
            yaxis=dict(
                title="Number of Requests",
                tickfont=dict(size=12, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                gridcolor="#E2E8F0",
                rangemode="tozero"
            ),
            margin=dict(l=60, r=40, t=75, b=100),
            plot_bgcolor="white",
            paper_bgcolor="white",
            hoverlabel=dict(
                bgcolor="white",
                font_size=13,
                font_family="Arial"
            )
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="request_distribution_status_chart"
        )

    else:
        st.info("No request status records available.")

    
    # SITE-WISE PENALTY ASSESSMENT REVIEW

    st.subheader("Site-wise Assessment Review")

    site_penalty = (
        filtered_penalty.groupby("SITE")
        .agg(
            total_requests=("SITE", "count"),
            completed_requests=(
                "STATUS",
                lambda x: x.str.contains(
                    "COMPLETED",
                    regex=False
                ).sum()
            )
        )
        .reset_index()
    )

    site_penalty["pending_requests"] = (
        site_penalty["total_requests"]
        - site_penalty["completed_requests"]
    )

    site_penalty = site_penalty.sort_values(
        "pending_requests",
        ascending=False
    ).head(10)

    site_penalty_chart = site_penalty.melt(
        id_vars="SITE",
        value_vars=[
            "completed_requests",
            "pending_requests"
        ],
        var_name="Request Status",
        value_name="Request Count"
    )

    fig = px.bar(
        site_penalty_chart,
        x="SITE",
        y="Request Count",
        color="Request Status",
        barmode="group",
        title="Top 10 Sites - Request Assessment Overview",
        color_discrete_map={
            "completed_requests": "#14B8A6",
            "pending_requests": "#F59E0B"
        },
        text="Request Count",
        template="plotly_white"
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(
            size=11,
            color="#14243A",
            family="Arial"
        ),
        cliponaxis=False,
        marker_line_width=0
    )

    fig.update_layout(
        height=500,
        bargap=0.22,
        bargroupgap=0.08,
        title=dict(
            font=dict(size=20, color="#14243A", family="Arial"),
            x=0.02
        ),
        xaxis=dict(
            title="Site",
            tickangle=-45,
            tickfont=dict(size=11, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Request Count",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            gridcolor="#E2E8F0",
            rangemode="tozero"
        ),
        legend=dict(
            title="Request Status",
            orientation="v",
            x=1.02,
            y=1,
            font=dict(size=11, color="#14243A")
        ),
        margin=dict(l=60, r=190, t=75, b=110),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="site_request_assessment_chart"
    )

    # DETAILED SITE ASSESSMENT TABLE

    st.subheader("Detailed Site Assessment Report")

    penalty_details = site_penalty.copy()

    penalty_details["completion_rate"] = (
        penalty_details["completed_requests"]
        / penalty_details["total_requests"] * 100
    ).round(1)

    penalty_details = penalty_details.rename(columns={
        "SITE": "Site",
        "total_requests": "Total Requests",
        "completed_requests": "Completed Requests",
        "pending_requests": "Pending Requests",
        "completion_rate": "Completion Rate (%)"
    })

    st.dataframe(
        penalty_details,
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Total sites displayed: {len(penalty_details):,}"
    )
          # DOWNLOAD SITE ASSESSMENT REPORT

    csv_data = penalty_details.to_csv(index=False).encode("utf-8")

    st.download_button(
          label="📥 Download Site Assessment Report (CSV)",
          data=csv_data,
          file_name="Penalty_Assessment_Site_Report.csv",
          mime="text/csv"
    )

    st.stop()


# ---------------------------------
# WHAT DRIVES EXPOSURE PAGE
# ---------------------------------

if selected_page == "What Drives Exposure":

    st.markdown(
    '<div class="main-title">What Drives Exposure</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Operational analysis of request volume, priority, '
    'category and pending workload'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    driver_df = con.execute("""
        SELECT *
        FROM monthly_data
    """).fetchdf()

    driver_df.columns = driver_df.columns.str.strip()

    # CLEAN DATA
    driver_df["STATUS"] = (
        driver_df["STATUS"]
        .fillna("UNKNOWN")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    driver_df["PRIORITY"] = (
        driver_df["PRIORITY"]
        .fillna("UNKNOWN")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    driver_df["CATEGORY"] = (
        driver_df["CATEGORY"]
        .fillna("UNKNOWN")
        .astype(str)
        .str.strip()
    )

    driver_df["SITE"] = (
        driver_df["SITE"]
        .fillna("UNKNOWN")
        .astype(str)
        .str.strip()
    )

    driver_df["IS_COMPLETED"] = (
        driver_df["STATUS"].str.contains("COMPLETED", regex=False)
    )

    driver_df["IS_PENDING"] = ~driver_df["IS_COMPLETED"]

    # FILTERS
    st.subheader("Analysis Filters")

    col1, col2 = st.columns(2)

    with col1:
        available_sites = sorted(driver_df["SITE"].unique())

        selected_site = st.selectbox(
            "Select Site",
            ["All Sites"] + available_sites,
            key="driver_site"
        )

    with col2:
        available_categories = sorted(driver_df["CATEGORY"].unique())

        selected_category = st.selectbox(
            "Select Category",
            ["All Categories"] + available_categories,
            key="driver_category"
        )

    filtered_driver = driver_df.copy()

    if selected_site != "All Sites":
        filtered_driver = filtered_driver[
            filtered_driver["SITE"] == selected_site
        ]

    if selected_category != "All Categories":
        filtered_driver = filtered_driver[
            filtered_driver["CATEGORY"] == selected_category
        ]

    # KPI CALCULATIONS
    total_requests = len(filtered_driver)

    pending_requests = int(
        filtered_driver["IS_PENDING"].sum()
    )

    completed_requests = int(
        filtered_driver["IS_COMPLETED"].sum()
    )

    pending_rate = (
        pending_requests / total_requests * 100
        if total_requests > 0 else 0
    )

    # KPI CARDS
    st.subheader("Operational Exposure Indicators")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Requests", f"{total_requests:,}")
    k2.metric("Pending Requests", f"{pending_requests:,}")
    k3.metric("Completed Requests", f"{completed_requests:,}")
    k4.metric("Pending Rate", f"{pending_rate:.1f}%")

    st.warning(
        "These are operational workload indicators, not confirmed "
        "penalty exposure drivers. Official contract and penalty "
        "rules are still awaiting confirmation."
    )


    # CATEGORY-WISE REQUEST ANALYSIS

    st.subheader("Category-wise Request Analysis")

    category_analysis = (
        filtered_driver.groupby("CATEGORY")
        .agg(
            total_requests=("CATEGORY", "count"),
            pending_requests=("IS_PENDING", "sum"),
            completed_requests=("IS_COMPLETED", "sum")
        )
        .reset_index()
        .sort_values("total_requests", ascending=False)
    )

    if not category_analysis.empty:

        fig = px.bar(
            category_analysis.head(10),
            x="CATEGORY",
            y="total_requests",
            color="total_requests",
            title="Top 10 Categories by Request Volume",
            color_continuous_scale=["#14B8A6", "#14243A"],
            text="total_requests",
            template="plotly_white"
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(
                size=11,
                color="#14243A",
                family="Arial"
            ),
            cliponaxis=False,
            marker_line_width=0
        )

        fig.update_layout(
            height=500,
            title=dict(
                font=dict(size=20, color="#14243A", family="Arial"),
                x=0.02
            ),
            xaxis=dict(
                title="Request Category",
                tickangle=-45,
                tickfont=dict(size=11, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                showgrid=False,
                automargin=True
            ),
            yaxis=dict(
                title="Total Requests",
                tickfont=dict(size=12, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                gridcolor="#E2E8F0",
                rangemode="tozero"
            ),
            coloraxis_showscale=False,
            margin=dict(l=60, r=40, t=75, b=120),
            plot_bgcolor="white",
            paper_bgcolor="white",
            hoverlabel=dict(
                bgcolor="white",
                font_size=13,
                font_family="Arial"
            )
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="top_category_volume_chart"
        )

        st.dataframe(
            category_analysis,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No category records available.")

    
    # PRIORITY-WISE REQUEST ANALYSIS

    st.subheader("Priority-wise Request Analysis")

    priority_analysis = (
        filtered_driver.groupby("PRIORITY")
        .agg(
            total_requests=("PRIORITY", "count"),
            pending_requests=("IS_PENDING", "sum"),
            completed_requests=("IS_COMPLETED", "sum")
        )
        .reset_index()
        .sort_values("total_requests", ascending=False)
    )

    if not priority_analysis.empty:

        fig = px.bar(
            priority_analysis,
            x="PRIORITY",
            y=["completed_requests", "pending_requests"],
            barmode="group",
            title="Completed vs Pending Requests by Priority",
            color_discrete_map={
                "completed_requests": "#14B8A6",
                "pending_requests": "#F59E0B"
            },
            template="plotly_white"
        )

        fig.update_traces(
            texttemplate="%{y:,}",
            textposition="outside",
            textfont=dict(
                size=11,
                color="#14243A",
                family="Arial"
            ),
            cliponaxis=False,
            marker_line_width=0
        )

        fig.update_layout(
            height=480,
            bargap=0.22,
            bargroupgap=0.08,
            title=dict(
                font=dict(size=20, color="#14243A", family="Arial"),
                x=0.02
            ),
            xaxis=dict(
                title="Priority Level",
                tickfont=dict(size=12, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                showgrid=False,
                automargin=True
            ),
            yaxis=dict(
                title="Request Count",
                tickfont=dict(size=12, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                gridcolor="#E2E8F0",
                rangemode="tozero"
            ),
            legend=dict(
                title="Request Status",
                orientation="v",
                x=1.02,
                y=1,
                font=dict(size=11, color="#14243A")
            ),
            margin=dict(l=60, r=190, t=75, b=90),
            plot_bgcolor="white",
            paper_bgcolor="white",
            hoverlabel=dict(
                bgcolor="white",
                font_size=13,
                font_family="Arial"
            )
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="priority_completed_pending_chart"
        )

        st.dataframe(
            priority_analysis,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No priority records available.")

    
    # SITE-WISE OPERATIONAL EXPOSURE ANALYSIS

    st.subheader("Site-wise Operational Exposure Analysis")

    site_analysis = (
        filtered_driver.groupby("SITE")
        .agg(
            total_requests=("SITE", "count"),
            pending_requests=("IS_PENDING", "sum"),
            completed_requests=("IS_COMPLETED", "sum")
        )
        .reset_index()
        .sort_values("pending_requests", ascending=False)
    )

    top_sites = site_analysis.head(10)

    if not top_sites.empty:

        fig = px.bar(
            top_sites,
            x="SITE",
            y=["completed_requests", "pending_requests"],
            barmode="group",
            title="Top 10 Sites by Pending Requests",
            color_discrete_map={
                "completed_requests": "#14B8A6",
                "pending_requests": "#F59E0B"
            },
            template="plotly_white"
        )

        fig.update_traces(
            texttemplate="%{y:,}",
            textposition="outside",
            textfont=dict(
                size=11,
                color="#14243A",
                family="Arial"
            ),
            cliponaxis=False,
            marker_line_width=0
        )

        fig.update_layout(
            height=500,
            bargap=0.22,
            bargroupgap=0.08,
            title=dict(
                font=dict(size=20, color="#14243A", family="Arial"),
                x=0.02
            ),
            xaxis=dict(
                title="Site",
                tickangle=-45,
                tickfont=dict(size=11, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                showgrid=False,
                automargin=True
            ),
            yaxis=dict(
                title="Request Count",
                tickfont=dict(size=12, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                gridcolor="#E2E8F0",
                rangemode="tozero"
            ),
            legend=dict(
                title="Request Status",
                orientation="v",
                x=1.02,
                y=1,
                font=dict(size=11, color="#14243A")
            ),
            margin=dict(l=60, r=190, t=75, b=110),
            plot_bgcolor="white",
            paper_bgcolor="white",
            hoverlabel=dict(
                bgcolor="white",
                font_size=13,
                font_family="Arial"
            )
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="top_sites_pending_requests_chart"
        )

        st.dataframe(
            site_analysis,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No site records available.")

    
    # OPERATIONAL EXPOSURE SUMMARY REPORT

    st.subheader("Operational Exposure Summary Report")

    exposure_summary = (
        filtered_driver.groupby(["SITE", "CATEGORY", "PRIORITY"])
        .agg(
            total_requests=("REQ_NO", "count"),
            completed_requests=("IS_COMPLETED", "sum"),
            pending_requests=("IS_PENDING", "sum")
        )
        .reset_index()
    )

    exposure_summary["pending_rate"] = (
        exposure_summary["pending_requests"]
        / exposure_summary["total_requests"] * 100
    ).round(2)

    exposure_summary = exposure_summary.sort_values(
        "pending_requests",
        ascending=False
    )

    if not exposure_summary.empty:

        st.dataframe(
            exposure_summary,
            width="stretch",
            hide_index=True
        )

        st.caption(
            f"Total operational combinations displayed: "
            f"{len(exposure_summary):,}"
        )

        csv_data = exposure_summary.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download Operational Exposure Report (CSV)",
            data=csv_data,
            file_name="Operational_Exposure_Drivers_Report.csv",
            mime="text/csv"
        )

    else:
        st.info("No operational exposure records available.")


    st.stop()


# ---------------------------------
# ON-HOLD ANALYSIS PAGE
# ---------------------------------

if selected_page == "On-Hold Analysis":

    st.markdown(
    '<div class="main-title">On-Hold Analysis</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Analysis of requests currently marked as On Hold'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    hold_df = con.execute("""
        SELECT *
        FROM monthly_data
    """).fetchdf()

    hold_df.columns = hold_df.columns.str.strip()

    # NORMALIZE STATUS
    hold_df["STATUS_CLEAN"] = (
        hold_df["STATUS"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    hold_df["SITE"] = (
        hold_df["SITE"]
        .fillna("UNKNOWN")
        .astype(str)
        .str.strip()
    )

    hold_df["CATEGORY"] = (
        hold_df["CATEGORY"]
        .fillna("UNKNOWN")
        .astype(str)
        .str.strip()
    )

    # IDENTIFY ON-HOLD REQUESTS
    hold_df["IS_ON_HOLD"] = (
        hold_df["STATUS_CLEAN"] == "ON HOLD"
    )

    hold_df["IS_COMPLETED"] = (
        hold_df["STATUS_CLEAN"] == "COMPLETED"
    )
        # DATE CONVERSION AND MONTH COLUMN

    hold_df["RAISED_ON"] = pd.to_datetime(
        hold_df["RAISED_ON"],
        errors="coerce"
    )

    hold_df["MONTH"] = (
        hold_df["RAISED_ON"].dt.to_period("M").astype(str)
    )

    # FILTERS
    st.subheader("Analysis Filters")

    col1, col2 = st.columns(2)

    with col1:
        available_sites = sorted(hold_df["SITE"].unique())

        selected_site = st.selectbox(
            "Select Site",
            ["All Sites"] + available_sites,
            key="hold_site"
        )

    with col2:
        available_categories = sorted(hold_df["CATEGORY"].unique())

        selected_category = st.selectbox(
            "Select Category",
            ["All Categories"] + available_categories,
            key="hold_category"
        )

    filtered_hold = hold_df.copy()

    if selected_site != "All Sites":
        filtered_hold = filtered_hold[
            filtered_hold["SITE"] == selected_site
        ]

    if selected_category != "All Categories":
        filtered_hold = filtered_hold[
            filtered_hold["CATEGORY"] == selected_category
        ]

    # KPI CALCULATIONS
    total_requests = len(filtered_hold)

    on_hold_requests = int(
        filtered_hold["IS_ON_HOLD"].sum()
    )

    completed_requests = int(
        filtered_hold["IS_COMPLETED"].sum()
    )

    on_hold_rate = (
        on_hold_requests / total_requests * 100
        if total_requests > 0 else 0
    )

    # KPI CARDS
    st.subheader("On-Hold Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Requests", f"{total_requests:,}")
    k2.metric("On-Hold Requests", f"{on_hold_requests:,}")
    k3.metric("Completed Requests", f"{completed_requests:,}")
    k4.metric("On-Hold Rate", f"{on_hold_rate:.2f}%")

    st.info(
        "On-Hold requests are identified using the normalized "
        "STATUS value 'ON HOLD'. Counts are based on the available dataset."
    )


    # MONTHLY ON-HOLD TREND

    st.subheader("Monthly On-Hold Trend")

    monthly_hold = (
        filtered_hold[
            filtered_hold["IS_ON_HOLD"]
            & filtered_hold["RAISED_ON"].notna()
        ]
        .groupby("MONTH")
        .size()
        .reset_index(name="On-Hold Requests")
        .sort_values("MONTH")
    )

    if not monthly_hold.empty:

        fig = px.line(
            monthly_hold,
            x="MONTH",
            y="On-Hold Requests",
            markers=True,
            title="Month-wise On-Hold Request Trend",
            text="On-Hold Requests",
            template="plotly_white"
        )

        fig.update_traces(
            line=dict(color="#F59E0B", width=3.5),
            marker=dict(
                size=10,
                color="#F59E0B",
                line=dict(width=2, color="#14243A")
            ),
            textposition="top center",
            textfont=dict(
                size=11,
                color="#14243A",
                family="Arial"
            ),
            cliponaxis=False,
            hovertemplate=(
                "Month: %{x}<br>"
                "On-Hold Requests: %{y:,}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            height=460,
            title=dict(
                font=dict(size=20, color="#14243A", family="Arial"),
                x=0.02
            ),
            xaxis=dict(
                title="Month",
                tickfont=dict(size=11, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                showgrid=False,
                automargin=True
            ),
            yaxis=dict(
                title="On-Hold Request Count",
                tickfont=dict(size=12, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                gridcolor="#E2E8F0",
                rangemode="tozero"
            ),
            margin=dict(l=60, r=40, t=85, b=90),
            plot_bgcolor="white",
            paper_bgcolor="white",
            hoverlabel=dict(
                bgcolor="white",
                font_size=13,
                font_family="Arial"
            )
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="monthly_on_hold_trend_chart"
        )

    else:
        st.info("No monthly On-Hold records available.")

    
    # ---------------------------------
    # SITE-WISE ON-HOLD ANALYSIS
    # ---------------------------------

    st.subheader("Site-wise On-Hold Analysis")

    site_hold = (
        filtered_hold
        .groupby("SITE")
        .agg(
            Total_Requests=("REQ_NO", "count"),
            On_Hold_Requests=("IS_ON_HOLD", "sum")
        )
        .reset_index()
    )

    site_hold["On_Hold_Rate"] = (
        site_hold["On_Hold_Requests"]
        / site_hold["Total_Requests"] * 100
    )

    site_hold = site_hold.sort_values(
        "On_Hold_Requests",
        ascending=False
    ).head(10)

    fig = px.bar(
        site_hold,
        x="SITE",
        y="On_Hold_Requests",
        text="On_Hold_Requests",
        color="On_Hold_Requests",
        title="Top 10 Sites by On-Hold Requests",
        color_continuous_scale=["#14B8A6", "#14243A"],
        template="plotly_white"
    )

    fig.update_traces(
        texttemplate="%{text:,}",
        textposition="outside",
        textfont=dict(
            size=11,
            color="#14243A",
            family="Arial"
        ),
        cliponaxis=False,
        marker_line_width=0
    )

    fig.update_layout(
        height=480,
        title=dict(
            font=dict(size=20, color="#14243A", family="Arial"),
            x=0.02
        ),
        xaxis=dict(
            title="Site",
            tickangle=-45,
            tickfont=dict(size=11, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="On-Hold Requests",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            gridcolor="#E2E8F0",
            rangemode="tozero"
        ),
        coloraxis_showscale=False,
        margin=dict(l=60, r=40, t=75, b=110),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="top_sites_on_hold_chart"
    )

    # ---------------------------------
    # SITE-WISE ON-HOLD DETAILS
    # ---------------------------------

    st.subheader("Site-wise On-Hold Details")

    site_hold["On_Hold_Rate"] = site_hold["On_Hold_Rate"].round(2)

    st.dataframe(
        site_hold.rename(columns={
            "Total_Requests": "Total Requests",
            "On_Hold_Requests": "On-Hold Requests",
            "On_Hold_Rate": "On-Hold Rate (%)"
        }),
        width="stretch",
        hide_index=True
    )

    
    # ---------------------------------
    # ON-HOLD DETAILED REPORT
    # ---------------------------------

    st.subheader("On-Hold Detailed Report")

    on_hold_report = filtered_hold[
        filtered_hold["IS_ON_HOLD"]
    ].copy()

    report_columns = [
        col for col in [
            "REQ_NO",
            "SITE",
            "CATEGORY",
            "PRIORITY",
            "STATUS",
            "RAISED_ON",
            "COMPLETED_ON"
        ]
        if col in on_hold_report.columns
    ]

    on_hold_report = on_hold_report[report_columns]

    st.dataframe(
        on_hold_report,
        width="stretch",
        hide_index=True
    )

    csv_data = on_hold_report.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download On-Hold Report (CSV)",
        data=csv_data,
        file_name="On_Hold_Detailed_Report.csv",
        mime="text/csv"
    )


    st.stop()


# ---------------------------------
# PAGE 11 - BREACH EXPLORER
# ---------------------------------

if selected_page == "Breach Explorer":

    st.markdown(
    '<div class="main-title">Breach Explorer</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Potential service delays and pending request review'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    breach_df = con.execute(
        "SELECT * FROM monthly_data"
    ).fetchdf()

    breach_df.columns = breach_df.columns.str.strip()

    breach_df["RAISED_ON"] = pd.to_datetime(
        breach_df["RAISED_ON"],
        errors="coerce"
    )

    breach_df["COMPLETED_ON"] = pd.to_datetime(
        breach_df["COMPLETED_ON"],
        errors="coerce"
    )

    breach_df["STATUS_CLEAN"] = (
        breach_df["STATUS"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    breach_df["IS_COMPLETED"] = (
        breach_df["STATUS_CLEAN"] == "COMPLETED"
    )

    breach_df["IS_PENDING"] = ~breach_df["IS_COMPLETED"]

    breach_df["AGE_DAYS"] = (
        pd.Timestamp.today().normalize()
        - breach_df["RAISED_ON"]
    ).dt.days

    breach_df["AGE_DAYS"] = breach_df["AGE_DAYS"].clip(lower=0)

    st.info(
        "This page identifies older pending requests for review. "
        "These are potential delay indicators, not confirmed SLA breaches."
    )

    # FILTERS
    st.subheader("Breach Review Filters")

    col1, col2 = st.columns(2)

    with col1:
        sites = sorted(
            breach_df["SITE"].fillna("UNKNOWN").astype(str).unique()
        )
        selected_site = st.selectbox(
            "Select Site",
            ["All Sites"] + sites,
            key="breach_site"
        )

    with col2:
        categories = sorted(
            breach_df["CATEGORY"].fillna("UNKNOWN").astype(str).unique()
        )
        selected_category = st.selectbox(
            "Select Category",
            ["All Categories"] + categories,
            key="breach_category"
        )

    breach_df["SITE"] = (
        breach_df["SITE"].fillna("UNKNOWN").astype(str).str.strip()
    )

    breach_df["CATEGORY"] = (
        breach_df["CATEGORY"].fillna("UNKNOWN").astype(str).str.strip()
    )

    filtered_breach = breach_df.copy()

    if selected_site != "All Sites":
        filtered_breach = filtered_breach[
            filtered_breach["SITE"] == selected_site
        ]

    if selected_category != "All Categories":
        filtered_breach = filtered_breach[
            filtered_breach["CATEGORY"] == selected_category
        ]

    pending_df = filtered_breach[
        filtered_breach["IS_PENDING"]
        & filtered_breach["RAISED_ON"].notna()
    ].copy()

    # KPI
    st.subheader("Potential Delay Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Requests", f"{len(filtered_breach):,}")
    k2.metric("Pending Requests", f"{len(pending_df):,}")
    k3.metric(
        "Pending Over 30 Days",
        f"{(pending_df['AGE_DAYS'] > 30).sum():,}"
    )
    k4.metric(
        "Pending Over 60 Days",
        f"{(pending_df['AGE_DAYS'] > 60).sum():,}"
    )


    # ---------------------------------
    # PENDING REQUEST AGE ANALYSIS
    # ---------------------------------

    st.subheader("Pending Request Age Analysis")

    pending_df["AGE_GROUP"] = pd.cut(
        pending_df["AGE_DAYS"],
        bins=[-1, 30, 60, 90, float("inf")],
        labels=[
            "0-30 Days",
            "31-60 Days",
            "61-90 Days",
            "Above 90 Days"
        ]
    )

    age_summary = (
        pending_df
        .groupby("AGE_GROUP", observed=False)
        .size()
        .reset_index(name="Pending Requests")
    )

    fig = px.bar(
        age_summary,
        x=age_summary["AGE_GROUP"].astype(str),
        y="Pending Requests",
        text="Pending Requests",
        color="Pending Requests",
        title="Pending Requests by Age Group",
        color_continuous_scale=["#14B8A6", "#14243A"],
        template="plotly_white"
    )

    fig.update_traces(
        texttemplate="%{text:,}",
        textposition="outside",
        textangle=0,
        textfont=dict(
            family="Arial",
            size=12,
            color="#14243A"
        ),
        cliponaxis=False,
        marker_line_width=0
    )

    fig.update_layout(
        height=460,
        title=dict(
            font=dict(size=20, color="#14243A", family="Arial"),
            x=0.02
        ),
        xaxis=dict(
            title="Request Age",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Number of Pending Requests",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            gridcolor="#E2E8F0",
            rangemode="tozero"
        ),
        coloraxis_showscale=False,
        margin=dict(l=65, r=40, t=75, b=70),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="pending_requests_age_group_chart"
    )


    # ---------------------------------
    # SITE-WISE POTENTIAL DELAY ANALYSIS
    # ---------------------------------

    st.subheader("Site-wise Potential Delay Analysis")

    site_delay = (
        pending_df
        .groupby("SITE")
        .agg(
            Total_Pending=("REQ_NO", "count"),
            Over_30_Days=("AGE_DAYS", lambda x: (x > 30).sum()),
            Over_60_Days=("AGE_DAYS", lambda x: (x > 60).sum())
        )
        .reset_index()
        .sort_values("Over_30_Days", ascending=False)
        .head(10)
    )

    fig = px.bar(
        site_delay,
        x="SITE",
        y=["Over_30_Days", "Over_60_Days"],
        barmode="group",
        title="Top 10 Sites – Pending Requests Over 30 and 60 Days",
        labels={
            "value": "Pending Requests",
            "SITE": "Site",
            "variable": "Request Age"
        },
        color_discrete_sequence=["#14B8A6", "#F59E0B"],
        template="plotly_white"
    )

    fig.update_traces(
        texttemplate="%{y:,}",
        textposition="outside",
        textfont=dict(
            family="Arial",
            size=11,
            color="#14243A"
        ),
        cliponaxis=False,
        marker_line_width=0
    )

    fig.update_layout(
        height=500,
        bargap=0.22,
        bargroupgap=0.08,
        title=dict(
            font=dict(size=20, color="#14243A", family="Arial"),
            x=0.02
        ),
        xaxis=dict(
            title="Site",
            tickangle=-45,
            tickfont=dict(size=11, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Pending Requests",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            gridcolor="#E2E8F0",
            rangemode="tozero"
        ),
        legend=dict(
            title="Request Age",
            orientation="v",
            x=1.02,
            y=1,
            font=dict(size=11, color="#14243A")
        ),
        margin=dict(l=60, r=190, t=80, b=110),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="site_pending_age_comparison_chart"
    )


    # ---------------------------------
    # POTENTIAL DELAY DETAILED REPORT
    # ---------------------------------

    st.subheader("Potential Delay Detailed Report")

    delay_report = pending_df.copy()

    delay_report["AGE_GROUP"] = pd.cut(
        delay_report["AGE_DAYS"],
        bins=[-1, 30, 60, 90, float("inf")],
        labels=[
            "0-30 Days",
            "31-60 Days",
            "61-90 Days",
            "Above 90 Days"
        ]
    )

    delay_report = delay_report.sort_values(
        "AGE_DAYS",
        ascending=False
    )

    report_columns = [
        col for col in [
            "REQ_NO",
            "SITE",
            "CATEGORY",
            "PRIORITY",
            "STATUS",
            "RAISED_ON",
            "AGE_DAYS",
            "AGE_GROUP"
        ]
        if col in delay_report.columns
    ]

    delay_report = delay_report[report_columns]

    st.dataframe(
        delay_report,
        width="stretch",
        hide_index=True
    )

    st.download_button(
        label="Download Potential Delay Report (CSV)",
        data=delay_report.to_csv(index=False).encode("utf-8"),
        file_name="Potential_Delay_Detailed_Report.csv",
        mime="text/csv"
    )


    st.stop()


# ---------------------------------
# PAGE 12 - DATA QUALITY & RECONCILIATION
# ---------------------------------

if selected_page == "Data Quality & Reconciliation":

    st.markdown(
    '<div class="main-title">Data Quality & Reconciliation</div>',
    unsafe_allow_html=True
)

    st.markdown(
    '<div class="subtitle">'
    'Accepted, rejected and processed record validation'
    '</div>',
    unsafe_allow_html=True
)

    st.divider()

    con = get_connection()

    accepted_count = con.execute(
        "SELECT COUNT(*) FROM monthly_data"
    ).fetchone()[0]

    rejected_count = con.execute(
        "SELECT COUNT(*) FROM rejects"
    ).fetchone()[0]

    total_processed = accepted_count + rejected_count

    rejection_rate = (
        rejected_count / total_processed * 100
        if total_processed > 0 else 0
    )

    # OVERVIEW KPIs
    st.subheader("Data Quality Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Accepted Records", f"{accepted_count:,}")
    k2.metric("Rejected Records", f"{rejected_count:,}")
    k3.metric("Total Processed", f"{total_processed:,}")
    k4.metric("Rejection Rate", f"{rejection_rate:.2f}%")

    st.success(
        f"Reconciliation: {accepted_count:,} accepted + "
        f"{rejected_count:,} rejected = {total_processed:,} total records."
    )

    st.info(
        "Accepted records are counted from monthly_data and rejected "
        "records from rejects. This is a database-level record count."
    )


    # ---------------------------------
    # REJECTION REASONS ANALYSIS
    # ---------------------------------

    st.subheader("Rejection Reasons Analysis")

    rejection_df = con.execute("""
        SELECT
            reason_code,
            COUNT(*) AS rejected_records
        FROM rejects
        GROUP BY reason_code
        ORDER BY rejected_records DESC
    """).fetchdf()

    if not rejection_df.empty:

        fig = px.bar(
            rejection_df,
            x="reason_code",
            y="rejected_records",
            text="rejected_records",
            color="rejected_records",
            title="Rejected Records by Reason",
            color_continuous_scale=["#14B8A6", "#14243A"],
            template="plotly_white"
        )

        fig.update_traces(
            texttemplate="%{text:,}",
            textposition="outside",
            textangle=0,
            textfont=dict(
                family="Arial",
                size=12,
                color="#14243A"
            ),
            cliponaxis=False,
            marker_line_width=0
        )

        fig.update_layout(
            height=480,
            title=dict(
                font=dict(size=20, color="#14243A", family="Arial"),
                x=0.02
            ),
            xaxis=dict(
                title="Rejection Reason",
                tickfont=dict(size=11, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                showgrid=False,
                automargin=True
            ),
            yaxis=dict(
                title="Number of Rejected Records",
                tickfont=dict(size=12, color="#14243A"),
                title_font=dict(size=15, color="#14243A"),
                gridcolor="#E2E8F0",
                rangemode="tozero"
            ),
            coloraxis_showscale=False,
            margin=dict(l=65, r=40, t=80, b=110),
            plot_bgcolor="white",
            paper_bgcolor="white",
            hoverlabel=dict(
                bgcolor="white",
                font_size=13,
                font_family="Arial"
            )
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="rejected_records_reason_chart"
        )

    else:
        st.info("No rejected records found.")

    
    # ---------------------------------
    # MISSING VALUES ANALYSIS
    # ---------------------------------

    st.subheader("Missing Values Analysis")

    quality_df = con.execute(
        "SELECT * FROM monthly_data"
    ).fetchdf()

    important_columns = [
        col for col in [
            "REQ_NO",
            "RAISED_ON",
            "COMPLETED_ON",
            "SITE",
            "CATEGORY",
            "STATUS",
            "PRIORITY"
        ]
        if col in quality_df.columns
    ]

   
    missing_summary = pd.DataFrame({
        "Column": important_columns,
        "Missing Values": [
            (
                quality_df[col].isna()
                | quality_df[col].astype(str).str.strip().eq("")
            ).sum()
            for col in important_columns
        ]
    })

    missing_summary["Missing Percentage"] = (
        missing_summary["Missing Values"]
        / len(quality_df) * 100
    ).round(2)

    fig = px.bar(
        missing_summary,
        x="Column",
        y="Missing Values",
        text="Missing Values",
        title="Missing Values by Column",
        color="Missing Values",
        color_continuous_scale=["#14B8A6", "#14243A"],
        template="plotly_white"
    )

    fig.update_traces(
        texttemplate="%{text:,}",
        textposition="outside",
        textangle=0,
        textfont=dict(
            family="Arial",
            size=12,
            color="#14243A"
        ),
        cliponaxis=False,
        marker_line_width=0
    )

    fig.update_layout(
        height=460,
        title=dict(
            font=dict(size=20, color="#14243A", family="Arial"),
            x=0.02
        ),
        xaxis=dict(
            title="Column",
            tickfont=dict(size=11, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Missing Records",
            tickfont=dict(size=12, color="#14243A"),
            title_font=dict(size=15, color="#14243A"),
            gridcolor="#E2E8F0",
            rangemode="tozero"
        ),
        coloraxis_showscale=False,
        margin=dict(l=65, r=40, t=75, b=100),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13,
            font_family="Arial"
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="missing_values_by_column_chart"
    )

    st.dataframe(
        missing_summary,
        width="stretch",
        hide_index=True
    )

    
    # ---------------------------------
    # DUPLICATE RECORDS ANALYSIS
    # ---------------------------------

    st.subheader("Duplicate Records Analysis")

    exact_duplicates = int(
        quality_df.duplicated().sum()
    )

    request_counts = (
        quality_df["REQ_NO"]
        .dropna()
        .astype(str)
        .str.strip()
        .value_counts()
    )

    duplicate_requests = request_counts[
        request_counts > 1
    ]

    duplicate_req_groups = len(duplicate_requests)

    extra_duplicate_records = int(
        (duplicate_requests - 1).sum()
    )

    k1, k2, k3 = st.columns(3)

    k1.metric(
        "Exact Duplicate Rows",
        f"{exact_duplicates:,}"
    )

    k2.metric(
        "Duplicate Request Groups",
        f"{duplicate_req_groups:,}"
    )

    k3.metric(
        "Extra Duplicate Requests",
        f"{extra_duplicate_records:,}"
    )

    st.caption(
        "Exact duplicates compare all columns. Duplicate request groups "
        "identify REQ_NO values appearing more than once."
    )

    if duplicate_req_groups > 0:

        duplicate_report = (
            duplicate_requests
            .rename_axis("REQ_NO")
            .reset_index(name="Record Count")
        )

        st.subheader("Duplicate Request Number Details")

        st.dataframe(
            duplicate_report,
            width="stretch",
            hide_index=True
        )

    else:
        st.success("No duplicate request numbers found.")

    
    # ---------------------------------
    # DATA QUALITY SUMMARY REPORT
    # ---------------------------------

    st.subheader("Data Quality Summary Report")

    missing_total = int(
        missing_summary["Missing Values"].sum()
    )

    quality_summary = pd.DataFrame({
        "Metric": [
            "Accepted Records",
            "Rejected Records",
            "Total Processed Records",
            "Rejection Rate (%)",
            "Exact Duplicate Rows",
            "Duplicate Request Groups",
            "Extra Duplicate Records",
            "Total Missing Values"
        ],
        "Value": [
            accepted_count,
            rejected_count,
            total_processed,
            round(rejection_rate, 2),
            exact_duplicates,
            duplicate_req_groups,
            extra_duplicate_records,
            missing_total
        ]
    })

    st.dataframe(
        quality_summary,
        width="stretch",
        hide_index=True
    )

    # DOWNLOAD SUMMARY

    st.download_button(
        label="Download Data Quality Summary (CSV)",
        data=quality_summary.to_csv(index=False).encode("utf-8"),
        file_name="Data_Quality_Summary.csv",
        mime="text/csv"
    )

    # DOWNLOAD MISSING VALUES REPORT

    st.download_button(
        label="Download Missing Values Report (CSV)",
        data=missing_summary.to_csv(index=False).encode("utf-8"),
        file_name="Missing_Values_Report.csv",
        mime="text/csv"
    )



    st.stop()



# ---------------------------------
# EXECUTIVE SUMMARY PAGE
# ---------------------------------

st.markdown(
    '<div class="main-title">Executive Summary</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Aravali Estates | CivicPulse Service Analytics'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# ---------------------------------
# LOAD DATA
# ---------------------------------
try:
    df = load_data()
    # ---------------------------------
    # SIDEBAR BRANDING CARD
    # ---------------------------------

    st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <div class="brand-name">CIVICPULSE</div>
        <div class="brand-title">Analytics</div>
        <div style="
            color: #CBD5E1;
            font-size: 11px;
            margin-top: 5px;
        ">
            Aravali Estates | Service Intelligence
        </div>
    </div>
    """,
    unsafe_allow_html=True
    )

    # ---------------------------------
    # GLOBAL FILTERS
    # ---------------------------------

    st.sidebar.divider()
    st.sidebar.markdown(
    """
    <div style="
        background: #243B55;
        border-left: 4px solid #14B8A6;
        padding: 12px 14px;
        border-radius: 8px;
        margin: 10px 0 16px 0;
    ">
        <div style="
            color: #FFFFFF;
            font-size: 16px;
            font-weight: 750;
        ">
            ⚙️ GLOBAL FILTERS
        </div>
        <div style="
            color: #CBD5E1;
            font-size: 11px;
            margin-top: 4px;
        ">
            Refine your dashboard data
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

    df.columns = df.columns.str.strip()

    # Date filter
    date_col = next(
        (c for c in df.columns if c.upper() == "RAISED_ON"),
        None
    )

    if date_col:
        df[date_col] = pd.to_datetime(
            df[date_col],
            errors="coerce",
            dayfirst=True
        )

    valid_dates = df[date_col].dropna()

    if not valid_dates.empty:

        st.sidebar.markdown(
        """
        <div style="
            color: #5EEAD4;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 1px;
            margin: 18px 0 8px 0;
        ">
            📅 REQUEST DATE RANGE
        </div>
        """,
        unsafe_allow_html=True
    )

    start_date, end_date = st.sidebar.date_input(
        "Select period",
        value=(
            valid_dates.min().date(),
            valid_dates.max().date()
        ),
        format="DD/MM/YYYY",
        key="global_request_date",
        help="Date format: DD/MM/YYYY"
    )
    
    df = df[
                df[date_col].dt.date.between(
                    start_date, end_date
                )
            ]
    # CLEAR FILTERS CALLBACK

    def clear_global_filters():
        st.session_state["global_site_filter"] = []
        st.session_state["global_category_filter"] = []
        st.session_state["global_priority_filter"] = []
        st.session_state["filters_cleared"] = True

    def select_all_sites():
        st.session_state["global_site_filter"] = sites
    def select_all_categories():
        st.session_state["global_category_filter"] = categories
    def select_all_priorities():
        st.session_state["global_priority_filter"] = priorities

    # Site filter
    site_col = next(
        (c for c in df.columns if c.upper() == "SITE"),
        None
    )

    if site_col:
        sites = sorted(
            df[site_col].dropna().astype(str).unique()
        )

        st.sidebar.markdown(
            """
            <div style="
                color: #5EEAD4;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 1px;
                margin: 20px 0 8px 0;
            ">
                🏢 SITE FILTER
            </div>
            """,
            unsafe_allow_html=True
        )
        st.sidebar.button(
           "Select All Sites",
           key="select_all_sites",
           on_click=select_all_sites
        )

        selected_sites = st.sidebar.multiselect(
            "Choose Sites",
             sites,
            default=[],
            placeholder="Select one or more sites",
            key="global_site_filter"
       )

        if selected_sites:
         df = df[
        df[site_col].astype(str).isin(selected_sites)
    ] 
    # Category filter
    category_col = next(
        (c for c in df.columns if c.upper() == "CATEGORY"),
        None
    )

    if category_col:
        categories = sorted(
            df[category_col].dropna().astype(str).unique()
        )

        st.sidebar.markdown(
            """
            <div style="
                color: #5EEAD4;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 1px;
                margin: 20px 0 8px 0;
            ">
                📂 CATEGORY FILTER
            </div>
            """,
            unsafe_allow_html=True
    )
        st.sidebar.button(
         "Select All Categories",
        key="select_all_categories",
        on_click=select_all_categories
    )

    selected_categories = st.sidebar.multiselect(
        "Choose Categories",
         categories,
        default=[],
        placeholder="Select one or more categories",
        key="global_category_filter"
   )

    if selected_categories:
        df = df[
        df[category_col].astype(str).isin(
            selected_categories
        )
    ]

    # Priority filter
    priority_col = next(
        (c for c in df.columns if c.upper() == "PRIORITY"),
        None
    )

    if priority_col:
        priorities = sorted(
            df[priority_col].dropna().astype(str).unique()
        )

        st.sidebar.markdown(
            """
            <div style="
                color: #5EEAD4;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 1px;
                margin: 20px 0 8px 0;
             ">
                🎯 PRIORITY FILTER
            </div>
             """,
            unsafe_allow_html=True
    )
        st.sidebar.button(
        "Select All Priorities",
        key="select_all_priorities",
        on_click=select_all_priorities
    )

    selected_priorities = st.sidebar.multiselect(
        "Choose Priority",
         priorities,
        default=[],
        placeholder="Select one or more priorities",
        key="global_priority_filter"
    )
    
    if selected_priorities:
        df = df[
            df[priority_col].astype(str).isin(
                selected_priorities
            )
        ]

    # CLEAR ALL FILTERS BUTTON

    st.sidebar.button(
        "↺ Clear All Filters",
        use_container_width=True,
        key="clear_global_filters",
        on_click=clear_global_filters
    )

    # CLEAR FILTER SUCCESS MESSAGE

    if st.session_state.pop("filters_cleared", False):
        st.sidebar.success("All filters cleared!")

        # ACTIVE FILTER COUNT

        active_filter_count = (
          len(selected_sites)
        + len(selected_categories)
        + len(selected_priorities)
      )

        st.sidebar.caption(
           f"Active selections: {active_filter_count}"
     )
        

    # FILTER SUMMARY

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Applied Filters")

    st.sidebar.caption(
    f"Sites: {len(selected_sites)} selected"
    )

    st.sidebar.caption(
    f"Categories: {len(selected_categories)} selected"
    )

    st.sidebar.caption(
    f"Priorities: {len(selected_priorities)} selected"
    )
    # FILTERED RECORD COUNT

    st.sidebar.markdown("---")

    st.sidebar.markdown(
    f"""
    <div style="
        background: #243B55;
        border-left: 4px solid #14B8A6;
        padding: 14px;
        border-radius: 9px;
    ">
        <div style="
            color: #CBD5E1;
            font-size: 12px;
            font-weight: 600;
        ">
            FILTERED RECORDS
        </div>
        <div style="
            color: #FFFFFF;
            font-size: 25px;
            font-weight: 800;
            margin-top: 5px;
        ">
            {len(df):,}
        </div>
    </div>
    """,
    unsafe_allow_html=True
    )

    if df.empty:
        st.warning("No records available in monthly_data.")
        st.stop()

   
    # ---------------------------------
    # KPI CALCULATIONS
    # ---------------------------------

    total_requests = len(df)

    status_col = next(
        (c for c in df.columns if c.upper() == "STATUS"),
        None
    )

    if status_col:
        status = df[status_col].fillna("").astype(str).str.upper()

        completed = status.str.contains(
            "COMPLETED", regex=False
        ).sum()

        not_completed = total_requests - completed
    else:
        completed = 0
        not_completed = total_requests

    completion_rate = (
        completed / total_requests * 100
        if total_requests > 0 else 0
    )

    # ---------------------------------
    # KPI CARDS
    # ---------------------------------

    st.subheader("Key Performance Indicators")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Requests",
        f"{total_requests:,}"
    )

    c2.metric(
        "Completed Requests",
        f"{completed:,}"
    )

    c3.metric(
        "Pending Requests",
        f"{not_completed:,}"
    )

    c4.metric(
        "Completion Rate",
        f"{completion_rate:.1f}%"
    )

    st.divider()

    # ---------------------------------
    # MONTHLY REQUEST TREND
    # ---------------------------------

    st.subheader("Monthly Request Trend")

    if date_col and date_col in df.columns:

        monthly_trend = df.dropna(
            subset=[date_col]
        ).copy()

        monthly_trend["Month"] = (
            monthly_trend[date_col]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_counts = (
            monthly_trend.groupby("Month")
            .size()
            .reset_index(name="Requests")
        )

        
        fig = px.line(
            monthly_counts,
            x="Month",
            y="Requests",
            markers=True,
            title="Monthly Requests Raised",
            template="plotly_white"
        )

        fig.update_traces(
            line=dict(
                color="#0F766E",
                width=3,
                shape="spline"
            ),
            marker=dict(
                size=9,
                color="#0F766E",
                line=dict(
                    color="#FFFFFF",
                    width=2
                )
            ),
            mode="lines+markers+text",
            text=monthly_counts["Requests"],
            textposition="top center",
            textfont=dict(
                family="Arial",
                size=11,
                color="#172B4D"
            ),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Requests: %{y:,}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            height=420,
            margin=dict(l=65, r=30, t=70, b=65),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(
                family="Arial",
                size=13,
                color="#172B4D"
            ),
            title=dict(
                font=dict(size=19, color="#172B4D"),
                x=0.02
            ),
            xaxis=dict(
                title="Month",
                showgrid=False,
                tickfont=dict(size=12, color="#172B4D")
            ),
            yaxis=dict(
                title="Requests",
                showgrid=True,
                gridcolor="#E2E8F0",
                zeroline=False
            ),
            hoverlabel=dict(
                bgcolor="#172B4D",
                font=dict(color="#FFFFFF")
            )
        )

        st.plotly_chart(fig, width="stretch")


    # ---------------------------------
    # STATUS AND SITE ANALYSIS
    # ---------------------------------

    st.subheader("Request Analysis")

    col1, col2 = st.columns(2)

    if status_col:

        status_counts = (
         df[status_col]
         .fillna("Unknown")
         .astype(str)
         .str.strip()
         .str.upper()
         .value_counts()
        .rename_axis("Status")
        .reset_index(name="Count")
     )

        status_counts.columns = ["Status", "Count"]

    with col1:

        fig = px.pie(
                status_counts,
                names="Status",
                values="Count",
                hole=0.62,
                title="Request Status Distribution",
                template="plotly_white",
                color_discrete_sequence=[
                    "#243B55",
                    "#14B8A6",
                    "#F59E0B",
                    "#64748B"
                ]
            )

        fig.update_traces(
                textposition="outside",
                textinfo="label+value+percent",
                textfont=dict(
                    family="Arial",
                    size=12,
                    color="#14243A"
                ),
                automargin=True,
                marker=dict(
                    line=dict(
                        color="#FFFFFF",
                        width=3
                    )
                ),
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Requests: %{value:,}<br>"
                    "Percentage: %{percent}"
                    "<extra></extra>"
                )
            )

    total_requests = status_counts["Count"].sum()

    fig.add_annotation(
                text=(
                    f"<b>{total_requests:,}</b>"
                    "<br><span style='font-size:12px'>Total Requests</span>"
                ),
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(
                    family="Arial",
                    size=20,
                    color="#14243A"
                )
            )

    fig.update_layout(
                height=420,
                margin=dict(l=30, r=30, t=65, b=45),
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                font=dict(
                    family="Arial",
                    size=13,
                    color="#14243A"
                ),
                title=dict(
                    font=dict(size=19, color="#14243A"),
                    x=0.02
                ),
                legend=dict(
                    orientation="v",
                    x=1.02,
                    y=0.5,
                    xanchor="left",
                    yanchor="middle",
                    font=dict(
                        family="Arial",
                        size=13,
                        color="#14243A"
                )
            ))

    st.plotly_chart(fig, width="stretch")

    if site_col:

        site_counts = (
            df[site_col]
            .fillna("Unknown")
            .astype(str)
            .value_counts()
            .head(10)
            .reset_index()
        )

        site_counts.columns = ["Site", "Requests"]

        
        fig = px.bar(
                site_counts,
                x="Site",
                y="Requests",
                title="Top 10 Sites by Request Volume",
                template="plotly_white",
                color="Requests",
                color_continuous_scale=["#A7F3D0", "#14B8A6", "#243B55"],
                text="Requests"
            )

        fig.update_traces(
                textposition="outside",
                textfont=dict(
                    family="Arial",
                    size=12,
                    color="#14243A"
                ),
                marker_line_width=0,
                cliponaxis=False
            )

        fig.update_layout(
                height=420,
                margin=dict(l=55, r=25, t=65, b=100),
                coloraxis_showscale=False,
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                font=dict(
                    family="Arial",
                    color="#14243A",
                    size=13
                ),
                title=dict(
                    font=dict(size=19, color="#14243A"),
                    x=0.02
                ),
                xaxis=dict(
                    title="Site",
                    tickangle=-30,
                    tickfont=dict(size=10, color="#14243A"),
                    showgrid=False,
                    automargin=True
                ),
                yaxis=dict(
                    title="Requests",
                    gridcolor="#E2E8F0",
                    showgrid=True,
                    zeroline=False
                )
            )

        st.plotly_chart(fig, width="stretch")
            
    # SITE PERFORMANCE CHART

    st.subheader("Site Performance Analysis")

    site_performance = df.copy()

    site_performance["IS_COMPLETED"] = (
        site_performance["STATUS"]
        .astype(str)
        .str.upper()
        .str.contains("COMPLETED")
    )

    performance = (
        site_performance.groupby("SITE")
        .agg(
            total_requests=("SITE", "count"),
            completed_requests=("IS_COMPLETED", "sum")
        )
        .reset_index()
   )

    performance["pending_requests"] = (
        performance["total_requests"]
        - performance["completed_requests"]
    )

    top_sites = performance.nlargest(10, "total_requests")

    performance_chart = top_sites.melt(
       id_vars="SITE",
       value_vars=[
           "total_requests",
           "completed_requests",
           "pending_requests"
       ],
       var_name="Request Type",
       value_name="Request Count"
   )
    
    fig = px.bar(
        performance_chart,
        x="SITE",
        y="Request Count",
        color="Request Type",
        barmode="group",
        title="Top 10 Sites – Request Performance",
        template="plotly_white",
        color_discrete_map={
            "total_requests": "#172B4D",
            "completed_requests": "#0F766E",
            "pending_requests": "#F59E0B"
        },
        text="Request Count"
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(
            family="Arial",
            size=11,
            color="#172B4D"
        ),
        cliponaxis=False,
        marker_line_width=0,
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Request Type: %{fullData.name}<br>"
            "Requests: %{y:,}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        height=460,
        bargap=0.22,
        bargroupgap=0.10,
        margin=dict(l=65, r=30, t=75, b=100),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=13,
            color="#172B4D"
        ),
        title=dict(
            font=dict(size=19, color="#172B4D"),
            x=0.02
        ),
        legend=dict(
            title="Request Type",
            orientation="h",
            y=1.02,
            x=1,
            xanchor="right"
        ),
        xaxis=dict(
            title="Site",
            tickangle=-30,
            tickfont=dict(size=11, color="#172B4D"),
            showgrid=False,
            automargin=True
        ),
        yaxis=dict(
            title="Request Count",
            gridcolor="#E2E8F0",
            showgrid=True,
            zeroline=False
        )
    )

    st.plotly_chart(fig, width="stretch")


    # ---------------------------------
    # DATA QUALITY & RECONCILIATION
    # ---------------------------------

    st.divider()

    st.subheader("Data Quality & Reconciliation")

    con = get_connection()

    quality = con.execute("""
        SELECT COUNT(*) AS accepted_count
        FROM monthly_data
    """).fetchone()[0]

    rejects = con.execute("""
        SELECT COUNT(*) AS rejected_count
        FROM rejects
    """).fetchone()[0]

    total_processed = quality + rejects

    rejection_rate = (
        rejects / total_processed * 100
        if total_processed > 0 else 0
    )

    q1, q2, q3, q4 = st.columns(4)

    q1.metric("Accepted Records", f"{quality:,}")
    q2.metric("Rejected Records", f"{rejects:,}")
    q3.metric("Total Processed", f"{total_processed:,}")
    q4.metric("Rejection Rate", f"{rejection_rate:.2f}%")

    # Reject reason analysis

    st.subheader("Rejection Reasons")

    reject_reasons = con.execute("""
        SELECT
            reason_code,
            COUNT(*) AS record_count
        FROM rejects
        GROUP BY reason_code
        ORDER BY record_count DESC
    """).fetchdf()

    if not reject_reasons.empty:

       
        fig = px.bar(
            reject_reasons.sort_values("record_count"),
            x="record_count",
            y="reason_code",
            color="record_count",
            color_continuous_scale=["#99F6E4", "#0F766E", "#172B4D"],
            text="record_count",
            title="Rejected Records by Reason",
            template="plotly_white"
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(
                family="Arial",
                size=12,
                color="#172B4D"
            ),
            marker_line_width=0,
            cliponaxis=False,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Rejected Records: %{x:,}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            height=420,
            title=dict(
                font=dict(size=19, color="#172B4D"),
                x=0.02
            ),
            xaxis_title="Record Count",
            yaxis_title="Rejection Reason",
            font=dict(family="Arial", size=13, color="#172B4D"),
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            coloraxis_showscale=False,
            margin=dict(l=35, r=65, t=70, b=55),
            xaxis=dict(
                showgrid=True,
                gridcolor="#E2E8F0",
                zeroline=False
            ),
            yaxis=dict(
                showgrid=False,
                automargin=True
            )
        )

        st.plotly_chart(fig, width="stretch")


    else:

        st.info("No rejected records found.")

    st.caption(
        "Reconciliation uses full database totals, "
        "independent of dashboard filters."
    )

    # ---------------------------------
    # DATA PREVIEW
    # ---------------------------------

    st.markdown(
        '<div class="main-title" style="font-size:22px;">'
        'Request Data Preview</div>',
        unsafe_allow_html=True
)

    st.markdown(
        '<div class="subtitle">'
        'Preview of accepted service request records'
        '</div>',
        unsafe_allow_html=True
)

    st.caption(
        f"Showing the first 10 records from "
        f"{total_requests:,} processed records."
)

    st.dataframe(
       df.head(10),
    width="stretch",
    hide_index=True,
    height=380
)

    st.markdown(
    """
    <div style="
        background: #ECFDF5;
        border: 1px solid #A7F3D0;
        border-left: 5px solid #10B981;
        padding: 14px 18px;
        border-radius: 10px;
        margin-top: 20px;
    ">
        <div style="
            color: #065F46;
            font-size: 15px;
            font-weight: 750;
        ">
            ✓ Dashboard Connected Successfully
        </div>
        <div style="
            color: #047857;
            font-size: 12px;
            margin-top: 4px;
        ">
            Data is being loaded from the DuckDB database.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

except Exception as e:

    st.error(f"Dashboard error: {e}")
    st.info("Check the database path and table structure.")