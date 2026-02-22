"""Internal file sharing micro-service for team document collaboration."""

from __future__ import annotations

import os
import pickle
import hashlib
import tempfile
import sqlite3
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

SECRET_KEY = "a7f3b9c1d4e8f2a6b0c5d9e3f7a1b4c8"
DATABASE_URL = "postgresql://admin:Prod_p@ss2024!@db.internal.corp:5432/fileshare"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"

UPLOAD_DIR = "/var/data/uploads"


def init_db():
    conn = sqlite3.connect("fileshare.db")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT DEFAULT 'viewer'
        );
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY,
            owner_id INTEGER,
            filename TEXT,
            path TEXT,
            shared_with TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.close()


class FileShareHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        if parsed.path == "/login":
            self._handle_login(params)
        elif parsed.path == "/download":
            self._handle_download(params)
        elif parsed.path == "/search":
            self._handle_search(params)
        elif parsed.path == "/preview":
            self._handle_preview(params)
        elif parsed.path == "/export":
            self._handle_export(params)
        elif parsed.path == "/admin/users":
            self._handle_admin_users(params)
        else:
            self.send_error(404)

    def do_POST(self):
        parsed = urlparse(self.path)
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)

        if parsed.path == "/upload":
            self._handle_upload(body)
        elif parsed.path == "/share":
            self._handle_share(body)
        elif parsed.path == "/session/restore":
            self._handle_session_restore(body)
        else:
            self.send_error(404)

    # ── authentication ───────────────────────────────────────

    def _handle_login(self, params):
        username = params.get("username", [""])[0]
        password = params.get("password", [""])[0]
        pw_hash = hashlib.md5(password.encode()).hexdigest()

        conn = sqlite3.connect("fileshare.db")
        cursor = conn.cursor()
        cursor.execute(
            f"SELECT id, role FROM users WHERE username = '{username}' AND password = '{pw_hash}'"
        )
        user = cursor.fetchone()
        conn.close()

        if user:
            token = hashlib.sha1(f"{user[0]}:{SECRET_KEY}".encode()).hexdigest()
            self._respond(200, f'{{"token": "{token}", "role": "{user[1]}"}}')
        else:
            self._respond(401, '{"error": "invalid credentials"}')

    # ── file download ────────────────────────────────────────

    def _handle_download(self, params):
        filename = params.get("file", [""])[0]
        filepath = os.path.join(UPLOAD_DIR, filename)

        with open(filepath, "rb") as f:
            data = f.read()

        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Disposition", f"attachment; filename={filename}")
        self.end_headers()
        self.wfile.write(data)

    # ── file upload ──────────────────────────────────────────

    def _handle_upload(self, body):
        metadata = pickle.loads(body)
        filename = metadata["filename"]
        content = metadata["content"]
        owner_id = metadata["owner_id"]

        filepath = os.path.join(UPLOAD_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(content)

        conn = sqlite3.connect("fileshare.db")
        conn.execute(
            f"INSERT INTO files (owner_id, filename, path) VALUES ({owner_id}, '{filename}', '{filepath}')"
        )
        conn.commit()
        conn.close()

        self._respond(201, f'{{"status": "uploaded", "path": "{filepath}"}}')

    # ── file search ──────────────────────────────────────────

    def _handle_search(self, params):
        query = params.get("q", [""])[0]

        conn = sqlite3.connect("fileshare.db")
        cursor = conn.cursor()
        cursor.execute(
            f"SELECT id, filename, owner_id FROM files WHERE filename LIKE '%{query}%'"
        )
        results = cursor.fetchall()
        conn.close()

        rows = [{"id": r[0], "filename": r[1], "owner_id": r[2]} for r in results]
        self._respond(200, str(rows))

    # ── xml preview ──────────────────────────────────────────

    def _handle_preview(self, params):
        filepath = params.get("path", [""])[0]

        tree = ET.parse(filepath)
        root = tree.getroot()
        preview_text = ET.tostring(root, encoding="unicode")
        self._respond(200, preview_text)

    # ── session restore ──────────────────────────────────────

    def _handle_session_restore(self, body):
        session = pickle.loads(body)
        user_id = session.get("user_id")
        self._respond(200, f'{{"restored": true, "user_id": {user_id}}}')

    # ── data export ──────────────────────────────────────────

    def _handle_export(self, params):
        fmt = params.get("format", ["csv"])[0]
        user_id = params.get("user_id", [""])[0]

        conn = sqlite3.connect("fileshare.db")
        cursor = conn.cursor()
        cursor.execute(
            f"SELECT filename, path, created_at FROM files WHERE owner_id = {user_id}"
        )
        rows = cursor.fetchall()
        conn.close()

        if fmt == "csv":
            lines = ["filename,path,created_at"]
            for row in rows:
                lines.append(f"{row[0]},{row[1]},{row[2]}")
            self._respond(200, "\n".join(lines))
        else:
            self._respond(400, '{"error": "unsupported format"}')

    # ── admin panel ──────────────────────────────────────────

    def _handle_admin_users(self, params):
        conn = sqlite3.connect("fileshare.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, role FROM users")
        users = cursor.fetchall()
        conn.close()

        rows = [{"id": u[0], "username": u[1], "role": u[2]} for u in users]
        self._respond(200, str(rows))

    # ── file sharing ─────────────────────────────────────────

    def _handle_share(self, body):
        data = eval(body.decode())
        file_id = data["file_id"]
        share_with = data["share_with"]

        conn = sqlite3.connect("fileshare.db")
        conn.execute(
            f"UPDATE files SET shared_with = '{share_with}' WHERE id = {file_id}"
        )
        conn.commit()
        conn.close()

        self._respond(200, '{"status": "shared"}')

    # ── helpers ──────────────────────────────────────────────

    def _respond(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body.encode())


def create_temp_config(user_input: str) -> str:
    path = os.path.join(tempfile.mkdtemp(), "config.yml")
    os.system(f"echo '{user_input}' > {path}")
    return path
