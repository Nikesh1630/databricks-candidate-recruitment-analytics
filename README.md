# Candidate Recruitment Analytics

**50,000 applications · 6,698 qualifying records · 13.4% hiring rate**

A Databricks lakehouse project by Nikesh Tiwari. The dashboard compares hiring across technologies, seniority levels, countries and application years. In this mock dataset, a hire means **both** the coding and interview scores reached 7. An applicant with scores of 10 and 6 falls short even though the average is 8.

![Recruitment KPIs and hiring by technology and application year](dashboard/overview.jpg)

## Explore the verified results

[Year](results/year.csv) · [Technology](results/technology.csv) · [Seniority](results/seniority.csv) · [Four countries by year](results/country_by_year.csv)

| Application year | Hires |
| --- | ---: |
| 2018 | 1,409 |
| 2019 | 1,524 |
| 2020 | 1,485 |
| 2021 | 1,485 |
| 2022 through July 4 | 795 |

The original data ends on July 4, 2022. Compare that partial year with care. The four-country filter applies only to the country chart.

## Reproduce the dashboard totals

Run these commands from the repository root with Python 3.9+ and no additional packages.

```sh
python scripts/generate_demo.py
python tests/verify_original.py demo_50000.csv --demo
```

The generator creates 50,000 fictional applications from the published chart counts. It preserves the three KPIs and four chart breakdowns by design. It groups countries outside the four displayed series as Other. Dates, scores and relationships between dimensions are simulated. Use this file for dashboard demos only. The generator refuses to overwrite an existing file.

For a full-size Databricks demo, use only `demo_50000.csv` in a fresh volume and pipeline instead of the seven-row test below. Expect 6,698 qualifying and 43,302 nonqualifying records. Keep the two inputs separate.

To compare a private copy of the original source against the aggregates, run `python tests/verify_original.py /path/to/candidates.csv` locally. The repository excludes individual source records.

## How the numbers are built

```mermaid
flowchart LR
    V[Unity Catalog volume] -->|Auto Loader| B[Bronze stream]
    B --> S[Silver quality checks]
    S --> G[Gold hiring flags]
    G --> Q[SQL reconciliation]
    G --> D[Dashboard]
```

The [PySpark pipeline](transformations/my_transformation.py) reads comma-separated demo files by default. For the original semicolon-separated input, set the pipeline configuration key `candidates.delimiter` to `;`. Bronze normalizes headers. Silver removes exact duplicate rows before cleaning strings and casting dates, experience and scores. Six expectations track email, date, experience, both scores and rescued data. Failures remain visible for review.

Gold removes names and email, extracts the application year and month, and calculates a nullable hiring flag. The [validation query](sql/recruitment_validation.sql) divides hires by records with known outcomes. The original run reconciled to 6,698 qualifying, 43,302 nonqualifying and zero unknown. Counts represent deduplicated records. Multiple applications from one person can count separately.

## Run the seven-row boundary test in Databricks

1. Use a dedicated Unity Catalog schema with permission to create a volume, streaming tables and materialized views. Replace `workspace.default` in the Python and SQL files and the corresponding `/Volumes/workspace/default/` path if your catalog or schema differs.
2. Create an empty managed volume named `raw_candidates`. Upload only [the synthetic CSV](sample/candidates.csv) directly into it.
3. Create a triggered Lakeflow Spark Declarative Pipelines ETL pipeline targeting the same catalog and schema. Add the Python file in `transformations/` as pipeline source and run an update.
4. Run [the validation query](sql/recruitment_validation.sql) in a SQL warehouse. The sample has seven rows, one duplicate and one missing score. Expect six Gold rows, three hires, two non-hires, one unknown and a 60% rate. The missing coding score intentionally triggers an expectation warning.
5. Follow the [dashboard guide](dashboard/README.md) to recreate the charts. For a local check without Databricks, run `python3 tests/check_sample.py` from this directory.

## Implementation notes

The original file was staged in AWS S3. IAM role validation failed during external access setup, so the successful run used a separate upload to a managed Unity Catalog volume. Direct S3 ingestion remains unverified.

This portfolio version reconstructs the pipeline from the project record. The screenshots show the original mock-data run. The small synthetic fixture exercises boundary conditions and produces different totals. The original CSV, cloud credentials and native dashboard export are excluded.

The [AWS reference policies](aws/) use placeholders and were not validated against a live role. They are optional and are excluded from the demo setup.
