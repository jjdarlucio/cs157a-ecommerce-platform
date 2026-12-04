PRAGMA foreign_keys = ON;

-- Prices are integer cents; dates are ISO 8601 text.
CREATE TABLE Products (
    ProductID INTEGER PRIMARY KEY,
    ProductName TEXT NOT NULL CHECK (length(trim(ProductName)) > 0),
    Description TEXT NOT NULL,
    Category TEXT NOT NULL CHECK (length(trim(Category)) > 0),
    Price INTEGER NOT NULL CHECK (typeof(Price) = 'integer' AND Price >= 0)
);
CREATE TABLE Customers (
    CustomerID INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    ShippingAddress TEXT NOT NULL
);
CREATE TABLE Inventory (
    ProductID INTEGER PRIMARY KEY REFERENCES Products(ProductID),
    StockQuantity INTEGER NOT NULL CHECK (typeof(StockQuantity) = 'integer' AND StockQuantity >= 0)
);
CREATE TABLE ShoppingCarts (
    CartID INTEGER PRIMARY KEY,
    CustomerID INTEGER NOT NULL REFERENCES Customers(CustomerID),
    CreatedDate TEXT NOT NULL
);
CREATE TABLE CartItems (
    CartID INTEGER NOT NULL REFERENCES ShoppingCarts(CartID),
    ProductID INTEGER NOT NULL REFERENCES Products(ProductID),
    Quantity INTEGER NOT NULL CHECK (typeof(Quantity) = 'integer' AND Quantity > 0),
    PRIMARY KEY (CartID, ProductID)
);
CREATE TABLE Orders (
    OrderID INTEGER PRIMARY KEY,
    CustomerID INTEGER NOT NULL REFERENCES Customers(CustomerID),
    OrderDate TEXT NOT NULL,
    Status TEXT NOT NULL CHECK (Status IN ('Placed', 'Shipped', 'Delivered')),
    ShippingAddress TEXT NOT NULL
);
CREATE TABLE OrderItems (
    OrderID INTEGER NOT NULL REFERENCES Orders(OrderID),
    ProductID INTEGER NOT NULL REFERENCES Products(ProductID),
    Quantity INTEGER NOT NULL CHECK (typeof(Quantity) = 'integer' AND Quantity > 0),
    UnitPrice INTEGER NOT NULL CHECK (typeof(UnitPrice) = 'integer' AND UnitPrice >= 0),
    PRIMARY KEY (OrderID, ProductID)
);
CREATE TABLE Reviews (
    ReviewID INTEGER PRIMARY KEY,
    CustomerID INTEGER NOT NULL REFERENCES Customers(CustomerID),
    ProductID INTEGER NOT NULL REFERENCES Products(ProductID),
    Rating INTEGER NOT NULL CHECK (typeof(Rating) = 'integer' AND Rating BETWEEN 1 AND 5),
    Comment TEXT NOT NULL CHECK (length(trim(Comment)) > 0),
    ReviewDate TEXT NOT NULL
);

CREATE INDEX carts_by_customer ON ShoppingCarts(CustomerID, CartID);
CREATE INDEX orders_by_customer ON Orders(CustomerID, OrderID);
CREATE INDEX reviews_by_product ON Reviews(ProductID);
