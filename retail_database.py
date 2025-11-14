import mysql.connector
import pandas as pd
from datetime import datetime, timedelta
import random

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="retail_analytics"
    )

def insert_sample_data():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM sales")
    cursor.execute("DELETE FROM inventory")
    cursor.execute("DELETE FROM products")
    cursor.execute("DELETE FROM customers")
    
    products = [
        ('Laptop', 'Electronics', 999.99, 650.00),
        ('Smartphone', 'Electronics', 699.99, 450.00),
        ('Headphones', 'Electronics', 149.99, 80.00),
        ('T-Shirt', 'Clothing', 24.99, 12.00),
        ('Jeans', 'Clothing', 59.99, 30.00),
        ('Coffee', 'Food', 12.99, 5.00),
        ('Chocolate', 'Food', 8.99, 3.50)
    ]
    
    cursor.executemany(
        "INSERT INTO products (product_name, category, price, cost) VALUES (%s, %s, %s, %s)",
        products
    )
    
    customers = [
        ('Marcellas Indeje', 'marcellas@gmail.com', 'North', '2024-01-15'),
        ('Kyle Bradley', 'kbrad@gmail.com', 'South', '2024-02-20'),
        ('Ikoma Beck', 'beck@gmail.com', 'East', '2024-01-10'),
        ('Dan Marcel', 'dmarcel@gmail.com', 'West', '2024-03-05'),
        ('Tom Brown', 'Tom@gmail.com', 'North', '2024-02-28')
    ]
    
    cursor.executemany(
        "INSERT INTO customers (customer_name, email, region, signup_date) VALUES (%s, %s, %s, %s)",
        customers
    )
    
    for product_id in range(1, 8):
        cursor.execute(
            "INSERT INTO inventory (product_id, stock_quantity, last_restock_date) VALUES (%s, %s, %s)",
            (product_id, random.randint(50, 200), '2024-11-01')
        )
    
    conn.commit()
    print("✅ Sample products, customers, and inventory inserted!")
    
    insert_sample_sales(cursor, conn)
    
    conn.close()

def insert_sample_sales(cursor, conn):
    start_date = datetime.now() - timedelta(days=30)
    
    for i in range(100):  # Create 100 sales records
        sale_date = start_date + timedelta(days=random.randint(0, 30))
        customer_id = random.randint(1, 5)
        product_id = random.randint(1, 7)
        quantity = random.randint(1, 3)
        
        cursor.execute("SELECT price FROM products WHERE product_id = %s", (product_id,))
        unit_price = cursor.fetchone()[0]
        total_amount = quantity * unit_price
        
        cursor.execute(
            "INSERT INTO sales (sale_date, customer_id, product_id, quantity, unit_price, total_amount) VALUES (%s, %s, %s, %s, %s, %s)",
            (sale_date.date(), customer_id, product_id, quantity, unit_price, total_amount)
        )
    
    conn.commit()
    print("✅ 100 sample sales transactions inserted!")

insert_sample_data()