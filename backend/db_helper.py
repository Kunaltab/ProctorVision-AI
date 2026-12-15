"""Account storage using SQLite by default or an explicitly configured MySQL server."""
from contextlib import closing
import os
from pathlib import Path
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

SQLITE_PATH = Path(__file__).resolve().with_name("local_quizo.db")


def get_connection():
    backend = os.getenv("DB_BACKEND", "sqlite").lower()
    if backend == "mysql":
        import mysql.connector

        return mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE", "quizo"),
        )
    if backend != "sqlite":
        raise ValueError("DB_BACKEND must be sqlite or mysql")
    connection = sqlite3.connect(SQLITE_PATH)
    connection.execute(
        """CREATE TABLE IF NOT EXISTS sign_up (
            email TEXT PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )"""
    )
    connection.commit()
    return connection


def _placeholder():
    return "%s" if os.getenv("DB_BACKEND", "sqlite").lower() == "mysql" else "?"


def insert_signup(email, username, password):
    marker = _placeholder()
    try:
        with closing(get_connection()) as connection, closing(connection.cursor()) as cursor:
            cursor.execute(
                f"INSERT INTO sign_up (email, username, password) VALUES ({marker}, {marker}, {marker})",
                (email, username, generate_password_hash(password)),
            )
            connection.commit()
        return 1
    except Exception as error:
        # MySQL and SQLite use different exception classes.
        print(f"Account creation failed ({type(error).__name__}).")
        return -1


def search_login_credentials(email, password):
    marker = _placeholder()
    with closing(get_connection()) as connection, closing(connection.cursor()) as cursor:
        cursor.execute(f"SELECT password FROM sign_up WHERE email = {marker}", (email,))
        row = cursor.fetchone()
        if not row:
            return False
        stored = row[0]
        if stored.startswith(("scrypt:", "pbkdf2:")):
            return check_password_hash(stored, password)
        # Upgrade accounts created by earlier versions that stored plaintext.
        if stored != password:
            return False
        cursor.execute(
            f"UPDATE sign_up SET password = {marker} WHERE email = {marker}",
            (generate_password_hash(password), email),
        )
        connection.commit()
        return True
