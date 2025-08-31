from flask import Flask, redirect, url_for, session, request
from requests_oauthlib import OAuth2Session
import os
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

app = Flask(__name__)
app.secret_key = os.urandom(24)

from dotenv import load_dotenv

load_dotenv()  # Загружает переменные из файла .env

client_id = os.getenv('CLIENT_ID')
client_secret = os.getenv('CLIENT_SECRET')
authorization_base_url = 'https://accounts.google.com/o/oauth2/auth'
token_url = 'https://oauth2.googleapis.com/token'
redirect_uri = 'http://localhost:5000/callback'

# Области доступа
scope = ['https://www.googleapis.com/auth/userinfo.profile']

@app.route('/')
def index():
    return 'Добро пожаловать! <a href="/login">Войти через Google</a>'

@app.route('/login')
def login():
    # Создаем OAuth2 сессию
    google = OAuth2Session(client_id, scope=scope, redirect_uri=redirect_uri)
    authorization_url, state = google.authorization_url(authorization_base_url, access_type='offline', prompt='select_account')
    # Сохраняем состояние в сессии для защиты от CSRF
    session['oauth_state'] = state
    return redirect(authorization_url)

@app.route('/callback')
def callback():
    # Восстанавливаем состояние
    if 'oauth_state' not in session:
        return redirect(url_for('index'))
    google = OAuth2Session(client_id, state=session['oauth_state'], redirect_uri=redirect_uri)
    # Получаем токен
    token = google.fetch_token(token_url, client_secret=client_secret, authorization_response=request.url)
    session['oauth_token'] = token

    # Получаем информацию о пользователе
    resp = google.get('https://www.googleapis.com/oauth2/v1/userinfo')
    user_info = resp.json()

    return f"Здравствуйте, {user_info['name']}! <br> <a href='/logout'>Выйти</a>"

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)