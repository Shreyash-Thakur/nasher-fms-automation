"""Head Office (HO) lines (2026-11-16): AJ "Head Office (HO)" is a closed marker for the nightly jobs.

GeneralTrade_FMS GtHoMark.js marks lines of Vinculum orders located at H01 with "Head Office (HO)" in AJ and the dashboards hide
them. The nightly job must leave such a line exactly as marked (like Cancelled / Virtual Invoice / OOS), and a POD match must
never turn it into "Delivered" (the pod script treats it as closed too).
"""
from datetime import datetime

import pytest


def test_ho_is_a_closed_marker(ff, pod):
    assert "head office (ho)" in ff.CLOSED_MARKERS
    assert "head office (ho)" in pod.CLOSED_MARKERS


def test_row_with_ho_in_aj_is_closed(ff):
    assert ff.row_is_closed({"Order Delivery Status": "Head Office (HO)"}) is True
    assert ff.row_is_closed({"Order Delivery Status": " head office (ho) "}) is True
    assert ff.row_is_closed({"Order Delivery Status": "Delivered"}) is False


def test_ho_row_never_written_by_backfill(make):
    rows = [{"GT Number": "GT1", "Vinculum SKU": "S", "Order No": "N461001", "Order Delivery Status": "Head Office (HO)"}]
    sales = [{"Order No": "N461001", "ExtOrderNo": "GT1", "SKU Code": "S", "Invoice No": "I/1"}]
    writes, _ = make.plan(rows, sales)
    assert writes == []


def test_pod_never_turns_ho_into_delivered(pod, monkeypatch):
    # 699c1c4: the POD index is keyed by Order No alone (pod_index), not "GT|ORDER".
    rec = {"gt": "GT1", "order": "N461001", "date": datetime(2026, 9, 10), "url": "https://drive/x",
           "filename": "GT1 | POD | N461001 | 10-09-2026 | x.pdf"}
    monkeypatch.setattr(pod, "pod_index", {pod.normalize_order("N461001"): [rec]})
    row = [""] * 49
    row[pod.COL_GT - 1] = "GT1"
    row[pod.COL_ORDER - 1] = "N461001"
    row[pod.COL_AJ - 1] = "Head Office (HO)"
    *_, updates = pod.build_sheet_update_requests([row])
    assert updates == []


def test_closed_ho_row_with_filler_is_never_written_or_read_as_invoiced(ff, pod, make, monkeypatch):
    """2026-12-15: a closed HO line has AJ "Closed" and "Closed" in every blank cell (ops request)."""
    assert ff.row_is_closed({"Order Delivery Status": "Closed"}) is True
    rows = [{"GT Number": "GT1", "Vinculum SKU": "S", "Order No": "N461001", "Order Delivery Status": "Closed"}]
    sales = [{"Order No": "N461001", "ExtOrderNo": "GT1", "SKU Code": "S", "Invoice No": "I/1"}]
    writes, _ = make.plan(rows, sales)
    assert writes == []
    row = [""] * 49
    row[pod.COL_GT - 1], row[pod.COL_ORDER - 1] = "GT1", "N461001"
    for c in (pod.COL_AJ, pod.COL_AP, pod.COL_AU, pod.COL_AV, pod.COL_AW):
        row[c - 1] = "Closed"
    assert pod.row_is_cancelled(row) is True
    assert pod._has_evidence(row, pod.COL_AW) is False
    monkeypatch.setattr(pod, "pod_index", {})
    *_, updates = pod.build_sheet_update_requests([row])
    assert updates == []
