"""Database schema. History tables are append-only: triggers refuse any change or removal."""

SCHEMA_VERSION = 1

# Copy order for backup and restore: parents before children.
TABLES = ("account", "category", "budget", "entry_version", "journal", "posting")

SCHEMA = """
CREATE TABLE account (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    type TEXT NOT NULL CHECK (type IN ('cash', 'bank', 'ewallet', 'card', 'loan', 'savings')),
    currency TEXT NOT NULL DEFAULT 'MYR' CHECK (currency = 'MYR'),
    archived INTEGER NOT NULL DEFAULT 0 CHECK (archived IN (0, 1))
);

CREATE TABLE category (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL COLLATE NOCASE,
    kind TEXT NOT NULL CHECK (kind IN ('income', 'expense')),
    archived INTEGER NOT NULL DEFAULT 0 CHECK (archived IN (0, 1)),
    UNIQUE (kind, name)
);

-- A limit applies from its month until a later row replaces it. NULL means no limit.
CREATE TABLE budget (
    category_id INTEGER NOT NULL REFERENCES category (id),
    month TEXT NOT NULL CHECK (month GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]'),
    limit_sen INTEGER CHECK (limit_sen > 0),
    PRIMARY KEY (category_id, month)
);

-- What the person entered. An edit or a deletion adds a version.
CREATE TABLE entry_version (
    entry_id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK (version > 0),
    deleted INTEGER NOT NULL DEFAULT 0 CHECK (deleted IN (0, 1)),
    kind TEXT NOT NULL
        CHECK (kind IN ('income', 'expense', 'transfer', 'refund', 'opening', 'adjustment')),
    date TEXT NOT NULL CHECK (date GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]'),
    amount_sen INTEGER NOT NULL CHECK (amount_sen > 0 OR kind IN ('opening', 'adjustment')),
    currency TEXT NOT NULL DEFAULT 'MYR' CHECK (currency = 'MYR'),
    account_id INTEGER NOT NULL REFERENCES account (id),
    to_account_id INTEGER REFERENCES account (id),
    category_id INTEGER REFERENCES category (id),
    fee_sen INTEGER NOT NULL DEFAULT 0 CHECK (fee_sen >= 0 AND fee_sen <= abs(amount_sen)),
    refund_of TEXT,
    note TEXT NOT NULL DEFAULT '',
    recorded_at TEXT NOT NULL,
    PRIMARY KEY (entry_id, version),
    CHECK ((kind = 'transfer') = (to_account_id IS NOT NULL)),
    CHECK ((kind = 'refund') = (refund_of IS NOT NULL)),
    CHECK (fee_sen = 0 OR kind = 'transfer')
);
CREATE INDEX entry_version_refund ON entry_version (refund_of);

-- Double-entry postings behind each version. A correction reverses the old ones, then posts anew.
CREATE TABLE journal (
    id INTEGER PRIMARY KEY,
    entry_id TEXT NOT NULL,
    version INTEGER NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('post', 'reverse')),
    UNIQUE (entry_id, version, role),
    FOREIGN KEY (entry_id, version) REFERENCES entry_version (entry_id, version)
);

CREATE TABLE posting (
    id INTEGER PRIMARY KEY,
    journal_id INTEGER NOT NULL REFERENCES journal (id),
    account_id INTEGER REFERENCES account (id),
    category_id INTEGER REFERENCES category (id),
    equity TEXT CHECK (equity IN ('opening', 'adjustment')),
    amount_sen INTEGER NOT NULL CHECK (amount_sen <> 0),
    CHECK ((account_id IS NOT NULL) + (category_id IS NOT NULL) + (equity IS NOT NULL) = 1)
);
CREATE INDEX posting_account ON posting (account_id);
CREATE INDEX posting_journal ON posting (journal_id);

CREATE VIEW current_entry AS
SELECT v.* FROM entry_version v
WHERE v.deleted = 0
  AND v.version = (SELECT MAX(m.version) FROM entry_version m WHERE m.entry_id = v.entry_id);
""" + "".join(
    f"""
CREATE TRIGGER {table}_no_{action.lower()} BEFORE {action} ON {table}
BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
"""  # nosec B608
    for table in ("entry_version", "journal", "posting")
    for action in ("UPDATE", "DELETE")
)

DEFAULT_CATEGORIES = {
    "expense": (
        "Food", "Groceries", "Transport", "Housing", "Utilities", "Health", "Education", "Insurance",
        "Family", "Shopping", "Leisure", "Loan interest", "Fees", "Other",
    ),
    "income": ("Salary", "Business", "Interest and dividends", "Gifts", "Other"),
}
