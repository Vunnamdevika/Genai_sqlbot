import os
import sqlite3
from collections.abc import Sequence
from pathlib import Path

from colorama import Fore, init
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "sales.db"
MODEL = "gemini-3.5-flash-lite"


def generate_sql(question: str, client: genai.Client) -> str:
    response = client.interactions.create(
        model=MODEL,
        input=(
            "Convert the user's question into one SQLite SELECT query. "
            "Use only these tables and columns: "
            "customers(id, name, email, city); "
            "orders(id, customer_id, product, amount, order_date). "
            "orders.customer_id references customers.id. "
            "Return only SQL, with no markdown or explanation. "
            "Always include LIMIT 50. "
            "Never generate statements that modify the database. "
            f"\n\nUser question: {question}"
        ),
    )
    if not response.output_text:
        raise RuntimeError("Gemini returned no SQL text.")
    query = response.output_text.strip()
    if query.startswith("```"):
        query = query.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    if not query.upper().startswith(("SELECT", "WITH")):
        raise ValueError("The model did not return a SELECT query.")
    return query


def run_query(query: str) -> tuple[list[str], list[tuple]]:
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("PRAGMA query_only = ON")
        cursor = connection.execute(query)
        if cursor.description is None:
            raise sqlite3.ProgrammingError("The query did not return a result set.")
        columns = [column[0] for column in cursor.description]
        return columns, cursor.fetchall()


def print_table(headers: Sequence[str], rows: Sequence[Sequence[object]]) -> None:
    values = [
        [str(value) if value is not None else "NULL" for value in row]
        for row in rows
    ]
    widths = [
        max(len(header), *(len(row[index]) for row in values))
        for index, header in enumerate(headers)
    ]
    separator = "+-" + "-+-".join("-" * width for width in widths) + "-+"

    print(separator)
    print(
        "| "
        + " | ".join(
            header.ljust(widths[index]) for index, header in enumerate(headers)
        )
        + " |"
    )
    print(separator)
    for row in values:
        print(
            "| "
            + " | ".join(
                value.ljust(widths[index]) for index, value in enumerate(row)
            )
            + " |"
        )
    print(separator)


def show_schema() -> None:
    with sqlite3.connect(DATABASE_PATH) as connection:
        table_names = [
            row[0]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
                """
            )
        ]
        if not table_names:
            print(Fore.RED + "No tables found in the database.")
            return

        print("\nDatabase schema:")
        for table_name in table_names:
            quoted_table_name = '"' + table_name.replace('"', '""') + '"'
            columns = connection.execute(
                f"PRAGMA table_info({quoted_table_name})"
            ).fetchall()
            print(f"\n{table_name}")
            print_table(
                ["Column", "Type", "Key"],
                [
                    (
                        column[1],
                        column[2] or "-",
                        "PRIMARY KEY" if column[5] else "",
                    )
                    for column in columns
                ],
            )


def main() -> None:
    init(autoreset=True)
    load_dotenv(BASE_DIR / ".env")
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "replace_with_your_gemini_api_key":
        raise RuntimeError(
            "Set your GEMINI_API_KEY in the .env file before running this script."
        )
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run create_db.py first."
        )

    client = genai.Client(api_key=api_key)
    print(Fore.GREEN + "\nWelcome to Text-to-SQL!")
    print("Commands: schema | quit | exit")
    show_schema()

    while True:
        try:
            question = input("\nEnter your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(Fore.GREEN + "\nGoodbye!")
            break

        command = question.lower()
        if command in {"quit", "exit"}:
            print(Fore.GREEN + "Goodbye!")
            break
        if command == "schema":
            try:
                show_schema()
            except sqlite3.Error as error:
                print(Fore.RED + f"Database error: {error}")
            continue
        if not question:
            print(Fore.RED + "Please enter a question or command.")
            continue

        try:
            sql = generate_sql(question, client)
            print(Fore.GREEN + "\nGenerated SQL:")
            print(sql)
            columns, rows = run_query(sql)
            if rows:
                print_table(columns, rows)
                print(Fore.GREEN + f"{len(rows)} row(s) returned.")
            else:
                print(Fore.GREEN + "Query succeeded; no rows returned.")
        except APIError as error:
            print(Fore.RED + f"Gemini API error: {error}")
        except (ValueError, RuntimeError) as error:
            print(Fore.RED + f"Could not generate SQL: {error}")
        except sqlite3.Error as error:
            print(Fore.RED + f"Database query error: {error}")


if __name__ == "__main__":
    main()
