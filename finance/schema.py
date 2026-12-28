"""Database schema. History tables are append-only: triggers refuse any change or removal."""

SCHEMA_VERSION = 3

# Copy order for backup and restore: parents before children. The number is the version that added each table.
TABLES = {
    "account": 1, "category": 1, "budget": 1, "entry_version": 1, "journal": 1, "posting": 1,
    "plan_version": 2, "skip_version": 2, "goal_version": 2,
    "change": 3,
}


def _append_only(*tables: str) -> str:
    return "".join(
        f"""
CREATE TRIGGER {table}_no_{action.lower()} BEFORE {action} ON {table}
BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
"""  # nosec B608
        for table in tables
        for action in ("UPDATE", "DELETE")
    )


RECORDS = """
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
""" + _append_only("entry_version", "journal", "posting")

# Plans and goals never touch a balance. Like entries, they have made-up text IDs and every change adds a
# version, so copies on two devices can be merged later. Anything that can be worked out is not stored:
# the next due date, whether a payment was recorded, and how far a goal has come.
PLANS = """
CREATE TABLE plan_version (
    plan_id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK (version > 0),
    deleted INTEGER NOT NULL DEFAULT 0 CHECK (deleted IN (0, 1)),
    recorded_at TEXT NOT NULL,
    name TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('income', 'expense', 'transfer')),
    amount_sen INTEGER NOT NULL CHECK (amount_sen > 0),
    account_id INTEGER NOT NULL REFERENCES account (id),
    to_account_id INTEGER REFERENCES account (id),
    category_id INTEGER REFERENCES category (id),
    fee_sen INTEGER NOT NULL DEFAULT 0 CHECK (fee_sen >= 0 AND fee_sen <= amount_sen),
    unit TEXT NOT NULL CHECK (unit IN ('once', 'week', 'month', 'year')),
    step INTEGER NOT NULL DEFAULT 1 CHECK (step BETWEEN 1 AND 12),
    first TEXT NOT NULL CHECK (first GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]'),
    last TEXT CHECK (last >= first),
    PRIMARY KEY (plan_id, version),
    CHECK ((kind = 'transfer') = (to_account_id IS NOT NULL))
);

-- A due date the person chose to skip. "Deleted" means it was brought back.
CREATE TABLE skip_version (
    plan_id TEXT NOT NULL,
    due TEXT NOT NULL CHECK (due GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]'),
    version INTEGER NOT NULL CHECK (version > 0),
    deleted INTEGER NOT NULL DEFAULT 0 CHECK (deleted IN (0, 1)),
    recorded_at TEXT NOT NULL,
    PRIMARY KEY (plan_id, due, version)
);

CREATE TABLE goal_version (
    goal_id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK (version > 0),
    deleted INTEGER NOT NULL DEFAULT 0 CHECK (deleted IN (0, 1)),
    recorded_at TEXT NOT NULL,
    name TEXT NOT NULL,
    target_sen INTEGER NOT NULL CHECK (target_sen > 0),
    account_id INTEGER NOT NULL REFERENCES account (id),
    by_date TEXT,
    finished_on TEXT,
    PRIMARY KEY (goal_id, version)
);

CREATE VIEW current_plan AS
SELECT v.* FROM plan_version v
WHERE v.deleted = 0
  AND v.version = (SELECT MAX(m.version) FROM plan_version m WHERE m.plan_id = v.plan_id);

CREATE VIEW current_skip AS
SELECT v.* FROM skip_version v
WHERE v.deleted = 0
  AND v.version = (SELECT MAX(m.version) FROM skip_version m WHERE m.plan_id = v.plan_id AND m.due = v.due);

CREATE VIEW current_goal AS
SELECT v.*, (SELECT m.recorded_at FROM goal_version m WHERE m.goal_id = v.goal_id AND m.version = 1) AS created_at
FROM goal_version v
WHERE v.deleted = 0
  AND v.version = (SELECT MAX(m.version) FROM goal_version m WHERE m.goal_id = v.goal_id);
""" + _append_only("plan_version", "skip_version", "goal_version")

# Every change to an item, from every device, exactly as it is sent between them. See changes.py.
CHANGES = """
ALTER TABLE account ADD COLUMN uid TEXT;
CREATE UNIQUE INDEX account_uid ON account (uid);
ALTER TABLE category ADD COLUMN uid TEXT;
CREATE UNIQUE INDEX category_uid ON category (uid);

CREATE TABLE change (
    device TEXT NOT NULL,
    seq INTEGER NOT NULL CHECK (seq > 0),
    kind TEXT NOT NULL,
    item TEXT NOT NULL,
    deleted INTEGER NOT NULL CHECK (deleted IN (0, 1)),
    recorded_at TEXT NOT NULL,
    seen TEXT NOT NULL,
    data TEXT NOT NULL,
    PRIMARY KEY (device, seq)
);
CREATE INDEX change_item ON change (kind, item);

-- Facts about this copy only. Never backed up or sent.
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
""" + _append_only("change")

SCHEMA = RECORDS + PLANS + CHANGES
UPGRADES = {1: PLANS, 2: CHANGES}  # what to add to records of each older version

DEFAULT_CATEGORIES = {
    "expense": (
        "Food", "Groceries", "Transport", "Housing", "Utilities", "Health", "Education", "Insurance",
        "Family", "Shopping", "Leisure", "Loan interest", "Fees", "Other",
    ),
    "income": ("Salary", "Business", "Interest and dividends", "Gifts", "Other"),
}
