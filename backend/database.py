
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    db_password = os.getenv("DB_PASSWORD")

    if not db_password:
        raise RuntimeError("DB_PASSWORD is missing from environment variables!")
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=db_password,
        database="skillswap"
    )

    return connection


if __name__ == "__main__":
    conn = get_connection()

    if conn.is_connected():
        print("MySQL Connected Successfully!")

    conn.close()
