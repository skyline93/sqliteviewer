#!/usr/bin/env python3
"""Generate a sample SQLite database with 5 related tables for ER diagram testing.

Usage:
    python scripts/generate_sample_db.py -o sample_shop.db
    python scripts/dev/generate_sample_db.py -o sample_shop.db
    python scripts/generate_sample_db.py -o sample_shop.db --force

Options:
    -o, --output <path>  Output .db file path (default: sample_shop.db)
    --force              Overwrite output file if it already exists
"""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    sku TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    ordered_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL CHECK (unit_price >= 0),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
"""

SAMPLE_DATA = {
    "categories": [
        ("Electronics", "Phones, laptops, accessories"),
        ("Books", "Physical and digital books"),
        ("Home", "Kitchen and furniture"),
    ],
    "products": [
        (1, "E-001", "Wireless Mouse", 29.99),
        (1, "E-002", "USB-C Hub", 49.99),
        (2, "B-001", "Python Crash Course", 39.99),
        (3, "H-001", "Coffee Mug", 12.50),
    ],
    "customers": [
        ("alice@example.com", "Alice Chen"),
        ("bob@example.com", "Bob Smith"),
        ("carol@example.com", "Carol Wu"),
    ],
}


def seed(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()

    cur.executemany(
        "INSERT INTO categories (name, description) VALUES (?, ?)",
        SAMPLE_DATA["categories"],
    )
    cur.executemany(
        "INSERT INTO products (category_id, sku, name, price) VALUES (?, ?, ?, ?)",
        SAMPLE_DATA["products"],
    )
    cur.executemany(
        "INSERT INTO customers (email, full_name) VALUES (?, ?)",
        SAMPLE_DATA["customers"],
    )

    cur.execute(
        "INSERT INTO orders (customer_id, status) VALUES (1, 'paid')"
    )
    cur.execute(
        "INSERT INTO orders (customer_id, status) VALUES (2, 'pending')"
    )
    cur.execute(
        "INSERT INTO orders (customer_id, status) VALUES (3, 'shipped')"
    )

    cur.executemany(
        """
        INSERT INTO order_items (order_id, product_id, quantity, unit_price)
        VALUES (?, ?, ?, ?)
        """,
        [
            (1, 1, 2, 29.99),
            (1, 4, 1, 12.50),
            (2, 3, 1, 39.99),
            (3, 2, 1, 49.99),
            (3, 1, 1, 29.99),
        ],
    )
    conn.commit()


def create_database(path: Path, overwrite: bool) -> None:
    if path.exists():
        if not overwrite:
            raise FileExistsError(f"File already exists: {path} (use --force to overwrite)")
        path.unlink()

    path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    try:
        conn.executescript(SCHEMA)
        seed(conn)
    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a 5-table SQLite demo database with foreign keys.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("sample_shop.db"),
        help="Output .db file path (default: sample_shop.db)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite output file if it already exists",
    )
    args = parser.parse_args()

    output = args.output.expanduser().resolve()
    create_database(output, overwrite=args.force)

    conn = sqlite3.connect(output)
    try:
        tables = conn.execute(
            """
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()
        fk_count = len(conn.execute("PRAGMA foreign_key_list(order_items)").fetchall())
    finally:
        conn.close()

    print(f"Created: {output}")
    print(f"Tables ({len(tables)}): {', '.join(t[0] for t in tables)}")
    print("Relationships:")
    print("  categories <- products.category_id")
    print("  customers  <- orders.customer_id")
    print("  orders     <- order_items.order_id")
    print("  products   <- order_items.product_id")
    print(f"  order_items has {fk_count} foreign key constraint(s)")


if __name__ == "__main__":
    main()
