"""
Bank Reconciliation Dashboard
------------------------------
Streamlit UI for the reconciliation engine (reconcile_engine.py).
Upload a bank statement + internal ledger, see matches and flagged
discrepancies visually, and download the report.

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
from reconcile_engine import reconcile

st.set_page_config(page_title="Bank Reconciliation Dashboard", layout="wide")

st.title("🏦 Bank Reconciliation Dashboard")
st.caption("Upload a bank statement and internal ledger to auto-match transactions and flag discrepancies.")

# --- Sidebar: file upload ---
st.sidebar.header("Upload Files")
bank_file = st.sidebar.file_uploader("Bank Statement (CSV)", type="csv")
ledger_file = st.sidebar.file_uploader("Internal Ledger (CSV)", type="csv")

use_sample = st.sidebar.button("Use sample data instead")

if use_sample:
    bank_df = pd.read_csv("data/bank_statement.csv", parse_dates=["date"])
    ledger_df = pd.read_csv("data/internal_ledger.csv", parse_dates=["date"])
elif bank_file and ledger_file:
    bank_df = pd.read_csv(bank_file, parse_dates=["date"])
    ledger_df = pd.read_csv(ledger_file, parse_dates=["date"])
else:
    bank_df, ledger_df = None, None

if bank_df is not None and ledger_df is not None:
    report = reconcile(bank_df, ledger_df)

    # --- Summary metrics ---
    total = len(report)
    matched = (report["status"] == "MATCHED").sum()
    flagged = total - matched

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Transactions", total)
    col2.metric("Matched", matched)
    col3.metric("Flagged for Review", flagged, delta=None)
    col4.metric("Match Rate", f"{matched/total*100:.1f}%")

    st.divider()

    # --- Status breakdown chart ---
    st.subheader("Status Breakdown")
    status_counts = report["status"].value_counts()
    st.bar_chart(status_counts)

    st.divider()

    # --- Flagged transactions table (the important part) ---
    st.subheader("🚩 Flagged Transactions — Need Review")
    flagged_df = report[report["status"] != "MATCHED"]
    if len(flagged_df) == 0:
        st.success("No discrepancies found. Everything reconciles cleanly.")
    else:
        st.dataframe(
            flagged_df.style.map(
                lambda v: "background-color: #ffe4e1" if v != "MATCHED" else "",
                subset=["status"]
            ),
            use_container_width=True
        )

    st.divider()

    # --- Full report ---
    with st.expander("View full reconciliation report"):
        st.dataframe(report, use_container_width=True)

    # --- Download button ---
    csv = report.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download Full Report (CSV)",
        data=csv,
        file_name="reconciliation_report.csv",
        mime="text/csv"
    )

else:
    st.info("Upload both files in the sidebar, or click 'Use sample data instead' to try it out.")
