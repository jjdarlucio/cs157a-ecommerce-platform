"""Application logic and direct SQLite queries."""
from datetime import date
from pathlib import Path
import sqlite3

# Locate SQL files from this source file, so launching from another folder still works.
ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "db"

class Store:
    def __init__(self, database):
        """Open SQLite, enable foreign keys, and initialize a new database atomically."""
        # New files need the schema and starting records; existing files keep their data.
        initialize = str(database) == ":memory:" or not Path(database).exists() or Path(database).stat().st_size == 0
        # The interface displays connection or file-permission errors.
        self.db = sqlite3.connect(database)
        # Named columns let the interface read row["ProductName"] instead of row[1].
        self.db.row_factory = sqlite3.Row
        # SQLite requires this connection setting to enforce FOREIGN KEY constraints.
        self.db.execute("PRAGMA foreign_keys = ON")
        try:
            if initialize:
                # Create tables before inserting the records that depend on their keys.
                self.db.executescript("BEGIN TRANSACTION;\n" + (SQL_DIR / "create_schema.sql").read_text()
                                      + (SQL_DIR / "initialize_data.sql").read_text() + "\nCOMMIT;")
        except Exception:
            # Close a failed initialization connection and let the caller display the error.
            self.db.close()
            raise

    def rows(self, sql, *values):
        """Execute a parameterized SELECT and return named-column rows."""
        # The values fill ? placeholders; they are never pasted into the SQL text.
        return self.db.execute(sql, values).fetchall()

    def customers(self):
        """List demo profiles for the presentation layer."""
        return self.rows("SELECT CustomerID, Name FROM Customers ORDER BY Name")

    def products(self, query="", category=""):
        """Search catalog text and category without interpolating user input into SQL."""
        # LIKE uses % to match a search term anywhere in a name or description.
        pattern = "%" + query.strip() + "%"
        # The JOIN adds stock to each product; an empty category keeps all categories.
        return self.rows("""SELECT p.ProductID, p.ProductName, p.Description,
                   p.Category, p.Price, i.StockQuantity
            FROM Products p JOIN Inventory i ON p.ProductID = i.ProductID
            WHERE (p.ProductName LIKE ? OR p.Description LIKE ?)
              AND (? = '' OR p.Category LIKE ?)
            ORDER BY p.ProductName""", pattern, pattern, category.strip(), category.strip())

    def reviews(self, product):
        """Retrieve product reviews together with the customer display name."""
        return self.rows("""SELECT r.*, c.Name FROM Reviews r JOIN Customers c ON r.CustomerID = c.CustomerID
                            WHERE ProductID = ? ORDER BY ReviewID DESC""", product)

    def review(self, customer, product, rating, comment):
        """Insert a dated review; database constraints enforce ratings and comment content."""
        if not comment.strip():
            raise ValueError("Enter a review comment.")
        # The connection context commits on success and rolls back if an error occurs.
        with self.db:
            self.db.execute("""INSERT INTO Reviews (CustomerID, ProductID, Rating, Comment, ReviewDate)
                           VALUES (?, ?, ?, ?, ?)""",
                            (customer, product, rating, comment.strip(), date.today().isoformat()))

    def cart_id(self, customer):
        """Use the most recently created cart for this customer."""
        row = self.db.execute("SELECT MAX(CartID) FROM ShoppingCarts WHERE CustomerID = ?", (customer,)).fetchone()
        # MAX returns None if the customer has not created a cart yet.
        return row[0]

    def cart(self, customer):
        """Join cart lines to current prices and calculate subtotals in cents."""
        return self.rows("""SELECT p.ProductID, p.ProductName, ci.Quantity, p.Price,
                            ci.Quantity * p.Price AS Subtotal
                            FROM CartItems ci JOIN Products p ON ci.ProductID = p.ProductID
                            WHERE ci.CartID = ? ORDER BY p.ProductName""", self.cart_id(customer))

    def add(self, customer, product, qty):
        """Insert a cart line, or increase its quantity when the composite key already exists."""
        if qty < 1:
            raise ValueError("Enter a positive quantity.")
        with self.db:
            # Keep related changes in one transaction so errors roll them all back.
            self.db.execute("BEGIN TRANSACTION")
            cart = self.cart_id(customer)
            if cart is None:
                # lastrowid gives the generated CartID needed by the first cart item.
                cart = self.db.execute("INSERT INTO ShoppingCarts (CustomerID, CreatedDate) VALUES (?, ?)",
                                       (customer, date.today().isoformat())).lastrowid
            # Check the composite key before deciding whether to INSERT or UPDATE.
            existing = self.db.execute(
                "SELECT Quantity FROM CartItems WHERE CartID = ? AND ProductID = ?",
                (cart, product)).fetchone()
            if existing is None:
                self.db.execute(
                    "INSERT INTO CartItems (CartID, ProductID, Quantity) VALUES (?, ?, ?)",
                    (cart, product, qty))
            else:
                self.db.execute(
                    "UPDATE CartItems SET Quantity = Quantity + ? WHERE CartID = ? AND ProductID = ?",
                    (qty, cart, product))

    def quantity(self, customer, product, qty):
        """Update one product in the selected customer cart."""
        with self.db:
            self.db.execute("UPDATE CartItems SET Quantity = ? WHERE CartID = ? AND ProductID = ?",
                            (qty, self.cart_id(customer), product))

    def remove(self, customer, product):
        """Delete only the selected line, leaving the other cart items intact."""
        with self.db:
            self.db.execute("DELETE FROM CartItems WHERE CartID = ? AND ProductID = ?",
                            (self.cart_id(customer), product))

    def orders(self, customer=None):
        """Show a customer history, or all orders for the local administrator demo."""
        sql = """SELECT o.OrderID, o.CustomerID, o.OrderDate, o.Status,
                        o.ShippingAddress, c.Name, SUM(oi.Quantity * oi.UnitPrice) AS Total
                 FROM Orders o JOIN Customers c ON o.CustomerID = c.CustomerID
                 JOIN OrderItems oi ON o.OrderID = oi.OrderID"""
        # Every selected non-aggregate column appears in GROUP BY.
        grouping = """ GROUP BY o.OrderID, o.CustomerID, o.OrderDate, o.Status,
                       o.ShippingAddress, c.Name ORDER BY o.OrderID DESC"""
        # Customers see their own history; the administrator view requests every order.
        if customer is not None:
            return self.rows(sql + " WHERE o.CustomerID = ?" + grouping, customer)
        return self.rows(sql + grouping)

    def order_items(self, order):
        """Read quantities and historical purchase prices for an order."""
        return self.rows("""SELECT p.ProductName, oi.Quantity, oi.UnitPrice
                FROM OrderItems oi JOIN Products p ON oi.ProductID = p.ProductID WHERE oi.OrderID = ?
                ORDER BY p.ProductName""", order)

    def checkout(self, customer, address):
        """Commit stock, order, order lines, and cart removal as one transaction."""
        address = address.strip()
        if not address:
            raise ValueError("Enter a shipping address.")
        with self.db:
            # Keep related changes in one transaction so errors roll them all back.
            self.db.execute("BEGIN TRANSACTION")
            items = self.cart(customer)
            if not items:
                raise ValueError("Your cart is empty.")
            for item in items:
                # Reduce stock only when the database still has enough of this product.
                updated = self.db.execute("""UPDATE Inventory SET StockQuantity = StockQuantity - ?
                    WHERE ProductID = ? AND StockQuantity >= ?""",
                    (item["Quantity"], item["ProductID"], item["Quantity"]))
                # No updated row means insufficient stock or a missing inventory record.
                if updated.rowcount != 1:
                    raise ValueError(f"Not enough stock for {item['ProductName']}.")
            # Save the confirmed address with the order as a purchase-time snapshot.
            order = self.db.execute("""INSERT INTO Orders (CustomerID, OrderDate, Status, ShippingAddress)
                       VALUES (?, ?, 'Placed', ?)""", (customer, date.today().isoformat(), address)).lastrowid
            # Snapshot purchase prices so later catalog edits cannot rewrite history.
            self.db.executemany("INSERT INTO OrderItems VALUES (?, ?, ?, ?)",
                ((order, i["ProductID"], i["Quantity"], i["Price"]) for i in items))
            # Clear the cart only after the order and all of its lines are ready to commit.
            self.db.execute("DELETE FROM CartItems WHERE CartID = ?", (self.cart_id(customer),))
            return order

    def product(self, product, name, description, category, price, stock):
        """Save product and inventory together so a new product also gets a stock row."""
        if not name.strip() or not category.strip():
            raise ValueError("Enter a product name and category.")
        with self.db:
            if product is None:
                product = self.db.execute("""INSERT INTO Products (ProductName, Description, Category, Price)
                    VALUES (?, ?, ?, ?)""", (name.strip(), description.strip(), category.strip(), price)).lastrowid
            else:
                self.db.execute("""UPDATE Products SET ProductName=?, Description=?, Category=?, Price=?
                    WHERE ProductID=?""", (name.strip(), description.strip(), category.strip(), price, product))
            # A new product needs an inventory row; an existing one usually needs UPDATE.
            inventory = self.db.execute(
                "SELECT ProductID FROM Inventory WHERE ProductID = ?", (product,)).fetchone()
            if inventory is None:
                self.db.execute("INSERT INTO Inventory (ProductID, StockQuantity) VALUES (?, ?)",
                                (product, stock))
            else:
                self.db.execute("UPDATE Inventory SET StockQuantity = ? WHERE ProductID = ?",
                                (stock, product))
            return product

    def status(self, order, status):
        """Persist one allowed order status; the schema rejects unsupported values."""
        with self.db:
            self.db.execute("UPDATE Orders SET Status = ? WHERE OrderID = ?", (status, order))
