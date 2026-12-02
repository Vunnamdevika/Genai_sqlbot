# Gemini Text-to-SQL

A Python console app that converts natural-language questions into SQLite
queries using the Gemini API. It uses a local sales database with sample
customers and orders.

## Requirements

- Python 3.11 or newer
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/api-keys)

SQLite is included with Python; no separate database installation is needed.

## Setup on Windows

Open PowerShell in the project folder. If you do not already have a virtual
environment, create one:

```powershell
python -m venv venv
```

Activate the environment and install the dependencies:

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create your local environment file from the safe template, then add your key:

```powershell
Copy-Item .env.example .env
notepad .env
```

Replace `your_gemini_api_key_here` with your Gemini API key. Keep the key
private. The `.env` file is ignored by Git and should never be committed.

Create and populate the SQLite database:

```powershell
python create_db.py
```

Start the interactive console:

```powershell
python text_to_sql.py
```

## Console commands

- Type a question, such as `show all customers`, to generate and run a query.
- Type `schema` to display the database tables and columns.
- Type `quit` or `exit` to close the console.

The database contains:

- `customers`: `id`, `name`, `email`, `city`
- `orders`: `id`, `customer_id`, `product`, `amount`, `order_date`

The app asks Gemini for read-only SQL and executes it with SQLite query-only
mode enabled. The generated `sales.db` file is local and can be recreated by
running `create_db.py`.
