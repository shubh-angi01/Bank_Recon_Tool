## 🌐 Live Demo

> **Try the application live:**  
> 👉 [Bank Reconciliation Tool](https://bankrecontool-2cdbdqjvplvxkmkc4becdj.streamlit.app/)

# Bank Reconciliation Automation Tool

A Python tool that automates bank reconciliation — matching a bank statement
against a company's internal ledger, and flagging discrepancies for review.

## Why I built this

Manual bank reconciliation is repetitive and error-prone at scale — someone
has to eyeball two spreadsheets and spot mismatches, missing entries, or
duplicates. This tool automates that first pass so a finance team can focus
their time on the flagged exceptions instead of re-checking every row.

## What it does

1. Loads a bank statement export and an internal ledger (CSV).
2. Matches transactions on **date + amount**, using description similarity
   as a sanity check.
3. Flags four types of issues:
   - **AMOUNT MISMATCH** — same date, different amount recorded
   - **MISSING IN LEDGER** — bank shows it, internal records don't
   - **MISSING IN BANK / POSSIBLE DUPLICATE** — recorded internally but no
     matching bank transaction (catches duplicate entries or unrecorded bounces)
   - **MATCHED (desc differs)** — amounts line up but descriptions look
     unrelated, worth a manual glance
4. Outputs a full CSV report + console summary.

## How to run it

**Option A — Dashboard (recommended)**

```bash
pip install -r requirements.txt
streamlit run app.py
```

Opens an interactive dashboard in your browser where you can upload your own
bank statement + ledger CSVs (or use the built-in sample data), see summary
metrics, a status breakdown chart, and a flagged-transactions table, and
download the report.

**Option B — Command line**

```bash
pip install -r requirements.txt
python reconcile.py
```

Output is saved to `output/reconciliation_report.csv`.

## Project structure

```
bank-recon-tool/
├── app.py                 # Streamlit dashboard (UI)
├── reconcile.py            # CLI version
├── reconcile_engine.py     # Shared matching logic used by both
├── data/                   # Sample bank statement + ledger CSVs
├── output/                 # Generated reconciliation reports
└── requirements.txt
```

## Sample results

On the included sample data (20 bank transactions, 20 ledger entries), the
tool caught:
- 2 amount mismatches (e.g. a vendor payment recorded as ₹91,000 internally
  vs. ₹92,000 actually debited)
- 2 transactions present in the bank statement but never logged internally
- 2 ledger entries with no matching bank transaction (including a duplicate
  entry that would have overstated expenses)

## Possible extensions

- Fuzzy-match transactions across nearby dates (e.g. cheques that clear a
  day late)
- Auto-flag transactions above a materiality threshold for priority review
- Slack/email alert when unmatched transactions exceed a set count
- Multi-currency support for cross-border reconciliation

## Tech

Python, Pandas, `difflib` for description similarity matching.
