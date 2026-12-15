# Nightly run skipped "Run Full Flow FMS script" from 7-Dec-2026

- **Date:** 2026-12-15
- **Symptom:** every scheduled run failed at "Run tests", so the Full Flow step and its reports were skipped. POD and planned-status steps still ran.
- **Where:** `tests/test_pick_date_swap.py::test_apply_backs_up_then_writes_serials`
- **Root cause:** the test needs 07-Dec-2026 to be a future date but used the real calendar (`date.today()` in `scripts/repair_swapped_pick_dates.py`), so it began failing once that day arrived.
- **Fix:** test only. A fixture pins "today" to 11-Nov-2026 for this file. No script changed.
- **Evidence:** before: `1 failed, 314 passed`. After: `315 passed`.
- **After the fix:** the first good run fills about a week of missed updates. Run the workflow once with `backfill_mode = dry-run` and read its log first. `sales_lookback_days` must cover the gap (default 7).
