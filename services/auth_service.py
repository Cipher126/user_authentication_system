import bcrypt
import uuid
import jwt
from models.user_model import (
    create_user, get_user_by_username, get_user_by_email,
    promote_user, demote_user, deactivate, reactivate, get_user_info, delete_user as delete_user_model
)
from models.log_model import generate_log_id, log_login_attempt


SECRET_KEY = "your_secret_key"


def generate_user_id():
    return str(uuid.uuid4())

def hash_password(password):
    salt = bcrypt.gensalt()

    return bcrypt.hashpw(password.encode(), salt).decode()

def check_password(password, hashed_password):
    return bcrypt.checkpw(password.encode(), hashed_password.encode())

def signup(data):
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role")

    if not username or not email or not password or not role:
        return {"error": "Missing required fields"}, 400
    user_id = generate_user_id()
    secured_pw = hash_password(password)
    try:
        create_user(user_id, username, email, secured_pw, role)
        return {"message": "Signup successful", "user_id": user_id}, 201
    except Exception as e:
        return {"error": str(e)}, 500

def _login_common(user, password, log_id):
    if user:
        user_id, username_log, email, hashed_pw, role, is_active, created_at = user

        if not is_active:
            log_login_attempt(log_id, user_id, False)
            return {"error": "Account deactivated contact admin"}, 403

        if check_password(password, hashed_pw):
            log_login_attempt(log_id, user_id, True)
            token = jwt.encode(
                {"user_id": user_id, "username": username_log, "role": role},
                SECRET_KEY,
                algorithm="HS256"
            )
            return {
                "message": "Login successful",
                "user_id": user_id,
                "username": username_log,
                "role": role,
                "token": token
            }, 200

        log_login_attempt(log_id, user_id, False)
        return {"error": "Incorrect password"}, 401

    return {"error": "User not found"}, 404

def login_by_username(data):
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return {"error": "Missing username or password"}, 400
    user = get_user_by_username(username)
    log_id = generate_log_id()
    return _login_common(user, password, log_id)

def login_by_email(data):
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return {"error": "Missing email or password"}, 400
    user = get_user_by_email(email)
    log_id = generate_log_id()
    return _login_common(user, password, log_id)

def delete_user(email):
    if not email:
        return {"error": "Missing email"}, 400

    user = get_user_by_email(email)
    if not user:
        return {"error": "User not found"}, 404
    try:
        success = delete_user_model(email)
        if success:
            return {"message": "User deleted successfully"}, 200
        else:
            return {"error": "Failed to delete user"}, 500
    except Exception as e:
        return {"error": str(e)}, 500


def promote_service(username):
    success, message = promote_user(username)
    if success:
        return {"message": message}, 200
    return {"error": message}, 404

def demote_service(username):
    success, message = demote_user(username)
    if success:
        return {"message": message}, 200
    return {"error": message}, 404

def deactivate_service(username):
    success, message = deactivate(username)
    if success:
        return {"message": message}, 200
    return {"error": message}, 404

def reactivate_service(username):
    success, message = reactivate(username)
    if success:
        return {"message": message}, 200
    return {"error": message}, 404

def get_user_info_service(username):
    user_info = get_user_info(username)
    if user_info:
        return {"user_info": user_info}, 200
    return {"error": "User not found"}, 404