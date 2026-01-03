from flask import Flask, render_template, jsonify
import pymysql
import os
from datetime import datetime

app = Flask(__name__)

# Database configuration from environment variables
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', '192.168.50.113'),
    'user': os.environ.get('DB_USER', 'testuser'),
    'password': os.environ.get('DB_PASSWORD', 'testpass'),
    'database': os.environ.get('DB_NAME', 'counterdb_test'),
    'port': int(os.environ.get('DB_PORT', 3306))
}

def get_db_connection():
    """Create database connection"""
    return pymysql.connect(**DB_CONFIG)

def init_db():
    """Initialize database and create table if not exists"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Create table if not exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS page_counter (
                id INT PRIMARY KEY AUTO_INCREMENT,
                count INT NOT NULL DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        ''')
        
        # Insert initial counter if table is empty
        cursor.execute('SELECT COUNT(*) FROM page_counter')
        if cursor.fetchone()[0] == 0:
            cursor.execute('INSERT INTO page_counter (count) VALUES (0)')
        conn.commit()
        cursor.close()
        conn.close()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Error initializing database: {e}")

@app.route('/')
def index():
    """Main page route"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Increment counter
        cursor.execute('UPDATE page_counter SET count = count + 1 WHERE id = 1')
        
        # Get updated count
        cursor.execute('SELECT count, last_updated FROM page_counter WHERE id = 1')
        result = cursor.fetchone()
        
        conn.commit()
        cursor.close()
        conn.close()
        
        count = result[0] if result else 0
        last_updated = result[1] if result else datetime.now()
        
        return render_template('index.html', count=count, last_updated=last_updated)
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/api/count')
def get_count():
    """API endpoint to get current count"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT count, last_updated FROM page_counter WHERE id = 1')
        result = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if result:
            return jsonify({
                'count': result[0],
                'last_updated': str(result[1])
            })
        return jsonify({'count': 0}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT 1')
        cursor.close()
        conn.close()
        return jsonify({'status': 'healthy', 'database': 'connected'}), 200
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=False)