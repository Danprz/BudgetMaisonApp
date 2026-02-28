PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS persons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expense_date TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
    currency TEXT NOT NULL DEFAULT 'EUR',
    category TEXT NOT NULL,
    expense_type TEXT NOT NULL CHECK (expense_type IN ('shared', 'individual')),
    paid_by_person_id INTEGER NOT NULL REFERENCES persons(id),
    assigned_person_id INTEGER REFERENCES persons(id),
    split_method TEXT NOT NULL CHECK (split_method IN ('equal', 'custom_percent', 'custom_fixed', 'none')),
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS expense_shares (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expense_id INTEGER NOT NULL REFERENCES expenses(id) ON DELETE CASCADE,
    person_id INTEGER NOT NULL REFERENCES persons(id),
    share_bps INTEGER,
    fixed_cents INTEGER,
    UNIQUE(expense_id, person_id),
    CHECK (
        (share_bps IS NOT NULL AND fixed_cents IS NULL)
        OR
        (share_bps IS NULL AND fixed_cents IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS pockets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('crypto', 'stocks', 'emergency', 'real_estate', 'cash')),
    owner_type TEXT NOT NULL CHECK (owner_type IN ('household', 'person')),
    owner_person_id INTEGER REFERENCES persons(id),
    currency TEXT NOT NULL DEFAULT 'EUR',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (
        (owner_type = 'household' AND owner_person_id IS NULL)
        OR
        (owner_type = 'person' AND owner_person_id IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS wealth_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pocket_id INTEGER NOT NULL REFERENCES pockets(id) ON DELETE CASCADE,
    entry_date TEXT NOT NULL,
    entry_kind TEXT NOT NULL CHECK (entry_kind IN ('snapshot', 'transaction')),
    amount_cents INTEGER NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Estructura preparada para pasivos (fase futura del MVP).
CREATE TABLE IF NOT EXISTS liabilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    owner_type TEXT NOT NULL CHECK (owner_type IN ('household', 'person')),
    owner_person_id INTEGER REFERENCES persons(id),
    balance_cents INTEGER NOT NULL DEFAULT 0,
    currency TEXT NOT NULL DEFAULT 'EUR',
    as_of_date TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (
        (owner_type = 'household' AND owner_person_id IS NULL)
        OR
        (owner_type = 'person' AND owner_person_id IS NOT NULL)
    )
);

CREATE INDEX IF NOT EXISTS idx_expenses_month ON expenses(expense_date);
CREATE INDEX IF NOT EXISTS idx_expenses_type ON expenses(expense_type);
CREATE INDEX IF NOT EXISTS idx_expenses_paid_by ON expenses(paid_by_person_id);
CREATE INDEX IF NOT EXISTS idx_expenses_assigned ON expenses(assigned_person_id);
CREATE INDEX IF NOT EXISTS idx_expense_shares_expense ON expense_shares(expense_id);
CREATE INDEX IF NOT EXISTS idx_pockets_owner ON pockets(owner_type, owner_person_id);
CREATE INDEX IF NOT EXISTS idx_wealth_entries_pocket_date ON wealth_entries(pocket_id, entry_date);
CREATE INDEX IF NOT EXISTS idx_liabilities_owner_date ON liabilities(owner_type, owner_person_id, as_of_date);
