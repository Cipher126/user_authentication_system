from db.connection import connection_uri
import os

connection = connection_uri

print("Connecting to DB:", os.getenv("DB_HOST"), os.getenv("DB_NAME"), os.getenv("DB_USER"))

def create_user(user_id, username, email, hash_pw, role):
    try:
        with connection.cursor() as cursor:
            cursor.execute("""INSERT INTO users (id, username, email, hash_pw, role)
                    VALUES (%s, %s, %s, %s, %s)
                    """, (user_id, username, email, hash_pw, role))
        connection.commit()
        return True
    except Exception as e:
        print("DB Error:", e)
        return False, str(e)


def get_user_by_email(email):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()
        return user
    except Exception as e:
        print("DB Error:", e)
        return None


def get_user_by_username(username):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
        return user
    except Exception as e:
        print("DB Error:", e)
        return None


def delete_user(email):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()
            if not user:
                return False, "User not found"
            user_id = user[0]
            cursor.execute("DELETE FROM login_logs WHERE user_id = %s", (user_id,))
            cursor.execute("DELETE FROM users WHERE email = %s", (email,))
        connection.commit()
    except Exception as e:
        print("DB Error:", e)
        return False, str(e)
    return True, "User deleted successfully"


def view_db():
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM users")
            rows = cursor.fetchall()
        users = []
        for row in rows:
            users.append({
                "ID": row[0],
                "username": row[1],
                "email": row[2],
                "password": row[3],
                "creation": row[4],
                "role": row[5]
            })
        return users
    except Exception as e:
        print("DB Error:", e)
        return []


def get_user_info(username):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT username, email, role FROM users WHERE username = %s", (username,))
            details = cursor.fetchone()
            if details:
                return {
                    "username": details[0],
                    "email": details[1],
                    "role": details[2]
                }
    except Exception as e:
        print("DB Error:", e)
        return None

def promote_user(username):
    try:
        with connection.cursor() as cursor:
            cursor.execute("UPDATE users SET role = 'admin' WHERE username = %s", (username,))
        connection.commit()
        return True, "User promoted"
    except Exception as e:
        print("DB Error:", e)
        return False, f"Promotion failed: {str(e)}"


def demote_user(username):
    try:
        with connection.cursor() as cursor:
            cursor.execute("UPDATE users SET role = 'user' WHERE username = %s", (username,))
        connection.commit()
        return True, "User demoted"
    except Exception as e:
        print("DB Error:", e)
        return False, f"Demotion failed: {str(e)}"

def deactivate(username):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT is_active FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
            if not user:
                return False, "User does not exist"
            if user[0] == False:
                return True, "User is already deactivated"
            cursor.execute("UPDATE users SET is_active = FALSE WHERE username = %s", (username,))
        connection.commit()
        return True, "User deactivated"
    except Exception as e:
        print("DB Error:", e)
        return False, f"Deactivation failed: {str(e)}"

def reactivate(username):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT is_active FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
            if not user:
                return False, "User does not exist"
            if user[0] == True:
                return True, "User is active"
            cursor.execute("UPDATE users SET is_active = TRUE WHERE username = %s", (username,))
        connection.commit()
        return True, "User reactivated"
    except Exception as e:
        print("DB Error:", e)
        return False, f"Reactivation failed: {str(e)}"
