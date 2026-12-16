import sqlite3
from tools import *

class Database_Handler:

    def __init__(self):

        self.path = "database.db"

    def db_init(self):

        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            firstname TEXT NOT NULL,
            lastname TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT ,
            password TEXT NOT NULL
            ) 
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS password_reset_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email INTEGER NOT NULL,
            token TEXT NOT NULL UNIQUE,
            expires_at DATETIME NOT NULL,
            used BOOLEAN DEFAULT 0
            )
        ''')

        conn.commit()
        conn.close()


    def add_user(self, firstname, lastname, email, phone, password):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (firstname, lastname, email, phone, password) VALUES (?, ?, ?, ?, ?)', (firstname, lastname, email, phone, password))
        conn.commit()
        conn.close()

    def get_user(self, email):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        return user

    def check_user_exists(self, email):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        return user is not None

    def check_password(self, email, password):
        user = self.get_user(email)
        if user:
            user_password = user[5]
            return check_password(password, user_password)
        return False

    def add_reset_token_to_db(self, user_email, token, expires_at):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO password_reset_tokens (user_email, token, expires_at) VALUES (?, ?, ?)', (user_email, token, expires_at))
        conn.commit()
        conn.close()
