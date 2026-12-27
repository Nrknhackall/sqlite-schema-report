"""Report SQLite schema metadata using a read-only database connection."""
from __future__ import annotations
import argparse
import json
import sqlite3
import sys
from pathlib import Path

def report(path: Path) -> dict[str, object]:
    uri = path.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.row_factory = sqlite3.Row
    try:
        objects = connection.execute("SELECT type, name, tbl_name FROM sqlite_master WHERE type IN ('table','view') AND lower(substr(name, 1, 7)) <> 'sqlite_' ORDER BY type, name").fetchall()
        tables = []
        views = []
        for obj in objects:
            if obj["type"] == "view":
                views.append({"name": obj["name"]})
                continue
            name = obj["name"]
            escaped = '"' + name.replace('"', '""') + '"'
            columns = [dict(row) for row in connection.execute(f"PRAGMA table_info({escaped})")]
            indexes = []
            for index in connection.execute(f"PRAGMA index_list({escaped})"):
                cols = [dict(row) for row in connection.execute(f"PRAGMA index_info('{index['name'].replace(chr(39), chr(39)*2)}')")]
                indexes.append({"name": index["name"], "unique": bool(index["unique"]), "columns": cols})
            foreign_keys = [dict(row) for row in connection.execute(f"PRAGMA foreign_key_list({escaped})")]
            tables.append({"name": name, "columns": columns, "indexes": indexes, "foreignKeys": foreign_keys})
        return {"database": str(path), "tableCount": len(tables), "viewCount": len(views), "tables": tables, "views": views}
    finally:
        connection.close()

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List SQLite schema metadata without modifying the database.")
    parser.add_argument("database", type=Path)
    args = parser.parse_args(argv)
    if not args.database.is_file():
        parser.error(f"database file not found: {args.database}")
    try: result = report(args.database)
    except sqlite3.Error as exc:
        print(f"error: {exc}", file=sys.stderr); return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__": raise SystemExit(main())
