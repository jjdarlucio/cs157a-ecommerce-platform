"""Read-only restocking query for the presentation."""
import argparse
import sqlite3
from pathlib import Path

# Require the app's database path so the query reports on the same saved records.
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--database", required=True, help="Use the same database file as the running application")
args = parser.parse_args()
path = Path(args.database).resolve()
# Check the path first: a misspelled filename should not create an empty database.
if not path.is_file():
    parser.error("Database does not exist. Launch the app with this filename first.")
# Open this query connection read-only; it cannot change the store database.
with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as connection:
    # JOIN product details to stock, then filter low-stock items and sort the result.
    rows = connection.execute("""
        SELECT p.ProductName, i.StockQuantity, p.Price / 100.0 AS PriceDollars
        FROM Products p JOIN Inventory i ON p.ProductID = i.ProductID
        WHERE i.StockQuantity <= 12
        ORDER BY i.StockQuantity, p.ProductName
    """).fetchall()
    # Prices are stored as cents; the SELECT divides by 100 for the dollar display.
    # Fixed column widths keep the result readable in the terminal.
    print(f"{'Product':25} {'Stock':>6} {'Price':>10}")
    for name, stock, price in rows:
        print(f"{name:25} {stock:>6} ${price:>9.2f}")
    if not rows:
        print("No products are at or below the reorder threshold of 12.")
