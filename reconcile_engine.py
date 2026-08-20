"""
Reconciliation Engine
----------------------
Core matching logic for bank reconciliation. Shared by both the CLI
script (reconcile.py) and the Streamlit dashboard (app.py).
"""

import pandas as pd
from difflib import SequenceMatcher


def similarity(a, b):
    """Simple text similarity score between two descriptions (0 to 1)."""
    return SequenceMatcher(None, str(a).lower(), str(b).lower()).ratio()


def reconcile(bank: pd.DataFrame, ledger: pd.DataFrame) -> pd.DataFrame:
    """
    Matches each bank transaction to a ledger transaction using:
      1. Exact match on date + amount
      2. Description similarity as a tie-breaker / sanity check
    Flags anything that doesn't cleanly match.
    """
    ledger_used = set()
    results = []

    for _, b in bank.iterrows():
        candidates = ledger[
            (ledger["date"] == b["date"]) & (~ledger.index.isin(ledger_used))
        ]

        exact_amount_match = candidates[candidates["amount"] == b["amount"]]

        if not exact_amount_match.empty:
            match = exact_amount_match.iloc[0]
            ledger_used.add(match.name)
            sim = similarity(b["description"], match["description"])
            status = "MATCHED" if sim > 0.6 else "MATCHED (desc differs - review)"
            results.append({
                "bank_id": b["transaction_id"],
                "ledger_id": match["ledger_id"],
                "date": b["date"].date(),
                "bank_desc": b["description"],
                "ledger_desc": match["description"],
                "bank_amount": b["amount"],
                "ledger_amount": match["amount"],
                "status": status,
                "notes": ""
            })
        elif not candidates.empty:
            match = candidates.iloc[0]
            ledger_used.add(match.name)
            diff = round(b["amount"] - match["amount"], 2)
            results.append({
                "bank_id": b["transaction_id"],
                "ledger_id": match["ledger_id"],
                "date": b["date"].date(),
                "bank_desc": b["description"],
                "ledger_desc": match["description"],
                "bank_amount": b["amount"],
                "ledger_amount": match["amount"],
                "status": "AMOUNT MISMATCH",
                "notes": f"Difference of {diff}"
            })
        else:
            results.append({
                "bank_id": b["transaction_id"],
                "ledger_id": None,
                "date": b["date"].date(),
                "bank_desc": b["description"],
                "ledger_desc": None,
                "bank_amount": b["amount"],
                "ledger_amount": None,
                "status": "MISSING IN LEDGER",
                "notes": "Present in bank statement but not recorded internally"
            })

    unmatched_ledger = ledger[~ledger.index.isin(ledger_used)]
    for _, l in unmatched_ledger.iterrows():
        results.append({
            "bank_id": None,
            "ledger_id": l["ledger_id"],
            "date": l["date"].date(),
            "bank_desc": None,
            "ledger_desc": l["description"],
            "bank_amount": None,
            "ledger_amount": l["amount"],
            "status": "MISSING IN BANK / POSSIBLE DUPLICATE",
            "notes": "Recorded internally but no matching bank transaction found"
        })

    return pd.DataFrame(results)
