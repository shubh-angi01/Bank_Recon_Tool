"""
Bank Reconciliation Automation Tool (CLI version)
---------------------------------------------------
Compares a bank statement export against a company's internal ledger,
auto-matches transactions, and flags discrepancies.

For the visual dashboard version, run: streamlit run app.py

Usage:
    python reconcile.py

Outputs:
    output/reconciliation_report.csv   -> full match/flag status per transaction
    Prints a summary to the console
"""

import pandas as pd
import os
from reconcile_engine import reconcile

BANK_FILE = "data/bank_statement.csv"
LEDGER_FILE = "data/internal_ledger.csv"
OUTPUT_DIR = "output"
OUTPUT_FILE = f"{OUTPUT_DIR}/reconciliation_report.csv"


def load_data():
    bank = pd.read_csv(BANK_FILE, parse_dates=["date"])
    ledger = pd.read_csv(LEDGER_FILE, parse_dates=["date"])
    return bank, ledger


def print_summary(report: pd.DataFrame):
    print("\n" + "=" * 55)
    print("BANK RECONCILIATION SUMMARY")
    print("=" * 55)
    counts = report["status"].value_counts()
    for status, count in counts.items():
        print(f"  {status:<40} {count}")
    print("-" * 55)
    total_flagged = (report["status"] != "MATCHED").sum()
    print(f"  Total transactions reviewed: {len(report)}")
    print(f"  Flagged for review:          {total_flagged}")
    print("=" * 55 + "\n")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    bank, ledger = load_data()
    report = reconcile(bank, ledger)
    report.to_csv(OUTPUT_FILE, index=False)
    print_summary(report)
    print(f"Full report saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
