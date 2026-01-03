from flask import Flask, render_template, jsonify
import pymysql
import os
from datetime import datetime
import socket

app = Flask(__name__)

DB_HOST = os.environ.get('DB_HOST', 'database-1.cnsw2kco66nr.ap-northeast-2.rds.amazonaws.com')
DB_USER = os.environ.get('DB_USER', 'admin')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'yahoo223')
DB_NAME = os.environ.get('DB_NAME', 'counterdb_test')
DB_PORT = int(os.environ.get('DB_PORT', 3306))

def get_server_connection():
    """Connect to MySQL server (NO database)"""
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT,
        autocommit=True
    )


def get_db_connection():
    """Connect to specific database"""
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        port=DB_PORT
    )

def init_db():
    """Initialize database and create table if not exists"""
    try:
        # Connect without DB
        conn = get_server_connection()
        cursor = conn.cursor()

        # Create database if missing
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
        cursor.close()
        conn.close()

        #  Connect to DB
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
        hostname = socket.gethostname()
        return render_template('index.html', count=count, last_updated=last_updated, hostname=hostname)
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
    app.run()