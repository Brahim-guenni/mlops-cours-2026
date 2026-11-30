"""Summarize Locust CSV results in a Markdown table."""

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PATTERN = sys.argv[1] if len(sys.argv) > 1 else "reports/m5/run_*"


def run_name(csv: Path) -> str:
    return csv.name.removesuffix("_stats.csv")


def natural_key(csv: Path):
    numbers = re.findall(r"\d+", run_name(csv))
    return (int(numbers[-1]) if numbers else 0, run_name(csv))


def summarize(csv: Path) -> dict:
    stats = pd.read_csv(csv)
    post = stats[stats["Type"] == "POST"]

    if post.empty:
        raise SystemExit(f"{csv} : no POST requests found.")

    row = post.iloc[0]
    total = int(row["Request Count"])
    failures = int(row["Failure Count"])

    return {
        "Run": run_name(csv),
        "Requests": total,
        "RPS": f"{row['Requests/s']:.1f}",
        "P50 (ms)": f"{row['50%']:.0f}",
        "P95 (ms)": f"{row['95%']:.0f}",
        "P99 (ms)": f"{row['99%']:.0f}",
        "Errors (%)": f"{100 * failures / total:.2f}" if total else "n/a",
    }


files = sorted(ROOT.glob(f"{PATTERN}_stats.csv"), key=natural_key)

if not files:
    raise SystemExit(f"No {PATTERN}_stats.csv files found. Run Locust first.")

rows = [summarize(f) for f in files]

print("| " + " | ".join(rows[0]) + " |")
print("|" + "---|" * len(rows[0]))

for row in rows:
    print("| " + " | ".join(str(value) for value in row.values()) + " |")
