import sqlite3
import unittest
from store import Store

class StoreTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.db.close)

    def test_seed_and_constraints(self):
        db = self.store.db
        tables = ("Products", "Customers", "Inventory", "ShoppingCarts",
                  "CartItems", "Orders", "OrderItems", "Reviews")
        for table in tables:
            with self.subTest(table=table):
                self.assertEqual(db.execute(f"SELECT count(*) FROM {table}").fetchone()[0], 15)
                columns = [r["name"] for r in db.execute(f"PRAGMA table_info({table})")]
                clause = " OR ".join(f'"{col}" IS NULL' for col in columns)
                self.assertEqual(db.execute(f"SELECT count(*) FROM {table} WHERE {clause}").fetchone()[0], 0)
        self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
        for sql in ("INSERT INTO CartItems VALUES (1000, 1, 1)", "INSERT INTO CartItems VALUES (1, 1, 1)",
                    "UPDATE CartItems SET Quantity=0", "UPDATE Products SET Category=NULL",
                    "UPDATE Inventory SET StockQuantity=-1"):
            with self.assertRaises(sqlite3.IntegrityError), db:
                db.execute(sql)

    def test_cart_crud_and_customer_scope(self):
        s = self.store
        s.add(1, 2, 1)
        s.add(1, 2, 2)
        self.assertEqual({r["ProductID"]: r["Quantity"] for r in s.cart(1)}[2], 3)
        s.quantity(1, 2, 5)
        self.assertEqual({r["ProductID"]: r["Quantity"] for r in s.cart(1)}[2], 5)
        s.remove(1, 2)
        self.assertNotIn(2, [r["ProductID"] for r in s.cart(1)])
        self.assertIn(2, [r["ProductID"] for r in s.cart(2)])

    def test_checkout_success_and_price_snapshot(self):
        s = self.store
        item = s.cart(1)[0]
        product = item["ProductID"]
        stock = s.rows("SELECT StockQuantity FROM Inventory WHERE ProductID=?", product)[0][0]
        order = s.checkout(1, "123 Test Avenue")
        self.assertEqual(s.cart(1), [])
        self.assertEqual(s.rows("SELECT StockQuantity FROM Inventory WHERE ProductID=?", product)[0][0],
                         stock - item["Quantity"])
        self.assertEqual(s.orders(1)[0]["ShippingAddress"], "123 Test Avenue")
        self.assertNotIn(order, [r["OrderID"] for r in s.orders(2)])
        with s.db:
            s.db.execute("UPDATE Products SET Price=Price+999 WHERE ProductID=?", (product,))
        self.assertEqual(s.order_items(order)[0]["UnitPrice"], item["Price"])

    def test_customer_sees_updated_order_status(self):
        s = self.store
        customer = 1
        order = s.checkout(customer, "123 Test Avenue")
        self.assertIn(order, [r["OrderID"] for r in s.orders()])

        s.status(order, "Shipped")

        statuses = {r["OrderID"]: r["Status"] for r in s.orders(customer)}
        self.assertEqual(statuses[order], "Shipped")

    def test_invalid_order_status_is_rejected(self):
        s = self.store
        customer = 1
        order = s.checkout(customer, "123 Test Avenue")

        with self.assertRaises(sqlite3.IntegrityError):
            s.status(order, "Invalid")

        statuses = {r["OrderID"]: r["Status"] for r in s.orders(customer)}
        self.assertEqual(statuses[order], "Placed")

    def test_checkout_rolls_back_after_partial_stock_update(self):
        s = self.store
        s.remove(1, 1)
        s.add(1, 12, 1)  # Lunch Box is checked before Notebook.
        s.add(1, 1, 999)
        def snapshot():
            return tuple(dict(row) for row in s.rows("SELECT * FROM Inventory ORDER BY ProductID")), s.cart(1), s.orders(1)
        before = snapshot()
        with self.assertRaisesRegex(ValueError, "Not enough stock for Notebook"):
            s.checkout(1, "123 Test Avenue")
        self.assertEqual(snapshot(), before)

    def test_catalog_and_reviews(self):
        s = self.store
        p = s.product(None, "Sample Widget", "A new demonstration product", "Demo", 279, 8)
        self.assertEqual(s.products("widget", "demo")[0]["StockQuantity"], 8)
        s.product(p, "Updated Widget", "New description", "Demo", 349, 5)
        self.assertEqual(s.products("widget")[0]["Price"], 349)
        s.review(1, p, 5, "A useful product.")
        self.assertEqual(s.reviews(p)[0]["Comment"], "A useful product.")
        with self.assertRaises(sqlite3.IntegrityError):
            s.review(1, p, 6, "Outside the rating range.")

if __name__ == "__main__":
    unittest.main()
