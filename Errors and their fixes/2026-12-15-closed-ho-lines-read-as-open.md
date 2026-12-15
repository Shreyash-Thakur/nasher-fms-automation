# Nightly jobs read a "Closed" HO line as an open line

- **Date:** 2026-12-15
- **Reported as:** "for Head Office orders, please mark the status as Closed … all columns except already filled ones need to be mentioned closed." Found while checking the readers before that fill.
- **Symptom:** 621 Full Flow rows have AJ = "Closed". The jobs counted them as open lines. Once AW says "Closed", the POD step would read it as an invoice number.
- **Where:** `CLOSED_MARKERS` in scripts/gt_full_flow_fms_yes_no_all_or_latest.py and scripts/gt_full_flow_fms_pod_update_google_sheet_gt_and_order_only.py.
- **Root cause:** on 8-Dec the HO lines' status moved from "Head Office (HO)" (a marker since 16-Nov) to "Closed", and "closed" was never added to the marker list.
- **Why it wasn't caught:** the closed lines have no Vinculum invoice, so nothing was ever written on them.
- **Fix:** "closed" is a closed marker in both scripts. Such a line is never filled, refreshed or given an AJ stage.
- **Evidence:** `pytest tests/test_ho_marker.py`: 1 failed, 4 passed before; all 5 passed after. Full suite: 314 passed, 1 failed (the older failure below). In the 11:46 export no row has "Closed" in J / P:AW without AJ = "Closed".
- **Blast radius:** every reader of `row_is_closed` / `row_is_cancelled`.
- **Still open:** `test_pick_date_swap.py::test_apply_backs_up_then_writes_serials` has failed since 7-Dec-2026, because its fixture date 2026-12-07 is no longer in the future. The workflow skips the Full Flow step when tests fail, so that step has not run since then. Not changed here.
- **Related:** 2026-11-16-ho-orders-marked-and-hidden.md
