# GT Full Flow Planned dates stay blank for ever on orders that never get a pick date

- **Date:** 2026-12-31
- **Reported as:** "also fill the actual and planner date whenever it is blank in both FMS gt and kasa", then "start with the GT planned dates, safer version".
- **Symptom:** 205 Delivered / Head Office rows of Full Flow FMS have blank AA / AF / AK and 124 of them a blank AO (739 cells, copy of 31-Dec 09:20).
- **Where:** `scripts/gt_full_flow_fms_planned_status_google_sheet_alerts_quota_fixed_v3.py`, `process_row()`.
- **Root cause:** AA / AF / AK / AO start from the pick date X. Head Office orders are never picked in Vinculum, and some delivered rows never got an X, so the chain never started.
- **Fix:** `plan_basis()`.
  - X blank and AJ = Delivered or Head Office (HO): plan from W (the planned pick date) with the same offsets and holidays.
  - Those dates never move. If X arrives later, Status / Time Delay are measured against the Planned date on the sheet.
  - An open row still waits for its real X. A guess there would change later: of 437 orders since 1-Nov, about 380 would have been guessed first and about 300 of those would have moved by a day or more, with nothing on the sheet saying so (user's objection, 31-Dec).
  - W is not guessed when the punch date S is blank (30 rows, 18 to 26-Aug): a guess gives 20 of the 30 a wrong pick status. Fill S from Vinculum first; W then follows by the normal rule.
  - Actuals are still never written (2026-11-11). The AO rule for a POD without a pick (2026-10-31) is unchanged.
- **Evidence:** old and new `process_row` replayed on all 12,255 rows: 739 blank Planned cells filled, 0 filled Planned cells changed, no other cell changed, second run changes nothing. Late X / AL / AP simulated on the 205 rows (820 checks): 0 planned dates moved. Suite: 337 passed (315 before; no existing test changed).
- **Still open:** the 30 blank S (and W) above; blank Actuals (only from real evidence).
- **Related:** 2026-11-11-fabricated-stage-actuals.md, 2026-10-31-pod-status-blank-when-pick-date-blank.md
