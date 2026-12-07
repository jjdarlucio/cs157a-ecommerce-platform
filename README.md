# Campus Shop: E-commerce Platform Database System

A Python desktop application for CS 157A, by Moke Wu, Joshua Darlucio, and Hugh Nguyen. It uses Tkinter for the interface and SQLite for storage. Python's built-in `sqlite3` connector executes SQL directly.

## Quick start

```bash
git clone https://github.com/jjdarlucio/cs157a-ecommerce-platform.git
cd cs157a-ecommerce-platform
python3 app.py
```

On Windows, use `py app.py`. No `pip install` is needed (see `requirements.txt`: Python 3.9+ with Tkinter). The database is created automatically on first launch.

**If you see `No module named '_tkinter'`**, install Tkinter for your Python (it can't be installed with `pip`):

- macOS (Homebrew): `brew install python-tk@3.13` (match your Python version)
- Ubuntu/Debian: `sudo apt install python3-tk`
- Windows / python.org installer: Tkinter is already included

Check with `python3 -m tkinter`, which should open a small test window.

## Run in VS Code

1. Open this folder in VS Code and select **Terminal → New Terminal**.
2. Check that Python 3 and Tkinter are available: `python3 -m tkinter`. A small test window should open. On Windows, use `py` instead of `python3` if needed.
3. Run `python3 app.py`. On first launch the app creates `ecommerce.db` and populates all eight tables with 15 fictional records each. Changes are saved between launches.
4. Pick **any user (ie. Elena Martinez)** to shop, or **Administrator** to manage products, inventory, and orders. The profile selector is for local demonstrations; it does not authenticate users.

There are no third-party Python dependencies. The window requires a desktop session with Tk support. To try changes without modifying your main database, run `python3 app.py --database practice.db`.

## Project files

| File | Purpose |
|---|---|
| `requirements.txt` | Python/Tkinter requirements (no third-party packages) |
| `app.py` | Presentation layer: desktop screens and forms |
| `store.py` | Application layer: business rules, SQL queries, and transactions |
| `schema.sql`, `seed.sql`, `ecommerce.db` | Data layer: table definitions, sample inserts, and ready-to-use database |
| `design/` | Lecture-style ER diagram as PNG and editable draw.io file |
| `REPORT.md` | Project report, schema, normalization rationale, and feature workflows |
| `DEMO.md` | Presentation outline and demonstration steps |
| `test_store.py` | Automated checks of seed data, constraints, cart operations, and checkout |

Run `python3 -m unittest -v` to verify the database and application logic without opening a window.
