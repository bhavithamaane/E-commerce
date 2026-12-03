E-Commerce Sales Analysis and Product Recommendation Dashboard
=============================================================

Overview
--------
Analytics, data-structure, and visualization backend for analyzing e-commerce
sales performance, managing products and orders, and recommending products
by category and popularity.

Project Structure
-----------------
E-commerce/
├── data/
│   ├── products.csv
│   └── sales.csv
├── modules/
│   ├── binary_search.py       # Manual Binary Search by product_id
│   ├── calculation.py         # Completed revenue, AOV, MoM growth, summaries
│   ├── data_loader.py         # CSV loading, validation, and preprocessing
│   ├── database.py            # SQLite persistence & CSV sync
│   ├── order_manager.py       # Order CRUD & Queue-based pending order processing
│   ├── product_manager.py     # Product CRUD & Stack-based undo history
│   ├── queue.py               # Manual FIFO Queue data structure
│   ├── quick_sort.py          # Manual Quick Sort by quantity sold
│   ├── recommendation.py      # Category + popularity recommendation engine
│   └── stack.py               # Manual LIFO Stack data structure
├── tests/
│   ├── test_calculations.py   # Unit tests for KPI and revenue calculations
│   └── tests_algorithms.py    # Unit tests for search, sort, stack, queue, recs
├── visualizations/
│   └── charts.py              # Matplotlib charts (monthly, category, top 10)
└── README.txt

Dataset Schema
--------------
products.csv:
    product_id, product_name, category, price, stock, rating

sales.csv:
    order_id, product_id, quantity, order_date, status, sales_price

Notes:
- Pending and Cancelled orders are excluded from completed-sales revenue,
  Average Order Value (AOV), monthly sales growth, and top-selling calculations.

Running Unit Tests
------------------
From the project root directory (E-commerce/):

    python -m unittest discover -s tests -p "test*.py"