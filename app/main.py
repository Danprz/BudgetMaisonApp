from __future__ import annotations

import argparse

from app.server import AppServer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="BudgetMaison local server")
    parser.add_argument("--host", default="127.0.0.1", help="Host local")
    parser.add_argument("--port", default=8000, type=int, help="Puerto")
    parser.add_argument("--db", default="data/budget_maison.db", help="Ruta DB SQLite")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    server = AppServer((args.host, args.port), db_path=args.db)
    print(f"BudgetMaison running on http://{args.host}:{args.port}")
    print(f"Using SQLite database at: {server.db_path}")
    server.serve_forever()


if __name__ == "__main__":
    main()
