#!/usr/bin/env python3
"""Apply one schema mutation per run to test sqliteviewer SSE auto-refresh.

Usage:
    python scripts/generate_sample_db.py -o sample_shop.db
    python scripts/mutate_schema.py
    python scripts/mutate_schema.py --db /path/to/other.db
    python scripts/mutate_schema.py --reset
    python scripts/mutate_schema.py --dry-run

Options:
    -d, --db PATH     Target .db file (default: sample_shop.db)
    --profile NAME    Mutation profile: auto (default), sample, generic
    --reset           Reset mutation step counter
    --dry-run         Print next DDL without applying it
"""

from __future__ import annotations

import argparse
import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

State = tuple[int, int]


@dataclass(frozen=True)
class Mutation:
    sql: str
    description: str


def suffix(generation: int) -> str:
    return "" if generation == 0 else f"_g{generation}"


def build_sample_mutations(generation: int) -> list[Mutation]:
    sfx = suffix(generation)
    return [
        Mutation(
            f"ALTER TABLE orders ADD COLUMN note{sfx} TEXT",
            f"orders: add note{sfx or ''} column",
        ),
        Mutation(
            f"CREATE INDEX idx_orders_status{sfx} ON orders(status)",
            f"orders: add status index ({sfx or 'base'})",
        ),
        Mutation(
            f"""
            CREATE TABLE reviews{sfx} (
                review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
                body TEXT,
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
            """.strip(),
            f"reviews{sfx}: new table with FK to products",
        ),
        Mutation(
            f"ALTER TABLE customers ADD COLUMN phone{sfx} TEXT",
            f"customers: add phone{sfx or ''} column",
        ),
        Mutation(
            f"""
            CREATE TABLE shipments{sfx} (
                shipment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                carrier TEXT NOT NULL,
                shipped_at TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (order_id) REFERENCES orders(order_id)
            )
            """.strip(),
            f"shipments{sfx}: new table with FK to orders",
        ),
        Mutation(
            f"ALTER TABLE products ADD COLUMN stock_qty{sfx} INTEGER NOT NULL DEFAULT 0",
            f"products: add stock_qty{sfx or ''} column",
        ),
        Mutation(
            f"CREATE INDEX idx_reviews_product{sfx} ON reviews{sfx}(product_id)",
            f"reviews{sfx}: add product_id index",
        ),
    ]


def state_path(db_path: Path) -> Path:
    return db_path.with_name(f"{db_path.name}.schema_mutate.state")


def load_state(state_file: Path) -> State:
    if not state_file.exists():
        return 0, 0
    data = json.loads(state_file.read_text(encoding="utf-8"))
    return int(data.get("step", 0)), int(data.get("generation", 0))


def save_state(state_file: Path, step: int, generation: int) -> None:
    payload = {"step": step, "generation": generation}
    state_file.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def list_user_tables(conn: sqlite3.Connection) -> list[str]:
    rows = conn.execute(
        """
        SELECT name FROM sqlite_master
        WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
        ORDER BY name
        """
    ).fetchall()
    return [row[0] for row in rows]


def build_generic_mutations(conn: sqlite3.Connection, generation: int) -> list[Mutation]:
    tables = list_user_tables(conn)
    if not tables:
        raise RuntimeError("Database has no user tables to mutate.")

    first = tables[0]
    sfx = suffix(generation)
    scratch = f"_schema_mutate_scratch{sfx}"
    tag_col = f"mutate_tag{sfx}"

    mutations: list[Mutation] = [
        Mutation(
            f'ALTER TABLE "{first}" ADD COLUMN {tag_col} TEXT',
            f'{first}: add {tag_col} column',
        ),
        Mutation(
            f'CREATE INDEX idx_{first}_mutate{sfx} ON "{first}"({tag_col})',
            f"{first}: add {tag_col} index",
        ),
        Mutation(
            f"""
            CREATE TABLE "{scratch}" (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_table TEXT NOT NULL,
                note TEXT
            )
            """.strip(),
            f"{scratch}: create scratch table",
        ),
        Mutation(
            f'ALTER TABLE "{scratch}" ADD COLUMN created_at{sfx} TEXT NOT NULL DEFAULT (datetime(\'now\'))',
            f"{scratch}: add created_at{sfx} column",
        ),
        Mutation(
            f'CREATE INDEX idx_{scratch}_source ON "{scratch}"(source_table)',
            f"{scratch}: add source_table index",
        ),
    ]

    if len(tables) > 1:
        second = tables[1]
        second_col = f"mutate_tag{sfx}"
        mutations.append(
            Mutation(
                f'ALTER TABLE "{second}" ADD COLUMN {second_col} INTEGER DEFAULT 0',
                f"{second}: add {second_col} column",
            )
        )

    return mutations


def resolve_profile(db_path: Path, profile: str) -> str:
    if profile != "auto":
        return profile
    if db_path.name == "sample_shop.db":
        return "sample"
    return "generic"


def load_mutations(db_path: Path, profile: str, generation: int) -> list[Mutation]:
    resolved = resolve_profile(db_path, profile)
    if resolved == "sample":
        return build_sample_mutations(generation)

    conn = sqlite3.connect(db_path)
    try:
        return build_generic_mutations(conn, generation)
    finally:
        conn.close()


def apply_mutation(conn: sqlite3.Connection, mutation: Mutation) -> None:
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(mutation.sql)
    conn.commit()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Apply one schema mutation per run for SSE refresh testing.",
    )
    parser.add_argument(
        "-d",
        "--db",
        type=Path,
        default=Path("sample_shop.db"),
        help="Target .db file path (default: sample_shop.db)",
    )
    parser.add_argument(
        "--profile",
        choices=("auto", "sample", "generic"),
        default="auto",
        help="Mutation profile (default: auto)",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset mutation step counter",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print next DDL without applying it",
    )
    args = parser.parse_args()

    db_path = args.db.expanduser().resolve()
    if not db_path.is_file():
        raise SystemExit(
            f"Database not found: {db_path}\n"
            "Generate a sample database first:\n"
            "  python scripts/generate_sample_db.py -o sample_shop.db"
        )

    state_file = state_path(db_path)
    if args.reset:
        save_state(state_file, 0, 0)
        print(f"Reset mutation step for {db_path}")
        if not args.dry_run:
            return

    step, generation = load_state(state_file)
    mutations = load_mutations(db_path, args.profile, generation)
    if not mutations:
        raise SystemExit("No mutations defined for this database.")

    looped = False
    if step >= len(mutations):
        generation += 1
        step = 0
        looped = True
        mutations = load_mutations(db_path, args.profile, generation)
        print(f"Looping back to step 1 (generation {generation}).")

    mutation = mutations[step]
    human_step = step + 1

    if args.dry_run:
        print(f"Dry run step {human_step}/{len(mutations)} (gen {generation}): {mutation.description}")
        print(f"SQL: {mutation.sql}")
        print(f"Database: {db_path}")
        return

    conn = sqlite3.connect(db_path)
    try:
        apply_mutation(conn, mutation)
    except sqlite3.Error as exc:
        raise SystemExit(
            f"Failed at step {human_step}/{len(mutations)} (gen {generation}): {mutation.description}\n"
            f"SQL: {mutation.sql}\n"
            f"Error: {exc}\n"
            "Step counter was not advanced. Fix the database or use --reset."
        ) from exc
    finally:
        conn.close()

    next_step = step + 1
    next_generation = generation
    if next_step >= len(mutations):
        next_step = 0
        next_generation = generation + 1

    save_state(state_file, next_step, next_generation)

    print(f"Applied step {human_step}/{len(mutations)} (gen {generation}): {mutation.description}")
    print(f"Database: {db_path}")
    if looped:
        print(f"Started generation {generation}.")
    if next_step == 0 and next_generation > generation:
        print(f"Next run will loop to step 1 (generation {next_generation}).")
    else:
        print(f"Next run will apply step {next_step + 1} (gen {next_generation}).")


if __name__ == "__main__":
    main()
