from flask import Flask, render_template, request, redirect, url_for, session
from flask_mail import Mail, Message
from database_handler import Database_Handler
from datetime import datetime, timedelta, UTC
from dotenv import load_dotenv
from tools import *

import secrets, os


app = Flask(__name__)


load_dotenv()
db_handler = Database_Handler()
db_handler.db_init()


app.secret_key = os.getenv('S_KEY')

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False

app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_USERNAME')

mail = Mail(app)



@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template('index.html')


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

    if 'ask_reset' in request.args:
        ask_reset = True
        return render_template('login_page.html', ask_reset=ask_reset)

    if 'reset_pwd_message' in request.args:
        reset_pwd_message = request.args.get('reset_pwd_message')
        return render_template('login_page.html', reset_pwd_message=reset_pwd_message)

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
                session['user_id'] = db_handler.get_user(email)[0]
                session['user'] = db_handler.get_user(email)[1]
                session['user_email'] = db_handler.get_user(email)[3]
                return redirect(url_for('index'))
            else:
                error = "E-mail ou mot de passe incorrect."
                return redirect(url_for('login_page', error=error))
            
        else:
            error = "E-mail ou mot de passe incorrect."
            return redirect(url_for('login_page', error=error))
      
    else:
        return redirect(url_for('index'))


@app.route('/forgot_pwd', methods=['POST'])
def forgot_pwd():

    if request.method == 'POST':

        email = request.form['email']

        token = secrets.token_urlsafe(32)
        expires = datetime.now(UTC) + timedelta(minutes=15)

        try:
            db_handler.add_reset_token_to_db(email, token, expires)

            reset_link = url_for('reset_pwd_page', token=token, _external=True)

            msg = Message('L&G Prestige Services , réinitialisation de votre mot de passe.', recipients=[email])
            msg.body = f'Veuillez cliquer sur le lien suivant pour réinitialiser votre mot de passe : {reset_link}'
            mail.send(msg)

            message = "Si l'adresse e-mail existe, un e-mail de réinitialisation a été envoyé."
            return redirect(url_for('login_page', reset_pwd_message=message))
        
        except Exception as e:
            print(e)
            error = "Un problème est survenu. Veuillez réessayer."
            return redirect(url_for('login_page', error=error))

    return redirect(url_for('index'))


@app.route('/reset_pwd_page', methods=['GET', 'POST'])
def reset_pwd_page():

    if 'token' in request.args:
        token = request.args.get('token')

        if db_handler.check_valid_token(token):
            email_token = db_handler.get_token_email(token)[1]
            return render_template('reset_pwd_page.html', valid_token=True, email=email_token)
        
        else:
            error = "Ce lien a expiré, veuillez recommencer."
            return redirect(url_for('login_page', error=error))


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