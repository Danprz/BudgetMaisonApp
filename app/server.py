from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app.db import get_connection, resolve_db_path
from app.runtime import resource_path
from app.services import (
    DEFAULT_EXPENSE_CATEGORIES,
    DEFAULT_INCOME_CATEGORIES,
    POCKET_CATEGORIES,
    ValidationError,
    build_dashboard,
    create_expense_category,
    create_income_entry,
    create_expense,
    create_pocket,
    create_wealth_entry,
    delete_expense_category,
    delete_income_entry,
    delete_expense,
    delete_pocket,
    delete_wealth_entry,
    list_categories,
    list_expense_categories,
    list_income_categories,
    list_income_entries,
    list_expenses,
    list_persons,
    list_pockets,
    list_wealth_entries,
    update_expense_category,
    update_income_entry,
    update_expense,
    update_pocket,
    update_wealth_entry,
    validate_api_month,
)

STATIC_DIR = resource_path("app/static")


class AppServer(ThreadingHTTPServer):
    def __init__(self, server_address: tuple[str, int], db_path: str | Path):
        super().__init__(server_address, BudgetMaisonHandler)
        self.db_path = resolve_db_path(db_path)


class BudgetMaisonHandler(BaseHTTPRequestHandler):
    server: AppServer

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        if path.startswith("/api/"):
            self._handle_api_get(path, query)
            return
        self._serve_frontend(path)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/"):
            self._json_response(HTTPStatus.NOT_FOUND, {"error": "Introuvable"})
            return
        self._handle_api_post(parsed.path)

    def do_PUT(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/"):
            self._json_response(HTTPStatus.NOT_FOUND, {"error": "Introuvable"})
            return
        self._handle_api_put(parsed.path)

    def do_DELETE(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if not parsed.path.startswith("/api/"):
            self._json_response(HTTPStatus.NOT_FOUND, {"error": "Introuvable"})
            return
        self._handle_api_delete(parsed.path)

    def _handle_api_get(self, path: str, query: dict[str, list[str]]) -> None:
        try:
            with get_connection(self.server.db_path) as conn:
                if path == "/api/health":
                    self._json_response(HTTPStatus.OK, {"ok": True})
                    return

                if path == "/api/persons":
                    self._json_response(HTTPStatus.OK, {"items": list_persons(conn)})
                    return

                if path == "/api/meta":
                    self._json_response(
                        HTTPStatus.OK,
                        {
                            "persons": list_persons(conn),
                            "expense_categories": list_categories(conn),
                            "default_expense_categories": DEFAULT_EXPENSE_CATEGORIES,
                            "income_categories": list_income_categories(conn),
                            "default_income_categories": DEFAULT_INCOME_CATEGORIES,
                            "pocket_categories": POCKET_CATEGORIES,
                        },
                    )
                    return

                if path == "/api/dashboard":
                    month = validate_api_month(_query_get(query, "month"))
                    view = _query_get(query, "view") or "household"
                    person_id = _query_int(query, "person_id")
                    payload = build_dashboard(conn, month=month, view=view, person_id=person_id)
                    self._json_response(HTTPStatus.OK, payload)
                    return

                if path == "/api/expenses":
                    filters = {
                        "month": _query_get(query, "month"),
                        "category": _query_get(query, "category"),
                        "expense_type": _query_get(query, "expense_type"),
                        "paid_by_person_id": _query_get(query, "paid_by_person_id"),
                    }
                    self._json_response(HTTPStatus.OK, {"items": list_expenses(conn, filters)})
                    return

                if path == "/api/expense-categories":
                    self._json_response(
                        HTTPStatus.OK,
                        {"items": list_expense_categories(conn)},
                    )
                    return

                if path == "/api/incomes":
                    filters = {
                        "month": _query_get(query, "month"),
                        "category": _query_get(query, "category"),
                        "received_by_person_id": _query_get(query, "received_by_person_id"),
                    }
                    self._json_response(HTTPStatus.OK, {"items": list_income_entries(conn, filters)})
                    return

                if path == "/api/pockets":
                    filters = {
                        "owner_type": _query_get(query, "owner_type"),
                        "person_id": _query_get(query, "person_id"),
                        "category": _query_get(query, "category"),
                    }
                    self._json_response(HTTPStatus.OK, {"items": list_pockets(conn, filters)})
                    return

                if path == "/api/wealth-entries":
                    filters = {
                        "pocket_id": _query_get(query, "pocket_id"),
                        "month": _query_get(query, "month"),
                    }
                    self._json_response(HTTPStatus.OK, {"items": list_wealth_entries(conn, filters)})
                    return

                self._json_response(HTTPStatus.NOT_FOUND, {"error": "Introuvable"})
        except ValidationError as exc:
            self._json_response(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:  # pragma: no cover
            self._json_response(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    def _handle_api_post(self, path: str) -> None:
        try:
            payload = self._read_json_body()
            with get_connection(self.server.db_path) as conn:
                if path == "/api/expenses":
                    created = create_expense(conn, payload)
                    self._json_response(HTTPStatus.CREATED, created)
                    return

                if path == "/api/expense-categories":
                    created = create_expense_category(conn, payload)
                    self._json_response(HTTPStatus.CREATED, created)
                    return

                if path == "/api/incomes":
                    created = create_income_entry(conn, payload)
                    self._json_response(HTTPStatus.CREATED, created)
                    return

                if path == "/api/pockets":
                    created = create_pocket(conn, payload)
                    self._json_response(HTTPStatus.CREATED, created)
                    return

                if path == "/api/wealth-entries":
                    created = create_wealth_entry(conn, payload)
                    self._json_response(HTTPStatus.CREATED, created)
                    return

                self._json_response(HTTPStatus.NOT_FOUND, {"error": "Introuvable"})
        except ValidationError as exc:
            self._json_response(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:  # pragma: no cover
            self._json_response(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    def _handle_api_put(self, path: str) -> None:
        try:
            payload = self._read_json_body()
            with get_connection(self.server.db_path) as conn:
                if path.startswith("/api/expenses/"):
                    expense_id = _last_path_int(path)
                    updated = update_expense(conn, expense_id, payload)
                    self._json_response(HTTPStatus.OK, updated)
                    return

                if path.startswith("/api/expense-categories/"):
                    category_id = _last_path_int(path)
                    updated = update_expense_category(conn, category_id, payload)
                    self._json_response(HTTPStatus.OK, updated)
                    return

                if path.startswith("/api/incomes/"):
                    income_id = _last_path_int(path)
                    updated = update_income_entry(conn, income_id, payload)
                    self._json_response(HTTPStatus.OK, updated)
                    return

                if path.startswith("/api/pockets/"):
                    pocket_id = _last_path_int(path)
                    updated = update_pocket(conn, pocket_id, payload)
                    self._json_response(HTTPStatus.OK, updated)
                    return

                if path.startswith("/api/wealth-entries/"):
                    entry_id = _last_path_int(path)
                    updated = update_wealth_entry(conn, entry_id, payload)
                    self._json_response(HTTPStatus.OK, updated)
                    return

                self._json_response(HTTPStatus.NOT_FOUND, {"error": "Introuvable"})
        except ValidationError as exc:
            self._json_response(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:  # pragma: no cover
            self._json_response(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    def _handle_api_delete(self, path: str) -> None:
        try:
            with get_connection(self.server.db_path) as conn:
                if path.startswith("/api/expenses/"):
                    delete_expense(conn, _last_path_int(path))
                    self._json_response(HTTPStatus.OK, {"ok": True})
                    return

                if path.startswith("/api/expense-categories/"):
                    delete_expense_category(conn, _last_path_int(path))
                    self._json_response(HTTPStatus.OK, {"ok": True})
                    return

                if path.startswith("/api/incomes/"):
                    delete_income_entry(conn, _last_path_int(path))
                    self._json_response(HTTPStatus.OK, {"ok": True})
                    return

                if path.startswith("/api/pockets/"):
                    delete_pocket(conn, _last_path_int(path))
                    self._json_response(HTTPStatus.OK, {"ok": True})
                    return

                if path.startswith("/api/wealth-entries/"):
                    delete_wealth_entry(conn, _last_path_int(path))
                    self._json_response(HTTPStatus.OK, {"ok": True})
                    return

                self._json_response(HTTPStatus.NOT_FOUND, {"error": "Introuvable"})
        except ValidationError as exc:
            self._json_response(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:  # pragma: no cover
            self._json_response(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    def _serve_frontend(self, path: str) -> None:
        if path == "/" or path == "":
            self._serve_file(STATIC_DIR / "index.html")
            return

        if path.startswith("/static/"):
            target = STATIC_DIR / path.replace("/static/", "", 1)
            self._serve_file(target)
            return

        # SPA fallback para rutas frontend.
        self._serve_file(STATIC_DIR / "index.html")

    def _serve_file(self, file_path: Path) -> None:
        if not file_path.exists() or not file_path.is_file():
            self._json_response(HTTPStatus.NOT_FOUND, {"error": "Introuvable"})
            return
        mime_type, _ = mimetypes.guess_type(str(file_path))
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime_type or "application/octet-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(file_path.read_bytes())

    def _read_json_body(self) -> dict:
        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length) if content_length > 0 else b"{}"
        try:
            parsed = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise ValidationError("JSON invalide") from exc
        if not isinstance(parsed, dict):
            raise ValidationError("le body JSON doit etre un objet")
        return parsed

    def _json_response(self, status_code: HTTPStatus, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def _last_path_int(path: str) -> int:
    try:
        return int(path.rstrip("/").split("/")[-1])
    except Exception as exc:
        raise ValidationError("id invalide dans l'URL") from exc


def _query_get(query: dict[str, list[str]], key: str) -> str | None:
    values = query.get(key, [])
    if not values:
        return None
    return values[0]


def _query_int(query: dict[str, list[str]], key: str) -> int | None:
    value = _query_get(query, key)
    if value is None or value == "":
        return None
    try:
        return int(value)
    except Exception as exc:
        raise ValidationError(f"{key} doit etre un entier") from exc
