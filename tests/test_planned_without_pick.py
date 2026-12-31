"""
Delivered / Head Office rows without a pick date get their Planned dates, once  -  2026-12-31.

User: "fill the ... planned date whenever it is blank", then: a date that changes later without anyone knowing is wrong.
So a row that is finished or never picked (Delivered, Head Office) is planned from W and those dates never move; an open
row keeps AA / AF / AK / AO blank until its real pick date (X) is in, as before.
"""
import pytest

from conftest import _load
from test_no_fabricated_actuals import _row, _run

HO, DONE = "Head Office (HO)", "Delivered"
PLAN = ("R", "W", "AA", "AF", "AK", "AO")
BASE = dict(A="18-Aug-2026 10:00:00", R="19-Aug-2026 10:00:00", S="18-Aug-2026 15:00:00", T="Early",
            U="19h 00m 00s", W="19-Aug-2026 15:00:00")
WANT = {"AA": "19-Aug-2026 15:30:00", "AF": "19-Aug-2026 21:30:00", "AK": "19-Aug-2026 22:00:00", "AO": "20-Aug-2026 22:00:00"}


@pytest.fixture(scope="module")
def st():
    return _load("gt_full_flow_fms_planned_status_google_sheet_alerts_quota_fixed_v3.py", "plannedstatus_nopick")


def _cells(st, holidays=frozenset(), **cells):
    _, out, _ = _run(st, _row(**cells), holidays=holidays)
    return {k[:-3]: v for k, v in out.items()}


def _planned(cells):
    return {c: v for c, v in cells.items() if c in PLAN}


def _after(st, **cells):
    """The row as the next run reads it."""
    return dict(cells, **_cells(st, **cells))


@pytest.mark.parametrize("status", [HO, DONE, "delivered"])
def test_finished_or_ho_row_is_planned_from_w(st, status):
    out = _cells(st, **BASE, AJ=status)
    assert _planned(out) == WANT
    assert not {"X", "Y", "AB", "AC", "AG", "AH", "AL", "AM", "AP", "AQ"} & set(out)      # no Actual, no Status


@pytest.mark.parametrize("status", ["", "Dispatched", "Cancelled", "Virtual Invoice", "RTV", "Closed"])
def test_open_and_closed_rows_get_nothing(st, status):
    assert _planned(_cells(st, **BASE, AJ=status)) == {}


def test_open_row_is_planned_from_the_real_pick_as_before(st):
    out = _cells(st, **BASE, X="21-Aug-2026 12:00:00")
    assert _planned(out) == {"AA": "21-Aug-2026 12:30:00", "AF": "21-Aug-2026 18:30:00",
                             "AK": "21-Aug-2026 19:00:00", "AO": "22-Aug-2026 19:00:00"}


def test_new_ho_row_gets_w_and_the_rest_in_one_run(st):
    assert _planned(_cells(st, **dict(BASE, W=""), AJ=HO)) == dict(WANT, W="19-Aug-2026 15:00:00")


def test_blank_punch_date_is_never_guessed(st):
    """The 30 rows of 18 to 26-Aug: W waits for the real punch date (a guess gives 20 of 30 a wrong pick status)."""
    out = _cells(st, A=BASE["A"], R=BASE["R"], X="19-Aug-2026 12:00:00", AA="19-Aug-2026 12:30:00",
                 AF="19-Aug-2026 18:30:00", AK="19-Aug-2026 19:00:00", AO="20-Aug-2026 19:00:00", AJ=DONE)
    assert not {"W", "Y", "Z"} & set(out)


@pytest.mark.parametrize("later", [
    dict(X="25-Aug-2026 12:00:00"), dict(X="18-Aug-2026 16:00:00", AL="18-Aug-2026 18:00:00"),
    dict(AP="24-Aug-2026"), dict(X="25-Aug-2026 12:00:00", AL="26-Aug-2026 09:00:00", AP="27-Aug-2026"),
    dict(AJ=DONE), dict(AJ=""), dict(S="22-Aug-2026 09:00:00")])
def test_a_written_date_never_moves_whatever_arrives_later(st, later):
    row = dict(_after(st, **BASE, AJ=HO), **later)
    for _ in range(3):
        assert _planned(_cells(st, **row)) == {}
        row = _after(st, **row)


def test_status_is_measured_against_the_planned_date_on_the_sheet(st):
    row = dict(_after(st, **BASE, AJ=DONE), X="25-Aug-2026 12:00:00", AL="25-Aug-2026 18:00:00", AP="26-Aug-2026")
    out = _cells(st, **row)
    assert (out["AM"], out["AN"]) == ("Delay", "5d 20h 00m 00s")          # AL 25-Aug 18:00 vs AK 19-Aug 22:00
    assert (out["AQ"], out["AR"]) == ("Delay", "6d")                      # AP 26-Aug vs AO 20-Aug


def test_pod_without_pick_keeps_the_31_oct_rule_for_ao(st):
    out = _cells(st, **BASE, AJ=DONE, AP="24-Aug-2026")
    assert out["AO"] == "19-Aug-2026 22:00:00"                            # S + 31h
    assert {c: out[c] for c in ("AA", "AF", "AK")} == {c: WANT[c] for c in ("AA", "AF", "AK")}


def test_holidays_are_skipped(st):
    from datetime import date
    assert _cells(st, holidays={date(2026, 8, 20)}, **BASE, AJ=HO)["AO"] == "21-Aug-2026 22:00:00"
