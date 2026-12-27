import sqlite3
import tempfile
import unittest
from pathlib import Path
from sqlite_schema_report import report

class SchemaTests(unittest.TestCase):
    def database(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        tmp.close()
        path = Path(tmp.name)
        db = sqlite3.connect(path)
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("CREATE TABLE parent(id INTEGER PRIMARY KEY, name TEXT UNIQUE)")
            db.execute("CREATE TABLE child(id INTEGER, parent_id INTEGER REFERENCES parent(id))")
            db.execute("CREATE TABLE sqliteX(id INTEGER)")
            db.execute("CREATE TABLE SQLiteY(id INTEGER)")
            db.execute("CREATE INDEX idx_child_parent ON child(parent_id)")
            db.execute("CREATE VIEW child_view AS SELECT * FROM child")
            db.commit()
        finally:
            db.close()
        self.addCleanup(path.unlink)
        return path

    def test_tables_columns_indexes_and_foreign_keys(self):
        result = report(self.database())
        self.assertEqual((result["tableCount"], result["viewCount"]), (4, 1))
        self.assertEqual({item["name"] for item in result["tables"]} & {"sqliteX", "SQLiteY"}, {"sqliteX", "SQLiteY"})
        child = next(item for item in result["tables"] if item["name"] == "child")
        self.assertEqual(child["foreignKeys"][0]["table"], "parent")
        self.assertTrue(any(index["name"] == "idx_child_parent" for index in child["indexes"]))
    def test_column_primary_key(self):
        result = report(self.database())
        parent = next(item for item in result["tables"] if item["name"] == "parent")
        self.assertEqual(parent["columns"][0]["pk"], 1)
    def test_read_only_does_not_change_file(self):
        path = self.database()
        before = path.read_bytes()
        report(path)
        self.assertEqual(path.read_bytes(), before)

if __name__ == "__main__": unittest.main()
