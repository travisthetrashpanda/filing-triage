# Test Fixture Manifest

500 rows sampled from filings.csv (seed 42), 100 mutated. filing_id prefix tfx_. Unlisted rows are unmutated controls and must pass through unchanged.

| filing_id | mutation | expected behavior |
|---|---|---|
| tfx_000004 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000006 | blank days_relative_to_due | excluded from verification, no flag |
| tfx_000007 | mixed-case filing_status | normalized to lowercase |
| tfx_000011 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000021 | whitespace-padded filing_status | GAP TEST: lower() does not strip; may slip past normalization and needs_reason check |
| tfx_000026 | rejected with no submission_date | dq_rejected_no_submission=True |
| tfx_000037 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000041 | whitespace-padded filing_status | GAP TEST: lower() does not strip; may slip past normalization and needs_reason check |
| tfx_000045 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000050 | blank fee_amount | null, not imputed, reported in blank count |
| tfx_000053 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000059 | submission_date as "Month D, YYYY" | dq_unparseable_submission_date=True |
| tfx_000068 | whitespace-padded filing_status | GAP TEST: lower() does not strip; may slip past normalization and needs_reason check |
| tfx_000072 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000074 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000077 | duplicate filing_id pair | GAP TEST: script has no duplicate check; passes silently |
| tfx_000088 | fee_amount="$150" | dq_fee_non_numeric=True, left null |
| tfx_000089 | rejected with no submission_date | dq_rejected_no_submission=True |
| tfx_000092 | submission_date as "Month D, YYYY" | dq_unparseable_submission_date=True |
| tfx_000093 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000094 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000096 | fee_amount="free" | dq_fee_non_numeric=True, left null |
| tfx_000100 | blank due_date | days_until_due null; excluded from snapshot verification; no unparseable flag (blank != unparseable) |
| tfx_000120 | blank fee_amount | null, not imputed, reported in blank count |
| tfx_000127 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000129 | mixed-case filing_status | normalized to lowercase |
| tfx_000131 | blank fee_amount | null, not imputed, reported in blank count |
| tfx_000139 | fee_amount="N/A" | dq_fee_non_numeric=True, left null |
| tfx_000141 | fee_amount="$150" | dq_fee_non_numeric=True, left null |
| tfx_000151 | fee_amount="N/A" | dq_fee_non_numeric=True, left null |
| tfx_000154 | payment_status=PAID on failed row | GAP TEST: dq_failed_but_paid checks eq("paid"); uppercase may evade flag |
| tfx_000155 | blank due_date | days_until_due null; excluded from snapshot verification; no unparseable flag (blank != unparseable) |
| tfx_000156 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000160 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000162 | mixed-case filing_status | normalized to lowercase |
| tfx_000163 | mixed-case filing_status | normalized to lowercase |
| tfx_000164 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000170 | fee_amount="N/A" | dq_fee_non_numeric=True, left null |
| tfx_000175 | fee_amount="TBD" | dq_fee_non_numeric=True, left null |
| tfx_000177 | payment_status=PAID on failed row | GAP TEST: dq_failed_but_paid checks eq("paid"); uppercase may evade flag |
| tfx_000180 | blank fee_amount | null, not imputed, reported in blank count |
| tfx_000184 | duplicate filing_id pair | GAP TEST: script has no duplicate check; passes silently |
| tfx_000187 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000188 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000199 | blank fee_amount | null, not imputed, reported in blank count |
| tfx_000209 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000210 | submission_date as "Month D, YYYY" | dq_unparseable_submission_date=True |
| tfx_000211 | mixed-case filing_status | normalized to lowercase |
| tfx_000213 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000215 | submission_date as "Month D, YYYY" | dq_unparseable_submission_date=True |
| tfx_000217 | fee_amount="free" | dq_fee_non_numeric=True, left null |
| tfx_000223 | mixed-case filing_status | normalized to lowercase |
| tfx_000227 | whitespace-padded filing_status | GAP TEST: lower() does not strip; may slip past normalization and needs_reason check |
| tfx_000228 | mixed-case filing_status | normalized to lowercase |
| tfx_000238 | payment_status=PAID on failed row | GAP TEST: dq_failed_but_paid checks eq("paid"); uppercase may evade flag |
| tfx_000244 | payment_status=PAID on failed row | GAP TEST: dq_failed_but_paid checks eq("paid"); uppercase may evade flag |
| tfx_000245 | mixed-case filing_status | normalized to lowercase |
| tfx_000246 | blank days_relative_to_due | excluded from verification, no flag |
| tfx_000249 | mixed-case filing_status | normalized to lowercase |
| tfx_000251 | submission_date as "Month D, YYYY" | dq_unparseable_submission_date=True |
| tfx_000262 | duplicate filing_id pair | GAP TEST: script has no duplicate check; passes silently |
| tfx_000278 | whitespace-padded filing_status | GAP TEST: lower() does not strip; may slip past normalization and needs_reason check |
| tfx_000289 | mixed-case filing_status | normalized to lowercase |
| tfx_000292 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000297 | blank fee_amount | null, not imputed, reported in blank count |
| tfx_000303 | blank fee_amount | null, not imputed, reported in blank count |
| tfx_000304 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000315 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000320 | mixed-case filing_status | normalized to lowercase |
| tfx_000326 | fee_amount="free" | dq_fee_non_numeric=True, left null |
| tfx_000333 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000334 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000340 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000345 | rejected with no submission_date | dq_rejected_no_submission=True |
| tfx_000358 | blank fee_amount | null, not imputed, reported in blank count |
| tfx_000368 | submission_date as "Month D, YYYY" | dq_unparseable_submission_date=True |
| tfx_000369 | fee_amount="$150" | dq_fee_non_numeric=True, left null |
| tfx_000370 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000374 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000383 | due_date in DD-MM-YYYY | dq_unparseable_due_date=True, date left null |
| tfx_000389 | mixed-case filing_status | normalized to lowercase |
| tfx_000394 | blank due_date | days_until_due null; excluded from snapshot verification; no unparseable flag (blank != unparseable) |
| tfx_000396 | blank days_relative_to_due | excluded from verification, no flag |
| tfx_000397 | fee_amount="TBD" | dq_fee_non_numeric=True, left null |
| tfx_000403 | mixed-case filing_status | normalized to lowercase |
| tfx_000407 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000408 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000415 | mixed-case filing_status | normalized to lowercase |
| tfx_000419 | blank due_date | days_until_due null; excluded from snapshot verification; no unparseable flag (blank != unparseable) |
| tfx_000425 | blank days_relative_to_due | excluded from verification, no flag |
| tfx_000426 | rejected with no submission_date | dq_rejected_no_submission=True |
| tfx_000434 | whitespace-padded filing_status | GAP TEST: lower() does not strip; may slip past normalization and needs_reason check |
| tfx_000439 | fee_amount="TBD" | dq_fee_non_numeric=True, left null |
| tfx_000442 | blank days_relative_to_due | excluded from verification, no flag |
| tfx_000443 | submission_date as "Month D, YYYY" | dq_unparseable_submission_date=True |
| tfx_000453 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000462 | mixed-case filing_status | normalized to lowercase |
| tfx_000468 | days_relative_to_due inconsistent with snapshot | dq_days_relative_mismatch=True, consistency warning prints |
| tfx_000479 | submission_date as "Month D, YYYY" | dq_unparseable_submission_date=True |
| tfx_000489 | payment_status=PAID on failed row | GAP TEST: dq_failed_but_paid checks eq("paid"); uppercase may evade flag |

## test_fixture_fatal.csv
Row ftl_000: status failed with blank failure_reason. Expected: cleaning script HALTS on assertion, writes no output. Run separately; a loud failure here is a pass.
