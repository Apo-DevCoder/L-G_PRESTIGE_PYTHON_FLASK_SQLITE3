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


@app.route('/register_page', methods=['GET', 'POST'])
def register_page():
    return render_template('register_page.html')


@app.route('/register', methods=['POST'])
def register():

    if request.method == 'POST':

        firstname = request.form['firstname']
        lastname = request.form['lastname']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        confirm_password = request.form['password_confirm']

        return "test ok"

    else:
        return redirect(url_for('index'))


@app.route('/login_page', methods=['GET', 'POST'])
def login_page():
    return render_template('login_page.html')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')