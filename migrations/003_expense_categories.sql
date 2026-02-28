PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS expense_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT OR IGNORE INTO expense_categories (name) VALUES
    ('comida'),
    ('transporte'),
    ('ocio'),
    ('casa'),
    ('salud'),
    ('educacion'),
    ('viajes'),
    ('seguros'),
    ('otros');

INSERT OR IGNORE INTO expense_categories (name)
SELECT DISTINCT LOWER(TRIM(category))
FROM expenses
WHERE TRIM(category) <> '';

CREATE INDEX IF NOT EXISTS idx_expense_categories_name ON expense_categories(name);
