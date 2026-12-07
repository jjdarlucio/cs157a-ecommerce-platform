# Campus Shop: E-commerce Platform Database System

**Team:** Moke Wu, Joshua Darlucio, and Hugh Nguyen

## Overview

Campus Shop is a Python desktop application for CS 157A. Customers can browse products, manage shopping carts, place orders, and write reviews. Administrators can update products, inventory, and order statuses.

The application follows a three-tier architecture: a Tkinter interface, Python application logic, and a SQLite database. Python's built-in `sqlite3` connector executes SQL directly for SELECT, INSERT, UPDATE, and DELETE operations.

## Requirements

- Python 3.10 or newer with Tkinter.
- A computer with a desktop interface.
- No third-party Python packages, `pip install`, or database server are required.

## Setup and Run in VS Code

Download or unzip the project, open the folder containing `run.py` in VS Code, and select **Terminal → New Terminal**.

Check Tkinter:

```sh
python3 -m tkinter
```

Close the test window, then start the app:

```sh
python3 run.py
```

On Windows, use `py` instead of `python3` if needed. If you see `No module named '_tkinter'`, install Tcl/Tk support for your Python version. Tkinter cannot be installed with `pip`.

## Choose a Customer or Administrator

Open the **Customer / role** dropdown near the top of the application window.

- **Customer:** Select a name, such as **Elena Martinez**, to browse products, manage that customer's shopping cart, place orders, write reviews, and view their order history.
- **Administrator:** Select **Administrator** to add or edit products and stock in **Manage products**, or view all orders and change their status in **Orders**.

Use the same dropdown to switch profiles at any time. The displayed data and available actions update automatically. No username or password is required; the selector is for local demonstrations and does not authenticate users.

## Database Configuration

The default database is `data/ecommerce.db`. A missing or empty database is initialized automatically from `db/create_schema.sql` and `db/initialize_data.sql`, with 15 fictional records in each of the eight tables. Existing databases keep their saved changes.

No database username or password is required. The application enables SQLite foreign-key enforcement when it connects. Source and SQL files need read access. The database and its parent folder need read/write access so SQLite can create journal files. No fixed absolute path is required.

To create a separate database with the initial records, use a new filename:

```sh
python3 run.py --database data/practice.db
```

Custom relative paths start from the terminal's current folder. Absolute paths are also supported.

## Testing

Run the tests from the project folder:

```sh
python3 -m unittest discover -s tests -v
```

The tests use separate temporary databases and do not change the application's saved data.

Run the read-only restocking query against the same database used by the app:

```sh
python3 src/demo_query.py --database data/ecommerce.db
```

## Project Files

| File | Purpose |
|---|---|
| `run.py` | Starts the application. |
| `src/app.py` | Presentation layer: screens, forms, and input handling. |
| `src/store.py` | Application layer: database connection, SQL, business rules, and transactions. |
| `src/demo_query.py` | Custom query listing products with 12 or fewer units in stock. |
| `db/create_schema.sql` | Creates all tables, keys, constraints, and indexes. |
| `db/initialize_data.sql` | Inserts 15 complete records into each table. |
| `data/ecommerce.db` | Populated SQLite database. |
| `tests/test_store.py` | Tests data, constraints, CRUD, checkout, and persistence. |
| `docs/ER_Diagram.png` | ER diagram. |
| `docs/Progress_History.xlsx` | Documented project checkpoints. |
