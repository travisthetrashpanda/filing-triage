#!/usr/bin/env python3
"""Clean filings.csv -> filings_clean.csv with a printed data quality report.

The input file is never modified. No rows are ever dropped; anomalies are
flagged in boolean dq_* columns instead.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Snapshot date that days_relative_to_due was computed against.
# Derived (and re-verified at runtime) by regressing due_date against
# days_relative_to_due — see verify_snapshot_date() below.
SNAPSHOT_DATE = pd.Timestamp("2026-01-15")

SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_PATH = SCRIPT_DIR / "filings.csv"
OUTPUT_PATH = SCRIPT_DIR / "filings_clean.csv"

# The only two date formats known to appear in the file. Anything else is
# left null and reported — never guessed.
DATE_FORMATS = ["%Y-%m-%d", "%m/%d/%Y"]


def section(title):
    print(f"\n=== {title} ===")


def parse_dates(raw):
    """Parse a string date column trying each known format exactly.

    Returns (parsed, unparseable_mask): parsed is datetime64 with NaT where
    the value was blank or unparseable; unparseable_mask is True only where
    a non-blank value failed every known format.
    """
    parsed = pd.Series(pd.NaT, index=raw.index, dtype="datetime64[ns]")
    remaining = raw.notna()
    for fmt in DATE_FORMATS:
        attempt = pd.to_datetime(raw.where(remaining), format=fmt, errors="coerce")
        parsed = parsed.fillna(attempt)
        remaining = remaining & parsed.isna()
    unparseable = raw.notna() & parsed.isna()
    return parsed, unparseable


def verify_snapshot_date(due, days_relative):
    """Confirm days_relative_to_due == due_date - <constant snapshot date>.

    Regresses days_relative_to_due on due_date (as ordinals): a slope of 1
    means the column is due_date minus a constant. The constant itself is
    derived exactly as the per-row difference due_date - days_relative.
    """
    ok = due.notna() & days_relative.notna()
    x = due[ok].map(pd.Timestamp.toordinal).astype(float)
    y = days_relative[ok].astype(float)
    slope, _ = np.polyfit(x, y, 1)
    candidates = due[ok] - pd.to_timedelta(days_relative[ok], unit="D")
    derived = candidates.mode()
    consistent = candidates.nunique() == 1
    section("days_relative_to_due verification")
    print(f"Regression of days_relative_to_due on due_date: slope = {slope:.6f} "
          f"(slope of 1 => due_date minus a fixed date)")
    print(f"Derived snapshot date: {derived.iloc[0].date()} "
          f"(consistent across all {ok.sum()} rows: {consistent})")
    if not consistent:
        print("WARNING: per-row snapshot differences are not constant; "
              "rows disagreeing with the modal snapshot are flagged.")
    return derived.iloc[0], candidates


def main():
    # keep_default_na=False so literal strings like "N/A" survive to be
    # validated by this script's own rules; only truly empty cells are null.
    df = pd.read_csv(INPUT_PATH, dtype=str, keep_default_na=False, na_values=[""])
    n_rows = len(df)
    flags = {}  # name -> boolean Series

    section("Input")
    print(f"Read {n_rows} rows from {INPUT_PATH}")

    # 1. Normalize status case/whitespace and state case -------------------
    section("1. filing_status / payment_status / state normalization")
    for col in ["filing_status", "payment_status"]:
        print(f"{col} counts before:")
        print(df[col].value_counts(dropna=False).to_string())
        df[col] = df[col].str.strip().str.lower()
        print(f"{col} counts after:")
        print(df[col].value_counts(dropna=False).to_string())
    print("state counts before:")
    print(df["state"].value_counts(dropna=False).to_string())
    df["state"] = df["state"].str.strip().str.upper()
    print("state counts after:")
    print(df["state"].value_counts(dropna=False).to_string())

    # 2. Defensive date parsing -------------------------------------------
    section("2. Date parsing")
    raw_dates = {}
    for col in ["due_date", "submission_date"]:
        raw = df[col]
        raw_dates[col] = raw
        parsed, unparseable = parse_dates(raw)
        flags[f"dq_unparseable_{col}"] = unparseable
        df[col] = parsed
        print(f"{col}: {raw.notna().sum()} non-blank values, "
              f"{parsed.notna().sum()} parsed, {int(unparseable.sum())} unparseable "
              f"(left null), {raw.isna().sum()} blank")
        if unparseable.any():
            bad = df.loc[unparseable, "filing_id"].tolist()
            vals = raw[unparseable].unique().tolist()
            print(f"  Unparseable values {vals} on filing_id(s): {bad}")

    # 3. Replace mislabeled days_relative_to_due --------------------------
    days_relative = pd.to_numeric(df["days_relative_to_due"], errors="coerce")
    derived_snapshot, candidates = verify_snapshot_date(df["due_date"], days_relative)
    if derived_snapshot != SNAPSHOT_DATE:
        print(f"ERROR: derived snapshot {derived_snapshot.date()} differs from "
              f"SNAPSHOT_DATE constant {SNAPSHOT_DATE.date()}. The data "
              f"consistently disagrees with the constant; refusing to compute "
              f"days_until_due. No output written.")
        sys.exit(1)
    flags["dq_days_relative_mismatch"] = candidates.ne(derived_snapshot).reindex(
        df.index, fill_value=False)
    df = df.drop(columns=["days_relative_to_due"])
    df["days_until_due"] = (df["due_date"] - SNAPSHOT_DATE).dt.days.astype("Int64")
    df["days_late"] = (df["submission_date"] - df["due_date"]).dt.days.astype("Int64")
    print(f"Dropped days_relative_to_due; added days_until_due (vs SNAPSHOT_DATE "
          f"{SNAPSHOT_DATE.date()}) and days_late "
          f"({df['days_late'].notna().sum()} non-null, null where no submission).")

    # 4. fee_amount to numeric --------------------------------------------
    section("4. fee_amount")
    raw_fee = df["fee_amount"]
    df["fee_amount"] = pd.to_numeric(raw_fee, errors="coerce")
    n_blank = int(raw_fee.isna().sum())
    non_numeric = raw_fee.notna() & df["fee_amount"].isna()
    flags["dq_fee_non_numeric"] = non_numeric
    print(f"{n_blank} blank fee_amount values left null (not imputed).")
    if non_numeric.any():
        print(f"{int(non_numeric.sum())} non-blank values were not numeric "
              f"(left null, flagged): {raw_fee[non_numeric].unique().tolist()}")

    # 5. failed-but-paid flag ---------------------------------------------
    section("5. failed filings with paid payment_status")
    flags["dq_failed_but_paid"] = (
        df["filing_status"].eq("failed") & df["payment_status"].eq("paid"))
    print(f"{int(flags['dq_failed_but_paid'].sum())} rows have filing_status "
          f"'failed' with payment_status 'paid'. Left unchanged, flagged.")

    # Unlisted anomaly: rejected filings with no submission_date ----------
    section("Additional anomalies")
    flags["dq_rejected_no_submission"] = (
        df["filing_status"].eq("rejected") & df["submission_date"].isna()
        & ~flags["dq_unparseable_submission_date"])
    print(f"dq_rejected_no_submission: {int(flags['dq_rejected_no_submission'].sum())} "
          f"rows are 'rejected' but have no submission_date — a rejection implies "
          f"a submission was received, so these look inconsistent. Left unchanged.")
    flags["dq_duplicate_filing_id"] = df["filing_id"].duplicated(keep=False)
    dup_ids = sorted(df.loc[flags["dq_duplicate_filing_id"], "filing_id"].unique())
    print(f"dq_duplicate_filing_id: {int(flags['dq_duplicate_filing_id'].sum())} rows "
          f"share a filing_id with another row (all occurrences flagged, none "
          f"dropped or merged). Duplicated IDs: {dup_ids}")

    for name, mask in flags.items():
        df[name] = mask.astype(bool)

    section("Distinct values per categorical column")
    for col in ["state", "entity_type", "plan_tier", "filing_status",
                "payment_status", "failure_reason"]:
        vals = sorted(df[col].dropna().unique())
        print(f"{col} ({len(vals)}): {vals}")

    # Assertions -----------------------------------------------------------
    lowered = df["filing_status"].dropna()
    assert lowered.eq(lowered.str.lower()).all(), "uppercase filing_status remains"
    for col in ["filing_status", "payment_status"]:
        vals = df[col].dropna()
        assert vals.eq(vals.str.strip().str.lower()).all(), \
            f"{col} contains whitespace-padded or uppercase values"
    assert df["state"].dropna().str.fullmatch(r"[A-Z]{2}").all(), \
        "state contains values that are not exactly 2 uppercase characters"
    for col in ["due_date", "submission_date"]:
        unaccounted = (raw_dates[col].notna() & df[col].isna()
                       & ~df[f"dq_unparseable_{col}"])
        assert not unaccounted.any(), f"non-null {col} neither parsed nor flagged"
    assert len(df) == n_rows, "row count changed"
    needs_reason = df["filing_status"].isin(["failed", "rejected"])
    assert df.loc[needs_reason, "failure_reason"].notna().all(), \
        "failed/rejected row missing failure_reason"

    df.to_csv(OUTPUT_PATH, index=False, date_format="%Y-%m-%d")

    section("Summary of dq_ flag counts")
    summary = pd.DataFrame(
        {"flagged_rows": {name: int(df[name].sum()) for name in flags}})
    print(summary.to_string())
    print(f"\nAll assertions passed. Wrote {len(df)} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    sys.exit(main())
