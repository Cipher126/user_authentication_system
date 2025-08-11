import psycopg2
from connection import connection_uri

connection = connection_uri
cursor = connection.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS users (
                id VARCHAR(50) PRIMARY KEY,
                username VARCHAR(100) NOT NULL UNIQUE,
                email VARCHAR(100) NOT NULL UNIQUE,
                hash_pw VARCHAR(100) NOT NULL,
                role VARCHAR(50) DEFAULT 'user',
                is_active BOOLEAN DEFAULT TRUE,
                creation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""")

connection.commit()

cursor.execute("""CREATE TABLE IF NOT EXISTS login_logs (
                id VARCHAR(50),
                user_id VARCHAR(50) REFERENCES users(id),
                log_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                success BOOLEAN
                )""")

connection.commit()

print("table created successfully!")
connection.close()
