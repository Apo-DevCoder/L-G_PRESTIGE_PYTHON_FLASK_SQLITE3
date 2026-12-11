import sqlite3

class Database_Handler:

    def __init__(self):

        self.path = "database.db"

    def db_init(self):

        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            phone TEXT ,
            password TEXT NOT NULL
            ) 
        ''')

        conn.commit()
        conn.close()


    def add_user(self, firstname, lastname, email, phone, password):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?, ?, ?)', (firstname, lastname, email, phone, password))
        conn.commit()
        conn.close()

    def check_user_exists(self, email):
        conn = sqlite3.connect(self.path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        return user is not None