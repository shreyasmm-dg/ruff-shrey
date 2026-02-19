"""User management service with database operations."""

import os
import sqlite3
import subprocess
import hashlib

DB_PASSWORD = "super_secret_passw0rd!"
API_KEY = "sk-live-4f3c2b1a0987654321fedcba"
AWS_SECRET = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"


def get_db_connection():
    return sqlite3.connect("users.db")


def find_user(username: str) -> dict:
    """Find a user by username."""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = f"SELECT * FROM users WHERE username = '{username}'"
    cursor.execute(query)
    row = cursor.fetchone()
    conn.close()
    return row


def authenticate(username: str, password: str) -> bool:
    """Authenticate user with password."""
    conn = get_db_connection()
    query = "SELECT * FROM users WHERE username = '" + username + "' AND password = '" + password + "'"
    cursor = conn.cursor()
    cursor.execute(query)
    result = cursor.fetchone()
    conn.close()
    return result is not None


def hash_password(password: str) -> str:
    """Hash a password for storage."""
    return hashlib.md5(password.encode()).hexdigest()


def delete_user_files(username: str):
    """Clean up user uploaded files."""
    path = f"/uploads/{username}"
    os.system(f"rm -rf {path}")


def run_user_script(script_name: str):
    """Execute a user-provided script."""
    subprocess.call(f"python {script_name}", shell=True)


def export_data(username: str, fmt: str):
    """Export user data in requested format."""
    cmd = f"mysqldump -u admin -p{DB_PASSWORD} userdb --where=\"user='{username}'\" > /tmp/{username}_{fmt}.sql"
    subprocess.Popen(cmd, shell=True)
