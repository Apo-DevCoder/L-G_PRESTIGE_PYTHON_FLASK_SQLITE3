from flask import Flask, render_template, request, redirect, url_for, session
from database_handler import Database_Handler
from tools import *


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

    if 'error' in request.args:
        error = request.args.get('error')
        return render_template('register_page.html', error=error)
    else:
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

        if db_handler.check_user_exists(email):
            error = "E-mail déjà existant."
            return redirect(url_for('register_page', error=error))

        if not password == confirm_password:
            error = "Les mots de passe ne correspondent pas."
            return redirect(url_for('register_page', error=error))
        
        else:
            try:
                hashed_password = hash_password(password)
                db_handler.add_user(firstname, lastname, email, phone, hashed_password)

                success = "Compte crée avec succès, veuillez vous connecter."
                return redirect(url_for('login_page', success=success))
            
            except:
                error = "Une erreur est survenue, veuillez réessayer."
                return redirect(url_for('register_page', error=error))
      
    else:
        return redirect(url_for('index'))


@app.route('/login_page', methods=['GET', 'POST'])
def login_page():

    if 'error' in request.args:
        error = request.args.get('error')
        return render_template('login_page.html', error=error)

    elif 'success' in request.args:
        success = request.args.get('success')
        return render_template('login_page.html', success=success)

    else:
        return render_template('login_page.html')


@app.route('/login', methods=['POST'])
def login():

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if db_handler.check_user_exists(email):

            if db_handler.check_password(email, password):
                session['user'] = db_handler.get_user(email)[1]
                return redirect(url_for('index'))
            else:
                error = "E-mail ou mot de passe incorrect."
                return redirect(url_for('login_page', error=error))
            
        else:
            error = "E-mail ou mot de passe incorrect."
            return redirect(url_for('login_page', error=error))
      
    else:
        return redirect(url_for('index'))


@app.route('/client_page', methods=['GET', 'POST'])
def client_page():
    if session['user']:
        return render_template('client_page.html')

    return redirect(url_for('index'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))



if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')