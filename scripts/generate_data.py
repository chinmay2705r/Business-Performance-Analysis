"""
Synthetic dataset generator for the Business Performance Analytics Dashboard
(technology consulting company use case).

Generates 6 related CSV tables into ../data/:
  leads.csv, clients.csv, projects.csv, employees.csv, time_logs.csv, finance.csv

Run:  python generate_data.py
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import timedelta
from faker import Faker

random.seed(42)
np.random.seed(42)
fake = Faker()
Faker.seed(42)

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT_DIR, exist_ok=True)

START_DATE = pd.Timestamp("2023-01-01")
END_DATE = pd.Timestamp("2025-12-31")

INDUSTRIES = ["Finance", "Healthcare", "Retail", "Manufacturing", "Education",
              "Technology", "Logistics", "Energy", "Media", "Real Estate"]
REGIONS = ["North America", "Europe", "Asia Pacific", "Middle East", "India", "Latin America"]
LEAD_SOURCES = ["Referral", "LinkedIn Outreach", "Website Inquiry", "Cold Email",
                "Industry Conference", "Partner Network", "Webinar", "Paid Ads"]
SERVICE_TYPES = ["Data Analytics", "Cloud Migration", "IT Strategy Consulting",
                  "Process Automation", "Cybersecurity Advisory", "Digital Transformation",
                  "Business Intelligence", "Software Implementation"]
ROLES = ["Junior Consultant", "Consultant", "Senior Consultant", "Team Lead",
         "Project Manager", "Principal Consultant"]
TEAMS = ["Analytics", "Cloud", "Strategy", "Automation", "Security", "BI & Reporting"]
SKILL_LEVELS = ["Entry", "Intermediate", "Advanced", "Expert"]


def random_date(start, end):
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, max(delta, 1)))


# ---------------------------------------------------------------- LEADS ----
N_LEADS = 1500
lead_ids = [f"L{1000+i}" for i in range(N_LEADS)]
lead_dates = [random_date(START_DATE, END_DATE) for _ in range(N_LEADS)]
lead_status_weights = [0.42, 0.30, 0.28]  # Lost, Open, Converted
lead_status = np.random.choice(["Lost", "Open", "Converted"], size=N_LEADS, p=lead_status_weights)

leads = pd.DataFrame({
    "lead_id": lead_ids,
    "source": np.random.choice(LEAD_SOURCES, N_LEADS,
                                p=[0.20, 0.15, 0.15, 0.10, 0.12, 0.10, 0.10, 0.08]),
    "industry": np.random.choice(INDUSTRIES, N_LEADS),
    "region": np.random.choice(REGIONS, N_LEADS),
    "date": lead_dates,
    "status": lead_status,
    "expected_value": np.round(np.random.gamma(4, 6000, N_LEADS), 2),
})
leads.to_csv(os.path.join(OUT_DIR, "leads.csv"), index=False)

# -------------------------------------------------------------- CLIENTS ----
converted_leads = leads[leads.status == "Converted"].reset_index(drop=True)
N_CLIENTS = len(converted_leads)
client_ids = [f"C{2000+i}" for i in range(N_CLIENTS)]

clients = pd.DataFrame({
    "client_id": client_ids,
    "client_name": [fake.company() for _ in range(N_CLIENTS)],
    "industry": converted_leads["industry"],
    "region": converted_leads["region"],
    "acquisition_date": converted_leads["date"] + pd.to_timedelta(
        np.random.randint(5, 45, N_CLIENTS), unit="D"),
    "lead_source": converted_leads["source"],
    "retention_flag": np.random.choice(["Repeat", "One-time"], N_CLIENTS, p=[0.38, 0.62]),
})
clients.to_csv(os.path.join(OUT_DIR, "clients.csv"), index=False)

# ------------------------------------------------------------- PROJECTS ----
# Repeat clients get 2-4 projects, one-time clients get 1
project_rows = []
pid_counter = 3000
for _, row in clients.iterrows():
    n_projects = np.random.randint(2, 5) if row.retention_flag == "Repeat" else 1
    proj_start = row.acquisition_date
    for _ in range(n_projects):
        proj_start = proj_start + timedelta(days=random.randint(10, 200))
        if proj_start > END_DATE:
            break
        service = random.choice(SERVICE_TYPES)
        budget = round(np.random.gamma(5, 9000), 2)
        planned_days = random.randint(20, 180)
        delay_days = max(0, int(np.random.normal(8, 15)))
        actual_days = planned_days + delay_days
        proj_end = proj_start + timedelta(days=actual_days)
        revenue_factor = np.random.normal(1.05, 0.15)
        actual_revenue = round(max(budget * revenue_factor, budget * 0.6), 2)
        project_rows.append({
            "project_id": f"P{pid_counter}",
            "client_id": row.client_id,
            "service_type": service,
            "start_date": proj_start,
            "end_date": proj_end,
            "planned_duration_days": planned_days,
            "budget": budget,
            "actual_revenue": actual_revenue,
            "delay_flag": "Delayed" if delay_days > 5 else "On Time",
        })
        pid_counter += 1

projects = pd.DataFrame(project_rows)
projects.to_csv(os.path.join(OUT_DIR, "projects.csv"), index=False)

# ------------------------------------------------------------ EMPLOYEES ----
N_EMP = 60
emp_ids = [f"E{4000+i}" for i in range(N_EMP)]
employees = pd.DataFrame({
    "emp_id": emp_ids,
    "emp_name": [fake.name() for _ in range(N_EMP)],
    "role": np.random.choice(ROLES, N_EMP, p=[0.25, 0.28, 0.20, 0.12, 0.10, 0.05]),
    "team": np.random.choice(TEAMS, N_EMP),
    "skill_level": np.random.choice(SKILL_LEVELS, N_EMP, p=[0.2, 0.35, 0.3, 0.15]),
    "hire_date": [random_date(pd.Timestamp("2019-01-01"), END_DATE) for _ in range(N_EMP)],
})
employees.to_csv(os.path.join(OUT_DIR, "employees.csv"), index=False)

# ------------------------------------------------------------ TIME LOGS ----
time_log_rows = []
for _, proj in projects.iterrows():
    n_assigned = np.random.randint(2, 6)
    assigned_emps = np.random.choice(emp_ids, size=n_assigned, replace=False)
    duration = max((proj.end_date - proj.start_date).days, 1)
    n_log_entries = min(duration, np.random.randint(15, 60))
    for _ in range(n_log_entries):
        log_date = proj.start_date + timedelta(days=random.randint(0, duration - 1))
        emp = random.choice(assigned_emps)
        hours = round(np.random.uniform(1, 9), 1)
        billable = round(hours * np.random.uniform(0.6, 1.0), 1)
        time_log_rows.append({
            "emp_id": emp,
            "project_id": proj.project_id,
            "date": log_date,
            "hours_logged": hours,
            "billable_hours": billable,
        })

time_logs = pd.DataFrame(time_log_rows)
time_logs.to_csv(os.path.join(OUT_DIR, "time_logs.csv"), index=False)

# -------------------------------------------------------------- FINANCE ----
finance_rows = []
inv_counter = 5000
for _, proj in projects.iterrows():
    n_invoices = np.random.randint(1, 4)
    remaining = proj.actual_revenue
    for i in range(n_invoices):
        amount = round(remaining / (n_invoices - i), 2) if i < n_invoices - 1 else round(remaining, 2)
        remaining -= amount
        cost = round(amount * np.random.uniform(0.55, 0.8), 2)
        profit = round(amount - cost, 2)
        pay_status = np.random.choice(["Paid", "Pending", "Overdue"], p=[0.75, 0.15, 0.10])
        finance_rows.append({
            "invoice_id": f"INV{inv_counter}",
            "project_id": proj.project_id,
            "amount": amount,
            "cost": cost,
            "profit": profit,
            "payment_status": pay_status,
        })
        inv_counter += 1

finance = pd.DataFrame(finance_rows)
finance.to_csv(os.path.join(OUT_DIR, "finance.csv"), index=False)

print("Generated:")
for name, df in [("leads", leads), ("clients", clients), ("projects", projects),
                  ("employees", employees), ("time_logs", time_logs), ("finance", finance)]:
    print(f"  {name}.csv -> {len(df)} rows")
