from flask import Flask, request, jsonify
from services.auth_service import (signup, login_by_username, login_by_email, delete_user,
                                    promote_service, demote_service, deactivate_service,
                                    reactivate_service, get_user_info_service)
import jwt
from functools import wraps

app = Flask(__name__)

SECRET_KEY = "your_secret_key"
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({"error": "Token missing"}), 401
        try:
            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            request.user = payload
        except Exception as e:
            return jsonify({"error": "Invalid or expired token"}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({"error": "Token missing"}), 401
        try:
            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            if payload.get("role") != "admin":
                return jsonify({"error": "Admin access required"}), 403
            request.user = payload
        except Exception as e:
            return jsonify({"error": "Invalid or expired token"}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    return jsonify({"message": "Welcome to my auth services"}), 200

@app.route('/signup', methods=['POST'])
def signup_route():
    data = request.get_json()
    response, status = signup(data)
    return jsonify(response), status

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data.get("password"):
        return jsonify({"error":"password is required"}), 400
    
    if data.get("username"):
        response, status = login_by_username(data)
    elif data.get("email"):
        response, status = login_by_email(data)
    else:
        return jsonify({"error": "Email or username required"})
    
    return jsonify(response), status

@app.route('/dashboard/<username>', methods=['GET'])
def dashboard(username):
    response, status = get_user_info_service(username)
    return jsonify(response), status

@app.route('/admin/promote/<username>', methods=['PATCH'])
@admin_required
def promote(username):
    response, status = promote_service(username)
    return jsonify(response), status

@app.route('/admin/demote/<username>', methods=['PATCH'])
@admin_required
def demote(username):
    response, status = demote_service(username)
    return jsonify(response), status

@app.route('/admin/deactivate/<username>', methods=['PATCH'])
@admin_required
def deactivate(username):
    response, status = deactivate_service(username)
    return jsonify(response), status

@app.route('/admin/activate/<username>', methods=['PATCH'])
@admin_required
def activate(username):
    response, status = reactivate_service(username)
    return jsonify(response), status

@app.route('/admin/delete/<email>', methods=['DELETE'])
@admin_required
def delete(email):
    response, status = delete_user(email)
    return jsonify(response), status

@app.route('/admin/viewdb', methods=['GET'])
@admin_required
def viewdb():
    from models.user_model import view_db
    return jsonify(view_db())

if __name__ == '__main__':
    app.run(debug=True)



headers = {
    "Accept": "application/json",
    "Authorization": "Bearer "
}