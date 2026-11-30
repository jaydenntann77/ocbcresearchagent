"""Data model for the synthetic client book (dummy data only - no real clients).

Four tables:

* ``clients``      one row per counterpart (company / individual), keyed by ``client_id``
* ``contacts``     people at each client; users ask by person ("Jimmy from Company A"),
                   trades are booked to the company, so this table bridges the two
* ``trades``       one row per deal (FX swaps: one row per leg), with only the 20 trade columns
                   the app uses, plus the counterpart name to keep the files readable. The CSVs
                   use the headers below; SQLite uses the snake_case names
* ``interactions`` logged client queries - the "longer-term benefit" query database
"""
from __future__ import annotations

# (CSV header, SQLite column, SQLite type), in file order. A database built before this list was shortened has
# extra columns, which the app ignores.
TRADE_COLUMNS: list[tuple[str, str, str]] = [
    ("Package reference", "package_ref", "TEXT"),
    ("Trn# (Internal)", "trn_internal", "TEXT PRIMARY KEY"),
    ("Counterpart name", "counterpart_name", "TEXT"),
    ("Trn.Date", "trn_date", "TEXT"),
    ("Date: Period calc. end", "period_end", "TEXT"),
    ("Instrument displayed label", "instrument_label", "TEXT"),
    ("DCR Opt Instrument", "dcr_opt_instrument", "TEXT"),
    ("CCY 1", "ccy1", "TEXT"),
    ("Notional Amount 1", "notional1", "REAL"),
    ("CCY 2", "ccy2", "TEXT"),
    ("Notional Amount 2", "notional2", "REAL"),
    ("Strike / Rate", "strike_rate", "REAL"),
    ("Notional amt (SGD)", "notional_sgd", "REAL"),
    ("Strategy", "strategy", "TEXT"),
    ("Trn.Fmly", "trn_family", "TEXT"),
    ("Trn.Group", "trn_group", "TEXT"),
    ("Trn.Type", "trn_type", "TEXT"),
    ("Status (LIVE/MKT_OP/DEAD)", "status", "TEXT"),
    ("Expiry Date", "expiry_date", "TEXT"),
    ("BUY/SELL", "buy_sell", "TEXT"),
    ("SIBS CIF", "sibs_cif", "TEXT"),
]

TRADE_HEADERS = [h for h, _, _ in TRADE_COLUMNS]
TRADE_FIELDS = [f for _, f, _ in TRADE_COLUMNS]

CLIENT_COLUMNS = [
    ("client_id", "TEXT PRIMARY KEY"),
    ("sibs_cif", "TEXT UNIQUE"),
    ("counterpart_name", "TEXT"),
    ("counterpart_label", "TEXT"),
    ("aliases", "TEXT"),            # ';'-separated alternative names users might type
    ("cust_seg", "TEXT"),
    ("industry", "TEXT"),
    ("country", "TEXT"),
    ("profile", "TEXT"),            # e.g. exporter / importer / investor
    ("hedging_notes", "TEXT"),
    ("preferred_pairs", "TEXT"),    # ';'-separated, e.g. USDSGD;EURUSD
    ("cust_rm", "TEXT"),
    ("customer_rm_code", "TEXT"),
    ("rm_team_l1", "TEXT"), ("rm_team_l2", "TEXT"), ("rm_team_l3", "TEXT"),
    ("rm_team_l4", "TEXT"), ("rm_team_l5", "TEXT"),
]

CONTACT_COLUMNS = [
    ("contact_id", "TEXT PRIMARY KEY"),
    ("client_id", "TEXT REFERENCES clients(client_id)"),
    ("first_name", "TEXT"),
    ("last_name", "TEXT"),
    ("title", "TEXT"),
    ("email", "TEXT"),
    ("is_primary", "INTEGER"),
]

INTERACTION_COLUMNS = [
    ("interaction_id", "TEXT PRIMARY KEY"),
    ("client_id", "TEXT REFERENCES clients(client_id)"),
    ("contact_id", "TEXT REFERENCES contacts(contact_id)"),
    ("asked_at", "TEXT"),           # ISO datetime, SGT
    ("logged_by", "TEXT"),          # salesperson / RM who logged it
    ("question", "TEXT"),
    ("instruments", "TEXT"),        # ';'-separated instrument keys, e.g. USDSGD
    ("topic", "TEXT"),              # forecast / rates / commodities / macro
    ("answer_summary", "TEXT"),
    ("conversation_id", "TEXT"),    # link to orchestrator conversation (null for seeded rows)
]


def ddl() -> str:
    def table(name, cols):
        return f"CREATE TABLE IF NOT EXISTS {name} (" + ", ".join(f"{c} {t}" for c, t in cols) + ");"
    return "\n".join([
        table("clients", CLIENT_COLUMNS),
        table("contacts", CONTACT_COLUMNS),
        table("trades", [(f, t) for _, f, t in TRADE_COLUMNS]),
        table("interactions", INTERACTION_COLUMNS),
        "CREATE INDEX IF NOT EXISTS ix_trades_cif ON trades(sibs_cif);",
        "CREATE INDEX IF NOT EXISTS ix_contacts_client ON contacts(client_id);",
        "CREATE INDEX IF NOT EXISTS ix_interactions_client ON interactions(client_id);",
    ])
