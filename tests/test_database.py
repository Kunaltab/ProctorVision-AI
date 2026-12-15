import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from backend import db_helper


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "test.db"
        self.path_patch = patch.object(db_helper, "SQLITE_PATH", self.path)
        self.path_patch.start()
        self.addCleanup(self.path_patch.stop)
        self.env_patch = patch.dict(os.environ, {"DB_BACKEND": "sqlite"})
        self.env_patch.start()
        self.addCleanup(self.env_patch.stop)

    def test_signup_and_login(self):
        self.assertEqual(db_helper.insert_signup("a@example.com", "alice", "secret"), 1)
        self.assertTrue(db_helper.search_login_credentials("a@example.com", "secret"))
        self.assertFalse(db_helper.search_login_credentials("a@example.com", "wrong"))
        self.assertEqual(db_helper.insert_signup("a@example.com", "other", "secret"), -1)
        with sqlite3.connect(self.path) as connection:
            stored = connection.execute("SELECT password FROM sign_up").fetchone()[0]
        self.assertNotEqual(stored, "secret")

    def test_legacy_password_upgrade(self):
        connection = db_helper.get_connection()
        connection.execute("INSERT INTO sign_up VALUES (?, ?, ?)", ("b@example.com", "bob", "old"))
        connection.commit()
        connection.close()
        self.assertTrue(db_helper.search_login_credentials("b@example.com", "old"))
        with sqlite3.connect(self.path) as connection:
            stored = connection.execute("SELECT password FROM sign_up").fetchone()[0]
        self.assertNotEqual(stored, "old")


if __name__ == "__main__":
    unittest.main()
