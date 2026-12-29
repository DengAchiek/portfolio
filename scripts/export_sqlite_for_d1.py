"""Export the existing SQLite portfolio database as D1-compatible SQL.

The resulting file can contain Django password hashes and portfolio data. Keep
it private and do not commit it.
"""

import sqlite3
import sys


source_path, output_path = sys.argv[1:3]
source = sqlite3.connect(source_path)
source.row_factory = sqlite3.Row
tables = {
  row["name"]: row["sql"]
  for row in source.execute(
    "SELECT name, sql FROM sqlite_master "
    "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' AND sql IS NOT NULL"
  )
}

dependencies = {
  table: {
    row["table"]
    for row in source.execute(f'PRAGMA foreign_key_list("{table}")')
    if row["table"] in tables and row["table"] != table
  }
  for table in tables
}
ordered_tables = []
pending = set(tables)
while pending:
  ready = sorted(table for table in pending if dependencies[table].issubset(ordered_tables))
  if not ready:
    raise SystemExit(f"Could not order tables with foreign keys: {sorted(pending)}")
  ordered_tables.extend(ready)
  pending.difference_update(ready)


def quote_identifier(value):
  return '"' + value.replace('"', '""') + '"'


def quote_value(value):
  if value is None:
    return "NULL"
  if isinstance(value, bytes):
    return "X'" + value.hex() + "'"
  if isinstance(value, str):
    return "'" + value.replace("'", "''") + "'"
  return str(value)


with open(output_path, "w", encoding="utf-8") as output:
  for table in ordered_tables:
    output.write(tables[table].rstrip(";") + ";\n")

  indexes = source.execute(
    "SELECT sql FROM sqlite_master WHERE type = 'index' AND sql IS NOT NULL ORDER BY name"
  )
  for row in indexes:
    output.write(row["sql"].rstrip(";") + ";\n")

  for table in ordered_tables:
    if table == "django_session":
      continue
    columns = [row["name"] for row in source.execute(f'PRAGMA table_info("{table}")')]
    names = ", ".join(quote_identifier(column) for column in columns)
    for row in source.execute(f"SELECT * FROM {quote_identifier(table)}"):
      values = ", ".join(quote_value(row[column]) for column in columns)
      output.write(f"INSERT INTO {quote_identifier(table)} ({names}) VALUES ({values});\n")
