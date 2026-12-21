"""Generate fictional applications matching the published aggregate charts."""
import csv
import random
from pathlib import Path

root = Path(__file__).resolve().parents[1]
rng = random.Random(42)


def read(name):
    with (root / "results" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f))[1:]


def expand(name):
    items = [label for label, n in read(name) for _ in range(int(n))]
    rng.shuffle(items)
    return items


tech, levels = expand("technology"), expand("seniority")
groups = []
for year, total in read("year"):
    selected = [country for y, country, n in read("country_by_year") if y == year
                for _ in range(int(n))]
    groups.extend((year, c) for c in selected + ["Other"] * (int(total) - len(selected)))
rng.shuffle(groups)
rows = []
for i in range(50000):
    hired = i < len(groups)
    year, country = groups[i] if hired else (str(rng.randint(2018, 2022)), "Other")
    month = rng.randint(1, 6 if year == "2022" else 12)
    day = f"{year}-{month:02d}-{rng.randint(1,28):02d}"
    coding, interview = rng.randint(7, 10), rng.randint(7, 10)
    if not hired:
        if rng.random() < 0.5:
            coding = rng.randint(0, 6)
        else:
            interview = rng.randint(0, 6)
    rows.append(["Demo", str(i), f"demo{i}@example.org", country, day, rng.randint(0, 20),
                 levels[i] if hired else rng.choice(levels), tech[i] if hired else rng.choice(tech),
                 coding, interview])
rows[-1][4], rows[-2][4] = "2018-01-01", "2022-07-04"
rng.shuffle(rows)
with (root / "sample/candidates.csv").open(encoding="utf-8") as f:
    header = next(csv.reader(f))
with (root / "demo_50000.csv").open("x", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)
