# 10-minute presentation outline

| Time | Slide or demonstration | Presenter |
|---|---|---|
| 0:00–1:00 | Introduce Campus Shop and its customer and administrator workflows. | Moke |
| 1:00–3:00 | Show the three layers and the ER diagram. Explain why cart and order lines need two-part keys. | Joshua |
| 3:00–5:00 | Search the catalog, view a review, and submit a new review. | Moke |
| 5:00–7:00 | Add a product, view the cart, change a quantity, and remove a line. Point out the four SQL operations. | Joshua |
| 7:00–9:00 | Try checkout with too much stock requested, then correct the quantity and place an order. Switch to Administrator to change its status. | Hugh |
| 9:00–10:00 | Explain the tests, seeded records, and local demo scope. | Hugh |

Start with a clean database copy (for example, `python3 app.py --database demo-run.db` using a filename that does not already exist). If a profile has only one line in its cart, add another product before demonstrating removal so there is still an item to check out.
