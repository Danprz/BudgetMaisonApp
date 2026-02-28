from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db import migrate, resolve_db_path


def main() -> None:
    db_path = resolve_db_path("data/budget_maison.db")
    applied = migrate(db_path)
    if applied:
        print("Applied migrations:")
        for filename in applied:
            print(f"- {filename}")
    else:
        print("No new migrations to apply.")
    print(f"Database ready at: {db_path}")


if __name__ == "__main__":
    main()
