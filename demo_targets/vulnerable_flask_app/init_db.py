# demo_targets/vulnerable_flask_app/init_db.py
import sqlite3

connection = sqlite3.connect('database.db')
cur = connection.cursor()
cur.execute("DROP TABLE IF EXISTS users")
cur.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, email TEXT, role TEXT)")
cur.execute("INSERT INTO users (username, email, role) VALUES ('admin', 'admin@local.com', 'superuser')")
cur.execute("INSERT INTO users (username, email, role) VALUES ('guest', 'guest@local.com', 'user')")
connection.commit()
connection.close()