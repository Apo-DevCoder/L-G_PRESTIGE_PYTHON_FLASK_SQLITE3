import sqlite3
from datetime import datetime, timedelta, UTC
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
            user_email TEXT NOT NULL,
            token TEXT NOT NULL UNIQUE,
            expires_at DATETIME NOT NULL,
            used BOOLEAN DEFAULT 0
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at DATETIME NOT NULL,
            user_email TEXT NOT NULL,
            place_type TEXT NOT NULL,
            prestation TEXT NOT NULL,
            room TEXT NOT NULL,
            adress TEXT NOT NULL,
            message TEXT NOT NULL                  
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

    def update_user(self, user_id, firstname, lastname, email, phone):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET firstname = ?, lastname = ?, email = ?, phone = ? WHERE id = ?', (firstname, lastname, email, phone, user_id))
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

    def update_password(self, email, password):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET password = ? WHERE email = ?', (password, email))
        conn.commit()
        conn.close()

    def add_reset_token_to_db(self, user_email, token, expires_at):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO password_reset_tokens (user_email, token, expires_at) VALUES (?, ?, ?)', (user_email, token, expires_at))
        conn.commit()
        conn.close()

    def check_valid_token(self, token):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM password_reset_tokens WHERE token = ? AND used = 0 AND expires_at > ?', (token, datetime.now(UTC)))
        valid_token = cursor.fetchone()
        conn.close()
        return valid_token is not None

    def get_token_email(self, token):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM password_reset_tokens WHERE token = ?', (token,))
        token_user = cursor.fetchone()
        conn.close()
        return token_user

    def save_quote(self, created_at, user_email, place_type, prestation, room, adress, message):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO quotes (created_at, user_email, place_type, prestation, room, adress, message) VALUES (?, ?, ?, ?, ?, ?, ?)', (created_at, user_email, place_type, prestation, room, adress, message))
        conn.commit()
        conn.close()

    def get_quotes(self, email):
            conn = sqlite3.connect(self.path)
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM quotes WHERE user_email = ?', (email,))
            user_quotes = cursor.fetchall()
            conn.close()
            return user_quotes