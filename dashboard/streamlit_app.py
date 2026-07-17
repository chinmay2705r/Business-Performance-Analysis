"""
Business Performance Analytics Dashboard — Technology Consulting Company
Interactive Streamlit dashboard.

Run locally:
    streamlit run dashboard/streamlit_app.py

Deploy for free (to get a shareable link for your CV/GitHub):
    1. Push this repo to GitHub
    2. Go to https://streamlit.io/cloud, sign in with GitHub
    3. "New app" -> pick this repo -> main file path: dashboard/streamlit_app.py
    4. Deploy. You'll get a public URL like https://<name>.streamlit.app
"""

import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Consulting Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


@st.cache_data
def load_data():
    leads = pd.read_csv(f"{DATA_DIR}/leads.csv", parse_dates=["date"])
    clients = pd.read_csv(f"{DATA_DIR}/clients.csv", parse_dates=["acquisition_date"])
    projects = pd.read_csv(f"{DATA_DIR}/projects.csv", parse_dates=["start_date", "end_date"])
    employees = pd.read_csv(f"{DATA_DIR}/employees.csv", parse_dates=["hire_date"])
    time_logs = pd.read_csv(f"{DATA_DIR}/time_logs.csv", parse_dates=["date"])
    finance = pd.read_csv(f"{DATA_DIR}/finance.csv")

    projects["actual_duration_days"] = (projects["end_date"] - projects["start_date"]).dt.days
    projects["margin"] = projects["actual_revenue"] - projects["budget"]
    projects["margin_pct"] = (projects["margin"] / projects["budget"]) * 100
    projects["start_year"] = projects["start_date"].dt.year

    return leads, clients, projects, employees, time_logs, finance


leads, clients, projects, employees, time_logs, finance = load_data()

# ----------------------------------------------------------------- SIDEBAR --
st.sidebar.title("📊 Filters")
st.sidebar.caption(
    "Business Performance Analytics Dashboard\nTechnology Consulting Company (synthetic data)"
)

years = sorted(projects["start_year"].dropna().unique().tolist())
year_filter = st.sidebar.multiselect("Project start year", years, default=years)

services = sorted(projects["service_type"].unique().tolist())
service_filter = st.sidebar.multiselect("Service type", services, default=services)

industries = sorted(clients["industry"].unique().tolist())
industry_filter = st.sidebar.multiselect("Client industry", industries, default=industries)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Data: synthetically generated, seeded & reproducible "
    "(`scripts/generate_data.py`). See main README for schema."
)

# Apply filters
clients_f = clients[clients["industry"].isin(industry_filter)]
projects_f = projects[
    projects["start_year"].isin(year_filter)
    & projects["service_type"].isin(service_filter)
    & projects["client_id"].isin(clients_f["client_id"])
]
finance_f = finance[finance["project_id"].isin(projects_f["project_id"])]
time_logs_f = time_logs[time_logs["project_id"].isin(projects_f["project_id"])]

# --------------------------------------------------------------- KPI ROW ---
st.title("Business Performance Analytics Dashboard")
st.caption("Technology Consulting Company — Lead-to-Cash Overview")

col1, col2, col3, col4, col5 = st.columns(5)

conv_rate = (leads["status"] == "Converted").mean() * 100
total_revenue = finance_f["amount"].sum()
total_profit = finance_f["profit"].sum()
profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0
on_time_rate = (projects_f["delay_flag"] == "On Time").mean() * 100 if len(projects_f) else 0

util = time_logs_f.groupby("emp_id").agg(
    total_hours=("hours_logged", "sum"), billable_hours=("billable_hours", "sum")
)
overall_util = (
    util["billable_hours"].sum() / util["total_hours"].sum() * 100
    if util["total_hours"].sum() else 0
)

col1.metric("Lead Conversion Rate", f"{conv_rate:.1f}%")
col2.metric("Total Revenue", f"${total_revenue:,.0f}")
col3.metric("Profit Margin", f"{profit_margin:.1f}%")
col4.metric("On-Time Delivery", f"{on_time_rate:.1f}%")
col5.metric("Utilization Rate", f"{overall_util:.1f}%")

st.markdown("---")

# ------------------------------------------------------------------ TABS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["🎯 Lead Funnel", "📦 Project Delivery", "👥 Utilization", "💰 Finance", "🔁 Retention"]
)

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        by_source = leads.groupby("source")["status"].apply(
            lambda s: (s == "Converted").mean() * 100
        ).sort_values(ascending=False).reset_index(name="conversion_rate")
        fig = px.bar(by_source, x="conversion_rate", y="source", orientation="h",
                     title="Conversion Rate by Lead Source (%)",
                     color="conversion_rate", color_continuous_scale="Blues")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        status_counts = leads["status"].value_counts().reset_index()
        status_counts.columns = ["status", "count"]
        fig = px.pie(status_counts, names="status", values="count", title="Lead Status Breakdown",
                     hole=0.45)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Leads over time")
    leads_by_month = leads.set_index("date").resample("ME")["lead_id"].count().reset_index()
    fig = px.line(leads_by_month, x="date", y="lead_id", title="Monthly Lead Volume")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        delay_by_service = projects_f.groupby("service_type")["delay_flag"].apply(
            lambda s: (s == "Delayed").mean() * 100
        ).sort_values(ascending=False).reset_index(name="delay_rate")
        fig = px.bar(delay_by_service, x="delay_rate", y="service_type", orientation="h",
                     title="Delay Rate by Service Type (%)",
                     color="delay_rate", color_continuous_scale="Oranges")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.histogram(projects_f, x="actual_duration_days", nbins=25,
                            title="Project Duration Distribution (days)")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Budget vs. Actual Revenue by Project")
    fig = px.scatter(projects_f, x="budget", y="actual_revenue", color="service_type",
                      hover_data=["project_id", "delay_flag"],
                      title="Budget vs. Actual Revenue (color = service type)")
    fig.add_shape(type="line", x0=0, y0=0,
                  x1=projects_f["budget"].max(), y1=projects_f["budget"].max(),
                  line=dict(dash="dash", color="gray"))
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    emp_util = time_logs_f.groupby("emp_id").agg(
        total_hours=("hours_logged", "sum"), billable_hours=("billable_hours", "sum")
    ).reset_index()
    emp_util["utilization_rate"] = emp_util["billable_hours"] / emp_util["total_hours"] * 100
    emp_util = emp_util.merge(employees[["emp_id", "emp_name", "team", "role"]], on="emp_id")

    c1, c2 = st.columns(2)
    with c1:
        team_util = emp_util.groupby("team")["utilization_rate"].mean().sort_values(
            ascending=False).reset_index()
        fig = px.bar(team_util, x="team", y="utilization_rate",
                     title="Avg Utilization Rate by Team (%)",
                     color="utilization_rate", color_continuous_scale="Greens")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        role_util = emp_util.groupby("role")["utilization_rate"].mean().sort_values(
            ascending=False).reset_index()
        fig = px.bar(role_util, x="role", y="utilization_rate",
                     title="Avg Utilization Rate by Role (%)",
                     color="utilization_rate", color_continuous_scale="Teal")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 10 most utilized employees")
    st.dataframe(
        emp_util.sort_values("utilization_rate", ascending=False)
        .head(10)[["emp_name", "team", "role", "total_hours", "billable_hours", "utilization_rate"]]
        .style.format({"utilization_rate": "{:.1f}%", "total_hours": "{:.0f}", "billable_hours": "{:.0f}"}),
        use_container_width=True,
    )

with tab4:
    c1, c2 = st.columns(2)
    with c1:
        rev_by_service = projects_f.groupby("service_type")["actual_revenue"].sum().sort_values(
            ascending=False).reset_index()
        fig = px.bar(rev_by_service, x="actual_revenue", y="service_type", orientation="h",
                     title="Total Revenue by Service Type ($)",
                     color="actual_revenue", color_continuous_scale="Purples")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        proj_fin = projects_f.merge(
            finance_f.groupby("project_id")["profit"].sum().reset_index(),
            on="project_id", how="left"
        )
        margin_by_service = (
            proj_fin.groupby("service_type")["profit"].sum()
            / proj_fin.groupby("service_type")["actual_revenue"].sum() * 100
        ).sort_values(ascending=False).reset_index(name="margin_pct")
        fig = px.bar(margin_by_service, x="service_type", y="margin_pct",
                     title="Profit Margin by Service Type (%)",
                     color="margin_pct", color_continuous_scale="RdYlGn")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Payment status breakdown")
    pay_status = finance_f["payment_status"].value_counts().reset_index()
    pay_status.columns = ["payment_status", "count"]
    fig = px.pie(pay_status, names="payment_status", values="count", hole=0.45,
                 title="Invoice Payment Status")
    st.plotly_chart(fig, use_container_width=True)

with tab5:
    retention_rate = (clients_f["retention_flag"] == "Repeat").mean() * 100
    st.metric("Overall Client Retention Rate", f"{retention_rate:.1f}%")

    retention_by_industry = clients_f.groupby("industry")["retention_flag"].apply(
        lambda s: (s == "Repeat").mean() * 100
    ).sort_values(ascending=False).reset_index(name="retention_rate")
    fig = px.bar(retention_by_industry, x="retention_rate", y="industry", orientation="h",
                 title="Retention Rate by Industry (%)",
                 color="retention_rate", color_continuous_scale="Blues")
    st.plotly_chart(fig, use_container_width=True)

    retention_by_source = clients_f.groupby("lead_source")["retention_flag"].apply(
        lambda s: (s == "Repeat").mean() * 100
    ).sort_values(ascending=False).reset_index(name="retention_rate")
    fig = px.bar(retention_by_source, x="lead_source", y="retention_rate",
                 title="Retention Rate by Original Lead Source (%)",
                 color="retention_rate", color_continuous_scale="Cividis")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.caption(
    "Built with Streamlit · Data is synthetic, generated for portfolio/demo purposes · "
    "See project README for data schema and methodology."
)
