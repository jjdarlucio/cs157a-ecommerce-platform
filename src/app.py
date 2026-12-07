"""Tkinter presentation layer. Start from the project folder with: python3 run.py"""
import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sqlite3
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from store import Store

def money(cents):
    # Format stored integer cents as dollars without changing the stored value.
    return f"${cents // 100:,}.{cents % 100:02d}"

class App:
    def __init__(self, root, store):
        self.root, self.store = root, store
        root.title("Campus Shop | E-commerce Database")
        root.geometry("1000x655")
        root.minsize(780, 540)
        wrapper = ttk.Frame(root, padding=16)
        wrapper.pack(fill="both", expand=True)
        ttk.Label(wrapper, text="Campus Shop", font=("TkDefaultFont", 22, "bold")).pack(anchor="w")
        bar = ttk.Frame(wrapper, padding=(0, 10))
        bar.pack(fill="x")
        ttk.Label(bar, text="Customer / role").pack(side="left", padx=(0, 8))
        # Profile IDs determine which customer records the screens display.
        self.profiles = {"Administrator": None}
        self.profiles.update({r["Name"]: r["CustomerID"] for r in store.customers()})
        profile = ttk.Combobox(bar, values=list(self.profiles), state="readonly", width=25)
        profile.set(next(k for k,v in self.profiles.items() if v is not None))
        profile.pack(side="left")
        profile.bind("<<ComboboxSelected>>", lambda _: self.refresh())
        self.profile = profile
        ttk.Label(bar, text="Select a profile to try the customer or administrator workflow.").pack(side="left", padx=12)
        # Separate tabs group the shopping and administrator features.
        self.tabs = ttk.Notebook(wrapper)
        self.tabs.pack(fill="both", expand=True)
        self.catalog = self.tab("Product catalog")
        self.cart = self.tab("Shopping cart")
        self.orders = self.tab("Orders")
        self.admin = self.tab("Manage products")
        filters = ttk.Frame(self.catalog)
        filters.pack(fill="x", pady=(0, 8))
        ttk.Label(filters, text="Search").pack(side="left")
        self.search = ttk.Entry(filters, width=24)
        self.search.pack(side="left", padx=6)
        ttk.Label(filters, text="Category").pack(side="left", padx=(8, 0))
        self.category = ttk.Combobox(filters, width=18, state="readonly")
        self.category.pack(side="left", padx=6)
        ttk.Button(filters, text="Apply filters", command=lambda: self.perform(self.load_catalog)).pack(side="left")
        self.search.bind("<Return>", lambda _: self.perform(self.load_catalog))
        self.catalog_grid = self.grid(self.catalog, ("Product", "Description", "Category", "Price", "In stock"))
        self.catalog_bar = self.buttons(self.catalog, ("Add to cart", self.add), ("Read reviews", self.read_reviews),
                                        ("Write review", self.write_review))
        self.cart_grid = self.grid(self.cart, ("Product", "Quantity", "Price", "Subtotal"))
        self.total = ttk.Label(self.cart)
        self.total.pack(anchor="e", pady=8)
        self.buttons(self.cart, ("Change quantity", self.change), ("Remove item", self.remove),
                     ("Place order", self.checkout))
        self.order_grid = self.grid(self.orders, ("Order #", "Customer", "Date", "Status", "Total"))
        self.order_bar = self.buttons(self.orders, ("View details", self.order_details), ("Change status", self.status))
        self.admin_grid = self.grid(self.admin, ("Product", "Description", "Category", "Price", "Stock"))
        self.buttons(self.admin, ("New product", lambda: self.edit_product(False)),
                     ("Edit product / stock", lambda: self.edit_product(True)))
        self.refresh()

    @property
    def customer(self):
        # Administrator maps to None; customer names map to their database IDs.
        return self.profiles[self.profile.get()]

    def tab(self, title):
        # Each feature gets a frame inside the main tabbed interface.
        tab = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(tab, text=title)
        return tab

    @staticmethod
    def grid(parent, cols):
        # Use the same table layout and vertical scrollbar on each screen.
        frame = ttk.Frame(parent)
        frame.pack(expand=True, fill="both")
        tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=135 if col != "Description" else 275, minwidth=65)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return tree

    def buttons(self, parent, *actions):
        # Keep a reference to each button so role changes can enable or disable it.
        bar = ttk.Frame(parent)
        bar.pack(anchor="w", pady=(10, 0))
        result = {}
        for title, callback in actions:
            # Capture this callback in the lambda so every button keeps its own action.
            button = ttk.Button(bar, text=title, command=lambda f=callback: self.perform(f))
            button.pack(side="left", padx=(0, 8))
            result[title] = button
        return result

    def perform(self, fn):
        # Show a readable error instead of letting a database action stop the interface.
        try:
            fn()
        except (ValueError, sqlite3.Error) as exc:
            messagebox.showerror("Action could not be completed", str(exc), parent=self.root)

    @staticmethod
    def load(tree, items):
        # Replace the displayed rows, then restore the selection if that record remains.
        selected = tree.selection()
        tree.delete(*tree.get_children())
        for key, values in items:
            tree.insert("", "end", iid=key, values=values)
        if selected and tree.exists(selected[0]):
            tree.selection_set(selected[0])

    @staticmethod
    def selected(tree):
        # Table row IDs match database IDs, which identify the record to change.
        items = tree.selection()
        if not items:
            raise ValueError("Select a row first.")
        return int(items[0])

    def load_catalog(self):
        # Send search inputs to the application layer, then display the matching rows.
        if not self.catalog_grid.winfo_exists():
            return
        rows = self.store.products(self.search.get(), self.category.get())
        self.load(self.catalog_grid, ((p["ProductID"], self.product_values(p)) for p in rows))

    @staticmethod
    def product_values(p):
        # Choose the visible columns and format the price for the product tables.
        return p["ProductName"], p["Description"], p["Category"], money(p["Price"]), p["StockQuantity"]

    def refresh(self):
        # Reload saved records and enable controls for the selected role.
        customer = self.customer
        is_admin = customer is None
        if (is_admin and self.tabs.select() == str(self.cart)
                or not is_admin and self.tabs.select() == str(self.admin)):
            self.tabs.select(self.catalog)
        # These controls organize the local demo roles; they are not a password system.
        self.tabs.tab(self.cart, state="disabled" if is_admin else "normal")
        self.tabs.tab(self.admin, state="normal" if is_admin else "disabled")
        for name in ("Add to cart", "Write review"):
            self.catalog_bar[name].configure(state="disabled" if is_admin else "normal")
        self.order_bar["Change status"].configure(state="normal" if is_admin else "disabled")
        products = self.store.products()
        self.category.configure(values=["", *sorted({p["Category"] for p in products})])
        self.load_catalog()
        cart = self.store.cart(customer) if not is_admin else []
        self.load(self.cart_grid, ((r["ProductID"], (r["ProductName"], r["Quantity"], money(r["Price"]),
                                                   money(r["Subtotal"]))) for r in cart))
        # Calculate the displayed total from the newly loaded cart, not old screen values.
        self.total.configure(text=f"Cart total: {money(sum(r['Subtotal'] for r in cart))}")
        self.load(self.order_grid, ((o["OrderID"], (o["OrderID"], o["Name"], o["OrderDate"],
                                                    o["Status"], money(o["Total"]))) for o in self.store.orders(customer)))
        self.load(self.admin_grid, ((p["ProductID"], self.product_values(p)) for p in products) if is_admin else [])

    def add(self):
        # Ask for a whole quantity and save it only if the user does not cancel.
        p = self.selected(self.catalog_grid)
        qty = simpledialog.askinteger("Add to cart", "Quantity:", initialvalue=1, minvalue=1, parent=self.root)
        if qty is not None:
            self.store.add(self.customer, p, qty)
            self.refresh()
            self.tabs.select(self.cart)

    def change(self):
        # Start with the current quantity, then save the replacement through Store.
        p = self.selected(self.cart_grid)
        qty = simpledialog.askinteger("Change quantity", "New quantity:", minvalue=1,
                                      initialvalue=self.cart_grid.item(str(p), "values")[1], parent=self.root)
        if qty is not None:
            self.store.quantity(self.customer, p, qty)
            self.refresh()

    def remove(self):
        # Require confirmation before deleting the selected cart line.
        p = self.selected(self.cart_grid)
        if messagebox.askyesno("Remove item", "Remove the selected product from this cart?", parent=self.root):
            self.store.remove(self.customer, p)
            self.refresh()

    def checkout(self):
        # Confirm the address, then let Store complete the order transaction.
        current = self.store.rows("SELECT ShippingAddress FROM Customers WHERE CustomerID = ?", self.customer)[0]
        address = simpledialog.askstring("Place order", "Confirm your shipping address:",
                                         initialvalue=current[0], parent=self.root)
        if address is not None:
            order = self.store.checkout(self.customer, address)
            self.refresh()
            self.tabs.select(self.orders)
            self.order_grid.selection_set(str(order))
            messagebox.showinfo("Order placed", f"Order #{order} was placed.", parent=self.root)

    def read_reviews(self):
        # Combine reviewer names, ratings, dates, and comments for a read-only window.
        p = self.selected(self.catalog_grid)
        lines = [f"{r['Rating']}/5  |  {r['Name']}  |  {r['ReviewDate']}\n{r['Comment']}"
                 for r in self.store.reviews(p)]
        self.detail_window("Customer reviews", "\n\n".join(lines) or "No reviews for this product yet.")

    def write_review(self):
        # The form callback passes the current customer and product IDs to Store.
        p = self.selected(self.catalog_grid)
        def save(rating, comment):
            self.store.review(self.customer, p, int(rating), comment)
            self.read_reviews()
        self.form("Write review", [("Rating", "5", ("1", "2", "3", "4", "5")),
                                   ("Comment", "", None)], save)

    def order_details(self):
        # Show the saved shipping address and purchase prices for the selected order.
        order = self.selected(self.order_grid)
        header = next(o for o in self.store.orders(self.customer) if o["OrderID"] == order)
        items = [f"{r['ProductName']}: {r['Quantity']} × {money(r['UnitPrice'])}" for r in self.store.order_items(order)]
        self.detail_window(f"Order #{order}", f"Ship to: {header['ShippingAddress']}\nStatus: {header['Status']}\n\n"
                           + "\n".join(items) + f"\n\nTotal: {money(header['Total'])}")

    def status(self):
        # Offer only the three order statuses permitted by the database constraint.
        order = self.selected(self.order_grid)
        self.form("Change order status", [("Status", self.order_grid.item(str(order), "values")[3],
                                          ("Placed", "Shipped", "Delivered"))],
                  lambda status: self.store.status(order, status))

    def edit_product(self, editing):
        # Reuse one form for a new product or the selected existing product.
        product = self.selected(self.admin_grid) if editing else None
        row = next((r for r in self.store.products() if r["ProductID"] == product), None)
        vals = (row["ProductName"], row["Description"], row["Category"],
                f"{Decimal(row['Price']) / 100:.2f}", row["StockQuantity"]) if row else ("", "", "", "0.00", "0")
        def save(name, description, category, price, stock):
            try:
                # Convert dollars to whole cents before saving to avoid rounding errors.
                dollars = Decimal(price)
                cents = dollars * 100
                if not cents.is_finite() or not 0 <= cents <= 100_000_000 or cents != cents.to_integral_value():
                    raise ValueError
                stock = int(stock)
                if not 0 <= stock <= 1_000_000:
                    raise ValueError
            except (InvalidOperation, ValueError):
                raise ValueError("Enter a valid dollar price (two decimal places) and a whole stock quantity.") from None
            self.store.product(product, name, description, category, int(cents), stock)
        fields = [(name, value, None) for name, value in zip(
            ("Product name", "Description", "Category", "Price in dollars", "Stock quantity"), vals)]
        self.form("Edit product" if editing else "New product", fields, save)

    def detail_window(self, title, content):
        # Disable editing because this window displays saved information only.
        win = tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        frame = ttk.Frame(win, padding=12)
        frame.pack(fill="both", expand=True)
        box = tk.Text(frame, width=58, height=16, wrap="word")
        scroll = ttk.Scrollbar(frame, command=box.yview)
        box.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        box.pack(fill="both", expand=True)
        box.insert("1.0", content)
        box.configure(state="disabled")

    def form(self, title, fields, save):
        # Reuse one form builder for reviews, products, and order status changes.
        win = tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        win.grab_set()
        frame = ttk.Frame(win, padding=15)
        frame.pack(fill="both", expand=True)
        variables = []
        for i, (label, value, options) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky="w", padx=(0, 10), pady=5)
            var = tk.StringVar(win, value=str(value))
            variables.append(var)
            widget = (ttk.Combobox(frame, textvariable=var, values=options, state="readonly", width=30)
                      if options else ttk.Entry(frame, textvariable=var, width=33))
            widget.grid(row=i, column=1, sticky="ew", pady=5)
            if i == 0:
                widget.focus_set()
        def submit():
            # Keep the form open when validation fails so the user can correct the input.
            try:
                save(*(var.get() for var in variables))
            except (ValueError, sqlite3.Error) as exc:
                messagebox.showerror("Check your input", str(exc), parent=win)
                return
            win.destroy()
            self.refresh()
        ttk.Button(frame, text="Save", command=submit).grid(row=len(fields), column=1, sticky="e", pady=(10, 0))
        win.bind("<Return>", lambda _: submit())
        win.bind("<Escape>", lambda _: win.destroy())

def main():
    # Read an optional database path; otherwise use data/ecommerce.db in this project.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default=Path(__file__).resolve().parents[1] / "data" / "ecommerce.db", help="SQLite file to open")
    args = parser.parse_args()
    root = tk.Tk()
    try:
        # SQLite needs write access to the file AND its parent for journal files.
        Path(args.database).parent.mkdir(parents=True, exist_ok=True)
        store = Store(args.database)
    except (sqlite3.Error, OSError) as exc:
        messagebox.showerror("Database unavailable",
            f"Could not initialize the database: {exc}\n\n"
            "Check the database path, folder permissions, and the db/ SQL files.",
            parent=root)
        root.destroy()
        return 1
    try:
        App(root, store)
        root.mainloop()
    except (sqlite3.Error, OSError) as exc:
        messagebox.showerror("Database error", str(exc), parent=root)
        root.destroy()
        return 1
    finally:
        # Release the database connection when the window closes or startup fails.
        store.db.close()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
