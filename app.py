from flask import Flask, render_template, url_for, request, redirect, session
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/services')
def services():
    return render_template('services.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':
        return "in construction"
    
    return render_template('register.html')


@app.route('/login')
def login():

    if request.method == 'POST':
        return "in construction"
    
    return render_template('login.html')




if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')

