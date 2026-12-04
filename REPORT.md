# E-commerce Platform Database System — Project Report

**CS 157A | Moke Wu, Joshua Darlucio, and Hugh Nguyen**

We built Campus Shop, a desktop app that models basic online shopping. Customers can browse products, manage a cart, place orders, and leave reviews. Administrators can manage product information and inventory and update order statuses. The application uses fictional data and does not process payments.

## Architecture

The **presentation layer** (`app.py`) uses Tkinter to display screens, collect user input, and show results. The **application layer** (`store.py`) runs the workflow rules and sends parameterized SQL through Python's `sqlite3` connector. The **data layer** is the SQLite database, with tables, constraints, and sample records defined by `schema.sql` and `seed.sql`. There is no ORM. For example, when a customer places an order, the cart screen passes the customer and shipping address to the application layer, which validates stock and records the order in a single SQLite transaction.

## ER diagram and relational schema

![Lecture-style conceptual ER diagram](design/ecommerce-er-diagram-lecture-white-arial.png)

The diagram uses rectangles for entities, ovals for attributes, and diamonds for relationships. CartItems and OrderItems become separate tables when the many-to-many relationships are translated into SQLite. Inventory gets its key from its relationship with Products. A product can have at most one inventory record; the app creates it together with the product.

| Table | Columns | Keys and relationships |
|---|---|---|
| Products | ProductID, ProductName, Description, Category, Price | PK: ProductID |
| Customers | CustomerID, Name, Email, ShippingAddress | PK: CustomerID; Email is unique |
| Inventory | ProductID, StockQuantity | PK and FK: ProductID → Products |
| ShoppingCarts | CartID, CustomerID, CreatedDate | PK: CartID; FK: CustomerID → Customers |
| CartItems | CartID, ProductID, Quantity | PK: (CartID, ProductID); FKs to ShoppingCarts and Products |
| Orders | OrderID, CustomerID, OrderDate, Status, ShippingAddress | PK: OrderID; FK: CustomerID → Customers |
| OrderItems | OrderID, ProductID, Quantity, UnitPrice | PK: (OrderID, ProductID); FKs to Orders and Products |
| Reviews | ReviewID, CustomerID, ProductID, Rating, Comment, ReviewDate | PK: ReviewID; FKs to Customers and Products |

IDs, quantities, ratings, and prices use integers. Prices are stored in cents to avoid rounding errors. Dates use ISO-format text. All columns require values: generated integer primary keys supply their own IDs, and every other field has a `NOT NULL` constraint. Foreign keys are enforced on the app's SQLite connection. Checks reject invalid ratings, nonpositive item quantities, negative stock, negative prices, and unsupported order statuses. The initial database contains 15 sample rows in each of the eight tables.

Under the app's business rules, the tables are in **BCNF**: the determinant of every nontrivial functional dependency is a candidate key or contains one. The entity IDs determine the attributes of their respective tables; unique Email is also a candidate key in Customers. In CartItems and OrderItems, neither part of the composite key determines the line-item attributes on its own. The combination identifies the quantity and, for OrderItems, the price at purchase. A product's current price does not determine its historical unit price. Likewise, an order records the address used for that order, which can differ from the customer's current address.

## Users and functional requirements

Users run the desktop app and choose a demo customer or administrator profile from the drop-down. Customers see the cart and order history for their selected profile. Administrators can view all orders and use the product and inventory management screen. This is a local demonstration of two roles; profile selection is not a sign-in system.

| Feature and user | Process and input | Result and SQL |
|---|---|---|
| Browse or search products — both roles | Open the catalog; enter optional search text or choose a category. | Displays matching names, descriptions, prices, and stock. `SELECT` |
| View or add a review — customer | Select a product. Read existing reviews, or supply a rating from 1 to 5 and a comment. | Shows reviews or saves and displays the new rating and comment. `SELECT`, `INSERT` |
| Add an item — customer | Select a product and enter a positive quantity. The app uses the customer's most recent cart or creates one if needed. | Shows the new cart line and total. Adding the same product again increases its quantity. `SELECT`, `INSERT`, `UPDATE` |
| View, update, or remove a cart item — customer | Open the cart, select a line, then enter a new quantity or confirm removal. | Displays cart lines and totals and refreshes them after any edit. `SELECT`, `UPDATE`, `DELETE` |
| Checkout — customer | Confirm a shipping address. The app checks the cart and attempts to reserve stock for every line. | On success, saves an order and its items, reduces stock, clears the cart, and shows the order number. If stock is insufficient, rolls back the changes and shows an error. `SELECT`, `INSERT`, `UPDATE`, `DELETE` |
| View order history or details — both roles | Open Orders and select an order for details. | Displays status, shipping address, quantities, prices at purchase, and total. `SELECT` |
| Manage products and stock — administrator | Create or select a product; enter its name, description, category, price, and stock quantity. | Saves catalog and inventory information together and refreshes the list. `INSERT`, `UPDATE` |
| Change order status — administrator | Select an order and choose Placed, Shipped, or Delivered. | Persists the new status, which appears in the customer's order history. `UPDATE` |

## Verification and limits

The automated tests cover all eight tables and the 15-row minimum, absence of NULLs, foreign-key integrity, invalid inputs, scoped cart and order reads, cart CRUD, product updates, reviews, and successful and failed checkout. A rollback test starts updating stock for one item before another item fails, then checks that the original stock, cart, and order records are intact. The sample counts apply to the starting database; removing items and checking out can reduce the current count of cart lines.

This version is designed for a local classroom demonstration. It does not implement login credentials, payment processing, or shipping services.
