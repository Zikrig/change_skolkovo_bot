from flask import Flask, request, jsonify
from functools import wraps
import jwt
import os
from datetime import datetime, timedelta
from .webhooks import webhooks

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('API_SECRET_KEY', 'your-secret-key')

# Регистрируем вебхуки
app.register_blueprint(webhooks)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        try:
            token = token.split(' ')[1]  # Убираем 'Bearer ' из токена
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        except:
            return jsonify({'message': 'Token is invalid!'}), 401
        return f(*args, **kwargs)
    return decorated 