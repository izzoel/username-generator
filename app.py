"""Minimal web UI server for the English animal username generator."""

from __future__ import annotations

import argparse
import json
import sqlite3
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from generator import generate_usernames

ROOT_DIR = Path(__file__).resolve().parent
INDEX_HTML = ROOT_DIR / "index.html"
DB_PATH = ROOT_DIR / "stats.db"
DB_LOCK = threading.Lock()


def _init_db() -> None:
    """Initialize SQLite stats table if it does not exist."""
    with DB_LOCK:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS stats (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    total_generated INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                "INSERT OR IGNORE INTO stats (id, total_generated) VALUES (1, 0)"
            )
            conn.commit()


def get_generate_count() -> int:
    """Return the current total number of generated usernames without incrementing."""
    with DB_LOCK:
        with sqlite3.connect(DB_PATH) as conn:
            row = conn.execute(
                "SELECT total_generated FROM stats WHERE id = 1"
            ).fetchone()
            return int(row[0]) if row else 0


def increment_generate_count() -> int:
    """Atomically increment and return the total number of generated usernames."""
    with DB_LOCK:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "UPDATE stats SET total_generated = total_generated + 1 WHERE id = 1"
            )
            row = conn.execute(
                "SELECT total_generated FROM stats WHERE id = 1"
            ).fetchone()
            conn.commit()
            return int(row[0]) if row else 0


class UsernameHandler(BaseHTTPRequestHandler):
    """Serve the web UI and JSON generation endpoint."""

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._serve_html()
            return
        if parsed.path == "/api/generate":
            self._serve_generate()
            return
        if parsed.path == "/api/stats":
            self._serve_stats()
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def _serve_html(self) -> None:
        content = INDEX_HTML.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _serve_generate(self) -> None:
        try:
            usernames = generate_usernames()
            total_generated = increment_generate_count()
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return

        self._send_json(
            HTTPStatus.OK,
            {"usernames": usernames, "total_generated": total_generated},
        )

    def _serve_stats(self) -> None:
        self._send_json(
            HTTPStatus.OK,
            {"total_generated": get_generate_count()},
        )

    def _send_json(self, status: HTTPStatus, payload: dict[str, object]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        """Suppress noisy default HTTP access logs."""
        return


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the username generator Web UI.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000)")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    _init_db()
    server = ThreadingHTTPServer((args.host, args.port), UsernameHandler)
    print(f"Web UI running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
