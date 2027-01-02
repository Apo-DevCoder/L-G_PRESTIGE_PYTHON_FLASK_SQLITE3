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


@app.route('/infos_site', methods=['GET', 'POST'])
def infos_site():
    return render_template('infos_site.html')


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

    elif 'reset_error' in request.args:
        reset_error = request.args.get('reset_error')
        return render_template('login_page.html', reset_error=reset_error)
        
    elif 'ask_reset' in request.args:
        ask_reset = True
        return render_template('login_page.html', ask_reset=ask_reset)

    elif 'reset_pwd_message' in request.args:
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
                session['user_lastname'] = db_handler.get_user(email)[2]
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

        if db_handler.check_user_exists(email):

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

        else:
            message = "Aucun compte ne correspond à cet e-mail."
            return redirect(url_for('login_page', reset_error=message))

    return redirect(url_for('index'))


@app.route('/reset_pwd_page', methods=['GET', 'POST'])
def reset_pwd_page():

    if 'token' in request.args:
        token = request.args.get('token')

        if db_handler.check_valid_token(token):
            session['email_token'] = db_handler.get_token_email(token)[1]
            return render_template('reset_pwd_page.html', valid_token=True)
        
        else:
            error = "Ce lien a expiré, veuillez recommencer."
            return redirect(url_for('login_page', error=error))

    return redirect(url_for('index'))


@app.route('/reset_pwd', methods=['POST'])
def reset_pwd():

    if request.method == 'POST':
        
        password = request.form['new_password']
        conf_password = request.form['new_password_conf']

        if password != conf_password:
            error = "Les mots de passe ne correspondent pas."
            return render_template('reset_pwd_page.html', error=error, valid_token=True)

        
        hashed_password = hash_password(password)

        try:
            db_handler.update_password(session['email_token'], hashed_password)
            session.clear()
            success = "Mot de passe mis à jour avec succès."
            return redirect(url_for('login_page', success=success))

        except Exception as e:
            print(e)
            error = "Une erreur s'est produite, veuillez réessayer."
            return redirect(url_for('reset_pwd_page', error=error, valid_token=True))

    return redirect(url_for('index'))



@app.route('/client_page', methods=['GET', 'POST'])
def client_page():
    if session['user']:

        active_quote = db_handler.get_quotes(session['user_email'])
        session['active_quote'] = active_quote


        if "personal_data" in request.args:

            if "error" in request.args:
                error = request.args['error']
                user_data = db_handler.get_user(session['user_email'])
                session['personal_data'] = user_data
                return render_template('client_page.html', personal_data=True, error=error)
            
            else:
                user_data = db_handler.get_user(session['user_email'])
                session['personal_data'] = user_data
                return render_template('client_page.html', personal_data=True)

        if "quote_request" in request.args:
        
                    if "error" in request.args:
                        error = request.args['error']
                        return render_template('client_page.html', quote_request=True, error=error)
                    
                    else:
                        user_data = db_handler.get_user(session['user_email'])
                        session['personal_data'] = user_data
                        return render_template('client_page.html', quote_request=True)
        
        else:

            if "success" in request.args:
                success = request.args['success']
                return render_template('client_page.html', success=success)
            
            else:
                print(session['active_quote'])
                return render_template('client_page.html')

    return redirect(url_for('index'))


@app.route('/update_data', methods=['POST'])
def update_data():
    if session['user']:
        firstname = request.form['firstname']
        lastname = request.form['lastname']
        email = request.form['email']
        phone = request.form['phone']

        try:
            db_handler.update_user(session['user_id'], firstname, lastname, email, phone)
            success = "Les informations ont été mises à jour avec succès."
            return redirect(url_for('client_page', success=success))
        except:
            error = "Une erreur s'est produite lors de la mise à jour des informations."
            return redirect(url_for('client_page', personal_data=True, error=error))

    return redirect(url_for('index'))


@app.route('/save_quote', methods=['POST'])
def save_quote():
    if session['user']:

        created_at = datetime.now(UTC).strftime("%d/%m/%Y à %H:%M")
        user_email = session['user_email']
        place_type = request.form['place_type']
        prestation = request.form['prestation']
        room = request.form['room']
        adress = request.form['adress']
        message = request.form['message']

        try:
            db_handler.save_quote(created_at, user_email, place_type, prestation, room, adress, message)

            msg = Message('NO REPLY: L&G Prestige Services , demande de devis.', recipients=[os.getenv('TEST_EMAIL')])
            msg.body = (f'Vous avez une demande de devis de la part de {session['user'].upper()} {session['user_lastname'].upper()}.\n'
                        f'Vous pouvez contacter le client par email : {session['user_email']}.\n\n'
                        f'Créer le {created_at.strftime("%d-%m-%Y")}\n'
                        f'Adresse : {adress}\n'
                        f'Type de lieu : {place_type}\n'
                        f'Nombre de pièces : {room}\n'
                        f'Prestation : {prestation}\n'
                        f'Message ou infos complémentaires : \n\n{message}\n\n\n\n'
                        'Message automatique du serveur L&G Prestige Services.')
            
            mail.send(msg)

            success = "Votre demande de devis a correctement été envoyée. Nous vous contacterons dans les plus brefs délais."
            return redirect(url_for('client_page', success=success))
        except Exception as e:
            print(e)
            error = "Une erreur s'est produite lors de l'enregistrement de votre demande de devis."
            return redirect(url_for('client_page', quote_request=True, error=error))

    return redirect(url_for('index'))


@app.route('/send_mail', methods=['POST'])
def send_mail():

    if session['user']:

        mail_message = request.form['message']

        try:
            msg = Message('NO REPLY: L&G Prestige Services, nouveau message client.', recipients=[os.getenv('TEST_EMAIL')])
            msg.body = (f"Message de {session['user']} {session['user_lastname']} : {session['user_email']}\n\n"
                        f"""Message : \n\n{mail_message} """)

            mail.send(msg)
            success = "Votre message a été envoyé avec succès."
            return redirect(url_for('client_page', success=success))
        
        except Exception as e:
            error = "Une erreur s'est produite lors de l'envoi du message."
            return redirect(url_for('client_page', error=error))

    return redirect(url_for('index'))



@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))



if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')