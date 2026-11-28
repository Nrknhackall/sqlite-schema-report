# SQLite Schema Report

Inspect a local SQLite database in read-only mode and report tables, columns, indexes, views, and foreign-key relationships as JSON. The input database is never modified.

```powershell
python sqlite_schema_report.py app.db
```

Requires Python 3.10+ with the standard `sqlite3` module. Run tests with `python -m unittest discover -s tests -v`.
