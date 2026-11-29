"""Interest rate swaps in the client book, the Crestview rates showcase client (C014), the maturity
profile, and reading the 5 Nov snapshot as of today.

* IRS rows (Murex IRD/IRS) are grouped by currency and index ("SGD SORA"), never netted with FX;
  BUY = pay fixed; the fixed rate comes from Strike / Rate;
* a new swap in the same direction within 7 days of an earlier maturity looks like a re-fix;
* Crestview's story holds whatever day the app runs: the SGD 100m swap matures within two weeks and
  pay-fixed cover falls from SGD 240m to SGD 140m; one earlier maturity was re-fixed;
* the maturities view gives verified totals per week or month and per client.
"""
import csv
import re
from datetime import date, timedelta
from pathlib import Path

import pytest

from app.clientdata import crestview, insights, patterns, schema
from app.clientdata.book import ClientBook, as_of
from app.clientdata.identify import identify
from app.clientdata.store import Store
from app.clientdata.trade_context import (PAY, RECEIVE, build_rate_items, rate_group, rates_request, trade_context,
                                          trade_contexts)

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "dummy_data" / "crestview"
DAYS = [date(2026, 11, 28), date(2026, 11, 30), date(2026, 12, 6), date(2027, 2, 14), date(2027, 6, 11)]
CID = crestview.CLIENT_ID


def swap(ref, tdate, maturity, notional, rate, side="BUY", ccy="SGD", label="SGD SORA OIS 3Y", status=None,
         today=date(2026, 11, 30)):
    return {"trn_internal": ref, "trn_family": "IRD", "trn_group": "IRS", "trn_type": "OIS", "instrument_label": label,
            "ccy1": ccy, "ccy2": ccy, "notional1": notional, "notional2": notional, "notional_sgd": notional,
            "strike_rate": rate, "buy_sell": side, "trn_date": tdate.isoformat(), "expiry_date": maturity.isoformat(),
            "status": status or ("LIVE" if maturity >= today else "DEAD"), "strategy": "CLIENT_HEDGE"}


def fwd(ref, tdate, maturity, usd, side="BUY", today=date(2026, 11, 30)):
    return {"trn_internal": ref, "trn_family": "CURR", "trn_group": "FXD", "trn_type": "FXD",
            "instrument_label": "USD/SGD Fwd 3M", "ccy1": "USD", "ccy2": "SGD", "notional1": usd,
            "notional2": usd * 1.3, "notional_sgd": usd * 1.3, "buy_sell": side, "trn_date": tdate.isoformat(),
            "expiry_date": maturity.isoformat(), "status": "LIVE" if maturity >= today else "DEAD",
            "strategy": "CLIENT_HEDGE"}


T = date(2026, 11, 30)


def test_irs_rows_are_grouped_by_currency_and_index_and_never_netted_with_fx():
    trades = [swap("S1", T - timedelta(1000), T + timedelta(8), 100e6, 2.95),
              swap("S2", T - timedelta(500), T + timedelta(900), 80e6, 2.35, label="SGD SORA OIS 5Y"),
              swap("S3", T - timedelta(10), T + timedelta(700), 20e6, 2.10, side="SELL", label="SGD OIS 2Y"),
              swap("U1", T - timedelta(30), T + timedelta(300), 50e6, 4.1, ccy="USD", label="USD SOFR OIS 1Y"),
              fwd("F1", T - timedelta(20), T + timedelta(60), 5e6)]
    assert rate_group(trades[0]) == "SGD SORA" and rate_group(trades[2]) == "SGD SORA"   # index from the currency
    assert rate_group(trades[3]) == "USD SOFR" and rate_group(trades[4]) is None
    groups = insights.items_by_pair(trades)
    assert set(groups) == {"SGD SORA", "USD SOFR", "USD/SGD"}
    items = groups["SGD SORA"]
    assert {i.side for i in items} == {PAY, RECEIVE} and all(i.product == "irs" for i in items)
    ctx = trade_context(trades, "SGD rates", T)
    assert ctx["pair"] == "SGD SORA" and ctx["rates"] and ctx["kind"] == "open"
    assert ctx["lines"][0] == {"label": "Open SGD SORA swaps (internal data)",
                               "text": "3 swaps: pay fixed SGD 180.0m, receive fixed SGD 20.0m"}
    assert {"label": "Pay fixed after it matures", "text": "SGD 80.0m"} in ctx["lines"]
    assert ctx["net"]["text"] == "pay fixed SGD 160.0m"
    fx = trade_context(trades, "USDSGD", T)
    assert fx["net"]["text"] == "BUY USD 5.0m" and fx["trade_count"] == 1     # swaps never in the FX net


@pytest.mark.parametrize("text,want", [("SGD SORA", ("SGD", "SORA")), ("SORA", ("SGD", "SORA")),
                                       ("SGD rates", ("SGD", None)), ("USD SOFR", ("USD", "SOFR")),
                                       ("USDSGD", None), ("USD/SGD", None), ("gold", None), ("", None)])
def test_rates_request(text, want):
    assert rates_request(text) == want


def test_refix_and_swap_maturity_idea():
    trades = [swap("OLD", T - timedelta(1095), T - timedelta(366), 60e6, 3.10),
              swap("NEW", T - timedelta(363), T + timedelta(367), 60e6, 1.95),
              swap("DUE", T - timedelta(1087), T + timedelta(8), 100e6, 2.95)]
    ctx = trade_context(trades, "SORA", T)
    idea = next(i for i in ctx["ideas"] if i["kind"] == "maturity")
    assert idea["text"].startswith("Pay fixed SGD 100.0m SORA swap at 2.95% matures in 8 days")
    assert "pay fixed falls from SGD 160.0m to SGD 60.0m" in idea["text"]
    assert "1 looked re-fixed" in idea["text"] and idea["evidence"]["refixed"] == 1
    assert any("re-fix of the pay fixed SGD 60.0m SORA swap at 3.1%" in r for r in ctx["rolls"])
    assert any(r["note"].startswith("re-fix of the swap that matured") for r in ctx["trades"])
    # A swap traded months after the old one matured is a new hedge, not a re-fix.
    late = [trades[0], swap("NEW", T - timedelta(300), T + timedelta(400), 60e6, 1.95), trades[2]]
    assert "0 looked re-fixed" in next(i for i in trade_context(late, "SORA", T)["ideas"])["text"]


def test_no_swaps_on_record():
    ctx = trade_context([fwd("F1", T - timedelta(20), T + timedelta(60), 5e6)], "SGD rates", T)
    assert ctx["kind"] == "never" and ctx["lines"][0]["text"] == "No SGD interest rate swaps on record."


def test_maturity_profile_totals():
    client = {"client_id": "X1", "counterpart_name": "Client X"}
    other = {"client_id": "X2", "counterpart_name": "Client Y"}
    book = [(client, [swap("S1", T - timedelta(1000), T + timedelta(3), 100e6, 2.95),
                      fwd("F1", T - timedelta(80), T + timedelta(10), 5e6)]),
            (other, [fwd("F2", T - timedelta(80), T + timedelta(4), 2e6), fwd("F3", T - timedelta(50), T + timedelta(40), 9e6)])]
    m = insights.maturities(book, T, 14)
    assert m["maturing_deals"] == 3 and m["profile_by"] == "week"
    assert [p["deals"] for p in m["profile"]] == [2, 1]
    assert m["profile"][0]["notional"] == ["SGD 100.0m", "USD 2.0m"]
    assert m["by_client"][0]["client"] == "Client X" and m["by_client"][0]["sgd_equivalent"] == "SGD 106.5m"
    assert m["total"]["sgd_equivalent"] == "SGD 109.1m"
    assert insights.maturities(book, T, 90)["profile_by"] == "month"
    only_swaps = insights.maturities(book, T, 14, pair="SGD SORA")
    assert only_swaps["maturing_deals"] == 1 and only_swaps["deals"][0]["fixed_rate"] == "2.95%"


def test_snapshot_trades_read_as_of_today():
    row = {"status": "LIVE", "expiry_date": "2026-11-20", "last_market_operation": "New"}
    assert as_of(row, date(2026, 11, 20))["status"] == "LIVE"               # matures today: still live
    gone = as_of(row, date(2026, 11, 21))
    assert gone["status"] == "DEAD" and gone["last_market_operation"] == "Maturity" and row["status"] == "LIVE"
    assert as_of({"status": "DEAD", "expiry_date": "2027-01-01"}, date(2026, 11, 21))["status"] == "DEAD"


# ------------------------------------------------------------------ Crestview (C014)
@pytest.fixture
def book(tmp_path):
    clock = {"today": DAYS[0]}
    return ClientBook(Store(tmp_path / "clientdata.db"), today=lambda: clock["today"]), clock


def test_committed_files_hold_only_relative_dates_and_no_status():
    assert sorted(p.name for p in FOLDER.iterdir()) == sorted(crestview.FILES.values())
    for p in FOLDER.iterdir():
        assert not re.search(r"\d{4}-\d{2}-\d{2}", p.read_text(encoding="utf-8")), f"absolute date in {p.name}"
    with (FOLDER / crestview.FILES["trades"]).open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert list(rows[0]) == schema.TRADE_CSV_HEADERS
    assert all(r["Status (LIVE/MKT_OP/DEAD)"] == "" and patterns.REL_RE.match(r["Expiry Date"]) for r in rows)


def test_committed_files_match_the_builder():
    built, loaded = crestview.build(DAYS[0]), crestview.load(DAYS[0])
    key = lambda t: t["trn_internal"]                                                  # noqa: E731
    assert [(t["trn_internal"], t["notional1"], t["instrument_label"], t["strike_rate"]) for t in sorted(built.trades, key=key)] == \
           [(t["trn_internal"], t["notional1"], t["instrument_label"], t["strike_rate"]) for t in sorted(loaded.trades, key=key)]
    assert [i["question"] for i in built.interactions] == [i["question"] for i in loaded.interactions]


def test_always_in_the_book_and_found_by_name(book):
    cb, _ = book
    assert CID in cb.showcase_ids() and cb.client(CID)["counterpart_name"] == "Crestview Data Centres Pte Ltd"
    found = identify("Ryan Goh from Crestview asked for OCBC's SORA view", cb.clients(), cb.contacts())
    assert found.status == "match" and found.candidates[0].client_id == CID
    cb.set_demo(True)
    assert CID in {c["client_id"] for c in cb.clients()}


@pytest.mark.parametrize("today", DAYS[:3])
def test_the_story_holds_whatever_the_day(book, today):
    cb, clock = book
    clock["today"] = today
    c = cb.client(CID)
    trades = cb.trades(c)
    assert all(t["trn_date"] <= today.isoformat() for t in trades)
    ctx = trade_contexts(trades, ["SGD rates"], today, cb.interactions(CID, 1000))[0]
    assert ctx["pair"] == "SGD SORA"
    assert ctx["lines"][0]["text"] == "3 swaps: pay fixed SGD 240.0m"
    assert {"label": "Pay fixed after it matures", "text": "SGD 140.0m"} in ctx["lines"]
    idea = next(i for i in ctx["ideas"] if i["kind"] == "maturity")
    assert idea["evidence"]["days"] <= 14 and "from SGD 240.0m to SGD 140.0m" in idea["text"]
    assert idea["evidence"]["refixed"] == 1
    ov = insights.overview(c, cb.contacts(CID), trades, cb.interactions(CID, 1000), today)
    assert [p["pair"] for p in ov["pairs"]] == ["SGD SORA", "USD/SGD"]
    assert "SGD 400m term loan" in ov["client"]["hedging_notes"]
    m = insights.maturities([(c, trades)], today, 14)
    assert m["maturing_deals"] == 1 and m["deals"][0]["has_rolled_this_pair_before"]


def test_crestview_leads_the_two_week_maturity_profile(book):
    cb, clock = book
    clock["today"] = DAYS[1]
    m = insights.maturities([(c, cb.trades(c)) for c in cb.clients()], DAYS[1], 14)
    assert m["by_client"][0]["client"] == "Crestview Data Centres Pte Ltd"
