# Business Performance Analytics Dashboard — Technology Consulting Company

A decision-support analytics project simulating how a mid-size technology
consulting firm acquires clients, delivers projects, utilizes employee time,
and earns revenue — built end-to-end with Python and (optionally) Power BI.

## Problem statement

Consulting companies juggle multiple moving parts: sales pipeline, project
delivery, staffing, and finance. This project consolidates those into a
single relational data model and a set of KPI-driven insights that a
business/data analyst could hand to leadership.

**Business questions answered**
- Which lead sources convert into paying clients most often?
- Which service line generates the highest revenue and profit margin?
- How long do projects typically take, and which service types run late?
- Which teams/employees are most utilized (billable vs. logged hours)?
- What is the client retention rate, and how does it vary by industry?

## Repository structure

```
consulting-analytics-dashboard/
├── data/                     # 6 relational CSV tables (synthetic)
│   ├── leads.csv
│   ├── clients.csv
│   ├── projects.csv
│   ├── employees.csv
│   ├── time_logs.csv
│   └── finance.csv
├── notebooks/
│   └── consulting_analytics_dashboard.ipynb   # full analysis, KPIs, charts
├── images/                   # chart exports from the notebook
├── scripts/
│   ├── generate_data.py      # synthetic dataset generator
│   └── build_notebook.py     # builds the analysis notebook programmatically
├── dashboard/
│   └── streamlit_app.py      # interactive multi-tab Streamlit dashboard
├── requirements.txt
└── README.md
```

## Live interactive dashboard

The `dashboard/streamlit_app.py` app turns the notebook's analysis into a
filterable, interactive dashboard with 5 tabs: **Lead Funnel, Project
Delivery, Utilization, Finance, Retention** — plus top-line KPI cards and
sidebar filters (year, service type, industry).

**Run it locally:**
```bash
pip install -r requirements.txt
streamlit run dashboard/streamlit_app.py
```
This opens at `http://localhost:8501`.

**Get a public link (for your CV / LinkedIn / GitHub README):**
1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with
   GitHub, click "New app".
3. Pick this repo, branch `main`, main file path
   `dashboard/streamlit_app.py`.
4. Deploy — you'll get a free public URL like
   `https://<your-app-name>.streamlit.app` you can link directly from your
   resume.

**Power BI alternative:** the CSVs in `data/` are already in the right
relational shape (fact table `finance`/`time_logs`, dimension tables
`clients`/`projects`/`employees`) to import directly into Power BI or
Tableau and build a `.pbix`/`.twbx` if you prefer that over Streamlit —
just load all 6 CSVs and relate them on the key columns in the schema table
above.

## Data model

| Table | Grain | Key columns |
|---|---|---|
| `leads` | one row per sales lead | `lead_id`, `source`, `industry`, `region`, `date`, `status`, `expected_value` |
| `clients` | one row per converted client | `client_id`, `client_name`, `industry`, `region`, `acquisition_date`, `lead_source`, `retention_flag` |
| `projects` | one row per project | `project_id`, `client_id`, `service_type`, `start_date`, `end_date`, `budget`, `actual_revenue`, `delay_flag` |
| `employees` | one row per consultant | `emp_id`, `emp_name`, `role`, `team`, `skill_level`, `hire_date` |
| `time_logs` | one row per logged work entry | `emp_id`, `project_id`, `date`, `hours_logged`, `billable_hours` |
| `finance` | one row per invoice | `invoice_id`, `project_id`, `amount`, `cost`, `profit`, `payment_status` |

`leads → clients → projects → time_logs`/`finance` is joined via
`lead_source`/`client_id`/`project_id`, and `employees` joins to `time_logs`
via `emp_id` — mirroring how a real consulting CRM + finance system would be
structured.

## Data source

- **Synthetically generated** with Python (`Faker` + `numpy`) to mirror the
  structure of public BI practice datasets (e.g. Maven Analytics' B2B sales
  pipeline, Microsoft's Power BI samples). Generating it synthetically kept
  the dataset relational, realistic, and specific to a consulting-company
  workflow (lead → client → project → time log → invoice) rather than a
  single flat CSV pulled from Kaggle.
- Fully reproducible: `python scripts/generate_data.py` (seeded, so re-runs
  produce the same data).

## KPIs computed (with results from the current dataset)

| KPI | Result |
|---|---|
| Lead conversion rate | 28.1% |
| Best-converting lead source | Webinar (37.4%) |
| Approx. client acquisition cost (CAC)* | $533 |
| On-time project delivery rate | 44.5% |
| Average project duration | 111 days |
| Overall employee utilization rate | 80.1% |
| Total revenue / profit margin | $28.6M / 32.4% |
| Revenue per consultant | $477K |
| Client retention (repeat business) rate | 36.3% |

\* CAC uses an assumed average cost-per-lead since the dataset doesn't track
real marketing spend — documented as an assumption in the notebook.

## How to run

```bash
# 1. Clone and set up environment
git clone <your-repo-url>
cd consulting-analytics-dashboard
pip install -r requirements.txt

# 2. (Optional) regenerate the dataset
python scripts/generate_data.py

# 3. Open the analysis notebook
jupyter notebook notebooks/consulting_analytics_dashboard.ipynb
```

## Tools used

- **Python** (pandas, numpy, matplotlib, seaborn) — cleaning, KPI
  calculation, visualization
- **Faker** — synthetic but realistic company/name generation
- **Jupyter** — analysis notebook
- Optional next step: load the CSVs into **Power BI / Tableau** for an
  interactive dashboard (schema above maps directly to a star-schema model)

## Key insights & recommendations

- Webinars and website inquiries convert notably better than cold outreach —
  worth shifting lead-gen budget toward the former.
- On-time delivery sits at 44.5%, with delay concentrated in specific
  service lines (see notebook §3) — signals a scoping/resourcing gap worth
  investigating.
- Utilization at 80% is healthy overall, but varies by team — the
  lowest-utilization team is a candidate for either upskilling or
  re-staffing.
- Only 36% of clients are repeat business — retention (not just
  acquisition) is a growth lever worth prioritizing, especially in the
  highest-retention industries.

## Resume / CV bullet points

- Built an end-to-end business performance analytics project for a
  simulated technology consulting company, covering lead-to-cash: sales
  pipeline, project delivery, employee utilization, and financial
  performance.
- Designed a 6-table relational data model and generated a reproducible
  synthetic dataset (~1,500 leads, ~600 projects, ~21K time-log entries)
  using Python.
- Computed and visualized 7+ KPIs (lead conversion rate, CAC, on-time
  delivery rate, utilization rate, profit margin, revenue per consultant,
  retention rate) using pandas, numpy, and seaborn.
- Delivered actionable recommendations on lead-source spend, delivery
  bottlenecks, staffing balance, and retention strategy.

## License

MIT — feel free to fork and adapt for your own portfolio.
