import mysql.connector

def get_mysql_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="N@fee1625",
        database="UniversityPortalDB"
    )
