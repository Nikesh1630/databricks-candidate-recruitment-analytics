# Candidate Recruitment Analytics

**50,000 applications · 6,698 qualifying records · 13.4% hiring rate**

A Databricks lakehouse project by Nikesh Tiwari. The dashboard compares hiring across technologies, seniority levels, countries and application years. In this mock dataset, a hire means **both** the coding and interview scores reached 7. An applicant with scores of 10 and 6 falls short even though the average is 8.

## Start here

**[Download the 50,000-row CSV](https://github.com/Nikesh1630/databricks-candidate-recruitment-analytics/raw/refs/heads/main/data/candidates_50000.csv)** · **[Download the entire project as a ZIP](https://github.com/Nikesh1630/databricks-candidate-recruitment-analytics/archive/refs/heads/main.zip)**

| What you want | File to use |
|---|---|
| Explore the data or recreate the dashboard | [data/candidates_50000.csv](data/candidates_50000.csv) — 50,000 synthetic applications, about 4 MB |
| See the verified totals without running code | [results/](results/) — four small tables calculated from the original mock data |
| Test duplicates and missing scores | [sample/candidates.csv](sample/candidates.csv) — seven rows for testing only |

The full CSV is ready to use. It reproduces the original KPIs and four chart breakdowns by design. Names, emails, individual scores and dates are fictional. Countries outside the four displayed series are grouped as Other. Avoid drawing conclusions about other relationships, such as how experience affects hiring, from these simulated records.

### Open the data on your laptop

1. Click **Download the 50,000-row CSV** above. If the browser displays text, save the page as `candidates_50000.csv`. You can also open the file on GitHub and click **Download raw file**.
2. Open the file from your Downloads folder in Excel or another spreadsheet app. If all values appear in one column, use **Data → From Text/CSV** in Excel and choose comma as the delimiter.
3. Expect ten columns and 50,000 data rows plus a header. Filter both score columns to values greater than or equal to 7 to see the 6,698 qualifying applications.

### Verify the results locally

Download the **entire project ZIP**, extract it and open the folder containing this README. You need Python 3.9 or newer. No additional packages or cloud accounts are required for these checks.

**Windows** — open the extracted folder in File Explorer, type `powershell` in the address bar and press Enter. Run the following command.

```powershell
py tests/verify_original.py data/candidates_50000.csv --demo
```

**macOS or Linux** — open a terminal in the extracted folder and run the following command.

```sh
python3 tests/verify_original.py data/candidates_50000.csv --demo
```

If your Python command is `python`, substitute it for `py` or `python3`. A successful run prints the following output.

```text
50000 records, 6698 hires, 2018-01-01 through 2022-07-04
year matched
technology matched
seniority matched
country_by_year matched
```

### Run the pipeline in Databricks

1. Use a workspace with Unity Catalog, a SQL warehouse and permission to create a volume, streaming tables and materialized views. Choose a dedicated catalog and schema. In the Python and SQL files replace `workspace.default` and the matching `/Volumes/workspace/default/` path with your own values if needed.
2. In Catalog, create a new managed volume called `raw_candidates`. Upload **only** `data/candidates_50000.csv` directly into the volume. Keep the default comma delimiter. Mixing both CSVs changes the totals.
3. Under Jobs & Pipelines, create a triggered ETL pipeline targeting your chosen catalog and schema. Add [my_transformation.py](transformations/my_transformation.py) as its Python source and run the pipeline. Check that Bronze, Silver and Gold complete successfully.
4. In the SQL editor, run [recruitment_validation.sql](sql/recruitment_validation.sql). Expect 50,000 records, 6,698 hires, 43,302 non-hires, zero unknowns and a rounded rate of 13.4%.
5. Follow the [dashboard setup guide](dashboard/README.md) to build the counters and four charts using the two SQL files. Compare the output with the screenshots and verified totals below.

### Optional developer checks

Run `python tests/check_sample.py` for the seven-row test. After removing one duplicate it returns three hires, two non-hires and one unknown. Run `python scripts/generate_demo.py` only to regenerate a separate copy called `demo_50000.csv` at the project root. It refuses to overwrite an existing copy.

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

## Implementation notes

The original file was staged in AWS S3. IAM role validation failed during external access setup, so the successful run used a separate upload to a managed Unity Catalog volume. Direct S3 ingestion remains unverified.

This portfolio version reconstructs the pipeline from the project record. The screenshots show the original mock-data run. The small synthetic fixture exercises boundary conditions and produces different totals. The original CSV, cloud credentials and native dashboard export are excluded.

The [AWS reference policies](aws/) use placeholders and were not validated against a live role. They are optional and are excluded from the demo setup.
