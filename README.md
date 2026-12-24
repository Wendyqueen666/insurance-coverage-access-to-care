# Insurance Coverage, Cost-Related Barriers, and Access to Care Among U.S. Adults
[Full study](Research_Report.md) · [Adjusted contrasts](results/adjusted_risk_differences.csv) · [Validation](results/validation.json)

Among 340,728 complete cases in the 2024 BRFSS, the adjusted probability of foregoing a needed doctor visit because of costs was **18.8 percentage points higher** for uninsured adults (95% CI 17.5–20.2). Data cover 49 states and Washington, DC. Tennessee was unavailable.

![Observed rates and adjusted contrasts](results/results_overview.png)

The interaction model estimates differences of 24.8 points in households earning under $35,000 and 23.3 points among adults with chronic conditions. Insurance was measured at interview and cost barriers over the prior year. These are cross-sectional associations.

Only aggregate statistics, model outputs and code are distributed. To reproduce locally, install requirements and follow the commands in [Reproduction](Research_Report.md#reproduction-and-files). The downloader retrieves the [CDC public-use files](https://www.cdc.gov/brfss/annual_data/annual_2024.html). Individual records and derived samples are excluded from version control.
