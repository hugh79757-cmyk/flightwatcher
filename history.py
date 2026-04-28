import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            origin TEXT NOT NULL,
            destination TEXT NOT NULL,
            price INTEGER NOT NULL,
            airline TEXT,
            departure_at TEXT,
            checked_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def save_price(origin: str, destination: str, price: int, airline: str, departure_at: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO price_history (origin, destination, price, airline, departure_at, checked_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (origin, destination, price, airline, departure_at, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def get_history(origin: str, destination: str, limit: int = 30):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT checked_at, price, airline, departure_at
        FROM price_history
        WHERE origin = ? AND destination = ?
        ORDER BY checked_at DESC
        LIMIT ?
    """, (origin, destination, limit))
    rows = c.fetchall()
    conn.close()
    return list(reversed(rows))

def get_all_history():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT origin, destination, checked_at, price
        FROM price_history
        ORDER BY checked_at DESC
    """)
    rows = c.fetchall()
    conn.close()
    return rows
