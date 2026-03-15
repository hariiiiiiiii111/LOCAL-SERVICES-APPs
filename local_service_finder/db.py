import sqlite3
import os

DATABASE = 'local_services.db'

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    # Ensure database is in the same directory as this script
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), DATABASE)
    conn = sqlite3.connect(db_path)
    # Enable row factory to access columns by name like a dictionary
    conn.row_factory = sqlite3.Row
    # Enable foreign keys
    conn.execute('PRAGMA foreign_keys = ON')
    return conn

def init_db():
    """Initializes the database using schema.sql."""
    conn = get_db_connection()
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schema.sql')
    with open(schema_path, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
