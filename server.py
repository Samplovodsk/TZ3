"""
Flask API для работы с БД - Система учёта поставок напитков в кафе
"""

from flask import Flask, jsonify, request, send_from_directory, session
import sqlite3
import json

app = Flask(__name__, static_folder='frontend', static_url_path='')
app.secret_key = 'cafe_secret_key_2026'

def get_db():
    conn = sqlite3.connect('cafe_supplies.db')
    conn.row_factory = sqlite3.Row
    return conn

def check_auth(username, password):
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT role FROM users WHERE username = ? AND password = ?', (username, password))
    result = cur.fetchone()
    conn.close()
    return result['role'] if result else None

def require_role(*allowed_roles):
    def decorator(f):
        def wrapper(*args, **kwargs):
            if 'role' not in session:
                return jsonify({'error': 'Unauthorized'}), 401
            if session['role'] not in allowed_roles:
                return jsonify({'error': 'Access denied'}), 403
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    role = check_auth(data.get('username'), data.get('password'))
    if role:
        session['username'] = data.get('username')
        session['role'] = role
        return jsonify({'success': True, 'role': role, 'username': data.get('username')})
    return jsonify({'success': False, 'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/cafes')
@require_role('admin', 'manager', 'viewer')
def get_cafes():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM cafes ORDER BY id')
    rows = cur.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/api/products')
@require_role('admin', 'manager', 'viewer')
def get_products():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''
        SELECT p.*, s.name as supplier_name 
        FROM products p 
        LEFT JOIN suppliers s ON p.supplier_id = s.id
        ORDER BY p.id
    ''')
    rows = cur.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/api/deliveries')
@require_role('admin', 'manager')
def get_deliveries():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''
        SELECT d.*, c.name as cafe_name,
               (SELECT COUNT(*) FROM delivery_items WHERE delivery_id = d.id) as items_count
        FROM deliveries d
        JOIN cafes c ON d.cafe_id = c.id
        ORDER BY d.delivery_date DESC
    ''')
    rows = cur.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/api/inventory')
@require_role('admin', 'manager')
def get_inventory():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''
        SELECT i.*, c.name as cafe_name, p.name as product_name, p.category
        FROM inventory i
        JOIN cafes c ON i.cafe_id = c.id
        JOIN products p ON i.product_id = p.id
        ORDER BY c.name, p.name
    ''')
    rows = cur.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/api/audit')
@require_role('admin')
def get_audit():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM audit_log ORDER BY changed_at DESC LIMIT 20')
    rows = cur.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/api/stats')
@require_role('admin', 'manager', 'viewer')
def get_stats():
    conn = get_db()
    cur = conn.cursor()
    
    stats = {}
    
    cur.execute('SELECT COUNT(*) as count FROM cafes')
    stats['cafes'] = cur.fetchone()['count']
    
    cur.execute('SELECT COUNT(*) as count FROM products')
    stats['products'] = cur.fetchone()['count']
    
    cur.execute('SELECT COUNT(*) as count FROM deliveries')
    stats['deliveries'] = cur.fetchone()['count']
    
    cur.execute('SELECT SUM(total_amount) as total FROM deliveries WHERE status = "выполнена"')
    stats['total_revenue'] = cur.fetchone()['total'] or 0
    
    conn.close()
    return jsonify(stats)

@app.route('/api/backup')
@require_role('admin')
def create_backup():
    import shutil
    from datetime import datetime
    import os
    
    try:
        if not os.path.exists('backups'):
            os.makedirs('backups')
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = f'backups/backup_{timestamp}.db'
        
        shutil.copy2('cafe_supplies.db', backup_file)
        
        return jsonify({'success': True, 'filename': backup_file})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)
