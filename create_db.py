"""
Создание БД SQLite с эмуляцией системы безопасности
"""

import sqlite3
import json
from datetime import datetime

def create_database():
    conn = sqlite3.connect('cafe_supplies.db')
    cur = conn.cursor()
    
    # Таблица поставщиков
    cur.execute('''
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        contact_person TEXT,
        phone TEXT,
        email TEXT,
        rating REAL CHECK (rating >= 0 AND rating <= 5),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Таблица кафе
    cur.execute('''
    CREATE TABLE IF NOT EXISTS cafes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        address TEXT NOT NULL,
        capacity INTEGER CHECK (capacity > 0),
        phone TEXT,
        manager_name TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Таблица товаров
    cur.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT CHECK (category IN ('кофе', 'чай', 'соки', 'другое')),
        price REAL CHECK (price >= 0),
        supplier_id INTEGER,
        unit TEXT DEFAULT 'шт',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
    )
    ''')
    
    # Таблица поставок
    cur.execute('''
    CREATE TABLE IF NOT EXISTS deliveries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cafe_id INTEGER NOT NULL,
        delivery_date DATE DEFAULT CURRENT_DATE,
        status TEXT CHECK (status IN ('запланирована', 'в пути', 'выполнена', 'отменена')),
        total_amount REAL DEFAULT 0,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (cafe_id) REFERENCES cafes(id)
    )
    ''')
    
    # Таблица позиций поставки
    cur.execute('''
    CREATE TABLE IF NOT EXISTS delivery_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        delivery_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL CHECK (quantity > 0),
        price REAL NOT NULL CHECK (price >= 0),
        FOREIGN KEY (delivery_id) REFERENCES deliveries(id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(id),
        UNIQUE(delivery_id, product_id)
    )
    ''')
    
    # Таблица остатков
    cur.execute('''
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cafe_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (cafe_id) REFERENCES cafes(id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
        UNIQUE(cafe_id, product_id)
    )
    ''')
    
    # Таблица журнала аудита
    cur.execute('''
    CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        table_name TEXT NOT NULL,
        operation TEXT CHECK (operation IN ('INSERT', 'UPDATE', 'DELETE')),
        record_id INTEGER,
        user_name TEXT,
        changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        old_data TEXT,
        new_data TEXT
    )
    ''')
    
    # Таблица пользователей (эмуляция)
    cur.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT CHECK (role IN ('admin', 'manager', 'viewer', 'supplier'))
    )
    ''')
    
    # Создание пользователей
    users = [
        ('admin', 'admin', 'admin'),
        ('manager', 'manager', 'manager'),
        ('viewer', 'viewer', 'viewer')
    ]
    cur.executemany('INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)', users)
    
    # Тестовые данные - поставщики
    suppliers = [
        ('ООО "КофеМастер"', 'Иванов Иван', '+7-495-123-4567', 'ivanov@coffeemaster.ru', 4.8),
        ('ИП Петров', 'Петров Пётр', '+7-495-234-5678', 'petrov@tea.ru', 4.5),
        ('ООО "НапиткиПлюс"', 'Сидорова Анна', '+7-495-345-6789', 'sidorova@drinks.ru', 4.9),
        ('ООО "СокиПро"', 'Козлов Сергей', '+7-495-456-7890', 'kozlov@juicepro.ru', 4.3)
    ]
    cur.executemany('INSERT OR IGNORE INTO suppliers (name, contact_person, phone, email, rating) VALUES (?, ?, ?, ?, ?)', suppliers)
    
    # Кафе
    cafes = [
        ('Кафе "Утюг"', 'ул. Парковая, 15', 40, '+7-495-111-2233', 'Смирнов Олег'),
        ('Кофейня "Аромат"', 'пр. Мира, 45', 30, '+7-495-222-3344', 'Кузнецова Мария'),
        ('Кафе "Встреча"', 'ул. Лесная, 8', 50, '+7-495-333-4455', 'Волков Дмитрий'),
        ('Кофейня "Бодрость"', 'ул. Садовая, 22', 25, '+7-495-444-5566', 'Морозова Елена'),
        ('Кафе "Прогресс"', 'ул. Новая, 33', 35, '+7-495-555-6677', 'Соколов Игорь'),
        ('Кофейня "Эспрессо"', 'пр. Ленина, 12', 20, '+7-495-666-7788', 'Белова Ольга'),
        ('Кафе "Минутка"', 'ул. Центральная, 7', 45, '+7-495-777-8899', 'Новиков Андрей')
    ]
    cur.executemany('INSERT OR IGNORE INTO cafes (name, address, capacity, phone, manager_name) VALUES (?, ?, ?, ?, ?)', cafes)
    
    # Товары
    products = [
        ('Кофе Арабика 250г', 'кофе', 389.90, 1, 'шт'),
        ('Кофе Робуста 250г', 'кофе', 289.90, 1, 'шт'),
        ('Капучино растворимый 150г', 'кофе', 199.90, 1, 'шт'),
        ('Чай черный 100г', 'чай', 159.90, 2, 'шт'),
        ('Чай зеленый 100г', 'чай', 179.90, 2, 'шт'),
        ('Чай травяной 50г', 'чай', 129.90, 2, 'шт'),
        ('Сок апельсиновый 1л', 'соки', 149.90, 3, 'шт'),
        ('Сок яблочный 1л', 'соки', 139.90, 3, 'шт'),
        ('Сок томатный 1л', 'соки', 119.90, 4, 'шт'),
        ('Морс клюквенный 1л', 'соки', 169.90, 4, 'шт'),
        ('Лимонад 0.5л', 'другое', 89.90, 3, 'шт'),
        ('Горчица дижонская 200г', 'другое', 249.90, 2, 'шт'),
        ('Сироп карамельный 250мл', 'другое', 179.90, 1, 'шт'),
        ('Молоко соевое 1л', 'другое', 159.90, 3, 'шт')
    ]
    cur.executemany('INSERT OR IGNORE INTO products (name, category, price, supplier_id, unit) VALUES (?, ?, ?, ?, ?)', products)
    
    # Поставки
    deliveries = [
        (1, '2026-02-20', 'выполнена', 0, 'Первая поставка'),
        (2, '2026-02-21', 'выполнена', 0, 'Стандартный заказ'),
        (3, '2026-02-25', 'в пути', 0, 'Крупный заказ'),
        (1, '2026-02-27', 'запланирована', 0, 'Пополнение запасов')
    ]
    cur.executemany('INSERT OR IGNORE INTO deliveries (cafe_id, delivery_date, status, total_amount, notes) VALUES (?, ?, ?, ?, ?)', deliveries)
    
    # Позиции поставок
    delivery_items = [
        (1, 1, 20, 89.90),
        (1, 4, 30, 69.90),
        (1, 6, 20, 39.90),
        (1, 8, 15, 119.90),
        (2, 2, 15, 149.90),
        (2, 5, 25, 69.90),
        (2, 9, 20, 49.90),
        (2, 10, 10, 69.90),
        (3, 1, 40, 89.90),
        (3, 3, 30, 59.90),
        (3, 4, 50, 69.90),
        (3, 6, 40, 39.90),
        (3, 7, 20, 79.90),
        (3, 8, 25, 119.90)
    ]
    cur.executemany('INSERT OR IGNORE INTO delivery_items (delivery_id, product_id, quantity, price) VALUES (?, ?, ?, ?)', delivery_items)
    
    # Обновление сумм поставок
    cur.execute('''
        UPDATE deliveries 
        SET total_amount = (
            SELECT SUM(quantity * price) 
            FROM delivery_items 
            WHERE delivery_id = deliveries.id
        )
    ''')
    
    # Остатки для доставленных поставок
    cur.execute('''
        INSERT OR REPLACE INTO inventory (cafe_id, product_id, quantity)
        SELECT d.cafe_id, di.product_id, SUM(di.quantity)
        FROM deliveries d
        JOIN delivery_items di ON d.id = di.delivery_id
        WHERE d.status = 'выполнена'
        GROUP BY d.cafe_id, di.product_id
    ''')
    
    conn.commit()
    conn.close()
    print("Database created: cafe_supplies.db")

if __name__ == '__main__':
    create_database()
    
    # Добавим записи в аудит для демонстрации
    conn = sqlite3.connect('cafe_supplies.db')
    cur = conn.cursor()
    cur.execute('''
        INSERT INTO audit_log (table_name, operation, record_id, user_name, old_data, new_data)
        VALUES 
        ('suppliers', 'INSERT', 1, 'admin', NULL, '{"name": "ООО КофеМастер", "rating": 4.8}'),
        ('suppliers', 'UPDATE', 1, 'admin', '{"rating": 4.8}', '{"rating": 4.9}'),
        ('deliveries', 'INSERT', 1, 'manager', NULL, '{"cafe_id": 1, "status": "запланирована"}'),
        ('deliveries', 'UPDATE', 1, 'manager', '{"status": "запланирована"}', '{"status": "выполнена"}')
    ''')
    conn.commit()
    conn.close()
    print("Audit log populated")
