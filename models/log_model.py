import uuid
from db.connection import connection_uri

connection = connection_uri

cursor = connection.cursor()


def generate_log_id():
    return str(uuid.uuid4())

def log_login_attempt(log_id, user_id, success):

    insert = """INSERT INTO login_logs(id, user_id, success)
                VALUES (%s, %s, %s)
                """

    cursor.execute(insert, (log_id, user_id, success))
    connection.commit()

def get_login_logs_for_user(user_id):

    get = """SELECT * FROM login_logs WHERE user_id = %s"""

    cursor.execute(get, (user_id, ))
    logs = cursor.fetchall()

    return logs
