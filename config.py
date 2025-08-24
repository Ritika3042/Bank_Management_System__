import mysql.connector

def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",          # your MySQL username
        password="sqlrp",          # your MySQL password
        database="bank_db"
    )
    return conn
