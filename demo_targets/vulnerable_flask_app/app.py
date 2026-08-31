# demo_targets/vulnerable_flask_app/app.py
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"}), 200

@app.route('/search/vulnerable', methods=['GET'])
def search_vulnerable():
    query = request.args.get('q', '')
    conn = get_db_connection()
    # Vulnerability: Direct string formatting
    sql = f"SELECT * FROM users WHERE username = '{query}'"
    users = conn.execute(sql).fetchall()
    conn.close()
    return jsonify([dict(ix) for ix in users])

@app.route('/search/secure', methods=['GET'])
def search_secure():
    query = request.args.get('q', '')
    conn = get_db_connection()
    # Secure: Parameterized query
    users = conn.execute("SELECT * FROM users WHERE username = ?", (query,)).fetchall()
    conn.close()
    return jsonify([dict(ix) for ix in users])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)