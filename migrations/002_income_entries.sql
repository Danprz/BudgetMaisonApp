PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS income_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    income_date TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
    currency TEXT NOT NULL DEFAULT 'EUR',
    category TEXT NOT NULL,
    received_by_person_id INTEGER NOT NULL REFERENCES persons(id),
    source TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_income_entries_date ON income_entries(income_date);
CREATE INDEX IF NOT EXISTS idx_income_entries_person ON income_entries(received_by_person_id);
CREATE INDEX IF NOT EXISTS idx_income_entries_category ON income_entries(category);
