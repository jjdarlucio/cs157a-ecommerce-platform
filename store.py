"""Application logic and direct SQLite queries."""
from datetime import date
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent

class Store:
    def __init__(self, database):
        self.db = sqlite3.connect(database)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        try:
            if not self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='Products'").fetchone():
                self.db.executescript("BEGIN;\n" + (ROOT / "schema.sql").read_text()
                                      + (ROOT / "seed.sql").read_text() + "\nCOMMIT;")
        except Exception:
            self.db.close()
            raise

    def rows(self, sql, *values):
        return self.db.execute(sql, values).fetchall()

    def customers(self):
        return self.rows("SELECT CustomerID, Name FROM Customers ORDER BY Name")

    def products(self, query="", category=""):
        return self.rows("""SELECT p.*, COALESCE(i.StockQuantity, 0) AS StockQuantity
            FROM Products p LEFT JOIN Inventory i USING (ProductID)
            WHERE instr(lower(p.ProductName || ' ' || p.Description), lower(?)) > 0
              AND (? = '' OR p.Category = ? COLLATE NOCASE) ORDER BY p.ProductName""",
            query.strip(), category.strip(), category.strip())

    def reviews(self, product):
        return self.rows("""SELECT r.*, c.Name FROM Reviews r JOIN Customers c USING (CustomerID)
                            WHERE ProductID = ? ORDER BY ReviewID DESC""", product)

    def review(self, customer, product, rating, comment):
        with self.db:
            self.db.execute("""INSERT INTO Reviews (CustomerID, ProductID, Rating, Comment, ReviewDate)
                           VALUES (?, ?, ?, ?, ?)""",
                            (customer, product, rating, comment.strip(), date.today().isoformat()))

    def cart_id(self, customer):
        row = self.db.execute("SELECT MAX(CartID) FROM ShoppingCarts WHERE CustomerID = ?", (customer,)).fetchone()
        return row[0]

    def cart(self, customer):
        return self.rows("""SELECT p.ProductID, p.ProductName, ci.Quantity, p.Price,
                            ci.Quantity * p.Price AS Subtotal
                            FROM CartItems ci JOIN Products p USING (ProductID)
                            WHERE ci.CartID = ? ORDER BY p.ProductName""", self.cart_id(customer))

    def add(self, customer, product, qty):
        if qty < 1:
            raise ValueError("Enter a positive quantity.")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            cart = self.cart_id(customer)
            if cart is None:
                cart = self.db.execute("INSERT INTO ShoppingCarts (CustomerID, CreatedDate) VALUES (?, ?)",
                                       (customer, date.today().isoformat())).lastrowid
            self.db.execute("""INSERT INTO CartItems VALUES (?, ?, ?)
                ON CONFLICT(CartID, ProductID) DO UPDATE SET Quantity = Quantity + excluded.Quantity""",
                            (cart, product, qty))

    def quantity(self, customer, product, qty):
        with self.db:
            self.db.execute("UPDATE CartItems SET Quantity = ? WHERE CartID = ? AND ProductID = ?",
                            (qty, self.cart_id(customer), product))

    def remove(self, customer, product):
        with self.db:
            self.db.execute("DELETE FROM CartItems WHERE CartID = ? AND ProductID = ?",
                            (self.cart_id(customer), product))

