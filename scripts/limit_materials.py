"""Keep the five selected materials in the local ledger and SQLite inventory.

Existing event IDs and retained materials' transactions remain unchanged.
A SQLite backup is created before removing related records.
"""
import csv
import sqlite3

from inventory_app.config import DATA_DIR, SOURCE_CSV

KEEP_MATERIALS = {"Clay Bricks", "OPC Cement", "TMT Fe500D 12 mm", "River Sand", "Aggregate 20 mm"}


def main():
    with SOURCE_CSV.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        rows = [row for row in reader if row["material"] in KEEP_MATERIALS]
    assert {row["material"] for row in rows} == KEEP_MATERIALS
    database_path = DATA_DIR / "inventory.db"
    if database_path.exists():
        with sqlite3.connect(database_path) as connection:
            backup_path = DATA_DIR / "inventory.before_five_materials.db"
            if not backup_path.exists():
                with sqlite3.connect(backup_path) as backup:
                    connection.backup(backup)
            connection.execute("PRAGMA foreign_keys=ON")
            placeholders = ",".join("?" for _ in KEEP_MATERIALS)
            names = sorted(KEEP_MATERIALS)
            removed = f"SELECT id FROM materials WHERE name NOT IN ({placeholders})"
            connection.execute(f"DELETE FROM receipt_records WHERE purchase_order_line_id IN (SELECT id FROM purchase_order_lines WHERE material_id IN ({removed}))", names)
            for table in ("sales_records", "replenishment_reviews", "reorder_rules", "purchase_order_lines", "inventory_transactions"):
                connection.execute(f"DELETE FROM {table} WHERE material_id IN ({removed})", names)
            for table, column in (("historical_observations", "material"), ("forecast_artifacts", "material_name"), ("planner_runs", "material_name")):
                connection.execute(f"DELETE FROM {table} WHERE {column} NOT IN ({placeholders})", names)
            connection.execute(f"DELETE FROM materials WHERE name NOT IN ({placeholders})", names)
            assert not connection.execute("PRAGMA foreign_key_check").fetchall()
    with SOURCE_CSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Kept {len(KEEP_MATERIALS)} materials and {len(rows)} ledger events.")


if __name__ == "__main__":
    main()
