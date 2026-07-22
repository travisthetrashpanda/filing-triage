# Annual report filing triage

A pipeline that cleans a messy dataset of state annual report filings and builds a triage dashboard an ops teammate can open in a browser with nothing to install.

Live dashboard: https://travisthetrashpanda.github.io/filing-triage/filings_dashboard.html

## What's here

```
filings.csv              Raw input (synthetic dataset), never modified
clean_filings.py         Cleaning script. Writes filings_clean.csv and prints a data quality report
filings_clean.csv        Cleaned output
filings_dashboard.html   The deliverable. Cleaned data embedded, opens in any browser
tests/
  test_fixture.csv         500 rows with 100 tagged mutations across 12 categories
  test_fixture_fatal.csv   Poisoned file that must halt the cleaner
  fixture_manifest.md      Every mutation and its expected behavior
```

## Run it

```
python3 clean_filings.py
open filings_dashboard.html
```

The only dependency is pandas (`pip install pandas`, which pulls in numpy). The dashboard itself needs nothing: one static HTML file, data embedded at build time, no server, no external requests. Rebuilding the dashboard from a fresh export means rerunning the cleaner and regenerating the HTML with the new filings_clean.csv embedded.

## Design notes

- The cleaner never deletes rows and never guesses. Anomalies get boolean dq_ flags, unknown date formats are left null and reported, and assertions gate the output, so unexpected data fails loudly with exit 1 instead of shipping a corrupted CSV.
- The raw column days_relative_to_due is mislabeled. It is due date minus a fixed snapshot date (2026-01-15), not submission lateness. The cleaner verifies this per row on every run, drops the column, and recomputes time fields from the raw dates.
- All dashboard urgency logic runs off a visible as-of date, defaulting to the snapshot. The time assumption is a control in the UI, not a constant buried in code.
- The test fixture found three latent gaps in the first version of the cleaner (whitespace-padded statuses, unnormalized payment_status casing, no duplicate ID check), and reviewing the rendered UI found a fourth in the data (mixed-case state codes). All four are fixed.

## AI usage

Code was generated with Claude Code from written specs. The cleaning rules, queue definitions, and risk logic are my decisions. Outputs were verified against independent pandas crosschecks and the adversarial fixture.
