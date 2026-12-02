import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).with_name("sales.db")

CUSTOMERS = [
    (1, "Aarav Sharma", "aarav.sharma@example.com", "Mumbai"),
    (2, "Diya Patel", "diya.patel@example.com", "Delhi"),
    (3, "Rohan Rao", "rohan.rao@example.com", "Bangalore"),
    (4, "Ananya Iyer", "ananya.iyer@example.com", "Chennai"),
    (5, "Kabir Reddy", "kabir.reddy@example.com", "Hyderabad"),
]

ORDERS = [
    (1, 1, "Laptop", 74999.00, "2025-01-15"),
    (2, 1, "Phone", 42999.00, "2025-02-02"),
    (3, 2, "Tablet", 28999.00, "2025-02-18"),
    (4, 2, "Laptop", 89999.00, "2025-03-05"),
    (5, 3, "Phone", 54999.00, "2025-03-20"),
    (6, 3, "Tablet", 21999.00, "2025-04-01"),
    (7, 4, "Laptop", 67999.00, "2025-04-12"),
    (8, 4, "Phone", 32999.00, "2025-04-25"),
    (9, 5, "Tablet", 34999.00, "2025-05-09"),
    (10, 5, "Laptop", 104999.00, "2025-05-22"),
]


def create_database() -> None:
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
                name TEXT,
                email TEXT,
                city TEXT
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                product TEXT,
                amount REAL,
                order_date TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            );
            """
        )
        connection.executemany(
            """
            INSERT OR REPLACE INTO customers (id, name, email, city)
            VALUES (?, ?, ?, ?)
            """,
            CUSTOMERS,
        )
        connection.executemany(
            """
            INSERT OR REPLACE INTO orders
                (id, customer_id, product, amount, order_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            ORDERS,
        )

    print("Database created and populated:", DATABASE_PATH)


if __name__ == "__main__":
    create_database()
