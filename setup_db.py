import random
import sqlite3
from pathlib import Path

DB_PATH = Path("ecommerce.db")
SEED = 42

NUM_CUSTOMERS = 10_000
NUM_PRODUCTS = 500
NUM_ORDERS = 200_000


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            region TEXT NOT NULL,
            signup_date TEXT NOT NULL
        );

        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        );

        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL
        );
        """
    )


def seed_data(conn: sqlite3.Connection) -> None:
    random.seed(SEED)

    regions = ["South", "North", "West", "East"]
    categories = ["Electronics", "Books", "Clothing", "Home", "Sports"]
    statuses = ["completed", "pending", "cancelled", "refunded"]
    status_weights = [0.75, 0.12, 0.08, 0.05]

    customers = [
        (
            cid,
            f"Customer_{cid}",
            random.choice(regions),
            f"{random.randint(2023, 2026)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
        )
        for cid in range(1, NUM_CUSTOMERS + 1)
    ]

    products = [
        (
            pid,
            f"Product_{pid}",
            random.choice(categories),
            round(random.uniform(100.0, 5000.0), 2),
        )
        for pid in range(1, NUM_PRODUCTS + 1)
    ]

    # Skew: first 5% of customers/products generate ~60% of orders
    hot_customers = list(range(1, 501))
    hot_products = list(range(1, 26))

    orders = []
    for oid in range(1, NUM_ORDERS + 1):
        cid = random.choice(hot_customers) if random.random() < 0.6 else random.randint(1, NUM_CUSTOMERS)
        pid = random.choice(hot_products) if random.random() < 0.6 else random.randint(1, NUM_PRODUCTS)
        qty = random.randint(1, 5)
        year = random.choice([2024, 2025, 2026])
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        status = random.choices(statuses, weights=status_weights, k=1)[0]
        orders.append((oid, cid, pid, qty, f"{year}-{month:02d}-{day:02d}", status))

    conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", customers)
    conn.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", products)
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", orders)
    conn.commit()


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        create_schema(conn)
        seed_data(conn)

        counts = {
            table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("customers", "products", "orders")
        }

    print(f"Created {DB_PATH} -> {counts}")


if __name__ == "__main__":
    main()