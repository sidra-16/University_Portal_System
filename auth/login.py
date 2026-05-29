from database.mysql_db import get_mysql_connection
from database.mongo_db import log_activity  # Added MongoDB import

def login_user(identifier, password, role):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)

    if role == "STUDENT":
        query = """
            SELECT u.user_id, u.name, u.role
            FROM users u
            JOIN students s ON u.user_id = s.student_id
            WHERE s.roll_no = %s AND u.password = %s
        """
    else:
        # Added role check to ensures an Admin can't login via Teacher portal
        query = """
            SELECT user_id, name, role
            FROM users
            WHERE email = %s AND password = %s AND role = %s
        """

    # Execute query based on role
    if role == "STUDENT":
        cursor.execute(query, (identifier, password))
    else:
        cursor.execute(query, (identifier, password, role))
        
    user = cursor.fetchone()
    conn.close()

    # --- HYBRID LOGIC: MONGODB CHANGE ---
    if user:
        # This records the login event in MongoDB activity_logs collection
        log_activity(
            user_id=user['user_id'], 
            action="LOGIN", 
            details=f"Successful login as {role} using {identifier}"
        )
    
    return user