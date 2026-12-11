from flask import Flask, render_template, request, redirect, url_for, session
from database_handler import Database_Handler


app = Flask(__name__)
app.secret_key = 'my_secret_key'

db_handler = Database_Handler()
db_handler.db_init()


@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template('index.html')


@app.route('/client', methods=['GET', 'POST'])
def client():
    return render_template('client.html')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')