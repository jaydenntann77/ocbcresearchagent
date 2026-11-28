"""The rates showcase client: Crestview Data Centres Pte Ltd (C014).

One hand-built client whose book tells a coherent interest-rate story, so the app can show what it does
with a borrower's swaps as well as with FX:

* an SGD 400m SORA-linked term loan, hedged under a board policy of keeping 50-80% of it at fixed rates
  with pay-fixed SGD SORA swaps of up to five years (the loan itself is in the profile: loans are not in
  the sales/Murex export);
* three pay-fixed swaps outstanding (SGD 240m). The SGD 100m 3-year swap matures within two weeks, after
  which SGD 140m is fixed, below the policy's 50%;
* one earlier swap maturity, re-fixed with a new two-year swap within days;
* a board that turned down a SORA cap for its upfront premium, and a CFO who asked whether the company
  could fix below the swap rate if it accepted some risk;
* USD/SGD forwards buying USD for servers and cooling equipment from US suppliers.

Like the Brightway showcase client (app/clientdata/showcase.py) it is ALWAYS in the book, loaded read-only
from committed files (dummy_data/crestview/) whose dates are all relative to today ("T-363", "T+8"), so
the maturity stays upcoming whenever the app runs. LIVE/DEAD status is computed at load. The app never
writes to dummy_data/; asks a salesperson logs about this client go to the database like any other.

This module is also the TOOL that (re)creates those files:

    python -m app.clientdata.crestview --write

Everything is FICTIONAL: the company, people, CIF, trade numbers and rates (made-up fixed rates and FX
levels, not market data); e-mail addresses use example.com. Interest rate swaps use the export's columns
with Trn.Fmly IRD, Trn.Group IRS, Trn.Type OIS; BUY means the client pays fixed; Strike / Rate is the
fixed rate in %.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, time, timedelta
from pathlib import Path

from app.clientdata import generate, patterns, showcase
from app.clientdata.generate import Book
from app.common import config
from app.common.timeutil import today_sgt

FOLDER = config.ROOT / "dummy_data" / "crestview"
FILES = {t: f"crestview_{t}.csv" for t in ("clients", "contacts", "trades", "interactions")}
CLIENT_ID = "C014"
CLIENT_IDS = (CLIENT_ID,)
INTERACTION_PREFIX = "IS-"
CONTRACT_BASE = 52_610_000

CLIENT = {
    "client_id": CLIENT_ID, "sibs_cif": "731902514", "counterpart_name": "Crestview Data Centres Pte Ltd",
    "counterpart_label": "CRESTVIEW DC", "aliases": "Crestview;Crestview Data Centres;Crestview DC",
    "cust_seg": "LC", "industry": "Data Centres", "country": "SG", "profile": "SGD borrower",
    "hedging_notes": ("Builds and runs data centres in Singapore. Borrowing: an SGD 400m term loan at SORA plus a "
                      "margin, refinanced and upsized to fund a new data hall, repayable in 2030. Board treasury "
                      "policy: keep 50-80% of the loan at fixed rates with SGD SORA interest rate swaps of up to "
                      "5 years. The board prefers no upfront premiums (it turned down a SORA cap because of its "
                      "premium), and a structure that includes a sold option needs treasury-committee approval. "
                      "Also buys USD for servers and cooling equipment from US suppliers, hedged with USD/SGD "
                      "forwards once an order is confirmed."),
    "preferred_pairs": "USDSGD",
}
RM = "RM001"
CONTACTS = [("PC01", "Ryan", "Goh", "CFO", 1), ("PC02", "Michelle", "Ho", "Treasury Manager", 0)]
RATES_DEALER = ("D205", "JOEL.LIM")
FX_DEALER = ("D102", "SARAH.CHUA")

# Pay-fixed SGD SORA OIS swaps: (booked, matures, tenor, SGD m, fixed rate %, remark), days relative to today.
SWAPS = [
    (-1095, -366, "2Y", 60.0, 3.10, "Hedge of SORA term loan"),
    (-1087, 8, "3Y", 100.0, 2.95, "Hedge of SORA term loan"),
    (-545, 1281, "5Y", 80.0, 2.35, "Hedge of SORA term loan (upsized facility)"),
    (-363, 367, "2Y", 60.0, 1.95, "Re-fix of the 2Y swap that matured"),
]
# USD/SGD forwards buying USD for equipment: (booked, matures, tenor, USD m, remark)
FX_FORWARDS = [
    (-152, -61, "3M", 4.0, "Equipment order: chillers"),
    (-40, 50, "3M", 6.0, "Equipment order: data hall 2 servers"),
    (-12, 78, "3M", 3.5, "Equipment order: cooling units"),
]
SALES_CREDIT_BP = 2.0    # made-up running sales credit on swaps, in basis points a year
# Logged asks: (days relative to today, HH:MM, contact, instrument, topic, question, what was sent)
ASKS = [
    (-398, "10:12", "PC02", "SORA", "rates",
     "Our 2-year swap matures next month. What is OCBC's view on SORA and SGD swap rates before we decide whether "
     "to re-fix?",
     "Sent OCBC's SGD rates commentary; client re-fixed SGD 60m for two years."),
    (-331, "15:40", "PC01", "SORA", "hedging",
     "The board asked about a SORA cap on SGD 100m instead of a swap. Could you send an indicative premium for a "
     "3-year cap?",
     "Sent an indicative cap premium; the board declined because of the upfront cost."),
    (-248, "09:05", "PC01", "SORA", "rates",
     "How does compounded SORA in arrears work for the interest periods on our term loan?",
     "Explained compounded SORA and the loan's lookback convention."),
    (-179, "11:25", "PC02", "SORA", "rates",
     "Could you send OCBC's latest view on SORA and MAS policy for our quarterly treasury report?",
     "Sent OCBC's SORA and MAS policy commentary."),
    (-94, "16:50", "PC01", "SORA", "hedging",
     "Interest costs are running above budget. Is there a way to fix below the current swap rate if we accept some "
     "risk, without paying an upfront premium?",
     "Explained the options in general terms; client will revisit when the 3-year swap comes up for renewal."),
    (-41, "14:15", "PC02", "USDSGD", "forecast",
     "We are confirming the server order for the new data hall. What is OCBC's USD/SGD view for the next six "
     "months?",
     "Sent OCBC's USD/SGD forecast; client booked a USD forward."),
    (-13, "08:40", "PC01", "SORA", "rates",
     "SORA has been creeping up. Is OCBC still expecting SGD rates to rise into next year?",
     "Sent OCBC's SORA commentary."),
]


def _client() -> dict:
    code, rm_name, l1, l2, l3 = next(r for r in generate.RMS if r[0] == RM)
    return CLIENT | {"cust_rm": rm_name, "customer_rm_code": code, "rm_team_l1": "OCBC Singapore",
                     "rm_team_l2": l1, "rm_team_l3": l2, "rm_team_l4": l3, "rm_team_l5": rm_name}


def swap_row(c: dict, *, contract: int, tdate: date, maturity: date, tenor: str, notional: float, fixed: float,
             remark: str, live: bool, hhmm: str) -> dict:
    """One pay-fixed SGD SORA OIS swap in the export's fields (absolute dates; write_files makes them T±)."""
    years = max((maturity - tdate).days, 0) / 365
    credit = round(notional * SALES_CREDIT_BP / 1e4 * years, 2)
    last_op = "New" if live else "Maturity"
    start = tdate + timedelta(days=2)
    row = {f: "" for f in patterns.schema.TRADE_FIELDS}
    row.update({
        "contract_ref": f"{contract}", "trn_internal": f"{contract}", "portfolio": "SG_IRD_SALES_CORP",
        "trade_category": "Sales", "dealer": RATES_DEALER[1], "remark": remark,
        "counterpart_label": c["counterpart_label"], "counterpart_name": c["counterpart_name"],
        "cust_seg": c["cust_seg"], "cust_rm": c["cust_rm"], "trn_date": tdate.isoformat(),
        "period_start": start.isoformat(), "period_end": maturity.isoformat(),
        "instrument_label": f"SGD SORA OIS {tenor}", "ccy1": "SGD", "notional1": notional, "ccy2": "SGD",
        "notional2": notional, "initial_price": None, "strike_rate": fixed, "sale_credit_ccy": "SGD",
        "sales_fx_margin_fcy": None, "amt_sales_credit_udf_fcy": credit, "total_sale_credit_fcy": credit,
        "nominal_ccy": "SGD", "nominal_amt_adj": notional, "notional_sgd": notional, "sales_fx_margin_sgd": None,
        "amt_sales_credit_udf_sgd": credit, "total_sales_credit_sgd": credit, "cost_centre": "SGTM101",
        "strategy": "CLIENT_HEDGE", "trn_family": "IRD", "trn_group": "IRS", "trn_type": "OIS",
        "status": "LIVE" if live else "DEAD", "ta_rm_id": c["customer_rm_code"], "expiry_date": maturity.isoformat(),
        "trn_external": f"EXT{contract}", "buy_sell": "BUY", "spot_margin": None, "comment_1": "",
        "sibs_cif": c["sibs_cif"], "rm_team_l1": c["rm_team_l1"], "rm_team_l2": c["rm_team_l2"],
        "rm_team_l3": c["rm_team_l3"], "rm_team_l4": c["rm_team_l4"], "rm_team_l5": c["rm_team_l5"],
        "customer_rm_code": c["customer_rm_code"], "amendment_status": "Not amended",
        "contract_source_module": "IRD", "last_market_operation": last_op, "contract_last_event": "Insertion",
        "contract_last_impact_event": last_op, "sys_date": tdate.isoformat(), "sys_time": f"{hhmm}:00",
        "fxspot0s": 1.0, "fxspot1s": 1.0, "fxspot2s": 1.0, "pl_ccy": "SGD", "entity": "OCBC SG",
        "entity_accounting_ccy": "SGD", "external_inter_intra": "External", "internal": "N",
        "dealer_id": RATES_DEALER[0], "trader_credit_udf_fcy": round(credit * 0.2, 2),
        "trader_credit_udf_sgd": round(credit * 0.2, 2), "total_client_markup_fcy": credit,
        "total_client_markup_sgd": credit,
    })
    for f in patterns.NPV_FIELDS:
        row[f] = None   # no mark-to-market: it would imply a current swap rate, which the book does not have
    return row


def build(today: date | None = None) -> Book:
    """The Crestview book with absolute dates for `today` (used to write the files). Deterministic."""
    today = today or today_sgt()
    c = _client()
    spots = {p: v[0] for p, v in generate.PAIRS.items()}
    at = lambda n: today + timedelta(days=n)   # noqa: E731
    contract = CONTRACT_BASE
    trades: list[dict] = []
    for k, (booked, matures, tenor, sgd_m, fixed, remark) in enumerate(SWAPS):
        contract += 13 + k
        trades.append(swap_row(c, contract=contract, tdate=at(booked), maturity=at(matures), tenor=tenor,
                               notional=sgd_m * 1e6, fixed=fixed, remark=remark, live=matures >= 0,
                               hhmm=f"{10 + k:02d}:{(19 * k) % 60:02d}"))
    _, dp, pip = patterns._anchor("USDSGD")
    for k, (booked, matures, tenor, usd_m, remark) in enumerate(FX_FORWARDS):
        contract += 7 + k
        spot = round(showcase._spot("USDSGD", booked), dp)
        margin = showcase.MARGIN_PIPS * pip
        fwd = spot * (1 - showcase.CARRY["USDSGD"] * max(matures - booked, 0) / 365)
        strike = round(fwd + margin, dp + 1)     # the client buys USD
        trades.append(patterns.trade_row(c, contract=contract, suffix="", tdate=at(booked), maturity=at(matures),
                                         pair="USDSGD", side="BUY", notional=usd_m * 1e6,
                                         label=f"USD/SGD Fwd {tenor}", spot=spot, strike=strike, margin=margin,
                                         live=matures >= 0, spots=spots, remark=remark, comment="",
                                         sys_time=f"{14 + k:02d}:{(23 * k) % 60:02d}:00", dealer=FX_DEALER))
    trades.sort(key=lambda r: (r["trn_date"], r["trn_internal"]))
    contacts = [{"contact_id": pid, "client_id": CLIENT_ID, "first_name": first, "last_name": last, "title": title,
                 "email": f"{first.lower()}.{last.lower()}@crestview.example.com", "is_primary": primary}
                for pid, first, last, title, primary in CONTACTS]
    interactions = []
    for k, (offset, hhmm, pid, inst, topic, question, sent) in enumerate(ASKS, start=1):
        d = patterns._weekday(at(offset))
        hh, mm = (int(x) for x in hhmm.split(":"))
        interactions.append({
            "interaction_id": f"{INTERACTION_PREFIX}{CLIENT_ID}-{k:02d}", "client_id": CLIENT_ID, "contact_id": pid,
            "asked_at": datetime.combine(d, time(hh, mm)).isoformat(), "logged_by": c["cust_rm"],
            "question": question, "instruments": inst, "topic": topic, "answer_summary": sent,
            "conversation_id": None})
    return Book([c], contacts, trades, interactions)


def load(today: date | None = None, folder: Path = FOLDER) -> Book:
    """The Crestview book with every T± date resolved against `today` (SGT). Read-only."""
    return patterns.load(today, folder, FILES)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Regenerate the Crestview client files (dummy_data/crestview/).")
    ap.add_argument("--write", action="store_true", help="overwrite dummy_data/crestview/*.csv")
    ap.add_argument("--folder", type=Path, default=FOLDER)
    args = ap.parse_args(argv)
    today = today_sgt()
    book = build(today)
    if args.write:
        for p in patterns.write_files(book, today, args.folder, FILES):
            print(f"wrote {p}")
    live = sum(t["expiry_date"] >= today.isoformat() for t in book.trades)
    print(f"{book.clients[0]['counterpart_name']}: {len(book.trades)} trade rows ({live} live), "
          f"{len(book.interactions)} logged asks" + ("" if args.write else " (dry run; add --write to write the files)"))


if __name__ == "__main__":
    main()
