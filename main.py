import sqlite3
from datetime import datetime

def create_database(conn):
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL
    );
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE
    );
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        order_date DATE NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    );
    ''')
    conn.commit()

def insert_sample_data(cursor):
    products = [
        ('iPhone 15', 'смартфони', 35000.0),
        ('Samsung Galaxy S24', 'смартфони', 32000.0),
        ('MacBook Air M3', 'ноутбуки', 55000.0),
        ('Lenovo Legion', 'ноутбуки', 42000.0),
        ('iPad Air', 'планшети', 26000.0)
    ]
    cursor.executemany("INSERT INTO products (name, category, price) VALUES (?, ?, ?);", products)
    
    customers = [
        ('Іван', 'Петренко', 'ivan.p@example.com'),
        ('Марія', 'Коваленко', 'maria.k@example.com'),
        ('Олександр', 'Шевченко', 'alex.s@example.com')
    ]
    cursor.executemany("INSERT INTO customers (first_name, last_name, email) VALUES (?, ?, ?);", customers)
    
    orders = [
        (1, 1, 1, datetime.now().strftime('%Y-%m-%d')),
        (1, 3, 1, datetime.now().strftime('%Y-%m-%d')),
        (2, 3, 1, datetime.now().strftime('%Y-%m-%d')),
        (3, 2, 2, datetime.now().strftime('%Y-%m-%d'))
    ]
    cursor.executemany("INSERT INTO orders (customer_id, product_id, quantity, order_date) VALUES (?, ?, ?, ?);", orders)

def show_total_sales(cursor):
    query = """
    SELECT SUM(o.quantity * p.price) AS total_sales
    FROM orders o
    JOIN products p ON o.product_id = p.product_id;
    """
    cursor.execute(query)
    res = cursor.fetchone()[0]
    print(f"\n[+] Сумарний обсяг продажів: {res if res else 0:.2f} грн.")

def show_orders_per_customer(cursor):
    query = """
    SELECT c.first_name, c.last_name, COUNT(o.order_id) AS order_count
    FROM customers c
    INNER JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.customer_id;
    """
    cursor.execute(query)
    print("\n[+] Кількість замовлень на кожного клієнта:")
    for row in cursor.fetchall():
        print(f" - {row[0]} {row[1]}: {row[2]} замовл.")

def show_average_order_value(cursor):
    query = """
    SELECT AVG(o.quantity * p.price) AS avg_check
    FROM orders o
    JOIN products p ON o.product_id = p.product_id;
    """
    cursor.execute(query)
    res = cursor.fetchone()[0]
    print(f"\n[+] Середній чек замовлення: {res if res else 0:.2f} грн.")

def show_most_popular_category(cursor):
    query = """
    SELECT p.category, SUM(o.quantity) AS total_qty
    FROM orders o
    JOIN products p ON o.product_id = p.product_id
    GROUP BY p.category
    ORDER BY total_qty DESC
    LIMIT 1;
    """
    cursor.execute(query)
    res = cursor.fetchone()
    if res:
        print(f"\n[+] Найбільш популярна категорія: '{res[0]}' (продано {res[1]} шт.)")

def show_products_count_per_category(cursor):
    query = """
    SELECT category, COUNT(*) AS items_count
    FROM products
    GROUP BY category;
    """
    cursor.execute(query)
    print("\n[+] Кількість товарів у кожній категорії (в асортименті):")
    for row in cursor.fetchall():
        print(f" - {row[0]}: {row[1]} найменувань")

def update_smartphone_prices(cursor):
    query = """
    UPDATE products
    SET price = price * 1.10
    WHERE category = 'смартфони';
    """
    cursor.execute(query)
    print("\n[▲] Ціни на категорію 'смартфони' успішно піднято на 10%!")

def main():
    conn = sqlite3.connect(":memory:") 
    create_database(conn)
    cursor = conn.cursor()
    insert_sample_data(cursor)

    while True:
        print("\n" + "="*45)
        print("   ІНТЕРФЕЙС УПРАВЛІННЯ БАЗОЮ ДАНИХ (CLI)   ")
        print("="*45)
        print("4. Показати сумарний обсяг продажів")
        print("5. Кількість замовлень на кожного клієнта")
        print("6. Середній чек замовлення")
        print("7. Найбільш популярна категорія товарів")
        print("8. Кількість товарів у кожній категорії")
        print("9. Оновити ціни на 'смартфони' (+10%)")
        print("0. Вийти та зберегти/скасувати зміни")
        print("="*45)
        
        choice = input("Оберіть дію (0-9): ").strip()
        
        if choice == '4':
            show_total_sales(cursor)
        elif choice == '5':
            show_orders_per_customer(cursor)
        elif choice == '6':
            show_average_order_value(cursor)
        elif choice == '7':
            show_most_popular_category(cursor)
        elif choice == '8':
            show_products_count_per_category(cursor)
        elif choice == '9':
            update_smartphone_prices(cursor)
        elif choice == '0':
            save_choice = input("\nБажаєте зберегти внесені зміни до бази даних? (yes/no): ").strip().lower()
            if save_choice in ['yes', 'y', 'так']:
                conn.commit()
                print("[✓] Зміни успішно збережено.")
            else:
                conn.rollback()
                print("[✕] Зміни скасовано.")
            break
        else:
            print("[!] Некоректний вибір. Спробуйте ще раз.")
            
    conn.close()
    print("\nРоботу завершено.")

if __name__ == '__main__':
    main()