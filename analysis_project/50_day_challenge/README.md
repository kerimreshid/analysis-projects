# 50-Day Analytics Project Track

This collection contains 50 consecutive daily projects. Each day has a
standalone Python entry point, deterministic synthetic data, an analysis
summary, and a rendered four-panel SVG dashboard.

## Run

From the workspace root, generate all 50 projects with:

```bash
python3 analysis_project/50_day_challenge/projects/run_all.py
```

Run one day on its own, for example:

```bash
python3 analysis_project/50_day_challenge/projects/day_01_inventory_replenishment.py
```

Generated data is kept in `analysis_project/50_day_challenge/data/`, grouped
into CSVs by related subject. Dashboards are in
`analysis_project/50_day_challenge/dashboards/`. Open
[`index.html`](index.html) after generating the projects to browse the
dashboards. Re-running a project replaces only that project's rows in its
subject-area CSV.

## Project Topics

| Days | Projects |
|---|---|
| 1–10 | Inventory replenishment, delivery reliability, campaign performance, A/B experiment review, retention cohorts, subscription churn, pricing elasticity, product defects, manufacturing effectiveness, maintenance reliability |
| 11–20 | Energy consumption, renewable generation, water intensity, carbon emissions, waste diversion, store conversion, support SLA, contact center service, hiring funnel, learning effectiveness |
| 21–30 | Workforce attrition, project delivery, SaaS adoption, cloud cost efficiency, service reliability, data quality, education outcomes, library circulation, transit ridership, fleet fuel efficiency |
| 31–40 | Parcel delivery, hotel occupancy, restaurant operations, crop yields, irrigation efficiency, clinical staffing, patient wait times, pharmacy availability, claims resolution, credit portfolio risk |
| 41–50 | Housing affordability, labor participation, construction safety, product returns, checkout funnel, search relevance, content engagement, application latency, customer satisfaction, strategic initiative portfolio |

## Data Files

Each CSV uses the same named columns while grouping related projects:

| File | Project days |
|---|---|
| `operations_supply_chain.csv` | 1, 2, 8–10, 22, 30–35, 43, 50 |
| `commerce_customer.csv` | 3–7, 16–18, 23, 44–47, 49 |
| `sustainability_environment.csv` | 11–15 |
| `workforce_education.csv` | 19–21, 27, 36, 42 |
| `technology_data.csv` | 24–26, 48 |
| `public_services_health.csv` | 28, 29, 37, 38 |
| `finance_risk.csv` | 39, 40 |
| `social_policy.csv` | 41 |

The common analysis engine and day entry points are in `projects/`. Values are
synthetic and intended for practice, not operational, financial, clinical, or
personnel decisions.