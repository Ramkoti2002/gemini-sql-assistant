DATABASE_SCHEMA = """
Database type: SQLite

Table: customers
- customer_id INTEGER PRIMARY KEY
- first_name TEXT
- last_name TEXT
- email TEXT
- city TEXT

Table: products
- product_id INTEGER PRIMARY KEY
- product_name TEXT
- category TEXT
- price REAL
- stock_quantity INTEGER

Table: orders
- order_id INTEGER PRIMARY KEY
- customer_id INTEGER
- order_date DATE
- status TEXT
- total_amount REAL

Table: order_items
- order_item_id INTEGER PRIMARY KEY
- order_id INTEGER
- product_id INTEGER
- quantity INTEGER
- unit_price REAL

Relationships:
- orders.customer_id references customers.customer_id
- order_items.order_id references orders.order_id
- order_items.product_id references products.product_id
"""