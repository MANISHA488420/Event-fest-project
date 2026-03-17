import sqlite3
import os

DB_PATH = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Students Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT NOT NULL,
        department TEXT NOT NULL,
        year TEXT NOT NULL
    )''')
    
    # Events Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT NOT NULL,
        date TEXT NOT NULL,
        venue TEXT NOT NULL,
        coordinator_name TEXT NOT NULL,
        coordinator_phone TEXT NOT NULL,
        image TEXT
    )''')
    
    # Registrations Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Registrations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        event_id INTEGER NOT NULL,
        registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES Students (id),
        FOREIGN KEY (event_id) REFERENCES Events (id)
    )''')
    
    # Achievements Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Achievements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        image TEXT
    )''')
    
    # Gallery Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Gallery (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        image TEXT NOT NULL,
        caption TEXT
    )''')
    
    # ParticipationHistory Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ParticipationHistory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT NOT NULL,
        event_name TEXT NOT NULL,
        year TEXT NOT NULL,
        result TEXT NOT NULL
    )''')
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
