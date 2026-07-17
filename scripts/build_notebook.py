import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text))

def code(text):
    cells.append(nbf.v4.new_code_cell(text))

md("""# Business Performance Analytics Dashboard — Technology Consulting Company

**Goal:** Analyze how the business acquires clients, delivers projects, uses employee
time, and earns revenue — then turn that into KPIs and actionable insights.

**Data:** 6 related tables (`leads`, `clients`, `projects`, `employees`, `time_logs`,
`finance`) simulating a mid-size technology consulting firm. See `../README.md` for
schema details and data provenance.

**Sections**
1. Load & clean data
2. Lead → Client conversion funnel
3. Project delivery performance
4. Employee utilization
5. Financial performance (revenue, cost, profit)
6. Client retention
7. Summary of KPIs & recommendations
""")

code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (9, 5)

DATA_DIR = "../data"

leads = pd.read_csv(f"{DATA_DIR}/leads.csv", parse_dates=["date"])
clients = pd.read_csv(f"{DATA_DIR}/clients.csv", parse_dates=["acquisition_date"])
projects = pd.read_csv(f"{DATA_DIR}/projects.csv", parse_dates=["start_date", "end_date"])
employees = pd.read_csv(f"{DATA_DIR}/employees.csv", parse_dates=["hire_date"])
time_logs = pd.read_csv(f"{DATA_DIR}/time_logs.csv", parse_dates=["date"])
finance = pd.read_csv(f"{DATA_DIR}/finance.csv")

for name, df in [("leads", leads), ("clients", clients), ("projects", projects),
                  ("employees", employees), ("time_logs", time_logs), ("finance", finance)]:
    print(f"{name}: {df.shape}")
""")

md("## 1. Data cleaning")
code("""# Check for nulls / duplicates
for name, df in [("leads", leads), ("clients", clients), ("projects", projects),
                  ("employees", employees), ("time_logs", time_logs), ("finance", finance)]:
    print(name, "nulls:", df.isnull().sum().sum(), "| dupes:", df.duplicated().sum())

# Derived columns
projects["actual_duration_days"] = (projects["end_date"] - projects["start_date"]).dt.days
projects["margin"] = projects["actual_revenue"] - projects["budget"]
projects["margin_pct"] = (projects["margin"] / projects["budget"]) * 100
""")

md("""## 2. Lead → Client conversion funnel

**KPI: Lead Conversion Rate** = Converted leads / Total leads""")
code("""conv_rate = (leads["status"] == "Converted").mean() * 100
print(f"Overall lead conversion rate: {conv_rate:.1f}%")

by_source = leads.groupby("source")["status"].apply(
    lambda s: (s == "Converted").mean() * 100
).sort_values(ascending=False)
print(by_source)

by_source.plot(kind="barh", color="#3B7DD8", title="Conversion Rate by Lead Source (%)")
plt.xlabel("Conversion rate (%)")
plt.tight_layout()
plt.savefig("../images/conversion_by_source.png", dpi=140)
plt.show()
""")

md("""**KPI: Client Acquisition Cost (CAC)**

Approximated here as total marketing/sales-attributable lead value spent on *lost* +
*converted* leads, divided by number of new clients acquired — a simplified proxy since
this dataset doesn't track actual marketing spend.""")
code("""# Simplified CAC proxy using a fixed cost-per-lead assumption
COST_PER_LEAD = 150  # assumed average outreach + sales cost per lead, in $
total_leads_worked = len(leads)
n_new_clients = clients["client_id"].nunique()
cac = (total_leads_worked * COST_PER_LEAD) / n_new_clients
print(f"Approx. Client Acquisition Cost (CAC): ${cac:,.2f}")
""")

md("## 3. Project delivery performance")
code("""on_time_rate = (projects["delay_flag"] == "On Time").mean() * 100
avg_duration = projects["actual_duration_days"].mean()
print(f"On-time delivery rate: {on_time_rate:.1f}%")
print(f"Average project duration: {avg_duration:.0f} days")

delay_by_service = projects.groupby("service_type")["delay_flag"].apply(
    lambda s: (s == "Delayed").mean() * 100
).sort_values(ascending=False)

delay_by_service.plot(kind="barh", color="#D8763B", title="Delay Rate by Service Type (%)")
plt.xlabel("Delay rate (%)")
plt.tight_layout()
plt.savefig("../images/delay_by_service.png", dpi=140)
plt.show()
""")

md("""## 4. Employee utilization

**KPI: Utilization Rate** = billable hours / total hours logged""")
code("""emp_util = time_logs.groupby("emp_id").agg(
    total_hours=("hours_logged", "sum"),
    billable_hours=("billable_hours", "sum")
)
emp_util["utilization_rate"] = emp_util["billable_hours"] / emp_util["total_hours"] * 100
emp_util = emp_util.merge(employees.set_index("emp_id")[["emp_name", "team", "role"]],
                           left_index=True, right_index=True)

overall_util = emp_util["billable_hours"].sum() / emp_util["total_hours"].sum() * 100
print(f"Overall utilization rate: {overall_util:.1f}%")

team_util = emp_util.groupby("team")["utilization_rate"].mean().sort_values(ascending=False)
team_util.plot(kind="bar", color="#3BAE8C", title="Avg Utilization Rate by Team (%)")
plt.ylabel("Utilization rate (%)")
plt.tight_layout()
plt.savefig("../images/utilization_by_team.png", dpi=140)
plt.show()

emp_util.sort_values("utilization_rate", ascending=False).head(10)
""")

md("## 5. Financial performance")
code("""rev_by_service = projects.groupby("service_type")["actual_revenue"].sum().sort_values(ascending=False)
rev_by_service.plot(kind="barh", color="#7B3BD8", title="Total Revenue by Service Type ($)")
plt.xlabel("Revenue ($)")
plt.tight_layout()
plt.savefig("../images/revenue_by_service.png", dpi=140)
plt.show()

total_revenue = finance["amount"].sum()
total_cost = finance["cost"].sum()
total_profit = finance["profit"].sum()
profit_margin = total_profit / total_revenue * 100

print(f"Total revenue:  ${total_revenue:,.0f}")
print(f"Total cost:     ${total_cost:,.0f}")
print(f"Total profit:   ${total_profit:,.0f}")
print(f"Profit margin:  {profit_margin:.1f}%")

n_consultants = employees["emp_id"].nunique()
revenue_per_consultant = total_revenue / n_consultants
print(f"Revenue per consultant: ${revenue_per_consultant:,.0f}")
""")

md("""**KPI: Profit margin by service type**""")
code("""proj_finance = projects.merge(
    finance.groupby("project_id")["profit"].sum().reset_index(),
    on="project_id", how="left"
)
margin_by_service = (proj_finance.groupby("service_type")["profit"].sum()
                      / proj_finance.groupby("service_type")["actual_revenue"].sum() * 100
                      ).sort_values(ascending=False)
margin_by_service.plot(kind="bar", color="#D83B6B", title="Profit Margin by Service Type (%)")
plt.ylabel("Profit margin (%)")
plt.tight_layout()
plt.savefig("../images/margin_by_service.png", dpi=140)
plt.show()
""")

md("## 6. Client retention")
code("""retention_rate = (clients["retention_flag"] == "Repeat").mean() * 100
print(f"Repeat client (retention) rate: {retention_rate:.1f}%")

retention_by_industry = clients.groupby("industry")["retention_flag"].apply(
    lambda s: (s == "Repeat").mean() * 100
).sort_values(ascending=False)

retention_by_industry.plot(kind="barh", color="#3B5FD8", title="Retention Rate by Industry (%)")
plt.xlabel("Retention rate (%)")
plt.tight_layout()
plt.savefig("../images/retention_by_industry.png", dpi=140)
plt.show()
""")

md("""## 7. KPI Summary & Recommendations

| KPI | Value |
|---|---|
| Lead conversion rate | printed above |
| Approx. CAC | printed above |
| On-time delivery rate | printed above |
| Overall utilization rate | printed above |
| Profit margin | printed above |
| Revenue per consultant | printed above |
| Client retention rate | printed above |

**Sample recommendations (fill in with your own numbers once you run the notebook):**
- Reallocate lead-gen spend toward the highest-converting source(s).
- Investigate the service line(s) with the highest delay rate — likely a
  scoping/resourcing issue.
- Balance workload across teams with the lowest utilization to protect margins.
- Prioritize account growth in industries with the highest retention rate.
""")

nb["cells"] = cells
with open("../notebooks/consulting_analytics_dashboard.ipynb", "w") as f:
    nbf.write(nb, f)

print("Notebook written.")
