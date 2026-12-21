# Rebuild the dashboard

Create a Databricks dashboard with [application detail](../sql/candidates_analytics.sql) and [KPI totals](../sql/recruitment_validation.sql) as separate datasets. Use the totals for three counters. Display total_candidates and total_hired as integers. Format hiring_rate_percent to one decimal with a percent suffix. The SQL already multiplies by 100.

Use the detail dataset for all four charts. SUM(hired) counts qualifying records. COUNT(hired) would include unsuccessful applications.

| Chart | X axis | Y axis | Layout |
|---|---|---|---|
| Technology | technology | SUM(hired) | Vertical |
| Year | SUM(hired) | application_year | Horizontal, categorical years |
| Seniority | seniority | SUM(hired) | Vertical |
| Country | application_year | SUM(hired) | Group by country, side by side |

Apply the country filter only to the last chart. Include Brazil, Colombia, Ecuador and United States of America. Color by country. In the seven-row test only, the Canadian record should count toward overall hires but stay out of this chart.

![Seniority breakdown and grouped country comparison](segments.jpg)

The time axis uses application dates. Check the minimum and maximum dates in the validation results before interpreting annual differences as changes in hiring activity.
