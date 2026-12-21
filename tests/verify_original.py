"""Compare a private semicolon-delimited source with public chart totals."""
import csv
import sys
from collections import Counter
from datetime import date
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
COUNTRIES = ("Brazil", "Colombia", "Ecuador", "United States of America")


def summarize(path):
    counts = {k: Counter() for k in ("year", "technology", "seniority", "country_by_year")}
    dates, seen = [], set()
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, delimiter="," if "--demo" in sys.argv else ";")
        for row in reader:
            if len(row) != 10 or any(not v or not v.strip() for v in row.values()):
                raise ValueError(f"Missing or extra fields at line {reader.line_num}")
            key = tuple(row.values())
            if key in seen:
                raise ValueError(f"Duplicate at line {reader.line_num}")
            seen.add(key)
            day = date.fromisoformat(row["Application Date"])
            dates.append(day)
            if float(row["Code Challenge Score"]) >= 7 and float(row["Technical Interview Score"]) >= 7:
                counts["year"][day.year] += 1
                for col in ("Technology", "Seniority"):
                    counts[col.lower()][row[col].strip()] += 1
                country = row["Country"].strip()
                if country in COUNTRIES:
                    counts["country_by_year"][day.year, country] += 1
    print(len(dates), "records,", sum(counts["year"].values()), "hires,", min(dates), "through", max(dates))
    if (len(dates), min(dates), max(dates)) != (50000, date(2018,1,1), date(2022,7,4)):
        raise ValueError("Unexpected row count or date range")
    return counts


def tables(counts):
    for name, values in counts.items():
        header = ["year", "country"] if name == "country_by_year" else [name]
        rows = [header + ["hires"]]
        for key, n in sorted(values.items()):
            fields = list(key) if isinstance(key, tuple) else [key]
            rows.append([str(x) for x in fields + [n]])
        yield name, rows


if __name__ == "__main__":
    for name, rows in tables(summarize(sys.argv[1])):
        with (RESULTS / (name + ".csv")).open(newline="", encoding="utf-8") as f:
            if rows != list(csv.reader(f)):
                raise ValueError(f"Mismatch in {name}")
        print(name, "matched")
