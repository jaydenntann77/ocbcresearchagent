import csv
import sqlite3
from contextlib import closing

from app.clientdata import generate, insights, schema
from app.clientdata.book import ClientBook
from app.clientdata.store import Store
from app.common import config


def test_trade_schema_keeps_only_the_columns_in_use():
    assert len(schema.TRADE_COLUMNS) == len(set(schema.TRADE_FIELDS)) == len(set(schema.TRADE_HEADERS)) == 21
    assert "counterpart_name" in schema.TRADE_FIELDS


def test_trade_files_use_the_schema_columns():
    for p in sorted((config.ROOT / "dummy_data").rglob("*trades.csv")):
        with p.open(encoding="utf-8") as f:
            assert next(csv.reader(f)) == schema.TRADE_HEADERS, p.name


def test_a_database_built_with_extra_columns_still_works(tmp_path):
    """Databases built before the trade columns were cut down are kept, not rebuilt."""
    old = tmp_path / "old.db"
    generate.write_sqlite(generate.generate(n_trades=40), old)
    with closing(sqlite3.connect(old)) as conn:
        conn.execute("ALTER TABLE trades ADD COLUMN old_column TEXT DEFAULT 'x'")
        conn.commit()
    book = ClientBook(Store(old))
    client = book.client("C001")
    assert book.trades(client) and all(t["old_column"] == "x" for t in book.trades(client))
    assert insights.trade_list(book.trades(client), generate.AS_OF)["matching_deals"] > 0
    saved = book.add_interaction({"client_id": "C001", "question": "q", "asked_at": "2026-11-05T09:00:00"})
    assert any(i["interaction_id"] == saved["interaction_id"] for i in book.interactions("C001"))


def test_generation_is_reproducible():
    a, b = generate.generate(seed=1, n_trades=50), generate.generate(seed=1, n_trades=50)
    assert a.trades == b.trades and a.clients == b.clients and a.interactions == b.interactions
    assert generate.generate(seed=2, n_trades=50).trades != a.trades


def test_book_is_internally_consistent():
    book = generate.generate()
    cifs = {c["sibs_cif"] for c in book.clients}
    client_ids = {c["client_id"] for c in book.clients}
    assert len(cifs) == len(book.clients)
    assert all(t["sibs_cif"] in cifs for t in book.trades)
    assert all(p["client_id"] in client_ids for p in book.contacts)
    assert all(i["client_id"] in client_ids for i in book.interactions)
    assert len({t["trn_internal"] for t in book.trades}) == len(book.trades)
    for t in book.trades:
        assert set(t) == set(schema.TRADE_FIELDS)
        assert t["trn_date"] <= generate.AS_OF.isoformat() <= "2027-12-31"
        assert t["expiry_date"] >= t["trn_date"]
        if t["status"] == "DEAD":
            assert t["expiry_date"] < generate.AS_OF.isoformat()
        if t["status"] == "LIVE":
            assert t["expiry_date"] >= generate.AS_OF.isoformat()
        anchor = generate.PAIRS[t["ccy1"] + t["ccy2"]][0]
        assert abs(t["strike_rate"] / anchor - 1) < 0.2
    swap_legs = [t for t in book.trades if t["trn_type"] == "SWLEG"]
    assert swap_legs and all(t["package_ref"] for t in swap_legs)


def test_ambiguous_contacts_exist_for_identification_tests():
    book = generate.generate()
    jimmys = [p for p in book.contacts if p["first_name"] == "Jimmy"]
    assert len({p["client_id"] for p in jimmys}) >= 2
    names = [c["counterpart_name"] for c in book.clients]
    assert sum(n.startswith("Meridian Food") for n in names) == 2


def test_writers_round_trip(tmp_path):
    book = generate.generate(n_trades=40)
    db = generate.write_sqlite(book, tmp_path / "c.db")
    generate.write_csvs(book, tmp_path / "csv")
    conn = sqlite3.connect(db)
    assert conn.execute("select count(*) from trades").fetchone()[0] == len(book.trades)
    assert conn.execute("select count(*) from contacts").fetchone()[0] == len(book.contacts)
    assert len(conn.execute("select * from trades limit 1").description) == len(schema.TRADE_FIELDS)
    with (tmp_path / "csv" / "trades.csv").open(encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows[0] == schema.TRADE_HEADERS
    assert len(rows) - 1 == len(book.trades)
