-- Realistic fictional store data: 15 complete records per table.
-- Customer identities and street addresses are invented, not verified real people or residences.
-- example.com email addresses are reserved for examples. Prices are integer cents.

INSERT INTO Products (ProductID, ProductName, Description, Category, Price) VALUES
    (1, 'Notebook', 'College-ruled notebook with 100 perforated sheets, a durable navy cover, and a double-wire binding that lies flat.', 'Office', 649),
    (2, 'Desk Lamp', 'Adjustable LED desk lamp with three brightness levels, a flexible neck, and a compact base for a study desk.', 'Electronics', 799),
    (3, 'Wireless Mouse', 'Compact wireless optical mouse with a USB receiver, silent buttons, and an adjustable cursor speed. Requires one AA battery.', 'Electronics', 949),
    (4, 'Water Bottle', '24-ounce stainless steel water bottle with double-wall insulation, a screw-top lid, and a powder-coated finish.', 'Travel', 1099),
    (5, 'Canvas Tote', 'Reusable cotton canvas tote with reinforced shoulder straps and an interior pocket for keys or a phone.', 'Travel', 1249),
    (6, 'USB Cable', 'Six-foot braided USB-C charging cable with reinforced connectors for everyday phone and tablet charging.', 'Electronics', 1399),
    (7, 'Travel Mug', '16-ounce insulated travel mug with a sliding splash-resistant lid and a narrow base that fits most cup holders.', 'Travel', 1549),
    (8, 'Backpack', '20-liter commuter backpack with a padded 15-inch laptop sleeve, water-bottle pockets, and a front organizer compartment.', 'Travel', 1699),
    (9, 'Pencil Set', 'Set of twelve pre-sharpened graphite pencils with latex-free erasers, supplied in a reusable storage sleeve.', 'Office', 1849),
    (10, 'Phone Stand', 'Foldable aluminum phone stand with adjustable viewing angles and rubber pads that protect the device and desk.', 'Electronics', 1999),
    (11, 'Desk Mat', 'Extended fabric desk mat with stitched edges and a nonslip rubber base, sized for a keyboard and mouse.', 'Office', 2149),
    (12, 'Lunch Box', 'Insulated lunch box with a washable lining, zippered utensil pocket, and a padded carry handle.', 'Travel', 2299),
    (13, 'Book Light', 'Rechargeable clip-on reading light with warm and cool light settings, a flexible arm, and a padded book clip.', 'Electronics', 2449),
    (14, 'Headphones', 'Lightweight wired over-ear headphones with an adjustable headband, padded ear cups, and a 3.5 mm audio connector.', 'Electronics', 2599),
    (15, 'Planner', 'Undated weekly planner with monthly overview pages, goal sections, and a ribbon bookmark for flexible scheduling.', 'Office', 2749);

INSERT INTO Customers (CustomerID, Name, Email, ShippingAddress) VALUES
    (1, 'Elena Martinez', 'elena.martinez@example.com', '1846 Willowcrest Lane, San Jose, CA 95126'),
    (2, 'Marcus Chen', 'marcus.chen@example.com', '725 Cedarbrook Avenue, Sunnyvale, CA 94086'),
    (3, 'Priya Shah', 'priya.shah@example.com', '3908 Juniper Glen Drive, Fremont, CA 94538'),
    (4, 'Jordan Brooks', 'jordan.brooks@example.com', '216 Maple Hollow Court, Santa Clara, CA 95050'),
    (5, 'Sofia Nguyen', 'sofia.nguyen@example.com', '1473 Alderfield Way, Milpitas, CA 95035'),
    (6, 'Daniel Kim', 'daniel.kim@example.com', '682 Birchstone Terrace, Campbell, CA 95008'),
    (7, 'Amara Okafor', 'amara.okafor@example.com', '2519 Oakridge Meadow Lane, San Jose, CA 95123'),
    (8, 'Lucas Rivera', 'lucas.rivera@example.com', '934 Copperleaf Street, Mountain View, CA 94040'),
    (9, 'Hannah Patel', 'hannah.patel@example.com', '1658 Fernwood Crossing, Cupertino, CA 95014'),
    (10, 'Noah Wilson', 'noah.wilson@example.com', '408 Sycamore Ridge Road, Los Gatos, CA 95032'),
    (11, 'Isabella Garcia', 'isabella.garcia@example.com', '3107 Redwood Hollow Drive, Union City, CA 94587'),
    (12, 'Ethan Park', 'ethan.park@example.com', '578 Aspenbrook Place, Newark, CA 94560'),
    (13, 'Maya Thompson', 'maya.thompson@example.com', '1924 Laurelstone Avenue, Hayward, CA 94544'),
    (14, 'Adrian Flores', 'adrian.flores@example.com', '863 Pinecrest Meadow Way, Morgan Hill, CA 95037'),
    (15, 'Chloe Bennett', 'chloe.bennett@example.com', '2375 Silverleaf Court, San Jose, CA 95118');

INSERT INTO Inventory (ProductID, StockQuantity) VALUES
    (1, 11),
    (2, 12),
    (3, 13),
    (4, 14),
    (5, 15),
    (6, 16),
    (7, 17),
    (8, 18),
    (9, 19),
    (10, 20),
    (11, 21),
    (12, 22),
    (13, 23),
    (14, 24),
    (15, 25);

INSERT INTO ShoppingCarts (CartID, CustomerID, CreatedDate) VALUES
    (1, 1, '2026-11-01'),
    (2, 2, '2026-11-02'),
    (3, 3, '2026-11-03'),
    (4, 4, '2026-11-04'),
    (5, 5, '2026-11-05'),
    (6, 6, '2026-11-06'),
    (7, 7, '2026-11-07'),
    (8, 8, '2026-11-08'),
    (9, 9, '2026-11-09'),
    (10, 10, '2026-11-10'),
    (11, 11, '2026-11-11'),
    (12, 12, '2026-11-12'),
    (13, 13, '2026-11-13'),
    (14, 14, '2026-11-14'),
    (15, 15, '2026-11-15');

INSERT INTO CartItems (CartID, ProductID, Quantity) VALUES
    (1, 1, 2),
    (2, 2, 3),
    (3, 3, 1),
    (4, 4, 2),
    (5, 5, 3),
    (6, 6, 1),
    (7, 7, 2),
    (8, 8, 3),
    (9, 9, 1),
    (10, 10, 2),
    (11, 11, 3),
    (12, 12, 1),
    (13, 13, 2),
    (14, 14, 3),
    (15, 15, 1);

INSERT INTO Orders (OrderID, CustomerID, OrderDate, Status, ShippingAddress) VALUES
    (1, 1, '2026-11-01', 'Delivered', '1846 Willowcrest Lane, San Jose, CA 95126'),
    (2, 2, '2026-11-02', 'Delivered', '725 Cedarbrook Avenue, Sunnyvale, CA 94086'),
    (3, 3, '2026-11-03', 'Delivered', '3908 Juniper Glen Drive, Fremont, CA 94538'),
    (4, 4, '2026-11-04', 'Delivered', '216 Maple Hollow Court, Santa Clara, CA 95050'),
    (5, 5, '2026-11-05', 'Delivered', '1473 Alderfield Way, Milpitas, CA 95035'),
    (6, 6, '2026-11-06', 'Delivered', '682 Birchstone Terrace, Campbell, CA 95008'),
    (7, 7, '2026-11-07', 'Delivered', '2519 Oakridge Meadow Lane, San Jose, CA 95123'),
    (8, 8, '2026-11-08', 'Delivered', '934 Copperleaf Street, Mountain View, CA 94040'),
    (9, 9, '2026-11-09', 'Delivered', '1658 Fernwood Crossing, Cupertino, CA 95014'),
    (10, 10, '2026-11-10', 'Delivered', '408 Sycamore Ridge Road, Los Gatos, CA 95032'),
    (11, 11, '2026-11-11', 'Delivered', '3107 Redwood Hollow Drive, Union City, CA 94587'),
    (12, 12, '2026-11-12', 'Delivered', '578 Aspenbrook Place, Newark, CA 94560'),
    (13, 13, '2026-11-13', 'Delivered', '1924 Laurelstone Avenue, Hayward, CA 94544'),
    (14, 14, '2026-11-14', 'Delivered', '863 Pinecrest Meadow Way, Morgan Hill, CA 95037'),
    (15, 15, '2026-11-15', 'Delivered', '2375 Silverleaf Court, San Jose, CA 95118');

INSERT INTO OrderItems (OrderID, ProductID, Quantity, UnitPrice) VALUES
    (1, 1, 1, 649),
    (2, 2, 1, 799),
    (3, 3, 1, 949),
    (4, 4, 1, 1099),
    (5, 5, 1, 1249),
    (6, 6, 1, 1399),
    (7, 7, 1, 1549),
    (8, 8, 1, 1699),
    (9, 9, 1, 1849),
    (10, 10, 1, 1999),
    (11, 11, 1, 2149),
    (12, 12, 1, 2299),
    (13, 13, 1, 2449),
    (14, 14, 1, 2599),
    (15, 15, 1, 2749);

INSERT INTO Reviews (ReviewID, CustomerID, ProductID, Rating, Comment, ReviewDate) VALUES
    (1, 1, 1, 4, 'The notebook lies flat while I take notes, and the perforated pages tear out cleanly.', '2026-11-03'),
    (2, 2, 2, 5, 'The lowest brightness works well for evening reading without lighting up the entire room.', '2026-11-04'),
    (3, 3, 3, 3, 'Comfortable for lectures, though the scroll wheel is louder than I expected.', '2026-11-05'),
    (4, 4, 4, 4, 'Keeps my water cold through afternoon classes, and the lid has not leaked in my bag.', '2026-11-06'),
    (5, 5, 5, 5, 'The straps feel sturdy even when I carry groceries and a couple of textbooks.', '2026-11-07'),
    (6, 6, 6, 3, 'Charges my phone reliably. The braided cable is a little stiff when packed tightly.', '2026-11-08'),
    (7, 7, 7, 4, 'Fits my car cup holder and keeps coffee warm during my commute.', '2026-11-09'),
    (8, 8, 8, 5, 'The laptop sleeve fits my computer, and the side pocket holds my water bottle securely.', '2026-11-10'),
    (9, 9, 9, 3, 'The pencils write smoothly, but the erasers wear down fairly quickly.', '2026-11-11'),
    (10, 10, 10, 4, 'Stable on my desk and easy to fold into a pocket when I leave campus.', '2026-11-12'),
    (11, 11, 11, 5, 'My mouse moves smoothly across it, and the stitched edges have held up well.', '2026-11-13'),
    (12, 12, 12, 3, 'Enough room for lunch and an ice pack. I wish the utensil pocket were larger.', '2026-11-14'),
    (13, 13, 13, 4, 'The warm setting is easy on my eyes, and the clip stays attached to my textbook.', '2026-11-15'),
    (14, 14, 14, 5, 'Comfortable for a long study session, and the cable reaches my laptop without pulling.', '2026-11-16'),
    (15, 15, 15, 3, 'The weekly layout is useful, but I would prefer more space for weekend plans.', '2026-11-17');
