from __future__ import annotations

import shutil
import socket
import threading
import time
import webbrowser
from pathlib import Path
from tkinter import Button, Label, Tk, messagebox

from app.db import migrate
from app.runtime import default_user_data_dir, resource_path
from app.server import AppServer


HOST = "127.0.0.1"
DEFAULT_PORT = 8000


def find_available_port(host: str = HOST, preferred_port: int = DEFAULT_PORT) -> int:
    for port in range(preferred_port, preferred_port + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            if sock.connect_ex((host, port)) != 0:
                return port
    raise RuntimeError("Aucun port local disponible entre 8000 et 8019")


def ensure_user_database() -> Path:
    user_dir = default_user_data_dir("BudgetMaison")
    user_dir.mkdir(parents=True, exist_ok=True)
    user_db = user_dir / "budget_maison.db"
    template_db = resource_path("data/budget_maison.db")

    if not user_db.exists() and template_db.exists():
        shutil.copy2(template_db, user_db)

    migrate(user_db)
    return user_db


def wait_until_server_ready(url: str, timeout_seconds: float = 10.0) -> bool:
    import urllib.request

    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/api/health", timeout=1.0) as response:
                if response.status == 200:
                    return True
        except Exception:
            time.sleep(0.2)
    return False


def main() -> None:
    try:
        db_path = ensure_user_database()
        port = find_available_port()
        server = AppServer((HOST, port), db_path=db_path)
        app_url = f"http://{HOST}:{port}"
    except Exception as exc:  # pragma: no cover
        root = Tk()
        root.withdraw()
        messagebox.showerror("BudgetMaison", f"Impossible de lancer BudgetMaison:\n\n{exc}")
        root.destroy()
        raise

    server_thread = threading.Thread(target=server.serve_forever, name="budgetmaison-server", daemon=True)
    server_thread.start()

    if not wait_until_server_ready(app_url):
        server.shutdown()
        server.server_close()
        root = Tk()
        root.withdraw()
        messagebox.showerror("BudgetMaison", "Le serveur local n'a pas démarré correctement.")
        root.destroy()
        return

    webbrowser.open(app_url)

    root = Tk()
    root.title("BudgetMaison")
    root.geometry("380x150")
    root.resizable(False, False)

    Label(
        root,
        text="BudgetMaison est en cours d'exécution.",
        font=("Segoe UI", 12, "bold"),
        pady=16,
    ).pack()
    Label(
        root,
        text=f"Base locale:\n{db_path}",
        justify="center",
        wraplength=340,
    ).pack()

    def open_browser() -> None:
        webbrowser.open(app_url)

    def shutdown_app() -> None:
        try:
            server.shutdown()
            server.server_close()
        finally:
            root.destroy()

    Button(root, text="Ouvrir BudgetMaison", command=open_browser, width=22).pack(pady=(14, 6))
    Button(root, text="Quitter", command=shutdown_app, width=22).pack()
    root.protocol("WM_DELETE_WINDOW", shutdown_app)
    root.mainloop()


if __name__ == "__main__":
    main()
